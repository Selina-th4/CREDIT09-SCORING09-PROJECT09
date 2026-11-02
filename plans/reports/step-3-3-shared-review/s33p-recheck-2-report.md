# S33-p — re-check 2 of the timing-run proof P-TR, draft 09 against draft 08 (draft 01)

**Status:** draft 01, written on 2026-11-03 (`date` before the write: 03:44:55 +07) by the review session of re-check 2
of S33-c and S33-p (manual mode), turn 3, under the Owner's messages of 03:10 +07 (the prompt) and 03:35 +07 (turn 3:
P-TR draft 09). This is re-check 2 of the subject S33-p under OD-P3-107 item (1), OD-P3-135 item (3) and OD-P3-136, the
last ordinary round; S33-c was re-checked in turns 1 and 2 of this session (`s33c-recheck2-report-draft-01.md`). The
reviewer reports, classifies and marks; no finding is closed or downgraded here. No block of P-TR or of the checklist
was run, V-4 included. Not a decision.

## 1. Subject and integrity

In `/Users/tranhien/CREDIT09-local-drafts/step33-execution/`, each hashed with `shasum -a 256`, equal to the Owner's
lists of 03:10 and 03:35 +07, with the line counts given:

| File | Lines | SHA-256 |
|---|---|---|
| `ptr-timing-run-proof-draft-09.md` (under re-check) | 1048 | `85b954ca3c2cb19731b3b7c99464a410642449f0f6ee9a1d265ba85c95ff860d` |
| `ptr-timing-run-proof-draft-08.md` (accepted at 23:58 +07, not reused) | 937 | `428608eae40e47c64375effe34da0024cf0432dd944a0b36167c4147d21beeea` |
| `ptr-09-changes-and-q7-draft-01.md` (the planned changes) | 44 | `7b6f5d6ecb9b3905c9afe31582dfc984db14c257797672a0e6d1df3dc8bfb766` |
| `pha3-owner-checklist-draft-04.md` (context) | 271 | `2858dc46d281d2590cec75469b9a85535b532d6ae93751a24bc668bdbe438eae` |
| `pha3-turn-report-13.md` (context) | 133 | `8391d598ee483ad98ab91a39bf30a4bcc732cd9a5bd8a9fd250d65c264ea79c9` |
| `decision-sheet-2026-11-03-draft-10.md` (context) | 26 | `99f14e772232e2cf717515fbc612229f3cec95f80315aafc11ba68dedb068e04` |

The blocks are checked against `runner.py` (`f5d14a19…`) and `run_report.py` (`2aa35a76…`) at F-1
`3ebb4167d04bf5b73a567460520b72435edfe755`, read in turns 1 and 2 (S33-c report §9). Draft 08 and draft 09 were compared
with `diff` (exit 1, they differ; 419 lines of output in the temporary folder), read in full.

## 2. Findings already decided

Decisions: contract §V, OD33-74 to OD33-81, OD33-116, OD33-117 and OD33-127 (S33p-1 and S33p-2 closed). "Resolution
unchanged" means that no change of draft 09 undoes or weakens it. Line numbers are those of draft 09.

