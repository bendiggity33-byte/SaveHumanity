"""Rebuild SUPREME MASTER RESEARCH LINKS.md: a working GitHub blob link to
every tracked file, regenerated from `git ls-files` so it can never drift.
Links point at the default branch (main) - workflow/cron surfaces activate
on merge to main. Also emits the file registry with SH2 unique IDs.
"""
import hashlib
import os
import subprocess

REPO = "bendiggity33-byte/SaveHumanity"
BRANCH = os.environ.get("MASTER_LINKS_BRANCH", "main")


def main():
    root = os.getcwd()
    files = subprocess.run(["git", "ls-files"], capture_output=True, text=True, cwd=root).stdout.splitlines()
    lines = ["# SUPREME MASTER RESEARCH LINKS", "",
             f"Central index for **{REPO}**. Regenerate with "
             "`python3 src/build_master_links_sh2e4f6035fede8a426.py` (from repo root). "
             f"Links target branch `{BRANCH}`.", "",
             "Platform-mandated canonical names (README.md, docs/index.html, .github/workflows/*.yml) "
             "are exempt from SH2 hashed naming; every other file carries a unique "
             "`_sh2<sha256-16>` identifier (Windows-safe, see core_naming module).", ""]
    for f in sorted(files):
        h = hashlib.sha256(f.encode()).hexdigest()[:12]
        lines.append(f"- [{f} `…{h}`](https://github.com/{REPO}/blob/{BRANCH}/{f})")
    lines += ["", "## Key surfaces", "",
              "- Dashboard (GitHub Pages): https://bendiggity33-byte.github.io/SaveHumanity/ (requires Pages enabled in repo settings; flagged in LIMITATIONS log)",
              "- Workflows: https://github.com/bendiggity33-byte/SaveHumanity/actions",
              "- Issues / coordination board: https://github.com/bendiggity33-byte/SaveHumanity/issues",
              "- Latest trade analysis: see `reports/` in the tree above", ""]
    out = os.path.join(root, "SUPREME_MASTER_RESEARCH_LINKS.md")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"wrote {out} with {len(files)} links")


if __name__ == "__main__":
    main()
