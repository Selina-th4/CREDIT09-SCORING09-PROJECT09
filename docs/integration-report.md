# Integration report: PHASE 10

Status: draft for review (3). The Owner approved this text in chat on 09/12/2026 before it was committed; the review of the whole PHASE has not run yet (section 10). Every figure in this report is quoted from a row of `plans/260925-roadmap-phase-0-10/execution-contract-phase-10.md` as committed, through a build script that stops when a quoted phrase is not in its row. A figure marked [UNVERIFIED] or [INFERRED] carries that mark from its row. The scores, grades and limits shown by the system are simulated; this report makes no claim about real credit decisions.

## 1. Scope

PHASE 10 checks the whole chain: the offline pipeline, the local scoring service, the server-side proxy of the interface and the interface. It ran: a re-run of the pipeline with its comparison; the end-to-end specs of the interface (tier S against the synthetic service); an Owner checklist on the locked entry (tier L); an HTTP comparison of offline against served answers; timing of both service modes; the one-command launch in three modes; a fresh-clone check. The test split of PHASE 4 was never read (protocol section 16). In a fresh clone `data/` and `artifacts/` are absent, so the pipeline, the locked mode and tier L were not run there.

## 2. Service layer and API contract version 4

API contract version 4 (`docs/api-contract.md`, SHA-256 597dcb1a43442323f668b832531f40a0744ce8c9cfc27e0370fa8e495279a6bf) was approved in row OD-P10-5. Items closed there: RP8-2 (b), RP8-3, RP8-4, RP8-5, RP8-9, RP8-10, RP8-11, RP8-18, RP8-19, P8-C6, P93-j, the 14 cells of section 8.3 and the 34 start reasons of section 8.5.

Checks recorded in row OD-P10-6: before version 4 the API test modules together gave 1 failed (the codes test, expected while the contract was version 3) and 482 passed; after it the codes module gave 4 passed; the interface T-3 spec gave 11 passed. The whole API suite was not run again after version 4 (row OD-P10-6). Review (2): no finding of the highest severity; 4 medium, 8 low and 9 notes in total with its addendum.

Recorded deviation and limit (row OD-P10-5): the Pha 1 code was committed before review (2), against the order of the PHASE 10 contract; the allow-list of stricter constructs in `tests/test_phase8_api_purity.py` is by site (module, function, construct), not by count.

## 3. Interface tests

**The 12 tests and the counts** (row OD-P10-11, relayed by the advisory session, [UNVERIFIED]): unit 255 of 255; fixture end-to-end 313 passed, 12 skipped; fixture screenshots 3 passed, 2 skipped; service run 9 passed, 3 skipped. No PHASE 9 spec or interface source changed; only the spec `service-chain.spec.ts` was added.

**Tier S** (the service-chain spec against the synthetic service): the Owner's run of 07/12/2026 gave 11 passed, 0 failed, exit 0, relayed and not seen by a session (row OD-P10-10). The fresh-clone check of 09/12/2026 ran the spec again and a session read the output: `11 passed (40.4s)`.

**Tier L** (Owner checklist on the locked entry): 19 passed, 1 substitute (L19), 2 failed (L7, L16), of 22 lines. L7 and L16 failed for one cause: the reasons text shows raw feature column names, against section 14 of `docs/ui-ux-contract.md`. L19 is a substitute: the whole page was zoomed, not the text alone, and text-only zoom could not be checked; it is a limitation, not a pass.

**Offline against served** on the locked entry: `loopback fixtures equal 40 of 40`, `loopback assessments equal 3 of 3`, `interface fixtures equal 40 of 40`.

**Phone width** (row OD-P10-9): at a viewport width of 819 px or less the top bar hides the product descriptor; a recorded display choice of PHASE 9, not a fault.

**Gate AG-P10-E2E** was granted with one exception (row OD-P10-11): the tier L condition "passed" is not met as written (L7, L16, L19). **Closure gate P10-C3 has the same condition and its exception is decided by the Owner at the closure; it is open in this draft.**

## 4. Python suite and the known failing set

The Owner's measurement for gate P10-C4 (row OD-P10-22, clean tree, HEAD `b7d8af49868ee89cd4a85192907f3a571e6f6620`): 3439 passed, 1 xfailed, 340.96 seconds. No code changed in STEP 10.3b or STEP 10.4 (rows OD-P10-23 and OD-P10-25).

How the known failing set ended (rows OD-P10-10 and OD-P10-16): in STEP 10.2 the 113 errors outside the first known set were traced to the isolation guard of the explanation tests and fixed in commit 0d10e5c; the run on that tree gave `1 failed, 3428 passed, 89 warnings in 343.16s (0:05:43)`. The one remaining node was then marked as a strict expected failure: the test node `tests/test_models_library_checks.py::test_lightgbm_leaf_minimum_counts_the_bagged_rows_of_each_tree` is marked as a strict expected failure (`pytest.mark.xfail(strict=True, reason=...)`) with a technical reason. No product code reads that test's result. Row OD-P10-11 records that the rule "the set never grows" holds only with that stated exception, and row OD-P10-10 records the three unexplained skips of earlier runs [UNVERIFIED].

