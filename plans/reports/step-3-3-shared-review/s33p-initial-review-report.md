# S33-p — initial independent review of the timing-run proof P-TR (draft 01)

**Status:** draft 01, written on 2026-11-02 (`date` before the write: 02:47:53 +07) by the review session of S33-c
and S33-p (manual mode), turn 1, under the Owner's kickoff message of 02:09 +07 (§1 of
`review-s33c-s33p-kickoff-prompt-draft-02.md`, SHA-256 `5db1f210be084373981008dbcadfa7902c4443e2f7ad89ba875fcadca69e71fe`)
and the Owner's answer of this turn "Viết tiếp báo cáo" to the stop recorded in the S33-c report §6. This is the
initial independent review of the subject S33-p under OD-P3-107 item (1), OD-P3-135 item (3) and OD-P3-136; S33-c is
reviewed in the same session with its own findings, IDs, rounds and limits. The reviewer classifies and marks; no
finding is closed, resolved or downgraded here. Not a decision.

## 1. Subject and integrity

In `/Users/tranhien/CREDIT09-local-drafts/step33-execution/`, each hashed with `shasum -a 256` and equal to the list
of the kickoff prompt:

| File | SHA-256 |
|---|---|
| `ptr-timing-run-proof-draft-02.md` (570 lines) | `d013e4491c8007bef4db6533c5612ea56aa401d712ffb00d250139cdc9430771` |
| `build_configuration_d_r2.py` (159 lines) | `70bf18090339c0a49b24c191520107db1081ab0dd1f7f3a67d4ded0cf7f298e0` |
| `configuration-d.json` (1015 lines) | `371e5e3fd58db72b9e2afab7240fecdde0c0bd527dd438402e751375302c9b17` |

The code against which the blocks are checked is that of S33-c at C-4 (`runner.py`, `run_report.py`, `artifacts.py`,
`fold_procedure.py`, `scorer.py`), with the SHA-256 values of the S33-c report §7. `configuration-d.json` was not
displayed: it was parsed by a session script under `python3 -I` that imports only `ast` (`ast.literal_eval`) and
prints only counts and true or false; no predictor name was printed. Neither configuration script, no block of P-TR,
no launcher and no report tool was run; no evidence folder was opened.

## 2. Findings

Classification under OD-P3-107 item (5); "rule-4" marks a finding under item (4). Line numbers of P-TR are those of
draft 02.

### S33p-1 — MATERIAL; rule-4

**P-TR does not write the return form of `splits.load_development` that Q-7 asks the Owner to confirm.**

- Where: P-TR §2, row L-1 (line 43: "the answer "yes" to Q-7"); §8 (lines 440-447); §9, G-R (lines 489-490); no
  section of P-TR states the form.
- Evidence: contract §A item 1.7 (lines 110-114): the return form "confirmed before its first real call by the
  Owner's yes-or-no answer to the fixed question Q-7 of §F.2 item 6, the return form as the proof writes it (C33-Q34;
  S33a-5, marked rule-4 by the Owner)"; §F.2 (lines 381-383): "Q-7, does `splits.load_development` return its rows
  in the form the proof writes?"; §F.4, row "Return form" (line 426); the STEP 3.3 plan, Pha 3 (plan line 43). P-TR
  names the answer as part of the gate but writes no form; §8 says that what the call reads lies outside the
  session's read scope `[UNVERIFIED]`. The form the code assumes is in the docstring of
  `runner.development_form_problems` (`runner.py:368-376`): a pandas DataFrame, one row per Development identifier,
  the key integer without a missing value, the label integer 0 or 1, a column `fold` integer with each value 0 to 4
  present, numeric predictors of a numeric dtype, string predictors of an object or string dtype. That runtime check
  does not test the row order: `split_fold` (`runner.py:239-255`) takes the loaded order as the "Development order"
  of the row positions that key every prediction hash (protocol §19.9 step 2, line 1062) and every out-of-fold row
  (§21.2, line 1214), and contract §F.4, row "Read path" (line 423), requires the Development order of `splits.json`.
  Only the written form, confirmed through Q-7, covers that order.
