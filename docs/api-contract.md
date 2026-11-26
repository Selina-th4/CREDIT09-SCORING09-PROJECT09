# CREDIT09 API contract, version 1

**Status:** `docs/api-contract.md` (cell P8-10), version 1 of the API contract, under the PHASE 8 protocol version 2 (row OD-P8-4); final text for commit (final-01), built in turn 3A of the session "Phase 8 Step 8.1" on 2026-11-26 from `api-contract-draft-02.md` (ecc6d4b0f8e3119c5d22d76e21d2149ececd5f6d3636c84cdd856af316bb21f0) with only this status line in the committed form, as listed in `p81-final-changes-01.md`; draft 02 was built from draft 01 (c296d5323b381ec45edea1be03e5b2160d9d30afae60199c4d9fa7492e6630b1) with the Owner's answers of STEP 8.1 applied (`owner-words-p81-recommended-2155.txt`, `owner-words-p81-values-2156.txt`, `owner-words-p81-port-2206.txt`); committed by the Owner with rows OD-P8-3 (cells), OD-P8-4 (protocol version 2) and OD-P8-5 (dependencies), before STEP 8.2 Pha 1. It makes sections 6 to 8 of the PHASE 8 protocol version 2 concrete for STEP 8.2. Every output is simulated, never an official score, a credit policy or an offer; a What-if result is a model response, not a cause. Examples carry only forms of committed cells or `<value>` placeholders.

Labels: [SOURCE] read in a named file at the line given; [INFERENCE] reasoning to be checked; [UNVERIFIED] to be shown at STEP 8.2.

## 0. Sources

PHASE 8 protocol version 2 (row OD-P8-4); `docs/whatif-business-logic-contract.md`; `docs/whatif-demo-fixtures.md`; `docs/business-labels.md`; `docs/business-labels-vi.md` (cell P8-15); at commit ff34748: `src/explain/whatif.py`, `src/pipeline/whatif_runs.py`, `src/explain/business_labels.py`, `src/scoring/assessment.py`, `src/scoring/grades.py`, `src/explain/tree_shap.py`, `src/explain/reason_codes.py`, `tests/explain_synthetic.py`. Statements on `src/scoring/score.py`, `limit.py`, `src/models/opening.py`, `src/explain/locked_model.py` and `src/pipeline/scoring_runs.py`, not read when this text was written, are marked [UNVERIFIED].

## 1. Rules

- Base URL `http://127.0.0.1:8000/api/v1`: the loopback address only (cell P8-7, port 8000); no CORS (the PHASE 9 server-side proxy calls it); no authentication (a limitation of a local demo).
- Synthetic profiles only, each marked `synthetic: true`; no Development row and no row of the test split opened in PHASE 4 is read or served.
- The interface derives nothing; the API only selects, projects and serialises engine output and the label documents; no score, grade, limit, range, rounding or code arithmetic in the API package.
- Floats by the shortest round-trip form; a missing float as `null`; `NaN` and infinity never emitted; the request reader accepts the tokens `NaN`, `Infinity`, `-Infinity`.
- No stack trace, path, internal URL, artifact name, hash or text of a committed row in a body, other than the commit of `/health`; no evaluation time in any body.

## 2. Notation of source paths

