# FinSight Universal Valuation Controls

## Business and Website Implementation Handoff

**Document date:** August 2, 2026

**Design status:** Reviewed and ready for implementation planning

**Feature status:** The standard Bear, Base, and Bull cases exist today. Live custom assumption controls are not yet implemented.

## 1. Executive Summary

FinSight should let users create a personal **What-if valuation** by changing a
small number of understandable assumptions, such as growth and required return.
The experience should resemble the simplicity of GuruFocus or Alpha Spread,
without exposing company-specific sliders or allowing users to alter reported
financial-statement facts.

The recommended approach is:

- show the same plain-language control categories across companies;
- let the valuation engine decide which controls apply to each model;
- keep the official FinSight estimate unchanged;
- label every Bear, Bull, or custom result as hypothetical;
- derive mathematically linked values instead of letting users create impossible
  combinations; and
- obtain allowed ranges, defaults, and validation rules from the backend rather
  than hard-coding them into the website.

This gives users a simple interface while keeping the financial logic controlled
and expandable to future sectors and valuation models.

## 2. What Users Should Experience

### Default view

The user first sees the official FinSight valuation and the existing:

- Bear case;
- Base case; and
- Bull case.

Base represents the official FinSight assumptions. Bear and Bull are governed
hypothetical scenarios, not confidence intervals and not recommendations.

### What-if mode

Selecting **Customize assumptions** opens a simple panel. The standard controls
are:

| User-facing control | What it means |
|---|---|
| Growth outlook | How quickly the business may grow during the forecast |
| Profitability | How much profit or return the business may earn |
| Required return | The return required for taking the investment risk |
| Long-term growth | Sustainable growth after the main forecast period |

The collapsed **Advanced assumptions** section may contain:

| Advanced control | What it means |
|---|---|
| Investment needed for growth | How much reinvestment is needed to support growth |
| Forecast period | How many years are forecast in detail |

Only controls supported by the active valuation model should appear. The
website must not show an irrelevant control merely to keep every company page
visually identical.

### Required interface elements

Every control must show:

- the selected value;
- the original FinSight default and a visible default marker;
- the permitted minimum and maximum;
- a short explanation of what the control changes;
- a precise numeric input beside the slider; and
- an individual reset action where practical.

The panel must also include **Restore FinSight defaults**.

Use this beginner warning near the controls:

> Not familiar with valuation assumptions? Keep the FinSight defaults or use
> the Bear, Base, and Bull presets. Large changes can produce unrealistic
> estimates.

### Result labeling

The website must always distinguish these states:

| State | Required label and behavior |
|---|---|
| Official | Shows the unchanged FinSight estimate |
| Bear or Bull | Shows **Hypothetical user scenario** |
| Custom | Shows **Hypothetical user scenario — not the official FinSight estimate** |
| Review required | Also shows **Preliminary valuation — requires data review** |
| Withheld | Shows the reason; no intrinsic value and no assumption controls |

Selecting Base or restoring defaults exits What-if mode and returns to the
official result.

A `review_required` value may appear only in an explicitly controlled review
experience with its provisional label. It must not be released as an ordinary
public FinSight estimate. Only a `pass` result may be automatically published.

## 3. What Must Never Be Editable

Users must not change reported or source-derived facts through these controls,
including:

- reported revenue, profit, cash flow, assets, or book value;
- cash and debt;
- shares outstanding;
- historical financial-statement periods;
- reported segment values;
- reserves, mine life, royalties, or closure liabilities;
- source filing identity or dates; or
- the model selected by FinSight.

User controls change forecast assumptions only. They never rewrite company
history, change the official valuation, or switch the primary valuation model.

Current stock price, market capitalization, and third-party analyst estimates
must not be introduced into the intrinsic-value calculation.

## 4. One Interface, Different Model Logic

The labels are reusable, but the mathematics are not identical across models.
A backend model adapter translates each plain-language control into the correct
technical variable.

| Model | Supported interpretation |
|---|---|
| FCFF DCF | Revenue growth, operating margin, WACC, terminal growth, capital efficiency, and forecast years |
| FCFE DCF | Equity cash-flow or earnings growth, margin or ROE, cost of equity, terminal growth, and forecast years |
| EPV | Normalized earnings and WACC only; growth and terminal-growth controls do not apply |
| Bank residual income | Book or earnings growth, ROE, cost of equity, terminal growth, and forecast years |
| Fundamental DDM | Earnings or book growth, ROE, cost of equity, terminal growth, and forecast years |
| Simple two-stage DDM | Dividend growth, cost of equity, terminal dividend growth, and forecast years |
| REIT/property | Rental or AFFO growth, margin, required return, terminal growth, recurring property CapEx, and forecast years |

Other model families may use replacement controls later:

- comparable multiples: target multiple or peer premium/discount;
- RNAV/NAV: capitalization rate or discount to NAV;
- mining/oil: governed commodity-price and operating-cost assumptions; and
- SOTP: component-category adjustments and holding-company discount.

These later controls must not be hard-coded by ticker. They may be selected from
governed asset, commodity, property, or component categories found in locked
issuer facts.

