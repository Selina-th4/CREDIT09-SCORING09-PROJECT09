# STEP 3.1 Execution Plan — Handoff intake and evidence (APPROVED AT AG-0 on 2026-10-23)

**Status:** `[APPROVED AT AG-0 — 2026-10-23, 01:38 +07; Pha 0 and Pha 1 allowed; no Development read before AG-1]`; approved at AG-0 as candidate r23 (SHA-256 `a37990d2c8788feb3290de976bb8c9c43d45aa0ee33865b7e440d326af0e0724`), with only this status line changed at AG-0; candidate r23, the candidate for AG-0, written outside the repository on 2026-10-23 with
`execution-contract-candidate-r23.md`, under the Owner's decision D3 of 2026-10-23 under OD-P3-111 item (2)(a) as extended by
OD-P3-112, after the second re-check of S-a (SA-30 and SA-31 applied; closures and the end of the stop recorded). Derived from
`step31-draft-r22/execution-plan-candidate-r22.md` (SHA-256 `62a0f8625120d21a1905dd4c3fd0eeecaa33232a29525675811f8a94b6a843e1`,
kept unchanged), before it from `step31-draft-r21/execution-plan-candidate-r21.md` (SHA-256 `6f22e9fbc0401d3452bfaca358127a6ff2eb077bdf2c659fd9c544423ea68424`,
kept unchanged), before it from `step31-draft-r20/execution-plan-candidate-r20.md` (SHA-256 `dc4a318d8242814da39fb8b93620d96df2469c26740d4f7ec2deade32eb60ef9`,
kept unchanged), before it from `step31-draft-r19/execution-plan-candidate-r19.md` (SHA-256
`a41cf9be6b98fd76389d01c41daba015e0f3e78cab35ee4fa5d4e591194491a9`, kept unchanged), and before it from
`step31-draft-r18/execution-plan-candidate-r18.md` (SHA-256
`812e011ebaf784199420a79b32fbf42a565b55a024c6dbc6b83a986ff8ee07a4`, kept unchanged), derived in turn from r17 and from
`step31-draft-r7/execution-plan-step-3-1.md` (SHA-256
`81b802e2143f7372eec43561704ca460a36de222358c68a30397c71ee08c34cd`, kept unchanged). OD-P3-107 to OD-P3-110 are in effect (OD-P3-109 `a47f45c`, OD-P3-110 `36437ce`); OD-P3-111 (`48ca568`) and OD-P3-112 (`2427ac8c`) governed the stop on subject S-a, which ended by the Owner's decision D4 of 2026-10-23. No Pha starts before AG-0. Decision status: contract §0; blockers: contract §U. I11
follows the contract §D and §E (U-20 decided).

## 1. Preconditions

As in the contract §B, items 1 to 9. OD-P3-109 and OD-P3-110 are committed (`a47f45c`, `36437ce`), and the wordings W1 to W10 were
approved on 2026-10-22. Pha 0 starts only after AG-0, which also needs the Owner's written confirmation that DEC-055 (a) covers the byte-only SHA-256 of R-D8 (contract §C and U-22; P4). Pha 2, the only Development read,
starts only after AG-1.

## 2. Order

Review of S-a (contract §H: one initial
review and at most two ordinary re-checks, each in a fresh session) → AG-0 → Pha 0 preflight → Pha 1 code and
synthetic tests → AG-1 → Pha 2: S-1 immediately before the run (without it, the run does not start) → Development run, launched by the Owner, and evidence → S-1 immediately after
the run → the Owner's J-2 comparison → AG-2 → Pha 3 review of S-b → AG-3 → commit proposal → Pha 4 closure record →
AG-4 → commit proposal.

## 3. Pha detail

### Pha 0 — Preflight (read-only)

| Item | Content |
|---|---|
| Actions | (1) protocol SHA-256 equals the latest register row `d7fdef97…96e4`; (2) `git rev-parse HEAD`, `git rev-parse --verify 48ca568^{commit}` (the full ID of the OD-P3-111 commit, P7) and `git status --porcelain` on the exact files of the contract §F, from its git table only; (3) code-unused check for `OD31-` and the next `OD-P3-n` in the plan, the protocol, the STEP files and the journal, without the decision record or its Desktop copy (OD45-PATH (a)); (4) the Owner runs the seal check of the contract §G.1 (S-1 to S-3) and reports the values; the implementer does not run them; (5) the items of the STEP 3.1 permission table (contract §F.1) confirmed as granted at AG-0, item by item; (6) the governance counts unchanged (`git diff --quiet HEAD -- docs/00-pham-vi-du-an.md`); (7) the Owner confirms that the Owner-only folder exists, outside the repository and outside the implementer's records folder; its path reaches the script only as a command-line argument, never logged and never stored in the repository (FOLDER-PATH) |
| Output | Pha 0 record outside the repository |
| Stop | any mismatch, a used code, a missing seal check |

