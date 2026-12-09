# Integration report: PHASE 10

Status: version 2, a draft for the Owner, to replace the committed version, which was written before review (3). This version handles the findings of review (3) that concern the report (section 10). Every figure in this report is quoted from a row of `plans/260925-roadmap-phase-0-10/execution-contract-phase-10.md` as committed, through a build script that stops when a quoted phrase is not in its row. A mark [UNVERIFIED], [INFERRED] or [NOT VERIFIED] carries over from its row; "relayed" means that the figure is the Owner's paste or statement and that no session saw the screen or the file. The scores, grades and limits shown by the system are simulated; this report makes no claim about real credit decisions.

## 1. Scope

PHASE 10 checks the whole chain: the offline pipeline, the local scoring service, the server-side proxy of the interface and the interface. It ran: a partial re-run of the pipeline under package (iii) with its comparison (section 5); the end-to-end specs of the interface (tier S against the synthetic service); an Owner checklist on the locked entry (tier L), with a re-run of two of its lines after a label fix (section 3); an HTTP comparison of offline against served answers; timing of both service modes; the one-command launch in three modes; a fresh-clone check. In a fresh clone `data/` and `artifacts/` are absent, so the pipeline, the locked mode and tier L were not run there.

The test split of PHASE 4 was not opened. The evidence kept is the one the rows hold: the unlock log and the hashes under `artifacts/` and `docs/` were unchanged after every stage (the lists of every file under those folders before and after stage a, before and after the run of row 14 and before and after stage b have the same number of lines (1048) and `cmp` exited 0 each time), and the test-split outputs of row 2 are compared only by their SHA-256 against the hash already recorded in a committed record, with no read of the test-split folder.

**Deviation from the rules of the locked entry, recorded in row OD-P10-10:** the Owner sent a screenshot showing a sample profile's score and pasted Terminal histories with paths the Owner holds (twice; in the later paste one line assigned the path of the unlock log), and the advisory session saw them; no value or path was copied into any file; after the commit and the push the Owner pasted the whole Terminal history again, with paths the Owner holds (the unlock log, the refit and the calibrator), the advisory session saw them, and no path was copied into any file. The re-run of tier L lines of 09/12/2026 had the same kind of deviation (row OD-P10-26): the advisory session saw 33 screenshots of the Owner's that show a sample profile's score, grade, limit and reason points; no figure was copied into any file.

## 2. Service layer and API contract version 4

API contract version 4 (`docs/api-contract.md`, SHA-256 597dcb1a43442323f668b832531f40a0744ce8c9cfc27e0370fa8e495279a6bf) was approved in row OD-P10-5. Items closed there: RP8-2 (b), RP8-3, RP8-4, RP8-5, RP8-9, RP8-10, RP8-11, RP8-18, RP8-19, P8-C6, P93-j, the 14 cells of section 8.3 and the 34 start reasons of section 8.5.

Checks recorded in row OD-P10-6: before version 4 the API test modules together gave 1 failed (the codes test, expected while the contract was version 3) and 482 passed; after it the codes module gave 4 passed; the interface T-3 spec gave 11 passed. The whole API suite was not run again after version 4 (row OD-P10-6). Review (2): no finding of the highest severity; 4 medium, 8 low and 9 notes in total with its addendum.

Recorded deviation and limit (row OD-P10-5): the Pha 1 code was committed before review (2), against the order of the PHASE 10 contract; the allow-list of stricter constructs in `tests/test_phase8_api_purity.py` is by site (module, function, construct), not by count.

## 3. Interface tests

