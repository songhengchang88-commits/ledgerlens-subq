"""Tests for the LedgerLens deterministic layer (stdlib unittest only).

Run from the repo root:  python -m unittest discover -s tests -v
"""

import sys
import unittest
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ledgerlens import Row, analyze, build_prompt, build_report, load_csv, parse_amount

ROOT = Path(__file__).resolve().parents[1]


class ParseAmountTests(unittest.TestCase):
    def test_common_formats(self):
        self.assertEqual(parse_amount("-1200.00"), Decimal("-1200.00"))
        self.assertEqual(parse_amount("$1,200.00"), Decimal("1200.00"))
        self.assertEqual(parse_amount("(1,200.00)"), Decimal("-1200.00"))

    def test_rejects_garbage(self):
        with self.assertRaises(ValueError):
            parse_amount("not-a-number")


class ExampleDataTests(unittest.TestCase):
    """The examples/ pair plants one break of each kind on purpose."""

    @classmethod
    def setUpClass(cls):
        cls.ledger = load_csv(ROOT / "examples" / "ledger.csv", "ledger")
        cls.statement = load_csv(ROOT / "examples" / "statement.csv", "statement")
        cls.analysis = analyze(cls.ledger, cls.statement)

    def test_exact_matches(self):
        self.assertEqual(self.analysis["matched"], 5)

    def test_duplicate_cloud_hosting(self):
        groups = self.analysis["duplicates"]
        self.assertEqual(len(groups), 1)
        self.assertEqual([row.line for row in groups[0]], [4, 5])

    def test_amount_mismatch_client_b(self):
        mismatches = self.analysis["mismatches"]
        self.assertEqual(len(mismatches), 1)
        ledger_row, statement_row = mismatches[0]
        self.assertEqual(ledger_row.amount, Decimal("1750.00"))
        self.assertEqual(statement_row.amount, Decimal("1575.00"))

    def test_missing_counterparts(self):
        self.assertEqual(
            [row.description for row in self.analysis["only_in_ledger"]],
            ["Cloud hosting"],
        )
        self.assertEqual(
            [row.description for row in self.analysis["only_in_statement"]],
            ["Unknown charge"],
        )

    def test_report_and_prompt_cite_source_lines(self):
        report = build_report(self.analysis)
        self.assertIn("[ledger:5]", report)
        self.assertIn("[statement:8]", report)
        prompt = build_prompt(self.ledger, self.statement, self.analysis)
        self.assertIn(">> [ledger:5]", prompt)
        self.assertIn("do not redo the arithmetic", prompt)


class BalanceBreakTests(unittest.TestCase):
    def test_flags_wrong_running_balance(self):
        rows = [
            Row("ledger", 2, "2026-11-01", "Opening", Decimal("100.00"), Decimal("100.00")),
            Row("ledger", 3, "2026-11-02", "Fee", Decimal("-10.00"), Decimal("85.00")),
        ]
        breaks = analyze(rows)["balance_breaks"]
        self.assertEqual(len(breaks), 1)
        self.assertEqual(breaks[0][1], Decimal("90.00"))  # expected balance


if __name__ == "__main__":
    unittest.main()
