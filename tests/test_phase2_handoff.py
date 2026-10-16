import copy
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

from src.paths import PROJECT_ROOT
from src.pipeline import splits

SCRIPT = PROJECT_ROOT / "scripts/phase2_handoff.py"


@pytest.fixture(scope="module")
def hb():
    spec = importlib.util.spec_from_file_location("phase2_handoff", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# ---------------------------------------------------------------- fixed inputs


def _blocks():
    return {"application": ["SK_ID_CURR", "TARGET", "A1"], "bureau": ["SK_ID_CURR", "B1"],
            "bureau_balance": ["SK_ID_CURR", "BB1"], "previous": ["SK_ID_CURR", "P1"],
            "installments": ["SK_ID_CURR", "I1"], "pos": ["SK_ID_CURR", "S1"], "card": ["SK_ID_CURR", "C1"]}


def _block_record(columns):
    checks = {"conservation": "PASS", "membership_equal": "PASS"}
    return {"columns": columns, "checks": checks,
            "development": {"path": "data/processed/blocks/x.parquet", "sha256": "d", "content_sha256": "dc"},
            "holdout": {"path": "vault/x.parquet", "file_sha256": "h", "content_sha256": "hc"}}


def _docs(hb):
    blocks = _blocks()
    table = list(dict.fromkeys(c for cols in blocks.values() for c in cols))
    entry = {field: None for field in hb.CONTRACT_FIELDS}
    docs = {
        "08": {"tables": {"application_train.csv": {"parquet": {"rows": hb.APPLICATION_ROWS_REQUIREMENT}}}},
        "09": {"membership": {"development": {"rows": 300_000}, "holdout": {"rows": 7_511},
                              "checks": {"duplicates_development": 0, "duplicates_holdout": 0, "extra": 0,
                                         "missing": 0, "overlap": 0, "union_equals_source": True}}},
        "10": {"block": _block_record(blocks["application"])},
        "11": {"blocks": {"bureau": _block_record(blocks["bureau"]),
                          "bureau_balance": _block_record(blocks["bureau_balance"])}},
        "12p": {"blocks": {"previous": _block_record(blocks["previous"])}},
        "12i": {"blocks": {"installments": _block_record(blocks["installments"])}},
        "13": {"blocks": {"pos": _block_record(blocks["pos"]), "card": _block_record(blocks["card"])}},
        "14": {"development": {"columns": table, "path": "data/processed/feature_table.parquet"},
               "contract": {"entries": len(table)},
               "checks": {"contract": {"columns": "PASS"},
                          "development": {"keys_equal_membership": "PASS", "development_rows": "PASS"}},
               "boundary_checks": {"conservation": "PASS"}},
        "FC": {"fields": list(hb.CONTRACT_FIELDS),
               "entries": [{**entry, "name": name, "order": i} for i, name in enumerate(table)]},
        "15q": {"leakage": {"statuses": list(hb.LEAKAGE_STATUSES), "audit_problems": [], "status_problems": [],
                            "signal_not_excluded_features": ["A1"], "audit_record_features": ["A1", "B1"],
                            "assessments": [{"status": "NOT_ASSESSABLE"}]}},
    }
    return docs


def _gate_names(gates):
    return {name: entry["status"] for name, entry in gates.items()}


# ---------------------------------------------------------------- signed constants


def test_signed_matrix_has_64_ids_72_components_and_the_recorded_states(hb):
    ids = [m["cf_id"] for m in hb.MATRIX]
    assert len(ids) == 64 == len(set(ids))
    states = [c["state"] for m in hb.MATRIX for c in m["components"]]
    assert len(states) == 72
    assert {s: states.count(s) for s in set(states)} == {
        hb.SU: 58, hb.HR: 6, hb.DLP: 3, hb.RES: 2, hb.AL: 2, hb.RECORDED_RESULT: 1}
    assert sum(1 for m in hb.MATRIX if len(m["components"]) == 2) == 8


def test_signed_subitems_and_entry_rows(hb):
    assert len(hb.SUBITEMS) == 34 == len({s["id"] for s in hb.SUBITEMS})
    assert all(s["state"] == hb.SU and s["owner_rationale"] for s in hb.SUBITEMS)
    na = [r["item"] for r in hb.ENTRY_ROWS if r["normalized"].startswith("not applicable")]
    assert [n.split(" ")[0] for n in na] == ["PEC-B-05", "PEC-B-07", "PEC-B-10", "PEC-D-06", "L1"]


def test_limitation_statements_are_the_exact_contract_strings(hb):
    assert hb.LIMITATION_PART_4 == ("the PHASE 2 pipeline was not rebuilt end to end from raw data to the final "
                                    "feature table in STEP 2.9, and that no such rebuild has been demonstrated")
    assert hb.LIMITATION_E6 == ("no rebuild of the whole pipeline from raw data to the final feature table has "
                                "been demonstrated, and none is possible today without a governance bypass the "
                                "Owner has prohibited or a LightGBM fit")


def test_accepted_not_recorded_edges_are_exactly_the_three_named(hb):
    assert sorted(hb.ACCEPTED_NOT_RECORDED.values()) == ["D-60 (1), C2-310", "D-60 (2), C2-311", "D-60 (3), C2-312"]


# ---------------------------------------------------------------- classification


@pytest.mark.parametrize("states, expected", [
    (["ODR", "PENDING_GATE"], "ODR"),
    (["PENDING_GATE", "UNMAPPED"], "PENDING_GATE"),
    (["UNMAPPED", "SEMANTICALLY UNRESOLVED"], "UNMAPPED"),
    (["RECORDED_RESULT", "SEMANTICALLY UNRESOLVED"], "NOT_DERIVABLE"),
    (["SEMANTICALLY UNRESOLVED", "HANDLING RESOLVED"], "CLASSIFIED"),
])
def test_row_class_follows_the_precedence(hb, states, expected):
    assert hb.derive_row_class([{"state": s} for s in states]) == expected


def test_a_covered_recorded_result_is_classified(hb):
    comps = [{"state": hb.RECORDED_RESULT, "coverage": {"covered": True}}, {"state": hb.SU}]
    assert hb.derive_row_class(comps) == hb.CLASSIFIED


def test_a_typed_row_class_that_differs_from_the_derived_one_fails(hb):
    matrix = [{"cf_id": "X", "components": [{"state": hb.PENDING_GATE}], "row_class": hb.CLASSIFIED}]
    assert hb.row_class_problems(matrix) == ["X: row_class CLASSIFIED differs from the derived PENDING_GATE"]


def test_coverage_needs_a_resolved_covering_row_and_the_n2_pass(hb):
    matrix = [{"cf_id": "CF-N2", "components": [{"state": hb.RES}]}]
    good = {"docs": {"08": {"n2": {"verdict": "PASS", "table": "application_train.csv"}}}}
    assert hb.coverage_record(good, matrix)["covered"]
    bad = copy.deepcopy(good)
    bad["docs"]["08"]["n2"]["verdict"] = "FAIL"
    assert not hb.coverage_record(bad, matrix)["covered"]
    unresolved = [{"cf_id": "CF-N2", "components": [{"state": hb.SU}]}]
    assert not hb.coverage_record(good, unresolved)["covered"]


def _matrix(hb, states_per_id, extra_problems=()):
    items = [{"cf_id": f"I{i}", "components": [{"state": s} for s in states],
              "row_class": hb.derive_row_class([{"state": s} for s in states])}
             for i, states in enumerate(states_per_id)]
    return {"items": items, "problems": list(extra_problems),
            "counts": {"ids": len(items), "components": sum(len(s) for s in states_per_id)}}


def _full_states(hb):
    return [[hb.SU]] * 56 + [[hb.SU, hb.HR]] * 8


def test_c10_passes_only_when_every_requirement_holds(hb):
    ok = {"status": hb.PASS}
    assert hb.gate_c10(_matrix(hb, _full_states(hb)), ok, ok)["status"] == hb.PASS


def test_c10_is_blocked_by_a_pending_gate_component_and_by_c5_c6(hb):
    ok = {"status": hb.PASS}
    states = _full_states(hb)
    states[0] = [hb.PENDING_GATE]
    assert hb.gate_c10(_matrix(hb, states), ok, ok)["status"] == hb.BLOCKED
    assert hb.gate_c10(_matrix(hb, _full_states(hb)), ok, {"status": hb.PENDING})["status"] == hb.BLOCKED


def test_c10_is_blocked_by_an_uncovered_recorded_result(hb):
    ok = {"status": hb.PASS}
    states = _full_states(hb)
    states[-1] = [hb.RECORDED_RESULT, hb.SU]
    gate = hb.gate_c10(_matrix(hb, states), ok, ok)
    assert gate["status"] == hb.BLOCKED and any("NOT_DERIVABLE" in p for p in gate["problems"])


def test_the_recorded_matrix_keeps_its_problems_for_c10(hb):
    matrix = _matrix(hb, _full_states(hb), ["x"])
    record = {"closure_matrix": matrix}
    assert hb.gate_c10(record["closure_matrix"], {"status": hb.PASS}, {"status": hb.PASS})["problems"][0] == "x"


def test_c10_fails_on_a_wrong_count_or_a_matrix_problem(hb):
    ok = {"status": hb.PASS}
    assert hb.gate_c10(_matrix(hb, _full_states(hb)[:-1]), ok, ok)["status"] == hb.FAIL
    assert hb.gate_c10(_matrix(hb, _full_states(hb), ["x"]), ok, ok)["status"] == hb.FAIL


def test_not_applicable_rows_need_a_reason_a_source_and_no_carry_forward_id(hb):
    row = {"item": "PEC-X", "source": "s", "quote": "q", "normalized": "not applicable (D-4)", "explanation": "r",
           "destination": "d", "decision_refs": "D-4"}
    assert hb.entry_lists([row], set())[2] == []
    assert hb.entry_lists([{**row, "explanation": ""}], set())[2]
    assert hb.entry_lists([{**row, "source": ""}], set())[2]
    assert hb.entry_lists([{**row, "item": "CF-X (STEP 2.8)"}], {"CF-X"})[2]
    review = {**row, "normalized": "DEFERRED TO LATER PHASE"}
    assert hb.entry_lists([review], set())[1] and not hb.entry_lists([review], set())[0]


# ---------------------------------------------------------------- hash chain


@pytest.mark.parametrize("recorded, produced, state", [
    ("a", "a", "EQUAL"), ("a", "b", "DIFFERENT"), (None, "a", "NOT RECORDED"), ("a", None, "NOT RECORDED")])
def test_edge_state(hb, recorded, produced, state):
    assert hb.edge_state(recorded, produced) == state


def test_only_individually_accepted_not_recorded_edges_pass(hb):
    edges = [{"consumer": "c", "artifact": "a", "state": "EQUAL"},
             {"consumer": "c", "artifact": "b", "state": "NOT RECORDED", "acceptance": "D-60 (1), C2-310",
              "consumer_value": None, "producer_value": "b" * 64}]
    assert hb.chain_problems(edges) == []
    assert hb.chain_problems(edges + [{"consumer": "c", "artifact": "x", "state": "NOT RECORDED"}])
    assert hb.chain_problems(edges + [{"consumer": "c", "artifact": "y", "state": "DIFFERENT"}])


def _chain(states):
    return {"edges": [{"group": "sealed block", "consumer": "c", "artifact": str(i), "state": s}
                      for i, s in enumerate(states)]}


def _c5_src(hb):
    docs = _docs(hb)
    docs["14"]["holdout"] = {"path": "vault/feature_table.parquet"}
    docs["09"]["artifacts"] = {splits.HOLDOUT_KEY: {"path": "vault/ids.parquet"}, "splits": {"sha256": "s"}}
    return {"docs": docs, "files": {splits.SPLITS_REL.as_posix(): "s"}}


def test_c5_passes_on_equal_records_and_fails_or_blocks_otherwise(hb):
    assert hb.gate_c5(_chain(["EQUAL", "EQUAL"]), _c5_src(hb))["status"] == hb.PASS
    assert hb.gate_c5(_chain(["EQUAL", "DIFFERENT"]), _c5_src(hb))["status"] == hb.FAIL
    assert hb.gate_c5(_chain(["EQUAL", "NOT RECORDED"]), _c5_src(hb))["status"] == hb.BLOCKED
    moved = _c5_src(hb)
    moved["files"][splits.SPLITS_REL.as_posix()] = "other"
    assert hb.gate_c5(_chain(["EQUAL"]), moved)["status"] == hb.FAIL


# ---------------------------------------------------------------- gates on fixed inputs


def test_c1_to_c4_pass_on_consistent_records(hb):
    docs = _docs(hb)
    assert [hb.gate_c1(docs)["status"], hb.gate_c2(docs)["status"], hb.gate_c3(docs)["status"],
            hb.gate_c4(docs)["status"]] == [hb.PASS] * 4
    assert hb.gate_c1(docs)["explained_differences"]["SK_ID_CURR"]["repeats"] == 6


@pytest.mark.parametrize("gate, breaker", [
    ("gate_c1", lambda d: d["14"]["development"]["columns"].append("EXTRA")),
    ("gate_c1", lambda d: d["13"]["blocks"]["card"]["columns"].append("A1")),
    ("gate_c1", lambda d: d["14"]["checks"]["contract"].update(columns="FAIL")),
    ("gate_c2", lambda d: d["09"]["membership"]["holdout"].update(rows=7_510)),
    ("gate_c2", lambda d: d["09"]["membership"]["checks"].update(overlap=1)),
    ("gate_c2", lambda d: d["11"]["blocks"]["bureau"]["checks"].update(conservation="FAIL")),
    ("gate_c3", lambda d: d["FC"]["entries"][0].pop("kind")),
    ("gate_c3", lambda d: d["FC"]["entries"][0].update({"whatif_editable": True})),
    ("gate_c4", lambda d: d["15q"]["leakage"]["audit_record_features"].remove("A1")),
    ("gate_c4", lambda d: d["15q"]["leakage"]["statuses"].pop()),
])
def test_one_broken_value_fails_its_gate(hb, gate, breaker):
    docs = _docs(hb)
    breaker(docs)
    assert getattr(hb, gate)(docs)["status"] == hb.FAIL


def test_a_missing_key_raises_instead_of_passing(hb):
    docs = _docs(hb)
    del docs["09"]["membership"]["checks"]
    with pytest.raises(KeyError):
        hb.gate_c2(docs)


def test_c6_needs_an_untouched_unlock_log_and_empty_recorded_scans(hb):
    docs = {key: {"access_scan": {"violations": []}, "scope_scan": []} for key in hb.SCAN_RECORDS}
    docs["15t"] = {"access_scan": [], "baseline_scan": []}
    src = {"docs": docs, "unlock": {"unlock_count": 0, "events": []}, "unlock_rel": "log.json"}
    assert hb.gate_c6(src)["status"] == hb.PASS
    opened = copy.deepcopy(src)
    opened["unlock"]["unlock_count"] = 1
    assert hb.gate_c6(opened)["status"] == hb.FAIL
    found = copy.deepcopy(src)
    found["docs"]["14"]["access_scan"]["violations"] = ["x"]
    assert hb.gate_c6(found)["status"] == hb.FAIL


def test_c7_needs_a_source_for_every_number_and_a_matching_report(hb):
    assert hb.gate_c7({"a": {"provenance": "NEW", "n": 3, "deep": {"m": [1, 2]}}, "flag": True}, True)["status"] \
        == hb.PASS
    assert hb.gate_c7({"a": {"n": 3}}, True)["status"] == hb.FAIL
    assert hb.gate_c7({}, False)["status"] == hb.FAIL


def test_c8_and_c9_stay_pending_until_actually_run(hb):
    c8 = {"part_1_per_step_records": {"problems": []}, "part_2_hash_chain": {"problems": []}}
    assert hb.gate_c8(c8, None)["status"] == hb.PENDING
    assert hb.gate_c8(c8, {"problems": []})["status"] == hb.PASS
    assert hb.gate_c8(c8, {"problems": ["differs"], "differences": ["differs"]})["status"] == hb.FAIL
    assert hb.gate_c8(c8, {"problems": ["missing"], "differences": []})["status"] == hb.BLOCKED
    assert hb.gate_c9(None)["status"] == hb.PENDING
    assert hb.gate_c9({"problems": []})["status"] == hb.BLOCKED
    assert hb.gate_c9({"problems": ["exit 1"]})["status"] == hb.FAIL


@pytest.mark.parametrize("statuses, code", [
    (["PASS", "PASS"], 0), (["PASS", "PENDING"], 2), (["BLOCKED", "PASS"], 2), (["FAIL", "PENDING"], 1), ([], 2)])
def test_exit_code(hb, statuses, code):
    assert hb.exit_code(statuses) == code


# ---------------------------------------------------------------- CF-QUESTIONS subitems


def _subitem_src(hb):
    order = [s["id"] for s in hb.SUBITEMS]
    summaries, harvest, groups = [], [], []
    for s in hb.SUBITEMS:
        summary_id = s["id"].split(".", 1)[1]
        text = f"Question for {summary_id}?"
        status = s["recorded_status"]
        if status.startswith("mixed: "):
            profile = {k: int(v) for k, v in (part.rsplit(" ", 1) for part in status[7:].split(", "))}
            summaries.append({"summary_id": summary_id, "phase2_question": text, "status_profile": profile})
        else:
            summaries.append({"summary_id": summary_id, "phase2_question": text, "uniform_status": status,
                              "status_profile": {status: 1}})
        harvest.append({"id": s["id"], "text": text})
        for ref in s["recorded_membership"]:
            groups.append({"owner_decision": {"reference": ref}, "open_questions": [s["id"]]})
    docs = {"06": {"candidate_summaries": summaries},
            "07": {"carry_forward": {"items": [{"cf_id": "CF-QUESTIONS", "source_records": order}],
                                     "harvest_records": harvest}},
            "15q": {"eligibility": {"groups": groups}}}
    return {"docs": docs}


def test_subitems_equal_their_sources_and_survive_a_round_trip(hb):
    records, problems = hb.subitem_records(_subitem_src(hb))
    assert problems == [] and len(records) == 34
    assert json.loads(json.dumps(records, sort_keys=True)) == records
    assert all(r["owner_decision"]["state"] == hb.SU for r in records)


@pytest.mark.parametrize("breaker", [
    lambda d: d["06"]["candidate_summaries"][0].update(phase2_question="changed"),
    lambda d: d["06"]["candidate_summaries"][0].update(uniform_status="SIGNAL_OBSERVED"),
    lambda d: d["15q"]["eligibility"]["groups"].append({"owner_decision": {"reference": "CP2-2026-10-05/Z9"},
                                                         "open_questions": [d["07"]["carry_forward"]["items"][0]
                                                                            ["source_records"][0]]}),
    lambda d: d["07"]["carry_forward"]["items"][0]["source_records"].pop(),
])
def test_a_subitem_that_differs_from_its_source_is_reported(hb, breaker):
    src = _subitem_src(hb)
    breaker(src["docs"])
    assert hb.subitem_records(src)[1]


# ---------------------------------------------------------------- inputs and report


def _summaries_bytes():
    summaries = [{"summary_id": "CS-01.OUTCOME", "phase2_question": "q?", "status_profile": {"NOT_ASSESSABLE": 1},
                  "uniform_status": "NOT_ASSESSABLE", "candidate_id": "CS-01", "aggregation_rule": "r"}]
    return json.dumps({"candidate_summaries": summaries, "other": [1, 2]}).encode("utf-8")


def test_leakage_summaries_keep_only_the_needed_fields_of_a_pinned_file(hb):
    raw = _summaries_bytes()
    pins = {"06": {"path": hb.EV["06"].as_posix(), "sha256": hashlib.sha256(raw).hexdigest()}}
    kept = hb.leakage_summaries(raw, pins)
    assert kept == {"candidate_summaries": [{"summary_id": "CS-01.OUTCOME", "phase2_question": "q?",
                                             "status_profile": {"NOT_ASSESSABLE": 1},
                                             "uniform_status": "NOT_ASSESSABLE"}]}


@pytest.mark.parametrize("change", ["no pin", "other hash", "missing field", "no summaries"])
def test_leakage_summaries_stop_on_a_missing_pin_a_hash_mismatch_or_a_bad_structure(hb, change):
    raw = _summaries_bytes()
    if change == "missing field":
        raw = json.dumps({"candidate_summaries": [{"summary_id": "x", "status_profile": {}}]}).encode("utf-8")
    if change == "no summaries":
        raw = b"{}"
    pins = {"06": {"path": hb.EV["06"].as_posix(), "sha256": hashlib.sha256(raw).hexdigest()}}
    if change == "no pin":
        pins = {"05": {"path": "docs/evidence/05-temporal-semantics/evidence.json", "sha256": "0" * 64}}
    if change == "other hash":
        pins["06"]["sha256"] = "0" * 64
    with pytest.raises(hb.InputError):
        hb.leakage_summaries(raw, pins)


def test_checksum_lines_must_be_well_formed_and_unique(hb):
    good = "a" * 64 + "  x.csv\n" + "b" * 64 + "  y.csv\n"
    assert hb.read_checksums(good) == {"x.csv": "a" * 64, "y.csv": "b" * 64}
    with pytest.raises(hb.InputError):
        hb.read_checksums(good + "c" * 64 + "  x.csv\n")
    with pytest.raises(hb.InputError):
        hb.read_checksums("not a checksum line\n")


def test_governance_counts_read_both_documents(hb, tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / hb.GOVERNANCE_RELS[0]).write_text("## DEC-048 a\n## DEC-049 b\n## DEC-050 c\n", encoding="utf-8")
    (tmp_path / hb.GOVERNANCE_RELS[1]).write_text("## 12. x\n## 13. Open\n| 1 | a |\n| 2 | b |\n## 14. y\n",
                                                  encoding="utf-8")
    assert hb.governance_counts(tmp_path) == (3, 2, 2)


def test_journal_records_must_still_read_as_quoted(hb):
    lines = [""] * 2000
    for record in hb.DETERMINISM_RECORDS:
        lines[record["line"] - 1] = record["text"]
    machine = "PASS: STEP 2.7, STEP 2.6, STEP 2.5 INST, STEP 2.5 PREV, STEP 2.4"
    src = {"journal": lines, "docs": {"15t": {"r1": {"historical_determinism": machine}}}}
    rows, problems = hb.determinism_records(src)
    assert problems == [] and [r["step"] for r in rows] == [f"STEP 2.{i}" for i in range(1, 8)]
    lines[hb.DETERMINISM_RECORDS[0]["line"] - 1] = "edited"
    assert hb.determinism_records(src)[1] == ["STEP 2.1: no repository record of its determinism result"]


def _record(hb):
    gate = {"title": "t", "status": hb.PENDING, "problems": [], "evidence_keys": []}
    return {
        "step": "STEP 2.9", "title": "t", "gates": {g: dict(gate) for g in hb.GATES},
        "c8": {"interpretation": "i", "part_4_limitation": {"statement": "s", "limit": "l"},
               "part_3_handoff_package_determinism": {"status": hb.PENDING, "note": "n"},
               "part_1_per_step_records": {"rows": [{"step": "STEP 2.1", "gate": "G14", "records": [
                   {"type": "journal text record", "source": "j", "line": 1, "present": True}]}]}},
        "hash_chain": {"counts": {"total": 1, "EQUAL": 0, "DIFFERENT": 0, "NOT RECORDED": 1},
                       "edges": [{"consumer": "c|d", "artifact": "a", "state": "NOT RECORDED", "acceptance": "x"}]},
        "closure_matrix": {"counts": {"ids": 1, "components": 1, "subitems": 0, "not_applicable": 1},
                           "items": [{"cf_id": "X", "row_class": "CLASSIFIED",
                                      "components": [{"name": "whole item", "state": "RESOLVED"}]}],
                           "not_applicable": [{"item": "L1", "reason": "r"}]},
        "handoff_contract": {"text": "J", "baseline_roc_auc": {"value": 0.5, "source": "s"}},
        "limitations": ["one"],
    }


def test_the_report_renders_deterministically_from_the_record_only(hb):
    record = _record(hb)
    first = hb.render(record)
    assert first == hb.render(copy.deepcopy(record))
    assert "c\\|d" in first and first.endswith("\n")


def test_the_script_holds_no_sealed_path_and_no_model_fit(hb):
    source = SCRIPT.read_text(encoding="utf-8")
    assert splits.scan_source("scripts/phase2_handoff.py", source) == []
    code = source.split("\nMATRIX = ", 1)[0]
    assert not re.search(r"\.fit\(|import (lightgbm|sklearn|xgboost)|from (lightgbm|sklearn|xgboost)", code)
    assert "prepare_inputs" not in code


# ---------------------------------------------------------------- synthetic repository (temporary folder only)

RAW_NAMES = ("HomeCredit_columns_description.csv", "POS_CASH_balance.csv", "application_train.csv", "bureau.csv",
             "bureau_balance.csv", "credit_card_balance.csv", "installments_payments.csv", "previous_application.csv")
TABLES = ("application_train.csv", "bureau.csv", "bureau_balance.csv", "previous_application.csv",
          "installments_payments.csv", "credit_card_balance.csv", "POS_CASH_balance.csv")


def _sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _put(root, rel, obj):
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    data = obj if isinstance(obj, bytes) else (obj if isinstance(obj, str) else json.dumps(obj, indent=1)).encode()
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def _synthetic_root(hb, root, drop_id=None):
    e = hb.EV
    raw = [{"file": f"data/raw/{n}", "sha256": _sha(n)} for n in RAW_NAMES]
    common = {"provenance": {"pins": [], "raw_files": raw}, "access_scan": {"violations": []}, "scope_scan": []}
    summaries, harvest = [], []
    for s in hb.SUBITEMS:
        sid, status = s["id"].split(".", 1)[1], s["recorded_status"]
        summary = {"summary_id": sid, "phase2_question": f"Q {sid}?"}
        if status.startswith("mixed: "):
            summary["status_profile"] = {k: int(v) for k, v in (p.rsplit(" ", 1) for p in status[7:].split(", "))}
        else:
            summary.update(status_profile={status: 1}, uniform_status=status)
        summaries.append(summary)
        harvest.append({"id": s["id"], "text": f"Q {sid}?"})
    sha06 = _put(root, e["06"], {"candidate_summaries": summaries})
    items = [{"cf_id": m["cf_id"], "title": f"t {m['cf_id']}", "resolution_status": "UNRESOLVED"}
             for m in hb.MATRIX if m["cf_id"] != drop_id]
    next(i for i in items if i["cf_id"] == "CF-QUESTIONS")["source_records"] = [s["id"] for s in hb.SUBITEMS]
    _put(root, e["07"], {"provenance": {"evidence_pins": {"06": {"path": e["06"].as_posix(), "sha256": sha06}}},
                         "carry_forward": {"items": items, "harvest_records": harvest}})
    staged = {t: {"csv": {"sha256": _sha("csv " + t)},
                  "parquet": {"path": f"data/interim/{t[:-4]}.parquet", "sha256": _sha("pq " + t)}} for t in TABLES}
    staged["application_train.csv"]["parquet"]["rows"] = hb.APPLICATION_ROWS_REQUIREMENT
    _put(root, e["08"], {"provenance": {"phase1_pins": [], "raw_files": raw}, "tables": staged,
                         "n2": {"verdict": "PASS", "table": "application_train.csv"}})
    membership = {"development_ids": _sha("dev"), "fold_assignment": _sha("folds"), splits.HOLDOUT_KEY: _sha("ids")}
    log_sha = _put(root, hb.UNLOCK_LOG_ALLOWED, {"unlock_count": 0, "events": []})
    app = staged["application_train.csv"]
    splits_sha = _put(root, splits.SPLITS_REL, {"source": {"path": app["parquet"]["path"],
                                                           "sha256": app["parquet"]["sha256"]}})
    _put(root, e["09"], {
        **common,
        "membership": {"hashes": {**membership, "provenance": "NEW"}, "development": {"rows": 300_000},
                       "holdout": {"rows": 7_511},
                       "checks": {"duplicates_development": 0, "duplicates_holdout": 0, "extra": 0, "missing": 0,
                                  "overlap": 0, "union_equals_source": True}},
        "artifacts": {splits.HOLDOUT_KEY: {"path": "vault/ids.parquet",
                                           "content_sha256": membership[splits.HOLDOUT_KEY]},
                      "splits": {"path": splits.SPLITS_REL.as_posix(), "sha256": splits_sha}},
        splits.LOG_KEY: {"path": hb.UNLOCK_LOG_ALLOWED, "sha256": log_sha},
        "source": {"sha256": app["parquet"]["sha256"],
                   "raw_csv": {"file": "data/raw/application_train.csv", "sha256": app["csv"]["sha256"]}}})
    records = {b: {"columns": cols, "checks": {"conservation": "PASS", "membership_equal": "PASS"},
                   "development": {"path": f"data/processed/blocks/{b}.parquet", "sha256": _sha("d" + b),
                                   "content_sha256": _sha("dc" + b)},
                   "holdout": {"path": f"vault/{b}.parquet", "file_sha256": _sha("h" + b),
                               "content_sha256": _sha("hc" + b)}} for b, cols in _blocks().items()}
    value = {"hashes": {"value": dict(membership)}}

    def pq(table):
        return {"sha256": staged[table]["parquet"]["sha256"]}

    sha10 = _put(root, e["10"], {**common, "membership": value, "source": pq("application_train.csv"),
                                 "block": records["application"]})
    sha11 = _put(root, e["11"], {**common, "membership": value,
                                 "sources": {"bureau": pq("bureau.csv"), "bureau_balance": pq("bureau_balance.csv")},
                                 "blocks": {"bureau": records["bureau"], "bureau_balance": records["bureau_balance"]}})
    _put(root, e["11m"], {"files": []})
    sha12p = _put(root, e["12p"], {**common, "membership": value,
                                   "sources": {"previous": pq("previous_application.csv")},
                                   "blocks": {"previous": records["previous"]}})
    sha12i = _put(root, e["12i"], {**common, "membership": value,
                                   "sources": {"installments": pq("installments_payments.csv")},
                                   "blocks": {"installments": records["installments"]}})
    _put(root, e["12"], {"blocks": [{"path": e["12p"].as_posix(), "sha256": sha12p},
                                    {"path": e["12i"].as_posix(), "sha256": sha12i}]})
    sha13 = _put(root, e["13"], {**common, "membership": value,
                                 "sources": {"card": pq("credit_card_balance.csv"), "pos": pq("POS_CASH_balance.csv")},
                                 "blocks": {"pos": records["pos"], "card": records["card"]}})
    owners = {"application": ("10", sha10), "bureau": ("11", sha11), "bureau_balance": ("11", sha11),
              "previous": ("12p", sha12p), "installments": ("12i", sha12i), "pos": ("13", sha13), "card": ("13", sha13)}
    header = [{"block": b, "evidence": {"path": e[k].as_posix(), "sha256": s},
               "development": records[b]["development"], "holdout": records[b]["holdout"]}
              for b, (k, s) in owners.items()]
    draft_sha = _put(root, hb.DRAFT_CONTRACT_REL, {"draft": True})
    table_sha = _put(root, hb.FEATURE_TABLE_REL, b"feature table bytes")
    table = list(dict.fromkeys(c for cols in _blocks().values() for c in cols))
    _put(root, e["14"], {
        **common, "membership": value, "inputs": header,
        "development": {"columns": table, "path": hb.FEATURE_TABLE_REL.as_posix(), "sha256": table_sha},
        "holdout": {"path": "vault/feature_table.parquet"},
        "contract": {"sha256": draft_sha, "path": hb.DRAFT_CONTRACT_REL.as_posix(), "entries": len(table),
                     "document": {"header": {"blocks": header}}},
        "checks": {"contract": {"columns": "PASS"},
                   "development": {"keys_equal_membership": "PASS", "development_rows": "PASS"}},
        "boundary_checks": {"conservation": "PASS"}})
    entry = {f: None for f in hb.CONTRACT_FIELDS}
    fc_sha = _put(root, e["FC"], {"fields": list(hb.CONTRACT_FIELDS),
                                  "entries": [{**entry, "name": n, "order": i} for i, n in enumerate(table)],
                                  "header": {"blocks": header, "draft": {"path": hb.DRAFT_CONTRACT_REL.as_posix(),
                                                                         "sha256": draft_sha}}})
    groups = [{"owner_decision": {"reference": ref}, "open_questions": [s["id"]]}
              for s in hb.SUBITEMS for ref in s["recorded_membership"]]
    sha15q = _put(root, e["15q"], {
        **common, "inputs": {"feature_table": {"sha256": table_sha}, "draft_contract": {"sha256": draft_sha}},
        "leakage": {"statuses": list(hb.LEAKAGE_STATUSES), "audit_problems": [], "status_problems": [],
                    "signal_not_excluded_features": ["A1"], "audit_record_features": ["A1"],
                    "assessments": [{"status": "NOT_ASSESSABLE"}]},
        "eligibility": {"groups": groups}})
    sha15t = _put(root, e["15t"], {
        "access_scan": [], "baseline_scan": [], "oof": {"splits_sha256": splits_sha},
        "inputs": {"eligibility": {"path": e["15q"].as_posix(), "sha256": sha15q},
                   "feature_table": {"sha256": table_sha}, "draft_contract": {"sha256": draft_sha},
                   "splits": {"sha256": splits_sha}},
        "threshold": {"baseline_observation": {"mean_5fold_development_roc_auc": 0.7}},
        "r1": {"historical_determinism": "PASS: STEP 2.7, STEP 2.6, STEP 2.5 INST, STEP 2.5 PREV, STEP 2.4"}})
    _put(root, e["15"], {"parts": [{"path": e["15q"].as_posix(), "sha256": sha15q},
                                   {"path": e["15t"].as_posix(), "sha256": sha15t}],
                         "frozen_contract": {"path": e["FC"].as_posix(), "sha256": fc_sha},
                         "draft_contract": {"sha256": draft_sha}})
    _put(root, hb.CHECKSUMS_REL, "".join(f"{_sha(n)}  {n}\n" for n in RAW_NAMES))
    journal = [""] * 1600
    for record in hb.DETERMINISM_RECORDS:
        journal[record["line"] - 1] = record["text"]
    _put(root, hb.JOURNAL_REL, "\n".join(journal))
    _put(root, hb.GOVERNANCE_RELS[0], "".join(f"## DEC-{i:03d} x\n" for i in range(1, 61)))
    _put(root, hb.GOVERNANCE_RELS[1], "## 13. Open\n" + "".join(f"| {i} | x |\n" for i in range(1, 8)) + "## 14. y\n")
    return root


def test_build_record_runs_through_evaluate_to_gate_c10_on_a_synthetic_repository(hb, tmp_path):
    record, src, chain = hb.build_record(_synthetic_root(hb, tmp_path))
    gates = _gate_names(record["gates"])
    assert gates["C10"] == hb.PASS and record["closure_matrix"]["problems"] == []
    assert [gates[g] for g in ("C1", "C2", "C3", "C4", "C5", "C6", "C11")] == [hb.PASS] * 7
    assert gates["C9"] == hb.PENDING
    assert record["closure_matrix"]["counts"]["row_class"] == {hb.CLASSIFIED: 64}
    assert src["governance"] == hb.EXPECTED_GOVERNANCE


def test_a_carry_forward_id_missing_from_evidence_07_fails_c10_through_build_record(hb, tmp_path):
    record, _, _ = hb.build_record(_synthetic_root(hb, tmp_path, drop_id="CF-DCL-3"))
    assert record["gates"]["C10"]["status"] == hb.FAIL
    assert "closure matrix IDs differ from evidence 07 carry_forward.items" in record["gates"]["C10"]["problems"]


def test_build_writes_only_into_a_temporary_folder_of_the_script(hb, tmp_path, capsys):
    root = _synthetic_root(hb, tmp_path / "repo")
    assert hb.build(root, tmp_path / "out") == 1
    assert "write target" in capsys.readouterr().out and not (tmp_path / "out").exists()
    out, token = hb.new_owned_temp()
    try:
        assert hb.build(root, out, "0" * 32) == 1 and not (out / hb.EVIDENCE_REL).exists()
        assert hb.build(root, out, token) == 0
        record = json.loads((out / hb.EVIDENCE_REL).read_text(encoding="utf-8"))
        assert (out / hb.REPORT_REL).read_text(encoding="utf-8") == hb.render(record)
    finally:
        shutil.rmtree(out)


def test_write_targets_under_data_or_outside_the_canonical_place_are_refused(hb, tmp_path):
    with pytest.raises(hb.WriteError):
        hb.checked_targets(PROJECT_ROOT / "data")
    with pytest.raises(hb.WriteError):
        hb.checked_targets(tmp_path)
    assert hb.checked_targets(PROJECT_ROOT) == [(PROJECT_ROOT / rel).resolve() for rel in hb.OUTPUTS]
    assert not hb.owned_temp(tmp_path, None)


def test_a_temporary_folder_needs_the_token_written_at_its_creation(hb):
    base, token = hb.new_owned_temp()
    stranger = Path(tempfile.mkdtemp(prefix=hb.TEMP_PREFIX))
    try:
        assert hb.owned_temp(base / "build-0", token)
        assert not hb.owned_temp(base / "build-0", None) and not hb.owned_temp(base / "build-0", "0" * 32)
        assert not hb.owned_temp(stranger / "build-0", token)
        (stranger / hb.TOKEN_NAME).symlink_to(base / hb.TOKEN_NAME)
        assert not hb.owned_temp(stranger / "build-0", token)
        assert hb.build_into_temp(stranger / "build-0", token) == 1 and not (stranger / "build-0").exists()
    finally:
        shutil.rmtree(base)
        shutil.rmtree(stranger)


def test_the_unlock_log_path_must_be_the_allowlisted_one(hb, tmp_path):
    record = {splits.LOG_KEY: {"path": hb.UNLOCK_LOG_ALLOWED}}
    with pytest.raises(hb.InputError, match="symbolic link"):
        hb.unlock_log_rel(tmp_path, record)
    _put(tmp_path, hb.UNLOCK_LOG_ALLOWED, {"unlock_count": 0})
    assert hb.unlock_log_rel(tmp_path, record).as_posix() == hb.UNLOCK_LOG_ALLOWED
    for bad in ({}, [], "x", {splits.LOG_KEY: {}}, {splits.LOG_KEY: "x"}, {splits.LOG_KEY: ["x"]},
                {splits.LOG_KEY: {"path": "docs/other.json"}},
                {splits.LOG_KEY: {"path": "../" + hb.UNLOCK_LOG_ALLOWED}}):
        with pytest.raises(hb.InputError):
            hb.unlock_log_rel(tmp_path, bad)


@pytest.mark.parametrize("linked", ["file", "folder"])
def test_the_unlock_log_is_refused_behind_a_symbolic_link(hb, tmp_path, linked):
    root, elsewhere, log = tmp_path / "repo", tmp_path / "elsewhere", Path(hb.UNLOCK_LOG_ALLOWED)
    _put(elsewhere, log, {"unlock_count": 0})
    link = root / (log if linked == "file" else log.parent)
    link.parent.mkdir(parents=True)
    link.symlink_to(elsewhere / link.relative_to(root), target_is_directory=linked == "folder")
    assert (root / log).is_file()
    with pytest.raises(hb.InputError, match="symbolic link"):
        hb.unlock_log_rel(root, {splits.LOG_KEY: {"path": hb.UNLOCK_LOG_ALLOWED}})


def _pinned(hb, raw):
    return {"06": {"path": hb.EV["06"].as_posix(), "sha256": hashlib.sha256(raw).hexdigest()}}


@pytest.mark.parametrize("raw", [
    b"{not json",
    b"\xff\xfe",
    json.dumps([1, 2]).encode(),
    json.dumps({"candidate_summaries": [{"summary_id": 7, "phase2_question": "q", "status_profile": {}}]}).encode(),
    json.dumps({"candidate_summaries": [{"summary_id": "a", "phase2_question": "q",
                                         "status_profile": {"NOT_ASSESSABLE": True}}]}).encode(),
    json.dumps({"candidate_summaries": [{"summary_id": "a", "phase2_question": "q", "status_profile": {}},
                                        {"summary_id": "a", "phase2_question": "r", "status_profile": {}}]}).encode(),
])
def test_leakage_summaries_reject_broken_json_wrong_types_and_repeated_ids(hb, raw):
    with pytest.raises(hb.InputError):
        hb.leakage_summaries(raw, _pinned(hb, raw))


def test_a_script_defect_is_not_reported_as_an_input_problem(hb, tmp_path, monkeypatch, capsys):
    def broken(root):
        raise KeyError("some_key")

    monkeypatch.setattr(hb, "build_record", broken)
    assert hb.build(tmp_path, tmp_path) == 1
    out = capsys.readouterr().out
    assert out.startswith("ERROR") and "not classified as an input problem" in out and "inputs:" not in out


@pytest.mark.parametrize("argv", [["build", "--root", "x"], ["build", "--out-root", "x"], ["build", "--final"],
                                  ["determinism", "--final"]])
def test_the_command_line_has_no_root_or_output_option(hb, argv):
    with pytest.raises(SystemExit):
        hb.main(argv)


def test_errors_after_the_inputs_are_reported_instead_of_raised(hb, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(hb, "PROJECT_ROOT", _synthetic_root(hb, tmp_path))

    def broken():
        raise RuntimeError("defect in a later phase")

    def refused(root):
        raise hb.InputError("copy refused")

    monkeypatch.setattr(hb, "determinism", broken)
    assert hb.validate(True) == 1
    out = capsys.readouterr().out
    assert "ERROR" in out and "RuntimeError: defect in a later phase" in out and "not classified as an input" in out
    monkeypatch.setattr(hb, "determinism", lambda: {"problems": []})
    monkeypatch.setattr(hb, "run_tests", refused)
    assert hb.validate(True) == 1
    assert "inputs: copy refused" in capsys.readouterr().out


# ---------------------------------------------------------------- test copy (synthetic Git repositories only)

GIT_ENV = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
REPOSITORY_NODES = ("tests/test_regression.py::test_real_manifest_covers_the_full_immutable_set",
                 "tests/test_regression.py::test_a_changed_non_governance_file_breaks_the_real_manifest_check",
                 "tests/test_regression.py::test_ignoring_the_governance_files_keeps_every_other_baseline_check")
SUITE = {
    "src/__init__.py": "",
    "src/paths.py": "from pathlib import Path\n\nPROJECT_ROOT = Path(__file__).resolve().parents[1]\n",
    "tests/__init__.py": "",
    "tests/test_code_hygiene.py": "def test_clean():\n    assert True\n",
    "tests/test_tree.py": ("import subprocess\n\nfrom src.paths import PROJECT_ROOT\n\n\n"
                           "def test_runs_in_the_copy():\n"
                           "    assert (PROJECT_ROOT / 'extra.txt').is_file()\n"
                           "    assert not (PROJECT_ROOT / 'data').exists()\n"
                           "    git = ['git', '-C', str(PROJECT_ROOT), 'rev-parse', '--absolute-git-dir']\n"
                           "    assert subprocess.run(git, capture_output=True).returncode != 0\n"
                           "    import os\n"
                           "    assert 'PYTHONPATH' not in os.environ and 'PYTEST_PLUGINS' not in os.environ\n"
                           "    assert os.environ['PYTEST_ADDOPTS'] == ''\n"
                           "    assert os.environ['PYTHONDONTWRITEBYTECODE'] == '1'\n"),
    "tests/test_regression.py": "".join(f"def {node.split('::')[1]}():\n    assert False\n\n\n"
                                        for node in REPOSITORY_NODES),
    "data/raw/tracked.txt": "tracked under data\n",
}


def _git_repo(root, files, links=None):
    for rel, text in files.items():
        _put(root, rel, text)
    for rel, target in (links or {}).items():
        (root / rel).symlink_to(target)
    git = ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
    subprocess.run(["git", "init", "-q", str(root)], check=True, env=GIT_ENV)
    subprocess.run(git + ["add", "--", *files, *(links or {})], check=True, env=GIT_ENV)
    subprocess.run(git + ["commit", "-q", "-m", "synthetic"], check=True, env=GIT_ENV)
    return root


def test_the_copy_extras_are_fixed_and_outside_data(hb):
    extras = [rel.as_posix() for rel in hb.COPY_EXTRA]
    assert hb.DRAFT_CONTRACT_REL.as_posix() in extras and len(set(extras)) == len(extras) == 8
    assert not any(rel.split("/")[0] == hb.PROTECTED_WRITE_ROOT for rel in extras)


def test_the_test_copy_holds_only_the_allowlist_and_equals_the_repository(hb, tmp_path):
    root = _git_repo(tmp_path / "repo", {"src/a.py": "a = 1\n", "docs/b.md": "b\n", "data/raw/c.txt": "c\n"})
    _put(root, "extra.txt", "extra\n")
    _put(root, "untracked.txt", "not in the allowlist\n")
    dest = tmp_path / "copy"
    files = hb.make_test_copy(root, dest, (Path("extra.txt"), Path("data/raw/d.txt")))
    assert sorted(files) == ["docs/b.md", "extra.txt", "src/a.py"]
    assert files == {rel: hb.sha256_file(root / rel) for rel in files}
    work = sorted(p.relative_to(dest).as_posix() for p in dest.rglob("*") if p.is_file())
    assert work == sorted(files) and not (dest / "data").exists() and not (dest / ".git").exists()


@pytest.mark.parametrize("case", ["tracked link", "missing extra"])
def test_a_symbolic_link_or_a_missing_file_stops_the_copy_before_any_run(hb, tmp_path, case):
    links = {"src/b.py": "a.py"} if case == "tracked link" else None
    root = _git_repo(tmp_path / "repo", {"src/a.py": "a = 1\n"}, links)
    extra = (Path("absent.txt"),) if case == "missing extra" else ()
    with pytest.raises(hb.InputError, match="symbolic link"):
        hb.make_test_copy(root, tmp_path / "copy", extra)
    assert not (tmp_path / "copy").exists()
    result = hb.run_tests(root, extra)
    assert result["runs"] == [] and result["copy"] is None and result["problems"][0].startswith("test copy refused")


def test_a_copy_whose_code_resolves_another_root_is_not_tested(hb, tmp_path):
    root = _git_repo(tmp_path / "repo", {**SUITE, "src/paths.py": "PROJECT_ROOT = '/elsewhere'\n"})
    _put(root, "extra.txt", "extra\n")
    result = hb.run_tests(root, (Path("extra.txt"),))
    assert result["runs"] == [] and "resolves the project root to '/elsewhere'" in result["problems"][0]


def test_the_suites_run_inside_a_copy_that_is_removed_afterwards(hb, tmp_path):
    root = _git_repo(tmp_path / "repo", SUITE)
    _put(root, "extra.txt", "extra\n")
    temp = Path(tempfile.gettempdir())
    before = set(temp.glob(hb.TEMP_PREFIX + "*"))
    result = hb.run_tests(root, (Path("extra.txt"),))
    assert result["problems"] == [], result
    assert [(r["name"], r["exit"]) for r in result["runs"]] == [("full suite", 0), ("hygiene", 0)]
    assert result["copy"]["files"] == 7 and len(result["copy"]["manifest_sha256"]) == 64
    assert "3 deselected" in result["runs"][0]["summary"]
    assert set(temp.glob(hb.TEMP_PREFIX + "*")) == before


def _inside_another_repository(tmp_path, monkeypatch):
    outer = _git_repo(tmp_path / "outer", {"outer.txt": "outer\n"})
    root = _git_repo(tmp_path / "repo", SUITE)
    _put(root, "extra.txt", "extra\n")
    (outer / "tmp").mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(outer / "tmp"))
    monkeypatch.setenv("GIT_DIR", str(outer / ".git"))
    return root


def test_no_git_repository_is_visible_from_the_copy_even_inside_one(hb, tmp_path, monkeypatch):
    root = _inside_another_repository(tmp_path, monkeypatch)
    result = hb.run_tests(root, (Path("extra.txt"),))
    assert result["problems"] == [], result
    assert [r["exit"] for r in result["runs"]] == [0, 0] and result["copy"]["files"] == 7
    assert "GIT_DIR" not in hb.copy_env(tmp_path, root) and "GIT_DIR" not in hb.git_env()


def test_a_visible_git_repository_stops_the_runs(hb, tmp_path, monkeypatch):
    root = _inside_another_repository(tmp_path, monkeypatch)
    monkeypatch.setattr(hb, "copy_env", lambda base, repo: dict(os.environ))
    result = hb.run_tests(root, (Path("extra.txt"),))
    assert result["runs"] == [] and result["problems"][0].startswith("a Git repository is visible from the copy")


def test_the_tests_left_out_are_the_three_named_and_exist_unchanged(hb):
    assert hb.REPOSITORY_TESTS == REPOSITORY_NODES
    source = (PROJECT_ROOT / "tests/test_regression.py").read_text(encoding="utf-8")
    for node in REPOSITORY_NODES:
        assert source.count(f"\ndef {node.split('::')[1]}(") == 1
    assert dict(hb.TEST_SUITES)["full suite"] == tuple(f"--deselect={node}" for node in REPOSITORY_NODES)


RUNS = [{"name": "full suite"}, {"name": "hygiene"}]


@pytest.mark.parametrize("copy_problems,copy_blocked,repository,tree,status", [
    (None, [], None, [], "PENDING"),
    ([], [], None, [], "BLOCKED"),
    ([], [], ("BLOCKED", ["tracked files differ from HEAD"]), [], "BLOCKED"),
    ([], [], ("BLOCKED", ["skipped: [x]"]), [], "BLOCKED"),
    ([], [], ("FAIL", ["failed or errored: [x]"]), [], "FAIL"),
    (["full suite exited 1: 1 failed"], [], ("PASS", []), [], "FAIL"),
    (["full suite exited 1: 1 failed"], [], ("BLOCKED", ["no readable JUnit report"]), [], "FAIL"),
    ([], [], ("PASS", []), ["HEAD or the tracked state changed during part 1"], "BLOCKED"),
    ([], [], ("FAIL", ["pytest exited 1"]), ["HEAD or the tracked state changed during part 2"], "FAIL"),
    ([], ["full suite: no test was executed"], ("PASS", []), [], "BLOCKED"),
    ([], ["hygiene: 1 skipped: [x]"], ("FAIL", ["pytest exited 1"]), [], "FAIL"),
    (["hygiene exited 1: 1 failed"], ["full suite: no readable JUnit report"], ("PASS", []), [], "FAIL"),
    ([], ["full suite: no test was executed"], ("PASS", []), ["HEAD or the tracked state changed during part 1"],
     "BLOCKED"),
    ([], [], ("PASS", []), [], "PASS"),
])
def test_c9_passes_only_with_both_parts_on_one_unchanged_tree(hb, copy_problems, copy_blocked, repository, tree,
                                                              status):
    result = None if copy_problems is None else {"problems": copy_problems, "blocked": copy_blocked, "runs": RUNS}
    entry = hb.gate_c9(result, repository, tree)
    assert [p for p in entry["problems"] if p.startswith("copy run: ")] == [f"copy run: {b}" for b in copy_blocked]
    assert entry["status"] == status
    if copy_problems is None:
        assert entry["problems"] == [f"run on its own in the repository: {n} ({hb.REPOSITORY_REASON})"
                                     for n in REPOSITORY_NODES]
    elif repository and repository[0] != "PASS":
        assert f"repository run: {repository[1][0]}" in entry["problems"]
    assert [p for p in entry["problems"] if p.startswith("tree: ")] == [f"tree: {p}" for p in tree]


def test_a_test_to_leave_out_that_is_not_found_blocks_the_copy_run(hb, tmp_path):
    root = _git_repo(tmp_path / "repo", {k: v for k, v in SUITE.items() if k != "tests/test_regression.py"})
    _put(root, "extra.txt", "extra\n")
    result = hb.run_tests(root, (Path("extra.txt"),))
    assert [r["exit"] for r in result["runs"]] == [0, 0] and result["problems"] == []
    assert result["blocked"] == ["full suite: the 3 tests to leave out were not all found and deselected"]


DESELECT_ALL = tuple(f"--deselect={n}" for n in REPOSITORY_NODES)


@pytest.mark.parametrize("args,expected", [
    (DESELECT_ALL, []),
    (DESELECT_ALL[:2], [REPOSITORY_NODES[2]]),
    ((), list(REPOSITORY_NODES)),
    (("tests/test_regression.py",), list(REPOSITORY_NODES)),
    (("./tests/",), list(REPOSITORY_NODES)),
    ((".", *DESELECT_ALL), []),
    ((REPOSITORY_NODES[1], "tests/test_tree.py"), [REPOSITORY_NODES[1]]),
    (("tests/test_code_hygiene.py",), []),
    (("--collect-only", "tests/test_leakage_audit.py::test_real_step17_evidence_is_fully_reflected"), []),
])
def test_a_run_that_would_include_a_test_left_out_is_detected(hb, args, expected):
    assert hb.left_out_selected(args) == expected


def test_a_suite_with_a_test_left_out_is_refused_and_a_selected_suite_runs(hb, tmp_path):
    root = _git_repo(tmp_path / "repo", SUITE)
    _put(root, "extra.txt", "extra\n")
    suites = (("refused", (REPOSITORY_NODES[0], "tests/test_tree.py")), ("selected", ("tests/test_tree.py",)))
    result = hb.run_tests(root, (Path("extra.txt"),), suites)
    assert result["problems"] == [f"refused: not run, it would run tests that are left out: {[REPOSITORY_NODES[0]]}"]
    assert [(r["name"], r["exit"]) for r in result["runs"]] == [("selected", 0)]
    assert result["copy"]["manifest"] == {rel: hb.sha256_file(root / rel) for rel in result["copy"]["manifest"]}


def test_inherited_variables_that_name_the_repository_do_not_reach_the_copy(hb, tmp_path, monkeypatch):
    root = tmp_path / "repo"
    monkeypatch.setenv("NAMES_THE_REPOSITORY", str(root / "x"))
    monkeypatch.setenv("GIT_WORK_TREE", "elsewhere")
    monkeypatch.setenv("PATH", os.pathsep.join([str(root / "bin"), os.environ["PATH"]]))
    for key, value in (("PYTHONPATH", "x"), ("PYTEST_PLUGINS", "x"), ("PYTEST_ADDOPTS", "--collect-only")):
        monkeypatch.setenv(key, value)
    env = hb.copy_env(tmp_path / "base", root)
    assert "NAMES_THE_REPOSITORY" not in env and "GIT_WORK_TREE" not in env
    assert "PYTHONPATH" not in env and "PYTEST_PLUGINS" not in env
    assert env["PYTEST_ADDOPTS"] == "" and env["PYTHONDONTWRITEBYTECODE"] == "1"
    assert env["PATH"] and str(root) not in env["PATH"]
    assert env["GIT_CEILING_DIRECTORIES"] == str((tmp_path / "base").resolve())
    assert not [k for k, v in env.items() if str(root) in v]


def test_an_interpreter_inside_the_repository_stops_the_runs(hb):
    result = hb.run_tests(Path(sys.prefix).parent, ())
    assert result == {"problems": ["the Python interpreter lies inside the repository"], "blocked": [], "runs": [],
                      "copy": None}


def test_a_copy_that_can_import_from_the_repository_is_not_tested(hb, tmp_path, monkeypatch):
    root = _git_repo(tmp_path / "repo", SUITE)
    _put(root, "extra.txt", "extra\n")
    real = hb.copy_env
    monkeypatch.setattr(hb, "copy_env", lambda base, repo: {**real(base, repo), "PYTHONPATH": str(repo)})
    result = hb.run_tests(root, (Path("extra.txt"),))
    assert result["runs"] == [] and result["problems"][0].startswith("the copied code can import from the repository")


# ---------------------------------------------------------------- run of the tests left out (synthetic repositories)

NAMES = [node.split("::")[1] for node in REPOSITORY_NODES]
PASSING = ("    import os\n"
           "    assert 'PYTHONPATH' not in os.environ and 'PYTEST_PLUGINS' not in os.environ\n"
           "    assert not [k for k in os.environ if k.startswith('GIT_')]\n"
           "    assert os.environ['PYTHONDONTWRITEBYTECODE'] == '1' and os.environ['PYTEST_ADDOPTS'] == ''\n")
BROKEN_FIXTURE = "\n\n@pytest.fixture\ndef broken():\n    raise RuntimeError('setup')\n"


def _repository(tmp_path, overrides=None, header=""):
    # The three node IDs as synthetic tests; each one that runs appends its name to a marker outside the repository.
    text = ("from pathlib import Path\n\nimport pytest\n\nMARK = Path(__file__).resolve().parents[2] / 'ran.txt'\n"
            + header)
    for name in NAMES:
        default = f"def {name}():\n    with MARK.open('a') as f:\n        f.write('{name}\\n')\n" + PASSING
        text += "\n\n" + (overrides or {}).get(name, default)
    files = {"src/__init__.py": "", "tests/__init__.py": "", "tests/test_bureau.py": "HELPER = 1\n",
             "tests/test_regression.py": text}
    return _git_repo(tmp_path / "repo", files)


def _temp_folders(hb):
    return set(Path(tempfile.gettempdir()).glob(hb.TEMP_PREFIX + "*"))


def test_three_passing_tests_pass_in_a_clean_child_environment(hb, tmp_path, monkeypatch):
    root = _repository(tmp_path)
    monkeypatch.setenv("PYTHONPATH", str(tmp_path / "elsewhere"))
    monkeypatch.setenv("PYTEST_PLUGINS", "no_such_plugin_module")
    monkeypatch.setenv("GIT_WORK_TREE", str(tmp_path))
    before = _temp_folders(hb)
    result = hb.run_repository_tests(root)
    assert (result["status"], result["problems"], result["exit"]) == (hb.PASS, [], 0)
    assert sorted(result["cases"]) == sorted((node, "passed") for node in REPOSITORY_NODES)
    assert result["head"] == hb.git_head(root) and len(result["head"]) == 40
    assert (tmp_path / "ran.txt").read_text(encoding="utf-8").split() == NAMES
    assert _temp_folders(hb) == before


@pytest.mark.parametrize("kind,status,problem", [
    ("failure", "FAIL", "failed or errored"),
    ("error", "FAIL", "failed or errored"),
    ("skipped", "BLOCKED", "skipped"),
    ("missing", "BLOCKED", None),
    ("extra", "BLOCKED", "the reported tests differ from the three expected"),
])
def test_each_test_outcome_comes_from_the_junit_report_of_the_run(hb, tmp_path, kind, status, problem):
    name = NAMES[1]
    overrides = {"failure": f"def {name}():\n    assert False\n",
                 "error": f"def {name}(broken):\n    pass\n",
                 "skipped": f"def {name}():\n    pytest.skip('synthetic')\n",
                 "missing": "",
                 "extra": f"@pytest.mark.parametrize('n', [1, 2])\ndef {name}(n):\n    pass\n"}
    root = _repository(tmp_path, {name: overrides[kind]}, BROKEN_FIXTURE)
    result = hb.run_repository_tests(root)
    assert result["status"] == status
    if problem:
        assert result["problems"][0].startswith(problem)


@pytest.mark.parametrize("cases,exit_status,status", [
    (None, 0, "BLOCKED"),
    ([(n, "passed") for n in REPOSITORY_NODES[:2]], 0, "BLOCKED"),
    ([(n, "passed") for n in REPOSITORY_NODES] + [("tests/test_regression.py::test_other", "passed")], 0, "BLOCKED"),
    ([(REPOSITORY_NODES[0], "passed")] * 2 + [(n, "passed") for n in REPOSITORY_NODES[1:]], 0, "BLOCKED"),
    ([(n.replace("test_real_", "test_unreal_"), "passed") for n in REPOSITORY_NODES], 0, "BLOCKED"),
    ([(n, "failure" if i == 0 else "passed") for i, n in enumerate(REPOSITORY_NODES)], 1, "FAIL"),
    ([(n, "error" if i == 2 else "passed") for i, n in enumerate(REPOSITORY_NODES)], 1, "FAIL"),
    ([(n, "skipped" if i == 1 else "passed") for i, n in enumerate(REPOSITORY_NODES)], 0, "BLOCKED"),
    ([(n, "passed") for n in REPOSITORY_NODES], 1, "FAIL"),
    ([(n, "passed") for n in REPOSITORY_NODES], 0, "PASS"),
])
def test_the_judgement_needs_exactly_the_three_tests_all_passed(hb, cases, exit_status, status):
    assert hb.judge_repository_run(cases, exit_status)[0] == status


def test_an_unreadable_or_missing_junit_report_gives_no_cases(hb, tmp_path):
    assert hb.junit_cases(tmp_path / "absent.xml") is None
    _put(tmp_path, "bad.xml", "<testsuites><testcase")
    assert hb.junit_cases(tmp_path / "bad.xml") is None
    _put(tmp_path, "ok.xml", '<testsuites><testsuite><testcase classname="tests.test_regression" name="test_a"/>'
                             '<testcase classname="tests.test_regression" name="test_b"><skipped/></testcase>'
                             '</testsuite></testsuites>')
    assert hb.junit_cases(tmp_path / "ok.xml") == [("tests/test_regression.py::test_a", "passed"),
                                                   ("tests/test_regression.py::test_b", "skipped")]


def test_no_readable_report_blocks_and_the_temporary_folder_goes_even_on_error(hb, tmp_path, monkeypatch):
    root = _repository(tmp_path)
    before = _temp_folders(hb)
    monkeypatch.setattr(hb, "junit_cases", lambda path: None)
    result = hb.run_repository_tests(root)
    assert (result["status"], result["problems"]) == (hb.BLOCKED, ["no readable JUnit report"])

    def defect(path):
        raise RuntimeError("defect while reading the report")

    monkeypatch.setattr(hb, "junit_cases", defect)
    with pytest.raises(RuntimeError):
        hb.run_repository_tests(root)
    assert _temp_folders(hb) == before


@pytest.mark.parametrize("patched", ["git_head", "tracked_clean"])
def test_a_change_of_head_or_tracked_state_during_the_run_blocks(hb, tmp_path, monkeypatch, patched):
    root = _repository(tmp_path)
    real, calls = getattr(hb, patched), []

    def changing(repo):
        calls.append(repo)
        if len(calls) == 1:
            return real(repo)
        return "0" * 40 if patched == "git_head" else False

    monkeypatch.setattr(hb, patched, changing)
    result = hb.run_repository_tests(root)
    assert result["status"] == hb.BLOCKED
    assert result["problems"] == ["the commit, the tracked files or the test files changed during the run"]


def test_a_dirty_tracked_tree_blocks_before_any_test_runs(hb, tmp_path):
    root = _repository(tmp_path)
    _put(root, "tests/test_bureau.py", "HELPER = 2\n")
    assert hb.run_repository_tests(root) == {"status": hb.BLOCKED, "problems": ["tracked files differ from HEAD"]}
    assert not (tmp_path / "ran.txt").exists()


CONFIG_NAMES = ["pytest.toml", ".pytest.toml", "pytest.ini", ".pytest.ini", "pyproject.toml", "tox.ini", "setup.cfg"]


def test_the_configuration_names_are_the_seven_that_pytest_reads(hb):
    assert list(hb.PYTEST_CONFIG_NAMES) == CONFIG_NAMES and hb.CONFTEST_PATHS == ("conftest.py", "tests/conftest.py")


@pytest.mark.parametrize("place,config", [("root", n) for n in CONFIG_NAMES] + [("parent", n) for n in CONFIG_NAMES]
                         + [("root", "conftest.py"), ("root", "tests/conftest.py")])
def test_a_pytest_configuration_blocks_before_any_test_runs(hb, tmp_path, place, config):
    root = _repository(tmp_path)
    path = (root if place == "root" else tmp_path) / config
    _put(path.parent, path.name, "")
    result = hb.run_repository_tests(root)
    assert result == {"status": hb.BLOCKED, "problems": [f"a pytest configuration is present: {[str(path.resolve())]}"]}
    assert not (tmp_path / "ran.txt").exists()


def test_the_child_environment_drops_git_pythonpath_and_plugins(hb, monkeypatch):
    for key in ("GIT_DIR", "GIT_WORK_TREE", "PYTHONPATH", "PYTEST_PLUGINS"):
        monkeypatch.setenv(key, "x")
    monkeypatch.setenv("PYTEST_ADDOPTS", "-x")
    env = hb.repository_env()
    assert not [k for k in env if k.startswith("GIT_")] and "PYTHONPATH" not in env and "PYTEST_PLUGINS" not in env
    assert env["PYTHONDONTWRITEBYTECODE"] == "1" and env["PYTEST_ADDOPTS"] == ""


def test_an_interpreter_inside_the_repository_blocks_the_repository_run(hb):
    assert hb.run_repository_tests(Path(sys.prefix).parent) == {
        "status": hb.BLOCKED, "problems": ["the Python interpreter lies inside the repository"]}


def test_a_folder_below_the_top_of_the_repository_blocks(hb, tmp_path):
    result = hb.run_repository_tests(_repository(tmp_path) / "tests")
    assert result["status"] == hb.BLOCKED and "is not the top folder of a Git repository" in result["problems"][0]


def test_no_stored_result_is_read_or_written(hb):
    source = SCRIPT.read_text(encoding="utf-8")
    assert "repository-test-run" not in source and "repository-tests" not in source
    assert not hasattr(hb, "repository_verdict") and not hasattr(hb, "REPOSITORY_RUN_REL")
    with pytest.raises(SystemExit):
        hb.main(["repository-tests"])


@pytest.mark.parametrize("states,status", [
    ([("h" * 40, True)] * 3, "PASS"),
    ([("h" * 40, True), ("h" * 40, True), ("0" * 40, True)], "BLOCKED"),
    ([("h" * 40, True), ("h" * 40, False), ("h" * 40, False)], "BLOCKED"),
    ([("h" * 40, False)] * 3, "BLOCKED"),
])
def test_validate_final_binds_both_parts_to_one_unchanged_tree(hb, tmp_path, monkeypatch, capsys, states, status):
    monkeypatch.setattr(hb, "PROJECT_ROOT", _synthetic_root(hb, tmp_path))
    monkeypatch.setattr(hb, "determinism", lambda: {"problems": []})
    runs = [{"name": name, "exit": 0, "summary": "", "seconds": 0.1, "tests": 1} for name in ("full suite", "hygiene")]
    monkeypatch.setattr(hb, "run_tests", lambda root: {"problems": [], "blocked": [], "runs": runs, "copy": None})
    monkeypatch.setattr(hb, "run_repository_tests", lambda root: {
        "status": hb.PASS, "problems": [], "head": "h" * 40, "exit": 0, "summary": "3 passed in 0.10s",
        "seconds": 0.2, "cases": [(n, "passed") for n in REPOSITORY_NODES]})
    sequence = iter(states)
    monkeypatch.setattr(hb, "tree_state", lambda root: next(sequence))
    hb.validate(True)
    out = capsys.readouterr().out
    line = next(l for l in out.splitlines() if " C9 " in l)
    assert line.split()[0] == status
    assert out.count(f"exit 0, {hb.NO_SUMMARY}, 0.1 s") == 2 and "exit 0, 3 passed in 0.10s, 0.2 s" in out


# ---------------------------------------------------------------- copy runs judged from their own JUnit reports


def _suite_repo(tmp_path, tree_test=None, extra_files=None):
    files = {**SUITE, **({"tests/test_tree.py": tree_test} if tree_test else {}), **(extra_files or {})}
    root = _git_repo(tmp_path / "repo", files)
    _put(root, "extra.txt", "extra\n")
    return root


def test_inherited_pytest_variables_cannot_change_the_copy_run(hb, tmp_path, monkeypatch):
    root = _suite_repo(tmp_path)
    monkeypatch.setenv("PYTEST_ADDOPTS", "--collect-only")
    monkeypatch.setenv("PYTEST_PLUGINS", "no_such_plugin_module")
    monkeypatch.setenv("PYTHONPATH", str(tmp_path / "elsewhere"))
    result = hb.run_tests(root, (Path("extra.txt"),))
    assert (result["problems"], result["blocked"]) == ([], [])
    assert [(r["name"], r["exit"], r["tests"]) for r in result["runs"]] == [("full suite", 0, 2), ("hygiene", 0, 1)]
    assert hb.gate_c9(result, (hb.PASS, []))["status"] == hb.PASS


def test_a_collection_only_run_is_blocked_despite_exit_0(hb, tmp_path, monkeypatch):
    root = _suite_repo(tmp_path)
    real = hb.copy_env
    monkeypatch.setattr(hb, "copy_env", lambda base, repo: {**real(base, repo), "PYTEST_ADDOPTS": "--collect-only"})
    result = hb.run_tests(root, (Path("extra.txt"),))
    assert [r["exit"] for r in result["runs"]] == [0, 0] and result["problems"] == []
    assert [r["tests"] for r in result["runs"]] == [0, 0]
    assert result["blocked"] == ["full suite: no test was executed", "hygiene: no test was executed"]
    assert hb.gate_c9(result, (hb.PASS, []))["status"] == hb.BLOCKED


@pytest.mark.parametrize("body,kind,start,status", [
    ("def test_runs_in_the_copy():\n    import pytest\n    pytest.skip('synthetic')\n", "blocked",
     "full suite: 1 skipped", "BLOCKED"),
    ("def test_runs_in_the_copy():\n    assert False\n", "problems", "full suite: 1 failed or errored", "FAIL"),
])
def test_skips_block_and_failures_fail_the_copy_run(hb, tmp_path, body, kind, start, status):
    result = hb.run_tests(_suite_repo(tmp_path, body), (Path("extra.txt"),))
    assert any(m.startswith(start) for m in result[kind])
    assert hb.gate_c9(result, (hb.PASS, []))["status"] == status


def test_an_unreadable_junit_report_blocks_each_copy_run(hb, tmp_path, monkeypatch):
    root = _suite_repo(tmp_path)
    monkeypatch.setattr(hb, "junit_cases", lambda path: None)
    result = hb.run_tests(root, (Path("extra.txt"),))
    assert result["problems"] == []
    assert result["blocked"] == ["full suite: no readable JUnit report", "hygiene: no readable JUnit report"]


FULL = tuple(f"--deselect={node}" for node in REPOSITORY_NODES)
HYGIENE = ("tests/test_code_hygiene.py",)
DESELECTED = "1 passed, 3 deselected in 0.10s"


@pytest.mark.parametrize("name,args,cases,exit_status,summary,problems,blocked", [
    ("full suite", FULL, [("tests/test_a.py::t", "passed")], 0, DESELECTED, 0, 0),
    ("full suite", FULL, None, 0, DESELECTED, 0, 1),
    ("full suite", FULL, [], 0, "3 deselected in 0.10s", 0, 1),
    ("full suite", FULL, [("tests/test_a.py::t", "skipped")], 0, "1 skipped, 3 deselected in 0.10s", 0, 1),
    ("full suite", FULL, [("tests/test_a.py::t", "failure")], 1, "1 failed, 3 deselected in 0.10s", 2, 0),
    ("full suite", FULL, [("tests/test_a.py::t", "error")], 1, "1 error, 3 deselected in 0.10s", 2, 0),
    ("full suite", FULL, [("tests/test_a.py::t", "passed")], 2, DESELECTED, 1, 0),
    ("full suite", FULL, [(REPOSITORY_NODES[0], "passed")], 0, DESELECTED, 0, 1),
    ("full suite", FULL, [("tests/test_a.py::t", "passed")], 0, "1 passed in 0.10s", 0, 1),
    ("hygiene", HYGIENE, [("tests/test_code_hygiene.py::t", "passed")], 0, "1 passed in 0.10s", 0, 0),
    ("hygiene", HYGIENE, [("tests/test_code_hygiene.py::t", "passed"), ("tests/test_tree.py::t", "passed")], 0,
     "2 passed in 0.10s", 0, 1),
])
def test_each_copy_run_is_judged_from_its_own_junit_report(hb, name, args, cases, exit_status, summary, problems,
                                                           blocked):
    found, unproven = hb.judge_copy_run(name, args, cases, exit_status, summary)
    assert (len(found), len(unproven)) == (problems, blocked)


def test_a_configuration_in_the_copied_tree_blocks_before_any_copy_run(hb, tmp_path):
    result = hb.run_tests(_suite_repo(tmp_path, extra_files={".pytest.ini": ""}), (Path("extra.txt"),))
    assert result["runs"] == [] and result["problems"] == [] and len(result["blocked"]) == 1
    assert result["blocked"][0].startswith("a pytest configuration is present: [")
    assert result["blocked"][0].endswith("/tree/.pytest.ini']")


@pytest.mark.parametrize("config", CONFIG_NAMES)
def test_a_configuration_above_the_copied_tree_blocks_before_any_copy_run(hb, tmp_path, monkeypatch, config):
    root = _suite_repo(tmp_path)
    (tmp_path / "outer" / "tmp").mkdir(parents=True)
    _put(tmp_path / "outer", config, "")
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path / "outer" / "tmp"))
    result = hb.run_tests(root, (Path("extra.txt"),))
    expected = str((tmp_path / "outer" / config).resolve())
    assert result["runs"] == [] and result["blocked"] == [f"a pytest configuration is present: {[expected]}"]


