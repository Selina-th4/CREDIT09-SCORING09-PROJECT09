import { expect, type Page, test } from "@playwright/test";

import { waitForRunOutcome } from "./support/page-checks";

// The keyboard walk: the Tab order of the lookup page and of a profile page equals the order written below by hand;
// each focused element shows its focus ring and is not hidden by the top bar; Enter in a What-if input runs the
// scenario; after a run the focus is on the result heading (evaluated) or on the refusal notice (refused).

test.skip(process.env["CREDIT09_FIXTURE_MODE"] === "off", "runs on the fixtures only");

test.use({ viewport: { width: 1440, height: 900 } });

// Screen texts, written here by hand (never read from the copy module).
const INCOME_LABEL = "Thu nhập minh hoạ";
const RESULT_HEADING = "Kết quả kịch bản";
const EXPLANATION_HEADING = "Vì sao có kết quả này";

// The focus targets of the top bar, as the descriptor below writes them; the settings button is named by its visible
// word and carries no aria-label, and its closed panel holds no focus target. The lookup page holds its own labelled
// search form, so its top bar draws no search.
const TOP_BAR = [
  "a[href=/]",
  "input[name=ma][type=search][aria-label=Mã hồ sơ]",
  "button[type=button]",
];
const TOP_BAR_LOOKUP = ["a[href=/]", "button[type=button]"];
// The three ledger figures (score, grade, limit), each one stop after the top bar and before the first reason.
const LEDGER_STOPS = ["p", "div", "p"];

// The ledger stops of the page: each must be named by the label heading of its own cell.
async function ledgerStopProblems(page: Page): Promise<string[]> {
  return page.evaluate(() => {
    const problems: string[] = [];
    const ledger = document.querySelector("main section");
    const stops = ledger === null ? [] : Array.from(ledger.querySelectorAll<HTMLElement>("[tabindex=\"0\"]"));
    if (stops.length !== 3) {
      problems.push(`${stops.length} ledger stops, not 3`);
    }
    stops.forEach((stop, index) => {
      const label = document.getElementById(stop.getAttribute("aria-labelledby") ?? "");
      const cell = stop.parentElement;
      if (label === null || label.tagName !== "H2" || cell === null || !cell.contains(label) || (label.textContent ?? "").trim() === "") {
        problems.push(`stop ${index}: not named by the label of its own cell`);
      }
    });
    return problems;
  });
}
const SETTINGS_LABEL = "Cài đặt";

async function openProfile(page: Page, path: string): Promise<void> {
  await page.goto(path);
  await page.getByRole("heading", { name: EXPLANATION_HEADING }).waitFor({ state: "visible", timeout: 30000 });
}

// Whether the element of the locator holds the focus.
async function holdsFocus(page: Page, selector: string): Promise<boolean> {
  return page.locator(selector).first().evaluate((element) => element === document.activeElement);
}

// tag, #id, then the name, type, href and aria-label attributes that are present.
async function focusDescriptor(page: Page): Promise<string> {
  return page.evaluate(() => {
    const element = document.activeElement;
    if (element === null || element === document.body) {
      return "body";
    }
    const parts = [element.tagName.toLowerCase()];
    if (element.id !== "") {
      parts.push(`#${element.id}`);
    }
    for (const name of ["name", "type", "href", "aria-label"]) {
      const value = element.getAttribute(name);
      if (value !== null) {
        parts.push(`[${name}=${value}]`);
      }
    }
    return parts.join("");
  });
}

// The focus ring of the focused element, and whether it lies below the top bar when the element is outside it.
async function focusProblems(page: Page, label: string): Promise<string[]> {
  const found = await page.evaluate(() => {
    const element = document.activeElement as HTMLElement | null;
    if (element === null) {
      return { ring: false, covered: false };
    }
    const style = getComputedStyle(element);
    const header = document.querySelector("header");
    const inHeader = header !== null && header.contains(element);
    // The top of the focus ring: the element's top less the outline width and its offset.
    const reach = Number.parseFloat(style.outlineWidth) + Number.parseFloat(style.outlineOffset);
    const ringTop = element.getBoundingClientRect().top - (Number.isNaN(reach) ? 0 : reach);
    const headerBottom = header === null ? 0 : header.getBoundingClientRect().bottom;
    return { ring: style.outlineStyle !== "none" && style.outlineWidth === "2px", covered: !inHeader && ringTop < headerBottom - 1 };
  });
  const problems: string[] = [];
  if (!found.ring) {
    problems.push(`${label}: no 2 px focus ring`);
  }
  if (found.covered) {
    problems.push(`${label}: hidden by the top bar`);
  }
  return problems;
}

