# FinSight Repository Consolidation Design

**Date:** 2026-08-02
**Status:** Approved after self-review and three independent blocker reviews

## 1. Objective

Create one understandable, conventional FinSight workspace at the repository
root without deleting or losing prior work. The consolidated workspace must
represent the current product direction:

- Philippine issuers route by PSE subsector;
- U.S. issuers route by FinSight valuation archetype;
- Apple, Microsoft, and BDO valuation results and controlled-beta visibility
  remain stable;
- Bear, Base, and Bull scenarios remain implemented;
- universal custom controls remain an approved design, not a live feature;
- public application assets contain only approved public-safe outputs; and
- local source filings, raw parser evidence, private audit data, and historical
  experiments remain available but outside the runnable public application.

## 2. Safety Principles

1. Delete nothing as part of this migration.
2. Preserve the dirty root branch before switching the canonical workspace.
3. Do not commit private/local PSE source files or audit corpora.
4. Do not rewrite Git history or force-push.
5. Do not push or merge the consolidated branch without separate approval.
6. Use explicit paths; do not perform broad recursive deletion or cleanup.
7. Every moved current file must have references updated and tested.
8. Every archived group must have a manifest or README explaining its origin.
9. Generated public artifacts must pass an allowlist-based safety scan.
10. The existing Microsoft linked worktree remains available until the new root
    workspace passes verification and independent review.
11. Freeze and inventory both worktrees before any branch, index, or filesystem
    change.
12. Classify every non-ignored untracked path before moving it; untracked does
    not mean obsolete.

## 3. Canonical Source

The `agent/msft-valuation` branch is the source of truth because it contains:

- the complete Apple and Microsoft filing-only valuation paths;
- the BDO bank route;
- current publication gates;
- the updated system architecture;
- the reviewed universal-controls design; and
- the business-partner controls handoff.

The dirty root branch `agent/bdo-valuation-pipeline` is preserved as a historical
development branch. Unique local files are inventoried and either promoted into
the consolidated workspace or placed in the archive.

The repository root will switch to a new branch named
`finsight/consolidated`, created from `agent/msft-valuation`. The
existing Microsoft worktree is not removed during the migration.

## 4. Target Root Layout

```text
Investing Application/
├── README.md
├── SYSTEM_ARCHITECTURE.md
├── .gitignore
├── backend/
├── frontend/
├── infrastructure/
├── pdf-parser-script/
├── scripts/
├── docs/
│   ├── README.md
│   ├── architecture/
│   ├── business/
│   ├── methodology/
│   │   ├── philippines/
│   │   └── united-states/
│   ├── product/
│   └── superpowers/
└── archive/
    ├── README.md
    ├── reference/
    │   ├── historical-docs/
    │   └── legacy-code/
    ├── design-reference/
    ├── local-data/          # ignored
    ├── local-audit/         # ignored
    ├── local-cache/         # ignored
    ├── generated-reports/   # ignored
    └── root-snapshot/       # ignored
```

`backend`, `frontend`, `infrastructure`, `pdf-parser-script`, and `scripts`
remain at the root because they are active engineering components. `README.md`
and `SYSTEM_ARCHITECTURE.md` remain at the root because they are the normal
entry points for developers and future agents.

## 5. Current Documentation

The following current materials belong under `docs/`:

| Current material | Target |
|---|---|
| Consolidated Philippine valuation framework | `docs/methodology/philippines/valuation-engine-framework.md` |
| Philippine subsector company list | `docs/methodology/philippines/subsector-company-list.md` |
| U.S. equity valuation framework | `docs/methodology/united-states/equity-valuation-engine-framework.md` |
| U.S. forecast/discount/validation policy | `docs/methodology/united-states/forecast-discount-validation-policy.md` |
| Simple valuation guide | `docs/product/valuation-guide-simple.md` |
| Launch-readiness roadmap | `docs/product/launch-readiness-roadmap.md` |
| Universal controls partner handoff | `docs/product/universal-valuation-controls-handoff.md` |
| Product strategy and licensing recommendations | `docs/business/product-strategy-and-licensing.md` |

`docs/README.md` becomes the human-readable documentation index. Methodology
identifiers stored inside generated artifacts are updated to stable document
identifiers rather than fragile root-relative filenames.

## 6. Archive Classification

The archive is organized by purpose rather than by the date files happened to
be created.

### 6.1 Historical documents

Superseded valuation frameworks, external comparison drafts, old remediation
reports, old generated PDFs, and prior methodology editions go under
`archive/reference/historical-docs/` or `archive/generated-reports/`.

