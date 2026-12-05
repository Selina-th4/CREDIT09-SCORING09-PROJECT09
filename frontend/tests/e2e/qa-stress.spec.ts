import { expect, type Page, test } from "@playwright/test";

import { fillScenario, gotoLoaded, phoneWidthProblems } from "./support/page-checks";

// No text cut: the stress profile (the longest labels, the largest invented figures, a long identifier) wraps at
// desktop width, at tablet width and on a 390 × 844 phone; no element is cut by an ellipsis or by a hidden overflow,
// and the page is not wider than the viewport. At every width each served figure (with its unit) stays on one line:
// it is never split inside itself; on the phone a ledger figure wider than its cell scrolls inside the cell and shows
// a cue. Further layout checks: the top bar of the lookup page, a long grade name, and the spacing of the
// edited-points table.

test.skip(process.env["CREDIT09_FIXTURE_MODE"] === "off", "runs on the fixtures only");

const STRESS_PATH = "/ho-so/mh-ho-so-minh-hoa-co-ma-rat-dai-de-kiem-tra-viec-xuong-dong-01";
// Screen texts, written here by hand (never read from the copy module).
const EXPLANATION = { vi: "Vì sao có kết quả này", en: "Why this result" } as const;
// The paths of served figures (marked in fixture mode): scores, points, amounts and range ends.
const FIGURE_PATH = /(shown_score|shown_score_change|limit|limit_change|points|start_points|other_points|\.value|\.low|\.high)$/;

async function open(page: Page, baseURL: string, language: "vi" | "en"): Promise<void> {
  await page.context().addCookies([{ name: "credit09-lang", value: language, url: baseURL }]);
  await page.goto(STRESS_PATH);
  await page.getByRole("heading", { name: EXPLANATION[language] }).waitFor({ state: "visible", timeout: 30000 });
  await expect(page.locator("html")).toHaveAttribute("lang", language);
}

async function cutProblems(page: Page): Promise<string[]> {
  const found = await page.evaluate(() => {
    const root = document.documentElement;
    let ellipsis = 0;
    let hidden = 0;
    for (const element of Array.from(document.querySelectorAll<HTMLElement>("body *"))) {
      const style = getComputedStyle(element);
      const overflowing = element.scrollWidth > element.clientWidth + 1;
      if (!overflowing || element.clientWidth === 0) {
        continue;
      }
      if (style.textOverflow === "ellipsis") {
        ellipsis += 1;
      } else if (style.overflowX === "hidden" || style.overflowX === "clip") {
        hidden += 1;
      }
    }
    return { wider: root.scrollWidth > root.clientWidth, ellipsis, hidden };
  });
  const problems: string[] = [];
  if (found.wider) {
    problems.push("the page is wider than the viewport");
  }
  if (found.ellipsis > 0) {
    problems.push(`${found.ellipsis} element(s) cut by an ellipsis`);
  }
  if (found.hidden > 0) {
    problems.push(`${found.hidden} element(s) cut by a hidden overflow`);
  }
  return problems;
}

// Every element that carries the path of a served figure: its text runs on one line box only.
async function splitFigures(page: Page): Promise<string[]> {
  return page.evaluate((source) => {
    const pattern = new RegExp(source);
    const problems: string[] = [];
    for (const element of Array.from(document.querySelectorAll<HTMLElement>("[data-api-path]"))) {
      const path = element.getAttribute("data-api-path") ?? "";
      if (!pattern.test(path)) {
        continue;
      }
      const range = document.createRange();
      range.selectNodeContents(element);
      const lines = new Set(Array.from(range.getClientRects()).filter((rect) => rect.width > 0).map((rect) => Math.round(rect.top)));
      if (lines.size > 1) {
        problems.push(`${path}: "${element.textContent ?? ""}" runs over ${lines.size} lines`);
      }
    }
    return problems;
  }, FIGURE_PATH.source);
}

for (const [name, viewport] of [["desktop 1440 × 900", { width: 1440, height: 900 }], ["tablet 1024 × 1366", { width: 1024, height: 1366 }]] as const) {
  test.describe(name, () => {
    test.use({ viewport });

    for (const language of ["vi", "en"] as const) {
      test(`the stress profile wraps with no cut text and no split figure, ${language}`, async ({ page, baseURL }) => {
        await open(page, baseURL ?? "", language);
        expect(await cutProblems(page)).toEqual([]);
        expect(await splitFigures(page)).toEqual([]);
      });
    }
  });
}

