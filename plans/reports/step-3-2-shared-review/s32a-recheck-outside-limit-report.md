# S32-a — re-check outside the limit (OD-P3-107 item (8)): STEP 3.2 contract and plan, candidate r4 against r3

**Session clock (`date`, +07, 25/10/2026):** prompt SHA-256 checked at about 19:44 (`date` 19:44:31 with the file
checks); review reads stopped at 19:59:21, when I recognised S32a-18 (below), and the finding was reported to the
Owner in chat at once; the Owner's decision of 20:03 (option A) allowed the read-only re-check to continue; it resumed
at 20:06:06; this report written from 20:15:43.
**Reviewer:** a fresh session that wrote none of the reviewed files and ran none of the earlier reviews or re-checks.
**Subject and order:** S32-a under OD-P3-107 item (1) and OD-P3-115; this is the re-check outside the limit of item
(1) that the Owner ordered under item (8), with the scope of row OD-P3-124 (rows draft 09) and of the journal entry of
commit `ed321741a351fba7a03ab134b7078eba0d2d5c22` (items 3 to 5: the order, its reason and its scope). It checks only the
changes from candidate r3 to candidate r4, and unchanged text where it bears on a MATERIAL or rule-4 issue. Findings
`S32a-n`; PV5 has its own report and IDs. Nothing here is decided, closed or downgraded by the reviewer; I do not lift
the stop on S32a-1, S32a-13, S32a-16 or S32a-18.
**Prompt:** `~/CREDIT09-local-drafts/step32-contract-r4/recheck-outside-limit-prompt-draft-01.md`, SHA-256
`8245febd6751b45422bb9653cabcae47162455be39d7ba87a8c81bf3da7e83bb`, equal to the value the Owner gave at 19:42 +07. The
Owner's message of 19:42 filled `<re-check 2 entry commit>` = `ed321741a351fba7a03ab134b7078eba0d2d5c22`, stated three
intended blanks (the date in line 9 of protocol draft 06; `<commit of the re-check 2 entry>` in OD-P3-121 and OD-P3-124
of rows draft 09) and kept the prompt's list of formatting commands. The Owner's decision of 20:03 +07 is quoted under
"Stop".

## SHA-256 checks (`shasum -a 256 -c` on a list given by `echo`, each file by its full path; all under `~/CREDIT09-local-drafts/`)

| File | SHA-256 (expected = recomputed) | Result |
|---|---|---|
| `step32-contract-r4/execution-contract-candidate-r4.md` | `6cb53eb902a56c84b94e8473a7c925687851240dfc1e889bff612390c2a00a05` | OK |
| `step32-contract-r4/execution-plan-candidate-r4.md` | `9e915cbf778a8d98d3759f55047a0efa295dde8af5316b70468ddd77baf85b01` | OK |
| `step32-protocol-v5-r1/protocol-phase-3-v5-draft-06.md` | `110fb77f86976d11d9f1195ad8e2ca63e13dd31f73a71a5ec0abcc12bea88996` | OK |
| `step32-protocol-v5-r1/protocol-v4-to-v5-draft-06.diff` | `310e85a7a025e98e3b2f40dd783588fafa803f0329db1388863859d728f2b926` | OK |
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-10.md` | `9c28f410c64e9fb4ef267684942fb7c2fe575856efc8cec2d7e03d26192c4737` | OK |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-09.md` | `ab569131493985a79382855a625ebcbcfb87743ac5c8881d9cf2fa779f831904` | OK |
| `step32-contract-r4/findings-handling-table-draft-04.md` | `88f4533fa0dececb18ca8c16a297b85ec79bc0bb1f079de4d74f982708a2e02d` | OK |
| `step32-contract-r3/execution-contract-candidate-r3.md` | `e238d322c6ae44370c20945920c6177e646a608cc23f3943e845262652e6e003` | OK |
| `step32-contract-r3/execution-plan-candidate-r3.md` | `e1f6480eb9b17fd72d0e4bfbaad97ee6345627681c022ba2e5989305b27d4e4b` | OK |
| `step32-protocol-v5-r1/protocol-phase-3-v5-draft-05.md` | `4ee83d44f0d3d83f0617e71d6bfd9dcc8f1f28107cade2d08ddf393550e57cb4` | OK |
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-09.md` | `1a3a76523b78e974bbfd2aea6d50ba3bf471de0ed4823d5b56e653175e4249b5` | OK |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-08.md` | `52232eaeb2c5c10b3bc6788a0cb4b015685b54691018c11477aab971d300f647` | OK |
| `step32-contract-r3/review/s32a-recheck-2-report.md` | `439451b61b7ea729dd104c0f70f54e31b6e1ccb64f381b75082e7bc4f2550c95` | OK |
| `step32-contract-r3/review/pv5-recheck-2-report.md` | `d2adc18c8569ccc5e0ad48b26d1175189b8a8440839542f1e998887414a6ca1e` | OK |
| `step32-protocol-v5-r1/protocol-phase-3-v4-copy.md` | `d7fdef97a8d26084ae0fd760481760ecb81e08b14d4c4ace28ef43d8bc0d96e4` | OK |

