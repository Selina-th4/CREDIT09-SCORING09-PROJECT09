# STEP 3.1 — Subject S-b: re-check 1 (full report, outside the repository)

- **Subject:** S-b, the outputs of STEP 3.1. This round re-checks only SB-1 and the changes since the initial review.
- **Round:** re-check 1, the first ordinary targeted re-check under OD-P3-107 item (1), held in a fresh session on
  2026-10-24 (from about 00:06 +07). The reviewer wrote none of the files read and did not hold the initial review.
- **HEAD:** `a511281ed388e230a5308680c8c993aea9892d35`, at the start and before the report files were written.
- **Report form:** option C (Owner decision of 2026-10-23, 22:16 +07): this full report outside the repository, and
  `recheck-1-official-version-draft.md` beside it for `plans/reports/` after the Owner accepts it.

## 1. Result

**SB-1: RESOLVED** (reported under OD-P3-107 item (5); not closed: only the Owner closes it under item (4); its
classification MATERIAL and its rule-4 mark are unchanged by this report).

| Classification | New findings | IDs |
|---|---|---|
| MATERIAL | 0 | — |
| NON-MATERIAL | 0 | — |
| OBSERVATION | 3 | SB-9, SB-10, SB-11 |
| Rule-4 | 0 | — |

No finding of the kind of OD-P3-107 item (3) (unauthorized access, data leakage, the Holdout, a breach of scope) was
raised, and the re-check was not stopped. This report proposes no change to any recorded gate result.

## 2. Identity of the change and of the subject (prompt §1)

