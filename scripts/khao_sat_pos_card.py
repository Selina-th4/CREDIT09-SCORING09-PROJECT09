"""STEP 1.5 - Khao sat mo ta POS_CASH_balance va credit_card_balance.

Hop dong:  plans/260925-roadmap-phase-0-10/hop-dong-chung-step-1-3-1-5.md
Phu luc:   plans/260925-roadmap-phase-0-10/phu-luc-step-1-5-pos-card.md
Ke hoach:  plans/260925-roadmap-phase-0-10/ke-hoach-thuc-thi-step-1-5.md

Chay:
    .venv/bin/python scripts/khao_sat_pos_card.py build
    .venv/bin/python scripts/khao_sat_pos_card.py validate
    .venv/bin/python scripts/khao_sat_pos_card.py build --out-dir <thu-muc-tam>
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
from src.loading import RAW_FILE_SPECS, sha256_of, verify_raw_data  # noqa: E402
from src.paths import DATA_RAW, DOCS_DIR, PROJECT_ROOT  # noqa: E402

kc.khoa_determinism()

# --------------------------------------------------------------------------
# Build input. Owner chot 2026-09-28. KHONG phai dong ho.
# --------------------------------------------------------------------------

NGAY_LAP = "2026-09-28"

TOP_N_HIEN_THI = 20
K_DAU_MUT = 5

TEN_TAI_LIEU = "04-khao-sat-pos-card"
F_POS = "POS_CASH_balance.csv"
F_CARD = "credit_card_balance.csv"
F_APP = config.APPLICATION_TABLE

# --------------------------------------------------------------------------
# FIXED FIGURE INVENTORY - Owner duyet 2026-09-28. Khong them, khong bot.
# KHONG co figure 14.
# --------------------------------------------------------------------------

FIGURE_INVENTORY = (
    "01-pos-missingness", "02-card-missingness", "03-months-balance-both",
    "04-pos-instalment-counts", "05-pos-dpd", "06-card-balance-limit",
    "07-card-drawings-amt", "08-card-drawings-cnt", "09-card-dpd",
    "10-contract-status-both", "11-months-per-prev-both", "12-coverage",
    "13-key-overlap",
)

# --------------------------------------------------------------------------
# Cot chung: 6 TONG CONG = 4 ngoai khoa + 2 khoa.
# CAM viet "4 cot chung" ma khong noi ro la 4 cot NGOAI KHOA.
# --------------------------------------------------------------------------

COT_CHUNG_NGOAI_KHOA = ("MONTHS_BALANCE", "NAME_CONTRACT_STATUS", "SK_DPD", "SK_DPD_DEF")
COT_CHUNG_KHOA = ("SK_ID_PREV", "SK_ID_CURR")

COT_POS_CNT = ("CNT_INSTALMENT", "CNT_INSTALMENT_FUTURE")
COT_DPD = ("SK_DPD", "SK_DPD_DEF")
COT_CARD_SO_DU = ("AMT_BALANCE", "AMT_CREDIT_LIMIT_ACTUAL",
                  "AMT_TOTAL_RECEIVABLE", "AMT_PAYMENT_TOTAL_CURRENT")
COT_CARD_RUT_AMT = ("AMT_DRAWINGS_CURRENT", "AMT_DRAWINGS_ATM_CURRENT",
                    "AMT_DRAWINGS_POS_CURRENT", "AMT_DRAWINGS_OTHER_CURRENT")
COT_CARD_RUT_CNT = ("CNT_DRAWINGS_CURRENT", "CNT_DRAWINGS_ATM_CURRENT",
                    "CNT_DRAWINGS_POS_CURRENT", "CNT_DRAWINGS_OTHER_CURRENT")

# Cot tien cua CARD - dung cho muc gia tri am, TACH RIENG khoi G1.
# AMT_RECIVABLE giu nguyen cach viet thieu chu E cua nguon. KHONG sua.
COT_TIEN_CARD = (
    "AMT_BALANCE", "AMT_CREDIT_LIMIT_ACTUAL", "AMT_DRAWINGS_ATM_CURRENT",
    "AMT_DRAWINGS_CURRENT", "AMT_DRAWINGS_OTHER_CURRENT", "AMT_DRAWINGS_POS_CURRENT",
    "AMT_INST_MIN_REGULARITY", "AMT_PAYMENT_CURRENT", "AMT_PAYMENT_TOTAL_CURRENT",
    "AMT_RECEIVABLE_PRINCIPAL", "AMT_RECIVABLE", "AMT_TOTAL_RECEIVABLE",
)

COT_HANG_MUC = ("NAME_CONTRACT_STATUS",)

# --------------------------------------------------------------------------
# dtype thu hep THAN TRONG. Doc dtype mac dinh truoc, ep sau, de kiem duoc
# TRUOC va SAU. Cot co NaN KHONG duoc ep sang kieu nguyen.
# --------------------------------------------------------------------------

THU_HEP_POS = {
    "SK_ID_PREV": "int32", "SK_ID_CURR": "int32", "MONTHS_BALANCE": "int8",
    "SK_DPD": "int16", "SK_DPD_DEF": "int16",
}
THU_HEP_CARD = {
    "SK_ID_PREV": "int32", "SK_ID_CURR": "int32", "MONTHS_BALANCE": "int8",
    "SK_DPD": "int16", "SK_DPD_DEF": "int16",
    "CNT_DRAWINGS_CURRENT": "int16", "AMT_CREDIT_LIMIT_ACTUAL": "int32",
}

# Nam tap khoa ung vien - do DU CA NAM cho MOI bang, khong suy tu ket qua da biet.
KHOA_UNG_VIEN = (
    ("SK_ID_PREV",),
    ("SK_ID_CURR", "SK_ID_PREV"),
    ("SK_ID_PREV", "MONTHS_BALANCE"),
    ("SK_ID_PREV", "SK_ID_CURR", "MONTHS_BALANCE"),
    None,  # None = toan bo cot cua bang do
)

KHOA_PANEL = ("SK_ID_PREV", "MONTHS_BALANCE")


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

    Dai luong phu thuoc may, dao dong giua cac lan chay cung mot ma nguon, nen
    KHONG tat dinh. Dua vao evidence se pha determinism. Cung KHONG phai tieu
    chi nghiem thu.
    """
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1048576


# --------------------------------------------------------------------------
# DT1-DT5: nam kiem CHONG CAST MU. Loi = HARD STOP.
# --------------------------------------------------------------------------


def ep_dtype_co_kiem(df: pd.DataFrame, thu_hep: dict[str, str],
                     cot_hang_muc: tuple[str, ...], ten_bang: str) -> dict:
    """Ep dtype va kiem DT1-DT5. Tra ve ket qua de ghi vao evidence."""
    so_dong_truoc = int(len(df))
    khoa_truoc = int(df.drop_duplicates(subset=list(KHOA_PANEL)).shape[0])

    dt1_vi_pham, dt2_vi_pham, dt3_vi_pham = [], [], []
    for col in sorted(thu_hep):
        kieu = thu_hep[col]
        s = df[col]
        # DT1 - nullability: cot co NaN KHONG duoc ep sang kieu nguyen.
        n_nan = int(s.isna().sum())
        if kieu.startswith("int") and n_nan:
            dt1_vi_pham.append(f"{col}: {n_nan} NaN, khong duoc ep sang {kieu}")
            continue
        # DT3 - tuong thich mien gia tri.
        if kieu.startswith("int"):
            info = np.iinfo(kieu)
            lo, hi = s.min(), s.max()
            if lo < info.min or hi > info.max:
                dt3_vi_pham.append(f"{col}: [{lo}, {hi}] tran mien {kieu}")
                continue
        # DT2 - bao toan gia tri, so sanh TOAN BO du lieu, khong lay mau.
        moi = s.astype(kieu)
        if not bool((moi == s).all()):
            dt2_vi_pham.append(col)
            continue
        df[col] = moi

    # Category: danh muc lay tu chinh du lieu roi SAP XEP TUONG MINH.
    dt5_hang_muc = []
    for col in sorted(cot_hang_muc):
        goc = sorted(df[col].dropna().unique().tolist())
        df[col] = pd.Categorical(df[col], categories=goc, ordered=False)
        sau = sorted(df[col].dropna().unique().tolist())
        if sau != goc:
            dt5_hang_muc.append(col)

    so_dong_sau = int(len(df))
    khoa_sau = int(df.drop_duplicates(subset=list(KHOA_PANEL)).shape[0])
    return {
        "bang": ten_bang,
        "DT1_nullability": {"vi_pham": dt1_vi_pham, "dat": not dt1_vi_pham},
        "DT2_bao_toan_gia_tri": {"vi_pham": dt2_vi_pham, "dat": not dt2_vi_pham},
        "DT3_tuong_thich_mien": {"vi_pham": dt3_vi_pham, "dat": not dt3_vi_pham},
        "DT4_so_dong": {"truoc": so_dong_truoc, "sau": so_dong_sau,
                        "dat": so_dong_truoc == so_dong_sau},
        "DT5_toan_ven_khoa": {
            "to_hop_khoa_panel_truoc": khoa_truoc,
            "to_hop_khoa_panel_sau": khoa_sau,
            "hang_muc_lech": dt5_hang_muc,
            "dat": khoa_truoc == khoa_sau and not dt5_hang_muc,
        },
    }


def dt_tat_ca_dat(kq: dict) -> bool:
    return all(kq[k]["dat"] for k in sorted(kq) if k.startswith("DT"))


# --------------------------------------------------------------------------
# AST bo sung - dem loi goi merge THUC SU, va quet fillna(0)
# --------------------------------------------------------------------------


def dem_loi_goi_merge(src: str) -> int:
    """Dem loi goi .merge() THUC SU bang AST.

    KHONG dem bang src.count(".merge(") - bieu thuc dem cua chinh gate se tu
    khop va bao dong sai. Day dung la loi checker da gap o STEP 1.2 va 1.4.
    """
    return sum(
        1 for n in ast.walk(ast.parse(src))
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
        and n.func.attr == "merge"
    )


def _lien_quan_nan_hoac_0(nut: ast.Call) -> bool:
    """Doi so co nhac toi NaN hoac hang so 0 khong."""
    for a in list(nut.args) + [k.value for k in nut.keywords]:
        if isinstance(a, ast.Constant) and isinstance(a.value, (int, float)) \
                and not isinstance(a.value, bool) and a.value == 0:
            return True
        ten = a.attr if isinstance(a, ast.Attribute) else (a.id if isinstance(a, ast.Name) else "")
        if "nan" in ten.lower() or ten == "NA":
            return True
    return False


