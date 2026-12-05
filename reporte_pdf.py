"""Genera el informe PDF para llevar al ingeniero."""
from datetime import date

from fpdf import FPDF

COLORES = {"verde": (46, 160, 67), "amarillo": (230, 170, 0), "rojo": (210, 40, 40)}


def _t(s) -> str:
    # Las fuentes base del PDF usan latin-1: tildes y ñ funcionan, emojis no.
    return str(s).replace("—", "-").replace("–", "-").replace("“", '"').replace("”", '"').encode("latin-1", "replace").decode("latin-1")


def generar_pdf(diag, nivel, motivos, respuestas, filas, total) -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(True, 15)
    pdf.add_page()
    w = pdf.epw

    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(w, 10, _t("Casa Segura - Informe de revisión sísmica"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(w, 5, _t(f"Fecha: {date.today():%d/%m/%Y}  ·  Pre-diagnóstico con IA, NO reemplaza a un ingeniero civil colegiado."), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    r, g, b = COLORES[nivel]
    pdf.set_fill_color(r, g, b)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(w, 12, _t(f"  Riesgo: {nivel.upper()}   ·   Puntaje de seguridad: {diag.puntaje_seguridad}/100"), fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(3)

    def titulo(t):
        pdf.ln(2)
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(w, 7, _t(t), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)

    def parrafo(t):
        pdf.multi_cell(w, 5, _t(t), new_x="LMARGIN", new_y="NEXT")

    titulo("Datos de la vivienda")
    for k, v in respuestas.items():
        parrafo(f"- {k}: {v}")

    titulo("Resumen")
    parrafo(diag.resumen)

    if motivos:
        titulo("Alertas por reglas de autoconstrucción")
        for m in motivos:
            parrafo(f"- {m}")

    titulo("Lo que se vio en las fotos")
    for h in diag.hallazgos:
        parrafo(f"- Foto {h.foto} · {h.elemento} · gravedad {h.gravedad}: {h.problema}. {h.por_que_importa}")

    titulo("Plan de refuerzo (por prioridad)")
    for a in sorted(diag.plan, key=lambda a: a.prioridad):
        extra = " [requiere ingeniero]" if a.requiere_ingeniero else ""
        pdf.set_font("Helvetica", "B", 10)
        parrafo(f"{a.prioridad}. {a.titulo}{extra}")
        pdf.set_font("Helvetica", "", 10)
        parrafo(a.que_hacer)

    titulo("Presupuesto referencial (soles)")
    pdf.set_font("Helvetica", "B", 9)
    cols = [("Material", 0.46), ("Cant.", 0.1), ("Unidad", 0.12), ("P.unit.", 0.14), ("Subtotal", 0.18)]
    for c, f in cols:
        pdf.cell(w * f, 6, _t(c), border=1)
    pdf.ln()
    pdf.set_font("Helvetica", "", 9)
    for fila in filas:
        vals = [fila["Material"][:48], fila["Cantidad"], fila["Unidad"], f"{fila['P. unit. (S/)']:.2f}", f"{fila['Subtotal (S/)']:.2f}"]
        for (c, f), v in zip(cols, vals):
            pdf.cell(w * f, 6, _t(v), border=1)
        pdf.ln()
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(w * 0.82, 7, _t("TOTAL APROXIMADO"), border=1)
    pdf.cell(w * 0.18, 7, _t(f"S/ {total:,.2f}"), border=1, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "I", 8)
    parrafo("Precios referenciales de Lima, pueden variar según ferretería y zona.")

    titulo("Explicación del maestro de obra")
    parrafo(diag.explicacion_maestro)

    titulo("Limitaciones")
    parrafo(diag.limitaciones)

    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 10)
    parrafo("IMPORTANTE: Este informe es una orientación generada con inteligencia artificial (Claude, de Anthropic). "
            "No es un peritaje ni reemplaza la evaluación de un ingeniero civil colegiado. La decisión final es suya.")
    return bytes(pdf.output())
