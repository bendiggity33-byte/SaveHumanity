"""Verify links in the master research-links document.

- Local repo-relative links (blob/tree paths on this branch) are checked
  against the working tree.
- Remote URLs: only github.com hosts are probed from the sandbox (egress
  allowlist); everything else is reported UNVERIFIED-NETWORK with the
  retrieval evidence recorded at authoring time. Never fabricates a 200.
"""
from __future__ import annotations

import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "sh_3c53ee4a"


def main() -> int:
    doc = ROOT / "SUPREME_MASTER_RESEARCH_LINKS_3c53ee4a.md"
    text = doc.read_text(encoding="utf-8")
    urls = sorted(set(re.findall(r"https://[^\s)\"']+", text)))
    bad = 0
    for u in urls:
        if "github.com/bendiggity33-byte/SaveHumanity" in u:
            # map .../tree/<owner-branch-with-slash>/<path>: drop first two
            # segments after /tree/ or /blob/ (e.g. arena/3c53ee4a-savehumanity)
            m = re.search(r"/(?:tree|blob)/(.+)$", u)
            rel = ""
            if m:
                parts = m.group(1).split("/")
                rel = "/".join(parts[2:]) if len(parts) > 2 else ""
            exists = (ROOT / rel).exists() if rel else "root"
            print(f"{'OK ' if exists else 'MISS'} {u} -> {rel}")
            if exists is False:
                bad += 1
        elif "github.com" in u:
            try:
                req = urllib.request.Request(u, method="HEAD", headers={"User-Agent": "link-check"})
                with urllib.request.urlopen(req, timeout=10) as r:
                    print(f"OK  {r.status} {u}")
            except Exception as e:
                print(f"FAIL {u} ({e})"); bad += 1
        else:
            print(f"UNVERIFIED-NETWORK (sandbox egress) {u}")
    print(f"checked {len(urls)} urls, local/github failures={bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
