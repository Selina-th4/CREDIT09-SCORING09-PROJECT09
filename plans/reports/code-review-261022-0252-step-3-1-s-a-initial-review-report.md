# S-a initial independent review — STEP 3.1 execution contract and STEP plan, candidate r19

| Item | Value |
|---|---|
| Subject | S-a (contract §H.1): `execution-contract-candidate-r19.md`, `execution-plan-candidate-r19.md`, and the plan rows OD-P3-109 and OD-P3-110 they rely on |
| Round | Initial independent review under OD-P3-107 item (1); fresh session; documents only |
| Date | 2026-10-22 |
| Reviewer conduct | No git command; no code, test, pipeline, notebook or Python; no subagent; no data, artifact, Holdout or forbidden file opened, searched or hashed |
| Outcome | Verdict and open-finding list in §7. This report closes, downgrades or unmarks nothing and makes no continuation decision |

Abbreviations: **C** = contract r19; **P** = STEP plan r19; **PP3** = `plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md`;
**PR** = `plans/260925-roadmap-phase-0-10/protocol-phase-3.md` (version 4); **J** = `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md`.
`C L123` means line 123 of C. **[V]** = verified by the reviewer against an authoritative file (PP3, PR, J), quoted by line.
**[D]** = a statement read in the r19 drafts, not verified unless a [V] item says so.

## 1. Inputs and integrity

| File | Expected SHA-256 | Computed | Lines |
|---|---|---|---|
| `~/CREDIT09-local-drafts/step31-draft-r19/execution-contract-candidate-r19.md` | `48202ec9a82973878f3035dd2a8b3b0a036548bd8b37bf6165ca6e820752b723` | MATCH | 707 |
| `~/CREDIT09-local-drafts/step31-draft-r19/execution-plan-candidate-r19.md` | `a41cf9be6b98fd76389d01c41daba015e0f3e78cab35ee4fa5d4e591194491a9` | MATCH | 105 |
| PP3 (authoritative) | `3c6e16e37f454fb1fa11e655b9fb09d7ac257dea487712c0664284aef079ed1e` | MATCH | 603 |
| PR (authoritative, version 4) | `d7fdef97a8d26084ae0fd760481760ecb81e08b14d4c4ace28ef43d8bc0d96e4` | MATCH | 1 397 |
| J (authoritative journal) | `4b03cebf0af0ff3506fea969a23a0c725e3236134c067b12ebe9e23d520e5019` | MATCH | 2 160 |

All five values were computed with `shasum -a 256` before any read and equal the full values given in the review brief.

## 2. Method notes and procedural deviations (disclosed)

1. **Reads slightly beyond the listed sections.** PP3 L1–37 (status, document control, §1), L113–126 (STEP 3.0 card) and
   L139–140 (STEP 3.2 heading) were read in the same window as PP3 §2–§5. PR §18.1 was read in full (L798–831), not only
   the rule; it holds the registered rule and retrieval metadata and, by its own text, no Development figure. PR L72–80
   and L96–101 were read as "parts that name STEP 3.1" (L77–78, L98). Nothing from these extra lines is relied upon except
   PP3 L8 (tag `phase2-closed` → `47432d6`) and PR L75–76 (fold indexing).
2. **Whole-file searches.** `grep` was run over the whole of PP3 and PR to locate headings, to count commit-ID mentions and
   to search the phrases "three repository" and `test_regression|real_seal_untouched|D-70`. Output was heading lines,
   counts, or matching lines inside the allowed sections (PP3 L85, L562; PR L1275). J was read only with `sed -n` inside
   L1891–1922 and L2140–2160.
3. **Utilities.** `cut`, `head`, `printf`, `for` and `cd` were used only to format the output of the allowed commands;
   `mkdir` created `review-s-a/` as the brief allows. The host shell hook (rtk) proxies commands; for one `grep` of PP3
   headings it stored a copy of the heading lines in its own log under `~/Library/Application Support/rtk/tee/`
   (heading text only).
4. **Host snapshot.** At session start the host application attached a repository-status snapshot (branch, untracked
   file names, recent commit subjects). It is not an allowed source and not a command of the reviewer; no finding
   relies on it.

## 3. Stop-rule check (OD-P3-107 item (3))

No finding reports an event of unauthorized access, data leakage, Holdout exposure or a breach of scope, and none
occurred during this review. SA-2 and SA-4 concern the **design** of Holdout-boundary controls in a candidate that
authorizes nothing (C L3: "NOT APPROVED — NOT AUTHORIZED FOR EXECUTION"). The reviewer did not treat them as item-(3)
events and completed the review. The Owner may read item (3) otherwise.

## 4. Summary of findings

