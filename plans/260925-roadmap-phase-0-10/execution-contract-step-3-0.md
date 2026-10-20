# STEP 3.0 — PHASE 3 protocol, governance and runner specification: execution contract

**Status:** `[CONTRACT VERSION 1 — STEP 3.0 CLOSED AT AG-5 2026-10-20]`. The draft of this contract (revision 19) was approved by the
Owner at AG-0 on 2026-10-18 with conditions C1–C5. Version 1 restates that draft with the AG-0 conditions (§T) and the
decisions taken with AG-0; this wording was proposed on 2026-10-18 under AG-1, granted that day for the Pha 1 planning
process. It is written into the repository only after the Owner approves the Pha 1 implementation plan, and committed
only after AG-2 and the Owner's approval of that commit. The gates granted are listed in §C.

## Document control

| Item | Value |
|---|---|
| Phase / step | PHASE 3 / STEP 3.0, the first STEP of PHASE 3 (12 PHASEs, PHASE 0 to PHASE 11) |
| Base | HEAD `47432d6`, tag `phase2-closed` |
| Plan | `execution-plan-step-3-0.md` (Pha 0–4) |
| PHASE plan | `execution-plan-phase-3.md`; decision record §16, open items §15, protocol version register §17 |
| Decisions applied | DEC-014, 020, 023, 024, 026, 027, 028, 029, 031, 042, 044, 045, 046, 056, 060; `OD-P3-1` … `OD-P3-72` |
| Gate names | AG-0 … AG-5 are the approval gates of §C, local to this contract; T1–T9 are the checks of §D; S1–S8 are protocol slots; C1–C5 are the AG-0 conditions of §T |
| Decision codes | `OD-P3-n`, numbered in the PHASE 3 plan proposed at Pha 1, after the Pha 0 search (no `OD-P3-` in the allowlisted files or the Desktop copy) and the T2b of 2026-10-18; no new DEC |
| Language | English (repository artifact) |

## A. Scope

In scope: the PHASE 3 execution plan; the registered protocol, version 1; the runner requirements (PHASE 3 plan §11);
the methodology note (scratchpad) and the S7 outcome; the Owner decision record with `OD-P3-n` rows and the protocol
version register; this contract and its plan in the repository; one independent review; the closure record.

Out of scope: any code or test run by the implementer; any data read, including Development; any fit, Optuna run or
pilot; STEP 3.1 work; any change to a DEC, the decision history, the governance documents, the roadmap `plan.md` (no
PHASE 3 line this round), a closed STEP's documents, `src/scoring/` or requirements; filling any slot without its
evidence and approval.

## B. Preconditions

PHASE 2 closed; this contract and its plan approved (AG-0). Checked by the implementer with the git commands of §F only:
the exact files of §F show no unexpected change; this says nothing about other paths. Confirmed by the Owner outside
the implementer's session, never inferred by it: the state of the whole tracked tree, recorded as Owner-attested in the
Pha 0 intake record (OD-P3-48, OD-P3-59). Codes `OD-P3-` unused within the searched scope; the target names absent. Not
checkable by the implementer: the repository decision record (T2b, OD-P3-42) and the four protected Owner files, which
fall under the conduct rule of §F (OD-P3-49). State at Pha 0 (2026-10-18): met, see `execution-plan-step-3-0.md` §3.

## C. Approval gates

| Gate | Meaning | Allows |
|---|---|---|
| AG-0 | the Owner approves the plan and this contract | Pha 0 |
| AG-1 | Pha 0 is complete and its decisions are presented and approved | Pha 1 |
| AG-2 | the PHASE 3 plan is approved | a commit proposal for the Pha 1 files; Pha 2 |
| AG-3 | the methodology note and the S7 outcome are approved | Pha 3 |
| AG-4 | the protocol is approved | a commit proposal for the protocol; Pha 4 |
| AG-5 | the closure of STEP 3.0 is approved | a commit proposal for the closure files |