def test_the_tracked_state_check_takes_no_optional_lock(hb, tmp_path, monkeypatch):
    root, seen, real = _repository(tmp_path), [], subprocess.run

    def spy(args, **kwargs):
        seen.append(list(args))
        return real(args, **kwargs)

    monkeypatch.setattr(hb.subprocess, "run", spy)
    assert hb.tracked_clean(root)
    assert [a for a in seen if "status" in a] == [["git", "--no-optional-locks", "-C", str(root), "status",
                                                    "--porcelain", "--untracked-files=no"]]


# ---------------------------------------------------------------- tests folder, part 1 result, node IDs, summary line


def _start_folders(args):
    # The folder where pytest starts its configuration search: the folder of each test path given, else the root.
    paths = [arg.split("::", 1)[0] for arg in args if not arg.startswith("-")]
    return {Path(p).parent.as_posix() if p.endswith(".py") else p.rstrip("/") for p in paths} or {"."}


def test_every_folder_where_a_run_starts_its_configuration_search_is_checked(hb, tmp_path):
    runs = [args for _, args in hb.TEST_SUITES] + [hb.REPOSITORY_TESTS]
    starts = sorted(set().union(*(_start_folders(args) for args in runs)))
    assert {".", "tests"} <= set(starts)
    for index, folder in enumerate(starts):
        top = tmp_path / f"top{index}"
        _put(top / folder, "pytest.ini", "")
        found = [Path(p).resolve() for p in hb.pytest_config_found(top)]
        assert found == [(top / folder / "pytest.ini").resolve()], f"a configuration in {folder} would not be found"


