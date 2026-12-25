import pytest
from savehumanity import db as dbmod
from savehumanity.ids import unique_filename, validate_windows_safe, build_registry
from savehumanity.ledger import append_entry, freeze_preregistration, publish_pick_hash, verify_chain


def test_unique_filename_windows_safe():
    name = unique_filename("My Report: Q1?", b"hello", "md")
    assert name.startswith("my-report-q1__sh-") or "__sh-" in name
    validate_windows_safe(name)  # no raise


@pytest.mark.parametrize("bad", ["CON.md", "bad:name.md", "trailingdot.", "NUL.txt", "a/b.md", "x?.txt"])
def test_windows_unsafe_rejected(bad):
    with pytest.raises(ValueError):
        validate_windows_safe(bad)


def test_unique_filename_content_addressed():
    assert unique_filename("r", b"a", "md") != unique_filename("r", b"b", "md")
    assert unique_filename("r", b"a", "md") == unique_filename("r", b"a", "md")


def test_registry_no_collisions(tmp_path):
    (tmp_path / "a.txt").write_text("one")
    (tmp_path / "b.txt").write_text("two")
    (tmp_path / "copy.txt").write_text("one")  # identical content -> duplicate, not collision
    reg = build_registry(tmp_path)
    assert reg["count"] == 3
    assert reg["collisions"] == []
    assert len(reg["identical_content_duplicates"]) == 1


def test_ledger_chain_and_tamper(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    append_entry(conn, "pick", {"a": 1})
    append_entry(conn, "pick", {"a": 2})
    assert verify_chain(conn)["ok"] is True
    conn.execute("UPDATE ledger SET payload='{\"a\": 999}' WHERE seq=1")
    conn.commit()
    v = verify_chain(conn)
    assert v["ok"] is False and v["first_bad_seq"] == 1


def test_preregistration_freeze_conflict(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    freeze_preregistration(conn, "S1", {"thresholds": {"ev": 0.03}})
    freeze_preregistration(conn, "S1", {"thresholds": {"ev": 0.03}})  # same spec ok
    with pytest.raises(ValueError):
        freeze_preregistration(conn, "S1", {"thresholds": {"ev": 0.05}})


def test_pick_hash_published_before_tip(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    out = publish_pick_hash(conn, {"ticker": "X", "side": "yes"})
    assert len(out["pick_sha256"]) == 64
    assert verify_chain(conn)["ok"] is True
