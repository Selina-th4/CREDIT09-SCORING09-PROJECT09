# STEP 3.0 Execution Plan — PHASE 3 protocol, governance and runner specification

**Status:** `[PLAN VERSION 1 — STEP 3.0 CLOSED; AG-5 GRANTED 2026-10-20]`. The draft of this plan (revision 19) was
approved by the Owner at AG-0 on 2026-10-18 with conditions C1–C5. Version 1 restates that draft with the AG-0
conditions and the Pha 0 record; this wording was proposed on 2026-10-18 under AG-1, granted that day for the Pha 1
planning process.

- **Pha 0 (2026-10-18):** complete.
- **Pha 1 (2026-10-18 unless stated otherwise):** the wording of the AG-2 status record r2 (SHA-256
  `fa61840a00b924428835233d35d1af4f5ff2f7c1dbdccb137dd45a44dbbfd6ab`), unchanged:
  - the implementation plan approved with the SHA-256 of the three files, and the files written;
  - T2a, T3 and T9 PASS;
  - T2b PASS (Owner-attested `84b499…44e8`);
  - AG-2 granted for the PHASE 3 plan (`f9177ebd…a18a57`), including UD-55 to UD-57, on four conditions;
  - the hygiene test run by the Owner (Owner-attested: 21 passed);
  - commit `d801aab`.
- **Pha 2 (2026-10-19):** the UD-12 methodology note and the UD-58 artifact specification written outside the
  repository; AG-3 granted for their exact files (OD-P3-74, OD-P3-75).
- **Pha 3 (2026-10-19):**
  - the C1 checks passed;
  - Pha 3 stopped under C5 (P3-D1, P3-D2; OD-P3-77) and resumed on the Owner's decision;
  - deviation P3-D3 (OD-P3-78);
  - protocol version 1 written and revised before AG-4 under the Owner's decisions (OD-P3-86 to OD-P3-96);
  - T2b PASS (Owner-attested `84b499…44e8`);
  - AG-4 granted for the protocol SHA-256 `f72eb4d8…775d` (OD-P3-97);
  - the Owner committed the protocol and the decision rows as `5837e7858062669133359dd9b5db04c257b7a137`; the
    hygiene-test run before that commit is NOT VERIFIED (deviation P4-D1).
- **Pha 4 (2026-10-19 and 2026-10-20):**
  - T5 PASS for version 1.
  - Independent review `plans/reports/code-review-20261019-step-3-0-protocol-v1-report.md`: PASS WITH CONDITIONS,
    with MATERIAL findings F-01, F-02 and F-03.
  - Protocol versions 2 and 3 written and re-checked, never committed (OD-P3-98 to OD-P3-103).
  - Version 4 approved (OD-P3-104) and committed by the Owner as `42b080e39ebba114bed1104bac413bcdab994fd9` after
    the hygiene test (21 passed); T5 PASS for version 4; version-register rows for versions 1 and 4.
  - C5 closed on conditions (OD-P3-105).
  - P3-D3 closed with an accepted residual risk (OD-P3-106); T7 FAIL kept.
  - T8 PASS on that disposition; T2b PASS (Owner-attested `84b499…44e8`); T6 PASS.
  - Deviation P4-D2 recorded.
  - AG-5 granted 2026-10-20.

Contract: `execution-contract-step-3-0.md`. Documents only: no code, no data read, no fit. Gate codes `AG-n` are local
to the STEP 3.0 contract.

## 1. Preconditions

PHASE 2 closed (tag `phase2-closed` on `47432d6`); this plan and its contract approved (AG-0); the exact files of
contract §F show no unexpected change under the git commands of contract §F, which says nothing about other paths; the
whole tracked tree is the Owner's to confirm outside the implementer's session (OD-P3-48); the repository decision
record (OD-P3-42) and the four protected Owner files (OD-P3-49) are not checked by the implementer.

## 2. Order

```
AG-0 → Pha 0 → AG-1 → Pha 1 → AG-2 → Pha 2 → AG-3 → Pha 3 → AG-4 → Pha 4 → AG-5
```

A Pha starts only after the gate before it; completing a Pha does not by itself allow the next one. A commit is
proposed only after a Pha that changed official repository files (Pha 1, Pha 3, Pha 4); before each commit the
implementer shows the Owner the exact file list, the diff of those files and the message; the Owner approves that
commit specifically, runs the hygiene test and stages and commits exactly those files outside the implementer's session
(OD-P3-48, OD-P3-53). Protocol version 1 must be in a commit before any STEP 3.3 fit. Closing STEP 3.0 does not start
STEP 3.1.

## 3. Pha detail

### Pha 0 — Preflight, decision intake, governance check (read-only) — complete

