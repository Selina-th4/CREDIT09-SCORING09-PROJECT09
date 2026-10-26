# S32-a — re-check 2 report (STEP 3.2 execution contract and plan, candidate r3)

**Session clock (`date`, +07, 25/10/2026):** prompt SHA-256 checked at 04:58; review reads stopped at 05:08, when I
recognised S32a-16 (below), and the finding was reported to the Owner in chat at once; the Owner's decision of 05:15
(option A) allowed the read-only review to continue, and it resumed on that message (no `date` reading at the
resumption); this report written from 19:00 +07 by the session clock. The gap between 05:15 and 19:00 is the session
clock's reading; I do not know its cause.
**Reviewer:** a fresh session that wrote none of the reviewed files and ran neither the initial review nor re-check 1.
Subject S32-a under OD-P3-107 item (1) and OD-P3-115; re-check 2, the last ordinary round of this subject. Findings
`S32a-n`; PV5 has its own report and IDs. Nothing here is decided, closed or downgraded by the reviewer; I do not lift
the stop on S32a-1, S32a-13 or S32a-16.
**Prompt:** `~/CREDIT09-local-drafts/step32-contract-r3/recheck-2-prompt-draft-01.md`, SHA-256
`a2049e6cbaa85aa70f9a16a0257d8cc84e3e7628d56b18b2c93f03e56b14849b`, with the Owner's fill-in of 04:56 +07
(`<re-check 1 entry commit>` = `1a03053247fb8f4bc8a503b87ca265ac47496d63`), the Owner's notes on the duplicated journal
entry and the two intended blanks, the Owner's permission list, and the Owner's decision of 05:15 +07.

## SHA-256 checks

All 18 files of the prompt's two tables match their stated SHA-256 (`shasum -a 256 -c`; full table in the PV5 report,
same session). For this subject: `execution-contract-candidate-r3.md`
`e238d322c6ae44370c20945920c6177e646a608cc23f3943e845262652e6e003` OK; `execution-plan-candidate-r3.md`
`e1f6480eb9b17fd72d0e4bfbaad97ee6345627681c022ba2e5989305b27d4e4b` OK; `findings-handling-table-draft-03.md`
`0007d0df3f1e0b77102ac798f453ac36a1e3c45da4dce74109704d2332c2c2e4` OK; `ag0-decision-notes-draft-01.md`
`93c34daf6ef134832fe29cc9de24d442405ce072c7769a4e142485babe0c13c0` OK; candidate r2 contract `e10864fe…2032` and plan
`93d81e87…403e` OK; re-check 1 report `0fe70204…8ef0` OK; initial report `3f63aed7…fd97` OK; rows draft 08
`52232eae…f647` OK. Journal last commit `1f12c9889e48e5eb7c8df8db0770a0be50decd49`; PHASE 3 plan last commit
`884e7dc798d7bafe23ef024a64d115836f8abdb4` (unchanged since candidate r2's check, document control line 30);
`git diff --quiet HEAD --` exit 0 on the nine repository files of the read list.

## Verdict

**NOT READY FOR AG-0.** S32a-1 **PARTLY RESOLVED** and S32a-13 **PARTLY RESOLVED**: neither is resolved in full; the
remaining part of both is S32a-16. S32a-14 and S32a-15 resolved. S32a-2 to S32a-12 stay resolved (S32a-9 checked
against rows draft 08). New: one MATERIAL finding marked rule-4, S32a-16, a finding under OD-P3-107 item (3), reported
to the Owner at 05:08 +07; one OBSERVATION, S32a-17. This was the last ordinary round: under OD-P3-107 item (2),
S32a-1, S32a-13 and S32a-16, open after it, stop the work and go to the Owner with the evidence and the options below.

## Re-check of the findings (check 1)

### S32a-1 — MATERIAL, rule-4 — PARTLY RESOLVED (not resolved in full)
- In place, as re-check 1 found and unchanged in r3: the path list only (§E lines 211–213); the copy root outside the
  drafts folder, every git working tree and every backup, with the Owner's Pha 0 check (lines 205–210); the never-read
  rule on every copy (lines 219–224; §F "Must not read or open" line 265); M10 (line 196) and §G (lines 309–319)
  corrected; the Owner's view of the first name list before extraction (lines 213–215; plan §2 line 23–24, Pha 0 line
  36); the copies deleted by the Owner only (line 217–218; §F line 267).