Historical documents receive a clear **Superseded** note when their conclusions
conflict with current artifacts. In particular, the Microsoft remediation
report that says `withheld` must not remain presented as the current release
state.

### 6.2 Legacy code and design references

The standalone prototype moves to
`archive/reference/legacy-code/prototype-static/`.
Unused mockups and token experiments move to `archive/design-reference/` unless
the live frontend imports them. Reference scans determine this before moving.

### 6.3 Local data and audit material

These remain on disk but outside Git and public assets:

- `FS-Testing/` and other PSE source PDFs;
- `PH-Stocks/` and spreadsheet source/reference files;
- SEC response caches;
- parser corpora and document evidence;
- private valuation results;
- source-table transcriptions;
- raw PSE evidence JSON; and
- local generated reports.

They move under the ignored archive subtrees. No public frontend path may link
directly to these files.

Rebuildable dependencies and generated caches such as `node_modules`, `dist`,
`__pycache__`, `.pytest_cache`, and TypeScript build metadata are separately
classified. They may remain in their already ignored conventional locations or
move to `archive/local-cache/`; they are never mixed with source/reference
material.

## 6.4 Disposition manifest

Before any move, create an explicit disposition manifest for every current
non-ignored untracked path. Each row records:

- original path;
- file type and size;
- SHA-256;
- current, historical, local-data, local-audit, generated, cache, or unknown;
- target path;
- whether it will be tracked; and
- the reason for the decision.

Current untracked methodology documents, product documents, mockups, survey
tools, frontend pages, pipeline code, fixtures, and scripts must be evaluated
individually. They cannot be blanket-archived merely because Git has not tracked
them on the dirty root branch.

## 6.5 Tracked SEC test fixtures

Tracked U.S. Companyfacts/submissions fixtures and the Microsoft controlled
capture require their own disposition review. For each fixture:

- document whether it is raw, reduced, or synthetic;
- record its source, size, fields retained, and test consumers;
- keep only reviewed reduced or synthetic hermetic fixtures required by core
  tests in Git;
- move full/raw captures to ignored local-data or local-audit storage; and
- prevent tests, private captures, and local archives from entering the backend
  production Docker build context.

Core unit and contract tests must pass from a clean clone without the ignored
local archive. Full filing replays that require local captures become a separate
explicitly gated verification suite.

## 7. Public Data Boundary

The consolidation closes the current public-asset mismatch:

- remove raw PSE evidence JSON from `frontend/public/data/`;
- keep raw parser evidence only under `archive/local-audit/`;
- replace the browser BDO module with a reduced public-safe DTO;
- exclude reported statement tables, raw text, private source maps, full
  forecast schedules, and private normalized inputs from public assets;
- retain derived intrinsic values, scenario labels, model names, aggregate
  governed assumptions, warnings, confidence/review state, and approved source
  attribution; and
- preserve the complete BDO audit result privately for reproducibility.

The BDO calculation engine and private audit artifact remain unchanged unless a
public serializer requires a narrowly scoped fix. The frontend consumes only
the reduced output.

## 8. Publication Semantics

This repository organization does not change which Apple, Microsoft, or BDO
values are visible. The current FinSight beta Valuation Lab is designated a
**controlled-beta review surface**. It may display `review_required` results
only with the existing prominent provisional label. A `withheld` value remains
null everywhere.

The legacy `publishable` boolean remains temporarily backward-compatible during
this migration and must not be interpreted as approval for an unrestricted
general-public launch. The organization adds documentation and golden UI/API
tests proving current controlled-beta behavior, but it does not rename the
field or alter valuation visibility.

Before a general-public release, a separate approved feature must replace the
ambiguous boolean with explicit surface-aware fields such as
`publicly_publishable`, `controlled_review_visible`, and `value_visible`, and
must define authentication/deployment enforcement. That behavior change is not
hidden inside a file-organization migration.

## 9. Migration Sequence

1. Freeze both worktrees. Record `git status --porcelain=v2`, worktree list,
   branch/HEAD SHAs, and file inventories for ignored and non-ignored files.
2. Create path, byte-size, modification-time, and SHA-256 manifests for both
   worktrees, excluding `.git` internals and treating the linked Microsoft
   worktree as a separate worktree rather than archive input.
3. Save the root tracked changes as a binary Git patch inside the ignored root
   snapshot, then create
   `backup/bdo-root-pre-consolidation-20260802` at the current root HEAD.
4. On that backup branch, stage only existing tracked modifications with
   `git add -u`, commit them, verify no tracked diff remains, and record the
   backup commit. Never stage untracked corpora or private data.
5. Build and review the explicit disposition manifest described in Section 6.4.
6. Identify every untracked root path that collides with a tracked path on
   `agent/msft-valuation`. Preserve each differing root version in the dated
   root snapshot with its original path and hash.