test.describe("desktop 1440 × 900, planted controls", () => {
  test.use({ viewport: { width: 1440, height: 900 } });

  test("planted control: an element cut by an ellipsis is caught", async ({ page, baseURL }) => {
    await open(page, baseURL ?? "", "vi");
    await page.evaluate(() => {
      const cut = document.createElement("p");
      cut.textContent = "Một nhãn rất dài được cắt bằng dấu ba chấm để kiểm tra phép kiểm";
      cut.style.width = "60px";
      cut.style.whiteSpace = "nowrap";
      cut.style.overflow = "hidden";
      cut.style.textOverflow = "ellipsis";
      document.querySelector("main")?.append(cut);
    });
    expect(await cutProblems(page)).toContain("1 element(s) cut by an ellipsis");
  });

  test("planted control: a figure split over two lines is caught", async ({ page, baseURL }) => {
    await open(page, baseURL ?? "", "vi");
    await page.evaluate(() => {
      const box = document.createElement("p");
      box.style.width = "40px";
      box.style.overflowWrap = "anywhere";
      const figure = document.createElement("span");
      figure.setAttribute("data-api-path", "planted.limit");
      figure.textContent = "98.765.432,1 ĐVT";
      box.append(figure);
      document.querySelector("main")?.append(box);
    });
    expect((await splitFigures(page)).length).toBeGreaterThan(0);
  });
});

// The ledger figures (the keyboard stops of the ledger): each one that is wider than its box must scroll to its last
// character; `scrolling` lists the paths of the figures that scroll.
async function ledgerScroll(page: Page): Promise<{ problems: string[]; scrolling: string[] }> {
  return page.evaluate(() => {
    const problems: string[] = [];
    const scrolling: string[] = [];
    for (const figure of Array.from(document.querySelectorAll<HTMLElement>("main section [tabindex=\"0\"]"))) {
      const path = figure.querySelector("[data-api-path]")?.getAttribute("data-api-path") ?? "grade";
      if (figure.scrollWidth <= figure.clientWidth + 1) {
        continue;
      }
      scrolling.push(path);
      const style = getComputedStyle(figure);
      if (style.overflowX !== "auto" && style.overflowX !== "scroll") {
        problems.push(`${path}: wider than its cell and not scrollable`);
        continue;
      }
      figure.scrollLeft = figure.scrollWidth;
      if (figure.scrollLeft + figure.clientWidth < figure.scrollWidth - 1) {
        problems.push(`${path}: its end cannot be scrolled into view`);
      }
      figure.scrollLeft = 0;
    }
    return { problems, scrolling };
  });
}

// The score and limit figures of the ledger, each with whether it runs past its box up or down.
async function ledgerBoxes(page: Page): Promise<Array<{ path: string; overflowY: boolean }>> {
  return page.locator("main section").first().evaluate((section) => Array.from(section.querySelectorAll<HTMLElement>("[tabindex=\"0\"]"))
    .filter((figure) => figure.querySelector("[data-api-path]") !== null && figure.tagName === "P")
    .map((figure) => ({
      path: figure.querySelector("[data-api-path]")?.getAttribute("data-api-path") ?? "",
      overflowY: figure.scrollHeight > figure.clientHeight + 1,
    })));
}

// The lines and words of the grade name: a long name keeps several words per line (never one word per line).
async function gradeNameLines(page: Page): Promise<{ words: number; lines: number }> {
  return page.locator("[data-api-path=\"result.grade_info.name_vi\"]").evaluate((element) => {
    const range = document.createRange();
    range.selectNodeContents(element);
    const lines = new Set(Array.from(range.getClientRects()).filter((rect) => rect.width > 0).map((rect) => Math.round(rect.top)));
    return { words: (element.textContent ?? "").trim().split(/\s+/).length, lines: lines.size };
  });
}

// The right edge of the settings button and of the source line in the top bar.
async function topBarEnds(page: Page): Promise<{ settings: number; sourceRight: number; settingsLeft: number }> {
  return page.evaluate(() => {
    const settings = document.querySelector("header button[aria-controls]")?.getBoundingClientRect();
    const source = document.querySelector("header p")?.getBoundingClientRect();
    return { settings: settings?.right ?? 0, sourceRight: source?.right ?? 0, settingsLeft: settings?.left ?? 0 };
  });
}

// The gaps between the texts of neighbouring value cells in each body row of the edited-points table; two cells that
// stand on different lines (the two-line form of the table) are not neighbours.
async function editedPointsGaps(page: Page): Promise<number[]> {
  return page.locator("form table").last().evaluate((table) => {
    const gaps: number[] = [];
    for (const row of Array.from(table.querySelectorAll("tbody tr"))) {
      const boxes = Array.from(row.querySelectorAll("td")).map((cell) => {
        const range = document.createRange();
        range.selectNodeContents(cell);
        return range.getBoundingClientRect();
      }).filter((rect) => rect.width > 0);
      for (let index = 1; index < boxes.length; index += 1) {
        const previous = boxes[index - 1];
        const current = boxes[index];
        if (previous === undefined || current === undefined || Math.abs(current.top - previous.top) > previous.height) {
          continue;
        }
        gaps.push(current.left - previous.right);
      }
    }
    return gaps;
  });
}

