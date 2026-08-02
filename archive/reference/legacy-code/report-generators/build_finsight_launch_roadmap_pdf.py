from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
    PageBreak,
)
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "output" / "FINSIGHT_LAUNCH_READINESS_ROADMAP.md"
TARGET = ROOT / "output" / "pdf" / "FINSIGHT_LAUNCH_READINESS_ROADMAP.pdf"


def styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "TitleCustom", parent=base["Title"], fontName="Helvetica-Bold",
            fontSize=23, leading=28, alignment=TA_CENTER, textColor=colors.HexColor("#102A43"),
            spaceAfter=8,
        ),
        "subtitle": ParagraphStyle(
            "Subtitle", parent=base["Normal"], fontName="Helvetica",
            fontSize=11, leading=15, alignment=TA_CENTER, textColor=colors.HexColor("#52606D"),
            spaceAfter=18,
        ),
        "h1": ParagraphStyle(
            "H1Custom", parent=base["Heading1"], fontName="Helvetica-Bold",
            fontSize=16, leading=20, textColor=colors.HexColor("#102A43"),
            spaceBefore=12, spaceAfter=8,
        ),
        "h2": ParagraphStyle(
            "H2Custom", parent=base["Heading2"], fontName="Helvetica-Bold",
            fontSize=12.5, leading=16, textColor=colors.HexColor("#1F4E79"),
            spaceBefore=9, spaceAfter=5,
        ),
        "body": ParagraphStyle(
            "BodyCustom", parent=base["BodyText"], fontName="Helvetica",
            fontSize=9.4, leading=13.2, textColor=colors.HexColor("#243B53"),
            spaceAfter=6,
        ),
        "bullet": ParagraphStyle(
            "BulletCustom", parent=base["BodyText"], fontName="Helvetica",
            fontSize=9.2, leading=12.5, leftIndent=14, firstLineIndent=-8,
            bulletIndent=0, textColor=colors.HexColor("#243B53"), spaceAfter=3,
        ),
        "small": ParagraphStyle(
            "Small", parent=base["BodyText"], fontName="Helvetica",
            fontSize=8, leading=10.5, textColor=colors.HexColor("#52606D"),
        ),
        "table": ParagraphStyle(
            "Table", parent=base["BodyText"], fontName="Helvetica",
            fontSize=8.3, leading=10.2, textColor=colors.HexColor("#243B53"),
        ),
        "table_header": ParagraphStyle(
            "TableHeader", parent=base["BodyText"], fontName="Helvetica-Bold",
            fontSize=8.3, leading=10.2, textColor=colors.white,
        ),
    }


def esc(text):
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def para(text, style):
    # Basic Markdown emphasis, sufficient for this controlled document.
    text = esc(text)
    text = text.replace("**", "@@B@@")
    parts = text.split("@@B@@")
    rendered = "".join(("<b>" if i % 2 == 1 else "") + p + ("</b>" if i % 2 == 1 else "") for i, p in enumerate(parts))
    return Paragraph(rendered, style)


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#D9E2EC"))
    canvas.line(0.65 * inch, 0.55 * inch, letter[0] - 0.65 * inch, 0.55 * inch)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(colors.HexColor("#7B8794"))
    canvas.drawString(0.65 * inch, 0.35 * inch, "FinSight Launch Readiness Roadmap")
    canvas.drawRightString(letter[0] - 0.65 * inch, 0.35 * inch, f"Page {doc.page}")
    canvas.restoreState()


def build():
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    s = styles()
    doc = BaseDocTemplate(
        str(TARGET), pagesize=letter, leftMargin=0.68 * inch, rightMargin=0.68 * inch,
        topMargin=0.62 * inch, bottomMargin=0.75 * inch,
        title="FinSight Launch Readiness Roadmap",
        author="FinSight",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="normal")
    doc.addPageTemplates([PageTemplate(id="main", frames=frame, onPage=footer)])

    story = []
    story += [para("FinSight Launch Readiness Roadmap", s["title"]),
              para("From the Apple pilot to a trustworthy public beta", s["subtitle"]),
              para("**Purpose:** Give the team a practical order of work for moving FinSight from a working Apple valuation pilot toward a small, reliable, paid beta.", s["body"]),
              para("**Bottom line:** Apple proves that the valuation architecture can work. It does not yet prove that FinSight can safely value hundreds of companies automatically. The next milestone is repeatable, reviewable coverage - not adding more valuation models.", s["body"])]

    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    i = 0
    # Skip title/subtitle/purpose block already rendered.
    while i < len(lines) and not lines[i].startswith("## Current position"):
        i += 1
    while i < len(lines):
        line = lines[i]
        if line.startswith("## "):
            story.append(para(line[3:], s["h1"]))
        elif line.startswith("### "):
            story.append(para(line[4:], s["h2"]))
        elif line.startswith("- "):
            story.append(para("- " + line[2:], s["bullet"]))
        elif line.startswith("1. ") or line.startswith("2. ") or line.startswith("3. ") or line.startswith("4. ") or line.startswith("5. "):
            story.append(para(line, s["bullet"]))
        elif line.startswith("|"):
            # Collect the small release-state table.
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(set(c) <= set("-: ") for c in cells):
                    rows.append(cells)
                i += 1
            if rows:
                data = []
                for ridx, row in enumerate(rows):
                    style = s["table_header"] if ridx == 0 else s["table"]
                    data.append([Paragraph(esc(c), style) for c in row])
                table = Table(data, colWidths=[1.05 * inch, 2.35 * inch, 2.55 * inch], repeatRows=1)
                table.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E79")),
                    ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#BCCCDC")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F0F4F8")]),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]))
                story.append(Spacer(1, 4))
                story.append(table)
                story.append(Spacer(1, 6))
                continue
        elif line.strip() == "---":
            story.append(Spacer(1, 5))
        elif line.strip():
            story.append(para(line, s["body"]))
        else:
            story.append(Spacer(1, 2))
        i += 1

    doc.build(story)


if __name__ == "__main__":
    build()
