import os

from sh_dcdc714b import uids


def test_unique_name_deterministic_and_hashed():
    a = uids.unique_name("ws_client", ".py", kind="module")
    b = uids.unique_name("ws_client", ".py", kind="module")
    assert a == b == "ws_client__884d813446e0.py"
    assert uids.is_hashed_name(a)
    assert uids.check_windows_safe(a)


def test_salt_differs_from_other_sessions():
    import hashlib
    other = hashlib.sha256(
        b"arena-14e309be-savehumanity|module|ws_client").hexdigest()[:12]
    assert uids.compute_uid("module", "ws_client") != other


def test_underscore_slug_kept_verbatim():
    # pytest-importable module slugs must not be hyphenated.
    assert uids.unique_name("test_daemon", ".py",
                            kind="test").startswith("test_daemon__")


def test_windows_safety_rejections():
    for bad in ("CON", "aux.txt", "name.", "name ", "x" * 97 + ".py"):
        assert not uids.check_windows_safe(bad)


def test_verify_tree_ok_on_pack():
    pkg = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ok, report = uids.verify_tree(pkg)
    assert ok, report["violations"]
    assert report["hashed"] >= 8
