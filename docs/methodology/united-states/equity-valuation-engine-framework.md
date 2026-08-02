# U.S. Equity Valuation Engine Framework - Filing-Only Production Standard

**Version:** 1.1  
**Prepared:** July 2026  
**Purpose:** A sector-aware, auditable valuation and classification standard for a software application covering a FinSight U.S. 500 universe using SEC filings and approved public economic assumptions.

This document is a calculation and implementation standard. It is not an investment recommendation, fairness opinion, price target, or guarantee of market value. Automated results are estimates conditioned on public filings, model assumptions, and data-quality controls.

The intended public output is an estimated intrinsic value or valuation range. The production configuration addressed here does not require current or historical stock prices, exchange market data, peer trading multiples, or proprietary analyst forecasts.

## 1. Executive Implementation Position

FinSight should classify U.S. issuers through a layered system:

```text
SEC issuer and filing type
        |
        v
SEC SIC code and issuer-type rules
        |
        v
FinSight 11-sector taxonomy
        |
        v
FinSight valuation archetype
        |
        v
Company-specific model routing and filing-derived inputs
```

The 11 broad sectors are useful for navigation, reporting, and portfolio organization. They are not sufficiently precise for model selection. The valuation archetype is the controlling classification because companies within one broad sector may have very different cash-flow structures, capital requirements, regulatory constraints, and asset lives.

GICS may be stored only when FinSight has appropriate commercial rights. GICS was developed by MSCI and S&P Dow Jones Indices and is proprietary. The licensing-friendly production path is therefore:

```text
SEC SIC -> FinSight sector -> FinSight valuation archetype
```

The engine should preserve the raw SIC code, the internal mapping version, the classification date, the confidence score, and any manual override.

## 2. Governing Principles

1. **The archetype selects the default model family.** The broad sector is a user-facing category, not the final valuation decision.
2. **Company-specific economics override the default.** Segment mix, regulation, capital structure, asset life, profitability, and data quality may change the model route.
3. **Use filing-only intrinsic methods in the initial product.** Do not require stock prices, market capitalization, trading multiples, or company-specific regression beta.
4. **Match the discount rate to the claim.** Use WACC for FCFF and enterprise value; use cost of equity for FCFE, dividends, residual income, and other direct equity models.
5. **Triangulate using economically different methods.** Run a primary model and at least one valid supporting method when the filings contain sufficient information.
6. **Do not force a model.** Missing segment detail, negative normalized cash flow, insufficient capital data, uncertain asset life, or unreliable forecasts must trigger a fallback or withhold publication.
7. **Do not manufacture precision.** Publish a range, assumption date, and confidence grade. A single number may be displayed as the base case only when the model passes all validity gates.
8. **Preserve provenance.** Every extracted fact, normalization, assumption, and override must carry a filing accession number, form, period, unit, and effective date.
9. **Separate facts from estimates.** Reported values, normalized values, forecast values, and proxies must remain distinct fields.
10. **Treat restatements and amendments as new controlling evidence.** Do not silently combine superseded and amended facts.
11. **No broad index claim without rights and a methodology.** The coverage universe should be called the `FinSight U.S. 500`, not the S&P 500, Russell 1000, or another proprietary index.
12. **Publication rights and regulatory status remain separate reviews.** The use of public SEC data does not by itself determine investment-adviser, consumer-protection, tax, privacy, or app-store obligations.

## 3. Coverage Universe and Classification

### 3.1 FinSight U.S. 500 universe

The phrase "top 500 U.S. companies" requires a controlled definition. A live top-500 ranking by market capitalization requires price and share data. A proprietary index constituent list may require commercial permission.

For the filing-only product, define the universe as a curated group of approximately 500 widely followed U.S.-listed operating issuers that satisfy the following rules:

- active SEC reporting status;
- an available Form 10-K or 20-F and current quarterly or interim disclosures;
- ordinary operating-company equity rather than a shell, blank-check company, or fund;
- sufficient filing history to support the chosen model;
- an identifiable operating business and valuation archetype;
- no material unresolved restatement or going-concern issue that invalidates automation.

Preferred launch scope:

1. Domestic operating issuers filing Forms 10-K and 10-Q under U.S. GAAP.
2. U.S. REITs, banks, insurers, business development companies, and other special issuers through dedicated routes.
3. Foreign private issuers filing Form 20-F or 40-F after IFRS and annual-only reporting controls are implemented.
4. ETFs and closed-end funds only through a separate fund module, not the corporate valuation engine.

If FinSight needs a public, filing-only size proxy, use the latest filing-reported public float, revenue, total assets, and filer status. Public float is disclosed on Form 10-K but is measured at a past date and is not a substitute for a current market-cap ranking. Because SEC staff has identified scaling and date-tagging errors in some structured public-float facts, reconcile the XBRL value to the filing cover page before using it.

### 3.2 Classification sources

| Classification | Role | Availability | Production treatment |
|---|---|---|---|
| SEC SIC | Primary raw issuer classification | Included in SEC company and filing information | Store as the authoritative public code |
| NAICS | Secondary economic classification | Public U.S. statistical taxonomy | Store when reliably mapped; do not assume one-to-one SIC mapping |
| GICS | Optional investment-industry taxonomy | Proprietary MSCI/S&P system | Use only with appropriate commercial rights |
| FinSight sector | User-facing broad grouping | Internally owned | Eleven stable sectors |
| FinSight archetype | Valuation routing | Internally owned | Controls model family and required inputs |

### 3.3 FinSight 11-sector taxonomy

The recommended broad sectors are:

1. Energy
2. Basic Materials
3. Industrials
4. Consumer Cyclical
5. Consumer Defensive
6. Health Care
7. Financial Services
8. Technology
9. Communication and Media
10. Utilities
11. Real Estate

These names describe broad economic groupings. The mapping from SEC SIC codes to these sectors is a FinSight-owned classification table and must be versioned.

### 3.4 Classification algorithm

Classification should occur in the following order:

```text
1. Detect issuer type from filing forms and registrant metadata.
2. Apply hard rules for funds, BDCs, REITs, banks, insurers, SPACs, and shells.
3. Read the SEC SIC code.
4. Map SIC to a FinSight broad sector and default archetype.
5. Test segment revenue, segment profit, assets, and management description.
6. Apply a business-mix override when the default archetype is not economically representative.
7. Assign confidence and record the mapping version and evidence.
8. Require review for diversified, changing, or low-confidence issuers.
```