No gate is a commit approval; each commit is approved separately (§R). Granted: AG-0 and AG-1 on
2026-10-18 (AG-1 for the Pha 1 planning process); AG-2 on 2026-10-18; AG-3 and AG-4 on 2026-10-19; AG-5 on
2026-10-20. The Owner's approval of the Pha 1 implementation plan and each commit approval are separate
Owner events, none of them a gate; they and the writing of the Pha 1 files are recorded in the status lines of
`execution-plan-step-3-0.md` as they occur.

T2 and T5 at the gates (OD-P3-57, OD-P3-58): AG-2 needs T2a PASS and T2b PASS (declared by the Owner, §D) at the end of Pha 1, as the AG-1 statement requires; AG-4 needs T2a PASS
and T2b PASS at Pha 3; AG-5 needs T2a PASS, T2b PASS at Pha 4 and T5 PASS. A BLOCKED T2b or T5 blocks that gate.

## D. Checks and how each is verified

| Check | PASS when | Verified by | FAIL / BLOCKED |
|---|---|---|---|
| T1 | every open item due at or before AG-4 (PHASE 3 plan §15) is decided or deferred with a deadline and BLOCKED condition | `OD-P3-n` rows, each citing its UD code | BLOCKED while one is open |
| T2a | new or changed files cannot move the pinned governance counts (DEC 60 · DEC-049+ 12 · [CHƯA CHỐT] 7) and `docs/00-pham-vi-du-an.md` is unchanged | `git diff --quiet HEAD -- docs/00-pham-vi-du-an.md`; no `## DEC-` heading and no §13 row in a new or changed file | FAIL on a change |
| T2b | `docs/quyet-dinh-da-chot.md` equal to the Owner-supplied Desktop copy at each check point (Pha 1, Pha 3 before AG-4, Pha 4); equality at each point, not proof that the file was unchanged between points | the Owner computes the file's SHA-256 and compares it with the SHA-256 of the Desktop copy (§F), outside the implementer's session, and declares the result; no implementer command touches the file (OD-P3-42) | PASS only on the Owner's explicit declaration after that comparison, never declared by the implementer on the Owner's behalf; a value that differs, or no value → BLOCKED for the work that depends on it (at Pha 3: AG-4 and the protocol commit proposal) |
| T3 | within the paths of §F: no code, test or requirement changed; no existing file overwritten | changed paths within §F; target names absent before creation | FAIL otherwise |
| T4 | the protocol is complete | every section listed in plan Pha 3 present; N_max = 5 000 and its scope table, patience r = 100, rule L-b, the AUC-only stopping metric with its final configuration (LightGBM metric list exactly `['auc']`; `first_metric_only=True` a guard only) and the stop-confirmation checks K1–K7 stated; every decision in force has its `OD-P3-n` row; UD-13 to UD-17, UD-47 and UD-50 written as open items with deadline, allowed evidence and BLOCKED condition; UD-12 closed at AG-3; UD-48 decided; no [PROPOSED], [PENDING OWNER], [AWAITING EVIDENCE] or [UNVERIFIED] item without a UD code | BLOCKED on a gap |
| T5 | protocol version 1 is frozen in a commit and traceable to it | the commit that contains protocol version 1 is identified by its commit id, never replaced by a blob hash or the working-file state (OD-P3-55); the Owner reports the commit id and the implementer confirms it with the T5 commands of §F (OD-P3-58); the version register records that commit id, the SHA-256 of the protocol file in that commit and the `OD-P3-n` row that created the version; that SHA-256 equals the value written in the AG-4 record (C2) | BLOCKED until the Owner has committed protocol version 1 and the commit is confirmed; FAIL if any STEP 3.3 fit precedes that commit |
| T6 | the documents agree with each other, with the decision record and with DEC-014, 023/024, 026, 027, 042, 044 | consistency sweep: every labelled open item carries a UD code; no prediction file and no temporary prediction file in the timing run, within the paths the runner creates or controls; U-job predictions persisted and scored only after S1 and the scoring-approval record (OD-P3-46), a hash mismatch with the timing run BLOCKED before scoring (OD-P3-41); pilot predictions never persisted, scored, ranked or used to choose a model; seed 42 for every seeded component and each sampler, no model identifier, seed 43 only in S8 check 5 (OD-P3-43); trials vs fold-jobs vs estimator fit calls; AUC the only stopping metric, no stop confirmed from round counts alone, N_max a cap; rule L-b; no Holdout use in PHASE 3; no RF additivity claim; F-01 within its evidence; no slot filled without evidence; DEC-026 and DeLong not presented as an approved test; R-B verbatim and TB1 marked as an addition; the 38 comparisons traceable; codes unique; no staging or commit by the implementer; no push or tag unless the Owner asks | BLOCKED on an open contradiction |
| T7 | no data or Holdout access | command record: nothing read under `data/`, no `.venv` use, no implementer command on the repository decision record | FAIL on a finding |
| T8 | review without open material finding | review report | BLOCKED while one is open |
| T9 | artifact hygiene | English; provenance labels; no tool or AI trace; no control or format characters | FAIL on a finding |

