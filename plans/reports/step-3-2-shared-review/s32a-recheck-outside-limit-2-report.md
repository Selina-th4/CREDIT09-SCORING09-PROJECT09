# S32-a — second re-check outside the limit (OD-P3-107 item (8)): STEP 3.2 contract and plan, candidate r5 against r4, and the tools of §F.2

**Session clock (`date`, +07, 25/10/2026):** prompt SHA-256 checked at the start; file checks at 21:08:40; reads
stopped at 21:32:28, when I recognised S32a-22 (below) as a finding under OD-P3-107 item (3), and it was reported to
the Owner in chat at once; the Owner's decision of 21:38 (option A) allowed this session to write its two reports with
no further read; this report written from 21:41:53.
**Reviewer:** a fresh session that wrote none of the reviewed files and ran none of the earlier reviews or re-checks.
**Subject and order:** S32-a under OD-P3-107 item (1) and OD-P3-115; this is the second re-check outside the limit of
item (1), ordered by the Owner under item (8), with the scope of row OD-P3-125 (rows draft 10) and of the journal
entry of commit `382f7d180dea9860ec5c4ef638a19063f200cf90` (items 4 to 7: the reason, the exception, the scope and the
stop rule). It checks only the changes from candidate r4 to candidate r5 and the code of the tools of contract §F.2
with their self-test files, read and never run, and unchanged text where it bears on a MATERIAL or rule-4 issue.
Findings `S32a-n`; PV5 has its own report and IDs. Nothing here is decided, closed or downgraded by the reviewer; I do
not lift the stop on S32a-1, S32a-13, S32a-16, S32a-18 or S32a-22.
**Prompt:** `~/CREDIT09-local-drafts/step32-contract-r5/recheck-outside-limit-2-prompt-draft-01.md`, SHA-256
`9d0e76194cb2c06b977f18a50a82af2bfd00488e9fc86c6ddb3a3cfee1165c2b`, equal to the value the Owner gave at 21:04 +07.
The Owner's message of 21:04 filled `<out-of-limit entry commit>` = `382f7d180dea9860ec5c4ef638a19063f200cf90`, stated
the intended blanks (the date in line 9 of protocol draft 06; the `<commit of …>` places in OD-P3-121, OD-P3-124 and
OD-P3-125 of rows draft 10), repeated that the tools are read and never run, and gave a stricter command list (allowed:
`shasum`; reading the files of the prompt, the tools as text only; `diff`, `grep -n`, `sed -n`, `wc`, `tail`, `date`,
`cut`, `tr`, `grep -c`, `grep -v`, `echo`; `git log -1` and `git diff --quiet`; `mkdir step32-contract-r5/review` and
the two reports; denied: any command with `python`, `python3` or `selftest`; `__pycache__`, `src/`, `tests/`, `data/`,
`loading.py`, `requirements.txt`, the `rtk` tee folder; `pytest`, `git archive`, `*`, `find`, `ls`; writing any other
file). The Owner's decision of 21:38 +07 is quoted under "Stop".

## SHA-256 checks (`shasum -a 256 -c` on a list given by `echo`, each file by its full path; all under `~/CREDIT09-local-drafts/`)

| File | SHA-256 (expected = recomputed) | Result |
|---|---|---|
| `step32-contract-r5/execution-contract-candidate-r5.md` | `e849d1d731c4825fc154d80ecb52bc08b105b9b4d3f77577af3bfb3d88c3c82f` | OK |
| `step32-contract-r5/execution-plan-candidate-r5.md` | `2ef38bd45133693e93cd6324919461ec2cb987729c5b92d56b092366eb30e7c5` | OK |
| `step32-contract-r5/tools/mask_inner.py` | `ce4d7bd97ad32c2bb599f272e08e4074be03b409409524808f7f7db6145602e0` | OK |
| `step32-contract-r5/tools/structure_view.py` | `05d140b496d6c1e2a2e9de02625f81e59cbbeeac94f825546a4aedbfd4e1e73e` | OK |
| `step32-contract-r5/tools/test_results_table.py` | `9c1516bc25ad97c61594af125f201e86184cdd4fe6f9c0f9cf221e6ec165deb7` | OK |
| `step32-contract-r5/tools/selftest.py` | `afb7830309aaed5ea8f0e36722aadf525af873613a352a1df54e0d9363a4069a` | OK |
| `step32-contract-r5/tools/selftest_synthetic_module.py` | `1a06b23a71e600048c676f7c0dab88dec01f209680ac8151ef8831bac2bc1c31` | OK |
| `step32-contract-r5/tools/selftest_synthetic_junit.xml` | `fb246b6983fbb175a0f815731a589cbd98f9d89c7df7e0933177ce222b0c43c3` | OK |
| `step32-contract-r5/tools/selftest_malformed_junit.xml` | `9ae01b8714e00e4cbfbbabca471c70e2662b76bb6b10ed640321c29771956e2b` | OK |
| `step32-contract-r5/tools/selftest_bad_syntax.py` | `20e9f63ee78a0096e5edfe099fb30fd2f90b7e2f47ee00f8c80c5017d3037473` | OK |
| `step32-contract-r5/tools/selftest_bad_encoding.py` | `372f78b76d8cafd692b02a7e8ad1d6fbc9b8a8f3acd9ac286862b15fd60c5437` | OK |
| `step32-contract-r5/tools/selftest_bad_encoding.txt` | `c758bf2b7944128cc4f16f24a284d0d6274da6a12a07af89d4fb738444524fb0` | OK |
| `step32-contract-r5/tools/selftest-results-2026-10-25.txt` | `2f458617feeda454e44856dc73df00682a930afcefa9e7e43ce6dbc8eddde901` | OK |
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-11.md` | `375c89406b0c0111a9e75015e84dd8c5302287c76ad33841da5d23e034160bd7` | OK |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-10.md` | `68c8e88c30bcb0cf9eeee7b4573fc6a8667468382d66683b0508c1e6e48d88df` | OK |
| `step32-contract-r5/findings-handling-table-draft-05.md` | `6a8d7dc625633c28332e1e434be2849c974f201e645a824d33599bdd5b31edd5` | OK |
| `step32-contract-r4/execution-contract-candidate-r4.md` | `6cb53eb902a56c84b94e8473a7c925687851240dfc1e889bff612390c2a00a05` | OK |
| `step32-contract-r4/execution-plan-candidate-r4.md` | `9e915cbf778a8d98d3759f55047a0efa295dde8af5316b70468ddd77baf85b01` | OK |
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-10.md` | `9c28f410c64e9fb4ef267684942fb7c2fe575856efc8cec2d7e03d26192c4737` | OK |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-09.md` | `ab569131493985a79382855a625ebcbcfb87743ac5c8881d9cf2fa779f831904` | OK |
| `step32-protocol-v5-r1/protocol-phase-3-v5-draft-06.md` | `110fb77f86976d11d9f1195ad8e2ca63e13dd31f73a71a5ec0abcc12bea88996` | OK |
| `step32-contract-r4/review/s32a-recheck-outside-limit-report.md` | `88f8373aeb099f36fef55d694a07bce0d8abdd1379fd401307fed5e6bc0ead3f` | OK |
| `step32-contract-r4/review/pv5-recheck-outside-limit-report.md` | `a4254b20d70088eb78879a07b436de19d2fa5c17d226b2dc2723715c47249ba7` | OK |

