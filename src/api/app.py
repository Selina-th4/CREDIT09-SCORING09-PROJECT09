"""The application factory and the routes of the API.

The application is built only by ``create_app``, whose repository root, configuration source and refit and calibrator
paths are required parameters with no default. Assessment calls ``phase6_composition`` once and ``field_points`` once
on the stored profile; What-if calls ``run_scenario``. Every exception is answered by a code of the API with no detail.
"""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException

from src.explain import whatif
from src.explain.locked_model import ExplanationRefused
from src.models.opening import OpeningRefused
from src.pipeline import whatif_runs
from src.scoring.assessment import ScoringRefused

from . import constants, envelope, projections
from .start import start

EVALUATION_REFUSALS = (ExplanationRefused, ScoringRefused, OpeningRefused)
# The request body is read as bytes; an edit element that is not an object is refused by the route and every other
# value is checked by the engine. These entries only describe the body on the OpenAPI page.
WHATIF_OPENAPI = {"requestBody": {"required": True, "content": {"application/json": {
    "schema": constants.WHATIF_REQUEST_SCHEMA, "example": constants.WHATIF_REQUEST_EXAMPLE}}}}
ASSESSMENT_RESPONSES = {200: {"content": {"application/json": {"example": constants.ASSESSMENT_EXAMPLE}}}}


def create_app(*, repository_root, config_source, refit_manifest_path, calibrator_path, goods_field,
               comparison_fields) -> FastAPI:
    """Run the start checks once and return the application serving the start state."""
    state = start(repository_root=repository_root, config_source=config_source,
                  refit_manifest_path=refit_manifest_path, calibrator_path=calibrator_path, goods_field=goods_field,
                  comparison_fields=comparison_fields)
    app = FastAPI(title="Simulated credit assessment API", version=constants.API_VERSION, debug=False)
    app.state.start = state

    async def http_error(request, error):
        if error.status_code == 404:
            return envelope.error(404, constants.PATH_NOT_FOUND)
        if error.status_code == 405:
            return envelope.error(405, constants.METHOD_NOT_ALLOWED)
        return envelope.error(500, constants.INTERNAL_ERROR)

    async def validation_error(request, error):
        return envelope.error(400, constants.REQUEST_MALFORMED)

    async def any_error(request, error):
        return envelope.error(500, constants.INTERNAL_ERROR)

    app.add_exception_handler(HTTPException, http_error)
    app.add_exception_handler(RequestValidationError, validation_error)
    app.add_exception_handler(Exception, any_error)

    def answer(build):
        try:
            return build()
        except Exception:  # noqa: BLE001
            # No detail of an unexpected exception reaches a body.
            return envelope.error(500, constants.INTERNAL_ERROR)

    def stored(identifier):
        if not state.ready:
            return None, envelope.error(503, constants.SERVICE_NOT_READY)
        if not isinstance(identifier, str) or identifier not in state.profiles:
            return None, envelope.error(404, constants.APPLICATION_NOT_FOUND)
        return state.profiles[identifier], None

    @app.get(constants.PREFIX + "/health")
    async def health():
        def build():
            result = {"state": constants.READY if state.ready else constants.NOT_READY, "commit": state.commit}
            if state.ready:
                return envelope.response(200, envelope.body(constants.READY, result=result))
            return envelope.response(503, envelope.body(constants.NOT_READY, refusals=state.reasons, result=result))
        return answer(build)

    @app.get(constants.PREFIX + "/codes")
    async def codes():
        return answer(lambda: envelope.response(200, envelope.body(constants.READY, result=projections.codes())))

    @app.get(constants.PREFIX + "/applications")
    async def applications():
        def build():
            if not state.ready:
                return envelope.error(503, constants.SERVICE_NOT_READY)
            return envelope.response(200, envelope.body(constants.READY, result=projections.applications(state)))
        return answer(build)

    @app.get(constants.PREFIX + "/applications/{identifier}")
    async def application(identifier: str):
        def build():
            _, refused = stored(identifier)
            if refused is not None:
                return refused
            return envelope.response(200, envelope.body(constants.READY,
                                                        result=projections.application(state, identifier)))
        return answer(build)

    @app.get(constants.PREFIX + "/applications/{identifier}/assessment", responses=ASSESSMENT_RESPONSES)
    async def assessment(identifier: str):
        def build():
            row, refused = stored(identifier)
            if refused is not None:
                return refused
            try:
                composition = whatif_runs.phase6_composition(
                    state.entry, row, income_field=state.cells.income_field, tau=state.tau, k=state.k,
                    cells=state.cells, cut_points=state.cut_points, order=state.order)
                points = whatif.field_points(state.entry, composition, row, state.whatif["editable"],
                                             income_field=state.cells.income_field, cells=state.cells,
                                             cut_points=state.cut_points)
            except EVALUATION_REFUSALS as refusal:
                return envelope.response(422, envelope.body(
                    constants.REFUSED, refusals=[envelope.record(reason) for reason in refusal.reasons],
                    simulated_output=True))
            return envelope.response(200, envelope.body(
                constants.EVALUATED, result=projections.assessment(state, composition, points),
                simulated_output=True))
        return answer(build)

    @app.post(constants.PREFIX + "/applications/{identifier}/whatif", openapi_extra=WHATIF_OPENAPI)
    async def what_if(identifier: str, request: Request):
        raw = await request.body()

        def build():
            row, refused = stored(identifier)
            if refused is not None:
                return refused
            try:
                edits = envelope.read_edits(raw)
            except envelope.RequestMalformed:
                return envelope.error(400, constants.REQUEST_MALFORMED)
            if envelope.edits_malformed(edits):
                # The engine reads any two-item array as an edit, so an element that is not an object stops here,
                # with the body of an engine refusal.
                result = {"status": whatif.REFUSED, "refusals": [envelope.record(whatif.SCENARIO_MALFORMED)],
                          "warnings": [], "difference": None}
            else:
                result = whatif.run_scenario(
                    state.entry, row, envelope.pairs(edits), whatif_cells=state.whatif_cells, cells=state.cells,
                    cut_points=state.cut_points, tau=state.tau, k=state.k, order=state.order,
                    non_predictors=whatif_runs.NON_PREDICTORS)
            status_code = 200 if result["status"] == whatif.EVALUATED else 422
            return envelope.response(status_code, envelope.body(
                result["status"], refusals=result["refusals"], warnings=result["warnings"],
                result=projections.whatif_result(state, result), simulated_output=True))
        return answer(build)

    @app.get(constants.PREFIX + "/whatif/rules")
    async def rules():
        def build():
            if not state.ready:
                return envelope.error(503, constants.SERVICE_NOT_READY)
            return envelope.response(200, envelope.body(constants.READY, result=projections.rules(state)))
        return answer(build)

    return app
