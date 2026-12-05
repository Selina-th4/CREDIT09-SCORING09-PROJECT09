import { readFileSync } from "node:fs";
import { join } from "node:path";

import { expect, type Page, test } from "@playwright/test";

import { fillScenario, gotoErrorPage, gotoLoaded } from "./support/page-checks";

// T-4 leakage: no code, URL, host, port, HTTP status, exception or framework text, no field name and no hash, and
// none of the texts a missing value would print, on any page the interface can show.

test.skip(process.env["CREDIT09_FIXTURE_MODE"] === "off", "runs on the fixtures only");

const FIXED: readonly string[] = [
  "undefined", "null", "NaN", "Infinity", "[object Object]", "127.0.0.1", "localhost", ":8000", "http://",
  "https://", "Next.js", "This page could not be found", "Internal Server Error", "Error:",
  "Application error", "server-side exception",
];

// The invented field names of the fixtures, written here by hand.
const FIELD_NAMES: readonly string[] = ["truong_thu_nhap_mh", "truong_khoan_tra_mh", "truong_doi_chieu_mh"];

// Exception and framework names, written here by hand.
const EXCEPTIONS: readonly string[] = [
  "TypeError", "ReferenceError", "SyntaxError", "RangeError", "Traceback", "Exception", "ValidationError", "Stack trace",
];
const FRAMEWORKS: readonly string[] = ["React", "FastAPI", "Starlette", "Uvicorn", "uvicorn", "Pydantic", "Turbopack", "webpack", "Vercel"];

// The served code table, read in full when the spec runs.
const CODE_TABLE = JSON.parse(readFileSync(join(process.cwd(), "fixtures", "codes.json"), "utf8")) as {
  result: { codes: Array<{ code: string; http_status?: number }> };
};

// Every code of the served code table.
const CODES: readonly string[] = CODE_TABLE.result.codes.map((entry) => entry.code);

// Every HTTP status the code table serves, and the success status the API serves with every answered body.
const SUCCESS_STATUS = "200";
const STATUS_NEEDLES: readonly string[] = Array.from(new Set([
  ...CODE_TABLE.result.codes.flatMap((entry) => (typeof entry.http_status === "number" ? [String(entry.http_status)] : [])),
  SUCCESS_STATUS,
]));

const FORBIDDEN: readonly string[] = [...FIXED, ...FIELD_NAMES, ...EXCEPTIONS, ...FRAMEWORKS, ...CODES, ...STATUS_NEEDLES];

// A run of twelve or more hexadecimal characters holding both a digit and a letter, as a hash prints.
const HEX_HASH = /(^|[^0-9A-Za-z])(?=[0-9a-f]*[a-f])(?=[0-9a-f]*[0-9])[0-9a-f]{12,}(?![0-9A-Za-z])/;

// The HTTP status needles are also digits that a served number can hold ("500", "1.500.000,5"): they count only as a
// whole number, never as digits inside a figure. Every other forbidden text counts wherever it appears.

function holdsStatus(text: string, needle: string): boolean {
  return new RegExp(`(^|[^0-9.,])${needle}($|[^0-9.,])`).test(text);
}

export function leaks(text: string): string[] {
  const found = FORBIDDEN.filter((needle) => (STATUS_NEEDLES.includes(needle) ? holdsStatus(text, needle) : text.includes(needle)));
  return HEX_HASH.test(text) ? [...found, "hex hash"] : found;
}

test("planted controls: a code, a field name, a hash, an exception and a framework name are each caught", () => {
  expect(CODES.length).toBeGreaterThan(0);
  const planted: ReadonlyArray<readonly [string, string]> = [
    [`Mã ${CODES[0] ?? ""} trả về`, CODES[0] ?? ""],
    [`Code ${CODES[CODES.length - 1] ?? ""} returned`, CODES[CODES.length - 1] ?? ""],
    ...FIELD_NAMES.map((name) => [`Trường ${name}`, name] as const),
    ["sha 3f9a0c7e12b4d5", "hex hash"],
    ["TypeError: x is not a function", "TypeError"],
    ["Rendered by React", "React"],
    ["Error 500 while loading", "500"],
  ];
  for (const [text, needle] of planted) {
    expect(leaks(text), text).toContain(needle);
  }
  // A served figure or a word with no digit is not a hash.
  expect(leaks("1.500.000,5 ĐVT")).toEqual([]);
  expect(leaks("Hồ sơ minh hoạ")).toEqual([]);
});

