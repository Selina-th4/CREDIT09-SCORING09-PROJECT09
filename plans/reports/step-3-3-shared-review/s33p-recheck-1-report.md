# S33-p — re-check 1 of the timing-run proof P-TR, draft 03 against draft 02 (draft 01)

**Status:** draft 01, written on 2026-11-02 (`date` before the write: 19:27:08 +07) by the review session of re-check 1
of S33-c and S33-p (manual mode), turn 1, under the Owner's message of 18:50 +07 (§1 of
`review-s33c-s33p-recheck1-prompt-draft-01.md`, as the Owner gave it; not hashed by this session). This is re-check 1 of
the subject S33-p under OD-P3-107 item (1), OD-P3-135 item (3) and OD-P3-136, the first of at most two targeted
re-checks; S33-c is re-checked in the same session with its own findings, IDs, rounds and limits
(`s33c-recheck1-report-draft-01.md`). The reviewer reports, classifies and marks; no finding is closed or downgraded
here. Not a decision.

## 1. Subject and integrity

In `/Users/tranhien/CREDIT09-local-drafts/step33-execution/`, each hashed with `shasum -a 256`, equal to the list of
the prompt, with the line counts it gives:

| File | Lines | SHA-256 |
|---|---|---|
| `ptr-timing-run-proof-draft-03.md` (under re-check) | 827 | `2677d6bb1d90419fec306901a18a7f861f25d2d261312b1768124a5de39431a0` |
| `ptr-timing-run-proof-draft-02.md` (round 1) | 570 | `d013e4491c8007bef4db6533c5612ea56aa401d712ffb00d250139cdc9430771` |
| `s33p3_clip_names_check.py` | 45 | `0750fdb90f71b6517102b8af9680b4bb1b834e8a39d0fce072c549b89b785ba7` |
| `build_configuration_d_r2.py` (unchanged) | 159 | `70bf18090339c0a49b24c191520107db1081ab0dd1f7f3a67d4ded0cf7f298e0` |
| `configuration-d.json` (unchanged) | 1015 | `371e5e3fd58db72b9e2afab7240fecdde0c0bd527dd438402e751375302c9b17` |

The blocks are checked against `runner.py`, `run_report.py`, `artifacts.py`, `fold_procedure.py` and
`pipeline_common.py` at C-5 `d6607713a183dbaaa9ada4d42b99f7e99b33c01f`, with the SHA-256 values of the S33-c re-check
report §9. Draft 02 and draft 03 were compared with `diff` (exit 1, they differ); every hunk is a change that §14 of
draft 03 lists, and the blocks R-1 and R-2/R-3 are unchanged, as §14 states. `configuration-d.json` was not displayed:
a script of the session under `python3 -I`, importing only `ast`, printed counts and true or false only. No block of
P-TR, no M1 script, no one command, no S33p-3 script, no configuration script, no launcher and no report tool was run;
no evidence folder was opened.

## 2. Findings of round 1

Decisions: sheet draft 06 §B (Owner, 03:06 +07). "Resolved as decided" is the reviewer's report under OD-P3-107 item
(5); closing is the Owner's. Line numbers are those of draft 03.

