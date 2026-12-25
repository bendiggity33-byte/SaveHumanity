import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import core_ed25519_sh211d6fd41e36f43f2 as E
import core_naming_sh29aa02aff62bd028a as NAMING


class TestNaming(unittest.TestCase):
    def test_windows_safe(self):
        for slug in ["trade analysis report", "CON", "a/b:c*d?", "x" * 200]:
            self.assertTrue(NAMING.is_windows_safe(NAMING.unique_name(slug, "md")), slug)

    def test_unique_and_stable(self):
        a, b = NAMING.unique_name("foo", "json"), NAMING.unique_name("foo", "json")
        c = NAMING.unique_name("bar", "json")
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)
        self.assertRegex(a, r"^foo_sh2[0-9a-f]{16}\.json$")

    def test_no_forbidden_chars(self):
        n = NAMING.artifact_name("My Report: Q1?", "md", b"data", "2026-12-25")
        self.assertTrue(NAMING.is_windows_safe(n), n)


class TestEd25519(unittest.TestCase):
    def test_rfc8032_vector(self):
        seed = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
        self.assertEqual(E.public_key(seed).hex(),
                         "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a")
        self.assertEqual(E.sign(seed, b"")[:16].hex(), "e5564300c360ac729086e2cc806e828a")

    def test_seed_from_pem_pkcs8(self):
        import base64
        seed = bytes(range(32))
        der = bytes.fromhex("302e020100300506032b657004220420") + seed
        pem = "-----BEGIN PRIVATE KEY-----\n" + base64.b64encode(der).decode() + "\n-----END PRIVATE KEY-----"
        self.assertEqual(E.seed_from_pem(pem), seed)

    def test_kalshi_headers(self):
        import base64
        seed = bytes([7] * 32)
        der = bytes.fromhex("302e020100300506032b657004220420") + seed
        pem = "-----BEGIN PRIVATE KEY-----\n" + base64.b64encode(der).decode() + "\n-----END PRIVATE KEY-----"
        h = E.kalshi_sign("kid-1", pem, "1700000000000", "get", "/trade-api/v2/portfolio/balance")
        self.assertEqual(h["KALSHI-ACCESS-KEY"], "kid-1")
        self.assertEqual(len(base64.b64decode(h["KALSHI-ACCESS-SIGNATURE"])), 64)


if __name__ == "__main__":
    unittest.main()
