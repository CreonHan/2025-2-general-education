from pathlib import Path
import html
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "作业4实验分析报告.md"
OUTPUT_DIR = ROOT / "output" / "pdf"
OUTPUT = OUTPUT_DIR / "基于GPT-5.5的中医辨证推理提示词评测.pdf"


def register_fonts():
    pdfmetrics.registerFont(TTFont("ChineseBody", r"C:\Windows\Fonts\simfang.ttf"))
    pdfmetrics.registerFont(TTFont("ChineseBold", r"C:\Windows\Fonts\simhei.ttf"))
    pdfmetrics.registerFont(TTFont("ChineseKai", r"C:\Windows\Fonts\simkai.ttf"))


def inline_markup(text):
    text = html.escape(text.strip())
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`(.+?)`", r'<font name="Courier">\1</font>', text)
    return text


def styles():
    base = getSampleStyleSheet()
    return {
        "body": ParagraphStyle(
            "Body",
            parent=base["BodyText"],
            fontName="ChineseBody",
            fontSize=10.5,
            leading=18,
            alignment=TA_LEFT,
            firstLineIndent=21,
            spaceAfter=5,
            textColor=colors.HexColor("#222222"),
        ),
        "abstract": ParagraphStyle(
            "Abstract",
            parent=base["BodyText"],
            fontName="ChineseKai",
            fontSize=10.5,
            leading=18,
            alignment=TA_LEFT,
            firstLineIndent=21,
            spaceAfter=7,
        ),
        "h1": ParagraphStyle(
            "H1",
            parent=base["Heading1"],
            fontName="ChineseBold",
            fontSize=16,
            leading=22,
            spaceBefore=12,
            spaceAfter=9,
            keepWithNext=True,
            textColor=colors.HexColor("#17365D"),
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=base["Heading2"],
            fontName="ChineseBold",
            fontSize=13,
            leading=19,
            spaceBefore=9,
            spaceAfter=6,
            keepWithNext=True,
            textColor=colors.HexColor("#244A73"),
        ),
        "list": ParagraphStyle(
            "List",
            parent=base["BodyText"],
            fontName="ChineseBody",
            fontSize=10.5,
            leading=18,
            leftIndent=18,
            firstLineIndent=-12,
            spaceAfter=3,
        ),
        "code": ParagraphStyle(
            "Code",
            parent=base["Code"],
            fontName="ChineseBody",
            fontSize=9,
            leading=14,
            leftIndent=12,
            rightIndent=12,
            borderColor=colors.HexColor("#D9E2F3"),
            borderWidth=0.6,
            borderPadding=8,
            backColor=colors.HexColor("#F6F8FB"),
            spaceBefore=5,
            spaceAfter=7,
        ),
        "formula": ParagraphStyle(
            "Formula",
            parent=base["BodyText"],
            fontName="ChineseBody",
            fontSize=10.5,
            leading=17,
            alignment=TA_CENTER,
            spaceBefore=3,
            spaceAfter=6,
        ),
        "keyword": ParagraphStyle(
            "Keyword",
            parent=base["BodyText"],
            fontName="ChineseBody",
            fontSize=10.5,
            leading=18,
            spaceBefore=4,
            spaceAfter=8,
        ),
        "table": ParagraphStyle(
            "TableText",
            parent=base["BodyText"],
            fontName="ChineseBody",
            fontSize=8.8,
            leading=13,
            alignment=TA_LEFT,
        ),
        "table_head": ParagraphStyle(
            "TableHead",
            parent=base["BodyText"],
            fontName="ChineseBold",
            fontSize=9,
            leading=13,
            alignment=TA_CENTER,
            textColor=colors.white,
        ),
    }


def make_table(rows, style_map):
    col_count = len(rows[0])
    page_width = A4[0] - 48 * mm
    if col_count == 3:
        widths = [28 * mm, page_width - 65 * mm, 37 * mm]
    elif col_count == 4:
        widths = [28 * mm, 45 * mm, 31 * mm, page_width - 104 * mm]
    elif col_count == 5:
        widths = [25 * mm, 39 * mm, 29 * mm, 31 * mm, page_width - 124 * mm]
    else:
        widths = [page_width / col_count] * col_count

    formatted = []
    for row_index, row in enumerate(rows):
        paragraph_style = style_map["table_head"] if row_index == 0 else style_map["table"]
        formatted.append([Paragraph(inline_markup(cell), paragraph_style) for cell in row])

    table = Table(formatted, colWidths=widths, repeatRows=1, hAlign="CENTER")
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4472C4")),
                ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#A6A6A6")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (0, 0), (-1, 0), "CENTER"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F6FA")]),
            ]
        )
    )
    return table


