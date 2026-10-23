# S-a ordinary targeted re-check 1 — STEP 3.1 execution contract and STEP plan, candidate r21

| Item | Value |
|---|---|
| Subject | S-a (contract §H.1): `execution-contract-candidate-r21.md` and `execution-plan-candidate-r21.md`, with the plan rows OD-P3-109 and OD-P3-110 they rely on |
| Round | First ordinary targeted re-check under OD-P3-107 item (1), ordered under OD-P3-111 items (2)(b) and (2)(c); fresh session; documents only |
| Scope | SA-1 to SA-6 of the initial review of r19 only; no re-review of the whole contract |
| Date | Session opened 2026-10-22 (23:57 +07); report written 2026-10-23 |
| Reviewer conduct | No git command; no code, test, pipeline, notebook or Python; no subagent; no data, artifact, Holdout or forbidden file opened, searched, parsed, copied or hashed |
| Outcome | §5. This report closes, downgrades or unmarks nothing and makes no continuation decision |

Abbreviations: **C21** / **P21** = contract / plan r21; **C19** / **P19** = contract / plan r19; **IR** = initial review
report of r19; **M20** / **M21** = the drafter's change maps of r20 / r21; **PP3** = `execution-plan-phase-3.md`;
**PR** = `protocol-phase-3.md` (version 4). `C21 L123` = line 123 of C21. **[V]** = verified against an authoritative
file (PP3 L583–587 or PR), quoted by line. **[D]** = a statement read in a draft (C21, P21, C19, P19, M20, M21, IR); a
statement about what a draft says is checked by reading it, but its content is not verified unless marked [V].

## 1. Files read

| # | File | SHA-256 computed with `shasum -a 256` before any read | Result | Lines | What was read |
|---|---|---|---|---|---|
| 1 | `~/CREDIT09-local-drafts/step31-draft-r21/execution-contract-candidate-r21.md` | `3b46f51ccfc77c340f5c210572fe7bcbe83a2bb983efd82f7bbc13165805d2f6` | MATCH | 724 | all |
| 2 | `~/CREDIT09-local-drafts/step31-draft-r21/execution-plan-candidate-r21.md` | `6f22e9fbc0401d3452bfaca358127a6ff2eb077bdf2c659fd9c544423ea68424` | MATCH | 110 | all |
| 3 | `~/CREDIT09-local-drafts/step31-draft-r21/sa-findings-to-changes-r21.md` | `20c83d8a6e877f40ea3abda992d2ba61210888c284e940ee9f2e65c69a1b1b69` | MATCH | 56 | all |
| 4 | `~/CREDIT09-local-drafts/step31-draft-r20/sa-findings-to-changes-r20.md` | `5b4d89770c376be476e30d9567f1e9116673629a1c188556fc8784b8b94292fc` | MATCH | 62 | all |
| 5 | `~/CREDIT09-local-drafts/step31-draft-r19/execution-contract-candidate-r19.md` | `48202ec9a82973878f3035dd2a8b3b0a036548bd8b37bf6165ca6e820752b723` | MATCH | 707 | `sed -n` on L76–80, 96–102, 122–128, 166–171, 210–230, 244–252, 305–365, 386–399, 403–406, 427–431, 484–487, 496–500, 514–526, 546–552, 606–612 |
| 6 | `~/CREDIT09-local-drafts/step31-draft-r19/execution-plan-candidate-r19.md` | `a41cf9be6b98fd76389d01c41daba015e0f3e78cab35ee4fa5d4e591194491a9` | MATCH | 105 | `sed -n` on L14–22, 28–32, 44–50, 60–66; `grep -n` for "U-1 to U-2", "Gate \| AG-2", "AG-4, then the commit", "Pha 2: S-1" |
| 7 | `~/CREDIT09-local-drafts/step31-draft-r19/review-s-a/initial-review-report.md` | `0285046cb7c4029b552bddefd894e248e5c443af82055a0481ddedcfb4b78587` | MATCH | 489 | all |
| 8 | `plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md` (authoritative) | `0885bf6ff763c92fe0582e666dd2b37abd984817700c31fb503e67e02d648c82` | MATCH | not counted | `sed -n '583,587p'` only |
| 9 | `plans/260925-roadmap-phase-0-10/protocol-phase-3.md` (authoritative, version 4) | `d7fdef97a8d26084ae0fd760481760ecb81e08b14d4c4ace28ef43d8bc0d96e4` | MATCH | 1 397 | `sed -n '1226,1234p'` (§22); `grep -n` over the file for `DEC-055` and for "integrity-class" / "integrity class" (no match for either) |