| ID (round 1) | Decision | Status in re-check 1 | Evidence |
|---|---|---|---|
| S33p-1 MATERIAL, rule-4 | P-TR draft 03 writes the full return form of `splits.load_development` (object type; columns, dtypes and missing-value rules; one row per Development identifier; row order the Development order of `splits.json`; the meaning of `fold`; nothing else assumed), taken from the form the code assumes, Q-7 quoted word for word, the place and time of the Owner's answer at Pha 3 | **resolved as decided**; see S33p-10 for one missing-value detail | §8.1 (lines 626-665). Against the code at C-5: object, columns and dtypes as `development_form_problems` (`runner.py:387-422`: a `DataFrame`; each required column once; key integer without missing; label integer without missing, values 0 and 1 only; `fold` integer without missing, values 0 to 4, each present; numeric predictors of a numeric dtype; string predictors of an object or string dtype; other columns allowed; nothing converted); key and label names `SK_ID_CURR`, `TARGET` (`pipeline_common.py:22-23`); `fold` as `FOLD_COLUMN` (`runner.py:95`); row order kept as loaded (`split_fold`, `runner.py:258-274`; `load_development_rows`, `:460-467`, `reset_index(drop=True)`), the order stated as the one only Q-7 covers; meaning of `fold` as `split_fold` uses it; one row per identifier by the identifier check (`:318-334`); numeric missing as NaN and an infinite value raising (`pipeline_common.py:68-75`, called in `pipeline_onehot.py:116` and `pipeline_woe.py:154`); string missing and non-string values (`pipeline_common.py:151-158`, tests `test_models_pipeline_common.py:56` and `:98`). The line references 387-395, 258-262 and 425-467 are exact. Q-7 equals contract §F.2 lines 381-383 word for word. The place and time: at Pha 3, in the Owner's message that accepts the filled draft, recorded word for word in that day's sheet, before L-1 (G-R); the STEP 3.3 plan's "Q-7 answered before the first real call" (plan line 43) is quoted exactly. Nothing is assumed beyond the code and the contract (row order: contract §F.4, row "Read path"). |
| S33p-2 MATERIAL, rule-4 | the M1 checks of the launch blocks read the last row of plan §17 at `HEAD`, compare the protocol's SHA-256 at `HEAD` with it and its version with 7 until AG-2; "M1: equal" only when both hold | **resolved as decided**; the third equality `[PROPOSED]` judged below; see S33p-9 for the means | §6 (lines 198-204, 225-252); the same script and call in L-1 (lines 305-325, 339), L-2 (431-451, 465) and L-3 (542-562, 567). On the plan at `main` (equal at C-5 `[I]`, both SHA-256 `02c91391…`), `## 17. Protocol version register` is line 634, the header row 636, the separator 637, rows 638-642, a blank line 643: the script takes line 642, the version 7 row, cells `7` and `4acfea8c…`. `ok` needs `cells[1] == "7"` and `cells[3]` equal to the SHA-256 of the protocol blob at `HEAD`; any read or parse error prints `M1: not read, <type>` with exit 1; `M1: different` exits 2; the call ends in `|| exit 2`, so the block stops before any copy, data read or launch. |
| S33p-3 NON-MATERIAL | P-TR draft 03 states that the three S4 predictors are not in configuration D and what the clip section of each report prints; at Pha 3 the Owner's one read through a script that answers only whether the three names are the INELIGIBLE names; evidence 19 records it | **resolved as decided** for P-TR; the Pha 3 read and evidence 19 **recorded at their destination** | §4 configuration row (line 117), §10 (lines 714-720), §12 C-3 (line 753). This session's own check (`ast` only): `numeric_predictors` 488, `string_predictors` 15, `eligible_predictors` 503, `excluded_sources` 0; each of the three names of `CLIPPED_PREDICTORS` (`pipeline_common.py:31-35`) false in all four lists; this agrees with C-3. The S33p-3 script (read, not run) copies `CLIPPED_PREDICTORS` and `CONFIGURATION_FIELDS` as the code at C-5 holds them, prints only yes or no per name and counts, and fails closed on another form. The clip lines of §10 follow `run_report.py:198-212` and `runner.py:649`, `:761-764`: three LR fold-jobs in stage 1 give nine lines, eight in stage 2 give 24, never `- none`. |
| S33p-4 OBSERVATION | `git merge-base --is-ancestor <U-1> HEAD` in the guards of L-1 and L-2 | **resolved as decided** | §6 (lines 205-206); L-1 line 340, L-2 line 466; a placeholder or an unknown commit makes git fail, which takes the `else` branch and stops. |
| S33p-5 OBSERVATION | V-1 and V-2 checked at Pha 3 | **recorded at its destination** | §12 V-1 and V-2 (lines 757-758). `docs/17` line 36 holds the pin of §4 (`524b713a…`) in both columns, result EQUAL. |
| S33p-6 OBSERVATION | at Pha 3, in the Owner's terminal, `docs/17` line 83 against the value E9-1 prints, recorded equal or different | **recorded at its destination** | §12 V-3 (line 759). |
| S33p-7 OBSERVATION | the reading of Q-2 as an `OD33-n` row at AG-1 | **recorded at its destination** | §5 (lines 148-149), §13 (line 788); the row itself follows at AG-1. |
| S33p-8 OBSERVATION | the git read of `E09_SCRIPT` by `git cat-file blob` with `GIT_NO_REPLACE_OBJECTS=1`, `GIT_CONFIG_NOSYSTEM=1` and `GIT_CONFIG_GLOBAL=/dev/null` | **resolved as decided** | §3 (lines 84-86), §5 (lines 141, 156-157), E9-1 (176-177), L-1 (328-329), L-2 (454-455); the environment adds the three variables to the inherited one; the bytes hashed are those of the blob. |