### 3.5 Business-mix and override rules

- Use the dominant economic segment when it contributes a clear majority of normalized revenue, operating profit, assets, or cash flow.
- Route to SOTP when two or more material segments require different valuation methods.
- Use regulatory issuer type ahead of SIC when the economics are unambiguous. A bank holding company remains a bank archetype even if a broad holding-company SIC code is present.
- Treat a company name or ticker as weak evidence. Classification must come from filings and registrant metadata.
- Store both `primary_archetype` and `secondary_archetypes` for mixed businesses.
- Re-run classification after a major acquisition, disposal, spin-off, bankruptcy emergence, or segment reorganization.

### 3.6 Recommended classification record

```json
{
  "cik": "##########",
  "ticker": "...",
  "issuer_name": "...",
  "filing_regime": "10-K_10-Q|20-F_6-K|40-F|N-PORT|BDC",
  "accounting_standard": "US-GAAP|IFRS",
  "sec_sic_code": "####",
  "sec_sic_label": "...",
  "naics_code": null,
  "licensed_gics_code": null,
  "finsight_sector": "Technology",
  "primary_archetype": "Mature Software",
  "secondary_archetypes": [],
  "classification_confidence": 0.93,
  "classification_effective_date": "YYYY-MM-DD",
  "mapping_version": "US-TAXONOMY-1.0",
  "override_reason": null,
  "source_accessions": []
}
```

## 4. Data, Frequency, and Provenance

### 4.1 Public-data source hierarchy

| Priority | Source | Typical use |
|---:|---|---|
| 1 | Form 10-K or 20-F and audited financial statements | Annual history, notes, segments, debt, leases, shares, risks |
| 2 | Form 10-Q or 6-K interim financial statements | Current-year earnings, cash flow, balance sheet and operational updates |
| 3 | Form 8-K and filed earnings exhibits | Material events, acquisitions, guidance changes and reconciliations |
| 4 | SEC Companyfacts and filing XBRL | Structured financial facts and filing metadata |
| 5 | Proxy statements and registration statements | Dilution, compensation instruments, ownership and transactions |
| 6 | Public regulator datasets | Bank, utility, health-care, transport, energy and other sector data |
| 7 | U.S. Treasury, BEA, BLS and other approved public economic sources | Risk-free rates, inflation and long-run economic context |

The SEC Companyfacts API aggregates standardized taxonomy facts that apply to the full reporting entity. Company-specific extension tags and segment-level facts often require filing-specific inline XBRL or filing-document parsing.

Automated EDGAR access must comply with SEC fair-access controls. Use a declared application and contact `User-Agent`, centralized request throttling below the SEC limit, caching, exponential backoff, and bulk archives for large historical refreshes. Do not let individual application clients query EDGAR directly.

### 4.2 Annual and quarterly consolidation

- Keep annual and quarterly facts separate.
- Do not add a full-year amount to quarters already included in that year.
- Use the latest amended or restated comparative series.
- Build TTM flow values from four consecutive, non-overlapping quarters.
- Use the latest period-end balance for stock variables; never sum quarterly balance sheets.
- U.S. quarterly cash-flow statements are commonly year-to-date. Derive stand-alone quarters before TTM:

```text
Standalone Q2 = YTD Q2 - Q1
Standalone Q3 = YTD Q3 - YTD Q2
Standalone Q4 = FY - YTD Q3
TTM flow = latest four stand-alone quarters
```

- Retain the XBRL context start date, end date, instant date, fiscal period, form, filing date, accession number, unit, dimensions, and whether the fact was amended.
- Do not use the SEC XBRL Frames API as the sole source for company history because fiscal calendars and fact selection may differ. Prefer filing-specific facts for the controlling valuation period.

### 4.3 Historical depth

Recommended production history:

- five annual periods when available;
- eight stand-alone quarters;
- additional cycle history for commodity, semiconductor, transport, and other cyclical archetypes.

Minimum screening history:

- three annual periods;
- eight quarters;
- a conservative mean-reversion policy;
- wider sensitivities and a lower confidence ceiling.

Young issuers may be valued with shorter history only through scenario models with explicit survival, financing, and dilution controls.

### 4.4 XBRL normalization controls

The normalizer must handle:

- standard U.S. GAAP and IFRS taxonomy tags;
- company-specific extension tags;
- taxonomy changes and deprecated tags;
- USD, shares, USD-per-share, percentages and other units;
- duplicate facts with different precision;
- consolidated and segment dimensions;
- instant versus duration contexts;
- 52/53-week years;
- non-calendar fiscal years;
- continuing versus discontinued operations;
- restatements and amended filings;
- sign conventions and calculation relationships.

Every canonical field should retain all candidate source facts and a documented selection reason.

## 5. U.S. Discount-Rate and Terminal Policy

### 5.1 Filing-only cost of equity

The initial product should not calculate a company-specific regression beta from stock-price history. Use a controlled archetype risk policy:

```text
Ke = Rf_US + Risk_Coefficient_archetype x ERP_US + Fundamental_Risk_Overlay
```

Where:

- `Rf_US` is a U.S. Treasury yield matched to the long duration of the valuation, normally the 10-year Treasury for a long-lived equity model.
- `ERP_US` is an approved U.S. equity-risk-premium assumption with documented methodology, source rights, effective date, and governance approval.
- `Risk_Coefficient_archetype` is a FinSight policy parameter serving the role of a sector-level risk multiplier. It must be calibrated and back-tested; it is not a company regression beta.
- `Fundamental_Risk_Overlay` is a bounded adjustment supported by filing-derived evidence.

Permitted overlay evidence may include:

- financial leverage and fixed-charge coverage;
- revenue or customer concentration;
- operating cyclicality;
- sustained losses and cash runway;
- material litigation, regulatory or project concentration;
- going-concern language;
- dependence on one product, patent, mine, field, facility or concession.

Do not apply an unexplained size premium or add several overlapping risk adjustments. The engine must show the reason, basis-point amount, cap, and sensitivity for each overlay.

### 5.2 Cost of debt

Preferred filing-only order:

1. Current effective borrowing rate disclosed in the debt note.
2. Coupon or yield on a recent company debt issuance disclosed in an SEC filing.
3. Interest expense divided by average interest-bearing debt, adjusted for capitalized interest and unusual items.
4. U.S. Treasury tenor plus an approved public or licensed credit-spread assumption.

```text
Kd_effective = Normalized Interest Expense / Average Interest-bearing Debt
```