Repository (read-only), `git log -1 --format=%H --` and `git diff --quiet HEAD --` (exit 0 for each): journal
`ed321741a351fba7a03ab134b7078eba0d2d5c22` (equal to the Owner's fill-in); PHASE 3 plan
`884e7dc798d7bafe23ef024a64d115836f8abdb4`; protocol `42b080e39ebba114bed1104bac413bcdab994fd9` (file SHA-256
`d7fdef97…96e4`, equal to the v4 copy); STEP 3.1 contract `7c79cc530264fd67ba5d4e4490811565eb8606e8`; `docs/17-phase-3-intake.md`
`4bd5b9ffa1981e42a181eb81749e24812686bdd5`; the version 1 review report `428f241c4766a8675bd22cc079e9d7e2af0299a9`;
`README.md` `5ef25a0c39bfce5f58743a1458cfac48453f7204`.

## Verdict

**NOT READY FOR AG-0.** S32a-16 **RESOLVED**: both parts that re-check 2 raised are remedied as the Owner's decision 6 of
19:13 +07 states, at every location the prompt names. S32a-17 **RESOLVED**: points (a) to (f) as decision 7 states.
S32a-1 and S32a-13 **PARTLY RESOLVED**: the remaining part that re-check 2 named (S32a-16) is resolved, but a new
finding on the same mask, S32a-18, leaves the element "every integer of four or more digits in any form" of decision 4
of 04:24 +07 not in full. Scope of r4: every hunk belongs to S32a-16, S32a-17 or a reference they need; one reference
not made (S32a-20). New: one MATERIAL finding marked rule-4, **S32a-18**, a finding under OD-P3-107 item (3), reported
to the Owner at 19:59 +07; two NON-MATERIAL findings, **S32a-19** and **S32a-20**; one OBSERVATION, **S32a-21**. This
re-check is outside the limit: S32a-1, S32a-13 and S32a-18 (MATERIAL, rule-4) stay open and go to the Owner with the
evidence and options below; STEP 3.2 stays stopped under items (2) and (3).

## Check 1 — S32a-16: the one general rule of decision 6 (journal lines 3514–3521)

| Element of decision 6 | Where in r4 | Result |
|---|---|---|
| every output of every command that reads or runs an existing file under `src/` or `tests/` goes through the mask before it is shown or written; no raw copy kept | §0 line 63; §F.2 lines 295–299; §G lines 324–327; §Q lines 357–358 | in place |
| the whole pytest output, node IDs and the summary line included | §0 line 64; §E lines 231–234 ("the whole output, node IDs and the summary line included, is shown or recorded only through the mask of §F.2"); M9 line 197 ("the masked node IDs with pass or fail and the masked summary line"); plan §2 lines 27–28; plan Pha 7 line 45 | in place |
| logs; the files a test writes in the pytest base folder | §F.2 lines 297–298; §F "Must not read or open" line 269 ("and any file a test writes in the pytest base folder, except through the mask") | in place |
| every record taken from such output (evidence 18, `docs/18`, the decision sheets) | §F.2 lines 298–299; M10 line 198 ("every output and record named in §F.2 went through the mask, and no raw copy was kept") | in place (scope point: S32a-19) |
| node IDs that are the same after masking told apart by their order, never by a hash | §0 line 64; §F.2 lines 299–300; U-3 line 416 ("listed by masked node ID") | in place |
| the mask defined by rule: every run of four or more digits whatever separates the groups; scientific notation; hexadecimal, octal, binary integers | §0 line 63; §F.2 lines 300–303 | in place as decided (gap in the rule itself: S32a-18) |
| the listed forms are examples only; the self-test holds each of them | §F.2 lines 303–304 | in place as decided (verification point: S32a-18 (b)) |
| G-1 to G-3 through the same mask | §F.2 lines 312–314 ("through the mask above"), unchanged | in place |
| OD32-9 | line 436, "the pytest flags of §E; the whole output through the mask (Owner, 04:24 and 19:13 +07, for the rule)" | in place |

The r3 exemption is gone: r3 §E "The output shows the node IDs with pass or fail and the summary line only … any other
output is shown only through the mask", r3 §F.2 "and so does any command or test output that is not limited to node
IDs with pass or fail", r3 M10 "no pytest output showed an assertion message or a value" and r3 §Q "a pytest output
that showed an assertion message or a value" are all replaced (diff r3 → r4, hunks at r3 lines 192, 222, 288, 313,
342, 420). Result: **RESOLVED** for parts (a) and (b) of S32a-16 as re-check 2 raised them.

