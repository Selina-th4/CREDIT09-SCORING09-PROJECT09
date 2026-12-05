import { readFileSync } from "node:fs";
import { join } from "node:path";

import { expect, type Page, test } from "@playwright/test";

import {
  cellsOutsideCard,
  figuresOutsideCells,
  fillScenario,
  gotoLoaded,
  phoneWidthProblems,
  PLANTED_FIGURE,
  splitRanges,
  splitTableFigures,
  stretchedPanels,
} from "./support/page-checks";

// The figures of the result screens, in both languages: every points value of the waterfall (the sum row included)
// and every score value of the before/after table carries the points unit; the ledger limit unit is set like the
// score unit, smaller than the figure; the value sent for an edited field carries the amount unit; on a 390 px phone
// neighbouring figures of a result table stand at least one spacing step apart; a run that edits no field shows no
// edited-points table; and both result tables keep their table roles on the phone, where every cell of the result
// tables stays inside the content box of its card. At desktop width a range inside a warning sentence stays on one line,
// and each panel card is as high as its content. Beside the input of a What-if field, a base value wider than half
// the field group grows its column: it stays left of the input with the row gap between them and inside its group,
// and the input still shows the longest value the tests type. Each result table draws four columns where the result
// area is at least its four-column width and two-line rows where it is narrower; neighbouring figures stand at least
// two spacing steps apart in four columns and one step apart in two lines; and every figure stays whole inside its cell
// and its card, also with the widest value each field's hard range holds and on the long-label profile.

test.skip(process.env["CREDIT09_FIXTURE_MODE"] === "off", "runs on the fixtures only");

type Language = "vi" | "en";
const LANGUAGES: readonly Language[] = ["vi", "en"];

// Screen texts, written here by hand (never read from the copy module).
const TEXTS: Readonly<Record<Language, { explanation: string; whatif: string; run: string; result: string; points: string; amount: string }>> = {
  vi: { explanation: "Vì sao có kết quả này", whatif: "Thử kịch bản giả định", run: "Chạy kịch bản", result: "Kết quả kịch bản", points: "điểm", amount: "ĐVT" },
  en: { explanation: "Why this result", whatif: "Try a what-if scenario", run: "Run scenario", result: "Scenario result", points: "pts", amount: "CU" },
};
// The What-if form, where a warning sentence stands under its field (the first form of the page is the top-bar search).
const WHATIF_FORM = "form:has(#kich-ban-truong-0)";
const WATERFALL_ROWS = "ol[aria-labelledby=\"bieu-do-thac-nuoc\"] > li";
// The smallest gap between two neighbouring figures of a table row: one spacing step.
const FIGURE_GAP = 8;

async function openProfile(page: Page, baseURL: string, path: string, language: Language): Promise<void> {
  await page.context().addCookies([{ name: "credit09-lang", value: language, url: baseURL }]);
  await gotoLoaded(page, path);
  await page.getByRole("heading", { name: TEXTS[language].explanation }).waitFor({ state: "visible", timeout: 30000 });
}

async function runScenario(page: Page, baseURL: string, path: string, language: Language): Promise<void> {
  await openProfile(page, baseURL, path, language);
  await fillScenario(page, path, language);
  await page.getByRole("button", { name: TEXTS[language].run }).click();
  await page.getByRole("heading", { name: TEXTS[language].result }).waitFor({ state: "visible" });
}

// The texts that do not end with the unit, each named by where it was read.
export function withoutUnit(texts: ReadonlyArray<readonly [string, string]>, unit: string): string[] {
  return texts.filter(([, text]) => !text.trim().endsWith(` ${unit}`)).map(([where, text]) => `${where}: "${text.trim()}"`);
}

// The text of every waterfall row after its label: the value and what follows it, the sum row included.
async function waterfallValueTexts(page: Page): Promise<Array<[string, string]>> {
  return page.locator(WATERFALL_ROWS).evaluateAll((rows) => rows.map((row, index): [string, string] => {
    const parts = Array.from(row.children).filter((child) => child.getAttribute("aria-hidden") !== "true");
    const after = parts.slice(1).map((part) => (part as HTMLElement).innerText).join(" ");
    return [`waterfall row ${index + 1}`, after];
  }));
}

// The first line of each score cell of the before/after table (base, scenario, change).
async function scoreCellTexts(page: Page): Promise<Array<[string, string]>> {
  return page.locator("form table").first().locator("tbody tr").first().locator("td")
    .evaluateAll((cells) => cells.map((cell, index): [string, string] => [
      `score cell ${index + 1}`,
      ((cell as HTMLElement).innerText.split("\n")[0] ?? ""),
    ]));
}

// The value-sent cell of each row of the edited-points table.
async function sentValueTexts(page: Page): Promise<Array<[string, string]>> {
  return page.locator("form table").last().locator("tbody tr").evaluateAll((rows) => rows.map((row, index): [string, string] => [
    `value sent ${index + 1}`,
    ((row.querySelector("td") as HTMLElement | null)?.innerText ?? ""),
  ]));
}

// The unit beside the score figure and beside the limit figure of the ledger: the child of the figure that is not
// its value element, with its font, and the font size of the figure itself.
async function ledgerUnits(page: Page): Promise<{ problems: string[] }> {
  return page.locator("main section").first().evaluate((section) => {
    const read = (path: string) => {
      const value = section.querySelector(`[data-api-path="${path}"]`);
      const figure = value?.closest("[tabindex=\"0\"]") ?? null;
      const unit = figure === null ? null : Array.from(figure.children).find((child) => child !== value && !child.contains(value ?? null)) ?? null;
      return {
        figureSize: figure === null ? Number.NaN : Number.parseFloat(getComputedStyle(figure).fontSize),
        unit: unit === null ? null : { size: Number.parseFloat(getComputedStyle(unit).fontSize), family: getComputedStyle(unit).fontFamily },
      };
    };
    const score = read("result.shown_score");
    const limit = read("result.limit");
    const problems: string[] = [];
    if (score.unit === null) {
      problems.push("the score figure has no unit element");
    }
    if (limit.unit === null) {
      problems.push("the limit figure has no unit element");
    }
    if (score.unit !== null && limit.unit !== null) {
      if (Math.abs(score.unit.size - limit.unit.size) > 0.5 || score.unit.family !== limit.unit.family) {
        problems.push(`the limit unit (${limit.unit.size} px, ${limit.unit.family}) is not set like the score unit (${score.unit.size} px, ${score.unit.family})`);
      }
      if (!(limit.unit.size < limit.figureSize)) {
        problems.push(`the limit unit (${limit.unit.size} px) is not smaller than its figure (${limit.figureSize} px)`);
      }
    }
    return { problems };
  });
}

