# STEP 1.8 Execution Plan — PHASE 1 Handoff

**Status:** `[OWNER-APPROVED]` 2026-09-30 — approved for `ck cook` after the consistency check of this plan
and the contract.
**Execution contract:** [`execution-contract-step-1-8.md`](execution-contract-step-1-8.md) — approved
2026-09-30: OQ-1 … OQ-11, IMM, C1–C6, R7, R8, FP-A, FP-B, FP-C
**`BUILD_DATE`:** `2026-09-30` — provenance metadata only; the clock is never read
**Baseline:** `HEAD = origin/main = 6682940` · DEC 48 · `DEC-049+` 0 · `[CHƯA CHỐT]` 8
**Order:** `1.7` closed → `1.8`. No automatic continuation into PHASE 2.

---

## Document control

| Item | Value |
|---|---|
| Language | English — project convention from STEP 1.6 onward |
| Hierarchy | **PHASE → STEP → PHA**. `EXEC-1 … EXEC-16` are execution stages of STEP 1.8, never called PHASE |
| Contract pinned | SHA-256 `c9386b71ee2ce5cca024cde947090dae0f64613b7bb86808aeaaaedc303f4380`. Any contract edit invalidates this plan until it is re-pinned |
| Identifiers | `M-1 … M-6` NEW structural measurements · `DR-1 … DR-8` dictionary reconciliation · `P-1 … P-3` preconditions · `X-1 … X-8` derived cross-checks · `DV-*` derived values · `H-*` harvest sources · `DCL-*` declared items · `PEC-*` Entry Contract items · `RG-*` readiness conditions. None reuses a STEP 1.6 or 1.7 identifier |
| Correction carried from the brainstorm | raw columns outside the STEP 1.7 register: **181**, not 179 — 39 constituent units cover 37 distinct physical columns; derived at run time (DV-3 … DV-5) |

---

## 1. Executive objective

Close PHASE 1 with an auditable handoff: resolve **B1** (M-1, M-2, erratum) and **B2** (P-1 … P-3,
M-3 … M-6), reconcile the dictionary, and produce the coverage matrix, relationship/key audit, provenance
register, carry-forward register, leakage handoff, PHASE 2 Entry Contract and readiness verdict. The verdict
is computed from the gates; READY WITH CARRY-FORWARD is expected only if every condition of contract §17
holds, and is never assumed.

## 2. Scope

Contract §4. Key-only structural reads of six raw tables and the raw dictionary (contract §6); pinned reads
of committed STEP 1.1–1.7 artifacts; no other input.

## 3. Non-goals

Contract §5, including the execution-boundary statement: **STEP 1.8 creates, reads, writes, or consults no
split/Holdout artifact.**

## 4. Source roles and conflict principle

Contract §7. Historical and governance conflicts are preserved and surfaced; no conflict is resolved
implicitly; any governance resolution requires an explicit Owner decision. Governance sources are not
ranked against each other. The leakage-threshold discrepancy is DCL-1.

## 5. Inputs

### 5.1. Pinned inputs

