# ROI artifact directory

`checkpoint.json` is the **current-results pointer**. Its `outputs`, `sources`, `positions`, `hashes`, `verification`, and `counts` fields identify the canonical root report and machine-readable artifacts.

The other content-addressed `roi_*` files are retained generator-draft checkpoints and snapshots. They preserve the development/audit history; they are not additional research runs and must not be summed or used as the current leaderboard. No collection, replay, order, or demo-trade run was performed by this ROI generator.

Regenerate the current artifacts offline from the repository root:

```bash
python -m savehumanity.roi_report
```

The generator reads the existing Strategy Lab run JSON and, when referenced by its checkpoint, the existing position-audit JSONL. It does not fetch data or place orders.
