from pathlib import Path

from pypdf import PdfReader, PdfWriter


ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "tmp" / "报告_去个人信息_Word导出.pdf"
OUTPUT = ROOT / "多模态大模型项目阅读与运行报告.pdf"


def main():
    reader = PdfReader(INPUT)
    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    writer.add_metadata(
        {
            "/Title": "从零构建多模态大模型项目阅读与运行报告",
            "/Subject": "Transformer、ViT 与多模态模型课程实践",
            "/Author": "",
            "/Keywords": "Transformer, ViT, MLLM, PyTorch",
            "/Creator": "Microsoft Word",
            "/Producer": "pypdf",
        }
    )
    with OUTPUT.open("wb") as file:
        writer.write(file)
    print(OUTPUT)


if __name__ == "__main__":
    main()