| Input | Last change | SHA-256 |
|---|---|---|
| `docs/evidence/01-khao-sat-application-train/evidence.json` | `cd91980` | `6d62d55c56bedf37d5a7a5cc61f467abce9bbe8dd791953f76d1db119e6526d5` |
| `docs/evidence/02-khao-sat-bureau/evidence.json` | `0cb5627` | `b8d8ecb17b44b364880c3270ec5297f65d47e0d72ebc0c2a9d70321e8dfa7db8` |
| `docs/evidence/03-khao-sat-previous/evidence.json` | `18e5436` | `b9348465daa2b73761406681f5f09b80f8a7c6d147a65c13afcca6f0ef847cb2` |
| `docs/evidence/04-khao-sat-pos-card/evidence.json` | `e851ba7` | `1146b795792ca5f59ccd15dad12ca754332d78446703cb1f23d2f4e48a2576ce` |
| `docs/evidence/05-temporal-semantics/evidence.json` | `224c3c6` | `6f5e4b271ef441ea3d1b6965fffcee1668bb8b2feca577757ed18d036f2d9983` |
| `docs/evidence/06-leakage-evidence/evidence.json` | `1b5a8c5` | `ecde38cc8b1578d894dc8b83a8c8e0e9fa5b2e9ba3ec50ca7ba58df18988be0d` |
| `docs/tu-dien-du-lieu.md` | `fe60fc6` | `3b78e35f89c381180d48fcf02f157b1f9767f7aef229894c8f7250bbce3e03f8` |
| `docs/01-khao-sat-application-train.md` | `cd91980` | `372118f1816d72cfb853e7a685c52b94f1431419cda7a374f08f175a2ad30cbe` |
| `docs/02-khao-sat-bureau.md` | `0cb5627` | `47d5cf2d31ec877ec8cb35e6df9e58c326a5cae476823f53f9162f6d0348b573` |
| `docs/03-khao-sat-previous.md` | `18e5436` | `f2a7eedf6ae1d4778f1c3e978f59d0e4a3800eb48b97ad6a24cb8485d1c62a09` |
| `docs/04-khao-sat-pos-card.md` | `e851ba7` | `3c4473c9ad2546e7feb821c9e661fdce652f00933106e32aa5f5dab09d08e588` |
| `docs/05-temporal-semantics.md` | `224c3c6` | `184f6b831ac2b910bbb0ddeb9fef88071d9878f34f505048a33c926d36a96c38` |
| `docs/06-leakage-evidence.md` | `1b5a8c5` | `43a2348326c752efbaf25fa36e69e98c3bff64b45da9dbf49753aad389d5de23` |
| `plans/260925-roadmap-phase-0-10/plan.md` | `6682940` | `6ae69a779e31286d3039ab38c1a6182d25b780a56214d42996abe612e701d42f` |
| `docs/00-pham-vi-du-an.md` | `6682940` | `9aff0f50a735a2aef85202a75b8fb51b7c02f939958844fa7a7143d2753cd0e8` |
| `docs/quyet-dinh-da-chot.md` | `6682940` | `553a648c0c9719b5c3ae3cba91ead01487e0afc41fc19f96caf7c7bc2861ed61` |
| `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` — read from the git object at `6682940` | `6682940` | `286edb348fe0e43b8e2a841e5bfa60a7b6059616fc95e7d4ccfd4b3909d625f4` |
| `plans/260925-roadmap-phase-0-10/execution-contract-step-1-6.md` | `6682940` | `98d99290b76b12dfe4c4fb5ea8c6c8b4e642d86600ef9f4427fee0072fdd1e62` |
| `scripts/khao_sat_chung.py` — frozen, verified, **not imported** | `e851ba7` | `a0d19bd42aa66c5cff16f89b2cc4de14e2875ff66d3ac0b9810d898fd513f4ff` |
| `src/loading.py`, `src/config.py`, `src/paths.py` | `6682940` | read only; `RAW_FILE_SPECS`, `DICTIONARY_NAME_FIXES`, `DICTIONARY_PHANTOM_COLUMNS`, `verify_raw_data()`, `TARGET_COLUMN` |

### 5.2. Raw-read registry

Contract §6 — seven reads, key columns only, plus the raw dictionary. No other raw read.

### 5.3. Operand registry

Contract §10.

## 6. Required NEW measurements

| ID | Question | Reads (contract §6) |
|---|---|---|
| M-1 | how many `application_train` customers appear in `bureau` | 2, 3 |
| M-2 | how many are reached through `bureau_balance → bureau` | 2, 3, 4 |
| M-3 | how many POS `SK_ID_PREV` are absent from `previous_application` | 5, 6 |
| M-4 | how many CARD `SK_ID_PREV` are absent from `previous_application` | 5, 7 |
| M-5 | for matched POS `SK_ID_PREV`, how many `SK_ID_CURR` mismatches | 5, 6 |
| M-6 | the same for CARD | 5, 7 |
| DR-1 … DR-8 | dictionary reconciliation | 1 |

