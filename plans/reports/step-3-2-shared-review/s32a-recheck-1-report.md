# S32-a — re-check 1 report (STEP 3.2 execution contract and plan, candidate r2)

**Session clock:** re-check started 03:57 +07 on 25/10/2026; review reads stopped 04:15 +07 (see "Stop" below); this
report written from 04:15 +07 on 25/10/2026.
**Reviewer:** a fresh session that wrote none of the reviewed files and did not run the initial review. Subject S32-a
under OD-P3-107 item (1) and OD-P3-115; re-check 1. Findings `S32a-n`; PV5 has its own report and IDs. Nothing here is
decided, closed or downgraded by the reviewer; I do not lift the stop on S32a-1.
**Prompt:** `~/CREDIT09-local-drafts/step32-contract-r2/recheck-prompt-draft-02.md`, SHA-256
`b18860632f10195dc62820d7bd4ab10e0489b82bfc5b94ef9003115df1aab869`, with the Owner's edits of 03:56 +07
(`<addendum commit>` = `d8063b6e27ede27e8e60a3e74bdfae663eb1150e`; check 4 reads OD-P3-123 in rows draft 07).

## SHA-256 checks

All 19 files of the prompt's two tables match their stated SHA-256 (full table in the PV5 report, same session). For
this subject: `execution-contract-candidate-r2.md` `e10864fee7c4dfc05e591f55911892d5274be2e01d05c6931481d9b7a2ea1032`
MATCH; `execution-plan-candidate-r2.md` `93d81e87fccae9a2f32d907081c5c2f00aa09de252bf0ae92f23f7e90625403e` MATCH;
`findings-handling-table-draft-02.md` `6374fa7ee5789d9f40b6f24c63705590da79b457fec517b0019f4c80010c1277` MATCH;
`ag0-decision-notes-draft-01.md` `93c34daf6ef134832fe29cc9de24d442405ce072c7769a4e142485babe0c13c0` MATCH; candidate r1
contract `b195d3c7…b7c541` and plan `f8395895…71233` MATCH; initial report `3f63aed7…cfd97` MATCH. Journal last commit
`d8063b6e27ede27e8e60a3e74bdfae663eb1150e`; PHASE 3 plan last commit `884e7dc798d7bafe23ef024a64d115836f8abdb4`;
`git diff --quiet HEAD --` exit 0 on the eight repository files of the read list.

## Verdict

**NOT READY FOR AG-0.** S32a-1 is **PARTLY RESOLVED, not resolved in full** (the stop stays; only the Owner lifts it).
S32a-2 to S32a-12 resolved. New: one MATERIAL finding marked rule-4 (S32a-13), reported to the Owner at once under
OD-P3-107 item (3); one NON-MATERIAL (S32a-14); one OBSERVATION (S32a-15).

## Re-check of the initial findings (check 1)

### S32a-1 — MATERIAL, rule-4 — PARTLY RESOLVED (not resolved in full)
- In place, against the Owner's decision 8 (journal lines 3169–3176):
  - (a) path list only: §E line 202–203, `git archive --format=tar -o <copy>/archive.tar <commit> src tests
    [<configuration file named by the accepted proof> …]`; "never `data/`, `artifacts/` or `docs/`".
  - (b) copy root: §E lines 196–200, proposed `credit09-test-copies/` in the home folder `[CHƯA CHỐT]`, fixed at AG-0,
    outside `~/CREDIT09-local-drafts/`, every git working tree and every backup, name not `step32-`; the Owner checks at
    Pha 0 that `git -C <copy root> rev-parse --show-toplevel` fails and that no backup mirrors it; U-7 line 368.
  - (c) never-read rule on every copy: §E lines 207–209; §F "Must not read or open" line 245.
  - (d) M10 line 187 and §G lines 278–284 corrected (no `data/`, `data/raw/CHECKSUMS.txt` named, no `docs/`). The Owner
    views the `tar -t` name list before the first extraction: §E lines 204–205, M10, plan Pha 0 line 32. The Owner deletes
    the copies: §E lines 205–206, §F "Must not delete" line 247, §R.1 line 336.
  - Stop wording: status lines 11–14, §B item 7 line 153, U-0 line 361, plan lines 7–8.
- The exports named in the finding are gone from the copies: `data/raw/CHECKSUMS.txt` (under `data/`), evidence 09, the
  DEC-060 evidence file and the decision record (under `docs/`), and the drafts-folder location. `src/loading.py`
  stays in every copy by the Owner's choice of `src/`, under the never-read rule and the masked read G-1.
