# STEP 3.1 Pha 2 — FOLDER-PATH incident and the refused calls before the run (draft 01)

**Status:** `[DRAFT RECORD]`. Written by the implementer on 2026-10-23 (about 19:15 +07) under the Owner's decision of
19:12 (item 2 (b)). It holds no path or name of any Owner-only folder.

## 1. The incident (about 19:06 +07)

- **What.** The Owner ran `rm "$OF/.DS_Store"`, a command that the implementer had proposed with the written condition
  "only when a `.DS_Store` exists", although the count printed just before was 0. `rm` failed and its error message
  printed the full path of the Owner-only folder. The Owner pasted the terminal output into the session chat, so the
  path reached the implementer and the session transcript, which FOLDER-PATH (P6) forbids.
- **Cause.** The implementer proposed a command whose error output names its argument, without suppressing the error
  output; the earlier proposed `ls -A "$OF" | wc -l` had the same risk on a missing folder.
- **Not affected.** No data file was opened. No file was deleted (`rm` failed). The folder held 0 entries, and neither
  `step31-a10-owner-record.json` nor `step31-a14-owner-record.json` existed. The implementer has not repeated, recorded
  or used the path; it appears only in the Owner's chat message.
- **Owner decision (19:12 +07).** Recorded as a FOLDER-PATH incident; no data read or deleted. A new Owner-only folder
  is used; the former one is not used again.
- **Controls from now on.** The new folder is created in Finder. Its path reaches the shell only through the variable
  `OF`, set by dragging the folder into the terminal. Every command that names `"$OF"` is either a `test` or has its
  error output suppressed (`2>/dev/null`); no `rm` is used. A line that shows the path or the folder name is never
  pasted.

## 2. Calls refused before the run

1. **About 18:39 +07.** The run command was typed with the literal placeholder `<OWNER_FOLDER>`. zsh reported
   `parse error near ';'` and executed nothing on that line, so no process started (zsh behaviour; not tested here).
2. **Between about 18:45 and 18:54 +07.** The run command named a path that was not an existing folder. The script
   printed `invalid arguments: folder: not an existing folder` and exited 3.
   - `main` of the script (Pha 1 copy `pha1-code-v5/phase3_intake.py`, lines 1372 to 1392, read at about 19:14 +07
     under the Owner's decision of 19:12, item 2 (a)) runs, in order: `parse(argv)`; `Layout()`; for the `run` mode,
     `owner_folder_problem(...)`, which resolves the given path and checks that it is an existing folder; on a
     problem, it prints `invalid arguments: <problem>` and returns 3. `run(...)` is called only after that check, so
     on this path the static scan, the evidence 16 extract, the I1 hashes, every data read and every write are not
     reached.
   - Afterwards: `git status --porcelain --` on evidence 17 and `docs/17` printed nothing; the Owner's seal check S-1
     printed exit 0.
3. **About 18:59 to 19:03 +07.** The variable `OF` first held the repository root. The commands then counted names at
   the root and tested two names; no file was opened.

## 3. Limits

- The bodies of `parse` and of the `Layout` dataclass were not read under the grant of 19:12; the module-level code is
  covered by the §E proof accepted at AG-1 (item 5, static).
- The copy read is taken to equal `scripts/phase3_intake.py` on the SHA-256 recorded with the copy and recomputed for
  the repository file at 18:36 (`e8bdc309…bbc2`); the copy itself was not hashed again.
- The exact times of the refused calls were not recorded.
- Whether the incident is stated in the PHASE 3 report or in the limitations of the thesis is the Owner's decision.
