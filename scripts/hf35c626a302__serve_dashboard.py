#!/usr/bin/env python3
"""Serve the dashboard locally (and in the sandbox preview).

Binds 0.0.0.0 so the sandbox preview proxy can reach it. Serves docs/.
Rebuilds docs/index.html on each start so the preview is current.
"""
from __future__ import annotations

import functools
import http.server
import os
import socketserver
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

DOCS = ROOT / "docs"


def main() -> int:
    port = int(os.environ.get("PORT", "8080"))
    if not (DOCS / "index.html").exists():
        from hd7f59291f03__dashboard_data import build

        build()
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(DOCS))
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("0.0.0.0", port), handler) as httpd:
        print(f"Dashboard on http://0.0.0.0:{port} (serving {DOCS})", flush=True)
        httpd.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
