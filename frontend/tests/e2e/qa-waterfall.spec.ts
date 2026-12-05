import { expect, type Page, test } from "@playwright/test";

import { phoneWidthProblems } from "./support/page-checks";

// The waterfall and the range rail: every row of the waterfall draws its track at the same left edge and the same
// width (one shared column), at desktop width and on a 390 × 844 phone; on a profile whose score is not clipped the
// printed rows add up to the printed sum, within half a unit per row and half a unit for the rounding of the printed
// sum; at desktop width the labels of neighbouring rows
// stay apart when they wrap; the base word and the typed word of a range rail never overlap, whether the typed value
// is below, equal to or above the base value, in both languages.

test.skip(process.env["CREDIT09_FIXTURE_MODE"] === "off", "runs on the fixtures only");

type Language = "vi" | "en";
const LANGUAGES: readonly Language[] = ["vi", "en"];

// Screen texts, written here by hand (never read from the copy module).
const EXPLANATION: Readonly<Record<Language, string>> = { vi: "Vì sao có kết quả này", en: "Why this result" };
const WATERFALL_ROWS = "ol[aria-labelledby=\"bieu-do-thac-nuoc\"] > li";

// Typed values for the income field of mh-01, written by hand from the invented fixtures: the accepted low end, the
// base value of the profile and the accepted high end, each in the grammar of the page language.
const TYPED: Readonly<Record<Language, ReadonlyArray<readonly [string, string]>>> = {
  vi: [["below the base", "1.000"], ["equal to the base", "182.500,5"], ["above the base", "9.000.000"]],
  en: [["below the base", "1,000"], ["equal to the base", "182,500.5"], ["above the base", "9,000,000"]],
};

async function open(page: Page, baseURL: string, path: string, language: Language): Promise<void> {
  await page.context().addCookies([{ name: "credit09-lang", value: language, url: baseURL }]);
  await page.goto(path);
  await page.getByRole("heading", { name: EXPLANATION[language] }).waitFor({ state: "visible", timeout: 30000 });
}

// The left edge and width of the track of each waterfall row, rounded to a tenth of a pixel.
async function trackBoxes(page: Page): Promise<Array<{ left: number; width: number }>> {
  return page.locator(`${WATERFALL_ROWS} > span[aria-hidden="true"]`).evaluateAll((tracks) => tracks.map((track) => {
    const rect = track.getBoundingClientRect();
    return { left: Math.round(rect.left * 10) / 10, width: Math.round(rect.width * 10) / 10 };
  }));
}

// The rows whose track differs from the track of the first row by more than half a pixel.
export function unsharedTracks(boxes: ReadonlyArray<{ left: number; width: number }>): number[] {
  const first = boxes[0];
  if (first === undefined) {
    return [];
  }
  return boxes.flatMap((box, index) => (Math.abs(box.left - first.left) > 0.5 || Math.abs(box.width - first.width) > 0.5 ? [index] : []));
}

// The stress profile, whose long labels wrap over several lines in the waterfall.
const STRESS_PATH = "/ho-so/mh-ho-so-minh-hoa-co-ma-rat-dai-de-kiem-tra-viec-xuong-dong-01";
// The smallest gap between the labels of two neighbouring rows: one small spacing step.
const ROW_GAP = 4;

// The gaps below ROW_GAP between the label of a row and the label of the next row, the sum row left out (it stands
// below its own rule).
async function labelGaps(page: Page): Promise<string[]> {
  return page.locator(WATERFALL_ROWS).evaluateAll((rows, least) => {
    const labels = rows.slice(0, -1).map((row) => (row.firstElementChild as HTMLElement | null)?.getBoundingClientRect() ?? null);
    const problems: string[] = [];
    for (let index = 1; index < labels.length; index += 1) {
      const above = labels[index - 1];
      const below = labels[index];
      if (above === null || above === undefined || below === null || below === undefined) {
        continue;
      }
      const gap = below.top - above.bottom;
      if (gap < least) {
        problems.push(`rows ${index} and ${index + 1}: ${Math.round(gap)} px between their labels`);
      }
    }
    return problems;
  }, ROW_GAP);
}

