# S33-b re-check 2 report (draft 01)

**Status:** written on 2026-11-05 (`date` before the write: 03:30:06 +07) by the review session S33-b, turn 3 (re-check
2, the last ordinary round under OD-P3-135, limited to the `stage_times` block); subject evidence-19-draft-04.json
(SHA-256 `fdade14a90454611470910086078314be232d4ede74a2d28192a359f5c5f66bd`) and docs-19-draft-03.md (SHA-256
`e0c1a6b459f8050c23d106e66e5b286471e328504b0db5438b925f6a7cc977e4`, unchanged); verdict: PASS (S33b-2 and S33b-10
closed by draft 04; no MATERIAL or rule-4 finding left open by this review; section 4).

Basis: the Owner's message of 03:24 +07 (turn 3), the turn-2 message and the brief `s33b-review-brief-draft-01.md`;
the re-check 1 report `s33b-recheck1-report-draft-01.md` (SHA-256
`df9d3ed6226166464df1588e22c3d256f2fb0d91745a0d644adfe4c40e0a3c94`), with its correction of 40 `sources` entries. The
status line and opening paragraph of the subject still say "draft 01" (N-P9-7 (b)); not a finding. `[I]` marks an
inference of this session.

## 1. What was read

`s33b_sha_check_t3.py`: 14 files checked (the six `git show` copies of S-C, evidence drafts 03 and 04, docs-19 draft
03, `pha9-turn-report-09.md`, the two earlier reports of this session, `timing-gate-report-02.md`,
`timing-stage2-report-02.md`): 14 OK, 0 different; the name `s33b-recheck2-report-draft-01.md` free before this write.

| File | How read |
|---|---|
| evidence-19-draft-04.json; evidence-19-draft-03.json | through `s33b_diff_v03_v04.py`: every changed line printed, the lines outside the block compared byte for byte, both parsed as JSON, every top-level key other than `stage_times` compared, both `stage_times` blocks printed |
| docs-19-draft-03.md | SHA-256 only (unchanged since turn 2) |
| timing-gate-report-02.md; timing-stage2-report-02.md | the limited scripts of turn 1, run again into new files of the session folder; no line held |
| `run_report.py` (S-C copy) | lines 259 to 304, as read in turn 1 |
| pha9-turn-report-09.md | SHA-256 checked; not read (the diff gives every change) |

No file of the never-read list, of `data/`, `artifacts/` or `docs/evidence/`, no file inside a copy and no file kept by
the harness was opened.

## 2. Findings

### 2.1 S33b-2 and S33b-10

| ID | Severity, rule-4 | Status | Reason and lines |
|---|---|---|---|
| S33b-2 | NON-MATERIAL, yes | closed by draft 04 | its other blocks were closed by draft 03 (re-check 1 report, section 2.1: evidence lines 124, 141, 192, 197; docs lines 55, 65, unchanged in draft 04); `stage_times` (evidence draft 04 lines 184 to 189) now names the run of each key, as section 3 (c) shows. |
| S33b-10 | MATERIAL, yes | closed by draft 04 | evidence draft 04 line 185: `stage_1` `step33-timing-03`, report `timing-stage2-report-02.md`; line 186: `stage_2` `step33-timing-04`, same report; line 187: `stage_2_against_stage_1` `run_ids` `step33-timing-04` and `step33-timing-03`, same report; line 188: `stage_2_projection_at_the_gate` `step33-timing-03`, report `timing-gate-report-02.md`; the block-level `run_id` removed. Each as the re-check 1 report, sections 2.2 and 2.3, proposes; each value equal to the line of the report named (section 3 (c)). |

### 2.2 New findings caused by draft 04

| ID | Severity | rule-4 | Where | Finding | Evidence | Proposed remedy |
|---|---|---|---|---|---|---|
| S33b-12 | OBSERVATION | no | evidence draft 04 line 188, key `assumption` | The assumption text "each of folds 1 to 4 takes as long as fold 0 for the U job and the pilot job of each model" has the words of line 108 of `timing-gate-report-02.md` ("assumption: each of folds 1 to 4 takes as long as fold 0, for the U job and the pilot job of each model") without its comma after "fold 0" (N-P9-25). The text is kept from drafts 02 and 03, as the Owner directed; the meaning is the same. Draft 04 places it beside `"report": "timing-gate-report-02.md"`, where it reads as that report's line. | the limited-script output of turn 3, report line 108; evidence draft 03 line 189 | None needed; optionally add the comma at the docs commit so that the text equals the report line. |

