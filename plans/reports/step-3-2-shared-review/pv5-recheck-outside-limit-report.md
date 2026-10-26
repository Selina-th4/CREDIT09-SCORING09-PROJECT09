# PV5 — re-check outside the limit (OD-P3-107 item (8)): protocol text draft 06 against draft 05

**Session clock (`date`, +07, 25/10/2026):** prompt SHA-256 checked at about 19:44 (`date` 19:44:31 with the file
checks); review reads stopped at 19:59:21 on finding S32a-18 (S32-a report; OD-P3-107 item (3)); the Owner's decision of
20:03 (option A) allowed the read-only re-check to continue; it resumed at 20:06:06; this report written from 20:15:43.
**Reviewer:** a fresh session that wrote none of the reviewed files and ran none of the earlier reviews or re-checks.
**Subject and order:** PV5 under OD-P3-107 item (1) and OD-P3-115; this is the re-check outside the limit ordered under
item (8) (journal entry of commit `ed321741a351fba7a03ab134b7078eba0d2d5c22`, item 5; OD-P3-124), which for this
subject covers only the diff of the protocol text from draft 05 to draft 06, with change list draft 10 and rows draft
09, and unchanged text where it bears on a MATERIAL or rule-4 issue. Findings `PV5-n`; S32-a has its own report and
IDs. Nothing here is decided, closed or downgraded by the reviewer.
**Prompt:** `~/CREDIT09-local-drafts/step32-contract-r4/recheck-outside-limit-prompt-draft-01.md`, SHA-256
`8245febd6751b45422bb9653cabcae47162455be39d7ba87a8c81bf3da7e83bb`, equal to the value the Owner gave at 19:42 +07, with
the Owner's fill-in `<re-check 2 entry commit>` = `ed321741a351fba7a03ab134b7078eba0d2d5c22` and the three intended
blanks (the date in line 9 of protocol draft 06; `<commit of the re-check 2 entry>` in OD-P3-121 and OD-P3-124 of rows
draft 09).

## SHA-256 checks (`shasum -a 256 -c` on a list given by `echo`, each file by its full path; all under `~/CREDIT09-local-drafts/`)

| File | SHA-256 (expected = recomputed) | Result |
|---|---|---|
| `step32-contract-r4/execution-contract-candidate-r4.md` | `6cb53eb902a56c84b94e8473a7c925687851240dfc1e889bff612390c2a00a05` | OK |
| `step32-contract-r4/execution-plan-candidate-r4.md` | `9e915cbf778a8d98d3759f55047a0efa295dde8af5316b70468ddd77baf85b01` | OK |
| `step32-protocol-v5-r1/protocol-phase-3-v5-draft-06.md` | `110fb77f86976d11d9f1195ad8e2ca63e13dd31f73a71a5ec0abcc12bea88996` | OK |
| `step32-protocol-v5-r1/protocol-v4-to-v5-draft-06.diff` | `310e85a7a025e98e3b2f40dd783588fafa803f0329db1388863859d728f2b926` | OK |
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-10.md` | `9c28f410c64e9fb4ef267684942fb7c2fe575856efc8cec2d7e03d26192c4737` | OK |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-09.md` | `ab569131493985a79382855a625ebcbcfb87743ac5c8881d9cf2fa779f831904` | OK |
| `step32-contract-r4/findings-handling-table-draft-04.md` | `88f4533fa0dececb18ca8c16a297b85ec79bc0bb1f079de4d74f982708a2e02d` | OK |
| `step32-contract-r3/execution-contract-candidate-r3.md` | `e238d322c6ae44370c20945920c6177e646a608cc23f3943e845262652e6e003` | OK |
| `step32-contract-r3/execution-plan-candidate-r3.md` | `e1f6480eb9b17fd72d0e4bfbaad97ee6345627681c022ba2e5989305b27d4e4b` | OK |
| `step32-protocol-v5-r1/protocol-phase-3-v5-draft-05.md` | `4ee83d44f0d3d83f0617e71d6bfd9dcc8f1f28107cade2d08ddf393550e57cb4` | OK |
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-09.md` | `1a3a76523b78e974bbfd2aea6d50ba3bf471de0ed4823d5b56e653175e4249b5` | OK |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-08.md` | `52232eaeb2c5c10b3bc6788a0cb4b015685b54691018c11477aab971d300f647` | OK |
| `step32-contract-r3/review/s32a-recheck-2-report.md` | `439451b61b7ea729dd104c0f70f54e31b6e1ccb64f381b75082e7bc4f2550c95` | OK |
| `step32-contract-r3/review/pv5-recheck-2-report.md` | `d2adc18c8569ccc5e0ad48b26d1175189b8a8440839542f1e998887414a6ca1e` | OK |
| `step32-protocol-v5-r1/protocol-phase-3-v4-copy.md` | `d7fdef97a8d26084ae0fd760481760ecb81e08b14d4c4ace28ef43d8bc0d96e4` | OK |