def parse_markdown(text, style_map):
    lines = text.splitlines()
    story = []
    index = 1  # H1 is rendered on the cover.
    in_code = False
    code_lines = []
    in_formula = False
    formula_lines = []

    while index < len(lines):
        raw = lines[index]
        stripped = raw.strip()

        if stripped.startswith("```"):
            if in_code:
                code_text = "<br/>".join(html.escape(line) for line in code_lines)
                story.append(Paragraph(code_text, style_map["code"]))
                code_lines = []
                in_code = False
            else:
                in_code = True
            index += 1
            continue

        if in_code:
            code_lines.append(raw)
            index += 1
            continue

        if stripped == "$$":
            if in_formula:
                formula = " ".join(formula_lines)
                formula = (
                    formula.replace(r"\frac", "分式")
                    .replace(r"\times", "×")
                    .replace("{", "(")
                    .replace("}", ")")
                    .replace("_", "")
                    .replace("\\", "")
                )
                story.append(Paragraph(html.escape(formula), style_map["formula"]))
                formula_lines = []
                in_formula = False
            else:
                in_formula = True
            index += 1
            continue

        if in_formula:
            formula_lines.append(stripped)
            index += 1
            continue

        if stripped.startswith("|") and index + 1 < len(lines):
            next_line = lines[index + 1].strip()
            if next_line.startswith("|") and "---" in next_line:
                rows = []
                header = [cell.strip() for cell in stripped.strip("|").split("|")]
                rows.append(header)
                index += 2
                while index < len(lines) and lines[index].strip().startswith("|"):
                    rows.append([cell.strip() for cell in lines[index].strip().strip("|").split("|")])
                    index += 1
                story.append(Spacer(1, 3))
                story.append(make_table(rows, style_map))
                story.append(Spacer(1, 7))
                continue

        if not stripped:
            index += 1
            continue

        if stripped.startswith("## "):
            story.append(Paragraph(inline_markup(stripped[3:]), style_map["h1"]))
        elif stripped.startswith("### "):
            story.append(Paragraph(inline_markup(stripped[4:]), style_map["h2"]))
        elif re.match(r"^\d+\.\s", stripped):
            content = re.sub(r"^(\d+)\.\s+", r"\1. ", stripped)
            story.append(Paragraph(inline_markup(content), style_map["list"]))
        elif stripped.startswith("- "):
            story.append(Paragraph("- " + inline_markup(stripped[2:]), style_map["list"]))
        elif re.match(r"^\*\*(Accuracy|Precision|Recall|F1)\s*=", stripped):
            story.append(Paragraph(inline_markup(stripped), style_map["formula"]))
        elif stripped.startswith("**关键词：**"):
            story.append(Paragraph(inline_markup(stripped), style_map["keyword"]))
        else:
            paragraph_style = style_map["abstract"] if story and len(story) < 4 else style_map["body"]
            story.append(Paragraph(inline_markup(stripped), paragraph_style))
        index += 1

    return story


def draw_cover(canvas, doc):
    canvas.saveState()
    width, height = A4
    canvas.setFillColor(colors.HexColor("#17365D"))
    canvas.rect(0, height - 24 * mm, width, 24 * mm, fill=1, stroke=0)
    canvas.setFillColor(colors.HexColor("#4472C4"))
    canvas.rect(0, 0, width, 7 * mm, fill=1, stroke=0)
    canvas.restoreState()


def draw_later_pages(canvas, doc):
    canvas.saveState()
    width, height = A4
    canvas.setStrokeColor(colors.HexColor("#B4C6E7"))
    canvas.setLineWidth(0.6)
    canvas.line(24 * mm, height - 16 * mm, width - 24 * mm, height - 16 * mm)
    canvas.setFont("ChineseBody", 8.5)
    canvas.setFillColor(colors.HexColor("#666666"))
    canvas.drawString(24 * mm, height - 12 * mm, "基于 GPT-5.5 的中医辨证推理提示词评测")
    canvas.drawCentredString(width / 2, 12 * mm, str(doc.page))
    canvas.restoreState()


def build_pdf():
    register_fonts()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    style_map = styles()
    source_text = SOURCE.read_text(encoding="utf-8")

    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        rightMargin=24 * mm,
        leftMargin=24 * mm,
        topMargin=23 * mm,
        bottomMargin=21 * mm,
        title="基于 GPT-5.5 的中医辨证推理提示词评测",
        author="课程作业",
        subject="中医辨证推理大模型评测",
    )

    cover_title = ParagraphStyle(
        "CoverTitle",
        fontName="ChineseBold",
        fontSize=25,
        leading=38,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#17365D"),
    )
    cover_subtitle = ParagraphStyle(
        "CoverSubtitle",
        fontName="ChineseKai",
        fontSize=15,
        leading=24,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#404040"),
    )
    cover_meta = ParagraphStyle(
        "CoverMeta",
        fontName="ChineseBody",
        fontSize=12,
        leading=25,
        alignment=TA_LEFT,
        leftIndent=48 * mm,
    )
    story = [
        Spacer(1, 48 * mm),
        Paragraph("基于 GPT-5.5 的中医辨证推理提示词评测", cover_title),
        Spacer(1, 14 * mm),
        Paragraph("CHIP 2024 中医辨证思维评测实验报告", cover_subtitle),
        Spacer(1, 42 * mm),
        Paragraph("姓名：____________________", cover_meta),
        Paragraph("学号：____________________", cover_meta),
        Paragraph("班级：____________________", cover_meta),
        Paragraph("评测模型：GPT-5.5", cover_meta),
        Spacer(1, 24 * mm),
        Paragraph("2026 年 6 月", cover_subtitle),
        PageBreak(),
    ]
    story.extend(parse_markdown(source_text, style_map))
    doc.build(story, onFirstPage=draw_cover, onLaterPages=draw_later_pages)
    print(OUTPUT)


if __name__ == "__main__":
    build_pdf()
