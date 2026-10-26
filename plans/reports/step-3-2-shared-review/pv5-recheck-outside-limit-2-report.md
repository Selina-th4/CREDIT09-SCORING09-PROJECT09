# PV5 — second re-check outside the limit (OD-P3-107 item (8)): change list draft 11 and rows draft 10 against their previous drafts

**Session clock (`date`, +07, 25/10/2026):** prompt SHA-256 checked at the start; file checks at 21:08:40; reads
stopped at 21:32:28 on finding S32a-22 (S32-a report; OD-P3-107 item (3)); the Owner's decision of 21:38 (option A)
allowed this session to write its two reports with no further read; this report written from 21:41:53.
**Reviewer:** a fresh session that wrote none of the reviewed files and ran none of the earlier reviews or re-checks.
**Subject and order:** PV5 under OD-P3-107 item (1) and OD-P3-115; this is the second re-check outside the limit,
ordered under item (8) (journal entry of commit `382f7d180dea9860ec5c4ef638a19063f200cf90`, item 6; OD-P3-125), which
for this subject covers only the diff of the PV5 drafts: change list draft 10 → 11 and rows draft 09 → 10. The protocol
text is draft 06, unchanged. Unchanged text is checked only where it bears on a MATERIAL or rule-4 issue. Findings
`PV5-n`; S32-a has its own report and IDs. Nothing here is decided, closed or downgraded by the reviewer.
**Prompt:** `~/CREDIT09-local-drafts/step32-contract-r5/recheck-outside-limit-2-prompt-draft-01.md`, SHA-256
`9d0e76194cb2c06b977f18a50a82af2bfd00488e9fc86c6ddb3a3cfee1165c2b`, equal to the value the Owner gave at 21:04 +07, with
the Owner's fill-in `<out-of-limit entry commit>` = `382f7d180dea9860ec5c4ef638a19063f200cf90`, the stated intended
blanks (the date in line 9 of protocol draft 06; the `<commit of …>` places in OD-P3-121, OD-P3-124 and OD-P3-125 of
rows draft 10) and the Owner's stricter command list of 21:04 (quoted in the S32-a report).

## SHA-256 checks (`shasum -a 256 -c` on a list given by `echo`, each file by its full path; all under `~/CREDIT09-local-drafts/`)

| File | SHA-256 (expected = recomputed) | Result |
|---|---|---|
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-11.md` | `375c89406b0c0111a9e75015e84dd8c5302287c76ad33841da5d23e034160bd7` | OK |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-10.md` | `68c8e88c30bcb0cf9eeee7b4573fc6a8667468382d66683b0508c1e6e48d88df` | OK |
| `step32-contract-r5/findings-handling-table-draft-05.md` | `6a8d7dc625633c28332e1e434be2849c974f201e645a824d33599bdd5b31edd5` | OK |
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-10.md` | `9c28f410c64e9fb4ef267684942fb7c2fe575856efc8cec2d7e03d26192c4737` | OK |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-09.md` | `ab569131493985a79382855a625ebcbcfb87743ac5c8881d9cf2fa779f831904` | OK |
| `step32-protocol-v5-r1/protocol-phase-3-v5-draft-06.md` (unchanged) | `110fb77f86976d11d9f1195ad8e2ca63e13dd31f73a71a5ec0abcc12bea88996` | OK |
| `step32-contract-r4/review/pv5-recheck-outside-limit-report.md` | `a4254b20d70088eb78879a07b436de19d2fa5c17d226b2dc2723715c47249ba7` | OK |
| the other 16 files of the prompt's tables (S32-a report) | as listed there | OK |

Repository (read-only), `git log -1 --format=%H --` and `git diff --quiet HEAD --` (exit 0 for each): protocol
`42b080e39ebba114bed1104bac413bcdab994fd9`; journal `382f7d180dea9860ec5c4ef638a19063f200cf90` (equal to the Owner's
fill-in); PHASE 3 plan `884e7dc798d7bafe23ef024a64d115836f8abdb4`; STEP 3.1 contract
`7c79cc530264fd67ba5d4e4490811565eb8606e8`; `docs/17-phase-3-intake.md` `4bd5b9ffa1981e42a181eb81749e24812686bdd5`;
`README.md` `5ef25a0c39bfce5f58743a1458cfac48453f7204`.

## Verdict