Flag this proxy when debt changed materially during the period, interest was capitalized, or floating-rate debt makes the trailing rate stale.

### 5.3 Filing-only WACC

```text
WACC = E/V x Ke + D/V x Kd x (1 - Tax Rate) + P/V x Kp
V = E + D + P
```

Without current market capitalization, the capital weights require a controlled proxy:

1. Company-disclosed long-run target capital structure.
2. Archetype target capital structure approved by policy.
3. Filing-derived book-value weights as a low-confidence fallback.

Book-value weights can materially misstate economic leverage. When the proxy dominates the result, run FCFE or APV as a supporting method and lower confidence.

### 5.4 Adjusted present value alternative

APV is useful when leverage changes materially or WACC weights are unreliable:

```text
APV =
    Present Value of Unlevered Free Cash Flow
    + Present Value of Interest Tax Shields
    - Present Value of Expected Distress and Financing Costs

Equity Value =
    APV
    + Cash and Non-operating Assets
    - Debt
    - Preferred Equity
    - Non-controlling Interests
```

APV does not eliminate the need for a defensible unlevered discount rate, but it separates operating value from financing effects and avoids false precision in a single constant WACC.

### 5.5 Terminal value

```text
TV_Gordon = Cash Flow_(n+1) / (Discount Rate - g)
```

Controls:

- `g` must be below the discount rate by a configurable safety buffer.
- Long-run growth must be consistent with mature nominal economic growth and the company's expected competitive position.
- Terminal reinvestment must support terminal growth:

```text
Reinvestment Rate = g / ROIC
```

- Fade unusually high growth, margins, and returns toward defensible steady-state levels.
- Use finite-life valuation for mines, oil and gas reserves, patents with concentrated economics, concessions, and depleting assets.
- Do not use perpetuity for a business that lacks a credible path to positive cash flow.
- Report terminal value as a percentage of total value and flag excessive dependence.

## 6. Model Library

### M1. FCFF Discounted Cash Flow

```text
FCFF_t = EBIT_t x (1 - Tax Rate_t) + D&A_t - CapEx_t - Change in NWC_t

Enterprise Value =
    Sum[FCFF_t / (1 + WACC)^t]
    + Terminal Value / (1 + WACC)^n

Equity Value =
    Enterprise Value
    - Gross Debt
    - Lease Liabilities not already included
    - Preferred Equity
    - Non-controlling Interests
    + Cash
    + Non-operating Investments

Intrinsic Value per Share = Equity Value / Fully Diluted Shares
```

**Use:** Profitable or forecastable non-financial operating companies.  
**Output:** Enterprise value, equity value and intrinsic value per share.  
**Do not use as the primary model for:** Banks, insurers, BDCs, ETFs, or businesses whose funding liabilities are operating inputs.

### M2. FCFE Discounted Cash Flow

```text
FCFE_t =
    Net Income_t
    + D&A_t
    - CapEx_t
    - Change in NWC_t
    + Net Borrowing_t

Equity Value =
    Sum[FCFE_t / (1 + Ke)^t]
    + Terminal FCFE Value / (1 + Ke)^n

Intrinsic Value per Share = Equity Value / Fully Diluted Shares
```

**Use:** Equity valuation where leverage and net borrowing are forecastable.  
**Output:** Equity value and intrinsic value per share.

### M3. Dividend Discount Model

Multistage form:

```text
Equity Value per Share =
    Sum[DPS_t / (1 + Ke)^t]
    + DPS_(n+1) / [(Ke - g) x (1 + Ke)^n]
```

Stable Gordon form:

```text
Value per Share = DPS_1 / (Ke - g)
```

**Use:** Mature dividend payers, regulated utilities, selected banks, insurers and REITs when payout policy reasonably reflects distributable economics.  
**Output:** Intrinsic value per share.

### M4. Residual Income

```text
Residual Income_t =
    Net Income Available to Common_t
    - Ke x Beginning Common Equity_t

Equity Value =
    Current Common Equity
    + Sum[Residual Income_t / (1 + Ke)^t]
    + Present Value of Continuing Residual Income

Residual Income_t =
    (ROE_t - Ke) x Beginning Common Equity_t
```

Book-equity roll-forward:

```text
Ending Common Equity =
    Beginning Common Equity
    + Net Income Available to Common
    - Common Dividends
    + Net Common Equity Issuance
    + Other Clean-surplus Adjustments
```

**Use:** Banks, insurers, other balance-sheet financial institutions, and companies with meaningful book equity but noisy free cash flow.  
**Output:** Equity value and intrinsic value per share.

### M5. Bank Regulatory-Capital FCFE

```text
Bank FCFE_t =
    Net Income Available to Common_t
    - Required Increase in Common Equity_t

Required Common Equity_t =
    Target CET1 Ratio x Forecast Risk-weighted Assets_t
```

Use residual income as the principal bank model. Regulatory-capital FCFE is a supporting model when risk-weighted assets, CET1, capital actions, and credit-quality disclosures are sufficient. Deposits are not ordinary enterprise debt.

### M6. Insurance Excess-Return and Distributable-Capital Model

```text
Required Capital_t =
    Target Capital Ratio x Forecast Risk Exposure_t

Distributable Equity Cash Flow_t =
    Net Income Available to Common_t
    - Change in Required Capital_t

Residual Income_t =
    Net Income Available to Common_t
    - Ke x Beginning Common Equity_t
```

For property and casualty insurers:

```text
Combined Ratio =
    (Incurred Losses + Underwriting Expenses) / Earned Premiums
```

For life insurers, separate spread income, fee income, mortality/morbidity experience, policyholder liabilities, hedging, and capital requirements.

**Use:** Insurance groups where regulatory capital and policyholder obligations make generic FCFF unsuitable.  
**Output:** Equity value and intrinsic value per share.

### M7. Sum-of-the-Parts

```text
SOTP Equity Value =
    Sum[Intrinsic Value of Segment_i x Attributable Ownership_i]
    + Parent Cash
    + Other Non-operating Assets
    - Parent Debt
    - Preferred Equity
    - Non-controlling Interests
    - Present Value of Unfunded Parent Costs

Intrinsic Value per Share =
    SOTP Equity Value / Fully Diluted Shares
```

In the filing-only configuration, listed subsidiaries should not be valued using current stock prices. Value each material segment or subsidiary through its own intrinsic model. Eliminate cross-holdings and intra-group duplication.

### M8. NAV and RNAV