- The part re-check 1 left open, the bypass of the masked-read rule on `src/loading.py` values through other copied
  files, is now closed for every read of a file: every existing file under `src/` and `tests/` is read only through the
  one mask (§F.2 lines 291–299; §E lines 222–224; §F line 265; §F.1 lines 286–287; G-1 to G-3 lines 303–305).
- Not resolved: the same values can still reach the implementer, and evidence 18, through pytest output that the
  contract exempts from the mask (node IDs), and through number forms the mask's list does not name: S32a-16. When
  S32a-16's remedy is in place, S32a-1 can be re-checked as resolved. Only the Owner closes it and lifts the stop.

### S32a-13 — MATERIAL, rule-4 — PARTLY RESOLVED (not resolved in full)
Element by element against the Owner's decision 4 of 04:24 +07 (entry of commit `1a03053`, journal lines 3295–3307):

| Element of the decision | Where in r3 | Result |
|---|---|---|
| every read of an existing file under `src/` or `tests/`, repository or copy, `src/config.py` of L-4 and every test of G-3 included, through one mask; G-1 the same mask | §0 line 61; status line 17; §F.1 common rules lines 286–287 (L-4, L-5, L-7); §F.2 lines 291–292; G-1 to G-3 lines 303–305; §E lines 222–224 and 244–246 (proofs); §F line 265; §Q lines 344–345 | in place |
| the mask removes every integer of four or more digits in any form, needs no forbidden value, fails closed, self-tested on a synthetic file, approved at AG-0 | §F.2 lines 293–299; U-8 line 408; OD32-2 line 416; plan §1 lines 13–14, §2 lines 19–21 | in place, except that the form list reads as closed: S32a-16 (b) |
| pytest output only node IDs with pass or fail, or through the mask; never an assertion message or a variable value | §0 line 62; §E lines 229–232; M9 line 195; M10 line 196; OD32-9 line 423 | not in full: node IDs are shown and recorded without the mask, and a node ID can carry a value: S32a-16 (a) |
| §E and M10 claim only what the name list proves; the Owner marks, at the name-list view, the tests that check raw data or imitate `src/loading.py`; those go to U-3 and are not read | §E lines 213–215, 219–224; M10 line 196 (last sentence); §G lines 311–316; G-3 line 305; U-3 line 403; OD32-10 line 424; plan §2 line 24 | in place |
| `rtk` outputs not read, not backed up, named in §G and a new U item, deleted by the Owner at closure | §0 line 64; §G lines 316–318; U-9 line 409; §F line 265; §Q line 345 | in place |
| not option (b) | §F.2 lines 294–295 ("no such value is ever typed into a command") | consistent |

Result: PARTLY RESOLVED; the remaining part is S32a-16.

### S32a-14 — NON-MATERIAL — RESOLVED
§A item 9 line 144: "from STEP 3.3 on, the column guard writes its result per configuration into each run manifest, so
that every PHASE 3 feature set, X and A, B, C of STEP 3.6 included, has its recorded check (Owner, 04:24 +07,
S32a-14)"; M6 line 192 ("the per-configuration column-guard record of §A item 9"); plan Pha 4 line 40; §0 line 65. This
is the Owner's decision 5 (journal lines 3308–3309). Label point: S32a-17 (a).

### S32a-15 — OBSERVATION — RESOLVED
(a) No stale reference: status lines 7–11 cite the re-check 1 report and the findings table draft 03; document control
line 32 protocol draft 05; §0 lines 48, 49 and 68 cite draft 05 and rows draft 08; a search of r3 finds "draft 04" only
in the evidence kept unchanged (line 18) and the DS-1 sheet name (line 74); line 30 "At candidate r2 … `884e7dc…`"
is a dated record and still true. (b) L4 is in r3 and reviewed here (check 4). (c) §E lines 235–238 and §0 line 66:
`--noconftest` kept, a tracked `conftest.py` not loaded, its role checked at the name-list view (decision 7, journal
lines 3313–3315); wording point S32a-17 (d). (d) §E lines 216–217: a configuration file enters only a second copy with
its own name list and proof. (e) M11 line 197: "the runner safety review of the card (PHASE 3 plan §5)". (f) §F
"Modify" line 264: "this contract and its plan (their status lines; …)".