- Not resolved: the finding's "Effect" included that the masked-read rule on `src/loading.py` (absolute row counts; D9)
  "can be … bypassed through" the copy. Candidate r2 closes that route for `src/loading.py` (G-1) but opens unmasked
  reads of other copied files that may hold the same values (G-3 for every existing test; L-4 for `src/config.py`), and
  §E lines 208–209 and M10 assert from name lists only that the path list keeps every never-read file except
  `src/loading.py` out of every copy. Details and remedy: S32a-13. When S32a-13's remedy is in place, S32a-1 can be
  re-checked as resolved. The `git archive` syntax stays [UNVERIFIED] until Pha 0 (§E line 204), which is acceptable.

### S32a-2 to S32a-12

| ID | Class (initial) | Result | Location and evidence in candidate r2 |
|---|---|---|---|
| S32a-2 | MATERIAL, rule-4 | RESOLVED | §0 line 48 (P-2 for every job, Owner 02:54, decision 9 journal line 3177); §A item 6 lines 119–123 (bytes through a pipe, held and hashed in the parent; the fold-0 U and U re-run difference computed in memory; no prediction file); M6 line 183; OD32-3 line 376. Fits protocol §17.6 row 1 and §19.7 as quoted in the initial report; no v4→v5 hunk touches §17 or §19.7. |
| S32a-3 | MATERIAL, rule-4 | RESOLVED | §E lines 224–230: "the Owner accepts it before the run, by one line in the day's decision sheet naming the proof's SHA-256 …; a run without that line is BLOCKED"; §C line 162; plan §2 lines 21–24 (proofs → acceptance → run); S32-p = the OD-P3-3 safety review: §H lines 291–292, M12 line 189, M9 line 186 "after M12", plan Pha 7 line 39; §R.1 line 331. Matches decision 10 (journal lines 3178–3180). |
| S32a-4 | MATERIAL, rule-4 | RESOLVED | M2 line 179 names the spy over normaliser, encoder, imputer, missing indicator, scaler, per-fold binary classification and S4 clip bounds, and the column-guard test; M3 line 180 the spy over the WOE binning and mapping; §A item 3 lines 100–103; S32-b scope §H item 2 lines 298–301 adds the column guard, the spy and the §8 weights and sampling. |
| S32a-5 | MATERIAL, rule-4 | RESOLVED | Base line 25 (the `main` commit holding the v5 register row, OD-P3-114 to OD-P3-123 and the contract; `git rev-parse HEAD` at Pha 0); §B item 6 line 152; M1 line 178 (`git show` of the protocol and the PHASE 3 plan on `main` and on the branch head, each hashed; §17 compared; BLOCKED on a difference); plan Pha 0 line 32. |
| S32a-6 | NON-MATERIAL | RESOLVED | §0 line 52; M2 line 179; OD32-7 line 380; decision 11 (journal line 3181). |
| S32a-7 | NON-MATERIAL | RESOLVED (L4 left to the Owner by design) | §A item 9 lines 130–138: CF-H-6.r4 (`docs/17` line 91), CF-NA component 2 (92), CF-H-5.r4 component 2 (95), CF-365243 (96) each with output, gate (M2, M3, M6) and an evidence-18 record; L4 (98) not assigned, U-6 line 367. The L4 proposal is in `ag0-decision-notes-draft-01.md` (option A, lines 36–47), outside candidate r2, as the Owner decided (journal lines 3182–3183; 03:41 item 2, lines 3228–3232). New point on the CF-NA scope: S32a-14. |
| S32a-8 | NON-MATERIAL | RESOLVED (G-3 raises S32a-13) | (1) G-1 line 272, masked read of `src/loading.py`, proposed for grant at AG-0; (2) G-2, G-3 lines 273–274, the Pha 7 read grants; (3) §E lines 211–218, `-c <copy>/pytest-step32-empty.ini` and `--rootdir=<copy>/tree`, a tracked `conftest.py` or configuration seen in the name list and decided by the Owner; (4) U-3 line 364 extended to tests whose proof needs a forbidden read; (5) §E lines 221–223 and §A item 1 line 80, a temporary repository under the pytest base folder, the scorer's explicit root and `git -C <root>`. |
| S32a-9 | NON-MATERIAL | RESOLVED | OD-P3-123 in rows draft 07 line 46, item by item as OD-P3-113 (plan line 594) with `OD32-n`, item (4) adding "never changes a rule on the results of tests and gates once a result it governs is known"; §0 line 59; §S line 342; §R.1 lines 326–336; M13 line 190 and §C AG-4 line 166 (the suite on a copy of the merge commit before AG-4); plan §2 lines 25–26, §4 lines 57–60, Pha 9 line 41. |
| S32a-10 | OBSERVATION | RESOLVED | §F "Read" line 241; §F.1 common rules lines 265–266. |
| S32a-11 | OBSERVATION | RESOLVED | §0 line 51; §A item 2 lines 96–97; M2 line 179; plan Pha 1 line 33; OD32-4 line 377; decision 15 (journal line 3189). |
| S32a-12 | OBSERVATION | RESOLVED | PV5-5: §0 line 43, §A item 2 lines 91–92, item 3 line 104, M6 line 183. PV5-6: §0 line 44, §B item 2 line 146. |

