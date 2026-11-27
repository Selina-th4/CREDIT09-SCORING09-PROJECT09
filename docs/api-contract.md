# CREDIT09 API contract, version 3

**Status:** `docs/api-contract.md` (cell P8-10), version 3 of the API contract, final text, under the PHASE 8 protocol version 3 (row OD-P8-6). Built in STEP 8.4 from version 2 (47ef5123c9201d6d511ca2ace32034636b09348a72773bc578885363aab61e6a, row OD-P8-8) with only these changes: this title and this status; each Test cell of section 8.5 that named no node ID, now naming the tests found at HEAD 57d9049 by `p84-code-test-map-02.py` (PHASE 5 to PHASE 8 test modules only; corrected by the independent closure review `review-p84-closure-independent-01.md`, c0a82f70961cca78f60edb11c71a6d9267b4a6dfae5836aa477ec825466a9f32) or reading "no PHASE 5 to PHASE 8 test module names this reason"; the Test cells of section 8.3 whose named test did not hold the code, corrected by that review; the check run named by row OD-P8-9 in section 8.2; the version entry of section 9. No code, field, endpoint, HTTP status or Test kind changed. Version 2 was built in turn 6A of the session "Phase 8 Step 8.2" on 2026-11-27 (STEP 8.2 Pha 3) from version 1 (bbe4884a24eb534271b5666c87a36ca7f484258d35ec0b0c26e120cb1d4f42fd, rows OD-P8-3 to OD-P8-5) with these corrections applied once (Q-P82-8 (a)):
- the corrections list `api-contract-corrections-p82-01.md` (7b0fdbd922a61149a00c5a27d042fb6e28d7697d1d62ae186464a66d73a8193c);
- the findings of the independent code review `review-p82-code-report-draft-01.md` (3faf291cb6dce4294438338f6265a9cc31edce94d85aaa651b63f05d00a3f572), as the Owner decided at about 17:58 (`owner-words-review-fixes-1758.txt`, 6eb50ba716f080012108b3e631f12b5cbd1e35289a44214811cbd18f6463bf8e).

It is committed by the Owner in the closure commit C1 of STEP 8.4 with row OD-P8-10. It makes sections 6 to 8 of the PHASE 8 protocol concrete. Every output is simulated, never an official score, a credit policy or an offer; a What-if result is a model response, not a cause. Examples carry only forms of committed cells or `<value>` placeholders.

Labels: [SOURCE] read in a named file at the line given; [INFERENCE] reasoning to be checked; [UNVERIFIED] not yet shown by a test or a read.

## 0. Sources

- PHASE 8 protocol version 3 (row OD-P8-6); `docs/whatif-business-logic-contract.md`; `docs/whatif-demo-fixtures.md`; `docs/business-labels.md`; `docs/business-labels-vi.md` (cell P8-15, row OD-P8-7).
- At HEAD a4b282f: `src/explain/whatif.py`, `tree_shap.py`, `reason_codes.py`, `locked_model.py`, `business_labels.py`; `src/pipeline/whatif_runs.py`, `scoring_runs.py`; `src/scoring/assessment.py`, `score.py`, `limit.py`, `grades.py`; `src/models/opening.py`, `scorer.py`; `tests/explain_synthetic.py`.
- For the fill rule: `src/features/aggregation.py`, `bureau.py`, `previous.py`, `installments.py`, `pos_card.py` and `src/contracts/feature_contract.py`.
- The API package `src/api/` and the modules `src/pipeline/demo_profiles.py`, `display_labels.py`, `api_oracle.py` and `api_check_runs.py` of STEP 8.2.

## 1. Rules

- Base URL `http://127.0.0.1:8000/api/v1`: the loopback address only (cell P8-7, port 8000; API constants `HOST` and `PORT`); no CORS (the PHASE 9 server-side proxy calls it); no authentication (a limitation of a local demo).
- Synthetic profiles only, each marked `synthetic: true`; no Development row and no row of the test split opened in PHASE 4 is read or served.
- The interface derives nothing; the API only selects, projects and serialises engine output and the label documents; no score, grade, limit, range, rounding or code arithmetic in the API package.
- Floats by the shortest round-trip form; a missing float as `null`; `NaN` and infinity never emitted; the request reader accepts the tokens `NaN`, `Infinity`, `-Infinity`.
- No stack trace, path, internal URL, artifact name, hash or text of a committed row in a body, other than the commit of `/health`; no evaluation time in any body.

## 2. Notation of source paths

| Symbol | Meaning | Source |
|---|---|---|
| `C` | output of `whatif_runs.phase6_composition(entry, rows, income_field=…, tau=…, k=…, cells=…, cut_points=…, order=…)` on the one stored profile row; keys `explanation`, `reason_codes`, `assessed` | `whatif_runs.py` lines 486 to 501 |
| `C.row` | `C["assessed"]["rows"][0]` | `assessment.py` lines 171 to 174 |
| `S` | `whatif.side_summary(C)` | `whatif.py` lines 354 to 363 |
| `P` | `whatif.field_points(entry, C, rows, W["editable"], income_field=…, cells=…, cut_points=…)` | `whatif.py` lines 338 to 351 |
| `R` | output of `whatif.run_scenario(entry, base_row, edits, whatif_cells=…, cells=…, cut_points=…, tau=…, k=…, order=…, non_predictors=…)` | `whatif.py` lines 389 to 425 |
| `D` | `R["difference"]` | `whatif.py` lines 366 to 386 |
| `W` | output of `whatif_runs.compare_whatif_cells(config, tokens, with_ends=True)` | `whatif_runs.py` lines 209 to 247 |
| `P7` | output of `whatif_runs.phase7_tokens(repository_root)` | `whatif_runs.py` lines 88 to 109 |
| `store[id]` | the profile of identifier `id` built by the profile builder | protocol section 5 |
| `label(name)` | the row of `name` in `docs/business-labels.md` (text, mark) | `business_labels.py` lines 244 to 252 |
| `label_vi(name)` | the full Vietnamese label of `name` in `docs/business-labels-vi.md` | cell P8-15 |
| `label_vi_short(name)` | the short Vietnamese label of `name` in `docs/business-labels-vi.md`, at most 60 characters | cell P8-15, row OD-P8-7 |
| `grade_row(code)` | the row of a grade code in the grade table of `docs/business-labels-vi.md` (Vietnamese name, rank); count = its number of rows | cell P8-15, row OD-P8-7 |
| API constant | a value of the API package approved by a `[P8 …]` token of row OD-P8-3 | protocol section 13 |

## 3. Endpoints

