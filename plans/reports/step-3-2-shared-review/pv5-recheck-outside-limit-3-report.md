# PV5 — last re-check outside the limit (OD-P3-107 item (8)): change list draft 12 and rows draft 11 against their previous drafts

**Session clock (`date`, +07, 25/10/2026):** prompt SHA-256 checked at the start; file checks at 22:47:47; reads
stopped at 23:08:51 on finding S32a-28 (S32-a report; OD-P3-107 item (3)); the Owner's decision of 23:11 (option A)
allowed this session to write its two reports with no further read; this report written from 23:17:25.
**Reviewer:** a fresh session that wrote none of the reviewed files and ran none of the earlier reviews or re-checks.
**Subject and order:** PV5 under OD-P3-107 item (1) and OD-P3-115; this is the last re-check outside the limit,
ordered under item (8) (journal entry of commit `5eb2f00484c010b5a630f648c96a6ab0aab06580`, item 6; OD-P3-126), which
for this subject covers only the diff of the PV5 drafts: change list draft 11 → 12 and rows draft 10 → 11. The protocol
text is draft 06, unchanged. Unchanged text is checked only where it bears on a MATERIAL or rule-4 issue. Findings
`PV5-n`; S32-a has its own report and IDs. Nothing here is decided, closed or downgraded by the reviewer.
**Prompt:** `~/CREDIT09-local-drafts/step32-contract-r6/recheck-outside-limit-3-prompt-draft-01.md`, SHA-256
`813b943746887c6a3f2c2b66d9b2033cb323c92548a0bc7f218304419311c3a4`, equal to the value the Owner gave at 22:44 +07,
with the Owner's fill-in `<second out-of-limit entry commit>` = `5eb2f00484c010b5a630f648c96a6ab0aab06580`, the stated
intended blanks (the date in line 9 of protocol draft 06; `<second out-of-limit entry commit>` and `<commit of …>` in
contract r6, rows draft 11 and change list draft 12) and the Owner's command table of 22:44 (quoted in the S32-a
report).

## SHA-256 checks (`shasum -a 256 -c` on a list given by `echo`, each file by its full path; all under `~/CREDIT09-local-drafts/`)

| File | SHA-256 (expected = recomputed) | Result |
|---|---|---|
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-12.md` | `0563d48e9597603cfa599277d5bcbc91c595cd8c88e1f3ad20d0209843d31fbe` | OK |
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-11-to-12.diff` | `75f038f78ce8c52a00be68b665b7902ccbd3c014e0a7d7a2d84abb2a63c2ae16` | OK |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-11.md` | `b946b4cdb8d6e4bb26a7ae41c338d06e2c40c86a2438c813232bdb678e80a71e` | OK |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-10-to-11.diff` | `943fbd4453991101e5365cfd48fed1d78abb18445e3de72cf9189220c5286ecb` | OK |
| `step32-contract-r6/findings-handling-table-draft-06.md` | `37b053d235c6824bc8bf491800255a410ad6dd072c037571e05f6c50ea96cef9` | OK |
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-11.md` | `375c89406b0c0111a9e75015e84dd8c5302287c76ad33841da5d23e034160bd7` | OK |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-10.md` | `68c8e88c30bcb0cf9eeee7b4573fc6a8667468382d66683b0508c1e6e48d88df` | OK |
| `step32-protocol-v5-r1/protocol-phase-3-v5-draft-06.md` (unchanged) | `110fb77f86976d11d9f1195ad8e2ca63e13dd31f73a71a5ec0abcc12bea88996` | OK |
| `step32-contract-r5/review/pv5-recheck-outside-limit-2-report.md` | `d5b42bd1d9359e4cb941a8e42b6ed69650a6f5352342de2d2fd42e2d10ce8abe` | OK |
| the other 18 files of the prompt's tables (S32-a report) | as listed there | OK |

Repository (read-only), `git log -1 --format=%H --` and `git diff --quiet HEAD --` (exit 0 for each): protocol
`42b080e39ebba114bed1104bac413bcdab994fd9`; journal `5eb2f00484c010b5a630f648c96a6ab0aab06580` (equal to the Owner's
fill-in); PHASE 3 plan `884e7dc798d7bafe23ef024a64d115836f8abdb4`; STEP 3.1 contract
`7c79cc530264fd67ba5d4e4490811565eb8606e8`; `docs/17-phase-3-intake.md` `4bd5b9ffa1981e42a181eb81749e24812686bdd5`.

Diffs: both provided diffs are in plain `diff` form; `diff` of the drafts, recomputed, equals each of them (`diff` of
the two outputs, exit 0).

