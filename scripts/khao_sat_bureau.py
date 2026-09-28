"""STEP 1.3 - Khao sat mo ta bureau va bureau_balance.

Hop dong:  plans/260925-roadmap-phase-0-10/hop-dong-chung-step-1-3-1-5.md
Phu luc:   plans/260925-roadmap-phase-0-10/phu-luc-step-1-3-bureau.md
Ke hoach:  plans/260925-roadmap-phase-0-10/ke-hoach-thuc-thi-step-1-3.md

Chay:
    .venv/bin/python scripts/khao_sat_bureau.py build
    .venv/bin/python scripts/khao_sat_bureau.py validate
    .venv/bin/python scripts/khao_sat_bureau.py build --out-dir <thu-muc-tam>
"""

from __future__ import annotations

import argparse
import json
import resource
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import khao_sat_chung as kc  # noqa: E402
from src import config  # noqa: E402
from src.loading import RAW_FILE_SPECS, sha256_of, verify_raw_data  # noqa: E402
from src.paths import DATA_RAW, DOCS_DIR, PROJECT_ROOT  # noqa: E402

kc.khoa_determinism()

# --------------------------------------------------------------------------
# Build input. Owner chot 2026-09-27. KHONG phai dong ho.
# --------------------------------------------------------------------------

NGAY_LAP = "2026-09-27"

TOP_N_HIEN_THI = 20
K_DAU_MUT = 5

# Nguong doc duoc cua figure 07. Day la rang buoc KET XUAT HINH, khong phai
# nguong chat luong du lieu. Vuot nguong => HARD STOP, bao Owner, KHONG tu
# chuyen sang top-N.
NGUONG_DOC_DUOC_STATUS = 50

TEN_TAI_LIEU = "02-khao-sat-bureau"
F_BUREAU = "bureau.csv"
F_BALANCE = "bureau_balance.csv"
F_APP = config.APPLICATION_TABLE

# --------------------------------------------------------------------------
# FIXED FIGURE INVENTORY - Owner duyet 2026-09-27. Khong them, khong bot.
# --------------------------------------------------------------------------

COT_TIEN = ("AMT_CREDIT_SUM", "AMT_CREDIT_SUM_DEBT", "AMT_CREDIT_SUM_LIMIT",
            "AMT_CREDIT_SUM_OVERDUE")
COT_DAYS = ("DAYS_CREDIT", "DAYS_CREDIT_ENDDATE", "DAYS_ENDDATE_FACT", "DAYS_CREDIT_UPDATE")

FIGURE_INVENTORY = (
    "01-bureau-missingness", "02-bureau-amt", "03-bureau-days",
    "04-bureau-credit-active", "05-bureau-credit-type", "06-bureau-currency",
    "07-balance-status", "08-balance-months", "09-months-per-loan",
    "10-loans-per-customer", "11-coverage",
)

# --------------------------------------------------------------------------
# dtype tuong minh - giam bo nho VA lam dtype deterministic
# --------------------------------------------------------------------------

DTYPE_BUREAU = {
    "SK_ID_CURR": "int32", "SK_ID_BUREAU": "int32",
    "CREDIT_ACTIVE": "object", "CREDIT_CURRENCY": "object", "CREDIT_TYPE": "object",
    "DAYS_CREDIT": "int32", "CREDIT_DAY_OVERDUE": "int32",
}
# STATUS doc duoi dang object o buoc read_csv roi chuyen sang category trong build().
DTYPE_BALANCE = {"SK_ID_BUREAU": "int32", "MONTHS_BALANCE": "int8", "STATUS": "object"}


def duong_dan(out_dir: Path | None) -> dict[str, Path]:
    docs = DOCS_DIR if out_dir is None else out_dir / "docs"
    ev_dir = docs / "evidence" / TEN_TAI_LIEU
    return {
        "report": docs / f"{TEN_TAI_LIEU}.md",
        "evidence": ev_dir / "evidence.json",
        "figures": ev_dir / "figures",
    }


def bo_nho_dinh_mb() -> float:
    """Peak RSS. CHI in ra stdout - khong bao gio ghi vao evidence."""
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1048576


# --------------------------------------------------------------------------
# Nhom K - quan he khoa va do phu
# --------------------------------------------------------------------------


