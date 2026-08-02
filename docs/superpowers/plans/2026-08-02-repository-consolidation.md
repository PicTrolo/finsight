# FinSight Repository Consolidation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Consolidate FinSight into one conventional, reversible workspace while preserving all local work and keeping private filing evidence outside public application assets.

**Architecture:** Use `agent/msft-valuation` as the reviewed source tree and create `finsight/consolidated` from its exact SHA. Preserve the dirty BDO root branch, all colliding untracked files, and Microsoft local captures before switching the root checkout; then organize current documentation, quarantine local evidence under granular ignored archive paths, reduce the BDO browser artifact, and verify the three valuation paths and frontend from a clean-clone-equivalent state.

**Tech Stack:** Git worktrees and branches, Python 3 inventory/safety utilities, FastAPI/Pydantic backend, React/Vite/TypeScript frontend, Pytest, Vitest, Markdown documentation.

## Global Constraints

- Delete no source, audit, historical, or user-created material.
- Do not push, merge to `main`, deploy, rewrite history, or remove the Microsoft worktree.
- Do not commit PSE source PDFs, raw parser evidence, private valuation inputs, or full SEC captures.
- Preserve current Apple, Microsoft, and BDO controlled-beta visibility; do not change valuation equations or assumptions.
- `review_required` values remain visible only with the current prominent provisional label; `withheld` values remain null.
- Every moved current path must have a disposition row and every preserved local file must retain its SHA-256.
- Core tests must pass without ignored archive data; local full-filing replays remain separately gated.

---

## Planned File Structure

- Create `scripts/repository_inventory.py`: deterministic path/size/time/hash inventory and disposition support.
- Create `backend/tests/test_public_artifact_contract.py`: negative public DTO and controlled-beta visibility contracts.
- Create `docs/README.md`: current-document index.
- Create `archive/README.md`: archive boundary and recovery guide.
- Create `archive/reference/README.md`: tracked historical/reference policy.
- Move current methodology and product documents into `docs/methodology/**`, `docs/product/**`, and `docs/business/**`.
- Move the standalone prototype to `archive/reference/legacy-code/prototype-static/`.
- Modify `.gitignore`, `backend/.dockerignore`, `README.md`, `SYSTEM_ARCHITECTURE.md`, parser docs, generators, imports, and artifact identifiers for the new paths.
- Modify the BDO public serializer/generated module so the browser receives only the approved reduced DTO.
- Preserve private and local material under ignored `archive/local-*`, `archive/generated-reports`, and `archive/root-snapshot` subtrees.

### Task 1: Freeze and inventory both worktrees

**Files:**
- Create: `scripts/repository_inventory.py`
- Create: `backend/tests/test_repository_inventory.py`
- Create locally: `archive/root-snapshot/2026-08-02/manifests/*` (ignored after migration)

**Interfaces:**
- Produces: `inventory_tree(root: Path, excluded_roots: set[Path]) -> list[InventoryRow]`
- Produces: CSV rows with `path,size_bytes,mtime_ns,sha256,git_state,classification,target,tracked,reason`.

- [ ] Write tests proving inventories are lexicographically stable, hash file bytes, identify tracked/ignored/untracked state, and do not traverse `.git` or a linked worktree.
- [ ] Run `pytest backend/tests/test_repository_inventory.py -q`; expect failure because the utility is absent.
- [ ] Implement the utility with `hashlib.sha256`, `Path.rglob`, explicit exclusions, and `git check-ignore`/`git ls-files` state maps. Refuse to overwrite an existing manifest unless `--replace` is passed.
- [ ] Run the focused test; expect all tests to pass.
- [ ] Record both branch names, HEADs, `git worktree list --porcelain`, `git status --porcelain=v2 --ignored`, full inventories, and non-ignored disposition candidates under the dated root snapshot.
- [ ] Validate that each manifest has a unique path and non-empty SHA for every regular file.

### Task 2: Preserve the dirty BDO root and collision copies

**Files:**
- Create local branch: `backup/bdo-root-pre-consolidation-20260802`
- Create locally: `archive/root-snapshot/2026-08-02/root-tracked.patch`
- Create locally: `archive/root-snapshot/2026-08-02/collisions/**`
- Create locally: `archive/root-snapshot/2026-08-02/disposition.csv`

**Interfaces:**
- Consumes: Task 1 inventories.
- Produces: a committed tracked-only root backup and recoverable copies of every differing checkout collision.

- [ ] Generate a binary patch of root tracked changes and verify `git apply --check --reverse` succeeds against the dirty root.
- [ ] Create the backup branch at the current root HEAD, run `git add -u`, inspect the staged name/status list, and commit only tracked modifications.
- [ ] Compare all remaining non-ignored untracked root paths with the target branch tree; copy every differing collision to the dated snapshot while preserving its original relative path.
- [ ] Hash collision originals and copies and require exact equality.
- [ ] Complete `disposition.csv` for every non-ignored untracked path; fail the migration if any row is `unknown` or lacks a target/reason.
- [ ] Commit the inventory utility and approved design/plan on the Microsoft branch; do not include local manifests or SEC/PSE data.

