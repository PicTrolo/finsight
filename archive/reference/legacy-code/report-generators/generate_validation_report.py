#!/usr/bin/env python3
"""Generate the reader-facing Philippine valuation validation report."""

from __future__ import annotations

import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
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
RESULTS = ROOT / "output/validation/valuation_validation_results.json"
OUTPUT = ROOT / "output/pdf/Philippine_Equity_Valuation_Validation_Report.pdf"
MANIFEST = ROOT / "output/validation/artifact_manifest.json"

NAVY = colors.HexColor("#132238")
BLUE = colors.HexColor("#2457A6")
TEAL = colors.HexColor("#087E8B")
GREEN = colors.HexColor("#2E7D5B")
AMBER = colors.HexColor("#B7791F")
RED = colors.HexColor("#B42318")
INK = colors.HexColor("#202936")
MUTED = colors.HexColor("#667085")
PALE = colors.HexColor("#F3F6FA")
LINE = colors.HexColor("#D7DEE8")
WHITE = colors.white


def para(text: str, style: ParagraphStyle) -> Paragraph:
    return Paragraph(text, style)


def status_box(label: str, value: str, color: colors.Color, styles) -> Table:
    table = Table(
        [
            [para(label.upper(), styles["eyebrow"])],
            [para(value, styles["status"])],
        ],
        colWidths=[75 * mm],
    )
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), PALE),
                ("BOX", (0, 0), (-1, -1), 0.7, color),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    return table


def bullet(text: str, styles, color=INK) -> Paragraph:
    style = ParagraphStyle(
        "bullet-local",
        parent=styles["body"],
        leftIndent=12,
        firstLineIndent=-8,
        textColor=color,
        spaceAfter=6,
    )
    return para(f"&#8226;&nbsp;&nbsp;{text}", style)


def make_styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "title",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=28,
            leading=32,
            textColor=NAVY,
            alignment=TA_LEFT,
            spaceAfter=12,
        ),
        "subtitle": ParagraphStyle(
            "subtitle",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=12,
            leading=18,
            textColor=MUTED,
            spaceAfter=10,
        ),
        "h1": ParagraphStyle(
            "h1",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=20,
            leading=24,
            textColor=NAVY,
            spaceAfter=12,
        ),
        "h2": ParagraphStyle(
            "h2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=13,
            leading=17,
            textColor=BLUE,
            spaceBefore=10,
            spaceAfter=7,
        ),
        "body": ParagraphStyle(
            "body",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=9.2,
            leading=13.5,
            textColor=INK,
            spaceAfter=7,
        ),
        "small": ParagraphStyle(
            "small",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=7.4,
            leading=10.2,
            textColor=MUTED,
        ),
        "eyebrow": ParagraphStyle(
            "eyebrow",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=6.8,
            leading=9,
            textColor=MUTED,
            letterSpacing=0.8,
        ),
        "status": ParagraphStyle(
            "status",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=15,
            textColor=NAVY,
        ),
        "callout": ParagraphStyle(
            "callout",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=10,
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
            fontSize=6.9,
            leading=9.2,
            textColor=INK,
        ),
    }


def page_decor(canvas, doc):
    canvas.saveState()
    width, height = A4
    canvas.setFillColor(NAVY)
    canvas.rect(0, height - 16 * mm, width, 16 * mm, fill=1, stroke=0)
    canvas.setFont("Helvetica-Bold", 8)
    canvas.setFillColor(WHITE)
    canvas.drawString(18 * mm, height - 10 * mm, "PHILIPPINE EQUITY VALUATION - VALIDATION REPORT")
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(MUTED)
    canvas.drawString(18 * mm, 11 * mm, "Internal QA - human independent-review sign-off pending")
    canvas.drawRightString(width - 18 * mm, 11 * mm, f"Page {doc.page}")
    canvas.setStrokeColor(LINE)
    canvas.line(18 * mm, 15 * mm, width - 18 * mm, 15 * mm)
    canvas.restoreState()


