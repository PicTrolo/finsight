from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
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
UNIVERSE_PATH = ROOT / "frontend/src/research/listed-companies.json"
PDF_PATH = ROOT / "output/pdf/Philippine_Equity_Coverage_Blueprint.pdf"
CSV_PATH = ROOT / "output/validation/PSE_282_Coverage_Archetype_Map.csv"
MANIFEST_PATH = ROOT / "output/validation/PSE_282_Coverage_Research_manifest.json"

NAVY = colors.HexColor("#12233D")
BLUE = colors.HexColor("#2864C7")
TEAL = colors.HexColor("#0B7A75")
GREEN = colors.HexColor("#16704B")
AMBER = colors.HexColor("#B46A00")
RED = colors.HexColor("#B42318")
INK = colors.HexColor("#1C2838")
MUTED = colors.HexColor("#667085")
LINE = colors.HexColor("#D0D8E5")
LIGHT_BLUE = colors.HexColor("#EAF1FC")
LIGHT_TEAL = colors.HexColor("#E8F6F5")
LIGHT_AMBER = colors.HexColor("#FFF4DF")
LIGHT_GRAY = colors.HexColor("#F4F6F9")
WHITE = colors.white

REIT_SYMBOLS = {"AREIT", "CREIT", "DDMPR", "FILRT", "MREIT", "PREIT", "RCR", "VREIT"}

WAVE_1 = {
    "BDO": ("Bank", "Residual income; justified P/B", "Large bank anchor; tests capital, credit cost, and ROE."),
    "AC": ("Holding company", "SOTP", "Diversified holdco; forces subsidiary-by-subsidiary valuation."),
    "ALI": ("Property developer", "RNAV", "Large developer anchor with recurring and development assets."),
    "AREIT": ("REIT", "NAV; DDM; P/AFFO", "Liquid office/commercial REIT anchor with sponsor pipeline."),
    "CNPF": ("Consumer products", "FCFF DCF; P/E; EV/EBITDA", "Relatively clear branded-food operating model."),
    "DNL": ("Specialty manufacturing", "FCFF DCF; EV/EBITDA", "Manufacturing margins, utilization, and capex cycle."),
    "PGOLD": ("Retail", "FCFF DCF; P/E; EV/EBITDA", "Grocery retailer with working-capital and margin drivers."),
    "MER": ("Regulated utility", "Regulated/concession DCF", "Distribution utility anchor; tariff and pass-through logic."),
    "AP": ("Integrated power", "Asset/segment DCF; SOTP", "Generation, distribution, retail, and mixed technologies."),
    "TEL": ("Telecom", "FCFF DCF; EV/EBITDA", "Capital-intensive telecom anchor with lease and capex complexity."),
    "ICT": ("Transport infrastructure", "Asset/concession DCF; EV/EBITDA", "Long-lived port concessions and global operations."),
    "CEB": ("Airline", "Fleet/lease-adjusted DCF; EV/EBITDAR", "Airline-specific leases, fuel, load factor, and cyclicality."),
    "OGP": ("Single-mine gold/copper", "Finite-life mine NAV", "Single-asset reserve, commodity, and rehabilitation case."),
    "SCC": ("Integrated mine and power", "Mine NAV + power DCF (SOTP)", "Deliberate special case: finite coal plus power assets."),
    "FMETF": ("ETF", "NAV per unit", "Only ETF in the app universe; portfolio NAV, fees, and tracking."),
}

WAVE_2 = {
    "BPI": ("Bank", "Residual income; justified P/B", "Second bank anchor; proves the bank model is reusable."),
    "MBT": ("Bank", "Residual income; justified P/B", "Third bank validates scale and portfolio differences."),
    "SM": ("Holding company", "SOTP", "Large consumer-property-bank ecosystem; tests complex SOTP."),
    "AEV": ("Holding company", "SOTP", "Second diversified holdco with power and infrastructure exposure."),
    "SMPH": ("Property developer", "RNAV", "Mall-led property platform and recurring-rent variant."),
    "RLC": ("Property developer", "RNAV", "Mixed developer with REIT ownership and multiple asset classes."),
    "RCR": ("REIT", "NAV; DDM; P/AFFO", "Commercial REIT variant and current PSEi constituent."),
    "CREIT": ("Energy REIT", "NAV; DDM; P/AFFO", "Power-asset REIT; tests non-office leases and counterparties."),
    "URC": ("Consumer products", "FCFF DCF; P/E; EV/EBITDA", "Consumer-staples variant with regional operations."),
    "JFC": ("Restaurants", "FCFF DCF; EV/EBITDA; P/E", "Store economics and international growth test case."),
    "SEVN": ("Retail", "FCFF DCF; EV/EBITDA", "Convenience-store unit economics and store rollout."),
    "GLO": ("Telecom", "FCFF DCF; EV/EBITDA", "Second legacy telecom; validates lease and tower adjustments."),
    "CNVRG": ("Digital infrastructure", "FCFF DCF; EV/EBITDA", "Broadband growth case distinct from legacy telecom."),
    "PLUS": ("Digital gaming", "FCFF DCF; EV/EBITDA", "Asset-light regulated gaming platform."),
    "BLOOM": ("Integrated resort", "Property/operating DCF; EV/EBITDA", "Asset-heavy casino and hotel variant."),
    "MWIDE": ("Construction/infrastructure", "Project DCF; SOTP", "Construction plus infrastructure concessions."),
    "ACEN": ("Renewable power", "Project/segment DCF; SOTP", "Renewable build-out, project finance, and commissioning."),
    "MWC": ("Water concession", "Finite concession DCF", "Tariff-reset, concession-life, and regulatory-lag case."),
    "PSE": ("Market infrastructure", "FCFF DCF; earnings multiples", "Non-bank financial anchor; volume-sensitive exchange economics."),
    "NIKL": ("Multi-mine resources", "Finite-life asset NAV; SOTP", "Nickel reserve, price, cost, and mine-by-mine test."),
    "PXP": ("Oil exploration", "Risked asset NAV", "Pre-development exploration needs probability-weighted NAV."),
}

