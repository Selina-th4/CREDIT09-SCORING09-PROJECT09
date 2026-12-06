# PHASE 10 execution contract

**Status:** final text of `execution-contract-phase-10.md` in the roadmap plans folder, for the Owner's commit at AG-P10-0 with the PHASE 10 protocol and rows OD-P10-1 and OD-P10-2, before any PHASE 10 code. Built by session "Phase 10 Step 10.0", turn 2A (STEP 10.0 Pha 4, part 2), from draft 02 (2b3fb9f5b9159847cda3b4c3501e88a9218d424a6bae69ae6c3582d63876e56a) with the Owner's words of 21:51 on 2026-12-06, `owner-words-p100-drafts02-2151.txt` (da6662c2bf3f58959bc29119322da2641f153e5967998cf21569ec0c4126c7a7), which accept draft 02 and change only the wording of cell P10-6; rows OD-P10-1 and OD-P10-2 of section H are the full rows of `od-p10-1-draft-02.md` and `od-p10-2-draft-02.md`. Sections follow the PHASE 9 contract. Sources: `plan.md` at HEAD dd1dd0b; row OD-P9-15; the Owner's answers `questions-phase10-answers-01.md` (every recommendation); `plan-phase10-draft-01.md` (STEP map with changes C-1 to C-6); `pipeline-inventory-p100-03.md`; the Owner's words of option (a), package (iii), the review (1) decisions and the drafts 02. No measured value, no count of the data, no output of the locked entry and no hash of a protected row, of the run manifest or of a file under `artifacts/` appears here.

The evaluation data opened once in PHASE 4 is never read in PHASE 10.

## A. Scope

PHASE 10 of `plan.md`: show that the system runs right end to end. Content: end-to-end tests from the interface to the model; timing (response time, cold start); consistency between the offline pipeline and the running system; packaging, a one-command launch, local deployment. Outputs: the end-to-end suite, `scripts/run_pipeline.sh`, the integration report `docs/integration-report.md`. Criteria: every test passes (protocol section 12); a re-run of the pipeline from the raw data gives reproducible results, under option (a) and package (iii) (protocol section 10; a stated deviation, row OD-P10-1). Also: the handoff of row OD-P9-15 and the PHASE 8 review items routed to PHASE 10 (protocol section 2). Out of scope: any new model, refit choice, calibrator, cell, cut point, rule or threshold; any change of `src/explain/`, `src/scoring/`, the What-if modules or a PHASE 2 builder; any change of the unlock log; the fairness audit and the model card (PHASE 11); authentication; deployment beyond the local machine.

PHASE 11 runs from the day after the PHASE 10 closure (planned 15/12/2026) to 24/12/2026.

## B. Common rules

1. **Handoffs:** rows OD-P9-15 and OD-P8-10 bind PHASE 10 (protocol section 2).
2. **Texts in force:** `plan.md`; the PHASE 8 protocol version 3 (row OD-P8-6), with the recorded correction of protocol section 13 for edit elements that are not an object from the row of API contract version 4 on; the PHASE 9 protocol version 3 (row OD-P9-8); `docs/ui-ux-contract.md` version 10 (row OD-P9-13); `docs/api-contract.md` version 3 (row OD-P8-10) until version 4 by its own row; the PHASE 10 protocol (row OD-P10-2).
3. **M1** at the start of every Pha (protocol section 1).
4. **Data:** protocol section 3. The locked-entry service is started and used by the Owner only; sessions use fixtures or the synthetic service started by the Owner (cell P9-7).
5. **Dependencies:** no new package without an `OD-P10-n` row; installs by the Owner only (`npm ci` as row OD-P9-3).
6. **Commits and pushes** by the Owner only, exact paths, never `git add .`; the hygiene test line first in every block; the tag `phase10-closed` by the Owner at closure.
7. **Values:** sessions never see outputs of the locked entry; no such value enters a committed file without an Owner row; numbers enter documents by script only, from hash-checked files.
8. **Paperwork:** protocol section 17.
9. **Mode:** auto behind the hard deny rules; the permission list of each message is kept by the session.
10. **Forbidden reads** for every session unless an Owner row allows it: as row OD-P8-10 and the PHASE 9 contract B.11, plus the output root of the re-run and every run folder of the Owner.
11. **Stops:** a blocking hook, a denied permission, a deny rule, a classifier refusal or an exit other than the one stated: stop and report; never reach the same result another way.
12. **Simulated:** the score and the limit are always called simulated; a scenario is a model response, not a cause; the grade a relative order.
13. **Parallel sessions:** at most two working sessions at once; STEP 10.1 and STEP 10.3a share no file, test files included (section C); STEP 10.3a writes nothing under `src/api/`.
14. **Owner cells:** each cell of protocol section 18 is filled by an `OD-P10-n` row before the STEP that uses it; a session never fills one.