@pytest.mark.parametrize("config", CONFIG_NAMES)
def test_a_configuration_in_the_tests_folder_of_the_copy_blocks_before_any_copy_run(hb, tmp_path, config):
    result = hb.run_tests(_suite_repo(tmp_path, extra_files={f"tests/{config}": ""}), (Path("extra.txt"),))
    assert result["runs"] == [] and result["problems"] == [] and len(result["blocked"]) == 1
    assert result["blocked"][0].startswith("a pytest configuration is present: [")
    assert result["blocked"][0].endswith(f"/tree/tests/{config}']")
    assert hb.gate_c9(result, (hb.PASS, []))["status"] == hb.BLOCKED


@pytest.mark.parametrize("config", CONFIG_NAMES)
def test_a_configuration_in_the_tests_folder_of_the_repository_blocks_before_any_test_runs(hb, tmp_path, config):
    root = _repository(tmp_path)
    _put(root / "tests", config, "")
    expected = [str(root / "tests" / config)]
    assert hb.run_repository_tests(root) == {"status": hb.BLOCKED,
                                             "problems": [f"a pytest configuration is present: {expected}"]}
    assert not (tmp_path / "ran.txt").exists()


@pytest.mark.parametrize("pointed", ["missing.ini", "outside.ini"])
def test_a_link_at_a_configuration_path_of_the_tests_folder_blocks(hb, tmp_path, pointed):
    root = _repository(tmp_path)
    _put(tmp_path, "outside.ini", "")
    link = root / "tests" / "tox.ini"
    link.symlink_to(tmp_path / pointed)
    assert hb.run_repository_tests(root) == {"status": hb.BLOCKED,
                                             "problems": [f"a pytest configuration is present: {[str(link)]}"]}
    assert not (tmp_path / "ran.txt").exists()