```text
NAV =
    Fair Value of Operating Assets
    + Cash
    + Non-operating Investments
    - Total Liabilities
    - Other Senior Claims

RNAV =
    Sum[Probability_i x After-tax Fair Value_i]
    + Other Assets
    + Cash
    - Debt
    - Other Liabilities and Claims

Intrinsic Value per Share = NAV or RNAV / Fully Diluted Shares
```

**Use:** Property businesses, asset owners, investment companies, mines, resource companies, and liquidation or restructuring cases.  
Book value is not automatically fair value or a valuation floor.

### M9. Earnings Power Value

```text
Normalized NOPAT =
    Normalized EBIT x (1 - Normalized Tax Rate)

EPV Enterprise Value =
    Normalized NOPAT / WACC

EPV Equity Value =
    EPV Enterprise Value
    + Excess Cash
    + Non-operating Assets
    - Debt
    - Preferred Equity
    - Non-controlling Interests
```

**Use:** Mature, stable or cyclical businesses as a no-growth support value.  
**Output:** Enterprise value, equity value and intrinsic value per share.

### M10. REIT Valuation

Nareit FFO:

```text
FFO =
    GAAP Net Income
    + Real-estate Depreciation and Amortization
    - Gains on Qualifying Real-estate Sales
    + Other Nareit-defined Adjustments

AFFO =
    FFO
    - Recurring Maintenance CapEx
    - Leasing Costs
    - Other Sustainable Adjustments
```

Intrinsic approaches:

```text
REIT Equity Value =
    Present Value of Forecast AFFO or Distributions
    + Present Value of Terminal Value
```

```text
Property NAV =
    Fair Value of Properties
    + Other Assets
    - Debt
    - Other Liabilities
```

**Use:** Equity REITs and property companies with meaningful recurring rental cash flow.  
**Do not use for:** Mortgage REITs, which belong in a leveraged financial-asset archetype.

### M11. Finite-life Resource and Project DCF

```text
Project FCF_t =
    Revenue_t
    - Operating Costs_t
    - Cash Taxes_t
    - Development CapEx_t
    - Sustaining CapEx_t
    - Royalties_t
    - Rehabilitation or Closure Cash Flow_t

Project NAV =
    Sum[Project FCF_t / (1 + Project Discount Rate)^t]

Equity Value =
    Sum[Risk-adjusted Project NAV_i]
    + Other Assets
    + Cash
    - Corporate Debt
    - Other Claims
```

**Use:** Mining, upstream oil and gas, finite concessions and other depleting projects.  
Do not force a perpetual terminal value beyond the supported reserve or contract life.

### M12. Risk-adjusted NPV for Biopharma

```text
rNPV =
    Sum[
        Probability of Technical and Regulatory Success_t
        x Asset Cash Flow_t
        / (1 + Discount Rate)^t
    ]
    - Remaining Risk-adjusted Development Costs

Company Equity Value =
    Sum[rNPV of Pipeline Assets]
    + Value of Commercial Products
    + Cash
    - Debt
    - Corporate Overhead PV
```

**Use:** Pre-profit biotechnology and pharmaceutical companies whose value depends on identifiable development programs.  
Probability assumptions must be versioned, sourced, scenario-tested, and separated by development stage. Do not infer clinical success solely from management language.

### M13. Business Development Company Valuation

```text
Adjusted NAV =
    Reported Fair Value of Investments
    + Other Assets
    - Debt
    - Other Liabilities

Sustainable Net Investment Income =
    Recurring Investment Income
    - Recurring Operating and Financing Costs
```

Primary valuation should combine adjusted NAV with a distributable-income or dividend model. Credit quality, non-accruals, portfolio concentration, leverage, fee structure, and fair-value levels are mandatory risk inputs.

### M14. ETF and Registered-Fund Pass-through

```text
Filing NAV per Unit =
    Net Assets Reported in the Applicable Fund Filing
    / Units or Shares Outstanding
```

Use Form N-PORT, N-CSR and other applicable fund filings. Filing NAV may be stale and is not a substitute for current official NAV. The corporate valuation engine must not run on ETFs.

## 7. Sector and Archetype Model Matrix

