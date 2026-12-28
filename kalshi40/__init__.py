"""Kalshi 4.0 — offline-first research, simulation and strategy tournament.

Why a new package
-----------------
Sessions 1.0–3.0 accumulated several parallel implementations (`src/`,
`savehumanity/`, and various session folders).  Each one produced useful
pieces, but strategy comparison was impossible because every strategy was
evaluated on a *different* event set with a *different* cost model.  Kalshi
4.0 fixes exactly that:

* one **archive loader** over every committed price-time source,
* one **execution model** (executable bid/ask, Kalshi fee, optional slippage),
* one **event universe** so every strategy sees the *same* historical events,
* one **gate framework** (0–10 configurable validation gates) so gate-count
  ablations are comparable,
* one **persistent leaderboard** that never forgets a previous run,
* **out-of-sample** scoring as the headline number, in-sample as context.

Demo only
---------
Nothing here can place a real-money order.  The package is read-only research:
it consumes committed data and writes reports.  The live demo order path stays
in `savehumanity/` where the `ALLOW_REAL_MONEY = False` guard lives.

Everything is stdlib-only (numpy is *not* required) so the research engine
runs anywhere the repository runs.
"""
from __future__ import annotations

__version__ = "4.0.0"

#: Frozen reference to the session that created this package.
SESSION_ID = "arena/e666cf7e-savehumanity"
BRANCH = "arena/e666cf7e-savehumanity"

__all__ = ["__version__", "SESSION_ID", "BRANCH"]
