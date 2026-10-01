import pyarrow as pa
import pyarrow.parquet as pq

from src.pipeline.staging import (
    compare_tables, key_sequence_sha256, key_uniqueness, na_token_counts, oracle_passed, read_raw_text,
    stage_table,
)

CSV = "SK_ID,AMOUNT,FLAG,NAME\n1,1.5,0,Alpha\n2,,1, Beta\n3,-0.0,0,\n4,2e3,1,alpha\n"


def _stage(tmp_path, text=CSV):
    csv_path = tmp_path / "t.csv"
    csv_path.write_text(text, encoding="utf-8")
    parquet = tmp_path / "t.parquet"
    stage_table(csv_path, parquet, "utf-8")
    return csv_path, parquet


def test_staged_table_matches_source(tmp_path):
    csv_path, parquet = _stage(tmp_path)
    oracle = compare_tables(read_raw_text(csv_path, "utf-8"), pq.read_table(parquet))
    assert oracle_passed(oracle)


def test_seventeen_digit_values_are_parsed_exactly(tmp_path):
    text = "SK_ID,EXT\n1,0.08303696739132256\n2,0.035792000000000004\n3,41955.407999999996\n"
    csv_path, parquet = _stage(tmp_path, text)
    assert pq.read_table(parquet).column("EXT").to_pylist() == [
        0.08303696739132256, 0.035792000000000004, 41955.407999999996]
    assert oracle_passed(compare_tables(read_raw_text(csv_path, "utf-8"), pq.read_table(parquet)))


def test_oracle_detects_changed_value(tmp_path):
    csv_path, parquet = _stage(tmp_path)
    table = pq.read_table(parquet)
    amounts = table.column("AMOUNT").to_pylist()
    amounts[0] = 1.25
    table = table.set_column(1, "AMOUNT", pa.array(amounts))
    oracle = compare_tables(read_raw_text(csv_path, "utf-8"), table)
    assert oracle["numeric_mismatches"] == 1
    assert not oracle_passed(oracle)


def test_oracle_detects_value_turned_into_null(tmp_path):
    csv_path, parquet = _stage(tmp_path)
    table = pq.read_table(parquet)
    amounts = table.column("AMOUNT").to_pylist()
    amounts[0] = None
    table = table.set_column(1, "AMOUNT", pa.array(amounts, type=pa.float64()))
    oracle = compare_tables(read_raw_text(csv_path, "utf-8"), table)
    assert oracle["missing_mismatches"] == 1
    assert not oracle_passed(oracle)


def test_oracle_detects_null_turned_into_value(tmp_path):
    csv_path, parquet = _stage(tmp_path)
    table = pq.read_table(parquet)
    amounts = table.column("AMOUNT").to_pylist()
    assert amounts[1] is None
    amounts[1] = 7.0
    table = table.set_column(1, "AMOUNT", pa.array(amounts, type=pa.float64()))
    oracle = compare_tables(read_raw_text(csv_path, "utf-8"), table)
    assert oracle["missing_mismatches"] == 1
    assert not oracle_passed(oracle)


def test_integer_overflow_is_recorded_as_parse_error(tmp_path):
    csv_path = tmp_path / "t.csv"
    csv_path.write_text("N\n99999999999999999999\n", encoding="utf-8")
    staged = pa.table({"N": pa.array([1], type=pa.int64())})
    oracle = compare_tables(read_raw_text(csv_path, "utf-8"), staged)
    assert oracle["parse_errors"] == ["N"]
    assert not oracle_passed(oracle)


def test_oracle_detects_lost_sign_of_zero(tmp_path):
    csv_path, parquet = _stage(tmp_path)
    table = pq.read_table(parquet)
    amounts = table.column("AMOUNT").to_pylist()
    assert str(amounts[2]) == "-0.0"
    amounts[2] = 0.0
    table = table.set_column(1, "AMOUNT", pa.array(amounts, type=pa.float64()))
    assert compare_tables(read_raw_text(csv_path, "utf-8"), table)["numeric_mismatches"] == 1


def test_oracle_detects_missing_shift_and_string_change(tmp_path):
    csv_path, parquet = _stage(tmp_path)
    table = pq.read_table(parquet)
    names = table.column("NAME").to_pylist()
    names[1], names[2] = "Beta", "x"
    table = table.set_column(3, "NAME", pa.array(names))
    oracle = compare_tables(read_raw_text(csv_path, "utf-8"), table)
    assert oracle["string_mismatches"] == 1
    assert oracle["missing_mismatches"] == 1


def test_oracle_detects_dropped_row_and_reordered_columns(tmp_path):
    csv_path, parquet = _stage(tmp_path)
    raw = read_raw_text(csv_path, "utf-8")
    table = pq.read_table(parquet)
    assert not compare_tables(raw, table.slice(0, 3))["rows_equal"]
    assert not compare_tables(raw, table.select(["AMOUNT", "SK_ID", "FLAG", "NAME"]))["columns_equal"]


def test_writer_is_deterministic(tmp_path):
    csv_path = tmp_path / "t.csv"
    csv_path.write_text(CSV, encoding="utf-8")
    stage_table(csv_path, tmp_path / "a.parquet", "utf-8")
    stage_table(csv_path, tmp_path / "b.parquet", "utf-8")
    assert (tmp_path / "a.parquet").read_bytes() == (tmp_path / "b.parquet").read_bytes()


def test_na_tokens_are_counted(tmp_path):
    csv_path = tmp_path / "t.csv"
    csv_path.write_text("A,B\nNA,1\nx,NULL\n,2\n", encoding="utf-8")
    assert na_token_counts(read_raw_text(csv_path, "utf-8")) == {"A=NA": 1, "B=NULL": 1}


def test_key_sequence_and_uniqueness(tmp_path):
    csv_path, parquet = _stage(tmp_path)
    raw, staged = read_raw_text(csv_path, "utf-8"), pq.read_table(parquet)
    assert key_sequence_sha256(raw, ("SK_ID",)) == key_sequence_sha256(staged, ("SK_ID",))
    assert key_sequence_sha256(staged, ("SK_ID",)) != key_sequence_sha256(staged.take([1, 0, 2, 3]), ("SK_ID",))
    assert key_uniqueness(staged.to_pandas(), ("FLAG",)) == {"duplicated_rows": 4, "distinct": 2}
