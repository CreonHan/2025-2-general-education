from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "多模态大模型课程报告_正文.md"
SCREENSHOT = ROOT / "运行结果截图.png"
OUTPUT = ROOT / "多模态大模型项目阅读与运行报告.docx"

BLUE = RGBColor(46, 116, 181)
DARK_BLUE = RGBColor(31, 77, 120)
MUTED = RGBColor(90, 98, 108)
BODY = RGBColor(28, 31, 35)


def set_run_font(run, name="Microsoft YaHei", size=11, bold=None, color=BODY):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), "Calibri")
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), "Calibri")
    run.font.size = Pt(size)
    run.font.color.rgb = color
    if bold is not None:
        run.bold = bold


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{margin}"))
        if node is None:
            node = OxmlElement(f"w:{margin}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def add_page_field(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run("第 ")
    set_run_font(run, size=9, color=MUTED)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instr, separate, text, end])
    tail = paragraph.add_run(" 页")
    set_run_font(tail, size=9, color=MUTED)


def set_style(style, size, color, before, after, line=1.1, bold=False):
    style.font.name = "Microsoft YaHei"
    style._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    style._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), "Calibri")
    style._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), "Calibri")
    style.font.size = Pt(size)
    style.font.color.rgb = color
    style.font.bold = bold
    fmt = style.paragraph_format
    fmt.space_before = Pt(before)
    fmt.space_after = Pt(after)
    fmt.line_spacing = line


def shade_paragraph(paragraph, fill="F4F6F9"):
    p_pr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    p_pr.append(shd)
    ind = OxmlElement("w:ind")
    ind.set(qn("w:left"), "160")
    ind.set(qn("w:right"), "160")
    p_pr.append(ind)


def add_body_paragraph(doc, text):
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Pt(22)
    p.paragraph_format.keep_together = False
    run = p.add_run(text)
    set_run_font(run, size=11)
    return p


