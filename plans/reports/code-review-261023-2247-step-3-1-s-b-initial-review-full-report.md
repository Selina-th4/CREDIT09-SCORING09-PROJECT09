# STEP 3.1 — Subject S-b: initial independent review (full report, outside the repository)

- **Subject:** S-b, the outputs of STEP 3.1 (contract §H.1, §H.2): `scripts/phase3_intake.py`,
  `tests/test_phase3_intake.py`, `docs/evidence/17-phase-3-intake/evidence.json` (evidence 17),
  `docs/17-phase-3-intake.md` (`docs/17`).
- **Round:** the initial review under OD-P3-107 item (1), held in a fresh session on 2026-10-23 (from about 22:47 +07).
  The reviewer wrote none of the files reviewed.
- **HEAD:** `618bcf3c7925bd294c8314bc9b83acc8df003adb`, at the start and at the end of the review.
- **Report form:** option C (Owner decision of 22:16 +07): this full report outside the repository, and
  `official-version-draft.md` beside it for `plans/reports/` after the Owner accepts it.

## 1. Verdict

**PASS WITH CONDITIONS.**

| Classification | Count | IDs |
|---|---|---|
| MATERIAL | 1 | SB-1 |
| NON-MATERIAL | 3 | SB-2, SB-3, SB-4 |
| OBSERVATION | 4 | SB-5, SB-6, SB-7, SB-8 |
| Rule-4 findings | 1 | SB-1 |

