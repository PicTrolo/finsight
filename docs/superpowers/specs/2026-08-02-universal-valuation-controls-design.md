# FinSight Universal Valuation Controls Design

**Date:** 2026-08-02
**Status:** Approved design, pending implementation plan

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
6. **Invalid combinations fail visibly.** The engine must clamp, warn, require
   review, or withhold a scenario according to governed rules. It must never
   silently repair an invalid assumption.

## 3. User-Facing Controls

### 3.1 Standard controls

These four controls appear whenever the active model supports them:

| Control | Plain-language meaning | Initial governed range |
|---|---|---:|
| Growth outlook | How quickly the business grows during the explicit forecast | FinSight default ±3 percentage points |
| Profitability | How much profit or return the business earns | FinSight default ±3 percentage points |
| Required return | The return required for taking the investment risk | FinSight default ±2 percentage points |
| Long-term growth | Sustainable growth after the explicit forecast | 0%–3%, further limited by jurisdiction and model rules |

The exact permitted bounds come from a versioned model-policy registry. The UI
must not hard-code universal numeric limits when a model or jurisdiction needs
stricter limits.

### 3.2 Advanced controls

The collapsed **Advanced assumptions** section may expose:

| Control | Plain-language meaning | Initial governed range |
|---|---|---:|
| Investment needed for growth | How much cash must be reinvested to produce growth | FinSight default ±25% |
| Forecast period | How many years are modeled explicitly | Governed choices of 5, 8, or 10 years |

Forecast period is a segmented selector rather than a continuous slider.

### 3.3 Model-level replacement controls

Some models do not support all six concepts. The adapter may replace irrelevant
controls with a model-level input:

| Model family | Permitted replacement control |
|---|---|
| Comparable multiples | Target multiple or peer-multiple premium/discount |
| RNAV/NAV | Capitalization rate or discount to NAV |
| Mining/oil finite-life NAV | Commodity-price outlook and operating-cost adjustment |
| SOTP | Component valuation adjustment and holding-company discount |
| ETF | Discount/premium to underlying NAV, if legally and methodologically permitted |

Replacement controls are model-specific, never issuer-specific.

## 4. Model Adapter Mapping

| Universal control | FCFF/FCFE/EPV operating company | Bank residual income/DDM | REIT/property | Dividend model |
|---|---|---|---|---|
| Growth outlook | Revenue, earnings, or FCFF growth overlay | Earnings and book-value growth overlay | Rental, NOI, or AFFO growth overlay | Dividend-growth overlay |
| Profitability | Operating-margin or normalized-return overlay | ROE overlay | NOI/AFFO margin overlay | Sustainable payout or earnings-return overlay |
| Required return | WACC for FCFF; cost of equity for FCFE/EPV | Cost of equity | WACC or cost of equity according to claim valued | Cost of equity |
| Long-term growth | Perpetual or terminal growth | Terminal book-value/earnings growth | Terminal NOI/AFFO growth | Terminal dividend growth |
| Investment needed | Reinvestment or sales-to-capital adjustment | Capital retention/payout adjustment | Recurring property CapEx adjustment | Retained-earnings/payout adjustment |
| Forecast period | Explicit DCF years | Residual-income forecast years | Explicit AFFO/RNAV years | High-growth DDM years |

Adapters apply one consolidated overlay to the company forecast. They do not
expose individual segments. If a company uses a segment forecast, the adapter
distributes the consolidated overlay using the governed segment weights and
then reconciles the result back to consolidated totals.

## 5. Scenario Presets

The existing **Bear**, **Base**, and **Bull** buttons remain shortcuts:

- **Bear:** lower growth and profitability, higher required return, and greater
  investment requirements.
- **Base:** exact FinSight governed defaults.
- **Bull:** higher growth and profitability, lower required return, and lower
  investment requirements within policy bounds.

Selecting a preset moves the controls to the preset assumptions. Changing any
control after selecting a preset changes the label to **Custom scenario**.