**PASS WITH CONDITIONS** — no MATERIAL and no rule-4 finding on PV5. PV5-15 **RESOLVED**: points (a) to (d) are
handled as decision 10 of 20:30 +07 states ("S32a-21 and PV5-15 follow the reviewer's remedy"). PV5-1 to PV5-14 stay
resolved: the protocol text is draft 06, unchanged. OD-P3-125 agrees with items 4 to 7 of the entry of commit
`382f7d1`, with one citation point. New: one OBSERVATION, PV5-16, on the drafts only. Conditions that stay with the
Owner: the status of protocol §27.2 item 2 at OD-P3-122 (PV5-6); the intended blanks filled at commit; protocol version
5 not committed before S32a-18 is closed (decision 13 of the entry of commit `382f7d1`). This verdict lifts no stop:
the stop under OD-P3-107 items (2) and (3) on S32-a (S32a-1, S32a-13, S32a-16, S32a-18 and, from 21:38 +07, S32a-22)
stays with the Owner, and S32a-22 brings item 7 of the entry of commit `382f7d1` into effect for STEP 3.2.

## Check 6 — change list draft 10 → 11, rows draft 09 → 10, and the protocol text

### The protocol text

- Protocol text draft 06 recomputes to `110fb77f…8996`, the value of the prompt and of the re-check outside the limit.
  The change list draft 11 status (line 13) still names `protocol-phase-3-v5-draft-06.md` and says "the protocol text
  is not changed (draft 06)"; rows draft 10 names no other protocol text. The repository protocol file's last commit is
  `42b080e…` and it is clean, as at the previous re-check. **No protocol file in the read list changed.** Whether any
  other protocol draft exists in the folder cannot be shown with the permitted commands (no `ls`); none is named by the
  drafts.

### Change list draft 10 → 11 (`diff -u`, six hunks)

| Hunk | Change | Belongs to |
|---|---|---|
| status (lines 1–12) | draft 11, built from draft 10 (`9c28f410…4737`, equal to the recomputed value) for PV5-15; 20:30 +07 added to the permissions; "the protocol text is not changed (draft 06)" | PV5-15 |
| decisions paragraph (lines 61–69) | the 19:13 decisions cited as "decisions 8 to 10 of the journal entry of commit `ed321741…`" and "recorded in that entry"; a new bullet for the 20:30 decision on PV5-15, "decision 10 of the journal entry drafted in `step32-contract-r5/` (commit `<commit of the out-of-limit re-check entry>`)"; the codes line now names `od-p3-rows-ds1-draft-10.md` | PV5-15 (a), (c); point PV5-16 (c) |
| C12 (lines 287–289) | "the rows OD-P3-116 to OD-P3-125 of `od-p3-rows-ds1-draft-10.md`"; the plan-row draft "lacks OD-P3-123 to OD-P3-125" | PV5-15 (a), (b) |
| line 452 | "OD-P3-119 states the same (`od-p3-rows-ds1-draft-10.md`)" | PV5-15 (a) |
| C29 source (lines 578–579) | "19:13 +07, decision 8 of the journal entry of commit `ed321741…` (PV5-12 …)" | PV5-15 (c) |
| C30 (around line 596 and line 607) | one blank line removed after the quotation; "(2026-10-25 19:13 +07; decision 9 of the journal entry of commit `ed32174`)" | PV5-15 (d), (c); typography point PV5-16 (e) |

### Rows draft 09 → 10 (`diff`, eight changed places)

| Place | Change | Belongs to |
|---|---|---|
| title and status (lines 1, 4–8) | draft 10, built from draft 09 (`ab569131…1904`, equal to the recomputed value); OD-P3-125 added; OD-P3-121 and OD-P3-124 cite the entry of commit `ed32174` by its item numbers; OD-P3-122 names the re-checks outside the limit; codes, placement, commit order and notes cover OD-P3-124 and OD-P3-125 | PV5-15 |
| "Codes" (lines 34–35), "Placement" (line 36), commit order (line 40) | OD-P3-116 to OD-P3-125 | PV5-15 (b) |
| OD-P3-121 (line 54) | its source names `ed321741a351fba7a03ab134b7078eba0d2d5c22` among the entries, with no space before a comma; the 19:13 decisions as "the findings PV5-12 to PV5-14 of re-check 2" | PV5-15 (c), (d) |
| OD-P3-122 (line 55) | "the re-checks outside the limit ordered under OD-P3-107 item (8) (reports `<…>`)" | consistent with the second order (item 6) |
| OD-P3-124 (line 57) | source: "items 3 to 5 of the journal entry of commit `ed321741a351fba7a03ab134b7078eba0d2d5c22`" | PV5-15 (c) |
| OD-P3-125 (line 58) | new row | the second exception (below) |
| notes (lines 69–75) | the 19:13 decisions recorded in the entry of commit `ed321741…`; the 20:30 decisions "in the entry drafted in `step32-contract-r5/`, whose commit fills `<commit of the out-of-limit re-check entry>` in OD-P3-125"; "decision 10 of the entry of commit `ed32174`" for OD-P3-123; "[P] OD-P3-116 to OD-P3-125 are committed together with protocol version 5, before AG-0; protocol version 5 is not committed before S32a-18 is closed (Owner, 2026-10-25 20:30 +07, item G; OD-P3-107 item (6))" | PV5-15 (b), (c); citation point PV5-16 (a) |

