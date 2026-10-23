# STEP 3.1 — Pha 0 preflight record (outside the repository)

**AG-0:** granted by the Owner on 2026-10-23 at 01:38 +07 for the contract and plan candidate r23
(`execution-contract-candidate-r23.md` SHA-256 `67d3b8743e7014520cfd013f0d61adb75f741162de9e013853ae7d6ea5e03f68`;
`execution-plan-candidate-r23.md` SHA-256 `a37990d2c8788feb3290de976bb8c9c43d45aa0ee33865b7e440d326af0e0724`), after
the review of S-a (journal entries at commit `29b9ebddf064fa30fe913998882207b116021cb6`).

**Pha 0 is read-only.** The implementer ran only the commands listed in §2, all from the contract's git table or
read-only file commands on files the contract allows; nothing was written in the repository.

## 1. Results

| Plan item | Check | Result | Status |
|---|---|---|---|
| (1) | protocol SHA-256 equals the latest register row | `d7fdef97a8d26084ae0fd760481760ecb81e08b14d4c4ace28ef43d8bc0d96e4` | PASS |
| (2) | `git rev-parse HEAD` | `29b9ebddf064fa30fe913998882207b116021cb6` (the Owner's journal commit of 2026-10-23); the Base row of r23 records `592620ef…` as the HEAD at drafting, as the AG-0 decision provides | RECORDED |
| (2) | `git rev-parse --verify 48ca568^{commit}` (P7) | `48ca56843aed679a04a4e340d81fedeffd07d9ed` | RECORDED |
| (2) | `git status --porcelain --` on the exact files that the STEP creates or modifies, the protocol and `docs/00-pham-vi-du-an.md` | no output, exit 0: the four files to be created do not exist; the PHASE 3 plan, the journal, the protocol and `docs/00` are unchanged against HEAD | PASS |
| (3) | numbered `OD31-` codes (tokens only) in the PHASE 3 plan, the protocol, the STEP 3.0 contract and plan, the journal and the three review reports of S-a | 0 in each of the eight files | PASS: `OD31-1` to `OD31-9` are free |
| (3) | the next plan code `OD-P3-113` in the PHASE 3 plan, the protocol and the journal | 0 in each; the last plan row is `OD-P3-112` | PASS |
| (4) | the Owner's seal check S-1 to S-3 (§G.1) | `<Owner-attested values, date and time>` | PENDING — Owner |
| (5) | the STEP 3.1 permission table (§F.1) confirmed as granted at AG-0, item by item | granted: R-D1, R-D2, R-D4, R-D5, R-D6, R-D7, R-D8, R-C1, R-C2, R-C3, R-C5, R-C6, each in its §F.1 scope; R-D3 read by the Owner only (J-2), refused to the implementer and the script; R-C4 granted narrowed (`grep -n 'def '` and the lines with `open` or a path only); R-D8 on the Owner's reading of DEC-055 (a) of 2026-10-23 (U-22) | PASS |
| (6) | governance counts and protocol integrity: `git diff --quiet HEAD --` | `docs/00-pham-vi-du-an.md` exit 0; `protocol-phase-3.md` exit 0 | PASS |
| (7) | the Owner confirms that the Owner-only folder exists, outside the repository and outside the implementer's records folder; its path reaches the script only as a command-line argument (FOLDER-PATH) | `<Owner-attested, date and time>` | PENDING — Owner |

## 2. Commands run by the implementer (2026-10-23, after 01:38 +07)

- `shasum -a 256 plans/260925-roadmap-phase-0-10/protocol-phase-3.md`
- `git rev-parse HEAD`
- `git rev-parse --verify '48ca568^{commit}'`
- `git status --porcelain -- scripts/phase3_intake.py tests/test_phase3_intake.py docs/evidence/17-phase-3-intake/evidence.json docs/17-phase-3-intake.md plans/260925-roadmap-phase-0-10/execution-contract-step-3-1.md plans/260925-roadmap-phase-0-10/execution-plan-step-3-1.md plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md plans/260925-roadmap-phase-0-10/protocol-phase-3.md docs/00-pham-vi-du-an.md`
- `git diff --quiet HEAD -- plans/260925-roadmap-phase-0-10/protocol-phase-3.md`
- `git diff --quiet HEAD -- docs/00-pham-vi-du-an.md`
- `grep -o -E 'OD31-[0-9]+' <file> | wc -l` on each of the eight files named in §1 item (3), and `grep -c 'OD-P3-113' <file>`
  and `grep -o -E '^\| OD-P3-[0-9]+ '` on the PHASE 3 plan: only the matched tokens or counts were printed.

Not read or opened: anything under `data/` or `artifacts/`; evidence 09; the decision record or any copy of it; the four
protected Owner files; `plans/260925-roadmap-phase-0-10/plan.md`. The status check was limited to the files the STEP
creates or modifies, so that git did not stat or hash a data, artifact or evidence file outside its grant. The host's
shell hook (rtk) proxied the commands; their output is as printed above.

## 3. Status

The implementer's checks of Pha 0 pass. Pha 0 is complete when the Owner records items (4) and (7). No code runs
before item (4) is recorded (§G.1).

## 4. Owner-attested seal check, item (4) (2026-10-23, about 01:43 +07; source: the Owner's terminal output pasted into the chat)

| # | Command (§G.1) | Output | Expected | Result |
|---|---|---|---|---|
| S-1 | `git diff --quiet HEAD -- docs/evidence/09-holdout-seal/unlock_log.json; echo "exit $?"` | `S-1 exit 0` | `exit 0` | MATCH |
| S-2 | `git log --format=%H -- docs/evidence/09-holdout-seal/unlock_log.json` | one commit: `4791de8c9a5614aaeec9b760b57294c82faefc48` | only the commit(s) that created the log in STEP 2.2 | MATCH, on the Owner's further output (about 01:45 +07): `4791de8 2026-10-01 feat: implement phase 2 step 2.2 development/holdout split and seal` |
| S-3 | `python3 -c "…unlock_count…events…"` | `unlock_count = 0 | events = 0` | `unlock_count = 0 | events = 0` | MATCH |

Limits (§G.1): no unlock through the sanctioned mechanism is recorded or committed; a direct read that bypasses the
loader would not be logged, so these values are never the only evidence of no Holdout access.

## 5. Owner-only folder, item (7)

The Owner confirmed in the chat on 2026-10-23 at 01:53 +07: the Owner-only folder exists, is empty, and lies outside the
repository and outside `~/CREDIT09-local-drafts/`, not in Desktop, Documents or iCloud. Its name and path were not
given to the implementer (FOLDER-PATH). Result: PASS (Owner-attested).

## 6. Pha 0 closed

All seven items pass (2026-10-23, 01:54 +07). Pha 1 may start under AG-0; no Development read before AG-1.

Note for the PHASE 3 report: the further S-2 output came from `git log --format='%h %ad %s' --date=short -- <the log>`,
a read-only variant of S-2 that the implementer suggested and the Owner ran. Its text is not the S-2 command of §G.1 and
is not in the git table of §F; it read only the commit metadata of the exact log path. Recorded here, not as a stop event.

## 7. Contract and plan committed (Owner, 2026-10-23)

- Commit A `81f4cd2b302d1a72b5d85e78569ea701c5d9478f` "docs: add the STEP 3.1 execution contract and plan approved at
  AG-0": the contract and plan r23 byte-identical (SHA-256 `67d3b874…3f68`, `a37990d2…0724`); 21 passed; staged set the
  two files; 846 insertions.
- Commit B `bc1b4a07add15e06191cfd98efb6cf9e11466885` "docs: record AG-0 of STEP 3.1 in its contract and plan": the
  AG-0 versions (SHA-256 `55c081e3…ca5d`, `be420514…5336`); 21 passed; numstat 23/12 and 2/2; staged set the two files.
- Checked by the implementer after the commits (git table: `git rev-parse HEAD`, `git status --porcelain --` on the two
  files): HEAD `bc1b4a07…`, both files clean, SHA-256 as above.

## 8. Correction (2026-10-23, about 04:48 +07)

The table of §1 still shows items (4) and (7) as `PENDING — Owner`. They are superseded by §4 (item (4), the Owner-attested seal check S-1 to S-3, all MATCH, about 01:43 +07) and §5 (item (7), the Owner-only folder confirmed at 01:53 +07, PASS). The table itself is not edited, so that the record stays append-only; §6 (Pha 0 closed at 01:54 +07) stands.
