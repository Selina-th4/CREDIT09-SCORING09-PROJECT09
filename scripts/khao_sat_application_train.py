"""STEP 1.2 - Khao sat mo ta application_train.csv.

Hop dong thuc thi: plans/260925-roadmap-phase-0-10/hop-dong-thuc-thi-step-1-2.md

Script nay sinh ra ba thu, tat ca deu la BUILD OUTPUT:

    docs/evidence/01-khao-sat-application-train/evidence.json   nguon chan ly cua moi con so
    docs/evidence/01-khao-sat-application-train/figures/*.png   12 figure co dinh
    docs/01-khao-sat-application-train.md                       bao cao, render TU evidence

DETERMINISM. Noi dung report va evidence la ham thuan cua
(raw bytes, script bytes, phien ban thu vien, NGAY_LAP).
Khong doc dong ho, khong doc ten may, khong doc thu muc lam viec.
Khong import datetime / time / random / uuid / os / socket / getpass.

Chay:
    .venv/bin/python scripts/khao_sat_application_train.py build
    .venv/bin/python scripts/khao_sat_application_train.py validate
    .venv/bin/python scripts/khao_sat_application_train.py build --out-dir <thu-muc-tam>
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import config  # noqa: E402
from src.loading import (  # noqa: E402
    RAW_FILE_SPECS,
    TARGET_CLASS_COUNTS,
    TARGET_POSITIVE_RATE,
    sha256_of,
    verify_raw_data,
)
from src.paths import DATA_RAW, DOCS_DIR, PROJECT_ROOT  # noqa: E402

# --------------------------------------------------------------------------
# Build input. KHONG phai dong ho.
# --------------------------------------------------------------------------

# Ngay lap tai lieu. Dat bang tay, commit cung script. KHONG BAO GIO dung
# datetime.now(): report phai deterministic, chay lai thang sau van ra file
# giong tung byte. Owner chot 2026-09-27.
NGAY_LAP = "2026-09-27"

# Tham so HIEN THI, khong phai nguong phan tich. Owner chot Q13.
TOP_N_HIEN_THI = 20

# Tham so HIEN THI cho bang bad rate theo bin phan vi. Ranh gioi bin la phan vi
# cua chinh cot; KHONG duoc tai su dung lam ranh gioi binning o PHASE 2.
SO_BIN_PHAN_VI = 10

# So gia tri phan biet lay o moi dau, cho bang extreme-value descriptive.
K_DAU_MUT = 5

PHAN_VI = (1, 5, 25, 50, 75, 95, 99)

# --------------------------------------------------------------------------
# FIXED FIGURE INVENTORY - Owner duyet trong Contract muc 13.B5.
# KHONG them, KHONG bot, KHONG chon theo ranking cua du lieu.
# --------------------------------------------------------------------------

COT_TIEN = ("AMT_INCOME_TOTAL", "AMT_CREDIT", "AMT_ANNUITY")
COT_DAYS = ("DAYS_BIRTH", "DAYS_EMPLOYED")
COT_EXT = ("EXT_SOURCE_1", "EXT_SOURCE_2", "EXT_SOURCE_3")
COT_CAN_HO = ("APARTMENTS_AVG", "APARTMENTS_MODE", "APARTMENTS_MEDI")
COT_FLAG_DOC = tuple(f"FLAG_DOCUMENT_{i}" for i in range(2, 22))
COT_HANG_MUC_5 = (
    "NAME_CONTRACT_TYPE",
    "CODE_GENDER",
    "NAME_EDUCATION_TYPE",
    "NAME_FAMILY_STATUS",
    "NAME_INCOME_TYPE",
)
COT_BIN_SO = COT_TIEN + COT_DAYS + COT_EXT

FIGURE_INVENTORY = (
    ("01-target-distribution", "Phan bo TARGET", ("TARGET",)),
    ("02-missingness-all", "Ty le missing, toan bo 122 cot", ()),
    ("03-missingness-top20", f"Top {TOP_N_HIEN_THI} cot missing cao nhat", ()),
    ("04-missing-per-row", "Phan bo so cot missing tren moi dong", ()),
    ("05-money-variables", "Ba bien tien", COT_TIEN),
    ("06-days-variables", "Hai bien DAYS", COT_DAYS),
    ("07-ext-source", "Ba diem ngoai", COT_EXT),
    ("08-apartments-avg-mode-medi", "Mot dai dien khoi nha o", COT_CAN_HO),
    ("09-flag-document", "Ty le bat cua 20 co tai lieu", COT_FLAG_DOC),
    ("10-categorical-five", "Nam bien hang muc co dinh", COT_HANG_MUC_5),
    ("11-bad-rate-categorical", "Bad rate theo hang muc", COT_HANG_MUC_5),
    ("12-bad-rate-numeric-bins", "Bad rate theo bin phan vi", COT_BIN_SO),
)

# Token hang muc bat thuong can quet - quy tac G4 cua Contract.
TOKEN_QUET = ("XNA", "XAP", "UNKNOWN", "OTHER")

TU_BI_CAM = ("data error", "invalid", "should be removed", "should be fixed", "outlier")

# --------------------------------------------------------------------------
# Duong dan
# --------------------------------------------------------------------------

TEN_TAI_LIEU = "01-khao-sat-application-train"
RAW_FILE = DATA_RAW / config.APPLICATION_TABLE


def duong_dan(out_dir: Path | None) -> dict[str, Path]:
    docs = DOCS_DIR if out_dir is None else out_dir / "docs"
    ev_dir = docs / "evidence" / TEN_TAI_LIEU
    return {
        "report": docs / f"{TEN_TAI_LIEU}.md",
        "evidence_dir": ev_dir,
        "evidence": ev_dir / "evidence.json",
        "figures": ev_dir / "figures",
    }


def tuong_doi(p: Path) -> str:
    """Duong dan tuong doi voi goc du an. Khong bao gio ghi duong dan tuyet doi."""
    return p.resolve().relative_to(PROJECT_ROOT).as_posix()


# --------------------------------------------------------------------------
# Tien ich so va chuoi
# --------------------------------------------------------------------------


def _py(x):
    """Doi scalar numpy sang python, NaN sang None. JSON khong co NaN hop le."""
    if x is None:
        return None
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        f = float(x)
        return None if not np.isfinite(f) else f
    if isinstance(x, (np.bool_,)):
        return bool(x)
    if isinstance(x, float):
        return None if not np.isfinite(x) else x
    return x


def so(n) -> str:
    """307511 -> '307.511'. Quy uoc so kieu Viet, Owner chot Q12."""
    if n is None:
        return "—"
    return f"{int(n):,}".replace(",", ".")


def thap(x, nd: int = 4) -> str:
    """0.080729 -> '0,0807'. Dau phay thap phan kieu Viet."""
    if x is None:
        return "—"
    return f"{float(x):.{nd}f}".replace(".", ",")


def pct(x, nd: int = 2) -> str:
    """0.080729 -> '8,07 %'."""
    if x is None:
        return "—"
    return f"{float(x) * 100:.{nd}f}".replace(".", ",") + " %"


_KY_TU_XUONG_DONG = {"\u0085", " ", " ", "\n", "\r", "\v", "\f"}


def esc(v) -> str:
    """Escape gia tri truoc khi chen vao o bang Markdown.

    Hai bai hoc tu STEP 1.1: ky tu '|' lam vo bang, va U+0085 cat dong giua chung.
    Chuan hoa ky tu xuong dong CHI o tang hien thi.
    """
    if v is None:
        return "—"
    s = str(v)
    for c in _KY_TU_XUONG_DONG:
        s = s.replace(c, " ")
    s = "".join(" " if unicodedata.category(c) in ("Cc", "Cf") else c for c in s)
    return s.replace("|", "\\|").strip()


def code(v) -> str:
    return f"`{esc(v)}`"


# --------------------------------------------------------------------------
# Tu dien du lieu - nguon semantic
# --------------------------------------------------------------------------


def nap_mo_ta() -> dict[str, str]:
    """Mo ta chinh thuc tung cot cua application_train, tu tu dien da sinh o STEP 1.1."""
    p = DOCS_DIR / "tu-dien-du-lieu.md"
    mo_ta: dict[str, str] = {}
    trong_muc = False
    for line in p.read_text(encoding="utf-8").split("\n"):
        if line.startswith("### 7.1."):
            trong_muc = True
            continue
        if trong_muc and line.startswith("### "):
            break
        if trong_muc and line.startswith("| `application_train.csv` |"):
            o = line.split("|")
            if len(o) >= 5:
                ten = o[2].strip().strip("`")
                mo_ta[ten] = o[3].strip()
    return mo_ta


# --------------------------------------------------------------------------
# Tinh toan A - H
# --------------------------------------------------------------------------


def nhom_a(df: pd.DataFrame) -> dict:
    cols = list(df.columns)
    dtypes = {c: str(df[c].dtype) for c in cols}
    dem_dtype: dict[str, int] = {}
    for d in dtypes.values():
        dem_dtype[d] = dem_dtype.get(d, 0) + 1
    return {
        "so_dong": int(len(df)),
        "so_cot": int(len(cols)),
        "cot_theo_thu_tu": cols,
        "dtype": dtypes,
        "dem_theo_dtype": {k: dem_dtype[k] for k in sorted(dem_dtype)},
        "nunique_bo_nan": {c: int(df[c].nunique(dropna=True)) for c in cols},
        "nunique_ke_nan": {c: int(df[c].nunique(dropna=False)) for c in cols},
        "co_nan": {c: bool(df[c].isna().any()) for c in cols},
    }


def nhom_b(df: pd.DataFrame) -> dict:
    t = df[config.TARGET_COLUMN]
    vc = t.value_counts(dropna=False)
    c0, c1 = int(vc.get(0, 0)), int(vc.get(1, 0))
    n = int(len(df))
    ngoai = sorted(str(v) for v in set(t.dropna().unique()) - {0, 1})
    return {
        "mien_gia_tri": sorted(int(v) for v in t.dropna().unique()),
        "lop_0": c0,
        "lop_1": c1,
        "ty_le_lop_0": c0 / n,
        "ty_le_lop_1": c1 / n,
        "ty_le_mat_can_bang": c0 / c1 if c1 else None,
        "so_nan": int(t.isna().sum()),
        "gia_tri_ngoai_0_1": ngoai,
        "accuracy_du_bao_hang_lop_0": c0 / n,
    }


def nhom_c(df: pd.DataFrame) -> dict:
    n = int(len(df))
    miss = {c: int(df[c].isna().sum()) for c in df.columns}
    rate = {c: miss[c] / n for c in df.columns}
    xep_hang = sorted(df.columns, key=lambda c: (-rate[c], c))
    nhom_cung_ty_le: dict[str, list[str]] = {}
    for c in df.columns:
        if miss[c] > 0:
            nhom_cung_ty_le.setdefault(str(miss[c]), []).append(c)
    cung = {k: sorted(v) for k, v in sorted(nhom_cung_ty_le.items()) if len(v) > 1}
    per_row = df.isna().sum(axis=1)
    pr = per_row.value_counts().sort_index()
    return {
        "so_missing": miss,
        "ty_le_missing": rate,
        "xep_hang_giam_dan": xep_hang,
        "so_cot_khong_missing": int(sum(1 for c in df.columns if miss[c] == 0)),
        "nhom_cot_cung_so_missing": cung,
        "phan_bo_so_cot_missing_moi_dong": {str(int(k)): int(v) for k, v in pr.items()},
        "so_dong_khong_missing_cot_nao": int((per_row == 0).sum()),
        "tong_kiem_tra": {c: miss[c] + int(df[c].notna().sum()) for c in df.columns},
    }


def nhom_d(df: pd.DataFrame, cot_so: list[str]) -> dict:
    out: dict[str, dict] = {}
    for c in cot_so:
        s = df[c].dropna()
        if len(s) == 0:
            out[c] = {"count": 0}
            continue
        q = {str(p): _py(np.percentile(s, p)) for p in PHAN_VI}
        distinct = np.sort(s.unique())
        vc = s.value_counts()
        mode_val = _py(vc.index[0])
        out[c] = {
            "count": int(len(s)),
            "min": _py(s.min()),
            "max": _py(s.max()),
            "mean": _py(s.mean()),
            "median": _py(s.median()),
            "std_ddof1": _py(s.std(ddof=1)) if len(s) > 1 else None,
            "phan_vi": q,
            "so_bang_0": int((s == 0).sum()),
            "ty_le_bang_0": float((s == 0).sum() / len(s)),
            "so_am": int((s < 0).sum()),
            "ty_le_am": float((s < 0).sum() / len(s)),
            "skewness": _py(s.skew()),
            "k_nho_nhat": [_py(v) for v in distinct[:K_DAU_MUT]],
            "k_lon_nhat": [_py(v) for v in distinct[-K_DAU_MUT:]],
            "mode": mode_val,
            "mode_tan_so": int(vc.iloc[0]),
            "mode_ty_le": float(vc.iloc[0] / len(s)),
        }
    return out


def nhom_e(df: pd.DataFrame, cot_obj: list[str]) -> dict:
    n = int(len(df))
    out: dict[str, dict] = {}
    for c in cot_obj:
        s = df[c]
        vc = s.value_counts(dropna=True)
        # Sort thu cap theo ten hang muc de pha the deterministic.
        items = sorted(((str(k), int(v)) for k, v in vc.items()), key=lambda kv: (-kv[1], kv[0]))
        out[c] = {
            "cardinality": int(s.nunique(dropna=True)),
            "so_nan": int(s.isna().sum()),
            "ty_le_nan": float(s.isna().sum() / n),
            "day_du": len(items) <= TOP_N_HIEN_THI,
            "tan_so": [
                {"hang_muc": k, "so": v, "ty_le": v / int(s.notna().sum())}
                for k, v in items[:TOP_N_HIEN_THI]
            ],
            "tong_tan_so_tat_ca": int(vc.sum()),
            "so_hang_muc_tan_so_1": int((vc == 1).sum()),
        }
    return out


def nhom_f(df: pd.DataFrame) -> dict:
    idc = config.ID_COLUMN
    khac_id = [c for c in df.columns if c != idc]
    return {
        "trung_lap_toan_bo": int(df.duplicated(keep=False).sum()),
        "trung_lap_bo_id": int(df.duplicated(subset=khac_id, keep=False).sum()),
        "id_phan_biet": int(df[idc].nunique(dropna=True)),
        "id_trung_lap": int(df[idc].duplicated(keep=False).sum()),
        "id_nan": int(df[idc].isna().sum()),
        "khoa_duy_nhat": bool(df[idc].nunique(dropna=True) == len(df) and df[idc].isna().sum() == 0),
        "id_dtype": str(df[idc].dtype),
        "id_min": _py(df[idc].min()),
        "id_max": _py(df[idc].max()),
    }


def nhom_g(df: pd.DataFrame, a: dict, c: dict, d: dict, e: dict, mo_ta: dict) -> dict:
    """Anomaly inventory. Moi muc du 5 truong, khong muc nao co phan quyet."""
    muc: list[dict] = []
    n = int(len(df))

    def them(loai, cot, bang_chung, so_ban_ghi, ty_le, handoff, extra=None):
        ban_ghi = {
            "loai": loai,
            "cot": cot,
            "bang_chung": bang_chung,
            "so_ban_ghi": so_ban_ghi,
            "ty_le": ty_le,
            "handoff": handoff,
            "quy_tac": loai.split(" ")[0],
        }
        if extra:
            ban_ghi.update(extra)
        muc.append(ban_ghi)

    # ----------------------------------------------------------------------
    # G1 - HEURISTIC SCREENING RULE cho candidate sentinel.
    #
    # Kich hoat khi gia tri pho bien nhat cua cot thoa MOT trong bon dieu kien:
    #     mode < p1   |   mode > p99   |   mode == max   |   mode == min
    #
    # Hai dieu kien cuc tri la bat buoc, khong phai tuy chon. Khi mot sentinel
    # chiem hon 1 % so ban ghi, chinh no chiem luon phan vi 99, nen p99 == mode
    # va phep so "mode > p99" that bai dung o bien. Vi du do duoc: DAYS_EMPLOYED
    # co mode = max = p99 = 365243 o 18,01 % so ban ghi. Sentinel cang pho bien,
    # tuc cang dang chu y, thi cang kho bi bat neu chi dua vao phan vi.
    #
    # Khong dung nguong phan tram nao: p1/p99/min/max deu da co san trong nhom D.
    #
    # DAY LA SANG LOC, KHONG PHAI KET LUAN. Mot finding G1 co nghia la
    # "candidate sentinel / candidate anomaly", KHONG co nghia la gia tri do
    # chac chan la sentinel, chac chan bat thuong, hay la loi du lieu. Y nghia
    # ngu nghia cua tung finding chua duoc xac dinh va duoc ban giao xuong sau.
    # ----------------------------------------------------------------------
    # Hai cot co vai tro dac biet bi loai khoi G1. Day la STRUCTURAL EXCLUSION -
    # loai theo vai tro cua cot trong bai toan, KHONG phai loc theo du lieu.
    # Dung hai hang so da co trong config, khong dat tham so moi.
    g1_loai_tru = (config.ID_COLUMN, config.TARGET_COLUMN)
    for col in sorted(d):
        if col in g1_loai_tru:
            continue
        st = d[col]
        if st.get("count", 0) == 0 or st.get("mode") is None:
            continue
        p1, p99 = st["phan_vi"]["1"], st["phan_vi"]["99"]
        if p1 is None or p99 is None:
            continue
        kich_hoat = []
        if st["mode"] < p1:
            kich_hoat.append("mode < p1")
        if st["mode"] > p99:
            kich_hoat.append("mode > p99")
        if st["mode"] == st["max"]:
            kich_hoat.append("mode == max")
        if st["mode"] == st["min"]:
            kich_hoat.append("mode == min")
        if not kich_hoat:
            continue
        them(
            "G1 candidate anomaly - candidate sentinel",
            col,
            f"mode = {st['mode']}; kich hoat boi: {', '.join(kich_hoat)}; "
            f"p1 = {p1}, p99 = {p99}, min = {st['min']}, max = {st['max']}, "
            f"median = {st['median']}",
            st["mode_tan_so"],
            st["mode_ty_le"],
            "handoff for PHASE 2",
            extra={
                "gia_tri": st["mode"],
                "tan_so": st["mode_tan_so"],
                "tan_so_phan_tram": st["mode_ty_le"] * 100,
                "mode": st["mode"],
                "p1": p1,
                "p99": p99,
                "min": st["min"],
                "max": st["max"],
                "median": st["median"],
                "triggered_by": kich_hoat,
                "classification": "candidate sentinel / candidate anomaly",
                "semantic_interpretation": "unresolved - downstream",
                "no_transformation_in_step_1_2": True,
            },
        )

    # G2 - cot co gia tri am. KHONG tu phan loai cai nao hop le:
    # viec do can ngu nghia thoi gian, thuoc STEP 1.6.
    for col in sorted(d):
        if d[col].get("so_am", 0) > 0:
            them(
                "G2 observed anomaly - co gia tri am",
                col,
                f"min = {d[col]['min']}; mo ta chinh thuc: {mo_ta.get(col, 'khong co mo ta')}",
                d[col]["so_am"],
                d[col]["ty_le_am"],
                "handoff for STEP 1.6 va PHASE 2",
            )

    # G3 - ty le gia tri 0 cao. Dung TOP_N_HIEN_THI da duoc Owner duyet lam cua so
    # hien thi, khong dat mot nguong chat luong du lieu moi.
    co_0 = sorted(
        (col for col in d if d[col].get("so_bang_0", 0) > 0),
        key=lambda x: (-d[x]["ty_le_bang_0"], x),
    )[:TOP_N_HIEN_THI]
    for col in co_0:
        them(
            "G3 observed anomaly - ty le gia tri 0 cao",
            col,
            f"ty le 0 = {d[col]['ty_le_bang_0']:.6f}; mo ta: {mo_ta.get(col, 'khong co mo ta')}",
            d[col]["so_bang_0"],
            d[col]["ty_le_bang_0"],
            "handoff for PHASE 2",
        )

    # G4 - hang muc khong co trong mo ta, va cac token can quet.
    for col in sorted(e):
        desc = (mo_ta.get(col) or "").upper()
        for row in e[col]["tan_so"]:
            hm = row["hang_muc"]
            hoa = hm.upper().strip()
            la_token = hoa in TOKEN_QUET
            rong = hm.strip() == ""
            khong_trong_mo_ta = hoa not in desc
            if la_token or rong or khong_trong_mo_ta:
                ly_do = []
                if la_token:
                    ly_do.append("khop token can quet")
                if rong:
                    ly_do.append("chuoi rong hoac chi gom dau cach")
                if khong_trong_mo_ta:
                    ly_do.append("khong xuat hien trong mo ta chinh thuc")
                them(
                    "G4 candidate anomaly - hang muc lech voi mo ta",
                    col,
                    f"hang muc {hm!r}: " + "; ".join(ly_do),
                    row["so"],
                    row["so"] / n,
                    "handoff for PHASE 2",
                )

    # G5 - ky tu dieu khien trong gia tri hang muc.
    for col in sorted(e):
        xau = []
        for v in df[col].dropna().unique():
            s = str(v)
            if any(ch in _KY_TU_XUONG_DONG for ch in s) or any(
                unicodedata.category(ch) in ("Cc", "Cf") for ch in s
            ):
                xau.append(s)
        if xau:
            them(
                "G5 observed anomaly - ky tu dieu khien trong gia tri",
                col,
                f"{len(xau)} gia tri chua ky tu dieu khien hoac xuong dong Unicode",
                int(df[col].isin(xau).sum()),
                float(df[col].isin(xau).sum() / n),
                "handoff for PHASE 2",
            )

    # G6 - cot chi co dung mot gia tri phan biet.
    for col in a["cot_theo_thu_tu"]:
        if a["nunique_bo_nan"][col] == 1:
            them(
                "G6 observed anomaly - cot hang",
                col,
                "chi co dung 1 gia tri phan biet tren toan bo bang",
                n,
                1.0,
                "handoff for PHASE 2",
            )

    # G7 - cot missing 100 %.
    for col in a["cot_theo_thu_tu"]:
        if c["ty_le_missing"][col] == 1.0:
            them(
                "G7 observed anomaly - cot rong hoan toan",
                col,
                "ty le missing = 100 %",
                c["so_missing"][col],
                1.0,
                "handoff for PHASE 2",
            )

    return {
        "muc": muc,
        "so_muc": len(muc),
        "g1_ban_chat": (
            "HEURISTIC SCREENING RULE. Mot finding G1 la candidate sentinel / candidate "
            "anomaly, KHONG phai ket luan rang gia tri do la sentinel, la bat thuong, hay "
            "la loi du lieu. Y nghia ngu nghia chua duoc xac dinh va duoc ban giao xuong sau."
        ),
        "g1_dieu_kien": ["mode < p1", "mode > p99", "mode == max", "mode == min"],
        "g1_loai_tru": {
            "ban_chat": (
                "STRUCTURAL EXCLUSION - loai theo vai tro cua cot trong bai toan, KHONG phai "
                "loc theo du lieu. Dung hang so da co trong config, khong dat tham so moi."
            ),
            "cot": [
                {
                    "ten": config.ID_COLUMN,
                    "ly_do": (
                        "Cot dinh danh, khong phai bien phan phoi de sang loc sentinel. Moi "
                        "gia tri xuat hien dung mot lan nen mode chi la ID nho nhat."
                    ),
                },
                {
                    "ten": config.TARGET_COLUMN,
                    "ly_do": (
                        "Bien muc tieu. La nhan, khong phai ung vien predictor, khong thuoc "
                        "tap feature duoc sang loc."
                    ),
                },
            ],
        },
        "g1_han_che_phuong_phap": [
            (
                "Sentinel nam GIUA dai gia tri ma khong phai cuc tri thi bon dieu kien tren "
                "khong bat duoc. Mot cach xu ly kha di - tinh lai p1/p99 sau khi loai gia tri "
                "mode, de moc tham chieu khong bi chinh sentinel keo lech - KHONG duoc hien "
                "thuc hoa o STEP 1.2 vi no lam tang manh so finding tren cac cot nhieu gia tri "
                "0 hop le. Ghi lai nhu cau hoi mo, khong phai viec da lam."
            ),
            (
                "Hai nhanh cuc tri co failure mode tren bien NHI PHAN va bien BI CHAN. Voi cot "
                "chi nhan {0, 1} ma 0 chiem da so thi mode == min la he qua hien nhien cua mien "
                "gia tri, khong phai tin hieu sentinel; dieu tuong tu xay ra voi cac cot dem "
                "chan duoi o 0. Hau qua quan sat duoc: phan lon finding G1 roi vao nhom nay, con "
                "tin hieu that thi lan giua. Day la HAN CHE PHUONG PHAP da duoc ghi nhan, KHONG "
                "duoc sua bang cach them dieu kien vao quy tac trong STEP 1.2. Vi du mot huong "
                "da can nhac va BI TU CHOI o day: chi ap hai nhanh cuc tri cho cot co hon hai "
                "gia tri phan biet - no khong giai quyet duoc ngu nghia cua bien dem bi chan, va "
                "se la mot lan va quy tac theo du lieu nua trong cung mot checkpoint. De xuat "
                "rieng cho Owner quyet dinh sau."
            ),
        ],
        "g8_trang_thai": (
            "KHONG AP DUNG trong lan chay nay: tu dien chinh thuc khong khai bao quan he "
            "cong/tru giua cac cot duoi dang may doc duoc, nen khong co quan he nao de kiem. "
            "Kiem thu cong duoc ban giao cho PHASE 2."
        ),
    }


def nhom_h(df: pd.DataFrame, cot_obj: list[str], base: float) -> dict:
    """Descriptive target association. DESCRIPTIVE ONLY - NON-PARAMETER."""
    t = df[config.TARGET_COLUMN]
    hang_muc: dict[str, list] = {}
    for c in cot_obj:
        g = df.groupby(c, dropna=True, observed=True)[config.TARGET_COLUMN].agg(["count", "sum"])
        rows = sorted(
            (
                {
                    "hang_muc": str(k),
                    "mau_so": int(r["count"]),
                    "so_lop_1": int(r["sum"]),
                    "bad_rate": float(r["sum"] / r["count"]) if r["count"] else None,
                }
                for k, r in g.iterrows()
            ),
            key=lambda x: (-x["mau_so"], x["hang_muc"]),
        )
        hang_muc[c] = rows[:TOP_N_HIEN_THI]

    bin_so: dict[str, list] = {}
    for c in COT_BIN_SO:
        s = df[c]
        ok = s.notna()
        if ok.sum() == 0:
            bin_so[c] = []
            continue
        qs = np.linspace(0, 100, SO_BIN_PHAN_VI + 1)
        edges = np.unique(np.percentile(s[ok], qs))
        if len(edges) < 2:
            bin_so[c] = []
            continue
        lab = pd.cut(s[ok], bins=edges, include_lowest=True, duplicates="drop")
        g = t[ok].groupby(lab, observed=True).agg(["count", "sum"])
        bin_so[c] = [
            {
                "bin": str(k),
                "can_duoi": _py(k.left),
                "can_tren": _py(k.right),
                "mau_so": int(r["count"]),
                "so_lop_1": int(r["sum"]),
                "bad_rate": float(r["sum"] / r["count"]) if r["count"] else None,
            }
            for k, r in g.iterrows()
        ]

    return {
        "nhan": "DESCRIPTIVE ONLY - NON-PARAMETER",
        "bad_rate_nen": base,
        "so_bin_phan_vi": SO_BIN_PHAN_VI,
        "theo_hang_muc": hang_muc,
        "theo_bin_phan_vi": bin_so,
    }


# --------------------------------------------------------------------------
# Figure - FIXED INVENTORY, ve TU evidence
# --------------------------------------------------------------------------

MAU = {"c0": "#4C72B0", "c1": "#C44E52", "nen": "#8C8C8C"}


def _luu(fig, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=100, bbox_inches="tight", metadata={"Software": None})
    plt.close(fig)


def _hist(ax, s: pd.Series, ten: str, gioi_han_p99: bool) -> None:
    v = s.dropna()
    if gioi_han_p99 and len(v) > 0:
        hi = np.percentile(v, 99)
        lo = v.min()
        v_ve = v[(v >= lo) & (v <= hi)]
        ax.set_xlabel(f"{ten}\n(khung hien thi toi phan vi 99; duoi tren nam ngoai khung)")
    else:
        v_ve = v
        ax.set_xlabel(ten)
    ax.hist(v_ve, bins=50, color=MAU["c0"])
    ax.set_ylabel("So ho so")


def ve_figures(df: pd.DataFrame, ev: dict, fdir: Path) -> list[str]:
    fdir.mkdir(parents=True, exist_ok=True)
    a, c, e, h = ev["A"], ev["C"], ev["E"], ev["H"]
    base = ev["B"]["ty_le_lop_1"]
    ten_da_ve: list[str] = []

    # 01 - target distribution
    fig, ax = plt.subplots(figsize=(6, 4))
    vals = [ev["B"]["lop_0"], ev["B"]["lop_1"]]
    ax.bar(["TARGET = 0", "TARGET = 1"], vals, color=[MAU["c0"], MAU["c1"]])
    for i, v in enumerate(vals):
        ax.text(i, v, f"{v:,}\n{v / sum(vals) * 100:.2f}%", ha="center", va="bottom")
    ax.set_ylabel("So ho so")
    ax.set_title("Phan bo TARGET")
    _luu(fig, fdir / "01-target-distribution.png")
    ten_da_ve.append("01-target-distribution.png")

    # 02 - missingness all 122
    fig, ax = plt.subplots(figsize=(12, 4))
    xh = c["xep_hang_giam_dan"]
    ax.bar(range(len(xh)), [c["ty_le_missing"][k] * 100 for k in xh], color=MAU["c0"], width=1.0)
    ax.set_xlabel(f"{len(xh)} cot, sap xep theo ty le missing giam dan")
    ax.set_ylabel("Ty le missing (%)")
    ax.set_title("Ty le missing - toan bo cot")
    _luu(fig, fdir / "02-missingness-all.png")
    ten_da_ve.append("02-missingness-all.png")

    # 03 - top 20 missingness
    fig, ax = plt.subplots(figsize=(8, 6))
    top = xh[:TOP_N_HIEN_THI]
    ax.barh(range(len(top)), [c["ty_le_missing"][k] * 100 for k in top], color=MAU["c0"])
    ax.set_yticks(range(len(top)))
    ax.set_yticklabels(top, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("Ty le missing (%)")
    ax.set_title(f"Top {TOP_N_HIEN_THI} cot missing cao nhat")
    _luu(fig, fdir / "03-missingness-top20.png")
    ten_da_ve.append("03-missingness-top20.png")

    # 04 - missing per row
    fig, ax = plt.subplots(figsize=(8, 4))
    pb = c["phan_bo_so_cot_missing_moi_dong"]
    ks = sorted(int(k) for k in pb)
    ax.bar(ks, [pb[str(k)] for k in ks], color=MAU["c0"])
    ax.set_xlabel("So cot missing tren mot dong")
    ax.set_ylabel("So ho so")
    ax.set_title("Phan bo so cot missing moi dong")
    _luu(fig, fdir / "04-missing-per-row.png")
    ten_da_ve.append("04-missing-per-row.png")

    # 05 / 06 / 07 / 08 - histogram nhom cot co dinh
    for ten_file, cols, gh in (
        ("05-money-variables.png", COT_TIEN, True),
        ("06-days-variables.png", COT_DAYS, False),
        ("07-ext-source.png", COT_EXT, False),
        ("08-apartments-avg-mode-medi.png", COT_CAN_HO, False),
    ):
        fig, axes = plt.subplots(1, len(cols), figsize=(5 * len(cols), 4))
        axes = np.atleast_1d(axes)
        for ax, col in zip(axes, cols):
            _hist(ax, df[col], col, gh)
        fig.suptitle(ten_file.rsplit(".", 1)[0])
        _luu(fig, fdir / ten_file)
        ten_da_ve.append(ten_file)

    # 09 - flag document
    fig, ax = plt.subplots(figsize=(10, 4))
    ty_le = [float(df[col].mean()) * 100 for col in COT_FLAG_DOC]
    ax.bar(range(len(COT_FLAG_DOC)), ty_le, color=MAU["c0"])
    ax.set_xticks(range(len(COT_FLAG_DOC)))
    ax.set_xticklabels([c.replace("FLAG_DOCUMENT_", "") for c in COT_FLAG_DOC])
    ax.set_xlabel("FLAG_DOCUMENT_n")
    ax.set_ylabel("Ty le bat (%)")
    ax.set_title("Ty le bat cua 20 co tai lieu")
    _luu(fig, fdir / "09-flag-document.png")
    ten_da_ve.append("09-flag-document.png")

    # 10 - nam bien hang muc
    fig, axes = plt.subplots(1, 5, figsize=(24, 4.5))
    for ax, col in zip(axes, COT_HANG_MUC_5):
        rows = e[col]["tan_so"]
        ax.barh(range(len(rows)), [r["so"] for r in rows], color=MAU["c0"])
        ax.set_yticks(range(len(rows)))
        ax.set_yticklabels([r["hang_muc"][:24] for r in rows], fontsize=7)
        ax.invert_yaxis()
        tt = col + ("\n(fairness-only, khong phai model feature)" if col == "CODE_GENDER" else "")
        ax.set_title(tt, fontsize=9)
        ax.set_xlabel("So ho so")
    _luu(fig, fdir / "10-categorical-five.png")
    ten_da_ve.append("10-categorical-five.png")

    # 11 - bad rate theo hang muc
    fig, axes = plt.subplots(1, 5, figsize=(24, 4.5))
    for ax, col in zip(axes, COT_HANG_MUC_5):
        rows = h["theo_hang_muc"][col]
        ax.barh(range(len(rows)), [r["bad_rate"] * 100 for r in rows], color=MAU["c1"])
        ax.set_yticks(range(len(rows)))
        ax.set_yticklabels([r["hang_muc"][:24] for r in rows], fontsize=7)
        ax.invert_yaxis()
        ax.axvline(base * 100, color=MAU["nen"], linestyle="--", label="bad rate nen")
        tt = col + ("\n(fairness-only, khong phai model feature)" if col == "CODE_GENDER" else "")
        ax.set_title(tt, fontsize=9)
        ax.set_xlabel("Bad rate (%)")
        ax.legend(fontsize=7)
    fig.suptitle("DESCRIPTIVE ONLY - NON-PARAMETER | association != leakage", fontsize=10)
    _luu(fig, fdir / "11-bad-rate-categorical.png")
    ten_da_ve.append("11-bad-rate-categorical.png")

    # 12 - bad rate theo bin phan vi
    fig, axes = plt.subplots(2, 4, figsize=(20, 8))
    for ax, col in zip(axes.ravel(), COT_BIN_SO):
        rows = h["theo_bin_phan_vi"][col]
        ax.plot(range(len(rows)), [r["bad_rate"] * 100 for r in rows], marker="o", color=MAU["c1"])
        ax.axhline(base * 100, color=MAU["nen"], linestyle="--")
        ax.set_title(col, fontsize=9)
        ax.set_xlabel(f"bin phan vi (1..{len(rows)})")
        ax.set_ylabel("Bad rate (%)")
    fig.suptitle("DESCRIPTIVE ONLY - NON-PARAMETER | association != leakage", fontsize=10)
    _luu(fig, fdir / "12-bad-rate-numeric-bins.png")
    ten_da_ve.append("12-bad-rate-numeric-bins.png")

    return ten_da_ve


# --------------------------------------------------------------------------
# Render bao cao TU evidence
# --------------------------------------------------------------------------


def render(ev: dict, mo_ta: dict) -> str:
    a, b, c, d, e, f, g, h = (ev[k] for k in "ABCDEFGH")
    p = ev["provenance"]
    L: list[str] = []
    w = L.append

    w("# Khảo sát `application_train` — STEP 1.2")
    w("")
    w(f"**Ngày lập:** {NGAY_LAP}")
    w("**PHASE 1 · STEP 1.2** — Target, Missingness, Distribution & Anomaly Inventory")
    w("**Hợp đồng thực thi:** "
      "[`hop-dong-thuc-thi-step-1-2.md`](../plans/260925-roadmap-phase-0-10/hop-dong-thuc-thi-step-1-2.md)")
    w("")
    w("> ## Tài liệu này là QUAN SÁT MÔ TẢ — `NON-PARAMETER`")
    w(">")
    w("> **Không một con số nào trong đây là tham số tiền xử lý.** Mọi thống kê được tính trên")
    w("> **toàn bộ** `application_train`, tức đã bao gồm phần dữ liệu sẽ trở thành **Holdout**.")
    w("> Nếu PHASE 2 lấy một trung vị, một ngưỡng, một ranh giới bin hay một danh sách cột từ tài")
    w("> liệu này làm tham số, **đó là rò rỉ sang Holdout** — vi phạm DEC-028, DEC-029 và nguyên")
    w("> tắc 6 của `docs/00-pham-vi-du-an.md` §11.")
    w(">")
    w("> Tài liệu **không** kết luận rò rỉ (STEP 1.7), **không** định nghĩa cột thời gian")
    w("> (STEP 1.6), **không** đề xuất loại cột, impute, encode hay bất kỳ xử lý nào (PHASE 2).")
    w("")
    w("---")
    w("")

    # Provenance
    w("## 0. Xuất xứ")
    w("")
    w("| Mục | Giá trị |")
    w("|---|---|")
    w(f"| File nguồn | {code(p['raw_file'])} |")
    w(f"| SHA-256 dữ liệu thô | `{p['raw_sha256']}` |")
    w(f"| Script sinh ra tài liệu | {code(p['script_file'])} |")
    w(f"| SHA-256 script | `{p['script_sha256']}` |")
    w(f"| Từ điển ngữ nghĩa | {code(p['dictionary_file'])} |")
    w(f"| `NGAY_LAP` | `{p['NGAY_LAP']}` |")
    w(f"| Python | `{p['python']}` |")
    w(f"| pandas · numpy · matplotlib | `{p['pandas']}` · `{p['numpy']}` · `{p['matplotlib']}` |")
    w(f"| Toàn vẹn 8 file thô | **{p['raw_integrity']}** |")
    w("")
    w("Tài liệu này là **build output**. Chạy lại script trên cùng dữ liệu thô, cùng mã nguồn và")
    w("cùng môi trường cho ra file **giống từng byte**. Không con số nào được gõ tay.")
    w("")
    w("---")
    w("")

    # A
    w("## A. Schema")
    w("")
    w("| Mục | Giá trị |")
    w("|---|---|")
    w(f"| Số dòng | **{so(a['so_dong'])}** |")
    w(f"| Số cột | **{so(a['so_cot'])}** |")
    for k in sorted(a["dem_theo_dtype"]):
        w(f"| Số cột dtype `{k}` | {so(a['dem_theo_dtype'][k])} |")
    w("")
    w("`[OWNER-CHỐT] Q6` Phân nhóm **chỉ theo dtype quan sát được**. Không có semantic taxonomy")
    w("numeric/categorical. **Hệ quả:** 20 cờ `FLAG_DOCUMENT_*` có dtype `int64` nên nằm ở nhóm D và")
    w("nhận đủ min/max/mean/quantile, dù mean của một cờ nhị phân chỉ là tỷ lệ bật. Đó là hệ quả của")
    w("luật phân nhóm, **không** phải phát biểu rằng chúng là biến liên tục.")
    w("")

    # B
    w("## B. Biến mục tiêu")
    w("")
    w("| Mục | Giá trị |")
    w("|---|---|")
    w(f"| Miền giá trị | {', '.join(str(v) for v in b['mien_gia_tri'])} |")
    w(f"| Lớp 0 — không vỡ nợ | **{so(b['lop_0'])}** — {pct(b['ty_le_lop_0'])} |")
    w(f"| Lớp 1 — khó khăn trả nợ | **{so(b['lop_1'])}** — {pct(b['ty_le_lop_1'], 4)} |")
    w(f"| Tỷ lệ mất cân bằng | **1 : {thap(b['ty_le_mat_can_bang'], 2)}** |")
    w(f"| `NaN` trong `TARGET` | {so(b['so_nan'])} |")
    w(f"| Giá trị ngoài `{{0, 1}}` | {len(b['gia_tri_ngoai_0_1'])} |")
    w(f"| Accuracy của bộ dự đoán hằng \"tất cả lớp 0\" | **{pct(b['accuracy_du_bao_hang_lop_0'])}** |")
    w("")
    w("Dòng cuối là lý do **accuracy không dùng được làm chỉ số chính** cho bài toán này. Nó là")
    w("quan sát về dữ liệu, **không** phải kết quả của một model.")
    w("")
    w("![Phân bố TARGET](evidence/01-khao-sat-application-train/figures/01-target-distribution.png)")
    w("")

    # C
    w("## C. Missingness")
    w("")
    w("| Mục | Giá trị |")
    w("|---|---|")
    w(f"| Số cột không có `NaN` | **{so(c['so_cot_khong_missing'])}** / {so(a['so_cot'])} |")
    w(f"| Số dòng không missing cột nào | **{so(c['so_dong_khong_missing_cot_nao'])}** |")
    w(f"| Nhóm cột có cùng đúng một số missing | **{so(len(c['nhom_cot_cung_so_missing']))}** nhóm |")
    w("")
    w(f"### C.1. Top {TOP_N_HIEN_THI} cột missing cao nhất")
    w("")
    w("| # | Cột | Số missing | Tỷ lệ | Mô tả chính thức |")
    w("|---:|---|---:|---:|---|")
    for i, col in enumerate(c["xep_hang_giam_dan"][:TOP_N_HIEN_THI], 1):
        w(f"| {i} | {code(col)} | {so(c['so_missing'][col])} | {pct(c['ty_le_missing'][col])} "
          f"| {esc(mo_ta.get(col, '—'))} |")
    w("")
    w("**Đây là xếp hạng, không phải danh sách ứng viên loại bỏ.** Một cột missing 69 % không có")
    w("nghĩa là cột nên bị loại. Chiến lược missing thuộc PHASE 2.")
    w("")
    w("### C.2. Nhóm cột missing cùng nhau")
    w("")
    w("Các cột dưới đây có **đúng cùng một số bản ghi missing**. Đây là quan sát về **đồng xuất")
    w("hiện**, **không** phải kết luận về cơ chế missing (MCAR / MAR / MNAR).")
    w("")
    w("| Số missing | Số cột | Cột |")
    w("|---:|---:|---|")
    for k in sorted(c["nhom_cot_cung_so_missing"], key=lambda x: -int(x))[:TOP_N_HIEN_THI]:
        cols = c["nhom_cot_cung_so_missing"][k]
        w(f"| {so(int(k))} | {len(cols)} | {esc(', '.join(cols[:8]))}"
          f"{' …' if len(cols) > 8 else ''} |")
    w("")
    w("![Missing toàn bộ cột](evidence/01-khao-sat-application-train/figures/02-missingness-all.png)")
    w("")
    w(f"![Top {TOP_N_HIEN_THI} missing]"
      "(evidence/01-khao-sat-application-train/figures/03-missingness-top20.png)")
    w("")
    w("![Missing mỗi dòng](evidence/01-khao-sat-application-train/figures/04-missing-per-row.png)")
    w("")

    # D
    w("## D. Phân phối — cột dtype số")
    w("")
    w(f"**{so(len(d))}** cột. Thống kê bỏ qua `NaN`; `std` dùng `ddof=1`; phân vị nội suy tuyến tính.")
    w("Bảng đầy đủ ở [phụ lục §P2](#p2-thống-kê-cột-dtype-số). Dưới đây là các cột của figure cố định.")
    w("")
    w("| Cột | count | min | p25 | median | p75 | max | std |")
    w("|---|---:|---:|---:|---:|---:|---:|---:|")
    for col in COT_BIN_SO + COT_CAN_HO:
        s = d[col]
        w(f"| {code(col)} | {so(s['count'])} | {thap(s['min'], 2)} | {thap(s['phan_vi']['25'], 2)} "
          f"| {thap(s['median'], 2)} | {thap(s['phan_vi']['75'], 2)} | {thap(s['max'], 2)} "
          f"| {thap(s['std_ddof1'], 2)} |")
    w("")
    w("`[OWNER-CHỐT] Q7` Chỉ **descriptive extreme-value evidence**: min/max, phân vị, và `k` giá trị")
    w(f"phân biệt ở hai đầu (`k = {K_DAU_MUT}`). **Không** ngưỡng IQR, **không** gắn cờ theo phân vị")
    w("1/99, **không** ngưỡng clipping, **không** quy tắc loại bỏ.")
    w("")
    for fn, ttl in (
        ("05-money-variables.png", "Ba biến tiền"),
        ("06-days-variables.png", "Hai biến DAYS"),
        ("07-ext-source.png", "Ba điểm ngoài"),
        ("08-apartments-avg-mode-medi.png", "Khối nhà ở — một đại diện, ba cách đo"),
    ):
        w(f"![{ttl}](evidence/01-khao-sat-application-train/figures/{fn})")
        w("")
    w("![20 cờ tài liệu](evidence/01-khao-sat-application-train/figures/09-flag-document.png)")
    w("")

    # E
    w("## E. Phân phối — cột dtype `object`")
    w("")
    w(f"**{so(len(e))}** cột. Bảng tần số đầy đủ khi cardinality `≤ {TOP_N_HIEN_THI}`; ngoài ra hiển")
    w(f"thị top {TOP_N_HIEN_THI}. `N = {TOP_N_HIEN_THI}` là **tham số hiển thị**, **không** phải")
    w("rare-category threshold, **không** phải tham số tiền xử lý.")
    w("")
    w("| Cột | Cardinality | `NaN` | Tỷ lệ `NaN` | Hạng mục tần số 1 | Đầy đủ? |")
    w("|---|---:|---:|---:|---:|---|")
    for col in sorted(e):
        s = e[col]
        w(f"| {code(col)} | {so(s['cardinality'])} | {so(s['so_nan'])} | {pct(s['ty_le_nan'])} "
          f"| {so(s['so_hang_muc_tan_so_1'])} | {'có' if s['day_du'] else 'top ' + str(TOP_N_HIEN_THI)} |")
    w("")
    w("Bảng tần số từng cột ở [phụ lục §P3](#p3-tần-số-cột-dtype-object).")
    w("")
    w("![Năm biến hạng mục](evidence/01-khao-sat-application-train/figures/10-categorical-five.png)")
    w("")
    w("> `CODE_GENDER` xuất hiện trong figure trên và trong mục H: **fairness-only · không phải model")
    w("> feature · phục vụ PHASE 11** (DEC-039). Sự có mặt của nó **không** phải bằng chứng rằng biến")
    w("> này sẽ được dùng trong model.")
    w("")

    # F
    w("## F. Khóa và trùng lặp")
    w("")
    w("| Mục | Giá trị |")
    w("|---|---|")
    w(f"| Dòng trùng lặp hoàn toàn trên {so(a['so_cot'])} cột | **{so(f['trung_lap_toan_bo'])}** |")
    w(f"| Dòng trùng lặp khi bỏ `{config.ID_COLUMN}` | **{so(f['trung_lap_bo_id'])}** |")
    w(f"| `{config.ID_COLUMN}` phân biệt | **{so(f['id_phan_biet'])}** |")
    w(f"| `{config.ID_COLUMN}` trùng lặp | {so(f['id_trung_lap'])} |")
    w(f"| `{config.ID_COLUMN}` bằng `NaN` | {so(f['id_nan'])} |")
    w(f"| dtype · miền giá trị | `{f['id_dtype']}` · {so(f['id_min'])} … {so(f['id_max'])} |")
    w(f"| **Khóa duy nhất** | **{'ĐẠT' if f['khoa_duy_nhat'] else 'KHÔNG ĐẠT'}** |")
    w("")
    w("Hai hồ sơ giống nhau toàn bộ trừ ID là một **quan sát**, không phải lỗi. Không xóa gì.")
    w("")

    # G
    w("## G. Anomaly inventory")
    w("")
    w(f"**{so(g['so_muc'])} mục.** Mỗi mục có đúng năm trường và một dòng bàn giao. Không mục nào")
    w("mang phán quyết. **Không sửa, không clip, không impute, không loại bỏ.**")
    w("")
    w("### G.1 — quy tắc sàng lọc candidate sentinel")
    w("")
    w("> **Đây là SÀNG LỌC, không phải kết luận.** " + esc(g["g1_ban_chat"]))
    w("")
    w("Kích hoạt khi giá trị phổ biến nhất của cột thoả **một** trong bốn điều kiện: "
      + " · ".join(f"`{x}`" for x in g["g1_dieu_kien"]) + ".")
    w("")
    w("Hai điều kiện cực trị là bắt buộc, không phải tuỳ chọn. Khi một giá trị lặp chiếm hơn 1 % số")
    w("bản ghi, **chính nó chiếm luôn phân vị 99**, nên `p99` bằng `mode` và phép so `mode > p99`")
    w("thất bại đúng ở biên. Giá trị lặp càng phổ biến — tức càng đáng chú ý — thì càng khó bị bắt")
    w("nếu chỉ dựa vào phân vị. Bốn điều kiện đều dùng `p1`, `p99`, `min`, `max` đã có sẵn ở nhóm D,")
    w("**không đặt thêm ngưỡng nào**.")
    w("")
    w("**Loại trừ theo vai trò cột.** " + esc(g["g1_loai_tru"]["ban_chat"]))
    w("")
    w("| Cột không tham gia G1 | Lý do |")
    w("|---|---|")
    for x in g["g1_loai_tru"]["cot"]:
        w(f"| {code(x['ten'])} | {esc(x['ly_do'])} |")
    w("")
    w("**Hạn chế phương pháp đã biết — ghi nhận, không sửa trong STEP 1.2.**")
    w("")
    for i, x in enumerate(g["g1_han_che_phuong_phap"], 1):
        w(f"{i}. {esc(x)}")
    w("")
    g1 = [m for m in g["muc"] if m["quy_tac"] == "G1"]
    w(f"#### {so(len(g1))} finding G1")
    w("")
    w("| # | Cột | Giá trị | Tần số | Tỷ lệ | median | p1 | p99 | min | max | Kích hoạt bởi | Phân loại | Ngữ nghĩa |")
    w("|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|")
    for i, m in enumerate(g1, 1):
        w(f"| {i} | {code(m['cot'])} | {thap(m['gia_tri'], 2)} | {so(m['tan_so'])} "
          f"| {pct(m['ty_le'])} | {thap(m['median'], 2)} | {thap(m['p1'], 2)} | {thap(m['p99'], 2)} "
          f"| {thap(m['min'], 2)} | {thap(m['max'], 2)} | {esc(', '.join(m['triggered_by']))} "
          f"| {esc(m['classification'])} | {esc(m['semantic_interpretation'])} |")
    w("")
    w("Cột **Ngữ nghĩa** ghi `unresolved - downstream` cho mọi finding: STEP 1.2 **không** xác định")
    w("giá trị nào là sentinel thật, **không** biến giá trị nào thành `NaN`, và **không** thay đổi dữ")
    w("liệu thô. Mọi biến đổi thuộc PHASE 2.")
    w("")
    w("### Toàn bộ inventory")
    w("")
    w("| # | Loại | Cột | Bằng chứng | Số bản ghi | Tỷ lệ | Bàn giao |")
    w("|---:|---|---|---|---:|---:|---|")
    for i, m in enumerate(g["muc"], 1):
        w(f"| {i} | {esc(m['loai'])} | {code(m['cot'])} | {esc(m['bang_chung'])} "
          f"| {so(m['so_ban_ghi'])} | {pct(m['ty_le'])} | `{esc(m['handoff'])}` |")
    w("")
    w("**G4 — khả năng dương tính giả.** Nhánh *\"hạng mục không xuất hiện trong mô tả chính thức\"*")
    w("sinh ra nhiều finding, vì mô tả chính thức của Home Credit thường nêu ý nghĩa cột mà **không**")
    w("liệt kê tập giá trị. Một hạng mục vắng mặt trong mô tả **không đủ** để kết luận hạng mục đó")
    w("sai. Đây là bằng chứng sàng lọc để PHASE 2 đọc, không phải danh sách lỗi.")
    w("")
    w(f"**G8.** {esc(g['g8_trang_thai'])}")
    w("")

    # H
    w("## H. Liên hệ mô tả với biến mục tiêu")
    w("")
    w("> ### `DESCRIPTIVE ONLY — NON-PARAMETER`")
    w(">")
    w("> | # | Cấm lệnh |")
    w("> |---|---|")
    w("> | 1 | **ASSOCIATION != LEAKAGE.** Bad rate cao ở một hạng mục **không** là bằng chứng rò rỉ. Bằng chứng rò rỉ thuộc **STEP 1.7** |")
    w("> | 2 | Không dùng bảng nào ở đây để **loại feature**, **xếp hạng feature để chọn**, hay **đề xuất giữ / bỏ** |")
    w("> | 3 | **Không WOE. Không IV. Không feature Gini. Không mutual information cho selection** |")
    w("> | 4 | Ranh giới bin là **phân vị của dữ liệu**, và **không** được tái sử dụng làm ranh giới binning ở PHASE 2 |")
    w("> | 5 | Mọi bảng ở mục này mang nhãn **`DESCRIPTIVE ONLY — NON-PARAMETER`** |")
    w("> | 6 | Mọi bảng tính trên **toàn bộ `application_train`**, tức đã bao gồm phần sẽ thành Holdout |")
    w(">")
    w("> Không diễn giải association thành quan hệ nhân quả.")
    w("")
    w(f"**Bad rate nền của toàn bảng: {pct(h['bad_rate_nen'], 4)}.**")
    w("")
    w("### H.1. Bad rate theo hạng mục — năm cột của figure cố định")
    w("")
    w("`DESCRIPTIVE ONLY — NON-PARAMETER` · tính trên toàn bộ `application_train`")
    w("")
    for col in COT_HANG_MUC_5:
        ghi_chu = " — **fairness-only, không phải model feature**" if col == "CODE_GENDER" else ""
        w(f"**{code(col)}**{ghi_chu}")
        w("")
        w("| Hạng mục | Mẫu số | Lớp 1 | Bad rate |")
        w("|---|---:|---:|---:|")
        for r in h["theo_hang_muc"][col]:
            w(f"| {esc(r['hang_muc'])} | {so(r['mau_so'])} | {so(r['so_lop_1'])} "
              f"| {pct(r['bad_rate'])} |")
        w("")
    w("Bảng cho toàn bộ cột dtype `object` ở [phụ lục §P4](#p4-bad-rate-theo-hạng-mục--toàn-bộ-cột-object).")
    w("")
    w("![Bad rate theo hạng mục]"
      "(evidence/01-khao-sat-application-train/figures/11-bad-rate-categorical.png)")
    w("")
    w(f"### H.2. Bad rate theo bin phân vi — {SO_BIN_PHAN_VI} bin")
    w("")
    w("`DESCRIPTIVE ONLY — NON-PARAMETER` · tính trên toàn bộ `application_train`")
    w("")
    w(f"Ranh giới bin là **phân vị của chính cột**, chia thành {SO_BIN_PHAN_VI} phần. Con số")
    w(f"`{SO_BIN_PHAN_VI}` là **tham số hiển thị của bảng này**, không phải thiết kế binning của dự án.")
    w("")
    for col in COT_BIN_SO:
        w(f"**{code(col)}**")
        w("")
        w("| Bin | Cận dưới | Cận trên | Mẫu số | Lớp 1 | Bad rate |")
        w("|---:|---:|---:|---:|---:|---:|")
        for i, r in enumerate(h["theo_bin_phan_vi"][col], 1):
            w(f"| {i} | {thap(r['can_duoi'], 2)} | {thap(r['can_tren'], 2)} | {so(r['mau_so'])} "
              f"| {so(r['so_lop_1'])} | {pct(r['bad_rate'])} |")
        w("")
    w("![Bad rate theo bin]"
      "(evidence/01-khao-sat-application-train/figures/12-bad-rate-numeric-bins.png)")
    w("")

    # Findings
    w("---")
    w("")
    w("## Findings")
    w("")
    w("Chỉ quan sát. Không khuyến nghị xử lý.")
    w("")
    fnd = []
    fnd.append(
        f"Dữ liệu **mất cân bằng nặng**: {pct(b['ty_le_lop_1'], 4)} lớp dương. Một bộ dự đoán hằng "
        f"đạt accuracy {pct(b['accuracy_du_bao_hang_lop_0'])} mà không mang thông tin nào."
    )
    fnd.append(
        f"**{so(a['so_cot'] - c['so_cot_khong_missing'])}** trong {so(a['so_cot'])} cột có `NaN`. "
        f"Cột cao nhất là {code(c['xep_hang_giam_dan'][0])} với "
        f"{pct(c['ty_le_missing'][c['xep_hang_giam_dan'][0]])}."
    )
    fnd.append(
        f"**{so(len(c['nhom_cot_cung_so_missing']))}** nhóm cột có cùng đúng một số bản ghi missing — "
        "dấu hiệu chúng vắng mặt cùng nhau. Cơ chế chưa được xác định và không được suy đoán ở đây."
    )
    fnd.append(
        f"Khóa `{config.ID_COLUMN}`: **{'duy nhất' if f['khoa_duy_nhat'] else 'KHÔNG duy nhất'}**, "
        f"{so(f['id_phan_biet'])} giá trị phân biệt trên {so(a['so_dong'])} dòng."
    )
    fnd.append(
        f"Anomaly inventory ghi nhận **{so(g['so_muc'])} mục**, tất cả ở trạng thái quan sát hoặc "
        "ứng viên, đều đã có đích bàn giao."
    )
    for i, s in enumerate(fnd, 1):
        w(f"{i}. {s}")
    w("")

    # Handoff
    w("## Bàn giao")
    w("")
    w("| Nội dung | Đích |")
    w("|---|---|")
    w("| Miền giá trị thực tế của các cột, để định nghĩa ngữ nghĩa thời gian | **STEP 1.6** |")
    w("| Các cột có giá trị âm — cột nào hợp lệ theo ngữ nghĩa cần STEP 1.6 phán định | **STEP 1.6** |")
    w("| Anomaly inventory kèm bằng chứng | **STEP 1.7** và **PHASE 2** |")
    w("| Bảng missingness đầy đủ — **đầu vào** cho quyết định, không phải quyết định | **PHASE 2** |")
    w("| Thống kê phân phối | **PHASE 2** |")
    w(f"| `{config.ID_COLUMN}` phân biệt = {so(f['id_phan_biet'])} — mẫu số của bảng độ phủ | **STEP 1.8** |")
    w("| Quan hệ cộng/trừ giữa các cột — cần đọc thủ công, từ điển không khai báo máy đọc được | **PHASE 2** |")
    w("")
    w("Mọi mục trên là **câu hỏi mở**, không phải việc đã làm.")
    w("")

    # Phụ lục
    w("---")
    w("")
    w("## Phụ lục")
    w("")
    w("### P1. Schema đầy đủ")
    w("")
    w("| # | Cột | dtype | Phân biệt | `NaN` | Tỷ lệ `NaN` |")
    w("|---:|---|---|---:|---:|---:|")
    for i, col in enumerate(a["cot_theo_thu_tu"], 1):
        w(f"| {i} | {code(col)} | `{a['dtype'][col]}` | {so(a['nunique_bo_nan'][col])} "
          f"| {so(c['so_missing'][col])} | {pct(c['ty_le_missing'][col])} |")
    w("")
    w("### P2. Thống kê cột dtype số")
    w("")
    w("| Cột | count | min | p1 | p25 | median | p75 | p99 | max | mean | std | skew | `=0` | `<0` |")
    w("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for col in a["cot_theo_thu_tu"]:
        if col not in d:
            continue
        s = d[col]
        w(f"| {code(col)} | {so(s['count'])} | {thap(s['min'], 2)} | {thap(s['phan_vi']['1'], 2)} "
          f"| {thap(s['phan_vi']['25'], 2)} | {thap(s['median'], 2)} | {thap(s['phan_vi']['75'], 2)} "
          f"| {thap(s['phan_vi']['99'], 2)} | {thap(s['max'], 2)} | {thap(s['mean'], 2)} "
          f"| {thap(s['std_ddof1'], 2)} | {thap(s['skewness'], 2)} | {so(s['so_bang_0'])} "
          f"| {so(s['so_am'])} |")
    w("")
    w(f"### P2b. Giá trị đầu mút — `k = {K_DAU_MUT}` giá trị phân biệt mỗi đầu")
    w("")
    w("Dữ kiện thô, **không** phải phán quyết. Không có quy tắc gắn cờ nào được áp.")
    w("")
    w("| Cột | k nhỏ nhất | k lớn nhất | mode | tần số mode | tỷ lệ mode |")
    w("|---|---|---|---:|---:|---:|")
    for col in a["cot_theo_thu_tu"]:
        if col not in d or d[col].get("count", 0) == 0:
            continue
        s = d[col]
        w(f"| {code(col)} | {esc(', '.join(thap(v, 2) for v in s['k_nho_nhat']))} "
          f"| {esc(', '.join(thap(v, 2) for v in s['k_lon_nhat']))} | {thap(s['mode'], 2)} "
          f"| {so(s['mode_tan_so'])} | {pct(s['mode_ty_le'])} |")
    w("")
    w("### P3. Tần số cột dtype `object`")
    w("")
    for col in sorted(e):
        s = e[col]
        w(f"**{code(col)}** — cardinality {so(s['cardinality'])}"
          f"{'' if s['day_du'] else f', hiển thị top {TOP_N_HIEN_THI}'}")
        w("")
        w("| Hạng mục | Số | Tỷ lệ |")
        w("|---|---:|---:|")
        for r in s["tan_so"]:
            w(f"| {esc(r['hang_muc'])} | {so(r['so'])} | {pct(r['ty_le'])} |")
        w("")
    w("### P4. Bad rate theo hạng mục — toàn bộ cột `object`")
    w("")
    w("`DESCRIPTIVE ONLY — NON-PARAMETER` · tính trên toàn bộ `application_train`")
    w("")
    for col in sorted(h["theo_hang_muc"]):
        w(f"**{code(col)}**")
        w("")
        w("| Hạng mục | Mẫu số | Lớp 1 | Bad rate |")
        w("|---|---:|---:|---:|")
        for r in h["theo_hang_muc"][col]:
            w(f"| {esc(r['hang_muc'])} | {so(r['mau_so'])} | {so(r['so_lop_1'])} "
              f"| {pct(r['bad_rate'])} |")
        w("")
    w("---")
    w("")
    w("**STEP 1.2 — tài liệu mô tả. Không quyết định tiền xử lý, không kết luận rò rỉ, không chọn")
    w("feature, không tham số mô hình.**")
    w("")
    return "\n".join(L)


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------


def build(out_dir: Path | None) -> dict:
    su_co = verify_raw_data()
    if su_co:
        raise SystemExit("BLOCK - raw integrity truoc build khong dat:\n" + "\n".join(su_co))

    spec = RAW_FILE_SPECS[config.APPLICATION_TABLE]
    df = pd.read_csv(RAW_FILE, low_memory=False)

    # Cong doi chieu source-of-truth. Lech = BLOCK.
    loi = []
    if len(df) != spec.rows:
        loi.append(f"so dong {len(df)} != {spec.rows}")
    if len(df.columns) != spec.columns:
        loi.append(f"so cot {len(df.columns)} != {spec.columns}")
    for k in spec.key_columns:
        if k not in df.columns:
            loi.append(f"thieu cot khoa {k}")
    vc = df[config.TARGET_COLUMN].value_counts()
    for lop, ky_vong in sorted(TARGET_CLASS_COUNTS.items()):
        if int(vc.get(lop, 0)) != ky_vong:
            loi.append(f"lop {lop}: {int(vc.get(lop, 0))} != {ky_vong}")
    pr = float(vc.get(1, 0) / len(df))
    if abs(pr - TARGET_POSITIVE_RATE) > 5e-7:
        loi.append(f"ty le lop duong {pr:.8f} != {TARGET_POSITIVE_RATE}")
    if int(df[config.ID_COLUMN].nunique(dropna=True)) != spec.rows:
        loi.append("SK_ID_CURR khong duy nhat")
    if loi:
        raise SystemExit("BLOCK - Layer 2 doi chieu source-of-truth that bai:\n" + "\n".join(loi))

    mo_ta = nap_mo_ta()
    cot_so = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    cot_obj = [c for c in df.columns if df[c].dtype == object]

    a = nhom_a(df)
    b = nhom_b(df)
    c = nhom_c(df)
    d = nhom_d(df, cot_so)
    e = nhom_e(df, cot_obj)
    f = nhom_f(df)
    g = nhom_g(df, a, c, d, e, mo_ta)
    h = nhom_h(df, cot_obj, b["ty_le_lop_1"])

    ev = {
        "provenance": {
            "NGAY_LAP": NGAY_LAP,
            "raw_file": tuong_doi(RAW_FILE),
            "raw_sha256": sha256_of(RAW_FILE),
            "script_file": tuong_doi(Path(__file__)),
            "script_sha256": sha256_of(Path(__file__).resolve()),
            "dictionary_file": tuong_doi(DOCS_DIR / "tu-dien-du-lieu.md"),
            "python": sys.version.split()[0],
            "pandas": pd.__version__,
            "numpy": np.__version__,
            "matplotlib": matplotlib.__version__,
            "raw_integrity": f"DAT {len(RAW_FILE_SPECS)}/{len(RAW_FILE_SPECS)} SHA-256",
            "nhan": "DESCRIPTIVE ONLY - NON-PARAMETER",
        },
        "A": a, "B": b, "C": c, "D": d, "E": e, "F": f, "G": g, "H": h,
    }

    p = duong_dan(out_dir)
    p["figures"].mkdir(parents=True, exist_ok=True)
    da_ve = ve_figures(df, ev, p["figures"])
    ev["figures"] = sorted(da_ve)

    p["evidence"].write_text(
        json.dumps(ev, sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    p["report"].parent.mkdir(parents=True, exist_ok=True)
    p["report"].write_text(render(ev, mo_ta), encoding="utf-8")

    su_co_sau = verify_raw_data()
    if su_co_sau:
        raise SystemExit("BLOCK - raw integrity sau build khong dat:\n" + "\n".join(su_co_sau))

    print(f"build xong: {len(da_ve)} figure, evidence {p['evidence'].name}, report {p['report'].name}")
    return ev


# --------------------------------------------------------------------------
# Validate - Layer 1..4
# --------------------------------------------------------------------------


def validate(out_dir: Path | None) -> int:
    p = duong_dan(out_dir)
    ev = json.loads(p["evidence"].read_text(encoding="utf-8"))
    md = p["report"].read_text(encoding="utf-8")
    a, b, c, d, e, f, g, h = (ev[k] for k in "ABCDEFGH")
    n = a["so_dong"]
    ket: list[tuple[str, bool, str]] = []

    def ck(ten, dieu_kien, chi_tiet=""):
        ket.append((ten, bool(dieu_kien), chi_tiet))

    # LAYER 1
    su_co = verify_raw_data()
    ck("L1.1-1.2 raw integrity 8/8", not su_co, "; ".join(su_co))
    src = Path(__file__).read_text(encoding="utf-8")
    ck("L1.4 script khong ghi vao data/raw", "DATA_RAW" in src and 'open(' not in src.split("def build")[0])

    # LAYER 2
    spec = RAW_FILE_SPECS[config.APPLICATION_TABLE]
    ck("L2.1 so dong", a["so_dong"] == spec.rows, f"{a['so_dong']}")
    ck("L2.2 so cot", a["so_cot"] == spec.columns, f"{a['so_cot']}")
    ck("L2.3 co SK_ID_CURR", config.ID_COLUMN in a["cot_theo_thu_tu"])
    ck("L2.4 co TARGET", config.TARGET_COLUMN in a["cot_theo_thu_tu"])
    ck("L2.5 lop 0/1", b["lop_0"] == TARGET_CLASS_COUNTS[0] and b["lop_1"] == TARGET_CLASS_COUNTS[1],
       f"{b['lop_0']}/{b['lop_1']}")
    ck("L2.6 ty le lop duong", abs(b["ty_le_lop_1"] - TARGET_POSITIVE_RATE) <= 5e-7,
       f"{b['ty_le_lop_1']:.8f}")
    ck("L2.7 SK_ID_CURR phan biet", f["id_phan_biet"] == spec.rows and f["id_nan"] == 0)

    # LAYER 3
    ck("L3.1 missing + non-missing = n", all(v == n for v in c["tong_kiem_tra"].values()))
    ck("L3.2 lop0 + lop1 = n", b["lop_0"] + b["lop_1"] == n)
    ck("L3.3 tong tan so + NaN = n",
       all(e[k]["tong_tan_so_tat_ca"] + e[k]["so_nan"] == n for k in e))
    thu_tu = True
    for k in d:
        s = d[k]
        if s.get("count", 0) == 0:
            continue
        seq = [s["min"], s["phan_vi"]["1"], s["phan_vi"]["5"], s["phan_vi"]["25"],
               s["phan_vi"]["50"], s["phan_vi"]["75"], s["phan_vi"]["95"], s["phan_vi"]["99"], s["max"]]
        if any(x is None for x in seq) or any(seq[i] > seq[i + 1] + 1e-9 for i in range(len(seq) - 1)):
            thu_tu = False
    ck("L3.4 thu tu phan vi", thu_tu)
    ck("L3.5 nunique <= non-missing",
       all(a["nunique_bo_nan"][k] <= n - c["so_missing"][k] for k in a["cot_theo_thu_tu"]))
    ck("L3.6 schema 122 dong", len(a["cot_theo_thu_tu"]) == spec.columns)
    ck("L3.7 p50 == median", all(
        d[k]["phan_vi"]["50"] is None or abs(d[k]["phan_vi"]["50"] - d[k]["median"]) < 1e-9
        for k in d if d[k].get("count", 0) > 0))
    khac = a["so_cot"] - len(d) - len(e)
    ck("L3.8 |so| + |object| + |khac| = 122", khac >= 0 and len(d) + len(e) + khac == spec.columns,
       f"so={len(d)} object={len(e)} khac={khac}")
    ck("L3.9 H mau so khop non-missing", all(
        sum(r["mau_so"] for r in h["theo_hang_muc"][k]) <= n - e[k]["so_nan"] for k in h["theo_hang_muc"]))
    ck("L3.10 bad rate nen", abs(h["bad_rate_nen"] - b["ty_le_lop_1"]) < 1e-12)

    # LAYER 4
    def o(line):
        return re.sub(r"\\\|", "\x00", line).strip().strip("|").count("|") + 1

    lines, lech, so_bang, i = md.split("\n"), 0, 0, 0
    while i < len(lines):
        if lines[i].strip().startswith("|") and i + 1 < len(lines) and re.fullmatch(
                r"\|[\s:|-]+\|", lines[i + 1].strip()):
            so_bang += 1
            wcell, j = o(lines[i]), i
            while j < len(lines) and lines[j].strip().startswith("|"):
                if j != i + 1 and o(lines[j]) != wcell:
                    lech += 1
                j += 1
            i = j
        else:
            i += 1
    ck("L4.1 bang Markdown khong lech o", lech == 0, f"{so_bang} bang, {lech} dong lech")
    ck("L4.3 khong ky tu Cc/Cf", not [1 for ch in md if unicodedata.category(ch) in ("Cc", "Cf") and ch != "\n"])
    anchors = re.findall(r"\]\(#([^)]+)\)", md)
    heads = set()
    for ln in md.split("\n"):
        if ln.startswith("#"):
            t = ln.lstrip("#").strip().lower()
            t = re.sub(r"[^\w\sÀ-ỹ-]", "", t).replace(" ", "-")
            heads.add(t)
    treo = [x for x in anchors if x not in heads]
    ck("L4.4 anchor noi bo khong treo", not treo, str(treo))
    ck("L4.5 anomaly du 5 truong + handoff",
       all(all(k in m for k in ("loai", "cot", "bang_chung", "so_ban_ghi", "ty_le", "handoff"))
           and m["handoff"].startswith("handoff for") for m in g["muc"]))
    g1 = [m for m in g["muc"] if m["quy_tac"] == "G1"]
    ck("L4.5b G1 loai tru cot dinh danh",
       all(m["cot"] != config.ID_COLUMN for m in g1),
       str([m["cot"] for m in g1 if m["cot"] == config.ID_COLUMN]))
    ck("L4.5d G1 loai tru cot muc tieu",
       all(m["cot"] != config.TARGET_COLUMN for m in g1),
       str([m["cot"] for m in g1 if m["cot"] == config.TARGET_COLUMN]))
    de = [m for m in g1 if m["cot"] == "DAYS_EMPLOYED"]
    truong_bat_buoc = ("gia_tri", "tan_so", "tan_so_phan_tram", "mode", "p99", "max", "median",
                       "triggered_by", "classification", "semantic_interpretation",
                       "no_transformation_in_step_1_2")
    ck("L4.5c G1 co DAYS_EMPLOYED sentinel, du truong bat buoc",
       len(de) == 1
       and de[0]["gia_tri"] == 365243
       and "mode == max" in de[0]["triggered_by"]
       and de[0]["classification"].startswith("candidate")
       and de[0]["semantic_interpretation"] == "unresolved - downstream"
       and all(k in de[0] for k in truong_bat_buoc),
       f"tim thay {len(de)} muc")
    # Quet AST chu KHONG quet chuoi tho: quet chuoi tho se khop ca docstring, comment
    # va chinh pattern cua checker. Kiem dung thu can kiem - module thuc su duoc import
    # va loi goi thuoc tinh thuc su xuat hien trong ma.
    cay = ast.parse(src)
    mod_cam = {"datetime", "time", "random", "uuid", "os", "socket", "getpass", "secrets", "platform"}
    da_import: set[str] = set()
    goi_cam: set[str] = set()
    for nut in ast.walk(cay):
        if isinstance(nut, ast.Import):
            da_import.update(al.name.split(".")[0] for al in nut.names)
        elif isinstance(nut, ast.ImportFrom) and nut.module:
            da_import.add(nut.module.split(".")[0])
        elif isinstance(nut, ast.Attribute) and nut.attr in ("cwd", "getcwd", "getpid"):
            goi_cam.add(nut.attr)
    vi_pham = sorted((da_import & mod_cam) | goi_cam)
    ck("L4.7 script khong doc dong ho/may (AST)", not vi_pham, str(vi_pham))
    ck("L4.8 output khong co duong dan tuyet doi",
       "/Users/" not in md and "/Users/" not in json.dumps(ev, ensure_ascii=False))
    thap_md = md.lower()
    hit_cam = [t for t in TU_BI_CAM if t in thap_md]
    ck("L4.9 khong tu bi cam", not hit_cam, str(hit_cam))
    ck("L4.10 nhan NON-PARAMETER o muc H", md.count("DESCRIPTIVE ONLY — NON-PARAMETER") >= 4)
    ck("L4.11 cau 'toan bo application_train'", "toàn bộ `application_train`" in md)
    ck("L4.13 khong WOE/IV/Gini/MI", not re.search(r"\bWOE\b|\bIV\b|mutual information", md)
       or "Không WOE" in md)
    ck("L4.14 khong dinh nghia cot thoi gian",
       "cột thời gian" not in md or "STEP 1.6" in md)
    ck("L4.16 so kieu Viet", so(a["so_dong"]) in md and "," in pct(b["ty_le_lop_1"], 4))
    ck("L4.17 evidence khong luu so kieu Viet",
       isinstance(ev["A"]["so_dong"], int) and isinstance(ev["B"]["ty_le_lop_1"], float))
    figs = sorted(x.name for x in p["figures"].glob("*.png"))
    ck("L4.18 dung 12 figure", len(figs) == 12 and figs == sorted(ev["figures"]), str(len(figs)))
    ck("L4.18b moi figure duoc report tham chieu", all(x in md for x in figs))
    ck("L4.19 caption CODE_GENDER fairness-only", "fairness-only" in md)
    ck("L4.20 nhan NON-PARAMETER o dau tai lieu", "NON-PARAMETER" in md[:2000])

    # L4.15 report <-> evidence: parse nguoc so kieu Viet
    ck("L4.15 report khop evidence",
       so(a["so_dong"]) in md and so(b["lop_0"]) in md and so(b["lop_1"]) in md
       and so(f["id_phan_biet"]) in md)

    rong = sum(1 for _, ok, _ in ket if not ok)
    for ten, ok, ct in ket:
        print(f"  {'PASS' if ok else 'FAIL'}  {ten}" + (f"   [{ct}]" if ct and not ok else ""))
    print(f"\n{len(ket) - rong}/{len(ket)} PASS")
    return 1 if rong else 0


def main() -> int:
    ap = argparse.ArgumentParser(description="STEP 1.2 - khao sat application_train")
    ap.add_argument("mode", choices=["build", "validate"])
    ap.add_argument("--out-dir", type=Path, default=None)
    ns = ap.parse_args()
    if ns.mode == "build":
        build(ns.out_dir)
        return 0
    return validate(ns.out_dir)


if __name__ == "__main__":
    raise SystemExit(main())
