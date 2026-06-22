from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parent
PAGES_DIR = ROOT / "tmp" / "pdf_flatten_pages"
OUTPUT = ROOT / "多模态大模型项目阅读与运行报告_扁平化.pdf"


def main():
    images = sorted(PAGES_DIR.glob("page-*.png"))
    if not images:
        raise RuntimeError("No rendered PDF pages found")

    pdf = canvas.Canvas(str(OUTPUT), pagesize=letter)
    pdf.setTitle("从零构建多模态大模型项目阅读与运行报告")
    pdf.setSubject("Transformer、ViT 与多模态模型课程实践")
    pdf.setAuthor("")
    pdf.setKeywords("Transformer, ViT, MLLM, PyTorch")
    for image in images:
        pdf.drawImage(str(image), 0, 0, width=letter[0], height=letter[1])
        pdf.showPage()
    pdf.save()
    print(OUTPUT)


if __name__ == "__main__":
    main()
