import io
import json

def etiqueta(payload, ancho=100, alto=150):
    import qrcode
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import mm
    from reportlab.lib.utils import ImageReader
    png = io.BytesIO()
    qrcode.make(json.dumps(payload, ensure_ascii=False, default=str)).save(png, format="PNG")
    pdf = io.BytesIO()
    w, h = ancho * mm, alto * mm
    c = canvas.Canvas(pdf, pagesize=(w, h))
    c.setFont("Helvetica-Bold", 12)
    c.drawString(12, h-24, "AGROTECH / TRAZABILIDAD")
    size = min(w-30, h*.42)
    c.drawImage(ImageReader(io.BytesIO(png.getvalue())), (w-size)/2, h-38-size, size, size)
    y = h-50-size
    for key, value in payload.items():
        for offset, line in enumerate([key.replace("_", " ").upper()] + [str(value)[i:i+40] for i in range(0, max(1,len(str(value))),40)]):
            if y < 20:
                c.showPage()
                y = h-20
            c.setFont("Helvetica-Bold" if offset == 0 else "Helvetica", 8)
            c.drawString(12, y, line)
            y -= 11
        y -= 4
    c.save()
    return png.getvalue(), pdf.getvalue()

def zpl_bin(payload):
    # Etiqueta de 100 x 150 mm para impresora ZPL a 203 dpi.
    # Texto ASCII limpio para impedir que un campo inserte órdenes ZPL.
    import unicodedata
    def clean(value):
        value = unicodedata.normalize("NFKD", str(value)).encode("ascii", "ignore").decode()
        return "".join(c for c in value if c.isalnum() or c in " ._-:/")[:90]
    lines = ["^XA", "^PW800", "^LL1200", "^FO40,35^A0N,42,42^FDAGROTECH / BIN^FS"]
    y = 110
    for key, value in payload.items():
        lines.append(f"^FO40,{y}^A0N,28,28^FD{clean(key)}: {clean(value)}^FS")
        y += 50
    lines.append(f"^FO40,{y+20}^BQN,2,6^FDLA,{clean(payload.get('bin', payload.get('codigo','')))}^FS")
    lines.append("^XZ")
    return "\n".join(lines).encode("ascii")
