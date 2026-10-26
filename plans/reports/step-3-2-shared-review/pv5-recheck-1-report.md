# PV5 — targeted re-check 1 report (protocol version 5, draft 04)

**Session clock:** re-check started 03:57 +07 on 25/10/2026; review reads stopped 04:15 +07 (see "Stop" below); this
report written from 04:15 +07 on 25/10/2026.
**Reviewer:** a fresh session that wrote none of the reviewed files and did not run the initial review. Subject PV5
under OD-P3-107 item (1) and OD-P3-115; targeted re-check 1 (only the changes since draft 02, and unchanged text where
it bears on them). Findings `PV5-n`; S32-a has its own report and IDs. Nothing here is decided, closed or downgraded by
the reviewer.
**Prompt:** `~/CREDIT09-local-drafts/step32-contract-r2/recheck-prompt-draft-02.md`, SHA-256
`b18860632f10195dc62820d7bd4ab10e0489b82bfc5b94ef9003115df1aab869` (equal to the value the Owner gave), with the
Owner's two edits of 03:56 +07: `<addendum commit>` = `d8063b6e27ede27e8e60a3e74bdfae663eb1150e`; S32-a item 4 reads
OD-P3-123 in rows draft 07.

## SHA-256 checks (`shasum -a 256`, each file by its full path)

| File (under `~/CREDIT09-local-drafts/`) | Expected = recomputed | Result |
|---|---|---|
| `step32-protocol-v5-r1/protocol-phase-3-v5-draft-04.md` | `7b793f6d0f702df1b1bdab5894ca72c7cf31392946eb2f3dbe42eabb827c34dd` | MATCH |
| `step32-protocol-v5-r1/protocol-v4-to-v5-draft-04.diff` | `4b1978bdbfabe53625a0737c7159a7ec61c784a443b339bd6727eb3b1495a2c5` | MATCH |
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-08.md` | `48630c57e2ded01320ef271dc7dae09577244f3a8c1bdca088dc7505f8314d46` | MATCH |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-07.md` | `e0f0d8faccdf0bcd345be1d27183a1234330f708edf0a002dc37bf28ff1d0806` | MATCH |
| `step32-contract-r2/execution-contract-candidate-r2.md` (S32-a) | `e10864fee7c4dfc05e591f55911892d5274be2e01d05c6931481d9b7a2ea1032` | MATCH |
| `step32-contract-r2/execution-plan-candidate-r2.md` (S32-a) | `93d81e87fccae9a2f32d907081c5c2f00aa09de252bf0ae92f23f7e90625403e` | MATCH |
| `step32-contract-r2/findings-handling-table-draft-02.md` | `6374fa7ee5789d9f40b6f24c63705590da79b457fec517b0019f4c80010c1277` | MATCH |
| `step32-contract-r2/ag0-decision-notes-draft-01.md` (S32-a) | `93c34daf6ef134832fe29cc9de24d442405ce072c7769a4e142485babe0c13c0` | MATCH |
| `step32-contract-r1/review/pv5-initial-review-report.md` | `9b1c08e68eda8a0233dc70cccc3cb79b5abbf5c6fa083e9917d0e9d4d2c6a9f3` | MATCH |
| `step32-contract-r1/review/s32a-initial-review-report.md` | `3f63aed78163a8d6dd55da81ed509d273585713ccad2a3f6bbbeea73e35cfd97` | MATCH |
| `step32-contract-r1/execution-contract-candidate-r1.md` | `b195d3c7fd2e5020f310c9ca650bac73d8b268a5e6015960a90fcdb968c7b541` | MATCH |
| `step32-contract-r1/execution-plan-candidate-r1.md` | `f8395895e58bf221af8932e5ab18daf7778bab5fcafd3bd009029a2f36771233` | MATCH |
| `step32-protocol-v5-r1/protocol-phase-3-v5-draft-02.md` | `fdeaafc1eb258a425670ec8bcbab2808a83396cc4ea3d1324d59e37c2a85bbcf` | MATCH |
| `step32-protocol-v5-r1/protocol-phase-3-v5-draft-03.md` | `c9e08696cae5cac74ad48d770160b9435227ddf4fad7c6caca6c555f09a0b983` | MATCH |
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-07.md` | `4339823c083ab08577e5631b3fc7531143438a87d1217a189c9d7a869ca5b400` | MATCH |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-06.md` | `65cce29c10dfcd18cf15bade638457117cb0eca31a4360cec337d8c2f30d112b` | MATCH |
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-06.md` | `52e1ba451eada0f6aefcaea39499daf3e185fd6820f773f97880720dd1533392` | MATCH |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-05.md` | `acbe4f6acf8f2bcbdbf0c0455454a634e5379899e23b607d70aea26958a3a80f` | MATCH |
| `step32-protocol-v5-r1/protocol-phase-3-v4-copy.md` | `d7fdef97a8d26084ae0fd760481760ecb81e08b14d4c4ace28ef43d8bc0d96e4` | MATCH |

