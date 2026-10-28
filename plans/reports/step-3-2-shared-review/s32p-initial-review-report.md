# STEP 3.2 — Review S32-p of proof P7-R (Pha 7, the first full suite): report (draft 01)

**Status:** independent review of the review subject S32-p (OD-P3-107 item (1); PHASE 3 plan §16; contract §H item 1;
the safety review of OD-P3-3), held in a fresh session of its own ("Review S32-P") before the Owner's acceptance line
and before any run. Written by the reviewer on 2026-10-28 at 19:06 +07 (`date` before the write: 19:06:48 +07
28/10/2026). The reviewer edited, ran, staged, committed, pushed, merged and switched nothing; this report is the only
file created. Findings `S32p-n`, classified under OD-P3-107 item (5); rule-4 marks under item (4) are the reviewer's.
No finding is closed, resolved or downgraded here.

**Verdict: PASS WITH CONDITIONS** (§5). No MATERIAL finding and no rule-4 finding; five NON-MATERIAL findings
(S32p-1 to S32p-5) and five OBSERVATIONS (S32p-6 to S32p-10).

## 1. Checks before the review

| Check | Result |
|---|---|
| `wc -l` on the STEP 3.2 plan and the protocol, a command of its own | `105`, `1468`, last line `1573 total`; no `Σ` line |
| SHA-256 of the files of items A, B and C | 24 of 24 equal to the values of the prompt (§6) |
| `git rev-parse main step-3-2-models` | `main` = `abcec98bbce5ea4d1523b057bd7ef8c0c14de896` |
| (same command, second line) | `step-3-2-models` = `f4b35a1abe6ffcba513131cd07ab554a74cd0341` |
| `git log -1 --format=%H main -- <file>`, contract | `abcec98bbce5ea4d1523b057bd7ef8c0c14de896` |
| the same, STEP 3.2 plan | `4cec8b2328ffb1474647f0cee0cfd9ba8626ae17` |
| the same, PHASE 3 plan | `83df21de59c3891ac5f0bc7feb1252be1aa2234f` |
| the same, protocol | `bb5e224a821527a06e4cabc801a765df925b5e36` |

Every command that took an exit status ran under `/bin/bash` as a quoted here-document; git ran only in the three
forms the prompt allows (`git show main:<exact file>` was hashed and read through process substitution, never written
to a file).

## 2. Scope, method and limits

- **Read in full:** P7-R; `pha7_copy_tree_check.py`; `pha7-record-draft-01.md`; decision sheets draft 04 and 05; the
  name list of copy 12; P1-R, P2-R, P3-R2, P4-R3, P5-R2 and P6-R; `pha1-record-draft-06.md`; `pha5-record-draft-04.md`;
  the three tools of `tools-rev3/`. **Read in part:** `pha6-record-draft-03.md` (§1 to §3 run 1 lines 1 to 100 and 130
  to 199, §3 run 3 and §4 to §8); the contract on `main` (status lines, document control, §0, §B, §C, §D, §E, §F, §F.1,
  §F.2, §G, §H, §Q, §U, §V rows OD32-1 to OD32-31 except OD32-15); the STEP 3.2 plan row of Pha 7 (lines
  33, 34, 50, 67, 100); the PHASE 3 plan rows OD-P3-3, OD-P3-107 and OD-P3-123. **Protocol:** hashed only; the parts of
  the contract this review needed cite no protocol text that bears on the proof. The two fixed-line files were hashed,
  not read.
- **Also read:** two of the Owner's process notes in the session memory (the hook-block rule and the backup rule), for
  the run blocks' `rm -f` line and the backup; they are not project files.
- **Not read:** any file under `src/` or `tests/`, any copy, the data and artifacts folders, the never-read list, the
  `rtk` folder, transcripts and shell history.
- **Limit:** the reviewer cannot read the eight new test files, so the claim that every test function of those files is
  in exactly one run rests on the implementer's inventory under OD32-14 (record §3); this review checks the node IDs of
  P7-R against the commands of the six earlier proofs, not against the files (S32p-9).
- **Reviewer deviation RD-S32p-1:** one check command (the diff of the first 560 characters of the pytest line of P7-R
  run 1 against P6-R run 1) held two `sed -n ... | cut -c1-560` pipelines inside process substitutions. It read only
  P7-R and P6-R (items A and B) and its exit status was the expected 1 (the lines differ in their node IDs), but it
  breaks the prompt's rule of no pipe character in a command that takes an exit status. It changes no finding; no
  later command used a pipe.

