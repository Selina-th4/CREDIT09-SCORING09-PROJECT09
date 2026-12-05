import { expect, type Page, test } from "@playwright/test";

import { GRADE_NAME, gradeNameProblems, gradeNameShape, phoneWidthProblems } from "./support/page-checks";

// The verdict ledger and its grade name on every assessment profile, on three phones, at tablet and at desktop width,
// in both languages. At desktop width the three cells share one row on every profile; at tablet width on every
// profile but the stress profile, whose figures are wider than the tablet ledger, so its limit cell wraps whole to a
// second row (the stress spec checks that row). On the profiles whose figures fit their share the cells keep the
// ratio 1.25 : 1 : 1.1. On a phone no word of the grade name lies past the ledger's clip edge or the viewport, and
// the page is not wider than the viewport. At every width a grade name of two lines or more takes at most three
// lines and never ends with one word alone. Every failure prints the measured widths.

test.skip(process.env["CREDIT09_FIXTURE_MODE"] === "off", "runs on the fixtures only");

type Language = "vi" | "en";
const LANGUAGES: readonly Language[] = ["vi", "en"];

// Screen texts, written here by hand (never read from the copy module).
const EXPLANATION: Readonly<Record<Language, string>> = { vi: "Vì sao có kết quả này", en: "Why this result" };

// The assessment profiles of the fixtures. The stress figures are wider than their share of the ledger, so its cells
// grow to their figures: the ratio is not asked of it, nor one row at tablet width.
const PROFILES: ReadonlyArray<{ name: string; path: string; ratio: boolean; oneRowAtTablet: boolean }> = [
  { name: "mh-01", path: "/ho-so/mh-01", ratio: true, oneRowAtTablet: true },
  { name: "mh-02", path: "/ho-so/mh-02", ratio: true, oneRowAtTablet: true },
  { name: "mh-03", path: "/ho-so/mh-03", ratio: true, oneRowAtTablet: true },
  { name: "stress", path: "/ho-so/mh-ho-so-minh-hoa-co-ma-rat-dai-de-kiem-tra-viec-xuong-dong-01", ratio: false, oneRowAtTablet: false },
];
// The tablet width of the checks.
const TABLET_WIDTH = 1024;

// The widths of the checks; a phone is an emulated touch device.
const WIDTHS: ReadonlyArray<{ width: number; height: number; phone: boolean }> = [
  { width: 320, height: 700, phone: true },
  { width: 360, height: 780, phone: true },
  { width: 390, height: 844, phone: true },
  { width: 1024, height: 1366, phone: false },
  { width: 1440, height: 900, phone: false },
];

// The ledger's cell ratio (score : grade : limit) and how far a measured ratio may stray from it.
const RATIO_SCORE = 1.25;
const RATIO_LIMIT = 1.1;
const RATIO_TOLERANCE = 0.03;
// How far the tops of the three cells may differ when they share one row.
const TOP_TOLERANCE = 1;

interface LedgerFacts {
  readonly inner: number;
  readonly cells: ReadonlyArray<{ top: number; width: number; least: number }>;
  readonly clipLeft: number;
  readonly clipRight: number;
  readonly name: {
    readonly width: number;
    readonly oneLine: number;
    readonly under: boolean;
    readonly room: number;
    readonly textLeft: number;
    readonly textRight: number;
    readonly outside: number;
  };
}

async function open(page: Page, baseURL: string, path: string, language: Language): Promise<void> {
  await page.context().addCookies([{ name: "credit09-lang", value: language, url: baseURL }]);
  await page.goto(path);
  await page.getByRole("heading", { name: EXPLANATION[language] }).waitFor({ state: "visible", timeout: 30000 });
}