| FinSight sector | Valuation archetype | Primary model | Required support when valid | Core filing-derived drivers |
|---|---|---|---|---|
| Energy | Integrated oil and gas | Segment SOTP | FCFF, finite-life project DCF | Production, reserves, refining throughput, margins, CapEx |
| Energy | Exploration and production | Reserve/project DCF | RNAV, corporate overhead bridge | Reserves, production, realized prices, lifting cost, development CapEx |
| Energy | Midstream and pipelines | Contracted-asset FCFF | DDM, finite contract-life DCF | Volumes, tariffs, contract tenor, maintenance CapEx, leverage |
| Energy | Refining and marketing | Mid-cycle FCFF | EPV, SOTP | Throughput, utilization, crack spreads, retail volumes, maintenance |
| Energy | Renewable developer/operator | Project SOTP | FCFF, finite contract-life DCF | MW, capacity factor, PPA terms, tax credits, project CapEx |
| Basic Materials | Mining | Life-of-mine NAV | RNAV, EPV for processing assets | Reserves, grade, recovery, production, costs, royalties, closure |
| Basic Materials | Chemicals | Mid-cycle FCFF | EPV | Volume, price/spread, utilization, feedstock, maintenance CapEx |
| Basic Materials | Building materials | Mid-cycle FCFF | EPV, asset value | Volumes, pricing, capacity, energy cost, housing/infrastructure exposure |
| Basic Materials | Packaging and paper | FCFF | EPV | Volume, mix, input costs, mill utilization, maintenance CapEx |
| Industrials | Aerospace and defense | Backlog-driven FCFF | SOTP, EPV | Backlog, funded orders, program margin, deliveries, working capital |
| Industrials | Machinery and equipment | Mid-cycle FCFF | EPV | Orders, backlog, utilization, aftermarket, working capital |
| Industrials | Construction and engineering | Project/backlog FCFF | SOTP | Backlog, book-to-bill, margin, claims, working capital |
| Industrials | Transportation and logistics | Asset/network FCFF | EPV, finite concession DCF | Volume, yield, capacity, fuel, fleet, leases, concession life |
| Industrials | Business and professional services | FCFF | EPV | Organic growth, retention, labor cost, utilization, working capital |
| Consumer Cyclical | General and specialty retail | Store/e-commerce FCFF | EPV | Comparable sales, stores, online mix, gross margin, inventory, leases |
| Consumer Cyclical | Automotive manufacturers | Scenario FCFF | SOTP, EPV | Units, ASP, mix, incentives, battery/material costs, CapEx |
| Consumer Cyclical | Restaurants | Unit-driver FCFF | DDM or EPV for mature chains | Comparable sales, units, ticket, traffic, restaurant margin, leases |
| Consumer Cyclical | Hotels, gaming and leisure | Operating DCF plus asset NAV | SOTP, finite license DCF | Occupancy, ADR, RevPAR, gaming volume, license, owned property |
| Consumer Cyclical | Homebuilders | RNAV and normalized earnings | EPV | Lots, backlog, deliveries, ASP, cancellation, land cost, net debt |
| Consumer Defensive | Food, beverage and tobacco | FCFF | EPV, DDM | Volume, price/mix, gross margin, brand investment, input costs |
| Consumer Defensive | Household and personal products | FCFF | EPV, DDM | Organic sales, price/mix, gross margin, advertising, cash conversion |
| Consumer Defensive | Staples retail | Store-driver FCFF | EPV | Comparable sales, stores, gross margin, inventory, leases |
| Health Care | Large pharmaceutical | Product/pipeline SOTP | FCFF, DDM | Product revenue, patent expiry, pipeline, R&D, margins |
| Health Care | Pre-profit biotechnology | Risk-adjusted NPV | Cash-runway and dilution scenarios | Pipeline stage, trial timing, probability, R&D burn, cash |
| Health Care | Medical devices | FCFF | EPV | Procedure volume, installed base, recurring consumables, R&D |
| Health Care | Providers and facilities | FCFF | Asset value, EPV | Admissions, utilization, payer mix, reimbursement, labor, beds |
| Health Care | Managed care and health insurers | Residual income or distributable capital | DDM | Premiums, medical-loss ratio, members, capital, reserve development |
| Financial Services | Commercial and diversified banks | Residual income | Bank capital FCFE, DDM | NIM, loans, deposits, CET1, charge-offs, NPLs, provisions |
| Financial Services | Insurance | Insurance excess return | DDM, adjusted book value | Premiums, combined ratio or spreads, reserves, capital, distributions |
| Financial Services | Asset managers | FCFF or earnings model | DDM | AUM, flows, fee rate, performance fees, compensation |
| Financial Services | Exchanges and market infrastructure | FCFF | DDM, EPV | Trading/clearing volume, recurring data revenue, margins, capital |
| Financial Services | Consumer finance and specialty lenders | Residual income | Distributable-capital FCFE | Receivables, yield, funding cost, losses, delinquencies, capital |
| Financial Services | Payments and fintech | FCFF | Scenario DCF | Payment volume, take rate, active accounts, losses, margins |
| Financial Services | Business development companies | Adjusted NAV | Income/DDM | Investment fair value, NII, non-accruals, leverage, fees |
| Technology | Mature software | FCFF | EPV | Recurring revenue, retention, margins, stock compensation, R&D |
| Technology | High-growth or pre-profit software | Scenario FCFF | Survival and dilution analysis | ARR/revenue, growth, gross margin, retention, burn, runway |
| Technology | Semiconductors | Mid-cycle FCFF | EPV, SOTP | Units, ASP, utilization, inventory, node mix, R&D, CapEx |
| Technology | Hardware and electronic equipment | Mid-cycle FCFF | EPV | Units, ASP, product mix, supply chain, inventory, R&D |
| Technology | IT services | FCFF | EPV | Bookings, backlog, utilization, headcount, labor cost |
| Communication and Media | Telecommunications | FCFF | DDM, infrastructure SOTP | Subscribers, ARPU, churn, network CapEx, spectrum, leases |
| Communication and Media | Media and entertainment | Content-adjusted FCFF | SOTP, EPV | Subscribers/audience, advertising, content spend, churn, licensing |
| Communication and Media | Digital platforms | Scenario FCFF | SOTP | Users, engagement, monetization, take rate, traffic acquisition, R&D |
| Utilities | Regulated electric and gas | Rate-base FCFF or DDM | Regulatory-capital model | Rate base, allowed return, CapEx, customer growth, regulatory lag |
| Utilities | Water utilities | Rate-base FCFF or DDM | Asset value | Rate base, allowed return, volume, CapEx, regulation |
| Utilities | Merchant power | Asset/project DCF | SOTP, EPV | MW, capacity factor, power prices, fuel, hedges, contract tenor |
| Real Estate | Equity REIT | AFFO/distribution DCF | Property NAV | NOI, occupancy, rent growth, lease expiry, cap rates, debt |
| Real Estate | Property owner/developer | RNAV/SOTP | Project DCF | Property value, pipeline, remaining cost, rent, land, debt |
| Real Estate | Mortgage REIT | Residual income and adjusted book value | DDM | Portfolio yield, funding cost, leverage, hedges, credit losses |
| Special | Diversified holding company | SOTP | Look-through cash flow | Segment ownership, parent costs, parent cash/debt, tax leakage |
| Special | SPAC, shell or pre-operating issuer | Cash/NAV and scenario value | None unless operating combination closes | Trust cash, liabilities, redemption, dilution, transaction status |
| Special | ETF or registered fund | Filing NAV pass-through | None | Net assets, units, holdings, fees, filing staleness |

## 8. Archetype Implementation Notes

### 8.1 Financial institutions

Banks, insurers, mortgage REITs, BDCs, and specialty lenders should be valued directly on equity. Deposits, policyholder liabilities, repurchase funding, and similar balances are operating inputs rather than ordinary debt in an enterprise-value bridge.

For banks, link public-company SEC filings to FDIC or FFIEC data where the insured-bank subsidiaries can be reliably mapped. Call Reports provide quarterly condition and income data but must not be mechanically added across subsidiaries without eliminating duplication and reconciling to the public holding company.

For insurers, use public SEC disclosures as the controlling consolidated source. NAIC statutory data can improve capital and reserve analysis, but availability, confidentiality, and commercial rights vary by field. Risk-based capital is a regulatory threshold, not a stand-alone valuation ranking.

### 8.2 Technology

Software is not one archetype. Separate mature recurring-revenue businesses from pre-profit growth companies. Stock-based compensation is an economic cost and must not be ignored. Forecast dilution separately when equity awards are material.

Semiconductors require cycle normalization, inventory analysis, utilization, product/node mix, and sustained R&D. Foundries and integrated manufacturers require substantially more capital than fabless designers; route to separate sub-archetypes when material.

