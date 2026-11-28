import { postWhatIf } from "../../../../../server/api-client";

// The one route the browser calls: the What-if run of one profile, POST only (any other method is answered 405 by
// the framework, and any other path has no route). The answer to the browser is always HTTP 200 with a local
// outcome; upstream headers are not passed on and no body is logged.
export const dynamic = "force-dynamic";

export async function POST(request: Request, context: { params: Promise<{ id: string }> }): Promise<Response> {
  const { id } = await context.params;
  const requestText = await request.text();
  const result = await postWhatIf(id, requestText);
  const outcome = result.kind === "response"
    ? { outcome: "response", httpStatus: result.httpStatus, body: result.body ?? null }
    : { outcome: result.kind };
  return Response.json(outcome, { status: 200, headers: { "cache-control": "no-store" } });
}