def nhom_k(b: pd.DataFrame, bb: pd.DataFrame, app_ids: pd.Index) -> dict:
    """K1-K9. Moi phep toan khoa dung pandas Index, khong dung set cua Python.

    Ly do: tap SK_ID_BUREAU co hang trieu phan tu; set Python ton hang tram MB
    va iterate khong deterministic duoi PYTHONHASHSEED khac nhau.
    """
    idx_b_bureau = pd.Index(b["SK_ID_BUREAU"].unique())
    idx_bb_bureau = pd.Index(bb["SK_ID_BUREAU"].unique())
    idx_b_curr = pd.Index(b["SK_ID_CURR"].unique())

    mau_so_khach = int(len(app_ids))

    # K5a - so thang tren moi khoan vay. Day la CARDINALITY o hat hien tai,
    # khong phai aggregation feature: khong gop gia tri cua cot do luong nao.
    thang_moi_vay = bb.groupby("SK_ID_BUREAU", sort=True).size()
    # K5b - so khoan vay tren moi khach. Cung ly le.
    vay_moi_khach = b.groupby("SK_ID_CURR", sort=True).size()

    def mo_ta_dem(s: pd.Series) -> dict:
        return {
            "count": int(len(s)), "min": int(s.min()), "max": int(s.max()),
            "mean": float(s.mean()), "median": float(s.median()),
            "phan_vi": {str(p): float(np.percentile(s, p)) for p in kc.PHAN_VI},
            "tong": int(s.sum()),
        }

    # K6a - mo coi: SK_ID_BUREAU co o bureau_balance nhung khong co o bureau.
    mo_coi_bureau = idx_bb_bureau.difference(idx_b_bureau)
    # K7a - cha khong con: SK_ID_BUREAU co o bureau nhung khong co thang nao.
    cha_khong_con = idx_b_bureau.difference(idx_bb_bureau)
    # K6b - mo coi: SK_ID_CURR co o bureau nhung khong co o application_train.
    mo_coi_curr = idx_b_curr.difference(app_ids)

    # K8b - PHEP NOI DUY NHAT cua STEP 1.3, hai chang, CHI mang khoa.
    mapping = b[["SK_ID_BUREAU", "SK_ID_CURR"]]          # dung hai cot khoa
    khop = mapping[mapping["SK_ID_BUREAU"].isin(idx_bb_bureau)]
    k8b = int(khop["SK_ID_CURR"].nunique())
    k8a = int(len(idx_b_curr))

    return {
        "K1_hat": {
            "bureau": {"hat_dong": "1 dong = 1 khoan vay o to chuc tin dung khac",
                       "hat_khoa_khai_bao": ["SK_ID_BUREAU"]},
            "bureau_balance": {"hat_dong": "1 dong = 1 thang cua 1 khoan vay",
                               "hat_khoa_khai_bao": ["SK_ID_BUREAU", "MONTHS_BALANCE"]},
        },
        "K2_khoa_nan": {
            "bureau.SK_ID_BUREAU": int(b["SK_ID_BUREAU"].isna().sum()),
            "bureau.SK_ID_CURR": int(b["SK_ID_CURR"].isna().sum()),
            "bureau_balance.SK_ID_BUREAU": int(bb["SK_ID_BUREAU"].isna().sum()),
            "bureau_balance.MONTHS_BALANCE": int(bb["MONTHS_BALANCE"].isna().sum()),
        },
        "K3_cardinality": {
            "bureau.SK_ID_BUREAU_phan_biet": int(len(idx_b_bureau)),
            "bureau.SK_ID_CURR_phan_biet": k8a,
            "bureau_balance.SK_ID_BUREAU_phan_biet": int(len(idx_bb_bureau)),
        },
        "K5a_thang_moi_khoan_vay": mo_ta_dem(thang_moi_vay),
        "K5b_khoan_vay_moi_khach": mo_ta_dem(vay_moi_khach),
        "K6a_mo_coi_bureau_balance_khong_co_o_bureau": int(len(mo_coi_bureau)),
        "K6b_mo_coi_bureau_khong_co_o_application_train": int(len(mo_coi_curr)),
        "K7a_bureau_khong_co_thang_nao": int(len(cha_khong_con)),
        "K8_do_phu": {
            "mau_so_application_train": mau_so_khach,
            "K8a_truc_tiep_bureau": k8a,
            "K8a_ty_le": k8a / mau_so_khach,
            "K8b_gian_tiep_bureau_balance_qua_bureau": k8b,
            "K8b_ty_le": k8b / mau_so_khach,
            "bat_bien_K8b_nho_hon_bang_K8a": bool(k8b <= k8a),
        },
        "K9_chong_lan_khoa": (
            "KHONG AP DUNG cho STEP 1.3. Hai bang o hai tang khac nhau va chi chia se mot "
            "khoa duy nhat SK_ID_BUREAU; quan he do da duoc do day du o K6a va K7a. Cau hoi "
            "chong lan giua hai bang cung kieu hat chi co y nghia o STEP 1.5."
        ),
        "join_registry": [
            {
                "ten": "K8b", "source_grain": "PANEL THANG - bureau_balance",
                "target_grain": "KHACH HANG - application_train",
                "join_key": "SK_ID_BUREAU -> bureau -> SK_ID_CURR (hai chang)",
                "purpose": "coverage", "expected_cardinality": "N:1 chang mot, N:1 chang hai",
                "output_purpose": "dem so SK_ID_CURR phan biet duoc phu",
                "cot_mang_qua": ["SK_ID_BUREAU", "SK_ID_CURR"],
            },
            {
                "ten": "K6a / K7a", "source_grain": "PANEL THANG - bureau_balance",
                "target_grain": "ENTITY - bureau", "join_key": "SK_ID_BUREAU",
                "purpose": "key_relationship", "expected_cardinality": "N:1",
                "output_purpose": "kiem toan ven - dem mo coi va cha khong con",
                "cot_mang_qua": ["SK_ID_BUREAU"],
            },
            {
                "ten": "K6b", "source_grain": "ENTITY - bureau",
                "target_grain": "KHACH HANG - application_train", "join_key": "SK_ID_CURR",
                "purpose": "key_relationship", "expected_cardinality": "N:1",
                "output_purpose": "kiem toan ven - dem mo coi",
                "cot_mang_qua": ["SK_ID_CURR"],
            },
        ],
        "_chuoi_dem": {"thang_moi_vay": thang_moi_vay, "vay_moi_khach": vay_moi_khach},
    }


# --------------------------------------------------------------------------
# Figure
# --------------------------------------------------------------------------


def ve_figures(b, bb, ev, k_chuoi, fdir: Path) -> list[str]:
    import matplotlib.pyplot as plt

    fdir.mkdir(parents=True, exist_ok=True)
    eb, ebb = ev["bang"]["bureau"], ev["bang"]["bureau_balance"]
    K = ev["K"]
    da_ve = []

    def xong(fig, ten):
        kc.luu_figure(fig, fdir / f"{ten}.png")
        da_ve.append(f"{ten}.png")

    # 01
    fig, ax = plt.subplots(figsize=(10, 5))
    kc.ve_missingness(ax, eb["C"], eb["A"]["cot_theo_thu_tu"], "bureau - ty le missing 17 cot")
    xong(fig, "01-bureau-missingness")

    # 02
    fig, axes = plt.subplots(1, 4, figsize=(20, 4))
    for ax, col in zip(axes, COT_TIEN):
        kc.ve_hist(ax, b[col], col, gioi_han_p99=True)
    fig.suptitle("bureau - bon cot tien")
    xong(fig, "02-bureau-amt")

    # 03
    fig, axes = plt.subplots(1, 4, figsize=(20, 4))
    for ax, col in zip(axes, COT_DAYS):
        kc.ve_hist(ax, b[col], col)
    fig.suptitle("bureau - bon cot DAYS")
    xong(fig, "03-bureau-days")

    # 04
    fig, ax = plt.subplots(figsize=(7, 4))
    kc.ve_tan_so(ax, eb["E"]["CREDIT_ACTIVE"]["tan_so"], "bureau - CREDIT_ACTIVE")
    xong(fig, "04-bureau-credit-active")

    # 05
    fig, ax = plt.subplots(figsize=(9, 6))
    kc.ve_tan_so(ax, eb["E"]["CREDIT_TYPE"]["tan_so"],
                 f"bureau - CREDIT_TYPE (top {TOP_N_HIEN_THI})", nhan_dai=40)
    xong(fig, "05-bureau-credit-type")

    # 06
    fig, ax = plt.subplots(figsize=(7, 4))
    kc.ve_tan_so(ax, eb["E"]["CREDIT_CURRENCY"]["tan_so"], "bureau - CREDIT_CURRENCY")
    xong(fig, "06-bureau-currency")

    # 07 - TOAN BO STATUS. Gate doc duoc da chay truoc khi goi ham nay.
    fig, ax = plt.subplots(figsize=(8, 5))
    kc.ve_tan_so(ax, ebb["E"]["STATUS"]["tan_so_day_du"],
                 f"bureau_balance - TOAN BO {len(ebb['E']['STATUS']['tan_so_day_du'])} gia tri STATUS")
    xong(fig, "07-balance-status")

    # 08
    fig, ax = plt.subplots(figsize=(9, 4))
    kc.ve_hist(ax, bb["MONTHS_BALANCE"].astype("float64"), "MONTHS_BALANCE")
    ax.set_title("bureau_balance - MONTHS_BALANCE")
    xong(fig, "08-balance-months")

    # 09 - K5a
    fig, ax = plt.subplots(figsize=(9, 4))
    s = k_chuoi["thang_moi_vay"]
    ax.hist(s.values, bins=min(96, int(s.max())), color=kc.MAU["c0"])
    ax.set_xlabel(f"So thang quan sat tren moi SK_ID_BUREAU\n"
                  f"(mau so: {len(s):,} SK_ID_BUREAU phan biet o bureau_balance)")
    ax.set_ylabel("So khoan vay")
    ax.set_title("K5a - cardinality PANEL -> ENTITY")
    xong(fig, "09-months-per-loan")

    # 10 - K5b
    fig, ax = plt.subplots(figsize=(9, 4))
    s2 = k_chuoi["vay_moi_khach"]
    ax.hist(s2.values, bins=min(80, int(s2.max())), color=kc.MAU["c0"])
    ax.set_xlabel(f"So khoan vay tren moi SK_ID_CURR\n"
                  f"(mau so: {len(s2):,} SK_ID_CURR phan biet o bureau)")
    ax.set_ylabel("So khach hang")
    ax.set_title("K5b - cardinality ENTITY -> KHACH HANG")
    xong(fig, "10-loans-per-customer")

    # 11 - coverage
    fig, ax = plt.subplots(figsize=(8, 4.5))
    mau_so = K["K8_do_phu"]["mau_so_application_train"]
    vals = [mau_so, K["K8_do_phu"]["K8a_truc_tiep_bureau"],
            K["K8_do_phu"]["K8b_gian_tiep_bureau_balance_qua_bureau"]]
    nhan = ["application_train\n(mau so)", "K8a - bureau\ntruc tiep",
            "K8b - bureau_balance\ngian tiep qua bureau"]
    ax.bar(nhan, vals, color=[kc.MAU["nen"], kc.MAU["c0"], kc.MAU["c1"]])
    for i, v in enumerate(vals):
        ax.text(i, v, f"{v:,}\n{v / mau_so * 100:.2f}%", ha="center", va="bottom", fontsize=9)
    ax.set_ylabel("So SK_ID_CURR phan biet")
    ax.set_title("K8 - do phu khach hang")
    xong(fig, "11-coverage")

    return da_ve