Statuses PASS / FAIL / BLOCKED / PENDING. A BLOCKED check is presented to the Owner and never turned into PASS by the
implementer.

## E. Data boundary

STEP 3.0 reads only the allowlist of §F, runs nothing from the repository and opens nothing in the must-not-read row of
§F. No Development figure is needed or published.

## F. Read, write and execute scope

| Kind | Paths or actions |
|---|---|
| Create (each after its gate) | `plans/260925-roadmap-phase-0-10/execution-contract-step-3-0.md`, `execution-plan-step-3-0.md`, `execution-plan-phase-3.md` (Pha 1); `protocol-phase-3.md` (Pha 3); one review report under `plans/reports/`, its exact file name approved before it is created and before any git command uses it; `plans/reports/` is never a pathspec |
| Modify | `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` (append only, after AG-5); status lines in this contract and in `execution-plan-step-3-0.md`; in `plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md` after Pha 1 only its decision record (new `OD-P3-n` rows for decisions made after Pha 1, each after its gate) and its protocol version register (one row per protocol version, written after T5) (OD-P3-55); protocol amendments only as new versions with an `OD-P3-n` row; never a status line in the committed `protocol-phase-3.md` (C3); nothing else under `docs/` or `plans/` |
| Read only (allowlist) | `docs/00-pham-vi-du-an.md` (governance counts); the Owner-supplied Desktop copy of the decision record, `~/Desktop/credit09-review-rev13/quyet-dinh-da-chot.md`, SHA-256 `84b499b695ad90fb0952798cce3894bc2f62310d68ca29214106661ec8b844e8`, its SHA-256 checked before each use and a mismatch BLOCKED (OD-P3-45) — it grants no right to the repository copy and no extension to the handoff §J or the frozen contract; `docs/evidence/15-quality-leakage-audit/threshold/evidence.json`, key `threshold`, read only at Pha 3 after the checks of C1 (OD-P3-54) — no other file of that folder; `src/pipeline/regression.py` (`governance_counts`); the manifest tests of `tests/test_regression.py` (read, never run); the last entry of `nhat-ky-thuc-thi.md` (format); `plans/260925-roadmap-phase-0-10/execution-plan-phase-2.md` (structure template); the files this STEP creates; the STEP 3.0 analysis drafts, revision 19, the AG-0 record and the Pha 0 intake record, kept outside the repository (read-only inputs, no authority; draft SHA-256 in the plan §8) |
| Must not read or open | the repository `docs/quyet-dinh-da-chot.md`, directly or indirectly: no `git diff`, `git grep`, `git show`, `git blame`, hash or `git status` on that path (OD-P3-42); `data/` (raw, processed, sealed, Holdout) and their metadata; `artifacts/`; `.venv`; `docs/16-phase-2-handoff.md` and evidence 16; the four protected Owner files; any path outside the allowlist |
| Must not modify | `src/`, `scripts/`, `tests/`, `requirements*.txt`, `data/`, `artifacts/`, `.venv`, `.claude/`, `plans/260925-roadmap-phase-0-10/plan.md`, `execution-plan-phase-2.md`, every contract and plan of STEPs 1.x and 2.x, all of `docs/` (including the two governance documents and the evidence folders), the four protected Owner files, every allowlisted file |
| Must not execute | any repository code, test, script, notebook or validator; any module import; `pytest`; any fit, Optuna run or pilot; any command that reads data or produces a metric or prediction |
| Git commands | read-only, only those of the table below, each with exact repository file paths from the create, modify and allowlist rows; no directory pathspec, no wildcard, never a path of the must-not-read row; no git command is used to work around OD-P3-42; a needed command that cannot be limited this way is BLOCKED and goes to the Owner (OD-P3-44); under OD-P3-61 such a command is not an access to the repository decision record |
| Staging and commits | none by the implementer: it prepares the exact file list, the diff and the commit message; after approving, the Owner runs the hygiene test, `git add -- <exact files>` and `git commit` outside the implementer's session, checking that the staged set equals the approved list (OD-P3-48, OD-P3-53, OD-P3-59); never `git add .` or `git add -A`; no push or tag unless the Owner asks |
| Protected Owner files (conduct rule) | `docs/khao-sat-chi-so-credit-scoring.md`, `docs/tieu-chi-danh-gia-du-an.md`, `plans/reports/code-review-261002-2236-step-2-4-review-2-report.md`, `plans/reports/code-review-261003-1546-step-2-4-review-3-report.md`: never read, staged, modified, renamed or deleted; no git command or other indirect route reaches them; no directory pathspec covers them; not a checkable condition; an operation that could affect them without a safe guarantee stops and goes to the Owner (OD-P3-49) |

