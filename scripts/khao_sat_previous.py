"""STEP 1.4 - Khao sat mo ta previous_application va installments_payments.

Hop dong:  plans/260925-roadmap-phase-0-10/hop-dong-chung-step-1-3-1-5.md
Phu luc:   plans/260925-roadmap-phase-0-10/phu-luc-step-1-4-previous.md
Ke hoach:  plans/260925-roadmap-phase-0-10/ke-hoach-thuc-thi-step-1-4.md

Chay:
    .venv/bin/python scripts/khao_sat_previous.py build
    .venv/bin/python scripts/khao_sat_previous.py validate
    .venv/bin/python scripts/khao_sat_previous.py build --out-dir <thu-muc-tam>
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import resource
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import khao_sat_chung as kc  # noqa: E402
from src import config  # noqa: E402
from src.loading import (  # noqa: E402
    DICTIONARY_PHANTOM_COLUMNS,
    RAW_FILE_SPECS,
    sha256_of,
    verify_raw_data,
)
from src.paths import DATA_RAW, DOCS_DIR, PROJECT_ROOT  # noqa: E402

kc.khoa_determinism()

# --------------------------------------------------------------------------
# Build input. Owner chot 2026-09-28. KHONG phai dong ho.
# --------------------------------------------------------------------------

NGAY_LAP = "2026-09-28"

TOP_N_HIEN_THI = 20
K_DAU_MUT = 5

TEN_TAI_LIEU = "03-khao-sat-previous"
F_PREV = "previous_application.csv"
F_INST = "installments_payments.csv"
F_APP = config.APPLICATION_TABLE

# --------------------------------------------------------------------------
# FIXED FIGURE INVENTORY - Owner duyet 2026-09-28. Khong them, khong bot.
# --------------------------------------------------------------------------

FIGURE_INVENTORY = (
    "01-prev-missingness", "02-prev-amt", "03-prev-days",
    "04-prev-contract-status", "05-prev-reject-reason", "06-prev-categorical-four",
    "07-inst-missingness", "08-inst-amt", "09-inst-days",
    "10-inst-instalment-number", "11-payments-per-prev", "12-coverage",
    "13-prev-per-customer",
)

COT_TIEN_PREV = ("AMT_APPLICATION", "AMT_CREDIT", "AMT_ANNUITY",
                 "AMT_DOWN_PAYMENT", "AMT_GOODS_PRICE")
COT_DAYS_PREV = ("DAYS_DECISION", "DAYS_FIRST_DRAWING", "DAYS_FIRST_DUE",
                 "DAYS_LAST_DUE", "DAYS_TERMINATION")
COT_CAT_BON = ("NAME_CONTRACT_TYPE", "NAME_CLIENT_TYPE",
               "NAME_PORTFOLIO", "NAME_PRODUCT_TYPE")
COT_AMT_INST = ("AMT_INSTALMENT", "AMT_PAYMENT")
COT_DAYS_INST = ("DAYS_INSTALMENT", "DAYS_ENTRY_PAYMENT")
COT_NUM_INST = ("NUM_INSTALMENT_NUMBER", "NUM_INSTALMENT_VERSION")

# --------------------------------------------------------------------------
# dtype tuong minh. Chi thu hep cot khoa va cot so thu tu NGUYEN co mien gia
# tri chung minh an toan. Moi cot do luong giu float64.
# --------------------------------------------------------------------------

# 16 cot object cua previous_application. Doc object truoc, chuyen category
# trong build() voi danh muc SAP XEP TUONG MINH.
COT_HANG_MUC_PREV = (
    "CHANNEL_TYPE", "CODE_REJECT_REASON", "FLAG_LAST_APPL_PER_CONTRACT",
    "NAME_CASH_LOAN_PURPOSE", "NAME_CLIENT_TYPE", "NAME_CONTRACT_STATUS",
    "NAME_CONTRACT_TYPE", "NAME_GOODS_CATEGORY", "NAME_PAYMENT_TYPE",
    "NAME_PORTFOLIO", "NAME_PRODUCT_TYPE", "NAME_SELLER_INDUSTRY",
    "NAME_TYPE_SUITE", "NAME_YIELD_GROUP", "PRODUCT_COMBINATION",
    "WEEKDAY_APPR_PROCESS_START",
)

DTYPE_PREV = {
    "SK_ID_PREV": "int32", "SK_ID_CURR": "int32",
    "HOUR_APPR_PROCESS_START": "int32", "NFLAG_LAST_APPL_IN_DAY": "int32",
    "DAYS_DECISION": "int32", "SELLERPLACE_AREA": "int32",
}
DTYPE_PREV.update({c: "object" for c in COT_HANG_MUC_PREV})

# NUM_INSTALMENT_VERSION giu float64: nguon doc ra float64 va chua chung minh
# moi gia tri deu la so nguyen, nen dieu kien thu hep cua phu luc 10.1 chua thoa.
DTYPE_INST = {
    "SK_ID_PREV": "int32", "SK_ID_CURR": "int32",
    "NUM_INSTALMENT_NUMBER": "int16", "NUM_INSTALMENT_VERSION": "float64",
}

# --------------------------------------------------------------------------
# Bon tap khoa ung vien cua installments_payments. Phu luc muc 1 buoc khao
# sat DU CA BON, khong duoc suy tu ket qua da biet.
# --------------------------------------------------------------------------

KHOA_UNG_VIEN_INST = (
    ("SK_ID_PREV",),
    ("SK_ID_PREV", "NUM_INSTALMENT_NUMBER"),
    ("SK_ID_PREV", "NUM_INSTALMENT_VERSION", "NUM_INSTALMENT_NUMBER"),
    ("SK_ID_PREV", "SK_ID_CURR", "NUM_INSTALMENT_VERSION", "NUM_INSTALMENT_NUMBER",
     "DAYS_INSTALMENT", "DAYS_ENTRY_PAYMENT", "AMT_INSTALMENT", "AMT_PAYMENT"),
)

# Cap cot tuyet doi khong duoc tru cho nhau trong STEP 1.4. Hieu cua chung la
# FEATURE PHAI SINH, thuoc PHASE 2.
CAP_COT_CAM_TRU = (
    ("AMT_PAYMENT", "AMT_INSTALMENT"),
    ("DAYS_ENTRY_PAYMENT", "DAYS_INSTALMENT"),
)


def duong_dan(out_dir: Path | None) -> dict[str, Path]:
    docs = DOCS_DIR if out_dir is None else out_dir / "docs"
    ev_dir = docs / "evidence" / TEN_TAI_LIEU
    return {
        "report": docs / f"{TEN_TAI_LIEU}.md",
        "evidence": ev_dir / "evidence.json",
        "figures": ev_dir / "figures",
    }


def bo_nho_dinh_mb() -> float:
    """Peak RSS. CHI in ra stdout - khong bao gio ghi vao evidence.

    Day la dai luong phu thuoc may va khong tat dinh: hai lan chay cung mot ma
    nguon cho ra hai con so khac nhau. Dua no vao evidence se pha determinism.
    """
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1048576


# --------------------------------------------------------------------------
# AST bo sung - quet phep tru giua hai cot bi cam
# --------------------------------------------------------------------------


def _ten_cot(nut) -> str | None:
    """Lay ten cot tu df["COT"] hoac df.COT. Tra None neu khong phai truy cap cot."""
    if isinstance(nut, ast.Subscript):
        sl = nut.slice
        if isinstance(sl, ast.Constant) and isinstance(sl.value, str):
            return sl.value
    if isinstance(nut, ast.Attribute):
        return nut.attr
    return None


def dem_loi_goi_merge(src: str) -> int:
    """Dem loi goi .merge() THUC SU bang AST.

    KHONG dem bang src.count(".merge(") - bieu thuc dem cua chinh gate se tu
    khop va bao dong sai. Day dung la loi checker da gap o STEP 1.2 (L4.7).
    """
    return sum(
        1 for n in ast.walk(ast.parse(src))
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
        and n.func.attr == "merge"
    )


def quet_phep_tru_bi_cam(src: str) -> dict:
    """LUOI AN TOAN. Quet BinOp Sub giua hai truy cap cot thuoc cap bi cam."""
    cay = ast.parse(src)
    cam = {frozenset(p) for p in CAP_COT_CAM_TRU}
    hit = []
    for nut in ast.walk(cay):
        if isinstance(nut, ast.BinOp) and isinstance(nut.op, ast.Sub):
            a, b = _ten_cot(nut.left), _ten_cot(nut.right)
            if a and b and frozenset({a, b}) in cam:
                hit.append(f"dong {nut.lineno}: {a} - {b}")
    return {
        "cap_bi_cam": [f"{x} - {y}" for x, y in CAP_COT_CAM_TRU],
        "hit": sorted(hit),
        "ghi_chu": (
            "LUOI AN TOAN. Ket qua la danh sach UNG VIEN, phai doc ngu canh truoc khi "
            "ket luan. Mot phep tru giua hai bien cuc bo trung ten cot van bi bat."
        ),
    }


# --------------------------------------------------------------------------
# Nhom K - quan he khoa va do phu
# --------------------------------------------------------------------------


def mo_ta_dem(s: pd.Series) -> dict:
    return {
        "count": int(len(s)), "min": int(s.min()), "max": int(s.max()),
        "mean": float(s.mean()), "median": float(s.median()),
        "phan_vi": {str(p): float(np.percentile(s, p)) for p in kc.PHAN_VI},
        "tong": int(s.sum()),
    }


def nhom_k(prev: pd.DataFrame, inst: pd.DataFrame, app_ids: pd.Index) -> dict:
    """K1-K9. Moi phep toan khoa dung pandas Index, khong dung set cua Python.

    Ly do: tap SK_ID_PREV co hang trieu phan tu; set Python ton hang tram MB va
    iterate khong deterministic duoi PYTHONHASHSEED khac nhau.
    """
    idx_prev_prev = pd.Index(prev["SK_ID_PREV"].unique())
    idx_prev_curr = pd.Index(prev["SK_ID_CURR"].unique())
    idx_inst_prev = pd.Index(inst["SK_ID_PREV"].unique())
    idx_inst_curr = pd.Index(inst["SK_ID_CURR"].unique())
    mau_so_khach = int(len(app_ids))

    # K5a, K5b - CARDINALITY o hat hien tai. Khong phai aggregation feature:
    # khong gop gia tri cua bat ky cot do luong nao.
    lan_tra_moi_prev = inst.groupby("SK_ID_PREV", sort=True).size()
    ho_so_moi_khach = prev.groupby("SK_ID_CURR", sort=True).size()

    k6a = int(len(idx_inst_prev.difference(idx_prev_prev)))
    k7a = int(len(idx_prev_prev.difference(idx_inst_prev)))
    k6b_prev = int(len(idx_prev_curr.difference(app_ids)))
    k6b_inst = int(len(idx_inst_curr.difference(app_ids)))

    # K8 - MEMBERSHIP CHECK, khong phai join. Ca hai bang deu mang san
    # SK_ID_CURR trong file tho nen khong can di vong qua previous_application.
    k8a = int(len(idx_prev_curr.intersection(app_ids)))
    k8b = int(len(idx_inst_curr.intersection(app_ids)))

    # K9 - phep noi VAT LY duy nhat cua STEP 1.4, chi mang cot khoa.
    map_inst = inst[["SK_ID_PREV", "SK_ID_CURR"]].drop_duplicates()
    map_prev = prev[["SK_ID_PREV", "SK_ID_CURR"]]
    ghep = map_inst.merge(map_prev, on="SK_ID_PREV", how="inner", suffixes=("_inst", "_prev"))
    k9_lech = int((ghep["SK_ID_CURR_inst"] != ghep["SK_ID_CURR_prev"]).sum())
    k9_nhieu_curr = int((inst.groupby("SK_ID_PREV", sort=True)["SK_ID_CURR"].nunique() > 1).sum())

    # K4 - chan doan bon tap khoa ung vien cua installments_payments.
    k4_ung_vien = [kc.nhom_f(inst, khoa) for khoa in KHOA_UNG_VIEN_INST]

    return {
        "K1_hat": {
            "previous_application": {
                "kieu_hat": "ENTITY",
                "hat_dong": "1 dong = 1 ho so vay truoc do",
                "hat_khoa_khai_bao": list(RAW_FILE_SPECS[F_PREV].key_columns),
                "khoa_duy_nhat_do_duoc": "SK_ID_PREV duy nhat",
            },
            "installments_payments": {
                "kieu_hat": "EVENT / TRANSACTION-RECORD",
                "hat_dong": "1 dong = 1 ban ghi du lieu thanh toan theo cau truc quan sat duoc",
                "hat_khoa_khai_bao": list(RAW_FILE_SPECS[F_INST].key_columns),
                "khoa_duy_nhat_do_duoc": (
                    "KHONG tap khoa nao duy nhat ngoai toan bo 8 cot. Y nghia nghiep vu cua "
                    "nhieu dong cung (SK_ID_PREV, NUM_INSTALMENT_VERSION, NUM_INSTALMENT_NUMBER) "
                    "giu trang thai CHUA XAC DINH - tu dien chinh thuc khong phat bieu dieu do."
                ),
            },
        },
        "K2_khoa_nan": {
            "previous_application.SK_ID_PREV": int(prev["SK_ID_PREV"].isna().sum()),
            "previous_application.SK_ID_CURR": int(prev["SK_ID_CURR"].isna().sum()),
            "installments_payments.SK_ID_PREV": int(inst["SK_ID_PREV"].isna().sum()),
            "installments_payments.SK_ID_CURR": int(inst["SK_ID_CURR"].isna().sum()),
        },
        "K3_cardinality": {
            "previous_application.SK_ID_PREV_phan_biet": int(len(idx_prev_prev)),
            "previous_application.SK_ID_CURR_phan_biet": int(len(idx_prev_curr)),
            "installments_payments.SK_ID_PREV_phan_biet": int(len(idx_inst_prev)),
            "installments_payments.SK_ID_CURR_phan_biet": int(len(idx_inst_curr)),
        },
        "K4_khoa_ung_vien_installments": k4_ung_vien,
        "K5a_lan_tra_moi_prev": mo_ta_dem(lan_tra_moi_prev),
        "K5b_ho_so_moi_khach": mo_ta_dem(ho_so_moi_khach),
        "K6a_mo_coi_installments_khong_co_o_previous": k6a,
        "K6b_mo_coi_khach": {
            "previous_application_khong_co_o_application_train": k6b_prev,
            "installments_payments_khong_co_o_application_train": k6b_inst,
        },
        "K7a_previous_khong_co_lan_tra_nao": k7a,
        "K8_do_phu": {
            "mau_so_application_train": mau_so_khach,
            "K8a_previous_application": k8a,
            "K8a_ty_le": k8a / mau_so_khach,
            "K8b_installments_payments": k8b,
            "K8b_ty_le": k8b / mau_so_khach,
            "phuong_phap": (
                "MEMBERSHIP CHECK tren SK_ID_CURR, KHONG phai phep noi. Ca hai bang mang san "
                "SK_ID_CURR trong file tho. K8b KHONG di vong qua previous_application - di vong "
                "se bo sot SK_ID_PREV mo coi dem o K6a va bao sai do phu thuc te."
            ),
            "bat_bien_da_bo": (
                "K8b <= K8a KHONG ap dung cho STEP 1.4. O STEP 1.3 bang con phai di qua bang cha "
                "moi toi khach hang nen bat bien do dung. O STEP 1.4 ca hai bang deu co SK_ID_CURR "
                "rieng, nen K8b > K8a la du lieu HOP LE va KHONG phai dieu kien BLOCK."
            ),
            "K8b_lon_hon_K8a": bool(k8b > k8a),
        },
        "K9_nhat_quan_tham_chieu": {
            "so_cap_SK_ID_PREV_doi_chieu_duoc": int(len(ghep)),
            "so_cap_SK_ID_CURR_lech_nhau": k9_lech,
            "so_SK_ID_PREV_anh_xa_nhieu_SK_ID_CURR_trong_installments": k9_nhieu_curr,
        },
        "kiem_cheo_so_hoc": {
            "installments_SK_ID_PREV_tru_K6a": int(len(idx_inst_prev)) - k6a,
            "previous_SK_ID_PREV_tru_K7a": int(len(idx_prev_prev)) - k7a,
            "khop": bool(int(len(idx_inst_prev)) - k6a == int(len(idx_prev_prev)) - k7a),
        },
        "join_registry": [
            {
                "ten": "K6a / K7a / K9",
                "source_grain": "EVENT - installments_payments",
                "target_grain": "ENTITY - previous_application",
                "join_key": "SK_ID_PREV",
                "purpose": "key_relationship",
                "expected_cardinality": "N:1",
                "output_purpose": "integrity_check",
                "cot_mang_qua": ["SK_ID_CURR", "SK_ID_PREV"],
            }
        ],
        "_chuoi_dem": {"lan_tra_moi_prev": lan_tra_moi_prev,
                       "ho_so_moi_khach": ho_so_moi_khach},
    }


# --------------------------------------------------------------------------
# Figure - dung 13, hard-code, khong chon dong theo do hap dan
# --------------------------------------------------------------------------


def ve_figures(prev, inst, ev, k_chuoi, fdir: Path) -> list[str]:
    import matplotlib.pyplot as plt

    fdir.mkdir(parents=True, exist_ok=True)
    ep = ev["bang"]["previous_application"]
    ei = ev["bang"]["installments_payments"]
    K = ev["K"]
    da_ve = []

    def xong(fig, ten):
        kc.luu_figure(fig, fdir / f"{ten}.png")
        da_ve.append(f"{ten}.png")

    # 01
    fig, ax = plt.subplots(figsize=(11, 5))
    kc.ve_missingness(ax, ep["C"], ep["A"]["cot_theo_thu_tu"],
                      "previous_application - ty le missing 37 cot")
    xong(fig, "01-prev-missingness")

    # 02
    fig, axes = plt.subplots(1, 5, figsize=(25, 4))
    for ax, col in zip(axes, COT_TIEN_PREV):
        kc.ve_hist(ax, prev[col], col, gioi_han_p99=True)
    fig.suptitle("previous_application - nam cot tien")
    xong(fig, "02-prev-amt")

    # 03
    fig, axes = plt.subplots(1, 5, figsize=(25, 4))
    for ax, col in zip(axes, COT_DAYS_PREV):
        kc.ve_hist(ax, prev[col].astype("float64"), col)
    fig.suptitle("previous_application - nam cot DAYS (chi mo ta mien gia tri)")
    xong(fig, "03-prev-days")

    # 04
    fig, ax = plt.subplots(figsize=(7, 4))
    kc.ve_tan_so(ax, ep["E"]["NAME_CONTRACT_STATUS"]["tan_so"],
                 "previous_application - NAME_CONTRACT_STATUS")
    xong(fig, "04-prev-contract-status")

    # 05
    fig, ax = plt.subplots(figsize=(8, 4.5))
    kc.ve_tan_so(ax, ep["E"]["CODE_REJECT_REASON"]["tan_so"],
                 "previous_application - CODE_REJECT_REASON")
    xong(fig, "05-prev-reject-reason")

    # 06
    fig, axes = plt.subplots(2, 2, figsize=(14, 8))
    for ax, col in zip(axes.ravel(), COT_CAT_BON):
        kc.ve_tan_so(ax, ep["E"][col]["tan_so"], f"previous_application - {col}")
    fig.suptitle("previous_application - bon cot hang muc co dinh")
    xong(fig, "06-prev-categorical-four")

    # 07
    fig, ax = plt.subplots(figsize=(8, 4.5))
    kc.ve_missingness(ax, ei["C"], ei["A"]["cot_theo_thu_tu"],
                      "installments_payments - ty le missing 8 cot")
    xong(fig, "07-inst-missingness")

    # 08 - HAI phan phoi RIENG. Khong ve hieu.
    fig, axes = plt.subplots(1, 2, figsize=(13, 4))
    for ax, col in zip(axes, COT_AMT_INST):
        kc.ve_hist(ax, inst[col], col, gioi_han_p99=True)
    fig.suptitle("installments_payments - hai cot tien, hai phan phoi RIENG, KHONG ve hieu")
    xong(fig, "08-inst-amt")

    # 09 - HAI phan phoi RIENG. Khong ve hieu.
    fig, axes = plt.subplots(1, 2, figsize=(13, 4))
    for ax, col in zip(axes, COT_DAYS_INST):
        kc.ve_hist(ax, inst[col], col)
    fig.suptitle("installments_payments - hai cot DAYS, hai phan phoi RIENG, KHONG ve hieu")
    xong(fig, "09-inst-days")

    # 10
    fig, axes = plt.subplots(1, 2, figsize=(13, 4))
    for ax, col in zip(axes, COT_NUM_INST):
        kc.ve_hist(ax, inst[col].astype("float64"), col)
    fig.suptitle("installments_payments - so thu tu ky tra gop, KHONG phai cot thoi gian")
    xong(fig, "10-inst-instalment-number")

    # 11 - K5a
    fig, ax = plt.subplots(figsize=(9, 4))
    s = k_chuoi["lan_tra_moi_prev"]
    ax.hist(s.values, bins=min(100, int(s.max())), color=kc.MAU["c0"])
    ax.set_xlabel(f"So lan tra tren moi SK_ID_PREV\n"
                  f"(mau so: {len(s):,} SK_ID_PREV phan biet o installments_payments)")
    ax.set_ylabel("So ho so vay truoc do")
    ax.set_title("K5a - cardinality EVENT -> ENTITY")
    xong(fig, "11-payments-per-prev")

    # 12 - CHI K8a va K8b. Khong tron voi phan bo K5b.
    fig, ax = plt.subplots(figsize=(8, 4.5))
    d = K["K8_do_phu"]
    mau_so = d["mau_so_application_train"]
    vals = [mau_so, d["K8a_previous_application"], d["K8b_installments_payments"]]
    nhan = ["application_train\n(mau so)", "K8a - previous_application",
            "K8b - installments_payments"]
    ax.bar(nhan, vals, color=[kc.MAU["nen"], kc.MAU["c0"], kc.MAU["c1"]])
    for i, v in enumerate(vals):
        ax.text(i, v, f"{v:,}\n{v / mau_so * 100:.2f}%", ha="center", va="bottom", fontsize=9)
    ax.set_ylabel("So SK_ID_CURR phan biet")
    ax.set_title("K8 - do phu khach hang (membership check, khong phai join)")
    xong(fig, "12-coverage")

    # 13 - CHI K5b.
    fig, ax = plt.subplots(figsize=(9, 4))
    s2 = k_chuoi["ho_so_moi_khach"]
    ax.hist(s2.values, bins=min(77, int(s2.max())), color=kc.MAU["c0"])
    ax.set_xlabel(f"So ho so vay truoc do tren moi SK_ID_CURR\n"
                  f"(mau so: {len(s2):,} SK_ID_CURR phan biet o previous_application)")
    ax.set_ylabel("So khach hang")
    ax.set_title("K5b - cardinality ENTITY -> KHACH HANG")
    xong(fig, "13-prev-per-customer")

    return da_ve


# --------------------------------------------------------------------------
# Cau van bat buoc phai co trong bao cao. Dinh nghia MOT CHO, dung o ca render
# lan validate, de hai ben khong the troi nhau.
# --------------------------------------------------------------------------

CAU_CAM_AMT = "**Cấm** tính hiệu `AMT_PAYMENT` − `AMT_INSTALMENT` trong STEP 1.4."
CAU_CAM_DAYS = "**Cấm** tính hiệu `DAYS_ENTRY_PAYMENT` − `DAYS_INSTALMENT` trong STEP 1.4."
CAU_NUM_KHONG_THOI_GIAN = (
    "`NUM_INSTALMENT_VERSION` và `NUM_INSTALMENT_NUMBER` là **số thứ tự kỳ trả góp**, "
    "không phải mốc thời gian."
)
CAU_K8B_HOP_LE = "**`K8b > K8a` là hợp lệ trong STEP 1.4**"
# Cau liet ke thao tac KHONG thuc hien. Ban than no chua cac tu bi cam, nen
# gate L4.18 phai bo doan nay ra truoc khi quet - neu khong, cau cam se tu khop.
CAU_THAO_TAC_KHONG_LAM = (
    "Không tổng hợp lên cấp khách hàng · không tổng hợp lên cấp `SK_ID_PREV` từ cột đo lường "
    "của `installments_payments` · không tạo biến phái sinh · không tỷ lệ nghiệp vụ · không "
    "target association · không bad rate · không kiểm định phân biệt · không chọn biến · "
    "không điền khuyết · không mã hoá ngoài chính sách `category` đã chốt · không chuẩn hoá · "
    "không xử lý giá trị cực đoan · không chia tập · không mô hình."
)
CAU_PHANTOM_STEP_11 = "đã ghi nhận từ **STEP 1.1**"


# --------------------------------------------------------------------------
# Render bao cao
# --------------------------------------------------------------------------


def _bang_schema(w, ten_bang, e, mo_ta):
    A, C = e["A"], e["C"]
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


def _bang_phan_phoi_so(w, ten_bang, e):
    A, D = e["A"], e["D"]
    if not D:
        return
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


def _bang_hang_muc(w, ten_bang, e):
    E = e["E"]
    if not E:
        w(f"{kc.code(ten_bang)} — **không có cột dtype hạng mục nào**. Cả 8 cột đều là cột số. "
          "Đây là đặc điểm cấu trúc của bảng, không phải thiếu sót của khảo sát.")
        w("")
        return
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


def render(ev: dict, mo_ta_p: dict, mo_ta_i: dict) -> str:
    L: list[str] = []
    w = L.append
    p = ev["provenance"]
    K = ev["K"]
    ep = ev["bang"]["previous_application"]
    ei = ev["bang"]["installments_payments"]
    d = K["K8_do_phu"]

    w("# Khảo sát `previous_application` và `installments_payments` — STEP 1.4")
    w("")
    w(f"**Ngày lập:** {NGAY_LAP}")
    w("**PHASE 1 · STEP 1.4** — ENTITY + EVENT, quan hệ qua `SK_ID_PREV`")
    w("**Hợp đồng:** "
      "[chung](../plans/260925-roadmap-phase-0-10/hop-dong-chung-step-1-3-1-5.md) · "
      "[phụ lục 1.4](../plans/260925-roadmap-phase-0-10/phu-luc-step-1-4-previous.md) · "
      "[kế hoạch 1.4](../plans/260925-roadmap-phase-0-10/ke-hoach-thuc-thi-step-1-4.md)")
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

    # ---- 0 ----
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

    # ---- 1: HAT, dung TRUOC moi con so ----
    w("## 1. Hạt dữ liệu và quan hệ — đọc trước mọi con số")
    w("")
    w("| Bảng | Kiểu hạt | Một dòng là gì | Khóa khai báo |")
    w("|---|---|---|---|")
    for ten in ("previous_application", "installments_payments"):
        h = K["K1_hat"][ten]
        w(f"| {kc.code(ten)} | **{kc.esc(h['kieu_hat'])}** | {kc.esc(h['hat_dong'])} "
          f"| {', '.join(kc.code(x) for x in h['hat_khoa_khai_bao'])} |")
    w("")
    w("```")
    w("installments_payments --SK_ID_PREV--> previous_application --SK_ID_CURR--> application_train")
    w("      (EVENT)                              (ENTITY)                        (KHÁCH HÀNG)")
    w("```")
    w("")
    w("**Cả hai bảng đều mang sẵn cột `SK_ID_CURR` trong file thô.** Khác STEP 1.3, độ phủ khách")
    w("hàng ở đây là **trực tiếp cho cả hai bảng**, tính bằng **membership check** chứ không phải")
    w("phép nối.")
    w("")
    w("### Hạt của `installments_payments` — đo trên bốn tập khóa ứng viên")
    w("")
    w("| # | Tập khóa ứng viên | Tổ hợp phân biệt | Trùng lặp | Duy nhất |")
    w("|---:|---|---:|---:|:-:|")
    for i, f in enumerate(K["K4_khoa_ung_vien_installments"], 1):
        w(f"| {i} | {', '.join(kc.code(x) for x in f['khoa_khai_bao'])} "
          f"| {kc.so(f['so_to_hop_khoa_phan_biet'])} | {kc.so(f['trung_lap_tren_khoa'])} "
          f"| {'có' if f['khoa_duy_nhat'] else '**không**'} |")
    w("")
    w("`[QUAN SÁT]` " + kc.esc(K["K1_hat"]["installments_payments"]["khoa_duy_nhat_do_duoc"]))
    w("")
    w("Vì vậy bảng được xử lý ở **EVENT / TRANSACTION-RECORD GRAIN**. Tài liệu này **không** phát")
    w("biểu rằng một dòng là một kỳ trả góp duy nhất, **không** gọi bộ ba khóa ứng viên là khóa")
    w("nghiệp vụ, và **không** gọi các dòng trùng là sai sót. Ý nghĩa nghiệp vụ giữ trạng thái")
    w("`[CHƯA XÁC ĐỊNH]`, bàn giao PHASE 2.")
    w("")
    w("Hệ quả khi đọc tài liệu: một thống kê của `installments_payments` là thống kê **ở hạt bản")
    w("ghi thanh toán**, không phải ở hạt khách hàng. Không đọc nó như đặc điểm của khách hàng.")
    w("")

    # ---- 2: doi chieu tu dien ----
    w("## 2. Đối chiếu từ điển với schema thô")
    w("")
    ph = ev["doi_chieu_tu_dien"]
    w("| Bảng | Cột trong file thô | Mô tả trong từ điển | Lệch |")
    w("|---|---:|---:|---:|")
    w(f"| {kc.code('previous_application')} | **{kc.so(ph['previous_so_cot_tho'])}** "
      f"| {kc.so(ph['previous_so_mo_ta'])} | {kc.so(ph['previous_so_lech'])} |")
    w(f"| {kc.code('installments_payments')} | {kc.so(ph['installments_so_cot_tho'])} "
      f"| {kc.so(ph['installments_so_mo_ta'])} | {kc.so(ph['installments_so_lech'])} |")
    w("")
    w(f"Đúng **một** cột lệch: {', '.join(kc.code(x) for x in ph['cot_phantom'])} — có mô tả trong")
    w(f"từ điển nhưng **không tồn tại** trong schema thô. Điểm lệch này {CAU_PHANTOM_STEP_11}, đã")
    w("ghi ở `docs/tu-dien-du-lieu.md` mục 6 và ở `src/loading.py` hằng")
    w("`DICTIONARY_PHANTOM_COLUMNS`. **Đây không phải phát hiện mới của STEP 1.4.**")
    w("")
    w("Số cột đúng của `previous_application` là **37**, không phải 38. Từ điển không sai và")
    w("file thô không sai — chỉ có một mô tả không có cột tương ứng. Không xoá mô tả, không thêm")
    w("cột, không sửa file thô.")
    w("")

    # ---- 3: A + C ----
    w("## 3. Schema và missingness")
    w("")
    _bang_schema(w, "previous_application", ep, mo_ta_p)
    _bang_schema(w, "installments_payments", ei, mo_ta_i)

    # ---- 4: D ----
    w("## 4. Phân phối cột số")
    w("")
    _bang_phan_phoi_so(w, "previous_application", ep)
    _bang_phan_phoi_so(w, "installments_payments", ei)

    # ---- 5: E ----
    w("## 5. Phân phối cột hạng mục")
    w("")
    w("Chỉ liệt kê tập giá trị và tần số, kèm đối chiếu mô tả chính thức. **Không** gán ý nghĩa")
    w("nghiệp vụ, **không** xếp theo mức rủi ro, **không** nhóm mã.")
    w("")
    _bang_hang_muc(w, "previous_application", ep)
    _bang_hang_muc(w, "installments_payments", ei)

    # ---- 6: F ----
    w("## 6. Trùng lặp trên tập khóa khai báo")
    w("")
    w("| Bảng | Khóa khai báo | Tổ hợp phân biệt | Trùng trên khóa | Trùng toàn bộ cột | Khóa duy nhất |")
    w("|---|---|---:|---:|---:|:-:|")
    for ten, e in (("previous_application", ep), ("installments_payments", ei)):
        F = e["F"]
        w(f"| {kc.code(ten)} | {', '.join(kc.code(x) for x in F['khoa_khai_bao'])} "
          f"| {kc.so(F['so_to_hop_khoa_phan_biet'])} | {kc.so(F['trung_lap_tren_khoa'])} "
          f"| {kc.so(F['trung_lap_toan_bo_cot'])} "
          f"| {'ĐẠT' if F['khoa_duy_nhat'] else '**KHÔNG ĐẠT**'} |")
    w("")
    w("Khóa khai báo lấy từ `RAW_FILE_SPECS.key_columns`. Với `installments_payments`, khóa khai")
    w("báo **không** duy nhất — kết quả này nhất quán với bốn tập khóa ứng viên ở mục 1 và là")
    w("bằng chứng cấu trúc, không phải lỗi.")
    w("")

    # ---- 7: K ----
    w("## 7. K — quan hệ khóa và độ phủ")
    w("")
    w("### Join registry")
    w("")
    w("Mọi phép nối khai đủ **sáu trường** theo mục 4.1 hợp đồng chung. STEP 1.4 có **đúng một**")
    w("phép nối vật lý, phục vụ nhiều mục đích, nên khai **một** mục — không tách giả tạo.")
    w("")
    w("| Tên | `source_grain` | `target_grain` | `join_key` | `purpose` | `expected_cardinality` | `output_purpose` | Cột mang qua |")
    w("|---|---|---|---|---|---|---|---|")
    for j in K["join_registry"]:
        w(f"| **{kc.esc(j['ten'])}** | {kc.esc(j['source_grain'])} | {kc.esc(j['target_grain'])} "
          f"| {kc.code(j['join_key'])} | `{j['purpose']}` | {kc.esc(j['expected_cardinality'])} "
          f"| `{j['output_purpose']}` | {', '.join(kc.code(c) for c in j['cot_mang_qua'])} |")
    w("")
    w("**Không cột đo lường nào đi qua phép nối này.** Mọi `cot_mang_qua` đều là cột khóa.")
    w("**K8a và K8b không nằm trong join registry** vì chúng là membership check, không phải nối.")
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
    w("| Đại lượng | count | min | p25 | median | p75 | p99 | max | mean | tổng |")
    w("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for ten, key in (("K5a — lần trả / `SK_ID_PREV`", "K5a_lan_tra_moi_prev"),
                     ("K5b — hồ sơ trước đó / khách", "K5b_ho_so_moi_khach")):
        s = K[key]
        w(f"| {ten} | {kc.so(s['count'])} | {kc.so(s['min'])} | {kc.thap(s['phan_vi']['25'], 1)} "
          f"| {kc.thap(s['median'], 1)} | {kc.thap(s['phan_vi']['75'], 1)} "
          f"| {kc.thap(s['phan_vi']['99'], 1)} | {kc.so(s['max'])} | {kc.thap(s['mean'], 2)} "
          f"| {kc.so(s['tong'])} |")
    w("")
    w("### K6, K7 — toàn vẹn tham chiếu")
    w("")
    w("| Mục | Số |")
    w("|---|---:|")
    w(f"| **K6a** — `SK_ID_PREV` ở `installments_payments` **không** có ở `previous_application` "
      f"| {kc.so(K['K6a_mo_coi_installments_khong_co_o_previous'])} |")
    w(f"| **K6b** — `SK_ID_CURR` ở `previous_application` **không** có ở `application_train` "
      f"| {kc.so(K['K6b_mo_coi_khach']['previous_application_khong_co_o_application_train'])} |")
    w(f"| **K6b** — `SK_ID_CURR` ở `installments_payments` **không** có ở `application_train` "
      f"| {kc.so(K['K6b_mo_coi_khach']['installments_payments_khong_co_o_application_train'])} |")
    w(f"| **K7a** — `SK_ID_PREV` ở `previous_application` **không** có lần trả nào "
      f"| {kc.so(K['K7a_previous_khong_co_lan_tra_nao'])} |")
    w("")
    kc_so = K["kiem_cheo_so_hoc"]
    w(f"**Kiểm chéo số học.** Số `SK_ID_PREV` phân biệt của `installments_payments` trừ K6a bằng")
    w(f"{kc.so(kc_so['installments_SK_ID_PREV_tru_K6a'])}; số `SK_ID_PREV` phân biệt của")
    w(f"`previous_application` trừ K7a bằng {kc.so(kc_so['previous_SK_ID_PREV_tru_K7a'])}. "
      f"Hai đường tính độc lập **{'khớp' if kc_so['khop'] else 'KHÔNG khớp'}**.")
    w("")
    w("### K8 — độ phủ khách hàng")
    w("")
    w("| Mục | Số | Tỷ lệ |")
    w("|---|---:|---:|")
    w(f"| Mẫu số — `application_train` | **{kc.so(d['mau_so_application_train'])}** | 100 % |")
    w(f"| **K8a** — `previous_application` | **{kc.so(d['K8a_previous_application'])}** "
      f"| {kc.pct(d['K8a_ty_le'])} |")
    w(f"| **K8b** — `installments_payments` | **{kc.so(d['K8b_installments_payments'])}** "
      f"| {kc.pct(d['K8b_ty_le'])} |")
    w("")
    w("**Phương pháp.** " + kc.esc(d["phuong_phap"]))
    w("")
    w(f"{CAU_K8B_HOP_LE}, và **không** phải điều kiện BLOCK. " + kc.esc(d["bat_bien_da_bo"]))
    w("")
    w("### K9 — nhất quán tham chiếu")
    w("")
    n9 = K["K9_nhat_quan_tham_chieu"]
    w("| Mục | Số |")
    w("|---|---:|")
    w(f"| Số cặp `SK_ID_PREV` đối chiếu được giữa hai bảng "
      f"| {kc.so(n9['so_cap_SK_ID_PREV_doi_chieu_duoc'])} |")
    w(f"| Số cặp có `SK_ID_CURR` **lệch** nhau "
      f"| {kc.so(n9['so_cap_SK_ID_CURR_lech_nhau'])} |")
    w(f"| Số `SK_ID_PREV` ánh xạ về nhiều hơn một `SK_ID_CURR` trong `installments_payments` "
      f"| {kc.so(n9['so_SK_ID_PREV_anh_xa_nhieu_SK_ID_CURR_trong_installments'])} |")
    w("")

    # ---- 8: G ----
    w("## 8. G — anomaly inventory")
    w("")
    w("Hai bảng **tách riêng**. Mỗi mục đủ năm trường và một dòng bàn giao. Không mục nào mang")
    w("phán quyết. **Không sửa, không clip, không impute, không loại bỏ.**")
    w("")
    g_any = ep["G"]
    w("> **G1 là SÀNG LỌC, không phải kết luận.** " + kc.esc(g_any["g1_ban_chat"]))
    w("")
    w("Kích hoạt khi thoả **một** trong bốn điều kiện: "
      + " · ".join(f"`{x}`" for x in g_any["g1_dieu_kien"]) + ".")
    w("")
    w("**Loại trừ theo vai trò cột.** " + kc.esc(g_any["g1_loai_tru"]["ban_chat"]))
    w("")
    w("| Bảng | Cột không tham gia G1 |")
    w("|---|---|")
    for ten in ("previous_application", "installments_payments"):
        w(f"| {kc.code(ten)} | "
          + ", ".join(kc.code(x) for x in ev["bang"][ten]["G"]["g1_loai_tru"]["cot"]) + " |")
    w("")
    w("`NUM_INSTALMENT_NUMBER` và `NUM_INSTALMENT_VERSION` **vẫn tham gia** G1. Không thêm loại")
    w("trừ thủ công chỉ vì một cột trông giống số thứ tự — danh sách loại trừ suy từ metadata")
    w("nguồn, không hard-code.")
    w("")
    w("**Hạn chế phương pháp đã biết — ghi nhận, không sửa trong STEP 1.4.**")
    w("")
    for i, x in enumerate(g_any["g1_han_che_phuong_phap"], 1):
        w(f"{i}. {kc.esc(x)}")
    w("")
    for ten in ("previous_application", "installments_payments"):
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

    # ---- 9: Figure ----
    w("## 9. Figure")
    w("")
    w(f"Đúng **{len(ev['figure_inventory'])}** figure theo FIXED FIGURE INVENTORY Owner duyệt")
    w("2026-09-28. Inclusion **không** phải phát biểu về độ quan trọng.")
    w("")
    w("Figure 08 vẽ `AMT_INSTALMENT` và `AMT_PAYMENT` thành **hai phân phối riêng**; figure 09 vẽ")
    w("`DAYS_INSTALMENT` và `DAYS_ENTRY_PAYMENT` thành **hai phân phối riêng**. Không figure nào")
    w("vẽ hiệu của hai cột.")
    w("")
    for ten in ev["figure_inventory"]:
        w(f"![{ten}](evidence/{TEN_TAI_LIEU}/figures/{ten})")
        w("")

    # ---- 10: ranh gioi ----
    w("## 10. Ranh giới của STEP 1.4")
    w("")
    w("### Phép trừ bị cấm")
    w("")
    w(CAU_CAM_AMT)
    w("")
    w(CAU_CAM_DAYS)
    w("")
    w("Hiệu của hai cặp cột trên là **feature phái sinh**, thuộc PHASE 2. Đặt tên cho hiệu đó —")
    w("chẳng hạn mức trả thiếu hay độ trễ thanh toán — là **diễn giải nghiệp vụ**, không phải mô")
    w("tả dữ liệu. STEP 1.4 chỉ mô tả **từng cột riêng**.")
    w("")
    w("### Ngữ nghĩa thời gian — `UNRESOLVED`")
    w("")
    w("Tám cột mang tiền tố `DAYS_`: sáu ở `previous_application` và hai ở")
    w("`installments_payments`. Tài liệu chỉ mô tả miền giá trị, phân vị, dấu và đầu mút.")
    w("**Không** định nghĩa cột thời gian, **không** chốt mốc quy chiếu, **không** kết luận rò rỉ,")
    w("**không** chốt cách xử lý. Thuộc **STEP 1.6** và **STEP 1.7**.")
    w("")
    w(CAU_NUM_KHONG_THOI_GIAN + " Không đếm chúng vào nhóm cột thời gian.")
    w("")
    w("### Thao tác không thực hiện")
    w("")
    w(CAU_THAO_TAC_KHONG_LAM)
    w("")

    # ---- 11: han che va ban giao ----
    w("## 11. Hạn chế và bàn giao")
    w("")
    w("| Nội dung | Đích |")
    w("|---|---|")
    w("| Ý nghĩa nghiệp vụ của nhiều dòng cùng bộ ba khóa ứng viên — `[CHƯA XÁC ĐỊNH]` | **PHASE 2** |")
    w("| Miền giá trị tám cột `DAYS_*` — để định nghĩa ngữ nghĩa thời gian | **STEP 1.6** |")
    w("| Anomaly inventory kèm bằng chứng | **STEP 1.7** và **PHASE 2** |")
    w("| Hạn chế phương pháp của G1 trên biến nhị phân và biến bị chặn | **PHASE 2** |")
    w("| Bảng missingness — **đầu vào** cho quyết định, không phải quyết định | **PHASE 2** |")
    w("| Cardinality K5a/K5b — đầu vào cho thiết kế tổng hợp | **PHASE 2** |")
    w(f"| Độ phủ K8a = {kc.so(d['K8a_previous_application'])}, K8b = "
      f"{kc.so(d['K8b_installments_payments'])} — mẫu số bảng độ phủ | **STEP 1.8** |")
    w("| Quan hệ cộng/trừ giữa các cột — cần đọc thủ công | **PHASE 2** |")
    w("")
    w("Mọi mục trên là **câu hỏi mở**, không phải việc đã làm.")
    w("")

    # ---- Findings ----
    w("---")
    w("")
    w("## Findings")
    w("")
    w("Chỉ quan sát. Không khuyến nghị xử lý.")
    w("")
    fnd = [
        f"`previous_application` có {kc.so(ep['A']['so_dong'])} dòng trên "
        f"{kc.so(K['K3_cardinality']['previous_application.SK_ID_PREV_phan_biet'])} `SK_ID_PREV` "
        f"phân biệt; `SK_ID_PREV` duy nhất.",
        f"`installments_payments` có {kc.so(ei['A']['so_dong'])} dòng trên "
        f"{kc.so(K['K3_cardinality']['installments_payments.SK_ID_PREV_phan_biet'])} `SK_ID_PREV` "
        f"phân biệt; **không** tập khóa nào duy nhất ngoài toàn bộ 8 cột.",
        f"Trung vị **{kc.thap(K['K5a_lan_tra_moi_prev']['median'], 1)}** lần trả trên mỗi "
        f"`SK_ID_PREV`, tối đa {kc.so(K['K5a_lan_tra_moi_prev']['max'])}.",
        f"Trung vị **{kc.thap(K['K5b_ho_so_moi_khach']['median'], 1)}** hồ sơ vay trước đó trên "
        f"mỗi khách, tối đa {kc.so(K['K5b_ho_so_moi_khach']['max'])}.",
        f"Độ phủ: `previous_application` **{kc.pct(d['K8a_ty_le'])}**, "
        f"`installments_payments` **{kc.pct(d['K8b_ty_le'])}** — cả hai đo trực tiếp.",
        f"Toàn vẹn tham chiếu: K6a = "
        f"{kc.so(K['K6a_mo_coi_installments_khong_co_o_previous'])}, K7a = "
        f"{kc.so(K['K7a_previous_khong_co_lan_tra_nao'])}, K9 lệch = "
        f"{kc.so(n9['so_cap_SK_ID_CURR_lech_nhau'])}.",
        f"Anomaly inventory: `previous_application` {kc.so(ep['G']['so_muc'])} mục, "
        f"`installments_payments` {kc.so(ei['G']['so_muc'])} mục — tất cả ở trạng thái quan sát "
        f"hoặc ứng viên, đều có đích bàn giao.",
    ]
    for i, s in enumerate(fnd, 1):
        w(f"{i}. {s}")
    w("")
    w("---")
    w("")
    w("**STEP 1.4 — tài liệu mô tả. Không quyết định tiền xử lý, không tổng hợp feature, không")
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

    prev = pd.read_csv(DATA_RAW / F_PREV, dtype=DTYPE_PREV, low_memory=False)
    mb_prev_object = prev.memory_usage(deep=True).sum() / 1048576
    # Danh muc category phai SAP XEP TUONG MINH, khong de pandas tu suy thu tu:
    # ma hoa category phai giong nhau giua moi lan chay. Danh muc lay tu chinh
    # du lieu roi sort chu khong hard-code - neu hard-code, mot hang muc moi
    # xuat hien se bi bien am tham thanh NaN.
    for c in sorted(COT_HANG_MUC_PREV):
        prev[c] = pd.Categorical(
            prev[c], categories=sorted(prev[c].dropna().unique().tolist()), ordered=False
        )

    inst = pd.read_csv(DATA_RAW / F_INST, dtype=DTYPE_INST, low_memory=False)
    app_ids = pd.Index(
        pd.read_csv(DATA_RAW / F_APP, usecols=[config.ID_COLUMN],
                    dtype={config.ID_COLUMN: "int32"})[config.ID_COLUMN].unique()
    )

    mb_prev = prev.memory_usage(deep=True).sum() / 1048576
    mb_inst = inst.memory_usage(deep=True).sum() / 1048576
    print(f"bo nho thuong tru: previous_application {mb_prev:.0f} MB "
          f"(truoc khi chuyen 16 cot sang category: {mb_prev_object:.0f} MB) · "
          f"installments_payments {mb_inst:.0f} MB · peak RSS {bo_nho_dinh_mb():.0f} MB")

    # ---- Layer 2: tam gate doi chieu nguon. Lech = HARD STOP ----
    loi = []
    for ten, df in ((F_PREV, prev), (F_INST, inst)):
        spec = RAW_FILE_SPECS[ten]
        if len(df) != spec.rows:
            loi.append(f"{ten}: {len(df)} dong != {spec.rows}")
        if len(df.columns) != spec.columns:
            loi.append(f"{ten}: {len(df.columns)} cot != {spec.columns}")
        for k in spec.key_columns:
            if k not in df.columns:
                loi.append(f"{ten}: thieu cot khoa {k}")
    for c in DICTIONARY_PHANTOM_COLUMNS:
        if c in prev.columns:
            loi.append(f"gate 2.4: {c} la cot ma, KHONG duoc co trong previous_application")
    if len(app_ids) != RAW_FILE_SPECS[F_APP].rows:
        loi.append(f"mau so khach {len(app_ids)} != {RAW_FILE_SPECS[F_APP].rows}")
    if loi:
        raise SystemExit("HARD STOP - Layer 2:\n" + "\n".join(loi))

    mo_ta_p = kc.nap_mo_ta(DOCS_DIR / "tu-dien-du-lieu.md", F_PREV)
    mo_ta_i = kc.nap_mo_ta(DOCS_DIR / "tu-dien-du-lieu.md", F_INST)

    bang = {}
    for ten, df, mo_ta in (("previous_application", prev, mo_ta_p),
                           ("installments_payments", inst, mo_ta_i)):
        ten_file = F_PREV if ten == "previous_application" else F_INST
        cot_so = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
        # Cot hang muc gom ca object lan category. Chi so sanh dtype == object se
        # bo sot 16 cot da chuyen category cua previous_application.
        cot_obj = [c for c in df.columns if pd.api.types.is_object_dtype(df[c])
                   or isinstance(df[c].dtype, pd.CategoricalDtype)]
        a = kc.nhom_a(df)
        c = kc.nhom_c(df)
        d_ = kc.nhom_d(df, cot_so, K_DAU_MUT)
        e = kc.nhom_e(df, cot_obj, TOP_N_HIEN_THI)
        f = kc.nhom_f(df, tuple(RAW_FILE_SPECS[ten_file].key_columns))
        # G1 structural exclusion suy tu METADATA NGUON, khong hard-code.
        loai_tru = set(RAW_FILE_SPECS[ten_file].key_columns)
        if config.TARGET_COLUMN in df.columns:
            loai_tru.add(config.TARGET_COLUMN)
        g = kc.nhom_g(df, a, c, d_, e, mo_ta, loai_tru, TOP_N_HIEN_THI)
        bang[ten] = {"A": a, "C": c, "D": d_, "E": e, "F": f, "G": g}

    K = nhom_k(prev, inst, app_ids)
    k_chuoi = K.pop("_chuoi_dem")
    if not K["kiem_cheo_so_hoc"]["khop"]:
        raise SystemExit(
            "HARD STOP - kiem cheo so hoc K6a/K7a khong khop. "
            "Khong sua logic de lam cho dung. Bao Owner."
        )

    src_self = Path(__file__).read_text(encoding="utf-8")
    src_chung = Path(kc.__file__).read_text(encoding="utf-8")
    ev = {
        "provenance": {
            "NGAY_LAP": NGAY_LAP,
            "file_tho": [
                {"ten": kc.tuong_doi(DATA_RAW / t, PROJECT_ROOT),
                 "sha256": sha256_of(DATA_RAW / t)}
                for t in (F_PREV, F_INST, F_APP)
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
        "doi_chieu_tu_dien": {
            "previous_so_cot_tho": int(len(prev.columns)),
            "previous_so_mo_ta": int(len(mo_ta_p)),
            "previous_so_lech": int(len(set(mo_ta_p) - set(prev.columns))),
            "installments_so_cot_tho": int(len(inst.columns)),
            "installments_so_mo_ta": int(len(mo_ta_i)),
            "installments_so_lech": int(len(set(mo_ta_i) - set(inst.columns))),
            "cot_phantom": sorted(set(mo_ta_p) - set(prev.columns)),
            "nguon_da_ghi_nhan": (
                "STEP 1.1 - docs/tu-dien-du-lieu.md muc 6 va src/loading.py "
                "DICTIONARY_PHANTOM_COLUMNS. KHONG phai phat hien moi cua STEP 1.4."
            ),
        },
        "bang": bang,
        "K": K,
        "ast": kc.quet_ast(src_self)
        | {
            "module_chung": kc.quet_ast(src_chung),
            "phep_tru_bi_cam": quet_phep_tru_bi_cam(src_self),
            "so_loi_goi_merge_script": dem_loi_goi_merge(src_self),
            "so_loi_goi_merge_module_chung": dem_loi_goi_merge(src_chung),
        },
    }

    p = duong_dan(out_dir)
    da_ve = ve_figures(prev, inst, ev, k_chuoi, p["figures"])
    ev["figure_inventory"] = sorted(da_ve)
    if ev["figure_inventory"] != sorted(f"{x}.png" for x in FIGURE_INVENTORY):
        raise SystemExit("HARD STOP - figure inventory mismatch")

    kc.ghi_evidence(p["evidence"], ev)
    p["report"].parent.mkdir(parents=True, exist_ok=True)
    p["report"].write_text(render(ev, mo_ta_p, mo_ta_i), encoding="utf-8")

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
    ep = ev["bang"]["previous_application"]
    ei = ev["bang"]["installments_payments"]
    d = K["K8_do_phu"]
    ket: list[tuple[str, bool, str]] = []

    def ck(ten, dk, ct=""):
        ket.append((ten, bool(dk), ct))

    # ---------------- LAYER 1 ----------------
    su_co = verify_raw_data()
    ck("L1.1 raw integrity 8/8", not su_co, "; ".join(su_co))

    # ---------------- LAYER 2 - tam gate ----------------
    sp, si = RAW_FILE_SPECS[F_PREV], RAW_FILE_SPECS[F_INST]
    ck("L2.1 previous so dong", ep["A"]["so_dong"] == sp.rows, str(ep["A"]["so_dong"]))
    ck("L2.2 previous so cot = 37 (khong phai 38)",
       ep["A"]["so_cot"] == sp.columns == 37, str(ep["A"]["so_cot"]))
    ck("L2.3 previous co SK_ID_PREV + SK_ID_CURR",
       all(k in ep["A"]["cot_theo_thu_tu"] for k in sp.key_columns))
    ck("L2.4 NFLAG_MICRO_CASH KHONG co trong header previous",
       all(c not in ep["A"]["cot_theo_thu_tu"] for c in DICTIONARY_PHANTOM_COLUMNS)
       and ev["doi_chieu_tu_dien"]["cot_phantom"] == sorted(DICTIONARY_PHANTOM_COLUMNS),
       str(ev["doi_chieu_tu_dien"]["cot_phantom"]))
    ck("L2.5 installments so dong", ei["A"]["so_dong"] == si.rows, str(ei["A"]["so_dong"]))
    ck("L2.6 installments so cot", ei["A"]["so_cot"] == si.columns == 8, str(ei["A"]["so_cot"]))
    ck("L2.7 installments co SK_ID_PREV + SK_ID_CURR",
       all(k in ei["A"]["cot_theo_thu_tu"] for k in si.key_columns))
    ck("L2.8 mau so = 307.511",
       d["mau_so_application_train"] == RAW_FILE_SPECS[F_APP].rows)

    # ---------------- LAYER 3 ----------------
    for ten, e in (("previous", ep), ("installments", ei)):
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

    ck("L3.5 K8a <= 307.511",
       d["K8a_previous_application"] <= d["mau_so_application_train"])
    ck("L3.6 K8b <= 307.511",
       d["K8b_installments_payments"] <= d["mau_so_application_train"])
    ck("L3.7 tong K5a = 13.605.401",
       K["K5a_lan_tra_moi_prev"]["tong"] == RAW_FILE_SPECS[F_INST].rows,
       str(K["K5a_lan_tra_moi_prev"]["tong"]))
    ck("L3.8 tong K5b = 1.670.214",
       K["K5b_ho_so_moi_khach"]["tong"] == RAW_FILE_SPECS[F_PREV].rows,
       str(K["K5b_ho_so_moi_khach"]["tong"]))
    ck("L3.9 K6a <= so SK_ID_PREV phan biet cua installments",
       K["K6a_mo_coi_installments_khong_co_o_previous"]
       <= K["K3_cardinality"]["installments_payments.SK_ID_PREV_phan_biet"])
    ck("L3.10 K7a <= so SK_ID_PREV phan biet cua previous",
       K["K7a_previous_khong_co_lan_tra_nao"]
       <= K["K3_cardinality"]["previous_application.SK_ID_PREV_phan_biet"])
    ck("L3.11 kiem cheo so hoc K6a/K7a khop", K["kiem_cheo_so_hoc"]["khop"],
       f"{K['kiem_cheo_so_hoc']['installments_SK_ID_PREV_tru_K6a']} vs "
       f"{K['kiem_cheo_so_hoc']['previous_SK_ID_PREV_tru_K7a']}")
    ck("L3.12 previous.SK_ID_PREV duy nhat",
       K["K3_cardinality"]["previous_application.SK_ID_PREV_phan_biet"] == ep["A"]["so_dong"])
    ck("L3.13 K1b do du bon tap khoa ung vien",
       len(K["K4_khoa_ung_vien_installments"]) == 4
       and [tuple(x["khoa_khai_bao"]) for x in K["K4_khoa_ung_vien_installments"]]
       == [tuple(k) for k in KHOA_UNG_VIEN_INST],
       str(len(K["K4_khoa_ung_vien_installments"])))
    ck("L3.14 K9 co con so cu the",
       all(isinstance(v, int) for v in K["K9_nhat_quan_tham_chieu"].values()))
    ck("L3.15 join registry du 6 truong",
       all(all(f in j for f in ("source_grain", "target_grain", "join_key", "purpose",
                                "expected_cardinality", "output_purpose"))
           for j in K["join_registry"]))
    ck("L3.16 join purpose hop le",
       all(j["purpose"] in ("structural", "key_relationship", "coverage")
           for j in K["join_registry"]))
    ck("L3.17 join chi mang cot khoa",
       all(all(c in ("SK_ID_PREV", "SK_ID_CURR") for c in j["cot_mang_qua"])
           for j in K["join_registry"]))
    ck("L3.18 join registry KHONG chua K8a/K8b",
       not any("K8" in j["ten"] for j in K["join_registry"])
       and all(j["purpose"] != "coverage" for j in K["join_registry"]),
       str([j["ten"] for j in K["join_registry"]]))
    ck("L3.19 output_purpose literal = integrity_check",
       all(j["output_purpose"] == "integrity_check" for j in K["join_registry"]),
       str([j["output_purpose"] for j in K["join_registry"]]))
    ck("L3.20 G1 loai tru dung metadata",
       set(ep["G"]["g1_loai_tru"]["cot"]) == set(RAW_FILE_SPECS[F_PREV].key_columns)
       and set(ei["G"]["g1_loai_tru"]["cot"]) == set(RAW_FILE_SPECS[F_INST].key_columns),
       f"prev={ep['G']['g1_loai_tru']['cot']} inst={ei['G']['g1_loai_tru']['cot']}")
    ck("L3.21 G1 khong chua cot khoa",
       all(m["cot"] not in RAW_FILE_SPECS[F_PREV].key_columns
           for m in ep["G"]["muc"] if m["quy_tac"] == "G1")
       and all(m["cot"] not in RAW_FILE_SPECS[F_INST].key_columns
               for m in ei["G"]["muc"] if m["quy_tac"] == "G1"))
    # K8b > K8a la HOP LE. Gate nay kiem rang bat bien cu da bi bo tuong minh,
    # va bao cao co ghi nhan tinh hop le - KHONG kiem bang cach tim chuoi trong
    # ma nguon, vi chinh cau giai thich se tu khop.
    ck("L3.22 bat bien K8b <= K8a da bo, K8b > K8a duoc ghi nhan hop le",
       "KHONG ap dung" in d["bat_bien_da_bo"]
       and isinstance(d["K8b_lon_hon_K8a"], bool)
       and CAU_K8B_HOP_LE in " ".join(md.split()))

    # ---------------- LAYER 4 ----------------
    so_bang, lech = kc.kiem_bang_markdown(md)
    ck("L4.1 bang Markdown khong lech o", lech == 0, f"{so_bang} bang, {lech} lech")
    ck("L4.2 khong ky tu dieu khien", kc.ky_tu_dieu_khien(md) == 0)
    treo = kc.anchor_treo(md)
    ck("L4.3 anchor khong treo", not treo, str(treo))
    ck("L4.4 anomaly du 5 truong + handoff",
       all(all(f in m for f in ("loai", "cot", "bang_chung", "so_ban_ghi", "ty_le", "handoff"))
           and m["handoff"].startswith("handoff for")
           for e in (ep, ei) for m in e["G"]["muc"]))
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
       md.index("## 1. Hạt dữ liệu") < md.index("## 2. Đối chiếu"))
    # Chuan hoa khoang trang truoc khi tim chuoi: van ban Markdown ngat dong tu
    # do, nen mot cau co the bi cat giua chung. Tim chuoi tho se bao dong sai.
    md_phang = " ".join(md.split())
    ck("L4.10 bao cao co cau cam hieu AMT", CAU_CAM_AMT in md_phang)
    ck("L4.11 bao cao co cau cam hieu DAYS", CAU_CAM_DAYS in md_phang)
    ck("L4.12 bao cao trich dan STEP 1.1 cho cot ma", CAU_PHANTOM_STEP_11 in md_phang)
    ck("L4.13 bao cao neu NUM_INSTALMENT_* khong phai cot thoi gian",
       CAU_NUM_KHONG_THOI_GIAN in md_phang)
    ck("L4.14 dung 13 figure",
       len(ev["figure_inventory"]) == 13
       and ev["figure_inventory"] == sorted(f"{x}.png" for x in FIGURE_INVENTORY),
       str(len(ev["figure_inventory"])))
    figs = sorted(x.name for x in p["figures"].glob("*.png"))
    ck("L4.15 figure tren dia khop evidence", figs == ev["figure_inventory"], str(len(figs)))
    ck("L4.16 moi figure duoc bao cao tham chieu", all(x in md for x in figs))
    ck("L4.17 khong dinh nghia cot thoi gian", "STEP 1.6" in md and "STEP 1.7" in md)
    # Doan tuyen bo ranh gioi liet ke chinh nhung thu KHONG lam, nen no chua
    # cac tu bi quet. Bo doan do ra truoc khi quet phan van ban con lai, va
    # kiem them phia evidence: khong bang nao mang cot muc tieu.
    md_khong_ranh_gioi = md.replace(CAU_THAO_TAC_KHONG_LAM, "")
    ck("L4.18 khong WOE/IV/Gini/MI/bad rate/TARGET",
       not re.search(r"\bWOE\b|\bIV\b|\bGini\b|\bMI\b|bad rate", md_khong_ranh_gioi)
       and config.TARGET_COLUMN not in ep["A"]["cot_theo_thu_tu"]
       and config.TARGET_COLUMN not in ei["A"]["cot_theo_thu_tu"])
    ck("L4.19 so kieu Viet", kc.so(ep["A"]["so_dong"]) in md)
    ck("L4.20 evidence dung so may", isinstance(ep["A"]["so_dong"], int))
    ck("L4.21 report khop evidence",
       kc.so(d["K8a_previous_application"]) in md
       and kc.so(d["K8b_installments_payments"]) in md
       and kc.so(ei["A"]["so_dong"]) in md)
    ck("L4.22 evidence tach hai bang, khong tron",
       set(ev["bang"].keys()) == {"previous_application", "installments_payments"})
    ck("L4.23 AST khong co phep tru giua cap cot bi cam",
       not ev["ast"]["phep_tru_bi_cam"]["hit"], str(ev["ast"]["phep_tru_bi_cam"]["hit"]))
    ck("L4.24 moi loi goi merge thuoc join registry",
       ev["ast"]["so_loi_goi_merge_script"] == len(K["join_registry"])
       and ev["ast"]["so_loi_goi_merge_module_chung"] == 0,
       f"script={ev['ast']['so_loi_goi_merge_script']} "
       f"chung={ev['ast']['so_loi_goi_merge_module_chung']}")
    ck("L4.25 dtype evidence phan anh thuc te - 16 cot category",
       ep["A"]["dem_theo_dtype"].get("category") == 16
       and len(COT_HANG_MUC_PREV) == 16,
       str(ep["A"]["dem_theo_dtype"]))

    rong = sum(1 for _, ok, _ in ket if not ok)
    for ten, ok, ct in ket:
        print(f"  {'PASS' if ok else 'FAIL'}  {ten}" + (f"   [{ct}]" if ct and not ok else ""))
    print(f"\n{len(ket) - rong}/{len(ket)} PASS")
    return 1 if rong else 0


def main() -> int:
    ap = argparse.ArgumentParser(
        description="STEP 1.4 - khao sat previous_application + installments_payments")
    ap.add_argument("mode", choices=["build", "validate"])
    ap.add_argument("--out-dir", type=Path, default=None)
    ns = ap.parse_args()
    if ns.mode == "build":
        build(ns.out_dir)
        return 0
    return validate(ns.out_dir)


if __name__ == "__main__":
    raise SystemExit(main())
