# S32-a — re-check outside the limit (OD-P3-107 item (8)) of candidate r7, revision 3: STEP 3.2 contract and plan against r6, and the tools of §F.2 in `tools-rev3/`

**Session clock (`date`, +07, 26/10/2026):** prompt SHA-256 checked at the start, before 00:51; file checks from
00:51:05; reads and checks until 01:15:34; review folder created at 01:17:21; this report written from 01:17. No stop
under OD-P3-107 item (3) was needed (see "Item (3)").
**Reviewer:** a fresh session that wrote none of the reviewed files and ran none of the earlier reviews or re-checks.
Before the review the Owner only had the session renamed.
**Subject and order:** S32-a under OD-P3-107 item (1) and OD-P3-115. This is a re-check outside the limit, ordered by the
Owner under item (8), with the scope of row OD-P3-127 (rows draft 12) and of items 5 to 8 of the journal entry of commit
`2af759d6a8c01b5fd92e0f5c12d15ea271b3c01c`. It checks only the changes: candidate r6 to candidate r7 revision 3 (and
revision 2 to revision 3), and the code of the tools in `step32-contract-r7/tools-rev3/` with their self-test files,
read and never run. Unchanged text is checked only where it bears on a MATERIAL or rule-4 issue. Findings `S32a-n`; PV5
has its own report and IDs. Nothing here is decided, closed or downgraded by the reviewer. I lift no stop on S32a-1,
S32a-13, S32a-16, S32a-18, S32a-22 or S32a-28.
**Prompt:** `~/CREDIT09-local-drafts/step32-contract-r7/recheck-outside-limit-4-prompt-draft-03.md`, SHA-256
`00979ec7dfca3ac3a506bc5d0edff03567122188bfc86ed4b5bf4fefa67d93ac`, equal to the value of the Owner's message of 00:49
+07. That message filled `<third out-of-limit entry commit>` = `2af759d6a8c01b5fd92e0f5c12d15ea271b3c01c` and forbade
running Python, scripts or self-tests. Its command table allowed `shasum`, `diff`, `grep -n`, `sed -n`, `wc`, `tail`,
`date`, `cut`, `tr` and `echo`; `mkdir` of `step32-contract-r7/review`; and `git log -1 --format=%H -- <file>` and
`git diff --quiet HEAD -- <file>`. It denied `python`/`python3`, `pytest`, `find`, `ls`, `git archive` and any command
that touches `src/`, `tests/`, `data/` or `artifacts/`.

## SHA-256 checks (`shasum -a 256 -c` on a list given by `echo`, each file by its full path; all under `~/CREDIT09-local-drafts/`)

Every recomputed value equals the value of the prompt (39 files, all "OK").

| File | SHA-256 (expected = recomputed) |
|---|---|
| `step32-contract-r7/execution-contract-candidate-r7-rev3.md` | `715805b3eba892d781cce9fe8c387ee3b0b8bd016025d4db3c122bb219496cbe` |
| `step32-contract-r7/execution-plan-candidate-r7-rev3.md` | `1bd3ee99063bd3653508c12b636db49d9b604c52dea24df75da9e068e66396a0` |
| `step32-contract-r7/contract-r6-to-r7-rev3.diff` | `dd92b8ae12f796ec5466a10ab2c57ce8c55da14ade42d1fdaff28c80be1e1ca1` |
| `step32-contract-r7/plan-r6-to-r7-rev3.diff` | `80bedb9ed4d81cfc7378f96334167780749c4d4f76599eafd22b6df4501951af` |
| `step32-contract-r7/contract-r7-rev2-to-rev3.diff` | `6288889877ee96dcbfff02916feec2b1c59de1d64084aabba36c5a4b01c339d3` |
| `step32-contract-r7/plan-r7-rev2-to-rev3.diff` | `08f68e5f505bf2832500ddba662d7fd3fe190a2ea220e005938942148693c167` |
| `step32-contract-r7/tools-rev3/mask_numeric_r7.py` | `7999162b73f501d2f46ca97479fd8ab3706a40486628b4cc6f5abee7f619ef6b` |
| `step32-contract-r7/tools-rev3/selftest_r7-results-2026-10-26.txt` | `91d49906739693646c1b0624193893a5efccbbad9a21ff0d430e6c3b3db1f836` |
| `step32-contract-r7/tools-rev3/selftest_r7.py` | `b74ad033ca2f3ca023a27630f90b5cc0cdd88f12356ed0ef0c87d213175335bf` |
| `step32-contract-r7/tools-rev3/structure_view_r7.py` | `f5a0bb64a9b8ad0e3cfe686d59c04903ea079d2d61edd6e9208f904e45debadb` |
| `step32-contract-r7/tools-rev3/synthetic_bad_encoding_r7.py` | `372f78b76d8cafd692b02a7e8ad1d6fbc9b8a8f3acd9ac286862b15fd60c5437` |
| `step32-contract-r7/tools-rev3/synthetic_bad_encoding_r7.txt` | `c758bf2b7944128cc4f16f24a284d0d6274da6a12a07af89d4fb738444524fb0` |
| `step32-contract-r7/tools-rev3/synthetic_bad_syntax_r7.py` | `20e9f63ee78a0096e5edfe099fb30fd2f90b7e2f47ee00f8c80c5017d3037473` |
| `step32-contract-r7/tools-rev3/synthetic_encoding_r7.py` | `b957edc4a5ad4dd30e1843c55917a42b2e7fa1b0898b102c4230185ce9635c90` |
| `step32-contract-r7/tools-rev3/synthetic_escape_r7.py` | `8222db0f31d0d73ecaba02a902e905bdfcfc822a8e9c613792b5536466849a1a` |
| `step32-contract-r7/tools-rev3/synthetic_junit_malformed_r7.xml` | `9ae01b8714e00e4cbfbbabca471c70e2662b76bb6b10ed640321c29771956e2b` |
| `step32-contract-r7/tools-rev3/synthetic_junit_r7.xml` | `c56f70173c2b8b8c0612fcb75e9f99b0bc0ced47a90188cc084a4d796f6b913c` |
| `step32-contract-r7/tools-rev3/synthetic_log_r7.txt` | `9955c051a941829872d63c6d05a4d0fe8142c8317aeca8dafc6753242cecefa4` |
| `step32-contract-r7/tools-rev3/synthetic_module_r7.py` | `1d540fb06b8f51fcbe4053aba15a46272019c34acb1b02188906d98f7703970a` |
| `step32-contract-r7/tools-rev3/test_results_table_r7.py` | `9a7b7361bbcea2577b46846d920f5b0b4bedd21eaa1735a936dedc3928aa6eeb` |
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-13.md` | `1d8bf9e36b4b2bb43b91397536a63875b3df3d5ec40d35dff00fcb5bd67fe2fd` |
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-12-to-13-final.diff` | `a4d71940d2400a3572bf08a9fa669bada750dd239ad286e3078a3de6ea11fa9b` |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-12.md` | `7c5304414f72dfa8f28b6186af5af83ff5ff525343bf6e5c84e49643ec93123a` |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-11-to-12.diff` | `daeb744f38cf9539d38c71670daf9d36a4a46fe239cbd0bcdef88d0683ad1579` |
| `step32-contract-r7/findings-handling-table-draft-07-rev3.md` | `df275082bc014fd7269934a80730aafe03338d8894c428b85c34a4bdf696ac53` |
| `step32-contract-r7/execution-contract-candidate-r7.md` | `6c1873250c2b7838f90aed525c3ef5aa4c1c58b28261a720c246439181838022` |
| `step32-contract-r7/execution-contract-candidate-r7-rev2.md` | `7c96d845e18c3c314d4359bc8316a4a86186b45094ad40b3f2cd611a9cf4f743` |
| `step32-contract-r7/tools-rev2/mask_numeric_r7.py` | `015f3471271cde48b35d635df590580bb9631c05fe0db738e56e119d826e3488` |
| `step32-contract-r7/tools/mask_numeric_r7.py` | `f53da547d6d0a4ff12e3d81c3133c59f2d1c8c6a0cee31c17ec5d1f693a7e49a` |
| `step32-contract-r6/execution-contract-candidate-r6.md` | `183e6da04e4013386798ecc09c63c874e8d084b07e9c6d629f548ed7e59e89ec` |
| `step32-contract-r6/execution-plan-candidate-r6.md` | `3247bc8c9c11aacfee2913038ed6410af8faca04a59c29817d1941711b94e337` |
| `step32-contract-r6/tools/mask_digits_mb.py` | `54da12e972a5d97f705b2776dd6462ac45aa6def7a6af54ba7a4678f5a1aa75a` |
| `step32-contract-r6/tools/structure_view_mb.py` | `76ec4261504c1bf1180b300313ffb2abea676773b8e1f6b056a576b6a278bd62` |
| `step32-contract-r6/tools/test_results_table_mb.py` | `3aad6de1686be66b40b9ebb31c0271244160311861832fd1e13e102f72fb1797` |
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-12.md` | `0563d48e9597603cfa599277d5bcbc91c595cd8c88e1f3ad20d0209843d31fbe` |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-11.md` | `b946b4cdb8d6e4bb26a7ae41c338d06e2c40c86a2438c813232bdb678e80a71e` |
| `step32-protocol-v5-r1/protocol-phase-3-v5-draft-06.md` (unchanged) | `110fb77f86976d11d9f1195ad8e2ca63e13dd31f73a71a5ec0abcc12bea88996` |
| `step32-contract-r6/review/s32a-recheck-outside-limit-3-report.md` | `450879c2798590daaff62fd6dd79f0058314b7c2db5561787327d7c9893e432d` |
| `step32-contract-r6/review/pv5-recheck-outside-limit-3-report.md` | `4101f74c01315da5095643605ec8641d7039956ec0396b596d881f8e52293cbc` |