| ID | Decision and state | Status in re-check 2 | Evidence |
|---|---|---|---|
| S33p-1 MATERIAL, rule-4 | the full return form, Q-7 word for word, where and when the Owner answers; closed (OD33-127) | **resolution unchanged; extended** | §8.1 (lines 733-795) now writes two forms: (a) the result of `splits.load_development(root)` as `membership_form_problems` (`runner.py:425-445`) requires (a `DataFrame`, exactly `SK_ID_CURR` and `fold`, integer, no missing value, each identifier once, folds 0 to 4 each present), its source `artifacts/splits.json` under the root; (b) the rows after the join as `development_form_problems` (`:387-422`) requires, applied right after the join (`:524-526`). Q-7 (lines 735-736) equals contract §F.2 item 6 (lines 386-388) word for word. The answer: not yet given, "after reading this §8.1", on both forms, word for word in that day's sheet, L-1 not run without "yes" (lines 791-795). Row C of run 0 (test 1, the real split module) passed at 02:57 +07, before any answer (Q-F3) |
| S33p-2 MATERIAL, rule-4 | M1 in the launch blocks; closed | **resolution unchanged** | the M1 script has no hunk in the diff; L-1 line 401, L-2 line 548, L-3 line 664 call it as before |
| S33p-3 NON-MATERIAL | the S4 predictors not in configuration D; the Pha 3 read | **unchanged** | §12 C-3 (line 897) and the configuration row of §4 (line 151) unchanged; `configuration-d.json` unchanged |
| S33p-4 OBSERVATION | `git merge-base --is-ancestor <U-1> HEAD` in L-1 and L-2 | **resolution unchanged; extended** | the guard now also checks T-1 and T-2 (Q-F5): L-1 lines 402-404, L-2 lines 549-551; §6 (lines 245-247); a commit that is not an ancestor prints `STOP` and exits 2 |
| S33p-5 OBSERVATION | V-1 and V-2 at Pha 3 | **recorded at its destination; unchanged** | §12 V-1, V-2 (lines 904-905) filled at 23:34 +07; `docs/17` unchanged at T-2 (`dbdc2fda…`), its line 36 the pin of §4 |
| S33p-6 OBSERVATION | `docs/17` line 83 against E9-1 | **unchanged** | §12 V-3 (line 906) |
| S33p-7 OBSERVATION | the reading of Q-2 (OD33-80) | **unchanged** | §5 has no hunk in the diff |
| S33p-8 OBSERVATION | `git cat-file blob` in the cleaned environment for `E09_SCRIPT` | **unchanged** | `E09_SCRIPT` has no hunk in the diff |
| S33p-9 OBSERVATION | the means of M1 recorded (OD33-116) | **unchanged** | as S33p-2 |
| S33p-10 OBSERVATION | the missing-value sentence of §8.1 (OD33-117) | **unchanged** | §8.1 (b), lines 781-782 |

## 3. New findings of re-check 2

### S33p-11 — OBSERVATION; not rule-4

**§8.1 (b) states the dtypes that the code requires of the joined rows but names no source showing that the pinned
feature table, read as the runner reads it, has them; the Owner's answer to Q-7 on (b) would rest on the code's
assumption alone.**

- Where: `ptr-timing-run-proof-draft-09.md` §8.1 (b), lines 758-786; the read at `runner.py:511-514`
  (`pq.ParquetFile(handle)`, `parquet.read(columns=columns).to_pandas()`).
- Evidence: (b) now describes rows taken from the pinned feature table (line 760), no longer the return of the split
  loader. Its column bullets (lines 770-780) list the dtypes that `development_form_problems` requires: the key and the
  label integer without missing value, each numeric predictor of a numeric dtype, each string predictor of an object or
  pandas string dtype. The sources cited are the code's docstrings and functions (lines 737-739), not the table. Sources
  among the files of this review support them `[I]`: contract §V OD33-61 records the dtypes of the frozen predictor
  contract that STEP 3.1 checked ("strings are dtype "string", numerics dtype "int64" or "double""), and protocol §4
  gives the label's values; what `to_pandas` makes of those types under the pinned `pyarrow` and `pandas` (object or
  pandas string; int64 or float64) is library behaviour, not read. F-2 showed the cost of answering Q-7 on the code's
  assumption alone (the withdrawn "yes" of 22:26 +07; AD-C3-13 in sheet draft 02).
- Why OBSERVATION, not rule-4: a table of other dtypes is BLOCKED by `development_form_problems` right after the join,
  before any fold-job and with no run directory (lines 787-790; `runner.py:524-526`): the cost is a stopped launch, not
  a wrong result. No leakage, false PASS, metric, reproducibility or data-protection effect.
- Remedy (proposed): the Owner's answer to Q-7 names its basis for (b), for example OD33-61 and the intake of `docs/17`;
  or P-TR draft 10 adds that source with `[I]` for the library's conversion. The checklist plans draft 10 as draft 09
  with M-1 and V-4 filled and nothing else changed, so the second way needs the Owner's word.

### S33p-12 — OBSERVATION; not rule-4

**§12 row R-4 still names the slots `ACCEPTED_CASES` and `ACCEPTED_CASES_SHA` in L-3, which draft 09 removed from that
block.**

- Where: §12 row R-4 (line 910): "in the slots `ACCEPTED_CASES`, `ACCEPTED_CASES_SHA` and `ACCEPTANCE_PAIRS` of L-1, L-2
  and L-3".