| Item | Content |
|---|---|
| Goal | confirm the starting state; obtain the open decisions; prove the planned files cannot move the pinned governance counts or break a manifest test |
| Inputs | the read-only allowlist of contract §F; the DEC-060 evidence file excluded (C5) |
| Actions | 1. repository state with the git commands of contract §F on the exact allowlisted and target files; `OD-P3-` search; target-name absence. 2. decision intake for every item due at or before AG-4. 3. static governance check |
| Outputs | intake record (scratchpad), summarised below |
| Gate | AG-1 (granted 2026-10-18) |
| Repository change | none; no commit |

**Pha 0 record (2026-10-18).**

| Check | Result |
|---|---|
| HEAD, tag `phase2-closed`, upstream (`git rev-parse`) | all `47432d6f8cf7f0e0b6c0569fdae5d01932b799e2`; no fetch made |
| worktrees | one, `main` at `47432d6` |
| state and staged set of the 9 exact files (5 allowlisted, 4 targets) | no output, exit 0 |
| `OD-P3-` in the 5 allowlisted files (`git grep`) | no match |
| `OD-P3-` in the Desktop copy (after its SHA-256 check, equal) | 0 occurrences |
| target names | all four absent |
| governance counts | `governance_counts` reads only the two governance documents; `docs/00` §13 has 7 rows; the Desktop copy has 60 `## DEC-` headings, 12 from DEC-049 on; no planned file is a governance document |
| manifest tests | `manifest_problems` checks only files tracked at the manifest's base commit and files the manifest lists; files created later are in neither set; the manifest roots were not read (outside the allowlist) |
| whole-tree state | not checked by the implementer; no Owner-attested statement given |

Observation, not a stop: the scope gates of earlier STEP validators report working-tree changes outside the running
STEP's allowed changes; a full regression run while STEP 3.0 files are uncommitted could list them.

Deviations. P0-D1: the first attempt passed each path list as a single argument; its path-based results were discarded
and the checks re-run with one argument per path. P0-D2: `git grep -c ""` was run on the five allowlisted files to show
the pathspecs reached them; it is not in the git table; the Owner accepted it as a recorded procedural deviation, not
authorised retroactively, limited to those files and their line counts, not to be used again without an explicit
contract permission; Pha 0 not re-run (OD-P3-63).

T2b at the start of Pha 1: on 2026-10-18 at about 21:12 +07 the Owner computed `shasum -a 256 docs/quyet-dinh-da-chot.md`
and reported `84b499b695ad90fb0952798cce3894bc2f62310d68ca29214106661ec8b844e8`, equal in all 64 characters to the
Desktop copy; the Owner declared T2b PASS with the AG-1 grant. This value is the starting reference of Pha 1; a fresh T2b
is due at the end of Pha 1, before AG-2. At that moment the Desktop-copy results above stand for the repository copy.

### Pha 1 — PHASE 3 execution plan and the official STEP 3.0 documents

| Item | Content |
|---|---|
| Goal | the living PHASE 3 plan and the official STEP 3.0 contract and plan in the repository |
| Inputs | the STEP 3.0 analysis drafts (revision 19); the AG-0 record; the Pha 0 record; `execution-plan-phase-2.md` (structure, read only) |
| Scope | exactly three new files, nothing else (AG-1): `plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md`, `execution-contract-step-3-0.md`, `execution-plan-step-3-0.md` |
| Design | chosen by the Owner on 2026-10-18: the three files are self-contained and carry their own authority, the drafts being a read-only input only; the decision record holds every decision in force, `OD-P3-1` … `OD-P3-72`; T2b is PASS only by the Owner's declaration; the contract and plan fold in the AG-0 conditions and decisions. Implementer defaults presented with the Pha 1 plan and not chosen separately by the Owner: open items listed with their UD codes; the Pha 0 record in this plan; the PHASE 3 plan on the structure of the PHASE 2 plan. All of them take effect only with the Owner's approval of the Pha 1 implementation plan |
| Events | AG-1 granted on 2026-10-18 for the Pha 1 planning process; the Pha 1 plan presented on 2026-10-18. Recorded in the status lines of this plan as they occur: the Owner's approval of the Pha 1 implementation plan; the writing of the three files; the fresh T2b; AG-2; the commit approval and the Owner's commit |
| Actions | 1. re-check that each target name is absent; never overwrite. 2. write the three files exactly as approved. 3. checks T2a, T3, T9 and the consistency of the three files; present the diff. 4. the Owner inspects the diff, reports a fresh T2b and decides AG-2. 5. only after AG-2: the commit proposal (exact file list, diff, message); the Owner runs the hygiene test, stages exactly those files and commits after approving that commit (OD-P3-48, OD-P3-53) |
| Outputs | the three files |
| Checks | T2a, T2b (Owner, end of Pha 1), T3, T9 |
| Gate | AG-2 |
| Repository change | three new files → a commit may be proposed after AG-2 |
| Stop | a check fails; a target name already present; a needed record missing |