## C. Paths

| Item | Path |
|---|---|
| this contract, the protocol | `execution-contract-phase-10.md`, `protocol-phase-10.md` in the roadmap plans folder |
| API contract version 4 | `docs/api-contract.md` (STEP 10.1, by its own row) |
| integration report | `docs/integration-report.md` |
| API code | `src/api/` (STEP 10.1 only) |
| API tests | the PHASE 8 API test modules `tests/test_phase8_api_*.py` it changes, `tests/test_phase8_api_whatif.py` included (protocol section 13), and new modules `tests/test_phase10_api_*.py` (STEP 10.1 only) |
| script tests | new modules `tests/test_phase10_scripts_*.py` (STEP 10.3a only) |
| end-to-end specs | `frontend/tests/e2e/`, the tier S spec named in cell P10-4 (STEP 10.2 only) |
| HTTP comparison module | the module and folder of cell P10-4 (STEP 10.2 only); it reads no file under `artifacts/` by itself |
| scripts | `scripts/run_pipeline.sh`, the launch script and the timing script of cell P10-4 (STEP 10.3a only) |
| README | `README.md` (STEP 10.3b) |
| records of sessions | `~/CREDIT09-local-drafts/phase10-step10N/`, one folder per STEP, outside the repository |
| backup | `~/CREDIT09-local-backup/drafts/phase10-step10N/`, lots by exact paths |
| re-run output root | cell P10-6, untracked, read by no session |

In the repository a session writes only the paths of its STEP; staging and commits only by the Owner's blocks.

## D. STEPs and their Pha tables

Estimates [ƯỚC TÍNH] in calendar days from Monday 07/12/2026 (the Owner works weekends); latest closure date 2026-12-15 (cell P10-7), after which the fallback order of protocol section 16 applies.

| STEP | Objective | Gate at its end | Depends on | Estimate | Dates [ƯỚC TÍNH] |
|---|---|---|---|---|---|
| 10.0 | contract, protocol, opening row, pipeline inventory, review (1) | AG-P10-0 | PHASE 9 closed (dd1dd0b, tag `phase9-closed`) | 1 to 1.5 days | 07–08/12 |
| 10.1 | API fixes of protocol section 13; API contract version 4; review (2); code commit | AG-P10-API | AG-P10-0 | 2 to 2.5 days | 08–10/12 |
| 10.3a | `run_pipeline.sh`, the launch script, the timing script and their tests; the Owner's overnight re-run (parallel with 10.1; row 23 after AG-P10-API) | AG-P10-RUN | AG-P10-0; no file shared with 10.1; AG-P10-API for row 23 and the rows of protocol section 8 | 1.5 days and one night | 08–10/12 |
| 10.2 | the 12 tests unchanged and the counts after `npm ci`; then tier S suite, P93-v and P93-j; the HTTP comparison; tier L by the Owner; known failing set (protocol section 12) | AG-P10-E2E | AG-P10-API; the launch script | 2 days | 10–12/12 |
| 10.3b | timing runs; launch modes checked; README (RP8-8) | AG-P10-PKG | AG-P10-E2E | 1 day | 12–13/12 |
| 10.4 | fresh-clone check; comparison record of the re-run; integration report; review (3); closure gates; handoff row to PHASE 11; tag | AG-P10-CLOSE | AG-P10-PKG; AG-P10-RUN | 1 to 1.5 days | 13–14/12 |

Critical path: 10.0 → 10.1 → 10.2 → 10.3b → 10.4; the re-run runs off it overnight. The estimate is compared at each Pha end.

### D.1 STEP 10.0 (PHASE 7 paperwork)