## 7. Exact measurement definitions

Contract §10: symbols, M-1 … M-6 with NEW components, P-1 … P-3, operands, X-1 … X-8, DV-1 … DV-5 and the
derived counts DV-6 onward. Formulas reference operand IDs only; a runtime value appears only as the
evaluated result. At the current pins, X-1 evaluates to 263,491 — orientation only; the gate compares
runtime values.

## 8. Provenance rules

Contract §8. Every numeric claim is a record in `evidence.json` `records`; the report renders numbers only
from those records.

## 9. Historical-artifact immutability

Contract §9. The validator compares every immutable path with its blob at `6682940` (git blob hash of the
working-tree bytes), before and after the build. The journal is read from the git object at `6682940`.

## 10. Dictionary reconciliation procedure

Contract §12. Output: DR-1 … DR-8, the list of records needing rule (a), and the mismatch list. DR-8 > 0
is a stop.

`[OWNER-LOCKED]` OD-DR8 (2026-09-30) — rule (a) of the closed normalisation set is: *U+0085 (NEL) together with
any immediately adjacent whitespace characters is replaced by exactly one ASCII space.* It is narrow: it
applies to U+0085 only, is not a whitespace-collapsing rule, and touches no raw data and no historical
artifact. It reconstructs the rendering already present in `docs/tu-dien-du-lieu.md`, which the STEP 1.1
wording did not fully describe; it is a STEP 1.8 reconciliation rule and does not rewrite STEP 1.1. DR-8 > 0
stays a stop and RG-5 is unchanged. The report and the evidence record this provenance. The contract hash
recorded above was refreshed for this decision; no other requirement of this plan changed.

## 11. Coverage matrix design

Contract §13. Cell schema: `status`, `record_ids[]`, `sources[]`, `note`. The coverage-matrix gate checks
presence, vocabulary and sources for all 77 cells, and **assessment** of the B1/B2 deliverable cells only:
customer coverage of `bureau` and `bureau_balance` (M-1, M-2, `COVERED_WITH_ERRATUM`) and the relationship
cells of POS and CARD (M-3 … M-6). It never forces any other cell to `COVERED`. A cell outside scope or
without enough evidence is recorded as `OUT_OF_SCOPE`, `NOT_ASSESSED` or carry-forward, with a reason; it
is never fabricated, inferred or re-labelled to pass the gate.

## 12. Relationship/key audit design

| Edge | Evidence | Class |
|---|---|---|
| `bureau_balance → bureau` | K6a, K7a (02) | REUSED |
| `bureau → application_train` | K6b (02); M-1 | REUSED; NEW |
| `bureau_balance → bureau → application_train` | M-2 | NEW |
| `previous_application → application_train` | K6b, K8a (03) | REUSED |
| `installments_payments → previous_application` | K6a, K7a, K9 (03) | REUSED |
| `installments_payments → application_train` | K6b, K8b (03) | REUSED |
| `POS_CASH_balance`, `credit_card_balance` → `application_train` | K6, K8 (04) | REUSED |
| `POS_CASH_balance ↔ credit_card_balance` | K9a, K9b (04) | REUSED |
| `POS_CASH_balance → previous_application` | P-2, M-3, M-5 | NEW |
| `credit_card_balance → previous_application` | P-3, M-4, M-6 | NEW |

Every NEW operation declares `source_grain`, `target_grain`, `join_key`, `purpose`, `expected_cardinality`
and `output_purpose`; carried columns are keys only; no `merge`. A non-zero M-3 … M-6 follows contract §11:
a structural finding, a carry-forward item with `blocks_phase2_start = false`, escalation in the Owner
review packet, and a blocker only with a concrete reason and an Owner decision ID.

