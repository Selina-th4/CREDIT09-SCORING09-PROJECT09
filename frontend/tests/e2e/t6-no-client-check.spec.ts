import { expect, test } from "@playwright/test";

// T-6 no client check: the interface sends the typed values as the grammar reads them and lets the API answer;
// the proxy passes the request on and checks only the identifier length and the method.

const ROUTE = (identifier: string): string => `/api/ho-so/${encodeURIComponent(identifier)}/kich-ban`;
const JSON_HEADERS = { "content-type": "application/json" };

test("the proxy passes an empty edit list on and returns the service answer", async ({ request }) => {
  const response = await request.post(ROUTE("mh-01"), { data: '{"edits":[]}', headers: JSON_HEADERS });
  expect(response.status()).toBe(200);
  const outcome = await response.json();
  expect(outcome.outcome).toBe("response");
  expect(outcome.httpStatus).toBe(200);
  expect(outcome.body.status).toBe("evaluated");
});

test("the proxy passes a refused scenario on with its status", async ({ request }) => {
  const response = await request.post(ROUTE("mh-03"), {
    data: '{"edits":[{"field":"truong_thu_nhap_mh","value":-5}]}',
    headers: JSON_HEADERS,
  });
  const outcome = await response.json();
  expect(outcome.outcome).toBe("response");
  expect(outcome.httpStatus).toBe(422);
  expect(outcome.body.status).toBe("refused");
});

test("an unknown identifier is answered as not found by the service, not by the client", async ({ request }) => {
  const outcome = await (await request.post(ROUTE("khong-co-minh-hoa"), { data: '{"edits":[]}', headers: JSON_HEADERS })).json();
  expect(outcome.outcome).toBe("response");
  expect(outcome.httpStatus).toBe(404);
});

test("a network error of the service reaches the browser as unreachable", async ({ request }) => {
  const outcome = await (await request.post(ROUTE("kb-mat-ket-noi"), { data: '{"edits":[]}', headers: JSON_HEADERS })).json();
  expect(outcome.outcome).toBe("unreachable");
});

test("planted control: an identifier one character over the limit is refused locally, one at the limit is not", async ({ request }) => {
  const over = await (await request.post(ROUTE("a".repeat(65)), { data: '{"edits":[]}', headers: JSON_HEADERS })).json();
  expect(over.outcome).toBe("identifier-rejected");
  const at = await (await request.post(ROUTE("a".repeat(64)), { data: '{"edits":[]}', headers: JSON_HEADERS })).json();
  expect(at.outcome).toBe("response");
  expect(at.httpStatus).toBe(404);
});

test.fixme("typed text below, above, zero, negative and not a number is sent as the grammar reads it, with no message before the answer (waits for the S3 field groups of STEP 9.2)", async () => {});

test.fixme("with nothing typed the request is an empty list (waits for the S3 run button of STEP 9.2)", async () => {});

test.fixme("for the profile with a missing income, only the typed instalment is sent (waits for the S3 field groups of STEP 9.2)", async () => {});