Conditions (the decisions are the Owner's):
1. SB-1 is handled under OD-P3-107 items (4) and (5) before the step it affects (AG-3 and the commit proposal of the
   reviewed files). PHASE 3 plan §3 rule 4 requires a rule-4 finding to be resolved before work continues.
2. SB-2, SB-3 and SB-4 are recorded in the journal under OD-P3-107 item (7) before AG-3.

No finding of the kind of OD-P3-107 item (3) (unauthorized access, data leakage, the Holdout, a breach of scope) was
raised, and the review was not stopped. The events of this STEP that touch those subjects (§5) were already recorded
in the journal with the Owner's classification before this review; the review found no new fact about them.

The code, the tests and the run outputs meet the scope of §H.2 as far as the sources read show (§4). The MATERIAL
finding concerns the record of a registered decision (an amendment of gate I2), not the code or the data.

## 2. Identity of the subject (prompt §1)

| File | SHA-256 at the start | Value accepted at AG-1 (`OD31-23`) | Result | `git status --porcelain` |
|---|---|---|---|---|
| `scripts/phase3_intake.py` | `e8bdc309a7c0268f19216f3c0377c5c3a388de76e6566f29fd4ec8cad017bbc2` | `e8bdc309…bbc2` | EQUAL | `??` |
| `tests/test_phase3_intake.py` | `f4777d43f7f59ad6730bb3fa9c124d90a77b4ed703f29b8373a3e45a34852550` | `f4777d43…2550` | EQUAL | `??` |
| `docs/evidence/17-phase-3-intake/evidence.json` | `d72595f89ec7f2edb4da19a8cdd7781a967bac79c984c142de3b28ceb3ca1c87` | — (first record) | RECORDED | `??` |
| `docs/17-phase-3-intake.md` | `dbdc2fda23aedc3bf0cf985bdfa91299b614d4d9fd04bcb1cb5efe8a7c7b8bc8` | — (first record) | RECORDED | `??` |

No difference from the AG-1 values.

## 3. Findings

| ID | Class | Rule-4 | Finding | Evidence (file:line) | Recommendation |
|---|---|---|---|---|---|
| SB-1 | MATERIAL | **yes** (false PASS) | The Owner's finding under `OD-P3-113` item (4) recorded in `OD31-19` ("not aimed at the result of I2, because no result exists, it adds a check on the data that can fail, and it removes no check of the frozen contract") does not address the word "avoid" of item (4), although the records show that the outcome under the original text was known before the amendment: no field of the frozen contract states the positive class, so keeping "from the frozen contract only" made the fact UNVERIFIABLE, I2 BLOCKED and the run stop before the Development read. The I2 PASS recorded for this fact rests on that amendment. | `execution-plan-phase-3.md:594` (item (4): "change, replace or avoid the result of a gate"); `execution-contract-step-3-1.md:7`, `:760` (`OD31-19`), `:763` (`OD31-22`: "none is changed before there is an actual result"); `nhat-ky-thuc-thi.md:2492-2496`, `:2599-2602`; `pha1-reads-record.md:186-187` (02:41, no field states the positive class), `:317-321` (D-B at 04:21); `ag1-package-draft-02.md:38-40` (D-K at about 04:02: "no rule change before an actual FAIL"); `pha1-safety-proofs-and-ag1-package.md:148` (D-B option (2)); `ag1-proposal-final-draft-01.md:93-113` (§4.3; the finding's wording drafted as the recommended option (1); option (2): "I2 is then BLOCKED in the run and the STEP stops"); `scripts/phase3_intake.py:695-704`, `:1218-1222`; `evidence.json:233-236`, `:398-402`; `execution-contract-step-3-1.md:765` (`OD31-24`, I2 PASS) | The Owner records, before AG-3, an explicit determination of whether "avoid" in `OD-P3-113` item (4) and in `OD31-22` covers a result that was foreseeable before the run, with `ag1-proposal-final-draft-01.md` §4.3 option (2) in view, and states the event in the PHASE 3 report. This review proposes no change to any recorded gate result. |
| SB-2 | NON-MATERIAL | no | The gate table of evidence 17 and `docs/17` is a run-time snapshot that the files do not label as such: I11 is shown PENDING although its evaluation point (before the Development run) had passed and its PASS was recorded in the journal before the run, while the lifecycle clause says PENDING "is used for nothing else"; the I12-a note ("confirmed at AG-2 by the Owner's attestation") and the F-01 level "Hash pins" ("confirmed by the Owner at the AG-2 review") were written at 19:18, before those events (21:57; 22:25). `OD31-24` records the reading that covers this; the two files do not carry it. | `evidence.json:153-155`, `:279-301`; `docs/17-phase-3-intake.md:17-20`, `:238`; `scripts/phase3_intake.py:307-316`, `:1273-1290`; `execution-contract-step-3-1.md:365-373`, `:765`; `nhat-ky-thuc-thi.md:2679-2682` | The Pha 4 closure record and the PHASE 3 report state the final result of every gate and part with its source (journal, `OD31-24`) and say that the gate table and notes of evidence 17 are the run-time snapshot. No edit of evidence 17 or `docs/17` is proposed (I10). |
| SB-3 | NON-MATERIAL | no | The classification of the R-D5 read of 04:23:03 +07, made under D-D before `OD31-18`, is reserved to the Owner in the journal ("its classification is the Owner's and is not yet stated") and is not stated in `OD31-24` or in the AG-2 entry. | `nhat-ky-thuc-thi.md:2608-2614`, `:2719-2756`; `execution-contract-step-3-1.md:759`; `pha1-reads-record.md:330-337` | The Owner states the classification before AG-3. Not rule-4: the read was of the file and keys of `OD31-12`, printed feature names only, and touched no data, Holdout or evidence 09. |
| SB-4 | NON-MATERIAL | no | Control C-5 says every command of the implementer is "kept in the journal and checked against §F". The commands are kept in the implementer's records outside the repository, referenced from the journal by a SHA-256 taken "when this entry was drafted" (the read record has since been appended and no longer has that hash); the record has acknowledged gaps (the R-C8 read and the first read of the extract, commands and outputs not kept); and the Pha 1 interpreter search `find "$HOME" -maxdepth 4 -name pyvenv.cfg` (02:45) appears only in the implementer's record. The bounded closure statement of §G.2 rests on this record. | `execution-contract-step-3-1.md:581`, `:585-587`; `nhat-ky-thuc-thi.md:2419-2423`, `:2482-2485`, `:2532-2539`; `pha1-reads-record.md:196-197` | The closure record lists the implementer's records that hold the command record, each with its final SHA-256, and names the known gaps beside the §G.2 statement. Not rule-4: as recorded, the gaps concern reads of source code and of the extract, and the search listed file names only, outside the repository; no access to data, the Holdout or evidence 09 is recorded or indicated. |
| SB-5 | OBSERVATION | no | The I8 allow-list is checked by field name; names such as `class`, `kind`, `note`, `reason`, `source`, `statement`, `status` and `text` accept any string, and string content is not checked; the share-class test case uses the name `share_class`. A count or share class carried as a string under an allowed name would pass I8. The code matches the contract's definition of I8. | `scripts/phase3_intake.py:335-351`, `:928-953`; `tests/test_phase3_intake.py:595-606`; `execution-contract-step-3-1.md:353` | Nothing for STEP 3.1: the reviewer read every value of evidence 17 and found no count, band count, share class or Holdout value in any string. For later STEPs, a check of string content or narrower field names. |
| SB-6 | OBSERVATION | no | The `pinned_sha256` column of the pins is written from the recomputed digest after an EQUAL comparison, not from the extract, so the evidence cannot show the comparison on its own; and each pinned digest appears several times in evidence 17 (pins and open record), against R-D8 "written once to evidence 17" read literally. | `scripts/phase3_intake.py:1169-1178`; `evidence.json:463-535`; `execution-contract-step-3-1.md:460`; `nhat-ky-thuc-thi.md:2699-2700` | The reviewer compared the three values of evidence 17 with `inputs.pins` of the extract (`evidence16-pins-and-closure.json:2541-2546`, `:2613-2614`): all three EQUAL. The Owner notes the reading of "written once" (one write of evidence 17). Later scripts write the pinned value from its source. |
| SB-7 | OBSERVATION | no | The 365243 evidence finds predictors whose value equals 365243 exactly; a predictor derived from a column that holds 365243 (an aggregate or a ratio) is covered only through the lineage-based CF-H-6.r4 inventory and the Pha 1 candidate list of the 12 `DAYS_` source columns. Evidence 17 does not state this method limit. In this run the inventory shows that `DAYS_EMPLOYED` feeds only itself. | `scripts/phase3_intake.py:807-841`; `evidence.json:6-135`; `pha1-reads-record.md:330-337` | State the method and its limit in the S2 (UD-14) decision record and in the PHASE 3 report. |
| SB-8 | OBSERVATION | no | The line "I7: BLOCKED" of the Owner's message of 22:16 was classified at 22:28 as a working note and I7 was recorded PASS once. The journal does not state why the note read BLOCKED; the record suggests the hash-pin level, first checked at 22:06 with commands written by the implementer and re-checked with the Owner's own means at 22:25. Since P8 is the only case in which a recorded result is replaced, the reason matters for traceability. The text of the 22:06 commands is not in the records the reviewer may read. | `nhat-ky-thuc-thi.md:2734-2745`; `execution-contract-step-3-1.md:352`, `:379-383`, `:765` | The journal adds the reason of the 22:16 note and what was completed before 22:28. In the reviewer's reading, §F.2 item 11 leaves byte hashing of a file not listed in item 0 outside the D6 rule, and the Owner's re-check at 22:25 removes any reliance on the 22:06 commands. |