| Method and path | Purpose | Calls | Envelope `status` on success |
|---|---|---|---|
| GET `/api/v1/health` | start state | start state | `ready` |
| GET `/api/v1/applications` | served profiles | store | `ready` |
| GET `/api/v1/applications/{id}` | shown fields of one profile | store, labels | `ready` |
| GET `/api/v1/applications/{id}/assessment` | simulated assessment | `phase6_composition`, `side_summary`, `field_points`, labels | `evaluated` |
| POST `/api/v1/applications/{id}/whatif` | What-if scenario | `run_scenario`, labels | `evaluated` |
| GET `/api/v1/whatif/rules` | editable fields and their rules | start state (`W`), labels | `ready` |
| GET `/api/v1/codes` | enumerated code list of section 8 | API constants | `ready` (also when the service is `not-ready`) |

The framework's own OpenAPI page (`/docs`, `/openapi.json`) is served on the loopback address. It declares the What-if request body of section 5 with its example, and the assessment example of section 10 (forms and placeholders only). Validation of the body stays with the engine.

## 4. Envelope (every response)

| Field | Type | Source |
|---|---|---|
| `api_version` | string, `v1` | API constant (cell P8-4) |
| `simulated` | boolean, always `true` | API constant |
| `statement` | string | `whatif.STATEMENT` (`whatif.py` line 56); in every assessment and What-if response, a refused one included, and in no other |
| `status` | `ready`, `not-ready`, `evaluated`, `refused` or `error` | section 7 |
| `refusals` | list of code records | engine, start or API layer |
| `warnings` | list of code records | engine |
| `result` | object or `null` | section 6 |

**Code record:** `{"code": string, "field": string or null, "side": "base", "scenario" or null}`, as the engine builds it (`whatif.py` lines 88 to 89); the API adds no key; order is the engine's, never reordered or filtered.

## 5. Request of the What-if endpoint

| Item | Rule |
|---|---|
| Body | a JSON object `{"edits": [ {"field": string, "value": any JSON value}, … ]}`, read as bytes and decoded by the standard library reader |
| Element mapping | an element that is an object with exactly the keys `field` and `value` becomes the pair (field, value); any other element is passed unchanged, so `scenario-malformed` comes from the engine (`whatif.py` lines 182 to 190) |
| `edits` not an array | passed unchanged; the engine gives `scenario-malformed` |
| Body not JSON, not UTF-8, nested too deeply for the reader, or not an object | `request-malformed`, HTTP 400 |
| Object without `edits`, or with another key | `request-malformed`, HTTP 400 (cell P8-12) |
| Values | passed untouched; `NaN` and `Infinity` tokens become floats (F-23 `value-missing-not-allowed`, F-25 `value-not-finite`) |
| Validation response of the framework | replaced; echoes no input value and no location |
| OpenAPI | the body schema and the example of section 10 are declared on the route; they describe the body only |

## 6. Response payloads (`result`), field by field

### 6.1 GET `/health`

| Field | Type | Source |
|---|---|---|
| `state` | `ready` or `not-ready` | start state |
| `commit` | string, the HEAD commit read at start, or `null` when the start refused before the commit was read | `P7["commit"]` (`whatif_runs.py` line 102); the one hash allowed in a body, not a proof that the tree equals it |
| start reasons | in the envelope `refusals`, `field` and `side` null | section 8.5 |

HTTP 503 when `not-ready` (cell P8-3).

### 6.2 GET `/applications`

| Field | Type | Source |
|---|---|---|
| `applications` | list in store order | store |
| `applications[].id` | `demo-a` (B-1), `demo-b` (B-2), `demo-c` (B-3) | API constant (cell P8-1) |
| `applications[].display_name` | "Hồ sơ minh hoạ A", "Hồ sơ minh hoạ B", "Hồ sơ minh hoạ C" | API constant (cell P8-1) |
| `applications[].synthetic` | `true` | API constant |

No extra demo profile in version 1 (cell P8-1). Forms of the four fixed fields (cell P8-2):
- B-1:
  - income: the midpoint between the lower end of W-4 and the midpoint of W-4 of `AMT_INCOME_TOTAL`;
  - annuity: the same form on `AMT_ANNUITY`;
  - `AMT_CREDIT`: the upper end of W-2 of `AMT_ANNUITY`;
  - `AMT_GOODS_PRICE`: the form of `AMT_CREDIT`.
- B-2: as B-1, with `AMT_CREDIT` and `AMT_GOODS_PRICE` the lower end of W-4 of `AMT_ANNUITY`.
- B-3: as B-1, with income missing.

The fill rule is that of protocol section 5, amended by row OD-P8-6. Each profile is a customer with no row in the six history blocks:
- has-history flags and count columns as the feature code gives such a customer;
- value statistics missing;
- every other predictor outside the fixed fields missing.

Values are materialised by script only.

### 6.3 GET `/applications/{id}`

| Field | Type | Source |
|---|---|---|
| `id`, `display_name`, `synthetic` | as 6.2 | store |
| `fields` | list in the order `W["editable"]`, then `AMT_CREDIT`, `AMT_GOODS_PRICE` | store |
| `fields[].name` | string | the column name |
| `fields[].value` | number or `null` | `store[id][name]`; `null` for a missing value (B-3 income) |
| `fields[].editable` | boolean | `name in W["editable"]` |
| `fields[].label_en` | string | `label(name)` text |
| `fields[].label_mark` | `official` or `derived` | `label(name)` mark |
| `fields[].label_vi` | string | `label_vi(name)` |
| `fields[].label_vi_short` | string | `label_vi_short(name)` |

### 6.4 GET `/applications/{id}/assessment`

