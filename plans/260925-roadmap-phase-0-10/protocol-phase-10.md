# PHASE 10 registered protocol

**Status:** final text of version 1 of `protocol-phase-10.md` in the roadmap plans folder, for the Owner's commit at AG-P10-0, approved by that commit with row OD-P10-2. Built by session "Phase 10 Step 10.0", turn 2A (STEP 10.0 Pha 4, part 2), from draft 02 (254bf111087356d43948471a8681eca7bd09d6e886a974156eac4588f72770a3) with the Owner's words of 21:51 on 2026-12-06, `owner-words-p100-drafts02-2151.txt` (da6662c2bf3f58959bc29119322da2641f153e5967998cf21569ec0c4126c7a7), which accept draft 02 and change only the wording of cell P10-6. Every value that belongs to the Owner is a named cell of section 18, filled before the STEP that uses it by an `OD-P10-n` row; a cell not yet filled reads [CHƯA CHỐT]. No measured value, no count of the data, no cut point, no output of the locked entry and no hash of a protected row, of the run manifest or of a file under `artifacts/` appears here.

The evaluation data opened once in PHASE 4 is never read in PHASE 10.

Labels: [SOURCE] read in a committed or named record; [INFERENCE] reasoning to be checked; [UNVERIFIED] to be shown by a read, a test or the Owner.

## 1. Status, version and change rule

Registered at AG-P10-0 as version 1, approved by row OD-P10-2. Any later change is an amendment: a new version with its own `OD-P10-n` row approved by the Owner, committed before the code or run it affects; a change of a rule after a result it governs is known is refused, except a correction that changes no rule, gate or test and is recorded as such.

**M1** at the start of every Pha: branch `main`; HEAD equal to origin/main; tracked tree clean or exactly as the STEP message states; `plan.md` and the PHASE 4 to PHASE 7 protocols against their registered values; the PHASE 8 protocol against row OD-P8-6; the PHASE 9 protocol against row OD-P9-8; `docs/ui-ux-contract.md` against row OD-P9-13; `docs/api-contract.md` against row OD-P8-10, or against the `OD-P10-n` row of version 4 from its commit; this protocol against row OD-P10-2 or the row of its version in force; the unlock log at count 1 with its one event. The values are given in the STEP message by the Owner; a mismatch is a STOP.

## 2. Handoffs [SOURCE: row OD-P9-15; row OD-P8-10 as restated in PHASE 9 protocol section 2]

- **From PHASE 9 (row OD-P9-15), PHASE 10 owns:** the end-to-end suite from the interface through the proxy and the API to the engine; its timing; the one-command launch; the fresh-clone check with `npm ci`; the Owner's demo checks on the locked entry, with the grade chip and the other boxes of fixed height at text-only 200 % (R9-C-5 with O-6); the English images on the synthetic service (P93-v); the extra keys of the service bodies (P93-j).
- **From PHASE 9, must revalidate:** the 12 tests that every default run skips, unchanged (section 5); the counts of block 30 again at the PHASE 10 HEAD after `npm ci`.
- **From PHASE 9, must not infer and must preserve:** as row OD-P9-15, word for word; in short: a skipped test is not a pass; a fixture or synthetic pass shows nothing about the locked entry; the PHASE 9 protocol version 3 sections 3, 4, 6 and 11, the UI/UX contract version 10, the API contract version 3 (until version 4 by its own row), every planted control of T-1 to T-9 and the PHASE 9 records unchanged.
- **From PHASE 8 (row OD-P8-10):** the API contract and `/codes` as the one code list; the endpoints under `/api/v1` on the loopback address; the interface derives nothing; the unlock log at count 1; no output of the locked entry in a committed file without an Owner row; every item of row OD-P7-8 Must preserve.
- **PHASE 8 review items routed to PHASE 10** (Owner, 02:13 on 2026-11-28): RP8-2 option (b), RP8-3, RP8-4, RP8-5, RP8-8, RP8-11, RP8-19, the 14 cells of API section 8.3 and the 34 start reasons of section 8.5; the NOTEs RP8-9, RP8-10, RP8-12, RP8-13, RP8-16, RP8-18 as decided later in Q13 and Q14, which replace "Chỉ ghi nhận" of the routing words for RP8-9, RP8-10 and RP8-18. **Added at PHASE 10:** the P8-C6 body scans, from the brainstorm draft 01 approved by the Owner's "Theo khuyến nghị" of 20:08. **Thesis items** of the routing words: RP8-5, RP8-11 and RP8-15 (the grade a relative order, simulated; the demo profiles not like real customers). Each is one line of row OD-P10-1 with its STEP and its closure gate.

