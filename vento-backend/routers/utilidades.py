"""Utilidades transversales: búsqueda global (Command Palette) y etiquetas QR/Código de Barras PDF."""
from io import BytesIO
from xml.sax.saxutils import escape

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from reportlab.graphics.barcode import code128, qr
from reportlab.graphics.shapes import Drawing
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas as rl_canvas
from sqlalchemy import text
from sqlalchemy.orm import Session

from database import get_db
from routers.auth import get_current_user

router = APIRouter(
    prefix="/api/utilidades",
    tags=["Utilidades (Búsqueda Global y Etiquetas QR)"],
    dependencies=[Depends(get_current_user)],
)


@router.get("/buscar")
def busqueda_global(
    q: str = Query(..., min_length=1, max_length=80),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Búsqueda unificada rápida para la paleta de comandos (Ctrl+K), respetando RBAC."""
    termino = f"%{q.strip()}%"
    rol = (current_user.get("user") or {}).get("rol_nombre", "")

    productos = [
        dict(r)
        for r in db.execute(
            text("""
                SELECT p.id_producto, p.sku, p.codigo_barras, p.nombre,
                       COALESCE(SUM(i.stock_actual), 0) AS stock_actual
                FROM productos p
                LEFT JOIN inventario i ON i.id_producto = p.id_producto
                WHERE COALESCE(p.activo, 1) = 1
                  AND (p.nombre LIKE :q OR p.sku LIKE :q OR COALESCE(p.codigo_barras, '') LIKE :q)
                GROUP BY p.id_producto, p.sku, p.codigo_barras, p.nombre
                ORDER BY p.nombre ASC
                LIMIT 6
            """),
            {"q": termino},
        ).mappings().all()
    ]

    clientes = []
    if rol in ("ADMINISTRADOR", "GERENCIA", "VENTAS"):
        clientes = [
            dict(r)
            for r in db.execute(
                text("""
                    SELECT id_cliente, tipo_documento, numero_documento, nombre_razon_social
                    FROM clientes
                    WHERE estado = 1 AND (nombre_razon_social LIKE :q OR numero_documento LIKE :q)
                    ORDER BY nombre_razon_social ASC
                    LIMIT 5
                """),
                {"q": termino},
            ).mappings().all()
        ]

    proveedores = []
    if rol in ("ADMINISTRADOR", "GERENCIA", "COMPRAS"):
        proveedores = [
            dict(r)
            for r in db.execute(
                text("""
                    SELECT id_proveedor, razon_social, pais, moneda_preferida
                    FROM proveedores
                    WHERE estado = 1 AND (razon_social LIKE :q OR pais LIKE :q)
                    ORDER BY razon_social ASC
                    LIMIT 5
                """),
                {"q": termino},
            ).mappings().all()
        ]

    ventas = []
    if rol in ("ADMINISTRADOR", "GERENCIA", "VENTAS"):
        uid = (current_user.get("user") or {}).get("id_usuario")
        filtro_rol = "AND v.id_usuario = :uid" if rol == "VENTAS" else ""
        params = {"q": termino, "uid": uid}
        ventas = [
            dict(r)
            for r in db.execute(
                text(f"""
                    SELECT v.id_venta, v.numero_venta, v.fecha, v.total, v.estado,
                           c.nombre_razon_social AS cliente
                    FROM ventas v
                    LEFT JOIN clientes c ON c.id_cliente = v.id_cliente
                    WHERE (v.numero_venta LIKE :q OR COALESCE(c.nombre_razon_social, '') LIKE :q)
                      {filtro_rol}
                    ORDER BY v.fecha DESC
                    LIMIT 5
                """),
                params,
            ).mappings().all()
        ]

    return {
        "query": q.strip(),
        "productos": productos,
        "clientes": clientes,
        "proveedores": proveedores,
        "ventas": ventas,
    }


@router.get("/productos/{producto_id}/etiqueta-pdf")
def generar_etiqueta_producto_pdf(producto_id: int, db: Session = Depends(get_db)):
    """Genera una etiqueta térmica imprimible (100x55mm) con QR + Código de Barras Code128."""
    prod = db.execute(
        text("""
            SELECT p.id_producto, p.sku, p.codigo_barras, p.nombre,
                   COALESCE(c.nombre, 'General') AS categoria,
                   (SELECT hp.valor FROM historial_precios hp
                    WHERE hp.id_producto = p.id_producto AND hp.tipo_precio = 'VENTA'
                    ORDER BY hp.fecha_inicio DESC LIMIT 1) AS precio_venta
            FROM productos p
            LEFT JOIN categorias c ON c.id_categoria = p.id_categoria
            WHERE p.id_producto = :pid
        """),
        {"pid": producto_id},
    ).mappings().first()
    if not prod:
        raise HTTPException(404, "Producto no encontrado.")

    empresa = "VENTO ERP"
    try:
        emp = db.execute(text("SELECT valor FROM configuracion WHERE clave = 'nombre_empresa' LIMIT 1")).scalar()
        if emp:
            empresa = str(emp).strip()
    except Exception:
        pass

    w, h = 100 * mm, 55 * mm
    stream = BytesIO()
    c = rl_canvas.Canvas(stream, pagesize=(w, h))
    c.setTitle(f"Etiqueta {prod['sku']}")

    # Marco y cabecera corporativa
    c.setFillColor(colors.HexColor("#0F172A"))
    c.rect(0, h - 10 * mm, w, 10 * mm, stroke=0, fill=1)
    c.setFillColor(colors.HexColor("#0284C7"))
    c.rect(0, h - 11.2 * mm, w, 1.2 * mm, stroke=0, fill=1)

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(4 * mm, h - 6.6 * mm, empresa.upper()[:30])
    c.setFont("Courier-Bold", 8.5)
    c.drawRightString(w - 4 * mm, h - 6.6 * mm, str(prod["sku"]))

    # Nombre del producto + categoría
    c.setFillColor(colors.HexColor("#64748B"))
    c.setFont("Helvetica-Bold", 6.5)
    c.drawString(4 * mm, h - 15.5 * mm, str(prod["categoria"]).upper()[:32])

    nombre = str(prod["nombre"])
    c.setFillColor(colors.HexColor("#0F172A"))
    c.setFont("Helvetica-Bold", 9)
    c.drawString(4 * mm, h - 20.5 * mm, nombre[:31])
    if len(nombre) > 31:
        c.setFont("Helvetica", 8)
        c.drawString(4 * mm, h - 24.5 * mm, nombre[31:64])

    # Precio destacado
    precio = float(prod["precio_venta"] or 0)
    c.setFillColor(colors.HexColor("#EFF6FF"))
    c.roundRect(4 * mm, h - 35 * mm, 44 * mm, 9 * mm, 2 * mm, stroke=0, fill=1)
    c.setFillColor(colors.HexColor("#1D4ED8"))
    c.setFont("Helvetica-Bold", 13)
    c.drawString(6.5 * mm, h - 32.2 * mm, f"S/ {precio:,.2f}")

    # Código de barras Code128
    codigo_val = str(prod["codigo_barras"] or prod["sku"])
    bc = code128.Code128(codigo_val, barHeight=10 * mm, barWidth=0.82)
    bc.drawOn(c, 3.5 * mm, 6.5 * mm)
    c.setFillColor(colors.HexColor("#334155"))
    c.setFont("Courier-Bold", 7)
    c.drawString(6 * mm, 3.2 * mm, codigo_val)

    # Código QR vectorial a la derecha
    qr_payload = f"VENTO|{prod['sku']}|{codigo_val}|{precio:.2f}"
    qr_widget = qr.QrCodeWidget(qr_payload)
    bounds = qr_widget.getBounds()
    q_size = 28 * mm
    d = Drawing(q_size, q_size, transform=[q_size / (bounds[2] - bounds[0]), 0, 0, q_size / (bounds[3] - bounds[1]), 0, 0])
    d.add(qr_widget)
    d.drawOn(c, w - q_size - 4 * mm, 8 * mm)
    c.setFont("Helvetica", 6)
    c.setFillColor(colors.HexColor("#64748B"))
    c.drawCentredString(w - q_size / 2 - 4 * mm, 5 * mm, "ESCANEAR EN POS")

    c.showPage()
    c.save()
    stream.seek(0)
    return StreamingResponse(
        stream,
        media_type="application/pdf",
        headers={"Content-Disposition": f"inline; filename=etiqueta_{escape(prod['sku'])}.pdf"},
    )