7. Preserve the five untracked Microsoft SEC-cache/result files under
   `archive/local-audit/us/msft/`, with their hashes, before changing their
   locations or ignore rules.
8. Move classified root materials to their disposition targets. Preserve the
   original relative path in the manifest. Do not blanket-move all untracked
   paths and do not blanket-ignore `archive/`.
9. Require an empty checkout-collision scan between remaining root untracked
   paths and the target branch tree.
10. Create branch `finsight/consolidated` from the exact reviewed
    `agent/msft-valuation` SHA. Switch the repository root to the new branch;
    never try to check out `agent/msft-valuation` itself while the linked
    worktree owns it.
11. Promote current unique materials from the root snapshot into the target
    `docs/`, source, or tools locations according to the disposition manifest.
12. Use `git mv` for tracked reorganization. Preserve current design/spec files;
    move only explicitly classified historical material into tracked
    `archive/reference/` locations.
13. Add granular ignore rules for `archive/local-data/**`,
    `archive/local-audit/**`, `archive/local-cache/**`,
    `archive/generated-reports/**`, and `archive/root-snapshot/**`. Keep
    `archive/reference/**` and its README trackable.
14. Classify every tracked U.S. SEC fixture under Section 6.5. Retain only
    reviewed reduced/synthetic fixtures required for hermetic core tests; move
    full/raw captures to ignored archive storage. Update `backend/.dockerignore`
    so tests, private captures, and repository archives cannot enter the
    production image context.
15. Update runtime metadata, generator paths, code imports, README commands,
    system architecture, parser documentation, artifact identifiers, and all
    references to moved files in one path-migration commit.
16. Move the tracked private BDO audit result to ignored local audit storage.
    Remove raw PSE pipeline JSON from `frontend/public`.
17. Add a reduced BDO public serializer and negative contract tests. Its public
    DTO may contain derived headline/range, approved aggregate assumptions,
    filing attribution, review state, and warnings, but no raw labels/text,
    reported statement amounts, source map, private normalized inputs, or full
    schedules.
18. Add golden UI/API tests proving that current Apple, Microsoft, and BDO
    controlled-beta visibility and provisional/withheld labels do not change.
19. Archive the existing ignored `frontend/dist` before building, then rebuild
    from the consolidated source.
20. Scan source artifacts and the production `dist` for forbidden BDO raw
    fields/text/schedules, private paths, and archive paths. Confirm the deploy
    context cannot serve repository-level `archive/` contents.
21. Run the complete verification suite in the order defined below and inspect
    the final Git diff, file manifests, and both worktree states.
22. Request an independent read-only review of the organized workspace.
23. Address review findings, rerun the complete suite, and commit only after the
    final evidence is clean.

Every phase ends with a Git commit so the migration can be reviewed or reverted
in small units.

## 10. Verification

The migration is complete only when all of the following pass:

- backend unit tests;
- U.S. Apple and Microsoft tests;
- BDO and Philippine valuation tests;
- PDF parser tests;
- frontend tests;
- frontend production build;
- Python compilation;
- deterministic Apple replay;
- deterministic Microsoft replay;
- BDO replay using the new archived local-data input path;
- core test execution from a clean-clone-equivalent checkout without ignored
  archive data;
- separately gated full filing replay when local captures are present;
- public-artifact raw-data safety scans;
- source and built-`dist` scans;
- tracked-file size, private-data, and secret scans;
- path/reference scans for old locations;
- Markdown link/path checks where practical;
- `git diff --check`;
- clean canonical Git status, excluding explicitly ignored local archive data;
- Apple, Microsoft, and BDO golden-result comparisons; and
- independent reviewer approval.

Verification runs in this order: backend tests, parser tests, frontend tests,
frontend build, Apple replay, Microsoft replay, BDO replay, schema comparisons,
safety scans, reference scans, Git checks, manifest/hash checks, then the
independent review.

## 11. Non-Goals

This migration does not:

- implement universal custom sliders;
- add new companies or valuation archetypes;
- change valuation assumptions or equations;
- resolve external legal or licensing questions;
- delete source filings or historical work;
- merge to `main`;
- push a branch; or
- deploy the live website.

## 12. Rollback

Rollback remains possible through three independent safeguards:

1. the preserved `agent/bdo-valuation-pipeline` backup branch;
2. the untouched `agent/msft-valuation` linked worktree; and
3. the ignored `archive/root-snapshot/` inventory for local/untracked material.

If any verification step fails because of the migration, work stops on the
consolidated branch. The original branches and local files remain available.
