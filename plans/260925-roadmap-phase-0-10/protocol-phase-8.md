# PHASE 8 registered protocol

**Status:** Version 1, final text for commit (final-01), built in turn 3A of the session "Phase 8 Step 8.0" on 2026-11-26 (STEP 8.0 Pha 4) from `protocol-phase-8-draft-02.md` (5010a690625c51704704fe5ccbffecf6281b098a31d4cbe9812222bc43b0673d) with one correction decided by the Owner at 17:38 (`owner-words-simulated-1738.txt`, d924df6c12f5772cd18663eeb629a2c9203aad596d1e94246807ba9fa6d22a70: `simulated: true` in the envelope of every response, `statement` only in responses that hold a simulated output); every difference from draft 02 is listed in `p80-final-changes-01.md`. Draft 02 applied the findings R80-1 to R80-22 of the independent review `review-p80-protocol-report-draft-01.md` (ed6d4b0be819649b305c286eb72049440b702b7b549788f2d1d7f6cd3ac7bafc, PASS WITH FINDINGS), each by its proposed text fix as the Owner decided at about 17:27 (`owner-words-r80-decisions-1728.txt`, 1a44fc670df3e62400b53eaca30150ae73b0b676b424ef1e02aff9b3544278cf), listed in `p80-review-changes-01.md`. Draft 01 (6f827484361018302262f54a4aed7ca57e7606579f36893a071592c6d78da63a) was built from `plan-phase8-draft-01.md` (09925d66d245ca82477894965c2e5cf278317063bcdd377a8feb96d72880cd95) with the Owner's answers of 16:55 (`owner-words-qp8-answers-1655.txt`, 95787fe790ab50e4a2ffe117dbdd0bb164688c4def27c6e44853bd9c07f08bbe), option (a) for each of Q-P8-1 to Q-P8-14; all these records are kept outside the repository. Approved by the Owner by the commit of this text as `protocol-phase-8.md` in the roadmap plans folder with row OD-P8-2 of the PHASE 8 contract (AG-P8-0), before any PHASE 8 code. Every value that belongs to the Owner is a named `[CHƯA CHỐT]` cell of section 15, filled by a committed `OD-P8-n` row; no value is proposed by a session. No measured value, no count of the data, no cut point and no hash of row OD-P4-6, of row OD-P5-14, of row OD-P7-7 or of a file under `artifacts/` appears here.

The test split opened in PHASE 4 is never read in PHASE 8.

Labels: [SOURCE] read in a committed or named record; [INFERENCE] reasoning to be checked; [UNVERIFIED] to be shown by a read, a test or the Owner.

## 1. Status, version and change rule

Registered at AG-P8-0 as version 1. Any later change is an amendment: a new version with its own `OD-P8-n` row approved by the Owner, committed before the run or code it affects; a change of a rule, a cell or a code after a result it governs is known is refused, except a correction that changes no definition, gate or rule and is recorded as such. The start of every Pha recomputes the SHA-256 of the version in force against its approval row (section 16) and of `plan.md` and the PHASE 4 to PHASE 7 protocols against their registered values, and stops on a mismatch (M1).

## 2. Handoffs [SOURCE: the three rows read at STEP 8.0 Pha 1, `pha1-lines-p80-01.md`; row OD-P7-8 from `od-p7-8-row-draft-02.md`]

