import { expect, type Page } from "@playwright/test";

import { pageOf, typedFor } from "./typed-scenarios";

// Checks shared by the end-to-end specs. This module holds no test, so a spec that imports it registers nothing twice.

// Types into the What-if inputs of a profile page the entries set for that page in typed-scenarios.ts (the default set
// for a page with none of its own), each in the grammar of the page language.
export async function fillScenario(page: Page, path: string, language: "vi" | "en"): Promise<void> {
  for (const entry of typedFor(pageOf(path))) {
    await page.locator(`#kich-ban-truong-${entry.input}`).fill(entry[language]);
  }
}

// Goes to a page and waits until its streamed loading state (a busy main holding the loaded page's heading) is
// replaced, so whatever is read next belongs to the final page.
export async function gotoLoaded(page: Page, path: string): Promise<void> {
  await page.goto(path);
  await expect(page.locator("main[aria-busy=\"true\"]")).toHaveCount(0, { timeout: 30000 });
}

// Goes to a page that ends on the own error boundary (a client component, drawn after the loading state is replaced)
// and waits for its heading, so the page read next is the error page itself.
export async function gotoErrorPage(page: Page, path: string, heading: string): Promise<void> {
  await gotoLoaded(page, path);
  await page.getByRole("heading", { name: heading }).first().waitFor({ state: "visible", timeout: 30000 });
}

// Waits until a What-if run shows an outcome drawn by the product inside main: the result heading named
// `resultHeading`, or an alert (a refusal notice); with `resultHeading` null, the alert only. An alert outside main,
// such as a route announcer the framework adds to every page, never ends the wait.
export async function waitForRunOutcome(page: Page, resultHeading: string | null, timeout?: number): Promise<void> {
  const main = page.locator("main");
  const alert = main.getByRole("alert");
  const outcome = resultHeading === null ? alert : main.getByRole("heading", { name: resultHeading }).or(alert);
  await outcome.first().waitFor({ state: "visible", ...(timeout === undefined ? {} : { timeout }) });
}

// Every range "(a – b)" inside a sentence of the element matched by `selector` (the dash between spaces of any kind,
// and the dash may be followed by one joining character): `found` counts them, `problems` names those whose text runs
// over more than one line box.
export async function splitRanges(page: Page, selector: string): Promise<{ found: number; problems: string[] }> {
  return page.locator(selector).first().evaluate((root) => {
    const pattern = /\([^()]*\d\s–[^\s\d()]?\s\d[^()]*\)/g;
    let found = 0;
    const problems: string[] = [];
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    for (let node = walker.nextNode(); node !== null; node = walker.nextNode()) {
      const text = node.textContent ?? "";
      for (const match of text.matchAll(pattern)) {
        found += 1;
        const range = document.createRange();
        range.setStart(node, match.index ?? 0);
        range.setEnd(node, (match.index ?? 0) + match[0].length);
        const lines = new Set(Array.from(range.getClientRects()).filter((rect) => rect.width > 0).map((rect) => Math.round(rect.top)));
        if (lines.size > 1) {
          problems.push(`"${match[0]}" runs over ${lines.size} lines`);
        }
      }
    }
    return { found, problems };
  });
}

// The panels of the main grid that are taller than their own content, padding and border by more than 1 px.
export async function stretchedPanels(page: Page): Promise<string[]> {
  return page.locator(".main-grid > *").evaluateAll((panels) => panels.flatMap((panel, index) => {
    const children = Array.from(panel.children);
    if (children.length === 0) {
      return [];
    }
    let top = Number.POSITIVE_INFINITY;
    let bottom = Number.NEGATIVE_INFINITY;
    for (const child of children) {
      const rect = child.getBoundingClientRect();
      const style = getComputedStyle(child);
      top = Math.min(top, rect.top - (Number.parseFloat(style.marginTop) || 0));
      bottom = Math.max(bottom, rect.bottom + (Number.parseFloat(style.marginBottom) || 0));
    }
    const frame = getComputedStyle(panel);
    const edges = ["paddingTop", "paddingBottom", "borderTopWidth", "borderBottomWidth"] as const;
    const natural = bottom - top + edges.reduce((sum, edge) => sum + (Number.parseFloat(frame[edge]) || 0), 0);
    const height = panel.getBoundingClientRect().height;
    return height - natural > 1 ? [`panel ${index + 1}: ${Math.round(height)} px high for ${Math.round(natural)} px of content`] : [];
  }));
}

// Every cell of a table inside a panel card of the main grid whose box passes the card's content box (inside its
// border and padding) on the left or the right by more than 0.5 px.
export async function cellsOutsideCard(page: Page): Promise<string[]> {
  return page.locator(".main-grid > *").evaluateAll((cards) => cards.flatMap((card, cardIndex) => {
    const frame = getComputedStyle(card);
    const box = card.getBoundingClientRect();
    const left = box.left + (Number.parseFloat(frame.borderLeftWidth) || 0) + (Number.parseFloat(frame.paddingLeft) || 0);
    const right = box.right - (Number.parseFloat(frame.borderRightWidth) || 0) - (Number.parseFloat(frame.paddingRight) || 0);
    const problems: string[] = [];
    Array.from(card.querySelectorAll("table")).forEach((table, tableIndex) => {
      Array.from(table.querySelectorAll("th, td")).forEach((cell, cellIndex) => {
        const rect = cell.getBoundingClientRect();
        if (rect.width === 0) {
          return;
        }
        if (rect.left < left - 0.5 || rect.right > right + 0.5) {
          problems.push(`card ${cardIndex + 1} table ${tableIndex + 1} cell ${cellIndex + 1}: ${Math.round(rect.left - left)} px left, ${Math.round(rect.right - right)} px right of the content box`);
        }
      });
    });
    return problems;
  }));
}

