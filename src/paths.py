"""Đường dẫn của dự án.

Mọi module khác lấy đường dẫn từ đây, không tự ghép chuỗi đường dẫn và không
hard-code đường dẫn tuyệt đối. Nhờ vậy dự án chạy được ở bất kỳ vị trí nào trên đĩa.
"""

from __future__ import annotations

from pathlib import Path

# src/paths.py -> src/ -> gốc dự án
PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data"
DATA_RAW = DATA_DIR / "raw"
DATA_INTERIM = DATA_DIR / "interim"
DATA_PROCESSED = DATA_DIR / "processed"

ARTIFACTS_DIR = PROJECT_ROOT / "artifacts"
DOCS_DIR = PROJECT_ROOT / "docs"
PLANS_DIR = PROJECT_ROOT / "plans"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"
SCRIPTS_DIR = PROJECT_ROOT / "scripts"

# Thư mục ghi ra trong quá trình chạy pipeline. data/raw KHÔNG nằm ở đây vì
# dữ liệu thô là bất biến, do người dùng đặt vào, không do pipeline tạo.
WRITABLE_DIRS = (DATA_INTERIM, DATA_PROCESSED, ARTIFACTS_DIR)


def ensure_writable_dirs() -> None:
    """Tạo các thư mục đầu ra nếu chưa có. An toàn khi gọi nhiều lần."""
    for directory in WRITABLE_DIRS:
        directory.mkdir(parents=True, exist_ok=True)