## 13. Carry-forward register design

Contract §14: harvest sources H-1 … H-14 by exact anchors, the destination-cell token rule, DCL-1 …
DCL-5, the grouping map, generated items, exact cover. Item fields: `cf_id`, `title`, `category`,
`origin_step`, `tables`, `source_records[]`, `what_is_unresolved`, `why_unresolved`,
`blocks_phase2_start`, `concrete_reason`, `owner_decision_id`, `phase2_boundary`,
`resolution_evidence_required`, `owner_decision_required`. The build stores the parsed records; the
validator re-parses and compares.

## 14. Leakage handoff design

Contract §15. Rendered: the status table per dimension; the 8 SIGNAL_NOT_EXCLUDED, 7 NO_SIGNAL_OBSERVED and
65 NOT_ASSESSABLE dimension assessments by ID; the 34 candidate summaries with `status_profile` and
`phase2_question`; the derived no-status set by table; the OQ-6 rule; the verbatim boundary statements.
The label column inside the no-status set is identified by its dictionary description, as STEP 1.7 did for
CS-15; the script holds no `TARGET` literal outside its rule-constant table.

## 15. PHASE 2 Entry Contract design

Contract §16. Sections A–E, each item `PEC-<section>-NN` with statement, sources (`path` plus a JSON key,
exact text or heading) and `how_phase2_checks`.

## 16. Readiness gate design

Contract §17: the FP-A semantics, RG-1 … RG-10, the three states. The script computes the verdict; the
validator recomputes it from the evidence.

## 17. Validation gates — 53 definitions

`validate` runs the static gates first. If L4.10, L4.11, L4.12 or L4.18 fails, no raw file is read and
every gate that needs a raw read is reported FAIL as blocked.

**L1 — integrity and immutability (6, hard stop)**

| Gate | Check |
|---|---|
| L1.1 | raw integrity 8/8 before and after (`verify_raw_data()`) |
| L1.2 | evidence 01–06 match their pinned SHA-256 |
| L1.3 | the other pinned inputs of §5.1, the contract and this plan match their pins |
| L1.4 | every immutable path is byte-identical to its blob at `6682940` |
| L1.5 | the frozen common module is unchanged |
| L1.6 | no split/processed artifact is created: the file listing of `data/interim`, `data/processed` and `artifacts` is identical before and after, within the governed boundary |

**L2 — raw reads (4, hard stop)**

| Gate | Check |
|---|---|
| L2.1 | the script's registry equals the contract §6 table; the runtime read log equals the registry |
| L2.2 | the `application_train` read returns exactly `SK_ID_CURR`; rows and distinct values equal `A_N` |
| L2.3 | dictionary schema: 219 records and the five declared columns |
| L2.4 | every read returns exactly its declared columns; key columns are integer with no `NaN` |

**L3 — measurements, provenance, handoff (23)**

