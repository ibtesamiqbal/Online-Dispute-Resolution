import io, pytesseract
from pdfminer.high_level import extract_text
from docx import Document
from PIL import Image
from typing import Tuple

from app.config import settings

if settings.TESSERACT_CMD:
    pytesseract.pytesseract.tesseract_cmd = settings.TESSERACT_CMD

def _pdf_to_text(b: bytes) -> str:
    with io.BytesIO(b) as buf:
        return extract_text(buf) or ""

def _docx_to_text(b: bytes) -> str:
    with io.BytesIO(b) as buf:
        doc = Document(buf)
        return "\n".join([p.text for p in doc.paragraphs])

def _image_to_text(b: bytes) -> str:
    with io.BytesIO(b) as buf:
        img = Image.open(buf)
        return pytesseract.image_to_string(img)

def sniff_and_parse(filename: str, content_type: str, data: bytes) -> Tuple[str, dict]:
    name = (filename or "").lower()
    ct = (content_type or "").lower()
    meta = {"filename": filename, "content_type": content_type}
    if name.endswith(".pdf") or "pdf" in ct:
        return _pdf_to_text(data), meta
    if name.endswith(".docx") or "word" in ct or "officedocument" in ct:
        return _docx_to_text(data), meta
    if name.endswith((".png",".jpg",".jpeg",".tiff",".bmp",".webp")) or "image" in ct:
        return _image_to_text(data), meta
    # Fallback: try pdf first, then OCR image
    try:
        return _pdf_to_text(data), meta
    except:
        try:
            return _image_to_text(data), meta
        except:
            return data.decode(errors="ignore"), meta