| Field | Type | Source |
|---|---|---|
| `score` | number, unclipped | `S["score"]` = `C.row["score"]` |
| `shown_score` | number | `S["shown_score"]` = `C.row["shown"]["score"]` |
| `decimals` | integer | `S["decimals"]` |
| `clipped` | boolean | `S["clipped"]` |
| `approximate` | boolean | `S["approximate"]` |
| `grade` | string, `G1` to `G<n>`, `G1` the worst grade (lowest scores) | `S["grade"]` (`assessment.py` lines 157, 172; `grades.py` lines 3, 51 to 54) |
| `grade_info` | `{code, name_vi, rank, count}` | `code` = `S["grade"]`; `name_vi`, `rank` = `grade_row(code)` from the grade table decided by the Owner (row OD-P8-7), rank 1 the best grade; `count` = the number of rows of the grade table, checked at start equal to cell C-6 |
| `limit` | number | `S["limit"]` |
| `limit_excluded` | boolean | `S["limit_excluded"]` |
| `reason_codes` | list of k, rank order | `S["reason_codes"]`; ranked by absolute contribution, ties by the feature-name record (`reason_codes.py` lines 37 to 39) |
| `reason_codes[].feature` | string | `S` |
| `reason_codes[].direction` | `raises risk`, `lowers risk` or `no effect` (risk of default, not the score) | `reason_codes.py` lines 13 to 22 |
| `reason_codes[].points` | number | `S`, from `C.row["shown"]["features"]` |
| `reason_codes[].label_en`, `label_mark`, `label_vi`, `label_vi_short` | string | `label(feature)`, `label_vi(feature)`, `label_vi_short(feature)` |
| `start_points` | number | `C.row["shown"]["base"]` (`assessment.py` lines 152, 165, 169) |
| `other_points` | number or `null` | `C.row["shown"]["other"]`: the shown score minus the shown base and feature points in an unclipped row (`score.shown_lines`, `score.py` lines 101 to 117); `null` when clipped (`assessment.py` line 167) |
| `editable_points` | list in the order `W["editable"]` of `{field, points, label_en, label_mark, label_vi, label_vi_short}`; `points` number or `null` | `P[field]`; `null` for a field absent from the explanation names (`whatif.py` lines 344 to 346) |

The API never adds `start_points`, the points and `other_points`; their sum may differ from `shown_score` by rounding, and a clipped row has no other line. Refused (`ExplanationRefused`, `ScoringRefused` or `OpeningRefused` raised by `phase6_composition` or `field_points`): `status` `refused`, `result` `null`, reasons in `refusals` with side `null`.

### 6.5 POST `/applications/{id}/whatif`

| Field | Type | Source |
|---|---|---|
| `status` | `evaluated` or `refused` | `R["status"]`, equal to the envelope `status` |
| `refusals`, `warnings` | lists of code records | `R["refusals"]`, `R["warnings"]`, equal to the envelope lists |
| `difference` | object or `null` | `D` |
| `difference.simulated`, `difference.statement` | `true`, string | `D` |
| `difference.base`, `difference.scenario` | the fields of 6.4 from `score` to `reason_codes`, and `grade_info`, with the four label fields of 6.4 on each reason code | `D["base"]`, `D["scenario"]` (`side_summary` of each side); `grade_info` and labels as 6.4 |
| `difference.score_change`, `shown_score_change` | number | `D` |
| `difference.grade_changed` | boolean | `D` |
| `difference.limit_change` | number or `null` (a limit excluded) | `D` |
| `difference.reason_codes` | `{added, removed, kept}`, lists of feature names | `D` |
| `difference.edited_field_points` | object, field → `{base, scenario, change}`, each number or `null`; key order = edit order | `D` (`whatif.py` lines 372 to 375) |

The raw evaluations `R["base"]` and `R["scenario"]` are not served (cell P8-13).

### 6.6 GET `/whatif/rules`

| Field | Type | Source |
|---|---|---|
| `editable_fields` | list in the order `W["editable"]` | `W` |
| `editable_fields[].name` | string | `W["editable"]` |
| `editable_fields[].label_en`, `label_mark`, `label_vi`, `label_vi_short` | string | `label(name)`, `label_vi(name)`, `label_vi_short(name)` |
| `editable_fields[].rule` | `{integer, sign}` | `W["rules"][name]` |
| `editable_fields[].hard_range` | `{low, high}` | `W["hard_ends"][name]` (published ends of row OD-P7-6) |
| `editable_fields[].warning_range` | `{low, high}` | `W["warning_ends"][name]` |
| `editable_fields[].levels` | list or `null` | `W["levels"].get(name)` (W-5 NONE) |
| `editable_fields[].range_codes` | list of `{code, ends}` | `value-below-hard-range` → `{low}` of `hard_range`; `value-above-hard-range` → `{high}` of `hard_range`; `value-outside-warning-range` → `{low, high}` of `warning_range` |
| `cross_field_rules` | list of `{name, code, edited_field, base_field}` | `W["cross"]`; `code` = `cross-field-` + name (`whatif.py` line 84) |
| `never_editable` | list of `{class, code}` | API constant from business-logic contract section 2; no column name |

### 6.7 GET `/codes`

| Field | Type | Source |
|---|---|---|
| `codes` | list in the order of the tables of section 8 | API constant `CODES` |
| `codes[].code`, `class`, `http_status`, `side`, `test` | the columns Code, Class, HTTP (`null` for "not emitted"), Side and Test kind of section 8 | API constant |
| `codes[].message_key` | string, equal to `code` | cell P8-11 |

The served list equals the tables of section 8 row by row; a test reads this document and compares them in order (`tests/test_phase8_api_codes.py`). Node IDs stay in this document.

## 7. Endpoint × class

| Endpoint | Class | HTTP | Envelope `status` | Codes |
|---|---|---|---|---|
| every endpoint | normal answer | 200 | `ready` or `evaluated` | none, or the warnings of the engine |
| `/health` | start refused | 503 | `not-ready` | the start reasons |
| `/codes` | start refused | 200 | `ready` | none |
| every other endpoint | start refused | 503 | `error` | `service-not-ready` |
| What-if | input, base-row or evaluation refusal | 422 | `refused` | `R["refusals"]` in order |
| assessment | refusal of `phase6_composition` or `field_points` | 422 | `refused` | its reasons, side `null` |
| `/applications/{id}` and below | identifier outside the store | 404 | `error` | `application-not-found`, one identical body |
| What-if | body not JSON, not UTF-8, nested too deeply, not an object, without `edits` or with another key | 400 | `error` | `request-malformed` |
| any | unknown path | 404 | `error` | `path-not-found` |
| any | wrong method | 405 | `error` | `method-not-allowed` |
| any | another HTTP exception of the framework | 500 | `error` | `internal-error`, no detail |
| any | other exception | 500 | `error` | `internal-error`, no detail |

- Precedence: a service that is not ready answers `service-not-ready` first. Then an identifier outside the store answers 404 `application-not-found` before the What-if body is decoded, so an unknown identifier with a malformed body answers 404.
- Note [INFERENCE]: `run_scenario` calls `field_points` after the side evaluations (`whatif.py` lines 414 to 417), outside `_evaluated_side`. A `ScoringRefused` there would reach the API as an exception, hence `internal-error`. It cannot arise when both sides were assessed with the same cells.

## 8. Enumerated code list

Every code the API can return, each once, in the order of `/codes`. Each table has the same columns:
- **Class**, **HTTP** and **Side**.
- **Test kind**: `api-test` means a PHASE 8 test reaches the code; `engine-test` means a test of PHASE 5 to 7 at engine level; `not-reachable` means not reachable under the committed cells, with the reason.
- **Test**: the fixture of `docs/whatif-demo-fixtures.md`, the node ID, or the reason. Parametrized tests are named by function and case.

