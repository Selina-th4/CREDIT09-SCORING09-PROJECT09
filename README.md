# CREDIT09-SCORING09-PROJECT09

A credit scoring system for individual customers built with machine learning, with model
explanations and a dashboard that supports risk assessment. Graduation project in Data Science / AI.

Flow: 7 source tables → customer-level feature table → model + calibration → probability of default
→ Credit Score 300–850 → risk grade → simulated limit → SHAP → What-if → API → interface.

> **A simulated system for study and research.** The Credit Score and the limit in this project
> are **simulated scales**. They are not a FICO Score, and not an official credit score or credit
> policy of any bank or organisation. Do not use them for real credit decisions.

## Status

**PHASE 0 to PHASE 11: closed. PHASE 10 — System integration and testing: report at [docs/integration-report.md](docs/integration-report.md). PHASE 11 — Fairness, limitations and reporting: criteria met and not met at [docs/evaluation-report.md](docs/evaluation-report.md).** The closing date of each PHASE is the date of the git tag `phaseN-closed` (see the Roadmap table below).

[plans/260925-roadmap-phase-0-10/plan.md](plans/260925-roadmap-phase-0-10/plan.md) and [docs/00-pham-vi-du-an.md](docs/00-pham-vi-du-an.md) are kept unchanged because the records of the earlier PHASEs hold their hashes; the status line and the package counts in those two files are those of the time of writing. For the current status and package counts, see this README.

The table below lists only the STEPs of PHASE 0 and PHASE 1.

| STEP | Content | Status |
|---|---|---|
| 0.1 | Repository, git, `.gitignore` | Done |
| 0.2 | Folder structure | Done |
| 0.3 | Python 3.12 environment, pinned dependencies | Done |
| 0.4 | Loading and integrity check of the raw data | Done |
| 0.5 | Scope fixed in writing | Done |
| 0.6 | Decision log — 48 decisions of the Owner | Done |
| 0.7 | Configuration aligned with the fixed decisions | Done |
| 0.8 | Pre-Phase-1 Readiness Audit | Done |
| 1.0 | Config Governance Hardening | Done |
| 1.1 | Data Dictionary | Done |
| 1.2 | EDA `application_train` | Done |
| 1.3 | EDA `bureau` + `bureau_balance` | Done |
| 1.4 | EDA `previous_application` + `installments_payments` | Done |
| 1.5 | EDA `POS_CASH_balance` + `credit_card_balance` | Done |
| 1.6 | Temporal semantics | Complete (Owner-accepted 2026-09-29) |
| 1.7 | Leakage evidence | Complete (technical commit Owner-approved 2026-09-30) |
| 1.8 | PHASE 1 handoff | Complete (Owner-approved 2026-09-30) — READY WITH CARRY-FORWARD |

Detailed status of each STEP and execution breakdown of PHASE 1:
[plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md](plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md)

## Documents

