# CREDIT09-SCORING09-PROJECT09

Hệ thống chấm điểm tín dụng khách hàng cá nhân bằng Machine Learning, kết hợp mô hình giải
thích và dashboard hỗ trợ đánh giá rủi ro. Đồ án tốt nghiệp Data Science / AI.

Luồng: 7 bảng nguồn → feature table cấp khách hàng → mô hình + hiệu chuẩn → xác suất vỡ nợ
→ Credit Score 300–850 → bậc rủi ro → hạn mức mô phỏng → SHAP → What-if → API → giao diện.

> **Hệ thống mô phỏng phục vụ nghiên cứu học tập.** Credit Score và hạn mức trong dự án này
> là **thang đo mô phỏng**, không phải FICO Score, không phải điểm tín dụng hay chính sách
> tín dụng chính thức của bất kỳ ngân hàng hoặc tổ chức nào. Không dùng để ra quyết định
> tín dụng thật.

## Trạng thái

**PHASE 0 — Khởi tạo và khóa phạm vi: xong. PHASE 1 — Khảo sát dữ liệu và nghiệp vụ: xong (bàn giao READY WITH CARRY-FORWARD). PHASE 2: chưa bắt đầu.**

| STEP | Nội dung | Trạng thái |
|---|---|---|
| 0.1 | Repo, git, `.gitignore` | Xong |
| 0.2 | Cấu trúc thư mục | Xong |
| 0.3 | Môi trường Python 3.12, ghim dependency | Xong |
| 0.4 | Nạp và kiểm tra toàn vẹn dữ liệu thô | Xong |
| 0.5 | Khóa phạm vi thành văn bản | Xong |
| 0.6 | Nhật ký quyết định — 48 quyết định của Owner | Xong |
| 0.7 | Đồng bộ cấu hình với quyết định đã chốt | Xong |
| 0.8 | Pre-Phase-1 Readiness Audit | Xong |
| 1.0 | Config Governance Hardening | Xong |
| 1.1 | Data Dictionary | Xong |
| 1.2 | EDA `application_train` | Xong |
| 1.3 | EDA `bureau` + `bureau_balance` | Xong |
| 1.4 | EDA `previous_application` + `installments_payments` | Xong |
| 1.5 | EDA `POS_CASH_balance` + `credit_card_balance` | Xong |
| 1.6 | Temporal semantics | Complete (Owner-accepted 2026-09-29) |
| 1.7 | Leakage evidence | Complete (technical commit Owner-approved 2026-09-30) |
| 1.8 | PHASE 1 handoff | Complete (Owner-approved 2026-09-30) — READY WITH CARRY-FORWARD |

Chi tiết trạng thái từng STEP và execution breakdown của PHASE 1:
[plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md](plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md)

## Tài liệu

