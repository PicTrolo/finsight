# FinSight

FinSight is a beginner-focused company research app built on
[rainev/halaga](https://github.com/rainev/halaga). It retains the
React/TypeScript + FastAPI architecture, the Philippine-adjusted valuation
foundation, and Apple/Microsoft U.S. filing valuation pilots.

The default experience is a no-cost, browser-local mockup for four Industrial-sector companies. It requires no account, API key, database, live quote feed, or generative-AI call.

## Included in this branch

- Risk-appetite onboarding from 1 to 5
- Filing-based Industrial rankings plus a 282-company PSE directory
- DCF, DDM, Graham, and multiples valuation views
- Bear, base, and bull assumption cases
- Risk-adjusted P&L and balance-sheet screens
- Filing-derived company and sector briefings
- Browser-local portfolio cost organizer
- Transparent rules-based Smart Brief
- Responsive desktop and mobile navigation
- Apple SEC filing ingestion with a public-safe FCFF/EPV valuation range
- Microsoft SEC filing ingestion with a public-safe, provisional
  enterprise-software/cloud valuation route marked `review_required`

Current and historical market prices are intentionally excluded. Portfolio current value and P/L are therefore not calculated.

## Run the no-cost frontend

```sh
cd frontend
npm ci
npm run dev
```

Open `http://localhost:5173`.

To verify the build and calculation engine:

```sh
cd frontend
npm test
npm run build
```

## Replay U.S. filing-only valuation artifacts

The checked-in SEC cache supports a deterministic, network-free replay:

```sh
python3 scripts/build_apple_us_valuation_pipeline.py
```

A monitored server-side refresh requires `SEC_USER_AGENT`:

```sh
SEC_USER_AGENT="FinSight monitored-contact@example.com" \
python3 scripts/build_apple_us_valuation_pipeline.py --refresh
```

The full audit result stays under `archive/local-audit/us/aapl/`. The frontend and
`GET /api/us-valuations/AAPL` use reduced artifacts that exclude raw financial
statement amounts and all stock-price fields.

### Rebuild Microsoft

Microsoft maps from SEC SIC 7372 to FinSight's Technology sector and
`enterprise_software_cloud` archetype. Its filing-only route requires
`segment_operating_income` evidence. Rebuild the generic issuer artifacts with:

```sh
SEC_USER_AGENT='FinSight contact@example.com' PYTHONPATH=backend python3 scripts/build_us_valuation_pipeline.py --cik 0000789019 --ticker MSFT --short-name Microsoft --subsector 'Enterprise software & cloud' --valuation-date 2026-08-01
```

The command first uses the local controlled SEC capture under
`archive/local-audit/us/msft/controlled-capture/`, then falls back to the
reviewed reduced test fixture when the local archive is unavailable. Neither
source is exposed through `frontend/public`. `valuation_date` is a strict filing/fact cutoff, so
later-filed SEC data is excluded even if present in a cache. Use `--refresh
--capture-private-fixture` only for a deliberately reviewed replacement capture
with the supplied SEC contact identity. Its private audit output remains under
`archive/local-audit/us/msft/`; checked-in frontend and API artifacts contain only
filing attribution, governed public assumptions, derived outputs, and review
metadata.

The checked-in 2026-08-01 Microsoft artifact is `review_required`. Its
controlling Form 10-K is for 2026-06-30 and its governed segment and
finance-lease evidence is bound to that filing's period and accession. The
result is provisional because the dimensional filing-table extraction still
requires review and the DCF/EPV dispersion exceeds the review threshold. The
pipeline will not carry the evidence into a later filing. As with Apple, the
Microsoft artifacts exclude raw financial-statement values, current or
historical prices, price-based upside/downside, and buy/hold/sell labels.

### Rebuild BDO

BDO routes through the Philippine Banks subsector and uses residual income as
its primary model, with DDM and justified P/B as separate checks:

```sh
PYTHONPATH=backend python3 scripts/build_bdo_valuation_pipeline.py
```

The parser corpus and full audit result remain local under
`archive/local-audit/pse/fs-testing/bdo/`. The generated browser module contains
only derived valuation outputs, approved ratios/assumptions, warnings, and
source attribution—not raw filing tables, labels, text, or reported amounts.

## Optional full stack

The original FastAPI, Postgres, Redis, MinIO, authentication, and manual valuation services remain under `backend/`, `infrastructure/`, and `docker-compose.yml`. They are not required for the local research app.

```sh
cp .env.example .env
./infrastructure/scripts/up.sh
./infrastructure/scripts/seed.sh
```

## Data and methodology

Current methodology documents are indexed in [`docs/README.md`](docs/README.md).
User-supplied PDFs, workbooks, parser evidence, and private audit results remain
under the ignored local folders described by [`archive/README.md`](archive/README.md).

Each company can also carry optional `financialHistory.annual` and
`financialHistory.quarterly` records. The current one-period snapshot remains
valid; missing history never blocks a valuation. When filing-tied data is later
added, the engine can automatically use a median of three consecutive annual
cash-flow observations or a trailing-four-quarter total. Quarterly records must
represent standalone quarters, and annual and quarterly values are never added
together.

The Graham-style model replaces the original U.S. AAA-yield term with a Philippine long-government-bond proxy. It uses the 7.052% accepted average yield from the Bureau of the Treasury's 23 June 2026 auction and an explicit 6.0% through-cycle normalizer.

Health thresholds started from the archived local financial-health reference and
become stricter or more permissive according to the user's risk profile. They
are investor screens, not universal accounting rules.

## Repository notes

- Consolidated local branch: `finsight/consolidated`
- The earlier dependency-free mockup is preserved in `archive/reference/legacy-code/prototype-static/`.
- This is an educational prototype, not investment advice.
- Production use requires validated ingestion, licensed news/data feeds where applicable, security review, privacy controls, and legal/compliance review.