A code shared by two paths is listed in its first section, and its Test cell names the other path:
- the reasons of `assess` are also start reasons of `compare_with_tokens`;
- `platt-slope-not-positive` is also a start reason of the calibrator loader;
- `predictor-lists-missing` and `excluded-column-among-predictors` are also start reasons.

Not listed:
- `scores-empty-or-not-finite` (`grades.py` line 22): `assess` refuses a non-finite score first, at `score.py` lines 66 and 133;
- `probability-outside-the-open-interval` and `quantiles-malformed`: not on the API path;
- `order-differs-from-the-start`: a reason of the check run, never an API response.

The cross-field code of section 8.2 is typed from the name of the committed W-6 rule.

### 8.1 Refusals of cell W-7 (engine order, `whatif.py` lines 42 to 47)

| Code | Class | HTTP | Side | Test kind | Test |
|---|---|---|---|---|---|
| `scenario-malformed` | input | 422 | none | api-test | API test: F-36 and 11 other malformed scenarios (`tests/test_phase8_api_whatif.py`) |
| `field-unknown` | input | 422 | none | api-test | API test: F-34 |
| `field-duplicated` | input | 422 | none | api-test | API test: F-35 |
| `field-not-a-predictor` | input | 422 | none | api-test | API test: F-28, F-29, F-30 |
| `field-not-editable` | input | 422 | none | api-test | API test: F-31, F-32, F-33, F-37 |
| `value-type-malformed` | input | 422 | none | api-test | API test: F-26, F-27 |
| `value-not-finite` | input | 422 | none | api-test | API test: F-25 |
| `value-not-integer` | input | 422 | none | not-reachable | not reachable: W-3 has no integer rule; engine-level test `tests/test_phase7_whatif_validation.py::test_each_step_of_the_field_chain_refuses_with_one_code`, case (`COUNT_SYN`, 3.5) |
| `value-sign-not-allowed` | input | 422 | none | api-test | API test: F-21, F-22, F-37 |
| `value-missing-not-allowed` | input | 422 | none | api-test | API test: F-23, F-24, F-40 |
| `value-below-hard-range` | input | 422 | none | api-test | API test: F-10, F-19 |
| `value-above-hard-range` | input | 422 | none | api-test | API test: F-11, F-20, F-37 |
| `level-not-allowed` | input | 422 | none | not-reachable | not reachable: W-5 is NONE; engine-level test `tests/test_phase7_whatif_validation.py::test_each_step_of_the_field_chain_refuses_with_one_code`, case (`LEVEL_SYN`, "gamma") |
| `base-row-malformed` | base row | 422 | none | not-reachable | not reachable through the API (one-row profiles only); service-level fixture F-42; engine-level test `tests/test_phase7_whatif_validation.py::test_a_base_row_that_is_not_one_row_refuses` |
| `predictor-column-missing` | base row | 422 | none | not-reachable | not reachable through the API (every predictor column built); service-level fixture F-41; engine-level test `tests/test_phase7_whatif_validation.py::test_refusals_come_in_order_scenario_then_fields_then_base_row`; the same string as an explanation reason (`tree_shap.py` line 40) and an opening reason (`opening.py` line 226) is not reachable once the base-row check passed |
| `base-row-not-development` | base row, Development | not emitted | none | not-reachable | not reachable: the engine has no Development check; reserved; one identical `application-not-found` body for every identifier outside the store and a spy on the engine (`tests/test_phase8_api_purity.py`) |
| `residual-above-tau` | evaluation | 422 | base or scenario | api-test | API test on a synthetic entry, both sides and the assessment (`tests/test_phase8_api_whatif.py`); engine-level tests `tests/test_phase5_explain_tree_shap.py::test_local_output_above_tau_is_refused`, `tests/test_phase7_whatif_engine.py::test_a_residual_above_tau_refuses_with_its_side` |
| `production-value-not-finite` | evaluation | 422 | base or scenario | api-test | API test on synthetic entries whose Platt line saturates: both sides, the scenario only, the base only and the assessment, at engine level and through the API; `tree_shap.logit` at 0 and 1 (`tests/test_phase8_api_whatif.py`) |
| `model-not-loaded-through-the-locked-loader` | evaluation | 422 | base | not-reachable | not reachable through the API: the start loads the entry only by `load_locked_entry`; engine-level test `tests/test_phase7_whatif_engine.py::test_an_entry_not_built_by_the_locked_loader_refuses` |

### 8.2 Warnings of cell W-7

| Code | Class | HTTP | Side | Test kind | Test |
|---|---|---|---|---|---|
| `value-outside-warning-range` | warning | 200 | none | api-test | API test: F-06 to F-09, F-15 to F-18 |
| `value-beyond-model-clip` | warning | 200 | none | not-reachable | not reachable: no clipper on the tree branch (record W-9); engine-level test `tests/test_phase7_whatif_validation.py::test_a_value_beyond_the_fitted_clip_warns_without_its_bound` |
| `cross-field-annuity-above-credit` | warning | 200 | none | api-test | API test: F-38; the code is typed from the name of the W-6 rule, so a service on the synthetic world serves `cross-field-n2-above-n3` instead |
| `score-clipped` | warning | 200 | base or scenario | api-test | API test on a synthetic world with a narrow score range, both sides (`tests/test_phase8_api_whatif.py`); API against oracle in the check run of row OD-P8-9 |
| `limit-excluded` | warning | 200 | none | api-test | API test on a synthetic world with the exclude rule and no no-limit grade (`tests/test_phase8_api_whatif.py`); API against oracle in the check run of row OD-P8-9 |
| `no-change` | warning | 200 | none | api-test | API test: F-01, F-02 |

### 8.3 Evaluation reasons (side as the engine gives it; none in the assessment)

