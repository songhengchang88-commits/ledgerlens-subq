#!/usr/bin/env python3
"""LedgerLens: deterministic ledger pre-checks + a Savant-ready prompt bundle.

LedgerLens splits reconciliation into two layers:

1. Deterministic layer (this file, stdlib only): exact matching between a
   ledger CSV and a bank-statement CSV, duplicate detection, amount
   mismatches, missing counterparts and running-balance breaks. Every
   finding cites its source line, e.g. [ledger:7].
2. Reasoning layer (SubQ Savant): ``--prompt`` exports a self-contained
   markdown bundle with the flagged rows plus surrounding context, so the
   long-context model explains *why* each break happened instead of wasting
   context re-deriving arithmetic a script can prove.

CSV format (header required): date,description,amount[,balance]
Amounts may look like -1200.00, $1,200.00 or (1,200.00) for negatives.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path


@dataclass(frozen=True)
class Row:
    source: str  # "ledger" or "statement"
    line: int  # 1-based line number in the CSV file (header is line 1)
    date: str
    description: str
    amount: Decimal
    balance: Decimal | None = None

    @property
    def norm_description(self) -> str:
        return " ".join(re.sub(r"[^a-z0-9 ]", " ", self.description.lower()).split())

    @property
    def key(self) -> tuple[str, str, Decimal]:
        return (self.date, self.norm_description, self.amount)

    @property
    def cite(self) -> str:
        return f"[{self.source}:{self.line}]"

    def render(self) -> str:
        return f"{self.cite} {self.date}  {self.description}  {money(self.amount)}"


def money(value: Decimal) -> str:
    return f"{value:,.2f}"


def parse_amount(raw: str) -> Decimal:
    text = raw.strip().replace("$", "").replace(",", "")
    if text.startswith("(") and text.endswith(")"):
        text = "-" + text[1:-1]
    try:
        return Decimal(text)
    except InvalidOperation as exc:
        raise ValueError(f"unparseable amount: {raw!r}") from exc


def load_csv(path: str | Path, source: str) -> list[Row]:
    rows: list[Row] = []
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        fields = {(name or "").strip().lower(): name for name in reader.fieldnames or []}
        missing = {"date", "description", "amount"} - fields.keys()
        if missing:
            raise ValueError(f"{path}: missing column(s): {', '.join(sorted(missing))}")
        for line, record in enumerate(reader, start=2):
            if not any((value or "").strip() for value in record.values()):
                continue
            balance_raw = (record.get(fields.get("balance", ""), "") or "").strip()
            rows.append(
                Row(
                    source=source,
                    line=line,
                    date=(record[fields["date"]] or "").strip(),
                    description=(record[fields["description"]] or "").strip(),
                    amount=parse_amount(record[fields["amount"]] or ""),
                    balance=parse_amount(balance_raw) if balance_raw else None,
                )
            )
    return rows


def find_duplicates(rows: list[Row]) -> list[list[Row]]:
    groups: dict[tuple, list[Row]] = defaultdict(list)
    for row in rows:
        groups[row.key].append(row)
    return [group for group in groups.values() if len(group) > 1]


def find_balance_breaks(rows: list[Row]) -> list[tuple[Row, Decimal]]:
    """Rows whose stated balance != previous balance + amount (tolerance 0.01)."""
    breaks: list[tuple[Row, Decimal]] = []
    previous: Decimal | None = None
    for row in rows:
        if row.balance is not None and previous is not None:
            expected = previous + row.amount
            if abs(expected - row.balance) > Decimal("0.01"):
                breaks.append((row, expected))
        if row.balance is not None:
            previous = row.balance
    return breaks


def reconcile(ledger: list[Row], statement: list[Row]) -> dict:
    """Exact-match both files, then pair up amount mismatches, then leftovers."""
    pool: dict[tuple, list[Row]] = defaultdict(list)
    for row in statement:
        pool[row.key].append(row)

    matched = 0
    unmatched_ledger: list[Row] = []
    for row in ledger:
        if pool.get(row.key):
            pool[row.key].pop()
            matched += 1
        else:
            unmatched_ledger.append(row)
    unmatched_statement = [row for group in pool.values() for row in group]

    # Same date + description but a different amount: likely a typo/transposition.
    by_identity: dict[tuple[str, str], list[Row]] = defaultdict(list)
    for row in unmatched_statement:
        by_identity[(row.date, row.norm_description)].append(row)
    mismatches: list[tuple[Row, Row]] = []
    only_in_ledger: list[Row] = []
    for row in unmatched_ledger:
        candidates = by_identity.get((row.date, row.norm_description))
        if candidates:
            mismatches.append((row, candidates.pop()))
        else:
            only_in_ledger.append(row)
    only_in_statement = [row for group in by_identity.values() for row in group]
    only_in_statement.sort(key=lambda row: row.line)
    return {
        "matched": matched,
        "mismatches": mismatches,
        "only_in_ledger": only_in_ledger,
        "only_in_statement": only_in_statement,
    }


def analyze(ledger: list[Row], statement: list[Row] | None = None) -> dict:
    result = {
        "ledger_rows": len(ledger),
        "statement_rows": len(statement) if statement else 0,
        "ledger_total": sum((row.amount for row in ledger), Decimal("0")),
        "statement_total": sum((row.amount for row in statement or []), Decimal("0")),
        "duplicates": find_duplicates(ledger) + find_duplicates(statement or []),
        "balance_breaks": find_balance_breaks(ledger) + find_balance_breaks(statement or []),
        "matched": 0,
        "mismatches": [],
        "only_in_ledger": [],
        "only_in_statement": [],
    }
    if statement is not None:
        result.update(reconcile(ledger, statement))
    return result


def flagged_rows(analysis: dict) -> list[Row]:
    rows: list[Row] = []
    seen: set[tuple[str, int]] = set()

    def add(row: Row) -> None:
        marker = (row.source, row.line)
        if marker not in seen:
            seen.add(marker)
            rows.append(row)

    for group in analysis["duplicates"]:
        for row in group:
            add(row)
    for ledger_row, statement_row in analysis["mismatches"]:
        add(ledger_row)
        add(statement_row)
    for row in analysis["only_in_ledger"] + analysis["only_in_statement"]:
        add(row)
    for row, _expected in analysis["balance_breaks"]:
        add(row)
    return rows


def build_report(analysis: dict) -> str:
    lines = [
        "# LedgerLens reconciliation report",
        "",
        f"- Ledger rows: {analysis['ledger_rows']} (net {money(analysis['ledger_total'])})",
        f"- Statement rows: {analysis['statement_rows']} (net {money(analysis['statement_total'])})",
        f"- Exact matches: {analysis['matched']}",
        "",
        "## Possible duplicates",
    ]
    lines += ["- " + "; ".join(row.render() for row in group) for group in analysis["duplicates"]] or ["- none"]
    lines += ["", "## Amount mismatches (same date + description)"]
    lines += [
        f"- {left.render()}  vs  {right.render()}  (difference {money(left.amount - right.amount)})"
        for left, right in analysis["mismatches"]
    ] or ["- none"]
    lines += ["", "## Only in ledger (missing from statement)"]
    lines += ["- " + row.render() for row in analysis["only_in_ledger"]] or ["- none"]
    lines += ["", "## Only in statement (missing from ledger)"]
    lines += ["- " + row.render() for row in analysis["only_in_statement"]] or ["- none"]
    lines += ["", "## Running-balance breaks"]
    lines += [
        f"- {row.render()}  stated balance {money(row.balance)}, expected {money(expected)}"
        for row, expected in analysis["balance_breaks"]
        if row.balance is not None
    ] or ["- none"]
    return "\n".join(lines) + "\n"


def build_prompt(ledger: list[Row], statement: list[Row], analysis: dict, context: int = 2) -> str:
    """A self-contained bundle to paste into SubQ Savant."""
    flagged = {(row.source, row.line) for row in flagged_rows(analysis)}
    parts = [
        "You are LedgerLens, a reconciliation analyst. The deterministic checks",
        "below are already proven; do not redo the arithmetic. For each flagged",
        "row, explain the most likely root cause, rate severity (low/medium/high),",
        "and give the exact next step an accountant should take. Cite every claim",
        "with its [source:line] tag. If the evidence is insufficient, say so",
        "instead of inventing a transaction.",
        "",
        build_report(analysis),
        "## Flagged rows with surrounding context (>> = flagged)",
    ]
    for rows in (ledger, statement):
        if not rows:
            continue
        parts.append(f"\n### {rows[0].source}")
        keep: set[int] = set()
        for index, row in enumerate(rows):
            if (row.source, row.line) in flagged:
                keep.update(range(max(0, index - context), min(len(rows), index + context + 1)))
        for index in sorted(keep):
            row = rows[index]
            marker = ">>" if (row.source, row.line) in flagged else "  "
            parts.append(f"{marker} {row.render()}")
    return "\n".join(parts) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="LedgerLens deterministic reconciliation pre-checks")
    parser.add_argument("ledger", help="ledger CSV (date,description,amount[,balance])")
    parser.add_argument("statement", nargs="?", help="optional bank-statement CSV, same format")
    parser.add_argument("--out", help="write the markdown report to this path")
    parser.add_argument("--prompt", help="write a Savant-ready prompt bundle to this path")
    args = parser.parse_args(argv)

    try:
        ledger = load_csv(args.ledger, "ledger")
        statement = load_csv(args.statement, "statement") if args.statement else []
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    analysis = analyze(ledger, statement if args.statement else None)
    report = build_report(analysis)
    if args.out:
        Path(args.out).write_text(report, encoding="utf-8")
    else:
        print(report)
    if args.prompt:
        Path(args.prompt).write_text(build_prompt(ledger, statement, analysis), encoding="utf-8")
    findings = len(flagged_rows(analysis))
    print(f"LedgerLens: {analysis['matched']} matched, {findings} flagged row(s).", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