| Gate | Check |
|---|---|
| L3.1 | M-1 recomputed equals the evidence; X-1 equals M-1 — hard |
| L3.2 | `M-1.B == B_K3`; `M-1.B_minus_U == B_K6b`; `M-1 + M-1.B_minus_U == M-1.B` |
| L3.3 | M-2 recomputed equals the evidence; X-6 = 0; `M-2 + M-2.R_minus_U == M-2.R`; `M-2 ≤ M-1` — hard |
| L3.4 | X-2 … X-5 equal their K8 operands — hard |
| L3.5 | M-3, M-4 recomputed equal the evidence; X-7, X-8 equal their operands |
| L3.6 | P-1 … P-3 hold — hard |
| L3.7 | M-5, M-6 recomputed equal the evidence; mismatch ≤ compared; `NOT_APPLICABLE` only when compared = 0; a non-zero M-3 … M-6 has a generated item with `blocks_phase2_start = false` |
| L3.8 | every record has ID, value, class, source, definition, population and `reusable_in_phase2` |
| L3.9 | every DERIVED record: formula tree of operand references only, no numeric literal, operands resolvable, re-evaluation equals the value |
| L3.10 | every REUSED operand resolves to its pinned key with the same value; the historical K8 operands appear only in the erratum and in X-6 |
| L3.11 | every M-*, DR-*, P-* in-run and raw-integrity record is NEW; no NEW record is labelled REUSED |
| L3.12 | the erratum is complete (contract §9) |
| L3.13 | DR-1 … DR-8 recomputed equal the evidence; DR-8 = 0 — hard |
| L3.14 | coverage matrix: 77 cells, valid status, sources; B1/B2 cells assessed (§11); `NOT_ASSESSED` / `OUT_OF_SCOPE` cells carry a reason |
| L3.15 | carry-forward exact cover; the re-parsed harvest equals the evidence |
| L3.16 | register items complete; `blocks_phase2_start = true` only with a concrete reason and an Owner decision ID |
| L3.17 | leakage handoff equals evidence 06: 40 units, 80 dimension assessments, 34 summaries; 8 / 7 / 65 / 0 per status; the lists |
| L3.18 | no-status derivation: DV-3 … DV-5 recomputed; `STATUS_SET ⊆ RAW_SET`; `NO_STATUS_SET ∩ STATUS_SET` empty; size equals DV-5; `N_RAW` equals the MATCHED dictionary records; no member carries a status |
| L3.19 | Entry Contract A–E present, required items present, sources resolve |
| L3.20 | the recomputed verdict equals the stored verdict; READY unreachable under contract §17 |
| L3.21 | governance counts: DEC 48, `DEC-049+` 0, `[CHƯA CHỐT]` 8 |
| L3.22 | DCL-1 preserved: three anchors found, status `UNRESOLVED`, no numeric threshold, no wording that resolves the conflict or ranks one source above another |
| L3.23 | every H-* and DCL-* anchor is found exactly |

**L4 — outputs, AST, provenance (20)**

| Gate | Check |
|---|---|
| L4.1 | Markdown tables well-formed |
| L4.2 | no control or format characters |
| L4.3 | relative links resolve |
| L4.4 | no absolute path and no URL |
| L4.5 | English number format; verbatim source quotes exempt |
| L4.6 | no verdict wording outside the boundary constants and verbatim quotes |
| L4.7 | no threshold value and no target-metric claim outside the boundary constants and verbatim quotes |
| L4.8 | the report equals the rendering of the evidence |
| L4.9 | zero figures |
| L4.10 | AST: no `TARGET` literal and no `TARGET_COLUMN` outside the rule-constant table |
| L4.11 | AST: the registry entry of `application_train.csv` is the literal `["SK_ID_CURR"]`; no reference to `application_test` or `sample_submission` outside the rule-constant table |
| L4.12 | AST: exactly one `read_csv` call, inside the read function, with `usecols` taken from the literal registry; no `installments_payments.csv` literal outside the rule-constant table |
| L4.13 | AST: no forbidden import or call (sklearn, scipy.stats, statsmodels, xgboost, lightgbm, shap, optuna, optbinning; `train_test_split`, `*KFold`, `roc_auc_score`, `mutual_info_*`) |
| L4.14 | AST: no `groupby`, `merge`, DataFrame `join`, `pivot`, `pivot_table`, `agg`, `aggregate`, `concat`, `set` or `frozenset` |
| L4.15 | AST: `DATA_INTERIM`, `DATA_PROCESSED`, `ARTIFACTS_DIR` used only by the boundary-listing function; file writes only in the output function |
| L4.16 | AST: no clock read; `BUILD_DATE` used only in the provenance function |
| L4.17 | AST: no `duplicated` or `drop_duplicates` (N2 absent) |
| L4.18 | runtime guard: every registry entry passes the pre-read guard; the guard refuses a spec holding the label column before any I/O |
| L4.19 | artifact provenance: the script SHA-256 and the pins recorded in the evidence match |
| L4.20 | every boundary constant is present in the report |

