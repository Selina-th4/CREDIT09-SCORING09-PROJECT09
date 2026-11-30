import { expect, type Page, test } from "@playwright/test";

// T-4 leakage: no code, URL, host, port, HTTP status, exception or framework text, and none of the texts a
// missing value would print, on any page the interface can show.

const FORBIDDEN: readonly string[] = [
  "undefined", "null", "NaN", "Infinity", "[object Object]", "127.0.0.1", "localhost", ":8000", "http://",
  "https://", "Next.js", "This page could not be found", "Internal Server Error", "Error:", "404", "500",
  "Application error", "server-side exception",
];

export function leaks(text: string): string[] {
  return FORBIDDEN.filter((needle) => text.includes(needle));
}

// The two HTTP status needles are also digits that a served number can hold ("500", "1.500.000,5"). On a screen
// state they are looked for only outside the API value elements and only as whole numbers; every other forbidden
// text is looked for everywhere, inside the value elements too.
const STATUS_NEEDLES: readonly string[] = ["404", "500"];

export function screenLeaks(outsideValues: string, values: readonly string[]): string[] {
  const everywhere = [outsideValues, ...values].join("\n");
  const textual = leaks(everywhere).filter((needle) => !STATUS_NEEDLES.includes(needle));
  const statuses = STATUS_NEEDLES.filter((needle) => new RegExp(`(^|[^0-9.,])${needle}($|[^0-9.,])`).test(outsideValues));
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
  expect(leaks("Lỗi: undefined tại http://127.0.0.1:8000")).toEqual(["undefined", "127.0.0.1", ":8000", "http://", "Error:"].filter((n) => n !== "Error:"));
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
  { path: "/ho-so/kb-tu-choi-tinh", run: true },
  { path: "/ho-so/kb-yeu-cau-sai", run: true },
  { path: "/ho-so/kb-cho-kich-ban", run: true },
];

test("every fixture state on the screens shows nothing technical", async ({ page }) => {
  // Planted controls: a status outside the values and a missing value inside them are caught; served digits are not.
  expect(screenLeaks("Lỗi 500 khi tải", [])).toEqual(["500"]);
  expect(screenLeaks("Khoảng hệ thống chấp nhận", ["500", "1.500.000,5"])).toEqual([]);
  expect(screenLeaks("thường gặp (25.000 – 1.500.000,5)", [])).toEqual([]);
  expect(screenLeaks("", ["null điểm"])).toEqual(["null"]);
  test.setTimeout(120000);
  for (const state of STATES) {
    await page.goto(state.path);
    if (state.run) {
      await page.getByLabel("Thu nhập minh hoạ", { exact: true }).fill("200.000");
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
    await page.goto(state.path);
    if (state.run) {
      await page.locator("#kich-ban-truong-0").fill("200,000");
      await page.getByRole("button", { name: "Run scenario" }).click();
      await expect(page.locator("[aria-busy=\"true\"]")).toHaveCount(0, { timeout: 10000 });
    }
    const texts = await screenTexts(page);
    expect(screenLeaks(texts.outside, texts.values), `${state.path} en`).toEqual([]);
  }
});

test("a component that throws shows the own error boundary with no detail", async ({ page }) => {
  // Planted control: the text of the framework's own error page is caught by the same helper.
  expect(leaks("Application error: a server-side exception has occurred"))
    .toEqual(["Application error", "server-side exception"]);
  expect(leaks("Internal Server Error")).toEqual(["Internal Server Error"]);
  await page.goto("/ho-so/kb-loi-hien-thi");
  const text = await page.locator("body").innerText();
  expect(text).toContain("Đã xảy ra sự cố");
  expect(text).toContain("Hệ thống đang gặp sự cố khi xử lý yêu cầu này. Vui lòng thử lại sau; nếu vẫn lỗi, báo cho người quản trị.");
  expect(text).not.toContain("khong-phai-danh-sach");
  expect(leaks(text)).toEqual([]);
});
