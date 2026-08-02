from pathlib import Path
import re
from xml.sax.saxutils import escape, quoteattr

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import LETTER, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    LongTable,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "US_EQUITY_VALUATION_ENGINE_FRAMEWORK.md"
TARGET = ROOT / "output" / "pdf" / "US_EQUITY_VALUATION_ENGINE_FRAMEWORK.pdf"

NAVY = colors.HexColor("#0B1F3A")
BLUE = colors.HexColor("#1D4ED8")
TEAL = colors.HexColor("#0F766E")
PALE_BLUE = colors.HexColor("#E8F0FA")
PALE_TEAL = colors.HexColor("#E8F5F3")
INK = colors.HexColor("#101828")
SLATE = colors.HexColor("#475467")
GRID = colors.HexColor("#B8C5D6")
CODE_BG = colors.HexColor("#F4F7FA")


def inline(text: str) -> str:
    links = []

    def save_link(match):
        links.append((match.group(1), match.group(2)))
        return f"@@LINK{len(links) - 1}@@"

    text = re.sub(r"\[([^]]+)\]\(([^)]+)\)", save_link, text)
    text = escape(text)
    text = re.sub(r"`([^`]+)`", r"<font name='Courier'>\1</font>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", text)

    for index, (label, url) in enumerate(links):
        link = (
            f"<a href={quoteattr(url)} color='#1D4ED8'>"
            f"{escape(label)}</a>"
        )
        text = text.replace(f"@@LINK{index}@@", link)
    return text


def parse_table(lines, start):
    rows = []
    i = start
    while i < len(lines) and lines[i].strip().startswith("|"):
        cells = [cell.strip() for cell in lines[i].strip().strip("|").split("|")]
        if not all(set(cell) <= set("-: ") for cell in cells):
            rows.append(cells)
        i += 1
    return rows, i


def table_widths(column_count):
    available = 10.05 * inch
    if column_count == 2:
        return [2.2 * inch, available - 2.2 * inch]
    if column_count == 3:
        return [1.75 * inch, 2.4 * inch, available - 4.15 * inch]
    if column_count == 4:
        return [1.35 * inch, 2.15 * inch, 2.45 * inch, available - 5.95 * inch]
    if column_count == 5:
        return [1.15 * inch, 1.65 * inch, 1.55 * inch, 1.7 * inch, 4.0 * inch]
    return [available / column_count] * column_count


