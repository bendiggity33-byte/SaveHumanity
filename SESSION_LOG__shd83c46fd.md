# Session log — arena/d83c46fd-savehumanity (2026-12-29)

Branch `arena/d83c46fd-savehumanity` from `86d0ff8` (main). Scope: repository
review + the repairs it turned up. No strategy/threshold was changed, no order
path was exercised, no secrets were read or written.

## Security check first (the user's stated concern)

Verified **no credential is committed** — this was checked, not assumed:

- `git ls-files | grep -iE "\.(pem|key|env)$"` → no private key / `.env` blobs.
  `.gitignore` already excludes `.env`, `.env.*`, `*.pem`, `*.key`,
  `kalshi_private_key*`, `kalshi-private-key*`.
- Value-shaped grep for `api_key|secret|token|password = "<12+ chars>"` across
  `.py/.json/.yml/.md` (excluding `os.environ`/`getenv`/placeholder hits) →
  **zero matches**. The only `BEGIN PRIVATE KEY` hits are PEM *framing* in
  docs/runbooks and in the key-normalizing code that parses them.
- Credentials are env-injected in Actions only (`KALSHI_KEY_ID`,
  `KALSHI_PRIVATE_KEY`), and `data/kalshi4_726d6842__payload.json`
  shows the honest offline state: `authenticated: false, "…not set in this
  environment… No order attempted."`
- The client is demo-only by construction: exact-hostname allowlist,
  `https`-only, no userinfo/query/fragment/port, revalidated on **every**
  request *and* at the order boundary, plus `_NoDemoRedirect` so a redirect
  cannot escape to a production host. `ALLOW_REAL_MONEY = False`.

Sandbox egress is restricted (Kalshi/ESPN unreachable; api.github.com 200), so
live auth was not re-proved here — that is a known limitation (L1/L2).

## Defects found and fixed

### 1. Committed ROI artifacts had drifted from the committed DB (CI was red)

`tests/test_roi_rank__sh6cae3694.py::CommittedDatabaseInvariants` failed 2 of
2. The artifacts were pinned to a 51-settled DB while `data/savehumanity.db` had
advanced to **63 settled / 16 games** (new resting trade id 27,
`KXNBAGAME-26DEC30PHIPHX-PHI`). Regenerated with the project's own documented
remedy (`python -m savehumanity.roi_rank__sh6cae3694`); `--check` now reports
`REPRODUCE OK`, payload sha256 `5e09d60b7dc324d2…`.

**This is why main was failing.** Three scheduled jobs were red on their *test*
step — "Refresh Official Data & Rebuild" (6 consecutive failures),
"SH2 24-7 Tracking & Demo Trading Cycle", "SaveHumanity canonical cycle".
Proved by `git stash`-ing the fix: `unittest discover` on the stale artifacts →
`FAILED (failures=2)`; with the fix → `OK`.

### 2. The test gate on six scheduled workflows ran <10% of the suite

`python3 -m unittest discover -s tests` collects **171** tests; pytest collects
**1787** — because ~90% of this suite is pytest-style functions that `unittest`
silently never runs. A step named *"Tests (must pass before any trading path)"*
was a gate in name only. Converted to `python -m pytest tests -q` in:
`cycle.yml`, `daily-cycle__sh-0c5b9b16dc22f8a9.yml`, `daily-settle-and-pages.yml`,
`kalshi-auth-check__sh-cb187fa33d1eea4b.yml`,
`refresh_and_rebuild__sh73a88f6795f10d73.yml`, `sh8b3f2a9c_97594786_daily-research.yml`.

Four of those ran `setup-python` with **no dependency install at all**, so
`cryptography`/`pytest`/`requests` were absent — the auth-check step in
`kalshi-auth-check__sh-cb187fa33d1eea4b.yml` could not sign even when secrets
were present. Added `pip install -r requirements.txt` where it was missing.

Deliberately **not** touched: `pipeline-and-settle.yml`,
`sh00c4a6f4__price_archive.yml`, `sh8b3f2a9c_03609cb6_ci-tests.yml` — their
suites are stdlib-only `unittest.TestCase` by design (verified: they import
`unittest`, not `pytest`) and are scoped to isolated packages.

### 3. `ALLOW_REAL_MONEY` two-key gate — my first fix was WRONG; corrected