## Check 2 — S32a-1 and S32a-13

- **S32a-13 — MATERIAL, rule-4 — PARTLY RESOLVED (not resolved in full).** Decision 4 of 04:24 +07 (journal lines
  3297–3301): "The mask removes every integer of four or more digits in any form (with `_`, `,` or `.` between digit
  groups, inside a string, in scientific notation)". The pytest-output element, open at re-check 2, is now in place
  (check 1). The element "in any form" is not in full: r4 defines the mask by three classes, and an integer of four or
  more digits written with a magnitude suffix or word shows fewer than four digits and is in none of them; and the r4
  example list no longer names "inside a string" (S32a-18). The other elements stay as re-check 2 found them; their
  text is unchanged in r4 (no hunk touches §E lines 213–226, §G-3, U-9, §G lines 318–323).
- **S32a-1 — MATERIAL, rule-4 — PARTLY RESOLVED (not resolved in full).** The remaining part named at re-check 2 was
  that values could reach the implementer, and evidence 18, "through pytest output that the contract exempts from the
  mask (node IDs), and through number forms the mask's list does not name". The first route is closed (check 1). The
  second is narrowed but not closed: S32a-18.
- I do not lift a stop and I do not close a finding: only the Owner does (OD-P3-107 items (4) and (5)).

## Check 3 — S32a-17 (a) to (f), against decision 7 (journal lines 3522–3526)

| Point | Decision 7 | Where in r4 | Result |
|---|---|---|---|
| (a) | the sentences the reviewer named labelled `[PROPOSED]` | §F.2 line 306 ("`[PROPOSED]`: over-masking … is accepted"); §E line 241 ("`[PROPOSED]`: a test that needs one of its fixtures goes to U-3"); §A item 9 line 146 ("the record tested on synthetic data at Pha 4 `[PROPOSED]`"); line 149 ("AG-2 `[PROPOSED]`") | in place |
| (b) | L4 named in AG-2 of §C and in the S32-b scope | §C line 175 ("evidence 18 and `docs/18`, the L4 impact evaluation of §A item 9 included"); §H item 2 lines 347–348 ("the L4 impact evaluation (§A item 9)") | in place |
| (c) | 4.95 days accepted | §T lines 401–402 ("and accepted as such by the Owner (2026-10-25 19:13 +07, S32a-17 (c))"); plan §3 lines 49–50; recomputed 0.3 + 0.75 + 0.5 + 0.5 + 0.8 + 0.5 + 0.25 + 0.55 + 0.5 + 0.3 = 4.95 | in place |
| (d) | the `conftest.py` sentence in the reviewer's wording | §E lines 239–241: "whether one exists is seen in the name list, and its role is checked by the Owner at that view" | in place |
| (e) | covered by decision 6 | §F.2 lines 297–298; §F line 269 | in place |
| (f) | a Pha 0 check that the test and mask commands run as written, BLOCKED otherwise | §E lines 234–236; M10 line 198; §Q line 358; plan Pha 0 line 38 | in place (method point: S32a-21 (c)) |

Result: **RESOLVED**.

## Check 4 — scope of r4 (OD-P3-124), `diff -u` r3 → r4

Contract, 15 hunks (r3 line numbers): 1 (title, status, stop lines; OD-P3-124 and S32a-16 references); 29 (document
control "Protocol in force" draft 06, "Plan", "Decision rows applied" + OD-P3-124; §0 heading; §0 "Tier B" row; §27.2
item 2 row "rows draft 09"); 58 (§0 "Reads and outputs" and "pytest output" rows, S32a-16; OD-P3-123 row "draft 09");
141 (§A item 9 labels, S32a-17 (a)); 159 (§B item 7, S32a-16 and the continuation decision); 170 (§C AG-2, S32a-17 (b));
192 (M9, M10, S32a-16 and (f)); 222 (§E command text, S32a-16, (a), (d), (f), with one line rewrapped); 262 (§F
"Must not read or open", (e)); 288 (§F.2, S32a-16, (a)); 313 (§G, S32a-16); 330 (§H item 2, (b), rewrapped, words
otherwise equal); 342 (§Q, S32a-16, (f)); 386 (§T (c); U-0; U-3 "masked node ID"); 420 (OD32-9). Plan, 2 hunks: status,
§1, §2, Pha 0 (f), Pha 7 (whole output through the mask), the sum line (c), the §6 stop line. Every hunk belongs to
S32a-16, S32a-17 or a reference they need, and each matches the "Scope of candidate r4" list of the findings table
(draft 04 lines 36–42). No other change. One reference r4 needed and did not make: S32a-20. Not changed, as the table
states: §0 line 50 "protocol v5 draft 05 §6.4" (the protocol diff 05 → 06 has no §6.4 hunk; PV5 report).

