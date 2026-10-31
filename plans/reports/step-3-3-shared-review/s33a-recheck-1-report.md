# Re-check 1 of S33-a: STEP 3.3 contract, plan and rows drafts 07 (report draft 01)

**Status:** reviewer's report, no authority; written in a fresh session on 2026-11-01, `date` before the write:
00:57:16 +07. Subject S33-a under OD-P3-107 item (1): this is its first targeted re-check, of the STEP 3.3 execution
contract draft 07, its plan draft 07 and the PHASE 3 rows draft 07 (OD-P3-133 to OD-P3-136 and the UD-71 frame), against
the report of S33-a (draft 01) and the Owner's decisions C33-Q28 to C33-Q42 (sheet C33 draft 09) and the answers of
00:22 +07 (sheet C33 draft 10). The reviewer reviews only: nothing was edited, staged, committed, pushed, merged or
switched; no test, repository code, draft-folder code or library was run; no network access. New findings take the IDs
S33a-21 onward; the classes and rule-4 marks are the reviewer's.

## 1. Verdict and summary

**Verdict: FAIL.** S33a-2 to S33a-5 are RESOLVED; S33a-1 is PARTLY RESOLVED: its read path, check location and
reference source are now right, but the means of computing the hash that the check compares is not granted and its
guard is narrower than PHASE 3 plan §11 item 2 (new finding S33a-21, MATERIAL, rule-4). S33a-6 to S33a-20 are RESOLVED.
New: one MATERIAL rule-4 finding, three NON-MATERIAL, three OBSERVATIONS.

| ID | Status or class | Rule-4 | Short statement |
|---|---|---|---|
| S33a-1 | PARTLY RESOLVED | yes (reviewer) | read path, check location, reference: resolved; the hash function's means and guard open as S33a-21 |
| S33a-2 | RESOLVED | yes (reviewer) | STEP 3.3 records folder; U-7 verbatim; "run records" for `artifacts/` only; stop in §Q |
| S33a-3 | RESOLVED | yes (reviewer) | M10 as the remedy, verbatim; G-a on M10 PASS |
| S33a-4 | RESOLVED | yes (Owner) | timing-run launcher and its timing record in Pha 1; readable by the committed scorer unchanged |
| S33a-5 | RESOLVED | yes (Owner) | Q-7 added; runtime form check as second layer; UD-71 frame |
| S33a-6 to S33a-20 | RESOLVED | no | each as decided (§4) |
| S33a-21 | MATERIAL | yes | the hashing function of §A item 1.9: no granted means to identify it; stop narrower than plan §11 item 2 |
| S33a-22 | NON-MATERIAL | no | the evidence-09 command: the file's SHA-256 input falls outside its exception and §Q stop; the value's handling unstated |
| S33a-23 | NON-MATERIAL | no | the timing record across the runs: place, one entry per job, source runs not fixed |
| S33a-24 | NON-MATERIAL | no | AG-0 asks for every PENDING decision of §0 but OD32-38; D10 and D11 stay PENDING |
| S33a-25 | OBSERVATION | no | §A item 1.9 test "another order" has no expected outcome; sort step unstated |
| S33a-26 | OBSERVATION | no | §F.3: exactly two hours lies in two bands |
| S33a-27 | OBSERVATION | no | four statements not supported by items B and C of this re-check |

## 2. Checks before the re-check

- First command, run alone: `wc -l` of the PHASE 3 plan and the protocol: 648, 1586, last line `total` (no `Σ`); exit 0
  as stated.
- SHA-256 of every file of items A and B (19 files) and of the ten files of item C, these by `git show main:<exact file>`
  in one `python3 -I` command: each equal to the prompt's value (exit 0). `git log -1 --format=%H main -- <file>`:
  protocol `6e5fa7a3…194d`; PHASE 3 plan `69a456ae…d506`; STEP 3.2 contract `4763078e…452a`; `docs/18` `7d04ff90…4519`;
  S32-b report `ed288a1d…57c`; `fold_procedure.py` `1dd8c139…399f`; `runner.py` `5c4db9df…d652`; `scorer.py` and
  `artifacts.py` `011030de…4f86`; `pipeline_onehot.py` `1cc56c55…042fcf2d`.