ROUTING_OVERRIDES = {
    "SCC": ("Hybrid resource + power", "Coal mine NAV plus power DCF; official Industrial label is not a valuation route."),
    "FPH": ("Holding / portfolio", "Multi-sector portfolio; use SOTP rather than a generic power-company DCF."),
    "PHN": ("Holding / portfolio", "Multi-sector portfolio; use SOTP rather than a construction template."),
    "DITO": ("Holding / portfolio", "Telecom holding wrapper; value operating interests and parent claims separately."),
    "PERC": ("Holding / portfolio", "Energy-project portfolio; route project-by-project."),
    "VVT": ("Holding / portfolio", "Utility and infrastructure portfolio; route subsidiary-by-subsidiary."),
    "JOH": ("Holding / portfolio", "Holding structure requires underlying-business routing."),
    "APL": ("Resource-related special", "Mining-support holdings despite an Information Technology label."),
    "PCOR": ("Fuel refining / distribution", "Refining and fuel distribution are not regulated-utility economics."),
    "SHLPH": ("Fuel refining / distribution", "Fuel distribution is not regulated-utility economics."),
    "PNX": ("Fuel refining / distribution", "Fuel distribution is not regulated-utility economics."),
    "TOP": ("Fuel refining / distribution", "Fuel distribution is not regulated-utility economics."),
    "ABSP": ("Pass-through security", "Holding certificates require claim mapping rather than an operating-company DCF."),
    "GMAP": ("Pass-through security", "Holding certificates require claim mapping rather than an operating-company DCF."),
    "MRC": ("Manual property / wrapper", "Property-sector label does not establish a conventional developer model."),
    "PHA": ("Manual property / wrapper", "Property-sector label does not establish a conventional developer model."),
    "SUN": ("Manual property / wrapper", "Property-sector label does not establish a conventional developer model."),
    "INFRA": ("Manual property / wrapper", "Property-sector label does not establish a conventional developer model."),
    "PRC": ("Manual property / wrapper", "Property-sector label does not establish a conventional developer model."),
}

INDEX_SIGNAL = {
    "BDO": "PSEi; Financials",
    "BPI": "PSEi; Financials",
    "MBT": "PSEi; DivY; Financials",
    "AC": "PSEi; Holding Firms",
    "AEV": "PSEi; Holding Firms",
    "SM": "PSEi; Holding Firms",
    "ALI": "PSEi; Property",
    "SMPH": "PSEi; Property",
    "RLC": "MidCap; DivY; Property",
    "AREIT": "PSEi; DivY; Property",
    "RCR": "PSEi; DivY; Property",
    "CREIT": "DivY; Property",
    "CNPF": "PSEi; Industrial",
    "URC": "PSEi; DivY; Industrial",
    "JFC": "PSEi; Industrial",
    "PGOLD": "PSEi; DivY; Services",
    "SEVN": "MidCap; Services",
    "ICT": "PSEi; Services",
    "CEB": "Services index",
    "TEL": "PSEi; DivY; Services",
    "GLO": "PSEi; DivY; Services",
    "CNVRG": "PSEi; Services",
    "PLUS": "PSEi; Services",
    "BLOOM": "MidCap; Services",
    "DNL": "MidCap; DivY; Industrial",
    "MWIDE": "Industrial index",
    "MER": "PSEi; DivY; Industrial",
    "AP": "Purpose-built power anchor",
    "ACEN": "PSEi; Industrial",
    "MWC": "MidCap; Industrial",
    "PSE": "Financials index",
    "SCC": "PSEi; DivY; Industrial",
    "NIKL": "MidCap; DivY; Mining & Oil",
    "OGP": "MidCap; DivY; Mining & Oil",
    "PXP": "Mining & Oil index",
    "FMETF": "Only ETF in universe",
}