def test_a_tests_folder_that_is_a_link_is_checked_through_the_link(hb, tmp_path):
    _put(tmp_path / "elsewhere", "pytest.ini", "")
    (tmp_path / "top").mkdir()
    (tmp_path / "top" / "tests").symlink_to(tmp_path / "elsewhere")
    assert hb.pytest_config_found(tmp_path / "top") == [str(tmp_path / "top" / "tests" / "pytest.ini")]


def test_names_close_to_the_configuration_names_do_not_block(hb, tmp_path):
    for rel in ("tests/pytest.ini.bak", "tests/my_pytest.ini", "tests/test_pytest_toml.py", "tests/tox.ini.orig",
                "tests/conftest_helpers.py", "pytest.ini.txt", "tests/test_code_hygiene.py"):
        _put(tmp_path / "top", rel, "")
    assert hb.pytest_config_found(tmp_path / "top") == []


COMPLETE = {"problems": [], "blocked": [], "runs": RUNS}


@pytest.mark.parametrize("result,status", [
    (COMPLETE, "PASS"),
    ({**COMPLETE, "runs": []}, "BLOCKED"),
    ({**COMPLETE, "runs": RUNS[:1]}, "BLOCKED"),
    ({**COMPLETE, "runs": RUNS[1:]}, "BLOCKED"),
    ({**COMPLETE, "runs": RUNS + RUNS[1:]}, "BLOCKED"),
    ({**COMPLETE, "runs": RUNS[::-1]}, "BLOCKED"),
    ({**COMPLETE, "runs": [RUNS[0], {"name": "other"}]}, "BLOCKED"),
    ({**COMPLETE, "runs": [RUNS[0], {}]}, "BLOCKED"),
    ({**COMPLETE, "runs": [RUNS[0], "hygiene"]}, "BLOCKED"),
    ({**COMPLETE, "runs": "full suite, hygiene"}, "BLOCKED"),
    ({k: v for k, v in COMPLETE.items() if k != "runs"}, "BLOCKED"),
    ({k: v for k, v in COMPLETE.items() if k != "blocked"}, "BLOCKED"),
    ({k: v for k, v in COMPLETE.items() if k != "problems"}, "BLOCKED"),
    ({**COMPLETE, "blocked": None}, "BLOCKED"),
    ({**COMPLETE, "blocked": "x"}, "BLOCKED"),
    ({**COMPLETE, "problems": ()}, "BLOCKED"),
    ({}, "BLOCKED"),
    ([], "BLOCKED"),
    ({**COMPLETE, "problems": ["hygiene exited 1: 1 failed in 0.10s"], "runs": []}, "FAIL"),
])
def test_c9_passes_only_with_exactly_the_two_expected_copy_runs_in_a_complete_result(hb, result, status):
    entry = hb.gate_c9(result, (hb.PASS, []))
    assert entry["status"] == status
    assert (status == "PASS") is not any(p.startswith("copy result: ") for p in entry["problems"])


