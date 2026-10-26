# PV5 — initial review report (protocol version 5, draft 02)

**Session clock:** review started 02:21 +07 on 25/10/2026; this report written from 02:46 +07 on 25/10/2026.
**Reviewer:** a fresh session that wrote none of the reviewed files. Subject PV5 under OD-P3-107 item (1) and
OD-P3-115; initial review. Findings `PV5-n`; S32-a has its own report and IDs.

## SHA-256 checks (`shasum -a 256`)

| File | Expected (prompt) | Recomputed | Result |
|---|---|---|---|
| `step32-protocol-v5-r1/protocol-phase-3-v5-draft-02.md` | `fdeaafc1…85bbcf` | `fdeaafc1eb258a425670ec8bcbab2808a83396cc4ea3d1324d59e37c2a85bbcf` | MATCH |
| `step32-protocol-v5-r1/protocol-v4-to-v5-draft-02.diff` | `aa84e06d…e66f2` | `aa84e06d32d2b9a8188fa3565b43d2e956701b4d06920ead5a26ea3bd09e66f2` | MATCH |
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-06.md` | `52e1ba45…3392` | `52e1ba451eada0f6aefcaea39499daf3e185fd6820f773f97880720dd1533392` | MATCH |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-05.md` | `acbe4f6a…a80f` | `acbe4f6acf8f2bcbdbf0c0455454a634e5379899e23b607d70aea26958a3a80f` | MATCH |
| `step32-contract-r1/execution-contract-candidate-r1.md` (S32-a) | `b195d3c7…b7c541` | `b195d3c7fd2e5020f310c9ca650bac73d8b268a5e6015960a90fcdb968c7b541` | MATCH |
| `step32-contract-r1/execution-plan-candidate-r1.md` (S32-a) | `f8395895…71233` | `f8395895e58bf221af8932e5ab18daf7778bab5fcafd3bd009029a2f36771233` | MATCH |

Also recorded: the prompt file `shared-review-prompt-draft-01.md` = `11b755df616202dae550c7b1b91aa4e67fd761b113367ca9873fbeabe2fae6da`
(the prompt states no value for itself); the repository `protocol-phase-3.md` (version 4) =
`d7fdef97a8d26084ae0fd760481760ecb81e08b14d4c4ace28ef43d8bc0d96e4`, equal to the version 4 row of plan §17 (line 608)
and to OD-P3-104 (line 568); `git diff --quiet HEAD --` exit 0 for the protocol, the PHASE 3 plan and the journal.
OD-P3-114 and OD-P3-115 are committed (plan lines 600–601; last commit of the plan file `884e7dc798d7bafe23ef024a64d115836f8abdb4`),
and their text equals rows 33–34 of `od-p3-rows-ds1-draft-05.md` byte for byte.

## Verdict

**PASS WITH CONDITIONS** — no MATERIAL and no rule-4 finding; seven NON-MATERIAL findings (PV5-1 to PV5-7) and one
OBSERVATION (PV5-8). Nothing here is decided, closed or downgraded by the reviewer.

## Findings

### PV5-1 — NON-MATERIAL — the "Written" row does not match change C16
- Check: 1 and 5.
- Location: v5 draft line 9 (diff lines 8 and 11); change list C16 (draft 06 lines 256–264).
- Evidence: the diff writes "version 5 on `<date of the Owner's final approval>`"; C16 gives the new text as "version 5 on
  `<date the text is final>`". Every other hunk of the diff matches its change C1 to C22 word for word (see "Checks
  without finding"); this one does not. The diff wording also ties the file text to the date of the approval, while
  OD-P3-122 approves a file by its SHA-256 (od-p3-rows draft 05 line 41) and OD-P3-121 fixes the SHA-256 "when the text
  is final" (line 40): if the date is written into the file after approval, the committed file no longer has the
  approved SHA-256 (T5 and M1 would then be BLOCKED, fail closed).