SOURCES = [
    (
        "Application universe",
        "frontend/src/research/listed-companies.json",
        "282 tickers, PSE sector and subsector labels used for exhaustive mapping.",
    ),
    (
        "PSE index and sector framework",
        "https://www.pse.com.ph/indices/",
        "PSEi purpose, six main sectors, subsectors, and semiannual review framework.",
    ),
    (
        "PSE live company directory",
        "https://edge.pse.com.ph/cm/companySearch.ax",
        "Independent reviewer cross-check of the current 282-company directory total.",
    ),
    (
        "PSE index review effective 2 February 2026",
        "https://documents.pse.com.ph/CircularOPSPDF/CN-2026-0007.pdf",
        "Current PSEi, DivY, MidCap, and sector-index membership used as a market-relevance signal.",
    ),
    (
        "PSE sector reclassification effective 5 January 2026",
        "https://documents.pse.com.ph/CircularOPSPDF/CN-2025-0047.pdf",
        "Confirms classification follows the activity generating at least 60% of revenue.",
    ),
    (
        "PSE REIT overview",
        "https://www.pse.com.ph/real-estate-investment-trust/",
        "REIT economics, income-producing assets, distributions, and disclosure regime.",
    ),
    (
        "PSE structured filing deadlines",
        "https://edge.pse.com.ph/downloadHtml.do?file_id=1849138",
        "Annual and quarterly filing cadence used for the proposed refresh process.",
    ),
    (
        "PSE filing-compliance notice",
        "https://edge.pse.com.ph/downloadHtml.do?file_id=1918887",
        "Illustrates why late or missing filings must block publication rather than trigger invented estimates.",
    ),
    (
        "AboitizPower company information",
        "https://edge.pse.com.ph/companyInformation/form.do?cmpy_id=609",
        "Supports AP as an integrated power-generation, distribution, retail, and distributed-energy anchor.",
    ),
    (
        "Semirara company information",
        "https://edge.pse.com.ph/companyInformation/form.do?cmpy_id=157",
        "Supports SCC treatment as coal mining plus power, not a generic perpetual industrial company.",
    ),
    (
        "First Philippine Holdings company information",
        "https://edge.pse.com.ph/companyInformation/form.do?cmpy_id=197",
        "Supports SOTP routing for a multi-sector portfolio despite an Industrial label.",
    ),
    (
        "Phinma company information",
        "https://edge.pse.com.ph/companyInformation/form.do?cmpy_id=107",
        "Supports SOTP routing for a multi-sector portfolio despite a construction subsector label.",
    ),
    (
        "Apollo Global Capital company information",
        "https://edge.pse.com.ph/companyInformation/form.do?cmpy_id=638",
        "Supports manual resource-related routing despite an Information Technology label.",
    ),
    (
        "Converge company information",
        "https://edge.pse.com.ph/companyInformation/form.do?cmpy_id=680",
        "Supports broadband/digital-infrastructure routing despite an Information Technology label.",
    ),
    (
        "AREIT company information",
        "https://edge.pse.com.ph/companyInformation/form.do?cmpy_id=679",
        "Supports income-property REIT routing.",
    ),
    (
        "ICTSI company information",
        "https://edge.pse.com.ph/companyInformation/form.do?cmpy_id=83",
        "Supports concession-infrastructure routing.",
    ),
    (
        "Meralco company information",
        "https://edge.pse.com.ph/companyInformation/form.do?cmpy_id=118",
        "Supports regulated-distribution routing.",
    ),
    (
        "Nickel Asia company information",
        "https://edge.pse.com.ph/companyInformation/form.do?cmpy_id=625",
        "Supports a multi-mine resource NAV test case.",
    ),
    (
        "OceanaGold Philippines company information",
        "https://edge.pse.com.ph/companyInformation/form.do?cmpy_id=704",
        "Supports a single-mine gold/copper finite-life NAV test case.",
    ),
]

REVIEWER_FINDINGS = [
    "The 282-row local universe is internally complete: 282 unique symbols and company names. Canonicalize spelling variants before any routing rules run.",
    "PSE sector is an exchange classification, not a valuation model. SME Board is a listing board, not an economic sector.",
    "Use a hierarchical model route: primary model, components, cross-checks, operating status, disclosure quality, and a manual-review flag.",
    "SCC, FPH, PHN, DITO, APL, fuel distributors, property wrappers, and pass-through certificates are explicit counterexamples to sector-only routing.",
    "The first wave should validate every materially different valuation engine. It should not be chosen by recent stock performance.",
    "No exact company-level archetype should be treated as final until the underlying business and disclosures are reviewed.",
]


def normalize_archetype(company: dict) -> str:
    sector = company["sector"]
    subsector = company["subsector"].replace(",", "").replace(" and ", " & ")
    symbol = company["symbol"]

    if symbol in ROUTING_OVERRIDES:
        return ROUTING_OVERRIDES[symbol][0]
    if sector == "ETF":
        return "ETF"
    if sector == "Small, Medium & Emerging Board":
        return "SME - route by underlying business"
    if sector == "Financials":
        return "Bank" if subsector == "Banks" else "Non-bank financial"
    if sector == "Holding Firms":
        return "Holding company"
    if sector == "Property":
        return "REIT" if symbol in REIT_SYMBOLS else "Property developer / asset owner"
    if sector == "Mining and Oil":
        return "Resource extraction"
    if sector == "Industrial":
        if subsector.startswith("Food"):
            return "Consumer / food"
        if subsector.startswith("Electricity"):
            return "Utility / power / concession"
        return "Manufacturing / construction"
    if sector == "Services":
        if subsector == "Retail":
            return "Consumer / retail"
        if subsector == "Transportation Services":
            return "Transport / logistics"
        if subsector in {"Telecommunications", "Information Technology"}:
            return "Telecom / digital"
        if subsector in {"Casinos & Gaming", "Media", "Hotel & Leisure"}:
            return "Gaming / media / leisure"
        return "Education / other services"
    return "Needs classification"


def routing_note(company: dict) -> str:
    if company["symbol"] in ROUTING_OVERRIDES:
        return ROUTING_OVERRIDES[company["symbol"]][1]
    return "Preliminary rule-based route from PSE sector/subsector; confirm against current business mix."


def coverage_status(symbol: str) -> str:
    if symbol in WAVE_1:
        return "Wave 1"
    if symbol in WAVE_2:
        return "Wave 2"
    return "Later"