**The 12 tests and the counts** (row OD-P10-11, relayed by the advisory session from the Owner's blocks): unit 255 of 255; fixture end-to-end 313 passed, 12 skipped; fixture screenshots 3 passed, 2 skipped; service run 9 passed, 3 skipped [UNVERIFIED: no session saw the screens]. Gate AG-P10-E2E also asks that the counts after `npm ci` equal those of block 30 of PHASE 9; the row says their comparison with the block 30 counts was not seen [UNVERIFIED]. The `git diff` of `frontend/` between the tag `phase9-closed` and the working tree shows only the added spec `service-chain.spec.ts`, so the PHASE 9 specs and the interface sources are unchanged.

**Tier S** (the service-chain spec against the synthetic service, 11 tests): the Owner's run of the service-chain spec: 11 passed, 0 failed, exit 0, relayed by the advisory session from the Owner's run; no session saw the screen [UNVERIFIED]. Two groups of that run were named in the rows: P93-v, the English pages (tests 10 and 11 passed on the service chain), and P93-j, the extra keys of the service bodies (test 7 of that spec passed in the same run, against the key sets of API contract version 4 (row OD-P10-5) [UNVERIFIED: relayed, not seen]). The fresh-clone check of 09/12/2026 ran the spec again and a session read the output: `11 passed (40.4s)`.

**Tier L** (Owner checklist on the locked entry), run by the Owner on the locked entry with the service at commit 0d10e5c: 19 passed, 1 substitute (L19), 2 failed (L7, L16), of 22 lines. L8 passed by the Owner's statement. L7 and L16 failed for one cause: the reasons text shows raw feature column names, against section 14 of `docs/ui-ux-contract.md`. L16 has a second point whose intent is unclear: the sample profile names stay Vietnamese on the English page [UNVERIFIED: intended or a fault]. L19 is a substitute: the Owner zoomed the whole page, not the text alone, and no part was cut; text-only zoom could not be checked; it is a limitation, not a pass.

**The label fix and the re-run of L7 and L16** (row OD-P10-26): commit `9fc04fb995f255b4cf611d0730a069ad450e76e9` recorded. It changes the labels so that a feature whose description another feature also has shows fixed words in place of the column name. No row recorded it before row OD-P10-26, and row OD-P10-26 records a scope exception: contract section A puts "any change of `src/explain/`" out of scope, and the commit changed `src/explain/business_labels.py`, the two label documents and one line of an earlier row of the PHASE 8 contract. The Owner's words and reason at the time are not among the inputs of the advisory session [NOT VERIFIED]. Because the checklist above ran before this commit, that evidence was for an earlier tree. On 09/12/2026 the Owner re-ran only L7 and L16 and the HTTP comparison, on the locked entry, with the service at the closure tree: L7 and L16 passed, by sight on three sample profiles in both languages. The other 19 lines of the checklist were not run again, and whether the label fix touches any of them is not checked [NOT VERIFIED]. The re-run keeps these items [UNVERIFIED]: the tail of the waterfall of profile C in Vietnamese was not seen; the "how to read the chart" box was seen open on profile A only; the What-if was run only on its "no change" branch and only on profile A in English; Chrome's developer tools counted four warnings after one reload that were not listed and whose source is unknown; the last two screenshots are of profile C by the Owner's words, the pages do not show the name. Finding F-7 of the fresh-clone check (section 8) is not explained by this commit.

**Offline against served** on the locked entry in STEP 10.2: offline versus served `equal k of k`: on the locked entry `equal 40 of 40`, `equal 3 of 3`, `equal 40 of 40`, exit 0, as recorded in row OD-P10-10 (the Owner's statement in chat; no result file read by a session). The first run stopped with `ERROR: ExplanationRefused`, exit 2, because a path variable in the third Terminal tab still pointed at another entry; one rerun gave the result. The comparison was run once more on 09/12/2026 after the label fix, exit 0, from the Owner's pasted output (row OD-P10-26): `loopback fixtures equal 40 of 40`, `loopback assessments equal 3 of 3`, `interface fixtures equal 40 of 40`.

**Phone width** (row OD-P10-9): at a viewport width of 819 px or less the top bar hides the product descriptor; a recorded display choice of PHASE 9, not a fault.

**Gate AG-P10-E2E** was granted with one exception (row OD-P10-11): the tier L condition "passed" is not met as written (L7, L16, L19). **Closure gate P10-C3 has the same condition and its exception is decided by the Owner at the closure; it is open in this draft.** The re-run above changes what is known about L7 and L16 but not about L19, and it covers two lines of 22.

## 4. Python suite and the known failing set

The Owner's measurement for gate P10-C4 (row OD-P10-22, clean tree, HEAD `b7d8af49868ee89cd4a85192907f3a571e6f6620`): 3439 passed, 1 xfailed, 340.96 seconds; this is the Owner's run, relayed. Between that commit and the closure candidate (the eight commits after it) no file of `src`, `scripts`, `tests` or `frontend` changed: `git diff --stat b7d8af4 HEAD -- src scripts tests frontend` printed nothing [READ by the advisory session at HEAD `ffe0f629c6699c34137a14c1ad0e1baedf234885` on 09/12/2026; not recorded in a row]. Whether any test reads the README, the contract or the documents that those commits changed is not checked [NOT VERIFIED]. The single full run on the closure tree is the Owner's work at the closure (gate P10-C4) and its result goes to the closure row, not into this version.

How the known failing set ended (rows OD-P10-10, OD-P10-16 and OD-P10-17): in STEP 10.2 the 113 errors outside the first known set were traced to the isolation guard of the explanation tests and fixed in commit 0d10e5c; the known set therefore grew by one group, and that group is gone, so "the set never grows" holds only with that stated exception. The run on that tree gave `1 failed, 3428 passed, 89 warnings in 343.16s (0:05:43)`, a rerun of the Owner relayed by the advisory session, with [UNVERIFIED: the end time of the rerun, its exit code, and that the tracked tree was clean at the run (not re-checked); no session file holds this screen.] The remaining node, `tests/test_models_library_checks.py::test_lightgbm_leaf_minimum_counts_the_bagged_rows_of_each_tree`, is that failed test by inference ([INFERENCE: the one failed test of the whole suite is that node; valid only if both runs saw the same tree and no test flaps.]). It was then marked as a strict expected failure (`pytest.mark.xfail(strict=True, reason=...)`) with a technical reason; the cause, from an experiment and not from the library source, is that LightGBM applies `min_child_samples` to an estimate computed from the hessians. No product code reads that test's result. The strict expected failure replaces a failing node; it does not fix the LightGBM behaviour.

**Deviations and limits recorded in the rows** (the first version of this report omitted them):

- Deviation from protocol section 12 (stated): section 12 lets a node be fixed or skipped with a named environmental reason, and row OD-P10-16 allows a third outcome for this one node.
- Time box of cell P10-2: 4 hours from 04:24:59 to 08:24:59 on 07/12/2026; the Pha 3 test work above was done after the box ended; the box is not extended, the work done after its end is recorded as it stands.
- Test changes of STEP 10.2 (commit 0d10e5c, row OD-P10-10), four items: (1) `tests/explain_synthetic.py`: the isolation check runs only when `GIT_CEILING_DIRECTORIES` holds a parent of the tests' root, i.e. inside an isolated copy; in the real repository it checks nothing by design; (2) `tests/test_phase3_intake.py`: the complete-run test removes `src.pipeline.splits` from `sys.modules` and from the package before the run, so its last assertion no longer depends on test order; coverage lost: an import of the splits module at the top of the test file is no longer caught; (3) `tests/test_regression.py`: the real-manifest test pins the SHA-256 of `src/config.py`, so any further change of that file fails the test until an Owner decision updates the constant; (4) the two tests `test_predictor_all_one_in_fold_train_is_neutral_at_prediction` and `test_predictor_missing_in_fold_train_is_neutral_at_prediction` removed by Owner decision, with the coverage lost listed in the row.
- Skips: row OD-P10-10 records that the cause of the three skips is unknown; they appear in some runs only; row OD-P10-17 gives a cause for the three skips of its own run: the three skips caused by the unclean tracked tree of the uncommitted patch. Whether the earlier skips had the same cause is not stated [INFERRED only].
- Hygiene before every commit (gate P10-C4): the rows record it for the launch of row 14 (`31 passed`, hygiene test with the refit-copy test) and for the fresh clone (hygiene test `21 passed`); no row records it for the other commits [NOT VERIFIED].

## 5. Re-run of the pipeline and its comparison

Appendix A holds the comparison record. **What this re-run is, and is not.** `plan.md` asks for a re-run "từ dữ liệu thô"; the contract narrowed it, as a stated deviation, to package (iii) (row OD-P10-1). Under package (iii) only rows 1 and 2 of the re-run table (STEP 2.1 staging and the STEP 2.2 split) re-run from the raw data, under a fresh root. Row OD-P10-1 also records that rows 3 to 7 (the PHASE 2 builders of STEP 2.3 to 2.7) and the PHASE 2 regression, gate and determinism builds of rows 9b and 10b are not re-run and rest on the PHASE 2 determinism evidence and the committed hashes; in row OD-P10-4, rows 8 and 9a (every command of `scripts/audit_features.py`) and row 10a (`scripts/phase2_handoff.py`, `build` and `validate`) move to not re-run; and rows 12 (the STEP 3.4 search) and 16 (the opening module, which reads the test split) are listed as never run in the table of protocol section 10. The other rows re-ran on the existing Development files. So "byte-equal" below means that every artifact the re-run produced and compared equals its original; it does not mean that the feature construction was rebuilt from the raw data.

**How it was run.** The re-run is a composite of four runs under three output roots, not one run of `scripts/run_pipeline.sh`:

1. Stage a of 08/12/2026, output root `credit09-rerun-p10-01`, code commit `897d63674b2286ec750eb2f69c0a06eb08fea3e7` (row OD-P10-13): row 01 exit 0; row 02 exit 2; row 11 exit 2; row 13 skipped by the script because row 11 failed; rows 15, 17, 18, 19, 20 and 21 exit 0.
2. The make-up of rows 11 and 13, output root `credit09-rerun-p10-02`, code commit `723c757fb1299c3561e04d25a4bd21c9ecb30577` (row OD-P10-14).
3. Row 14 (the seven refit runs), output root `credit09-rerun-p10-03`, through copies: `scripts/run_pipeline_02.sh`, a copy of `scripts/run_pipeline.sh` in which only line 73 names `src.models.refit_runs_02`, and `src/models/refit_runs_02.py`, code commit `9c11e7094eb143826f07b4361ac37d86e5e27732` (rows OD-P10-15 and OD-P10-17). The gates ask for "the re-run done by `run_pipeline.sh`"; row OD-P10-15 reads that, for row 14 only, as met by the copy.
4. Stage b with row 23, code commit `da341b87d7fab364f74390e440232f9afb93d700` (row OD-P10-20), after gate AG-P10-API.

**The second-run rule** (protocol section 8): the Owner read it as reading A, so the make-up of rows 11 and 13 is the first complete run of those rows, and row OD-P10-21 records that no file that stage a ran changed after it.

**Result.** Every compared artifact is byte-equal or equal by the rule of its class, and no artifact is `differs`; the gate AG-P10-RUN was passed by the Owner on 09/12/2026 at 12:54 (row OD-P10-21).

**What went wrong on the way,** recorded in rows OD-P10-13 and OD-P10-12: the cause of row 11 was that the line `run 11 score-u` of arguments file 02 had no `--model`, an error of the fill script, not of the repository; rows 11 and 13 were made up in a second stage; row 02 ended with exit 2 (the verdict STOP foreseen for evidence 09 and report 09) and stays a limitation. The pin file for the UD-58 analysis was recreated by the Owner (row OD-P10-12): 48 lines, 85 matches, 0 mismatches.

**What the `ud58.json` comparison means.** Row OD-P10-12 records that the analysis therefore describes the original runs, not the `-02` runs: `ud58.json` read the seeded original runs, so its byte-equality is not a reproduction test of the re-run runs. Open items of row OD-P10-12: the deleted original and the recreated file are known to be the same file by equal SHA-256 only, not compared byte by byte (the original no longer exists); the `BASE` commit differs from the one of the original pin file, and the equal SHA-256 shows that the 48 pinned lines did not change between the two commits `[INFERENCE]`.

## 6. Timing

Plan (row OD-P10-22): on the synthetic entry 5 cold starts and 30 warm calls per endpoint; on the locked entry 3 cold starts and 20 warm calls per endpoint. All four numbers are estimates [ƯỚC TÍNH], not derived from a measurement; no pass or fail target was set after a result was seen, and the one gate is that no call reaches the proxy timeout of 15 seconds. The origin of the 15 seconds: the advisory session did not find a value in a cell of the PHASE 9 contract, so the code constant is the one used [READ] (the constant `UPSTREAM_TIMEOUT_MS` of `frontend/src/server/api-client.ts`); protocol section 7 names cell P9-6 as the source, which was not found. Whether the calls of the timing script pass through the proxy is not stated in the rows [NOT VERIFIED].

Result (row OD-P10-23): synthetic entry 5 cold starts, 210 calls, calls at the proxy timeout 0; locked entry 3 cold starts, 140 calls, calls at the proxy timeout 0. Median and maximum in milliseconds, synthetic entry then locked entry, as printed by the Owner's summary script and pasted by the Owner:

- cold start 2182.0 and 2239.3, then 2453.3 and 2466.7
- `application` 0.5 and 0.7, then 0.6 and 1.1
- `applications` 0.5 and 0.6, then 0.5 and 1.2
- `assessment` 5.8 and 6.4, then 46.2 and 76.2
- `codes` 1.1 and 1.3, then 1.2 and 1.5
- `rules` 0.6 and 0.7, then 0.6 and 0.8
- `whatif-evaluated` 10.5 and 11.3, then 89.5 and 123.6
- `whatif-refused` 0.7 and 0.8, then 0.8 and 0.9

Protocol section 7 asks that the median and the maximum be recorded with the machine and the Node, Python and package versions. Row OD-P10-23 says that the machine and the versions are in the two JSON files `timing-synthetic-01.json` and `timing-locked-01.json` outside the repository, and their hashes are not recorded [NOT VERIFIED beyond the Owner's paste]; the machine and the versions are therefore not in this report. The interface time to a rendered result page, which protocol section 7 lists as observed, was planned as a measurement of the tier S spec (the interface time to a rendered result page is measured by the tier S spec of STEP 10.2, run at STEP 10.3b); no row records a result or a decision to drop it [NOT VERIFIED].

## 7. Package

`scripts/launch.sh` starts the interface alone (`fixtures`), with the synthetic service (`synthetic`) or with the locked-entry service (`locked`, Owner only). Launch checks of row OD-P10-23: `fixtures` ran and the list page was seen; `synthetic`: the Owner did not say whether the synthetic page showed profiles from the service, so this mode is checked by launch and by the timing run only [NOT VERIFIED by sight] in the main repository (the fresh clone later gave sight evidence, section 8); `locked`: the Owner did not say whether the result page opened [NOT VERIFIED]. Dependency counts printed by the Owner's block (row OD-P10-23): `requirements.in` 16 direct, `requirements.txt` 142 locked, frontend 4 direct, 7 direct development, 124 in the frontend lock. The README was updated in commit `c0be1090f54161e79fe196565f686de789bf33a0` and corrected after the fresh-clone check in commit `939a32966bddc631f5fc1ae678a5c59a948bbf92`.

## 8. Fresh-clone check

Run by the Owner on 09/12/2026 in a new clone of `origin/main` at `bd23e563e3841c8e6e2f2812bdd085c3e0d4a493`, following README text. Passed: environment, hygiene (`21 passed`), `npm ci` (`added 68 packages, and audited 69 packages`), type check, unit tests, build, `launch.sh` in `fixtures` and `synthetic` with the synthetic page and a result page seen by the Owner, and tier S (`11 passed (40.4s)`). Not passed: the Python suite, `8 failed, 3417 passed, 1 xfailed, 89 warnings, 14 errors in 367.97s`, made of 5 tests of `tests/test_phase8_api_import_origin.py` and 17 tests of `tests/test_audit_features.py`.

| Finding | What | Status |
|---|---|---|
| F-1 | the README made the environment inside the repository tree, which the import-origin tests refuse | README fixed |
| F-2 | audit-feature tests need files that the pipeline writes to `artifacts/`, absent in a clone | README sentence added; tests unchanged |
| F-3 | the README said the interface lock file pins packages (124 in the frontend lock) while `npm ci` printed added 68 packages | README wording fixed; that the difference is optional platform entries is [INFERRED] and not counted |
| F-4 | `scripts/launch.sh` is not an executable file | README starts it with `bash`; file mode unchanged |
| F-5 | the script has a fixed default Python path | README names the `--python` option; script unchanged |
| F-6 | the README did not describe the tier S commands | section added |
| F-7 | a reason-code label on the synthetic result page shows the column name `DAYS_EMPLOYED` | open; its cause is not known: commit 9fc04fb is already in the tree of the clone (row OD-P10-26), so it is not what that commit fixed, and the earlier remark that F-7 resembles the cause of L7 and L16 is withdrawn |
| F-8 | the README section "Trạng thái" still states PHASE 0 and PHASE 1 as current | open; to be fixed with the closing documents |

The README fixes are in commit `939a32966bddc631f5fc1ae678a5c59a948bbf92` (`README.md` only, 39 insertions and 8 deletions). The README commands of the new text (the environment outside the repository, `bash` start, the tier S commands) were **not run as written**; the clone was run with its own in-repository environment and `--python`. The second pass of the check is owed at the opening of PHASE 11 (protocol section 14). Gate P10-C6 reads "passed from README text alone"; the first pass found faults that were fixed after the run, so this report records C6 as not met as written (the suite failed in the clone and the fixed README commands were not run), with the findings fixed after the run and the second pass owed, for the Owner to accept or refuse at the gate.

## 9. Limitations

1. Re-run: the re-run is partial under package (iii) (section 5): rows 3 to 7, 9b and 10b, 8, 9a and 10a are not re-run, rows 12 and 16 never run; row 02 ended with exit 2 in stage a and the committed file that holds the recorded hash of its test-split output was not named [NOT VERIFIED]; `ud58.json` compares the analysis of the original runs, not of the new runs, and the pin file has the open items of section 5; no T record exists in the new runs because the study run is a seeded copy [INFERRED]; no `scores.json` was compared byte against byte; the items listed under "Not compared" in Appendix A; row 14 is compared by prediction hashes only; the re-run is a composite of four runs under three output roots, and row 14 ran through copies.
2. Package (iii) and the thesis: the deviation of package (iii) and its widening to rows 8, 9a and 10a (row OD-P10-4) are written in the thesis limitations.
3. Tier L: L19 is a substitute; L7 and L16 failed at STEP 10.2 and passed in the re-run of 09/12/2026 after the label fix, with the unverified items of section 3; the other 19 lines were run before the label fix and not run again; the sample profile names stay Vietnamese on the English page and whether that is intended is [UNVERIFIED].
4. Tier S and test counts: the tier S figure of 07/12/2026 and the counts of the 12 tests were relayed and unverified; the comparison with the block 30 counts was not seen; the figure of the fresh-clone check was read from the output.
5. Offline against served: the first run of the HTTP comparison stopped with `ERROR: ExplanationRefused`, exit 2, because of a Terminal path variable, and one rerun gave the result; the STEP 10.2 result is the Owner's statement in chat, and the re-run of 09/12/2026 gave the same three lines.
6. Timing: no target was set; the two timing files are not hashed in any row; the machine and the versions are only in those files; the interface time to a rendered result page is not recorded.
7. Fresh clone: the second pass is owed; the new README commands were not run as written; pipeline, locked mode and tier L are not run in a clone; F-7 and F-8 are open.
8. Python suite: some coverage was removed by test changes (section 4); the strict expected failure does not fix the LightGBM behaviour; the suite figure is the Owner's run at `b7d8af4`, relayed; the time box of cell P10-2 was overrun and recorded; hygiene before every commit has evidence in two rows only; the three skips of earlier runs are explained for one run only.
9. Data rule: the advisory session saw screenshots and Terminal histories that the locked-entry rule keeps out of a session (section 1); nothing was copied into a file.
10. Single machine, loopback only, no authentication: a local demo (PHASE 8 protocol section 11). Scores, grades and limits are simulated.
11. Recorded only, from the PHASE 8 review (row OD-P10-1): RP8-12: recorded only (the git time-out at start fails closed); RP8-13: recorded only (the `field` echo; no request size limit, a local demo); RP8-16: recorded only (the rows summarise the two drafts).
12. Thesis items (testing chapter and limitations, protocol section 17): RP8-5 (the oracle and the API share their inputs in PHASE 8); RP8-11 (a reason code possibly not reachable); RP8-15 (the grade a relative order, simulated; the demo profiles not like real customers).

## 10. Review (3)

A fresh read-only session reviewed the whole PHASE on the closure candidate (protocol section 15). Its report is `review-p104-report-01.md` in the drafts folder of STEP 10.4 (SHA-256 `083fe73bfffd2d2a49ea0073d63c0cc9273c80e1214acf53bec9586cf0c8770c`, a draft, not authoritative): 18 findings, 1 of the highest severity, 3 high, 8 medium, 3 low and 3 notes. How each was handled:

| Finding | Handling |
|---|---|
| R3-1 (commit 9fc04fb not recorded; evidence for an earlier tree) | row OD-P10-26; re-run of L7, L16 and the HTTP comparison; section 3 |
| R3-2, R3-3, R3-4 | sections 1, 5, 9 of this version |
| R3-5, R3-6, R3-7, R3-8 | sections 3, 4, 9 of this version |
| R3-9, R3-13, R3-14 (README) | one README patch, put to the Owner after this version; F-8 stays open until then |
| R3-10, R3-11, R3-12 | sections 4, 5, 6, 7 of this version |
| R3-15 (citation slips in rows) | erratum in row OD-P10-26; earlier rows not edited |
| R3-16, R3-17, R3-18 (notes) | no change |

## Unresolved questions

Closure gate P10-C3 exception (L19; two of 22 lines re-run); acceptance of P10-C6; F-7 (cause unknown) and F-8; the README patch of review (3) (R3-9, R3-13, R3-14); the single full Python suite on the closure tree; the push of the local commits; the tag; the second fresh-clone pass.

## Appendix A. Comparison record of the re-run

Classes of cell P10-1 (row OD-P10-4): byte-equal; within the recorded tolerance (row 11, rule D1: the out-of-fold file beside a `scores.json` is byte-equal, so the tolerance was never needed); recorded-hash comparison only; not compared. Output roots: three folders outside the repository, one for stage a, one for the make-up of rows 11 and 13, one for row 14. Results below are files byte-equal / differs / original missing, as printed.

1. **Row 01** (staged tables, evidence, report): parquet tables 7 / 0 / 0, evidence 08 byte-equal, report 08 byte-equal.
2. **Row 02** (split artifact, test-split output): the split file `artifacts/splits.json` byte-equal; the one test-split output of row 02 matches by recorded hash; stage a ended with exit 2, the STOP verdict foreseen for evidence 09 and report 09 (not compared).
3. **Row 11** (scoring runs): `step33-uscoring-02` 5 / 0 / 0, `step34-tmain-02` 30 / 0 / 0, `step35-us-02` 12 / 0 / 0, `step35-os-02` 12 / 0 / 0, `step35-cw-02` 30 / 0 / 0, `step36-a-02`, `step36-b-02`, `step36-c-02` and `step36-x-02` 30 / 0 / 0 each; every `scores.json` within the tolerance by rule D1, counts 5, 5, 2, 2, 5, 5, 5, 5, 5 in the same order.
4. **Row 13**: `comparisons.json` of STEP 3.5 byte-equal, `comparisons.json` of STEP 3.6 byte-equal, `ud58.json` byte-equal (it compares the analysis of the original runs, see section 5).
5. **Row 14** (seven refit runs, prediction hashes): the count line was `equal 7, differs 0, missing 0`.
6. **Row 15**: calibration run 21 / 0 / 0, evaluation 1 / 0 / 0, selection 1 / 0 / 0, `ud28` 1 / 0 / 0. Cell P10-1 also names the refit shift diagnostic JSON (row 15) and `score_bands.json` (row 19): rows OD-P10-15 to OD-P10-20 do not name them; where they were counted is not stated, possibly inside the counts "distribution 2" and "calibration run 21" [INFERRED, NOT VERIFIED].
7. **Row 17** (labels text): `business-labels.md` byte-equal.
8. **Row 18**: additivity, comparison, global and local 1 / 0 / 0 each. **Row 19**: boundaries 1 / 0 / 0, distribution 2 / 0 / 0, examples 1 / 0 / 0, grades 1 / 0 / 0. **Row 20**: ranges 1 / 0 / 0. **Row 21**: check 1 / 0 / 0.
9. **Rows 22 and 23** (API check): `row 23 check: byte-equal 1, differs 0, original missing 0`; row 22 has no file of its own and is equal through the per-profile lines of that file.

No artifact is `differs`, so no decision of protocol section 11 was needed. The word "distribution" in Appendix A names a reproducibility result of a file, not a gate.

**Official files unchanged.** The lists of SHA-256 of every file under `docs/` and `artifacts/` before and after each stage were equal: both hold 1048 lines each time, and `cmp` of the two lists exited 0 (rows OD-P10-13, OD-P10-17, OD-P10-20). The unlock log is among those files. Commit 9fc04fb changed two files under `docs/`; it is an ancestor of the code commit of every stage (897d636, 723c757, 9c11e70 and da341b8) [READ: `git merge-base --is-ancestor`, exit 0 for each, by the advisory session on 09/12/2026; not recorded in a row], so the lists cover the tree after it.

**Not compared** (cell P10-1, reason "not in cell P10-1"): every `run-manifest.json`; run logs and status files; `fold-jobs.jsonl`, the WOE files, the trial logs, `best_params.json` and the timing runs of row 11; the fitted model files of rows 11 and 14 (compared through their predictions); evidence 09 and report 09 of row 02; the fresh unlock log and membership copy of row 02; the STEP 3.1 intake. Rows 3 to 7, 9b and 10b were never re-run (package (iii)); rows 8, 9a and 10a were moved to "not re-run".