def report_table(rows, widths, styles, header=True, alignments=None):
    data = []
    for row_index, row in enumerate(rows):
        style = styles["table_header"] if header and row_index == 0 else styles["table_cell"]
        data.append([para(str(cell), style) for cell in row])
    table = Table(data, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY if header else PALE),
        ("GRID", (0, 0), (-1, -1), 0.35, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    for row_index in range(1 if header else 0, len(data)):
        if row_index % 2 == 0:
            commands.append(("BACKGROUND", (0, row_index), (-1, row_index), PALE))
    if alignments:
        for column, alignment in enumerate(alignments):
            commands.append(("ALIGN", (column, 1), (column, -1), alignment))
    table.setStyle(TableStyle(commands))
    return table


def build_story(results: dict, styles) -> list:
    story = [Spacer(1, 16 * mm)]
    story.extend(
        [
            para("Validation and Remediation Report", styles["title"]),
            para(
                "Philippine Equity Valuation Application<br/>"
                "Methodology-to-code review, golden cases, and reviewer-control reset",
                styles["subtitle"],
            ),
            Spacer(1, 8 * mm),
            Table(
                [
                    [
                        status_box("Automated checks", "11 / 11 passed", GREEN, styles),
                        status_box("Human review", "Pending", AMBER, styles),
                    ],
                    [
                        status_box("App use", "Internal QA only", BLUE, styles),
                        status_box("Public reliance", "Not ready", RED, styles),
                    ],
                ],
                colWidths=[82 * mm, 82 * mm],
                hAlign="LEFT",
            ),
            Spacer(1, 9 * mm),
            para(
                "Bottom line: the repaired calculation engine is mathematically coherent for the "
                "implemented DCF, DDM, WACC, and multiples controls. The live app no longer averages "
                "incompatible methods. It still should not be used for external or investment-decision "
                "reliance until source tie-outs, missing sector-specific models, and named reviewer "
                "sign-off are complete.",
                styles["callout"],
            ),
            Spacer(1, 9 * mm),
            para("What this report means", styles["h2"]),
            bullet(
                "Automated validation means the listed formulas and code controls reproduced their expected results.",
                styles,
            ),
            bullet(
                "It does not mean the company forecasts, normalized cash flows, peer sets, or market inputs were independently audited.",
                styles,
            ),
            bullet(
                "The original methodology PDF remains a design document. This report records which controls now exist in code and which items remain open.",
                styles,
            ),
            Spacer(1, 6 * mm),
            para(
                f"Methodology version: {results['methodology_version']}<br/>"
                f"Generated: {results['generated_at']}<br/>"
                "Control file: output/validation/valuation_validation_results.json",
                styles["small"],
            ),
            PageBreak(),
        ]
    )

    story.extend(
        [
            para("1. Remediation completed", styles["h1"]),
            para(
                "The changes below address the highest-risk gaps found in the methodology-to-code review.",
                styles["body"],
            ),
        ]
    )
    completed_rows = [
        ["Area", "Before", "Now"],
        [
            "Model selection",
            "DCF, Graham, P/E, and DDM were automatically weighted into one value.",
            "One primary method is selected by business type. Cross-checks remain separate. No blended output exists.",
        ],
        [
            "Sector routing",
            "Every industrial name could publish the same generic mix.",
            "SCC is blocked pending finite-life mining NAV. PERC is blocked pending asset-level SOTP.",
        ],
        [
            "FCFF discount rate",
            "Firm cash flow could fall back to CAPM cost of equity.",
            "Firm-level DCF requires explicit WACC or a complete WACC build. FCFE retains cost of equity.",
        ],
        [
            "Country risk",
            "Local government yield was labeled risk-free; one PH ERP was beta-scaled.",
            "Local yield, sovereign spread, default-free proxy, mature ERP, and PH CRP are separate fields.",
        ],
        [
            "Terminal value",
            "Rate-growth gaps were silently floored.",
            "Sub-3-point gaps are blocked. Terminal value above 75% triggers review.",
        ],
        [
            "Equity bridge",
            "Only cash and debt were explicit.",
            "Preferred stock and non-controlling interest are explicit bridge inputs.",
        ],
        [
            "Multiples",
            "One peer was enough; invalid target denominators could pass.",
            "At least four valid peers are required and target denominators must be positive.",
        ],
        [
            "Output language",
            "Outputs used buy/sell and under/overvalued labels.",
            "Labels only describe price relative to the model or margin-of-safety threshold.",
        ],
    ]
    story.extend(
        [
            report_table(completed_rows, [30 * mm, 63 * mm, 72 * mm], styles),
            Spacer(1, 6 * mm),
            para("Readiness result", styles["h2"]),
            bullet("Audit pack status: complete for this remediation scope.", styles),
            bullet("Calculation integrity: passed for the automated golden cases listed in Section 2.", styles),
            bullet("Decision readiness: not ready for public or investment-decision reliance.", styles, RED),
            PageBreak(),
        ]
    )

    story.extend(
        [
            para("2. Golden-case evidence", styles["h1"]),
            para(
                "Expected values were calculated independently in Wolfram Language, then compared with the repaired Python engine. "
                "The frontend has a separate 10-test control suite and a successful production build.",
                styles["body"],
            ),
        ]
    )
    golden_rows = [["ID", "Test", "Expected", "Actual", "Result"]]
    for check in results["checks"]:
        expected = check["expected"]
        actual = check["actual"]
        if isinstance(expected, float):
            expected = f"{expected:.10f}".rstrip("0").rstrip(".")
        if isinstance(actual, float):
            actual = f"{actual:.10f}".rstrip("0").rstrip(".")
        golden_rows.append(
            [
                check["check_id"],
                check["description"],
                expected,
                actual,
                "PASS" if check["passed"] else "FAIL",
            ]
        )
    story.extend(
        [
            report_table(
                golden_rows,
                [27 * mm, 66 * mm, 27 * mm, 27 * mm, 18 * mm],
                styles,
                alignments=["LEFT", "LEFT", "RIGHT", "RIGHT", "CENTER"],
            ),
            Spacer(1, 6 * mm),
            para("Independent numerical anchors", styles["h2"]),
            bullet("Three-year FCFF enterprise value: 1,431.8181818182.", styles),
            bullet("Five-year flat FCFF enterprise value at 10% / 3%: 1,292.7200522993.", styles),
            bullet("PV terminal value share in that five-year case: 70.6758879259%.", styles),
            bullet("50/50 capital structure WACC at Re 12%, Rd 6%, tax 25%: 8.25%.", styles),
            bullet("Gordon DDM for D0 1.68, g 4%, r 10%: 29.12.", styles),
            PageBreak(),
        ]
    )

    story.extend(
        [
            para("3. Publication control matrix", styles["h1"]),
            para(
                "A model can calculate without being publishable. The app now keeps those states separate.",
                styles["body"],
            ),
        ]
    )
    control_rows = [
        ["Control", "Pass condition", "Failure behavior"],
        ["Cash-flow identity", "FCFF or FCFE is explicit.", "Block valuation."],
        ["Discount-rate identity", "FCFF uses WACC; FCFE uses cost of equity.", "Block valuation."],
        ["Terminal spread", "Discount rate minus growth is at least 3 points.", "Block valuation."],
        ["Terminal growth", "Perpetual growth is no more than 4% unless approved.", "Block valuation."],
        ["Terminal concentration", "PV terminal share is no more than 75%.", "Allow internal review with warning."],
        ["Peer set", "At least four valid, comparable peers.", "Block multiples output."],
        ["Target denominator", "EPS, BVPS, or EBITDA is positive.", "Block affected multiple."],
        ["Method fit", "Primary method matches business economics.", "Withhold headline until required model exists."],
        ["Source tie-out", "Inputs retain source, as-of date, and evidence label.", "Internal-only status until reviewed."],
        ["Reviewer sign-off", "Named preparer and independent reviewer approve the run.", "No external or decision-grade reliance."],
    ]
    story.extend(
        [
            report_table(control_rows, [39 * mm, 64 * mm, 62 * mm], styles),
            Spacer(1, 8 * mm),
            para("Current company routing", styles["h2"]),
            report_table(
                [
                    ["Company", "Primary method", "Current status", "Separate cross-checks"],
                    ["AP", "FCFF DCF", "Preliminary - source and bridge tie-out pending", "Multiples, DDM"],
                    ["ACR", "FCFF DCF", "Preliminary - source and bridge tie-out pending", "Multiples"],
                    ["SCC", "Finite-life mining NAV", "Blocked - model not implemented", "DCF, multiples diagnostics"],
                    ["PERC", "Asset-level SOTP", "Blocked - model not implemented", "DCF, multiples diagnostics"],
                ],
                [24 * mm, 40 * mm, 68 * mm, 33 * mm],
                styles,
            ),
            PageBreak(),
        ]
    )

    story.extend(
        [
            para("4. Open issues and remediation sequence", styles["h1"]),
            para(
                "These items are intentionally not marked complete. They require additional model construction, source work, or human judgment.",
                styles["body"],
            ),
        ]
    )
    open_rows = [["Severity", "Open item", "Owner"]]
    for item in results["open_items"]:
        open_rows.append([item["severity"].upper(), item["item"], item["owner"]])
    story.extend(
        [
            report_table(open_rows, [24 * mm, 106 * mm, 35 * mm], styles),
            Spacer(1, 8 * mm),
            para("Recommended sequence", styles["h2"]),
            bullet("1. Build filing-tied FCFF schedules and complete every material equity-bridge claim.", styles),
            bullet("2. Build SCC finite-life NAV and PERC asset-level SOTP before restoring headline values.", styles),
            bullet("3. Replace single benchmark P/E inputs with dated, same-subsector peer ledgers.", styles),
            bullet("4. Run base, downside, and upside cases with explicit economic narratives.", styles),
            bullet("5. Obtain independent reviewer sign-off, record exceptions, and freeze a versioned release.", styles),
            Spacer(1, 7 * mm),
            para("What remains deliberately unavailable", styles["h2"]),
            bullet("No automatic blended intrinsic value.", styles),
            bullet("No buy, sell, undervalued, or overvalued conclusion from a model-price comparison.", styles),
            bullet("No published value for a company whose required primary method is missing.", styles),
            PageBreak(),
        ]
    )

    story.extend(
        [
            para("5. Reviewer protocol", styles["h1"]),
            para(
                "The previous use of the word validated was not supported by a named reviewer file. "
                "This protocol establishes the minimum evidence needed before a future release can use that word.",
                styles["body"],
            ),
        ]
    )
    protocol_rows = [
        ["Stage", "Required evidence", "Owner"],
        ["Prepare", "Versioned source files, input ledger, formulas, model routing, and change log.", "Model preparer"],
        ["Recalculate", "Golden cases, scenario ordering, edge cases, and full build/test logs.", "Model preparer"],
        ["Tie out", "Material inputs traced to source page/table with date and evidence label.", "Independent reviewer"],
        ["Challenge", "Method fit, discount rate, terminal assumptions, bridge completeness, and peer selection.", "Independent reviewer"],
        ["Resolve", "Every high/critical exception closed or explicitly accepted by an accountable owner.", "Model owner"],
        ["Approve", "Named sign-off, date, version, reliance boundary, and release decision.", "Model owner + reviewer"],
    ]
    story.extend(
        [
            report_table(protocol_rows, [24 * mm, 107 * mm, 34 * mm], styles),
            Spacer(1, 10 * mm),
            KeepTogether(
                [
                    para("Sign-off record - intentionally blank", styles["h2"]),
                    report_table(
                        [
                            ["Role", "Name", "Date", "Decision / exceptions"],
                            ["Model preparer", "", "", ""],
                            ["Independent reviewer", "", "", ""],
                            ["Model owner", "", "", ""],
                        ],
                        [38 * mm, 42 * mm, 30 * mm, 55 * mm],
                        styles,
                    ),
                ]
            ),
            Spacer(1, 8 * mm),
            para(
                "Until this table is completed against a versioned release, the correct status is: "
                "<b>automated validation passed; human independent review pending.</b>",
                styles["callout"],
            ),
            PageBreak(),
        ]
    )

    story.extend(
        [
            para("6. Scope, evidence, and limitations", styles["h1"]),
            para("Files reviewed or changed", styles["h2"]),
            bullet("Original methodology: output/pdf/Philippine_Equity_Valuation_Methodology.pdf", styles),
            bullet("Live research engine and valuation page under frontend/src/research.", styles),
            bullet("Backend valuation engines, API schemas/routes, market assumptions, and database seed/schema.", styles),
            bullet("Frontend Node control tests and dependency-free Python validation runner.", styles),
            para("Evidence sources", styles["h2"]),
            bullet("Wolfram Language evaluator for independent numerical golden cases.", styles),
            bullet("Damodaran country risk dataset for the dated fallback decomposition used in code.", styles),
            bullet("Bureau of the Treasury auction result retained as a local government-yield source in the UI.", styles),
            bullet("Company filings referenced by the app remain the controlling source for reported historical values.", styles),
            para("Limitations", styles["h2"]),
            bullet("Pytest and FastAPI are not installed in the available runtime, so the full API test suite was not executed here.", styles),
            bullet("The backend modules compiled successfully; pure valuation functions were exercised by the standalone runner.", styles),
            bullet("The app production build and 10 frontend tests passed.", styles),
            bullet("No live market-data refresh, native Excel recalculation, or external audit opinion was performed.", styles),
            Spacer(1, 9 * mm),
            para(
                "Conclusion: the core implementation is materially safer and the automated checks are reproducible. "
                "The app is ready for internal QA with caveats, but not ready for external circulation or investment-decision reliance.",
                styles["callout"],
            ),
        ]
    )
    return story


def write_manifest() -> None:
    manifest = {
        "manifest_version": "1.0",
        "skill": "model-audit-tieout",
        "artifact_mode": "native_document",
        "output_dir": str(ROOT / "output"),
        "first_read": {
            "path": str(OUTPUT),
            "role": "primary human deliverable",
            "why": "Open this first for the remediation status, evidence, open issues, and reviewer protocol.",
        },
        "primary_human_deliverable": str(OUTPUT),
        "human_deliverables": [
            {
                "path": str(OUTPUT),
                "role": "human_deliverable",
                "artifact_type": "pdf",
                "description": "Reader-facing validation and remediation report.",
                "user_visible_default": True,
                "contains_new_analysis": True,
            }
        ],
        "companion_deliverables": [],
        "support_artifacts": [
            {
                "path": str(RESULTS),
                "role": "support_artifact",
                "artifact_type": "json",
                "description": "Machine-readable golden-case and control results.",
                "user_visible_default": False,
                "contains_new_analysis": False,
                "support_reason": "Reproducibility and future CI integration.",
                "user_requested_machine_readable": False,
            }
        ],
        "agent_artifacts": [],
        "support_artifacts_user_visible_default": False,
        "blocked_or_partial_status": {
            "status": "partial",
            "reason": "Automated remediation is complete; human sign-off and two sector-specific models remain open.",
            "missing_inputs": [
                "Named independent reviewer sign-off",
                "SCC finite-life NAV inputs",
                "PERC asset-level SOTP inputs",
            ],
        },
        "final_response_guidance": {
            "lead_with": "primary_human_deliverable",
            "mention_support_artifacts": "only_briefly_unless_requested",
        },
        "discipline_note": "Use the PDF as the first read; JSON is audit support.",
        "transaction_workflow": "model_update",
        "lead_skill": "model-audit-tieout",
        "supporting_skills": ["pdf", "wolfram", "github"],
        "routing_confidence": "high",
        "handoff_contracts_used": [],
        "routing_reason": "The user requested direct remediation of an audited valuation application and its validation process.",
    }
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n")


def main() -> None:
    results = json.loads(RESULTS.read_text())
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    styles = make_styles()
    doc = BaseDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=23 * mm,
        bottomMargin=20 * mm,
        title="Philippine Equity Valuation Validation Report",
        author="Investing Application - automated QA",
        subject="Valuation methodology remediation and validation evidence",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="normal")
    doc.addPageTemplates([PageTemplate(id="report", frames=[frame], onPage=page_decor)])
    doc.build(build_story(results, styles))
    write_manifest()
    print(OUTPUT)


if __name__ == "__main__":
    main()