- Remedy proposed: use one wording in C16 and in the file; fill the placeholder before the SHA-256 that OD-P3-122 cites
  is computed (for example the date the text is final, as version 4's clause gives the date written).

### PV5-2 — NON-MATERIAL — T-01 wording for `RUN: NEXT` is ambiguous
- Check: 4.
- Location: v5 §19.10 item 2, lines 1018–1019 (change C8).
- Evidence: "which approves the next U scoring run under the protocol version whose file has SHA-256 `<h>` and is
  committed before that run". Read naturally, "and is committed before that run" belongs to the relative clause "whose
  file has …", so it says that the protocol version is committed before the run, not the approval row. OD-P3-104 T-01
  (plan line 568): "'committed before the run' applies to a `RUN: NEXT` approval". The approval check partly covers the
  gap (item 4 step 2, lines 1032–1034, reads the plan only at a clean `HEAD`), so no false PASS follows, but the sentence
  that T-01 was meant to make exact is still open to two readings.
- Remedy proposed: for example "…under the protocol version whose file has SHA-256 `<h>`; such a row is committed before
  that run; or".

### PV5-3 — NON-MATERIAL — proposals carried under `[OWNER-DECIDED]` labels; two not flagged in the change list
- Check: 2.
- Location: v5 lines 217–222 (C3 + C20), 247–254 (C4), 256–263 (C5); change list C4 source note (lines 98–103).
- Evidence: the change list flags as proposals the C3 clause "a behaviour that differs is BLOCKED", the C4 sentences
  "exact match only", LR and trees, and the C5 order, "non-missing values of F" and quantile-method delegation. Two
  sentences of C4 add rules and are not flagged: "applied inside the preprocessing pipeline of every branch before any
  step fitted on F, to F and V alike; it is fitted on nothing" (DS-1 decision 3, journal lines 3053–3057, says only
  "inside the preprocessing pipeline") and "The STEP 3.2 contract names the indicator column". In the protocol text each
  of these paragraphs carries a single `[OWNER-DECIDED]` label, and no §27.2 row is added for them, whereas versions 2
  to 4 listed each implementer proposal in §27.2 with kind "proposal" and a status (items 14 to 24, lines 1378–1388).
  OD-P3-116 and OD-P3-117 adopt the text "as protocol version 5 §6.4 states" (draft 05 lines 35–36), so the labels become
  true only through the Owner's text approval.
- Remedy proposed: flag the two sentences [P] in the change list; either keep the labels and let the Owner's approval
  of OD-P3-116 to OD-P3-119 and OD-P3-122 adopt every sentence knowingly, or mark the proposals `[PROTOCOL; …]` and add
  §27.2 rows for them. Owner's choice.