| Symbol | Meaning | Source |
|---|---|---|
| `C` | output of `whatif_runs.phase6_composition(entry, rows, income_field=…, tau=…, k=…, cells=…, cut_points=…)` on the one stored profile row; keys `explanation`, `reason_codes`, `assessed` | `whatif_runs.py` lines 486 to 501 |
| `C.row` | `C["assessed"]["rows"][0]` | `assessment.py` lines 171 to 174 |
| `S` | `whatif.side_summary(C)` | `whatif.py` lines 354 to 363 |
| `P` | `whatif.field_points(entry, C, rows, W["editable"], income_field=…, cells=…, cut_points=…)` | `whatif.py` lines 338 to 351 |
| `R` | output of `whatif.run_scenario(entry, base_row, edits, whatif_cells=…, cells=…, cut_points=…, tau=…, k=…, order=…, non_predictors=…)` | `whatif.py` lines 389 to 425 |
| `D` | `R["difference"]` | `whatif.py` lines 366 to 386 |
| `W` | output of `whatif_runs.compare_whatif_cells(config, tokens, with_ends=True)` | `whatif_runs.py` lines 209 to 247 |
| `P7` | output of `whatif_runs.phase7_tokens(repository_root)` | `whatif_runs.py` lines 88 to 109 |
| `store[id]` | the profile of identifier `id` built by the profile builder | protocol section 5 |
| `label(name)` | the row of `name` in `docs/business-labels.md` (text, mark) | `business_labels.py` lines 244 to 252 |
| `label_vi(name)` | the row of `name` in `docs/business-labels-vi.md` | cell P8-15 |
| `grade_row(code)` | the row of a grade code in the grade table of `docs/business-labels-vi.md` (Vietnamese name, rank); count = its number of rows | cell P8-15 |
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

## 4. Envelope (every response)

| Field | Type | Source |
|---|---|---|
| `api_version` | string, `v1` | API constant (cell P8-4) |
| `simulated` | boolean, always `true` | API constant |
| `statement` | string | `whatif.STATEMENT` (`whatif.py` line 56); only in the assessment and What-if responses |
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
| Body not JSON, or not an object | `request-malformed`, HTTP 400 |
| Object without `edits`, or with another key | `request-malformed`, HTTP 400 (cell P8-12) |
| Values | passed untouched; `NaN` and `Infinity` tokens become floats (F-23 `value-missing-not-allowed`, F-25 `value-not-finite`) |
| Validation response of the framework | replaced; echoes no input value and no location |

## 6. Response payloads (`result`), field by field

### 6.1 GET `/health`

| Field | Type | Source |
|---|---|---|
| `state` | `ready` or `not-ready` | start state |
| `commit` | string, the HEAD commit read at start | `P7["commit"]` (`whatif_runs.py` line 102); the one hash allowed in a body, not a proof that the tree equals it |
| start reasons | in the envelope `refusals`, `field` and `side` null | section 8.5 |

HTTP 503 when `not-ready` (cell P8-3).

### 6.2 GET `/applications`

| Field | Type | Source |
|---|---|---|
| `applications` | list in store order | store |
| `applications[].id` | `demo-a` (B-1), `demo-b` (B-2), `demo-c` (B-3) | API constant (cell P8-1) |
| `applications[].display_name` | "Hồ sơ minh hoạ A", "Hồ sơ minh hoạ B", "Hồ sơ minh hoạ C" | API constant (cell P8-1) |
| `applications[].synthetic` | `true` | API constant |

No extra demo profile in version 1 (cell P8-1). Forms of the four fixed fields (cell P8-2): B-1 income = the midpoint between the lower end of W-4 and the midpoint of W-4 of `AMT_INCOME_TOTAL`; annuity = the same form on `AMT_ANNUITY`; `AMT_CREDIT` = the upper end of W-2 of `AMT_ANNUITY`; `AMT_GOODS_PRICE` = the form of `AMT_CREDIT`. B-2: as B-1, `AMT_CREDIT` and `AMT_GOODS_PRICE` = the lower end of W-4 of `AMT_ANNUITY`. B-3: as B-1, income missing. Fill rule of protocol section 5 unchanged. Values materialised by script only.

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

### 6.4 GET `/applications/{id}/assessment`

