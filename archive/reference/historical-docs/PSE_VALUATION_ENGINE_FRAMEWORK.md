# Philippine Stock Exchange Valuation Engine Framework

**Purpose.** This document defines a practical, sector-aware valuation framework for a software engine covering companies listed on the Philippine Stock Exchange (PSE). It is a methodology reference, not a fairness opinion, investment recommendation, or substitute for analyst review.

**Scope.** The engine should produce a transparent screening valuation from public Philippine filings and PSE market data. Every result must show the method, period, assumptions, source fields, confidence, and reasons for any fallback. It is suitable for automated screening; final external publication should still have human review for unusual issuers, restatements, and material proxy use.

## 1. Executive design

Professional analysts normally triangulate rather than rely on one formula. CFA Institute's current equity-valuation curriculum reports that 92.8% of surveyed analysts use market multiples and 78.8% use DCF; among DCF users, FCFF is used roughly twice as often as FCFE. DDM is most suitable when dividends follow a stable, understandable policy; residual income is especially useful for financial firms or when free cash flow is negative. [CFA free-cash-flow valuation](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/free-cash-flow-valuation), [CFA dividend valuation](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/discounted-dividend-valuation), [CFA residual income](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/residual-income-valuation)

The engine therefore uses this hierarchy:

1. **Classify** the issuer using the official PSE subsector, then inspect business mix and data quality.
2. **Normalize** annual and quarterly filings (currency, units, restatements, one-offs, share count, fiscal period).
3. **Run a primary model** appropriate to the economics of the subsector.
4. **Run mandatory supporting checks** (usually trading multiples and one second intrinsic method).
5. **Blend only when models are decision-useful and internally consistent.** Otherwise publish a range and explain why no blend was made.
6. **Apply controls:** negative/unstable denominators, terminal-value concentration, stale price, missing shares, conglomerate double-counting, and regulatory-capital constraints.

