# S32-a — initial review report (STEP 3.2 execution contract and plan, candidate r1)

**Session clock:** review started 02:21 +07 on 25/10/2026; this report written from 02:46 +07 on 25/10/2026.
**Reviewer:** a fresh session that wrote none of the reviewed files. Subject S32-a under OD-P3-107 item (1) and
OD-P3-115, with OD-P3-114 and OD-P3-115 as committed in the PHASE 3 plan §16.9; initial review. Findings `S32a-n`;
PV5 has its own report and IDs.

## SHA-256 checks (`shasum -a 256`)

| File | Expected (prompt) | Recomputed | Result |
|---|---|---|---|
| `step32-contract-r1/execution-contract-candidate-r1.md` | `b195d3c7…b7c541` | `b195d3c7fd2e5020f310c9ca650bac73d8b268a5e6015960a90fcdb968c7b541` | MATCH |
| `step32-contract-r1/execution-plan-candidate-r1.md` | `f8395895…71233` | `f8395895e58bf221af8932e5ab18daf7778bab5fcafd3bd009029a2f36771233` | MATCH |
| `step32-protocol-v5-r1/protocol-phase-3-v5-draft-02.md` (PV5) | `fdeaafc1…85bbcf` | `fdeaafc1eb258a425670ec8bcbab2808a83396cc4ea3d1324d59e37c2a85bbcf` | MATCH |
| `step32-protocol-v5-r1/protocol-v4-to-v5-draft-02.diff` (PV5) | `aa84e06d…e66f2` | `aa84e06d32d2b9a8188fa3565b43d2e956701b4d06920ead5a26ea3bd09e66f2` | MATCH |
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-06.md` (PV5) | `52e1ba45…3392` | `52e1ba451eada0f6aefcaea39499daf3e185fd6820f773f97880720dd1533392` | MATCH |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-05.md` (PV5) | `acbe4f6a…a80f` | `acbe4f6acf8f2bcbdbf0c0455454a634e5379899e23b607d70aea26958a3a80f` | MATCH |

Also recorded: the prompt file = `11b755df616202dae550c7b1b91aa4e67fd761b113367ca9873fbeabe2fae6da`; OD-P3-114 and
OD-P3-115 committed (plan lines 600–601, last commit of the plan file `884e7dc798d7bafe23ef024a64d115836f8abdb4`,
`git diff --quiet HEAD --` exit 0), their text equal to draft 05 rows 33–34; protocol version 4 in force, SHA-256
`d7fdef97a8d26084ae0fd760481760ecb81e08b14d4c4ace28ef43d8bc0d96e4` = plan §17 line 608.

## Verdict

**NOT READY FOR AG-0** — five MATERIAL findings, each marked rule-4 (S32a-1 to S32a-5); four NON-MATERIAL (S32a-6 to
S32a-9); three OBSERVATIONS (S32a-10 to S32a-12). S32a-1 is a finding about unauthorized access and the Holdout seal
evidence and is reported to the Owner under OD-P3-107 item (3). Nothing here is decided, closed or downgraded by the
reviewer.

## Findings

### S32a-1 — MATERIAL — rule-4 (data protection, the Holdout) — the `git archive` copy exports forbidden files into a drafts folder (prompt check 3; Owner check 6)
- Location: contract §E lines 155–157; §F "Must not read or open" line 177; M10 line 150; §G lines 201–204; §0 line 42;
  §U U-2 line 260; plan §2 line 17.
