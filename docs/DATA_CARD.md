# Data card

## Current data

`apps/api/db.py` seeds five fictional job listings for local demonstration and tests. Client names,
budgets, skills, risk scores, fit scores, and recommendations are synthetic and are not measurements
of real marketplace activity.

`data/portfolio.json` is intentionally empty by default. Users must add verified portfolio facts
before the proposal prompt can ground experience claims. No personal data is bundled.

The local database is created at `data/gigbid.db` (or `GIGBID_DB_PATH`) and is git-ignored.
There is no production dataset, live scrape, or hidden evaluation set in this workspace.

## Limitations

The demo job scores are fixed fixtures, not outputs from a model or retrieval system. They must not be
reported as accuracy or marketplace-performance results. Live marketplace data, user uploads, and
long-term memory are not implemented.