## Verdict

**PASS WITH CONDITIONS** — no MATERIAL and no rule-4 finding on PV5. PV5-16 **RESOLVED**: points (a) to (e) are
handled as item 13 of the entry of commit `5eb2f00` states ("the reviewer's remedies"). PV5-1 to PV5-15 stay resolved:
the protocol text is draft 06, unchanged. OD-P3-126 agrees with items 4 to 14 of the entry of commit `5eb2f00`. New: one
OBSERVATION, PV5-17, on the drafts only. Conditions that stay with the Owner: the status of protocol §27.2 item 2 at
OD-P3-122 (PV5-6); the intended blanks filled at commit; protocol version 5 not committed before S32a-18 and S32a-22
are closed (decision 13 of the entry of commit `382f7d1`; item 15 of the entry of commit `5eb2f00`). This verdict lifts
no stop: the stop under OD-P3-107 items (2) and (3) on S32-a (S32a-1, S32a-13, S32a-16, S32a-18, S32a-22 and, from
23:11 +07, S32a-28) stays with the Owner, and S32a-28 brings item 7 of the entry of commit `5eb2f00` into effect for
STEP 3.2.

## Check 7 — change list draft 11 → 12, rows draft 10 → 11, and the protocol text

### The protocol text

- Protocol text draft 06 recomputes to `110fb77f…8996`, the value of the prompt and of the earlier re-checks outside
  the limit. The status of change list draft 12 says "the protocol text is not changed (draft 06)"; rows draft 11 names
  no other protocol text. The repository protocol file's last commit is `42b080e…` and it is clean, as at the earlier
  re-checks. **No protocol file in the read list changed.** Whether another protocol draft exists in the folder cannot
  be shown with the permitted commands (no `ls`); none is named by the drafts.

### Change list draft 11 → 12 (`diff`, five changed places)

| Place (draft 11 → 12) | Change | Belongs to |
|---|---|---|
| line 1 | draft 12 | — |
| line 4 → lines 4–10 (status) | 21:54 +07 added to the permissions; draft 12 built from draft 11 (`375c8940…0bd7`, equal to the recomputed value) for PV5-16: the 20:30 decision cited by the committed entry (PV5-16 (c)), one C30 paragraph wrapped (PV5-16 (e)), the rows of rows draft 11 with OD-P3-126 "in C12, C13 and the codes line"; "the protocol text is not changed (draft 06)" | PV5-16; point PV5-17 (c) |
| lines 67–69 → 73–78 (decisions and codes) | "decision 10 of the journal entry of commit `382f7d180dea9860ec5c4ef638a19063f200cf90`"; a new bullet for the 21:54 decision on PV5-16, "item 13 of the journal entry drafted in `step32-contract-r6/` (commit `<second out-of-limit entry commit>`)" (an intended blank); the codes line names `od-p3-rows-ds1-draft-11.md` | PV5-16 (c); point PV5-17 (a) |
| lines 287–290 → 296–299 (C12, heading line 294) | "the rows OD-P3-116 to OD-P3-126 of `od-p3-rows-ds1-draft-11.md`"; the plan-row draft "lacks OD-P3-123 to OD-P3-126"; rewrapped | OD-P3-126 |
| line 452 → 461 | "OD-P3-119 states the same (`od-p3-rows-ds1-draft-11.md`)" | reference |
| lines 607–612 → 616–621 (C30, "Draft 10 (PV5-13)") | the same words, rewrapped; no character beyond column 120 (`sed -n '616,621p' | cut -c121-` gives 0 characters) | PV5-16 (e) |

### Rows draft 10 → 11 (`diff`, eight changed places)