- Evidence: L-3 (lines 615-679) now holds only `ACCEPTANCE_PAIRS` (lines 632-638), as the note after it (lines 685-687),
  §4 (line 158) and §13 (line 1009) state (Q-T6); the `timing-record` parser takes `--acceptance` pairs and no list option
  (`runner.py:1731-1741`). The change list (§2, row "§7 L-3") and §14 name the change of L-3, not of row R-4.
- Why OBSERVATION: the block and the three other places agree with the code; a reader of row R-4 alone would look for
  two slots that L-3 does not have, and could put a list into L-3 only by editing the block, which the block's own text
  does not allow. No run effect.
- Remedy (proposed): row R-4 reads "… of L-1 and L-2, and `ACCEPTANCE_PAIRS` of L-3 …" in draft 10, with the Owner's
  word (the planned draft 10 changes only M-1 and V-4); or the Owner records with the acceptance that §7 and §4 govern
  L-3.

No finding under OD-P3-107 item (3).

## 4. The checks of item F (S33-p)

1. **Draft 09 against draft 08 and the change list.** Every hunk of the `diff` is a change that the list
   `ptr-09-changes-and-q7-draft-01.md` names or that §14 states with its reason: the status; §1 (the code at F-1, the
   contract and plan at T-2, the design, the list, the proof of F-1 and its outputs, the sheets of 2026-11-03); §2 (A-1
   on the merge of the fix branch, the gate of L-1, the order); §3 (the bullet "Development inputs"); §4 (the three new
   rows, the path rule of `--split-file`, the shared feature-table pin, L-3 with pairs only, the path refusals); §6 (the
   guards of U-1, T-1 and T-2, M8 against copy 08, R-6, the M1 note at T-2 and F-1); §7 (`M5_COPY`, `T1_COMMIT`,
   `T2_COMMIT`, `FEATURE_TABLE`, `FEATURE_PIN`, two guard lines and three arguments in L-1 and L-2; L-3 per Q-T6); §8;
   §8.1; §9; §10 (Q-R1, a decision of 02:06 +07 that came after the list); §12; §13; §14. The list's constant
   `REPO_ROOT` is the existing `REPO`. No hunk in §5, the M1 script, R-1 to R-3 or §11, as §14 states. The hashes of §1
   that this session also computed are equal (the code at F-1, the contract and plan at T-2, the protocol, the design,
   the list, the proof, the sheets of 2026-11-03 drafts 02, 03, 04, 06, 08, 09 and 10; drafts 01, 05 and 07 equal to the
   values that later sheets and `pha3-turn-report-08.md` cite). The outputs in `pha3-fix-runs-copy08/` were not
   checked (outside the read list).
2. **§8.1.** (a) against `membership_form_problems` and the call at `runner.py:489`: object, the two columns and their
   dtypes, one row per identifier, folds 0 to 4 each present, the call with the root as its only argument, the check
   right after the call and before any hashing; the source sentence rests on the implementer's narrow reads of 00:15
   and 01:24 +07 (`pha3-turn-report-08.md` §1: `SPLITS_REL = Path('artifacts/splits.json')`, `read_json(path: Path)`)
   and on test 1. (b) against `development_form_problems`, `split_fold` and the join (`:523-531`): as the code requires;
   see S33p-11 for its source. Q-7 quoted word for word; the answer after reading §8.1, on both forms under A3 of
   `OD33-138` (this answers note N-1 of the S33-c report); row C of run 0 passed before any answer.
3. **§4 and the blocks against the code at F-1.** L-1 (lines 329-431) and L-2 (473-580): `--repository-root "$REPO"`,
   `--split-file "$ART/splits.json"` with `ART="$REPO/artifacts"`, so the path check of `runner.py:1401-1409` passes;
   `--feature-table "$FEATURE_TABLE"` with `FEATURE_TABLE="$REPO/data/processed/feature_table.parquet"`;
   `--pinned-feature-table-sha256 "$FEATURE_PIN"`; every required option of `_add_fit_arguments` (`:1696-1713`) given;
   for L-2 the two stage-1 options. `FEATURE_PIN` is the same value in §4, L-1 and L-2 (three lines), in the design's
   copy of the `docs/17` §Pins row and in set V-4 of the checklist (`grep -F -c`, one line each). The guard checks U-1,
   T-1 and T-2 as ancestors of `HEAD` (Q-F5), then M8 against `08-3ebb4167d04b/tree`, whose 65 files no run wrote under
   (tree checks of runs 0 to 5) and whose name list equals that of copies 05, 04 and 02; F-1 adds no file. The shared
   inputs of the two stages in §4 (lines 167-170) match `SHARED_STAGE_FIELDS` and `SHARED_STAGE_INPUTS`
   (`runner.py:180-182`): code commit, protocol, configuration, split-file pin, feature-table pin, evidence-09 file. L-3
   (lines 615-679) passes `--stage-1-manifest`, `--stage-1-manifest-sha256`, `--stage-2-manifest`, `--artifacts-root`,
   `--record-id` and `--acceptance` pairs only, exactly the options of the `timing-record` parser (`:1731-1741`; Q-T6).
   R-1 to R-3 are unchanged and the report tool's parser is unchanged (`run_report.py:426-432`;
   `--physical-memory-bytes` optional). The refusal lines quoted in §4 and §9 equal the code's messages (`:1405`,
   `:1409`, `main` at `:1751-1753`); the BLOCKED reasons of §9 (line 810) equal the code's reason words. The expected
   lines of L-1 (lines 433-435) follow the order of the block. No block would run otherwise than it states.
