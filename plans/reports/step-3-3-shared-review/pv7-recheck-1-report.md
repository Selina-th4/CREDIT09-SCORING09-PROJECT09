# Re-check PV7-R1: targeted re-check 1 of the review subject PV7 (report draft 01)

**Status:** written by the reviewer of re-check 1 of PV7, a fresh session opened for it on 2026-10-31 (session time
20:22 +07); this file written at 20:38:04 +07 (`date` before the write) and not changed after its SHA-256 was taken.
The first of at most two ordinary re-checks of PV7 under OD-P3-107 item (1) (PHASE 3 plan §16). Brief: the Owner's
paste of the re-check prompt (the text of §1 of `re-check-prompt-pv7-recheck-1-draft-01.md`, as the sheet V7 draft 04
C.2 names it; the prompt file itself was not opened here). The reviewer reviewed only: nothing in the repository was
written, staged, committed, pushed, merged or switched; no test and no code of the repository, of the drafts folder or
of a library was run; the two build scripts were read, not run. Every finding stays open; the reviewer closes,
resolves and downgrades nothing; "RESOLVED" below is the reviewer's assessment under OD-P3-107 item (5), and the Owner
decides. The context of the session was not compacted during the re-check as far as the session shows.

## 1. Subject, verdict and findings

Subject: `protocol-phase-3-v7-draft-03.md` with its diffs from version 6 and from draft 02, and the rows draft
`execution-plan-phase-3-v7-rows-draft-03.md` (§16.11 with OD-P3-131 and OD-P3-132; the §17 row of version 7), against
the Owner's decisions of 2026-10-31 18:38 +07 (`decision-sheet-2026-10-29-v7-draft-04.md` A.1; handling A.4).

**Verdict: PASS WITH CONDITIONS.** No MATERIAL finding, no rule-4 finding, no stop under OD-P3-107 item (3). Every
remedy is applied as decided and resolves its finding; one remedy text (PV7-1) adds a NON-MATERIAL defect (PV7-16).

| Finding | Assessment | Evidence (draft 03 lines unless named) |
|---|---|---|
| PV7-1 | RESOLVED | §17.3 line 828; new defect of the added sentence: PV7-16 |
| PV7-2 | RESOLVED | §10.5 lines 553 to 558, §10.6 line 585, §2 line 47 unchanged; attribution point PV7-17 |
| PV7-3 (b) | RESOLVED | §18.3 lines 931 to 937, §14 lines 729 to 730, §25 line 1372, §27.2 line 1502, §28 line 1570 |
| PV7-4 | RESOLVED | §22 lines 1328 to 1330, §25 line 1373, §27.2 line 1506; wording point PV7-19 |
| PV7-5 | RESOLVED | §9.6 lines 505 to 508 |
| PV7-6 (b) | RESOLVED | §25 line 1374, §27.2 line 1505 |
| PV7-7 | RESOLVED | §17.2 line 804 |
| PV7-8 | RESOLVED | §19.5 lines 1022 to 1024, §27.2 line 1499 |
| PV7-9 | RESOLVED | §27.2 lines 1497 and 1500 |
| PV7-10 | RESOLVED | §27.2 line 1503, §22 lines 1324 to 1328; rows draft line 24 item (10) |
| PV7-11 | RESOLVED | §26 lines 1396 to 1404; wording points PV7-18 |
| PV7-12 | RESOLVED | §21.5 lines 1257 to 1259, §25 line 1382; rows point PV7-21 (a) |
| PV7-13 | RESOLVED | 40 prose lines over 120 characters, none new (§3) |
| PV7-14 | RESOLVED | rows draft line 24 ("the §27.2 introduction"), line 25 (UD column "—") |
| PV7-15 | RESOLVED, as decided: no protocol text changed | §3 (edit map); its points stay for the STEP 3.3 code Pha |
| A3-1 | RESOLVED | §19.12 lines 1161 to 1163, §27.2 line 1507; consequence PV7-20 |

New findings:

| ID | Classification | Rule-4 | Where | Short |
|---|---|---|---|---|
| PV7-16 | NON-MATERIAL | no (the Owner may mark it) | draft 03 lines 829 to 831 (§17.3); line 1561 (§28) | S-i "ran check 1 only" (it ran checks 1 and 5); the U against U re-run asserted to be "above the bin sample" without evidence |
| PV7-17 | OBSERVATION | no | draft 03 lines 553 to 558 (§10.5 tag) | the `data_random_seed` override placed under "the behaviour shown by" row C and S-i, which never set that seed |
| PV7-18 | OBSERVATION | no | draft 03 lines 1396 to 1404 (§26) | wording of OD32-43/49 given to all four rows; OD32-34 not named; "or a test" for ER-1 not in the files; an open period |
| PV7-19 | OBSERVATION | no | draft 03 lines 1327 to 1330 (§22), line 1206 (§21.1) | "with no absolute count" beside "rounds as integers"; §21.1 not pointed to §22 |
| PV7-20 | OBSERVATION | no | draft 03 lines 1153 to 1163 (§19.12) | n_m below 20 with W_m implies a band of the pilot-job time through the formula |
| PV7-21 | OBSERVATION | no | rows draft 03 lines 24 and 25 | OD-P3-131 omits UD-58 from the plan §15 statuses it supersedes; OD-P3-132 does not name A3-1 |

