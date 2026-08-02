from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output' / 'pdf' / 'FINSIGHT_PRICING_AND_BUSINESS_RECOMMENDATION.pdf'

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='TitleX', parent=styles['Title'], fontSize=21, leading=25, alignment=TA_CENTER, textColor=colors.HexColor('#12355b'), spaceAfter=16))
styles.add(ParagraphStyle(name='H1X', parent=styles['Heading1'], fontSize=15, leading=18, textColor=colors.HexColor('#12355b'), spaceBefore=12, spaceAfter=6))
styles.add(ParagraphStyle(name='H2X', parent=styles['Heading2'], fontSize=11, leading=14, textColor=colors.HexColor('#1f5aa6'), spaceBefore=8, spaceAfter=4))
styles.add(ParagraphStyle(name='BodyX', parent=styles['BodyText'], fontSize=9.2, leading=12.5, spaceAfter=5))
styles.add(ParagraphStyle(name='BulletX', parent=styles['BodyText'], fontSize=9.1, leading=12, leftIndent=13, firstLineIndent=-8, spaceAfter=2))
styles.add(ParagraphStyle(name='SmallX', parent=styles['BodyText'], fontSize=7.8, leading=10, textColor=colors.HexColor('#596575')))

def P(s, style='BodyX'):
    return Paragraph(s, styles[style])

def T(rows, widths, header=True):
    data = [[P(str(c), 'BodyX') for c in row] for row in rows]
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0, hAlign='LEFT')
    commands = [('GRID', (0,0), (-1,-1), 0.3, colors.HexColor('#9fb2c8')), ('VALIGN', (0,0), (-1,-1), 'TOP'), ('LEFTPADDING',(0,0),(-1,-1),5), ('RIGHTPADDING',(0,0),(-1,-1),5), ('TOPPADDING',(0,0),(-1,-1),4), ('BOTTOMPADDING',(0,0),(-1,-1),4)]
    if header:
        commands += [('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dbe8f7')), ('TEXTCOLOR',(0,0),(-1,0),colors.HexColor('#12355b'))]
    t.setStyle(TableStyle(commands))
    return t

def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor('#c9d3df'))
    canvas.line(.65*inch, .52*inch, 7.85*inch, .52*inch)
    canvas.setFont('Helvetica', 7)
    canvas.setFillColor(colors.HexColor('#596575'))
    canvas.drawString(.65*inch, .34*inch, 'FinSight Pricing and Business Recommendation')
    canvas.drawRightString(7.85*inch, .34*inch, f'Page {doc.page}')
    canvas.restoreState()