| Tài liệu | Nội dung |
|---|---|
| [docs/00-pham-vi-du-an.md](docs/00-pham-vi-du-an.md) | **Phạm vi dự án** — bài toán, dữ liệu, mô hình, đánh giá, ranh giới, danh sách chưa chốt |
| [plans/260925-roadmap-phase-0-10/plan.md](plans/260925-roadmap-phase-0-10/plan.md) | **Lộ trình 12 PHASE** — mục tiêu và tiêu chí hoàn thành từng phase |
| [plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md](plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md) | **Nhật ký thực thi** — trạng thái từng STEP và execution breakdown PHASE 1 |
| [docs/tu-dien-du-lieu.md](docs/tu-dien-du-lieu.md) | **Từ điển dữ liệu** — 219 mô tả cột chính thức, độ phủ, điểm lệch |
| [docs/01-khao-sat-application-train.md](docs/01-khao-sat-application-train.md) | **Khảo sát `application_train`** — schema, biến mục tiêu, missingness, phân phối, anomaly inventory, liên hệ mô tả với biến mục tiêu |
| [docs/02-khao-sat-bureau.md](docs/02-khao-sat-bureau.md) | **Khảo sát `bureau` + `bureau_balance`** — ENTITY và PANEL THÁNG, schema, missingness, phân phối, anomaly inventory, quan hệ khóa và độ phủ |
| [docs/03-khao-sat-previous.md](docs/03-khao-sat-previous.md) | **Khảo sát `previous_application` + `installments_payments`** — ENTITY và EVENT, schema, missingness, phân phối, anomaly inventory, quan hệ khóa và độ phủ |
| [docs/04-khao-sat-pos-card.md](docs/04-khao-sat-pos-card.md) | **Khảo sát `POS_CASH_balance` + `credit_card_balance`** — hai bảng cùng kiểu hạt PANEL THÁNG, schema, missingness, phân phối, anomaly inventory, quan hệ khóa và độ phủ |
| [docs/05-temporal-semantics.md](docs/05-temporal-semantics.md) | **Temporal semantics** — 219/219 classification, evidence and consistency axes, discrepancy registry D1–D8, `MONTHS_BALANCE` case study, `365243` investigation |
| [docs/06-leakage-evidence.md](docs/06-leakage-evidence.md) | **Leakage evidence** — OUTCOME and AVAILABILITY evidence for 40 assessment units, evidence-only statuses, D1–D8 cross-reference, questions handed to PHASE 2; no leak-free, safety or feature-approval conclusion |
| [docs/07-phase-1-handoff.md](docs/07-phase-1-handoff.md) | **PHASE 1 handoff** — customer coverage of the seven tables (STEP 1.3 erratum), relationship/key audit, dictionary reconciliation, provenance register, carry-forward register, PHASE 2 Entry Contract, readiness verdict |

## Lộ trình

| PHASE | Nội dung |
|---|---|
| 0 | Khởi tạo và khóa phạm vi |
| 1 | Khảo sát dữ liệu và nghiệp vụ |
| 2 | Feature engineering và kiểm định dữ liệu |
| 3 | Huấn luyện và tinh chỉnh mô hình |
| 4 | Đánh giá, hiệu chuẩn và đối chuẩn ngành |
| 5 | Giải thích mô hình |
| 6 | Tầng nghiệp vụ: điểm, bậc rủi ro, hạn mức |
| 7 | What-if Analysis |
| 8 | Backend FastAPI |
| 9 | Frontend Next.js |
| 10 | Tích hợp và kiểm thử hệ thống |
| 11 | Fairness, hạn chế và báo cáo |

## Dữ liệu

Bộ **Home Credit Default Risk** (Kaggle). Dùng **8/10 file**, tổng **58.441.149 dòng** trên
7 bảng sinh feature.

| File | Dòng | Cột |
|---|---:|---:|
| `application_train.csv` | 307.511 | 122 |
| `bureau.csv` | 1.716.428 | 17 |
| `bureau_balance.csv` | 27.299.925 | 3 |
| `previous_application.csv` | 1.670.214 | 37 |
| `installments_payments.csv` | 13.605.401 | 8 |
| `POS_CASH_balance.csv` | 10.001.358 | 8 |
| `credit_card_balance.csv` | 3.840.312 | 23 |
| `HomeCredit_columns_description.csv` | 219 | 5 |

Tỷ lệ vỡ nợ **8,0729 %** (24.825 / 307.511).

Không dùng `application_test.csv` (thiếu cột `TARGET`) và `sample_submission.csv`.

`data/` không được commit. Đặt 8 file trên vào `data/raw/`, rồi kiểm tra toàn vẹn — mã băm
SHA-256 tham chiếu nằm ở `data/raw/CHECKSUMS.txt`, có trong repo.

## Cài đặt

Cần **Python 3.12** và khoảng 4 GB đĩa trống (2,5 GB dữ liệu thô + môi trường ảo).

```bash
python3.12 -m venv ../credit09-venv
../credit09-venv/bin/python -m pip install --upgrade pip
../credit09-venv/bin/python -m pip install -r requirements.txt
```

Môi trường ảo nằm **ngoài** thư mục repo (ở đây là thư mục `credit09-venv` cạnh repo): test
`tests/test_phase8_api_import_origin.py` từ chối các gói cài bên trong cây thư mục của repo, nên một
môi trường `.venv` đặt trong repo làm 5 test của tệp đó thất bại. Các lệnh dưới đây chạy từ thư mục gốc
của repo.

Kiểm tra môi trường và dữ liệu:

```bash
../credit09-venv/bin/python -m pytest tests/ -q
../credit09-venv/bin/python scripts/verify_raw_data.py
```

Trong một bản clone mới, chưa có `data/` và `artifacts/` (không được commit, `artifacts/` do pipeline tạo
ra), 17 test của `tests/test_audit_features.py` không đạt vì `FileNotFoundError` trên tệp trong
`artifacts/`; các nhóm test khác không bị ảnh hưởng. `verify_raw_data.py` cần tám tệp CSV trong `data/raw/`.

`requirements.in` khai báo 16 dependency trực tiếp kèm lý do ghim.
`requirements.txt` là bản khóa đầy đủ 142 gói, sinh từ `pip freeze`.

Bộ test kết thúc với một test được đánh dấu `xfail` có chủ ý: LightGBM áp `min_child_samples`
lên số lá ước tính từ hessian, nên một lá có thể chứa ít dòng hơn mức tối thiểu; test kiểm tra
đúng điều thư viện không bảo đảm. Đánh dấu `strict`, nên nếu một bản LightGBM sau này làm test
đạt thì bộ test báo lỗi để bỏ dấu `xfail`.

**Ràng buộc đã kiểm chứng:** `shap 0.49.1` không đọc được model của `xgboost 3.x`. Dự án
dùng cả LightGBM lẫn XGBoost nên bắt buộc `shap >= 0.52.0`.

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
lists 124 packages; `npm ci` installs the subset that fits the platform (68 packages on macOS).

One command starts the interface, and in the service modes the service as well:

```bash
bash scripts/launch.sh             # fixtures (default): the interface alone, on its fixtures
CREDIT09_API_BASE=http://127.0.0.1:8000/api/v1 bash scripts/launch.sh synthetic
```

The script is not an executable file, so it is started with `bash`. It starts the service with the Python
interpreter named on its `PYTHON` line; to use another environment, such as the one made in the install
step, add `--python` with the absolute path of its interpreter.

`synthetic` starts the synthetic service and then the interface calling it. `locked` starts the
locked-entry service and needs `--refit-manifest` and `--calibrator` with absolute paths. Every
process binds `127.0.0.1`; the script installs nothing, fetches nothing, runs no pipeline and
refuses to start when port 8000 or 3000 already answers. Stop it with Ctrl-C, which stops both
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

## Cấu trúc

```
src/          lõi nghiệp vụ, importable, testable
  config.py   SEED + mọi hằng số — khai báo DUY NHẤT
  paths.py    đường dẫn, không hard-code
  loading.py  nạp dữ liệu thô + kiểm tra toàn vẹn
  features/   làm sạch và tổng hợp 6 bảng phụ
  contracts/  hợp đồng feature, chống lệch train/serve
  models/     split, preprocess, woe, train, tune, evaluate, calibrate
  scoring/    PD → điểm → bậc → hạn mức. HÀM THUẦN, KHÔNG I/O
  explain/    SHAP, What-if
  pipeline/   điều phối
src/api/      vỏ HTTP FastAPI, chỉ gọi vào lõi src/; hợp đồng: docs/api-contract.md
frontend/     Next.js interface (fixture mode by default; reads the API of docs/api-contract.md)
data/         raw, interim, processed — không commit
artifacts/    model, hiệu chuẩn, hợp đồng, SHAP — không commit
notebooks/    khám phá, không phải dependency
tests/        gương của src/
docs/ plans/ scripts/
```

## Ba nguyên tắc kiến trúc

**Dữ liệu thô là bất biến.** Mọi dữ liệu đã xử lý phải sinh ra từ script chạy lại được.
Băm SHA-256 của 8 file gốc nằm trong repo làm bằng chứng xuất xứ.

**Hằng số nghiệp vụ khai báo ở một nơi duy nhất.** `src/config.py`. Giá trị chưa được quyết
thì để trống kèm ghi chú phase nào sẽ quyết, không điền giá trị phỏng đoán.

**`src/scoring/` là hàm thuần, không I/O.** Logic PD → điểm → bậc → hạn mức sẽ bị sửa nhiều
lần; để nó rải trong notebook rồi chép sang API là chắc chắn lệch nhau.
