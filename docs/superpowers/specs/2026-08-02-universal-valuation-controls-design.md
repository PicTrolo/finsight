# FinSight Universal Valuation Controls Design

**Date:** 2026-08-02
**Status:** Approved design, revised after self and independent review; pending implementation plan

## 1. Objective

FinSight will provide one reusable assumption-control experience across most
valuation models. Controls represent general economic ideas rather than
company-specific line items. The same user-facing labels will work for Apple,
Microsoft, BDO, and future issuers, while model adapters translate each control
into the variables appropriate to the selected valuation model.

The feature must remain simple enough for beginner investors, preserve the
official FinSight valuation, and clearly identify every user-edited result as a
hypothetical scenario.

## 2. Design Principles

1. **Economic concepts, not company labels.** Do not create controls such as
   “Azure growth” or “Apple Services margin.”
2. **Reported facts are locked.** Revenue, cash, debt, shares, book value, and
   other filing-derived values are not normal user controls.
3. **The official valuation is immutable.** User edits create a separate
   `user_scenario`; they never overwrite the FinSight base valuation.
4. **Only relevant controls appear.** Model adapters hide controls that do not
   have a sound interpretation for the active model.
5. **Defaults remain visible.** Every editable control shows the FinSight
   default and the user-selected value.
6. **Invalid combinations fail visibly.** The engine must reject, warn, require
   review, or withhold a scenario according to governed rules. If a control
   visibly snaps to a permitted step or bound, the effective value must be
   shown; the engine must never silently repair an invalid assumption.
7. **Expose only independent assumptions.** If two or more model inputs are
   mathematically linked, the adapter exposes only the independent controls and
   derives the dependent value. The UI must not let a user create an impossible
   combination.
8. **Adjust forecasts, not reported history.** Controls change forecast targets
   and forecast paths. They never rewrite filing-derived starting values.
9. **Preserve model identity.** A scenario uses the same primary/supporting
   model routing as the official valuation. Controls cannot silently switch or
   blend valuation models.

## 3. User-Facing Controls

### 3.1 Standard controls

These four controls appear whenever the active model supports them:

| Control | Plain-language meaning | Initial governed range |
|---|---|---:|
| Growth outlook | How quickly the business grows during the explicit forecast | FinSight default ±3 percentage points |
| Profitability | How much profit or return the business earns | FinSight default ±3 percentage points |
| Required return | The return required for taking the investment risk | FinSight default ±2 percentage points |
| Long-term growth | Sustainable growth after the explicit forecast | Model-policy range; shown only for models with a continuing terminal value |

The exact permitted bounds, steps, and dependency rules come from a versioned
model-capability registry. The UI must not hard-code universal numeric limits.
For example, an initial U.S. FCFF policy may permit 0%–2.5% long-term growth, a
bank policy may permit a different range, a declining company may require a
negative bound, and a finite-life asset has no perpetual-growth control.

### 3.2 Advanced controls

The collapsed **Advanced assumptions** section may expose:

| Control | Plain-language meaning | Initial governed range |
|---|---|---:|
| Investment needed for growth | How much cash must be reinvested to produce growth | 0.75x–1.25x the FinSight requirement, if the model supports it |
| Forecast period | How many years are modeled explicitly | Governed choices of 5, 8, or 10 years |

Forecast period is a segmented selector rather than a continuous slider.
Investment needed is a multiplier: `1.00x` is the FinSight default, `1.25x`
means 25% more reinvestment is required for the same growth, and `0.75x` means
25% less. Each adapter owns the translation. For example, because
sales-to-capital measures efficiency, increasing the investment requirement
reduces the effective sales-to-capital ratio rather than increasing it.

### 3.3 Model-level replacement controls

Some models do not support all six concepts. The adapter may replace irrelevant
controls with a model-level input:

| Model family | Permitted replacement control |
|---|---|
| Comparable multiples | Target multiple or peer-multiple premium/discount |
| RNAV/NAV | Capitalization rate or discount to NAV |
| Mining/oil finite-life NAV | Commodity-price outlook and operating-cost adjustment |
| SOTP | Component valuation adjustment and holding-company discount |
| ETF | None in the intrinsic-value system |