test("planted controls: every HTTP status the API serves is caught as a whole number, never inside a figure", () => {
  for (const status of ["400", "404", "405", "422", "500", "503", "200"]) {
    expect(STATUS_NEEDLES, status).toContain(status);
  }
  const planted: ReadonlyArray<readonly [string, string]> = [
    ["Error 503 while loading", "503"],
    ["Mã 422 trả về", "422"],
    ["400 Bad Request", "400"],
    ["Lỗi 405", "405"],
    ["200 OK", "200"],
    ["Not found (404)", "404"],
  ];
  for (const [text, needle] of planted) {
    expect(leaks(text), text).toContain(needle);
  }
  expect(leaks("1.400.000,5 ĐVT")).toEqual([]);
  expect(leaks("+1.422,5 điểm")).toEqual([]);
});

test("the identifier \"constructor\" gives the profile-not-found page, as an unknown identifier does", async ({ page }) => {
  await gotoLoaded(page, "/ho-so/khong-co-minh-hoa");
  const notFound = (await page.locator("h1").first().innerText()).trim();
  await gotoLoaded(page, "/ho-so/constructor");
  await expect(page.locator("h1").first()).toHaveText(notFound);
  expect(leaks(await page.locator("body").innerText())).toEqual([]);
  // Planted control: a known identifier does not give the not-found heading.
  await gotoLoaded(page, "/ho-so/mh-01");
  await page.getByRole("heading", { name: "Vì sao có kết quả này" }).waitFor({ state: "visible", timeout: 30000 });
  await expect(page.locator("h1").first()).not.toHaveText(notFound);
});

test("planted control: a read made as the page arrives sees the loading state; a read after gotoLoaded sees the loaded page", async ({ page }) => {
  await page.goto("/ho-so/kb-dang-tai", { waitUntil: "commit" });
  await expect(page.getByText("Đang tải kết quả hồ sơ…").first()).toBeVisible();
  await gotoLoaded(page, "/ho-so/kb-dang-tai");
  expect(await page.locator("body").innerText()).not.toContain("Đang tải kết quả hồ sơ…");
  await expect(page.getByRole("heading", { name: "Vì sao có kết quả này" })).toBeVisible();
});

// On a screen state the status needles are looked for only outside the API value elements, by the same whole-number
// rule as `leaks`; every other forbidden text is looked for everywhere, inside the value elements too.
export function screenLeaks(outsideValues: string, values: readonly string[]): string[] {
  const everywhere = [outsideValues, ...values].join("\n");
  const textual = leaks(everywhere).filter((needle) => !STATUS_NEEDLES.includes(needle));
  const statuses = STATUS_NEEDLES.filter((needle) => holdsStatus(outsideValues, needle));
  return [...textual, ...statuses];
}

test("an unknown app path shows the own not-found page with nothing technical", async ({ page }) => {
  const response = await page.goto("/duong-dan-khong-co-minh-hoa");
  expect(response?.status()).toBe(404);
  const text = await page.locator("body").innerText();
  expect(text).toContain("Không tìm thấy trang này.");
  expect(text).toContain("Về trang tra cứu");
  expect(leaks(text)).toEqual([]);
});

test("the lookup page shows nothing technical", async ({ page }) => {
  await page.goto("/");
  expect(leaks(await page.locator("body").innerText())).toEqual([]);
});

test("the proxy route refuses any method but POST, with no detail in its body", async ({ request }) => {
  const response = await request.get("/api/ho-so/mh-01/kich-ban");
  expect(response.status()).toBe(405);
  expect(leaks(await response.text())).toEqual([]);
});

test("planted control: a text with a host, a port and a missing value is caught", () => {
  expect(leaks("Lỗi: undefined tại http://127.0.0.1:8000")).toEqual(["undefined", "127.0.0.1", ":8000", "http://"]);
});

// The text of the page outside the API value elements, and the text of each value element, scripts left out.
async function screenTexts(page: Page): Promise<{ outside: string; values: string[] }> {
  return page.evaluate(() => {
    const copy = document.body.cloneNode(true) as HTMLElement;
    copy.querySelectorAll("script, style, template, noscript").forEach((node) => node.remove());
    const values = Array.from(copy.querySelectorAll("[data-api-path]")).map((node) => node.textContent ?? "");
    copy.querySelectorAll("[data-api-path]").forEach((node) => node.remove());
    return { outside: copy.textContent ?? "", values };
  });
}