def quet_thay_nan_bang_0(src: str) -> dict:
    """LUOI AN TOAN. Quet loi goi co the bien NaN thanh 0.

    .fillna( luon tinh la ung vien. .replace( CHI tinh khi doi so nhac toi NaN
    hoac hang so 0 - neu khong, phep goi .replace( tren mot chuoi van ban se bi
    bat nham, dung loi checker da gap nhieu lan trong du an nay.
    """
    hit = []
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute):
            if n.func.attr == "fillna":
                hit.append(f"dong {n.lineno}: .fillna(")
            elif n.func.attr == "replace" and _lien_quan_nan_hoac_0(n):
                hit.append(f"dong {n.lineno}: .replace( co doi so lien quan NaN hoac 0")
    return {
        "loi_goi_quet": ["fillna", "replace co doi so lien quan NaN hoac 0"],
        "hit": sorted(hit),
        "ghi_chu": (
            "LUOI AN TOAN. Ket qua la danh sach UNG VIEN, phai doc ngu canh truoc khi "
            "ket luan. STEP 1.5 KHONG duoc thay NaN bang 0 duoi bat ky hinh thuc nao."
        ),
    }


# --------------------------------------------------------------------------
# Chan doan lien tuc chuoi thang - CHAN DOAN CAU TRUC, KHONG phai feature
# --------------------------------------------------------------------------


def chan_doan_lien_tuc(df: pd.DataFrame, ten_bang: str) -> dict:
    """So sanh so thang phan biet voi be rong chuoi tren moi SK_ID_PREV.

    Day la CHAN DOAN CAU TRUC. KHONG phai feature, KHONG phai feature cap khach
    hang, KHONG sinh cot dau ra, KHONG dung cho model, KHONG dien giai nghiep vu,
    KHONG ket luan ngu nghia thoi gian, KHONG ket luan ro ri.
    """
    g = df.groupby("SK_ID_PREV", sort=True)["MONTHS_BALANCE"]
    dem = g.size()
    nuni = g.nunique()
    be_rong = g.max().astype("int64") - g.min().astype("int64") + 1
    return {
        "bang": ten_bang,
        "so_SK_ID_PREV": int(len(dem)),
        "so_co_thang_trung": int((dem != nuni).sum()),
        "so_co_lo_hong": int((nuni != be_rong).sum()),
        "ty_le_co_lo_hong": float((nuni != be_rong).mean()),
        "purpose": "structural",
        "output_purpose": "integrity_check",
        "ban_chat": (
            "CHAN DOAN CAU TRUC. KHONG phai feature, khong phai feature cap khach hang, "
            "khong sinh cot dau ra, khong dung cho model, khong dien giai nghiep vu, "
            "khong ket luan ngu nghia thoi gian, khong ket luan ro ri. Nguyen nhan cua "
            "cac chuoi co lo hong KHONG duoc tu giai thich - ban giao PHASE 2."
        ),
    }


def mien_thang(df: pd.DataFrame, ten_bang: str) -> dict:
    """Mien gia tri THO cua MONTHS_BALANCE. KHONG dien giai thoi gian."""
    s = df["MONTHS_BALANCE"]
    gt = sorted(int(x) for x in s.unique())
    return {
        "bang": ten_bang,
        "so_gia_tri_phan_biet": int(len(gt)),
        "min": int(min(gt)),
        "max": int(max(gt)),
        "lien_tuc": bool(gt == list(range(min(gt), max(gt) + 1))),
        "ghi_chu": (
            "Chi mo ta mien gia tri THO. KHONG dinh nghia cot thoi gian, khong chot moc "
            "quy chieu, khong chot chieu dem, khong ket luan ro ri. Thuoc STEP 1.6."
        ),
    }


# --------------------------------------------------------------------------
# Bang chung missing E1, E2, E3
# --------------------------------------------------------------------------


def khoi_missing(df: pd.DataFrame) -> dict:
    """Ma tran giao nhau tung cap cot co NaN - chung minh tinh dong khoi."""
    nulls = df.isna()
    cot_nan = sorted(c for c in df.columns if bool(nulls[c].any()))
    giao = {}
    for i, a in enumerate(cot_nan):
        for b in cot_nan[i + 1:]:
            giao[f"{a} & {b}"] = int((nulls[a] & nulls[b]).sum())
    return {
        "cot_co_nan": cot_nan,
        "so_nan_moi_cot": {c: int(nulls[c].sum()) for c in cot_nan},
        "giao_nhau_tung_cap": giao,
    }


def bang_chung_e1(card: pd.DataFrame) -> dict:
    """E1 - trong cac dong co AMT_DRAWINGS_ATM_CURRENT la NaN thi cot tong bang gi."""
    m = card["AMT_DRAWINGS_ATM_CURRENT"].isna()
    trong = card.loc[m, "AMT_DRAWINGS_CURRENT"]
    ngoai = card.loc[~m, "AMT_DRAWINGS_CURRENT"]
    return {
        "so_dong_ATM_NaN": int(m.sum()),
        "AMT_DRAWINGS_CURRENT_trong_do": {
            "nan": int(trong.isna().sum()),
            "bang_0": int((trong == 0).sum()),
            "khac_0": int((trong.notna() & (trong != 0)).sum()),
        },
        "doi_chung_ATM_khong_NaN": {
            "bang_0": int((ngoai == 0).sum()),
            "khac_0": int((ngoai.notna() & (ngoai != 0)).sum()),
        },
    }


def bang_chung_e2(df: pd.DataFrame, cot: tuple[str, ...]) -> dict:
    """E2 - ty le NaN theo MONTHS_BALANCE. BANG SO LIEU, khong tao figure."""
    out = {}
    for c in sorted(cot):
        r = df.groupby("MONTHS_BALANCE", sort=True)[c].apply(lambda x: float(x.isna().mean()))
        out[c] = {str(int(k)): float(v) for k, v in r.items()}
    return out


def bang_chung_e3(card: pd.DataFrame) -> dict:
    """E3 - phan bo NAME_CONTRACT_STATUS cua cac dong thuoc khoi missing."""
    m = card["AMT_DRAWINGS_ATM_CURRENT"].isna()
    s = card.loc[m, "NAME_CONTRACT_STATUS"]
    s = s.astype(object) if str(s.dtype) == "category" else s
    vc = s.value_counts(dropna=False)
    items = sorted(((str(k), int(v)) for k, v in vc.items()), key=lambda kv: (-kv[1], kv[0]))
    return {"so_dong": int(m.sum()), "phan_bo": [{"hang_muc": k, "so": v} for k, v in items]}


def gia_tri_am_card(card: pd.DataFrame) -> dict:
    """Muc RIENG, TACH KHOI G1. Giu [CHUA XAC DINH]. Khong bien doi."""
    muc = []
    for c in sorted(COT_TIEN_CARD):
        s = card[c].dropna()
        n_am = int((s < 0).sum())
        if n_am:
            muc.append({
                "cot": c, "so_dong_am": n_am, "ty_le_am": float(n_am / len(card)),
                "min": float(s.min()),
                "trang_thai_ngu_nghia": "CHUA XAC DINH",
                "handoff": "handoff for PHASE 2",
            })
    return {
        "so_muc": len(muc),
        "muc": muc,
        "ban_chat": (
            "TACH RIENG KHOI G1. Gia tri am o cot tien giu trang thai CHUA XAC DINH. "
            "KHONG goi la loi, khong goi la du lieu khong hop le, khong goi la sentinel. "
            "KHONG bien doi, khong clip, khong winsorize, khong thay the. Tu dien chinh "
            "thuc khong mo ta dau."
        ),
    }


# --------------------------------------------------------------------------
# Nhom K - quan he khoa va do phu. KHONG mot phep noi pandas nao.
# --------------------------------------------------------------------------


def mo_ta_dem(s: pd.Series) -> dict:
    return {
        "count": int(len(s)), "min": int(s.min()), "max": int(s.max()),
        "mean": float(s.mean()), "median": float(s.median()),
        "phan_vi": {str(p): float(np.percentile(s, p)) for p in kc.PHAN_VI},
        "tong": int(s.sum()),
    }