Repository (read-only), `git log -1 --format=%H --` and `git diff --quiet HEAD --` (exit 0, "clean", for each), one file
per command: journal `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` →
`2af759d6a8c01b5fd92e0f5c12d15ea271b3c01c`, equal to the Owner's fill-in, so the entry that orders this re-check is
committed; PHASE 3 plan `884e7dc798d7bafe23ef024a64d115836f8abdb4`; protocol `42b080e39ebba114bed1104bac413bcdab994fd9`;
STEP 3.1 contract `7c79cc530264fd67ba5d4e4490811565eb8606e8`; `docs/17-phase-3-intake.md`
`4bd5b9ffa1981e42a181eb81749e24812686bdd5`; `README.md` `5ef25a0c39bfce5f58743a1458cfac48453f7204` (checked only, not
read).

Diffs: `diff -u` of contract r6 → r7 revision 3, of plan r6 → r7 revision 3 and of contract revision 2 → revision 3,
recomputed, equal the three provided diffs from their third line on (`diff` of the two outputs, exit 0 for each). The
plan diff revision 2 → revision 3 could not be recomputed: plan revision 2 is not in the read list. It was read as
provided (one hunk, the status paragraph), and its "+" side matches plan revision 3 lines 3–12 by reading.

## Verdict

**PASS WITH CONDITIONS — no open MATERIAL or rule-4 finding in the results of this re-check. This is not an AG-0
decision.**

- **S32a-28 — RESOLVED.** The prefixed rule of item 9, with the supplement of 23:54 +07 (NFKC, the hexadecimal
  floating form) and the decisions of 00:13 +07 (Nd digits written as ASCII digits; the adjacent-token rule, also in the
  fraction and the exponent), is in place in contract §0, §F.2 (preamble, items 3 to 5 and the new item 7), in
  `mask_numeric_r7.py` and in the self-test.
- **S32a-1, S32a-13 and S32a-18 — RESOLVED.** Their remaining part was S32a-28.
- **S32a-27 — RESOLVED.** The parser warnings are suppressed and the self-test checks standard error.
- **S32a-29 (a) to (m) — handled** as items 10 to 12 state.
- **Scope of r7.** Every hunk of r6 → r7 revision 3 and of revision 2 → revision 3 belongs to items 9 to 13, with the
  supplement and the decisions of 00:13, or to a reference those remedies need.
- **New:** one NON-MATERIAL finding, **S32a-30**: a lone surrogate in a string argument makes the structure view print
  a Python traceback, not its fixed line. One OBSERVATION, **S32a-31**: wording, evidence labels, and forms outside the
  decided definition, named for the Owner.
- **On the PV5 side**, PV5-18 (NON-MATERIAL) concerns the text of OD-P3-127, which the contract cites; see the PV5
  report.
- **Conditions that stay with the Owner:** the closure of S32a-1, S32a-13, S32a-18 and S32a-28 and the lifting of the
  stops under items (2) and (3) (OD-P3-107 items (2), (4) to (6)); the record of S32a-30 under item (7) and its
  remedy; the points of S32a-31; the blanks filled at commit; the Owner's rerun of the self-test at AG-0 (U-8); and
  every other AG-0 condition of contract §B and §U.

## Check 1 — S32a-28 in the contract and the plan (items 4 and 9 of the entry of commit `2af759d`, journal lines 3794–3796 and 3812–3830)

