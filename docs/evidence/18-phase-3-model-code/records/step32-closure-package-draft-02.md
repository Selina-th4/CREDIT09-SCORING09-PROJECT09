# STEP 3.2 — Closure package: status lines, copies, seal checks at closure and the closure command sets (draft 02)

**Status:** draft 02, written by the implementer on 2026-10-29 at 15:22 +07 (`date` before the write: 15:22:28), in the
session "Step 3.2 pha 9", under the Owner's messages headed "Owner, 14:39 NGÀY 29/10/2026" (P9-S1 (a): C13 with the
variable `F`; AG4-Q2 (a); AG4-Q4 (a)) and "Owner, 15:16 NGÀY 29/10/2026" (this draft). Draft 01
(`step32-closure-package-draft-01.md`, SHA-256 `5d143935e612e5e010da8e2479301106ccda1cd2c4ff9df33f6c62395fae3cfa`) is kept as written; this draft names the drafts of
revision 02 and the values that follow from them. Nothing here was run by the implementer; nothing was committed or
deleted. The decision it needs, AG4-Q1, is in part B of `decision-sheet-2026-10-29-draft-10.md` (SHA-256
`f0bef05bebfc46a252a5d7ea8d43c99ad331e1c83c74d9e3797c4fda3163d598`).

## 1. The files of the package

| File | Content | SHA-256 |
|---|---|---|
| `execution-contract-step-3-2-closure-rows-draft-02.md` | the contract on `main` with the rows OD32-46 to OD32-50 appended after OD32-45, no other line changed (616 lines) | 8df458d08549d7e544af06787173b550f589a6bcdae8018e1f69c3e56857fa64 |
| `execution-contract-step-3-2-closure-rows-draft-02.diff` | its diff from the contract on `main` (`diff -u --label`; one hunk, five lines added, none removed) | 540b34a4df91d87a5c9fac9f31019e609b033215588bb6e5483aa5b8c89444b1 |
| `execution-contract-step-3-2-closure-rows-draft-02-from-draft-01.diff` | its diff from the rows candidate draft 01 (one hunk: OD32-49 and OD32-50 changed) | 0b5a388da55bb65d384f0749a571f006a95d94f3ca547e935d030f658e2d293a |
| `execution-contract-step-3-2-closure-status-draft-02.md` | the rows candidate draft 02 with the closure status line (line 3) | e95a6b36e89a37a7ec115db7b4bf71476d78293408ff32353c610837b839d874 |
| `execution-contract-step-3-2-closure-status-draft-02.diff` | its diff from the rows candidate draft 02 (one line changed) | 816ce1031c7d6cc6296bea3469877b0fa7f4005671e12c111a1a755d56779477 |
| `execution-contract-step-3-2-closure-status-draft-02-from-draft-01.diff` | its diff from the status candidate draft 01 (the same hunk as the rows) | 9d7cd03cf28205fa74767f7633e552e65058238daf37d487e879d0aff20cf1d3 |
| `execution-plan-step-3-2-closure-status-draft-01.md` | the STEP 3.2 plan on `main` with the closure status line (line 3), unchanged since draft 01 of this package | 2ab6b621a95ce07c672e0323725094b9089e8711603d18f73ebc826b8ef2b2ad |
| `execution-plan-step-3-2-closure-status-draft-01.diff` | its diff from the plan on `main` (one line changed) | 1bdf509f27a98eb899827117c5d5af40c87b2c7aab4614f3b8fcb17c340d4ba0 |
| `journal-entry-step32-closure-draft-02.md` | the closure entry (83 lines), appended to the journal on `main` after one empty line | 7145baa0499433e2ea18595812e240e574081f9ef7c2509e569abd34e4ca2a7c |
| `journal-entry-step32-closure-draft-02-from-draft-01.diff` | its diff from draft 01 (the paragraph "Command records") | 421dfd4e1a66e82b6401c0bf536357999b5a6d81c5e9b8578eb97efe9d7a25bf |

The inputs, on `main` at `9a263c27e0aa79809552fef2d2907a3f4141dbd8`, each taken with `git show main:<exact file>`
and hashed: the contract `745624059a22c72e3dc0e4efc4a08d07b654504da4dc7cbb486e2701db7ce4f1` (611 lines), the STEP 3.2
plan `3457acd575f595cf41cee79aa38a6d1fa2dc588de9e0c9f4f9b055838adfa6bc` (105 lines) and the journal
`f72886a278b2ae1f7a343b9433f1b8e4a65165b77a9246fdaad4558ec4139ae7` (4132 lines). The drafts of revision 02 were made by
`make_closure_drafts_v2.py` (SHA-256 `cd6a583ad1beb3f43964e50611bef447c46a3fdd624b396f6c4d7e9e242e9b1d`) in `step32-execution/`
(R-SCR), from those copies and the drafts of revision 01, each SHA-256 checked first; the candidates of revision 01
were made by `make_closure_candidates_p9.py` (SHA-256 `a65500a3d3f8ddeff936e96664d37cdfedd612131d41c63a6d15855b145dd9ab`),
lost at the restart (OD32-49). The journal after the append, made the same way in the session's temporary folder only
and not kept as a draft, has 4216 lines and the SHA-256
`52ef07269f611c1ad6e7811cfba42636922338eb591149f4fcb8e30bf94beb08`.