Test changes of STEP 10.2 removed coverage that row OD-P10-10 lists under "coverage lost" (an import check in the intake test; two one-hot tests whose property the solver-bound tests also check).

## 5. Re-run of the pipeline and its comparison

Appendix A holds the comparison record. In short: the pipeline was re-run by `scripts/run_pipeline.sh` in stages; every compared artifact is byte-equal or equal by the rule of its class, and no artifact is `differs`; the gate AG-P10-RUN was passed by the Owner on 09/12/2026 at 12:54 (row OD-P10-21).

Things that went wrong on the way, recorded in their rows: the first stage a ended with row 01 exit 0; row 02 exit 2; row 11 exit 2; row 13 skipped by the script because row 11 failed; the cause of row 11 was that the line `run 11 score-u` of arguments file 02 had no `--model`, an error of the fill script, not of the repository, and rows 11 and 13 were made up in a second stage. Row 02 stays a limitation. The pin file for the UD-58 analysis was recreated (row OD-P10-12): 48 lines, 85 matches, 0 mismatches.

## 6. Timing

Plan (row OD-P10-22): on the synthetic entry 5 cold starts and 30 warm calls per endpoint; on the locked entry 3 cold starts and 20 warm calls per endpoint; the counts are estimates, no pass or fail target was set after a result was seen, and the one gate is that no call reaches the proxy timeout of 15 seconds.

Result (row OD-P10-23): synthetic entry 5 cold starts, 210 calls, calls at the proxy timeout 0; locked entry 3 cold starts, 140 calls, calls at the proxy timeout 0. Median and maximum in milliseconds, synthetic entry then locked entry, as printed by the Owner's summary script:

- cold start 2182.0 and 2239.3, then 2453.3 and 2466.7
- `application` 0.5 and 0.7, then 0.6 and 1.1
- `applications` 0.5 and 0.6, then 0.5 and 1.2
- `assessment` 5.8 and 6.4, then 46.2 and 76.2
- `codes` 1.1 and 1.3, then 1.2 and 1.5
- `rules` 0.6 and 0.7, then 0.6 and 0.8
- `whatif-evaluated` 10.5 and 11.3, then 89.5 and 123.6
- `whatif-refused` 0.7 and 0.8, then 0.8 and 0.9

