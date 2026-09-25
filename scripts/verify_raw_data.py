"""Kiểm tra toàn vẹn dữ liệu thô trong data/raw.

Đọc toàn bộ 2,5 GB nên mất khoảng nửa phút. Chạy từ gốc dự án:

    .venv/bin/python scripts/verify_raw_data.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import config  # noqa: E402
from src.loading import RAW_FILE_SPECS, verify_raw_data  # noqa: E402


def main() -> int:
    print(f"Kiểm tra {len(RAW_FILE_SPECS)} file trong data/raw ...")
    problems = verify_raw_data()

    if problems:
        print(f"\nKHÔNG ĐẠT — {len(problems)} sự cố:")
        for item in problems:
            print(f"  - {item}")
        return 1

    feature_rows = sum(
        spec.rows
        for name, spec in RAW_FILE_SPECS.items()
        if name != config.COLUMNS_DESCRIPTION_TABLE
    )
    print(f"\nĐẠT — {len(RAW_FILE_SPECS)}/{len(RAW_FILE_SPECS)} file.")
    print("Đã kiểm: file có mặt, mã băm SHA-256, số dòng, số cột, cột khóa.")
    print(f"7 bảng sinh feature: {feature_rows:,} dòng.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
