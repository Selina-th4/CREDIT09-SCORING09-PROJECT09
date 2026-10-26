# S32-a — last re-check outside the limit (OD-P3-107 item (8)): STEP 3.2 contract and plan, candidate r6 against r5, and the tools of §F.2 (design M-B)

**Session clock (`date`, +07, 25/10/2026):** prompt SHA-256 checked at the start; file checks at 22:47:47; reads
stopped at 23:08:51, when I recognised S32a-28 (below) as a finding under OD-P3-107 item (3), and it was reported to
the Owner in chat at once; the Owner's decision of 23:11 (option A) allowed this session to write its two reports with
no further read; this report written from 23:17:25.
**Reviewer:** a fresh session that wrote none of the reviewed files and ran none of the earlier reviews or re-checks.
**Subject and order:** S32-a under OD-P3-107 item (1) and OD-P3-115; this is the last re-check outside the limit of
item (1), ordered by the Owner under item (8), with the scope of row OD-P3-126 (rows draft 11) and of items 4 to 7 of
the journal entry of commit `5eb2f00484c010b5a630f648c96a6ab0aab06580`. It checks only the changes from candidate r5 to
candidate r6 and the code of the new version of the tools of contract §F.2 with their self-test files, read and never
run, and unchanged text where it bears on a MATERIAL or rule-4 issue. Findings `S32a-n`; PV5 has its own report and
IDs. Nothing here is decided, closed or downgraded by the reviewer; I lift no stop on S32a-1, S32a-13, S32a-16,
S32a-18, S32a-22 or S32a-28.
**Prompt:** `~/CREDIT09-local-drafts/step32-contract-r6/recheck-outside-limit-3-prompt-draft-01.md`, SHA-256
`813b943746887c6a3f2c2b66d9b2033cb323c92548a0bc7f218304419311c3a4`, equal to the value the Owner gave at 22:44 +07.
The Owner's message of 22:44 filled `<second out-of-limit entry commit>` = `5eb2f00484c010b5a630f648c96a6ab0aab06580`,
named the intended blanks (the date in line 9 of protocol draft 06; `<second out-of-limit entry commit>` and
`<commit of …>` in contract r6, rows draft 11 and change list draft 12), repeated that the tools are read and never
run, and gave a command table (allowed: `shasum`; reading the files of the prompt, read-only; `diff`, `grep -n`,
`sed -n`, `wc`, `tail`, `date`, `cut`, `tr`, `grep -c`, `grep -v`, `echo`; `git log -1 …` and `git diff --quiet …`;
`mkdir step32-contract-r6/review` and the two reports; denied: any command with `python`, `python3` or `selftest`;
`src/`, `tests/`, `data/`, `loading.py`, `requirements.txt`, the `rtk` tee folder; `pytest`, `git archive`, `*`, `find`,
`ls`; writing any other file). The Owner's decision of 23:11 +07 is quoted under "Stop".

## SHA-256 checks (`shasum -a 256 -c` on a list given by `echo`, each file by its full path; all under `~/CREDIT09-local-drafts/`)

| File | SHA-256 (expected = recomputed) | Result |
|---|---|---|
| `step32-contract-r6/execution-contract-candidate-r6.md` | `183e6da04e4013386798ecc09c63c874e8d084b07e9c6d629f548ed7e59e89ec` | OK |
| `step32-contract-r6/execution-plan-candidate-r6.md` | `3247bc8c9c11aacfee2913038ed6410af8faca04a59c29817d1941711b94e337` | OK |
| `step32-contract-r6/contract-r5-to-r6-for-recheck.diff` | `910d1ea72e0fe0616836abcdf5761bba7062eb00d5b84fe5e15e427ee42c30df` | OK |
| `step32-contract-r6/plan-r5-to-r6-for-recheck.diff` | `6d0383e46b6adb26be2da7b12186dcce4bb159c12823f416577d4e69e7be1b87` | OK |
| `step32-contract-r6/tools/mask_digits_mb.py` | `54da12e972a5d97f705b2776dd6462ac45aa6def7a6af54ba7a4678f5a1aa75a` | OK |
| `step32-contract-r6/tools/structure_view_mb.py` | `76ec4261504c1bf1180b300313ffb2abea676773b8e1f6b056a576b6a278bd62` | OK |
| `step32-contract-r6/tools/test_results_table_mb.py` | `3aad6de1686be66b40b9ebb31c0271244160311861832fd1e13e102f72fb1797` | OK |
| `step32-contract-r6/tools/selftest_mb.py` | `068cee83f4719be61432bf401e0c27c8e9f28dba7ef80cf4ebc5c350ce938299` | OK |
| `step32-contract-r6/tools/synthetic_module_mb.py` | `9cc7a2c425974a1669892d69f436cf3ec63ebb1c5c6671bc2fd5e49e4f16338d` | OK |
| `step32-contract-r6/tools/synthetic_junit_mb.xml` | `7c370499438186b9672174bdf780684680942419c470844557c6846a85467969` | OK |
| `step32-contract-r6/tools/synthetic_junit_malformed_mb.xml` | `9ae01b8714e00e4cbfbbabca471c70e2662b76bb6b10ed640321c29771956e2b` | OK |
| `step32-contract-r6/tools/synthetic_bad_syntax_mb.py` | `20e9f63ee78a0096e5edfe099fb30fd2f90b7e2f47ee00f8c80c5017d3037473` | OK |
| `step32-contract-r6/tools/synthetic_bad_encoding_mb.py` | `372f78b76d8cafd692b02a7e8ad1d6fbc9b8a8f3acd9ac286862b15fd60c5437` | OK |
| `step32-contract-r6/tools/synthetic_bad_encoding_mb.txt` | `c758bf2b7944128cc4f16f24a284d0d6274da6a12a07af89d4fb738444524fb0` | OK |
| `step32-contract-r6/tools/selftest_mb-results-2026-10-25.txt` | `fb92745c4797dd5092b1a4178914c45152fd3f27e489a3e1bcde7004880c618c` | OK |
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-12.md` | `0563d48e9597603cfa599277d5bcbc91c595cd8c88e1f3ad20d0209843d31fbe` | OK |
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-11-to-12.diff` | `75f038f78ce8c52a00be68b665b7902ccbd3c014e0a7d7a2d84abb2a63c2ae16` | OK |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-11.md` | `b946b4cdb8d6e4bb26a7ae41c338d06e2c40c86a2438c813232bdb678e80a71e` | OK |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-10-to-11.diff` | `943fbd4453991101e5365cfd48fed1d78abb18445e3de72cf9189220c5286ecb` | OK |
| `step32-contract-r6/findings-handling-table-draft-06.md` | `37b053d235c6824bc8bf491800255a410ad6dd072c037571e05f6c50ea96cef9` | OK |
| `step32-contract-r5/execution-contract-candidate-r5.md` | `e849d1d731c4825fc154d80ecb52bc08b105b9b4d3f77577af3bfb3d88c3c82f` | OK |
| `step32-contract-r5/execution-plan-candidate-r5.md` | `2ef38bd45133693e93cd6324919461ec2cb987729c5b92d56b092366eb30e7c5` | OK |
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-11.md` | `375c89406b0c0111a9e75015e84dd8c5302287c76ad33841da5d23e034160bd7` | OK |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-10.md` | `68c8e88c30bcb0cf9eeee7b4573fc6a8667468382d66683b0508c1e6e48d88df` | OK |
| `step32-protocol-v5-r1/protocol-phase-3-v5-draft-06.md` | `110fb77f86976d11d9f1195ad8e2ca63e13dd31f73a71a5ec0abcc12bea88996` | OK |
| `step32-contract-r5/review/s32a-recheck-outside-limit-2-report.md` | `669f70efa757c5489a4f29391ce88bc8dc7a56ae678ae8db8a52964c3986f1bd` | OK |
| `step32-contract-r5/review/pv5-recheck-outside-limit-2-report.md` | `d5b42bd1d9359e4cb941a8e42b6ed69650a6f5352342de2d2fd42e2d10ce8abe` | OK |

