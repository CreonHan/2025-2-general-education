"""Remove user-entered personal information from the assignment report."""

from __future__ import annotations

from pathlib import Path

from docx import Document


REPORT = Path(__file__).resolve().parent / "作业5实验报告.docx"
BLANK = "________________"
PERSONAL_FIELD_LABELS = {
    "学生姓名",
    "姓名",
    "学号",
    "学　　号",
    "班级",
    "班　　级",
    "学院专业",
    "学院/专业",
}


def iter_paragraphs(document: Document):
    yield from document.paragraphs
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                yield from cell.paragraphs
    for section in document.sections:
        yield from section.header.paragraphs
        yield from section.footer.paragraphs
        yield from section.first_page_header.paragraphs
        yield from section.first_page_footer.paragraphs


def replace_text(paragraph, old: str, new: str) -> None:
    if not old or old not in paragraph.text:
        return

    # Preserve formatting when the value is contained in one run.
    for run in paragraph.runs:
        if old in run.text:
            run.text = run.text.replace(old, new)
            return

    # Fallback for values split across multiple runs.
    paragraph.text = paragraph.text.replace(old, new)


def main() -> None:
    document = Document(REPORT)
    personal_values: set[str] = set()

    for table in document.tables:
        for row in table.rows:
            if len(row.cells) < 2:
                continue
            label = row.cells[0].text.strip()
            if label in PERSONAL_FIELD_LABELS:
                value = row.cells[1].text.strip()
                if value and value != BLANK:
                    personal_values.add(value)
                row.cells[1].text = BLANK

    for paragraph in iter_paragraphs(document):
        for value in personal_values:
            replace_text(paragraph, value, BLANK)

    properties = document.core_properties
    properties.author = ""
    properties.last_modified_by = ""
    properties.comments = ""

    document.save(REPORT)
    print(f"Sanitized: {REPORT}")
    print(f"Personal fields cleared: {len(personal_values)}")


if __name__ == "__main__":
    main()