## 3. Data rule

- No session and no script of PHASE 10 reads the test split opened in PHASE 4, its folder, its opening module or its loader (names in section 19, note N-1). No comparison reads a file of the test-split folder: row 2 of section 10 compares by recorded hash only (section 11).
- The project unlock log is never opened for write, by a session or a script.
- The locked-entry service is started and used by the Owner only; sessions work on fixtures or on the synthetic service started by the Owner with the launcher command of cell P9-7; both services bind the loopback address and port 8000 (RP8-14); a session calls a service only when its STEP message says which one runs.
- No output of the locked entry, no measured value and no protected hash enters a session record, a committed file or the thesis without an Owner row; Owner runs on the locked entry print only `pass`, `fail`, `equal`, a reason or a count of checks.
- The unlock log, and the hashes of the files under `artifacts/` and `docs/`, are compared before and after every Owner run that reads the Development files; a change is a STOP.
- No file under `data/`, `artifacts/` or `docs/evidence/` is read by a session; the build folder, test-result folders, traces and server logs of the app, the re-run output root and every Owner run folder are read by no session.

## 4. Tiers of the end-to-end suite

| Tier | Runs on | Who runs | What it shows |
|---|---|---|---|
| F | fixtures (default suite of PHASE 9) | Owner's block | the interface alone; the baseline counts of block 30 |
| S | the synthetic service, started by the Owner; production build, fixture mode off | Owner's block | the full chain interface → proxy → API → engine: every endpoint the browser uses, each error class the browser can reach, What-if round trips, the source line; each check with a planted control |
| L | the locked entry, started by the Owner only | Owner only | the same chain on the locked entry: a written checklist (each line pass or fail, kept outside the repository) and the HTTP comparison of section 6 (Q8 (a)) |

The tier S spec file name is in cell P10-4. API checks without a browser stay on the in-process test client of PHASE 8; no session starts a socket server.

## 5. The 12 skipped tests and the counts of block 30

- One Owner block after `npm ci` at the PHASE 10 HEAD, **with every PHASE 9 spec unchanged**: typecheck; unit; build; end-to-end in fixture mode (expected: the block 30 counts); the three fixture screenshot tests with the screenshot folder setting; then, with the synthetic service started by the Owner and fixture mode off, the seven tests of `synthetic-pass.spec.ts` and the two service screenshot tests of `qa-screenshots.spec.ts`.
- Each of the 12 tests is named by its title as in row OD-P9-15; the block prints each title with passed, failed or skipped; "skipped" is a failure of this block.
- Only after that block: the new PHASE 10 specs, each counted on its own line, and P93-v.
- P93-v (Q11 (a)): new tests for the English pages of the two service screenshots (light theme), added after the block above by an Owner row naming the change of a PHASE 9 spec; images stay outside the repository.
- P93-j (Q12 (a)): the keys a service body may hold beyond the API contract version 3 types are listed in STEP 10.1 from the API code and its response models, and named in API contract version 4 or refused by the shape test; STEP 10.2 checks them against the synthetic service; a key found only there is refused by the shape test or needs a later API contract version by its own row.

## 6. Offline versus served