@pytest.mark.parametrize("node,inside", [
    ("tests/test_code_hygiene.py::test_clean", True),
    ("tests/test_code_hygiene.py::test_detects[src/a.py-rule]", True),
    ("tests/test_tree.py::test_clean", False),
    ("tests/test_code_hygiene/test_x.py::test_clean", False),
    ("tests/test_code_hygiene/TestClass.py::test_clean", False),
    ("tests/test_code_hygiene_extra.py::test_clean", False),
    ("tests/test_code_hygiene.pyx::test_clean", False),
    ("other/tests/test_code_hygiene.py::test_clean", False),
    ("tests/test_code_hygiene.py", False),
    ("tests/test_code_hygiene.py::", False),
    (".py::test_clean", False),
    ("", False),
])
def test_the_hygiene_run_accepts_only_node_ids_of_its_own_file(hb, node, inside):
    found, unproven = hb.judge_copy_run("hygiene", HYGIENE, [(node, "passed")], 0, "1 passed in 0.10s")
    assert found == [] and (unproven == []) is inside


@pytest.mark.parametrize("output,shown", [
    ("12 passed in 0.34s", "12 passed in 0.34s"),
    ("1 failed, 11 passed, 3 deselected, 2 warnings in 61.20s (0:01:01)",
     "1 failed, 11 passed, 3 deselected, 2 warnings in 61.20s (0:01:01)"),
    ("2 errors, 1 warning in 0.10s", "2 errors, 1 warning in 0.10s"),
    ("no tests ran in 0.01s", "no tests ran in 0.01s"),
    ("2/5 tests collected (3 deselected) in 0.05s", "2/5 tests collected (3 deselected) in 0.05s"),
    ("no tests collected (3 deselected) in 0.01s", "no tests collected (3 deselected) in 0.01s"),
    ("1 test collected, 1 error in 0.01s", "1 test collected, 1 error in 0.01s"),
    ("collected 5 items\n\n.....\n2 passed, 3 deselected in 0.20s\n", "2 passed, 3 deselected in 0.20s"),
    ("2/5 tests collected in 0.05s", ""),
    ("", ""),
    ("arbitrary text", ""),
    ("2 passed in 0.20s\nprinted after the summary", ""),
    ("2 passed, 3 deselected in 0.20s\r3 extra", ""),
    ("\x1b[32m2 passed in 0.20s\x1b[0m", ""),
    ("2 passed in 0.20s\x00", ""),
    ("2 passed\tin 0.20s", ""),
    ("2 passed in 0.20s; token=abc", ""),
    ("see 3 deselected in 0.20s", ""),
    ("3 deselected", ""),
    ("== 2 passed in 0.20s ==", ""),
    ("\uff12 passed in 0.20s", ""),
    ("2 passed in 0.2s", ""),
])
def test_only_a_recognised_pytest_summary_line_is_kept(hb, output, shown):
    assert hb.summary_line(output) == shown


