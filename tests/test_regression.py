import copy
import hashlib
import importlib.util

import pytest

from src import config
from src.paths import PROJECT_ROOT
from src.pipeline import evidence as ev
from src.pipeline import regression as RG
from src.pipeline import splits
from tests.test_bureau import _build, _expected, _membership, _synthetic_bureau

ID = config.ID_COLUMN
CURRENT = (59, 11, 8)
GOVERNANCE_TITLE = "governance counts DEC 57 · DEC-049+ 9 · [CHƯA CHỐT] 8"
SCOPE_TITLE = "writes only in the allowed paths"


def _script():
    spec = importlib.util.spec_from_file_location("aggregate_bureau", PROJECT_ROOT / "scripts/aggregate_bureau.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


AB = _script()


def _output(*gates, summary=None):
    lines = [f"  {status:<6}{code} {title}" + (f"   [{detail}]" if detail else "")
             for status, code, title, detail in gates]
    passed = sum(1 for g in gates if g[0] == "PASS")
    failed = sum(1 for g in gates if g[0] == "FAIL")
    summary = summary or f"PASS {passed} · FAIL {failed} (G18 determinism and G20 pytest run separately)"
    return "\n".join(lines) + f"\n\n{summary}\n"


GATES = (("PASS", "G1", "raw integrity", None), ("FAIL", "G21", GOVERNANCE_TITLE, "(59, 11, 8)"))


def test_a_valid_gate_failure_is_an_executed_run():
    gates, problems = RG.validator_run(1, _output(*GATES), "")
    assert problems == []
    assert gates[1] == ("FAIL", "G21", GOVERNANCE_TITLE, "(59, 11, 8)")


def test_handoff_summary_with_not_applicable_and_executions():
    out = ("  PASS           L1.1 first\n  NOT_APPLICABLE L2.1 second\n\n"
           "PASS 1 · FAIL 0 · NOT_APPLICABLE 1 (2 gate executions; 2 gates defined)\n")
    assert RG.validator_run(0, out, "")[1] == []
    wrong = out.replace("2 gate executions", "3 gate executions")
    assert RG.validator_run(0, wrong, "")[1]


@pytest.mark.parametrize("case", ["crash", "missing_summary", "malformed_summary", "repeated_summary", "stderr_only",
                                  "fail_count_mismatch", "exit_zero_with_failures", "exit_two", "traceback"])
def test_execution_failures_are_never_gate_results(case):
    out, err, code = _output(*GATES), "", 1
    if case == "crash":
        out, err = "", "STOP - pre-read checks:\n  sealed membership differs\n"
    elif case == "missing_summary":
        out = out.rsplit("\n\n", 1)[0] + "\n"
    elif case == "malformed_summary":
        out = out.replace("FAIL 1 (", "FAIL one (")
    elif case == "repeated_summary":
        out = out + "PASS 1 · FAIL 1 (again)\n"
    elif case == "stderr_only":
        err = "Traceback (most recent call last):\n  KeyError: 'verdict'\n"
    elif case == "fail_count_mismatch":
        out = out.replace("FAIL 1 (", "FAIL 2 (")
    elif case == "exit_zero_with_failures":
        code = 0
    elif case == "exit_two":
        code = 2
    else:
        out = "Traceback (most recent call last):\n" + out
    assert RG.validator_run(code, out, err)[1]


def _classify(gates, step="STEP 2.3", recorded=(57, 9, 8), own_scope=(), current=CURRENT):
    return RG.classify(AB.BASELINE, step, list(gates), current, recorded, AB.ALLOWED_STATUS, list(own_scope), 7)


def _only(result, label):
    others_empty = all(not items for name, items in result.items() if name != label)
    return others_empty and [f["item"] for f in result[label]]


def test_classified_failures_carry_reason_codes():
    result = _classify([("FAIL", "G21", GOVERNANCE_TITLE, "(59, 11, 8)"), ("FAIL", "G5", "membership", None)])
    assert result["governance baseline drift"][0]["reason"] == "GOVERNANCE_SNAPSHOT"
    assert result["implementation regression"][0]["reason"] == "NO_ACCEPTED_CAUSE"
    wrong = _classify([("FAIL", "G21", GOVERNANCE_TITLE, "(57, 9, 8)")])
    assert wrong["implementation regression"][0]["reason"] == "CAUSE_NOT_PROVEN"
    assert "not the current count" in wrong["implementation regression"][0]["explanation"]


def test_governance_gate_with_the_snapshot_cause_is_drift():
    result = _classify([("FAIL", "G21", GOVERNANCE_TITLE, "(59, 11, 8)")])
    assert _only(result, "governance baseline drift") == ["STEP 2.3 G21"]
    handoff = _classify([("FAIL", "L3.21", "governance counts 48 / 0 / 8",
                          "{'dec': 59, 'dec_049_plus': 11, 'chua_chot': 8}")], step="STEP 1.8", recorded=None)
    assert _only(handoff, "governance baseline drift") == ["STEP 1.8 L3.21"]


@pytest.mark.parametrize("gate,recorded,current", [
    (("FAIL", "G21", GOVERNANCE_TITLE, "(57, 9, 8)"), (57, 9, 8), CURRENT),
    (("FAIL", "G21", GOVERNANCE_TITLE, "(58, 10, 8)"), (57, 9, 8), CURRENT),
    (("FAIL", "G21", GOVERNANCE_TITLE, "(59, 11, 8)"), (57, 9, 8), (60, 12, 8)),
    (("FAIL", "G21", GOVERNANCE_TITLE, "(59, 11, 8)"), (58, 10, 8), CURRENT),
    (("FAIL", "G21", "governance counts DEC 56 · DEC-049+ 9 · [CHƯA CHỐT] 8", "(59, 11, 8)"), (57, 9, 8), CURRENT),
    (("FAIL", "G21", GOVERNANCE_TITLE, "malformed"), (57, 9, 8), CURRENT),
])
def test_governance_gate_with_another_cause_is_a_regression(gate, recorded, current):
    result = _classify([gate], recorded=recorded, current=current)
    assert _only(result, "implementation regression")


def _scope(*items):
    return ("FAIL", "G19", SCOPE_TITLE, repr(list(items)))


LATER_PROCESSED = ("data/processed holds ['blocks/application.parquet', 'blocks/bureau.parquet', "
                   "'blocks/bureau_balance.parquet', 'fairness_code_gender.parquet']")


def test_scope_gate_listing_only_later_step_files_is_scope_baseline():
    result = _classify([_scope(LATER_PROCESSED, "unexpected change: ?? src/features/bureau.py",
                               "unexpected change:  M docs/quyet-dinh-da-chot.md")])
    assert _only(result, "later-STEP scope baseline") == ["STEP 2.3 G19"]


@pytest.mark.parametrize("gate,own_scope", [
    (_scope("unexpected change: ?? src/features/unplanned.py"), ()),
    (_scope("data/processed holds ['blocks/application.parquet', 'fairness_code_gender.parquet', 'stray.parquet']"),
     ()),
    (_scope("data/processed holds ['blocks/bureau.parquet', 'fairness_code_gender.parquet']"), ()),
    (_scope("artifacts holds unexpected files"), ()),
    (_scope(LATER_PROCESSED), ("unexpected change: ?? notes.txt",)),
    (("FAIL", "G19", SCOPE_TITLE, "not a list"), ()),
])
def test_scope_gate_with_an_unexpected_file_is_a_regression(gate, own_scope):
    assert _only(_classify([gate], own_scope=own_scope), "implementation regression")


def test_sealed_folder_is_matched_through_the_registry_count():
    folder = RG.SEALED_DIR
    names = [f"f{i}" for i in range(7)]
    ok = ("FAIL", "G20", SCOPE_TITLE, repr([f"{folder} holds {names}"]))
    assert _only(_classify([ok], step="STEP 2.2"), "later-STEP scope baseline")
    extra = ("FAIL", "G20", SCOPE_TITLE, repr([f"{folder} holds {names + ['f7']}"]))
    assert _only(_classify([extra], step="STEP 2.2"), "implementation regression")
    exists = ("FAIL", "G15", SCOPE_TITLE, repr([f"{folder} exists"]))
    assert _only(_classify([exists], step="STEP 2.1", recorded=None), "later-STEP scope baseline")
    assert _only(_classify([exists], step="STEP 2.3"), "implementation regression")


def test_unknown_gates_and_changed_accepted_details_are_regressions():
    assert _only(_classify([("FAIL", "G5", "sealed membership verified", None)]), "implementation regression")
    accepted = RG.PREVIOUSLY_ACCEPTED["STEP 1.8"]
    supplied = {code: (detail, []) for code, detail in accepted.items()}
    gate = ("FAIL", "L3.20", "readiness verdict recomputed", accepted["L3.20"])
    same = RG.classify(AB.BASELINE, "STEP 1.8", [gate], CURRENT, None, AB.ALLOWED_STATUS, [], 7, supplied)
    assert _only(same, "previously accepted baseline") == ["STEP 1.8 L3.20"]
    changed = _classify([("FAIL", "L1.3", "pins", "['src/features/bureau.py']")], step="STEP 1.8", recorded=None)
    assert _only(changed, "implementation regression")


EVIDENCE = AB.APPLICATION_EVIDENCE_REL.as_posix()
REPORT = "docs/10-application-block.md"
CHECKS = [("PASS", "M", "canonical content hashes"), ("PASS", "A", "sealed block bytes (recorded SHA-256)"),
          ("PASS", "A", "data/processed/blocks/application.parquet"), ("FAIL", "E", EVIDENCE), ("FAIL", "E", REPORT)]
CANONICAL = {"block": {"development": {"content_sha256": "a" * 64}, "holdout": {"content_sha256": "b" * 64}},
             "governance": {"dec": 57, "dec_049_plus": 9, "chua_chot": 8, "provenance": "NEW"}, "verdict": "PASS"}
CANONICAL_REPORT = "# Block\n\n**Verdict: PASS**\n\nBody.\n\nGovernance counts: DEC 57 · DEC-049+ 9 · [CHƯA CHỐT] 8.\n"


def _rebuilt():
    e = copy.deepcopy(CANONICAL)
    e["governance"].update(dec=59, dec_049_plus=11)
    e["verdict"] = "STOP"
    return e


def _rebuilt_report():
    return CANONICAL_REPORT.replace("PASS", "STOP").replace("DEC 57 · DEC-049+ 9", "DEC 59 · DEC-049+ 11")


def _drift(**change):
    args = {"checks": CHECKS, "verdicts": ["STOP", "STOP"], "canonical": CANONICAL, "builds": [_rebuilt(), _rebuilt()],
            "canonical_report": CANONICAL_REPORT, "reports": [_rebuilt_report(), _rebuilt_report()],
            "artifacts_equal": True, "current": CURRENT}
    args.update(change)
    return RG.drift_problems(AB.BASELINE, "STEP 2.3", **args)


def test_true_determinism_drift_has_no_problem():
    assert _drift() == []


def _seed_dependent():
    other = _rebuilt()
    other["block"]["holdout"]["content_sha256"] = "c" * 64
    return [_rebuilt(), other]


def _non_governance_evidence():
    e = _rebuilt()
    e["block"]["rows"] = 3
    return [e, copy.deepcopy(e)]


def _missing_hash():
    e = {k: v for k, v in _rebuilt().items() if k != "block"}
    return {"canonical": {k: v for k, v in CANONICAL.items() if k != "block"}, "builds": [e, copy.deepcopy(e)]}


def _wrong_source():
    e = _rebuilt()
    e["governance"].update(dec=57, dec_049_plus=9)
    return [e, copy.deepcopy(e)]


@pytest.mark.parametrize("change", [
    {"builds": _seed_dependent()},
    {"reports": [_rebuilt_report(), _rebuilt_report() + "extra\n"]},
    {"builds": _non_governance_evidence()},
    {"reports": [_rebuilt_report().replace("Body.", "Other body.")] * 2},
    {"builds": _wrong_source()},
    {"canonical": dict(CANONICAL, verdict="STOP")},
    _missing_hash(),
    {"artifacts_equal": False},
    {"checks": CHECKS[:1] + [("FAIL", "A", "sealed block bytes (recorded SHA-256)")] + CHECKS[2:]},
    {"checks": [c for c in CHECKS if c[0] == "PASS"]},
    {"verdicts": ["STOP"]},
    {"current": (57, 9, 8)},
], ids=["seed_dependent", "seed_dependent_report", "evidence_non_governance", "report_non_governance",
        "verdict_not_from_counts", "canonical_not_pass", "missing_hash", "artifact_bytes", "failed_layer_a",
        "gate_did_not_fail", "one_build_verdict", "no_count_change"])
def test_false_determinism_drift_is_a_regression(change):
    assert _drift(**change)


DETERMINISM_OUT = ("verdict: STOP\nverdict: STOP\n" + "".join(f"  {s:<6}{layer} {name}\n" for s, layer, name in CHECKS)
                   + "\nG18 FAIL — two builds (PYTHONHASHSEED 0 and 1) and the canonical outputs agree\n")


@pytest.mark.parametrize("code,out,err,ok", [
    (1, DETERMINISM_OUT, "", True),
    (1, DETERMINISM_OUT, "Traceback (most recent call last):\n", False),
    (1, DETERMINISM_OUT.rsplit("\n\n", 1)[0] + "\n", "", False),
    (0, DETERMINISM_OUT, "", False),
    (1, DETERMINISM_OUT.replace("verdict: STOP\n", "", 1), "", False),
    (1, DETERMINISM_OUT.replace("G18 FAIL", "G19 FAIL"), "", False),
])
def test_historical_determinism_run_is_parsed_strictly(code, out, err, ok):
    checks, verdicts, problems = RG.determinism_run(code, out, err, "G18")
    assert (problems == []) is ok
    if ok:
        assert checks == CHECKS and verdicts == ["STOP", "STOP"]


def _files(root):
    return {p: (p.stat().st_size, p.stat().st_mtime_ns, p.stat().st_ino) for p in root.rglob("*") if p.is_file()}


def _inputs(root):
    ids = _membership(root)
    rows = _synthetic_bureau(ids)
    covered = len(set(rows.column(ID).to_pylist()) & set(ids.tolist()))
    return {"bureau": rows}, {"bureau": _build}, {"bureau": _expected("bureau")}, {"bureau": covered}


def _seal(root, inputs, recorded=None, checks=lambda candidates: []):
    tables, builds, expected, covered = inputs
    return AB.seal_after_checks(root, root, tables, builds, expected, covered, recorded or {}, checks)


def _sealed_path(root, inputs):
    tables, builds, expected, covered = inputs
    _, record = splits.route_rows(root, root, tables["bureau"], ID, _build, "bureau", expected["bureau"],
                                  compare_only=True)
    return root / record["path"]


def test_a_failed_check_before_the_seal_writes_nothing(tmp_path):
    inputs = _inputs(tmp_path)
    before = _files(tmp_path)
    seen = {}

    def failing(candidates):
        seen.update(candidates)
        return ["bureau: reference_oracle"]

    with pytest.raises(AB.SealRefused, match="reference_oracle"):
        _seal(tmp_path, inputs, checks=failing)
    assert _files(tmp_path) == before
    assert list(seen) == ["bureau"]
    dev_ids = set(splits.load_development(tmp_path)[ID].tolist())
    assert set(seen["bureau"].column(ID).to_pylist()) == dev_ids


def test_routing_failure_before_the_seal_writes_nothing(tmp_path):
    tables, builds, expected, covered = _inputs(tmp_path)
    before = _files(tmp_path)
    with pytest.raises(AB.SealRefused, match="coverage"):
        _seal(tmp_path, (tables, builds, expected, {"bureau": covered["bureau"] + 1}))
    assert _files(tmp_path) == before


def test_existing_seal_is_confirmed_and_never_rewritten(tmp_path):
    inputs = _inputs(tmp_path)
    sealed = _seal(tmp_path, inputs)
    record = sealed["bureau"][1]
    after_first = _files(tmp_path)
    again = _seal(tmp_path, inputs, recorded={"bureau": record})
    assert _files(tmp_path) == after_first
    assert again["bureau"][1]["file_sha256"] == record["file_sha256"]


def test_conflicting_existing_seal_stops_and_stays_untouched(tmp_path):
    inputs = _inputs(tmp_path)
    path = _sealed_path(tmp_path, inputs)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"different")
    before = _files(tmp_path)
    with pytest.raises(AB.SealRefused, match="sealed_conflict_free"):
        _seal(tmp_path, inputs)
    assert _files(tmp_path) == before and path.read_bytes() == b"different"


