import io
from datetime import datetime
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, LongTable, TableStyle, Spacer, PageBreak

def crear_pdf(titulo, filas, subtitulo="",secciones=None):
    output = io.BytesIO()
    doc = SimpleDocTemplate(output, pagesize=landscape(A4), leftMargin=28, rightMargin=28, bottomMargin=35)
    styles = getSampleStyleSheet()
    cell = ParagraphStyle("cell", parent=styles["BodyText"], fontSize=8, leading=11, wordWrap="CJK")
    head = ParagraphStyle("head", parent=cell, textColor=colors.white)
    story = [Paragraph(escape(titulo), styles["Title"]), Paragraph(escape(subtitulo), cell), Spacer(1, 12)]
    for encabezado,texto in secciones or []:
        story.extend([Paragraph(escape(encabezado),styles['Heading3']),Paragraph(escape(texto),cell),Spacer(1,5)])
    if filas:
        columnas = list(dict.fromkeys(k for fila in filas for k in fila))
        grupos = [columnas] if len(columnas) <= 6 else [columnas[:1] + columnas[i:i+5] for i in range(1, len(columnas), 5)]
        for indice, grupo in enumerate(grupos):
            if indice:
                story.append(PageBreak())
            celdas = [[Paragraph(escape(str(c)), head) for c in grupo]]
            for fila in filas:
                celdas.append([Paragraph(escape(str(fila.get(c) if fila.get(c) is not None else "Sin registrar")), cell) for c in grupo])
            tabla = LongTable(celdas, colWidths=[doc.width / len(grupo)] * len(grupo), repeatRows=1)
            tabla.setStyle(TableStyle([
                ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#174c40")),
                ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#eef4f0")]),
                ("VALIGN", (0,0), (-1,-1), "TOP"), ("TOPPADDING", (0,0), (-1,-1), 6),
                ("BOTTOMPADDING", (0,0), (-1,-1), 6),
            ]))
            story.append(tabla)
    else:
        story.append(Paragraph("No hay registros para la selección.", cell))
    def pie(canvas, documento):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.drawString(28, 18, "AGROTECH · " + datetime.now().strftime("%d/%m/%Y"))
        canvas.drawRightString(landscape(A4)[0]-28, 18, f"Página {documento.page}")
        canvas.restoreState()
    doc.build(story, onFirstPage=pie, onLaterPages=pie)
    return output.getvalue()