for (const [name, viewport] of [["desktop 1440 × 900", { width: 1440, height: 900 }], ["tablet 1024 × 1366", { width: 1024, height: 1366 }]] as const) {
  test.describe(`${name}, layout`, () => {
    test.use({ viewport });

    test("on the lookup page the settings button sits at the right end of the top bar, as on a profile page", async ({ page }) => {
      await page.goto("/ho-so/mh-01");
      await page.getByRole("heading", { name: EXPLANATION.vi }).waitFor({ state: "visible", timeout: 30000 });
      const profile = await topBarEnds(page);
      await page.goto("/");
      const lookup = await topBarEnds(page);
      expect(Math.abs(lookup.settings - profile.settings)).toBeLessThanOrEqual(1);
      if (viewport.width >= 1100) {
        expect(lookup.sourceRight).toBeLessThanOrEqual(lookup.settingsLeft);
        expect(lookup.settingsLeft - lookup.sourceRight).toBeLessThanOrEqual(24);
      }
      // Planted control: an item of the first row that loses its push is caught.
      await page.evaluate((wide) => {
        const pushed = document.querySelector(wide ? "header form + p" : "header form + p + div");
        if (pushed instanceof HTMLElement) {
          pushed.style.marginLeft = "0px";
        }
      }, viewport.width >= 1100);
      expect(Math.abs((await topBarEnds(page)).settings - profile.settings)).toBeGreaterThan(1);
    });
  });
}

test.describe("desktop 1440 × 900, ledger and tables", () => {
  test.use({ viewport: { width: 1440, height: 900 } });

  for (const language of ["vi", "en"] as const) {
    test(`no ledger figure scrolls or runs past its box up or down at desktop width, ${language}`, async ({ page, baseURL }) => {
      await open(page, baseURL ?? "", language);
      const stress = await ledgerBoxes(page);
      await page.goto("/ho-so/mh-01");
      await page.getByRole("heading", { name: EXPLANATION[language] }).waitFor({ state: "visible", timeout: 30000 });
      const plain = await ledgerBoxes(page);
      expect([...stress, ...plain].filter((box) => box.overflowY)).toEqual([]);
      expect(stress.length + plain.length).toBe(4);
      // Planted control: a figure with no block padding and a tighter line box runs past its box and is caught.
      await ledgerFigure(page, "result.shown_score").evaluate((element) => {
        (element as HTMLElement).style.paddingBlock = "0px";
        (element as HTMLElement).style.lineHeight = "0.6";
      });
      expect((await ledgerBoxes(page)).filter((box) => box.overflowY).length).toBeGreaterThan(0);
    });
  }

  test("a long grade name keeps several words per line; planted control: a squeezed name is caught", async ({ page, baseURL }) => {
    await open(page, baseURL ?? "", "vi");
    const name = await gradeNameLines(page);
    expect(name.words).toBeGreaterThan(3);
    expect(name.lines).toBeLessThanOrEqual(Math.ceil(name.words / 2));
    await page.locator("[data-api-path=\"result.grade_info.name_vi\"]").evaluate((element) => {
      (element as HTMLElement).style.minWidth = "0px";
      (element as HTMLElement).style.width = "40px";
      (element as HTMLElement).style.flex = "none";
    });
    expect((await gradeNameLines(page)).lines).toBeGreaterThan(Math.ceil(name.words / 2));
  });

  test("the figures of the edited-points table stay apart; planted control: cells with no padding are caught", async ({ page }) => {
    await page.goto("/ho-so/mh-02");
    await page.getByRole("heading", { name: EXPLANATION.vi }).waitFor({ state: "visible", timeout: 30000 });
    await fillScenario(page, "/ho-so/mh-02", "vi");
    await page.getByRole("button", { name: "Chạy kịch bản" }).click();
    await page.getByRole("heading", { name: "Kết quả kịch bản" }).waitFor({ state: "visible" });
    const gaps = await editedPointsGaps(page);
    expect(gaps.length).toBeGreaterThan(0);
    expect(gaps.filter((gap) => gap < 8)).toEqual([]);
    // The result area loses its size container, so the table is drawn on one line per row again before the plant.
    await page.locator("form [aria-live=\"polite\"]").evaluate((area) => {
      (area as HTMLElement).style.setProperty("container-type", "normal");
    });
    await page.locator("form table").last().evaluate((table) => {
      (table as HTMLElement).style.width = "auto";
      table.querySelectorAll<HTMLElement>("td").forEach((cell) => {
        cell.style.padding = "0";
      });
    });
    expect((await editedPointsGaps(page)).filter((gap) => gap < 8).length).toBeGreaterThan(0);
  });
});

// The ledger: the first section of the page (the waterfall total carries the same score path further down).
function ledger(page: Page) {
  return page.locator("main section").first();
}