def test_candidate_differing_from_the_recorded_seal_stops(tmp_path):
    inputs = _inputs(tmp_path)
    before = _files(tmp_path)
    recorded = {"path": "x", "file_sha256": "f" * 64, "content_sha256": "f" * 64, "columns": []}
    with pytest.raises(AB.SealRefused, match="sealed_conflict_free"):
        _seal(tmp_path, inputs, recorded={"bureau": recorded})
    assert _files(tmp_path) == before


def test_compare_only_exposes_no_holdout_data(tmp_path):
    tables, builds, expected, covered = _inputs(tmp_path)
    before = _files(tmp_path)
    routed = AB.route(tmp_path, tmp_path, tables, builds, expected, covered, {}, compare_only=True)
    dev, record = routed["bureau"]
    assert _files(tmp_path) == before
    assert set(record) == {"block", "path", "file_sha256", "content_sha256", "columns", "checks", "orphans"}
    assert all(isinstance(v, bool) for v in record["checks"].values())
    assert all(isinstance(v, int) for v in record["orphans"].values())
    assert set(dev.column(ID).to_pylist()) == set(splits.load_development(tmp_path)[ID].tolist())


def _sha256(data):
    return hashlib.sha256(data).hexdigest()


# Manifest discrepancies the approved governance documents may cause, by registry snapshot; any other snapshot fails.
GOVERNANCE_MANIFEST_DELTA = {
    (59, 11, 8): [],
    (60, 12, 7): ["docs/00-pham-vi-du-an.md: SHA-256 differs from the pinned value",
                  "docs/00-pham-vi-du-an.md: classification unchanged does not match the base blob",
                  "docs/quyet-dinh-da-chot.md: SHA-256 differs from the pinned value"],
}