## 3. Results by item of the prompt

**E1, the items of §E "Proof before each run".** Present: the exact commands (§7); the name list of copy 12 (§1, SHA-256
equal to copy 11 and to the kept file); the 17 files under U-3 (§2); the module-level statements of the import closure
through the structure view, views 1 to 22, with the earlier views by byte-equality (§3) and the questions of §F.2 item 6
(§5); the paths a test opens and the glob roots (§4); no symlink, from the tar headers (§1; the same method as P4-R3,
P5-R2 and P6-R, not `tar -tvf`) and from the tree check; git only in the tests' temporary repositories (§4). The glob
root of the hygiene test rests on the Owner's answer Q-1 no of 18:05 +07 (sheet draft 05 A.4): view 22 shows the
receiver of `rglob` only as `<expr>`.

**E2, the four run blocks.** The pytest line is the §E form: a mechanical diff against P6-R run 1 shows the same text up
to the node IDs (`env -i` with `HOME`, `PATH`, `PYTEST_DISABLE_PLUGIN_AUTOLOAD`, `PYTHONDONTWRITEBYTECODE`,
`GIT_CEILING_DIRECTORIES`; `-I -B`; `-c` the empty file; `--rootdir`; `--noconftest`; `-p no:cacheprovider`;
`--import-mode=importlib`; `--basetemp`; `--junitxml`; `-q --tb=no -rN --disable-warnings`; console output to the null
device; `status=$?` right after; the report removed before). Each block is a quoted here-document. Lines 199 to 313 of
P7-R hold no pipe character, no control byte and no non-ASCII byte (counted with `grep -c`, exit 1). The table-tool lines
are byte-equal to P6-R (diff exit 0); the mask loop differs only in naming the result file in full. No block shows the
console output, the JUnit report or a result file other than through the tools; the tree counts print unmasked, as in
every earlier proof since P2-R. Findings S32p-1, S32p-2, S32p-3 and S32p-6.

**E3, `pha7_copy_tree_check.py`.** It lists entry names with `os.walk` and reads the archive's member headers with
`tarfile`; it opens no file of the tree and writes nothing; it counts regular files, directories with the tree itself
and symlinks (to files, to directories, broken), and compares the regular-file names with the archive members that are
not directories, as the `find`, `wc`, `sort` and `comm` lines did. It fails closed on an error raised in `main`, but
`os.walk` swallows listing errors (S32p-1). Entries that are neither regular files, directories nor symlinks (a FIFO,
a socket) are invisible to it, as they were to the earlier lines (S32p-7 (g)).

**E4, the node-ID sets.** Run 1 equals P1-R run 1 (the common file whole and the 27 one-hot functions, same order) +
the WOE file whole (P2-R run 1) + P3-R2 run 1 (26, same order) + P4-R3 run 1 (48, same order) + P5-R2 run 1 (13, same
order) + P6-R run 1 (8, same order) + the hygiene file whole: 126 arguments. Run 2 equals P1-R run 2 + P3-R2 run 2 (11)
+ P5-R2 run 2 + P6-R run 2: 15. Run 3 equals P1-R run 3 + P3-R2 run 3 (13) + P5-R2 run 3 (3) + P6-R run 3 (2): 20.
Run 4 equals P4-R3 run 2: 3. No function is in two runs; the import-origin test is first in each; the booster grouping
of each earlier proof is kept; the both-booster risk of run 4 is stated (§6 lines 191 to 195; §8 line 389).

**E5, the predictions.** Letter codes (A = 1, Z = 26, AA = 27): run 1 AF = 32, BN = 66, DD = 108, FP = 172, JX = 284,
KK = 297, LH = 320, MC = 341, `passed LZ` (338) + `failed C` (3) = 341; run 2 R = 18; run 3 R = 18 for the 16
fold-procedure cases from C, S = 19, T = 20, W = 23, `passed T` + `failed C` = 23; run 4 E = 5. The row counts match §8
of P1-R (66 rows: 31 common, 34 one-hot), P2-R (42 WOE cases), P3-R2 (64, 14 and 16 cases), P4-R3 (112 and 4 cases),
P5-R2 (13, 1 and 3), P6-R (23, 1 and 2) and B7 of sheet draft 04 (21 hygiene cases). The six failing rows match the
records: BJ and BK (`pha1-record-draft-06.md` line 30), S and T (`pha5-record-draft-04.md` lines 159 and 160), LH
(`pha6-record-draft-03.md` line 75, P6-R run 1 row X) and W (the same, line 272, P6-R run 3 row C). No other row is
predicted to fail. The cause lines match the records (pha6 lines 164 to 189 and 332 to 338; pha5 lines 166 to 177) and
are kept out of the predictions of the table. Findings S32p-4 and S32p-7.

