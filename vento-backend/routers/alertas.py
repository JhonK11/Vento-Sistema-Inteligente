"""Centro de alertas operativas y notificaciones en tiempo real."""
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.orm import Session

from database import get_db
from routers.auth import get_current_user, require_role

router = APIRouter(
    prefix="/api/alertas",
    tags=["Alertas y Notificaciones"],
    dependencies=[Depends(get_current_user)],
)


class EstadoAlertaUpdate(BaseModel):
    estado: Literal["ABIERTA", "ATENDIDA", "DESCARTADA"]


@router.get("/resumen")
def resumen_alertas(db: Session = Depends(get_db)):
    try:
        row = db.execute(
            text("""
                SELECT
                    COUNT(*) AS total,
                    COALESCE(SUM(CASE WHEN estado = 'ABIERTA' THEN 1 ELSE 0 END), 0) AS abiertas,
                    COALESCE(SUM(CASE WHEN estado = 'ABIERTA' AND prioridad = 'CRITICA' THEN 1 ELSE 0 END), 0) AS criticas,
                    COALESCE(SUM(CASE WHEN estado = 'ABIERTA' AND prioridad = 'ALTA' THEN 1 ELSE 0 END), 0) AS altas,
                    COALESCE(SUM(CASE WHEN estado = 'ABIERTA' AND prioridad = 'MEDIA' THEN 1 ELSE 0 END), 0) AS medias
                FROM alertas
            """)
        ).mappings().first()
        return {k: int(v or 0) for k, v in dict(row).items()} if row else {
            "total": 0, "abiertas": 0, "criticas": 0, "altas": 0, "medias": 0
        }
    except Exception:
        return {"total": 0, "abiertas": 0, "criticas": 0, "altas": 0, "medias": 0}


@router.get("")
def listar_alertas(
    estado: Literal["ABIERTA", "ATENDIDA", "DESCARTADA", "TODAS"] = "ABIERTA",
    limit: int = Query(25, ge=1, le=100),
    db: Session = Depends(get_db),
):
    where = "" if estado == "TODAS" else "WHERE al.estado = :estado"
    params = {"limit": limit}
    if estado != "TODAS":
        params["estado"] = estado

    rows = db.execute(
        text(f"""
            SELECT
                al.id_alerta, al.tipo, al.prioridad, al.mensaje, al.estado, al.fecha,
                al.id_producto, p.sku, p.nombre AS producto,
                al.id_almacen, a.nombre AS almacen
            FROM alertas al
            LEFT JOIN productos p ON p.id_producto = al.id_producto
            LEFT JOIN almacenes a ON a.id_almacen = al.id_almacen
            {where}
            ORDER BY
                FIELD(al.prioridad, 'CRITICA', 'ALTA', 'MEDIA', 'BAJA'),
                al.fecha DESC
            LIMIT :limit
        """),
        params,
    ).mappings().all()
    return [dict(r) for r in rows]


@router.put(
    "/{id_alerta}/estado",
    dependencies=[Depends(require_role(["ADMINISTRADOR", "GERENCIA", "ALMACEN", "COMPRAS"]))],
)
def actualizar_estado_alerta(id_alerta: int, payload: EstadoAlertaUpdate, db: Session = Depends(get_db)):
    exists = db.execute(text("SELECT id_alerta FROM alertas WHERE id_alerta = :id"), {"id": id_alerta}).first()
    if not exists:
        raise HTTPException(404, "Alerta no encontrada.")
    db.execute(
        text("UPDATE alertas SET estado = :est WHERE id_alerta = :id"),
        {"est": payload.estado, "id": id_alerta},
    )
    db.commit()
    return {"status": "success", "id_alerta": id_alerta, "estado": payload.estado}
