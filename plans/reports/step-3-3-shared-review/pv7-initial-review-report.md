# Review PV7: initial independent review of protocol version 7 (report draft 01)

**Status:** written by the reviewer session "ReviewPV7", a fresh session opened for this review on 2026-10-31 at
about 18:04 +07; this file written at 18:30:32 +07 (`date` before the write) and not changed after its SHA-256 was
taken. The initial review of the subject PV7 under OD-P3-107 item (1) (PHASE 3 plan §16). Brief: the Owner's paste of
§1 of `review-prompt-pv7-draft-02.md` (SHA-256 `fa75850f1b9cc245b8b69bef26e829b61488b61d15b2140c4801f4a26e840d30` as
the Owner stated it at 18:20 +07; the prompt file itself was not opened here), and the Owner's message of 18:20 +07,
which allowed the review to continue after the stop of 18:16 +07 (§7). The reviewer reviewed only: nothing in the
repository was written, staged, committed, pushed, merged or switched; no test and no code of the repository, of the
drafts folder or of a library was run; the build script was read, not run. Every finding stays open; the reviewer
closes, resolves and downgrades nothing. The context of the session was not compacted during the review as far as the
session shows.

## 1. Subject, verdict and findings

Subject: `protocol-phase-3-v7-draft-02.md` with its diffs from version 6 and from draft 01, and the rows draft
`execution-plan-phase-3-v7-rows-draft-02.md` (§16.11 with OD-P3-131 and OD-P3-132; the §17 row of version 7).

**Verdict: PASS WITH CONDITIONS.** No MATERIAL finding, no rule-4 finding, no stop under OD-P3-107 item (3).

| ID | Classification | Rule-4 | Where (draft 02 unless named) | Short |
|---|---|---|---|---|
| PV7-1 | NON-MATERIAL | no | line 825 (§17.3) | "checks 1 and 2 repeated exactly in every setting but S-d": S-i ran check 1 only |
| PV7-2 | NON-MATERIAL | no | lines 553 to 556 (§10.5), 582 to 583 (§10.6); §2 line 47 | `[EVIDENCE]` tags: STEP 3.2 Pha 5 did not read that source; C++ of the upstream tag, not the pinned package |
| PV7-3 | NON-MATERIAL | no | line 726 (§14) | the hold covers every result held under DEC-060, wider than V7-Q8 (U, X, A, B, C) |
| PV7-4 | NON-MATERIAL | no | lines 1195 (§21.1), 1312 to 1316 (§22) | the run manifest, placed in the STEP evidence, holds absolute times and peak memory |
| PV7-5 | NON-MATERIAL | no | line 506 (§9.6) | W-4: "to be confirmed in STEP 3.2" left after STEP 3.2 closed |
| PV7-6 | NON-MATERIAL | no | line 1360 (§25 UD-71) | O-7: UD-71 still open with "any fit" BLOCKED; no one named to settle it before the timing run |
| PV7-7 | OBSERVATION | no | line 801 (§17.2 check 3) | "the main configuration stays at 8" against the forest's one-thread prediction |
| PV7-8 | OBSERVATION | no | lines 269 to 272 (§6.4), 1012 (§19.5) | the list of clipped predictors not continuous: no report named for stage 2 or the U scoring run |
| PV7-9 | OBSERVATION | no | lines 1479, 1482 (§27.2 items 39, 42) | Kind "proposal" for decisions the Owner took (V7-Q3, V7-Q6) |
| PV7-10 | OBSERVATION | no | lines 1312 to 1316 (§22); 1485 | W-5: the band-edge delegation sits under `[OWNER-DECIDED]` but is a proposal |
| PV7-11 | OBSERVATION | no | lines 1383 to 1386 (§26) | wording against the contract rows; deviations after AG-4 not covered |
| PV7-12 | OBSERVATION | no | lines 1246, 1357, 1368 | W-3 and related statuses left as before STEP 3.2 |
| PV7-13 | OBSERVATION | no | lines 203, 1386 | W-1: two new prose lines over 120 characters |
| PV7-14 | OBSERVATION | no | rows draft lines 23, 24 | two small points of form in OD-P3-131 and OD-P3-132 |
| PV7-15 | OBSERVATION | no | §10.5, §17.2; tests and runner at `main` | notes for the STEP 3.3 code Pha on item (1) |

Conditions of the verdict: (1) before the approval of version 7 the Owner decides PV7-3 (the scope of the hold) and
PV7-6 (who settles UD-71 before the first fit); (2) PV7-1, PV7-2, PV7-4 and PV7-5 are either remedied in a protocol
draft 03 or recorded under OD-P3-107 item (7) with their destinations before OD-P3-132; (3) the OBSERVATIONS stay
recorded in this report. A draft 03 changes the SHA-256 that OD-P3-131 names.

## 2. Integrity checks