Repository (read-only), `git log -1 --format=%H --` and `git diff --quiet HEAD --` (exit 0, "clean", for each): journal
`5eb2f00484c010b5a630f648c96a6ab0aab06580` (equal to the Owner's fill-in); PHASE 3 plan
`884e7dc798d7bafe23ef024a64d115836f8abdb4`; protocol `42b080e39ebba114bed1104bac413bcdab994fd9`; STEP 3.1 contract
`7c79cc530264fd67ba5d4e4490811565eb8606e8`; `docs/17-phase-3-intake.md` `4bd5b9ffa1981e42a181eb81749e24812686bdd5`.
`README.md` was neither read nor checked (not needed).

Diffs: `diff -u` of contract r5 → r6 and of plan r5 → r6, recomputed, equal the provided diffs from their third line on
(`diff` of the two outputs, exit 0).

## Verdict

**NOT READY FOR AG-0.** S32a-22 **RESOLVED**: design M-B removes the mechanisms of its evidence (a) to (e). S32a-18,
S32a-13 and S32a-1 **PARTLY RESOLVED** (not resolved in full): M-C with M-B inside is in place at every location the
prompt names, but candidate r6 and the inner mask drop the hexadecimal, octal and binary rule of the inner layer, which
the Owner decided (decision 6 of 19:13 +07; decision 8 of 20:30 +07) and item 8 of 21:54 +07 did not withdraw
(S32a-28). S32a-23, S32a-24 and S32a-25 **RESOLVED** (remedies in place as items 10 to 12 state). S32a-26: points (a)
to (i) handled as item 13 states, with points of its own in S32a-29. Scope of r6: every hunk belongs to items 8 to 13
or a reference they need, except the word "non-decimal" in §F.2 item 3 (S32a-28) and the removal of "as executed" from
M9 (S32a-29 (m)). New: one MATERIAL finding marked rule-4, **S32a-28**, a finding under OD-P3-107 item (3), reported
to the Owner at 23:08 +07; one NON-MATERIAL finding, **S32a-27**; one OBSERVATION, **S32a-29**. S32a-28 is a MATERIAL
finding in the protection of outputs: item 7 of the journal entry of commit `5eb2f00` applies ("If that re-check still
finds a MATERIAL finding in the protection of outputs, the Owner moves to option (ii): the sensitive constants are
moved out of `src/` at a separate maintenance checkpoint. There is no seventh candidate and no further change of the
text.").

## Check 1 — S32a-22, design M-B, in the contract and the plan (item 8 of the entry of commit `5eb2f00`, journal lines 3704–3709)

| Location | r6 | Result |
|---|---|---|
| Status and stop lines | lines 3–17 (the one last candidate, option (i), the item 7 consequence, tools in `step32-contract-r6/tools/` with new names); lines 19–30 (S32a-22 from 21:32, applied 21:38; S32a-19 and S32a-20 closed at 21:54; the tools run only on the synthetic files of `step32-contract-r6/tools/`) | in place |
| §0 | line 56 (tier B, r6); line 72 (every output and record through M-B, "which removes every character with a numeric value (Unicode categories Nd, No and Nl), with no threshold"; module-level mode; fixed question list); line 73 (report removed before each run; table only for exit code 0 or 1; counts as letter codes) | in place |
| §E | command lines 246–255 (`rm -f` of the report, line 251; the table tool by full path with `-I -B` and `<exit code>`, lines 252–254); `rtk` check lines 261–266; proof lines 278–285 (module-level mode; questions of §F.2 item 6, line 280–281) | in place (point S32a-29 (i)) |
| §F.1 | L-4 line 314 (module-level mode; never a function or method body; signatures through Q-4); common rules lines 319–323 | in place |
| §F.2 | preamble lines 327–332 (every output of the tools and every other output and record through the inner mask; run form with `-I -B`); item 1 lines 334–342; item 2 lines 343–347; item 3 lines 348–355; item 4 lines 356–360; item 5 lines 361–370; item 6 lines 371–379; G-1 to G-3 lines 383–385 | in place, except the replacement statement of item 3 (S32a-28) and wording points of items 3 and 5 (S32a-29 (a), (b)) |
| M9, M10 | line 216 (exit code as a word, table only for 0 or 1 from a report removed before the run); line 217 (inner mask; `rtk` hook off, `wc -l` ends with `total`, not `Σ`) | in place (M13 line 220: S32a-29 (i)) |
| §G, §Q, §T | lines 398–400 (hook turned off before Pha 0); line 430 (a `Σ` or any other sign that the hook is on); lines 477–479 (the Owner's time for the questions) | in place |
| U-0, U-8, U-9 | lines 487, 495, 496 | in place |
| OD32-9, OD32-11 | lines 510, 512 | in place |
| Plan | status lines 3–11; §1 lines 15–18; §2 lines 22–37; Pha 0 line 43; Pha 4 line 47; Pha 5 and Pha 6 lines 48–49; Pha 7 line 50; §4 line 69 (`OD32-1` to `OD32-11`); §6 lines 80–88 | in place (wording point S32a-29 (j)) |

Old wording: `grep -n` of contract r6 and plan r6 for `M-A`, `mask_inner`, `structure_view.py`, `selftest.py`,
`test_results_table.py`, `contract-r5/tools`, `four-digit`, `four or more`, `threshold`, `/bin/echo`, `no literal
value`, `only as its type`, `item D`, `item A`, `(A.`, `magnitude`, `scientific` and `as executed` finds only line 72
("with no threshold"), line 263 ("the `/bin/echo` method of r5 is dropped") and lines 349 and 352–355 (the replacement
statement). None in the plan.

**The replacement statement against item 8.** Item 8: "The rules for scientific notation and for units and magnitude
words, and the four-digit threshold, are dropped; the threshold of decision 4 of the entry of commit `1a03053` (04:24
+07) and of decision 6 of the entry of commit `ed32174` (19:13 +07) is replaced under option (i) of item 7 of the entry
of commit `382f7d1`." r6 §F.2 item 3 (lines 352–355): M-B "replaces the four-digit threshold of decision 4 of the entry
of commit `1a03053` (Owner, 04:24 +07) and of decision 6 of the entry of commit `ed32174` (Owner, 19:13 +07), and the
rules of M-A of item 8 of the entry of commit `382f7d1` for scientific, non-decimal and magnitude forms (Owner, 21:54
+07, S32a-22)". The threshold part is as item 8 states. The rule part adds "non-decimal", which item 8 does not name
(S32a-28). Power forms (rule 3 of the r5 tool) are in no decision; under M-B every digit of them is removed.

## Check 2 — M-B in the tools (read as text; nothing run)

### `mask_digits_mb.py` (58 lines)

- **Class.** `is_numeric_char` (lines 16–18): category Nd, No or Nl, or `unicodedata.numeric(char, None)` not None, so
  every character with a numeric value by category or by Unicode numeric type (the CJK numerals of Unihan; 81 in
  Unicode 15.0 by the recorded result). The extension beyond the N categories is labelled `[PROPOSED]` in §F.2 item 3
  (lines 349–350).
- **No threshold.** Every run of such characters, of any length, becomes `MASK` (lines 26–37); `MASK` is `<N>` (line
  12), which holds no numeric character. Every other character is copied in order. **As item 8 states.**
- **Second check** (lines 21–23, 38–39): `str.isnumeric`, `str.isdigit`, `str.isdecimal` and every N category; a
  numeric character left raises, so the command form shows nothing. It stops any numeric character that the loop
  leaves. It is built from the same Unicode data (numeric type and general category N) as the class, not from "other"
  properties (S32a-29 (a)). Under M-B there are no runs or fragments for it to miss, so S32a-22 (c) does not recur.
- **Fails closed.** A wrong argument count, a read, a strict UTF-8 decode (line 48) or a mask error prints a fixed text
  on standard error, nothing on standard output, and exits 2 (lines 43–51). The final write (line 52) is outside the
  `try`; with a UTF-8 standard output no error is expected there [I].
- **Not covered:** the letter digits of a hexadecimal integer (S32a-28).

### `structure_view_mb.py` (223 lines)

- **What it shows** (lines 181–199): a header; the kind of each module-level statement with a letter position (lines
  188–189; `letter_code` lines 42–48); imported names, split by import time and inside functions (lines 150–158);
  called names (lines 165–170); file-access calls with their arguments (`FILE_ACCESS` lines 18–24; the names of
  `FILE_ACCESS_QUALIFIED` only when called on a file-handling module or a `Path()` result, lines 26–28 and 111–114);
  process and environment calls under the heading "[PROPOSED] process and environment calls:" (lines 29–31, 106–107,
  160–162, 194–195). `str.replace` on a name or a string is not listed. **As items 8 and 10 allow**, with the name-set
  gaps of S32a-29 (g).
- **Literals.** A `str` argument of a listed call passes through the mask (lines 68–69); the constant parts of an
  f-string argument pass through the mask and a formatted value shows only `{name}` (lines 71–78); every other literal
  shows only its type (lines 61–62, 70); a nested call or subscript shows only its name (lines 57–60, 82–83). Comments
  are not in the syntax tree; a docstring appears only as the kind `Expr`. The whole view is masked again (line 199).
- **Module-level mode** (lines 186, 196): only "import time" entries. `_visit_function` (lines 130–139) visits
  decorators, arguments (defaults and annotations) and the return annotation at the outer depth and the body at depth
  + 1; lambdas the same way (lines 144–148); methods are reached through the class body and handled alike. Nothing
  from a function or method body reaches the module-level view through the collector [I, by reading]. The warnings
  channel is S32a-27.
- **Never runs the file.** `ast.parse` only (line 183); `_load_mask` executes the tool's own `mask_digits_mb.py`
  (lines 34–39). **Yes.**
- **Fails closed** (lines 202–216): an argument, read, UTF-8 check (line 212), parse or mask error prints a fixed text
  on standard error, nothing on standard output, and exits 2. Exception: parser warnings (S32a-27).

### `test_results_table_mb.py` (75 lines)

- **Exit code.** The table is built only when the second argument is exactly `0` or `1` (lines 18, 59–60); otherwise
  nothing is shown and the exit is 2. The code is given by the caller (S32a-29 (i)).
- **Rows.** The position as a letter code (lines 44, 48); `classname::name` with the part from the first `[` removed
  (line 45); the outcome from the child tags only (lines 29–37); a total line with letter codes or "none" (lines
  50–51). Messages, tracebacks, captured output, properties and times are never read. The whole table is masked (line
  52). **As item 13 states for S32a-26 (c).**
- **Fails closed** (lines 55–68). **Yes.**

### `selftest_mb.py` (150 lines)

- **Mask.** Scans every code point from 0 to U+10FFFF (line 58); checks that no numeric character is left (lines
  64–66) and that every other character is kept in order (line 67); the "reference" is a count of numeric characters
  outside Nd (lines 68–70), not a run of a reference mask (S32a-29 (b)); the fixed forms (lines 71–75): "pass",
  "fail", "yes", "no", "identical", "above the limit: yes", "above the limit: no", "none", the exponent words "minus
  twenty" to "plus five", "band A" to "band G", and the letter codes of 1 to 20000; fail-closed cases (lines 76–79).
- **View.** Full mode: 20 expected and 5 forbidden strings and no numeric character (lines 83–98); module-level mode: 6
  expected and 8 forbidden strings and no numeric character (lines 99–108); "never executed" (lines 109–111), which
  cannot fail (S32a-29 (c)); fail closed on a syntax error and on invalid UTF-8 (lines 112–115).
- **Table.** Exact rows for exit codes 0 and 1; no numeric character; refusal of `2`, `5` and an empty code; a
  malformed report (lines 118–134).
- **Not covered:** standard error is captured and ignored (lines 42–43; S32a-27); no hexadecimal value in a string or
  name (S32a-28); no method, nested function, lambda or decorator (S32a-29 (d)).

### Synthetic files

`synthetic_module_mb.py` (24680, 1 357, 31337, 123_456, 4.2e5, 0x1E240, 98 765, 13579, 86420, 3600, 7, 12, 34, 1, 2,
①②, １２, ½, Ⅻ, 万, 97531, 11111, 22222, 500_000, 9, 5, 77_777, 3); `synthetic_junit_mb.xml` (12.345, 123456, 24680,
13579, 97531, 11111, 22222, 20261, 33333, 44444, 7, ①, times 0.001 to 0.006); `synthetic_junit_malformed_mb.xml` and
`synthetic_bad_syntax_mb.py` (12345 each); the two invalid-UTF-8 files (12345, with `x = 1` or `rows`; 15 and 14 bytes;
read as printable characters only). Every value is a digit pattern, a repeated digit, a round number or a numeral
sample; none carries a project field name. Whether any coincides with a protected value is not checked, by design.

### Recorded result

`selftest_mb-results-2026-10-25.txt` (17 lines; Python 3.12.4; Unicode 15.0.0; PASS): numeric characters Nd 680, No
915, Nl 236, other categories 81; left by the reference 1232 = 915 + 236 + 81; forms 20041 = 8 + 26 + 7 + 20000; table
rows A to F and "total: passed C, failed A, error A, skipped A" recomputed from the code and the synthetic report.
**Consistent with the code** [I, by reading; nothing was run].

### Every character, form or input found that passes the tools with a numeric meaning left

| Input (synthetic) | Output | Cause | Finding |
|---|---|---|---|
| a source file holding a string with an invalid escape, for example `"\9"` or `"\477"` | standard error: `<input>:<line>: SyntaxWarning: invalid escape sequence '\9'` (digits of the line and of the escape), the view on standard output, exit 0 | a parser warning, not masked | S32a-27 |
| `0xFACE`, `0XABCDE` in a string argument, an identifier, a test name, a log or a record | `<N>xFACE`, `<N>XABCDE` | hexadecimal letter digits are not numeric characters; the non-decimal rule is dropped | S32a-28 |
| `0xc350` | `<N>xc<N>` | the same, in part | S32a-28 |
| `㏠` (U+33E0), `㍘` (U+3358), `㋀` (U+32C0), `🈩` (U+1F229), `🈔` (U+1F214), `🈪` (U+1F22A) | unchanged | category So with no numeric value; their compatibility forms hold a digit or a CJK numeral [I] | S32a-29 (f) |
| an identifier `rows_Ⅻ` or a test `test_Ⅻ` | `rows_XII`, `test_XII` | the parser normalises identifiers by NFKC, so Ⅻ (Nl) becomes ASCII letters before the mask sees it | S32a-29 (f) |
| a UTF-8-valid file with `# coding: latin-1` holding `１２` in a listed string argument | non-numeric characters (for example `ï¼` and a C1 control) | `ast.parse` decodes the bytes by the declaration; the UTF-8 check does not stop it [I] | S32a-29 (f) |
| known residuals of design M-B | letters and separators kept | numbers in words, ASCII Roman numerals, hexadecimal without prefix, encodings, magnitude words and group separators | — |

## Check 3 — R-C under M-B (item 9)

§A item 4 (lines 135–137): "pass" or "fail", and "as registered: yes" or "no". §A item 5 (lines 140–148): "pass" or
"fail"; "identical", or the exponent written in English words from "minus twenty" to "plus five" `[PROPOSED]`; "above
the limit: yes" or "no" for the limit 1e-9; the peak memory ratio as a band letter A to G with fixed bands
`[PROPOSED]`; counts as letter codes and "none" for zero; "fixed before AG-0" (line 141); R-A and R-D not used (line
142). `OD32-11` (line 512) records the forms at AG-0; M7 and M8 (lines 214–215) and plan Pha 5 and Pha 6 (lines 48–49)
cite them. Words, band letters and letter codes hold no numeric character, so they pass the mask; the self-test holds
them (lines 71–75), with the points of S32a-29 (e). **In place.**

## Check 4 — S32a-23, S32a-24, S32a-25 and S32a-26 (items 10 to 13)

| Item | Decision | Where in r6 | Result |
|---|---|---|---|
| S32a-23 (a) | a module-level mode; G-1 to G-3 and L-4 use it, exactly within `OD31-20` | tool lines 186, 196; contract §F.2 item 1 lines 340–342; L-4 line 314; common rules lines 321–323; G-1 to G-3 lines 383–385 (G-1 restores "module-level statements only, never a function or method body"); §E proof line 280; plan Pha 4 and Pha 7 (lines 47, 50). `OD31-20` (STEP 3.1 contract line 763) also allowed a masked read of the remaining code with a function body; G-2 now takes the module-level mode only, narrower, so within it | **RESOLVED** |
| S32a-23 (b) | "shows no literal value" corrected | gone (`grep -n`); §0 line 72, §F.2 item 1 lines 338–339 and plan §6 lines 83–84 state the masked string-argument exception | **RESOLVED** |
| S32a-23 (c) | file access only; process and environment calls `[PROPOSED]` | contract lines 336–338; tool lines 18–31, 194–195 | **RESOLVED** (name-set points: S32a-29 (g)) |
| S32a-24 | the view not widened; yes-or-no questions from a fixed list; the time in §T | line 342; Q-1 to Q-6 `[PROPOSED]` with their consequences (lines 371–379); §T lines 477–479 (about 0.25 day of the Owner's time [I], outside the 4.95 days); `OD32-11` line 512; L-4 signatures through Q-4 (line 314) | **RESOLVED** (point S32a-29 (h)) |
| S32a-25 | the hook off before Pha 0; `wc -l` on two files ends with `total`, not `Σ`; a `Σ` is BLOCKED; `/bin/echo` dropped | §E lines 261–263; M10 line 217; §Q line 430; §G lines 398–400; U-9 line 496; plan §1 line 18 and Pha 0 line 43 | **RESOLVED** |
| S32a-25, the `[PROPOSED]` sentence | — | §E lines 264–266 and plan Pha 0 ("run as a command of its own (`[PROPOSED]`)"): labelled; it fixes only how `wc -l` is run and keeps the decided check and its verdict, so it is **within item 12** | evidence point S32a-29 (l) |
| S32a-26 (a) | R-C forms under M-B | check 3 | handled |
| S32a-26 (b) | citations by the committed record | no "item A", "item D" or "(A." in r6; the findings table cites "J" and "E7" | handled |
| S32a-26 (c) | report removed before each run; table only for exit code 0 or 1 | §E line 251, lines 253–254; §F.2 item 2 lines 343–347; M9 line 216; `OD32-9` line 510; tool lines 18, 59–60 | handled |
| S32a-26 (d) | the order of the report | §E lines 258–259 | handled |
| S32a-26 (e) | exact tool commands | §E lines 252–253; §F.2 lines 331–332 (`-I -B`) | handled (point S32a-29 (i)) |
| S32a-26 (f) | the reference and the classes | every code point scanned; reference outside Nd | handled (point S32a-29 (b)) |
| S32a-26 (g) | SHA-256 values and commit IDs in records | §F.2 item 4 lines 358–360 | handled |
| S32a-26 (h) | "for example" before the list | moot: no list under M-B | handled |
| S32a-26 (i) | the findings table | draft 06 | handled (its own points: S32a-29 (m)) |

## Check 5 — S32a-22, S32a-18, S32a-13 and S32a-1

- **S32a-22 — MATERIAL — rule-4 — RESOLVED.** (a) No order of rules and no fragments: one pass by character property.
  (b) No list. (c) The final check looks at the output by the decided property, so it would see any numeric character
  left [I]. (d) The self-test scans every code point. (e) No and Nl are included. The recorded PASS is consistent.
- **S32a-18 — MATERIAL — rule-4 — PARTLY RESOLVED (not resolved in full).** Design M-C with M-B inside is in place at
  every location of check 1, and S32a-22 is resolved. Not in full: the inner layer no longer applies the hexadecimal
  rule that decision 8 of 20:30 +07 put in it and item 8 of 21:54 +07 did not withdraw (S32a-28).
- **S32a-13 — MATERIAL — rule-4 — PARTLY RESOLVED (not resolved in full).** The threshold of decision 4 is replaced by
  M-B as item 8 states, and every numeric character in every masked output is removed in any form. An integer written
  in hexadecimal, a form decision 6 covered, keeps its letter digits (S32a-28).
- **S32a-1 — MATERIAL — rule-4 — PARTLY RESOLVED (not resolved in full).** Its remaining part, through S32a-18, is
  S32a-28.
- S32a-27 is not counted as a remaining part of these findings: its channel carries no value in a form such a value
  takes. The Owner may weigh it before closing them.
- I do not lift a stop and I do not close a finding: only the Owner does (OD-P3-107 items (4) and (5)).

## Check 6 — scope of r6 (OD-P3-126), `diff -u` r5 → r6

Contract, 14 hunks (r5 line numbers): 1 (title, status and stop lines: items 5 to 7 and 14; S32a-22; the closures of
S32a-19 and S32a-20); 32 (Base, "Plan", "Decision rows applied" with OD-P3-126, §0 heading, "Tier B", the §27.2 row
with rows draft 11); 63 (§0 "Reads and outputs" and "pytest output": items 8, 10, 11 and 13 (c); the amendment row
with rows draft 11); 126 (§A items 4 and 5: item 9); 163 (§B items 2 and 7: OD-P3-126; S32a-22); 201 (M9, the exit
code as a word; M10, the `rtk` check: items 8 and 12); 236 (§E command, order note, `rtk` check: items 12 and 13 (c) to
(e)); 258 (§E proof: items 10 (a) and 11); 291 (L-4: items 10 (a) and 11); 299 (§F.1 common rules, §F.2 preamble and
items 1 to 6, G-1 to G-3, and the removal of the r5 `[PROPOSED]` paragraph on over-masking and on questions to U-3 or
the Owner, replaced by item 6: items 8, 10, 11 and 13 (g)); 359 (§G: item 12); 390 (§Q: item 12); 437 (§T, U-0, U-1,
U-8, U-9: items 11, 8, 14 and 12); 468 (`OD32-9`, `OD32-11`: items 13 (c), 9 and 11). Plan, 3 hunks: status, §1, §2,
Pha 0 and Pha 4 to Pha 7 (one hunk); the AG-0 commit line (`OD32-11`); §6. Every hunk belongs to items 8 to 13 or a
reference they need and matches the "Scope of candidate r6" list of the findings table (draft 06 lines 43–51),
**except two changes the list does not name**: (1) "non-decimal" in §F.2 item 3 (line 355), a change of substance
beyond item 8 (S32a-28); (2) M9 "the exact command as executed" became "the exact command" (r5 line 204 → r6 line
216); with the hook off and checked at Pha 0 its effect is small (S32a-29 (m)).

## New findings

### S32a-28 — MATERIAL — rule-4 (data protection, the Holdout included) — OD-P3-107 item (3) — candidate r6 and the inner mask drop the hexadecimal, octal and binary rule that the Owner decided and did not withdraw; the letter digits of a hexadecimal integer reach the masked outputs

- Check: 1 and 2.
- First noticed while reading `mask_digits_mb.py` after the file checks of 22:47:47; recognised as a finding under item
  (3) at 23:08:51, after reading decision 6 of the entry of commit `ed32174` and decision 8 of the entry of commit
  `382f7d1`; reported to the Owner in chat at once. At 23:11 +07 the Owner applied the stop under item (3) to S32a-28
  with the same scope as S32a-1, S32a-13, S32a-16, S32a-18 and S32a-22. No tool was run in this session; nothing under
  `src/` or `tests/` was read; no copy exists.
- Location: contract r6 §F.2 item 3 lines 348–355; `mask_digits_mb.py` lines 16–18 and 26–40; `selftest_mb.py` lines
  71–75; `synthetic_module_mb.py` line 12; findings table draft 06 line 30.
- Evidence:
  - (a) **The record.** Decision 6 of the entry of commit `ed32174` (journal lines 3514–3521): the mask is defined by
    rule, "every run of four or more digits …; every number in scientific notation; every integer written in
    hexadecimal, octal or binary". Decision 8 of the entry of commit `382f7d1` (lines 3610–3613): the inner layer M-A
    "masks every run of four or more digits, every number in scientific notation, every integer in hexadecimal, octal
    or binary notation, and every number with a magnitude suffix or word". Item 8 of the entry of commit `5eb2f00`
    (lines 3707–3709) drops only "the rules for scientific notation and for units and magnitude words, and the
    four-digit threshold", and replaces only "the threshold" of decisions 4 and 6. The option (i) row that the Owner
    chose from (second re-check report, line 331) said "rules 1 to 4 then serve only letter-bearing forms".
  - (b) **The text.** r6 §F.2 item 3 (lines 352–355) states that M-B replaces "the rules of M-A of item 8 of the entry
    of commit `382f7d1` for scientific, non-decimal and magnitude forms (Owner, 21:54 +07, S32a-22)". "Non-decimal" and
    its attribution to the Owner are not in item 8. The findings table (line 30) repeats it.
  - (c) **The tool.** `mask_digits_mb.py` removes only characters with a numeric value; `A` to `F` and `a` to `f` are
    letters. By reading [I]: `0xFACE` → `<N>xFACE`; `0XABCDE` → `<N>XABCDE`; `0xc350` → `<N>xc<N>`. Octal and binary
    digits are Nd, so `0o17` → `<N>o<N>` and `0b101` → `<N>b<N>`. Under r5 (rule 2 of M-A) a prefixed integer was
    masked whole.
  - (d) **The self-test.** No hexadecimal value in a string, name or test name; the only hexadecimal literal (synthetic
    module line 12) is shown as `<int>`. The recorded PASS says nothing about this form.
- Exposure: every output that M-B protects (§F.2 items 1, 2 and 4): string arguments of file-access calls and
  identifiers in the view, class and test names in the table, logs, files a test writes in the pytest base folder, and
  evidence 18, `docs/18` and the day's decision sheets. Python's `hex()`, `f"{n:#x}"` and `"%#x"` write this form. A
  value written so keeps every letter digit; when all its hexadecimal digits are letters it is recoverable in full,
  otherwise its letters and the places of its digit runs remain. Whether an existing file under `src/` or `tests/`
  writes a value in hexadecimal is [UNVERIFIED]: those files may not be read. No value has been shown: the tools ran
  only on synthetic files [V: the recorded result; the journal entry of commit `5eb2f00`, item 14 and "Activities of
  the implementer"].
- Classification: a protection of outputs that the Owner decided is dropped by the candidate without an Owner decision
  and with an attribution the record does not hold, and the drop opens a route of its own (letter digits). Under
  OD-P3-107 item (4) it can affect data protection and a registered decision: MATERIAL, rule-4. The likelihood is low
  (a value must be printed in hexadecimal); this is the same "can affect" standard that classed S32a-22. Hexadecimal
  written without a prefix, a residual named in the r4 report and in the option (i) row, is not counted again. If the
  Owner reads item 8 as having withdrawn the non-decimal rule, that reading is the Owner's; a downgrade or a mark
  removal follows item (5) only.
- Consequence fixed in advance: item 7 of the entry of commit `5eb2f00` (quoted under "Verdict").

#### Remedy options for S32a-28 at design level, with residual risk (the Owner's request of 23:11, item (4))

| # | Design | What it changes | Residual risk |
|---|---|---|---|
| A | The Owner's record that item 8 also withdraws the non-decimal rule of decision 6 (19:13) and decision 8 (20:30), and accepts the hexadecimal letters | no text or tool change (r6 already says so); the attribution is supported once the record is committed | the letters of any hexadecimal value, with or without prefix, numbers in words, encodings; the finding stays MATERIAL until a downgrade with a written reason, and rule-4 until a mark removal on a reviewer's recommendation at a review or re-check (item (5)) |
| B | M-B with the prefixed rule kept: a whole token `0[xX][0-9A-Fa-f_]+` (and `0[oObB]…`) replaced by `MASK` before numeric characters are removed; self-test cases for hexadecimal in strings, names and test names | the tool and §F.2 item 3; item 7 rules out a further change of the text after a MATERIAL finding, so it needs a new order of the Owner | hexadecimal without prefix (a residual accepted before), numbers in words, encodings |
| C | M-B with a mixed-token rule: every run of `[0-9A-Fa-f]` that holds a digit and a letter replaced whole | the tool and the text | over-masks SHA-256 values and commit IDs whole, so records lose the letters that S32a-26 (g) relies on to identify a file [I]; letter-only hexadecimal without prefix; words |
| D | Option (ii): the sensitive constants moved out of `src/` (and `tests/`) at a separate maintenance checkpoint; the tools stay as a second layer | its own contract, review and commit, outside the 4.95 days | completeness can be confirmed only by someone allowed to read `src/` and `tests/` (the Owner); derived values; a run-time reader route; earlier commits (see "Evidence for a mark removal") |
| E | D with B | both | as D; B also covers prefixed hexadecimal that a move misses |

Reviewer's note (not a decision): B closes the drop exactly but needs a change that item 7 rules out; A needs no change
and leaves the route; D takes the values away from what the tools read, so the residuals of the mask (S32a-27,
S32a-28, S32a-29 (f)) stop mattering for those values, provided the move is complete. The choice is the Owner's under
item 7.

### S32a-27 — NON-MATERIAL — the parser warnings of the structure view go to standard error without the inner mask

- Check: 2.
- Location: `structure_view_mb.py` lines 183 and 210–217; contract r6 §F.2 preamble (lines 327–332), item 1 ("a read,
  decode or parse error shows nothing", lines 339–340) and item 4 (lines 356–360); `selftest_mb.py` lines 42–43.
- Evidence: `ast.parse` of source that holds a string with an invalid escape (for example `"\d"`, `"\8"`, `"\9"`) or an
  octal escape above `\377` writes a SyntaxWarning to standard error in Python 3.12, in the form `<input>:<line>:
  SyntaxWarning: invalid escape sequence '\9'` or "invalid octal escape sequence '\477'" [I, from the known behaviour
  of Python 3.12, which made these warnings SyntaxWarning and emits them while parsing; not run]. The default warning
  filters show it and `-I` ignores `PYTHONWARNINGS`. The tool masks only standard output and catches no warning; the
  view is printed and the exit is 0. The line number is a numeric character; with `\8`, `\9` or an octal escape,
  digits of the file are shown; in module-level mode the warning also shows that, and where, a function body holds
  such a string. The self-test captures standard error and does not check it; the synthetic module has no invalid
  escape.
- Effect: an output of a command that reads an existing file is shown without the inner mask (§F.2 item 4; decision 6
  of the entry of commit `ed32174`), and in module-level mode a position inside a function body is shown.
- Why NON-MATERIAL and not rule-4: the channel carries only Python's fixed formats, a line position and the first
  invalid escape of a string literal (a backslash and at most three characters); no value on the never-output list can
  pass in a form in which it is written. The Owner may raise the classification.
- Remedy options at design level, with residual risk: (1) run the view with `-W error::SyntaxWarning` in the run form
  of §F.2 (the warning becomes a SyntaxError, so the view fails closed with exit 2) [I]; residual: a file with such a
  string cannot be viewed, and its proof questions go to the Owner's list or to U-3; a text change. (2) wrap `ast.parse`
  in `warnings.catch_warnings()` with `simplefilter("ignore")`; residual: none known for this channel; a tool change.
  (3) send the tool's standard error to `/dev/null` and rely on the exit status; residual: the fixed failure text is
  lost as well. With each, the self-test checks that standard error is empty on success and equals the fixed text on
  failure, with a synthetic invalid escape at module level and in a function body. Each changes the text or the tools,
  which item 7 rules out while S32a-28 stands; under option D of S32a-28 the channel carries no protected value even
  unchanged.

### S32a-29 — OBSERVATION — consistency, evidence and coverage points on r6 and the tools

- (a) **Second check.** §F.2 item 3 (lines 350–351) and the mask's docstring (lines 5–6) call it "a second test built
  from other Unicode properties"; it uses `isnumeric`, `isdigit`, `isdecimal` and category N (lines 21–23), the same
  numeric-type and category data as the class (lines 16–18). It checks the loop, not the class. Wording; under M-B no
  defect follows.
- (b) **Reference.** §F.2 item 5 (lines 362–364) and the self-test's docstring (lines 6–7) say a reference mask "is
  run"; the code counts the numeric characters outside Nd (lines 68–70). Same effect; wording.
- (c) **"Never executed".** If the synthetic module were executed, line 18 (`os.environ["SYNTH_KEY_7"]`) would raise
  before lines 20–21 create a marker file, so the check (self-test lines 109–111) cannot fail; execution would still
  show through exit status 2 in the full-mode check. The tool itself only parses (by reading).
- (d) **Module-level coverage.** The synthetic module has no method, nested function, lambda or decorator; by reading
  the tool handles them (lines 130–148), but the module-level PASS covers only a top-level function body and a default
  value.
- (e) **R-C forms in the self-test.** "as registered: yes" and "as registered: no" (§A item 4, line 136) are not held
  verbatim, only "yes" and "no"; the self-test writes "band A" where §A item 5 says "a band letter", so the exact
  record form is not fixed; an exponent below "minus twenty" or above "plus five" has no form (lines 143–144). The
  failure is safe (no record; M8 BLOCKED).
- (f) **Outside the decided definition** (named for the Owner; not the basis of a classification): compatibility
  characters with no numeric value whose compatibility forms hold a digit or a CJK numeral (U+33E0 to U+33FE, U+3358
  to U+3370, U+32C0 to U+32CB, U+1F214, U+1F229, U+1F22A; category So [I]); identifiers with an Nl Roman numeral, which
  the parser normalises by NFKC to ASCII letters before the view or a JUnit name sees them (`Ⅻ` → `XII`); a PEP 263
  declaration naming another codec, since `main` checks UTF-8 (line 212) but `ast.parse` receives the bytes (line 183)
  and decodes them by the declaration, so non-ASCII numerals become non-numeric characters [I]; and the magnitude band
  that group separators and magnitude words still show (`<N>,<N>,<N>`, `<N> million`). A remedy, if wanted: also mask
  a character whose NFKD form holds a numeric character; parse the decoded text, or refuse a declaration other than
  UTF-8.
- (g) **Name sets of the view.** `_aliases` maps an alias of `from … import …` to the bare name (lines 98–100), so
  calls such as `copy` from `shutil`, `replace` or `rename` from `os` and `load` from `json` are not listed as file
  access, and `run` from `subprocess`, `getenv` from `os` or `environ` from `os` are not listed under process and
  environment; names such as `isfile`, `isdir` and `getsize` of `os.path`, `read_sql`, `read_hdf`, `to_excel`,
  `TemporaryDirectory` and `connect` are not in `FILE_ACCESS`; `ast.walk` is listed as file access ("walk"); `Path`
  and `PurePath` are path construction rather than file access. The view shows less, never more; the names still
  appear among the imports and calls; Q-1 to Q-6 back it.
- (h) **G-3 in module-level mode** shows nothing of any test or fixture body, so Q-1 applies to every test file and Q-2
  to every fixture of the full suite; §T (lines 477–479) gives about 0.25 day [I] without the count it assumes.
- (i) **Exit code.** §E (line 253) passes `<exit code>` to the table tool without saying how it is captured (for
  example at once after pytest, before any other command), and the tool trusts the argument. M13 (line 220) records
  "the exit code" without the word form of M9 (line 216); under M-B its digit would be masked.
- (j) **Plan §6** (line 87): "so no record shows a number". Records not taken from such output (commands, copy folder
  names, the Owner's SHA-256 in a proof acceptance line) hold numbers; contract §F.2 item 4 (lines 356–360) is exact.
- (k) **Node IDs under M-B.** A test name with a numeric character shows masked in the table and cannot be written
  back as a node ID; an exclusion under U-3 by function then falls back to the file.
- (l) **The `rtk` check.** In this session `wc -l` on two files, after other commands separated by `;`, ended with a
  line `Σ 97` [V]; the hook rewrites more forms than `wc -l` run alone. The `[PROPOSED]` sentence still chooses the
  form in which rewriting was seen in two sessions; a line `total` shows only that this form was not rewritten.
- (m) **Findings table draft 06** (checked, not relied on): its line references match r6 and plan r6 (S32a-22 row:
  3–17, 19–31, 72, 327–332, 348–355, 356–360, 361–370, plan 87; S32a-23 row: 314, 319–323, 334–342, 383–385, 278, plan
  47 and 50, 83; S32a-24 row: 371–380, 278, 314, 478, 512; S32a-25 row: 261–266, 217, 399, 430, 496, plan 43; S32a-26
  row: 251, 343–347, 216, 510, 259, 246–255; blanks: 8, 368, 495). Its "Scope of candidate r6" names neither
  "non-decimal" (S32a-28) nor the removal of "as executed" from M9; its S32a-22 self-check does not see S32a-27 or
  S32a-28.

## Evidence for a mark removal after option (ii) (the Owner's request of 23:11, item (4))

**Frame.** Under OD-P3-107 item (5) the reviewer may recommend removing a rule-4 mark only at a review or re-check,
with supporting evidence and a written explanation; only the Owner decides, in writing, why the finding does not, or no
longer does, meet the definition of item (4) ("can affect leakage, a false PASS, a metric, reproducibility or data
protection (the Holdout included)"). A mark removal does not resolve or close a finding, change its classification or
lift a stop under item (2) or (3); the finding stays MATERIAL until a downgrade takes effect. This re-check is the last
one outside the limit, so a recommendation needs a further review or re-check that the Owner orders under items (6)
and (8), after the maintenance checkpoint.

**What the five findings rest on.** S32a-1 (copies and reads that could show values on the never-output list), S32a-13
(reads of the tests and of `src/config.py` through a mask with a threshold), and S32a-18, S32a-22 and S32a-28 (defects
of the inner mask) can each affect data protection only when a protected value is present in, or derivable from, what
STEP 3.2 reads, copies or runs. The evidence must therefore show that no protected value, in any form, is there.

**Evidence a reviewer would need** (each as a confirmed record or a reviewed artefact; no value ever written in it):

- **E1 — Scope list.** The Owner's list of the protected values by name and kind (the never-output list of `OD31-20`,
  absolute row counts included, and any other value the Owner names), never by value, with the Owner's statement that
  it is complete.
- **E2 — The move.** The maintenance checkpoint's contract, its review report with no open MATERIAL or rule-4 finding,
  and its commit; the new location outside the repository, outside every copy root, draft folder and backup, and not in
  the path list of §E; how the code reads it at run time.
- **E3 — Completeness of the removal,** checked by someone allowed to read `src/` and `tests/` (the Owner): a scan of
  every tracked file under `src/` and `tests/` at the exact commit from which the copies are made (and at the merge
  commit of M13), for every value of E1 in every written form: plain decimal; grouped with any separator (`,`, `.`,
  `_`, `'`, U+2019, spaces); scientific notation; hexadecimal with and without prefix, in both cases; octal; binary;
  English and Vietnamese words; in code, strings, comments, docstrings, test names, parametrize IDs and data files under
  `tests/`. The scan program is read by a reviewer (code only) and run by the Owner in the Owner's own terminal; it
  reads the values from the Owner-only location, never from a command line, and prints only per-form counts (all
  zero), the commit and its own SHA-256.
- **E4 — No derivation.** The Owner's attested check that no value left in `src/` or `tests/`, alone, combined with
  another value left there, or combined with a published fact about the dataset, gives a value of E1 exactly (for
  example a total with a split fraction, or a difference of two counts in a test expectation); the check names the
  constants it covered.
- **E5 — No run-time route in the copies.** The run-time reader of the new location fails closed and prints nothing
  when its location is not given; tests in a copy run without it (`env -i` clears the setting; the location is not
  under `HOME` or the copy root, or is unreadable there), shown by a synthetic test and by the name list; every test
  that needs the values is listed under U-3.
- **E6 — Records and history.** No record of STEP 3.2 (proofs, decision sheets, evidence 18, `docs/18`) and no draft
  or backup made from a copy holds a value; copies are made only from commits after the move, by `git archive` of
  named paths, which exports no history [I]; the earlier commits that hold the values are never copied (M10 name
  lists).
- **E7 — Order.** E1 to E6 are recorded before the review or re-check, which then weighs the residuals of the tools
  (S32a-27, S32a-28, S32a-29 (f)) against E1 to E5 and states, finding by finding, why it can no longer affect data
  protection.

**Per finding.** S32a-1: E1, E2, E3 (`src/` and `tests/` at the copy commit), E5, E6. S32a-13: E1, E3 with
`src/config.py` and every test of G-3, E4. S32a-18, S32a-22 and S32a-28: E1 to E5. For S32a-28 the rule-4 mark concerns
data protection only; its MATERIAL classification on the registered-decision side stays until the Owner records the
reading of item 8 on the non-decimal rule or the rule is applied, since a mark removal is not a downgrade.

**Not enough on its own:** the implementer's statement; a scan by field name only; a scan of `src/config.py` only or
of the decimal form only; a scan of a commit other than the copy commit; the name list; the hygiene test; the
self-test of the mask; a closed maintenance checkpoint without E3 and E4.

## Checks without finding

1. **Order and records.** The entry of commit `5eb2f00` records the order of this re-check, its scope, the last stop
   rule and the decisions of 21:54 +07 (items 4 to 15, journal lines 3688–3734), and was committed before this
   re-check (the journal's last commit equals the Owner's fill-in; `git diff --quiet` exit 0). Plan r6 §2 (lines
   22–37) puts this re-check first.
2. **Stop text.** Status lines 19–30, §B item 7 (line 183), U-0 (line 487) and plan status line 10 name S32a-22.
3. **No other relaxation.** Apart from S32a-28 and the M9 wording, no hunk removes or weakens a BLOCKED clause, gate,
   stop condition or Holdout, leakage or data-protection control; §Q keeps "any other sign that the `rtk` hook is on".
4. **Synthetic only.** The self-test reads only files of its own folder (lines 15, 21–25) and runs the tools only on
   them (lines 38–43); the tools open only their argument and their own folder's modules.
5. **Blanks.** `<second out-of-limit entry commit>` stands only in contract lines 8, 368 and 495, none in the plan;
   intended, as the Owner stated.
6. **Labels.** The non-N numeric extension (lines 349–350), the process and environment heading (lines 336–338), the
   question list (line 372), the exponent words and the bands (lines 144–145) and the `wc -l` form (line 264) are
   labelled `[PROPOSED]`.

## Stop (OD-P3-107 item (3))

At 23:08:51 +07, after reading decision 6 of the entry of commit `ed32174` and decision 8 of the entry of commit
`382f7d1`, I recognised S32a-28 as a finding about data protection, the Holdout included. I stopped every read and
reported it to the Owner in chat at once, with the evidence, the classification, S32a-27, the activities since I first
noticed the mechanisms and the reads that remained (none). At 23:11 +07 the Owner decided: "(1) Lệnh dừng theo mục (3)
áp dụng cho S32a-28, cùng phạm vi với S32a-1, S32a-13, S32a-16, S32a-18 và S32a-22: CÓ. (2) Chọn A: tiếp tục phiên
này, không đọc thêm tệp nào; chỉ tạo thư mục step32-contract-r6/review, viết hai báo cáo tiếng Anh và dán nguyên văn.
(3) Ghi nhận các sai lệch đã nêu: CÓ. (4) Trong báo cáo S32-a, nêu phương án sửa ở mức thiết kế cho S32a-27 và S32a-28
và rủi ro còn lại của từng phương án; nêu thêm: nếu các giá trị nhạy cảm được dời khỏi src/ và tests/ theo phương án
(ii), bằng chứng nào đủ để reviewer có thể đề nghị gỡ dấu rule-4 của S32a-1, S32a-13, S32a-18, S32a-22 và S32a-28 theo
OD-P3-107 mục (5): CÓ. (5) Biện pháp cho S32a-28 theo mục 7 của mục nhật ký 5eb2f00 tôi quyết sau khi có báo cáo: CÓ."
Everything after 23:11 ran under that decision: one `date`, the `mkdir` of the review folder, and the Write tool for
the two reports.

Activities between first noticing the mechanisms (S32a-28 while reading `mask_digits_mb.py`, S32a-27 while reading
`structure_view_mb.py`, both after 22:47:47; the minute was not recorded) and the stop, all read-only and within the
prompt's read list: the remaining tools, synthetic files and recorded result; the four diffs recomputed and compared;
the contract and plan diffs; `grep -n` of contract r6, plan r6, change list draft 12 and rows draft 11; the journal
lines 3268–3359 and 3475–3660; the PV5 report of the second re-check outside the limit; the PV5 diffs; the printable
characters of the two invalid-UTF-8 files; STEP 3.1 contract line 763 (`OD31-20`); PHASE 3 plan lines 583–584
(OD-P3-107, OD-P3-108). No git command, write, run, copy, or read under `src/`, `tests/`, `data/`, `artifacts/`,
`__pycache__` or the `rtk` folder took place in that time.

## Method, reads, commands and deviations

- Read (Read tool, `sed -n`, `grep -n`): the prompt; candidate r6 contract and plan in full; the r5 → r6 diffs in full;
  the three tools, `selftest_mb.py`, the synthetic module, both JUnit files, the bad-syntax file and the recorded
  result in full; the two invalid-UTF-8 files as printable characters and byte counts; the findings table draft 06; the
  S32-a report of the second re-check outside the limit in full; the journal entries of commits `1a03053` (lines
  3268–3359), `ed32174` (lines 3475–3560), `382f7d1` (lines 3562–3659) and `5eb2f00` (lines 3661–3763); `OD31-20` (STEP
  3.1 contract line 763); the PHASE 3 plan rows OD-P3-107 and OD-P3-108 (lines 583–584). For the PV5 checks: the PV5
  report of the second re-check outside the limit, the diffs of change list draft 11 → 12 and rows draft 10 → 11, and
  `grep -n` of both drafts.
- Not read: the journal entries of commits `9c09198` and `d8063b6` and the note of `1f12c98`; `docs/17-phase-3-intake.md`;
  `README.md`; the PHASE 3 plan rows other than OD-P3-107 and OD-P3-108, and §17; candidate r5 and the r5 tools beyond
  the diffs; `data/`, `artifacts/`, `.venv/`, `docs/quyet-dinh-da-chot.md` or any copy, evidence 09, the DEC-060
  evidence file, A.10, A.14, any file under `src/` or `tests/`, `requirements.txt`, the `rtk` outputs, any
  `__pycache__` folder, session transcripts, any drafts file not named in the prompt.
- Commands: `shasum -a 256` (once alone on the prompt, once with `-c` on a list given by `echo`); `git log -1
  --format=%H -- <file>` and `git diff --quiet HEAD -- <file>` on five repository files; `diff -u`, `diff` and `diff`
  with process substitution and `tail -n +3`; `grep -n`, `grep -c`; `sed -n`; `cut`; `tr`; `wc -l`, `wc -c`; `echo`;
  `date`; `mkdir` of `step32-contract-r6/review`; the Write tool for these two reports. No `python`, self-test,
  `pytest`, `git archive`, `*`, `find` or `ls`.
- Deviations (acknowledged by the Owner at 23:11, item (3)):
  1. The `rtk` hook reformatted the output of `wc -l` (single-file counts without the file name; a total line `Σ 97`
     for two files); whether it kept any output in its folder is not known to me; nothing there was opened.
  2. One `grep -n` of the journal's level-2 and level-3 headings (with `tail`) showed the titles of entries outside the
     read list; no body outside the list was read.
  3. The two git forms ran after `cd` to the repository, joined by `&&` and `;`, with `echo "rc=$?"`; each named one
     file.
  4. A shell `for` loop, variable assignments (`D=…`) and input redirection (`<`) were used around permitted commands.
  5. The environment saved one long command output (the comparison of the PV5 diffs in unified form) to a file in the
     session's tool-results folder; I did not open it.
  6. Repository reads made after I first noticed the mechanisms and before the stop (listed under "Stop").
- No file changed except these two reports, in the new folder `~/CREDIT09-local-drafts/step32-contract-r6/review/`.
  Their SHA-256 values were not computed: the Owner's decision of 23:11 allows no further read. Neither report is
  mirrored to the backup repository by me (the command table does not allow it).

## Open questions for the Owner

- S32a-28: the decision under item 7 of the entry of commit `5eb2f00`; the reading of item 8 on the non-decimal rule of
  decision 6 and decision 8.
- S32a-18, S32a-13 and S32a-1: closure and the lifting of the stop stay with the Owner; the reviewer's result is
  "partly resolved", pending S32a-28. S32a-22: reported resolved; closing it is the Owner's.
- S32a-23, S32a-24 and S32a-25: reported resolved; their NON-MATERIAL records under item (7) and closure are the
  Owner's.
- S32a-27: classification and remedy.
- S32a-29: (a) to (m), wording, evidence and coverage points.