// The gaps below `minimum` between the texts of neighbouring value cells in each body row of the tables matched by
// `selector`, rows of words only (the grade row) left out.
async function narrowGaps(page: Page, selector: string, minimum: number): Promise<string[]> {
  return page.evaluate(({ tables, least }) => {
    const problems: string[] = [];
    Array.from(document.querySelectorAll(tables)).forEach((table, tableIndex) => {
      Array.from(table.querySelectorAll("tbody tr")).forEach((row, rowIndex) => {
        const cells = Array.from(row.querySelectorAll("td"));
        if (!cells.every((cell) => /\d|—/.test(cell.textContent ?? ""))) {
          return;
        }
        const boxes = cells.map((cell) => {
          const range = document.createRange();
          range.selectNodeContents(cell.firstElementChild ?? cell);
          return range.getBoundingClientRect();
        }).filter((rect) => rect.width > 0);
        for (let index = 1; index < boxes.length; index += 1) {
          const previous = boxes[index - 1];
          const current = boxes[index];
          if (previous === undefined || current === undefined || Math.abs(current.top - previous.top) > previous.height) {
            continue;
          }
          const gap = current.left - previous.right;
          if (gap < least) {
            problems.push(`table ${tableIndex + 1} row ${rowIndex + 1}: ${Math.round(gap)} px between cells ${index} and ${index + 1}`);
          }
        }
      });
    });
    return problems;
  }, { tables: selector, least: minimum });
}

// The Base and Scenario points of each row of the edited-points table that print no sign: a contribution is signed as
// in the waterfall; zero and the empty mark print none.
async function unsignedContributions(page: Page): Promise<string[]> {
  return page.locator("form table").last().evaluate((table) => {
    const problems: string[] = [];
    Array.from(table.querySelectorAll("tbody tr")).forEach((row, rowIndex) => {
      const cells = Array.from(row.querySelectorAll("td"));
      [1, 2].forEach((position) => {
        const text = (cells[position]?.textContent ?? "").trim();
        if (text === "" || text.startsWith("—") || /^0(\s|$)/.test(text)) {
          return;
        }
        if (!text.startsWith("+") && !text.startsWith("−")) {
          problems.push(`row ${rowIndex + 1} ${position === 1 ? "base" : "scenario"}: "${text}"`);
        }
      });
    });
    return problems;
  });
}

// Long invented figures written into the value cells of the last body row of both result tables, in the page language.
const LONG_FIGURES: Readonly<Record<Language, { amount: string; points: string }>> = {
  vi: { amount: "+98.765.432.101,25 ĐVT", points: "+1.234.567.890,5 điểm" },
  en: { amount: "+98,765,432,101.25 CU", points: "+1,234,567,890.5 pts" },
};

// Writes each long figure into the figure element the product already draws in the cell (the outermost element of the
// cell that does not wrap, followed down while it holds a single element and no text of its own), so the planted
// figure is drawn the way the product draws a figure; the element is marked as a planted figure. Returns the cells
// that hold no such element.
async function plantLongFigures(page: Page, language: Language): Promise<string[]> {
  return page.evaluate(({ figures, marker }) => {
    const missing: string[] = [];
    const tables = Array.from(document.querySelectorAll("form table"));
    tables.forEach((table, tableIndex) => {
      const rows = table.querySelectorAll("tbody tr");
      const row = rows[rows.length - 1];
      row?.querySelectorAll("td").forEach((cell, cellIndex) => {
        let figure = [cell, ...Array.from(cell.querySelectorAll("*"))]
          .find((element) => getComputedStyle(element).whiteSpace === "nowrap" && (element.textContent ?? "").trim() !== "");
        if (figure === undefined) {
          missing.push(`table ${tableIndex + 1} cell ${cellIndex + 1}`);
          return;
        }
        const ownText = (element: Element) => Array.from(element.childNodes)
          .some((node) => node.nodeType === Node.TEXT_NODE && (node.textContent ?? "").trim() !== "");
        while (figure.children.length === 1 && !ownText(figure)) {
          figure = figure.children[0] as Element;
        }
        figure.textContent = tableIndex === 0 || cellIndex === 0 ? figures.amount : figures.points;
        figure.setAttribute(marker, "");
      });
    });
    return missing;
  }, { figures: LONG_FIGURES[language], marker: PLANTED_FIGURE });
}

// The elements of the edited-points table that do not carry their explicit table role.
async function tableRoleProblems(page: Page, selector: string): Promise<string[]> {
  return page.locator(selector).evaluate((table) => {
    const problems: string[] = [];
    const check = (element: Element, role: string) => {
      if (element.getAttribute("role") !== role) {
        problems.push(`${element.tagName.toLowerCase()} has role ${element.getAttribute("role") ?? "none"}, not ${role}`);
      }
    };
    check(table, "table");
    table.querySelectorAll("thead, tbody").forEach((group) => check(group, "rowgroup"));
    table.querySelectorAll("tr").forEach((row) => check(row, "row"));
    table.querySelectorAll("th[scope=\"col\"]").forEach((cell) => check(cell, "columnheader"));
    table.querySelectorAll("th[scope=\"row\"]").forEach((cell) => check(cell, "rowheader"));
    table.querySelectorAll("td").forEach((cell) => check(cell, "cell"));
    return problems;
  });
}