ETF premium/discount controls do not belong in this intrinsic-value feature.
They would require a separate market-price-indication product.

## 5. Preventing Invalid Valuations

Some assumptions are mathematically connected. The website must not expose all
connected values as independent sliders.

### FCFF companies

Growth, profitability, capital efficiency, and reinvestment are connected:

```text
marginal ROIC = after-tax operating margin x sales-to-capital
reinvestment rate = forecast growth / marginal ROIC
```

The user may adjust growth, margin, and the plain-language investment-efficiency
control. The engine derives the required reinvestment. Reinvestment is not an
additional independent slider.

### Banks and fundamental dividend models

Growth, ROE, retention, and payout are connected:

```text
retention ratio = long-term growth / terminal ROE
payout ratio = 1 - retention ratio
```

The user may adjust growth and ROE. The engine derives payout. A simple
dividend-growth model is different: it forecasts dividends directly and should
not show ROE or payout controls.

### Forecast period

Increasing the forecast period must not simply add more years of unusually high
growth. The engine must reshape the forecast so growth and profitability still
fade toward the same governed terminal position.

### Segment-based companies

Users receive consolidated controls, not segment-specific sliders. The backend
allocates the change across segments using governed weights and caps, then
reconciles back to the consolidated total. If reconciliation is impossible, the
scenario is rejected instead of silently changing the user's request.

## 6. Preset Behavior

Presets are owned by each model policy rather than by generic frontend code.

- **Bear:** normally lower growth and profitability, higher required return,
  and weaker capital efficiency where applicable.
- **Base:** exact FinSight defaults and exact reproduction of the official
  checked result.
- **Bull:** normally higher growth and profitability and lower required return.
  Better capital efficiency is included only where the model policy supports it.

Changing a slider after choosing Bear or Bull changes the state to **Custom**.
The website must not assume that “less reinvestment” is always bullish; for
example, bank growth requires retained capital.

## 7. Live Calculation and Current Technical Reality

FinSight currently has two runtime modes:

1. a browser-local research app using generated data; and
2. an optional full-stack website using the FastAPI backend.

The public Apple and Microsoft artifacts intentionally exclude private audit
inputs. BDO also currently uses precomputed scenarios. Therefore:

| Valuation route | Initial custom-control behavior |
|---|---|
| Apple and Microsoft U.S. models | Calculate through a new server-side scenario endpoint |
| BDO bank model | Calculate through a new server-side scenario endpoint |
| Browser-local Apple, Microsoft, and BDO | Preset-only until a server is available |
| Philippine ordinary-company DCF | May calculate locally only after public-data safety and server-parity testing |

The live website must not pretend a slider is interactive when no safe
calculation path exists.

## 8. Website-to-Engine Contract

The frontend should request a model capability description. This tells the
website which controls to render and provides:

- the immutable base snapshot identifier and hash;
- an opaque signed capability token;
- market, currency, financial period, and valuation date;
- model and policy versions;
- calculation location: browser, server, or preset-only;
- allowed controls;
- default, selected, minimum, maximum, and step values;
- units and operation type;
- dependencies and technical targets; and
- the official publication state.

The website then sends only permitted changes. A simplified example is:

```json
{
  "base_snapshot_id": "MSFT-2025-06-30-MSFT-ENTERPRISE-CLOUD-1.0",
  "base_snapshot_hash": "sha256:...",
  "capability_token": "opaque-signed-token",
  "scenario_type": "user_scenario",
  "changes": [
    {
      "control_id": "growth_outlook",
      "operation": "add_percentage_points",
      "unit": "rate",
      "value": 0.01
    }
  ]
}
```

The server response must contain authoritative:

- scenario identifier;
- primary result and separately identified supporting-model results;
- whether each supporting result changed;
- effective translated and derived assumptions;
- warnings and plain-language driver explanation;
- source, scenario, and effective publication states;
- `value_visible` and `controls_visible`; and
- a visibility reason.

The frontend must obey the server's visibility fields. It must never independently
upgrade a provisional or withheld result.

## 9. Supporting Models

Primary and supporting models remain separate. FinSight must not average or
blend them merely because the user changed an assumption.

Examples:

- An FCFF growth change recalculates DCF but does not change EPV because EPV is
  a no-growth model.
- A WACC or normalized-profitability change may recalculate EPV.
- A bank's supporting DDM recalculates only for controls supported by its own
  adapter.

When a supporting model remains unchanged, the website should say why.

## 10. Publication and Safety Rules

FinSight uses three publication states:

- `pass`;
- `review_required`; and
- `withheld`.

A scenario also has a validation state:

- `valid` maps to a candidate `pass`;
- `warning` maps to a candidate `review_required`; and
- `invalid` maps to `withheld`.

The server selects whichever state is more restrictive between the official
source valuation and the scenario. A user scenario can never make the official
valuation more publishable.

Every scenario must rerun the applicable forecast-quality, bridge, sensitivity,
and publication checks. Recalculating only the valuation equation is not enough.