async function tabWalk(page: Page, steps: number): Promise<{ order: string[]; problems: string[] }> {
  const order: string[] = [];
  const problems: string[] = [];
  for (let step = 0; step < steps; step += 1) {
    await page.keyboard.press("Tab");
    const descriptor = await focusDescriptor(page);
    order.push(descriptor);
    problems.push(...await focusProblems(page, descriptor));
  }
  return { order, problems };
}

// The first position where the walked order differs from the expected one, or -1.
export function firstMismatch(walked: readonly string[], expected: readonly string[]): number {
  const length = Math.max(walked.length, expected.length);
  for (let index = 0; index < length; index += 1) {
    if (walked[index] !== expected[index]) {
      return index;
    }
  }
  return -1;
}

test("the lookup page is walked by Tab in reading order", async ({ page }) => {
  await page.goto("/");
  const links = await page.locator(".profile-list a").evaluateAll((nodes) => nodes.map((node) => node.getAttribute("href") ?? ""));
  expect(links.length).toBeGreaterThan(0);
  const expected = [...TOP_BAR_LOOKUP, "input#ma-ho-so[name=ma][type=search]", ...links.map((href) => `a[href=${href}]`)];
  const walk = await tabWalk(page, expected.length);
  expect(firstMismatch(walk.order, expected), walk.order.join(" → ")).toBe(-1);
  expect(walk.problems).toEqual([]);
});

test("a profile page is walked by Tab in reading order, ending at the run button", async ({ page }) => {
  await openProfile(page, "/ho-so/mh-01");
  const expected = [
    ...TOP_BAR,
    ...LEDGER_STOPS,
    "summary",
    "input#kich-ban-truong-0",
    "input#kich-ban-truong-1",
    "button[type=submit]",
  ];
  const walk = await tabWalk(page, expected.length);
  expect(firstMismatch(walk.order, expected), walk.order.join(" → ")).toBe(-1);
  expect(walk.problems).toEqual([]);
});

test("Enter in a What-if input runs the scenario and the focus moves to the result heading", async ({ page }) => {
  await openProfile(page, "/ho-so/mh-01");
  const input = page.getByLabel(INCOME_LABEL, { exact: true });
  await input.fill("200.000");
  await input.press("Enter");
  await page.getByRole("heading", { name: RESULT_HEADING }).waitFor({ state: "visible" });
  await expect.poll(() => focusDescriptor(page)).toBe("h3#ket-qua-kich-ban");
});

test("after a refused run the focus moves to the refusal notice", async ({ page }) => {
  await openProfile(page, "/ho-so/mh-03");
  const input = page.getByLabel(INCOME_LABEL, { exact: true });
  await input.fill("-5");
  await input.press("Enter");
  await waitForRunOutcome(page, null);
  await expect.poll(() => focusDescriptor(page)).toBe("div#kich-ban-thong-bao");
});

test("the settings menu opens by keyboard, its radios are reached by Tab, and Escape returns the focus to its button", async ({ page }) => {
  await openProfile(page, "/ho-so/mh-01");
  const button = page.getByRole("button", { name: SETTINGS_LABEL });
  await button.focus();
  await page.keyboard.press("Enter");
  await expect(button).toHaveAttribute("aria-expanded", "true");
  await page.keyboard.press("Tab");
  await expect.poll(() => focusDescriptor(page)).toMatch(/^input.*\[type=radio\]/);
  expect(await focusProblems(page, "first radio")).toEqual([]);
  await page.keyboard.press("Escape");
  await expect(button).toHaveAttribute("aria-expanded", "false");
  expect(await holdsFocus(page, "button[aria-controls]")).toBe(true);
});

test("planted control: a focus left on another element after Escape is caught", async ({ page }) => {
  await openProfile(page, "/ho-so/mh-01");
  const button = page.getByRole("button", { name: SETTINGS_LABEL });
  await button.focus();
  await page.keyboard.press("Enter");
  await page.keyboard.press("Escape");
  await page.locator("#kich-ban-truong-0").focus();
  expect(await holdsFocus(page, "button[aria-controls]")).toBe(false);
});

for (const [language, explanation] of [["vi", EXPLANATION_HEADING], ["en", "Why this result"]] as const) {
  test(`each ledger figure is one stop named by its own cell label, ${language}`, async ({ page, baseURL }) => {
    await page.context().addCookies([{ name: "credit09-lang", value: language, url: baseURL ?? "" }]);
    await page.goto("/ho-so/mh-01");
    await page.getByRole("heading", { name: explanation }).waitFor({ state: "visible", timeout: 30000 });
    expect(await ledgerStopProblems(page)).toEqual([]);
    const labels = await page.locator("main section").first().locator("h2").all();
    expect(labels).toHaveLength(3);
    for (const heading of labels) {
      const name = (await heading.innerText()).trim();
      await expect(page.getByRole("group", { name })).toHaveCount(1);
    }
  });
}