test.describe("desktop 1440 × 900", () => {
  test.use({ viewport: { width: 1440, height: 900 } });

  for (const language of LANGUAGES) {
    test(`every waterfall value, the sum row included, carries the points unit, ${language}`, async ({ page, baseURL }) => {
      for (const path of ["/ho-so/mh-01", "/ho-so/mh-02", "/ho-so/mh-03"]) {
        await openProfile(page, baseURL ?? "", path, language);
        const texts = await waterfallValueTexts(page);
        expect(texts.length, path).toBeGreaterThan(2);
        expect(withoutUnit(texts, TEXTS[language].points), path).toEqual([]);
      }
    });

    test(`each score value of the before/after table carries the points unit, ${language}`, async ({ page, baseURL }) => {
      await runScenario(page, baseURL ?? "", "/ho-so/mh-01", language);
      const texts = await scoreCellTexts(page);
      expect(texts).toHaveLength(3);
      expect(withoutUnit(texts, TEXTS[language].points)).toEqual([]);
    });

    test(`the value sent for an edited field carries the amount unit, ${language}`, async ({ page, baseURL }) => {
      await runScenario(page, baseURL ?? "", "/ho-so/mh-01", language);
      const texts = await sentValueTexts(page);
      expect(texts.length).toBeGreaterThan(0);
      expect(withoutUnit(texts, TEXTS[language].amount)).toEqual([]);
    });

    test(`the ledger limit unit is set like the score unit, smaller than its figure, ${language}`, async ({ page, baseURL }) => {
      await openProfile(page, baseURL ?? "", "/ho-so/mh-01", language);
      expect((await ledgerUnits(page)).problems).toEqual([]);
    });

    test(`a run that edits no field shows no edited-points table, ${language}`, async ({ page, baseURL }) => {
      await runScenario(page, baseURL ?? "", "/ho-so/kb-khong-doi", language);
      await expect(page.locator("form [aria-live=\"polite\"] table")).toHaveCount(1);
    });

    test(`a range inside a warning sentence stays on one line at desktop width, ${language}`, async ({ page, baseURL }) => {
      await runScenario(page, baseURL ?? "", "/ho-so/mh-02", language);
      const ranges = await splitRanges(page, WHATIF_FORM);
      expect(ranges.found).toBeGreaterThan(0);
      expect(ranges.problems).toEqual([]);
    });

    test(`each panel card is as high as its content at desktop width, ${language}`, async ({ page, baseURL }) => {
      await page.context().addCookies([{ name: "credit09-lang", value: language, url: baseURL ?? "" }]);
      await gotoLoaded(page, "/ho-so/kb-tu-choi-danh-gia");
      await page.getByRole("heading", { name: TEXTS[language].whatif }).waitFor({ state: "visible", timeout: 30000 });
      expect(await stretchedPanels(page), "ST-7").toEqual([]);
      await openProfile(page, baseURL ?? "", "/ho-so/kb-quy-tac-loi", language);
      expect(await stretchedPanels(page), "ST-14").toEqual([]);
      await openProfile(page, baseURL ?? "", "/ho-so/mh-01", language);
      expect(await stretchedPanels(page), "mh-01").toEqual([]);
      await runScenario(page, baseURL ?? "", "/ho-so/mh-02", language);
      expect(await stretchedPanels(page), "ST-10").toEqual([]);
    });
  }

  for (const language of LANGUAGES) {
    test(`the base and scenario points of the edited-points table are signed as in the waterfall, ${language}`, async ({ page, baseURL }) => {
      for (const path of ["/ho-so/mh-01", "/ho-so/mh-02"]) {
        await runScenario(page, baseURL ?? "", path, language);
        expect(await page.locator("form table").last().locator("tbody tr").count(), path).toBeGreaterThan(0);
        expect(await unsignedContributions(page), path).toEqual([]);
      }
    });
  }

  test("planted control: a base point of the edited-points table with its sign taken away is caught", async ({ page, baseURL }) => {
    await runScenario(page, baseURL ?? "", "/ho-so/mh-01", "vi");
    await page.locator("form table").last().locator("tbody tr").first().locator("td").nth(1).evaluate((cell) => {
      cell.textContent = (cell.textContent ?? "").trim().replace(/^[+−]/, "");
    });
    expect((await unsignedContributions(page)).length).toBeGreaterThan(0);
  });

  test("planted controls: a range that breaks between its ends and a panel stretched past its content are caught at desktop width", async ({ page, baseURL }) => {
    await openProfile(page, baseURL ?? "", "/ho-so/mh-01", "vi");
    await page.evaluate(() => {
      const sentence = document.createElement("p");
      sentence.className = "planted-range";
      sentence.style.width = "10ch";
      sentence.style.fontFamily = "monospace";
      sentence.textContent = "Thu nhập minh hoạ nằm ngoài khoảng thường gặp (25.000 – 1.500.000,5).";
      document.querySelector("main")?.append(sentence);
    });
    const planted = await splitRanges(page, "p.planted-range");
    expect(planted.found).toBe(1);
    expect(planted.problems.length).toBeGreaterThan(0);
    await page.locator(".main-grid > *").first().evaluate((panel) => {
      (panel as HTMLElement).style.minHeight = `${Math.round(panel.getBoundingClientRect().height) + 200}px`;
    });
    expect((await stretchedPanels(page)).length).toBeGreaterThan(0);
  });

  test("planted controls: a waterfall row without its unit, a score cell without its unit, a unit set at the figure size and a result with the edited-points table are caught", async ({ page, baseURL }) => {
    expect(withoutUnit([["planted", "612,3 điểm"]], "điểm")).toEqual([]);
    await openProfile(page, baseURL ?? "", "/ho-so/mh-01", "vi");
    await page.locator(WATERFALL_ROWS).last().evaluate((row) => {
      const planted = row.cloneNode(true) as HTMLElement;
      const parts = Array.from(planted.children).filter((child) => child.getAttribute("aria-hidden") !== "true");
      parts.slice(1).forEach((part) => part.remove());
      const value = document.createElement("span");
      value.textContent = "612,3";
      planted.append(value);
      row.after(planted);
    });
    expect(withoutUnit(await waterfallValueTexts(page), "điểm").length).toBeGreaterThan(0);
    await page.locator("main section").first().evaluate((section) => {
      const value = section.querySelector("[data-api-path=\"result.limit\"]");
      const figure = value?.closest("[tabindex=\"0\"]");
      if (figure instanceof HTMLElement) {
        const unit = document.createElement("span");
        unit.textContent = "ĐVT";
        unit.style.fontSize = getComputedStyle(figure).fontSize;
        figure.append(unit);
        Array.from(figure.children).filter((child) => child !== value && child !== unit).forEach((child) => child.remove());
      }
    });
    expect((await ledgerUnits(page)).problems.length).toBeGreaterThan(0);
    await runScenario(page, baseURL ?? "", "/ho-so/mh-01", "vi");
    await expect(page.locator("form [aria-live=\"polite\"] table")).toHaveCount(2);
    await page.locator("form table").first().locator("tbody tr").first().locator("td").first().evaluate((cell) => {
      cell.textContent = "612,3";
    });
    expect(withoutUnit(await scoreCellTexts(page), "điểm").length).toBeGreaterThan(0);
  });
});