All nine values equal the full values of the re-check order. **Nothing else was read or run.** Disclosures:

1. Commands: `shasum -a 256`, `wc -l`, `grep -n`, `sed -n`; `cut -c` and `echo` only to shorten or separate their
   output; shell variables only to shorten paths. The files were also read with the host's file-reading tool, and this
   report was written with its file-writing tool, which created `review-s-a/` and refuses to overwrite a file it has
   not read, so no existing report could be overwritten.
2. The host's shell hook (rtk) proxies shell commands; whether it kept a copy of any output was not checked.
3. At session start the host attached its own context automatically (a repository-status snapshot, project rule files
   and the user's memory index). It is not a command of the reviewer and no finding relies on it.
4. Stop rule: see §4. After SA-27 was identified, one command was run; nothing was checked after it.

## 2. SA-1 to SA-6

Classifications and rule-4 marks are those of the IR (IR L56–63) and are not changed here.

| ID | IR class | Rule-4 | Status at this re-check |
|---|---|---|---|
| SA-1 | MATERIAL | yes | RESOLVED |
| SA-2 | MATERIAL | yes | RESOLVED |
| SA-3 | MATERIAL | yes | RESOLVED |
| SA-4 | MATERIAL | yes | RESOLVED |
| SA-5 | MATERIAL | yes | **NOT RESOLVED** |
| SA-6 | MATERIAL | no | RESOLVED |

### SA-1 — Gate completion and evaluation points — RESOLVED

- **IR basis:** C19 L311–315 and L319–364 (IR L125–148). Remedy (a) an "Evaluated at" point for every gate and part,
  so the contract no longer depends on the r12 matrix; (b) AG-2 / AG-4 require every gate and part due to be PASS;
  (c) a gate whose point has passed without a result is BLOCKED; (d) the status of a multi-part gate while a part is
  PENDING.
- **r19 text:** C19 L351–352 takes the points from `step31-draft-r12/f15-gate-lifecycle-matrix-r12.md`; the §D table
  (C19 L329–343) has no point column; AG-2 (C19 L313) names no gate; AG-4 (C19 L315) names only I12.
- **r21 evidence [D]:**
  - (a) C21 L334 adds the column "Evaluated at"; every row I1 to I12-b states a point (C21 L336–348), for example I10
    "Pha 2, at the validate-mode re-render after `docs/17` is written" (L345) and I11 "Pha 2, after the last node ID of
    the I11 scope has run and before the Development run" (L346). C21 L356–357: "the contract does not depend on any
    draft matrix for it". C21 L371–374: P1, option A, "the column replaces the r12 matrix for evaluation points,
    without comparison". The Owner decision P1 (C21 L98; M21 L20) is taken as given.
  - (b) C21 L318, AG-2: "every gate and part whose evaluation point (§D) falls at or before AG-2 is PASS, none
    PENDING". C21 L320, AG-4: "Not granted unless every gate and part I1 to I12 is PASS at its evaluation point (§D),
    none PENDING". Mirrored in P21 L54 and L69.
  - (c) C21 L361: "A gate or part whose evaluation point has passed without a PASS, FAIL or BLOCKED result is BLOCKED."
  - (d) C21 L366–368: a gate with parts is PASS only when every part is PASS, FAIL when any is FAIL, otherwise BLOCKED
    when any is BLOCKED, "otherwise it is PENDING while any part is PENDING".
- **Consistency checks:**
  - [V] OD-P3-109 (PP3 L585): "Each part is PASS, FAIL or BLOCKED under the rules of the STEP 3.1 contract. I12 is PASS
    only when both parts are PASS; it is FAIL when either part is FAIL; otherwise it is BLOCKED when either part is
    BLOCKED." The added PENDING case (C21 L366–368) covers only the time before a part's point, which the row's
    three-way rule does not address; no contradiction.
  - The I11 point (before the run) matches the plan order: tests, then S-1, then the run (P21 L51). The exit-code rule
    "every gate or part due by its end" (C21 L328) matches the column.
  - §0 still records "L-1 to L-9 as proposed" (C21 L85); C21 L371–373 and the §0 P1 row (C21 L98) state that the
    column governs evaluation points. Read together, no contradiction.
  - One side effect of change (b) is raised as SA-28 (OBSERVATION).
- **Remaining gap:** none.

### SA-2 — S-1 immediately before the Pha 2 run within I9 — RESOLVED

- **IR basis:** C19 L339, L357, L518–525, L610; P19 L20, L46 (IR L150–168). Remedy: the pre-run S-1 in the I9 PASS rule
  and parts; missing → I9 BLOCKED and the run does not start; failed → an I9 status chosen by the Owner, with a §Q
  stop; mirrored in the plan.
- **r19 text:** I9 PASS needs the seal check "at Pha 0, after the Pha 2 run and at closure" (C19 L339); parts likewise
  (C19 L357); §Q covers only a failed check (C19 L610).
- **r21 evidence [D]:** C21 L344 I9 PASS: "recorded at Pha 0, immediately before the Pha 2 run, after the Pha 2 run and
  at closure"; verified by "the Owner-attested seal check at each of the four points"; on failure: "FAIL on a finding
  or a failed seal check; BLOCKED when a seal check is missing. A failed or missing check immediately before the run
  also means that the run does not start, and the finding goes to the Owner (§G.1, §Q; P2 …)"; evaluated at four
  parts. C21 L364–365 parts. C21 L538–539 (§G.1): a failed pre-run check → "the run does not start, I9 is FAIL";
  missing → "the run does not start, I9 is BLOCKED". C21 L626 (§Q): "a failed Owner seal check immediately before or
  after the Pha 2 run, or a missing one immediately before it". P21 L25 and L51: "if it fails or is missing, the run
  does not start, I9 is FAIL or BLOCKED respectively".
- **Consistency checks:** the Owner decision P2 (C21 L98; M21 L21) is applied identically in §D, §G.1, §Q and the plan.
  A missing post-run check is I9 BLOCKED under the general rule of C21 L344 and stops the STEP under C21 L330–331. The
  R-D6 timing (C21 L443) names both S-1 checks. No contradiction found.
- **Remaining gap:** none.

### SA-3 — Category-band counts and share classes in A.13 / I8 — RESOLVED

- **IR basis:** C19 L248, L338 (IR L170–187). Remedy: remove or qualify the two kinds in A.13; I8 as an allow-list of
  field names; a synthetic test that any band or share-class field makes I8 FAIL.
- **r19 text:** C19 L248: "Published: only rates, shares, category-band counts, coarse share classes and hashes."
  C19 L338: I8 PASS "only the A.13 kinds published".
- **r21 evidence [D]:** C21 L251–253: "Published: only rates, shares and hashes, as fields of the evidence-17 allow-list
  (§D I8). No category-band count and no share class is published in STEP 3.1 …" with the P3 mark. C21 L343: evidence
  17 holds only fields of the allow-list "fixed in the Pha 1 code and accepted at AG-1"; the allow-list holds "no count
  field, category-band count or share class"; a synthetic test in which "a count field, an unrounded share, a
  per-category count, a category-band count or a share-class field makes I8 FAIL". P21 L43 lists the same I8 cases.
- **Consistency checks:** [V] OD-P3-110 item (3) (PP3 L586): "No statistic, category, count, share or predictor-level
  fact from the record is published …". "Shares" in A.13 remain bounded by A.10 item (6) (C21 L214–217: no share from
  the record), unchanged from C19 L211–214. [V] PR §22 (PR L1230–1232) allows aggregate "frequencies and shares" and
  forbids absolute Development row counts; A.13 is narrower, so no conflict. P3 (C21 L98) is applied consistently.