### Pha 1 — Code and synthetic tests (no Development read)

| Item | Content |
|---|---|
| Actions | write `scripts/phase3_intake.py`: the allow-listed open function C-2; gates I1–I12, I12 in two parts (I12-a, I12-b) under OD-P3-109; the evidence writer with the EV17-WRITE method; the `docs/17` renderer; the validate mode; one top-level guard that sets the exit code under the contract §D and §Q (P1, E1, no help option in the run mode; the interface cases and U17-MODES of the contract §Q). Write `tests/test_phase3_intake.py` with synthetic data only: the cases of the r7 plan (contract §G of the revision-5 draft, not read for r17; identifier duplicate, missing, outside-membership, size and hash mismatch; lineage pass, fail and unverifiable; binary-predictor record present and absent; an open outside the allow-list raises; UD-63 occurrence counting for A.14, descriptive only) and the exit-code cases of the contract §Q; the I8 allow-list cases of the contract §D: a count field, an unrounded share, a per-category count, a category-band count or a share-class field in evidence 17 makes I8 FAIL; the A.10 schema-check case (P9): a record content that fails its schema makes the generator write nothing and report I12-a BLOCKED; the open-record cases (P10): the open record never holds the folder argument, or a hash, for a write-open of an Owner-only record, and neither the evidence 17 nor the `docs/17` of the synthetic run holds the synthetic folder argument (SA-31). The A.10 and A.14 generators write only to the Owner-only records (C-4; U-10 option (c)), with the content of U-11 (the four fields; no hash computed by the script; no salt). UD-19 option (a). C-2 as a positive allow-list with no STEP 2.2 §L marker or gated name. Code is read only within the granted R-C items; the R-C1 read checks the Q-N1 conditions of contract A.5, and until it passes Q-N1 compliance is UNVERIFIED and the Pha 2 run BLOCKED. Static scan C-3. Write the §E proof of each test and run (OD-P3-3: invocation, imports, fixtures and execution path) |
| Output | code, tests and proofs in the working tree; nothing committed |
| Gate | AG-1: the Owner accepts the proofs and the static and allow-list results |

### Pha 2 — Development run and evidence

| Item | Content |
|---|---|
| Actions | no C-7 (D4); run every node ID of `tests/test_phase3_intake.py`, each after its accepted safety proof; `tests/test_regression.py` is not in the run scope of STEP 3.1 and is not run (U-20); no full suite (OD-P3-3); the Owner runs S-1 immediately before the run; if it fails or is missing, the run does not start, I9 is FAIL or BLOCKED respectively, and the finding goes to the Owner; the Owner launches `scripts/phase3_intake.py` once on Development in the Owner's own terminal outside the Claude application, with history saving off for that session, which the Owner attests (P6), from the exact command that the implementer prepares with the placeholder `<OWNER_FOLDER>`, only with R-D6, R-D7 and R-D8 granted; the command is recorded with the placeholder (contract C-5 and §F "Run"; FOLDER-PATH); `splits.json` only through `load_development`, under the Q-N1 conditions of contract A.5; evidence 09 never opened or parsed by the implementer or the script; the Owner runs S-1 immediately after the run, and a failure stops the STEP with no AG-2; then the Owner reads and compares the three hashes of evidence 09 with the Owner's own means (contract §F.2 item 9, §F.3, J-2); evidence 17 and `docs/17` hold no A.10 or A.14 statistic; the A.10 and A.14 results go only to the Owner-only records, which the implementer never opens; validate-mode re-render (I10). No evidence is written in advance and no gate is recorded as PASS before it is computed |
| Output | evidence 17 and `docs/17`; the open record; gate results I1–I12, with I12 as I12-a and I12-b; the exit code under the contract §D |
| Stop | any FAIL or BLOCKED gate and any stop of the contract §Q, presented to the Owner |
| Gate | AG-2: every gate and part whose evaluation point falls at or before AG-2 is PASS, none PENDING; the Owner's attestation, made without opening the record, that the A.10 Owner-only record exists under its approved name (contract §C); a negative or missing attestation makes I12-a BLOCKED at AG-2, superseding the run's result, and I12-b and I12 BLOCKED (P8); P8 never replaces a FAIL recorded for I12-b (SA-30); I7 is evaluated by the Owner at this review, before the grant (P11) |