test.describe("phone 390 × 844", () => {
  test.use({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 3 });

  for (const language of LANGUAGES) {
    test(`neighbouring figures of the result tables stand at least ${FIGURE_GAP} px apart, ${language}`, async ({ page, baseURL }) => {
      for (const path of ["/ho-so/mh-01", "/ho-so/mh-02"]) {
        await runScenario(page, baseURL ?? "", path, language);
        expect(await phoneWidthProblems(page), path).toEqual([]);
        expect(await narrowGaps(page, "form table", FIGURE_GAP), path).toEqual([]);
      }
    });

    test(`the edited-points table keeps its table roles, ${language}`, async ({ page, baseURL }) => {
      await runScenario(page, baseURL ?? "", "/ho-so/mh-01", language);
      expect(await phoneWidthProblems(page)).toEqual([]);
      expect(await tableRoleProblems(page, "form table >> nth=-1")).toEqual([]);
    });

    test(`the before/after table keeps its table roles, ${language}`, async ({ page, baseURL }) => {
      await runScenario(page, baseURL ?? "", "/ho-so/mh-01", language);
      expect(await phoneWidthProblems(page)).toEqual([]);
      expect(await tableRoleProblems(page, "form table >> nth=0")).toEqual([]);
    });

    test(`every cell of the result tables stays inside the content box of its card, ${language}`, async ({ page, baseURL }) => {
      for (const path of ["/ho-so/mh-01", "/ho-so/mh-02", "/ho-so/kb-khong-doi"]) {
        await runScenario(page, baseURL ?? "", path, language);
        expect(await phoneWidthProblems(page), path).toEqual([]);
        expect(await cellsOutsideCard(page), path).toEqual([]);
      }
    });
  }

  for (const language of LANGUAGES) {
    test(`a figure wider than its column stays whole inside its cell and its card, ${language}`, async ({ page, baseURL }) => {
      for (const path of ["/ho-so/mh-01", "/ho-so/mh-02"]) {
        await runScenario(page, baseURL ?? "", path, language);
        expect(await plantLongFigures(page, language), path).toEqual([]);
        expect(await phoneWidthProblems(page), path).toEqual([]);
        expect(await figuresOutsideCells(page), path).toEqual([]);
        expect(await splitTableFigures(page), path).toEqual([]);
      }
    });
  }

  test("planted control: a cell held narrower than its figure is caught", async ({ page, baseURL }) => {
    await runScenario(page, baseURL ?? "", "/ho-so/mh-01", "vi");
    expect(await figuresOutsideCells(page)).toEqual([]);
    expect(await plantLongFigures(page, "vi")).toEqual([]);
    await page.locator("form table").first().locator("tbody tr").last().locator("td").first().evaluate((cell) => {
      const element = cell as HTMLElement;
      element.style.flex = "0 0 40px";
      element.style.width = "40px";
      element.style.maxWidth = "40px";
      element.style.minWidth = "0px";
      element.style.overflow = "visible";
    });
    expect((await figuresOutsideCells(page)).length).toBeGreaterThan(0);
  });

  test("planted control: a planted figure allowed to wrap in a narrow cell is caught as split", async ({ page, baseURL }) => {
    await runScenario(page, baseURL ?? "", "/ho-so/mh-01", "vi");
    expect(await plantLongFigures(page, "vi")).toEqual([]);
    expect(await splitTableFigures(page)).toEqual([]);
    await page.locator("form table").first().locator("tbody tr").last().locator("td").first().evaluate((cell, marker) => {
      const element = cell as HTMLElement;
      element.style.flex = "0 0 40px";
      element.style.width = "40px";
      element.style.maxWidth = "40px";
      element.style.minWidth = "0px";
      element.querySelector<HTMLElement>(`[${marker}]`)?.style.setProperty("white-space", "normal");
    }, PLANTED_FIGURE);
    expect((await splitTableFigures(page)).length).toBeGreaterThan(0);
  });

  test("planted control: a result table widened past its card by a planted negative margin is caught", async ({ page, baseURL }) => {
    await runScenario(page, baseURL ?? "", "/ho-so/mh-01", "en");
    await page.locator("form table").first().evaluate((table) => {
      (table as HTMLElement).style.marginRight = "-40px";
      (table as HTMLElement).style.width = "calc(100% + 40px)";
    });
    expect((await cellsOutsideCard(page)).length).toBeGreaterThan(0);
  });

  test("planted control: a before/after table cell without its role is caught", async ({ page, baseURL }) => {
    await runScenario(page, baseURL ?? "", "/ho-so/mh-01", "vi");
    await page.locator("form table").first().locator("tbody td").first().evaluate((cell) => {
      cell.removeAttribute("role");
    });
    expect((await tableRoleProblems(page, "form table >> nth=0")).length).toBeGreaterThan(0);
  });

  test("planted controls: figures of a row with no gap and a table without its roles are caught", async ({ page }) => {
    await page.goto("/");
    expect(await phoneWidthProblems(page)).toEqual([]);
    await page.evaluate(() => {
      const table = document.createElement("table");
      table.className = "planted-figures";
      table.style.borderCollapse = "collapse";
      const body = table.appendChild(document.createElement("tbody"));
      const row = body.appendChild(document.createElement("tr"));
      for (const text of ["15.000 ĐVT", "27.500 ĐVT", "+12.500 ĐVT"]) {
        const cell = row.appendChild(document.createElement("td"));
        cell.style.padding = "0";
        cell.style.whiteSpace = "nowrap";
        cell.textContent = text;
      }
      document.querySelector("main")?.append(table);
    });
    expect((await narrowGaps(page, "table.planted-figures", FIGURE_GAP)).length).toBeGreaterThan(0);
    expect((await tableRoleProblems(page, "table.planted-figures")).length).toBeGreaterThan(0);
  });
});