**The third equality of M1, `[PROPOSED]` (§6, lines 202-203), as a statement for the Owner.** The script also requires
that the SHA-256 passed to the launcher (`PROTOCOL_V7`) equal the register row and the protocol at `HEAD`. It goes
beyond sheet 06 §B. It can only turn `equal` into `different`, never the reverse, so it adds no false PASS. It ties the
manifest's `protocol_sha256`, which the launcher records without checking, to the protocol that M1 checked. It also
catches a protocol and its register row changed together, which the two equalities of the decision alone would pass.
Its cost is that `M1: different` has two causes under one word. The reviewer finds it sound and recommends that the
Owner approve it explicitly with the acceptance of P-TR; a distinct message for the third cause is optional.

## 3. New findings of re-check 1

### S33p-9 — OBSERVATION; not rule-4

**The M1 check of the blocks uses `git cat-file blob` and Python's `hashlib`, not the means that contract row M1 names.**

- Where: P-TR draft 03 §3 (lines 84-86), §6 (lines 198-200, 228-248) and the three launch blocks.
- Evidence: contract §D, row M1 (line 287), "Verified by": "`git show <commit>:<path>` for the protocol and the PHASE 3
  plan, hashed with `shasum -a 256`; the §17 rows compared". Draft 02 used `git show HEAD:<protocol> | shasum -a 256`.
  Draft 03 reads both files with `git cat-file blob` in the cleaned environment and hashes with `hashlib.sha256`. For a
  committed text file both give the bytes of the blob `[I]`. The S33p-8 decision names the new git read for `E09_SCRIPT`
  only; draft 03 extends it to M1 (§13, line 790: "the M1 script reads the same way").
- Why OBSERVATION: the means is equal or stricter; it cannot pass what the contract's means would block.
- Remedy (proposed): the Owner records, with the acceptance of P-TR at Pha 3 or with the S33p-7 and S33p-8 rows at
  AG-1, that the blocks' M1 is this script; or the script reads with `git show`.

### S33p-10 — OBSERVATION; not rule-4

**§8.1 names NaN as the missing value of numeric predictors but does not name what the code treats as missing in a
string predictor.**

- Where: P-TR draft 03 §8.1 (lines 649-654).
- Evidence: the decision on S33p-1 asks for the missing-value rules. For string predictors §8.1 says `[I]` "a missing
  value is allowed and mapped by its presence in fold-train", without saying which values count as missing. The code
  takes as missing whatever `pandas` `isna`/`notna` reports (`pipeline_common.py:153`, `:188`, `:203`: `None`, NaN or
  `pd.NA`), so an empty string is a category, not a missing value; numeric predictors of a nullable dtype pass the
  dtype check and their `pd.NA` becomes NaN (`pipeline_common.py:74`, `:106`). The form adds no assumption beyond the
  code, so S33p-1 stays resolved; the Owner's "yes" to Q-7 covers only what the form writes.
- Remedy (proposed): one clause in the next draft of §8.1: "a missing value is one that `pandas.isna` reports (`None`,
  NaN, `pd.NA`); an empty string is a category".

No finding under OD-P3-107 item (3).

## 4. The checks of item F (S33-p)

1. Round-1 findings: §2.
2. S33p-1: §2, row S33p-1.
3. S33p-2: §2, row S33p-2, and the judgment of the third equality.
4. S33p-3, S33p-4, S33p-8: §2. The ancestor check is in the guards of L-1 and L-2 only, as decided. The git reads are
   `git cat-file blob` in the cleaned environment in `E09_SCRIPT` and in the M1 script (S33p-9).