- `rtk`: `wc -l` on the protocol and the PHASE 3 plan, run as a command of its own, ended with `2108 total`; no `Σ`.
- Items A, B and D: `shasum -a 256 -c` on a list typed from the brief: 21 files, every one `OK`, exit 0 (§8).
- Item C: each file saved with `git show main:<exact file>` into the session's temporary folder; `shasum -a 256 -c`:
  11 files, every one `OK`, exit 0. `git log -1 --format=%H main -- <file>`: protocol `bb5e224a`, PHASE 3 plan
  `83df21de`, contract `4763078e`, S32-b report `ed288a1d`, `fold_procedure.py` `1dd8c139`, `runner.py` `5c4db9df`,
  `pipeline_onehot.py` and `pipeline_common.py` `1cc56c55`, `test_models_library_checks.py` `0127792d`,
  `test_models_s8_study.py` `9a474728`, `test_models_fold_procedure.py` `c25af0fd` (full ids in §8).
- Item E: nine files fetched with `curl -fsSL` from `raw.githubusercontent.com/microsoft/LightGBM/v4.7.0/`, each
  exit 0; the six C++ and documentation files have the SHA-256 the drafting found; no difference, so no finding.
- O-5: `python-package/lightgbm/sklearn.py`, `basic.py` and `engine.py` of the tag compared with the pinned files of
  item D by `cmp`: exit 0 for all three (byte-equal); their SHA-256 equal those of item D.

## 3. How the draft was compared with version 6 (F.1)

- The build script was read, not run. Its list `EDITS` was read by a separate Python process
  (`/usr/bin/python3 -I`, code given on standard input): `ast.parse` of the script's text, then `ast.literal_eval` of
  the value of the `EDITS` assignment. No import of the script, no `exec`, no run of the script.
- 36 pairs. In that process each old text was counted in version 6 and in the text at its turn: every count 1. The
  36 replacements applied to version 6 in memory gave a text equal to draft 02 byte for byte (SHA-256
  `991028d7…c209a4`); each new text occurs once in draft 02; nothing was written. So draft 02 is version 6 with
  exactly these 36 replacements and no other line differs.
- `diff -u --label` with the labels of the two drafted diffs (exit 1 both, as stated before): the output was byte-equal
  to `protocol-phase-3-v7-draft-02-from-v6.diff` and to `protocol-phase-3-v7-draft-02-from-draft-01.diff` (`cmp`
  exit 0 both).
- Each replacement was then read against version 6 in full and against the Owner's answers: V7-Q1 to V7-Q7 (sheet
  draft 02 A.1, with the options of sheet draft 01 B), V7-Q8, V7-Q9 and AQ-1 (sheet draft 03 A.2), and the
  record-keeping of the options draft §9 (document control, §26, §27.2 items 6, 25 and 35, items 36 to 46, §28). Each
  maps to one of them; the one point wider than the decision is PV7-3.

## 4. Findings

### PV7-1 — NON-MATERIAL, not rule-4

- Where: draft 02 line 825 (§17.3, paragraph "Final tolerance", lines 824 to 830): "checks 1 and 2 repeated exactly
  in every setting but S-d".
- Evidence: `pha6-record-draft-03.md` §4, table, line 368: setting S-i shows check two "—"; the study runs only
  `("same_process", "seed")` for that setting (`tests/test_models_s8_study.py` lines 430 to 432 at `main`). The options
  draft §3.4 item 1 states this limit; the record's own summary (lines 402 to 403) carries the same short wording that
  the draft copied. The value is not affected: S-i check one is identical and the largest difference of checks 1 and 2
  is that of S-d.
- Remedy: "checks 1 and 2 repeated exactly in every setting in which they ran but S-d; setting S-i (LightGBM, more
  fold-train rows than the bin construction sample) ran check 1 only". The first two-process repeat of LightGBM above
  the bin sample is then the U against U re-run of G-a.

### PV7-2 — NON-MATERIAL, not rule-4

- Where: §10.5 tag, lines 553 to 556 ("lightgbm 4.7.0 source, read in STEP 3.2 Pha 5, in the drafting of version 7 and
  by the review PV7: an explicit `data_random_seed` overrides …"); §10.6 LightGBM row tag, lines 582 to 583; the
  definition of `[EVIDENCE]` in §2, line 47.
- Evidence: (a) `pha5-record-draft-01.md` lines 135 to 136: "The LightGBM engine is compiled; whether `seed` drives
  `data_random_seed` and the bin-construction sample, … could not be read (§8)". Pha 5 established the behaviour by
  its test (P5-R2 run 3 row C), not by a source reading. (b) The lines that support both tags are C++ files of the
  upstream tag: `src/io/config.cpp` 264 to 288, `src/c_api.cpp` 986 to 994 and 1340 to 1357,
  `include/LightGBM/utils/random.h` 70 to 99, `include/LightGBM/config.h` 258 to 263, 309 to 313 and 694 to 704,
  `src/treelearner/feature_histogram.hpp` 844 and 873 to 880. The pinned package ships the compiled engine; O-5 shows
  only its three Python files equal to the tag; that the engine was built from these sources is `[I]` (options draft
  §1 line 46). (c) §2 defines a later reading as "made in a later STEP and named in its tag with that STEP and the
  review that read it"; the drafting of version 7 is not a STEP, and the §10.6 tag names no STEP.
- What this review read (W-2): every source each tag names was read here, and the stated behaviour holds (§5, F.2 and
  F.4). The tags of §11 (optuna, `pha5-record-draft-01.md` §5) and §17.3 (scikit-learn, `pha6-record-draft-03.md`
  §5) name their STEP correctly.
- Remedy: reword the two tags, e.g. "[EVIDENCE: lightgbm 4.7.0, C++ sources of the tag `v4.7.0`, read in the drafting
  of version 7 and by the review PV7; the compiled engine of the pinned package assumed built from them `[I]`, its
  Python files equal to the tag; the behaviour shown by the STEP 3.2 Pha 5 library check (P5-R2 run 3 row C, row B)
  and Pha 6 setting S-i]"; and either widen §2 to a reading made in the preparation of a version and read by its
  review, or keep §2 and label these readings as such.

