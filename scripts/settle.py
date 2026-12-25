#!/usr/bin/env python3
"""Settle sealed-ledger trades from verified official finals; verify hash chain; print stamps."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from savehumanity.config import Settings
from savehumanity.db import connect
from savehumanity.pipeline import settle_trades
from savehumanity.ledger import verify_chain

def main() -> int:
    s = Settings(); c = connect(s.db_path)
    res = settle_trades(c); chain = verify_chain(c)
    rows = c.execute("SELECT trade_id, settled_epoch, won, pnl_dollars, source FROM settlements ORDER BY settled_epoch DESC LIMIT 20").fetchall()
    print(json.dumps({"settled_now": res["settled"], "ledger_ok": chain["ok"], "ledger_count": chain["count"],
                      "head": chain["head_hash"][:16],
                      "latest_settlements": [dict(r) for r in rows]}, indent=2, default=str))
    return 0 if chain["ok"] else 2

if __name__ == "__main__": raise SystemExit(main())
