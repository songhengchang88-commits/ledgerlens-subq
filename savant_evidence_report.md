<!-- Evidence: real SubQ Savant API call 2026-12-17, model subq-savant-1.4, documents 64, corpus chars 233268, usage {"prompt_tokens": 123144, "completion_tokens": 6264, "total_tokens": 129408, "prompt_tokens_details": {"cached_tokens": 0}, "completion_tokens_details": {"reasoning_tokens": 4494}}, response id chatcmpl-mxsc1nhp_e1569b -->

# LedgerLens audit report

- Mode: **savant (real API, single request)**
- Audit date: 2026-12-17
- Corpus: 64 documents, 233,268 characters (~58,317 tokens est.) — sent as ONE request, no chunking
- Findings: 12

## Cross-document contradictions (4)

### [ORBIT-7] The same satellite dashboard launch is recorded with different deadlines and budgets in consecutive ledgers: week 47 says deadline 2026-12-20 and budget $4500, while week 48 says deadline 2026-12-27 and budget $6200, with no note explaining the change.
- `week-47-ledger.md:3 — - [ORBIT-7] satellite dashboard launch; deadline: 2026-12-20; status: in-progress; budget: $4500; owner: Ana`
- `week-48-ledger.md:3 — - [ORBIT-7] satellite dashboard launch; deadline: 2026-12-27; status: in-progress; budget: $6200; owner: Ana`

### [HELIX-9] HELIX-9 migration is reported with different budgets and deadlines: week 3 says $12,000 due 2026-12-21, while week 57 says $19,500 due 2027-01-15, with the same in-progress status and no superseding note.
- `synthetic/week-03-ledger.md:42 — - [HELIX-9] migration; status: in-progress; owner: Ana; budget: $12,000; deadline: 2026-12-21`
- `synthetic/week-57-ledger.md:42 — - [HELIX-9] migration; status: in-progress; owner: Ana; budget: $19,500; deadline: 2027-01-15`

### [VENDOR-Q] VENDOR-Q contract status is stated as contract-signed in week 3 but awaiting-signature in week 57, despite the same owner, budget and deadline.
- `synthetic/week-03-ledger.md:43 — - [VENDOR-Q] contract; status: contract-signed; owner: Ben; budget: $8,400; deadline: 2026-12-28`
- `synthetic/week-57-ledger.md:43 — - [VENDOR-Q] contract; status: awaiting-signature; owner: Ben; budget: $8,400; deadline: 2026-12-28`

### [KITE-3] KITE-3 vendor onboarding is awaiting-signature in the vendor notes, which say not to start delivery until the signature lands, but the week 47 ledger records it as contract-signed.
- `vendor-notes.md:3 — - [KITE-3] vendor onboarding; status: awaiting-signature; owner: Ben`
- `vendor-notes.md:5 — - Note: do not start KITE-3 delivery until the signature lands.`
- `week-47-ledger.md:4 — - [KITE-3] vendor onboarding; deadline: 2027-01-15; status: contract-signed; budget: $12000; owner: Ben`

## Near deadlines (≤14 days) (4)

### [HELIX-2] The security review pack is due 2026-12-19, within 14 days of 2026-12-17, and is still in-progress with no completion recorded.
- `meeting-notes.md:3 — - [HELIX-2] security review pack; deadline: 2026-12-19; status: in-progress; budget: $800; owner: Ana`
- `week-48-ledger.md:4 — - [HELIX-2] security review pack; deadline: 2026-12-19; status: in-progress; budget: $800; owner: Ana`

### [ORBIT-7] ORBIT-7 is in-progress with conflicting deadlines of 2026-12-20 and 2026-12-27, both within 14 days of 2026-12-17, and no completion is recorded.
- `week-47-ledger.md:3 — - [ORBIT-7] satellite dashboard launch; deadline: 2026-12-20; status: in-progress; budget: $4500; owner: Ana`
- `week-48-ledger.md:3 — - [ORBIT-7] satellite dashboard launch; deadline: 2026-12-27; status: in-progress; budget: $6200; owner: Ana`

### [VENDOR-Q] The contract is awaiting-signature in week 57 with deadline 2026-12-28, within 14 days of 2026-12-17, and is not done.
- `synthetic/week-57-ledger.md:43 — - [VENDOR-Q] contract; status: awaiting-signature; owner: Ben; budget: $8,400; deadline: 2026-12-28`

### [HELIX-9] The week 3 ledger gives HELIX-9 migration a 2026-12-21 deadline, within 14 days of 2026-12-17 and still in-progress; a later ledger gives 2027-01-15, so the deadline is unresolved.
- `synthetic/week-03-ledger.md:42 — - [HELIX-9] migration; status: in-progress; owner: Ana; budget: $12,000; deadline: 2026-12-21`
- `synthetic/week-57-ledger.md:42 — - [HELIX-9] migration; status: in-progress; owner: Ana; budget: $19,500; deadline: 2027-01-15`

## Overdue, no completion recorded (1)

### [PINE-9] Archive migration was due 2026-12-10, before 2026-12-17, and remains in-progress with no completion recorded anywhere in the corpus.
- `week-47-ledger.md:6 — - [PINE-9] archive migration; deadline: 2026-12-10; status: in-progress; budget: $2000; owner: Cy`

## Duplicate entries (1)

### [HELIX-2] The identical HELIX-2 security review entry appears in three documents with the same deadline, status, budget and owner.
- `meeting-notes.md:3 — - [HELIX-2] security review pack; deadline: 2026-12-19; status: in-progress; budget: $800; owner: Ana`
- `week-47-ledger.md:5 — - [HELIX-2] security review pack; deadline: 2026-12-19; status: in-progress; budget: $800; owner: Ana`
- `week-48-ledger.md:4 — - [HELIX-2] security review pack; deadline: 2026-12-19; status: in-progress; budget: $800; owner: Ana`

## Missing follow-ups / no owner (2)

### [ORBIT-7 launch venue action] The action to book the launch venue and confirm catering has no due date and no owner on the action line, and it never appears again in the corpus.
- `week-47-ledger.md:7 — - [ORBIT-7] action: book the launch venue and confirm catering for forty guests`

### [KITE-3 countersigned copy action] The action to chase the vendor for the countersigned copy has no due date or owner on the action line, and no countersigned copy is recorded later; week 47 instead reports contract-signed.
- `vendor-notes.md:4 — - [KITE-3] action: chase the vendor for the countersigned copy before work starts`
- `week-47-ledger.md:4 — - [KITE-3] vendor onboarding; deadline: 2027-01-15; status: contract-signed; budget: $12000; owner: Ben`