### PV7-3 — NON-MATERIAL, not rule-4 (scope of an Owner decision)

- Where: line 726 (§14): "a comparison that uses a result held under DEC-060 is held (§18.3; OD-P3-131)".
- Evidence: the Owner's answer V7-Q8 (a) (sheet draft 03 A.2) answers the question of sheet draft 02 B, "UD-69, the
  handling of a DEC-060-flagged result of U, X, A, B or C in the comparisons CMP-01 to CMP-05 and CMP-15 to CMP-34".
  The new paragraph of §18.3 (line 926) and OD-P3-131 item (9) keep that scope. But under §18.3 (version 6 lines 875
  to 880, unchanged) every result the trigger covers, T, CW, OS and US included, carries `dec060_status` `held` while
  flagged, so §14's general wording also holds every comparison that uses a held T (CMP-01 to CMP-05 as the new
  result; CMP-15 to CMP-38) or a held CW, OS or US result (CMP-06 to CMP-14). Version 6 governed those only by "not
  used to recognise success" (T) and "not used by TB1" (CW, OS, US). The wider rule is stricter and relaxes nothing,
  but it goes beyond the decision as asked and answered.
- Remedy, the Owner's choice: (a) narrow §14 to "a comparison that uses a result of U, X, A, B or C held under DEC-060
  is held (§18.3)"; or (b) keep the wider rule as a decision of its own, with §18.3 and OD-P3-131 item (9) widened to
  say so. Trade-off: (a) follows V7-Q8 exactly; (b) treats every held result alike but delays the reporting of the
  IMB and TUNE comparisons whenever T, CW, OS or US is flagged.

### PV7-4 — NON-MATERIAL, not rule-4 (the Owner may raise it)

- Where: line 1195 (§21.1: run artifacts "untracked; the manifest and SHA-256 values in the STEP evidence
  (OD-P3-12)"); lines 1312 to 1316 (§22: absolute values "stay only in the untracked output files of the run").
- Evidence: `src/models/runner.py` at `main`: each fold-job entry of the run manifest holds `startup_seconds`,
  `total_seconds` and `peak_memory_bytes_seen_by_parent` (lines 837 to 851) and the child record, whose fields include
  `peak_memory_bytes` (line 641) and the stage times (`stages`, line 110); the manifest carries every entry
  (`fold_jobs`, line 936). §21.1 puts "the manifest" into the STEP evidence, which is committed; version 7 adds the
  rule of §22 but does not say how the two meet. The same tension exists in version 6 for absolute row counts (the row
  count beside each prediction hash, §19.9 step 8, against §22), handled so far by the output protection of the STEP
  contracts.
- Threat model: what §22 protects is a size that absolute Development counts reveal; absolute times and memory give
  only an indirect estimate (the reason of V7-Q9); nothing has been committed; §22 governs publication. Hence not
  marked rule-4; the Owner may raise the classification or mark it.
- Remedy: one sentence in §22 or §21.1, e.g. "the run manifest and the timing records enter committed STEP evidence
  only by their SHA-256 or in the forms of this section, with no absolute count"; or the Owner records the STEP 3.3
  contract as its destination under OD-P3-107 item (7).

### PV7-5 — NON-MATERIAL, not rule-4 (W-4)

- Where: line 506 (§9.6): "LR with `lbfgs` and `KBinsDiscretizer(subsample=None)` take no random draws (to be
  confirmed in STEP 3.2)".
- Evidence: STEP 3.2 closed at AG-4 (OD32-50). `pha6-record-draft-03.md` lines 360 to 361: S-a (LR) and S-b (LR +
  WOE) read "identical" in checks one and two and in check five; check five sets `random_state=43` on the LR estimator,
  the LR step of the WOE pipeline included (`test_models_s8_study.py` lines 46 to 48, 254 to 261, 303 to 308), and
  the fitted-step line passed. `pha5-record-draft-04.md` line 206: the quantile-binning check passed; reading F-10
  (`pha5-record-draft-01.md` line 131) covers the quantile method, not draws. No source reading of the absence of draws
  is recorded, and none was read here (those scikit-learn files are outside the read list). So STEP 3.2 confirmed the
  statement by its runs (repeatable; insensitive to the LR seed), not by a source reading.
- Remedy: replace the parenthesis with the result, e.g. "(STEP 3.2 study, P6-R: for LR and LR + WOE checks 1 and 2
  repeated exactly, and check 5, which changes the seed of the LR estimator, left the predictions unchanged; no source
  reading recorded)".

### PV7-6 — NON-MATERIAL, not rule-4 (O-7)

- Where: line 1360 (§25 UD-71): `[PROPOSED]`, deadline "the STEP 3.2 contract; verified before any fit", BLOCKED while
  open "any fit".