@pytest.mark.parametrize("summary", ["Traceback: a value that must not be shown", "1 failed, 3 deselected in 0.10s\nx",
                                     "\x1b[31m1 failed, 3 deselected in 0.10s\x1b[0m", "see 3 deselected in 0.10s"])
def test_an_unrecognised_last_line_never_reaches_a_message(hb, summary):
    found, unproven = hb.judge_copy_run("full suite", FULL, [("tests/test_a.py::t", "passed")], 1, summary)
    assert found == [f"full suite exited 1: {hb.NO_SUMMARY}"]
    assert unproven == ["full suite: the 3 tests to leave out were not all found and deselected"]


def test_a_recognised_summary_line_is_shown_in_the_message(hb):
    found, unproven = hb.judge_copy_run("full suite", FULL, [("tests/test_a.py::t", "passed")], 1,
                                        "1 passed, 3 deselected in 0.10s")
    assert found == ["full suite exited 1: 1 passed, 3 deselected in 0.10s"] and unproven == []


# ---------------------------------------------------------------- configuration checked before each copy run


def _hygiene_marker(marker):
    # A hygiene test that appends one character to a marker outside the copy each time it runs.
    return f"def test_clean():\n    with open({str(marker)!r}, 'a') as f:\n        f.write('x')\n"


