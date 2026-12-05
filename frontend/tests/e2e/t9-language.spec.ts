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

test("with no language cookie the pages are in Vietnamese; planted control: the English cookie fails the same check", async ({ page }) => {
  await page.goto("/");
  expect(await langOf(page)).toBe("vi");
  await expect(page.getByRole("heading", { level: 1, name: LOOKUP_VI })).toBeVisible();
  await setCookie(page, "en");
  await page.reload();
  expect(await langOf(page)).not.toBe("vi");
  await expect(page.getByRole("heading", { level: 1, name: LOOKUP_VI })).toHaveCount(0);
});

test("the settings menu sets English; the text, the lang attribute and the cookie follow, and a reload keeps them; planted control: a reload with the cookie removed fails the same check", async ({ page }) => {
  await page.goto("/");
  await chooseEnglish(page);
  await expect(page.getByRole("heading", { level: 1, name: LOOKUP_EN })).toBeVisible();
  const cookies = await page.context().cookies();
  expect(cookies.find((cookie) => cookie.name === COOKIE)?.value).toBe("en");
  await page.reload();
  expect(await langOf(page)).toBe("en");
  await expect(page.getByRole("button", { name: SETTINGS_EN })).toBeVisible();
  await page.context().clearCookies();
  await page.reload();
  expect(await langOf(page)).not.toBe("en");
  await expect(page.getByRole("button", { name: SETTINGS_EN })).toHaveCount(0);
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

const EXPLANATION_VI = "Vì sao có kết quả này";
const RUN_VI = "Chạy kịch bản";
const RUN_EN = "Run scenario";

async function openProfile(page: Page, path: string): Promise<void> {
  await page.goto(path);
  await page.getByRole("heading", { name: EXPLANATION_VI }).waitFor({ state: "visible", timeout: 30000 });
}

test("the typed What-if values stay across a language switch; planted control: a reload loses them", async ({ page }) => {
  await openProfile(page, "/ho-so/mh-01");
  const input = page.locator("#kich-ban-truong-0");
  await input.fill("200.000");
  await chooseEnglish(page);
  expect(await input.inputValue()).toBe("200.000");
  // A page that does not keep the typed value fails the same check.
  await page.reload();
  await input.waitFor({ state: "visible" });
  expect(await input.inputValue()).not.toBe("200.000");
});

// The first edit of the What-if request the page sends when the run button is pressed.
async function firstSentValue(page: Page, runLabel: string): Promise<unknown> {
  const sent = page.waitForRequest((request) => request.method() === "POST" && request.url().includes("/kich-ban"));
  await page.getByRole("button", { name: runLabel }).click();
  const body = JSON.parse((await sent).postData() ?? "{}") as { edits?: Array<{ value?: unknown }> };
  return body.edits?.[0]?.value;
}

test("a value typed before a switch is read by the grammar of the new page language (recorded behaviour)", async ({ page }) => {
  // "1.234" is one thousand two hundred thirty-four in Vietnamese and one point two three four in English.
  await openProfile(page, "/ho-so/mh-01");
  await page.locator("#kich-ban-truong-0").fill("1.234");
  await chooseEnglish(page);
  expect(await firstSentValue(page, RUN_EN)).toBe(1.234);
});

test("planted control: the same value with no switch is read by the Vietnamese grammar", async ({ page }) => {
  await openProfile(page, "/ho-so/mh-01");
  await page.locator("#kich-ban-truong-0").fill("1.234");
  expect(await firstSentValue(page, RUN_VI)).not.toBe(1.234);
});

// The radios of the open settings panel: drawn with the tokens (no browser default look), the border the field line.
async function radioProblems(page: Page): Promise<string[]> {
  return page.evaluate(() => {
    const probe = document.createElement("span");
    probe.style.color = "var(--field-line)";
    document.body.append(probe);
    const fieldLine = getComputedStyle(probe).color;
    probe.remove();
    const problems: string[] = [];
    for (const radio of Array.from(document.querySelectorAll<HTMLInputElement>("input[type=radio]"))) {
      const style = getComputedStyle(radio);
      if (style.appearance !== "none") {
        problems.push(`${radio.value}: appearance ${style.appearance}`);
      }
      if (!radio.checked && style.borderTopColor !== fieldLine) {
        problems.push(`${radio.value}: border ${style.borderTopColor}`);
      }
    }
    return problems;
  });
}

test("the settings radios are drawn with the tokens; planted control: a radio with the default look is caught", async ({ page }) => {
  await openProfile(page, "/ho-so/mh-01");
  await page.getByRole("button", { name: SETTINGS_VI }).click();
  expect(await page.locator("input[type=radio]").count()).toBe(4);
  expect(await radioProblems(page)).toEqual([]);
  await page.evaluate(() => {
    const radio = document.querySelector<HTMLInputElement>("input[type=radio]");
    if (radio !== null) {
      radio.style.appearance = "auto";
    }
  });
  expect((await radioProblems(page)).length).toBeGreaterThan(0);
});

test("an English fixture profile shows English units, badges and footer", async ({ page }) => {
  await page.goto("/");
  await setCookie(page, "en");
  await page.goto("/ho-so/mh-01");
  expect(await langOf(page)).toBe("en");
  // The ledger limit: its digits in the value element and the amount unit beside them, in the same figure.
  await expect(page.locator('main section [tabindex="0"]:has([data-api-path="result.limit"])')).toHaveText(/\sCU$/);
  const points = page.locator('[data-api-path$=".points"]');
  expect(await points.count()).toBeGreaterThan(0);
  expect(notEnglishPoints(await points.allInnerTexts())).toEqual([]);
  const ledger = await page.locator("section").first().innerText();
  expect(ledger).toContain(BADGE_EN);
  expect(await page.locator("footer").innerText()).toContain(FOOTER_EN);
  // Planted control: on the same page, a points value given the Vietnamese unit is caught by the same check.
  await points.first().evaluate((element) => {
    element.textContent = "21,5 điểm";
  });
  expect(notEnglishPoints(await points.allInnerTexts())).toEqual(["21,5 điểm"]);
});

// The points texts that do not end with the English points unit.
export function notEnglishPoints(texts: readonly string[]): string[] {
  return texts.map((text) => text.trim()).filter((text) => !/ pts$/.test(text));
}

// English values of the fixture mh-01, written here by hand from its served digits.
const MH01_EN: ReadonlyArray<readonly [string, string]> = [
  ["result.shown_score", "612.3"],
  ["result.reason_codes.0.points", "+21.5 pts"],
  ["result.limit", "150,000"],
];

// The pairs whose element text differs from the hand-written text.
async function textMismatches(page: Page, pairs: ReadonlyArray<readonly [string, string]>): Promise<string[]> {
  const mismatches: string[] = [];
  for (const [path, text] of pairs) {
    const shown = (await page.locator(`[data-api-path="${path}"]`).first().innerText()).trim();
    if (shown !== text) {
      mismatches.push(`${path}: "${shown}"`);
    }
  }
  return mismatches;
}

test("hand-written English values of mh-01: the score, one reason and one amount", async ({ page }) => {
  await page.goto("/");
  await setCookie(page, "en");
  await page.goto("/ho-so/mh-01");
  await page.getByRole("heading", { name: "Why this result" }).waitFor({ state: "visible", timeout: 30000 });
  expect(await textMismatches(page, MH01_EN)).toEqual([]);
  // Planted control: the Vietnamese text of the same score is caught on the English page.
  expect(await textMismatches(page, [["result.shown_score", "612,3"]])).toHaveLength(1);
});