| Code | Class | HTTP | Side | Test kind | Test |
|---|---|---|---|---|---|
| `contribution-shape-differs` | evaluation | 422 | base or scenario | engine-test | `tree_shap.py` line 54; no engine-level test named |
| `schema-length-differs-from-the-contributions` | evaluation | 422 | base or scenario | engine-test | `tree_shap.py` line 62; `tests/test_phase5_explain_tree_shap.py::test_grouping_refuses_a_schema_of_another_length` |
| `column-without-source` | evaluation | 422 | base or scenario | engine-test | `tree_shap.py` line 67; `tests/test_phase5_explain_tree_shap.py::test_grouping_refuses_a_schema_of_another_length` |
| `platt-slope-not-positive` | evaluation | 422 | base or scenario | engine-test | `tree_shap.py` line 81; also a start reason of `opening.load_calibrator`; no engine-level test named |
| `k-malformed` | evaluation | 422 | base or scenario | engine-test | `reason_codes.py` line 30; `tests/test_phase5_explain_reason_codes.py::test_reason_codes_refuse_names_outside_the_record_and_a_bad_k` |
| `contributions-differ-from-the-names` | evaluation | 422 | base or scenario | engine-test | `reason_codes.py` line 33; no engine-level test named |
| `name-not-in-the-feature-name-record` | evaluation | 422 | base or scenario | engine-test | `reason_codes.py` line 36; `tests/test_phase5_explain_reason_codes.py::test_reason_codes_refuse_names_outside_the_record_and_a_bad_k` |
| `cells-malformed` | evaluation | 422 | base or scenario | engine-test | `assessment.py` line 72; not reachable (the start builds the cell object); no engine-level test named |
| `cell-C-1-unset` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_every_unset_cell_is_named` |
| `cell-C-2-unset` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_every_unset_cell_is_named` |
| `cell-C-3-unset` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_every_unset_cell_is_named` |
| `cell-C-4-unset` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_every_unset_cell_is_named` |
| `cell-C-5-unset` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_every_unset_cell_is_named` |
| `cell-C-6-unset` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_every_unset_cell_is_named` |
| `cell-C-7-unset` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_every_unset_cell_is_named` |
| `cell-C-8-unset` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_every_unset_cell_is_named` |
| `cell-C-9-unset` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_every_unset_cell_is_named` |
| `cell-C-10-unset` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_every_unset_cell_is_named` |
| `cell-C-11-unset` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_every_unset_cell_is_named` |
| `cell-C-12-unset` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_every_unset_cell_is_named` |
| `cell-C-13-unset` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_every_unset_cell_is_named` |
| `cell-C-14-unset` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_every_unset_cell_is_named` |
| `pdo-not-positive` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_each_invalid_cell_refuses_with_its_reason` |
| `anchor-score-not-finite` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_each_invalid_cell_refuses_with_its_reason` |
| `anchor-odds-not-positive` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_each_invalid_cell_refuses_with_its_reason` |
| `decimals-malformed` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_each_invalid_cell_refuses_with_its_reason` |
| `score-range-malformed` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_each_invalid_cell_refuses_with_its_reason` |
| `income-field-malformed` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_each_invalid_cell_refuses_with_its_reason` |
| `limit-unit-not-positive` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_each_invalid_cell_refuses_with_its_reason` |
| `missing-income-rule-malformed` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_each_invalid_cell_refuses_with_its_reason` |
| `missing-income-amount-malformed` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_each_invalid_cell_refuses_with_its_reason` |
| `missing-income-amount-without-fixed-rule` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_each_invalid_cell_refuses_with_its_reason` |
| `grade-count-malformed` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_each_invalid_cell_refuses_with_its_reason` |
| `quantiles-length-or-type-malformed` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_each_invalid_cell_refuses_with_its_reason` |
| `quantiles-outside-the-open-interval` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_each_invalid_cell_refuses_with_its_reason` |
| `quantiles-not-increasing` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_each_invalid_cell_refuses_with_its_reason` |
| `minimum-grade-count-malformed` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_each_invalid_cell_refuses_with_its_reason` |
| `caps-malformed` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_each_invalid_cell_refuses_with_its_reason` |
| `multiples-malformed` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_each_invalid_cell_refuses_with_its_reason` |
| `no-limit-grades-malformed` | evaluation | 422 | base or scenario | engine-test | `assessment.validate_cells` (lines 58 to 120); also a start reason of `compare_with_tokens`; `tests/test_phase6_scoring_assessment.py::test_each_invalid_cell_refuses_with_its_reason` |
| `cut-points-differ-from-the-grade-count` | evaluation | 422 | base or scenario | engine-test | `assessment.py` lines 127, 132; `tests/test_phase6_scoring_assessment.py::test_the_composite_refuses_rows_of_different_lengths_and_a_wrong_cut_count` |
| `rows-differ-in-length` | evaluation | 422 | base or scenario | engine-test | `assessment.py` line 150; `tests/test_phase6_scoring_assessment.py::test_the_composite_refuses_rows_of_different_lengths_and_a_wrong_cut_count` |
| `cut-points-malformed` | evaluation | 422 | base or scenario | engine-test | `grades.py` lines 43, 45; also a start reason of `committed_cut_points`; no engine-level test named |
| `cut-points-equal-or-decreasing` | evaluation | 422 | base or scenario | engine-test | `grades.py` line 47; also a start reason of `committed_cut_points`; no engine-level test named |
| `log-odds-not-finite` | evaluation | 422 | base or scenario | engine-test | `score.py` line 66; `tests/test_phase6_scoring_score.py::test_bad_formula_values_and_non_finite_log_odds_refuse` |
| `contribution-not-finite` | evaluation | 422 | base or scenario | engine-test | `score.py` line 84; no PHASE 5 to PHASE 8 test module names this reason |
| `chosen-feature-repeated` | evaluation | 422 | base or scenario | engine-test | `score.py` line 111; `tests/test_phase6_scoring_score.py::test_shown_lines_refuse_a_repeated_feature_and_bad_decimals` |
| `score-not-finite` | evaluation | 422 | base or scenario | engine-test | `score.py` line 133; no engine-level test named |
| `grades-malformed` | evaluation | 422 | base or scenario | engine-test | `limit.py` line 51; no PHASE 5 to PHASE 8 test module names this reason |
| `per-grade-cells-differ-in-length` | evaluation | 422 | base or scenario | engine-test | `limit.py` line 72; `tests/test_phase6_scoring_limit.py::test_malformed_limit_parameters_refuse` |
| `income-malformed` | evaluation | 422 | base or scenario | engine-test | `limit.py` line 90; no PHASE 5 to PHASE 8 test module names this reason |
| `income-differs-from-the-grades` | evaluation | 422 | base or scenario | engine-test | `limit.py` line 92; no PHASE 5 to PHASE 8 test module names this reason |
| `predictor-lists-missing` | evaluation | 422 | base or scenario | engine-test | `opening.py` line 210; also a start reason; no engine-level test named |
| `excluded-column-among-predictors` | evaluation | 422 | base or scenario | engine-test | `opening.py` line 213; also a start reason; no engine-level test named |
| `forest-clipping-bound-missing` | evaluation | 422 | base or scenario | engine-test | `opening.py` line 233; not reachable for a booster; no engine-level test named |

### 8.4 API layer (constants, token of row OD-P8-3)

| Code | Class | HTTP | Side | Test kind | Test |
|---|---|---|---|---|---|
| `request-malformed` | API layer | 400 | none | api-test | API test: not JSON, not an object, no `edits`, another key, not UTF-8, nested too deeply |
| `application-not-found` | API layer | 404 | none | api-test | API test: one identical body |
| `service-not-ready` | API layer | 503 | none | api-test | API test: every business endpoint after a refused start |
| `internal-error` | API layer | 500 | none | api-test | API test: a planted exception |
| `path-not-found` | API layer | 404 | none | api-test | API test |
| `method-not-allowed` | API layer | 405 | none | api-test | API test |

### 8.5 Start reasons (`/health`, `not-ready`, HTTP 503), in the order of the start steps

| Code | Class | HTTP | Side | Test kind | Test |
|---|---|---|---|---|---|
| `uncommitted-change` | start | 503 | none | api-test | `locked_model.committed_files`; API test `tests/test_phase8_api_labels.py::test_an_uncommitted_change_of_a_document_refuses` |
| `git-command-failed` | start | 503 | none | engine-test | `locked_model.committed_files`, and the reason of a blocked git call of `scorer._git_output` (`scorer.py` lines 179 to 183); no PHASE 5 to PHASE 8 test module names this reason |
| `head-moved` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `malformed-contract` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `protocol-register-row-missing-or-malformed` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_runs.py::test_a_protocol_that_differs_from_its_register_or_a_register_without_its_token_refuses` |
| `phase6-protocol-differs-from-the-register` | start | 503 | none | engine-test | engine-level test `tests/test_phase6_scoring_runs.py::test_a_protocol_that_differs_from_its_register_refuses` |
| `score-cells-token-malformed-or-repeated` | start | 503 | none | engine-test | engine-level test `tests/test_phase6_scoring_runs.py::test_a_malformed_or_repeated_token_refuses` (parametrized) |
| `grade-cells-token-malformed-or-repeated` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `limit-cells-token-malformed-or-repeated` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `cut-points-token-malformed-or-repeated` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `merged-grades-token-malformed-or-repeated` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `score-cells-token-missing` | start | 503 | none | engine-test | engine-level test `tests/test_phase6_scoring_runs.py::test_descriptive_lines_of_the_contract_and_protocol_are_not_taken_for_tokens`; engine-level test `tests/test_phase6_scoring_runs.py::test_an_unset_or_differing_cell_or_a_missing_token_refuses` (parametrized) |
| `grade-cells-token-missing` | start | 503 | none | engine-test | engine-level test `tests/test_phase6_scoring_runs.py::test_descriptive_lines_of_the_contract_and_protocol_are_not_taken_for_tokens` |
| `limit-cells-token-missing` | start | 503 | none | engine-test | engine-level test `tests/test_phase6_scoring_runs.py::test_descriptive_lines_of_the_contract_and_protocol_are_not_taken_for_tokens` |
| `cell-C-1-differs` | start | 503 | none | engine-test | engine-level test `tests/test_phase6_scoring_runs.py::test_an_unset_or_differing_cell_or_a_missing_token_refuses` (parametrized) |
| `cell-C-2-differs` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `cell-C-3-differs` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `cell-C-4-differs` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `cell-C-5-differs` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `cell-C-6-differs` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `cell-C-7-differs` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `cell-C-8-differs` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `cell-C-9-differs` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `cell-C-10-differs` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `cell-C-11-differs` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `cell-C-12-differs` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `cell-C-13-differs` | start | 503 | none | engine-test | engine-level test `tests/test_phase6_scoring_runs.py::test_an_unset_or_differing_cell_or_a_missing_token_refuses` (parametrized) |
| `cell-C-14-differs` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `cut-points-unset` | start | 503 | none | engine-test | engine-level test `tests/test_phase6_scoring_runs.py::test_cut_points_and_the_grade_map_must_match_their_tokens`; engine-level test `tests/test_phase6_scoring_runs.py::test_the_grades_run_refuses_without_committed_cut_points` |
| `cut-points-token-missing` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `cut-points-differ` | start | 503 | none | engine-test | engine-level test `tests/test_phase6_scoring_runs.py::test_cut_points_and_the_grade_map_must_match_their_tokens` |
| `merged-grade-map-differs` | start | 503 | none | engine-test | engine-level test `tests/test_phase6_scoring_runs.py::test_cut_points_and_the_grade_map_must_match_their_tokens` |
| `merged-grades-not-expected` | start | 503 | none | api-test | API constant; API test `tests/test_phase8_api_start.py`, step 04 |
| `AG-P5-0-token-missing-or-malformed` | start | 503 | none | engine-test | engine-level test `tests/test_phase5_explain_locked_model.py::test_phase5_token_repeated_or_malformed_refuses`; engine-level test `tests/test_phase5_explain_locked_model.py::test_phase5_tokens_refuse_when_a_row_is_absent` (parametrized), case `AG-P5-0` |
| `register-token-missing-or-malformed` | start | 503 | none | engine-test | engine-level test `tests/test_phase5_explain_locked_model.py::test_phase5_tokens_refuse_when_a_row_is_absent` (parametrized), case `register` |
| `choices-token-missing-or-malformed` | start | 503 | none | engine-test | engine-level test `tests/test_phase5_explain_locked_model.py::test_phase5_tokens_refuse_when_a_row_is_absent` (parametrized), case `choices` |
| `lrwoe-token-missing-or-malformed` | start | 503 | none | engine-test | engine-level test `tests/test_phase5_explain_locked_model.py::test_lrwoe_token_missing_refuses`; engine-level test `tests/test_phase5_explain_locked_model.py::test_lrwoe_token_naming_another_run_or_row_refuses`; engine-level test `tests/test_phase5_explain_runs.py::test_comparison_refuses_without_the_lrwoe_manifest_or_its_token`; engine-level test `tests/test_phase5_explain_locked_model.py::test_phase5_tokens_refuse_when_a_row_is_absent` (parametrized), case `lrwoe` |
| `families-token-missing-or-malformed` | start | 503 | none | engine-test | engine-level test `tests/test_phase5_explain_locked_model.py::test_phase5_tokens_refuse_when_a_row_is_absent` (parametrized), case `families` |
| `tau-token-malformed-or-repeated` | start | 503 | none | engine-test | engine-level test `tests/test_phase5_explain_locked_model.py::test_phase5_token_repeated_or_malformed_refuses` |
| `global_rows-token-malformed-or-repeated` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `phase5-protocol-differs-from-the-register` | start | 503 | none | engine-test | engine-level test `tests/test_phase5_explain_locked_model.py::test_phase5_tokens_refuse_a_protocol_other_than_the_register` |
| `tau-token-missing` | start | 503 | none | api-test | API constant; API test `tests/test_phase8_api_start.py`, step 06 |
| `phase7-protocol-differs-from-the-register` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_runs.py::test_a_protocol_that_differs_from_its_register_or_a_register_without_its_token_refuses` |
| `field-cells-token-malformed-or-repeated` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_runs.py::test_a_malformed_or_repeated_token_refuses` (parametrized) |
| `range-rule-cells-token-malformed-or-repeated` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `cross-field-cells-token-malformed-or-repeated` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `code-cells-token-malformed-or-repeated` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `range-ends-token-malformed-or-repeated` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_runs.py::test_a_malformed_or_repeated_token_refuses` (parametrized) |
| `row-choice-token-malformed-or-repeated` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_runs.py::test_a_malformed_or_repeated_row_choice_token_refuses` (parametrized) |
| `field-cells-token-missing` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_runs.py::test_descriptive_lines_are_not_taken_for_tokens` |
| `range-rule-cells-token-missing` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_runs.py::test_descriptive_lines_are_not_taken_for_tokens` |
| `cross-field-cells-token-missing` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_runs.py::test_descriptive_lines_are_not_taken_for_tokens` |
| `code-cells-token-missing` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_runs.py::test_descriptive_lines_are_not_taken_for_tokens`; engine-level test `tests/test_phase7_whatif_runs.py::test_a_missing_cell_token_or_ends_token_refuses` |
| `cell-W-1-unset` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_runs.py::test_an_absent_cell_refuses` (parametrized) |
| `cell-W-3-unset` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_runs.py::test_an_absent_cell_refuses` (parametrized) |
| `cell-W-5-unset` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_runs.py::test_an_absent_cell_refuses` (parametrized) |
| `cell-W-4-unset` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_runs.py::test_an_absent_cell_refuses` (parametrized) |
| `cell-W-2-unset` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_ranges.py::test_the_ranges_run_refuses_without_its_committed_cells`; engine-level test `tests/test_phase7_whatif_runs.py::test_an_absent_cell_refuses` (parametrized); engine-level test `tests/test_phase7_whatif_runs.py::test_the_check_run_refuses_without_the_committed_ends` |
| `cell-W-6-unset` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_runs.py::test_an_absent_cell_refuses` (parametrized) |
| `cell-W-7-unset` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_runs.py::test_an_absent_cell_refuses` (parametrized) |
| `cell-W-1-differs` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_runs.py::test_a_differing_cell_refuses` (parametrized) |
| `cell-W-3-differs` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_runs.py::test_a_differing_cell_refuses` (parametrized) |
| `cell-W-5-differs` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_runs.py::test_a_differing_cell_refuses` (parametrized) |
| `cell-W-4-differs` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_ranges.py::test_the_ranges_run_refuses_without_its_committed_cells`; engine-level test `tests/test_phase7_whatif_runs.py::test_a_differing_cell_refuses` (parametrized) |
| `cell-W-2-differs` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_runs.py::test_a_differing_cell_refuses` (parametrized) |
| `cell-W-6-differs` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_runs.py::test_a_differing_cell_refuses` (parametrized) |
| `cell-W-7-differs` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_runs.py::test_a_differing_cell_refuses` (parametrized) |
| `range-ends-token-missing` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_runs.py::test_a_missing_cell_token_or_ends_token_refuses` |
| `range-ends-token-differs` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_runs.py::test_an_ends_token_of_another_form_refuses` |
| `engine-codes-differ-from-W-7` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_runs.py::test_code_lists_that_differ_from_the_engine_refuse_even_when_they_match_their_token` |
| `lock-row-missing-or-not-approved` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `locked-entry-differs` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `phase4-protocol-differs-from-the-lock-row` | start | 503 | none | engine-test | engine-level test `tests/test_phase5_explain_locked_model.py::test_loader_refuses_each_hash_mismatch` (parametrized) |
| `refit-manifest-missing` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `refit-manifest-differs` | start | 503 | none | engine-test | engine-level test `tests/test_phase5_explain_locked_model.py::test_loader_refuses_each_hash_mismatch` (parametrized) |
| `refit-manifest-malformed` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `refit-manifest-does-not-list-the-model-alone` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `refit-missing` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `calibrator-missing` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `refit-differs` | start | 503 | none | engine-test | engine-level test `tests/test_phase5_explain_locked_model.py::test_loader_refuses_each_hash_mismatch` (parametrized); engine-level test `tests/test_phase5_explain_locked_model.py::test_loader_never_unpickles_before_the_hash_is_equal` |
| `refit-malformed` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `calibrator-differs` | start | 503 | none | engine-test | engine-level test `tests/test_phase5_explain_locked_model.py::test_loader_refuses_each_hash_mismatch` (parametrized) |
| `platt-not-converged` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `whatif-cells-malformed` | start | 503 | none | not-reachable | not reachable: the start always builds the cell object |
| `cell-W-1-malformed` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_validation.py::test_each_invalid_cell_refuses_with_its_reason` (parametrized) |
| `cell-W-1-field-not-a-predictor` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_validation.py::test_each_invalid_cell_refuses_with_its_reason` (parametrized) |
| `cell-W-3-malformed` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_validation.py::test_each_invalid_cell_refuses_with_its_reason` (parametrized) |
| `cell-W-2-malformed` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_validation.py::test_each_invalid_cell_refuses_with_its_reason` (parametrized) |
| `cell-W-4-malformed` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_validation.py::test_each_invalid_cell_refuses_with_its_reason` (parametrized) |
| `cell-W-4-outside-W-2` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_validation.py::test_each_invalid_cell_refuses_with_its_reason` (parametrized) |
| `cell-end-not-allowed-by-W-3` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_validation.py::test_each_invalid_cell_refuses_with_its_reason` (parametrized) |
| `cell-W-5-malformed` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_validation.py::test_each_invalid_cell_refuses_with_its_reason` (parametrized) |
| `cell-W-6-malformed` | start | 503 | none | engine-test | engine-level test `tests/test_phase7_whatif_validation.py::test_each_invalid_cell_refuses_with_its_reason` (parametrized) |
| `feature-contract-malformed` | start | 503 | none | engine-test | no PHASE 5 to PHASE 8 test module names this reason |
| `editable-field-not-an-identity-predictor` | start | 503 | none | engine-test | `whatif.editable_guard`; engine-level test `tests/test_phase7_whatif_engine.py::test_the_guard_refuses_a_derived_predictor_or_an_editable_field_that_is_not_an_identity` |
| `predictor-derived-from-an-editable-field` | start | 503 | none | engine-test | `whatif.editable_guard`; engine-level test `tests/test_phase7_whatif_engine.py::test_the_guard_refuses_a_derived_predictor_or_an_editable_field_that_is_not_an_identity` |
| `labels-vi-differs-from-the-token` | start | 503 | none | api-test | display check 11; API test `tests/test_phase8_api_labels.py` |
| `labels-vi-features-differ` | start | 503 | none | api-test | display check 11, a short label missing, empty, repeated or longer than 60 characters, and a name the API labels without a label or comparison fields other than the credit and goods roles; API tests `tests/test_phase8_api_labels.py`, `tests/test_phase8_api_start.py` |
| `grade-table-differs-from-the-grade-names` | start | 503 | none | api-test | display check 12; API test `tests/test_phase8_api_labels.py` |
| `feature-contract-entry-missing` | start | 503 | none | api-test | store build; API test `tests/test_phase8_api_profiles.py` |
| `feature-contract-entry-of-another-class` | start | 503 | none | api-test | store build; API test `tests/test_phase8_api_profiles.py` |
| `profile-roles-malformed` | start | 503 | none | api-test | store build; API test `tests/test_phase8_api_profiles.py` |
| `profile-condition-not-met` | start | 503 | none | api-test | store build, a condition of fixture spec section 1; API test `tests/test_phase8_api_profiles.py` |
| `start-check-failed` | start | 503 | none | api-test | API constant, any other exception at start, no type name; API test `tests/test_phase8_api_start.py` |

## 9. Versioning

- Prefix `/api/v1`, `api_version` `v1` in every envelope; a breaking change (a removed or renamed field, a changed type, a changed status of a class) is a new prefix by an Owner row; an added optional field is not breaking. Version 2 of this document adds `label_vi_short` and states rules already in force; no field is removed or retyped, so the prefix stays `/api/v1`. Version 3 is the final text: it changes no field, code, HTTP status, Test kind or prefix.
- Register:

| Version | Commit | SHA-256 | Row | Date |
|---|---|---|---|---|
| 1 | the commit of row OD-P8-3 | the SHA-256 written in row OD-P8-3 | OD-P8-3 | the date of that commit |
| 2 | the commit of the code row of STEP 8.2 | the SHA-256 written in that row | the code row of STEP 8.2 | the date of that commit |
| 3 | the commit C1 of STEP 8.4 | the SHA-256 written in row OD-P8-10 | OD-P8-10 | the date of that commit |

## 10. Examples (forms only)

Assessment of `demo-a`:

```json
{"api_version": "v1", "simulated": true, "statement": "simulated model response, not a cause",
 "status": "evaluated", "refusals": [], "warnings": [],
 "result": {"score": "<value>", "shown_score": "<value>", "decimals": "<cell C-4>", "clipped": false,
            "approximate": false, "grade": "<G-code>",
            "grade_info": {"code": "<G-code>", "name_vi": "<docs/business-labels-vi.md>", "rank": "<rank>", "count": "<cell C-6>"},
            "limit": "<value>", "limit_excluded": false,
            "reason_codes": [{"feature": "<source feature>", "direction": "lowers risk", "points": "<value>",
                              "label_en": "<docs/business-labels.md>", "label_mark": "official",
                              "label_vi": "<docs/business-labels-vi.md>", "label_vi_short": "<docs/business-labels-vi.md>"}],
            "start_points": "<value>", "other_points": "<value>",
            "editable_points": [{"field": "AMT_INCOME_TOTAL", "points": "<value>", "label_en": "<docs/business-labels.md>",
                                 "label_mark": "official", "label_vi": "<docs/business-labels-vi.md>",
                                 "label_vi_short": "<docs/business-labels-vi.md>"}]}}