def nhom_k(pos: pd.DataFrame, card: pd.DataFrame, app_ids: pd.Index) -> dict:
    """K1-K9c. Moi phep toan khoa dung pandas Index, khong dung set cua Python."""
    idx = {
        "pos_prev": pd.Index(pos["SK_ID_PREV"].unique()),
        "pos_curr": pd.Index(pos["SK_ID_CURR"].unique()),
        "card_prev": pd.Index(card["SK_ID_PREV"].unique()),
        "card_curr": pd.Index(card["SK_ID_CURR"].unique()),
    }
    mau_so = int(len(app_ids))

    thang_moi_prev_pos = pos.groupby("SK_ID_PREV", sort=True).size()
    thang_moi_prev_card = card.groupby("SK_ID_PREV", sort=True).size()

    def chong_lan(a: pd.Index, b: pd.Index) -> dict:
        return {"chi_POS": int(len(a.difference(b))),
                "chi_CARD": int(len(b.difference(a))),
                "ca_hai": int(len(a.intersection(b)))}

    k9a = chong_lan(idx["pos_prev"], idx["card_prev"])
    k9b = chong_lan(idx["pos_curr"], idx["card_curr"])

    # K9c - nhat quan tham chieu. Neu giao SK_ID_PREV rong thi KHONG co cap nao
    # de doi chieu; phai ghi ro, khong de trong, khong bo muc.
    if k9a["ca_hai"] == 0:
        k9c = {
            "so_cap_doi_chieu_duoc": 0,
            "so_cap_lech": None,
            "trang_thai": ("KHONG AP DUNG vi giao SK_ID_PREV giua hai bang bang 0 - "
                           "khong co cap nao de doi chieu"),
        }
    else:
        chung = idx["pos_prev"].intersection(idx["card_prev"])
        mp = pos.loc[pos["SK_ID_PREV"].isin(chung), ["SK_ID_PREV", "SK_ID_CURR"]].drop_duplicates()
        mc = card.loc[card["SK_ID_PREV"].isin(chung), ["SK_ID_PREV", "SK_ID_CURR"]].drop_duplicates()
        gop = mp.set_index("SK_ID_PREV")["SK_ID_CURR"].to_dict()
        lech = int(sum(1 for p, c in zip(mc["SK_ID_PREV"], mc["SK_ID_CURR"]) if gop.get(p) != c))
        k9c = {"so_cap_doi_chieu_duoc": int(len(chung)), "so_cap_lech": lech,
               "trang_thai": "da doi chieu"}

    # K4b - 1 dong co phai 1 customer-month khong.
    def customer_month(df: pd.DataFrame) -> dict:
        n = int(len(df))
        d1 = int(df.duplicated(subset=["SK_ID_CURR", "MONTHS_BALANCE"], keep="first").sum())
        g = df.groupby(["SK_ID_CURR", "MONTHS_BALANCE"], sort=True)["SK_ID_PREV"].nunique()
        return {
            "to_hop_khach_thang_phan_biet": n - d1,
            "so_dong": n,
            "duy_nhat": bool(d1 == 0),
            "so_SK_ID_PREV_toi_da_tren_mot_cap": int(g.max()),
            "so_cap_co_nhieu_hon_mot_SK_ID_PREV": int((g > 1).sum()),
            "ty_le_cap_co_nhieu_hon_mot": float((g > 1).mean()),
        }

    def khoa_ung_vien(df: pd.DataFrame) -> list[dict]:
        ra = []
        for khoa in KHOA_UNG_VIEN:
            k = tuple(df.columns) if khoa is None else khoa
            f = kc.nhom_f(df, k)
            f["so_dong_doi_ra_keep_first"] = int(
                df.duplicated(subset=list(k), keep="first").sum())
            ra.append(f)
        return ra

    k8a = int(len(idx["pos_curr"].intersection(app_ids)))
    k8b = int(len(idx["card_curr"].intersection(app_ids)))

    return {
        "K1_hat": {
            ten: {
                "kieu_hat": "PANEL THANG",
                "hat_dong": "1 dong = 1 ban ghi MONTHS_BALANCE thuoc mot SK_ID_PREV",
                "khoa_khai_bao_RAW_FILE_SPECS": list(RAW_FILE_SPECS[f].key_columns),
                "khoa_duy_nhat_quan_sat_duoc": list(KHOA_PANEL),
                "ghi_chu": (
                    "Khoa khai bao KHONG duy nhat. Khoa duy nhat quan sat duoc la "
                    "(SK_ID_PREV, MONTHS_BALANCE). KHONG goi day la natural key hay "
                    "business key - du lieu chi chung minh tinh duy nhat, khong chung "
                    "minh y nghia nghiep vu."
                ),
            }
            for ten, f in (("POS_CASH_balance", F_POS), ("credit_card_balance", F_CARD))
        },
        "K2_khoa_nan": {
            f"{ten}.{c}": int(df[c].isna().sum())
            for ten, df in (("POS_CASH_balance", pos), ("credit_card_balance", card))
            for c in ("SK_ID_PREV", "SK_ID_CURR", "MONTHS_BALANCE")
        },
        "K3_cardinality": {
            "POS_CASH_balance.SK_ID_PREV_phan_biet": int(len(idx["pos_prev"])),
            "POS_CASH_balance.SK_ID_CURR_phan_biet": int(len(idx["pos_curr"])),
            "credit_card_balance.SK_ID_PREV_phan_biet": int(len(idx["card_prev"])),
            "credit_card_balance.SK_ID_CURR_phan_biet": int(len(idx["card_curr"])),
        },
        "K4_khoa_ung_vien": {
            "POS_CASH_balance": khoa_ung_vien(pos),
            "credit_card_balance": khoa_ung_vien(card),
            "ghi_chu": (
                "trung_lap_tren_khoa dem theo keep=False tuc SO DONG THUOC NHOM TRUNG. "
                "so_dong_doi_ra_keep_first dem theo keep='first' tuc SO DONG DOI RA. "
                "Hai dinh nghia cho hai con so khac nhau, khong duoc tron."
            ),
        },
        "K4b_customer_month": {
            "POS_CASH_balance": customer_month(pos),
            "credit_card_balance": customer_month(card),
            "ket_luan": "1 dong KHONG phai 1 customer-month o ca hai bang",
        },
        "K5a_thang_moi_prev_POS": mo_ta_dem(thang_moi_prev_pos),
        "K5b_thang_moi_prev_CARD": mo_ta_dem(thang_moi_prev_card),
        "K6_mo_coi_khach": {
            "POS_CASH_balance_khong_co_o_application_train":
                int(len(idx["pos_curr"].difference(app_ids))),
            "credit_card_balance_khong_co_o_application_train":
                int(len(idx["card_curr"].difference(app_ids))),
        },
        "K8_do_phu": {
            "mau_so_application_train": mau_so,
            "K8a_POS_CASH_balance": k8a,
            "K8a_ty_le": k8a / mau_so,
            "K8b_credit_card_balance": k8b,
            "K8b_ty_le": k8b / mau_so,
            "phuong_phap": (
                "MEMBERSHIP CHECK tren SK_ID_CURR bang Index.intersection, KHONG phai "
                "phep noi. Ca hai bang mang san SK_ID_CURR trong file tho."
            ),
            "bat_bien_da_bo": (
                "K8b <= K8a KHONG ap dung cho STEP 1.5 va khong duoc dua vao bat ky tang "
                "kiem dinh nao. Hai bang doc lap, moi con so chi bi chan tren boi mau so. "
                "CAM moi bat bien gia dinh POS va CARD tuong duong ve do phu, cardinality "
                "hay cau truc."
            ),
        },
        "K9a_chong_lan_SK_ID_PREV": k9a,
        "K9b_chong_lan_SK_ID_CURR": k9b,
        "K9c_nhat_quan_tham_chieu": k9c,
        "join_registry": [],
        "join_registry_ghi_chu": (
            "RONG. STEP 1.5 khong can mot phep noi pandas nao cho bo cau hoi da chot. "
            "K8a va K8b la membership check; K9a va K9b la phep kiem tren Index. Registry "
            "rong la KET QUA HOP LE, khong phai thieu sot. CAM tao phep noi gia chi de "
            "registry khong rong. Phat bieu nay gioi han o STEP 1.5 voi bo cau hoi hien "
            "tai, khong phai lenh cam vinh vien moi phep noi o moi STEP."
        ),
        "_chuoi_dem": {"pos": thang_moi_prev_pos, "card": thang_moi_prev_card},
    }


# --------------------------------------------------------------------------
# Figure - dung 13, hard-code, khong chon dong theo do hap dan. KHONG co 14.
# --------------------------------------------------------------------------


def ve_figures(pos, card, ev, k_chuoi, fdir: Path) -> list[str]:
    import matplotlib.pyplot as plt

    fdir.mkdir(parents=True, exist_ok=True)
    ep = ev["bang"]["POS_CASH_balance"]
    ec = ev["bang"]["credit_card_balance"]
    K = ev["K"]
    da_ve = []

    def xong(fig, ten):
        kc.luu_figure(fig, fdir / f"{ten}.png")
        da_ve.append(f"{ten}.png")

    # 01
    fig, ax = plt.subplots(figsize=(8, 4.5))
    kc.ve_missingness(ax, ep["C"], ep["A"]["cot_theo_thu_tu"],
                      "POS_CASH_balance - ty le missing 8 cot")
    xong(fig, "01-pos-missingness")

    # 02
    fig, ax = plt.subplots(figsize=(11, 5))
    kc.ve_missingness(ax, ec["C"], ec["A"]["cot_theo_thu_tu"],
                      "credit_card_balance - ty le missing 23 cot")
    xong(fig, "02-card-missingness")

    # 03 - hai phan phoi canh nhau, KHONG gop hai bang
    fig, axes = plt.subplots(1, 2, figsize=(13, 4))
    for ax, (ten, df) in zip(axes, (("POS_CASH_balance", pos), ("credit_card_balance", card))):
        kc.ve_hist(ax, df["MONTHS_BALANCE"].astype("float64"), "MONTHS_BALANCE")
        ax.set_title(ten, fontsize=10)
    fig.suptitle("MONTHS_BALANCE - hai bang RIENG, chi mo ta mien gia tri tho")
    xong(fig, "03-months-balance-both")

    # 04
    fig, axes = plt.subplots(1, 2, figsize=(13, 4))
    for ax, col in zip(axes, COT_POS_CNT):
        kc.ve_hist(ax, pos[col], col)
    fig.suptitle("POS_CASH_balance - so dem ky tra gop, KHONG phai cot thoi gian")
    xong(fig, "04-pos-instalment-counts")

    # 05
    fig, axes = plt.subplots(1, 2, figsize=(13, 4))
    for ax, col in zip(axes, COT_DPD):
        kc.ve_hist(ax, pos[col].astype("float64"), col, gioi_han_p99=True)
    fig.suptitle("POS_CASH_balance - SK_DPD va SK_DPD_DEF, KHONG dat nguong")
    xong(fig, "05-pos-dpd")

    # 06
    fig, axes = plt.subplots(1, 4, figsize=(20, 4))
    for ax, col in zip(axes, COT_CARD_SO_DU):
        kc.ve_hist(ax, card[col].astype("float64"), col, gioi_han_p99=True)
    fig.suptitle("credit_card_balance - so du va han muc")
    xong(fig, "06-card-balance-limit")

    # 07
    fig, axes = plt.subplots(1, 4, figsize=(20, 4))
    for ax, col in zip(axes, COT_CARD_RUT_AMT):
        kc.ve_hist(ax, card[col], col, gioi_han_p99=True)
    fig.suptitle("credit_card_balance - gia tri rut tien, bon cot RIENG")
    xong(fig, "07-card-drawings-amt")

    # 08
    fig, axes = plt.subplots(1, 4, figsize=(20, 4))
    for ax, col in zip(axes, COT_CARD_RUT_CNT):
        kc.ve_hist(ax, card[col].astype("float64"), col, gioi_han_p99=True)
    fig.suptitle("credit_card_balance - so lan rut tien, bon cot RIENG")
    xong(fig, "08-card-drawings-cnt")

    # 09
    fig, axes = plt.subplots(1, 2, figsize=(13, 4))
    for ax, col in zip(axes, COT_DPD):
        kc.ve_hist(ax, card[col].astype("float64"), col, gioi_han_p99=True)
    fig.suptitle("credit_card_balance - SK_DPD va SK_DPD_DEF, KHONG dat nguong")
    xong(fig, "09-card-dpd")

    # 10 - hai bang tan so RIENG, KHONG hop nhat tap gia tri
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    for ax, (ten, e) in zip(axes, (("POS_CASH_balance", ep), ("credit_card_balance", ec))):
        kc.ve_tan_so(ax, e["E"]["NAME_CONTRACT_STATUS"]["tan_so_day_du"],
                     f"{ten} - NAME_CONTRACT_STATUS", nhan_dai=30)
    fig.suptitle("NAME_CONTRACT_STATUS - hai bang RIENG, KHONG hop nhat tap gia tri")
    xong(fig, "10-contract-status-both")

    # 11 - K5a va K5b
    fig, axes = plt.subplots(1, 2, figsize=(14, 4))
    for ax, (ten, s) in zip(axes, (("POS_CASH_balance", k_chuoi["pos"]),
                                   ("credit_card_balance", k_chuoi["card"]))):
        ax.hist(s.values, bins=min(96, int(s.max())), color=kc.MAU["c0"])
        ax.set_xlabel(f"So thang tren moi SK_ID_PREV\n"
                      f"(mau so: {len(s):,} SK_ID_PREV phan biet)")
        ax.set_ylabel("So SK_ID_PREV")
        ax.set_title(ten, fontsize=10)
    fig.suptitle("K5 - cardinality PANEL -> ENTITY, hai bang RIENG")
    xong(fig, "11-months-per-prev-both")

    # 12 - CHI K8a va K8b
    fig, ax = plt.subplots(figsize=(8, 4.5))
    d = K["K8_do_phu"]
    mau_so = d["mau_so_application_train"]
    vals = [mau_so, d["K8a_POS_CASH_balance"], d["K8b_credit_card_balance"]]
    nhan = ["application_train\n(mau so)", "K8a - POS_CASH_balance", "K8b - credit_card_balance"]
    ax.bar(nhan, vals, color=[kc.MAU["nen"], kc.MAU["c0"], kc.MAU["c1"]])
    for i, v in enumerate(vals):
        ax.text(i, v, f"{v:,}\n{v / mau_so * 100:.2f}%", ha="center", va="bottom", fontsize=9)
    ax.set_ylabel("So SK_ID_CURR phan biet")
    ax.set_title("K8 - do phu khach hang (membership check, khong phai join)")
    xong(fig, "12-coverage")

    # 13 - CHI K9a va K9b
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
    for ax, (ten, o) in zip(axes, (("K9a - SK_ID_PREV", K["K9a_chong_lan_SK_ID_PREV"]),
                                   ("K9b - SK_ID_CURR", K["K9b_chong_lan_SK_ID_CURR"]))):
        nhan = ["chi POS", "chi CARD", "ca hai"]
        vals = [o["chi_POS"], o["chi_CARD"], o["ca_hai"]]
        ax.bar(nhan, vals, color=[kc.MAU["c0"], kc.MAU["c1"], kc.MAU["nen"]])
        for i, v in enumerate(vals):
            ax.text(i, v, f"{v:,}", ha="center", va="bottom", fontsize=9)
        ax.set_ylabel("So khoa phan biet")
        ax.set_title(ten, fontsize=10)
    fig.suptitle("K9 - chong lan khoa giua hai bang")
    xong(fig, "13-key-overlap")

    return da_ve