### 8.3 Health care

Large pharmaceutical companies require product and pipeline SOTP when patent cliffs or concentrated products are material. Pre-profit biotechnology requires asset-level rNPV and cash-runway scenarios. Health-care providers depend on utilization, payer mix, reimbursement, labor and facility economics. Managed-care organizations are insurance-like and should not use generic FCFF as the only model.

### 8.4 Consumer businesses

Retail, restaurants and other location-based businesses require unit-driver forecasts and lease consistency. Forecast comparable sales, units, gross margin, inventory, maintenance CapEx and lease obligations. Consumer brands require volume, price/mix, advertising and input-cost normalization.

### 8.5 Industrials and transportation

Backlog is not automatically revenue. Test cancellation rights, funding, execution timing, cost escalation and working-capital requirements. Airlines, railroads, parcel networks, ports and logistics companies require different operating drivers even when grouped within one broad sector.

### 8.6 Energy and materials

Use finite-life asset models for reserves and mines. Separate upstream, midstream, refining, marketing, renewables and regulated activities. Commodity assumptions must be scenario-based and cannot simply extrapolate current prices. SEC mining and oil/gas disclosures should control reserve classification and project scope.

### 8.7 Utilities

Separate regulated rate-base earnings from merchant generation. Use FERC and state-regulatory data only where issuer and asset mapping are reliable. Allowed returns, rate base, capital spending, regulatory lag and financing needs are central valuation drivers.

### 8.8 Real estate

Separate equity REITs, property developers, homebuilders and mortgage REITs. Nareit FFO is a supplemental performance measure, not cash available for distribution. AFFO adjustments must be issuer-specific and reconciled. Property NAV requires defensible values, cap rates, debt and asset dates.

### 8.9 Diversified companies

Use SOTP when segments have different economics or discount rates. Representative override cases include a technology-enabled retailer, an automotive and energy platform, a media and telecommunications group, or a holding company with operating and investment assets. Avoid forcing the entire issuer into the SIC-derived archetype.

## 9. Automated Decision Framework

### 9.1 Routing

```text
if issuer is ETF or registered fund:
    run filing-NAV module
elif issuer is SPAC, shell or pre-operating:
    run cash/NAV and transaction-status checks
elif issuer is BDC:
    run adjusted NAV + income/DDM
elif issuer is bank:
    run residual income + bank regulatory-capital FCFE
elif issuer is insurer, managed-care insurer or mortgage REIT:
    run insurance/financial equity model
elif issuer is diversified across incompatible archetypes:
    run SOTP
elif issuer is equity REIT:
    run AFFO/distribution DCF + property NAV
elif issuer is property owner, developer or homebuilder:
    run RNAV/SOTP
elif issuer is mining or upstream oil and reserve data are sufficient:
    run finite-life project NAV
elif issuer is pre-profit biotechnology with identifiable pipeline:
    run risk-adjusted NPV + cash-runway scenarios
elif issuer has forecastable positive operating cash flow:
    run FCFF DCF + EPV or FCFE support
elif issuer has a credible, financeable path to positive cash flow:
    run scenario DCF with dilution and survival gates
else:
    withhold a point estimate
    publish insufficient-data or manual-review status
```

### 9.2 Model validity gates

A model may run only when:

- issuer identity and filing regime are confirmed;
- the classification is current and sufficiently confident;
- required facts, units, periods and accession numbers are present;
- annual and quarterly flow periods do not overlap;
- amended and restated facts are resolved;
- diluted shares and material equity instruments are reconciled;
- cash-flow signs and statement bridges pass;
- the discount-rate policy and effective dates are valid;
- terminal growth is below the discount rate;
- the forecast reaches a defensible steady state;
- NAV uses supportable asset and liability values;
- banks and insurers have sufficient capital and credit/reserve data;
- resource models have reserve class, project timing and closure obligations;
- rNPV has identifiable assets, development stage and probability policy;
- the result is not dominated by an unsupported terminal value or proxy.

Suggested failure codes:

```text
UNRESOLVED_ISSUER_IDENTITY
LOW_CLASSIFICATION_CONFIDENCE
UNSUPPORTED_XBRL_EXTENSION
OVERLAPPING_PERIODS
RESTATEMENT_UNRESOLVED
MISSING_DILUTED_SHARES
SOURCE_RECONCILIATION_FAILED
INSUFFICIENT_FORECAST_HISTORY
TERMINAL_GROWTH_INVALID
TERMINAL_VALUE_EXCESSIVE
WACC_CAPITAL_WEIGHTS_UNRELIABLE
EV_MODEL_INAPPROPRIATE_FOR_FINANCIAL
UNAVAILABLE_REGULATORY_CAPITAL
UNAVAILABLE_RESERVE_DATA
UNAVAILABLE_PIPELINE_DATA
STALE_FUND_NAV
GOING_CONCERN_REVIEW_REQUIRED
```

### 9.3 Confidence scoring

Score each valid model through separate components:

| Component | Test |
|---|---|
| Classification fit | Does the archetype match the company's economics and segments? |
| Model fit | Does the model match cash-flow rights, regulation and asset life? |
| Data completeness | Are all material historical and bridge inputs available? |
| Data freshness | Are filings, economic assumptions and special disclosures current? |
| Source quality | Are inputs standardized, extension-tagged, normalized or proxy-derived? |
| Forecast stability | Are growth, margins, reinvestment, leverage and capital needs forecastable? |
| Assumption dependence | How much value depends on terminal or probability assumptions? |
| Model convergence | Do economically distinct valid methods support a coherent range? |

Do not use one permanent universal cutoff. Back-test thresholds by archetype and retain the reason for every penalty.

### 9.4 Blending policy

- Blend only valid and economically distinct models.
- Do not blend models merely to avoid a missing result.
- Do not treat two algebraically related formulations as independent evidence.
- Weight filing-supported intrinsic models more heavily than proxy-heavy models.
- When valid models diverge beyond the review threshold, publish separate ranges and `INSUFFICIENT_CONVERGENCE`.
- A price-dependent multiple receives zero weight in the filing-only configuration.
- Retain every component value, range, weight, confidence score and warning.

Indicative initialization ranges:

| Archetype family | Primary intrinsic/asset model | Supporting intrinsic model |
|---|---:|---:|
| Mature non-financial | 60%-80% FCFF | 20%-40% EPV, FCFE or DDM |
| Bank | 60%-80% residual income | 20%-40% capital FCFE or DDM |
| Insurance | 60%-80% excess return | 20%-40% distributable-capital DDM |
| Property/REIT | 55%-75% NAV or AFFO DCF | 25%-45% second intrinsic method |
| Holding company | 70%-90% SOTP | 10%-30% look-through cash-flow support |
| Mining/upstream energy | 70%-90% project NAV | 10%-30% corporate or processing support |
| Pre-profit biotechnology | 60%-85% asset rNPV | 15%-40% cash/runway scenarios |
| Pre-profit software/platform | 60%-80% scenario DCF | 20%-40% survival and dilution scenarios |
| ETF | 100% filing NAV | No corporate model |

These are starting parameters for testing, not permanent conclusions.

### 9.5 Output contract

```json
{
  "cik": "##########",
  "ticker": "...",
  "market": "US",
  "finsight_sector": "...",
  "valuation_archetype": "...",
  "classification_date": "YYYY-MM-DD",
  "classification_confidence": 0,
  "valuation_date": "YYYY-MM-DD",
  "financial_period_end": "YYYY-MM-DD",
  "period_basis": "FY|TTM|interim|NAV",
  "currency": "USD",
  "models": [
    {
      "name": "FCFF_DCF",
      "status": "valid|failed|screening",
      "intrinsic_value_per_share": 0,
      "range_low": 0,
      "range_high": 0,
      "weight": 0,
      "confidence": 0,
      "failure_code": null
    }
  ],
  "blended_intrinsic_value_per_share": null,
  "confidence_grade": "high|medium|low|screening|insufficient",
  "assumption_snapshot": {},
  "source_accessions": [],
  "extension_tags": [],
  "proxy_fields": [],
  "warnings": [],
  "human_review_required": false
}
```

## 10. Required Inputs and Public Sources

| Input | Preferred public source | Normalization or fallback |
|---|---|---|
| Revenue | 10-K/10-Q XBRL and statements | Resolve revenue taxonomy and segment eliminations |
| EBIT | Income statement and notes | Operating income adjusted for documented non-recurring items |
| Tax rate | Tax note and cash-flow data | Normalized marginal/effective rate; separate unusual tax items |
| D&A | Cash-flow statement and asset notes | Separate real-estate, acquisition and operating depreciation where needed |
| CapEx | Cash-flow statement and PPE/intangible notes | Reconcile purchases, additions and non-cash financing |
| Change in NWC | Balance sheets and cash-flow notes | Exclude cash, debt and non-operating balances |
| Debt | Balance sheet and debt note | Separate short-term debt, long-term debt, leases and preferred claims |
| Cost of debt | Debt note and interest expense | Current disclosed rate, recent issuance or normalized interest/average debt |
| Diluted shares | Cover page, EPS note and equity-compensation note | Reconcile basic shares, options, RSUs, convertibles and treasury shares |
| Risk-free rate | U.S. Treasury | Duration-matched public Treasury yield |
| ERP | Approved public methodology | Store source rights, effective date and methodology version |
| Archetype risk coefficient | FinSight policy | Calibrated, versioned and back-tested |
| Long-run growth | BEA, BLS and approved policy | Tie to mature nominal growth and company reinvestment |
| Bank capital | SEC filings plus FDIC/FFIEC mapping | CET1, RWA and capital actions; reconcile subsidiary to holding company |
| Bank credit quality | SEC filings, Call Reports | Charge-offs, delinquencies, non-accruals, allowances and provisions |
| Insurance capital and reserves | SEC and permitted state/NAIC data | Separate GAAP equity, statutory capital and policyholder obligations |
| REIT FFO/AFFO | Filing reconciliation | Recompute and identify issuer-specific AFFO adjustments |
| Property value | Filing fair-value and appraisal disclosures | Lower confidence when only depreciated historical cost is available |
| Oil and gas reserves | Regulation S-K Subpart 1200 disclosures | Use proved/probable/possible distinctions and development timing |
| Mineral resources/reserves | Regulation S-K Subpart 1300 reports | Use qualified-person disclosure, costs, schedule and closure |
| Biopharma pipeline | 10-K/10-Q, 8-K, FDA and ClinicalTrials.gov | Map asset, indication, stage, timing, probability and remaining cost |
| Utility rate base | Company filings, FERC and state regulators | Reconcile regulated entity to consolidated issuer |
| Airline traffic and capacity | Company filings and BTS | Reconcile carrier/entity and reporting period |
| Telecom coverage/subscribers | Company filings and FCC public data | Use company disclosure as controlling when definitions differ |
| Health-provider operating data | Company filings and CMS public files | Reconcile facility ownership and reporting periods |
| BDC portfolio | SEC BDC XBRL and schedule of investments | Reconcile fair value, cost, non-accruals, leverage and fees |

## 11. Update Frequency

| Variable | Routine refresh | Immediate trigger |
|---|---|---|
| SEC submissions and issuer metadata | Daily or filing-event poll | New filing, amendment, ticker or status change |
| Quarterly statements and TTM | Each 10-Q or qualifying 6-K | Restatement or corrected filing |
| Annual statements and segments | Each 10-K, 20-F or 40-F | Restatement, acquisition, disposal or segment change |
| Classification | Each annual filing; review quarterly | Major transaction, reorganization or business-model change |
| Diluted shares and instruments | Each quarterly filing | Issuance, repurchase, split, conversion or major award |
| U.S. Treasury risk-free rate | Each formal valuation or controlled monthly snapshot | Material rate move |
| ERP and risk-policy parameters | Quarterly governance review | Methodology or regime change |
| Cost of debt | Each filing | Refinancing, rating event or material rate reset |
| WACC/Ke and terminal assumptions | Each valuation run | Capital structure, risk or business-model change |
| Bank capital and credit quality | Quarterly | Capital raise, regulatory order or loss event |
| Insurance capital and reserves | Quarterly/annual as disclosed | Reserve charge, catastrophe or regulatory action |
| REIT property and AFFO data | Quarterly | Acquisition, disposition, impairment or major lease event |
| Oil/gas reserves and mine plans | Annual or technical update | Reserve revision, permit, project sanction or shutdown |
| Biopharma pipeline | Each material 8-K/10-Q/10-K and public trial update | Trial result, FDA decision, clinical hold or financing |
| Utility rate-base assumptions | Quarterly/annual | Rate case, regulatory order or major project approval |
| Fund NAV from SEC filing | Each applicable fund filing | Staleness threshold or fund reorganization |