| Document | Content |
|---|---|
| [docs/00-pham-vi-du-an.md](docs/00-pham-vi-du-an.md) | **Project scope** — problem, data, models, evaluation, boundaries, list of open items |
| [plans/260925-roadmap-phase-0-10/plan.md](plans/260925-roadmap-phase-0-10/plan.md) | **Roadmap of 12 PHASEs** — goals and completion criteria of each phase |
| [plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md](plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md) | **Execution journal** — status of each STEP and execution breakdown of PHASE 1 |
| [docs/tu-dien-du-lieu.md](docs/tu-dien-du-lieu.md) | **Data dictionary** — 219 official column descriptions, coverage, discrepancies |
| [docs/01-khao-sat-application-train.md](docs/01-khao-sat-application-train.md) | **Survey of `application_train`** — schema, target variable, missingness, distributions, anomaly inventory, descriptive association with the target variable |
| [docs/02-khao-sat-bureau.md](docs/02-khao-sat-bureau.md) | **Survey of `bureau` + `bureau_balance`** — ENTITY and MONTHLY PANEL, schema, missingness, distributions, anomaly inventory, key relations and coverage |
| [docs/03-khao-sat-previous.md](docs/03-khao-sat-previous.md) | **Survey of `previous_application` + `installments_payments`** — ENTITY and EVENT, schema, missingness, distributions, anomaly inventory, key relations and coverage |
| [docs/04-khao-sat-pos-card.md](docs/04-khao-sat-pos-card.md) | **Survey of `POS_CASH_balance` + `credit_card_balance`** — two tables with the same grain, MONTHLY PANEL, schema, missingness, distributions, anomaly inventory, key relations and coverage |
| [docs/05-temporal-semantics.md](docs/05-temporal-semantics.md) | **Temporal semantics** — 219/219 classification, evidence and consistency axes, discrepancy registry D1–D8, `MONTHS_BALANCE` case study, `365243` investigation |
| [docs/06-leakage-evidence.md](docs/06-leakage-evidence.md) | **Leakage evidence** — OUTCOME and AVAILABILITY evidence for 40 assessment units, evidence-only statuses, D1–D8 cross-reference, questions handed to PHASE 2; no leak-free, safety or feature-approval conclusion |
| [docs/07-phase-1-handoff.md](docs/07-phase-1-handoff.md) | **PHASE 1 handoff** — customer coverage of the seven tables (STEP 1.3 erratum), relationship/key audit, dictionary reconciliation, provenance register, carry-forward register, PHASE 2 Entry Contract, readiness verdict |
| [docs/08-input-staging.md](docs/08-input-staging.md) | **Input validation and data preparation** |
| [docs/09-holdout-seal.md](docs/09-holdout-seal.md) | **Development/Holdout split and Holdout seal** |
| [docs/10-application-block.md](docs/10-application-block.md) | **Application block, feature contract and leakage-audit template** |
| [docs/11-bureau-aggregation.md](docs/11-bureau-aggregation.md) | **Bureau and bureau_balance aggregation** |
| [docs/12-installments-aggregation.md](docs/12-installments-aggregation.md) | **installments_payments aggregation** |
| [docs/12-previous-aggregation.md](docs/12-previous-aggregation.md) | **previous_application aggregation** |
| [docs/13-pos-card-aggregation.md](docs/13-pos-card-aggregation.md) | **POS_CASH_balance and credit_card_balance aggregation** |
| [docs/14-feature-assembly.md](docs/14-feature-assembly.md) | **Feature-table assembly and final feature contract** |
| [docs/15-leakage-threshold.md](docs/15-leakage-threshold.md) | **Fixed diagnostic baseline for the leakage-warning threshold** |
| [docs/15-quality-leakage-audit.md](docs/15-quality-leakage-audit.md) | **Data quality, leakage audit and eligibility evidence** |
| [docs/16-phase-2-handoff.md](docs/16-phase-2-handoff.md) | **STEP 2.9, PHASE 2 closure and PHASE 3 handoff** |
| [docs/17-phase-3-intake.md](docs/17-phase-3-intake.md) | **Handoff intake and evidence** |
| [docs/18-phase-3-model-code.md](docs/18-phase-3-model-code.md) | **Model code and PHASE 3 runner** |
| [docs/19-phase-3-timing-and-baseline.md](docs/19-phase-3-timing-and-baseline.md) | **Timing run and baseline scoring** |
| [docs/20-phase-3-tuning.md](docs/20-phase-3-tuning.md) | **PHASE 3, STEP 3.4: Tuning** |
| [docs/21-phase-3-imbalance-and-ablations.md](docs/21-phase-3-imbalance-and-ablations.md) | **PHASE 3, STEP 3.5 and STEP 3.6: Imbalance variants and ablations** |
| [docs/22-phase-3-analysis-and-handoff.md](docs/22-phase-3-analysis-and-handoff.md) | **PHASE 3, STEP 3.7 and STEP 3.8: Analysis and handoff to PHASE 4** |
| [docs/explanation-report.md](docs/explanation-report.md) | **Explanation report:** SHAP contributions, additivity checks, reason codes and the comparison with the WOE scorecard |
| [docs/scoring-report.md](docs/scoring-report.md) | **Scoring report:** simulated score, risk grades, bad rate by grade and simulated limits |
| [docs/model-card.md](docs/model-card.md) | **Model card:** the chosen model, its data, metrics, calibration, intended use and limitations |
| [docs/khao-sat-chi-so-credit-scoring.md](docs/khao-sat-chi-so-credit-scoring.md) | **Survey of credit scoring metrics:** which metrics are used and the source of each statement |
| [docs/quyet-dinh-da-chot.md](docs/quyet-dinh-da-chot.md) | **Decision log:** the decisions of the project |
| [docs/business-labels.md](docs/business-labels.md) | **Business labels** |
| [docs/business-labels-vi.md](docs/business-labels-vi.md) | **Vietnamese business labels** |
| [docs/whatif-business-logic-contract.md](docs/whatif-business-logic-contract.md) | **What-if business-logic contract** |
| [docs/whatif-demo-fixtures.md](docs/whatif-demo-fixtures.md) | **What-if demo-fixture spec** |
| [docs/api-contract.md](docs/api-contract.md) | **CREDIT09 API contract, version 4** |
| [docs/ui-ux-contract.md](docs/ui-ux-contract.md) | **CREDIT09 UI/UX contract, version 10** |
| [docs/integration-report.md](docs/integration-report.md) | **Integration report: PHASE 10** |
| [docs/fairness-report.md](docs/fairness-report.md) | **Fairness report:** descriptive differences between gender groups, with no verdict |
| [docs/evaluation-report.md](docs/evaluation-report.md) | **Evaluation report:** the project against its own criteria, and 18 limitations |
| [docs/23-income-outliers.md](docs/23-income-outliers.md) | **Income outliers:** share of unusually high incomes on Development rows and how the pipeline treats them |

