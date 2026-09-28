"""Ha tang dung chung cho khao sat mo ta PHASE 1 - STEP 1.3 den 1.5.

Hop dong: plans/260925-roadmap-phase-0-10/hop-dong-chung-step-1-3-1-5.md

Module nay CHI chua phan khong phu thuoc bang. Logic rieng tung bang nam o
analyzer rieng: khao_sat_bureau.py, khao_sat_previous.py, khao_sat_pos_card.py.

KHONG dung cho STEP 1.2. STEP 1.2 da dong o cd91980 va khong duoc sua.

DETERMINISM. Moi ham o day la ham thuan cua du lieu dau vao. Khong doc dong ho,
khong doc ten may, khong doc thu muc lam viec. Khong import datetime / time /
random / uuid / os / socket / getpass / platform.
"""

from __future__ import annotations

import ast
import json
import re
import unicodedata
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

# --------------------------------------------------------------------------
# Khoa determinism - goi mot lan o dau moi analyzer
# --------------------------------------------------------------------------

MAU = {"c0": "#4C72B0", "c1": "#C44E52", "nen": "#8C8C8C"}

TU_BI_CAM = ("data error", "invalid", "should be removed", "should be fixed", "outlier")

# Token hang muc bat thuong can quet - quy tac G4.
TOKEN_QUET = ("XNA", "XAP", "UNKNOWN", "OTHER")

MODULE_CAM = {"datetime", "time", "random", "uuid", "os", "socket", "getpass",
              "secrets", "platform"}

PHAN_VI = (1, 5, 25, 50, 75, 95, 99)


def khoa_determinism() -> None:
    """Khoa moi nguon khong xac dinh truoc khi tinh bat cu thu gi."""
    matplotlib.rcParams["font.family"] = "DejaVu Sans"
    matplotlib.rcParams["figure.dpi"] = 100
    matplotlib.rcParams["svg.hashsalt"] = "khao-sat-phase-1"
    pd.set_option("compute.use_bottleneck", False)
    pd.set_option("compute.use_numexpr", False)


# --------------------------------------------------------------------------
# Tien ich so va chuoi
# --------------------------------------------------------------------------


def _py(x):
    """Doi scalar numpy sang python, gia tri khong huu han sang None."""
    if x is None:
        return None
    if isinstance(x, np.integer):
        return int(x)
    if isinstance(x, np.floating):
        f = float(x)
        return None if not np.isfinite(f) else f
    if isinstance(x, np.bool_):
        return bool(x)
    if isinstance(x, float):
        return None if not np.isfinite(x) else x
    return x


def so(n) -> str:
    """307511 -> '307.511'. Quy uoc so kieu Viet."""
    if n is None:
        return "—"
    return f"{int(n):,}".replace(",", ".")


def thap(x, nd: int = 4) -> str:
    """0.080729 -> '0,0807'."""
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

    Hai bai hoc tu STEP 1.1: ky tu '|' lam vo bang, va U+0085 cat dong giua
    chung. Chuan hoa ky tu dieu khien CHI o tang hien thi; nguon khong doi.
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


def tuong_doi(p: Path, goc: Path) -> str:
    """Duong dan tuong doi voi goc du an. Khong bao gio ghi duong dan tuyet doi."""
    return p.resolve().relative_to(goc).as_posix()


# --------------------------------------------------------------------------
# Tu dien du lieu
# --------------------------------------------------------------------------


def nap_mo_ta(duong_dan_tu_dien: Path, ten_bang: str) -> dict[str, str]:
    """Mo ta chinh thuc tung cot cua mot bang, tu tu dien sinh o STEP 1.1."""
    mo_ta: dict[str, str] = {}
    trong_muc = False
    tien_to = f"| `{ten_bang}` |"
    for line in duong_dan_tu_dien.read_text(encoding="utf-8").split("\n"):
        if re.match(r"^### 7\.\d+\. `" + re.escape(ten_bang) + r"`", line):
            trong_muc = True
            continue
        if trong_muc and line.startswith("### "):
            break
        if trong_muc and line.startswith(tien_to):
            o = line.split("|")
            if len(o) >= 5:
                mo_ta[o[2].strip().strip("`")] = o[3].strip()
    return mo_ta


# --------------------------------------------------------------------------
# Nhom A - Schema
# --------------------------------------------------------------------------