- **Remaining gap:** none.

### SA-4 — Byte-level SHA-256 of `splits.json` and the feature table — RESOLVED

- **IR basis:** C19 L99–102, L169–170, L331, L388, L429–430, L497–498, L547 (IR L189–213). Remedy: an explicit
  permission for a byte-only SHA-256 by the C-2 function (streamed, no decode or parse, no buffer kept, no output but
  the hash), with Q-N1 (a) and (c) applying and R-D6 widened; or, alternatively, the Owner computes the hash.
- **r19 text:** C19 L388 reads `splits.json` "through `splits.load_development` only"; R-D6 scope "only the columns that
  §A needs" (C19 L429); R-D7 "never parsed by the intake code" (C19 L430); no permission covers a byte hash.
- **r21 evidence [D]:** C21 L445, new R-D8: scope "the bytes of the two files, streamed through SHA-256 only; no other
  use"; method: C-2, "fixed-size binary chunks passed straight to the hash, with no decode, parse, search or
  conversion, and no chunk is kept or copied after it is hashed; the only output is the hexadecimal digest, written
  once to evidence 17; for `splits.json`, the output control of A.5 (a) and an error guard as in A.5 (c) apply";
  never output "any byte or decoded content of either file; the Holdout row count; the `holdout_ids` SHA-256"; stop on
  any need to decode, parse or search, on an exception, or on a digest that differs from its pin. C21 L401 (§F), L443
  (R-D6 scope: "the byte-only SHA-256 of the whole file is R-D8"), L444 (R-D7: "the byte-only SHA-256 of R-D8 neither
  parses nor decodes it"), L420 (PERM-MIN includes R-D8), L336 (I1 verified by the R-D8 digests). Every remedy element
  is present. The alternative (an Owner-computed hash) is not applied; it was offered as an alternative only.
- **Consistency checks:** A.5 (C21 L130) and R-D7 keep "never parsed by the intake code"; §F.2 item 11 (C21 L500–501)
  leaves byte hashing of files outside its item 0 to other rules, so R-D8 is the only rule for this read; F.3 step 1
  (C21 L512–514) still writes the `splits.json` SHA-256 once in evidence 17. The Owner decision P4 is applied
  identically in AG-0 (C21 L316), R-D8 "Pha" (L445), U-22 (L703) and P21 L18.
- **Not verified, outside the finding:** whether DEC-055 (a) covers this read. The decision record is outside the
  allowed reads, and [V] PR has no mention of `DEC-055`. The contract makes AG-0 conditional on the Owner's written
  confirmation (U-22, OPEN), so an uncovered read cannot be granted. A stale plan pointer to the §U list is raised as
  SA-29 (OBSERVATION).
- **Remaining gap:** none for SA-4 as stated.

### SA-5 — I12-a evidence and the timing of "nothing published" — NOT RESOLVED

- **IR basis:** C19 L214–215, L220–227, L342, L353, L362–363 (IR L215–238). Remedy (a) the schema-check and write
  results as fixed structured fields in evidence 17; (b) an Owner-attested check, after the run and without opening
  the record, that the file exists under its approved name in the Owner's folder outside the repository, recorded with
  its date; (c) judge "nothing published" after evidence 17 and `docs/17` are written, or state that I12-a becomes
  FAIL or BLOCKED if I8 finds a publication.
- **Basis of this assessment:** the Owner's order states that element (a) is not applied, under P5, because it would
  change A.10 item (6) (W-3, relied on by OD-P3-110 item (2)). P5 is taken as given (C21 L98; M21 L24). C21 L214–222
  is the text of C19 L211–219 unchanged.
- **r21 evidence [D]:**
  - (b) C21 L318, AG-2: "the Owner's attestation, made after the run without opening the record, that the A.10
    Owner-only record exists under its approved name in the Owner's folder outside the repository, recorded with its
    date (Owner-attested, OD-P3-59). Without that attestation AG-2 is not granted, and the finding goes to the Owner
    (§Q)". C21 L347, I12-a "Verified by": "… confirmed before AG-2 by the Owner's attestation …"; "On failure": "…
    without the Owner's attestation AG-2 is not granted". P21 L54.
  - (c) C21 L348, I12-b PASS (non-published branch): "I12-a is PASS, I8 is PASS at the same point, and evidence 17
    and `docs/17` hold the statement of A.10 item (6)". I8 is evaluated at "the end of the Pha 2 run, after evidence
    17 and `docs/17` are written" (C21 L343), the same point as I12-b (C21 L348).
- **Assessment:**
  - **(c): effect achieved at the level of I12.** I12-b, and so I12 (C21 L350–352), cannot be PASS after a publication
    that I8 detects in evidence 17 or `docs/17`. I12-a's own condition "nothing of it published" is still judged at
    write time (C21 L347, L375–376), and a later publication leaves I12-a recorded PASS, as the decided U-21 G1 provides
    (C21 L87). No false PASS of I12 remains on this path.
  - **(b): applied as an AG-2 condition; gap G-b.** The attestation comes after the evaluation points of I12-a and
    I12-b (C21 L347–348, L375–377). At its point a gate takes PASS, FAIL or BLOCKED (C21 L359), so I12-a is set at the
    run without the attestation, although C21 L347 lists the attestation under its "Verified by". I12-b takes "I12-a is
    PASS" at the end of the run, also before the attestation. No text states the status of I12-a, I12-b or I12 when the
    attestation is negative or missing; the "On failure" cell says only that AG-2 is not granted. The gate results
    written by the run (P21 L52: "gate results I1–I12, with I12 as I12-a and I12-b") can therefore hold I12-a and
    I12-b PASS for a record that the Owner then finds missing or misplaced, and the lifecycle (C21 L359–361) has no rule
    that revises a recorded PASS. The STEP stops (no AG-2; §Q), so the false PASS is at gate level, not at AG-2 or AG-4.
  - **(a) not applied; gap G-a.** [V] OD-P3-109 (PP3 L585) makes I12-a PASS only when "the contract's schema check of
    that record has passed", and "a status line alone makes neither part PASS". In r21 that condition rests only on the
    generator's own outcome: "the generator's schema-check result" (C21 L347) has no recorded form other than the
    evidence-17 status (C21 L217–218) and the console line (C21 L226–227). The attestation is made without opening the
    record (C21 L318), so it cannot show that the schema check passed. A defect that writes a record that does not
    meet its schema, under its approved name and in the right folder, together with the status, passes I12-a, I12-b,
    the attestation and AG-2. Only the code review of S-b (C21 L565, L603–609) could catch it. P21 L43 lists no
    synthetic test of the A.10 schema check (it lists I8 cases and A.14 counting). This is the IR's failure scenario
    (IR L232–233) in its remaining form.
- **Remaining gap:** G-a and G-b above. SA-5 is a partial resolution and is therefore NOT RESOLVED.
- **Options that leave A.10 item (6) unchanged (for the Owner; the reviewer applies none):**
  1. For G-b: state the status of I12-a (and so of I12-b and I12) when the attestation is negative or missing. One
     option is BLOCKED (U-21 G1 rules out only a FAIL case of its own). The Owner-attested result would be recorded
     with its date and would take precedence over the gate result written by the run. Making the attestation a named
     part of I12-a with its own point before AG-2 would change the U-21 G3 point, which is an Owner decision.
  2. For G-a: add a Pha 1 synthetic test showing that the A.10 generator, given content that fails its schema, writes
     nothing and reports I12-a BLOCKED, accepted at AG-1, and name the A.10 schema check in the S-b review scope. Or
     have the Owner, who alone may open the record, attest its schema after the run with the Owner's own means. Whether
     that fits A.10 item (8) and H2 is the Owner's decision.

### SA-6 — C-5 command record versus FOLDER-PATH — RESOLVED

- **IR basis:** C19 L79, L392, L429, L550; P19 L30, L46 (IR L240–257). Remedy: C-5 records the run command with a fixed
  placeholder, or the Owner launches the run; state whether the transcript and shell history fall under "never
  logged".
- **r19 text:** C19 L550: "Command record: every command of the implementer during the STEP, kept in the journal";
  the run was the implementer's command.
- **r21 evidence [D]:** C21 L407, §F "Run (Pha 2)": the implementer prepares the command with `<OWNER_FOLDER>`; the
  Owner launches it in the Owner's own terminal and puts the folder in place of the placeholder there, "so that the
  path never reaches the implementer, its session transcript, the journal or the repository"; under P6 "never logged"
  also covers the Owner's shell history: "a terminal outside the Claude application, with history saving off for that
  session", attested at Pha 2. C21 L566 (C-5): the run command is recorded with the folder argument "only as the fixed
  placeholder `<OWNER_FOLDER>`". P21 L25 ("launched by the Owner") and L51. Both remedy alternatives are applied, and
  the transcript and shell-history question is answered.
- **Consistency checks:** FOLDER-PATH (C21 L81; L405) is unchanged and agrees with L407 and L566; P21 L35 item (7) and
  L51 agree; P6 (C21 L98; M21 L25) is applied identically in the contract and the plan.
- **Remaining gap:** none for the C-5 conflict that SA-6 states. Another contract rule, C-2, unchanged since C19 L547,
  can route the same folder path, and possibly a hash of the record, into evidence 17. It contradicts the claim of C21
  L407 that the path never reaches the repository. This is raised separately as SA-27 because it also has a hash
  aspect that SA-6 does not have.

## 3. New findings (raised only on evidence found while checking SA-1 to SA-6)

### SA-27 — The C-2 open record can write the Owner-only folder path, and a hash of the Owner-only records, into evidence 17

- **Where:** C21 L563 (C-2), with L81, L217–219, L228, L405, L407, L463–464; the same C-2 text in C19 L547.
- **Classification:** MATERIAL (an internal contradiction that forces a breach of Owner decisions: FOLDER-PATH, P6 and
  H2 / W-3). **Rule-4:** yes, on the hash aspect (data protection). The path aspect alone would follow the IR's reasoning
  for SA-6 (IR L243–245: rule-4 no).
- **Evidence [D]:**
  - C21 L563, C-2: "the script opens only the exact paths of §F (evidence 09 never among them; the Owner-only records
    for writing only) through one function that rejects any other path and records each opened path with its
    SHA-256"; the evidence it produces is "the open record in evidence 17".
  - Evidence 17 is a repository file (C21 L405: `docs/evidence/17-phase-3-intake/evidence.json`).
  - C21 L405 and L81 (FOLDER-PATH): the folder is "passed to the script as a command-line argument that is never logged
    and never stored in the repository". C21 L407: "the path never reaches … the journal or the repository".
  - C21 L218–219 (A.10 item (6), H2): "No hash of the record appears in evidence 17, `docs/17`, a manifest or the index
    of outside records". C21 L228 (A.10 item (8)): "The script writes the record and does not read it back or hash
    it". C21 L463–464 (§F.2 item 0) repeats this for both Owner-only records.
  - [V] OD-P3-110 item (3) (PP3 L586) keeps every statistic or fact "from the record" unpublished. A hash of the record
    in a published file would let anyone who can compute candidate content confirm it.