- PHASE 8 showed the API in process against the offline oracle on the locked entry (row OD-P8-9). PHASE 10 adds the served layers: an Owner-run comparison over HTTP on the loopback address, to the running service and through the frontend proxy route, against the oracle on the same commit.
- The comparison module (name and folder in cell P10-4; contract section C) loads the entry and the cells by the oracle's own calls, never from the API's start state (RP8-5); it reads no file under `artifacts/` by itself. Decoded bodies are compared exactly, floats included, as PHASE 8 protocol section 9.
- Values compared: every field of every body the interface reads, for every stored profile and every What-if fixture the browser can send.
- Printed only: `equal` or a reason per profile and fixture, and `equal k of k`. No value, hash or difference is printed; outputs go to an untracked run folder read by no session, named only by its run row.

## 7. Timing (Q6 (a))

- Observed, not gated: API cold start (process start to `/health` ready); per-endpoint response time over HTTP (applications, application, assessment, What-if evaluated, What-if refused, rules, codes); interface time to a rendered result page on the production build.
- On the synthetic entry by a block; on the locked entry by the Owner. The numbers of cold starts and of warm calls per endpoint are cell P10-3. Median and maximum recorded with the machine and the Node, Python and package versions. The timing script name is in cell P10-4.
- One gate only: no call reaches the proxy timeout of cell P9-6 in a normal run.
- No pass/fail target is set after a result is seen.

## 8. `scripts/run_pipeline.sh`

- **Precondition, checked at STEP 10.3a Pha 0 by a read of each entry point:** every row of section 10 marked **run** either takes an output root or runs in an isolated copy of the tree that holds no locked file it can overwrite; every row marked **compare only** has a mode that writes nothing in the repository. A row that meets neither moves to **not re-run** or **never run** by an Owner row before the script is written.
- Runs the entry points marked **run**, in the order of section 10, each by its existing entry point, with outputs under one output root (cell P10-6).
- The output root has no default; the script refuses an existing folder, any path inside the tracked tree, and the folders the locked loader reads.
- **Never runs:** the opening module of STEP 4.4 (C-1) or anything that reads the test split; the search study of STEP 3.4; the PHASE 2 builders of STEP 2.3 to 2.7 and every regression, gate or determinism command that builds a PHASE 2 block (package (iii)); any fill script in a mode that writes `src/config.py` or a contract row; any entry point not shown to write only under the output root or an isolated copy; the API, the interface or any service; any install or fetch.
- A static refusal test checks the never-run list against the script text; the unlock log and the hashes of the files under `artifacts/` and `docs/` are compared before and after the run.
- **Second run (Q2 (a)):** a second run only if a file the pipeline runs changes after the first. Row 23, and any row that imports `src/api/` or an oracle module that STEP 10.1 touches (RP8-5), runs only after AG-P10-API.
- Written by a session in STEP 10.3a; run by the Owner overnight as soon as it is committed.

## 9. One-command launch script (Q17 (a))

- Name in cell P10-4. Modes `fixtures` (default), `synthetic`, `locked` (Owner only).
- **Never:** installs a package, fetches anything, runs the pipeline, imports or runs the opening module or anything that reads the test split, reads `data/`, writes under `data/` or `artifacts/`, binds an address other than the loopback one, starts when port 8000 already answers.
- Prints the mode it runs. Sessions write it; the Owner runs it; all three modes are checked at STEP 10.3b, `locked` by the Owner.

## 10. Re-run under option (a) and package (iii)

Classes: **run** = run with outputs under the output root of cell P10-6 (or an isolated copy, section 8) and compared per section 11; **compare only** = rebuilt or rendered and only compared, nothing in the repository rewritten; **never run**; **not re-run** = rests on the PHASE 2 determinism evidence and the committed hashes (package (iii)). The split of rows 9 and 10 is confirmed by the read of STEP 10.3a Pha 0.

