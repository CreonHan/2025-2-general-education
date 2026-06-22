import io
import re
from pathlib import Path

import pdfplumber
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "多模态大模型项目阅读与运行报告.pdf"
LABELS = {"姓名", "学号", "班级"}


def find_personal_pdf():
    candidates = []
    for path in ROOT.glob("*.pdf"):
        if re.match(r"\d{6,}[\u4e00-\u9fff]{2,5}_", path.stem):
            candidates.append(path)
    if len(candidates) != 1:
        raise RuntimeError(f"Expected one personally named PDF, found {len(candidates)}")
    return candidates[0]


def find_redaction_rows(pdf_path):
    rows = []
    with pdfplumber.open(pdf_path) as pdf:
        page = pdf.pages[0]
        words = page.extract_words()
        for word in words:
            if word["text"] in LABELS:
                rows.append(
                    {
                        "label": word["text"],
                        "top": float(word["top"]),
                        "bottom": float(word["bottom"]),
                    }
                )
        width = float(page.width)
        height = float(page.height)
    if {row["label"] for row in rows} != LABELS:
        raise RuntimeError("Could not locate all personal information rows")
    return width, height, rows


def make_overlay(width, height, rows):
    buffer = io.BytesIO()
    layer = canvas.Canvas(buffer, pagesize=(width, height))
    layer.setFillColorRGB(1, 1, 1)
    for row in rows:
        y_bottom = height - row["bottom"] - 5
        y_top = height - row["top"] + 5
        layer.rect(150, y_bottom, 190, y_top - y_bottom, fill=1, stroke=0)
        line_y = height - row["bottom"] - 1
        layer.setStrokeColorRGB(0.12, 0.12, 0.12)
        layer.setLineWidth(0.7)
        layer.line(162, line_y, 250, line_y)
        layer.setFillColorRGB(1, 1, 1)
    layer.save()
    buffer.seek(0)
    return PdfReader(buffer).pages[0]


def main():
    source = find_personal_pdf()
    width, height, rows = find_redaction_rows(source)
    overlay = make_overlay(width, height, rows)

    reader = PdfReader(source)
    writer = PdfWriter()
    for index, page in enumerate(reader.pages):
        if index == 0:
            page.merge_page(overlay, over=True)
        writer.add_page(page)

    writer.add_metadata(
        {
            "/Title": "从零构建多模态大模型项目阅读与运行报告",
            "/Subject": "Transformer、ViT 与多模态模型课程实践",
            "/Author": "",
            "/Keywords": "Transformer, ViT, MLLM, PyTorch",
            "/Creator": "PDF anonymization",
            "/Producer": "pypdf",
        }
    )
    with OUTPUT.open("wb") as file:
        writer.write(file)

    print("SOURCE_NAME_REDACTED=True")
    print(OUTPUT)


if __name__ == "__main__":
    main()
