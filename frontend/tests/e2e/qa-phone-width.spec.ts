import { expect, type Page, test } from "@playwright/test";

import { fillScenario, phoneWidthProblems, splitRanges, waitForRunOutcome } from "./support/page-checks";

// The 390 px check: on every state and loaded screen of the fixtures, in both themes and both languages, the layout
// viewport of a 390 × 844 phone is 390 px wide, the page is not wider than it, and no drawn element reaches past
// either edge (a box inside an element that scrolls sideways by design excepted). Also at 390 px: no word of a
// What-if result table is split over two lines, and the open settings panel spans the top bar between the gutters.

test.skip(process.env["CREDIT09_FIXTURE_MODE"] === "off", "runs on the fixtures only");

test.use({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 3 });

type Language = "vi" | "en";
const LANGUAGES: readonly Language[] = ["vi", "en"];

// Screen texts, written here by hand (never read from the copy module).
const TEXTS: Readonly<Record<Language, { loading: string; explanation: string; run: string; result: string; settings: string; error: string; reasons: string }>> = {
  vi: { loading: "Đang tải kết quả hồ sơ…", explanation: "Vì sao có kết quả này", run: "Chạy kịch bản", result: "Kết quả kịch bản", settings: "Cài đặt", error: "Đã xảy ra sự cố", reasons: "Lý do chính" },
  en: { loading: "Loading the profile result…", explanation: "Why this result", run: "Run scenario", result: "Scenario result", settings: "Settings", error: "Something went wrong", reasons: "Main reasons" },
};
// A value inside the grammar of each language, read as two hundred thousand.
const TYPED: Readonly<Record<Language, string>> = { vi: "200.000", en: "200,000" };
// The page gutter on a phone.
const GUTTER = 16;
// The width of the emulated phone (the viewport of this spec).
const PHONE_WIDTH = 390;

interface Visit {
  readonly name: string;
  readonly path: string;
  // "loading": read while the page is held; "pending": read while the run is held; "after-run": read after a run.
  readonly moment?: "loading" | "pending" | "after-run";
  // "explanation": a loaded profile page, read only once its explanation heading is shown.
  readonly ready?: "explanation";
}

const VISITS: readonly Visit[] = [
  { name: "ST-1", path: "/ho-so/kb-dang-tai", moment: "loading" },
  { name: "ST-2", path: "/" },
  { name: "ST-3", path: "/?kich-ban=kb-danh-sach-rong" },
  { name: "ST-4", path: "/ho-so/khong-co-minh-hoa" },
  { name: "ST-5", path: "/ho-so/kb-mat-ket-noi" },
  { name: "ST-6", path: "/ho-so/kb-chua-san-sang" },
  { name: "ST-7", path: "/ho-so/kb-tu-choi-danh-gia" },
  { name: "ST-8", path: "/ho-so/kb-cho-kich-ban", moment: "pending" },
  { name: "ST-9", path: "/ho-so/mh-01", moment: "after-run" },
  { name: "ST-10", path: "/ho-so/mh-02", moment: "after-run" },
  { name: "ST-11", path: "/ho-so/kb-khong-doi", moment: "after-run" },
  { name: "ST-12", path: "/ho-so/mh-03", moment: "after-run" },
  { name: "ST-13", path: "/ho-so/kb-tu-choi-tinh", moment: "after-run" },
  { name: "ST-14", path: "/ho-so/kb-quy-tac-loi", ready: "explanation" },
  { name: "ST-15", path: "/ho-so/kb-loi-he-thong" },
  { name: "ST-16", path: "/duong-dan-khong-co-minh-hoa" },
  { name: "ST-17", path: "/ho-so/kb-loi-hien-thi" },
  { name: "S2 mh-01", path: "/ho-so/mh-01", ready: "explanation" },
  { name: "S2 mh-02", path: "/ho-so/mh-02", ready: "explanation" },
  { name: "S2 mh-03", path: "/ho-so/mh-03", ready: "explanation" },
  { name: "stress", path: "/ho-so/mh-ho-so-minh-hoa-co-ma-rat-dai-de-kiem-tra-viec-xuong-dong-01", ready: "explanation" },
];

