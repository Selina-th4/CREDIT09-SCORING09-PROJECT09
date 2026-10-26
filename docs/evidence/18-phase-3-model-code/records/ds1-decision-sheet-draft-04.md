# DS-1 — decision sheet before the STEP 3.2 contract (draft 04)

**Status:** `[DRAFT FOR THE OWNER — NOT DECIDED]`. Prepared on 2026-10-24 outside the repository, after the Owner's
permission of 23:24 +07 for step 1c of plan phase 0 (read-only), which is the last re-read: what it does not verify
keeps the label [V-plan]. Built from draft 03 (`ds1-decision-sheet-draft-03.md`, SHA-256
`b928fa3c7b57e4b9865f4b8113c1a3bd3cbd18a553407b908253951a71835f12`); drafts 01 (SHA-256
`9434c1458dfb3b53881dfadfc5be467ae742defffe998dc12f4c85e0edf9b005`), 02 (SHA-256
`837acec86fceeb1be159dc67f699a97c413882166f4dc5abdfebd7484c49a283`) and 03 are kept unchanged. Nothing here is in
effect until the Owner decides it in one message with the time and the journal entry recording it is committed by the
Owner (OD-P3-108).

Labels: **[V]** re-read in the source on 2026-10-24 under the permissions of 20:48, 23:16 and 23:24, with its
location; **[V-plan]** read at the plan stage and not re-read (outside those permissions, or a chat message); **[I]**
inference; **[P]** proposal. Every numeric threshold stays `[CHƯA CHỐT]` until the Owner decides it.

Sources: `plan3` = `plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md`; `protocol` =
`plans/260925-roadmap-phase-0-10/protocol-phase-3.md`; `docs/17` = `docs/17-phase-3-intake.md`; `contract31` =
`plans/260925-roadmap-phase-0-10/execution-contract-step-3-1.md`; `journal` =
`plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md`; `brainstorm` =
`step32-ck-brainstorm-r1/brainstorm-step32-report.md`; `proposal` =
`step31-execution/governance-budget-proposal-draft-01.md`; `plan r3` = `step32-plan-r3/`.

## Why this sheet comes before the contract [V]

- Protocol §6.2 (lines 184–221): "Until all three are decided and recorded, the STEP 3.2 contract is BLOCKED." (the
  three UD-63 cases).
- Protocol §23 slot table (lines 1240–1242): S2 (UD-14), S3 (UD-15) and S4 (UD-16) are due "before the STEP 3.2
  contract"; plan3 §15 (lines 386–388): UD-14 "STEP 3.1 evidence, before the STEP 3.2 contract", UD-15 and UD-16
  "same".
- Protocol §23 (lines 1248–1249): "a slot is filled only by an Owner decision recorded as an `OD-P3-n` row and a
  committed protocol amendment".
- contract31 §S (lines 677–683): the `OD-P3-n` rows in the PHASE 3 plan record "S2, S3, S4 and the UD-63 cases. Each is
  recorded there with its protocol amendment."
- OD-P3-104 (plan3 line 568): "The wording of T-01 and T-04 is corrected in the next protocol amendment, the UD-63
  amendment required before the STEP 3.2 contract"; the row ends "the three UD-63 cases stay open and the STEP 3.2
  contract BLOCKED".
- Later `OD-P3-n` rows: plan3 §15 states that its table is not updated after STEP 3.0 Pha 1 and that a later `OD-P3-n`
  row in §16 supersedes it [V]. Two searches of plan3 from line 569, one for UD-14, UD-15, UD-16 and UD-63, one for S2,
  S3 and S4 as whole words, CF-365243 and CF-H-6, found the same single line, 586 (OD-P3-110) [V]; that row fixes how
  `c_min` is decided and recorded (item e) and decides none of S2, S3, S4 or UD-63. A row that uses none of these
  labels was not searched [I].

## Items

The Owner answers each item with an option code (for example `c3`).

### a. Tier B for STEP 3.2
Source [V]: brainstorm §4.1 (lines 62–76), option G2 "(chosen)"; proposal line 20 (tier B row), lines 23–28 (§3
working rules), lines 30–33 (§4).
- a1: adopt tier B as an `OD-P3-n` row: at most three contract candidates; one decision sheet per day; one standing
  read list without `data/`, granted at the first gate; review under OD-P3-107 unchanged: an initial review and at most
  two re-checks per subject, aiming at 0 to 1 re-checks.
- a2: keep tier A.

Recommendation [P]: a1.