- Evidence: the STEP 3.2 contract at `main`, line 166: "Identifier check (UD-71, STEP 3.2 part) `[PROPOSED]`: before
  any fit (from STEP 3.3), the runner checks …"; line 225: M6 includes "the UD-71 check"; OD32-50 records M6 PASS. So
  the STEP 3.2 part exists, while the protocol row stays open and the timing run is a fit. Version 7 neither updates
  the row nor names who settles it before the timing run. Nothing is relaxed; the item can stop the timing run.
- Remedy: the Owner decides before the approval of version 7 whether version 7 records UD-71 as decided (the STEP 3.1
  read path, the STEP 3.2 runner check, verified by the STEP 3.3 contract before the first fit), or the destination is
  an `OD-P3-n` row before the first fit; the STEP 3.3 contract holds the verification in either case.

### PV7-7 — OBSERVATION

Line 801 (§17.2 check 3): "diagnostic only; the main configuration stays at 8"; line 531 (§10.3) now has the forest
predict with one thread. Suggested: "the main configuration stays at 8 threads, the forest's prediction at 1 (§10.3)".

### PV7-8 — OBSERVATION

§6.4 (lines 269 to 272) says "the gate report of a run lists every fold-job in which one of the three is not
classified as continuous"; §19.5 (line 1012) places the list in the G-a gate report, which covers the stage-1
fold-jobs; no report is named for the 40 stage-2 fold-jobs or the 25 U scoring jobs. The class is recorded per
fold-job (`runner.py` line 586). The STEP 3.3 contract can name the report that lists them, or §19.5 can add "and in
the report after stage 2 and that of the U scoring run".

### PV7-9 — OBSERVATION

§27.2 items 39 (line 1479) and 42 (line 1482) give the Kind "proposal", while the Owner chose option (a) of V7-Q3 and
V7-Q6 and §11 (line 611) labels the mapping `[OWNER-DECIDED]`; items 36, 38 and 41 read "Owner decision; wording
proposed". Suggested: the same Kind for 39 and 42.

### PV7-10 — OBSERVATION (W-5)

The `[OWNER-DECIDED] (UD-70; OD-P3-131)` sentence of §22 (lines 1312 to 1316) ends with "the band edges are fixed in
the STEP 3.3 contract before the timing run". The Owner's answer V7-Q9 (a) does not hold that delegation, §27.2 item 45
(line 1485) calls it a proposal, and OD-P3-131 item (10) states it without marking it as proposed, so under §2 the label
would cover it once the row is approved. Suggested: the Owner confirms the delegation at the approval (OD-P3-132), or
the sentence and OD-P3-131 mark it as proposed.

### PV7-11 — OBSERVATION

§26 (lines 1383 to 1386). (a) The clause says the deviations "involve no data file and no fit, tuning, scoring or test
run other than the synthetic tests"; the contract rows say "none read a data file, ran a test outside an accepted proof
or changed a result" (OD32-30, OD32-37, OD32-43, OD32-49), and the accepted proofs and command sets include the full
suite and the hygiene test (for example OD32-32 and OD32-33), which OD-P3-130 read, for ZS-1, as the check of the
source text that every commit requires. The rows' wording, or that reading, would match the record exactly. (b) The
clause ends at AG-4; the process deviations between AG-4 and the approval of version 7 (sheet draft 01 A.2, ER-1;
sheet draft 02 A.2, the stop of turn 2, and A.3, AD-3; and the deviations of this review, §7) are not covered; none
involves a data file or a run of the PHASE 3 runner. The Owner may extend the clause up to the approval of version 7.

### PV7-12 — OBSERVATION (W-3 and related)

Left as written before STEP 3.2, and outside the Owner's ten decisions: line 1357 (UD-66: "item 6 approved with a
verification gate, the library behaviour NOT VERIFIED until STEP 3.2 (UD-50)", a record of the AG-4 decision, while
§27.2 item 6, line 1446, is updated); line 1368 (UD-58: "APIs and names [UNVERIFIED] … in the STEP 3.2 checks") and
line 1246 (§21.5: "UNVERIFIED … STEP 3.2 checks it with the importance APIs"), although `pha5-record-draft-04.md` §4
records the importance-API checks passed (run 1 rows L, M, N; run 2 row B; run 3 row D). The Owner may decide whether
version 7 brings these up to date, as version 5 did by the Owner's decision of 2026-10-25 (03:41 +07), or leaves them.

### PV7-13 — OBSERVATION (W-1)

Draft 02 has 42 prose lines (not table rows) over 120 characters, version 6 has 41; the two new ones are line 203
(121 characters) and line 1386 (147 characters); one long line of version 6 was replaced. Re-wrapping changes no text.

### PV7-14 — OBSERVATION

Rows draft: (a) OD-P3-131 (line 23) lists "the statuses of §27.2 items 6, 25 and 35 and the new items 36 to 46" and not
the §27.2 introduction (draft line 1436), which OD-P3-129 named for version 6 and which the draft's §28 row names;
(b) OD-P3-132 (line 24) lists UD-17, UD-50, UD-69 and UD-70 in its UD column, while the approval rows OD-P3-122 and
OD-P3-130 have "—". Otherwise the rows are in the form of those before them (§5, F.11).