**E6, U-3.** 17 files: the 11 of OD32-26 and the 6 of P7-U1 to P7-U5; with the 8 new files and the hygiene test they
make the 26 test files of the name list. Each has a kind of need and no value. Consistent with U-3, G-3 (a test whose
proof needs a read outside the module-level mode goes to U-3), §F.2 item 6 (Q-3 counts the import closure: "yes" for
`test_application.py` and `test_bureau.py` through `src/pipeline/splits.py`, so U-3), OD32-26 (the other seven base test
files decided at Pha 7) and the sheet. The hygiene test may run: L-5 grants the whole file through the full view (view
22, P7-B2 (a)); the Owner's Q-1, Q-3 and Q-5 no (18:05 +07); §E "Hygiene test". O-7 is recorded for
`tests/test_regression.py` (P7-O7 (b); OD32-31). Finding S32p-10.

**E7, safety.** No path of the data or artifacts folders exists in the copy (name list); the U-3 files are not run; the
new tests build their rows in memory or in the base folder (earlier proofs §4); every write is under `$C`, outside the
tree (`-B`, `PYTHONDONTWRITEBYTECODE=1`, no cache provider, `--basetemp`, the stderr files); no git command runs in the
copy and `GIT_CEILING_DIRECTORIES` is set; the children run with `HOME` and `TMPDIR` under the base folder and the
allow-list environment (P4-R3 §3, P6-R §3). The hygiene test reads text of files on the never-read list (S32p-5).

**E8, PASS rule and stops.** Consistent with P7-1 (a) (exactly the six failed; that result is the stop of §Q after the
suite), P7-2 (d) (no amendment; M9 records the true result, FAIL), M9 ("FAIL on a failing test"), §Q (a failing test
whose cause is not a code defect of this STEP), OD32-12 and CL-1. Gaps in S32p-3.

**E9, one process for run 1.** P7-R §8 names module state, the `sys.path` inserts, `monkeypatch` scopes and the
children; any such interaction shows as an unpredicted row, which is a stop. Further examples in S32p-8.

**E10, statements not supported by items B and C:** the "any error" statement of the script and of P7-R §4 (S32p-1);
"those of P6-R §7" for the mask lines (S32p-6); "the view does not show function bodies" (S32p-7 (a)); the RF cause
band (S32p-7 (d)); the clearing of the base folder (S32p-7 (e)). Checked and supported, among others: the M1 values and
`702 total` (record P7-C1); the name-list SHA-256 equal to copy 11 (P6-R §1); "seven under `src/models/`, eight test
files" (sheet draft 05 A.4; 52 base entries + 15 = 67); B7 `21 passed` (sheet draft 04 A.1); the AG-1 wording (draft 04
A.3); the four node IDs of P7-G (records); the decisions P7-1 to P7-U5 (sheet draft 05 A.2 to A.4).

## 4. Findings

### S32p-1 — NON-MATERIAL; not a rule-4 finding

- **File and lines:** `pha7_copy_tree_check.py` lines 8 to 9 (docstring), 21 (`os.walk(tree)`), 44 to 49; P7-R lines
  158 to 160 ("on any error prints one fixed line on standard error and exits two").
- **Evidence:** `os.walk` is called without `onerror`, so a directory that cannot be listed is skipped in silence, and
  `directories` counts only the roots that the walk visits. A directory created in the tree that cannot be listed (with
  files inside) leaves `tree: files 59, directories 9, symlinks 0` and `tree names: as the archive`, exit zero and an
  empty standard error: the check passes while the tree changed. The `find -type d` line it replaces listed such a
  directory (find prints the entry before it fails to read it), so the count became 10, and find wrote an error. A
  missing `$C/tree` gives `files 0, directories 0` and `differ - stop` with exit zero; §9 catches that one only through
  the counts. The statement "on any error ... exits two" is therefore not true of the walk.
- **Why not MATERIAL:** the check guards the claim that nothing is written in the tree; it is not a condition of M9's
  PASS, the blind spot needs a test to create an unlistable directory inside the tree, which no accepted proof's test
  does (they write only under the base folder), and it touches neither data nor a gate result.
- **Remedy:** pass `onerror` with a function that raises, so every listing error reaches the fixed line and exit two;
  try the script once more on copy 12 as before; record its new SHA-256 in a new draft of P7-R.

