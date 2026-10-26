# PV5 — targeted re-check 2 report (protocol version 5, draft 05)

**Session clock (`date`, +07, 25/10/2026):** prompt SHA-256 checked at 04:58; review reads stopped at 05:08 on finding
S32a-16 (S32-a report; OD-P3-107 item (3)); the Owner's decision of 05:15 (option A) allowed the read-only review to
continue, and it resumed on that message (no `date` reading at the resumption); this report written from 19:00 +07 by
the session clock. The gap between 05:15 and 19:00 is the session clock's reading; I do not know its cause.
**Reviewer:** a fresh session that wrote none of the reviewed files and ran neither the initial review nor re-check 1.
Subject PV5 under OD-P3-107 item (1) and OD-P3-115; targeted re-check 2, the last ordinary round of this subject (only
the changes since draft 04, and unchanged text where it bears on them). Findings `PV5-n`; S32-a has its own report and
IDs. Nothing here is decided, closed or downgraded by the reviewer.
**Prompt:** `~/CREDIT09-local-drafts/step32-contract-r3/recheck-2-prompt-draft-01.md`, SHA-256
`a2049e6cbaa85aa70f9a16a0257d8cc84e3e7628d56b18b2c93f03e56b14849b`, equal to the value the Owner gave at 04:56 +07.
The Owner's message of 04:56 filled `<re-check 1 entry commit>` = `1a03053247fb8f4bc8a503b87ca265ac47496d63`, allowed
the note of commit `1f12c9889e48e5eb7c8df8db0770a0be50decd49` to be read, and stated that two blanks are intended (the
date in line 9 of protocol draft 05; `<commit of the re-check 1 entry>` in OD-P3-121 of rows draft 08). The Owner's
permission list of the same session repeats the prompt's allowed commands and adds `mkdir` of this folder.

## SHA-256 checks (`shasum -a 256 -c`, each file by its full path; all under `~/CREDIT09-local-drafts/`)

| File | SHA-256 (expected = recomputed) | Result |
|---|---|---|
| `step32-protocol-v5-r1/protocol-phase-3-v5-draft-05.md` | `4ee83d44f0d3d83f0617e71d6bfd9dcc8f1f28107cade2d08ddf393550e57cb4` | OK |
| `step32-protocol-v5-r1/protocol-v4-to-v5-draft-05-complete.diff` | `1e56ec9433a6d026d8b0a869f334a69eca58d9d0c2a12307f8521b99943e5bc6` | OK |
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-09.md` | `1a3a76523b78e974bbfd2aea6d50ba3bf471de0ed4823d5b56e653175e4249b5` | OK |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-08.md` | `52232eaeb2c5c10b3bc6788a0cb4b015685b54691018c11477aab971d300f647` | OK |
| `step32-contract-r3/execution-contract-candidate-r3.md` | `e238d322c6ae44370c20945920c6177e646a608cc23f3943e845262652e6e003` | OK |
| `step32-contract-r3/execution-plan-candidate-r3.md` | `e1f6480eb9b17fd72d0e4bfbaad97ee6345627681c022ba2e5989305b27d4e4b` | OK |
| `step32-contract-r3/findings-handling-table-draft-03.md` | `0007d0df3f1e0b77102ac798f453ac36a1e3c45da4dce74109704d2332c2c2e4` | OK |
| `step32-contract-r2/ag0-decision-notes-draft-01.md` | `93c34daf6ef134832fe29cc9de24d442405ce072c7769a4e142485babe0c13c0` | OK |
| `step32-contract-r2/review/pv5-recheck-1-report.md` | `965a004ef2b4b25cf8cad851d17c8ea2e0d595fb9e7a2f8ae63f278fac28971d` | OK |
| `step32-contract-r2/review/s32a-recheck-1-report.md` | `0fe70204bbd10c6818b532d7f71a1042f20b50d3de164e721d4498f66c7a8ef0` | OK |
| `step32-contract-r1/review/pv5-initial-review-report.md` | `9b1c08e68eda8a0233dc70cccc3cb79b5abbf5c6fa083e9917d0e9d4d2c6a9f3` | OK |
| `step32-contract-r1/review/s32a-initial-review-report.md` | `3f63aed78163a8d6dd55da81ed509d273585713ccad2a3f6bbbeea73e35cfd97` | OK |
| `step32-contract-r2/execution-contract-candidate-r2.md` | `e10864fee7c4dfc05e591f55911892d5274be2e01d05c6931481d9b7a2ea1032` | OK |
| `step32-contract-r2/execution-plan-candidate-r2.md` | `93d81e87fccae9a2f32d907081c5c2f00aa09de252bf0ae92f23f7e90625403e` | OK |
| `step32-protocol-v5-r1/protocol-phase-3-v5-draft-04.md` | `7b793f6d0f702df1b1bdab5894ca72c7cf31392946eb2f3dbe42eabb827c34dd` | OK |
| `step32-protocol-v5-r1/protocol-v5-amendment-draft-08.md` | `48630c57e2ded01320ef271dc7dae09577244f3a8c1bdca088dc7505f8314d46` | OK |
| `step32-protocol-v5-r1/od-p3-rows-ds1-draft-07.md` | `e0f0d8faccdf0bcd345be1d27183a1234330f708edf0a002dc37bf28ff1d0806` | OK |
| `step32-protocol-v5-r1/protocol-phase-3-v4-copy.md` | `d7fdef97a8d26084ae0fd760481760ecb81e08b14d4c4ace28ef43d8bc0d96e4` | OK |