Repository (read-only), `git log -1 --format=%H --` and `git diff --quiet HEAD --` (exit 0, "clean", for each): journal
`382f7d180dea9860ec5c4ef638a19063f200cf90` (equal to the Owner's fill-in); PHASE 3 plan
`884e7dc798d7bafe23ef024a64d115836f8abdb4`; protocol `42b080e39ebba114bed1104bac413bcdab994fd9`; STEP 3.1 contract
`7c79cc530264fd67ba5d4e4490811565eb8606e8`; `docs/17-phase-3-intake.md` `4bd5b9ffa1981e42a181eb81749e24812686bdd5`;
`README.md` `5ef25a0c39bfce5f58743a1458cfac48453f7204`.

## Verdict

**NOT READY FOR AG-0.** S32a-18 **PARTLY RESOLVED**: design M-C with M-A inside is in place in the contract and the
plan at every location the prompt names, and the tools follow it in most respects, but the inner mask does not apply
its own rule to every number it covers (S32a-22). S32a-1 and S32a-13 **PARTLY RESOLVED**: the element "every integer of
four or more digits in any form" of decision 4 of 04:24 +07 is still not met in full (S32a-22). S32a-19 **RESOLVED**
(designs R-B and R-C in place as decision 9 states). S32a-20 **RESOLVED** (decision 10). S32a-21: points (a), (b),
(d) and (e) handled; point (c) given a method that does not follow the reviewer's remedy and cannot detect what it is
meant to detect (S32a-25). Scope of r5: every hunk belongs to S32a-18 to S32a-21 or a reference they need, but inside
the S32a-18 hunks the scope of G-1 to G-3 and the set of calls the view shows go beyond decision 8 (S32a-23). New: one
MATERIAL finding marked rule-4, **S32a-22**, a finding under OD-P3-107 item (3), reported to the Owner at 21:32 +07;
three NON-MATERIAL findings, **S32a-23**, **S32a-24** and **S32a-25**; one OBSERVATION, **S32a-26**. S32a-22 is a new
MATERIAL finding in the protection of outputs: item 7 of the journal entry of commit `382f7d1` applies (STEP 3.2 stops,
no sixth candidate is made, and the Owner chooses between design M-B and moving the sensitive constants out of `src/`).

## Check 1 — S32a-18 in the contract and the plan (decision 8 of 20:30 +07, journal lines 3601–3615)

| Location | r5 | Result |
|---|---|---|
| §0 | line 66, "existing code is read only through a structure view built with `ast` …; a test run is shown only as a table of outcomes built from pytest's machine-readable report, never as console output; every other output and every record taken from such output goes through the inner mask M-A, defined by rule; no raw copy is kept"; line 67 (pytest output) | in place (wording point "shows no literal value": S32a-23 (b)) |
| §E never-read rule | lines 228–233: every copy of `src/loading.py` "except through the structure view (G-1)"; every existing file under `src/` and `tests/` "read only through the structure view of §F.2 (S32a-13, S32a-18)" | in place |
| §E command and `--junitxml` | lines 234–244: `--junitxml=<copy>/pytest-tmp/report.xml -q --tb=no -rN --disable-warnings <node IDs> > /dev/null 2>&1`, then `test_results_table.py <copy>/pytest-tmp/report.xml`; "The console output is discarded and never shown; the outcome is shown only as the results table of §F.2, built from the JUnit report, which the implementer never opens directly" | in place (points: S32a-26 (c), (e)) |
| §E proof | lines 259–265: the module-level statements of the import closure and the fixtures "read for file access through the structure view (§F.2)" | in place as text (fitness of the view for it: S32a-24) |
| §F "Must not read or open" | line 280: `src/loading.py` and every existing file under `src/` or `tests/` "except through the structure view of §F.2"; "the console output of a test run and the JUnit report, except as the results table of §F.2; any other file a test writes in the pytest base folder, except through the inner mask of §F.2" | in place |
| §F.1 common rules | lines 299–302: L-4, L-5 and L-7 "read only through the structure view of §F.2 (… 20:30 +07, S32a-18)" | in place (L-4 scope conflict: S32a-23 (a), S32a-24) |
| §F.2 items 1 to 5 | lines 306–339: the view (item 1), the table (item 2), M-A by rule (item 3), every other output and record through M-A (item 4), the self-test (item 5) | in place, with two departures from decision 8: item 1 names "the file, path, environment and process calls with their arguments" where decision 8 names "the calls that access files" (S32a-23 (c)); item 3 puts "for example" before the magnitude list, which decision 8 gives without it (S32a-26 (h)) |
| G-1 to G-3 | lines 346–348: "only through the structure view above" | in place as to the tool; scope changed beyond decision 8 (S32a-23 (a)) |
| M2 (M3 to M6 "as M2") | line 197: "the results table of §F.2 for the node IDs run in the copy of the Pha's commit" | in place |
| M9 | line 204: "the exact command as executed, the exit code and the results table of §F.2 with its total line; the console output is never shown" | in place |
| M10 | line 205: reads through the structure view; "no console output of a test was shown, every test outcome was shown only as the results table, every other output and record named in §F.2 went through the inner mask, and no raw copy was kept"; the tool commands checked at Pha 0 | in place (method point: S32a-25) |
| M13 | line 208: the results table of §F.2 | in place |
| §G | lines 357–361 | in place |
| §Q | lines 389–394: a read not through the view, "a tool error that showed content", "a console output of a test shown", an output or record without the inner mask, "a test command or a command of the tools of §F.2 rewritten by the `rtk` hook" | in place |
| U-8, U-5 | line 456 (the three tools with `selftest.py` and its synthetic files; run only on them before AG-0; the Owner reruns the self-test at AG-0); line 453 | in place (citation point: S32a-26 (b)) |
| OD32-9, OD32-2 | line 471, "the pytest command of §E with its JUnit report; the outcomes shown only as the results table of §F.2 (Owner, 04:24, 19:13 and 20:30 +07, for the rule)"; line 464 | in place |
| Plan | §1 lines 13–15; §2 lines 19–32 ("every read of an existing file under `src/` or `tests/` through the structure view"; "their outcome shown only as the results table"); Pha 0 line 38; Pha 4 line 42 ("the structure-view read G-1"); Pha 7 line 45; §6 lines 77–79 | in place (wording point "shows every literal only as its type": S32a-23 (b)) |

The r4 wording of the mask ("one mask", "the whole output, node IDs and the summary line included, … through the
mask", "masked node IDs") is gone from every place it stood (diff r4 → r5, hunks at r4 lines 60, 187, 218, 266, 287,
321, 341, 352, 402, 426).

## Check 2 — S32a-18 in the tools (read as text; nothing run)

### `structure_view.py`

- **What it shows.** The kind of each module-level statement (lines 151–153); imported names, split by import time
  and inside functions (lines 114–123, 156–157); called names, split the same way (lines 125–131, 158–159); the calls
  whose last name, after alias resolution (lines 68–78, 127–128), is in `ACCESS_NAMES` (lines 14–22), with their
  arguments (lines 132–137, 160–161); and an "environment access" line listing every attribute access named `environ`
  (lines 140–145, 162). The last line and part of `ACCESS_NAMES` go beyond the four kinds of decision 8 (S32a-23 (c)).
- **Literals.** Shown only as their type through `_dotted` (lines 42–43) and `_argument` (line 51), except a `str`
  constant that is an argument of an access call (lines 48–50) and the constant parts of an f-string argument (lines
  52–59), which pass through the inner mask; a formatted value shows only `{name}` (line 58). Assignment targets and
  values, function and class names, parameters and decorator keywords are never shown. A docstring appears only as the
  statement kind `Expr`; comments are not in the syntax tree. **As decision 8 requires, apart from S32a-23 (b).**
- **Never runs the file.** `ast.parse` only (line 150); `_load_mask` executes `mask_inner.py`, the tool's own file
  (lines 25–30). **Yes.**
- **Fails closed.** A wrong argument count, a read, decode (line 172), parse or mask error prints a fixed text on
  standard error, nothing on standard output, and exits 2 (lines 166–178); the mask's own error (mask_inner.py lines
  92–93) is raised inside `build_view` and caught. **Yes.**