Notes [V]:
- The proposal's tier B row reads "initial review plus at most one re-check" and "one decision sheet per STEP".
  Brainstorm §4.1 keeps "the cap of two re-checks rather than the one of the tier-B proposal" and one decision sheet per
  day (as proposal §3 states it), and calls the proposal "not adopted". a1 follows brainstorm §4.1, not the proposal row.
- The other working rules of proposal §3 are not part of a1: no gate decision or run on Development between 22:00 and
  06:00; at most two drafts per journal entry; every Owner decision of the day listed in that day's journal entry. To
  add any of them, the Owner names it in the reply.
- Brainstorm §4.1, risk of G2: "needs an `OD-P3-n` row adopting tier B".

### b. Reading of OD-P3-107 for a shared review session
Source [V]: OD-P3-107 (plan3 line 583), items (1) and (10).
- b1: adopt the reading "two named subjects may be reviewed in one fresh session; each keeps its own findings, IDs,
  rounds and limits; neither subject is split nor merged".
- b2: one subject per fresh session, in sequence.

Recommendation [P]: b1. Protocol v5 and the STEP 3.2 contract can then share one review session (plan r3 phase 3).

Notes:
- [V] Item (1): "Each review subject (a STEP's contract, its outputs, or a protocol amendment) gets one initial
  independent review and at most two ordinary targeted re-checks; each review and each re-check is held in a fresh
  session." Protocol v5 and the STEP 3.2 contract are two subjects.
- [V] Item (10): the review subjects of a STEP are "each named in advance in the STEP's contract"; "the implementer
  never splits a subject or names a new one to gain rounds".
- [I] OD-P3-107 neither allows nor forbids two subjects in one fresh session; b1 is a reading for the Owner to record,
  not a rule stated in the row. Protocol v5 is a protocol-amendment subject and is reviewed before the STEP 3.2 contract
  is approved, so the DS-1 journal entry names both subjects in advance.

### c. S2 (UD-14): the value 365243 in `DAYS_EMPLOYED`
Source [V]: docs/17 §CF-365243 (lines 165–192): share of rows 0.1794; share missing 0.0; per fold 0.178 to 0.1803
(folds 0 to 4: 0.18, 0.178, 0.1803, 0.1798, 0.1792); lineage `missing_semantics: UNRESOLVED`; policy of the frozen
contract: "Kept unchanged in PHASE 2 with no meaning asserted. Any treatment is decided in PHASE 3 with Owner approval,
inside the preprocessing pipeline, fitted in fold-train where it depends on data and never on the Holdout."
- c1: keep the value as it is.
- c2: replace it by missing.
- c3: replace it by missing and add an indicator column.
- c4: keep the value and add an indicator column.
- c5: clip with bounds fitted on fold-train.
- c6: a rule per branch, stated by the Owner.

Recommendation [I]: c3. 365243 days is about 1 000 years, far from any length of employment, so on the numeric scale
the value distorts the standardisation of the LR branch [I]. The sources assert no meaning for the value [V], and the
decision asserts none: it states only that the value is handled as missing, with an indicator. After c3 the value goes
through the missing-value handling of each branch (protocol §6.4, lines 228–244).

SB-7: the decision also states the method limit noted in SB-7, that the value is detected by exact match only [P]. SB-7
is an OBSERVATION with no destination [V]: journal line 2812, "SB-5, SB-6 and SB-7 are OBSERVATIONs; they stay in the
report, and this entry records no action on them." Its destination is neither the next required amendment nor the STEP
3.2 contract, so stating the limit is optional. The text of SB-7 is in the review report that the journal entry refers
to, which was not read [V-plan].

Notes:
- [I] `DAYS_EMPLOYED` has no missing value (share missing 0.0 [V]), so after c2 or c3 its missing values are exactly
  the rows that held 365243. In the LR branch, protocol §6.4 (line 232: "median of F plus an indicator") and the
  `MissingIndicator(features='missing-only')` of §6.2 then already produce that indicator; c3 states that its indicator
  is not added a second time there (two identical columns). In the WOE branch these rows go to the missing bin (§6.4,
  line 232). In the tree branches NaN is passed natively (§6.4), so only there does c3 add a column that c2 does not.
- Effect [V], docs/17 option table (lines 185–192): "keep" is the "same as the STEP 2.8 baseline"; "branch-specific"
  "depends on the branch"; every other option "differs from the STEP 2.8 baseline"; "missing plus indicator" adds "one
  more term per feature". Stated in the decision.

