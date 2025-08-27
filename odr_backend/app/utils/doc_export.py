from docx import Document
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from textwrap import wrap
import io

def build_docx(options: list[dict], case_title: str) -> bytes:
    doc = Document()
    doc.add_heading(f"Proposed Settlement Options – {case_title}", level=1)
    for opt in options:
        doc.add_heading(opt["title"], level=2)
        for para in opt["body"].split("\n"):
            if para.strip():
                doc.add_paragraph(para.strip())
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()

def build_pdf(options: list[dict], case_title: str) -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4
    y = height - 40
    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, y, f"Proposed Settlement Options {case_title}")
    y -= 30
    c.setFont("Helvetica", 11)
    for opt in options:
        c.setFont("Helvetica-Bold", 12)
        c.drawString(40, y, opt["title"]); y -= 18
        c.setFont("Helvetica", 11)
        for line in opt["body"].split("\n"):
            for line2 in wrap(line, 95):
                if y < 60:
                    c.showPage(); y = height - 40; c.setFont("Helvetica", 11)
                c.drawString(40, y, line2); y -= 14
        y -= 10
    c.showPage()
    c.save()
    return buf.getvalue()