Conditions of the verdict: (1) before OD-P3-132 the Owner decides PV7-16: remedied in a protocol draft 04 (which
changes the SHA-256 that OD-P3-131 names) or recorded under OD-P3-107 item (7) with its destination; (2) the
OBSERVATIONS PV7-17 to PV7-21 stay recorded in this report; the Owner may take any of them into a draft 04.

## 2. Integrity checks

- `rtk`: `wc -l` on the protocol and the PHASE 3 plan, run first as a command of its own (after the pre-brief command
  of RD-PV7R1-1, §7), ended with `2108 total`; no `Σ`.
- Items A, B and D: a script in the session's temporary folder hashed the 26 files and compared them with the list
  typed from the brief: every one equal, exit 0; the report file did not exist.
- Item C: each file saved with `git show main:<exact file>` into the temporary folder, then `shasum -a 256`: 11 files,
  every one equal to the brief, exit 0. `git log -1 --format=%H main -- <file>`: protocol `bb5e224a`, PHASE 3 plan
  `83df21de`, contract `4763078e`, S32-b report `ed288a1d`, `fold_procedure.py` `1dd8c139`, `runner.py` `5c4db9df`,
  `pipeline_onehot.py` and `pipeline_common.py` `1cc56c55`, `test_models_library_checks.py` `0127792d`,
  `test_models_s8_study.py` `9a474728`, `test_models_fold_procedure.py` `c25af0fd` (full ids in §8); the same as the
  initial review recorded.
- Item E: six files fetched with `curl -sSf` from `raw.githubusercontent.com/microsoft/LightGBM/v4.7.0/` into a new
  empty folder; every SHA-256 equal to the brief, so no finding.

## 3. How draft 03 was compared with version 6 and draft 02 (F.0)

- The build script `build_protocol_v7_draft_03.py` was read, not run. Its list `EDITS` was read by a separate process
  (`/usr/bin/python3 -I`, a script of the temporary folder): `ast.parse` of the script's text, `ast.literal_eval` of
  the value of the `EDITS` assignment; no import, `exec` or run of the script. The same for the draft 02 script.
- 40 pairs. Each old text counted in version 6 and in the text at its turn: every count 1. The 40 replacements applied
  to version 6 in memory gave a text equal to draft 03 byte for byte (SHA-256 `cecd7ca9…9c9025`); each new text occurs
  once in draft 03. As a control, the 36 pairs of draft 02 rebuilt draft 02 exactly. Nothing was written.