The two timing files are Owner-only and outside the repository; no session read them and their hashes are not recorded [NOT VERIFIED beyond the Owner's paste].

## 7. Package

`scripts/launch.sh` starts the interface alone (`fixtures`), with the synthetic service (`synthetic`) or with the locked-entry service (`locked`, Owner only). Dependency counts printed by the Owner's block (row OD-P10-23): `requirements.in` 16 direct, `requirements.txt` 142 locked, frontend 4 direct, 7 direct development, 124 in the frontend lock. The README was updated in commit `c0be1090f54161e79fe196565f686de789bf33a0` and corrected after the fresh-clone check in commit `939a32966bddc631f5fc1ae678a5c59a948bbf92`.

## 8. Fresh-clone check

Run by the Owner on 09/12/2026 in a new clone of `origin/main` at `bd23e563e3841c8e6e2f2812bdd085c3e0d4a493`, following README text. Passed: environment, hygiene (`21 passed`), `npm ci` (`added 68 packages, and audited 69 packages`), type check, unit tests, build, `launch.sh` in `fixtures` and `synthetic` with the synthetic page and a result page seen by the Owner, and tier S (`11 passed (40.4s)`). Not passed: the Python suite, `8 failed, 3417 passed, 1 xfailed, 89 warnings, 14 errors in 367.97s`, made of 5 tests of `tests/test_phase8_api_import_origin.py` and 17 tests of `tests/test_audit_features.py`.

| Finding | What | Status |
|---|---|---|
| F-1 | the README made the environment inside the repository tree, which the import-origin tests refuse | README fixed |
| F-2 | audit-feature tests need files that the pipeline writes to `artifacts/`, absent in a clone | README sentence added; tests unchanged |
| F-3 | the README said the interface lock file pins packages (124 in the frontend lock) while `npm ci` printed added 68 packages | README wording fixed; that the difference is optional platform entries is [INFERRED] |
| F-4 | `scripts/launch.sh` is not an executable file | README starts it with `bash`; file mode unchanged |
| F-5 | the script has a fixed default Python path | README names the `--python` option; script unchanged |
| F-6 | the README did not describe the tier S commands | section added |
| F-7 | a reason-code label on the synthetic result page shows the column name `DAYS_EMPLOYED`; it resembles the cause of L7 and L16 [INFERRED], though those were seen on the locked entry | open; not decided |
| F-8 | the README section "Trạng thái" still states PHASE 0 and PHASE 1 as current | open; to be fixed with the closing documents |

The README fixes are in commit `939a32966bddc631f5fc1ae678a5c59a948bbf92` (39 insertions and 8 deletions). The new README commands were not run as written; the clone was run with its own in-repository environment and `--python`. The second pass of the check is owed at the opening of PHASE 11 (protocol section 14). Gate P10-C6 reads "passed from README text alone"; the first pass found faults that were fixed after the run, so this report records C6 as met with findings fixed after the run and the second pass owed, for the Owner to accept or refuse at the gate.

## 9. Limitations

1. Re-run: row 02 ended with exit 2 in stage a; the committed file that holds the recorded hash of its test-split output was not named [NOT VERIFIED]; no T record exists in the new runs because the study run is a seeded copy [INFERRED]; no `scores.json` was compared byte against byte; the items listed under "Not compared" in Appendix A; row 14 is compared by prediction hashes only.
2. Package (iii): row OD-P10-4 records that the moves widen the stated deviation of package (iii) (row OD-P10-1) to rows 8, 9a and 10a; those rows rest on committed hashes and are written in the thesis limitations.
3. Tier L: L7, L16 failed and L19 is a substitute; the label fix is left to a separate Owner row that was not created.
4. The tier S figure of 07/12/2026 was relayed and unverified; the figure of the fresh-clone check was read from the output.
5. Timing: no target was set; the two timing files are not hashed in any row.
6. Fresh clone: the second pass is owed; the new README commands were not run as written; pipeline, locked mode and tier L are not run in a clone.
7. Test changes removed some coverage (section 4); the strict expected failure replaces a failing node, it does not fix the LightGBM behaviour.
8. Single machine, loopback only, no authentication: a local demo (PHASE 8 protocol section 11). Scores, grades and limits are simulated.
9. Thesis items RP8-5, RP8-11 and RP8-15 go to the limitations of the thesis testing chapter (protocol section 17).

## 10. Review (3)

To be added after the review of the whole PHASE in a fresh read-only session (protocol section 15): its findings, their severity and the Owner's decisions.

## Unresolved questions

Closure gate P10-C3 exception (L7, L16, L19); acceptance of P10-C6; F-7 and F-8; the push of the local commits; the tag; the second fresh-clone pass.

## Appendix A. Comparison record of the re-run

Classes of cell P10-1 (row OD-P10-4): byte-equal; within the recorded tolerance (row 11, rule D1: the out-of-fold file beside a `scores.json` is byte-equal, so the tolerance was never needed); recorded-hash comparison only; not compared. Output roots: three folders outside the repository, one for stage a, one for the make-up of rows 11 and 13, one for row 14. Results below are files byte-equal / differs / original missing, as printed.

1. **Row 01** (staged tables, evidence, report): parquet tables 7 / 0 / 0, evidence 08 byte-equal, report 08 byte-equal.
2. **Row 02** (split artifact, test-split output): the split file `artifacts/splits.json` byte-equal; the one test-split output of row 02 matches by recorded hash; stage a ended with exit 2, the STOP verdict foreseen for evidence 09 and report 09 (not compared).
3. **Row 11** (scoring runs): `step33-uscoring-02` 5 / 0 / 0, `step34-tmain-02` 30 / 0 / 0, `step35-us-02` 12 / 0 / 0, `step35-os-02` 12 / 0 / 0, `step35-cw-02` 30 / 0 / 0, `step36-a-02`, `step36-b-02`, `step36-c-02` and `step36-x-02` 30 / 0 / 0 each; every `scores.json` within the tolerance by rule D1, counts 5, 5, 2, 2, 5, 5, 5, 5, 5 in the same order.
4. **Row 13**: `comparisons.json` of STEP 3.5 byte-equal, `comparisons.json` of STEP 3.6 byte-equal, `ud58.json` byte-equal.
5. **Row 14** (seven refit runs, prediction hashes): the count line was `equal 7, differs 0, missing 0`.
6. **Row 15**: calibration run 21 / 0 / 0, evaluation 1 / 0 / 0, selection 1 / 0 / 0, `ud28` 1 / 0 / 0.
7. **Row 17** (labels text): `business-labels.md` byte-equal.
8. **Row 18**: additivity, comparison, global and local 1 / 0 / 0 each. **Row 19**: boundaries 1 / 0 / 0, distribution 2 / 0 / 0, examples 1 / 0 / 0, grades 1 / 0 / 0. **Row 20**: ranges 1 / 0 / 0. **Row 21**: check 1 / 0 / 0.
9. **Rows 22 and 23** (API check): `row 23 check: byte-equal 1, differs 0, original missing 0`; row 22 has no file of its own and is equal through the per-profile lines of that file.

No artifact is `differs`, so no decision of protocol section 11 was needed.

**Official files unchanged.** The lists of SHA-256 of every file under `docs/` and `artifacts/` before and after each stage were equal: both hold 1048 lines each time, and `cmp` of the two lists exited 0 (rows OD-P10-13, OD-P10-17, OD-P10-20). The unlock log is among those files.

**Not compared** (cell P10-1, reason "not in cell P10-1"): every `run-manifest.json`; run logs and status files; `fold-jobs.jsonl`, the WOE files, the trial logs, `best_params.json` and the timing runs of row 11; the fitted model files of rows 11 and 14 (compared through their predictions); evidence 09 and report 09 of row 02; the fresh unlock log and membership copy of row 02; the STEP 3.1 intake. Rows 8, 9a and 10a were moved to "not re-run".
