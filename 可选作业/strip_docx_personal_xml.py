import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parent
ORIGINAL = ROOT / "多模态大模型项目阅读与运行报告.docx"
SANITIZED = ROOT / "多模态大模型项目阅读与运行报告_去个人信息.docx"
TEMP_OUTPUT = ROOT / "tmp" / "报告_去个人信息_XML清理.docx"

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
PERSONAL_LABELS = {"姓名", "学号", "班级"}


def cell_text(cell):
    return "".join(node.text or "" for node in cell.iter(f"{W}t")).strip()


def collect_tokens():
    tokens = set()

    with zipfile.ZipFile(ORIGINAL, "r") as archive:
        root = ET.fromstring(archive.read("word/document.xml"))
    for row in root.iter(f"{W}tr"):
        cells = list(row.findall(f"{W}tc"))
        if len(cells) < 2:
            continue
        label = cell_text(cells[0])
        value = cell_text(cells[1])
        if label in PERSONAL_LABELS and value:
            tokens.add(value)

    for path in ROOT.glob("*.pdf"):
        match = re.match(r"(?P<id>\d{6,})\s*(?P<name>[\u4e00-\u9fff]{2,5})?_", path.stem)
        if match:
            tokens.add(match.group("id"))
            if match.group("name"):
                tokens.add(match.group("name"))

    return {token for token in tokens if token}


def main():
    tokens = collect_tokens()
    TEMP_OUTPUT.parent.mkdir(exist_ok=True)

    with zipfile.ZipFile(SANITIZED, "r") as zin, zipfile.ZipFile(
        TEMP_OUTPUT, "w", zipfile.ZIP_DEFLATED
    ) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename.endswith(".xml") or item.filename.endswith(".rels"):
                text = data.decode("utf-8")
                for token in tokens:
                    text = text.replace(token, "")
                data = text.encode("utf-8")
            zout.writestr(item, data)

    TEMP_OUTPUT.replace(SANITIZED)
    print("Removed token count:", len(tokens))
    print(SANITIZED)


if __name__ == "__main__":
    main()