Repository (read-only): `plans/260925-roadmap-phase-0-10/protocol-phase-3.md` = `d7fdef97…96e4`, equal to the v4 copy;
its last commit `42b080e39ebba114bed1104bac413bcdab994fd9`. Last commits: journal
`1f12c9889e48e5eb7c8df8db0770a0be50decd49`; PHASE 3 plan `884e7dc798d7bafe23ef024a64d115836f8abdb4`; STEP 3.1 contract
and plan `7c79cc530264fd67ba5d4e4490811565eb8606e8`; STEP 2.5 contract `bb2a3bd876852ddc96d6d309433c73f35e21a1ff`;
`docs/17-phase-3-intake.md` `4bd5b9ffa1981e42a181eb81749e24812686bdd5`; the version 1 review report
`428f241c4766a8675bd22cc079e9d7e2af0299a9`; `README.md` `5ef25a0c39bfce5f58743a1458cfac48453f7204`.
`git diff --quiet HEAD --` exit 0 for each of these nine files. The two copies of the re-check 1 journal entry (journal
lines 3268–3358 and 3360–3450) each hash to `bb5b44a88dc3e33c8d0fb7232b5b1e8e1411c6a69b9c5c710d104e4b07354601`, as the
note of commit `1f12c98` (journal lines 3452–3473) states; that the first copy came from commit `1a03053` rests on that
note [not verified: no `git blame` or `git show` is permitted]. "The entry of commit `1a03053`" below means journal lines
3268–3358.

## Verdict

