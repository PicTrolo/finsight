from pathlib import Path
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak,
)
from xml.sax.saxutils import escape


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "FINSIGHT_PRODUCT_STRATEGY_AND_LICENSING_RECOMMENDATIONS.md"
TARGET = ROOT / "output" / "pdf" / "FINSIGHT_PRODUCT_STRATEGY_AND_LICENSING_RECOMMENDATIONS.pdf"


def inline(text: str) -> str:
    text = re.sub(r"!\[([^]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[([^]]+)\]\(([^)]+)\)", r"\1", text)
    text = escape(text)
    text = re.sub(r"`([^`]+)`", r"<font name='Courier'>\1</font>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", text)
    return text.replace("&quot;", '"')


def parse_table(lines, start):
    rows = []
    i = start
    while i < len(lines) and lines[i].strip().startswith("|"):
        cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
        if not all(set(c) <= set("-: ") for c in cells):
            rows.append(cells)
        i += 1
    return rows, i


def build_story():
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="TitleCustom", parent=styles["Title"], alignment=TA_CENTER, fontSize=20, leading=24, textColor=colors.HexColor("#12355b"), spaceAfter=16))
    styles.add(ParagraphStyle(name="H1Custom", parent=styles["Heading1"], fontSize=15, leading=19, textColor=colors.HexColor("#12355b"), spaceBefore=12, spaceAfter=7))
    styles.add(ParagraphStyle(name="H2Custom", parent=styles["Heading2"], fontSize=11.5, leading=15, textColor=colors.HexColor("#1f5aa6"), spaceBefore=9, spaceAfter=4))
    styles.add(ParagraphStyle(name="BodyCustom", parent=styles["BodyText"], fontSize=8.8, leading=12, spaceAfter=5))
    styles.add(ParagraphStyle(name="BulletCustom", parent=styles["BodyText"], fontSize=8.7, leading=11.5, leftIndent=13, firstLineIndent=-8, bulletIndent=2, spaceAfter=2))
    styles.add(ParagraphStyle(name="CodeCustom", parent=styles["Code"], fontSize=8, leading=10, leftIndent=12, backColor=colors.HexColor("#f3f6fa"), borderPadding=6, spaceAfter=6))
    story = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith("# "):
            story.append(Paragraph(inline(line[2:].strip()), styles["TitleCustom"]))
        elif line.startswith("## "):
            story.append(Paragraph(inline(line[3:].strip()), styles["H1Custom"]))
        elif line.startswith("### "):
            story.append(Paragraph(inline(line[4:].strip()), styles["H2Custom"]))
        elif line.startswith("```"):
            code = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i])
                i += 1
            story.append(Paragraph(escape("\n".join(code)).replace("\n", "<br/>"), styles["CodeCustom"]))
        elif line.startswith("| ") or line.startswith("|"):
            rows, i = parse_table(lines, i)
            if rows:
                data = [[Paragraph(inline(c), styles["BodyCustom"]) for c in row] for row in rows]
                widths = [6.9 * inch / len(rows[0])] * len(rows[0])
                tbl = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
                tbl.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dbe8f7")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#12355b")),
                    ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#9fb2c8")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                    ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ]))
                story.extend([tbl, Spacer(1, 6)])
            continue
        elif re.match(r"^[-*] ", line):
            story.append(Paragraph(inline(line[2:].strip()), styles["BulletCustom"], bulletText="-"))
        elif re.match(r"^\d+\. ", line):
            story.append(Paragraph(inline(re.sub(r"^\d+\. ", "", line)), styles["BulletCustom"], bulletText="-"))
        else:
            story.append(Paragraph(inline(line), styles["BodyCustom"]))
        i += 1
    return story


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#c9d3df"))
    canvas.line(0.65 * inch, 0.52 * inch, 7.85 * inch, 0.52 * inch)
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(colors.HexColor("#5b6775"))
    canvas.drawString(0.65 * inch, 0.34 * inch, "FinSight Product Strategy and Licensing-Safe Growth Plan")
    canvas.drawRightString(7.85 * inch, 0.34 * inch, f"Page {doc.page}")
    canvas.restoreState()


def main():
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(TARGET), pagesize=LETTER, rightMargin=0.55 * inch, leftMargin=0.55 * inch, topMargin=0.55 * inch, bottomMargin=0.7 * inch, title="FinSight Product Strategy and Licensing-Safe Growth Plan")
    doc.build(build_story(), onFirstPage=footer, onLaterPages=footer)
    print(TARGET)


if __name__ == "__main__":
    main()
