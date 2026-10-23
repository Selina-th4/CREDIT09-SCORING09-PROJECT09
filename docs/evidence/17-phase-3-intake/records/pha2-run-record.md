# STEP 3.1 — Pha 2 run record (outside the repository)

Commands of the implementer in Pha 2 under AG-1 (`OD31-23`, granted 2026-10-23 at 18:28 +07; rows committed at
`a4071d78c458f973a9470285d5df8e63215880e6`) and the Owner's message of 18:28 (item 4). Runbook:
`pha2-runbook-draft-02.md`.

## Step 1 — code check (about 18:36 +07)

Command: `cd /Users/tranhien/CREDIT09-SCORING09-PROJECT09 && shasum -a 256 scripts/phase3_intake.py tests/test_phase3_intake.py`

| File | Recomputed SHA-256 | `OD31-23` | Result |
|---|---|---|---|
| `scripts/phase3_intake.py` | `e8bdc309a7c0268f19216f3c0377c5c3a388de76e6566f29fd4ec8cad017bbc2` | same | EQUAL |
| `tests/test_phase3_intake.py` | `f4777d43f7f59ad6730bb3fa9c124d90a77b4ed703f29b8373a3e45a34852550` | same | EQUAL |

## Step 2 — I11 (about 18:38 +07)

- `<BASETEMP>`: `/private/tmp/claude-501/-Users-tranhien-CREDIT09-SCORING09-PROJECT09/59ae2872-ecac-41f5-b5e2-512486a58503/scratchpad/pytest-basetemp-step31-i11-1838`;
  it did not exist before the run; the real path of the scratchpad equals its path (no symlink); outside the
  repository and outside the Owner-only folder.
- Command, as in the runbook with `<BASETEMP>` replaced:

```bash
cd /Users/tranhien/CREDIT09-SCORING09-PROJECT09 && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 /Users/tranhien/venvs/credit09-py312/bin/python -I -B -m pytest -c /Users/tranhien/CREDIT09-local-drafts/step31-execution/pytest-step31-empty.ini --rootdir=/Users/tranhien/CREDIT09-SCORING09-PROJECT09 --noconftest -p no:cacheprovider --import-mode=importlib --basetemp=/private/tmp/claude-501/-Users-tranhien-CREDIT09-SCORING09-PROJECT09/59ae2872-ecac-41f5-b5e2-512486a58503/scratchpad/pytest-basetemp-step31-i11-1838 -v tests/test_phase3_intake.py; echo "exit $?"
```

- Output, verbatim:

```text
============================= test session starts ==============================
platform darwin -- Python 3.12.4, pytest-9.1.1, pluggy-1.6.0 -- /Users/tranhien/venvs/credit09-py312/bin/python
rootdir: /Users/tranhien/CREDIT09-SCORING09-PROJECT09
configfile: ../CREDIT09-local-drafts/step31-execution/pytest-step31-empty.ini
collecting ... collected 80 items

tests/test_phase3_intake.py::test_a_complete_synthetic_run_writes_the_evidence_the_report_and_both_records PASSED [  1%]
tests/test_phase3_intake.py::test_the_evidence_records_the_contract_lineage_and_365243_findings PASSED [  2%]
tests/test_phase3_intake.py::test_the_open_record_and_the_outputs_never_hold_the_folder_argument PASSED [  3%]
tests/test_phase3_intake.py::test_the_folder_check_compares_absolute_paths_only PASSED [  5%]
tests/test_phase3_intake.py::test_an_output_holding_the_folder_argument_stops_the_run PASSED [  6%]
tests/test_phase3_intake.py::test_the_owner_records_hold_only_their_fixed_fields_and_nothing_of_them_is_published PASSED [  7%]
tests/test_phase3_intake.py::test_validate_passes_on_the_written_report_and_fails_on_a_changed_one PASSED [  8%]
tests/test_phase3_intake.py::test_validate_without_evidence_exits_3 PASSED [ 10%]
tests/test_phase3_intake.py::test_pin_results[pins0-EQUAL] PASSED        [ 11%]
tests/test_phase3_intake.py::test_pin_results[pins1-DIFFERENT] PASSED    [ 12%]
tests/test_phase3_intake.py::test_pin_results[pins2-MISSING] PASSED      [ 13%]
tests/test_phase3_intake.py::test_pin_results[pins3-REPEATED] PASSED     [ 15%]
tests/test_phase3_intake.py::test_a_different_pin_stops_before_any_further_read PASSED [ 16%]
tests/test_phase3_intake.py::test_an_extract_that_differs_from_its_record_blocks_the_run PASSED [ 17%]
tests/test_phase3_intake.py::test_identifier_checks[table_ids0-member_ids0-folds0-failing0] PASSED [ 18%]
tests/test_phase3_intake.py::test_identifier_checks[table_ids1-member_ids1-folds1-failing1] PASSED [ 20%]
tests/test_phase3_intake.py::test_identifier_checks[table_ids2-member_ids2-folds2-failing2] PASSED [ 21%]
tests/test_phase3_intake.py::test_identifier_checks[table_ids3-member_ids3-folds3-failing3] PASSED [ 22%]
tests/test_phase3_intake.py::test_identifier_checks[table_ids4-member_ids4-folds4-failing4] PASSED [ 23%]
tests/test_phase3_intake.py::test_identifier_checks[table_ids5-member_ids5-folds5-failing5] PASSED [ 25%]
tests/test_phase3_intake.py::test_identifier_checks[table_ids6-member_ids6-folds6-failing6] PASSED [ 26%]
tests/test_phase3_intake.py::test_a_missing_identifier_in_the_feature_table_fails PASSED [ 27%]
tests/test_phase3_intake.py::test_a_feature_table_id_outside_the_membership_stops_the_run_without_naming_it PASSED [ 28%]
tests/test_phase3_intake.py::test_membership_hashes_use_the_canonical_texts PASSED [ 30%]
tests/test_phase3_intake.py::test_the_ext_source_lineage_passes PASSED   [ 31%]
tests/test_phase3_intake.py::test_an_eligible_predictor_derived_from_ext_source_fails_the_lineage[extra0] PASSED [ 32%]
tests/test_phase3_intake.py::test_an_eligible_predictor_derived_from_ext_source_fails_the_lineage[extra1] PASSED [ 33%]
tests/test_phase3_intake.py::test_a_different_drop_list_or_an_unknown_lineage_blocks PASSED [ 35%]
tests/test_phase3_intake.py::test_a_missing_lineage_field_blocks_the_input_contract PASSED [ 36%]
tests/test_phase3_intake.py::test_lineage_columns_read_source_columns_and_derived_elements PASSED [ 37%]
tests/test_phase3_intake.py::test_the_binary_predictor_record_when_absent_and_when_present PASSED [ 38%]
tests/test_phase3_intake.py::test_input_contract_facts_report_differences_and_contradictions PASSED [ 40%]
tests/test_phase3_intake.py::test_the_positive_class_fact[values0-VERIFIED] PASSED [ 41%]
tests/test_phase3_intake.py::test_the_positive_class_fact[values1-CONTRADICTED] PASSED [ 42%]
tests/test_phase3_intake.py::test_the_positive_class_fact[values2-CONTRADICTED] PASSED [ 43%]
tests/test_phase3_intake.py::test_the_positive_class_fact[values3-CONTRADICTED] PASSED [ 45%]
tests/test_phase3_intake.py::test_a_target_outside_0_and_1_fails_the_input_contract PASSED [ 46%]
tests/test_phase3_intake.py::test_an_open_outside_the_allow_list_raises PASSED [ 47%]
tests/test_phase3_intake.py::test_an_owner_record_is_never_overwritten_or_written_inside_a_forbidden_folder PASSED [ 48%]
tests/test_phase3_intake.py::test_constant_column_cases_are_found_per_fold_train PASSED [ 50%]
tests/test_phase3_intake.py::test_category_frequency_counts_the_categories_below_each_threshold PASSED [ 51%]
tests/test_phase3_intake.py::test_the_category_record_schema[entries0-fields: an entry holds a field outside predictor, t, M and S] PASSED [ 52%]
tests/test_phase3_intake.py::test_the_category_record_schema[entries1-predictor: not a string predictor of the frozen contract] PASSED [ 53%]
tests/test_phase3_intake.py::test_the_category_record_schema[entries2-t: not a candidate threshold] PASSED [ 55%]
tests/test_phase3_intake.py::test_the_category_record_schema[entries3-M: not a class] PASSED [ 56%]
tests/test_phase3_intake.py::test_the_category_record_schema[entries4-S: neither same nor differs] PASSED [ 57%]
tests/test_phase3_intake.py::test_the_category_record_schema[entries5-entries: not one entry per string predictor and threshold] PASSED [ 58%]
tests/test_phase3_intake.py::test_a_reserved_token_flag_is_one_yes_or_no_per_string_predictor PASSED [ 60%]
tests/test_phase3_intake.py::test_the_365243_scan_records_evidence_and_chooses_no_handling PASSED [ 61%]
tests/test_phase3_intake.py::test_a_missing_official_description_blocks_before_any_owner_record PASSED [ 62%]
tests/test_phase3_intake.py::test_the_triage_is_complete_and_keeps_every_recorded_state PASSED [ 63%]
tests/test_phase3_intake.py::test_the_obligation_rows_are_complete PASSED [ 65%]
tests/test_phase3_intake.py::test_the_publication_allow_list_rejects_counts_unrounded_shares_and_classes[evidence0] PASSED [ 66%]
tests/test_phase3_intake.py::test_the_publication_allow_list_rejects_counts_unrounded_shares_and_classes[evidence1] PASSED [ 67%]
tests/test_phase3_intake.py::test_the_publication_allow_list_rejects_counts_unrounded_shares_and_classes[evidence2] PASSED [ 68%]
tests/test_phase3_intake.py::test_the_publication_allow_list_rejects_counts_unrounded_shares_and_classes[evidence3] PASSED [ 70%]
tests/test_phase3_intake.py::test_the_publication_allow_list_rejects_counts_unrounded_shares_and_classes[evidence4] PASSED [ 71%]
tests/test_phase3_intake.py::test_the_publication_allow_list_rejects_counts_unrounded_shares_and_classes[evidence5] PASSED [ 72%]
tests/test_phase3_intake.py::test_the_publication_allow_list_rejects_counts_unrounded_shares_and_classes[evidence6] PASSED [ 73%]
tests/test_phase3_intake.py::test_the_publication_allow_list_rejects_counts_unrounded_shares_and_classes[evidence7] PASSED [ 75%]
tests/test_phase3_intake.py::test_the_publication_allow_list_accepts_rounded_rates_hashes_statuses_and_text PASSED [ 76%]
tests/test_phase3_intake.py::test_rates_are_rounded_to_four_decimals PASSED [ 77%]
tests/test_phase3_intake.py::test_a_field_outside_the_allow_list_stops_the_run_before_the_evidence_is_written PASSED [ 78%]
tests/test_phase3_intake.py::test_a_category_record_that_fails_its_schema_is_not_written PASSED [ 80%]
tests/test_phase3_intake.py::test_a_constant_record_that_fails_its_schema_stops_the_run PASSED [ 81%]
tests/test_phase3_intake.py::test_a_loader_error_records_only_the_exception_class PASSED [ 82%]
tests/test_phase3_intake.py::test_a_static_scan_violation_stops_the_run PASSED [ 83%]
tests/test_phase3_intake.py::test_invalid_arguments_exit_3_and_write_nothing[argv0] PASSED [ 85%]
tests/test_phase3_intake.py::test_invalid_arguments_exit_3_and_write_nothing[argv1] PASSED [ 86%]
tests/test_phase3_intake.py::test_invalid_arguments_exit_3_and_write_nothing[argv2] PASSED [ 87%]
tests/test_phase3_intake.py::test_invalid_arguments_exit_3_and_write_nothing[argv3] PASSED [ 88%]
tests/test_phase3_intake.py::test_invalid_arguments_exit_3_and_write_nothing[argv4] PASSED [ 90%]
tests/test_phase3_intake.py::test_invalid_arguments_exit_3_and_write_nothing[argv5] PASSED [ 91%]
tests/test_phase3_intake.py::test_invalid_arguments_exit_3_and_write_nothing[argv6] PASSED [ 92%]
tests/test_phase3_intake.py::test_invalid_arguments_exit_3_and_write_nothing[argv7] PASSED [ 93%]
tests/test_phase3_intake.py::test_an_invalid_owner_folder_exits_3_and_writes_nothing PASSED [ 95%]
tests/test_phase3_intake.py::test_a_run_through_main_exits_0 PASSED      [ 96%]
tests/test_phase3_intake.py::test_an_interruption_exits_3_and_writes_nothing PASSED [ 97%]
tests/test_phase3_intake.py::test_an_unhandled_error_exits_3_with_the_class_only PASSED [ 98%]
tests/test_phase3_intake.py::test_exit_code_precedence_and_the_parts_rule PASSED [100%]

============================== 80 passed in 1.29s ==============================
exit 0
```

