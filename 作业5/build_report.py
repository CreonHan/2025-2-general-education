"""生成可正式提交的《工业视觉圆检测与视觉大模型对比实验报告》。

输出：
    作业5实验报告.docx

PDF 由 Microsoft Word 导出，以保证中文字体与分页效果。
"""

from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
ASSET_DIR = ROOT / "由老师提供的项目所需的图片和主代码"
RESULT_DIR = ROOT / "实验结果"
OUTPUT = ROOT / "作业5实验报告.docx"

# narrative_proposal preset，针对中文课程报告作以下命名覆盖：
# A4 页面、宋体正文、小四字号、1.5 倍行距。
INK = RGBColor(31, 31, 31)
NAVY = RGBColor(31, 78, 121)
MUTED = RGBColor(100, 100, 100)
TABLE_HEADER = "DCE6F1"
TABLE_LIGHT = "F3F6F9"
CODE_FILL = "F5F5F5"
CONTENT_WIDTH_DXA = 9000


def set_font(
    run,
    *,
    size=12,
    bold=False,
    italic=False,
    color=INK,
    latin="Times New Roman",
    east_asia="SimSun",
):
    run.font.name = latin
    r_pr = run._element.get_or_add_rPr()
    r_pr.rFonts.set(qn("w:ascii"), latin)
    r_pr.rFonts.set(qn("w:hAnsi"), latin)
    r_pr.rFonts.set(qn("w:eastAsia"), east_asia)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color


def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=100, start=120, bottom=100, end=120):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for name, value in (
        ("top", top),
        ("start", start),
        ("bottom", bottom),
        ("end", end),
    ):
        node = tc_mar.find(qn(f"w:{name}"))
        if node is None:
            node = OxmlElement(f"w:{name}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_geometry(table, widths):
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_pr = table._tbl.tblPr

    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(sum(widths)))
    tbl_w.set(qn("w:type"), "dxa")

    tbl_ind = tbl_pr.find(qn("w:tblInd"))
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), "120")
    tbl_ind.set(qn("w:type"), "dxa")

    grid = table._tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)

    for row in table.rows:
        for index, cell in enumerate(row.cells):
            width = widths[index]
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.find(qn("w:tcW"))
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(width))
            tc_w.set(qn("w:type"), "dxa")
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def apply_chinese_typography(paragraph):
    """启用 Word 中文避头尾规则，避免标点出现在行首。"""
    p_pr = paragraph._p.get_or_add_pPr()
    for tag in ("kinsoku", "overflowPunct", "autoSpaceDE", "autoSpaceDN"):
        if p_pr.find(qn(f"w:{tag}")) is None:
            node = OxmlElement(f"w:{tag}")
            node.set(qn("w:val"), "1")
            p_pr.append(node)


def format_cell(cell, *, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT, size=10.5):
    for paragraph in cell.paragraphs:
        apply_chinese_typography(paragraph)
        paragraph.alignment = align
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.paragraph_format.line_spacing = 1.25
        for run in paragraph.runs:
            set_font(run, size=size, bold=bold)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.extend((fld_begin, instr, fld_end))
    set_font(run, size=9, color=MUTED)


def add_body(doc, text, *, first_line=True, bold_prefix=None):
    p = doc.add_paragraph()
    apply_chinese_typography(p)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.5
    if first_line:
        p.paragraph_format.first_line_indent = Pt(24)

    if bold_prefix and text.startswith(bold_prefix):
        first = p.add_run(bold_prefix)
        set_font(first, bold=True)
        rest = p.add_run(text[len(bold_prefix) :])
        set_font(rest)
    else:
        run = p.add_run(text)
        set_font(run)
    return p


def add_caption(doc, text):
    p = doc.add_paragraph()
    apply_chinese_typography(p)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    set_font(run, size=10, color=MUTED)


def add_table_caption(doc, table, text):
    """Keep a table's final row together with its caption below."""
    for cell in table.rows[-1].cells:
        for paragraph in cell.paragraphs:
            paragraph.paragraph_format.keep_with_next = True
    add_caption(doc, text)