- **Row OD-P7-8, May use:** `src/explain/whatif.py` and `run_scenario` as the one What-if path; `src/pipeline/whatif_runs.py` with `compare_whatif_cells` and `compare_row_choice`; the cells W-1 to W-8 through their tokens of rows OD-P7-5 and OD-P7-6 and the PHASE 7 block of `src/config.py`, read only after the token comparison passes; the codes of W-7 and their order; `docs/whatif-business-logic-contract.md` and `docs/whatif-demo-fixtures.md`; the handoffs of rows OD-P6-11 and OD-P5-16.
- **Row OD-P7-8, Must preserve:** the PHASE 7 protocol version 2 and rows OD-P7-1 to OD-P7-8 unchanged; `assess` the one scoring path, `whatif.py` importing neither `score`, `grades` nor `limit`; purity; the What-if cells only in the PHASE 7 block, equal to their tokens; the score and the limit always simulated, a scenario a model response and not a cause; row OD-P7-7 read by no session; the ends of row OD-P7-6 the only published range values; the test split opened in PHASE 4 never read; the unlock log at count 1 with its one event; every item of row OD-P6-11 Must preserve.
- **Row OD-P7-8, Must not infer:** a causal effect of income or annuity, or an action; that a scenario inside W-4 field by field lies in the support of the training data; that the check-run percentiles describe every Development row; an affordability or debt-service judgement from annuity against income; the model's outputs on a demo fixture before the PHASE 8 oracle computes them; from N-5 of the independent review of the PHASE 6 closure, that the D1 distribution is out-of-sample or that per-fold monotonicity is a gate; that `base-row-not-development` is emitted or that `production-value-not-finite` is shown by a PHASE 7 test; every item of row OD-P6-11 Must not infer.
- **Row OD-P7-8, Must revalidate before any PHASE 8 use:** M1 on the PHASE 4 to PHASE 7 protocols; the revalidation of PHASE 7 protocol section 3 (row OD-P6-11); the SHA-256 of `whatif.py` and `whatif_runs.py` (equal at STEP 8.0 Pha 1); the What-if cells, ends and row choice against their tokens; block U; the expected codes of the demo fixtures, recomputed by the PHASE 8 oracle; from N-6 of the independent review of the PHASE 6 closure, a read of `docs/scoring-report.md` only under an Owner row.
- **Row OD-P6-11:** `assessment.assess` the one scoring path of What-if and of the API; the cells and cut points as written in `src/config.py`, read only after `compare_with_tokens` and `committed_cut_points` pass; `score_bands.json` never a source, PHASE 8 reading `src/config.py`; the score and the limit always simulated; Must not infer an official score, a credit policy or an offer, a causal effect, that the points of a clipped row sum to its shown score; Must revalidate M1, the PHASE 5 revalidation block, the eight pins of `src/explain/`, the PHASE 6 code files of row OD-P6-4 except `src/config.py`, `docs/business-labels.md` at HEAD, the cells and cut points against their tokens; carried: the demo fixtures of PHASE 8 and PHASE 9.
- **Row OD-P5-16:** the locked refit of xgboost-T and its Platt calibrator by the hashes of row OD-P4-6 checked by command before use; `src/explain/` with its eight pins; `docs/business-labels.md`; the reason-code function with its k; additivity within the τ of that row; Must not infer a causal effect from a contribution, a reason code from any model other than the locked entry, that rounded contributions sum exactly to a rounded score.
- **Row OD-P4-8:** no further read of the test split opened in PHASE 4; no significance claim between entries; no shift claim from a value outside the Development band; reason codes from the locked entry only.
- **Not used:** the published aggregates of `docs/scoring-report.md` and `docs/explanation-report.md`; no row asks for them [INFERENCE: the API serves per-profile outputs only].

### 2.1 PHASE 8 list of row OD-P7-8

| Item | Section | Test | Closure gate |
|---|---|---|---|
| `base-row-not-development` (how a non-Development request is reported) | 7 | every identifier outside the store gives one identical `application-not-found` body; a spy shows the engine called only with stored rows | P8-C2 |
| `production-value-not-finite` | 7 | on each side, at engine level and through the API, under the [UNVERIFIED] note of section 7 | P8-C2 |
| the living-cost question (residual income) | 14 | none (future work) | P8-C8 (wording) |
| the demo fixtures | 4, 5, 10 | the profile builder tests and the check run | P8-C3 |
| N-5 of the independent review of the PHASE 6 closure | 2, 11 | no response or document serves a D1 distribution or per-fold monotonicity, or calls them a gate or out-of-sample | P8-C8 |
| N-6 of the independent review of the PHASE 6 closure | 2 | no read of `docs/scoring-report.md` without an Owner row | P8-C5 |