| ID | Where | Class | Rule-4 | Short statement |
|---|---|---|---|---|
| SA-1 | C L311–315, L319–364 | MATERIAL | yes | No AG requires I1–I11 PASS; evaluation points of most gates live only in a draft matrix |
| SA-2 | C L339, L357, L518–523 | MATERIAL | yes | The S-1 check immediately before the Pha 2 run is not part of I9 |
| SA-3 | C L248, L338 | MATERIAL | yes | A.13 lists category-band counts and share classes as publishable; I8 PASS follows A.13 |
| SA-4 | C L99–102, L169–170, L331, L429–430, L497–498, L547 | MATERIAL | yes | I1/A.6/F.3 need the bytes of `splits.json` read by the intake code; R-D7 allows only `load_development` |
| SA-5 | C L342, L220–227, L362–363 | MATERIAL | yes | I12-a rests on the generator's own status; "nothing published" is checked before it can be |
| SA-6 | C L550, L79, L392 | MATERIAL | no | C-5 records every implementer command in the journal; FOLDER-PATH forbids the folder path in the repository |
| SA-7 | C L44, L390, L673, L704–705; P L30 | NON-MATERIAL | no | Code-unused check: AG-0 vs Pha 0, and the reads it needs are not granted |
| SA-8 | C L59, L211–219, L249–250, L343 | NON-MATERIAL | no | Three residual divergences in the one publication standard |
| SA-9 | PR L1240–1242, L1263–1265 | NON-MATERIAL | no | Protocol slot evidence cites A.6/A.7/A.4; r19 has the slots at A.9/A.10/A.11 |
| SA-10 | C L436 | NON-MATERIAL | no | R-C6 calls a module a D-70 module; J D-70 does not list it |
| SA-11 | C L368, L397 | NON-MATERIAL | no | Checklist item "tracked tree unchanged after the run" not executable under the git table |
| SA-12 | C L581–584; P L55 | NON-MATERIAL | no | §H records list omits "markings again" and its timing |
| SA-13 | C L81 | NON-MATERIAL | no | U-13 date label differs from OD-P3-109's source |
| SA-14 | C L191, L202 | NON-MATERIAL | no | Folds indexed 1–5 in A.10; protocol uses 0–4 |
| SA-15 | C L397 | NON-MATERIAL | no | Git-table negative sentence can be read as allowing unlisted commands |
| SA-16 | C L35, L66–67, L94, L303–304; P L7, L76 | OBSERVATION | no | Commit IDs not verifiable from the allowed sources |
| SA-17 | C L321–327, L618–630 | OBSERVATION | no | Exit-code notes for the Pha 1 proofs |
| SA-18 | C L341 | OBSERVATION | no | I11 verification should record per-node outcomes |
| SA-19 | C L248, L497–499 | OBSERVATION | no | Basis for publishing recomputed membership hashes not stated |
| SA-20 | C L337, L427 | OBSERVATION | no | I7 vs R-D4 on evidence-13 values |
| SA-21 | C L185–203 | OBSERVATION | no | A.10 definitions: unused bands; reserved-token raw values |
| SA-22 | C L221–222 | OBSERVATION | no | The implementer's records folder path would sit in repository code |
| SA-23 | C L256–278; PR L1270 | OBSERVATION | no | A.14 evidence vs the evidence the protocol allows for UD-63 |
| SA-24 | C L432–436 | OBSERVATION | no | "—" cells in §F.1 rely on the common rules without saying so |
| SA-25 | C L311, L393, L646–647, L652; P L38, L68–74 | OBSERVATION | no | Small plan–contract mismatches |
| SA-26 | various | OBSERVATION | no | Stale or unverifiable sentences (list) |

## 5. Checklist results

1. **Base and rows.** [V] OD-P3-107 to OD-P3-110 exist at PP3 L583–586. [V] The contract's I12-a / I12-b / combination
   text (C L342–347) matches OD-P3-109 (PP3 L585). [V] C §0 L59, L80, §C L315 and §D L343 match OD-P3-110 items (1) to
   (3) and (5) (PP3 L586), with the residual points of SA-8. The commit IDs cannot be checked from the allowed sources
   (SA-16). The U-13 date label differs (SA-13).
2. **Re-alignment.** [V] Checked against PP3 L429 (OD-P3-3), L431 (OD-P3-5), L455 (OD-P3-29), L470 (OD-P3-39), L473
   (OD-P3-42), L476 (OD-P3-45), L479 (OD-P3-48), L480 (OD-P3-49), L484 (OD-P3-53), L495 (OD-P3-59), L505 (OD-P3-64), L534
   (OD-P3-81), L542 (OD-P3-89), L546 (OD-P3-93), L568 (OD-P3-104), L569–570 (OD-P3-105, 106), L583–586. No contradiction
   found except SA-7 (OD-P3-29), SA-12 (OD-P3-108), SA-5 and SA-8 (OD-P3-109/110). The STEP 3.1 card note (PP3 L137)
   asks for re-alignment with OD-P3-30 to OD-P3-72 before AG-0; C §B item 9 (L305) claims it through OD-P3-110. The
   protocol slot references diverge (SA-9).
3. **Gates I1 to I12.** PENDING rule (C L352–356), "I12-a never stands in for I12-b" (L347) and the I12 three-way rule
   (L345–347) are present and match OD-P3-109. Gaps: SA-1 (evaluation points; no AG requires I1–I11 PASS), SA-2 (I9),
   SA-5 (I12-a status basis).
4. **I11 scope.** Every node ID required; BLOCKED or not run never counts (L341, L375, L707). The `tests/test_regression.py`
   basis is stated (L377, L707) and is not "because BLOCKED". [V] OD-P3-3 (PP3 L429): "no full suite in 3.1; first full
   suite in 3.2 after a safety review". [V] The D-70 statement of C L377 is correct: J L1901–1907 lists seven modules
   with `real_seal_untouched` — `tests/test_application.py`, `tests/test_assemble.py`, `tests/test_bureau.py`,
   `tests/test_installments.py`, `tests/test_pos_card.py`, `tests/test_previous.py`, `tests/test_holdout_seal.py` —
   and not `tests/test_regression.py`. See SA-10, SA-18.
