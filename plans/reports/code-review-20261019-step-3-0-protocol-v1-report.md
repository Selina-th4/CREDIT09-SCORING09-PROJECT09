# STEP 3.0 Pha 4 — independent read-only review of protocol version 1

Date: 2026-10-19. Reviewer: a fresh session that did not write the protocol, the decision rows or the records reviewed
(contract §H, row OD-P3-91). Read-only: no source document changed, no code run, nothing under `data/`, the Holdout or
`.venv` touched, none of the four protected Owner files read, `plans/reports/` not listed, no transcript or shell history
scanned. Findings only; any correction needs a separate Owner decision and a new protocol version.

No Development figure appears in this report. The only DEC-060 values used are the rule fields already recorded in the
protocol and the Pha 3 stop report.

## 1. Sources used and SHA-256

Computed with `shasum -a 256` at the start; the six sources used most were re-hashed immediately before this report was
written and did not change.

| Source | Computed | Expected | Equal |
|---|---|---|---|
| `plans/260925-roadmap-phase-0-10/protocol-phase-3.md` (working file) | `f72eb4d8…d775d` | `f72eb4d8…d775d` | yes |
| `…/execution-plan-phase-3.md` (working file) | `af37bef7…75d6` | `af37bef7…75d6` | yes |
| `…/execution-contract-step-3-0.md` | `6e95b85b…dc67` | same | yes |
| `…/execution-plan-step-3-0.md` | `0e0fd4db…39b2dd` | same | yes |
| `pha3/ag4-record.md` | `d8238310…e4d1` | same | yes |
| `pha2-r3/methodology-note-ud12.md` | `335a5719…2260a` | same | yes |
| `pha2-r3/ud58-artifact-specification.md` | `a4bba41b…2acc` | same | yes |
| `pha3/pha3-stop-report.md` | `b20ffb33…7564a9` | same | yes |
| `pha3/pha3-stop-report-2-git-status.md` | `bfd5dd17…65caaf3756` | same | yes |
| `pha3/c5-incident-and-governance-report.md` | `75d7b542…4892` | same | yes |
| `review-c5-independent/review-c5-independent-report.md` | `cbec777f…5212` | same | yes |
| Desktop `quyet-dinh-da-chot.md` (checked before each reading session and again at the end) | `84b499b6…844e8` | same | yes |
| `rev19/execution-contract-step-3-0-draft.md` | `1e300293…e9cc` | plan-step §8 | yes (hashed, not read) |
| `rev19/execution-plan-step-3-0-draft.md` | `b99f0773…11f9` | plan-step §8 | yes (hashed, not read) |
| `rev19/brainstorm-step-3-0.md` ("step draft") | `37f351cf…cb34db` | plan-step §8 | yes (read) |
| `rev19/phase3-plan-draft.md` | `eb36a227…4225` | plan-step §8 | yes (hashed, not read) |
| `rev19/brainstorm-phase3-design.md` ("design draft") | `53ec9d40…5253` | plan-step §8 | yes (read) |
| `rev19/execution-contract-step-3-1-draft.md` | `1ec9efc0…06e9` | plan-step §8 | yes (hashed, not read) |
| `rev19/reference-quyet-dinh-da-chot.txt` | `48a7abc4…c3f0` | plan-step §8 | yes (hashed, not read) |

Every file whose hash was expected was equal; no check is BLOCKED for a hash difference.

## 2. Git commands (only the three permitted, exact paths)

| Command | Result |
|---|---|
| `git show 5837e7858062669133359dd9b5db04c257b7a137:plans/260925-roadmap-phase-0-10/protocol-phase-3.md \| shasum -a 256` | `f72eb4d88c91bc5956bebccb9b8c270c95b82db45bf52399c976daeb9ccd775d` — equals the AG-4 record (§2 of the record), the version register row (plan §17) and the working file |
| `git show 5837e7858062669133359dd9b5db04c257b7a137:plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md \| shasum -a 256` | `0d9b27eacf1212e928bc4f88a0cdf9db71a0cc1f6fcaa87001fabbc4af065712`; differs from the working file (`af37bef7…`), as the brief says: the §17 register row is written and not committed. What else differs cannot be shown with the permitted commands (see §4) |
| `git diff --quiet HEAD -- plans/260925-roadmap-phase-0-10/protocol-phase-3.md` | exit 0 (run twice): the working protocol equals HEAD |

## 3. Findings

MATERIAL = can affect leakage, a false PASS, a metric, reproducibility, data protection or a registered decision.
Line numbers are those of the files at the hashes above. "Step draft" and "design draft" carry no authority.

### 3.1 MATERIAL

| ID | Location | Evidence | Required action (minimum) |
|---|---|---|---|
| F-01 | Protocol §19.5 (l. 903–912), §19.10 item 5 (l. 993–999), §19.12 (l. 1007–1016), §19.14 (l. 1026–1034); step draft §4.1, l. 193 | Stage 2 (the 40 jobs on folds 1–4) runs "only on the Owner's explicit permission" (§19.5). Nothing says the budget proposal or the U scoring approval waits for stage 2; the step draft says "The budget proposal therefore waits for stage 2", a sentence the protocol does not carry. §19.10 item 5 records `hash_comparison` as only `EQUAL` or `BLOCKED` and compares the U scoring-run hashes "with the timing-run hashes". If stage 2 is not permitted, the timing run holds U hashes for fold 0 only; for folds 1–4 there is nothing to compare, and the text does not say whether that is BLOCKED or vacuously EQUAL. A launcher coded as "all hashes that exist are equal" would pass the gate of OD-P3-41 without the repeat-equality evidence for four folds, and the scorer would then score U. | New protocol version, bundled with the S1 amendment already required (§19.14 step 5): state that U scoring is not approved and the S1 budget is not locked until stage 2 is complete (or that a missing timing-run hash for any U scoring job makes `hash_comparison` BLOCKED, fail closed). Targeted re-check of §19.10 items 4–5 afterwards. Before the STEP 3.3 contract is locked. |
| F-02 | Protocol §18.1 (l. 784–807, esp. l. 787–791), §18.2; plan §5 STEP 3.3 Gates (l. 156), OD-P3-54 (l. 485), OD-P3-77 (l. 530); review-c5 report §7 items 2 and 4 | The protocol is silent on where the STEP 3.3 and later DEC-060 checks take the rule at run time. Three readings conflict: (a) use the value recorded in §18.1 (`>=`, 0.9); (b) re-read `evidence.json`, key `threshold`, "from its registered source" (plan l. 156, OD-P3-54), and the sentence "never replaced by 0.90 or any other value" (§18.1) can be read as forbidding (a); (c) OD-P3-77 keeps "the key is not read again" as remediation, and the C5 independent review records that every whole-key read exposes the Development field. Implemented as a whole-key read in the runner or scorer, each run would repeat the C5 exposure in code, logs or outputs. The protocol also does not say which fields of the key a program may load. | New protocol version: state that the check uses the rule fields recorded in §18.1 as read at Pha 3 (or, if the Owner wants a run-time read, exactly which rule fields may be read and that no other field of the key is loaded, printed, logged or stored), and reconcile the §18.1 sentence with OD-P3-77. Owner decision needed on (a) versus (b). Before the STEP 3.2 contract. |
| F-03 | Plan OD-P3-78 (l. 531); protocol §25 UD-68 (l. 1225), UD-67 (l. 1224); stop report 2 §4 | Evaluation of P3-D3 under T8, as OD-P3-78 asks of this review. Facts in my sources: one `git status --porcelain` with no pathspec at the repository root; output named only the four protected files; the report itself lists as not verified which directories git traversed (including `data/sealed/`), whether the hook ran another command, and whether an earlier command did the same. The seal log is outside my sources (OD-P3-89) and I may not scan transcripts or shell history. I therefore cannot exclude an effect on data protection, and I cannot confirm that no further git command ran outside the contract table; the records I may read list none. There is no evidence in them of a Holdout read. | Owner decision (OD-P3-78, UD-68). My classification, conservative because the effect cannot be bounded within my sources: MATERIAL, unresolved, not a finding of an effect. T8 stays BLOCKED while this classification stands. It can be lowered only by the Owner, on evidence from the Owner-authorised checks of OD-P3-89 (ignore rules, traversal scope, seal log), never on the seal count alone. T7 stays FAIL as recorded. |

### 3.2 NON-MATERIAL