- **Masking.** Each string argument is masked (line 50) and the whole view is masked again (line 163); since the
  digit-run rule joins digits across separators of any length, digits split between two arguments are joined again by
  the second pass. **Yes, with the defects of the mask itself (S32a-22).**
- **Inputs that pass unmasked:** any string argument of an access call or any identifier holding a form of S32a-22.
- **Fitness:** narrower than L-4 and the §E proof need (S32a-24).

### `test_results_table.py`

- **What it shows.** The position as a letter code (lines 26–32; 1 → A, 27 → AA, 702 → ZZ), `classname::name` with
  the part from the first `[` removed (line 51), and the outcome from the child tags only (lines 35–43); a total line
  (line 56). Messages, tracebacks, captured output and properties are never read. The whole table passes through the
  inner mask (line 57). **As decision 8 requires.** `classname` is the dotted module path (and class), not a file
  path; that meets "`file::function`" in substance [I].
- **Fails closed.** Any read, parse or mask error prints nothing on standard output and exits 2 (lines 60–70). **Yes.**
- **Points:** the order is that of the report, not of collection (S32a-26 (d)); a report left by an earlier run is
  not detected (S32a-26 (c)).
- **Inputs that pass unmasked:** a class or test name holding a form of S32a-22.

### `mask_inner.py`

- **By rule, as decided:** rule 5 (lines 40–84): a digit is any character of category Nd (lines 40–41); a separator
  is any character that is not a letter or a number (lines 44–46), white space and format characters included; a run
  continues across a separator run of any length (lines 62–69); a run with four or more digits is replaced (lines
  76–84). Rule 1 (line 32): scientific notation of any digit count, Unicode minus included. Rule 2 (line 33): `0x`,
  `0o`, `0b` integers with underscores. Rule 3 (lines 34–35): `**`, `^` and superscript powers with an optional
  multiplier. Rule 4 (line 36): a number followed, with or without white space, by `k`, `K`, `M`, `B`, `G` or `T` and
  any letters after it, or by one of 19 words (lines 28–29), case-insensitive, at a word end. Every example of decision
  8 (k, K, M, B, G, thousand, million, billion, nghìn, ngàn, triệu, tỷ) is handled. The command form fails closed (lines
  97–107).
- **Not by rule:** rules 1 to 4 run before rule 5 and replace only the part they match; the number part of rule 4 is
  a list of separators; the magnitude part is a list; the final check repeats the run definition of rule 5 (S32a-22).

### `selftest.py`

- **Classes.** Separators (lines 50–56, 74–75): every ASCII punctuation character (32), every character for which
  `str.isspace` is true (29 in Python 3.12 [I]) and 26 other characters, four cases each: 87 × 4 = 348. Decimal digits
  (lines 59–67, 76–78): every block of ten consecutive Nd characters with decimal values 0 to 9, three cases each; 68
  blocks [I, Unicode 15.0 in Python 3.12 has 680 Nd characters] × 3 = 204. Strings, comments and names 8; scientific 8;
  non-decimal 7; powers 8; magnitude 30, among them forms outside the example list (`6 T`, `9 TB`, `4 trillion`,
  `2 lakh`, `1 crore`, `4 tr`, `3 tỉ`, `1.2 GiB`, `5 Mbps`); 10 short forms that must stay unchanged (line 113).
- **Reference list-only mask** (lines 94–98): run on the same cases; the check (lines 120–122) requires at least one
  miss in the separator, digit, power and magnitude classes. By reading the regular expressions, the misses are
  separators 327, decimal digits 201, strings 0, scientific 2, non-decimal 2, powers 8, magnitude 28, as recorded. The
  reference knows no magnitude example and no power form, so the misses in those two classes do not by themselves tell
  a rule from the decided list (S32a-26 (f)).
- **View and table cases.** 20 forbidden and 20 expected strings plus the exit status and a file that only running
  the synthetic module would create (lines 127–139): 42; by reading the view code against the synthetic module, every
  expected string is produced and no forbidden string is. Table: the exact expected lines and 13 forbidden strings plus
  the exit status and the letter codes (lines 146–163): 15; recomputed by reading. Fail-closed cases: invalid UTF-8 and
  a missing file for the mask; a syntax error and invalid UTF-8 for the view; a malformed report for the table.
- **Not covered:** no case in which rule 1, 3 or 4 matches the last group of a grouped number; no magnitude case
  whose number part uses a separator outside `[.,'_\s]`; no lowercase `m` or `b`, no plural `lakhs` or `crores`, no
  `hundred`, `trăm` or `vạn` (S32a-22). No case of the forms that design R-C must leave unchanged (S32a-26 (a)).

### Synthetic files

`selftest_synthetic_module.py` (24680, 1 357, 31337, 123_456, 4.2e5, 0x1E240, 98 765, 13579, 86420, 3600, 97531, 11111,
22222, 500_000, 77_777), `selftest_synthetic_junit.xml` (12.345, 123456, 24680, 13579, 97531, 11111, 22222, 20261,
33333, 44444), `selftest_bad_syntax.py`, `selftest_malformed_junit.xml` and the two invalid-UTF-8 files (each 12345,
the latter two with `x = 1` or `rows` around invalid bytes; read as printable characters only). Every value is a
digit pattern, a repeated digit or a round number, and none carries a project field name. Whether any coincides with
a protected value is not checked, by design: the reviewer may not know protected values.

### Recorded result

`selftest-results-2026-10-25.txt` (17 lines, Python 3.12.4, verdict PASS): its case counts (348, 204, 8, 8, 7, 8, 30,
10, 42, 15) and its reference misses equal what the code produces by reading. **Consistent with the code** [I, by
reading; nothing was run, as the prompt requires].

### Every form, character or input found that passes the tools unmasked

Through `mask_inner.mask`, and so through every string argument and identifier of the view and every name of the table:

| Input (synthetic) | Output | Cause |
|---|---|---|
| `123 456¹` (footnote U+00B9) | `123 <MASKED>` | rule 3 matches `456¹`; the token's letters cut the run |
| `123,456²` | `123,<MASKED>` | rule 3 |
| `123,456^2` | `123,<MASKED>` | rule 3 |
| `123_456e0` (a valid Python float literal) | `123_<MASKED>` | rule 1: its number part takes only `.` or `,` |
| `123 456e0`, `123'456e3` | `123 <MASKED>`, `123'<MASKED>` | rule 1 |
| `123’456 MB` (U+2019) | `123’<MASKED>` | rule 4: its number part takes only `[.,'_\s]` |
| `123٬456 GB` (U+066C) | `123٬<MASKED>` | rule 4 |
| `2.5m`, `1.2b`, `1.2bil`, `1.2 mln`, `1.2 bln`, `1,2 mio`, `1,2 mrd` | unchanged | lowercase suffixes outside the list |
| `2 lakhs`, `3 crores` | unchanged | the plural is not in the list and the word-end check rejects `lakh` + `s` |
| `12 hundred`, `3 trăm nghìn`, `30 vạn`, `1.2万`, `3亿` | unchanged | words outside the list |
| `¹²³⁴`, `₁₂₃₄`, `①②③④` | unchanged | category No: neither a decimal digit nor a separator (outside decision 8's definitions) |
| `123ʼ456` (U+02BC, a letter) | unchanged | a letter splits the run (outside decision 8's definitions) |

Known residuals of design M-A, named in the r4 report (lines 171–173) and not counted as new: numbers spelled out in
words, hexadecimal values without the `0x` prefix (for example `C350`, `#C350`, `&#xC350;`), and encoded values.

## Check 3 — S32a-18, S32a-1 and S32a-13

- **S32a-18 — MATERIAL, rule-4 — PARTLY RESOLVED (not resolved in full).** Resolved: the rule now names magnitude
  forms and every decided example is handled; "inside a string" is held by the self-test (strings class); the classes
  are bounded (separator and digit defined by category and applied by class in rule 5); the self-test covers every
  ASCII punctuation character, every white-space character and every decimal-digit block, and a list-only reference
  fails it. Not resolved in full: point (a), magnitude forms, is met only when the number part uses `.`, `,`, `'`, `_`
  or white space between groups, and only for the suffixes and words of the tool's list; point (b), the verification of
  the rule, does not reach the composite forms of S32a-22. The root cause that item 4 of the entry of commit `382f7d1`
  names, "a mask built as a deny-list", remains in the magnitude part of M-A, which can only be a list.
- **S32a-13 — MATERIAL, rule-4 — PARTLY RESOLVED (not resolved in full).** Decision 4 of 04:24 +07: "The mask removes
  every integer of four or more digits in any form". Under r5 the free text of existing code is no longer shown, which
  closes most routes; but in the text that still passes M-A (string arguments of access calls, identifiers, test names,
  logs, files in the pytest base folder, records), an integer of four to six digits written in a form of S32a-22 (a)
  keeps up to three leading digits, and the forms of S32a-22 (b) pass whole.
- **S32a-1 — MATERIAL, rule-4 — PARTLY RESOLVED (not resolved in full).** The remaining part named at the re-check
  outside the limit was S32a-18; S32a-18 is partly resolved and S32a-22 is the part that remains.
- I do not lift a stop and I do not close a finding: only the Owner does (OD-P3-107 items (4) and (5)).

## Check 4 — S32a-19, S32a-20 and S32a-21

| Item | Decision | Where in r5 | Result |
|---|---|---|---|
| S32a-19, R-B | M13 compares the two copies with a command that answers only same or different (`cmp` or `diff -rq`), no list of SHA-256 values; the Owner computes the SHA-256 of a proof when accepting it (decision 9) | M13 line 208; §E proof lines 263–265 ("naming the proof's SHA-256, which the Owner computes at acceptance (… 20:30 +07, S32a-19, design R-B)"); plan Pha 9 line 47; §R.1 line 417 unchanged | in place |
| S32a-19, R-C | the new tests of S8 and of the library checks record only forms the mask leaves unchanged: pass or fail; the exponent of the smallest power of ten covering the largest difference; "above 1e-9: yes or no"; peak memory as a ratio to the §6.5 estimate; R-A and R-D not used | §A item 4 lines 129–130; §A item 5 lines 133–136; M7 line 202 and M8 line 203 ("in the forms of §A item 4/5"); plan Pha 5 and Pha 6 lines 43–44 | in place (format point: S32a-26 (a); trail point: S32a-26 (g)) |
| S32a-20 | Base, §B item 2 and U-1 name OD-P3-114 to OD-P3-125 (decision 10) | Base line 35 ("the rows OD-P3-114 to OD-P3-125"); §B item 2 lines 164–166 ("OD-P3-116 to OD-P3-125 committed with version 5"); U-1 line 449; plan §1 line 13 and §2 line 23 | in place; **RESOLVED** |
| S32a-21 (a) | plan §6 no longer gives the r3 definition | plan lines 77–79 | handled (wording point: S32a-23 (b)) |
| S32a-21 (b) | M2 to M8 and M13 name the masked form | M2 line 197, M13 line 208 | handled |
| S32a-21 (c) | name the method; the reviewer's remedy: "a marker that the command itself prints, such as its argument list, compared with the record" (r4 report lines 261–262) | §E lines 244–247; plan Pha 0 line 38: each command first run with `/bin/echo` in front | **not handled as the reviewer's remedy** (S32a-25) |
| S32a-21 (d) | a parametrised test is selected by file or function | §E lines 242–244; U-3 line 451 | handled |
| S32a-21 (e) | the findings table corrected | findings table draft 05 | handled (its own points: S32a-26 (i)) |

**S32a-19 — NON-MATERIAL — RESOLVED** as decision 9 states.

## Check 5 — scope of r5 (OD-P3-125), `diff -u` r4 → r5

Contract, 14 hunks (r4 line numbers): 1 (title, status, stop lines; S32a-18 and the closure of S32a-16 and S32a-17);
29 (Base, S32a-20; "Plan"; "Decision rows applied" + OD-P3-125; §0 heading; §0 "Tier B"; §27.2 row "rows draft 10");
60 (§0 "Reads and outputs" and "pytest output", S32a-18; OD-P3-123 row "draft 10"); 122 (§A items 4 and 5, R-C); 156
(§B item 2, S32a-20; item 7, S32a-18); 187 (M2, S32a-21 (b); M7 and M8, R-C; M9, M10, S32a-18; M13, R-B); 218 (§E
never-read rule, command, proof: S32a-18, S32a-21 (c) and (d), R-B); 266 (§F "Must not read or open", S32a-18); 287
(§F.1 common rules, §F.2 items 1 to 5, G-1 to G-3, S32a-18); 321 (§G, S32a-18); 341 (§H item 2, the tools); 352 (§Q,
S32a-18); 402 (§T; U-0, U-1, U-3, U-5, U-8); 426 (OD32-2, OD32-9). Plan, 3 hunks: status, §1, §2, Pha 0, Pha 4 to 7 and
Pha 9 (one hunk, lines 1–50); the AG-0 commit line (line 61); §6 (line 72); word diffs of Pha 0 and Pha 4 show only
the tool commands, the `/bin/echo` method, the `--junitxml` check and "structure-view read". Every hunk belongs to
S32a-18 to S32a-21 or a reference they need, and matches the "Scope of candidate r5" list of the findings table
(draft 05 lines 36–42), **except two changes of substance inside the S32a-18 hunks that decision 8 does not require
and the list does not name**: the scope of G-1, G-2 and G-3 (r4 lines 312–314 → r5 lines 346–348) and the set of calls
the view shows (§F.2 item 1, r5 line 314) (S32a-23).

## New findings

### S32a-22 — MATERIAL — rule-4 (data protection, the Holdout size) — OD-P3-107 item (3) — the inner mask applies its digit-run rule after the other rules, so a grouped integer whose last group matches rule 1, 3 or 4 keeps its leading digits; its final check cannot see this; its magnitude part is a list

- Check: 2, with check 1 (§F.2 item 3, r5 lines 322–327).
- First noticed while reading the tool code (`mask_inner.py` was the first tool file read, after the file checks of
  21:08:40); recognised as a finding under item (3) at 21:32:28, after checking the definition of OD-P3-107 item (4);
  reported to the Owner in chat at once. At 21:38 +07 the Owner applied the stop under item (3) to S32a-22 with the
  same scope as S32a-1, S32a-13, S32a-16 and S32a-18. No tool was run in this session; nothing under `src/` or `tests/`
  was read; no copy exists.
- Location: `step32-contract-r5/tools/mask_inner.py` lines 21, 27, 31–37, 44–46, 87–94; contract r5 §F.2 item 3
  lines 322–327 and item 5 lines 331–336; `selftest.py` lines 74–75, 86–89.
- Evidence:
  - (a) **Order and fragmentation.** `mask` applies rules 1 to 4 first (lines 89–90) and rule 5 afterwards (line 91).
    Each rule replaces its match with `MASK = "<MASKED>"` (line 21), whose characters are letters, and a letter is
    not a separator (lines 44–46), so the token ends a run. The number parts of the other rules are narrower than the
    run of rule 5: rule 1 takes only `.` or `,` between mantissa groups (`_NUM`, line 27); rule 3 takes a bare `\d+`
    (lines 34–35); rule 4 takes only `.`, `,`, `'`, `_` or white space (line 36). When one of them matches only the
    last group of a grouped number, the leading group is left as a run of at most three digits, which rule 5 keeps.
    Forms: `123 456¹` → `123 <MASKED>`; `123,456²` and `123,456^2` → `123,<MASKED>`; `123_456e0` (a valid Python
    float literal) → `123_<MASKED>`; `123 456e0` → `123 <MASKED>`; `123’456 MB` (U+2019) → `123’<MASKED>`; `123٬456 GB`
    (U+066C) → `123٬<MASKED>` [I, by reading the regular expressions; not run]. This contradicts §F.2 item 3, "It removes
    every run of digits joined by separators that holds four or more digits", and the module's own docstring (lines
    10–14).
  - (b) **Magnitude forms outside the tool's list.** The magnitude part (lines 28–29, 36) is a list: uppercase `K`,
    `M`, `B`, `G`, `T` and lowercase `k`, and 19 words. Forms that pass whole: `2.5m`, `1.2b`, `1.2bil`, `1.2 mln`,
    `1.2 bln`, `1,2 mio`, `1,2 mrd`, `2 lakhs`, `3 crores`, `12 hundred`, `3 trăm nghìn`, `30 vạn`, `1.2万`, `3亿`.
    Decision 8 gives its list in parentheses without "for example" (journal line 3613); r5 §F.2 item 3 adds "for
    example" (line 326). Whether these forms are inside the decided rule is the Owner's reading; under r5's text they
    are.
  - (c) **The final check is not independent.** Lines 92–93 recompute the runs with the same `_digit_runs` that
    `_mask_runs` has just applied (line 91); replacing a run only adds letters, which end runs, so the check cannot
    find a run of four or more digits and cannot see the fragments of (a). The docstring's "an error is raised if a
    run of rule 5 is left" (line 14) is true only in that empty sense.
  - (d) **The self-test does not hold these forms.** No separator case has a trailing exponent, superscript or
    magnitude (lines 74–75); every magnitude case either has three digits or fewer with a listed separator or has four
    or more digits (lines 86–89); none uses lowercase `m` or `b`, a plural `lakhs` or `crores`, `hundred`, `trăm` or
    `vạn`. A mask with this defect passes it, as the recorded PASS shows.
  - (e) **Outside decision 8's definitions** (named for the Owner; not the basis of the classification): characters
    of category No (superscript and subscript digits, circled digits) are neither decimal digits nor separators, so
    `¹²³⁴` passes; a letter used as a group separator (U+02BC `ʼ`) splits a run, so `123ʼ456` passes whole.
- Exposure: under r5 the inner mask is the only protection of the string arguments of access calls and the
  identifiers in the view (§F.2 item 1), of the class and test names in the table (item 2), and of logs, files a test
  writes in the pytest base folder and every record taken from such output, evidence 18, `docs/18` and the day's
  decision sheets included (item 4). The forms Python and common libraries produce by default (the text of an `int` or
  a `float`, the `,` and `_` format options, scientific notation, the units `k`, `M`, `G` of progress bars) are masked
  [I]; the forms above need hand-written text, a footnote, a locale that groups with U+2019 or U+066C, or a lowercase
  magnitude suffix. Whether an existing file under `src/` or `tests/` writes such a form is [UNVERIFIED]: those files
  may not be read; `README.md` line 124 places "SEED + mọi hằng số" in `src/config.py` and line 138 has `tests/` as
  "gương của src/" [V]. No value has been shown: the tools ran only on synthetic files [V: the recorded result; journal
  entry of commit `382f7d1`, item 11 and "Activities of the implementer"].
- Effect: a value on the never-output list of `OD31-20` (G-1 line 346: "absolute row counts on the never-output list")
  written in a form of (a) would show up to its three leading digits, and a form of (b) would show whole, in the
  implementer's view and in evidence 18, which is committed and reaches `main` (§R.1 line 421). A finding that can
  affect data protection, the Holdout included: rule-4 (OD-P3-107 item (4)), classed MATERIAL; it is the remaining part
  of S32a-18, S32a-13 and S32a-1. The four-digit threshold is the Owner's decision and is not re-opened.
- Consequence fixed in advance: item 7 of the journal entry of commit `382f7d1` (row OD-P3-125): "If that re-check
  finds a new MATERIAL finding in the protection of outputs, STEP 3.2 stops, no sixth candidate is made, and the Owner
  chooses between (i) design M-B, removing every digit, and (ii) moving the sensitive constants out of `src/` at a
  separate maintenance checkpoint."

#### Remedy options for S32a-22 at design level (the Owner's request of 21:38, item (5))

Root cause: the inner mask is a sequence of independent substitutions over free text. Rules 1 to 4 replace part of a
number before the run rule sees it, rule 4 keeps its own list of separators, and the final check uses the same run
definition, so nothing checks the result against the input. The magnitude part can only be a list, because magnitude
suffixes and words are not a character class.

| # | Design | What it changes | Effect on R-C (decision 9) | Residual risk |
|---|---|---|---|---|
| (i) | **M-B, digit-free inner layer** (item 7, option (i)) | every digit is removed, with no threshold, from every output and record that §F.2 items 1, 2 and 4 cover; to close (e), "digit" would mean every character with a numeric value (categories Nd, No and Nl), not only Nd; rules 1 to 4 then serve only letter-bearing forms; the self-test can be exhaustive over the class; the views of M-C stay | R-C as decided becomes impossible: the exponent (for example `-10`) and the ratio (for example `0.85`) carry digits and are removed, so the S8 evidence for UD-17 and the §6.5 ratio cannot be recorded through the mask; R-C would need a digit-free encoding (for example a fixed word or letter code per exponent and per ratio band), fixed before AG-0, or a route through designs R-A or R-D, which decision 9 rejected | numbers spelled out in words, hexadecimal without `0x`, encodings; every number is lost from those outputs (the totals of the results table, versions, dates, SHA-256 values and commit IDs in the decision sheets, of which only letters remain); the four-digit threshold of decisions 4 and 6 is replaced, which is the Owner's |
| (ii) | **Sensitive constants moved out of `src/`** at a separate maintenance checkpoint (item 7, option (ii)) | the values on the never-output list are moved from `src/` (by `README.md` lines 124 and 147, the constants are declared in `src/config.py`) to a place that no STEP 3.2 command reads and no copy contains (for example an Owner-only file read at run time from outside the repository); the tools of r5 stay as they are | none: R-C works as decided; S32a-26 (a) still applies | the move must reach every copy of such a value: `tests/` mirrors `src/` (`README.md` line 138), and checks in `src/loading.py`, test expectations, comments and docstrings may hold values [UNVERIFIED: none of these may be read by the implementer or the reviewer], so its completeness can be confirmed only by someone allowed to read them (the Owner); a value written in a form of S32a-22 in a log message of existing code would still reach M-A; it changes closed code, so it needs its own contract, review and commit, and the time is outside the 4.95 days; the values stay in the history of earlier commits, which the path-list copies of later commits do not export [I] |
| (iii) | **Narrow correction of M-A** (not among the options of item 7; listed for completeness) | apply the run rule first, or widen every match of rules 1 to 4 to the whole run it touches as rule 5 defines it; use rule 5's separator class in the number part of rule 4; make the final check independent (for example: no digit left between separators next to a `MASK` token, or the digit count of every input run compared with the output); add lowercase `m` and `b`, `bil`, `mln`, `bln`, `mio`, `mrd`, plurals, `hundred`, `trăm`, `vạn` and the CJK units if the Owner reads the list as open; add the composite forms of (a) and the forms of (b) to the self-test | none | the residuals of M-A (magnitude forms nobody listed, words, letter-only hexadecimal, encodings, and the No/Nl numerals unless added); it changes the tools after this re-check, which item 7 does not provide for, so it would need the Owner's own route, order and a further check |
| (iv) | **(ii) with M-A as it is, or as in (iii)** | the protected values leave `src/`, and the mask stays as a second layer | none | as (ii); M-A then protects only values that the move did not reach |

Interplay with R-C: R-C exists only because M-A leaves short numbers unchanged. Under (i) no numeric R-C form survives,
so the evidence for UD-17 needs a new digit-free encoding or a decision on R-A or R-D, which reopens a rule-4 question
(the r4 report, lines 227 and 232–233). Under (ii), (iii) and (iv) R-C stays as decided, with the format limits of
S32a-26 (a).

Reviewer's note (not a decision): (i) closes the classes of (a), (b) and (e) at once if "digit" covers No and Nl,
but it removes R-C as decided; (ii) leaves R-C intact and takes the protected values away from what the tools read,
but only the Owner can confirm that the move is complete. The choice is the Owner's under item 7.

### S32a-23 — NON-MATERIAL — the view and r5 show more than decision 8 and the earlier scopes name, without a label

- Check: 1 and 5 (text new in r5: G-1 to G-3 lines 346–348; §F.2 item 1 lines 311–316; §0 line 66; plan §6 lines
  77–79).
- Location and evidence:
  - (a) **G-1 to G-3 scope.** `OD31-20` (STEP 3.1 contract line 763) granted "the module-level statements only of
    `src/pipeline/splits.py`, `src/config.py`, `src/pipeline/evidence.py` and `src/pipeline/staging.py`, never a function
    or method body", extended to `src/loading.py`, "with absolute row counts added to the never-output list". r4 G-1
    kept "module-level statements only, never a function or method body" (r4 line 312). r5 G-1 (line 346) drops it but
    still says "as `OD31-20`"; r5 G-2 drops "function bodies of" and r5 G-3 changes "the module-level statements of
    their import closure" to "their import closure". The view shows the called names inside functions and the access
    calls in function bodies with their string arguments (structure_view.py lines 94–103, 125–137, 156–161), so applied
    to `src/loading.py` it shows content of function bodies that `OD31-20` kept unread. L-4 (line 294) still states
    "module-level statements and those two signatures; no other function body", U-3 (line 451) still names "the bodies
    of `src/loading.py`" a forbidden read, and the common rules say "a read stops on content outside its scope" (line
    300): a view of an L-4 file shows content outside L-4's scope.
  - (b) **"Shows no literal value".** §0 line 66 ("which shows no literal value, comment or docstring"), G-1 line 346
    ("which shows no literal value") and plan §6 lines 77–78 ("shows every literal only as its type"). The view shows
    the `str` arguments of access calls and the constant parts of f-string arguments, through the inner mask
    (structure_view.py lines 48–50, 52–59, 132–135); §F.2 item 1 (lines 314–315) says so correctly.
  - (c) **Kinds beyond decision 8.** Decision 8: "the kinds of the module-level statements, the imported names, the
    called names and the calls that access files" (journal lines 3602–3605). r5 §F.2 item 1: "the file, path,
    environment and process calls with their arguments", attributed to the Owner's decision of 20:30 +07 without
    `[PROPOSED]`. `ACCESS_NAMES` (lines 14–22) includes process calls (`run`, `Popen`, `check_output`, `check_call`,
    `call`, `system`), environment calls (`getenv`, `putenv`, `get_env`) and names whose common use is not file access
    (`replace`, `copy`, `load`, `dump`, `save`, `stat`, `move`, `rename`, `touch`), so for example the string arguments
    of `str.replace` are shown, masked; and the view adds an "environment access" line (lines 140–145, 162).