// The facts of the ledger (the first section of the page): each cell's top and width and its least width (the cell
// measured alone with no flex and a min-content width, then restored), the ledger's inner width and clip edges; and
// of the grade name: its box width, its one-line width (the drawn width of its text with no wrapping, then restored),
// whether it stands under the chip, the room beside the chip, the drawn extent of its words and how many words lie
// past the clip edge or the viewport.
async function ledgerFacts(page: Page): Promise<LedgerFacts> {
  return page.locator("main section").first().evaluate((section, nameSelector) => {
    const restore = (element: HTMLElement, style: string | null) => {
      if (style === null) {
        element.removeAttribute("style");
      } else {
        element.setAttribute("style", style);
      }
    };
    const cells = Array.from(section.children).map((child) => {
      const cell = child as HTMLElement;
      const rect = cell.getBoundingClientRect();
      const style = cell.getAttribute("style");
      cell.style.flex = "none";
      cell.style.width = "min-content";
      const least = cell.getBoundingClientRect().width;
      restore(cell, style);
      return { top: rect.top, width: rect.width, least };
    });
    const frame = section.getBoundingClientRect();
    const clipLeft = frame.left + section.clientLeft;
    const clipRight = clipLeft + section.clientWidth;
    const name = document.querySelector<HTMLElement>(nameSelector);
    const empty = { width: 0, oneLine: 0, under: false, room: 0, textLeft: 0, textRight: 0, outside: 0 };
    if (name === null) {
      return { inner: section.clientWidth, cells, clipLeft, clipRight, name: empty };
    }
    const chip = name.previousElementSibling;
    const row = name.parentElement;
    const nameBox = name.getBoundingClientRect();
    const chipBox = chip?.getBoundingClientRect() ?? null;
    const words: DOMRect[] = [];
    const walker = document.createTreeWalker(name, NodeFilter.SHOW_TEXT);
    for (let node = walker.nextNode(); node !== null; node = walker.nextNode()) {
      for (const match of (node.textContent ?? "").matchAll(/\S+/g)) {
        const range = document.createRange();
        range.setStart(node, match.index ?? 0);
        range.setEnd(node, (match.index ?? 0) + match[0].length);
        words.push(...Array.from(range.getClientRects()).filter((rect) => rect.width > 0));
      }
    }
    const outside = words.filter((rect) => rect.left < clipLeft || rect.right > clipRight || rect.left < 0 || rect.right > window.innerWidth).length;
    const style = name.getAttribute("style");
    name.style.whiteSpace = "nowrap";
    name.style.width = "max-content";
    const whole = document.createRange();
    whole.selectNodeContents(name);
    const oneLine = whole.getBoundingClientRect().width;
    restore(name, style);
    const rowWidth = row?.getBoundingClientRect().width ?? 0;
    const gap = row === null ? 0 : Number.parseFloat(getComputedStyle(row).columnGap) || 0;
    return {
      inner: section.clientWidth,
      cells,
      clipLeft,
      clipRight,
      name: {
        width: nameBox.width,
        oneLine,
        under: chipBox !== null && nameBox.top >= chipBox.bottom,
        room: rowWidth - (chipBox?.width ?? 0) - gap,
        textLeft: words.length === 0 ? 0 : Math.min(...words.map((rect) => rect.left)),
        textRight: words.length === 0 ? 0 : Math.max(...words.map((rect) => rect.right)),
        outside,
      },
    };
  }, GRADE_NAME);
}

const px = (value: number) => Math.round(value * 10) / 10;
const list = (values: readonly number[]) => values.map(px).join("/");

function oneRowProblems(where: string, facts: LedgerFacts): string[] {
  const tops = facts.cells.map((cell) => cell.top);
  const spread = Math.max(...tops) - Math.min(...tops);
  if (facts.cells.length === 3 && spread <= TOP_TOLERANCE) {
    return [];
  }
  return [`${where}: cells at tops ${list(tops)}; widths ${list(facts.cells.map((cell) => cell.width))} px; least widths ${list(facts.cells.map((cell) => cell.least))} px; ledger ${px(facts.inner)} px inside; grade name one-line width ${px(facts.name.oneLine)} px`];
}

function ratioProblems(where: string, facts: LedgerFacts): string[] {
  const [score, grade, limit] = facts.cells.map((cell) => cell.width);
  if (score === undefined || grade === undefined || limit === undefined) {
    return [`${where}: the ledger has ${facts.cells.length} cells`];
  }
  const first = score / grade;
  const third = limit / grade;
  if (Math.abs(first - RATIO_SCORE) <= RATIO_TOLERANCE && Math.abs(third - RATIO_LIMIT) <= RATIO_TOLERANCE) {
    return [];
  }
  return [`${where}: ratio ${first.toFixed(3)} : 1 : ${third.toFixed(3)} against ${RATIO_SCORE} : 1 : ${RATIO_LIMIT}; widths ${list([score, grade, limit])} px; least widths ${list(facts.cells.map((cell) => cell.least))} px`];
}

function clipProblems(where: string, facts: LedgerFacts): string[] {
  if (facts.name.outside === 0) {
    return [];
  }
  return [`${where}: grade name text ${px(facts.name.textLeft)}–${px(facts.name.textRight)} px; ledger clip edge ${px(facts.clipLeft)}–${px(facts.clipRight)} px; ${facts.name.outside} word(s) outside; name box ${px(facts.name.width)} px; room beside the chip ${px(facts.name.room)} px`];
}

function shapeProblems(where: string, shape: { lines: number; lastLineWords: number }, facts: LedgerFacts): string[] {
  const found = gradeNameProblems(shape);
  if (found.length === 0) {
    return [];
  }
  return [`${where}: grade name ${shape.lines} lines, ${shape.lastLineWords} word(s) on the last line; name box ${px(facts.name.width)} px; one-line width ${px(facts.name.oneLine)} px; ${facts.name.under ? "under" : "beside"} the chip (${found.join("; ")})`];
}