def add_figure(doc, path, width_cm, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    add_caption(doc, caption)


def add_prompt_box(doc, title, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(title)
    set_font(run, size=11, bold=True, color=NAVY, east_asia="Microsoft YaHei")

    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    set_table_geometry(table, [CONTENT_WIDTH_DXA])
    shade_cell(table.cell(0, 0), CODE_FILL)
    table.cell(0, 0).text = text
    format_cell(table.cell(0, 0), size=10.5)
    table.rows[0].cells[0].paragraphs[0].paragraph_format.line_spacing = 1.35
    return table


def configure_document(doc):
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.3)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)
    section.header_distance = Cm(1.2)
    section.footer_distance = Cm(1.2)
    section.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "SimSun")
    normal.font.size = Pt(12)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.5

    heading_tokens = {
        "Heading 1": (16, 18, 10, NAVY),
        "Heading 2": (14, 14, 7, NAVY),
        "Heading 3": (12, 10, 5, INK),
    }
    for style_name, (size, before, after, color) in heading_tokens.items():
        style = doc.styles[style_name]
        style.font.name = "Arial"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Arial")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Arial")
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = color
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True

    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    header.text = ""
    run = header.add_run("工业视觉圆检测与视觉大模型对比实验")
    set_font(run, size=9, color=MUTED, east_asia="Microsoft YaHei")

    footer = section.footer.paragraphs[0]
    footer.text = ""
    add_page_number(footer)