- Result: 80 node IDs collected, 80 PASSED, none failed, skipped or not run; exit 0. The synthetic tests named in
  `OD31-23` are among them: P9 (`test_a_category_record_that_fails_its_schema_is_not_written`), P10
  (`test_the_open_record_and_the_outputs_never_hold_the_folder_argument`) and I8
  (`test_the_publication_allow_list_rejects_counts_unrounded_shares_and_classes[evidence0]` to `[evidence7]`,
  `test_a_field_outside_the_allow_list_stops_the_run_before_the_evidence_is_written`).
- I11 by its §D definition: every node ID of the scope ran after its accepted proof and passed; none is BLOCKED or
  not run. Its evaluation point (after the last node ID, before the Development run) has been reached.

## After the run

`git status --porcelain -- scripts/phase3_intake.py tests/test_phase3_intake.py docs/evidence/17-phase-3-intake/evidence.json docs/17-phase-3-intake.md`:

```text
?? scripts/phase3_intake.py
?? tests/test_phase3_intake.py
```

Evidence 17 and `docs/17` absent: the tests wrote nothing to the repository. `__pycache__` was not listed (a project
hook blocks it); `-B` is the control. Steps 3 onward of the runbook are the Owner's.

## Calls refused before the run, and the FOLDER-PATH incident