# The configuration module changed after the manifest was pinned; its pinned-value difference is accepted for exactly
# these bytes, so any further change to the file fails the real-manifest test again.
ACCEPTED_CONFIG_SHA256 = "e57593a98ebe58d9e1501f57bb4384e94ec93e320100efd203dfe67eebe14469"


def _manifest_matches(problems: list, counts: tuple) -> bool:
    expected = GOVERNANCE_MANIFEST_DELTA.get(tuple(counts))
    return expected is not None and problems == expected


def _manifest_case():
    # Sixteen base files differ from the base commit, more than the ten the handoff validator prints.
    base = {f"src/m{i:02d}.py": f"base {i}".encode() for i in range(20)}
    base[RG.FROZEN_MODULE] = b"frozen base"
    listing = {p: RG.blob_sha1(base[p]) for p in sorted(base)}
    current = dict(base)
    for p in [f"src/m{i:02d}.py" for i in range(15)] + [RG.FROZEN_MODULE]:
        current[p] = base[p] + b" cleaned"
    handoff = {path: role.encode() for role, path in RG.HANDOFF_FILES.items()}
    current.update(handoff)
    files = []
    for p in listing:
        entry = {"path": p, "base_blob_sha1": listing[p], "sha256": _sha256(current[p]),
                 "classification": "frozen" if p == RG.FROZEN_MODULE
                 else "unchanged" if current[p] == base[p] else "changed_after_base"}
        if p == RG.FROZEN_MODULE:
            entry["frozen_sha256"] = _sha256(base[p])
        files.append(entry)
    manifest = {"base_commit": "b" * 40, "roots": ["scripts", "src"], "append_only": [], "files": files,
                "handoff_provenance": [{"path": p, "sha256": _sha256(d)} for p, d in handoff.items()]}
    evidence = {"provenance": {"base_commit": "b" * 40, "script": {"sha256": "0" * 64},
                               "contract": {"sha256": _sha256(handoff[RG.HANDOFF_FILES["contract"]])},
                               "plan": {"sha256": _sha256(handoff[RG.HANDOFF_FILES["plan"]])}}}
    differing = [p for p in listing if current[p] != base[p]]
    return manifest, listing, current, evidence, differing