The decision cells of OD-P3-121 and OD-P3-124 were not compared cell by cell in this session: the diff display was cut
at 300 characters a line and no further read was allowed after the stop. The rows draft's status (lines 4–8) names only
citation changes for those two rows, and the parts of the lines that were shown are equal.

### PV5-15 against decision 10 (the reviewer's remedy, PV5 report of the re-check outside the limit, lines 104–123 and 178–179)

| Point | Remedy | Draft 11 / draft 10 | Result |
|---|---|---|---|
| (a) | the change list names rows draft 08 where the current draft applies (lines 61, 280, 444 of draft 10) | lines 69, 288 and 452 name `od-p3-rows-ds1-draft-10.md`; `grep -n` finds no other `rows-ds1-draft-0…` reference outside the history paragraphs | handled |
| (b) | OD-P3-124 in the commit plan of the drafts: C12, "Codes", "Placement" | C12 lines 287–289 (OD-P3-116 to OD-P3-125); rows lines 34–36 and 40; note line 74 | handled, with OD-P3-125 added |
| (c) | the 19:13 decisions cited by the committed record, "items 3 to 5" and "decisions 8 to 10" | change list lines 61–62, 578–579, 607; rows OD-P3-121 source, OD-P3-124 source ("items 3 to 5 of the journal entry of commit `ed321741…`"), notes lines 69–73 | handled for the 19:13 decisions; the 20:30 decisions are cited once by the message's letter (PV5-16 (a)) |
| (d) | the OD-P3-121 comma; the extra blank line after the C30 quotation | OD-P3-121 line 54; change list hunk at old line 585 removes one blank line | handled |

**PV5-15 — OBSERVATION — RESOLVED.**

### OD-P3-125 against items 4 to 7 of the entry of commit `382f7d1` (journal lines 3586–3598)

| Item | Entry | OD-P3-125 (rows draft 10 line 58) | Result |
|---|---|---|---|
| 4, reason | "S32a-18 is the remaining part of the same remedy, the mask. Its root cause is a mask built as a deny-list; the new design of item 8 removes that class of defect." | "Reason: S32a-18 is the remaining part of the same remedy, the mask; its root cause is a mask built as a deny-list, and the new design removes that class of defect." | consistent |
| 5, exception | a fifth candidate, r5, "only to remedy S32a-18, S32a-19, S32a-20 and S32a-21"; "the second and last exception to OD-P3-114 item (1)"; "takes the place of the words 'only this once' of OD-P3-124" | the same, with "OD-P3-114 and OD-P3-124 are not edited" | consistent |
| 6, re-check | one more re-check outside the limit in a fresh session; scope S32a-18 to S32a-21 and the conclusion for S32a-1 and S32a-13, the diff r4 → r5, "the code of the scripts of item 11 and their self-test files", the diff of the PV5 drafts if any; held only after the entry is committed; lifts no stop and closes no finding | the same, with "read and not run" (item 12) | consistent |
| 7, stop rule | a new MATERIAL finding in the protection of outputs stops STEP 3.2, no sixth candidate, the Owner chooses between (i) M-B and (ii) moving the sensitive constants out of `src/` at a separate maintenance checkpoint | the same | consistent |
| — | — | the row also states item 11 (the three scripts and the synthetic self-test written before the re-check, run only on the synthetic files; the Owner reruns the self-test at AG-0), while its source cites "items 4 to 7" | citation point PV5-16 (b) |

