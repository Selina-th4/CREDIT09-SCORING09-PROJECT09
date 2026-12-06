#!/bin/bash
# Starts the interface in one of three modes: fixtures (the default), synthetic or locked.
#
# fixtures: the interface alone, on its fixtures. synthetic: the synthetic service, then the interface calling it.
# locked: the locked-entry service, then the interface calling it. Every process binds 127.0.0.1; the script never
# installs or fetches a package, never runs the pipeline and never starts when the API port already answers.

set -u

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
REPO="$(cd "$SCRIPT_DIR/.." && pwd -P)"
PYTHON="/Users/tranhien/venvs/credit09-py312/bin/python"
LOOPBACK="127.0.0.1"
API_PORT=8000
UI_PORT=3000
READY_SECONDS=180
MODE="fixtures"
REFIT_MANIFEST=""
CALIBRATOR=""
CHECK_ONLY=0
SERVICE_PID=""

refuse() {
    echo "REFUSED: $1"
    exit 2
}

port_answers() {
    (exec 3<>"/dev/tcp/$LOOPBACK/$1") 2>/dev/null
}

stop_service() {
    if [ -n "$SERVICE_PID" ]; then
        kill "$SERVICE_PID" 2>/dev/null
        wait "$SERVICE_PID" 2>/dev/null
        SERVICE_PID=""
    fi
}

if [ $# -gt 0 ]; then
    case "$1" in
        --*) ;;
        *) MODE="$1"; shift ;;
    esac
fi
while [ $# -gt 0 ]; do
    case "$1" in
        --refit-manifest | --calibrator | --python)
            [ $# -ge 2 ] || refuse "$1 needs a value"
            case "$1" in
                --refit-manifest) REFIT_MANIFEST="$2" ;;
                --calibrator) CALIBRATOR="$2" ;;
                --python) PYTHON="$2" ;;
            esac
            shift 2
            ;;
        --check-only) CHECK_ONLY=1; shift ;;
        *) refuse "unknown argument (use a mode, --refit-manifest, --calibrator, --python, --check-only)" ;;
    esac
done

case "$MODE" in
    fixtures | synthetic | locked) ;;
    *) refuse "the mode must be fixtures, synthetic or locked" ;;
esac
echo "mode: $MODE"

if [ "$MODE" = locked ]; then
    echo "the locked mode is for the Owner only"
    [ -n "$REFIT_MANIFEST" ] && [ -n "$CALIBRATOR" ] || refuse "the locked mode needs --refit-manifest and --calibrator"
    for given in "$REFIT_MANIFEST" "$CALIBRATOR"; do
        case "$given" in
            /*) ;;
            *) refuse "--refit-manifest and --calibrator take absolute paths" ;;
        esac
        [ -f "$given" ] || refuse "a file given to the locked mode does not exist"
    done
else
    [ -z "$REFIT_MANIFEST$CALIBRATOR" ] || refuse "--refit-manifest and --calibrator belong to the locked mode"
fi

if [ "$MODE" = fixtures ]; then
    unset CREDIT09_API_BASE
    FIXTURE_MODE="on"
else
    [ -n "${CREDIT09_API_BASE:-}" ] || refuse "set CREDIT09_API_BASE to the service on $LOOPBACK:$API_PORT"
    case "$CREDIT09_API_BASE" in
        "http://$LOOPBACK:$API_PORT" | "http://$LOOPBACK:$API_PORT/"*) ;;
        *) refuse "CREDIT09_API_BASE must name http://$LOOPBACK:$API_PORT" ;;
    esac
    [ -x "$PYTHON" ] || refuse "the Python interpreter is not executable"
    FIXTURE_MODE="off"
fi

port_answers "$API_PORT" && refuse "port $API_PORT already answers on $LOOPBACK"
port_answers "$UI_PORT" && refuse "port $UI_PORT already answers on $LOOPBACK"
[ -d "$REPO/frontend/node_modules" ] || refuse "the frontend packages are not installed; install them as the README says"
command -v npm > /dev/null 2>&1 || refuse "npm is not on the PATH"

if [ "$CHECK_ONLY" = 1 ]; then
    echo "check-only: ok"
    exit 0
fi

trap stop_service EXIT
trap 'stop_service; exit 130' INT TERM

if [ "$MODE" != fixtures ]; then
    if [ "$MODE" = synthetic ]; then
        (cd "$REPO" && exec "$PYTHON" -B tests/run_synthetic_api.py) &
    else
        (cd "$REPO" && exec "$PYTHON" -B -m src.api.serve --repository-root "$REPO" \
            --refit-manifest "$REFIT_MANIFEST" --calibrator "$CALIBRATOR") &
    fi
    SERVICE_PID=$!
    waited=0
    until port_answers "$API_PORT"; do
        kill -0 "$SERVICE_PID" 2>/dev/null || refuse "the service stopped before it answered"
        [ $waited -lt $READY_SECONDS ] || refuse "the service did not answer in time"
        sleep 1
        waited=$((waited + 1))
    done
    echo "service: answering on $LOOPBACK:$API_PORT"
fi

export CREDIT09_FIXTURE_MODE="$FIXTURE_MODE"
export NEXT_TELEMETRY_DISABLED=1
cd "$REPO/frontend" || refuse "the frontend folder is missing"
npm run build > /dev/null 2>&1 || refuse "the interface build failed; run the build of the frontend block to see why"
echo "interface: http://$LOOPBACK:$UI_PORT"
npm run start