def _no_configuration_outside_the_copy(root):
    assert not (root / "tests" / "pytest.ini").exists() and not (PROJECT_ROOT / "tests" / "pytest.ini").exists()


def test_a_configuration_written_before_the_first_run_stops_every_copy_run(hb, tmp_path):
    marker = tmp_path / "hygiene-ran.txt"
    paths = ("from pathlib import Path\n\nPROJECT_ROOT = Path(__file__).resolve().parents[1]\n"
             "(PROJECT_ROOT / 'tests' / 'pytest.ini').write_text('')\n")
    hygiene = _hygiene_marker(marker)
    root = _suite_repo(tmp_path, extra_files={"src/paths.py": paths, "tests/test_code_hygiene.py": hygiene})
    result = hb.run_tests(root, (Path("extra.txt"),))
    assert result["runs"] == [] and result["problems"] == [] and len(result["blocked"]) == 1
    assert result["blocked"][0].startswith("full suite: not run, a pytest configuration is present: [")
    assert result["blocked"][0].endswith("/tree/tests/pytest.ini']")
    assert not marker.exists() and hb.gate_c9(result, (hb.PASS, []))["status"] == hb.BLOCKED
    _no_configuration_outside_the_copy(root)


def test_a_configuration_left_by_the_full_suite_stops_the_hygiene_run(hb, tmp_path):
    marker = tmp_path / "hygiene-ran.txt"
    tree_test = ("from pathlib import Path\n\n\ndef test_leaves_a_configuration():\n"
                 "    (Path(__file__).resolve().parents[1] / 'tests' / 'pytest.ini').write_text('')\n")
    root = _suite_repo(tmp_path, tree_test, {"tests/test_code_hygiene.py": _hygiene_marker(marker)})
    result = hb.run_tests(root, (Path("extra.txt"),))
    assert [(r["name"], r["exit"], r["tests"]) for r in result["runs"]] == [("full suite", 0, 2)]
    assert result["problems"] == [] and len(result["blocked"]) == 1
    assert result["blocked"][0].startswith("hygiene: not run, a pytest configuration is present: [")
    assert result["blocked"][0].endswith("/tree/tests/pytest.ini']")
    assert marker.read_text() == "x"
    assert hb.gate_c9(result, (hb.PASS, []))["status"] == hb.BLOCKED
    _no_configuration_outside_the_copy(root)


# ---------------------------------------------------------------- the last output line of real pytest processes


AFTER_SUMMARY = ("import atexit\nimport os\nimport sys\n\n\ndef _after():\n"
                 "    sys.stdout.write('1 passed, 3 deselected in 0.10s' + chr(10) + 'secret ' + chr(27) + '[31mtext'"
                 " + chr(7) + chr(10))\n    sys.stdout.flush()\n    os._exit(5)\n\n\natexit.register(_after)\n\n\n"
                 "def test_runs_in_the_copy():\n    assert True\n")


def _messages(result):
    return " ".join(result["problems"] + result["blocked"])


def test_a_line_printed_after_the_pytest_summary_never_reaches_a_message(hb, tmp_path):
    result = hb.run_tests(_suite_repo(tmp_path, AFTER_SUMMARY), (Path("extra.txt"),))
    full, hygiene = result["runs"]
    assert (full["exit"], full["summary"]) == (5, "") and hygiene["exit"] == 0
    assert hb.SUMMARY_LINE.fullmatch(hygiene["summary"])
    assert result["problems"] == [f"full suite exited 5: {hb.NO_SUMMARY}"]
    assert result["blocked"] == ["full suite: the 3 tests to leave out were not all found and deselected"]
    assert not any(s in _messages(result) for s in ("secret", chr(27), chr(7)))
    assert hb.gate_c9(result, (hb.PASS, []))["status"] == hb.FAIL


def _forced_output(hb, monkeypatch, stdout):
    # Each pytest process runs for real; its exit code becomes 1 and its standard output the text given.
    real = subprocess.run

    def run(args, **kwargs):
        done = real(args, **kwargs)
        if list(args[1:3]) == ["-m", "pytest"]:
            return subprocess.CompletedProcess(done.args, 1, stdout, done.stderr)
        return done

    monkeypatch.setattr(hb.subprocess, "run", run)


@pytest.mark.parametrize("stdout,shown", [
    ("..\n2 passed, 3 deselected in 0.20s\n", "2 passed, 3 deselected in 0.20s"),
    ("..\nTraceback: secret value\n", ""),
    ("2 passed, 3 deselected in 0.20s" + chr(27) + "[0m secret" + chr(7) + "\n", ""),
    ("", ""),
    ("2 passed, 3 deselected in 0.20s\nsecret trailer\n", ""),
])
def test_both_parts_keep_only_a_recognised_summary_of_their_real_pytest_process(hb, tmp_path, monkeypatch, stdout,
                                                                                 shown):
    copy_root = _suite_repo(tmp_path / "copy")
    repository_root = _repository(tmp_path / "part2")
    _forced_output(hb, monkeypatch, stdout)
    result = hb.run_tests(copy_root, (Path("extra.txt"),))
    assert [r["summary"] for r in result["runs"]] == [shown, shown]
    assert result["problems"] == [f"full suite exited 1: {shown or hb.NO_SUMMARY}",
                                  f"hygiene exited 1: {shown or hb.NO_SUMMARY}"]
    deselect = "full suite: the 3 tests to leave out were not all found and deselected"
    assert (deselect in result["blocked"]) is (not shown)
    repository = hb.run_repository_tests(repository_root)
    assert (repository["status"], repository["problems"], repository["summary"]) == (hb.FAIL, ["pytest exited 1"],
                                                                                      shown)
    for text in (_messages(result), " ".join(repository["problems"]), repository["summary"]):
        assert not any(s in text for s in ("secret", "Traceback", chr(27), chr(7)))


# ---------------------------------------------------------------- node IDs and the problems field


@pytest.mark.parametrize("node,path,inside", [
    ("tests/test_code_hygiene.py::test_clean", "tests/test_code_hygiene.py", True),
    ("tests/test_code_hygiene.py::test_detects[a-b]", "tests/test_code_hygiene.py", True),
    ("tests/test_other.py::test_clean", "tests/test_code_hygiene.py", False),
    ("tests/test_code_hygiene/test_x.py::test_clean", "tests/test_code_hygiene.py", False),
    ("tests/test_code_hygiene.py.bak::test_clean", "tests/test_code_hygiene.py", False),
    ("tests/test_code_hygiene.py", "tests/test_code_hygiene.py", False),
    ("tests/test_code_hygiene.py::", "tests/test_code_hygiene.py", False),
    ("", "tests/test_code_hygiene.py", False),
    ("tests/sub/test_a.py::test_b", "tests/sub", True),
    ("tests/sub/test_a.py::test_b", "tests/sub/", True),
    ("tests/subway/test_a.py::test_b", "tests/sub", False),
    ("tests/sub/", "tests/sub", False),
    ("tests/sub", "tests/sub", False),
])
def test_a_path_holds_only_the_node_ids_below_it(hb, node, path, inside):
    assert hb.node_within(node, path) is inside


def test_a_repeated_node_id_is_judged_entry_by_entry_in_the_copy_and_refused_in_part_2(hb):
    # node_within judges one node against one path; repetition is a property of the list of reported nodes.
    inside, outside = "tests/test_code_hygiene.py::test_clean", "tests/test_tree.py::test_clean"
    assert hb.judge_copy_run("hygiene", HYGIENE, [(inside, "passed")] * 2, 0, "2 passed in 0.10s") == ([], [])
    found, unproven = hb.judge_copy_run("hygiene", HYGIENE, [(outside, "passed")] * 2, 0, "2 passed in 0.10s")
    assert found == [] and unproven == [f"hygiene: 2 reported tests lie outside {list(HYGIENE)}: {[outside] * 2}"]
    repeated = [(node, "passed") for node in REPOSITORY_NODES] + [(REPOSITORY_NODES[0], "passed")]
    assert hb.judge_repository_run(repeated, 0)[0] == hb.BLOCKED


MISSING = object()
FAILURE = "hygiene exited 1: 1 failed in 0.10s"


@pytest.mark.parametrize("problems,status", [
    ((), "BLOCKED"),
    ((FAILURE,), "BLOCKED"),
    (FAILURE, "BLOCKED"),
    ({"hygiene": FAILURE}, "BLOCKED"),
    (1, "BLOCKED"),
    (None, "BLOCKED"),
    (MISSING, "BLOCKED"),
    ([FAILURE], "FAIL"),
])
def test_a_problems_field_of_another_type_blocks_and_a_listed_failure_fails(hb, problems, status):
    result = {"blocked": [], "runs": RUNS, **({} if problems is MISSING else {"problems": problems})}
    entry = hb.gate_c9(result, (hb.PASS, []))
    assert entry["status"] == status
    assert ("copy result: no list of problems" in entry["problems"]) is (status == "BLOCKED")
    assert (FAILURE in entry["problems"]) is (status == "FAIL")


# ---------------------------------------------------------------- pytest reads a configuration in the tests folder


