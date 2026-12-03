"""Convert Markdown QA documents in both projects into styled Word files."""

import os
import re

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

NAVY = "1F3864"
LIGHT = "F2F5F9"
FONT = "Segoe UI"
MONO = "Consolas"
LINK_COLOR = RGBColor(5, 99, 193)

DOWNLOADS = r"C:\Users\Swift 3x\Downloads"

PROJECTS = [
    {
        "root": os.path.join(DOWNLOADS, "pos-app", "docs"),
        "out": os.path.join(DOWNLOADS, "pos-app", "docs", "Word"),
        "files": [
            "TEST_PLAN.md",
            "TEST_CASES.md",
            "BUG_REPORTS.md",
            "TEST_SUMMARY_REPORT.md",
        ],
    },
    {
        "root": os.path.join(DOWNLOADS, "qa-checkin-lab", "docs"),
        "out": os.path.join(DOWNLOADS, "qa-checkin-lab", "docs", "Word"),
        "files": [
            "01-test-plan.md",
            "02-test-scenarios.md",
            "03-test-cases.md",
            "04-bug-reports.md",
            "05-regression-checklist.md",
            "06-traceability-matrix.md",
            "07-test-summary-report.md",
            "08-data-peserta.md",
        ],
    },
]

INLINE_PATTERN = re.compile(r"(\*\*.*?\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\))")


def set_run_font(run, size=10.5, bold=False, mono=False, color=None):
    run.font.name = MONO if mono else FONT
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = color


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=90, start=110, bottom=90, end=110):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for edge, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{edge}"))
        if node is None:
            node = OxmlElement(f"w:{edge}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def repeat_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def add_hyperlink(paragraph, text, url):
    part = paragraph.part
    r_id = part.relate_to(url, RT.HYPERLINK, is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)

    run = OxmlElement("w:r")
    r_pr = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    r_pr.append(color)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    r_pr.append(underline)
    run.append(r_pr)

    text_node = OxmlElement("w:t")
    text_node.text = text
    run.append(text_node)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def add_inline(paragraph, text, size=10.5):
    text = text.replace("\\|", "|")
    for token in INLINE_PATTERN.split(text):
        if not token:
            continue
        if token.startswith("**") and token.endswith("**"):
            run = paragraph.add_run(token[2:-2])
            set_run_font(run, size=size, bold=True)
        elif token.startswith("`") and token.endswith("`"):
            run = paragraph.add_run(token[1:-1])
            set_run_font(run, size=size - 0.5, mono=True, color=RGBColor(31, 56, 100))
        elif token.startswith("[") and "](" in token:
            label, url = token[1:-1].split("](", 1)
            add_hyperlink(paragraph, label, url)
        else:
            run = paragraph.add_run(token)
            set_run_font(run, size=size)


def add_heading(doc, text, level):
    paragraph = doc.add_heading(level=level)
    add_inline(paragraph, text, size=14 if level == 1 else 12 if level == 2 else 11)
    for run in paragraph.runs:
        run.font.name = FONT
        run.font.color.rgb = RGBColor(31, 56, 100)
        run.bold = True
    return paragraph


def parse_table_row(line):
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def is_separator(line):
    cells = parse_table_row(line)
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells)


def add_table(doc, rows):
    if not rows:
        return
    width_count = len(rows[0])
    table = doc.add_table(rows=0, cols=width_count)
    table.style = "Table Grid"
    table.autofit = False

    max_lengths = [0] * width_count
    for row in rows:
        for index, value in enumerate(row):
            max_lengths[index] = max(max_lengths[index], len(value))

    total_width = 7.0
    weights = [max(length, 6) for length in max_lengths]
    weight_sum = sum(weights)
    widths = [max(0.45, total_width * weight / weight_sum) for weight in weights]

    for row_index, values in enumerate(rows):
        cells = table.add_row().cells
        for index, value in enumerate(values):
            cell = cells[index]
            cell.width = Inches(widths[index])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell)
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(0)
            add_inline(paragraph, value, size=8.5 if width_count >= 6 else 9)
            if row_index == 0:
                set_cell_shading(cell, NAVY)
                for run in paragraph.runs:
                    run.font.bold = True
                    run.font.color.rgb = RGBColor(255, 255, 255)
            elif row_index % 2 == 0:
                set_cell_shading(cell, LIGHT)

    repeat_header(table.rows[0])


def convert_markdown(md_path, docx_path):
    with open(md_path, "r", encoding="utf-8") as handle:
        lines = handle.read().splitlines()

    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(0.6)
    section.right_margin = Inches(0.6)

    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(10.5)

    first_heading_seen = False
    index = 0

    while index < len(lines):
        line = lines[index].rstrip()

        if not line.strip():
            index += 1
            continue

        if line.startswith("```"):
            index += 1
            code_lines = []
            while index < len(lines) and not lines[index].startswith("```"):
                code_lines.append(lines[index])
                index += 1
            index += 1
            paragraph = doc.add_paragraph()
            paragraph.paragraph_format.left_indent = Inches(0.2)
            paragraph.paragraph_format.space_after = Pt(8)
            run = paragraph.add_run("\n".join(code_lines))
            set_run_font(run, size=9, mono=True)
            continue

        if line.startswith("|") and index + 1 < len(lines) and is_separator(lines[index + 1]):
            rows = [parse_table_row(line)]
            index += 2
            while index < len(lines) and lines[index].strip().startswith("|"):
                rows.append(parse_table_row(lines[index]))
                index += 1
            add_table(doc, rows)
            continue

        heading_match = re.match(r"^(#{1,3})\s+(.*)$", line)
        if heading_match:
            level = len(heading_match.group(1))
            if first_heading_seen and level in (1, 2):
                doc.add_page_break()
            first_heading_seen = True
            add_heading(doc, heading_match.group(2), level)
            index += 1
            continue

        if re.match(r"^\s*-\s+", line):
            text = re.sub(r"^\s*-\s+", "", line)
            paragraph = doc.add_paragraph(style="List Bullet")
            add_inline(paragraph, text)
            index += 1
            continue

        if re.match(r"^\s*\d+\.\s+", line):
            text = re.sub(r"^\s*\d+\.\s+", "", line)
            paragraph = doc.add_paragraph(style="List Number")
            add_inline(paragraph, text)
            index += 1
            continue

        paragraph = doc.add_paragraph()
        paragraph.paragraph_format.space_after = Pt(6)
        add_inline(paragraph, line)
        index += 1

    doc.save(docx_path)
    return docx_path


def main():
    total = 0
    for project in PROJECTS:
        os.makedirs(project["out"], exist_ok=True)
        for filename in project["files"]:
            source = os.path.join(project["root"], filename)
            target = os.path.join(project["out"], filename.replace(".md", ".docx"))
            convert_markdown(source, target)
            total += 1
            print(f"Created {target}")
    print(f"Total files created: {total}")


if __name__ == "__main__":
    main()