async function visit(page: Page, item: Visit, language: Language): Promise<void> {
  const texts = TEXTS[language];
  if (item.moment === "loading") {
    await page.goto(item.path, { waitUntil: "commit" });
    await page.getByText(texts.loading).first().waitFor({ state: "visible" });
    return;
  }
  await page.goto(item.path);
  if (item.moment === undefined) {
    // A profile page streams its loading state first: read it only once that state is replaced.
    if (item.path.startsWith("/ho-so/")) {
      await page.getByText(texts.loading).first().waitFor({ state: "hidden", timeout: 30000 });
    }
    if (item.ready === "explanation") {
      await page.getByRole("heading", { name: texts.explanation }).waitFor({ state: "visible", timeout: 30000 });
    }
    if (item.name === "ST-17") {
      // The own error boundary is drawn on the client after the loading state is gone.
      await page.getByRole("heading", { name: texts.error }).first().waitFor({ state: "visible", timeout: 30000 });
    }
    return;
  }
  await fillScenario(page, item.path, language);
  await page.getByRole("button", { name: texts.run }).click();
  if (item.moment === "pending") {
    await page.locator("[aria-busy=\"true\"]").first().waitFor({ state: "visible" });
    return;
  }
  await waitForRunOutcome(page, texts.result);
}

const widthProblems = phoneWidthProblems;

// Every drawn element whose box reaches past either edge of the 390 px phone, read element by element: the document
// width alone can miss a box wider than the screen under mobile emulation. A box inside an element that scrolls
// sideways by design (overflow-x auto or scroll) is that element's content and is not counted; the scrolling element
// itself is.
async function outsideElements(page: Page): Promise<string[]> {
  return page.evaluate((phone) => {
    const problems: string[] = [];
    for (const element of Array.from(document.querySelectorAll<HTMLElement>("body *"))) {
      const rect = element.getBoundingClientRect();
      if (rect.width === 0 || rect.height === 0) {
        continue;
      }
      let scrolled = false;
      for (let parent = element.parentElement; parent !== null; parent = parent.parentElement) {
        const overflowX = getComputedStyle(parent).overflowX;
        if (overflowX === "auto" || overflowX === "scroll") {
          scrolled = true;
          break;
        }
      }
      if (scrolled) {
        continue;
      }
      if (rect.left < -1 || rect.right > phone + 1) {
        const name = `${element.tagName.toLowerCase()}${element.className === "" ? "" : `.${String(element.className).split(" ")[0]}`}`;
        problems.push(`${name} spans ${Math.round(rect.left)} to ${Math.round(rect.right)} px`);
      }
    }
    return problems;
  }, PHONE_WIDTH);
}

// Every word of every header and value cell of the tables matched by `selector`: a word whose text runs over two
// line boxes is split inside itself.
async function splitWords(page: Page, selector: string): Promise<string[]> {
  return page.evaluate((tables) => {
    const problems: string[] = [];
    for (const cell of Array.from(document.querySelectorAll(`${tables} th, ${tables} td`))) {
      const walker = document.createTreeWalker(cell, NodeFilter.SHOW_TEXT);
      for (let node = walker.nextNode(); node !== null; node = walker.nextNode()) {
        const text = node.textContent ?? "";
        for (const match of text.matchAll(/\S+/g)) {
          const range = document.createRange();
          range.setStart(node, match.index ?? 0);
          range.setEnd(node, (match.index ?? 0) + match[0].length);
          const lines = new Set(Array.from(range.getClientRects()).filter((rect) => rect.width > 0).map((rect) => Math.round(rect.top)));
          if (lines.size > 1) {
            problems.push(`"${match[0]}" is split over ${lines.size} lines`);
          }
        }
      }
    }
    return problems;
  }, selector);
}

const STRESS: Visit = { name: "stress", path: "/ho-so/mh-ho-so-minh-hoa-co-ma-rat-dai-de-kiem-tra-viec-xuong-dong-01", ready: "explanation" };