// A long invented amount written into the base value of the first What-if field: the stress profile's limit as the
// ledger prints it, in the page language.
const LONG_BASE: Readonly<Record<Language, string>> = { vi: "98.765.432.101,25 ĐVT", en: "98,765,432,101.25 CU" };
// The longest value the tests type into a What-if field, in the grammar of each language.
const LONGEST_TYPED: Readonly<Record<Language, string>> = { vi: "9.000.000", en: "9,000,000" };

// Writes the long amount into the base value element of the first field group (the row of the first input).
async function plantLongBase(page: Page, language: Language): Promise<void> {
  await page.locator("#kich-ban-truong-0").evaluate((input, text) => {
    const base = input.parentElement?.querySelector("[data-api-path]");
    if (base !== null && base !== undefined) {
      base.textContent = text;
    }
  }, LONG_BASE[language]);
}

// The base value of the first field group against its input and its group: the drawn text of the base value stays
// left of the input by at least the row's column gap and inside the group's content box, and the input's content
// box is at least as wide as the longest typed value drawn in the input's own font.
async function baseValueProblems(page: Page, language: Language, width: number): Promise<string[]> {
  return page.locator("#kich-ban-truong-0").evaluate((input, { typed, where }) => {
    const row = input.parentElement as HTMLElement;
    const group = row.parentElement as HTMLElement;
    const base = row.querySelector<HTMLElement>("[data-api-path]");
    if (base === null) {
      return [`${where}: no base value element beside the input`];
    }
    const range = document.createRange();
    range.selectNodeContents(base);
    const text = range.getBoundingClientRect();
    const field = input.getBoundingClientRect();
    const fieldStyle = getComputedStyle(input);
    // Measured from the border box: the client width of a text input is already its content width.
    const inputContent = field.width - Number.parseFloat(fieldStyle.borderLeftWidth) - Number.parseFloat(fieldStyle.borderRightWidth) - Number.parseFloat(fieldStyle.paddingLeft) - Number.parseFloat(fieldStyle.paddingRight);
    const probe = document.createElement("span");
    probe.style.position = "absolute";
    probe.style.whiteSpace = "nowrap";
    probe.style.font = fieldStyle.font;
    probe.style.letterSpacing = fieldStyle.letterSpacing;
    probe.textContent = typed;
    document.body.append(probe);
    const typedWidth = probe.getBoundingClientRect().width;
    probe.remove();
    const gap = Number.parseFloat(getComputedStyle(row).columnGap);
    const frame = getComputedStyle(group);
    const box = group.getBoundingClientRect();
    const groupLeft = box.left + Number.parseFloat(frame.borderLeftWidth) + Number.parseFloat(frame.paddingLeft);
    const groupRight = box.right - Number.parseFloat(frame.borderRightWidth) - Number.parseFloat(frame.paddingRight);
    const reasons: string[] = [];
    if (text.right + gap > field.left) {
      reasons.push("the base value runs under the input");
    }
    if (text.left < groupLeft || text.right > groupRight) {
      reasons.push("the base value runs past its group");
    }
    if (inputContent < typedWidth) {
      reasons.push("the input is narrower than the longest typed value");
    }
    if (reasons.length === 0) {
      return [];
    }
    const px = (value: number) => Math.round(value * 10) / 10;
    return [`${where}: base value ${px(text.left)}–${px(text.right)} px, input from ${px(field.left)} px (box ${px(field.width)} px, client ${(input as HTMLElement).clientWidth} px, padding ${fieldStyle.paddingLeft} + ${fieldStyle.paddingRight}, border ${fieldStyle.borderLeftWidth} + ${fieldStyle.borderRightWidth}, content ${px(inputContent)} px, needs ${px(typedWidth)} px), gap ${px(gap)} px, group content ${px(groupLeft)}–${px(groupRight)} px; ${reasons.join("; ")}`];
  }, { typed: LONGEST_TYPED[language], where: `${language} ${width}` });
}

for (const [name, viewport] of [["desktop 1100 × 900", { width: 1100, height: 900 }], ["desktop 1440 × 900", { width: 1440, height: 900 }]] as const) {
  test.describe(`${name}, base values`, () => {
    test.use({ viewport });

    for (const language of LANGUAGES) {
      test(`a long base value stays left of the input and inside its group, and the input still shows the longest typed value, ${language}`, async ({ page, baseURL }) => {
        await openProfile(page, baseURL ?? "", "/ho-so/mh-01", language);
        await plantLongBase(page, language);
        expect(await baseValueProblems(page, language, viewport.width)).toEqual([]);
      });
    }

    if (viewport.width === 1100) {
      test("planted control: a long base value in a column that gives way to the input is caught", async ({ page, baseURL }) => {
        await openProfile(page, baseURL ?? "", "/ho-so/mh-01", "vi");
        await plantLongBase(page, "vi");
        expect(await baseValueProblems(page, "vi", viewport.width)).toEqual([]);
        await page.locator("#kich-ban-truong-0").evaluate((input) => {
          (input.parentElement as HTMLElement).style.gridTemplateColumns = "minmax(0, 1fr) minmax(0, 1fr)";
        });
        expect((await baseValueProblems(page, "vi", viewport.width)).length).toBeGreaterThan(0);
      });
    }
  });
}