def nhom_a(df: pd.DataFrame) -> dict:
    cols = list(df.columns)
    dtypes = {c: str(df[c].dtype) for c in cols}
    dem: dict[str, int] = {}
    for d in dtypes.values():
        dem[d] = dem.get(d, 0) + 1
    return {
        "so_dong": int(len(df)),
        "so_cot": int(len(cols)),
        "cot_theo_thu_tu": cols,
        "dtype": dtypes,
        "dem_theo_dtype": {k: dem[k] for k in sorted(dem)},
        "nunique_bo_nan": {c: int(df[c].nunique(dropna=True)) for c in cols},
        "co_nan": {c: bool(df[c].isna().any()) for c in cols},
    }


# --------------------------------------------------------------------------
# Nhom C - Missingness
# --------------------------------------------------------------------------


def nhom_c(df: pd.DataFrame) -> dict:
    n = int(len(df))
    miss = {c: int(df[c].isna().sum()) for c in df.columns}
    rate = {c: miss[c] / n for c in df.columns}
    nhom: dict[str, list[str]] = {}
    for c in df.columns:
        if miss[c] > 0:
            nhom.setdefault(str(miss[c]), []).append(c)
    per_row = df.isna().sum(axis=1)
    pr = per_row.value_counts().sort_index()
    return {
        "so_missing": miss,
        "ty_le_missing": rate,
        "xep_hang_giam_dan": sorted(df.columns, key=lambda c: (-rate[c], c)),
        "so_cot_khong_missing": int(sum(1 for c in df.columns if miss[c] == 0)),
        "nhom_cot_cung_so_missing": {k: sorted(v) for k, v in sorted(nhom.items()) if len(v) > 1},
        "phan_bo_so_cot_missing_moi_dong": {str(int(k)): int(v) for k, v in pr.items()},
        "so_dong_khong_missing_cot_nao": int((per_row == 0).sum()),
        "tong_kiem_tra": {c: miss[c] + int(df[c].notna().sum()) for c in df.columns},
    }


# --------------------------------------------------------------------------
# Nhom D - Phan phoi cot dtype so
# --------------------------------------------------------------------------


def nhom_d(df: pd.DataFrame, cot_so: list[str], k_dau_mut: int = 5) -> dict:
    out: dict[str, dict] = {}
    for c in cot_so:
        s = df[c].dropna()
        if len(s) == 0:
            out[c] = {"count": 0}
            continue
        distinct = np.sort(s.unique())
        vc = s.value_counts()
        out[c] = {
            "count": int(len(s)),
            "min": _py(s.min()),
            "max": _py(s.max()),
            "mean": _py(s.mean()),
            "median": _py(s.median()),
            "std_ddof1": _py(s.std(ddof=1)) if len(s) > 1 else None,
            "phan_vi": {str(p): _py(np.percentile(s, p)) for p in PHAN_VI},
            "so_bang_0": int((s == 0).sum()),
            "ty_le_bang_0": float((s == 0).sum() / len(s)),
            "so_am": int((s < 0).sum()),
            "ty_le_am": float((s < 0).sum() / len(s)),
            "skewness": _py(s.skew()),
            "k_nho_nhat": [_py(v) for v in distinct[:k_dau_mut]],
            "k_lon_nhat": [_py(v) for v in distinct[-k_dau_mut:]],
            "mode": _py(vc.index[0]),
            "mode_tan_so": int(vc.iloc[0]),
            "mode_ty_le": float(vc.iloc[0] / len(s)),
        }
    return out


# --------------------------------------------------------------------------
# Nhom E - Phan phoi cot dtype object
# --------------------------------------------------------------------------


def nhom_e(df: pd.DataFrame, cot_obj: list[str], top_n: int) -> dict:
    n = int(len(df))
    out: dict[str, dict] = {}
    for c in cot_obj:
        s = df[c].astype(object) if str(df[c].dtype) == "category" else df[c]
        vc = s.value_counts(dropna=True)
        non_nan = int(s.notna().sum())
        # Sort thu cap theo ten hang muc de pha the deterministic.
        items = sorted(((str(k), int(v)) for k, v in vc.items()), key=lambda kv: (-kv[1], kv[0]))
        out[c] = {
            "cardinality": int(s.nunique(dropna=True)),
            "so_nan": int(s.isna().sum()),
            "ty_le_nan": float(s.isna().sum() / n),
            "day_du": len(items) <= top_n,
            "tan_so": [{"hang_muc": k, "so": v, "ty_le": v / non_nan} for k, v in items[:top_n]],
            "tan_so_day_du": [{"hang_muc": k, "so": v, "ty_le": v / non_nan} for k, v in items],
            "tong_tan_so_tat_ca": int(vc.sum()),
            "so_hang_muc_tan_so_1": int((vc == 1).sum()),
        }
    return out