### d. S4 (UD-16): the CF-H-6.r4 columns
Source [V]: docs/17 §CF-H-6.r4 inventory (lines 194–202): `DAYS_EMPLOYED` (CF-H-8.D8); `bureau.csv:DAYS_CREDIT_UPDATE`
(CF-H-8.D2), predictors `BUR_DAYS_CREDIT_UPDATE_MAX`, `_MEAN` and `_MIN`; register row CF-H-6.r4 (line 91): "for each
used affected feature, a handling decision recorded before its use; otherwise a recorded check, with its scope, showing
that no affected feature is used". `DAYS_EMPLOYED` is handled by item c. For the three bureau aggregates:
- d1: keep them as they are in every branch.
- d2: clip them in every branch, with bounds fitted on fold-train.
- d3: per branch: the tree models keep them; LR on the one-hot branch clips them with bounds fitted on fold-train; the
  WOE branch bins them without a clip.

Recommendation [I]: d3. Extreme values move the scaling and the coefficients of LR; tree splits and WOE bins do not
depend on how far the tail goes. d3 states the WOE branch explicitly; plan r3 said only "LR".

### dq. Clip bounds (only if d2 or d3)
- dq1: quantiles 0.01 and 0.99 of fold-train.
- dq2: quantiles 0.005 and 0.995 of fold-train.
- dq3: other values, stated by the Owner.

Recommendation [P]: dq1, a common convention [I], not checked against a cited source; `[CHƯA CHỐT]` until the Owner
decides. Without a value here the S4 slot stays open and the contract stays BLOCKED.

### dh. D-H: CF-H-8.D5 (item d2 of plan r3)
Source [V]: docs/17 line 201: "Pending: CF-H-8.D5: the bureau columns with extreme lower bounds are not named in the
sources read for this intake"; line 202: "the handling is decided before the STEP 3.2 contract (slot S4)"; row
CF-H-8.D5 (line 129): "a meaning related to the CF-H-6.r4 row".
- dh1: no handling until the columns are named; S4 counts as filled for the four predictors of the inventory, with
  CF-H-8.D5 recorded as open and as a thesis limitation; no code special-cases unnamed columns.
- dh2: the Owner names the columns from a source of record; they are then handled as in item d.

Recommendation [I]: dh1.

Note [I]: while the D5 columns are unnamed, neither branch of the register criterion (line 91) can be shown for them;
choosing dh1 is the Owner's decision that S4 is filled with that part open.

### e. S3 (UD-15): `c_min`
Source [V]: contract31 line 72 (§0): "UD-15 (`c_min`) | **PENDING**: never fixed automatically from A.10; never decided
from validation or Holdout rows | not decided in STEP 3.1"; OD-P3-110 (plan3 line 586), item (4): "`c_min` (UD-15) is
decided by the Owner from the record, never from validation or Holdout rows, and is recorded as an `OD-P3-n` row with a
committed protocol amendment (protocol §23, slot S3)"; OD-P3-110 item (3): no statistic, category, count, share or
predictor-level fact from the record is "published, quoted in a decision row or reported" unless the Owner has
recorded "an assessment that its publication would expose neither the data size nor Holdout membership"; plan3 §15
UD-18 (line 390): the category-evidence bands "< 10, 10–49, 50–99, 100–499, ≥ 500; share classes"; protocol §23 S3
(line 1241): evidence "STEP 3.1 A.7"; blocked while open: "no STEP 3.2 contract; no WOE or rare-group pipeline".
- The Owner reads the Owner-only A.10 record alone and writes only the chosen value of `c_min`, with no count from
  A.10; the value is not decided from validation or Holdout rows; neither the reply nor the `OD-P3-n` row quotes any
  fact from the record (OD-P3-110 item (3)).

Recommendation: none. The implementer never opens the A.10 record. Value `[CHƯA CHỐT]`.

Notes [I]:
- OD-P3-110 calls it "the record" (the Owner-only record outside the repository under the STEP 3.1 contract); that this
  is the record contract31 line 72 calls A.10 is an inference.
- The protocol slot table names the STEP 3.1 evidence A.6 (S2), A.7 (S3) and A.4 (S4); docs/17 records the CF-365243
  evidence as A.9 (line 96) and the CF-H-6.r4 inventory as A.11 (line 91); contract31 line 72 ties `c_min` to A.10. The
  two numberings were not reconciled in the sources read; protocol v5 and the `OD-P3-n` rows cite one of them, with the
  mapping.

### f. UD-63 cases 1 to 3 and the wording of T-01 and T-04
Source [V]: protocol §6.2 (lines 184–221), the UD-63 table; protocol §6.4 (line 234); OD-P3-104 (plan3 line 568).