- Effect: the extra content is names and strings passed through the inner mask; no literal of another type and no
  comment reaches the view. Its data-protection effect is the route of S32a-22 over a wider set of strings, including
  the function bodies of `src/loading.py`. The process and environment calls serve the proof of OD-P3-3 [I].
- Why NON-MATERIAL and not rule-4: the added exposure has no mechanism of its own; it is bounded by S32a-22 and ends
  with its remedy; the change is one of scope and labelling. A widening of a boundary that the Owner set (`OD31-20`) is
  the Owner's to accept; the Owner may raise the classification.
- Remedy proposed: either a module-level mode of the view used for G-1 and L-4, with the text of r4 restored ("module-
  level statements only, never a function or method body"), or the Owner's explicit decision on the wider G-1 to G-3
  scope with L-4 and U-3 aligned; `[PROPOSED]` on the extension of §F.2 item 1, or `ACCESS_NAMES` narrowed to file
  access; "shows no literal value" corrected.

### S32a-24 — NON-MATERIAL — the view cannot answer questions that L-4 and the §E proof require

- Check: 1 and 2.
- Location and evidence:
  - L-4 (line 294) is read for "the signatures of `load_development` and `access_scan`"; the view records no function
    name, parameter or default (structure_view.py lines 94–103 visit them but output nothing for them). M10 (line 205)
    runs `access_scan` on the new files, which needs its signature.
  - The §E proof (lines 260–262) names "their autouse and requested fixtures": fixture names are function names,
    requested fixtures are test parameters, and `autouse=True` is a keyword of a decorator call; none is shown;
    `pytest.fixture` appears only as a called name (lines 94–96, 125–131), and a `bool` would show at most as its type.
  - "every path a test opens and every glob root": a path built by a module-level assignment, for example
    `ROOT = Path(__file__).parent / "data"`, shows only `Path(__file__)`; the target name and the `/ "data"` outside the
    call are not shown (assignments are shown only as the kind `Assign`; `_argument` handles `/` and `+` only inside an
    access call's arguments, lines 60–62). Whether a path is relative to the copy or points into the repository cannot
    be read from the view.
- Effect: such questions go to U-3 or to the Owner (`[PROPOSED]`, lines 341–342). Tests may then be listed under U-3
  in numbers that make the first full suite (OD-P3-3; M9) cover visibly fewer tests ("never counted as PASS"; "M9 and
  M13 are PASS when every other test passes", line 451), and the Owner's answers are not in the 4.95 days (§T counts
  neither the tools nor this work).
- Why NON-MATERIAL: it fails safe (BLOCKED or U-3, listed, never PASS); no value is shown; it affects the schedule
  and the coverage of the first full suite.
- Remedy proposed: the Owner decides whether the view may also show function and class names with parameter names
  (defaults by type), decorator calls with keyword names and the values of `bool` and `None` literals, and
  module-level assignment targets with the shape of the right side (names, attributes, calls, `/` and `+`, string parts
  through the inner mask, numbers by type); or accepts the U-3 and Owner route and counts its time.

### S32a-25 — NON-MATERIAL — the `/bin/echo` method cannot show whether the `rtk` hook rewrites the command that actually runs (S32a-21 (c))

- Check: 4 (S32a-21 (c)).
- Location: §E lines 244–247; plan Pha 0 line 38; M10 line 205; §Q line 393.
- Evidence: the reviewer's remedy was "a marker that the command itself prints, such as its argument list, compared
  with the record" (r4 report lines 261–262), and decision 10 says S32a-21 follows the reviewer's remedy. r5 runs a
  different command line, `/bin/echo <command>`. A hook that rewrites by the leading command word sees `/bin/echo` and
  need not rewrite it, so the echo prints the argument list unchanged whether or not the real command would be
  rewritten [I]. The hook is active in this environment: in this session it reformatted the output of `wc -l`
  (shortened paths and a total line `Σ`) without any notice [V, this session], as the re-check outside the limit also
  saw.
- Effect: the BLOCKED rule of decision 7 (f) of 19:13 +07 cannot be triggered reliably. If the test command were
  wrapped by the hook, its console output, which the command sends to `/dev/null`, could be kept in the hook's folder,
  contrary to "no raw copy is kept" [I]; that folder is never read and is deleted at closure (§G, U-9).
- Why NON-MATERIAL: the effect is contained by §G and U-9 and nothing reaches the implementer; the Owner may raise it.
- Remedy proposed: observe the command that runs. Each tool writes its own argument list and the name of its parent
  process to standard error as its first line, and the test command starts through a small wrapper outside the
  repository that does the same before it hands over to pytest. Or the Owner disables the hook for the STEP 3.2
  sessions, or confirms at Pha 0 which commands its rules rewrite.

### S32a-26 — OBSERVATION — consistency points on r5 and the tools

- (a) **R-C forms against the mask.** A ratio counts its leading zero: `0.853` holds four digits and is masked;
  `0.85` passes. An exponent written `1e-10` is masked by rule 1; `-10` passes. §A item 5 (lines 133–136) fixes no
  format, and the self-test's unchanged cases (selftest.py line 113) do not hold the R-C forms, as the r4 report
  proposed for R-C (line 222). The failure is safe (evidence lost; M8 BLOCKED; S8 AWAITING EVIDENCE). Fixing the
  formats before AG-0 (ratio with at most three digits in all; exponent as a bare signed integer) and adding them to
  the self-test would keep the evidence.
- (b) **Citations by the numbering of the Owner's message.** r5 §F.2 item 5 (line 338) and U-8 (line 456): "(Owner,
  20:30 +07, item D)", which is item 11 of the entry of commit `382f7d1`; status line 24: "item A.2 or A.3"; findings
  table draft 05: "(A.1)", "(A.2)", "(C.1 to C.3)", "(D)", "(C.4)", "(C.5)" for items 1, 2, 8, 11, 9 and 10. The same
  kind as PV5-15 (c).
- (c) **Freshness of the JUnit report.** The report path is fixed inside the base folder (§E line 238) and is not
  removed before a run. A run that ends before pytest writes its report would leave an earlier report of the same copy
  to be tabulated; M2 to M8 name the table but not the exit code. The earlier report belongs to the same commit and
  copy, so no PASS of other code follows [I], but a table could be attributed to the wrong run. Removing the report
  before each run and accepting the table only with exit status 0 or 1 and rows equal to the requested node set would
  close it.
- (d) **Order.** Decision 8 says "the position in the order of collection"; §F.2 item 2 (line 319) and
  test_results_table.py (line 50) use the order of the report, which is the run order; the two are the same when no
  plugin reorders tests, which `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` supports [I].
- (e) **Exact tool commands.** §E line 239 calls `test_results_table.py` without its path or interpreter; the Pha 0
  comparison with "the recorded command" needs the exact form, and running the tools with `-I -B` avoids
  `__pycache__` (findings table line 50).
- (f) **Reference mask and separator list of the self-test.** The reference (selftest.py lines 94–98) knows no
  magnitude example and no power form, although decision 8 names magnitude examples, so its 28 and 8 misses in those
  classes do not by themselves tell the rule from the list; the cases outside the decided list do. The "other
  non-alphanumeric" separators are a hand list of 26 characters (lines 53–55), with no initial or final quotation mark
  (U+2019 is a real group separator), no spacing or enclosing mark and no private-use character; the tool treats them
  by class (lines 44–46), so no defect follows from that list alone.
- (g) **S32a-19 (b) residual.** §F.2 item 4 (lines 328–330) passes the day's decision sheets through the inner mask
  as whole records, so a SHA-256 or commit ID written there (the proof acceptance line; a copy folder
  `<nn>-<commit12>/`) loses its runs of four or more digits in the trail; decision 9 did not address this; a masked hex
  string still identifies its file with near certainty [I], so no false PASS follows.
- (h) **"For example".** §F.2 item 3 (line 326) adds "for example" before the magnitude list; decision 8 (journal line
  3613) gives the list without it. This decides whether S32a-22 (b) is inside the rule.
- (i) **Findings table draft 05** (checked, not relied on): the S32a-18 self-check "in place" does not see S32a-22 to
  S32a-25; "§F.2 lines 304–352" (§F.2 ends at line 348; §G starts at line 350); the other line references match r5
  and plan r5; its "Scope of candidate r5" does not name the change of G-1 to G-3 (S32a-23 (a)).

## Checks without finding

1. **Order and records.** The journal entry of commit `382f7d1` records the order, its reason, its scope and the stop
   rule (items 4 to 7, journal lines 3586–3598) and was committed before this re-check (the journal's last commit
   equals the Owner's fill-in; `git diff --quiet` exit 0). Plan r5 §2 (lines 19–24) puts this re-check first, then the
   Owner's decisions, the lifting of the stop and the continuation decision, then the Owner's rerun of the self-test,
   protocol version 5 and AG-0.
2. **Stop text.** Status lines 14–24, §B item 7 (line 171) and U-0 (line 448) name S32a-18 (19:59, applied 20:03),
   keep the scope on S32a-16, closed at 20:30, and require the reviewer's report, the Owner's closure and the
   continuation decision. S32a-22 is not yet named there; the text predates it.
3. **No other relaxation.** Apart from S32a-23, no r5 hunk removes or weakens a BLOCKED clause, gate, stop condition
   or Holdout, leakage or data-protection control; §Q gains three stops (a console output shown, a tool error that
   showed content, a tool command rewritten).
4. **Threshold.** The four-digit threshold is the Owner's (decisions 4 and 6); not re-opened.
5. **Synthetic only.** The self-test reads only files of its own folder and runs the tools only on them (selftest.py
   lines 18–25, 38–42); the tools open only the path given as their argument and, for the mask, their own folder's
   `mask_inner.py`; the recorded result names only synthetic inputs.

## Stop (OD-P3-107 item (3))

At 21:32:28 +07, after checking the definition of OD-P3-107 item (4) for the classification, I recognised S32a-22 as a
finding about data protection and the Holdout size. I stopped every read and reported it to the Owner in chat at once,
with the evidence, the classification, the activities since I first noticed it and the reads that remained (none).
At 21:38 +07 the Owner decided: "(1) Lệnh dừng theo mục (3) áp dụng cho S32a-22, cùng phạm vi với S32a-1, S32a-13,
S32a-16 và S32a-18: CÓ. (2) Chọn A: tiếp tục phiên này; không đọc thêm tệp nào; chỉ tạo thư mục step32-contract-r5/
review, viết hai báo cáo tiếng Anh và dán nguyên văn. (3) Ghi nhận các sai lệch đã nêu: CÓ. (4) Biện pháp cho S32a-22
theo mục 7 của mục nhật ký 382f7d1 tôi quyết sau khi có báo cáo: CÓ. (5) Trong báo cáo S32-a, nêu phương án sửa ở mức
thiết kế cho S32a-22, ảnh hưởng qua lại với R-C, và rủi ro còn lại của từng phương án: CÓ." Everything after 21:38 ran
under that decision: one `date`, the `mkdir` of the review folder, and the Write tool for the two reports.

Activities between first noticing the mechanism and the stop (all read-only, all within the prompt's read list except
as noted under deviations): the remaining tool and synthetic files; the PHASE 3 plan by `grep -n` (lines cut to 120
characters) and lines 583–584 (OD-P3-107, OD-P3-108); the r4 → r5 diffs, plan r5 and the findings table; the STEP 3.1
contract by `grep -n` and line 763 (`OD31-20`); the diffs and reads of change list draft 11 and rows draft 10;
`README.md` lines 95–151; the printable characters of the two invalid-UTF-8 files; `date`. No git command, write, run,
copy, or read under `src/`, `tests/`, `data/`, `artifacts/`, `__pycache__` or the `rtk` folder took place in that time.

## Method, reads, commands and deviations

- Read (Read tool, `sed -n`, `grep -n`): the prompt; candidate r5 contract and plan in full; the r4 → r5 diffs in full
  (the plan diff cut at 400 characters a line, with word diffs of Pha 0 and Pha 4); the three tools, `selftest.py`,
  the synthetic module, both JUnit files, the bad-syntax file and the recorded result in full; the two invalid-UTF-8
  files as printable characters and byte counts; the findings table draft 05; the two reports of the re-check outside
  the limit in full; the journal entries of commits `ed32174` (lines 3475–3560) and `382f7d1` (lines 3562–3659); the
  PHASE 3 plan rows OD-P3-107 and OD-P3-108 (lines 583–584); `OD31-20` (STEP 3.1 contract line 763); `README.md` lines
  95–151. For the PV5 checks (PV5 report): the diffs of change list draft 10 → 11 and rows draft 09 → 10, rows draft 10
  lines 50–82, and `grep -n` of both drafts.
- Not read: the journal entries of commits `9c09198`, `d8063b6`, `1a03053` and the note of `1f12c98` (not needed);
  `docs/17-phase-3-intake.md` (not needed); the PHASE 3 plan rows other than OD-P3-107 and OD-P3-108 and §17; `data/`,
  `artifacts/`, `.venv/`, `docs/quyet-dinh-da-chot.md` or any copy, evidence 09, the DEC-060 evidence file, A.10, A.14,
  any file under `src/` or `tests/`, `requirements.txt`, the `rtk` outputs, `step32-contract-r5/tools/__pycache__/`,
  session transcripts, any drafts file not named in the prompt.
- Commands: `shasum -a 256` (once alone, once with `-c` on a list given by `echo`); `git log -1 --format=%H -- <file>`
  and `git diff --quiet HEAD -- <file>` on the six repository files; `diff -u`, `diff` and `diff` with process
  substitution; `grep -n`, `grep -v`; `sed -n`; `cut`; `tr`; `wc -l`, `wc -c`; `echo`; `date`; `mkdir` of
  `step32-contract-r5/review`; the Write tool for these two reports. No `python`, self-test, `pytest`, `git archive`,
  `*`, `find` or `ls`.
- Deviations (acknowledged by the Owner at 21:38, item (3)):
  1. The two git forms ran inside a shell `for` loop after `cd` to the repository, with `$(…)`, `&&` and `||`.
  2. One `grep -n` of the journal's level-2 and level-3 headings (with `tail`) showed the titles of entries outside the
     read list; no body outside the list was read.
  3. The `rtk` hook reformatted the output of `wc -l` (shortened paths, a total line `Σ`); whether it kept any output
     in its folder is not known to me; nothing there was opened.
  4. `grep -n` and `grep -v` ran on piped `diff` output, not on a named file.
  5. One `grep -n` of the PHASE 3 plan for row and section headings showed, cut to 120 characters, the start of rows
     OD-P3-3, OD-P3-113, OD-P3-114 and OD-P3-115 (permitted) and the heading line of §18 (line 610), which is outside
     the read list.
  6. Repository reads made after I first noticed the mechanism of S32a-22 and before the stop at 21:32:28: the PHASE 3
     plan rows OD-P3-107 and OD-P3-108, `OD31-20` and `README.md` lines 95–151 (listed under "Stop").
- No file changed except these two reports, in the new folder `~/CREDIT09-local-drafts/step32-contract-r5/review/`.
  Their SHA-256 values were not computed: the Owner's decision of 21:38 allows no further read. Neither report is
  mirrored to the backup repository by me (the command list does not allow it).

## Open questions for the Owner

- S32a-22: the choice under item 7 of the entry of commit `382f7d1` between (i) M-B and (ii) moving the sensitive
  constants out of `src/`, with the effect on R-C stated above; and the reading of S32a-26 (h) (is the magnitude list
  of decision 8 closed?).
- S32a-18, S32a-13 and S32a-1: closure and the lifting of the stop stay with the Owner; the reviewer's result is
  "partly resolved", pending S32a-22.
- S32a-19 and S32a-20: reported resolved; closing them is the Owner's.
- S32a-23: whether G-1 to G-3 cover function bodies through the view, and whether the view's call set may go beyond
  file access.
- S32a-24: whether the view may show names, parameters, decorator keywords and assignment targets, or the U-3 and
  Owner route is accepted with its time.
- S32a-25: the method of the Pha 0 rewrite check.
- S32a-26: (a) to (i), format, wording and method points.