# --------------------------------------------------------------------------
# Nhom F - Trung lap tren tap khoa khai bao
# --------------------------------------------------------------------------


def nhom_f(df: pd.DataFrame, khoa: tuple[str, ...]) -> dict:
    khoa = tuple(khoa)
    dup_khoa = int(df.duplicated(subset=list(khoa), keep=False).sum())
    return {
        "khoa_khai_bao": list(khoa),
        "trung_lap_toan_bo_cot": int(df.duplicated(keep=False).sum()),
        "trung_lap_tren_khoa": dup_khoa,
        "khoa_duy_nhat": bool(dup_khoa == 0),
        "so_to_hop_khoa_phan_biet": int(df.drop_duplicates(subset=list(khoa)).shape[0]),
        "khoa_nan": {k: int(df[k].isna().sum()) for k in khoa},
    }


# --------------------------------------------------------------------------
# Nhom G - Anomaly inventory, tam quy tac sang loc
# --------------------------------------------------------------------------


def nhom_g(df: pd.DataFrame, a: dict, c: dict, d: dict, e: dict, mo_ta: dict,
           loai_tru: set[str], top_n: int) -> dict:
    """Sang loc anomaly. Moi finding la CANDIDATE, khong phai ket luan.

    loai_tru: tap cot khong tham gia G1. Suy tu metadata nguon
    (RAW_FILE_SPECS.key_columns + TARGET_COLUMN neu co), khong hard-code.
    """
    muc: list[dict] = []
    n = int(len(df))

    def them(loai, cot, bang_chung, so_ban_ghi, ty_le, handoff, extra=None):
        ban_ghi = {
            "loai": loai, "cot": cot, "bang_chung": bang_chung,
            "so_ban_ghi": so_ban_ghi, "ty_le": ty_le, "handoff": handoff,
            "quy_tac": loai.split(" ")[0],
        }
        if extra:
            ban_ghi.update(extra)
        muc.append(ban_ghi)

    # G1 - HEURISTIC SCREENING cho candidate sentinel.
    # Bon dieu kien: mode < p1 | mode > p99 | mode == max | mode == min.
    # Hai dieu kien cuc tri la bat buoc: khi mot gia tri lap chiem hon 1 % so
    # ban ghi, chinh no chiem luon phan vi 99 nen "mode > p99" that bai o bien.
    # G1 CHI sang loc cot do luong. Cot khoa va cot muc tieu bi loai theo vai
    # tro cot - structural exclusion, khong phai loc theo du lieu.
    for col in sorted(d):
        if col in loai_tru:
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
            "G1 candidate anomaly - candidate sentinel", col,
            f"mode = {st['mode']}; kich hoat boi: {', '.join(kich_hoat)}; "
            f"p1 = {p1}, p99 = {p99}, min = {st['min']}, max = {st['max']}, "
            f"median = {st['median']}",
            st["mode_tan_so"], st["mode_ty_le"], "handoff for PHASE 2",
            extra={
                "gia_tri": st["mode"], "tan_so": st["mode_tan_so"],
                "tan_so_phan_tram": st["mode_ty_le"] * 100, "mode": st["mode"],
                "p1": p1, "p99": p99, "min": st["min"], "max": st["max"],
                "median": st["median"], "triggered_by": kich_hoat,
                "classification": "candidate sentinel / candidate anomaly",
                "semantic_interpretation": "unresolved - downstream",
                "no_transformation_in_step": True,
            },
        )

    # G2 - cot co gia tri am. KHONG tu phan loai cai nao hop le: viec do can
    # ngu nghia thoi gian, thuoc STEP 1.6.
    for col in sorted(d):
        if d[col].get("so_am", 0) > 0:
            them("G2 observed anomaly - co gia tri am", col,
                 f"min = {d[col]['min']}; mo ta chinh thuc: {mo_ta.get(col, 'khong co mo ta')}",
                 d[col]["so_am"], d[col]["ty_le_am"], "handoff for STEP 1.6 va PHASE 2")

    # G3 - ty le gia tri 0 cao. Dung cua so hien thi da duyet, khong dat nguong
    # chat luong du lieu moi.
    co_0 = sorted((col for col in d if d[col].get("so_bang_0", 0) > 0),
                  key=lambda x: (-d[x]["ty_le_bang_0"], x))[:top_n]
    for col in co_0:
        them("G3 observed anomaly - ty le gia tri 0 cao", col,
             f"ty le 0 = {d[col]['ty_le_bang_0']:.6f}; mo ta: {mo_ta.get(col, 'khong co mo ta')}",
             d[col]["so_bang_0"], d[col]["ty_le_bang_0"], "handoff for PHASE 2")

    # G4 - hang muc lech voi mo ta chinh thuc, va cac token can quet.
    for col in sorted(e):
        desc = (mo_ta.get(col) or "").upper()
        for row in e[col]["tan_so"]:
            hm = row["hang_muc"]
            hoa = hm.upper().strip()
            la_token = hoa in TOKEN_QUET
            rong = hm.strip() == ""
            ngoai_mo_ta = hoa not in desc
            if la_token or rong or ngoai_mo_ta:
                ly_do = []
                if la_token:
                    ly_do.append("khop token can quet")
                if rong:
                    ly_do.append("chuoi rong hoac chi gom dau cach")
                if ngoai_mo_ta:
                    ly_do.append("khong xuat hien trong mo ta chinh thuc")
                them("G4 candidate anomaly - hang muc lech voi mo ta", col,
                     f"hang muc {hm!r}: " + "; ".join(ly_do),
                     row["so"], row["so"] / n, "handoff for PHASE 2")

    # G5 - ky tu dieu khien trong gia tri hang muc.
    for col in sorted(e):
        s = df[col].astype(object) if str(df[col].dtype) == "category" else df[col]
        xau = [str(v) for v in s.dropna().unique()
               if any(ch in _KY_TU_XUONG_DONG for ch in str(v))
               or any(unicodedata.category(ch) in ("Cc", "Cf") for ch in str(v))]
        if xau:
            anh_huong = int(s.isin(xau).sum())
            them("G5 observed anomaly - ky tu dieu khien trong gia tri", col,
                 f"{len(xau)} gia tri chua ky tu dieu khien hoac xuong dong Unicode",
                 anh_huong, anh_huong / n, "handoff for PHASE 2")

    # G6 - cot chi co dung mot gia tri phan biet.
    for col in a["cot_theo_thu_tu"]:
        if a["nunique_bo_nan"][col] == 1:
            them("G6 observed anomaly - cot hang", col,
                 "chi co dung 1 gia tri phan biet tren toan bo bang", n, 1.0,
                 "handoff for PHASE 2")

    # G7 - cot missing 100 %.
    for col in a["cot_theo_thu_tu"]:
        if c["ty_le_missing"][col] == 1.0:
            them("G7 observed anomaly - cot rong hoan toan", col,
                 "ty le missing = 100 %", c["so_missing"][col], 1.0, "handoff for PHASE 2")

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
            "cot": sorted(loai_tru),
            "ban_chat": (
                "STRUCTURAL EXCLUSION theo vai tro cot. G1 chi sang loc cot DO LUONG; cot "
                "khoa va cot muc tieu khong phai bien do luong. Danh sach suy tu metadata "
                "nguon RAW_FILE_SPECS.key_columns cong TARGET_COLUMN neu bang co, KHONG "
                "hard-code danh sach rieng."
            ),
        },
        "g1_han_che_phuong_phap": [
            ("Sentinel nam GIUA dai gia tri ma khong phai cuc tri thi bon dieu kien khong bat "
             "duoc. Cach tinh lai p1/p99 sau khi loai mode KHONG duoc hien thuc hoa. Cau hoi mo."),
            ("Hai nhanh cuc tri co failure mode tren bien NHI PHAN va bien BI CHAN: voi cot chi "
             "nhan {0, 1} ma 0 chiem da so thi mode == min la he qua hien nhien cua mien gia tri, "
             "khong phai tin hieu sentinel. Da ghi nhan tu STEP 1.2; Owner KHONG phe duyet va "
             "them dieu kien. Ban giao PHASE 2."),
        ],
        "g8_trang_thai": (
            "KHONG AP DUNG trong lan chay nay: tu dien chinh thuc khong khai bao quan he "
            "cong/tru giua cac cot duoi dang may doc duoc. Kiem thu cong ban giao PHASE 2."
        ),
    }