| Field | Type | Source |
|---|---|---|
| `score` | number, unclipped | `S["score"]` = `C.row["score"]` |
| `shown_score` | number | `S["shown_score"]` = `C.row["shown"]["score"]` |
| `decimals` | integer | `S["decimals"]` |
| `clipped` | boolean | `S["clipped"]` |
| `approximate` | boolean | `S["approximate"]` |
| `grade` | string, `G1` to `G<n>`, `G1` the worst grade (lowest scores) | `S["grade"]` (`assessment.py` lines 157, 172; `grades.py` lines 3, 51 to 54) |
| `grade_info` | `{code, name_vi, rank, count}` | `code` = `S["grade"]`; `name_vi`, `rank` = `grade_row(code)`; `count` = the number of rows of the grade table (checked at start equal to cell C-6) |
| `limit` | number | `S["limit"]` |
| `limit_excluded` | boolean | `S["limit_excluded"]` |
| `reason_codes` | list of k, rank order | `S["reason_codes"]`; ranked by absolute contribution, ties by the feature-name record (`reason_codes.py` lines 37 to 39) |
| `reason_codes[].feature` | string | `S` |
| `reason_codes[].direction` | `raises risk`, `lowers risk` or `no effect` (risk of default, not the score) | `reason_codes.py` lines 13 to 22 |
| `reason_codes[].points` | number | `S`, from `C.row["shown"]["features"]` |
| `reason_codes[].label_en`, `label_mark`, `label_vi` | string | `label(feature)`, `label_vi(feature)` |
| `start_points` | number | `C.row["shown"]["base"]` (`assessment.py` lines 152, 165, 169) |
| `other_points` | number or `null` | `C.row["shown"]["other"]`; `null` when clipped (`assessment.py` line 167) [UNVERIFIED: the key in an unclipped row comes from `scoring.shown_lines`] |
| `editable_points` | list in the order `W["editable"]` of `{field, points, label_en, label_mark, label_vi}`; `points` number or `null` | `P[field]`; `null` for a field absent from the explanation names (`whatif.py` lines 344 to 346) |

The API never adds `start_points`, the points and `other_points`; their sum may differ from `shown_score` by rounding, and a clipped row has no other line. Refused (`ExplanationRefused`, `ScoringRefused` or `OpeningRefused` raised by `phase6_composition` or `field_points`): `status` `refused`, `result` `null`, reasons in `refusals` with side `null`.

### 6.5 POST `/applications/{id}/whatif`

| Field | Type | Source |
|---|---|---|
| `status` | `evaluated` or `refused` | `R["status"]`, equal to the envelope `status` |
| `refusals`, `warnings` | lists of code records | `R["refusals"]`, `R["warnings"]`, equal to the envelope lists |
| `difference` | object or `null` | `D` |
| `difference.simulated`, `difference.statement` | `true`, string | `D` |
| `difference.base`, `difference.scenario` | the fields of 6.4 from `score` to `reason_codes`, and `grade_info`, with labels | `D["base"]`, `D["scenario"]` (`side_summary` of each side); `grade_info` and labels as 6.4 |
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
| `editable_fields[].label_en`, `label_mark`, `label_vi` | string | `label(name)`, `label_vi(name)` |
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
| `codes` | list in the order of section 8 | API constant |
| `codes[].code`, `class`, `http_status`, `side` | as section 8 | API constant |
| `codes[].message_key` | string, equal to `code` | cell P8-11 |
| `codes[].test` | `api-test`, `engine-test` or `not-reachable` | API constant; node IDs only in section 8 of this document |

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
| What-if | body not JSON, not an object, without `edits` or with another key | 400 | `error` | `request-malformed` |
| any | unknown path | the framework's status | `error` | `path-not-found` |
| any | wrong method | the framework's status | `error` | `method-not-allowed` |
| any | other exception | 500 | `error` | `internal-error`, no detail |

Note [INFERENCE]: `run_scenario` calls `field_points` after the side evaluations (`whatif.py` lines 414 to 417), outside `_evaluated_side`; a `ScoringRefused` there would reach the API as an exception, hence `internal-error`; it cannot arise when both sides were assessed with the same cells.

## 8. Enumerated code list

Test column: "API test" with the fixture of `docs/whatif-demo-fixtures.md`; "engine-level test (node ID)"; or "not reachable, reason". Node IDs `[CHƯA XÁC ĐỊNH]` until STEP 8.2 Pha 0 names them from `tests/test_phase5_explain_*.py`, `tests/test_phase6_scoring_*.py` and `tests/test_phase7_whatif_*.py`; this document is then corrected once before the code commit.

### 8.1 Refusals of cell W-7 (engine order, `whatif.py` lines 42 to 47)