- **Failure scenario:** an implementation that follows C-2 writes the Owner's folder path into evidence 17, and, if it
  records a SHA-256 for write-opens, also a hash of each Owner-only record, which it can obtain only by reading the
  record back. One that follows FOLDER-PATH, H2 and A.10 item (8) leaves the open record incomplete, which weakens the
  I9 "allow-list and open-record check" (C21 L344). No text says which rule governs.
- **Proposed remedy:** state in C-2 that each Owner-only record is opened for writing through the function, but its
  entry in the open record holds only a fixed placeholder path (for example `<OWNER_FOLDER>/` and the record name) and
  the mark "write; no hash"; the SHA-256 of C-2 applies to read-opens only. Add a Pha 1 synthetic test that the open
  record never holds the folder argument, or a hash, for a write-open; mirror this in P21 Pha 1.

### SA-28 — I7 and AG-2 read as waiting on each other (OBSERVATION)

- **Where:** C21 L342 (I7: "BLOCKED without AG-2"; evaluated at "AG-2"), L318 (AG-2).
- **Classification:** OBSERVATION. **Rule-4:** no — the reading can only block, never pass.
- **Evidence [D]:** after the SA-1 change (b), AG-2 requires every gate whose point falls at or before AG-2 to be PASS
  (C21 L318), I7 included, while I7 is BLOCKED "without AG-2" (C21 L342, unchanged from C19 L337). The intended reading,
  that the Owner evaluates I7 within the AG-2 review before deciding the grant, is not stated.