| Place (draft 10 → 11) | Change | Belongs to |
|---|---|---|
| title; status line 4 → lines 4–8 | draft 11; 21:54 +07 added; built from draft 10 (`68c8e88c…88df`, equal to the recomputed value); OD-P3-126 added; OD-P3-125 cites items 4 to 7, 11 and 12 of the entry of commit `382f7d1`; codes, placement, commit order and notes cover OD-P3-126; the notes cite the 20:30 decisions by the committed entry | PV5-16 (a), (b); OD-P3-126 |
| "Codes" 34 → 38, "Placement" 36 → 40, commit order 40 → 44 | OD-P3-116 to OD-P3-126 | OD-P3-126 |
| OD-P3-125, line 58 → 62 | source: "items 4 to 7, 11 and 12 of the journal entry of commit `382f7d180dea9860ec5c4ef638a19063f200cf90`"; the decision cell is the same (the two lines of the diff compared by reading) | PV5-16 (b) |
| OD-P3-126, new line 63 | new row | OD-P3-126 (below) |
| notes, lines 70–71 → 75–77 | the 20:30 decisions "are recorded in the entry of commit `382f7d18…`"; the 21:54 decisions "in the entry drafted in `step32-contract-r6/`, whose commit fills `<second out-of-limit entry commit>` in OD-P3-126" | PV5-16 (a); point PV5-17 (a) |
| notes, lines 74–75 → 80–83 | "[P] OD-P3-116 to OD-P3-126 are committed together with protocol version 5, before AG-0; protocol version 5 is not committed before S32a-18 is closed (Owner, 2026-10-25 20:30 +07; decision 13 of the entry of commit `382f7d1`) nor before S32a-22 is closed (Owner, 21:54 +07; item 15 of the entry of commit `<second out-of-limit entry commit>`); OD-P3-107 item (6)" | PV5-16 (a); item 15 |

### PV5-16 against item 13 of the entry of commit `5eb2f00` (the reviewer's remedies; second re-check PV5 report lines 121–138)

| Point | Remedy | Draft 12 / draft 11 | Result |
|---|---|---|---|
| (a) | the rows note cites decision 13 of the entry of commit `382f7d1`, not "item G" | rows lines 80–83 | handled |
| (b) | the source of OD-P3-125 cites items 4 to 7, 11 and 12 | rows line 62, with the commit filled | handled |
| (c) | "drafted in" becomes "of commit" for the entry of `382f7d1` | change list lines 73–74; rows lines 75–76 | handled |
| (d) | information only | no change needed; `grep -n` finds no `<commit of` in rows draft 11 | handled |
| (e) | the C30 paragraph wrapped | change list lines 616–621 | handled |

**PV5-16 — OBSERVATION — RESOLVED.**

### OD-P3-126 against items 4 to 14 of the entry of commit `5eb2f00` (journal lines 3688–3733)

| Item | Entry | OD-P3-126 (rows draft 11 line 63) | Result |
|---|---|---|---|
| 4, choice | option (i), design M-B | "Under the stop rule of OD-P3-125 the Owner chooses option (i), design M-B" | consistent |
| 5, last candidate | exactly one last candidate, r6, only within items 8 to 13; the execution of option (i), not a new exception to OD-P3-114 beyond that scope | the same, with the scope listed (M-B and its result forms; S32a-23; S32a-24; S32a-25; S32a-26 and PV5-16); "OD-P3-114, OD-P3-124 and OD-P3-125 are not edited" | consistent |
| 6, last re-check | fresh session; scope S32a-22 to S32a-26, the conclusion for S32a-1, S32a-13 and S32a-18, the diff r5 → r6, the code of the new tools and their self-test, the diff of the PV5 drafts; held only after the entry is committed; lifts no stop and closes no finding | the same, with "read and not run" (item 14) | consistent |
| 7, last stop rule | a MATERIAL finding in the protection of outputs → option (ii); no seventh candidate, no further change of the text | the same | consistent |
| 8, M-B | every character with a numeric value (Nd, No, Nl), no threshold, on every output and record that §F.2 items 1, 2 and 4 cover; self-test over every code point; M-C kept; scientific and magnitude rules and the threshold dropped | the first part as "on every output and record that the output protection of the contract covers"; the rest by its source (items 4 to 14). The row says nothing about a non-decimal rule, so it agrees with item 8 and not with the "non-decimal" of contract r6 §F.2 item 3 (S32-a report, S32a-28) | consistent |
| 9 to 13 | R-C under M-B; S32a-23 to S32a-26; PV5-16 | named in the scope list | consistent |
| 14, drafts and tools | new files only; new tool names; run only on the synthetic files; r5 tools unchanged; the Owner reruns the self-test at AG-0 | the same | consistent |
| — | — | "This row lifts no stop under OD-P3-107 item (2) or (3), closes or resolves no finding and grants no permission"; source "items 4 to 14 of the journal entry of commit `<second out-of-limit entry commit>`" (an intended blank); item 15 cited in the notes (line 82) | consistent |

### Earlier findings

| ID | Class | Result | Evidence |
|---|---|---|---|
| PV5-16 | OBSERVATION | RESOLVED | the PV5-16 table above |
| PV5-15 | OBSERVATION | stays RESOLVED | the drafts keep its remedies; the protocol text is unchanged |
| PV5-1 to PV5-14 | as before | stay RESOLVED | protocol text draft 06 unchanged; PV5-6: its status stays the Owner's, with OD-P3-122 |