## New findings

### S32a-13 — MATERIAL — rule-4 (data protection, the Holdout size) — unmasked reads of copied tests and `src/config.py` can show never-output values; the copy's content is checked by name only
- Check: 3 and 6 (on text new in r2: the `src tests` path list, G-3, L-4 as extended, §E lines 207–209, M10).
- Location: §F.2 G-3 line 274; §F.1 L-4 line 259; §E lines 202–203 and 207–209; M10 line 187; §G lines 280–283; U-3
  line 364; plan Pha 7 line 39.
- Evidence:
  - G-3 grants "the existing tests in the copy of the branch head, with their fixtures and the module-level statements
    of their import closure" for the Pha 7 proof, with no mask and no never-output list; "a test whose proof needs a
    forbidden read is not read further" stops only after the content has been shown. L-4 grants the module-level
    statements of `src/config.py` and six other modules with "Never output: the values the modules reference", a rule
    on output, not on what the implementer sees. Only G-1 (`src/loading.py`) requires a mask, self-tested and approved
    at AG-0 (line 272).
  - STEP 3.1 `OD31-20` (STEP 3.1 contract line 763): the extension of the module-level reads to `src/loading.py`,
    `src/__init__.py`, `src/pipeline/__init__.py` and `src/paths.py` came "with absolute row counts added to the
    never-output list", and "The output-control deviation of about 03:52 +07 is recorded in the journal entry of
    2026-10-23" (content of that deviation not read). Directive D9 (PHASE 3 plan line 55): no absolute Development row
    count is published where it could reveal the Holdout size.
  - `README.md` line 107–110 presents `pytest tests/ -q` as the check of the environment and the data; line 138:
    `tests/` mirrors `src/`; line 124: `src/config.py` declares every constant. So tests that check raw data, or mirror
    `src/loading.py`, and `src/config.py` may hold absolute row counts [I; UNVERIFIED, I may not read them].
  - The copy exports `tests/` whole. §E lines 208–209, "The path list keeps all but `src/loading.py` out of every copy;
    M10 checks it on each name list", and M10's "no copy holds evidence 09, the DEC-060 evidence file or the decision
    record" rest on file names; a fixture or snapshot of a never-read file under `tests/` with another name would not
    show [UNVERIFIED whether one exists]. The initial S32a-1 finding arose from the same kind of unverified premise
    (`data/raw/CHECKSUMS.txt`).
- Effect: the masked-read rule of G-1 can be bypassed through unmasked reads of other copied files that hold the same
  values; at Pha 7 every existing test is read by design (the full suite). A finding that can affect data protection,
  the Holdout included (OD-P3-107 item (4)): rule-4, classed MATERIAL.
- OD-P3-107 item (3): reported to the Owner at once. No activity it concerns can run now: the stop on S32a-1 bars every
  copy, test and AG-0. No copy exists; I read no test file, no `src/` file and no tee log. Whether item (3) applies, and
  to which activities, is for the Owner.
