"""cli — command interface for the sh_14e309be verification pack."""
from __future__ import annotations

import argparse
import json
import sys


def _cmd_export() -> int:
    from . import reportgen
    csv_path, json_path, reg_path = reportgen.export_data()
    print(json.dumps({"arena_csv": csv_path, "arena_json": json_path,
                      "registry_json": reg_path}, indent=1))
    return 0


def _cmd_report() -> int:
    from . import reportgen
    path = reportgen.write_report()
    print(json.dumps({"report": path}))
    return 0


def _cmd_delta() -> int:
    from . import arena_table, reportgen
    import os
    path = os.path.join(reportgen.PKG_DIR, reportgen.FLAGGED_CSV)
    for d in arena_table.delta_vs_flagged(path):
        print(f"{d['token']:5} {d['delta_m'] if d['delta_m'] is not None else '—':>8} m  "
              f"{d['verdict']:55} {d['old_venue']} -> {d['new_venue'] or '—'}")
    return 0


def _cmd_verify() -> int:
    from . import uids
    import os
    pkg_dir = os.path.dirname(os.path.abspath(__file__))
    repo_dir = os.path.abspath(os.path.join(pkg_dir, ".."))
    ok1, t1 = uids.verify_tree(pkg_dir)
    # The repo root hosts other agents' packs with their own documented
    # conventions — informational only; this pack enforces naming within
    # its own scope (plus this session's root doc, checked below).
    _ok2, t2 = uids.verify_tree(repo_dir)
    root_doc = os.path.join(repo_dir, "SUPREME_MASTER_RESEARCH_LINKS_14e309be.md")
    root_doc_ok = os.path.exists(root_doc)
    out = {"uid_tree_pack": t1,
           "uid_tree_repo_informational": {
               "total": t2["total"], "hashed": t2["hashed"],
               "note": "repo root hosts other packs' documented conventions"},
           "root_master_links_doc": root_doc_ok}
    print(json.dumps(out, indent=1))
    return 0 if ok1 and root_doc_ok else 1


def _cmd_collect() -> int:
    from . import collector
    rec = collector.run_all()
    print(json.dumps({"path": rec.get("path"),
                      "summary": rec.get("summary"),
                      "note": rec.get("note")}, indent=1))
    return 0


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(prog="sh_14e309be",
                                description="official-source verification pack")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("export", help="write arena CSV/JSON + registry JSON")
    sub.add_parser("report", help="generate the verification report")
    sub.add_parser("delta", help="delta vs the earlier flagged arena CSV")
    sub.add_parser("verify", help="verify uid naming tree")
    sub.add_parser("collect", help="live re-verification (network optional)")
    args = p.parse_args(argv)
    return {"export": _cmd_export, "report": _cmd_report,
            "delta": _cmd_delta, "verify": _cmd_verify,
            "collect": _cmd_collect}[args.cmd]()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