# --------------------------------------------------------------------------
# Cau van bat buoc phai co trong bao cao. Dinh nghia MOT CHO, dung o ca render
# lan validate, de hai ben khong the troi nhau.
# --------------------------------------------------------------------------

CAU_COT_CHUNG = (
    "Hai bảng có **6 cột chung tổng cộng**: **4 cột chung ngoài khóa** và **2 cột khóa**."
)
CAU_CUSTOMER_MONTH = "**1 dòng KHÔNG phải 1 customer-month.**"
CAU_CAM_GOP_DPD = (
    "**Cấm** tính `MAX(SK_DPD)` theo `SK_ID_PREV` hoặc theo khách hàng trong STEP 1.5."
)
CAU_CAM_NGUONG_DPD = (
    "**Cấm** đặt ngưỡng phân loại quá hạn, và **cấm** gọi `SK_DPD > 0` là một nhãn."
)
CAU_CAM_GOP_HAI_BANG = (
    "**Cấm** gộp `POS_CASH_balance` và `credit_card_balance` thành một bảng, "
    "và **cấm** nối hai bảng lại với nhau."
)
CAU_COT_DEM_KY = (
    "`CNT_INSTALMENT_FUTURE` và `CNT_INSTALMENT_MATURE_CUM` là **số đếm kỳ**, "
    "không phải mốc thời gian."
)
CAU_JOIN_REGISTRY_RONG = (
    "Join registry của STEP 1.5 **rỗng**, và đó là **kết quả hợp lệ**, không phải thiếu sót."
)
CAU_TUONG_THICH = (
    "Mọi liên hệ giữa bằng chứng và giả thuyết dưới đây dùng cách nói **tương thích với**. "
    "Tài liệu này **không** phát biểu rằng bằng chứng nào chứng minh giả thuyết nào."
)
# Cau liet ke thao tac KHONG thuc hien. Ban than no chua cac tu bi quet, nen gate
# tuong ung phai bo doan nay ra truoc khi quet - neu khong, cau cam se tu khop.
CAU_THAO_TAC_KHONG_LAM = (
    "Không tổng hợp lên cấp khách hàng · không tổng hợp lên cấp `SK_ID_PREV` từ cột đo "
    "lường · không tạo biến phái sinh · không tỷ lệ nghiệp vụ · không target association · "
    "không bad rate · không WOE · không IV · không Gini · không MI · không chọn biến · "
    "không điền khuyết · không mã hoá phục vụ mô hình · không chuẩn hoá · không xử lý giá "
    "trị cực đoan · không chia tập · không mô hình."
)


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


