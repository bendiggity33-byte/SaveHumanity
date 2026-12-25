import os

from sh_14e309be import uids


def test_unique_name_deterministic_and_hashed():
    a = uids.unique_name("arena_table", ".py", kind="module")
    b = uids.unique_name("arena_table", ".py", kind="module")
    assert a == b == "arena_table__f39ee456191f.py"
    assert uids.is_hashed_name(a)
    assert uids.check_windows_safe(a)
    assert uids.is_hashed_name("test_uids__98e26ef3c53c.py")


def test_salt_differs_from_other_sessions():
    # The same slug under a different salt must produce a different uid.
    import hashlib
    other = hashlib.sha256(
        b"arena-c3c1f71f-savehumanity|module|arena-table").hexdigest()[:12]
    assert uids.compute_uid("module", "arena-table") != other


def test_windows_safety_rejections():
    for bad in ("CON", "aux.txt", "name.", "name ", "x" * 97 + ".py"):
        assert not uids.check_windows_safe(bad)


def test_verify_tree_ok_on_pack():
    pkg = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ok, report = uids.verify_tree(pkg)
    assert ok, report["violations"]
    assert report["hashed"] >= 11