PSE officially groups issuers into Financials, Industrial, Holding Firms, Property, Services, Mining & Oil, plus ETF–Equity. Its published subsector list is the basis for the mappings below. [PSE sector classification](https://www.pse.com.ph/indices/), [PSE Sector Classification Guide (PDF)](https://documents.pse.com.ph/wp-content/uploads/sites/15/2021/01/PSE-Sector-Classification-Guide.pdf)

## 2. Common data and period rules

### 2.1 Public-data source hierarchy

Use the most specific available source and retain a source ID for every input:

| Priority | Source | Typical fields |
|---|---|---|
| 1 | Audited annual report / annual FS | 3-statement history, notes, segments, debt, leases, shares, dividends |
| 2 | Quarterly FS and interim report | current-year earnings, cash flow, debt, segment updates |
| 3 | MD&A and earnings releases | operating KPIs, project pipeline, guidance, production, subscribers |
| 4 | PSE EDGE disclosures | filings, corporate actions, share count, dividends, material events |
| 5 | BSP statistical releases and bank disclosures | bank capital, NPL, liquidity, NIM and other prudential data |
| 6 | PSE closing price feed | price, date, volume; used for all market multiples |

IFRS-based statements generally provide the required statement-of-financial-position, income-statement and cash-flow structure; IAS 7 classifies cash flow into operating, investing and financing activities. [IFRS IAS 7](https://www.ifrs.org/issued-standards/list-of-standards/ias-7-statement-of-cash-flows.html)

### 2.2 Annual and quarterly consolidation

- Store annual and quarterly facts separately. Never add a full-year annual figure to its component quarters.
- For flow items, create **TTM (trailing twelve months)** only from the latest four consecutive, non-overlapping quarters: `TTM = Q1 + Q2 + Q3 + Q4` when that is the latest complete fiscal year, or (for an interim valuation) the latest rolling four-quarter window such as `Q3 + Q4 + Q1 + Q2`. For balance-sheet items use the latest quarter-end balance, not a sum.
- Use annual data for long-run margins, reinvestment and terminal assumptions. Use two years of quarters for seasonality and the latest run-rate. With only three annual years and two quarterly years, label the forecast **screening-grade**, use conservative mean-reversion, and widen sensitivities.
- Convert quarterly cash flow to TTM before annualizing multiples. Use reported LTM/TTM earnings for trailing P/E, EV/EBITDA and P/CF.
- Avoid double counting: if a quarterly filing restates a prior quarter, retain the latest restated series and preserve the earlier source as superseded.

### 2.3 Market-data rules

Use the PSE daily close on the valuation date (or last trading day). Use **current diluted shares outstanding** for market capitalization and per-share equity values. Use diluted weighted-average shares for period EPS, while clearly separating that accounting denominator from the current valuation share count. Keep a separate market-cap field: `Market Cap = Close Price × Current Diluted Shares`.

## 3. Model library (equations, inputs and outputs)

The engine should implement the following reusable models. The subsector table later specifies which models are primary or supporting.

### M1. FCFF DCF (enterprise approach)

```text
FCFF_t = EBIT_t × (1 − TaxRate_t) + D&A_t − CapEx_t − ΔNWC_t
EV = Σ[t=1..n] FCFF_t/(1+WACC)^t + TV_n/(1+WACC)^n
TV_n = FCFF_(n+1)/(WACC − g),  FCFF_(n+1)=FCFF_n×(1+g)
Equity Value = EV − Debt − Lease Liabilities (if not already in Debt) − Preferred Equity − NCI + Cash + Non-operating Investments
Value/Share = Equity Value / Diluted Shares
WACC = E/(D+E)×Ke + D/(D+E)×Kd×(1−TaxRate)
```

Inputs: revenue, EBIT/operating margin, tax, D&A, CapEx, non-cash working capital and debt; cash and investments; diluted shares; forecast years; `Ke`, pre-tax `Kd`, capital weights, terminal growth `g`.

Source mapping: revenue/EBIT/tax (income statement and notes); D&A/CapEx/ΔNWC (cash-flow statement and notes); debt, lease liabilities, NCI, cash and investments (statement of financial position and notes); shares (annual report, PSE EDGE corporate actions); WACC assumptions (engine policy and market data). Output: EV, equity value and intrinsic value per share. If debt already includes lease liabilities, subtract them only once.

Use for non-financial operating businesses. Do not treat customer deposits or insurance float as ordinary debt; for banks and insurers use equity models.

### M2. FCFE DCF (equity approach)

```text
FCFE_t = Net Income_t + D&A_t − CapEx_t − ΔNWC_t + Net Borrowing_t
Equity Value = Σ[t=1..n] FCFE_t/(1+Ke)^t + TV_n/(1+Ke)^n
TV_n = FCFE_(n+1)/(Ke − g)
Value/Share = Equity Value / Diluted Shares
```

Inputs: net income, D&A, CapEx, ΔNWC, debt issued less principal repaid, `Ke`, `g`, shares. Output: equity value and per-share value.

Use when leverage is stable and debt flows are meaningful; for banks, replace generic CapEx/NWC with projected changes in regulatory equity capital (see M5).

### M3. Dividend Discount Model (DDM)

```text
V0 = Σ[t=1..n] Dividend_t/(1+Ke)^t + TV_n/(1+Ke)^n
TV_n = Dividend_(n+1)/(Ke − g)
Dividend_(n+1) = Dividend_n×(1+g)
```

Single-stage Gordon version: `V0 = D1/(Ke − g)`.

Inputs: declared/paid cash dividend per share, payout policy, forecast EPS or earnings, `Ke`, `g`, shares if starting from total dividends. Output: equity value per share.

Use only when payout is observable and reasonably tracks distributable earnings. Dividends are sourced from PSE EDGE and annual reports; dividend declaration is not the same as cash payment, so the engine stores both.

### M4. Residual income / excess return

```text
RI_t = Net Income_t − Ke×Beginning Book Equity_t
Equity Value = Current Book Equity + Σ[t=1..n] RI_t/(1+Ke)^t + PV(Continuing RI)
Per Share = Equity Value / Diluted Shares
```

Equivalent per-share form: `V0 = B0 + Σ[(ROE_t − Ke)×B_{t−1}]/(1+Ke)^t`.

Inputs: common equity/book value, net income/EPS, beginning book value, `Ke`, forecast ROE, payout or book-value growth, shares. Output: equity value and per-share value. It is especially useful where accounting book equity is meaningful and FCF is noisy or negative. [CFA residual income](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/residual-income-valuation)

### M5. Financial-institution excess-return / FCFE

```text
Value = Current Common Equity + Σ[(ROE_t − Ke)×Beginning Equity_t]/(1+Ke)^t
Book Equity_(t+1) = Book Equity_t + Net Income_t − Dividends_t + Net Equity Issuance_t + Other Clean-Surplus Adjustments_t
```

For a bank, regulatory capital is a binding reinvestment requirement. A practical FCFE proxy is `FCFE ≈ Net Income − Required Increase in Common Equity`, where required equity is the amount needed to keep CET1/CAR above the policy floor while assets grow.

Inputs: common equity, net income, dividends, ROE, `Ke`, assets/risk-weighted assets, CET1/CAR, NPLs and provisions, shares. Output: equity value/per share. Enterprise value and WACC are generally not the primary lens because funding liabilities are operating inputs for a financial institution. Damodaran's financial-service guidance makes the same point and provides excess-return spreadsheets. [Damodaran financial-service firms](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/financialsvccompanies.htm), [Damodaran eqexret model](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/eqspread.htm)

### M6. Trading comparables

```text
Implied Equity Value = Selected Peer Multiple × Target Metric
If EV multiple: Equity Value = (Multiple × Target Metric) − Debt − Lease Liabilities (if not already in Debt) − Preferred Equity − NCI + Cash + Investments
Value/Share = Implied Equity Value / Diluted Shares
```

Common multiples: `P/E = Price/EPS`; `Forward P/E = Price/forecast EPS`; `P/B = Price/Book Value per Share`; `P/TBV = Price/Tangible Book`; `EV/EBITDA`; `EV/EBIT`; `EV/Sales`; `P/CF`; `P/FCF`; and operating-unit multiples such as `EV/Subscriber`, `EV/MW`, `EV/Room`, `EV/Tonne`, or `EV/Reserve`.

Inputs: PSE close, diluted shares, peer prices, peer EV bridge, peer and target denominator (TTM or forward), peer-set filters, and selected statistic (median or trimmed mean). Output: implied EV or equity value/per share. P/E and P/B are equity multiples; EV multiples require a consistent debt/cash definition.

### M7. NAV / RNAV

```text
NAV = Fair Value of Operating Assets + Cash + Investments − Total Liabilities
RNAV = Σ[Probability_i × Fair Value_i] + Other Assets − Liabilities
Value/Share = NAV or RNAV / Diluted Shares
```

For property: value each project/land bank using comparable price per sqm, development DCF or capitalization rate; deduct remaining development cost, taxes and net debt. For resource assets: use after-tax project NPV from reserves/resources and development schedule. Output: equity value/per share.

### M8. Sum-of-the-parts (SOTP)

```text
SOTP Equity Value = Σ Value of Segment_i + Cash + Investments − HoldCo Net Debt − Other Claims
Value/Share = SOTP Equity Value / Diluted Shares
```

Value each material subsidiary/segment with its own method (bank P/B/RI, property NAV, operating DCF or EV/EBITDA), then apply a transparent holding-company discount only if policy allows and document it as an assumption, not a hidden haircut.

### M9. Earnings Power Value (EPV)

```text
EPV = Normalized After-tax Operating Earnings / WACC
Equity Value = EPV + Excess Cash + Non-operating Assets − Debt − Other Claims
```

Inputs: normalized mid-cycle EBIT, tax, WACC, cash, debt and shares. Use as a supporting or fallback model for mature, stable businesses or cyclicals where a short forecast is unreliable. It deliberately excludes growth value.

### M10. Graham-style screen (not a standalone institutional model)

```text
Graham Value = √(22.5 × EPS × BVPS) × (4.4% / Y)
```

`EPS` is normalized trailing EPS, `BVPS` is book value per share, `Y` is the current bond yield, and 4.4% is the historical AAA-bond reference embedded in the heuristic. **For this Philippine engine, do not use US AAA.** If retained as a low-weight educational cross-check, replace `Y` with the latest Philippine government-bond yield of a documented maturity (normally 10-year). Do not add an equity-risk premium to `Y` unless the engine explicitly labels the result as a modified heuristic; the original formula is not an accepted institutional valuation model. Cap its weight at 5–10%. Output: screening value per share only.

## 4. Philippine discount-rate and terminal-assumption policy

### 4.1 Cost of equity

Default: `Ke = Rf_PH + β_bottom-up × ERP_PH + CRP_adjustment + Liquidity/size adjustment`.

- `Rf_PH`: current Philippine government-bond yield matched to duration (normally 10-year for a long-lived equity valuation), sourced from the Bureau of the Treasury/BSP public yield curve. Use a consistent cut-off date.
- `β_bottom-up`: median unlevered beta for a global peer set in the same business, relevered to the target's normal debt/equity. This is more stable than a noisy single-stock regression.
- `ERP_PH`: Philippine implied equity risk premium from a transparent public methodology; if unavailable, use a documented emerging-market ERP plus a Philippines country-risk adjustment. Do not silently substitute a US premium.
- `CRP_adjustment`: optional incremental country/currency risk only if not already embedded in `ERP_PH`; avoid double counting.
- `Liquidity/size`: small, capped adjustment for thinly traded SME names; publish the cap and rationale.

For banks and other financial institutions, use `Ke`, not WACC, and adjust risk for capital, asset quality and business mix. For stable terminal periods, reduce beta toward 1.0 and ensure `g < Ke` (and `g < WACC` for FCFF). Damodaran discusses bottom-up betas and stable-growth consistency for financial service firms. [Damodaran financial-service value drivers](https://pages.stern.nyu.edu/adamodar/New_Home_Page/littlebook/bankvaluedriver.htm)

### 4.2 Cost of debt and WACC

`Kd` should be the current pre-tax marginal borrowing cost, not the historical average coupon when materially stale. Practical public proxies, in descending order: latest disclosed effective interest rate on borrowings; weighted average coupon from debt notes; Philippine government yield of matching tenor plus issuer spread estimated from comparable listed bonds/loans; or a sector median spread. WACC uses market-value equity (PSE close × current diluted shares) and market/estimated debt, not book equity as a default. Include preferred equity, NCI and lease liabilities in the capital structure or bridge when material, and document whether leases are treated as debt consistently across the company and peer set.

### 4.3 Terminal growth

Use a conservative nominal long-run growth rate tied to Philippine nominal GDP/inflation and sector maturity. A practical policy is `g_terminal = min(long-run nominal GDP proxy, Ke/WACC − 1.0%)`, with a lower cap for mature utilities/property and no terminal growth above sustainable nominal economy growth. For commodity and project businesses, use reserve-life/project NAV rather than forcing a perpetual-growth terminal value.

## 5. Master subsector framework

The following table is the engine's default configuration. “Primary” is the first model run; “supporting” must accompany it when the required inputs pass quality checks. “Blend” means a weighted output is allowed only after validity tests; otherwise show separate ranges.

| PSE subsector | Primary valuation models | Supporting valuation models | Key multiples | Key metrics / required inputs | Representative companies (illustrative only) | Special notes / exceptions |
|---|---|---|---|---|---|---|
| Banks | M5 residual income/excess return; P/B | DDM, P/E, FCFE-capital proxy | P/B, P/TBV, P/E, dividend yield | Book equity, net income, ROE, CET1/CAR, NPL, provisions, NIM, loan/deposit, shares | BDO, BPI, MBT | Do not use generic FCFF/EV; capital constraints and asset quality drive value. |
| Other Financial Institutions | M5 residual income or FCFE | P/B, P/E, DDM, EV/EBITDA for non-lending finance | P/B, P/TBV, P/E, P/CF, EV/EBITDA | Equity, earnings, AUM/receivables, provisions, solvency/capital, dividends | financing, insurance, brokerage and investment firms | Classify lending/insurance entities as financial; use operating DCF only where funding is clearly separable. |
| Electricity, Energy, Power & Water | M1 FCFF DCF | EV/EBITDA, DDM, asset NAV | EV/EBITDA, EV/MW, EV/MWh, P/E, dividend yield | Capacity, generation, tariff, fuel, utilization, EBITDA, CapEx, debt, PPAs, useful life | Aboitiz Power, ACEN, First Gen | Project/contract-level DCF; separate merchant and regulated assets. |
| Food, Beverage & Tobacco | M1 FCFF DCF | EV/EBITDA, P/E, EPV, P/FCF | EV/EBITDA, P/E, EV/Sales, P/FCF | Revenue, volume/price, gross margin, EBIT, CapEx, working capital, brand/intangible notes | Jollibee, URC, FB | Normalize commodity cycles and one-offs; EV/Sales for loss-making growth. |
| Construction, Infrastructure & Allied Services | M1 FCFF DCF | EV/EBITDA, backlog-based cross-check, NAV for concessions | EV/EBITDA, EV/Backlog, P/E, P/CF | Backlog, recognized revenue, margins, CapEx, working capital, concession term, net debt | EEI, Megawide | Contract accounting and working-capital swings matter; use project DCF for concessions. |
| Chemicals | M1 FCFF DCF | EV/EBITDA, EPV, P/B, EV/tonne | EV/EBITDA, EV/Sales, EV/tonne, P/E | Volume, price, spread, plant capacity, margins, maintenance CapEx, cycle normalization | publicly listed chemical producers | Use mid-cycle EBITDA/EPV in down/up cycles; EV/tonne only with comparable product mix. |
| Other Industrials | M1 FCFF DCF | EV/EBITDA, P/E, EPV, P/FCF | EV/EBITDA, EV/Sales, P/E, P/CF | Revenue, order book, margin, CapEx, working capital, net debt | industrial/manufacturing issuers | Segment if conglomerate-like; avoid EBITDA where maintenance CapEx is structurally high without adjustment. |
| Holding Firms | M8 SOTP | NAV/RNAV, P/E or P/B at subsidiary level | Price/NAV, HoldCo discount, P/E, P/B | Subsidiary financials/market values, ownership %, cash, HoldCo debt, shares | SM Investments, Ayala Corp., JG Summit | Primary method is SOTP; prevent double counting of parent cash/debt and cross-holdings. |
| Property | M7 NAV/RNAV | M1 project DCF, P/E, EV/EBITDA, dividend yield | Price/NAV, EV/EBITDA, P/E, rental yield | Land bank, GFA, occupancy, rent, sales, project costs, CapEx, net debt, taxes | Ayala Land, SMPH, Megaworld | NAV is preferred where asset values are visible; use RNAV for projects and land banks. |
| Media | M1 FCFF DCF | EV/EBITDA, EV/Sales, P/E, EV/advertising reach | EV/EBITDA, EV/Sales, P/E | Ad revenue, audience/reach, margins, content costs, CapEx, debt | ABS-CBN, GMA Network | Normalize advertising cycles and rights/content capitalization. |
| Telecommunications | M1 FCFF DCF | EV/EBITDA, EV/Subscriber, P/FCF, DDM | EV/EBITDA, EV/Subscriber, EV/Cell site, P/FCF | Subscribers, ARPU, churn, EBITDA, spectrum/cell-site CapEx, leases, debt | PLDT, Globe | Lease treatment and spectrum CapEx must be consistent across peers; use subscriber metrics as a cross-check. |
| Information Technology | M1 FCFF DCF when profitable | EV/Sales, EV/EBITDA, P/E, PEG | EV/Sales, EV/EBITDA, P/E, PEG | ARR/revenue, growth, gross margin, EBIT/EBITDA, R&D, cash burn, shares | Converge ICT, Xurpas | For high-growth/loss-making firms, EV/Sales leads and DCF is scenario-based; do not use PEG with negative EPS. |
| Transportation Services | M1 FCFF DCF | EV/EBITDA, EV/vehicle or passenger, P/CF, NAV | EV/EBITDA, EV/Passenger, EV/TEU, P/CF | Volume, yield, fleet/assets, utilization, fuel, CapEx, leases, debt | Cebu Air, 2GO | Asset intensity and fuel cycles warrant normalized EBITDA and replacement CapEx. |
| Hotel & Leisure | M1 property/operating DCF | EV/EBITDA, EV/Room, NAV, P/CF | EV/Room, EV/EBITDA, RevPAR, P/NAV | Rooms, occupancy, ADR, RevPAR, F&B revenue, CapEx, owned vs leased assets | Bloomberry, Travellers, hotel operators | Owned real estate: combine operating DCF with NAV; gaming-heavy names may require segment SOTP. |
| Education | M1 FCFF DCF | EV/EBITDA, P/E, EV/Student, P/CF | EV/Student, EV/EBITDA, P/E | Enrollment, tuition, retention, capacity, margins, CapEx, working capital | STI Holdings, Centro Escolar | Seasonality and enrollment pipeline matter; normalize school-year reporting. |
| Other Services | M1 FCFF DCF | EV/EBITDA, P/E, EV/Sales, P/CF | EV/EBITDA, EV/Sales, P/E, P/CF | Revenue, recurring share, margin, CapEx, working capital, net debt | service-sector issuers | Use the business-model override: asset-light recurring services vs asset-heavy operations. |
| Mining | M7 project/reserve NAV | M1 project DCF, EV/Reserve, EV/Resource, P/B | EV/Reserve, EV/Resource, EV/oz or tonne, P/NAV | Reserves/resources, grade, recovery, production, commodity price, cash cost, sustaining/development CapEx, permits, mine life | Nickel Asia, Philex Mining | Reserve-based NAV is primary; use probability/permit haircuts and commodity sensitivities. Real options are exceptional, not the default. |
| Oil | M7 reserve/project NAV | M1 project DCF, EV/Reserve, EV/Production, P/E | EV/Reserve, EV/Production, EV/EBITDA, P/E | Reserves, production, realized price, lifting cost, depletion, CapEx, royalties/tax, permits | oil exploration/production issuers | Downstream/refining can use FCFF/EV-EBITDA; upstream uses reserve NAV. |
| Small, Medium & Emerging Board | Business-model override: M1 if profitable; M6 if early-stage | EV/Sales, P/B, P/CF, EPV, NAV | EV/Sales, EV/EBITDA, P/E, P/B, P/CF | Same as underlying business; add liquidity, governance, listing history, cash runway | SME-board issuers | Lower data confidence and liquidity; cap automated output as screening-grade and widen range. |
| Electrical Components & Equipment | M1 FCFF DCF | EV/EBITDA, EV/Sales, P/E, EV/MW or unit | EV/EBITDA, EV/Sales, P/E, EV/unit | Orders, volume, price, margins, capacity, CapEx, working capital, net debt | electrical/equipment issuers | Use EV/unit only when units are comparable; normalize project/order timing. |
| Casinos & Gaming | M1 segment DCF | EV/EBITDA, EV/Room, EV/GGR, P/E, NAV | EV/EBITDA, EV/Room, EV/GGR, P/E | GGR, win rate, visitation, rooms, occupancy, EBITDA, CapEx, debt, tax/regulation | Bloomberry, LRWC, Travellers | Separate gaming, hotel and retail; regulatory/permit risk enters scenarios and discount-rate overlay. |
| Retail | M1 FCFF DCF | EV/EBITDA, P/E, EV/Sales, P/FCF, dividend yield | EV/EBITDA, EV/Sales, P/E, same-store sales, P/FCF | Stores/sqm, same-store sales, gross margin, inventory turns, leases, CapEx, working capital | Puregold, Robinsons Retail, SSI | IFRS 16 lease treatment must match peers; sales multiples for low-margin growth. |
| ETF – Equity | Replication / market-price NAV | Premium/discount to NAV, distribution yield | Price/NAV, premium/discount, tracking error | Published NAV, holdings, closing price, distributions, expenses, shares/units | PSE-listed equity ETFs | Do not use corporate DCF. Value is the portfolio NAV; report market price premium/discount and tracking error. |

## 6. Required inputs by model and where to find them

| Model | Minimum input set | Primary public source | Practical proxy if missing |
|---|---|---|---|
| FCFF DCF | Revenue, EBIT, tax, D&A, CapEx, ΔNWC, debt, lease liabilities, NCI, cash, shares, WACC, g | 3 statements, notes, MD&A, PSE EDGE | EBIT = operating income; CapEx = PPE/intangible additions or investing cash flow; ΔNWC = change in operating current assets/liabilities excluding cash/debt; debt cost = disclosed average rate or peer spread |
| FCFE DCF | Net income, D&A, CapEx, ΔNWC, net borrowing, Ke, g, shares | 3 statements, debt note | Net borrowing = debt closing less opening, adjusted for FX/reclassifications |
| DDM | Dividends/share, EPS, payout, Ke, g | PSE EDGE dividend notices, annual report | Use 3-year median payout, capped to sustainable payout and regulatory limits |
| Residual income | Common equity, net income/EPS, ROE, Ke, shares | Statement of financial position, income statement | Use attributable common equity; exclude non-controlling interests and revaluation reserves where not attributable to common shareholders |
| Financial excess return | Equity, earnings, dividends, CET1/CAR, risk-weighted assets, Ke | Annual report, notes, BSP | Required capital = target CET1/CAR × risk-weighted assets; use disclosed regulatory ratios |
| Trading comps | Price, current diluted shares, EV bridge, TTM/forward denominator, peer set | PSE close, filings, PSE EDGE | TTM from four quarters; peer median with outlier trimming |
| NAV/RNAV | Asset areas/reserves, prices, costs, taxes, liabilities, shares | Notes, annual report, MD&A, technical reports, PSE EDGE | Book value only as a floor when fair-value information is unavailable; mark confidence low |
| SOTP | Segment values, ownership %, cash, debt, other claims, shares | Segment notes, subsidiary filings, PSE EDGE | Apply peer multiple to segment EBITDA/revenue; avoid using parent consolidated EBITDA for subsidiary values |
| EPV | Normalized EBIT, tax, WACC, cash, debt, shares | 3-year annual history, MD&A | Median/mid-cycle margin × current revenue, with explicit cyclical adjustment |
| ETF NAV | Published NAV, holdings, close, distributions, fees, units | ETF issuer/PSE disclosures | Latest published NAV, flagged stale if older than one trading day |

## 7. Automated decision framework

### 7.1 Classification and override logic

```text
if subsector == ETF-Equity: ETF NAV module
elif subsector in {Banks, Other Financial Institutions} and funding is operating input:
    Financial Institution module (M5 + P/B)
elif subsector == Holding Firms or ownership concentration > policy threshold:
    SOTP module (M8)
elif subsector in {Property, Mining, Oil} and asset/project data quality is high:
    NAV/RNAV module (M7)
elif profitable operating company and 3-year history is usable:
    FCFF DCF module (M1)
elif stable leverage and FCFE inputs pass checks:
    FCFE module (M2)
elif high-growth/loss-making and revenue is positive:
    EV/Sales comps module (M6)
else:
    Trading comps + EPV/P/B fallback; label screening-grade
```

The PSE label is the default. A business-mix override is allowed only when segment revenue/assets and the reason are recorded. A company may be a holding firm by PSE label but still require an operating DCF for a dominant subsidiary; the published value remains SOTP.

### 7.2 Model validity gates

Run a model only if:

- required denominator is positive and economically meaningful;
- period basis is consistent (TTM with TTM peers, forward with forward peers);
- shares and price date are present;
- FCFF/FCFE cash-flow reconciliation has no unexplained sign or unit error;
- WACC/Ke is above terminal `g` by at least the policy buffer;
- NAV has an asset source and liability bridge;
- financial institutions have capital and asset-quality fields;
- ETF NAV is not stale.

If a gate fails, skip the model and write a machine-readable reason such as `NEGATIVE_EBITDA`, `MISSING_DILUTED_SHARES`, `STALE_NAV`, `UNAVAILABLE_RESERVE_DATA`, or `FINANCIAL_INSTITUTION_USE_EQUITY_MODEL`.

### 7.3 Supporting models and blending

Default weights are **ranges, not a promise**:

| Situation | Primary weight | Supporting weight | Policy |
|---|---:|---:|---|
| Mature profitable non-financial | FCFF 50–70% | comps 20–40%, DDM/EPV 0–20% | Blend only when outputs are within 1.5× of each other; otherwise show a range and investigate. |
| Bank/financial institution | RI/P-B 50–70% | DDM/P-E 20–40% | Do not blend EV-based models. P/B is a market anchor, not an independent intrinsic value. |
| Property | RNAV 50–70% | project DCF/comps 30–50% | Show gross asset value, net debt and NAV discount separately. |
| Holding firm | SOTP 60–80% | parent P/NAV/comps 20–40% | Do not average away a cross-holding or debt error. |
| Mining/oil | reserve NAV 60–80% | project DCF/comps 20–40% | Use scenario-weighted commodity prices and permit probabilities. |
| High-growth/loss-making | EV/Sales 50–70% | scenario DCF 30–50% | Never use negative P/E or PEG. |
| SME / thin data | comps 60–100% | EPV/P/B/NAV 0–40% | Screening-grade only; no false precision. |
| ETF | NAV 100% | market premium/discount disclosure | Do not blend with corporate valuation models. |

The blend is a **weighted median or weighted average of per-share values** after removing failed models. Keep individual model values visible, plus a low/base/high sensitivity range. Do not publish a blended point estimate when the spread is extreme; show “insufficient convergence.”

### 7.4 Output contract

Each valuation record should contain:

```json
{
  "ticker": "...",
  "pse_sector": "...",
  "pse_subsector": "...",
  "valuation_date": "YYYY-MM-DD",
  "price_source": "PSE close",
  "period_basis": "TTM|FY|forward|NAV",
  "models": [{"name":"FCFF_DCF","status":"valid|failed|screening","value_per_share":0,"weight":0,"reason":null}],
  "blended_value_per_share": 0,
  "range_low": 0,
  "range_high": 0,
  "confidence": "high|medium|low|screening",
  "assumptions": {"ke":0,"wacc":0,"terminal_growth":0},
  "source_ids": [],
  "warnings": []
}
```

## 8. Special cases that materially change the method

- **Conglomerates/holding firms:** value listed subsidiaries and material private assets separately. Apply ownership percentages before subtracting parent debt. A parent P/E alone hides asset-level leverage and discounts.
- **Property developers:** book land is historical-cost accounting; RNAV can be more informative, but it depends on defensible market prices, development costs, taxes and timing. Use a project DCF when land is not independently observable.
- **Mining and upstream oil:** reserve life, grade, recovery, commodity prices, operating costs, CapEx and permitting dominate. A reserve NAV is more transparent than a perpetual terminal value. Real-option treatment is an exception for undeveloped or highly uncertain projects, not the automated default.
- **High-growth IT / other services:** when earnings are negative but revenue is real, EV/Sales and cash-runway scenarios are more usable than P/E. DCF is still useful as a range with explicit growth, margin and dilution scenarios.
- **Regulated utilities and telecom:** value contracted/regulated assets separately from merchant exposure; include renewal, tariff, spectrum and lease assumptions.
- **Casinos:** separate gaming, hotel, retail and development components; include regulatory and license risks in scenarios rather than embedding arbitrary discounts.
- **ETFs:** the asset is a portfolio, not an operating company. Publish NAV, market-price premium/discount, expense ratio and tracking error.

## 9. Quality controls and update frequency

| Input | Recommended refresh | Trigger an immediate refresh |
|---|---|---|
| PSE closing price, shares, market cap | Daily / each valuation run | Corporate action, split, buyback, new issuance |
| Quarterly financial statements and TTM metrics | Each quarterly filing | Restatement or material disclosure |
| Annual financial statements and segment notes | Annually | Restatement, acquisition, disposal, segment reclassification |
| Dividends and payout | On declaration and payment | Special dividend, scrip dividend, policy change |
| Philippine government bond yield (`Rf_PH`) | Monthly or each run | Large rate move / valuation-date change |
| ERP and country-risk assumption | Monthly/quarterly policy review | Methodology change or market regime shock |
| Peer beta, debt spreads, comparable multiples | Monthly; at least quarterly | Earnings release, credit event, major price move |
| WACC/Ke and terminal growth | Monthly policy refresh; always with new valuation date | Capital-structure change, refinancing, risk-profile change |
| Property prices, cap rates, land bank | Quarterly/annual depending on disclosure | Major project launch, sale, impairment, rate shock |
| Commodity prices, reserves, costs | Daily prices; quarterly operating update; annual reserves | Permit, reserve revision, mine plan or price shock |
| Bank CET1/CAR, NPL, provisions | Quarterly | Regulatory change or capital raise |
| ETF NAV/holdings | Each published NAV / daily where available | Creation/redemption, rebalance, stale NAV |

## 10. Governance, transparency and limitations

The engine should never imply that an automated value is a guaranteed target price. It should display: valuation date, source period, model status, all fixed and company-specific assumptions, sensitivity drivers, missing-data warnings, and a confidence grade. It should preserve raw reported data alongside normalized data and never overwrite a source fact with a proxy without labeling the proxy.

Philippine-specific limitations include thin trading, limited peer counts in some subsectors, different fiscal year-ends, conglomerate cross-holdings, incomplete operating KPI disclosure, and accounting differences in leases, investment property and biological/resource assets. These justify ranges, conservative fallbacks and human review flags—not hidden adjustments.

## 11. Source library

- [PSE indices and sector classification](https://www.pse.com.ph/indices/)
- [PSE Guide to Sector Classification](https://documents.pse.com.ph/wp-content/uploads/sites/15/2021/01/PSE-Sector-Classification-Guide.pdf)
- [PSE EDGE company search/disclosures](https://edge.pse.com.ph/cm/companySearch.ax)
- [CFA Institute — Free Cash Flow Valuation](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/free-cash-flow-valuation)
- [CFA Institute — Discounted Dividend Valuation](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/discounted-dividend-valuation)
- [CFA Institute — Residual Income Valuation](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/residual-income-valuation)
- [Damodaran valuation resources](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/valuation/val.htm)
- [Damodaran sector spreadsheets and financial-service excess-return model](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/eqspread.htm)
- [Damodaran — financial service firms](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/financialsvccompanies.htm)
- [BSP prudential ratios and Philippine financial-system statistics](https://www.bsp.gov.ph/Lists/Report%20on%20the%20Philippine%20Financial%20System/Attachments/34/StatRep_2Sem2025.pdf)
- [BSP bank statistics](https://www.bsp.gov.ph/Statistics/Financial%20Statements/Commercial/PHIL%20NATIONAL%20BANK.aspx)
- [IFRS IAS 7 Statement of Cash Flows](https://www.ifrs.org/issued-standards/list-of-standards/ias-7-statement-of-cash-flows.html)
