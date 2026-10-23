# STEP 3.1 — Subject S-b: initial independent review (official version)

**Status:** `[DRAFT — enters plans/reports/ only after the Owner accepts it]`. Edited version of the full report kept
outside the repository (`~/CREDIT09-local-drafts/step31-review-s-b/initial-review-report.md`), under option C (Owner
decision of 2026-10-23, 22:16 +07). It holds no count, row value, identifier or Owner-only record value.

- **Subject:** the outputs of STEP 3.1: `scripts/phase3_intake.py`, `tests/test_phase3_intake.py`,
  `docs/evidence/17-phase-3-intake/evidence.json` (evidence 17), `docs/17-phase-3-intake.md` (`docs/17`).
- **Round:** the initial review under OD-P3-107 item (1), in a fresh session, 2026-10-23 (from about 22:47 +07). The
  reviewer wrote none of the files reviewed.
- **HEAD:** `618bcf3c7925bd294c8314bc9b83acc8df003adb`.
- **Code identity:** the SHA-256 of the script (`e8bdc309…bbc2`) and of the test (`f4777d43…2550`) equal the values
  accepted at AG-1 (`OD31-23`). Evidence 17: `d72595f89ec7f2edb4da19a8cdd7781a967bac79c984c142de3b28ceb3ca1c87`;
  `docs/17`: `dbdc2fda23aedc3bf0cf985bdfa91299b614d4d9fd04bcb1cb5efe8a7c7b8bc8`.

## 1. Verdict

**PASS WITH CONDITIONS.** One MATERIAL finding (SB-1, rule-4), three NON-MATERIAL (SB-2 to SB-4), four OBSERVATIONs
(SB-5 to SB-8).

