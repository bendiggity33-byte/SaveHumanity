"""HTTP-check every github.com link in SUPREME_MASTER_RESEARCH_LINKS.md.

Exit code 0 only when every GitHub link returns 200. Non-GitHub links are skipped
here because the sandbox only reaches GitHub, npm and PyPI.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "SUPREME_MASTER_RESEARCH_LINKS.md"


def status(url: str) -> str:
    r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "-m", "20", "-L", url],
                       capture_output=True, text=True)
    return r.stdout.strip() or "ERR"


def main() -> int:
    urls = sorted(set(re.findall(r"https://github\.com/[^\s)|`]+", DOC.read_text(encoding="utf-8"))))
    bad = []
    for u in urls:
        s = status(u)
        if s != "200":
            bad.append((s, u))
    print(f"checked {len(urls)} github links; failures: {len(bad)}")
    for s, u in bad:
        print(f"  {s} {u}")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