def add_cover(doc):
    # editorial_cover：正式课程报告版本。
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(55)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("大模型时代的人工智能")
    set_font(r, size=16, bold=True, color=NAVY, east_asia="Microsoft YaHei")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(18)
    r = p.add_run("课 程 实 验 报 告")
    set_font(r, size=28, bold=True, color=INK, east_asia="Microsoft YaHei")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(70)
    r = p.add_run("工业视觉圆检测与视觉大模型对比实验")
    set_font(r, size=20, bold=True, color=NAVY, east_asia="Microsoft YaHei")

    fields = [
        ("课程名称", "大模型时代的人工智能"),
        ("学生姓名", "________________"),
        ("学　　号", "________________"),
        ("学院专业", "________________"),
        ("实验日期", "2026 年 6 月 22 日"),
    ]
    table = doc.add_table(rows=len(fields), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_geometry(table, [2300, 5200])
    for row, (label, value) in zip(table.rows, fields):
        row.cells[0].text = label
        row.cells[1].text = value
        for cell in row.cells:
            # 封面字段不显示边框。
            tc_pr = cell._tc.get_or_add_tcPr()
            borders = OxmlElement("w:tcBorders")
            for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
                node = OxmlElement(f"w:{edge}")
                node.set(qn("w:val"), "nil")
                borders.append(node)
            tc_pr.append(borders)
            format_cell(cell, size=12)
        row.cells[0].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
        row.cells[1].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT

    doc.add_page_break()


def add_abstract(doc):
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(12)
    run = title.add_run("摘　要")
    set_font(run, size=16, bold=True, color=INK, east_asia="Microsoft YaHei")

    add_body(
        doc,
        "本实验围绕工业图像中的圆形特征检测展开，分别采用基于霍夫圆变换的传统计算机视觉方法"
        "和三种视觉大模型进行识别与计数。传统算法部分以教师提供的 OpenCV 程序和 3.jpg 为基础，"
        "复现初始参数检测结果，并针对方形面板圆角引起的误检进行参数优化。初始参数检测出 4 个候选圆，"
        "其中 2 个为误检；加入高斯滤波、提高累加器阈值并收窄半径范围后，正确检测出 2 个目标圆。"
        "视觉大模型部分选取 OpenAI GPT-5、Google Gemini Flash-Lite 和豆包专家模式，比较相同图像在"
        "初始提示词与优化提示词下的输出。实验表明，Gemini 初次将同一圆形的内外轮廓重复计数为 4 个，"
        "经明确对象级计数规则后纠正为 2 个；其余模型的主要计数为 2 个，但对微小圆点和半圆结构的描述"
        "口径存在差异。结果说明，霍夫圆变换具有像素级定位和结果可重复的优势，而视觉大模型具有较强的"
        "语义理解能力；通过明确计数对象、排除项和输出格式，可以有效降低大模型的计数歧义。",
    )

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(0)
    label = p.add_run("关键词：")
    set_font(label, bold=True)
    value = p.add_run("工业视觉；霍夫圆变换；视觉大模型；提示词优化；圆形检测")
    set_font(value)

    doc.add_page_break()


def add_experiment_content(doc):
    doc.add_heading("1　实验目的", level=1)
    add_body(
        doc,
        "本实验旨在掌握霍夫圆变换在工业视觉圆形检测任务中的基本流程，理解图像预处理、"
        "半径范围和累加器阈值等参数对检测结果的影响；同时考察视觉大模型对工业图像的语义识别、"
        "形状计数与位置描述能力，并通过提示词优化分析大模型错误产生的原因及改进方法。最终对传统"
        "视觉算法与视觉大模型的精度、稳定性、可解释性和适用场景进行比较。",
    )

    doc.add_heading("2　实验材料与环境", level=1)
    rows = [
        ("实验图像", "教师提供的 3.jpg，图中包含两个方形墙壁开关面板及两个主要完整圆形控制区"),
        ("传统算法", "Python 3.13、OpenCV 4.13、NumPy 2.4"),
        ("视觉大模型", "OpenAI GPT-5、Google Gemini Flash-Lite、豆包专家模式"),
        ("主要程序", "教师提供的 main.py，以及基于该程序修改的实验脚本"),
        ("评价基准", "人工观察得到的主要完整圆形数量为 2 个"),
    ]
    table = doc.add_table(rows=1, cols=2)
    table.style = "Table Grid"
    set_table_geometry(table, [2100, 6900])
    table.cell(0, 0).text = "项目"
    table.cell(0, 1).text = "内容"
    repeat_table_header(table.rows[0])
    for cell in table.rows[0].cells:
        shade_cell(cell, TABLE_HEADER)
        format_cell(cell, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    for left, right in rows:
        cells = table.add_row().cells
        cells[0].text = left
        cells[1].text = right
        set_table_geometry(table, [2100, 6900])
        format_cell(cells[0], bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
        format_cell(cells[1])
    add_table_caption(doc, table, "表 1　实验材料与环境")

    doc.add_heading("3　传统工业视觉圆检测实验", level=1)
    doc.add_heading("3.1　霍夫圆变换原理", level=2)
    add_body(
        doc,
        "圆可以表示为 (x-a)²+(y-b)²=r²，其中 (a,b) 为圆心，r 为半径。霍夫圆变换将"
        "图像空间中的边缘点映射到圆心与半径构成的参数空间，当多个边缘点对同一组参数进行投票时，"
        "累加器中会形成峰值，据此得到候选圆。OpenCV 的 HOUGH_GRADIENT 方法进一步利用边缘梯度"
        "方向降低搜索复杂度，适合检测轮廓较清晰的圆形目标。",
    )
    add_body(
        doc,
        "实验程序首先读取彩色图像并转换为灰度图，随后调用 cv2.HoughCircles 完成圆检测。"
        "为了便于核验，程序在检测结果中绘制绿色外接矩形、红色圆周和蓝色圆心，并将圆心坐标和半径"
        "保存到 JSON 文件。",
    )

    doc.add_heading("3.2　实验图像", level=2)
    add_figure(
        doc,
        ASSET_DIR / "3.jpg",
        13.2,
        "图 1　实验输入图像 3.jpg（主要完整圆形标准数量为 2）",
    )

    doc.add_heading("3.3　初始参数及检测结果", level=2)
    add_body(
        doc,
        "首先使用教师程序中的霍夫圆检测参数进行实验。主要参数及含义如表 2 所示。",
    )
    params = [
        ("dp", "1.0", "累加器分辨率与图像分辨率之比"),
        ("minDist", "50", "不同圆心之间的最小距离"),
        ("param1", "200", "内部 Canny 边缘检测的高阈值"),
        ("param2", "30", "圆心累加器阈值"),
        ("minRadius", "10", "最小检测半径"),
        ("maxRadius", "100", "最大检测半径"),
    ]
    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    set_table_geometry(table, [1900, 1500, 5600])
    for i, value in enumerate(("参数", "取值", "含义")):
        table.cell(0, i).text = value
        shade_cell(table.cell(0, i), TABLE_HEADER)
        format_cell(table.cell(0, i), bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    repeat_table_header(table.rows[0])
    for name, value, meaning in params:
        cells = table.add_row().cells
        cells[0].text, cells[1].text, cells[2].text = name, value, meaning
        set_table_geometry(table, [1900, 1500, 5600])
        format_cell(cells[0], align=WD_ALIGN_PARAGRAPH.CENTER)
        format_cell(cells[1], align=WD_ALIGN_PARAGRAPH.CENTER)
        format_cell(cells[2])
    add_table_caption(doc, table, "表 2　霍夫圆检测初始参数")

    add_body(
        doc,
        "初始参数共检测出 4 个候选圆，其中两个半径约为 70～72 像素的大圆与目标一致。"
        "其余两个半径约为 22～23 像素的圆位于方形面板圆角附近，属于误检。以人工标注的两个目标圆"
        "作为基准，初始结果的精确率为 2/4=50%，召回率为 2/2=100%。",
    )
    add_figure(
        doc,
        RESULT_DIR / "3_original.jpg",
        15.5,
        "图 2　初始参数检测结果（检测 4 个，其中 2 个为圆角误检）",
    )

    doc.add_heading("3.4　参数优化及检测结果", level=2)
    add_body(
        doc,
        "误检主要来源于方形面板圆角形成的局部弧线。为抑制此类假阳性，实验在灰度图上加入"
        "5×5 高斯滤波，减弱局部纹理与边缘噪声；同时将累加器阈值 param2 从 30 提高到 45，"
        "并依据目标尺寸将半径范围调整为 12～90 像素。优化后检测出两个圆，圆心分别约为"
        "(113,148) 与 (340,148)，半径均约为 71 像素，与人工观察一致。",
    )
    add_figure(
        doc,
        RESULT_DIR / "3_optimized.jpg",
        15.5,
        "图 3　优化参数检测结果（正确检测 2 个目标圆）",
    )

    table = doc.add_table(rows=1, cols=5)
    table.style = "Table Grid"
    widths = [1800, 1400, 1400, 2000, 2400]
    set_table_geometry(table, widths)
    for i, value in enumerate(("方案", "检测数", "正确数", "精确率", "召回率")):
        table.cell(0, i).text = value
        shade_cell(table.cell(0, i), TABLE_HEADER)
        format_cell(table.cell(0, i), bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    repeat_table_header(table.rows[0])
    for row_data in (
        ("初始参数", "4", "2", "50%", "100%"),
        ("优化参数", "2", "2", "100%", "100%"),
    ):
        cells = table.add_row().cells
        for index, value in enumerate(row_data):
            cells[index].text = value
        set_table_geometry(table, widths)
        for cell in cells:
            format_cell(cell, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_table_caption(doc, table, "表 3　参数优化前后的检测结果比较")

    doc.add_heading("4　视觉大模型实验", level=1)
    doc.add_heading("4.1　实验设计", level=2)
    add_body(
        doc,
        "实验选取 OpenAI GPT-5、Google Gemini Flash-Lite 和豆包专家模式，并向三者输入同一张"
        "3.jpg。为保证可比性，三个模型均先使用相同的初始提示词；随后根据初次回答中出现的重复计数、"
        "非目标元素干扰等问题，使用相同的优化提示词进行复核。评价重点包括物体识别是否正确、"
        "主要完整圆形数量是否正确，以及提示词优化是否改善统计口径。",
    )

    initial_prompt = (
        "分析这张工业图像。请识别图像中的物体或部件，数一下图中有多少个圆形或圆形轮廓，"
        "并描述它们的大致位置。"
    )
    optimized_prompt = (
        "请重新严格复核这张图。你是一名工业视觉质检工程师，本题只统计“彼此独立的主要完整"
        "圆形区域”，每个主要圆形部件只能计数一次。不要把同一个圆的金色边缘、内外轮廓重复"
        "计数，也不要统计方形面板的圆角、阴影、竖直分割线、半圆或微小指示点。请按从左到右"
        "逐一清点，并按以下格式回答：部件识别；左侧主要完整圆形数量；右侧主要完整圆形数量；"
        "总数；初次回答是否存在重复或误计。"
    )
    add_prompt_box(doc, "初始提示词", initial_prompt)
    add_prompt_box(doc, "优化提示词", optimized_prompt)

    doc.add_heading("4.2　模型输出结果", level=2)
    results = [
        (
            "OpenAI GPT-5",
            "识别为两个墙壁开关或控制面板；左右面板中心各有一个主要完整圆形，共 2 个。",
            "仍为左侧 1 个、右侧 1 个，总计 2 个；明确排除圆角、阴影、分割线和微小点。",
            "初始计数正确，优化后统计边界更明确。",
        ),
        (
            "Gemini Flash-Lite",
            "识别为两个智能家居墙壁开关面板，但将每个圆形按键的边缘和“内环”分别统计，共计 4 个。",
            "左侧 1 个、右侧 1 个，总计 2 个；承认初次存在内外轮廓重复计数。",
            "提示词优化成功将结果由 4 纠正为 2。",
        ),
        (
            "豆包专家模式",
            "识别为两款墙面旋钮开关；主要完整圆形为 2 个，同时额外描述半圆分区和 12 个微型指示点。",
            "左侧 1 个、右侧 1 个，总计 2 个；明确排除半圆、竖直分割线和微型指示点。",
            "主要数量保持正确，优化后统计口径收敛。",
        ),
    ]
    table = doc.add_table(rows=1, cols=4)
    table.style = "Table Grid"
    widths = [1700, 2800, 2800, 1700]
    set_table_geometry(table, widths)
    for i, value in enumerate(("模型", "初始回答", "优化后回答", "评价")):
        table.cell(0, i).text = value
        shade_cell(table.cell(0, i), TABLE_HEADER)
        format_cell(table.cell(0, i), bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=9.5)
    repeat_table_header(table.rows[0])
    for row_data in results:
        cells = table.add_row().cells
        for index, value in enumerate(row_data):
            cells[index].text = value
        set_table_geometry(table, widths)
        format_cell(cells[0], bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=9.5)
        for cell in cells[1:]:
            format_cell(cell, size=9.5)
    add_table_caption(doc, table, "表 4　三种视觉大模型的提示词优化前后输出比较")

    doc.add_heading("4.3　结果分析", level=2)
    add_body(
        doc,
        "三种模型均能识别图中的开关面板，并理解圆形结构位于左右面板中心，说明视觉大模型"
        "具有较好的物体语义识别和空间关系描述能力。然而，初始提示词中的“圆形或圆形轮廓”定义"
        "较宽，容易使模型在对象级计数与边缘级计数之间产生歧义。Gemini 将同一圆形部件的边缘与"
        "内环拆分统计，导致数量翻倍；豆包虽然给出了正确的主要圆形数量，但同时扩展统计了微型"
        "指示点和半圆结构。",
    )
    add_body(
        doc,
        "优化提示词通过三种约束降低歧义：第一，明确只统计彼此独立的主要完整圆形区域；"
        "第二，规定同一部件只计数一次；第三，列出圆角、阴影、分割线、半圆和微小点等排除项。"
        "优化后三个模型均得到 2 个目标圆，且输出结构更加一致。这说明提示词中的对象定义和排除规则"
        "对视觉计数任务具有直接影响。",
    )

    doc.add_heading("5　传统算法与视觉大模型对比", level=1)
    comparison = [
        ("检测结果", "输出圆心、半径和外接框等像素级参数", "输出物体类别、数量和相对位置等语义信息"),
        ("稳定性", "图像与参数固定时结果可重复", "可能受模型版本、模式和提示词影响"),
        ("误差来源", "圆角、噪声和局部弧线可能引起误检", "对象定义不清可能引起漏计、重复计数或范围扩张"),
        ("调试方式", "调整滤波、半径范围和累加器阈值", "明确计数对象、排除项和输出格式"),
        ("可解释性", "参数和几何依据清晰，便于复核", "语义解释丰富，但内部判定过程难以逐像素验证"),
        ("适用场景", "规格固定、要求精确定位和稳定复现的产线任务", "开放场景识别、快速理解和自然语言交互"),
    ]
    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    set_table_geometry(table, [1800, 3600, 3600])
    for i, value in enumerate(("比较维度", "霍夫圆检测", "视觉大模型")):
        table.cell(0, i).text = value
        shade_cell(table.cell(0, i), TABLE_HEADER)
        format_cell(table.cell(0, i), bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    repeat_table_header(table.rows[0])
    for row_data in comparison:
        cells = table.add_row().cells
        for index, value in enumerate(row_data):
            cells[index].text = value
        set_table_geometry(table, [1800, 3600, 3600])
        format_cell(cells[0], bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
        format_cell(cells[1])
        format_cell(cells[2])
    add_table_caption(doc, table, "表 5　传统视觉算法与视觉大模型的能力比较")

    add_body(
        doc,
        "本实验中，优化后的霍夫圆检测与三种视觉大模型最终均得到 2 个目标圆，但两类方法的"
        "能力侧重点不同。传统算法适合输出精确坐标并在固定条件下稳定运行；视觉大模型则能够直接"
        "识别开关面板及其功能结构，减少人工编写分类规则的工作量。实际工业应用中，可将视觉大模型"
        "用于场景理解和任务规划，将传统视觉算法用于精确测量与最终判定，形成互补的检测流程。",
    )

    conclusion_heading = doc.add_heading("6　结论", level=1)
    conclusion_heading.paragraph_format.page_break_before = True
    add_body(
        doc,
        "本实验完成了教师提供工业图像的圆形检测与多模型对比。传统视觉部分在初始参数下检测出"
        "4 个候选圆，其中 2 个为方形面板圆角造成的误检；经过高斯滤波、提高 param2 阈值并收窄"
        "半径范围后，正确检测出两个目标圆，精确率由 50% 提升至 100%，召回率保持 100%。",
    )
    add_body(
        doc,
        "视觉大模型部分测试了 OpenAI GPT-5、Gemini Flash-Lite 和豆包专家模式。三个模型均能"
        "理解图像内容，但对“圆形轮廓”的统计边界存在差异。通过明确对象级计数规则，禁止同一部件"
        "重复统计，同时列出排除项，三个模型最终统一得到 2 个主要完整圆形。实验结果表明，传统视觉算法"
        "在精确定位与稳定复现方面更具优势，视觉大模型在语义理解和交互灵活性方面表现突出；根据"
        "任务需求合理组合两类方法，更适合构建可靠的工业视觉系统。",
    )

    doc.add_heading("参考资料", level=1)
    references = [
        "[1] 教师提供的工业视觉圆检测程序 main.py。",
        "[2] OpenCV Documentation. Hough Circle Transform。",
        "[3] 本实验中 OpenAI GPT-5、Google Gemini Flash-Lite 与豆包专家模式的图像问答记录。",
    ]
    for item in references:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Pt(18)
        p.paragraph_format.first_line_indent = Pt(-18)
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(item)
        set_font(run, size=10.5)


def build_report():
    doc = Document()
    configure_document(doc)
    add_cover(doc)
    add_abstract(doc)
    add_experiment_content(doc)

    doc.core_properties.title = "工业视觉圆检测与视觉大模型对比实验"
    doc.core_properties.subject = "大模型时代的人工智能课程实验报告"
    doc.core_properties.author = ""
    doc.core_properties.keywords = "工业视觉, 霍夫圆变换, 视觉大模型, 提示词优化"
    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    build_report()