| Location | r7 revision 3 | Result |
|---|---|---|
| Status and stop lines | lines 3–19: OD-P3-127, the supplement of 23:54 and the decisions of 00:13, `tools-rev3/`, the first version and revision 2 superseded. Lines 21–34: S32a-28 from 23:08 +07, applied at 23:11; S32a-22 to S32a-25 closed at 23:31; the tools run only on the synthetic files of `tools-rev3/` | in place (lettered citation "item C.1", S32a-31 (f)) |
| §0 | line 60: r7, OD-P3-127. Line 76: every prefixed hexadecimal (integer or floating), octal or binary number is found on the NFKC text, with every Nd digit written as an ASCII digit, and masked whole; every character with a numeric value is masked, the NFKD rule included; the residual risks are in §F.2 item 7; `tools-rev3/`. Line 77: the exit code is taken right after pytest | in place |
| §F.2 preamble | lines 338–345: the decisions of 23:31, 23:54 and 00:13; "removes every prefixed number and every numeric character"; the residual risks in item 7; `tools-rev3/`; the standard-error rule | in place (the standard-error statement: S32a-30) |
| §F.2 item 3 | lines 364–389: NFKC one character at a time; Nd written as ASCII by `unicodedata.decimal` (00:13); the token with a fraction, absent digits before the dot allowed, and an exponent (23:54); octal and binary; every original character that a token covers is masked (`０ｘ１Ｆ`, the letter digits); the adjacent-token rule as an Owner decision, with no `[PROPOSED]` (00:13); the numeric class with NFKD/NFKC; masking on the original characters (`Ⅻ`); the second check in the same normalised form; the replacement sentence | in place (wording point S32a-31 (b)) |
| §F.2 item 4 | lines 390–394: "keeps only the letters that the mask leaves" | in place |
| §F.2 item 5 | lines 395–419: reference masks, the cases of 23:54 and 00:13, the comparison with `int(s, 0)` and `float.fromhex(s)` | in place (wording point S32a-31 (c)) |
| §F.2 item 7 | lines 429–437 | in place (check 4) |
| Plan | status lines 3–12 name the supplement and the decisions of 00:13. §6 line 89: "The inner mask M-B replaces every prefixed hexadecimal, octal or binary integer whole and removes every numeric character" | the prefixed rule of 23:31 is in place. The floating form of 23:54 and the NFKC and Nd steps are not stated (S32a-31 (a)) |

`grep -c` on contract and plan revision 3: `non-decimal` 0 and 0; `mask_digits_mb`, `structure_view_mb`, `selftest_mb`,
`step32-contract-r6/tools`, `other Unicode properties` and `is run on the same scan` 0 and 0; `as executed` 2 (M9
line 223, M13 line 227) and 0. `[PROPOSED]` inside §F.2 stands only at lines 353 (process and environment heading),
376 (the non-N numeric extension) and 421 (the question list). Item 7 has none.

**The replacement sentence** (lines 383–389), against item 8 of the entry of commit `5eb2f00` (journal lines
3704–3709) and item 4 of the new entry (lines 3794–3796):