5. **Holdout protection.** A.5 (b) wording (C L132–136), J-2 (L490–512), the Owner-run seal checks (L516–533) and the
   Owner-only records (A.10, A.14) keep the Holdout and its size out of every output named. [V] Consistent with
   OD-P3-89 (PP3 L542) and PR §22 (L1228–1233). Gaps: SA-2, SA-4; see also SA-6, SA-19, SA-22.
6. **Publication standard.** SA-3 (A.13 / I8), SA-8 (UD-18 row vs I12-b branch (1); OD-P3-109 vs OD-P3-110 (1);
   `docs/17` missing from A.10 (6)).
7. **Exit codes.** P1, E1, no help option in the run mode, interface cases, U17-MODES and "an exit code never sets a
   gate status" are present (C L321–327, L618–630). Notes only: SA-17.
8. **Permissions and git.** §F.1 has scope, Pha, read method, never-output and stop columns for R-D1 to R-C6. Gaps:
   SA-4 (byte reads not covered), SA-7 (reads for the code check), SA-11, SA-15, SA-24. The git table names exact paths
   only and requires `-U0` for diffs (L397).
9. **Reviews and records.** S-a and S-b named in advance (L571–573); OD-P3-107 round limit (L575–577); OD-P3-108 records
   (L581–584) with SA-12.
10. **Plan against contract.** Order (P L16–22 vs C §C), Pha content, S-1 schedule (P L20, L46 vs C L518–520), files and
    commits (P L68–78 vs C L392–393, §R) agree, apart from SA-2 (I9 omits the pre-run S-1), SA-7 (point of the code
    check) and SA-25.
11. **Stale or unverifiable text.** SA-16, SA-26.

## 6. Findings

### SA-1 — Gate completion and evaluation points are not fixed in the contract