No other new finding.

## 3. Checks (b) and (c)

- **(b) Draft 04 against draft 03.** `s33b_diff_v03_v04.py` (difflib): one change, draft 03 lines 185 to 189 replaced
  by draft 04 lines 185 to 188, all inside the `stage_times` block (draft 03 lines 184 to 190, draft 04 lines 184 to
  189); changed lines outside the block: 0; the lines before and after the block byte-equal in the two drafts; both
  valid JSON; the top-level keys and their order equal; the value of every top-level key other than `stage_times`
  equal. Result: only the block changed.
- **(c) Each key of `stage_times`.**

| Key | run_id or run_ids | report | String against draft 03 | Value against the report line (limited script, turn 3) |
|---|---|---|---|---|
| `stage_1` | `step33-timing-03`: as re-check 1, 2.2 and 2.3 | `timing-stage2-report-02.md`: as 2.3 | `band` equal to draft 03 `stage_1` | line 226 "stage 1: 16 to below 32 minutes": equal; the time of the stage-1 manifest `fce5df6f…` named on line 3 (`run_report.py` lines 291 and 302), the manifest of `step33-timing-03` (gate report 02 lines 3 and 4; contract line 867) |
| `stage_2` | `step33-timing-04`: as 2.2 and 2.3 | `timing-stage2-report-02.md`: as 2.3 | `band` equal to draft 03 `stage_2` | line 227 "stage 2: 64 minutes to below two hours": equal; the report's run identifier `step33-timing-04` (line 5) |
| `stage_2_against_stage_1` | `step33-timing-04`, `step33-timing-03`: as 2.2 and 2.3 | `timing-stage2-report-02.md`: as 2.3 | `ratio` equal to draft 03 | line 228 "stage 2 against stage 1: 4": equal |
| `stage_2_projection_at_the_gate` | `step33-timing-03`: as 2.2 and 2.3 | `timing-gate-report-02.md`: as 2.3 | `band` equal to the text of draft 03 before ", assuming "; `assumption` equal to its text after "assuming " | line 107 "64 minutes to below two hours": equal; line 108: the same words, one comma fewer (S33b-12); the report's run identifier `step33-timing-03` (line 4) |

Result: every key carries the run and the report that the records give, and every value equals its report line.

## 4. Verdict

PASS. Draft 04 closes S33b-10 (MATERIAL, rule-4) and the last part of S33b-2 (NON-MATERIAL, rule-4); the Owner closes
both (OD-P3-107 item (4)). After that, no MATERIAL or rule-4 finding of S33-b is open: S33b-1 is closed by the Owner;
S33b-3 to S33b-6 and S33b-8 are remedied in draft 03 and recorded; S33b-7, S33b-9, S33b-11 and S33b-12 are
observations. M15 (contract line 306) can then be decided by the Owner. No finding falls under OD-P3-107 item (3)
`[I: the text of that item was not read; no finding concerns data access or leakage]`.

## 5. Commands run

| # | Command (purpose) | Expected exit | Exit got |
|---|---|---|---|
| 1 | bare `wc -l` of the PHASE 3 plan and the protocol: 663, 1622, `2285 total`, no Σ line | 0 | 0, as expected |
| 2 | `date` (03:28:30); `git rev-parse --abbrev-ref HEAD`; `git rev-parse HEAD`; `git ls-remote origin refs/heads/main`; `git log -5`; `git status --porcelain` on the plan, protocol, contract, STEP plan, `src`, `tests`: `main`, HEAD = origin main = S-C, status empty | 0 | 0, as expected |
| 3 | `python3 -I s33b_sha_check_t3.py`, then `s33b_diff_v03_v04.py`, then the limited scripts of gate report 02 and stage-2 report 02, each into a `s33b-out-t3-` file | 0 | 0; 14 of 14 equal, name free |
| 4 | `date` before this write | 0 | 0 |

M1: the protocol copy of S-C equal to `8532e880…` and the PHASE 3 plan copy equal to `8afc0651…` (SHA script), the
plan's last §17 row (line 653) holding the protocol's code, as in turn 1. No run, test, block, commit, push, backup,
`cp` or `rm`; no existing file changed; no contact with the Pha 9 session.

## 6. Open questions for the Owner

1. S33b-12: keep the assumption text as in draft 04, or add the comma at the docs commit?