Also recorded: the repository `plans/260925-roadmap-phase-0-10/protocol-phase-3.md` =
`d7fdef97a8d26084ae0fd760481760ecb81e08b14d4c4ace28ef43d8bc0d96e4`, equal to the version 4 row of PHASE 3 plan §17
(line 608) and to the v4 copy; last commit of that file `42b080e39ebba114bed1104bac413bcdab994fd9` (= §17 line 608).
Last commit of the journal `d8063b6e27ede27e8e60a3e74bdfae663eb1150e` (= the addendum commit given by the Owner); last
commit of the PHASE 3 plan `884e7dc798d7bafe23ef024a64d115836f8abdb4`. `git diff --quiet HEAD --` exit 0 for each of
the eight repository files of the prompt's read list.

## Verdict

**PASS WITH CONDITIONS** — no MATERIAL and no rule-4 finding. PV5-1 to PV5-8 resolved (PV5-6: the text is in place;
the status itself is the Owner's decision with OD-P3-122, as the Owner decided at 03:41 +07). New: two NON-MATERIAL
findings (PV5-9, PV5-10) and one OBSERVATION (PV5-11).

## Re-check of the initial findings (check 1)

| ID | Class (initial) | Result | Location and evidence |
|---|---|---|---|
| PV5-1 | NON-MATERIAL | RESOLVED | Draft 04 line 9: "version 5 on `<date the text is final>`"; change list C16 (draft 08 lines 293–299) uses the same words and states that the placeholder is filled before the SHA-256 that OD-P3-122 cites is computed. Note: by construction the file the Owner approves differs from draft 04 in that placeholder; a `diff` of the final file against draft 04 showing only line 9 changed would confirm it. |
| PV5-2 | NON-MATERIAL | RESOLVED | Draft 04 lines 1019–1025: "…whose file has SHA-256 `<h>`; such a row is committed before that run; or" and "…; such a row is committed after the BLOCKED comparison of the run it names (item 4 step 9)". Matches T-01 of OD-P3-104 (plan line 568) and the reviewer's remedy; the earlier "committed before the run" in the opening clause is removed (diff lines 86–97). |
| PV5-3 | NON-MATERIAL | RESOLVED | Change list C3 (lines 97–99), C4 sentence-by-sentence sources (lines 116–124), C5 (lines 143–145), C27 (lines 472–495) flag each proposal [P]; draft 04 §27.2 items 25 to 33 (lines 1393–1401), kind "proposal", status "pending approval of version 5 (OD-P3-122)"; pointers in §6.2 line 220 "(§27.2 item 25)", §6.4 line 247 "the details of §27.2 items 26 to 30 are proposals", line 258 "…items 31 to 33…". The two sentences named by the initial review are items 26 and 30. One residual clause: PV5-11 (a). |
| PV5-4 | NON-MATERIAL | RESOLVED | Journal entry of commit `9c09198`, lines 3147–3154: the 01:49 decisions (C20 option (i), the commit order, OD-P3-114 item (5) kept), committed before this re-check (journal last commit `d8063b6`, which follows it). |
| PV5-5 | NON-MATERIAL | RESOLVED | Draft 04 lines 253–254: "in A1 (§21.5) its `source_predictor` is `DAYS_EMPLOYED` and its `kind` is `missing_indicator`" = journal line 3191–3192 (decision 17). The A1 test is in the contract (S32-a report, S32a-12). |
| PV5-6 | NON-MATERIAL | RESOLVED (text); status pending the Owner | Draft 04 line 1370 (item 2: "APPROVED: the rule (OD-P3-86, OD-P3-93); the estimator settings, conditionally approved at AG-4 with the three UD-63 cases open (OD-P3-97); the three cases decided (OD-P3-119)"); UD-66 line 1298 ("item 2 conditionally approved, its condition met by OD-P3-119"); OD-P3-119 (rows draft 07 line 42) "…is approved: that condition is met by this row"; OD-P3-122 (line 45) carries "the status of protocol §27.2 item 2 `<…>`". OD-P3-97 (plan line 550) names no condition for item 2 other than the three UD-63 cases. The cell, the rows and the change list (C22, lines 407–421, `[PENDING OWNER]`) say the same thing. Journal addendum line 3233–3234: decided with OD-P3-122. If the Owner decides otherwise, line 1370, line 1298, the §28 row at line 1432 ("§27.2 item 2 approved") and OD-P3-119 must all change. |
| PV5-7 | NON-MATERIAL | RESOLVED (one wording residual: PV5-9) | UD-66 line 1298, UD-67 line 1316, UD-68 line 1317, §27.2 item 13 line 1381, §28 row line 1435; change list C23 to C25. Agreement with OD-P3-97, OD-P3-105, OD-P3-106: check 4 below. |
| PV5-8 | OBSERVATION | RESOLVED | Draft 04 lines 1273–1274: "…A.6, A.7 and A.4 is recorded in the STEP 3.1 contract as its items A.9 (S2), A.10 (S3) and A.11 (S4)". Verified in `execution-contract-step-3-1.md`: line 194 item 9 "CF-365243 evidence and options (OD-P3-5; slot S2, UD-14)"; line 196 item 10 "Category-frequency evidence (OD-P3-5; slot S3, UD-15)"; line 260 item 11 "CF-H-6.r4 inventory (slot S4, UD-16)"; line 101 "UD-14, UD-16 … A.9, A.11". The Owner-only record A.10 was not read. |

## New findings

### PV5-9 — NON-MATERIAL — the UD-66 row restates item 6 as "checked in STEP 3.2" instead of "NOT VERIFIED until STEP 3.2"
- Check: 4 and 5. Not rule-4 (reasoning below).
- Location: draft 04 line 1298 (UD-66 status cell; change C23, change list lines 427–433).
- Evidence: line 1298 reads "item 6 approved with a verification gate, the library behaviour checked in STEP 3.2
  (UD-50)". OD-P3-97 (plan line 550): "item 6 APPROVED WITH VERIFICATION GATE, the library behaviour NOT VERIFIED until
  STEP 3.2 (UD-50)". §27.2 item 6 of the same draft (line 1374) keeps "library behaviour NOT VERIFIED (UD-50, STEP
  3.2)". "checked in STEP 3.2" can be read as a past fact (already checked). The change list cites OD-P3-97 as the
  source of this cell (lines 430–433) but changes its words.
- Why not rule-4: the controls that act are unchanged and stated elsewhere: UD-50 (line 1293) stays `[AWAITING
  EVIDENCE]; [UNVERIFIED]`, §27.2 item 6 keeps NOT VERIFIED, and the STEP 3.2 card gate (plan line 146) makes a differing
  behaviour BLOCKED. A reader of the UD-66 row alone could misread the status; no gate depends on that row.
- Remedy proposed: use the words of OD-P3-97, for example "item 6 approved with a verification gate, the library
  behaviour NOT VERIFIED until STEP 3.2 (UD-50)"; adjust C23 to match.

### PV5-10 — NON-MATERIAL — §27.1 still says its entries are NOT VERIFIED until the Pha 4 review
- Check: 5 ("no status that is no longer true is left elsewhere in the text").
- Location: draft 04 lines 1331–1333 (§27.1, unchanged from version 4); change list "Considered, not changed", draft 08
  lines 522–524.
- Evidence: line 1331–1333: "its faithfulness to the source is verified by the Pha 4 independent review (OD-P3-91).
  Until then it is NOT VERIFIED against its source by an independent reader." The review report
  `plans/reports/code-review-20261019-step-3-0-protocol-v1-report.md` line 139: "Provenance (§27.1). Table in §5: every
  row of §27.1 (20) compared …; all transcriptions equal their named source except the differences listed (N-07,
  F-01)"; §5 heading at line 97; Addendum 1 §A5 (line 253) "Provenance (§27.1 new rows and §27.2 items 14 to 20)". The
  change list says the outcome "is not stated in the files read for this list" and labels it [V-plan]; the review
  report is in the prompt's read list. The Owner's decision of 03:41 +07 item 1 (journal lines 3224–3227) applies to
  "every line of protocol version 4 whose status is no longer true".
- Remedy proposed: state the outcome with its source (for example "verified by the Pha 4 independent review (OD-P3-91;
  review report §5 and item 9) and, for the rows added after version 1, by its re-checks; the differences N-07 and F-01
  were corrected in version 2 (OD-P3-98)"), with a change entry and the §28 row of PV5-7 extended; or the Owner records
  that the sentence is kept as the rule that applied at the time. Owner's choice.

### PV5-11 — OBSERVATION — small points, none affecting a rule
- (a) Draft 04 line 263, slot S4: "with the same bounds applied to F and V" is not flagged [P] in C5 (change list
  lines 143–145) and has no §27.2 row, whereas the parallel S2 clause "to F and V alike" became item 26. It follows from
  "quantiles of fold-train" (DS-1 decision 4, journal lines 3058–3060) and DEC-029 [I]; the Owner may confirm that
  reading or list it as item 34.
- (b) Draft 04 lines 1363–1365 (§27.2 introduction): "items 14 onward with the approval of the version that carries
  them (UD-72)" now also covers items 25 to 33, whose approval is OD-P3-122; UD-72 is decided. The change list keeps it
  [I] (lines 527–529) and lists it twice ("Considered, not changed", lines 527–529 and 532–533).
- (c) Stale references in the change list draft 08: line 29 "They are recorded in the next journal entry" (now commit
  `c362e75`, rows draft 07 line 51); line 40 "(`od-p3-rows-ds1-draft-03.md`)"; C12 lines 256–258 cite rows draft 06
  (now 07). Rows draft 07 notes (lines 53–55) say OD-P3-119, OD-P3-121 and OD-P3-123 will cite both journal commits "once
  the second is known"; the second (`d8063b6`) is known and the rows do not cite it yet.
- (d) §26 line 1321, "No deviation from this protocol has occurred", is unchanged; whether it is still true after STEP
  3.1 cannot be established from the files read. Not a finding; noted for the Owner.
- (e) Formatting only: draft 04 line 220 is longer than the wrap of its paragraph; lines 247–248 and 255–256 break
  early. No effect on the rendered text or on any rule.

## Checks without finding

1. **Diff against change list (check 2).** A fresh `diff -u` of `protocol-phase-3-v4-copy.md` (= repository version 4,
   same SHA-256) against draft 04, with its two header lines removed, has the same SHA-256 as the supplied diff file
   without its two header lines: `eb852fc6124d79c94e52f36f844ac69659c18ce974d8e94484ccf282fbcf0001`; `diff` of the two
   bodies exit 0; 157 changed lines in 11 hunks. Hunk → change: lines 5–13 C21, C16, C17; 164 C10b; 206 C1, C2, C3,
   C20 (i); 242 C4, C5; 993 C8; 1237 C6, C10a, C7, C26; 1260 C13, C10c, C14, C15, C23, C18; 1288 C24; 1341 C28, C22,
   C25, C9, C27; 1372 C19a; 1390 C19b, C19c. Each new text equals its "New" text in draft 08; no other line changes.
   C11 and C12 are plan changes, outside the diff. Draft 02 → 04 and 03 → 04 diffs were also read: 03 → 04 changes only
   §27.2 items 1, 5, 6, 8 to 12 and the PV5-7 row of §28 (C28), as the addendum (journal lines 3257–3261) states.
2. **Owner decisions (check 3).** C8 = PV5-2 remedy (decision 20, journal line 3196); C16 = PV5-1 remedy; C4 A1
   sentence = decision 17 (line 3191); C22 = decision 18 and 03:41 item 3 (lines 3193–3194, 3233–3234), marked
   [PENDING OWNER]; C23 to C25 = decision 19 (line 3195); C26 = decision 20; C27 = decision 16 (line 3190); C28 = 03:41
   item 1 (lines 3224–3227). C20 (i) text = 01:49 decision 1 (lines 3148–3150), with ", as every missing indicator of
   this section" pointing to the existing rule of §6.2. Gaps: PV5-9 (wording), PV5-11 (a).
3. **No relaxation (check 4).** New BLOCKED clause item 25 (stricter). Status-only changes in C23 to C25 and C28. The
   UD-66 BLOCKED cell ("AG-4 and the protocol commit proposal") becomes "—" after OD-P3-97 and the version 1 commit
   (plan §17 line 607). UD-67 and UD-68 deadlines and BLOCKED cells become "—" after OD-P3-105 and OD-P3-106 (plan lines
   569–570) and AG-5 (journal line 2103: "AG-5 granted on 2026-10-20"). Unchanged and open: UD-13, UD-17, UD-47, UD-50
   (line 1293), UD-58 (line 1309), UD-69 to UD-71, UD-73, S1, S8. Statuses agree: UD-66 with OD-P3-97 (except PV5-9);
   UD-67 = OD-P3-105 ("closed on conditions"); UD-68 = OD-P3-106 ("closed as a MATERIAL deviation with an accepted
   residual risk, on conditions"); item 2 with OD-P3-97 and OD-P3-119 (PV5-6); item 13 with OD-P3-97 ("items 1, 5 and 8
   to 13 APPROVED"), OD-P3-105, OD-P3-106 and OD-P3-119. OD-P3-114 item (5) is unaffected.
4. **C28 (check 5).** Lines 1369 (item 1), 1373 (5), 1374 (6), 1376 to 1380 (8 to 12) confirmed by `sed -n`. Each new
   status agrees with OD-P3-97; items 8 and 9 carry "with their registered definition and fail-closed behaviour"; the
   parts approved before AG-4 keep their words ("principle APPROVED", "principle and safeguards APPROVED", "rules and
   safeguards APPROVED", "the UD-58 folder APPROVED (OD-P3-75)", "location APPROVED (OD-P3-12)", "requirement and held
   status APPROVED"); item 6 keeps "library behaviour NOT VERIFIED (UD-50, STEP 3.2)". A search of draft 04 for
   `PENDING OWNER`, `OWNER DECISION REQUIRED`, `pending approval`, `AWAITING EVIDENCE`, `UD-66`, `UD-67`, `UD-68`,
   `AG-5`, `NOT VERIFIED`, `undecided`, `STEP 3.2 contract`, `version 4`, `AG-4` found no other stale status except
   PV5-10 and PV5-11 (b), (d); the label lines 46–50 and the `[PROTOCOL; UD-66]` provenance labels are definitions, not
   statuses (change list lines 519–521).
5. **Rows draft 07.** OD-P3-121 (line 44) lists exactly the sections the diff changes (header, §6.1, §6.2, §6.4,
   §19.10 item 2, §23, §25, §27.2, §28) and states "no other section changes". OD-P3-122 (line 45) leaves the verdict,
   findings and item 2 status for the Owner. Draft 05 → 07 diff read: OD-P3-119, OD-P3-121, OD-P3-122 changed and
   OD-P3-123 added, as the header states.

## Stop (OD-P3-107 item (3))

At 04:15 +07, while checking S32-a, I recognised new finding S32a-13 (S32-a report): an unmasked read of the existing
tests and of `src/config.py`, in copies that export `tests/` whole, could show values on the never-output list of
`OD31-20` (absolute row counts; directive D9). As the prompt requires, I stopped there and report it to the Owner. Every
PV5 check above was finished before 04:15 +07; after that I made no read and ran no command except `date` and
`shasum` on these two reports. Whether item (3) applies, and to which activities, is for the Owner.

## Method, reads and deviations

- Read (Read tool, `sed -n`, `grep -n` on one named file): the prompt; all files of both tables; the PHASE 3 plan
  lines 1–231, 420–434, 540–618; the journal lines 2975–3266 and line 2103, 2627–2629; the STEP 3.1 contract lines 101,
  194, 196, 260, 410–412, 763 and `grep -n` results; `docs/17` lines 55–57, 86–99; `README.md` lines 95–151 only; the
  review report of version 1, lines 97–100, 139, 253–256 and a `grep -n`. Not read: the DS-1 sheet draft 04, plan r3
  `plan.md` and `phase-04` (not needed for PV5), `execution-plan-step-3-1.md`.
- Commands: `shasum -a 256`; `git log -1 --format=%H -- <file>` (as `git -C <repo> log …`) on the journal, the PHASE 3
  plan and the protocol; `git diff --quiet HEAD -- <file>` on the eight repository files (in a shell `for` loop after
  `cd` to the repository); `diff -u` and `diff`; `grep -n` on single named files; `sed -n`; `tail`; `wc -l`; `date`.
- Deviations: (1) commands outside the prompt's list, used only to format output of allowed commands on allowed files:
  `cut` (once), `echo` (once, it failed), `grep -c` on the diff file, `grep -v` and `grep -n '^@@'` on piped `diff`
  output, `sed -E -n` substitutions to shorten lines, shell process substitution in one `diff`. (2) The session
  environment rewrites shell commands through an `rtk` proxy hook; one `grep -n '^#'` output on the PHASE 3 plan was
  truncated by it and saved to a log under `~/Library/Application Support/rtk/tee/`; I did not open that log; it holds
  only output of an allowed file. Whether the hook kept other outputs is not known to me. (3) No wildcard, no `ls`, no
  `find`, no recursive search; no file outside the read list opened.
- Not read: `data/`, `artifacts/`, `.venv/`, `docs/quyet-dinh-da-chot.md` or any copy, evidence 09, the DEC-060
  evidence file, A.10, A.14, `src/loading.py`, any test file, session transcripts, `journal-entry-addendum-draft-01.md`.
  No test or script run; no file changed except this report and the S32-a report, in the new folder
  `~/CREDIT09-local-drafts/step32-contract-r2/review/`. The reports are not mirrored to the backup repository by me.

## Open questions for the Owner

- PV5-6: the status of §27.2 item 2 at OD-P3-122 (the text proposes APPROVED).
- PV5-9 and PV5-10: whether to correct in draft 05 or to record the reading.
- PV5-11 (a): confirm "with the same bounds applied to F and V" as implied by decision d3, or list it as a proposal.