- Remedy proposed (options, combinable; Owner's choice):
  - (a) G-3 and L-4 read only through the mask of G-1, with absolute row counts and every value of the never-output
    list masked, self-tested before use and approved at AG-0.
  - (b) Before the first extraction, an Owner-run or Owner-authorised scan of the exported `tests/` and `src/` that
    reports only file names and match counts, never values, for never-output values and for copies of never-read
    files; its result is recorded with the name list.
  - (c) Test files that mirror `src/loading.py` or check raw data are named by the Owner at the name-list view and
    either left out of the path list or listed under U-3 before any read, so G-3 never opens them.
  - (d) §E lines 208–209 and M10 claim only what a name list can show.

### S32a-14 — NON-MATERIAL — CF-NA component 2 is mapped to two configurations only; the other PHASE 3 feature sets have no record route
- Check: 5 and 6 (§A item 9 is new in r2).
- Location: §A item 9 line 135; `docs/17` line 92; §A item 1 lines 75 and 83.
- Evidence: `docs/17` line 92 receives in STEP 3.2 "every model feature set" with the criterion "for every PHASE 3
  feature set, a recorded check that SK_ID_CURR is not a predictor". Line 135 limits the check to "every STEP 3.2 feature
  set (the one-hot and the WOE configurations of the runner)". The PHASE 3 matrix (plan §7) also runs X and A, B, C,
  whose feature sets the ablation code of STEP 3.6 builds (line 83). Nothing states how those sets get their recorded
  check.
- Why not rule-4: the column guard is a step of the shared pipeline (line 75), so every configuration that passes
  through it is guarded; the gap is the record, not the control.
- Remedy proposed: state that the column guard writes its result per configuration into each run manifest from
  STEP 3.3 on, so that every PHASE 3 feature set has its recorded check; or record, by the Owner's decision, that the X
  and A, B, C part of CF-NA component 2 passes to the STEP 3.6 contract.

### S32a-15 — OBSERVATION — consistency points
- (a) Stale references in r2: line 8, `findings-handling-table-draft-01.md` (now draft 02); line 27, protocol text draft
  03 (the PV5 re-check runs on draft 04; 03 → 04 changes only §27.2 statuses and one §28 row, so the section numbers r2
  cites hold); lines 44 and 59, rows draft 06 (OD-P3-123 read in draft 07, as the Owner directed). Line 44 already
  said "decided … with the approval of version 5 (OD-P3-122)" before the Owner decided that at 03:41 (journal lines
  3233–3234; decision 18 of 02:54, line 3194, said "at AG-0"); the two now agree.
- (b) U-6 (line 367) still says the L4 definition is unread; the AG-0 notes supersede it, by the Owner's choice. AG-0
  notes lines 45–47 offer r3 or "a status line of the approved contract under OD-P3-123" to add L4. Neither says
  whether the added text is reviewed before AG-0, which §C line 161 requires ("after the shared review and its
  re-check"); one ordinary re-check of S32-a remains under OD-P3-107 item (1).
- (c) §E line 213 fixes `--noconftest` in the command, while lines 217–218 leave a tracked `conftest.py` to the Owner.
  STEP 3.1 used the same flag (journal line 2627), and the D-70 autouse fixtures sit in modules, not in a conftest
  (STEP 3.1 contract line 412), so no protective fixture is lost [I]. The two sentences should agree.
- (d) §E lines 202–203 add "the configuration file named by the accepted proof" to the path list, but the proof is
  written on a copy already made (plan §2 lines 21–22). A configuration file therefore needs a second copy and proof;
  state it.
- (e) M11 (line 188) no longer uses the card's words "runner safety review" (plan line 146). The S32-b scope (lines
  298–301) and S32-p cover it. Traceability only.
- (f) §F "Modify" (line 244) names the status lines of this contract but not those of its plan; r1 named both.

## Checks without finding

1. **Owner decisions of 02:54 (check 2).** Decisions 8 to 15 and 17 to 20 (journal lines 3168–3197) appear in §0
   lines 43–60 as `OWNER-DECIDED` with the time, and are carried into §A, §E, §F, §D, §H, §R.1 and §V. What the
   implementer adds is marked `[PROPOSED]` or `[CHƯA CHỐT]` or sits under the `[PROPOSED]` heading of §D: the indicator
   name, the quantile method, the copy-root name and layout, the pytest flags, the import-origin test, OD-P3-123, the
   evidence names and the G-1 to G-3 grants. Nothing the Owner left open is decided by the implementer. Gap: S32a-15
   (a).
2. **Data boundary (check 3).** The path list, the never-read rule, M10, §G, the Owner's Pha 0 checks (copy root,
   name list, seal checks S-1 to S-3, §B item 9 line 155), the proofs accepted before each run, and S32-p before the
   first full suite are present (see S32a-1, S32a-3). `GIT_CEILING_DIRECTORIES=<copy root>` and `env -i` in the command
   (lines 211–212) are stricter than r1. Gaps: S32a-13 (masking of G-3 and L-4; content of `tests/`).
3. **Order (check 4).** Plan §2 lines 17–26 and §R.1 lines 326–336 fix the order in advance: re-check → the Owner's
   decisions and the lifting of the stop → protocol v5 with OD-P3-116 to OD-P3-123, T5, §17 row → AG-0 commit on `main`
   → Pha 0 → per code Pha: code → the Owner's commit → copy → proofs → acceptance → tests → Pha gate → AG-1 → Pha 7
   proof → S32-p → acceptance → full suite → AG-2 → S32-b → AG-3 → merge → M13 → AG-4. OD-P3-108 entries are committed
   in the journal before the step they affect (line 332). Amendments go on their own, before the step (line 333;
   OD-P3-123 item (3)). OD-P3-123 is committed with version 5 before AG-0 (rows draft 07 lines 30–32; §B item 2 line
   148) and applies from AG-0. Day's-sheet decisions take effect on the Owner's timed message and are committed as
   `OD32-n` rows at the next AG gate as a trail (line 331); none is an OD-P3-108 entry type.
