# LedgerLens audit report

- Mode: **mock (offline rule detector — no Savant call made)**
- Audit date: 2026-12-17
- Corpus: 4 documents, 1,352 characters (~338 tokens est.) — sent as ONE request, no chunking
- Findings: 10

## Cross-document contradictions (3)

### [KITE-3] Conflicting status values across documents: awaiting-signature vs contract-signed. No superseding note found.
- `vendor-notes.md:3 — - [KITE-3] vendor onboarding; status: awaiting-signature; owner: Ben`
- `week-47-ledger.md:4 — - [KITE-3] vendor onboarding; deadline: 2027-01-15; status: contract-signed; budget: $12000; owner: Ben`

### [ORBIT-7] Conflicting budget values across documents: 4500 vs 6200. No superseding note found.
- `week-47-ledger.md:3 — - [ORBIT-7] satellite dashboard launch; deadline: 2026-12-20; status: in-progress; budget: $4500; owner: Ana`
- `week-48-ledger.md:3 — - [ORBIT-7] satellite dashboard launch; deadline: 2026-12-27; status: in-progress; budget: $6200; owner: Ana`

### [ORBIT-7] Conflicting deadline values across documents: 2026-12-20 vs 2026-12-27. No superseding note found.
- `week-47-ledger.md:3 — - [ORBIT-7] satellite dashboard launch; deadline: 2026-12-20; status: in-progress; budget: $4500; owner: Ana`
- `week-48-ledger.md:3 — - [ORBIT-7] satellite dashboard launch; deadline: 2026-12-27; status: in-progress; budget: $6200; owner: Ana`

## Near deadlines (≤14 days) (3)

### [HELIX-2] Deadline 2026-12-19 is within 14 days of 2026-12-17 and status is not done.
- `meeting-notes.md:3 — - [HELIX-2] security review pack; deadline: 2026-12-19; status: in-progress; budget: $800; owner: Ana`
- `week-47-ledger.md:5 — - [HELIX-2] security review pack; deadline: 2026-12-19; status: in-progress; budget: $800; owner: Ana`
- `week-48-ledger.md:4 — - [HELIX-2] security review pack; deadline: 2026-12-19; status: in-progress; budget: $800; owner: Ana`

### [ORBIT-7] Deadline 2026-12-20 is within 14 days of 2026-12-17 and status is not done.
- `week-47-ledger.md:3 — - [ORBIT-7] satellite dashboard launch; deadline: 2026-12-20; status: in-progress; budget: $4500; owner: Ana`

### [ORBIT-7] Deadline 2026-12-27 is within 14 days of 2026-12-17 and status is not done.
- `week-48-ledger.md:3 — - [ORBIT-7] satellite dashboard launch; deadline: 2026-12-27; status: in-progress; budget: $6200; owner: Ana`

## Overdue, no completion recorded (1)

### [PINE-9] Deadline 2026-12-10 has passed and no document marks it done.
- `week-47-ledger.md:6 — - [PINE-9] archive migration; deadline: 2026-12-10; status: in-progress; budget: $2000; owner: Cy`

## Duplicate entries (1)

### [HELIX-2] Identical entry recorded 3 times.
- `meeting-notes.md:3 — - [HELIX-2] security review pack; deadline: 2026-12-19; status: in-progress; budget: $800; owner: Ana`
- `week-47-ledger.md:5 — - [HELIX-2] security review pack; deadline: 2026-12-19; status: in-progress; budget: $800; owner: Ana`
- `week-48-ledger.md:4 — - [HELIX-2] security review pack; deadline: 2026-12-19; status: in-progress; budget: $800; owner: Ana`

## Missing follow-ups / no owner (2)

### [KITE-3] Action recorded with no owner — nobody is accountable for closing it.
- `vendor-notes.md:4 — - [KITE-3] action: chase the vendor for the countersigned copy before work starts`

### [ORBIT-7] Action recorded with no owner — nobody is accountable for closing it.
- `week-47-ledger.md:7 — - [ORBIT-7] action: book the launch venue and confirm catering for forty guests`
