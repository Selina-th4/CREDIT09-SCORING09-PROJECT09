"""Storage checks of the output directories of the analysis step: each reports an extra file, never a missing one."""

from src.models import artifacts


def test_rank_stability_directory_with_its_output_and_marker_has_no_violation(tmp_path):
    (tmp_path / artifacts.UD58_OUTPUT_NAME).write_bytes(b"{}\n")
    (tmp_path / artifacts.UD58_BLOCKED_NAME).write_bytes(b"")
    assert artifacts.ud58_storage_violations(tmp_path) == []


def test_empty_rank_stability_directory_has_no_violation(tmp_path):
    assert artifacts.ud58_storage_violations(tmp_path) == []


def test_rank_stability_directory_reports_an_extra_file_and_a_folder(tmp_path):
    (tmp_path / artifacts.UD58_OUTPUT_NAME).write_bytes(b"{}\n")
    (tmp_path / "importances.json").write_bytes(b"{}\n")
    (tmp_path / "work").mkdir()
    assert artifacts.ud58_storage_violations(tmp_path) == ["importances.json", "work"]


def test_rank_stability_directory_reports_a_link(tmp_path):
    (tmp_path / "target.json").write_bytes(b"{}\n")
    (tmp_path / artifacts.UD58_OUTPUT_NAME).symlink_to(tmp_path / "target.json")
    assert artifacts.ud58_storage_violations(tmp_path) == ["target.json", artifacts.UD58_OUTPUT_NAME]


def test_comparison_directory_does_not_accept_the_rank_stability_output(tmp_path):
    (tmp_path / artifacts.UD58_OUTPUT_NAME).write_bytes(b"{}\n")
    assert artifacts.comparison_storage_violations(tmp_path) == [artifacts.UD58_OUTPUT_NAME]