- Evidence:
  - The copy is "`git archive <commit> | tar -x -C <folder>` of the Pha's commit … into a new folder under
    `~/CREDIT09-local-drafts/step32-archive/`" (lines 155–156). With no pathspec, `git archive` exports every file
    tracked at that commit.
  - `src/loading.py` is tracked (README line 126 lists it under `src/`; README line 135: only `data/` and `artifacts/`
    are "không commit"). STEP 3.1 contract line 763 (OD31-20): the import-closure read was extended to `src/loading.py`
    "with absolute row counts added to the never-output list"; plan r3 `phase-02` lines 31 and 69 call it the file with
    "the never-output constant". Contract line 177 forbids reading `src/loading.py` "(except a masked read the Owner
    grants on its own)" but, unlike the decision record, not "every copy".
  - Evidence 09 is committed: seal check S-1 compares `unlock_log.json` with `HEAD` and S-2 lists the commits that touched
    it (STEP 3.1 contract lines 562–563). OD-P3-89 (plan line 542): "the implementer does not access
    `docs/evidence/09-holdout-seal/unlock_log.json`"; STEP 3.1 contract line 420: evidence 09 "is read only by the Owner
    (J-2), never by the implementer or the script". An implementer's `git archive` reads those blobs and writes copies.
    Contract line 177 does not name evidence 09.
  - `data/raw/CHECKSUMS.txt` is tracked: README line 95, "SHA-256 tham chiếu nằm ở `data/raw/CHECKSUMS.txt`, có trong
    repo". The copy therefore holds a `data/` folder, contrary to M10 ("without `data/` and `.venv` by construction"),
    §G ("the copies of §E hold no `data/`") and plan §3 rule 5 (plan line 85). The premise recorded for the Owner's choice
    of `git archive` was the same claim (plan r3 `plan.md` line 103).
  - `docs/quyet-dinh-da-chot.md`: tracked or not was not checked (forbidden to me). If tracked, the implementer's own
    command creates a copy, against OD-P3-42 (plan line 473: "never reads … directly or indirectly") and line 177 ("and
    every copy").
  - The DEC-060 evidence file under `docs/evidence/15-quality-leakage-audit/` (forbidden in STEP 3.1, contract line 425;
    never opened by any run-time check, OD-P3-98): tracked status not checked [UNVERIFIED]; not named in line 177.
  - The folder matches `~/CREDIT09-local-drafts/step32-*`. Review sessions are granted whole folders there (the present
    prompt grants `~/CREDIT09-local-drafts/step32-plan-r3/`), and S32-b reviews "the proofs of §E" (line 216). The journal
    entry of 2026-10-24 (lines 2983–2986) names `credit09-drafts-backup` as the place for drafts and backup copies; whether
    its mirroring covers `step32-archive/` is not established from the files I may read [I]. If `~/CREDIT09-local-drafts/`
    is a git working tree, a git command issued inside a copy (which has no `.git`), such as the scorer's approval check
    (protocol v5 §19.10 item 4 step 2) or a test of it, would act on that repository [UNVERIFIED].
  - The proof of §E requires reading "the import closure of the tests" (line 162); whatever imports
    `src/pipeline/splits.py` reaches `src/loading.py` (OD31-20). A copy makes that read possible without the masked-read
    rule.
- Effect: the masked-read rule on `src/loading.py` (absolute row counts; directive D9), OD-P3-89 and OD-P3-42 can be
  breached by the copy itself or bypassed through it, and M10 and §G would record a false statement.
- Remedy proposed (options; DS-1 j1 element 3, `git archive`, is an Owner decision and is not reversed here):
  (a) keep `git archive` but restrict what it exports: an explicit path list (for example `src/`, `tests/`,
  `requirements.txt` and the files a proof needs) or exclusions for `data/`, `artifacts/`, `docs/evidence/09-holdout-seal/`,
  the DEC-060 evidence file, `docs/quyet-dinh-da-chot.md` and `src/loading.py` (whether the pinned git accepts `:(exclude)`
  pathspecs in `git archive` is UNVERIFIED; test at Pha 0); tests that then cannot import `src/loading.py` are listed and
  handled as U-3 handles tests that need `data/`;
  (b) place the copies outside `~/CREDIT09-local-drafts/`, outside any git working tree and any backup mirror, under a
  name no review prompt grants as a folder, each copy removed after its run (who removes it: Owner decision);
  (c) extend line 177 to every copy of `src/loading.py`, evidence 09, the DEC-060 evidence file and anything under
  `data/` or `artifacts/`, and to the copy folder except the files a proof names;
  (d) correct M10 and §G; add a Pha 0 check by the Owner of the archive's file list (names only) before the first copy.
- OD-P3-107 item (3): no copy exists yet (no Pha runs before AG-0); this review made none and read no forbidden path.
  Whether the stop applies, and to which activities (for example the Pha 0 test of the `git archive` procedure), is for
  the Owner.

### S32a-2 — MATERIAL — rule-4 (reproducibility; a registered rule) — proposal P-1 contradicts protocol §17.6 and §19.7
- Check: 4 and 5.
- Location: contract §0 line 38; §A item 6 lines 94–96; M6 line 146; §V OD32-3 line 271.
- Evidence: P-1: "the child process never passes predictions to the parent; it computes the prediction hash of §19.9
  itself and returns only its structured record". Protocol v5 §17.6 row 1 (line 802): "U job against U re-run job, fold
  0, five models | 3.3 (timing run) | hashes (§19.9) for exact equality; when they differ, the largest absolute
  difference computed in memory by the orchestrating parent, never written as predictions; judged under §17.5". §19.7
  (lines 978–979): "How a child passes its predictions to the parent without a file is fixed in the STEP 3.2 contract".
  §17.3 (lines 780–781) sets the tolerance from "the largest observed difference". Under P-1 the parent never holds the
  vectors, so the registered judgement of a U / U re-run difference cannot be made.
- Remedy proposed: P-2 (bytes through a pipe, held in the parent's memory only, hashed there) fits §17.6 and §19.7; or
  P-1 for jobs without a registered re-run and P-2 for the fold-0 U and U re-run jobs; or a protocol amendment if the
  Owner prefers P-1. Decided at AG-0 as OD32-3.

### S32a-3 — MATERIAL — rule-4 (data protection; OD-P3-3) — tests run before their proof is accepted; first full suite before a safety review
- Check: 2 and 3; tier B item (5).
- Location: contract §E lines 161–164; §C line 125; M9 line 149; plan §2 lines 15–19; plan Pha 7 and 8 (lines 32–33).
- Evidence: line 164: "The proof is written before the run and accepted at the Pha gate"; plan §2 orders "the proofs →
  tests run in the copy → the Pha gate", so acceptance follows the run. OD-P3-3 (plan line 429): a test runs "only
  after an exact static proof …, else BLOCKED and presented; … first full suite in 3.2 after a safety review". STEP 3.1
  ran each node ID "after its accepted safety proof" (execution-plan-step-3-1 line 53). Here the first full suite
  (Pha 7) runs before the runner safety review (Pha 8) and its proof is accepted only at AG-2. OD-P3-114 item (5): no
  control on the Holdout or on leakage is relaxed.
- Remedy proposed: each proof accepted by the Owner before its run (a line of the day's decision sheet, recorded per
  §S); the proof of the first full suite reviewed before the Pha 7 run, by the Owner or by a review the Owner orders
  (what "safety review" in OD-P3-3 means is for the Owner to state).

### S32a-4 — MATERIAL — rule-4 (leakage; false PASS) — the fitting spy and the column guard are in no gate
- Check: 1.
- Location: contract §A item 3 lines 77–83; M2 line 142 (and M3 to M6); plan Pha 1 line 26; §H.2 lines 216–218.
- Evidence: the STEP 3.2 card (plan line 145) lists "fold-train-only fitting spy" and "guard against ineligible, key,
  label and gender columns". The candidate puts both in Pha 1 but no gate names them; M2 is "D-T1 to D-T12 pass; the S2,
  S4, binary-rule and UD-63 tests pass, the neutrality checks included". D-T1 (protocol v5 line 287) spies only "the
  normaliser, encoder, imputer and WOE mapping"; outside it: the `StandardScaler`, the S4 clip bounds, the per-fold
  binary classification and, unless "imputer" includes it, the `MissingIndicator`. M9 catches only tests that exist and
  fail. The S32-b scope (lines 216–218) omits the guard, the general spy and the §8 weights and sampling.
- Remedy proposed: add to M2 "the fold-train-only fitting spy over every step fitted on F (normaliser, encoder, imputer,
  missing indicator, scaler, binary classification, S4 clip bounds) and the column-guard test pass", by node ID; add
  both to the S32-b scope.

### S32a-5 — MATERIAL — rule-4 (false PASS) — stale base commit; M1 does not name the tree it reads
- Check: 2.
- Location: Document control "Base" line 17; §B item 6 line 116; M1 line 141; plan Pha 0 line 25.
- Evidence: base `c362e75…`; the last commit of the plan file is now `884e7dc…`. Protocol version 5, OD-P3-116 to
  OD-P3-122, the §17 row and the contract commit all come after the base (§B item 2; header line 6). §B item 6: "The
  branch created by the Owner from the base commit". A branch from `c362e75` carries protocol version 4 and a §17 whose
  last row is version 4; M1, run in the working tree checked out on the branch, would PASS while version 5 is in force
  on `main`.
- Remedy proposed: define the base as the `main` commit that holds the version 5 register row, OD-P3-114 to OD-P3-122 and
  the contract, recorded at Pha 0 with `git rev-parse HEAD`; create the branch from it; state that M1 compares the
  protocol file and §17 of `main` (read with `git show <commit>:<path>`, allowed in §F) and of the branch head, BLOCKED if
  they differ.

### S32a-6 — NON-MATERIAL — the neutrality checks are moved from Pha 5 to Pha 1 without saying so
- Location: contract §A item 3 line 81–82; M2 line 142; plan Pha 1 line 26.
- Evidence: DS-1 decision 7 (journal line 3074): the neutrality "is checked on synthetic data in STEP 3.2 Pha 5"; DS-1
  sheet lines 196–202 likewise. The candidate checks it in Pha 1 under M2. Earlier is not weaker, but the departure from
  the recorded wording is not flagged.
- Remedy proposed: keep Pha 1 and record the Owner's agreement (OD32-n), or follow Pha 5 under M7.

### S32a-7 — NON-MATERIAL — the `docs/17` obligations received by STEP 3.2 are not mapped
- Location: contract §A, §D, §U.
- Evidence: `docs/17` lines 92, 95 and 98: CF-NA component 2 ("STEP 3.2 for every model feature set … a recorded check
  that SK_ID_CURR is not a predictor"); CF-H-5.r4 component 2 ("the PHASE 3 pipeline records that every imputer and
  encoder is fitted inside the fold-train"); L4 (STEP 2.5) "STEP 3.2 (proposed; the PHASE 3 plan names no STEP) | a
  recorded impact evaluation". CF-H-6.r4 and CF-365243 are met through S4 and S2. The candidate names none of the three
  and §U does not list the assignment of L4.
- Remedy proposed: a table mapping each obligation to its output, gate and record; L4's assignment added to §U as an
  Owner decision.

### S32a-8 — NON-MATERIAL — the proofs, above all for the full suite, cannot be completed as written
- Location: §E lines 158–164; §F.1 lines 183–197; U-3 line 261; M9 line 149.
- Evidence: (1) the import closure of the runner tests and of `access_scan` (M10) includes `src/loading.py` (OD31-20),
  readable only by a masked read the Owner grants separately, not in §F.1; (2) the Pha 7 proof needs the existing tests,
  their fixtures and import closures, none in §F.1 (L-6 and L-8 cover two files); (3) §E requires "no pytest
  configuration file and no `conftest.py` on the path of the copy", and the command has no `-c`, whereas STEP 3.1 used an
  explicit empty configuration (`pytest-step31-empty.ini`, journal line 3002); a tracked pytest configuration or
  `conftest.py`, such as one holding the D-70 sealed fixture named in U-3, would be in every copy [UNVERIFIED whether
  either exists]; (4) U-3 covers tests that need `data/`, not tests whose proof needs a forbidden read; (5) the scorer's
  approval check runs git commands (§19.10 item 4 step 2), and a copy has no `.git` [I].
- Remedy proposed: plan the masked reads and the Pha 7 read grants; extend U-3 to tests whose proof needs a forbidden
  read; state the configuration handling (for example `-c <empty ini>` and `--rootdir`) and whether a protective
  `conftest.py` is kept; state how the scorer tests get a repository (for example a temporary one under the pytest folder).

### S32a-9 — NON-MATERIAL — the order of recording and commits is not fixed for intermediate records; the merged tree is never tested
- Check: 2.
- Location: §C line 125; §R lines 231–238; §S lines 242–243; plan §2 and §4 lines 15–19, 38–52.
- Evidence: §S records "the proof outcome of each test run" and the seal checks as `OD32-n` rows, and the Pha gates are
  lines of daily decision sheets kept outside the repository, but no step says when those rows or entries are written
  and committed (plan §4 lists no commit on `main` before Pha 9). No procedure amends the contract after AG-0 (STEP 3.1
  needed OD-P3-113). M9 runs on the branch head; after the merge into `main` (which will hold the contract, the DS-1
  record and journal entries) no suite runs.
- Remedy proposed: fix in plan §2 when each record is written and committed; add an amendment procedure or state that
  none applies; run the suite (or a named subset) on the archive of the merge commit before AG-4.

### S32a-10 — OBSERVATION — protocol and plan are both "always allowed" and items L-1 and L-2 to be granted
- Location: §F line 174; §F.1 lines 187–188. Choose one.

### S32a-11 — OBSERVATION — S4 clip when a bureau predictor has no non-missing value in F
- Location: §0 line 40; §A item 2 lines 73–75. `numpy.quantile` of an empty set is undefined; protocol case 3 of §6.2 can
  apply to the same predictor. State the precedence (for example: case 3 applies, no clip) and test it at Pha 1.

### S32a-12 — OBSERVATION — points of PV5 that the contract relies on
- PV5-5 (the `source_predictor` and `kind` of the tree S2 indicator in A1) bears on `artifacts.py` (Pha 4); PV5-6 (status
  of protocol §27.2 item 2, the §6.2 estimator settings) bears on Pha 1. Neither is listed in §B or §U.

## Checks without finding

- **1. Card coverage.** Outputs and gates of the card (plan line 145–146) map to Pha and gates: normaliser, E-1, D-T1 to
  D-T12 → Pha 1–2, M2; WOE tests (W-T1 to W-T13, following OD-P3-101 R-03) and WOE leakage (W-T10) → Pha 2, M3; weights,
  sampling, `sample_weight`, RF `max_samples` → Pha 2, M4; F1, inner-split early stopping, determinism → Pha 3, M5;
  runner, isolation, timing-mode storage and logging → Pha 4, M6; library checks → Pha 5, M7; S8 → Pha 6, M8; full suite
  → Pha 7, M9; review → Pha 8, M11. Gaps: S32a-4.
- **2. Order.** Plan §2 fixes code → commit → copy → tests → gate per Pha, then AG-1, Pha 7, AG-2, review, AG-3, merge,
  closure, AG-4. Gaps: S32a-3, S32a-5, S32a-9.
- **3. Data boundary.** No `data/` or `artifacts/` read in scope; `access_scan` on new files; seal checks S-1 to S-3 at
  Pha 0 and closure; the command of §E carries the elements of plan §11 item 5. Gaps: S32a-1, S32a-3, S32a-8.
- **4. Open decisions.** `[CHƯA CHỐT]` items (P-1, S2 indicator name, S4 quantile method, branch, archive folder,
  evidence names) appear in §0, U-2 and OD32-3 to OD32-5; U-1, U-3, U-4, U-5 present. The binary rule is applied from
  `docs/17` line 57 under OD-P3-93's own condition, not decided by the implementer. Gaps: S32a-2, S32a-7, S32a-12.
- **5. Tier B and review rule.** At most three candidates (r1); daily decision sheet; standing read list without
  `data/`, granted at AG-0; subjects PV5, S32-a, S32-b named in advance; AG-3 requires no open MATERIAL or rule-4
  finding (stricter than OD-P3-107 item (6)). Gap: S32a-3.

## Method, reads and deviations

- Read: the two S32-a files; the PV5 files; the PHASE 3 plan (lines 1–439, 546–618); the journal (headings, lines
  2981–3130); the STEP 3.1 contract (searches, lines 763 and 767–769); the STEP 3.1 plan (one search); `docs/17` (lines
  86–99 and a search); `README.md` (lines 95–151 and a search); the version 1 review report (lines 60–71); the DS-1 sheet
  draft 04; `step32-plan-r3/plan.md`, `phase-02`, `phase-03`, `phase-04`. Commands: as listed in the PV5 report
  (`shasum`, the two permitted git forms on three exact files, `diff`, `grep -n` on single named files, `sed -n`, `tail`,
  `wc -l`, one `ls -la`, `date`).
- Deviation: a wildcard hash also hashed `report-bundle-2026-10-25.md`, outside the list (SHA-256
  `0c926b822723b0a2f5490fa473cc8933f11c9f3a5a8b76fba83cff3e61c35fca`); its name was shown by `ls -la`; its content was not
  displayed, read or used.
- Not read: `data/`, `artifacts/`, `.venv/`, `docs/quyet-dinh-da-chot.md` or any copy, A.10, A.14, `src/loading.py`,
  session transcripts. No test or script run; no git command on a forbidden path; no file changed except the two reports.

## Open questions for the Owner

- S32a-1: does OD-P3-107 item (3) apply, and to which activities?
- S32a-3: what "safety review" in OD-P3-3 requires before the first full suite.
- S32a-7: which STEP receives L4.
