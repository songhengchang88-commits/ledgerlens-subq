# LedgerLens

LedgerLens is a long-context ledger intelligence prototype built with SubQ Savant for the Contextmaxxing Competition.

## The problem

Reconciling a ledger is rarely about one transaction. The answer usually depends on entries scattered across months of statements, invoices, receipts, and notes — exactly the evidence that chunking and retrieval tend to split apart.

## How it uses Savant

LedgerLens puts the whole evidence pack into a single Savant request: the full transaction ledger, supporting invoices and receipts, account notes, and the reconciliation rules. With everything in one long context, Savant can:

- trace a balance change back to the entries that caused it;
- match payments to invoices across distant parts of the ledger;
- flag duplicates, missing counterparts, and amount mismatches;
- explain each finding with the specific entries it relied on, instead of a bare score.

No chunking, no embedding index, no hoping the right fragment was retrieved — the model sees the ledger the way an auditor would: all at once.

## Demo walkthrough

1. Export a ledger (CSV/JSONL) plus its invoices, receipts, and notes.
2. Ask one question, e.g. "Which payments have no matching invoice, and which entries explain the March balance gap?"
3. LedgerLens sends the complete pack to Savant in one request and returns a cited reconciliation report: matched pairs, anomalies, and the entry-level evidence for each conclusion.

## Why long context matters

A short-context model must guess which fragments to retrieve before it can reason. LedgerLens skips that guesswork: cross-references between the first and last entry of a year-long ledger stay visible in a single pass, so reconciliation becomes a reasoning task instead of a search task.

Built with @subquadratic Savant. #BuiltWithSavant #contest