Replacement controls are model-specific and never hard-coded by ticker. A
governed policy may select asset classes, commodity curves, property categories,
or SOTP component categories from locked issuer facts. Users still receive
general economic controls rather than editable company segment line items.
They are exposed only when their required source data is available and licensed
for the intended use. ETF premium/discount controls are excluded from the
intrinsic-value system because they describe a market-price indication around
NAV, not a corporate intrinsic value. If FinSight later offers this feature, it
uses a separate output type and product label.

## 4. Model Adapter Mapping

| Model family | Growth outlook | Profitability | Required return | Long-term growth | Investment needed | Forecast period |
|---|---|---|---|---|---|---|
| FCFF operating company | Revenue-growth forecast target | Operating-margin forecast target | WACC | Perpetual growth | Capital-efficiency overlay; reinvestment is derived | Explicit DCF years |
| FCFE operating company | Equity cash-flow/earnings growth target | Net-margin or return-on-equity target | Cost of equity | Perpetual growth | Hidden; equity reinvestment is derived from growth and marginal ROE | Explicit DCF years |
| Enterprise EPV | Hidden; EPV assumes no growth | Normalized operating earnings | WACC | Hidden | Maintenance-reinvestment normalization, advanced only | Normalization period, if supported |
| Bank residual income | Book-value/earnings growth target | ROE target | Cost of equity | Terminal growth | Hidden; terminal payout is derived from growth and ROE | Residual-income forecast years |
| Fundamental clean-surplus DDM | Earnings/book growth target | ROE target | Cost of equity | Terminal earnings/book growth | Hidden; retention, payout, and dividends are derived | Explicit forecast years |
| Simple/two-stage DDM | Dividend-growth target | Hidden | Cost of equity | Terminal dividend growth | Hidden | High-growth dividend years |
| REIT/property | Rental, NOI, or AFFO growth target | NOI/AFFO margin target | WACC or cost of equity according to the claim valued | Terminal NOI/AFFO growth | Recurring property-CapEx multiplier | Explicit AFFO/RNAV years |

Adapters apply one consolidated overlay to the company forecast. They do not
expose individual segments. If a company uses a segment forecast, the adapter
distributes the consolidated overlay using a versioned rule, respects each
segment's bounds, and reconciles the result back to consolidated revenue and
profit. Applying the same percentage-point change independently to every
segment is not an acceptable default because it can distort the segment mix.

For a segment-aware adapter, the base forecast first produces segment values
`R(i,t)`. The user overlay produces one consolidated revenue target. The
difference from the base consolidated target is allocated using versioned
segment sensitivity weights, with per-segment growth caps. Any amount blocked
by a cap is redistributed across eligible segments, then the sum is reconciled
exactly to the consolidated target. Profitability follows the same pattern for
operating profit. If the bounds make reconciliation impossible, the scenario
is rejected rather than silently changing the consolidated request. The
weights, caps, and reconciliation result remain private audit data; the public
response discloses only aggregate effective assumptions and warnings.

The bank residual-income and fundamental clean-surplus DDM adapters enforce the
sustainable-growth identity rather than offering three independent controls:

```text
retention ratio = long-term growth / terminal ROE
payout ratio = 1 - retention ratio
```

These adapters therefore let the user set earnings/book growth and ROE, then
display the derived payout and dividends. If the model instead exposes payout,
one of growth or ROE must be derived rather than editable. A simple/two-stage
DDM directly forecasts dividend growth and does not use this identity; it hides
ROE and payout controls.

The FCFF adapter likewise derives reinvestment rather than adjusting growth,
profitability, and reinvestment independently:

```text
marginal ROIC = after-tax operating margin x sales-to-capital
reinvestment rate = forecast growth / marginal ROIC
```

The plain-language investment control changes the governed capital-efficiency
assumption; the engine then recalculates marginal ROIC and the reinvestment
required to support the selected growth. The response displays all derived
changes. This avoids counting the same growth economics twice.

Changing forecast period re-parameterizes the growth and profitability fade so
that it still reaches the same terminal endpoint. It must not merely add extra
years of elevated growth. Changing long-term growth updates both the explicit
fade and the terminal-value calculation consistently.