// Every state of the screens on the fixtures: the address, and whether a run of the What-if panel is made there.
const STATES: ReadonlyArray<{ path: string; run: boolean }> = [
  { path: "/", run: false },
  { path: "/?kich-ban=kb-danh-sach-rong", run: false },
  { path: "/ho-so/mh-01", run: false },
  { path: "/ho-so/mh-02", run: false },
  { path: "/ho-so/mh-03", run: false },
  { path: "/ho-so/mh-ho-so-minh-hoa-co-ma-rat-dai-de-kiem-tra-viec-xuong-dong-01", run: false },
  { path: "/ho-so/kb-dang-tai", run: false },
  { path: "/ho-so/khong-co-minh-hoa", run: false },
  { path: `/ho-so/${"a".repeat(65)}`, run: false },
  { path: "/ho-so/kb-mat-ket-noi", run: false },
  { path: "/ho-so/kb-chua-san-sang", run: false },
  { path: "/ho-so/kb-tu-choi-danh-gia", run: false },
  { path: "/ho-so/kb-quy-tac-loi", run: false },
  { path: "/ho-so/kb-loi-he-thong", run: false },
  { path: "/ho-so/kb-sai-phien-ban", run: false },
  { path: "/ho-so/kb-khong-mo-phong", run: false },
  { path: "/ho-so/kb-khong-phai-phong-bi", run: false },
  { path: "/ho-so/kb-duong-dan-sai", run: false },
  { path: "/ho-so/kb-loi-hien-thi", run: false },
  { path: "/ho-so/mh-01", run: true },
  { path: "/ho-so/mh-02", run: true },
  { path: "/ho-so/mh-03", run: true },
  { path: "/ho-so/kb-khong-doi", run: true },
  { path: "/ho-so/kb-khong-han-muc", run: true },
  { path: "/ho-so/kb-tu-choi-tinh", run: true },
  { path: "/ho-so/kb-yeu-cau-sai", run: true },
  { path: "/ho-so/kb-cho-kich-ban", run: true },
];

// The state whose component throws: its own error boundary is drawn after the loading state is replaced, so a read
// there waits for the heading of the page language.
const THROWS_PATH = "/ho-so/kb-loi-hien-thi";
// The error heading and the system-fault sentence of the error boundary, written here by hand.
const ERROR_HEADING: Readonly<Record<"vi" | "en", string>> = { vi: "Đã xảy ra sự cố", en: "Something went wrong" };
const SYSTEM_FAULT_EN =
  "The system ran into a problem while handling this request. Please try again later; if it still fails, tell the administrator.";

async function gotoState(page: Page, path: string, language: "vi" | "en"): Promise<void> {
  if (path === THROWS_PATH) {
    await gotoErrorPage(page, path, ERROR_HEADING[language]);
  } else {
    await gotoLoaded(page, path);
  }
}

test("every fixture state on the screens shows nothing technical", async ({ page }) => {
  // Planted controls: a status outside the values and a missing value inside them are caught; served digits are not.
  expect(screenLeaks("Lỗi 500 khi tải", [])).toEqual(["500"]);
  expect(screenLeaks("Khoảng hệ thống chấp nhận", ["500", "1.500.000,5"])).toEqual([]);
  expect(screenLeaks("thường gặp (25.000 – 1.500.000,5)", [])).toEqual([]);
  expect(screenLeaks("", ["null điểm"])).toEqual(["null"]);
  test.setTimeout(180000);
  for (const state of STATES) {
    await gotoState(page, state.path, "vi");
    if (state.run) {
      await fillScenario(page, state.path, "vi");
      await page.getByRole("button", { name: "Chạy kịch bản" }).click();
      if (state.path === "/ho-so/kb-cho-kich-ban") {
        // ST-8: read while the run is held.
        const held = await screenTexts(page);
        expect(screenLeaks(held.outside, held.values), `${state.path} pending`).toEqual([]);
      }
      await expect(page.locator("[aria-busy=\"true\"]")).toHaveCount(0, { timeout: 10000 });
    }
    const texts = await screenTexts(page);
    expect(screenLeaks(texts.outside, texts.values), state.path).toEqual([]);
  }
});

