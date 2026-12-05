import { expect, type Page, test } from "@playwright/test";

// T-6 no client check: the interface sends the typed values as the grammar reads them and lets the API answer;
// the proxy passes the request on and checks only the identifier length and the method.

test.skip(process.env["CREDIT09_FIXTURE_MODE"] === "off", "runs on the fixtures only");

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

// The messages of the What-if form only (alerts, invalid inputs and placed codes); elements of the page outside
// the form, such as the framework's route announcer, are not counted.
async function panelMessages(page: Page): Promise<number> {
  const form = page.locator("form", { has: page.getByRole("button", { name: "Chạy kịch bản" }) });
  return form.locator("[role=\"alert\"], [aria-invalid=\"true\"], [data-message]").count();
}

// Types the given texts by field label, in order, runs, and returns the body the browser sent, read while the
// request is held; also counts the messages of the form before the answer is let through.
async function sentBody(page: Page, path: string, typed: ReadonlyArray<readonly [string, string]>): Promise<{ body: unknown; messages: number }> {
  await page.goto(path);
  let release: () => void = () => undefined;
  const held = new Promise<void>((resolve) => {
    release = resolve;
  });
  let body: unknown = undefined;
  await page.route("**/api/ho-so/*/kich-ban", async (route) => {
    body = route.request().postDataJSON();
    await held;
    await route.continue();
  });
  for (const [label, text] of typed) {
    await page.getByLabel(label, { exact: true }).fill(text);
  }
  await page.getByRole("button", { name: "Chạy kịch bản" }).click();
  await expect.poll(() => body !== undefined).toBe(true);
  const messages = await panelMessages(page);
  release();
  await expect(page.locator("[aria-busy=\"true\"]")).toHaveCount(0);
  await page.unroute("**/api/ho-so/*/kich-ban");
  return { body, messages };
}

// Typed texts and the value the grammar reads from each, written by hand; the ends are the invented ones of rules.json.
const TYPED: ReadonlyArray<{ name: string; text: string; value: unknown }> = [
  { name: "below the accepted range", text: "500", value: 500 },
  { name: "above the accepted range", text: "10.000.000", value: 10000000 },
  { name: "zero", text: "0", value: 0 },
  { name: "negative with a hyphen", text: "-5", value: -5 },
  { name: "negative with the true minus", text: "−5", value: -5 },
  { name: "not a number", text: "12 nghìn", value: "12 nghìn" },
  { name: "a decimal in the vi-VN form", text: "1.000,5", value: 1000.5 },
];

test("typed text below, above, zero, negative and not a number is sent as the grammar reads it, with no message before the answer", async ({ page }) => {
  // Planted control: after the answer of the refused fixture the same counter finds the form's messages, so a
  // counter blind to the What-if form would fail here.
  await page.goto("/ho-so/mh-03");
  await page.getByLabel("Thu nhập minh hoạ", { exact: true }).fill("-5");
  await page.getByRole("button", { name: "Chạy kịch bản" }).click();
  await expect(page.locator("[aria-busy=\"true\"]")).toHaveCount(0);
  await expect.poll(() => panelMessages(page)).toBeGreaterThan(0);
  for (const item of TYPED) {
    const sent = await sentBody(page, "/ho-so/mh-01", [["Thu nhập minh hoạ", item.text]]);
    expect(sent.body, item.name).toEqual({ edits: [{ field: "truong_thu_nhap_mh", value: item.value }] });
    expect(sent.messages, item.name).toBe(0);
  }
});

// The same cases in the English grammar ("," between groups of three, "." before the fraction digits).
const TYPED_EN: ReadonlyArray<{ name: string; text: string; value: unknown }> = [
  { name: "below the accepted range", text: "500", value: 500 },
  { name: "above the accepted range", text: "10,000,000", value: 10000000 },
  { name: "zero", text: "0", value: 0 },
  { name: "negative with the true minus", text: "−5", value: -5 },
  { name: "not a number", text: "12 thousand", value: "12 thousand" },
  { name: "a decimal in the English form", text: "1,000.5", value: 1000.5 },
  { name: "the Vietnamese form, outside the English grammar, sent as typed", text: "1.000,5", value: "1.000,5" },
];