**PASS WITH CONDITIONS** — no MATERIAL and no rule-4 finding on PV5. PV5-1 to PV5-11 resolved (PV5-6: text in place,
its status the Owner's decision with OD-P3-122; PV5-10: resolved, with the accuracy point PV5-12 on its new text). New:
one NON-MATERIAL finding (PV5-12) and two OBSERVATIONS (PV5-13, PV5-14). PV5-12 is recorded under OD-P3-107 item (7)
only by the Owner. This verdict lifts no stop: the stop under OD-P3-107 item (3) on S32a-1, S32a-13 and S32a-16 (S32-a
report) stays with the Owner.

## Re-check of the earlier findings (check 1)

| ID | Class | Result | Location and evidence |
|---|---|---|---|
| PV5-1 | NON-MATERIAL | stays RESOLVED | Draft 05 line 9: "version 5 on `<date the text is final>`" (the intended blank). No 04→05 hunk touches the header. |
| PV5-2 | NON-MATERIAL | stays RESOLVED | Draft 05 lines 1021–1024 ("such a row is committed before that run"; "such a row is committed after the BLOCKED comparison …"); no 04→05 hunk in §19.10. |
| PV5-3 | NON-MATERIAL | stays RESOLVED | Pointers: line 220 "(§27.2 item 25)"; line 247 "items 26 to 30 are proposals"; line 257 "items 31 to 34 are proposals"; §27.2 items 25 to 34 (lines 1397–1406), kind "proposal", status "pending approval of version 5 (OD-P3-122)". |
| PV5-4 | NON-MATERIAL | stays RESOLVED | The 01:49 decisions are in the entry of commit `9c09198` (journal lines 3147–3154), committed. |
| PV5-5 | NON-MATERIAL | stays RESOLVED | Draft 05 lines 252–254, "in A1 (§21.5) its `source_predictor` is `DAYS_EMPLOYED` and its `kind` is `missing_indicator`"; the paragraph is rewrapped only (check 2). |
| PV5-6 | NON-MATERIAL | stays RESOLVED (text); status the Owner's | Line 1374 (item 2 "APPROVED: … the three cases decided (OD-P3-119)"); UD-66 line 1297 "item 2 conditionally approved, its condition met by OD-P3-119"; OD-P3-119 (rows draft 08 line 45) and OD-P3-122 (line 48, "the status of protocol §27.2 item 2 `<…>`"); change list C22 `[PENDING OWNER]`. Decided with OD-P3-122 just before AG-0 (journal line 3233–3234; entry of commit `1a03053`, line 3322–3323). |
| PV5-7 | NON-MATERIAL | stays RESOLVED | UD-66 line 1297, UD-67 and UD-68 lines 1315–1316, item 13 line 1385, §28 row line 1440. |
| PV5-8 | OBSERVATION | stays RESOLVED | Line 1272–1273, "… as its items A.9 (S2), A.10 (S3) and A.11 (S4)"; unchanged from draft 04. |
| PV5-9 | NON-MATERIAL | RESOLVED | Line 1297: "item 6 approved with a verification gate, the library behaviour NOT VERIFIED until STEP 3.2 (UD-50)", the words of OD-P3-97 (plan line 550) and of the Owner's decision (journal line 3316); change list C23 (lines 438–450) matches (its "New" line hashes equal to line 1297); §28 row line 1440 names PV5-9; §27.2 item 6 (line 1378) keeps "library behaviour NOT VERIFIED (UD-50, STEP 3.2)". |
| PV5-10 | NON-MATERIAL | RESOLVED (accuracy point: PV5-12) | Lines 1332–1337 replace "Until then it is NOT VERIFIED …" with the outcome of the Pha 4 review and its source; change list C29 (lines 534–557); §28 row line 1443. The stale status is gone and a source is named, as the Owner decided (journal line 3317). Two clauses of the new text say more than the cited report shows: PV5-12. |
| PV5-11 | OBSERVATION | RESOLVED | (a) item 34 (line 1406), kind "proposal", pointer line 257, C32 (lines 594–603). (b) §27.2 introduction lines 1367–1369 "(version 4: UD-72, OD-P3-104; version 5: OD-P3-122)", C31 (lines 582–593); the two "Considered, not changed" entries are removed (change-list diff hunk at old line 514). (c) change list line 34 now "commit `c362e75`", line 51 "`od-p3-rows-ds1-draft-08.md`", C12 line 270 rows draft 08; rows draft 08 OD-P3-119, OD-P3-121, OD-P3-123 cite journal commits (reading point: PV5-14). (d) §26 lines 1320–1324 and C30 (lines 558–581): compared with the recorded deviations (reading point: PV5-13). (e) C33: three paragraphs rewrapped, words unchanged (check 2). |

## New findings

### PV5-12 — NON-MATERIAL — §27.1 says more than its cited source for N-07 (i) and for the §16 item 2 entry
- Check: 1 and 4 (text new in draft 05, change C29). Not rule-4 (reason below).
- Location: draft 05 lines 1333–1337 (§27.1, C29); change list C29 lines 540–556; findings-handling table draft 03 line
  33 (self-check of PV5-10).
- Evidence:
  - Draft 05 line 1334: "which version 2 handled: F-01 and N-07 (i) corrected". The review report
    (`plans/reports/code-review-20261019-step-3-0-protocol-v1-report.md`) line 212, addendum 1 §A3: "N-07 (i) … v2
    l.702–705 | PARTIALLY RESOLVED | The label is restored, but it cites UD-12 … see R-04"; line 356, addendum 2 §B3:
    "R-04 | … | RESOLVED | Label `[UNVERIFIED: the exact scheme is in the full text; UD-73]`; methodology note §4 row (d)
    … identical except the added code" (version 3). OD-P3-98 (plan line 562) says "N-07 (i) … corrected in version 2";
    the report shows it was completed only in version 3 (R-04; OD-P3-102, plan line 566).
  - Draft 05 lines 1335–1337: "its first re-check covered the entries added in version 2 (… §5 and addendum 1 §A5;
    OD-P3-100). An entry added later and not covered there is NOT VERIFIED …". Addendum 1 §A5 line 260, for the
    §16 item 2 label: "NOT CHECKED against the note; against this review's quote of it: DIFFERS (R-04)". The
    current §27.1 row of that entry (draft 05 line 1362, "§16 item 2 (added after version 1) | … restored verbatim,
    with UD-73 added | AG-3 methodology note §4, row (d)") holds version 3 text, compared with the note by addendum 2
    (line 356). So the text attributes to addendum 1 a check that addendum 1 reports as not done, and does not name the
    addendum that did it.
  - What is correct: report line 139, "every row of §27.1 (20) compared …; all transcriptions equal their named source
    except the differences listed (N-07, F-01)", matches "compared every entry … except the differences it lists as
    N-07 and F-01"; addendum 1 §A3 line 205 reports F-01 RESOLVED in version 2; §A5 lines 259 and 261 report the §14
    and §19.5/§19.12 entries VERIFIED AGAINST SOURCE; N-07 (ii) left to the UD-58 registration (OD-P3-98; draft 05 line
    1447–1448).
  - The change list labels this source `[V-secondary]` (line 551: the report "is outside the implementer's read
    list") and adds that addendum 2's coverage "is not stated in the files read" (line 554); the report is in this
    reviewer's read list.
- Why not rule-4: §27.1 records provenance; no gate, control, threshold or result depends on these clauses, and the
  verification status of the §16 item 2 entry is in fact positive (addendum 2), so nothing reads as verified that was
  not; the defect is the cited source and the "corrected" wording.
- Remedy proposed (wording for the Owner's choice): "… which version 2 handled: F-01 corrected, N-07 (i) partly
  corrected and completed in version 3 (R-04), N-07 (ii) left to the registration of the UD-58 analysis (OD-P3-98); the
  first re-check compared the entries added in version 2 (addendum 1 §A5; OD-P3-100), except the §16 item 2 label, which
  the second re-check compared with its source after version 3 (addendum 2, R-04; OD-P3-102). An entry added later and
  not covered there is NOT VERIFIED …"; C29 and the §28 row (line 1443, Basis "OD-P3-98, OD-P3-100, OD-P3-121") adjusted
  to add OD-P3-102. Or the Owner records the reading and a destination under OD-P3-107 item (7).

### PV5-13 — OBSERVATION — §26: the reason given is narrower than the claim, and one parenthesis can be over-read
- Location: draft 05 lines 1320–1324 (C30); change list lines 571–580.
- (a) Line 1320–1321: "No deviation from this protocol has occurred: each version is in force from its commit (PHASE 3
  plan §17), and no fit, tuning or scoring run under it has taken place." The protocol also has rules that apply
  without a fit, for example §22 (draft 05 line 1251; v4 line 1228–1233: "no absolute Development row count, class
  count or WOE bin count" is published). The STEP 3.1 deviations ran while version 4 was in force; the closest to a
  protocol rule is the output-control deviation of about 03:52 on 2026-10-23 (journal lines 2465–2473: a masked read
  "printed, in the implementer's tool output, a module-level constant holding the class counts of `TARGET` …"; "They
  were not copied into any file, record, report or message"; "Classification: output-control deviation during a code
  read; not a data access"). Nothing was published, so §22 was not breached [I]; the change list states this reading
  as an inference ("none is a deviation from a rule of this protocol [I]", line 577–578), while the protocol text states
  the conclusion without it. The Owner may confirm that reading when approving version 5, or the sentence may name it
  (for example "…; the recorded process deviations of STEP 3.1 breached no rule of this protocol, §22 included, as
  nothing was published").
- (b) Line 1322, "(`OD-P3-63`, `OD-P3-77`, `OD-P3-78`; closed by `OD-P3-105` and `OD-P3-106`)": OD-P3-105 closes the C5
  *event* and says "The deviations P3-D1 and P3-D2 stay recorded" (plan line 569); OD-P3-106 closes P3-D3 (line 570);
  OD-P3-63 (line 499) accepts P0-D2 "as a recorded procedural deviation" and is not closed by either row. A wording such
  as "the C5 event closed on conditions by `OD-P3-105`, P3-D3 by `OD-P3-106`" avoids reading all five as closed by those
  rows.

### PV5-14 — OBSERVATION — citation of the journal commits in the rows; a quotation in C32
- (a) The Owner's decision 10 (entry of commit `1a03053`, journal lines 3318–3319): "the `OD-P3-n` rows cite both
  journal commits, `9c09198` and `d8063b6`, and the commit of this entry". Rows draft 08: OD-P3-121 (line 47) cites
  `c362e75`, `9c09198…`, `d8063b6…` and `<commit of the re-check 1 entry>` (the intended blank); OD-P3-119 (line 45)
  cites `9c09198…` and `d8063b6…` but not the entry of commit `1a03053`, although its §27.2 item 2 sentence rests also on
  decision 11 of that entry (line 3322–3323); OD-P3-123 (line 49) cites `9c09198…` only, the one entry that records its
  decision (decision 14, line 3187–3188). The implementer read "cite the entries that record each row's decisions"
  [I]; the Owner may confirm that reading or have OD-P3-119 also cite `1a03053`.
- (b) Change list C32 (line 602) quotes the Owner's chat words in Vietnamese as its source, while the confirmed record
  of that decision is the English journal entry of commit `1a03053` (line 3318, "(a) becomes §27.2 item 34, of kind
  'proposal'"). Citing the journal entry keeps the source a committed record. Draft only; no effect on the protocol text.
- (c) Findings-handling table draft 03 line 33 (PV5-10 self-check) says "entries added in versions 3 and 4 stay NOT
  VERIFIED (not stated in the files read)"; the report's addendum 2 (line 356) does state a check of the version-3 §16
  label (see PV5-12). Self-check only.

## Checks without finding

1. **Diff against the change list (check 2).** A fresh `diff -u` of the v4 copy against draft 05, without its two
   header lines, hashes to `139aeb17d8e667e972f59f22d4a1579a95384094ffb27db4ab77f19850ae932a`, equal to the supplied
   `protocol-v4-to-v5-draft-05-complete.diff` without its two header lines; 12 hunks. Hunk → change: v4 line 5 C21,
   C16, C17; 164 C10b; 206 C1, C2, C3, C20 (i), C33; 242 C4, C5, C32 (the pointer), C33; 993 C8; 1237 C6, C10a, C7, C26;
   1260 C13, C10c, C14, C15, C23, C18; 1288 C24, C30; 1303 C29; 1336 C31, C28, C22, C25, C9, C27, C32; 1372 C19a; 1390
   C19b, C19c. Draft 04 (`7b793f6d…34dd`) is the file whose v4 diff re-check 1 mapped to C1 to C28; draft 04 → 05 has 8
   hunks (lines 217, 245, 1295, 1318, 1328, 1361, 1399, 1432) and maps exactly to C33, C33 with C32, C23, C30, C29, C31,
   C32 and C19b. Each new text equals its "New" text in change list draft 09, by hash of the lines with the `> `
   prefix removed: C23 `cfa56301…`, C29 `5ed15b12…`, C30 `e4267986…`, C31 `db359c6c…`, C19b rows (change list lines
   361–372 = draft 05 lines 1434–1445) `ebd725f8…`; C32 row compared by eye (the change list shows five columns and
   states kind and status, the protocol row has all seven). C33: the three paragraphs (draft 04 lines 217–222, 247–256,
   258–266; draft 05 lines 217–222, 247–255, 257–265) split into words give equal hashes (`feb10398…`, `b95d9a23…`,
   `6c273c62…`), the S4 paragraph after "items 31 to 33" → "items 31 to 34". No other line changes.
2. **Owner decisions (check 3).** C23 = decision 8 (journal line 3316); C29 = decision 9 (line 3317) under 03:41 item 1
   (line 3224–3227); C32 = decision 10 (a); C31 = (b); stale references = (c); C30 = (d); C33 = (e) (lines 3318–3321);
   PV5-6 = decision 11 (line 3322–3323), left to OD-P3-122. Each change cites its decision; each "New" text is flagged
   [P]; the only new implementation-detail proposal of draft 05 is item 34, with its §27.2 row; C29 to C31 and C33 are
   record and status changes without a §27.2 row, as C16 to C18, C23 to C25 and C28 before them. Gaps: PV5-12, PV5-14.
3. **No relaxation (check 4).** The 04→05 changes are rewrapping, the UD-66 wording (now the stricter words of
   OD-P3-97), the §26 and §27.1 record text (§27.1 keeps NOT VERIFIED for entries not covered), the §27.2 introduction,
   item 34 (pending approval) and §28 rows. No BLOCKED clause, gate, threshold or Holdout, leakage or stop control is
   removed or weakened. §26 and §27.1 against their sources: PV5-12, PV5-13.
4. **Rows draft 08.** Draft 07 → 08 changes only the status line, the source cells of OD-P3-119, OD-P3-121 and
   OD-P3-123, the OD-P3-121 decision text and the notes; the decision cells of OD-P3-119 and OD-P3-123 hash equal in both
   drafts (`a36a6a28…`, `e4430722…`). OD-P3-121 (line 47) names the sections that draft 05 changes (header rows, §6.1,
   §6.2, §6.4, §19.10 item 2, §23, §25, §26, §27.1, §27.2 items 1, 2, 5, 6, 8 to 34 and its introduction by section,
   §28) and "no other section changes", which the diff confirms; its blank `<commit of the re-check 1 entry>` is
   intended (Owner, 04:56 +07). OD-P3-122 (line 48) leaves verdict, findings and item 2 status for the Owner.
5. **Findings-handling table draft 03 (checked, not relied on).** Its PV5 line references match draft 05 where I
   checked them (PV5-2 lines 1021–1024; PV5-3 lines 1397–1406; PV5-5 lines 252–254; PV5-8 lines 1272–1273; PV5-9 line
   1297). Point: PV5-14 (c).

## Stop (OD-P3-107 item (3))

At 05:08 +07, on the S32-a side, I recognised S32a-16 (S32-a report) as a finding about data protection and the
Holdout size, stopped all reads and reported it to the Owner in chat; no PV5 check had started. At 05:15 +07 the Owner
applied the stop under item (3) to S32a-16, with the same scope as S32a-1 and S32a-13, and chose option A: continue
re-check 2 in this session, reading only the files of the prompt's list, with no read of `src/` or `tests/`, no test,
no copy and no git command beyond the two permitted forms. Every PV5 check above ran after 05:15 under that decision.

## Method, reads and deviations

- Read (Read tool, `sed -n`, `grep -n` on one named file): the prompt; every file of both tables (draft 05 in the
  changed areas and lines 1290–1450; the change list through its draft 08 → 09 diff and the C-section lines cited
  above; rows draft 08 in full); the PHASE 3 plan rows OD-P3-91, 98, 100, 102, 105, 106, 107, 108, 113, 114, 115
  (lines 544, 562, 564, 566, 569, 570, 583, 584, 594, 600, 601) and the first 900 characters of OD-P3-63, 77, 78 (lines
  499, 530, 531); the journal headings, lines 2463–2489, 2654–2660, 2763–2768, 2784–2790, 2878–2890, 2948–2960,
  3100–3359 and 3452–3474; the version 1 review report lines 97–140, 212, 253–270, 356, 420–431, 573–586 and a
  `grep -n`; `docs/17` lines 86–99; the STEP 2.5 contract line 520 only; `README.md` lines 95–151 only (no search of
  it). Not read: the STEP 3.1 contract and plan (not needed), the DS-1 entry body (lines 3033–3099).
- Commands: `shasum -a 256` (with `-c` on a list given by `echo`); `git log -1 --format=%H -- <file>` and
  `git diff --quiet HEAD -- <file>` on the nine repository files; `diff -u`; `grep -n`, `grep -c`; `sed -n`; `cut`;
  `tail`; `wc -l`; `echo`; `date`; `mkdir` of this folder.
- Deviations: (1) the two git forms ran inside a shell `for` loop after `cd` to the repository, with `$(…)` and `$?` to
  print the results; (2) `grep -n`, `grep -c` and `cut` on piped `diff` output; `sed -n` with substitutions to split
  paragraphs into words before hashing (C33 check) and to strip the `> ` prefix of change-list lines; pipes into
  `shasum` and `wc -l`; one `wc -c` on two journal lines (to confirm they are empty); (3) the display of one `diff -u`
  output of the contract was cut ("characters truncated") and was re-read in parts with `sed -n`; the environment's
  `rtk` hook proxied commands and reformatted at least one output (`wc -l`); whether it kept any output under
  `~/Library/Application Support/rtk/tee/` is not known to me; I opened nothing there. No wildcard, `ls`, `find`, `rg`
  or recursive search; no `git archive`, copy, branch or test.
- Not read: `data/`, `artifacts/`, `.venv/`, `docs/quyet-dinh-da-chot.md` or any copy, evidence 09, the DEC-060 evidence
  file, A.10, A.14, any file under `src/` or `tests/`, the `rtk` outputs, session transcripts, any drafts file not named
  in the prompt. No file changed except this report and the S32-a report, in the new folder
  `~/CREDIT09-local-drafts/step32-contract-r3/review/`; neither is mirrored to the backup repository by me.

## Open questions for the Owner

- PV5-6: the status of §27.2 item 2 at OD-P3-122 (the text proposes APPROVED).
- PV5-12: correct §27.1 and C29 before approval, or record the reading and a destination (OD-P3-107 item (7)).
- PV5-13: confirm the reading that no STEP 3.1 deviation breached a rule of this protocol (§22 included), and the
  wording of the parenthesis on OD-P3-105 and OD-P3-106.
- PV5-14 (a): the reading of decision 10 for OD-P3-119 and OD-P3-123.