// How many CSS pixels of the page lie beyond the 390 px phone width (0 when nothing does). Read from the document
// extent, not from `window.scrollX`: with mobile emulation a page wider than the device may widen the layout viewport
// (zoomed out to fit) instead of scrolling it, so a scroll position can stay 0 while content is wider than the screen.
async function sidewaysOverflow(page: Page): Promise<number> {
  return page.evaluate((phone) => {
    const root = document.documentElement;
    const extent = Math.max(root.scrollWidth, root.clientWidth, document.body.scrollWidth);
    return Math.max(0, extent - phone);
  }, PHONE_WIDTH);
}

// The open settings panel at phone width: its left edge at the gutter and its width the bar between the gutters.
async function panelProblems(page: Page): Promise<string[]> {
  return page.evaluate((gutter) => {
    const button = document.querySelector("button[aria-controls][aria-expanded=\"true\"]");
    const panel = button === null ? null : document.getElementById(button.getAttribute("aria-controls") ?? "");
    if (panel === null) {
      return ["the open settings panel is not found"];
    }
    const rect = panel.getBoundingClientRect();
    const width = document.documentElement.clientWidth - 2 * gutter;
    const problems: string[] = [];
    if (Math.abs(rect.left - gutter) > 1) {
      problems.push(`the panel starts at ${Math.round(rect.left)} px, not at the gutter`);
    }
    if (Math.abs(rect.width - width) > 1) {
      problems.push(`the panel is ${Math.round(rect.width)} px wide, not ${width}`);
    }
    return problems;
  }, GUTTER);
}

for (const language of LANGUAGES) {
  for (const theme of ["light", "dark"] as const) {
    test(`every state at 390 × 844 in the ${theme} theme, ${language}, keeps the page inside a 390 px layout viewport`, async ({ page, baseURL }) => {
      test.setTimeout(180000);
      await page.context().addCookies([{ name: "credit09-lang", value: language, url: baseURL ?? "" }]);
      await page.emulateMedia({ colorScheme: theme });
      const problems: string[] = [];
      for (const item of VISITS) {
        await visit(page, item, language);
        problems.push(...(await widthProblems(page)).map((problem) => `${item.name}: ${problem}`));
        problems.push(...(await outsideElements(page)).map((problem) => `${item.name}: ${problem}`));
      }
      expect(problems).toEqual([]);
    });
  }

  test(`no word of a What-if result table is split at 390 × 844, ${language}`, async ({ page, baseURL }) => {
    test.setTimeout(120000);
    await page.context().addCookies([{ name: "credit09-lang", value: language, url: baseURL ?? "" }]);
    const problems: string[] = [];
    for (const item of VISITS.filter((entry) => entry.moment === "after-run")) {
      await visit(page, item, language);
      problems.push(...(await widthProblems(page)).map((problem) => `${item.name}: ${problem}`));
      problems.push(...(await splitWords(page, "table")).map((problem) => `${item.name}: ${problem}`));
    }
    expect(problems).toEqual([]);
  });

  test(`the stress profile never scrolls the page sideways at 390 × 844, ${language}`, async ({ page, baseURL }) => {
    await page.context().addCookies([{ name: "credit09-lang", value: language, url: baseURL ?? "" }]);
    await visit(page, STRESS, language);
    expect(await widthProblems(page)).toEqual([]);
    expect(await sidewaysOverflow(page)).toBe(0);
  });

  test(`the open settings panel spans the top bar between the gutters at 390 × 844, ${language}`, async ({ page, baseURL }) => {
    await page.context().addCookies([{ name: "credit09-lang", value: language, url: baseURL ?? "" }]);
    await visit(page, { name: "S2 mh-01", path: "/ho-so/mh-01", ready: "explanation" }, language);
    await page.getByRole("button", { name: TEXTS[language].settings }).click();
    expect(await widthProblems(page)).toEqual([]);
    expect(await panelProblems(page)).toEqual([]);
  });

  test(`each reason label of the stress profile takes the row beside its marker at 390 × 844, ${language}`, async ({ page, baseURL }) => {
    await page.context().addCookies([{ name: "credit09-lang", value: language, url: baseURL ?? "" }]);
    await visit(page, STRESS, language);
    expect(await widthProblems(page)).toEqual([]);
    expect(await reasonLabelProblems(page, TEXTS[language].reasons)).toEqual([]);
  });

  test(`a range inside a warning sentence stays on one line at 390 × 844, ${language}`, async ({ page, baseURL }) => {
    await page.context().addCookies([{ name: "credit09-lang", value: language, url: baseURL ?? "" }]);
    await visit(page, { name: "ST-10", path: "/ho-so/mh-02", moment: "after-run" }, language);
    expect(await widthProblems(page)).toEqual([]);
    // The What-if form, where the warning sentence stands under its field (the first form of the page is the top-bar
    // search).
    const ranges = await splitRanges(page, "form:has(#kich-ban-truong-0)");
    expect(ranges.found).toBeGreaterThan(0);
    expect(ranges.problems).toEqual([]);
  });
}