test("planted control: a ledger stop that loses its label is caught", async ({ page }) => {
  await openProfile(page, "/ho-so/mh-01");
  expect(await ledgerStopProblems(page)).toEqual([]);
  await page.evaluate(() => {
    document.querySelector("main section [tabindex=\"0\"]")?.removeAttribute("aria-labelledby");
  });
  expect(await ledgerStopProblems(page)).toEqual(["stop 0: not named by the label of its own cell"]);
});

test("planted control: a walk of a page with a stop added before the search form is caught at that place", async ({ page }) => {
  await page.goto("/");
  const links = await page.locator(".profile-list a").evaluateAll((nodes) => nodes.map((node) => node.getAttribute("href") ?? ""));
  const expected = [...TOP_BAR_LOOKUP, "input#ma-ho-so[name=ma][type=search]", ...links.map((href) => `a[href=${href}]`)];
  await page.evaluate(() => {
    const planted = document.createElement("button");
    planted.type = "button";
    planted.textContent = "planted";
    document.querySelector("main")?.prepend(planted);
  });
  const walk = await tabWalk(page, expected.length);
  expect(firstMismatch(walk.order, expected)).toBe(TOP_BAR_LOOKUP.length);
});

// Screen texts of the top-bar search hint, written here by hand (never read from the copy module).
const SEARCH_HINT = { vi: "Mã hồ sơ", en: "Profile ID" } as const;

// The top-bar search input of the page: whether its visible hint equals its label in the page language.
async function searchHintProblems(page: Page, hint: string): Promise<string[]> {
  return page.locator("header input[name=ma][type=search]").evaluate((input, wanted) => {
    const problems: string[] = [];
    if (input.getAttribute("placeholder") !== wanted) {
      problems.push(`the search hint is ${JSON.stringify(input.getAttribute("placeholder"))}, not "${wanted}"`);
    }
    if (input.getAttribute("aria-label") !== wanted) {
      problems.push(`the search label is ${JSON.stringify(input.getAttribute("aria-label"))}, not "${wanted}"`);
    }
    return problems;
  }, hint);
}

for (const [language, explanation] of [["vi", EXPLANATION_HEADING], ["en", "Why this result"]] as const) {
  test(`the top-bar search shows a visible hint equal to its label, ${language}`, async ({ page, baseURL }) => {
    await page.context().addCookies([{ name: "credit09-lang", value: language, url: baseURL ?? "" }]);
    await page.goto("/ho-so/mh-01");
    await page.getByRole("heading", { name: explanation }).waitFor({ state: "visible", timeout: 30000 });
    expect(await searchHintProblems(page, SEARCH_HINT[language])).toEqual([]);
  });
}

test("planted control: a top-bar search with no hint is caught", async ({ page }) => {
  await openProfile(page, "/ho-so/mh-01");
  await page.locator("header input[name=ma][type=search]").evaluate((input) => {
    input.removeAttribute("placeholder");
  });
  expect((await searchHintProblems(page, SEARCH_HINT.vi)).length).toBeGreaterThan(0);
});

async function menuOpen(page: Page): Promise<boolean> {
  return (await page.getByRole("button", { name: SETTINGS_LABEL }).getAttribute("aria-expanded")) === "true";
}

test("a click outside the open settings panel closes it; planted control: a click inside the panel keeps it open", async ({ page }) => {
  await openProfile(page, "/ho-so/mh-01");
  await page.getByRole("button", { name: SETTINGS_LABEL }).click();
  expect(await menuOpen(page)).toBe(true);
  const panelId = await page.getByRole("button", { name: SETTINGS_LABEL }).getAttribute("aria-controls");
  await page.locator(`[id="${panelId ?? ""}"] legend`).first().click();
  expect(await menuOpen(page)).toBe(true);
  await page.getByRole("heading", { name: EXPLANATION_HEADING }).click();
  await expect.poll(() => menuOpen(page)).toBe(false);
});

test("Tab out of the open settings panel closes it; planted control: Tab between its radio groups keeps it open", async ({ page }) => {
  await openProfile(page, "/ho-so/mh-01");
  const button = page.getByRole("button", { name: SETTINGS_LABEL });
  await button.focus();
  await page.keyboard.press("Enter");
  expect(await menuOpen(page)).toBe(true);
  const panelId = (await button.getAttribute("aria-controls")) ?? "";
  const focusInPanel = () => page.evaluate((id) => document.getElementById(id)?.contains(document.activeElement) ?? false, panelId);
  await page.keyboard.press("Tab");
  expect(await focusInPanel()).toBe(true);
  await page.keyboard.press("Tab");
  expect(await focusInPanel()).toBe(true);
  expect(await menuOpen(page)).toBe(true);
  for (let press = 0; press < 5 && await focusInPanel(); press += 1) {
    await page.keyboard.press("Tab");
  }
  expect(await focusInPanel()).toBe(false);
  await expect.poll(() => menuOpen(page)).toBe(false);
});