| Pha | Content | Output | State |
|---|---|---|---|
| 0 | M1; inputs hashed and read; brainstorm, plan and questions drafts | drafts 01, `turn-report-p100-01.md` | done (turn 1A) |
| 1 | the Owner's answers recorded; pipeline inventory; re-run option and package decided | `questions-phase10-answers-01.md`, `pipeline-inventory-p100-03.md` | done (turns 1B, 1C; option (a) 20:21, package (iii) 20:32) |
| 2 | drafts 01 of this contract, the protocol and rows OD-P10-1 and OD-P10-2 | five drafts 01 | done (turn 1D) |
| 3 | independent review (1) in a fresh read-only session | `review-p100-report-01.md` | done; findings decided by the Owner (21:28) |
| 4 | drafts 02 (the last) and a changes list; final texts; the Owner's docs commit with rows OD-P10-1 and OD-P10-2 (AG-P10-0); closure record: docs commit, then a journal-only record commit | drafts 02, final texts, commit blocks | part 1 this turn (1F); AG-P10-0 granted by the Owner's commit |

### D.2 STEP 10.1 (lighter rhythm; frame, detailed in its own turn)

| Pha | Content |
|---|---|
| 0 | M1; Pha plan for the items of protocol section 13; the extra body keys of P93-j listed from the API code and its response models; the Owner's approval |
| 1 | code and tests with planted controls on the synthetic entry; the malformed-scenario cases and the spy of `tests/test_phase8_api_whatif.py` changed as protocol section 13; narrow tests by the Owner |
| 2 | API contract version 4 draft and its row (with the correction of the PHASE 8 protocol texts); T-3 of the interface re-run against it |
| 3 | review (2) in a fresh session before the code commit; one fix round; code commit and version 4 commit by the Owner |

### D.3 STEP 10.3a (lighter rhythm; frame)

| Pha | Content |
|---|---|
| 0 | M1; the precondition of protocol section 8 checked by a read of each entry point (output root or isolated copy for "run" rows; no repository write for "compare only" rows; otherwise a class change by an Owner row before the script is written); the split of rows 9 and 10 confirmed; cells P10-1, P10-4 (launch and timing scripts), P10-6 (used from Pha 1) and P10-9 filled by the Owner; the caller of the profile builder found (B-4) |
| 1 | `run_pipeline.sh` with its never-run list and refusal test; the launch script; the timing script; tests; commit by the Owner |
| 2 | the Owner's overnight re-run; row 23 and the rows that import `src/api/` or a touched oracle module only after AG-P10-API; a second run only if a file the pipeline runs changes after the first; the comparison block per class; the unlock log and the hashes of the files under `artifacts/` and `docs/` compared before and after |

### D.4 STEP 10.2 (lighter rhythm; frame)

| Pha | Content |
|---|---|
| 0 | M1; cells P10-2 and P10-4 (tier S spec, HTTP comparison module and folder) filled; the Owner row for the diagnosis file read |
| 1 | the Owner's block of protocol section 5 with every PHASE 9 spec unchanged: the 12 tests by title and the counts after `npm ci` |
| 2 | tier S spec with planted controls; P93-v as new tests by an Owner row; P93-j checked on the synthetic service; the HTTP comparison module |
| 3 | tier L checklist and the HTTP comparison by the Owner; known failing set work within its time box |

### D.5 STEP 10.3b (lighter rhythm; frame)