The cases as §6.2 defines them, on F only [V]: case 1 "a numeric predictor whose non-missing values in F are all 0";
case 2 the same with "all 1"; case 3 "a numeric predictor with no non-missing value in F". For each case "the Owner
decides how the predictor is classified and treated in the LR branch"; for case 3, "the §6.4 row for a predictor
entirely missing in F is not changed, and whether it settles this case is part of the decision".
- f1: adopt the proposal below for the three cases and the wording.
- f2: another treatment, stated by the Owner per case.

Proposal [P]:
- cases 1 and 2: kept; classified as binary 0/1 in the LR branch, so not scaled; imputed by the median of F, which is
  the constant itself;
- case 3: kept; the §6.4 row settles it [V, line 234]: "kept, imputed under `keep_empty_features=True` (verified in STEP
  3.2)" for LR, "missing bin only" for LR + WOE, NaN for RF, XGBoost and LightGBM; the row is unchanged;
- T-01 and T-04 are worded in protocol v5 as OD-P3-104 reads them [V]: (T-01) in protocol §19.10 item 2, "committed
  before the run" applies to a `RUN: NEXT` approval; a `RUN: <run_id>` approval is committed after the BLOCKED
  comparison of the run it names; (T-04) the conditions of item 4 step 9 for a `RUN: <run_id>` approval (§27.2 item 24)
  are approved by OD-P3-104, not by AG-4.

Recommendation [P]: f1.

Notes [I], checked on synthetic data in Pha 5 (nothing was run for this draft):
- On F each of these columns is constant; on validation rows it need not be. The treatment is neutral at prediction
  only if the LR coefficient fitted on F is 0. For an all-0 column this follows from any L2 penalty; for an all-1
  column, and for the missing indicator of case 3 (all 1 on F), it holds when the intercept is not penalised, which
  depends on the solver.
- Under `keep_empty_features=True` the imputed value of an entirely missing column is a constant fixed by
  scikit-learn, not learnt from F; its value is checked in Pha 5 together with the rest of the §6.4 row.

### g. Channel 11: artifacts that list the categories per fold or for Development
Source [V]: contract31 carry-forward, lines 734–735: "Later artifacts that list categories per fold or for the
Development set (`step31-draft-r9/channel-11-step-3-2-r9.md`): PROPOSED / UNVERIFIED, to be raised before the STEP 3.2
contract." The label "channel 11" comes from the name of that draft; the draft, which holds the proposal, was not read
[V-plan]. plan3 §11 item 7 (lines 320–324) [V]: the WOE good and bad counts "are absolute Development counts, kept in
the untracked run artifacts and never published (§3 rule 8)".
- g1: allowed only in the untracked run artifacts, never published.
- g2: not produced.

Recommendation [P]: g1, the same rule as the WOE good and bad counts (plan3 §11 item 7). The item is to be raised
before the STEP 3.2 contract [V], so DS-1 is where it is decided.

### h. README "Trạng thái" is stale
Source [V]: `README.md` §"Trạng thái" (lines 14–39): "PHASE 2: chưa bắt đầu."; its STEP table ends at STEP 1.8.
- h1: update it in a small documentation commit, drafted by the implementer and committed by the Owner.
- h2: leave it.

Recommendation [P]: h1.

### i. Schedule
Source [V]: brainstorm §4.3 (lines 85–101): "Proposed, not adopted (Owner: no preference). Kept for DS-1 as a working
target, not binding." Targets: by 27 Oct DS-1, protocol v5 and the shared review; by 2 Nov STEP 3.2; by 5 Nov STEP 3.3;
by 14 Nov STEPs 3.4 to 3.6; by 18 Nov STEPs 3.7 and 3.8, PHASE 3 closed; by 25 Nov PHASE 4; by 6 Dec PHASE 5 to 7; by
16 Dec PHASE 8 and 9; by 24 Dec PHASE 10 and 11; 27 Dec buffer.
- i1: adopt as a non-binding target.
- i2: adjust, stated by the Owner.
- i3: leave open.

Recommendation [P]: i1.

Note [I], replacing the remark of draft 01: the shift of "about 1.5 days" (plan r3, validation question 5 [V]) is
measured against the three-day box. Against the targets above, a box of 4.5 days from an AG-0 on 27 Oct ends between
about 31 Oct and 1 Nov, and five days end by about 1 Nov, both inside the 2 Nov target. The dates move only if AG-0
comes later than 27 Oct.