def test_pytest_applies_a_configuration_in_the_tests_folder_and_its_prefix_hides_the_node_shift(hb, tmp_path):
    # One pytest process on a synthetic test in a temporary folder. The configuration in tests/ becomes the
    # configuration file and moves the root folder there; the JUnit prefix it sets restores the node IDs that the
    # report would hold without it, so only the path check of the configuration notices it.
    top = tmp_path / "top"
    _put(top, "tests/test_x.py", "def test_y():\n    assert True\n")
    _put(top, "tests/pytest.ini", "[pytest]\naddopts = --junitprefix=tests\n")
    report = tmp_path / "report.xml"
    done = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", f"--junitxml={report}",
                           "tests/test_x.py::test_y"], cwd=top, env=hb.child_env(), capture_output=True, text=True,
                          check=False)
    assert done.returncode == 0
    assert f"rootdir: {(top / 'tests').resolve()}" in done.stdout and "configfile: pytest.ini" in done.stdout
    assert hb.junit_cases(report) == [("tests/test_x.py::test_y", "passed")]
    assert hb.pytest_config_found(top) == [str(top / "tests" / "pytest.ini")]


# ---------------------------------------------------------------- C8: FAIL on a contradiction, BLOCKED on a gap


MACHINE_RECORD = "PASS: STEP 2.7, STEP 2.6, STEP 2.5 INST, STEP 2.5 PREV, STEP 2.4"
STEP_GAP = "STEP 2.1: no repository record of its determinism result"
NOT_RECORDED_EDGE = {"consumer": "c", "artifact": "x", "state": "NOT RECORDED"}
DIFFERENT_EDGE = {"consumer": "c", "artifact": "y", "state": "DIFFERENT"}
BUILDS_DIFFER = {"problems": ["docs/16-phase-2-handoff.md differs between the two builds and the canonical output"],
                 "differences": ["docs/16-phase-2-handoff.md differs between the two builds and the canonical output"]}


def _c8(hb, part_1=(), edges=()):
    return {"part_1_per_step_records": {"problems": list(part_1)},
            "part_2_hash_chain": {"problems": hb.chain_problems(list(edges))}}


@pytest.mark.parametrize("builds", [None, {"problems": []}])
def test_a_not_recorded_edge_without_its_own_acceptance_blocks_c8(hb, builds):
    entry = hb.gate_c8(_c8(hb, edges=[NOT_RECORDED_EDGE]), builds)
    assert entry["status"] == hb.BLOCKED
    assert entry["problems"] == ["c -> x: NOT RECORDED without an individual acceptance"]


@pytest.mark.parametrize("builds", [None, {"problems": []}])
def test_a_step_without_a_record_blocks_c8(hb, builds):
    lines = [""] * 2000
    for record in hb.DETERMINISM_RECORDS:
        lines[record["line"] - 1] = record["text"]
    lines[hb.DETERMINISM_RECORDS[0]["line"] - 1] = "edited"
    src = {"journal": lines, "docs": {"15t": {"r1": {"historical_determinism": MACHINE_RECORD}}}}
    _, gaps = hb.determinism_records(src)
    entry = hb.gate_c8(_c8(hb, part_1=gaps), builds)
    assert gaps == [STEP_GAP] and entry["status"] == hb.BLOCKED and entry["problems"] == [STEP_GAP]


@pytest.mark.parametrize("part_1,edges,builds", [
    ((), [DIFFERENT_EDGE], None),
    ((), [DIFFERENT_EDGE], {"problems": []}),
    ([STEP_GAP], [DIFFERENT_EDGE, NOT_RECORDED_EDGE], None),
    ([STEP_GAP], [NOT_RECORDED_EDGE], BUILDS_DIFFER),
    ((), [], BUILDS_DIFFER),
])
def test_a_contradiction_fails_c8_even_when_a_gap_is_also_open(hb, part_1, edges, builds):
    entry = hb.gate_c8(_c8(hb, part_1, edges), builds)
    assert entry["status"] == hb.FAIL
    assert len(entry["problems"]) == len(part_1) + len(edges) + len((builds or {}).get("problems", []))


def test_the_three_d60_edges_are_accepted_only_while_they_stay_not_recorded(hb):
    accepted = [{"consumer": c, "artifact": p, "state": "NOT RECORDED", "acceptance": d, "consumer_value": None,
                 "producer_value": "c" * 64} for (c, p), d in hb.ACCEPTED_NOT_RECORDED.items()]
    assert len(accepted) == 3 and hb.chain_problems(accepted) == []
    assert hb.gate_c8(_c8(hb, edges=accepted), None)["status"] == hb.PENDING
    assert hb.gate_c8(_c8(hb, edges=accepted), {"problems": []})["status"] == hb.PASS
    changed = [{**accepted[0], "state": "DIFFERENT"}] + accepted[1:]
    assert hb.gate_c8(_c8(hb, edges=changed), {"problems": []})["status"] == hb.FAIL


def test_an_edge_named_like_an_accepted_one_is_not_accepted_without_its_acceptance(hb):
    (consumer, producer), decision = next(iter(hb.ACCEPTED_NOT_RECORDED.items()))
    for edge in ({"consumer": consumer, "artifact": producer, "state": "NOT RECORDED"},
                 {"consumer": consumer, "artifact": "C2-310", "state": "NOT RECORDED", "basis": decision},
                 {"consumer": "another consumer", "artifact": producer, "state": "NOT RECORDED"}):
        assert hb.gate_c8(_c8(hb, edges=[edge]), {"problems": []})["status"] == hb.BLOCKED


def _commit(root, rels):
    git = ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
    subprocess.run(["git", "init", "-q", str(root)], check=True, env=GIT_ENV)
    subprocess.run(git + ["add", "--", *rels], check=True, env=GIT_ENV)
    subprocess.run(git + ["commit", "-q", "-m", "synthetic"], check=True, env=GIT_ENV)


def _accepted_problems(hb, chain):
    return [p for p in chain["problems"] if any(p.startswith(f"{c} -> {a}:") for c, a in hb.ACCEPTED_NOT_RECORDED)]


def test_only_the_three_d60_edges_carry_an_acceptance_in_a_built_chain(hb, tmp_path):
    # Without a committed producer file the three accepted edges fall outside their acceptance; with it they pass.
    record, _, chain = hb.build_record(_synthetic_root(hb, tmp_path / "loose"))
    accepted = {(e["consumer"], e["artifact"]): e["acceptance"] for e in chain["edges"] if "acceptance" in e}
    assert accepted == dict(hb.ACCEPTED_NOT_RECORDED)
    assert {e["state"] for e in chain["edges"] if "acceptance" in e} == {hb.NOT_RECORDED}
    loose = _accepted_problems(hb, chain)
    assert len(loose) == 3 and all(p.endswith("the producer has no hash") for p in loose)
    assert hb.gate_c8(record["c8"], {"problems": []})["status"] == hb.BLOCKED
    committed = _synthetic_root(hb, tmp_path / "committed")
    _commit(committed, sorted({producer for _, producer in hb.ACCEPTED_NOT_RECORDED}))
    _, _, chain = hb.build_record(committed)
    assert _accepted_problems(hb, chain) == []


def test_a_step_without_a_record_blocks_c8_through_validate_and_exits_2(hb, tmp_path, monkeypatch, capsys):
    root = _synthetic_root(hb, tmp_path)
    journal = (root / hb.JOURNAL_REL).read_text(encoding="utf-8").split("\n")
    journal[hb.DETERMINISM_RECORDS[0]["line"] - 1] = "edited"
    (root / hb.JOURNAL_REL).write_text("\n".join(journal), encoding="utf-8")
    monkeypatch.setattr(hb, "PROJECT_ROOT", root)
    assert hb.build(root, root) == 0
    capsys.readouterr()
    assert hb.validate(False) == 2
    lines = capsys.readouterr().out.splitlines()
    c8 = next(line for line in lines if line.split()[1:2] == ["C8"])
    assert c8.split()[0] == hb.BLOCKED and STEP_GAP in c8
    assert not [line for line in lines if line.split()[:1] == [hb.FAIL]]


# ---------------------------------------------------------------- accepted gaps, part 2 precedence, incomplete builds


DIGEST = "d" * 64


@pytest.mark.parametrize("consumer_value,producer_value,status", [
    (None, DIGEST, "PENDING"),
    (None, None, "BLOCKED"),
    (None, "not a digest", "BLOCKED"),
    (DIGEST, None, "BLOCKED"),
])
def test_an_accepted_gap_needs_a_consumer_without_a_hash_and_a_producer_with_one(hb, consumer_value, producer_value,
                                                                               status):
    (consumer, producer), decision = next(iter(hb.ACCEPTED_NOT_RECORDED.items()))
    edge = {"consumer": consumer, "artifact": producer, "state": hb.edge_state(consumer_value, producer_value),
            "acceptance": decision, "consumer_value": consumer_value, "producer_value": producer_value}
    assert hb.gate_c8(_c8(hb, edges=[edge]), None)["status"] == status


COLLECTION_ERROR = (".py::tests.test_regression", "error")
COMPLETE_PART_1 = {"problems": [], "blocked": [], "runs": [{"name": "full suite"}, {"name": "hygiene"}]}


@pytest.mark.parametrize("cases,exit_status", [
    ([(n, "passed") for n in REPOSITORY_NODES[:2]] + [COLLECTION_ERROR], 2),
    ([(n, "failure" if i == 0 else "passed") for i, n in enumerate(REPOSITORY_NODES)]
     + [(REPOSITORY_NODES[1], "passed")], 1),
    ([COLLECTION_ERROR], 2),
])
def test_an_error_in_the_report_fails_part_2_before_the_test_set_is_checked(hb, cases, exit_status):
    status, problems = hb.judge_repository_run(cases, exit_status)
    assert status == hb.FAIL and problems[0].startswith("failed or errored")
    assert hb.gate_c9(COMPLETE_PART_1, (status, problems))["status"] == hb.FAIL


def test_a_collection_error_fails_a_real_part_2_run_and_c9(hb, tmp_path):
    root = _repository(tmp_path, header="import module_that_does_not_exist_anywhere\n")
    result = hb.run_repository_tests(root)
    assert result["status"] == hb.FAIL and result["problems"][0].startswith("failed or errored")
    assert hb.gate_c9(COMPLETE_PART_1, (result["status"], result["problems"]))["status"] == hb.FAIL


def test_a_test_set_other_than_the_three_without_an_error_still_blocks_part_2_and_c9(hb):
    # pytest exits non-zero when a requested node ID is missing; with no error in the report the set check decides.
    status, problems = hb.judge_repository_run([(n, "passed") for n in REPOSITORY_NODES[:2]], 4)
    assert status == hb.BLOCKED and problems[0].startswith("the reported tests differ")
    assert hb.gate_c9(COMPLETE_PART_1, (status, problems))["status"] == hb.BLOCKED


def _fake_builds(hb, monkeypatch, root, outcome):
    # Each build child is replaced: outcome maps PYTHONHASHSEED to an exit code and the bytes written to every
    # output, or None for no output; the comparison inside determinism runs unchanged.
    real = subprocess.run

    def run(args, **kwargs):
        if list(args[1:3]) != ["-c", hb.CHILD_BUILD]:
            return real(args, **kwargs)
        code, data = outcome[kwargs["env"]["PYTHONHASHSEED"]]
        if data is not None:
            for rel in hb.OUTPUTS:
                _put(Path(args[4]), rel, data)
        return subprocess.CompletedProcess(args, code, "", "")

    monkeypatch.setattr(hb, "PROJECT_ROOT", root)
    monkeypatch.setattr(hb.subprocess, "run", run)


CLEAN_C8 = {"part_1_per_step_records": {"problems": []}, "part_2_hash_chain": {"problems": []}}


@pytest.mark.parametrize("outcome,canonical,status", [
    ({"0": (1, None), "1": (0, b"same")}, True, "BLOCKED"),
    ({"0": (0, b"same"), "1": (0, None)}, True, "BLOCKED"),
    ({"0": (1, b"same"), "1": (0, b"same")}, True, "BLOCKED"),
    # a failed build that still wrote an output differing from the canonical one: never compared, so not a FAIL
    ({"0": (1, b"other"), "1": (0, b"same")}, True, "BLOCKED"),
    ({"0": (0, b"same"), "1": (0, b"same")}, False, "BLOCKED"),
    ({"0": (0, b"same"), "1": (0, b"other")}, True, "FAIL"),
    ({"0": (0, b"same"), "1": (0, b"same")}, True, "PASS"),
])
def test_a_missing_build_output_blocks_c8_and_only_a_byte_difference_fails_it(hb, tmp_path, monkeypatch, outcome,
                                                                             canonical, status):
    root = tmp_path / "root"
    root.mkdir()
    if canonical:
        for rel in hb.OUTPUTS:
            _put(root, rel, b"same")
    _fake_builds(hb, monkeypatch, root, outcome)
    result = hb.determinism()
    assert bool(result["differences"]) is (status == "FAIL")
    assert set(result["differences"]) <= set(result["problems"])
    assert hb.gate_c8(CLEAN_C8, result)["status"] == status
    # identical outputs satisfy the byte comparison only: an open part 1 gap still keeps C8 from PASS
    assert hb.gate_c8(_c8(hb, part_1=[STEP_GAP]), result)["status"] == ("FAIL" if status == "FAIL" else "BLOCKED")