Reading a file grants no right to run it, import it, test it or modify it. A path that is both allowlisted and
prohibited is BLOCKED — OWNER CLARIFICATION REQUIRED; no permission is inferred.

Git commands. What a command does internally (stat, content hashing, index refresh) is not asserted; its result is read
only for the files it names.

| Purpose | Command | Used in |
|---|---|---|
| HEAD, tag, upstream | `git rev-parse HEAD`, `git rev-parse phase2-closed^{commit}`, `git rev-parse @{u}` (refs; no path) | Pha 0 |
| worktrees | `git worktree list` (no path) | Pha 0 |
| state of the listed files | `git status --porcelain -- <exact files>` | Pha 0; before each commit proposal; after each Owner commit |
| staged set of the listed files | `git diff --cached --name-only -- <exact files>` | Pha 0; before each commit proposal |
| T2a | `git diff --quiet HEAD -- docs/00-pham-vi-du-an.md` | Pha 1, Pha 3, Pha 4 |
| `OD-P3-` search | `git grep -n "OD-P3-" -- <exact allowlisted files>` | Pha 0 |
| changes shown to the Owner | `git diff -- <exact files>` | before each commit proposal |
| DEC-060 source tracked (C1, check 1) | `git ls-files --error-unmatch -- docs/evidence/15-quality-leakage-audit/threshold/evidence.json` | Pha 3 |
| DEC-060 source clean (C1, check 2) | `git status --porcelain -- docs/evidence/15-quality-leakage-audit/threshold/evidence.json` | Pha 3 |
| DEC-060 source equals its committed version (C1, check 3) | `git diff --quiet HEAD -- docs/evidence/15-quality-leakage-audit/threshold/evidence.json` | Pha 3 |
| T5 commit id, after the Owner's commit | `git log -1 --format=%H -- plans/260925-roadmap-phase-0-10/protocol-phase-3.md`, compared with the commit id the Owner reports | Pha 4 |
| T5 protocol content in that commit | `git show <commit id>:plans/260925-roadmap-phase-0-10/protocol-phase-3.md`, hashed with SHA-256 | Pha 4 |

## G. Validation

No test runs by the implementer: STEP 3.0 changes no Python. Validation is the checks of §D, run with the git commands
of §F and text search on the written documents, except T2b, which the Owner attests and declares (OD-P3-42). Before
each commit the Owner runs `tests/test_code_hygiene.py` in the permitted environment (OD-P3-53, OD-P3-60); the
implementer neither runs it nor reports a result.

## H. Review

One independent read-only review in a fresh session at Pha 4, limited to: completeness and internal consistency of the
protocol; agreement with the DECs and the decision record; the slot table and its BLOCKED conditions; the STEP 3.3 order
for S1; the runner requirements of the PHASE 3 plan §11 (including the test safety checklist and the carried STEP 2.9
runner findings); pre-registration integrity (version register, SHA-256 and commit-id rule). Material findings are
fixed with a targeted re-check.