## Roadmap

| PHASE | Content | Status |
|---|---|---|
| 0 | Set-up and fixed scope | Done |
| 1 | Survey of the data and the business domain | Done, tag `phase1-closed` (2026-09-30) |
| 2 | Feature engineering and data validation | Done, tag `phase2-closed` (2026-10-17) |
| 3 | Model training and tuning | Done, tag `phase3-closed` (2026-11-18) |
| 4 | Evaluation, calibration and industry benchmarking | Done, tag `phase4-closed` (2026-11-21) |
| 5 | Model explanation | Done, tag `phase5-closed` (2026-11-22) |
| 6 | Business layer: score, risk grade, limit | Done, tag `phase6-closed` (2026-11-24) |
| 7 | What-if Analysis | Done, tag `phase7-closed` (2026-11-26) |
| 8 | FastAPI backend | Done, tag `phase8-closed` (2026-11-28) |
| 9 | Next.js frontend | Done, tag `phase9-closed` (2026-12-06) |
| 10 | System integration and testing | Done, tag `phase10-closed` |
| 11 | Fairness, limitations and reporting | Done, tag `phase11-closed` |

## Data

The **Home Credit Default Risk** dataset (Kaggle). **8 of its 10 files** are used, with **58,441,149 rows** in
total over the 7 tables that produce features.

| File | Rows | Columns |
|---|---:|---:|
| `application_train.csv` | 307,511 | 122 |
| `bureau.csv` | 1,716,428 | 17 |
| `bureau_balance.csv` | 27,299,925 | 3 |
| `previous_application.csv` | 1,670,214 | 37 |
| `installments_payments.csv` | 13,605,401 | 8 |
| `POS_CASH_balance.csv` | 10,001,358 | 8 |
| `credit_card_balance.csv` | 3,840,312 | 23 |
| `HomeCredit_columns_description.csv` | 219 | 5 |

Default rate **8.0729%** (24,825 / 307,511).

`application_test.csv` (it has no `TARGET` column) and `sample_submission.csv` are not used.

`data/` is not committed. Put the 8 files above into `data/raw/`, then run the integrity check — the
reference SHA-256 hashes are in `data/raw/CHECKSUMS.txt`, which is in the repository.

## Installation

You need **Python 3.12** and about 4 GB of free disk space (2.5 GB of raw data + the virtual environment).

```bash
python3.12 -m venv ../credit09-venv
../credit09-venv/bin/python -m pip install --upgrade pip
../credit09-venv/bin/python -m pip install -r requirements.txt
```

The virtual environment is **outside** the repository folder (here the folder `credit09-venv` beside it):
`tests/test_phase8_api_import_origin.py` refuses packages installed inside the repository tree, so a
`.venv` environment inside the repository makes 5 tests of that file fail. The commands below are run from
the root folder of the repository.

Check the environment and the data:

```bash
../credit09-venv/bin/python -m pytest tests/ -q
../credit09-venv/bin/python scripts/verify_raw_data.py
```

A fresh clone has no `data/` and no `artifacts/` yet (they are not committed; the pipeline creates
`artifacts/`). In the check of a clone on 2026-12-09, 17 tests of `tests/test_audit_features.py` did not pass,
with `FileNotFoundError`; the cause is missing files in `artifacts/`, inferred from the exception class and the
test names; the name of each missing file was not checked. The other test groups were not affected in that
check. `verify_raw_data.py` needs the eight CSV files in `data/raw/`.

`requirements.in` declares 16 direct dependencies, with the reason for each pin.
`requirements.txt` is the full lock of 142 packages, generated with `pip freeze`.

The test suite ends with one test marked `xfail` on purpose: LightGBM applies `min_child_samples`
to a leaf count estimated from the hessian, so a leaf can hold fewer rows than the minimum; the test checks
exactly what the library does not guarantee. It is marked `strict`, so if a later LightGBM version makes the
test pass, the suite reports an error and the `xfail` mark must be removed.

**Verified constraint:** `shap 0.49.1` cannot read `xgboost 3.x` models. The project uses both LightGBM
and XGBoost, so `shap >= 0.52.0` is required.

## Interface (`frontend/`)

