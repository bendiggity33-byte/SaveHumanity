# ROI bootstrap artifacts

`checkpoint.json` is the current simulation pointer. `preregistration.json` is the frozen configuration: 2,000 iterations, seed `20261228`, fixed source run/position hashes, and fixed grouping. The generator refuses a changed source hash or a non-paper execution policy.

Other content-addressed bootstrap files are retained development checkpoints, not additional simulations to sum. The current report is `ROI_BOOTSTRAP.md` at the repository root.

Reproduce offline from the repository root:

```bash
python -m savehumanity.roi_bootstrap
```

The simulation resamples existing settled paper-ledger rows. It does not collect new resolutions, create synthetic outcomes, replay strategies, read credentials, or place orders. Bootstrap intervals are conditional uncertainty diagnostics, not independent out-of-sample proof.