## Q. Stop conditions

Any data, Holdout or `.venv` access; any read outside the allowlist of §F; a change by another session (detectable only
within the paths of §F); a needed git command that cannot be limited to exact allowed file paths; an operation that
could affect a protected Owner file without a safe guarantee; a target name already in use; a governance-count or
manifest-test effect; a needed decision missing; an open material finding; any commit, push or tag without its own
approval.

## R. Commits

1. Completing a Pha does not by itself allow moving to the next Pha.
2. A Pha that only produces reports or evidence in the scratchpad needs no commit by default (Pha 0, Pha 2).
3. A commit is proposed only when official repository files changed (after Pha 1, Pha 3 or Pha 4).
4. Before each commit the implementer shows the Owner the exact file list, the diff of those files
   (`git diff -- <exact files>`, or the full text of a new file) and the commit message.
5. A commit happens only after the Owner approves that commit specifically; a proposal may be deferred and combined,
   except that a deferred protocol commit keeps T5 BLOCKED and AG-5 closed. The Owner then runs the hygiene test,
   `git add -- <exact files>` and `git commit` outside the implementer's session; the implementer never stages or
   commits.
6. The journal and the review report enter a commit only after the Owner accepts their content (AG-5).
7. No default number of commits; exact paths only, never `git add .` or `git add -A`; subjects carry no phase labels;
   no push and no tag unless the Owner asks.

Protocol version 1 must be committed before any STEP 3.3 fit (T5).

## S. Decision record

`OD-P3-n` rows in the decision record of `execution-plan-phase-3.md` §16, each with decision, date and source, and UD
code: the PHASE 3 design decisions, the Owner directions, the decisions taken with AG-0, every later slot filling and
every protocol amendment. The protocol version register (§17 of that plan) lists each version with its commit, the
SHA-256 of the protocol file in that commit and the `OD-P3-n` row that created it.

## T. AG-0 conditions (OD-P3-62)

| Code | Condition | Applies |
|---|---|---|
| C1 | At Pha 3, before the DEC-060 file is read, three read-only checks on its exact path and no other path, in order: (1) `git ls-files --error-unmatch` exits 0 — the file is tracked; (2) `git status --porcelain` prints nothing — not modified, staged or untracked; (3) `git diff --quiet HEAD` exits 0 — the working file equals its committed version. The work goes on only when all three pass. A file not tracked, a failing command, an unexpected result or any check not passing → BLOCKED, reported to the Owner, and the work stops. The implementer never adds, modifies, stages or commits the file. Passing shows only that the working file matches its committed version at that moment, not that the content is safe or that there was no earlier access. Checks (1) and (2) were approved with the AG-0 grant and are in the git table of §F | Pha 3 |
| C2 | The SHA-256 of `protocol-phase-3.md` as approved is written in the AG-4 record; T5 compares the protocol file in the reported commit with that value, a difference → BLOCKED; T5 and the version-register row apply to each protocol version; AG-5 needs T5 PASS for the version in force at that time | AG-4, Pha 4, AG-5 |
| C3 | No status line is written into the committed `protocol-phase-3.md`; a change to it is only a new protocol version with its `OD-P3-n` row. After Pha 1, the only edits to `execution-plan-phase-3.md` are decision-record rows and version-register rows; any other edit, including a status line, needs a separate Owner decision | Pha 1 to Pha 4 |
| C4 | No hygiene-test waiver applies (OD-P3-60). A waiver granted later is recorded as a waiver and never as PASS | every commit |
| C5 | The Pha 0 file list for `git grep` and the other git commands excludes the DEC-060 evidence file. At Pha 3 the file is read only for the key `threshold`; nothing else from it is copied or published; any Development figure seen stops the work and is reported. Its SHA-256 is computed with `shasum -a 256` on that exact path. If the key does not define "the configurations covered" and "the scope of the investigation", both become Owner decisions at Pha 3, recorded as `OD-P3-n` rows before AG-4 | Pha 0, Pha 3 |

## Estimate

1–1.5 working days of writing and review, plus Owner gate waits.