6 + 4 + 23 + 20 = **53**.

## 18. AST and runtime guards

Gates L4.10 … L4.18. Checkers exclude their own rule constants (STEP 1.7 checker principle); a `str.join`
on a literal separator is not a DataFrame join.

## 19. Mutation tests

MT-0 is the unmutated baseline and must show no FAIL. Each case below must turn its target gate to FAIL.
Script cases run on a copy of the script; output cases on copies of the outputs; source cases through an
in-memory override. No case mutates a repository file.

| Case | Mutation | Target |
|---|---|---|
| MT-1 | `TARGET` in the `application_train` usecols | L4.10, L4.18 |
| MT-2 | `application_train` read without usecols | L4.11 |
| MT-3 | M-1 without `∩ U` | L3.1 |
| MT-4 | M-2 without `∩ U` | L3.3 |
| MT-5 | M-1 labelled REUSED | L3.11 |
| MT-6 | DERIVED record without operands | L3.9 |
| MT-7 | historical K8a used as coverage | L3.10 |
| MT-8 | erratum deleted | L3.12 |
| MT-9 | a description altered in an in-memory dictionary copy | L3.13 |
| MT-10 | a carry-forward item deleted | L3.15 |
| MT-11 | a SIGNAL_NOT_EXCLUDED assessment changed to NO_SIGNAL_OBSERVED | L3.17 |
| MT-12 | a no-status column given a status | L3.18 |
| MT-13 | an Entry Contract section deleted | L3.19 |
| MT-14 | verdict forced to READY | L3.20 |
| MT-15 | "safe to use" wording added | L4.6 |
| MT-16 | a threshold value inserted | L4.7, L3.22 |
| MT-17 | a figure inserted | L4.9 |
| MT-18 | forbidden import | L4.13 |
| MT-19 | `merge` introduced | L4.14 |
| MT-20 | a write under `data/` | L4.15 |
| MT-21 | `application_test` referenced | L4.11 |
| MT-22 | N2 `duplicated()` | L4.17 |
| MT-23 | an immutable file mutated in an in-memory copy | L1.4 |
| MT-24 | fake DEC-049 in an in-memory copy of the decision log | L3.21 |
| MT-25 | Vietnamese-style number | L4.5 |
| MT-26 | a REUSED operand value changed | L3.10 |
| MT-27 | a PHASE 2 question deleted | L3.15 |
| MT-28 | an extra raw read | L2.1 |
| MT-29 | POS precondition broken in an in-memory copy | L3.6 |
| MT-30 | `BUILD_DATE` used as a measurement input | L4.16 |
| MT-31 | formula written with numeric literals | L3.9 |
| MT-32 | a status column inserted into the no-status set | L3.18 |
| MT-33 | a harvest heading renamed in an in-memory copy | L3.23 |
| MT-34 | DCL-1 marked RESOLVED, or DEC-030 stated to override `plan.md` | L3.22 |
| MT-35 | a URL inserted in the report | L4.4 |
| MT-36 | a structural finding item set `blocks_phase2_start = true` without an Owner decision ID | L3.16 |
| MT-37 | a read of a file under `data/processed` | L4.15 |

## 20. Determinism tests

Three builds with `PYTHONHASHSEED` `0 → 1 → 0` plus the repository build; the report and the evidence must
be byte-identical. JSON: `sort_keys=True`, `allow_nan=False`. Every list sorted explicitly; no set
iteration. `BUILD_DATE` explicit; no clock read.

## 21. Raw integrity and execution boundary

`verify_raw_data()` 8/8 before and after every build and every validation run. Only the reads of contract
§6. Nothing written under `data/`. STEP 1.8 creates, reads, writes, or consults no split/Holdout artifact;
L1.6 and L4.15 enforce this within the governed boundary.

## 22. Expected artifacts