// The two result tables of a What-if run, the before/after table first, and the result area that holds them.
const RESULT_TABLES = "form [aria-live=\"polite\"] table";
const RESULT_AREA = "form [aria-live=\"polite\"]";
const TABLE_NAMES = ["before/after", "edited points"] as const;
type TableName = (typeof TABLE_NAMES)[number];
// The four-column width of each table: where the result area is narrower, the table draws each row in two lines.
const FOUR_COLUMN_WIDTH: Readonly<Record<TableName, number>> = { "before/after": 568, "edited points": 663 };
// In four columns each figure keeps a full spacing step on both sides, so two neighbouring figures stand at least two
// steps apart; in two lines at least one step, as on the phone; 0.5 px is left for sub-pixel rounding.
const TABLE_FIGURE_GAP = 16;
const GAP_ROUNDING = 0.5;
const STRESS_PATH = "/ho-so/mh-ho-so-minh-hoa-co-ma-rat-dai-de-kiem-tra-viec-xuong-dong-01";

// For each result table: the form it is drawn in (four columns, or two-line rows when the last cell of its first
// body row starts below the first cell) against the form the width of the result area calls for, for the tables named
// in `formOf`; then, in each body row, the gaps under the least gap of the drawn form between the drawn texts of
// neighbouring value cells on one line (the text of the outermost element of a cell that does not wrap, or the cell's
// contents), each named by its table, row and column headers; and, per table, its width, its least width and the
// content width of its card.
async function figureGaps(page: Page, where: string, formOf: readonly TableName[] = TABLE_NAMES): Promise<{ problems: string[]; forms: string[]; widths: string[] }> {
  return page.evaluate(({ selector, areaSelector, names, fourColumn, checked, wide, narrow, rounding, at }) => {
    const px = (value: number) => Math.round(value * 10) / 10;
    const problems: string[] = [];
    const forms: string[] = [];
    const widths: string[] = [];
    const area = document.querySelector<HTMLElement>(areaSelector);
    // The content width as laid out, fractions kept (the client width is rounded to a whole px).
    let areaWidth = Number.NaN;
    if (area !== null) {
      const frame = getComputedStyle(area);
      areaWidth = area.getBoundingClientRect().width - (Number.parseFloat(frame.borderLeftWidth) || 0)
        - (Number.parseFloat(frame.borderRightWidth) || 0) - (Number.parseFloat(frame.paddingLeft) || 0)
        - (Number.parseFloat(frame.paddingRight) || 0);
    }
    Array.from(document.querySelectorAll<HTMLElement>(selector)).forEach((table, tableIndex) => {
      const name = names[tableIndex] ?? `table ${tableIndex + 1}`;
      const threshold = (fourColumn as Readonly<Record<string, number>>)[name] ?? Number.NaN;
      const firstCells = Array.from(table.querySelector("tbody tr")?.children ?? []).map((cell) => cell.getBoundingClientRect());
      const first = firstCells[0];
      const last = firstCells[firstCells.length - 1];
      const drawn = first !== undefined && last !== undefined && last.top >= first.bottom - 0.5 ? "two lines" : "four columns";
      const expected = areaWidth < threshold ? "two lines" : "four columns";
      forms.push(`${at}: ${name}: area ${px(areaWidth)} px, N ${threshold} px, drawn in ${drawn}`);
      if (checked.includes(name) && drawn !== expected) {
        problems.push(`${at}: ${name}: area ${px(areaWidth)} px, N ${threshold} px, drawn in ${drawn}, expected ${expected}`);
      }
      const least = drawn === "two lines" ? narrow : wide;
      const headers = Array.from(table.querySelectorAll("thead th")).map((cell) => (cell.textContent ?? "").trim());
      Array.from(table.querySelectorAll("tbody tr")).forEach((row, rowIndex) => {
        const boxes = Array.from(row.querySelectorAll("td")).map((cell) => {
          const figure = [cell, ...Array.from(cell.querySelectorAll("*"))]
            .find((element) => getComputedStyle(element).whiteSpace === "nowrap" && (element.textContent ?? "").trim() !== "") ?? cell;
          const range = document.createRange();
          range.selectNodeContents(figure);
          return range.getBoundingClientRect();
        });
        for (let index = 1; index < boxes.length; index += 1) {
          const previous = boxes[index - 1];
          const current = boxes[index];
          if (previous === undefined || current === undefined || previous.width === 0 || current.width === 0
              || Math.abs(current.top - previous.top) > previous.height) {
            continue;
          }
          const gap = current.left - previous.right;
          if (gap < least - rounding) {
            problems.push(`${at}: ${name} row ${rowIndex + 1}, columns "${headers[index] ?? ""}" and "${headers[index + 1] ?? ""}": ${px(gap)} px (${drawn})`);
          }
        }
      });
      const width = table.getBoundingClientRect().width;
      const kept = table.style.width;
      table.style.width = "min-content";
      const leastWidth = table.getBoundingClientRect().width;
      table.style.width = kept;
      const card = table.closest(".main-grid > *");
      let content = Number.NaN;
      if (card !== null) {
        const frame = getComputedStyle(card);
        content = card.getBoundingClientRect().width - (Number.parseFloat(frame.borderLeftWidth) || 0)
          - (Number.parseFloat(frame.borderRightWidth) || 0) - (Number.parseFloat(frame.paddingLeft) || 0)
          - (Number.parseFloat(frame.paddingRight) || 0);
      }
      widths.push(`${at}: ${name} table ${px(width)} px, least width ${px(leastWidth)} px, card content ${px(content)} px`);
    });
    return { problems, forms, widths };
  }, {
    selector: RESULT_TABLES,
    areaSelector: RESULT_AREA,
    names: [...TABLE_NAMES] as string[],
    fourColumn: FOUR_COLUMN_WIDTH,
    checked: [...formOf] as string[],
    wide: TABLE_FIGURE_GAP,
    narrow: FIGURE_GAP,
    rounding: GAP_ROUNDING,
    at: where,
  });
}