- **Proposed remedy:** state that I7 is evaluated by the Owner at the AG-2 review, before the grant, and replace
  "BLOCKED without AG-2" with the condition that makes it BLOCKED (for example the four-level record or its evidence-13
  basis missing).

### SA-29 — The plan's pointer to the §U blockers omits U-22 (OBSERVATION)

- **Where:** P21 L110 ("blockers U-1 to U-21"); C21 L703 (U-22, new in r21 for SA-4 / P4); P21 L18 already names
  U-22.
- **Classification:** OBSERVATION. **Rule-4:** no — AG-0 itself names the condition (C21 L316).
- **Evidence [D]:** P21 L110 equals P19 L105; U-22 was added to the contract in r21 without updating this pointer.
- **Proposed remedy:** "U-1 to U-22".

## 4. Stop rule

The re-check order states that a finding on unauthorized access, data leakage, the Holdout or a breach of scope stops
the re-check at once. SA-27 was identified during the consistency check of SA-6, the last check of this re-check. It
concerns a possible publication, through evidence 17, of the Owner's folder path and of a hash of the Owner-only
records. The reviewer treats it, conservatively, as a finding on data leakage and stopped.

- After it was identified, one command was run. It confirmed the C-2 text and completed the SA-4 check that produced
  SA-29. Nothing else was checked, and this report was then written.