The web interface is a Next.js application in `frontend/`, in Vietnamese (the default) and
English. It needs **Node.js 22.12.0**, the version pinned in `frontend/package.json`. By default
it runs in fixture mode: every screen shows invented, illustrative profiles from
`frontend/fixtures/` and no service is called. Every score, grade and limit on the screen is
simulated.

Install, check and start, inside `frontend/`:

```bash
npm ci
npx --no-install playwright install chromium
npm run typecheck
npm run test:unit
npm run build
npm run start
```

`npm ci` installs the exact packages of the committed `frontend/package-lock.json`. The second
command installs the Chromium browser that the end-to-end suite uses; that suite runs with
`npm run test:e2e` after `npm run build`, with no server left on port 3000: the suite starts its
own `npm run start` on `127.0.0.1:3000`. `npm run start` serves the interface on the loopback
address `127.0.0.1` only.

To read the local scoring service instead of the fixtures, set `CREDIT09_FIXTURE_MODE=off` and
`CREDIT09_API_BASE=http://127.0.0.1:8000/api/v1` in the environment of the interface; both are
read on the server only. The service and its answers are described in `docs/api-contract.md`.
The interface declares 4 direct dependencies and 7 development dependencies, and its lock file
lists 124 entries; on macOS `npm ci` printed `added 68 packages`, and the difference is not explained here.

One command starts the interface, and in the service modes the service as well:

```bash
bash scripts/launch.sh             # fixtures (default): the interface alone, on its fixtures
CREDIT09_API_BASE=http://127.0.0.1:8000/api/v1 bash scripts/launch.sh synthetic --python /absolute/path/to/credit09-venv/bin/python
```

The script is not an executable file, so it is started with `bash`. Its default Python interpreter is a path
that exists only on the machine of the project's author, so in a clone the service modes (`synthetic` and
`locked`) need `--python` with the absolute path of the interpreter of the environment made in the install
step, as in the example above.

`synthetic` starts the synthetic service and then the interface calling it. `locked` starts the
locked-entry service and needs `--refit-manifest` and `--calibrator` with absolute paths. Every
process binds `127.0.0.1`; the script installs nothing, fetches nothing, runs no pipeline and
refuses to start when port 8000 or 3000 already answers. It runs `npm run build` on every start, with the output hidden, and a failed build stops
it. Stop it with Ctrl-C, which stops both
processes. `scripts/measure_timing.py` measures the cold start and the warm calls per endpoint of
the service over HTTP and writes its record to a file outside the repository.

The service-chain check runs the interface, the proxy and the synthetic service together, with fixture
mode off. It needs two terminals and ports 3000 and 8000 free; do not start it with `launch.sh`, because the
suite starts its own interface. In the first terminal, from the repository root, start the service:

```bash
../credit09-venv/bin/python -B tests/run_synthetic_api.py
```

In the second terminal, after `npm run build`:

```bash
cd frontend
CREDIT09_FIXTURE_MODE=off CREDIT09_API_BASE=http://127.0.0.1:8000/api/v1 npm run test:e2e -- tests/e2e/service-chain.spec.ts
```

The 11 tests of the spec run and pass; without `CREDIT09_FIXTURE_MODE=off` they are skipped. Stop the service
in the first terminal with Ctrl-C.

## Structure

```
src/          business core, importable, testable
  config.py   SEED + every constant — the ONLY place of declaration
  paths.py    paths, not hard-coded
  loading.py  loading of the raw data + integrity check
  features/   cleaning and aggregation of the 6 auxiliary tables
  contracts/  feature contract, against train/serve skew
  models/     split, preprocess, woe, train, tune, evaluate, calibrate
  scoring/    PD → score → grade → limit. PURE FUNCTIONS, NO I/O
  explain/    SHAP, What-if
  pipeline/   orchestration
src/api/      FastAPI HTTP shell, only calls the core in src/; contract: docs/api-contract.md
frontend/     Next.js interface (fixture mode by default; reads the API of docs/api-contract.md)
data/         raw, interim, processed — not committed
artifacts/    model, calibration, contract, SHAP — not committed
notebooks/    exploration, not a dependency
tests/        mirror of src/
docs/ plans/ scripts/
```

## Three architecture principles

**The raw data is immutable.** All processed data must come from scripts that can be run again.
The SHA-256 hashes of the 8 original files are in the repository as evidence of their origin.

**Business constants are declared in one place only.** `src/config.py`. A value that is not decided yet
stays empty, with a note on the phase that will decide it; no guessed value is filled in.

**`src/scoring/` holds pure functions, with no I/O.** The logic PD → score → grade → limit will be changed
many times; if it were spread over notebooks and then copied into the API, the copies would certainly differ.