def _baseline(manifest, listing, current, evidence, manifest_sha=None, handoff_sha=None):
    return RG.earlier_baseline(manifest, listing, current.get, evidence, manifest_sha or RG.MANIFEST_SHA256,
                               handoff_sha or AB.PINS[AB.HANDOFF_EVIDENCE_REL.as_posix()])


def test_complete_manifest_is_a_clean_baseline():
    manifest, listing, current, evidence, differing = _manifest_case()
    assert len(differing) == 16 and RG.manifest_problems(manifest, listing, current.get) == []
    earlier = _baseline(manifest, listing, current, evidence)
    assert all(problems == [] for _, problems in earlier.values())
    assert earlier["L1.4"][0] == str(differing[:10])
    gate = ("FAIL", "L1.4", "immutable paths byte-identical to the base commit", str(differing[:10]))
    result = RG.classify(AB.BASELINE, "STEP 1.8", [gate], CURRENT, None, AB.ALLOWED_STATUS, [], 7, earlier)
    assert _only(result, "previously accepted baseline") == ["STEP 1.8 L1.4"]


@pytest.mark.parametrize("change", ["path_11", "path_15", "unchanged_file", "frozen_sha", "frozen_missing",
                                    "omitted_from_manifest", "handoff_script", "manifest_pin"])
