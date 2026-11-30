import { expect, type Page, test } from "@playwright/test";

// T-9 language: with no language cookie the pages are in Vietnamese; the settings menu sets English and the page
// text, the lang attribute and the cookie follow; a reload keeps the choice; an unknown cookie value gives
// Vietnamese; typed What-if values stay across a switch; English units on a fixture profile. Planted controls show
// that each check catches what it guards.

test.skip(process.env["CREDIT09_FIXTURE_MODE"] === "off", "runs on the fixtures only");

const COOKIE = "credit09-lang";

// Screen texts, written here by hand (never read from the copy module).
const LOOKUP_VI = "Tra cứu hồ sơ";
const LOOKUP_EN = "Profile lookup";
const SETTINGS_VI = "Cài đặt";
const SETTINGS_EN = "Settings";
const ENGLISH = "English";
const BADGE_EN = "Simulated";
const FOOTER_EN =
  "The score, grade and limit above are simulated results for research, not an official credit score, not a policy and not an offer of credit.";

async function langOf(page: Page): Promise<string | null> {
  return page.locator("html").getAttribute("lang");
}

async function setCookie(page: Page, value: string): Promise<void> {
  await page.context().addCookies([{ name: COOKIE, value, url: page.url() }]);
}

async function chooseEnglish(page: Page): Promise<void> {
  await page.getByRole("button", { name: SETTINGS_VI }).click();
  await page.getByRole("radio", { name: ENGLISH }).check();
  await expect.poll(() => langOf(page)).toBe("en");
}

test("with no language cookie the pages are in Vietnamese", async ({ page }) => {
  await page.goto("/");
  expect(await langOf(page)).toBe("vi");
  await expect(page.getByRole("heading", { level: 1, name: LOOKUP_VI })).toBeVisible();
});

test("the settings menu sets English; the text, the lang attribute and the cookie follow, and a reload keeps them", async ({ page }) => {
  await page.goto("/");
  await chooseEnglish(page);
  await expect(page.getByRole("heading", { level: 1, name: LOOKUP_EN })).toBeVisible();
  const cookies = await page.context().cookies();
  expect(cookies.find((cookie) => cookie.name === COOKIE)?.value).toBe("en");
  await page.reload();
  expect(await langOf(page)).toBe("en");
  await expect(page.getByRole("button", { name: SETTINGS_EN })).toBeVisible();
});

test("an unknown cookie value gives Vietnamese; planted control: the value en gives English", async ({ page }) => {
  await page.goto("/");
  await setCookie(page, "fr");
  await page.reload();
  expect(await langOf(page)).toBe("vi");
  await setCookie(page, "en");
  await page.reload();
  expect(await langOf(page)).toBe("en");
});

test("the typed What-if values stay across a language switch", async ({ page }) => {
  await page.goto("/ho-so/mh-01");
  const input = page.locator("#kich-ban-truong-0");
  await input.fill("200.000");
  await chooseEnglish(page);
  await expect(input).toHaveValue("200.000");
});

test("an English fixture profile shows English units, badges and footer", async ({ page }) => {
  await page.goto("/");
  await setCookie(page, "en");
  await page.goto("/ho-so/mh-01");
  expect(await langOf(page)).toBe("en");
  await expect(page.locator('[data-api-path="result.limit"]')).toHaveText(/ CU$/);
  const points = await page.locator('[data-api-path$=".points"]').allInnerTexts();
  expect(points.length).toBeGreaterThan(0);
  for (const text of points) {
    expect(text, text).toMatch(/ pts$/);
  }
  const ledger = await page.locator("section").first().innerText();
  expect(ledger).toContain(BADGE_EN);
  expect(await page.locator("footer").innerText()).toContain(FOOTER_EN);
  // Planted control: a Vietnamese unit is caught by the same pattern.
  expect("21,5 điểm").not.toMatch(/ pts$/);
});

// English values of the fixture mh-01, written here by hand from its served digits.
const MH01_EN: ReadonlyArray<readonly [string, string]> = [
  ["result.shown_score", "612.3"],
  ["result.reason_codes.0.points", "+21.5 pts"],
  ["result.limit", "150,000 CU"],
];

test("hand-written English values of mh-01: the score, one reason and one amount", async ({ page }) => {
  await page.goto("/");
  await setCookie(page, "en");
  await page.goto("/ho-so/mh-01");
  for (const [path, text] of MH01_EN) {
    await expect(page.locator(`[data-api-path="${path}"]`).first(), path).toHaveText(text);
  }
  // Planted control: the Vietnamese text of the same score is not the English one.
  expect("612,3").not.toBe(MH01_EN[0]?.[1]);
});
