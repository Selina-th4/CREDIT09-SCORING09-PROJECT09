import { expect, type Page, test } from "@playwright/test";

import { gotoLoaded, PHONE_WIDTH, phoneWidthProblems } from "./support/page-checks";

// Text resize to 200 % with the text alone enlarged: every type token of the tokens file is doubled on the root, so
// every font size doubles while every box measure in px stays, as a browser's text-only zoom does. The grade chip of
// the ledger must then hold its line of text: its line box is not taller than its content box and the ink of its text
// stays inside that box. At normal size the chip keeps its own height. Chromium only; a phone browser's own text zoom
// is not reproduced (its steps, limits and its handling of text-size-adjust).

test.skip(process.env["CREDIT09_FIXTURE_MODE"] === "off", "runs on the fixtures only");

type Language = "vi" | "en";
type Theme = "light" | "dark";

const STRESS_PATH = "/ho-so/mh-ho-so-minh-hoa-co-ma-rat-dai-de-kiem-tra-viec-xuong-dong-01";
const ROUTES: ReadonlyArray<{ name: string; path: string }> = [
  { name: "mh-01", path: "/ho-so/mh-01" },
  { name: "stress", path: STRESS_PATH },
];
const THEMES: readonly Theme[] = ["light", "dark"];

// The type tokens of the tokens file, written here by hand (never read from the styles).
const TYPE_TOKENS: readonly string[] = [
  "--text-mark",
  "--text-badge",
  "--text-hint",
  "--text-secondary",
  "--text-table",
  "--text-lede",
  "--text-body",
  "--text-input",
  "--text-grade-name",
  "--text-panel-heading",
  "--text-page-title",
  "--text-grade-code",
  "--text-verdict",
];

// The grade chip of the ledger (the first section of main).
const CHIP = "main section [data-api-path=\"result.grade_info.code\"]";

const WIDTHS = [
  { name: `${PHONE_WIDTH} px`, phone: true, chipHeight: 56 },
  { name: "1440 px", phone: false, chipHeight: 64 },
] as const;

interface ChipFacts {
  readonly height: number;
  readonly fontSize: number;
  readonly lineBox: number;
  readonly contentHeight: number;
  readonly scrollHeight: number;
  readonly clientHeight: number;
  readonly ink: number;
  readonly textBox: number;
  readonly fontBox: number;
  readonly inkTop: number;
  readonly inkBottom: number;
}

async function open(page: Page, baseURL: string, path: string, language: Language, theme: Theme): Promise<void> {
  await page.context().addCookies([{ name: "credit09-lang", value: language, url: baseURL }]);
  await page.emulateMedia({ colorScheme: theme });
  await gotoLoaded(page, path);
  await page.locator(CHIP).first().waitFor({ state: "visible", timeout: 30000 });
  await page.evaluate(async () => {
    await document.fonts.ready;
  });
}

// Sets every type token on the root to `factor` times its value at 100 %; returns the tokens that had no value.
async function enlargeText(page: Page, factor: number): Promise<string[]> {
  return page.evaluate(({ tokens, times }) => {
    const root = document.documentElement;
    const values = tokens.map((name) => ({ name, value: getComputedStyle(root).getPropertyValue(name).trim() }));
    const missing = values.filter((item) => item.value === "").map((item) => item.name);
    for (const item of values) {
      if (item.value !== "") {
        root.style.setProperty(item.name, `calc(${times} * ${item.value})`);
      }
    }
    return missing;
  }, { tokens: TYPE_TOKENS, times: factor });
}