// The upper ends of the editable fields, read from the rules fixture, in the order of their inputs.
const HARD_HIGH: ReadonlyArray<{ name: string; high: number }> = (JSON.parse(
  readFileSync(join(process.cwd(), "fixtures", "rules.json"), "utf8"),
) as { result: { editable_fields: Array<{ name: string; hard_range: { high: number } }> } })
  .result.editable_fields.map((field) => ({ name: field.name, high: field.hard_range.high }));

// The largest number below a positive end: the end's 64-bit form less one unit in its last place. It stays below the
// end when it is read back, and its shortest text keeps as many significant digits as a number can.
function largestBelow(end: number): number {
  const view = new DataView(new ArrayBuffer(8));
  view.setFloat64(0, end);
  const low = view.getUint32(4);
  if (low > 0) {
    view.setUint32(4, low - 1);
  } else {
    view.setUint32(0, view.getUint32(0) - 1);
    view.setUint32(4, 0xffffffff);
  }
  return view.getFloat64(0);
}

// A number as the user types it in the page language: the integer digits in groups of three, then the decimal mark.
function typedText(value: number, language: Language): string {
  const [whole = "", fraction] = String(value).split(".");
  const grouped = whole.replace(/\B(?=(\d{3})+(?!\d))/g, language === "vi" ? "." : ",");
  return fraction === undefined ? grouped : `${grouped}${language === "vi" ? "," : "."}${fraction}`;
}

function significantDigits(text: string): number {
  return text.replace(/\D/g, "").replace(/^0+/, "").length;
}

// Types in each field the largest number below its upper end, runs the What-if, and returns, per field, the number
// of significant digits typed and the characters of its value-sent cell (counts only, never the value).
async function runWidest(page: Page, baseURL: string, path: string, language: Language): Promise<string[]> {
  await openProfile(page, baseURL, path, language);
  const typed = HARD_HIGH.map((field) => ({ ...field, value: largestBelow(field.high) }));
  for (const [index, field] of typed.entries()) {
    expect(field.value < field.high, `${field.name}: the typed number is below its upper end`).toBe(true);
    expect(Number(String(field.value)) < field.high, `${field.name}: the number read back is below its upper end`).toBe(true);
    await page.locator(`#kich-ban-truong-${index}`).fill(typedText(field.value, language));
  }
  await page.getByRole("button", { name: TEXTS[language].run }).click();
  await page.getByRole("heading", { name: TEXTS[language].result }).waitFor({ state: "visible" });
  const sent = await page.locator(RESULT_TABLES).last().locator("tbody tr").evaluateAll((rows) =>
    rows.map((row) => (row.querySelector("td")?.textContent ?? "").trim().length));
  return typed.map((field, index) =>
    `${field.name} ${language}: ${significantDigits(String(field.value))} significant digits typed, value-sent cell ${sent[index] ?? 0} characters`);
}

// The two result tables after a run, in the form their result area calls for, with the gaps of that form, and whole
// inside their cells and card.
async function expectTablesHeld(page: Page, where: string, notes: readonly string[] = [], formOf: readonly TableName[] = TABLE_NAMES): Promise<void> {
  await expect(page.locator(RESULT_TABLES)).toHaveCount(2);
  const found = await figureGaps(page, where, formOf);
  const context = [...notes, ...found.forms, ...found.widths].join("; ");
  expect(found.problems, context).toEqual([]);
  expect(await cellsOutsideCard(page), context).toEqual([]);
  expect(await figuresOutsideCells(page), context).toEqual([]);
  expect(await splitTableFigures(page), context).toEqual([]);
}

for (const [name, viewport] of [
  ["desktop 1440 × 900", { width: 1440, height: 900 }],
  ["desktop 1100 × 900", { width: 1100, height: 900 }],
  ["tablet 1024 × 1366", { width: 1024, height: 1366 }],
] as const) {
  test.describe(`${name}, result table spacing`, () => {
    test.use({ viewport });

    for (const language of LANGUAGES) {
      test(`each result table is drawn in the form of its result-area width, keeps the gap of that form and stays whole inside its card, ${language}`, async ({ page, baseURL }) => {
        await runScenario(page, baseURL ?? "", "/ho-so/mh-01", language);
        await expectTablesHeld(page, `${viewport.width} ${language}`);
      });
    }

    if (viewport.width === 1024) {
      test("planted control: the before/after table with no set width and 4 px side padding is caught", async ({ page, baseURL }) => {
        await runScenario(page, baseURL ?? "", "/ho-so/mh-01", "vi");
        await expect(page.locator(RESULT_TABLES)).toHaveCount(2);
        const clean = await figureGaps(page, "1024 vi");
        expect(clean.problems, [...clean.forms, ...clean.widths].join("; ")).toEqual([]);
        await page.locator(RESULT_TABLES).first().evaluate((table) => {
          (table as HTMLElement).style.width = "auto";
          table.querySelectorAll<HTMLElement>("th, td").forEach((cell) => {
            cell.style.paddingLeft = "4px";
            cell.style.paddingRight = "4px";
          });
        });
        const planted = await figureGaps(page, "1024 vi");
        expect(planted.problems.some((problem) => problem.includes("before/after row")), [...planted.forms, ...planted.widths].join("; "))
          .toBe(true);
      });
    }
  });
}

// The content width of the result area as laid out, fractions kept.
async function resultAreaWidth(page: Page): Promise<number> {
  return page.locator(RESULT_AREA).evaluate((area) => {
    const frame = getComputedStyle(area);
    return area.getBoundingClientRect().width - (Number.parseFloat(frame.borderLeftWidth) || 0)
      - (Number.parseFloat(frame.borderRightWidth) || 0) - (Number.parseFloat(frame.paddingLeft) || 0)
      - (Number.parseFloat(frame.paddingRight) || 0);
  });
}

// A result-area width more than 0.01 px away from the width a test sets out to reach.
export function areaWidthProblems(where: string, found: number, expected: number): string[] {
  return Math.abs(found - expected) <= 0.01 ? [] : [`${where}: area ${Math.round(found * 100) / 100} px, expected ${expected} px`];
}

