from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "pdf" / "FINSIGHT_USER_ASSUMPTION_GUIDE.pdf"

NAVY = colors.HexColor("#12233F")
TEAL = colors.HexColor("#0C817D")
PALE_BLUE = colors.HexColor("#E8F0FA")
PALE_TEAL = colors.HexColor("#E6F4F2")
GRID = colors.HexColor("#B9C8D8")
TEXT = colors.HexColor("#1D2939")
MUTED = colors.HexColor("#526173")

styles = getSampleStyleSheet()
styles.add(
    ParagraphStyle(
        name="TitleCustom",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=24,
        leading=29,
        textColor=NAVY,
        alignment=TA_CENTER,
        spaceAfter=10,
    )
)
styles.add(
    ParagraphStyle(
        name="SubtitleCustom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=11,
        leading=15,
        textColor=MUTED,
        alignment=TA_CENTER,
        spaceAfter=18,
    )
)
styles.add(
    ParagraphStyle(
        name="H1Custom",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=16,
        leading=20,
        textColor=NAVY,
        spaceBefore=6,
        spaceAfter=8,
    )
)
styles.add(
    ParagraphStyle(
        name="H2Custom",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=14,
        textColor=TEAL,
        spaceBefore=8,
        spaceAfter=5,
    )
)
styles.add(
    ParagraphStyle(
        name="BodyCustom",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=9,
        leading=12,
        textColor=TEXT,
        spaceAfter=6,
    )
)
styles.add(
    ParagraphStyle(
        name="SmallCustom",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=7.5,
        leading=9.5,
        textColor=TEXT,
    )
)
styles.add(
    ParagraphStyle(
        name="CalloutCustom",
        parent=styles["BodyText"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=14,
        textColor=NAVY,
        spaceAfter=6,
    )
)


def P(text, style="BodyCustom"):
    return Paragraph(text, styles[style])


def cell(text, header=False):
    return P(str(text), "SmallCustom" if not header else "SmallCustom")


def make_table(rows, widths, header=True, font_size=7.5):
    converted = [[cell(value, header=(header and i == 0)) for value in row] for i, row in enumerate(rows)]
    table = Table(converted, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("GRID", (0, 0), (-1, -1), 0.35, GRID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("TEXTCOLOR", (0, 0), (-1, -1), TEXT),
    ]
    if header:
        commands.extend(
            [
                ("BACKGROUND", (0, 0), (-1, 0), PALE_BLUE),
                ("TEXTCOLOR", (0, 0), (-1, 0), NAVY),
            ]
        )
        for row in range(1, len(rows)):
            if row % 2 == 0:
                commands.append(("BACKGROUND", (0, row), (-1, row), colors.HexColor("#F7FAFC")))
    table.setStyle(TableStyle(commands))
    return table


def header_footer(canvas, doc):
    canvas.saveState()
    width, height = landscape(letter)
    canvas.setStrokeColor(GRID)
    canvas.setLineWidth(0.5)
    canvas.line(0.45 * inch, height - 0.38 * inch, width - 0.45 * inch, height - 0.38 * inch)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(0.45 * inch, height - 0.27 * inch, "FinSight | User Assumption Guide")
    canvas.line(0.45 * inch, 0.38 * inch, width - 0.45 * inch, 0.38 * inch)
    canvas.drawString(0.45 * inch, 0.22 * inch, "Hypothetical scenarios only | Not investment advice")
    canvas.drawRightString(width - 0.45 * inch, 0.22 * inch, f"Page {doc.page}")
    canvas.restoreState()


def build_story():
    story = []
    story.extend(
        [
            Spacer(1, 0.55 * inch),
            P("FinSight User Assumption Guide", "TitleCustom"),
            P(
                "Which valuation inputs users may adjust, and where each model fits by sector and archetype",
                "SubtitleCustom",
            ),
            P(
                "This guide describes the planned What-if Scenario feature. The official FinSight valuation remains governed by its approved assumptions. User changes create a separate hypothetical result and never overwrite the official estimate.",
                "CalloutCustom",
            ),
            Spacer(1, 0.08 * inch),
            make_table(
                [
                    ["Use this first", "What it means"],
                    ["Base Case", "The official FinSight assumptions and result. Start here if you are unfamiliar with valuation."],
                    ["Presets", "Conservative, Base Case and Optimistic settings that change several related inputs together."],
                    ["Custom Scenario", "A user-edited result. It is useful for learning and testing assumptions, not a recommendation."],
                ],
                [1.45 * inch, 8.45 * inch],
            ),
            Spacer(1, 0.14 * inch),
            P(
                "Simple rule: if you do not understand what a formula means, keep the Base Case or use the presets. Large changes can produce unrealistic results even when the calculator accepts them.",
                "BodyCustom",
            ),
            PageBreak(),
        ]
    )

    story.append(P("1. Adjustable assumptions by model", "H1Custom"))
    story.append(
        P(
            "Users should adjust economic assumptions, not the underlying accounting facts. The engine keeps hard controls such as period reconciliation, model eligibility, terminal-growth limits, and source provenance protected.",
            "BodyCustom",
        )
    )

    rows = [
        ["Model", "Best fit: sector / archetype", "User-adjustable assumptions", "Keep protected"],
        ["M1 FCFF DCF", "Most mature non-financials: consumer, industrials, technology, media, utilities, services", "Revenue growth, EBIT margin, tax rate, reinvestment / CapEx, WACC, terminal growth", "Historical filings, debt bridge, source facts, terminal-growth < WACC"],
        ["M2 FCFE DCF", "Non-financial companies with stable leverage and equity cash flow", "Net-income growth, reinvestment, debt financing share, cost of equity, terminal growth", "Share-count reconciliation, cash-flow signs, valid equity cash flow"],
        ["M3 DDM", "Stable dividend payers: mature utilities, consumer, telecom, banks and insurers", "Dividend growth, payout ratio, cost of equity, terminal growth", "Dividend history, clean-surplus checks, terminal-growth < cost of equity"],
        ["M4 Residual Income", "Banks, specialty lenders, insurers; also asset-light companies with reliable book value", "ROE / earnings growth, payout, cost of equity, terminal ROE and growth", "Beginning book value, accounting facts, book-value roll-forward"],
        ["M5 Bank Regulatory-Capital FCFE", "Commercial and diversified banks; specialty lenders", "Loan growth, NIM, credit losses, CET1 target, payout, cost of equity", "Regulatory-capital definitions, risk-weighted assets, capital minimums"],
        ["M6 Insurance Excess Return", "Life, property and casualty insurers; managed-care insurers", "Premium growth, combined ratio or spread, reserve assumptions, required capital, distributions, cost of equity", "Policyholder liabilities, reserve evidence, statutory / regulatory constraints"],
        ["M7 SOTP", "Holding companies and diversified issuers with incompatible segments", "Segment growth, segment margins, segment discount rates, holding-company costs, tax leakage", "Ownership percentages, intercompany eliminations, parent debt and cash"],
        ["M8 NAV / RNAV", "Property, developers, homebuilders, mining, resources, asset owners", "Asset value, cap rate, development probability, project timing, discount rate, debt assumptions", "Asset existence, liability claims, reserve or appraisal evidence"],
        ["M9 EPV", "Mature or cyclical companies where normalized earnings are more useful than high growth", "Normalized margin, tax rate, maintenance reinvestment, WACC", "Historical normalization evidence and non-recurring-item adjustments"],
        ["M10 REIT", "Equity REITs and property companies with recurring rental income", "Occupancy, rent growth, AFFO adjustments, cap rate, distribution growth, discount rate", "FFO reconciliation, property debt, recurring vs. non-recurring costs"],
        ["M11 Finite-life Project DCF", "Mining, upstream oil and gas, concessions, finite contracts, renewable projects", "Commodity price, production, cost inflation, project CapEx, timing, closure cost, project discount rate", "Reserve class, mine plan, contract life, closure obligations"],
        ["M12 Biopharma rNPV", "Health care: pre-profit biotechnology and pipeline-heavy pharmaceuticals", "Success probability, launch timing, peak sales, margin, R&D spend, patent life, discount rate", "Asset identity, clinical stage, regulatory status, remaining cash runway"],
        ["M13 BDC", "Business Development Companies", "Portfolio growth, yield, loss rate, non-accruals, leverage, fee assumptions, NAV discount / premium scenario", "Schedule of investments, fair-value hierarchy, leverage limits"],
        ["M14 Fund NAV", "ETFs and registered funds through a separate fund module", "Fee rate, distribution assumptions, NAV staleness tolerance", "Reported net assets, units, filing date; no corporate DCF"],
    ]
    story.append(make_table(rows, [1.05 * inch, 2.5 * inch, 3.45 * inch, 3.0 * inch]))
    story.append(PageBreak())

    story.append(P("2. Sector and archetype fit", "H1Custom"))
    story.append(
        P(
            "The broad sector helps users navigate the market. The archetype is what selects the model because companies in one sector can have very different cash-flow structures.",
            "BodyCustom",
        )
    )
    sector_rows = [
        ["FinSight sector", "Typical archetypes", "Primary model routes"],
        ["Energy", "Integrated oil, exploration and production, midstream, refining, renewable projects", "SOTP, finite-life project DCF, FCFF"],
        ["Basic Materials", "Mining, chemicals, building materials, packaging", "Finite-life NAV / RNAV, mid-cycle FCFF, EPV"],
        ["Industrials", "Aerospace, machinery, construction, transport, business services", "FCFF, project / backlog DCF, EPV, SOTP"],
        ["Consumer Cyclical", "Retail, automobiles, restaurants, hotels, gaming, homebuilders", "Unit-driver FCFF, EPV, RNAV, asset NAV"],
        ["Consumer Defensive", "Food, beverage, tobacco, household products, staples retail", "FCFF, EPV, DDM"],
        ["Health Care", "Pharma, biotechnology, devices, providers, managed care", "SOTP, rNPV, FCFF, residual income"],
        ["Financial Services", "Banks, insurance, asset managers, exchanges, lenders, payments, BDCs", "Residual income, excess return, regulatory FCFE, adjusted NAV"],
        ["Technology", "Mature software, high-growth software, semiconductors, hardware, IT services", "FCFF, scenario DCF, EPV, SOTP"],
        ["Communication and Media", "Telecom, media, entertainment, digital platforms", "FCFF, DDM, SOTP, scenario DCF"],
        ["Utilities", "Regulated electric, gas and water; merchant power", "Rate-base DCF, DDM, project DCF"],
        ["Real Estate", "Equity REITs, property owners, developers, mortgage REITs", "AFFO DCF, NAV / RNAV, residual income"],
        ["Special classification", "Holding companies, SPACs, shells, ETFs and funds", "SOTP, cash / NAV, filing-NAV pass-through"],
    ]
    story.append(make_table(sector_rows, [1.75 * inch, 4.25 * inch, 4.0 * inch]))
    story.append(Spacer(1, 0.18 * inch))
    story.append(P("3. Beginner-friendly control design", "H1Custom"))
    controls = [
        ["Control", "Plain-language label", "Guardrail"],
        ["Growth rate", "How quickly do you think the company can grow?", "Show historical growth beside the slider; warn when the input is far above history or the mature economy."],
        ["Operating margin", "How much profit can the company keep from each peso or dollar of sales?", "Keep within model-specific limits; explain that higher margins require evidence."],
        ["Discount rate", "How risky is this cash flow?", "Use presets first; explain that a lower rate increases value and can make results unrealistically high."],
        ["Terminal growth", "How fast can the company grow after the forecast period?", "Never allow it to equal or exceed the discount rate."],
        ["Payout / dividends", "How much profit is returned to investors?", "Use only for models that support dividends or distributions; preserve the accounting roll-forward."],
        ["Asset / project value", "What could the assets be worth?", "Show the source date and flag assumptions not supported by a filing or technical report."],
    ]
    story.append(make_table(controls, [1.35 * inch, 3.0 * inch, 5.65 * inch]))
    story.append(PageBreak())

    story.append(P("4. Product and safety rules", "H1Custom"))
    story.extend(
        [
            P("Official result vs. user scenario", "H2Custom"),
            P(
                "The official result is calculated from FinSight's governed assumptions and is the only result eligible for normal publication. A user scenario is a learning and planning tool. It should be labeled Hypothetical, show exactly what changed, and never be described as a target price or recommendation.",
                "BodyCustom",
            ),
            P("Recommended scenario display", "H2Custom"),
            make_table(
                [
                    ["FinSight Base Case", "Your Scenario"],
                    ["Intrinsic value: $120-$145", "Intrinsic value: $155-$180"],
                    ["Growth: 8%", "Growth: 11%"],
                    ["Discount rate: 10%", "Discount rate: 9%"],
                    ["Official model output", "Hypothetical result"],
                ],
                [4.95 * inch, 4.95 * inch],
            ),
            Spacer(1, 0.18 * inch),
            P("What users should see before changing an assumption", "H2Custom"),
            P(
                "1. The current FinSight value and model.  2. The historical value or range of the input.  3. A short explanation of what the input controls.  4. A warning if the scenario is extreme.  5. The resulting range and sensitivity—not just a single number.",
                "BodyCustom",
            ),
            P("Implementation requirements", "H2Custom"),
            P(
                "Scenario calculations should run through the same model and validity gates as the official result. The API should store the base valuation ID, changed fields, original values, new values, bounds, warnings, and output. Scenarios should be reproducible and shareable without changing the published base result.",
                "BodyCustom",
            ),
            P("Final guidance", "H2Custom"),
            P(
                "Give beginners presets and plain language. Give advanced users controlled sliders and a sensitivity matrix. Do not present unrestricted formula editing as a feature. The goal is to help users understand valuation—not to encourage them to force a preferred answer.",
                "CalloutCustom",
            ),
            Spacer(1, 0.18 * inch),
            P(
                "Source standard: FinSight's U.S. and Philippine valuation frameworks. Model fit, input requirements, and validity gates remain jurisdiction- and archetype-specific.",
                "SmallCustom",
            ),
        ]
    )
    return story


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(OUT),
        pagesize=landscape(letter),
        rightMargin=0.45 * inch,
        leftMargin=0.45 * inch,
        topMargin=0.55 * inch,
        bottomMargin=0.52 * inch,
        title="FinSight User Assumption Guide",
        author="FinSight",
    )
    doc.build(build_story(), onFirstPage=header_footer, onLaterPages=header_footer)
    print(OUT)


if __name__ == "__main__":
    main()
