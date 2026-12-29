"""Tests for the standalone repo guards in scripts/.

The guards themselves (check_no_secrets.py / check_large_files.py) run in
CI over the whole tracked tree; here they are exercised on synthetic tmp
fixtures so detection, redaction, and the legacy allowlist are pinned
without depending on whatever the tree happens to contain today.
(The scan over the real tree is intentionally NOT re-asserted here —
test_no_secrets.py already covers vendor tokens repo-wide in-suite.)
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import check_large_files  # noqa: E402
import check_no_secrets  # noqa: E402


def _run_script(name, *args):
    script = Path(__file__).resolve().parents[1] / "scripts" / name
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True, text=True, timeout=60,
    )


def test_secret_scan_detects_and_redacts(tmp_path):
    fake = "sk-" + "Ab1" * 12  # well-formed shape, invented value
    (tmp_path / "leak.py").write_text(f'token = "{fake}"\n')
    proc = _run_script("check_no_secrets.py", str(tmp_path))
    assert proc.returncode == 1
    assert "openai-style-key" in proc.stdout
    assert fake not in proc.stdout  # matched text is never printed
    assert fake not in proc.stderr


def test_secret_scan_detects_complete_pem_block(tmp_path):
    body = "\n".join(["A" * 64, "B" * 64, "C" * 64, "D" * 40])
    fake_pem = f"-----BEGIN PRIVATE KEY-----\n{body}\n-----END PRIVATE KEY-----\n"
    (tmp_path / "key.txt").write_text(fake_pem)
    report, scanned, _ = check_no_secrets.scan_files(
        [tmp_path / "key.txt"], root=tmp_path)
    assert scanned == 1
    assert any("complete-pem-private-key-block" in line for line in report)
    assert "AAAA" not in " ".join(report)  # report carries no key material


def test_secret_scan_ignores_constructed_and_placeholder_pem(tmp_path):
    # Runtime-constructed keys and doc placeholders are not committed secrets.
    (tmp_path / "fixture.py").write_text(
        'pem = "-----BEGIN PRIVATE KEY-----\\n" + body + "\\n-----END PRIVATE KEY-----\\n"\n'
        "doc = \"KALSHI_PRIVATE_KEY='-----BEGIN PRIVATE KEY-----...'\"\n"
    )
    report, scanned, _ = check_no_secrets.scan_files(
        [tmp_path / "fixture.py"], root=tmp_path)
    assert scanned == 1
    assert report == []


def test_secret_scan_clean_tree_passes(tmp_path):
    (tmp_path / "clean.py").write_text("x = 1\n# KALSHI_PRIVATE_KEY from env only\n")
    proc = _run_script("check_no_secrets.py", str(tmp_path))
    assert proc.returncode == 0
    assert "0 hit(s)" in proc.stdout


def test_large_file_guard_flags_new_oversized_file(tmp_path):
    big = tmp_path / "new_dump.jsonl"
    big.write_bytes(b"x" * 11_000_000)
    offenders = check_large_files.find_large(
        [big], root=tmp_path, allowlist=set())
    assert offenders == [("new_dump.jsonl", 11_000_000)]


def test_large_file_guard_honours_legacy_allowlist(tmp_path):
    rel = "data/savehumanity.db"  # intentionally tracked, see .gitignore
    big = tmp_path / rel
    big.parent.mkdir(parents=True)
    big.write_bytes(b"x" * 11_000_000)
    assert check_large_files.find_large([big], root=tmp_path) == []
    # ...but the same bytes under a new name are still an offender.
    other = tmp_path / "data" / "copy.db"
    other.write_bytes(b"x" * 11_000_000)
    assert check_large_files.find_large([other], root=tmp_path) == [
        ("data/copy.db", 11_000_000)]


def test_env_example_contains_no_real_values():
    """The committed template must stay placeholder-only (SECURITY.md)."""
    example = (check_no_secrets.ROOT / ".env.example").read_text()
    for line in example.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        value = line.split("=", 1)[1].strip()
        assert value in ("", '""', "''") or value.startswith("<"), (
            f".env.example must not carry a real value: {line.split('=')[0]}=")
    report, _, _ = check_no_secrets.scan_files(
        [check_no_secrets.ROOT / ".env.example"])
    assert report == []
