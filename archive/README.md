# FinSight Archive

The archive preserves material that is useful for audit, recovery, or history
but is not part of the normal runtime workspace.

## Tracked reference material

- `reference/historical-docs/` — superseded frameworks and development reports.
- `reference/legacy-code/` — inactive prototypes, UI experiments, and utilities.
- `design-reference/` — inactive mockups and visual design references.

These folders may be committed because they contain reference material rather
than private filing inputs. See [`reference/README.md`](reference/README.md).

## Local-only material

The following folders are intentionally ignored by Git:

- `local-data/` — source filings, spreadsheets, and company reference data.
- `local-audit/` — parser evidence, SEC caches, and private valuation results.
- `local-cache/` — rebuildable output and workstation caches.
- `generated-reports/` — locally generated PDFs and validation exports.
- `root-snapshot/` — pre-consolidation manifests, patches, and collision copies.

Local-only material must never be copied into `frontend/public`, generated
browser modules, Docker production images, or other deployable paths. Recovery
uses the dated hash manifests under `root-snapshot/`, the local backup branch,
and the preserved Microsoft worktree.

The active source of truth remains the repository root plus [`../docs/`](../docs/).