- The checks of SA-1 to SA-6 were complete when SA-27 was identified.
- No event of access, leakage or Holdout exposure occurred. SA-27 concerns the design of a candidate that authorizes
  nothing (C21 L3).
- [V] OD-P3-111 (PP3 L587) "applies to no other subject, finding or STEP", and its item (2)(a) allows drafting a
  candidate "to address SA-1 to SA-6". How SA-27 may be addressed is the Owner's decision.

## 5. Verdict

**Re-check verdict:** not all of SA-1 to SA-6 are resolved. **Not resolved: SA-5.** SA-1, SA-2, SA-3, SA-4 and SA-6 are
reported RESOLVED. Each stays open until the Owner closes it under OD-P3-107 item (4).

**Overall verdict for S-a: PASS WITH CONDITIONS**, on the same basis as the IR (IR L469–481).

- **Open MATERIAL findings:** SA-1 to SA-6 until closed by the Owner; of these, SA-5 is not resolved. New: SA-27.
- **Open rule-4 findings:** SA-1 to SA-5 until closed by the Owner (SA-5 not resolved); new: SA-27.
- **Conditions:** SA-5 and SA-27 are revised in a new candidate, reported resolved at a re-check in a fresh session, and
  closed by the Owner. SA-1 to SA-4 and SA-6 are closed only by the Owner. SA-28 and SA-29 are OBSERVATIONs, recorded in
  this report only (OD-P3-107 item (7)).
- **Round count:** this is the first ordinary targeted re-check of S-a. One ordinary re-check remains (C21 L591–593;
  OD-P3-107 item (1)). If a MATERIAL or rule-4 finding is still open after it, OD-P3-107 item (2) applies.
- Under C21 §U U-7 (L688), AG-0 needs no open MATERIAL or rule-4 finding. This verdict does not change that and is not
  a continuation decision.

**Unresolved questions for the Owner:**

1. SA-27: does it fall under OD-P3-107 item (3) and the stop rule of the re-check order, as the reviewer has applied
   it conservatively (§4)?
2. SA-27 lies outside the scope of OD-P3-111 (SA-1 to SA-6 only). Any drafting to address it needs the Owner's decision.
3. SA-5: which remedy, if any, the Owner chooses for G-a and G-b. Options 1 and 2 of §2 leave A.10 item (6) unchanged.
   The second variant of option 1 changes the U-21 G3 point.
4. SA-4: U-22 (DEC-055 (a) coverage of R-D8) stays OPEN and cannot be checked from the allowed sources.

Stop.