// The rows of the reason list named `listName` whose label column is narrower than the row beside its marker column
// (the row width less the first grid track, the marker column, and one column gap, within 1 px; the marker itself is
// narrower than its column).
async function reasonLabelProblems(page: Page, listName: string): Promise<string[]> {
  return page.getByRole("list", { name: listName }).evaluate((list) => {
    const problems: string[] = [];
    Array.from(list.children).forEach((row, index) => {
      const [marker, text] = Array.from(row.children);
      if (marker === undefined || text === undefined) {
        problems.push(`row ${index + 1}: no label column`);
        return;
      }
      const style = getComputedStyle(row);
      const gap = Number.parseFloat(style.columnGap) || 0;
      const markerColumn = Number.parseFloat(style.gridTemplateColumns.split(" ")[0] ?? "") || 0;
      const room = row.getBoundingClientRect().width - markerColumn - gap;
      const width = text.getBoundingClientRect().width;
      if (width < room - 1) {
        problems.push(`row ${index + 1}: the label column is ${Math.round(width)} px of ${Math.round(room)} px`);
      }
    });
    return problems;
  });
}

test("planted control: a reason label squeezed beside its points is caught", async ({ page }) => {
  await visit(page, STRESS, "vi");
  await page.getByRole("list", { name: TEXTS.vi.reasons }).evaluate((list) => {
    const text = list.children[0]?.children[1];
    if (text instanceof HTMLElement) {
      text.style.maxWidth = "50%";
    }
  });
  expect((await reasonLabelProblems(page, TEXTS.vi.reasons)).length).toBeGreaterThan(0);
});

test("planted control: a range inside a sentence that breaks between its ends is caught", async ({ page }) => {
  await page.goto("/");
  await page.evaluate(() => {
    const sentence = document.createElement("p");
    sentence.className = "planted-range";
    sentence.style.width = "10ch";
    sentence.style.fontFamily = "monospace";
    sentence.textContent = "Thu nhập minh hoạ nằm ngoài khoảng thường gặp (25.000 – 1.500.000,5).";
    document.querySelector("main")?.append(sentence);
  });
  const ranges = await splitRanges(page, "p.planted-range");
  expect(ranges.found).toBe(1);
  expect(ranges.problems.length).toBeGreaterThan(0);
});

test("planted control: an alert outside main does not end the run-outcome wait, the result heading does", async ({ page }) => {
  await visit(page, { name: "S2 mh-01", path: "/ho-so/mh-01", ready: "explanation" }, "vi");
  await page.evaluate(() => {
    const planted = document.createElement("p");
    planted.setAttribute("role", "alert");
    planted.textContent = "Planted alert";
    document.body.prepend(planted);
  });
  await expect(page.getByRole("alert").filter({ hasText: "Planted alert" })).toBeVisible();
  const endedEarly = await waitForRunOutcome(page, TEXTS.vi.result, 1000).then(() => true, () => false);
  expect(endedEarly).toBe(false);
  await page.locator("#kich-ban-truong-0").fill(TYPED.vi);
  await page.getByRole("button", { name: TEXTS.vi.run }).click();
  await waitForRunOutcome(page, TEXTS.vi.result);
  await expect(page.locator("main").getByRole("heading", { name: TEXTS.vi.result })).toBeVisible();
});