### j. Working method and time box of STEP 3.2
Source [V]: plan r3 `plan.md` validation log (lines 88–119), questions 1 to 5; plan3 §4 (line 107): "`src/models/`,
split per DEC-014 (pipelines per branch, CV runner, tuning, ablation, statistical reports, artifact writer)", principle
`[OWNER-DECIDED]`, file list `[PROPOSED]` (UD-23); plan3 §15 UD-23 (line 395): due "STEP 3.2 contract". The Owner's
chat message of 2026-10-24 after question 5 [V-plan] (a chat message, quoted from draft 01): "phải làm mọi thứ thật chi
tiết và cẩn thận, không vì mục tiêu 3 ngày mà cắt ngắn step 3.2, tôi thoải mái khi nâng hạn lên 4-5 ngày".
- j1: record all of:
  1. UD-23: the `src/models/` files split per DEC-014 as plan3 §4 states it, the pipelines split by branch (validation
     question 1);
  2. an own branch, one commit per Pha, merged into `main` by the Owner only after AG-3;
  3. the isolated copy made by `git archive` of the Pha's commit; tests run on committed code only;
  4. a time box of 4.5 days from AG-0 (validation question 4: three days; raised to 4.5 days by question 5); the Owner
     accepts 4 to 5 days; a duration beyond three days is not a contradiction;
  5. no content of STEP 3.2 is cut to meet a date; detail and care come first;
  6. a duration beyond five days is reported at the day's decision sheet with its cause and options.
- j2: change one element, stated by the Owner.

Recommendation [P]: j1. Element 6 is a proposal of the implementer, not an earlier Owner answer.

### k. Pha breakdown of STEP 3.2
Source [V]: plan r3 `phase-04-step32-pha-breakdown.md`: Pha table (lines 24–37), Pha 0 to 9; gates (lines 41–50),
AG-0, the Pha gates, AG-1 to AG-4; line 39: "The estimates add up to 4.5 days [I], equal to the box (Owner, validation
session 1, question 5); no slack is left." The Owner's message of 2026-10-24 "tiếp tục step 3.2 với các pha như sau",
which repeats the 10 Pha [V-plan] (a chat message).
- k1: the 10 Pha (0 to 9) and the gates AG-0 to AG-4 are the basis of the Pha table of the STEP 3.2 contract; they bind
  only once the contract is approved at AG-0.
- k2: change, stated by the Owner.

Recommendation [P]: k1.

## Left to the contract stage (not decided here)

- Which of the two binary rules of protocol §6.2 applies [V]: "the STEP 3.2 contract states which rule applies".
- How a child process passes predictions to the parent without a file in the timing mode [V-plan].
- The branch name (for example `step-3-2-models`), the standing read list, and the check of the `src/models/` names
  against the existing `src/` tree [P].
- The mapping between the two numberings of the STEP 3.1 evidence (item e) [I].

## Still open, not needed before the contract

- D10 (the meaning of 27 December); D11 (the Streamlit fallback and the grading rubric) [V-plan].
- UD-17 (the S8 tolerance) [V]: plan3 §15 (line 389) due "STEP 3.2 study, before the STEP 3.3 contract"; protocol §23
  S8 (line 1246) "approved before the STEP 3.3 contract is locked"; decided after the S8 study of Pha 6.

## Not re-read (stays [V-plan]; the re-read of 23:24 was the last one)

- The draft `step31-draft-r9/channel-11-step-3-2-r9.md` named by contract31 line 734, and the two other lines of
  contract31 that contain "channel" (lines 250 and 251) (item g).
- The text of SB-7, in the review report that the journal entry refers to (item c).
- `OD-P3-n` rows of plan3 that use none of the labels UD-14, UD-15, UD-16, UD-63, S2, S3, S4, CF-365243 or CF-H-6; the
  highest `OD-P3-n` code (OD-P3-113 per plan r3).
- The chat messages quoted in items j and k.

## After the Owner's reply

1. The implementer drafts the journal entry recording DS-1; the Owner runs the hygiene test, appends and commits it.
2. Plan phase 1: protocol v5 and the new `OD-P3-n` rows, from OD-P3-114 after the code-unused check.

## Reply template

```
Owner, [HH:MM]: DS-1
a: a1 / a2
b: b1 / b2
c: c1 / c2 / c3 / c4 / c5 / c6 (c6: ghi quy tắc từng nhánh)
d: d1 / d2 / d3
dq: dq1 / dq2 / dq3 = ___ (chỉ khi d2 hoặc d3)
dh: dh1 / dh2
e: c_min = ___ (chỉ ghi giá trị, không ghi số đếm nào từ A.10)
f: f1 / f2
g: g1 / g2
h: h1 / h2
i: i1 / i2 / i3
j: j1 / j2
k: k1 / k2
```
