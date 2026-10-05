# Feature-table assembly and final feature contract

**Verdict: PASS**

Every predictor of the assembled table is a CANDIDATE built by an earlier block. Assembly changes no value and adds no feature. A candidate is not an eligible feature (STEP 2.8 audit and threshold) and not a model predictor (chosen in PHASE 3); no final feature count is fixed.

The seven blocks are sorted by `SK_ID_CURR` and their key arrays must equal the members of the partition exactly; their columns are then placed side by side: the key, the label and the application predictors, followed by the predictors of bureau, bureau_balance, previous, installments, pos and card in their recorded contract order. There is no join, no cast, no fill and no computation on any value.

## 1. Inputs and integrity

| Block | Evidence | Development file SHA-256 | Columns |
|---|---|---|---:|
| application | `docs/evidence/10-application-block/evidence.json` | `d698d74d220728aae7d5187cbedd54181cb9d21700609c2c07066891cd3760e8` | 121 |
| bureau | `docs/evidence/11-bureau-aggregation/evidence.json` | `90cc50b8379874dc44cf4c55fd41fff0cb12afe44c16b539ea918e9a54978fce` | 73 |
| bureau_balance | `docs/evidence/11-bureau-aggregation/evidence.json` | `a1aab7f5391678e18bb73ee76cd7129af7b4954ff2fdb33ae6012c00949a64c0` | 18 |
| previous | `docs/evidence/12-previous-installments-aggregation/previous/evidence.json` | `a43db0eddd431fade12227bfec8387810afc931ee4654918c18bfa0a6cb59995` | 183 |
| installments | `docs/evidence/12-previous-installments-aggregation/installments/evidence.json` | `ae176c917862c43d29831ebd5623ee5bbb90f27129d4d0775fe30656c4a43a80` | 21 |
| pos | `docs/evidence/13-pos-card-aggregation/evidence.json` | `e231fe93b1170aaa09fa81a888a70864e965ad5e769954ca1cf59a3e9e9b3acf` | 26 |
| card | `docs/evidence/13-pos-card-aggregation/evidence.json` | `e82ea41733b8521905f1f11f35a267d3b4f6d996f16a3120e76a8854689a2f95` | 72 |

Raw integrity problems before / after: 0 / 0. Raw SHA-256 unchanged: yes. Sealed membership and protected outputs verified: PASS. Every input file equals the hash recorded in its evidence.

## 2. Assembled tables

| Table | Path | Rows | Columns | File SHA-256 |
|---|---|---:|---:|---|
| Development | `data/processed/feature_table.parquet` | 246,008 | 508 | `d6ed122aef481b5f4240e3f176a1cf21c80e0f0e66bc68de769eba604ac3e376` |
| Holdout (sealed) | `data/sealed/holdout_feature_table.parquet` | — | 508 | `6dd1095bdae570ec358dd8976e3ac0da49ebee124e6f91b49890683ca6d5e027` |

Development rows equal the Development membership (246,008). The Holdout row count is not recorded.

## 3. Checks

| Group | Check | Result |
|---|---|---|
| boundary | `canonical_equivalence` | PASS |
| boundary | `conservation` | PASS |
| boundary | `disjointness` | PASS |
| boundary | `inputs_verified` | PASS |
| boundary | `membership_equal` | PASS |
| boundary | `schema` | PASS |
| boundary | `sealed_bytes_equal` | PASS |
| contract | `ablation` | PASS |
| contract | `columns` | PASS |
| contract | `contract_valid` | PASS |
| contract | `exclusions` | PASS |
| contract | `missing_semantics` | PASS |
| development | `columns` | PASS |
| development | `development_rows` | PASS |
| development | `independent_oracle` | PASS |
| development | `keys_equal_membership` | PASS |
| development | `row_and_block_order_invariance` | PASS |
| development | `values_equal_blocks` | PASS |
| provenance | `assessments_covered` | PASS |
| provenance | `audit_records_unchanged` | PASS |
| provenance | `block_provenance_verbatim` | PASS |
| provenance | `key_assessments_kept` | PASS |
| scans | `label_independence` | PASS |

An independent pandas implementation left-merges every block onto a spine of member keys with a one-to-one validation; its result must equal the assembled table bit for bit.

The Holdout table is assembled inside the access-controlled function of the split module, from sealed blocks whose bytes equal their recorded hashes, with the same assembly function as Development. Only booleans, hashes, the path and the column names leave it. No Holdout identifier, value, label or statistic is recorded, and no Holdout row count.

