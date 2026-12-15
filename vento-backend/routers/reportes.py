from datetime import date, datetime, timedelta
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from database import get_db
from routers.auth import get_current_user, require_role
from routers.predicciones import obtener_resumen_abastecimiento_inteligente, predecir_demanda_arima
from services.reportes_excel import (
    generar_excel_auditoria,
    generar_excel_kardex,
    generar_excel_sarima,
    generar_excel_ventas,
)
from services.reportes_pdf import (
    generar_pdf_auditoria,
    generar_pdf_inventario,
    generar_pdf_sarima,
    generar_pdf_ventas,
)

router = APIRouter(
    prefix="/api/reportes",
    tags=["Reportes"],
    dependencies=[Depends(get_current_user), Depends(require_role(["ADMINISTRADOR", "GERENCIA"]))],
)

XLSX_MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def _empresa_actual(db: Session) -> str:
    try:
        val = db.execute(text("SELECT valor FROM configuracion WHERE clave = 'nombre_empresa' LIMIT 1")).scalar()
        if val:
            return str(val).strip()
    except Exception:
        pass
    return "VENTO S.A.C."


def _usuario_actual(current_user: dict) -> str:
    u = current_user.get("user") or {}
    return u.get("nombre_completo") or u.get("nombre") or u.get("email") or "Administración"


def _consultar_ventas_reporte(
    db: Session,
    fecha_desde: date | None,
    fecha_hasta: date | None,
    metodo: str | None,
    estado: str | None,
):
    if fecha_desde and fecha_hasta and fecha_desde > fecha_hasta:
        raise HTTPException(400, "La fecha inicial debe ser anterior a la fecha final.")

    filtros = ["1=1"]
    params: dict = {}
    if fecha_desde:
        filtros.append("v.fecha >= :desde")
        params["desde"] = datetime.combine(fecha_desde, datetime.min.time())
    if fecha_hasta:
        filtros.append("v.fecha < :hasta")
        params["hasta"] = datetime.combine(fecha_hasta + timedelta(days=1), datetime.min.time())
    if metodo:
        filtros.append("v.metodo_pago = :metodo")
        params["metodo"] = metodo
    if estado:
        filtros.append("v.estado = :estado")
        params["estado"] = estado
    where = " WHERE " + " AND ".join(filtros)

    ventas_rows = [
        dict(r)
        for r in db.execute(
            text(f"""
                SELECT
                    v.id_venta, v.numero_venta, v.fecha, v.metodo_pago,
                    v.subtotal, v.descuento, v.impuesto, v.total, v.estado, v.id_turno,
                    c.nombre_razon_social AS cliente, c.numero_documento AS cliente_doc,
                    a.nombre AS almacen, u.nombre_completo AS cajero,
                    COALESCE(det.costo_total, 0) AS costo_total
                FROM ventas v
                LEFT JOIN clientes c ON c.id_cliente = v.id_cliente
                LEFT JOIN almacenes a ON a.id_almacen = v.id_almacen
                LEFT JOIN usuarios u ON u.id_usuario = v.id_usuario
                LEFT JOIN (
                    SELECT id_venta, SUM(cantidad * costo_unitario) AS costo_total
                    FROM ventas_detalle GROUP BY id_venta
                ) det ON det.id_venta = v.id_venta
                {where}
                ORDER BY v.fecha DESC, v.id_venta DESC
            """),
            params,
        ).mappings().all()
    ]

    tendencia = [
        (str(r["dia"]), float(r["total"] or 0))
        for r in db.execute(
            text(f"""
                SELECT DATE(v.fecha) AS dia, SUM(v.total) AS total
                FROM ventas v
                {where} AND v.estado = 'EMITIDA'
                GROUP BY DATE(v.fecha)
                ORDER BY dia ASC
            """),
            params,
        ).mappings().all()
    ]

    por_metodo = [
        (r["metodo_pago"], float(r["total"] or 0))
        for r in db.execute(
            text(f"""
                SELECT v.metodo_pago, SUM(v.total) AS total
                FROM ventas v
                {where} AND v.estado = 'EMITIDA'
                GROUP BY v.metodo_pago
                ORDER BY total DESC
            """),
            params,
        ).mappings().all()
    ]

    por_almacen = [
        dict(r)
        for r in db.execute(
            text(f"""
                SELECT
                    COALESCE(a.nombre, 'Sin almacén') AS almacen,
                    COUNT(v.id_venta) AS ops,
                    SUM(v.total) AS total,
                    SUM(COALESCE(det.costo_total, 0)) AS costo
                FROM ventas v
                LEFT JOIN almacenes a ON a.id_almacen = v.id_almacen
                LEFT JOIN (
                    SELECT id_venta, SUM(cantidad * costo_unitario) AS costo_total
                    FROM ventas_detalle GROUP BY id_venta
                ) det ON det.id_venta = v.id_venta
                {where} AND v.estado = 'EMITIDA'
                GROUP BY a.id_almacen, a.nombre
                ORDER BY total DESC
            """),
            params,
        ).mappings().all()
    ]

    top_productos = [
        dict(r)
        for r in db.execute(
            text(f"""
                SELECT
                    p.sku, p.nombre AS producto,
                    COALESCE(cat.nombre, 'General') AS categoria,
                    SUM(vd.cantidad) AS unidades,
                    SUM(vd.cantidad * vd.precio_unitario) AS ingresos,
                    SUM(vd.cantidad * vd.costo_unitario) AS costo
                FROM ventas_detalle vd
                JOIN ventas v ON v.id_venta = vd.id_venta
                JOIN productos p ON p.id_producto = vd.id_producto
                LEFT JOIN categorias cat ON cat.id_categoria = p.id_categoria
                {where} AND v.estado = 'EMITIDA'
                GROUP BY p.id_producto, p.sku, p.nombre, cat.nombre
                ORDER BY ingresos DESC
                LIMIT 25
            """),
            params,
        ).mappings().all()
    ]

    if fecha_desde and fecha_hasta:
        periodo_txt = f"{fecha_desde.strftime('%d/%m/%Y')} al {fecha_hasta.strftime('%d/%m/%Y')}"
    elif fecha_desde:
        periodo_txt = f"Desde {fecha_desde.strftime('%d/%m/%Y')}"
    elif fecha_hasta:
        periodo_txt = f"Hasta {fecha_hasta.strftime('%d/%m/%Y')}"
    else:
        periodo_txt = "Histórico completo"

    return periodo_txt, ventas_rows, tendencia, por_metodo, por_almacen, top_productos


