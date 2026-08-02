# FinSight Valuation Guide

## Simple Version for Non-Finance Readers

**Version:** 1.0  
**Date:** July 31, 2026  
**Purpose:** Explain how FinSight estimates what a company may be worth

> A valuation is an estimate, not a promise. Small changes in the assumptions can change the answer. FinSight should show a range, explain the main assumptions, and refuse to show a value when the information is too weak.

---

## 1. The Big Idea

A company is worth something because it may produce cash for its owners in the future.

FinSight tries to answer:

> How much are those future benefits worth today?

The basic process is:

```text
Read the company's financial reports
    -> understand what kind of business it is
    -> estimate its future results
    -> reduce the value for time and risk
    -> show a reasonable valuation range
```

The app is not trying to predict tomorrow's stock price. It is estimating the value of the business based on the information available today.

---

## 2. Only Four Main Assumptions

To keep the system simple, an ordinary company should have only four important assumptions.

| Assumption | Simple meaning | Why it matters |
|---|---|---|
| Growth | How fast sales may increase | More sales can create more profit |
| Profit margin | How much profit remains from each dollar of sales | A company can grow but still lose money |
| Reinvestment | How much money the company must put back into the business | Growth is not free |
| Long-term growth | How fast the company may grow after the detailed forecast | This affects a large part of the valuation |

Everything else should normally come from the company's own financial reports.

Examples:

- tax should come from the company's normal tax history;
- working capital should come from its normal collection, inventory, and payment pattern;
- depreciation and capital spending should follow its assets and business type;
- share count should include likely dilution from employee shares, options, or convertible securities.

FinSight should not ask an analyst to manually update dozens of small assumptions.

---

## 3. How Much History Is Enough?

### Preferred information

- Five years of annual financial statements.
- The latest eight quarters.

### Still usable for a pilot

- Three years of annual financial statements.
- The latest eight quarters.

Three annual years and eight quarters are enough to build a careful starting estimate. They are not enough to understand a full economic cycle for businesses such as airlines, mining companies, semiconductor companies, or property developers.

When history is short, FinSight should rely more on the normal results of similar companies and show lower confidence.

### Annual and quarterly information are not added together

The latest four quarters become the latest twelve-month result.

```text
Latest 4 quarters = Latest 12 months
```

Annual reports help show the company's longer pattern. Quarterly reports help show what is happening now.

---

## 4. How FinSight Estimates Growth

FinSight should use information in this order:

1. Clear numbers provided by the company in an official filing.
2. Business facts such as units sold, subscribers, stores, prices, or production.
3. The company's normal historical growth.
4. The normal growth of similar companies.
5. The wider economy as a final fallback.

For a company with only three annual years and eight quarters, a simple starting rule is:

```text
30% from recent growth
+ 30% from the company's three-year trend
+ 40% from similar companies
```

This rule prevents one unusually good or bad quarter from controlling the whole valuation.

The exact weights are starting rules. FinSight should test them against real later results and improve them slowly.

### Growth should slow over time

A large company cannot grow faster than the whole economy forever.

FinSight should slowly reduce unusually high growth until the company reaches a normal, mature level.

---

## 5. How FinSight Estimates Profit

Profit margin means:

```text
Profit margin = Operating profit / Sales
```

FinSight should begin with the company's normal margin, not only its latest quarter.

It should then compare that margin with similar businesses.

Simple starting rule:

- stable company with a good five-year history: rely mostly on the company;
- company with only three years: use about half company history and half similar-company results;
- company with losses or a major business change: rely more on similar businesses and show lower confidence.

An unusually profitable company should not automatically keep its best-ever margin forever. A weak company should not automatically be assumed to become as profitable as the best company in its group.

---

## 6. Growth Costs Money

A business often needs more:

- equipment;
- stores or offices;
- inventory;
- staff;
- technology;
- research;
- working cash.

This is reinvestment.

FinSight must connect growth with the money needed to support it.

```text
More growth usually means more reinvestment
```

The model should never give a company permanent growth without also including the cost of creating that growth.

---

