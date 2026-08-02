#!/usr/bin/env python3
"""Create a plain-language guide to the valuation models and sector fit."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output/pdf/Philippine_Stock_Valuation_Models_Simple_Guide.pdf"

NAVY = colors.HexColor("#12233B")
BLUE = colors.HexColor("#245DB5")
TEAL = colors.HexColor("#087F8C")
GREEN = colors.HexColor("#2E7D5B")
AMBER = colors.HexColor("#A66B14")
RED = colors.HexColor("#B42318")
INK = colors.HexColor("#202936")
MUTED = colors.HexColor("#667085")
PALE = colors.HexColor("#F2F5F9")
LIGHT_BLUE = colors.HexColor("#EAF1FB")
LIGHT_TEAL = colors.HexColor("#E9F6F6")
LIGHT_AMBER = colors.HexColor("#FFF6E5")
LINE = colors.HexColor("#D7DEE8")
WHITE = colors.white


def make_styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "title",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=29,
            leading=33,
            textColor=NAVY,
            spaceAfter=10,
        ),
        "subtitle": ParagraphStyle(
            "subtitle",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=12,
            leading=18,
            textColor=MUTED,
            spaceAfter=8,
        ),
        "h1": ParagraphStyle(
            "h1",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=20,
            leading=24,
            textColor=NAVY,
            spaceAfter=11,
        ),
        "h2": ParagraphStyle(
            "h2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=13,
            leading=17,
            textColor=BLUE,
            spaceBefore=9,
            spaceAfter=6,
        ),
        "h3": ParagraphStyle(
            "h3",
            parent=base["Heading3"],
            fontName="Helvetica-Bold",
            fontSize=10.5,
            leading=14,
            textColor=NAVY,
            spaceBefore=6,
            spaceAfter=4,
        ),
        "body": ParagraphStyle(
            "body",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=9.3,
            leading=13.5,
            textColor=INK,
            spaceAfter=6,
        ),
        "small": ParagraphStyle(
            "small",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=7.3,
            leading=10,
            textColor=MUTED,
        ),
        "eyebrow": ParagraphStyle(
            "eyebrow",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=7,
            leading=9,
            textColor=MUTED,
        ),
        "formula": ParagraphStyle(
            "formula",
            parent=base["Code"],
            fontName="Courier-Bold",
            fontSize=8.2,
            leading=11.5,
            textColor=NAVY,
        ),
        "plain": ParagraphStyle(
            "plain",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=10,
            leading=14,
            textColor=NAVY,
        ),
        "callout": ParagraphStyle(
            "callout",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=10.3,
            leading=15,
            textColor=NAVY,
            alignment=TA_CENTER,
        ),
        "table_header": ParagraphStyle(
            "table_header",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=6.8,
            leading=8.5,
            textColor=WHITE,
        ),
        "table_cell": ParagraphStyle(
            "table_cell",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=7.1,
            leading=9.5,
            textColor=INK,
        ),
        "table_cell_bold": ParagraphStyle(
            "table_cell_bold",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=7.1,
            leading=9.5,
            textColor=NAVY,
        ),
    }


def p(text: str, style) -> Paragraph:
    return Paragraph(text, style)


def bullet(text: str, styles, color=INK) -> Paragraph:
    style = ParagraphStyle(
        "bullet_local",
        parent=styles["body"],
        leftIndent=12,
        firstLineIndent=-8,
        textColor=color,
        spaceAfter=5,
    )
    return p(f"&#8226;&nbsp;&nbsp;{text}", style)


def formula_box(formulas: list[str], styles, note: str | None = None) -> Table:
    rows = [[p(formula, styles["formula"])] for formula in formulas]
    if note:
        rows.append([p(note, styles["small"])])
    table = Table(rows, colWidths=[164 * mm], hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BLUE),
                ("BOX", (0, 0), (-1, -1), 0.7, BLUE),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    return table


def plain_box(text: str, styles, label: str = "PLAIN VERSION") -> Table:
    table = Table(
        [
            [p(label, styles["eyebrow"])],
            [p(text, styles["plain"])],
        ],
        colWidths=[164 * mm],
        hAlign="LEFT",
    )
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), LIGHT_TEAL),
                ("BOX", (0, 0), (-1, -1), 0.7, TEAL),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    return table


def caution_box(text: str, styles) -> Table:
    table = Table([[p("WATCH OUT", styles["eyebrow"])], [p(text, styles["body"])]], colWidths=[164 * mm])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), LIGHT_AMBER),
                ("BOX", (0, 0), (-1, -1), 0.7, AMBER),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    return table


def report_table(rows, widths, styles, bold_first=False):
    data = []
    for row_index, row in enumerate(rows):
        cells = []
        for col_index, cell in enumerate(row):
            if row_index == 0:
                style = styles["table_header"]
            elif bold_first and col_index == 0:
                style = styles["table_cell_bold"]
            else:
                style = styles["table_cell"]
            cells.append(p(str(cell), style))
        data.append(cells)
    table = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    commands = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("GRID", (0, 0), (-1, -1), 0.35, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    for row_index in range(1, len(rows)):
        if row_index % 2 == 0:
            commands.append(("BACKGROUND", (0, row_index), (-1, row_index), PALE))
    table.setStyle(TableStyle(commands))
    return table


def page_decor(canvas, doc):
    canvas.saveState()
    width, height = A4
    canvas.setFillColor(NAVY)
    canvas.rect(0, height - 16 * mm, width, 16 * mm, fill=1, stroke=0)
    canvas.setFillColor(WHITE)
    canvas.setFont("Helvetica-Bold", 8)
    canvas.drawString(18 * mm, height - 10 * mm, "PHILIPPINE STOCK VALUATION - SIMPLE MODEL GUIDE")
    canvas.setStrokeColor(LINE)
    canvas.line(18 * mm, 15 * mm, width - 18 * mm, 15 * mm)
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 7)
    canvas.drawString(18 * mm, 11 * mm, "Educational guide - formulas simplified, not omitted")
    canvas.drawRightString(width - 18 * mm, 11 * mm, f"Page {doc.page}")
    canvas.restoreState()


def add_model_header(story, number: str, name: str, sector: str, styles):
    story.extend(
        [
            p(f"{number}. {name}", styles["h1"]),
            p(f"Best fit: {sector}", styles["subtitle"]),
        ]
    )


def build_story(styles):
    story = [Spacer(1, 16 * mm)]

    story.extend(
        [
            p("Philippine Stock Valuation Models", styles["title"]),
            p(
                "A simple sector-by-sector guide<br/>"
                "What each model does, the math behind it, and why it fits that business",
                styles["subtitle"],
            ),
            Spacer(1, 9 * mm),
            plain_box(
                "Different business, different measuring stick. Bank not factory. Mine not forever. "
                "ETF not company. Pick model that matches how value is created.",
                styles,
                "CAVEMAN SUMMARY",
            ),
            Spacer(1, 8 * mm),
            p(
                "This guide translates the application's Philippine equity methodology into ordinary language. "
                "It also distinguishes models that are already implemented from models still required by the methodology.",
                styles["body"],
            ),
            Spacer(1, 6 * mm),
            report_table(
                [
                    ["Status term", "Meaning"],
                    ["Implemented", "The calculation exists in the current application or backend."],
                    ["Partial", "A simplified or diagnostic version exists, but it is not ready as the sector's final headline model."],
                    ["Required", "The methodology calls for it, but the production model is not yet implemented."],
                ],
                [35 * mm, 129 * mm],
                styles,
                bold_first=True,
            ),
            Spacer(1, 9 * mm),
            p(
                "Important: a mathematically correct formula can still produce a poor valuation if forecasts, peer data, "
                "cash-flow definitions, or source dates are wrong.",
                styles["callout"],
            ),
            Spacer(1, 10 * mm),
            p(
                "Source basis: Philippine Equity Valuation Methodology, 26 July 2026, plus the application's validation and remediation report.",
                styles["small"],
            ),
            PageBreak(),
        ]
    )

    story.extend(
        [
            p("The whole sector map", styles["h1"]),
            p("Start here. Choose the row that matches the company's economics.", styles["body"]),
            report_table(
                [
                    ["PSE group", "Primary model", "Why it fits", "Useful cross-checks", "App status"],
                    ["Financial", "Residual income; DDM", "Book equity and capital returns drive value.", "P/B; P/E", "Required"],
                    ["Holding", "SOTP", "Different subsidiaries need different models.", "NAV; look-through P/E", "Required"],
                    ["Industrial", "FCFF DCF", "Operations create cash; debt can be separated.", "EV/EBITDA; P/E", "Implemented, preliminary"],
                    ["Property", "RNAV; REIT NAV/DDM", "Land and property can differ from accounting book value.", "P/B; P/E; P/NAV; P/AFFO", "Required"],
                    ["Services", "FCFF DCF", "Operating cash generation is the main value engine.", "EV/EBITDA; P/E", "Implemented engine"],
                    ["Mining & Oil", "Finite-life asset NAV", "Reserves run out; a forever terminal value is usually wrong.", "EV/reserves; normalized EV/EBITDA", "Required"],
                    ["SME-B", "Underlying sector model", "SME-B is a board, not one kind of business.", "Sector checks", "Policy only"],
                    ["ETF", "NAV per unit", "An ETF is a basket of securities, not an operating company.", "Premium/discount; tracking error", "Required"],
                ],
                [24 * mm, 34 * mm, 56 * mm, 34 * mm, 24 * mm],
                styles,
                bold_first=True,
            ),
            Spacer(1, 8 * mm),
            caution_box(
                "Do not average these models automatically. A DCF and a P/E cross-check answer related but different questions. "
                "Use one primary method, then let cross-checks challenge it.",
                styles,
            ),
            Spacer(1, 8 * mm),
            p("Current industrial-company routing in the app", styles["h2"]),
            report_table(
                [
                    ["Company", "Headline method", "Current treatment"],
                    ["AP", "FCFF DCF", "Preliminary value; filing-tied FCFF and full equity bridge still need review."],
                    ["ACR", "FCFF DCF", "Preliminary value; capex, debt, tax, and minority-interest tie-out still needed."],
                    ["SCC", "Finite-life mining NAV", "Headline withheld until the required reserve-life model exists."],
                    ["PERC", "Asset-level SOTP", "Headline withheld until project-level cash flows and risk rates exist."],
                ],
                [27 * mm, 40 * mm, 97 * mm],
                styles,
                bold_first=True,
            ),
            PageBreak(),
        ]
    )

    story.extend(
        [
            p("Four ideas behind almost every valuation", styles["h1"]),
            p("Learn these four ideas and most formulas become less scary.", styles["body"]),
            p("1. Money later is worth less than money now", styles["h2"]),
            formula_box(["PV of cash flow = Cash flow[t] / (1 + r)^t"], styles),
            Spacer(1, 5 * mm),
            plain_box(
                "Cash later. Risk exists. Wait hurts. Divide future cash by discount factor to bring it back to today.",
                styles,
            ),
            p("2. Required return is the price of risk", styles["h2"]),
            formula_box(
                [
                    "Rf[PHP] = PHP government yield - sovereign default spread",
                    "Ke = Rf[PHP] + beta * mature ERP + country exposure * PH CRP",
                    "WACC = E/(D+E)*Ke + D/(D+E)*Kd*(1-T)",
                ],
                styles,
                "Ke is cost of equity. Kd is cost of debt. WACC is the blended funding cost for the whole business.",
            ),
            Spacer(1, 5 * mm),
            plain_box(
                "More risk means bigger discount rate. Bigger discount rate means lower value today.",
                styles,
            ),
            p("3. Enterprise value is not the same as shareholder value", styles["h2"]),
            formula_box(
                [
                    "Equity value = EV + cash + non-operating assets",
                    "               - debt - preferred stock - NCI",
                    "Value per share = Equity value / diluted shares",
                ],
                styles,
                "NCI means non-controlling interest.",
            ),
            Spacer(1, 5 * mm),
            plain_box(
                "Value whole business first. Then pay other claims. What remains belongs to common shareholders.",
                styles,
            ),
            p("4. A forever value needs strict limits", styles["h2"]),
            formula_box(
                ["Terminal value = Cash flow[n+1] / (discount rate - g)"],
                styles,
                "Hard rules: discount rate must exceed g; target at least a 3-point gap; cap ordinary perpetual growth at 4%; "
                "warn when terminal value exceeds 75% of total value.",
            ),
            PageBreak(),
        ]
    )

    add_model_header(story, "1", "FCFF DCF", "Industrial and Services; also a diagnostic for some other nonfinancial firms", styles)
    story.extend(
        [
            plain_box(
                "Company make operating cash. Reinvest some. Discount future cash. Add it up. Then subtract debt.",
                styles,
                "CAVEMAN SUMMARY",
            ),
            p("What it measures", styles["h2"]),
            p(
                "FCFF means free cash flow to the firm. It is cash generated by operations after taxes and reinvestment, "
                "but before payments to lenders and shareholders. Because FCFF belongs to all capital providers, discount it at WACC.",
                styles["body"],
            ),
            formula_box(
                [
                    "FCFF = EBIT*(1-T) + depreciation - capex - change in NWC",
                    "EV = Sum[FCFF[t]/(1+WACC)^t] + TV/(1+WACC)^n",
                    "TV = FCFF[n+1] / (WACC - g)",
                    "Equity value = EV + cash + investments - debt - preferred - NCI",
                    "Value per share = Equity value / diluted shares",
                ],
                styles,
            ),
            p("Why it fits Industrial and Services companies", styles["h2"]),
            bullet("Factories, utilities, logistics, telecom, and many service businesses create value through operating cash flow.", styles),
            bullet("Their operating assets and financing are usually separable enough to calculate enterprise value first.", styles),
            bullet("Capex and working-capital needs are visible and important, so DCF can reflect them directly.", styles),
            p("Tiny example", styles["h2"]),
            report_table(
                [
                    ["Input", "Amount", "Meaning"],
                    ["EBIT", "100", "Operating profit before interest and tax."],
                    ["Tax", "25%", "After-tax EBIT is 75."],
                    ["Depreciation", "10", "Non-cash expense added back."],
                    ["Capex", "20", "Cash reinvested in long-lived assets."],
                    ["Increase in NWC", "5", "Cash tied up in operations."],
                    ["FCFF", "60", "75 + 10 - 20 - 5."],
                ],
                [45 * mm, 25 * mm, 94 * mm],
                styles,
                bold_first=True,
            ),
            Spacer(1, 7 * mm),
            caution_box(
                "Do not call operating cash flow minus capex 'FCFF' unless interest, taxes, leases, and financing effects are treated consistently. "
                "Do not discount FCFF at cost of equity.",
                styles,
            ),
            PageBreak(),
        ]
    )

    add_model_header(story, "2", "FCFE DCF", "Equity cash-flow cases where financing is already inside the cash flow", styles)
    story.extend(
        [
            plain_box(
                "Cash already belongs to shareholders. Discount with shareholder return. Do not subtract debt again.",
                styles,
                "CAVEMAN SUMMARY",
            ),
            p("What changes versus FCFF", styles["h2"]),
            p(
                "FCFE means free cash flow to equity. It is measured after debt borrowing and repayment effects. "
                "Because it already belongs only to common equity, discount it at cost of equity and go directly to equity value.",
                styles["body"],
            ),
            formula_box(
                [
                    "Equity value = Sum[FCFE[t]/(1+Ke)^t] + TV_equity/(1+Ke)^n",
                    "TV_equity = FCFE[n+1] / (Ke - g)",
                    "Value per share = Equity value / diluted shares",
                ],
                styles,
                "There is no second subtraction of debt. Doing that would count financing twice.",
            ),
            p("When it is useful", styles["h2"]),
            bullet("When the forecast explicitly models borrowing, repayment, and cash available to common shareholders.", styles),
            bullet("When leverage is expected to follow a stable policy.", styles),
            bullet("As an alternative to FCFF, not something to average mechanically with FCFF.", styles),
            p("FCFF versus FCFE", styles["h2"]),
            report_table(
                [
                    ["Question", "FCFF", "FCFE"],
                    ["Cash belongs to", "Debt and equity providers", "Common shareholders"],
                    ["Discount rate", "WACC", "Cost of equity"],
                    ["First result", "Enterprise value", "Equity value"],
                    ["Subtract debt afterward?", "Yes, in the EV-to-equity bridge", "No"],
                ],
                [47 * mm, 58 * mm, 59 * mm],
                styles,
                bold_first=True,
            ),
            Spacer(1, 8 * mm),
            caution_box(
                "The current API implements both FCFF and FCFE mechanics. The research-page company examples are treated as FCFF screens.",
                styles,
            ),
            PageBreak(),
        ]
    )

    add_model_header(story, "3", "Residual Income and DDM", "Financial companies such as banks", styles)
    story.extend(
        [
            plain_box(
                "Bank use money as raw material. Start with book equity. Add profit earned above required return.",
                styles,
                "CAVEMAN SUMMARY",
            ),
            p("Why ordinary FCFF is awkward for banks", styles["h2"]),
            p(
                "For a bank, deposits and borrowing are part of operations, not merely outside financing. "
                "Trying to separate operating debt from financing debt can make enterprise-value DCF misleading.",
                styles["body"],
            ),
            p("Residual income model", styles["h2"]),
            formula_box(
                [
                    "Residual income[t] = Net income[t] - Ke * beginning book equity[t]",
                    "Equity value = Book equity[0] + PV of forecast residual income",
                    "               + PV of terminal residual income",
                    "Terminal RI = Residual income[n+1] / (Ke - g)",
                ],
                styles,
            ),
            plain_box(
                "Book equity is starting pile. If bank earns more than required return, extra profit adds value. "
                "If bank earns less, value can fall below book.",
                styles,
            ),
            p("Dividend discount model", styles["h2"]),
            formula_box(
                [
                    "DDM value = Sum[Dividend[t]/(1+Ke)^t]",
                    "          + Dividend[n+1]/((Ke-g)*(1+Ke)^n)",
                    "Simple Gordon DDM = Dividend[next] / (Ke - g)",
                ],
                styles,
                "Use DDM only when dividends reasonably represent distributable capital.",
            ),
            p("P/B cross-check", styles["h2"]),
            formula_box(["Justified P/B = (ROE - g) / (Ke - g)"], styles),
            bullet("ROE above Ke can support a price above book value.", styles),
            bullet("ROE below Ke can justify a price below book value.", styles),
            caution_box(
                "Dividend rules, regulatory capital, credit losses, and loan quality matter. High dividends do not automatically mean high value.",
                styles,
            ),
            PageBreak(),
        ]
    )

    add_model_header(story, "4", "Sum-of-the-Parts (SOTP)", "Holding companies and mixed groups", styles)
    story.extend(
        [
            plain_box(
                "Big box owns many smaller boxes. Value each small box correctly. Add them. Subtract parent debt.",
                styles,
                "CAVEMAN SUMMARY",
            ),
            p("Why one multiple or one DCF can fail", styles["h2"]),
            p(
                "A holding company may own a bank, property developer, power company, and private businesses. "
                "Those assets have different risks and should not be forced into one uniform model.",
                styles["body"],
            ),
            formula_box(
                [
                    "SOTP equity = Sum[ownership % * subsidiary value]",
                    "              + other investments + parent cash",
                    "              - parent debt - other parent liabilities",
                    "Value per share = SOTP equity / diluted shares",
                ],
                styles,
            ),
            p("How each piece is valued", styles["h2"]),
            report_table(
                [
                    ["Component", "Typical treatment"],
                    ["Listed subsidiary", "Observable market value, with a clearly dated price."],
                    ["Private industrial/service subsidiary", "FCFF DCF and relevant peer cross-checks."],
                    ["Bank subsidiary", "Residual income, DDM, and P/B."],
                    ["Property subsidiary", "RNAV or REIT NAV/DDM."],
                    ["Mining asset", "Finite-life NAV."],
                ],
                [58 * mm, 106 * mm],
                styles,
                bold_first=True,
            ),
            p("Holding-company discount", styles["h2"]),
            p(
                "A discount may reflect taxes, parent costs, complexity, weak capital allocation, or limited control. "
                "Show it as a separate sensitivity rather than hiding it inside subsidiary values.",
                styles["body"],
            ),
            caution_box(
                "Avoid double counting. If a subsidiary's debt is already included inside its equity value, do not subtract the same debt again at the parent.",
                styles,
            ),
            PageBreak(),
        ]
    )

    add_model_header(story, "5", "RNAV, REIT NAV, and Property DDM", "Property developers and REITs", styles)
    story.extend(
        [
            plain_box(
                "Property book number may be old. Estimate what land and buildings are worth now. Subtract what is owed.",
                styles,
                "CAVEMAN SUMMARY",
            ),
            p("Developers: Revalued Net Asset Value", styles["h2"]),
            formula_box(
                [
                    "Project NAV = Sum[project cash flow[t]/(1+project rate)^t]",
                    "RNAV = Sum[project NAV] + investment properties + other assets",
                    "       - debt - other liabilities",
                    "RNAV per share = RNAV / diluted shares",
                ],
                styles,
            ),
            p(
                "RNAV fits developers because land bought years ago may be worth much more than accounting cost, while unfinished projects still require future spending.",
                styles["body"],
            ),
            p("REITs: NAV per unit and DDM", styles["h2"]),
            formula_box(
                [
                    "NAV per unit = (fair property value + other assets - liabilities)",
                    "               / units outstanding",
                    "DDM value = PV of forecast distributions + PV of terminal value",
                ],
                styles,
            ),
            p(
                "REIT investors mainly own income-producing property and receive distributions. Therefore both asset value and distributable cash matter.",
                styles["body"],
            ),
            p("Cross-checks", styles["h2"]),
            report_table(
                [
                    ["Business", "Useful checks"],
                    ["Developer", "P/B and P/E, interpreted with project quality and land bank."],
                    ["REIT", "P/NAV, P/AFFO, and dividend yield."],
                ],
                [55 * mm, 109 * mm],
                styles,
                bold_first=True,
            ),
            caution_box(
                "Fair property values depend on rent, occupancy, cap rates, construction cost, taxes, and project timing. "
                "A pretty appraisal is not automatically cash in hand.",
                styles,
            ),
            PageBreak(),
        ]
    )

    add_model_header(story, "6", "Finite-Life Asset NAV", "Mining and Oil", styles)
    story.extend(
        [
            plain_box(
                "Mine has limited rock. Oil field has limited oil. Cash stops when reserve ends. Do not pretend cash grows forever.",
                styles,
                "CAVEMAN SUMMARY",
            ),
            p("Core formula", styles["h2"]),
            formula_box(
                [
                    "Revenue[t] = production volume[t] * commodity price[t]",
                    "Asset FCF[t] = revenue - operating cost - royalties - taxes",
                    "               - development capex - rehabilitation cost - change in NWC",
                    "Asset NAV = Sum[Asset FCF[t] / (1+r)^t] through reserve life",
                ],
                styles,
            ),
            p("Why it fits", styles["h2"]),
            bullet("Reserves are physically depleted.", styles),
            bullet("Production volume usually rises, peaks, and then declines.", styles),
            bullet("Commodity prices are volatile and should be tested in bear, base, and bull cases.", styles),
            bullet("Rehabilitation and closure costs arrive late but still reduce today's value.", styles),
            p("Useful cross-checks", styles["h2"]),
            formula_box(
                [
                    "EV per reserve unit = Enterprise value / proved or economic reserves",
                    "Normalized EV/EBITDA = EV / mid-cycle EBITDA",
                ],
                styles,
                "These are comparisons, not complete asset values.",
            ),
            caution_box(
                "A normal perpetual-growth terminal value is usually inappropriate. Reserve estimates, grade, recovery rate, permits, taxes, and commodity assumptions can change value dramatically.",
                styles,
            ),
            Spacer(1, 7 * mm),
            p(
                "Application consequence: SCC's headline is currently withheld because the required finite-life NAV is not yet implemented.",
                styles["callout"],
            ),
            PageBreak(),
        ]
    )

    add_model_header(story, "7", "ETF NAV and SME-B Routing", "ETFs and SME-B listings", styles)
    story.extend(
        [
            p("ETF: value the basket", styles["h2"]),
            plain_box(
                "ETF owns basket. Add market value of basket and cash. Subtract bills. Divide by units.",
                styles,
                "CAVEMAN SUMMARY",
            ),
            formula_box(
                [
                    "NAV per unit = (market value of investments + cash - liabilities)",
                    "               / units outstanding",
                    "Premium or discount = (market price - NAV per unit) / NAV per unit",
                    "Tracking error = standard deviation of (ETF return - index return)",
                ],
                styles,
            ),
            bullet("DCF is unnecessary because the underlying securities are already marked to market.", styles),
            bullet("WACC and corporate peer multiples do not determine ETF NAV.", styles),
            bullet("The key questions are basket value, fees, liquidity, premium/discount, and tracking quality.", styles),
            p("SME-B: route to the real business", styles["h2"]),
            plain_box(
                "SME-B is shelf label, not business type. Find what company actually does. Then use that sector's model.",
                styles,
                "CAVEMAN SUMMARY",
            ),
            report_table(
                [
                    ["If SME-B company is mainly...", "Use..."],
                    ["A lender or bank-like financial company", "Financial-sector residual income / DDM / P/B framework."],
                    ["A manufacturer", "Industrial FCFF DCF with peer checks."],
                    ["A property developer", "RNAV."],
                    ["A mine or oil producer", "Finite-life NAV."],
                    ["Too thinly disclosed to model reliably", "Return insufficient data."],
                ],
                [76 * mm, 88 * mm],
                styles,
                bold_first=True,
            ),
            caution_box(
                "SME-B names may have thin trading, short histories, incomplete disclosure, or stale prices. "
                "A universal SME-B WACC would mix unrelated risks.",
                styles,
            ),
            PageBreak(),
        ]
    )

    add_model_header(story, "8", "Relative Multiples", "Cross-checks across sectors", styles)
    story.extend(
        [
            plain_box(
                "Look at similar companies. See price people pay for one peso of profit, book, or EBITDA. Apply median carefully.",
                styles,
                "CAVEMAN SUMMARY",
            ),
            report_table(
                [
                    ["Multiple", "Formula", "Best use", "Main weakness"],
                    ["P/E", "Price / EPS", "Profitable, comparable companies.", "Breaks when EPS is zero/negative; affected by leverage."],
                    ["P/B", "Price / book value per share", "Banks and asset-heavy firms.", "Book value may not reflect asset quality or earning power."],
                    ["EV/EBITDA", "Enterprise value / EBITDA", "Industrial and Services comparisons.", "Ignores capex, taxes, and working capital."],
                    ["P/NAV", "Price / NAV per share", "Property and REITs.", "NAV depends on appraisal assumptions."],
                    ["P/AFFO", "Price / adjusted funds from operations", "REIT cash-distribution capacity.", "AFFO definitions can vary."],
                    ["EV/reserves", "EV / reserve unit", "Mining and Oil comparisons.", "Ignores extraction cost and reserve quality."],
                ],
                [24 * mm, 38 * mm, 48 * mm, 54 * mm],
                styles,
                bold_first=True,
            ),
            p("How an implied value is calculated", styles["h2"]),
            formula_box(
                [
                    "Implied price = peer median P/E * company EPS",
                    "Implied price = peer median P/B * company BVPS",
                    "Implied EV = peer median EV/EBITDA * company EBITDA",
                    "Implied equity = Implied EV + cash - debt - other claims",
                ],
                styles,
            ),
            p("Why median instead of average", styles["h2"]),
            p(
                "One distressed or euphoric peer can distort an average. The median takes the middle observation and is more resistant to outliers.",
                styles["body"],
            ),
            caution_box(
                "The methodology normally requires at least four valid peers. Peers must share business mix, accounting basis, period, and denominator definition. "
                "Never use P/E when target EPS is non-positive.",
                styles,
            ),
            Spacer(1, 7 * mm),
            p(
                "Current app note: the research page still uses a single benchmark P/E as a review-only diagnostic. "
                "The backend blocks publication with fewer than four valid peers.",
                styles["small"],
            ),
            PageBreak(),
        ]
    )

    add_model_header(story, "9", "Graham Formula", "Educational diagnostic only - not a sector primary model", styles)
    story.extend(
        [
            plain_box(
                "Quick old rule uses earnings, growth, and bond yield. Useful for rough smell test. Not enough for final answer.",
                styles,
                "CAVEMAN SUMMARY",
            ),
            formula_box(
                [
                    "Graham value = EPS * (base P/E + 2*g) * normalizing yield",
                    "               / current bond yield",
                ],
                styles,
                "In this legacy formula, g is entered as a whole-number percent. Example: 5 means 5%, not 0.05.",
            ),
            p("What it tries to do", styles["h2"]),
            bullet("Higher EPS increases value.", styles),
            bullet("Higher expected growth increases value.", styles),
            bullet("Higher current bond yields reduce the valuation multiple.", styles),
            p("Why it is not a primary Philippine sector model", styles["h2"]),
            bullet("It does not explicitly model capex, working capital, debt, project life, or asset quality.", styles),
            bullet("Its constants came from a different market and era.", styles),
            bullet("It can produce extreme values when growth forecasts or yield normalization are weak.", styles),
            bullet("It is especially unsuitable for ETFs and finite-life resource assets.", styles),
            caution_box(
                "Use it only as an educational diagnostic. The repaired app never blends Graham into the headline valuation.",
                styles,
            ),
            Spacer(1, 8 * mm),
            p("Simple interpretation", styles["h2"]),
            report_table(
                [
                    ["If Graham value is far from the primary model...", "Do this"],
                    ["Because growth input is aggressive", "Lower growth and test a range."],
                    ["Because bond yield changed", "Refresh the dated yield input."],
                    ["Because business needs heavy reinvestment", "Trust the detailed sector model more."],
                    ["For no clear reason", "Treat the difference as a question, not an average."],
                ],
                [78 * mm, 86 * mm],
                styles,
                bold_first=True,
            ),
            PageBreak(),
        ]
    )

    story.extend(
        [
            p("What the app can do now - and what remains", styles["h1"]),
            report_table(
                [
                    ["Model/control", "Current status", "Meaning"],
                    ["FCFF DCF", "Implemented", "Primary engine for nonfinancial operating companies; company inputs still need source tie-out."],
                    ["FCFE DCF", "Implemented in backend", "Mechanically available when equity cash flows are explicitly defined."],
                    ["DDM", "Implemented", "Use only for stable, supportable dividends."],
                    ["P/E, P/B, EV/EBITDA", "Implemented in backend", "At least four valid peers required in the repaired backend."],
                    ["Graham", "Diagnostic", "Never blended into headline value."],
                    ["Residual income", "Required", "Needed for Financial-sector headline valuation."],
                    ["SOTP", "Required", "Needed for Holding companies and PERC-style mixed assets."],
                    ["RNAV / REIT NAV", "Required", "Needed for Property and REIT headline valuation."],
                    ["Finite-life asset NAV", "Required", "Needed for Mining & Oil and SCC."],
                    ["ETF NAV", "Required", "Needed for ETF listings."],
                ],
                [44 * mm, 34 * mm, 86 * mm],
                styles,
                bold_first=True,
            ),
            Spacer(1, 8 * mm),
            p("Publication guardrails", styles["h2"]),
            bullet("One primary method. Cross-checks stay separate.", styles),
            bullet("Discount rate must exceed perpetual growth by at least 3 percentage points.", styles),
            bullet("Ordinary perpetual growth above 4% is blocked unless separately approved.", styles),
            bullet("Terminal value above 75% lowers confidence.", styles),
            bullet("Negative EPS, BVPS, or EBITDA blocks the affected multiple.", styles),
            bullet("Source value, effective date, retrieval date, and methodology version should be stored.", styles),
            bullet("Human reviewer sign-off is still required before decision-grade reliance.", styles, RED),
            Spacer(1, 8 * mm),
            plain_box(
                "Good model is not magic answer. Good model is organized question. It shows what must be true for value to make sense.",
                styles,
                "FINAL CAVEMAN SUMMARY",
            ),
            Spacer(1, 9 * mm),
            p(
                "Educational use only. This guide explains valuation mechanics and model selection; it is not investment advice, "
                "a recommendation, or an independent audit opinion.",
                styles["small"],
            ),
        ]
    )
    return story


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    styles = make_styles()
    doc = BaseDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=23 * mm,
        bottomMargin=20 * mm,
        title="Philippine Stock Valuation Models - Simple Guide",
        author="Investing Application",
        subject="Plain-language sector valuation model guide with formulas",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="normal")
    doc.addPageTemplates([PageTemplate(id="guide", frames=[frame], onPage=page_decor)])
    doc.build(build_story(styles))
    print(OUTPUT)


if __name__ == "__main__":
    main()