5. Draft 03 against the printed lines of C-5, block by block:
   - The two check lines: `- identifier check: <word>` and `- split-file check: <word>`, `not recorded` when absent, in
     the gate, stage-2 and U scoring headers, not in the budget header (`run_report.py:240-251`, `:264`, `:287-290`,
     `:319-321`, `:367`): §10 lines 705-707, 721, 731-732 agree.
   - The three budget lines per model, the counts 35 and 45 and the configuration lists (`run_report.py:351-356`):
     §10 lines 726-731 agree.
   - `<name> not in the configuration` (`run_report.py:209`): §10 line 717 agrees.
   - The shared inputs: the refusal text `the two stages differ in their code commit, protocol, configuration or pinned
     inputs` (`runner.py:176`) at L-2, before any data is read (`:1399-1400`), and at L-3 (`:1463-1464`); `the stage-2
     manifest names another stage-1 manifest` (`:1462`), reaching the terminal as `REFUSED: …` through
     `launch_timing_record` (`:1507-1510`) and `main` (`:1667-1669`): §4 lines 131-136, §7 lines 496-498 and 584-586,
     §9 lines 680-681 agree.
   - `REFUSED: invalid arguments` and exit 2 (`runner.py:1598-1611`; `SystemExit(2)` passes through
     `sys.exit(runner.main())` of the parent entry): §3 lines 82-83, §4 line 136, §7 line 373, §9 line 682 agree.
   - L-2 on the code commit of L-1 (R-7): the guard `[ "$CODE_COMMIT" = "$STAGE1_COMMIT" ]` (line 467), before the copy;
     R-7 in §12 (line 765). It agrees with the launcher, which would refuse another commit. Its consequence for a
     relaunch is recorded in §9 (lines 689-692) as `[I]` and is the subject of S33c-13 of the S33-c report.
   - The M5 copy: `05-d6607713a183` in A-1, L-1, L-2 and L-3 (lines 261, 289, 412, 532); copy 05's tree holds 65 files
     after the Pha 2 runs and its name list equals copy 04's (`pha2-record-draft-01.md` §2 line 31, §4 lines 63-65), so
     `diff -rq` can answer same. A-1 takes its copy number from R-6 (lines 262, 264) in place of the fixed `05`.
   - Each block against `runner.py` and `run_report.py` at C-5: the subcommands `timing-stage-1`, `timing-stage-2`,
     `timing-record` (`runner.py:1640-1643`) and `gate`, `stage-2`, `budget` (`run_report.py:25`, `:421`); every option
     passed exists and every required one is passed (`runner.py:1614-1628`, `:1646-1657`; `run_report.py:421-427`); the
     manifest name `run-manifest.json` (`artifacts.py:29`); the printed lines `TIMING STAGE n: completed|halted;
     manifest SHA-256 <h>` (`runner.py:1414`), `BLOCKED: <reasons>` (`:1377-1379`, `:1405`), `TIMING RECORD: written;
     SHA-256 <h>` (`:1512`), `ERROR: <type>` (`:1672`), `REPORT WRITTEN: <name>` and `REFUSED: <type>`
     (`run_report.py:449-452`); exit statuses 0 and 2. The M1 script, the ancestor check and the R-7 guard each stop the
     block with exit 2 on failure. No block found that would not run as written or would run something other than it
     states.
6. Statements of the changed parts not supported by the files of items A to C: none found beyond S33p-9 and S33p-10.
   The `[I]` statements of §6 (line 251), §8 (lines 598-599), §9 (lines 689-692) and §10 (lines 715-720) agree with the
   code at C-5 as read.

## 5. Notes (unclassified)

- The M1 script reads `cells[1]` and `cells[3]` outside its `try`: a last row with fewer than four cells would end the
  script with a traceback (exit 1) instead of `M1: not read`; the block still stops (`|| exit 2`).
- The permission for the run of `s33p3_clip_names_check.py`, given as the Owner's message of 18:17 +07, item 3 (c)
  (P-TR §1 line 42, status line), is not in the files given: sheet draft 10 records items 1 and 2 of that message only.
  The result C-3 is confirmed independently (§2, row S33p-3).
- Q-3 of sheet draft 03 (01:11 +07) names "bản sao 05" of the merge commit compared with copy 04; after C-5 copy 05 is
  the M5 copy and draft 03 follows contract row M8 ("the branch-head copy of M5") with R-6. The Owner may record that
  Q-3's copy numbers are superseded.
- P-TR §1 says the contract and the STEP 3.3 plan were read at `d6607713…`; this session read them from `main` only
  (item C), with the same SHA-256; that they are equal at C-5 is `[I]` (the branch changed only `src/` and `tests/`).
