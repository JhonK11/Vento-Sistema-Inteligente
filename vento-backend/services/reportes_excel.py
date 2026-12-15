"""Motor de reportes ejecutivos Excel (.xlsx) con diseño de hoja e impresión y gráficos nativos."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from io import BytesIO
from typing import Any, Sequence

from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

# Paleta corporativa consistente con PDFs
HEX_NAVY = "0F172A"
HEX_BLUE_DARK = "1E3A8A"
HEX_BLUE = "1D4ED8"
HEX_SKY = "0284C7"
HEX_SKY_SOFT = "E0F2FE"
HEX_SLATE_50 = "F8FAFC"
HEX_SLATE_100 = "F1F5F9"
HEX_SLATE_200 = "E2E8F0"
HEX_SLATE_300 = "CBD5E1"
HEX_SLATE_700 = "334155"
HEX_SLATE_900 = "0F172A"
HEX_GREEN_BG = "ECFDF5"
HEX_GREEN_FG = "047857"
HEX_AMBER_BG = "FFFBEB"
HEX_AMBER_FG = "B45309"
HEX_RED_BG = "FEF2F2"
HEX_RED_FG = "B91C1C"
HEX_PURPLE_BG = "F5F3FF"
HEX_PURPLE_FG = "6D28D9"

THIN_SIDE = Side(border_style="thin", color=HEX_SLATE_200)
MED_NAVY = Side(border_style="medium", color=HEX_BLUE_DARK)
BORDER_CELL = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
BORDER_TOTAL = Border(top=MED_NAVY, bottom=MED_NAVY, left=THIN_SIDE, right=THIN_SIDE)
BORDER_CARD = Border(
    top=Side(border_style="medium", color=HEX_BLUE),
    bottom=THIN_SIDE, left=THIN_SIDE, right=THIN_SIDE,
)

FMT_SOLES = '"S/ "#,##0.00'
FMT_DEC = "#,##0.00"
FMT_INT = "#,##0"
FMT_PCT = "0.0%"

STATUS_STYLES: dict[str, tuple[str, str]] = {
    "EMITIDA": (HEX_GREEN_BG, HEX_GREEN_FG),
    "OPTIMO": (HEX_GREEN_BG, HEX_GREEN_FG),
    "COMPRA": (HEX_GREEN_BG, HEX_GREEN_FG),
    "DEVOLUCION_VENTA": (HEX_SKY_SOFT, HEX_SKY),
    "TRASLADO_ENTRADA": (HEX_SKY_SOFT, HEX_SKY),
    "AJUSTE_ENTRADA": (HEX_SKY_SOFT, HEX_SKY),
    "INSERT": (HEX_GREEN_BG, HEX_GREEN_FG),
    "LOGIN": (HEX_SKY_SOFT, HEX_SKY),
    "MEDIA": (HEX_AMBER_BG, HEX_AMBER_FG),
    "REORDEN": (HEX_AMBER_BG, HEX_AMBER_FG),
    "UPDATE": (HEX_AMBER_BG, HEX_AMBER_FG),
    "VENTA": (HEX_SKY_SOFT, HEX_BLUE_DARK),
    "SOBRESTOCK": (HEX_PURPLE_BG, HEX_PURPLE_FG),
    "ALTA": (HEX_RED_BG, HEX_RED_FG),
    "CRITICO": (HEX_RED_BG, HEX_RED_FG),
    "AGOTADO": (HEX_RED_BG, HEX_RED_FG),
    "ANULADA": (HEX_RED_BG, HEX_RED_FG),
    "DELETE": (HEX_RED_BG, HEX_RED_FG),
    "MERMA": (HEX_RED_BG, HEX_RED_FG),
    "DEVOLUCION_COMPRA": (HEX_AMBER_BG, HEX_AMBER_FG),
    "TRASLADO_SALIDA": (HEX_AMBER_BG, HEX_AMBER_FG),
    "LOGIN_FALLIDO": (HEX_RED_BG, HEX_RED_FG),
}


def ahora_peru_str() -> str:
    return datetime.now(timezone(timedelta(hours=-5))).strftime("%d/%m/%Y %H:%M")


def _safe_str(cell, val: Any) -> None:
    cell.value = val
    if isinstance(val, str):
        cell.data_type = "s"  # Evita inyección de fórmulas en textos de usuario.


def _setup_print(ws, landscape: bool = True, title_row: int | None = None, gridlines: bool = True) -> None:
    ws.views.sheetView[0].showGridLines = gridlines
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE if landscape else ws.ORIENTATION_PORTRAIT
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.page_margins.left = 0.35
    ws.page_margins.right = 0.35
    ws.page_margins.top = 0.5
    ws.page_margins.bottom = 0.5
    ws.page_margins.header = 0.25
    ws.page_margins.footer = 0.25
    ws.oddFooter.left.text = "VENTO ERP — Reporte generado automáticamente"
    ws.oddFooter.right.text = "Página &P de &N"
    if title_row:
        ws.print_title_rows = f"{title_row}:{title_row}"


def _banner(ws, max_col: int, empresa: str, titulo: str, subtitulo: str) -> None:
    end_col = get_column_letter(max_col)
    ws.merge_cells(f"A1:{end_col}1")
    ws.merge_cells(f"A2:{end_col}2")

    c1 = ws["A1"]
    c1.value = f"{empresa.upper()}  —  {titulo}"
    c1.font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    c1.fill = PatternFill("solid", fgColor=HEX_NAVY)
    c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 30

    c2 = ws["A2"]
    c2.value = f"{subtitulo}   |   Generado: {ahora_peru_str()} (PE)"
    c2.font = Font(name="Calibri", size=9.5, italic=True, color="E2E8F0")
    c2.fill = PatternFill("solid", fgColor=HEX_BLUE_DARK)
    c2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 20


def _style_header_row(ws, row_idx: int, headers: Sequence[str], start_col: int = 1) -> None:
    ws.row_dimensions[row_idx].height = 24
    fill = PatternFill("solid", fgColor=HEX_BLUE_DARK)
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    align = Alignment(horizontal="center", vertical="center", wrap_text=True)
    for idx, text_h in enumerate(headers, start=start_col):
        cell = ws.cell(row=row_idx, column=idx, value=text_h)
        cell.font = font
        cell.fill = fill
        cell.alignment = align
        cell.border = BORDER_CELL


def _style_data_row(
    ws,
    row_idx: int,
    values: Sequence[Any],
    start_col: int = 1,
    num_formats: dict[int, str] | None = None,
    right_cols: set[int] | None = None,
    center_cols: set[int] | None = None,
    badge_cols: set[int] | None = None,
    zebra: bool = True,
) -> None:
    num_formats = num_formats or {}
    right_cols = right_cols or set()
    center_cols = center_cols or set()
    badge_cols = badge_cols or set()
    bg_default = HEX_SLATE_50 if (zebra and row_idx % 2 == 0) else "FFFFFF"
    ws.row_dimensions[row_idx].height = 19

    for offset, val in enumerate(values):
        col = start_col + offset
        cell = ws.cell(row=row_idx, column=col)
        _safe_str(cell, val)
        cell.font = Font(name="Calibri", size=9.5, color=HEX_SLATE_900)
        cell.fill = PatternFill("solid", fgColor=bg_default)
        cell.border = BORDER_CELL

        if col in right_cols:
            cell.alignment = Alignment(horizontal="right", vertical="center")
        elif col in center_cols:
            cell.alignment = Alignment(horizontal="center", vertical="center")
        else:
            cell.alignment = Alignment(horizontal="left", vertical="center")

        if col in num_formats and not isinstance(val, str):
            cell.number_format = num_formats[col]

        if col in badge_cols:
            key = str(val or "").strip().upper()
            if key in STATUS_STYLES:
                bg, fg = STATUS_STYLES[key]
                cell.fill = PatternFill("solid", fgColor=bg)
                cell.font = Font(name="Calibri", size=9.5, bold=True, color=fg)
                cell.alignment = Alignment(horizontal="center", vertical="center")


def _style_total_row(
    ws,
    row_idx: int,
    values: Sequence[Any],
    start_col: int = 1,
    num_formats: dict[int, str] | None = None,
    right_cols: set[int] | None = None,
) -> None:
    num_formats = num_formats or {}
    right_cols = right_cols or set()
    ws.row_dimensions[row_idx].height = 22
    fill = PatternFill("solid", fgColor=HEX_SLATE_200)
    font = Font(name="Calibri", size=10, bold=True, color=HEX_NAVY)
    for offset, val in enumerate(values):
        col = start_col + offset
        cell = ws.cell(row=row_idx, column=col, value=val)
        cell.fill = fill
        cell.font = font
        cell.border = BORDER_TOTAL
        cell.alignment = Alignment(horizontal="right" if col in right_cols else "left", vertical="center")
        if col in num_formats:
            cell.number_format = num_formats[col]


def _autosize_columns(ws, fixed_widths: dict[int, float] | None = None, min_w: float = 11, max_w: float = 42) -> None:
    fixed_widths = fixed_widths or {}
    for col_idx in range(1, ws.max_column + 1):
        letter = get_column_letter(col_idx)
        if col_idx in fixed_widths:
            ws.column_dimensions[letter].width = fixed_widths[col_idx]
            continue
        best = min_w
        for row_idx in range(3, ws.max_row + 1):
            val = ws.cell(row=row_idx, column=col_idx).value
            if val is None:
                continue
            s = str(val)
            if s.startswith("="):
                continue
            best = max(best, min(max_w, len(s) + 3.5))
        ws.column_dimensions[letter].width = best


def _kpi_block(ws, start_row: int, cards: list[tuple[str, Any, str | None]]) -> None:
    """Inserta tarjetas KPI en 2 filas (etiqueta + valor grande) ocupando pares de columnas."""
    ws.row_dimensions[start_row].height = 18
    ws.row_dimensions[start_row + 1].height = 26
    for idx, (label, val, num_fmt) in enumerate(cards):
        c1 = idx * 2 + 1
        c2 = c1 + 1
        ws.merge_cells(start_row=start_row, start_column=c1, end_row=start_row, end_column=c2)
        ws.merge_cells(start_row=start_row + 1, start_column=c1, end_row=start_row + 1, end_column=c2)
        lbl_cell = ws.cell(row=start_row, column=c1, value=label.upper())
        lbl_cell.font = Font(name="Calibri", size=8.5, bold=True, color=HEX_SLATE_700)
        lbl_cell.fill = PatternFill("solid", fgColor=HEX_SLATE_100)
        lbl_cell.alignment = Alignment(horizontal="center", vertical="center")

        val_cell = ws.cell(row=start_row + 1, column=c1, value=val)
        val_cell.font = Font(name="Calibri", size=13, bold=True, color=HEX_NAVY)
        val_cell.fill = PatternFill("solid", fgColor=HEX_SLATE_50)
        val_cell.alignment = Alignment(horizontal="center", vertical="center")
        if num_fmt and not isinstance(val, str):
            val_cell.number_format = num_fmt

        for col in (c1, c2):
            ws.cell(row=start_row, column=col).border = BORDER_CARD
            ws.cell(row=start_row + 1, column=col).border = BORDER_CELL


def _save_wb(wb: Workbook) -> BytesIO:
    stream = BytesIO()
    wb.save(stream)
    stream.seek(0)
    return stream


# ---------------------------------------------------------------------------
# 1. Excel: Kardex Valorizado (Resumen Gráfico + Detalle)
# ---------------------------------------------------------------------------

def generar_excel_kardex(empresa: str, movimientos: list[dict[str, Any]]) -> BytesIO:
    wb = Workbook()

    # Hoja 1: Resumen Ejecutivo con gráficos nativos
    ws_res = wb.active
    ws_res.title = "Resumen Kardex"
    _banner(ws_res, 8, empresa, "REPORTE EJECUTIVO DE KARDEX VALORIZADO", "Resumen de entradas, salidas y trazabilidad de almacenes")

    tot_movs = len(movimientos)
    entradas = [m for m in movimientos if m["tipo_movimiento"] in ("COMPRA", "DEVOLUCION_VENTA", "AJUSTE_ENTRADA", "TRASLADO_ENTRADA")]
    salidas = [m for m in movimientos if m not in entradas]
    val_entradas = sum(float(m["cantidad"] or 0) * float(m["costo_unitario"] or 0) for m in entradas)
    val_salidas = sum(float(m["cantidad"] or 0) * float(m["costo_unitario"] or 0) for m in salidas)

    _kpi_block(ws_res, 4, [
        ("Total Movimientos", tot_movs, FMT_INT),
        ("Entradas Valorizadas", val_entradas, FMT_SOLES),
        ("Salidas Valorizadas", val_salidas, FMT_SOLES),
        ("Registros Salida / Venta", len(salidas), FMT_INT),
    ])

    # Tabla agregada por tipo de movimiento
    por_tipo: dict[str, dict[str, float]] = {}
    for m in movimientos:
        t = m["tipo_movimiento"]
        g = por_tipo.setdefault(t, {"ops": 0, "uds": 0.0, "val": 0.0})
        g["ops"] += 1
        g["uds"] += float(m["cantidad"] or 0)
        g["val"] += float(m["cantidad"] or 0) * float(m["costo_unitario"] or 0)

    _style_header_row(ws_res, 7, ["Tipo de Movimiento", "Operaciones", "Unidades", "Valorizado (S/)"])
    r = 8
    for tipo, g in sorted(por_tipo.items(), key=lambda x: x[1]["val"], reverse=True):
        _style_data_row(
            ws_res, r, [tipo, g["ops"], g["uds"], g["val"]],
            num_formats={2: FMT_INT, 3: FMT_DEC, 4: FMT_SOLES},
            right_cols={2, 3, 4}, badge_cols={1},
        )
        r += 1
    if r > 8:
        _style_total_row(
            ws_res, r, ["TOTAL", f"=SUM(B8:B{r-1})", f"=SUM(C8:C{r-1})", f"=SUM(D8:D{r-1})"],
            num_formats={2: FMT_INT, 3: FMT_DEC, 4: FMT_SOLES}, right_cols={2, 3, 4},
        )
        # Gráfico de Barras Valorizado por Tipo
        bar = BarChart()
        bar.type = "col"
        bar.style = 10
        bar.title = "Valorizado por Tipo de Movimiento (S/)"
        bar.y_axis.title = "Soles (PEN)"
        bar.legend = None
        data_ref = Reference(ws_res, min_col=4, min_row=7, max_row=r - 1)
        cats_ref = Reference(ws_res, min_col=1, min_row=8, max_row=r - 1)
        bar.add_data(data_ref, titles_from_data=True)
        bar.set_categories(cats_ref)
        bar.width = 16
        bar.height = 10
        ws_res.add_chart(bar, "F7")

    _autosize_columns(ws_res, fixed_widths={1: 24, 2: 14, 3: 15, 4: 18, 5: 4, 6: 18, 7: 18, 8: 18})
    _setup_print(ws_res, landscape=True, gridlines=False)

    # Hoja 2: Kardex Detallado
    ws = wb.create_sheet("Kardex Detallado")
    _banner(ws, 11, empresa, "KARDEX DETALLADO DE MOVIMIENTOS DE INVENTARIO", "Control cronológico con saldos anterior y posterior verificados por trigger")
    headers = [
        "Fecha y Hora", "Almacén", "SKU", "Producto", "Tipo Movimiento",
        "Cantidad", "Stock Ant.", "Stock Post.", "Costo Unit. (S/)", "Valor Total (S/)", "Responsable",
    ]
    _style_header_row(ws, 4, headers)
    r = 5
    for m in movimientos:
        fec = m["fecha"].strftime("%Y-%m-%d %H:%M:%S") if hasattr(m["fecha"], "strftime") else str(m["fecha"] or "")
        qty = float(m["cantidad"] or 0)
        cu = float(m["costo_unitario"] or 0)
        _style_data_row(
            ws, r,
            [
                fec, m.get("almacen") or "-", m["sku"], m["producto"], m["tipo_movimiento"],
                qty, float(m.get("stock_anterior") or 0), float(m.get("stock_posterior") or 0),
                cu, round(qty * cu, 2), m.get("usuario") or "-",
            ],
            num_formats={6: FMT_DEC, 7: FMT_DEC, 8: FMT_DEC, 9: FMT_SOLES, 10: FMT_SOLES},
            right_cols={6, 7, 8, 9, 10}, center_cols={1, 3}, badge_cols={5},
        )
        r += 1
    if r > 5:
        _style_total_row(
            ws, r, ["TOTAL", f"{r-5} registros", "", "", "", f"=SUM(F5:F{r-1})", "", "", "", f"=SUM(J5:J{r-1})", ""],
            num_formats={6: FMT_DEC, 10: FMT_SOLES}, right_cols={6, 10},
        )
    ws.freeze_panes = "A5"
    ws.auto_filter.ref = f"A4:K{max(4, r - 1)}"
    _autosize_columns(ws, fixed_widths={1: 20, 2: 24, 3: 12, 4: 34, 5: 20, 6: 12, 7: 12, 8: 12, 9: 15, 10: 16, 11: 20})
    _setup_print(ws, landscape=True, title_row=4)
    return _save_wb(wb)


# ---------------------------------------------------------------------------
# 2. Excel: Ventas Realizadas y Rentabilidad (3 hojas + 3 gráficos nativos)
# ---------------------------------------------------------------------------

def generar_excel_ventas(
    empresa: str,
    periodo_txt: str,
    ventas_rows: list[dict[str, Any]],
    tendencia: list[tuple[str, float]],
    por_metodo: list[tuple[str, float]],
    top_productos: list[dict[str, Any]],
) -> BytesIO:
    wb = Workbook()
    emitidas = [v for v in ventas_rows if v["estado"] == "EMITIDA"]
    anuladas = [v for v in ventas_rows if v["estado"] != "EMITIDA"]
    total_v = sum(float(v["total"] or 0) for v in emitidas)
    total_c = sum(float(v.get("costo_total") or 0) for v in emitidas)
    util = total_v - total_c
    margen = (util / total_v) if total_v > 0 else 0.0

    # Hoja 1: Resumen Comercial + Gráficos
    ws_r = wb.active
    ws_r.title = "Resumen Comercial"
    _banner(ws_r, 10, empresa, "REPORTE EJECUTIVO DE VENTAS REALIZADAS", f"Período: {periodo_txt} • Análisis de ingresos, utilidad y medios de pago")
    _kpi_block(ws_r, 4, [
        ("Ingresos Emitidos", total_v, FMT_SOLES),
        ("Utilidad Bruta", util, FMT_SOLES),
        ("Margen Bruto %", margen, FMT_PCT),
        ("Ventas Emitidas", len(emitidas), FMT_INT),
        ("Ventas Anuladas", len(anuladas), FMT_INT),
    ])

    # Tabla Tendencia Diaria (cols A-B)
    _style_header_row(ws_r, 7, ["Fecha", "Ingresos (S/)"], start_col=1)
    rt = 8
    for fec, tot in tendencia:
        _style_data_row(ws_r, rt, [fec, tot], num_formats={2: FMT_SOLES}, right_cols={2}, center_cols={1})
        rt += 1

    # Tabla por Método de Pago (cols D-E)
    _style_header_row(ws_r, 7, ["Método de Pago", "Total (S/)"], start_col=4)
    rm = 8
    for met, tot in por_metodo:
        _style_data_row(ws_r, rm, [met, tot], start_col=4, num_formats={5: FMT_SOLES}, right_cols={5}, center_cols={4})
        rm += 1

    if rt > 8:
        line = LineChart()
        line.title = "Tendencia Diaria de Ventas (S/)"
        line.style = 10
        line.y_axis.title = "Soles (PEN)"
        line.legend = None
        line.add_data(Reference(ws_r, min_col=2, min_row=7, max_row=rt - 1), titles_from_data=True)
        line.set_categories(Reference(ws_r, min_col=1, min_row=8, max_row=rt - 1))
        line.series[0].graphicalProperties.line.width = 24000
        line.width = 16
        line.height = 10
        ws_r.add_chart(line, "G7")

    if rm > 8:
        pie = PieChart()
        pie.title = "Participación por Método de Pago"
        pie.add_data(Reference(ws_r, min_col=5, min_row=7, max_row=rm - 1), titles_from_data=True)
        pie.set_categories(Reference(ws_r, min_col=4, min_row=8, max_row=rm - 1))
        pie.dataLabels = DataLabelList()
        pie.dataLabels.showPercent = True
        pie.width = 14
        pie.height = 9.5
        ws_r.add_chart(pie, "G23")

    _autosize_columns(ws_r, fixed_widths={1: 15, 2: 16, 3: 4, 4: 18, 5: 16, 6: 4, 7: 16, 8: 16, 9: 16, 10: 16})
    _setup_print(ws_r, landscape=True, gridlines=False)

    # Hoja 2: Detalle de Ventas
    ws_d = wb.create_sheet("Detalle de Ventas")
    _banner(ws_d, 13, empresa, "REGISTRO DETALLADO DE VENTAS", f"Período: {periodo_txt}")
    _style_header_row(ws_d, 4, [
        "Comprobante", "Fecha y Hora", "Cliente", "Documento", "Almacén", "Cajero",
        "Turno", "Método", "Subtotal (S/)", "Total (S/)", "Costo (S/)", "Utilidad (S/)", "Estado",
    ])
    r = 5
    for v in ventas_rows:
        fec = v["fecha"].strftime("%Y-%m-%d %H:%M") if hasattr(v["fecha"], "strftime") else str(v["fecha"] or "")[:16]
        tot = float(v["total"] or 0)
        cst = float(v.get("costo_total") or 0)
        ut = tot - cst if v["estado"] == "EMITIDA" else 0.0
        _style_data_row(
            ws_d, r,
            [
                v["numero_venta"], fec, v.get("cliente") or "Cliente General", v.get("cliente_doc") or "-",
                v.get("almacen") or "-", v.get("cajero") or "-",
                f"#{v['id_turno']}" if v.get("id_turno") else "Sin turno",
                v["metodo_pago"], float(v["subtotal"] or 0), tot, cst, ut, v["estado"],
            ],
            num_formats={9: FMT_SOLES, 10: FMT_SOLES, 11: FMT_SOLES, 12: FMT_SOLES},
            right_cols={9, 10, 11, 12}, center_cols={2, 4, 7, 8}, badge_cols={13},
        )
        r += 1
    if r > 5:
        _style_total_row(
            ws_d, r,
            ["TOTALES", f"{len(emitidas)} emitidas", "", "", "", "", "", "",
             f"=SUM(I5:I{r-1})", f"=SUM(J5:J{r-1})", f"=SUM(K5:K{r-1})", f"=SUM(L5:L{r-1})", ""],
            num_formats={9: FMT_SOLES, 10: FMT_SOLES, 11: FMT_SOLES, 12: FMT_SOLES},
            right_cols={9, 10, 11, 12},
        )
    ws_d.freeze_panes = "A5"
    ws_d.auto_filter.ref = f"A4:M{max(4, r - 1)}"
    _autosize_columns(ws_d, fixed_widths={1: 18, 2: 18, 3: 28, 4: 13, 5: 22, 6: 18, 7: 11, 8: 15, 9: 14, 10: 14, 11: 14, 12: 14, 13: 12})
    _setup_print(ws_d, landscape=True, title_row=4)

    # Hoja 3: Top Productos
    ws_p = wb.create_sheet("Top Productos")
    _banner(ws_p, 8, empresa, "RANKING DE PRODUCTOS MÁS VENDIDOS", f"Período: {periodo_txt}")
    _style_header_row(ws_p, 4, ["SKU", "Producto", "Categoría", "Unidades", "Ingresos (S/)", "Costo (S/)", "Utilidad (S/)", "Margen %"])
    rp = 5
    for p in top_productos:
        ing = float(p["ingresos"] or 0)
        cst = float(p["costo"] or 0)
        uti = ing - cst
        mg = (uti / ing) if ing > 0 else 0.0
        _style_data_row(
            ws_p, rp,
            [p["sku"], p["producto"], p.get("categoria") or "General", float(p["unidades"] or 0), ing, cst, uti, mg],
            num_formats={4: FMT_DEC, 5: FMT_SOLES, 6: FMT_SOLES, 7: FMT_SOLES, 8: FMT_PCT},
            right_cols={4, 5, 6, 7, 8}, center_cols={1},
        )
        rp += 1
    if rp > 5:
        bar_p = BarChart()
        bar_p.type = "bar"
        bar_p.style = 11
        bar_p.title = "Top 10 Productos por Ingresos (S/)"
        bar_p.legend = None
        top_end = min(rp - 1, 14)
        bar_p.add_data(Reference(ws_p, min_col=5, min_row=4, max_row=top_end), titles_from_data=True)
        bar_p.set_categories(Reference(ws_p, min_col=2, min_row=5, max_row=top_end))
        bar_p.width = 16
        bar_p.height = 11
        ws_p.add_chart(bar_p, "A" + str(rp + 2))
    ws_p.freeze_panes = "A5"
    _autosize_columns(ws_p, fixed_widths={1: 12, 2: 36, 3: 20, 4: 12, 5: 15, 6: 15, 7: 15, 8: 12})
    _setup_print(ws_p, landscape=True, title_row=4)
    return _save_wb(wb)


# ---------------------------------------------------------------------------
# 3. Excel: Resumen de Auditoría y Control Interno (3 hojas + gráficos)
# ---------------------------------------------------------------------------

def generar_excel_auditoria(
    empresa: str,
    resumen_acciones: list[tuple[str, float]],
    resumen_tablas: list[tuple[str, float]],
    turnos_descuadre: list[dict[str, Any]],
    anuladas: list[dict[str, Any]],
    mermas: list[dict[str, Any]],
    eventos: list[dict[str, Any]],
) -> BytesIO:
    wb = Workbook()

    # Hoja 1: Resumen de Auditoría
    ws_r = wb.active
    ws_r.title = "Resumen Auditoría"
    _banner(ws_r, 10, empresa, "RESUMEN GERENCIAL DE AUDITORÍA Y CONTROL INTERNO", "Bitácora de triggers MySQL, control de arqueos, anulaciones y mermas")
    tot_ev = int(sum(v for _, v in resumen_acciones))
    costo_m = sum(float(m.get("cantidad") or 0) * float(m.get("costo_unitario") or 0) for m in mermas)
    _kpi_block(ws_r, 4, [
        ("Eventos Auditados", tot_ev, FMT_INT),
        ("Arqueos con Diferencia", len(turnos_descuadre), FMT_INT),
        ("Ventas Anuladas", len(anuladas), FMT_INT),
        ("Mermas Valorizadas", costo_m, FMT_SOLES),
    ])

    _style_header_row(ws_r, 7, ["Tabla Afectada", "Eventos"], start_col=1)
    rt = 8
    for tbl, cnt in resumen_tablas:
        _style_data_row(ws_r, rt, [tbl, int(cnt)], num_formats={2: FMT_INT}, right_cols={2})
        rt += 1

    _style_header_row(ws_r, 7, ["Tipo de Acción", "Eventos"], start_col=4)
    ra = 8
    for acc, cnt in resumen_acciones:
        _style_data_row(ws_r, ra, [acc, int(cnt)], start_col=4, num_formats={5: FMT_INT}, right_cols={5}, badge_cols={4})
        ra += 1

    if rt > 8:
        bar = BarChart()
        bar.type = "col"
        bar.style = 10
        bar.title = "Eventos de Auditoría por Tabla"
        bar.legend = None
        bar.add_data(Reference(ws_r, min_col=2, min_row=7, max_row=rt - 1), titles_from_data=True)
        bar.set_categories(Reference(ws_r, min_col=1, min_row=8, max_row=rt - 1))
        bar.width = 15
        bar.height = 9.5
        ws_r.add_chart(bar, "G7")

    if ra > 8:
        pie = PieChart()
        pie.title = "Distribución por Acción"
        pie.add_data(Reference(ws_r, min_col=5, min_row=7, max_row=ra - 1), titles_from_data=True)
        pie.set_categories(Reference(ws_r, min_col=4, min_row=8, max_row=ra - 1))
        pie.dataLabels = DataLabelList()
        pie.dataLabels.showPercent = True
        pie.width = 14
        pie.height = 9
        ws_r.add_chart(pie, "G22")

    _autosize_columns(ws_r, fixed_widths={1: 24, 2: 12, 3: 4, 4: 18, 5: 12, 6: 4, 7: 16, 8: 16, 9: 16, 10: 16})
    _setup_print(ws_r, landscape=True, gridlines=False)

    # Hoja 2: Control de Arqueos y Excepciones
    ws_ex = wb.create_sheet("Arqueos y Excepciones")
    _banner(ws_ex, 8, empresa, "CONTROL DE ARQUEOS DE CAJA, ANULACIONES Y MERMAS", "Incidencias relevantes para revisión gerencial")
    _style_header_row(ws_ex, 4, ["Turno", "Fecha Cierre", "Cajero", "Almacén", "Esperado (S/)", "Contado (S/)", "Diferencia (S/)", "Observación"])
    r = 5
    for t in turnos_descuadre:
        fc = t["fecha_cierre"].strftime("%Y-%m-%d %H:%M") if hasattr(t["fecha_cierre"], "strftime") else str(t["fecha_cierre"] or "")[:16]
        _style_data_row(
            ws_ex, r,
            [f"#{t['id_turno']}", fc, t.get("cajero") or "-", t.get("almacen") or "-",
             float(t["efectivo_esperado_cierre"] or 0), float(t["efectivo_contado"] or 0),
             float(t["diferencia"] or 0), t.get("observaciones_cierre") or "—"],
            num_formats={5: FMT_SOLES, 6: FMT_SOLES, 7: FMT_SOLES}, right_cols={5, 6, 7}, center_cols={1, 2},
        )
        r += 1
    if r == 5:
        _style_data_row(ws_ex, r, ["—", "—", "Sin diferencias de arqueo", "—", 0.0, 0.0, 0.0, "Todos los cierres cuadrados"],
                        num_formats={5: FMT_SOLES, 6: FMT_SOLES, 7: FMT_SOLES}, right_cols={5, 6, 7})
        r += 1

    r += 1
    _style_header_row(ws_ex, r, ["Tipo", "Fecha", "Referencia", "Detalle", "Almacén", "Responsable", "Impacto (S/)", "Estado"])
    r += 1
    for a in anuladas:
        fec = a["fecha"].strftime("%Y-%m-%d %H:%M") if hasattr(a["fecha"], "strftime") else str(a["fecha"] or "")[:16]
        _style_data_row(
            ws_ex, r,
            ["ANULADA", fec, a["numero_venta"], f"Cliente: {a.get('cliente') or 'General'}",
             a.get("almacen") or "-", a.get("cajero") or "-", float(a["total"] or 0), "ANULADA"],
            num_formats={7: FMT_SOLES}, right_cols={7}, center_cols={2}, badge_cols={1, 8},
        )
        r += 1
    for m in mermas:
        fec = m["fecha"].strftime("%Y-%m-%d %H:%M") if hasattr(m["fecha"], "strftime") else str(m["fecha"] or "")[:16]
        imp = float(m["cantidad"] or 0) * float(m["costo_unitario"] or 0)
        _style_data_row(
            ws_ex, r,
            ["MERMA", fec, m.get("sku") or f"M-{m['id_merma']}",
             f"{m.get('producto') or ''} ({m.get('tipo_merma') or 'merma'}): {m.get('motivo_detalle') or ''}",
             m.get("almacen") or "-", m.get("usuario") or "-", imp, "CRITICO"],
            num_formats={7: FMT_SOLES}, right_cols={7}, center_cols={2}, badge_cols={1, 8},
        )
        r += 1
    _autosize_columns(ws_ex, fixed_widths={1: 12, 2: 18, 3: 18, 4: 38, 5: 22, 6: 18, 7: 15, 8: 26})
    _setup_print(ws_ex, landscape=True, title_row=4)

    # Hoja 3: Bitácora Completa
    ws_b = wb.create_sheet("Bitácora Completa")
    _banner(ws_b, 8, empresa, "BITÁCORA DE AUDITORÍA EN BASE DE DATOS", "Registros generados automáticamente por triggers de integridad")
    _style_header_row(ws_b, 4, ["ID", "Fecha y Hora", "Usuario", "Acción", "Tabla Afectada", "ID Reg.", "Valor Anterior", "Valor Nuevo"])
    rb = 5
    for e in eventos:
        fh = e["fecha_hora"].strftime("%Y-%m-%d %H:%M:%S") if hasattr(e["fecha_hora"], "strftime") else str(e["fecha_hora"] or "")[:19]
        _style_data_row(
            ws_b, rb,
            [e["id_auditoria"], fh, e.get("usuario") or "Sistema", e["accion"],
             e["tabla_afectada"], e.get("id_registro") or "",
             str(e.get("valor_anterior") or "—")[:200], str(e.get("valor_nuevo") or "—")[:200]],
            center_cols={1, 2, 6}, badge_cols={4},
        )
        rb += 1
    ws_b.freeze_panes = "A5"
    ws_b.auto_filter.ref = f"A4:H{max(4, rb - 1)}"
    _autosize_columns(ws_b, fixed_widths={1: 10, 2: 20, 3: 18, 4: 14, 5: 22, 6: 10, 7: 38, 8: 38})
    _setup_print(ws_b, landscape=True, title_row=4)
    return _save_wb(wb)


# ---------------------------------------------------------------------------
# 4. Excel: Plan de Compras Sugeridas (compatible con test A7='Prioridad' y B3=presupuesto)
# ---------------------------------------------------------------------------

def generar_excel_plan_compras(empresa: str, plan: dict[str, Any]) -> BytesIO:
    resumen = plan["resumen"]
    sugerencias = plan["sugerencias_compra"]

    wb = Workbook()
    ws = wb.active
    ws.title = "Plan de abastecimiento"

    # Filas 1-5: Metadatos preservando B3 = inversion_total_estimada_pen y A7 = 'Prioridad'
    ws.append(["Plan de compras sugeridas", "Corte", resumen["fecha_corte"], "", empresa.upper(), "", "", "", "", ""])
    ws.append(["Cobertura adicional (días)", resumen["cobertura_dias"], "", "Productos en alerta", resumen["total_productos_en_alerta"]])
    ws.append(["Presupuesto conocido (PEN)", resumen["inversion_total_estimada_pen"], "", "Prioridad ALTA (Críticos)", resumen["productos_criticos"]])
    ws.append(["Propuestas sin costo (excluidas del presupuesto)", resumen["productos_sin_costo"]])
    ws.append(["Productos sin ventas (sin pedido automático)", resumen["productos_sin_ventas"]])
    ws.append([])

    # Estilizar encabezado corporativo filas 1-5
    ws.row_dimensions[1].height = 26
    for col in range(1, 11):
        c = ws.cell(row=1, column=col)
        c.fill = PatternFill("solid", fgColor=HEX_NAVY)
        c.font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        c.alignment = Alignment(vertical="center")
    for r_meta in range(2, 6):
        ws.row_dimensions[r_meta].height = 19
        ws.cell(r_meta, 1).font = Font(name="Calibri", size=9.5, bold=True, color=HEX_SLATE_700)
        ws.cell(r_meta, 1).fill = PatternFill("solid", fgColor=HEX_SLATE_100)
        ws.cell(r_meta, 2).font = Font(name="Calibri", size=10, bold=True, color=HEX_NAVY)
        ws.cell(r_meta, 2).fill = PatternFill("solid", fgColor=HEX_SLATE_50)
        ws.cell(r_meta, 2).alignment = Alignment(horizontal="right", vertical="center")
        ws.cell(r_meta, 1).border = BORDER_CELL
        ws.cell(r_meta, 2).border = BORDER_CELL
    ws.cell(3, 2).number_format = FMT_SOLES
    for r_meta in (2, 3):
        ws.cell(r_meta, 4).font = Font(name="Calibri", size=9.5, bold=True, color=HEX_SLATE_700)
        ws.cell(r_meta, 4).fill = PatternFill("solid", fgColor=HEX_SLATE_100)
        ws.cell(r_meta, 5).font = Font(name="Calibri", size=10, bold=True, color=HEX_NAVY)
        ws.cell(r_meta, 5).fill = PatternFill("solid", fgColor=HEX_SLATE_50)
        ws.cell(r_meta, 4).border = BORDER_CELL
        ws.cell(r_meta, 5).border = BORDER_CELL

    # Fila 7: Cabecera principal (A7 == 'Prioridad')
    _style_header_row(ws, 7, [
        "Prioridad", "SKU", "Producto", "Stock disponible", "ROP",
        "Stock de seguridad", "Proveedor", "Entrega (días)", "Cantidad sugerida", "Inversión PEN",
    ])

    r = 8
    for item in sugerencias:
        inv_val = item["costo_estimado_pen"] if item["costo_conocido"] else "Por confirmar"
        _style_data_row(
            ws, r,
            [
                item["prioridad"], item["sku"], item["producto"], item["stock_disponible"],
                item["punto_reorden"], item["stock_seguridad"], item["proveedor"],
                item["lead_time_dias"], item["cantidad_sugerida"], inv_val,
            ],
            num_formats={4: FMT_DEC, 5: FMT_DEC, 6: FMT_DEC, 8: FMT_INT, 9: FMT_INT, 10: FMT_SOLES},
            right_cols={4, 5, 6, 8, 9, 10}, center_cols={2}, badge_cols={1},
        )
        r += 1

    if r > 8:
        _style_total_row(
            ws, r,
            ["TOTAL", f"{len(sugerencias)} SKUs", "", f"=SUM(D8:D{r-1})", "", "", "", "", f"=SUM(I8:I{r-1})", f"=SUM(J8:J{r-1})"],
            num_formats={4: FMT_DEC, 9: FMT_INT, 10: FMT_SOLES}, right_cols={4, 9, 10},
        )

    ws.freeze_panes = "D8"
    ws.auto_filter.ref = f"A7:J{max(7, r - 1)}"
    _autosize_columns(ws, fixed_widths={1: 14, 2: 12, 3: 38, 4: 16, 5: 12, 6: 16, 7: 28, 8: 14, 9: 16, 10: 18})
    _setup_print(ws, landscape=True, title_row=7)

    # Hoja 2: Resumen Gráfico IA (solo con gráficos nativos si hay sugerencias)
    ws_g = wb.create_sheet("Resumen Gráfico IA")
    _banner(ws_g, 10, empresa, "RESUMEN GRÁFICO — PLAN DE REPOSICIÓN ROP", f"Corte: {resumen['fecha_corte']} • Cobertura: {resumen['cobertura_dias']} días")
    _kpi_block(ws_g, 4, [
        ("SKUs en Alerta", resumen["total_productos_en_alerta"], FMT_INT),
        ("Críticos (ALTA)", resumen["productos_criticos"], FMT_INT),
        ("Inversión Total", resumen["inversion_total_estimada_pen"], FMT_SOLES),
        ("Sin Ventas", resumen["productos_sin_ventas"], FMT_INT),
    ])

    _style_header_row(ws_g, 7, ["SKU", "Stock Disp.", "ROP", "Inversión (S/)"], start_col=1)
    rg = 8
    for item in sugerencias[:12]:
        _style_data_row(
            ws_g, rg,
            [item["sku"], float(item["stock_disponible"]), float(item["punto_reorden"]), float(item["costo_estimado_pen"] or 0)],
            num_formats={2: FMT_DEC, 3: FMT_DEC, 4: FMT_SOLES}, right_cols={2, 3, 4}, center_cols={1},
        )
        rg += 1

    if rg > 8:
        chart1 = BarChart()
        chart1.type = "col"
        chart1.grouping = "clustered"
        chart1.style = 10
        chart1.title = "Stock Disponible vs Punto de Reorden (Top 12)"
        chart1.y_axis.title = "Unidades"
        chart1.add_data(Reference(ws_g, min_col=2, max_col=3, min_row=7, max_row=rg - 1), titles_from_data=True)
        chart1.set_categories(Reference(ws_g, min_col=1, min_row=8, max_row=rg - 1))
        chart1.width = 17
        chart1.height = 10
        ws_g.add_chart(chart1, "F7")

        chart2 = BarChart()
        chart2.type = "bar"
        chart2.style = 11
        chart2.title = "Inversión Estimada de Compra por SKU (S/)"
        chart2.legend = None
        chart2.add_data(Reference(ws_g, min_col=4, min_row=7, max_row=rg - 1), titles_from_data=True)
        chart2.set_categories(Reference(ws_g, min_col=1, min_row=8, max_row=rg - 1))
        chart2.width = 17
        chart2.height = 10
        ws_g.add_chart(chart2, "F23")

    _autosize_columns(ws_g, fixed_widths={1: 14, 2: 14, 3: 14, 4: 18, 5: 4, 6: 16, 7: 16, 8: 16, 9: 16, 10: 16})
    _setup_print(ws_g, landscape=True, gridlines=False)
    return _save_wb(wb)


# ---------------------------------------------------------------------------
# 5. Excel: Reporte Predictivo IA SARIMA / ARIMA (3 hojas + curva SARIMA nativa)
# ---------------------------------------------------------------------------

def generar_excel_sarima(empresa: str, pronostico: dict[str, Any], resumen_global: dict[str, Any]) -> BytesIO:
    wb = Workbook()
    prod = pronostico["producto"]
    pm = pronostico["parametros_modelo"]
    cal = pronostico["calidad_datos"]
    met = pronostico["metricas_pronostico"]
    pol = pronostico["politica_inventario"]
    res_g = resumen_global["resumen"]

    # Hoja 1: Panel IA SARIMA
    ws = wb.active
    ws.title = "Análisis IA SARIMA"
    _banner(ws, 10, empresa, f"PRONÓSTICO DE DEMANDA IA — {prod['sku']} ({prod['nombre']})",
            f"Algoritmo: {pm['algoritmo']} • Nivel Servicio: {pm['nivel_servicio_porcentaje']}% • Corte: {cal['fecha_corte']}")
    _kpi_block(ws, 4, [
        ("Demanda Prom/Día", met["demanda_diaria_promedio"], FMT_DEC),
        ("Proyectado Total", met["demanda_total_proyectada"], FMT_DEC),
        ("Punto Reorden (ROP)", pol["punto_reorden"], FMT_DEC),
        ("Stock Disponible", prod["stock_disponible"], FMT_DEC),
        ("Pedido Sugerido", pol["cantidad_sugerida_compra"], FMT_INT),
    ])

    # Tabla de serie temporal para el gráfico nativo en Hoja 2, enlazado en Hoja 1
    ws_ts = wb.create_sheet("Serie y Pronóstico")
    _banner(ws_ts, 5, empresa, f"SERIE HISTÓRICA Y PROYECCIÓN SARIMA — {prod['sku']}", f"Modelo: {pm['algoritmo']} • Horizonte: {pm['dias_proyectados']} días")
    _style_header_row(ws_ts, 4, ["Fecha", "Ventas Reales", "Pronóstico IA", "Límite Inferior", "Límite Superior"])
    rt = 5
    for pt in pronostico["timeline_grafica"]:
        _style_data_row(
            ws_ts, rt,
            [pt["fecha"], pt.get("ventas_reales"), pt.get("pronostico"), pt.get("limite_inferior"), pt.get("limite_superior")],
            num_formats={2: FMT_DEC, 3: FMT_DEC, 4: FMT_DEC, 5: FMT_DEC},
            right_cols={2, 3, 4, 5}, center_cols={1},
        )
        rt += 1
    ws_ts.freeze_panes = "A5"
    _autosize_columns(ws_ts, fixed_widths={1: 15, 2: 16, 3: 16, 4: 16, 5: 16})
    _setup_print(ws_ts, landscape=False, title_row=4)

    # Gráfico nativo de líneas SARIMA en Hoja 1
    if rt > 5:
        chart = LineChart()
        chart.title = f"Ventas Reales vs Pronóstico {pm['algoritmo']} — {prod['sku']}"
        chart.style = 10
        chart.y_axis.title = "Unidades / Día"
        chart.x_axis.title = "Fecha"
        chart.add_data(Reference(ws_ts, min_col=2, max_col=5, min_row=4, max_row=rt - 1), titles_from_data=True)
        chart.set_categories(Reference(ws_ts, min_col=1, min_row=5, max_row=rt - 1))
        for s_idx, col_hex in enumerate([HEX_BLUE, "059669", "94A3B8", "94A3B8"]):
            if s_idx < len(chart.series):
                chart.series[s_idx].graphicalProperties.line.solidFill = col_hex
                chart.series[s_idx].graphicalProperties.line.width = 24000 if s_idx < 2 else 12000
        chart.width = 24
        chart.height = 12.5
        ws.add_chart(chart, "A7")

    # Resumen técnico debajo del gráfico
    _style_header_row(ws, 33, ["Parámetro Técnico IA", "Valor", "Interpretación"], start_col=1)
    tech_rows = [
        ("Modelo Ajustado", pm["algoritmo"], "Incluye estacionalidad semanal (s=7) si el historial converge"),
        ("Estado de Inventario", pol["estado"], pol["mensaje"]),
        ("Stock de Seguridad (SS)", pol["stock_seguridad"], f"Basado en Z = {pm['z_score']} y Lead Time = {prod['lead_time_dias']} días"),
        ("Días de Cobertura Actual", pol["dias_cobertura"] if pol["dias_cobertura"] is not None else "N/A", "Días estimados hasta quiebre sin nuevas compras"),
        ("Inversión Sugerida (SKU)", pol["inversion_estimada_pen"] if pol["costo_conocido"] else "Por confirmar", "Presupuesto para cubrir ROP + 20 días"),
        ("Inversión Global Alertas", res_g["inversion_total_estimada_pen"], f"{res_g['total_productos_en_alerta']} productos en alerta ({res_g['productos_criticos']} críticos)"),
    ]
    rr = 34
    for p_name, p_val, p_desc in tech_rows:
        ws.merge_cells(start_row=rr, start_column=3, end_row=rr, end_column=10)
        _style_data_row(ws, rr, [p_name, p_val, p_desc], num_formats={2: FMT_DEC}, badge_cols={2})
        rr += 1

    _autosize_columns(ws, fixed_widths={1: 26, 2: 24, 3: 18, 4: 14, 5: 14, 6: 14, 7: 14, 8: 14, 9: 14, 10: 14})
    _setup_print(ws, landscape=True, gridlines=False)

    # Hoja 3: Alertas Globales de Reposición
    ws_al = wb.create_sheet("Alertas Globales ROP")
    _banner(ws_al, 10, empresa, "PLAN GLOBAL DE REPOSICIÓN INTELIGENTE", f"Corte: {res_g['fecha_corte']} • Inversión estimada: S/ {res_g['inversion_total_estimada_pen']:,.2f}")
    _style_header_row(ws_al, 4, [
        "Prioridad", "SKU", "Producto", "Proveedor", "Stock Disp.", "ROP", "Stock Seg.", "Demanda/Día", "Pedir", "Inversión (S/)",
    ])
    ra = 5
    for a in resumen_global["sugerencias_compra"]:
        _style_data_row(
            ws_al, ra,
            [a["prioridad"], a["sku"], a["producto"], a["proveedor"], a["stock_disponible"],
             a["punto_reorden"], a["stock_seguridad"], a["demanda_diaria_estimada"],
             a["cantidad_sugerida"], a["costo_estimado_pen"] if a["costo_conocido"] else "Por confirmar"],
            num_formats={5: FMT_DEC, 6: FMT_DEC, 7: FMT_DEC, 8: FMT_DEC, 9: FMT_INT, 10: FMT_SOLES},
            right_cols={5, 6, 7, 8, 9, 10}, center_cols={2}, badge_cols={1},
        )
        ra += 1
    if ra > 5:
        _style_total_row(
            ws_al, ra,
            ["TOTAL", f"{ra-5} SKUs", "", "", f"=SUM(E5:E{ra-1})", "", "", "", f"=SUM(I5:I{ra-1})", f"=SUM(J5:J{ra-1})"],
            num_formats={5: FMT_DEC, 9: FMT_INT, 10: FMT_SOLES}, right_cols={5, 9, 10},
        )
    ws_al.freeze_panes = "A5"
    ws_al.auto_filter.ref = f"A4:J{max(4, ra - 1)}"
    _autosize_columns(ws_al, fixed_widths={1: 13, 2: 12, 3: 36, 4: 26, 5: 13, 6: 12, 7: 12, 8: 13, 9: 12, 10: 16})
    _setup_print(ws_al, landscape=True, title_row=4)
    return _save_wb(wb)