- Why rule-4: the Owner marked the finding that set up Q-7 rule-4 (S33a-5); without the written form the first layer
  of O-5 has no object, and the row order behind every prediction-hash key stays unverified (reproducibility,
  protocol §19.9).
- Remedy: a section of P-TR that writes the return form in full (the object type; the columns, their dtypes and
  missing-value rules; one row per Development identifier; the row order of the Development part of `splits.json`;
  the meaning of the `fold` column; nothing else assumed), taken from the code's assumed form; Q-7 quoted with it;
  the place and time of the Owner's answer at Pha 3 named.

### S33p-2 — MATERIAL; rule-4

**M1 in the launch blocks compares the protocol with a constant, not with the latest §17 row at `HEAD`.**

- Where: P-TR §6 (lines 168-169); L-1 line 243, L-2 line 340, L-3 line 417; the constant `PROTOCOL_V7` at lines 220,
  315 and 407.
- Evidence: contract §D, M1 (line 287): PASS when "the SHA-256 of `protocol-phase-3.md` equals the latest §17 row
  ...", verified by "`git show <commit>:<path>` for the protocol and the PHASE 3 plan, hashed with `shasum -a 256`;
  the §17 rows compared"; PHASE 3 plan §3 rule 7: "BLOCKED on a mismatch with the version register (§17)". The blocks
  hash `git show HEAD:<protocol>` and compare it with a value copied at Pha 2; the plan at `HEAD` is never read, so a
  register at `HEAD` whose latest row differs from that value (a later row, an edited row) passes unseen. The plan
  changes at Pha 3 (the UD-71 row), so a fixed SHA-256 of the plan cannot stand in for the row either.
- Why rule-4: the guard can print `M1: equal` in a state in which M1 as the contract defines it is BLOCKED, a false
  PASS of a gate. A register row normally comes with its protocol commit, so the chance is low; the definition of
  item (4) is "can affect".
- Remedy: in each guard, read `git show HEAD:plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md`, take the last
  row of §17 and compare its SHA-256 with the hash of the protocol at `HEAD`, and its version with 7 until AG-2; print
  `M1: equal` only when both hold.

### S33p-3 — NON-MATERIAL; not rule-4