def build_styles():
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="TitleCustom",
            parent=styles["Title"],
            alignment=TA_CENTER,
            fontName="Helvetica-Bold",
            fontSize=21,
            leading=25,
            textColor=NAVY,
            spaceAfter=12,
        )
    )
    styles.add(
        ParagraphStyle(
            name="H1Custom",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=14,
            leading=17,
            textColor=NAVY,
            spaceBefore=10,
            spaceAfter=6,
            keepWithNext=True,
        )
    )
    styles.add(
        ParagraphStyle(
            name="H2Custom",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=10.5,
            leading=13,
            textColor=TEAL,
            spaceBefore=7,
            spaceAfter=4,
            keepWithNext=True,
        )
    )
    styles.add(
        ParagraphStyle(
            name="BodyCustom",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=8.1,
            leading=10.7,
            textColor=INK,
            spaceAfter=4,
        )
    )
    styles.add(
        ParagraphStyle(
            name="MetaCustom",
            parent=styles["BodyText"],
            alignment=TA_CENTER,
            fontName="Helvetica",
            fontSize=8.3,
            leading=11,
            textColor=SLATE,
            spaceAfter=2,
        )
    )
    styles.add(
        ParagraphStyle(
            name="BulletCustom",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=8,
            leading=10.5,
            leftIndent=14,
            firstLineIndent=-8,
            bulletIndent=2,
            textColor=INK,
            spaceAfter=2,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CodeCustom",
            parent=styles["Code"],
            fontName="Courier",
            fontSize=7.2,
            leading=9,
            leftIndent=10,
            rightIndent=10,
            backColor=CODE_BG,
            borderColor=GRID,
            borderWidth=0.35,
            borderPadding=6,
            spaceBefore=2,
            spaceAfter=6,
        )
    )
    styles.add(
        ParagraphStyle(
            name="TableCustom",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=6.9,
            leading=8.6,
            textColor=INK,
        )
    )
    styles.add(
        ParagraphStyle(
            name="TableHeaderCustom",
            parent=styles["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=7,
            leading=8.8,
            textColor=NAVY,
        )
    )
    return styles


def build_story():
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    styles = build_styles()
    story = []
    seen_title = False
    i = 0

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
            continue

        if line.startswith("# "):
            story.append(Spacer(1, 0.15 * inch))
            story.append(Paragraph(inline(line[2:].strip()), styles["TitleCustom"]))
            story.append(
                LongTable(
                    [[""]],
                    colWidths=[10.05 * inch],
                    rowHeights=[0.07 * inch],
                    style=TableStyle([("BACKGROUND", (0, 0), (-1, -1), TEAL)]),
                )
            )
            story.append(Spacer(1, 0.12 * inch))
            seen_title = True
        elif line.startswith("## "):
            section = line[3:].strip()
            if (
                section.startswith("6. Model Library")
                or section.startswith("7. Sector and Archetype")
                or section.startswith("14. Final Recommendation")
            ):
                story.append(PageBreak())
            story.append(Paragraph(inline(section), styles["H1Custom"]))
        elif line.startswith("### "):
            story.append(Paragraph(inline(line[4:].strip()), styles["H2Custom"]))
        elif line.startswith("```"):
            code = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i])
                i += 1
            story.append(Preformatted("\n".join(code), styles["CodeCustom"]))
        elif stripped.startswith("|"):
            rows, i = parse_table(lines, i)
            if rows:
                column_count = len(rows[0])
                table_data = []
                for row_index, row in enumerate(rows):
                    normalized = row + [""] * (column_count - len(row))
                    style_name = (
                        "TableHeaderCustom" if row_index == 0 else "TableCustom"
                    )
                    table_data.append(
                        [
                            Paragraph(inline(cell), styles[style_name])
                            for cell in normalized[:column_count]
                        ]
                    )
                table = LongTable(
                    table_data,
                    colWidths=table_widths(column_count),
                    repeatRows=1,
                    hAlign="LEFT",
                    splitByRow=1,
                )
                table.setStyle(
                    TableStyle(
                        [
                            ("BACKGROUND", (0, 0), (-1, 0), PALE_BLUE),
                            ("TEXTCOLOR", (0, 0), (-1, 0), NAVY),
                            ("GRID", (0, 0), (-1, -1), 0.3, GRID),
                            ("VALIGN", (0, 0), (-1, -1), "TOP"),
                            ("LEFTPADDING", (0, 0), (-1, -1), 3.5),
                            ("RIGHTPADDING", (0, 0), (-1, -1), 3.5),
                            ("TOPPADDING", (0, 0), (-1, -1), 3),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                            (
                                "ROWBACKGROUNDS",
                                (0, 1),
                                (-1, -1),
                                [colors.white, colors.HexColor("#F9FBFD")],
                            ),
                        ]
                    )
                )
                story.extend([table, Spacer(1, 5)])
            continue
        elif re.match(r"^[-*] ", line):
            story.append(
                Paragraph(
                    inline(line[2:].strip()),
                    styles["BulletCustom"],
                    bulletText="-",
                )
            )
        elif re.match(r"^\d+\. ", line):
            match = re.match(r"^(\d+)\. (.*)", line)
            story.append(
                Paragraph(
                    inline(match.group(2)),
                    styles["BulletCustom"],
                    bulletText=f"{match.group(1)}.",
                )
            )
        elif seen_title and (
            line.startswith("**Version:**")
            or line.startswith("**Prepared:**")
            or line.startswith("**Purpose:**")
        ):
            story.append(Paragraph(inline(line), styles["MetaCustom"]))
        else:
            story.append(Paragraph(inline(line), styles["BodyCustom"]))
        i += 1

    return story


def page_chrome(canvas, doc):
    canvas.saveState()
    width, height = landscape(LETTER)
    canvas.setStrokeColor(GRID)
    canvas.setLineWidth(0.4)
    canvas.line(0.45 * inch, height - 0.38 * inch, width - 0.45 * inch, height - 0.38 * inch)
    canvas.line(0.45 * inch, 0.46 * inch, width - 0.45 * inch, 0.46 * inch)
    canvas.setFillColor(SLATE)
    canvas.setFont("Helvetica", 6.8)
    canvas.drawString(
        0.45 * inch,
        height - 0.27 * inch,
        "FinSight | U.S. Equity Valuation Engine Framework",
    )
    canvas.drawString(
        0.45 * inch,
        0.28 * inch,
        "Filing-only production standard | SEC data and approved public assumptions",
    )
    canvas.drawRightString(
        width - 0.45 * inch,
        0.28 * inch,
        f"Page {doc.page}",
    )
    canvas.restoreState()


def main():
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(TARGET),
        pagesize=landscape(LETTER),
        rightMargin=0.48 * inch,
        leftMargin=0.48 * inch,
        topMargin=0.48 * inch,
        bottomMargin=0.58 * inch,
        title="U.S. Equity Valuation Engine Framework - Filing-Only Production Standard",
        author="FinSight",
        subject="U.S. public-company classification and intrinsic valuation methodology",
    )
    doc.build(build_story(), onFirstPage=page_chrome, onLaterPages=page_chrome)
    print(TARGET)


if __name__ == "__main__":
    main()