def test_any_manifest_mismatch_is_an_implementation_regression(change):
    manifest, listing, current, evidence, differing = _manifest_case()
    manifest_sha = None
    if change == "path_11":
        current[differing[10]] += b" edited"
    elif change == "path_15":
        current[differing[14]] += b" edited"
    elif change == "unchanged_file":
        current["src/m19.py"] += b" edited"
    elif change == "frozen_sha":
        current[RG.FROZEN_MODULE] += b" edited"
    elif change == "frozen_missing":
        del current[RG.FROZEN_MODULE]
    elif change == "omitted_from_manifest":
        manifest["files"] = [f for f in manifest["files"] if f["path"] != differing[12]]
    elif change == "handoff_script":
        current[RG.HANDOFF_FILES["script"]] += b" edited"
    else:
        manifest_sha = "f" * 64
    earlier = _baseline(manifest, listing, current, evidence, manifest_sha)
    gates = [("FAIL", code, "accepted handoff failure", detail) for code, (detail, _) in earlier.items()]
    result = RG.classify(AB.BASELINE, "STEP 1.8", gates, CURRENT, None, AB.ALLOWED_STATUS, [], 7, earlier)
    assert len(_only(result, "implementation regression")) == 5
    assert all(f["reason"] == "CAUSE_NOT_PROVEN" for f in result["implementation regression"])


