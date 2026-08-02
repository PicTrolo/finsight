# FinSight U.S. Valuation Engine

## Forecast Assumptions, Discount-Rate Calibration, and Validation Policy

**Version:** 1.0  
**Research date:** July 31, 2026  
**Scope:** FinSight U.S. public-company valuation engine using SEC filings and approved public economic assumptions  
**Audience:** Valuation researchers, software developers, model validators, and product owners

> This document is a model-design and governance standard, not investment advice. Its numeric ranges are starting parameters for testing. They must be calibrated through walk-forward testing before production use.

---

## 1. Technical Summary

FinSight can build defensible forecasts from public filings, but it should not use a single fixed growth rate, profit margin, or discount rate for every company in a sector. The recommended system is hierarchical:

1. Use company-specific operating facts and numerical guidance disclosed in SEC filings.
2. Normalize the company's annual and quarterly history.
3. Shrink unstable company estimates toward a detailed valuation-archetype benchmark built from SEC data.
4. Fade growth, margins, and returns toward a mature economic state.
5. Apply a versioned discount-rate policy that is honest about the absence of company share-price data.
6. Publish only after data, model-fit, terminal-state, sensitivity, and independent-validation checks pass.

The most important conclusions are:

- **Archetypes determine what to forecast; company data determine the forecast.** A software company, bank, REIT, mine, and utility require different operating drivers. Companies within an archetype still receive company-specific inputs.
- **The production v1 should remain lean.** For an ordinary company, the maintained assumptions should be limited to revenue growth, target operating margin, reinvestment efficiency, and terminal growth. Tax, depreciation, working capital, and dilution should normally be derived from reported company ratios rather than maintained as separate analyst opinions.
- **Three annual years plus eight quarters are usable for a pilot, but not enough to establish a full business cycle.** These cases should use stronger archetype shrinkage and normally receive low-to-medium forecast confidence.
- **The latest trailing-twelve-month period is the starting point, not a separate history to add to annual figures.** Quarterly data provide recency and seasonality; annual data provide structure and longer-run ratios.
- **Growth must be paid for with reinvestment.** Terminal growth without supporting reinvestment and return on invested capital is internally inconsistent.
- **A filing-only engine cannot observe a company market beta or market-value capital weights.** FinSight should call its output a policy-calibrated discount rate, not a precisely observed company WACC.
- **The base U.S. terminal-growth default should start at 2.0%, with a normal 1.0%-2.5% range.** Higher values require explicit support and must remain below the risk-free rate, long-run nominal economic growth, and the discount rate by a safety spread.
- **Sensitivity analysis is part of the valuation, not an optional chart.** Every result needs a valuation range, major-driver sensitivities, and an assumption-quality grade.
- **Validation must cover conceptual soundness, implementation, outcomes, and ongoing monitoring.** Correct arithmetic is insufficient if the model, source data, or assumptions are inappropriate.

The recommended initial production posture is a controlled pilot. Mature, stable non-financial companies, banks with complete regulatory disclosures, and selected utilities or REITs are appropriate early candidates. Pre-profit biotechnology, finite-life resources, complex insurers, and diversified holding companies require specialist inputs and more human review.

---

## 1.1 Lean v1 operating model

FinSight should begin with the smallest model that remains economically coherent.

### Four maintained forecast assumptions

1. Near-term revenue or earnings growth.
2. Target operating margin or ROE.
3. Reinvestment efficiency, normally sales-to-capital or a regulatory-capital requirement.
4. Terminal growth.

### Three maintained discount-rate inputs

1. Monthly U.S. Treasury risk-free rate.
2. Annually approved U.S. ERP.
3. Annually approved archetype beta and target leverage.

The company remains company-specific through its reported cash flows, margins, debt, interest coverage, business mix, and a small rule-based risk adjustment.

### Four standard sensitivities

1. Discount rate.
2. Terminal growth.
3. Revenue growth.
4. Target margin or ROE.

Each specialist archetype may add only one or two essential sensitivities, such as commodity price for a mine or approval probability for biotechnology.

### What v1 should not contain

- machine-learning forecasts;
- daily changes to ERP, beta, or terminal growth;
- company regression beta;
- Monte Carlo simulation;
- dozens of company-risk adjustments;
- complex probability weights for ordinary companies;
- separate analyst-maintained assumptions for every financial-statement line;
- fully automated specialist models when required public inputs are incomplete.

This lean design reduces maintenance without sacrificing the core financial relationships.

---

## 2. Scope and Definitions

### 2.1 What this policy covers

This policy governs:

- annual forecasts used by FCFF, FCFE, DDM, residual-income, EPV, SOTP, NAV/RNAV, REIT, finite-life resource, biotechnology rNPV, BDC, and related models;
- consolidation of annual and quarterly filing data;
- forecast horizons and terminal-state rules;
- revenue, margin, tax, reinvestment, working-capital, capital-structure, payout, and share-count assumptions;
- cost of equity, cost of debt, WACC, and project discount rates;
- scenario and sensitivity design;
- validation, back-testing, confidence, warnings, and publication controls.

This policy does not authorize the use or redistribution of any third-party dataset. Every production source requires a separate legal and licensing review.

### 2.2 Important terms

| Term | Meaning |
|---|---|
| Reported fact | A value taken from a filing without an analytical adjustment |
| Normalized value | A reported value adjusted for a documented non-recurring or non-economic item |
| Forecast value | A future estimate generated by an approved method |
| Proxy | A substitute used because the preferred input is unavailable |
| Archetype | A detailed business model that determines the valuation and forecast method |
| Shrinkage | Moving an unstable company estimate toward a more reliable peer or archetype base rate |
| Fade | Gradually moving growth, margins, return, leverage, or risk toward a mature state |
| TTM | The latest four stand-alone fiscal quarters |
| Terminal state | The point at which growth, margins, reinvestment, return, leverage, and risk are economically sustainable |
| Policy discount rate | A governed estimate built from public assumptions and archetype/company rules when market beta and market weights are unavailable |

---

## 3. Research Basis

The policy follows four well-supported ideas.

First, forecasts should use the objects that best explain the business: volume and price, subscribers and ARPU, stores and same-store sales, production and commodity price, or other operating drivers. CFA Institute describes historical results, base-rate convergence, management guidance, and analyst judgment as common forecast approaches, and recommends connecting operating expenses, working capital, capital investment, and capital structure to the revenue forecast. [CFA Institute - Company Analysis: Forecasting](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/company-analysis-forecasting)