Both partitions are assembled compare-only first. Every Development, contract, provenance, scan and governance check runs on that candidate; only then is the sealed table written, or an existing seal confirmed byte for byte and never replaced. The Development table, the contract file, the evidence and this report follow.

## 4. Feature contract

The feature contract holds the fourteen fields of every column, copied from the block evidence with only `order` renumbered, and a file-level header. The application key entry is the single key entry; the key entries of the other blocks are kept verbatim in the header. The contract states policies; it holds no fitted value.

Contract file `artifacts/feature_contract.json`: 508 entries, SHA-256 `7e323c5fe4a662b10032462ec59a3b3e1da6a82b4e1dc9d1047d3e237f5fe5be`.

| Kind | dtype | Missing semantics | Entries |
|---|---|---|---:|
| key | int64 | NOT_APPLICABLE | 1 |
| label | int64 | NOT_APPLICABLE | 1 |
| predictor | double | NO_SOURCE_ROWS | 167 |
| predictor | double | UNRESOLVED | 65 |
| predictor | int64 | NOT_APPLICABLE | 220 |
| predictor | int64 | UNRESOLVED | 39 |
| predictor | string | UNRESOLVED | 15 |

| Ablation configuration | Predictors (DERIVED) |
|---|---:|
| A | 393 |
| B | 410 |
| C | 489 |
| D | 506 |

**Policies.**

- `categories`: Null for every column. No category vocabulary is fitted on Development or taken from the Holdout; vocabularies are produced inside the PHASE 3 preprocessing pipeline, fitted in fold-train.
- `clip`: No clipping in PHASE 2. Any clipping parameter is fitted in fold-train or set by an Owner-approved domain rule in the phase that uses it.
- `excluded`: CODE_GENDER stays in the separate fairness artifact and is never a predictor.
- `fitted_parameters`: This contract does not close the data-derived decisions: the leakage threshold value belongs to STEP 2.8; fitted preprocessing parameters, any fitted category vocabulary and any approved 365243 treatment belong to PHASE 3.
- `missing_semantics`: Vocabulary UNRESOLVED, NOT_APPLICABLE, NO_SOURCE_ROWS. Raw application predictors are UNRESOLVED; derived int64 columns are NOT_APPLICABLE and never missing; derived double columns are NO_SOURCE_ROWS. Nothing is filled.
- `value_365243`: Kept unchanged in PHASE 2 with no meaning asserted. Any treatment is decided in PHASE 3 with Owner approval, inside the preprocessing pipeline, fitted in fold-train where it depends on data and never on the Holdout.

## 5. Provenance

Feature-level leakage fields are copied verbatim. The block-level and structural provenance, the coverage records and the audit-record features of every block evidence are kept verbatim in the header. Evidence 11 records the two `bureau_balance.csv:MONTHS_BALANCE` assessments at both levels; that closed record is reproduced as recorded. No leakage conclusion is drawn; eligibility is decided in STEP 2.8.

| Evidence | Blocks | Audit-record features |
|---|---|---:|
| `docs/evidence/10-application-block/evidence.json` | application | 7 |
| `docs/evidence/11-bureau-aggregation/evidence.json` | bureau, bureau_balance | 12 |
| `docs/evidence/12-previous-installments-aggregation/previous/evidence.json` | previous | 0 |
| `docs/evidence/12-previous-installments-aggregation/installments/evidence.json` | installments | 0 |
| `docs/evidence/13-pos-card-aggregation/evidence.json` | pos, card | 0 |

## 6. Carry-forward tracking

| Item | Status | Note | Destination |
|---|---|---|---|
| CF-M-3 | HANDLING RESOLVED + SEMANTIC CAUSE UNRESOLVED | 37,422 SK_ID_PREV (loans) absent from previous_application stay in the POS block; M-5 = 0 | STEP 2.9 closure |
| CF-M-4 | HANDLING RESOLVED + SEMANTIC CAUSE UNRESOLVED | 11,372 SK_ID_PREV (accounts) absent from previous_application stay in the CARD block; M-6 = 0 | STEP 2.9 closure |
| CF-365243 | DEFERRED TO PHASE 3 + SEMANTIC NOT ASSERTED | value kept unchanged in every block | PHASE 3 |
| CF-THRESHOLD | DECISION LOCATION RESOLVED, VALUE DEFERRED TO STEP 2.8 | decided from Development evidence only | STEP 2.8 |
| CF-N2 | RESOLVED | STEP 2.1 evidence under DEC-049 | STEP 2.9 closure record |
| CF-SAME-PERSON | ACCEPTED LIMITATION (DEC-050) | limitation carried verbatim | later governance and reporting |
| CF-DCL-2 | DEFERRED / NOT DEFINED IN STEP 2.7 | no ranking or importance | STEP 2.9, and PHASE 5 or 7 if needed |