@pytest.mark.parametrize("change", ["script_unchanged", "contract", "base_commit"])
def test_provenance_gate_needs_the_script_hash_as_its_only_cause(change):
    manifest, listing, current, evidence, _ = _manifest_case()
    p = evidence["provenance"]
    if change == "script_unchanged":
        p["script"]["sha256"] = _sha256(current[RG.HANDOFF_FILES["script"]])
    elif change == "contract":
        p["contract"]["sha256"] = "0" * 64
    else:
        p["base_commit"] = "c" * 40
    earlier = _baseline(manifest, listing, current, evidence)
    assert earlier["L4.19"][1] and earlier["L1.3"][1] == []


@pytest.mark.parametrize("handoff_sha,accepted", [(None, True), ("0" * 64, False)])
def test_provenance_gate_needs_the_pinned_handoff_evidence(handoff_sha, accepted):
    manifest, listing, current, evidence, _ = _manifest_case()
    earlier = _baseline(manifest, listing, current, evidence, handoff_sha=handoff_sha)
    gate = ("FAIL", "L4.19", "artifact provenance", None)
    result = RG.classify(AB.BASELINE, "STEP 1.8", [gate], CURRENT, None, AB.ALLOWED_STATUS, [], 7, earlier)
    if accepted:
        assert _only(result, "previously accepted baseline") == ["STEP 1.8 L4.19"]
        assert result["previously accepted baseline"][0]["reason"] == "KNOWN_CAUSE_UNCHANGED"
    else:
        assert _only(result, "implementation regression") == ["STEP 1.8 L4.19"]
        assert result["implementation regression"][0]["reason"] == "CAUSE_NOT_PROVEN"
        assert "pinned SHA-256" in result["implementation regression"][0]["explanation"]