def build_styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "title",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=28,
            leading=33,
            textColor=NAVY,
            spaceAfter=8,
        ),
        "subtitle": ParagraphStyle(
            "subtitle",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=12,
            leading=17,
            textColor=MUTED,
            spaceAfter=8,
        ),
        "h1": ParagraphStyle(
            "h1",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=20,
            leading=25,
            textColor=NAVY,
            spaceBefore=5,
            spaceAfter=8,
        ),
        "h2": ParagraphStyle(
            "h2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=13,
            leading=17,
            textColor=BLUE,
            spaceBefore=8,
            spaceAfter=5,
        ),
        "h3": ParagraphStyle(
            "h3",
            parent=base["Heading3"],
            fontName="Helvetica-Bold",
            fontSize=10,
            leading=13,
            textColor=NAVY,
            spaceBefore=5,
            spaceAfter=3,
        ),
        "body": ParagraphStyle(
            "body",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=8.8,
            leading=12.5,
            textColor=INK,
            spaceAfter=5,
        ),
        "small": ParagraphStyle(
            "small",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=6.8,
            leading=9,
            textColor=MUTED,
        ),
        "tiny": ParagraphStyle(
            "tiny",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=5.7,
            leading=7.2,
            textColor=INK,
        ),
        "tiny_bold": ParagraphStyle(
            "tiny_bold",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=5.7,
            leading=7.2,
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
            fontSize=12,
            leading=17,
            textColor=NAVY,
            alignment=TA_CENTER,
        ),
        "header": ParagraphStyle(
            "header",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=6.5,
            leading=8,
            textColor=WHITE,
        ),
        "cell": ParagraphStyle(
            "cell",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=6.4,
            leading=8.3,
            textColor=INK,
        ),
        "cell_bold": ParagraphStyle(
            "cell_bold",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=6.4,
            leading=8.3,
            textColor=NAVY,
        ),
    }


def p(text: str, style: ParagraphStyle) -> Paragraph:
    return Paragraph(text, style)


def bullet(text: str, styles: dict[str, ParagraphStyle], color=INK) -> Paragraph:
    style = ParagraphStyle(
        "bullet_local",
        parent=styles["body"],
        leftIndent=11,
        firstLineIndent=-7,
        textColor=color,
        spaceAfter=4,
    )
    return p(f"&#8226;&nbsp;&nbsp;{text}", style)


def box(text: str, styles: dict[str, ParagraphStyle], label: str, background, border) -> Table:
    table = Table(
        [[p(label, styles["small"])], [p(text, styles["plain"])]],
        colWidths=[164 * mm],
        hAlign="LEFT",
    )
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), background),
                ("BOX", (0, 0), (-1, -1), 0.7, border),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    return table


def report_table(rows, widths, styles, repeat_rows=1, tiny=False) -> Table:
    data = []
    for row_index, row in enumerate(rows):
        converted = []
        for col_index, value in enumerate(row):
            if row_index == 0:
                style = styles["header"]
            elif tiny:
                style = styles["tiny_bold"] if col_index == 0 else styles["tiny"]
            else:
                style = styles["cell_bold"] if col_index == 0 else styles["cell"]
            converted.append(p(str(value), style))
        data.append(converted)
    table = Table(data, colWidths=widths, repeatRows=repeat_rows, hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("GRID", (0, 0), (-1, -1), 0.35, LINE),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT_GRAY]),
            ]
        )
    )
    return table


def page_decor(canvas, doc):
    canvas.saveState()
    width, height = A4
    if doc.page > 1:
        canvas.setFillColor(NAVY)
        canvas.rect(0, height - 18 * mm, width, 18 * mm, fill=1, stroke=0)
        canvas.setFillColor(WHITE)
        canvas.setFont("Helvetica", 6.5)
        canvas.drawString(18 * mm, height - 11.5 * mm, "PHILIPPINE EQUITY COVERAGE BLUEPRINT")
    canvas.setStrokeColor(LINE)
    canvas.line(18 * mm, 17 * mm, width - 18 * mm, 17 * mm)
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 6)
    canvas.drawString(18 * mm, 12 * mm, "Coverage design, not an investment recommendation")
    canvas.drawRightString(width - 18 * mm, 12 * mm, f"Page {doc.page}")
    canvas.restoreState()


def shortlist_rows(symbols: dict, companies_by_symbol: dict, wave: str):
    rows = [["Ticker", "Company", "Economic animal", "Primary model", "Why this anchor", "Market signal"]]
    for symbol, (animal, model, why) in symbols.items():
        company = companies_by_symbol[symbol]
        rows.append(
            [
                symbol,
                company["name"],
                animal,
                model,
                why,
                INDEX_SIGNAL[symbol],
            ]
        )
    return rows