function ledgerFigure(page: Page, path: string) {
  return ledger(page).locator(`[tabindex="0"]:has([data-api-path="${path}"])`);
}

// The top of the content of each ledger cell, with the top of its row: the text top of a figure (its box top plus its
// top padding) or the top of the grade chip.
async function ledgerTops(page: Page): Promise<Array<{ row: number; top: number }>> {
  return ledger(page).evaluate((section) => Array.from(section.children).map((cell) => {
    const row = Math.round(cell.getBoundingClientRect().top);
    const figure = cell.querySelector<HTMLElement>("p[tabindex=\"0\"]");
    if (figure !== null) {
      return { row, top: figure.getBoundingClientRect().top + Number.parseFloat(getComputedStyle(figure).paddingTop) };
    }
    const chip = cell.querySelector("[data-api-path=\"result.grade_info.code\"]");
    return { row, top: chip?.getBoundingClientRect().top ?? Number.NaN };
  }));
}

// The largest difference between the content tops of the cells of one row.
function topSpread(tops: ReadonlyArray<{ row: number; top: number }>): number {
  const rows = new Map<number, number[]>();
  for (const item of tops) {
    rows.set(item.row, [...(rows.get(item.row) ?? []), item.top]);
  }
  return Math.max(...Array.from(rows.values()).map((row) => Math.max(...row) - Math.min(...row)));
}

// A limit figure far longer than any fixture's, set into the page: at desktop width the stress figures share one row
// (the limit unit stands beside its digits), so this makes the limit cell wrap whole to a second row to be measured.
async function plantLongLimit(page: Page): Promise<void> {
  await ledger(page).locator("[data-api-path=\"result.limit\"]").evaluate((element) => {
    element.textContent = "1.234.567.890.123.456.789";
  });
}

// The rows of the ledger cells: each row filled to the ledger's inner width, each cell (and so its divider) as tall as
// its row, and every cell drawing its dividers.
async function ledgerRows(page: Page): Promise<{ rows: number; problems: string[]; dividers: boolean }> {
  return ledger(page).evaluate((section) => {
    const cells = Array.from(section.children);
    const rows = new Map<number, DOMRect[]>();
    for (const cell of cells) {
      const rect = cell.getBoundingClientRect();
      rows.set(Math.round(rect.top), [...(rows.get(Math.round(rect.top)) ?? []), rect]);
    }
    const problems: string[] = [];
    for (const [top, row] of rows) {
      const width = row.reduce((sum, rect) => sum + rect.width, 0);
      if (Math.abs(width - section.clientWidth) > 1) {
        problems.push(`row at ${top}: cells ${Math.round(width)} px wide in a ${section.clientWidth} px ledger`);
      }
      const height = Math.max(...row.map((rect) => rect.height));
      for (const rect of row) {
        if (height - rect.height > 1) {
          problems.push(`row at ${top}: a cell and its divider ${Math.round(rect.height)} px tall in a ${Math.round(height)} px row`);
        }
      }
    }
    const dividers = cells.every((cell) => getComputedStyle(cell).boxShadow !== "none");
    return { rows: rows.size, problems, dividers };
  });
}

for (const [name, viewport] of [["desktop 1440 × 900", { width: 1440, height: 900 }], ["tablet 1024 × 1366", { width: 1024, height: 1366 }]] as const) {
  test.describe(`${name}, ledger rows`, () => {
    test.use({ viewport });

    for (const language of ["vi", "en"] as const) {
      test(`the ledger contents start level and a wrapped cell fills its row, ${language}`, async ({ page, baseURL }) => {
        await open(page, baseURL ?? "", language);
        if (viewport.width >= 1100) {
          await plantLongLimit(page);
        }
        const stress = await ledgerRows(page);
        expect(stress.problems).toEqual([]);
        expect(stress.dividers).toBe(true);
        if (viewport.width >= 1100) {
          // The planted long limit wraps its cell at desktop width, so the wrapped row is measured.
          expect(stress.rows).toBeGreaterThan(1);
        }
        expect(topSpread(await ledgerTops(page))).toBeLessThanOrEqual(2);
        await page.goto("/ho-so/mh-01");
        await page.getByRole("heading", { name: EXPLANATION[language] }).waitFor({ state: "visible", timeout: 30000 });
        expect((await ledgerRows(page)).problems).toEqual([]);
        const plain = await ledgerTops(page);
        expect(new Set(plain.map((item) => item.row)).size).toBe(1);
        expect(topSpread(plain)).toBeLessThanOrEqual(2);
      });
    }

    test("planted controls: a grade cell with no top room, a wrapped cell that does not grow and a short cell are caught", async ({ page, baseURL }) => {
      await page.context().addCookies([{ name: "credit09-lang", value: "vi", url: baseURL ?? "" }]);
      await page.goto("/ho-so/mh-01");
      await page.getByRole("heading", { name: EXPLANATION.vi }).waitFor({ state: "visible", timeout: 30000 });
      await ledger(page).locator(":scope > div:nth-child(2) > div").evaluate((element) => {
        (element as HTMLElement).style.paddingTop = "0px";
      });
      expect(topSpread(await ledgerTops(page))).toBeGreaterThan(2);
      await open(page, baseURL ?? "", "vi");
      if (viewport.width >= 1100) {
        await plantLongLimit(page);
      }
      await ledger(page).locator(":scope > div").evaluateAll((cells) => {
        (cells[2] as HTMLElement).style.flexGrow = "0";
        (cells[0] as HTMLElement).style.alignSelf = "flex-start";
        (cells[0] as HTMLElement).style.paddingBottom = "0px";
      });
      const planted = (await ledgerRows(page)).problems;
      if (viewport.width >= 1100) {
        expect(planted.some((problem) => problem.includes("px wide in a"))).toBe(true);
      }
      expect(planted.some((problem) => problem.includes("tall in a"))).toBe(true);
    });
  });
}