test("on English pages every fixture state and the own not-found page show nothing technical", async ({ page, baseURL }) => {
  // Planted control: the English pages use the same helper, so a status outside the values is still caught.
  expect(screenLeaks("Error 500 while loading", [])).toEqual(["500"]);
  test.setTimeout(120000);
  await page.context().addCookies([{ name: "credit09-lang", value: "en", url: baseURL ?? "" }]);
  const notFound = await page.goto("/duong-dan-khong-co-minh-hoa");
  expect(notFound?.status()).toBe(404);
  const notFoundText = await page.locator("body").innerText();
  expect(notFoundText).toContain("This page cannot be found.");
  expect(notFoundText).toContain("Back to profile lookup");
  expect(leaks(notFoundText)).toEqual([]);
  for (const state of STATES) {
    await gotoState(page, state.path, "en");
    if (state.run) {
      await fillScenario(page, state.path, "en");
      await page.getByRole("button", { name: "Run scenario" }).click();
      await expect(page.locator("[aria-busy=\"true\"]")).toHaveCount(0, { timeout: 10000 });
    }
    const texts = await screenTexts(page);
    expect(screenLeaks(texts.outside, texts.values), `${state.path} en`).toEqual([]);
    if (state.path === THROWS_PATH) {
      const body = await page.locator("body").innerText();
      expect(body, `${state.path} en`).toContain(ERROR_HEADING.en);
      expect(body, `${state.path} en`).toContain(SYSTEM_FAULT_EN);
    }
  }
});

// The loading page and a held run are read while they are shown: the loading page as the page arrives, the held run
// right after Run is pressed, while its busy state stands.
const LOADING: Readonly<Record<"vi" | "en", string>> = { vi: "Đang tải kết quả hồ sơ…", en: "Loading the profile result…" };
const HELD_RUN: Readonly<Record<"vi" | "en", { typed: string; run: string }>> = {
  vi: { typed: "200.000", run: "Chạy kịch bản" },
  en: { typed: "200,000", run: "Run scenario" },
};

for (const language of ["vi", "en"] as const) {
  test(`the loading page and a held run, read while they are shown, show nothing technical, ${language}`, async ({ page, baseURL }) => {
    await page.context().addCookies([{ name: "credit09-lang", value: language, url: baseURL ?? "" }]);
    await page.goto("/ho-so/kb-dang-tai", { waitUntil: "commit" });
    await expect(page.getByText(LOADING[language]).first()).toBeVisible();
    const loading = await screenTexts(page);
    expect(loading.outside, "the read is made on the loading page").toContain(LOADING[language]);
    expect(screenLeaks(loading.outside, loading.values), "kb-dang-tai loading").toEqual([]);
    await gotoLoaded(page, "/ho-so/kb-cho-kich-ban");
    await page.locator("#kich-ban-truong-0").fill(HELD_RUN[language].typed);
    await page.getByRole("button", { name: HELD_RUN[language].run }).click();
    await expect(page.locator("[aria-busy=\"true\"]")).not.toHaveCount(0);
    const held = await screenTexts(page);
    expect(screenLeaks(held.outside, held.values), "kb-cho-kich-ban held").toEqual([]);
  });
}

test("planted control: a missing-value text planted into the loading page is caught", async ({ page }) => {
  await page.goto("/ho-so/kb-dang-tai", { waitUntil: "commit" });
  await expect(page.getByText(LOADING.vi).first()).toBeVisible();
  await page.evaluate(() => {
    const planted = document.createElement("p");
    planted.textContent = "undefined";
    document.body.append(planted);
  });
  const texts = await screenTexts(page);
  expect(screenLeaks(texts.outside, texts.values)).toContain("undefined");
});

test("a component that throws shows the own error boundary with no detail", async ({ page }) => {
  // Planted control: the text of the framework's own error page is caught by the same helper.
  expect(leaks("Application error: a server-side exception has occurred"))
    .toEqual(["Application error", "server-side exception"]);
  expect(leaks("Internal Server Error")).toEqual(["Internal Server Error"]);
  await gotoErrorPage(page, "/ho-so/kb-loi-hien-thi", "Đã xảy ra sự cố");
  const text = await page.locator("body").innerText();
  expect(text).toContain("Đã xảy ra sự cố");
  expect(text).toContain("Hệ thống đang gặp sự cố khi xử lý yêu cầu này. Vui lòng thử lại sau; nếu vẫn lỗi, báo cho người quản trị.");
  expect(text).not.toContain("khong-phai-danh-sach");
  expect(leaks(text)).toEqual([]);
});