| # | Entry point (record 03) | STEP | Class | Reason |
|---|---|---|---|---|
| 1 | staging builder `scripts/prepare_inputs.py` | 2.1 | run | from the raw data under a fresh root; no test split |
| 2 | split builder (name in note N-1) | 2.2 | run; test-split outputs: recorded-hash comparison only | from the raw data under a fresh root; section 11 |
| 3 | application block builder | 2.3 | not re-run | package (iii): its pre-read check stops by design after the PHASE 4 opening |
| 4 | BUR and BB block builder | 2.4 | not re-run | package (iii) |
| 5 | PREV and INST block builders | 2.5 | not re-run | package (iii) |
| 6 | POS and CARD block builder | 2.6 | not re-run | package (iii) |
| 7 | feature-table assembly | 2.7 | not re-run | package (iii) |
| 8 | data quality and leakage audit, Pha A | 2.8 | run | on the existing Development files |
| 9a | `scripts/audit_features.py` commands that build no PHASE 2 block | 2.8 | run; threshold, freeze, governance and package commands compare only | they wrote committed values and documents |
| 9b | its regression runs and the two temporary builds of gate G17 | 2.8 | not re-run | they call the PHASE 2 validators and builders (package (iii)) |
| 10a | `scripts/phase2_handoff.py` checks that build no PHASE 2 block | 2.9 | run | no test split |
| 10b | its determinism builds | 2.9 | not re-run | package (iii) |
| 11 | PHASE 3 runs of STEP 3.1 to 3.6 | 3.1–3.6 | run; fill script compare only | Development only |
| 12 | STEP 3.4 study | 3.4 | never run | the search (Q4 (a)) |
| 13 | comparison and UD-58 commands | 3.7 | run; fill compare only | Development only |
| 14 | refit runs | 3.8 | run | refit from the recorded parameters |
| 15 | calibration, evaluation and selection runs | 4.3 | run | Development only |
| 16 | opening module (C-1) | 4.4 | never run | reads the test split |
| 17 | labels document | 5.1 | compare only | the script is not in the repository; render with the module from the names record of cell P10-9 and compare the text (B-3) |
| 18 | explanation runs | 5.2 | run | Development only |
| 19 | scoring runs | 6.3 | run; fill of `src/config.py` compare only | Development only |
| 20 | What-if range run | 7.3 | run; fill of `src/config.py` compare only | Development only |
| 21 | What-if check run | 7.3 | run | Development only |
| 22 | profile builder | 8.2 | compare only | through its caller, found in STEP 10.3a (B-4) |
| 23 | API check run | 8.3 | run, after AG-P10-API | reads no data row; included by the Owner; section 8 |

Rows 8 to 23 read the existing Development files that rows 3 to 7 wrote in PHASE 2. The narrowing of "chạy lại từ dữ liệu thô" to rows 1 and 2 is a stated deviation from `plan.md`, recorded in row OD-P10-1 and in the thesis limitations. No code change of a PHASE 2 builder and no change of the unlock log, in the repository or in any copy.

## 11. Re-run classes (Q3 (a)) and the comparison

- Three classes, each artifact assigned by the Owner in the table of cell P10-1 (artifact, class, tolerance) before the run: **byte-equal**; **within the recorded tolerance** (the tolerance of the reproducibility plan, by name of record, in the same table); **not compared**, with a reason.
- **Row 2 (Owner decision R1-3 (a)):** the SHA-256 of each fresh test-split output is compared with the hash already recorded in a committed record; no file of the test-split folder is read. The fresh unlock log and the fresh membership copy written under the output root are **not compared** (reason: written by the run itself, never a project file), kept untracked, read by no session.
- The comparison block prints, per artifact, only `byte-equal`, `within the recorded tolerance`, `differs` or `not compared (reason)`; no value, hash or difference.
- **A `differs` line** is a STOP for the Owner. The decisions allowed are fixed now, before the run: the cause is found and recorded as a limitation by an Owner row; or the artifact stays `differs` in the integration report. Never a change of class or tolerance after the result, never a re-run until equal.

## 12. Known failing set (Q5 (a) with (b))

Within the time box of cell P10-2, in STEP 10.2, each node of the known set is classified by cause from the diagnosis file named in row OD-P9-1 (read only under an Owner row); fixed, or skipped with a named, recorded environmental reason; the run ends with zero unexplained failures. What is left at the time box keeps the known set by node ID in an Owner row, a stated deviation from `plan.md`. The set never grows.