## 6. Interface Behavior

Each control displays:

- the user-facing label;
- the selected numeric value;
- the FinSight-default marker and numeric value;
- the permitted range;
- a one-sentence description of the direction of impact; and
- a per-control reset action where space permits.

The panel also provides one **Restore FinSight defaults** action. Restoring
defaults returns to the Base scenario and removes the custom label.

Valuation outputs update immediately in the browser for models whose complete
calculation is safely available client-side. Server-owned or protected models
use a debounced scenario request and display a short calculating state.

After recalculation, the interface identifies the largest valuation driver:

> Your estimate decreased from $316.78 to $284.20 mainly because required
> return increased from 8.7% to 9.7%.

This explanation is deterministic and calculation-based. It does not require
generative AI.

## 7. Scenario Contract

The scenario request contains only permitted assumption changes:

```json
{
  "base_valuation_id": "string",
  "scenario_type": "user_scenario",
  "model_policy_version": "string",
  "changes": {
    "growth_outlook_delta": 0.01,
    "profitability_delta": 0.005,
    "required_return_delta": 0.01,
    "long_term_growth": 0.02,
    "investment_requirement_delta": 0.10,
    "forecast_years": 8
  }
}
```

The service resolves these concepts through the active model adapter. The
response contains the scenario valuation, range, effective translated
assumptions, warnings, validation status, and a driver explanation. It must not
return private filing tables or mutate the official valuation artifact.

## 8. Validation and Safety Rules

At minimum:

1. Terminal growth must remain below the applicable discount rate and preserve
   the governed minimum spread.
2. Growth must fade toward terminal growth by the end of the forecast.
3. Profitability and ROE must remain within model-policy bounds.
4. Reinvestment cannot become negative unless a model explicitly permits asset
   liquidation.
5. The selected forecast horizon must be supported by the active model.
6. A user scenario inherits the official valuation's source and publication
   limitations; it cannot upgrade `review_required` or `withheld` to `pass`.
7. A scenario derived from a withheld official valuation must remain withheld.
8. Every result is labeled **Hypothetical user scenario — not the official
   FinSight estimate**.

## 9. Data Flow

```text
Official FinSight valuation + versioned model policy
                |
                v
      Universal controls and preset
                |
                v
      Model-family adapter translation
                |
                v
       Existing valuation calculation
                |
                v
        Validation/publication gates
                |
                v
 Scenario value + warnings + driver explanation
```

## 10. Error Handling

- An invalid control combination shows the exact reason beside the affected
  control and retains the last valid result.
- Unsupported controls are hidden, not shown as disabled without explanation.
- A stale model-policy version forces the client to reload current defaults
  before recalculation.
- A failed server calculation preserves the official FinSight value and states
  that the custom scenario could not be calculated.
- Unknown model families fail closed and expose no editable assumptions.

## 11. Testing Requirements

Automated coverage must include:

- Bear/Base/Bull mappings for every implemented model adapter;
- restore-default behavior;
- default-marker accuracy;
- immediate or debounced recalculation;
- deterministic largest-driver explanations;
- control bounds and terminal-growth/discount-rate dependencies;
- segment-overlay reconciliation without segment-specific controls;
- immutability of the official valuation artifact;
- inheritance of `pass`, `review_required`, and `withheld` restrictions;
- no raw financial-statement values in public scenario artifacts;
- no stock-price input in intrinsic-value calculations; and
- deterministic results from the same base snapshot and changes.

## 12. Initial Delivery Scope

The first implementation should support:

1. U.S. FCFF DCF/EPV issuers, including Apple and Microsoft;
2. the existing Philippine ordinary-company DCF route; and
3. the BDO bank residual-income route.

Other adapters will be added as their underlying valuation models become
operational. The initial release will not include company-specific sliders,
segment-level editing, manual changes to filing facts, saved cloud scenarios,
or AI-generated explanations.