N-5 of the independent review of the PHASE 7 closure (whether an upstream layer raises `production-value-not-finite`) is a different item, answered by section 7.

## 3. Start checks and revalidation

- **Start checks** (at every start of the service, once, fail-closed; Q-P8-13 (a)): the ten calls of the preflight of `whatif_runs.check_run` [SOURCE: `whatif_runs.py` lines 541 to 560], in that order: `scoring_runs.phase6_tokens`; `scoring_runs.compare_with_tokens(scoring_runs.config_cells(...))`; `scoring_runs.committed_cut_points`; `scoring_runs.committed_grade_map` absent; `locked_model.phase5_tokens` (τ and k present); `whatif_runs.phase7_tokens`; `whatif_runs.compare_whatif_cells(with_ends=True)`; `locked_model.load_locked_entry`; `whatif.validate_cells`; `whatif.editable_guard` on the feature contract. Any refusal, and any other exception, leaves the service `not-ready` with reason codes only (an exception by a code naming its type only, as `whatif_runs.main` does); no business endpoint is served then (section 7).
- `load_locked_entry` and the token readers refuse an uncommitted change of the files they read and a moved HEAD [SOURCE: `locked_model.py` lines 99 to 116]; the start does not check the rest of the tree. The refit manifest and calibrator paths are start parameters, never returned in a body.
- **Revalidation** (STEP 8.0 Pha 1, the Owner's block; the preflight of the check run): M1; the four values of row OD-P4-6 (the PHASE 5 revalidation); the eight pins of `src/explain/`; the PHASE 6 code files of row OD-P6-4 other than `src/config.py`; `whatif.py` and `whatif_runs.py` against row OD-P7-8; `docs/business-labels.md` at HEAD covering every source feature; the cells, cut points and merged grades against their tokens; the What-if cells, ends and row choice against their tokens; the unlock log; block U. A line other than equal is a STOP.
- No session starts the service on the locked entry: only the Owner's runs load it (sections 4 and 10); sessions and tests use the synthetic locked entry of `tests/explain_synthetic.py` [UNVERIFIED: its use for the API is shown at STEP 8.2 Pha 0].
- No new model, refit, calibrator, cell, cut point or rule of PHASE 4 to PHASE 7.

## 4. Data scope (Q-P8-1 (a))

- The API serves **synthetic profiles only**: the bases of the fixture spec that are one well-formed row (B-1, B-2, B-3) and the extra demo profiles of cell P8-1, each built by the profile builder of section 5. A profile is marked `synthetic` in every response that shows it.
- No Development row and no row of the test split opened in PHASE 4 is ever read, served or requested by the API; `data/` is not needed to run it.
- Tests: synthetic entries and synthetic profiles only.
- The Owner's check run (section 10) loads the locked entry by the locked loader and reads no data row.
- A session calls only a service started on a synthetic locked entry (the helper of `tests/explain_synthetic.py`) or uses fixtures holding no output of the locked entry; the service on the locked entry is started and used only by the Owner; the Owner's live demo is not a publication; a screenshot, recording or copied value of its responses enters a document, the thesis or a committed fixture only by an Owner row. How a synthetic-entry service is started outside the tests `[CHƯA CHỐT]` (cell P8-14).

## 5. Profile store

- Built in memory at start, by one profile-builder function outside the API package, imported by both the API and the oracle (section 10), from the committed cells (the W-2 and W-4 ends of row OD-P7-6, the other W cells of row OD-P7-5) and the predictor list of the loaded preprocessing (`opening.predictor_columns`), by the forms of `docs/whatif-demo-fixtures.md` section 2; no file is read for it beyond the configuration after its token checks; no number is typed in code.
- The form of `AMT_INCOME_TOTAL`, `AMT_ANNUITY`, `AMT_CREDIT` and `AMT_GOODS_PRICE` in B-1, B-2, B-3 and in each extra profile, each a form of committed cells meeting the conditions of fixture spec section 1, and any change of the fill rule: cell P8-2 `[CHƯA CHỐT]`.
- Fill rule of the other predictors (Q-P8-5 (a)): every predictor outside the fixed fields missing (no history in the six other blocks, their has-history flags set to the no-history value), a categorical predictor missing if the fitted preprocessing accepts it. The no-history value of each has-history flag is taken from the feature code or the feature contract, named at STEP 8.2 Pha 0, never typed. If the fitted preprocessing refuses a missing value for a predictor, the store build refuses and stops for the Owner (an amendment), never a value chosen by a session. A test per condition of fixture spec section 1 refuses a profile that breaks it.
- Bases B-4 (a missing predictor column) and B-5 (two rows) are not served; their codes are shown by service-level tests.
- Identifiers and display names of profiles: cell P8-1 `[CHƯA CHỐT]`.

## 6. Endpoints and schemas

Prefix `/api/v1` (section 8). The interface derives nothing: every range, grade, label, message key and statement comes from these responses.

| Method and path | Purpose | Calls |
|---|---|---|
| GET `/health` | `ready` or `not-ready`, start reason codes, API version, the HEAD commit read at start | the start state |
| GET `/applications` | the served profile identifiers, display names and the `synthetic` mark | the store |
| GET `/applications/{id}` | the shown fields of the profile: the editable fields, `AMT_CREDIT` and `AMT_GOODS_PRICE` for comparison, each with its business label | the store, `src.explain.business_labels` |
| GET `/applications/{id}/assessment` | the fields of `whatif.side_summary` applied to the output of `phase6_composition` (unclipped and shown score, decimals, clip flag, approximate flag, grade, limit and its excluded flag, top-k reason codes with direction and points), each reason code with its business label; warnings by section 9 | `whatif_runs.phase6_composition`, `whatif.side_summary` |
| POST `/applications/{id}/whatif` | body `{"edits": [{"field": <string>, "value": <any JSON value>}]}`; `result` holds `status`, `refusals`, `warnings` and `difference` (business-logic contract section 7); the raw evaluations of both sides `[CHƯA CHỐT]` (cell P8-13: served or not) | `whatif.run_scenario` |
| GET `/whatif/rules` | the editable fields with their business labels, the hard and warning ranges, the structural rules, the cross-field rules, the never-editable classes | the start state |
| GET `/codes` | the enumerated code list of the API contract (section 7), each code with class, HTTP status, side tag use, message key and test reference | constants |

- The SHAP item of `plan.md` PHASE 8 is met by the top-k reason codes with direction, points and business label in the assessment and What-if payloads; an endpoint with every grouped contribution is deferred unless the field list of cell P8-5 asks for it, then added by an Owner row before STEP 8.2 Pha 1.
- The fields the interface needs beyond this list stay `[CHƯA CHỐT]` (cell P8-5) until the field list of the session "Phase 9 Thiết kế giao diện (mockup)" is read (Q-P8-10 (a)).
- **Envelope of every response:** `api_version`; `simulated` (always true); `statement` (the text of `whatif.STATEMENT`) only in responses that hold a simulated output (assessment and What-if); `status` (section 7 table); `refusals` (list of code records); `warnings` (list of code records); `result` (the payload of the endpoint, or null).
- **Code record:** `{code, field, side}` as the engine gives it; `field` and `side` null when not set.
- **Values:** floats serialised by the shortest round-trip form; a missing float as `null`; `NaN` and infinity never emitted. The request body is read as bytes and decoded by the standard library reader, which accepts the non-standard tokens `NaN`, `Infinity` and `-Infinity` (Q-P8-11 (a)) [UNVERIFIED: shown by the tests of F-23 and F-25]; they are passed to the engine as floats, so that fixtures F-23 and F-25 reach `value-missing-not-allowed` and `value-not-finite`. The OpenAPI body schema is declared from the API contract.
- **Edits:** the API converts each element of `edits` that is a JSON object with exactly the keys `field` and `value` into the pair (field, value); every other element, and an `edits` value that is not an array, is passed unchanged, so that `scenario-malformed` always comes from the engine's own check; values are passed untouched. A body that is not JSON or not an object is `request-malformed`. The code of a body object without the key `edits`, or with any other key, is `[CHƯA CHỐT]` (cell P8-12: `request-malformed` or `scenario-malformed`). The framework's default validation response is replaced, echoing no input value and no internal location.

## 7. Status and code map (Q-P8-2 (a), Q-P8-7 (a), Q-P8-13 (a))

| Class | Codes | HTTP |
|---|---|---|
| evaluated | warnings of W-7, in the engine's return order | 200 |
| scenario and field input | `scenario-malformed` to `level-not-allowed` of W-7 | 422 |
| base row | `base-row-malformed`, `predictor-column-missing` | 422 (reached only by a malformed stored profile; shown at service level with B-4 and B-5) |
| base row, Development | `base-row-not-development` | not emitted: no served row is a Development row; listed in `/codes` as reserved |
| evaluation | `residual-above-tau`, `production-value-not-finite`, `model-not-loaded-through-the-locked-loader`, every reason of `assess` and of the explanation, with side tag | 422 |
| API layer, new | `request-malformed` (body not JSON or not an object), `application-not-found` (any identifier outside the store, one body for every case), `service-not-ready` (start refused), `internal-error` (any other exception, no detail) | 400, 404, 503, 500 |

**Endpoint × class:**

| Endpoint | Class | HTTP status | Envelope `status` | Code |
|---|---|---|---|---|
| every endpoint | normal answer | 200 | `ready` (`/health`, `/applications`, `/applications/{id}`, `/whatif/rules`, `/codes`), `evaluated` (assessment, What-if) | none |
| `/health` | start refused | `[CHƯA CHỐT]` (cell P8-3) | `not-ready` | the start reason codes |
| every other endpoint | start refused | 503 | `error` | `service-not-ready`, except `/codes` if the Owner keeps it static `[CHƯA CHỐT]` (cell P8-3) |
| What-if | input, base-row or evaluation refusal | 422 | `refused` | the refusal list |
| assessment | `ExplanationRefused`, `ScoringRefused` or `OpeningRefused` of `phase6_composition` | 422 | `refused` | their reasons, evaluation class, side null |
| `/applications/{id}` and below | identifier outside the store | 404 | `error` | `application-not-found` |
| What-if | body not JSON or not an object | 400 | `error` | `request-malformed` |
| any | unknown path, wrong method | the framework's status, replaced by an envelope body | `error` | an API-layer code of cell P8-3 |
| any | any other exception | 500 | `error` | `internal-error` |

- `ScoringRefused` is caught through `src.scoring.assessment`, keeping the import rule of section 9.
- The order of a refusal list is the engine's (business-logic contract section 4); the API never reorders or filters it.
- The four API-layer codes are constants of the API, approved by a `[P8 …]` token (cell P8-3); W-7 is unchanged.
- The API contract (STEP 8.1) holds an enumerated code list: every code the API can return, each with class, HTTP status and one of "API test", "engine-level test of PHASE 5 to 7 (node ID)", "not reachable under the committed cells, with reason" (as fixture spec section 5); a test shows `/codes` equals that list; P8-C2 reads on that list.
- `base-row-not-development` (row OD-P7-8, PHASE 8 list): reported by not being emitted; a test shows that every identifier outside the store gives `application-not-found` with one identical body, and that the engine is called only with stored rows.
- `production-value-not-finite`: raised by `tree_shap.logit` when a calibrated probability is not strictly between 0 and 1 [SOURCE: `tree_shap.py` lines 85 to 90] and carried by `whatif._evaluated_side` with its side tag [SOURCE: `whatif.py` lines 331 to 335]; tests on a synthetic entry reaching it on each side, at engine level and through the API [UNVERIFIED: reachability on each side shown at STEP 8.2 Pha 0 on a synthetic entry, for example by a calibrator line that saturates; if not reachable through `calibrated_predictions`, the code is recorded as not reachable with the `logit` test and an Owner decision].

## 8. Versioning

`/api/v1` prefix; `api_version` in every response; the API contract document (STEP 8.1) holds a version register; a breaking change is a new prefix by an Owner row. `/health` names the HEAD commit read at start, the one hash allowed in a body; it is not a proof that the working tree equals it; the check run runs at a clean HEAD checked by the Owner's block. No artifact hash is returned.

## 9. One path, no copied logic

- Assessment by `whatif_runs.phase6_composition` projected by `whatif.side_summary`; What-if by `whatif.run_scenario` (Q-P8-13 (a)); the PHASE 7 check run showed the What-if base equal to that composition.
- The API package calls only `whatif_runs.phase6_composition`, `whatif.run_scenario`, `whatif.side_summary` and the start checks; a static test, with planted controls, refuses any other name of `src.scoring`, `src.explain.tree_shap`, `src.explain.reason_codes`, `whatif.evaluate`, `whatif.difference`, `whatif_runs.check_run`, `whatif_runs.w4_run` and `src.explain.development_rows`; a spy shows each assessment request calls `phase6_composition` once. The assessment warnings follow the rule of business-logic contract section 4, with a test, or are not served.
- The API package imports neither `src.scoring.score`, `grades`, `limit` nor `math.log`, `math.exp`, `numpy.log`, `numpy.exp`, and holds no score, grade, limit, range, rounding or code arithmetic; it only selects, projects and serialises; the static test refuses a planted module holding one forbidden import or name, as the PHASE 7 purity tests.
- Both the API and the oracle pass the arguments of `check_run`: `tau` and `k` from `phase5_tokens`, `non_predictors` as `whatif_runs.NON_PREDICTORS`, `order` the grouped names of the explanation, the columns of `whatif.required_columns` [SOURCE: `whatif_runs.py` lines 561 and 571 to 579].
- **Equality:** the API contract lists every response field with its source path in the engine output. The oracle encodes the engine output into that JSON form by its own encoder (numpy values to Python values, tuples to lists, a missing float to `null`), written in the oracle module and never imported from the API package; equality is plain equality of the decoded API body and the oracle's encoding, floats compared exactly.
- No change of `whatif.py`, `whatif_runs.py`, `src/scoring/` or `src/explain/`.

## 10. Oracle and the check run

- **Oracle:** a new module in `src/pipeline/` that builds each fixture of `docs/whatif-demo-fixtures.md` by the profile builder of section 5 (base and edits by the forms, from the committed cells) and calls `phase6_composition` and `run_scenario` directly with the arguments of section 9; it never imports the API package (a static test).
- **Check run** `[CHƯA XÁC ĐỊNH]` name and folder (cell P8-6), by the Owner in the Owner's Terminal at a clean HEAD: preflight (the revalidation of section 3 and block U); the oracle; the same fixtures through the API in process by the framework's test client; per fixture, the refusals and the input warnings (code, field, side) equal the spec in order; `score-clipped` and `limit-excluded` are compared API against oracle only; the decoded API bodies equal the oracle's encoding (section 9). The profile builder is one function outside the API package, imported by both, and tested by the conditions of section 5; the check run tests routing, projection and serialisation, not the builder; k is the number of fixture rows of the spec table. Printed only `equal` or a reason per fixture and `equal k of k`; postflight block U. Outputs and manifest stay untracked under `artifacts/phase8/`, the manifest SHA-256 named only by its run row, read by no session (Q-P8-6 (a)). Seed 42 wherever a seed applies.
- Fixtures F-41 and F-42 (bases B-4 and B-5) are checked at service level in the same run, not through an identifier.
- No value of the oracle is shown in the thesis or in a committed interface file without a later Owner row.
- AG-P8-RUN is granted by the Owner when every line is equal.

## 11. Security (local demo)

- Bound to the loopback address only; the port is cell P8-7 `[CHƯA CHỐT]`; no CORS (the PHASE 9 server-side proxy calls it) [INFERENCE: `plan.md` PHASE 9 lists a server-side proxy].
- No secret in code or configuration (none is needed); no authentication (a stated limitation of a local demo).
- Every exception mapped to a code of section 7; no stack trace, file path, internal URL, artifact name or hash in any body other than the commit of `/health`; the framework's debug mode off; no request body logged.
- No start reason or `/health` field holds text of a committed row (the start reads the PHASE 7 contract at HEAD by code, so the bytes of row OD-P7-7 are in the service's memory; no session reads them).
- No response or document serves a D1 distribution or per-fold monotonicity, or calls them a gate or out-of-sample (N-5 of the independent review of the PHASE 6 closure).
- The automatic OpenAPI page kept on the loopback address only, its examples taken from the API contract (Q-P8-8 (a)).

## 12. Tests

- `tests/test_phase8_api_*.py`, module list `[CHƯA XÁC ĐỊNH]` (cell P8-8), on synthetic entries and profiles: one test per API-layer code and per W-7 code reachable through the API; the status map and the endpoint × class table; the envelope; the `NaN` and infinity tokens and no non-finite token emitted; the replaced validation handler echoing nothing; the `not-ready` state; purity and single-path with planted controls and the spy of section 9; the oracle's import independence; the identical body for every identifier outside the store and the spy on the engine; `production-value-not-finite` on each side; F-01 to F-42 codes against the spec; `/codes` equal to the enumerated list.
- For each of the start checks, a test with a planted refusal at that step gives `not-ready` with that step's code; a test with an unexpected exception at start gives `not-ready`.
- F-36 and each malformed element reach the engine (spy) and the engine gives `scenario-malformed`.
- The application is built only by a factory whose repository root, configuration source and paths of the refit manifest and calibrator are required parameters with no default; every PHASE 8 test passes the synthetic repository and entry of `tests/explain_synthetic.py`; a static test refuses a PHASE 8 test module that builds the application without them or names `artifacts/`; the written safety proof covers the Owner's narrow runs in the project tree as well as the isolated copy.
- The full suite in the isolated copy without `data/`, `artifacts/` and `.venv`, under that safety proof (the framework's test client opens no socket [UNVERIFIED: shown in the proof]); the known-failure set unchanged by node ID; the hygiene test before every commit.

## 13. Constants and dependencies

- No new business constant: every value comes from the committed cells through their token checks. The API version string, the four API-layer codes, the profile identifiers and the port are API constants approved by `[P8 …]` tokens (cells P8-1, P8-3, P8-4, P8-7).
- FastAPI, its server and the HTTP library of its test client: new direct dependencies approved by the Owner (Q-P8-4 (a)); each exact version `[CHƯA CHỐT]` (cell P8-9), chosen and installed by the Owner and recorded with its reason in `requirements.in` and the locked `requirements.txt`, by a committed row, before STEP 8.2 Pha 1; the transitive packages pinned in the same Owner row, no version proposed by a session; an import-origin test as the existing ones.

## 14. Limitations (recorded, no change of method)

- Every output is simulated, never an official score, a credit policy or an offer; a What-if result is a model response, not a cause.
- The API serves synthetic profiles only; their outputs say nothing about real applicants; many of their predictors are missing by the fill rule.
- No authentication: a local demo only.
- No request size limit, and duplicate keys in a JSON object resolved by the standard reader (the last key): limitations of a local demo, no test.
- The living-cost question (residual income) is future work (Q-P8-9 (a)), with the Owner's four notes of row OD-P7-5: living cost kept apart from debt obligations; a declared cost above income gives a warning or a verification request, never a fraud conclusion; model or affordability layer not decided; not editable in What-if.
- `annuity-above-income` stays off; the share of residual refusals is not measured; the limitations of the business-logic contract section 10 are carried.
- DEC-029 and the same-person limitation are carried.

## 15. Open cells

| Cell | Content | Section | Filled by | Gate |
|---|---|---|---|---|
| P8-1 | the profile identifiers, display names and the list of extra demo profiles `[CHƯA CHỐT]` | 5 | the Owner, `OD-P8-n` | STEP 8.1 |
| P8-2 | the form of `AMT_INCOME_TOTAL`, `AMT_ANNUITY`, `AMT_CREDIT` and `AMT_GOODS_PRICE` in B-1, B-2, B-3 and in each extra profile, each a form of committed cells meeting the conditions of fixture spec section 1, and any change of the fill rule `[CHƯA CHỐT]` | 5 | the Owner | STEP 8.1 |
| P8-3 | the four API-layer codes and their token, the code of an unknown path and of a wrong method, the HTTP status of `/health` when `not-ready`, and whether `/codes` stays static when `not-ready` `[CHƯA CHỐT]` | 7 | the Owner | STEP 8.1 |
| P8-4 | the API version string `[CHƯA CHỐT]` | 8 | the Owner | STEP 8.1 |
| P8-5 | the fields the interface needs, from the PHASE 9 design session `[CHƯA CHỐT]` | 6 | the Owner, after the field list | STEP 8.1 |
| P8-6 | the check run name, command and run folder `[CHƯA XÁC ĐỊNH]` | 10 | STEP 8.2 Pha 0 | before the check run |
| P8-7 | the port `[CHƯA CHỐT]` | 11 | the Owner | STEP 8.1 |
| P8-8 | the module list of the API, the profile builder, the oracle and the tests `[CHƯA XÁC ĐỊNH]` | 12 | STEP 8.2 Pha 0 | before STEP 8.2 Pha 1 |
| P8-9 | the exact version of each new dependency and of its transitive packages `[CHƯA CHỐT]` | 13 | the Owner | before STEP 8.2 Pha 1 |
| P8-10 | the API contract document name under `docs/` `[CHƯA CHỐT]` | 6 | the Owner, checked free | STEP 8.1 |
| P8-11 | the message keys and the language of the message texts `[CHƯA CHỐT]` | 6 | the Owner, with the PHASE 9 session | STEP 8.1 |
| P8-12 | the code of a body object without the key `edits`, or with any other key: `request-malformed` or `scenario-malformed` `[CHƯA CHỐT]` | 6 | the Owner | STEP 8.1 |
| P8-13 | the raw evaluations of both What-if sides served or not `[CHƯA CHỐT]` | 6 | the Owner | STEP 8.1 |
| P8-14 | how a service on a synthetic locked entry is started outside the tests `[CHƯA CHỐT]` | 4 | the Owner | STEP 8.1 |
| version register | commit, SHA-256, date | 16 | row OD-P8-2 | AG-P8-0 |

Validation of the cells, each with a refusal test: every code of P8-3 unique and absent from W-7; every profile identifier unique; every profile built only from forms of committed cells and meeting the conditions of fixture spec section 1.

## 16. Version register

| Version | Commit | SHA-256 | Created by | Date |
|---|---|---|---|---|
| 1 | commit recorded in the STEP 8.0 closure journal entry | SHA-256 recorded in row OD-P8-2 | OD-P8-2 | the date of that commit |

## 17. Working mode (A.2, Q-P8-14 (a))

- Working sessions run in auto mode behind the 61 hard deny rules of `~/.claude/settings.json` and the project's local deny and ask rules; the permission lists of each message are rules the session keeps itself; commits in the project repository stay with the Owner. A refusal by any rule, a blocking hook, a classifier refusal or an exit other than the one stated is a STOP.
- Paperwork: the PHASE 7 mode for STEPs 8.0, 8.3 and 8.4 (one contract, a one-page Pha table per STEP, at most two drafts per document, one independent review of this protocol in a fresh session); for STEPs 8.1 and 8.2 a lighter rhythm (the Pha plan approved once, several Pha per turn, merged check blocks, narrow tests by the Owner after each Pha), every technical control unchanged; one independent code review of the API package in a fresh session before the code commit.