def _consultar_auditoria_reporte(db: Session):
    resumen_acciones = [
        (r["accion"], float(r["cnt"]))
        for r in db.execute(
            text("SELECT accion, COUNT(*) AS cnt FROM auditoria GROUP BY accion ORDER BY cnt DESC")
        ).mappings().all()
    ]
    resumen_tablas = [
        (r["tabla_afectada"], float(r["cnt"]))
        for r in db.execute(
            text("SELECT tabla_afectada, COUNT(*) AS cnt FROM auditoria GROUP BY tabla_afectada ORDER BY cnt DESC")
        ).mappings().all()
    ]
    turnos_descuadre = [
        dict(r)
        for r in db.execute(
            text("""
                SELECT t.id_turno, t.fecha_cierre, t.efectivo_esperado_cierre,
                       t.efectivo_contado, t.diferencia, t.observaciones_cierre,
                       u.nombre_completo AS cajero, a.nombre AS almacen
                FROM caja_turnos t
                LEFT JOIN usuarios u ON u.id_usuario = t.id_usuario
                LEFT JOIN almacenes a ON a.id_almacen = t.id_almacen
                WHERE t.estado = 'CERRADO' AND COALESCE(t.diferencia, 0) <> 0
                ORDER BY t.fecha_cierre DESC
                LIMIT 50
            """)
        ).mappings().all()
    ]
    anuladas = [
        dict(r)
        for r in db.execute(
            text("""
                SELECT v.id_venta, v.numero_venta, v.fecha, v.total,
                       c.nombre_razon_social AS cliente, a.nombre AS almacen, u.nombre_completo AS cajero
                FROM ventas v
                LEFT JOIN clientes c ON c.id_cliente = v.id_cliente
                LEFT JOIN almacenes a ON a.id_almacen = v.id_almacen
                LEFT JOIN usuarios u ON u.id_usuario = v.id_usuario
                WHERE v.estado = 'ANULADA'
                ORDER BY v.fecha DESC
                LIMIT 50
            """)
        ).mappings().all()
    ]
    mermas = [
        dict(r)
        for r in db.execute(
            text("""
                SELECT m.id_merma, m.fecha, m.cantidad, m.costo_unitario, m.motivo_detalle,
                       p.sku, p.nombre AS producto, tm.nombre AS tipo_merma,
                       a.nombre AS almacen, u.nombre_completo AS usuario
                FROM mermas m
                JOIN productos p ON p.id_producto = m.id_producto
                LEFT JOIN tipos_merma tm ON tm.id_tipo_merma = m.id_tipo_merma
                LEFT JOIN almacenes a ON a.id_almacen = m.id_almacen
                LEFT JOIN usuarios u ON u.id_usuario = m.id_usuario
                ORDER BY m.fecha DESC
                LIMIT 50
            """)
        ).mappings().all()
    ]
    eventos = [
        dict(r)
        for r in db.execute(
            text("""
                SELECT au.id_auditoria, au.fecha_hora, au.accion, au.tabla_afectada,
                       au.id_registro, au.valor_anterior, au.valor_nuevo,
                       u.nombre_completo AS usuario
                FROM auditoria au
                LEFT JOIN usuarios u ON u.id_usuario = au.id_usuario
                ORDER BY au.fecha_hora DESC, au.id_auditoria DESC
                LIMIT 250
            """)
        ).mappings().all()
    ]
    return resumen_acciones, resumen_tablas, turnos_descuadre, anuladas, mermas, eventos