## 7. Forecast Length

Use a five-year forecast for most mature companies.

Use a longer forecast only when the company clearly will not be stable after five years.

| Company type | Simple forecast rule |
|---|---|
| Normal mature company | Five years |
| High-growth company | Up to ten years if needed |
| Bank, insurer, utility, or REIT | Usually five years |
| Mine or oil field | Remaining useful reserve or project life |
| Biotechnology company | Important development and approval stages |
| ETF | No company forecast |

FinSight should not use a permanent-growth formula if the company is still losing money, changing rapidly, or running out of assets.

---

## 8. Long-Term Growth

The long-term growth rate affects the years after the detailed forecast.

Simple U.S. starting rule:

| Situation | Long-term growth |
|---|---:|
| Normal mature company | 2.0% |
| Reasonable testing range | 1.0%-2.5% |
| Declining company | 0%-1.0% |
| Mine, limited contract, or expiring project | Do not assume endless growth |

Why use 2%?

- It is cautious.
- It is close to the Federal Reserve's long-run inflation goal.
- It does not assume one company can outgrow the U.S. economy forever.

The long-term growth rate must always remain safely below the discount rate.

---

## 9. What Is the Discount Rate?

Money today is worth more than the same money received years from now.

Future cash is also uncertain.

The discount rate reduces future money for:

1. waiting; and
2. risk.

```text
Higher risk -> higher discount rate -> lower present value
Lower risk  -> lower discount rate  -> higher present value
```

### Simple FinSight discount-rate system

Use only three centrally maintained inputs:

1. U.S. Treasury rate.
2. General U.S. stock-market risk allowance.
3. Risk level for the company's business type.

Then add a small company adjustment:

| Company condition | Added adjustment |
|---|---:|
| Normal financial strength | 0.0% |
| Some financial or concentration risk | +0.5% |
| High but not yet distressed risk | +1.0% and review |
| Distress or possible failure | Do not fix it with a huge rate; use a distress model or show no value |

This is called a **company-adjusted business-type discount rate**.

It is not a measured company stock beta because FinSight is not using company stock prices.

### Update schedule

| Input | Update |
|---|---|
| U.S. Treasury rate | Monthly, automatically |
| General market-risk allowance | Once a year, unless markets change sharply |
| Business-type risk level | Once a year |
| Company risk adjustment | When a new financial report or major event appears |

This keeps valuations current without making them jump every day.

---

## 10. Different Businesses Need Different Models

The company still uses its own financial numbers. The business category only decides which model fits best.

| Company type | Main model | Simple explanation |
|---|---|---|
| Ordinary profitable company | DCF | Value its expected future business cash |
| Mature dividend company | Dividend model | Value the dividends owners may receive |
| Bank | Residual income | Value its book capital and profit above the required return |
| Insurer | Excess-return model | Value profit after keeping enough insurance capital |
| REIT | AFFO or property value | Value rental cash or the properties after debt |
| Property developer | Project value or RNAV | Value each project and property, then subtract debt |
| Holding company | Sum of the parts | Value each major business separately |
| Mining or oil company | Project or reserve value | Value cash during the useful life of the resource |
| Biotechnology company | Risk-adjusted project value | Reduce each drug's value for its chance of success |
| ETF | Reported fund NAV | Use the fund's filed net assets per unit |

### Important rule

Banks and insurers should not use the same cash-flow model as an ordinary manufacturer or retailer. Their debt-like balances are part of how they operate.

---

## 11. Four Main Tests

FinSight should show how the valuation changes when these four assumptions move:

1. Discount rate: plus or minus 1%.
2. Long-term growth: plus or minus 0.5%.
3. Near-term growth: plus or minus 2%.
4. Profit margin: plus or minus 2%.

Example:

```text
Lower case  = slower growth, lower margin, or more risk
Base case   = normal expected result
Higher case = better growth or margin, with enough reinvestment
```

Special companies may need one extra test:

- bank: loan losses;
- REIT: rental income;
- mine: commodity price;
- biotechnology: approval chance;
- holding company: value of each major business.