// Moves the keyboard focus by Tab to the ledger stop that holds the served figure at `path`.
async function tabToLedgerStop(page: Page, path: string): Promise<void> {
  for (let press = 0; press < 60; press += 1) {
    await page.keyboard.press("Tab");
    const reached = await page.evaluate((target) => {
      const active = document.activeElement;
      const section = document.querySelector("main section");
      return active !== null && section !== null && section.contains(active) && active.getAttribute("tabindex") === "0"
        && active.querySelector(`[data-api-path="${target}"]`) !== null;
    }, path);
    if (reached) {
      return;
    }
  }
  throw new Error(`no ledger stop for ${path} reached by Tab`);
}

// The focus ring of the focused element (its box grown by the outline width and offset): whether it is drawn and
// whether it lies wholly inside the ledger's padding box, where the ledger clips.
async function focusRing(page: Page): Promise<{ drawn: boolean; inside: boolean }> {
  return page.evaluate(() => {
    const active = document.activeElement as HTMLElement;
    const section = document.querySelector("main section") as HTMLElement;
    const style = getComputedStyle(active);
    const width = Number.parseFloat(style.outlineWidth);
    const reach = width + Number.parseFloat(style.outlineOffset);
    const ring = active.getBoundingClientRect();
    const frame = section.getBoundingClientRect();
    const left = frame.left + section.clientLeft;
    const top = frame.top + section.clientTop;
    const inside = ring.left - reach >= left - 0.5 && ring.top - reach >= top - 0.5
      && ring.right + reach <= left + section.clientWidth + 0.5 && ring.bottom + reach <= top + section.clientHeight + 0.5;
    return { drawn: style.outlineStyle !== "none" && width >= 2, inside };
  });
}

for (const [name, viewport, phone] of [
  ["desktop 1440 × 900", { width: 1440, height: 900 }, false],
  ["phone 390 × 844", { width: 390, height: 844 }, true],
] as const) {
  test.describe(`${name}, ledger focus ring`, () => {
    test.use(phone ? { viewport, isMobile: true, hasTouch: true, deviceScaleFactor: 3 } : { viewport });

    test("the focus ring of the first and last ledger figure lies wholly inside the ledger; planted control: a ring pushed past the edge is caught", async ({ page, baseURL }) => {
      await open(page, baseURL ?? "", "vi");
      if (phone) {
        expect(await phoneWidthProblems(page)).toEqual([]);
      }
      for (const path of ["result.shown_score", "result.limit"]) {
        await tabToLedgerStop(page, path);
        expect(await focusRing(page), path).toEqual({ drawn: true, inside: true });
      }
      await ledgerFigure(page, "result.limit").evaluate((element) => {
        (element as HTMLElement).style.outlineOffset = "40px";
      });
      expect((await focusRing(page)).inside).toBe(false);
    });
  });
}

// The facts behind the scroll cue of a ledger figure. The cue is shown when the figure runs past its box sideways and
// its cue layers (the edge shadows) are in its computed style; `overflowY` must stay false (a figure never scrolls
// up or down). `imageDiffers` (the box drawn with and without its own background) shows that the cue of a scrolling
// figure is drawn: the image of such a figure must differ; for a figure that fits it is recorded for diagnosis only.
async function cueFacts(page: Page, path: string): Promise<{ overflowX: boolean; overflowY: boolean; layers: boolean; imageDiffers: boolean }> {
  const figure = ledgerFigure(page, path);
  const box = await figure.evaluate((element) => ({
    overflowX: element.scrollWidth > element.clientWidth + 1,
    overflowY: element.scrollHeight > element.clientHeight + 1,
    layers: getComputedStyle(element).backgroundImage.includes("radial-gradient"),
  }));
  const withCue = await figure.screenshot({ animations: "disabled" });
  const style = (await figure.getAttribute("style")) ?? "";
  await figure.evaluate((element) => {
    (element as HTMLElement).style.background = "var(--surface)";
  });
  const plain = await figure.screenshot({ animations: "disabled" });
  await figure.evaluate((element, original) => element.setAttribute("style", original), style);
  return { ...box, imageDiffers: !withCue.equals(plain) };
}