// The window widths at which the result area of each table is one px under its four-column width and at it, with
// the 16 px gutter and panel padding below 820 px: the before/after table on the ST-9 result, the edited-points table
// on mh-02, whose answer has both fields. Each test first reads the area width its window gives.
for (const { table, path, windows } of [
  { table: "before/after", path: "/ho-so/mh-01", windows: [{ width: 633, area: 567 }, { width: 634, area: 568 }] },
  { table: "edited points", path: "/ho-so/mh-02", windows: [{ width: 728, area: 662 }, { width: 729, area: 663 }] },
] as const) {
  for (const { width, area } of windows) {
    test.describe(`window ${width} × 900, the ${table} table at its four-column width`, () => {
      test.use({ viewport: { width, height: 900 } });

      for (const language of LANGUAGES) {
        test(`the ${table} table is drawn in the form of its result-area width, ${language}`, async ({ page, baseURL }) => {
          await runScenario(page, baseURL ?? "", path, language);
          expect(areaWidthProblems(`${width} ${language}`, await resultAreaWidth(page), area)).toEqual([]);
          await expectTablesHeld(page, `${width} ${language}`, [], [table]);
        });
      }
    });
  }
}

// Sets the width of the result area itself, so its size container is that many px wide.
async function setAreaWidth(page: Page, width: number): Promise<void> {
  await page.locator(RESULT_AREA).evaluate((area, px) => {
    (area as HTMLElement).style.width = `${px}px`;
  }, width);
}

// A result area half a px under each four-column width, set on the area at the window where it is at that width: a
// pair of whole-px queries (at most one px under, at least the width) would leave it to neither, so the table must
// still be drawn in two lines there.
for (const { table, path, width, area } of [
  { table: "before/after", path: "/ho-so/mh-01", width: 634, area: 567.5 },
  { table: "edited points", path: "/ho-so/mh-02", width: 729, area: 662.5 },
] as const) {
  test.describe(`window ${width} × 900, the ${table} table at a result area of ${area} px`, () => {
    test.use({ viewport: { width, height: 900 } });

    for (const language of LANGUAGES) {
      test(`the ${table} table is drawn in two lines at a result area of ${area} px, ${language}`, async ({ page, baseURL }) => {
        await runScenario(page, baseURL ?? "", path, language);
        await setAreaWidth(page, area);
        expect(areaWidthProblems(`${width} ${language}`, await resultAreaWidth(page), area)).toEqual([]);
        await expectTablesHeld(page, `${width} ${language} at ${area}`, [], [table]);
      });
    }

    if (table === "before/after") {
      test(`planted control: the before/after table given the display of a four-column table at a result area of ${area} px is caught`, async ({ page, baseURL }) => {
        await runScenario(page, baseURL ?? "", path, "vi");
        await setAreaWidth(page, area);
        expect(areaWidthProblems(`${width} vi`, await resultAreaWidth(page), area)).toEqual([]);
        const clean = await figureGaps(page, `${width} vi at ${area}`, [table]);
        expect(clean.problems, [...clean.forms, ...clean.widths].join("; ")).toEqual([]);
        await page.locator(RESULT_TABLES).first().evaluate((element) => {
          const displays: ReadonlyArray<[string, string]> = [
            ["thead", "table-header-group"], ["tbody", "table-row-group"], ["tr", "table-row"], ["th, td", "table-cell"],
          ];
          (element as HTMLElement).style.setProperty("display", "table");
          for (const [selector, display] of displays) {
            element.querySelectorAll<HTMLElement>(selector).forEach((part) => part.style.setProperty("display", display));
          }
        });
        const planted = await figureGaps(page, `${width} vi at ${area}`, [table]);
        expect(planted.problems.some((problem) => problem.includes("drawn in four columns, expected two lines")),
          [...planted.problems, ...planted.forms].join("; ")).toBe(true);
      });
    }
  });
}

for (const [name, viewport] of [
  ["desktop 1440 × 900", { width: 1440, height: 900 }],
  ["desktop 1100 × 900", { width: 1100, height: 900 }],
] as const) {
  test.describe(`${name}, the widest values the hard ranges hold`, () => {
    test.use({ viewport });

    for (const language of LANGUAGES) {
      test(`with the widest value in each field both result tables stay whole inside their card, ${language}`, async ({ page, baseURL }) => {
        const notes = await runWidest(page, baseURL ?? "", "/ho-so/mh-02", language);
        await expectTablesHeld(page, `${viewport.width} ${language}`, notes);
      });
    }

    if (viewport.width === 1440) {
      test("planted control: the result area without its size container draws the widest values past the card", async ({ page, baseURL }) => {
        const notes = await runWidest(page, baseURL ?? "", "/ho-so/mh-02", "vi");
        await expectTablesHeld(page, "1440 vi", notes);
        await page.locator(RESULT_AREA).evaluate((area) => {
          (area as HTMLElement).style.setProperty("container-type", "normal");
        });
        expect((await cellsOutsideCard(page)).length, notes.join("; ")).toBeGreaterThan(0);
      });
    }
  });
}

test.describe("phone 500 × 900, the widest values the hard ranges hold", () => {
  test.use({ viewport: { width: 500, height: 900 }, isMobile: true, hasTouch: true, deviceScaleFactor: 3 });

  for (const language of LANGUAGES) {
    test(`with the widest value in each field both result tables stay whole inside their card, ${language}`, async ({ page, baseURL }) => {
      const notes = await runWidest(page, baseURL ?? "", "/ho-so/mh-02", language);
      expect(await phoneWidthProblems(page, 500)).toEqual([]);
      await expectTablesHeld(page, `500 ${language}`, notes);
    });
  }
});

test.describe("desktop 1440 × 900, a What-if run on the long-label profile", () => {
  test.use({ viewport: { width: 1440, height: 900 } });

  for (const language of LANGUAGES) {
    test(`both result tables of the long-label profile stay whole inside their card, ${language}`, async ({ page, baseURL }) => {
      await runScenario(page, baseURL ?? "", STRESS_PATH, language);
      await expectTablesHeld(page, `1440 ${language} long-label`);
    });
  }
});
