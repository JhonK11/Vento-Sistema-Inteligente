"""Motor de generación de reportes ejecutivos PDF con gráficos vectoriales para VENTO ERP."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from io import BytesIO
import math
from typing import Any, Sequence
from xml.sax.saxutils import escape

from reportlab.graphics.shapes import Circle, Drawing, Line, PolyLine, Polygon, Rect, String, Wedge
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.platypus import KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

# Paleta corporativa VENTO
NAVY = colors.HexColor("#0F172A")
BLUE_DARK = colors.HexColor("#1E3A8A")
BLUE = colors.HexColor("#1D4ED8")
SKY = colors.HexColor("#0284C7")
SKY_SOFT = colors.HexColor("#E0F2FE")
EMERALD = colors.HexColor("#059669")
EMERALD_SOFT = colors.HexColor("#ECFDF5")
AMBER = colors.HexColor("#D97706")
AMBER_SOFT = colors.HexColor("#FFFBEB")
RED = colors.HexColor("#DC2626")
RED_SOFT = colors.HexColor("#FEF2F2")
PURPLE = colors.HexColor("#7C3AED")
PURPLE_SOFT = colors.HexColor("#F5F3FF")
SLATE_900 = colors.HexColor("#0F172A")
SLATE_700 = colors.HexColor("#334155")
SLATE_500 = colors.HexColor("#64748B")
SLATE_300 = colors.HexColor("#CBD5E1")
SLATE_200 = colors.HexColor("#E2E8F0")
SLATE_100 = colors.HexColor("#F1F5F9")
SLATE_50 = colors.HexColor("#F8FAFC")
WHITE = colors.white

CHART_PALETTE = [
    colors.HexColor("#1D4ED8"),
    colors.HexColor("#0284C7"),
    colors.HexColor("#059669"),
    colors.HexColor("#D97706"),
    colors.HexColor("#7C3AED"),
    colors.HexColor("#DC2626"),
    colors.HexColor("#0D9488"),
    colors.HexColor("#4F46E5"),
]

PAGE_SIZE = landscape(A4)
MARGIN_X = 36
TOP_MARGIN = 86
BOTTOM_MARGIN = 42
PRINT_WIDTH = PAGE_SIZE[0] - 2 * MARGIN_X  # ~769.89 pt


def ahora_peru() -> datetime:
    return datetime.now(timezone(timedelta(hours=-5)))


def fmt_soles(val: Any) -> str:
    return f"S/ {float(val or 0):,.2f}"


def fmt_num(val: Any, dec: int = 2) -> str:
    v = float(val or 0)
    if dec == 0 or v.is_integer():
        return f"{int(round(v)):,}"
    return f"{v:,.{dec}f}"


def short_text(text_val: Any, max_len: int) -> str:
    s = str(text_val or "").strip()
    return s if len(s) <= max_len else s[: max_len - 1] + "…"


class _ExecutiveCanvas(rl_canvas.Canvas):
    """Canvas corporativo con encabezado repetido y numeración 'Página X de Y'."""

    def __init__(self, *args, meta: dict[str, str], **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states: list[dict] = []
        self._meta = meta

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_chrome(total)
            super().showPage()
        super().save()

    def _draw_chrome(self, total_pages: int):
        w, h = self._pagesize
        self.saveState()

        # Barra superior azul marino
        self.setFillColor(NAVY)
        self.rect(0, h - 64, w, 64, stroke=0, fill=1)
        # Línea de acento celeste
        self.setFillColor(SKY)
        self.rect(0, h - 68, w, 4, stroke=0, fill=1)

        # Insignia VENTO
        self.setFillColor(BLUE)
        self.roundRect(MARGIN_X, h - 49, 34, 34, 7, stroke=0, fill=1)
        self.setFillColor(WHITE)
        self.setFont("Helvetica-Bold", 18)
        self.drawCentredString(MARGIN_X + 17, h - 39, "V")

        # Empresa y título del reporte
        empresa = self._meta.get("empresa", "VENTO S.A.C.")
        titulo = self._meta.get("titulo", "Reporte Ejecutivo")
        subtitulo = self._meta.get("subtitulo", "")
        self.setFillColor(colors.HexColor("#93C5FD"))
        self.setFont("Helvetica-Bold", 8)
        self.drawString(MARGIN_X + 44, h - 25, f"{empresa.upper()}  •  SISTEMA ERP VENTO")
        self.setFillColor(WHITE)
        self.setFont("Helvetica-Bold", 14)
        self.drawString(MARGIN_X + 44, h - 43, titulo)
        if subtitulo:
            self.setFillColor(colors.HexColor("#CBD5E1"))
            self.setFont("Helvetica", 8)
            self.drawString(MARGIN_X + 44, h - 55, subtitulo)

        # Metadatos a la derecha
        fecha_txt = self._meta.get("fecha", ahora_peru().strftime("%d/%m/%Y %H:%M"))
        codigo = self._meta.get("codigo", "DOC-ERP")
        usuario = self._meta.get("usuario", "Administración")
        self.setFillColor(colors.HexColor("#E2E8F0"))
        self.setFont("Helvetica-Bold", 8.5)
        self.drawRightString(w - MARGIN_X, h - 25, codigo)
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#CBD5E1"))
        self.drawRightString(w - MARGIN_X, h - 38, f"Emitido: {fecha_txt} (PE)")
        self.drawRightString(w - MARGIN_X, h - 50, f"Responsable: {short_text(usuario, 34)}")

        # Pie de página
        self.setStrokeColor(SLATE_200)
        self.setLineWidth(0.8)
        self.line(MARGIN_X, 30, w - MARGIN_X, 30)
        self.setFillColor(SLATE_500)
        self.setFont("Helvetica", 7.5)
        self.drawString(MARGIN_X, 18, f"{empresa}  |  Documento de gestión interna y auditoría generado por VENTO ERP")
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(SLATE_700)
        self.drawRightString(w - MARGIN_X, 18, f"Página {self._pageNumber} de {total_pages}")

        self.restoreState()


def _styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "sec": ParagraphStyle("Sec", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=11,
                              textColor=NAVY, spaceBefore=8, spaceAfter=5),
        "note": ParagraphStyle("Note", parent=base["Normal"], fontName="Helvetica", fontSize=8,
                               textColor=SLATE_500, leading=11),
        "cell": ParagraphStyle("Cell", parent=base["Normal"], fontName="Helvetica", fontSize=8,
                               textColor=SLATE_900, leading=10),
        "cell_b": ParagraphStyle("CellB", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=8,
                                 textColor=SLATE_900, leading=10),
        "cell_r": ParagraphStyle("CellR", parent=base["Normal"], fontName="Helvetica", fontSize=8,
                                 textColor=SLATE_900, leading=10, alignment=2),
        "cell_c": ParagraphStyle("CellC", parent=base["Normal"], fontName="Helvetica", fontSize=8,
                                 textColor=SLATE_900, leading=10, alignment=1),
        "mono": ParagraphStyle("Mono", parent=base["Normal"], fontName="Courier-Bold", fontSize=7.8,
                               textColor=BLUE_DARK, leading=10),
        "kpi_lbl": ParagraphStyle("KpiLbl", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=7.2,
                                  textColor=SLATE_500, leading=9),
        "kpi_val": ParagraphStyle("KpiVal", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=14,
                                  textColor=NAVY, leading=17),
        "kpi_sub": ParagraphStyle("KpiSub", parent=base["Normal"], fontName="Helvetica", fontSize=7.2,
                                  textColor=SLATE_500, leading=9),
    }


def _kpi_row(cards: list[tuple[str, str, str, colors.Color]]) -> Table:
    """Genera una fila estética de tarjetas KPI con franja superior de color."""
    st = _styles()
    n = len(cards)
    gap = 8
    card_w = (PRINT_WIDTH - gap * (n - 1)) / n

    row_cells = []
    col_widths = []
    for idx, (label, value, sub, accent) in enumerate(cards):
        inner = Table(
            [
                [Paragraph(escape(label.upper()), st["kpi_lbl"])],
                [Paragraph(escape(value), st["kpi_val"])],
                [Paragraph(escape(sub), st["kpi_sub"])],
            ],
            colWidths=[card_w],
        )
        inner.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), SLATE_50),
            ("BOX", (0, 0), (-1, -1), 0.7, SLATE_200),
            ("LINEABOVE", (0, 0), (-1, 0), 3, accent),
            ("LEFTPADDING", (0, 0), (-1, -1), 9),
            ("RIGHTPADDING", (0, 0), (-1, -1), 9),
            ("TOPPADDING", (0, 0), (-1, 0), 7),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 2),
            ("TOPPADDING", (0, 1), (-1, 1), 1),
            ("BOTTOMPADDING", (0, 1), (-1, 1), 2),
            ("TOPPADDING", (0, 2), (-1, 2), 0),
            ("BOTTOMPADDING", (0, 2), (-1, 2), 7),
        ]))
        row_cells.append(inner)
        col_widths.append(card_w)
        if idx < n - 1:
            row_cells.append("")
            col_widths.append(gap)

    outer = Table([row_cells], colWidths=col_widths)
    outer.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return outer


def _styled_table(
    headers: list[str],
    rows: list[list[Any]],
    col_widths: list[float],
    right_cols: set[int] | None = None,
    center_cols: set[int] | None = None,
    badge_col: int | None = None,
    has_total_row: bool = False,
) -> Table:
    right_cols = right_cols or set()
    center_cols = center_cols or set()
    data = [headers] + rows
    table = Table(data, colWidths=col_widths, repeatRows=1)
    cmds: list[tuple] = [
        ("BACKGROUND", (0, 0), (-1, 0), BLUE_DARK),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 8.2),
        ("TOPPADDING", (0, 0), (-1, 0), 7),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 7),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 1), (-1, -1), 7.8),
        ("TEXTCOLOR", (0, 1), (-1, -1), SLATE_900),
        ("TOPPADDING", (0, 1), (-1, -1), 4.5),
        ("BOTTOMPADDING", (0, 1), (-1, -1), 4.5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, SLATE_200),
        ("BOX", (0, 0), (-1, -1), 0.6, SLATE_300),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
    ]
    last_body = len(data) - (2 if has_total_row else 1)
    for r_idx in range(1, last_body + 1):
        if r_idx % 2 == 0:
            cmds.append(("BACKGROUND", (0, r_idx), (-1, r_idx), SLATE_50))
        else:
            cmds.append(("BACKGROUND", (0, r_idx), (-1, r_idx), WHITE))

    for col in right_cols:
        cmds.append(("ALIGN", (col, 1), (col, -1), "RIGHT"))
    for col in center_cols:
        cmds.append(("ALIGN", (col, 1), (col, -1), "CENTER"))

    if badge_col is not None:
        badge_styles = {
            "EMITIDA": (EMERALD_SOFT, EMERALD),
            "OPTIMO": (EMERALD_SOFT, EMERALD),
            "OK": (EMERALD_SOFT, EMERALD),
            "INSERT": (EMERALD_SOFT, EMERALD),
            "LOGIN": (SKY_SOFT, SKY),
            "A": (EMERALD_SOFT, EMERALD),
            "B": (AMBER_SOFT, AMBER),
            "C": (SLATE_100, SLATE_700),
            "MEDIA": (AMBER_SOFT, AMBER),
            "REORDEN": (AMBER_SOFT, AMBER),
            "REORDENAR": (AMBER_SOFT, AMBER),
            "UPDATE": (AMBER_SOFT, AMBER),
            "SOBRESTOCK": (PURPLE_SOFT, PURPLE),
            "ALTA": (RED_SOFT, RED),
            "CRITICO": (RED_SOFT, RED),
            "AGOTADO": (RED_SOFT, RED),
            "STOCKOUT": (RED_SOFT, RED),
            "ANULADA": (RED_SOFT, RED),
            "DELETE": (RED_SOFT, RED),
            "LOGIN_FALLIDO": (RED_SOFT, RED),
        }
        for r_idx in range(1, last_body + 1):
            raw_val = str(data[r_idx][badge_col] or "").strip().upper()
            if raw_val in badge_styles:
                bg, fg = badge_styles[raw_val]
                cmds.append(("BACKGROUND", (badge_col, r_idx), (badge_col, r_idx), bg))
                cmds.append(("TEXTCOLOR", (badge_col, r_idx), (badge_col, r_idx), fg))
                cmds.append(("FONTNAME", (badge_col, r_idx), (badge_col, r_idx), "Helvetica-Bold"))

    if has_total_row and len(data) > 1:
        cmds.extend([
            ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#E2E8F0")),
            ("TEXTCOLOR", (0, -1), (-1, -1), NAVY),
            ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
            ("LINEABOVE", (0, -1), (-1, -1), 1.2, BLUE_DARK),
            ("TOPPADDING", (0, -1), (-1, -1), 6),
            ("BOTTOMPADDING", (0, -1), (-1, -1), 6),
        ])

    table.setStyle(TableStyle(cmds))
    return table


# ---------------------------------------------------------------------------
# Gráficos Vectoriales Profesionales (ReportLab Drawing)
# ---------------------------------------------------------------------------

def _card_frame(d: Drawing, width: float, height: float, title: str, subtitle: str = "") -> None:
    d.add(Rect(0, 0, width, height, rx=6, ry=6, fillColor=WHITE, strokeColor=SLATE_200, strokeWidth=0.9))
    d.add(Rect(0, height - 28, width, 28, rx=0, ry=0, fillColor=SLATE_50, strokeColor=SLATE_200, strokeWidth=0.5))
    d.add(String(12, height - 18, title, fontName="Helvetica-Bold", fontSize=9.2, fillColor=NAVY))
    if subtitle:
        d.add(String(width - 12, height - 18, subtitle, fontName="Helvetica", fontSize=7.5,
                     fillColor=SLATE_500, textAnchor="end"))


def draw_bar_chart(
    title: str,
    items: Sequence[tuple[str, float]],
    width: float = 380,
    height: float = 175,
    subtitle: str = "",
    value_prefix: str = "",
    bar_color: colors.Color = BLUE,
    horizontal: bool = False,
) -> Drawing:
    d = Drawing(width, height)
    _card_frame(d, width, height, title, subtitle)
    if not items:
        d.add(String(width / 2, height / 2 - 10, "Sin datos disponibles para graficar",
                     fontName="Helvetica", fontSize=8.5, fillColor=SLATE_500, textAnchor="middle"))
        return d

    max_v = max((v for _, v in items), default=0.0)
    if max_v <= 0:
        max_v = 1.0

    if horizontal:
        left, right, bottom, top = 112, 48, 16, 38
        plot_w = width - left - right
        plot_h = height - top - bottom
        n = len(items)
        slot = plot_h / max(1, n)
        bar_h = min(16, slot * 0.62)

        for i in range(5):
            gx = left + (plot_w * i / 4)
            d.add(Line(gx, bottom, gx, height - top, strokeColor=SLATE_100, strokeWidth=0.6))

        for idx, (label, val) in enumerate(items):
            y_center = height - top - (idx + 0.5) * slot
            bw = max(2, (val / max_v) * plot_w)
            col = CHART_PALETTE[idx % len(CHART_PALETTE)] if bar_color is None else bar_color
            d.add(Rect(left, y_center - bar_h / 2, bw, bar_h, rx=3, ry=3, fillColor=col, strokeWidth=0))
            d.add(String(left - 6, y_center - 3, short_text(label, 20), fontName="Helvetica",
                         fontSize=7.4, fillColor=SLATE_700, textAnchor="end"))
            val_txt = f"{value_prefix}{fmt_num(val, 0 if val >= 100 else 1)}"
            d.add(String(left + bw + 4, y_center - 3, val_txt, fontName="Helvetica-Bold",
                         fontSize=7.2, fillColor=NAVY))
    else:
        left, right, bottom, top = 46, 16, 34, 42
        plot_w = width - left - right
        plot_h = height - top - bottom
        # Gridlines horizontales
        for i in range(5):
            gy = bottom + (plot_h * i / 4)
            d.add(Line(left, gy, width - right, gy, strokeColor=SLATE_200 if i == 0 else SLATE_100, strokeWidth=0.6))
            yv = max_v * i / 4
            d.add(String(left - 5, gy - 2.5, fmt_num(yv, 0 if max_v >= 20 else 1),
                         fontName="Helvetica", fontSize=6.8, fillColor=SLATE_500, textAnchor="end"))

        n = len(items)
        slot = plot_w / max(1, n)
        bar_w = min(28, slot * 0.58)
        for idx, (label, val) in enumerate(items):
            cx = left + (idx + 0.5) * slot
            bh = max(1.5, (val / max_v) * plot_h)
            col = CHART_PALETTE[idx % len(CHART_PALETTE)] if bar_color is None else bar_color
            d.add(Rect(cx - bar_w / 2, bottom, bar_w, bh, rx=3, ry=3, fillColor=col, strokeWidth=0))
            lbl_val = f"{value_prefix}{fmt_num(val, 0 if val >= 50 else 1)}"
            if n <= 12:
                d.add(String(cx, bottom + bh + 3, lbl_val, fontName="Helvetica-Bold",
                             fontSize=6.5, fillColor=NAVY, textAnchor="middle"))
            d.add(String(cx, bottom - 11, short_text(label, 11 if n <= 8 else 6),
                         fontName="Helvetica", fontSize=6.6, fillColor=SLATE_700, textAnchor="middle"))
    return d


def draw_donut_chart(
    title: str,
    items: Sequence[tuple[str, float]],
    width: float = 380,
    height: float = 175,
    subtitle: str = "",
    center_label: str = "Total",
    value_prefix: str = "",
) -> Drawing:
    d = Drawing(width, height)
    _card_frame(d, width, height, title, subtitle)
    cleaned = [(lbl, float(v)) for lbl, v in items if float(v) > 0]
    total = sum(v for _, v in cleaned)
    if not cleaned or total <= 0:
        d.add(String(width / 2, height / 2 - 10, "Sin datos suficientes",
                     fontName="Helvetica", fontSize=8.5, fillColor=SLATE_500, textAnchor="middle"))
        return d

    cx = 92
    cy = (height - 28) / 2 + 2
    r_out = min(56, (height - 48) / 2)
    r_in = r_out * 0.56

    angle = 90.0
    for idx, (_, val) in enumerate(cleaned):
        sweep = (val / total) * 360.0
        col = CHART_PALETTE[idx % len(CHART_PALETTE)]
        d.add(Wedge(cx, cy, r_out, angle - sweep, angle, fillColor=col, strokeColor=WHITE, strokeWidth=1.2))
        angle -= sweep

    d.add(Circle(cx, cy, r_in, fillColor=WHITE, strokeWidth=0))
    d.add(String(cx, cy + 4, center_label, fontName="Helvetica", fontSize=7, fillColor=SLATE_500, textAnchor="middle"))
    d.add(String(cx, cy - 8, f"{value_prefix}{fmt_num(total, 0)}", fontName="Helvetica-Bold",
                 fontSize=9, fillColor=NAVY, textAnchor="middle"))

    # Leyenda a la derecha
    lx = cx + r_out + 24
    ly_start = height - 48
    step = min(19, (height - 62) / max(1, len(cleaned)))
    for idx, (lbl, val) in enumerate(cleaned[:7]):
        y = ly_start - idx * step
        col = CHART_PALETTE[idx % len(CHART_PALETTE)]
        pct = (val / total) * 100.0
        d.add(Rect(lx, y - 2, 8, 8, rx=2, ry=2, fillColor=col, strokeWidth=0))
        d.add(String(lx + 13, y - 0.5, short_text(lbl, 19), fontName="Helvetica-Bold", fontSize=7.6, fillColor=SLATE_900))
        d.add(String(width - 14, y - 0.5, f"{value_prefix}{fmt_num(val, 0 if val >= 100 else 1)} ({pct:.1f}%)",
                     fontName="Helvetica", fontSize=7.4, fillColor=SLATE_700, textAnchor="end"))
    return d


def draw_sarima_chart(
    title: str,
    timeline: list[dict[str, Any]],
    algoritmo: str,
    width: float = PRINT_WIDTH,
    height: float = 215,
) -> Drawing:
    """Gráfico vectorial de serie histórica + pronóstico SARIMA + banda de confianza."""
    d = Drawing(width, height)
    _card_frame(d, width, height, title, f"Modelo IA: {algoritmo}")
    if not timeline:
        d.add(String(width / 2, height / 2, "Sin datos de serie temporal", fontName="Helvetica",
                     fontSize=9, fillColor=SLATE_500, textAnchor="middle"))
        return d

    left, right, bottom, top = 46, 22, 34, 48
    plot_w = width - left - right
    plot_h = height - top - bottom

    # Determinar máximo del eje Y
    vals: list[float] = []
    for pt in timeline:
        for k in ("ventas_reales", "pronostico", "limite_superior"):
            if pt.get(k) is not None:
                vals.append(float(pt[k]))
    max_y = max(vals) if vals else 1.0
    max_y = max(1.0, max_y * 1.15)

    n = len(timeline)
    def x_at(i: int) -> float:
        return left + (plot_w * i / max(1, n - 1))

    def y_at(v: float) -> float:
        return bottom + (min(max_y, max(0.0, v)) / max_y) * plot_h

    # Gridlines horizontales y etiquetas eje Y
    for i in range(5):
        gy = bottom + plot_h * i / 4
        d.add(Line(left, gy, width - right, gy, strokeColor=SLATE_200 if i == 0 else SLATE_100, strokeWidth=0.7))
        d.add(String(left - 6, gy - 2.5, fmt_num(max_y * i / 4, 1 if max_y < 15 else 0),
                     fontName="Helvetica", fontSize=7, fillColor=SLATE_500, textAnchor="end"))

    # Separar índices históricos y pronosticados
    hist_pts: list[tuple[int, float]] = []
    fore_pts: list[tuple[int, float]] = []
    upper_pts: list[tuple[float, float]] = []
    lower_pts: list[tuple[float, float]] = []

    for i, pt in enumerate(timeline):
        if pt.get("ventas_reales") is not None:
            hist_pts.append((i, float(pt["ventas_reales"])))
        if pt.get("pronostico") is not None:
            fore_pts.append((i, float(pt["pronostico"])))
            hi = float(pt["limite_superior"] if pt.get("limite_superior") is not None else pt["pronostico"])
            lo = float(pt["limite_inferior"] if pt.get("limite_inferior") is not None else pt["pronostico"])
            upper_pts.append((x_at(i), y_at(hi)))
            lower_pts.append((x_at(i), y_at(lo)))

    # Banda de confianza sombreada
    if len(upper_pts) >= 2:
        poly_coords: list[float] = []
        for px, py in upper_pts:
            poly_coords.extend([px, py])
        for px, py in reversed(lower_pts):
            poly_coords.extend([px, py])
        d.add(Polygon(poly_coords, fillColor=colors.HexColor("#CCFBF1"), strokeColor=colors.HexColor("#99F6E4"), strokeWidth=0.6))

    # Línea vertical divisoria (corte histórico vs futuro)
    if hist_pts and fore_pts:
        cut_x = (x_at(hist_pts[-1][0]) + x_at(fore_pts[0][0])) / 2
        d.add(Line(cut_x, bottom, cut_x, height - top, strokeColor=AMBER, strokeWidth=1.0, strokeDashArray=[3, 3]))
        d.add(String(cut_x + 4, height - top - 9, "Inicio Proyección IA", fontName="Helvetica-Bold", fontSize=7, fillColor=AMBER))

    # Curva histórica real (azul) + área suave
    if len(hist_pts) >= 2:
        area_coords = [x_at(hist_pts[0][0]), bottom]
        line_coords: list[float] = []
        for idx, val in hist_pts:
            area_coords.extend([x_at(idx), y_at(val)])
            line_coords.extend([x_at(idx), y_at(val)])
        area_coords.extend([x_at(hist_pts[-1][0]), bottom])
        d.add(Polygon(area_coords, fillColor=colors.HexColor("#EFF6FF"), strokeWidth=0))
        d.add(PolyLine(line_coords, strokeColor=BLUE, strokeWidth=1.8))
        for idx, val in hist_pts:
            d.add(Circle(x_at(idx), y_at(val), 1.8, fillColor=BLUE, strokeWidth=0))

    # Curva pronosticada SARIMA (esmeralda punteada)
    if fore_pts:
        f_coords: list[float] = []
        if hist_pts:
            f_coords.extend([x_at(hist_pts[-1][0]), y_at(hist_pts[-1][1])])
        for idx, val in fore_pts:
            f_coords.extend([x_at(idx), y_at(val)])
        d.add(PolyLine(f_coords, strokeColor=EMERALD, strokeWidth=2.0, strokeDashArray=[4, 2]))
        for idx, val in fore_pts:
            d.add(Circle(x_at(idx), y_at(val), 2.1, fillColor=EMERALD, strokeColor=WHITE, strokeWidth=0.5))

    # Etiquetas de fechas en eje X (cada ~5-7 puntos)
    step = max(1, n // 9)
    for i in range(0, n, step):
        f_txt = str(timeline[i]["fecha"])[5:]  # MM-DD
        d.add(String(x_at(i), bottom - 12, f_txt, fontName="Helvetica", fontSize=6.8,
                     fillColor=SLATE_500, textAnchor="middle"))

    # Leyenda horizontal limpia arriba del gráfico
    leg_y = height - 40
    d.add(Line(left, leg_y + 3, left + 16, leg_y + 3, strokeColor=BLUE, strokeWidth=2))
    d.add(String(left + 20, leg_y, "Demanda histórica real", fontName="Helvetica-Bold", fontSize=7.3, fillColor=SLATE_700))

    d.add(Line(left + 135, leg_y + 3, left + 151, leg_y + 3, strokeColor=EMERALD, strokeWidth=2, strokeDashArray=[4, 2]))
    d.add(String(left + 155, leg_y, "Pronóstico IA (SARIMA/ARIMA)", fontName="Helvetica-Bold", fontSize=7.3, fillColor=SLATE_700))

    d.add(Rect(left + 295, leg_y - 1, 14, 7, fillColor=colors.HexColor("#CCFBF1"), strokeColor=EMERALD, strokeWidth=0.5))
    d.add(String(left + 313, leg_y, "Banda de confianza", fontName="Helvetica", fontSize=7.3, fillColor=SLATE_700))
    return d


def draw_grouped_stock_rop_chart(
    title: str,
    items: Sequence[tuple[str, float, float]],
    width: float = PRINT_WIDTH,
    height: float = 175,
) -> Drawing:
    """Barras agrupadas comparando Stock Disponible vs Punto de Reorden (ROP)."""
    d = Drawing(width, height)
    _card_frame(d, width, height, title, "Comparativo Stock Disponible vs Punto de Reorden (ROP)")
    if not items:
        d.add(String(width / 2, height / 2 - 8, "Todos los productos superan su Punto de Reorden",
                     fontName="Helvetica", fontSize=8.5, fillColor=EMERALD, textAnchor="middle"))
        return d

    left, right, bottom, top = 46, 18, 34, 48
    plot_w = width - left - right
    plot_h = height - top - bottom
    max_v = max(max(s, r) for _, s, r in items)
    max_v = max(1.0, max_v * 1.15)

    for i in range(5):
        gy = bottom + plot_h * i / 4
        d.add(Line(left, gy, width - right, gy, strokeColor=SLATE_200 if i == 0 else SLATE_100, strokeWidth=0.6))
        d.add(String(left - 5, gy - 2.5, fmt_num(max_v * i / 4, 0),
                     fontName="Helvetica", fontSize=6.8, fillColor=SLATE_500, textAnchor="end"))

    # Leyenda
    leg_y = height - 40
    d.add(Rect(left, leg_y - 1, 10, 7, rx=1.5, ry=1.5, fillColor=SKY, strokeWidth=0))
    d.add(String(left + 14, leg_y, "Stock Disponible", fontName="Helvetica-Bold", fontSize=7.3, fillColor=SLATE_700))
    d.add(Rect(left + 105, leg_y - 1, 10, 7, rx=1.5, ry=1.5, fillColor=RED, strokeWidth=0))
    d.add(String(left + 119, leg_y, "Punto de Reorden (ROP)", fontName="Helvetica-Bold", fontSize=7.3, fillColor=SLATE_700))

    n = len(items)
    slot = plot_w / max(1, n)
    bw = min(18, slot * 0.34)
    for idx, (sku, stk, rop) in enumerate(items):
        cx = left + (idx + 0.5) * slot
        h_stk = max(1.5, (stk / max_v) * plot_h) if stk > 0 else 1.0
        h_rop = max(1.5, (rop / max_v) * plot_h)
        d.add(Rect(cx - bw - 1.5, bottom, bw, h_stk, rx=2, ry=2, fillColor=SKY, strokeWidth=0))
        d.add(Rect(cx + 1.5, bottom, bw, h_rop, rx=2, ry=2, fillColor=RED, strokeWidth=0))
        d.add(String(cx, bottom - 11, short_text(sku, 10), fontName="Helvetica-Bold", fontSize=6.8,
                     fillColor=SLATE_700, textAnchor="middle"))
    return d


def draw_trend_line_chart(
    title: str,
    points: Sequence[tuple[str, float]],
    width: float = 380,
    height: float = 175,
    subtitle: str = "",
    value_prefix: str = "S/ ",
) -> Drawing:
    d = Drawing(width, height)
    _card_frame(d, width, height, title, subtitle)
    if not points:
        d.add(String(width / 2, height / 2 - 8, "Sin ventas en el período seleccionado",
                     fontName="Helvetica", fontSize=8.5, fillColor=SLATE_500, textAnchor="middle"))
        return d

    left, right, bottom, top = 52, 16, 32, 40
    plot_w = width - left - right
    plot_h = height - top - bottom
    max_y = max((v for _, v in points), default=1.0)
    max_y = max(1.0, max_y * 1.15)
    n = len(points)

    for i in range(5):
        gy = bottom + plot_h * i / 4
        d.add(Line(left, gy, width - right, gy, strokeColor=SLATE_200 if i == 0 else SLATE_100, strokeWidth=0.6))
        d.add(String(left - 5, gy - 2.5, fmt_num(max_y * i / 4, 0),
                     fontName="Helvetica", fontSize=6.6, fillColor=SLATE_500, textAnchor="end"))

    if n == 1:
        x0 = left + plot_w / 2
        y0 = bottom + (points[0][1] / max_y) * plot_h
        d.add(Circle(x0, y0, 3.5, fillColor=BLUE, strokeWidth=0))
        d.add(String(x0, bottom - 12, points[0][0][5:], fontName="Helvetica", fontSize=6.6, fillColor=SLATE_500, textAnchor="middle"))
        return d

    area = [left, bottom]
    line_c: list[float] = []
    for i, (_, val) in enumerate(points):
        px = left + (plot_w * i / (n - 1))
        py = bottom + (val / max_y) * plot_h
        area.extend([px, py])
        line_c.extend([px, py])
    area.extend([width - right, bottom])

    d.add(Polygon(area, fillColor=SKY_SOFT, strokeWidth=0))
    d.add(PolyLine(line_c, strokeColor=BLUE, strokeWidth=1.8))
    step = max(1, n // 6)
    for i, (lbl, val) in enumerate(points):
        px = left + (plot_w * i / (n - 1))
        py = bottom + (val / max_y) * plot_h
        d.add(Circle(px, py, 2.0, fillColor=BLUE, strokeColor=WHITE, strokeWidth=0.5))
        if i % step == 0 or i == n - 1:
            d.add(String(px, bottom - 12, lbl[5:], fontName="Helvetica", fontSize=6.5,
                         fillColor=SLATE_500, textAnchor="middle"))
    return d


def _two_col_charts(left_chart: Drawing, right_chart: Drawing) -> Table:
    gap = 10
    tbl = Table([[left_chart, "", right_chart]], colWidths=[left_chart.width, gap, right_chart.width])
    tbl.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return tbl


def _build_pdf(meta: dict[str, str], elements: list[Any]) -> BytesIO:
    stream = BytesIO()
    doc = SimpleDocTemplate(
        stream,
        pagesize=PAGE_SIZE,
        leftMargin=MARGIN_X,
        rightMargin=MARGIN_X,
        topMargin=TOP_MARGIN,
        bottomMargin=BOTTOM_MARGIN,
        title=meta.get("titulo", "Reporte VENTO"),
        author=meta.get("empresa", "VENTO S.A.C."),
    )
    doc.build(
        elements,
        canvasmaker=lambda *args, **kwargs: _ExecutiveCanvas(*args, meta=meta, **kwargs),
    )
    stream.seek(0)
    return stream


# ---------------------------------------------------------------------------
# 1. PDF Ejecutivo: Inventario y Valorización
# ---------------------------------------------------------------------------

def generar_pdf_inventario(
    empresa: str,
    usuario: str,
    rows: list[dict[str, Any]],
    por_categoria: list[tuple[str, float]],
    por_abc: list[tuple[str, float]],
) -> BytesIO:
    st = _styles()
    total_skus = len({r["sku"] for r in rows})
    total_unidades = sum(float(r["stock_actual"] or 0) for r in rows)
    capital_total = sum(float(r["stock_actual"] or 0) * float(r["costo_promedio_pen"] or 0) for r in rows)
    stockouts = sum(1 for r in rows if float(r["stock_actual"] or 0) <= 0)
    en_reorden = sum(
        1 for r in rows
        if float(r["stock_actual"] or 0) > 0
        and r.get("punto_reorden") is not None
        and float(r["stock_disponible"] or 0) <= float(r["punto_reorden"])
    )

    elements: list[Any] = [
        _kpi_row([
            ("SKUs en Catálogo", fmt_num(total_skus, 0), f"{len(rows)} registros multialmacén", BLUE),
            ("Unidades Físicas", fmt_num(total_unidades, 1), "Stock consolidado actual", SKY),
            ("Capital Inmovilizado", fmt_soles(capital_total), "Valorizado a costo promedio PEN", EMERALD),
            ("Alertas de Reposición", f"{en_reorden} ROP  /  {stockouts} Agot.", "Requieren gestión de compras", RED if stockouts else AMBER),
        ]),
        Spacer(1, 10),
        _two_col_charts(
            draw_bar_chart("Valorización por Categoría (Top 8)", por_categoria[:8], width=380, height=175,
                           subtitle="Soles (PEN)", value_prefix="S/ ", horizontal=True, bar_color=None),
            draw_donut_chart("Clasificación ABC Vigente", por_abc, width=380, height=175,
                             subtitle="Distribución de SKUs", center_label="SKUs"),
        ),
        Spacer(1, 10),
        Paragraph("Detalle de Inventario Valorizado por Almacén", st["sec"]),
    ]

    table_rows = []
    for r in rows:
        stk = float(r["stock_actual"] or 0)
        disp = float(r["stock_disponible"] or 0)
        cu = float(r["costo_promedio_pen"] or 0)
        val = stk * cu
        rop = r.get("punto_reorden")
        if stk <= 0:
            est = "STOCKOUT"
        elif rop is not None and disp <= float(rop):
            est = "REORDENAR"
        else:
            est = "OPTIMO"
        table_rows.append([
            Paragraph(escape(r["sku"]), st["mono"]),
            Paragraph(escape(r["producto"]), st["cell"]),
            Paragraph(escape(r.get("almacen") or "-"), st["cell"]),
            fmt_num(stk, 1),
            fmt_num(disp, 1),
            fmt_num(rop, 1) if rop is not None else "—",
            fmt_soles(cu),
            fmt_soles(val),
            r.get("abc") or "—",
            est,
        ])

    table_rows.append([
        "TOTAL",
        f"{len(rows)} registros de almacén",
        "",
        fmt_num(total_unidades, 1),
        fmt_num(sum(float(r["stock_disponible"] or 0) for r in rows), 1),
        "",
        "",
        fmt_soles(capital_total),
        "",
        "",
    ])

    col_w = [58, 175, 112, 54, 54, 48, 66, 78, 36, 89]
    elements.append(_styled_table(
        ["SKU", "Producto", "Almacén", "Stock Fís.", "Disponible", "ROP", "Costo Prom.", "Valor Total", "ABC", "Estado"],
        table_rows, col_w, right_cols={3, 4, 5, 6, 7}, center_cols={8, 9}, badge_col=9, has_total_row=True,
    ))

    meta = {
        "empresa": empresa,
        "titulo": "Reporte Ejecutivo de Inventario y Valorización",
        "subtitulo": "Control multialmacén, capital inmovilizado, punto de reorden y clasificación Pareto ABC",
        "codigo": "REP-INV-PDF",
        "usuario": usuario,
        "fecha": ahora_peru().strftime("%d/%m/%Y %H:%M"),
    }
    return _build_pdf(meta, elements)


# ---------------------------------------------------------------------------
# 2. PDF Ejecutivo: Ventas Realizadas y Rentabilidad
# ---------------------------------------------------------------------------

def generar_pdf_ventas(
    empresa: str,
    usuario: str,
    periodo_txt: str,
    ventas_rows: list[dict[str, Any]],
    tendencia: list[tuple[str, float]],
    por_metodo: list[tuple[str, float]],
    por_almacen: list[dict[str, Any]],
    top_productos: list[dict[str, Any]],
) -> BytesIO:
    st = _styles()
    emitidas = [v for v in ventas_rows if v["estado"] == "EMITIDA"]
    anuladas = [v for v in ventas_rows if v["estado"] != "EMITIDA"]
    total_vendido = sum(float(v["total"] or 0) for v in emitidas)
    total_costo = sum(float(v.get("costo_total") or 0) for v in emitidas)
    utilidad = total_vendido - total_costo
    margen = (utilidad / total_vendido * 100.0) if total_vendido > 0 else 0.0
    ticket_prom = (total_vendido / len(emitidas)) if emitidas else 0.0

    elements: list[Any] = [
        _kpi_row([
            ("Ventas Emitidas", fmt_soles(total_vendido), f"{len(emitidas)} comprobantes válidos", BLUE),
            ("Utilidad Bruta Estimada", fmt_soles(utilidad), f"Margen bruto: {margen:.1f}%", EMERALD),
            ("Ticket Promedio", fmt_soles(ticket_prom), f"Costo mercadería: {fmt_soles(total_costo)}", SKY),
            ("Ventas Anuladas", fmt_num(len(anuladas), 0), f"Importe anulado: {fmt_soles(sum(float(v['total'] or 0) for v in anuladas))}", RED if anuladas else SLATE_500),
        ]),
        Spacer(1, 10),
        _two_col_charts(
            draw_trend_line_chart("Tendencia Diaria de Ingresos", tendencia, width=380, height=175, subtitle=periodo_txt),
            draw_donut_chart("Ventas por Método de Pago", por_metodo, width=380, height=175,
                             subtitle="Comprobantes emitidos", center_label="Total", value_prefix="S/ "),
        ),
        Spacer(1, 10),
    ]

    # Resumen por Almacén + Top 8 productos en bloques ordenados
    if por_almacen:
        alm_rows = []
        for a in por_almacen:
            ing = float(a["total"] or 0)
            cst = float(a["costo"] or 0)
            uti = ing - cst
            mg = (uti / ing * 100.0) if ing > 0 else 0.0
            alm_rows.append([
                Paragraph(escape(a["almacen"]), st["cell_b"]),
                fmt_num(a["ops"], 0),
                fmt_soles(ing),
                fmt_soles(cst),
                fmt_soles(uti),
                f"{mg:.1f}%",
            ])
        elements.append(KeepTogether([
            Paragraph("Desempeño por Sucursal / Almacén", st["sec"]),
            _styled_table(
                ["Almacén / Sucursal", "Operaciones", "Ingresos (S/)", "Costo (S/)", "Utilidad Bruta", "Margen %"],
                alm_rows, [230, 85, 115, 115, 130, 95], right_cols={1, 2, 3, 4, 5},
            ),
            Spacer(1, 10),
        ]))

    if top_productos:
        top_rows = []
        for p in top_productos[:10]:
            ing = float(p["ingresos"] or 0)
            cst = float(p["costo"] or 0)
            uti = ing - cst
            mg = (uti / ing * 100.0) if ing > 0 else 0.0
            top_rows.append([
                Paragraph(escape(p["sku"]), st["mono"]),
                Paragraph(escape(p["producto"]), st["cell"]),
                Paragraph(escape(p.get("categoria") or "General"), st["cell"]),
                fmt_num(p["unidades"], 1),
                fmt_soles(ing),
                fmt_soles(uti),
                f"{mg:.1f}%",
            ])
        elements.append(KeepTogether([
            Paragraph("Top 10 Productos Más Vendidos del Período", st["sec"]),
            _styled_table(
                ["SKU", "Producto", "Categoría", "Unidades", "Ingresos", "Utilidad", "Margen"],
                top_rows, [65, 255, 115, 70, 95, 95, 75], right_cols={3, 4, 5, 6},
            ),
            Spacer(1, 10),
        ]))

    # Detalle de últimas 120 operaciones (para mantener el PDF ágil y legible)
    muestra = ventas_rows[:120]
    nota_det = f"Detalle de Ventas Realizadas (mostrando {len(muestra)} de {len(ventas_rows)} operaciones — ver Excel para el universo completo)" if len(ventas_rows) > 120 else f"Detalle de Ventas Realizadas ({len(ventas_rows)} operaciones)"
    elements.append(Paragraph(nota_det, st["sec"]))

    det_rows = []
    for v in muestra:
        fec = v["fecha"].strftime("%d/%m/%Y %H:%M") if hasattr(v["fecha"], "strftime") else str(v["fecha"])[:16]
        det_rows.append([
            Paragraph(escape(v["numero_venta"]), st["mono"]),
            fec,
            Paragraph(escape(short_text(v.get("cliente") or "Cliente General", 34)), st["cell"]),
            Paragraph(escape(short_text(v.get("almacen") or "-", 24)), st["cell"]),
            Paragraph(escape(short_text(v.get("cajero") or "-", 20)), st["cell"]),
            v["metodo_pago"],
            fmt_soles(v["total"]),
            v["estado"],
        ])
    det_rows.append(["TOTAL EMITIDAS", f"{len(emitidas)} válidas", "", "", "", "", fmt_soles(total_vendido), ""])

    elements.append(_styled_table(
        ["Comprobante", "Fecha y Hora", "Cliente", "Almacén", "Cajero", "Método", "Total", "Estado"],
        det_rows, [96, 84, 152, 112, 92, 78, 84, 72],
        right_cols={6}, center_cols={1, 5, 7}, badge_col=7, has_total_row=True,
    ))

    meta = {
        "empresa": empresa,
        "titulo": "Reporte Ejecutivo de Ventas Realizadas",
        "subtitulo": f"Análisis comercial, rentabilidad y comprobantes emitidos • Período: {periodo_txt}",
        "codigo": "REP-VTA-PDF",
        "usuario": usuario,
        "fecha": ahora_peru().strftime("%d/%m/%Y %H:%M"),
    }
    return _build_pdf(meta, elements)


# ---------------------------------------------------------------------------
# 3. PDF Ejecutivo: Resumen de Auditoría y Control Interno
# ---------------------------------------------------------------------------

def generar_pdf_auditoria(
    empresa: str,
    usuario: str,
    resumen_acciones: list[tuple[str, float]],
    resumen_tablas: list[tuple[str, float]],
    turnos_descuadre: list[dict[str, Any]],
    anuladas: list[dict[str, Any]],
    mermas: list[dict[str, Any]],
    eventos: list[dict[str, Any]],
) -> BytesIO:
    st = _styles()
    total_eventos = int(sum(v for _, v in resumen_acciones))
    total_descuadre = sum(abs(float(t.get("diferencia") or 0)) for t in turnos_descuadre)
    costo_mermas = sum(float(m.get("cantidad") or 0) * float(m.get("costo_unitario") or 0) for m in mermas)

    elements: list[Any] = [
        _kpi_row([
            ("Eventos Auditados", fmt_num(total_eventos, 0), "Bitácora inmutable de triggers MySQL", BLUE),
            ("Arqueos con Diferencia", fmt_num(len(turnos_descuadre), 0), f"Desviación acum.: {fmt_soles(total_descuadre)}", AMBER if turnos_descuadre else EMERALD),
            ("Ventas Anuladas", fmt_num(len(anuladas), 0), "Excepciones comerciales registradas", RED if anuladas else EMERALD),
            ("Mermas Registradas", fmt_num(len(mermas), 0), f"Impacto en costo: {fmt_soles(costo_mermas)}", PURPLE),
        ]),
        Spacer(1, 10),
        _two_col_charts(
            draw_bar_chart("Actividad Auditada por Tabla", resumen_tablas[:8], width=380, height=175,
                           subtitle="Eventos registrados", horizontal=True, bar_color=None),
            draw_donut_chart("Distribución por Tipo de Acción", resumen_acciones, width=380, height=175,
                             subtitle="INSERT / UPDATE / DELETE / LOGIN", center_label="Eventos"),
        ),
        Spacer(1, 10),
    ]

    # Control de Arqueos con Diferencia
    elements.append(Paragraph("1. Control de Arqueos de Caja con Diferencia (Faltante / Sobrante)", st["sec"]))
    if turnos_descuadre:
        t_rows = []
        for t in turnos_descuadre[:25]:
            fc = t["fecha_cierre"].strftime("%d/%m/%Y %H:%M") if hasattr(t["fecha_cierre"], "strftime") else str(t["fecha_cierre"] or "")[:16]
            dif = float(t["diferencia"] or 0)
            t_rows.append([
                f"#{t['id_turno']}",
                fc,
                Paragraph(escape(t.get("cajero") or "-"), st["cell"]),
                Paragraph(escape(t.get("almacen") or "-"), st["cell"]),
                fmt_soles(t["efectivo_esperado_cierre"]),
                fmt_soles(t["efectivo_contado"]),
                fmt_soles(dif),
                Paragraph(escape(short_text(t.get("observaciones_cierre") or "—", 48)), st["cell"]),
            ])
        elements.append(_styled_table(
            ["Turno", "Cierre", "Cajero", "Almacén", "Esperado", "Contado", "Diferencia", "Observación"],
            t_rows, [45, 86, 105, 118, 76, 76, 74, 190], right_cols={4, 5, 6}, center_cols={0, 1},
        ))
    else:
        elements.append(Paragraph("Todos los turnos cerrados presentan arqueo cuadrado (diferencia S/ 0.00).", st["note"]))
    elements.append(Spacer(1, 8))

    # Mermas y Ventas Anuladas
    if anuladas or mermas:
        ex_rows = []
        for a in anuladas[:15]:
            fec = a["fecha"].strftime("%d/%m/%Y %H:%M") if hasattr(a["fecha"], "strftime") else str(a["fecha"])[:16]
            ex_rows.append([
                "ANULADA",
                fec,
                Paragraph(escape(a["numero_venta"]), st["mono"]),
                Paragraph(escape(f"Cliente: {a.get('cliente') or 'General'} ({a.get('almacen') or '-'})"), st["cell"]),
                Paragraph(escape(a.get("cajero") or "-"), st["cell"]),
                fmt_soles(a["total"]),
            ])
        for m in mermas[:15]:
            fec = m["fecha"].strftime("%d/%m/%Y %H:%M") if hasattr(m["fecha"], "strftime") else str(m["fecha"])[:16]
            imp = float(m["cantidad"] or 0) * float(m["costo_unitario"] or 0)
            ex_rows.append([
                "CRITICO",
                fec,
                Paragraph(escape(m.get("sku") or f"M-{m['id_merma']}"), st["mono"]),
                Paragraph(escape(f"Merma ({m.get('tipo_merma') or 'ajuste'}): {m.get('producto') or ''} — {short_text(m.get('motivo_detalle') or '', 45)}"), st["cell"]),
                Paragraph(escape(m.get("usuario") or "-"), st["cell"]),
                fmt_soles(imp),
            ])
        elements.append(KeepTogether([
            Paragraph("2. Excepciones Operativas: Ventas Anuladas y Mermas Valorizadas", st["sec"]),
            _styled_table(
                ["Severidad", "Fecha", "Referencia", "Detalle del Evento", "Responsable", "Impacto (S/)"],
                ex_rows, [68, 86, 95, 325, 110, 86], right_cols={5}, center_cols={0, 1}, badge_col=0,
            ),
            Spacer(1, 8),
        ]))

    # Últimos registros de bitácora auditoria
    elements.append(Paragraph(f"3. Bitácora Reciente de Auditoría en Base de Datos (últimos {len(eventos[:80])} eventos)", st["sec"]))
    ev_rows = []
    for e in eventos[:80]:
        fh = e["fecha_hora"].strftime("%d/%m/%Y %H:%M:%S") if hasattr(e["fecha_hora"], "strftime") else str(e["fecha_hora"])[:19]
        resumen_json = str(e.get("valor_nuevo") or e.get("valor_anterior") or "—")
        ev_rows.append([
            str(e["id_auditoria"]),
            fh,
            Paragraph(escape(e.get("usuario") or "Sistema/Trigger"), st["cell"]),
            e["accion"],
            Paragraph(escape(e["tabla_afectada"]), st["mono"]),
            str(e.get("id_registro") or "—"),
            Paragraph(escape(short_text(resumen_json, 72)), st["cell"]),
        ])
    elements.append(_styled_table(
        ["ID", "Fecha y Hora", "Usuario", "Acción", "Tabla Afectada", "Reg. ID", "Detalle del Cambio"],
        ev_rows, [40, 96, 105, 62, 108, 48, 311], center_cols={0, 1, 3, 5}, badge_col=3,
    ))

    meta = {
        "empresa": empresa,
        "titulo": "Resumen Gerencial de Auditoría y Control Interno",
        "subtitulo": "Trazabilidad de cambios en BD, control de arqueos de caja, anulaciones y mermas",
        "codigo": "REP-AUD-PDF",
        "usuario": usuario,
        "fecha": ahora_peru().strftime("%d/%m/%Y %H:%M"),
    }
    return _build_pdf(meta, elements)


# ---------------------------------------------------------------------------
# 4. PDF Ejecutivo: Pronóstico IA SARIMA / ARIMA y Plan de Abastecimiento
# ---------------------------------------------------------------------------

def generar_pdf_sarima(
    empresa: str,
    usuario: str,
    pronostico: dict[str, Any],
    resumen_global: dict[str, Any],
) -> BytesIO:
    st = _styles()
    prod = pronostico["producto"]
    pm = pronostico["parametros_modelo"]
    cal = pronostico["calidad_datos"]
    met = pronostico["metricas_pronostico"]
    pol = pronostico["politica_inventario"]
    res_g = resumen_global["resumen"]
    sugerencias = resumen_global["sugerencias_compra"]

    estado_color = {
        "AGOTADO": RED, "CRITICO": RED, "REORDEN": AMBER, "SOBRESTOCK": PURPLE, "OPTIMO": EMERALD,
    }.get(pol["estado"], SLATE_500)

    elements: list[Any] = [
        _kpi_row([
            ("Modelo IA Activo", short_text(pm["algoritmo"], 22), f"Calidad: {cal['estado']} ({cal['dias_con_ventas']} días con venta)", BLUE),
            ("Demanda Proyectada", f"{met['demanda_total_proyectada']} uds", f"Prom: {met['demanda_diaria_promedio']} uds/día ({pm['dias_proyectados']}d)", SKY),
            ("Política ROP / SS", f"ROP {pol['punto_reorden']}  ·  SS {pol['stock_seguridad']}", f"Stock disp: {prod['stock_disponible']} · Lead Time: {prod['lead_time_dias']}d", estado_color),
            ("Estado y Sugerencia", pol["estado"], f"Pedir: {pol['cantidad_sugerida_compra']} uds ({fmt_soles(pol['inversion_estimada_pen']) if pol['costo_conocido'] else 'Por confirmar'})", estado_color),
        ]),
        Spacer(1, 10),
        draw_sarima_chart(
            f"Pronóstico de Demanda IA — {prod['sku']} · {short_text(prod['nombre'], 52)}",
            pronostico["timeline_grafica"],
            pm["algoritmo"],
            width=PRINT_WIDTH,
            height=215,
        ),
        Spacer(1, 8),
        Paragraph(
            f"<b>Diagnóstico IA:</b> {escape(pol['mensaje'])} "
            f"Cobertura estimada: <b>{pol['dias_cobertura'] if pol['dias_cobertura'] is not None else 'N/A'} días</b> · "
            f"Nivel de servicio: <b>{pm['nivel_servicio_porcentaje']}% (Z = {pm['z_score']})</b> · "
            f"Desviación diaria: <b>{met['desviacion_estandar_demanda']} uds</b> · "
            f"Corte de datos: <b>{cal['fecha_corte']}</b>.",
            st["note"],
        ),
        Spacer(1, 8),
    ]

    # Tabla de pronóstico diario futuro
    futuros = [pt for pt in pronostico["timeline_grafica"] if pt.get("pronostico") is not None]
    if futuros:
        f_rows = []
        acum = 0.0
        for idx, pt in enumerate(futuros, 1):
            val = float(pt["pronostico"] or 0)
            acum += val
            f_rows.append([
                f"Día +{idx}",
                pt["fecha"],
                fmt_num(pt["limite_inferior"], 2),
                fmt_num(val, 2),
                fmt_num(pt["limite_superior"], 2),
                fmt_num(acum, 1),
            ])
        elements.append(KeepTogether([
            Paragraph(f"Proyección Diaria Detallada ({pm['dias_proyectados']} días) — {prod['sku']}", st["sec"]),
            _styled_table(
                ["Horizonte", "Fecha", "Límite Inferior", "Pronóstico IA (uds)", "Límite Superior", "Demanda Acumulada"],
                f_rows, [85, 115, 130, 150, 130, 160], right_cols={2, 3, 4, 5}, center_cols={0, 1},
            ),
            Spacer(1, 10),
        ]))

    # Sección Global de Abastecimiento (gráfico Stock vs ROP + tabla prioritaria)
    top_alertas = [(a["sku"], float(a["stock_disponible"]), float(a["punto_reorden"])) for a in sugerencias[:12]]
    elements.append(KeepTogether([
        Paragraph(
            f"Plan Global de Abastecimiento Inteligente — {res_g['total_productos_en_alerta']} SKUs en Alerta "
            f"(Inversión Estimada: {fmt_soles(res_g['inversion_total_estimada_pen'])})",
            st["sec"],
        ),
        draw_grouped_stock_rop_chart(
            "Top 12 Productos en Alerta: Stock Disponible vs Punto de Reorden (ROP)",
            top_alertas,
            width=PRINT_WIDTH,
            height=175,
        ),
        Spacer(1, 8),
    ]))

    if sugerencias:
        sug_rows = []
        for a in sugerencias[:30]:
            sug_rows.append([
                a["prioridad"],
                Paragraph(escape(a["sku"]), st["mono"]),
                Paragraph(escape(short_text(a["producto"], 38)), st["cell"]),
                Paragraph(escape(short_text(a["proveedor"], 26)), st["cell"]),
                fmt_num(a["stock_disponible"], 1),
                fmt_num(a["punto_reorden"], 1),
                fmt_num(a["demanda_diaria_estimada"], 2),
                f"{a['lead_time_dias']}d",
                fmt_num(a["cantidad_sugerida"], 0),
                fmt_soles(a["costo_estimado_pen"]) if a["costo_conocido"] else "Por confirmar",
            ])
        sug_rows.append([
            "TOTAL", f"{len(sugerencias)} SKUs", f"{res_g['productos_criticos']} prioridad ALTA",
            "", "", "", "", "", fmt_num(sum(a["cantidad_sugerida"] for a in sugerencias), 0),
            fmt_soles(res_g["inversion_total_estimada_pen"]),
        ])
        elements.append(_styled_table(
            ["Prioridad", "SKU", "Producto", "Proveedor Principal", "Stock", "ROP", "Dem/día", "LT", "Pedir", "Inversión PEN"],
            sug_rows, [56, 58, 178, 130, 48, 52, 52, 34, 58, 104],
            right_cols={4, 5, 6, 8, 9}, center_cols={0, 7}, badge_col=0, has_total_row=True,
        ))

    meta = {
        "empresa": empresa,
        "titulo": "Reporte Predictivo IA (SARIMA/ARIMA) y Reposición ROP",
        "subtitulo": f"Producto analizado: {prod['sku']} - {short_text(prod['nombre'], 46)} • Cobertura objetivo: {res_g['cobertura_dias']} días",
        "codigo": "REP-IA-SARIMA",
        "usuario": usuario,
        "fecha": ahora_peru().strftime("%d/%m/%Y %H:%M"),
    }
    return _build_pdf(meta, elements)