// Every value cell of a table inside a panel card of the main grid whose text (measured as drawn, not as the cell box)
// runs past its own cell or past the card's content box by more than 0.5 px, sideways.
export async function figuresOutsideCells(page: Page): Promise<string[]> {
  return page.locator(".main-grid > *").evaluateAll((cards) => cards.flatMap((card, cardIndex) => {
    const frame = getComputedStyle(card);
    const box = card.getBoundingClientRect();
    const left = box.left + (Number.parseFloat(frame.borderLeftWidth) || 0) + (Number.parseFloat(frame.paddingLeft) || 0);
    const right = box.right - (Number.parseFloat(frame.borderRightWidth) || 0) - (Number.parseFloat(frame.paddingRight) || 0);
    const problems: string[] = [];
    Array.from(card.querySelectorAll("table")).forEach((table, tableIndex) => {
      Array.from(table.querySelectorAll("td")).forEach((cell, cellIndex) => {
        const range = document.createRange();
        range.selectNodeContents(cell);
        const text = range.getBoundingClientRect();
        if (text.width === 0) {
          return;
        }
        const own = cell.getBoundingClientRect();
        const where = `card ${cardIndex + 1} table ${tableIndex + 1} cell ${cellIndex + 1} "${(cell.textContent ?? "").trim()}"`;
        if (text.left < own.left - 0.5 || text.right > own.right + 0.5) {
          problems.push(`${where}: its text runs past its cell`);
        }
        if (text.left < left - 0.5 || text.right > right + 0.5) {
          problems.push(`${where}: its text runs past the content box of its card`);
        }
      });
    });
    return problems;
  }));
}

// The attribute a test sets on a figure element it writes a planted figure into, so the figure stays checked even when
// a control takes its no-wrap rule away.
export const PLANTED_FIGURE = "data-planted-figure";

// Every figure of a table value cell inside a panel card of the main grid whose drawn text runs over more than one line
// box. A figure is the outermost element of its cell that does not wrap, or an element marked as a planted figure.
export async function splitTableFigures(page: Page): Promise<string[]> {
  return page.locator(".main-grid > *").evaluateAll((cards, marker) => cards.flatMap((card, cardIndex) => {
    const problems: string[] = [];
    Array.from(card.querySelectorAll("table td")).forEach((cell, cellIndex) => {
      const figures = [cell, ...Array.from(cell.querySelectorAll("*"))].filter((element) => {
        if (element.hasAttribute(marker)) {
          return true;
        }
        const parent = element.parentElement;
        return getComputedStyle(element).whiteSpace === "nowrap" && (element.textContent ?? "").trim() !== ""
          && (element === cell || parent === null || getComputedStyle(parent).whiteSpace !== "nowrap");
      });
      for (const figure of figures) {
        const range = document.createRange();
        range.selectNodeContents(figure);
        const lines = new Set(Array.from(range.getClientRects()).filter((rect) => rect.width > 0).map((rect) => Math.round(rect.top)));
        if (lines.size > 1) {
          problems.push(`card ${cardIndex + 1} cell ${cellIndex + 1}: "${(figure.textContent ?? "").trim()}" runs over ${lines.size} lines`);
        }
      }
    });
    return problems;
  }), PLANTED_FIGURE);
}

// The width of the emulated phone of every 390 px test.
export const PHONE_WIDTH = 390;

// On an emulated phone: the layout viewport is `width` px wide (the 390 px phone unless another width is named) and
// the page is not wider than it.
export async function phoneWidthProblems(page: Page, width: number = PHONE_WIDTH): Promise<string[]> {
  const found = await page.evaluate(() => ({
    layout: document.documentElement.clientWidth,
    page: document.documentElement.scrollWidth,
  }));
  const problems: string[] = [];
  if (found.layout !== width) {
    problems.push(`the layout viewport is ${found.layout} px, not ${width}`);
  }
  if (found.page > found.layout) {
    problems.push(`the page is ${found.page} px wide, wider than the viewport`);
  }
  return problems;
}

// The grade name of the ledger in either language: the element after the grade chip.
export const GRADE_NAME = "main section [data-api-path=\"result.grade_info.code\"] + span";

// The line boxes of the grade name and the number of words on its last line, each word placed by the top of its own
// text box.
export async function gradeNameShape(page: Page): Promise<{ lines: number; lastLineWords: number }> {
  return page.locator(GRADE_NAME).first().evaluate((element) => {
    const tops: number[] = [];
    const walker = document.createTreeWalker(element, NodeFilter.SHOW_TEXT);
    for (let node = walker.nextNode(); node !== null; node = walker.nextNode()) {
      const text = node.textContent ?? "";
      for (const match of text.matchAll(/\S+/g)) {
        const range = document.createRange();
        range.setStart(node, match.index ?? 0);
        range.setEnd(node, (match.index ?? 0) + match[0].length);
        const rect = Array.from(range.getClientRects()).find((box) => box.width > 0);
        if (rect !== undefined) {
          tops.push(Math.round(rect.top));
        }
      }
    }
    const lines = Array.from(new Set(tops));
    const last = lines.length === 0 ? Number.NaN : Math.max(...lines);
    return { lines: lines.length, lastLineWords: tops.filter((top) => top === last).length };
  });
}

// A grade name on more than three lines, or whose last line holds one word alone, when it has more than one line; a
// name of one line passes.
export function gradeNameProblems(shape: { lines: number; lastLineWords: number }): string[] {
  const problems: string[] = [];
  if (shape.lines > 3) {
    problems.push(`the grade name takes ${shape.lines} lines`);
  }
  if (shape.lines > 1 && shape.lastLineWords < 2) {
    problems.push("the last line of the grade name holds one word alone");
  }
  return problems;
}
