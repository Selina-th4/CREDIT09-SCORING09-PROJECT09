from __future__ import annotations

import pyarrow as pa

from src import config
from src.contracts import feature_contract as fc
from src.contracts import leakage_audit as la

ID = config.ID_COLUMN
TARGET = config.TARGET_COLUMN
FAIRNESS_COLUMNS = (ID, *config.FAIRNESS_ONLY_COLUMNS)
SOURCE_TABLES = [config.APPLICATION_TABLE]
GRAIN_PATH = [ID]


def block_columns(names: list) -> list:
    return [n for n in names if n not in fc.EXCLUDED_SOURCE_COLUMNS]


def _by_id(table: pa.Table) -> pa.Table:
    return table.sort_by([(ID, "ascending")]).replace_schema_metadata(None)


def build_block(table: pa.Table) -> pa.Table:
    return _by_id(table.select(block_columns(table.column_names)))


def build_fairness(table: pa.Table) -> pa.Table:
    return _by_id(table.select(list(FAIRNESS_COLUMNS)))


def kind_of(name: str) -> str:
    if name == ID:
        return "key"
    if name == TARGET:
        return "label"
    return "predictor"


def contract_entries(schema: pa.Schema, assessments: dict) -> list:
    entries = []
    for order, field in enumerate(schema):
        kind = kind_of(field.name)
        entries.append({
            "name": field.name,
            "order": order,
            "dtype": str(field.type),
            "categories": None,
            "kind": kind,
            "source_tables": list(SOURCE_TABLES),
            "source_columns": [field.name],
            "transform_ref": "identity",
            "grain_path": list(GRAIN_PATH),
            "ablation_groups": list(fc.ABLATION_GROUPS),
            "leakage": la.feature_leakage(assessments, field.name, kind),
            "missing_semantics": "UNRESOLVED" if kind == "predictor" else fc.NOT_APPLICABLE,
            "is_raw_input": True,
            "derived_from": [],
        })
    return entries