### PV5-4 — NON-MATERIAL — C20 option (i) and the commit order rest on decisions not yet in a confirmed record
- Check: 2.
- Location: v5 lines 220–222; change list C20 (lines 338–356); OD-P3-119 (draft 05 line 38); draft 05 notes line 46–47.
- Evidence: the last journal entry (2026-10-25, lines 3100–3130) records the decisions of 00:37 and 01:10 only. C20
  option (i) (case 3 classified binary 0/1) goes beyond DS-1 f1 (journal line 3071: case 3 "kept; the protocol §6.4 row
  settles it and is unchanged") and is cited to the Owner's decision of 01:49, which draft 05 says will be recorded "in
  the journal entry that goes with the commit of protocol version 5". I could not verify from the allowed files that
  option (i) was chosen. OD-P3-108: an entry on which a step depends has no effect until committed, and that commit
  precedes the step.
- Remedy proposed: the Owner records the 01:49 decisions (C20 option (i); the commit order; OD-P3-114 item (5) kept)
  in a committed journal entry before OD-P3-119 and version 5 are approved.

### PV5-5 — NON-MATERIAL — the tree-branch S2 indicator has no stated place in the A1 column map
- Check: 2 and 3 (completeness of the decided text).
- Location: v5 line 252 ("For RF, XGBoost and LightGBM it is one more binary predictor"); §21.5 A1, lines 1174–1189.
- Evidence: A1 requires for each transformed column a `source_predictor`, "the predictor of the frozen contract the
  column derives from", and a `kind` among `numeric`, `missing_indicator`, `one_hot`, `woe`; constraint (2): "every row
  has exactly one `source_predictor`, an eligible predictor of the run's configuration". Neither the S2 paragraph nor
  §21.5 says that the new tree column maps to `DAYS_EMPLOYED` or which `kind` it has; "one more binary predictor" can be
  read as a new predictor outside the frozen contract. The choice would fall to the implementer and changes the
  aggregation to the original predictor that UD-58 relies on.
- Remedy proposed: one sentence, for example "In A1 its `source_predictor` is `DAYS_EMPLOYED` and its `kind` is
  `missing_indicator`" (or another `kind` the Owner names), with the STEP 3.2 A1 test covering it.

### PV5-6 — NON-MATERIAL — the status of §27.2 item 2 after its condition is met is not stated
- Check: 3 and 5.
- Location: v5 line 1366 (change C22).
- Evidence: the cell now reads "CONDITIONALLY APPROVED: the rule approved (OD-P3-86, OD-P3-93); estimator settings
  OWNER DECISION REQUIRED at AG-4 (UD-66); the three cases of §6.2 decided (OD-P3-119)". OD-P3-97 (plan line 550) set
  the AG-4 status "item 2 CONDITIONALLY APPROVED, the three UD-63 cases open". With the cases decided, neither the
  cell, OD-P3-119 nor OD-P3-121 says whether item 2 (which includes the estimator settings `SimpleImputer`,
  `StandardScaler`, `MissingIndicator` of §6.2, lines 195–198) is now approved. STEP 3.2 implements these settings.
- Remedy proposed: the Owner states the resulting status (approved, or still conditional on a named condition) in
  OD-P3-119 or OD-P3-122, and the cell says the same.

### PV5-7 — NON-MATERIAL — other statuses that are no longer true are left unchanged
- Check: 5.
- Location: v5 §25 UD-66 (line 1294), UD-67 and UD-68 (lines 1312–1313); §27.2 item 13 (line 1377); change list
  "Considered, not changed" (lines 381–387).
- Evidence: UD-66 shows items 1, 5, 6 and 8 to 13 "[PENDING OWNER]", BLOCKED "AG-4 and the protocol commit proposal";
  OD-P3-97 decided them at AG-4. UD-67 and UD-68 show "[PENDING OWNER]", deadline AG-5; OD-P3-105 and OD-P3-106 (plan
  lines 569–570) decided them on 2026-10-20, and AG-5 was granted that day (journal heading, line 2103). Item 13 still
  reads "for UD-63 (residual), UD-66, UD-67 and UD-68 OWNER DECISION REQUIRED at AG-4". The Owner's decision of 00:37,
  item 4 (journal lines 3113–3115): "Where a line of protocol version 4 records the versions of the file or a status that
  is no longer true, version 5 updates it: …" then names the lines found. Version 5 updates UD-72 only. The change list
  discusses item 13 (kept as the AG-4 status) but not the UD-66, UD-67 and UD-68 rows.
- Remedy proposed: the Owner states whether item 4 covers these rows; if so, update them with a §28 row; if the list
  of item 4 was exhaustive, record that reading.

### PV5-8 — OBSERVATION — evidence numbering in §23 has no mapping
- Location: v5 lines 1261–1263 ("STEP 3.1 A.6", "A.7", "A.4"); `docs/17` lines 91 and 96 (A.11, A.9) and lines 20,
  205 (A.10); DS-1 sheet draft 04 lines 169–172.
- Evidence: the DS-1 sheet expected that "protocol v5 and the `OD-P3-n` rows cite one of them, with the mapping"; neither
  gives it. Traceability only; the slots are decided.
- Remedy proposed: none required; a mapping line could be added if a version is made for other reasons.

## Checks without finding

1. **Diff against change list.** The supplied diff body equals a fresh `diff -u` of the committed version 4 file
   (SHA-256 above) against the v5 draft (both bodies SHA-256 `6f3b1c1e765e7a8236ce472582c8a8d846fe931c469bd842b15f57c9226780af`;
   115 changed lines each). Each hunk maps to one change: C21 and C16 (with PV5-1) and C17 (header); C10b (§6.1); C1, C2,
   C3 with C20 (§6.2); C4 and C5 (§6.4, after line 245); C8 (§19.10 item 2); C6, C10a, C7 (§23); C13, C10c, C14, C15,
   C18 (§25); C22 and C9 (§27.2); C19a to C19c (§28). No other line changes. C11 and C12 are plan changes, not in the diff.
2. **Owner decisions.** C1, C2, C3 (first sentence), C4 core, C5 core, C6, C7, C13 to C15 state DS-1 decisions 3, 4, 5
   and 7 (journal lines 3053–3074); C10 states `c_min` = 50 (journal line 3119); C9 and C18 state OD-P3-104 and the
   00:37 decisions (journal lines 3111–3115). Gaps: PV5-3, PV5-4.
3. **BLOCKED clauses and other controls.** Removed only where S2, S3, S4 and UD-63 settle them: §6.2 (v4 lines 218–220),
   §23 S2–S4, §25 UD-14 to UD-16 and UD-63, §27.2 item 2. The UD-72 BLOCKED cell ("the commit of version 4 and AG-5")
   becomes "—" with both conditions met (plan §17 line 608; journal line 2103): not a relaxation. Unchanged and open as
   before: S1 (line 1260), S8 (line 1267), UD-50 (line 1289), UD-58 (line 1305), UD-60 (line 1306), UD-71 (line 1297); the
   §6.4 row for an entirely missing predictor ("verified in STEP 3.2", line 236); §17.2 check 6 (line 771).
4. **T-01, T-04, N-02.** T-04 (item 24, line 1388) reads as OD-P3-104 states. T-01: see PV5-2. N-02 (review report
   line 66): version 5 states that the §6.4 row settles case 3 (line 215) and how case 3 and its all-ones indicator are
   classified (lines 220–222), so the required action is met, subject to PV5-4.
5. **Record of versions.** "Version" 5 (line 8), "Changes from version 1" with OD-P3-121, §25 UD-72, §27.2 items 14 to 24,
   §28 paragraph and rows are consistent with one another and with OD-P3-104 and OD-P3-121. Gaps: PV5-1, PV5-7.

## Method, reads and deviations

- Read: the four PV5 files; the PHASE 3 plan (lines 1–439 and 546–618); the journal (headings, lines 2981–3130); the
  version 1 review report (lines 60–71 and a search for N-02/UD-63); `docs/17` (lines 86–99 and a search); the DS-1
  sheet draft 04; for S32-a, the files listed in that report. Commands: `shasum -a 256`; `git log -1 --format=%H -- <file>`
  and `git diff --quiet HEAD -- <file>` on the protocol, the plan and the journal; `diff -u`, `grep -n` (single named
  files, never recursive), `sed -n`, `tail`, `wc -l`, `ls -la` (one folder), `date`.
- Deviation: my first hash command used a wildcard on `~/CREDIT09-local-drafts/step32-contract-r1/` and so also hashed
  `report-bundle-2026-10-25.md`, a file outside the "You may read" list (SHA-256 `0c926b822723b0a2f5490fa473cc8933f11c9f3a5a8b76fba83cff3e61c35fca`);
  `ls -la` of that folder showed its name. Its content was not displayed, read or used.
- Not read: `data/`, `artifacts/`, `.venv/`, `docs/quyet-dinh-da-chot.md` or any copy, A.10, A.14, `src/loading.py`,
  session transcripts. No test or script run; no file changed except this report and the S32-a report.

## Open questions for the Owner

- PV5-3: keep the single `[OWNER-DECIDED]` labels (adopted by text approval) or split out the proposals?
- PV5-6 and PV5-7: which statuses version 5 should state.
