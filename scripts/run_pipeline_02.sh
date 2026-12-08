#!/bin/bash
# Re-runs the pipeline entry points named in an arguments file, with every output under one new output root.
#
# Each entry point is fixed here by row and entry name; the arguments file gives only the remaining arguments of
# each step and the input run folders to copy, read-only, into the common artifacts root before stage a. The output
# of every step goes to the log of its row under the root; only the row number and its exit code are printed.
#
# Layout of the output root R: R/artifacts (the artifacts root of every launcher), R/rows/NN (rows 01, 02 and 17),
# R/logs/NN.log, R/status.txt, the end marker of stage a and the folder of stage b.
#
# Arguments file, one item per line, tokens split on blanks:
#   seed <absolute source folder> <path relative to R/artifacts>
#   run <row> <entry> [arguments...]
# Placeholders in arguments: @REPO (the repository root), @R (the output root) and @SHA256:<path under R>, the
# SHA-256 of a file written earlier in the same run.

set -u

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
REPO="$(cd "$SCRIPT_DIR/.." && pwd -P)"
PYTHON="/Users/tranhien/venvs/credit09-py312/bin/python"
OUT_ROOT=""
STAGE=""
ARGUMENTS=""
CHECK_ONLY=0
STAGE_A_END="stage-a-end"
STAGE_B_DIR="stage-b"
API_ROW="23"
ALLOWED_ROWS=" 01 02 11 13 14 15 17 18 19 20 21 23 "
# Flags whose value names a run folder or a run file that the step reads or writes; each must lie under R/artifacts.
RUN_PATH_FLAGS=" --run-directory --study-run-directory --timing-run-directory --timing-record-directory --scoring-runs-directory --stage-1-manifest --stage-2-manifest "

refuse() {
    echo "REFUSED: $1"
    exit 2
}