The public response must use a strict allowlist. It may include derived values,
aggregate assumptions, warnings, and filing links, but must not expose:

- private audit schedules;
- raw financial-statement tables;
- private segment amounts;
- source document text; or
- protected model internals beyond the approved methodology disclosure.

## 11. Error and Feedback Behavior

- Invalid combinations show a specific error beside the affected control.
- The engine never silently changes an invalid assumption.
- If the previous scenario remains visible after an invalid edit, dim it and
  label it **Stale — does not reflect current controls**.
- A failed server request restores or preserves the official FinSight result and
  explains that the custom scenario could not be calculated.
- An expired policy or capability token requires refreshed defaults.
- Unknown models fail closed and expose no custom controls.
- The largest-driver explanation must be deterministic and independent of the
  order in which sliders were moved.

## 12. Accessibility and Mobile Requirements

Each slider must also provide:

- a keyboard-accessible numeric field;
- visible units;
- meaningful step sizes;
- screen-reader labels;
- sufficient color contrast;
- large mobile touch targets; and
- text or icons in addition to color for warnings and states.

Sliders alone are not precise or accessible enough.

## 13. Recommended Delivery Plan

### Phase 1 — Contract and governance

- Implement the model-capability registry.
- Implement the official/scenario UI state machine.
- Add authoritative server visibility fields.
- Audit the current U.S. public-artifact path so `review_required` is never
  treated as equivalent to an automatically publishable `pass` result.

### Phase 2 — First live model adapters

- Implement the canonical FCFF adapter for Apple and Microsoft.
- Implement the bank residual-income adapter for BDO.
- Add the server-side scenario endpoint.
- Keep supporting models separate and unblended.
- Reuse the same adapter transform for presets, sliders, and sensitivity tables.

### Phase 3 — Website controls

- Add the four standard controls.
- Add the collapsed Advanced section only where supported.
- Add default markers, restore defaults, and numeric inputs.
- Add hypothetical and provisional labels.
- Add deterministic “why the estimate moved” explanations.

### Phase 4 — Verification and controlled release

- Confirm Base, Bear, and Bull exactly reproduce checked golden values.
- Confirm invalid inputs fail visibly.
- Confirm official artifacts never change.
- Confirm all publication states suppress or label values correctly.
- Confirm no private or raw financial data reaches public website assets.
- Test keyboard, screen-reader, mobile, and server-failure behavior.
- Release first to a controlled beta group.

### Phase 5 — Additional model families

Add FCFE, dividend, property/RNAV, mining/oil, SOTP, and relative-valuation
adapters only after each model has its own dependency rules, validation suite,
licensed data path, and public-response allowlist.

## 14. Responsibilities

### Live website owner

- Build the reusable control components and responsive layout.
- Render controls only from the capability response.
- Implement official, preset, custom, review, stale, and withheld UI states.
- Obey server visibility decisions.
- Never hard-code ticker-specific ranges or financial formulas.

### Valuation/backend owner

- Define model adapters, defaults, bounds, steps, and dependencies.
- Implement scenario calculations and validation gates.
- Version and retain reproducible snapshot behavior.
- Return public-safe, allowlisted responses.
- Maintain golden calculations and cross-model checks.

### Shared responsibility

- Agree on the capability and scenario schemas.
- Test every state end to end.
- Review language so hypothetical results cannot be mistaken for official values
  or investment recommendations.

## 15. Acceptance Checklist

The feature is ready for public release only when all answers are **Yes**:

- [ ] Does Base exactly restore the official FinSight result?
- [ ] Are Bear, Bull, and Custom always labeled hypothetical?
- [ ] Are reported financial facts locked?
- [ ] Does the backend, rather than the ticker page, define available controls?
- [ ] Are linked assumptions derived rather than independently adjustable?
- [ ] Do presets, sliders, and sensitivities use the same adapter logic?
- [ ] Are supporting models shown separately and never automatically blended?
- [ ] Are all scenario-quality and publication checks rerun?
- [ ] Does `withheld` hide both the custom value and controls?
- [ ] Does `review_required` retain a clear provisional label?
- [ ] Are stale and failed calculations unmistakable?
- [ ] Are slider values precise and accessible without a mouse?
- [ ] Are all public responses free of raw or private financial-statement data?
- [ ] Can a historical scenario be reproduced from its pinned snapshot and policy?
- [ ] Do Apple, Microsoft, BDO, and existing Philippine valuations remain unchanged
      when the feature is not in What-if mode?

## 16. Final Recommendation

Proceed with this feature using a **universal interface plus model-specific
adapters**. This is the best balance between simplicity and financial accuracy.

The design is ready for implementation planning, but the feature is not yet
ready to be switched on in the live website. The server scenario endpoint,
capability registry, publication-state audit, and full verification suite are
required first.

For implementation details, the internal technical source is:

`docs/superpowers/specs/2026-08-02-universal-valuation-controls-design.md`

This handoff is the authoritative product and website summary for the feature.
The broader `SYSTEM_ARCHITECTURE.md` currently contains an earlier conceptual
scenario contract; it should be aligned with this reviewed contract when
implementation begins.
