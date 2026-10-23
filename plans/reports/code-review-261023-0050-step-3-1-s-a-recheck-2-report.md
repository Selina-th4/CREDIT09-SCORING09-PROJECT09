# S-a ordinary targeted re-check 2 — STEP 3.1 execution contract and STEP plan, candidate r22

| Item | Value |
|---|---|
| Subject | S-a (contract §H.1): `execution-contract-candidate-r22.md` and `execution-plan-candidate-r22.md`, with the plan rows OD-P3-107 to OD-P3-112 (PP3 L583–588) |
| Round | Second and last ordinary targeted re-check under OD-P3-107 item (1), ordered under OD-P3-111 item (2)(b) as extended by OD-P3-112; fresh session; documents only |
| Scope | SA-5, SA-27, SA-28 and SA-29 only; no re-review of the whole contract |
| Date | 2026-10-23 (session opened 00:41 +07) |
| Reviewer conduct | No git command; no code, test, pipeline, notebook or Python; no subagent; no data, artifact, Holdout or forbidden file opened, searched, parsed, copied or hashed. One command outside the permitted list was run (`ls`, disclosure 2 of §1) |
| Outcome | §4. This report closes, downgrades or unmarks nothing and makes no continuation decision |

Abbreviations: **C22** / **P22** = contract / plan r22; **C21** / **P21** = contract / plan r21; **M22** = the drafter's
change map `sa-findings-to-changes-r22.md`; **R1** = the report of re-check 1; **IR** = the initial review report of r19;
**PP3** = `execution-plan-phase-3.md`; **PR** = `protocol-phase-3.md` (version 4). `C22 L320` = line 320 of C22.
**[V]** = verified against an authoritative file (PP3 L583–588 or PR), quoted by line. **[D]** = a statement read in a
draft (C22, P22, C21, P21, M22, R1, IR). What a draft says has been checked by reading it, but its content is not
verified unless it is marked [V]. The Owner's decisions P5 and P8 to P12 are taken as given, as the re-check order
states them.

## 1. Files read

| # | File | SHA-256 computed with `shasum -a 256` before any read | Result | Lines | What was read |
|---|---|---|---|---|---|
| 1 | `~/CREDIT09-local-drafts/step31-draft-r22/execution-contract-candidate-r22.md` | `ea43491add732f1dd9f6f8fa2030d88aeaed6e1e53557e1f05c0f2ecdd09b558` | MATCH | 731 | all |
| 2 | `~/CREDIT09-local-drafts/step31-draft-r22/execution-plan-candidate-r22.md` | `62a0f8625120d21a1905dd4c3fd0eeecaa33232a29525675811f8a94b6a843e1` | MATCH | 111 | all |
| 3 | `~/CREDIT09-local-drafts/step31-draft-r22/sa-findings-to-changes-r22.md` | `0e8cddd7f015211f084199b4342a803461a35e66dbd6a2b52f9829aeccca7ca4` | MATCH | 66 | all |
| 4 | `~/CREDIT09-local-drafts/step31-draft-r21/execution-contract-candidate-r21.md` | `3b46f51ccfc77c340f5c210572fe7bcbe83a2bb983efd82f7bbc13165805d2f6` | MATCH | 724 | line comparison with C22 by `grep -n -v -x -F -f` in both directions (differing lines printed, cut to 200 characters); `sed -n` on L318, 342, 344, 347, 348, 359–375, 563, 604 |
| 5 | `~/CREDIT09-local-drafts/step31-draft-r21/execution-plan-candidate-r21.md` | `6f22e9fbc0401d3452bfaca358127a6ff2eb077bdf2c659fd9c544423ea68424` | MATCH | 110 | line comparison with P22 as for #4; `sed -n` on L43, 54 |
| 6 | `~/CREDIT09-local-drafts/step31-draft-r21/review-s-a/recheck-1-report.md` | `605bb9a8c41aac74024a5db7ac54330b5b9b61a96e17547699155222cae2a52e` | MATCH | 313 | all |
| 7 | `~/CREDIT09-local-drafts/step31-draft-r19/review-s-a/initial-review-report.md` | `0285046cb7c4029b552bddefd894e248e5c443af82055a0481ddedcfb4b78587` | MATCH | 489 | `sed -n` on L1–30 (header, inputs), L50–66 (finding summary, SA-5 row at L62), L210–240 (SA-5 at L215–238, with the end of SA-4 and the SA-6 heading inside the range); `grep -n` for the SA-5 row, heading and remedy |
| 8 | `plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md` (authoritative) | `94bc15e07e2015ff63ab6583fef0c7214522722a14de351486d0edb89b9141a6` | MATCH | not counted | `sed -n '583,588p'` only |
| 9 | `plans/260925-roadmap-phase-0-10/protocol-phase-3.md` (authoritative, version 4) | `d7fdef97a8d26084ae0fd760481760ecb81e08b14d4c4ace28ef43d8bc0d96e4` | MATCH | 1 397 | `grep -n '^## '` (section headings); `grep -n -i -E` for `owner-only`, `open record`, `I12`, `category-frequency`, `category frequency`, `attest`, `STEP 3.1` (matches at L77–78, 98, 200, 1240–1242, 1263–1265, 1270, 1276, printed cut to 220 characters; none for the first six terms); `sed -n '1226,1234p'` (§22); `grep` over L1110–1227 (§21) for path, folder and argument terms (no match) |