## 2. The closure record (§R.1)

**The status lines.** Line 3 of the contract and line 3 of the STEP 3.2 plan; the rest of each line unchanged:

- before: ``**Status:** `[APPROVED AT AG-0 — Owner, 2026-10-26 17:10 +07; OD32-1]`.`` …
- after: ``**Status:** `[APPROVED AT AG-0 — Owner, 2026-10-26 17:10 +07; OD32-1]` `[CLOSED AT AG-4 — Owner, 2026-10-29; OD32-50]`.`` …

**The journal entry.** `journal-entry-step32-closure-draft-02.md`, to be appended to
`plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` after the last entry ("2026-10-27 — STEP 3.2 Pha 3: PV6-14 and
PV6-15 recorded under OD-P3-107 item (7)"), after one empty line, as the STEP 3.1 closure entry of 2026-10-24 is laid
out. Its seal-check paragraph and the M10 line of its table hold the results of Pha 0; they stand only if the Owner
states the same results at closure (§3).

**The copies, for the Owner to delete** (contract §E and §F: the implementer never deletes a copy). The fourteen
folders of `/Users/tranhien/credit09-test-copies/`, as `ls -1` of the root listed them at 02:4x +07 on 2026-10-29:

- `00-synthetic-junitxml`
- `01-4cec8b2328ff`
- `02-1cc56c555b11`
- `03-ef770fba06a9`
- `04-c25af0fd260e`
- `05-1dd8c139d1da`
- `06-011030dee878`
- `07-eb04b8de3c04`
- `08-5c4db9df3e0c`
- `09-72891262662f`
- `10-0127792df4a1`
- `11-9a474728c7e4`
- `12-f4b35a1abe6f`
- `13-9a263c27e0aa`

Whether the copy root itself is removed afterwards is the Owner's choice.

**The outputs of the `rtk` hook (U-9; §G).** The outputs kept under `~/Library/Application Support/rtk/tee/` are
deleted by the Owner when the STEP closes. The implementer has not listed, read or backed up that folder and gives no
command for it.

## 3. The seal checks at closure (M10, last part; §G)

§G: "The Owner runs S-1 to S-3 (STEP 3.1 contract §G.1) at Pha 0 and at closure." The commands are those of §G.1 of
the STEP 3.1 contract, lines 548 to 574, as `decision-sheet-2026-10-26-draft-02.md` O-3 cites them and as the Owner
ran them at Pha 0 and at the STEP 3.1 closure (journal entry of 2026-10-24, "printed from the contract"). §F.1 does not
list the STEP 3.1 contract, so this package does not print them; the Owner runs them (AG4-Q2 (a)).

| Check | Expected result (as at Pha 0, OD32-25) |
|---|---|
| S-1 | exit 0 |
| S-2 | one commit only, the one that created the log in STEP 2.2; no later commit |
| S-3 | `unlock_count = 0 \| events = 0` |

Run in the Owner's own terminal; the three results stated in words, as at Pha 0 and at the STEP 3.1 closure; no output
pasted into the implementer's session (the post-closure note of 2026-10-24). A result other than the expected one is a
stop: set C does not run and the Owner decides.

## 4. The closure command sets (set C)

**Order and its basis.** §R.1 puts the rows of the sheets of Pha 9 "on `main`, in one commit at the next AG gate (…
AG-4 for Pha 9)" and the closure record "on `main`, after M13", taking effect at AG-4; §C row AG-4 gives the closure
record before "the commit proposal of the closure record". The contract does not fix the number of commits. The STEP
3.1 closure, as the journal records it: the AG-3 rows (`6e78c60`), then the code and evidence commits and the review
reports, then one closure commit `7c79cc5` holding the closure entry, the status lines and the row `OD31-26`. As the
Owner decided (AG4-Q4 (a)): two commits on `main`, **C-a** the contract with the rows OD32-46 to OD32-50 only (as the
AG-1 to AG-3 row commits), then **C-b** the closure status lines of the contract and the plan and the journal entry (as
`7c79cc5`, with the rows already in place); the hygiene test before each; each push by the Owner.

**Preconditions.** The Owner has stated the three results of §3 as expected (AG4-Q2 (a)) and answered AG4-Q1; the
implementer has reported the scan of P6-N1 (b) and the backup of the files of this package. The working tree is on
`main` at `9a263c27e0aa79809552fef2d2907a3f4141dbd8`.