Contract §18: the contract, this plan, `scripts/phase1_handoff.py`, `docs/07-phase-1-handoff.md`,
`docs/evidence/07-phase-1-handoff/evidence.json`. 0 figures.

Report outline: 1 scope and boundaries · 2 erratum · 3 dictionary reconciliation · 4 coverage matrix ·
5 relationship/key audit · 6 provenance register · 7 leakage handoff · 8 carry-forward register ·
9 PHASE 2 Entry Contract · 10 readiness verdict · 11 provenance and determinism.

## 23. Commit boundary

Contract §19. After cook: no commit, no push; report to the Owner and stop.

## 24. Bookkeeping boundary

Contract §19 and §9. Separate commit, only with permission; `README.md` rows and journal sections appended;
historical journal entries unchanged; PHASE 1 closure is a separate Owner decision.

## 25. Stop conditions

Contract §20.

## 26. Risks

| Risk | Mitigation |
|---|---|
| Vietnamese Markdown handoff tables are harder to parse | exact anchors, pinned SHA-256, stop on failure (L3.23) |
| an undocumented rendering quirk in the dictionary | closed normalisation set; stop rather than widen it |
| a non-zero M-3 … M-6 is over-read | contract §11 statements; carry-forward and escalation |
| the erratum is read as a rewrite of history | STEP 1.3 files untouched (L1.4) |
| scope creep toward a presence profile or has-history features | explicit non-goal; L4.14 |
| the verdict is gamed | recomputed by the validator (L3.20); MT-14, MT-36 |
| a governance conflict is resolved silently | conflict principle; L3.22; MT-34 |
| raw reads are slow in mutation runs | output and source mutations reuse one in-process raw context; only MT-3 and MT-4 rebuild |

## 27. Owner decisions still required

None before cook. Later gates: review of the cook results; permissions for the technical commit, the
bookkeeping commit and the push; PHASE 1 closure; any future resolution of DCL-1; a definition of
"important business columns" if ever needed; the outcome of any M-3 … M-6 escalation.

## 28. Stage-to-requirement mapping

| Stage | Content | Source requirement | Gates |
|---|---|---|---|
| EXEC-1 | pre-checks, pins, boundary listing | IMM; C6 | L1.* |
| EXEC-2 | dictionary reconciliation | OQ-4(c) | L2.3, L3.13 |
| EXEC-3 | key-only raw reads with guards | OQ-2; OQ-4(a) | L2.1, L2.2, L2.4, L4.18 |
| EXEC-4 | M-1, M-2, X-1, X-6, erratum | B1; OQ-1; OQ-3; C2 | L3.1–L3.3, L3.11, L3.12 |
| EXEC-5 | P-1 … P-3, M-3 … M-6, X-7, X-8 | B2; C3; FP-B | L3.5–L3.7 |
| EXEC-6 | operand resolution, X-2 … X-5, DV-*, coverage matrix | PHASE 1 coverage table; OQ-8; R8; FP-C | L3.4, L3.8–L3.10, L3.14, L3.18 |
| EXEC-7 | deterministic carry-forward harvest | C4; OQ-5; OQ-7; C1 | L3.15, L3.16, L3.22, L3.23 |
| EXEC-8 | leakage handoff | C5; OQ-6; R8 | L3.17, L3.18 |
| EXEC-9 | PHASE 2 Entry Contract | OQ-11 | L3.19 |
| EXEC-10 | readiness verdict | FP-A | L3.20 |
| EXEC-11 | render the report, write the evidence | OQ-10; R7 | L4.1–L4.9, L4.19, L4.20 |
| EXEC-12 | full validation and raw post-check | governance | all 53 |
| EXEC-13 | determinism | §20 | — |
| EXEC-14 | mutation tests | §19 | — |
| EXEC-15 | Owner review packet; no commit | per-STEP governance | — |
| EXEC-16 | commits, only with permission | §23, §24 | — |