// Every problem of the ledger and the grade name on each profile at one width and language.
async function ledgerProblems(page: Page, baseURL: string, language: Language, width: number, phone: boolean): Promise<string[]> {
  const problems: string[] = [];
  for (const profile of PROFILES) {
    await open(page, baseURL, profile.path, language);
    const where = `${profile.name} ${language} ${width}`;
    const facts = await ledgerFacts(page);
    if (phone) {
      problems.push(...clipProblems(where, facts));
      problems.push(...(await phoneWidthProblems(page, width)).map((problem) => `${where}: ${problem}`));
    } else {
      if (width !== TABLET_WIDTH || profile.oneRowAtTablet) {
        problems.push(...oneRowProblems(where, facts));
      }
      if (profile.ratio) {
        problems.push(...ratioProblems(where, facts));
      }
    }
    problems.push(...shapeProblems(where, await gradeNameShape(page), facts));
  }
  return problems;
}

// Holds the grade name at 120 px; with no flex growth the plant is not widened again.
async function squeezeGradeName(page: Page): Promise<void> {
  await page.locator(GRADE_NAME).first().evaluate((element) => {
    (element as HTMLElement).style.width = "120px";
    (element as HTMLElement).style.minWidth = "0";
    (element as HTMLElement).style.flex = "none";
  });
}

for (const { width, height, phone } of WIDTHS) {
  test.describe(`${width} × ${height}`, () => {
    test.use(phone ? { viewport: { width, height }, isMobile: true, hasTouch: true, deviceScaleFactor: 3 } : { viewport: { width, height } });

    for (const language of LANGUAGES) {
      test(`the ledger and the grade name at ${width} px, ${language}`, async ({ page, baseURL }) => {
        expect(await ledgerProblems(page, baseURL ?? "", language, width, phone)).toEqual([]);
      });
    }

    if (width === 1440) {
      test("planted control: a limit cell held wider than its share wraps to a second row and is caught", async ({ page, baseURL }) => {
        await open(page, baseURL ?? "", "/ho-so/mh-01", "vi");
        expect(oneRowProblems("mh-01 vi 1440", await ledgerFacts(page))).toEqual([]);
        await page.locator("main section").first().locator(":scope > div").nth(2).evaluate((cell) => {
          (cell as HTMLElement).style.minWidth = "100%";
        });
        expect(oneRowProblems("mh-01 vi 1440", await ledgerFacts(page)).length).toBeGreaterThan(0);
      });

      test("planted control: a grade name squeezed to 120 px is caught at 1440 px", async ({ page, baseURL }) => {
        await open(page, baseURL ?? "", PROFILES[3]?.path ?? "", "vi");
        expect(gradeNameProblems(await gradeNameShape(page))).toEqual([]);
        await squeezeGradeName(page);
        expect(gradeNameProblems(await gradeNameShape(page)).length).toBeGreaterThan(0);
      });
    }

    if (width === 1024) {
      test("planted control: a grade cell given twice the growth is caught off the ratio", async ({ page, baseURL }) => {
        await open(page, baseURL ?? "", "/ho-so/mh-01", "vi");
        expect(ratioProblems("mh-01 vi 1024", await ledgerFacts(page))).toEqual([]);
        await page.locator("main section").first().locator(":scope > div").nth(1).evaluate((cell) => {
          (cell as HTMLElement).style.flexGrow = "2";
        });
        expect(ratioProblems("mh-01 vi 1024", await ledgerFacts(page)).length).toBeGreaterThan(0);
      });
    }

    if (width === 320) {
      test("planted control: a grade name that runs past the ledger's edge is caught", async ({ page, baseURL }) => {
        await open(page, baseURL ?? "", "/ho-so/mh-01", "vi");
        expect(clipProblems("mh-01 vi 320", await ledgerFacts(page))).toEqual([]);
        await page.locator(GRADE_NAME).first().evaluate((element) => {
          element.textContent = "x".repeat(40);
          (element as HTMLElement).style.whiteSpace = "nowrap";
        });
        expect(clipProblems("mh-01 vi 320", await ledgerFacts(page)).length).toBeGreaterThan(0);
      });
    }

    if (width === 390) {
      test("planted control: a grade name squeezed to 120 px is caught at 390 px", async ({ page, baseURL }) => {
        await open(page, baseURL ?? "", PROFILES[3]?.path ?? "", "vi");
        expect(gradeNameProblems(await gradeNameShape(page))).toEqual([]);
        await squeezeGradeName(page);
        expect(gradeNameProblems(await gradeNameShape(page)).length).toBeGreaterThan(0);
      });
    }
  });
}