function showsCue(facts: { overflowX: boolean; layers: boolean }): boolean {
  return facts.overflowX && facts.layers;
}

// The clearer cue on the phone, for every score and limit figure of the ledger: a figure that runs past its cell has
// its cut digits faded by a mask while its end is out of view, and its edge shade drawn in the field-line colour; a
// figure that fits, or one scrolled to its end, carries no mask.
async function fadeProblems(page: Page): Promise<string[]> {
  return ledger(page).evaluate((section) => {
    const probe = document.createElement("span");
    probe.style.color = "var(--field-line)";
    document.body.append(probe);
    const fieldLine = getComputedStyle(probe).color;
    probe.remove();
    const problems: string[] = [];
    for (const figure of Array.from(section.querySelectorAll<HTMLElement>("p[tabindex=\"0\"]"))) {
      const path = figure.querySelector("[data-api-path]")?.getAttribute("data-api-path") ?? "figure";
      const style = getComputedStyle(figure);
      const mask = style.getPropertyValue("mask-image") || style.getPropertyValue("-webkit-mask-image");
      const masked = mask !== "" && mask !== "none";
      const overflowing = figure.scrollWidth > figure.clientWidth + 1;
      const atEnd = figure.scrollLeft + figure.clientWidth >= figure.scrollWidth - 1;
      if (overflowing && !atEnd && !masked) {
        problems.push(`${path}: runs past its cell with no fade`);
      }
      if ((!overflowing || atEnd) && masked) {
        problems.push(`${path}: faded while ${overflowing ? "scrolled to its end" : "it fits"}`);
      }
      if (overflowing && !style.backgroundImage.includes(fieldLine)) {
        problems.push(`${path}: its edge shade is not in the field-line colour`);
      }
    }
    return problems;
  });
}