## New findings

### S32a-18 — MATERIAL — rule-4 (data protection, the Holdout size) — OD-P3-107 item (3) — the mask's rule misses integers written with a magnitude suffix or word, and its self-test cannot show that the script applies the rule rather than the list

- Check: 1 and 2 (text new in r4: §0 line 63, §F.2 lines 300–304).
- Recognised at 19:59:21 +07 and reported to the Owner in chat at once. At 20:03 +07 the Owner applied the stop under
  item (3) to S32a-18 with the same scope as S32a-1, S32a-13 and S32a-16. No copy exists; no test was read or run;
  nothing under `src/` or `tests/` was read in this session.
- Location: §F.2 lines 300–304, "The mask is defined by rule: it removes every run of digits that holds four or more
  digits, whatever separates the groups (for example `_`, `,`, `.`, `'`, a space, a thin space or a no-break space);
  every number written in scientific notation; and every integer written in hexadecimal, octal or binary notation.
  These forms are examples, not a closed list, and the self-test file holds each of them"; §0 line 63; U-8 line 421.
- Evidence:
  - (a) **Magnitude forms.** An integer of four or more digits written as `<ab.c>k`, `<ab,c> nghìn`, `<a.b> triệu`,
    `<abc>K` or `<a.bc> million` shows at most three digits, is not in scientific notation and is not a non-decimal
    literal, so the rule as defined does not remove it; it states the integer to three significant digits. The rule
    already treats a short notation of a large integer as a form to remove: scientific notation is removed whatever its
    digit count (line 302); a magnitude suffix carries the same information. Decision 4 of 04:24 +07, which §0 and §F.2
    still cite, requires "every integer of four or more digits in any form" (journal line 3298–3299). The project
    writes quantities in this style: `README.md` line 99, "khoảng 4 GB đĩa trống (2,5 GB dữ liệu thô + môi trường ảo)";
    protocol draft 06 line 269, "about 256 MB per 100 000 rows" [V]. Whether any existing file under `src/` or
    `tests/` holds a count in such a form is [UNVERIFIED]: those files may not be read; `README.md` line 124 places
    "SEED + mọi hằng số" in `src/config.py` and line 138 has `tests/` as "gương của src/" [V].
  - (b) **Verification of the rule.** The self-test "holds each of them", that is, the listed examples. A script that
    recognises exactly the listed separators and notations passes that self-test, so the Owner's approval at AG-0
    "with its self-test result" (lines 305–306; U-8) cannot tell a script that applies the rule from one that applies
    the list, which is the narrowing S32a-16 (b) found. The rule's terms are not bounded: "whatever separates the
    groups" does not say whether a letter, a hyphen, a slash, a narrow no-break space (U+202F) or a run of several
    characters separates groups; "digits" does not say whether only `0`–`9` or every Unicode decimal digit (full-width
    and other scripts) counts [I]. The r4 example list drops "inside a string", which r3 §F.2 and decision 4 named (diff
    r3 → r4 at r3 line 288; journal line 3299), so the self-test no longer has to hold a digit run inside a string; the
    words "a file it cannot decode or parse" (line 305) allow a parser-based script [I], for which strings and comments
    are where digit runs are missed. This failure mode has occurred: in STEP 3.1 a mask "caught digit runs of five or
    more but not Python integer literals written with `_` separators", and a module-level constant holding class counts
    was printed (re-check 2 report lines 134–137, quoting journal lines 2465–2473).
- Effect: a value on the never-output list of `OD31-20` (G-1 line 312: "absolute row counts on the never-output list";
  protocol draft 06 §22 lines 1253–1254, "no absolute Development row count, class count or WOE bin count") written in
  a form outside the rule, or outside what the script implements, would pass the mask into the implementer's view and
  into evidence 18, which is committed and reaches `main` (§R.1 line 386). A finding that can affect data protection,
  the Holdout included: rule-4 (OD-P3-107 item (4)), classed MATERIAL; it is the remaining part of S32a-1 and of the
  element "in any form" of S32a-13.

#### Remedy options for S32a-18 at design level (the Owner's request of 20:03, item (5))

Root cause: the mask is a deny-list applied to free text. It removes the notations someone has named, so every notation
nobody named passes, and its self-test can prove only the named ones. Options, combinable; the Owner's choice:

| # | Design | What it changes | Residual risk |
|---|---|---|---|
| M-A | **Hardened deny-list** (closest to r4) | add to the rule every number of any digit count followed, with or without a space, by a magnitude suffix or word (for example `k`, `K`, `M`, `B`, `G`, thousand, million, billion, nghìn, ngàn, triệu, tỷ); restore "inside a string" and add "inside a comment"; state the classes as rules in the mask's record approved at AG-0 (a separator is every character that is neither a letter nor a digit, every Unicode space, and a run of them; a digit is every Unicode decimal digit); a self-test that covers each class systematically (every ASCII punctuation character and every Unicode space separator between digit groups) and holds forms that are in no list, so that a list-only script fails it | a notation that nobody anticipates still passes: a number spelled out in words, a hexadecimal value without prefix written only with `a`–`f`, a value encoded (for example base64 or bytes) or computed from short pieces; verification stays example-based, only wider |
| M-B | **Digit-free view** | every Unicode decimal digit and every non-decimal literal is removed from every output and record that the rule covers, with no threshold; the form question becomes one character class, and the self-test can be exhaustive over it | spelled-out numbers, letter-only hexadecimal and encodings still pass; every number is lost from those outputs (counts in the pytest summary line, line numbers in proofs, versions), so test outcomes are read from words (`passed`, `failed`); changes the four-digit threshold the Owner decided (decisions 4 and 6) |
| M-C | **Allow-list views (structure, not text)** | no free text of an existing file or of a run is shown; purpose-built views show only the fields a step needs, and M-A (or M-B) is applied to those fields as an inner layer: for code reads (L-4, L-5, L-7, G-1 to G-3, proofs), a view built with the standard-library parser (`ast`) lists module-level statement kinds, imported names, called names and file-access calls; every literal is shown only as its type (`<int>`, `<float>`, `<str>`), except the path arguments of file-access calls, which are shown through the inner mask; comments and docstrings are never shown; a parse error shows nothing (fails closed). For test runs, the shown output is a table built from pytest's machine-readable report written in the pytest base folder (for example `--junitxml` [UNVERIFIED for the pinned version, which is in `requirements.txt`, outside my read list]): position in the collected order, `file::function` without the parameter part, outcome; the console output is not shown | identifiers, file names and path strings can still carry a value, which the inner mask must catch; the view builder is a new script that needs its own self-test and approval at AG-0; some proof questions (what a fixture does with a literal) cannot be answered from typed literals and go to U-3 or to the Owner; more work before AG-0 (not in the 4.95 days, as for U-8) |
| M-D | **Reader separation** (with A, B or C) | the implementer never reads an existing file or run output; a separate fresh session, or the Owner, reads them through the mask and answers fixed questions (file access yes/no; paths by kind; outcome per position) | that reader still sees masked text, and its answers are free text that must themselves pass the mask; one more session per proof (time) |

Reviewer's suggestion (not a decision): M-C with M-A as the inner layer gives the largest reduction, since comments,
strings and messages, where unanticipated notations live, are never shown; M-A alone is the least change from r4. Any
option is a text change of the contract, and r4 is "the only exception to OD-P3-114 item (1), and only this once"
(journal entry of commit `ed32174`, item 4; OD-P3-124): the route is the Owner's (open questions).

### S32a-19 — NON-MATERIAL — the rule masks whole records, so the exact values that the contract's own gates and later decisions need have no stated route