- The two evidence files, one `python3 -I` command, `git show main:` as a subprocess, parsed in memory, no copy written,
  no SHA-256 computed, printing only: evidence 09 `membership.hashes.development_ids` exists and is 64 lowercase hex:
  **yes**; its `params.ordering`: **"SK_ID_CURR ascending"**; evidence 14 `membership.hashes.value.development_ids`
  exists and equals the first: **yes**; its `checks.development.keys_equal_membership`: **"PASS"**. Last commits:
  evidence 09 `4791de8c9a5614aaeec9b760b57294c82faefc48`, evidence 14 `80a57190081420dca6258208037ddc79fb5a84d6`.
  No hash value, identifier, count or other number of either file was printed.
- Every exit status as stated before its command. Searches only with `grep -F` (three times, on the session's copies)
  and `python3 -I`, no repetition bound.

## 3. Method and limits

Read in full: the three drafts 07; the S33-a report; decision sheets C33 drafts 09 and 10; sheet C33 draft 07 lines 1 to
75. Read in part: sheets C33 drafts 02, 04, 05, 08 and `decision-sheet-2026-10-29-v7-draft-08.md` (the lines that the
drafts cite, found by search); the Pha table §4 (lines 245 to 270) and the lines of its M table found by search; the
protocol §9.6, §17.2 to §17.6, §19.5 to §19.14, §21.1 to §21.4, §22, §23, §25; the PHASE 3 plan §11 (lines 298 to 319)
and rows OD-P3-89, -107, -114, -115, -123; the STEP 3.2 contract lines 130 to 134, 408 to 435, 580 and the lines found by
search; `runner.py` lines 1 to 40, 100 to 139, 185 to 309, 795 to 945; `scorer.py` the function list and lines 200 to
354, 355 to 549. Diffs of drafts 05 and 06 against drafts 07 in the session's temporary folder. Hashed and not read:
sheet C33 drafts 02 to 08 outside the lines above, `docs/18` (searched for row numbers only), the S32-b report, `fold_procedure.py`, `artifacts.py`,
`pipeline_onehot.py`, draft 06 of the contract and plan (the rows draft 06 diff read). `src/pipeline/` was not read (not
granted): the clause of §A item 1.9 is judged on its text and the reads available.

## 4. Status of S33a-1 to S33a-20

Lines are those of drafts 07 (contract unless named).

| ID | Status | Evidence |
|---|---|---|
| S33a-1 | PARTLY RESOLVED | Read path and check location: §0 59, §A 1.7 116-120, §F 313-314, §F.4 390-391 and 394, §G 401-405, rows 36, plan 46 say the parent of each run calls `splits.load_development` once and checks before any fold-job, the children get rows by pipe and never import `splits`; this matches `runner.py` 11-12, 270-303 (import inside the parent function, 280-281), 797-818 (rows sent to the child on standard input) and 126-129 (the child imports `src.models.runner`). Reference: §F.4 392, §A 2.6 160-164: the pinned hash; the key-only reads (§2) confirm the four facts the drafts state. Obtaining it: one command outside any run, never in an implementer session: consistent with OD-P3-89 (plan line 542). Open: the function that computes the comparable hash is not identifiable by any granted read and its guard is narrower than plan §11 item 2 (S33a-21); the command's outputs (S33a-22). The remedy's condition "shows that obtaining it reads nothing outside the registered path" is met for the pinned value, not for the comparison hash |
| S33a-2 | RESOLVED | §0 76; §F "Create (outside the repository)" 304; §A 2.5 151-152; §F.2 item 8 351-352, 360; §Q 449; §R.1 480; U-7 534 quotes C33-Q25 (a) word for word as sheet C33 draft 04 line 75 gives it; "run records" now names only the untracked files under `artifacts/` (151, 316, 351, 360, 534; plan 47-48) |
| S33a-3 | RESOLVED | M10 264 is the report's remedy word for word, with "(C33-Q31; S33a-3)"; on failure "a halted stage 1 makes M10 BLOCKED, and it goes to the Owner"; G-a 239 "M10 PASS and the stage-1 gate report", on failure "no stage 2"; plan Pha 4 47 |
| S33a-4 | RESOLVED | §A 2.6 157-172; §0 71-72; plan 44, 47-48; §T 506-508. Stages 1 and 2 and a relaunch; inputs named with sources: split file, pinned hash (file, key, file SHA-256), evidence-16 pin, `1e-15` (`run_fold_jobs` default `0.0`, `runner.py` 867; allowed range up to `1e-9`, 877-878), accepted-case list, `cross_version_change`; tests on synthetic data; S33-c. The record across the runs is readable by the committed scorer unchanged (F.6). Details left open: S33a-22, S33a-23 |
| S33a-5 | RESOLVED | §A 1.7 116-120; §F.1 L-4 336; §F.2 346-350 (Q-7, "a 'no' is BLOCKED"); §F.4 393; §Q 446; rows 36; plan 44, 46. The second layer exists in the committed code (`development_form_problems`, `runner.py` 232-267, applied at 284-288) |
| S33a-6 | RESOLVED | §0 57; §F.3 371, 375-376 = C33-Q35 (sheet 09 line 36); see S33a-26 |
| S33a-7 | RESOLVED | M16 270 without the record-only commit; AG-4 243 allows it |
| S33a-8 | RESOLVED | M5 259 as the remedy; §A 6 191-192 |
| S33a-9 | RESOLVED | §0 54 "on the merged code, checked before each run launch by M8"; §A 4 177; §E 291-292; M1 255 "on `main` only after" AG-1; M8 262 before each launch (Pha 4, 5, 7, 8); §Q 450; plan 47-51 |
| S33a-10 | RESOLVED | §A 1.4 106-108 (check after each fold-job, halt at the first violation, tests); §F.4 395; protocol §19.8 (line 1050), §19.13 (1170-1171). Today `storage_violations` is computed once after the loop (`runner.py` 940): Pha 1 work |
| S33a-11 | RESOLVED (decision recorded) | §0 73; §A 2.3 144-147; plan 44; matches `scorer.py` 345-347 and 479-480; stricter than §19.10 item 5 allows, so fail-safe |
| S33a-12 | RESOLVED (decision recorded) | §0 75; §A 1.6 112-115; §21.3 (1222-1223) for the timing run; §19.10 item 1 (1078-1080) has the U scoring run persist the U-job predictions; the word "only" is the Owner's decision C33-Q39 (a), not protocol text |
| S33a-13 | RESOLVED | rows 21 item (5) and 22 item (4): "data protection (the Holdout included), on leakage or on stop conditions" |
| S33a-14 | RESOLVED | §A 1.3 103-105; §0 70; §R.1 483 |
| S33a-15 | RESOLVED | §0 74; §A 1.1 89-90 (row C reading); §A 2.4 148-150; §A 11 208; AG-0 235; U-15 539 |
| S33a-16 | RESOLVED | §A 2.5 153-156 (labelled assumptions with source, `[PROPOSED]`); plan 48; §19.6 (1029-1030) defines start-up |
| S33a-17 | RESOLVED | titles line 1 of each file read "(draft 07)"; status lines name drafts 06 and 07; sources checked: sheet 02 line 12 (C33-Q1 to C33-Q15), sheet 04 line 15 (C33-Q16 to C33-Q24), sheet 05 lines 13-14 (C33-Q25, 21:45), sheet 07 lines 10-20 (23:08, 23:12, C33-Q26) and A.4 53-62 (byte-equal, K-7), sheet 08 line 13 (C33-Q27), v7 sheet 08 line 30 (M1 at 23:07); "14 to 19" = Pha table lines 252-254 (5–7, 6–8, 3–4). See S33a-27 |
| S33a-18 | RESOLVED | §A 1.1 90-92 against protocol §9.6 (505) and §17.2 (808, 813-814); §F "Modify" 303 |
| S33a-19 | RESOLVED | rows 23 ("The rounds of S33-a held before the commit of this row count toward its limit"); §H 415 |
| S33a-20 | RESOLVED | §T 515-518 against the Pha table lines 268-270: L3 "Pha 7 to 9" there is stage 2, S1 and the U scoring run, now Pha 5 to 7; L3 drafting only, citing §23 (line 1337); §C 233-245 with verifier and failure columns |

## 5. New findings

### S33a-21 — MATERIAL, rule-4 (data protection; a registered rule): the hashing function of §A item 1.9

- **Where:** contract §A item 1.9 (lines 126-131); §F.4 "Identifier check" (391); §Q (452); M2 (256); plan Pha 1 (44)
  and risks (99-100); rows UD-71 frame (36, the placeholder "<the function and its module, as the Pha 1 proof names
  them>").
- **Evidence (a), no granted means:** §A 1.9 has the Pha 1 proof name "the very function the sealing step used" and
  its module, and the runner call it. The implementer reads existing code under `src/` only through the structure view
  (never-read list 322-323; §F.1 L-4 336: `splits.py` module-level statements, the signature of `load_development`
  through Q-4, its return form through Q-7; §F.2 G-2 368: module-level mode). The STEP 3.2 contract says the
  module-level mode shows "nothing from a function, method, nested function, lambda or decorator body" (line 414) and
  that the structure view "does not show the names or the signatures of functions and classes" (OD32-14, line 580).
  The fixed questions Q-1 to Q-7 ask about no other function (STEP 3.2 contract 425-433; draft 07 346-350). The
  evidence file of the sealing step is closed to implementer sessions (319-320). No item says who identifies the
  function, its signature or the form of its input (identifier dtype, order, serialisation), and no question puts them
  to the Owner. A Pha 1 proof that names the function cannot be written from a granted source: Pha 1 can only stop or
  read outside §F.
- **Evidence (b), the guard:** PHASE 3 plan §11 item 2 (lines 304-306): "the runner calls `splits.load_development`
  only and never a seal function of the same module; a static scan of new code for the seal markers and for any other
  loader call". The stop of §A 1.9 and §Q 452 covers one case only: the module is `splits`. A function of the sealing
  step held in another module (a module of the sealing step, or one that imports `splits` or a loader at module level)
  is not stopped by the clause, though it may be a seal function in the sense of §11 item 2 or carry seal markers. M2
  (256) passes when "the runner calls only `splits.load_development`", which a call to that function contradicts.
- **Evidence (c), the children:** each fold-job child imports `src.models.runner` (`CHILD_ENTRY`, `runner.py` 126-129);
  `splits` stays out of the children only because the parent imports it inside `load_development_rows` (280-281). The
  clause does not require the new import to stay inside that parent-only function, nor a test that a child's import
  closure excludes the module; a module-level import in `runner.py` would load that module, and what it imports, in
  every child, against §F.4 "never import `splits`" if it imports `splits`.
- **Origin:** the "function the sealing step used" and "not rewritten" are the Owner's words in the answer to C33-Q29
  (a) (sheet C33 draft 10 line 20); the stop is sheet 10 A.4 (lines 37-41), which states that its session could not see
  where the function lives.
- **Why MATERIAL and rule-4:** the clause decides which code of the sealing step a run's parent may import and call,
  with no granted means to identify it and a guard narrower than §11 item 2; it can affect data protection, the
  Holdout included, and a registered runner rule; and the Pha 1 work it plans cannot be done inside §F.
- **Remedy (the Owner decides):** (1) the source of the function's identity and call form, before AG-0 or at a stop of
  Pha 1 answered by the Owner: for example the Owner (or the advisory session as the Owner directs, under a granted
  read) names in a confirmed record the function, its module and its input form, and the proof writes them for a new
  fixed question (Q-8) answered yes or no by the Owner; (2) the stop widened: Pha 1 stops for the Owner if the module
  holds any seal function, is flagged by `access_scan` for seal markers or loader calls, or imports `splits` or a
  loader at module level, not only when it is `splits`; M2 worded to match; (3) the import placed inside the
  parent-only load function, with a test that a fold-job child's import closure does not hold the module; (4) if no
  such function can be called within (2), the Owner chooses between a reimplementation of a definition that the Owner
  confirms (a change of the "not rewritten" clause of C33-Q29 (a)) and option (c) of C33-Q29 (sheet 09 line 66).

### S33a-22 — NON-MATERIAL: the command on evidence 09 against its exception and stop; the value's handling

- **Where:** §A 2.6 (160-164); never-read list (319-320); §Q (451); §F.4 "Reference" (392); rows UD-71 frame (36).
- **Evidence:** §A 2.6 gives the pinned hash with three source items, the file, its key "and the SHA-256 of that file
  at the base commit", the value "obtained before the run by one command that prints only that key". The exception
  allows "the one command of §A item 2.6 that prints only the key named there"; §Q stops on "any opening of evidence 09
  other than the one command …, or an output of it beyond its key". The file's SHA-256 is computed by reading the
  file, so it needs a second opening or an output beyond the key: each is a §Q stop. Nor is it stated where the printed
  value may be written: the launch command (checked by the advisory session), the run manifest, the proofs and day's
  sheets of the STEP 3.3 records folder, which is backed up (U-7) after a scan that counts 64-hex tokens (sheet 10 line
  23); the report tool prints "equal or different only" (391). OD-P3-89 (plan line 542) bars the implementer; the
  exception lets the Owner or the advisory session run the command and keeps implementer sessions out (163-164, 320):
  consistent, given that the drafting session, which acts as the implementer of these drafts, does not run it.
- **Remedy:** one command that prints exactly two things, the key's value and the file's SHA-256 at the base commit,
  with the exception and the §Q stop worded to those two; a statement of where the value may be written (for example
  the launch command and the run manifest only) and where it is never written (the STEP 3.3 records, evidence 19 and
  `docs/19`, which name its source and the file's SHA-256 only).

### S33a-23 — NON-MATERIAL: the timing record across the runs

- **Where:** §A 2.6 (168-172); §0 (72); plan Pha 1 (44).
- **Evidence (`scorer.py` at `main`):** `main` reads the record as `<--timing-run-directory>/<MANIFEST_NAME>` and needs a
  JSON object (499-503, 527, 531); `timing_evidence_complete` (251-273) and `_hashes` (276-285) group the `fold_jobs`
  entries by job kind, model and fold and fail when a U job of folds 0 to 4, or a U or pilot job of folds 1 to 4, has
  other than one entry; `_has_timing_record` (221-228) needs `total_seconds` and `child.stages.preprocessing_fit` as
  floats; `_scoring_manifests` (506-513) reads every manifest of the scoring runs directory and keeps those whose
  `run_kind` is the U scoring kind; extra keys of an entry are ignored. The drafts fix none of: the record's directory
  and name (the `run_id` forms of §0 line 76 are `step33-timing-<nn>` and `step33-uscoring-<nn>`), its `run_kind`, the
  one-entry-per-job rule, and that entries come only from runs whose manifests show `halted` false and empty
  `storage_violations` (for stage 1, the run that passed M10). Entries of a halted run beside its relaunch duplicate
  jobs and fail closed ("timing-evidence-missing"); a stage-1 run halted at its last re-run pair after all five U jobs
  completed would give complete fold-0 entries, with only G-a between it and the record.
- **Remedy:** fix the directory and file name, the `run_kind`, the one-entry rule and the source rule (the launcher
  refuses a manifest with `halted` true or non-empty `storage_violations`, and a stage-1 manifest other than the one the
  G-a decision names), with tests on synthetic manifests, in the scope of S33-c.

### S33a-24 — NON-MATERIAL: AG-0 and the PENDING items D10 and D11

- **Where:** §C AG-0 (235); §0 (81); U-6 (533).
- **Evidence:** §0 81: "D10 (27 December), D11 (Streamlit fallback, rubric) | **PENDING**; not commitments of this
  contract". AG-0: "the PENDING decisions of §0 taken, the OD32-38 wording excepted (C33-Q42 (a))". U-6 of draft 05
  read "none left in §0 and §F.3 but D10 and D11"; U-6 of draft 07 reads "left: the OD32-38 wording (U-15), which does
  not hold AG-0". Read as written, AG-0 waits for D10 and D11, or is granted against its own text.
- **Remedy:** AG-0 also excepts D10 and D11, as not commitments of this contract; U-6 lists them as left, not holding
  AG-0.

### S33a-25 — OBSERVATION: the "another order" test of §A item 1.9

- **Where:** §A 1.9 (126-131); §F.4 (390-391).
- **Evidence:** the check hashes the identifiers "in the pinned order (`SK_ID_CURR` ascending)"; the rows arrive in "the
  Development order of `splits.json`" (390); evidence 09 gives the order "SK_ID_CURR ascending" (§2). The drafts do not
  say whether the parent sorts before hashing (another load order gives "equal") or hashes as loaded ("different"), or
  whether the two orders coincide; the test "another order" has no expected outcome.
- **Remedy:** state the sort step and the expected outcome of each of the four tests.

### S33a-26 — OBSERVATION: the two-hour edge of §F.3

- **Where:** §F.3 (375-376).
- **Evidence:** "64 minutes up to two hours" and "2 to below 4 hours" both hold exactly two hours; C33-Q35 gives "2–4 h"
  (sheet 09 line 36). The report tool needs one rule.
- **Remedy:** "64 minutes to below two hours" for stage times and the projection, the fold-job row keeping "the timeout
  reached"; or a statement that two hours falls in "2 to below 4 hours".

### S33a-27 — OBSERVATION: statements not supported by items B and C

- The SHA-256 `2811717178540c0c760453e0fa7d57833e0996e4bde8625a22246f7e38979d0d` and the content of
  `execution-plan-phase-3-v7-commit-1-draft-01.md` (contract 494-496; rows 9-12): that file is in neither item; sheet 07
  A.4 (59-62) supports only its comparison with the plan at `main`.
- "decision sheet C33 drafts 06 A.4" (contract 496): sheet 06 is not in item B; sheet 07 A.4 supports the same claim.
- The model rows "at `main` `0b6031e2aac50e7d5e2f2667c61fe93bfd22cd3f`" (rows 15-16): OD-P3-114, -115 and -123 are in the
  plan at `main` (lines 600, 601, 609, last commit `69a456a`); the commit named is not checkable with the git commands
  allowed.
- §F.4 "No load-only run | a failed identifier or form check stops the run before its first fold-job (C33-Q8 (a))"
  (397): draft 05 gave C33-Q8 (a) another content ("stage 1 halts on the first BLOCKED fold-job"); C33-Q8 (a) is in sheet
  C33 draft 01, not in item B. Nothing is relaxed: a BLOCKED fold-job still halts the run (protocol §19.5 line 1011,
  §19.13; §Q 442-445; `runner.py` 911-913).

## 6. Outcome by item of F

| F | Outcome |
|---|---|
| 1 | §4: S33a-1 PARTLY RESOLVED; S33a-2 to S33a-20 RESOLVED |
| 2 | Diff 05 to 07: contract 50 hunks (+164, −91), plan 8 (+23, −18), rows 4 (+10, −9); 06 to 07: 22, 7, 4 hunks; the rows OD-P3-133 to -136 unchanged from 06 to 07. Each change traces to C33-Q28 to C33-Q42, the answers of 00:22 +07 or status lines. Controls relaxed, each by the Owner's decision: the never-read entry of evidence 09 now has one exception (319-320; C33-Q29 (a)), bounded by who, when and what it prints, its wording S33a-22; M5 (259; S33a-8, C33-Q38). Words removed with no effect: AG-0 no longer names "`[CHƯA CHỐT]` items", and none remains (only the label, 25, and U-6, 533). Not relaxed: the identifier check moves from a set comparison to a hash comparison with the duplicate check, which is set equality given no duplicate and a fixed order; draft 05's "in every fold-job" described a check the code never ran (`runner.py` 11-12, 270-303); §Q gains five stops and loses none; M10 and the storage check tightened. New MATERIAL or rule-4 from the changes: S33a-21 |
| 3 | Read path, check in the parent, children by pipe: hold against `runner.py` (§4 S33a-1). Pinned hash: the key exists, 64 hex; order "SK_ID_CURR ascending"; evidence 14 equal; check PASS (§2). Clause of §A 1.9: S33a-21. Exception against OD-P3-89 and the never-read list: consistent as to who; S33a-22 as to what it prints |
| 4 | S33a-2 RESOLVED |
| 5 | S33a-3 RESOLVED |
| 6 | Launcher inputs each with a source (§4 S33a-4). The committed `scorer.py` reads the timing evidence only through `timing_evidence_complete` (approval check, 401-402) and `_hashes` (in `compare_u_hashes`, 288-319, used by the U scoring launcher); `main` takes one `--timing-run-directory` (527). A record that is a manifest-named JSON object in its own directory, with one entry per job copied from the source manifests, passes them unchanged; the conditions are not written down (S33a-23) |
| 7 | S33a-5 RESOLVED; Q-7 asked of the Owner before the first real call; the UD-71 frame (rows 36) says so |
| 8 | S33a-6 to S33a-16 RESOLVED; S33a-11 and S33a-12 as decisions recorded (§0 73, 75) |
| 9 | S33a-17 to S33a-20 RESOLVED (§4); S33a-27 |
| 10 | U-11 holds AG-0 (538, 542); U-12 to U-14 removed (541-542); U-15 listed, not holding AG-0 (539, AG-0 235); D10 and D11 still PENDING in §0 against the AG-0 wording (S33a-24); no other PENDING item in §0 |
| 11 | OD-P3-133 (5) and OD-P3-134 (4) carry the explicit word (rows 21, 22); OD-P3-135 states the rounds of S33-a (23); OD-P3-136 unchanged (24); UD-71 frame (36) matches §F.4 and the key-only reads, and carries S33a-21 in its placeholder |
| 12 | New `[V7]` references, each holding against the committed protocol: §19.10 item 1 (75, 113; lines 1078-1080); §19.8 (107; 1050); §19.6 (155; 1029-1030); §17.3 (166; 828); §19.10 item 6 (168; 1136-1142); §23 (517; 1337); §9.6 and §17.2 (92; 505, 808, 813-814); §19.13 and §17.5 in M10 (264; 1166-1173, 844-849) |
| 13 | S33a-27; every other statement checked holds against items B and C (§4 S33a-17) |

## 7. Verdict

**FAIL.** S33a-21 is MATERIAL and marked rule-4, and S33a-1 is PARTLY RESOLVED; under OD-P3-107 items (4) to (6) they
are resolved before AG-0. S33a-2 to S33a-5 are reported RESOLVED for the Owner to close. One ordinary re-check of S33-a
remains under OD-P3-107 item (1). The reviewer closes, resolves or downgrades nothing.

## 8. Process notes

- The harness placed the session-start hook preview and the memory index in the context before the prompt; the
  reviewer opened no memory file and no hook output file and used neither. A harness note mid-session spoke of an
  "auto mode"; the prompt names no mode, and nothing was done on that note.
- One `grep -F` listing of the PHASE 3 plan copy was longer than the display; the harness saved it to a tool-results
  file, which was not opened; the rows were then located by a `python3 -I` command printing line numbers only.
- Working files, all in the session's temporary folder: the ten item C copies (no copy of either evidence file), six
  diffs and four small scripts. Outside it, only this report, written once to a path checked free first.

## 9. SHA-256 of every file read under items A to C

| Item | File | SHA-256 |
|---|---|---|
| A | `execution-contract-step-3-3-draft-07.md` | `1869863ee102942dc3161f434f9989e8851e9f80f68bf43ba5dbcc1169ab1823` |
| A | `execution-plan-step-3-3-draft-07.md` | `74708188c012800f4f299b2065fa129d622823caf5df827b8bb630bf9bc2ebd1` |
| A | `execution-plan-phase-3-step33-rows-draft-07.md` | `663794ef2caca2c3f0f5ef2a8656c95b581827c12aaaa57044ccd9ce18c38e26` |
| B | `s33a-review-report-draft-01.md` | `0bda927ec472b4b7e964077795851277af1506545975d9fe70d93c062e173347` |
| B | `execution-contract-step-3-3-draft-05.md` | `51ffd16171ad2c5878222a995ee77d4262a09218110718e1750a537680b8b593` |
| B | `execution-plan-step-3-3-draft-05.md` | `6db4aba59255a2d21c729a205f2387773489da67194a3a317ae911e2fd02e507` |
| B | `execution-plan-phase-3-step33-rows-draft-05.md` | `ebc3b36b6b4ab70900fd8b7c850b40185bc679196042ca5cf58fc9e0e4258297` |
| B | `execution-contract-step-3-3-draft-06.md` (diffed) | `54c1ce7d2520f3fb5ad07bae361d1ee4f60a3b72925597c929cf8c53396634eb` |
| B | `execution-plan-step-3-3-draft-06.md` (diffed) | `cabe0b306b90160e1552379040b27afc07d41ac40d83ccc6c26e9f42f59fe2da` |
| B | `execution-plan-phase-3-step33-rows-draft-06.md` (diffed) | `1cd132b3afd4f3608ff49267adec22a8d31de639bb347272936116118b1de79b` |
| B | `decision-sheet-step33-contract-2026-10-31-draft-02.md` | `406b614120d8e23c25ee7b9f4678a7cbfebd31841ff55da61126302a98a5ad9c` |
| B | `decision-sheet-step33-contract-2026-10-31-draft-04.md` | `78c45427f136c9194158e547f0b5311df8b931def37745a9008cb77b687b67b8` |
| B | `decision-sheet-step33-contract-2026-10-31-draft-05.md` | `4a28c16031d95d1d9f2871851006358e4835fd1c29a60c0c5eb039bd0faa0ac0` |
| B | `decision-sheet-step33-contract-2026-10-31-draft-07.md` | `30c8fd63919db57f5cfa93c65b318e4571a5927d78f4a2a58bfc159620fb7157` |
| B | `decision-sheet-step33-contract-2026-10-31-draft-08.md` | `3554eb161a55de46161e4af290e398ef8410dbac182cb5b7a591d18486919c8b` |
| B | `decision-sheet-step33-contract-2026-11-01-draft-09.md` | `27dac967eed9cb3f7621cf673a3d1d2426af4fee663c929c50eff1d1a9cd99db` |
| B | `decision-sheet-step33-contract-2026-11-01-draft-10.md` | `f3175afcbfe6e593077af9de1c657797b0ed7cbb0210fcb6097693fece7ee363` |
| B | `step33-pha-breakdown-draft-01.md` | `ba07e22a543ca54b59504c68379d8fcbb3d367252256668772aa129932a93fc6` |
| B | `decision-sheet-2026-10-29-v7-draft-08.md` | `f5d76bc6d7d807f999a99de09be6684ff2e973c7ed1885198f405351d6998aab` |
| C | `protocol-phase-3.md` | `4acfea8c7899504530079f012d907eb9e610fd01125c8158a2db9cfa96db99d6` |
| C | `execution-plan-phase-3.md` | `d48475a9332524485d7113dbf75da52312aec2957bc87367e501ffef5b1a781e` |
| C | `execution-contract-step-3-2.md` | `e95a6b36e89a37a7ec115db7b4bf71476d78293408ff32353c610837b839d874` |
| C | `docs/18-phase-3-model-code.md` (hashed, searched) | `785712246b31eeb4ad1ae2fae1450b282b2c614802a66f9e59cbb7c3fc3b5334` |
| C | `s32b-initial-review-report.md` (hashed) | `37be61c3b3747b2fd0941a12313ee6c2181ede3cc7bb6c0f6414787f99a7d864` |
| C | `src/models/fold_procedure.py` (hashed) | `c261711dbb9f41425d048edff4c4f7a2164ad85dd98405194ae78500472e8317` |
| C | `src/models/runner.py` | `f9b85ad26a683fdb9537bc092a8e7ade81deb7f27e6fdf347f657c2a9737954b` |
| C | `src/models/scorer.py` | `105544d5a95a1cf206a0f329b11042fc892935dbc537db4e6c8b21c3d7302274` |
| C | `src/models/artifacts.py` (hashed) | `7428dd2409d9ba86e92d751d18dda936eaec824349ad110b210f6885b0cb291e` |
| C | `src/models/pipeline_onehot.py` (hashed) | `a4baeeb7884ed7b963a4f98a4612d0e610c7b01d9de0d9174b984e2daa1b8ee2` |
| C | the two evidence files, named keys only | not computed, as the prompt directs |

## 10. Open questions for the Owner

1. S33a-21: who identifies the function of the sealing step and its call form, and by which record or question; how
   wide the stop is; or option (c) of C33-Q29, or a reimplementation the Owner confirms.
2. S33a-22: what the one command on evidence 09 may print, and where the pinned value may be written.
3. S33a-23 and S33a-24: the remedies as proposed, or the Owner's own.