### PV7-15 — OBSERVATION (notes for the STEP 3.3 code Pha on item (1))

(a) Test row C (`tests/test_models_library_checks.py` lines 626 to 641) sets `bin_construct_sample_cnt` with
`set_params`, while the wrapper always passes `subsample_for_bin`, a named argument with default 200000
(`lightgbm/sklearn.py` line 586, included by `get_params`, lines 843 to 886); this is already so under version 6, so
writing it out changes nothing. LightGBM keeps the main name when both are given (`config.h` lines 1262 to 1271), which
agrees with P5-R2 run 3 row C line three "no" (the sample was drawn). With `data_random_seed=42` set in both fits, line
three is expected "yes", and S-i check five identical, since the study changes `random_state` alone
(`test_models_s8_study.py` lines 254 to 261, 303 to 308): `[I]`, nothing run. (b) That no other drawn seed acts on a
binary `gbdt` fit with both shares at 1 rests on the documentation in `config.h` (lines 184, 326 and 356 for bagging;
370 to 385 for the feature fractions; 392 to 395, `extra_trees` false by default; 440 to 465, `drop_seed` for `dart`
only; 920 to 922, `objective_seed` for `rank_xendcg` only), not on the bagging and column-sampling code, which was not
read. (c) The manifest's `seeds` (`runner.py` line 933) lists the estimator, inner split and resampling seeds; under
§9.6 and §21.4 the LightGBM `data_random_seed` becomes a seeded component whose value the manifest records.

## 5. Outcome of each item of F