- Relation to draft 02 (A.4): 21 pairs identical; 14 with the same old text and a new text (edits 4, 7, 9, 11, 15, 16,
  28, 29, 30, 32, 33, 34, 35, 36); edit 24 (§26) with draft 02's old text extended to the end of its line ("Deviations
  of STEP 3.0 itself (P0-D1, P0-D2, P3-D1") for the re-wrap, and a new text; four new pairs: edit 37 (§17.2 check 3),
  38 (§25 UD-71), 39 (§21.5), 40 (§25 UD-58); the order of draft 02's pairs kept. This matches A.4 ("the 36 of draft
  02, 15 of them with a new text, and four new ones").
- `diff -u --label` with the labels of the three drafted diffs (exit 1 each, as stated before): the output was
  byte-equal to `protocol-phase-3-v7-draft-03-from-v6.diff`, `protocol-phase-3-v7-draft-03-from-draft-02.diff` and
  `execution-plan-phase-3-v7-rows-draft-03-from-draft-02.diff` (`cmp` exit 0 for all three). So draft 03 is version 6
  with exactly these 40 replacements, and no other line differs.
- Edit map: the 40 new texts fall in the document control, §6.2, §6.4, §9.6, §10.3, §10.5, §10.6, §10.7, §11, §14,
  §17.2, §17.3, §18.3, §19.5, §19.6, §19.12, §19.13, §21.5, §22, §23, §25, §26, §27.2 and §28. Each is named in
  OD-P3-131 and in a §28 row with basis OD-P3-131 (lines 1560 to 1576); "No other section changed" (line 1581) holds.
- Edit 4 (§6.2) has the same words as in draft 02, line breaks only (PV7-13). Prose lines (not table rows) over 120
  characters: version 6 41, draft 02 42, draft 03 40; every one of the 40 is a line of version 6.

## 4. The remedies (scope (1)) and what they depend on

### PV7-1 — RESOLVED

Line 828 now reads "checks 1 and 2 repeated exactly in every setting in which they ran but S-d", which matches
`pha6-record-draft-03.md` lines 360 to 368 (check two "—" for S-i only). The timing run makes the repeat the sentence
points to: the U re-run jobs of fold 0, five models (§19.4 line 999), in stage 1 with the U jobs (§19.5 line 1008),
each fold-job its own subprocess (§19.2 line 973), compared by hash and, when the hashes differ, by the largest absolute
difference judged under §17.5 (§17.6 line 854), a difference beyond S8 a stop (§19.13 line 1168). The overstatement of
PV7-1 is removed. The added sentence has two defects of its own: PV7-16.

### PV7-2 — RESOLVED

The tags of §10.5 (lines 553 to 558) and §10.6 (line 585) no longer say "read in STEP 3.2 Pha 5"; they name the C++
sources of the tag `v4.7.0`, read in the drafting of version 7 and by PV7, state that the Python files of the pinned
package are byte-equal to the tag (PV7 report §2 lines 55 to 56; §8 lines 372 to 374, equal to the item D values
checked here) and that the build of the compiled engine from those sources is not verified, and name P5-R2 run 3 row C
or row B (`pha5-record-draft-04.md` lines 205 and 208) and setting S-i (`pha6-record-draft-03.md` lines 368 and 387 to
389). §2 (line 47) is unchanged, as the Owner decided (A.1). The stated behaviour holds in the item E sources read here:
`src/io/config.cpp` lines 266 to 275 (`seed` draws `data_random_seed` and five other seeds) and 288
(`GetMembersFromString`, the explicit parameters read after); `config.h` lines 258 to 262 (alias `random_state`; "will
be overridden, if you set other seeds explicitly"), 309 to 312 (`min_data_in_leaf` "an approximation based on the
Hessian"), 694 to 704 (`subsample_for_bin` alias, default 200000; `data_random_seed`); `src/c_api.cpp` lines 986 to 993
(`Random rand(config.data_random_seed)`, `min(total_nrow, bin_construct_sample_cnt)` rows); `random.h` lines 70 to 78
(`K == N` takes every row, no draw); `feature_histogram.hpp` lines 844 and 873 to 880 (`cnt_factor = num_data /
sum_hessian`; the count `RoundInt(hess * cnt_factor)` compared with `min_data_in_leaf`). One attribution in the §10.5
tag is not supported by the checks it names: PV7-17.

### PV7-3 (b) — RESOLVED

The paragraph of §18.3 (lines 931 to 937) covers every comparison that uses a result held under DEC-060, of T, CW, OS
or US as well as of U, X, A, B or C, as the new configuration or as the reference (the columns "New" and "Reference" of
§14, lines 687 to 726), and ends "This adds to the rules above for T and for TB1 and relaxes none of them". §14 (lines
729 to 730) is unchanged from draft 02; §25 UD-69 (line 1372), §27.2 item 44 (line 1502) and the §28 row (line 1570)
are widened as A.1 decides. Against §18.2 to §18.5, all unchanged: §18.2 (lines 906 to 909) gives the covered results;
the rules for T (lines 918 to 920 and 925 to 927: a HELD T not used to recognise success, to finalise the selection or
as parameters; STEP 3.5 and 3.6 do not start), for TB1 (lines 927 to 928) and for a triggered result (§18.4 lines 943
to 945) stand; after the Owner's decision the comparison follows §18.5 (lines 950 to 953). The hold acts on the
comparisons of §14 only; the trial log and the sampler (line 913 to 914) are untouched. No rule is relaxed.

### PV7-4 — RESOLVED

§22 (lines 1328 to 1330): "The run manifest and the timing records enter committed STEP evidence only by their SHA-256
or in the forms of this section, with no absolute count (OD-P3-131)"; §25 UD-70 (line 1373) and §27.2 item 48 (line
1506) carry it. Against `runner.py` at `main`: the manifest holds every fold-job entry (`fold_jobs`, line 936) with
`startup_seconds`, `total_seconds`, `peak_memory_bytes_seen_by_parent` (lines 846 to 848), the child record with
`peak_memory_bytes` (line 641) and the stages, and the prediction hash with its `row_count` (line 329), the absolute
row count beside each hash of §19.9 step 8 (line 1067). The sentence keeps all of these out of committed evidence
except by SHA-256, which is the meeting point PV7-4 asked for. §21.1 (line 1206) is unchanged: PV7-19.

### PV7-5 — RESOLVED

§9.6 (lines 505 to 508) gives the P6-R result: S-a and S-b read "identical" in checks one and two and in check five
(`pha6-record-draft-03.md` lines 360 and 361). Check five changes `random_state` of the LR constructor
(`test_models_s8_study.py` line 48, `SEEDED_CONSTRUCTORS` includes `logistic_regression`; lines 254 to 261 and 303 to
308), and the LR step of LR + WOE is built by that constructor (`fold_procedure.py` line 173), so "check 5, which
changes the seed of the LR estimator" holds for both settings. "No source reading recorded" agrees with the PV7 report
(lines 155 to 157).

### PV7-6 (b) — RESOLVED

§25 UD-71 (line 1374): `[PROPOSED]`; not decided by version 7 (OD-P3-131); deadline "the STEP 3.3 contract, before the
first fit (the timing run)"; evidence "an `OD-P3-n` row, after the items O-1 to O-5 of OD32-31 are settled; the STEP
3.3 contract keeps the check before the first fit"; BLOCKED while open "any fit". §27.2 item 47 (line 1505) and
OD-P3-131 item (11) agree with A.1 (sheet draft 04 line 19). Against the STEP 3.2 contract at `main`: the STEP 3.2 part
of the check (lines 166 to 169, "before any fit (from STEP 3.3)"), M6 holding "the UD-71 check" (line 225), M6 PASS
(OD32-50, line 616), and O-1 to O-5 sent to the STEP 3.3 contract (OD32-31, line 597). The timing run is a fit (§19.3),
so every fit, the timing run included, stays BLOCKED while UD-71 is open. As decided, the row waits for all five of O-1
to O-5, two of which (O-1, the out-of-fold writer; O-4, the U scoring launcher) bear on the U scoring run; this is
stricter, not looser.

### PV7-7 — RESOLVED

§17.2 check 3 (line 804): "the main configuration stays at 8 threads, the forest's prediction at 1 (§10.3)", which
agrees with §10.3 (lines 532 to 534) and §19.6 (lines 1031 to 1032).

### PV7-8 — RESOLVED

§19.5 (lines 1022 to 1024) adds the report after stage 2 and the report of the U scoring run; §27.2 item 41 (line 1499)
and OD-P3-131 item (5) carry it. The class is recorded per fold-job (§6.2 line 203).

### PV7-9 — RESOLVED

§27.2 items 39 (line 1497) and 42 (line 1500): "Owner decision; wording proposed", as items 36, 38 and 41.

### PV7-10 — RESOLVED

§27.2 item 45 (line 1503): Kind "Owner decision", source "W-5 (a)"; the band-edge clause of §22 (lines 1324 to 1328)
stays under `[OWNER-DECIDED] (UD-70; OD-P3-131)`; OD-P3-131 item (10) marks it "(W-5 (a))"; the rows draft no longer
calls it a proposal (rows diff lines 49 to 50 removed). The label now covers a decision the Owner took (A.1).

### PV7-11 — RESOLVED

§26 (lines 1396 to 1404) uses the words of the contract rows ("none read a data file, ran a test outside an accepted
proof or changed a result, a copy, a proof or an output of STEP 3.2") and adds a sentence for the deviations after AG-4
up to the approval of version 7, naming ER-1, the stop of 2026-10-31 17:01 +07, AD-3, ER-3, AD-C3-1, RD-PV7-1 to
RD-PV7-3 and PV7-M1. Against the records: OD32-30 (contract line 596) covers Pha 0 to Pha 6, the deviations OD-P3-130
listed for version 6 included (P1-D1, P1-D2, P2-D1, P2-D2, TS-1, TS-2, TS-4, RD-1, ZS-1); OD32-37 (line 603), OD32-43
(line 609) and OD32-49 (line 615) cover 2026-10-28 to the end of Pha 9, the closure at AG-4 (OD32-50). The stop of
17:01 +07 (an `ls` with exit 1, sheet draft 02 lines 31 to 38), AD-3 (an empty file written and deleted, lines 40 to
45), ER-3 and AD-C3-1 (sheet draft 04 lines 26 to 36: nothing copied, committed or pushed), RD-PV7-1 to RD-PV7-3 (PV7
report lines 290 to 305) and PV7-M1 (sheet draft 04 line 23) read no data file and ran neither the PHASE 3 runner nor a
test. The ER-3 and AD-C3-1 entries follow A.4 (sheet draft 04 lines 80 to 81). Wording points: PV7-18.

### PV7-12 — RESOLVED

§21.5 (lines 1257 to 1259) and §25 UD-58 (line 1382) give "checked in STEP 3.2 ... (P5-R2: run 1 rows L, M and N, run 2
row B and run 3 row D, each as registered)", which `pha5-record-draft-04.md` line 207 records ("passed; every line
'yes'"). The UD-58 decision stays `[PENDING OWNER]` before the STEP 3.7 contract; UD-66 (line 1371) keeps its AG-4
wording, as the Owner decided (W-3). The rows point: PV7-21 (a).

### PV7-13 — RESOLVED

See §3: no prose line over 120 characters is new; the §6.2 and §26 lines are re-wrapped.

### PV7-14 — RESOLVED

OD-P3-131 (rows draft line 24) lists "the §27.2 introduction"; OD-P3-132 (line 25) has "—" in its UD column, as
OD-P3-122 (plan line 608) and OD-P3-130 (line 621).

### PV7-15 — RESOLVED, as decided (no protocol change)

No edit of draft 03 touches what PV7-15 notes: test row C, the other LightGBM seeds, or the manifest `seeds` (§21.4,
lines 1226 to 1227, unchanged; `runner.py` line 933 lists the estimator, inner-split and resampling seeds only). Its
destination is the code Pha of the STEP 3.3 contract (sheet draft 04 lines 21 and 77); the points there are not
settled by version 7 and stay to be carried into that contract.

### A3-1 — RESOLVED

§19.12 (lines 1161 to 1163): "The registered values of slot S1, n_m and W_m, are limits, not measurements, and are
written as values; the forms of §22 apply to measurements only (OD-P3-131)"; §27.2 item 49 (line 1507). It agrees with
§11 (lines 609 to 610: `timeout=W_m`, W_m the S1 window in seconds) and with §22 (lines 1324 to 1330), which bands
measured times and memory. A consequence of writing n_m with W_m: PV7-20.

## 5. New findings

### PV7-16 — NON-MATERIAL, not rule-4 (the Owner may mark it)

- Where: draft 03 lines 829 to 831 (§17.3, paragraph "Final tolerance"): "setting S-i (LightGBM, more fold-train rows
  than the bin construction sample) ran check 1 only, so a two-process repeat of LightGBM above the bin sample is first
  made by the U against U re-run of the timing run (§17.6)"; the §28 row (line 1561): "with setting S-i stated as
  having run check 1 only".
