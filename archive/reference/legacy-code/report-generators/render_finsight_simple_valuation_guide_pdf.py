from pathlib import Path

import render_finsight_us_assumption_policy_pdf as renderer


ROOT = Path(__file__).resolve().parents[1]

renderer.SOURCE = ROOT / "FINSIGHT_VALUATION_GUIDE_SIMPLE.md"
renderer.SUPPORT_DIR = ROOT / "tmp" / "pdfs" / "finsight_simple_valuation_guide"
renderer.HTML_TARGET = (
    renderer.SUPPORT_DIR / "FINSIGHT_VALUATION_GUIDE_SIMPLE.html"
)
renderer.PDF_TARGET = (
    ROOT / "output" / "pdf" / "FINSIGHT_VALUATION_GUIDE_SIMPLE.pdf"
)


if __name__ == "__main__":
    renderer.build_html()
    renderer.print_pdf()
    print(renderer.PDF_TARGET)