**How to run.** In the Owner's terminal, start `/bin/bash` first (the prompt becomes `bash-3.2$`) and run each set in
that shell, one command at a time, in the order of its rows. Each command ends by printing its exit status. Any output
or exit status other than the expected one stops the set before the next command: nothing more is run, and the
implementer and the day's decision sheet are told; no command is run again before the Owner decides. No command holds a
pipe character. `/usr/bin/diff` is named by its full path so that its output does not depend on the `PATH`.

### Set C-a — the rows OD32-46 to OD32-50 on `main`

`P` = `plans/260925-roadmap-phase-0-10/execution-contract-step-3-2.md`;
`D` = `/Users/tranhien/CREDIT09-local-drafts/step32-execution/execution-contract-step-3-2-closure-rows-draft-02.md`.

| # | Command | Expected output | Expected exit |
|---|---|---|---|
| C1 | `cd /Users/tranhien/CREDIT09-SCORING09-PROJECT09 && git rev-parse --abbrev-ref HEAD && git rev-parse HEAD; echo "exit: $?"` | `main`; `9a263c27e0aa79809552fef2d2907a3f4141dbd8` | 0 |
| C2 | `P=plans/260925-roadmap-phase-0-10/execution-contract-step-3-2.md; D=/Users/tranhien/CREDIT09-local-drafts/step32-execution/execution-contract-step-3-2-closure-rows-draft-02.md; shasum -a 256 $P $D; echo "exit: $?"` | `745624059a22c72e3dc0e4efc4a08d07b654504da4dc7cbb486e2701db7ce4f1` ($P); `8df458d08549d7e544af06787173b550f589a6bcdae8018e1f69c3e56857fa64` ($D) | 0 |
| C3 | `/usr/bin/diff $P $D; echo "exit: $?"` | `611a612,616`, then five lines starting with `> `, the rows OD32-46 to OD32-50 in that order; no line starting with `<` | 1 |
| C4 | `cp $D $P && shasum -a 256 $P; echo "exit: $?"` | `8df458d08549d7e544af06787173b550f589a6bcdae8018e1f69c3e56857fa64` ($P) | 0 |
| C5 | `/Users/tranhien/venvs/credit09-py312/bin/python -B -m pytest -q -p no:cacheprovider tests/test_code_hygiene.py; echo "exit: $?"` | `21 passed` | 0 |
| C6 | `git add -- $P; echo "exit: $?"` | no output | 0 |
| C7 | `git diff --cached --name-only; echo "exit: $?"` | `plans/260925-roadmap-phase-0-10/execution-contract-step-3-2.md`, nothing else | 0 |
| C8 | `git diff --cached --numstat; echo "exit: $?"` | `5`, `0`, the contract path | 0 |
| C9 | `git commit -m "docs: record the closure gate decisions as contract rows"; echo "exit: $?"` | `[main <commit>] docs: record the closure gate decisions as contract rows`; `1 file changed, 5 insertions(+)` | 0 |
| C10 | `git rev-parse HEAD && git status --porcelain -- $P; echo "exit: $?"` | the new `main` commit; no status line | 0 |
| C11 | `git push origin main && git ls-remote origin refs/heads/main; echo "exit: $?"` | `9a263c2..<C10 commit, short>  main -> main`; the remote `main` equal to C10 | 0 |

C3 is the plain form of the diff of §1 (one hunk, five added lines, none removed). C5 other than `21 passed` stops the
set before anything is staged; a stop between C4 and C6 leaves the contract changed in the working tree, unstaged, for
the Owner's decision. C8 is git's own count; if it differs from `5 0`, the set stops before the commit.

### Set C-b — the closure status lines and the journal entry on `main`

Run in the same `/bin/bash` shell after the outputs of set C-a have been pasted and recorded. `P` as above;
`D` = `/Users/tranhien/CREDIT09-local-drafts/step32-execution/execution-contract-step-3-2-closure-status-draft-02.md`;
`L` = `plans/260925-roadmap-phase-0-10/execution-plan-step-3-2.md`;
`M` = `/Users/tranhien/CREDIT09-local-drafts/step32-execution/execution-plan-step-3-2-closure-status-draft-01.md`;
`J` = `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md`;
`E` = `/Users/tranhien/CREDIT09-local-drafts/step32-execution/journal-entry-step32-closure-draft-02.md`.