def story():
    s = [P('FinSight Pricing and Business Recommendation', 'TitleX'),
         P('<b>Recommendation:</b> Launch with a PHP 149/month Pro plan, preserve a PHP 99 founding-user offer for the first 100-150 beta users, and keep a limited free tier for acquisition.', 'BodyX'),
         P('This recommendation assumes monthly OPEX of approximately PHP 20,000 and a one-month free beta for 150 users.', 'SmallX'),
         P('Executive decision', 'H1X'),
         P('FinSight should be treated as a focused, bootstrapped research SaaS product. Its value is not the news feed alone; it is the combination of Philippine filing extraction, subsector-aware valuation, evidence trails, and understandable AI explanations. The business should optimize for trust and recurring research workflows rather than maximum free-user volume.', 'BodyX'),
         P('Recommended plans', 'H1X'),
         T([
             ['Plan', 'Price', 'Include'],
             ['Free', 'PHP 0', 'Limited company views, basic valuation summary, one watchlist, delayed or public-data features.'],
             ['Pro', 'PHP 149/month', 'Full valuation details, scenarios, alerts, watchlists, portfolio tools, filing history, and exports.'],
             ['Annual Pro', 'PHP 1,490/year', 'Approximately two months free; improves cash flow and reduces monthly churn.'],
             ['Founding beta', 'PHP 99/month for 12 months', 'For the first 100-150 beta users; price-lock reward, not the permanent public price.'],
         ], [1.1*inch, 1.25*inch, 4.55*inch]),
         P('Why PHP 149 is the better default', 'H1X'),
         P('PHP 99 is attractive to price-sensitive retail investors, but it creates a scale problem. At PHP 149, FinSight can cover its current overhead with fewer users and still remain affordable relative to the time saved by a research workflow. The price should be tested, not assumed: run the PHP 149 offer against the founding-user PHP 99 offer after the free trial.', 'BodyX'),
         T([
             ['Paid subscribers', 'Gross revenue at PHP 99', 'Gross revenue at PHP 149'],
             ['20', 'PHP 1,980', 'PHP 2,980'],
             ['100', 'PHP 9,900', 'PHP 14,900'],
             ['200', 'PHP 19,800', 'PHP 29,800'],
             ['600', 'PHP 59,400', 'PHP 89,400'],
             ['1,500', 'PHP 148,500', 'PHP 223,500'],
         ], [1.6*inch, 2.45*inch, 2.85*inch]),
         P('Revenue is gross and excludes payment fees, taxes, AI usage, support, licensing, and founder compensation.', 'SmallX'),
         P('Break-even reality', 'H1X'),
         P('At PHP 99/month, approximately 202 subscribers are needed to cover PHP 20,000 of monthly OPEX. At PHP 149/month, approximately 135 subscribers are needed. A safer target, allowing for leakage and contingency, is roughly 250 subscribers at PHP 99 or 170-200 subscribers at PHP 149.', 'BodyX'),
         PageBreak(),
         P('Beta conversion economics', 'H1X'),
         P('The 150 beta users are free for one month. The key output is not the number of signups; it is the number who remain subscribed after the trial.', 'BodyX'),
         T([
             ['Trial-to-paid conversion', 'Paid users', 'Monthly revenue at PHP 149'],
             ['5%', '8', 'PHP 1,192'],
             ['10%', '15', 'PHP 2,235'],
             ['20%', '30', 'PHP 4,470'],
             ['30%', '45', 'PHP 6,705'],
         ], [2.1*inch, 1.55*inch, 3.25*inch]),
         P('A 10-20% conversion is a reasonable base case. A 20-30% conversion would be strong, especially if beta users receive personal onboarding. The beta will not cover OPEX; it is a pricing and product-validation experiment.', 'BodyX'),
         P('Subscriber forecast', 'H1X'),
         T([
             ['Time', 'Base-case paid subscribers'],
             ['End of free month', '15-30'],
             ['6 months', '40-100'],
             ['12 months', '100-250'],
             ['24 months', '250-700'],
             ['36 months', '600-1,500'],
         ], [3.2*inch, 3.7*inch]),
         P('These are operating targets, not a guarantee. The first important milestone is 170-200 paid subscribers, which should cover OPEX with a modest cushion at PHP 149/month.', 'BodyX'),
         P('Go/no-go beta thresholds', 'H1X'),
         P('- At least 90 users meaningfully active during the free month.<br/>- At least 40 users complete multiple valuation or filing workflows.<br/>- At least 20 users convert to paid subscriptions.<br/>- At least 70% of paid users remain subscribed after three months.<br/>- Users return because a filing, valuation change, or alert is useful - not merely because they were reminded.', 'BodyX'),
         P('If fewer than 10 users pay, do not immediately lower the price. First determine whether the failure is caused by weak value communication, poor trust, stale data, missing workflows, or genuine price resistance.', 'BodyX'),
         PageBreak(),
         P('Operating recommendations', 'H1X'),
         P('<b>1. Keep the product narrow.</b> Prioritize valuation explainers, source evidence, filing alerts, watchlists, scenarios, and portfolio workflows. Defer a public social feed and expensive real-time infrastructure.', 'BodyX'),
         P('<b>2. Protect AI and data costs.</b> Cap AI usage by plan, cache repeated answers, use deterministic calculations outside the LLM, and maintain a clear data-rights matrix. At PHP 149, unlimited AI analysis may become unprofitable.', 'BodyX'),
         P('<b>3. Use annual plans early.</b> Offer PHP 1,490/year after the beta. Annual cash collection gives FinSight more predictable runway and reduces the impact of monthly churn.', 'BodyX'),
         P('<b>4. Do not rely on paid advertising initially.</b> A PHP 149 subscription usually cannot tolerate expensive acquisition. Use r/phinvest, Facebook groups, educational content, referrals, university finance clubs, and broker or research-community partnerships.', 'BodyX'),
         P('<b>5. Price for trust, not cheapness.</b> The product should feel like a transparent research tool. PHP 99 is useful as a founding offer; PHP 149 better communicates that the platform contains professional-grade work.', 'BodyX'),
         P('Competitive and licensing context', 'H1X'),
         P('The PSE reported 2.86 million stock-market accounts in 2024, but only 23.1% of retail accounts were active. The headline account count therefore should not be used as a forecast of paying customers. PSE EQUIP also has a premium market-data offering, so FinSight must differentiate through valuation transparency, filing provenance, and workflow rather than raw quotes alone.', 'BodyX'),
         P('Sources: PSE Investor Profile 2024: https://documents.pse.com.ph/wp-content/uploads/sites/15/2025/06/Stock-Market-Investor-Profile-2024-.pdf<br/>PSE account announcement: https://www.pse.com.ph/stock-market-accounts-breach-2m-mark/', 'SmallX'),
         P('Final recommendation', 'H1X'),
         P('Launch at PHP 149/month with a PHP 99 founding-user price lock for the 150-person beta cohort. Treat 20 paid conversions as a successful initial signal, 100 paid users as early traction, and 200 paid users as the first operating break-even milestone. Do not scale feature scope until users demonstrate repeat usage and willingness to renew.', 'BodyX'),
         P('This is a business recommendation, not legal, investment, or regulatory advice.', 'SmallX')]
    return s

def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(OUT), pagesize=LETTER, leftMargin=.65*inch, rightMargin=.65*inch, topMargin=.6*inch, bottomMargin=.72*inch, title='FinSight Pricing and Business Recommendation')
    doc.build(story(), onFirstPage=footer, onLaterPages=footer)
    print(OUT)

if __name__ == '__main__':
    main()
