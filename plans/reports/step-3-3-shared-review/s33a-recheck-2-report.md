# Re-check 2 of S33-a: STEP 3.3 contract, plan and rows drafts 08 (report draft 01)

**Status:** reviewer's report, no authority; written in a fresh session on 2026-11-01, `date` before the write:
02:08:56 +07. Subject S33-a under OD-P3-107 item (1): this is its second and last ordinary targeted re-check, of the
STEP 3.3 execution contract draft 08, its plan draft 08 and the PHASE 3 rows draft 08 (OD-P3-133 to OD-P3-136 and the
UD-71 frame), against the report of re-check 1 (draft 01) and the Owner's decisions C33-Q43 to C33-Q49 (sheet C33
draft 11). The reviewer reviews only: nothing was edited, staged, committed, pushed, merged or switched; no test,
repository code, draft-folder code or library was run; no network access. New findings take the IDs S33a-28 onward;
the classes and rule-4 marks are the reviewer's.

## 1. Verdict and summary

**Verdict: PASS WITH CONDITIONS.** S33a-1 and S33a-21 are RESOLVED: the identifier hash is now computed by a new
`hashlib`-only function under the definition the Owner confirmed, which this re-check finds word for word in contract
§A item 1.9 and §F.4 and consistent with the five functions of the sealing step at `main`; the stop now covers PHASE 3
plan §11 item 2. S33a-22 to S33a-27 are RESOLVED. No MATERIAL or rule-4 finding is open from this re-check. New: one
NON-MATERIAL finding (S33a-29) and three OBSERVATIONS (S33a-28, S33a-30, S33a-31). Conditions: the Owner closes the
findings reported resolved (OD-P3-107 item (4)); S33a-29 is recorded with its destination under OD-P3-107 item (7)
before AG-0, the reviewer proposing that it be fixed in the contract before AG-0, since it touches the write scope
of §F.

| ID | Status or class | Rule-4 | Short statement |
|---|---|---|---|
| S33a-1 | RESOLVED | yes (reviewer) | read path, check location, reference, the comparison hash and the command's outputs all settled |
| S33a-21 | RESOLVED | yes (reviewer) | definition quoted word for word and consistent with the sealing step; new `hashlib`-only function; stop as wide as plan §11 item 2 |
| S33a-22 | RESOLVED | no | one command, exactly two outputs, run by the Owner only; where the value may and may not be written |
| S33a-23 | RESOLVED | no | directory, file name, `run_kind` (`[PROPOSED]`), one-entry rule, source rule and tests fixed; readable by the committed scorer |
| S33a-24 | RESOLVED | no | AG-0 excepts D10 and D11; U-6 and the note under §U say so |
| S33a-25 | RESOLVED | no | sort step and the expected outcome of each test stated |
| S33a-26 | RESOLVED | no | exactly two hours belongs to "2 to below 4 hours" |
| S33a-27 | RESOLVED | no | each of the four statements now supported by items B and C |
| S33a-28 | OBSERVATION | no | the tests of §A item 1.9 do not tell a numeric sort from a sort of the decimal strings |
| S33a-29 | NON-MATERIAL | no | the timing record's directory is outside §F "Run outputs" and the `run_id` forms of §0, and shares the timing-run prefix |
| S33a-30 | OBSERVATION | no | the two facts the source rule needs are not listed among the launcher's inputs with their sources |
| S33a-31 | OBSERVATION | no | the rule on where the pinned value is written has no test in the report tool or the timing-record writer |

## 2. Checks before the re-check

- First command, run alone: `wc -l` of the PHASE 3 plan and the protocol: 648, 1586, last line `total` (no `Σ`); exit 0.
- SHA-256 of the twenty files of items A and B, and of the ten files of item C, these by `git show main:<exact file>`
  in one `python3 -I` command: each equal to the prompt's value, 0 mismatches (exit 0, as stated before it).
  `git log -1 --format=%H main -- <file>`: protocol `6e5fa7a32150ba819b8302dd40dc597fcf29194d`; PHASE 3 plan
  `69a456ae8d389c6f65a41fde62747d27e3b0d506`; STEP 3.2 contract `4763078ed04a25cf9b591a12f391168cc739452a`; `docs/18`
  `7d04ff9083311658d04c11c0033bc876b2414519`; S32-b report `ed288a1dc978848d1bde3dae26e10bf1a93cc57c`;
  `fold_procedure.py` `1dd8c139d1dac07c36a48c3d3a310d075c79399f`; `runner.py` `5c4db9df3e0c44b66063609ec0b637d2691ed652`;
  `scorer.py` and `artifacts.py` `011030dee8788c9e2eab2e153872b3ec49bd4f86`; `pipeline_onehot.py`
  `1cc56c555b111a4a642c1573aaed8186042fcf2d`.