## 4. Results by scope item (contract §H.2; prompt §2)

### 4.1 Data boundary, §E proofs, C-2 to C-5

- **C-2.** One open function (`Opener._open`, `scripts/phase3_intake.py:393-397`) compares the resolved path with an
  exact allow-list; reads record path and SHA-256 (`:406-412`); write-opens of the Owner-only records record only
  `<OWNER_FOLDER>/<name>` with "write; no hash" and compute no hash (`:451-462`; `evidence.json:499-506`). Evidence 09
  is not in any allow-list. The Owner-only folder is refused inside the repository or the records folder
  (`:482-492`), checked before `run` (`:1378-1382`). The folder argument is compared against the output bytes before
  writing (`:1338-1339`). No command-line argument reaches evidence 17 or `docs/17`. Known exceptions, recorded in the
  §E proofs: `splits.json` is opened by `load_development` (A.5), the `.py` files by `access_scan`, the modules by the
  import system (`pha1-safety-proofs-and-ag1-package.md:112`).
- **P10 / SA-31 test:** `tests/test_phase3_intake.py:199-215` (no folder form in evidence, report or console; write rows
  are the placeholder only, without a hash); `:225-233` (an output holding the folder stops the run, I9 FAIL).
- **C-3.** `access_scan` walks `*.py` under `src`, `scripts` and `tests` only (`src/pipeline/splits.py:49`,
  `:713-725`), so it does not traverse `data/`; `scan_source` parses text with `ast` (`:696-711`). The run keeps only
  violations naming the new files (`scripts/phase3_intake.py:1134-1136`). No marker, gated name, glob, directory walk or
  `data/` literal other than the feature table appears in either new file (reviewer's reading).
- **§E.** The test command clears the environment, uses an empty `-c` file outside the repository, `--noconftest`, no
  cache, no bytecode and a base temp outside the repository (`pha2-run-record.md:23-25`); the end-to-end test asserts
  that `src.pipeline.splits` is not imported (`tests/test_phase3_intake.py:173`). 80 node IDs passed
  (`pha2-run-record.md:117-127`).
- **C-5:** SB-4.

### 4.2 A.10 schema check, its Pha 1 synthetic test (P9), A.14

- Computation (`scripts/phase3_intake.py:851-865`): fold-train = rows with `fold != k`; raw categories; missing values
  excluded; `c(t)` = categories with a count below `t`; `M` = class of the maximum; `S` compares classes. Matches A.10
  items (1) to (4) with fold labels 0 to 4 (SA-14).
- Schema check before writing (`:868-886`, `:1246-1256`); exclusive create, refusal inside the repository or the
  records folder (`:451-462`); on failure nothing written, I12-a BLOCKED, field and kind only.
- P9 test: `tests/test_phase3_intake.py:632-641` (extra field `count`: nothing written, I12-a BLOCKED, exit 2).
- A.14: own schema (`:910-925`); a failure is the stop "A.14: STOPPED" with field and kind (`:1258-1268`); test
  `tests/test_phase3_intake.py:644-653`. Records hold only their fixed fields and nothing of them is published (test
  `:236-256`; evidence 17 holds only the two status lines and the statement).

### 4.3 Pins, folds and identifiers, input contract, lineage

- **I1:** the three digests in evidence 17 equal `inputs.pins` of the extract (SB-6). Order: scan, extract (SHA-256
  checked against `OD31-14`), the three byte-only hashes, then parsing (`:1157-1183`); the feature table is re-hashed on
  the same handle before reading (`:435-449`); `splits.json` is re-hashed after `load_development` (`:420-433`).
- **I3 (a):** identifier checks on IDs in memory (`:758-771`); folds mapped to table rows by ID after the checks
  (`:1230-1231`); canonical texts sorted by ID (`:532-545`). Part (b): three MATCH by the Owner at 21:45 (journal
  `:2694-2705`). No ID, count or set size is written.
- **I2:** facts from `entries`, `fields`, `header.ablation`, `header.eligibility`, `header.policies` only
  (`:576-586`); expected values reported MATCH or DIFFERENT, not assumed (`:677-691`); EXT_SOURCE lineage: drop list
  exact, no eligible predictor derived, unknown lineage BLOCKED (`:735-755`). Positive class implemented exactly as
  `OD31-19` states (`:695-704`, `:1218-1222`; tests `:426-441`); see SB-1 for the amendment itself.

### 4.4 365243, category-frequency disclosure, reserved-token flags

- 365243: share of rows, share by fold, share missing, lineage and the official quotes; I6 BLOCKED when a quote is
  missing, before the Owner-only records (`:807-832`, `:1239-1243`; test `:561-568`); no handling chosen; method limit:
  SB-7.
- Category-frequency evidence: only the status and the OD-P3-110 item (2) statement are published (`evidence.json:2-5`);
  I12-b checks the statement in the rendered report with I12-a and I8 PASS (`:1325-1331`).
- Reserved-token flags: one boolean per string predictor (UD-19 option (a)); none present.

### 4.5 Triage fidelity (I5)

The 58 (`cf_id`, component) pairs of the triage equal, one for one and in the same order, the components in state
SEMANTICALLY UNRESOLVED of `closure_matrix.items` of the extract (reviewer's comparison of the key lines). Every other
component of the extract has another state and is not triaged; the 34 subitems of CF-QUESTIONS are nested in its one
component and are not components. The run fails I5 on a changed state and blocks on an incomplete set (`:786-797`).
Evidence 17 restates no state; the classes follow the stated rule (judgment of the implementer, not re-derived here).

### 4.6 F-01 record (I7)

Evidence 17 holds the four levels as a frame and no evidence-13 value (`evidence.json:145-165`). The Owner recorded the
four levels at the AG-2 review (journal `:2734-2745`; `OD31-24`). No statement beyond the four levels was found. SB-8.

### 4.7 Publication rule (A.13, D9) and size disclosure

- Numbers occur only in `positive_rate`, `share`, `share_missing` and `share_of_rows`, each with at most four decimals
  (the check: `scripts/phase3_intake.py:928-953`; the reviewer read every value).
- No published field can reveal the size of the Development set or of the Holdout: a rate rounded to four decimals is
  consistent with every denominator above about 10 000, so neither one rate nor a combination of rates fixes a size;
  no count, set size, Holdout count or Holdout hash is published.
- `folds.development_ids_sha256` and `folds.fold_assignment_sha256` are the values that evidence 09 already holds
  (three MATCH); they add no information beyond allowing verification of a guessed membership, the risk the contract
  already treats as possible (A-1). The `splits.json` digest is the evidence 16 pin.
- The only path outside the repository in evidence 17 is the drafts-folder path of the extract, written with `~/`; the
  Owner-only folder appears only as `<OWNER_FOLDER>`.

## 5. Points of this STEP (prompt §3)

- **Amendments under `OD-P3-113`.** `OD31-17` amends the condition of a read permission (R-D8, feature table), not a
  gate rule; supplying a missing permission is the ordinary way a "permission is missing" BLOCKED is cleared, and I1
  checks the same thing as before; it relaxes no Holdout, leakage or stop control (the file holds Development only and
  is read under R-D6 in the same run). `OD31-18` widens a read purpose only (keys, method, never-output list and stops
  unchanged). Each of the three was committed on its own before AG-1 (`b8cda62`, `031e28b`, `d6983d0`; contract
  `git log`), with a status line, the original text kept. `OD31-19` amends how a fact of gate I2 is verified: SB-1.
- **Gate statuses vs `OD31-24`.** I3, I7, I9 and I10 shown PENDING are consistent with their evaluation points at the
  time of writing (I3 part (b), I7, the I9 parts after the run and at closure, and I10 were all due later). I11 is not:
  SB-2. Final results: `OD31-24` and the journal.
- **Calls refused before the run.** Confirmed against the code: `main` checks the folder before `run`
  (`scripts/phase3_intake.py:1372-1383`), so the call with a non-existing folder exited 3 with no scan, hash, read or
  write; a repository-root folder would have been refused (`:488-491`; test `:687-695`); the placeholder call was a
  shell parse error. The Owner's decision that they were not the single run came after the run (sequence deviation,
  recorded). No new finding.
- **FOLDER-PATH incident.** Recorded with the Owner's decision of 19:12; a new folder used. The label scan (§7) found
  no Owner-only folder path in any file read; the incident record holds none. Residual: the former path remains in the
  implementer's session transcript (not read, §5 of the prompt); that folder is not used again. No new finding.
- **R-D5 read of 04:23 and the correction to `OD31-18`.** The correction is recorded without rewriting the row, as
  `OD-P3-113` item (2) requires (journal `:2608-2614`). Classification open: SB-3.
- **J-2 minor deviation.** The Owner may read evidence 09; the implementer's session received a masked structure only;
  the values copied by mistake stayed on the Owner's machine, as the Owner attests. The classification is consistent
  with the record. No new finding.
- **`OD31-15` and `OD31-16`.** They grant nothing; the reads that relied on 02:19 are recorded as deviations; the
  result used in the code (the canonical texts) is corroborated by the three MATCH of J-2. No new finding.
- **Output-control deviation of 03:52.** The values printed were the class counts of the whole public training file,
  not a Development or Holdout count; they were not copied into any record the reviewer read
  (`pha1-reads-record.md:282-286`). No new finding.
- **D-D and R-C9.** R-C9 and its extension are Owner permissions under §F "Read: code", recorded in `OD31-20`; D-D is
  recorded prospectively through `OD31-18`. The D-B decisions of 04:21 and 04:33 were taken while D-K read "no rule
  change before an actual FAIL" (`ag1-package-draft-02.md:38-40`); `OD31-19` states that it does not validate them
  (SB-1).
- **Times.** The times of `OD31-18`, `OD31-19` and `OD31-23` were filled by the implementer from the message headers and
  disclosed (journal `:2604-2606`).

## 6. Sources read

| Source | SHA-256 | Authority | Part read |
|---|---|---|---|
| `scripts/phase3_intake.py` | `e8bdc309a7c0268f19216f3c0377c5c3a388de76e6566f29fd4ec8cad017bbc2` | subject | whole |
| `tests/test_phase3_intake.py` | `f4777d43f7f59ad6730bb3fa9c124d90a77b4ed703f29b8373a3e45a34852550` | subject | whole |
| `docs/evidence/17-phase-3-intake/evidence.json` | `d72595f89ec7f2edb4da19a8cdd7781a967bac79c984c142de3b28ceb3ca1c87` | subject | whole |
| `docs/17-phase-3-intake.md` | `dbdc2fda23aedc3bf0cf985bdfa91299b614d4d9fd04bcb1cb5efe8a7c7b8bc8` | subject | whole |
| `plans/260925-roadmap-phase-0-10/execution-contract-step-3-1.md` | `bf8406c80d0fca45d9004b608f6f240ac09882ca04a5abe7f2eea132feaa23f1` | authoritative, committed | whole |
| `plans/260925-roadmap-phase-0-10/execution-plan-step-3-1.md` | `be420514fb056bb4d8ce8e3c3c11e867e836d5c69938e40e4f82538849295336` | authoritative, committed | whole |
| `plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md` | `e55704b0a9ba11e25f043e4f1353ab287904ea131bb5c284f2313c2bc360888d` | authoritative, committed | headings; lines 59-139 and 572-595; path-label scan |
| `plans/260925-roadmap-phase-0-10/protocol-phase-3.md` | `d7fdef97a8d26084ae0fd760481760ecb81e08b14d4c4ace28ef43d8bc0d96e4` | authoritative, committed | path-label scan only |
| `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` | `96c167da066ad8524075940ab63e1a69b5b022352e1b9b69cb5854b4098704e3` | confirmed record (OD-P3-108) | headings after line 2000; lines 2287-2756; path-label scan of lines 2140 to end |
| `src/pipeline/splits.py` | `d37a364ef471e0afe33aeb642db34c3380a1d56960b2dd2c4beffc582a986b5e` | committed code | `def` lines; 289-293; 696-725; the lines of `ID`, `SPLITS_REL`, `SCAN_DIRS`, `SCAN_OWNERS`, the first lines of `SCAN_ALLOWED_LITERALS`, `SEALED_MARKERS`, `GATED_NAMES`, and the import lines |
| `~/CREDIT09-local-drafts/step31-execution/inputs/evidence16-pins-and-closure.json` | `5b28573e0f63924d404e964e47131ba564e6d81dd972584418ce872b36845664` | Owner's extract (`OD31-14`) | lines 1-120; the `cf_id`, `name`, `state`, `path`, `sha256` lines |
| `…/step31-execution/pha0-record.md` | `0585f27cb2e795da0634795dc08b962239900f74316972e9e612e5f2c2e0001a` | implementer's record (draft) | whole |
| `…/step31-execution/pha1-reads-record.md` | `0ab6470d67ba350d411a75cc2a816e08c3cfc2525af20b8598d06c4e5c51d028` | implementer's record (draft) | whole |
| `…/step31-execution/pha1-safety-proofs-and-ag1-package.md` | `de1b3a6da2c0374a5d57427c10673854c3efde9f6756f28af70af64ff4aeef29` | implementer's draft | whole |
| `…/step31-execution/ag1-package-draft-02.md` | `8dc9d9ed7de88bfe12e473276ac3321e15eb3d385d813009e01d7e69715113b2` | implementer's draft | whole |
| `…/step31-execution/ag1-proposal-final-draft-01.md` | `4ea134fbec4e3ed80023570ec492fa00d35a539f3b47b882982f3f2a9d0f2b36` | implementer's draft | whole |
| `…/step31-execution/pha2-runbook-draft-02.md` | `5a68044b5119dc4df9a906393d81f4102e5aa97dfd5c4a6e62d5f34151bc2492` | implementer's draft | whole |
| `…/step31-execution/pha2-run-record.md` | `e0dabd564ee2a64334f45cddf3788a90cdca1f83dd1bdc7b92d9265c6277c029` | implementer's record (draft) | whole |
| `…/step31-execution/incident-2026-10-23-folder-path-draft-01.md` | `6e74857f7fc385369951b3a7c7416df99eb2c0848856514b7c0d373027428dd9` | implementer's draft | whole |
| `…/step31-execution/ag2-package-draft-02.md` | `03b309ce4f20cb5e3de3afa1d7f47bd34b6ac8b9acd08a0fe8d78e98f036c333` | implementer's draft | whole |

## 7. Commands, the path-label scan, and deviations from prompt §4 and §5

**Commands in the §4 list:** `shasum -a 256` on the files above; `git rev-parse HEAD` (start and end);
`git status --porcelain --` on the four subject files and on the contract, the two plans, the journal and the
protocol (exact paths, no output for the last five); `git --no-pager log --oneline -10 --` on the contract, the
PHASE 3 plan, the journal and the STEP plan; `grep -n 'def '` and `sed -n` on `src/pipeline/splits.py`.

**Path-label scan (Owner's direction of 23:24 +07).** `grep -o -E` for tokens starting with `/Users/`, `/private/`,
`/Volumes/`, `/tmp/`, `/var/`, `~/` or `$HOME`, piped to an `awk` program that prints only a label, then
`sort | uniq -c`; files of §4 only; the journal from line 2140. Labels found: repository, drafts folder, interpreter,
session scratchpad, HOME variable, and two UNRECOGNISED. A second command printed only the line number and a sub-label
of each UNRECOGNISED token: `scripts/phase3_intake.py:401`, "the two characters ~/ only" (the label prefix of
`Opener._label`, not a path); `execution-plan-phase-3.md:476`, "under Desktop", inside §16.2 (Owner directions of
2026-10-18), written before any Owner-only folder existed; its value was not printed or read, and the Pha 0 record
states that the Owner-only folder is not on the Desktop. Result: no Owner-only folder path in any file read; only the
placeholder `<OWNER_FOLDER>` appears. A first version of the scan was refused by the Owner and did not run.

**Deviations from §4 (all read-only, on files §4 allows, nothing written in the repository):**
1. `ls -la docs/evidence/17-phase-3-intake/` once (it showed the one file `evidence.json` and its size).
2. `wc -l` / `wc -lc` on the files read, to plan the reads.
3. `grep -n` and `sed -n` / `cut` on the PHASE 3 plan (headings, `OD-P3-113`, lines 59-139 and 572-595) and
   `grep -n '^#'` on the journal; the headings list also showed the titles of two entries dated 2026-10-17 and
   2026-10-20 (titles only, outside the dates of §4).
4. `grep -n -E` on the extract for the key lines `cf_id`, `name`, `state`, `path`, `sha256`. Its output included the
   `inputs.pins` rows, whose paths and hash values name, among others, evidence 09, its unlock log, the DEC-060
   threshold evidence and the decision record. Those files were not opened, read, searched or hashed; only their pins in
   the extract were seen.
5. A `grep -n -E` on `src/pipeline/splits.py` that printed its import lines, wider than "the names they use directly"
   (it also showed imports the three functions do not use). No other function was read.
6. The commands were passed through the host's shell wrapper (`rtk proxy` in two of them).

**Deviations from §5:** none. Not read, opened, searched, hashed or run: evidence 09, evidence 13, evidence 16 itself,
`docs/evidence/15-quality-leakage-audit/threshold/`, `data/`, `artifacts/`, the decision record or any copy, the
forbidden folders of `~/CREDIT09-local-drafts/`, the Owner-only records and folders, session transcripts, shell
history, `.venv`, other `src/` files and functions; no script, test, `access_scan` or repository code was run; nothing
was staged, committed or pushed, and no repository file was changed.

## 8. Limits and open questions

- Not verified here: the content of the Owner-only records (never opened, by rule); I4 fidelity to `docs/16` §J (not
  in the §4 reads); the frozen contract itself (the I2 facts are judged from the code and the evidence); the text of
  the Owner's 22:06 commands (SB-8); the journal entries of 2026-10-22 on S-a (headings only); the run itself (not
  re-executed).
- The protocol was scanned for path labels only.
- Open for the Owner: SB-1 (determination on "avoid"); SB-3 (classification of the 04:23 read); whether the "under
  Desktop" path at `execution-plan-phase-3.md:476` is the Desktop copy of the decision record (not read).