```

What-if on `demo-a`, fixture F-06:

```json
{"edits": [{"field": "AMT_INCOME_TOTAL", "value": "<form: lower end of W-2 of AMT_INCOME_TOTAL>"}]}
```

Answer: `status` `evaluated`; `warnings` `[{"code": "value-outside-warning-range", "field": "AMT_INCOME_TOTAL", "side": null}]` then any `score-clipped` or `limit-excluded` record the engine gives; `result.difference` with `<value>` placeholders.

What-if F-37: `status` `refused`; `refusals` in order `field-not-editable` (`AMT_CREDIT`), `value-sign-not-allowed` (`AMT_INCOME_TOTAL`), `value-above-hard-range` (`AMT_ANNUITY`), each `side` `null`; `result.difference` `null`.

Identifier outside the store: HTTP 404, `status` `error`, `refusals` `[{"code": "application-not-found", "field": null, "side": null}]`, `result` `null`, one body for every such identifier.

## 11. Coverage of the interface field list (`questions-ui-01.md` section B)

| Field | Here |
|---|---|
| `profile_id` | `id` (6.2, 6.3) |
| `is_demo_profile` | `synthetic` (6.2, 6.3) |
| `evaluated_at` | not served (QD (a)) |
| `simulated`, `statement` | envelope |
| `shown_score`, `decimals`, `approximate`, `clipped`, `score` | 6.4 |
| `grade.code`, `name_vi`, `rank`, `count` | `grade`, `grade_info` (6.4) |
| `limit`, `limit_excluded` | 6.4 |
| `credit_amount` | `fields[]` `AMT_CREDIT` (6.3) |
| `start_score` | `start_points` (6.4) |
| `contributions[]` `feature_id`, `points`, `direction`, `rank`, `is_reason` | `reason_codes[]` and its order (6.4); `editable_points` for the two editable fields |
| `contributions[].label_vi`, `label_en_official` | `label_vi_short` for display and `label_vi` for the full text; `label_en` with `label_mark` |
| `others_points` | `other_points` (6.4) |
| `editable_fields[]` `name`, `label_vi`, `common_range`, `accepted_range` | 6.6 (`label_vi_short`, `label_vi`, `warning_range`, `hard_range`, `range_codes`) |
| `editable_fields[].base_value` | `fields[].value` (6.3) |
| What-if result fields | 6.5 |
| range ends with a range code | `range_codes` (6.6) |
| `request_ref` | not in version 1 (Step 9.0) |
| error kind | HTTP status and code (section 7) |

## 12. Notes for the interface

- `direction` names the effect on the risk of default, not on the score.
- `edited_field_points` is a JSON object keyed by field name; a JSON reader need not keep its key order.
- The What-if `result` repeats `status`, `refusals` and `warnings` of the envelope, and `difference` repeats `simulated` and `statement`, as the engine gives them.
- A service on a synthetic entry (cell P8-14) has synthetic field names; the interface takes every field name from `/whatif/rules` and `/applications/{id}` and hard-codes none.
- The interface shows `label_vi_short` in the reason list and the waterfall, and may show `label_vi` as the full text; it derives no label.