def _resolver_producto_sarima(db: Session, producto_id: int | None) -> int:
    if producto_id:
        return producto_id
    pid = db.execute(
        text("""
            SELECT vd.id_producto
            FROM ventas_detalle vd
            JOIN ventas v ON v.id_venta = vd.id_venta
            JOIN productos p ON p.id_producto = vd.id_producto
            WHERE v.estado = 'EMITIDA' AND COALESCE(p.activo, 1) = 1
            GROUP BY vd.id_producto
            ORDER BY SUM(vd.cantidad) DESC
            LIMIT 1
        """)
    ).scalar()
    if not pid:
        pid = db.execute(text("SELECT id_producto FROM productos WHERE COALESCE(activo, 1) = 1 LIMIT 1")).scalar()
    if not pid:
        raise HTTPException(404, "No existen productos activos para analizar.")
    return int(pid)


@router.get("/kardex/excel")
def descargar_reporte_kardex_excel(db: Session = Depends(get_db)):
    """Genera el reporte ejecutivo de Kardex en Excel (Resumen Gráfico + Detalle)."""
    resultados = [
        dict(r)
        for r in db.execute(
            text("""
                SELECT
                    m.fecha, a.nombre AS almacen, p.sku, p.nombre AS producto,
                    m.tipo_movimiento, m.cantidad, m.stock_anterior, m.stock_posterior,
                    m.costo_unitario, u.nombre_completo AS usuario
                FROM movimientos_inventario m
                JOIN productos p ON m.id_producto = p.id_producto
                LEFT JOIN almacenes a ON a.id_almacen = m.id_almacen
                LEFT JOIN usuarios u ON m.id_usuario = u.id_usuario
                ORDER BY m.fecha DESC, m.id_movimiento DESC
            """)
        ).mappings().all()
    ]
    stream = generar_excel_kardex(_empresa_actual(db), resultados)
    return StreamingResponse(
        stream,
        media_type=XLSX_MIME,
        headers={"Content-Disposition": "attachment; filename=reporte_kardex.xlsx"},
    )