### Task 3: Preserve Microsoft local captures and create the consolidated root branch

**Files:**
- Move locally: `.worktrees/msft-valuation/output/us-testing/**` to `archive/local-audit/us/msft/**`
- Create branch: `finsight/consolidated`

**Interfaces:**
- Consumes: reviewed Microsoft SHA and Task 2 empty-collision evidence.
- Produces: root checkout on `finsight/consolidated`, while `agent/msft-valuation` remains untouched and checked out in its linked worktree.

- [ ] Copy the five Microsoft untracked cache/result files into ignored local-audit storage and record original/target hashes.
- [ ] Move root local-data groups only to their explicit disposition targets, preserving relative names; never use a broad wildcard move.
- [ ] Re-run the checkout-collision scan and require zero remaining collisions.
- [ ] Create `finsight/consolidated` from the exact reviewed `agent/msft-valuation` SHA and check it out at the repository root.
- [ ] Verify the root branch/HEAD, linked Microsoft branch/HEAD, backup branch, and all three recovery paths.

### Task 4: Establish documentation and archive boundaries

**Files:**
- Create: `docs/README.md`
- Create: `archive/README.md`
- Create: `archive/reference/README.md`
- Modify: `.gitignore`
- Move: current root methodology/product/business documents to the destinations in the approved design.
- Move: `prototype-static/` to `archive/reference/legacy-code/prototype-static/`.

**Interfaces:**
- Produces: stable documentation identifiers and granular ignored archive subtrees.

- [ ] Add only these archive ignore scopes: `/archive/local-data/**`, `/archive/local-audit/**`, `/archive/local-cache/**`, `/archive/generated-reports/**`, and `/archive/root-snapshot/**`; keep archive README/reference paths trackable.
- [ ] Use `git mv` for tracked files and explicit moves for approved untracked current documents.
- [ ] Add documentation index entries with purpose, audience, current/superseded state, and stable relative link.
- [ ] Add archive recovery instructions and a warning that archived source/audit material is not a deployable asset.
- [ ] Mark the historical Microsoft `withheld` report as superseded by the current `review_required` controlled-beta artifact.
- [ ] Run a link/path scan and `git diff --check`; fix every broken moved-file reference.
- [ ] Commit the documentation/archive boundary as one reviewable commit.

### Task 5: Classify SEC fixtures and harden production build contexts

**Files:**
- Modify: `backend/.dockerignore`
- Modify as evidence dictates: `backend/tests/fixtures/us/**`
- Create: `backend/tests/fixtures/us/README.md`

**Interfaces:**
- Produces: hermetic reduced fixtures for core tests and gated local full-capture replays.

- [ ] Enumerate each tracked Apple Companyfacts/submissions fixture and Microsoft private capture with source, byte size, retained fields, and test consumer.
- [ ] Add a test that fails if a core fixture is marked raw/full or if core tests reference `archive/local-*`.
- [ ] Move only confirmed full/raw captures to ignored local-audit storage; keep reviewed reduced/synthetic fixtures required by clean-clone tests.
- [ ] Add `tests/`, private captures, local archives, caches, and generated reports to the backend production Docker exclusion rules without excluding runtime source.
- [ ] Run U.S. fixture/core tests with archive paths temporarily unavailable; expect pass.
- [ ] Run the gated local replay when captures exist; report skip, not failure, when absent.
- [ ] Commit the fixture and build-context policy.

### Task 6: Migrate references and correct current documentation state

**Files:**
- Modify: `README.md`
- Modify: `SYSTEM_ARCHITECTURE.md`
- Modify: `pdf-parser-script/README.md`
- Modify: `pdf-parser-script/VALUATION_INPUT_COVERAGE.md`
- Modify: `scripts/*.py` only where old document/output paths are referenced.
- Modify: generated artifact methodology identifiers only through their generators.

**Interfaces:**
- Produces: reproducible commands and stable methodology references after the move.

- [ ] Add a reference test/search list for every old root filename and old prototype path.
- [ ] Update current docs so Microsoft consistently reads `review_required`, while historical reports retain explicit superseded context.
- [ ] Replace fragile filename references with stable `docs/...` paths or document IDs.
- [ ] Update README reproduction commands for Apple, Microsoft, BDO, parser tests, frontend tests, and the controlled-beta app.
- [ ] Regenerate affected artifacts through scripts; do not hand-edit generated valuations.
- [ ] Run the reference scan, Markdown checks where available, and `git diff --check`.
- [ ] Commit the path/reference migration.

### Task 7: Enforce the BDO public/private artifact boundary

**Files:**
- Modify: `scripts/build_bdo_valuation_pipeline.py`
- Modify: `frontend/src/research/generated/bdo-valuation.js`
- Remove from tracked/public placement after preservation: `output/fs-testing/bdo/valuation-result.json`
- Remove from public placement after preservation: `frontend/public/data/bdo-filing-pipeline.json`
- Remove from public placement after preservation: `frontend/public/data/archetype-testing.json`
- Create: `backend/tests/test_public_artifact_contract.py`