- Evidence (a): S-i ran checks 1 and 5, not 2, 3, 4a, 4b or 6: `pha6-record-draft-03.md` line 368 (check one
  "identical", check five "minus one, yes (fail)", the others "—"); `test_models_s8_study.py` lines 424 to 432
  (`("same_process", "seed")`). Draft 03 itself says, in §17.2 lines 816 to 818, that S-i differed in check 5. Read in
  the context of "checks 1 and 2" the clause means "of those, check 1 only", but as written it is false.
- Evidence (b): the conclusion presupposes that the LightGBM fits of the U job (the inner fit on the inner-fit part of
  F and the refit on F, §9.1 lines 402 to 409) have more rows than `bin_construct_sample_cnt`. No file of items B to E
  establishes that; the options draft states the opposite status (`protocol-v7-options-draft-01.md` lines 112 to 113:
  whether a real fit exceeds the bin sample "depends on row counts not examined here (no data read)"). If no real fit
  exceeds it, every row enters the bins with no draw (`random.h` lines 75 to 78; `c_api.cpp` lines 986 to 993), there
  is no such repeat, and nothing depends on the bin seed. Once committed, the sentence also reads as a statement about
  the size of a Development fold-train relative to the library's default sample.
- Classification: NON-MATERIAL: a statement of the registered basis of slot S8 not supported by the evidence; it
  changes no rule, tolerance or stop (§17.3 rule, §17.5, §17.6 and §19.13 unchanged). Not marked rule-4: the sentence
  rests on no data reading (the options draft says so), so it holds no measured information about the sizes that §22
  protects, and the remedy below removes the implied statement; the Owner may raise the classification or mark it
  (OD-P3-107 item (5)).