All nine values equal the full values of the re-check order. **Nothing else was read.** The r21 files (#4, #5), R1
(#6) and the IR (#7) have the SHA-256 values that R1 (L22–28) and C22 L4 record, so they are unchanged since re-check 1.

Disclosures:

1. Commands: `shasum -a 256`, `wc -l -c`, `grep`, `sed -n`. `cut -c` and `echo` were used only to shorten or separate
   their output, and shell variables only to shorten paths, as R1 disclosed. Files were also read with the host's
   file-reading tool. This report was written with the host's file-writing tool, which created `review-s-a/`. That
   tool refuses to overwrite a file it has not read, so no existing report could be overwritten.
2. **Deviation:** after all checks of §2 and §3 were complete, the reviewer ran `ls -la` on
   `~/CREDIT09-local-drafts/step31-draft-r22/`, to confirm that `review-s-a/` did not exist yet. `ls` is not one of the
   permitted commands. The output showed only the names, sizes and modes of four files. Three are files #1–#3; the
   fourth, `review-s-a-recheck-2-prompt-r22.md`, is not in the table, and **its content was not read**. The folder lies
   outside the repository and holds no data, artifact, Holdout or forbidden file. After the deviation, the only actions
   were writing this report and computing its SHA-256. The reviewer does not treat the deviation as an access event under
   the stop rule. **The Owner may read it otherwise** (§5, question 4).
3. The host's shell hook (rtk) proxies shell commands. Whether it kept a copy of any output was not checked.
4. At session start, the host attached its own context automatically: a repository-status snapshot, project rule files,
   the user's memory index and hook output. The reviewer did not run a command for it, and no finding relies on it.

## 2. SA-5, SA-27, SA-28 and SA-29

Classifications and rule-4 marks are as the IR (L62) and R1 (L53, L229–231, L256, L268) give them, and are not changed.

| ID | Class | Rule-4 | Status at this re-check |
|---|---|---|---|
| SA-5 | MATERIAL | yes | **RESOLVED** |
| SA-27 | MATERIAL | yes (hash aspect) | **RESOLVED** |
| SA-28 | OBSERVATION | no | no longer applies |
| SA-29 | OBSERVATION | no | no longer applies |

### SA-5 — I12-a evidence and the timing of "nothing published" — RESOLVED

- **Finding as stated:** IR L215–238. The remedy has three elements (IR L234–238): (a) structured schema-check and write
  results in evidence 17; (b) an Owner attestation that the record exists; (c) "nothing published" judged after
  evidence 17 and `docs/17` are written. R1 L151–201 reported it NOT RESOLVED, with gaps G-b (L175–182) and G-a
  (L183–191), and options 1 and 2 (L193–201).
- **Basis:** P5. A.10 item (6) is unchanged, and element (a) is not applied. [D] The line comparison of C21 and C22 lists
  no changed line in A.10 items (5) to (8) (C22 L209–234). P8 and P9 are taken as given; C22 L100 states them as the
  re-check order does, adding "and A.10 item (6) unchanged" (P5).
- **Element (c):** as at R1 (L171–174), effective at the level of I12. The I12-b PASS cell is unchanged: [D] C22 L350
  equals C21 L348 in that cell, "I12-a is PASS, I8 is PASS at the same point, and evidence 17 and `docs/17` hold the
  statement of A.10 item (6)".

**G-b (status after a negative or missing attestation): closed.**

- **r22 evidence [D]:**
  - C22 L320, AG-2: "Without that attestation, or on a negative one, AG-2 is not granted; I12-a is recorded BLOCKED at
    AG-2 with the attestation's date, superseding the result written by the run, and I12-b and I12 are BLOCKED under
    the parts rule (P8)".
  - C22 L349, I12-a "On failure": "when the Owner's attestation at AG-2 is negative or missing, I12-a is recorded BLOCKED
    at AG-2 with the attestation's date, and that record supersedes the result written by the run (P8); AG-2 is not
    granted". "Evaluated at": "… (U-21 G3); the Owner's attestation at AG-2 can only replace the recorded result by
    BLOCKED (P8)".
  - C22 L350, I12-b "On failure": "BLOCKED also when I12-a is recorded BLOCKED at AG-2 under P8".
  - C22 L371–374, a new lifecycle bullet: "This is the only case in which a recorded result is replaced; it replaces a
    result only by BLOCKED, never by PASS, and it changes no evaluation point (U-21 G3)".
  - P22 L55 has the same wording.
- **Comparison with r21:** C21 L318 and L347 said only that AG-2 is not granted. C21 L359–375 had no revision rule.
  P21 L54 did not mention P8.
- **The three parts of G-b (R1 L175–182):**
  - The status after a negative or missing attestation is now stated (BLOCKED).
  - A recorded PASS can now be revised, through a bounded exception (L371–374).
  - The gate results written by the run (P22 L53) stand as written, but are superseded by the AG-2 record. §S (C22
    L668) puts "the AG decisions" in `OD31-n` rows.
- **Consistency checks:**
  - L361: a status "never returns to PENDING". P8 replaces a result by BLOCKED, not by PENDING.
  - L364: the stop rule covers a BLOCKED status at or after a gate's point. So a P8 BLOCKED stops the STEP, consistent
    with "AG-2 is not granted" (L320).
  - AG-4 (L322): "in particular not while I12 is not PASS". AG-4 cannot be granted after P8, and AG-2 already blocks the
    route.
  - L330–331: "An exit code never sets or changes a gate status", so an exit code 0 written by the run is no grant.
  - [V] OD-P3-109 (PP3 L585): "Each part is PASS, FAIL or BLOCKED under the rules of the STEP 3.1 contract". P8 is such a
    rule. The row's "otherwise it is BLOCKED when either part is BLOCKED" agrees with "I12 … BLOCKED" whenever no part
    is FAIL. The case where a part is FAIL is raised as SA-30.
  - U-21 G1 (C22 L88) says I12-a has no FAIL case of its own. P8 adds a BLOCKED case, not a FAIL case.
  - The G3 points are unchanged: [D] the line comparison lists no change in C22 L381–383.
- **Noted, not raised:**
  - For a missing attestation, "the attestation's date" can only mean the date on which AG-2 records the attestation as
    missing. This has no effect on any status.
  - AG-2's pointer "(§Q)" has no matching item in the §Q list (L620–639). It is unchanged from C21 L318, and the stop
    follows from the §D rule (L333–334, L364).

**G-a (schema check rests only on the generator's own result): closed on the basis of P9.**

- **r22 evidence [D]:**
  - C22 L349, I12-a "Verified by": "the generator's schema-check result, whose code is shown by the Pha 1 synthetic test
    of P9 (a content that fails the schema makes the generator write nothing and report I12-a BLOCKED), accepted at AG-1
    within the §E proofs".
  - C22 L611, §H.2 (S-b scope): "the A.10 schema check of the generator and its Pha 1 synthetic test (P9)".
  - P22 L44: "the A.10 schema-check case (P9): a record content that fails its schema makes the generator write nothing
    and report I12-a BLOCKED".
- **Comparison with r21:**
  - C21 L347 read "the generator's schema-check result; the status in evidence 17; …", with no test.
  - C21 L604 named only "the data boundary and the §E proofs, C-2 to C-5".
  - P21 L43 had no A.10 schema case.
- This is the first variant of R1 option 2 (L198–200), applied in substance as proposed.
- **Consistency checks:**
  - A.10 item (7) (C22 L225–229, unchanged) says: "On any failure it writes nothing, … and I12-a is BLOCKED". This is
    the outcome the test expects. §Q (L638) agrees.
  - The P9 case is a node ID of `tests/test_phase3_intake.py` (P22 L44), so it is in the I11 scope (C22 L348). Its proof
    is accepted at AG-1 (C22 L319; P22 L46), and it runs in Pha 2 before the Development run (C22 L348; P22 L52). A
    failure is therefore an I11 FAIL, and the stop comes before any Development read (L333–334). "Pha 1 synthetic test"
    means written in Pha 1, not run there; no contradiction.
- **Residual limit (not a gap against SA-5 under P5):**
  - Nobody checks the content of the actual record after the run, because the attestation is made without opening it
    (C22 L320).
  - The [V] OD-P3-109 condition "the contract's schema check of that record has passed" (PP3 L585) now rests on three
    things: the generator's own result at run time, a passed test of the code that produces that result (I11), and the
    S-b review of that code.
  - Element (a) of the IR remedy, not applied under P5, would also have recorded the generator's own result. Its
    absence therefore leaves no evidence gap that (a) would have filled.
  - The IR scenario (IR L232–233), a status line alone giving I12-a PASS, no longer passes. I12-a also needs a passed
    test of the check and the Owner's attestation that the file exists.
  - Whether the "fixed schema" of A.10 item (7) is complete is a matter for S-b (C22 L611), not for this re-check.
- **Remaining gap:** none against SA-5 as stated, on the basis of P5, P8 and P9. One edge case of the P8 text is raised as
  SA-30 (OBSERVATION).

### SA-27 — The C-2 open record and the Owner-only folder path and record hash — RESOLVED

- **Finding as stated:** R1 L226–251. The remedy (R1 L248–251) has four elements:
  1. the open-record entry of a write-open holds only a fixed placeholder path, the record name and the mark "write; no
     hash";
  2. the SHA-256 of C-2 applies to read-opens only;
  3. a Pha 1 synthetic test that the open record never holds the folder argument, or a hash, for a write-open;
  4. the same in the plan, Pha 1.
- **r22 evidence [D]:**
  - C22 L569, C-2 rule: "The function records each read-open with its exact path and SHA-256; it records each
    write-open of an Owner-only record only as the fixed placeholder path `<OWNER_FOLDER>/` with the record name and the
    mark "write; no hash", and computes no hash of it (A.10 item (8); FOLDER-PATH; P10)". This gives elements 1 and 2.
  - C22 L569, evidence column: "a Pha 1 synthetic test that the open record never holds the folder argument, or a hash,
    for a write-open (P10)". This gives element 3.
  - P22 L44: "the open-record cases (P10): the open record never holds the folder argument, or a hash, for a write-open
    of an Owner-only record". This gives element 4.
  - Also changed:
    - C22 L346, I9 "Verified by": "(the open record holds no folder path and no hash for a write-open, P10)".
    - C22 L610, §H.2: "C-2 to C-5, including the open record of C-2 (P10)".
- **Comparison with r21:**
  - C21 L563 read "records each opened path with its SHA-256", and its evidence column held only "the open record in
    evidence 17".
  - C21 L344 and C21 L604 had no P10 wording.
  - P21 L43 had no open-record case.
- **Consistency checks.** The contradictions of R1 L233–247 are gone:
  - FOLDER-PATH (C22 L82), §F "Create" (L411) and "Run (Pha 2)" (L413) all say the path "never reaches … the journal or
    the repository". These now agree with C-2.
  - A.10 item (6) (L220–221, no hash of the record in evidence 17), item (8) (L230, "does not read it back or hash it"),
    §F.2 item 0 (L468–470) and C-5 (L572, the placeholder only) agree with C-2.
  - [V] OD-P3-110 item (3) (PP3 L586) says no fact from the record is published. Evidence 17 no longer holds a hash of
    the record.
  - [V] PR §22 (L1230–1233) allows aggregate "frequencies and shares" and forbids absolute Development counts. It has no
    rule on paths, so there is no conflict. §21 has no match for path or folder terms.
  - I8 and A.13 (L253–255, L345) limit the published figures. The open-record entries (paths and marks) are not
    figures, just as the A.10 status line that item (6) requires is not one. r22 adds no new kind of field.
  - [V] OD-P3-112 item (1) (PP3 L588) brings SA-27 under OD-P3-111. Item (2) allows one candidate to name every open
    finding of S-a, whatever its classification, so the drafting of r22 for SA-27, SA-28 and SA-29 (C22 L4) is within it.
  - Other routes, a spot check only. [D] M22 L29–37 reports that the drafter read every clause on the Owner-only
    records, the folder argument, the open record and hashes. The reviewer checked four other routes:
    - A.10 item (7) (L227–228: only the field name and the kind of failure);
    - the A.14 stop record (L277–278: "never a value");
    - the §Q stop record (L641–643: "never a value");
    - the top-level guard (L646–647: the exception class only).

    None of these carries the folder argument or a record hash into a repository file.
  - The drafter added a sentence beyond P10 as the order quotes it, and reported it (M22 L33–36): "no command-line
    argument of the script, the folder argument included, is written to evidence 17, `docs/17`, a log or any repository
    file". It agrees with FOLDER-PATH. Its scope and its test coverage are raised as SA-31 (OBSERVATION).
- **Residual (not a gap):** as worded, the P10 test checks only for absence: no folder argument and no hash. That each
  write-open is recorded with the placeholder and the mark is required by C-2, and is checked by the I9 open-record check
  and the S-b review (L346, L610).
- **Remaining gap:** none.

### SA-28 — I7 and AG-2 read as waiting on each other — no longer applies

- **r22 evidence [D]:**
  - C22 L344, I7: "checked by the Owner at the AG-2 review"; "BLOCKED when the four-level record or its evidence-13 basis
    is missing; FAIL on a statement beyond the four levels"; evaluated at "the AG-2 review, by the Owner, before the grant
    (P11)".
  - C22 L320, AG-2: "I7 is evaluated by the Owner at this review, before the grant (P11)".
  - C22 L366–367: "I7 at the AG-2 review, before the grant (P11)".
  - P22 L55 has the same wording; C22 L100 states P11 as the re-check order does.
- **Comparison with r21:** C21 L342 read "BLOCKED without AG-2", evaluated at "AG-2"; C21 L365 read "I7 at AG-2".
- **Assessment:** the R1 remedy (L260–262) is applied in full. AG-2 requires every gate whose point "falls at or before
  AG-2" to be PASS (L320). I7's point comes before the grant, and its BLOCKED condition no longer depends on AG-2.
- **Noted, not raised:** I7 still appears in the "Parts" bullet although it has no parts. This is as in C21 L365 and is
  harmless.

### SA-29 — The plan's pointer to the §U blockers — no longer applies

- **r22 evidence [D]:** P22 L111 reads "blockers U-1 to U-22"; P21 L110 read "U-1 to U-21". C22 §U holds U-1 to U-22
  (L689–710). P22 L19 already names U-22. The text matches P12.

## 3. New findings (raised only on evidence found while checking SA-5 and SA-27)

### SA-30 — P8 does not say that a FAIL already recorded for I12-b stays FAIL

- **Where:** C22 L371–374 (lifecycle bullet P8), with L350 (I12-b "On failure") and L320 (AG-2).
- **Classification:** OBSERVATION. **Rule-4:** no. Under every reading the STEP stops and neither AG-2 nor AG-4 is
  granted (L320, L322). No reading yields a PASS, and the run's exit code is not affected (L330–331). This is the same
  reasoning as for SA-28 (R1 L256).
- **Evidence [D]:**
  - L373 reads: "I12-b and I12 are then BLOCKED under the rule above. This is the only case in which a recorded result is
    replaced; it replaces a result only by BLOCKED, never by PASS".
  - I12-b can be recorded FAIL at the end of the run under U-21 G2: "FAIL when evidence 17 or docs/17 states that the
    output is delivered while OD-P3-110 item (2) does not hold" (L350).
  - One way for this to happen: the generator stops on a failed schema check, so I12-a is BLOCKED (A.10 item (7)), while
    evidence 17 still states that the output is delivered. No record is then written, so the AG-2 attestation is
    negative or missing.
  - The FAIL stops the STEP when it occurs (L333–334). The text does not say whether P8 also applies when AG-2 is
    reviewed or recorded after such a stop. If it does, L373 read literally records I12-b BLOCKED in place of its FAIL,
    and I12 becomes BLOCKED instead of FAIL.
  - The rule that L373 relies on (L368–370) gives FAIL precedence for I12, as does [V] OD-P3-109 (PP3 L585: "it is FAIL
    when either part is FAIL"). The natural reading therefore keeps the FAIL, but L373 states the BLOCKED outcome with no
    exception for a FAIL.
- **Failure scenario:** the record of a false delivery statement (a U-21 G2 FAIL) is kept as BLOCKED, so the PHASE 3
  report could show the failure under the wrong status.
- **Proposed remedy:** P8 is the Owner's decision. If the Owner intends the FAIL to stay, add to the P8 bullet: "P8 never
  replaces a FAIL: a FAIL recorded for I12-b keeps I12-b and I12 FAIL". Mirror this in P22 L55.

### SA-31 — The sentence added to C-2 reaches further than its test, and read literally it covers the C-5 journal record

- **Where:** C22 L569 (C-2 rule and evidence columns) and L572 (C-5); M22 L33–36.
- **Classification:** OBSERVATION. **Rule-4:** no. This check found no route for the folder path or a record hash (§2,
  SA-27). The path aspect alone follows R1's classification, which marks only the hash aspect as rule-4 (R1 L229–231). A
  literal reading could at most leave the C-5 record incomplete. The I9 command-record check would then lack its
  evidence, which gives BLOCKED, never PASS (L346, L362–363).
- **Evidence [D]:** L569 reads: "no command-line argument of the script, the folder argument included, is written to
  evidence 17, `docs/17`, a log or any repository file".
  - **(i) Coverage.** The P10 test checks only the open record (L569 evidence column; P22 L44). The other targets the
    sentence names (the rest of evidence 17, `docs/17` and logs) rest only on two checks:
    - the S-b review of C-2 (L610);
    - I8, which checks field names, not values (L345).
  - **(ii) Subject.** The sentence names no actor and covers "any repository file". C-5 (L572) keeps "the text of the
    Pha 2 run command that the Owner launches" in the journal, which is a repository file, with the folder argument as
    the placeholder. The run command's other arguments, for example the mode, are therefore written to a repository
    file. Read in its C-2 context, as a rule on what the script writes, the sentence does not conflict with C-5. Read
    literally, it does.
- **Proposed remedy:** reword it as "the script writes no command-line argument … to evidence 17, `docs/17`, a log or
  any repository file". Extend the P10 test to the evidence 17 and `docs/17` written by the synthetic run, checking that
  neither holds the synthetic folder argument. Mirror this in P22 L44.

### Stop rule

Neither SA-30 nor SA-31 is a finding on unauthorized access, data leakage, the Holdout or a breach of scope. SA-31
concerns the wording and test coverage of a preventive rule, and no route was found. The reviewer's own `ls` deviation is
disclosed in §1, item 2, and left to the Owner (§5, question 4).

## 4. Verdict

**Re-check verdict: SA-5 and SA-27 are resolved.** SA-28 and SA-29 no longer apply. Each finding stays open until the
Owner closes it under OD-P3-107 item (4).

**Overall verdict for S-a: PASS WITH CONDITIONS.**

- **Open MATERIAL and rule-4 findings:** SA-5 and SA-27, reported resolved here and open until the Owner closes them.
  [D] C22 L4 and L695 record SA-1 to SA-4 and SA-6 as closed by the Owner on 2026-10-23. This is not verified, because
  the journal is not read.
- **New:** SA-30 and SA-31, both OBSERVATIONs. They are recorded in this report only (OD-P3-107 item (7)) and block
  nothing.
- **Conditions:**
  - The Owner closes SA-5 and SA-27 under OD-P3-107 item (4). U-7 (C22 L695) needs no open MATERIAL or rule-4 finding
    before AG-0.
  - The other AG-0 conditions (C22 §C L318 and §U, U-22 among them) are outside this re-check.
  - The NON-MATERIAL findings SA-7 to SA-15 and the observations SA-16 to SA-26 are not addressed in r22 (C22 L4; M22
    L57). They are outside this re-check.
- **Round count:** this is the second and last ordinary targeted re-check of S-a under [V] OD-P3-107 item (1) (PP3 L583).
  No ordinary round remains.
- This verdict is not a continuation decision and grants nothing.

## 5. Unresolved questions for the Owner

1. SA-30: does P8 keep a FAIL already recorded for I12-b, and so for I12?
2. SA-31: does the added C-2 sentence govern only what the script writes, and should the P10 test cover evidence 17 and
   `docs/17` as a whole?
3. Timing of item (2). [V] OD-P3-107 item (2) (PP3 L583) stops the work "if a MATERIAL finding, or a rule-4 finding … is
   still open after the second re-check". SA-5 and SA-27 remain open after this re-check until the Owner closes them.
   The scope of OD-P3-111 ends when "a stop under OD-P3-107 item (2) applies to S-a" ([V] PP3 L587; L588 item (1)).
   Whether item (2) applies in the interval between this report and the Owner's closure is the Owner's reading.
4. The reviewer's `ls` deviation (§1, item 2): does the Owner read it as an event under the stop rule of the re-check
   order?

Stop.