| Item | Outcome |
|---|---|
| F.1 | Met (§3): version 6 plus exactly 36 replacements; both diffs exact; each change maps to a decision or to the record-keeping of the options draft §9; one change wider than its decision (PV7-3) |
| F.2 | Met. `random_state` passes the wrapper unchanged (`sklearn.py` 957 to 960) and is an alias of `seed` (`config.h` 258; `KeyAliasTransform`, 1238 to 1273, via `Str2Map`, `config.cpp` 102); `seed` draws `data_random_seed` and five other seeds (`config.cpp` 266 to 274) before the explicit parameters are read (288), and an explicit seed wins (`config.h` 262); the training set is built by `LGBM_DatasetCreateFromMat` (`basic.py` 2286 to 2310), which samples `min(rows, bin_construct_sample_cnt)` rows with `Random(data_random_seed)` (`c_api.cpp` 986 to 994, 1355 to 1357), every row with no draw when `K == N` (`random.h` 70 to 78); `subsample_for_bin` is the alias of `bin_construct_sample_cnt`, both 200000 (`config.h` 694 to 700; `sklearn.py` 586); the other seeds act only with bagging, feature fractions below 1, `extra_trees`, `dart` or `rank_xendcg` (documentation, PV7-15 (b)). Row C of P5-R2 run 3 and row C of P6-R run 3 are expected to hold their registered expectations with no test edited, `[I]` (PV7-15 (a)); tag provenance PV7-2 |
| F.3 | Met (§6); wording PV7-1, PV7-7 |
| F.4 | Met. Lines 582 to 583 match `config.h` 309 to 313 ("an approximation based on the Hessian … less than this many observations") and `feature_histogram.hpp` 844 (`cnt_factor = num_data / sum_hessian`) and 873 to 880 (count `RoundInt(hess * cnt_factor)` compared with `min_data_in_leaf`); P5-R2 run 3 row B (`pha5-record-draft-04.md` lines 166 to 170) as the draft states; the conversion `ceil(share × n_fit_rows)` and the range are unchanged (the replacement touches only the constraints and basis cells); §25 UD-60 (line 1369) and §10.6 (line 564, BLOCKED for a differing behaviour kept) consistent |
| F.5 | Met (§6) |
| F.6 | Met. §19.13 (lines 1158 to 1160) adds the storage stop as OD32-44 sets it and the UD-63 stop as OD-P3-128 conditions it, made a protocol rule for every LR fold-job (§6.2, lines 221 to 228); only stops are added; `1e-9` unchanged, the two failed checks stay failed, no rule on a known result changed; the stated order is that of `pipeline_onehot.py` 84 to 89 (sentinel replaced in `_predictor_frame`, clip fitted and applied, `classify_numeric_predictors` on the clipped frame), imputation and scaling following in the column transformer (139 to 145); gate report PV7-8 |
| F.7 | Met. The AQ-1 stop (lines 807 to 815) covers check 5 and any S8 check run again, BLOCKED before the next run of the PHASE 3 runner, the expectation not edited; version 6's "no STEP 3.3 contract until the Owner has reviewed it" is met by the Owner's review (OD-P3-131) and version 6 stays in force until version 7's register row, so it cannot lapse early; stricter or equal. Every removed line of version 6 holding BLOCKED or "STEP 3.3 contract" (diff lines 32, 110, 163, 176, 255, 279, 288, 299, 310, 352) is kept, replaced by an equal or stricter clause, or retired because its item is decided (S8 and UD-17 with OD-P3-132 before the contract is locked; UD-69; UD-60 with §10.6 keeping its BLOCKED clause) |
| F.8 | Met for U, X, A, B and C: held as decided, handled as T, nothing excluded (§18.3 line 926 with §18.4 and §18.5 unchanged; §19.10 item 7 unchanged); scope PV7-3 |
| F.9 | Met in substance: §22, §19.5 (line 1014), §19.12 (line 1151) and §25 (line 1359) give the forms of V7-Q9 (a); §19.10 item 4 step 8 reads the untracked timing record, which keeps the absolute values; W_m (§11) and the §6.5 estimate are not measurements; band edges PV7-10; manifest PV7-4 |
| F.10 | §1 items 2, 5, 6: no search space (ranges and distributions of §10.6 unchanged), N_max, patience, booster learning rate or DEC-060 rule (§18.1 unchanged) changed; no tuning or performance result exists (OD-P3-131; §26). Tags PV7-2. §26 PV7-11. §27.2 items 6, 25 and 35 consistent with OD-P3-97, OD-P3-128 and OD-P3-130; items 36 to 46 match the changes (PV7-9, PV7-10). §28 paragraph and its twelve rows match the 36 replacements. Document control (lines 8 to 10) and §23 (line 1329) right; §25 PV7-6, PV7-12 |
| F.11 | OD-P3-131 holds the ten decisions as A.1 and A.2 give them, their sections, UD-17, UD-50, UD-60 (plan §15) and UD-69, UD-70 (protocol §25), the statement of no re-run under §1 item 5 (as OD-P3-129) and the statement that the code does not yet follow items (1), (2) and (7) nor the runner change of OD32-44, which agrees with `fold_procedure.py` 176 to 200 and 232 to 269 and `runner.py` 898 to 942; OD-P3-132 names what it must hold, the report path of V7-Q10 (a) included; §16.11 heading and §17 row in the form of §16.9, §16.10 and the row of version 6; OD-P3-131 and OD-P3-132 occur 0 times in version 6, the PHASE 3 plan and the STEP 3.2 contract at `main` and follow OD-P3-130; PV7-14 |
| F.12 | Met. What enters a U job and changes in version 7 (the bin seed; the forest's one-thread prediction; the stated clip order, no change of behaviour; the UD-63 stop) is in version 7, to be in force with its code before the timing run (OD-P3-131); nothing waits for the version that fills S1: the Optuna mapping bears on STEP 3.4, the §10.6 wording is descriptive, UD-69 and UD-70 bear on reporting, the band edges are due before the timing run |
| F.13 | Met (§2) |
| F.14 | PV7-5 |
| F.15 | W-1 PV7-13; W-2 every named source read (PV7-2); W-3 PV7-12; W-5 PV7-10; O-7 PV7-6; other statements not supported by the files: PV7-1, PV7-2 (a) |

## 6. The conditions of F.3, F.5 and F.13

- **F.3, V7-Q2 (CF-P5-1 against scikit-learn 1.9.0): met.** `sklearn/ensemble/_forest.py` lines 704 to 717: each
  tree's `predict_proba` is added into the shared output under a lock; line 948: the thread count comes from
  `self.n_jobs` through `_partition_estimators`; lines 951 to 962: a zero float64 array, `Parallel(n_jobs=…,
  require="sharedmem")` over `self.estimators_`, then division by the number of trees. The additions happen in the
  order the threads take the lock, and floating-point addition depends on its order, so non-integer leaf probabilities
  can differ in their last bits; pure leaves sum exactly. With `n_jobs=1` the generator over `self.estimators_` runs
  in one fixed order: `[I]` for `_partition_estimators` (`ensemble/_base.py`) and joblib's sequential path, which were
  not read; the fit keeps 8 threads. The tolerance follows §17.3 from P6-R: "minus fifteen" is the exponent of the
  smallest power of ten covering the largest difference (`test_models_s8_study.py` lines 107 to 124; line 352 maps
  2e-16 to minus fifteen), so 1e-16 < d ≤ 1e-15, not above 1e-9; 1e-15 is the value the rule gives and it is not
  lowered after the change. §10.3 (lines 531 to 533), §19.6 (line 1023) and §17.3 (lines 829 to 830) agree.
- **F.5, V7-Q6 (F-1 to F-5 against optuna 5.0.0): met.** `optuna/study/_optimize.py` lines 64 to 79 (`n_jobs == 1`
  takes the sequential path), 150 to 157 (F-1), 159 to 162 (F-3), 174 to 177, 211 to 214 and 258 to 263 (F-4), 151
  (F-5); `optuna/study/study.py` lines 834 to 840 (F-5); `optuna/samplers/_tpe/sampler.py` line 384 and lines 499 to
  503 and 514 to 521 (F-2). The six points of the §11 mapping (lines 611 to 620) and "at least half" of §10.7 (line 591)
  follow from them.
- **F.13, O-5: met.** The three Python files of the tag are byte-equal to the pinned files (§2).

## 7. Process deviations of this review and files created

- RD-PV7-1: at 18:16 +07 the command `grep -n -o -E "^\| OD32-[0-9]+ |.{0,100}[Dd]eviation.{0,200}"` on the session's
  copy of `execution-contract-step-3-2.md` ended with exit 2: `grep` here is ugrep, which refused the pattern with
  "exceeds complexity limits" because of its bounded repeats; no expected exit had been stated. It read only that
  copy, wrote only an empty file `g-deviation.txt` in the session's temporary folder, and had no effect. The review
  stopped and reported at 18:16 +07; the Owner allowed it to continue at 18:20 +07, searches by `grep -F` or
  `python3 -I` only, each with its expected exit stated first. From then on every search stated "0" or "0 or 1"
  first and ended so.
- RD-PV7-2: before 18:16 +07 several read commands (`shasum`, `git show`, `git log`, `curl`, `grep`, `wc`) were sent
  without their expected exit stated first; each ended with exit 0; the two `diff` commands were stated as exit 1 and
  ended so. No effect.
- RD-PV7-3, for the Owner's reading: besides this report, files were created only in the session's temporary folder
  `/private/tmp/claude-501/-Users-tranhien-CREDIT09-SCORING09-PROJECT09/9c64fed1-4456-4bc5-bd2d-538a1e4f4016/scratchpad/`:
  `expected-abd.sha256` and `expected-c.sha256` (the check lists), `c/` (the eleven files of item C), `e/` (the nine
  files of item E), `g-config-h.txt`, `g-config-cpp.txt`, `g-c-api.txt` (search outputs), `mine-from-v6.diff`,
  `mine-from-d01.diff` (the rebuilt diffs) and `g-deviation.txt` (empty). Nothing in the repository or in
  `~/CREDIT09-local-drafts/` except this file.
- No path of the never-read list of the brief was read, opened or searched; no data figure was seen or printed.

## 8. SHA-256 of every file read under items A to E

Item A, `~/CREDIT09-local-drafts/step33-prep-r1/` (under review):

| File | SHA-256 |
|---|---|
| `protocol-phase-3-v7-draft-02.md` | `991028d76c68f6ffadd58ee76ea4fd0089657396053a07a99d28e3feddc209a4` |
| `protocol-phase-3-v7-draft-02-from-v6.diff` | `114358331f82b122e1dafdf258a40862e4f7a8ef1bb7a16590b61d7a51ae4de2` |
| `protocol-phase-3-v7-draft-02-from-draft-01.diff` | `fbca9f6f1f7d3e155aa760bbac7c13541d42dad112024771172ca11cde37614c` |
| `execution-plan-phase-3-v7-rows-draft-02.md` | `542748386cbb44d29c3f759dec76fd483bac647da061c8e75a6b91a89eee4eac` |
| `build_protocol_v7_draft_02.py` (read, not run) | `82edc15fb6d1481daf9bc6a56c4ff2131df23d5dda04f529f26a999039738d4e` |

Item B (context, drafts):

| File | SHA-256 |
|---|---|
| `step33-prep-r1/protocol-phase-3-v7-draft-01.md` (read by `diff` only) | `b671f48968f67acd236d5d242d3eb51a99516f7c524ae6d38412942fe81fb1bd` |
| `step33-prep-r1/protocol-v7-options-draft-01.md` | `59750357bd49ee9205e8c524c09ffd0debf05c8e5c3a4399d0649df71937bf75` |
| `step33-prep-r1/decision-sheet-2026-10-29-v7-draft-01.md` | `c1baa07873dc29b83afa7ecfed8d5275dd21b79b6f805ac8672dc6e9cd09b79f` |
| `step33-prep-r1/decision-sheet-2026-10-29-v7-draft-02.md` | `be1a04af0e92512eb87931d5e62a30fd787ac899e61e55ced31a7a9e43b6b118` |
| `step33-prep-r1/decision-sheet-2026-10-29-v7-draft-03.md` | `22805a2fe932bfc89020413cb87bdead366cd3e847e71a7d159c263166eabdcc` |
| `step32-execution/pha6-record-draft-03.md` (lines 300 to 439) | `900764704010d3a97522dc18e0f13dbb2fdccdcd1b50edc1cba476df3bb217fc` |
| `step32-execution/pha5-record-draft-01.md` (lines 110 to 149) | `e7da27b271fbcc54ccfff04c7fa55b681bd54f930aed0323b2bdfe6a64211088` |
| `step32-execution/pha5-record-draft-04.md` (lines 140 to 233) | `e31dc114ff1987586bcf043e61c6c55e512e3e741ad0ad8d12b50460111d1875` |
| `step32-execution/pha1-record-draft-05.md` (fixed-string search only) | `59ae63701f3389303f680cd3ff9d637facad367462e70df182e1737e71ac96ce` |

Item C (authoritative, `main` `0b6031e2aac50e7d5e2f2667c61fe93bfd22cd3f`, read with `git show main:<file>`):

| File | SHA-256 | Last commit on `main` |
|---|---|---|
| `plans/260925-roadmap-phase-0-10/protocol-phase-3.md` | `7ae0707f895f39dee4e4ec8e5c3b92bafac28c6c583750fa7875205f65490fb3` | `bb5e224a821527a06e4cabc801a765df925b5e36` |
| `plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md` | `6129aaa83342671766876ceb6ac93f5d0e2b8568fd41621b8bd0345efa77aade` | `83df21de59c3891ac5f0bc7feb1252be1aa2234f` |
| `plans/260925-roadmap-phase-0-10/execution-contract-step-3-2.md` | `e95a6b36e89a37a7ec115db7b4bf71476d78293408ff32353c610837b839d874` | `4763078ed04a25cf9b591a12f391168cc739452a` |
| `plans/reports/step-3-2-shared-review/s32b-initial-review-report.md` (hashed, not read) | `37be61c3b3747b2fd0941a12313ee6c2181ede3cc7bb6c0f6414787f99a7d864` | `ed288a1dc978848d1bde3dae26e10bf1a93cc57c` |
| `src/models/fold_procedure.py` | `c261711dbb9f41425d048edff4c4f7a2164ad85dd98405194ae78500472e8317` | `1dd8c139d1dac07c36a48c3d3a310d075c79399f` |
| `src/models/runner.py` | `f9b85ad26a683fdb9537bc092a8e7ade81deb7f27e6fdf347f657c2a9737954b` | `5c4db9df3e0c44b66063609ec0b637d2691ed652` |
| `src/models/pipeline_onehot.py` | `a4baeeb7884ed7b963a4f98a4612d0e610c7b01d9de0d9174b984e2daa1b8ee2` | `1cc56c555b111a4a642c1573aaed8186042fcf2d` |
| `src/models/pipeline_common.py` | `436eb40f9ec7fa6c8e8af449bdbcd825b586fd31a19d3e36d8152c5a2ab4f35f` | `1cc56c555b111a4a642c1573aaed8186042fcf2d` |
| `tests/test_models_library_checks.py` | `6b6a54a417f7fadb0ac5923f8801ca2fd380490ca22400cee48350b2a0bcf376` | `0127792df4a1a4e7d823637cb96e709fa3282409` |
| `tests/test_models_s8_study.py` | `9bf630188e605bc1a86f9c136b77fa7538b1eb671a6effe08c24eebcd03eb6f8` | `9a474728c7e44f3aa35bba76a9ef71da8215ffb3` |
| `tests/test_models_fold_procedure.py` (hashed, not read) | `c508f567c4ef4a15177fbe84c49784af736fe90e1f0ad332dbb9a26d4d64b55d` | `c25af0fd260e02e0cde97ffacb61fe2ae65bf5ac` |

Item D (pinned libraries, `/Users/tranhien/venvs/credit09-py312/lib/python3.12/site-packages/`, read only):

| File | SHA-256 |
|---|---|
| `lightgbm/sklearn.py` | `ec64d905151f568c1e2cd288521d7c3abef65326bbe7d78a198d6631021746ed` |
| `lightgbm/basic.py` | `e93bc5035d695f5505d32e208e3cdc7c94673c422ff4ecaf6836f964498f82b7` |
| `lightgbm/engine.py` (hashed and compared, not read) | `3dd49260542ce1e5808edb62f4347de208715d3e8901ed2f119cd0b5fecdda0a` |
| `optuna/study/_optimize.py` | `ad1b5b8e88f4f04a17924f0f01cf81035f27152d51053cf7cf13e8982b89adc2` |
| `optuna/study/study.py` | `d70e8bfde50dc5a69ef7db96c2dc3d138fcd38f347af54d065115b3d414bf260` |
| `optuna/samplers/_tpe/sampler.py` | `aa0ef08f6f745d34c6366a10ce8d826ed1f6d701550084cd0b063729e9d94388` |
| `sklearn/ensemble/_forest.py` | `92ae273c28a80b16485c2735b63df9fe8276b2d512e4f6ff48c11f0538c13134` |

Item E (LightGBM tag `v4.7.0`, upstream, fetched read only):

| File | SHA-256 |
|---|---|
| `include/LightGBM/config.h` | `9299aa58cb86cd48a05e0459bc22164502a7013a059b38210f24f34c2fc061bc` |
| `src/io/config.cpp` | `2335f222503bbaf9186fe1aa320c8043934beb929e38a48df1e89b50168a2b35` |
| `src/c_api.cpp` | `6e2bfc761c7e8cd7b809f5bd371400b7eb9df6b55aaf0d250a49bb173db1bfaa` |
| `include/LightGBM/utils/random.h` | `42a32ffe667983d6b1eab2c149ebdc0f17a77e09e56633db8f6fb6276f19c5a9` |
| `src/treelearner/feature_histogram.hpp` | `f395420933aecf71793a2d0b253c908e00559504a1f66fb3e79e397816df64a6` |
| `docs/Parameters.rst` | `ce538fc1b96150f6a61b91c47cef0611aba1dd456d147320c3f61551cfb1eaec` |
| `python-package/lightgbm/sklearn.py` | `ec64d905151f568c1e2cd288521d7c3abef65326bbe7d78a198d6631021746ed` |
| `python-package/lightgbm/basic.py` | `e93bc5035d695f5505d32e208e3cdc7c94673c422ff4ecaf6836f964498f82b7` |
| `python-package/lightgbm/engine.py` | `3dd49260542ce1e5808edb62f4347de208715d3e8901ed2f119cd0b5fecdda0a` |

## 9. Open questions for the Owner

1. PV7-3: the hold of §14 for U, X, A, B and C only, or for every result held under DEC-060?
2. PV7-6: does version 7 record UD-71 as decided, or does an `OD-P3-n` row settle it before the first fit?
3. PV7-1, PV7-2, PV7-4 and PV7-5: remedied in a protocol draft 03, or recorded under OD-P3-107 item (7) with their
   destinations?
4. RD-PV7-3: the scratch files in the session's temporary folder, read as within the brief (item E names that folder)
   or as a deviation?