- Remedy: e.g. "setting S-i (LightGBM, more fold-train rows than the bin construction sample) ran checks 1 and 5, not
  check 2; if a real LightGBM fit has more rows than that sample, its first two-process repeat is the U against U
  re-run of the timing run (§17.6)"; the §28 row worded to match ("with the checks setting S-i ran stated").

### PV7-17 — OBSERVATION

Draft 03 lines 553 to 558 (§10.5 tag): the two statements after the colon follow "the behaviour shown by the STEP 3.2
Pha 5 library check (P5-R2 run 3 row C) and by setting S-i of the Pha 6 study". The second (the bins built from a
sample drawn with the seed when the rows exceed the sample) is shown by row C (`pha5-record-draft-04.md` line 208) and
S-i. The first (an explicit `data_random_seed` overrides the drawn one) is not: no STEP 3.2 check sets
`data_random_seed` (`test_models_library_checks.py` lines 631 to 641 set `random_state` and `bin_construct_sample_cnt`;
`test_models_s8_study.py` lines 254 to 261 set `random_state` only; a fixed-string search of the six item C code and
test files read here finds `data_random_seed` nowhere). It rests on the source reading (`config.cpp` lines 266 to 275
and 288; `config.h` line 262). Under §2 (line 47) behaviour is established only by tests; the first test of the
override is the STEP 3.3 code Pha test of V7-Q1 (a) (sheet draft 02 line 17), and a failure of check 5 is caught by the
stop of §17.2 (lines 813 to 815). Suggested: "...: an explicit `data_random_seed` overrides the one drawn from the seed
that `random_state` sets (source reading; first tested in the STEP 3.3 code Pha), and when a fit has more rows than
`bin_construct_sample_cnt` the bins are built from a sample of that many rows drawn with it (also shown by row C and
S-i)".

### PV7-18 — OBSERVATION