Second, growth is economically linked to reinvestment and return:

```text
Expected Operating Growth = Reinvestment Rate x Marginal ROIC
```

Damodaran's framework emphasizes that historical reinvestment may be noisy, that mature firms generally reinvest less, and that terminal reinvestment must support terminal growth. [Damodaran - Fundamental Determinants of Growth](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/valquestions/growth.htm), [Damodaran - Excess Returns and Terminal Value](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/valquestions/termvalueexreturns.htm)

Third, unusually high or low profitability does not normally persist unchanged forever. Research finds substantial mean reversion in corporate profitability, while its speed differs by industry and company characteristics. [Canarella, Miller, and Nourayi - Firm profitability: Mean-reverting or random-walk behavior?](https://doi.org/10.1016/j.jeconbus.2012.11.002), [CFA Institute - Company Analysis: Forecasting](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/company-analysis-forecasting)

Fourth, model validation requires more than checking formulas. Federal Reserve model-risk guidance organizes validation around conceptual soundness, outcomes analysis, ongoing monitoring, governance, and effective independent challenge. FinSight is not a bank and this guidance is not legally binding on the application, but it is a strong model-governance standard. [Federal Reserve - Supervisory Guidance on Model Risk Management](https://www.federalreserve.gov/frrs/guidance/supervisory-guidance-on-model-risk-management.htm)

---

# Part I - Forecast-Assumption Policy

## 4. Historical Data and Frequency Consolidation

### 4.1 Preferred and minimum history

| Data history | Recommended treatment |
|---|---|
| At least 5 annual years plus 8 quarters | Preferred for ordinary companies |
| 3 annual years plus 8 quarters | Pilot-usable with stronger archetype shrinkage |
| Fewer than 3 annual years | Screening only unless contractual or asset-level data support the forecast |
| Cyclical company without a full cycle | Use an external cycle-normalization rule or withhold a high-confidence result |
| Major acquisition, disposal, or accounting change | Recast history if possible; otherwise lower confidence and require review |

SEC Company Facts can provide machine-readable annual and quarterly XBRL facts without authentication, but custom tags, fiscal calendars, amendments, and company-specific dimensions still require mapping and validation. [SEC - EDGAR Application Programming Interfaces](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)

### 4.2 How annual and quarterly data should be combined

Do not add annual observations and quarterly observations as if they were independent periods.

1. Reconstruct stand-alone quarters from year-to-date filings when necessary.
2. Form TTM values from the latest four stand-alone quarters.
3. Use the TTM period as forecast Year 0 when it is complete and reconciled.
4. Use annual data for structural ratios, normalization, cycle analysis, and long-run trends.
5. Use quarterly data for recency, seasonality, inflection detection, and the latest run rate.
6. Preserve the issuer's fiscal calendar, including 52/53-week years and non-calendar quarters.
7. Reconcile the sum of stand-alone quarters to the annual filing before using them together.

### 4.3 Required normalization

Before forecasting, separate:

- continuing operations from disposed businesses;
- organic growth from acquired revenue when disclosed;
- recurring expenses from restructuring, impairment, litigation, disaster, or unusual gains and losses;
- operating cash from financing and non-operating items;
- maintenance investment from expansion investment where support exists;
- stock-based compensation from cash compensation while still treating it as an economic cost;
- reported tax from one-time tax benefits, valuation-allowance changes, and discrete items;
- current share count from fully diluted share exposure.

Every adjustment must retain the filing accession, period, reported value, adjusted value, reason code, and reviewer.

---

## 5. Forecast Hierarchy

FinSight should use the first reliable method available:

1. **Filed numerical guidance or contractual schedule.** Use only specific numerical guidance contained in an SEC filing or incorporated filing. Do not convert optimistic narrative into a number.
2. **Bottom-up operating drivers.** Examples include units x price, users x monetization, stores x same-store sales, production x realized price, or rate base x allowed return.
3. **Segment forecast.** Forecast material segments separately when their economics differ.
4. **Normalized company history.** Use robust medians and CAGRs rather than a single recent period.
5. **SEC-derived archetype base rate.** Use a peer distribution built from companies with similar economics.
6. **Broad industry or macro fallback.** Use only when more specific evidence is unavailable.

The forecast record must identify which level supplied each assumption.

---

## 6. Forecast Horizon and Terminal-State Test

### 6.1 Initial horizon by archetype

| Archetype | Initial explicit forecast |
|---|---:|
| Mature stable non-financial | 5 years |
| High-growth or material margin transition | 10 years only when Year 5 is not stable |
| Bank, insurer, utility, or equity REIT | 5 years |
| Cyclical industrial, semiconductor, refining | 5 years using normalized mid-cycle inputs; extend only when necessary |
| Resource producer | Remaining reserve or project life |
| Clinical biotechnology | Milestone-by-milestone rNPV |
| ETF | No corporate forecast |

### 6.2 Terminal state is a condition, not merely a date

A perpetuity may begin only when all of these tests pass:

- revenue growth is within the approved terminal-growth range;
- operating margin is within a defensible steady-state range;
- marginal ROIC and reinvestment are mutually consistent;
- leverage and the discount rate reflect a sustainable capital structure;
- tax reflects a mature cash-tax rate;
- no major patent cliff, reserve depletion, concession expiry, restructuring, or temporary loss remains just beyond the forecast;
- the final two forecast years do not contain an unexplained sharp change.

If the tests fail at Year 5, extend the fade period. If the company cannot credibly reach a terminal state within the maximum approved horizon, use a finite-life, scenario, asset, or no-publication result instead of forcing a perpetuity.

---

## 7. Revenue-Growth Assumptions

### 7.1 Provisional formula for short history

For a company with only three annual years and eight quarters, and no reliable filed guidance or operating-driver forecast:

```text
Year-1 Growth =
    30% x Latest TTM YoY Growth
  + 30% x Available 3-Year CAGR
  + 40% x Detailed Archetype Median Growth
```

These weights are an engineering prior, not an established universal truth. The stronger peer weight recognizes the limited company history. Walk-forward testing must replace the initial weights with archetype-specific coefficients.

With five or more stable annual years, FinSight may increase the total company-specific weight to 70%-80%, subject to forecast-error testing.

### 7.2 Robust estimation rules

- Use medians or winsorized values when a year is unusually distorted.
- Separate acquired growth when acquisition data are disclosed.
- Do not annualize one exceptional quarter without a seasonal check.
- Do not assume a company can gain market share indefinitely.
- Large companies require a size sanity check: projected cumulative revenue should remain plausible relative to the public market or economic base.
- Negative historical growth should not automatically be forced to positive growth.

### 7.3 Growth fade

A transparent fade equation is:

```text
Growth_t = Terminal Growth
         + (Initial Growth - Terminal Growth) x Persistence^(t - 1)
```

Initial persistence ranges:

| Business condition | Persistence | Annual gap closed |
|---|---:|---:|
| Regulated, contracted, or highly recurring | 0.85-0.95 | 5%-15% |
| Demonstrably durable competitive position | 0.75-0.90 | 10%-25% |
| Ordinary mature company | 0.65-0.80 | 20%-35% |
| Highly cyclical or extreme recent growth | 0.40-0.70 | 30%-60% |

The persistence parameter must be calibrated by archetype. A "moat" label alone is not enough to justify slow fade.

---

## 8. Operating-Margin Assumptions

### 8.1 Starting and target margins

```text
Normalized Starting Margin =
    Robust Median of TTM and Available Normalized Annual Margins
```

Initial target weighting:

| Evidence quality | Company-normalized margin | Archetype median |
|---|---:|---:|
| Stable with at least 5 reliable years | 70% | 30% |
| Moderate volatility or 3-4 years | 50% | 50% |
| Loss-making, structurally changed, or short history | 25% | 75% |

The target is not automatically the peer median. A company can retain a premium or discount when filings and history support durable economics.

### 8.2 Margin fade

```text
Margin_t = Target Margin
         + (Starting Margin - Target Margin) x Persistence^t
```

Use slower reversion for regulated, contracted, or demonstrably recurring businesses. Use faster normalization for cyclical peaks, temporary shortages, unusually high commodity spreads, or restructuring benefits that lack support.

Research supports mean reversion in profitability but does not establish one universal rate for every company. FinSight should initialize broad persistence bands, then estimate realized reversion by archetype through back-testing.

### 8.3 Loss-making companies

A loss-making company may not be forecast to peer profitability merely because peers are profitable. A path to positive margin requires:

- adequate liquidity or financing runway;
- a credible gross-margin structure;
- operating-expense scaling that is consistent with business drivers;
- evidence that the addressable revenue base can support fixed costs;
- dilution and financing needs;
- downside and failure scenarios.

Otherwise, publish a scenario or survival analysis rather than a conventional base DCF.

---

## 9. Reinvestment, Capital Expenditure, and Working Capital

### 9.1 Growth and reinvestment must agree

When direct CapEx forecasting is noisy, use:

```text
Reinvestment_t = Change in Revenue_t / Sales-to-Capital Ratio_t

Change in NWC_t =
    Normalized NWC-to-Revenue Ratio x Change in Revenue_t

Net CapEx_t = Reinvestment_t - Change in NWC_t

CapEx_t = Net CapEx_t + D&A_t
```

Use company medians shrunk toward archetype medians. Asset-light and capital-heavy archetypes need separate benchmark pools.

### 9.2 Detailed forecast when disclosures support it

Prefer a detailed schedule when possible:

- maintenance CapEx based on asset condition, useful lives, depreciation, and disclosed plans;
- growth CapEx based on capacity additions and revenue growth;
- D&A based on depreciable assets and useful-life patterns;
- receivables, inventory, and payables based on days or turnover;
- lease investment and lease liabilities treated consistently;
- capitalized software, content, and R&D treated consistently with operating profit and ROIC.

CFA Institute notes that maintenance CapEx is often related to D&A while growth CapEx should be connected to strategy, expansion, and revenue growth. [CFA Institute - Company Analysis: Forecasting](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/company-analysis-forecasting)

### 9.3 Terminal reinvestment

```text
Terminal Reinvestment Rate = Terminal Growth / Terminal Marginal ROIC

Terminal FCFF =
    Terminal NOPAT x (1 - Terminal Reinvestment Rate)
```

This prevents the model from giving the company perpetual growth for free. If terminal marginal ROIC equals WACC, growth does not create additional economic value. [Damodaran - Answer to Terminal-Value Question](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/valquestions/a11.htm)

### 9.4 Working-capital rules

- Use DSO, inventory days, and DPO where operationally meaningful.
- Preserve structurally negative working capital for subscription, marketplace, restaurant, and some retail models.
- Do not treat cash, investments, debt, or financing balances as operating working capital.
- Normalize temporary inventory builds and supply disruptions.
- Use COGS rather than revenue for inventory and payable days where appropriate.

---

## 10. Tax, Debt, Payout, and Share Count

### 10.1 Tax

- Start with the normalized effective tax rate from the tax reconciliation.
- Model net operating losses and tax credits explicitly when material.
- Move toward a mature cash-tax rate based on the company's geographic income mix and applicable law.
- Do not automatically apply the U.S. federal statutory rate to a multinational group.
- Use the marginal tax rate for the debt tax shield only when the company is expected to use the deduction.

### 10.2 Debt and interest

- Use the contractual maturity schedule and disclosed borrowing rates for near-term interest.
- Forecast refinancing at the approved current cost of debt.
- Use APV rather than constant WACC when leverage changes materially.
- Do not assume continuous refinancing for a company with inadequate interest coverage.

### 10.3 Dividends and repurchases

- Dividends must be supported by distributable cash, regulatory capital, and policy.
- Repurchases do not create value merely by reducing share count; they also use cash.
- Do not extrapolate an unusually large repurchase as a permanent percentage of earnings.
- For DDM and bank models, payout, retention, growth, and ROE must reconcile.

### 10.4 Stock-based compensation and dilution

- Treat stock-based compensation as an economic cost.
- Forecast dilution from options, RSUs, convertibles, and employee plans.
- If expense is added back in cash flow, include the offsetting economic cost through dilution or a replacement-compensation treatment.
- Use fully diluted shares for per-share value.

---

## 11. Terminal-Growth Policy

### 11.1 Initial U.S. configuration

| Condition | Terminal growth |
|---|---:|
| Base mature going concern | 2.0% |
| Normal sensitivity range | 1.0%-2.5% |
| Structurally declining business | 0%-1.0% |
| Durable mature leader with supported reinvestment | Up to 2.5% |
| Finite resource, contract, patent, or concession | No unsupported perpetuity |

The June 2026 Federal Reserve projections show 2.0% longer-run real GDP growth and 2.0% longer-run PCE inflation. A corporation cannot outgrow the economy forever without eventually becoming implausibly large, so a 2.0% base company growth rate is conservative relative to approximately 4% nominal macro growth. [Federal Reserve - June 2026 Economic Projections](https://www.federalreserve.gov/monetarypolicy/fomcprojtabl20260617.htm)

### 11.2 Dynamic ceilings

```text
Maximum Terminal Growth =
    minimum(
        2.5%,
        Risk-Free Rate - 1.0%,
        Approved Long-Run Nominal GDP Growth - 1.0%
    )
```

And:

```text
Discount Rate - Terminal Growth >= 2.5 percentage points
```

A spread below 3.5 percentage points should generate a prominent sensitivity warning even when the hard 2.5-point floor passes.

Damodaran recommends keeping stable growth no higher than long-run economic growth and commonly no higher than the risk-free rate. [Damodaran - Project Questions](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/project/prques.htm)

### 11.3 Terminal ROIC

| Competitive state | Initial terminal marginal ROIC rule |
|---|---|
| No durable advantage | Fade toward WACC |
| Durable, evidenced advantage | WACC plus 1-3 percentage points |
| Regulated utility | Consistent with allowed return and regulatory capital |
| Declining or disrupted business | At or below WACC; consider finite or no-growth value |

A terminal ROIC premium requires at least five years of defensible excess returns, stable unit economics, and an archetype comparison. Current extraordinary ROIC should not be carried forever.

---

## 12. Archetype Forecast Matrix

| Archetype | Forecast first | Key normalization | Terminal treatment |
|---|---|---|---|
| Mature software | Recurring revenue, retention, margin, R&D, SBC | Capitalize R&D for ROIC analysis; separate dilution | 7-10 year fade if excess growth remains |
| Pre-profit software/platform | Users or ARR, monetization, gross margin, burn, financing | Failure, dilution, and survival scenarios | No perpetuity until positive sustainable cash flow |
| Semiconductors/hardware | Units, ASP, utilization, inventory, R&D, CapEx | Mid-cycle revenue and margin | 7-10 year cycle-aware fade |
| Consumer brands | Volume, price/mix, input cost, advertising | Separate price-led growth from volume | Mature FCFF with normalized margin |
| Retail/restaurants | Same-store sales, units, ticket, traffic, leases | Separate new units from comparable sales | Unit economics and maintenance investment |
| Industrials/aerospace | Backlog conversion, orders, margin, working capital | Backlog is not automatically revenue | Mid-cycle or contract-aware |
| Transportation | Volume, yield, capacity, fuel, fleet, leases | Normalize cycle and asset replacement | Asset/network DCF |
| Telecom/media | Subscribers, ARPU, churn, network/content spend | Spectrum, content, and lease consistency | Mature FCFF or SOTP |
| Bank | Loan/deposit growth, NIM, credit loss, RWA, CET1, ROE | Normalize credit cycle and unusual reserve releases | Continuing residual income; use Ke |
| Insurer | Premium, combined ratio/spread, reserves, capital | Normalize catastrophe and reserve development | Excess-return or distributable capital; use Ke |
| Asset manager/exchange | AUM or transaction volume, fee rate, margin | Normalize performance fees and cycles | FCFF/DDM as appropriate |
| Utility | Rate base, allowed return, CapEx, financing | Separate regulated and merchant operations | Rate-base model or DDM |
| Equity REIT | Same-property NOI, occupancy, rent, recurring CapEx, debt | Reconcile FFO to sustainable AFFO | AFFO/distribution DCF; NAV only with support |
| Property developer | Project schedule, sales, remaining cost, debt | Separate completed, under-development, and land | RNAV/project DCF |
| Oil and gas | Production, reserve decline, price, cost, development | Use public commodity scenarios, not spot extrapolation | Finite reserve/project DCF |
| Mining | Reserve, grade, recovery, production, cost, closure | Use technical-report scope and life | Life-of-mine NAV |
| Pharmaceutical | Product revenue, patent expiry, pipeline, R&D | Product/pipeline SOTP | Product finite life plus mature business |
| Clinical biotechnology | Milestones, probability, timing, cost, peak sales | Stage-specific probability and financing | rNPV; avoid risk double counting |
| Holding company | Each segment separately | Eliminate cross-holdings and parent costs | SOTP |
| ETF | Filing NAV and units | Filing staleness | No corporate forecast |

For commodity assumptions, use public scenario sources such as EIA for the near term and fade toward a normalized real price rather than extrapolating the latest price. [U.S. EIA - Short-Term Energy Outlook](https://www.eia.gov/outlooks/steo/)

For biotechnology rNPV, probability-adjusted cash flows should not also receive a discount-rate premium for the same technical failure risk. WIPO explicitly separates development probability from the general cost of capital. [WIPO - IP Valuation in Biotechnology and Pharmaceuticals](https://www.wipo.int/web-publications/intellectual-property-valuation-in-biotechnology-and-pharmaceuticals/en/3-the-income-approach.html)

---

# Part II - Discount-Rate Calibration

## 13. Core Principle: Match the Rate to the Cash Flow

| Valuation claim | Discount rate |
|---|---|
| FCFF or operating enterprise value | WACC |
| FCFE, DDM, residual income | Cost of equity |
| Bank, insurer, mortgage REIT | Cost of equity; do not use ordinary corporate WACC |
| Project or segment | Project/segment rate matched to its operating and financing risk |
| Probability-adjusted biotechnology cash flow | General systematic/business discount rate after explicit technical-risk adjustment |
| Real cash flow | Real discount rate |
| Nominal cash flow | Nominal discount rate in the same currency |

Do not raise both the discount rate and reduce the cash flow for the same risk. That double-counts risk.

---

## 14. Cost of Equity

### 14.1 Policy formula

```text
Ke = Risk-Free Rate
   + Levered Policy Beta x Equity Risk Premium
   + Approved Company-Specific Overlay
```

The company-specific overlay should normally be zero. Use it only for objective filing-derived risks not already captured by the archetype beta, leverage, forecast scenarios, or cash-flow normalization.

### 14.2 Risk-free rate

Recommended production rule:

- use the U.S. Treasury yield in the forecast currency;
- use a controlled monthly 10-year Treasury snapshot for ordinary going concerns;
- consider 20- or 30-year duration only when it better matches exceptionally long-duration cash flows;
- retain source date, tenor, nominal/real basis, and methodology version;
- refresh at each formal valuation or monthly, not simply to make values move daily.

The U.S. Treasury publishes official daily yield-curve data and an XML feed. [U.S. Treasury - Daily Treasury Rates](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve), [U.S. Treasury - XML Feed](https://home.treasury.gov/treasury-daily-interest-rate-xml-feed)

### 14.3 Equity risk premium

The Federal Reserve and Treasury do not publish an official U.S. equity risk premium. FinSight therefore needs an approved external public methodology or a governed internal policy assumption.

Recommended v1 initialization:

| ERP case | Initial value |
|---|---:|
| Base policy ERP | 4.5% |
| Low sensitivity | 4.0% |
| High sensitivity | 5.5% |

This is a conservative policy range, not a statement that the true ERP is observable. Damodaran's July 1, 2026 forward implied ERP was approximately 4.18% under his adjusted-payout method, illustrating both the scale and the need for an effective date and methodology. [Damodaran - Current ERP Data](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/home.htm)

Production requirements:

- legal review of source and commercial-use rights;
- annual governance review, with an interim change only after a material regime shift;
- no silent switching between historical and implied ERP methods;
- save the value, source, method, and effective date with every valuation;
- sensitivity testing even when the base ERP is unchanged.

### 14.4 Filing-only beta limitation

Company market beta requires historical company and market prices. If FinSight does not use price data, it cannot honestly claim to calculate an observed company beta.

The practical alternative is a bottom-up policy beta:

```text
Company Unlevered Policy Beta =
    Sum(Segment Weight_i x Archetype Unlevered Beta_i)

Levered Policy Beta =
    Unlevered Policy Beta
    x [1 + (1 - Marginal Tax Rate) x Debt / Equity]
```

Damodaran supports bottom-up beta because it can reflect business mix and leverage and can reduce the noise of a single-company regression. [Damodaran - Bottom-Up Beta](https://pages.stern.nyu.edu/~adamodar/pdfiles/eqnotes/dcfall2pgOld.pdf)

Initial unlevered-beta bands:

| Fundamental risk class | Unlevered beta |
|---|---:|
| Regulated or strongly contracted | 0.65-0.85 |
| Defensive and stable | 0.80-1.00 |
| Ordinary mature operating company | 0.90-1.15 |
| Cyclical or high operating leverage | 1.10-1.40 |
| Pre-profit or exceptionally uncertain operating model | 1.30-1.70 |

These bands are bootstrapping ranges. FinSight should calibrate archetype betas annually against an approved public or licensed reference and should not publish the full reference dataset without permission.

### 14.5 Segment weighting

Preferred segment weights:

1. intrinsic segment value, when independently available;
2. normalized segment operating income when positive and comparable;
3. segment revenue when income is unavailable;
4. equal weights only as a low-confidence fallback.

Material segments with different risk should use SOTP and segment discount rates.

### 14.6 Company-specific risk overlay

Avoid vague additions for "quality" or "uncertainty." Approved triggers may include:

- unusually high normalized revenue or EBIT volatility relative to the archetype;
- material customer, product, supplier, or geographic concentration disclosed in filings;
- weak interest coverage or refinancing pressure not already modeled in cash flows;
- exceptionally high fixed-cost operating leverage;
- unusually strong regulated or contracted revenue protection.

Lean v1 control:

| Filing-derived condition | Cost-of-equity adjustment |
|---|---:|
| Normal coverage and no exceptional concentration | 0.0% |
| Moderate risk: weak-but-adequate coverage or one material concentration | +0.5% |
| High risk: weak coverage plus concentration or major refinancing exposure | +1.0% and review |
| Distress or going-concern uncertainty | Do not use a rate plug; use a distress scenario or withhold |

Do not use negative overlays in v1. A lower-risk archetype is already reflected in its beta. This avoids turning the overlay into a subjective quality score.

Do not add a separate size premium for the planned U.S. 500 universe unless research shows it adds explanatory value after beta and business risk. Otherwise it can double-count risk.

---

## 15. Cost of Debt

### 15.1 Source hierarchy

1. Current effective yield or borrowing rate on a representative recent financing disclosed in a filing.
2. Public issuer rating mapped to an approved current public spread source.
3. Synthetic credit category based on normalized interest coverage and leverage.
4. Disclosed interest expense divided by average debt, adjusted for refinancing conditions.
5. Conservative archetype fallback with low confidence.

### 15.2 Formula

```text
Pre-Tax Cost of Debt = Risk-Free Rate + Default Spread

After-Tax Cost of Debt =
    Pre-Tax Cost of Debt x (1 - Usable Marginal Tax Rate)
```

For an unrated company, synthetic ratings can be estimated from interest coverage and used to select a spread. [Damodaran - Synthetic Rating and Cost of Debt](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/valquestions/syntrating.htm)

Do not hard-code an old rating spread table. Store rating thresholds and market spreads separately; refresh spreads at least quarterly. Some apparently public series contain third-party copyrighted data, so commercial rights must be confirmed before production use.

### 15.3 Credit controls

- Use normalized EBIT or EBITDA consistently with the approved coverage table.
- Model lease interest consistently.
- If interest coverage is below 1.0x, the company is distressed or refinancing-dependent; ordinary WACC is not reliable.
- If a tax shield cannot be used, do not apply it immediately.
- If leverage changes materially, use APV or a year-specific WACC.

---

## 16. Capital Weights and WACC Without Share Prices

### 16.1 WACC

```text
WACC =
    E / (D + E + P) x Ke
  + D / (D + E + P) x Kd x (1 - Tax Rate)
  + P / (D + E + P) x Kp
```

Book-value weights are not economically equivalent to market-value weights. Damodaran specifically cautions against book weights. [Damodaran - Market Value Debt and Capital Weights](https://pages.stern.nyu.edu/adamodar/New_Home_Page/valquestions/a14.htm)

### 16.2 Recommended lean filing-only workaround

Do not use an iterative capital-structure model in v1.

1. Assign each archetype an annually approved target debt/equity mix.
2. Use that mix for the policy WACC.
3. Compare the company's filing-derived book leverage with the archetype target.
4. If the difference is material, add a warning or use APV/manual review rather than automatically changing several connected assumptions.

This is simpler, more stable, and honest about the absence of market weights. The output must be labeled `policy_calibrated`, not `market_observed`.

### 16.3 Financial institutions

For banks, insurers, BDCs, and mortgage REITs:

- use cost of equity for residual income, DDM, and distributable-capital models;
- do not treat deposits, policyholder balances, or ordinary funding liabilities as corporate debt in WACC;
- use an equity-risk archetype calibrated directly for that institution type;
- model regulatory capital and distributions inside the cash flows.

---

## 17. Special Discount-Rate Cases

| Case | Policy |
|---|---|
| Utility regulated segment | Rate consistent with regulated business risk and allowed capital structure; separate merchant activities |
| Mine or oil/gas project | Project-specific real or nominal rate; match commodity and inflation basis; no parent WACC shortcut |
| SOTP | Each segment receives its own rate; parent cash and debt handled separately |
| REIT property DCF | Property/lease cash-flow rate consistent with debt and asset risk; equity AFFO/DDM uses Ke |
| Biotech rNPV | Probability-adjust technical failure in cash flows; discount remaining systematic/business risk without double counting |
| Distressed issuer | Scenario/APV or probability-weighted recovery; ordinary constant WACC may be meaningless |
| Changing leverage | APV or annual WACC schedule |
| Foreign-currency segment | Discount in the same currency as the cash flow and translate value consistently |

---

## 18. Discount-Rate Update Frequency

| Input | Routine refresh | Immediate trigger |
|---|---|---|
| Treasury risk-free rate | Monthly and each formal valuation | Material rate regime change |
| ERP | Annual governance review | Methodology or major market-regime change |
| Archetype unlevered beta | Annual calibration | Structural industry change |
| Company business mix | Each 10-K; review each 10-Q | Acquisition, disposal, reorganization |
| Leverage and capital weights | Each filing/valuation | Financing, repurchase, acquisition |
| Cost of debt | Each filing and quarterly spread review | Refinancing, downgrade, covenant stress |
| Tax shield | Each annual tax review | NOL, law, or profitability change |
| Company overlay | Each valuation | New concentration, distress, regulation, contract |

Every saved result must retain the full discount-rate snapshot.

---

# Part III - Validation and Sensitivity Rules

## 19. Validation Framework

FinSight should maintain four separate validation layers:

1. **Conceptual validation:** Is the archetype, model, cash-flow claim, and economic logic appropriate?
2. **Data and implementation validation:** Are periods, units, signs, formulas, mappings, and code correct?
3. **Outcome validation:** How well did prior forecasts predict realized revenue, margins, cash flow, capital, and dividends?
4. **Ongoing monitoring:** Has a new filing, restatement, business change, or model-performance deterioration made the prior configuration unreliable?

Independent review should be performed by someone other than the person who designed or coded the model whenever practical.

---

## 20. Data Validation

### 20.1 Required checks

- CIK, legal entity, ticker, filing form, and fiscal-period identity;
- amended filing precedence;
- annual, YTD, stand-alone quarter, and TTM reconciliation;
- unit and scaling validation;
- instant versus duration fact validation;
- XBRL standard versus extension-tag mapping;
- dimensional and segment-context validation;
- statement equation and cash-flow roll-forward;
- diluted-share reconciliation;
- enterprise-to-equity or book-equity bridge;
- acquisition, disposal, restatement, and fiscal-calendar changes;
- specialist inputs such as reserves, capital ratios, rate base, or pipeline stage.

### 20.2 Initial reconciliation tolerances

```text
Balance-Sheet Difference Tolerance =
    maximum(0.10% of Total Assets, 2 x Filing Rounding Unit)

Cash-Flow Roll-Forward Tolerance =
    maximum(0.10% of Ending Cash, 2 x Filing Rounding Unit)

Annual-to-Quarter Sum Tolerance =
    maximum(0.50% of Annual Amount, 4 x Filing Rounding Unit)
```

These are initial engineering tolerances. Exact XBRL facts should reconcile more tightly; a tolerance does not excuse a period, dimension, or sign error.

---

## 21. Hard Model-Validity Gates

Do not publish an official intrinsic value when:

- the company or security is misclassified;
- the selected model does not match the claim on cash flow;
- material historical inputs cannot be reconciled;
- terminal growth is at or above its approved ceiling;
- discount rate minus terminal growth is below 2.5 percentage points;
- the forecast has not reached a sustainable terminal state;
- positive terminal cash flow is unsupported;
- a finite-life asset is given an unsupported perpetuity;
- probability-adjusted cash flow also receives a discount premium for the same risk;
- an equity model uses WACC or FCFF uses Ke;
- banks or insurers are forced through ordinary corporate WACC;
- negative equity, distress, or refinancing risk makes the ordinary model invalid;
- fully diluted shares cannot be estimated;
- a specialist model lacks a material input such as reserves, regulatory capital, property value, or development probability;
- material warnings remain unresolved.

The valid output in these cases is `manual_review`, `screening`, or `insufficient`, not a fabricated number.

---

## 22. Terminal-Value and Economic Checks

| Check | Warning | Review/block |
|---|---|---|
| Terminal value / enterprise value | Above 75% | Above 85% requires review |
| Terminal growth | Above 2.0% | Above 2.5% requires exceptional support |
| Discount rate minus g | Below 3.5 points | Below 2.5 points blocks |
| Terminal ROIC premium | Above WACC + 1 point | Above WACC + 3 points requires exceptional evidence |
| Terminal margin | Above archetype 75th percentile | Above 90th percentile without evidence |
| Terminal reinvestment | Does not match g/ROIC | Internal inconsistency blocks |
| Forecast horizon | Still fading materially in last year | Extend or block perpetuity |
| Share dilution | Material but unmodeled | Blocks per-share publication |

The 75% and 85% terminal-value levels are warning and review thresholds, not proof that a valuation is wrong. Long-duration businesses can legitimately have large terminal values. The purpose is to identify assumption concentration.

---

## 23. Sensitivity and Scenario Policy

### 23.1 Sensitivity versus scenario

- **Sensitivity analysis** changes one or two assumptions while holding the rest of the base case constant.
- **Scenario analysis** changes a coherent set of assumptions together to represent a plausible business outcome.

Federal Reserve guidance makes a similar distinction between testing parameters and modeling a possible real-world outcome. [Federal Reserve - Interest-Rate Risk Advisory](https://www.federalreserve.gov/frrs/guidance/interest-rate-risk-interagency-advisory.htm)

### 23.2 Mandatory DCF sensitivities

Every FCFF or FCFE DCF should include:

- discount rate: base plus/minus 1.0 percentage point;
- terminal growth: base plus/minus 0.5 points, within hard bounds;
- Year-1 to Year-3 revenue growth: base plus/minus 2 points;
- target operating margin: base plus/minus 2 points;
- a two-way discount-rate/terminal-growth matrix;

Reinvestment efficiency remains a validation check and becomes a sensitivity only when it is a major value driver.

### 23.3 Archetype-specific sensitivities

| Archetype | Required sensitivity |
|---|---|
| Bank | Ke +/-1 point; normalized ROE +/-2 points; one credit-loss case |
| Insurer | Ke +/-1 point; combined ratio or spread |
| Utility | Ke/WACC +/-1 point; allowed return or rate-base growth |
| REIT | Ke +/-1 point; NOI +/-5% |
| Property NAV | Asset value +/-10%; remaining cost |
| Mining/oil and gas | Commodity price +/-20%; operating cost +/-10% |
| Biotech rNPV | Approval probability +/-20% relative; launch +/-1 year |
| Software/platform | Growth +/-3 points; target margin +/-3 points |
| Semiconductor/cyclical | Mid-cycle revenue and margin |
| Holding company | Segment value +/-15%; parent debt/cost |

Ranges should widen when historical volatility or back-testing error is larger. They should not be narrowed to make the valuation appear precise.

### 23.4 Scenario design

Use at least downside, base, and upside scenarios for material uncertainty. Scenarios should be coherent:

- downside: lower demand, weaker price/mix, lower margin, slower working-capital release, and higher financing stress;
- base: normalized company/archetype forecast;
- upside: better demand and execution, but with the additional reinvestment required to support growth.

Do not assign probabilities merely to create a weighted number. Use probability weighting only where the outcomes are genuinely discrete and the probability framework is supported, such as clinical development, project approval, or distress.

---

## 24. Back-Testing and Calibration

### 24.1 Walk-forward method

For each historical valuation date:

1. use only information available on that date;
2. generate one-, three-, and five-year forecasts;
3. compare forecasts with subsequently reported outcomes;
4. repeat across issuers within the same archetype;
5. compare against simple baselines;
6. recalibrate only using a training sample;
7. confirm performance on a separate holdout sample.

### 24.2 Baselines

The production method should outperform or clearly add explanatory value over:

- no growth/change;
- latest TTM carried forward;
- three-year historical median;
- simple historical CAGR;
- pure archetype median.

Complexity is not justified if a simple baseline forecasts better.

### 24.3 Metrics

| Forecast item | Primary validation metric |
|---|---|
| Revenue | Median absolute percentage error and signed bias |
| Operating margin | Median absolute error in basis points |
| FCFF/FCFE | WAPE or scaled absolute error; avoid percentage error near zero |
| Bank ROE/NIM/loss rate | Absolute basis-point error and bias |
| Capital or share count | Absolute and percentage error |
| Scenario range | Realized coverage rate |
| Model confidence | Error by confidence grade |

Do not back-test intrinsic value solely against later stock price. A market price is not ground truth for intrinsic value and would undermine the filing-only design. Back-test the forecasted fundamentals, model logic, and consistency. Use independent reference valuations for a smaller golden test set.

### 24.4 Initial recalibration schedule

- quarterly monitoring of recent one-year errors and failure rates;
- annual archetype recalibration;
- immediate review after a material taxonomy, accounting, regulatory, or business-model change;
- independent validation before a new archetype is released publicly.

---

## 25. Confidence and Publication Rules

### 25.1 Rule-based confidence

Do not maintain a complicated weighted score in v1.

| Grade | Rule |
|---|---|
| High | At least 5 reliable annual years; complete input mapping; validated archetype; no material proxy; all hard checks pass |
| Medium | At least 3 annual years plus 8 quarters; model is valid; limited peer/proxy use; all hard checks pass |
| Low/Screening | Short or unstable history, material peer fallback, or high terminal dependence |
| Manual review | Specialist input, structural change, distress, or unresolved warning |
| Insufficient | A hard gate fails or a material required input is unavailable |

### 25.2 Publication states

| State | Meaning |
|---|---|
| Publish - High | Complete inputs, stable history, validated archetype, low proxy reliance |
| Publish - Medium | Valid model with identifiable uncertainty and a sufficiently wide range |
| Screening - Low | Useful estimate but material proxies or short history; not an official point value |
| Manual review | A warning requires analyst judgment |
| Insufficient | The model cannot be supported from available public information |

With only three annual years and eight quarters, an ordinary company should normally start no higher than Medium confidence and may remain Low if the business is cyclical or structurally changed.

### 25.3 Reader-facing output

Every published valuation should show:

- intrinsic-value range and clearly labeled base case;
- financial period and valuation date;
- model and archetype;
- forecast horizon;
- main growth, margin, reinvestment, discount-rate, and terminal assumptions;
- assumption effective dates;
- confidence grade;
- major sensitivity table;
- warnings and material proxies;
- statement that the estimate is model-dependent and not a recommendation.

---

# Part IV - Implementation Standard

## 26. Minimum Assumption Snapshot

```json
{
  "valuation_date": "YYYY-MM-DD",
  "financial_period_end": "YYYY-MM-DD",
  "forecast_basis": "TTM",
  "forecast_horizon_years": 5,
  "history_annual_years": 3,
  "history_quarters": 8,
  "forecast_method_by_driver": {},
  "revenue_growth": [],
  "operating_margin": [],
  "tax_rate": [],
  "capex": [],
  "depreciation_amortization": [],
  "change_in_nwc": [],
  "reinvestment_rate": [],
  "marginal_roic": [],
  "share_count": [],
  "risk_free_rate": {
    "value": 0,
    "tenor": "10Y",
    "effective_date": "YYYY-MM-DD",
    "source": "U.S. Treasury"
  },
  "equity_risk_premium": {
    "value": 0,
    "method": "approved_policy",
    "effective_date": "YYYY-MM-DD",
    "source": ""
  },
  "unlevered_policy_beta": 0,
  "company_rate_overlay": 0,
  "cost_of_equity": 0,
  "pre_tax_cost_of_debt": 0,
  "wacc": 0,
  "terminal_growth": 0,
  "terminal_roic": 0,
  "assumption_version": "",
  "source_accessions": [],
  "proxy_fields": [],
  "warnings": []
}
```

## 27. Forecast and Validation Flow

```text
Identify issuer and security
    -> classify valuation archetype
    -> ingest and reconcile annual/quarterly facts
    -> normalize reported history
    -> test company-specific driver availability
    -> build SEC-derived archetype fallback
    -> forecast revenue and operating drivers
    -> forecast margins, tax, reinvestment, and shares
    -> test terminal-state readiness
    -> calibrate policy discount rate
    -> run primary and supporting models
    -> run scenarios and sensitivities
    -> perform data, model, terminal, and bridge checks
    -> assign confidence and publication state
    -> independent review where required
    -> save immutable source and assumption snapshot
    -> publish range or withhold
```

## 28. Recommended Initial Configuration

| Parameter | Initial production setting | Status |
|---|---:|---|
| Preferred history | 5 annual + 8 quarters | Research/practice based |
| Pilot minimum | 3 annual + 8 quarters | Controlled policy |
| Mature forecast horizon | 5 years | Practice based |
| Transition forecast horizon | 8-10 years | Practice based |
| Short-history growth weights | 30% TTM / 30% 3Y / 40% archetype | Provisional; back-test |
| Base terminal growth | 2.0% | Research-informed policy |
| Normal terminal-growth range | 1.0%-2.5% | Research-informed policy |
| Minimum discount-minus-growth spread | 2.5 points | Conservative control |
| Spread warning | Below 3.5 points | Conservative control |
| Base policy ERP | 4.5%, reviewed annually | Provisional; source-governed |
| ERP sensitivity | 4.0%-5.5% | Provisional |
| Terminal-value warning | Above 75% | Review control |
| Terminal-value mandatory review | Above 85% | Review control |
| Company rate overlay | 0%, +0.5%, or +1.0% | Provisional rule |
| Standard sensitivities | Rate, g, growth, margin | Lean production rule |

No provisional number should become permanent merely because it has been coded.

---

## 29. Limitations and Failure Modes

1. **No market prices means no observed company beta or market-value capital structure.** The discount rate is a policy estimate.
2. **SEC Company Facts is not a perfectly standardized database.** Extension tags, dimensions, fiscal calendars, amendments, and issuer-specific definitions require reconciliation.
3. **Short history cannot establish a cycle.** Peer shrinkage improves stability but does not manufacture company evidence.
4. **Peer medians can be wrong for a changing company.** Acquisitions, disposals, new products, and regulation require overrides.
5. **Terminal value can dominate even a correct DCF.** A large terminal share requires transparency and wider sensitivities.
6. **Specialist inputs may be unavailable.** Property values, reserve schedules, clinical probabilities, insurer capital, and regulated rate base may require manual research.
7. **Scenario probabilities are subjective unless supported by repeated outcomes.**
8. **A valuation range is not a confidence interval unless statistically calibrated.** FinSight should call it an assumption or scenario range.
9. **Independent validation does not eliminate model risk.** It makes limitations and failure modes visible.

---

## 30. Independent Review and Changes Made

An independent agent reviewed the forecast policy and was separately asked to challenge the discount-rate and validation approach.

The review agreed with the overall architecture but emphasized four corrections:

1. sector constants alone are not defensible; company history must be combined with detailed archetype shrinkage;
2. three annual years plus eight quarters are pilot-usable but should not be presented as a full-cycle forecast;
3. a filing-only system cannot claim to observe company beta or market capital weights;
4. a precise intrinsic value without a forecast-confidence grade would overstate reliability.

Those points are reflected directly in this policy through the hierarchical forecast, policy-calibrated discount-rate label, stronger short-history peer weight, confidence scoring, and publication states.

---

## 31. Recommended Next Steps

1. Build a versioned assumption registry separate from valuation code.
2. Create SEC-derived peer distributions at the detailed archetype level.
3. Implement annual/quarter/TTM reconciliation and confidence metadata.
4. Select 3-5 representative companies per initial archetype.
5. Run walk-forward tests for revenue, margin, reinvestment, and share count.
6. Calibrate forecast weights, fade speeds, beta bands, and sensitivity widths.
7. Create golden reference valuations reviewed by a qualified analyst.
8. Release only archetypes that pass data-coverage, model-fit, and validation gates.
9. Display ranges, sensitivities, confidence, and material assumptions to users.
10. Revalidate annually and after any material model change.

---

## 32. Principal Sources

- [SEC - EDGAR Application Programming Interfaces](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)
- [CFA Institute - Company Analysis: Forecasting](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/company-analysis-forecasting)
- [Damodaran - Fundamental Determinants of Growth](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/valquestions/growth.htm)
- [Damodaran - Excess Returns and Terminal Value](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/valquestions/termvalueexreturns.htm)
- [Damodaran - Stable Growth and Project Questions](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/project/prques.htm)
- [Damodaran - Synthetic Ratings](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/valquestions/syntrating.htm)
- [Damodaran - Current Data and Equity Risk Premium](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/home.htm)
- [Federal Reserve - June 2026 Economic Projections](https://www.federalreserve.gov/monetarypolicy/fomcprojtabl20260617.htm)
- [Federal Reserve - Supervisory Guidance on Model Risk Management](https://www.federalreserve.gov/frrs/guidance/supervisory-guidance-on-model-risk-management.htm)
- [U.S. Treasury - Daily Treasury Rates](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve)
- [U.S. EIA - Short-Term Energy Outlook](https://www.eia.gov/outlooks/steo/)
- [WIPO - IP Valuation in Biotechnology and Pharmaceuticals](https://www.wipo.int/web-publications/intellectual-property-valuation-in-biotechnology-and-pharmaceuticals/en/3-the-income-approach.html)
- [Canarella, Miller, and Nourayi - Firm profitability: Mean-reverting or random-walk behavior?](https://doi.org/10.1016/j.jeconbus.2012.11.002)
- [McKinsey - How to Choose Between Growth and ROIC](https://www.mckinsey.com/capabilities/strategy-and-corporate-finance/our-insights/how-to-choose-between-growth-and-roic)