Presets, individual controls, and sensitivity tables must call one canonical
adapter transform. A required-return change cannot silently alter terminal
ROIC in one entry path while leaving it unchanged in another. If policy couples
two variables, the dependency is applied identically and disclosed everywhere.

### 4.1 Model capability contract

The frontend renders controls from a backend-owned capability description, not
from ticker-specific conditions. A representative response is:

```json
{
  "base_snapshot_id": "MSFT-2025-06-30-MSFT-ENTERPRISE-CLOUD-1.0",
  "base_snapshot_hash": "sha256:...",
  "capability_token": "opaque-signed-token",
  "as_of_date": "2026-08-02",
  "financial_period": "FY2025",
  "market": "US",
  "currency": "USD",
  "source_publication_state": "review_required",
  "model_adapter": "fcff_v1",
  "model_policy_version": "US-FCFF-1.0",
  "discount_policy_version": "US-DISCOUNT-1.0",
  "publication_policy_version": "PUBLICATION-1.0",
  "schema_version": "valuation-controls-1.0",
  "compute_location": "server",
  "controls": [
    {
      "id": "required_return",
      "label": "Required return",
      "unit": "rate",
      "default": 0.087,
      "selected": 0.087,
      "min": 0.067,
      "max": 0.107,
      "step": 0.001,
      "operation": "absolute_value",
      "enabled": true,
      "dependencies": ["long_term_growth"],
      "technical_target": "wacc"
    }
  ]
}
```

The registry owns labels, units, defaults, bounds, steps, typed operations,
dependencies, technical targets, adapter version, and plain-language
explanations. Typed operations distinguish additive percentage-point changes
from relative multipliers. This gives future model families a stable UI
contract without pretending that one percentage point has the same meaning for
revenue growth, ROE, AFFO growth, and dividend growth.

The immutable snapshot binds the input hash and every model, adapter, forecast,
discount, publication, and schema version. The signed opaque
`capability_token` carries that binding into scenario requests. Historical
adapter versions remain executable for the supported audit-retention period;
if one is no longer executable, the request fails as stale rather than running
under newer behavior.

### 4.2 Later-model safeguards

Before additional adapters are enabled:

- **REIT/RNAV:** cap rate and discount rate/terminal growth cannot independently
  control the same terminal value; recurring property CapEx is deducted once.
- **SOTP:** calculate component values, normalize currency and valuation date,
  deduct central costs, add non-operating assets, deduct debt/preferred/NCI,
  then apply any governed holding-company discount.
- **Mining/oil:** reserves, mine life, royalties, closure liabilities, and
  project dates remain locked facts. Only governed commodity-curve and unit-cost
  overlays are candidates; no perpetual growth or discretionary life extension.
- **Comparable multiples:** return a `relative_value_indication`, not an
  intrinsic value, and require a dated, licensed peer snapshot. Keep this
  unavailable in filing-only U.S. mode.

## 5. Scenario Presets

The existing **Bear**, **Base**, and **Bull** buttons remain shortcuts:

- **Bear:** lower growth and profitability, higher required return, and greater
  investment requirements.
- **Base:** exact FinSight governed defaults.
- **Bull:** higher growth and profitability and lower required return within
  policy bounds. Reinvestment remains consistent with the selected growth;
  improved capital efficiency is included only when the active model policy
  explicitly supports and justifies it.

Selecting a preset moves the controls to the preset assumptions. Changing any
control after selecting a preset changes the label to **Custom scenario**.
Base must reproduce the checked-in official result exactly. Bear and Bull must
reproduce the model's governed scenario outputs exactly; they are scenario
endpoints, not statistical confidence intervals.

## 6. Interface Behavior

Each control displays:

- the user-facing label;
- the selected numeric value;
- the FinSight-default marker and numeric value;
- the permitted range;
- a one-sentence description of the direction of impact; and
- a per-control reset action where space permits.

The panel also provides one **Restore FinSight defaults** action. The UI uses an
explicit state machine:

```text
official -> preset_user_scenario -> custom_user_scenario
```

Selecting Base or restoring defaults exits What-if mode and returns to the
immutable `official` result. Bear and Bull are `preset_user_scenario`; any edit
becomes `custom_user_scenario`. Every active scenario retains a persistent
**Hypothetical user scenario** banner.