| Pha | Content |
|---|---|
| 1 | cells P10-3 and P10-8 filled (P10-8 from the Owner's block that prints the dependency counts); timing runs (synthetic by block, locked by the Owner); launch modes `fixtures`, `synthetic` and `locked` (Owner) checked; README updated; commit by the Owner |

### D.6 STEP 10.4 (PHASE 7 paperwork; frame)

| Pha | Content |
|---|---|
| 1 | cell P10-5 filled; the Owner's fresh-clone check; the comparison record of the re-run |
| 2 | integration report (with the rule of PHASE 8 protocol section 11 on D1 documents); review (3) in a fresh session; findings decided |
| 3 | closure gates; handoff row to PHASE 11; journal entry; docs commit, then a journal-only record commit; tag by the Owner |

## E. Gates

| Gate | Granted by | Condition |
|---|---|---|
| AG-P10-0 | Owner | contract and protocol committed with rows OD-P10-1 and OD-P10-2; review (1) findings decided |
| AG-P10-API | Owner | the items of protocol section 13 each with a passing test and planted control, or an Owner row; the P93-j keys named in version 4 or refused by the shape test; API contract version 4 committed with its row; review (2) with no open finding of the highest severity |
| AG-P10-RUN | Owner | the precondition of protocol section 8 met; the re-run done by `run_pipeline.sh`, row 23 after AG-P10-API; each artifact compared per its class of cell P10-1; every `differs` handled only by a decision allowed in protocol section 11; the unlock log and the hashes under `artifacts/` and `docs/` unchanged |
| AG-P10-E2E | Owner | the 12 tests run unchanged and pass; the counts after `npm ci` recorded; tier S passes; P93-v passes; P93-j checked on the synthetic service; offline versus served `equal k of k` and the tier L checklist passed (Owner); the known failing set per protocol section 12 |
| AG-P10-PKG | Owner | timing recorded, no call reached the proxy timeout; launch modes `fixtures`, `synthetic` and `locked` (Owner) checked; README updated with the dependency counts of cell P10-8 |
| AG-P10-CLOSE | Owner | closure gates F met or decided by the Owner |

## F. PHASE 10 closure gates

| # | Gate |
|---|---|
| P10-C1 | the STEP 10.1 items each with a passing test and planted control, or an Owner row; the P93-j outcome (keys named in version 4 or refused by the shape test) |
| P10-C2 | the 12 tests run unchanged and pass; the block 30 counts equal after `npm ci`, plus the new specs counted on their own lines; tier S passes; P93-v passes |
| P10-C3 | offline versus served `equal k of k` on the locked entry (Owner's run) and the tier L checklist passed |
| P10-C4 | the Python suite per protocol section 12; hygiene before every commit |
| P10-C5 | `run_pipeline.sh` re-run compared per class; for a `differs`, only the decisions fixed before the run: the cause found and recorded as a limitation by an Owner row, or the artifact left `differs` in the integration report; never a change of class or tolerance after the result; the unlock log and the hashes under `artifacts/` and `docs/` unchanged |
| P10-C6 | fresh-clone check passed from README text alone; launch script checked in `fixtures`, `synthetic` and `locked` (Owner) modes |
| P10-C7 | timing recorded; no call reached the proxy timeout |
| P10-C8 | integration report, README, API contract version 4, handoff row to PHASE 11 |

## G. Permission template (every STEP message ends with it)

```text
Được làm: <exact commands, paths, reads and writes of this turn>
Không được làm: <write in the project repository except the paths of section C for this STEP through my commit block; any install or command that can fetch a package; starting a service; running the pipeline or any step of protocol section 8's never-run list; reading forbidden paths, the build folder, test results, traces, logs or the re-run output root; any rm; any action outside the list>
Ngoài danh sách: không làm, phiên dừng và báo.
```

Every command is preceded by one sentence "Exit mong đợi:" stating every line it prints.

## H. `OD-P10-n` rows

| ID | Content | When |
|---|---|---|
| OD-P10-1 | **Decision:** PHASE 10 (integration and system testing) opened; STEP map of `plan-phase10-draft-01.md` with changes C-1 to C-6 (Q1 (a)): STEPs 10.0, 10.1, 10.3a, 10.2, 10.3b, 10.4; gates AG-P10-0, AG-P10-API, AG-P10-RUN, AG-P10-E2E, AG-P10-PKG, AG-P10-CLOSE; closure gates P10-C1 to P10-C8; estimates in calendar days; latest closure date 2026-12-15; PHASE 11 from the day after the PHASE 10 closure (planned 15/12/2026) to 24/12/2026; **Owner cells:** each cell of protocol section 18 is filled by an `OD-P10-n` row before the STEP that uses it. This replaces "filled by the Owner at Pha 2" of the answers words `owner-words-p100-answers-2009.txt`. **Carried items, one per line (item; STEP; closure gate):** **From row OD-P9-15, "PHASE 10 owns":** the end-to-end suite, interface → proxy → API → engine (tier S); STEP 10.2; P10-C2; its timing; STEP 10.3b; P10-C7; the one-command launch, modes `fixtures`, `synthetic` and `locked` (Owner); STEP 10.3a, checked in 10.3b; P10-C6; the fresh-clone check, `npm ci` included; STEP 10.4; P10-C6; the Owner's demo checks on the locked entry (tier L); STEP 10.2; P10-C3; the grade chip and the other fixed-height boxes at text-only 200 % (R9-C-5 with O-6), in the tier L checklist; STEP 10.2; P10-C3; the English images on the synthetic service (P93-v, Q11 (a)), as new tests after the 12 tests run unchanged; STEP 10.2; P10-C2; the extra keys of the service bodies (P93-j, Q12 (a)): listed in STEP 10.1 from the API code and its response models, named in API contract version 4 or refused by the shape test, checked on the synthetic service in STEP 10.2; P10-C1 and P10-C8. **From row OD-P9-15, "Must revalidate":** the 12 tests every default run skips (seven of `synthetic-pass.spec.ts`, five of `qa-screenshots.spec.ts`), run with every PHASE 9 spec unchanged; STEP 10.2; P10-C2; the counts of block 30 again at the PHASE 10 HEAD after `npm ci`; STEP 10.2; P10-C2. **From the PHASE 8 review, routed to PHASE 10 (Owner, 02:13 on 2026-11-28):** RP8-2 option (b): the API refuses an edit element that is not an object with exactly `field` and `value` (`scenario-malformed`, HTTP 422, Q9 (a)), with its test and code review; from the row of API contract version 4 its request rule replaces, for such elements, the edits sentence of PHASE 8 protocol section 6 and the F-36 bullet of its section 12, a recorded correction with the PHASE 8 protocol text not edited; the malformed-scenario cases and the spy of `tests/test_phase8_api_whatif.py` change, the spy becoming "the engine is not called" for those elements, with a planted control; `/api/v1` stays, as such an element was never a documented input; STEP 10.1; P10-C1; RP8-3: a test named or added for each code, the two "not reachable" rows corrected, the `ast` test against `/codes` (Q19 (a)); STEP 10.1; P10-C1; RP8-4: planted modules for the purity test; STEP 10.1; P10-C1; RP8-5: an oracle test that loads its own inputs; STEP 10.1, and the HTTP comparison of STEP 10.2; P10-C1 and P10-C3; RP8-8: README status table, dependency counts from an Owner block that prints them (cell P10-8), run commands; STEP 10.3b; P10-C8; RP8-11: `production-value-not-finite` with τ set, or recorded not reachable by an Owner row (Q20 (a)); STEP 10.1; P10-C1; RP8-19: no D1 distribution or per-fold monotonicity key served; STEP 10.1; P10-C1; the 14 cells of API section 8.3 with no named test (RP8-1 correction of row OD-P9-1) and the 34 start reasons of section 8.5; STEP 10.1; P10-C1. **Added at PHASE 10 (source: `brainstorm-phase10-draft-01.md`, approved by the Owner's "Theo khuyến nghị" of 20:08; not part of the routing words of 02:13):** the P8-C6 body scans; STEP 10.1; P10-C1. **NOTEs of the PHASE 8 review (Q13 and Q14, as table D of the questions file, which replace the routing words "Chỉ ghi nhận" for RP8-9, RP8-10 and RP8-18):** RP8-9: wording fixed in API contract version 4, no code change; STEP 10.1; P10-C8; RP8-10: version 4 states that the assessment `warnings` list is always empty, no code change; STEP 10.1; P10-C8; RP8-12: recorded only (the git time-out at start fails closed); STEP 10.4 integration report; P10-C8; RP8-13: recorded only (the `field` echo; no request size limit, a local demo); STEP 10.4 integration report; P10-C8; RP8-16: recorded only (the rows summarise the two drafts); STEP 10.4 integration report; P10-C8; RP8-18: the citation in a docstring of `src/api/constants.py` removed if that file is touched, this answer as the Owner's approval; STEP 10.1; P10-C4. **Thesis items of the routing words (testing chapter and limitations, drafted from STEP 10.2 on):** RP8-5 (the oracle and the API share their inputs in PHASE 8); thesis; P10-C8; RP8-11 (a reason code possibly not reachable); thesis; P10-C8; RP8-15 (the grade a relative order, simulated; the demo profiles not like real customers); thesis; P10-C8. **From `plan.md` PHASE 10:** every test passes, with the known failing set per protocol section 12 (Q5 (a) with (b)); STEP 10.2; P10-C4; a re-run of the pipeline from the raw data gives reproducible results, under option (a) and package (iii); STEPs 10.3a and 10.4; P10-C5; consistency between the offline pipeline and the running system (offline versus served); STEP 10.2; P10-C3; the integration report, keeping the rule of PHASE 8 protocol section 11 that no document calls a D1 distribution or a per-fold monotonicity a gate; STEP 10.4; P10-C8. **Deviation of package (iii):** `plan.md` asks for a re-run "từ dữ liệu thô". Under package (iii) only rows 1 and 2 of the re-run table (STEP 2.1 staging and the STEP 2.2 split) re-run from the raw data, under a fresh root; the test-split outputs of row 2 are compared only by their SHA-256 against the hash already recorded in a committed record, with no read of the test-split folder; rows 3 to 7 (the PHASE 2 builders of STEP 2.3 to 2.7) and the PHASE 2 regression, gate and determinism builds of rows 9b and 10b are not re-run and rest on the PHASE 2 determinism evidence and the committed hashes, because their pre-read check stops by design after the PHASE 4 opening; the other rows re-run on the existing Development files. No code change of a PHASE 2 builder and no change of the unlock log, in the repository or in any copy (options (i) and (ii) rejected). This narrowing is a stated deviation, also written in the thesis limitations. **Sources:** Owner's answers: `owner-words-p100-answers-2009.txt` (89b18e92ee58a7edb57a5e63a3f08c3435595a135f7bc3e70b7b2f9418ccf8e7), "Theo khuyến nghị", recorded in `questions-phase10-answers-01.md` (b48b0a69d512cdde04284a9a9d8178e04dd6db9a75786f9f7358af51343390ab); Option (a): `owner-words-p100-rerun-a-2021.txt` (962c3ae7be7d53d5ed7e4841b20a5c45bc94549e59bd210f8f920255fde202bc); Package (iii): `owner-words-p100-rerun-iii-2032.txt` (0b08e6e0826dcbb2bcf8ba9f01dbde4a5893cd4d49e7fc015e60ef781cadbf63), "Duyệt gói (iii)"; Review (1) decisions: `owner-words-p100-r1-decisions-2128.txt` (610fa7dc684268fd19fbee2291f24b7b6fd20181c9b52d7207f3b02525c68a12), "Theo khuyến nghị"; the review `review-p100-report-01.md` (9c463842384b6c44f87b6830e4aa1bbf0d6f01821a71ff7ea636fb694b39c870); PHASE 8 review routing: `owner-words-p8-review-rp8-0213.txt` (4120de4f43a3ecd3c3201c4ad135cb8e3cd2c368adf9d52f24886bb4f54963cc); the review `review-phase8-whole-02.md` (0058cf50d7ac1ab68167700d35e0e5b471ab388a6814798c60a01bd7c586a325); PHASE 10 planning records: `brainstorm-phase10-draft-01.md` (ff1f25e47c21c5b7f2f830e705cdc607f34202e84c011fcd96211df5a3e72bc4), `plan-phase10-draft-01.md` (6aedb5049189ba924a234bb9c4cdb61bf74991ea051444ed9899d254fe9aaf13), `questions-phase10-draft-01.md` (efbdfd7f4db1ab15018b9d46efd882752310686ed879a4415bf52c6f210f5b01), `pipeline-inventory-p100-03.md` (12c5f5375c1366bea9730511493b64b1810a045591b5d3bf48d65a4bdacf4ccc); PHASE 9 handoff: row OD-P9-15 at HEAD dd1dd0b77bb30cc355032f99583e54492a5321f8, tag `phase9-closed`; the closure gates record `p94-pha4-closure-gates-02.md` (3472b7bb8c8487e94b0e277ceafcaba52fe0dbafd13c5a70011240974a054082). `[OD-P10-1: DRAFT; PHASE 10 OPENED ON THE OWNER'S COMMIT]` | AG-P10-0 |
| OD-P10-2 | **Decision:** the PHASE 10 protocol version 1 approved; AG-P10-0 granted by the Owner's commit of the PHASE 10 contract and the protocol with rows OD-P10-1 and OD-P10-2. **Protocol:** `protocol-phase-10.md` in the roadmap plans folder, version 1, SHA-256 50b99569d9e545f49916a0acb16f404a3b5ec982451927a69e44919bea9d3652. **Contract:** `execution-contract-phase-10.md` in the roadmap plans folder, SHA-256 recorded in the STEP 10.0 journal entry (a file cannot hold its own hash). **Built from:** drafts 01 (SHA-256 in `turn-report-p100-04.md`), drafts 02 and `changes-p100-draft-02.md` (SHA-256 in `turn-report-p100-05.md`). **Review:** review (1) of STEP 10.0 Pha 3, `review-p100-report-01.md`; its findings R1-1 to R1-23 decided by the Owner at 21:28 on 2026-12-06 ("Theo khuyến nghị"; R1-3 option (a); R1-9 cells by rows; R1-10 calendar days). **From this row on:** M1 at the start of every PHASE 10 Pha checks the protocol at HEAD against this row. **Cells:** P10-7 (2026-12-15) filled; cells P10-1 to P10-6, P10-8 and P10-9 filled by later `OD-P10-n` rows before the STEP that uses them; the synthetic launcher command is cell P9-7. **Commit:** the docs commit that adds the contract, the protocol and rows OD-P10-1 and OD-P10-2. **Must preserve:** the PHASE 8 protocol version 3, the PHASE 9 protocol version 3, the UI/UX contract version 10, the API contract version 3 until its version 4 row, `docs/business-labels-vi.md` and every earlier row unchanged; one stated exception: from the row that approves API contract version 4, its request rule replaces, for edit elements that are not an object, the edits sentence of PHASE 8 protocol section 6 and the F-36 bullet of its section 12, a recorded correction with the PHASE 8 protocol text not edited (protocol section 13). `[AG-P10-0: OWNER-APPROVED; PROTOCOL: VERSION 1; PROTOCOL-SHA256: 50b99569d9e545f49916a0acb16f404a3b5ec982451927a69e44919bea9d3652]` | AG-P10-0 |
| OD-P10-3 | **Decision:** cells P10-4 (the STEP 10.3a part), P10-6 and P10-9 of protocol section 18 filled before STEP 10.3a Pha 0. **P10-4, STEP 10.3a part:** the one-command launch script `scripts/launch.sh` (protocol section 9); the timing script `scripts/measure_timing.py` (protocol section 7); the tier S spec and the HTTP comparison module with its folder stay [CHƯA CHỐT], filled by a later `OD-P10-n` row before STEP 10.2. **P10-6:** the re-run output root `/Users/tranhien/credit09-rerun-p10-01`, outside the repository and outside synced folders, absent at this row, created only by `scripts/run_pipeline.sh`, which refuses an existing folder (protocol section 8); read by no session. **P10-9:** the names record of the locked refit used by row 17 of protocol section 10, `/Users/tranhien/CREDIT09-local-drafts/phase5-step51/feature-name-record-01.json`, written by the Owner's feature-name extraction block of STEP 5.1 Pha 0 on 2026-11-21 (names, types and column kinds only; its SHA-256 as recorded in the STEP 5.1 records); kept outside the repository; used only through `src/explain/business_labels.py` in the Owner's run. **Sources:** the Owner's words `owner-words-p101-open-2227.txt` ("Duyệt cả hai", P10-4 and P10-6) and `owner-words-p103a-cells-2233.txt` ("Chạy lại tìm", P10-9). `[OD-P10-3: OWNER-APPROVED BY COMMIT; CELLS P10-4 (10.3a), P10-6, P10-9]` | before STEP 10.3a Pha 0 |
| OD-P10-n | each Owner cell before the STEP that uses it; API contract version 4 with the recorded correction of the PHASE 8 texts; the Owner rows of protocol sections 5, 8, 11, 12 and 13; fallback cuts; gates; closure | as needed |

## I. Answers in force

The answers of `questions-phase10-answers-01.md`: Q1 to Q22 as recommended (Q5 (a) with (b) as fallback; Q16 (a) with 2026-12-15; Q19 (a) with (b) as fallback cut 3; Q13 and Q14 as table D of the questions file, which replace the routing words "Chỉ ghi nhận" for RP8-9, RP8-10 and RP8-18). Option (a) for the re-run (Owner, 20:21 on 2026-12-06) and package (iii) (Owner, 20:32 on 2026-12-06). The review (1) decisions (Owner, 21:28 on 2026-12-06, "Theo khuyến nghị"): every finding R1-1 to R1-23 as the review proposes, with R1-3 option (a), R1-9 cells filled by `OD-P10-n` rows before the STEP that uses them, R1-10 calendar days. The cells of Q3, Q5, Q6, Q17 and Q18 are protocol cells P10-1 to P10-5 as renumbered in protocol section 18.