| # | Command | Expected output | Expected exit |
|---|---|---|---|
| C12 | `git rev-parse --abbrev-ref HEAD && git rev-parse HEAD; echo "exit: $?"` | `main`; the C10 commit | 0 |
| C13 | `F=plans/260925-roadmap-phase-0-10; P=$F/execution-contract-step-3-2.md; D=/Users/tranhien/CREDIT09-local-drafts/step32-execution/execution-contract-step-3-2-closure-status-draft-02.md; L=$F/execution-plan-step-3-2.md; M=/Users/tranhien/CREDIT09-local-drafts/step32-execution/execution-plan-step-3-2-closure-status-draft-01.md; J=$F/nhat-ky-thuc-thi.md; E=/Users/tranhien/CREDIT09-local-drafts/step32-execution/journal-entry-step32-closure-draft-02.md; shasum -a 256 $P $D $L $M $J $E; echo "exit: $?"` | `8df458d08549d7e544af06787173b550f589a6bcdae8018e1f69c3e56857fa64` ($P); `e95a6b36e89a37a7ec115db7b4bf71476d78293408ff32353c610837b839d874` ($D); `3457acd575f595cf41cee79aa38a6d1fa2dc588de9e0c9f4f9b055838adfa6bc` ($L); `2ab6b621a95ce07c672e0323725094b9089e8711603d18f73ebc826b8ef2b2ad` ($M); `f72886a278b2ae1f7a343b9433f1b8e4a65165b77a9246fdaad4558ec4139ae7` ($J); `7145baa0499433e2ea18595812e240e574081f9ef7c2509e569abd34e4ca2a7c` ($E) | 0 |
| C14 | `grep -c -F "### 2026-10-29 — STEP 3.2: closure record" $J; echo "exit: $?"` | `0` (the heading is not yet in the journal) | 1 |
| C15 | `/usr/bin/diff $P $D; echo "exit: $?"` | `3c3`, one line starting with `< ` and one starting with `> ` (line 3, the status line, before and after), with `---` between | 1 |
| C16 | `/usr/bin/diff $L $M; echo "exit: $?"` | `3c3`, one line starting with `< ` and one starting with `> ` (line 3, the status line, before and after), with `---` between | 1 |
| C17 | `cp $D $P && cp $M $L && printf '\n' >> $J && cat $E >> $J && shasum -a 256 $P $L $J; echo "exit: $?"` | `e95a6b36e89a37a7ec115db7b4bf71476d78293408ff32353c610837b839d874` ($P); `2ab6b621a95ce07c672e0323725094b9089e8711603d18f73ebc826b8ef2b2ad` ($L); `52ef07269f611c1ad6e7811cfba42636922338eb591149f4fcb8e30bf94beb08` ($J) | 0 |
| C18 | `/Users/tranhien/venvs/credit09-py312/bin/python -B -m pytest -q -p no:cacheprovider tests/test_code_hygiene.py; echo "exit: $?"` | `21 passed` | 0 |
| C19 | `git add -- $P $L $J; echo "exit: $?"` | no output | 0 |
| C20 | `git diff --cached --name-only; echo "exit: $?"` | the contract, the STEP 3.2 plan and the journal paths, nothing else | 0 |
| C21 | `git diff --cached --numstat; echo "exit: $?"` | `1`, `1`, the contract path; `1`, `1`, the plan path; `84`, `0`, the journal path | 0 |
| C22 | `git commit -m "docs: add the closure journal entry and status lines"; echo "exit: $?"` | `[main <commit>] docs: add the closure journal entry and status lines`; `3 files changed, 86 insertions(+), 2 deletions(-)` | 0 |
| C23 | `git rev-parse HEAD && git status --porcelain -- $P $L $J; echo "exit: $?"` | the new `main` commit; no status line | 0 |
| C24 | `git push origin main && git ls-remote origin refs/heads/main; echo "exit: $?"` | `<C10 commit, short>..<C23 commit, short>  main -> main`; the remote `main` equal to C23 | 0 |

C13 checks that the contract on `main` is the one of set C-a and that the plan and the journal are those of
`9a263c27e0aa79809552fef2d2907a3f4141dbd8`, before anything is copied; a journal SHA-256 other than the one shown means
another entry was appended since, and the set stops. C14 checks that the entry is not yet appended (`grep -c` prints `0`
and exits 1 when nothing matches). C17 appends one empty line and the entry; the journal then has 4216 lines (4132 +
1 + 83). C18 other than `21 passed` stops the set before anything is staged; a stop between C17 and C19 leaves the three
files changed in the working tree, unstaged, for the Owner's decision. C21 is git's own count: 84 lines added to the
journal (the empty line and the 83 lines of the entry); if it differs, the set stops before the commit. C22 counts 1 +
1 + 84 = 86 insertions and 2 deletions.

**After set C.** The working tree stays on `main`, at the C23 commit; the branch `step-3-2-models` stays at
`6b722550fe2c06c54ab0a8dc252d868db9884949`. Then the Owner deletes the fourteen copies and the outputs of the `rtk`
hook (§2; AG4-Q7). STEP 3.2 is closed when set C has run as expected (OD32-50).
