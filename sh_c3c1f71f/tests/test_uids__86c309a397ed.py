from sh_c3c1f71f import uids


def test_unique_name_format():
    name = uids.unique_name("Some Report Title 2026!!", ".md", kind="report")
    slug, h = uids.parse_uid_name(name)
    assert name == "some-report-title-2026__" + h + ".md"
    assert len(h) == 12 and int(h, 16) >= 0


def test_deterministic_and_collision_resistant():
    a = uids.unique_name("alpha", ".json", kind="k1")
    b = uids.unique_name("alpha", ".json", kind="k1")
    c = uids.unique_name("alpha", ".json", kind="k2")
    d = uids.unique_name("beta", ".json", kind="k1")
    assert a == b          # deterministic
    assert a != c and a != d  # kind and slug change the uid


def test_windows_safety_rules():
    for bad in ("CON.json", "report.md ", "a/b.md", 'a"b.md',
                "report." + "x" * 90):
        try:
            uids.check_windows_safe(bad)
            raise AssertionError(f"accepted {bad!r}")
        except ValueError:
            pass
    assert uids.check_windows_safe("normal-name__0123456789ab.json")


def test_reserved_exact_names_excluded():
    assert "__init__.py" in uids.RESERVED_EXACT
    assert uids.parse_uid_name("__init__.py") is None


def test_verify_tree_finds_unhashed(tmp_path):
    ok, report = uids.verify_tree("sh_c3c1f71f")
    assert ok, report["violations"]
    (tmp_path / "rogue.py").write_text("x = 1\n")
    ok2, rep2 = uids.verify_tree(tmp_path)
    assert not ok2 and any("rogue" in v for v in rep2["violations"])