Draft 03 lines 1396 to 1404 (§26). (a) "as the rows OD32-30, OD32-37, OD32-43 and OD32-49 ... record them, none read a
data file, ran a test outside an accepted proof or changed a result, a copy, a proof or an output of STEP 3.2": OD32-30
(contract line 596) and OD32-37 (line 603) say "a result, a copy or a proof"; only OD32-43 (line 609) and OD32-49
(line 615) add "or an output of STEP 3.2". (b) The deviations of the reviewer of S32-p (RD-S32p-1 and two others) are
recorded in OD32-34 (line 600), to which OD32-37 refers ("The deviations of the reviewer of S32-p are in OD32-34"), "with
no effect on any finding", not in the wording of the four rows; as described there they read no data file and ran no
test. (c) For ER-1 (sheet V7 draft 01 A.2, not among the files of this re-check) the files of items B to E support "no
data file and no run of the PHASE 3 runner" (PV7 report line 210) but not "no test". (d) The sentence covers the
deviations "up to the approval of version 7", a period not over when the draft was written; its list is open ("among
them"), so the statement can be checked only at OD-P3-132. Suggested: (a) the four rows' words joined ("a result, a
copy or a proof, and, in OD32-43 and OD32-49, an output of STEP 3.2"), (b) OD32-34 named, (c) ER-1 checked against sheet
draft 01 A.2 by the drafting, (d) OD-P3-132 stating which records of deviations were checked against the clause up to
the approval, as OD-P3-130 did for version 6 (plan line 621).

### PV7-19 — OBSERVATION

Draft 03 lines 1327 to 1330 (§22): "with no absolute count" follows "the forms of this section", which include "rounds
as integers" (line 1327), themselves counts; the first sentence of §22 (lines 1321 to 1323) names the counts it
protects ("absolute Development row count, class count or WOE bin count"), and the manifest also holds counts of
another kind (rounds, estimator fit calls, the `unsupported_value_counts` of the child record, `runner.py` line 110).
§21.1 (line 1206, unchanged) still reads "the manifest and SHA-256 values in the STEP evidence (OD-P3-12)" with no
pointer to §22, the tension PV7-4 named; §22 now settles it. The wording is the Owner's (A.1 PV7-4). Suggested: "with
no absolute Development count", and "(§22)" after "the manifest" in §21.1.

### PV7-20 — OBSERVATION

Draft 03 lines 1153 to 1163 (§19.12, A3-1). n_m = min(20, ⌊(W_m − o_s,m) / (5 × t̂_f,m + o_t,m)⌋). When a published
n_m is below 20, it and the published W_m bound 5 × t̂_f,m + o_t,m between (W_m − o_s,m)/(n_m + 1) and
(W_m − o_s,m)/n_m: a band of the pilot-job time implied by values that §22 does not band (a reader without o_s,m and
o_t,m gets a wider one). §22 bands times because absolute times could support an indirect estimate of a row count (the
reason of V7-Q9, sheet draft 02 line 113; PV7 report lines 140 to 142). This relaxes no decided rule: A3-1 (a) and
V7-Q9 (a) are the Owner's, and W_m must be a value because it is the `timeout` argument (§11 line 609). Suggested: the
STEP 3.3 contract, when it fixes the band edges (W-5 (a)), takes the implied band into account, or OD-P3-132 records
that the S1 values are published as values with this consequence.

### PV7-21 — OBSERVATION

Rows draft 03. (a) OD-P3-131 (line 24): "this row supersedes the statuses of UD-17, UD-50 and UD-60 shown there" (plan
§15); plan §15 (`main`, line 409) also shows UD-58 with "importance APIs [UNVERIFIED]", which version 7 brings up to
date (§21.5, §25 UD-58; PV7-12) and which OD-P3-131 now lists in its UD column; the sentence omits it. (b) OD-P3-132
(line 25) names "PV7-1 to PV7-15 as the Owner decided them on 2026-10-31 (18:38 +07)" and their state after the
re-check, but not A3-1, which the Owner decided in the same message (sheet draft 04 line 22) and which OD-P3-131's
Source names ("PV7-1 to PV7-15, A3-1"). Suggested: "UD-17, UD-50, UD-58 (the importance APIs) and UD-60"; A3-1 named
in OD-P3-132.

## 6. Other new text (scope (2) and (3)) and the rows (F.10, F.11)

- OD-P3-131 (rows line 24): the eleven decisions (1) to (11) are V7-Q1 to V7-Q7 (sheet draft 02 lines 17 to 23), V7-Q8,
  V7-Q9 and AQ-1 (sheet draft 03 lines 27 to 30), with PV7-3 (b) in (9), W-5 (a), PV7-4 and A3-1 in (10), PV7-6 (b) in
  (11); the remedies PV7-1, PV7-2, PV7-5, PV7-7, PV7-9, PV7-12, PV7-13, PV7-11 and PV7-8 (in (5)) listed; the protocol
  SHA-256 `cecd7ca9…9c9025` equal to draft 03; the UD column adds UD-58 and UD-71; the Source names the sheets drafts
  02 to 04, the options draft and the PV7 report with their SHA-256 (equal to item B). Point PV7-21 (a).
- OD-P3-132 (line 25): the report path of V7-Q10 (a) (sheet draft 02 line 114), the PV7 report SHA-256 `648be56b…`, the
  verdict and the conditions met at the review as the PV7 report §6 states them, items 36 to 49, UD column "—". Point
  PV7-21 (b). The §17 row (line 31) is in the form of the rows of versions 4 to 6 (plan lines 628 to 630).
- §27.2 items 36 and 39 (sources "lightgbm 4.7.0, C++ sources of the tag"), item 38 (§17.2 added), items 47 to 49, the
  §27.2 introduction (line 1454, version 7: OD-P3-132) and the §28 paragraph and rows (lines 1519 to 1527, 1560 to
  1576) match the 40 replacements; the §28 row of line 1561 inherits PV7-16 (a).
- §25 UD-69 and UD-70 (lines 1372, 1373) restate §14, §18.3, §19.5, §19.12 and §22 without adding a rule.
- Nothing in the new texts relaxes a control on the data, on leakage or on stop conditions, or changes a gate result
  or a rule on a known result: the tolerance 1e-15 and its rule (§17.3), the STEP 3.2 results cited (S8 study, P5-R2,
  UD-63 failed checks with `1e-9` unchanged) and every BLOCKED clause read are unchanged or stricter (UD-71 "any fit";
  the §18.3 hold; §22 and §19.5 forms).

## 7. Process deviations of this re-check, and files created

- RD-PV7R1-1: the Owner's first message was the title "Recheck-PV7 R1 lần 2"; before the brief arrived the reviewer ran
  one command that printed the session memory note `project_credit09_advisor_handoff.md` and searched the output file
  of this session's start-up hook for "pv7" or "recheck" through `| head -50`, with no expected exit stated; the
  environment saved its output to a file of the session's `tool-results` folder, of which only the first lines (the
  memory note) were seen. It read no repository file, no draft and no data, and ran before the `wc -l` check that the
  brief puts first. The memory note held the advisory session's note on A3-1, which is in this re-check's scope in any
  case. No effect on a finding, as the reviewer reads it; the Owner decides.