# --------------------------------------------------------------------------
# Evidence
# --------------------------------------------------------------------------


def ghi_evidence(path: Path, ev: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(ev, sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )


# --------------------------------------------------------------------------
# Figure
# --------------------------------------------------------------------------


def luu_figure(fig, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=100, bbox_inches="tight", metadata={"Software": None})
    plt.close(fig)


def ve_hist(ax, s: pd.Series, ten: str, gioi_han_p99: bool = False) -> None:
    v = s.dropna()
    if gioi_han_p99 and len(v) > 0:
        hi = np.percentile(v, 99)
        v_ve = v[(v >= v.min()) & (v <= hi)]
        ax.set_xlabel(f"{ten}\n(khung hien thi toi phan vi 99; duoi tren nam ngoai khung)")
    else:
        v_ve = v
        ax.set_xlabel(ten)
    ax.hist(v_ve, bins=50, color=MAU["c0"])
    ax.set_ylabel("So dong")


def ve_missingness(ax, c: dict, cols: list[str], tieu_de: str) -> None:
    ax.bar(range(len(cols)), [c["ty_le_missing"][k] * 100 for k in cols],
           color=MAU["c0"], width=0.8)
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels(cols, rotation=90, fontsize=7)
    ax.set_ylabel("Ty le missing (%)")
    ax.set_title(tieu_de)


def ve_tan_so(ax, rows: list[dict], tieu_de: str, nhan_dai: int = 26) -> None:
    ax.barh(range(len(rows)), [r["so"] for r in rows], color=MAU["c0"])
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r["hang_muc"][:nhan_dai] for r in rows], fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("So dong")
    ax.set_title(tieu_de, fontsize=10)