## New findings

### PV5-17 — OBSERVATION — wording at the blanks and one reference in change list draft 12

- (a) When `<second out-of-limit entry commit>` is filled, change list draft 12 lines 76–77 ("item 13 of the journal
  entry drafted in `step32-contract-r6/` (commit `<…>`)") and rows draft 11 lines 76–77 ("recorded in the entry drafted
  in `step32-contract-r6/`, whose commit fills …") keep "drafted in"; PV5-16 (c) changed the same form to "of commit"
  once the entry was committed.
- (b) The status of change list draft 12 names "C12, C13 and the codes line" for the rows of draft 11. The diff changes
  C12 (heading line 294; lines 296–299), line 461 and the codes line (line 78); the heading of C13 is at line 301.
  Whether line 461 lies in C13 was not checked (no further read after the stop) [UNVERIFIED].
- (c) Information, unchanged text, outside the scope of this re-check and not counted as a finding: lettered citations
  "(04:24 +07, item C)" stand in change list draft 12 lines 62, 473, 605 and 633 and in rows draft 11 line 18.
- Drafts only; no effect on the protocol text.

## Checks without finding

1. **No relaxation.** Every changed place of both drafts is a citation, a reference, a range of row numbers, the new
   row OD-P3-126 or a rewrap; no BLOCKED clause, gate, threshold, Holdout, leakage or stop control is touched.
2. **Base hashes.** Change list draft 12 names draft 11 by `375c8940…0bd7` and rows draft 11 names draft 10 by
   `68c8e88c…88df`; both equal the recomputed values.
3. **Commit order.** Rows notes lines 80–83 agree with decision 13 of the entry of commit `382f7d1`, with item 15 of
   the entry of commit `5eb2f00` and with contract r6 §B item 2 (lines 176–178) and U-1 (line 488).
4. **Blanks.** `<second out-of-limit entry commit>` stands in rows draft 11 lines 63, 77 and 82 and change list draft 12
   line 77, the places the findings table lists; no `<commit of` remains in either draft.
5. **Findings table draft 06 (checked, not relied on).** Its PV5-16 row (line 41) matches the locations above.

## Stop (OD-P3-107 item (3))

At 23:08:51 +07, on the S32-a side, I recognised S32a-28 (S32-a report) as a finding about data protection, the Holdout
included, stopped all reads and reported it to the Owner in chat. The PV5 checks of this report had all been made
before the stop. At 23:11 +07 the Owner applied the stop under item (3) to S32a-28, with the same scope as S32a-1,
S32a-13, S32a-16, S32a-18 and S32a-22, and chose option A: continue in this session with no further read; create the
folder `step32-contract-r6/review`, write the two reports in English and paste them in full.

## Method, reads, commands and deviations

- Read for this subject: the prompt; the `diff` of change list draft 11 → 12 and of rows draft 10 → 11 in full, each
  also recomputed and compared; `grep -n` of change list draft 12 and rows draft 11 for blanks, "drafted in" and
  lettered citations, and of change list draft 12 for the headings of C12 and C13; the width of change list lines
  616–621 (`sed -n`, `cut`, `tr`, `wc -c`); the width of rows draft 11 line 63 (`wc -c`); the PV5 report of the second
  re-check outside the limit; the journal entries of commits `382f7d1` (lines 3562–3659) and `5eb2f00` (lines
  3661–3763); the findings table draft 06.
- Not read: change list draft 12 and rows draft 11 outside the parts named; the protocol text draft 06 (hash only);
  every path the prompt forbids (S32-a report, "Method").
- Commands and deviations: as in the S32-a report (same session); the Owner acknowledged the deviations at 23:11 +07,
  item (3).
- No file changed except this report and the S32-a report, in the new folder
  `~/CREDIT09-local-drafts/step32-contract-r6/review/`. Their SHA-256 values were not computed (no further read
  allowed); neither is mirrored to the backup repository by me.

## Open questions for the Owner

- PV5-6: the status of §27.2 item 2 at OD-P3-122 (the text proposes APPROVED).
- PV5-17: (a) and (b) before the drafts are committed; (c) for information.
- Version 5 is not blocked by a PV5 finding. By decision 13 of the entry of commit `382f7d1` and item 15 of the entry of
  commit `5eb2f00` it is not committed before S32a-18 and S32a-22 are closed; item 15 does not name S32a-28, which now
  keeps STEP 3.2 under item 7 of the entry of commit `5eb2f00`. Whether S32a-28 also holds version 5, and whether
  version 5 is approved and committed apart from STEP 3.2, is the Owner's decision.
