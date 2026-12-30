"""Regression tests for live-tracker input handling (2026-12-30 incident).

Defects covered:
* empty / unset TRACKED_TICKERS silently fell into discovery and the run
  reported success even when no ticker was polled;
* malformed ticker tokens were passed straight into API requests;
* every ticker poll failing still exited 0.

main() validates input before constructing the Ledger, so the bad-input
tests never touch data/ on disk.
"""
import unittest

from savehumanity_534a81c9 import pipeline as legacy


class NormalizeTickers(unittest.TestCase):
    def test_empty_inputs_yield_no_tickers(self):
        self.assertEqual(legacy.normalize_tickers([]), [])
        self.assertEqual(legacy.normalize_tickers(None), [])
        self.assertEqual(legacy.normalize_tickers([""]), [])
        self.assertEqual(legacy.normalize_tickers(["  ", ",", ""]), [])

    def test_splits_whitespace_and_commas_and_dedups(self):
        got = legacy.normalize_tickers(["KXNBAGAME-A", "KXNBAGAME-B,KXNBAGAME-A", " KXHIGHNY-1 "])
        self.assertEqual(got, ["KXNBAGAME-A", "KXNBAGAME-B", "KXHIGHNY-1"])

    def test_rejects_malformed_tokens(self):
        for bad in ("bad;rm", "x/../../etc", "lower case", "a&b=1", "T" * 129, "-LEADING"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    legacy.normalize_tickers([bad])

    def test_one_bad_token_rejects_whole_list(self):
        with self.assertRaises(ValueError):
            legacy.normalize_tickers(["KXNBAGAME-A", "$(curl evil)"])


class PollExitCode(unittest.TestCase):
    def test_zero_requested_is_failure_not_success(self):
        self.assertEqual(legacy.poll_exit_code(0, 0), legacy.EXIT_NO_TICKERS_POLLED)

    def test_all_polls_failed_is_failure(self):
        self.assertEqual(legacy.poll_exit_code(5, 0), legacy.EXIT_NO_TICKERS_POLLED)

    def test_partial_and_full_success_exit_zero(self):
        self.assertEqual(legacy.poll_exit_code(5, 1), legacy.EXIT_OK)
        self.assertEqual(legacy.poll_exit_code(5, 5), legacy.EXIT_OK)


class MainRejectsBadInputBeforeAnyWork(unittest.TestCase):
    def test_malformed_tickers_exit_2_without_api_calls(self):
        self.assertEqual(legacy.main(["--mode", "live", "--tickers", "bad;rm"]), legacy.EXIT_BAD_INPUT)

    def test_mixed_valid_and_invalid_exit_2(self):
        self.assertEqual(
            legacy.main(["--mode", "live", "--tickers", "KXNBAGAME-OK", "$(id)"]),
            legacy.EXIT_BAD_INPUT)


if __name__ == "__main__":
    unittest.main()