4. **V-4 and §12.** V-4 is open on purpose (line 907); its set in the checklist (context, not run) reads `docs/17` at
   `HEAD` from the object store and prints only equal or different for exactly one row of the form path, pin, pin,
   `EQUAL`. V-1 to V-3, E-1, U-1 and C-1 to C-3 stay valid: `docs/17`, the evidence-09 file at the base commit,
   `configuration-d.json` and `CLIPPED_PREDICTORS` (`pipeline_common.py`, `436eb40f…`) are unchanged. T-1, T-2 and F-1 are
   filled with the commits and parents that this session found (S33-c report §1). M-1 is open on purpose. Row R-4: see
   S33p-12. The statements of the changed parts are supported by the files of items A to C, apart from those that cite
   sheets drafts 05 and 07 (not in the read list: the pushes of T-1, T-2 and F-1 at 01:24 and 02:40 +07, R-6 "09 for A-1
   and 10 for the first L-1"), which this session did not verify beyond the commits themselves and
   `pha3-turn-report-11.md` (the branch on `origin` at F-1).

## 5. Notes (unclassified)

- N-1: slot M-1 asks for "the merge commit, its two parents". `main` is at T-2, the parent of F-1, so a plain merge of
  the fix branch would fast-forward and make no merge commit; the merge set, which the checklist leaves to a later turn
  (§9: "it names the parents (`main` at T-2 and F-1)"), needs a merge that keeps two parents if the slot is to be filled
  as written `[I]`. Block A-1 works either way.
- N-2: the checklist §3 says the feature-table path stands in the §Pins row and in two rows of other tables of `docs/17`;
  this matches the three lines (35, 253 and 257) that this session found by `grep -F -n -o` in turn 1 without reading
  them. V-4 matches the whole row form, so a row of another table cannot pass it.
- N-3: L-3 checks M1 and M8 but not the three ancestor commits, as in draft 08 (S33p-4 named L-1 and L-2).
- N-4: the here-document of A-1 keeps the name `M8AG1` from AG-1; cosmetic.
- N-5: `pha3-turn-report-13.md` was hashed and not read; nothing in this report rests on it.

## 6. Verdict

**PASS WITH CONDITIONS.** S33p-1 to S33p-10: no resolution undone or weakened (S33p-1 and S33p-4 extended). New: S33p-11
and S33p-12, OBSERVATION, not rule-4. No MATERIAL or rule-4 finding of S33-p open. Conditions for the acceptance of
P-TR: slots M-1 and V-4 filled as §12 states, with no other change unless the Owner orders one; the Owner's answer to
Q-7 on both forms of §8.1, with its basis for (b) named (S33p-11); row R-4 corrected or read as §7 states (S33p-12).
This was re-check 2, the last ordinary round of S33-p.

## 7. Deviations of this session in this turn

- In command 40 the line that reported each `grep -F -c` printed, as "exit", the exit status of the `basename` in the
  same line, not that of `grep`; each count was 1 or more, so each `grep` ended with exit 0, as stated. No effect.

## 8. Files read or hashed, with the SHA-256 computed by this session

| File | SHA-256 | Use |
|---|---|---|
| `ptr-timing-run-proof-draft-09.md` | `85b954ca3c2cb19731b3b7c99464a410642449f0f6ee9a1d265ba85c95ff860d` | `diff`; lines 140-174, 296-795, 891-915; grep |
| `ptr-timing-run-proof-draft-08.md` | `428608eae40e47c64375effe34da0024cf0432dd944a0b36167c4147d21beeea` | `diff` |
| `ptr-09-changes-and-q7-draft-01.md` | `7b6f5d6ecb9b3905c9afe31582dfc984db14c257797672a0e6d1df3dc8bfb766` | read in full |
| `pha3-owner-checklist-draft-04.md` | `2858dc46d281d2590cec75469b9a85535b532d6ae93751a24bc668bdbe438eae` | lines 58-97, 262-271; grep |
| `pha3-turn-report-13.md` | `8391d598ee483ad98ab91a39bf30a4bcc732cd9a5bd8a9fd250d65c264ea79c9` | hashed |
| `decision-sheet-2026-11-03-draft-10.md` | `99f14e772232e2cf717515fbc612229f3cec95f80315aafc11ba68dedb068e04` | read in full |
| `src/models/runner.py` (F-1) | `f5d14a196660e8c273b630cc68061f7fd6113fd85ce51ba8d910009428d8c298` | as in the S33-c report |
| `src/models/run_report.py` (F-1) | `2aa35a760fa6faffd4106d826456ce3dae3e74e6e0abfbd8fe63a55571d91320` | diff; grep (parser) |
| `src/models/pipeline_common.py` (F-1) | `436eb40f9ec7fa6c8e8af449bdbcd825b586fd31a19d3e36d8152c5a2ab4f35f` | hashed |
| `execution-contract-step-3-3.md` (`main`, T-2) | `c4d94d4a4c4d366ae36147e0814fe3f88fbbd8bc8f65caf7ddb1cee2b14940ca` | read in full (turn 1) |
| `execution-plan-phase-3.md` (`main`) | `a629c6c7fae8c7ec58401fb37330b810e2378a3c87efa492839971eb177ed8e2` | §3, §11, §16 rows, §17 (turn 1) |
| `protocol-phase-3.md` (`main`, version 7) | `4acfea8c7899504530079f012d907eb9e610fd01125c8158a2db9cfa96db99d6` | §4, §5, §17, §19, §21, §22, UD-71 (turn 1) |
| `docs/17-phase-3-intake.md` (`main`) | `dbdc2fda23aedc3bf0cf985bdfa91299b614d4d9fd04bcb1cb5efe8a7c7b8bc8` | hashed whole; line 36 only |
| `s33p-initial-review-report.md` (`main`) | `94e52198a837e1ca7740f2b1b2c99b5b358a89815e12d533f992c1ed07fb0551` | hashed |
| `s33p-recheck-1-report.md` (`main`) | `deac5a077f5539abfb7a4022b407deeb447492cae33678b875e57fad99528f6f` | lines 1-75 |
| `f2-feature-rows-read-path-design-draft-01.md` | `1fffbfa88d92646ef7c2a1023df10e908dd2ca697f6d7789d44e569c30fb266e` | read in full (turn 1); grep |
| `pha3-turn-report-08.md` | `d930000c3e7033e7cebb0dcc3e66b26b4982e1690f0b3b3bee0f333d2fa1de13` | read in full (turn 1) |
| `pha3-turn-report-11.md` | `afcc0cee683ccf0774d8ae943ef358f00a4a020138318b2791e9104e27044a9f` | read in full (turn 1) |
| `pha3-turn-report-12.md` | `83aaa5efe4796dc899380bea80658689e7ac4e6e385c443964bd25ab26528715` | read in full (turn 2) |
| `decision-sheet-2026-11-03-draft-02.md`, `-03`, `-04`, `-06`, `-08`, `-09` | `7ed8a9e0e22e396013f6548b450264daa89cffa43ebe3cae3f2672541aa3636a`, `cd76a613aec8913bb951f5ddcd690edf8710b12d11035cf85e955d05455b600e`, `cd46b31ddd680475bbf4164215b5dd3ab6c359aed952cef15a1666e08cf09850`, `ddf8b40f5fd1cb18ef2eb8ad2fe8bb7554ada6551f3042b95d47548ae12b5c07`, `353465625264035c3fdaa845f343eea3616c3ad29effcc7fa3aaa4b9e2d189d5`, `825904a8477b16f8bbdb6dd29bb4978bac572f3af1e21ed944704823f3bf0f15` | read in full (turns 1 and 2) |