- RD-PV7R1-2: several read commands were sent without their expected exit stated first (the `wc -l` of twelve drafts,
  five `python3 -I -c` prints of the session's copy of the contract, one `grep -F` on the Pha 5 record draft 04, one
  `sed -n` on the session's copy of `test_models_s8_study.py`); each ended with exit 0.
- RD-PV7R1-3: two `grep -F` commands held the pipe character inside their quoted patterns (the row labels of the PHASE 3
  plan and of the contract), and one `python3 -I -c` held it inside its Python code (a `split` and a printed
  separator), against the rules P7-R1 and P9-D3 (OD32-49) as the reviewer knows them from the session memory notes; each
  read only a copy in the session's temporary folder and ended with exit 0 as stated or expected. No effect.
- No command was blocked by a hook; no command ended with an exit status other than the one stated or, where none was
  stated, other than 0. No path of the never-read list of the brief was read, opened or searched; no data figure was
  seen or printed. Network access: only the six fetches of item E.
- Files created: this report, and only in the session's temporary folder
  `/private/tmp/claude-501/-Users-tranhien-CREDIT09-SCORING09-PROJECT09/f59cc0d8-067f-42f6-b142-e5bd90ea6e2b/scratchpad/`:
  `check_sha.py`, `check_edits.py`, `check_edit24.py`, `check_sections.py`, `check_rewrap.py` (the check scripts);
  `main/` (the eleven files of item C); `lgbm-v470/` (the six files of item E); `mine-d03-from-v6.diff`,
  `mine-d03-from-d02.diff`, `mine-rows-d03-from-d02.diff` (the rebuilt diffs); `g-contract.txt`, `g-sheets-dev.txt`,
  `g-pha6.txt`, `g-options-bin.txt`, `g-pha5.txt`, `g-runner.txt`, `g-sheet03.txt` (search outputs). The environment
  also saved the output of the command of RD-PV7R1-1 in the session's `tool-results` folder. Nothing in the repository
  or in `~/CREDIT09-local-drafts/` except this file.

## 8. SHA-256 of every file read under items A to E

Item A, `~/CREDIT09-local-drafts/step33-prep-r1/` (under re-check):

| File | SHA-256 |
|---|---|
| `protocol-phase-3-v7-draft-03.md` | `cecd7ca947291b47e46bfed4fa7ea0440ac8a425d777f15a5aa2167b549c9025` |
| `protocol-phase-3-v7-draft-03-from-v6.diff` (compared by `cmp`, labels read) | `6798e83c71efe86573ab8c775408230fe5fac6af3225f211f4050303262df9c2` |
| `protocol-phase-3-v7-draft-03-from-draft-02.diff` | `ce3e155a7f88e4db19a953d6a242865ee27832ed91038e1afd27ccd3fe227c9f` |
| `build_protocol_v7_draft_03.py` (read, not run) | `b65ac50c3e62bb445941a6b12bb34c37d58806977e77f96401053971d6b1379e` |
| `execution-plan-phase-3-v7-rows-draft-03.md` | `9e4c106d76968c0ee97245f77b6e84efd80a1b9b9d2098946a7a2c884180b995` |
| `execution-plan-phase-3-v7-rows-draft-03-from-draft-02.diff` | `cfe51b384857b342ee542938e2ae6ec220510c08031153456f48bf2fca7b6b28` |
| `decision-sheet-2026-10-29-v7-draft-04.md` | `89e6e88632afd155c382283fdec41533fc633648abd709bb9cabd62d792c8773` |

Item B (context):

| File | SHA-256 |
|---|---|
| `step33-prep-r1/pv7-review-report-draft-01.md` | `648be56baecf917da7b27f23e288ee6062c6a296be7cd80e2996791c1a3f42f6` |
| `step33-prep-r1/review-prompt-pv7-draft-02.md` (hashed, not opened) | `fa75850f1b9cc245b8b69bef26e829b61488b61d15b2140c4801f4a26e840d30` |
| `step33-prep-r1/protocol-phase-3-v7-draft-02.md` (by script and `diff`) | `991028d76c68f6ffadd58ee76ea4fd0089657396053a07a99d28e3feddc209a4` |
| `step33-prep-r1/execution-plan-phase-3-v7-rows-draft-02.md` (by `diff`) | `542748386cbb44d29c3f759dec76fd483bac647da061c8e75a6b91a89eee4eac` |
| `step33-prep-r1/build_protocol_v7_draft_02.py` (`EDITS` by `ast`, not run) | `82edc15fb6d1481daf9bc6a56c4ff2131df23d5dda04f529f26a999039738d4e` |
| `step33-prep-r1/decision-sheet-2026-10-29-v7-draft-02.md` | `be1a04af0e92512eb87931d5e62a30fd787ac899e61e55ced31a7a9e43b6b118` |
| `step33-prep-r1/decision-sheet-2026-10-29-v7-draft-03.md` (fixed-string search) | `22805a2fe932bfc89020413cb87bdead366cd3e847e71a7d159c263166eabdcc` |
| `step33-prep-r1/protocol-v7-options-draft-01.md` (search; lines 108 to 115, 180 to 189) | `59750357bd49ee9205e8c524c09ffd0debf05c8e5c3a4399d0649df71937bf75` |
| `step32-execution/pha6-record-draft-03.md` (lines 345 to 414 and a search) | `900764704010d3a97522dc18e0f13dbb2fdccdcd1b50edc1cba476df3bb217fc` |
| `step32-execution/pha5-record-draft-01.md` (hashed, not opened) | `e7da27b271fbcc54ccfff04c7fa55b681bd54f930aed0323b2bdfe6a64211088` |
| `step32-execution/pha5-record-draft-04.md` (fixed-string search) | `e31dc114ff1987586bcf043e61c6c55e512e3e741ad0ad8d12b50460111d1875` |
| `step32-execution/pha1-record-draft-05.md` (hashed, not opened) | `59ae63701f3389303f680cd3ff9d637facad367462e70df182e1737e71ac96ce` |

Item C (authoritative, `main` `0b6031e2aac50e7d5e2f2667c61fe93bfd22cd3f`, read with `git show main:<file>`):

| File | SHA-256 | Last commit on `main` |
|---|---|---|
| `plans/260925-roadmap-phase-0-10/protocol-phase-3.md` | `7ae0707f895f39dee4e4ec8e5c3b92bafac28c6c583750fa7875205f65490fb3` | `bb5e224a821527a06e4cabc801a765df925b5e36` |
| `plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md` | `6129aaa83342671766876ceb6ac93f5d0e2b8568fd41621b8bd0345efa77aade` | `83df21de59c3891ac5f0bc7feb1252be1aa2234f` |
| `plans/260925-roadmap-phase-0-10/execution-contract-step-3-2.md` | `e95a6b36e89a37a7ec115db7b4bf71476d78293408ff32353c610837b839d874` | `4763078ed04a25cf9b591a12f391168cc739452a` |
| `plans/reports/step-3-2-shared-review/s32b-initial-review-report.md` (hashed, not read) | `37be61c3b3747b2fd0941a12313ee6c2181ede3cc7bb6c0f6414787f99a7d864` | `ed288a1dc978848d1bde3dae26e10bf1a93cc57c` |
| `src/models/fold_procedure.py` | `c261711dbb9f41425d048edff4c4f7a2164ad85dd98405194ae78500472e8317` | `1dd8c139d1dac07c36a48c3d3a310d075c79399f` |
| `src/models/runner.py` | `f9b85ad26a683fdb9537bc092a8e7ade81deb7f27e6fdf347f657c2a9737954b` | `5c4db9df3e0c44b66063609ec0b637d2691ed652` |
| `src/models/pipeline_onehot.py` (searched only) | `a4baeeb7884ed7b963a4f98a4612d0e610c7b01d9de0d9174b984e2daa1b8ee2` | `1cc56c555b111a4a642c1573aaed8186042fcf2d` |
| `src/models/pipeline_common.py` (searched only) | `436eb40f9ec7fa6c8e8af449bdbcd825b586fd31a19d3e36d8152c5a2ab4f35f` | `1cc56c555b111a4a642c1573aaed8186042fcf2d` |
| `tests/test_models_library_checks.py` | `6b6a54a417f7fadb0ac5923f8801ca2fd380490ca22400cee48350b2a0bcf376` | `0127792df4a1a4e7d823637cb96e709fa3282409` |
| `tests/test_models_s8_study.py` | `9bf630188e605bc1a86f9c136b77fa7538b1eb671a6effe08c24eebcd03eb6f8` | `9a474728c7e44f3aa35bba76a9ef71da8215ffb3` |
| `tests/test_models_fold_procedure.py` (hashed, not read) | `c508f567c4ef4a15177fbe84c49784af736fe90e1f0ad332dbb9a26d4d64b55d` | `c25af0fd260e02e0cde97ffacb61fe2ae65bf5ac` |

Item D (pinned libraries, `/Users/tranhien/venvs/credit09-py312/lib/python3.12/site-packages/`; each hashed, none
read in this re-check):

| File | SHA-256 |
|---|---|
| `lightgbm/sklearn.py` | `ec64d905151f568c1e2cd288521d7c3abef65326bbe7d78a198d6631021746ed` |
| `lightgbm/basic.py` | `e93bc5035d695f5505d32e208e3cdc7c94673c422ff4ecaf6836f964498f82b7` |
| `lightgbm/engine.py` | `3dd49260542ce1e5808edb62f4347de208715d3e8901ed2f119cd0b5fecdda0a` |
| `optuna/study/_optimize.py` | `ad1b5b8e88f4f04a17924f0f01cf81035f27152d51053cf7cf13e8982b89adc2` |
| `optuna/study/study.py` | `d70e8bfde50dc5a69ef7db96c2dc3d138fcd38f347af54d065115b3d414bf260` |
| `optuna/samplers/_tpe/sampler.py` | `aa0ef08f6f745d34c6366a10ce8d826ed1f6d701550084cd0b063729e9d94388` |
| `sklearn/ensemble/_forest.py` | `92ae273c28a80b16485c2735b63df9fe8276b2d512e4f6ff48c11f0538c13134` |

Item E (LightGBM tag `v4.7.0`, fetched read only):

| File | SHA-256 |
|---|---|
| `include/LightGBM/config.h` (lines 256 to 264, 306 to 314, 692 to 705) | `9299aa58cb86cd48a05e0459bc22164502a7013a059b38210f24f34c2fc061bc` |
| `src/io/config.cpp` (lines 262 to 290) | `2335f222503bbaf9186fe1aa320c8043934beb929e38a48df1e89b50168a2b35` |
| `src/c_api.cpp` (lines 984 to 996) | `6e2bfc761c7e8cd7b809f5bd371400b7eb9df6b55aaf0d250a49bb173db1bfaa` |
| `include/LightGBM/utils/random.h` (lines 68 to 80) | `42a32ffe667983d6b1eab2c149ebdc0f17a77e09e56633db8f6fb6276f19c5a9` |
| `src/treelearner/feature_histogram.hpp` (lines 842 to 846, 871 to 882) | `f395420933aecf71793a2d0b253c908e00559504a1f66fb3e79e397816df64a6` |
| `docs/Parameters.rst` (hashed, not read) | `ce538fc1b96150f6a61b91c47cef0611aba1dd456d147320c3f61551cfb1eaec` |

## 9. Open questions for the Owner

1. PV7-16: remedied in a protocol draft 04, or recorded under OD-P3-107 item (7) with its destination?
2. PV7-17 to PV7-21: any to be taken into a draft 04 or into the rows (they stay recorded here in any case)?
3. RD-PV7R1-1 to RD-PV7R1-3: read as process deviations with no effect, or otherwise?
4. V7-Q11, the repository name of this report, is still open (sheet draft 04 B).