| Code | Class | HTTP | Side | Test |
|---|---|---|---|---|
| `scenario-malformed` | input | 422 | none | API test: F-36, each malformed element |
| `field-unknown` | input | 422 | none | API test: F-34 |
| `field-duplicated` | input | 422 | none | API test: F-35 |
| `field-not-a-predictor` | input | 422 | none | API test: F-28, F-29, F-30 |
| `field-not-editable` | input | 422 | none | API test: F-31, F-32, F-33, F-37 |
| `value-type-malformed` | input | 422 | none | API test: F-26, F-27 |
| `value-not-finite` | input | 422 | none | API test: F-25 |
| `value-not-integer` | input | 422 | none | not reachable: W-3 has no integer rule; engine-level test on synthetic cells |
| `value-sign-not-allowed` | input | 422 | none | API test: F-21, F-22, F-37 |
| `value-missing-not-allowed` | input | 422 | none | API test: F-23, F-24, F-40 |
| `value-below-hard-range` | input | 422 | none | API test: F-10, F-19 |
| `value-above-hard-range` | input | 422 | none | API test: F-11, F-20, F-37 |
| `level-not-allowed` | input | 422 | none | not reachable: W-5 is NONE; engine-level test on synthetic cells |
| `base-row-malformed` | base row | 422 | none | not reachable through the API (one-row profiles only); service-level test F-42 |
| `predictor-column-missing` | base row | 422 | none | not reachable through the API (every predictor column built); service-level test F-41; the same string as an explanation reason (`tree_shap.py` line 40) is not reachable once the base-row check passed [INFERENCE] |
| `base-row-not-development` | base row, Development | not emitted | none | not reachable: the engine has no Development check; reserved; API test: one identical `application-not-found` body for every identifier outside the store, and a spy on the engine |
| `residual-above-tau` | evaluation | 422 | `base` or `scenario`; none in the assessment | API test on a synthetic entry [UNVERIFIED: a synthetic τ that refuses]; engine-level test of PHASE 5 |
| `production-value-not-finite` | evaluation | 422 | as above | [UNVERIFIED] protocol section 7: each side through a synthetic entry, or recorded not reachable with the `logit` test (`tree_shap.py` lines 85 to 90) and an Owner decision |
| `model-not-loaded-through-the-locked-loader` | evaluation | 422 | `base` | not reachable through the API: the start loads the entry only by `load_locked_entry`; engine-level test of PHASE 7 |

### 8.2 Warnings of cell W-7

| Code | HTTP | Side | Test |
|---|---|---|---|
| `value-outside-warning-range` | 200 | none | API test: F-06 to F-09, F-15 to F-18 |
| `value-beyond-model-clip` | 200 | none | not reachable: no clipper on the tree branch (record W-9); engine-level test on synthetic cells |
| `cross-field-annuity-above-credit` | 200 | none | API test: F-38 |
| `score-clipped` | 200 | `base` or `scenario` | API test on a synthetic entry [UNVERIFIED: reachability]; API against oracle in the check run |
| `limit-excluded` | 200 | none | as `score-clipped` |
| `no-change` | 200 | none | API test: F-01, F-02 |

### 8.3 Evaluation reasons (class evaluation, HTTP 422, side as the engine gives it; none in the assessment)

Explanation: `contribution-shape-differs`, `schema-length-differs-from-the-contributions`, `column-without-source`, `platt-slope-not-positive` (`tree_shap.py` lines 54, 62, 67, 81), `k-malformed`, `contributions-differ-from-the-names`, `name-not-in-the-feature-name-record` (`reason_codes.py` lines 30, 33, 36). `assess`: `cells-malformed`, `cell-C-1-unset` to `cell-C-14-unset`, `pdo-not-positive`, `anchor-score-not-finite`, `anchor-odds-not-positive`, `decimals-malformed`, `score-range-malformed`, `income-field-malformed`, `limit-unit-not-positive`, `missing-income-rule-malformed`, `missing-income-amount-malformed`, `missing-income-amount-without-fixed-rule`, `grade-count-malformed`, `quantiles-length-or-type-malformed`, `quantiles-outside-the-open-interval`, `quantiles-not-increasing`, `minimum-grade-count-malformed`, `caps-malformed`, `multiples-malformed`, `no-limit-grades-malformed`, `cut-points-differ-from-the-grade-count`, `rows-differ-in-length` (`assessment.py` lines 69 to 150); `cut-points-malformed`, `cut-points-equal-or-decreasing` (`grades.py` lines 38 to 48). Test: not reachable under the committed cells and the locked entry [INFERENCE: the start compares the cells with their tokens]; engine-level tests of PHASE 5 and PHASE 6. The reasons of `score`, `limit` and of `OpeningRefused` [UNVERIFIED] are enumerated at STEP 8.2 Pha 0.

