"""Nạp dữ liệu thô và kiểm tra toàn vẹn.

Dữ liệu thô là **bất biến**. Module này chỉ đọc, không bao giờ ghi đè file trong
``data/raw``. Mọi con số kỳ vọng dưới đây đã được đo thực tế ở STEP 0.4 bằng trình
đọc CSV của pandas, không phải chép từ tài liệu.
"""

from __future__ import annotations

import csv
import hashlib
from dataclasses import dataclass
from pathlib import Path

from .paths import DATA_RAW

CHECKSUM_FILE = DATA_RAW / "CHECKSUMS.txt"

# Kích thước khối khi đọc nhị phân để băm và đếm dòng.
_CHUNK_BYTES = 8 << 20


@dataclass(frozen=True)
class RawFileSpec:
    """Đặc tả một file thô. Số liệu đo thực tế ngày 2026-09-25."""

    rows: int
    columns: int
    key_columns: tuple[str, ...]
    encoding: str = "utf-8"


# Tổng 58.441.149 dòng dữ liệu trên 7 bảng sinh feature.
RAW_FILE_SPECS: dict[str, RawFileSpec] = {
    "application_train.csv": RawFileSpec(
        rows=307_511, columns=122, key_columns=("SK_ID_CURR", "TARGET")
    ),
    "bureau.csv": RawFileSpec(
        rows=1_716_428, columns=17, key_columns=("SK_ID_CURR", "SK_ID_BUREAU")
    ),
    "bureau_balance.csv": RawFileSpec(
        rows=27_299_925, columns=3, key_columns=("SK_ID_BUREAU",)
    ),
    "previous_application.csv": RawFileSpec(
        rows=1_670_214, columns=37, key_columns=("SK_ID_CURR", "SK_ID_PREV")
    ),
    "installments_payments.csv": RawFileSpec(
        rows=13_605_401, columns=8, key_columns=("SK_ID_CURR", "SK_ID_PREV")
    ),
    "POS_CASH_balance.csv": RawFileSpec(
        rows=10_001_358, columns=8, key_columns=("SK_ID_CURR", "SK_ID_PREV")
    ),
    "credit_card_balance.csv": RawFileSpec(
        rows=3_840_312, columns=23, key_columns=("SK_ID_CURR", "SK_ID_PREV")
    ),
    # Từ điển dữ liệu chính thức. KHÔNG phải UTF-8 - phải đọc bằng latin-1,
    # đọc bằng utf-8 sẽ lỗi giải mã.
    "HomeCredit_columns_description.csv": RawFileSpec(
        rows=219, columns=5, key_columns=("Table", "Row"), encoding="latin-1"
    ),
}

# Phân bố biến mục tiêu, đo thực tế trên application_train.csv.
TARGET_CLASS_COUNTS = {0: 282_686, 1: 24_825}
TARGET_POSITIVE_RATE = 0.080729

# --------------------------------------------------------------------------
# Lỗi trong từ điển chính thức của Home Credit
# --------------------------------------------------------------------------
# Ba sai sót đã xác minh ở STEP 0.4. Đây là lỗi của tài liệu gốc, KHÔNG phải lỗi
# dữ liệu. PHASE 1 phải áp bảng sửa tên này trước khi ghép mô tả vào tên cột,
# nếu không 8 cột khóa sẽ mất mô tả.
#
#   1. "SK_ID_PREV " thừa một dấu cách ở cuối, xuất hiện ở 4 bảng.
#   2. "SK_BUREAU_ID" bị viết đảo, tên thật là "SK_ID_BUREAU", ở 2 bảng.
#   3. "NFLAG_MICRO_CASH" có mô tả cho previous_application.csv nhưng cột này
#      KHÔNG tồn tại trong file. Đây là lý do từ điển có 38 mô tả còn file chỉ
#      có 37 cột.
DICTIONARY_NAME_FIXES = {
    "SK_ID_PREV ": "SK_ID_PREV",
    "SK_BUREAU_ID": "SK_ID_BUREAU",
}

DICTIONARY_PHANTOM_COLUMNS = ("NFLAG_MICRO_CASH",)


def sha256_of(path: Path) -> str:
    """Băm SHA-256 theo từng khối, không nạp cả file vào bộ nhớ."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while block := handle.read(_CHUNK_BYTES):
            digest.update(block)
    return digest.hexdigest()


def count_data_rows(path: Path) -> int:
    """Đếm số dòng dữ liệu (không tính dòng tiêu đề).

    Dùng phép đếm ký tự xuống dòng vì nhanh hơn pandas nhiều lần. Cách này chỉ
    đúng khi không có ô nào chứa ký tự xuống dòng - điều này đã được đối chiếu
    với pandas trên cả 8 file ở STEP 0.4 và khớp tuyệt đối.
    """
    newlines = 0
    with path.open("rb") as handle:
        while block := handle.read(_CHUNK_BYTES):
            newlines += block.count(b"\n")
    return newlines - 1


def read_header(path: Path, encoding: str) -> list[str]:
    """Đọc tên cột từ dòng tiêu đề, dùng trình đọc CSV để xử lý ô có dấu nháy."""
    with path.open("r", encoding=encoding, newline="") as handle:
        return next(csv.reader(handle))


def write_checksums() -> Path:
    """Ghi CHECKSUMS.txt theo định dạng của ``shasum -a 256``."""
    lines = [
        f"{sha256_of(DATA_RAW / name)}  {name}" for name in sorted(RAW_FILE_SPECS)
    ]
    CHECKSUM_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return CHECKSUM_FILE


def read_checksums() -> dict[str, str]:
    """Đọc CHECKSUMS.txt thành ánh xạ tên file -> mã băm."""
    result: dict[str, str] = {}
    for line in CHECKSUM_FILE.read_text(encoding="utf-8").splitlines():
        if line.strip():
            digest, name = line.split(maxsplit=1)
            result[name.strip()] = digest
    return result


def verify_raw_data() -> list[str]:
    """Kiểm tra toàn vẹn dữ liệu thô. Trả về danh sách sự cố, rỗng nghĩa là đạt.

    Kiểm tra bốn lớp: file có mặt, mã băm khớp, số dòng khớp, cấu trúc cột khớp.
    """
    problems: list[str] = []

    if not CHECKSUM_FILE.is_file():
        return [f"Thiếu {CHECKSUM_FILE.name}, chạy write_checksums() trước"]
    expected_digests = read_checksums()

    for name, spec in RAW_FILE_SPECS.items():
        path = DATA_RAW / name

        if not path.is_file():
            problems.append(f"{name}: thiếu file")
            continue

        digest = sha256_of(path)
        if digest != expected_digests.get(name):
            problems.append(
                f"{name}: mã băm đổi (nhận {digest[:16]}..., "
                f"chờ {str(expected_digests.get(name))[:16]}...)"
            )

        rows = count_data_rows(path)
        if rows != spec.rows:
            problems.append(f"{name}: {rows:,} dòng, chờ {spec.rows:,}")

        header = read_header(path, spec.encoding)
        if len(header) != spec.columns:
            problems.append(f"{name}: {len(header)} cột, chờ {spec.columns}")

        missing = [col for col in spec.key_columns if col not in header]
        if missing:
            problems.append(f"{name}: thiếu cột khóa {missing}")

    return problems