// The boxes of the marker words of the first range rail of the What-if form.
async function railWords(page: Page): Promise<Array<{ left: number; right: number; top: number; bottom: number }>> {
  return page.evaluate(() => {
    const rail = Array.from(document.querySelectorAll("form div[aria-hidden=\"true\"]"))
      .find((element) => element.querySelector(":scope > span > span") !== null);
    if (rail === undefined) {
      return [];
    }
    return Array.from(rail.querySelectorAll(":scope > span > span")).map((word) => {
      const rect = word.getBoundingClientRect();
      return { left: rect.left, right: rect.right, top: rect.top, bottom: rect.bottom };
    });
  });
}

export function overlap(boxes: ReadonlyArray<{ left: number; right: number; top: number; bottom: number }>): boolean {
  const [a, b] = boxes;
  if (a === undefined || b === undefined) {
    return false;
  }
  return a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom;
}

for (const [name, viewport, phone] of [
  ["desktop 1440 × 900", { width: 1440, height: 900 }, false],
  ["phone 390 × 844", { width: 390, height: 844 }, true],
] as const) {
  test.describe(name, () => {
    test.use(phone ? { viewport, isMobile: true, hasTouch: true, deviceScaleFactor: 3 } : { viewport });

    for (const language of LANGUAGES) {
      test(`every waterfall row shares one track column, ${language}`, async ({ page, baseURL }) => {
        for (const path of ["/ho-so/mh-01", "/ho-so/mh-02", "/ho-so/mh-03"]) {
          await open(page, baseURL ?? "", path, language);
          if (phone) {
            expect(await phoneWidthProblems(page), path).toEqual([]);
          }
          const boxes = await trackBoxes(page);
          expect(boxes.length, path).toBeGreaterThan(2);
          expect(unsharedTracks(boxes), path).toEqual([]);
        }
      });
    }

    test("planted control: a track moved off the shared column is caught", async ({ page, baseURL }) => {
      await open(page, baseURL ?? "", "/ho-so/mh-01", "vi");
      await page.locator(`${WATERFALL_ROWS} > span[aria-hidden="true"]`).nth(1).evaluate((track) => {
        (track as HTMLElement).style.marginLeft = "8px";
      });
      expect(unsharedTracks(await trackBoxes(page))).toEqual([1]);
    });
  });
}

// The printed value of each waterfall row, read as a number in the test only: the digits with the separators of the
// page language, the true minus or "+" in front, "≈" and the unit left out.
export function shownNumber(text: string, language: Language): number {
  const kept = text.replace(/[^0-9.,+−-]/g, "").replace("−", "-");
  const plain = language === "vi" ? kept.replace(/\./g, "").replace(",", ".") : kept.replace(/,/g, "");
  return Number(plain);
}

// The fraction digits of a printed value, which give its unit (one digit: a unit of 0,1).
function fractionDigits(text: string, language: Language): number {
  const point = language === "vi" ? "," : ".";
  const digits = text.replace(/[^0-9.,]/g, "");
  const at = digits.lastIndexOf(point);
  return at === -1 ? 0 : digits.length - at - 1;
}

// The texts of the start row, each contribution row and the sum row, in screen order.
async function rowValueTexts(page: Page): Promise<string[]> {
  return page.locator(WATERFALL_ROWS).evaluateAll((rows) => rows.map((row) => {
    const parts = Array.from(row.children).filter((child) => child.getAttribute("aria-hidden") !== "true");
    return (parts[parts.length - 1] as HTMLElement | undefined)?.innerText ?? "";
  }));
}

