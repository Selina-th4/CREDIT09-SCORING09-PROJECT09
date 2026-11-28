import { expect, test } from "@playwright/test";

// T-4 leakage: no code, URL, host, port, HTTP status, exception or framework text, and none of the texts a
// missing value would print, on any page the interface can show.

const FORBIDDEN: readonly string[] = [
  "undefined", "null", "NaN", "Infinity", "[object Object]", "127.0.0.1", "localhost", ":8000", "http://",
  "https://", "Next.js", "This page could not be found", "Internal Server Error", "Error:", "404", "500",
];

export function leaks(text: string): string[] {
  return FORBIDDEN.filter((needle) => text.includes(needle));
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

test.fixme("every fixture state on the screens shows nothing technical (waits for the screens S1 to S3 of STEP 9.2)", async () => {});

test.fixme("a component that throws shows the own error boundary with no detail (waits for the S2 ledger of STEP 9.2 and assessment-render-throws.json)", async () => {});