## 13. STEP 10.1, API items

| Item | Change | Test and planted control |
|---|---|---|
| RP8-2 (b) | the API refuses an edit element that is not an object with exactly `field` and `value`, before the engine: `scenario-malformed`, HTTP 422, status `refused`, side null (Q9 (a)) | two-item array, nested array, string, number, null, object with an extra key; planted: a mapping that lets the array through fails |
| RP8-3 | an engine-level test named or added for each code (Q19 (a)); the two "not reachable" rows corrected with their served kind; an `ast` test that every code of `/codes` is produced by the engine or the API sources; codes not reachable on a synthetic entry recorded by an Owner row | planted: a renamed engine reason and an added `/codes` row each fail |
| RP8-4 | the purity test refuses numeric addition, the listed conversions and orderings, aliased imports, attribute chains | one planted module per construct |
| RP8-5 | a test where the oracle loads entry and cells by its own calls on the synthetic entry | planted: an oracle fed the API's state is detected |
| RP8-11 | a test reaching `production-value-not-finite` with τ set; if a residual refusal always comes first, recorded as not reachable by an Owner row (Q20 (a)) | planted calibrator line that saturates |
| RP8-19 | a scan of every response body for a D1 distribution or per-fold monotonicity key | planted body holding such a key |
| P8-C6 | a scan of every body of the API suite for a stack trace, file path, internal URL, artifact name or hash other than the `/health` commit | one planted body per kind |
| P93-j | the extra keys of the bodies listed and named in version 4 or refused by the shape test (section 5) | the shape test with a planted extra key |
| 14 cells and 34 start reasons | each named in the revalidation list with its test or its recorded reason | covered by RP8-3 |
| RP8-9, RP8-10 | wording in API contract version 4 only (Q13) | none (no code change) |
| RP8-18 | the contract-section citation in a docstring of `src/api/constants.py` removed if that file is touched | hygiene test |