**Written up honestly because the review process caught it.** I initially read
`if ALLOW_REAL_MONEY and not self.allow_live_trading` as unreachable dead code
(flag is `False`, so the condition is constant `False`) and inverted it to fail
closed on the live opt-in. Merging latest main then broke
`tests/test_demo_safety_invariants__sh322a3fd6.py::test_place_order_two_key_gate_blocks_before_transport`
(PR #367, merged after my first commit), which **deliberately pins the original
condition as one half of a two-key design**: an order needs *both* the project
flag and the per-client opt-in. So it was not dead code — it was an
intentionally-unreachable-under-today's-policy interlock with no coverage for
the `ALLOW_REAL_MONEY = False` half.

Reconciled rather than reverted: the gate is now

    if bool(ALLOW_REAL_MONEY) != bool(self.allow_live_trading): raise ...

which preserves all four quadrants — the two PR #367 pins exactly
(`True/False` refuse, `True/True` allow), the normal demo path
(`False/False` allow, must not be blocked), **and** the previously-open
quadrant `False/True`, where a per-client opt-in could outrun a project policy
that forbids real money. Pinned by `tests/test_demo_only_guard__shd83c46fd.py`
(8 tests, all four quadrants + refusal-before-transport + gate reads the module
global so it stays monkeypatchable + mutated bases + key-material independence).

Still true from the original analysis: no exploit existed either way — the
exact-host demo allowlist and `_NoDemoRedirect` are the hard boundary and hold.

<details><summary>Superseded original write-up</summary>

### 3. `ALLOW_REAL_MONEY` guard was dead code and contradicted its own message

`savehumanity/kalshi_client.py:407` read
`if ALLOW_REAL_MONEY and not self.allow_live_trading: raise("real-money trading
is disabled by project policy")`. With `ALLOW_REAL_MONEY = False` the condition
is a constant `False` — unreachable. Worse, the only world where it *could* fire
is one where policy permits real money, in which case it refused **demo**
orders while claiming to enforce a policy that had just been turned off.
Replaced with the fail-closed reading:
`if not ALLOW_REAL_MONEY and self.allow_live_trading: raise(...)`.

No live exploit existed — the host allowlist is the real boundary and it holds —
but the README's "hard-disabled in code" claim was resting on a branch that
never executes. Pinned by `tests/test_demo_only_guard__shd83c46fd.py` (7 tests:
flag invariant, demo orders still proceed, live opt-in refused *before* the
transport sees a POST, mutated bases refused, refusal independent of key
material). Verified these tests **fail against the old guard** (2 failures) and
pass with the fix, so they are not decoration.

*(Void: that verification proved the tests matched my then-assumption, which was
itself wrong. PR #367's test is the counter-evidence. See the reconciled section
above.)*

</details>

### 4. Three latent `NameError`s in `src/`

`h7f5d7f159df__live_tracker.py`, `hd671d2fff09__simulator.py`,
`hd95c4a3833a__validation_gates.py` used `Optional[...]` while importing only
`Any`. `from __future__ import annotations` defers evaluation, so nothing
crashes today — but `typing.get_type_hints()` / `inspect.signature` would raise.
Added `Optional` to the imports; `pyflakes` now reports **no undefined names**
in `src/`, and `get_type_hints` resolves on both modules.

### 5. README's "Start here for ROI" link was dead

`README.md:65` and `:139` point at `reports/ROI_RANKING.md`, which is generated
by `savehumanity/roi_rank.py` (`DEFAULT_REPORT`) but was **never committed** — a
404 on GitHub. It is now tracked.

## Prevention

`scripts/regenerate_derived_artifacts.sh` regenerates *and* verifies all three
gates (`roi_rank__sh6cae3694 --check`, `roi_rank rank --check`,
`signal_roi --verify`). Wired into the two **scheduled** workflows that commit
`data/savehumanity.db`, placed so the DB and its derivatives always move in one
commit. In `4304657a…canonical_cycle` the regeneration is inside the
`with-db` branch of `overlay()` specifically because of the #182 text-only
fallback: if the DB is *not* being committed, the derived artifacts must not be
refreshed either, or the drift simply reappears.

Residual, not fixed here (owner decision): the bot commits carry `[skip ci]`,
so `ci.yml` — the only job that runs all 1787 tests on main — never runs on
exactly the pushes that mutate the DB. Removing that tag would close the loop.

## Verified state after changes

- `python -m pytest -o addopts="" -q` → **1777 passed, 1 skipped, 4 xfailed,
  5 xpassed**, exit 0 (was 2 failures).
- `python -m savehumanity.roi_rank__sh6cae3694 --check` → `REPRODUCE OK`.
- `python -m savehumanity.roi_rank rank --check` → `check OK`.
- `python -m savehumanity.signal_roi --verify` → `REPRODUCTION MATCH`.
- All 88 workflow files parse as YAML; the 3 intentionally-stdlib gates left as-is.
- `file_registry.json` rebuilt (2619 entries, 0 collisions) — required, since
  the registry currency test is scoped to `savehumanity/ src/ scripts/ tests/
  .github/ config/`, all of which this session edited.
- Frozen specs (`strategies_prereg/`, `SH-5B82E809-SETTLEMENT-REPLAY-v2.json`)
  untouched; the DB was only ever opened read-only by the generators.
