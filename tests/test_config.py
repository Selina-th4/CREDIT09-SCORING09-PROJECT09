"""Bảo vệ các hằng số đã được Owner chốt.

Đây là test hồi quy thuần: nếu ai đó sửa giá trị trong ``src/config.py``, test ở đây
fail và thông điệp lỗi nêu rõ quyết định nào bị vi phạm.

Các test này không đọc dữ liệu, không chạm mạng, không phụ thuộc thứ tự chạy và
không để lại tác dụng phụ. Giá trị luôn được đọc trực tiếp từ ``src.config`` — không
chép lại một bản sao khác của cấu hình ở đây.
"""

from src import config


def test_seed_giu_nguyen_42():
    assert config.SEED == 42, (
        "DEC-045: random seed chính thức của dự án là 42. Mọi thành phần ngẫu nhiên "
        "có hỗ trợ seed phải dùng seed 42, hoặc một giá trị dẫn xuất được quy định rõ "
        "từ seed 42. Đây là quyết định về khả năng tái lập, không phải seed 'tối ưu'. "
        f"Giá trị hiện tại: {config.SEED!r}"
    )


def test_holdout_ratio_giu_nguyen_20_phan_tram():
    assert config.HOLDOUT_RATIO == 0.20, (
        "DEC-041: Holdout độc lập chiếm 20 %, Development chiếm 80 %. Holdout được "
        "niêm phong trong PHASE 2 và PHASE 3, mở đúng một lần ở PHASE 4. "
        f"Giá trị hiện tại: {config.HOLDOUT_RATIO!r}"
    )


def test_n_folds_giu_nguyen_5():
    assert config.N_FOLDS == 5, (
        "DEC-041: Development dùng 5-fold Stratified Cross-Validation. "
        f"Giá trị hiện tại: {config.N_FOLDS!r}"
    )