// How far the start and contribution rows add up from the sum row, beyond half a unit per added row and half a unit
// for the rounding of the printed sum itself.
export function sumGap(texts: readonly string[], language: Language): string[] {
  if (texts.length < 2) {
    return ["fewer than two rows"];
  }
  const sumText = texts[texts.length - 1] ?? "";
  const rows = texts.slice(0, -1).map((text) => shownNumber(text, language));
  const added = rows.reduce((total, value) => total + value, 0);
  const shown = shownNumber(sumText, language);
  const unit = 10 ** -fractionDigits(sumText, language);
  const allowed = ((rows.length + 1) * unit) / 2;
  const gap = Math.abs(added - shown);
  return gap > allowed + 1e-9
    ? [`the rows add up to ${added.toFixed(3)} against ${shown.toFixed(3)}; gap ${gap.toFixed(3)}; allowed ${allowed.toFixed(3)}`]
    : [];
}

test.describe("desktop 1440 × 900, sums and rows", () => {
  test.use({ viewport: { width: 1440, height: 900 } });

  for (const language of LANGUAGES) {
    test(`the waterfall rows of an unclipped profile add up to the printed sum, ${language}`, async ({ page, baseURL }) => {
      for (const path of ["/ho-so/mh-01", "/ho-so/mh-03", STRESS_PATH]) {
        await open(page, baseURL ?? "", path, language);
        const texts = await rowValueTexts(page);
        expect(texts.length, path).toBeGreaterThan(2);
        expect(sumGap(texts, language), path).toEqual([]);
      }
    });
  }

  test("planted control: an extra row with a value, put into the real chart, is caught", async ({ page, baseURL }) => {
    expect(shownNumber("−38,0 điểm", "vi")).toBe(-38);
    expect(shownNumber("+1,234.5 pts", "en")).toBe(1234.5);
    await open(page, baseURL ?? "", "/ho-so/mh-01", "vi");
    await page.locator(WATERFALL_ROWS).nth(1).evaluate((row) => {
      row.after(row.cloneNode(true));
    });
    expect((await rowValueTexts(page)).length).toBeGreaterThan(3);
    expect(sumGap(await rowValueTexts(page), "vi").length).toBeGreaterThan(0);
  });

  for (const language of LANGUAGES) {
    test(`neighbouring waterfall labels stand at least ${ROW_GAP} px apart when labels wrap, ${language}`, async ({ page, baseURL }) => {
      await open(page, baseURL ?? "", STRESS_PATH, language);
      expect(await labelGaps(page)).toEqual([]);
    });
  }

  test("planted control: rows with no padding and no rule between them are caught", async ({ page, baseURL }) => {
    await open(page, baseURL ?? "", STRESS_PATH, "en");
    await page.locator(WATERFALL_ROWS).evaluateAll((rows) => {
      rows.forEach((row) => {
        (row as HTMLElement).style.setProperty("padding", "0", "important");
        (row as HTMLElement).style.setProperty("margin", "0", "important");
        (row as HTMLElement).style.setProperty("border", "0", "important");
        (row as HTMLElement).style.setProperty("min-height", "0", "important");
      });
    });
    expect((await labelGaps(page)).length).toBeGreaterThan(0);
  });
});

for (const language of LANGUAGES) {
  test(`the base word and the typed word of a range rail never overlap, ${language}`, async ({ page, baseURL }) => {
    await open(page, baseURL ?? "", "/ho-so/mh-01", language);
    const input = page.locator("#kich-ban-truong-0");
    for (const [case_, text] of TYPED[language]) {
      await input.fill(text);
      await expect.poll(async () => (await railWords(page)).length, case_).toBe(2);
      expect(overlap(await railWords(page)), case_).toBe(false);
    }
  });
}

test("planted control: two rail words drawn on the same side of the track are caught", async ({ page, baseURL }) => {
  await open(page, baseURL ?? "", "/ho-so/mh-01", "vi");
  await page.locator("#kich-ban-truong-0").fill("182.500,5");
  await expect.poll(async () => (await railWords(page)).length).toBe(2);
  expect(overlap(await railWords(page))).toBe(false);
  await page.evaluate(() => {
    const rail = Array.from(document.querySelectorAll("form div[aria-hidden=\"true\"]"))
      .find((element) => element.querySelector(":scope > span > span") !== null);
    rail?.querySelectorAll<HTMLElement>(":scope > span > span").forEach((word) => {
      word.style.top = "-14px";
    });
  });
  expect(overlap(await railWords(page))).toBe(true);
});