### Pha 3 — Review of S-b

| Item | Content |
|---|---|
| Actions | the review of subject S-b (contract §H): one initial review and at most two ordinary targeted re-checks, each in a fresh session; a further re-check only on the Owner's order, recorded with its reason in the journal before it is held (OD-P3-107 item (8); OD-P3-108); stops and pauses as OD-P3-107 items (2), (3) and (5) state; access, leakage, Holdout or scope findings stop the work at once; NON-MATERIAL findings, downgrades, mark removals, decisions not to mark again, continuation decisions and re-check orders are appended to the journal and committed by the Owner before the step they affect; the implementer only drafts entries |
| Output | review report, outside the repository unless the Owner decides otherwise before the review |
| Gate | AG-3, then the commit proposal of the reviewed files |

### Pha 4 — Closure record

| Item | Content |
|---|---|
| Actions | the Owner repeats the seal check (contract §G.1) at closure, after the Pha 0 check and the S-1 checks immediately before and immediately after the run; SC-2 closed (journal, `2ba5d8f`); I12 PASS (without publication, only under OD-P3-110 item (2)); the residual risks of C5, P3-D3 and SC-2 noted for the PHASE 3 report; the journal closure entry is drafted, including the bounded access statement of the contract §G.2; the status lines; the `OD31-n` rows |
| Gate | AG-4 (every gate and part I1 to I12 PASS at its evaluation point, none PENDING; contract §C), then the commit proposal of the closure record |

## 4. Pha, files and commits

| Pha | Repository files changed | Commit |
|---|---|---|
| Pha 0 | none | none |
| Pha 1 | none committed (working tree only) | none |
| Pha 2 | `scripts/phase3_intake.py`, `tests/test_phase3_intake.py`, evidence 17, `docs/17` | after AG-3 |
| Pha 3 | the review report, only if the Owner decides before the review that it enters the repository | after AG-3 |
| Pha 4 | journal closure entry (append), status lines, `OD31-n` rows | after AG-4 |

OD-P3-109 and OD-P3-110 were committed by the Owner on 2026-10-22, each on its own (`a47f45c`, `36437ce`). The contract and this plan
enter the repository after AG-0 in their own commit, approved separately. Journal entries under OD-P3-108 are appended
and committed by the Owner before the step they affect; they are not part of the commits above.

## 5. Effort

1–1.5 working days of work, plus the reviews of S-a and S-b and the Owner gates.
- **Schedule:** scenario A is the baseline (Q4). The r7 window (2026-10-21 to 2026-10-24, holding only if the blockers
  of the contract §U were cleared by about 2026-10-22) is not met: on 2026-10-22 those blockers are still open. The Owner's
  backward plan of 2026-10-22 targets the STEP 3.1 closure around 27–31 October 2026; this is a target, not a commitment.
- **Slip:** a slip is reported with options and their effects; the Owner decides.

## 6. Risks and stop conditions

| Risk | Mitigation |
|---|---|
| A path under `data/sealed/` reached indirectly | allow-list function C-2, static scan C-3, review C-4 |
| Pinned inputs differ from the handoff | I1 stops before any further read |
| The feature table holds a row outside the Development membership | I3 stops; DEC-057, no repair |
| Lineage cannot be verified from the frozen contract | I2 BLOCKED with options (OD-P3-64) |
| `load_development` prints, logs, raises with or writes the Holdout row count | R-C1 at Pha 1; the Pha 2 run BLOCKED and AG-1 not granted; no workaround (contract A.5 (e)); the Owner decides |
| A value from an Owner-only record is published | nothing is published (C-4; U-10); the schema check and stop rule of A.10 item 7; I8 and §Q |
| A test reaches a sealed fixture | §E proof (OD-P3-3); D-70 modules never run |
| A test in the STEP 3.1 scope is BLOCKED or not run | it never helps I11 PASS (L-7); no required test is moved out of the scope (U-20) |
| An Owner-only record leaks through its storage or copies | a folder outside the repository and the records folder; never opened by the implementer; no hash computed by the script; backup by the Owner (U-11) |
| Later artifacts list categories per fold or for the Development set | raised before the STEP 3.2 contract (`privacy-leakage-review-r7.md`, channel 11) |

## 7. Open points before AG-0

See the contract §U (blockers U-1 to U-22, and the list below its table) and §0 (decision status).
