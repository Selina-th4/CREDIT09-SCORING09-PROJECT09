import { expect, type Page, test } from "@playwright/test";

import { phoneWidthProblems } from "./support/page-checks";

// No layout shift between the loading state and the loaded profile page, measured on the whole page at desktop,
// tablet and phone width, in both languages. With the page at its top, the page head, the ledger, the main grid and
// each of its panels keep their left edge, top edge and width within 1 px (a panel card is as high as its content, so
// its height is not compared), unless the box lies outside the first screen in both states (the footer; the second
// panel where the panels stand one under the other); the footer, when inside, keeps its top within 1 px; the
// layout shifts recorded from the first paint to the loaded page sum to at most 0.01; and the footer starts below the
// first screen in both states.

test.skip(process.env["CREDIT09_FIXTURE_MODE"] === "off", "runs on the fixtures only");

type Language = "vi" | "en";
const LANGUAGES: readonly Language[] = ["vi", "en"];

// The fixture profile whose answer is held, so its loading state can be read.
const SLOW_PATH = "/ho-so/kb-dang-tai";
const TOLERANCE = 1;
// The largest sum of layout shifts accepted from the first paint to the loaded page: room for text that reflows when a
// local font file finishes loading (the fonts are swapped in), far below a moved block.
const LAYOUT_SHIFT_LIMIT = 0.01;

// Screen texts, written here by hand (never read from the copy module).
const TEXTS: Readonly<Record<Language, { loading: string; explanation: string; scoreLabel: string }>> = {
  vi: { loading: "Đang tải kết quả hồ sơ…", explanation: "Vì sao có kết quả này", scoreLabel: "Điểm tín dụng mô phỏng" },
  en: { loading: "Loading the profile result…", explanation: "Why this result", scoreLabel: "Simulated credit score" },
};

const WIDTHS = [
  { name: "desktop 1440 × 900", use: { viewport: { width: 1440, height: 900 } } },
  { name: "tablet 1024 × 768", use: { viewport: { width: 1024, height: 768 } } },
  { name: "phone 390 × 844", use: { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 3 } },
] as const;

export interface Box {
  readonly name: string;
  readonly left: number;
  readonly top: number;
  readonly width: number;
}

// The boxes compared, in page coordinates, with the page at its top: the page head, the ledger (its frame while
// loading, the ledger section once loaded), the main grid, each of its panels and the footer.
async function boxes(page: Page, ledgerSelector: string): Promise<{ screen: number; boxes: Box[] }> {
  return page.evaluate((ledger) => {
    window.scrollTo(0, 0);
    const screen = window.innerHeight;
    const read = (name: string, element: Element | null) => {
      if (element === null) {
        return { name, left: -1, top: -1, width: -1 };
      }
      const rect = element.getBoundingClientRect();
      return { name, left: rect.left, top: rect.top, width: rect.width };
    };
    const grid = document.querySelector(".main-grid");
    const panels = grid === null ? [] : Array.from(grid.children).map((panel, index) => read(`panel ${index + 1}`, panel));
    return {
      screen,
      boxes: [
        read("page head", document.querySelector(".page-head")),
        read("ledger", document.querySelector(ledger)),
        read("main grid", grid),
        ...panels,
        read("footer", document.querySelector("footer")),
      ],
    };
  }, ledgerSelector);
}

// Every difference between the two states beyond the tolerance. A box that lies outside the first screen in both
// states (the footer, or the second panel where the panels stand one under the other) may start anywhere there.
export function shifts(before: readonly Box[], after: readonly Box[], screen: number): string[] {
  const problems: string[] = [];
  const names = new Set([...before.map((box) => box.name), ...after.map((box) => box.name)]);
  for (const name of names) {
    const loading = before.find((box) => box.name === name);
    const loaded = after.find((box) => box.name === name);
    if (loading === undefined || loaded === undefined || loading.width < 0 || loaded.width < 0) {
      problems.push(`${name}: missing in one of the two states`);
      continue;
    }
    if (loading.top >= screen && loaded.top >= screen) {
      continue;
    }
    if (name === "footer") {
      if (Math.abs(loading.top - loaded.top) > TOLERANCE) {
        problems.push(`footer: inside the first screen and its top moves by ${Math.round(Math.abs(loading.top - loaded.top))} px`);
      }
      continue;
    }
    for (const side of ["left", "top", "width"] as const) {
      if (Math.abs(loading[side] - loaded[side]) > TOLERANCE) {
        problems.push(`${name}: ${side} moves by ${Math.round(Math.abs(loading[side] - loaded[side]))} px`);
      }
    }
  }
  return problems;
}

// Records every layout shift of the page that follows no input, from its first paint on.
async function recordLayoutShifts(page: Page): Promise<void> {
  await page.addInitScript(() => {
    const store: number[] = [];
    (window as unknown as { credit09LayoutShifts: number[] }).credit09LayoutShifts = store;
    new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        const shift = entry as PerformanceEntry & { value: number; hadRecentInput: boolean };
        if (!shift.hadRecentInput) {
          store.push(shift.value);
        }
      }
    }).observe({ type: "layout-shift", buffered: true });
  });
}

// The sum of the recorded layout shifts, read after two frames so that pending entries are delivered.
async function layoutShiftSum(page: Page): Promise<number> {
  return page.evaluate(async () => {
    await new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    const store = (window as unknown as { credit09LayoutShifts?: number[] }).credit09LayoutShifts ?? [];
    let sum = 0;
    for (const value of store) {
      sum += value;
    }
    return sum;
  });
}