### S32a-2 to S32a-12 — stay RESOLVED

| ID | Class | Location and evidence in r3 |
|---|---|---|
| S32a-2 | MATERIAL, rule-4 | §0 line 53; §A item 6 lines 128–132; M6 line 192; OD32-3 line 417. Unchanged from r2. |
| S32a-3 | MATERIAL, rule-4 | §E lines 248–250 (the Owner's acceptance line naming the proof's SHA-256; a run without it BLOCKED); §C line 171; plan §2 line 25; S32-p §H lines 326–327, M12 line 198, M9 line 195 "after M12"; §R.1 line 370. |
| S32a-4 | MATERIAL, rule-4 | M2 line 188; M3 line 189; §A item 3 lines 108–117; §H item 2 lines 333–337. |
| S32a-5 | MATERIAL, rule-4 | Base line 30; §B item 6 line 161; M1 line 187; plan Pha 0 line 36. |
| S32a-6 | NON-MATERIAL | §0 line 57; M2 line 188; OD32-7 line 421. |
| S32a-7 | NON-MATERIAL | §A item 9 lines 139–147, now with L4 (check 4). |
| S32a-8 | NON-MATERIAL | G-1 to G-3 lines 303–305 (now through the one mask); §E lines 225–238 (`-c` empty file, `--rootdir`); U-3 line 403; §E lines 241–243 and §A item 1 line 89 (the scorer's temporary repository and explicit root). |
| S32a-9 | NON-MATERIAL | OD-P3-123, rows draft 08 line 49: its decision cell hashes equal to draft 07 (`e4430722…`, both drafts); item by item as OD-P3-113 (plan line 594): scope sentence with the STEP 3.2 contract; (1) to (3) and (5) with `OD32-n`; (4) adds "never changes a rule on the results of tests and gates once a result it governs is known" (stricter; flagged [P] in the notes, lines 62–64); OD-P3-113 (6) has no counterpart and (7) becomes (6). Its source cell now cites the entry of commit `9c09198`, which holds decision 14 (journal lines 3187–3188). r3: §0 line 68; §S line 381; §R.1 lines 365–375 (line 372 "only when committed (OD-P3-123 item (3))"); M13 line 199; §C AG-4 line 175; plan §2 line 29, §4 lines 61–64, Pha 9 line 45. |
| S32a-10 | OBSERVATION | §F "Read" line 261; §F.1 common rules lines 284–286. |
| S32a-11 | OBSERVATION | §0 line 56; §A item 2 lines 103–106; M2 line 188; plan Pha 1 line 37; OD32-4 line 418. |
| S32a-12 | OBSERVATION | PV5-5: §0 line 48, §A item 2 lines 99–101, item 3 line 113, M6 line 192. PV5-6: §0 line 49, §B item 2 line 155. |

## New findings

### S32a-16 — MATERIAL — rule-4 (data protection, the Holdout size) — OD-P3-107 item (3) — pytest node IDs are exempt from the mask, though a node ID can carry a value; and the mask's list of number forms is narrower than "any form"
- Check: 1 and 3 (text new in r3: the pytest output rule, the mask, M9, M10).
- Recognised at 05:08 +07 and reported to the Owner in chat at once. At 05:15 +07 the Owner applied the stop under item
  (3) to S32a-16, with the same scope as S32a-1 and S32a-13. No copy exists; no test was read or run; nothing under
  `src/` or `tests/` was read in this session.
- Location: r3 §E lines 228–232 (the command with `-v --tb=no -rN --disable-warnings <node IDs>`; "The output shows the
  node IDs with pass or fail and the summary line only … any other output is shown only through the mask of §F.2");
  §F.2 lines 291–294 ("… and so does any command or test output that is not limited to node IDs with pass or fail. The
  mask removes every integer of four or more digits in any form: plain, with `_`, `,` or `.` between digit groups,
  inside a string, and every number written in scientific notation") and lines 296–297 (self-test "on a synthetic file
  that holds each form"); M9 line 195 ("the node IDs with pass or fail and the summary line, never an assertion message
  or a value"); M10 line 196 ("no pytest output showed an assertion message or a value"); U-3 line 403 (tests "listed
  by node ID"); §R.1 line 374 (evidence 18 committed on the branch at Pha 7, reaching `main` with the merge); plan Pha 7
  line 43; §0 line 62; OD32-9 line 423.
- Evidence:
  - (a) The Owner's decision 4 (journal lines 3302–3303): "pytest output holds only node IDs with pass or fail (for
    example `--tb=no -q`, with no failure details), or goes through the same mask. An assertion message or a variable
    value is never shown." With `-v`, pytest prints one line per test with its node ID. For a parametrised test the node
    ID ends in an ID that pytest builds from the parameter values; an integer parameter appears as its digits, as in
    `test_name[<value>]` [I: pytest behaviour from general knowledge; not checked in this session, since no test may be
    run]. A test parametrised over a count would therefore print that count in clear, outside the mask, and M9 records
    the node IDs into evidence 18, which is committed and reaches `main` (§R.1 line 374), that is, published. Depending
    on the pytest version, `-v` may also print skip and xfail reasons beside the node ID [UNVERIFIED: the pinned version
    is in `requirements.txt`, outside my read list]. The Owner's own example, `-q`, prints no node IDs.
  - Whether any existing test has such a parameter is [UNVERIFIED]: tests may not be read. It is plausible [I]:
    `README.md` line 124 (`src/config.py`: "SEED + mọi hằng số — khai báo DUY NHẤT"), line 138 (`tests/` "gương của
    src/") and line 110 (`pytest tests/ -q` as the check of the environment and the data); the journal records a
    module-level constant holding class counts in `src/loading.py` (lines 2465–2468). The Owner's marks at the
    name-list view cover tests that "check raw data or imitate `src/loading.py`", chosen by file name (§E lines
    213–215; OD32-10 line 424); a test of the constants of `src/config.py` is not necessarily among them [I].
  - (b) The Owner's decision says "in any form (with `_`, `,` or `.` between digit groups, inside a string, in
    scientific notation)"; r3 §F.2 line 293–294 turns the parenthesis into the list after a colon, and the self-test
    (line 296–297) covers "each form" of that list. Forms not named: digit groups separated by a space, a no-break or
    thin space, or an apostrophe; integer literals in hexadecimal, octal or binary notation [I]. This failure mode has
    occurred: in STEP 3.1, "The mask caught digit runs of five or more but not Python integer literals written with `_`
    separators", and a module-level constant holding class counts was printed (journal lines 2465–2473, output-control
    deviation of about 03:52 on 2026-10-23).
- Effect: values on the never-output list of `OD31-20` (absolute row counts; directive D9; protocol §22, "no absolute
  Development row count, class count or WOE bin count" is published) can be shown in clear to the implementer and, for
  (a), recorded in evidence 18 and published, so the masked-read rule of G-1 and the mask of §F.2 can be bypassed
  through test output. A finding that can affect data protection, the Holdout included: rule-4 (OD-P3-107 item (4)),
  classed MATERIAL; it is the remaining part of S32a-13 (element "pytest output") and of S32a-1.
- Remedy proposed (combinable; the Owner's choice; it changes no decision, it applies decision 4's last sentence to
  node IDs):
  - (a) Every pytest output, node IDs and the summary line included, goes through the mask before it is shown or
    recorded: in §E lines 229–232, replace the exemption by "the whole output is shown only through the mask of §F.2";
    in §F.2 line 292, "and so does every command or test output"; M9, M10, U-3 and OD32-9 record node IDs in masked form
    only. Two node IDs that mask to the same text are told apart by their position in the collected order, never by a
    hash of the unmasked ID (a hash of a short number can be reversed by trying every value). Or the Owner's own
    example: `-q` output with no node IDs, failing tests identified only through masked output.
  - (b) State the listed forms as examples of "any form", add the forms of (b) above to the mask and to its self-test
    file, or define the mask by rule: every run of digits and separators (`_`, `,`, `.`, `'`, any space) whose digits,
    with the separators removed, number four or more, and every non-decimal integer literal.

### S32a-17 — OBSERVATION — labels and consistency points on text new in r3
- (a) Implementer text not labelled `[PROPOSED]`: §F.2 lines 297–298, "Over-masking, for example of a date or a version
  number, is accepted"; §E lines 236–237, "and a test that needs one of its fixtures goes to U-3"; §A item 9 line 144,
  "the record tested on synthetic data at Pha 4"; §A item 9 line 147, the gate "AG-2" of L4. None relaxes a control
  (each is stricter or neutral); the labels keep the line between the Owner's decisions and proposals.
- (b) L4: §A item 9 line 147 names AG-2 as its gate, but §C AG-2 (line 173) lists "evidence 18 and `docs/18`" without
  the L4 evaluation, and the S32-b scope (§H item 2, lines 333–337) does not name it. Naming it in both would make the
  gate traceable.
- (c) Time box: option A (`ag0-decision-notes-draft-01.md` line 36) says "about 0.05 day inside Pha 7 [I]" and, in its
  effect column, "the time box stays at 4.9 days"; r3 §T lines 389–391 and plan lines 43 and 47 give 4.95 days (recomputed:
  0.3 + 0.75 + 0.5 + 0.5 + 0.8 + 0.5 + 0.25 + 0.55 + 0.5 + 0.3 = 4.95), slack 0.05. Inside the accepted 4 to 5 days; the
  figure differs from the text of the option the Owner chose.
- (d) §E line 236, "whether one exists, and what it provides, is seen at the name-list view by the Owner": a name list
  shows that a `conftest.py` exists, not what it provides. The Owner's decision reads "its role is checked at the view of
  the list of file names" (journal line 3314–3315). Suggested: "whether one exists is seen in the name list; its role is
  checked by the Owner at that view".
- (e) Files that tests write in the pytest base folder (`<copy>/pytest-tmp`, §E lines 210 and 229) are not under `src/`
  or `tests/`; §F.2 line 292 covers "any command or test output", but whether such files count as test output, and are
  read only through the mask, is not stated.
- (f) In this session the environment's `rtk` hook reformatted command output (`wc -l` printed shortened paths and a
  total line) [V, this session]; whether it rewrites the pytest command or the mask command is [UNVERIFIED]. M9 records
  "the exact command" (line 195); U-9 covers only the outputs the hook keeps. A Pha 0 check that the test command and the
  mask run as written, or a record of the command as executed, would keep M9 exact.

## Checks without finding

1. **Owner decisions of 04:24 (check 2).** Decision 3 (stop allowances; "No file under `src/` or `tests/` … is read
   before AG-0") → status lines 14–19 and §A item 1 line 79–80 (a listing by name only). Decision 4 → see S32a-13.
   Decision 5 → S32a-14. Decision 6 → §0 line 70; §A item 9 line 147; U-6 line 406; OD32-8 line 422; plan §2 line 28,
   Pha 7 line 43. Decision 7 → S32a-15. Decision 11 → §0 line 49. Decision 12 → status lines 3–12; findings table draft
   03. Each is marked `OWNER-DECIDED` with the time; what the implementer adds is marked `[PROPOSED]` or `[CHƯA CHỐT]`
   (the mask script, the pytest flags, the copy-root name, the indicator name, the quantile method, the branch, the
   evidence names) except the points of S32a-17 (a). Nothing the Owner left open is decided by the implementer.
2. **Data boundary (check 3).** The mask of §F.2 and every read that must pass through it; the claims of §E, M10 and
   §G limited to what a name list shows (M10 line 196 last sentence; §G lines 314–316); the Owner's marks at the
   name-list view; the `rtk` outputs (§G, U-9): in place, as tabled under S32a-13. Gaps: S32a-16 (pytest output, the
   mask's form list); S32a-17 (e), (f).
3. **L4, option A (check 4).** §A item 9 line 147 states option A as the notes give it (lines 36–43: the impact
   evaluation at Pha 7 in `docs/18` and evidence 18; "which control of PHASE 3 checks the column names of the feature
   table independently of G24"; from the standing read list only; no code of STEP 2.5 changed; a read outside it stops
   and goes to the Owner) and as the Owner decided ("STEP 3.2 receives L4, with the impact evaluation at Pha 7,
   recorded in evidence 18", journal lines 3310–3312). It agrees with `docs/17` line 98 ("L4 (STEP 2.5) | deferred item
   (DLP) with work | STEP 3.2 (proposed; the PHASE 3 plan names no STEP) | a recorded impact evaluation | open") and
   with the STEP 2.5 contract line 520 ("**L4 DEFERRED:** one clause of the INST G24 (column names equal the requested
   list) is always true; not changed in STEP 2.5"). Record: evidence 18 item `L4 impact evaluation` and `docs/18`.
   Plan Pha 7 line 43 and §2 line 28 carry it. Points: S32a-17 (a), (b), (c).
4. **Order and records.** Plan §2 lines 18–30 fix the order in advance: re-check 2 → the Owner's decisions and the
   lifting of the stop → the mask written and self-tested (U-8) → protocol version 5 with OD-P3-116 to OD-P3-123, T5,
   §17 row → AG-0 commit with the mask approval → Pha 0 → per code Pha (code → the Owner's commit → copy → the Owner's
   marks → masked proofs → acceptance → tests with limited output → Pha gate) → AG-1 → Pha 7 (proof → S32-p →
   acceptance → suite → L4) → AG-2 → S32-b → AG-3 → merge → M13 → AG-4. §R.1 lines 365–375 state when each record is
   written and committed. `OD32-1` to `OD32-10` (lines 415–424) match plan §4 line 61.
5. **Effort and tier B.** §T: 4.95 days, recomputed; candidate r3 is the third and last (status line 4); re-check 2
   held in a fresh session with PV5 (OD-P3-115).
6. **Findings-handling table draft 03 (checked, not relied on).** Its S32-a entries point to the r3 locations above; its
   claim for S32a-13, "in place", does not see the node-ID exemption and the form list (S32a-16).

## Stop (OD-P3-107 item (3))

At 05:08 +07, checking element "pytest output" of S32a-13, I recognised S32a-16 as a finding about data protection and
the Holdout size. I stopped every read and reported it to the Owner in chat at once, with the evidence, the
classification and the options. At 05:15 +07 the Owner decided: the stop under item (3) applies to S32a-16 with the same
scope as S32a-1 and S32a-13; option A, continue re-check 2 in this session, reading only the files of the prompt's
list, with no read of `src/` or `tests/`, no test, no copy and no git command beyond the two permitted forms; finish
PV5 and the rest of S32-a, check S32a-9 against rows draft 08, and write both reports. Everything after 05:15 ran under
that decision. Whether item (3) also covers other activities is for the Owner.

## Method, reads and deviations

- Read (Read tool, `sed -n`, `grep -n` on one named file): the prompt; every file of both tables (candidate r3 contract
  and plan in full; the r2 → r3 diffs; the AG-0 notes; the findings table; the earlier reports; rows draft 08); the
  PHASE 3 plan rows listed in the PV5 report; the journal headings, lines 2463–2489, 2654–2660, 2763–2768, 2784–2790,
  2878–2890, 2948–2960, 3100–3359 and 3452–3474; the version 1 review report lines listed in the PV5 report; `docs/17`
  lines 86–99; the STEP 2.5 contract line 520 only; `README.md` lines 95–151 only (no search of it).
- Commands and deviations: as in the PV5 report (the two git forms in a shell `for` loop after `cd`; `grep -n`,
  `grep -c` and `cut` on piped `diff` output; `sed -n` substitutions; one `wc -c`; one display of a `diff -u` cut and
  re-read in parts; the `rtk` hook proxied and reformatted output, and whether it kept any output under its folder is
  not known to me; nothing there was opened). `mkdir` of this folder, as the Owner allowed.
- Not read: `data/`, `artifacts/`, `.venv/`, the decision record or any copy, evidence 09, the DEC-060 evidence file,
  A.10, A.14, `src/loading.py`, `src/config.py` or any file of `src/` or `tests/`, the `rtk` outputs, session
  transcripts, `requirements.txt`, any drafts file not named in the prompt. No `git archive`, copy, branch or test. No
  file changed except the two reports in `~/CREDIT09-local-drafts/step32-contract-r3/review/`; not mirrored to the
  backup repository by me.

## Open questions for the Owner

- S32a-16: which remedy, (a) and (b) or the `-q` variant; and the route for a text change, since r3 is the last
  candidate under OD-P3-114 item (1) and no text is added after re-check 2 (decision 6, journal line 3311–3312), and any
  further re-check is outside the limit of item (1) and is held only on an order recorded under item (8).
- S32a-1 and S32a-13: closure and the lifting of the stop stay with the Owner; the reviewer's result is "partly
  resolved", pending S32a-16.
- S32a-17: (a) labels; (b) the L4 gate; (c) 4.95 against 4.9 days; (d) the `conftest.py` wording; (e) files in the
  pytest base folder; (f) a Pha 0 check of command rewriting.
