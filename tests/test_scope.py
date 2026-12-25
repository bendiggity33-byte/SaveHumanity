"""Ownership rules: this session's files are separable from the shared repo."""
from sh_arena8804f45e import scope


def test_package_and_artefacts_are_owned():
    assert scope.owned("sh_arena8804f45e/pipeline.py")
    assert scope.owned("data/sh-arena8804f45e-ledger.jsonl")
    assert scope.owned("docs/sh_arena8804f45e_LIMITATIONS.md")
    assert scope.owned("README_sh_arena8804f45e.md")
    assert scope.owned("MASTER_LINKS_sh_arena8804f45e.md")
    assert scope.owned("FILE_MANIFEST_sh_arena8804f45e.md")
    assert scope.owned(".github/workflows/demo-auth-check.yml")


def test_session_artefacts_are_owned_and_others_are_not():
    assert scope.owned("reports/h0123456789abcdef__trade-analysis-2026-12-25.md")
    assert scope.owned("reports/h0123456789abcdef__state-2026-12-25.json")
    # another session's report living in the same shared directory
    assert not scope.owned("reports/DAILY_SLATE.md")
    assert not scope.owned("reports/RANKINGS.md")


def test_content_ownership_for_shared_directories():
    # our tests import the package; another session's tests do not
    assert scope.owned("tests/test_scope.py")
    assert scope.owned("tests/test_no_secrets.py")
    assert scope.owned("tools/verify_links.py")
    assert not scope.owned("tests/test_system.py")
    assert not scope.owned("tools/freeze_prereg.py")


def test_other_sessions_packages_are_not_ours():
    for rel in ("savehumanity/pipeline.py", "src/app.py",
                "sh_030118ca/run.py", "sh_c3c1f71f/x.py",
                "README.md", "SUPREME_MASTER_RESEARCH_LINKS.md",
                "dashboard/index.html", ".github/workflows/pages.yml"):
        assert not scope.owned(rel), rel


HEADER = b"-----BEGIN " + b"PRIVATE KEY-----"          # built, never literal
FOOTER = b"-----END " + b"PRIVATE KEY-----"


def test_marker_helpers():
    prose = b"stored as PEM (" + HEADER + b" ...)"
    assert scope.has_key_marker("runbook.md", prose) is False
    assert scope.has_key_marker("test_signing.py", prose) is False
    real_key = HEADER + b"\n" + (b"A" * 64 + b"\n") * 3 + FOOTER + b"\n"
    assert scope.has_key_marker("whatever.txt", real_key) is True