- **Where:** C L311–315 (§C), L319–327, L350–364; P L63.
- **Classification:** MATERIAL. **Rule-4:** yes (false PASS).
- **Evidence:**
  - [D] C L315, AG-4: "Not granted while I12 is not PASS". AG-2 (L313) and AG-4 name no other gate. A search of both
    drafts for "every gate", "all gates" and "STEP PASS" finds only C L323–324, which concerns the exit code ("0 is
    never a STEP PASS or a gate grant").
  - [D] C L351: "Each gate, or each part of a gate, has an evaluation point
    (`step31-draft-r12/f15-gate-lifecycle-matrix-r12.md`)". C L361: "Points L-1 to L-9 of the matrix are decided as §0
    records". C L364: "The lifecycle matrix of the drafts informed this decision and is not a source of its own".
  - [D] The contract itself states points only for I3 (a)/(b), I9, I7 (L357–358) and I12-a / I12-b (L362–363). None is
    stated for I1, I2, I4, I5, I6, I8, I10 or I11.
  - [V] OD-P3-109 (PP3 L585): "Each part is PASS, FAIL or BLOCKED under the rules of the STEP 3.1 contract". PP3 §3 rule 4
    (L82–83): "Each contract fixes in advance the order of implementation, tests, review, recording and commit."
- **Failure scenario:** a gate whose point is not fixed in the contract can stay PENDING (L352). PENDING is neither FAIL
  nor BLOCKED, so the stop rule (L325–327, L355) does not fire, and AG-2 / AG-4 check nothing but I12. I10 and I11, for
  example, are placed in Pha 2 by the plan (P L46) but have no point in the contract. The overall status of a multi-part
  gate (I3, I9, I12) while one part is PASS and another PENDING is also not stated.
- **Proposed remedy:** (a) copy the decided evaluation points (L-1 to L-9 as decided, with L-4 (b) and L-7) into §D as an
  "Evaluated at" column for every gate and part, so the contract no longer depends on the r12 draft; (b) add to AG-2
  "every gate and part due by the end of Pha 2 is PASS" and to AG-4 "every gate and part I1 to I12 is PASS at its point,
  none PENDING"; (c) state that a gate whose point has passed without a result is BLOCKED; (d) state the overall status
  of a multi-part gate while a part is PENDING.

### SA-2 — The S-1 check immediately before the Pha 2 run is not part of I9

- **Where:** C L63, L339, L357, L429, L518–525, L610; P L20, L46.
- **Classification:** MATERIAL. **Rule-4:** yes (data protection, the Holdout included; false PASS of I9).
- **Evidence:**
  - [D] C §0 L63 (D5 replaced, Owner 2026-10-22): "S-1 immediately before and immediately after the Pha 2 run". §G.1
    L518–520 says the same. L523: "If the check immediately before the run fails: the run does not start, and the
    finding goes to the Owner (§Q)".
  - [D] C L339, I9 PASS: "the Owner's seal check of §G.1 is recorded at Pha 0, after the Pha 2 run and at closure";
    BLOCKED "when the seal check is missing". C L357: "I9 at Pha 0, after the Pha 2 run, at closure".
  - [D] §Q (L610) covers "a failed Owner seal check immediately before or after the Pha 2 run", not a missing one.
    R-D6 (L429) lists the pre-run S-1 as a condition of the grant, but no gate records it.
  - [V] OD-P3-89 (PP3 L542): "a seal-check requirement for a later STEP is introduced only through that STEP's authorized
    contract process"; the contract is the only place this requirement can be enforced.
- **Failure scenario:** if the pre-run S-1 is not performed or not recorded, I9 can still be PASS on the other three
  checks, and the only data-reading window is checked at one end only. A failed pre-run S-1 has no stated I9 status.
- **Proposed remedy:** add "immediately before the Pha 2 run" to the I9 PASS rule and to its parts (L339, L357); state that
  a missing pre-run S-1 makes I9 BLOCKED and the run does not start, and that a failed one sets I9 to the status the
  Owner chooses (FAIL or BLOCKED) with a §Q stop; mirror the wording in P Pha 2.

### SA-3 — A.13 lists category-band counts and share classes as publishable, and I8 follows A.13

- **Where:** C L248, L338, L185–190, L211–216, L249–250.
- **Classification:** MATERIAL. **Rule-4:** yes (data protection; false PASS of I8).
- **Evidence:**
  - [D] C L248: "Published: only rates, shares, category-band counts, coarse share classes and hashes." C L338, I8 PASS:
    "only the A.13 kinds published"; verified by "a test rejects count fields, unrounded shares and per-category counts".
  - [D] C L185: "(1) Internal bands, never published." L190: "The band assignments exist only in memory during the run and
    are never written, printed or logged." L249–250: "A.10 and A.14 …: nothing published".
  - [V] OD-P3-110 item (3) (PP3 L586): "No statistic, category, count, share or predictor-level fact from the record is
    published, quoted in a decision row or reported unless and until the Owner has recorded an assessment …".
  - [V] UD-18 (PP3 L390): the category-evidence form is "bands < 10, 10–49, 50–99, 100–499, ≥ 500; share classes", that
    is, the kinds A.13 still lists. PR §22 (L1228–1233) does not list either kind.
- **Failure scenario:** the I8 PASS rule literally admits a category-band count or a share class, and the I8 test as
  described need not reject a field that A.13 allows. A publication that A.10 and OD-P3-110 forbid could pass I8.
- **Proposed remedy:** remove "category-band counts" and "coarse share classes" from A.13, or qualify them ("none derived
  from category frequencies, A.10 or A.14"); define the I8 schema as an allow-list of field names; add a synthetic test
  in which any band or share-class field makes I8 FAIL.

### SA-4 — Byte-level hashing of `splits.json` (and of the feature table) is not covered by R-D7 / R-D6

- **Where:** C L99–102 (A.1), L126–127 (A.5), L169–170 (A.6), L331 (I1), L333 (I3), L388, L429 (R-D6), L430 (R-D7),
  L485–486 (F.2 item 11), L497–498 (F.3 step 1), L547 (C-2).
- **Classification:** MATERIAL. **Rule-4:** yes (data protection, the Holdout included: the read path of a file that holds
  the Holdout row count and the `holdout_ids` SHA-256).
- **Evidence:**
  - [D] A.1 and I1 require "the three SHA-256 equal evidence 16", one of them `artifacts/splits.json` (L102, L331). A.6
    (L169–170) and F.3 step 1 (L497–498) have the run write "the SHA-256 of `splits.json`". The intake code must
    therefore read every byte of `splits.json`.
  - [D] R-D7 (L430): scope "the Development IDs and folds that `load_development` returns"; read method "only through
    `load_development`, as integrity-class access under Q-N1 (A.5); never parsed by the intake code". A.5 (L126–127):
    "never parsed by the intake code". The Q-N1 conditions (a) to (f) govern `load_development` only.
  - [D] C-2 (L547) opens "the exact paths of §F" and "records each opened path with its SHA-256"; §F (L388) lists
    `artifacts/splits.json` "through `splits.load_development` only". C L124–125 and §0 L69: `splits.json` holds the
    Holdout row count and the `holdout_ids` SHA-256.
  - [D] R-D6 (L429): scope "once; only the columns that §A needs", whereas a file SHA-256 reads all bytes of all columns.
    F.2 item 11 (L485–486) takes byte hashing out of the JSON rule but grants nothing.
- **Failure scenario:** either the script opens `splits.json` through C-2 to hash it — a read outside R-D7's method and
  outside the Q-N1 conditions, which C-2 and §F L388 appear to allow — or I1 and the hash part of I3 cannot be computed
  and are BLOCKED by design. The text supports both readings.
- **Proposed remedy:** add an explicit permission line for a byte-only SHA-256 of `artifacts/splits.json` and of the
  feature table by the C-2 function: streamed, no decode or parse, no buffer kept, no output but the hash; state that
  Q-N1 (a) and (c) apply to it; widen R-D6's scope accordingly. Alternatively, have the Owner compute the `splits.json`
  hash under a J-2-like procedure and drop it from the script.

### SA-5 — I12-a rests on the generator's own status, and "nothing published" is judged before it can be

- **Where:** C L214–215, L220–227, L342, L353, L362–363.
- **Classification:** MATERIAL. **Rule-4:** yes (false PASS of I12-a, then of I12-b through OD-P3-110 item (2)(a), then
  of AG-4).
- **Evidence:**
  - [D] C L342, I12-a verified by: "the generator's schema-check result; the status in evidence 17". A.10 (7) (L223–224):
    "On success the console shows only that A.10 was recorded". A.10 (8) (L225–227): the script does not read the record
    back or hash it; the implementer never opens it. Evidence 17 holds "only the status 'A.10: recorded in the
    Owner-only record'" (L214–215). No independent check that the file exists, was created once and lies outside the
    repository is provided, and the schema-check result is not recorded anywhere but in that status.
  - [V] OD-P3-109 (PP3 L585): I12-a is PASS "only when that evidence has been written once to a record outside the
    repository …, the contract's schema check of that record has passed and nothing of the record has been published";
    "a status line alone makes neither part PASS".
  - [D] I12-a's point is "at the Pha 2 run, when the A.10 generator writes the Owner-only record" (L362–363), before
    evidence 17 and `docs/17` are complete; a status never returns to PENDING (L353) and no rule revises a PASS. A later
    publication is an I8 FAIL (L342) while I12-a stays recorded PASS.
- **Failure scenario:** a defect that writes the status without a valid record (or to an unexpected place) gives I12-a
  PASS on a status line; I12-b then passes on I12-a plus the fixed statement.
- **Proposed remedy:** (a) record the schema-check and write results as fixed structured fields in evidence 17, written by
  code, with no hash and no path; (b) add an Owner-attested check after the run, without opening the record, that the
  file exists under its approved name in the Owner's folder outside the repository, recorded with its date (as OD-P3-59,
  PP3 L495, provides for Owner-attested statements); (c) evaluate the "nothing published" condition after evidence 17 and
  `docs/17` are written, or state that I12-a becomes FAIL or BLOCKED if I8 finds a publication from the record.

### SA-6 — C-5 command record versus FOLDER-PATH

- **Where:** C L79, L392, L429, L550; P L30 item (7), L46.
- **Classification:** MATERIAL (an internal contradiction that forces a breach of an Owner decision). **Rule-4:** no — the
  path holds none of the record's content, and A.10 (8) (L228–229) says "only the custody of the record protects its
  content"; a path grants no access. The Owner may mark it.
- **Evidence:**
  - [D] C L79 and L392: the Owner-only folder is "passed to the script as a command-line argument, never logged and never
    stored in the repository (FOLDER-PATH)".
  - [D] C L550, C-5: "Command record: every command of the implementer during the STEP, kept in the journal". The journal
    is a repository file (L393). The Pha 2 run is the implementer's command (L429: "the script only"), and it carries the
    folder argument.
  - The session transcript and shell history also keep the argument; "never logged" does not say whether they are
    covered.
- **Failure scenario:** following C-5 stores the Owner-only folder path in the repository; following FOLDER-PATH leaves
  C-5 incomplete.
- **Proposed remedy:** C-5 records the run command with the folder argument replaced by a fixed placeholder, or the Owner
  launches the Pha 2 run; state whether the transcript and shell history fall under "never logged".

### SA-7 — Code-unused check: its point and the reads it needs

- **Where:** C L44, L390, L400–436, L673, L704–705; P L30 action (3).
- **Classification:** NON-MATERIAL. **Rule-4:** no.
- **Evidence:**
  - [D] C L44: "re-checked at AG-0 without the decision record or its copy", in "the plan, the protocol, the STEP 3.0
    files, the review report, the journal". P L30 action (3) places the check at Pha 0, after AG-0. U-8 (L673) and §V
    (L704–705): the `OD31-n` rows are written at AG-0.
  - [D] C L390 always allows only "this contract and plan; the PHASE 3 plan; the protocol". The journal, the STEP 3.0
    contract and plan and the review report appear neither there nor in §F.1.
  - [V] OD-P3-29 (PP3 L455): "`OD31-n` for STEP 3.1 if preflight confirms the code is unused".
- **Why NON-MATERIAL:** the common stop rule (L419: "a read beyond the granted scope would be needed: stop and request
  it") makes the gap fail safe; the rows can only be delayed.
- **Proposed remedy:** fix one point for the check, before the rows are written; add the journal, the STEP 3.0 contract
  and plan and the review report to the reads allowed for this search (code prefix only); state the residual limit that
  the decision record is not searched (as UD-52, PP3 L405, does for `OD-P3-`).

### SA-8 — Publication standard: three residual divergences

- **Where:** C L59, L211–219, L249–250, L343; PP3 L585–586.
- **Classification:** NON-MATERIAL. **Rule-4:** no — each divergence can only block, never publish or pass.
- **Evidence:**
  - (a) [D] UD-18 row (C L59): "nothing is published in STEP 3.1, and the assessment method (A1-METHOD) is DEFERRED";
    A.13 (L249–250): "nothing published". I12-b (L343) still offers a first branch, PASS when "published in evidence 17
    and `docs/17` because the Owner has recorded an assessment …", and A.10 (6) (L211) opens with "Unless and until …".
  - (b) [V] OD-P3-109 (PP3 L585) makes I12-a PASS only when "nothing of the record has been published", and I12 needs both
    parts; a publication under OD-P3-110 item (1) (PP3 L586) can therefore never give I12 PASS. This is a latent
    conflict between two committed rows, not triggered in STEP 3.1 because nothing is published.
  - (c) [D] A.10 (6) (L216–218): "evidence 17 also states that the evidence was recorded …" — `docs/17` is not named,
    while [V] OD-P3-110 (2)(b) and C I12-b (L343) require "evidence 17 and `docs/17`". L214 says evidence 17 "holds only
    the status", and L216–217 then adds a further statement.
- **Proposed remedy:** state in I12-b that its first branch is not available in STEP 3.1 (UD-18 row); name evidence 17 and
  `docs/17` in A.10 (6) and replace "holds only the status" with the full fixed statement; record the OD-P3-109 / OD-P3-110
  (1) interaction for the Owner, since any later publication would need a new row.

### SA-9 — Protocol slot references to STEP 3.1 A-items use a different numbering

- **Where:** PR L1240–1242 (§23), L1263–1265 (§25); C L116, L160, L175, L179, L181, L245.
- **Classification:** NON-MATERIAL. **Rule-4:** no.
- **Evidence:**
  - [V] PR §23: S2 evidence "STEP 3.1 A.6", S3 "STEP 3.1 A.7", S4 "STEP 3.1 A.4"; §25 UD-14 to UD-16 the same.
  - [D] In C r19, A.4 is the EXT_SOURCE lineage (L116), A.6 identifier consistency (L160), A.7 the §J obligations
    (L175); the slots are at A.9 (S2, L179), A.10 (S3, L181) and A.11 (S4, L245). C L179 ("As in the revision-5 draft
    §A.6") suggests the protocol follows the revision-5 numbering. C gives no mapping.
- **Why NON-MATERIAL:** C names the slots and UD codes at A.9 to A.11, so the mapping can be recovered.
- **Proposed remedy:** add a mapping note to C (protocol §23/§25 "A.6 / A.7 / A.4" = r19 A.9 / A.10 / A.11); carry the
  correction to the next protocol amendment (the UD-63 amendment before the STEP 3.2 contract, PP3 L568).

### SA-10 — R-C6 calls a module a D-70 module without basis

- **Where:** C L436; L377, L382.
- **Classification:** NON-MATERIAL. **Rule-4:** no.
- **Evidence:** [D] C L436, R-C6 read method: "never run and never imported (§E: D-70 module)". [D] C L377: D-70 "does not
  list it among the seven modules". [V] J L1901–1907 lists seven test modules with `real_seal_untouched`; neither
  `tests/test_regression.py` nor `src/pipeline/regression.py` is among them. The rule itself (never run, never imported)
  stays conservative.
- **Proposed remedy:** replace "(§E: D-70 module)" with the actual basis, e.g. "(not in the run scope, U-20; not
  imported)".

### SA-11 — "Tracked tree and file list unchanged after the run" cannot be done under the git table

- **Where:** C L368, L397; PP3 L312–316, L479.
- **Classification:** NON-MATERIAL. **Rule-4:** no — an incomplete proof leaves the test BLOCKED.
- **Evidence:** [V] PP3 §11 item 5 (L316) ends with "tracked tree and file list unchanged after the run"; [D] C §E (L368)
  adopts the eight items unchanged. [D] The git table (L397) allows `git status --porcelain -- <exact files>` only at
  "Pha 0, before each commit proposal, after each Owner commit". [V] OD-P3-48 (PP3 L479): the implementer "never states
  that the whole tree is clean; the whole-tree state is the Owner's to confirm".
- **Proposed remedy:** add a git-table point "after each test run" on the exact STEP files; assign the whole-tree
  confirmation to the Owner, recorded as Owner-attested (OD-P3-59).

### SA-12 — §H records list omits "markings again"

- **Where:** C L581–584; P L55; PP3 L584.
- **Classification:** NON-MATERIAL. **Rule-4:** no.
- **Evidence:** [V] OD-P3-108 (PP3 L584) lists "downgrades; mark removals; markings again; decisions not to mark again;
  continuation decisions, with any lifting of a stop under item (2); NON-MATERIAL findings; and re-check orders with
  their reasons", and states that the entry recording a marking again "is committed afterwards, as a trail only".
  [D] C L581–584 omits "markings again" and "with any lifting of a stop", and requires every entry "before the step it
  affects".
- **Proposed remedy:** cite OD-P3-108's list and its timing exception verbatim or by reference, in C §H and P Pha 3.

### SA-13 — Date label of U-13

- **Where:** C L81 (also L6, history).
- **Classification:** NON-MATERIAL. **Rule-4:** no.
- **Evidence:** [V] OD-P3-109 source (PP3 L585): "Owner decision (U-13, reading (2)) confirmed on 2026-10-22; the date of
  the first decision is not recorded". [D] C L81: "U-13 decided: reading (2) (Owner, 2026-10-22)". The W10 label (C
  L25–26) is not applied. (U-12 at C L80 agrees with OD-P3-110's source.)
- **Proposed remedy:** apply the W10 label to U-13.

### SA-14 — Fold index range

- **Where:** C L191, L202; PR L75–76.
- **Classification:** NON-MATERIAL. **Rule-4:** no — M(t) and S(t) do not depend on fold labels; only the optional
  per-fold counts (L207) carry them.
- **Evidence:** [V] PR §4 (L75–76): "folds k = 0 … 4". [D] C A.10 (2) (L191): "a fold-train F_k (k = 1 to 5)".
- **Proposed remedy:** use k = 0 … 4, as in PR §4 and `splits.json`.

### SA-15 — Git-table negative sentence

- **Where:** C L397; J L2156–2157; PP3 L570.
- **Classification:** NON-MATERIAL. **Rule-4:** no — other clauses (L394, L426) still forbid reading the forbidden files.
- **Evidence:** [D] C L397: "No `git status`, `git ls-files`, `git grep` or `git log` without an exact file path; no
  directory pathspec; no wildcard". Read alone, it can be taken to allow `git ls-files`, `git grep` or `git log` with an
  exact path, none of which is in the table; `git grep` on a path reads file content. [V] SC-2 remediation (J
  L2156–2157): "from AG-0, only the git table of the STEP 3.1 contract §F"; OD-P3-106 (PP3 L570): "git commands only
  from the contract table of each STEP, on exact paths".
- **Proposed remedy:** "Only the commands listed above, at the points listed; any other git command, with or without a
  path, is outside the table."

### SA-16 — Commit IDs not verifiable from the allowed sources (OBSERVATION)

C L4, L35, L66–67, L94, L303–304 and P L7, L12, L63, L76 cite `e1a9495…`, `0a20b15…`, `a47f45c…`, `36437ce…`,
`2ba5d8f…` and `428f241`. [V] PP3 §16.7 (L583–586) holds the rows with the texts the contract cites, but no row carries
a commit ID. [V] PP3 §17 (L592–593) confirms protocol version 4 at `42b080e…` with SHA-256 `d7fdef97…`; PP3 L8 confirms
`phase2-closed` → `47432d6`. [V] J L2159–2160 confirms SC-2 "from that commit, closed as a MATERIAL deviation with an
accepted residual risk", without the ID. The other IDs are UNVERIFIABLE by S-a; C L35 says they were verified by an
Owner-granted check [D].

### SA-17 — Exit-code notes for the Pha 1 proofs (OBSERVATION)

(1) [DERIVED from general Python library behaviour; not checked on this machine] `argparse` by default adds `-h/--help`,
which exits 0, and exits with status 2 on an invalid argument by raising `SystemExit`, a `BaseException`. A top-level
guard that catches only `Exception` would let an invalid argument exit 2 (the BLOCKED code) instead of 3 (C L623), and
`--help` exit 0 (contrary to L628). (2) E1 (L322) applies to errors "after the run starts", while L623 sends an invalid
argument to 3; whether parsing counts as "after the run starts" is not defined. (3) A C-2 rejection is a §Q stop (L598)
and an I9 FAIL (L339) and raises; whether it ends as 3, 1 or 2, and how the stop record shows I9 FAIL when the guard
records "the exception class only" (L624), is not stated. Exit codes never set a gate status (L324), so this is no
false-PASS path.

### SA-18 — I11 verification record (OBSERVATION)

C L341 verifies I11 by "the exact command; exit code and summary line in the journal". Recording each node's outcome
(for example a per-test short summary or a JUnit XML) and matching it to the node list would show directly that every
node ran and passed, and that no node was skipped (a skip is "not run", L-7). [V] PP3 §11 item 4 (L310–311), written for
the runner: "Results are classified from structured records, never from matching formatted message strings".

### SA-19 — Publication of the recomputed membership hashes (OBSERVATION)

C L248 publishes "hashes", and F.3 step 1 (L497–499) writes the recomputed `development_ids` and `fold_assignment`
hashes to evidence 17. Under A-1 (C L59: rebuilding Holdout membership from public raw data is "treated as possible"), a
published Development-ID hash lets a third party confirm a rebuilt Development set. The contract does not state the basis
for publishing them (for example, whether the same values are already published in evidence 09, which S-a did not
read). [V] PR §22 (L1228–1233) concerns the Holdout size, not membership.

### SA-20 — I7 versus R-D4 on evidence-13 values (OBSERVATION)

C L337, I7 verified by "evidence 13 values with their keys and the evidence 13 hash"; C L427, R-D4 never-output: "the
values as counts in any report (A.12 records them at four levels)". Whether evidence 17 holds the evidence-13 values is
unclear. The "four levels" are defined only in the revision-5 draft §A.8 (C L246), which S-a cannot check.

### SA-21 — A.10 definitions (OBSERVATION)

(1) A.10 (1) (L185–190) computes band assignments that no later item uses: M(t) and S(t) use the thresholds t
(L191–203). (2) L189–190 says "`__RARE__` and `__UNKNOWN__` are not raw categories" but is silent on `__MISSING__` and on
a raw value equal to a reserved token (the UD-19 case, L239–243; [V] PR §6.1 step 1, L165–166, makes such a value an
error in the STEP 3.2 normaliser). Whether A.10 counts such a value as a category is not stated.

### SA-22 — The implementer's records folder in code (OBSERVATION)

A.10 (7) (C L221–222) refuses a target "inside the implementer's records folder". To check this, the script needs that
folder's path; written into the script, it enters the repository. It could be passed as an argument, like the Owner's
folder.

### SA-23 — A.14 evidence versus the evidence the protocol allows for UD-63 (OBSERVATION)

[V] PR §25 UD-63 (L1270), evidence allowed: "STEP 3.1 evidence on the frozen contract; never validation or Holdout rows".
[D] A.14 (C L262–264) counts, per fold-train, the predictors in the three cases from data values; C L276–278 says it
"cannot reopen OD-P3-93" and that the decision rests on the frozen contract. Whether the Owner's UD-63 decision may draw
on A.14 is not stated; if it may, the protocol's evidence list differs.

### SA-24 — "—" cells in §F.1 (OBSERVATION)

R-C2, R-C4, R-C5 and R-C6 show "—" under "Never output", and R-C3 and R-C5 under item-specific stop conditions (C
L432–436). The common rules (L409–420) apply to every item, but the table does not say that they fill those cells.

### SA-25 — Small plan–contract mismatches (OBSERVATION)

(1) C §F "Modify" (L393) allows new `OD-P3-n` rows in PP3; P §4 (L68–74) has no Pha or commit for them; C §S (L646–647)
places them "after this STEP". (2) P L38 takes its test cases from "contract §G of the revision-5 draft, not read for
r17", a source S-a cannot check. (3) C §T (L652) says "two independent reviews", while each subject may have up to three
rounds (L575). (4) AG-0 (L311) allows "Pha 0 and Pha 1 (code and synthetic tests …)", while tests run only after AG-1
(L375; P L46); "synthetic tests" at AG-0 means writing them, which could be said.

### SA-26 — Stale or unverifiable sentences (OBSERVATION)

| Location | Sentence or source | Status for S-a |
|---|---|---|
| C L4–15 | revision history, earlier draft files and their SHA-256 | history; unverifiable |
| C L35 | HEAD "verified by the Owner-granted check of 2026-10-22" | unverifiable (SA-16) |
| C L40 | "DECs applied … as the PHASE 3 plan and the protocol state them" | each DEC's content not checkable (decision record not readable) |
| C L44 | "found unused at HEAD `428f241` in … the Desktop copy" | historical; unverifiable |
| C L77–78 | `step31-draft-r5/records-management-proposal.md`; `outside-records-index-draft.md` | unverifiable |
| C L109 | "The revision-19 drafts expect …" | ambiguous: "revision 19" also names this candidate; PP3 L26 calls the STEP 3.0 analysis drafts "revision 19"; values unverifiable here |
| C L122–125, L156–158, L166–167 | STEP 2.2 contract §F/§G/§H/§J/§L, "design level" (`step31-draft-r3/r-d8b-read-log.md`) | unverifiable |
| C L177, L179, L246 | revision-5 draft §A.5, §A.6, §A.8 | unverifiable |
| C L233, L236 | `step31-draft-r7/privacy-leakage-review-r7.md`; `step31-draft-r9/channel-11-step-3-2-r9.md` | unverifiable |
| C L277–278 | "the decision memo recommends a rule that does not depend on it" | unverifiable |
| C L280 | "UNVERIFIED for `docs/16` §J, which is not read" | true before AG-0; becomes stale once R-D1 (L424) is granted, when the check can be made at Pha 1 |
| C L351 | `step31-draft-r12/f15-gate-lifecycle-matrix-r12.md` | relied upon; unverifiable (SA-1) |
| C L368 | "the eight items of the PHASE 3 plan §11 item 5" | VERIFIED: PP3 L312–316 lists eight items |
| C L377 | D-70 lists seven modules, not `tests/test_regression.py` | VERIFIED: J L1901–1907 |
| C L380, L707 | "three repository tests" not defined in the plan, the protocol, the STEP 3.0 contract and plan or the journal entry D-70 | VERIFIED for PP3 (phrase only at L85), PR (no match) and J L1891–1922 (no mention); UNVERIFIABLE for the STEP 3.0 contract and plan |
| C L492–495 | F.3 copied from `step31-draft-r6/final-wording-for-owner-review.md` §3.2, lines 211–226, SHA-256 `bda337ca…b88c`; `step31-draft-r10/j2-procedure-r10.md` | unverifiable |
| C L654 | "Owner decision Q4, 2026-10-20" | unverifiable |
| C L94; P L63 | SC-2 closed from `2ba5d8f…` | text VERIFIED (J L2159–2160); commit ID unverifiable |
| P L83–85 | "The Owner's backward plan of 2026-10-22 targets the STEP 3.1 closure around 27–31 October 2026" | unverifiable |

## 7. Verdict

**PASS WITH CONDITIONS.** Precedent for this verdict with open MATERIAL findings: [V] PP3 L556 and L562–563 (the protocol
version 1 review, verdict PASS WITH CONDITIONS, with findings F-01 to F-03 later handled by amendment and Owner
decision).

**Open MATERIAL findings:** SA-1, SA-2, SA-3, SA-4, SA-5, SA-6.

**Open rule-4 findings:** SA-1, SA-2, SA-3, SA-4, SA-5 (each classified MATERIAL under OD-P3-107 item (4)).

**Conditions:** each MATERIAL and rule-4 finding is revised in a new candidate, reported resolved at a targeted re-check
in a fresh session (OD-P3-107 item (1)), and closed by the Owner (item (4)). NON-MATERIAL findings SA-7 to SA-15 are
recorded with their destination as the Owner decides (item (7); OD-P3-108). Observations SA-16 to SA-26 are recorded in
this report only. Under C §U U-7 (L672), AG-0 requires no open MATERIAL or rule-4 finding; this verdict does not change
that and is not a continuation decision.

**Unresolved questions for the Owner:**
1. Does OD-P3-107 item (3) ("a finding about … the Holdout") cover design findings such as SA-2 and SA-4? The reviewer
   read it as covering events and did not stop (§3).
2. SA-4: should the intake code hash `splits.json` at all, or should the Owner compute that hash?
3. SA-19: are the recomputed membership hashes already published elsewhere in the repository (evidence 09)?

Stop.