def test_missing_earlier_baseline_is_never_an_accepted_failure():
    gates = [("FAIL", code, "accepted handoff failure", detail)
             for code, detail in RG.PREVIOUSLY_ACCEPTED["STEP 1.8"].items()]
    result = RG.classify(AB.BASELINE, "STEP 1.8", gates, CURRENT, None, AB.ALLOWED_STATUS, [], 7)
    assert len(_only(result, "implementation regression")) == 5
    assert all(f["reason"] == "CAUSE_NOT_PROVEN" and "not supplied" in f["explanation"]
               for f in result["implementation regression"])


def test_frozen_module_back_at_its_handoff_pin_is_not_the_accepted_cause():
    manifest, listing, current, evidence, _ = _manifest_case()
    frozen = next(f for f in manifest["files"] if f["path"] == RG.FROZEN_MODULE)
    frozen["frozen_sha256"] = frozen["sha256"]
    assert _baseline(manifest, listing, current, evidence)["L1.5"][1]


def test_real_manifest_covers_the_full_immutable_set():
    manifest = ev.read_json(PROJECT_ROOT / RG.MANIFEST_REL)
    assert _sha256((PROJECT_ROOT / RG.MANIFEST_REL).read_bytes()) == RG.MANIFEST_SHA256
    files = {f["path"]: f for f in manifest["files"]}
    for path in ("src/config.py", "src/loading.py", "src/paths.py", "tests/test_config.py", "tests/test_loading.py"):
        assert files[path]["classification"] == "changed_after_base"
    assert files[RG.FROZEN_MODULE]["classification"] == "frozen"
    assert {f["path"] for f in manifest["handoff_provenance"]} == set(RG.HANDOFF_FILES.values())
    listing = RG.base_listing(manifest)
    assert set(listing) == set(files) and len(files) == 105
    counts = RG.governance_counts()
    problems = RG.manifest_problems(manifest, listing, RG.read_project_file)
    assert _sha256((PROJECT_ROOT / "src/config.py").read_bytes()) == ACCEPTED_CONFIG_SHA256
    problems = [problem for problem in problems if problem != NON_GOV]
    assert _manifest_matches(problems, counts), f"governance {counts}: {problems}"
    handoff = PROJECT_ROOT / AB.HANDOFF_EVIDENCE_REL
    # Reached only when the list above is exactly the accepted delta and the configuration module has the accepted
    # bytes, so ignoring those paths hides nothing else.
    ignore = (RG.GOVERNANCE_FILES if GOVERNANCE_MANIFEST_DELTA[counts] else ()) + ("src/config.py",)
    earlier = RG.earlier_baseline(manifest, listing, RG.read_project_file, ev.read_json(handoff), RG.MANIFEST_SHA256,
                                  _sha256(handoff.read_bytes()), ignore)
    assert all(problems == [] for _, problems in earlier.values())
    differing = [p for p in listing if files[p]["classification"] != "unchanged"]
    assert len(differing) == 15 and "src/loading.py" in differing[10:]