// Measures that tell whether the grade chip holds its text: its height, computed font size, line box, content box
// height, scroll and client heights, ink height, text box (a range over its contents), canvas font box, and the top
// and bottom of the ink measured from the top of the content box.
async function chipFacts(page: Page): Promise<ChipFacts> {
  return page.locator(CHIP).first().evaluate((element) => {
    const chip = element as HTMLElement;
    const style = getComputedStyle(chip);
    const fontSize = Number.parseFloat(style.fontSize);
    let lineBox = Number.parseFloat(style.lineHeight);
    if (style.lineHeight === "normal" || Number.isNaN(lineBox)) {
      const range = document.createRange();
      range.selectNodeContents(chip);
      lineBox = range.getBoundingClientRect().height;
    } else if (!style.lineHeight.endsWith("px")) {
      lineBox *= fontSize;
    }
    const padding = (Number.parseFloat(style.paddingTop) || 0) + (Number.parseFloat(style.paddingBottom) || 0);
    const context = document.createElement("canvas").getContext("2d");
    let ink = Number.NaN;
    let fontBox = Number.NaN;
    let inkTop = Number.NaN;
    let inkBottom = Number.NaN;
    const text = document.createRange();
    text.selectNodeContents(chip);
    const textRect = text.getBoundingClientRect();
    const textBox = textRect.height;
    if (context !== null) {
      context.font = `${style.fontWeight} ${style.fontSize} ${style.fontFamily}`;
      const metrics = context.measureText(chip.textContent ?? "");
      ink = metrics.actualBoundingBoxAscent + metrics.actualBoundingBoxDescent;
      fontBox = metrics.fontBoundingBoxAscent + metrics.fontBoundingBoxDescent;
      const baseline = textRect.top + metrics.fontBoundingBoxAscent;
      const contentTop = chip.getBoundingClientRect().top + chip.clientTop + (Number.parseFloat(style.paddingTop) || 0);
      inkTop = baseline - metrics.actualBoundingBoxAscent - contentTop;
      inkBottom = baseline + metrics.actualBoundingBoxDescent - contentTop;
    }
    return {
      height: chip.getBoundingClientRect().height,
      fontSize,
      lineBox,
      contentHeight: chip.clientHeight - padding,
      scrollHeight: chip.scrollHeight,
      clientHeight: chip.clientHeight,
      ink,
      textBox,
      fontBox,
      inkTop,
      inkBottom,
    };
  });
}

function px(value: number): string {
  return value.toFixed(1);
}

// A line box taller than the chip's content box, and ink outside that content box: one message each.
function boxProblems(where: string, facts: ChipFacts): string[] {
  const problems: string[] = [];
  if (!(facts.lineBox <= facts.contentHeight + 0.5)) {
    problems.push(
      `${where}: grade chip: line box ${px(facts.lineBox)} px in a ${px(facts.contentHeight)} px content box`,
    );
  }
  if (!(facts.inkTop >= -0.5 && facts.inkBottom <= facts.contentHeight + 0.5)) {
    problems.push(
      `${where}: grade chip: ink past its content box: ink from ${px(facts.inkTop)} px to ${px(facts.inkBottom)} px ` +
        `in a ${px(facts.contentHeight)} px content box`,
    );
  }
  return problems;
}