has_dot_part() {
    case "/$1/" in
        */../* | */./*) return 0 ;;
    esac
    return 1
}

is_within() {
    case "$1/" in
        "$2"/*) return 0 ;;
    esac
    return 1
}

physical_path() {
    PHYSICAL="$(cd "$(dirname "$1")" && pwd -P)/$(basename "$1")"
}

# Sets SPEC (the interpreter arguments before the step's own) and ROOT_KIND; fails for any pair not listed.
entry_spec() {
    SPEC=()
    ROOT_KIND=""
    case "$1:$2" in
        01:prepare-inputs) SPEC=(scripts/prepare_inputs.py build); ROOT_KIND=out ;;
        02:split) SPEC=(scripts/split_holdout.py build); ROOT_KIND=out ;;
        11:intake-validate) SPEC=(scripts/phase3_intake.py validate); ROOT_KIND=none ;;
        11:timing-stage-1 | 11:timing-stage-2 | 11:timing-record | 11:u-scoring)
            SPEC=(-m src.models.runner "$2"); ROOT_KIND=artifacts ;;
        11:tuned-main) SPEC=(-m src.models.tuning tuned-main); ROOT_KIND=artifacts ;;
        11:configuration) SPEC=(-m src.models.configuration_runs); ROOT_KIND=artifacts ;;
        11:score-u) SPEC=(-m src.models.scorer); ROOT_KIND=none ;;
        11:score-tuned) SPEC=(-m src.models.scorer tuned-main-run); ROOT_KIND=none ;;
        11:score-configuration) SPEC=(-m src.models.scorer configuration-run); ROOT_KIND=none ;;
        13:comparisons) SPEC=(-m src.models.comparisons); ROOT_KIND=artifacts ;;
        13:ud58) SPEC=(-m src.models.ud58_analysis); ROOT_KIND=artifacts-and-repository ;;
        14:refit) SPEC=(-m src.models.refit_runs_02); ROOT_KIND=artifacts ;;
        15:calibration-run | 15:evaluation-run | 15:selection)
            SPEC=(-m src.models.development_evaluation "$2"); ROOT_KIND=artifacts ;;
        15:refit-shift) SPEC=(-m src.models.refit_shift_diagnostic); ROOT_KIND=artifacts ;;
        17:render-labels) SPEC=(scripts/render_labels_check.py); ROOT_KIND=out-dir ;;
        18:additivity | 18:global | 18:local | 18:comparison) SPEC=(-m src.explain.runs "$2"); ROOT_KIND=artifacts ;;
        19:boundaries | 19:grades | 19:distribution | 19:examples)
            SPEC=(-m src.pipeline.scoring_runs "$2"); ROOT_KIND=artifacts ;;
        20:w4-ranges) SPEC=(-m src.pipeline.whatif_runs w4-ranges); ROOT_KIND=artifacts ;;
        21:check) SPEC=(-m src.pipeline.whatif_runs check); ROOT_KIND=artifacts ;;
        23:api-check) SPEC=(-m src.pipeline.api_check_runs check); ROOT_KIND=artifacts ;;
        *) return 1 ;;
    esac
    return 0
}

# A row that reads the outputs of an earlier row of the same run.
needs_of() {
    case "$1" in
        13 | 14) NEEDS="11" ;;
        *) NEEDS="" ;;
    esac
}

# Checks the step arguments of one run line; sets REASON and fails on the first problem.
check_tokens() {
    local root_kind="$1"
    shift
    local previous="" token
    REASON=""
    for token in "$@"; do
        if has_dot_part "$token"; then
            REASON="an argument holds a . or .. part"; return 1
        fi
        case "$token" in
            --*=*) REASON="write a flag and its value as two arguments"; return 1 ;;
            --out-root | --out-dir | --artifacts-root) REASON="the output flags are set by this script"; return 1 ;;
        esac
        if [ "$previous" = "--repository-root" ]; then
            if [ "$root_kind" = artifacts-and-repository ]; then
                REASON="the repository root of this entry is set by this script"; return 1
            fi
            [ "$token" = "@REPO" ] || { REASON="--repository-root takes @REPO only"; return 1; }
        fi
        case "$RUN_PATH_FLAGS" in
            *" $previous "*)
                case "$token" in
                    @R/artifacts/?*) ;;
                    *) REASON="a run folder or run file flag must name a path under @R/artifacts"; return 1 ;;
                esac
                ;;
        esac
        case "$token" in
            @SHA256:*)
                case "${token#@SHA256:}" in
                    "" | /*) REASON="@SHA256 takes a path relative to the output root"; return 1 ;;
                esac
                ;;
        esac
        previous="$token"
    done
    if [ -n "$previous" ]; then
        case "$RUN_PATH_FLAGS --repository-root " in
            *" $previous "*) REASON="a flag has no value"; return 1 ;;
        esac
    fi
    return 0
}

check_seed() {
    local source="$1" destination="$2" i=0
    REASON=""
    case "$source" in
        /*) ;;
        *) REASON="a seed source must be an absolute path"; return 1 ;;
    esac
    if has_dot_part "$source" || has_dot_part "$destination"; then
        REASON="a seed path holds a . or .. part"; return 1
    fi
    case "$destination" in
        "" | /*) REASON="a seed destination must be a path relative to the artifacts root"; return 1 ;;
        *[!A-Za-z0-9._/-]*) REASON="a seed destination holds a character other than letters, digits, . _ / -"; return 1 ;;
    esac
    while [ $i -lt ${#SEED_DESTINATION[@]} ]; do
        if is_within "$destination" "${SEED_DESTINATION[$i]}" || is_within "${SEED_DESTINATION[$i]}" "$destination"; then
            REASON="a seed destination is given twice or inside another one"; return 1
        fi
        i=$((i + 1))
    done
    if [ -e "$R/artifacts/$destination" ]; then
        REASON="a seed destination already exists under the output root"; return 1
    fi
    [ -d "$source" ] || { REASON="a seed source is not a folder"; return 1; }
    physical_path "$source"
    if is_within "$PHYSICAL" "$R"; then
        REASON="a seed source lies inside the output root"; return 1
    fi
    if [ -n "$(find "$source" -type l -print | head -n 1)" ]; then
        REASON="a seed source holds a symbolic link"; return 1
    fi
    return 0
}

# Sets EXPANDED to the run-time value of one argument.
expand_token() {
    case "$1" in
        @REPO) EXPANDED="$REPO" ;;
        @REPO/*) EXPANDED="$REPO/${1#@REPO/}" ;;
        @R) EXPANDED="$R" ;;
        @R/*) EXPANDED="$R/${1#@R/}" ;;
        @SHA256:*)
            local target="$R/${1#@SHA256:}"
            [ -f "$target" ] || return 1
            EXPANDED="$(shasum -a 256 "$target" | cut -d ' ' -f 1)"
            ;;
        *) EXPANDED="$1" ;;
    esac
    return 0
}

while [ $# -gt 0 ]; do
    case "$1" in
        --out-root | --stage | --arguments | --python)
            [ $# -ge 2 ] || refuse "$1 needs a value"
            case "$1" in
                --out-root) OUT_ROOT="$2" ;;
                --stage) STAGE="$2" ;;
                --arguments) ARGUMENTS="$2" ;;
                --python) PYTHON="$2" ;;
            esac
            shift 2
            ;;
        --check-only) CHECK_ONLY=1; shift ;;
        *) refuse "unknown argument (use --out-root, --stage, --arguments, --python, --check-only)" ;;
    esac
done

[ -n "$OUT_ROOT" ] || refuse "the output root has no default; give --out-root"
case "$STAGE" in
    a | b) ;;
    *) refuse "--stage must be a or b" ;;
esac
[ -n "$ARGUMENTS" ] || refuse "give --arguments"

case "$OUT_ROOT" in
    /*) ;;
    *) refuse "the output root must be an absolute path" ;;
esac
has_dot_part "$OUT_ROOT" && refuse "the output root must not hold a . or .. part"
OUT_ROOT="${OUT_ROOT%/}"
for read_folder in "$REPO/data" "$REPO/artifacts" "$REPO/docs/evidence"; do
    is_within "$OUT_ROOT" "$read_folder" && refuse "the output root is a folder the pipeline reads"
done
is_within "$OUT_ROOT" "$REPO" && refuse "the output root is inside the repository"
for synced in "$HOME/Desktop" "$HOME/Documents" "$HOME/Library/Mobile Documents" "$HOME/Library/CloudStorage"; do
    is_within "$OUT_ROOT" "$synced" && refuse "the output root is inside a synced folder"
done
case "$OUT_ROOT" in
    *Dropbox* | *OneDrive* | *iCloud*) refuse "the output root is inside a synced folder" ;;
esac
[ -d "$(dirname "$OUT_ROOT")" ] || refuse "the parent folder of the output root does not exist"
physical_path "$OUT_ROOT"
R="$PHYSICAL"
is_within "$R" "$REPO" && refuse "the output root is inside the repository"

if [ "$STAGE" = a ]; then
    [ -e "$R" ] && refuse "the output root already exists"
else
    [ -d "$R" ] || refuse "stage b needs the output root of stage a"
    [ -f "$R/$STAGE_A_END" ] || refuse "stage b needs the end marker of stage a"
    [ -e "$R/$STAGE_B_DIR" ] && refuse "stage b has already run in this output root"
fi

case "$ARGUMENTS" in
    /*) ;;
    *) refuse "the arguments file must be an absolute path" ;;
esac
has_dot_part "$ARGUMENTS" && refuse "the arguments file path must not hold a . or .. part"
is_within "$ARGUMENTS" "$REPO" && refuse "the arguments file is inside the repository"
[ -f "$ARGUMENTS" ] || refuse "the arguments file does not exist"
physical_path "$ARGUMENTS"
is_within "$PHYSICAL" "$REPO" && refuse "the arguments file is inside the repository"
is_within "$PHYSICAL" "$R" && refuse "the arguments file is inside the output root"
[ -x "$PYTHON" ] || refuse "the Python interpreter is not executable"

SEED_SOURCE=()
SEED_DESTINATION=()
STEP_ROW=()
STEP_LINE=()
last_row=0
line_number=0
while IFS= read -r line || [ -n "$line" ]; do
    line_number=$((line_number + 1))
    read -r -a tokens <<< "$line"
    [ ${#tokens[@]} -eq 0 ] && continue
    case "${tokens[0]}" in
        \#*) continue ;;
        seed)
            [ ${#tokens[@]} -eq 3 ] || refuse "line $line_number: a seed line is: seed <source folder> <relative path>"
            [ "$STAGE" = a ] || continue
            check_seed "${tokens[1]}" "${tokens[2]}" || refuse "line $line_number: $REASON"
            SEED_SOURCE+=("${tokens[1]}")
            SEED_DESTINATION+=("${tokens[2]}")
            ;;
        run)
            [ ${#tokens[@]} -ge 3 ] || refuse "line $line_number: a run line is: run <row> <entry> [arguments...]"
            row="${tokens[1]}"
            case "$ALLOWED_ROWS" in
                *" $row "*) ;;
                *) refuse "line $line_number: the row is not one this script runs" ;;
            esac
            entry_spec "$row" "${tokens[2]}" || refuse "line $line_number: the entry is not allowed for this row"
            [ $((10#$row)) -ge $last_row ] || refuse "line $line_number: rows must follow the re-run order"
            last_row=$((10#$row))
            check_tokens "$ROOT_KIND" "${tokens[@]:3}" || refuse "line $line_number: $REASON"
            if [ "$STAGE" = a ] && [ "$row" = "$API_ROW" ]; then continue; fi
            if [ "$STAGE" = b ] && [ "$row" != "$API_ROW" ]; then continue; fi
            STEP_ROW+=("$row")
            STEP_LINE+=("${tokens[*]:2}")
            ;;
        *) refuse "line $line_number: a line starts with seed, run or #" ;;
    esac
done < "$ARGUMENTS"

[ ${#STEP_ROW[@]} -gt 0 ] || refuse "the arguments file names no step of stage $STAGE"

ROWS=""
i=0
while [ $i -lt ${#STEP_ROW[@]} ]; do
    case " $ROWS " in
        *" ${STEP_ROW[$i]} "*) ;;
        *) ROWS="$ROWS ${STEP_ROW[$i]}" ;;
    esac
    i=$((i + 1))
done

tracked="$(git -C "$REPO" status --porcelain --untracked-files=no 2>/dev/null)" || refuse "git status failed"
[ -z "$tracked" ] || refuse "the tracked tree is not clean"

if [ "$CHECK_ONLY" = 1 ]; then
    echo "plan: stage $STAGE; seeds ${#SEED_SOURCE[@]}; steps ${#STEP_ROW[@]}; rows$ROWS"
    echo "check-only: ok"
    exit 0
fi

run_row() {
    local row="$1" log="$R/logs/$1.log" i=0 j rc=0
    ROW_EXIT=0
    while [ $i -lt ${#STEP_ROW[@]} ]; do
        if [ "${STEP_ROW[$i]}" = "$row" ]; then
            read -r -a tokens <<< "${STEP_LINE[$i]}"
            entry_spec "$row" "${tokens[0]}"
            argv=("$PYTHON" -B "${SPEC[@]}")
            j=1
            while [ $j -lt ${#tokens[@]} ]; do
                if ! expand_token "${tokens[$j]}"; then
                    echo "step ${tokens[0]}: a file named by @SHA256 is missing" >> "$log"
                    ROW_EXIT=2
                    return
                fi
                argv+=("$EXPANDED")
                j=$((j + 1))
            done
            case "$ROOT_KIND" in
                out) argv+=(--out-root "$R/rows/$row") ;;
                out-dir) argv+=(--out-dir "$R/rows/$row") ;;
                artifacts) argv+=(--artifacts-root "$R/artifacts") ;;
                artifacts-and-repository) argv+=(--artifacts-root "$R/artifacts" --repository-root "$R") ;;
            esac
            echo "step ${tokens[0]}: start" >> "$log"
            (cd "$REPO" && PYTHONDONTWRITEBYTECODE=1 "${argv[@]}") >> "$log" 2>&1
            rc=$?
            echo "step ${tokens[0]}: exit $rc" >> "$log"
            if [ $rc -ne 0 ]; then
                ROW_EXIT=$rc
                return
            fi
        fi
        i=$((i + 1))
    done
}

if [ "$STAGE" = a ]; then
    mkdir "$R" || refuse "the output root could not be created"
    mkdir "$R/rows" "$R/logs" "$R/artifacts" || refuse "the folders of the output root could not be created"
    : > "$R/status.txt"
    echo "stage a: start"
    i=0
    while [ $i -lt ${#SEED_SOURCE[@]} ]; do
        destination="$R/artifacts/${SEED_DESTINATION[$i]}"
        if mkdir -p "$(dirname "$destination")" && cp -R "${SEED_SOURCE[$i]}" "$destination" && chmod -R a-w "$destination"; then
            echo "seed $((i + 1)): copied read-only"
        else
            echo "seed $((i + 1)): failed"
            echo "stage a: stopped"
            exit 2
        fi
        i=$((i + 1))
    done
else
    mkdir "$R/$STAGE_B_DIR" || refuse "the folder of stage b could not be created"
    echo "stage b: start"
fi

NOT_DONE=" "
for row in $ROWS; do
    needs_of "$row"
    if [ -n "$NEEDS" ] && case "$NOT_DONE" in *" $NEEDS "*) true ;; *) false ;; esac; then
        echo "row $row: skipped (needs row $NEEDS)"
        echo "row $row: skipped (needs row $NEEDS)" >> "$R/status.txt"
        NOT_DONE="$NOT_DONE$row "
        continue
    fi
    case "$row" in
        01 | 02 | 17) mkdir -p "$R/rows/$row" ;;
    esac
    run_row "$row"
    echo "row $row: exit $ROW_EXIT"
    echo "row $row: exit $ROW_EXIT" >> "$R/status.txt"
    [ "$ROW_EXIT" -eq 0 ] || NOT_DONE="$NOT_DONE$row "
done

if [ "$STAGE" = a ]; then
    : > "$R/$STAGE_A_END"
    echo "stage a: end"
else
    echo "stage b: end"
fi
exit 0