test.describe("phone 390 × 844", () => {
  test.use({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 3 });

  for (const language of ["vi", "en"] as const) {
    test(`a ledger figure that scrolls shows a cue and one that fits shows none, ${language}`, async ({ page, baseURL }) => {
      await open(page, baseURL ?? "", language);
      expect(await phoneWidthProblems(page)).toEqual([]);
      const wide = await cueFacts(page, "result.limit");
      expect(showsCue(wide)).toBe(true);
      // The cue of a scrolling figure is visible: its image differs from the same box with no cue layers.
      expect(wide.imageDiffers).toBe(true);
      expect(wide.overflowY, "stress result.limit: a figure scrolls up or down").toBe(false);
      expect((await cueFacts(page, "result.shown_score")).overflowY, "stress result.shown_score: a figure scrolls up or down").toBe(false);
      await page.goto("/ho-so/mh-01");
      await page.getByRole("heading", { name: EXPLANATION[language] }).waitFor({ state: "visible", timeout: 30000 });
      for (const path of ["result.limit", "result.shown_score"]) {
        const facts = await cueFacts(page, path);
        test.info().annotations.push({ type: "cue facts", description: `${language} ${path}: ${JSON.stringify(facts)}` });
        expect(facts.overflowX, `${path}: a figure that fits runs past its box sideways`).toBe(false);
        expect(facts.overflowY, `${path}: a figure scrolls up or down`).toBe(false);
        expect(showsCue(facts), path).toBe(false);
      }
    });
  }

  for (const language of ["vi", "en"] as const) {
    test(`a ledger figure that runs past its cell fades its cut digits under a field-line shade until its end is in view, ${language}`, async ({ page, baseURL }) => {
      await open(page, baseURL ?? "", language);
      expect(await phoneWidthProblems(page)).toEqual([]);
      expect(await fadeProblems(page)).toEqual([]);
      await ledgerFigure(page, "result.limit").evaluate((element) => {
        element.scrollLeft = element.scrollWidth;
      });
      await expect.poll(() => fadeProblems(page)).toEqual([]);
      await page.goto("/ho-so/mh-01");
      await page.getByRole("heading", { name: EXPLANATION[language] }).waitFor({ state: "visible", timeout: 30000 });
      expect(await fadeProblems(page)).toEqual([]);
    });
  }

  test("planted control: a fade on a figure that fits is caught", async ({ page, baseURL }) => {
    await page.context().addCookies([{ name: "credit09-lang", value: "vi", url: baseURL ?? "" }]);
    await page.goto("/ho-so/mh-01");
    await page.getByRole("heading", { name: EXPLANATION.vi }).waitFor({ state: "visible", timeout: 30000 });
    expect(await phoneWidthProblems(page)).toEqual([]);
    await ledgerFigure(page, "result.limit").evaluate((element) => {
      (element as HTMLElement).style.setProperty("mask-image", "linear-gradient(to right, black 80%, transparent)");
    });
    expect((await fadeProblems(page)).length).toBeGreaterThan(0);
  });

  test("planted control: a figure that runs past its cell with its fade taken away is caught", async ({ page, baseURL }) => {
    await open(page, baseURL ?? "", "vi");
    expect(await phoneWidthProblems(page)).toEqual([]);
    await ledgerFigure(page, "result.limit").evaluate((element) => {
      element.scrollLeft = 0;
      (element as HTMLElement).style.setProperty("animation", "none", "important");
      (element as HTMLElement).style.setProperty("mask-image", "none", "important");
      (element as HTMLElement).style.setProperty("-webkit-mask-image", "none", "important");
    });
    expect(await fadeProblems(page)).toContain("result.limit: runs past its cell with no fade");
  });

  test("planted control: a figure made to run past its box shows the cue, and one with no cue layers is caught", async ({ page, baseURL }) => {
    await page.context().addCookies([{ name: "credit09-lang", value: "vi", url: baseURL ?? "" }]);
    await page.goto("/ho-so/mh-01");
    await page.getByRole("heading", { name: EXPLANATION.vi }).waitFor({ state: "visible", timeout: 30000 });
    await ledger(page).locator("[data-api-path=\"result.shown_score\"]").evaluate((element) => {
      (element as HTMLElement).style.minWidth = "600px";
    });
    expect(showsCue(await cueFacts(page, "result.shown_score"))).toBe(true);
    await open(page, baseURL ?? "", "vi");
    await ledgerFigure(page, "result.limit").evaluate((element) => {
      (element as HTMLElement).style.background = "var(--surface)";
    });
    expect(showsCue(await cueFacts(page, "result.limit"))).toBe(false);
  });

  for (const language of ["vi", "en"] as const) {
    test(`the stress profile wraps at 390 × 844 with no cut text and no split figure; a wide ledger figure scrolls in its cell, ${language}`, async ({ page, baseURL }) => {
      await open(page, baseURL ?? "", language);
      expect(await phoneWidthProblems(page)).toEqual([]);
      expect(await cutProblems(page)).toEqual([]);
      expect(await splitFigures(page)).toEqual([]);
      const scroll = await ledgerScroll(page);
      expect(scroll.problems).toEqual([]);
      expect(scroll.scrolling).toContain("result.limit");
    });

    test(`a ledger figure that fits its cell does not scroll at 390 × 844, ${language}`, async ({ page, baseURL }) => {
      await page.context().addCookies([{ name: "credit09-lang", value: language, url: baseURL ?? "" }]);
      await page.goto("/ho-so/mh-01");
      await page.getByRole("heading", { name: EXPLANATION[language] }).waitFor({ state: "visible", timeout: 30000 });
      expect(await phoneWidthProblems(page)).toEqual([]);
      expect(await ledgerScroll(page)).toEqual({ problems: [], scrolling: [] });
    });
  }

  test("planted control: a wide ledger figure that clips instead of scrolling is caught", async ({ page, baseURL }) => {
    await open(page, baseURL ?? "", "vi");
    await page.evaluate(() => {
      document.querySelectorAll<HTMLElement>("main section [tabindex=\"0\"]").forEach((figure) => {
        figure.style.overflowX = "hidden";
      });
    });
    expect((await ledgerScroll(page)).problems).toContain("result.limit: wider than its cell and not scrollable");
    expect((await cutProblems(page)).some((problem) => problem.endsWith("cut by a hidden overflow"))).toBe(true);
  });
});

// The facts behind the fade of a ledger figure, printed beside a failure: its widths, its scroll position, its
// computed mask and its animation.
async function fadeFacts(page: Page, path: string): Promise<string> {
  return ledgerFigure(page, path).evaluate((element, figurePath) => {
    const style = getComputedStyle(element);
    const mask = style.getPropertyValue("mask-image") || style.getPropertyValue("-webkit-mask-image");
    const timeline = style.getPropertyValue("animation-timeline");
    return `${figurePath}: scrollWidth ${element.scrollWidth} px, clientWidth ${element.clientWidth} px, `
      + `scrollLeft ${Math.round(element.scrollLeft)} px, mask "${mask}", animation "${style.animationName}", timeline "${timeline}"`;
  }, path);
}

async function maskOf(page: Page, path: string): Promise<string> {
  return ledgerFigure(page, path).evaluate((element) => {
    const style = getComputedStyle(element);
    return style.getPropertyValue("mask-image") || style.getPropertyValue("-webkit-mask-image");
  });
}