Repository (read-only): `plans/260925-roadmap-phase-0-10/protocol-phase-3.md` SHA-256 `d7fdef97…96e4`, equal to the v4
copy; last commits by `git log -1 --format=%H --`: protocol `42b080e39ebba114bed1104bac413bcdab994fd9`, journal
`ed321741a351fba7a03ab134b7078eba0d2d5c22` (equal to the Owner's fill-in), PHASE 3 plan
`884e7dc798d7bafe23ef024a64d115836f8abdb4`, the version 1 review report `428f241c4766a8675bd22cc079e9d7e2af0299a9`;
`git diff --quiet HEAD --` exit 0 for each of the seven repository files of the read list.

## Verdict

**PASS WITH CONDITIONS** — no MATERIAL and no rule-4 finding on PV5. PV5-12, PV5-13 and PV5-14 **RESOLVED** as decisions
8, 9 and 10 of 19:13 +07 state. PV5-1 to PV5-11 stay resolved: draft 06 changes no other text. New: one OBSERVATION,
PV5-15, on the drafts only. Conditions that stay with the Owner: the status of protocol §27.2 item 2 at OD-P3-122
(PV5-6); the intended blanks filled at commit; the timing of OD-P3-124 (PV5-15 (b); S32-a report, S32a-20). This
verdict lifts no stop: the stop under OD-P3-107 items (2) and (3) on S32-a (S32a-1, S32a-13, S32a-16 and S32a-18) stays
with the Owner.

## Check 5 — draft 05 → draft 06, change list draft 10 and rows draft 09

### The diff

- `diff -u` draft 05 → draft 06 has three hunks (draft 05 lines 1317, 1330, 1440): §26 (one paragraph), §27.1 (the
  paragraph on the Pha 4 review) and two rows of the §28 version-5 table (§27.1 and §26). No other line changes; no
  §6.4 hunk, so the contract's citation "protocol v5 draft 05 §6.4" stays true.
- A fresh `diff -u` of the v4 copy against draft 06, without its two header lines, hashes to
  `9b0b41fa96d7bf467694b0761ccfe15d39231ab0a2179e5e5564e94f8576f8af`, equal to the supplied
  `protocol-v4-to-v5-draft-06.diff` without its two header lines; 12 hunks.
- Line 9 ("Written") ends with the intended blank for the date of version 5 (Owner, 19:42 +07).

### Against the Owner's decisions (journal entry of commit `ed32174`, lines 3527–3531)

| Decision | Draft 06 | Change list draft 10 | Result |
|---|---|---|---|
| 8. PV5-12: §27.1 and C29 take the reviewer's wording, with OD-P3-102 added | lines 1333–1340: "… F-01 corrected, N-07 (i) partly corrected and completed in version 3 (R-04), N-07 (ii) left to the registration of the UD-58 analysis (OD-P3-98); the first re-check compared the entries added in version 2 (addendum 1 §A5; OD-P3-100), except the §16 item 2 label, which the second re-check compared with its source after version 3 (addendum 2, R-04; OD-P3-102). An entry added later and not covered there is NOT VERIFIED …", the words the PV5 re-check 2 report proposed (its lines 108–113); the report path now follows "(OD-P3-91; …, §5)"; §28 row line 1446, Basis "OD-P3-98, OD-P3-100, OD-P3-102, OD-P3-121", findings "PV5-10, PV5-12" | C29 "New [P] (draft 10)", lines 551–558, equal word for word to draft 06 lines 1333–1340 (`diff` of the word streams, exit 0); its source paragraph cites the review report lines and OD-P3-98, OD-P3-100, OD-P3-102 | in place |
| 9 (a). PV5-13: the Owner confirms that no deviation of STEP 3.1 breached a rule of the protocol, §22 included, because nothing was published; §26 states it | line 1320–1322: "…, no fit, tuning or scoring run under it has taken place, and the recorded process deviations of STEP 3.1 breached no rule of this protocol, §22 included, as nothing was published" | C30 "New [P] (draft 10)", lines 581–586; its text hashes equal to draft 06 lines 1320–1325 (`bf5a401b…`, both) | in place |
| 9 (b). the parenthesis of §26 in the reviewer's wording | line 1323–1324: "(`OD-P3-63`, `OD-P3-77`, `OD-P3-78`; the C5 event closed on conditions by `OD-P3-105`, P3-D3 by `OD-P3-106`)" | C30 "Draft 10 (PV5-13)" paragraph | in place; checked against OD-P3-105 (plan line 569, "the C5 event (OD-P3-77) is closed on conditions … The deviations P3-D1 and P3-D2 stay recorded") and OD-P3-106 (line 570, "P3-D3 … is closed as a MATERIAL deviation with an accepted residual risk, on conditions") |
| 10 (a). OD-P3-119 also cites commit `1a03053`; OD-P3-123 not changed | — | — | rows draft 09 line 48: the source cell adds `1a03053247fb8f4bc8a503b87ca265ac47496d63`; its decision cell hashes equal in drafts 08 and 09 (`a36a6a28…`); OD-P3-123 decision and source cells hash equal in both drafts (`e4430722…`, `e2e57118…`): in place |
| 10 (b). C32 cites the entry of commit `1a03053` | — | line 627–628: "decision 10 (a) of the journal entry of commit `1a03053247fb8f4bc8a503b87ca265ac47496d63`: "(a) becomes §27.2 item 34, of kind "proposal"" (PV5-14 (b))", the words of journal line 3318 | in place |
| 10 (c). the table of findings corrected | — | findings table draft 04 line 22, PV5-14 row (c): "the PV5-10 self-check of draft 03 is superseded by the PV5-12 row above (addendum 2 checked the version-3 §16 label)" | in place |

### Rows draft 09 (OD-P3-119, OD-P3-121, OD-P3-122, OD-P3-124)

- Changes from draft 08 (`diff`): the title and status lines, the OD-P3-119 source cell, the OD-P3-121 source cell,
  the OD-P3-122 decision cell, the new OD-P3-124 row and the notes. By hash of each cell, the decision and source cells
  of OD-P3-116, 117, 118, 120 and 123 and the decision cells of OD-P3-119 and OD-P3-121 are equal in both drafts.
- OD-P3-121 (line 50): the source cell names "19:13 +07: the findings PV5-12 to PV5-14 of re-check 2", fills the commit
  of the re-check 1 entry (`1a03053…`) and keeps the intended blank `<commit of the re-check 2 entry>`. Its decision cell
  is unchanged and still true: draft 06 changes only §26, §27.1 and §28, which it names ("no other section changes").
- OD-P3-122 (line 51): now names "its targeted re-checks 1 and 2 (reports `<…>`) and the re-check outside the limit
  ordered under OD-P3-107 item (8) (report `<…>`)", consistent with decision 5 (journal lines 3507–3511); verdict,
  findings and the item 2 status stay for the Owner.
- OD-P3-124 (line 53): agrees with journal items 3 to 5 (lines 3501–3511): the one fourth candidate, only for S32a-16
  and S32a-17, "the only exception to OD-P3-114 item (1), and only this once", the replacement of "no text is added
  after re-check 2" within that scope, the scope of the re-check, its holding only after the entry is committed, the
  reason, and "lifts no stop … closes or resolves no finding and grants no permission". Citation point: PV5-15 (c).
- Decision 10 is met as stated above; the Owner's reading of OD-P3-114 item (2) (decision 11) needs no row change.

### Earlier findings

| ID | Class | Result | Evidence |
|---|---|---|---|
| PV5-12 | NON-MATERIAL | RESOLVED | decision 8 row above; the cited sources checked in the version 1 review report: §5 heading line 97 ("Provenance of protocol §27.1 (OD-P3-91)"); line 139 ("every row of §27.1 (20) compared … except the differences listed (N-07, F-01)"); line 205 (F-01 RESOLVED in version 2); line 212 ("N-07 (i) … PARTIALLY RESOLVED … see R-04"); line 260 (§16 item 2 label "NOT CHECKED against the note …"); line 356 ("R-04 … RESOLVED", version 3). Its NON-MATERIAL record is in the journal entry of commit `ed32174` (lines 3539–3540). |
| PV5-13 | OBSERVATION | RESOLVED | decision 9 rows above |
| PV5-14 | OBSERVATION | RESOLVED | decision 10 rows above |
| PV5-1 to PV5-11 | as before | stay RESOLVED | no draft 05 → 06 hunk outside §26, §27.1 and two §28 rows; PV5-6: text in place, its status the Owner's with OD-P3-122; PV5-10: its text is the text of PV5-12 |

## New findings

### PV5-15 — OBSERVATION — stale references and citations in change list draft 10 and rows draft 09

- (a) Change list draft 10 still names rows draft 08 where draft 09 now applies: line 61, "The `OD-P3-n` codes are
  provisional until the rows are committed (`od-p3-rows-ds1-draft-08.md`)"; C12 line 280, "the rows OD-P3-116 to
  OD-P3-123 of `od-p3-rows-ds1-draft-08.md` are appended after OD-P3-115"; line 444, "OD-P3-119 states the same
  (`od-p3-rows-ds1-draft-08.md`)" (true of draft 09 as well; the decision cell is unchanged).
- (b) OD-P3-124 is not in the commit plan of the drafts: C12 (line 280) appends OD-P3-116 to OD-P3-123; rows draft 09
  "Codes" (lines 30–31) and "Placement" (lines 32–33) name OD-P3-116 to OD-P3-123 only, while its note (line 68) says
  "[P] OD-P3-124 is committed with OD-P3-116 to OD-P3-123, before AG-0, unless the Owner commits it earlier on its own"
  and plan r4 §1 requires OD-P3-114 to OD-P3-124 committed. The same gap is in the STEP 3.2 contract (S32-a report,
  S32a-20).
- (c) The 19:13 decisions are cited by the numbering of the Owner's message, not by that of the committed record:
  OD-P3-124 source "items B.1 to B.3"; change list lines 56 and 572 and the findings table "item C.3"; the journal entry
  of commit `ed32174` numbers them 3 to 5 and 8 to 10. The change list (lines 59–60 and 572) and the rows notes (lines
  64–65) still say "the journal entry drafted in `step32-contract-r4/`"; that entry is now committed. PV5-14 (b) asked
  for the committed record as the source; when `<commit of the re-check 2 entry>` is filled, citing "items 3 to 5" and
  "decisions 8 to 10" of that entry keeps the source traceable.
- (d) Typography: OD-P3-121 source cell has a space before a comma ("`d8063b6…` , `1a03053…`"); change list draft 10 has
  two blank lines after the C30 "New" quotation (diff at old line 531).
- Draft only; no effect on the protocol text.

## Checks without finding

1. **No relaxation.** The three hunks are record and status text (§26, §27.1, §28); no BLOCKED clause, gate, threshold,
   Holdout, leakage or stop control is touched. §27.1 keeps "NOT VERIFIED" for entries no independent reader compared;
   the third re-check (addendum 3) did not re-compare provenance ("not re-compared; no hunk touches those texts",
   review report line 581), so naming only the first and second re-checks stays accurate.
2. **§28 rows.** The version-5 rows of change list C19b (lines 377–384) equal the version-5 rows of draft 06 §28
   (`diff` of the table rows; the only difference is the twelve rows of versions 2 to 4, which the change list does not
   repeat).
3. **Change list status.** Lines 1–9 name draft 09 as the base (SHA-256 `1a3a7652…49b5`), protocol draft 06 and its
   diff, and the changes C29, C30, C32 and the §28 rows of C19b, which is what the draft 09 → 10 diff shows (six hunks:
   status, the decisions paragraph, the two §28 rows, C29 and C30, the C30 note, C32).
4. **Findings table draft 04 (checked, not relied on).** Its PV5 locations match draft 06 and the change list: §27.1
   lines 1332–1340, §26 lines 1320–1326, §28 rows lines 1446–1447, C29 line 544, C30 line 574, C32 line 627, OD-P3-119
   line 48.

## Stop (OD-P3-107 item (3))

At 19:59:21 +07, on the S32-a side, I recognised S32a-18 (S32-a report) as a finding about data protection and the
Holdout size, stopped all reads and reported it to the Owner in chat. The PV5 checks of the diff, of C29 and C30 by
reading, and of rows draft 09 had been made; the hash checks of C29 and the §28 rows, the reading of OD-P3-105 and
OD-P3-106 and of the review report lines were made after the Owner's decision. At 20:03 +07 the Owner applied the stop
under item (3) to S32a-18, with the same scope as S32a-1, S32a-13 and S32a-16, and chose option A: continue this
re-check in this session, read-only within the prompt's list, with no read of `src/` or `tests/`, no test and no copy;
finish the remaining checks; write both reports and paste them in full.

## Method, reads, commands and deviations

- Read (Read tool, `sed -n`, `grep -n` on one named file): the prompt; draft 06 headings, lines 5–12, 267–275, 751–790,
  1251–1258, 1318–1341 and 1411–1460, and the draft 05 → 06 diff; the v4 → draft 06 supplied diff (its header lines
  and a hash); change list draft 10 through its draft 09 → 10 diff and lines 56–62, 276–283, 440–446, 544–586; rows
  draft 09 in full and the draft 08 → 09 diff; the findings table draft 04; both re-check 2 reports; the PHASE 3 plan
  rows OD-P3-98, 100, 102, 104, 105, 106 (first 900 to 1 200 characters), OD-P3-107, 108, 113, 114, 115 and §17; the
  journal entries of commits `1a03053` (lines 3268–3359) and `ed32174` (lines 3475–3560); the version 1 review report
  headings and lines 97–100, 139, 205, 212, 260, 356 and 581; `README.md` lines 95–151 only.
- Commands: `shasum -a 256` (with `-c` on a list given by `echo`, and in pipes); the two git forms on the seven
  repository files; `diff -u`, `diff`, `diff` with process substitution; `grep -n`, `grep -c`, `grep -v`; `sed -n` with
  substitutions; `cut`; `tr`; `tail`; `wc -l`; `echo`; `date`; the Write tool for the two reports.
- Deviations: as listed in the S32-a report (same session): one `grep` without `-n` with `$(…)` and `cut -d'|'` to hash
  row cells; the list of every journal heading; one Read of PHASE 3 plan lines 583–617, which showed rows OD-P3-109 to
  OD-P3-112 and §18; the `rtk` hook's reformatting of `wc -l` output (nothing in its folder opened); one truncated
  `diff -u` display re-read with `sed -n`; the git forms in a `for` loop after `cd`; the `grep -n` of the review report
  for "27.1", which showed the first 220 characters of seven uncited lines; one failed `echo ===`. The first five were
  acknowledged by the Owner at 20:03 +07.
- Not read: `data/`, `artifacts/`, `.venv/`, `docs/quyet-dinh-da-chot.md` or any copy, evidence 09, the DEC-060 evidence
  file, A.10, A.14, any file under `src/` or `tests/`, `requirements.txt`, the `rtk` outputs, session transcripts, any
  drafts file not named in the prompt. No `git archive`, copy, branch or test. No file changed except this report and
  the S32-a report, in the new folder `~/CREDIT09-local-drafts/step32-contract-r4/review/`; neither is mirrored to the
  backup repository by me.

## Open questions for the Owner

- PV5-6: the status of §27.2 item 2 at OD-P3-122 (the text proposes APPROVED).
- PV5-15: (a) and (c) before the drafts are committed; (b) when OD-P3-124 is committed, with C12 and the rows' "Codes"
  and "Placement" made to match (see S32a-20).
- Version 5 itself is not blocked by a PV5 finding; whether it is approved and committed while S32-a is stopped is the
  Owner's decision.