No model needs dozens of sensitivity buttons.

---

## 12. When FinSight Should Stop

FinSight should not show an official value when:

- the wrong company or filing was used;
- important amounts do not match the financial statements;
- annual and quarterly periods were mixed incorrectly;
- the company was placed in the wrong business type;
- the chosen model does not fit the business;
- important debt or shares are missing;
- the company is still losing money with no believable path to positive cash;
- a mine or limited project was given endless growth;
- a bank was valued like an ordinary factory;
- the long-term growth rate is too close to or above the discount rate;
- a required specialist input is missing;
- the valuation depends almost completely on an unsupported future assumption.

Showing no value is better than showing a confident-looking bad value.

---

## 13. Simple Warning Rules

| Warning | What FinSight should do |
|---|---|
| Long-term value is over 75% of total business value | Show a warning |
| Long-term value is over 85% | Require review |
| Long-term growth is above 2.5% | Require strong proof |
| Discount rate is less than 2.5% above long-term growth | Do not publish automatically |
| Future margin is unusually high | Compare with company history and similar businesses |
| Important share dilution is missing | Do not publish per-share value |
| Company has only three annual years | Use more peer support and lower confidence |

These warnings do not automatically mean the result is wrong. They mean the result depends heavily on an assumption.

---

## 14. Confidence Grades

Use simple rules instead of a complicated score.

| Grade | Meaning |
|---|---|
| High | Good five-year history, complete data, correct model, and few assumptions |
| Medium | At least three annual years plus eight quarters, with limited fallbacks |
| Low or Screening | Short or unstable history, many fallbacks, or heavy long-term dependence |
| Manual Review | A specialist or unusual situation needs a person |
| Insufficient | FinSight cannot support a reliable valuation |

The user should always see the grade.

---

## 15. What the User Should See

The valuation page should show:

- a reasonable value range;
- one clearly labeled base estimate;
- the financial-report date;
- the model used;
- the four main assumptions;
- the four main sensitivity tests;
- confidence grade;
- important warnings;
- a short explanation that the result is an estimate, not a buy or sell instruction.

The app should explain each item using everyday words.

Example:

> We estimated five years of future cash. We assumed sales growth slows over time, profit margin moves toward its normal level, and long-term growth settles at 2%. The result has Medium confidence because only three annual years were available.

---

## 16. What the Team Must Maintain

The low-maintenance version needs only:

| Item | How often |
|---|---|
| New company financial facts | Each new SEC filing |
| Company business category | Annual review or major business change |
| Similar-company normal values | Annual update |
| U.S. Treasury rate | Monthly automatic update |
| General market-risk allowance | Annual review |
| Business-type risk levels | Annual review |
| Long-term growth default | Annual review |
| Model test results | Quarterly monitoring; annual calibration |

Most updates should be automated. Human work should focus on unusual companies, major business changes, and failed checks.

---

## 17. Final Recommendation

Start simple.

For normal companies:

```text
Company reports
+ similar-business guide
+ four forecast assumptions
+ simple discount-rate policy
+ four sensitivity tests
= valuation range with a confidence grade
```

Do not add more complexity until testing proves that it produces better forecasts.

The strongest FinSight model is not the one with the most moving parts. It is the simplest model that:

- fits the business;
- uses company-specific facts;
- makes reasonable forecasts;
- explains its assumptions;
- shows uncertainty; and
- knows when not to publish.

---

## 18. Main Research Sources

- [SEC - EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)
- [CFA Institute - Company Forecasting](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/company-analysis-forecasting)
- [Damodaran - Growth and Reinvestment](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/valquestions/growth.htm)
- [Damodaran - Terminal Value](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/valquestions/termvalueexreturns.htm)
- [Federal Reserve - June 2026 Economic Projections](https://www.federalreserve.gov/monetarypolicy/fomcprojtabl20260617.htm)
- [U.S. Treasury - Daily Rates](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve)
- [Federal Reserve - Model-Risk Guidance](https://www.federalreserve.gov/frrs/guidance/supervisory-guidance-on-model-risk-management.htm)

