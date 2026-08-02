from pathlib import Path
import re
import subprocess

import mistune


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "FINSIGHT_US_FORECAST_DISCOUNT_VALIDATION_POLICY.md"
SUPPORT_DIR = ROOT / "tmp" / "pdfs" / "finsight_us_assumption_policy"
HTML_TARGET = SUPPORT_DIR / "FINSIGHT_US_FORECAST_DISCOUNT_VALIDATION_POLICY.html"
PDF_TARGET = ROOT / "output" / "pdf" / "FINSIGHT_US_FORECAST_DISCOUNT_VALIDATION_POLICY.pdf"
CHROME = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")


CSS = r"""
@page {
  size: Letter;
  margin: 0.62in 0.58in 0.62in 0.58in;
}

* { box-sizing: border-box; }

html {
  color-scheme: light;
  font-family: Arial, Helvetica, sans-serif;
  color: #172033;
  background: #ffffff;
}

body {
  margin: 0;
  font-size: 9.25pt;
  line-height: 1.42;
}

.report {
  max-width: 8.5in;
  margin: 0 auto;
}

h1 {
  color: #0b1f3a;
  font-size: 20pt;
  line-height: 1.12;
  margin: 0 0 12px;
  page-break-after: avoid;
}

h1:first-of-type {
  padding-top: 0.35in;
  padding-bottom: 12px;
  border-bottom: 5px solid #0f766e;
}

h1:not(:first-of-type) {
  margin-top: 20px;
  padding-top: 8px;
  border-top: 2px solid #0f766e;
  font-size: 17pt;
  break-before: page;
}

h2 {
  color: #12345b;
  font-size: 14pt;
  line-height: 1.2;
  margin: 18px 0 8px;
  page-break-after: avoid;
}

h3 {
  color: #0f766e;
  font-size: 11.2pt;
  line-height: 1.25;
  margin: 13px 0 5px;
  page-break-after: avoid;
}

p {
  margin: 0 0 7px;
  orphans: 3;
  widows: 3;
}

ul, ol {
  margin: 4px 0 9px 20px;
  padding: 0;
}

li {
  margin: 0 0 3px;
}

blockquote {
  margin: 10px 0 14px;
  padding: 10px 13px;
  border-left: 4px solid #0f766e;
  background: #eef8f6;
  color: #334155;
}

blockquote p:last-child { margin-bottom: 0; }

a {
  color: #1d4ed8;
  text-decoration: none;
}

code {
  font-family: "SFMono-Regular", Consolas, monospace;
  font-size: 8.2pt;
  background: #f1f5f9;
  padding: 1px 3px;
  border-radius: 3px;
}

pre {
  font-family: "SFMono-Regular", Consolas, monospace;
  font-size: 7.8pt;
  line-height: 1.35;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  margin: 7px 0 11px;
  padding: 9px 11px;
  border: 1px solid #cbd5e1;
  border-left: 4px solid #2563eb;
  border-radius: 5px;
  background: #f8fafc;
  page-break-inside: avoid;
}

pre code {
  background: transparent;
  padding: 0;
}

.table-wrap {
  width: 100%;
  overflow: visible;
  margin: 7px 0 13px;
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 7.65pt;
  line-height: 1.25;
  page-break-inside: auto;
}

thead { display: table-header-group; }
tr { page-break-inside: avoid; }

th {
  background: #e8f0fa;
  color: #0b1f3a;
  font-weight: 700;
  text-align: left;
}

th, td {
  border: 0.6px solid #aebed1;
  padding: 5px 6px;
  vertical-align: top;
}

tbody tr:nth-child(even) td {
  background: #f8fafc;
}

hr {
  display: none;
}

strong { color: #111827; }

@media print {
  a { color: #1d4ed8; }
}
"""


def render_markdown() -> str:
    markdown = mistune.create_markdown(
        escape=False,
        plugins=["table", "strikethrough"],
    )
    content = markdown(SOURCE.read_text(encoding="utf-8"))
    content = re.sub(r"(<table>.*?</table>)", r'<div class="table-wrap">\1</div>', content, flags=re.S)
    return content


def build_html() -> None:
    SUPPORT_DIR.mkdir(parents=True, exist_ok=True)
    body = render_markdown()
    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>FinSight U.S. Forecast, Discount, and Validation Policy</title>
  <style>{CSS}</style>
</head>
<body>
  <main class="report">{body}</main>
</body>
</html>
"""
    HTML_TARGET.write_text(html, encoding="utf-8")


def print_pdf() -> None:
    if not CHROME.exists():
        raise FileNotFoundError(f"Google Chrome not found at {CHROME}")
    PDF_TARGET.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            str(CHROME),
            "--headless=new",
            "--disable-gpu",
            "--no-first-run",
            "--no-default-browser-check",
            "--no-pdf-header-footer",
            "--print-to-pdf-no-header",
            f"--print-to-pdf={PDF_TARGET}",
            HTML_TARGET.resolve().as_uri(),
        ],
        check=True,
    )


if __name__ == "__main__":
    build_html()
    print_pdf()
    print(PDF_TARGET)