### Pha 2 — Methodology note (scratchpad only)

| Item | Content |
|---|---|
| Goal | record the S7 decision (PHASE 3 descriptive; PHASE 4 inference registered in the PHASE 4 protocol before the opening) and prepare the material that protocol will need |
| Actions | write the note: inference targets, DeLong's assumptions, the options (option (d) needs repeated CV, which OD-P3-67 excludes; the Owner decides how the note treats it), a multiplicity illustration; check DeLong et al. (1988), Nadeau & Bengio (2003), Bengio & Grandvalet (2004) against their originals, or label each unverified; present the UD-58 artifact specification to the Owner before Pha 3 (OD-P3-65); UD-59 is not presented again, the Owner having kept it BLOCKED (OD-P3-72) |
| Outputs | protocol section text in the scratchpad |
| Checks | every claim labelled; no method presented as approved |
| Gate | AG-3 — the Owner approves the note (UD-12); no inference method is approved by it |
| Repository change | none; no commit |
| Stop | a request for repeated CV (fits outside the matrix) → re-plan before Pha 3 |

### Pha 3 — Registered protocol, version 1

| Item | Content |
|---|---|
| Goal | the frozen pre-registration of PHASE 3 |
| Inputs | Pha 0 and Pha 2 records; the decision record; the STEP 3.0 analysis drafts (read-only input); the Desktop copy after its SHA-256 check (OD-P3-45); the DEC-060 file after the C1 checks (OD-P3-54) |
| Actions | 1. re-check that the target name is absent. 2. write `protocol-phase-3.md`: status, version and change rule; data and folds; feature sets A/B/C/D and the EXT_SOURCE drop with its lineage rule (OD-P3-64); preprocessing per branch with the DQ11 normaliser rules, V_j, token checks, encoder configuration E-1, tests D-T1 to D-T12 and the native-categorical fallback as a contingency; the F1 fold procedure with tests F1-T1 to F1-T11, N_max = 5 000 as a hard cap, patience r = 100, the AUC-only stopping metric with its final configuration, the stop-confirmation requirement (K1–K7, rule L-b) and the scope table for a reached N_max; WOE with the exact formula, α = 1, the W0 rules and tests W-T1 to W-T12; U and T; class weighting and sampling with their order; early stopping and refit (seed 42); search spaces and every fixed setting, including the L2 declaration `l1_ratio=0.0` with `penalty` unset; the per-parameter search-space table (reason, type, distribution, range, dependencies, constraints, basis) with the completions of OD-P3-71, their library behaviour labelled UNVERIFIED until STEP 3.2, no range widened and no dimension added (OD-P3-69); the sampler with the `study.optimize` arguments (`n_trials` as the 20-trial ceiling and the n_m rule, its value following S1; `timeout`; `catch`) and the way a fold-job timeout or error is recorded as an incomplete trial while the study continues; pilot corner; metrics; the 38 comparisons; the DEC-026 rule; R-B verbatim with TB1; primary reports and the S7 scope; determinism checks, slot S8 and the check-5 seed; the STEP 3.5 re-run booster; the STEP 3.8 refit re-runs with their comparison rule; DEC-060 handling per OD-P3-54 and C5; the S1 option B, workload units and 55 fold-jobs, the pilot stages with gate G-a, per-model fit paths, measurement method and the memory estimate for float64 as well as float32, storage rule and U scoring run with the approval record (where it lives, how the scorer verifies it is committed, whether an approval stays valid after a BLOCKED hash comparison), the prediction-hash definition (values, dtype, row order and keys, byte representation, hash function, the same in every run), timing-run/tuning-budget separation, window rule, preliminary limits, budget formula and order; the S8 exact-match criteria, synthetic-study procedure and tolerance rule; the UD-58 analysis with its artifacts and missing-artifact handling (OD-P3-65); no UD-59 analysis (OD-P3-72); artifacts and manifest; publication rule; slot table S1–S8; open items UD-47 and UD-50 with deadline and BLOCKED condition; deviation log, empty. 3. record new decisions as `OD-P3-n` rows in the PHASE 3 plan (C3) |
| Outputs | `protocol-phase-3.md`, version 1; new decision-record rows |
| Checks | T2a, T2b (Owner, before AG-4), T3, T4, T9; T5 waits for the Owner's protocol commit and is checked at Pha 4 |
| Gate | AG-4; the AG-4 record carries the SHA-256 of the approved protocol (C2) |
| Repository change | the protocol and the new decision-record rows → a commit may be proposed after AG-4; it must precede any STEP 3.3 fit |
| Stop | an item neither decided nor a slot |

### Pha 4 — Consistency, review, closure record