## 7. Limitations

- Different `SK_ID_CURR` values cannot be assumed to represent different real-world persons beyond what the available dataset evidence can establish; same-person leakage across `SK_ID_CURR` is not claimed to be solved.
- The no-fit and access scans are defense in depth: they detect named calls, imports and literals, not behaviour built at runtime by other means.
- Scope-scan findings: 0. Access-scan violations: 0.

## 8. Reproduction

From the project root, with the pinned environment:

```
.venv/bin/python scripts/assemble_features.py build
.venv/bin/python scripts/assemble_features.py validate
.venv/bin/python scripts/assemble_features.py determinism
.venv/bin/python scripts/assemble_features.py regression
```

## 9. Provenance of this run

Python 3.12.4 · pandas 2.2.3 · pyarrow 25.0.1 · numpy 2.5.3. Governance counts: DEC 59 · DEC-049+ 11 · `[CHƯA CHỐT]` 8.

| Pinned evidence | SHA-256 |
|---|---|
| `docs/evidence/02-khao-sat-bureau/evidence.json` | `b8d8ecb17b44b364880c3270ec5297f65d47e0d72ebc0c2a9d70321e8dfa7db8` |
| `docs/evidence/03-khao-sat-previous/evidence.json` | `b9348465daa2b73761406681f5f09b80f8a7c6d147a65c13afcca6f0ef847cb2` |
| `docs/evidence/04-khao-sat-pos-card/evidence.json` | `1146b795792ca5f59ccd15dad12ca754332d78446703cb1f23d2f4e48a2576ce` |
| `docs/evidence/05-temporal-semantics/evidence.json` | `6f5e4b271ef441ea3d1b6965fffcee1668bb8b2feca577757ed18d036f2d9983` |
| `docs/evidence/06-leakage-evidence/evidence.json` | `ecde38cc8b1578d894dc8b83a8c8e0e9fa5b2e9ba3ec50ca7ba58df18988be0d` |
| `docs/evidence/07-phase-1-handoff/evidence.json` | `bbf9a42cea7e13d2f3cf396135d8bc25bd4d51e5bcfbb060ec525a4a49da2b76` |
| `docs/evidence/08-input-staging/evidence.json` | `d8ce45e401931142080d2cbdfc9eb1e816a2ebce5e946c1a2a96a9fdf8d8668a` |
| `docs/evidence/09-holdout-seal/evidence.json` | `a08e2708d85a6d4fd1f81d7ab402eb8ee647c6eefa49441f1f79acd4d3973508` |
| `docs/evidence/10-application-block/evidence.json` | `fc949385e0d41797e7c7b8c7a8888cdbde3a1b305f005d5185d63e9232be2b83` |
| `docs/evidence/11-bureau-aggregation/evidence.json` | `c4b62e2cee4a0bce398a075dfb32f04ff083db877d1350f8f0b6cfcab2888bdb` |
| `docs/evidence/11-bureau-aggregation/phase1-baseline-manifest.json` | `f07884b314d80cdc2c4b367072e372931f25f75cfa6367a7c8eb3046ae72e29f` |
| `docs/evidence/12-previous-installments-aggregation/previous/evidence.json` | `156c4ec32650f6b833990587cd20a4866c47ce9932f472c38dbe45a0db1e8061` |
| `docs/evidence/12-previous-installments-aggregation/installments/evidence.json` | `a98da3d4a33a51d27744ce2ceb82d825dbd220104c9eec917f2e72e0a6a700e4` |
| `docs/evidence/12-previous-installments-aggregation/evidence.json` | `627d7200dd9a29f8830cbe1d112fd317649c1f16593354c9d82e6b73a9d75cc9` |
| `docs/evidence/13-pos-card-aggregation/evidence.json` | `e14bdc1e05abc7e816fc3904f2f893493cd594bacc0ea28075c142c1df4b610f` |
