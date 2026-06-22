import re
import shutil
import tempfile
import zipfile
from pathlib import Path

from docx import Document


ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "多模态大模型项目阅读与运行报告.docx"
INTERMEDIATE = ROOT / "tmp" / "报告_去个人信息_处理中.docx"

PERSONAL_LABELS = {"姓名", "学号", "班级"}
NEUTRAL_FIELDS = {
    "姓名": "________________",
    "学号": "________________",
    "班级": "________________",
    "完成日期": "2026 年 6 月",
}


def collect_filename_tokens():
    tokens = set()
    for path in ROOT.glob("*.pdf"):
        stem = path.stem
        match = re.match(r"(?P<id>\d{6,})\s*(?P<name>[\u4e00-\u9fff]{2,5})?_", stem)
        if match:
            tokens.add(match.group("id"))
            if match.group("name"):
                tokens.add(match.group("name"))
    return tokens


def replace_all_xml_tokens(docx_path, tokens):
    with tempfile.TemporaryDirectory(dir=ROOT / "tmp") as td:
        td_path = Path(td)
        unpacked = td_path / "unpacked"
        unpacked.mkdir()
        with zipfile.ZipFile(docx_path, "r") as zin:
            zin.extractall(unpacked)

        for xml_path in unpacked.rglob("*.xml"):
            raw = xml_path.read_text(encoding="utf-8")
            updated = raw
            for token in tokens:
                if token:
                    updated = updated.replace(token, "")
            if updated != raw:
                xml_path.write_text(updated, encoding="utf-8")

        rebuilt = td_path / "rebuilt.docx"
        with zipfile.ZipFile(rebuilt, "w", zipfile.ZIP_DEFLATED) as zout:
            for path in unpacked.rglob("*"):
                if path.is_file():
                    zout.write(path, path.relative_to(unpacked))
        shutil.copy2(rebuilt, docx_path)


def main():
    (ROOT / "tmp").mkdir(exist_ok=True)
    document = Document(INPUT)
    sensitive_tokens = collect_filename_tokens()

    for table in document.tables:
        for row in table.rows:
            if len(row.cells) < 2:
                continue
            label = row.cells[0].text.strip()
            value = row.cells[1].text.strip()
            if label in PERSONAL_LABELS and value:
                sensitive_tokens.add(value)
            if label in NEUTRAL_FIELDS:
                row.cells[1].text = NEUTRAL_FIELDS[label]

    props = document.core_properties
    props.author = ""
    props.last_modified_by = ""
    props.comments = ""
    props.category = ""
    props.identifier = ""
    props.language = ""
    props.version = ""
    props.title = "从零构建多模态大模型项目阅读与运行报告"
    props.subject = "Transformer、ViT 与多模态模型课程实践"
    props.keywords = "Transformer, ViT, MLLM, PyTorch"

    document.save(INTERMEDIATE)
    replace_all_xml_tokens(INTERMEDIATE, sensitive_tokens)

    print("Sensitive token count:", len(sensitive_tokens))
    print("Intermediate:", INTERMEDIATE)


if __name__ == "__main__":
    main()