Proposed destination (item (7)): the next draft of P-TR, before its acceptance at Pha 3 (this STEP's contract), and
the limitations of evidence 19 and `docs/19` (thesis).

**Configuration D holds none of the three predictors that slot S4 clips.**

- Where: `configuration-d.json` (whole file); P-TR §4, row configuration D (line 96), and §10 (lines 503-504).
- Evidence, counts only: over `eligible_predictors`, 0 names equal `BUR_DAYS_CREDIT_UPDATE_MAX`, `_MEAN` or `_MIN`
  among the numeric predictors and 0 names hold `DAYS_CREDIT_UPDATE`, while 69 names start with `BUR_` and 6 hold
  `DAYS_CREDIT`. `docs/17` (lines 194-199) lists the three as the predictors built from `bureau.csv:DAYS_CREDIT_UPDATE`;
  protocol §6.4, slot S4 (lines 265-275), clips them in the LR branch and §19.5 and PV7-8 list them in the reports.
  The script takes set D as the usable predictors (outside every INELIGIBLE group) tagged D, with 506 predictors, 3
  INELIGIBLE names and 503 usable (sheet draft 05, B, lines 22-29); `[I]` the three update-day predictors are the three
  INELIGIBLE names. Then the S4 clip and the clip-class lines are vacuous in every STEP 3.3 run, and the reports'
  `- none` means "absent" (S33c-6 of the S33-c report).
- Remedy: P-TR states that the three S4 predictors are not in configuration D and what the clip section of each report
  will show; the Owner confirms at Pha 3, through a read the Owner allows, that they are the INELIGIBLE names; evidence
  19 records it.

### S33p-4 — OBSERVATION

**Slot U-1 is not used by any block; G-R is checked outside the blocks.** §12, row U-1 (line 534), collects the commit of
the UD-71 row, but the guard of L-1 (lines 239-256) checks M1, M8, the run directory and E-1, not that this commit is
an ancestor of `HEAD`; the UD-71 row, the seal checks, Q-7 and M9 rest on the Owner's gate line. Remedy:
`git merge-base --is-ancestor <U-1> HEAD` in the guards of L-1 and L-2, or one line that states that G-R is verified
only by the Owner's gate line.

### S33p-5 — OBSERVATION

**V-1 and V-2, judged from the files of items A to C.**

- V-1: the pin of §4 (line 93) equals the "Pinned SHA-256" of `docs/17` §Pins, row `artifacts/splits.json` (line 36,
  pinned equal to recomputed, EQUAL); `docs/17` records that STEP 3.1 read
  `step31-execution/inputs/evidence16-pins-and-closure.json` (line 251), so the pinned column is the evidence-16 pin as
  STEP 3.1 transcribed it `[I]`; evidence 16 itself was not opened. The runner refuses a split file whose SHA-256
  differs from the pin given (`runner.py:313-314`), so a wrong pin blocks the run; a false pass would need the file to
  equal a mis-transcribed pin. `docs/17` line 85 marks the comparison of those pins with evidence 09 as PENDING (J-2);
  whether J-2 was closed is not in the files given.
- V-2: if the key is not a path of nested objects, the walk raises (`KeyError` or `TypeError`) and prints no value, so
  the command fails closed; that the value found is the hash under the contract's definition rests on the advisory
  session's reading of 2026-11-01. Both stay for the check at Pha 3, as P-TR §12 says.

### S33p-6 — OBSERVATION

**`docs/17` line 83 publishes a SHA-256 of the Development identifiers.** `docs/17` (committed, item C) line 83 holds a
Development-identifier hash and line 84 a fold-assignment hash; their definition is not stated there. Whether line 83
equals the evidence-09 key value that P-TR keeps out of every file is not knowable from the files this review may read.
If it does, the value already sits in a committed file, which bears on the rule that it is written only into the launch
command and the run manifest (contract §A item 2.6), and it gives a second source to compare at Pha 3. No value is
copied here. Remedy: the Owner compares at Pha 3, in the Owner's terminal, and records equal or different.

### S33p-7 — OBSERVATION

**The reading of "one command" (Q-2).** Contract §A item 2.6, §F (lines 351-353) and §Q (lines 484-486) speak of "the
one command"; under Q-2 (sheet draft 03, B) the same text runs as E9-1 and again inside L-1 and L-2. It is the Owner's
decision; sheet entries enter `OD33-n` rows at the next AG gate (contract §R.1). Remedy: record Q-2 as an `OD33-n` row
at AG-1 with Q-1, so that the stop of §Q has a confirmed reading.

### S33p-8 — OBSERVATION

**The git call of `E09_SCRIPT` runs in the inherited environment.** P-TR §5 (lines 126-133, and its copies in L-1 and
L-2): `subprocess.run(["git", "show", base + ":" + path])` inherits the Owner's environment and git configuration
(replace references, attributes), unlike the cleaned git environment of the approval check
(`scorer.git_environment`). E-1 is computed by the same command, so L-1 and L-2 compare like with like; the bytes are
the committed blob unless the repository configuration changes the output. Remedy: `git cat-file blob <base>:<path>`
with `GIT_NO_REPLACE_OBJECTS=1`, `GIT_CONFIG_NOSYSTEM=1` and `GIT_CONFIG_GLOBAL=/dev/null`.

No finding under OD-P3-107 item (3).

## 3. The checks of item F (S33-p), one by one

1. **Coverage of contract §E, §A items 2.6 and 4.1.** The exact command set (§2, §5, §6, §7), the environment (§3),
   what the runs read and write (§8), the storage check (§8), the stops (§9) and the report tool's outputs (§10) are
   all stated. Every input of §A item 2.6 has its row in §4 with its source; the re-run tolerance is fixed in the
   launcher. §A item 4.1: two-hour timeout, one fold-job at a time, eight threads, the forest's prediction at one, no
   prediction file, model object or outer-fold metric (§3, §11). Missing: the return form for Q-7 (S33p-1).
2. **Blocks against the code at C-4.** Subcommands `timing-stage-1`, `timing-stage-2`, `timing-record` and the report
   subcommands `gate`, `stage-2`, `budget` exist; every option the blocks pass exists in `_add_fit_arguments`, the
   stage-2 and record parsers and the report tool's parser, and every required option is passed. The parent entry
   (`-I -B -c`, `sys.path.insert(0, sys.argv.pop(1))`, `runner.main()` parsing `sys.argv[1:]`) gives the argv that P-TR
   §3 describes. The printed lines (`TIMING STAGE n: completed|halted; manifest SHA-256 <h>`, `BLOCKED: …`,
   `REFUSED: …`, `ERROR: <type>`, `TIMING RECORD: written; SHA-256 <h>`, `REPORT WRITTEN: <name>`) and the exit
   statuses 0 and 2 match the code; `run-manifest.json`, `fold-jobs.jsonl` and `work` are the names of `artifacts.py`;
   `<artifacts>/phase3/step-3-3/<run_id>` is the directory of `artifacts.run_directory`. The launcher checks the stage-1
   manifest before any data is read, as P-TR says. That `caffeinate -i` passes on the exit status stays
   `[UNVERIFIED]`, as P-TR marks it; the status line governs.
3. **The one command on evidence 09.** E9-1 prints exactly two lines (the block's own `block exit` line is outside the
   command); in L-1 and L-2 the output goes into `PINNED_IDS` and `E09_FILE_SHA` by parameter expansion, nothing of it
   is printed, and the block stops unless the file's SHA-256 equals E-1. The here-documents hold the block text, never
   the value; no here-string. The value reaches only the launcher's arguments (visible in the machine's process list
   while the launcher runs, as a shell-variable argument that §A item 2.6 accepts) and
   `inputs.pinned_identifiers_sha256` of the manifest; the timing record holds no `inputs` and the report tool refuses
   the value (tests of S33-c). On a failure the script prints a message or a traceback without the value. V-2: S33p-5.
   Reading of "one command": S33p-7; environment of its git call: S33p-8.