Valuation outputs update immediately in the browser for models whose complete
calculation is safely available client-side. Server-owned or protected models
use a debounced scenario request and display a short calculating state.

The initial U.S. implementation uses a server-side scenario evaluator because
the public-safe Apple and Microsoft artifacts intentionally omit private audit
inputs needed for exact recalculation. Client-side calculation is allowed only
when a separately reviewed public-safe calculation kernel has all required
inputs and matches the server's golden outputs.

The initial runtime decision is explicit:

- U.S. FCFF/EPV and BDO bank scenarios calculate server-side in full-stack
  mode and are preset-only in the browser-local research build.
- The Philippine ordinary-company DCF may calculate client-side after its
  public-safe kernel passes parity and safety tests.
- A model with neither a safe local kernel nor a scenario endpoint remains
  preset-only; the UI must not pretend sliders are live.

After recalculation, the interface identifies the largest valuation driver:

> Your estimate decreased from $316.78 to $284.20 mainly because required
> return increased from 8.7% to 9.7%.

This explanation is deterministic and calculation-based. With at most six
controls, exact Shapley attribution is the default for multiple simultaneous
changes; any numerical interaction residual is shown as **combined effects**.
Tie-breaking follows the stable registry control order. The result must not
depend on the order in which sliders were moved. It does not require generative
AI.

Sliders are paired with keyboard-accessible numeric inputs, explicit units,
sensible step sizes, mobile touch targets, and screen-reader labels. A slider
alone is not sufficiently precise or accessible.

## 7. Scenario Contract

The scenario request contains only permitted assumption changes:

```json
{
  "base_snapshot_id": "string",
  "base_snapshot_hash": "sha256:...",
  "capability_token": "opaque-signed-token",
  "scenario_type": "user_scenario",
  "model_policy_version": "string",
  "changes": [
    {
      "control_id": "growth_outlook",
      "operation": "add_percentage_points",
      "unit": "rate",
      "value": 0.01
    },
    {
      "control_id": "investment_needed",
      "operation": "multiply_default",
      "unit": "multiple",
      "value": 1.10
    }
  ]
}
```

The service resolves these concepts through the pinned model adapter. The
response contains the primary custom estimate, its comparison with the official
base, effective translated assumptions, warnings, validation status, and a
driver explanation. Bear and Bull remain separately named preset endpoints;
the custom estimate is not described as a confidence range. The response must
not return private filing tables or mutate the official valuation artifact.

`model_results` is keyed by primary and supporting model. Each model reruns only
when the changed controls apply to it, stays unblended, and returns `changed`.
An unchanged support model includes a reason such as **EPV is a no-growth model,
so the growth change does not affect it**. Profitability or WACC changes may
recalculate enterprise EPV; a linked bank DDM recalculates only through controls
supported by its own adapter.

The response includes `scenario_id`, `is_official: false`, valuation/as-of and
financial-period metadata, currency, compute location, all applicable version
identifiers, base control values, requested values, effective translated
values, derived dependent values, and adapter warnings. A strict per-adapter
public-response allowlist prevents translated assumptions from leaking private
segment amounts or filing tables.

The response keeps source governance separate from scenario validity:

```json
{
  "source_publication_state": "review_required",
  "scenario_validation_state": "valid",
  "effective_publication_state": "review_required",
  "value_visible": true,
  "controls_visible": true,
  "visibility_reason": "Controlled provisional valuation surface",
  "official_value_unchanged": true
}
```

A valid user scenario does not upgrade the reliability of the underlying
official source valuation.

Scenario validity maps to a candidate publication state as follows:

- `valid` -> `pass`;
- `warning` -> `review_required`; and
- `invalid` -> `withheld`, with no custom value displayed.

The authoritative effective state is the more restrictive of the source state
and this candidate state. These effective visibility fields are server
decisions; clients must not derive or relax them independently.

## 8. Validation and Safety Rules

At minimum:

1. Terminal growth must remain below the applicable discount rate and preserve
   the governed minimum spread.