# --------------------------------------------------------------------------
# Render bao cao
# --------------------------------------------------------------------------


def _bang_cot(w, ten_bang, e, mo_ta):
    A, C, D, E, F = e["A"], e["C"], e["D"], e["E"], e["F"]
    w(f"### Schema — {kc.code(ten_bang)}")
    w("")
    w("| Mục | Giá trị |")
    w("|---|---|")
    w(f"| Số dòng | **{kc.so(A['so_dong'])}** |")
    w(f"| Số cột | **{kc.so(A['so_cot'])}** |")
    for k in sorted(A["dem_theo_dtype"]):
        w(f"| Số cột dtype `{k}` | {kc.so(A['dem_theo_dtype'][k])} |")
    w(f"| Cột không có `NaN` | {kc.so(C['so_cot_khong_missing'])} / {kc.so(A['so_cot'])} |")
    w("")
    w("| # | Cột | dtype | Phân biệt | `NaN` | Tỷ lệ `NaN` | Mô tả chính thức |")
    w("|---:|---|---|---:|---:|---:|---|")
    for i, col in enumerate(A["cot_theo_thu_tu"], 1):
        w(f"| {i} | {kc.code(col)} | `{A['dtype'][col]}` | {kc.so(A['nunique_bo_nan'][col])} "
          f"| {kc.so(C['so_missing'][col])} | {kc.pct(C['ty_le_missing'][col])} "
          f"| {kc.esc(mo_ta.get(col, '—'))} |")
    w("")
    w(f"### Khóa và trùng lặp — {kc.code(ten_bang)}")
    w("")
    w("| Mục | Giá trị |")
    w("|---|---|")
    w(f"| Khóa khai báo | {', '.join(kc.code(x) for x in F['khoa_khai_bao'])} |")
    w(f"| Tổ hợp khóa phân biệt | **{kc.so(F['so_to_hop_khoa_phan_biet'])}** |")
    w(f"| Trùng lặp trên khóa | {kc.so(F['trung_lap_tren_khoa'])} |")
    w(f"| Trùng lặp toàn bộ cột | {kc.so(F['trung_lap_toan_bo_cot'])} |")
    w(f"| **Khóa duy nhất** | **{'ĐẠT' if F['khoa_duy_nhat'] else 'KHÔNG ĐẠT'}** |")
    w("")
    if D:
        w(f"### Phân phối cột dtype số — {kc.code(ten_bang)}")
        w("")
        w("| Cột | count | min | p1 | p25 | median | p75 | p99 | max | mean | std | skew | `=0` | `<0` |")
        w("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
        for col in A["cot_theo_thu_tu"]:
            if col not in D or D[col].get("count", 0) == 0:
                continue
            s = D[col]
            w(f"| {kc.code(col)} | {kc.so(s['count'])} | {kc.thap(s['min'], 2)} "
              f"| {kc.thap(s['phan_vi']['1'], 2)} | {kc.thap(s['phan_vi']['25'], 2)} "
              f"| {kc.thap(s['median'], 2)} | {kc.thap(s['phan_vi']['75'], 2)} "
              f"| {kc.thap(s['phan_vi']['99'], 2)} | {kc.thap(s['max'], 2)} "
              f"| {kc.thap(s['mean'], 2)} | {kc.thap(s['std_ddof1'], 2)} "
              f"| {kc.thap(s['skewness'], 2)} | {kc.so(s['so_bang_0'])} | {kc.so(s['so_am'])} |")
        w("")
    if E:
        w(f"### Phân phối cột dtype `object` — {kc.code(ten_bang)}")
        w("")
        for col in sorted(E):
            s = E[col]
            day_du = "đầy đủ" if s["day_du"] else f"top {TOP_N_HIEN_THI}"
            w(f"**{kc.code(col)}** — cardinality {kc.so(s['cardinality'])}, hiển thị {day_du}")
            w("")
            w("| Hạng mục | Số | Tỷ lệ |")
            w("|---|---:|---:|")
            for r in s["tan_so"]:
                w(f"| {kc.esc(r['hang_muc'])} | {kc.so(r['so'])} | {kc.pct(r['ty_le'])} |")
            w("")


def render(ev: dict, mo_ta_b: dict, mo_ta_bb: dict) -> str:
    L: list[str] = []
    w = L.append
    p = ev["provenance"]
    K = ev["K"]
    eb, ebb = ev["bang"]["bureau"], ev["bang"]["bureau_balance"]

    w("# Khảo sát `bureau` và `bureau_balance` — STEP 1.3")
    w("")
    w(f"**Ngày lập:** {NGAY_LAP}")
    w("**PHASE 1 · STEP 1.3** — ENTITY + PANEL THÁNG, quan hệ hai tầng")
    w("**Hợp đồng:** "
      "[chung](../plans/260925-roadmap-phase-0-10/hop-dong-chung-step-1-3-1-5.md) · "
      "[phụ lục 1.3](../plans/260925-roadmap-phase-0-10/phu-luc-step-1-3-bureau.md)")
    w("")
    w("> ## Tài liệu này là QUAN SÁT MÔ TẢ — `NON-PARAMETER`")
    w(">")
    w("> **Không một con số nào trong đây là tham số tiền xử lý.** Mọi thống kê tính trên **toàn")
    w("> bộ** hai bảng, tức đã bao gồm phần dữ liệu sẽ trở thành **Holdout**. Nếu PHASE 2 lấy một")
    w("> con số từ đây làm tham số, **đó là rò rỉ sang Holdout** — DEC-028, DEC-029.")
    w(">")
    w("> Tài liệu **không** kết luận rò rỉ (STEP 1.7), **không** định nghĩa ngữ nghĩa thời gian")
    w("> (STEP 1.6), **không** tổng hợp feature, **không** đề xuất xử lý (PHASE 2).")
    w("")
    w("---")
    w("")

    w("## 0. Xuất xứ")
    w("")
    w("| Mục | Giá trị |")
    w("|---|---|")
    for f in p["file_tho"]:
        w(f"| {kc.code(f['ten'])} | `{f['sha256']}` |")
    w(f"| Script | {kc.code(p['script_file'])} |")
    w(f"| SHA-256 script | `{p['script_sha256']}` |")
    w(f"| Module chung | {kc.code(p['module_chung_file'])} · `{p['module_chung_sha256']}` |")
    w(f"| Từ điển | {kc.code(p['dictionary_file'])} |")
    w(f"| `NGAY_LAP` | `{p['NGAY_LAP']}` |")
    w(f"| Python · pandas · numpy · matplotlib | `{p['python']}` · `{p['pandas']}` · "
      f"`{p['numpy']}` · `{p['matplotlib']}` |")
    w(f"| Toàn vẹn 8 file thô | **{p['raw_integrity']}** |")
    w("")
    w("Tài liệu là **build output**. Chạy lại trên cùng dữ liệu thô, cùng mã nguồn, cùng môi")
    w("trường và cùng `NGAY_LAP` cho ra file **giống từng byte**. Không con số nào gõ tay.")
    w("")

    # ---- Muc 1: HAT DU LIEU, dung TRUOC moi con so ----
    w("## 1. Hạt dữ liệu và quan hệ — đọc trước mọi con số")
    w("")
    w("| Bảng | Kiểu hạt | Một dòng là gì | Khóa khai báo |")
    w("|---|---|---|---|")
    w(f"| {kc.code('bureau')} | **ENTITY** | {kc.esc(K['K1_hat']['bureau']['hat_dong'])} "
      f"| {', '.join(kc.code(x) for x in K['K1_hat']['bureau']['hat_khoa_khai_bao'])} |")
    w(f"| {kc.code('bureau_balance')} | **PANEL THÁNG** "
      f"| {kc.esc(K['K1_hat']['bureau_balance']['hat_dong'])} "
      f"| {', '.join(kc.code(x) for x in K['K1_hat']['bureau_balance']['hat_khoa_khai_bao'])} |")
    w("")
    w("```")
    w("bureau_balance  --SK_ID_BUREAU-->  bureau  --SK_ID_CURR-->  application_train")
    w("  (PANEL THÁNG)                    (ENTITY)                  (KHÁCH HÀNG)")
    w("```")
    w("")
    w("**`bureau_balance` KHÔNG có cột `SK_ID_CURR`.** Nó là bảng duy nhất trong sáu bảng phụ như")
    w("vậy. Độ phủ khách hàng của nó là **gián tiếp**, bắt buộc đi qua `bureau`. **Cấm** join trực")
    w("tiếp `bureau_balance` → `application_train`: hai bảng không có khóa chung.")
    w("")
    w("Hệ quả khi đọc tài liệu: một thống kê của `bureau_balance` là thống kê **ở hạt tháng**,")
    w("không phải ở hạt khách hàng. Không đọc nó như đặc điểm của khách hàng.")
    w("")

    w("## 2. `bureau` — ENTITY")
    w("")
    _bang_cot(w, "bureau", eb, mo_ta_b)

    w("## 3. `bureau_balance` — PANEL THÁNG")
    w("")
    _bang_cot(w, "bureau_balance", ebb, mo_ta_bb)

    # ---- Muc 4: K ----
    w("## 4. K — quan hệ khóa và độ phủ")
    w("")
    w("### Join registry")
    w("")
    w("Mọi phép nối khai đủ **sáu trường** theo mục 4.1 hợp đồng chung. Ngoài các mục dưới đây,")
    w("**không** có phép nối nào khác trong STEP 1.3.")
    w("")
    w("| Tên | `source_grain` | `target_grain` | `join_key` | `purpose` | `expected_cardinality` | `output_purpose` | Cột mang qua |")
    w("|---|---|---|---|---|---|---|---|")
    for j in K["join_registry"]:
        w(f"| **{kc.esc(j['ten'])}** | {kc.esc(j['source_grain'])} | {kc.esc(j['target_grain'])} "
          f"| {kc.code(j['join_key'])} | `{j['purpose']}` | {kc.esc(j['expected_cardinality'])} "
          f"| {kc.esc(j['output_purpose'])} | {', '.join(kc.code(c) for c in j['cot_mang_qua'])} |")
    w("")
    w("**Không cột đo lường nào đi qua bất kỳ phép nối nào.** Mọi `cot_mang_qua` đều là cột khóa.")
    w("")
    w("### K2 — khóa `NaN`")
    w("")
    w("| Khóa | Số `NaN` |")
    w("|---|---:|")
    for k in sorted(K["K2_khoa_nan"]):
        w(f"| {kc.code(k)} | {kc.so(K['K2_khoa_nan'][k])} |")
    w("")
    w("### K3 — cardinality")
    w("")
    w("| Mục | Giá trị |")
    w("|---|---:|")
    for k in sorted(K["K3_cardinality"]):
        w(f"| {kc.code(k)} | {kc.so(K['K3_cardinality'][k])} |")
    w("")
    w("### K5 — bằng chứng quan hệ một-nhiều")
    w("")
    w("Đây là **cardinality ở hạt hiện tại** — đếm dòng con trên mỗi khóa cha. **Không** phải")
    w("aggregation feature: không gộp giá trị của bất kỳ cột đo lường nào.")
    w("")
    w("| Đại lượng | count | min | p25 | median | p75 | p99 | max | mean |")
    w("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for ten, key in (("K5a — tháng / khoản vay", "K5a_thang_moi_khoan_vay"),
                     ("K5b — khoản vay / khách", "K5b_khoan_vay_moi_khach")):
        s = K[key]
        w(f"| {ten} | {kc.so(s['count'])} | {kc.so(s['min'])} | {kc.thap(s['phan_vi']['25'], 1)} "
          f"| {kc.thap(s['median'], 1)} | {kc.thap(s['phan_vi']['75'], 1)} "
          f"| {kc.thap(s['phan_vi']['99'], 1)} | {kc.so(s['max'])} | {kc.thap(s['mean'], 2)} |")
    w("")
    w("### K6, K7 — toàn vẹn tham chiếu")
    w("")
    w("| Mục | Số |")
    w("|---|---:|")
    w(f"| **K6a** — `SK_ID_BUREAU` ở `bureau_balance` **không** có ở `bureau` "
      f"| {kc.so(K['K6a_mo_coi_bureau_balance_khong_co_o_bureau'])} |")
    w(f"| **K6b** — `SK_ID_CURR` ở `bureau` **không** có ở `application_train` "
      f"| {kc.so(K['K6b_mo_coi_bureau_khong_co_o_application_train'])} |")
    w(f"| **K7a** — `SK_ID_BUREAU` ở `bureau` **không** có tháng nào "
      f"| {kc.so(K['K7a_bureau_khong_co_thang_nao'])} |")
    w("")
    w("### K8 — độ phủ khách hàng")
    w("")
    d = K["K8_do_phu"]
    w("| Mục | Số | Tỷ lệ |")
    w("|---|---:|---:|")
    w(f"| Mẫu số — `application_train` | **{kc.so(d['mau_so_application_train'])}** | 100 % |")
    w(f"| **K8a** — `bureau`, trực tiếp | **{kc.so(d['K8a_truc_tiep_bureau'])}** "
      f"| {kc.pct(d['K8a_ty_le'])} |")
    w(f"| **K8b** — `bureau_balance`, **gián tiếp qua `bureau`** "
      f"| **{kc.so(d['K8b_gian_tiep_bureau_balance_qua_bureau'])}** | {kc.pct(d['K8b_ty_le'])} |")
    w("")
    w(f"**Bất biến `K8b ≤ K8a`: {'ĐẠT' if d['bat_bien_K8b_nho_hon_bang_K8a'] else 'KHÔNG ĐẠT'}.** "
      "Khách hàng được `bureau_balance` phủ bắt buộc là **tập con** của khách được `bureau` phủ, "
      "vì đường đi qua `bureau`.")
    w("")
    w(f"**K9.** {kc.esc(K['K9_chong_lan_khoa'])}")
    w("")

    # ---- Muc 5: G ----
    w("## 5. G — anomaly inventory")
    w("")
    w("Hai bảng **tách riêng**. Mỗi mục đủ năm trường và một dòng bàn giao. Không mục nào mang")
    w("phán quyết. **Không sửa, không clip, không impute, không loại bỏ.**")
    w("")
    g_any = eb["G"]
    w("> **G1 là SÀNG LỌC, không phải kết luận.** " + kc.esc(g_any["g1_ban_chat"]))
    w("")
    w("Kích hoạt khi thoả **một** trong bốn điều kiện: "
      + " · ".join(f"`{x}`" for x in g_any["g1_dieu_kien"]) + ".")
    w("")
    w("**Loại trừ theo vai trò cột.** " + kc.esc(g_any["g1_loai_tru"]["ban_chat"]))
    w("")
    w("| Bảng | Cột không tham gia G1 |")
    w("|---|---|")
    for ten in ("bureau", "bureau_balance"):
        w(f"| {kc.code(ten)} | "
          + ", ".join(kc.code(x) for x in ev["bang"][ten]["G"]["g1_loai_tru"]["cot"]) + " |")
    w("")
    w("**Hạn chế phương pháp đã biết — ghi nhận, không sửa trong STEP 1.3.**")
    w("")
    for i, x in enumerate(g_any["g1_han_che_phuong_phap"], 1):
        w(f"{i}. {kc.esc(x)}")
    w("")
    for ten in ("bureau", "bureau_balance"):
        G = ev["bang"][ten]["G"]
        w(f"### {kc.code(ten)} — {kc.so(G['so_muc'])} mục")
        w("")
        if G["muc"]:
            w("| # | Loại | Cột | Bằng chứng | Số bản ghi | Tỷ lệ | Bàn giao |")
            w("|---:|---|---|---|---:|---:|---|")
            for i, m in enumerate(G["muc"], 1):
                w(f"| {i} | {kc.esc(m['loai'])} | {kc.code(m['cot'])} | {kc.esc(m['bang_chung'])} "
                  f"| {kc.so(m['so_ban_ghi'])} | {kc.pct(m['ty_le'])} | `{kc.esc(m['handoff'])}` |")
        else:
            w("Không có mục nào.")
        w("")
    w(f"**G8.** {kc.esc(g_any['g8_trang_thai'])}")
    w("")

    # ---- Figure ----
    w("## 6. Figure")
    w("")
    w(f"Đúng **{len(ev['figures'])}** figure theo FIXED FIGURE INVENTORY Owner duyệt 2026-09-27.")
    w("Inclusion **không** phải phát biểu về độ quan trọng.")
    w("")
    st = ev["figure_07_gate"]
    w(f"**Gate figure 07.** Cardinality `STATUS` đo trên toàn bộ dữ liệu: "
      f"**{kc.so(st['cardinality'])}**; ngưỡng đọc được: {kc.so(st['nguong'])}. "
      f"Kết quả: **{st['ket_qua']}** → render **toàn bộ** giá trị `STATUS`, không rút gọn.")
    w("")
    for ten in ev["figures"]:
        w(f"![{ten}](evidence/{TEN_TAI_LIEU}/figures/{ten})")
        w("")

    # ---- Findings ----
    w("---")
    w("")
    w("## Findings")
    w("")
    w("Chỉ quan sát. Không khuyến nghị xử lý.")
    w("")
    fnd = [
        f"`bureau` có {kc.so(eb['A']['so_dong'])} dòng trên "
        f"{kc.so(K['K3_cardinality']['bureau.SK_ID_BUREAU_phan_biet'])} `SK_ID_BUREAU` phân biệt; "
        f"khóa **{'duy nhất' if eb['F']['khoa_duy_nhat'] else 'KHÔNG duy nhất'}**.",
        f"`bureau_balance` có {kc.so(ebb['A']['so_dong'])} dòng trên "
        f"{kc.so(K['K3_cardinality']['bureau_balance.SK_ID_BUREAU_phan_biet'])} `SK_ID_BUREAU` "
        f"phân biệt; khóa `SK_ID_BUREAU` + `MONTHS_BALANCE` "
        f"**{'duy nhất' if ebb['F']['khoa_duy_nhat'] else 'KHÔNG duy nhất'}**.",
        f"Trung vị **{kc.thap(K['K5a_thang_moi_khoan_vay']['median'], 1)}** tháng trên mỗi khoản "
        f"vay, tối đa {kc.so(K['K5a_thang_moi_khoan_vay']['max'])}.",
        f"Trung vị **{kc.thap(K['K5b_khoan_vay_moi_khach']['median'], 1)}** khoản vay trên mỗi "
        f"khách, tối đa {kc.so(K['K5b_khoan_vay_moi_khach']['max'])}.",
        f"Độ phủ: `bureau` phủ **{kc.pct(d['K8a_ty_le'])}** khách hàng; `bureau_balance` phủ "
        f"**{kc.pct(d['K8b_ty_le'])}** qua `bureau`.",
        f"Toàn vẹn tham chiếu: K6a = {kc.so(K['K6a_mo_coi_bureau_balance_khong_co_o_bureau'])}, "
        f"K6b = {kc.so(K['K6b_mo_coi_bureau_khong_co_o_application_train'])}, "
        f"K7a = {kc.so(K['K7a_bureau_khong_co_thang_nao'])}.",
        f"Anomaly inventory: `bureau` {kc.so(eb['G']['so_muc'])} mục, "
        f"`bureau_balance` {kc.so(ebb['G']['so_muc'])} mục — tất cả ở trạng thái quan sát hoặc "
        f"ứng viên, đều có đích bàn giao.",
    ]
    for i, s in enumerate(fnd, 1):
        w(f"{i}. {s}")
    w("")

    w("## Bàn giao")
    w("")
    w("| Nội dung | Đích |")
    w("|---|---|")
    w("| Miền giá trị `MONTHS_BALANCE`, `DAYS_CREDIT`, `DAYS_CREDIT_ENDDATE`, `DAYS_ENDDATE_FACT`, `DAYS_CREDIT_UPDATE` — để định nghĩa ngữ nghĩa thời gian | **STEP 1.6** |")
    w("| Các cột có giá trị âm — cột nào hợp lệ theo ngữ nghĩa cần STEP 1.6 phán định | **STEP 1.6** |")
    w("| Anomaly inventory kèm bằng chứng | **STEP 1.7** và **PHASE 2** |")
    w("| Hạn chế phương pháp của G1 trên biến nhị phân và biến bị chặn | **PHASE 2** |")
    w("| Bảng missingness — **đầu vào** cho quyết định, không phải quyết định | **PHASE 2** |")
    w("| Quan hệ hai tầng và cardinality K5a/K5b — đầu vào cho thiết kế tổng hợp | **PHASE 2** |")
    w(f"| Độ phủ K8a = {kc.so(d['K8a_truc_tiep_bureau'])}, K8b = "
      f"{kc.so(d['K8b_gian_tiep_bureau_balance_qua_bureau'])} — mẫu số bảng độ phủ | **STEP 1.8** |")
    w("| Quan hệ cộng/trừ giữa các cột — cần đọc thủ công | **PHASE 2** |")
    w("")
    w("Mọi mục trên là **câu hỏi mở**, không phải việc đã làm.")
    w("")
    w("---")
    w("")
    w("**STEP 1.3 — tài liệu mô tả. Không quyết định tiền xử lý, không tổng hợp feature, không")
    w("kết luận rò rỉ, không định nghĩa ngữ nghĩa thời gian, không tham số mô hình.**")
    w("")
    return "\n".join(L)


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------


def build(out_dir: Path | None) -> dict:
    su_co = verify_raw_data()
    if su_co:
        raise SystemExit("HARD STOP - raw integrity truoc build:\n" + "\n".join(su_co))

    b = pd.read_csv(DATA_RAW / F_BUREAU, dtype=DTYPE_BUREAU, low_memory=False)
    bb = pd.read_csv(DATA_RAW / F_BALANCE, dtype=DTYPE_BALANCE, low_memory=False)
    mb_bb_object = bb.memory_usage(deep=True).sum() / 1048576
    # Danh muc category phai SAP XEP TUONG MINH, khong de pandas tu suy thu tu:
    # ma hoa category phai giong nhau giua moi lan chay. Danh muc lay tu chinh du
    # lieu roi sort chu khong hard-code - neu hard-code, mot hang muc moi xuat hien
    # se bi bien am tham thanh NaN.
    bb["STATUS"] = pd.Categorical(
        bb["STATUS"], categories=sorted(bb["STATUS"].dropna().unique().tolist()),
        ordered=False,
    )
    app_ids = pd.Index(
        pd.read_csv(DATA_RAW / F_APP, usecols=[config.ID_COLUMN], dtype={config.ID_COLUMN: "int32"})
        [config.ID_COLUMN].unique()
    )

    mb_b = b.memory_usage(deep=True).sum() / 1048576
    mb_bb = bb.memory_usage(deep=True).sum() / 1048576
    print(f"bo nho thuong tru: bureau {mb_b:.0f} MB · bureau_balance {mb_bb:.0f} MB "
          f"(truoc khi chuyen STATUS sang category: {mb_bb_object:.0f} MB) · "
          f"peak RSS {bo_nho_dinh_mb():.0f} MB")

    # ---- Layer 2: chin gate doi chieu nguon. Lech = HARD STOP ----
    loi = []
    for ten, df in ((F_BUREAU, b), (F_BALANCE, bb)):
        spec = RAW_FILE_SPECS[ten]
        if len(df) != spec.rows:
            loi.append(f"{ten}: {len(df)} dong != {spec.rows}")
        if len(df.columns) != spec.columns:
            loi.append(f"{ten}: {len(df.columns)} cot != {spec.columns}")
        for k in spec.key_columns:
            if k not in df.columns:
                loi.append(f"{ten}: thieu cot khoa {k}")
    if config.ID_COLUMN in bb.columns:
        loi.append("gate 2.7: bureau_balance KHONG duoc co SK_ID_CURR")
    if len(app_ids) != RAW_FILE_SPECS[F_APP].rows:
        loi.append(f"mau so khach {len(app_ids)} != {RAW_FILE_SPECS[F_APP].rows}")
    if loi:
        raise SystemExit("HARD STOP - Layer 2:\n" + "\n".join(loi))

    mo_ta_b = kc.nap_mo_ta(DOCS_DIR / "tu-dien-du-lieu.md", F_BUREAU)
    mo_ta_bb = kc.nap_mo_ta(DOCS_DIR / "tu-dien-du-lieu.md", F_BALANCE)

    bang = {}
    for ten, df, mo_ta in (("bureau", b, mo_ta_b), ("bureau_balance", bb, mo_ta_bb)):
        ten_file = F_BUREAU if ten == "bureau" else F_BALANCE
        cot_so = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
        # Cot hang muc gom ca object lan category. Chi so sanh dtype == object se bo
        # sot STATUS, keo theo mat khoi nhom E va lam figure tan so STATUS sap.
        cot_obj = [c for c in df.columns if pd.api.types.is_object_dtype(df[c])
                   or isinstance(df[c].dtype, pd.CategoricalDtype)]
        a = kc.nhom_a(df)
        c = kc.nhom_c(df)
        d = kc.nhom_d(df, cot_so, K_DAU_MUT)
        e = kc.nhom_e(df, cot_obj, TOP_N_HIEN_THI)
        khoa = ("SK_ID_BUREAU",) if ten == "bureau" else ("SK_ID_BUREAU", "MONTHS_BALANCE")
        f = kc.nhom_f(df, khoa)
        # G1 structural exclusion suy tu METADATA NGUON, khong hard-code.
        loai_tru = set(RAW_FILE_SPECS[ten_file].key_columns)
        if config.TARGET_COLUMN in df.columns:
            loai_tru.add(config.TARGET_COLUMN)
        g = kc.nhom_g(df, a, c, d, e, mo_ta, loai_tru, TOP_N_HIEN_THI)
        bang[ten] = {"A": a, "C": c, "D": d, "E": e, "F": f, "G": g}

    K = nhom_k(b, bb, app_ids)
    if not K["K8_do_phu"]["bat_bien_K8b_nho_hon_bang_K8a"]:
        raise SystemExit(
            "HARD STOP - bat bien K8b <= K8a bi vi pham. "
            f"K8a={K['K8_do_phu']['K8a_truc_tiep_bureau']} "
            f"K8b={K['K8_do_phu']['K8b_gian_tiep_bureau_balance_qua_bureau']}. "
            "Khong sua logic de lam cho dung. Bao Owner."
        )
    k_chuoi = K.pop("_chuoi_dem")

    # ---- Gate figure 07: do cardinality STATUS truoc khi render ----
    card_status = bang["bureau_balance"]["E"]["STATUS"]["cardinality"]
    doc_duoc = card_status <= NGUONG_DOC_DUOC_STATUS
    if not doc_duoc:
        raise SystemExit(
            f"HARD STOP - gate figure 07: STATUS cardinality = {card_status} "
            f"vuot nguong doc duoc {NGUONG_DOC_DUOC_STATUS}. "
            "KHONG render figure thay the. KHONG chuyen top-N. KHONG nhom Other. Bao Owner."
        )

    ev = {
        "provenance": {
            "NGAY_LAP": NGAY_LAP,
            "file_tho": [
                {"ten": kc.tuong_doi(DATA_RAW / t, PROJECT_ROOT),
                 "sha256": sha256_of(DATA_RAW / t)}
                for t in (F_BUREAU, F_BALANCE, F_APP)
            ],
            "script_file": kc.tuong_doi(Path(__file__), PROJECT_ROOT),
            "script_sha256": sha256_of(Path(__file__).resolve()),
            "module_chung_file": kc.tuong_doi(Path(kc.__file__), PROJECT_ROOT),
            "module_chung_sha256": sha256_of(Path(kc.__file__).resolve()),
            "dictionary_file": kc.tuong_doi(DOCS_DIR / "tu-dien-du-lieu.md", PROJECT_ROOT),
            "python": sys.version.split()[0], "pandas": pd.__version__,
            "numpy": np.__version__, "matplotlib": __import__("matplotlib").__version__,
            "raw_integrity": f"DAT {len(RAW_FILE_SPECS)}/{len(RAW_FILE_SPECS)} SHA-256",
            "nhan": "DESCRIPTIVE ONLY - NON-PARAMETER",
        },
        "bang": bang,
        "K": K,
        "figure_07_gate": {
            "cardinality": card_status, "nguong": NGUONG_DOC_DUOC_STATUS,
            "ket_qua": "DOC DUOC",
            "hanh_dong": "render toan bo gia tri STATUS, khong rut gon",
        },
        "ast": kc.quet_ast(Path(__file__).read_text(encoding="utf-8"))
        | {"module_chung": kc.quet_ast(Path(kc.__file__).read_text(encoding="utf-8"))},
    }

    p = duong_dan(out_dir)
    da_ve = ve_figures(b, bb, ev, k_chuoi, p["figures"])
    ev["figures"] = sorted(da_ve)
    if ev["figures"] != sorted(f"{x}.png" for x in FIGURE_INVENTORY):
        raise SystemExit("HARD STOP - figure inventory mismatch")

    kc.ghi_evidence(p["evidence"], ev)
    p["report"].parent.mkdir(parents=True, exist_ok=True)
    p["report"].write_text(render(ev, mo_ta_b, mo_ta_bb), encoding="utf-8")

    su_co_sau = verify_raw_data()
    if su_co_sau:
        raise SystemExit("HARD STOP - raw integrity sau build:\n" + "\n".join(su_co_sau))

    print(f"build xong: {len(da_ve)} figure · peak RSS {bo_nho_dinh_mb():.0f} MB")
    return ev


# --------------------------------------------------------------------------
# Validate
# --------------------------------------------------------------------------


def validate(out_dir: Path | None) -> int:
    p = duong_dan(out_dir)
    ev = json.loads(p["evidence"].read_text(encoding="utf-8"))
    md = p["report"].read_text(encoding="utf-8")
    K = ev["K"]
    eb, ebb = ev["bang"]["bureau"], ev["bang"]["bureau_balance"]
    ket: list[tuple[str, bool, str]] = []

    def ck(ten, dk, ct=""):
        ket.append((ten, bool(dk), ct))

    # LAYER 1
    su_co = verify_raw_data()
    ck("L1.1 raw integrity 8/8", not su_co, "; ".join(su_co))

    # LAYER 2 - chin gate
    sb, sbb = RAW_FILE_SPECS[F_BUREAU], RAW_FILE_SPECS[F_BALANCE]
    ck("L2.1 bureau so dong", eb["A"]["so_dong"] == sb.rows, str(eb["A"]["so_dong"]))
    ck("L2.2 bureau so cot", eb["A"]["so_cot"] == sb.columns, str(eb["A"]["so_cot"]))
    ck("L2.3 bureau co SK_ID_CURR + SK_ID_BUREAU",
       all(k in eb["A"]["cot_theo_thu_tu"] for k in sb.key_columns))
    ck("L2.4 bureau_balance so dong", ebb["A"]["so_dong"] == sbb.rows, str(ebb["A"]["so_dong"]))
    ck("L2.5 bureau_balance so cot", ebb["A"]["so_cot"] == sbb.columns, str(ebb["A"]["so_cot"]))
    ck("L2.6 bureau_balance co SK_ID_BUREAU", "SK_ID_BUREAU" in ebb["A"]["cot_theo_thu_tu"])
    ck("L2.7 bureau_balance KHONG co SK_ID_CURR",
       config.ID_COLUMN not in ebb["A"]["cot_theo_thu_tu"])
    ck("L2.8 do phu <= mau so",
       K["K8_do_phu"]["K8a_truc_tiep_bureau"] <= K["K8_do_phu"]["mau_so_application_train"]
       and K["K8_do_phu"]["K8b_gian_tiep_bureau_balance_qua_bureau"]
       <= K["K8_do_phu"]["mau_so_application_train"])
    ck("L2.9 mau so = 307.511",
       K["K8_do_phu"]["mau_so_application_train"] == RAW_FILE_SPECS[F_APP].rows)

    # LAYER 3
    for ten, e in (("bureau", eb), ("bureau_balance", ebb)):
        n = e["A"]["so_dong"]
        ck(f"L3.1 {ten} missing + non-missing = n",
           all(v == n for v in e["C"]["tong_kiem_tra"].values()))
        ck(f"L3.2 {ten} nunique <= non-missing",
           all(e["A"]["nunique_bo_nan"][k] <= n - e["C"]["so_missing"][k]
               for k in e["A"]["cot_theo_thu_tu"]))
        ck(f"L3.3 {ten} tong tan so + NaN = n",
           all(e["E"][k]["tong_tan_so_tat_ca"] + e["E"][k]["so_nan"] == n for k in e["E"]))
        thu_tu = True
        for k, s in e["D"].items():
            if s.get("count", 0) == 0:
                continue
            seq = [s["min"], s["phan_vi"]["1"], s["phan_vi"]["25"], s["median"],
                   s["phan_vi"]["75"], s["phan_vi"]["99"], s["max"]]
            if any(x is None for x in seq) or any(seq[i] > seq[i + 1] + 1e-9
                                                  for i in range(len(seq) - 1)):
                thu_tu = False
        ck(f"L3.4 {ten} thu tu phan vi", thu_tu)
    ck("L3.5 BAT BIEN K8b <= K8a", K["K8_do_phu"]["bat_bien_K8b_nho_hon_bang_K8a"],
       f"K8a={K['K8_do_phu']['K8a_truc_tiep_bureau']} "
       f"K8b={K['K8_do_phu']['K8b_gian_tiep_bureau_balance_qua_bureau']}")
    ck("L3.6 K6a <= so SK_ID_BUREAU phan biet cua bureau_balance",
       K["K6a_mo_coi_bureau_balance_khong_co_o_bureau"]
       <= K["K3_cardinality"]["bureau_balance.SK_ID_BUREAU_phan_biet"])
    ck("L3.7 K7a <= so SK_ID_BUREAU phan biet cua bureau",
       K["K7a_bureau_khong_co_thang_nao"] <= K["K3_cardinality"]["bureau.SK_ID_BUREAU_phan_biet"])
    ck("L3.8 join registry du 6 truong",
       all(all(f in j for f in ("source_grain", "target_grain", "join_key", "purpose",
                                "expected_cardinality", "output_purpose"))
           for j in K["join_registry"]))
    ck("L3.9 join purpose hop le",
       all(j["purpose"] in ("structural", "key_relationship", "coverage")
           for j in K["join_registry"]))
    ck("L3.10 join chi mang cot khoa",
       all(all(c in ("SK_ID_BUREAU", "SK_ID_CURR") for c in j["cot_mang_qua"])
           for j in K["join_registry"]))
    ck("L3.11 G1 loai tru dung metadata",
       set(eb["G"]["g1_loai_tru"]["cot"]) == set(RAW_FILE_SPECS[F_BUREAU].key_columns)
       and set(ebb["G"]["g1_loai_tru"]["cot"]) == set(RAW_FILE_SPECS[F_BALANCE].key_columns),
       f"bureau={eb['G']['g1_loai_tru']['cot']} bb={ebb['G']['g1_loai_tru']['cot']}")
    ck("L3.12 G1 khong chua cot khoa",
       all(m["cot"] not in RAW_FILE_SPECS[F_BUREAU].key_columns
           for m in eb["G"]["muc"] if m["quy_tac"] == "G1")
       and all(m["cot"] not in RAW_FILE_SPECS[F_BALANCE].key_columns
               for m in ebb["G"]["muc"] if m["quy_tac"] == "G1"))
    ck("L3.13 gate figure 07 PASS",
       ev["figure_07_gate"]["ket_qua"] == "DOC DUOC"
       and ev["figure_07_gate"]["cardinality"] <= ev["figure_07_gate"]["nguong"])

    # LAYER 4
    so_bang, lech = kc.kiem_bang_markdown(md)
    ck("L4.1 bang Markdown khong lech o", lech == 0, f"{so_bang} bang, {lech} lech")
    ck("L4.2 khong ky tu dieu khien", kc.ky_tu_dieu_khien(md) == 0)
    treo = kc.anchor_treo(md)
    ck("L4.3 anchor khong treo", not treo, str(treo))
    ck("L4.4 anomaly du 5 truong + handoff",
       all(all(f in m for f in ("loai", "cot", "bang_chung", "so_ban_ghi", "ty_le", "handoff"))
           and m["handoff"].startswith("handoff for")
           for e in (eb, ebb) for m in e["G"]["muc"]))
    ast_all = [ev["ast"], ev["ast"]["module_chung"]]
    ck("L4.5 khong import module cam (AST)",
       all(not a["module_cam_da_import"] and not a["goi_doc_may_hoac_thu_muc"] for a in ast_all),
       str([a["module_cam_da_import"] for a in ast_all]))
    ck("L4.6 output khong co duong dan tuyet doi",
       "/Users/" not in md and "/Users/" not in json.dumps(ev, ensure_ascii=False))
    hit = [t for t in kc.TU_BI_CAM if t in md.lower()]
    ck("L4.7 khong tu bi cam", not hit, str(hit))
    ck("L4.8 nhan NON-PARAMETER o dau tai lieu", "NON-PARAMETER" in md[:2000])
    ck("L4.9 muc 1 khai bao hat truoc moi con so",
       md.index("## 1. Hạt dữ liệu") < md.index("## 2. `bureau`"))
    # Chuan hoa khoang trang truoc khi tim chuoi: van ban Markdown ngat dong tu do,
    # nen mot cau co the bi cat giua chung. Tim chuoi tho se bao dong sai - day dung
    # la loi validator da gap o STEP 1.1.
    md_phang = " ".join(md.split())
    ck("L4.10 cau cam join truc tiep co trong bao cao",
       "**Cấm** join trực tiếp `bureau_balance` → `application_train`" in md_phang)
    ck("L4.11 dung 11 figure", len(ev["figures"]) == 11
       and ev["figures"] == sorted(f"{x}.png" for x in FIGURE_INVENTORY), str(len(ev["figures"])))
    figs = sorted(x.name for x in p["figures"].glob("*.png"))
    ck("L4.12 figure tren dia khop evidence", figs == ev["figures"], str(len(figs)))
    ck("L4.13 moi figure duoc bao cao tham chieu", all(x in md for x in figs))
    ck("L4.14 khong dinh nghia cot thoi gian",
       "cột thời gian" not in md or "STEP 1.6" in md)
    ck("L4.15 khong WOE/IV", not __import__("re").search(r"\bWOE\b|\bIV\b", md))
    ck("L4.16 so kieu Viet", kc.so(eb["A"]["so_dong"]) in md)
    ck("L4.17 evidence dung so may", isinstance(eb["A"]["so_dong"], int))
    ck("L4.18 report khop evidence",
       kc.so(K["K8_do_phu"]["K8a_truc_tiep_bureau"]) in md
       and kc.so(K["K8_do_phu"]["K8b_gian_tiep_bureau_balance_qua_bureau"]) in md
       and kc.so(ebb["A"]["so_dong"]) in md)
    ck("L4.19 evidence tach hai bang, khong tron",
       set(ev["bang"].keys()) == {"bureau", "bureau_balance"})
    ck("L4.20 join registry co trong bao cao", "join registry" in md.lower())

    rong = sum(1 for _, ok, _ in ket if not ok)
    for ten, ok, ct in ket:
        print(f"  {'PASS' if ok else 'FAIL'}  {ten}" + (f"   [{ct}]" if ct and not ok else ""))
    print(f"\n{len(ket) - rong}/{len(ket)} PASS")
    return 1 if rong else 0


def main() -> int:
    ap = argparse.ArgumentParser(description="STEP 1.3 - khao sat bureau + bureau_balance")
    ap.add_argument("mode", choices=["build", "validate"])
    ap.add_argument("--out-dir", type=Path, default=None)
    ns = ap.parse_args()
    if ns.mode == "build":
        build(ns.out_dir)
        return 0
    return validate(ns.out_dir)


if __name__ == "__main__":
    raise SystemExit(main())