| Check | Result | Expected | Status |
|---|---|---|---|
| `git rev-parse HEAD` | `a511281ed388e230a5308680c8c993aea9892d35` | — | recorded |
| `git log --oneline 618bcf3c..HEAD` | one commit, `a511281`, subject shown as "docs: record the independent review of the intake outputs and the own..." (cut by the host's shell wrapper; the rest was not displayed and is not restated here) | exactly one commit | EQUAL |
| `git diff --stat 618bcf3c HEAD` | one file, `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md`, lines added only, none removed | the journal only | EQUAL |
| `initial-review-report.md` | `28ff59f307cdb76781ba69c38c1a5a9dcddba3347b43f2075e6694b54bdf20f9` | same | EQUAL |
| `official-version-draft.md` | `cba5f57f4aab3cc474912be23a946bb22157a880a63fb36ffc73dd5e47c43ea9` | same | EQUAL |
| `scripts/phase3_intake.py` | `e8bdc309a7c0268f19216f3c0377c5c3a388de76e6566f29fd4ec8cad017bbc2` | initial report §2 | EQUAL |
| `tests/test_phase3_intake.py` | `f4777d43f7f59ad6730bb3fa9c124d90a77b4ed703f29b8373a3e45a34852550` | initial report §2 | EQUAL |
| `docs/evidence/17-phase-3-intake/evidence.json` | `d72595f89ec7f2edb4da19a8cdd7781a967bac79c984c142de3b28ceb3ca1c87` | initial report §2 | EQUAL |
| `docs/17-phase-3-intake.md` | `dbdc2fda23aedc3bf0cf985bdfa91299b614d4d9fd04bcb1cb5efe8a7c7b8bc8` | initial report §2 | EQUAL |
| `git status --porcelain --` (the four subject files) | `??` for each | as at the initial review | EQUAL |
| `git status --porcelain --` (journal, contract, PHASE 3 plan) | no output | clean | EQUAL |
| contract `execution-contract-step-3-1.md` | `bf8406c80d0fca45d9004b608f6f240ac09882ca04a5abe7f2eea132feaa23f1` | initial report §6 | EQUAL (unchanged) |
| PHASE 3 plan `execution-plan-phase-3.md` | `e55704b0a9ba11e25f043e4f1353ab287904ea131bb5c284f2313c2bc360888d` | initial report §6 | EQUAL (unchanged) |
| journal `nhat-ky-thuc-thi.md` | `d25890e9e5b0de16c12ea17b62ef6627dc572468d932b12670f812b41a609fdd` | differs from the initial report's value by the appended entry | expected |

The change since the initial review is the one entry "2026-10-23 — STEP 3.1: the initial review of S-b and the Owner's
determinations", `nhat-ky-thuc-thi.md:2758-2823`. No difference from the expected state was found.

## 3. SB-1 (prompt §2 item 1)

### 3.1 The question

SB-1 (`initial-review-report.md:50`): the Owner's finding recorded in `OD31-19` does not address the word "avoid" of
`OD-P3-113` item (4), although the outcome under the original text was known before the amendment (the
positive-class fact unverifiable from the frozen contract, I2 BLOCKED, the run stopped). Recommendation: the Owner
records an explicit determination of whether "avoid" in `OD-P3-113` item (4) and in `OD31-22` covers a result that was
foreseeable before the run, with option (2) of §4.3 of `ag1-proposal-final-draft-01.md` in view, and states the event
in the PHASE 3 report.

### 3.2 What the entry records (`nhat-ky-thuc-thi.md:2784-2798`)

Direction A chosen; direction B ("avoid" covers a result foreseeable before the run) named and not chosen. Reading:
to "avoid the result of a gate" is to change a rule so that a gate does not return a FAIL or BLOCKED that the evidence
about what the gate checks (the data, the inputs) would return. Application: the foreseeable BLOCKED came from the
wording of A.2, which required a fact that no field of the frozen contract can hold; `OD31-19` replaced an unusable
source by a check on the data that can FAIL and kept every check of the frozen contract; so `OD31-19` did not avoid
the result of I2. Acknowledged: (a) the outcome was foreseeable, as the Pha 1 records and option (2) show; (b) D-B was
decided while D-K was read broadly; (c) the `OD31-19` finding did not address "avoid". Disclosure in the PHASE 3 report
and the thesis limitations, in addition to the resolution and not in place of it.

### 3.3 Assessment

1. **The defect SB-1 named is cured.** The record now addresses "avoid" for both rules SB-1 names
   (`nhat-ky-thuc-thi.md:2786-2788`), and acknowledgment (c) states that the `OD31-19` finding did not
   (`:2795-2796`).
2. **The question is answered, not set aside.** The determination says that foreseeability alone does not make an
   amendment an avoidance; the test is whether the FAIL or BLOCKED would be returned by the evidence about what the
   gate checks. The alternative (direction B) is named and rejected (`:2784-2788`).
3. **Option (2) is in view.** Acknowledgment (a) states the foreseeable outcome and cites option (2) (`:2793-2794`);
   option (2) itself says the fact "cannot be verified" from the frozen contract and that I2 is then BLOCKED
   (`ag1-proposal-final-draft-01.md:108-110`).
4. **The application rests on the records.** The frozen contract records `TARGET` as the label and states no
   positive class (`pha1-reads-record.md:186-187`; `pha1-safety-proofs-and-ag1-package.md:148`;
   `ag1-proposal-final-draft-01.md:95-97`). Under the original text the BLOCKED followed from the source restriction of
   A.2 and I2 (`execution-contract-step-3-1.md:116-117`, `:347`) and the contract's definition of BLOCKED as missing
   evidence (`:370`), not from anything the inputs show about the positive class. The replacement has a FAIL path, as
   `OD31-19` requires (`:760`), and the code and tests show it: `scripts/phase3_intake.py:695-704` (VERIFIED only with
   no missing value and exactly the two class values), `:1218-1222` (otherwise I2 FAIL and the run stops);
   `tests/test_phase3_intake.py:426-441` (CONTRADICTED on a missing value, a third value or a single class; a run with
   such a `TARGET` exits with I2 FAIL). Evidence 17 records the fact's source as not a field of the frozen contract
   (`evidence.json:398-402`) and I2 PASS at the run (`:233-236`).
5. **The reading is within what the text admits.** Neither `OD-P3-113` item (4) (`execution-plan-phase-3.md:594`)
   nor `OD31-22` (`execution-contract-step-3-1.md:763`) defines "avoid"; the initial review left the reading to the
   Owner. The reading is consistent with the scope of D-K stated at 17:49, under which an amendment not aimed at the
   result of any gate is not barred (`nhat-ky-thuc-thi.md:2492-2496`; `execution-plan-phase-3.md:594`, item (6)). It
   leaves the other limb of item (4) (no relaxation of a control on the Holdout, leakage or stop conditions) and every
   other clause unchanged; the contract and the plan are byte-identical to the initial review (§2).
6. **The rule-4 concern (false PASS) is answered.** SB-1 was marked rule-4 because the I2 PASS on this fact rested on
   an amendment whose conformity with item (4) the record left open. With the determination, the PASS rests on an
   amendment that the Owner has found, under a stated reading and with the adverse facts acknowledged, not to avoid a
   result; the PASS came from a check that could FAIL on the data. The substance of the fact was not in doubt at the
   initial review (`official-version-draft.md:32`).
7. **The disclosure does not replace the resolution** (`nhat-ky-thuc-thi.md:2797-2798`), as OD-P3-107 item (7)
   requires for a rule-4 finding (`execution-plan-phase-3.md:583`).

### 3.4 Result and its limits

**SB-1 is resolved.** Limits:
- This is a report under item (5), not a closure. The Owner closes SB-1 under item (4).
- The disclosure in the PHASE 3 report and in the thesis is a recorded commitment; it can be checked only when those
  documents exist.
- The result does not validate the decisions D-B of 04:21 and about 04:33 +07; `OD31-19` states that it does not
  (`execution-contract-step-3-1.md:760`), and acknowledgment (b) records the D-K reading of that time.
- SB-9, SB-10 and SB-11 (§7) concern the wording and the scope of the entry; none keeps SB-1 open.

## 4. Handling of a rule-4 finding (prompt §2 item 2; OD-P3-107 items (4) to (7))

| Requirement | Entry | Result |
|---|---|---|
| Not lowered; mark not removed (items (4), (5)) | No downgrade, no mark removal, no classification change; "The re-check reports SB-1 resolved or not resolved; only the Owner closes it" (`:2814-2816`) | met |
| Not deferred to a later amendment or STEP contract (item (7)) | SB-1 is answered in the entry itself (`:2784-2798`) | met |
| Not a thesis limitation in place of resolution (item (7)) | "in addition to the resolution of SB-1 and not in place of it" (`:2797-2798`) | met |
| Not handled under item (7) while open | SB-1 is item 2; the item (7) handling (items 3 and 5) covers SB-2, SB-3 and SB-4 only | met |
| Work limited while open (item (6)) | "work on STEP 3.1 is limited to resolving SB-1 ... AG-3 is not proposed and the STEP files are not committed" (`:2816-2817`) | met; wording narrower than item (6): SB-11 |
| Re-check within the ordinary rounds (item (1)) | "the first of the two ordinary re-checks", ordered at 23:47 and committed before this re-check (`:2814-2815`; `a511281`) | met |

## 5. Gate results and rules (prompt §2 item 3)

- **Recorded gate results.** Not changed in text or in effect. The entry states that I2 and I7 stay PASS as `OD31-24`
  records them (`:2819-2821`); its SB-8 item confirms I7 PASS recorded once at 22:28 (`:2804-2805`), consistent with
  `execution-contract-step-3-1.md:765`; its SB-2 item keeps evidence 17 and `docs/17` unedited (`:2808-2809`); the four
  subject files are byte-identical (§2).
- **Rules of the contract and of the PHASE 3 plan.** Not amended in text: the commit changes only the journal, by
  addition; the contract and the plan digests are unchanged (§2). Not amended in effect: the SB-1 reading fixes the
  meaning of a word that neither rule defines, a choice the initial review left to the Owner, and touches no other
  clause (its general scope: SB-10); the SB-3 classification and the SB-8 reason concern records, not rules; the
  restated work limit does not alter item (6), which applies by its own terms (SB-11).

## 6. Other parts of the entry (prompt §2 item 4)

| Finding | Initial report recommends | Entry | Recorded as recommended |
|---|---|---|---|
| SB-2 | The Pha 4 closure record and the PHASE 3 report state the final result of every gate and part with its source and say the gate table and notes of evidence 17 are the run-time snapshot; no edit of evidence 17 or `docs/17` (`initial-review-report.md:51`) | Item 5: the same, both destinations, both files not edited (`:2806-2809`) | yes |
| SB-3 | The Owner states the classification of the 04:23 read before AG-3 (`:52`) | Item 3: a procedural deviation; does not affect data protection; `OD31-18` covers the later reads (`:2799-2800`) | yes |
| SB-4 | The closure record lists the implementer's records with their final SHA-256 and names the known gaps beside the §G.2 statement (`:53`) | Item 5: the same, carried to the Pha 4 closure record and the PHASE 3 report (`:2806-2810`) | yes |
| SB-8 | The journal adds the reason of the 22:16 note and what was completed before 22:28 (`:57`) | Item 4: the reason (hash-pin level not yet checked with the Owner's own means; the 22:06 commands written by the implementer) and the Owner's own check of about 22:25 (`:2801-2805`) | yes |

Item 1 and the re-check order hold nothing on SB-2, SB-3, SB-4 or SB-8.

## 7. New findings (changes since the initial review only)

| ID | Class | Rule-4 | Finding | Evidence (file:line) | Recommendation |
|---|---|---|---|---|---|
| SB-9 | OBSERVATION | no | The application of the SB-1 reading uses two words the records do not carry. (i) The reading names "the data, the inputs" as the evidence; the application states only that the BLOCKED "was not a conclusion about the data", while the frozen contract is one of the three handed-off inputs and was the only source A.2 allowed. (ii) The application says no field of the frozen contract "can hold" the fact; the records say no field "states" it and that the frozen contract has no description field. Neither changes the outcome: the frozen contract's silence is not evidence for or against the positive class, so under the reading the BLOCKED comes from the source restriction, not from what the inputs show; and a frozen, pinned input that does not state the fact gives the same foreseeable BLOCKED whether or not a field could hold it. | `nhat-ky-thuc-thi.md:2786-2792`; `execution-contract-step-3-1.md:112-117`, `:347`, `:370`; `pha1-reads-record.md:186-187`; `pha1-safety-proofs-and-ag1-package.md:148-149`; `ag1-proposal-final-draft-01.md:95-97`, `:108-110`; `evidence.json:398-402` | None for SB-1. When the event is stated in the PHASE 3 report and the thesis, use the records' wording ("states no positive class") and say why the frozen contract's silence is not evidence about the positive class. |
| SB-10 | OBSERVATION | no | The reading is stated generally, for `OD-P3-113` item (4) and `OD31-22`, not only for `OD31-19`, and is recorded only in the journal; the rows it reads carry no reference to it. The two features on which the application relies (the replacement is a check on the data that can FAIL; no check of the frozen contract is removed) belong to the application, not to the reading, so a later amendment under `OD-P3-113` in STEP 3.1 could be measured against the reading alone. Not rule-4: no recorded result depends on it; a later amendment needs its own written decision and its own finding under item (4); the other limb of item (4) is unchanged. | `nhat-ky-thuc-thi.md:2786-2792`; `execution-plan-phase-3.md:594` (items (1), (4), (6)); `execution-contract-step-3-1.md:763` | If another amendment under `OD-P3-113` is proposed in STEP 3.1, the Owner states in its finding whether this reading applies and whether the two features of the application are conditions of it. |
| SB-11 | OBSERVATION | no | The entry restates the limit of OD-P3-107 item (6) as "work on STEP 3.1 is limited to resolving SB-1"; item (6) limits PHASE 3 work while a rule-4 finding is open. Item (6) applies by its own terms and the entry amends no rule, so nothing changes; a reader of the entry alone could take PHASE 3 work outside STEP 3.1 to be unaffected. | `nhat-ky-thuc-thi.md:2816-2817`, `:2819-2821`; `execution-plan-phase-3.md:583` (item (6)) | A later entry on SB-1 (its closure or otherwise) states the limit as item (6) words it. |

## 8. Sources read

| Source | SHA-256 | Authority | Part read |
|---|---|---|---|
| `~/CREDIT09-local-drafts/step31-review-s-b/initial-review-report.md` | `28ff59f307cdb76781ba69c38c1a5a9dcddba3347b43f2075e6694b54bdf20f9` | review report (draft, outside the repository) | whole |
| `~/CREDIT09-local-drafts/step31-review-s-b/official-version-draft.md` | `cba5f57f4aab3cc474912be23a946bb22157a880a63fb36ffc73dd5e47c43ea9` | review report (draft) | whole |
| `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` | `d25890e9e5b0de16c12ea17b62ef6627dc572468d932b12670f812b41a609fdd` | journal, committed; entries recorded by the Owner | the diff of `a511281`; lines 2490-2501, 2590-2614, 2758-2823; headings of the 2026-10-23 entries |
| `plans/260925-roadmap-phase-0-10/execution-contract-step-3-1.md` | `bf8406c80d0fca45d9004b608f6f240ac09882ca04a5abe7f2eea132feaa23f1` | authoritative, committed | the `grep -n` lines (status lines 3-9, 117, 336, 347, 457, `OD31-17` to `OD31-24` at 758-765); lines 108-127, 334-373 |
| `plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md` | `e55704b0a9ba11e25f043e4f1353ab287904ea131bb5c284f2313c2bc360888d` | authoritative, committed | lines 59-88 (§3); line 583 (`OD-P3-107`); line 594 (`OD-P3-113`); the other `grep -n` lines (deviation D4) |
| `scripts/phase3_intake.py` | `e8bdc309a7c0268f19216f3c0377c5c3a388de76e6566f29fd4ec8cad017bbc2` | subject | lines 695-704, 1218-1222 |
| `tests/test_phase3_intake.py` | `f4777d43f7f59ad6730bb3fa9c124d90a77b4ed703f29b8373a3e45a34852550` | subject | lines 426-441 |
| `docs/evidence/17-phase-3-intake/evidence.json` | `d72595f89ec7f2edb4da19a8cdd7781a967bac79c984c142de3b28ceb3ca1c87` | subject | lines 233-236, 398-402 |
| `docs/17-phase-3-intake.md` | `dbdc2fda23aedc3bf0cf985bdfa91299b614d4d9fd04bcb1cb5efe8a7c7b8bc8` | subject | SHA-256 only |
| `~/CREDIT09-local-drafts/step31-execution/pha1-reads-record.md` | `0ab6470d67ba350d411a75cc2a816e08c3cfc2525af20b8598d06c4e5c51d028` | implementer's record (draft) | lines 170-199, 310-329 |
| `~/CREDIT09-local-drafts/step31-execution/pha1-safety-proofs-and-ag1-package.md` | `de1b3a6da2c0374a5d57427c10673854c3efde9f6756f28af70af64ff4aeef29` | implementer's draft | lines 140-154 |
| `~/CREDIT09-local-drafts/step31-execution/ag1-package-draft-02.md` | `8dc9d9ed7de88bfe12e473276ac3321e15eb3d385d813009e01d7e69715113b2` | implementer's draft | lines 30-44 |
| `~/CREDIT09-local-drafts/step31-execution/ag1-proposal-final-draft-01.md` | `4ea134fbec4e3ed80023570ec492fa00d35a539f3b47b882982f3f2a9d0f2b36` | implementer's draft | lines 85-119 |

The four implementer drafts have the same SHA-256 as at the initial review.

## 9. Commands run

1. `cd <repository> && git rev-parse HEAD && echo "---" && git --no-pager log --oneline 618bcf3c7925bd294c8314bc9b83acc8df003adb..HEAD && echo "---" && git --no-pager diff --stat 618bcf3c7925bd294c8314bc9b83acc8df003adb HEAD`.
2. `shasum -a 256` on the two initial-review files and the four subject files.
3. `cd <repository> && git --no-pager diff 618bcf3c7925bd294c8314bc9b83acc8df003adb HEAD -- plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md`.
4. `cd <repository> && shasum -a 256` on the journal, the contract and the PHASE 3 plan `&& git status --porcelain --`
   on those three files and the four subject files `&& echo "---" && grep -n '^### 2026-10-23'` on the journal.
5. Proposed and refused by the Owner, not run: a print of journal lines 2758-2830 through `sed -n`, `cat -n`, `sed`,
   `head` and `awk` (deviation D2).
6. `grep -n -E 'OD-P3-107|OD-P3-113|^## 3|^### 16\.8|^## 16|rule 4|Rule 4'` on the PHASE 3 plan.
7. `grep -n -E 'OD31-1[7-9]|OD31-2[0-4]|^\*\*Status|^Status|A\.2|positive class|D-K|D-B|\| I2 '` on the contract.
8. `shasum -a 256` on the four implementer drafts.
9. `test -e` on the two output files, each followed by `echo "...=$?"` (both absent).
10. `git -C <repository> rev-parse HEAD` before writing.
11. After writing: `shasum -a 256` on the two output files and on the two initial-review files.

Reads with the Read tool (offset and limit): the ranges of §8.

## 10. Deviations from prompt §3 and §4

**Deviations from §3 (all read-only, nothing written in the repository):**
- D1. Shell forms outside the list: `cd <repository> &&` prefixes, `echo` separators, `echo "...=$?"` after `test -e`,
  and `git -C <repository>` in place of `cd`. No read or write effect.
- D2. A command printing journal lines 2758-2830 through `sed -n | cat -n | sed | head` and `awk` was proposed; the Owner
  refused it and directed at about 00:13 +07: no `awk`, `cat`, `head` or pipe; read with the Read tool (offset and
  limit) or with `sed -n '2758,2830p'` on the journal alone. It did not run. Every later read followed the direction.
- D3. Reads were made with the Read tool instead of `sed -n`: the two initial-review files (whole) before the
  Owner's direction, then the ranges of §8 under it.
- D4. The `grep -n -E` on the PHASE 3 plan printed, besides §3, `OD-P3-107` and `OD-P3-113`, the whole table rows that
  mention `OD-P3-107` or rule 4: `OD-P3-29` (line 455), `OD-P3-108` (584), `OD-P3-111` (587) and `OD-P3-112` (588).
  They concern the review procedure; no finding of this report relies on them.
- D5. The output of `git --no-pager diff` and of `git log --oneline` was reformatted by the host's shell wrapper (a hook
  routes commands through `rtk`). The text of the entry was confirmed with the Read tool on the journal.
- D6. The `grep -n '^### 2026-10-23'` on the journal also printed the headings of the 2026-10-23 entries on subject S-a
  (the STEP 3.1 contract). Headings only.

**Deviations from §4:** none. Not read, opened, searched, hashed or run: `docs/evidence/09-holdout-seal/`,
`docs/evidence/13-pos-card-aggregation/`, `docs/evidence/16-phase-2-handoff/evidence.json`,
`docs/evidence/15-quality-leakage-audit/threshold/` or any DEC-060 value, `data/`, `artifacts/`, any Holdout or sealed
file, `docs/quyet-dinh-da-chot.md` or any copy, the forbidden folders of `~/CREDIT09-local-drafts/`, the Owner-only
records or folders, session transcripts, shell history, `.venv`, any file under `src/`. No script, test, `access_scan`
or repository code was run. Nothing was staged, committed or pushed; no repository file and neither initial-review file
was changed.

**Note.** The context that the host supplied at the start of the session held a `git status` snapshot of the working
tree (file names only). It was not a command of this re-check, and no file it named outside §3 was opened.

## 11. Limits and open points

- SB-1 is reported resolved; it stays open until the Owner closes it.
- SB-1 concerns the word "avoid". The other limb of `OD-P3-113` item (4) and the procedure of items (1) to (3) for
  `OD31-19` were not part of SB-1 and were not re-examined.
- Not assessed (outside prompt §2 item 4): OD-P3-107 item (7) names as destinations of a NON-MATERIAL finding "the next
  required amendment, a named STEP contract, or a thesis limitation". The entry carries SB-2 and SB-4 to the Pha 4
  closure record and the PHASE 3 report, as the initial report recommended, and states no destination for SB-3.
  Whether that fits item (7) is for the Owner.
- The disclosure of item 2 of the entry can be checked only when the PHASE 3 report and the thesis exist.
