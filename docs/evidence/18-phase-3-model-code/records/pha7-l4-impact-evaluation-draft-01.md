# STEP 3.2 — Pha 7: the L4 impact evaluation (draft 01)

**Status:** written by the implementer on 2026-10-28 at 18:57 +07 (`date` before the write: 18:56:38), in turn 2 of
Pha 7 of the session "STEP 3.2 Pha 7 — Full suite and evidence", under the Owner's message headed "Owner, 18:46 NGÀY
28/10/2026" (P7-T2 (a)). Rule of the contract, §A item 9, row L4: a written impact evaluation from the files of §F.1
only; no code of STEP 2.5 is changed; a read outside §F.1 stops and goes to the Owner. The text goes to evidence 18,
item `L4 impact evaluation`, and to `docs/18` at turn 3. No read stopped.

## 1. Sources

| Source | Grant | Copy read | Parts |
|---|---|---|---|
| the STEP 3.2 contract | §F "Read" | `git show main:` (SHA-256 `44d38a22681392da9fedbbc9ff2680ab42f6f8be8ca92c0ec4fd31d6b6223f52`) | §0 row L4 (line 90); §A item 1; §A item 9, rows CF-NA component 2 and L4 (lines 177, 180); U-6; OD32-8 |
| `docs/17-phase-3-intake.md` | L-3 | `git show main:` (SHA-256 `dbdc2fda23aedc3bf0cf985bdfa91299b614d4d9fd04bcb1cb5efe8a7c7b8bc8`) | static scan (line 28); pins (lines 30 to 36); input contract (lines 38 to 53); obligations (lines 87 to 98) |
| the journal `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` | L-2 | `git show main:` (SHA-256 `f72886a278b2ae1f7a343b9433f1b8e4a65165b77a9246fdaad4558ec4139ae7`) | lines 1345 to 1356, 1373 to 1376, 1567 to 1569, 3228 to 3231, 3308 to 3312 |
| the PHASE 3 plan | L-2 | `git show main:` (SHA-256 `6129aaa83342671766876ceb6ac93f5d0e2b8568fd41621b8bd0345efa77aade`) | line 145 (the outputs of STEP 3.2) |
| the protocol | L-1 | `git show main:` (SHA-256 `7ae0707f895f39dee4e4ec8e5c3b92bafac28c6c583750fa7875205f65490fb3`) | §3, lines 92 to 101; §21, A1 and A2, lines 1180 to 1207 |

Not read: the STEP 2.5 contract (outside §F.1), any code of STEP 2.5, of STEP 3.1 or of STEP 3.2, any data.

## 2. L4, as the contract and the §F.1 files state it

- The contract (§A item 9, row L4) names L4 as "the clause of the INST G24 that is always true (STEP 2.5 contract line
  520)", and the question of the evaluation as which control of PHASE 3 checks the column names of the feature table
  independently of G24. The text of that clause is in the STEP 2.5 contract and is not quoted here.
- `docs/17` (obligations, line 98): L4 (STEP 2.5) is a deferred item with work; receiving STEP 3.2; completion
  criterion "a recorded impact evaluation"; open.
- The journal: at the closure of STEP 2.5, L4 was carried forward to STEP 2.9, Owner-deferred and not decided (lines
  1355 and 1375); it stayed with STEP 2.9 at the closure of STEP 2.7 (line 1569); at AG-0 of STEP 3.2, under option A,
  STEP 3.2 received it, with the impact evaluation at Pha 7 recorded in evidence 18 (lines 3310 and 3311). The journal
  also records another STEP 2.5 finding on G24, C-02 (line 1350): its clause on repeated triples recomputes the source
  counts only, row preservation being shown by G7 and other tests. C-02 is a different clause; it is not the subject of
  L4.

## 3. Controls of PHASE 3 on the column names, independent of G24

| # | Control | Source | What it checks | When |
|---|---|---|---|---|
| 1 | the pins of STEP 3.1 | `docs/17`, pins | the SHA-256 of the frozen contract and of the feature table, recomputed and EQUAL to the pinned values: the table and the contract that PHASE 3 uses are fixed, columns included | the STEP 3.1 run |
| 2 | the input contract of STEP 3.1 | `docs/17`, lines 42 to 52 | on the frozen contract: the label and key roles, the gender column not a predictor, each predictor in exactly one eligibility group, the predictor and string-predictor counts | the STEP 3.1 run |
| 3 | the feature sets | protocol §3, line 97 | each feature set is the eligible predictor set that the frozen contract tags for it | every PHASE 3 run |
| 4 | the column guard | PHASE 3 plan line 145; contract §A item 1 and §A item 9, row CF-NA component 2 | the predictors of a configuration hold no key, label or gender column, no repeated name and no name outside the configuration's eligible set of the frozen contract; checked before any fit; from STEP 3.3 on, its result is written per configuration into each run manifest (S32a-14, journal line 3308) | every configuration of every run from STEP 3.3; on synthetic data in STEP 3.2 (Pha 1, Pha 4) |
| 5 | the A1 column map | protocol §21, lines 1191 to 1193 | every column of the transformed matrix has exactly one `source_predictor`, an eligible predictor of the run's configuration; no `EXT_SOURCE_1` to `EXT_SOURCE_3` in the X run | every fold-job that writes fold artifacts, from STEP 3.3 |
| 6 | the A2 constraint (5) | protocol §21, line 1207 | the WOE columns of A1 are exactly the predictors selected in A2 | every LR + WOE fold-job that writes fold artifacts |

## 4. Evaluation

- Controls 3 to 6 compare the name of every column that reaches a model with the eligible predictor names of the frozen
  contract, and keep the key, label and gender columns out; none of them uses G24 or a result of STEP 2.5 other than the
  feature table itself. Controls 1 and 2 fix the table and the contract and check the contract's own structure; they do
  not compare the table's column names with a specification.
- So, for the names of model inputs, PHASE 3 has checks independent of G24 (4 to 6), applied from STEP 3.3 to every
  configuration and fold-job and tested in STEP 3.2 on synthetic data only.
- What these checks do not cover: the values and the construction of the INST columns, which are the subject of the
  STEP 2.5 gates; a column of the feature table that the frozen contract does not name, which no configuration selects
  and so never reaches a model; and, on real data, anything before the first load of STEP 3.3 `[UNVERIFIED]`.
- No code of STEP 2.5 is changed. The limitation stays as STEP 2.5 left it: the always-true clause of G24 checks
  nothing; its effect on PHASE 3 is bounded by controls 3 to 6 for the names of model inputs.

## 5. For evidence 18 and the Owner

- Evidence 18, item `L4 impact evaluation`: §3 and §4 in short, with the sources of §1; `docs/18`: one paragraph.
- **P7-L4 (Owner):** at AG-2, L4 recorded as (a) evaluated, the limitation kept as stated in §4 `[recommended]`; or
  (b) carried further, with the receiving STEP named by the Owner.