Intrinsic values should not change daily merely to create activity. They should change when financial evidence or a controlled economic assumption changes.

## 12. Quality Control and Governance

Before publication, require:

1. Issuer identity, CIK and filing-regime confirmation.
2. Classification and business-mix review.
3. Filing-period and amendment reconciliation.
4. XBRL taxonomy, extension-tag, unit and dimension validation.
5. Statement identity and cash-flow sign checks.
6. Annual, YTD, stand-alone quarter and TTM reconciliation.
7. Share-count and dilution reconciliation.
8. Enterprise-to-equity or book-equity bridge reconciliation.
9. Discount-rate, capital-weight and terminal-growth checks.
10. Terminal-value and assumption sensitivity review.
11. Special-archetype checks for capital, reserves, pipeline, property or contracts.
12. Source-rights and assumption-governance review.
13. Human review for material warnings, going concern, restatement, cross-holdings, unusual segments, low confidence or insufficient convergence.

Every public result should display, or make available through methodology:

- valuation date and financial period;
- valuation model and model status;
- low, base and high range;
- material assumptions and their effective dates;
- confidence grade;
- missing or proxy-derived inputs;
- classification and override rationale;
- filing source identifiers;
- a statement that the result is a model estimate and not an individualized recommendation.

### 12.1 Publication boundary for the filing-only product

The production configuration should enforce:

- no current or historical share price;
- no market capitalization;
- no price-based upside or downside;
- no buy, hold or sell label;
- no price-derived company beta;
- no trading comparables;
- no proprietary consensus forecasts;
- no personalized portfolio recommendation;
- no model output that cannot be reproduced from approved inputs and assumptions.

## 13. Sources and Methodological Basis

### Classification and filing infrastructure

- [SEC EDGAR Application Programming Interfaces](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)
- [SEC Webmaster FAQ and automated-access requirements](https://www.sec.gov/about/webmaster-frequently-asked-questions)
- [SEC public-float XBRL data-quality reminder](https://www.sec.gov/data-research/structured-data/2507-dqreminder-public-float-tagging-errors)
- [SEC Standard Industrial Classification Code List](https://www.sec.gov/search-filings/standard-industrial-classification-sic-code-list)
- [SEC EDGAR search and company information](https://www.sec.gov/search-filings)
- [U.S. Census Bureau - Understanding NAICS](https://www.census.gov/programs-surveys/economic-census/year/2022/guidance/understanding-naics.html)
- [2022 NAICS Manual](https://www.census.gov/naics/reference_files_tools/2022_NAICS_Manual.pdf)
- [S&P Global GICS dataset description](https://www.marketplace.spglobal.com/en/datasets/gics-%2890%29)
- [MSCI notice describing GICS as proprietary](https://www.msci.com/downloads/web/msci-com/indexes/index-resources/market-classification/MSCI_2025_GLOBAL_MARKET_ACCESSIBILITY_REVIEW_REPORT.pdf)

### Valuation methodology

- [CFA Institute - Free Cash Flow Valuation](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/free-cash-flow-valuation)
- [CFA Institute - Dividend Discount Model research](https://rpc.cfainstitute.org/research/financial-analysts-journal/1985/the-dividend-discount-model-a-primer)
- [Damodaran valuation resources](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/valuation/val.htm)
- [Damodaran - Financial Service Company Characteristics](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/financialsvccompanies.htm)
- [Damodaran - Young Growth Company Value Drivers](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/littlebook/younggrowthvaluedrivers.htm)
- Koller, Goedhart and Wessels, *Valuation: Measuring and Managing the Value of Companies*
- Pinto, Henry, Robinson and Stowe, *Equity Asset Valuation*

### Public economic and sector sources

- [U.S. Treasury interest-rate statistics](https://home.treasury.gov/policy-issues/financing-the-government/interest-rate-statistics?data=yield)
- [Bureau of Economic Analysis API](https://apps.bea.gov/API/signup/)
- [Bureau of Labor Statistics public data](https://www.bls.gov/data/)
- [FDIC BankFind Suite](https://banks.data.fdic.gov/bankfind-suite/)
- [FFIEC public Call Reports](https://www.cdr.ffiec.gov/Public/HelpFiles/WelcomeAdditionalInfo.htm)
- [NAIC Risk-Based Capital overview](https://content.naic.org/insurance-topics/risk-based-capital)
- [FERC Form 1](https://www.ferc.gov/industries-data/electric/resources/industry-forms/form-no-1-annual-report-major-electric-utility)
- [Nareit FFO definition](https://www.reit.com/glossary/funds-operation-ffo)
- [SEC oil and gas disclosure guide](https://www.sec.gov/rules-regulations/oil-gas-reporting-modernization-small-entity-compliance-guide)
- [SEC mining property disclosure guide](https://www.sec.gov/resources-small-businesses/small-business-compliance-guides/modernization-property-disclosures-mining-registrants-small-entity-compliance-guide)
- [SEC BDC data set](https://www.sec.gov/file/business-development-company-bdc-data-set-readme)
- [SEC registered-fund Form N-PORT statistics](https://www.sec.gov/files/im-investment-registered-fund-statistics-2026512.pdf)
- [FDA Drugs@FDA data](https://www.fda.gov/drugs/drug-approvals-and-databases/about-drugsfda)
- [CMS cost-report data](https://www.cms.gov/data-research/statistics-trends-and-reports/cost-reports)
- [FCC Broadband Data Collection resources](https://help.bdc.fcc.gov/hc/en-us/articles/6789299021723-Key-Reference-Documents)
- [Bureau of Transportation Statistics](https://www.bts.gov/)

## 14. Final Recommendation

The U.S. expansion should use SEC SIC and filing metadata as the public classification backbone, a FinSight-owned 11-sector taxonomy for navigation, and FinSight valuation archetypes for model selection. GICS should remain optional and license-dependent.

The same normalized financial schema and valuation engine can serve Philippine and U.S. companies, but the ingestion, taxonomy, assumptions, regulator sources, accounting controls and special-archetype rules must remain jurisdiction-specific.

The U.S. filing-only product is technically viable without exchange price data. It should publish intrinsic value ranges only when classification, source reconciliation, model fit, discount-rate policy and confidence gates pass. Coverage should expand from a controlled test group to the full FinSight U.S. 500 only after archetype-level back-testing and human review demonstrate acceptable reliability.
