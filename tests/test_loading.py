"""Kiểm tra bảng đặc tả dữ liệu thô.

Các test ở đây KHÔNG đọc 2,5 GB dữ liệu nên chạy tức thì. Việc kiểm tra toàn vẹn
file thật nằm ở ``scripts/verify_raw_data.py``.
"""

from src import config
from src.loading import (
    DICTIONARY_NAME_FIXES,
    DICTIONARY_PHANTOM_COLUMNS,
    RAW_FILE_SPECS,
    TARGET_CLASS_COUNTS,
    TARGET_POSITIVE_RATE,
)


def test_dac_ta_phu_dung_8_file_trong_pham_vi():
    assert set(RAW_FILE_SPECS) == set(config.REQUIRED_RAW_FILES)


def test_khong_dac_ta_file_da_bi_loai():
    for name in config.EXCLUDED_RAW_FILES:
        assert name not in RAW_FILE_SPECS


def test_tong_so_dong_cua_7_bang_sinh_feature():
    feature_tables = set(config.REQUIRED_RAW_FILES) - {config.COLUMNS_DESCRIPTION_TABLE}
    total = sum(RAW_FILE_SPECS[name].rows for name in feature_tables)
    assert total == 58_441_149


def test_bang_goc_mang_bien_muc_tieu_va_khoa():
    spec = RAW_FILE_SPECS[config.APPLICATION_TABLE]
    assert config.TARGET_COLUMN in spec.key_columns
    assert config.ID_COLUMN in spec.key_columns
    assert spec.rows == 307_511


def test_phan_bo_lop_khop_ty_le_vo_no():
    total = sum(TARGET_CLASS_COUNTS.values())
    assert total == RAW_FILE_SPECS[config.APPLICATION_TABLE].rows
    assert abs(TARGET_CLASS_COUNTS[1] / total - TARGET_POSITIVE_RATE) < 1e-6


def test_tu_dien_doc_bang_latin1_khong_phai_utf8():
    # Đọc bằng utf-8 sẽ lỗi giải mã, đã xác minh ở STEP 0.4.
    assert RAW_FILE_SPECS[config.COLUMNS_DESCRIPTION_TABLE].encoding == "latin-1"


def test_bang_sua_ten_cot_sai_trong_tu_dien():
    # Ba sai sót của tài liệu gốc Home Credit.
    assert DICTIONARY_NAME_FIXES["SK_ID_PREV "] == "SK_ID_PREV"
    assert DICTIONARY_NAME_FIXES["SK_BUREAU_ID"] == "SK_ID_BUREAU"
    assert "NFLAG_MICRO_CASH" in DICTIONARY_PHANTOM_COLUMNS


def test_moi_bang_phu_deu_co_khoa_noi_ve_khach_hang_hoac_khoan_vay():
    for name, spec in RAW_FILE_SPECS.items():
        if name in (config.APPLICATION_TABLE, config.COLUMNS_DESCRIPTION_TABLE):
            continue
        assert spec.key_columns, f"{name} chưa khai báo cột khóa"
        assert any(
            key in spec.key_columns
            for key in (config.ID_COLUMN, "SK_ID_BUREAU", "SK_ID_PREV")
        ), f"{name} không có khóa nối"
