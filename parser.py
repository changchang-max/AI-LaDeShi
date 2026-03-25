import pdfplumber
from docx import Document
from pptx import Presentation
import os


def parse_file(filepath: str) -> list[dict]:
    """解析文档，返回段落列表，每项包含 text 和 source"""
    ext = os.path.splitext(filepath)[1].lower()
    filename = os.path.basename(filepath)

    if ext == ".pdf":
        return _parse_pdf(filepath, filename)
    elif ext in (".docx", ".doc"):
        return _parse_docx(filepath, filename)
    elif ext == ".pptx":
        return _parse_pptx(filepath, filename)
    else:
        raise ValueError(f"不支持的文件格式: {ext}")


def _parse_pdf(path, filename):
    paragraphs = []
    with pdfplumber.open(path) as pdf:
        for i, page in enumerate(pdf.pages):
            text = page.extract_text()
            if text:
                for line in text.split("\n"):
                    line = line.strip()
                    if len(line) > 10:
                        paragraphs.append({
                            "text": line,
                            "source": filename,
                            "location": f"第{i+1}页"
                        })
    return paragraphs


def _parse_docx(path, filename):
    paragraphs = []
    doc = Document(path)
    for para in doc.paragraphs:
        text = para.text.strip()
        if len(text) > 10:
            paragraphs.append({
                "text": text,
                "source": filename,
                "location": "正文"
            })
    return paragraphs


def _parse_pptx(path, filename):
    paragraphs = []
    prs = Presentation(path)
    for i, slide in enumerate(prs.slides):
        for shape in slide.shapes:
            if shape.has_text_frame:
                for para in shape.text_frame.paragraphs:
                    text = para.text.strip()
                    if len(text) > 5:
                        paragraphs.append({
                            "text": text,
                            "source": filename,
                            "location": f"第{i+1}页"
                        })
    return paragraphs