for (const width of WIDTHS) {
  test.describe(width.name, () => {
    test.use(width.use);

    for (const language of LANGUAGES) {
      test(`the whole page keeps its boxes from the loading state to the loaded profile page, ${language}`, async ({ page, baseURL }) => {
        const texts = TEXTS[language];
        await page.context().addCookies([{ name: "credit09-lang", value: language, url: baseURL ?? "" }]);
        await recordLayoutShifts(page);
        await page.goto(SLOW_PATH, { waitUntil: "commit" });
        await page.getByText(texts.loading).first().waitFor({ state: "visible" });
        const loading = await boxes(page, ".ledger-grid");
        await page.getByRole("heading", { name: texts.explanation }).waitFor({ state: "visible", timeout: 30000 });
        const loaded = await boxes(page, `section[aria-label="${texts.scoreLabel}"]`);
        if (width.name.startsWith("phone")) {
          expect(await phoneWidthProblems(page)).toEqual([]);
        }
        expect(shifts(loading.boxes, loaded.boxes, loaded.screen)).toEqual([]);
        expect(await layoutShiftSum(page)).toBeLessThanOrEqual(LAYOUT_SHIFT_LIMIT);
        // The main grid is at least one screen high in both states, so the footer starts below the first screen.
        const footerLoading = loading.boxes.find((box) => box.name === "footer")?.top ?? -1;
        const footerLoaded = loaded.boxes.find((box) => box.name === "footer")?.top ?? -1;
        const footerTops = `${width.name} ${language}: footer top ${footerLoading.toFixed(1)} px loading, `
          + `${footerLoaded.toFixed(1)} px loaded; screen ${loaded.screen} px`;
        expect(footerLoading >= loading.screen && footerLoaded >= loaded.screen, footerTops).toBe(true);
      });
    }
  });
}

test.describe("desktop 1440 × 900, planted control on the real page", () => {
  test.use({ viewport: { width: 1440, height: 900 } });

  test("planted control: a real box moved between the two reads is caught", async ({ page, baseURL }) => {
    await page.context().addCookies([{ name: "credit09-lang", value: "vi", url: baseURL ?? "" }]);
    await page.goto(SLOW_PATH, { waitUntil: "commit" });
    await page.getByText(TEXTS.vi.loading).first().waitFor({ state: "visible" });
    const loading = await boxes(page, ".ledger-grid");
    await page.getByRole("heading", { name: TEXTS.vi.explanation }).waitFor({ state: "visible", timeout: 30000 });
    const ledger = `section[aria-label="${TEXTS.vi.scoreLabel}"]`;
    const loaded = await boxes(page, ledger);
    expect(shifts(loading.boxes, loaded.boxes, loaded.screen)).toEqual([]);
    await page.locator(ledger).evaluate((element) => {
      (element as HTMLElement).style.position = "relative";
      (element as HTMLElement).style.left = "40px";
    });
    const moved = await boxes(page, ledger);
    expect(shifts(loading.boxes, moved.boxes, moved.screen)).toContain("ledger: left moves by 40 px");
  });
});

test("planted control: a box moved by 2 px, a narrower panel, a footer inside the first screen in one state only and a missing panel are caught", () => {
  const screen = 900;
  const before: Box[] = [
    { name: "ledger", left: 28, top: 120, width: 1264 },
    { name: "panel 1", left: 28, top: 330, width: 700 },
    { name: "footer", left: 28, top: 1400, width: 1264 },
  ];
  expect(shifts(before, before, screen)).toEqual([]);
  // Within the tolerance nothing is caught.
  expect(shifts(before, before.map((box) => (box.name === "ledger" ? { ...box, top: 121 } : box)), screen)).toEqual([]);
  expect(shifts(before, before.map((box) => (box.name === "ledger" ? { ...box, top: 122 } : box)), screen))
    .toEqual(["ledger: top moves by 2 px"]);
  expect(shifts(before, before.map((box) => (box.name === "panel 1" ? { ...box, width: 680 } : box)), screen))
    .toEqual(["panel 1: width moves by 20 px"]);
  const footerInside = before.map((box) => (box.name === "footer" ? { ...box, top: 700 } : box));
  expect(shifts(footerInside, before, screen)).toEqual(["footer: inside the first screen and its top moves by 700 px"]);
  expect(shifts(before, before.filter((box) => box.name !== "panel 1"), screen)).toEqual(["panel 1: missing in one of the two states"]);
  // A second panel below the first screen in both states may start anywhere there; one that stands inside the first
  // screen in one state only is caught.
  const below: Box = { name: "panel 2", left: 28, top: 1000, width: 700 };
  expect(shifts([...before, below], [...before, { ...below, top: 1300 }], screen)).toEqual([]);
  expect(shifts([...before, { ...below, top: 800 }], [...before, { ...below, top: 1300 }], screen))
    .toEqual(["panel 2: top moves by 500 px"]);
});

test("planted control: a block pushed into the loaded page is recorded as a layout shift", async ({ page }) => {
  await recordLayoutShifts(page);
  await page.goto("/ho-so/mh-01");
  await page.getByRole("heading", { name: TEXTS.vi.explanation }).waitFor({ state: "visible", timeout: 30000 });
  const settled = await layoutShiftSum(page);
  await page.evaluate(() => {
    const block = document.createElement("div");
    block.style.height = "200px";
    document.querySelector("main")?.prepend(block);
  });
  expect(await layoutShiftSum(page)).toBeGreaterThan(settled + LAYOUT_SHIFT_LIMIT);
});
