from __future__ import annotations

import importlib.util
from pathlib import Path


ROOT = Path(__file__).parents[2]
SCRIPT = ROOT / "scripts" / "build_bdo_valuation_pipeline.py"


def _load_builder():
    spec = importlib.util.spec_from_file_location("build_bdo", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _private_result() -> dict:
    scenario = {
        "intrinsic_value": 150.0,
        "validation": {"status": "review", "warnings": ["review warning"]},
        "detail": {
            "book_value_per_share": 120.0,
            "current_roe": 0.14,
            "cost_of_equity": 0.11,
            "current_payout_ratio": 0.30,
            "terminal_roe": 0.125,
            "terminal_growth": 0.035,
            "ddm_cross_check": 149.0,
            "justified_pb_multiple": 1.2,
            "justified_pb_value": 144.0,
            "schedule": [{"reported_statement_amount": 9_876_543_210}],
        },
    }
    return {
        "financial_period": "Q2 2026 / TTM",
        "valuation_date": "2026-07-17",
        "normalized_inputs": {
            "as_of": "2026-06-30",
            "book_value_per_share": 120.0,
            "ttm_roe": 0.14,
            "current_payout_ratio": 0.30,
            "cet1_ratio": 0.138,
            "capital_adequacy_ratio": 0.149,
            "parent_equity": 9_876_543_210,
        },
        "assumptions": {
            "base_cost_of_equity": 0.11,
            "terminal_roe": 0.125,
            "terminal_growth": 0.035,
            "forecast_years": 5,
        },
        "scenarios": {"bear": scenario, "base": scenario, "bull": scenario},
        "source_map": {
            "parent_equity": {
                "filename": "/private/source/BDO.pdf",
                "raw_label": "Shareholders of the Parent Bank",
                "raw_text": "9,876,543,210",
            }
        },
        "warnings": ["review warning"],
    }


def test_bdo_public_artifact_is_allowlisted_and_keeps_derived_outputs():
    public = _load_builder().build_public_bdo_artifact(_private_result())
    serialized = repr(public)

    assert public["symbol"] == "BDO"
    assert public["valuation"]["bank"]["scenarios"]["base"]["intrinsic_value"] == 150.0
    assert public["valuation"]["modelPolicy"]["publicationState"] == "review_required"
    assert public["financials"]["period"] == "Q2 2026 / TTM"
    assert public["financialHistory"] == {"annual": [], "quarterly": []}
    for forbidden in (
        "source_map",
        "raw_label",
        "raw_text",
        "reported_statement_amount",
        "parent_equity",
        "/private/source/BDO.pdf",
        "9876543210",
        "schedule",
    ):
        assert forbidden not in serialized


def test_checked_in_bdo_module_contains_no_private_evidence_fields():
    generated = (
        ROOT / "frontend" / "src" / "research" / "generated" / "bdo-valuation.js"
    ).read_text(encoding="utf-8")
    for forbidden in (
        '"source_map"',
        '"raw_label"',
        '"raw_text"',
        '"parent_equity"',
        '"total_assets"',
        '"schedule"',
        "/data/bdo-filing-pipeline.json",
    ):
        assert forbidden not in generated