The row closes with "This row lifts no stop under OD-P3-107 item (2) or (3), closes or resolves no finding and grants
no permission", as items 6 and 13 require. Its source keeps the intended blank `<commit of the out-of-limit re-check
entry>`; that entry is now committed as `382f7d180dea9860ec5c4ef638a19063f200cf90`.

### Earlier findings

| ID | Class | Result | Evidence |
|---|---|---|---|
| PV5-15 | OBSERVATION | RESOLVED | the PV5-15 table above |
| PV5-12 to PV5-14 | NON-MATERIAL, OBSERVATION | stay RESOLVED | the protocol text is unchanged; the change list hunks only re-cite their sources |
| PV5-1 to PV5-11 | as before | stay RESOLVED | protocol text draft 06 unchanged; PV5-6: its status stays the Owner's, with OD-P3-122 |

## New findings

### PV5-16 — OBSERVATION — citations and blanks in rows draft 10 and change list draft 11

- (a) Rows draft 10 note line 75 cites "(Owner, 2026-10-25 20:30 +07, item G; OD-P3-107 item (6))", the letter of the
  Owner's message; the committed record numbers it decision 13 of the entry of commit `382f7d1` (journal line 3632).
  The same kind as PV5-15 (c).
- (b) OD-P3-125 (line 58) states item 11 of that entry (the scripts written before the re-check) and the "read and not
  run" of item 12, but its source cites only "items 4 to 7"; "items 4 to 7, 11 and 12" would keep the source complete.
- (c) Change list draft 11 lines 66–68 cite "decision 10 of the journal entry drafted in `step32-contract-r5/` (commit
  `<commit of the out-of-limit re-check entry>`)". This blank is not among those the Owner listed at 21:04 (protocol
  draft 06 line 9; OD-P3-121, OD-P3-124 and OD-P3-125 of rows draft 10), though it is of the same kind; the entry is now
  committed as `382f7d1`, so "drafted in" can become "of commit". The rows note lines 70–71 hold the same blank, which
  belongs to OD-P3-125 and is listed.
- (d) Information: the Owner's message of 21:04 names `<commit of …>` blanks in OD-P3-121 and OD-P3-124; in rows draft
  10 both rows already cite `ed321741a351fba7a03ab134b7078eba0d2d5c22` and hold no such blank (`grep -n` finds
  `<commit of` only on lines 58 and 71).
- (e) Typography: change list draft 11 line 607 (the C30 "Draft 10 (PV5-13)" paragraph) is 162 characters long,
  against a wrap of about 120 in the rest of the file (the kind PV5-11 (e) dealt with).
- Drafts only; no effect on the protocol text.

## Checks without finding

1. **No relaxation.** Every hunk of both drafts is a citation, a reference, a range of row numbers, the new row
   OD-P3-125 or a blank line; no BLOCKED clause, gate, threshold, Holdout, leakage or stop control is touched.
2. **Base hashes.** Change list draft 11 names draft 10 by `9c28f410…4737` and rows draft 10 names draft 09 by
   `ab569131…1904`; both equal the recomputed values.
3. **Commit order.** Rows note line 74 ("OD-P3-116 to OD-P3-125 are committed together with protocol version 5,
   before AG-0; protocol version 5 is not committed before S32a-18 is closed") agrees with decision 13 of the entry of
   commit `382f7d1` and with contract r5 §B item 2 and U-1 (S32-a report, check 4).
4. **Findings table draft 05 (checked, not relied on).** Its PV5-15 row (line 34) matches the locations above.

## Stop (OD-P3-107 item (3))

At 21:32:28 +07, on the S32-a side, I recognised S32a-22 (S32-a report) as a finding about data protection and the
Holdout size, stopped all reads and reported it to the Owner in chat. The PV5 checks of this report had all been made
before the stop. At 21:38 +07 the Owner applied the stop under item (3) to S32a-22, with the same scope as S32a-1,
S32a-13, S32a-16 and S32a-18, and chose option A: continue in this session with no further read; create the folder
`step32-contract-r5/review`, write the two reports in English and paste them in full.

## Method, reads, commands and deviations

- Read for this subject: the prompt; `diff -u` of change list draft 10 → 11 (lines cut at 600 characters) and `diff`
  of rows draft 09 → 10 (lines cut at 300 characters); rows draft 10 lines 50–82; `grep -n` of both drafts for stale
  references, blanks and message-lettered citations; the length of change list line 607 (`sed -n` and `wc -c`); the
  PV5 report of the re-check outside the limit; the journal entries of commits `ed32174` (lines 3475–3560) and
  `382f7d1` (lines 3562–3659); the findings table draft 05.
- Not read: change list draft 11 and rows draft 10 outside the parts named; the protocol text draft 06 (hash only);
  every path the prompt forbids (S32-a report, "Method").
- Commands and deviations: as in the S32-a report (same session); the Owner acknowledged the deviations at 21:38 +07,
  item (3).
- No file changed except this report and the S32-a report, in the new folder
  `~/CREDIT09-local-drafts/step32-contract-r5/review/`. Their SHA-256 values were not computed (no further read
  allowed); neither is mirrored to the backup repository by me.

## Open questions for the Owner

- PV5-6: the status of §27.2 item 2 at OD-P3-122 (the text proposes APPROVED).
- PV5-16: (a) to (c) before the drafts are committed; (d) and (e) for information and typography.
- Version 5 is not blocked by a PV5 finding; by decision 13 it is not committed before S32a-18 is closed, and S32a-22
  now keeps STEP 3.2 stopped under item 7 of the entry of commit `382f7d1`. Whether version 5 is approved and committed
  apart from STEP 3.2 is the Owner's decision.