for (const width of WIDTHS) {
  test.describe(`text resize at ${width.name}`, () => {
    test.use(width.phone
      ? { viewport: { width: PHONE_WIDTH, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 3 }
      : { viewport: { width: 1440, height: 900 } });

    for (const language of ["vi", "en"] as const) {
      test(`the grade chip holds its text with the text alone at 200 % and keeps its height at 100 %, ${width.name}, ${language}`, async ({ page, baseURL }) => {
        test.setTimeout(120000);
        const problems: string[] = [];
        for (const theme of THEMES) {
          for (const route of ROUTES) {
            await open(page, baseURL ?? "", route.path, language, theme);
            if (width.phone) {
              expect(await phoneWidthProblems(page), `${route.name} ${width.name}`).toEqual([]);
            }
            const normal = await chipFacts(page);
            expect(Math.abs(normal.height - width.chipHeight) <= 0.5,
              `${route.name} ${width.name}: grade chip ${px(normal.height)} px high at 100 %, expected ${width.chipHeight} px`).toBe(true);
            expect(await enlargeText(page, 2)).toEqual([]);
            const enlarged = await chipFacts(page);
            expect(Math.abs(enlarged.fontSize - 2 * normal.fontSize) <= 0.5,
              `${route.name}: the emulated text size did not take effect (${px(enlarged.fontSize)} px at 200 %, ${px(normal.fontSize)} px at 100 %)`).toBe(true);
            expect(Math.abs(enlarged.fontBox - enlarged.textBox) <= 1,
              `${route.name}: the canvas font box ${px(enlarged.fontBox)} px differs from the text box ${px(enlarged.textBox)} px`).toBe(true);
            const where = `${route.name} ${width.name} ${language} ${theme}`;
            test.info().annotations.push({
              type: "ink height",
              description:
                `${where}: ink ${px(enlarged.ink)} px, from ${px(enlarged.inkTop)} px to ${px(enlarged.inkBottom)} px ` +
                `in a ${px(enlarged.contentHeight)} px content box; text box ${px(enlarged.textBox)} px, ` +
                `scroll height ${px(enlarged.scrollHeight)} px`,
            });
            problems.push(...boxProblems(where, enlarged));
          }
        }
        expect(problems).toEqual([]);
      });
    }
  });
}

test.describe(`text resize at ${PHONE_WIDTH} px, planted control`, () => {
  test.use({ viewport: { width: PHONE_WIDTH, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 3 });

  test("planted control: a grade chip given a fixed height is caught with the text alone at 200 %", async ({ page, baseURL }) => {
    const where = `mh-01 ${PHONE_WIDTH} px vi light`;
    await open(page, baseURL ?? "", "/ho-so/mh-01", "vi", "light");
    expect(await phoneWidthProblems(page), where).toEqual([]);
    expect(await enlargeText(page, 2)).toEqual([]);
    const facts = await chipFacts(page);
    expect(boxProblems(where, facts)).toEqual([]);
    expect(boxProblems(where, { ...facts, inkBottom: facts.contentHeight + 2 }).length).toBeGreaterThan(0);
    expect(boxProblems(where, { ...facts, inkTop: -2 }).length).toBeGreaterThan(0);
    await page.locator(CHIP).first().evaluate((element) => {
      (element as HTMLElement).style.height = "56px";
    });
    const planted = boxProblems(where, await chipFacts(page));
    expect(planted.some((problem) => problem.includes("grade chip: line box")), planted.join("; ")).toBe(true);
  });

  test("planted control: a grade chip whose ink is moved out of its content box is caught with the text alone at 200 %", async ({ page, baseURL }) => {
    const where = `mh-01 ${PHONE_WIDTH} px vi light`;
    await open(page, baseURL ?? "", "/ho-so/mh-01", "vi", "light");
    expect(await phoneWidthProblems(page), where).toEqual([]);
    expect(await enlargeText(page, 2)).toEqual([]);
    expect(boxProblems(where, await chipFacts(page))).toEqual([]);
    await page.locator(CHIP).first().evaluate((element) => {
      (element as HTMLElement).style.lineHeight = "0.3";
      (element as HTMLElement).style.placeItems = "start";
    });
    const plantedFacts = await chipFacts(page);
    expect(Number.isFinite(plantedFacts.inkTop) && Number.isFinite(plantedFacts.inkBottom),
      `${where}: the planted ink top or bottom is not a number`).toBe(true);
    const planted = boxProblems(where, plantedFacts);
    expect(plantedFacts.inkTop < -0.5, `${where}: planted ink top ${px(plantedFacts.inkTop)} px`).toBe(true);
    expect(planted.some((problem) => problem.includes("grade chip: ink past its content box")), planted.join("; ")).toBe(true);
    expect(planted.some((problem) => problem.includes("grade chip: line box")), planted.join("; ")).toBe(false);
  });

  test("planted control: a grade chip whose ink is moved below its content box is caught with the text alone at 200 %", async ({ page, baseURL }) => {
    const where = `mh-01 ${PHONE_WIDTH} px vi light`;
    await open(page, baseURL ?? "", "/ho-so/mh-01", "vi", "light");
    expect(await phoneWidthProblems(page), where).toEqual([]);
    expect(await enlargeText(page, 2)).toEqual([]);
    expect(boxProblems(where, await chipFacts(page))).toEqual([]);
    await page.locator(CHIP).first().evaluate((element) => {
      (element as HTMLElement).style.lineHeight = "0.3";
      (element as HTMLElement).style.placeItems = "end";
    });
    const plantedFacts = await chipFacts(page);
    expect(Number.isFinite(plantedFacts.inkTop) && Number.isFinite(plantedFacts.inkBottom),
      `${where}: the planted ink top or bottom is not a number`).toBe(true);
    const planted = boxProblems(where, plantedFacts);
    expect(plantedFacts.inkBottom > plantedFacts.contentHeight + 0.5,
      `${where}: planted ink bottom ${px(plantedFacts.inkBottom)} px in a ${px(plantedFacts.contentHeight)} px content box`).toBe(true);
    expect(planted.some((problem) => problem.includes("grade chip: ink past its content box")), planted.join("; ")).toBe(true);
    expect(planted.some((problem) => problem.includes("grade chip: line box")), planted.join("; ")).toBe(false);
  });
});