- M-B replaces the four-digit threshold of decision 4 of `1a03053` (journal lines 3295–3301, "every integer of four or
  more digits") and of decision 6 of `ed32174` (lines 3514–3521).
- It replaces the M-A rules of item 8 of `382f7d1` for scientific notation and for units and magnitude words (lines
  3610–3613).
- The rule for integers in hexadecimal, octal or binary notation of decision 6 and of item 8 of `382f7d1` is kept, "in
  the prefixed form above", citing items 4 and 9 of the new entry.

Item 8 of `5eb2f00` drops exactly "the rules for scientific notation and for units and magnitude words, and the
four-digit threshold". Item 4 states that it did not withdraw the non-decimal rule. **The sentence agrees with both.**

## Check 2 — the tools (read as text; nothing run)

### `mask_numeric_r7.py` (103 lines; `diff -u` against `tools-rev2/`: only the docstring and `_detection_form`)

- **Detection text** (`_detection_form`, lines 46–59). Each character is NFKC-normalised on its own. Every resulting
  character of category Nd is replaced by `str(unicodedata.decimal(part))`. `origin` maps every position back to the
  index of its original character. This is exactly the step of 00:13 +07, and of item 9 for NFKC (23:54).
- **Token pattern** (lines 27–32). `0[xX]`, then either at least one `_HEX_DIGIT` with an optional `.` and
  `_HEX_DIGIT*`, or `.` with `_HEX_DIGIT*`; then an optional `[pP][+-]?` with `_EXPONENT_DIGIT+`. `0[oO]` with
  `[1-7_]` or `0`; `0[bB]` with `[1_]` or `0`.
  - `_HEX_DIGIT` is `[1-9A-Fa-f_]` or a `0` not followed by `x`, `X`, `o` or `O`.
  - `_EXPONENT_DIGIT`, and the `0` of octal and binary, is a `0` not followed by any prefix letter.
  - Upper and lower case and `_` are as item 9 states. The pattern accepts slightly more than item 9 (`0x.` alone),
    which only masks more.
- **Adjacent tokens.** `0xface_0xbeef`, `0xFACE0XABCD`, `0o17_0x1F`, a `0` before `x` in a fraction (`0x1.a0xbeef`)
  and in an exponent (`0x1p10xbeef`) each end the previous token and start the next. By reading, every character of
  both tokens is masked. Inside a hexadecimal integer part or fraction, `0b`/`0B` continues as hexadecimal digits
  (S32a-31 (b)).
- **Masking on the original characters** (lines 69–83). `hidden` starts from `is_numeric_char` of each original
  character. Every original character under a match is then hidden. Runs become `<N>`; every other character is kept as
  it was. A character such as `Ⅻ` (Nl) is hidden directly. A full-width or native-digit token hides its original
  letters through `origin`.
- **NFKD rule** (`is_numeric_char`, lines 40–43): the character, its NFKD form and its NFKC form are tested for
  category Nd, No or Nl or a `unicodedata.numeric` value. **As item 11 (a) states.**
- **Second check** (lines 62–64, 84–85): the same class, `str.isnumeric`, `str.isdigit`, `str.isdecimal`, and
  `PREFIXED_NUMBER.search` on `_detection_form` of the result; anything left raises. Every character whose NFKC form
  holds an Nd digit is already hidden. So the detection form of the result holds no `0`, and the prefixed search can
  only fire after a defect of the loop [I].
- **Fails closed** (lines 89–97): a wrong call, a read error, a strict UTF-8 decode error or a mask error prints
  `FAILURE_TEXT` (line 33) on standard error and returns 2. The write (line 98) is outside the `try`. Its input is
  strictly decoded UTF-8, which holds no surrogate, so the write cannot fail on encoding [I].
- **Python's readers.** By reading against the grammars of `int(s, 0)` and `float.fromhex(s)`:
  - `int` accepts ASCII prefix letters only, Nd or ASCII digits, and `_` between digits.
  - `fromhex` accepts ASCII only and an optional `0x`.
  - Every string either reader accepts with a `0x`, `0o` or `0b` prefix is covered whole by the token pattern after
    the Nd step; surrounding whitespace or a sign is kept [I, by reading the code; not run].
  - `fromhex` input without `0x` is hexadecimal without a prefix, an accepted residual.

### `structure_view_r7.py` (247 lines; `diff -u` against the r6 view)

- **Warnings (item 10).** `ast.parse`, the alias map and the collector run inside `warnings.catch_warnings()` with
  `simplefilter("ignore")` (lines 207–211). **As item 10 states.**
- **Encoding (item 11 (b)).** `_decoded` (lines 194–201) decodes the bytes as strict UTF-8. It refuses a PEP 263
  declaration other than `utf-8`/`utf8` (after lower-casing and `_` → `-`) on the first two lines. `ast.parse`
  receives the decoded `str`, for which Python ignores a declaration [I]. **Both alternatives of item 11 (b) are
  applied.** Wording point S32a-31 (e).
- **`from X import y` → `X.y` (item 12 (g))** (lines 110–113; `_kind` now tests `"." in resolved`, lines 117–128).
  - `shutil.copy`, `os.replace`, `os.rename`, `json.load`, `subprocess.run`, `os.getenv`, `os.environ[...]` (also as
    `environ[...]`) and `os.environ.get` are listed through aliases.
  - `isfile`, `isdir`, `getsize`, `read_sql`, `read_hdf`, `to_excel` and `TemporaryDirectory` are in `FILE_ACCESS`.
  - `walk` and `connect` are listed only on a file-handling module (`sqlite3` added) or a `Path()` result, so
    `ast.walk` is not listed.
  - `Path` and `PurePath` are stated as path construction (contract line 352).
  - **The names of S32a-29 (g) are handled.**
- **Module-level mode** (lines 143–161, 212, 222). Function and method bodies, nested functions and lambda bodies are
  visited at depth + 1. Decorators, arguments (defaults and annotations) and return annotations are visited at the
  outer depth; class bodies at import time.
  - `OD31-20` (STEP 3.1 contract line 763) is "the module-level statements only …, never a function or method body".
  - Decorators, defaults and class bodies are parts of module-level statements that run at import. **Within
    `OD31-20`.**
- **Never runs the file.** It only parses (`ast.parse`); `_load_mask` executes the tool's own `mask_numeric_r7.py`
  (lines 46–51). **Yes.**
- **Fails closed** (lines 228–241): an argument, read, decode, declaration, parse or mask error prints `FAILURE_TEXT`
  and returns 2. **Exception:** the final `sys.stdout.write(view)` (line 242) is outside the `try` (S32a-30).

### `test_results_table_r7.py` (76 lines; `diff -u` against the r6 table: names, docstring and `FAILURE_TEXT` only)

- The table is built only when the second argument is exactly `"0"` or `"1"` (lines 19, 62–63); otherwise the fixed
  line is printed and the exit status is 2. The rows, outcomes, total line and final mask are unchanged from r6. **Yes,
  still only for exit code 0 or 1.**

### `selftest_r7.py` (369 lines), against items 9 to 12

| Requirement | Where | Result |
|---|---|---|
| Item 9: prefixed integers in strings, variable names, test names and logs; both cases; with and without `_` | `PREFIXED_CASES` lines 143–148; the log `synthetic_log_r7.txt` lines 1–3; the module lines 37–39 and 49–51; JUnit lines 10–12 | held |
| 23:54: `０ｘ１Ｆ`, `0x1.Fp3`, `0x.Fp1`, `0X1.8P-1` in strings, names, test names and logs | lines 149–152; log line 6; module lines 40–41 and 46–48; JUnit lines 13–14. A hexadecimal float cannot be a Python identifier (`.`), so "names" are dotted names such as `path_0x.Fp1` | held |
| 00:13: `٠x١F`, `०x1F`, `0x١F`, `0o١7`, `0b١0` in strings, test names and logs | lines 153–155; log line 8; module lines 43–45; JUnit lines 15–16 | held |
| 00:13: every case that `int(s, 0)` or `float.fromhex(s)` reads is masked to exactly `<N>` | lines 121–129 and 210–214 (candidates: the 40 cases, the 2 over-masking cases and 18 whole tokens, 45 distinct) | held |
| 00:13: a reference without the Nd step fails those cases | `mask_without_digit_step` lines 98–118, a faithful copy of the revision 2 `mask` (`diff` revision 2 → 3); lines 207–209 | held |
| Item 10: standard error empty on success and exactly the fixed line on failure; invalid escapes at module level and in a function body | `succeeded`/`failed_closed` lines 61–66, used for every tool run; `synthetic_escape_r7.py` lines 3–4 and 8; lines 292–305 with a reference parse without the filter | held |
| Item 11 (c): every code point scanned for the NFKD rule | lines 170–185 | held |
| Item 12 (c): a marker file created by the first statement | `synthetic_module_r7.py` line 3 (after the docstring, before every statement that can fail); `synthetic_escape_r7.py` line 2; check lines 246 and 321–323 | held |
| Item 12 (d): a method, a nested function, a lambda and a decorator | module lines 54–82; expected and forbidden strings lines 248–291 | held |
| Item 12 (e): the R-C forms verbatim, with forms outside the range | `rc_forms` lines 132–140: "as registered: yes/no", "largest difference exponent: …" from "below minus twenty" to "above plus five", "peak memory band: A" to "G", 20000 letter codes | held |
| Item 12 (g): `from` imports resolved | expected strings lines 249–268 | held |

**Reference masks, each against the decided rule** (contract §F.2 item 5):

- Decimal digits only (lines 186–188): leaves numeric characters on the full scan.
- Without the NFKD rule (lines 189–191): leaves exactly the characters numeric only through NFKD/NFKC.
- Without the prefixed rule (lines 215–221): differs on all 40 cases.
- The rule as first written (lines 217–224): leaves the letters of 4 of 4 adjacent cases, which the decided rule masks.
- The integer-only rule of the first version (lines 198–204): its pattern equals `PREFIXED_INTEGER` of
  `tools/mask_numeric_r7.py` by `diff`; it fails 8 of 8 floating cases.
- Without the NFKC step (lines 200–206): fails 4 of 4 full-width cases (label point S32a-31 (c)).
- Without the Nd step (lines 207–209): fails 10 of 10 native-digit cases.

**Each tells the decided rule from a weaker one** [I, by reading].

### Synthetic files

- **`synthetic_module_r7.py`:** digit patterns and round numbers (24680, 1 357, 31337, 123_456, 4.2e5, 98 765, 13579,
  86420, 3600, 97531, 11111, 22222, 500_000, 77_777 and small integers); numeral samples (①②, １２, ½, Ⅻ, 万, ㏠, ㍘,
  ㋀, 🈩, ⼀); and classic hexadecimal words and forms (0x1E240, 0xFACE, 0XABCDE, 0xc350, 0x_dead_beef, 0xface_0xbeef,
  0xFACE0XABCD, 0o17, 0O7_7, 0b101, 0B1_0, ０ｘ１Ｆ, 0x1.Fp3, 0x.Fp1, 0X1.8P-1, 0xABC, ٠x١F, ०x1F, 0x١F, 0o١7, 0b١0,
  0XBEEF).
- **`synthetic_escape_r7.py`:** `\d`, `\9`, `\477`, `\8`.
- **`synthetic_encoding_r7.py`:** a latin-1 declaration and `１２`.
- **`synthetic_log_r7.txt`:** the same kinds.
- **`synthetic_junit_r7.xml`:** 12.345, 123456, 24680, 13579, 97531, 11111, 22222, 20261, 33333, 44444, 7, ①,
  hexadecimal words, times 0.001 to 0.013, `tests="13"`.
- **`synthetic_junit_malformed_r7.xml` and `synthetic_bad_syntax_r7.py`:** 12345 each; both are identical by SHA-256
  to the r6 files.
- **The two invalid-UTF-8 files** (15 and 14 bytes, shown with `sed -n l` as `x = 1` / `rows` and `\377\376 12345`):
  identical by SHA-256 to the r6 files.

Every value is a digit pattern, a repeated digit, a round number, a hexadecimal word or a numeral sample; none carries a
project field name. Paths such as `data/raw` and `artifacts/splits_97531.json` appear only as strings of a module that
is never run. Whether any value coincides with a protected value is not checked, by design.

### Recorded result (`selftest_r7-results-2026-10-26.txt`, 30 lines; Python 3.12.4; Unicode 15.0.0; PASS)

Recomputed from the code and the synthetic files by reading [I; nothing was run]:

- 1323 = 915 + 236 + 81 + 91 left by the decimal-only reference.
- 91 left without NFKD.
- 40 of 40 cases (counted in `PREFIXED_CASES`).
- 20 of 45: of the 45 distinct candidates, the readers accept `0XABCDE`, `0xc350`, `0x_dead_beef`, `0XDEAD_BEEF`,
  `0o17`, `0O7_7`, `0b101`, `0B1_0`, `0xFF_0b1010`, `0x1.Fp3`, `0x.Fp1`, `0X1.8P-1`, `٠x١F`, `०x1F`, `0x١F`, `0o١7`,
  `0b١0`, `0x1F`, `0x1.8p-1` and `0X.0P+0`.
- 20043 = 8 + 28 + 7 + 20000 forms.
- The eight expected log lines.
- The full-mode and module-level expected and forbidden strings, traced statement by statement through the pattern.
- The three warning lines of the reference parse (one per string literal with an invalid escape, module lines 3, 4
  and 8).
- The table rows A to M and "total: passed J, failed A, error A, skipped A".

**Consistent with the code**, with the header-label point S32a-31 (d).

### Every character, form or input found that passes the tools with a numeric meaning left, apart from item 13

| Input (synthetic) | Output | Cause | Finding |
|---|---|---|---|
| a listed call with a lone surrogate written as an escape, for example `open("\udcff.bin")` or `os.environ["\ud800"]`, in a file viewed by the structure view | standard error: a Python traceback ending `UnicodeEncodeError: 'utf-8' codec can't encode character '\ud800' in position <n>: surrogates not allowed`; nothing on standard output; exit 1 | the masked view keeps the surrogate (category Cs, no numeric value); the write is outside the `try` [I] | S32a-30 |
| `🔟` (U+1F51F), `💯` (U+1F4AF), clock faces (U+1F550–U+1F567), die faces (U+2680–U+2685), mahjong number tiles (U+1F007–U+1F021), playing cards (U+1F0A1–U+1F0DF), domino tiles (U+1F030–U+1F093), Braille digit patterns (U+2800–U+28FF) | unchanged | category So with no Unicode numeric value and no compatibility form holding one [I] | S32a-31 (g) |
| alphabetic numerals other than ASCII Roman: Greek with U+0374/U+02B9, Hebrew with U+05F3/U+05F4, Cyrillic with U+0483 | unchanged | letters and marks with no numeric value [I] | S32a-31 (g) |
| Roman numerals in non-ASCII Latin letters in a string or log (`ＸＩＩ`, `𝐗𝐈𝐈`) | unchanged | letters; their NFKC form is ASCII letters, not a numeral [I] | S32a-31 (g) |
| a prefixed number broken by a character outside the token pattern (`0xDEAD BEEF`, `0xFA​CE`, a combining mark or variation selector after a digit) | `<N> BEEF`, `<N>​CE` | the token ends at the break; the rest is hexadecimal without a prefix (accepted) | S32a-31 (g), for information |
| `#FF…`, `$FF…`, `&HFF…`, `FFh`, `%XX`, `&#x…;`, `float.fromhex` input without `0x`; `chr(n)` or `format(n, "c")` | letters kept | hexadecimal without a prefix; encoded data | accepted (item 13) |

## Check 3 — S32a-27 and S32a-29 (items 10 to 12), point by point

| Point | Remedy as the item states | Where in r7 revision 3 | Result |
|---|---|---|---|
| S32a-27 (item 10) | every parser warning suppressed; the self-test checks standard error on success and failure, with invalid escapes at module level and in a function body | view lines 207–211; contract §F.2 preamble lines 344–345, item 1 lines 350–351, item 5 lines 410–415; self-test lines 61–66 and 292–305 | in place |
| (a) second check | wording | contract line 380–382 ("the same definitions, with `str.isnumeric` …"); mask docstring lines 15–17 | in place |
| (b) reference | reference masks run | contract lines 397–401; self-test lines 78–118, 186–224 | in place (label point S32a-31 (c)) |
| (c) marker | created before every statement that can fail | module line 3; escape line 2; self-test lines 246, 321–323 | in place (S32a-31 (d)) |
| (d) coverage | method, nested function, lambda, decorator | module lines 54–82; self-test lines 248–291 | in place |
| (e) R-C forms | verbatim, with forms outside the range | contract §A item 4 lines 139–142, item 5 lines 147–155; self-test lines 132–140, 225–226 | in place |
| (f) (a) | NFKD rule | contract line 376–378; mask lines 40–43 | in place |
| (f) (b) | declaration refused or decoded text parsed | contract lines 348–350; view lines 194–201, 206–209 | in place (S32a-31 (e)) |
| (f) (c) | every code point scanned | contract lines 395–397; self-test lines 170–185 | in place |
| (g) name sets | `from X import y` → `X.y`; names | contract lines 351–353; view lines 24–39, 99–128 | in place |
| (h) §T | assumption and `[UNVERIFIED]` | contract lines 536–539 | in place |
| (i) exit code | `status=$?` right after pytest; M13 as a word | contract §E lines 258–261; M9 line 223; M13 line 227; §0 line 77; §F.2 item 2 line 361; `OD32-9` line 570 | in place |
| (j) plan §6 | records versus other numbers | plan lines 89–94 | in place (S32a-31 (a) on the same line) |
| (k) node IDs | selected or excluded by file | contract §E lines 269–271; U-3 line 550 | in place |
| (l) `rtk` check | what `total` shows; both observations | contract §E lines 273–277 | in place. Further evidence from this session [V]: `wc -l` on 21 files run as a command of its own ended with a line `Σ 4707`, and `wc -c` on two files after `;`-separated `sed`/`echo` commands ended with `Σ 29` |
| (m) "as executed" | restored in M9 | contract line 223 (also M13 line 227) | in place |

## Check 4 — the residual risks (item 13, journal lines 3842–3849)

Contract §F.2 item 7 (lines 429–437) lists:

- hexadecimal without a prefix, including `\x`, `\u`, `U+` and `int(..., 16)` (23:54);
- numbers written in words;
- Roman numerals in ASCII letters, including an identifier with `Ⅻ` that the parser normalises to `XII` (00:13);
- group separators and magnitude words, which keep the shape of a number (00:13);
- encoded data;
- over-masking as expected and safe, with `test_0xABC_case` → `test_<N>se` (23:54) and the added illustration
  `file_0xABC.txt` → `file_<N>txt`.

These are exactly the four risks accepted at 23:31, the supplement of 23:54 and the two risks added at 00:13. The
examples "base64 or a hash" and the second over-masking example only illustrate accepted items. **No `[PROPOSED]`
remains in item 7. In place.**

## Check 5 — S32a-1, S32a-13 and S32a-18 (and S32a-28)

- **S32a-28 — MATERIAL — rule-4 — RESOLVED.**
  - (a) The record: the replacement sentence agrees with item 8 of `5eb2f00` and item 4 of `2af759d` (check 1).
  - (b) The text: §0, §F.2 preamble, items 3 to 5 and 7.
  - (c) The tool: every prefixed token is masked whole on the normalised text, adjacent tokens included (check 2).
  - (d) The self-test holds the cases of items 9 and 13 with exact expected outputs and reference masks.
  - The plan's summary (S32a-31 (a)) states the integer rule only. It does not change the rule.
- **S32a-18 — MATERIAL — rule-4 — RESOLVED.** Design M-C with M-B inside is in place, and the inner layer applies the
  prefixed rule of decision 8 of 20:30 +07 (S32a-28 resolved).
- **S32a-13 — MATERIAL — rule-4 — RESOLVED.** The threshold of decision 4 is replaced as item 8 of `5eb2f00` states.
  An integer written in hexadecimal, octal or binary with a prefix is now masked whole.
- **S32a-1 — MATERIAL — rule-4 — RESOLVED.** Its remaining part, through S32a-18, was S32a-28.
- **Not counted as a remaining part of these findings:**
  - S32a-30, whose channel carries no value in a form such a value takes;
  - S32a-31, wording and forms outside the decided definition, which a value reaches only by deliberate encoding.
  - The Owner may weigh both before closing.
- I do not lift a stop and I do not close a finding: only the Owner does (OD-P3-107 items (4) to (6)).

## Check 6 — scope of r7 (OD-P3-127; items 9 to 13 with the supplement)

Contract r6 → r7 revision 3, 12 hunks (r6 line numbers):

| Hunk | Changes | Belongs to |
|---|---|---|
| 1 | title, status, stop | references; S32a-28 |
| 38 | Base, Plan, Decision rows, §0 heading, Tier B, the §27.2 row | OD-P3-127; rows draft 12 |
| 69 | §0 "Reads and outputs", "pytest output", the amendment row | items 9, 11, 13; 12 (i); rows draft 12 |
| 133 | §A items 4 and 5 | 12 (e) |
| 175 | §B items 2 and 7 | OD-P3-127; S32a-28 |
| 213 | M9, M13 | 12 (i), (m) |
| 248 | §E command | 12 (i) |
| 258 | §E | 12 (k), (l) |
| 324 | §F.2 preamble and items 1 to 5 | items 9 to 12 |
| 377 | item 7 | item 13 |
| 476 | §T, U-0, U-1, U-3, U-8 | 12 (h), (k); references |
| 507 | `OD32-9` | 12 (i) |

- **Plan:** 2 hunks: status, §1, §2 (references) and §6 (12 (j)).
- **Revision 2 → 3:** contract, 10 hunks: status, stop, "Plan" row, §0 "Reads and outputs", the §E tool path, §F.2
  preamble, items 3, 5 and 7, U-8. Plan, 1 hunk (status). Every one belongs to the decisions of 00:13 +07 (Nd step,
  adjacent-token rule, added residuals) or to the folder reference.
- **Findings table "Scope of candidate r7"** (lines 63–77; §A items 4 and 5 are in its (e) row): matches the hunks.
- **No other change found.** The lettered citation "item C.1" in the status line is a citation form (S32a-31 (f)).

## New findings

### S32a-30 — NON-MATERIAL — the structure view prints a Python traceback, not its fixed line, when a string argument holds a lone surrogate

- **Check:** 2.
- **Location:** `structure_view_r7.py`:
  - lines 78–81 (`_argument` passes a `str` constant through `mask` into the view);
  - line 225 (the view is masked and returned);
  - lines 229–241 (the `try`);
  - line 242 (`sys.stdout.write(view)` after the `try`).
- **Location, mask:** `mask_numeric_r7.py` lines 36–43 and 67–86 (a character of category Cs has no numeric value and
  is kept).
- **Contract statements it contradicts:** §F.2 preamble lines 344–345 ("prints only its fixed line there when it
  fails"); item 5 lines 414–415 ("every tool … prints exactly its fixed line on failure and fails closed"). Item 1
  line 356 ("shows nothing on standard output") still holds. The view's docstring (lines 13–15) names only read,
  decode, parse and mask errors, so a write error is outside it.
- **Self-test:** lines 245–323 hold no such case.
- **Evidence [I, by reading the code and from the known behaviour of Python 3.12; not run]:**
  - A Python string literal may hold a lone surrogate written as an escape (`"\ud800"`); `ast.parse` keeps it in the
    `Constant` value.
  - `mask` keeps it: it has no numeric value, and `unicodedata.normalize` returns it unchanged.
  - The view therefore holds it.
  - `sys.stdout.write` encodes to UTF-8 with the `strict` handler in a UTF-8 locale. It raises `UnicodeEncodeError`
    outside the `try`, so Python prints a traceback on standard error and exits with status 1.
  - In the C locale (UTF-8 mode, `surrogateescape`), `\ud800` still raises and `\udc80`–`\udcff` are written as raw
    bytes.
  - The traceback names the tool's own lines, the escaped code point and the position in the view.
  - The mask and the table cannot meet a surrogate: their input is strict UTF-8 or XML, which forbids surrogates.
- **Effect:** an output of a command that reads an existing file reaches standard error without the inner mask
  (§F.2 item 4), and the run fails with status 1, not 2. Nothing reaches standard output.
- **Why NON-MATERIAL and not rule-4.** The channel carries only Python's fixed format, the tool's own line numbers,
  one code point between U+D800 and U+DFFF and a position in the masked view. No value on the never-output list can
  pass in a form in which it is written. This is the same standard by which S32a-27 was classed NON-MATERIAL and
  recorded so by the Owner (journal line 3867). No value has been shown: the tools ran only on synthetic files (entry
  of `2af759d`, item 14 and "Activities of the implementer"). Not a finding under OD-P3-107 item (3) for the same
  reason (see "Item (3)"). The Owner may raise the classification.
- **Remedy options at design level, with residual risk:**
  - (1) Encode inside the `try` (`data = view.encode("utf-8")`) and write the bytes to `sys.stdout.buffer` after it.
    An encoding error then prints the fixed line and exits 2. Residual: a file with such a string cannot be viewed, and
    its proof questions go to the Owner's list or to U-3.
  - (2) Treat a character of category Cs as masked in `mask`, or refuse it, so the view stays encodable. Residual: none
    known for this channel.
  - (3) Apply (1) to all three tools for uniformity. A write error such as a closed pipe also prints a traceback, with
    no file content.
  - With each: a synthetic module with a lone-surrogate escape in a listed call at module level. The self-test checks
    empty standard output, exactly the fixed line and status 2, or, under (2), the masked view with standard error
    empty.

### S32a-31 — OBSERVATION — wording, evidence labels and forms outside the decided definition

- **(a) Plan §6 (line 89)** says the mask "replaces every prefixed hexadecimal, octal or binary integer whole". It does
  not state the floating form of 23:54 or the NFKC and Nd steps of 23:54 and 00:13; contract §0 line 76 does.
  - The plan revision 2 → 3 diff changes only the status.
  - The findings table (line 35) lists "PL7 §6 (line 89)" as a location of S32a-28, "in place".
  - The statement is narrower than the decided rule, never wider, and the contract governs.
  - Remedy: "every prefixed hexadecimal (integer or floating), octal or binary number, found on the NFKC text with Nd
    digits written as ASCII digits".
- **(b) Contract §F.2 item 3** (lines 372–375): "A `0` followed by a prefix letter starts a new token, also inside the
  fraction and the exponent".
  - In the tool (lines 27–28), `0b`/`0B` inside a hexadecimal integer part or fraction continues as hexadecimal digits,
    since `b` is a hexadecimal digit. The docstring states it (lines 8–10, "where they are not digits").
  - By reading, the tool masks at least as much as the literal rule in every case (a binary token is a subset of
    hexadecimal digits).
  - Wording only. Remedy: add "(except `b` or `B` inside a hexadecimal number, where they are digits)".
- **(c) The reference "without the NFKC step"** (self-test line 200; contract line 400) applies the pattern to the raw
  text, so it also lacks the Nd step. It still fails 4 of 4 full-width cases, as a reference with the Nd step but
  without NFKC would (`ｘ` stays non-ASCII). Label only.
- **(d) Evidence labels.**
  - The recorded result's first line (printed by self-test line 357) reads "self-test of tools/ (…)", while the tools
    are in `tools-rev3/`.
  - The claims that `structure_view_r7.py` and `test_results_table_r7.py` are identical to the first version (prompt;
    findings table line 34) and byte-identical to revision 2 (findings table line 84) are `[UNVERIFIED]` here: those
    files are not in the read list. The `diff` against r6 shows their content.
  - `synthetic_encoding_r7.py` has no marker statement. It is refused before parsing, so the "never executed" check
    does not cover it.
- **(e) The encoding refusal** (view line 197) looks at the first two lines by `str.splitlines()`. That also splits at
  form feed, vertical tab, U+001C–U+001E, U+0085, U+2028 and U+2029, where Python's tokenizer does not. A declaration
  after such a character is not refused. There is no effect on what is shown, since the decoded text is parsed and
  Python ignores a declaration in `str` input [I]. Contract line 349 ("may declare no other encoding") is slightly
  wider than the code.
- **(f) Lettered citations.** Contract status lines 6–7 say "as the Owner supplemented its item C.1 at 23:54 +07"
  (beside the committed citation "items 9 to 13"). The findings table cites "item C.1" (line 4), "item A" (line 81),
  "item E" (line 105) and "decision I.2" (line 102). S32a-26 (b) asked for citations by the committed record. Now that
  the entry is committed (`2af759d`), "item 9 of the entry of commit `2af759d`" can replace "item C.1".
- **(g) Outside the decided definition** (named for the Owner, as S32a-29 (f) was; not the basis of a
  classification):
  - Symbols with a numeric meaning but no Unicode numeric value: `🔟`, `💯`, clock and die faces, mahjong number tiles,
    playing cards, domino tiles, Braille digit patterns.
  - Alphabetic numerals other than ASCII Roman: Greek, Hebrew, Cyrillic.
  - Roman numerals in non-ASCII Latin letters in strings and logs (`ＸＩＩ`, `𝐗𝐈𝐈`). In identifiers the parser already
    turns them into ASCII letters, which item 7 accepts.
  - A prefixed number broken by a space, a zero-width or combining character, or a variation selector, whose remainder
    is hexadecimal without a prefix (accepted).
  - None of these is written by Python's formatting of a number. A value reaches them only by deliberate encoding, the
    nature of the accepted "encoded data" and "numbers written in words".
  - If wanted, item 7 can name them, or the mask can add the named So ranges.

## Checks without finding

1. **Order and record.** The entry of `2af759d` (journal lines 3765–3908) records the order of this re-check (item 7),
   its scope, the replacement of the last stop rule (items 5 and 8), the decisions of 23:31, 23:54 and 00:13 (items 9
   to 13), the drafts and tools (item 14) and the protocol hold (item 15). It is committed: the journal's last commit
   equals the fill-in, and `git diff --quiet` gives exit 0. Plan §2 (lines 23–24) puts this re-check first.
2. **Stop text.** Status lines 21–34, §B item 7 (line 190), U-0 (line 547) and plan lines 11 and 82–84 name S32a-28
   and keep the six-finding stop scope of item 1 of the entry.
3. **No relaxation.** No hunk removes or weakens a BLOCKED clause, gate, stop condition, or Holdout, leakage or
   data-protection control. §G, §Q, M10, U-9, G-1 to G-3, §F.2 item 6 and `OD32-11` are unchanged.
4. **Synthetic only.** The self-test reads only files of its own folder (lines 23, 32–36, 307–308). It runs the tools
   only on them (lines 53–58), in isolated interpreters with `cwd` set to the folder. The tools open only their
   argument and the modules of their own folder.
5. **Blanks.** `<third out-of-limit entry commit>` stands only in contract lines 8, 389, 417, 430 and 555, findings
   table line 109, change list draft 13 line 84 and rows draft 12 lines 68, 83 and 89. None is in the plan, and no
   `<second out-of-limit entry commit>` or `<commit of` remains. These are the places the findings table lists.
6. **Permissions of item 14.** Contract U-8 (line 555) and §F.2 item 5 (lines 415–419) state that the tools run only
   on the synthetic files of `tools-rev3/`, never on a file of the repository, of `src/` or `tests/`, or of a copy,
   before AG-0, and that the Owner reruns the self-test at AG-0.

## Item (3)

No finding of this re-check is about unauthorized access, data leakage, the Holdout or a breach of scope in the sense
of OD-P3-107 item (3):

- S32a-30 is an unmasked error channel that can carry no protected value in a written form. S32a-27, of the same
  kind, was not treated under item (3).
- S32a-31 (g) names forms outside the decided definition that need a deliberate encoding.
- No read, command or file change outside the prompt took place apart from the deviations below.

So no stop was made. If the Owner reads S32a-30 differently, the stop is the Owner's to apply.

## Method, reads, commands and deviations

- **Read** (Read tool, `sed -n`, `grep -n`):
  - the prompt;
  - contract and plan revision 3 in full;
  - the four provided diffs in full;
  - the three tools, `selftest_r7.py`, every synthetic file and the recorded result in full (the two invalid-UTF-8
    files with `sed -n l`);
  - the findings table draft 07 revision 3;
  - the S32-a and PV5 reports of the re-check of r6 in full;
  - the journal entries of commits `1a03053` (lines 3268–3358), `ed32174` (3475–3560), `382f7d1` (3562–3659),
    `5eb2f00` (3661–3763) and `2af759d` (3765–3908);
  - `OD31-20` (STEP 3.1 contract line 763);
  - PHASE 3 plan rows OD-P3-107, OD-P3-108, OD-P3-114 and OD-P3-115 (lines 583, 584, 600, 601);
  - `diff -u` of the masks (first version → revision 2 → revision 3) and of the r6 view and table against r7.
  - For PV5: see that report.
- **Not read:**
  - the journal entries of commits `9c09198` and `d8063b6` and the note of `1f12c98`;
  - `docs/17-phase-3-intake.md`; `README.md` (git checks only);
  - the PHASE 3 plan rows OD-P3-3, OD-P3-97 to OD-P3-106, OD-P3-113 and §17 (line numbers only);
  - candidate r6, the first version and revision 2 of r7 beyond the diffs; the r6 mask (hash only); plan revision 2
    (not in the list); the journal entry draft 03 (not in the list; the committed entry was read);
  - `data/`, `artifacts/`, `.venv/`, `docs/quyet-dinh-da-chot.md` or any copy, evidence 09, the DEC-060 evidence file,
    A.10, A.14, any file under `src/` or `tests/`, `requirements.txt`, the `rtk` outputs, any `__pycache__`, session
    transcripts, any drafts file not named in the prompt.
- **Commands:**
  - `shasum -a 256` (once alone on the prompt; once with `-c` on a list given by `echo`);
  - `git log -1 --format=%H -- <file>` and `git diff --quiet HEAD -- <file>` on six repository files;
  - `diff -u`, and `diff` with process substitution of `diff -u … | tail -n +3`, `tail -n +3`, `sed -n` and `cut`;
  - `grep -n` (also with `-c`, `-E`, `-e`, `-o`), `sed -n` (also `l`), `cut`, `tr`, `wc -l`, `wc -c`, `echo`, `date`;
  - `mkdir` of `step32-contract-r7/review`; the Write tool for these two reports.
  - No `python`, self-test, `pytest`, `git archive`, `find`, `ls`, wildcard or recursive search.
- **Deviations:**
  1. The `rtk` hook reformatted the output of `wc -l` (paths shortened, a total line `Σ 4707`) and of `wc -c` (a line
     `Σ 29`). Whether it kept any output in its folder is not known to me; nothing there was opened.
  2. Two `grep -n` of the journal's headings (level 2 in full; the last 25 level-3 headings with `tail`) showed the
     titles of entries outside the read list. No body outside the list was read.
  3. `grep -n 'OD31-20'` on the STEP 3.1 contract, cut to 60 characters, also showed the first 60 characters of its
     line 8, a status line that names `OD31-20` further on.
  4. Shell constructs around permitted commands: variable assignments (`D=`, `R=`, `P=`), a `for` loop,
     `$(basename …)` (the `basename` command is not in the table), `;` chains with `echo "…=$?"`, and process
     substitution. One `grep -n` and one `grep -nE` ran on piped `grep` output, not on a named file.
  5. The two git forms ran from the repository folder, one file per command, joined by `;`.
  6. Before the review began, the environment's session-start hook saved a long startup output to a file in the
     session's tool-results folder. I did not open it.
- **Files changed:** none except these two reports, in the new folder
  `~/CREDIT09-local-drafts/step32-contract-r7/review/`. Neither report is mirrored to the backup repository by me (the
  command table does not allow it).

## Open questions for the Owner

- S32a-1, S32a-13, S32a-18 and S32a-28: reported RESOLVED. Their closure and the lifting of the stops under items (2)
  and (3) are the Owner's (items (4) to (6)).
- S32a-27: reported RESOLVED; its closure is the Owner's.
- S32a-30: the classification (NON-MATERIAL as classed), its record under item (7) and the choice of remedy before
  AG-0.
- S32a-31: (a) to (g), wording, labels and the forms outside the definition. For (g): whether item 7 names them.
- PV5-18 (PV5 report): whether OD-P3-127 states the supplement of 23:54 and the decisions of 00:13 and the folder
  `tools-rev3/`, or the Owner records a reading.
- Protocol version 5: not committed before S32a-28 is closed (item 15 of `2af759d`; rows draft 12 lines 86–89).