**RP8-2 (b) and the PHASE 8 texts (Owner decision R1-1).** From the `OD-P10-n` row that approves API contract version 4, the request rule of its section 5 replaces, for edit elements that are not an object, the edits sentence of PHASE 8 protocol section 6 (such elements passed unchanged so that the engine's own check refuses them) and the F-36 bullet of its section 12 (each malformed element reaches the engine, spy). This is a recorded correction; the PHASE 8 protocol text is not edited. The PHASE 8 test module that changes is `tests/test_phase8_api_whatif.py`: its malformed-scenario cases and its spy; for those elements the spy assertion becomes "the engine is not called", with a planted control (an API that passes the element on fails it). The cases where an `edits` value that is an array of objects reaches the engine stay unchanged.

**Version prefix (Owner decision R1-17).** `/api/v1` stays: an edit element that is not an object was never a documented input of API contract version 3, so refusing it before the engine is not a breaking change of section 9 of that contract.

API contract version 4 (Q10 (a)) holds the RP8-2 rule, the served kind of the two RP8-3 rows, the named tests of the codes, the RP8-9 and RP8-10 wording and the extra body keys of P93-j; T-3 of the interface is re-run against it; its own `OD-P10-n` row names its SHA-256 for M1 and the correction above.

## 14. Fresh-clone check (Q18 (a))

By the Owner, once at STEP 10.4, in a new folder under the home folder outside synced folders (name cell P10-5), cloned from the remote at the closure candidate; installs by the Owner (Python environment from the locked requirements, `npm ci` in `frontend/`, the Chromium of Playwright); then, following README text only: the hygiene test; the Python suite per section 12; the frontend block of section 5 in fixture mode; the launch script in `fixtures` and `synthetic` modes; tier S. `data/` and `artifacts/` are absent in a clone; the pipeline, the `locked` mode and tier L are not run there. Every README command that fails or is missing is a finding. A second pass is decided at the PHASE 11 opening.

## 15. Independent reviews (Q15 (a))

Three, each in a fresh read-only session: (1) this protocol and the PHASE 10 contract at STEP 10.0; (2) the code review of STEP 10.1 before its code commit; (3) the whole-PHASE closure review at STEP 10.4. A finding of the highest severity left open blocks the gate of its STEP.

## 16. Fallback order and never-cut list (Q16 (a))

Latest PHASE 10 closure date: cell P10-7 (2026-12-15). A slip above one day at a Pha end, or that date, starts the cuts in this order, each recorded as a limitation by an Owner row:

1. F1: tier S extras beyond the 12 tests and one check per error class.
2. F2: timing reduced to the synthetic entry; the locked-entry timing by the Owner's checklist only.
3. F3: RP8-3 reduced to the `ast` code-presence test and the start-step planted refusals; the remaining codes recorded as a limitation.
4. F4: review (3) merged into the session of review (2); the code review of STEP 10.1 still runs before its code commit.
5. F5: P93-v English service images reduced to one per screen.

Never cut: the test split of PHASE 4 never read; the locked-entry rule; RP8-2 (b) with its test; the planted controls; the 12 tests run unchanged; the counts after `npm ci`; offline versus served on the locked entry; the fresh-clone check; the re-run with its comparison; the known failing set not grown; the simulated wording; no technical leakage; one independent review in a fresh session; hygiene before every commit.

## 17. Paperwork

- As the PHASE 9 protocol: records of sessions outside the repository, one folder per STEP; backup lots by exact paths; commits and the tag by the Owner only; the hygiene test line first in every commit block; numbers enter documents by script only, from hash-checked files; in every file that enters a backup lot, no DEC code in a heading line, the protected words never on a line with a number of three or more digits or a hash, and never three paths of the plans folder on one line.
- The integration report `docs/integration-report.md`, in English, committed (Q7 (a)). It keeps the rule of PHASE 8 protocol section 11: no document calls a D1 distribution or a per-fold monotonicity a gate.
- The README dependency counts (RP8-8) come from an Owner block that prints them (cell P10-8); no session reads the requirements files.
- The thesis testing chapter is drafted in parallel from STEP 10.2 on (Q22 (a)), with the thesis items RP8-5, RP8-11 and RP8-15 and the deviation of package (iii) in the limitations.

## 18. Owner cells

Each cell is filled by an `OD-P10-n` row before the STEP that uses it.

| Cell | Content | Needed before | Value |
|---|---|---|---|
| P10-1 | table of artifacts: class of each (Q3) and, for "within the recorded tolerance", its tolerance by name of record | the re-run (STEP 10.3a Pha 2) | [CHƯA CHỐT] |
| P10-2 | time box of the known-failing-set work (Q5) | STEP 10.2 | [CHƯA CHỐT] |
| P10-3 | timing run plan: number of cold starts per mode and of warm calls per endpoint (Q6) | STEP 10.3b | [CHƯA CHỐT] |
| P10-4 | PHASE 10 file names: the launch script (Q17), the timing script, the tier S spec, the HTTP comparison module and its folder | STEP 10.3a (launch and timing scripts), STEP 10.2 (spec and module) | [CHƯA CHỐT] |
| P10-5 | name of the fresh-clone folder (Q18) | STEP 10.4 | [CHƯA CHỐT] |
| P10-6 | output root of the re-run | STEP 10.3a Pha 0 (used from Pha 1) | [CHƯA CHỐT] |
| P10-7 | latest PHASE 10 closure date (Q16) | — | 2026-12-15 |
| P10-8 | README dependency counts, from the Owner's block | STEP 10.3b | [CHƯA CHỐT] |
| P10-9 | the names record of the locked refit used by row 17 (B-3), kept by the Owner outside the repository | STEP 10.3a Pha 0 | [CHƯA CHỐT] |

The synthetic launcher command is cell P9-7.

## 19. Notes

- **N-1.** Names kept off lines with numbers: the test-split folder `data/sealed/`; the opening module `src/models/sealed_evaluation.py`; its loader `open_sealed_feature_table`; the STEP 2.2 split builder `scripts/split_holdout.py`.