@router.get("/inventario/pdf")
def descargar_reporte_inventario_pdf(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    """Genera el reporte ejecutivo de Inventario y Valorización en PDF con gráficos vectoriales."""
    resultados = [
        dict(r)
        for r in db.execute(
            text("""
                SELECT
                    p.sku, p.nombre AS producto, v.almacen,
                    v.stock_actual, v.stock_disponible, v.punto_reorden,
                    p.costo_promedio_pen,
                    COALESCE(cat.nombre, 'General') AS categoria,
                    c.categoria AS abc
                FROM v_stock_disponible v
                JOIN productos p ON v.id_producto = p.id_producto
                LEFT JOIN categorias cat ON cat.id_categoria = p.id_categoria
                LEFT JOIN v_clasificacion_abc_vigente c ON p.id_producto = c.id_producto
                ORDER BY p.nombre ASC, v.almacen ASC
            """)
        ).mappings().all()
    ]

    cat_map: dict[str, float] = {}
    abc_seen: dict[str, str] = {}
    for r in resultados:
        val = float(r["stock_actual"] or 0) * float(r["costo_promedio_pen"] or 0)
        cat_map[r["categoria"]] = cat_map.get(r["categoria"], 0.0) + val
        if r["sku"] not in abc_seen:
            abc_seen[r["sku"]] = f"Clase {r['abc']}" if r.get("abc") else "Sin clasificar"

    por_categoria = sorted(cat_map.items(), key=lambda x: x[1], reverse=True)
    abc_counts: dict[str, float] = {}
    for cls in abc_seen.values():
        abc_counts[cls] = abc_counts.get(cls, 0.0) + 1.0
    por_abc = sorted(abc_counts.items(), key=lambda x: x[0])

    stream = generar_pdf_inventario(
        _empresa_actual(db), _usuario_actual(current_user), resultados, por_categoria, por_abc
    )
    return StreamingResponse(
        stream,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=reporte_inventario.pdf"},
    )


@router.get("/ventas/pdf")
def descargar_reporte_ventas_pdf(
    fecha_desde: date | None = None,
    fecha_hasta: date | None = None,
    metodo: Literal["EFECTIVO", "TARJETA", "TRANSFERENCIA", "CREDITO", "OTRO"] | None = None,
    estado: Literal["EMITIDA", "ANULADA"] | None = None,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Genera el reporte ejecutivo de Ventas Realizadas en PDF con tendencia y gráficos."""
    periodo_txt, ventas_rows, tendencia, por_metodo, por_almacen, top_productos = _consultar_ventas_reporte(
        db, fecha_desde, fecha_hasta, metodo, estado
    )
    stream = generar_pdf_ventas(
        _empresa_actual(db), _usuario_actual(current_user),
        periodo_txt, ventas_rows, tendencia, por_metodo, por_almacen, top_productos,
    )
    return StreamingResponse(
        stream,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=reporte_ventas.pdf"},
    )


@router.get("/ventas/excel")
def descargar_reporte_ventas_excel(
    fecha_desde: date | None = None,
    fecha_hasta: date | None = None,
    metodo: Literal["EFECTIVO", "TARJETA", "TRANSFERENCIA", "CREDITO", "OTRO"] | None = None,
    estado: Literal["EMITIDA", "ANULADA"] | None = None,
    db: Session = Depends(get_db),
):
    """Genera el libro Excel de Ventas Realizadas (3 hojas + gráficos nativos)."""
    periodo_txt, ventas_rows, tendencia, por_metodo, _, top_productos = _consultar_ventas_reporte(
        db, fecha_desde, fecha_hasta, metodo, estado
    )
    stream = generar_excel_ventas(
        _empresa_actual(db), periodo_txt, ventas_rows, tendencia, por_metodo, top_productos
    )
    return StreamingResponse(
        stream,
        media_type=XLSX_MIME,
        headers={"Content-Disposition": "attachment; filename=reporte_ventas.xlsx"},
    )


@router.get("/auditoria/pdf")
def descargar_reporte_auditoria_pdf(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    """Genera el Resumen Gerencial de Auditoría y Control Interno en PDF."""
    datos = _consultar_auditoria_reporte(db)
    stream = generar_pdf_auditoria(_empresa_actual(db), _usuario_actual(current_user), *datos)
    return StreamingResponse(
        stream,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=reporte_auditoria.pdf"},
    )


@router.get("/auditoria/excel")
def descargar_reporte_auditoria_excel(db: Session = Depends(get_db)):
    """Genera el libro Excel de Auditoría y Control Interno (3 hojas + gráficos)."""
    datos = _consultar_auditoria_reporte(db)
    stream = generar_excel_auditoria(_empresa_actual(db), *datos)
    return StreamingResponse(
        stream,
        media_type=XLSX_MIME,
        headers={"Content-Disposition": "attachment; filename=reporte_auditoria.xlsx"},
    )


@router.get("/sarima/pdf")
def descargar_reporte_sarima_pdf(
    producto_id: int | None = Query(None, gt=0),
    dias_proyeccion: int = Query(14, ge=7, le=60),
    nivel_servicio: float = Query(0.95, ge=0.80, le=0.99),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Genera el reporte ejecutivo de pronóstico IA (SARIMA/ARIMA) con curvas y plan ROP en PDF."""
    pid = _resolver_producto_sarima(db, producto_id)
    pronostico = predecir_demanda_arima(pid, dias_proyeccion, nivel_servicio, db)
    resumen_global = obtener_resumen_abastecimiento_inteligente(db)
    stream = generar_pdf_sarima(_empresa_actual(db), _usuario_actual(current_user), pronostico, resumen_global)
    sku = pronostico["producto"]["sku"]
    return StreamingResponse(
        stream,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=reporte_sarima_{sku}.pdf"},
    )


@router.get("/sarima/excel")
def descargar_reporte_sarima_excel(
    producto_id: int | None = Query(None, gt=0),
    dias_proyeccion: int = Query(14, ge=7, le=60),
    nivel_servicio: float = Query(0.95, ge=0.80, le=0.99),
    db: Session = Depends(get_db),
):
    """Genera el libro Excel de pronóstico IA (SARIMA/ARIMA) con curva nativa y alertas globales."""
    pid = _resolver_producto_sarima(db, producto_id)
    pronostico = predecir_demanda_arima(pid, dias_proyeccion, nivel_servicio, db)
    resumen_global = obtener_resumen_abastecimiento_inteligente(db)
    stream = generar_excel_sarima(_empresa_actual(db), pronostico, resumen_global)
    sku = pronostico["producto"]["sku"]
    return StreamingResponse(
        stream,
        media_type=XLSX_MIME,
        headers={"Content-Disposition": f"attachment; filename=reporte_sarima_{sku}.xlsx"},
    )