| Item | Content |
|---|---|
| Goal | show the documents agree with each other, the DECs and the decision record; prepare the closure record |
| Actions | 1. consistency sweep (T6). 2. independent read-only review in a fresh session; report under `plans/reports/` with an approved file name. 3. material findings fixed with a targeted re-check; a protocol fix is a new version with an `OD-P3-n` row. 4. after the Owner's protocol commit, run T5 and write the version-register row (commit id, SHA-256 of the protocol file in that commit, `OD-P3-n` row); draft the closure record — journal entry (append only), status lines in this plan and the contract — and submit it |
| Outputs | review report; draft journal entry; draft status lines; the version-register row |
| Checks | T2a, T2b (Owner), T5, T6–T8 |
| Gate | AG-5 — the Owner accepts the review outcome and the closure text |
| Repository change | review report, journal append, status lines, the version-register row → a commit may be proposed only after AG-5 |
| Stop | an open material finding |

## 4. Pha, files, checks and commits

| Pha | Official repository files changed | Checks | Commit |
|---|---|---|---|
| Pha 0 | none | git and text search | none |
| Pha 1 | create `execution-plan-phase-3.md`, `execution-contract-step-3-0.md`, `execution-plan-step-3-0.md` | T2a, T2b, T3, T9 | may be proposed after AG-2 |
| Pha 2 | none (scratchpad only) | labels | none |
| Pha 3 | create `protocol-phase-3.md`; new decision-record rows in `execution-plan-phase-3.md` | T2a, T2b, T3, T4, T9 | may be proposed after AG-4; required before any STEP 3.3 fit |
| Pha 4 | create the review report; append to `nhat-ky-thuc-thi.md`; status lines in this plan and the contract; the version-register row in `execution-plan-phase-3.md` | T2a, T2b, T5, T6–T8 | may be proposed after AG-5 |

The Owner may defer a proposed commit and combine it with a later one, except that a deferred protocol commit keeps T5
BLOCKED and AG-5 closed. No default number of commits; the Owner stages exact paths (`git add -- <files>`), never
`git add .` or `git add -A`, and commits outside the implementer's session; no push, no tag unless the Owner asks.

## 5. Effort

1–1.5 working days of writing and review, plus Owner gate waits. No compute.

## 6. Risks and stop conditions

Risks are those of the PHASE 3 plan §14 that bear on documents: governance counts, concurrent sessions, unverified
citations, a protocol written after a result, amendments without versions. Stop on: any data, Holdout or `.venv`
access; any read outside the allowlist of contract §F; a change by another session within the paths of §F; a target
name already present; a governance-count or manifest effect; a missing decision; an open material finding; any commit,
push or tag without its own approval.

## 7. Open points

PHASE 3 plan §15: UD-12 at AG-3; UD-48 by AG-4; UD-13 to UD-17, UD-47 and UD-50 as open items of protocol version 1;
UD-18 to UD-28 for later contracts and phases; UD-51 and UD-52 not verified; UD-55 to UD-57 with the PHASE 3 plan at
AG-2; the UD-58 artifact specification before Pha 3; UD-59 kept BLOCKED (OD-P3-72); the UD-60 library checks in STEP 3.2; UD-61 after the STEP 3.3
timing report. The roadmap `plan.md` receives no PHASE 3 status line in this round.

## 8. Provenance of the analysis drafts

The STEP 3.0 analysis drafts approved at AG-0 are kept outside the repository and are a read-only input with no authority
of their own. Revision 19, SHA-256 at AG-0:

| Draft | SHA-256 |
|---|---|
| `execution-contract-step-3-0-draft.md` | `1e300293b6a959e0ce6942fb728d71c22df4d0c155829c254a5339e824bbe9cc` |
| `execution-plan-step-3-0-draft.md` | `b99f0773570ab9c48d28878ab878b99e842c2a4ff4fff630622e68b21ee511f9` |
| `brainstorm-step-3-0.md` | `37f351cf738b1fad92f9e8cfc17db645d2852fa25e8ac3532e17393ca3cb34db` |
| `phase3-plan-draft.md` | `eb36a227c4c55b3789b33a26359a8458f672d1e0bf18c864c510eb0380214225` |
| `brainstorm-phase3-design.md` | `53ec9d401d4df1892b2a68b63cdb365d2dd59e2a29a05b92debfce3679795253` |
| `execution-contract-step-3-1-draft.md` | `1ec9efc0e4649b84c7f5a2725399cd64753cf527e722ed3841231b17c01d06e9` |
| `reference-quyet-dinh-da-chot.txt` | `48a7abc44d52f3dde45b29f3b0044de73af2ba8ed251af4521dbc5040626c3f0` |

The final independent review of revision 19 concluded `PASS WITH CONDITIONS` with no further revision; its conditions
are C1 to C5 of the contract §T.
