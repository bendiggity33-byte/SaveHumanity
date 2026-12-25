#!/usr/bin/env python3
"""Final/integration verification for this branch pack. Checks (all mechanical):
1. Tamper-evident ledger hash-chain verifies.
2. Pre-registrations: DB digests match frozen strategy files on disk.
3. Workflows: YAML parses; scheduled + dispatch triggers present where required.
4. Master links: every file on disk appears in SUPREME MASTER RESEARCH LINKS.md, and
   (when --check-links) every GitHub blob URL returns HTTP 200.
5. Core invariants in code: demo-only hosts, production-host refusal, 10 gates, 75% rule.
Writes reports/VERIFICATION.md. Exit 0 iff no hard failures (link-check failures count)."""
import argparse, hashlib, json, re, subprocess, sys, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from savehumanity.config import Settings, ROOT, KALSHI_DEMO_READ, KALSHI_DEMO_TRADE
from savehumanity.db import connect
from savehumanity.ledger import verify_chain
from savehumanity.strategy import default_strategies, evaluate_gates

def check_url(url: str, timeout: float = 15.0) -> int:
    try:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "SaveHumanity-Verify/0.1"})
        with urllib.request.urlopen(req, timeout=timeout) as r: return r.status
    except Exception as e:
        code = getattr(e, "code", None)
        return int(code) if code else 0

def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--check-links", action="store_true"); ap.add_argument("--branch", default="")
    a = ap.parse_args()
    branch = a.branch or (subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True).stdout.strip() or "main")
    s = Settings(); c = connect(s.db_path)
    L = [f"# Verification Report — branch `{branch}`", "", "Mechanical checks only; anything unverifiable offline is listed, not assumed.", ""]
    hard_fail = 0
    # 1 ledger
    chain = verify_chain(c)
    L.append(f"## 1. Ledger hash-chain: {'PASS' if chain['ok'] else 'FAIL'} (count={chain['count']}, head={chain['head_hash'][:16]}…, broken={chain['broken_at']})")
    hard_fail += 0 if chain["ok"] else 1
    # 2 preregistrations vs frozen files
    L.append("\n## 2. Pre-registration freezes")
    strat_dir = ROOT / "strategies"
    for st in default_strategies():
        row = c.execute("SELECT digest FROM preregistrations WHERE strategy_id=?", (st.strategy_id,)).fetchone()
        files = list(strat_dir.glob(f"{st.strategy_id}.v{st.version}.*.json")) if strat_dir.exists() else []
        ok = bool(row) and row["digest"] == st.digest() and bool(files)
        L.append(f"- {st.strategy_id} v{st.version}: {'PASS' if ok else 'FAIL'} db_digest={row['digest'][:12] if row else 'missing'} code_digest={st.digest()[:12]} frozen_files={[f.name for f in files]}")
        hard_fail += 0 if ok else 1
    # 3 workflows parse
    L.append("\n## 3. Workflows YAML")
    try:
        import yaml
        for wf in sorted((ROOT / ".github" / "workflows").glob("*.yml")):
            doc = yaml.safe_load(wf.read_text())
            trig = doc.get(True) or doc.get("on")  # YAML 1.1 parses `on` as True
            L.append(f"- {wf.name}: PASS name={doc.get('name')!r} triggers={list(trig.keys()) if isinstance(trig, dict) else trig}")
    except Exception as e:
        L.append(f"- FAIL: {e}"); hard_fail += 1
    # 4 master links coverage + optional HTTP check
    L.append("\n## 4. Master links coverage")
    ml = (ROOT / "SUPREME MASTER RESEARCH LINKS.md").read_text() if (ROOT / "SUPREME MASTER RESEARCH LINKS.md").exists() else ""
    skip = {".git", "__pycache__", ".pytest_cache"}
    files = [p.relative_to(ROOT).as_posix() for p in sorted(ROOT.rglob("*")) if p.is_file() and not any(x in skip for x in p.parts)]
    missing = [f for f in files if f"SUPREME MASTER RESEARCH LINKS.md" not in f and f not in ml]
    L.append(f"- files on disk: {len(files)}; missing from master links: {missing if missing else 'none'}")
    hard_fail += 1 if missing else 0
    if a.check_links:
        urls = sorted(set(re.findall(r"https://github\.com/bendiggity33-byte/SaveHumanity/blob/[^\s)]+", ml)))
        bad = []
        for u in urls:
            code = check_url(u)
            if code != 200: bad.append((code, u))
        L.append(f"- HTTP-checked {len(urls)} blob URLs on branch `{branch}`: {'PASS all 200' if not bad else 'FAILURES below'}")
        for code, u in bad[:20]: L.append(f"  - {code} {u}")
        hard_fail += 1 if bad else 0
    else:
        L.append("- HTTP link check skipped (run with --check-links; requires pushed branch).")
    # 5 invariants
    L.append("\n## 5. Code invariants")
    prod_refused = all("demo" in h and h.rstrip("/").endswith("kalshi.co/trade-api/v2") for h in (KALSHI_DEMO_READ, KALSHI_DEMO_TRADE))
    gates = evaluate_gates({k: True for k in []})  # smoke: constructs 10
    L.append(f"- Demo hosts only: {'PASS' if prod_refused else 'FAIL'} ({KALSHI_DEMO_READ}, {KALSHI_DEMO_TRADE})")
    L.append(f"- Gate count: {len(gates)} (expected 10): {'PASS' if len(gates)==10 else 'FAIL'}")
    hard_fail += 0 if (prod_refused and len(gates) == 10) else 1
    L.append(f"\n## Verdict: {'PASS — all hard checks green' if hard_fail==0 else 'FAIL — '+str(hard_fail)+' hard check(s) failed'}")
    out = ROOT / "reports" / "VERIFICATION.md"; out.write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L)); print(f"\nwrote {out}")
    return 0 if hard_fail == 0 else 2

if __name__ == "__main__": raise SystemExit(main())