**Interfaces:**
- Produces: `build_public_bdo_artifact(private_result: Mapping[str, Any]) -> dict[str, Any]`.
- Public allowlist: company/ticker, valuation and filing periods, subsector/archetype, model names, derived scenario values/range, approved aggregate assumptions, confidence/publication state, warnings, plain-language drivers, methodology/source attribution links.
- Public denylist: raw statement labels/text, reported statement amounts/tables, local file paths, source maps/hashes, private normalized inputs, complete forecast schedules, parser evidence.

- [ ] Write negative contract tests using sentinel raw labels, large reported amounts, local paths, source maps, and schedules; verify the current artifact fails.
- [ ] Add the minimal serializer/allowlist and generate the reduced browser module from the private audit result.
- [ ] Preserve the full BDO result and raw frontend JSON in ignored `archive/local-audit/pse/bdo/` with hashes before removing them from tracked/public locations.
- [ ] Update the frontend consumer only if the reduced schema requires it; retain current values, ranges, warnings, and provisional label.
- [ ] Run the contract test and BDO/backend/frontend focused tests; expect pass.
- [ ] Scan `frontend/src`, `frontend/public`, and generated browser modules for all denylisted sentinels.
- [ ] Commit the public/private boundary fix.

### Task 8: Lock controlled-beta publication behavior with golden tests

**Files:**
- Modify or create: `backend/tests/test_us_valuation.py`
- Modify or create: `frontend/src/research/pages/ValuationLab.test.tsx`
- Modify only if required for testability: `frontend/src/research/pages/ValuationLab.tsx`

**Interfaces:**
- Produces: explicit assertions for `pass`, `review_required`, and `withheld` on the controlled-beta surface.

- [ ] Add backend tests showing Apple/Microsoft/BDO review results retain values plus warnings, and withheld results serialize a null value.
- [ ] Add UI tests showing `review_required` renders “Preliminary valuation - requires data review” and `withheld` renders a reason without a value.
- [ ] Add a regression assertion that the migration does not introduce `publicly_publishable` semantics or change equations/assumptions.
- [ ] Run focused backend and frontend tests; expect pass.
- [ ] Commit the publication-semantics guardrails.

### Task 9: Rebuild and verify all valuation paths

**Files:**
- Archive locally: existing `frontend/dist/**` to `archive/local-cache/frontend/dist-pre-consolidation/**`.
- Regenerate: Apple, Microsoft, BDO private/public artifacts through existing scripts.

**Interfaces:**
- Consumes: consolidated source and local BDO/SEC evidence when present.
- Produces: verified backend results and a newly built public frontend.

- [ ] Run backend unit, Apple, Microsoft, BDO/PSE, parser, and public-contract tests.
- [ ] Run Python compilation for `backend`, `pdf-parser-script`, and `scripts`.
- [ ] Run frontend unit tests, type checks/lint if configured, then the production build.
- [ ] Run deterministic Apple and Microsoft replays twice and compare canonicalized hashes.
- [ ] Run BDO replay from its archived local input path and compare approved derived golden outputs.
- [ ] Run clean-clone-equivalent core tests with ignored archive material unavailable.
- [ ] Scan source and `frontend/dist` for raw BDO sentinels, private/local paths, archive links, secrets, oversized tracked files, and source documents.
- [ ] Verify the deploy context cannot serve repository-level archive content.

### Task 10: Final integrity review and handoff

**Files:**
- Update: disposition/inventory manifests in ignored root snapshot.
- Update: `docs/README.md` and `archive/README.md` only if final paths differ from the approved map.

**Interfaces:**
- Produces: a reviewable local consolidated branch and a complete organization report.

- [ ] Re-hash all moved local files and compare with original manifests; require no missing paths.
- [ ] Run `git status --short`, `git diff --check`, tracked-file/private-data scans, old-path scans, and both-worktree status checks.
- [ ] Confirm each non-ignored untracked source path has one disposition target and each moved current path is referenced from `docs/README.md` or `archive/README.md`.
- [ ] Request an independent read-only review of structure, public-data safety, rollback completeness, and current product coherence.
- [ ] Address every Critical/Important finding and rerun Task 9 plus integrity checks.
- [ ] Commit final organization fixes locally; do not push.
- [ ] Report the canonical branch, organized layout, archived groups, preserved recovery points, test evidence, public-safety result, and any non-blocking limitations.

## Self-Review Record

- Spec coverage: Tasks 1-10 cover preservation, disposition, branch/worktree constraints, docs/archive layout, fixture policy, public BDO reduction, controlled-beta semantics, all requested verification, rollback, and independent review.
- Placeholder scan: no deferred implementation placeholders or unspecified test steps remain.
- Interface consistency: inventory manifests feed preservation/disposition; reduced BDO artifact feeds frontend/contract tests; no task depends on ignored archives for core tests.
- Scope: no slider implementation, new company, valuation-method change, push, merge, deployment, or legal conclusion is included.