- Check: 1 (text new in r4: §F.2 lines 295–299, "every record taken from such output (evidence 18, `docs/18`, the
  day's decision sheets), goes through the mask before it is shown or written; no raw copy is kept").
- Location and evidence:
  - (a) **S8 and library-check results.** §A item 5 lines 127–129 (the S8 study "run and recorded"; "peak resident
    memory per fold-job"; "The tolerance itself is decided by the Owner after this STEP … (UD-17)"); plan Pha 6 line 44
    (output "results recorded; the evidence for UD-17"); §S lines 393–394; M7 line 195; M8 line 196. Protocol draft 06
    §17.3 lines 782–785: "differences no larger than 1e-9 → the smallest power of ten covering the largest observed
    difference, never above 1e-9 … without enough evidence S8 stays AWAITING EVIDENCE (UD-17) and no STEP 3.3 contract
    is made"; §6.5 lines 272–273 (peak resident memory measured per fold-job in STEP 3.2). The S8 and library checks
    run through the §E command, which runs existing files (the `src` package; the import-origin test of §A item 3) [I],
    so their output, the files they write in the pytest base folder and evidence 18 all pass the mask, with no raw
    copy. Any non-zero difference of at most 1e-9 is written either in scientific notation or as a decimal with ten or
    more digits, and both are removed; a peak memory in bytes or MB usually has four or more digits [I].
  - (b) **Exact identifiers.** M13 line 201: "byte-identical … (name list and SHA-256 of each file)", "the two name lists
    and hash lists": these are outputs of `shasum` on existing files under `src/` and `tests/`, so they are masked, and
    keeping the Pha 7 list until Pha 9 is a raw copy, which the rule forbids. §E lines 252–254 and §R.1 line 382: the
    Owner's acceptance line names the proof's SHA-256, and "a proof acceptance only for the proof SHA-256 it names";
    M1 line 189 and OD32-1 line 428 rest on SHA-256 values. Where these are written into a decision sheet or evidence
    18, which the rule masks as whole records, a SHA-256 or commit ID loses its runs of four or more digits [I]. The
    accepted over-masking names only "a date or a version number" (line 307).
- Effect: as written, either the S8 study cannot deliver the evidence for UD-17, so S8 stays AWAITING EVIDENCE and no
  STEP 3.3 contract is made (the protocol's own fallback), and exact pins are replaced by masked strings; or the
  implementer reads the rule as applying only to the parts of a record taken from such output, which is a reading of an
  Owner rule by the implementer.
- Why NON-MATERIAL and not rule-4: the rule errs towards protection; no value reaches anyone unmasked; a masked SHA-256
  still identifies a file with near certainty [I], so no false PASS follows; the S8 fallback blocks rather than
  passes. The Owner may raise the classification. A remedy that writes exact numbers through another channel touches
  data protection and must be checked as such.

#### Remedy options for S32a-19 at design level

Root cause: the rule is defined by the command (anything that reads or runs an existing file) and applied to whole
records, so it cannot tell content that came from existing files, which carries the risk, from values that new code
computes on synthetic data or that hashing produces, which the gates need.

| # | Design | What it changes | Residual risk |
|---|---|---|---|
| R-A | **Field-level scope** | each record (evidence 18, decision sheets, proofs) has a field list approved at AG-0; a field whose value is taken from such output is masked; a field computed from another input is written exactly (the SHA-256 of the protocol, the plan, a proof or an archive; commit IDs) | the provenance of a field is the implementer's claim; it is a narrowing of "no exception" and so the Owner's decision under rule 4 |
| R-B | **Verdict-only comparisons** | exact values are compared by a command that shows only a verdict: M13 compares the two kept copies file by file (for example `cmp` or `diff -rq`, names only), since both copies exist until the Owner deletes them at closure, so no hash list is kept; the Owner computes the proof's SHA-256 at acceptance | depends on both copies being kept until Pha 9 (they are: §E line 220); a names-only output still passes the mask (file names with digit runs are masked) |
| R-C | **Mask-safe result encodings** | the new S8 and library-check tests write their results only in forms that pass the mask unchanged: booleans and outcomes; for §17.3, "identical" or the decimal exponent of the smallest power of ten covering the largest difference (a signed integer of at most three digits) and "above 1e-9: yes/no"; for §6.5, peak memory as a ratio to the §6.5 estimate with at most three digits; library behaviours as "as registered: yes/no"; fixed before AG-0 and held in the mask self-test as forms that must pass unchanged | the exact largest difference is not recorded; §17.3 needs only the power of ten and whether it exceeds 1e-9 [I], but the Owner's review of an unexpected check-5 result (§17.2 line 777–778) has less detail |
| R-D | **Owner-only record** | the exact S8 and library-check numbers are written by the new tests to an Owner-only record outside the repository and the drafts folder, as for the record of OD-P3-110, never shown to the implementer; the Owner decides UD-17 from it and records only the tolerance | a raw copy exists, contrary to "no raw copy is kept", so it is the Owner's exception; a test that reads an existing constant could carry a real value into it, so the tests that write it may import no existing module outside a listed set; the implementer's tool must write the file without showing it [I] |

#### Interplay of S32a-18 and S32a-19

- M-B (no digits) leaves R-C impossible, since no number survives; S8 evidence then needs R-D or R-A.
- M-A with magnitude suffixes removes unit-prefixed encodings (`1.2 GiB`, `256 MB`), so R-C must use unit-free ratios,
  exponents and booleans.
- M-C pairs with R-A and R-C: views and records both get declared field lists, and the S8 results become one more view
  with a fixed schema.
- R-A and R-D create a channel that carries exact numbers past the mask by design; their safety rests on provenance
  controls, not on the mask, so choosing either reopens a rule-4 question that the re-check of the next text must check.
- R-B and R-C keep "one general rule with no exception" and work with M-A and M-C.
- Least change: M-A + R-B + R-C (residual: unanticipated notations, as M-A). Most robust: M-C with M-A inside + R-B +
  R-C, with R-D only if the exponent proves insufficient (residual: values in identifiers and paths, caught only by the
  inner mask; one more script to self-test and approve).

### S32a-20 — NON-MATERIAL — OD-P3-124 is a precondition in plan r4 but not in the contract

- Check: 4 (a reference the remedies need).
- Location and evidence: plan r4 §1 line 13, "OD-P3-114 to OD-P3-124 are committed", and §2 line 22, "approval and
  commit of protocol version 5 with OD-P3-116 to OD-P3-124"; rows draft 09 note line 68, "[P] OD-P3-124 is committed
  with OD-P3-116 to OD-P3-123, before AG-0, unless the Owner commits it earlier on its own". Contract r4, unchanged from
  r3: document control "Base" line 32, "the rows OD-P3-114 to OD-P3-123"; §B item 2 lines 157–159, "OD-P3-116 to
  OD-P3-123 committed with version 5"; U-1 line 414, "with OD-P3-116 to OD-P3-123". The contract lists OD-P3-124 among
  "Decision rows applied" (line 37).
- Effect: the contract's own precondition for AG-0 does not require the row that makes a fourth candidate admissible
  under OD-P3-114 item (1). The plan's precondition and the rows' note cover it, and AG-0 approves both [I].
- Remedy proposed: align Base, §B item 2 and U-1 with plan §1 and §2 (OD-P3-114 to OD-P3-124), or the Owner records when
  OD-P3-124 is committed. The same range appears in change list draft 10 C12 (PV5 report, PV5-15).

### S32a-21 — OBSERVATION — consistency points on r4

- (a) Plan §6 lines 77–79 (unchanged): "goes through the mask, which hides every integer of four or more digits" still
  gives the r3 definition and covers reads only.
- (b) M13 line 201, "the command, exit code and summary line", and M2 to M8, "node IDs run in the copy", do not say
  "masked" as M9 now does; §F.2 governs ("one general rule, with no exception"), so this is wording only.
- (c) §E lines 234–236: "the command as executed is compared with the command recorded" names no method. In this
  session the `rtk` hook reformatted `wc -l` output (shortened paths, a total line `Σ`) without any notice of a
  rewritten command [V, this session]; a rewrite may not be visible from the output. Naming the method (for example a
  marker that the command itself prints, such as its argument list, compared with the record) would keep the check
  testable; §Q line 358 already stops on a rewrite at any time.
- (d) The §E command takes `<node IDs>` (line 231). When a parametrised node ID holds a masked part, the implementer
  never sees it and may not type it, so such a test is selected by its file or function (all its cases); excluding a
  single case for U-3 is not possible. Stating this keeps U-3 workable.
- (e) Findings table draft 04 (checked, not relied on): its S32a-16 self-check "in place" does not see S32a-18 and
  S32a-19; its line references for C4 match r4 (one small offset: "§E 'Command' (line 231 onward)", the command starts
  at line 227).

## Checks without finding

1. **Order and records.** The journal entry of commit `ed32174` records the order, its reason and its scope (items 3 to
   5, journal lines 3500–3511) and was committed before this re-check (the journal's last commit equals the Owner's
   fill-in). Plan r4 §2 lines 19–32 put this re-check first, then the Owner's decisions, the lifting of the stop and the
   continuation decision, then U-8, protocol version 5 and AG-0.
2. **Stop text.** Status lines 13–21: the stop under item (3) on S32a-1 (02:46), S32a-13 (04:15) and S32a-16 (05:08,
   applied 05:15), and under item (2) (19:13); §B item 7 line 164 and U-0 line 413 require the reviewer's report, the
   Owner's closure and the continuation decision (items (2) and (6)). S32a-18 is not yet named there; the text predates
   it.
3. **Labels.** The two labels on L4's gate follow the Owner's decisions literally: §A item 9 line 149 "AG-2
   `[PROPOSED]`" (decision 7 (a)) and §C line 175 naming L4 in AG-2 (decision 7 (b)).
4. **No relaxation.** No r4 hunk removes or weakens a BLOCKED clause, gate, stop condition or Holdout, leakage or
   data-protection control; every change of §E, §F, §F.2, §G, §Q, M9, M10 and U-3 is stricter than r3.
5. **Threshold.** The four-digit threshold is the Owner's decision (decision 4 of 04:24, decision 6 of 19:13); I do not
   re-open it. S32a-18 concerns forms that state an integer of four or more digits with fewer digits, which decision 4
   ("in any form") already covers.

## Stop (OD-P3-107 item (3))

At 19:59:21 +07, checking §F.2 against decision 4 for the conclusion on S32a-13, I recognised S32a-18 as a finding
about data protection and the Holdout size. I stopped every read and reported it to the Owner in chat at once, with the
evidence, the classification and the options. At 20:03 +07 the Owner decided: "(1) Lệnh dừng theo mục (3) áp dụng cho
S32a-18, cùng phạm vi với S32a-1, S32a-13 và S32a-16: CÓ. (2) Chọn A: tiếp tục re-check này trong phiên này, chỉ đọc
đúng danh sách của prompt; không đọc src/ hay tests/, không chạy test, không tạo bản sao; làm nốt các mục chưa kiểm; viết
hai báo cáo và dán nguyên văn. (3) Ghi nhận các sai lệch đọc đã nêu (năm điểm): CÓ. (4) Biện pháp cho S32a-18 tôi quyết
sau khi có báo cáo: CÓ. (5) Trong báo cáo S32-a, với S32a-18 và S32a-19, nêu thêm các phương án sửa ở mức thiết kế …,
ảnh hưởng qua lại giữa hai phát hiện, và rủi ro còn lại của từng phương án." Everything after 20:03 ran under that
decision. Whether item (3) also covers other activities is for the Owner.

## Method, reads, commands and deviations

- Read (Read tool, `sed -n`, `grep -n` on one named file): the prompt; candidate r4 contract and plan in full; the
  r3 → r4 diffs in full; the findings table draft 04; both re-check 2 reports; rows draft 09 in full; the rows draft
  08 → 09 diff; change list draft 10 through its draft 09 → 10 diff and lines 56–62, 276–283, 440–446, 544–586; protocol
  draft 06 headings, lines 5–12, 267–275, 751–790, 1251–1258, 1318–1341, 1411–1460 and the draft 05 → 06 diff; the
  PHASE 3 plan rows OD-P3-98, 100, 102, 104, 105, 106 (first 900 to 1 200 characters), OD-P3-107, 108, 113, 114, 115
  and §17; the journal entries of commits `1a03053` (lines 3268–3359) and `ed32174` (lines 3475–3560); the version 1
  review report headings and lines 97–100, 139, 205, 212, 260, 356, 581 (for PV5-12); `README.md` lines 95–151 only.
- Commands: `shasum -a 256` (with `-c` on a list given by `echo`, and in pipes); `git log -1 --format=%H -- <file>` and
  `git diff --quiet HEAD -- <file>` on the seven repository files of the read list; `diff -u`, `diff`, and `diff` with
  process substitution; `grep -n`, `grep -c`, `grep -v`; `sed -n` with substitutions; `cut`; `tr`; `tail`; `wc -l`;
  `echo`; `date`. The Write tool for these two reports (it created the folder `review/`).
- Deviations (the five read deviations acknowledged by the Owner at 20:03, and the others):
  1. One `grep` without `-n`, with `$(…)` and `cut -d'|'`, to hash the decision and source cells of rows drafts 08 and
     09.
  2. One `grep -n` of every journal heading, which showed the titles of entries outside the read list; no entry body
     outside the list was read.
  3. One Read of PHASE 3 plan lines 583–617, wider than the permitted rows: it showed rows OD-P3-109 to OD-P3-112
     (lines 585–588) and §18 (lines 610–617).
  4. The `rtk` hook reformatted `wc -l` output; whether it kept any output under its folder is not known to me;
     nothing there was opened.
  5. The display of the plan `diff -u` was cut ("characters truncated") and re-read with `sed -n` and `cut`.
  6. The two git forms ran inside a shell `for` loop after `cd` to the repository, with `$(…)`, `&&` and `||`.
  7. `grep -n` of the version 1 review report for "27.1" showed the first 220 characters of lines 199, 343, 347, 384,
     488, 490 and 498, which are not among the cited lines; one `echo ===` failed in zsh with no effect.
- Not read: `data/`, `artifacts/`, `.venv/`, `docs/quyet-dinh-da-chot.md` or any copy, evidence 09, the DEC-060
  evidence file, A.10, A.14, any file under `src/` or `tests/`, `requirements.txt`, the `rtk` outputs, session
  transcripts, the journal entry draft and any drafts file not named in the prompt, the second copy of the re-check 1
  entry (journal lines 3360–3450). No `git archive`, copy, branch or test. No file changed except this report and the
  PV5 report, in the new folder `~/CREDIT09-local-drafts/step32-contract-r4/review/`; neither is mirrored to the backup
  repository by me (the prompt's command list does not allow it).

## Open questions for the Owner

- S32a-18: which design (M-A to M-D, or a combination); and the route for the text change, since r4 is "the only
  exception to OD-P3-114 item (1), and only this once" (journal entry of commit `ed32174`, item 4). While a rule-4
  finding is open, work on it runs only within the ordinary rounds or "within the scope that the Owner has explicitly
  authorized under item (8)" (OD-P3-107 item (6)); a further re-check is held only on an order recorded under item (8).
- S32a-1 and S32a-13: closure and the lifting of the stop stay with the Owner; the reviewer's result is "partly
  resolved", pending S32a-18.
- S32a-16 and S32a-17: reported resolved; closing them is the Owner's.
- S32a-19: which design (R-A to R-D); R-A and R-D need the Owner's decision on "no exception" and a check under rule 4.
- S32a-20: align the contract's preconditions with plan r4, or record when OD-P3-124 is committed.
- S32a-21: (a) to (e), wording and method points.