### S32p-2 — NON-MATERIAL; not a rule-4 finding

- **File and lines:** P7-R lines 8 to 9 (the acceptance line names the SHA-256 of P7-R), 157 to 158 (the script's
  SHA-256), 226, 251, 284 and 309 (the calls).
- **Evidence:** the blocks run `$R/pha7_copy_tree_check.py`, a file outside the proof, in the drafts folder, which is
  writable and copied by the backups. No block checks its SHA-256 before running it, and §E makes the Owner's acceptance
  name only the proof's SHA-256. Every other program the earlier blocks ran was a tool approved with its hash at AG-0
  (OD32-2) or a command written in the proof itself.
- **Remedy:** either the acceptance line names the script's SHA-256 too and the implementer checks it before run 1, or
  each block starts with a check of the script against `5680562264b3449805859fbea840b598a2c42a86635aff8514b0d230ffe5ef04`
  (or the value of its new draft) by `shasum -a 256 -c` on a here-string, no pipe, and stops on a mismatch.

### S32p-3 — NON-MATERIAL; not a rule-4 finding

- **File and lines:** P7-R lines 352 to 354 (§8 tool lines), 396 to 399 ("As predicted"), 402 to 404 (the list after
  "Any other result"), 405 to 409.
- **Evidence:** the list of results that stop before the next run names failed or errored rows, a total line, the
  import-origin row failed and pytest exit "other"; it does not name (a) a table tool exit two with its fixed line after
  pytest exit zero or one (the report missing or unparseable), which is not "as predicted" but is not "other than zero
  and two" under OD32-12 either; (b) a mask tool exit two with its fixed line, which is only "recorded beside its row
  and reported"; (c) an import-origin row that is not first. A failed `cd "$C/tree"` would also print `pytest exit: one`
  (the status of `cd`) and then a table tool exit two. Whether the next run starts in these cases is not stated.
- **Remedy:** state that every departure from "As predicted" and from the tool and tree lines of §8 stops the work
  before the next run, with only a difference in a cause line excepted (reported beside its row); and say whether a mask
  tool exit two stops.

### S32p-4 — NON-MATERIAL; not a rule-4 finding

- **File and lines:** P7-R lines 334 to 336 (LH `failed`), 380 to 392 (known risks); P6-R lines 285 to 287;
  `pha6-record-draft-03.md` lines 380 to 386 (§5).
- **Evidence:** LH fails on the last bits of a threaded sum in `predict_proba` (CF-P5-1, CF-P6-1), whose order depends on
  which thread finishes first. P6-R predicted "as registered, or row X failed" for this reason. P7-R predicts `failed`
  with certainty, and under P7-1 (a) an LH `passed` is a stop. The known risks do not say that LH may pass by chance.
- **Remedy:** add the risk to §8 with the reading under P7-1 (a) (a stop and report, the earlier failure of P6-R run 1
  row X kept). The prediction itself is the Owner's (P7-1 (a)) and is not changed by this finding.

### S32p-5 — NON-MATERIAL; not a rule-4 finding

- **File and lines:** P7-R lines 138 to 139 (§4) and 413 to 419 (§10); contract on `main` line 228 (M9), line 252
  ("Never read in a copy"), lines 304 to 305 (§E "Hygiene test"), line 316 (the row of what must not be read).
- **Evidence:** the hygiene test lists every `*.py` file under `$C/tree` and reads each as text, so in the test process
  it reads `src/loading.py` (never read except through the structure view) and the 11 tests marked under OD32-26 (never
  read), as well as the six other U-3 files. M9 and §E require the hygiene test in the copy over the exported paths, so
  the contract sanctions this program read, and nothing of it is shown: a failure message can reach `report.xml` only,
  which nothing opens directly; the table tool parses it in memory and prints class, name and outcome; the copy root is
  not backed up (OD32-13). P7-R does not say so: §10 states only that the hygiene test "reads only `*.py` files under
  `$C/tree`".
- **Remedy:** add to §4 and §10 that the hygiene test opens these files as text inside the test process, that their text
  can reach only `report.xml` as a failure message, and how it stays contained, so that the Owner accepts it knowingly
  with the proof.

### S32p-6 — OBSERVATION