Conditions (the decisions are the Owner's): SB-1 is handled under OD-P3-107 items (4) and (5) before AG-3; SB-2 to SB-4
are recorded in the journal under OD-P3-107 item (7) before AG-3.

No finding of the kind of OD-P3-107 item (3) was raised and the review was not stopped. The code, the tests and the run
outputs meet the scope of contract §H.2 as far as the sources read show; the MATERIAL finding concerns the record of a
registered decision, not the code or the data.

## 2. Findings

| ID | Class | Rule-4 | Finding | Evidence | Recommendation |
|---|---|---|---|---|---|
| SB-1 | MATERIAL | yes (false PASS) | The finding under `OD-P3-113` item (4) recorded in `OD31-19` ("no result exists; it adds a check that can fail; it removes no check of the frozen contract") does not address the word "avoid" of item (4), although the Pha 1 records show that, without the amendment, the positive-class fact was unverifiable from the frozen contract, I2 would be BLOCKED and the run would stop. The I2 PASS for this fact rests on the amendment. The substance of the fact (values of `TARGET`, official description) is not in doubt. | PHASE 3 plan `OD-P3-113` item (4); contract `OD31-19`, `OD31-22`, `OD31-24`; journal entries of 2026-10-23 on Pha 1 and on the amendments; the implementer's Pha 1 read record (02:41) and AG-1 proposal §4.3, option (2) | The Owner records, before AG-3, whether "avoid" covers a result foreseeable before the run, and states the event in the PHASE 3 report. No change to a recorded gate result is proposed. |
| SB-2 | NON-MATERIAL | no | The gate table of evidence 17 and `docs/17` is a run-time snapshot not labelled as such: I11 shown PENDING after its evaluation point; the I12-a note and the F-01 "Hash pins" level describe Owner confirmations written before they occurred. `OD31-24` records the reading; the files do not carry it. | evidence 17 `gates`, `f01.levels`; `docs/17` "Gates", "F-01"; contract §D lifecycle, `OD31-24` | The closure record and the PHASE 3 report state each final gate result with its source. No edit of evidence 17 or `docs/17` is proposed. |
| SB-3 | NON-MATERIAL | no | The classification of the R-D5 read of 04:23 (made under D-D, before `OD31-18`), reserved to the Owner in the journal, is not yet stated. | journal entry "amendments after AG-0, a correction, AG-1 and I11"; contract `OD31-18` | The Owner states it before AG-3. Not rule-4: allowed file and keys, feature names only. |
| SB-4 | NON-MATERIAL | no | C-5 says every command of the implementer is kept in the journal; the commands are in the implementer's records outside the repository, referenced by a SHA-256 taken before later appends, with acknowledged gaps; one home-folder search for an interpreter (names only, outside the repository) is recorded only there. The closure statement of §G.2 rests on this record. | contract §G.2 C-5 and closure statement; journal entries of 2026-10-23 on Pha 1 | The closure record lists the command records with their final SHA-256 and names the gaps. Not rule-4: no access to data, the Holdout or evidence 09 is recorded or indicated. |
| SB-5 | OBSERVATION | no | The I8 allow-list checks field names; free-text fields accept any string, and string content is not checked. | script `FIELD_NAMES`, `allow_list_problems`; test of the allow-list | None for STEP 3.1 (every value of evidence 17 was read: no count, band count, share class or Holdout value). For later STEPs, check string content. |
| SB-6 | OBSERVATION | no | `pinned_sha256` is written from the recomputed digest; each pinned digest appears several times in evidence 17 against R-D8 "written once" read literally. | script, I1 block; evidence 17 `pins`, `open_record`; contract R-D8 | The three digests were compared with the evidence 16 extract by the reviewer: all EQUAL. The Owner notes the reading of "written once". |
| SB-7 | OBSERVATION | no | The 365243 evidence detects exact equality; derived predictors are covered only through the lineage inventory and the Pha 1 candidate list; the method limit is not stated in evidence 17. | script `scan_365243`, `inventory`; evidence 17 `cf_365243`, `cf_h_6_r4_inventory` | State the method and its limit in the S2 (UD-14) decision and the PHASE 3 report. |
| SB-8 | OBSERVATION | no | The "I7: BLOCKED" line of the Owner's message of 22:16, classified as a working note at 22:28 before I7 was recorded PASS, has no stated reason in the journal. | journal entry "the AG-2 review and AG-2"; contract §D I7, P8 | The journal adds the reason and what was completed before 22:28. |

## 3. Results by scope item (contract §H.2)

- **Data boundary, §E, C-2 to C-5.** One allow-listed open function; read-opens recorded with SHA-256; write-opens of
  the Owner-only records recorded only as `<OWNER_FOLDER>/<name>` with "write; no hash"; the folder refused inside the
  repository or the records folder and checked before the run; the folder argument checked against the output bytes;
  no command-line argument in evidence 17 or `docs/17`; P10 and SA-31 tests present and passed. `access_scan` walks
  `src`, `scripts` and `tests` only. §E: isolated test command; the tests import no `src` module; 80 node IDs passed.
  C-5: SB-4.
- **A.10 schema check (P9), A.14.** Computation as A.10 items (1) to (4); schema check before writing; exclusive
  create; failure writes nothing and makes I12-a BLOCKED (P9 test passed); A.14 stop with field and kind only.
- **Pins, folds, identifiers, input contract.** The three digests equal the extract's pins; the order hash → parse
  holds; identifier checks in memory with nothing written; J-2 three MATCH by the Owner; contract facts from the
  approved keys only; expected values reported, not assumed; lineage verified; positive class implemented exactly as
  `OD31-19` states (SB-1 for the amendment).
- **365243, category evidence, token flags.** Shares, lineage and official quotes recorded, no handling chosen (SB-7);
  only the status and the OD-P3-110 item (2) statement published for the category evidence; one flag per string
  predictor.
- **Triage fidelity.** The 58 (`cf_id`, component) pairs equal, one for one, the SEMANTICALLY UNRESOLVED components of
  the extract's `closure_matrix`; no state restated or changed.
- **F-01.** Four levels framed in evidence 17 and recorded by the Owner at the AG-2 review; nothing beyond them (SB-8).
- **Publication rule.** Numbers only in rate and share fields, at most four decimals; no field can reveal the size of
  the Development set or of the Holdout (a four-decimal rate fits every denominator above about 10 000); the membership
  hashes equal those evidence 09 already holds; no Owner-only folder path appears.

## 4. Points of this STEP

- `OD31-17` (a permission condition) and `OD31-18` (a read purpose) conform to `OD-P3-113`, each committed on its own
  before AG-1; `OD31-19`: SB-1.
- I3, I7, I9 and I10 shown PENDING match their evaluation points at writing; I11 does not (SB-2).
- The calls refused before the run match the code (`main` checks the folder before the run); the FOLDER-PATH incident,
  the J-2 minor deviation, `OD31-15` and `OD31-16`, and the output-control deviation of 03:52 are recorded with the
  Owner's classifications; no new fact was found about them.
- A label-only scan of every file read found no Owner-only folder path; only `<OWNER_FOLDER>` appears.

## 5. Sources and method

Read: the four files of the subject; the STEP 3.1 contract and plan; the PHASE 3 plan (sections 3, 5 and 16.7 to 16.8);
the journal entries of 2026-10-23 on STEP 3.1; in `src/pipeline/splits.py`, `load_development`, `access_scan`,
`scan_source` and the names they use; the implementer's records named in the review prompt; the evidence 16 extract
(`inputs.pins`, `closure_matrix`). Each with its SHA-256 in the full report. Commands: hashing, the git commands of the
prompt, read-only `grep`, `sed`, `wc` and one `ls` on files the prompt allows (stated as deviations in the full report),
and the label-only path scan directed by the Owner. Nothing forbidden by the prompt was read, opened, hashed or run, and
no repository file was changed.

## 6. Open questions for the Owner

- SB-1: the determination on "avoid".
- SB-3: the classification of the 04:23 read.
