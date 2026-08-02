#!/usr/bin/env python3
"""Run dependency-free valuation golden cases and governance controls.

This runner is intentionally separate from pytest so it can execute in a clean
environment. Expected numerical values were independently calculated with the
Wolfram Language evaluator on 2026-07-26.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.valuation.assumptions import PH, cost_of_equity, wacc  # noqa: E402
from app.valuation.dcf import dcf_valuation  # noqa: E402
from app.valuation.ddm import ddm_valuation  # noqa: E402
from app.valuation.multiples import multiples_valuation  # noqa: E402


def close(actual: float, expected: float, tolerance: float = 1e-9) -> bool:
    return math.isclose(actual, expected, rel_tol=0.0, abs_tol=tolerance)


def check_record(
    check_id: str,
    area: str,
    description: str,
    expected,
    actual,
    passed: bool,
    source: str,
) -> dict:
    return {
        "check_id": check_id,
        "area": area,
        "description": description,
        "expected": expected,
        "actual": actual,
        "passed": passed,
        "source": source,
    }


def run_checks() -> list[dict]:
    checks: list[dict] = []
    wolfram = "Wolfram Language evaluator, independent calculation, 2026-07-26"

    dcf_three_year = dcf_valuation(
        projected_fcf=[100.0, 110.0, 121.0],
        discount_rate=0.10,
        perpetual_growth_rate=0.02,
        shares_outstanding=1.0,
    )
    actual = dcf_three_year["detail"]["enterprise_value"]
    checks.append(
        check_record(
            "GOLDEN-DCF-001",
            "DCF",
            "Three-year FCFF enterprise value",
            1431.8181818181815,
            actual,
            close(actual, 1431.8181818181815),
            wolfram,
        )
    )

    dcf_five_year = dcf_valuation(
        projected_fcf=[100.0] * 5,
        discount_rate=0.10,
        perpetual_growth_rate=0.03,
        shares_outstanding=1.0,
    )
    actual_ev = dcf_five_year["detail"]["enterprise_value"]
    actual_tv_share = dcf_five_year["detail"]["terminal_value_share"]
    checks.extend(
        [
            check_record(
                "GOLDEN-DCF-002",
                "DCF",
                "Five-year flat FCFF enterprise value",
                1292.7200522993155,
                actual_ev,
                close(actual_ev, 1292.7200522993155),
                wolfram,
            ),
            check_record(
                "GOLDEN-DCF-003",
                "DCF",
                "Five-year terminal-value concentration",
                0.7067588792588225,
                actual_tv_share,
                close(actual_tv_share, 0.7067588792588225),
                wolfram,
            ),
        ]
    )

    actual_wacc = wacc(
        cost_of_equity=0.12,
        cost_of_debt=0.06,
        equity_value=100.0,
        debt_value=100.0,
        tax_rate=0.25,
    )
    checks.append(
        check_record(
            "GOLDEN-WACC-001",
            "Discount rate",
            "50/50 WACC with 25% tax rate",
            0.0825,
            actual_wacc,
            close(actual_wacc, 0.0825),
            wolfram,
        )
    )

    actual_ddm = ddm_valuation(
        last_dividend=1.68,
        growth_rate=0.04,
        discount_rate=0.10,
    )["intrinsic_value"]
    checks.append(
        check_record(
            "GOLDEN-DDM-001",
            "DDM",
            "Gordon value for D0=1.68, g=4%, r=10%",
            29.12,
            actual_ddm,
            close(actual_ddm, 29.12),
            wolfram,
        )
    )

    expected_coe = (
        PH.risk_free_rate + PH.equity_risk_premium + PH.country_risk_premium
    )
    actual_coe = cost_of_equity(1.0, PH, 1.0)
    checks.append(
        check_record(
            "FORMULA-COE-001",
            "Discount rate",
            "Country risk is exposure-scaled separately from beta",
            expected_coe,
            actual_coe,
            close(actual_coe, expected_coe),
            "backend/app/valuation/assumptions.py",
        )
    )

    spread_blocked = False
    try:
        dcf_valuation(
            projected_fcf=[100.0],
            discount_rate=0.055,
            perpetual_growth_rate=0.035,
            shares_outstanding=1.0,
        )
    except ValueError:
        spread_blocked = True
    checks.append(
        check_record(
            "CONTROL-SPREAD-001",
            "Terminal value",
            "Sub-3-point discount-rate/growth spread is blocked",
            True,
            spread_blocked,
            spread_blocked,
            "backend/app/valuation/common.py",
        )
    )

    peer_gate_blocked = False
    try:
        multiples_valuation(
            peers=[{"ticker": "ONE", "price": 10.0, "eps": 1.0}],
            target_eps=1.0,
        )
    except ValueError:
        peer_gate_blocked = True
    checks.append(
        check_record(
            "CONTROL-PEERS-001",
            "Multiples",
            "Fewer than four valid peers is blocked",
            True,
            peer_gate_blocked,
            peer_gate_blocked,
            "backend/app/valuation/multiples.py",
        )
    )

    engine_source = (ROOT / "frontend/src/research/engine.js").read_text()
    data_source = (ROOT / "frontend/src/research/data.js").read_text()
    router_source = (ROOT / "backend/app/routers/valuations.py").read_text()
    checks.extend(
        [
            check_record(
                "CONTROL-BLEND-001",
                "Model selection",
                "Live research engine has no blended valuation output",
                False,
                "blended:" in engine_source,
                "blended:" not in engine_source,
                "frontend/src/research/engine.js",
            ),
            check_record(
                "CONTROL-ROUTING-001",
                "Model selection",
                "Company data contains explicit primary/cross-check method policy",
                True,
                "modelPolicy" in data_source,
                "modelPolicy" in data_source,
                "frontend/src/research/data.js",
            ),
            check_record(
                "CONTROL-WACC-001",
                "Discount rate",
                "Firm-level DCF error path explicitly requires WACC",
                True,
                "Firm-level DCF needs an explicit WACC" in router_source,
                "Firm-level DCF needs an explicit WACC" in router_source,
                "backend/app/routers/valuations.py",
            ),
        ]
    )
    return checks


def build_report(checks: list[dict]) -> dict:
    passed = sum(1 for check in checks if check["passed"])
    return {
        "validation_version": "1.0",
        "methodology_version": "PH-EQV-2026.07-remediation-1",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "golden_case_authority": "Wolfram Language evaluator",
        "automated_validation_status": "pass" if passed == len(checks) else "fail",
        "human_reviewer_status": "pending",
        "reliance_boundary": (
            "Automated checks support internal QA only. Human model-owner and "
            "independent reviewer sign-off remain required before external or "
            "investment-decision reliance."
        ),
        "summary": {
            "total": len(checks),
            "passed": passed,
            "failed": len(checks) - passed,
        },
        "checks": checks,
        "open_items": [
            {
                "severity": "high",
                "item": "Implement finite-life mining NAV before publishing SCC headline value.",
                "owner": "valuation model owner",
            },
            {
                "severity": "high",
                "item": "Implement asset-level SOTP before publishing PERC headline value.",
                "owner": "valuation model owner",
            },
            {
                "severity": "high",
                "item": "Tie normalized FCFF and full enterprise-to-equity bridges to filings.",
                "owner": "analyst / reviewer",
            },
            {
                "severity": "medium",
                "item": "Refresh dated market assumptions and retain source snapshots per saved run.",
                "owner": "market data administrator",
            },
            {
                "severity": "medium",
                "item": "Complete named human reviewer sign-off and change log.",
                "owner": "independent reviewer",
            },
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "output/validation/valuation_validation_results.json",
    )
    args = parser.parse_args()

    checks = run_checks()
    report = build_report(checks)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")

    for check in checks:
        marker = "PASS" if check["passed"] else "FAIL"
        print(f"{marker} {check['check_id']}: {check['description']}")
    print(
        f"{report['summary']['passed']}/{report['summary']['total']} checks passed; "
        f"human reviewer status: {report['human_reviewer_status']}"
    )
    return 0 if report["automated_validation_status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