// Every element of the page, the ledger figures left out, that still runs an animation or a transition, named by its
// tag, its first class, its animation name and its transition duration. The ledger figures are those of the loaded
// ledger (its keyboard stops) and those of the loading frame (the paragraphs of its cells).
async function animatedElements(page: Page): Promise<string[]> {
  return page.evaluate(() => {
    const figures = new Set<Element>(Array.from(document.querySelectorAll(
      "main section p[tabindex=\"0\"], .ledger-grid > [aria-hidden=\"true\"] > div > p",
    )));
    const found: string[] = [];
    for (const element of Array.from(document.querySelectorAll("*"))) {
      if (figures.has(element)) {
        continue;
      }
      const style = getComputedStyle(element);
      const moving = style.transitionDuration.split(",").some((duration) => duration.trim() !== "0s");
      if (style.animationName !== "none" || moving) {
        found.push(`${element.tagName.toLowerCase()}.${element.classList[0] ?? ""} ${style.animationName} / ${style.transitionDuration}`);
      }
    }
    return found;
  });
}

function motionReport(where: string, found: readonly string[]): string {
  return `${where}: ${found.length} element(s) still animated: ${found.slice(0, 5).join("; ")}`;
}

// With reduced motion every animation and transition is off, except the fade of a ledger figure that runs past its
// cell: that fade follows the figure's own sideways scroll and never changes by itself over time.
test.describe("phone 390 × 844, reduced motion", () => {
  test.use({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 3, reducedMotion: "reduce" });

  for (const language of ["vi", "en"] as const) {
    test(`with reduced motion a ledger figure that runs past its cell still fades its cut digits until its end is in view, ${language}`, async ({ page, baseURL }) => {
      await open(page, baseURL ?? "", language);
      expect(await phoneWidthProblems(page)).toEqual([]);
      const where = `${language} reduced motion, `;
      const wide = await ledgerFigure(page, "result.limit").evaluate((element) => element.scrollWidth > element.clientWidth + 1);
      expect(wide, `${where}${await fadeFacts(page, "result.limit")}`).toBe(true);
      expect(await fadeProblems(page), `${where}${await fadeFacts(page, "result.limit")}`).toEqual([]);
      const before = await maskOf(page, "result.limit");
      await page.waitForTimeout(500);
      expect(await maskOf(page, "result.limit"), `${where}${await fadeFacts(page, "result.limit")}`).toBe(before);
      await ledgerFigure(page, "result.limit").evaluate((element) => {
        element.scrollLeft = element.scrollWidth;
      });
      const scrolled = `${where}${await fadeFacts(page, "result.limit")}`;
      await expect.poll(() => fadeProblems(page), { message: scrolled }).toEqual([]);
      await page.goto("/ho-so/mh-01");
      await page.getByRole("heading", { name: EXPLANATION[language] }).waitFor({ state: "visible", timeout: 30000 });
      expect(await fadeProblems(page), `${where}${await fadeFacts(page, "result.limit")}`).toEqual([]);
    });
  }

  test("planted control: with reduced motion, a figure that runs past its cell with its fade taken away is caught", async ({ page, baseURL }) => {
    await open(page, baseURL ?? "", "vi");
    expect(await phoneWidthProblems(page)).toEqual([]);
    expect(await fadeProblems(page), `vi reduced motion, ${await fadeFacts(page, "result.limit")}`).toEqual([]);
    await ledgerFigure(page, "result.limit").evaluate((element) => {
      element.scrollLeft = 0;
      (element as HTMLElement).style.setProperty("animation", "none", "important");
      (element as HTMLElement).style.setProperty("mask-image", "none", "important");
      (element as HTMLElement).style.setProperty("-webkit-mask-image", "none", "important");
    });
    expect(await fadeProblems(page)).toContain("result.limit: runs past its cell with no fade");
  });

  test("with reduced motion no other element animates: the loading page, a held run and the stress page", async ({ page, baseURL }) => {
    await page.context().addCookies([{ name: "credit09-lang", value: "vi", url: baseURL ?? "" }]);
    await page.goto("/ho-so/kb-dang-tai", { waitUntil: "commit" });
    await expect(page.getByText("Đang tải kết quả hồ sơ…").first()).toBeVisible();
    const loading = await animatedElements(page);
    expect(loading, motionReport("/ho-so/kb-dang-tai loading", loading)).toEqual([]);
    await gotoLoaded(page, "/ho-so/kb-cho-kich-ban");
    await page.locator("#kich-ban-truong-0").fill("200.000");
    await page.getByRole("button", { name: "Chạy kịch bản" }).click();
    await expect(page.locator("[aria-busy=\"true\"]")).not.toHaveCount(0);
    const held = await animatedElements(page);
    expect(held, motionReport("/ho-so/kb-cho-kich-ban held", held)).toEqual([]);
    await open(page, baseURL ?? "", "vi");
    const stress = await animatedElements(page);
    expect(stress, motionReport(STRESS_PATH, stress)).toEqual([]);
  });
});