- If the Owner's decision on S33c-13 changes how a stage is relaunched, P-TR changes with it in a later draft, which
  this re-check does not cover.

## 6. Verdict

**PASS WITH CONDITIONS.** S33p-1 and S33p-2 (MATERIAL, rule-4) resolved as decided; S33p-3, S33p-4 and S33p-8 resolved
as decided; S33p-5, S33p-6 and S33p-7, and the Pha 3 part of S33p-3, recorded at their destinations. New: S33p-9 and
S33p-10, OBSERVATION. No MATERIAL or rule-4 finding of S33-p is open. Conditions: the Owner's decision on the third
equality of M1 `[PROPOSED]`; the items of Pha 3 (Q-7 answered on the form of §8.1, V-1 to V-3, the INELIGIBLE read of
S33p-3, every slot of §12 filled) before acceptance; any change of P-TR that the Owner's decision on S33c-13 requires.
Closing S33p-1 and S33p-2 is the Owner's (OD-P3-107 items (4) and (5)).

## 7. Deviations of this session

As the S33-c re-check report §8 records them: the task-list update sent with the first `wc -l`; the `wc -l` run as
`/bin/bash -c`; the memory index and hook outputs placed in context by the harness and not used; lines 40-66 of
`decision-sheet-2026-11-01-draft-04.md`; `grep -F -A 4` once. None touched a file of this subject.

## 8. Files read or hashed, with the SHA-256 computed by this session

The five files of §1, and every file of the S33-c re-check report §9 with the same values; for this subject in
particular: `runner.py` (C-5) `fb88aa2d951f1527ec25d457ccb53e3d4ca7201f0d7bd11a40121f7af09e3a0c`, `run_report.py` (C-5)
`c6d86f42255af5eae3169195390325024668e806833ea15656037f273c0e89b0`, `artifacts.py` (C-5)
`79dc00c3f5f3f7e25a1c8e67b4c61ffb09e1479c06385316d02641177b0b20d5`, `pipeline_common.py` (C-5)
`436eb40f9ec7fa6c8e8af449bdbcd825b586fd31a19d3e36d8152c5a2ab4f35f`, `pipeline_onehot.py` (C-5)
`a4baeeb7884ed7b963a4f98a4612d0e610c7b01d9de0d9174b984e2daa1b8ee2`, `pipeline_woe.py` (C-5)
`a525d978f1c39d9837449dc9a92012bf54874cfb9d5500be8d85f48a080cfe5e`, `tests/test_models_pipeline_common.py` (C-5)
`639d27c8a11632c882828fc38059e364b12066f79dd96487921a23b8f202fb3a`, `s33p-review-report-draft-01.md`
`94e52198a837e1ca7740f2b1b2c99b5b358a89815e12d533f992c1ed07fb0551`, sheets of 2026-11-02 drafts 03
`36cb368fef80c16747f732cc7fbde2f75bac2198f29d728e705011067ef61f02`, 06
`4c01cd0419b2596ad22bba5937b5887d8b7df6d75596a0c6ef491a15d22b89c7`, 07
`00151457db1014d3e38f6d570d4a77f12a59dd1f27d5e9268e726b7dc31bda5f` and 10
`30342d3a1c0b1de6c471755f3e7c398c7533f19b8c57f4bd4ce05f6c45ebe30e`, `pha2-record-draft-01.md`
`09c3a0d7749f6a053d89daec961abb2104b6be18a677a4db23a3b8950cfe3ade`, `pha1-proof-tests-copy04-draft-01.md`
`315946cf6fcf057967e67048ac6e60f9fbeb1bf35c46213ee36ec56d0746edbf`, the contract
`94ee49fdc6a39895bb58e4c759b7fa159fb630c07e47c310b2d488e4b31ce691`, the STEP 3.3 plan
`14a5035b96c23b09bc366c662f32ae3ae0acc5cdd13d04b6983d286c482cd6f3`, the PHASE 3 plan
`02c9139145bc3e918f1cdcce399f05b7244f1ae164cb64c0f2ac733020043f5f`, the protocol
`4acfea8c7899504530079f012d907eb9e610fd01125c8158a2db9cfa96db99d6`, `docs/17`
`dbdc2fda23aedc3bf0cf985bdfa91299b614d4d9fd04bcb1cb5efe8a7c7b8bc8` (lines 36 and 194-199 only).