def add_reference(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.first_line_indent = Inches(-0.25)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.1
    run = p.add_run(text)
    set_run_font(run, size=9.5, color=MUTED)


def configure_document(doc):
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    set_style(doc.styles["Normal"], 11, BODY, 0, 6, 1.1, False)
    set_style(doc.styles["Heading 1"], 16, BLUE, 16, 8, 1.1, True)
    set_style(doc.styles["Heading 2"], 13, BLUE, 12, 6, 1.1, True)
    set_style(doc.styles["Heading 3"], 12, DARK_BLUE, 8, 4, 1.1, True)

    for sec in doc.sections:
        hp = sec.header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        hr = hp.add_run("课程可选作业  |  多模态大模型项目实践")
        set_run_font(hr, size=9, color=MUTED)
        add_page_field(sec.footer.paragraphs[0])


def add_cover(doc):
    for _ in range(3):
        doc.add_paragraph()

    kicker = doc.add_paragraph()
    kicker.alignment = WD_ALIGN_PARAGRAPH.CENTER
    kicker.paragraph_format.space_after = Pt(14)
    run = kicker.add_run("课程可选作业报告")
    set_run_font(run, size=12, bold=True, color=BLUE)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(12)
    run = title.add_run("从零构建多模态大模型\n项目阅读与运行报告")
    set_run_font(run, size=27, bold=True, color=DARK_BLUE)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.space_after = Pt(34)
    run = subtitle.add_run("基于 MLLM_from_scratch_with_extension")
    set_run_font(run, size=12.5, color=MUTED)

    table = doc.add_table(rows=4, cols=2)
    table.autofit = False
    table.columns[0].width = Inches(1.25)
    table.columns[1].width = Inches(4.25)
    rows = [("姓名", "________________"), ("学号", "________________"),
            ("班级", "________________"), ("完成日期", "2026 年 6 月")]
    for row, (label, value) in zip(table.rows, rows):
        row.cells[0].width = Inches(1.25)
        row.cells[1].width = Inches(4.25)
        for cell in row.cells:
            set_cell_margins(cell, top=110, bottom=110, start=140, end=140)
            tc_pr = cell._tc.get_or_add_tcPr()
            shd = OxmlElement("w:shd")
            shd.set(qn("w:fill"), "FFFFFF")
            tc_pr.append(shd)
        p0 = row.cells[0].paragraphs[0]
        p1 = row.cells[1].paragraphs[0]
        r0 = p0.add_run(label)
        r1 = p1.add_run(value)
        set_run_font(r0, size=11, bold=True, color=DARK_BLUE)
        set_run_font(r1, size=11)

    note = doc.add_paragraph()
    note.alignment = WD_ALIGN_PARAGRAPH.CENTER
    note.paragraph_format.space_before = Pt(30)
    note.paragraph_format.space_after = Pt(0)
    run = note.add_run("阅读范围：README、Transformer、ViT、GPT、Connector 与 MLLM 核心代码")
    set_run_font(run, size=9.5, color=MUTED)

    doc.add_page_break()


def parse_markdown():
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    title = lines[0].removeprefix("# ").strip()
    blocks = []
    paragraph = []
    for line in lines[1:]:
        stripped = line.strip()
        if not stripped:
            if paragraph:
                blocks.append(("p", " ".join(paragraph)))
                paragraph = []
            continue
        if stripped.startswith("## "):
            if paragraph:
                blocks.append(("p", " ".join(paragraph)))
                paragraph = []
            blocks.append(("h1", stripped[3:]))
        elif stripped.startswith("# "):
            continue
        else:
            paragraph.append(stripped)
    if paragraph:
        blocks.append(("p", " ".join(paragraph)))
    return title, blocks


def add_report_body(doc):
    _, blocks = parse_markdown()
    refs = False
    inserted_figure = False

    lead = doc.add_paragraph()
    lead.paragraph_format.space_after = Pt(12)
    shade_paragraph(lead)
    run = lead.add_run(
        "报告说明：本次实践在 CPU 环境完成小型 ViT 分类前向、损失计算和反向传播，"
        "并运行 Transformer 基础测试。完整数据集训练因本机算力与数据条件未执行。"
    )
    set_run_font(run, size=10.5, color=DARK_BLUE)

    for kind, text in blocks:
        if kind == "h1":
            refs = text == "参考资料"
            p = doc.add_paragraph(text, style="Heading 1")
            p.paragraph_format.keep_with_next = True
            continue

        if refs:
            clean = text
            if len(clean) > 2 and clean[0].isdigit() and clean[1] == ".":
                clean = clean[3:]
            add_reference(doc, clean)
        else:
            add_body_paragraph(doc, text)

        if not inserted_figure and text.startswith("运行截图记录了"):
            caption = doc.add_paragraph()
            caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
            caption.paragraph_format.space_before = Pt(7)
            caption.paragraph_format.space_after = Pt(5)
            caption.paragraph_format.keep_with_next = True
            cr = caption.add_run("图 1  本地 CPU 运行及基础测试结果")
            set_run_font(cr, size=9.5, bold=True, color=DARK_BLUE)

            picture_p = doc.add_paragraph()
            picture_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            picture_p.paragraph_format.space_after = Pt(4)
            picture_p.paragraph_format.keep_together = True
            picture_p.add_run().add_picture(str(SCREENSHOT), width=Inches(6.35))

            source = doc.add_paragraph()
            source.alignment = WD_ALIGN_PARAGRAPH.CENTER
            source.paragraph_format.space_after = Pt(8)
            sr = source.add_run("截图由本次运行日志生成，预测值来自随机初始化模型。")
            set_run_font(sr, size=8.5, color=MUTED)
            inserted_figure = True


def main():
    doc = Document()
    configure_document(doc)
    add_cover(doc)
    add_report_body(doc)

    props = doc.core_properties
    props.title = "从零构建多模态大模型项目阅读与运行报告"
    props.subject = "Transformer、ViT 与多模态模型课程实践"
    props.author = ""
    props.keywords = "Transformer, ViT, MLLM, PyTorch"

    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    main()