def render(ev: dict, mo_ta_p: dict, mo_ta_c: dict) -> str:
    L: list[str] = []
    w = L.append
    p = ev["provenance"]
    K = ev["K"]
    ep = ev["bang"]["POS_CASH_balance"]
    ec = ev["bang"]["credit_card_balance"]
    d = K["K8_do_phu"]
    TEN2 = (("POS_CASH_balance", ep, mo_ta_p), ("credit_card_balance", ec, mo_ta_c))

    w("# Khảo sát `POS_CASH_balance` và `credit_card_balance` — STEP 1.5")
    w("")
    w(f"**Ngày lập:** {NGAY_LAP}")
    w("**PHASE 1 · STEP 1.5** — hai bảng cùng kiểu hạt PANEL THÁNG")
    w("**Hợp đồng:** "
      "[chung](../plans/260925-roadmap-phase-0-10/hop-dong-chung-step-1-3-1-5.md) · "
      "[phụ lục 1.5](../plans/260925-roadmap-phase-0-10/phu-luc-step-1-5-pos-card.md) · "
      "[kế hoạch 1.5](../plans/260925-roadmap-phase-0-10/ke-hoach-thuc-thi-step-1-5.md)")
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

    # ---- 1: HAT VA KHOA, dung TRUOC moi con so ----
    w("## 1. Hạt dữ liệu và khóa — đọc trước mọi con số")
    w("")
    w("| Bảng | Kiểu hạt | Một dòng là gì |")
    w("|---|---|---|")
    for ten in ("POS_CASH_balance", "credit_card_balance"):
        h = K["K1_hat"][ten]
        w(f"| {kc.code(ten)} | **{kc.esc(h['kieu_hat'])}** | {kc.esc(h['hat_dong'])} |")
    w("")
    w("### Ba khái niệm khóa — không được trộn")
    w("")
    w("| # | Khái niệm | Giá trị ở STEP 1.5 |")
    w("|---:|---|---|")
    w("| 1 | **Khóa khai báo / định danh cấu trúc** | `SK_ID_CURR` + `SK_ID_PREV` — "
      "**quan sát được là KHÔNG duy nhất** ở cả hai bảng |")
    w("| 2 | **Tập khóa ứng viên** | năm tập, đo hết ở mục 6 |")
    w("| 3 | **Khóa duy nhất quan sát được ở hạt thô hiện tại** | "
      "`SK_ID_PREV` + `MONTHS_BALANCE` |")
    w("")
    w("`[QUAN SÁT]` " + kc.esc(K["K1_hat"]["POS_CASH_balance"]["ghi_chu"]))
    w("")
    w(CAU_CUSTOMER_MONTH + " Đo được:")
    w("")
    w("| Bảng | Tổ hợp (khách, tháng) phân biệt | Số dòng | Duy nhất | Tối đa `SK_ID_PREV` trên một cặp | Số cặp có nhiều hơn một |")
    w("|---|---:|---:|:-:|---:|---:|")
    for ten in ("POS_CASH_balance", "credit_card_balance"):
        c = K["K4b_customer_month"][ten]
        w(f"| {kc.code(ten)} | {kc.so(c['to_hop_khach_thang_phan_biet'])} "
          f"| {kc.so(c['so_dong'])} | {'có' if c['duy_nhat'] else '**không**'} "
          f"| {kc.so(c['so_SK_ID_PREV_toi_da_tren_mot_cap'])} "
          f"| {kc.so(c['so_cap_co_nhieu_hon_mot_SK_ID_PREV'])} "
          f"({kc.pct(c['ty_le_cap_co_nhieu_hon_mot'])}) |")
    w("")
    w("Hệ quả khi đọc tài liệu: một thống kê của hai bảng này là thống kê **ở hạt tháng của một")
    w("hợp đồng**, không phải ở hạt khách hàng. Không đọc nó như đặc điểm của khách hàng.")
    w("")

    # ---- 2: cot chung ----
    w("## 2. Cột chung và cột riêng")
    w("")
    w(CAU_COT_CHUNG)
    w("")
    w("| Nhóm | Số | Cột |")
    w("|---|---:|---|")
    w(f"| **Cột chung ngoài khóa** | **{len(COT_CHUNG_NGOAI_KHOA)}** | "
      + " · ".join(kc.code(c) for c in COT_CHUNG_NGOAI_KHOA) + " |")
    w(f"| **Cột khóa** | **{len(COT_CHUNG_KHOA)}** | "
      + " · ".join(kc.code(c) for c in COT_CHUNG_KHOA) + " |")
    w(f"| **Tổng** | **{len(COT_CHUNG_NGOAI_KHOA) + len(COT_CHUNG_KHOA)}** | |")
    w("")
    rieng_pos = [c for c in ep["A"]["cot_theo_thu_tu"] if c not in ec["A"]["cot_theo_thu_tu"]]
    rieng_card = [c for c in ec["A"]["cot_theo_thu_tu"] if c not in ep["A"]["cot_theo_thu_tu"]]
    w(f"Cột chỉ có ở {kc.code('POS_CASH_balance')} — **{kc.so(len(rieng_pos))}**: "
      + ", ".join(kc.code(c) for c in rieng_pos) + ".")
    w("")
    w(f"Cột chỉ có ở {kc.code('credit_card_balance')} — **{kc.so(len(rieng_card))}**: "
      + ", ".join(kc.code(c) for c in rieng_card) + ".")
    w("")
    w("`[QUAN SÁT]` " + kc.code("AMT_RECIVABLE") + " là **cách viết trong dữ liệu gốc**, thiếu")
    w("chữ `E`. Giữ nguyên, không sửa, không đổi tên. Ghi nhận như đặc điểm của nguồn.")
    w("")
    w(CAU_CAM_GOP_HAI_BANG + " Bốn cột chung ngoài khóa cho phép **so sánh song song** ở mức mô")
    w("tả; so sánh đó không phải kiểm định thống kê và không phải kết luận.")
    w("")

    # ---- 3: A + C ----
    w("## 3. Schema và missingness")
    w("")
    for ten, e, mt in TEN2:
        _bang_schema(w, ten, e, mt)

    # ---- 4: D ----
    w("## 4. Phân phối cột số")
    w("")
    for ten, e, _ in TEN2:
        _bang_phan_phoi_so(w, ten, e)

    # ---- 5: E ----
    w("## 5. Phân phối cột hạng mục")
    w("")
    w("Liệt kê **riêng từng bảng**. **Cấm hợp nhất tập giá trị.** Không gán ý nghĩa nghiệp vụ,")
    w("không xếp theo mức rủi ro, không nhóm mã.")
    w("")
    for ten, e, _ in TEN2:
        for col in sorted(e["E"]):
            s = e["E"][col]
            w(f"**{kc.code(ten)} · {kc.code(col)}** — cardinality {kc.so(s['cardinality'])}")
            w("")
            w("| Hạng mục | Số | Tỷ lệ |")
            w("|---|---:|---:|")
            for r in s["tan_so_day_du"]:
                w(f"| {kc.esc(r['hang_muc'])} | {kc.so(r['so'])} | {kc.pct(r['ty_le'])} |")
            w("")

    # ---- 6: F + khoa ung vien ----
    w("## 6. Trùng lặp trên các tập khóa")
    w("")
    w("`[QUAN SÁT]` " + kc.esc(K["K4_khoa_ung_vien"]["ghi_chu"]))
    w("")
    for ten in ("POS_CASH_balance", "credit_card_balance"):
        w(f"### {kc.code(ten)} — năm tập khóa ứng viên")
        w("")
        w("| # | Tập khóa | Tổ hợp phân biệt | Dòng dôi ra | Dòng thuộc nhóm trùng | Duy nhất |")
        w("|---:|---|---:|---:|---:|:-:|")
        for i, f in enumerate(K["K4_khoa_ung_vien"][ten], 1):
            ten_khoa = ", ".join(kc.code(x) for x in f["khoa_khai_bao"]) \
                if len(f["khoa_khai_bao"]) <= 4 else f"toàn bộ {len(f['khoa_khai_bao'])} cột"
            w(f"| {i} | {ten_khoa} | {kc.so(f['so_to_hop_khoa_phan_biet'])} "
              f"| {kc.so(f['so_dong_doi_ra_keep_first'])} | {kc.so(f['trung_lap_tren_khoa'])} "
              f"| {'có' if f['khoa_duy_nhat'] else '**không**'} |")
        w("")

    # ---- 7: K ----
    w("## 7. K — quan hệ khóa và độ phủ")
    w("")
    w("### Join registry")
    w("")
    w(CAU_JOIN_REGISTRY_RONG)
    w("")
    w("`[QUAN SÁT]` " + kc.esc(K["join_registry_ghi_chu"]))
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
    w("### K5 — số tháng trên mỗi `SK_ID_PREV`")
    w("")
    w("Đây là **cardinality ở hạt hiện tại** — đếm dòng con trên mỗi khóa cha. **Không** phải")
    w("aggregation feature: không gộp giá trị của bất kỳ cột đo lường nào.")
    w("")
    w("| Đại lượng | count | min | p25 | median | p75 | p99 | max | mean | tổng |")
    w("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for ten, key in (("K5a — POS_CASH_balance", "K5a_thang_moi_prev_POS"),
                     ("K5b — credit_card_balance", "K5b_thang_moi_prev_CARD")):
        s = K[key]
        w(f"| {ten} | {kc.so(s['count'])} | {kc.so(s['min'])} | {kc.thap(s['phan_vi']['25'], 1)} "
          f"| {kc.thap(s['median'], 1)} | {kc.thap(s['phan_vi']['75'], 1)} "
          f"| {kc.thap(s['phan_vi']['99'], 1)} | {kc.so(s['max'])} | {kc.thap(s['mean'], 2)} "
          f"| {kc.so(s['tong'])} |")
    w("")
    w("### Miền giá trị `MONTHS_BALANCE` — chỉ mô tả thô")
    w("")
    w("| Bảng | Giá trị phân biệt | min | max | Liên tục |")
    w("|---|---:|---:|---:|:-:|")
    for ten in ("POS_CASH_balance", "credit_card_balance"):
        m = ev["mien_thang"][ten]
        w(f"| {kc.code(ten)} | {kc.so(m['so_gia_tri_phan_biet'])} | {kc.so(m['min'])} "
          f"| {kc.so(m['max'])} | {'có' if m['lien_tuc'] else 'không'} |")
    w("")
    w("### Chẩn đoán liên tục chuỗi tháng — **chẩn đoán cấu trúc, không phải feature**")
    w("")
    w("| Bảng | Số `SK_ID_PREV` | Có tháng trùng | Có lỗ hổng | Tỷ lệ có lỗ hổng |")
    w("|---|---:|---:|---:|---:|")
    for ten in ("POS_CASH_balance", "credit_card_balance"):
        c = ev["chan_doan_lien_tuc"][ten]
        w(f"| {kc.code(ten)} | {kc.so(c['so_SK_ID_PREV'])} | {kc.so(c['so_co_thang_trung'])} "
          f"| {kc.so(c['so_co_lo_hong'])} | {kc.pct(c['ty_le_co_lo_hong'], 3)} |")
    w("")
    w("`[QUAN SÁT]` " + kc.esc(ev["chan_doan_lien_tuc"]["POS_CASH_balance"]["ban_chat"]))
    w("")
    w("### K6 — mồ côi so với `application_train`")
    w("")
    w("| Mục | Số |")
    w("|---|---:|")
    for k in sorted(K["K6_mo_coi_khach"]):
        w(f"| {kc.code(k)} | {kc.so(K['K6_mo_coi_khach'][k])} |")
    w("")
    w("### K8 — độ phủ khách hàng")
    w("")
    w("| Mục | Số | Tỷ lệ |")
    w("|---|---:|---:|")
    w(f"| Mẫu số — `application_train` | **{kc.so(d['mau_so_application_train'])}** | 100 % |")
    w(f"| **K8a** — `POS_CASH_balance` | **{kc.so(d['K8a_POS_CASH_balance'])}** "
      f"| {kc.pct(d['K8a_ty_le'])} |")
    w(f"| **K8b** — `credit_card_balance` | **{kc.so(d['K8b_credit_card_balance'])}** "
      f"| {kc.pct(d['K8b_ty_le'])} |")
    w("")
    w("**Phương pháp.** " + kc.esc(d["phuong_phap"]))
    w("")
    w("**Bất biến đã bỏ.** " + kc.esc(d["bat_bien_da_bo"]))
    w("")
    w("### K9 — chồng lấn khóa giữa hai bảng")
    w("")
    w("| Đại lượng | Chỉ POS | Chỉ CARD | Cả hai |")
    w("|---|---:|---:|---:|")
    for ten, key in (("K9a — `SK_ID_PREV`", "K9a_chong_lan_SK_ID_PREV"),
                     ("K9b — `SK_ID_CURR`", "K9b_chong_lan_SK_ID_CURR")):
        o = K[key]
        w(f"| {ten} | {kc.so(o['chi_POS'])} | {kc.so(o['chi_CARD'])} | {kc.so(o['ca_hai'])} |")
    w("")
    n9 = K["K9c_nhat_quan_tham_chieu"]
    w(f"**K9c — nhất quán tham chiếu.** Số cặp `SK_ID_PREV` đối chiếu được: "
      f"**{kc.so(n9['so_cap_doi_chieu_duoc'])}**. Số cặp lệch: "
      f"**{kc.so(n9['so_cap_lech']) if n9['so_cap_lech'] is not None else '—'}**. "
      f"Trạng thái: {kc.esc(n9['trang_thai'])}.")
    w("")
    # ---- 8: ngu nghia NaN ----
    w("## 8. Ngữ nghĩa `NaN` — `[CHƯA XÁC ĐỊNH]`")
    w("")
    w("Tài liệu **không chốt** ngữ nghĩa `NaN`. **Cấm** thay `NaN` bằng `0`. **Cấm** diễn giải")
    w("`NaN` thành *không có giao dịch*, *không có dữ liệu*, hay *không áp dụng*. **Cấm** chọn")
    w("chiến lược xử lý ở STEP 1.5. Nhất quán với `docs/00-pham-vi-du-an.md` mục 11 nguyên tắc 8.")
    w("")
    w("### Ba loại vắng mặt — phân biệt, không trộn")
    w("")
    w("| # | Loại | Đo ở đâu |")
    w("|---|---|---|")
    w("| 1 | Giá trị thiếu trong một bản ghi | mục 3, bảng missingness |")
    w("| 2 | Vắng bản ghi (khóa, tháng) | suy từ K5 ở mục 7 |")
    w("| 3 | Thưa cấu trúc | chẩn đoán liên tục chuỗi tháng ở mục 7 |")
    w("")
    for ten in ("POS_CASH_balance", "credit_card_balance"):
        km = ev["khoi_missing"][ten]
        w(f"### Khối missing — {kc.code(ten)}")
        w("")
        if not km["cot_co_nan"]:
            w("Không cột nào có `NaN`.")
            w("")
            continue
        w("| Cột | Số `NaN` |")
        w("|---|---:|")
        for c in km["cot_co_nan"]:
            w(f"| {kc.code(c)} | {kc.so(km['so_nan_moi_cot'][c])} |")
        w("")
        if km["giao_nhau_tung_cap"]:
            w("Giao nhau từng cặp — bằng chứng tính đồng khối:")
            w("")
            w("| Cặp cột | Số dòng cùng `NaN` |")
            w("|---|---:|")
            for k in sorted(km["giao_nhau_tung_cap"]):
                w(f"| {kc.esc(k)} | {kc.so(km['giao_nhau_tung_cap'][k])} |")
            w("")
    w("### Bằng chứng E1, E2, E3")
    w("")
    w(CAU_TUONG_THICH)
    w("")
    e1 = ev["bang_chung"]["E1"]
    w(f"**E1.** Trong **{kc.so(e1['so_dong_ATM_NaN'])}** dòng có `AMT_DRAWINGS_ATM_CURRENT` là")
    w(f"`NaN`, cột tổng `AMT_DRAWINGS_CURRENT` có: `NaN` "
      f"{kc.so(e1['AMT_DRAWINGS_CURRENT_trong_do']['nan'])}, bằng 0 "
      f"{kc.so(e1['AMT_DRAWINGS_CURRENT_trong_do']['bang_0'])}, khác 0 "
      f"{kc.so(e1['AMT_DRAWINGS_CURRENT_trong_do']['khac_0'])}. Đối chứng trên phần bù: bằng 0 "
      f"{kc.so(e1['doi_chung_ATM_khong_NaN']['bang_0'])}, khác 0 "
      f"{kc.so(e1['doi_chung_ATM_khong_NaN']['khac_0'])}.")
    w("")
    w("**E2.** Tỷ lệ `NaN` theo `MONTHS_BALANCE`, bảng số liệu:")
    w("")
    e2 = ev["bang_chung"]["E2"]
    thang_ds = ["-96", "-72", "-48", "-24", "-12", "-6", "-3", "-1"]
    w("| Cột | " + " | ".join(f"tháng {t}" for t in thang_ds) + " |")
    w("|---|" + "---:|" * len(thang_ds))
    for c in sorted(e2):
        w(f"| {kc.code(c)} | "
          + " | ".join(kc.pct(e2[c].get(t, 0.0)) for t in thang_ds) + " |")
    w("")
    e3 = ev["bang_chung"]["E3"]
    w(f"**E3.** Phân bố `NAME_CONTRACT_STATUS` của **{kc.so(e3['so_dong'])}** dòng thuộc khối:")
    w("")
    w("| Hạng mục | Số |")
    w("|---|---:|")
    for r in e3["phan_bo"]:
        w(f"| {kc.esc(r['hang_muc'])} | {kc.so(r['so'])} |")
    w("")
    w("`[CHƯA XÁC ĐỊNH]` Ngữ nghĩa `NaN` ở mọi khối của cả hai bảng. Từ điển chính thức không")
    w("phát biểu ngữ nghĩa `NaN` cho bất kỳ cột nào. Bàn giao **PHASE 2**.")
    w("")

    # ---- 9: G + gia tri am ----
    w("## 9. G — anomaly inventory")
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
    for ten in ("POS_CASH_balance", "credit_card_balance"):
        w(f"| {kc.code(ten)} | "
          + ", ".join(kc.code(x) for x in ev["bang"][ten]["G"]["g1_loai_tru"]["cot"]) + " |")
    w("")
    w("**Hạn chế phương pháp đã biết — ghi nhận, không sửa trong STEP 1.5.**")
    w("")
    for i, x in enumerate(g_any["g1_han_che_phuong_phap"], 1):
        w(f"{i}. {kc.esc(x)}")
    w("")
    for ten in ("POS_CASH_balance", "credit_card_balance"):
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
    w("### Giá trị âm ở cột tiền `credit_card_balance` — **tách riêng khỏi G1**")
    w("")
    ga = ev["gia_tri_am_card"]
    w("`[QUAN SÁT]` " + kc.esc(ga["ban_chat"]))
    w("")
    if ga["muc"]:
        w("| Cột | Số dòng âm | Tỷ lệ | min | Trạng thái ngữ nghĩa | Bàn giao |")
        w("|---|---:|---:|---:|---|---|")
        for m in ga["muc"]:
            w(f"| {kc.code(m['cot'])} | {kc.so(m['so_dong_am'])} | {kc.pct(m['ty_le_am'])} "
              f"| {kc.thap(m['min'], 2)} | `[{kc.esc(m['trang_thai_ngu_nghia'])}]` "
              f"| `{kc.esc(m['handoff'])}` |")
    else:
        w("Không cột tiền nào có giá trị âm.")
    w("")

    # ---- 10: figure ----
    w("## 10. Figure")
    w("")
    w(f"Đúng **{len(ev['figure_inventory'])}** figure theo FIXED FIGURE INVENTORY Owner duyệt")
    w("2026-09-28. Inclusion **không** phải phát biểu về độ quan trọng. **Không có figure 14.**")
    w("")
    w("Figure 3, 5 và 9, 10, 11 đi theo **cặp song song** giữa hai bảng. Đó là hệ quả của việc hai")
    w("bảng cùng kiểu hạt, và là cách trình bày rẻ nhất để thấy khác biệt — **không** phải phép so")
    w("sánh thống kê, **không** phải kết luận.")
    w("")
    for ten in ev["figure_inventory"]:
        w(f"![{ten}](evidence/{TEN_TAI_LIEU}/figures/{ten})")
        w("")

    # ---- 11: ranh gioi ----
    w("## 11. Ranh giới của STEP 1.5")
    w("")
    w("### Cấm gộp và cấm đặt ngưỡng")
    w("")
    w(CAU_CAM_GOP_DPD)
    w("")
    w(CAU_CAM_NGUONG_DPD)
    w("")
    w(CAU_CAM_GOP_HAI_BANG)
    w("")
    w("### Ngữ nghĩa thời gian — `UNRESOLVED`")
    w("")
    w("`MONTHS_BALANCE` là cột thời gian **duy nhất** của cả hai bảng. Tài liệu chỉ mô tả miền giá")
    w("trị thô. **Không** định nghĩa cột thời gian, **không** chốt mốc quy chiếu, **không** chốt")
    w("chiều đếm, **không** kết luận rò rỉ. Thuộc **STEP 1.6** và **STEP 1.7**.")
    w("")
    w(CAU_COT_DEM_KY + " Không đếm chúng vào nhóm cột thời gian.")
    w("")
    w("### Thao tác không thực hiện")
    w("")
    w(CAU_THAO_TAC_KHONG_LAM)
    w("")

    # ---- 12: han che va ban giao ----
    w("## 12. Hạn chế và bàn giao")
    w("")
    w("| Nội dung | Đích |")
    w("|---|---|")
    w("| Ngữ nghĩa `NaN` ở mọi khối của cả hai bảng — `[CHƯA XÁC ĐỊNH]` | **PHASE 2** |")
    w("| Ngữ nghĩa giá trị âm ở cột tiền `credit_card_balance` — `[CHƯA XÁC ĐỊNH]` | **PHASE 2** |")
    w("| Ngữ nghĩa mode bằng 0 ở các cột được G1 sàng lọc | **PHASE 2** |")
    w("| Miền giá trị `MONTHS_BALANCE` — để định nghĩa ngữ nghĩa thời gian | **STEP 1.6** |")
    w("| Nguyên nhân các chuỗi tháng có lỗ hổng | **PHASE 2** |")
    w("| Nguyên nhân mức chồng lấn `SK_ID_PREV` giữa hai bảng | **PHASE 2** |")
    w("| Anomaly inventory kèm bằng chứng | **STEP 1.7** và **PHASE 2** |")
    w("| Bảng missingness — **đầu vào** cho quyết định, không phải quyết định | **PHASE 2** |")
    w(f"| Độ phủ K8a = {kc.so(d['K8a_POS_CASH_balance'])}, K8b = "
      f"{kc.so(d['K8b_credit_card_balance'])} — mẫu số bảng độ phủ | **STEP 1.8** |")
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
        f"`POS_CASH_balance` có {kc.so(ep['A']['so_dong'])} dòng trên "
        f"{kc.so(K['K3_cardinality']['POS_CASH_balance.SK_ID_PREV_phan_biet'])} `SK_ID_PREV` "
        f"phân biệt; `credit_card_balance` có {kc.so(ec['A']['so_dong'])} dòng trên "
        f"{kc.so(K['K3_cardinality']['credit_card_balance.SK_ID_PREV_phan_biet'])}.",
        f"`SK_ID_PREV` + `MONTHS_BALANCE` **duy nhất ở cả hai bảng**; khóa khai báo "
        f"`SK_ID_CURR` + `SK_ID_PREV` **không** duy nhất ở bảng nào.",
        f"Trung vị **{kc.thap(K['K5a_thang_moi_prev_POS']['median'], 1)}** tháng trên mỗi "
        f"`SK_ID_PREV` ở POS, **{kc.thap(K['K5b_thang_moi_prev_CARD']['median'], 1)}** ở CARD.",
        f"Độ phủ: POS **{kc.pct(d['K8a_ty_le'])}**, CARD **{kc.pct(d['K8b_ty_le'])}** — "
        f"cả hai đo trực tiếp bằng membership check.",
        f"Chồng lấn `SK_ID_PREV`: cả hai = "
        f"{kc.so(K['K9a_chong_lan_SK_ID_PREV']['ca_hai'])}; chồng lấn `SK_ID_CURR`: cả hai = "
        f"{kc.so(K['K9b_chong_lan_SK_ID_CURR']['ca_hai'])}.",
        f"Chuỗi tháng: {kc.so(ev['chan_doan_lien_tuc']['POS_CASH_balance']['so_co_lo_hong'])} "
        f"`SK_ID_PREV` ở POS và "
        f"{kc.so(ev['chan_doan_lien_tuc']['credit_card_balance']['so_co_lo_hong'])} ở CARD có lỗ "
        f"hổng; nguyên nhân **không** được giải thích ở STEP này.",
        f"Anomaly inventory: POS {kc.so(ep['G']['so_muc'])} mục, CARD {kc.so(ec['G']['so_muc'])} "
        f"mục; giá trị âm ở {kc.so(ev['gia_tri_am_card']['so_muc'])} cột tiền của CARD, ghi mục "
        f"riêng tách khỏi G1 — tất cả ở trạng thái quan sát hoặc ứng viên.",
    ]
    for i, s in enumerate(fnd, 1):
        w(f"{i}. {s}")
    w("")
    w("---")
    w("")
    w("**STEP 1.5 — tài liệu mô tả. Không quyết định tiền xử lý, không tổng hợp feature, không")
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

    # Doc dtype MAC DINH truoc, ep sau. Nho vay moi kiem duoc TRUOC va SAU khi ep.
    pos = pd.read_csv(DATA_RAW / F_POS, low_memory=False)
    card = pd.read_csv(DATA_RAW / F_CARD, low_memory=False)
    mb_pos_truoc = pos.memory_usage(deep=True).sum() / 1048576
    mb_card_truoc = card.memory_usage(deep=True).sum() / 1048576

    dt = {
        "POS_CASH_balance": ep_dtype_co_kiem(pos, THU_HEP_POS, COT_HANG_MUC, "POS_CASH_balance"),
        "credit_card_balance": ep_dtype_co_kiem(card, THU_HEP_CARD, COT_HANG_MUC,
                                                "credit_card_balance"),
    }
    loi_dt = [k for k in sorted(dt) if not dt_tat_ca_dat(dt[k])]
    if loi_dt:
        raise SystemExit(
            "HARD STOP - kiem chong cast mu DT1-DT5 khong dat:\n"
            + json.dumps({k: dt[k] for k in loi_dt}, ensure_ascii=False, indent=2)
        )

    app_ids = pd.Index(
        pd.read_csv(DATA_RAW / F_APP, usecols=[config.ID_COLUMN],
                    dtype={config.ID_COLUMN: "int32"})[config.ID_COLUMN].unique()
    )

    mb_pos = pos.memory_usage(deep=True).sum() / 1048576
    mb_card = card.memory_usage(deep=True).sum() / 1048576
    print(f"bo nho thuong tru: POS {mb_pos:.0f} MB (truoc khi ep dtype: {mb_pos_truoc:.0f} MB) · "
          f"CARD {mb_card:.0f} MB (truoc: {mb_card_truoc:.0f} MB) · "
          f"peak RSS {bo_nho_dinh_mb():.0f} MB")

    # ---- Layer 2: chin gate doi chieu nguon. Lech = HARD STOP ----
    loi = []
    for ten_file, df in ((F_POS, pos), (F_CARD, card)):
        spec = RAW_FILE_SPECS[ten_file]
        if len(df) != spec.rows:
            loi.append(f"{ten_file}: {len(df)} dong != {spec.rows}")
        if len(df.columns) != spec.columns:
            loi.append(f"{ten_file}: {len(df.columns)} cot != {spec.columns}")
        for k in spec.key_columns:
            if k not in df.columns:
                loi.append(f"{ten_file}: thieu cot khoa {k}")
    if "AMT_RECIVABLE" not in card.columns:
        loi.append("gate 2.7: credit_card_balance phai co cot AMT_RECIVABLE viet thieu chu E")
    chung = tuple(COT_CHUNG_NGOAI_KHOA) + tuple(COT_CHUNG_KHOA)
    thieu = [c for c in chung if c not in pos.columns or c not in card.columns]
    if thieu:
        loi.append(f"gate 2.9: cot chung thieu o mot trong hai bang: {thieu}")
    if len(app_ids) != RAW_FILE_SPECS[F_APP].rows:
        loi.append(f"mau so khach {len(app_ids)} != {RAW_FILE_SPECS[F_APP].rows}")
    if loi:
        raise SystemExit("HARD STOP - Layer 2:\n" + "\n".join(loi))

    mo_ta_p = kc.nap_mo_ta(DOCS_DIR / "tu-dien-du-lieu.md", F_POS)
    mo_ta_c = kc.nap_mo_ta(DOCS_DIR / "tu-dien-du-lieu.md", F_CARD)

    bang = {}
    for ten, df, mo_ta, ten_file in (("POS_CASH_balance", pos, mo_ta_p, F_POS),
                                     ("credit_card_balance", card, mo_ta_c, F_CARD)):
        cot_so = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
        # Cot hang muc gom ca object lan category. Chi so sanh dtype == object se
        # bo sot NAME_CONTRACT_STATUS da chuyen category.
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

    K = nhom_k(pos, card, app_ids)
    k_chuoi = K.pop("_chuoi_dem")

    src_self = Path(__file__).read_text(encoding="utf-8")
    src_chung = Path(kc.__file__).read_text(encoding="utf-8")
    cot_e2 = ("AMT_DRAWINGS_ATM_CURRENT", "AMT_PAYMENT_CURRENT", "CNT_INSTALMENT_MATURE_CUM")
    ev = {
        "provenance": {
            "NGAY_LAP": NGAY_LAP,
            "file_tho": [
                {"ten": kc.tuong_doi(DATA_RAW / t, PROJECT_ROOT),
                 "sha256": sha256_of(DATA_RAW / t)}
                for t in (F_POS, F_CARD, F_APP)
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
        "cot_chung": {
            "tong": len(COT_CHUNG_NGOAI_KHOA) + len(COT_CHUNG_KHOA),
            "ngoai_khoa": list(COT_CHUNG_NGOAI_KHOA),
            "khoa": list(COT_CHUNG_KHOA),
            "ghi_chu": ("6 cot chung TONG CONG = 4 cot ngoai khoa + 2 cot khoa. CAM viet "
                        "'4 cot chung' ma khong noi ro la 4 cot NGOAI KHOA."),
        },
        "dtype_kiem": dt,
        "mien_thang": {"POS_CASH_balance": mien_thang(pos, "POS_CASH_balance"),
                       "credit_card_balance": mien_thang(card, "credit_card_balance")},
        "chan_doan_lien_tuc": {
            "POS_CASH_balance": chan_doan_lien_tuc(pos, "POS_CASH_balance"),
            "credit_card_balance": chan_doan_lien_tuc(card, "credit_card_balance"),
        },
        "khoi_missing": {"POS_CASH_balance": khoi_missing(pos),
                         "credit_card_balance": khoi_missing(card)},
        "bang_chung": {"E1": bang_chung_e1(card), "E2": bang_chung_e2(card, cot_e2),
                       "E3": bang_chung_e3(card)},
        "gia_tri_am_card": gia_tri_am_card(card),
        "bang": bang,
        "K": K,
        "ast": kc.quet_ast(src_self)
        | {
            "module_chung": kc.quet_ast(src_chung),
            "thay_nan_bang_0": quet_thay_nan_bang_0(src_self),
            "so_loi_goi_merge_script": dem_loi_goi_merge(src_self),
            "so_loi_goi_merge_module_chung": dem_loi_goi_merge(src_chung),
        },
    }

    p = duong_dan(out_dir)
    da_ve = ve_figures(pos, card, ev, k_chuoi, p["figures"])
    ev["figure_inventory"] = sorted(da_ve)
    if ev["figure_inventory"] != sorted(f"{x}.png" for x in FIGURE_INVENTORY):
        raise SystemExit("HARD STOP - figure inventory mismatch")

    kc.ghi_evidence(p["evidence"], ev)
    p["report"].parent.mkdir(parents=True, exist_ok=True)
    p["report"].write_text(render(ev, mo_ta_p, mo_ta_c), encoding="utf-8")

    su_co_sau = verify_raw_data()
    if su_co_sau:
        raise SystemExit("HARD STOP - raw integrity sau build:\n" + "\n".join(su_co_sau))

    print(f"build xong: {len(da_ve)} figure · peak RSS {bo_nho_dinh_mb():.0f} MB")
    return ev


# --------------------------------------------------------------------------
# Validate - 62 gate dinh nghia, 66 lan chay
# --------------------------------------------------------------------------


def validate(out_dir: Path | None) -> int:
    p = duong_dan(out_dir)
    ev = json.loads(p["evidence"].read_text(encoding="utf-8"))
    md = p["report"].read_text(encoding="utf-8")
    K = ev["K"]
    ep = ev["bang"]["POS_CASH_balance"]
    ec = ev["bang"]["credit_card_balance"]
    d = K["K8_do_phu"]
    ket: list[tuple[str, bool, str]] = []

    def ck(ten, dk, ct=""):
        ket.append((ten, bool(dk), ct))

    # ---------------- LAYER 1 - 1 gate ----------------
    su_co = verify_raw_data()
    ck("L1.1 raw integrity 8/8", not su_co, "; ".join(su_co))

    # ---------------- LAYER 2 - 9 gate ----------------
    sp, sc = RAW_FILE_SPECS[F_POS], RAW_FILE_SPECS[F_CARD]
    ck("L2.1 POS so dong", ep["A"]["so_dong"] == sp.rows, str(ep["A"]["so_dong"]))
    ck("L2.2 POS so cot", ep["A"]["so_cot"] == sp.columns == 8, str(ep["A"]["so_cot"]))
    ck("L2.3 POS co SK_ID_PREV + SK_ID_CURR",
       all(k in ep["A"]["cot_theo_thu_tu"] for k in sp.key_columns))
    ck("L2.4 CARD so dong", ec["A"]["so_dong"] == sc.rows, str(ec["A"]["so_dong"]))
    ck("L2.5 CARD so cot", ec["A"]["so_cot"] == sc.columns == 23, str(ec["A"]["so_cot"]))
    ck("L2.6 CARD co SK_ID_PREV + SK_ID_CURR",
       all(k in ec["A"]["cot_theo_thu_tu"] for k in sc.key_columns))
    ck("L2.7 CARD co AMT_RECIVABLE viet thieu chu E",
       "AMT_RECIVABLE" in ec["A"]["cot_theo_thu_tu"])
    ck("L2.8 do phu <= mau so",
       d["K8a_POS_CASH_balance"] <= d["mau_so_application_train"]
       and d["K8b_credit_card_balance"] <= d["mau_so_application_train"])
    ck("L2.9 6 cot chung co o ca hai bang",
       ev["cot_chung"]["tong"] == 6
       and len(ev["cot_chung"]["ngoai_khoa"]) == 4 and len(ev["cot_chung"]["khoa"]) == 2
       and all(c in ep["A"]["cot_theo_thu_tu"] and c in ec["A"]["cot_theo_thu_tu"]
               for c in ev["cot_chung"]["ngoai_khoa"] + ev["cot_chung"]["khoa"]))

    # ---------------- LAYER 3 - 22 dinh nghia, 26 lan chay ----------------
    for ten, e in (("POS", ep), ("CARD", ec)):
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

    ck("L3.5 K8a <= 307.511", d["K8a_POS_CASH_balance"] <= d["mau_so_application_train"])
    ck("L3.6 K8b <= 307.511", d["K8b_credit_card_balance"] <= d["mau_so_application_train"])
    ck("L3.7 tong K5a = 10.001.358",
       K["K5a_thang_moi_prev_POS"]["tong"] == sp.rows, str(K["K5a_thang_moi_prev_POS"]["tong"]))
    ck("L3.8 tong K5b = 3.840.312",
       K["K5b_thang_moi_prev_CARD"]["tong"] == sc.rows, str(K["K5b_thang_moi_prev_CARD"]["tong"]))
    ck("L3.9 K6 POS <= so SK_ID_CURR phan biet cua POS",
       K["K6_mo_coi_khach"]["POS_CASH_balance_khong_co_o_application_train"]
       <= K["K3_cardinality"]["POS_CASH_balance.SK_ID_CURR_phan_biet"])
    ck("L3.10 K6 CARD <= so SK_ID_CURR phan biet cua CARD",
       K["K6_mo_coi_khach"]["credit_card_balance_khong_co_o_application_train"]
       <= K["K3_cardinality"]["credit_card_balance.SK_ID_CURR_phan_biet"])
    ck("L3.11 khoa panel POS duy nhat",
       any(tuple(f["khoa_khai_bao"]) == KHOA_PANEL and f["khoa_duy_nhat"]
           for f in K["K4_khoa_ung_vien"]["POS_CASH_balance"]))
    ck("L3.12 khoa panel CARD duy nhat",
       any(tuple(f["khoa_khai_bao"]) == KHOA_PANEL and f["khoa_duy_nhat"]
           for f in K["K4_khoa_ung_vien"]["credit_card_balance"]))
    ck("L3.13 do du 5 tap khoa ung vien moi bang",
       all(len(K["K4_khoa_ung_vien"][t]) == 5
           for t in ("POS_CASH_balance", "credit_card_balance")),
       str({t: len(K["K4_khoa_ung_vien"][t]) for t in ("POS_CASH_balance", "credit_card_balance")}))
    ck("L3.14 K9a K9b K9c co con so cu the",
       all(isinstance(K["K9a_chong_lan_SK_ID_PREV"][k], int) for k in K["K9a_chong_lan_SK_ID_PREV"])
       and all(isinstance(K["K9b_chong_lan_SK_ID_CURR"][k], int)
               for k in K["K9b_chong_lan_SK_ID_CURR"])
       and isinstance(K["K9c_nhat_quan_tham_chieu"]["so_cap_doi_chieu_duoc"], int)
       and bool(K["K9c_nhat_quan_tham_chieu"]["trang_thai"]))
    ck("L3.15 phan ra chong lan dung",
       K["K9a_chong_lan_SK_ID_PREV"]["chi_POS"] + K["K9a_chong_lan_SK_ID_PREV"]["ca_hai"]
       == K["K3_cardinality"]["POS_CASH_balance.SK_ID_PREV_phan_biet"]
       and K["K9b_chong_lan_SK_ID_CURR"]["chi_CARD"] + K["K9b_chong_lan_SK_ID_CURR"]["ca_hai"]
       == K["K3_cardinality"]["credit_card_balance.SK_ID_CURR_phan_biet"])
    ck("L3.16 join registry RONG va khai bao tuong minh",
       K["join_registry"] == [] and "RONG" in K["join_registry_ghi_chu"])
    ck("L3.17 cam bat bien tuong duong",
       "KHONG ap dung" in d["bat_bien_da_bo"] and "CAM" in d["bat_bien_da_bo"])
    ck("L3.18 G1 loai tru dung metadata",
       set(ep["G"]["g1_loai_tru"]["cot"]) == set(RAW_FILE_SPECS[F_POS].key_columns)
       and set(ec["G"]["g1_loai_tru"]["cot"]) == set(RAW_FILE_SPECS[F_CARD].key_columns),
       f"pos={ep['G']['g1_loai_tru']['cot']} card={ec['G']['g1_loai_tru']['cot']}")
    ck("L3.19 G1 khong chua cot khoa",
       all(m["cot"] not in RAW_FILE_SPECS[F_POS].key_columns
           for m in ep["G"]["muc"] if m["quy_tac"] == "G1")
       and all(m["cot"] not in RAW_FILE_SPECS[F_CARD].key_columns
               for m in ec["G"]["muc"] if m["quy_tac"] == "G1"))
    ck("L3.20 chan doan chuoi thang khai structural",
       all(ev["chan_doan_lien_tuc"][t]["purpose"] == "structural"
           and ev["chan_doan_lien_tuc"][t]["output_purpose"] == "integrity_check"
           for t in ("POS_CASH_balance", "credit_card_balance")))
    ck("L3.21 mien MONTHS_BALANCE -96..-1 lien tuc o ca hai bang",
       all(ev["mien_thang"][t]["min"] == -96 and ev["mien_thang"][t]["max"] == -1
           and ev["mien_thang"][t]["so_gia_tri_phan_biet"] == 96
           and ev["mien_thang"][t]["lien_tuc"]
           for t in ("POS_CASH_balance", "credit_card_balance")))
    ck("L3.22 nam kiem chong cast mu DT1-DT5 deu dat",
       all(dt_tat_ca_dat(ev["dtype_kiem"][t])
           for t in ("POS_CASH_balance", "credit_card_balance")))

    # ---------------- LAYER 4 - 30 gate ----------------
    so_bang, lech = kc.kiem_bang_markdown(md)
    ck("L4.1 bang Markdown khong lech o", lech == 0, f"{so_bang} bang, {lech} lech")
    ck("L4.2 khong ky tu dieu khien", kc.ky_tu_dieu_khien(md) == 0)
    treo = kc.anchor_treo(md)
    ck("L4.3 anchor khong treo", not treo, str(treo))
    ck("L4.4 anomaly du 5 truong + handoff",
       all(all(f in m for f in ("loai", "cot", "bang_chung", "so_ban_ghi", "ty_le", "handoff"))
           and m["handoff"].startswith("handoff for")
           for e in (ep, ec) for m in e["G"]["muc"]))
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
       md.index("## 1. Hạt dữ liệu") < md.index("## 2. Cột chung"))
    # Chuan hoa khoang trang truoc khi tim chuoi: van ban Markdown ngat dong tu do,
    # nen mot cau co the bi cat giua chung. Tim chuoi tho se bao dong sai.
    md_phang = " ".join(md.split())
    ck("L4.10 cau cam gop SK_DPD", CAU_CAM_GOP_DPD in md_phang)
    ck("L4.11 cau cam nguong qua han", CAU_CAM_NGUONG_DPD in md_phang)
    ck("L4.12 cau cam gop hai bang", CAU_CAM_GOP_HAI_BANG in md_phang)
    ck("L4.13 cau ve cot dem ky", CAU_COT_DEM_KY in md_phang)
    ck("L4.14 cau 1 dong khac 1 customer-month", CAU_CUSTOMER_MONTH in md_phang)
    ck("L4.15 so cot chung viet dung", CAU_COT_CHUNG in md_phang)
    ck("L4.16 AMT_RECIVABLE giu nguyen cach viet nguon",
       "AMT_RECIVABLE" in md and "AMT_RECIVABLE" in ec["A"]["cot_theo_thu_tu"])
    # Bao cao liet ke moi bang mot muc rieng, tieu de co TEN BANG dung truoc ten
    # cot. Kiem su hien dien cua ca hai tieu de, va kiem tap gia tri hai bang
    # duoc giu rieng trong evidence - KHONG kiem bang cach dem chuoi con, vi
    # chuoi con nam trong chinh tieu de da co tien to.
    ck("L4.17 NAME_CONTRACT_STATUS liet ke rieng hai bang",
       all(f"**`{t}` · `NAME_CONTRACT_STATUS`** — cardinality" in md_phang
           for t in ("POS_CASH_balance", "credit_card_balance"))
       and ep["E"]["NAME_CONTRACT_STATUS"]["tan_so_day_du"]
       is not ec["E"]["NAME_CONTRACT_STATUS"]["tan_so_day_du"])
    ck("L4.18 dung 13 figure",
       len(ev["figure_inventory"]) == 13
       and ev["figure_inventory"] == sorted(f"{x}.png" for x in FIGURE_INVENTORY),
       str(len(ev["figure_inventory"])))
    figs = sorted(x.name for x in p["figures"].glob("*.png"))
    ck("L4.19 figure tren dia khop evidence", figs == ev["figure_inventory"], str(len(figs)))
    ck("L4.20 moi figure duoc bao cao tham chieu", all(x in md for x in figs))
    ck("L4.21 khong ket luan thoi gian", "STEP 1.6" in md and "STEP 1.7" in md)
    # Doan tuyen bo ranh gioi liet ke chinh nhung thu KHONG lam, nen no chua cac
    # tu bi quet. Bo doan do ra truoc khi quet phan van ban con lai.
    md_khong_ranh_gioi = md.replace(CAU_THAO_TAC_KHONG_LAM, "")
    ck("L4.22 khong WOE/IV/Gini/MI/bad rate/TARGET",
       not re.search(r"\bWOE\b|\bIV\b|\bGini\b|\bMI\b|bad rate", md_khong_ranh_gioi)
       and config.TARGET_COLUMN not in ep["A"]["cot_theo_thu_tu"]
       and config.TARGET_COLUMN not in ec["A"]["cot_theo_thu_tu"])
    ck("L4.23 so kieu Viet", kc.so(ep["A"]["so_dong"]) in md)
    ck("L4.24 report khop evidence",
       kc.so(d["K8a_POS_CASH_balance"]) in md and kc.so(d["K8b_credit_card_balance"]) in md
       and kc.so(ec["A"]["so_dong"]) in md)
    ck("L4.25 evidence tach hai bang, khong tron",
       set(ev["bang"].keys()) == {"POS_CASH_balance", "credit_card_balance"})
    ck("L4.26 khong phep noi pandas, nhat quan join registry rong",
       ev["ast"]["so_loi_goi_merge_script"] == 0
       and ev["ast"]["so_loi_goi_merge_module_chung"] == 0
       and K["join_registry"] == [],
       f"script={ev['ast']['so_loi_goi_merge_script']}")
    ck("L4.27 AST liet ke groupby de tham dinh sau chieu",
       isinstance(ev["ast"]["loi_goi_groupby"], list) and "ghi_chu" in ev["ast"])
    ck("L4.28 khong thay NaN bang 0", not ev["ast"]["thay_nan_bang_0"]["hit"],
       str(ev["ast"]["thay_nan_bang_0"]["hit"]))
    # CAU_TUONG_THICH chua chinh cum "chứng minh" trong menh de phu dinh cua no.
    # Bo cau do ra truoc khi quet phan con lai, neu khong gate se tu khop cau bat
    # buoc cua chinh minh.
    md_ngoai_cau_tuong_thich = md_phang.replace(CAU_TUONG_THICH, "")
    ck("L4.29 ngon ngu bang chung dung tuong thich voi",
       CAU_TUONG_THICH in md_phang and "chứng minh" not in md_ngoai_cau_tuong_thich)
    ck("L4.30 dtype evidence phan anh thuc te",
       ep["A"]["dtype"]["NAME_CONTRACT_STATUS"] == "category"
       and ec["A"]["dtype"]["NAME_CONTRACT_STATUS"] == "category"
       and ep["A"]["dtype"]["MONTHS_BALANCE"] == "int8"
       and ec["A"]["dtype"]["MONTHS_BALANCE"] == "int8")

    rong = sum(1 for _, ok, _ in ket if not ok)
    for ten, ok, ct in ket:
        print(f"  {'PASS' if ok else 'FAIL'}  {ten}" + (f"   [{ct}]" if ct and not ok else ""))
    print(f"\n{len(ket) - rong}/{len(ket)} PASS  (62 gate dinh nghia, {len(ket)} lan chay)")
    return 1 if rong else 0


def main() -> int:
    ap = argparse.ArgumentParser(
        description="STEP 1.5 - khao sat POS_CASH_balance + credit_card_balance")
    ap.add_argument("mode", choices=["build", "validate"])
    ap.add_argument("--out-dir", type=Path, default=None)
    ns = ap.parse_args()
    if ns.mode == "build":
        build(ns.out_dir)
        return 0
    return validate(ns.out_dir)


if __name__ == "__main__":
    raise SystemExit(main())