# --------------------------------------------------------------------------
# Validation helpers
# --------------------------------------------------------------------------


def kiem_bang_markdown(md: str) -> tuple[int, int]:
    """Tra ve (so bang, so dong lech so o). Bo qua ky tu | da escape."""
    def n_o(line: str) -> int:
        return re.sub(r"\\\|", "\x00", line).strip().strip("|").count("|") + 1

    lines, lech, so_bang, i = md.split("\n"), 0, 0, 0
    while i < len(lines):
        if (lines[i].strip().startswith("|") and i + 1 < len(lines)
                and re.fullmatch(r"\|[\s:|-]+\|", lines[i + 1].strip())):
            so_bang += 1
            rong, j = n_o(lines[i]), i
            while j < len(lines) and lines[j].strip().startswith("|"):
                if j != i + 1 and n_o(lines[j]) != rong:
                    lech += 1
                j += 1
            i = j
        else:
            i += 1
    return so_bang, lech


def ky_tu_dieu_khien(s: str) -> int:
    return sum(1 for ch in s if unicodedata.category(ch) in ("Cc", "Cf") and ch != "\n")


def anchor_treo(md: str) -> list[str]:
    anchors = re.findall(r"\]\(#([^)]+)\)", md)
    heads = set()
    for ln in md.split("\n"):
        if ln.startswith("#"):
            t = ln.lstrip("#").strip().lower()
            heads.add(re.sub(r"[^\w\sÀ-ỹ-]", "", t).replace(" ", "-"))
    return [x for x in anchors if x not in heads]


def quet_ast(src: str) -> dict:
    """Quet AST - LUOI AN TOAN, khong phai bang chung.

    Tra ve danh sach de tham dinh ngu nghia, KHONG tu ket luan vi pham.
    Ly do: dem dong, missingness, boolean mask va cardinality deu hop phap
    dung phep toan aggregation o hat hien tai. Mot checker chi dem ten ham
    se bao dong sai hang loat.
    """
    cay = ast.parse(src)
    da_import: set[str] = set()
    goi_cam: set[str] = set()
    merge: list[str] = []
    groupby: list[str] = []

    for nut in ast.walk(cay):
        if isinstance(nut, ast.Import):
            da_import.update(al.name.split(".")[0] for al in nut.names)
        elif isinstance(nut, ast.ImportFrom) and nut.module:
            da_import.add(nut.module.split(".")[0])
        elif isinstance(nut, ast.Attribute):
            if nut.attr in ("cwd", "getcwd", "getpid"):
                goi_cam.add(nut.attr)
        elif isinstance(nut, ast.Call) and isinstance(nut.func, ast.Attribute):
            ten = nut.func.attr
            if ten in ("merge", "join"):
                merge.append(f"dong {nut.lineno}: .{ten}(")
            elif ten == "groupby":
                arg = ast.unparse(nut.args[0]) if nut.args else "?"
                groupby.append(f"dong {nut.lineno}: .groupby({arg})")

    return {
        "module_cam_da_import": sorted(da_import & MODULE_CAM),
        "goi_doc_may_hoac_thu_muc": sorted(goi_cam),
        "loi_goi_merge_join": sorted(merge),
        "loi_goi_groupby": sorted(groupby),
        "ghi_chu": (
            "LUOI AN TOAN. Danh sach nay phai duoc tham dinh bang sau chieu: grain, join "
            "registry, intent, purpose, output_purpose, column provenance. Ban than mot loi "
            "goi .sum()/.mean()/.agg()/.groupby() KHONG phai vi pham."
        ),
    }
