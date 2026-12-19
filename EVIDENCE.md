# Real Savant run (evidence)

On 2026-12-17 LedgerLens ran against the live SubQ Savant API
(model `subq-savant-1.4`) — not a mock. The evidence pack of
64 documents (233,268 characters) went in as a single request with
no chunking and no retrieval: 123,144 prompt tokens in, 6,264
completion tokens out. Savant returned 12 cited findings:
4 cross-document contradictions, 4 near deadlines, 1 overdue item,
1 duplicate entry, and 2 missing follow-ups — each finding quoting
the exact source lines it relied on.

- Full real-run report: [`savant_evidence_report.md`](savant_evidence_report.md)
  (usage figures and response id are recorded in its header comment)
- Offline demo report over the small sample corpus:
  [`demo_report.md`](demo_report.md)
- Runnable deterministic prototype, examples, tests and CI are in
  this repository (`ledgerlens.py`, `examples/`, `tests/`).