- **File and lines:** P7-R lines 219, 277 and 315 to 317.
- **Evidence:** "the table-tool and mask-tool lines are those of P6-R §7 ... the result files named in full". The set of
  result files shown also differs from every earlier proof: only the four files behind LH, S, T and W are shown; the
  other files that the runs write are not (in run 1 the 12 library-check files, the two other S8 files and the
  weight-diagnostic file; in run 2 three files; in run 3 the importance file, the LightGBM S8 file and the
  weight-diagnostic file).
- **Remedy:** state the rule (cause lines of the predicted failures only) and that the diagnostic lines that OD32-31
  sends to evidence 18 come from the earlier records, not from these runs.

### S32p-7 — OBSERVATION (wording)

- (a) P7-R lines 387 to 388: "the view does not show function bodies", while view 22 (line 116) is the full view, which
  lists the calls and file-access calls in function bodies; what it does not show is the receiver of `rglob` (`<expr>`),
  literals other than the string arguments of listed calls, and the assertions.
- (b) Lines 389 to 390: the consequence for run 4 (both OpenMP runtimes in one process; a possible "pytest exit: other")
  is not stated; the sentence names runs 2 and 3.
- (c) Line 360: "Cause lines of the six failures" lists four result files; BJ and BK have none (their cause is recorded
  under OD32-19); say so.
- (d) Line 365: the RF cause line gives the predicted band `<minus seventeen to minus fifteen>` while the record it cites
  holds `minus fifteen` (pha6 lines 165 and 168).
- (e) Lines 140 to 141: pytest clears `--basetemp` when a test first asks for a temporary path, not at the start of a
  run; no effect here, since every run has such a test and no result-file name repeats across runs.
- (f) Script line 38 and P7-R line 158: `tarfile.open` in its default mode first tries the compressed formats, which
  read the first bytes of the archive through the decoders; `mode="r:"` matches "reads only the member headers".
- (g) Neither the earlier lines nor the script see an entry that is neither a regular file, a directory nor a symlink.

### S32p-8 — OBSERVATION

- **File and lines:** P7-R lines 382 to 384.
- **Evidence and remedy:** the joint-run risks could name two concrete effects. In run 1 all nine modules are collected,
  and so imported, before the first test runs, so the module-level effects of the library-check and S8 files (P6-R §3:
  `threadpoolctl` sets an OpenMP environment setting at import) come before the runner tests, which P4-R3 ran without
  them. And `test_logistic_regression_and_woe_binning_take_no_random_draws` sets the global seeds of `numpy.random` and
  `random` (P3-R2 §3), which now persist through the runner, library-check, S8 and hygiene tests.

### S32p-9 — OBSERVATION

- **File and lines:** P7-R lines 179 to 182; `pha7-record-draft-01.md` §3.
- **Evidence and remedy:** the files selected by function (one-hot, fold procedure, runner, library checks, S8) would
  lose silently any test function missing from the commands; completeness rests on the inventory script, whose output
  the reviewer cannot see. State per file the number of test functions the inventory found (from the commands: one-hot
  29, fold procedure 50, runner 50, library checks 17, S8 11), so the Owner can match it with that output.

### S32p-10 — OBSERVATION

- **File and lines:** P7-R lines 47 to 83 and 375 to 377; contract on `main` §U, row U-3.
- **Evidence and remedy:** U-3 asks for the list "in the form of the results table" and the record "not run in the
  copy". P7-R lists repository paths and does not fix the form of that record in M9; state it (for example one line per
  file with "not run in the copy" and the kind of need), as evidence 18 will need it.

## 5. Verdict

**PASS WITH CONDITIONS.** No MATERIAL and no rule-4 finding: nothing in P7-R or in the script lets the runs read the
data or artifacts folders, show a console output, a JUnit report or a result file other than through the tools, write
outside `$C`, or run git in the copy, and the predictions are consistent with the records and P7-1 (a). Conditions:

1. The Owner decides each NON-MATERIAL finding (S32p-1 to S32p-5) under OD-P3-107 item (7) before the acceptance line.
2. Where a finding leads to a new draft of P7-R or of the script, the acceptance line names the SHA-256 of that draft,
   and the script's SHA-256 is pinned at run time (S32p-2).
3. The OBSERVATIONS stay in this report; the Owner may order any of them into the new draft.

## 6. SHA-256 of the files read or hashed

Item A, in `step32-execution/`:

| File | SHA-256 |
|---|---|
| `pha7-proof-tests-copy12-draft-01.md` | `e3668ec8c604dae6976c8be3a7540a59322ea9476bba64a06bd8ef8803e02b4d` |
| `pha7_copy_tree_check.py` | `5680562264b3449805859fbea840b598a2c42a86635aff8514b0d230ffe5ef04` |