- The five functions of the definition: one `python3 -I` command ran `git show main:` of `src/pipeline/splits.py` and
  `src/pipeline/evidence.py` as subprocesses, parsed the text in memory with `ast`, printed only the five functions with
  every digit replaced by `#`, withheld every line holding the sealed split's name together with a digit, wrote no
  copy and computed no SHA-256 (exit 0, as stated). Found: `_ids_text` yes (one definition, 0 lines withheld);
  `membership_hashes` yes (one, 1 withheld); `make_split` yes (one, 0 withheld); `stored_hashes` yes (one, 1 withheld);
  `sha256_bytes` yes (one, 0 withheld). No `git log` was run for these two files.
- The evidence files were not read. No other part of `src/pipeline/` was printed, searched or read.

## 3. Method and limits

Read in full: the three drafts 08; the re-check 1 report; decision sheet C33 draft 11. Diffs of drafts 07 against drafts
08, made with `difflib` in the session's temporary folder and read in full (the lines of drafts 07 not in a hunk are
those of drafts 08). Read in part: sheet C33 draft 07 lines 50 to 65 (A.4); sheet C33 draft 01 lines 30 and 53, draft 09
lines 25 and 29, draft 10 line 20 (found by `grep -F`); `execution-plan-phase-3-v7-commit-1-draft-01.md`: its §16
headings, the numbers and lines of its OD-P3 rows and the starts of lines 623 to 635 (`python3 -I`). At `main`: the
PHASE 3 plan §4 line 102, §11 (298 to 319), rows OD-P3-12 (438), OD-P3-89 (542), OD-P3-107 (583) and the line numbers of
OD-P3-114, -115, -123, -131, -132; the protocol §21.1 to §21.4 (1201 to 1236), §21.7 to §23 (1315 to 1354), §25 UD-71
(1375); `runner.py` the import and function list, lines 1 to 14, 120 to 131, 190 to 307; `scorer.py` the function list,
lines 200 to 289, 288 to 429, 495 to 553; `artifacts.py` the import and function list, lines 76 to 111. Hashed and not
read: the S33-a report, sheets C33 drafts 02, 04, 05, 08, `decision-sheet-2026-10-29-v7-draft-08.md`, the Pha table,
the STEP 3.2 contract, `docs/18`, the S32-b report, `fold_procedure.py`, `pipeline_onehot.py`.

## 4. Status of S33a-1 and S33a-21 to S33a-27

Lines are those of drafts 08 (contract unless named).