2. Growth must fade toward terminal growth by the end of the forecast.
3. Profitability and ROE must remain within model-policy bounds.
4. Reinvestment cannot become negative unless a model explicitly permits asset
   liquidation.
5. The selected forecast horizon must be supported by the active model.
6. Every scenario reruns the applicable forecast-quality, bridge, sensitivity,
   and publication gates; running only the valuation equation is insufficient.
7. A user scenario inherits the official valuation's source and publication
   limitations; it cannot upgrade `review_required` or `withheld` to `pass`.
8. Effective visibility is the more restrictive of the source publication
   state and scenario validation state. A `withheld` base exposes neither
   controls nor intrinsic value. A `review_required` scenario stays within the
   same controlled surface and retains its provisional label.
9. A scenario cannot change the official model route, blend primary and support
   models, or make EPV respond to growth-only controls.
10. Finite-life models expose neither perpetual growth nor an arbitrary life
    extension.
11. Every active scenario is labeled **Hypothetical user scenario — not the official
   FinSight estimate**.

## 9. Data Flow

```text
Official FinSight valuation + versioned model policy
                |
                v
      Universal controls and preset
                |
                v
 Canonical model-family adapter translation
                |
                v
       Existing valuation calculation
                |
                v
 Forecast-quality + validation/publication gates
                |
                v
 Scenario value + warnings + driver explanation
```

## 10. Error Handling

- An invalid control combination shows the exact reason beside the affected
  control. If the last valid scenario remains visible, it is dimmed and labeled
  **Stale — does not reflect current controls**; otherwise the custom result is
  hidden until the input is valid.
- Unsupported controls are hidden, not shown as disabled without explanation.
- A stale model-policy version forces the client to reload current defaults
  before recalculation.
- A failed server calculation preserves the official FinSight value and states
  that the custom scenario could not be calculated.
- Unknown model families fail closed and expose no editable assumptions.

## 11. Testing Requirements

Automated coverage must include:

- Bear/Base/Bull mappings for every implemented model adapter;
- exact reproduction of checked-in Base, Bear, and Bull golden results;
- restore-default behavior;
- official, preset-scenario, and custom-scenario state transitions;
- default-marker accuracy;
- immediate or debounced recalculation;
- exact Shapley attribution, deterministic tie-breaking, and interaction residuals;
- control bounds and terminal-growth/discount-rate dependencies;
- bank and DDM growth/ROE/payout dependency derivation;
- separation of simple dividend-growth DDM from fundamental clean-surplus DDM;
- FCFF growth/marginal-ROIC/reinvestment dependency derivation;
- identical canonical transforms for presets, sliders, and sensitivities;
- confirmation that growth-only changes do not alter EPV;
- applicable supporting-model recalculation, `changed` flags, and no blending;
- segment-overlay reconciliation without segment-specific controls;
- forecast-horizon re-fade to the same governed endpoint;
- client/server parity wherever both calculation paths exist;
- immutability of the official valuation artifact;
- inheritance of `pass`, `review_required`, and `withheld` restrictions;
- withheld-state suppression of both controls and values;
- authoritative server visibility fields for every publication-state combination;
- no raw financial-statement values in public scenario artifacts;
- per-adapter public-response allowlist enforcement;
- no stock-price input in intrinsic-value calculations;
- deterministic results from the same base snapshot and changes;
- capability-token/version pinning and stale historical-adapter failure;
- keyboard, numeric-input, screen-reader, mobile, and step-size behavior; and
- stale-result labeling during invalid or failed calculations.

## 12. Initial Delivery Scope

The first implementation should support these model adapters, subject to the
runtime limits in Section 6:

1. U.S. FCFF DCF/EPV issuers, including Apple and Microsoft;
2. the existing Philippine ordinary-company DCF route; and
3. the BDO bank residual-income route.

Other adapters will be added as their underlying valuation models become
operational. The initial release will not include company-specific sliders,
segment-level editing, manual changes to filing facts, saved cloud scenarios,
or AI-generated explanations.

Before implementation is considered publishable, the existing U.S. artifact
path must be audited so that `review_required` is never treated as equivalent
to `pass`. Scenario controls for a provisional valuation may appear only on the
same clearly labeled controlled surface as the provisional official result.