def create_report():
    PDF_PATH.parent.mkdir(parents=True, exist_ok=True)
    CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    styles = build_styles()

    companies = json.loads(UNIVERSE_PATH.read_text())
    companies_by_symbol = {company["symbol"]: company for company in companies}
    if len(companies) != 282:
        raise ValueError(f"Expected 282 companies, found {len(companies)}")
    missing = (set(WAVE_1) | set(WAVE_2)) - set(companies_by_symbol)
    if missing:
        raise ValueError(f"Shortlist symbols not found: {sorted(missing)}")

    rows = []
    for company in companies:
        animal = normalize_archetype(company)
        status = coverage_status(company["symbol"])
        rows.append(
            {
                "symbol": company["symbol"],
                "company": company["name"],
                "pse_sector": company["sector"],
                "pse_subsector": company["subsector"],
                "normalized_archetype": animal,
                "routing_status": "preliminary - manual confirmation required",
                "routing_note": routing_note(company),
                "coverage_wave": status,
            }
        )

    with CSV_PATH.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    animal_counts = Counter(row["normalized_archetype"] for row in rows)
    sector_counts = Counter(company["sector"] for company in companies)

    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=24 * mm,
        bottomMargin=22 * mm,
        title="Philippine Equity Coverage Blueprint",
        author="Investing Application",
        subject="Starter coverage universe and valuation archetypes for 282 PSE-listed companies",
    )
    story = []

    story.extend(
        [
            Spacer(1, 23 * mm),
            p("Philippine Equity Coverage Blueprint", styles["title"]),
            p("From 282 listed companies to 15 golden cases and 21 variants", styles["subtitle"]),
            p("A practical starter universe for the FinSight application", styles["subtitle"]),
            Spacer(1, 12 * mm),
            box(
                "Do not build 282 bespoke valuations at once. Build 15 excellent golden cases, prove them on 21 variants, then let the remaining companies inherit only validated templates.",
                styles,
                "CAVEMAN SUMMARY",
                LIGHT_TEAL,
                TEAL,
            ),
            Spacer(1, 10 * mm),
            report_table(
                [
                    ["Coverage tier", "Companies", "What the app should publish"],
                    ["Wave 1 - Golden cases", "15", "Full sourced model, validation results, and reviewed headline value."],
                    ["Wave 2 - Template variants", "21", "Full model after Wave 1 logic passes on different business structures."],
                    ["Later universe", "246", "Directory, filings, basic metrics, and model-readiness status; no forced headline."],
                ],
                [47 * mm, 28 * mm, 89 * mm],
                styles,
            ),
            Spacer(1, 9 * mm),
            p(
                "Definition of \"best\": best for product coverage and model testing - not the highest expected return, cheapest stock, or a buy recommendation.",
                styles["callout"],
            ),
            Spacer(1, 8 * mm),
            p(
                "As of 27 July 2026. Universe source: the application's 282-company directory. Current index signals use the PSE review effective 2 February 2026.",
                styles["small"],
            ),
            PageBreak(),
        ]
    )

    story.extend(
        [
            p("Executive recommendation", styles["h1"]),
            p(
                "The project remains feasible if valuation coverage is separated from company discovery. All 282 names can remain searchable, but only companies with a validated archetype, complete inputs, current sources, and human approval should receive a headline valuation.",
                styles["body"],
            ),
            box(
                "Many company names. Few economic machines. Build the machines first.",
                styles,
                "PLAIN VERSION",
                LIGHT_BLUE,
                BLUE,
            ),
            p("The decision in one page", styles["h2"]),
            bullet("<b>Launch with 15:</b> one compact set that tests every major valuation family and several dangerous exceptions.", styles),
            bullet("<b>Expand to 36:</b> enough to test whether each template generalizes beyond its first company.", styles),
            bullet("<b>Do not value the remaining 246 automatically:</b> assign them an archetype and readiness state first.", styles),
            bullet("<b>Separate publication from calculation:</b> a model may calculate and still be unfit for a headline.", styles),
            bullet("<b>Keep models incompatible by design:</b> cross-checks challenge the primary method; they are not averaged.", styles),
            p("Why this is a strong starting point", styles["h2"]),
            report_table(
                [
                    ["Measure", "Wave 1", "Wave 1 + 2"],
                    ["Companies modeled", "15 of 282 (5.3%)", "36 of 282 (12.8%)"],
                    ["Primary model families", "All major families represented", "Variants and edge cases added"],
                    ["Operational purpose", "Golden-case validation", "Template generalization"],
                    ["Remaining names", "Searchable but not fully valued", "Eligible after readiness gate"],
                ],
                [54 * mm, 55 * mm, 55 * mm],
                styles,
            ),
            p("Non-negotiable challenge", styles["h2"]),
            box(
                "PSE sector is not valuation model. SCC is the proof: the exchange calls it Industrial, but the economics require finite-life coal NAV plus a separate power valuation.",
                styles,
                "WATCH OUT",
                LIGHT_AMBER,
                AMBER,
            ),
            PageBreak(),
        ]
    )

    story.extend(
        [
            p("The 282-company universe", styles["h1"]),
            p(
                "The PSE taxonomy is useful for navigation. The application needs an additional economic-archetype layer because companies sharing a sector can require very different valuation logic.",
                styles["body"],
            ),
            p("PSE directory counts", styles["h2"]),
            report_table(
                [["PSE group", "Companies", "Share of universe"]]
                + [
                    [sector, count, f"{count / len(companies):.1%}"]
                    for sector, count in sector_counts.most_common()
                ],
                [85 * mm, 38 * mm, 41 * mm],
                styles,
            ),
            p("First-pass routing buckets (rule-based, not yet company-approved)", styles["h2"]),
            report_table(
                [["Economic archetype", "Companies", "Normal valuation route"]]
                + [
                    [
                        animal,
                        count,
                        {
                            "Bank": "Residual income / justified P/B",
                            "Non-bank financial": "Subclass-specific; no universal model",
                            "Holding company": "SOTP",
                            "Property developer / asset owner": "RNAV",
                            "REIT": "NAV / DDM / P-AFFO",
                            "Consumer / food": "FCFF DCF / operating multiples",
                            "Consumer / retail": "FCFF DCF / operating multiples",
                            "Utility / power / concession": "Regulated, project, or concession DCF",
                            "Manufacturing / construction": "FCFF or project DCF / EV/EBITDA",
                            "Telecom / digital": "FCFF DCF / EV/EBITDA",
                            "Transport / logistics": "Asset or concession DCF / EV multiples",
                            "Gaming / media / leisure": "License/property DCF / EV/EBITDA",
                            "Education / other services": "FCFF DCF / P/E",
                            "Resource extraction": "Finite-life or risked asset NAV",
                            "SME - route by underlying business": "Underlying business model",
                            "ETF": "NAV per unit",
                            "Hybrid resource + power": "Mine NAV + power DCF (SOTP)",
                            "Holding / portfolio": "SOTP / look-through NAV",
                            "Resource-related special": "Manual route; risked NAV or SOTP",
                            "Fuel refining / distribution": "FCFF DCF / mid-cycle EV multiples",
                            "Pass-through security": "Claim mapping / look-through NAV",
                            "Manual property / wrapper": "Manual route before any headline",
                        }.get(animal, "Needs classification"),
                    ]
                    for animal, count in animal_counts.most_common()
                ],
                [67 * mm, 25 * mm, 72 * mm],
                styles,
                tiny=True,
            ),
            PageBreak(),
        ]
    )

    story.extend(
        [
            p("How the anchors were selected", styles["h1"]),
            p(
                "Selection used a gate-and-coverage approach rather than an arbitrary score. Current index membership is an objective signal of market relevance, but it is not sufficient by itself.",
                styles["body"],
            ),
            report_table(
                [
                    ["Gate", "Question", "Why it matters"],
                    ["Economic coverage", "Does the company test a distinct cash-flow, balance-sheet, asset-life, or regulatory pattern?", "Prevents 15 companies from all testing the same generic DCF."],
                    ["Market relevance", "Is it in the PSEi, MidCap, DivY, or a sector index - or is there a documented special reason?", "Favors names users are more likely to research and with better public evidence."],
                    ["Model clarity", "Is it a useful pure-play or a deliberately chosen complex case?", "Pure plays teach the template; complex cases test routing and SOTP."],
                    ["Source readiness", "Can filings and key operating inputs be sourced and dated?", "A valuation without a source trail is not publication-ready."],
                    ["No performance bias", "Was the company chosen independently of recent share-price returns?", "This is coverage design, not stock picking."],
                ],
                [34 * mm, 62 * mm, 68 * mm],
                styles,
            ),
            p("Why index membership is only a signal", styles["h2"]),
            bullet("The PSEi represents 30 of the largest and most active stocks, so it is a strong user-relevance starting point.", styles),
            bullet("MidCap, DivY, and sector indices add representative companies missing from the PSEi.", styles),
            bullet("A model anchor can still be included without index membership when it fills a critical economic gap; AP is the deliberate example.", styles),
            p("What was not done", styles["h2"]),
            box(
                "This report maps all 282 names and researches the starter universe. It is not a full fundamental valuation or investment recommendation on each of the 282 companies.",
                styles,
                "SCOPE LIMIT",
                LIGHT_AMBER,
                AMBER,
            ),
            PageBreak(),
        ]
    )

    story.extend(
        [
            p("Wave 1: 15 golden cases", styles["h1"]),
            p(
                "Wave 1 should be built and reviewed one model family at a time. Each company is an anchor for a reusable template or a known exception.",
                styles["body"],
            ),
            report_table(
                shortlist_rows(WAVE_1, companies_by_symbol, "Wave 1"),
                [12 * mm, 30 * mm, 27 * mm, 35 * mm, 40 * mm, 30 * mm],
                styles,
                tiny=True,
            ),
            PageBreak(),
        ]
    )

    story.extend(
        [
            p("Wave 2: 21 template variants", styles["h1"]),
            p(
                "Wave 2 is not filler. It exists to break the first template: another bank, another holdco, a different REIT, a lease-heavy airline, a water concession, a single mine, and an exploration asset.",
                styles["body"],
            ),
            report_table(
                shortlist_rows(WAVE_2, companies_by_symbol, "Wave 2"),
                [12 * mm, 30 * mm, 27 * mm, 35 * mm, 40 * mm, 30 * mm],
                styles,
                tiny=True,
            ),
            PageBreak(),
        ]
    )

    model_rows = [
        ["Animal", "Primary model", "Allowed cross-checks", "Critical inputs", "Do not do"],
        ["Standard operating company", "FCFF DCF", "EV/EBITDA; P/E", "Revenue, margins, tax, capex, working capital, WACC", "Do not use one-year earnings blindly."],
        ["Bank", "Residual income", "Justified P/B; sustainable DDM", "Book equity, ROE, credit cost, capital ratios, cost of equity", "Do not use enterprise-value DCF."],
        ["Holding company", "SOTP", "Look-through P/E; NAV", "Each subsidiary, parent debt/cash, overhead, NCI, tax leakage", "Do not value the parent as one blended business."],
        ["Property developer", "RNAV", "P/NAV; P/B; P/E", "Land/appraisals, project costs, JVs, taxes, debt", "Do not treat old book land as current fair value."],
        ["REIT", "NAV / DDM", "P/AFFO; premium/discount", "Asset values, rent, occupancy, WALE, debt, sponsor leases", "Do not use developer RNAV assumptions unchanged."],
        ["Utility / concession", "Contract or regulated DCF", "EV/EBITDA; dividend capacity", "Tariffs, concession/PPA life, pass-throughs, capex, regulatory lag", "Do not force a perpetual value past contract life."],
        ["Mining / oil", "Finite-life or risked NAV", "EV/reserves; normalized EV/EBITDA", "Reserves, production, prices, costs, capex, tax, closure, permits", "Do not assume reserves last forever."],
        ["ETF", "NAV per unit", "Premium/discount; tracking error", "Holdings, prices, cash, liabilities, units, fees", "Do not value the ETF like an operating company."],
    ]
    story.extend(
        [
            p("Model-routing rules", styles["h1"]),
            p(
                "The application should select one primary method from the company's economics. Cross-checks remain visible but separate. Diagnostics may educate the user but must not look like competing headline values.",
                styles["body"],
            ),
            report_table(
                model_rows,
                [30 * mm, 30 * mm, 31 * mm, 47 * mm, 36 * mm],
                styles,
                tiny=True,
            ),
            Spacer(1, 7 * mm),
            box(
                "Primary model = answer machine. Cross-check = second ruler. Diagnostic = warning light. Do not average all three.",
                styles,
                "CAVEMAN SUMMARY",
                LIGHT_TEAL,
                TEAL,
            ),
            PageBreak(),
        ]
    )

    story.extend(
        [
            p("Special cases the app must respect", styles["h1"]),
            p("SCC: integrated mine plus power", styles["h2"]),
            bullet("Coal segment: finite-life mine NAV using reserve depletion, production, coal prices, costs, capex, tax, and rehabilitation.", styles),
            bullet("Power segment: plant-level or segment DCF based on capacity, dispatch, tariffs, fuel, capex, and remaining asset life.", styles),
            bullet("Equity bridge: add cash and non-operating assets; subtract debt, leases, closure obligations, preferred claims, and NCI.", styles),
            p("Property: developer is not REIT", styles["h2"]),
            bullet("ALI, SMPH, and RLC require RNAV with development costs, land valuation, JVs, taxes, and debt.", styles),
            bullet("AREIT, RCR, and CREIT require income-asset NAV, lease quality, occupancy, debt, and distribution capacity.", styles),
            p("Utilities: perpetual growth is not always allowed", styles["h2"]),
            bullet("MER, MWC, ICT, and some power assets depend on franchises, concessions, tariffs, PPAs, or permits.", styles),
            bullet("The forecast and terminal treatment must not extend past a legal or economic life without a defensible renewal assumption.", styles),
            p("Other Financial Institutions: not one animal", styles["h2"]),
            bullet("The 14-company group mixes exchanges, brokers, insurers, remittance, investment vehicles, and holding-like structures.", styles),
            bullet("Start with PSE as market infrastructure. Add insurer and broker templates only after their distinct accounting and KPIs are defined.", styles),
            PageBreak(),
        ]
    )

    story.extend(
        [
            p("Coverage and refresh operating model", styles["h1"]),
            p(
                "The scalable solution is not to re-research 282 companies manually every quarter. It is to maintain a controlled source pipeline and reserve human attention for exceptions and valuation-critical assumptions.",
                styles["body"],
            ),
            report_table(
                [
                    ["Cadence", "Automate", "Human review"],
                    ["Event-driven", "Fetch PSE EDGE disclosures; detect capital raises, acquisitions, suspensions, dividends, reserve/appraisal updates.", "Decide whether the event changes model routing, forecast, claims, or publication status."],
                    ["Quarterly", "Import standardized line items; calculate standalone-quarter and TTM views; reconcile units and prior filings.", "Review unusual margins, capex, working capital, debt, and source conflicts."],
                    ["Annual", "Refresh three-year history, peer inputs, source dates, and model-readiness checks.", "Re-underwrite WACC, terminal assumptions, asset lives, appraisals, reserves, and sector-specific drivers."],
                    ["Before publication", "Run golden-case tests, unit checks, bridge checks, and completeness gates.", "Approve inputs and method; sign off on the headline or withhold it."],
                ],
                [26 * mm, 72 * mm, 66 * mm],
                styles,
            ),
            p("Minimum app fields", styles["h2"]),
            report_table(
                [
                    ["Field", "Purpose"],
                    ["archetype_id", "Economic model route independent of the PSE label."],
                    ["primary_model", "The only method eligible to produce the headline value."],
                    ["allowed_cross_checks", "Secondary methods that may challenge but never replace or blend automatically."],
                    ["required_inputs", "Sector- and company-specific data checklist."],
                    ["source_id / page / period / units", "Audit trail for every valuation-critical input."],
                    ["data_completeness", "Shows whether optional history exists and whether required inputs are present."],
                    ["publication_status", "draft, review, blocked, or approved."],
                    ["reviewer / reviewed_at", "Human accountability and version control."],
                ],
                [53 * mm, 111 * mm],
                styles,
            ),
            PageBreak(),
        ]
    )

    story.extend(
        [
            p("What to defer initially", styles["h1"]),
            p(
                "Deferral is a quality decision, not a negative opinion on the company. These names remain searchable and can graduate when their model and evidence are ready.",
                styles["body"],
            ),
            report_table(
                [
                    ["Deferred cluster", "Why defer", "Promotion trigger"],
                    ["Most SME-board names", "SME is a board, not an economic model; smaller firms may have thinner history and disclosure.", "Route by underlying business and pass the same source gates."],
                    ["Heterogeneous non-bank financials", "Insurers, brokers, remittance, exchanges, and investment vehicles do not share one formula.", "Build subclass-specific accounting and KPI rules."],
                    ["Early-stage exploration", "Value depends on permits, geological probability, funding, and undeveloped resources.", "Risked NAV inputs become sourced and reviewable."],
                    ["Small property names without dependable appraisals", "RNAV can become invented precision without current asset values and development commitments.", "Current independent appraisals and debt/JV schedules available."],
                    ["Late or missing filers", "Stale data can make a correct formula produce a false valuation.", "Required reports filed, reconciled, and approved."],
                    ["Shell-like or changing businesses", "PSE label may not describe the current revenue engine.", "Revenue mix and operating perimeter re-underwritten."],
                ],
                [46 * mm, 67 * mm, 51 * mm],
                styles,
            ),
            p("A useful refusal state", styles["h2"]),
            box(
                "We know the company. We do not yet know enough to value it responsibly.",
                styles,
                "GOOD PRODUCT LANGUAGE",
                LIGHT_BLUE,
                BLUE,
            ),
            PageBreak(),
        ]
    )

    story.extend(
        [
            p("Independent review and challenge", styles["h1"]),
            p(
                "A separate reviewer agent independently examined the universe design, model-template logic, and shortlist risks while the primary research was being prepared.",
                styles["body"],
            ),
        ]
    )
    for finding in REVIEWER_FINDINGS:
        story.append(bullet(finding, styles))
    story.extend(
        [
            p("Resulting changes to the recommendation", styles["h2"]),
            bullet("Wave 1 was tightened from 18 to 15 names and now includes DNL, CEB, and OGP so manufacturing, airline, and single-mine engines are tested immediately.", styles),
            bullet("The shortlist is explicitly framed as a coverage universe, not a stock-picking list.", styles),
            bullet("Other Financial Institutions is isolated rather than assigned a false universal formula.", styles),
            bullet("Regulated utilities, concessions, airlines, and resources receive finite-life or contract-aware models.", styles),
            bullet("Publication remains blocked until source and human-review gates pass, even when a calculation is available.", styles),
            PageBreak(),
        ]
    )

    story.extend(
        [
            p("Source register and limitations", styles["h1"]),
            p(
                "Primary PSE sources control sector taxonomy, index signals, filing cadence, and company descriptions. The application's local directory controls the 282-name perimeter for this report.",
                styles["body"],
            ),
        ]
    )
    source_rows = [["Source", "Location", "Use"]]
    source_rows.extend(SOURCES)
    story.append(
        report_table(
            source_rows,
            [39 * mm, 66 * mm, 59 * mm],
            styles,
            tiny=True,
        )
    )
    story.extend(
        [
            p("Limitations", styles["h2"]),
            bullet("The 282 names were exhaustively mapped by PSE label and a preliminary routing rule; they were not each fully valued or company-approved.", styles),
            bullet("Index membership and filing status change. Refresh them before production deployment.", styles),
            bullet("The shortlist is designed for model coverage and user relevance, not expected investment return.", styles),
            bullet("Every company still requires company-specific review before a headline valuation is approved.", styles),
            PageBreak(),
        ]
    )

    story.extend(
        [
            p("Appendix: all 282 companies", styles["h1"]),
            p(
                "Coverage status shows the recommended rollout. The normalized animal is a first routing label; it must be confirmed against the company's actual revenue and asset mix before valuation.",
                styles["body"],
            ),
        ]
    )
    appendix_rows = [["Ticker", "Company", "PSE sector / subsector", "Normalized animal", "Status"]]
    for row in sorted(rows, key=lambda item: (item["pse_sector"], item["pse_subsector"], item["symbol"])):
        appendix_rows.append(
            [
                row["symbol"],
                row["company"],
                f'{row["pse_sector"]} / {row["pse_subsector"]}',
                row["normalized_archetype"],
                row["coverage_wave"],
            ]
        )
    story.append(
        report_table(
            appendix_rows,
            [13 * mm, 54 * mm, 46 * mm, 43 * mm, 18 * mm],
            styles,
            tiny=True,
        )
    )

    doc.build(story, onFirstPage=page_decor, onLaterPages=page_decor)

    manifest = {
        "manifest_version": "1.0",
        "skill": "public-equity-coverage-universe (Investment Banking evidence discipline; Public Markets route)",
        "artifact_mode": "native_document",
        "output_dir": str(PDF_PATH.parent),
        "first_read": {
            "path": str(PDF_PATH),
            "role": "primary human deliverable",
            "why": "Open this first for the recommended 15-company launch wave, 36-company starter universe, model routing, and rollout plan.",
        },
        "primary_human_deliverable": str(PDF_PATH),
        "human_deliverables": [
            {
                "path": str(PDF_PATH),
                "role": "human_deliverable",
                "artifact_type": "pdf",
                "description": "Coverage blueprint and independent-review synthesis.",
                "user_visible_default": True,
                "contains_new_analysis": True,
            }
        ],
        "companion_deliverables": [],
        "support_artifacts": [
            {
                "path": str(CSV_PATH),
                "role": "support_artifact",
                "artifact_type": "csv",
                "description": "All 282 listings mapped to normalized archetypes and rollout status.",
                "user_visible_default": False,
                "contains_new_analysis": True,
                "support_reason": "App import and audit support.",
                "user_requested_machine_readable": False,
            }
        ],
        "agent_artifacts": [
            {
                "path": str(MANIFEST_PATH),
                "role": "agent_artifact",
                "artifact_type": "json",
                "description": "Artifact hierarchy and completion status.",
                "user_visible_default": False,
                "contains_new_analysis": False,
            }
        ],
        "support_artifacts_user_visible_default": False,
        "blocked_or_partial_status": {
            "status": "complete",
            "reason": "",
            "missing_inputs": [],
        },
        "final_response_guidance": {
            "lead_with": "primary_human_deliverable",
            "mention_support_artifacts": "only_briefly_unless_requested",
        },
        "discipline_note": "Use the PDF as the main output; the CSV is for audit and future app import.",
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2))

    print(PDF_PATH)
    print(CSV_PATH)
    print(MANIFEST_PATH)


if __name__ == "__main__":
    create_report()
