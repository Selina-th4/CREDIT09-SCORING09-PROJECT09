import { expect, type Page, test } from "@playwright/test";

// The keyboard walk: the Tab order of the lookup page and of a profile page equals the order written below by hand;
// each focused element shows its focus ring and is not hidden by the top bar; Enter in a What-if input runs the
// scenario; after a run the focus is on the result heading (evaluated) or on the refusal notice (refused).

test.skip(process.env["CREDIT09_FIXTURE_MODE"] === "off", "runs on the fixtures only");

test.use({ viewport: { width: 1440, height: 900 } });

// Screen texts, written here by hand (never read from the copy module).
const INCOME_LABEL = "Thu nhập minh hoạ";
const RESULT_HEADING = "Kết quả kịch bản";

// The focus targets of the top bar, as the descriptor below writes them; the settings button is named by its visible
// word and carries no aria-label, and its closed panel holds no focus target.
const TOP_BAR = [
  "a[href=/]",
  "input[name=ma][type=search][aria-label=Mã hồ sơ]",
  "button[type=button]",
];
const SETTINGS_LABEL = "Cài đặt";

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
    const top = element.getBoundingClientRect().top;
    const headerBottom = header === null ? 0 : header.getBoundingClientRect().bottom;
    return { ring: style.outlineStyle !== "none" && style.outlineWidth === "2px", covered: !inHeader && top < headerBottom - 1 };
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
  const expected = [...TOP_BAR, "input#ma-ho-so[name=ma][type=search]", ...links.map((href) => `a[href=${href}]`)];
  const walk = await tabWalk(page, expected.length);
  expect(walk.order).toEqual(expected);
  expect(walk.problems).toEqual([]);
});

test("a profile page is walked by Tab in reading order, ending at the run button", async ({ page }) => {
  await page.goto("/ho-so/mh-01");
  const expected = [
    ...TOP_BAR,
    "summary",
    "input#kich-ban-truong-0",
    "input#kich-ban-truong-1",
    "button[type=submit]",
  ];
  const walk = await tabWalk(page, expected.length);
  expect(walk.order).toEqual(expected);
  expect(walk.problems).toEqual([]);
});

test("Enter in a What-if input runs the scenario and the focus moves to the result heading", async ({ page }) => {
  await page.goto("/ho-so/mh-01");
  const input = page.getByLabel(INCOME_LABEL, { exact: true });
  await input.fill("200.000");
  await input.press("Enter");
  await page.getByRole("heading", { name: RESULT_HEADING }).waitFor({ state: "visible" });
  await expect.poll(() => focusDescriptor(page)).toBe("h3#ket-qua-kich-ban");
});

test("after a refused run the focus moves to the refusal notice", async ({ page }) => {
  await page.goto("/ho-so/mh-03");
  const input = page.getByLabel(INCOME_LABEL, { exact: true });
  await input.fill("-5");
  await input.press("Enter");
  await page.getByRole("alert").first().waitFor({ state: "visible" });
  await expect.poll(() => focusDescriptor(page)).toBe("div#kich-ban-thong-bao");
});

test("the settings menu opens by keyboard, its radios are reached by Tab, and Escape returns the focus to its button", async ({ page }) => {
  await page.goto("/ho-so/mh-01");
  const button = page.getByRole("button", { name: SETTINGS_LABEL });
  await button.focus();
  await page.keyboard.press("Enter");
  await expect(button).toHaveAttribute("aria-expanded", "true");
  await page.keyboard.press("Tab");
  await expect.poll(() => focusDescriptor(page)).toMatch(/^input.*\[type=radio\]/);
  expect(await focusProblems(page, "first radio")).toEqual([]);
  await page.keyboard.press("Escape");
  await expect(button).toHaveAttribute("aria-expanded", "false");
  await expect(button).toBeFocused();
});

test("planted control: a walk in another order than the expected one is caught", () => {
  const expected = [...TOP_BAR, "summary"];
  const swapped = [TOP_BAR[0] ?? "", TOP_BAR[2] ?? "", TOP_BAR[1] ?? "", "summary"];
  expect(firstMismatch(expected, expected)).toBe(-1);
  expect(firstMismatch(swapped, expected)).toBe(1);
});