def test_development_conflicts_are_found_before_any_write(tmp_path):
    inputs = _inputs(tmp_path)
    tables, builds, expected, covered = inputs
    dev, _ = splits.route_rows(tmp_path, tmp_path, tables["bureau"], ID, _build, "bureau", expected["bureau"],
                               compare_only=True)
    sha = splits.parquet_sha256(dev)
    assert AB.development_conflicts(tmp_path, {"bureau": dev}, {"bureau": {"development": sha}}) == []
    stale = {"bureau": {"development": "0" * 64}}
    assert AB.development_conflicts(tmp_path, {"bureau": dev}, stale)
    before = _files(tmp_path)
    with pytest.raises(AB.SealRefused, match="Development rebuild differs"):
        _seal(tmp_path, inputs, checks=lambda candidates: AB.development_conflicts(tmp_path, candidates, stale))
    assert _files(tmp_path) == before
    path = tmp_path / AB.DEV_RELS["bureau"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"stale")
    before = _files(tmp_path)
    with pytest.raises(AB.SealRefused, match="on disk differs"):
        _seal(tmp_path, inputs, checks=lambda candidates: AB.development_conflicts(tmp_path, candidates, {}))
    assert _files(tmp_path) == before and path.read_bytes() == b"stale"


GOV_DELTA = GOVERNANCE_MANIFEST_DELTA[(60, 12, 7)]
NON_GOV = "src/config.py: SHA-256 differs from the pinned value"


def _altered_config(path):
    data = RG.read_project_file(path)
    return data + b"x" if path == "src/config.py" else data


@pytest.mark.parametrize("problems,counts,ok", [
    ([], (59, 11, 8), True),
    (GOV_DELTA, (60, 12, 7), True),
    ([], (60, 12, 8), False),
    (GOV_DELTA, (61, 13, 7), False),
    (GOV_DELTA, (59, 11, 8), False),
    ([], (60, 12, 7), False),
    (GOV_DELTA[:2], (60, 12, 7), False),
    (list(reversed(GOV_DELTA)), (60, 12, 7), False),
    (GOV_DELTA + [NON_GOV], (60, 12, 7), False),
    (GOV_DELTA[:2] + ["docs/quyet-dinh-da-chot.md: missing"], (60, 12, 7), False),
    (GOV_DELTA[:2] + ["docs/quyet-dinh-da-chot.md: SHA-256 differs from the pinned VALUE"], (60, 12, 7), False),
])
def test_the_manifest_accepts_only_the_exact_governance_delta_of_a_known_snapshot(problems, counts, ok):
    assert _manifest_matches(problems, counts) is ok


def test_a_changed_non_governance_file_breaks_the_real_manifest_check():
    manifest = ev.read_json(PROJECT_ROOT / RG.MANIFEST_REL)
    problems = RG.manifest_problems(manifest, RG.base_listing(manifest), _altered_config)
    assert NON_GOV in problems and not _manifest_matches(problems, RG.governance_counts())


def test_ignoring_the_governance_files_keeps_every_other_baseline_check():
    manifest = ev.read_json(PROJECT_ROOT / RG.MANIFEST_REL)
    listing = RG.base_listing(manifest)
    handoff = PROJECT_ROOT / AB.HANDOFF_EVIDENCE_REL
    earlier = RG.earlier_baseline(manifest, listing, RG.read_project_file, ev.read_json(handoff), "0" * 64, "0" * 64,
                                  RG.GOVERNANCE_FILES)
    assert all("manifest differs from its pinned SHA-256" in p for _, p in earlier.values())
    assert "handoff evidence differs from its pinned SHA-256" in earlier["L4.19"][1]
    earlier = RG.earlier_baseline(manifest, listing, _altered_config, ev.read_json(handoff), RG.MANIFEST_SHA256,
                                  _sha256(handoff.read_bytes()), RG.GOVERNANCE_FILES)
    assert all(NON_GOV in p for _, p in earlier.values())
