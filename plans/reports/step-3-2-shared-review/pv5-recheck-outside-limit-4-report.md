# PV5 — re-check outside the limit (OD-P3-107 item (8)) of candidate r7: change list draft 13 and rows draft 12 against their previous drafts

**Session clock (`date`, +07, 26/10/2026):** prompt SHA-256 checked at the start, before 00:51; file checks from
00:51:05; PV5 reads and checks until 01:22:13; this report written from 01:22. No stop under OD-P3-107 item (3) was
needed (S32-a report, "Item (3)").
**Reviewer:** a fresh session that wrote none of the reviewed files and ran none of the earlier reviews or re-checks.
**Subject and order:** PV5 under OD-P3-107 item (1) and OD-P3-115. This is the re-check outside the limit ordered under
item (8) (journal entry of commit `2af759d6a8c01b5fd92e0f5c12d15ea271b3c01c`, item 7; OD-P3-127). For this subject it
covers only the diff of the PV5 drafts: change list draft 12 → 13 and rows draft 11 → 12. The protocol text is draft
06, unchanged. Unchanged text is checked only where it bears on a MATERIAL or rule-4 issue. Findings `PV5-n`; S32-a has
its own report and IDs. Nothing here is decided, closed or downgraded by the reviewer.
**Prompt:** `~/CREDIT09-local-drafts/step32-contract-r7/recheck-outside-limit-4-prompt-draft-03.md`, SHA-256
`00979ec7dfca3ac3a506bc5d0edff03567122188bfc86ed4b5bf4fefa67d93ac`, equal to the Owner's value of 00:49 +07, with the
fill-in `<third out-of-limit entry commit>` = `2af759d6a8c01b5fd92e0f5c12d15ea271b3c01c` and the Owner's command table
of 00:49 (quoted in the S32-a report).

## SHA-256 checks (`shasum -a 256 -c` on a list given by `echo`, each file by its full path; all under `~/CREDIT09-local-drafts/`)

| File | SHA-256 (expected = recomputed) | Result |
|---|---|---|
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-13.md` | `1d8bf9e36b4b2bb43b91397536a63875b3df3d5ec40d35dff00fcb5bd67fe2fd` | OK |
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-12-to-13-final.diff` | `a4d71940d2400a3572bf08a9fa669bada750dd239ad286e3078a3de6ea11fa9b` | OK |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-12.md` | `7c5304414f72dfa8f28b6186af5af83ff5ff525343bf6e5c84e49643ec93123a` | OK |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-11-to-12.diff` | `daeb744f38cf9539d38c71670daf9d36a4a46fe239cbd0bcdef88d0683ad1579` | OK |
| `step32-contract-r7/findings-handling-table-draft-07-rev3.md` | `df275082bc014fd7269934a80730aafe03338d8894c428b85c34a4bdf696ac53` | OK |
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-12.md` | `0563d48e9597603cfa599277d5bcbc91c595cd8c88e1f3ad20d0209843d31fbe` | OK |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-11.md` | `b946b4cdb8d6e4bb26a7ae41c338d06e2c40c86a2438c813232bdb678e80a71e` | OK |
| `step32-protocol-v5-r1/protocol-phase-3-v5-draft-06.md` (unchanged) | `110fb77f86976d11d9f1195ad8e2ca63e13dd31f73a71a5ec0abcc12bea88996` | OK |
| `step32-contract-r6/review/pv5-recheck-outside-limit-3-report.md` | `4101f74c01315da5095643605ec8641d7039956ec0396b596d881f8e52293cbc` | OK |
| the other 30 files of the prompt's tables | as listed in the S32-a report | OK |

Repository (read-only), `git log -1 --format=%H --` and `git diff --quiet HEAD --` (exit 0 for each), one file per
command:

- protocol `42b080e39ebba114bed1104bac413bcdab994fd9`;
- journal `2af759d6a8c01b5fd92e0f5c12d15ea271b3c01c` (equal to the Owner's fill-in);
- PHASE 3 plan `884e7dc798d7bafe23ef024a64d115836f8abdb4`;
- STEP 3.1 contract `7c79cc530264fd67ba5d4e4490811565eb8606e8`;
- `docs/17-phase-3-intake.md` `4bd5b9ffa1981e42a181eb81749e24812686bdd5`;
- `README.md` `5ef25a0c39bfce5f58743a1458cfac48453f7204` (checked only).

Diffs: both provided diffs are in plain `diff` form. `diff` of the drafts, recomputed, equals each of them (`diff` of
the two outputs, exit 0 for each).

## Verdict

**PASS WITH CONDITIONS — no MATERIAL and no rule-4 finding on PV5.**

- **PV5-17 — RESOLVED.** Points (a) and (b) are handled as item 12 of the entry of commit `2af759d` states ("the
  reviewer's remedies"); (c) was information only.
- **PV5-1 to PV5-16 stay resolved:** the protocol text is draft 06, unchanged.
- **OD-P3-126.** Filling the source of OD-P3-126 with commit `5eb2f00` is not a change of the row's decision: the ID,
  decision and last cells are byte-identical.
- **OD-P3-127** agrees with items 4 to 8 and 15 of the entry of `2af759d`, and with items 9 to 14 as decided at 23:31
  +07. It does not state the supplement of 23:54 +07 or the decisions of 2026-10-26 00:13 +07 (items 9 and 13), and it
  names `step32-contract-r7/tools/` where item 14 places the reviewed tools in `tools-rev3/`.
- **New:** one NON-MATERIAL finding, **PV5-18** (that OD-P3-127 point), and one OBSERVATION, **PV5-19**.
- **Conditions that stay with the Owner:**
  - the status of protocol §27.2 item 2 at OD-P3-122 (PV5-6);
  - the blanks filled at commit;
  - protocol version 5 not committed before S32a-18 and S32a-28 are closed (decision 13 of the entry of commit
    `382f7d1`; item 15 of the entries of commits `5eb2f00` and `2af759d`; S32a-22 was closed at 23:31 +07);
  - the reading or remedy of PV5-18.
- **This verdict lifts no stop.** The stop under OD-P3-107 items (2) and (3) on S32-a (S32a-1, S32a-13, S32a-16,
  S32a-18, S32a-22 and S32a-28) stays with the Owner.

## Check 7 — change list draft 12 → 13, rows draft 11 → 12, and the protocol text

### The protocol text

- Protocol text draft 06 recomputes to `110fb77f…8996`, the value of the prompt and of every earlier re-check outside
  the limit.
- Change list draft 13 says at line 10 that "the protocol text is not changed (draft 06)". It names drafts 04, 05 and 06
  only in its history.
- Rows draft 12 names no protocol text file.
- The repository protocol file's last commit is `42b080e…` and it is clean.
- **No protocol file in the read list changed.** Whether another protocol draft exists in the folder cannot be shown
  with the permitted commands (no `ls`); none is named by the drafts.

### Change list draft 12 → 13 (`diff`, ten hunks)

| Place (draft 12 → 13) | Change | Belongs to |
|---|---|---|
| line 1 | draft 13 | — |
| lines 4–6 → 4–12 (status) | 23:31 +07 added to the permissions; draft 13 built from draft 12 (`0563d48e…1fbe`, equal to the recomputed value) for PV5-17 of the re-check of r6 (report `4101f74c…293cbc`, equal); "(PV5-17 (a))"; "the status of draft 12 named C13 for the reference to the rows draft that is in C22, corrected below (PV5-17 (b))"; the rows of rows draft 12, OD-P3-127 included, "in C12, C22 and the codes line"; the protocol text not changed | PV5-17; OD-P3-127 |
| lines 9–12 → 15–17 | the draft-12 history now reads "in C12, C22 (named C13 in draft 12) and the codes line"; the only word change, by a word-level comparison (`tr` on both sides; the rest rewrapped) | PV5-17 (b) |
| lines 15–17 → 20–21; 25–28 → 29–32; 33–36 → 37–40 | rewraps of the status history and the labels paragraph: the same words, by a word-level comparison (exit 0 for each). Draft 12 lines 25 and 34 were 15 and 25 characters beyond column 120 | formatting (PV5-19 (b)) |
| lines 76–78 → 80–85 (decisions and codes) | the 21:54 bullet now cites "item 13 of the journal entry of commit `5eb2f00484c010b5a630f648c96a6ab0aab06580`"; a new bullet for the 23:31 decision on PV5-17, citing "item 12 of the journal entry drafted in `step32-contract-r7/` (commit `<third out-of-limit entry commit>`)"; the codes line names `od-p3-rows-ds1-draft-12.md` | PV5-17 (a); PV5-19 (a) |
| lines 296–297 → 303–304 and 299 → 306 (C12, heading line 301) | "the rows OD-P3-116 to OD-P3-127 of `od-p3-rows-ds1-draft-12.md`"; the plan-row draft "lacks OD-P3-123 to OD-P3-127" | OD-P3-127 |
| line 461 → 468 (C22, heading line 456; C23 at line 472) | "OD-P3-119 states the same (`od-p3-rows-ds1-draft-12.md`)" | reference |

### Rows draft 11 → 12 (`diff`, eight hunks)

| Place (draft 11 → 12) | Change | Belongs to |
|---|---|---|
| title; status line 4 → lines 4–8 | draft 12; 23:31 +07 added; built from draft 11 (`b946b4cd…e71e`, equal to the recomputed value); OD-P3-127 added; the source of OD-P3-126 filled, "the decision text of OD-P3-126 is not changed"; the notes cite the decisions of 21:54 by the committed entry (PV5-17 (a)); codes, placement, commit order and notes cover OD-P3-127 | PV5-17 (a); OD-P3-127 |
| "Codes" 38 → 42, "Placement" 40 → 44, commit order 44 → 48 | OD-P3-116 to OD-P3-127 | OD-P3-127 |
| OD-P3-126, line 63 → 67 | source: `<second out-of-limit entry commit>` → `5eb2f00484c010b5a630f648c96a6ab0aab06580` | filling; see below |
| OD-P3-127, new line 68 | new row | OD-P3-127 (below; PV5-18) |
| notes, lines 76–77 → 81–83 | the 21:54 decisions "are recorded in the entry of commit `5eb2f00…`"; the 23:31 decisions "in the entry drafted in `step32-contract-r7/`, whose commit fills `<third out-of-limit entry commit>` in OD-P3-127" | PV5-17 (a); PV5-19 (a) |
| notes, lines 80–83 → 86–89 | version 5 not committed before S32a-18, S32a-22 or S32a-28 is closed (decision 13 of `382f7d1`; item 15 of `5eb2f00`; item 15 of the third entry); OD-P3-107 item (6) | item 15 of `2af759d` |

### PV5-17 against item 12 of the entry of commit `2af759d` (journal lines 3837–3841; PV5 report of the re-check of r6, lines 121–132)

| Point | Remedy | Draft 13 / draft 12 | Result |
|---|---|---|---|
| (a) | the 21:54 decisions cited "of commit" `5eb2f00`, not "drafted in" | change list lines 79–81; rows lines 81–82; rows status lines 7–8 | handled (the same form recurs for the third entry: PV5-19 (a)) |
| (b) | the place of the reference to the rows draft | the reference (line 468) lies in C22 (lines 456–471), not C13 (line 308); corrected in the status of draft 13 (lines 8–9) and in the history of draft 12 (line 15) | handled |
| (c) | information only | the lettered citations "(04:24 +07, item C)" are unchanged text; not changed, as the Owner decided (findings table line 61) | handled |

**PV5-17 — OBSERVATION — RESOLVED.**

### The source of OD-P3-126: a change of the row's decision?

The comparison is `diff` of `cut -d'|' -f2-3` and of `cut -d'|' -f5-` of rows draft 11 line 63 and rows draft 12
line 67, exit 0 for both:

- The ID cell, the decision cell and the last cell are byte-identical.
- Only the source cell changed: "items 4 to 14 of the journal entry of commit `<second out-of-limit entry commit>`"
  became "… of commit `5eb2f00484c010b5a630f648c96a6ab0aab06580`", the commit that holds that entry (journal lines
  3661–3763, items 4 to 14 as cited).
- The status of rows draft 12 says so (lines 6–7). The same was done for OD-P3-125 in draft 11.

**Not a change of the row's decision:** an intended blank filled with the value it stood for.

### OD-P3-127 against items 4 to 15 of the entry of commit `2af759d` (journal lines 3794–3865; rows draft 12 line 68)

| Item | Entry | OD-P3-127 | Result |
|---|---|---|---|
| 4, reading of item 8 | the non-decimal rule not withdrawn; "non-decimal" in r6 §F.2 item 3 a wrong statement | "the rule for integers in hexadecimal, octal or binary notation, which decision 6 … and item 8 … set and item 8 of the entry of commit `5eb2f00` did not withdraw; the word "non-decimal" … was a wrong statement" | consistent |
| 5, replacement | item 7 of `5eb2f00` and the part of OD-P3-126 replaced; reason; not option (ii) this round; OD-P3-114, -124, -125, -126 not edited | the same, with the reason quoted | consistent |
| 6, candidate r7 | only within items 9 to 13 | "only within the content of that decision": the prefixed-integer rule (S32a-28); warnings (S32a-27); NFKD, encoding, self-test (S32a-29 (f)); the other points of S32a-29 and PV5-17; the residual risks | consistent with items 9 to 13 as decided at 23:31; the supplement of 23:54 and the decisions of 00:13 are not stated (PV5-18) |
| 7, re-check | fresh session; scope; only after the entry is committed; lifts no stop | the same, with "read and not run" | consistent |
| 8, stop rule | a MATERIAL finding → the Owner decides then | "If that re-check still finds a MATERIAL finding, the Owner decides then" | consistent |
| 9 to 13 | 23:31 content, the supplement of 23:54 (NFKC; hexadecimal floating form; the self-test cases) and the decisions of 00:13 (Nd written as ASCII; the comparison with Python's readers; the adjacent-token rule as an Owner decision; two more accepted residuals) | 23:31 content only, "the prefixed-integer rule"; source cell "Owner decision of 2026-10-25 (23:31 +07)" | partly (PV5-18) |
| 14, drafts and tools | after 23:54 and 00:13, new files; the reviewed tools in `tools-rev3/`; `tools/` and `tools-rev2/` superseded; the permissions of item 11 of `382f7d1` apply to `tools-rev3/` | "writes the tools … in `step32-contract-r7/tools/`" | partly (PV5-18) |
| 15, protocol version 5 | not committed until S32a-28 is closed | rows notes lines 86–89 | consistent |
| — | — | "This row lifts no stop under OD-P3-107 item (2) or (3), closes or resolves no finding and grants no permission"; source "items 4 to 15 of the journal entry of commit `<third out-of-limit entry commit>`" (an intended blank) | consistent |

### Earlier findings

| ID | Class | Result | Evidence |
|---|---|---|---|
| PV5-17 | OBSERVATION | RESOLVED | the PV5-17 table above |
| PV5-16 | OBSERVATION | stays RESOLVED | the drafts keep its remedies |
| PV5-1 to PV5-15 | as before | stay RESOLVED | protocol text draft 06 unchanged; PV5-6: its status stays the Owner's, with OD-P3-122 |

## New findings

### PV5-18 — NON-MATERIAL — OD-P3-127 states candidate r7 as decided at 23:31 +07, without the supplement of 23:54 +07 and the decisions of 00:13 +07, and names the superseded tool folder

- **Check:** 7.
- **Location:** rows draft 12:
  - line 68, the OD-P3-127 decision cell: "only within the content of that decision: the prefixed-integer rule kept in
    the inner mask (S32a-28); …", and "the implementer writes the tools of candidate r7 and their synthetic self-test
    in `step32-contract-r7/tools/`";
  - line 68, the source cell: "Owner decision of 2026-10-25 (23:31 +07), items 4 to 15 …";
  - status lines 3–8: the permissions end at 23:31 +07.
- **Location, change list:** draft 13 status line 4 (the same).
- **Evidence:**
  - Item 9 of the committed entry (journal lines 3817–3830) adds, at 23:54 +07, the NFKC step and the hexadecimal
    floating form. At 00:13 +07 it adds the Nd to ASCII step, the comparison with `int(s, 0)` and `float.fromhex(s)`,
    and the adjacent-token rule as an Owner decision.
  - Item 13 (lines 3843–3849) adds, at 23:54 and 00:13, the escapes and notations, over-masking, NFKC identifiers and
    group separators and magnitude words.
  - Item 14 (lines 3854–3864) places revision 2 in `tools-rev2/` and revision 3 in `tools-rev3/`, the first versions
    superseded. The permissions of item 11 of `382f7d1` apply to `tools-rev3/`.
  - Contract r7 revision 3 status lines 4–8 cite OD-P3-127 "as the Owner supplemented … at 23:54 … and decided further
    … at 00:13", and U-8 (line 555) names `tools-rev3/`.
  - The findings table (line 105), a draft and not a record, says: "OD-P3-127, rows draft 12 and change list draft 13
    are not changed (Owner, 00:13 +07, item E)". Item 14 of the committed entry lists the files rewritten after 00:13
    without them, which agrees.
- **Effect:** once committed, the register row would describe the allowed content of r7 and its tool folder as at
  23:31.
  - The floating form, the NFKC and Nd steps, the adjacent-token rule and the residual risks added at 00:13 stand only
    in its source, not in its text.
  - It names the superseded first folder.
  - A reader who checks candidate r7 revision 3 against OD-P3-127 alone could read those parts as beyond the row, or
    take `tools/` as the folder of the tools approved at AG-0.
- **Why NON-MATERIAL and not rule-4:**
  - The source cell names items 4 to 15 of the committed entry, which hold the full decisions. The omission narrows
    and never widens.
  - No control, gate or stop is touched.
  - Which tools run and are approved is fixed by the contract (U-8, §E, §F.2), not by the row.
  - It affects interpretation, the case of OD-P3-107 item (7) ("the Owner's reading where it affects
    interpretation").
  - The Owner may raise the classification.
- **The Owner's decision of 00:13 (item E, as the findings table quotes it) is not reversed by this finding.**
  - (1) Original decision: OD-P3-127, rows draft 12 and change list draft 13 are not changed in revision 3.
  - (2) Concern: the row's text and the committed record differ for items 9, 13 and 14.
  - (3) Trade-off: no new draft and no further re-check of the rows, against a register row whose text is narrower
    than its source.
  - (4) Options:
    - (i) Record the Owner's reading under item (7): OD-P3-127 covers the supplement of 23:54 and the decisions of
      00:13 through its source (items 9, 13 and 14 included), and the tools of r7 are those of `tools-rev3/`; no text
      change.
    - (ii) At the text approval that the row still needs, write "the prefixed-number rule" (hexadecimal integer or
      floating, octal or binary, found on the NFKC text with Nd digits written as ASCII digits); "as supplemented at
      23:54 +07 and decided further on 2026-10-26 at 00:13 +07" in the decision and source cells; and "`tools-rev3/`
      (with `tools/` and `tools-rev2/` kept and superseded)". This is a rows draft 13.
    - (iii) Leave it, with the reading risk at AG-0.

### PV5-19 — OBSERVATION — "drafted in" for the third entry, and rewraps not named in the status

- (a) Change list draft 13 lines 82–84 ("item 12 of the journal entry drafted in `step32-contract-r7/` (commit
  `<third out-of-limit entry commit>`)") and rows draft 12 lines 82–83 ("recorded in the entry drafted in
  `step32-contract-r7/`, whose commit fills …") keep "drafted in". The entry is now committed as `2af759d`, and PV5-17
  (a) changed the same form to "of commit" for the second entry. When the blanks are filled, "of commit `2af759d…`"
  would follow PV5-17 (a).
- (b) The rewraps of change list draft 12 lines 15–17, 25–28 and 33–36 hold the same words; they fix two lines beyond
  column 120. The status of draft 13 does not name them. Formatting only.
- Drafts only; no effect on the protocol text.

## Checks without finding

1. **No relaxation.** Every changed place of both drafts is a citation, a reference, a range of row numbers, the new row
   OD-P3-127 or a rewrap. No BLOCKED clause, gate, threshold, Holdout, leakage or stop control is touched.
2. **Base hashes.** Change list draft 13 names draft 12 by `0563d48e…1fbe`; rows draft 12 names draft 11 by
   `b946b4cd…e71e`; the change list names the PV5 report of the re-check of r6 by `4101f74c…293cbc`. All equal the
   recomputed values.
3. **Commit order.** Rows notes lines 86–89 agree with decision 13 of `382f7d1`, item 15 of `5eb2f00`, item 15 of
   `2af759d`, and contract r7 revision 3 §B item 2 (lines 183–185) and U-1 (line 548).
4. **Citations.** The new bullet cites "item 12" for PV5-17; item 12 of the committed entry is "S32a-29 (a) to (e) and
   (g) to (m), and PV5-17" (journal line 3837).
5. **Blanks.** `<third out-of-limit entry commit>` stands in rows draft 12 lines 68, 83 and 89 and in change list draft
   13 line 84, the places the findings table lists (line 109). No `<second out-of-limit entry commit>` or `<commit of`
   remains in either draft.
6. **Findings table draft 07 revision 3** (checked, not relied on): its PV5-17 row (line 61) matches the locations
   above. Its line 105 is quoted under PV5-18.

## Method, reads, commands and deviations

- **Read for this subject:**
  - the prompt;
  - the `diff` of change list draft 12 → 13 and of rows draft 11 → 12 in full, each also recomputed and compared;
  - change list draft 13 lines 74–86 and 466–469, its headings of C12, C13, C21, C22 and C23 (`grep -n`), and its
    lines with "drafted in", protocol draft names and "not changed (draft";
  - rows draft 12 lines 1–12 and 70–90, its lines with "drafted in" and tool folders, and the cell comparison of
    OD-P3-126;
  - a word-level comparison of four change-list hunks (`sed -n`, `tr`, `diff`) and the width of draft 12 lines 12, 25
    and 34 (`cut -c121-`, `wc -c`);
  - the PV5 report of the re-check of r6; the journal entries of commits `5eb2f00` and `2af759d`; the findings table.
- **Not read:** change list draft 13 and rows draft 12 outside the parts named; the protocol text draft 06 (hash only);
  every path the prompt forbids (S32-a report, "Method").
- **Commands and deviations:** as in the S32-a report (same session).
- **Files changed:** none except this report and the S32-a report, in the new folder
  `~/CREDIT09-local-drafts/step32-contract-r7/review/`. Neither is mirrored to the backup repository by me.

## Open questions for the Owner

- PV5-6: the status of §27.2 item 2 at OD-P3-122 (the text proposes APPROVED).
- PV5-18: option (i), (ii) or (iii), and its record under item (7).
- PV5-19: (a) at the filling of the blanks; (b) for information.
- Version 5 is not blocked by a PV5 finding. By decision 13 of `382f7d1` and item 15 of `5eb2f00` and of `2af759d`, it
  is not committed before S32a-18 and S32a-28 are closed (both reported RESOLVED in the S32-a report; closing them is
  the Owner's).