4. **Card and `docs/17` (check 5).** Card outputs (plan line 145) → Pha and gates: normaliser, token collisions, E-1,
   D-T1 to D-T12, fitting spy, column guard → Pha 1–2, M2; WOE tests and leakage → Pha 2, M3; CW weights, sampling after
   the inner split, `sample_weight`, RF `max_samples` → Pha 2, M4; F1, inner-split early stopping, determinism → Pha 3,
   M5; runner, isolation, timing-mode logging and storage → Pha 4, M6; the five library checks → Pha 5, M7; S8 checks 1
   to 6 → Pha 6, M8; first full suite in the isolated copy → Pha 7, M9 after M12. Card gates (line 146): all tests pass
   (M2 to M9, M13); runner safety review (S32-p, M12; S32-b, M11); isolation tests (M6); a differing library behaviour
   BLOCKED (M7, §A item 4 lines 113–115). Records: evidence 18 and `docs/18` (plan §4 line 55). `docs/17` lines 91–98:
   §A item 9. Gaps: S32a-14, S32a-15 (e).
5. **Effort and tier B.** §T 4.9 days within the 4 to 5 days accepted (DS-1 j1, journal lines 3086–3088); candidate
   r2 is the second of at most three (status line 4); re-check 1 of S32-a held in a fresh session with PV5 (OD-P3-115).

## Stop (OD-P3-107 item (3))

At 04:15 +07 I recognised S32a-13 as a finding about data protection and the Holdout size. As the prompt requires, I
stopped the review there and report it to the Owner. After 04:15 +07 I made no read and ran no command except `date`
and `shasum` on the two reports. Not done because of the stop: the `diff` of plan r1 against r2 (plan r2 was read in
full instead); the DS-1 sheet draft 04 and plan r3 `plan.md` and `phase-04` (the k1 basis was checked only against the
journal's DS-1 decision 12, lines 3090–3092).

## Method, reads and deviations

- Read: the prompt; every file of both tables; the PHASE 3 plan lines 1–231, 420–434, 540–618; the journal lines
  2975–3266, line 2103 and lines 2627–2629; the STEP 3.1 contract lines 101, 194, 196, 260, 410–412, 763 and `grep -n`
  results; `docs/17` lines 55–57 and 86–99; `README.md` lines 95–151 only (no search of it); the version 1 review
  report lines 97–100, 139, 253–256 and a `grep -n`.
- Commands: `shasum -a 256`; `git log -1 --format=%H -- <file>` (as `git -C <repo> log …`); `git diff --quiet HEAD --
  <file>` on the eight repository files (in a `for` loop after `cd`); `diff -u` and `diff`, r1 against r2 of the
  contract included; `grep -n` on single named files; `sed -n`; `tail`; `wc -l`; `date`.
- Deviations: as in the PV5 report. `cut`, `echo`, `grep -c`, `grep -v` and `grep -n` on piped `diff` output, `sed -E
  -n` substitutions, and one process substitution were used to format output of allowed commands on allowed files. The
  environment's `rtk` hook proxied commands and saved one truncated `grep` output of the PHASE 3 plan to a log under
  `~/Library/Application Support/rtk/tee/`, which I did not open.
- Not read: `data/`, `artifacts/`, `.venv/`, the decision record or any copy, evidence 09, the DEC-060 evidence file,
  A.10, A.14, `src/loading.py` or any file of `src/` or `tests/`, session transcripts. No git command other than the two
  permitted forms; no `git archive`, copy, branch or test. No file changed except the two reports in
  `~/CREDIT09-local-drafts/step32-contract-r2/review/`; not mirrored to the backup repository by me.

## Open questions for the Owner

- S32a-13: does OD-P3-107 item (3) apply, and to which activities? Which remedy (a) to (d)?
- S32a-1: lift of the stop and closure stay with the Owner; the reviewer's report is "partly resolved" pending S32a-13.
- S32a-14: record route for X and A, B, C, or a hand-off to STEP 3.6.
- S32a-15 (b): whether text added for L4 at AG-0 is reviewed (re-check 2 of S32-a) before AG-0.