// Types into the first What-if field of an English page, runs, and returns the body the browser sent.
async function sentBodyEn(page: Page, text: string): Promise<{ body: unknown; messages: number }> {
  await page.goto("/ho-so/mh-01");
  let release: () => void = () => undefined;
  const held = new Promise<void>((resolve) => {
    release = resolve;
  });
  let body: unknown = undefined;
  await page.route("**/api/ho-so/*/kich-ban", async (route) => {
    body = route.request().postDataJSON();
    await held;
    await route.continue();
  });
  await page.locator("#kich-ban-truong-0").fill(text);
  await page.getByRole("button", { name: "Run scenario" }).click();
  await expect.poll(() => body !== undefined).toBe(true);
  const form = page.locator("form", { has: page.getByRole("button", { name: "Run scenario" }) });
  const messages = await form.locator("[role=\"alert\"], [aria-invalid=\"true\"], [data-message]").count();
  release();
  await expect(page.locator("[aria-busy=\"true\"]")).toHaveCount(0);
  await page.unroute("**/api/ho-so/*/kich-ban");
  return { body, messages };
}

test("on English pages typed text is sent as the English grammar reads it, with no message before the answer", async ({ page, baseURL }) => {
  await page.context().addCookies([{ name: "credit09-lang", value: "en", url: baseURL ?? "" }]);
  for (const item of TYPED_EN) {
    const sent = await sentBodyEn(page, item.text);
    expect(sent.body, item.name).toEqual({ edits: [{ field: "truong_thu_nhap_mh", value: item.value }] });
    expect(sent.messages, item.name).toBe(0);
  }
});

test("planted control: a page that kept the Vietnamese grammar would fail the English table", async ({ page }) => {
  // With no language cookie the page reads "1,000.5" by the Vietnamese grammar, which differs from the English value.
  await page.goto("/ho-so/mh-01");
  let body: unknown = undefined;
  await page.route("**/api/ho-so/*/kich-ban", async (route) => {
    body = route.request().postDataJSON();
    await route.continue();
  });
  await page.locator("#kich-ban-truong-0").fill("1,000.5");
  await page.getByRole("button", { name: "Chạy kịch bản" }).click();
  await expect.poll(() => body !== undefined).toBe(true);
  await page.unroute("**/api/ho-so/*/kich-ban");
  expect(body).not.toEqual({ edits: [{ field: "truong_thu_nhap_mh", value: 1000.5 }] });
});

// The level-one heading of a page and the address it ends on, read only once the streamed loading state (a busy main
// holding the loaded page's heading) is replaced by the final page.
async function headingAt(page: Page, path: string): Promise<{ heading: string; url: string }> {
  await page.goto(path);
  await expect(page.locator("main[aria-busy=\"true\"]")).toHaveCount(0, { timeout: 30000 });
  const heading = (await page.locator("h1").first().innerText()).trim();
  return { heading, url: new URL(page.url()).pathname };
}

test("a typed identifier \".\" or \"..\" is answered on the lookup page as a profile not found, with no redirect", async ({ page }) => {
  const notFound = await headingAt(page, "/ho-so/khong-co-minh-hoa");
  for (const typed of [".", ".."]) {
    const shown = await headingAt(page, `/?ma=${encodeURIComponent(typed)}`);
    expect(shown.url, typed).toBe("/");
    expect(shown.heading, typed).toBe(notFound.heading);
  }
  // Planted control: a known identifier is redirected to its profile page, whose heading is not the not-found one.
  const known = await headingAt(page, "/?ma=mh-01");
  expect(known.url).toBe("/ho-so/mh-01");
  expect(known.heading).not.toBe(notFound.heading);
});

test("a typed identifier holding \"/\" is answered on the lookup page as a profile not found, with no redirect", async ({ page }) => {
  const notFound = await headingAt(page, "/ho-so/khong-co-minh-hoa");
  for (const typed of ["a/b", "mh-01/"]) {
    const shown = await headingAt(page, `/?ma=${encodeURIComponent(typed)}`);
    expect(shown.url, typed).toBe("/");
    expect(shown.heading, typed).toBe(notFound.heading);
  }
  // Planted control: the same identifier with no "/" is redirected to its profile page.
  const known = await headingAt(page, "/?ma=mh-01");
  expect(known.url).toBe("/ho-so/mh-01");
});

test("with nothing typed the request is an empty list", async ({ page }) => {
  expect((await sentBody(page, "/ho-so/mh-01", [])).body).toEqual({ edits: [] });
  // An input typed and then cleared counts as not typed.
  const cleared = await sentBody(page, "/ho-so/mh-01", [["Thu nhập minh hoạ", "200.000"], ["Thu nhập minh hoạ", ""]]);
  expect(cleared.body).toEqual({ edits: [] });
});

test("for the profile with a missing income, only the typed instalment is sent", async ({ page }) => {
  const sent = await sentBody(page, "/ho-so/mh-03", [["Khoản trả minh hoạ", "6.000"]]);
  expect(sent.body).toEqual({ edits: [{ field: "truong_khoan_tra_mh", value: 6000 }] });
});