4. **Gates.** M1: S33p-2. M8 by copy (A-1 and the guards of L-1 to L-3): a new copy by `git archive … src tests`, its
   name list compared with copy 04's, the tree compared by `diff -rq`, same or different, the block stopping on
   different; it matches contract row M8 and Q-3. Copy 04's tree held the 73 names of its archive after the Pha 1 runs
   (Pha 1 record §5), so `diff -rq` can answer "same"; any residue there would give "different", which fails closed.
   G-R, G-a, M10, M11 and the Owner's permission for stage 2 are stated as contract §C and §D state them; no block runs
   past its gate (L-2 needs the stage-1 SHA-256 of the G-a line; L-3, R-2 and R-3 follow L-2). U-1: S33p-4.
5. **Stops.** Every stop of protocol §19.13 and contract §Q has its row in §9 with its outcome; none is relaxed.
6. **Slots and run-time inputs.** C-1 and C-2 come from the run of the script and `shasum`; E-1 from E9-1; M-1, U-1, R-1,
   R-2, R-4, R-5, R-6 from named events; the split pin from `docs/17`; the protocol SHA-256 from plan §17. No value is
   invented. V-1: S33p-5.
7. **`build_configuration_d_r2.py` and `configuration-d.json`.**
   - The script follows sheet draft 05, C: one file by `git show main:` into memory; its SHA-256 against the pin
     (exit 2 on a mismatch); the shape of the keys it uses; predictors of kind `predictor`; the INELIGIBLE features
     removed; set D by the tag `D`; strings by dtype `string`, numeric by `int64` or `double`; the counts 506, 3, 503,
     503 and 15 checked before any write; the partition checked; create-new write of exactly the four keys in order,
     `indent=2`, one final newline. It fails closed on every check (`Refused`, exit 2; any other exception, its type
     only) and prints only check outcomes, the four counts and the file's SHA-256 and line count. Beyond the sheet it
     also checks unique names, the entries' order and that key, label and gender lie outside set D.
   - `configuration-d.json`: four keys in the order of the runner's `CONFIGURATION_FIELDS`; each a list of strings;
     488 numeric, 15 string, 503 eligible, 0 excluded, no repeat; numeric and string disjoint, together equal to
     eligible, each in eligible order; none of the key, label, gender or `fold` columns; ASCII only; 1015 line feeds,
     one at the end. It is accepted by `load_configuration` (`runner.py:1252-1267`), by `check_predictor_columns`
     (`pipeline_common.py:54-65`), by the column set of `development_form_problems` (each column present once; the
     dtypes depend on the data) and by `column_map_rows` (every source eligible, none excluded). The three S4
     predictors: S33p-3.