Item B, in `step32-execution/` unless stated:

| File | SHA-256 |
|---|---|
| `pha7-record-draft-01.md` | `5ca1b40bc871f34680f32a56bd4102c5aaa1f935aa5209690cf7ab61667a35b8` |
| `decision-sheet-2026-10-28-draft-05.md` | `94ae5447c2da1e613ef658b666e46c7fcb5c81891f2eff680d402ce9293fa6d2` |
| `decision-sheet-2026-10-28-draft-04.md` | `8bc378b02c809daaebb5da8378272eda218fdf40b8efb8fe89c854121266b759` |
| `pha7-name-list-12-f4b35a1abe6f.txt` | `d3abff80f10061b0da7fee618b4472900f470354c7e9e8a032b0b47a3e629d08` |
| `pha1-proof-tests-copy02-draft-01.md` | `2bb11142774b0e93753498cd8ad9a2834beee57db2963e71549423ef4b4a1d1d` |
| `pha2-proof-tests-copy03-draft-01.md` | `d2527a2a39088046c50a00ad7f08a4e44756a4287d4aa218cb353e107e10eb99` |
| `pha3-proof-tests-copy05-draft-01.md` | `13f4f6770606b564091bee5bdc79475b48b3def7039764b289e6df305babc4af` |
| `pha4-proof-tests-copy08-draft-01.md` | `42866f63627d550dd1f27cdde4007e3e3a6a2b079b1b351fa69bb9c5836f83f9` |
| `pha5-proof-tests-copy10-draft-01.md` | `d7a126b5cf7c53cd67c77d361f728abb68e2f63531620a83b54bb26c1260e9d6` |
| `pha6-proof-tests-copy11-draft-01.md` | `84c5473452b4052ab5514c072b9214f8a6f1e115936ff9fd473c817b48e5553b` |
| `pha1-record-draft-06.md` | `5792a96d68a85e6d60ff98c0ec6d3dc9dfcf757936e9847bb1a5d0cca6c6e9a9` |
| `pha5-record-draft-04.md` | `e31dc114ff1987586bcf043e61c6c55e512e3e741ad0ad8d12b50460111d1875` |
| `pha6-record-draft-03.md` | `900764704010d3a97522dc18e0f13dbb2fdccdcd1b50edc1cba476df3bb217fc` |
| `fixed-line-table-tool-r7.txt` (hashed only) | `81b272ebe1f6c8b30fd10c8d842632b68fe5954fbd916f547d5d229510e6abff` |
| `fixed-line-mask-tool-r7.txt` (hashed only) | `f91b31a915d568059179b922a32feb22a1e1bac2e969e6b51502b31626eabfa1` |
| `tools-rev3/test_results_table_r7.py` | `9a7b7361bbcea2577b46846d920f5b0b4bedd21eaa1735a936dedc3928aa6eeb` |
| `tools-rev3/mask_numeric_r7.py` | `7999162b73f501d2f46ca97479fd8ab3706a40486628b4cc6f5abee7f619ef6b` |
| `tools-rev3/structure_view_r7.py` | `f5a0bb64a9b8ad0e3cfe686d59c04903ea079d2d61edd6e9208f904e45debadb` |

Item C, `git show main:<exact file>` in the folder `plans/260925-roadmap-phase-0-10/`:

| File | SHA-256 |
|---|---|
| `execution-contract-step-3-2.md` | `44d38a22681392da9fedbbc9ff2680ab42f6f8be8ca92c0ec4fd31d6b6223f52` |
| `execution-plan-step-3-2.md` | `3457acd575f595cf41cee79aa38a6d1fa2dc588de9e0c9f4f9b055838adfa6bc` |
| `execution-plan-phase-3.md` | `6129aaa83342671766876ceb6ac93f5d0e2b8568fd41621b8bd0345efa77aade` |
| `protocol-phase-3.md` (hashed only) | `7ae0707f895f39dee4e4ec8e5c3b92bafac28c6c583750fa7875205f65490fb3` |

**This report:** a file cannot hold its own SHA-256; the reviewer computes it after the write and gives it to the
Owner in the closing message, with the path.

## 7. Open questions for the Owner

- S32p-3: should a mask tool exit two (a result file missing) stop the work before the next run?
- S32p-5: is the hygiene test's read of the never-read files inside the test process accepted as contained?
- Whether a hygiene case expects a folder that the copy does not export (the full view does not show it) is not
  knowable to the reviewer; P7-R already makes such a failure a stop.