test("planted control: a page made wider than the phone viewport is caught", async ({ page }) => {
  await page.goto("/");
  expect(await widthProblems(page)).toEqual([]);
  await page.evaluate(() => {
    const wide = document.createElement("div");
    wide.style.width = "600px";
    wide.style.height = "1px";
    document.body.appendChild(wide);
  });
  expect((await widthProblems(page)).length).toBeGreaterThan(0);
});

for (const language of LANGUAGES) {
  test(`the edited-points table of a run stays inside its panel at 390 × 844, ${language}`, async ({ page, baseURL }) => {
    await page.context().addCookies([{ name: "credit09-lang", value: language, url: baseURL ?? "" }]);
    for (const item of VISITS.filter((entry) => entry.name === "ST-9" || entry.name === "ST-10")) {
      await visit(page, item, language);
      expect(await widthProblems(page), item.name).toEqual([]);
      const table = page.locator("form table").last();
      const panel = page.locator("section.panel").last();
      const tableBox = await table.boundingBox();
      const panelBox = await panel.boundingBox();
      expect(tableBox, item.name).not.toBeNull();
      expect(panelBox, item.name).not.toBeNull();
      expect((tableBox?.x ?? 0) + (tableBox?.width ?? 0), item.name).toBeLessThanOrEqual((panelBox?.x ?? 0) + (panelBox?.width ?? 0) + 1);
      expect(await outsideElements(page), item.name).toEqual([]);
    }
  });
}

test("planted control: an edited-points table wider than the phone is caught element by element", async ({ page }) => {
  await visit(page, { name: "ST-10", path: "/ho-so/mh-02", moment: "after-run" }, "vi");
  expect(await outsideElements(page)).toEqual([]);
  await page.locator("form table").last().evaluate((table) => {
    (table as HTMLElement).style.display = "table";
    (table as HTMLElement).style.width = "600px";
  });
  expect((await outsideElements(page)).length).toBeGreaterThan(0);
});

test("planted control: a stress page made wider than the phone is caught", async ({ page }) => {
  await visit(page, STRESS, "vi");
  await page.evaluate(() => {
    const wide = document.createElement("div");
    wide.style.width = "600px";
    wide.style.height = "1px";
    document.querySelector("main")?.appendChild(wide);
  });
  expect((await widthProblems(page)).length).toBeGreaterThan(0);
  expect(await sidewaysOverflow(page)).toBeGreaterThan(0);
});

test("planted control: a word split inside a narrow table cell is caught", async ({ page }) => {
  await page.goto("/");
  await page.evaluate(() => {
    const table = document.createElement("table");
    table.className = "planted-split";
    const cell = document.createElement("td");
    cell.style.width = "40px";
    cell.style.maxWidth = "40px";
    cell.style.overflowWrap = "anywhere";
    cell.textContent = "Scenario";
    table.appendChild(document.createElement("tr")).appendChild(cell);
    document.body.appendChild(table);
  });
  expect((await splitWords(page, "table.planted-split")).length).toBeGreaterThan(0);
});

test("planted control: a settings panel narrower than the bar is caught", async ({ page }) => {
  await visit(page, { name: "S2 mh-01", path: "/ho-so/mh-01", ready: "explanation" }, "vi");
  await page.getByRole("button", { name: TEXTS.vi.settings }).click();
  await page.evaluate(() => {
    const button = document.querySelector("button[aria-controls][aria-expanded=\"true\"]");
    const panel = button === null ? null : document.getElementById(button.getAttribute("aria-controls") ?? "");
    if (panel !== null) {
      panel.style.left = "auto";
      panel.style.width = "260px";
    }
  });
  expect((await panelProblems(page)).length).toBeGreaterThan(0);
});