- About 18:39 +07: the run command typed with the literal placeholder; zsh `parse error near ';'`; nothing executed.
- Between about 18:45 and 18:54 +07: `invalid arguments: folder: not an existing folder`, exit 3; `main` returns
  before `run` is called (read of `main` in `pha1-code-v5/phase3_intake.py` at about 19:14 +07).
- About 19:06 +07: FOLDER-PATH incident; record `incident-2026-10-23-folder-path-draft-01.md`, which holds no path.
- Owner decision of 19:23 +07, given after the run (a sequence deviation): the two refused calls were not the single
  Development run.

## Steps 3 to 7 — the Owner (Owner's terminal, macOS Terminal application)

- Before the run, from the Owner's pasted output: `history file: off`; `OF elsewhere`; `folder ok`; `entries: 0`;
  `a10 absent`; `a14 absent`; `S-1 before: exit 0`; `table: not a symlink`; `splits: not a symlink`. The line that set
  `OF` was not pasted.
- The single Development run, between about 19:15 and 19:20 +07 (no exact time stated), with the new Owner-only
  folder given only through `"$OF"`. Output, as pasted by the Owner:

```text
A.10: recorded in the Owner-only record
A.14: recorded in the Owner-only record
the development_ids, fold_assignment and splits.json SHA-256 values were written to evidence 17
I1 PASS
I2 PASS
I3 PENDING
I4 PASS
I5 PASS
I6 PASS
I7 PENDING
I8 PASS
I9 PENDING
I10 PENDING
I11 PENDING
I12-a PASS
I12-b PASS
I12 PASS
exit 0
```

- After the run, Owner-attested at 19:23 +07 without pasted output: `S-1 after: exit 0`; `a10 written`; `a14 written`
  (checked with `test -e`, not opened); evidence 17 and `docs/17` new; `unset OF`, scrollback cleared, window closed.

## Step 8 — validate (I10), the implementer (about 19:24 +07, under the Owner's decision of 19:23)

- `cd /Users/tranhien/CREDIT09-SCORING09-PROJECT09 && env -i HOME="$HOME" PATH=/usr/bin:/bin /Users/tranhien/venvs/credit09-py312/bin/python -I -B scripts/phase3_intake.py validate; echo "exit $?"`
  printed `I10 PASS` and `exit 0`.
- `git status --porcelain --` on the four STEP files: `?? docs/17-phase-3-intake.md`,
  `?? docs/evidence/17-phase-3-intake/evidence.json`, `?? scripts/phase3_intake.py`, `?? tests/test_phase3_intake.py`.
- `git diff --quiet HEAD -- plans/260925-roadmap-phase-0-10/protocol-phase-3.md docs/00-pham-vi-du-an.md`: exit 0.

## Note on I11

Evidence 17 records I11 as PENDING: the run has no access to the test result. I11 is PASS, recorded in the journal
before the run (commit `9b0390d21045928810c5c716de6ed4fd4e7c3a1e`). Evidence 17 is not edited; P8 is the only case in
which a recorded result is replaced. For the Owner at AG-2 and for the review of S-b.
