"""Windows-safe, content-hash filenames + manifest."""
import re
from pathlib import Path

import pytest

from sh_arena8804f45e.naming import (hash_name, slugify, is_windows_safe, write_hashed,
                                 build_manifest, content_hash)


def test_hash_name_shape_and_stability():
    n1 = hash_name("Trade Analysis 2026-12-25", b"abc", "md")
    n2 = hash_name("Trade Analysis 2026-12-25", b"abc", "md")
    n3 = hash_name("Trade Analysis 2026-12-25", b"abd", "md")
    assert n1 == n2 and n1 != n3
    assert re.fullmatch(r"h[0-9a-f]{16}__[a-z0-9_-]+\.md", n1)
    assert n1.endswith("__trade-analysis-2026-12-25.md")


def test_slugify_ascii_only():
    assert slugify("Café — Naïve/Test") == "cafe-naive-test"
    assert slugify("") == "file"
    assert len(slugify("x" * 200)) <= 60


@pytest.mark.parametrize("name,ok", [
    ("h0123456789abcdef__good-name.md", True),
    ("CON.md", False),
    ("lpt1.txt", False),
    ("bad:name.md", False),
    ("trailing .md ", False),
    ("a" * 201 + ".md", False),
])
def test_windows_safety(name, ok):
    assert is_windows_safe(name) is ok


def test_write_hashed_and_prune(tmp_path):
    p1 = write_hashed(tmp_path, "report", b"v1", "md")
    p2 = write_hashed(tmp_path, "report", b"v2", "md")
    assert p1 != p2 and not p1.exists() and p2.exists()
    assert p2.read_bytes() == b"v2"


def test_write_hashed_refuses_bad_ext(tmp_path):
    with pytest.raises(ValueError):
        write_hashed(tmp_path, "x", b"y", "tar/../gz")


def test_manifest_lists_files_with_hashes(tmp_path):
    """The manifest is scoped to this session's files (LIMITATIONS §12)."""
    (tmp_path / "sh_arena8804f45e").mkdir()
    (tmp_path / "sh_arena8804f45e" / "a.py").write_text("hello")
    (tmp_path / "savehumanity").mkdir()
    (tmp_path / "savehumanity" / "other.py").write_text("another session")
    write_hashed(tmp_path / "reports", "state-2026-12-25", b"content", "json")
    m = build_manifest(tmp_path)
    assert "| File | sha256 | Hash-named? | Windows-safe? |" in m
    assert "sh_arena8804f45e/a.py" in m and "h" in m
    # a hash-named session artefact is listed; another session's file never is
    assert "reports/h" in m
    assert "savehumanity/other.py" not in m
    assert content_hash(b"hello")[:16] in m