### 8.4 API layer (constants, token of row OD-P8-3)

| Code | HTTP | Test |
|---|---|---|
| `request-malformed` | 400 | API test (not JSON; not an object; no `edits`; another key) |
| `application-not-found` | 404 | API test (one identical body) |
| `service-not-ready` | 503 | API test, one per start step |
| `internal-error` | 500 | API test (planted exception) |
| `path-not-found` | the framework's status | API test |
| `method-not-allowed` | the framework's status | API test |

### 8.5 Start reasons (`/health`, `not-ready`, HTTP 503)

Ten start calls (`whatif_runs.py` lines 99 to 108, 129 to 154, 184 to 187, 219 to 246, 480, 545, 548, 560; `whatif.py` lines 129 to 171, 438, 446): `protocol-register-row-missing-or-malformed`, `phase7-protocol-differs-from-the-register`, `<token>-token-malformed-or-repeated` and `<token>-token-missing` (tokens `field-cells`, `range-rule-cells`, `cross-field-cells`, `code-cells`, `range-ends`, `row-choice`), `cell-W-n-unset`, `cell-W-n-differs`, `range-ends-token-missing`, `range-ends-token-differs`, `engine-codes-differ-from-W-7`, `whatif-cells-malformed`, `cell-W-1-malformed`, `cell-W-1-field-not-a-predictor`, `cell-W-2-malformed`, `cell-W-3-malformed`, `cell-W-4-malformed`, `cell-W-4-outside-W-2`, `cell-end-not-allowed-by-W-3`, `cell-W-5-malformed`, `cell-W-6-malformed`, `editable-field-not-an-identity-predictor`, `predictor-derived-from-an-editable-field`, `feature-contract-malformed`, `merged-grades-not-expected`, `tau-token-missing`; the reasons of `scoring_runs` and `locked_model` [UNVERIFIED, enumerated at STEP 8.2 Pha 0]. Display checks (protocol section 3): `labels-vi-differs-from-the-token`, `labels-vi-features-differ`, `grade-table-differs-from-the-grade-names`. Any other exception at start: `start-check-failed`, no type name. Test: one per start step and per display check with a planted refusal; one with an unexpected exception.

## 9. Versioning

- Prefix `/api/v1`, `api_version` `v1` in every envelope; a breaking change (a removed or renamed field, a changed type, a changed status of a class) is a new prefix by an Owner row; an added optional field is not breaking.
- Register:

| Version | Commit | SHA-256 | Row | Date |
|---|---|---|---|---|
| 1 | the commit of row OD-P8-3 | the SHA-256 written in row OD-P8-3 | OD-P8-3 | the date of that commit |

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
                              "label_vi": "<docs/business-labels-vi.md>"}],
            "start_points": "<value>", "other_points": "<value>",
            "editable_points": [{"field": "AMT_INCOME_TOTAL", "points": "<value>", "label_en": "Income of the client",
                                 "label_mark": "official", "label_vi": "<docs/business-labels-vi.md>"}]}}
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
| `contributions[].label_vi`, `label_en_official` | `label_vi`, `label_en` with `label_mark` |
| `others_points` | `other_points` (6.4) |
| `editable_fields[]` `name`, `label_vi`, `common_range`, `accepted_range` | 6.6 (`warning_range`, `hard_range`, `range_codes`) |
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