| ID | Status | Evidence |
|---|---|---|
| S33a-1 | RESOLVED | Read path and check location as re-check 1 found them, unchanged: §0 61; §A 1.7 118-122; §F 341-342; §F.4 419-420; §G 430-432; rows 37; plan 47; against `runner.py` 280-284 (`splits` imported inside `load_development_rows`, one call) and 126-129 (the child imports `src.models.runner`). The two parts left open at re-check 1 are closed: the comparison hash is computed by a new function on the identifiers that the one call returned, with `hashlib` only and no further import of `src/pipeline/` (§A 1.9 133-137; S33a-21 below), so obtaining it reads nothing outside the registered path; the pinned value is obtained by the Owner's one command with exactly two outputs (S33a-22). The S33-a remedy's condition is now met for both the pinned value and the comparison hash |
| S33a-21 | RESOLVED | §5 below, items (a) to (f): the definition is word for word that of C33-Q43; it gives the bytes the sealing step hashed; the new function, its tests and the unused `identifiers_sha256` as decided; the stop covers plan §11 item 2 and M2 holds with it; children import nothing of `src/pipeline/`; the first comparison at the launch of Pha 4 BLOCKED on "different"; the UD-71 frame matches. Every other part of C33-Q29 (a) (sheet C33 draft 10 line 20) is kept: the pin's file, key and order, the equal value of evidence 14, the change from a set comparison to a hash comparison, the launcher input with its three source items, no part of a run opening evidence 09 (§A 2.6 173-183; §F.4 421) |
| S33a-22 | RESOLVED | §A 2.6 176-183; never-read list 347-349; §Q 480-482; §F.4 421; rows 37; plan 47. One command printing exactly the key's value and the file's SHA-256 at the base commit; run by the Owner in the Owner's terminal, never in an implementer session (draft 07's "or, as the Owner directs, by the advisory session" dropped: tighter); the launch command takes the value through a shell variable it assigns from that command before the launcher process starts, so the command set holds no value; the value written only into the launch command and the run manifest, never into the drafts folder, the STEP 3.3 records, evidence 19 or `docs/19`, which name only its source and the file's SHA-256; the exception and the §Q stop worded to the two outputs; §Q also stops on the value written elsewhere. OD-P3-89 (plan 542) bars the implementer from evidence 09 sources outside the allow-list: consistent, the command is the Owner's. Protocol §21.4 (1227-1228) lists "the pinned Development inputs" in the run manifest, and §22 (1329-1331) lets a manifest enter committed evidence only by its SHA-256 or in published forms: consistent with the two permitted places. No part of a run opens evidence 09 (§A 2.6 182-183; §F.4 421; rows 37). Residual: S33a-31 |
| S33a-23 | RESOLVED | §A 2.6 187-200; §0 74; plan 45; remedy verbatim (C33-Q45). Against `scorer.py` at `main`: `main` reads `<--timing-run-directory>/MANIFEST_NAME` and needs a JSON object (500-502, 527, 531): the proposed file name is that name; the scorer uses the timing manifest only through `timing_evidence_complete` (401-402) and `_hashes` in `compare_u_hashes` (295) and never reads its `run_kind`, so `timing_record` passes; `_scoring_manifests` (506-513) keeps only manifests whose `run_kind` is the U scoring kind, so a distinct kind keeps the record out of the scoring set wherever it lies. One-entry rule: `_entries_by_job` groups by job kind, model and fold (243-248); `timing_evidence_complete` needs exactly one completed entry with its timing record for each U and pilot job of folds 1 to 4 and exactly one hashed entry for each U job of folds 0 to 4 (251-273); `_hashes` keeps a job only with one entry (283); the 25 U and 20 pilot entries meet it, and "no other entry" is stricter than the scorer (fail-safe). `_has_timing_record` (221-228) needs `total_seconds` and `child.stages.preprocessing_fit` as floats, carried by "the statuses and timing records of the 40 stage-2 jobs". Source rule as the remedy; tests: a halted manifest, a storage violation, a stage-1 manifest other than the one G-a names, a job given twice, each refused, and a complete record accepted by the committed `timing_evidence_complete`. Directory, file name and `run_kind` labelled `[PROPOSED]` (190-191), as sheet C33 draft 11 A.5 says. New: S33a-29, S33a-30 |
| S33a-24 | RESOLVED | AG-0 263 "except the OD32-38 wording (C33-Q42 (a)) and D10 and D11, which are not commitments of this contract (C33-Q46; S33a-24)"; §0 83; U-6 565; note under §U 574-575; plan §7 108-110 |
| S33a-25 | RESOLVED | §A 1.9 133-142: the duplicate check first, then the ascending sort, then `f"{int(i)}"` with one line feed each, UTF-8, SHA-256; each of the five tests with its expected outcome ("equal", "different", BLOCKED before hashing, the exact bytes and digest, the same digest for `int64` and `int`); §F.4 420. New: S33a-28 |
| S33a-26 | RESOLVED | §F.3 404-405: "64 minutes to below two hours"; "2 to below 4 hours, exactly two hours included"; the fold-job row keeps "the timeout reached"; title 400 adds C33-Q48; as sheet C33 draft 11 line 29 |
| S33a-27 | RESOLVED | (i) The plan file of the version 7 commit 1 is in item B (SHA-256 matched): §16.11 heading at its line 623, OD-P3-131 at 627, OD-P3-132 at 628, then §17 at 630; 132 OD-P3 rows, none above OD-P3-132 (`python3 -I`): supports contract §S 526-528 and rows 9-12. (ii) Contract 528 cites sheet C33 draft 07 A.4 only; A.4 (lines 53-62) gives the plan at `main` (`d48475a9…`) and "The highest OD-P3 number is 132". (iii) Rows 15-17: OD-P3-114 at line 600, OD-P3-115 at 601, OD-P3-123 at 609 of the plan at `main` (`python3 -I` on the session's copy); the plan's last commit `69a456ae…` (§2). (iv) §F.4 426: sheet C33 draft 01 line 30, C33-Q8 (a), includes "no load-only run"; the stop before the first fold-job is cited to C33-Q28 (A), sheet C33 draft 09 line 29 ("the identifier check runs there, before any fold-job"), from which the stop follows with "a mismatch BLOCKED" `[I]`; as sheet C33 draft 11 A.5 explains |

## 5. S33a-21 in detail (item F.1)

**(a) Word for word.** One `python3 -I` command took every quotation from `"The reference is the SHA-256` to
`every digit masked)."` in sheet C33 draft 11 (one, line 24) and in contract draft 08 (two, lines 132 and 421): both
contract quotations equal the sheet's character for character. The plan and the rows hold no quotation; the UD-71 frame
refers to "the definition of the STEP 3.3 contract §A item 1.9 and §F.4" (rows 37).

**(b) The definition against the five functions** (`main`, digit-masked; one line withheld in `membership_hashes`, after
its two printed entries `"development_ids"` and `"fold_assignment"`, and one in `stored_hashes`, the body of the branch
that tests its second stored path; neither is on the Development path `[I]`):
- `_ids_text(ids)` returns `"".join(f"{int(i)}\n" for i in ids).encode("utf-#")`: one base-10 integer and one line feed
  per identifier, the last included, nothing else; the masked codec name has one digit, consistent with UTF-8, and for
  digits and line feeds the bytes are plain ASCII.
- `membership_hashes(split)` sets `"development_ids"` to `ev.sha###_bytes(_ids_text(split["development"]))`.
- `sha256_bytes(data)` of `evidence.py` returns `hashlib.sha###(data).hexdigest()`: lowercase hexadecimal, 64
  characters for SHA-256.
- `make_split(frame)` sorts the frame by `ID` with a stable sort, takes the identifiers as an integer array, sorts the
  Development positions (`np.sort(dev_pos)`) and returns `"development": ids[dev_pos]`: the Development identifiers in
  ascending order of `ID`.
- `stored_hashes(root)` applies `_ids_text` to the stored `["development"]["ids"]` of the split file and hashes the
  result with `ev.sha###_bytes`.

So, for a Development set without duplicates, sorting ascending and writing each identifier under the rule of
`_ids_text` gives the bytes the sealing step hashed: the definition holds. That `ID` is `SK_ID_CURR` and `ev` the
evidence module are module-level names the five functions do not show; evidence 09 `params.ordering`
"SK_ID_CURR ascending" (re-check 1 §2) supports the first `[I]`. With unique identifiers in a fixed order, equality with
the pin is set equality up to a SHA-256 collision, which is what protocol §25 UD-71 (line 1375) asks of the runner test.
`development_form_problems` blocks a key column that is not an integer dtype without missing values (`runner.py`
252-253) before the identifier check (286-288), so `int(i)` never truncates a non-integer value.

**(c) The new function.** §A 1.9 133-142: `hashlib` only; in the path only the parent process runs; nothing of
`src/pipeline/` beyond the existing call of `splits.load_development`; the duplicate check first (BLOCKED before any
hashing); the ascending sort before hashing; the five tests with their outcomes. `identifiers_sha256` (`artifacts.py`
99-104) hashes "8-byte little-endian integers sorted ascending, repeats kept": another definition, not used, as §A 1.9
says. Plan Pha 1 (45) and risks (100-103) match.

**(d) The stop, M2 and the children.** §A 1.9 142-144, §Q 483-484 and plan 100-103 against plan §11 item 2 (304-306:
"the runner calls `splits.load_development` only and never a seal function of the same module; a static scan of new
code for the seal markers and for any other loader call"): the stop is now any import of `src/pipeline/` by new code of
Pha 1, or any report of the scan, which covers a seal function of `splits` and every other module of `src/pipeline/`.
§F.4 Read path (419) keeps "never a seal function of that module". M2 (284) is unchanged ("`access_scan` … reports no
violation; the runner calls only `splits.load_development`"); with a `hashlib`-only function no call contradicts it, so
re-check 1's point on M2 no longer applies. Children: `CHILD_ENTRY` (`runner.py` 126-129) imports `src.models.runner`,
whose module-level imports (15-42) are the standard library, numpy, pandas, scikit-learn and `src.models` modules;
`splits` is imported only inside `load_development_rows` (280-281). A `hashlib`-only function brings nothing of
`src/pipeline/` into a child wherever it sits: re-check 1's evidence (c) is answered by construction.

**(e) The first real comparison.** §A 1.9 144-145; §F.4 420; plan Pha 4 (48) and risks (102-103); §Q 475 ("an
identifier-check mismatch"); M10 (292): a halted stage 1 is BLOCKED and goes to the Owner. No load-only run is made
(426) and Q-7 is answered at Pha 3 (plan 47), before the first real call at the launch of Pha 4: consistent.

**(f) The UD-71 frame** (rows 37): the placeholder of draft 07 is removed; the duplicate check before any hashing; the
identifiers sorted ascending, base-10 with one line feed each, UTF-8, by reference to §A 1.9 and §F.4; `hashlib` only,
nothing of `src/pipeline` beyond `splits.load_development`; the pinned value and its file's SHA-256 by the Owner's one
command, the value written only into the launch command and the run manifest; sources C33-Q43 and C33-Q44 with S33a-21
and S33a-22 added. It matches §A 1.9, §A 2.6 and §F.4; it summarises the definition without "the last one included"
and "64 lowercase hexadecimal", by reference to the contract: no conflict.

## 6. New findings

### S33a-28 — OBSERVATION: the tests of §A item 1.9 do not pin a numeric sort

- **Where:** contract §A item 1.9 (lines 134-142); plan Pha 1 (45).
- **Evidence:** the function "sorts the identifiers ascending, writes each as `f"{int(i)}"`" (134-135): a numeric sort.
  None of the five tests tells it from a sort of the decimal strings: the known-answer input `[3, 1, 2]` has one digit
  per identifier, and "another order gives equal", "one changed gives different" and the dtype test pass under either.
  The two sorts differ only when identifiers of different digit counts occur; the bytes then differ from the pin and
  the check gives "different", BLOCKED at the launch of Pha 4: fail-safe, no false "equal" `[I]`.
- **Remedy:** one more known-answer test with identifiers of different digit counts, for example `[10, 9, 100]` gives
  exactly `b"9\n10\n100\n"` and its digest.

### S33a-29 — NON-MATERIAL: the directory of the timing record against the write scope and the `run_id` forms

- **Where:** contract §A item 2.6 (189-191); §F "Run outputs" (334); §0 (78); U-7 (566); plan Pha 1 (45).
- **Evidence:** the record lies in `artifacts/phase3/step-3-3/step33-timing-record/` `[PROPOSED]`. §F "Run outputs"
  names only `artifacts/phase3/step-3-3/<run_id>/` (OD-P3-12; protocol §21.1), and §0 decides two `run_id` forms only,
  `step33-timing-<nn>` and `step33-uscoring-<nn>` (C33-Q18 (a)); protocol §21.1 (1207) and plan §4 (102) place run
  artifacts under `<run_id>/`; U-7 keeps "run records" for `<run_id>/` only. The record directory is neither a decided
  form nor listed in §F, so approving §A 2.6 at AG-0 leaves §F and §0 without a path the launcher writes. Its name also
  begins with `step33-timing-`, the prefix of the timing-run form: a selection of timing runs by name prefix would take
  the record, whose entries are copied from the runs, as one more timing run, for example in the report after stage 2
  or the budget proposal "from all 55 fold-jobs" `[I]`. The storage check after each fold-job covers the run's own
  directory (§A 1.4; `storage_violations(run_directory_path, …)`, `artifacts.py` 290), not a sibling directory written
  after the last fold-job; plan §11 item 6 forbids prediction files "within the paths the runner creates or controls"
  (317-318), and the drafts give no check of the record directory against it. No control is relaxed: the write is the
  launcher's, in the Owner's run, untracked, and the scorer reads only the fields of S33a-23.
- **Remedy:** list the record directory in §F "Run outputs" and in §0 (as a third directory form or as the record's
  `run_id`), named outside the prefixes of the two `run_id` forms; have the report tool select runs by `run_kind`, not
  by name; state that the record directory holds only the record file and the record only the fields the scorer reads
  plus each entry's source-manifest SHA-256, with a test.

### S33a-30 — OBSERVATION: the inputs of the source rule

- **Where:** contract §A item 2.6 (173-187, 195-197).
- **Evidence:** §A 2.6 names each launcher input with its source (split file, pinned hash, evidence-16 pin, tolerance,
  accepted-case list, `cross_version_change`). The source rule needs two facts the manifests do not hold: which stage-1
  manifest the G-a decision names, and that a relaunched stage has its committed `OD33-n` acceptance row. Neither is
  listed as an input with its source (for example the SHA-256 of the stage-1 manifest from the G-a decision line; the
  commit and row of each acceptance). The test "a stage-1 manifest other than the one G-a names" presupposes the first.
- **Remedy:** add both to the inputs of §A 2.6 with their sources, the launcher refusing when either is missing.

### S33a-31 — OBSERVATION: the rule on where the pinned value is written has no test in the new code that could write it

- **Where:** contract §A item 2.5 (165-170); §A item 2.6 (181-182, 187-200); §Q (481-482).
- **Evidence:** the pinned value may be written only into the launch command and the run manifest; §Q stops on any
  other place. Two pieces of new code read a run manifest that holds it (protocol §21.4 lists the pinned Development
  inputs in the manifest) and write elsewhere: the report tool, into the STEP 3.3 records folder, and the timing-record
  writer, into a file that bears the manifest name but is not "the run manifest". The report tool's tests name "absolute
  time, memory value, row count, key hash or AUC" (§A 2.5); whether "key hash" covers the pinned identifier hash is not
  stated; the record's tests (§A 2.6) do not name it. The §Q stop stays; the gap is in test coverage only; the value is
  a SHA-256 that shows no identifier or count `[I]`.
- **Remedy:** a test of the report tool and one of the timing-record writer that the pinned value of a synthetic
  manifest appears in neither output.

## 7. Outcome by item of F

| F | Outcome |
|---|---|
| 1 | S33a-1 and S33a-21 RESOLVED (§4, §5 (a) to (f)); new S33a-28 |
| 2 | S33a-22 RESOLVED (§4); new S33a-31 |
| 3 | S33a-23 RESOLVED against `main`, `timing_evidence_complete`, `_hashes`, `_has_timing_record`, `_scoring_manifests` (§4); new S33a-29, S33a-30 |
| 4 | S33a-24 RESOLVED: AG-0 263, §0 83, U-6 565 |
| 5 | S33a-25 RESOLVED (§A 1.9 133-142); S33a-26 RESOLVED (§F.3 404-405) |
| 6 | S33a-27 RESOLVED, points (i) to (iv) (§4) |
| 7 | Diff 07 to 08: contract 25 hunks (+84, −51), plan 6 (+20, −16), rows 4 (+8, −7). Each change traces to C33-Q43 to C33-Q49 or to status lines. Changes that widen or loosen, each by the Owner's decision: the one command prints two things instead of one, the file's SHA-256 added (C33-Q44); "not rewritten" replaced by a reimplementation under a confirmed definition (C33-Q43); AG-0 no longer waits for D10 and D11 (C33-Q46); exactly two hours moved to the upper band, published forms unchanged (C33-Q48). Tightened: the command run by the Owner only; the import stop widened to all of `src/pipeline/` and the scan; a stop on the pinned value written elsewhere; the duplicate check ordered before hashing; the known-answer and dtype tests; the record's one-entry and source rules. Removed: the stop "the hashing function … found in `splits` beside the seal functions", covered by the wider stop. No new MATERIAL or rule-4 finding; no control on data protection, leakage or stop conditions relaxed beyond the Owner's decisions listed; none of S33a-2 to S33a-20 reopened (the lines they rest on are unchanged, or changed only as C33-Q43 to C33-Q49 say) |
| 8 | U-11 holds AG-0 (570, 574); U-15 (571), D10 and D11 (§0 83; U-6 565; note 574-575; AG-0 263) listed, not holding AG-0. `PENDING` occurs in §0 only for the OD32-38 wording (76) and D10 and D11 (83); `[CHƯA CHỐT]` only in the labels (27) and the U-6 heading (565); nothing else in §0 is PENDING |
| 9 | Rows draft 08: hunks only in the title, the status lines, the models line and the UD-71 frame; OD-P3-133 to OD-P3-136 (22-25) unchanged from draft 07. The frame against §A 1.9, §A 2.6 and §F.4: §5 (f) |
| 10 | No `[V7]` reference is added or changed in drafts 08: the references on edited lines (plan Pha 1, 3 and 4; contract §0 row "Band edges", unedited) are those of draft 07, which re-check 1 checked. The new text rests on protocol §21.4, §22 and §25 UD-71 without a tag, and each supports it (§4 S33a-22; §5 (b)) |
| 11 | Every statement checked holds against items B and C; the two module-level names of §5 (b) (`ID` as `SK_ID_CURR`, `ev` as the evidence module) are inferences inside the Owner-confirmed definition, not findings |

## 8. Verdict

**PASS WITH CONDITIONS.** S33a-1 and S33a-21, both marked rule-4, are reported RESOLVED, with S33a-22 to S33a-27, for
the Owner to close under OD-P3-107 item (4). No MATERIAL or rule-4 finding is open from this re-check. S33a-29 is
NON-MATERIAL: under item (7) it is recorded in a confirmed record with its destination; the reviewer proposes that it be
fixed in the contract before AG-0. S33a-28, S33a-30 and S33a-31 are OBSERVATIONS, recorded in this report only. This was
the last ordinary re-check of S33-a under item (1). The reviewer closes, resolves or downgrades nothing.

## 9. Process notes

- The harness placed the session-start hook preview and the memory index in the context before the prompt; the
  reviewer opened no memory file and no hook output file and used neither. The session's first turn, before the prompt,
  renamed the session at the Owner's request and ran no command. No harness note on an "auto mode" was seen.
- Exit statuses: stated before the commands for the item A to C hash checks, the item C copies, the diffs, the five
  functions, the definition comparison, the `grep -F` of `artifacts.py` and `runner.py`, and the final `PENDING`
  search. Twelve other read-only commands (one `wc -l` of the drafts, `grep -F` and `python3 -I` listings on the drafts
  and on the session's copies, and the `date` with the free-path check) were run without an explicit statement before
  them; each ended with exit 0. Reported for the Owner's judgement.
- Searches only with `grep -F` (without a repetition bound) and `python3 -I`. No figure of the data was typed or
  printed.
- Working files, all in the session's temporary folder: the ten item C copies (no copy of `src/pipeline/` or of an
  evidence file), three diffs and four small scripts. Outside it, only this report, written once to a path checked free
  first.

## 10. SHA-256 of every file read or hashed under items A to C

| Item | File | SHA-256 |
|---|---|---|
| A | `execution-contract-step-3-3-draft-08.md` | `e0bff673a3de2da8cd647770da0676e9b2215bbb3db59d82a255af88d226130c` |
| A | `execution-plan-step-3-3-draft-08.md` | `a14b98e956b3c0ad0bad9b814d6e5b0a3d20cd841e3ded3bbb924bf2a64543b4` |
| A | `execution-plan-phase-3-step33-rows-draft-08.md` | `9270fefb7301279501cf4424c404cc3a7306e7663f10b9dcf2b2bc2a286dc2a5` |
| B | `s33a-recheck-1-report-draft-01.md` | `17476bdffe08168a4182fbeec1bf0e008353c7ba051c7f5beaab62a4419b0326` |
| B | `s33a-review-report-draft-01.md` (hashed) | `0bda927ec472b4b7e964077795851277af1506545975d9fe70d93c062e173347` |
| B | `execution-contract-step-3-3-draft-07.md` (diffed) | `1869863ee102942dc3161f434f9989e8851e9f80f68bf43ba5dbcc1169ab1823` |
| B | `execution-plan-step-3-3-draft-07.md` (diffed) | `74708188c012800f4f299b2065fa129d622823caf5df827b8bb630bf9bc2ebd1` |
| B | `execution-plan-phase-3-step33-rows-draft-07.md` (diffed) | `663794ef2caca2c3f0f5ef2a8656c95b581827c12aaaa57044ccd9ce18c38e26` |
| B | `decision-sheet-step33-contract-2026-10-31-draft-02.md` (hashed) | `406b614120d8e23c25ee7b9f4678a7cbfebd31841ff55da61126302a98a5ad9c` |
| B | `decision-sheet-step33-contract-2026-10-31-draft-04.md` (hashed) | `78c45427f136c9194158e547f0b5311df8b931def37745a9008cb77b687b67b8` |
| B | `decision-sheet-step33-contract-2026-10-31-draft-05.md` (hashed) | `4a28c16031d95d1d9f2871851006358e4835fd1c29a60c0c5eb039bd0faa0ac0` |
| B | `decision-sheet-step33-contract-2026-10-31-draft-07.md` (lines 50-65) | `30c8fd63919db57f5cfa93c65b318e4571a5927d78f4a2a58bfc159620fb7157` |
| B | `decision-sheet-step33-contract-2026-10-31-draft-08.md` (hashed) | `3554eb161a55de46161e4af290e398ef8410dbac182cb5b7a591d18486919c8b` |
| B | `decision-sheet-step33-contract-2026-11-01-draft-09.md` (lines 25, 29) | `27dac967eed9cb3f7621cf673a3d1d2426af4fee663c929c50eff1d1a9cd99db` |
| B | `decision-sheet-step33-contract-2026-11-01-draft-10.md` (line 20) | `f3175afcbfe6e593077af9de1c657797b0ed7cbb0210fcb6097693fece7ee363` |
| B | `decision-sheet-step33-contract-2026-11-01-draft-11.md` | `3de3c0ec92407cca8f6eea3e104a139487de27222e69544b9add9e1510ac4b00` |
| B | `decision-sheet-step33-contract-2026-10-31-draft-01.md` (lines 30, 53) | `af374c469eb9f62069174d30d3cbd82eacc889307770f1d8bd9d85430138068a` |
| B | `step33-pha-breakdown-draft-01.md` (hashed) | `ba07e22a543ca54b59504c68379d8fcbb3d367252256668772aa129932a93fc6` |
| B | `decision-sheet-2026-10-29-v7-draft-08.md` (hashed) | `f5d76bc6d7d807f999a99de09be6684ff2e973c7ed1885198f405351d6998aab` |
| B | `execution-plan-phase-3-v7-commit-1-draft-01.md` (rows and headings) | `2811717178540c0c760453e0fa7d57833e0996e4bde8625a22246f7e38979d0d` |
| C | `protocol-phase-3.md` | `4acfea8c7899504530079f012d907eb9e610fd01125c8158a2db9cfa96db99d6` |
| C | `execution-plan-phase-3.md` | `d48475a9332524485d7113dbf75da52312aec2957bc87367e501ffef5b1a781e` |
| C | `execution-contract-step-3-2.md` (hashed) | `e95a6b36e89a37a7ec115db7b4bf71476d78293408ff32353c610837b839d874` |
| C | `docs/18-phase-3-model-code.md` (hashed) | `785712246b31eeb4ad1ae2fae1450b282b2c614802a66f9e59cbb7c3fc3b5334` |
| C | `s32b-initial-review-report.md` (hashed) | `37be61c3b3747b2fd0941a12313ee6c2181ede3cc7bb6c0f6414787f99a7d864` |
| C | `src/models/fold_procedure.py` (hashed) | `c261711dbb9f41425d048edff4c4f7a2164ad85dd98405194ae78500472e8317` |
| C | `src/models/runner.py` | `f9b85ad26a683fdb9537bc092a8e7ade81deb7f27e6fdf347f657c2a9737954b` |
| C | `src/models/scorer.py` | `105544d5a95a1cf206a0f329b11042fc892935dbc537db4e6c8b21c3d7302274` |
| C | `src/models/artifacts.py` | `7428dd2409d9ba86e92d751d18dda936eaec824349ad110b210f6885b0cb291e` |
| C | `src/models/pipeline_onehot.py` (hashed) | `a4baeeb7884ed7b963a4f98a4612d0e610c7b01d9de0d9174b984e2daa1b8ee2` |
| C | the five functions of `src/pipeline/splits.py` and `src/pipeline/evidence.py` | not computed, as the prompt directs |

## 11. Open questions for the Owner

1. S33a-29: where the timing record lies and under which name, and whether it is fixed in the contract before AG-0.
2. S33a-28, S33a-30, S33a-31: whether their remedies go into the contract with S33a-29 or into the Pha 1 proof and
   S33-c.