8. **Statements of P-TR not supported by the files of items A to C.** None found beyond S33p-1 and S33p-2; P-TR §10
   describes the budget proposal as the code makes it, which lacks the estimate of §19.12 for the fold-jobs outside the
   studies (S33c-3 of the S33-c report).

## 4. Verdict

**FAIL.** Open: S33p-1 and S33p-2, MATERIAL and marked rule-4; S33p-3 NON-MATERIAL; S33p-4 to S33p-8 OBSERVATION. AG-1
needs S33-p with no open MATERIAL or rule-4 finding (M7).

## 5. Deviations of this session

As the S33-c report §6 records them: the data figure in `docs/17` lines 75 to 81, read and not reproduced, with three
read-only steps before the stop; six read-only commands without their expected exit status stated in words; the
harness's own output file. None of them touched a file of this subject.

## 6. SHA-256 of the files read or hashed

The three files of §1, and every file of the S33-c report §7 with the same values; in particular, for this subject:
`runner.py` `e681d8bccf17f0497e1388cbd4b65ac41585881766e2d79931510651eecbf82a`, `run_report.py`
`56ff075fefd110d1f509fcf31f042d2c35456397e9f1fe5cda9acf60aa40ed60`, `artifacts.py`
`79dc00c3f5f3f7e25a1c8e67b4c61ffb09e1479c06385316d02641177b0b20d5`, `pipeline_common.py`
`436eb40f9ec7fa6c8e8af449bdbcd825b586fd31a19d3e36d8152c5a2ab4f35f`, the copy-04 proof
`315946cf6fcf057967e67048ac6e60f9fbeb1bf35c46213ee36ec56d0746edbf`, the Pha 1 record
`8e95ba5dbc3d85c5310f44a35d1992bb38f2947ff4554d6548b9f873e3899335`, the sheets of 2026-11-02 drafts 03
`36cb368fef80c16747f732cc7fbde2f75bac2198f29d728e705011067ef61f02`, 04
`e1b24e26c0ae9e5d9c704fb18f781a80bd488fec512c2c4be2e7f367345b52f2` and 05
`1776b4a709dc0e97e78aaad0a076014b9cc28711e807d996438bfa59219ce0d3`, the contract
`94ee49fdc6a39895bb58e4c759b7fa159fb630c07e47c310b2d488e4b31ce691`, the STEP 3.3 plan
`14a5035b96c23b09bc366c662f32ae3ae0acc5cdd13d04b6983d286c482cd6f3`, the PHASE 3 plan
`02c9139145bc3e918f1cdcce399f05b7244f1ae164cb64c0f2ac733020043f5f`, the protocol
`4acfea8c7899504530079f012d907eb9e610fd01125c8158a2db9cfa96db99d6`, `docs/17`
`dbdc2fda23aedc3bf0cf985bdfa91299b614d4d9fd04bcb1cb5efe8a7c7b8bc8`.