| ID | Location | Evidence | Required action |
|---|---|---|---|
| N-01 | Protocol §7 notation (l. 284–288), §6.3 (l. 221–224) | Bin set: "one bin per element of V_j for a string predictor; plus a missing bin when F contains missing values of j". V_j already holds `__MISSING__` when F has missing values, so for a string predictor the second clause can be read as one more bin. m_j enters both smoothed distributions, so it changes every WOE of that predictor. No test W-T1…W-T12 pins m_j for a string predictor with missing values. | State that the missing bin of a string predictor is the `__MISSING__` element of V_j and is not counted twice; add the case to the W-T reference. In the next amendment. |
| N-02 | Protocol §6.2 (l. 208–219) against §6.4 row "entirely missing in F" (l. 232) | §6.2 says no treatment is assumed for the three UD-63 cases and the §6.4 row "is not changed". The row nevertheless states a treatment for case 3 (LR: kept, imputed with `keep_empty_features=True`; WOE: missing bin only). The all-ones indicator that `MissingIndicator` would emit for such a predictor, and whether it is classified binary, continuous or neither, are not stated. A reader can take the row as the treatment. | The UD-63 amendment states explicitly whether the §6.4 row settles case 3. Already required before the STEP 3.2 contract (OD-P3-97). |
| N-03 | Protocol §19.10 item 4.8–4.9 (l. 989–992), item 5 (l. 993–999), §19.14 (l. 1026–1034) | Item 4.9 writes the approval code into the run manifest; item 4.8 reports "consumed" when "an earlier U scoring-run manifest records the same approval code". When the scorer re-runs the check on the very run it scores, that run's own manifest holds the code, and "earlier" is not defined to exclude it. Read literally the scorer is BLOCKED (fail closed), so no false PASS, but an implementer will have to invent the rule. §19.14 also does not list the §17 register row between steps 6 and 7. | Define "earlier" as a different run; list the register-row step. In the S1 amendment. |
| N-04 | Protocol §9.4 table (l. 428–435) | The scope table covers the timing run (U, pilot, re-run), Optuna trials, "fixed configurations (T, CW, OS, US, X, A, B, C)" and the STEP 3.8 refit. A U job of the U scoring run that reaches N_max without a confirmed stop, or has an inconsistent stop record, has no stated scope or consequence. §19.13 covers only the timing run. | Add U scoring jobs to the table (configuration BLOCKED, run unscored, Owner decides). |
| N-05 | Protocol §17.6 row 2 (l. 769), §21.2 (l. 1061–1065), §21.4 (l. 1076–1082) | The T run is compared with "the best trial's OOF" with "both vectors available". The best trial is known only after the study; §21.2 describes OOF files "of the run" and the trial log holds per-fold AUC, not predictions. Nothing registers that each trial's five fold-job predictions are kept (or held in memory, or hashed) until the study ends. §17.5 gives no rule for the hash-only case here. | The STEP 3.4 contract (or an amendment) fixes what is kept per trial; the hash-only case is BLOCKED. Fail closed today, so only a completeness gap. |
| N-06 | Protocol §21.3 (l. 1067–1070), §19.1 (l. 859–864), §21.7 | "Fitted preprocessing and model" is persisted for runs other than the timing run. For boosters it is not said that only the F1 refit is persisted. The inner-fit object keeps the inner-split scores (§19.1 itself says so). Persisting it would breach OD-P3-27 and §9.2; F1-T8 would catch it. | State that only the refit model is persisted and the inner-fit object never. |
| N-07 | Protocol §16 item 2 (l. 691–692); §21.5 (l. 1102–1128) | Provenance differences: (i) methodology note §4 row (d) labels the need for repeated resampling `[UNVERIFIED: exact scheme in full text]`; the protocol states "which needs the repeated CV that OD-P3-67 excludes" with no label, although OD-P3-74 keeps `[UNVERIFIED]` for every claim not checked against a full text. (ii) UD-58 specification §2 constraint 4 ("never from validation rows") and §5 last row (coefficient ranks still computed if A1 is valid) are shortened or omitted in §21.5. | Restore the label in the next version; (ii) harmless while the UD-58 analysis is deferred (OD-P3-76), settle when it is registered. |
| N-08 | Protocol §14 (l. 609–665), §16 (l. 683–713); design draft §4 (l. 65); plan §14 risk row | The design draft's registered wording for tuning ("tuned CV, optimistic"; selection of the best trial on the same CV) and the plan risk "Tuned-CV optimism … descriptive wording" have no counterpart in the protocol. §14 reads TUNE comparisons (CMP-01 to CMP-05) as "improvement" with no caveat that T is selected on the same folds; the only "optimistic" in the protocol is the TB1 remark (l. 681). §5.2 says only that parameters tuned on D favour D. | Add the wording to §14 for TUNE, EXT and TAB comparisons. Descriptive reporting only; no model is selected on these readings. |
| N-09 | Protocol §18.2–§18.5 (l. 809–850), §14 (l. 664–665) | The effect of a flagged (held) result on the comparisons is stated for T, CW, OS and US (TB1, R-B) only. For a flagged U, X, A, B or C result it is not said whether CMP-01 to CMP-05 and CMP-15 to CMP-34 are reported, held or BLOCKED. | State the rule (held until the Owner's decision, still reported, or BLOCKED). |
| N-10 | Protocol §22 (l. 1166–1171), §6.5 (l. 243–250), §19.5–19.6 | §22 lists what may be published (AUCs, differences, ranks, shares…) and bans row, class and WOE bin counts. Peak memory, fold-job times and rounds are in neither list. §6.5 publishes the rows × columns × bytes method, so a published peak memory is a rough Development row count (imprecise because of library copies, but not stated as harmless). | Classify these quantities in §22 or in the STEP 3.3 contract before any gate report is committed. |
| N-11 | Protocol §4 (l. 71–82), §3 (l. 61–63) | Inputs are "the Development part of `data/processed/feature_table.parquet`", loaded "through `splits.load_development` only". The design draft says `load_development` reads only `artifacts/splits.json`. How the Development part of the feature table is obtained, and whether non-Development rows can enter a fold-job process, is not stated; OD-P3-89 and §3 delegate the Holdout check to each STEP contract. I could not look at the data. | The STEP 3.1/3.2 contracts must fix the read path and a runner test that the loaded identifier set equals the pinned Development set. Verify before any fit. |
| N-12 | Protocol §1 item 5 (l. 31–33) against §19.10 item 5 (l. 993–999), §19.14 | §1.5 forbids comparisons that combine results of different protocol versions unless the amendment row says how. §19.10 item 5 compares the U scoring run (the S1 version, v2 or later) with the timing run (version 1). | The S1 amendment row must state that comparison; add it to the checklist for that row. |
| N-13 | Protocol §16, §18.3, §25 UD-66, §27.2; AG-4 record §3 | Informational. (i) DEC-026 (Desktop copy, l. 502) asks for a confidence interval for AUC; PHASE 3 produces none by Owner decision (OD-P3-9, OD-P3-74), registered under UD-24. (ii) DEC-060 (l. 1168–1171) says the threshold is not a performance PASS/FAIL gate; the held state and the stop of STEP 3.5/3.6 (§18.3) make it delay work; OD-P3-79 states that full reconciliation is not claimed. (iii) The frozen protocol still shows items 1, 5, 6 and 8–13 of §27.2 and UD-66 as awaiting approval; the approvals are in OD-P3-97 and the AG-4 record, as C3 requires. Neither is a defect; none reverses an Owner decision. | None. A reader of the protocol alone must also read OD-P3-97. |

## 4. Checks BLOCKED and claims NOT VERIFIED

| Item | Reason |
|---|---|
| T2b at Pha 4 (repository `docs/quyet-dinh-da-chot.md` equal to the Desktop copy) | Owner-attested only (OD-P3-42); I may not touch the file. The Desktop copy hash matches; its results stand for the repository copy only when the Owner's T2b matches. |
| Seal status, unlock log, traversal scope of P3-D3 | Outside my sources (OD-P3-89). Stays NOT VERIFIED. |
| Content of the committed plan (`0d9b27ea…`) | Only its hash is available through the permitted commands. That OD-P3-77 to OD-P3-97 and the AG-2 rows are in commit 5837e78, and that the only uncommitted change is the §17 row, is NOT VERIFIED. |
| T5 step "commit id by `git log -1 --format=%H -- <protocol>`" | Command not permitted. Verified instead: the blob at 5837e78 hashes to the AG-4 value, the working file equals HEAD. That 5837e78 is the latest commit touching the path is NOT VERIFIED (a session-start snapshot lists it as the newest commit; that is not a command of this review). |
| Library behaviour marked `[EVIDENCE]` (§2, §6, §9, §11, §19.1) and the values 0.3 and 0.1 | The sources are not in my allowlist and I run nothing. I only compared the protocol text with the drafts. |
| The five low STEP 2.9 runner findings | Their text is not among my sources; only plan §11 items 3–4 that carry them forward were read. |
| DEC-060 key beyond the rule fields; file SHA `e447e87e…062c` | Forbidden to read or hash; the fields and the hash are compared only with the stop report. The report summarises "eight statements"; the other statements are NOT CHECKED. |
| Roadmap `plan.md` (DEC-003 consistency of X, UD-58, `scale_pos_weight`, `best_params.json`) | Forbidden; only the stop report's summary of lines 123–164 was read. |
| Original Owner texts of R-B revisions 3 and 4, DQ decisions B1–B10 | Not available; only the drafts' quotations. |
| Absence of any Development figure in repository documents | Checked by field name only (`baseline_observation`, `observed_value`, "diagnostic baseline", `supersedes`) in the protocol, plan, contract, plan-step and AG-4 record: no field-name hit except the verb "supersedes" in plan l. 380, 519, 526. A value written without its field name cannot be found this way. |
| No further git command outside the table (UD-68 condition) | Records I may read list none beyond P3-D3 and the C1 checks; transcripts and shell history are forbidden, so completeness is NOT VERIFIED. |
| Hand arithmetic of §16 | Done by hand with the t₄ closed form: P(t₄ > √5) = 0.0445, two-sided 0.089, 38 × = 1.69, 9 × = 0.40, 1 − 0.9555³⁸ = 0.82, 1 − 0.9555⁹ = 0.34, 9p = 0.40. Equal to the protocol. |
| Workload arithmetic (§19.4, plan §8) | Done by hand: 25+25+5 = 55; 35+35+7 = 77; 252+500 = 752 fold-jobs; 1 076–1 086 fit calls. Equal. |

## 5. Provenance of protocol §27.1 (OD-P3-91)

VERIFIED AGAINST SOURCE = the protocol text compared with the named source and found equal. A draft is not authority
and I did not check the libraries, the code or the data; "faithful to the draft" is all that is claimed for drafts.

| Protocol location | Source compared | Status | Notes |
|---|---|---|---|
| §2 pinned versions | step draft §2 | VERIFIED AGAINST SOURCE | the six versions equal; truth of the pins NOT CHECKED |
| §2, §6, §9, §11 `[EVIDENCE]` library readings | step draft §2, §5.10, §9.1 | VERIFIED AGAINST SOURCE (text only) | the readings themselves NOT CHECKED |
| §4 `splits.json`, loader | design draft §1 | VERIFIED AGAINST SOURCE (text only) | code (`src/`) NOT CHECKED; see N-11 |
| §5.1 sets A, B, C, D | Desktop DEC-027 (l. 516) | VERIFIED AGAINST SOURCE | set X and its rules come from rows OD-P3-16/64/81, checked against the plan |
| §5.2 U: K = all, C = 1.0 | step draft §5.9 | VERIFIED AGAINST SOURCE | rates 0.3 and 0.1 appear in step draft §4.1; values NOT VERIFIED |
| §6 normaliser, V_j, E-1, missing table, memory, fallback, D-T1…D-T12 | step draft §5.7 | VERIFIED AGAINST SOURCE | added in the protocol: LR numeric settings (OD-P3-86/93, `[PROTOCOL]`); float64 figure follows from the draft's "twice" |
| §7 WOE, W0, W-T1…W-T12 | step draft §5.2 | VERIFIED AGAINST SOURCE | formulas and tables identical; neutral-value identity re-derived by hand (pseudo-counts proportional to class rates give p_g = p_b); ambiguity N-01 |
| §8 CW, OS, US, order, checks | design draft §7; step draft §9, §9.2, §9.3 | VERIFIED AGAINST SOURCE | 1:4 mass check and size factors recomputed by hand |
| §9 inner split, F1, N_max, r, AUC-only table, K1…K7, L-b, scope table, F1-T1…T11, seeds | step draft §9, §9.1, §9.4 | VERIFIED AGAINST SOURCE | K4 parenthetical shortened; U scoring jobs absent from the scope table in both (N-04) |
| §10.1–10.5, 10.7 | step draft §5.1–5.6, §11 | VERIFIED AGAINST SOURCE | fixed-setting lists identical |
| §10.6 ranges and distributions | step draft §5.1–5.5; OD-P3-71 | VERIFIED AGAINST SOURCE | every range equal; distributions equal OD-P3-71; parameter names and call order are `[PROTOCOL]`, no source |
| §11 sampler, window rule | step draft §5.10, §4.1 | VERIFIED AGAINST SOURCE | `optimize` arguments, `IncompleteTrial`, `stop_at_n_m` and the statuses are additions (§27.2 item 6) |
| §12 pilot corner | step draft §5.9 | VERIFIED AGAINST SOURCE | numbers follow from the ranges |
| §13 pooled-OOF AUC not adopted | design draft §4 | VERIFIED AGAINST SOURCE | |
| §14 DEC-026 verbatim | Desktop DEC-026 (l. 502) | VERIFIED AGAINST SOURCE | equal apart from bold markup |
| §14 the 38 comparisons; counts 5 + 9 + 5 + 15 + 4 | step draft §6; design draft §5 | VERIFIED AGAINST SOURCE | |
| §15 R-B verbatim, TB1 | step draft §7 | VERIFIED AGAINST SOURCE | equal to the draft; the Owner's original wording NOT CHECKED |
| §16 options, multiplicity | methodology note §4–§6 | DIFFERS | note row (d): "needs repeated resampling `[UNVERIFIED]`"; protocol l. 691–692: states it without the label (N-07). Figures equal; recomputed |
| §17.1–§17.5 | step draft §4.2 | VERIFIED AGAINST SOURCE | |
| §18.1 DEC-060 fields, SHA | stop report §1–§2 | VERIFIED AGAINST SOURCE | fields and SHA equal; key content NOT CHECKED (forbidden) |
| §19.1–19.8, 19.11–19.13 | step draft §4.1 | VERIFIED AGAINST SOURCE, with differences | §19.13 adds "inconsistent stop record" and "stage 2 without permission" (plan §5); the draft sentence "budget proposal waits for stage 2" is not carried (F-01) |
| §21.5 A1, A2 | UD-58 specification §1–§5 | VERIFIED AGAINST SOURCE, with omissions | N-07 (ii) |
| Other decisions cited (OD-P3-1…97) | plan §16 | VERIFIED AGAINST SOURCE | each row cited in a section read; the registered later-row-supersedes cases (OD-P3-70 by 72, OD-P3-93 by 97, OD-P3-86/87 by 92–96) are followed |
| DEC-020, 023, 026, 027, 028, 029, 031, 042, 044, 045, 046, 054, 056, 060 | Desktop copy | VERIFIED AGAINST SOURCE | readings in §3, §5, §11, §14, §18 agree; DEC-045 carve-out for seed 43 rests on "a value derived from 42" |

## 6. Assessment of each review area

1. **Completeness and internal consistency.** Every section the plan lists for Pha 3 (and every item of T4) is present; counts (55/77/752, 38 comparisons, 12 (B, K) pairs) are consistent; the cross-references I followed resolve. Gaps are the NON-MATERIAL items above and F-01. No protocol text contradicts another except the ambiguities N-01, N-02, N-03 and N-12.
2. **Agreement with the DECs and rows OD-P3-1…97.** Agrees; no Owner decision is reversed. Where an Owner decision sits in tension with a DEC text (DEC-026 interval, DEC-060 "not a gate") the row records the Owner's choice and says reconciliation is not claimed (N-13). F-02 is the one place where two registered rows (OD-P3-54, OD-P3-77) are not reconciled in the protocol.
3. **Slot table §23, open items §25, BLOCKED conditions.** Consistent with plan §15, the step draft register and the AG-4 record. S1 to S8, UD-13 to UD-17, UD-47, UD-50, UD-58, UD-60 and UD-63 to UD-68 carry a deadline, allowed evidence and a BLOCKED condition. No slot is filled without an Owner decision.
4. **STEP 3.3 order for S1 (§19.10, §19.14).** The order of the plan is followed and the approval check fails closed on missing, ambiguous, revoked, stale, consumed and uncommitted states. Open: F-01 (stage 2 and hash comparison), N-03 (consumed run), N-12 (cross-version comparison). The check relies on both files being clean at HEAD: operationally strict, safe.
5. **Runner requirements (plan §11).** Items 1, 2, 3, 6 and 7 are relied on correctly (§3, §4, §19.6, §19.7, §19.10 item 4.2, §21.5). Item 5 (test safety checklist) matches the design-draft checklist item by item and is not repeated in the protocol, which is acceptable under plan §3 rule 5. Item 4 (structured records) is reflected in the stop records of §9.3. The five carried STEP 2.9 findings are NOT VERIFIED. Loader path: N-11.
6. **Pre-registration integrity.** Verified: the blob at 5837e78 hashes to the AG-4 value and to the register row; the working file equals HEAD; the register row's commit id, SHA and creating row (OD-P3-97) agree; the AG-4 record's SHA, line count and the unchanged contract and plan hashes agree; the protocol has no status line (C3). Not verified: the `git log` step and the uncommitted state of the plan (§4). Version-1 commit precedes any STEP 3.3 fit by construction (no run has happened that I can see). Condition C2 is met.
7. **UD-63.** Remains undecided in all places that state it (§6.2, §25, §27.2 item 2, OD-P3-93, OD-P3-97, AG-4 record §5): three cases (all 0, all 1, entirely missing), no treatment assumed, never decided from validation or Holdout rows, STEP 3.2 contract BLOCKED until each is decided and recorded by amendment and an `OD-P3-n` row. One tension: N-02 (§6.4 row for case 3).
8. **Experiment matrix, Development-only boundary, DEC-060, Holdout protections.** Matrix equals plan §7 and plan §8 arithmetic; no configuration dropped or added. Development-only: §3, §4, §9.4, §11 "Not done", §16; the Holdout-read mechanism is delegated to the STEP contracts (OD-P3-89), not defined in the protocol (N-11). DEC-060: an investigation trigger, not a selection criterion or gate (§18.1, §18.5); the held-trial state and the stop of STEP 3.5/3.6 follow OD-P3-90/96 and §18.3; run-time source F-02; coverage of comparisons N-09. No Holdout use anywhere in the text.
9. **Provenance (§27.1).** Table in §5: every row of §27.1 (20) compared, plus the cited OD rows and DECs; all transcriptions equal their named source except the differences listed (N-07, F-01); statements copied from drafts are marked "text only" where the truth of the underlying library or code reading is not checked.
10. **Implementation details §27.2.** The 13 statuses at AG-4 agree between OD-P3-97, the AG-4 record and §27.2 once the approvals are applied. Items 3, 4, 7 are Owner decisions; items 1, 5, 8–13 approved by name; item 2 conditional on UD-63; item 6 approved with a verification gate (UD-50). Open details I found in the approved text: N-03, N-05, N-06, N-12 (items 8, 9, 11, 12).

Closure evidence for the C5 event (OD-P3-77, UD-67), offered to the Owner and not a closure: (i) the field-name search above finds the key's content in none of the STEP 3.0 repository outputs; (ii) traceability: the protocol's choices trace to rows OD-P3-1…75 recorded before the exposure (AG-2 about 23:52 +07 on 18 Oct, AG-3 about 00:32 +07 on 19 Oct, exposure about 00:42 +07 on 19 Oct per the reports) or to Owner decisions after it (OD-P3-76…97, AG-4 approvals by item); the DEC-060 coverage and scope are Owner choices (OD-P3-79, OD-P3-80), and the Owner's choice is wider than the narrower wording proposed after the exposure, so no sign of bias toward fewer checks; (iii) the independent C5 review notes that independence of the implementer's later wording cannot be shown from files, which I cannot improve on. Residual: F-02 and F-03.

## 7. Verdict

**PASS WITH CONDITIONS.** Protocol version 1 is complete, internally coherent, consistent with the DECs and the decision record, and its integrity is verified: it is the committed blob with the registered SHA-256, equal to the AG-4 record, and it can serve as the registered protocol for STEP 3.1 and the planning of later STEPs.

Conditions:
1. F-01 and F-02 corrected in a new protocol version (they can ride on the amendments already required: the UD-63 cases, S2–S4 and S1), with the Owner's decision on F-02; F-02 before the STEP 3.2 contract, F-01 before the STEP 3.3 contract is locked. Targeted re-check afterwards (contract §H).
2. F-03 (P3-D3) classified by the Owner under OD-P3-78 and UD-68; Owner-authorised seal and traversal checks per OD-P3-89 if the Owner wants it lowered.
3. NON-MATERIAL items N-01 to N-12 recorded and settled in the same amendments or the relevant STEP contracts; N-11 verified before any fit.
4. T2b at Pha 4 and the T5 `git log` step stay with the Owner and the implementer as the contract defines.

MATERIAL findings open: **yes — F-01, F-02, F-03.** Contract check T8 is BLOCKED while they are open. T7 stays FAIL (OD-P3-78); C5 and P3-D3 stay OPEN; the seal status stays NOT VERIFIED.

Unresolved questions: (1) F-02, option (a) or (b); (2) F-03, the Owner's classification and which seal checks to authorise; (3) whether stage 2 of the timing run is mandatory before S1 is locked (F-01).

## Addendum — re-check of protocol version 2 (2026-10-19)

Reviewer: a fresh session that did not write protocol version 2, the rows OD-P3-98 and OD-P3-99 or the revision records (re-check prompt §0; row UD-72). Targeted re-check, read-only, findings only: no source document changed, no code, test, fit or run, nothing read, listed, hashed or searched under `data/`, the Holdout or `.venv`, the DEC-060 evidence file and its key not opened, hashed or searched, the repository copy of `docs/quyet-dinh-da-chot.md`, `plans/reports/`, the four protected Owner files, transcripts and shell history not touched. Git: only the four commands of the re-check prompt. No Development figure appears in this addendum.

Written here under the Owner's choice of Location A (re-check prompt, 2026-10-19 22:50 +07). The contract §F lists the creation of one review report and has no separate "modify" entry for it; the append rests on that Owner decision and on contract §H (a targeted re-check follows material findings). Before writing, the report hashed to `d06915354df08c3327fc37f5dbaebf17acc8ccc0fcc73ff36f2fcc99d842fb03` and had 156 lines; the 156 lines above are unchanged, and this addendum does not replace or restate their verdict (section 7). A file cannot carry its own hash: the SHA-256 of the whole file after this addendum is given in the session's closing message.

Any correction needs a separate Owner decision and a new protocol version. This addendum is not an approval of version 2 (UD-72).

### A1. Sources used and SHA-256

Computed with `shasum -a 256` before any use; the re-check prompt first.

| Source | Computed | Expected | Equal |
|---|---|---|---|
| `review-pha4-protocol-v2-recheck-prompt.txt` | `8a0813c8…23a5db` | same | yes |
| `plans/260925-roadmap-phase-0-10/protocol-phase-3.md`, version 2 (working file) | `da8b6ae3…e45572` | same | yes |
| `…/execution-plan-phase-3.md` (working file) | `bf463f43…515088` | same | yes |
| `…/execution-contract-step-3-0.md` | `6e95b85b…58dc67` | same | yes |
| `…/execution-plan-step-3-0.md` | `0e0fd4db…39b2dd` | same | yes |
| this report before the addendum | `d06915354df08c3327fc37f5dbaebf17acc8ccc0fcc73ff36f2fcc99d842fb03`, 156 lines | same | yes |
| `pha4/protocol-v2-revision-report.md` | `5eddecf8…d5c21d` | same | yes |
| `pha4/p3-d3-residual-risk-record.md` | `4f7b6ba3…f63f17` | same | yes |
| `pha4/protocol-v1-to-v2.diff` (an aid only) | `cb517a8e…2a1ca2` | same | yes |
| `pha3/ag4-record.md` | `d8238310…6ce4d1` | same | yes |
| `pha3/pha3-stop-report-2-git-status.md` | `bfd5dd17…af3756` | same | yes |
| Desktop `quyet-dinh-da-chot.md` | `84b499b6…b844e8` | same | yes (hashed first; then searched only for the codes `OD-P3-` and `UD-69` to `UD-72`: no hit) |
| `rev19/brainstorm-step-3-0.md` (step draft) | `37f351cf…cb34db` | plan-step §8 | yes (read) |
| `rev19/brainstorm-phase3-design.md` (design draft) | `53ec9d40…795253` | plan-step §8 | yes (read) |
| `rev19/execution-contract-step-3-0-draft.md`, `execution-plan-step-3-0-draft.md`, `phase3-plan-draft.md`, `execution-contract-step-3-1-draft.md` | `1e300293…bbe9cc`, `b99f0773…e511f9`, `eb36a227…214225`, `1ec9efc0…1d06e9` | plan-step §8 | yes (hashed, not read) |

Every file whose hash was expected was equal; no check is BLOCKED for a hash difference. Line numbers below are those of these files at these hashes ("v2" = protocol version 2; "plan" = the working plan).

### A2. Git results and changed sections

| Command (exact paths) | Result |
|---|---|
| `git show 5837e7858062669133359dd9b5db04c257b7a137:plans/260925-roadmap-phase-0-10/protocol-phase-3.md \| shasum -a 256` | `f72eb4d88c91bc5956bebccb9b8c270c95b82db45bf52399c976daeb9ccd775d`, equal to the expected value, to the AG-4 record §2 and to the plan §17 row |
| same, `\| diff -u -` against the working protocol | 20 hunks, +115 / −33 lines (107 non-blank additions), net +82; the committed file therefore has 1 285 lines, equal to the AG-4 record §2; version 2 has 1 367. After its two header lines the diff equals the aid diff `protocol-v1-to-v2.diff` |
| `git show 5837e78…:plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md \| shasum -a 256` | `0d9b27eacf1212e928bc4f88a0cdf9db71a0cc1f6fcaa87001fabbc4af065712`, equal to the expected value |
| same, `\| diff -u -` against the working plan | one hunk: the new §16.6 (heading, introduction, rows OD-P3-98 and OD-P3-99) and the §17 version-register row; nothing else |

Changed sections of version 2 against protocol §28: document control (l.8–11); §6.3 (l.224–226); §7 (l.286–291, 317, 333, 335); §9.4 (l.439, 442); §14 (l.674–677); §16 item 2 (l.702–705); §18.1 (l.797–804, 823–829); §19.5 (l.932–935); §19.10 (l.987–1041); §19.12 (l.1057–1059); §19.14 (l.1070–1074); §21.3 (l.1114–1116); §21.7 (l.1209); §25 (UD-69 to UD-72, l.1258–1261); §27.1 (l.1315–1317); §27.2 (items 14 to 20, l.1339–1345); §28 itself. Every one is in a §28 row; I found no difference outside them. Unchanged, as §28 states: §6.2 and the UD-63 row (l.209–220, 1254), the §6.4 row of l.234, §17.6, §21.2, §21.4, §21.5, §27.2 items 1 to 13, the UD-66 row. Plan: OD-P3-97 (l.550) is unchanged.

### A3. Per-finding table

| Finding | Version-1 location | Version-2 location | Status | Evidence |
|---|---|---|---|---|
| F-01 | report l.57; v1 §19.5, §19.10 items 4–5, §19.12, §19.14 | v2 l.932–935, 991–993, 1018–1019, 1026–1035, 1057–1059, 1070–1078 | RESOLVED; residual NON-MATERIAL R-01, R-06, R-07 | Stage 2 is required: the budget proposal, the S1 amendment and the U scoring approval "are made only after all 40 stage-2 fold-jobs have completed"; if stage 2 is not permitted, stops or is incomplete, S1 stays open, no approval is granted and the run does not start (l.932–935; item 1 l.991–993; §19.12 l.1057–1059; order l.1070–1074). Nothing infers that stage 2 ran: item 4.8 (l.1018–1019) is BLOCKED when stage 2 is not complete or the timing record lacks the prediction hash, row count or key hash of any of the 25 U jobs, and the item 4 header (l.1005–1006) makes any undecidable step BLOCKED. Item 5 (l.1026–1031): `EQUAL` only when all 25 pairs exist and are equal, otherwise `BLOCKED` with a reason per job (`missing-timing-hash`, `missing-scoring-hash`, a BLOCKED U scoring job, `row-identity-mismatch`, `hash-differs`); a subset never yields `EQUAL`. The vacuous-EQUAL path of version 1 is closed |
| F-02 | report l.58; v1 §18.1 (l.784–807) | v2 l.797–804, 823–829 | RESOLVED; residual NON-MATERIAL R-02 | §18.1 is now "Source, retrieval and run-time use". Retrieval and registration are stated as done once at Pha 3 (l.799–804). Run-time paragraph (l.823–829): every DEC-060 check of PHASE 3 applies the registered rule, the mean ROC-AUC over the five Development folds, `>=`, 0.90 (fields l.806–816, unchanged); no runner, scorer, test or implementer step opens, parses, reads or searches the file or its key; where a contract requires the source to be shown unchanged, only a SHA-256 of the bytes is compared, without parsing, printing or searching; a mismatch is BLOCKED and the rule is never re-read. A text search of version 2 finds the evidence path only at l.800 (registration) and l.825 (the prohibition); no step reads the file |
| F-03 | report l.59; plan OD-P3-78 | plan OD-P3-99 (l.562); `p3-d3-residual-risk-record.md`; v2 §25 UD-68 (l.1275, unchanged) | NOT RESOLVED — open for the Owner at AG-5, and recorded honestly | OD-P3-99 keeps P3-D3 MATERIAL; "not closed, not lowered to NON-MATERIAL and not declared without effect; T7 stays FAIL; C5 and P3-D3 stay OPEN; T8 stays BLOCKED". The seal-check values (`unlock_count = 0`, `events = 0`, clean diff) are stated with their limit: they do not show whether the earlier command traversed `data/sealed/` (consistent with OD-P3-89). The record opens with "Not a closure", lists what is not known "and not knowable now" (§3), and offers options only (§5, one of them "Keep P3-D3 open"). Checked against stop report 2 §1: one `git status --porcelain` without a pathspec, output only the four `??` lines naming the protected files, no `data/` name. Not checked by me: the seal values and the `.gitignore` lines (Owner-reported). I do not decide F-03 |
| N-01 | report l.65 | v2 l.224–226, 286–291, 333, 335 | RESOLVED | The missing bin of a string predictor is the element `__MISSING__` of V_j, "counted once (m_j equals the number of elements of V_j)"; §6.3 agrees with the V_j definition (l.168–169); test W-T13 added and marked [PROTOCOL; UD-72] |
| N-03 | report l.67 | v2 l.1020–1023, 1070–1074 | RESOLVED | "earlier" is defined as a run with a different `run_id`, and "the run under check is never an earlier run"; the §17 register-row step is listed in the order (6). Items 4.8 and 4.9 became 4.9 and 4.10; none of the four repository documents cites the old numbers |
| N-04 | report l.68 | v2 l.439 | RESOLVED | A U scoring job is in the N_max scope table: the job and the run's hash comparison are BLOCKED, the run is not scored, the Owner decides |
| N-06 | report l.70 | v2 l.1114–1116, 1209 | RESOLVED | Only the booster refit model is persisted; the inner-fit object is "never persisted, written or logged"; §21.7 lists it |
| N-07 (i) | report l.71 | v2 l.702–705 | PARTIALLY RESOLVED | The label is restored, but it cites UD-12 (closed by OD-P3-74) and adds wording; see R-04 |
| N-08 | report l.72 | v2 l.674–677 | RESOLVED | TUNE comparisons read T optimistically; EXT and TAB reuse parameters selected on D; every reading is "a tuned-CV reading, optimistic, and descriptive". Label issue: R-05 |
| N-12 | report l.76 | v2 l.1036–1040, 1072–1073 | RESOLVED; residual R-07 | The S1 amendment row must state the cross-version comparison and list the sections changed since the timing run; otherwise BLOCKED |
| N-09, N-10 | report l.73–74 | v2 UD-69, UD-70 (l.1258–1259); plan OD-P3-98 | RECORDED AS PENDING, not approved | Both `[PENDING OWNER]` with deadlines and BLOCKED conditions; OD-P3-98 says they are "recorded as pending Owner decisions" |
| N-11 | report l.75 | v2 UD-71 (l.1260); plan OD-P3-98 | RECORDED AS PROPOSED, not approved; authorizes no fit | `[PROPOSED]`; "no fit is authorized by this item"; deadline the STEP 3.2 contract, "verified before any fit" |
| N-02, N-05, N-07 (ii), N-13 | report l.66, 69, 71, 77 | unchanged | UNCHANGED, as §28 (l.1366–1367) states | No hunk touches §6.2, the §6.4 row, §17.6, §21.2, §21.4, §21.5 or the §27.2/UD-66 text behind N-13 |

Regression checks (prompt §1, items 4 and 5):

| Check | Result |
|---|---|
| Scope of the changes | as A2: all differences listed in §28; plan differs only in §16.6 and the §17 row |
| UD-63, three cases | §6.2 (l.209–220) and §25 (l.1254) unchanged: all 0, all 1, no non-missing value; no treatment assumed or decided; STEP 3.2 contract BLOCKED; OD-P3-98 repeats it. Version 2 decides nothing from validation or Holdout rows |
| No status line | no status-line form in the file; the document control row "Approval and commit" says the approval and commit are not recorded in the file |
| Open labels and codes | each open label carries a UD code except the case of R-04; UD-69 to UD-72 are each defined once (§25); OD-P3-98 and OD-P3-99 once (plan l.561–562); every OD code cited in version 2 has exactly one row in the plan; UD-12, UD-48, UD-57 and UD-59 are cited and defined in the plan only, as in version 1 |
| No approval or closure stated | OD-P3-98: "Version 2 is not approved by this row … version 1 stays the version in force"; items 16 and 19 read "APPROVED (OD-P3-98); wording pending approval of version 2 (UD-72)", the Owner decisions approved and the wording not; no text says T8 passed, AG-5 is granted, or C5 or P3-D3 is closed |
| AG-4 and version 1 | OD-P3-97 unchanged; register row 1 (plan l.568): commit `5837e78…`, SHA-256 `f72eb4d8…`, created by OD-P3-97; the blob hash and the line count were re-derived above and equal the AG-4 record |
| Contradictions with unchanged text | none that reverses a decision; three divergences with unchanged plan or protocol text: R-01, R-02, R-03 |
| Hygiene (T9) | a search of the protocol and the plan finds no control or format character and no tool or AI trace |

### A4. New findings introduced by version 2

MATERIAL = can affect leakage, a false PASS, a metric, reproducibility, data protection or a registered decision. **No new MATERIAL finding.** Eight NON-MATERIAL findings:

| ID | Severity | Location | Evidence | Minimum correction |
|---|---|---|---|---|
| R-01 | NON-MATERIAL | v2 l.1030–1035 against l.439, 983 | Item 5 lists reasons `missing-scoring-hash`, a BLOCKED U scoring job and `row-identity-mismatch` beside `hash-differs`, but lets a `RUN: <run_id>` approval score "a run … after the BLOCKED comparison" without saying which reason it may override. §9.4 (l.439) says a run with a BLOCKED U scoring job "is not scored", and §19.9 step 9 and OD-P3-96 say a row-identity mismatch is never read as a prediction difference. A scorer coded from item 5 alone could score an incomplete or non-identical prediction set once a token names the run. An explicit Owner row after the Owner reviewed the per-job reasons is still required, so there is no automatic false PASS; reclassify as MATERIAL if the Owner reads the token as valid for every reason | State that a `RUN: <run_id>` approval can override only `hash-differs`, never a missing hash, a row-identity mismatch or a BLOCKED job |
| R-02 | NON-MATERIAL | plan l.156 (STEP 3.3 Gates, unchanged) against v2 l.823–829 | The gate still reads "the DEC-060 check run from its registered source (OD-P3-54)", the wording that made F-02 ambiguous. OD-P3-98 (plan l.561) does not say it governs that phrase, and C3 allows no edit of the plan other than rows. The protocol is unambiguous; the plan phrase can still be read as a run-time read | A row (or a note in the next version) stating that "registered source" in plan §5 STEP 3.3 and OD-P3-54 means the §18.1 registration, with no run-time read |
| R-03 | NON-MATERIAL | v2 l.317, 333 against plan l.145, 446, 467 | The plan's STEP 3.2 outputs and rows OD-P3-20 and OD-P3-36 register "W-T1 to W-T12"; version 2 adds W-T13 as [PROTOCOL; UD-72]. Stricter, no decision reversed, but the two lists differ | State in the approval row that W-T13 extends the plan's list; the STEP 3.2 contract follows the protocol list |
| R-04 | NON-MATERIAL | v2 l.702–705, l.45, l.50 | The restored label `[UNVERIFIED: … Nadeau and Bengio (2003), which was not read; UD-12]` cites UD-12, which OD-P3-74 (plan l.527) "closed" and §25 does not list; §2 (l.50) requires an open [UNVERIFIED] item to carry a UD code listed in §25. The wording also adds an attribution the label quoted by this review's §3 (report l.71, "[UNVERIFIED: exact scheme in full text]") does not have; the methodology note is outside my sources | Use the note's label verbatim, or open a UD code listed in §25 and cite it |
| R-05 | NON-MATERIAL | v2 l.674–677; §28 l.1361; §27.2 | The new §14 paragraph is labelled [OWNER-DECIDED] (§2, l.45: "set by the `OD-P3-n` row cited"), but it cites the plan risk row (l.362) and the design draft, not an OD row; OD-P3-98 only says N-08 was "corrected". Neither this edit nor the §16 label edit has a §27.2 item (items 14–20 cover other changes) | Label it [PROTOCOL; UD-72] and add §27.2 rows for N-08 and N-07 (i), or cite an OD row that sets the wording |
| R-06 | NON-MATERIAL | v2 l.1018–1019 | The first clause of item 4.8, "stage 2 is not complete", names no record or field; only the 25 U-job values are tied to the timing record, and the 20 stage-2 pilot jobs have no stated evidence. It fails closed through the item 4 header, so there is no false PASS, but the implementer must invent the test | Name the evidence (for example 40 stage-2 timing records, each complete) in the STEP 3.3 contract or the next amendment |
| R-07 | NON-MATERIAL | v2 l.1036–1040 | The list of what "enters a U job" names §6 but not §7 (WOE mapping, α) or §9 (N_max, patience, stop confirmation); §6.3 reaches the WOE branch only by reference. A literal reading could treat a change confined to those sections as not affecting U. A changed prediction would still show as `hash-differs` and be BLOCKED, so no false PASS | Add §7 and §9 to the list |
| R-08 | NON-MATERIAL | v2 l.9 against l.11; plan l.561–562 against l.520, 539–544 | (a) The "Written" row records the commit id of version 1 while "Approval and commit" says commits are not recorded in this file (C3); the register already holds it, so it is a second value to keep in sync. (b) New rows use "QĐ-A" to "QĐ-D" (non-ASCII) where existing rows use "QD1" to "QD7"; QĐ-C appears only in the source cell of OD-P3-99. Consistency only (T9) | Optional in the next version: drop the commit id from "Written"; use one code style |

Noticed outside the changed text, not findings:
1. §1 item 3 (v2 l.27–28): while the working protocol is version 2 and the register's latest row is version 1, any STEP preflight is BLOCKED by design until version 2 is committed or the file restored.
2. Plan §16.6 (l.554–557) cites the SHA-256 of this report as it was before this addendum. After the append that value is the hash of its first 156 lines; whether the row should cite both is the Owner's decision (plan edits need one).
3. Plan §16.6 has a heading and an introduction in addition to rows (precedent for the heading: §16.5, l.515); C3 limits later plan edits to decision-record and register rows. The Owner may confirm that this subsection prose is inside the decision record.
4. The revision report §4 names a deviation "P4-D1" (the hygiene test before commit 5837e78 NOT VERIFIED) that appears in neither the protocol nor the plan; it is open according to that report only.

### A5. Provenance (§27.1 new rows and §27.2 items 14 to 20)

VERIFIED AGAINST SOURCE = the text compared with the named source and found equal; a draft has no authority and nothing about libraries, code or data was checked.

| Version-2 location | Source compared | Status | Notes |
|---|---|---|---|
| §14 optimism paragraph (l.674–677) | design draft §4 (draft l.65); plan §14 (plan l.362) | VERIFIED AGAINST SOURCE | the draft's wording "tuned CV, optimistic" and the plan risk row "Tuned-CV optimism … descriptive wording" are quoted correctly; the two readings (TUNE reads T optimistically; EXT and TAB favour D) are the protocol's own [DERIVED] from §5.2; the draft's "not like-for-like" and Holdout points are not carried. Label: R-05 |
| §16 item 2 label (l.702–705) | AG-3 methodology note §4 | NOT CHECKED against the note; against this review's quote of it: DIFFERS | quote both: report l.71 `[UNVERIFIED: exact scheme in full text]`; protocol l.704 `[UNVERIFIED: the exact scheme is in the full text of Nadeau and Bengio (2003), which was not read; UD-12]` (R-04) |
| §19.5 and §19.12 (l.932, 1058) | step draft §4.1 | VERIFIED AGAINST SOURCE | draft l.193 "The budget proposal therefore waits for stage 2." is quoted with a lower-case initial and no final period; "pilot-job maximum over the five folds" matches draft l.192 ("the pessimistic maximum over five folds used by the budget formula") and l.255. Extending the rule to the S1 amendment and the U scoring approval is not in the draft; it is Owner decision QĐ-A in OD-P3-98, as item 16 states |
| Item 14 | review N-01 (report l.65); OD-P3-20 (plan l.446) | VERIFIED AGAINST SOURCE | OD-P3-20 is the WOE decision and lists W-T1 to W-T12 (R-03) |
| Item 15 | review N-04 (l.68); OD-P3-26 (plan l.452) | VERIFIED AGAINST SOURCE | |
| Item 16 | QĐ-A in OD-P3-98 (plan l.561); step draft §4.1 | VERIFIED AGAINST SOURCE | row and protocol equal in substance |
| Item 17 | review F-01 (l.57), N-03 (l.67) | VERIFIED AGAINST SOURCE | |
| Item 18 | review N-12 (l.76); OD-P3-86 principle (5) (plan l.539) | VERIFIED AGAINST SOURCE | "never mixed silently" |
| Item 19 | QĐ-B in OD-P3-98 | VERIFIED AGAINST SOURCE | |
| Item 20 | review N-06 (l.70); OD-P3-27 (plan l.453) | VERIFIED AGAINST SOURCE | OD-P3-27: the inner-validation signal is never recorded or reported |

### A6. Checks BLOCKED and claims NOT VERIFIED

| Item | Reason |
|---|---|
| Methodology note, UD-12 (N-07 (i), R-04) | outside the allowed sources; compared only with this report's quote of it |
| Seal-check values in OD-P3-99; the `.gitignore` lines in the residual-risk record §2 | Owner-reported; the unlock log and `.gitignore` are outside my sources. Seal status and the traversal scope of P3-D3 stay NOT VERIFIED (OD-P3-89) |
| The record's statement that no decision or run used anything from the command | stated in the record as [DERIVED] from the decision record's silence; silence is not proof of non-use; I cannot check it |
| T2a (`git diff --quiet HEAD -- docs/00-pham-vi-du-an.md`, revision report §5) and T2b at Pha 4 (the Owner "showed the matching hash but has not declared it", revision report §4) | the command is not among mine; T2b is the Owner's declaration |
| T5: the `git log -1 --format=%H` step for version 1, and that the register row was written after it | command not permitted; only the blob hash and the register values were checked |
| Revision report: "206 files" searched for free codes; the list of commands run | the files searched are not named, so I cannot confirm that none was a protected or must-not-read path; completeness of the command list cannot be checked without transcripts |
| Revision report: hashes of `plan-od98-99.diff`, `plan-since-commit.diff`, `protocol-v2-full.diff` | not among my sources; its claim of one plan hunk is confirmed by my own diff; its "+107 / −33" counts non-blank lines (actual +115 / −33), which is immaterial |
| Revision report: no control or format character and no tool trace | VERIFIED by my search of the protocol and the plan |
| Library behaviour, DEC texts, the DEC-060 key content, data, Holdout | not in scope or forbidden; nothing was run |

### A7. Verdict on version 2

**PASS WITH CONDITIONS.**

- F-01 is resolved and F-02 is resolved; no new MATERIAL finding is open. N-01, N-03, N-04, N-06, N-08 and N-12 are resolved; N-07 (i) is partially resolved (R-04).
- N-09, N-10 and N-11 are recorded as pending or proposed (UD-69 to UD-71), not approved; N-11 authorizes no fit. N-02, N-05, N-07 (ii) and N-13 are unchanged. The three UD-63 cases stay open and the STEP 3.2 contract BLOCKED. AG-4 and version 1 stand as recorded in OD-P3-97.
- F-03 (P3-D3) stays open for the Owner's decision at AG-5 (OD-P3-99, UD-68). C5 stays OPEN (UD-67), T7 stays FAIL.
- Contract T8: not PASS. It stays BLOCKED while P3-D3 is an open material finding; F-01 and F-02 no longer block it on this re-check.
- This verdict is not an approval of version 2; the approval is the Owner's (UD-72).

Conditions:
1. The Owner decides what to do with R-01 to R-08: settle them in a new version with its row, or record their acceptance. R-01 and R-04 touch the fail-closed text and the label rule and are the two to settle before an approval row.
2. The approval row for version 2 (or any later version) carries the SHA-256 of the file (UD-72); version 2 is then committed by the Owner, T5 is run for the version in force (C2) and its register row is written.
3. Still open before AG-5: C5 and P3-D3 closure conditions (UD-67, UD-68); T7 FAIL; T8 BLOCKED; UD-63 (three cases); UD-69, UD-70, UD-71; UD-72; T2b at Pha 4 (the Owner's declaration); T2a; T5; the deviation P4-D1 of the revision report; the closure record.

Unresolved questions: (1) Does the Owner read the `RUN: <run_id>` token as valid for every reason of a BLOCKED comparison (R-01)? (2) Should plan §16.6 cite the hash of this report's first 156 lines, of the whole file, or both? (3) Settle R-01 to R-08 in a new version before the approval row, or approve version 2 with them recorded?

## Addendum 2 — re-check of protocol version 3 (2026-10-19)

Reviewer: a fresh session. It did not write protocol version 3, the rows OD-P3-100 and OD-P3-101, the revision records or the first re-check addendum (A1 to A7 above); it started with no memory of the sessions that wrote them and read that addendum as an input (re-check prompt §0; row UD-72). Targeted re-check of the changes from version 2, read-only, findings only: no source document changed; no code, test, fit or run; nothing read, listed, hashed or searched under `data/`, the Holdout or `.venv`; the DEC-060 evidence file and its key, the unlock log, the repository copy of `docs/quyet-dinh-da-chot.md`, `docs/16-phase-2-handoff.md`, evidence 16, the roadmap `plan.md`, the four protected Owner files, transcripts and shell history not touched; `plans/reports/` not listed. Git: only the two commands of the re-check prompt. No Development figure appears in this addendum; a search of the protocol and the plan by the field names `baseline_observation`, `observed_value` and "diagnostic baseline" has no hit.

Written here under the Owner's choice of Location A for the re-checks. Before writing, the report hashed to `d6a713e18292f915b4a9f545e3031f908127d183325360c9b4380f9cabdf063a` with 299 lines, and its first 156 lines to `d06915354df08c3327fc37f5dbaebf17acc8ccc0fcc73ff36f2fcc99d842fb03`; the 299 lines above are unchanged, and this addendum does not replace or restate the verdicts of section 7 and A7. A file cannot carry its own hash: the SHA-256 of the whole file after this addendum is given in the session's closing message.

Procedure deviations of this session, reported and not used: a line count (`wc -l`) with a `pha4/*.md` pattern also counted the lines of three files not on the list of sources (`p3-d3-residual-risk-record.md`, `protocol-v2-revision-report.md`, `step30-closure-draft.md`), and a listing of `rev19/` showed one file name outside the plan-step §8 list. Only counts and a name were seen; no content was displayed, hashed or used.

Any correction needs a separate Owner decision and a new protocol version. This addendum is not an approval of version 3 (UD-72), does not decide F-03 (OD-P3-99), does not grant AG-5 and does not start STEP 3.1.

### B1. Sources used and SHA-256

Computed with `shasum -a 256` before any use, the re-check prompt first; the protocol, the plan and this report again immediately before writing.

| Source | Computed | Expected | Equal |
|---|---|---|---|
| `review-pha4-protocol-v3-recheck-prompt.txt` | `d8760c4b…b7564e` | same | yes |
| `plans/260925-roadmap-phase-0-10/protocol-phase-3.md`, version 3 (working file, 1 385 lines) | `605ffa35…d8d892` | same | yes |
| `…/execution-plan-phase-3.md` (working file, 581 lines) | `94b14994…fe1d4c` | same | yes |
| `…/execution-contract-step-3-0.md` | `6e95b85b…58dc67` | same | yes |
| `…/execution-plan-step-3-0.md` | `0e0fd4db…39b2dd` | same | yes |
| this report before this addendum | `d6a713e1…df063a`, 299 lines; first 156 lines `d0691535…42fb03` | same | yes |
| `pha4/protocol-phase-3.v2-da8b6ae3.md` (version 2) | `da8b6ae3…e45572` | same | yes; also equal to the working-file hash A1 recorded for version 2 |
| `pha4/execution-plan-phase-3.bf463f43.md` (plan at version 2) | `bf463f43…515088` | same | yes; also equal to A1 |
| `pha4/protocol-v3-revision-report.md` | `fd4c534e…f5c353` | same | yes |
| `pha4/protocol-v2-to-v3.diff` (an aid only) | `d06b747d…1ec84d` | same | yes |
| `pha2-r3/methodology-note-ud12.md` | `335a5719…62260a` | same | yes |
| `pha3/ag4-record.md` | `d8238310…6ce4d1` | same | yes |
| Desktop `quyet-dinh-da-chot.md` | `84b499b6…b844e8` | same | yes (hashed before each use; searched only for the codes `OD-P3-`, `OD-P3-100`, `OD-P3-101` and `UD-73`: no hit) |
| `rev19/` drafts: the six `*.md` files and `reference-quyet-dinh-da-chot.txt` | `1e300293…bbe9cc`, `b99f0773…e511f9`, `37f351cf…cb34db`, `eb36a227…214225`, `53ec9d40…795253`, `1ec9efc0…1d06e9`, `48a7abc4…26c3f0` | plan-step §8 | yes (hashed, not read) |

Every file whose hash was expected was equal; no check is BLOCKED for a hash difference. Line numbers below are those of these files at these hashes ("v3" = protocol version 3; "plan" = the working plan).

### B2. Git results and changed sections

| Command or comparison | Result |
|---|---|
| `git show 5837e7858062669133359dd9b5db04c257b7a137:plans/260925-roadmap-phase-0-10/protocol-phase-3.md \| shasum -a 256` | `f72eb4d88c91bc5956bebccb9b8c270c95b82db45bf52399c976daeb9ccd775d`, equal to the expected value, to the AG-4 record §2 and to the plan §17 row (l.571) |
| same, `\| diff -u -` against the working protocol | 21 hunks, +139 / −39 lines (131 non-blank and 8 blank additions); the committed file has 1 285 lines (last hunk header `-1283,3`), equal to the AG-4 record §2; version 3 has 1 385 |
| `diff -u` version 2 → version 3 (not git) | 11 hunks, +60 / −42 lines, no blank-line change; after its two header lines it equals the aid diff |
| `diff -u` plan at version 2 → working plan (not git) | one hunk (§16.6), +8 / −5 lines |

Changed sections of version 3 against version 2, one per hunk: document control, rows "Version", "Written", "Changes from version 1" (l.8–10); §14 optimism paragraph, label only (l.674–677); §16 item 2, the label (l.701–705); §19.10 label line (l.987–990); §19.10 item 2 (l.995–1004); item 4 steps 8–9 (l.1020–1027); items 5–6 (l.1030–1049); §25 UD-72 (l.1270); §25 UD-73 (l.1278); §27.1 row of §16 item 2 (l.1326); §27.2 items 14–23 and §28 (l.1349–1385). Each is named by OD-P3-101 (R-01, R-04 to R-08) or is the version bookkeeping the prompt lists (document control, UD-72, §27.2 items 14 to 23, §28); I found no difference outside them. Unchanged, by absence of any hunk: §6.2 and the UD-63 row (l.209–220, 1263), §9.4 (l.439, 442), §18.1 (l.797–829), §19.5 (l.932–935), §19.9, §19.12 (l.1067–1068), §19.14 (l.1079–1087), §21, §27.2 items 1–13, the UD-66 row.

Plan: the one hunk holds the §16.6 introduction (l.554–558), rows OD-P3-98 and OD-P3-99 (l.562–563), which equal their version-2 text once `QĐ` is replaced by `QD` (checked by text comparison), and the new rows OD-P3-100 and OD-P3-101 (l.564–565). OD-P3-97 (l.550) and §17 (l.567–571) are unchanged.

Against version 1, each of the 21 hunks lies in a §28 row (l.1368–1381): document control and §27.1–§27.2 (last row); §6.3, §7 notation, W-T list and W-T13 (N-01); §9.4 (N-04); §14 (N-08, R-05); §16 (N-07 (i), R-04); §18.1, two hunks (F-02); §19.5, §19.10 (two hunks), §19.12, §19.14 (F-01, R-06, R-01, N-03, N-12, R-07); §21.3, §21.7 (N-06); §25, two hunks (UD-69 to UD-73). Every difference from version 1 is listed in §28.

### B3. Per-finding table

| Finding | Version-2 location | Version-3 location | Status | Evidence |
|---|---|---|---|---|
| R-01 | v2 l.1030–1035 against l.439, 983 | l.999–1000, 1023–1027, 1037–1042, 1048–1049; §27.2 item 21 (l.1356) | RESOLVED; residual NON-MATERIAL S-01 | Item 5 (l.1037–1041): a run is scored under a `RUN: <run_id>` approval only "when every reason recorded is `hash-differs` or `cross-version-change` (OD-P3-100)"; "A `missing-timing-hash`, a `missing-scoring-hash` (a U scoring job BLOCKED under §9.4 included) or a `row-identity-mismatch` is never overridden: that run is never scored, and any later scoring is a new run with a new `run_id` under a new approval". The approval check enforces it: step 4.9 (l.1025–1027) is BLOCKED when the named run does not exist, its manifest does not record `hash_comparison: BLOCKED`, "or it records for any job a reason other than `hash-differs` or `cross-version-change`"; item 2 (l.999–1000) limits the token to "the scope of item 5"; item 6 (l.1048–1049) names `cross-version-change`. Agreement: §9.4 (l.439) "the run is not scored"; §19.9 step 9 (l.983) — `hash-differs` arises only with equal row counts and key hashes, a row-identity mismatch is "never read as a prediction difference"; OD-P3-96 (plan l.549) — mismatch never read as a prediction difference, a BLOCKED comparison ends the approval of that run (item 5, l.1042); OD-P3-85 (l.538) — a further step needs a new row after the Owner's review, which the `RUN: <run_id>` token is. A missing timing hash is also BLOCKED independently at step 4.8. Enforcement rests on the reasons the manifest records: S-01 |
| R-02 | plan l.156 against v2 l.823–829 | plan OD-P3-101 (l.565) | RESOLVED | The row states that "the DEC-060 check run from its registered source" in the STEP 3.3 gates means the rule registered in protocol §18.1 and that no run-time step opens, parses, reads or searches the evidence file; §18.1 (l.823–829) is unchanged and agrees, as does OD-P3-77 ("the key is not read again"). Plan l.156 itself is unchanged (C3), so the reading lives in the row. Precision only: the quoted phrase occurs at plan l.156, which cites OD-P3-54; OD-P3-54 (l.485) does not contain it and already limits the read to STEP 3.0 Pha 3 |
| R-03 | v2 l.317, 333 against plan l.145, 446, 467 | plan OD-P3-101 (l.565); v3 l.317, 333, 335 | RESOLVED | The row states that W-T13 extends W-T1 to W-T12 of the STEP 3.2 outputs, OD-P3-20 (l.446) and OD-P3-36 (l.467), and that the STEP 3.2 contract follows the protocol list; those rows still read "W-T1 to W-T12" and are not edited |
| R-04 | v2 l.702–705, 45, 50 | l.701–705; UD-73 l.1278; §27.1 l.1326; §27.2 item 23 (l.1358) | RESOLVED | Label `[UNVERIFIED: the exact scheme is in the full text; UD-73]`; methodology note §4 row (d), column "Needs": `[UNVERIFIED: the exact scheme is in the full text]` — identical except the added code. UD-12 and the attribution that version 2 added are gone from the label. UD-73 is listed in §25 as §2 (l.50) requires, `[UNVERIFIED]`, with the attribution and "full text not read" (note §8). Correction to this report: the label quoted at l.71, 241 and 260, `[UNVERIFIED: exact scheme in full text]`, paraphrases the note; the note's string is the one above. Placement of the UD-73 row: S-03 |
| R-05 | v2 l.674–677; §28; §27.2 | l.674–677; §27.2 items 22–23 (l.1357–1358); §28 l.1378 | RESOLVED | Label `[PROTOCOL; UD-72]` with "sources:" plan §14 and design draft §4; the reading itself is unchanged apart from line wrapping; §27.2 now lists the §14 paragraph (item 22) and the §16 label (item 23) |
| R-06 | v2 l.1018–1019 | l.1020–1022; §27.2 item 16 (l.1351) | RESOLVED | Step 4.8 fails when the timing-run record lacks, "for any of the 40 stage-2 fold-jobs, a status recording its completion or its timing record (§19.5)", matching §19.5 (l.933–934) "each with its status and timing record"; the 25 U-job hash, row-count and key-hash test is kept. Read fail-closed (either item missing → BLOCKED), as the item 4 header (l.1008) requires |
| R-07 | v2 l.1036–1040 | l.1043–1049; §27.2 item 18 (l.1353) | RESOLVED | Item 6 now lists "the WOE branch of §7" and "the early-stopping rules of §9 (inner split, N_max, patience, stop confirmation)". Under OD-P3-100 both `hash-differs` and `cross-version-change` can be overridden by the same token, so a gap in this list would change the reason shown, not open a scoring path |
| R-08 | v2 l.9 against l.11; plan l.561–562 | l.9; l.1351, 1354, 1370, 1372, 1381; plan l.562–563 | RESOLVED | "Written" holds no commit id; no `QĐ` remains in the protocol or the plan (0 hits); four converted uses in the protocol (l.1351, 1354, 1370, 1372) plus the new mention at l.1381; seven in plan rows OD-P3-98 and OD-P3-99, whose text is otherwise unchanged. `QD-A` to `QD-D` differ in form from the older `QD1` to `QD7`, both ASCII |

Regression checks (prompt §1, item 3):

| Check | Result |
|---|---|
| F-01 correction intact | §19.5 l.932–935, item 1 l.992–994, step 4.8 l.1020–1022, item 5 `EQUAL` "only when all 25 pairs exist and are equal" l.1032, §19.12 l.1067–1068, §19.14 l.1079–1081: present and unweakened |
| F-02 correction intact | §18.1 unchanged since version 2 (no hunk); the evidence path occurs only at l.800 (registration) and l.825 (the prohibition) |
| UD-63, three cases | §6.2 (l.209–220) and the UD-63 row (l.1263) unchanged: all 0, all 1, no non-missing value; no treatment assumed; STEP 3.2 contract BLOCKED; OD-P3-98 and OD-P3-101 repeat it |
| Open labels and codes | every open label carries a UD code listed in §25 or defined in the plan; the only new one, at l.704, carries UD-73 (§25, l.1278). Each of the 81 OD codes cited in the protocol, and each OD code cited in the plan, has exactly one plan row; OD-P3-100, OD-P3-101 and UD-73 are each defined once and occur in neither the contract, the STEP 3.0 plan, this report before this addendum nor the Desktop copy. UD-12, UD-48, UD-57 and UD-59 are cited and defined in the plan only, as before; l.702 names "the UD-12 methodology note", a document title, not an open label. The older codes UD-13 to UD-17, UD-23 to UD-25, UD-28, UD-47, UD-50, UD-58, UD-60 and UD-61 have a row in both documents since version 1 (§25 restates plan §15); unchanged |
| No status line | none; the "Written" row records that version 2 was never approved, committed or in force, which is history, not a state of version 3 |
| No approval or closure stated | OD-P3-101: "Version 3 is not approved by this row … version 1 stays the version in force until then"; UD-72 `[PENDING OWNER]` (l.1270); items 14–23 "pending approval of version 3 (UD-72)", the Owner decisions of items 16, 19 and 21 APPROVED by their rows and the wording not; OD-P3-100: T8 BLOCKED, C5 and P3-D3 OPEN, T7 FAIL. No text says version 3 is approved, T8 passed, AG-5 is granted, or C5 or P3-D3 is closed |
| AG-4 and version 1 | OD-P3-97 (l.550) and the register row (l.571: commit `5837e78…`, SHA-256 `f72eb4d8…`, created by OD-P3-97) unchanged; blob hash and line count re-derived above and equal the AG-4 record §2 |
| Version 2 superseded, never in force | protocol l.9, l.1270, l.1364–1365; plan OD-P3-100 (l.564) and OD-P3-101 (l.565). Plan §17 has no row for version 2 (rows are written after a commit), so the register will go from 1 to 3 |
| Hygiene (T9) | no control or format character in the protocol or the plan (byte search: C0 controls and DEL, U+200B–U+200F, U+202A–U+202E, U+2060–U+2064, U+FEFF, U+00AD); no tool or AI trace; added prose lines at most 120 characters |

### B4. New findings introduced by version 3

MATERIAL = can affect leakage, a false PASS, a metric, reproducibility, data protection or a registered decision. **No new MATERIAL finding.** Three NON-MATERIAL findings:

| ID | Severity | Location | Evidence | Minimum correction |
|---|---|---|---|---|
| S-01 | NON-MATERIAL | v3 l.1023–1027 (step 4.9), l.1032–1042 (item 5), l.1043–1049 (item 6); plan OD-P3-100 (1) | The scope of a `RUN: <run_id>` approval is enforced by negative tests on what the manifest records: step 4.9 fails only if a job has "a reason other than" the two overridable ones, and item 5 allows scoring "when every reason recorded is" one of them. Neither requires a BLOCKED manifest to hold an outcome for each of the 25 jobs, and item 5 says "a reason per job" without saying a job may carry several. Item 6 records `cross-version-change` "for every job" without saying it is recorded beside, not instead of, `missing-scoring-hash` (a U scoring job BLOCKED under §9.4) or `row-identity-mismatch`. A manifest holding only `cross-version-change`, or reasons for only some jobs, passes step 4.9 although a non-overridable condition exists. OD-P3-100 (1) itself reads two ways in that case ("or the comparison is BLOCKED under protocol §19.10 item 6" against "never overridden"), and a change of the data or folds, which item 6 lists, makes a row-identity mismatch expected. The reason names are split: item 5 lists five, item 6 adds the sixth, and step 4.9 cites "(item 5)" for both. No automatic false PASS: an explicit `RUN: <run_id>` row after the Owner's review is still required, item 5 and §9.4 state that such a run is never scored, and a missing timing hash is caught independently at step 4.8 | Record every applicable reason for each of the 25 jobs (a job may carry several); make step 4.9 a positive test: it passes only when each of the 25 jobs has a recorded outcome and every recorded reason is `hash-differs` or `cross-version-change`; list the six reasons in one place; the Owner states how OD-P3-100 (1) applies when item 6 and a non-overridable reason coincide. Reclassify as MATERIAL if the Owner treats step 4.9 as the only barrier between a BLOCKED run and its scoring |
| S-02 | NON-MATERIAL | plan OD-P3-100 (l.564); §16.6 introduction (l.554–558) | OD-P3-100 cites "the whole file of 299 lines SHA-256 `d6a713e1…`", exact when written. This addendum (Location A) lengthens the file: that hash is now the hash of `head -n 299`, and the whole file has a new SHA-256 that no row cites. The line count required by Owner decision (3) keeps the citation reproducible. The §16.6 introduction cites the first 156 lines and stays exact | The approval row of version 3 (or a later row) cites the report by its total line count and SHA-256 and names `d6a713e1…` as the hash of its first 299 lines |
| S-03 | NON-MATERIAL | v3 l.335, 442, 1325, 1327, 1251, 1278; plan OD-P3-98 (l.562) | (a) The text says W-T13 and the U scoring row of §9.4 are "added in version 2" (l.335, 442) and §27.1 labels rows "(version 2)" (l.1325, 1327) beside "(version 3)" (l.1326), while l.9, l.1270 and l.1364–1365 say version 2 was never approved, committed or in force; OD-P3-98 still says that version 2's approval "follows a targeted independent re-check (UD-72)", and no row says that sentence is superseded by OD-P3-100. (b) UD-73 sits in the second §25 table, for items "owned by its STEP or PHASE", which has no "Evidence allowed" column, although it has no owning STEP and l.1251 promises the allowed evidence for every open item. No decision changes | In the next version: "added after version 1 (§28)"; one labelling style in §27.1; UD-73 in the first table, or l.1251 reworded; the approval row of version 3 notes that the version-2 approval path of OD-P3-98 lapsed with OD-P3-100 |

Noticed outside the changed text, not findings:
1. §19.10 item 4 (text of version 1): the routine does not say that the launcher refuses a `RUN: <run_id>` token (it approves scoring, not a launch), that the run named by the token is the run under check, or that the token was committed after the BLOCKED comparison; item 5 states the last two in prose ("names that run", "made after the BLOCKED comparison"). The STEP 3.3 contract can fix them with the routine's tests.
2. §27.2 introduction (l.1331, text of version 2) says each detail is approved "at AG-4 (UD-66)"; items 14 to 23 are approved through UD-72.
3. The deviation P4-D1 of the revision reports (hygiene test before commit `5837e78` NOT VERIFIED) is carried to the closure record (revision report §5); it is in neither the protocol nor the plan.

### B5. Claims of `pha4/protocol-v3-revision-report.md`

| Claim | Result |
|---|---|
| §1 Owner decisions (1) to (4), given 23:06–23:11 +07 | NOT VERIFIED: given in the authoring session (B6) |
| §2 source hashes; copies of version 2 and the plan | VERIFIED: both copies hash to the values A1 recorded for the working files at the first re-check |
| §2 new codes unused before writing; "213 files" searched | NOT VERIFIED (the file set is not recorded); today the three codes occur in neither the contract, the STEP 3.0 plan, this report before this addendum nor the Desktop copy, and each has one defining row |
| §3 files, line counts, hashes | VERIFIED: 1 385 and 581 lines; `605ffa35…`, `94b14994…`; contract, plan-step and this report unchanged |
| §3 diffs: protocol v2→v3 11 hunks +60/−42, SHA-256 `d06b747d…` | VERIFIED (hash, counts and content, by my own diff) |
| §3 diffs: protocol v1→v3 21 hunks +139/−39; plan v2→v3 1 hunk +8/−5 | counts VERIFIED by my own diffs; the files and their hashes are not among my sources |
| §3 `plan-since-commit-v3.diff` +16/−1 | NOT VERIFIED: needs the committed plan, which no permitted command shows |
| §4 changes by finding | VERIFIED for R-01 and R-03 to R-08 at the locations given; R-02 as noted in B3 (the phrase is at plan l.156, not in OD-P3-54) |
| §4 bookkeeping; §14, §16 and §19.10 item 2 re-wrapped to at most 120 characters | VERIFIED (longest added prose line: 120 characters) |
| §5 unresolved items | consistent with the protocol and the plan |
| §6 commands run; T2a exit 0 | NOT VERIFIED: no transcript; the T2a command is not among mine |
| §7 scope, labels (no `[UNVERIFIED]` label cites UD-12), codes, hygiene, no `QĐ` | VERIFIED by my own diffs and searches |
| §7 corrections to the version-2 report (+115 / −33) | agrees with A2 |

### B6. Row OD-P3-100

Checked against this report: the addendum spans lines 158 to 299 (heading at l.158, last line l.299); the whole file then had 299 lines and SHA-256 `d6a713e1…df063a`, its first 156 lines `d0691535…42fb03`; verdict PASS WITH CONDITIONS (A7); F-01 and F-02 resolved (A3); no new MATERIAL finding and eight NON-MATERIAL findings R-01 to R-08 (A4); F-03 left to the Owner at AG-5 (A3, A7). All correct. The row does not overstate: it claims no approval and no closure, and leaves T8 BLOCKED, C5 and P3-D3 OPEN, T7 FAIL. Its citation becomes partial after this addendum (S-02).

For the Owner to confirm, since they were given in the authoring session and cannot be verified from files:
1. Decision (1): a `RUN: <run_id>` approval only when every per-job reason is `hash-differs` or the comparison is BLOCKED under §19.10 item 6; a missing timing or scoring hash, a U scoring job BLOCKED under §9.4 or a row-identity mismatch never overridden; such a run never scored; later scoring a new run under a new approval. Its reading when item 6 and a non-overridable reason coincide is open (S-01).
2. Decision (2): R-01 to R-08 settled in protocol version 3 before any approval row, then a targeted re-check. R-02 and R-03 were settled in the decision record (OD-P3-101; §28 "Not changed"), not in the protocol; the Owner may confirm that this is what (2) meant.
3. Decision (3): a citation of this report gives its line count with the SHA-256.
4. Decision (4): the heading and introduction of §16.6 stay, as in §16.5.
5. The time "between 23:06 and 23:11 +07 by the session clock"; and §27.2 item 21 "APPROVED (OD-P3-100)", which rests on decision (1).

### B7. Checks BLOCKED and claims NOT VERIFIED

| Item | Reason |
|---|---|
| OD-P3-100 decisions (1) to (4) and their time | given in the authoring session; Owner confirmation needed (B6) |
| T2a; T2b at Pha 4; the T5 `git log -1` step; the content of the committed plan | the commands are not among mine; T2b is the Owner's declaration |
| Seal status, unlock log, traversal scope of P3-D3 | outside my sources (OD-P3-89); stay NOT VERIFIED |
| Revision report: commands run, the "213 files", the hashes of the plan and v1→v3 diff files | not recorded or not among my sources (B5) |
| Provenance of the unchanged §14 reading (design draft §4, plan §14) | not re-compared; the text is unchanged since A5 verified it, only its label changed |
| How the approval check, the manifest and the reasons are implemented | no code exists or was run; text reading only; tests belong to the STEP 3.2 and STEP 3.3 contracts |
| Library behaviour, DEC texts beyond the Desktop copy, the DEC-060 key content, data, Holdout | not in scope or forbidden; nothing was run |

### B8. Verdict on version 3

**PASS WITH CONDITIONS.**

- R-01 to R-08 are resolved; F-01 and F-02 stay resolved and intact; no new MATERIAL finding; three NON-MATERIAL findings S-01 to S-03, of which S-01 touches the fail-closed text of §19.10.
- MATERIAL findings open across the review, the first re-check and this re-check: none other than F-03.
- F-03 (P3-D3) stays open for the Owner's decision at AG-5 (OD-P3-99, UD-68); this re-check does not decide or lower it. C5 stays OPEN (UD-67), T7 stays FAIL.
- Contract T8 stays BLOCKED, and F-03 is now the only finding that holds it. T8 needs the review report to have no open MATERIAL finding, that is the Owner's disposition of F-03 at AG-5 (OD-P3-78, OD-P3-99, UD-68), recorded in an `OD-P3-n` row; lowering it rests on the checks OD-P3-89 allows (ignore rules, traversal scope, seal log), never on the seal count alone. No other finding of the review or the re-checks blocks it.
- This verdict is not an approval of version 3; the approval is the Owner's (UD-72).

Conditions:
1. The Owner confirms OD-P3-100 decisions (1) to (4) as given (B6), including the reading of (1) when item 6 applies (S-01).
2. The Owner decides S-01 to S-03: settle them in a new version with its row and a targeted re-check of that change, or record their acceptance. S-01 is the one to settle before an approval row.
3. The approval row of the version approved carries the SHA-256 of the file (UD-72) and cites this report by its total line count and SHA-256 (S-02); the Owner commits that version; T5 runs for the version in force (C2) and its register row is written.
4. Still open before AG-5: C5 and P3-D3 (UD-67, UD-68); T7 FAIL; T8 BLOCKED; UD-63 (three cases, STEP 3.2 contract BLOCKED); UD-69, UD-70, UD-71; UD-72; UD-73 (blocks nothing in PHASE 3); T2b at Pha 4 (the Owner's declaration); T2a; T5; the deviation P4-D1; the closure record.

Unresolved questions: (1) When item 6 and a non-overridable reason coincide, may a `RUN: <run_id>` approval score the run (S-01)? (2) Settle S-01 to S-03 in a version 4 before the approval row, or approve version 3 with them recorded? (3) Should the next citation of this report give the whole-file hash, the first-299-lines hash, or both (S-02)?

## Addendum 3 — re-check of protocol version 4 (2026-10-20)

Reviewer: a fresh session. It did not write protocol version 4, the rows OD-P3-102 and OD-P3-103, the revision records or either earlier addendum (A1 to A7, B1 to B8); it started with no memory of the sessions that wrote them and read those addenda as inputs (re-check prompt §0; row UD-72). Targeted re-check of the changes from version 3, read-only, findings only, under the stop rule of OD-P3-102 (2): no source document changed; no code, test, fit or run; nothing read, listed, hashed, stat-ed or searched under `data/`, the Holdout or `.venv`; the DEC-060 evidence file and its key, the unlock log, the repository copy of `docs/quyet-dinh-da-chot.md`, `docs/16-phase-2-handoff.md`, evidence 16, the roadmap `plan.md`, the four protected Owner files, transcripts and shell history not opened, hashed or read; `plans/reports/` not listed; no glob, wildcard or directory listing in any command. Git: only the two commands of the re-check prompt (the output of the second was redirected to a file in the session scratchpad, outside the repository; C7). No Development figure appears in this addendum; a search of the protocol and the plan by the field names `baseline_observation`, `observed_value` and "diagnostic baseline" has no hit. The protocol was searched for the string `evidence.json` only to find where its own text writes the path (C3).

Written here under the Owner's choice of Location A for the re-checks. Before writing, the report hashed to `849e2f13c11de13a36626c823e8b0ca882cfc1bf9f290bfa93b014b178d2fa00` with 448 lines, its first 299 lines to `d6a713e18292f915b4a9f545e3031f908127d183325360c9b4380f9cabdf063a` and its first 156 lines to `d06915354df08c3327fc37f5dbaebf17acc8ccc0fcc73ff36f2fcc99d842fb03`; the 448 lines above are unchanged, and this addendum does not replace or restate the verdicts of section 7, A7 and B8. A file cannot carry its own hash: the SHA-256 of the whole file after this addendum, and its line count, are given in the session's closing message.

Any correction needs a separate Owner decision. This addendum is not an approval of version 4 (UD-72), does not decide F-03 (OD-P3-99), does not grant AG-5 and does not start STEP 3.1.

### C1. Sources used and SHA-256

Computed with `shasum -a 256` before any use, the re-check prompt first; the protocol, the plan and this report again immediately before writing. Line numbers below are those of these files at these hashes ("v3" = the version-3 copy; "v4" = the working protocol; "plan" = the working plan).

| Source | Computed | Expected | Equal |
|---|---|---|---|
| `review-pha4-protocol-v4-recheck-prompt.txt` | `fb6a0346…eedabf` | same (also the value the Owner gave in chat) | yes |
| `plans/260925-roadmap-phase-0-10/protocol-phase-3.md`, version 4 (working file, 1 397 lines) | `d7fdef97…0d96e4` | same | yes |
| `…/execution-plan-phase-3.md` (working file, 583 lines) | `27dca5b3…6896d6` | same | yes |
| `…/execution-contract-step-3-0.md` | `6e95b85b…58dc67` | same | yes (read: §C, §D, §G to §T) |
| `…/execution-plan-step-3-0.md` | `0e0fd4db…39b2dd` | same | yes (hashed, not read) |
| this report before this addendum | `849e2f13c11de13a36626c823e8b0ca882cfc1bf9f290bfa93b014b178d2fa00`, 448 lines; first 299 lines `d6a713e18292f915b4a9f545e3031f908127d183325360c9b4380f9cabdf063a`; first 156 lines `d06915354df08c3327fc37f5dbaebf17acc8ccc0fcc73ff36f2fcc99d842fb03` | same | yes |
| `pha4/protocol-phase-3.v3-605ffa35.md` (version 3) | `605ffa35…d8d892` | same | yes |
| `pha4/execution-plan-phase-3.94b14994.md` (plan at version 3) | `94b14994…fe1d4c` | same | yes |
| `pha4/protocol-v4-revision-report.md` | `6f5f35e6…c38f01` | same | yes |
| `pha4/protocol-v3-to-v4.diff` (an aid only) | `6e2ae8a0…89d70f` | same | yes |
| Desktop `quyet-dinh-da-chot.md` | `84b499b6…b844e8` | same | yes (hashed first; then searched only for the codes `OD-P3-100` to `OD-P3-103` and `UD-73`: no hit) |
| git blob of version 1, commit `5837e78…` | `f72eb4d88c91bc5956bebccb9b8c270c95b82db45bf52399c976daeb9ccd775d` | same | yes |

Every file whose hash was expected was equal; no check is BLOCKED for a hash difference.

### C2. Git results and changed sections

| Command or comparison | Result |
|---|---|
| `git show 5837e7858062669133359dd9b5db04c257b7a137:plans/260925-roadmap-phase-0-10/protocol-phase-3.md \| shasum -a 256` | `f72eb4d88c91bc5956bebccb9b8c270c95b82db45bf52399c976daeb9ccd775d`, equal to the expected value, to OD-P3-97 (plan l.550) and to the §17 register row (plan l.573) |
| same, `\| diff -u -` against the working protocol | 20 hunks, +155 / −43 lines (147 non-blank and 8 blank additions); the committed file has 1 285 lines (last hunk header `-1283,3`); version 4 has 1 397 (1 285 + 155 − 43) |
| `diff -u` version 3 → version 4 (not git) | 10 hunks, +58 / −46 lines; after its two header lines the diff is identical to the aid `protocol-v3-to-v4.diff` (both bodies hash to `59dc9e54…b850c5`) |
| `diff -u` plan at version 3 → working plan (not git) | one hunk (`@@ -563,6 +563,8 @@`), +2 / −0: rows OD-P3-102 (l.566) and OD-P3-103 (l.567); nothing else; OD-P3-97 (l.550) and §17 (l.569–573) unchanged |

Changed sections of version 4 against version 3, one per hunk (v4 line numbers): document control, rows "Version", "Written", "Changes from version 1" (l.8–10); §7 note on W-T13 (l.335–336); §9.4 note on the U scoring row (l.443); §19.10 label line (l.988–991); §19.10 item 4 step 9, item 5 and item 6 (l.1024–1030, 1033–1049, 1055–1056; one hunk); §25 UD-72 and UD-73 (l.1277–1278); §25 second table, the UD-73 row removed; §27.1 three labels (l.1332–1334) with the §27.2 introduction (l.1338–1340); §27.2 items 14 to 24 (l.1357–1367) with the start of §28; §28 table rows and the "Not changed" paragraph (l.1382–1397). Each is named by OD-P3-103 (S-01, S-03) or is the version bookkeeping the prompt lists (document control, the §19.10 label line, UD-72 and UD-73, §27.2 items 14 to 24, §28); I found no difference outside them. Unchanged, by absence of any hunk: §6.2 (l.184–220) and the UD-63 row (l.1270), §9.4 table (l.435–441), §18.1 (l.798–831), §19.5 (l.933–936), §19.9 (l.968–984), §19.10 items 1 to 3, item 4 steps 1 to 8 and 10, and item 7, §19.12 (l.1064–1075), §19.14 (l.1084–1094), §21, §27.2 items 1 to 13, the UD-66 row. The plan differs from its version-3 state only by the two new rows.

Against version 1, each of the 20 hunks lies in a §28 row (l.1381–1392): document control (last row); §6.3, §7 notation, the W-T heading and W-T13 row (N-01); §9.4 (N-04); §14 (N-08, R-05); §16 item 2 (N-07 (i), R-04); §18.1, two hunks (F-02); §19.5, §19.10 label and items 1–2, §19.10 items 4–7, §19.12, §19.14 (F-01, R-06, R-01, S-01, N-03, N-12, R-07); §21.3 and §21.7 (N-06); §25 (UD-69 to UD-73); §27.1, §27.2 introduction, items 14 to 24 and §28 (last two hunks). Every difference from version 1 is listed in §28.

### C3. Per-finding table

| Finding | Version-3 location | Version-4 location | Status | Evidence |
|---|---|---|---|---|
| S-01 | v3 l.1023–1027 (step 4.9), l.1032–1042 (item 5), l.1043–1049 (item 6); plan OD-P3-100 (1) (l.564) | v4 l.1024–1030, 1033–1049, 1055–1056; label l.988–991; §27.2 item 24 (l.1367); §28 (l.1382); plan OD-P3-102 (1) (l.566), OD-P3-103 (l.567) | RESOLVED; residual NON-MATERIAL T-01, T-02, T-04 | point by point below: every required behaviour is written and fails closed; two places the prompt names stay open at the margin (T-01 against item 2, T-02 against OD-P3-100 (1)) |
| S-02 | plan OD-P3-100 (l.564), §16.6 introduction (l.554–558) | plan OD-P3-102 (3) (l.566); protocol §28 "Not changed" (l.1394–1397) | RESOLVED as a decision; to be applied at the approval row, which does not exist yet | OD-P3-102 (3): the approval row cites the report "by its total line count and SHA-256" and names "the hashes of its earlier parts with their line counts"; no protocol change is needed and none was made. After this addendum `849e2f13…fa00` is the hash of the first 448 lines, not of the file (C6) |
| S-03 | v3 l.335, 442, 1325, 1327, 1251, 1278; plan OD-P3-98 (l.562) | v4 l.335, 443, 1332–1334, 1278, 1338–1340; §25 introduction l.1258; plan OD-P3-103 (l.567) | RESOLVED | (a) "added after version 1 (§28)" at l.335 and l.443; the three §27.1 rows read "(added after version 1)" (l.1332–1334), no "(version 2)" or "(version 3)" label remains; a search finds no "added in version" and no "version 3 (UD-72)". OD-P3-103 states that "the version-2 approval path stated in OD-P3-98 lapsed with OD-P3-100" and that the version-3 path lapses with that row. (b) UD-73 is now in the first table of §25 (l.1278) with six cells under the six headings, including "Evidence allowed" ("the full text of Nadeau and Bengio (2003), read and recorded"); the second table no longer holds it; the §25 introduction (l.1258) promises the allowed evidence for every item and is now true of UD-73. The §27.2 introduction (l.1338–1340) names UD-72 for items 14 onward, which also settles the note of B4 (outside the changed text, item 2) |

S-01 against the points of the re-check prompt:

| Point | Result | Evidence |
|---|---|---|
| Outcome for each of the 25 U jobs; a job carries every reason that applies | SATISFIED | item 5 (l.1035–1036): the manifest "records an outcome for each of the 25 U jobs: `EQUAL`, or every reason that applies to that job, a job carrying several reasons when several apply"; step 4.9 (l.1028) fails when "the manifest lacks an outcome for any of the 25 U jobs"; the item 4 header (l.1008–1009): "any failed or undecidable step → BLOCKED" |
| The five reason codes listed once | SATISFIED | item 5 (l.1036–1039): four codes "from this item" and `cross-version-change` "from item 6", in one sentence; `missing-timing-hash`, `missing-scoring-hash` and `row-identity-mismatch` occur in the protocol only at l.1037; `hash-differs` and `cross-version-change` recur only where they are used (l.1039, 1041, 1048, 1055, and the §27.2 and §28 rows); no second list. A U scoring job BLOCKED under §9.4 is folded into `missing-scoring-hash` (l.1037), so the five replace the six counted in B4; consistent with the prompt |
| `hash-differs` and `cross-version-change` the only overridable reasons | SATISFIED | l.1039 ("the overridable reasons; the other three are never overridden"); step 4.9 (l.1029) "a recorded reason is not overridable (item 5)"; scoring rule (l.1046–1048) "every reason recorded is overridable" |
| A non-overridable reason never overridden, item 6 or not | SATISFIED | l.1047–1048: "A run with a non-overridable reason for any job, alone or beside `cross-version-change`, is never scored, and any later scoring is a new run with a new `run_id` under a new approval"; §28 (l.1382) "beside `cross-version-change` or not"; §27.2 item 24; plan OD-P3-102 (1) |
| Item 6 records `cross-version-change` beside other reasons | SATISFIED | item 6 (l.1055–1056): "recorded for every job, beside any reason of item 5"; item 5 (l.1038–1039): "recorded beside any other reason, never instead of one"; EQUAL needs "item 6 records no `cross-version-change`" (l.1040–1041) |
| Step 4.9 positive and fail-closed, also until the STEP 3.3 contract fixes the commit-order means | SATISFIED in effect | l.1026–1030: six conditions (caller is the launcher; the named run does not exist or is not the run under check; no `hash_comparison: BLOCKED`; an outcome missing for any of the 25 jobs; a recorded reason not overridable; the check "cannot establish that the approval row was committed after the BLOCKED comparison was recorded, by the means the STEP 3.3 contract fixes with the routine's tests"). It is written as failing conditions under the fail-closed header, not as a list of what must hold; a missing, unknown or malformed value is undecidable or not overridable, so the effect is the positive test S-01 asked for. The last condition fails while the contract fixes no means. Residual: T-01, T-04 |
| No contradiction in §9.4, §19.9, §19.14, OD-P3-85, OD-P3-96, OD-P3-100 | SATISFIED except OD-P3-100 (1), see T-02 | §9.4 (l.440): a U scoring job BLOCKED → the run's comparison BLOCKED and "the run is not scored", as `missing-scoring-hash` is non-overridable. §19.9 step 9 (l.984): a row-count or key-hash mismatch is BLOCKED as a row-identity mismatch and never read as a prediction difference; `hash-differs` arises only with equal keys, so the two reasons exclude each other per job. §19.14 (l.1090–1094): the scorer "scores only as §19.10 item 5 allows". OD-P3-85 (plan l.538): after a BLOCKED comparison the earlier approval ends and a further step needs a new row after the Owner's review, which the `RUN: <run_id>` row is. OD-P3-96 (plan l.549): a mismatch is never a prediction difference and a BLOCKED comparison ends the approval of that run. OD-P3-100 (1) (plan l.564): its second alternative reads two ways, see T-02 |

Regression checks (prompt §1, item 3):

| Check | Result |
|---|---|
| F-01 correction intact | §19.5 l.933–936 (stage 2 required; S1 stays open if stage 2 is not complete), item 1 l.993–995, step 4.8 l.1021–1023, item 5 `EQUAL` "only when all 25 pairs exist and are equal" l.1040, §19.12 l.1073–1075, §19.14 l.1086–1090: present and unweakened |
| F-02 correction intact | §18.1 (l.798–831) has no hunk; the string `evidence.json` occurs only at l.801 (registration) and l.826 (the prohibition on opening, parsing, reading or searching it) |
| R-01 to R-08 intact | R-01: see S-01. R-02 and R-03: plan OD-P3-101 (l.565) unchanged. R-04: §16 item 2 label (l.705, `UD-73`) unchanged. R-05: §14 paragraph, no hunk. R-06: step 4.8 (l.1021–1023) names the 40 stage-2 records and the 25 U-job values. R-07: item 6 (l.1053–1054) lists the WOE branch of §7 and the early-stopping rules of §9. R-08: "Written" (l.9) holds no commit id; no `QĐ` in the protocol or the plan (0 hits) |
| UD-63, three cases | no hunk in the v3→v4 or the v1→v4 diff touches §6.2 (l.184–220) or the UD-63 row (l.1270): all 0, all 1, no non-missing value; no treatment assumed; the STEP 3.2 contract stays BLOCKED (OD-P3-103 repeats it) |
| Open labels and codes | each line that carries one of the five open labels also names a UD code (UD-73 at l.705, UD-63 at l.210, the §25 rows), apart from the label table of §2; UD-72 (l.1277) and UD-73 (l.1278) are each defined once, in the protocol; no UD row is defined twice in the protocol or the plan, and every UD code cited in the protocol is defined in the protocol or the plan; 83 distinct OD codes are cited in the protocol and each has exactly one plan row; no OD row is defined twice; OD-P3-102 and OD-P3-103 (plan l.566–567) occur in neither the contract, the STEP 3.0 plan, this report before this addendum nor the Desktop copy |
| No status line | none: the document control (l.5–15) has no status row; l.9 says versions 2 and 3 were never approved, committed or in force, which is history, not a state of version 4 |
| No approval or closure stated | OD-P3-103: "Version 4 is not approved by this row … version 1 stays the version in force until then"; OD-P3-102: "T8 stays BLOCKED by F-03 only; C5 and P3-D3 stay OPEN; T7 stays FAIL"; UD-72 `[PENDING OWNER]` (l.1277); items 14 to 24 "pending approval of version 4 (UD-72)". Item 24 "the S-01 reading APPROVED (OD-P3-102)" is the Owner decision (1), not an approval of the file, as items 16, 19 and 21 before it. No text says that version 4 is approved, T8 passed, AG-5 granted, or C5 or P3-D3 closed |
| AG-4 and version 1 | OD-P3-97 (plan l.550) has no hunk; register row (l.573): commit `5837e78…`, SHA-256 `f72eb4d8…`, created by OD-P3-97; the blob hash was re-derived (C2) and equals it |
| Versions 2 and 3 superseded, never in force | protocol l.9, l.1277, l.1371–1376; plan OD-P3-100 (l.564), OD-P3-102 (l.566), OD-P3-103 (l.567). §17 has no row for them; the register will go from 1 to 4 |
| Hygiene (T9) | no C0 control character other than tab, line feed and carriage return, no DEL, U+200B–U+200F, U+2028–U+202E, U+2060–U+2064, U+FEFF or U+00AD in the protocol or the plan (byte search); no tool or model name (0 hits in both); no added prose line (not a table row) of version 4 exceeds 120 characters; no added line begins like a list marker |

### C4. New findings introduced by version 4

MATERIAL = can affect leakage, a false PASS, a metric, reproducibility, data protection or a registered decision. **No new MATERIAL finding.** Four NON-MATERIAL findings:

| ID | Severity | Location | Evidence | Minimum correction |
|---|---|---|---|---|
| T-01 | NON-MATERIAL | v4 l.996 (item 2) against l.1029–1030 (step 4.9) and l.1045–1046 (item 5); plan OD-P3-85 (l.538) | Item 2 says the approval record is a row "committed before the run", of both tokens; item 1 calls the 25-job run "the U scoring run". A `RUN: <run_id>` token names a run that exists only after that run and its comparison, and item 5 says the approval is "made after the BLOCKED comparison"; step 4.9 now makes it a test: the check fails unless the row was committed after the BLOCKED comparison was recorded. Read literally, no `RUN: <run_id>` row can satisfy item 2 and step 4.9 together. The item-2 sentence is version 1 text (no hunk touches it); version 4 turns the commit-order half into an executable test. Effect: the check cannot pass, so nothing is scored; no wrong scoring. Why NON-MATERIAL: it fails closed; no leakage, false PASS, metric, reproducibility or data-protection effect; the Owner's decision that an override exists is not reversed, only unusable under the literal reading until the reading is fixed | State in item 2 "committed before the run for `RUN: NEXT`, and after the BLOCKED comparison for `RUN: <run_id>`" (a protocol edit needs a version), or record the reading in the approval row and fix it in the STEP 3.3 contract with the routine's tests |
| T-02 | NON-MATERIAL | plan OD-P3-100 (1) (l.564) against OD-P3-102 (1) (l.566), OD-P3-103 (l.567); protocol §27.2 item 21 (l.1364) | OD-P3-100 (1) allows a `RUN: <run_id>` approval "only when every per-job reason is `hash-differs` or the comparison is BLOCKED under protocol §19.10 item 6". Read alone, the second alternative allows an override when item 6 applies even beside a missing hash. OD-P3-102 (1) decides the coincidence case (a non-overridable reason is never overridden, item 6 or not), but neither OD-P3-102 nor OD-P3-103 says that this fixes the reading of the OD-P3-100 (1) clause; OD-P3-103 says OD-P3-98 to OD-P3-101 are "otherwise unchanged", and C3 lets the plan take only rows. §27.2 item 21 still cites OD-P3-100 alone as the approval of "overrides only `hash-differs` or `cross-version-change`". The later row governs and the protocol text is unambiguous, so no wrong scoring follows. Why NON-MATERIAL: documentation order only; the Owner decision is explicit and later | The approval row states that OD-P3-102 (1) fixes the reading of OD-P3-100 (1) where item 6 and a non-overridable reason coincide (a row, not a new version) |
| T-03 | NON-MATERIAL | plan OD-P3-102 (l.566): "lines 300 to 448" | Report line 300 is the blank separator and the heading of Addendum 2 is line 301 (`grep -n` of the headings); the addendum text runs from line 301 to line 448. OD-P3-100 cited the first addendum from its heading (158 to 299). The three hashes, the 448-line count and the 299 and 156 lines are correct. No decision rests on the range. Why NON-MATERIAL: a citation offset of one blank line; reproducibility of the cited hashes is unaffected | Cite "301 to 448" in the approval row (and the range of this addendum, given in the closing message, for Addendum 3) |
| T-04 | NON-MATERIAL | v4 l.988–991 (label line) against §27.2 item 24 (l.1367) and item 9 (l.1352) | The label line gives "the tokens and the check routine" to `[PROTOCOL; UD-66]` and names `[PROTOCOL; UD-72]` only for the reason codes, the definition of an earlier run, the stage-2 evidence, the per-job outcomes and the cross-version rule. The new conditions of step 4.9 (launcher refusal, run under check, all 25 outcomes, commit order) are listed in §27.2 item 24 as "the rest proposed", pending UD-72, but not on the label line; §27.2 item 9 still reads "tokens and routine OWNER DECISION REQUIRED at AG-4 (UD-66)" while OD-P3-97 records items 8 and 9 approved for the version-1 text. A reader of the label line alone can take the amended routine as covered by the AG-4 approval. §27.2 item 24 and UD-72 state the true status. Why NON-MATERIAL: labelling only; no decision changes | Add the positive approval check of a `RUN: <run_id>` approval to the `[PROTOCOL; UD-72]` list in the approval row (or in a later version) |

Noticed outside the changed text, not findings:
1. §19.10 item 4 step 9, the `RUN: NEXT` branch (unchanged since version 2): the routine has no step that requires the manifest of the run under check to record `EQUAL`; that rule is in item 5 ("scores a run only when its manifest records `EQUAL` under a `RUN: NEXT` approval") and §19.14 (10). The STEP 3.3 contract can add it to the routine's tests.
2. §27.2 items 1 to 13 (version 1 text, l.1344–1356) still read "OWNER DECISION REQUIRED at AG-4" for items that OD-P3-97 records as approved; the plan row is the record.
3. Plan §16.6 introduction (l.554–558) names only the re-check of version 2; C3 lets the plan take only rows, and its reading is not changed by rows OD-P3-102 and OD-P3-103.
4. A job whose pair is equal while item 6 applies: item 5 says its outcome is `EQUAL` or every reason that applies, item 6 says `cross-version-change` is recorded for every job. Either record passes step 4.9; the STEP 3.3 contract should fix the record form and test the coincidence cases (a non-overridable reason beside `cross-version-change`; an outcome missing for a job).
5. The deviation P4-D1 of the revision reports (hygiene test before commit `5837e78` NOT VERIFIED) is in neither the protocol nor the plan; it stays open for the closure record. The version register holds only the version-1 row (plan l.573); the version-4 row is written after approval, commit and T5 (C2).

### C5. Claims of `pha4/protocol-v4-revision-report.md`

| Claim | Result |
|---|---|
| §1 Owner decisions (1) to (3), given 23:40–23:43 +07, and the confirmation of 23:21 +07 | NOT VERIFIED: given in the authoring session (C6) |
| §2 source hashes; copies of version 3 and the plan; review report 448 / 299 / 156 lines | VERIFIED: all equal (C1) |
| §2 OD-P3-102 and OD-P3-103 unused before writing; "221 files" searched | NOT VERIFIED (the file set is not recorded); today each code has one defining row (plan l.566, 567) and occurs in neither the contract, the STEP 3.0 plan, this report before this addendum nor the Desktop copy. "No UD code was added": VERIFIED (UD-69 to UD-73 are those of version 3; UD-73 only moved) |
| §3 files, line counts, hashes: protocol 1 397 lines, plan 583 lines | VERIFIED; the contract, the STEP 3.0 plan and the review report are unchanged |
| §3 diffs: protocol v3→v4, 10 hunks, +58 / −46, SHA-256 `6e2ae8a0…89d70f` | VERIFIED (hash, counts and content, by my own diff) |
| §3 diffs: plan v3→v4, 1 hunk, +2 / −0; protocol v1→v4, 20 hunks, +155 / −43 | counts VERIFIED by my own diffs; the files and their hashes are not among my sources |
| §4 changes by finding: S-01, S-02, S-03 | VERIFIED at the locations given (C3); the three routine points of B4 (launcher refusal, run under check, commit order) are at l.1026–1030 |
| §4 bookkeeping: "the amendment rows (OD-P3-98, OD-P3-101, OD-P3-103) updated" | imprecise: what changed is the document-control row "Changes from version 1" (l.10) that names them; the plan rows OD-P3-98 and OD-P3-101 are unchanged (plan diff). The rest of the bookkeeping VERIFIED: UD-72 text (l.1277), 11 items "pending approval of version 4" (items 14 to 24), the §28 introduction and its "Not changed" line (S-02) |
| §5 unresolved items | consistent with the protocol and the plan, except "the version-1 row is uncommitted": NOT VERIFIED (no permitted command shows the commit state of the plan) |
| §6 commands run; T2a exit 0 | NOT VERIFIED: no transcript; the T2a command is not among mine |
| §7 self-review: no "version 3 (UD-72)", no "added in version", no `QĐ`; no status line, control or format character, tool trace; no new prose line over 120 characters; every added list marker intended; §6.2 and the UD-63 row equal version 1; plan diff two rows only; codes defined once | VERIFIED by my diffs and searches (no line was added that begins like a list marker, so that point holds vacuously) |

### C6. Rows OD-P3-102 and OD-P3-103

Row OD-P3-102 checked against this report: the second addendum has its heading at line 301 and ends at line 448 (T-03); at that point the whole file had 448 lines and SHA-256 `849e2f13…fa00`, its first 299 lines `d6a713e1…063a`, its first 156 lines `d0691535…fb03`, all recomputed above and equal; the version-3 SHA-256 `605ffa35…d8d892` equals the version-3 copy; verdict PASS WITH CONDITIONS (B8); R-01 to R-08 resolved (B3); no new MATERIAL finding and three NON-MATERIAL findings S-01 to S-03 (B4); F-03 the only open MATERIAL finding, left to the Owner at AG-5 (B8). All correct. The two deviations: the report (l.307) says a `wc -l` with a `pha4` pattern counted the lines of three files outside the source list and a listing of `rev19/` showed one file name outside the list, "only counts and a name were seen; no content was displayed, hashed or used". The row says the same without overstating (no content read or used) and without understating (both deviations named); its closing clause "no protected or forbidden path was touched" is the reviewing session's own statement (report l.303), which I cannot verify. The reading of OD-P3-100 (2) in the row agrees with B6 and with OD-P3-101 (l.565). Row OD-P3-103 describes the S-01 and S-03 changes as the protocol has them, claims no approval, and the plan diff confirms "otherwise unchanged".

For the Owner to confirm, since they were given in the authoring session and cannot be verified from files:
1. The confirmation of 2026-10-19 at 23:21 +07 that OD-P3-100 (1) to (4) state the Owner's decisions, and the reading of (2) (R-01 and R-04 to R-08 in the protocol, R-02 and R-03 in the decision record).
2. Decisions (1) to (3) on the second re-check, given 23:40–23:43 +07 by the session clock: the non-overridable reasons never overridden item 6 or not and `cross-version-change` beside other reasons; S-01 and S-03 in version 4 and the stop rule; the citation rule of S-02.
3. §27.2 item 24 "the S-01 reading APPROVED (OD-P3-102)", which rests on decision (1).
4. The time stamps themselves.

After this addendum the cited value `849e2f13…fa00` is the hash of the first 448 lines, not of the file. Under OD-P3-102 (3) the approval row cites the total line count and SHA-256 of the whole file after this addendum (given in the session's closing message) and names the earlier parts: first 448 lines `849e2f13c11de13a36626c823e8b0ca882cfc1bf9f290bfa93b014b178d2fa00`, first 299 lines `d6a713e18292f915b4a9f545e3031f908127d183325360c9b4380f9cabdf063a`, first 156 lines `d06915354df08c3327fc37f5dbaebf17acc8ccc0fcc73ff36f2fcc99d842fb03`.

### C7. Checks BLOCKED, claims NOT VERIFIED and deviations

| Item | Reason |
|---|---|
| OD-P3-102 decisions (1) to (3), the confirmation of 23:21, their times | given in the authoring session; Owner confirmation needed (C6) |
| Revision report: commands run, T2a, the "221 files", the hashes of the plan and v1→v4 diff files, "version-1 row uncommitted" | no transcript; commands or files not among mine (C5) |
| T2a; T2b at Pha 4; the T5 `git log -1` step; the commit state of the plan and the protocol | the commands are not among mine; T2b is the Owner's declaration |
| Seal status, unlock log, traversal scope of P3-D3 | outside my sources (OD-P3-89); stay NOT VERIFIED |
| Provenance of the unchanged text (§14, §16 label, §19.5, §19.12 against the step draft, the design draft and the methodology note) | not re-compared; no hunk touches those texts (only the labels in §27.1 changed) |
| How the approval check, the manifest and the reasons will be implemented | no code exists or was run; text reading only; tests belong to the STEP 3.2 and STEP 3.3 contracts |
| Library behaviour, DEC texts beyond the Desktop copy, the DEC-060 key content, data, Holdout | not in scope or forbidden; nothing was run |

Deviations from the prompt, reported and not used: (1) the output of `git show 5837e78…:…protocol-phase-3.md \| diff -u - …protocol-phase-3.md` was redirected to a file in the session scratchpad (outside the repository) so that it could be read; the command and its paths are those of the prompt; no other file was written outside this addendum; (2) text searches and counts with `grep`, `awk`, `sort`, `uniq`, `comm`, `cut`, `sed`, `tail`, `od` and `wc` on the exactly named files only, including a search of the protocol for the string `evidence.json` (C3); (3) a first byte-pattern search failed inside the output filter for three patterns and was re-run with the system `grep`; no file content differed; (4) the addendum was appended with an edit that replaces the last line by itself plus the new section, and the result is checked by the three head hashes in the closing message.

### C8. Verdict on version 4

**PASS WITH CONDITIONS.**

- S-01 and S-03 are resolved; S-02 is resolved as a decision to be applied at the approval row. No new MATERIAL finding; four NON-MATERIAL findings T-01 to T-04, of which T-01 touches the fail-closed text of §19.10 and T-02 the reading of OD-P3-100 (1). F-01 and F-02 and R-01 to R-08 stay resolved and intact.
- MATERIAL findings open across the review, the first re-check, the second re-check and this re-check: none other than F-03.
- F-03 (P3-D3) stays open for the Owner's decision at AG-5 (OD-P3-99, UD-68); this re-check does not decide or lower it. C5 stays OPEN (UD-67), T7 stays FAIL.
- Contract T8 ("review without open material finding", contract §D) stays BLOCKED, and F-03 is the only finding that holds it. T8 needs the review report, with its three addenda, to hold no open MATERIAL finding; that needs the Owner's disposition of F-03 at AG-5, recorded in an `OD-P3-n` row (OD-P3-78, OD-P3-99, UD-68); UD-68 names the evidence as "the Pha 4 independent review, and any Owner-authorized seal check, never alone (OD-P3-89)". No other finding of the review or of the re-checks blocks it.
- Under OD-P3-102 (2), T-01 to T-04 are NON-MATERIAL, so they are recorded in the approval row and no version 5 is made for them, unless the Owner decides otherwise.
- This verdict is not an approval of version 4; the approval is the Owner's (UD-72).

Conditions:
1. The Owner confirms the items listed in C6 as given in the authoring session.
2. The approval row of version 4 records T-01 to T-04 (with the reading the Owner gives to item 2 for a `RUN: <run_id>` row and to OD-P3-100 (1) beside OD-P3-102 (1)), or the Owner decides to settle them in a version 5 with its own re-check.
3. The approval row carries the SHA-256 of the file (UD-72) and cites this report by its total line count and SHA-256 and the earlier parts of C6 (OD-P3-102 (3)); the Owner commits that version; T5 runs for the version in force (C2) and its register row is written.
4. Still open before AG-5: C5 and P3-D3 (UD-67, UD-68); T7 FAIL; T8 BLOCKED; UD-63 (three cases, STEP 3.2 contract BLOCKED); UD-69, UD-70, UD-71; UD-72; UD-73 (blocks nothing in PHASE 3); T2b at Pha 4 (the Owner's declaration); T2a; T5; the deviation P4-D1; the closure record.

Unresolved questions: (1) Which reading of "committed before the run" applies to a `RUN: <run_id>` row (T-01)? (2) Record T-01 to T-04 in the approval row, or settle them in a version 5 (OD-P3-102 (2))? (3) Does the Owner confirm the decisions of C6, including the 23:21 confirmation?
