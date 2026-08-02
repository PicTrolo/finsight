# FinSight Launch Readiness Roadmap

## From the Apple pilot to a trustworthy public beta

**Purpose:** Give the team a practical order of work for moving FinSight from a working Apple valuation pilot toward a small, reliable, paid beta.

**Bottom line:** Apple proves that the valuation architecture can work. It does not yet prove that FinSight can safely value hundreds of companies automatically. The next milestone is repeatable, reviewable coverage - not adding more valuation models.

## Current position

The Apple pipeline now includes:

- Segment-aware forecasting for Products and Services.
- FCFF DCF and EPV outputs.
- Bear, base, and bull cases.
- Forecast-quality checks and publication states.
- Public-safe valuation output separated from private audit data.
- Automated tests and a successful frontend build.

The Apple result is currently **review required** because some segment inputs are still based on governed filing transcription rather than fully automated extraction. That is acceptable for a controlled pilot, but it should not be silently published as fully automated.

## Recommended launch strategy

Start with a small, curated universe:

- 10-20 U.S. companies across different business types.
- Philippine companies only where data-use permissions are clear.
- One main valuation result per company, with supporting models when data quality allows.
- News, plain-language explanations, watchlists, and valuation history.

Do not start with 500 U.S. companies or the entire PSE. A smaller universe makes it possible to correct bad data quickly and learn what users actually value.

## Priority workstreams

### 1. Scope and product focus

Freeze the first release around five user jobs:

1. Find a company.
2. See an estimated value range.
3. Understand the main reasons behind the result.
4. Track the company over time.
5. Read the source and methodology.

Defer complex social features and a large number of specialist models until the core experience is trusted.

### 2. Legal and data-use readiness

Before commercial launch:

- Obtain written legal advice covering SEC data, PSE data, AI processing, derived analytics, and privacy.
- Obtain written guidance or licensing terms from PSE.
- Prepare Terms of Use, Privacy Policy, valuation disclaimers, and source disclosures.
- State clearly that values are estimates and are not buy/sell recommendations.
- Keep source documents private and maintain an audit record of how each value was produced.

If PSE permission remains unresolved, make the first commercial beta U.S.-focused using public SEC filings and keep the Philippine pipeline in controlled testing.

### 3. Data reliability

Build a data layer that can explain every number:

- Filing source, filing date, period, and unit.
- Exact parser field used.
- Whether the value was extracted, normalized, estimated, or manually reviewed.
- A missing-data and stale-data warning.
- A record of the assumptions used.

Prioritize SEC XBRL/iXBRL extraction and scheduled filing updates. Keep a human-review queue for unusual filings, company-specific labels, and segment disclosures.

### 4. Valuation quality controls

For every company, the engine should answer:

- Which company type or archetype was selected?
- Which models were run?
- Are required inputs present?
- How much of the result depends on assumptions?
- Should the result be published, reviewed, or withheld?

Use the existing release states:

| State | Meaning | User-facing action |
|---|---|---|
| `pass` | Inputs and checks are within policy | Publish normally |
| `review_required` | A material input or method needs human review | Show clearly as provisional |
| `withheld` | Data is missing or the result fails a safety check | Do not publish a value |

Backtest each archetype using older filings. Track forecast errors in revenue, margins, cash flow, and terminal value. Do not adjust assumptions merely to match the current share price.

### 5. Coverage testing

After Apple, test a deliberately varied group:

- Mature technology company.
- Consumer company.
- Bank.
- Property or REIT company.
- Holding company.
- Mining or resource company.

The goal is to test model selection, extraction, missing-data handling, and publication controls - not simply to produce more valuation numbers.

### 6. Simple user experience

The first minute should look like this:

1. User searches for a company.
2. FinSight shows an estimated value range and confidence level.
3. The app explains three main drivers in plain English.
4. The user can see what changed since the previous filing.
5. Technical formulas and source documents are available behind an explanation link.

Use technical terms such as WACC, FCFF, and terminal value only when they help the user. Never hide uncertainty or show a false level of precision.

### 7. Retention features

Prioritize features connected to the core research workflow:

- Watchlists.
- Alerts when a filing changes the valuation.
- Valuation-history charts.
- Filing-to-filing change explanations.
- Saved scenarios and research notes.
- Weekly company or sector summaries.

Social features should come later and only if users show a real need to share research or discuss companies. Social features alone will not fix weak data quality or unclear valuation results.

### 8. Beta measurement

Use the planned 150 free beta users for one month, but measure behavior rather than downloads:

- First valuation completed.
- Weekly return rate.
- Watchlist adoption.
- Scenario use.
- User-reported data errors.
- Understanding of the result.
- Willingness to pay Php 99-149 per month.
- Paid conversion after the free month.
- Cancellation reasons.

Give beta users specific tasks, such as comparing two companies or explaining why a valuation changed.

### 9. Production operations

Before charging users, add:

- Error monitoring.
- Backups and recovery testing.
- Authentication and access controls.
- API rate limits.
- Secure secret storage.
- Subscription and payment handling.
- Admin tools for failed or questionable valuations.
- Audit logs.
- A documented correction process.

## 30/60/90-day plan

### Days 0-30: readiness foundation

- Freeze the MVP scope.
- Complete legal and licensing review.
- Create the company coverage registry.
- Finish publication-state controls.
- Improve filing provenance and missing-data warnings.
- Select the next 5-10 test companies.

### Days 31-60: repeatability

- Run the multi-company tests.
- Backtest each archetype.
- Improve SEC extraction and filing scheduling.
- Add onboarding, watchlists, valuation history, and plain-language explanations.
- Prepare Terms of Use and Privacy Policy.
- Add product analytics.

### Days 61-90: controlled beta

- Run the 150-user beta.
- Test Php 99-149 pricing.
- Fix data and usability failures weekly.
- Measure conversion and retention.
- Complete security and legal readiness review.
- Make a paid-launch decision based on evidence.

## Launch gates

Do not move from controlled beta to public paid launch until:

- The legal and licensing path is documented.
- The first company set has reliable source tracking.
- No missing or failed valuation is silently published.
- Review-required results are visibly labelled.
- At least several archetypes have been backtested.
- Users can understand the result without financial training.
- The team can correct a bad value quickly.
- Beta users demonstrate repeat usage and some willingness to pay.

## What not to do yet

- Do not add many new valuation models before validating existing ones.
- Do not promise full-market coverage before extraction is reliable.
- Do not tune assumptions to reproduce another website's fair value.
- Do not launch social features simply to make the app look active.
- Do not publish a single precise number without a range, confidence level, and data-quality status.

## Final recommendation

FinSight should launch as a narrow, transparent research beta rather than as a complete market-wide valuation platform. The strongest near-term advantage is affordable, understandable, filing-based analysis with clear evidence and limitations.

If the team can make the process reliable for 20-30 carefully selected companies, it will be much closer to a credible launch than if it supports hundreds of companies with uncertain outputs.

This roadmap is a product and engineering plan, not legal advice. Obtain qualified Philippine securities, data-privacy, and licensing advice before commercial release.
