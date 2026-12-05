import { join } from "node:path";

import { type APIRequestContext, type BrowserContext, expect, type Page, test } from "@playwright/test";

import { fillScenario, waitForRunOutcome } from "./support/page-checks";

// The screenshots of the QA pass, written only under the folder named by CREDIT09_QA_SHOT_DIR. On the fixtures, in
// Vietnamese and in English: every state and loaded screen at desktop width and at 390 × 844 in both themes, one
// tablet image per screen, the open settings menu, and one pair of themes set from the menu. On the synthetic service
// (fixture mode off): the profile page of each served profile at desktop width and at 390 × 844, light theme,
// Vietnamese. The spec records; it judges no pixel, but each 390 × 844 image is taken only after the layout viewport
// is checked to be 390 px wide. Vietnamese image names carry no language suffix; English ones end in "-en".

const SHOT_DIR = process.env["CREDIT09_QA_SHOT_DIR"] ?? "";
const SERVICE_MODE = process.env["CREDIT09_FIXTURE_MODE"] === "off";
const COOKIE = "credit09-lang";

test.skip(SHOT_DIR === "", "writes screenshots only when the screenshot folder setting is set");

type Language = "vi" | "en";

// Screen texts, written here by hand (never read from the copy module).
const TEXTS: Readonly<Record<Language, { loading: string; explanation: string; error: string; run: string; result: string; settings: string; light: string; dark: string }>> = {
  vi: {
    loading: "Đang tải kết quả hồ sơ…",
    explanation: "Vì sao có kết quả này",
    error: "Đã xảy ra sự cố",
    run: "Chạy kịch bản",
    result: "Kết quả kịch bản",
    settings: "Cài đặt",
    light: "Sáng",
    dark: "Tối",
  },
  en: {
    loading: "Loading the profile result…",
    explanation: "Why this result",
    error: "Something went wrong",
    run: "Run scenario",
    result: "Scenario result",
    settings: "Settings",
    light: "Light",
    dark: "Dark",
  },
};
const LANGUAGES: readonly Language[] = ["vi", "en"];

type Width = "desktop" | "390" | "tablet";

const DESKTOP = { viewport: { width: 1440, height: 900 } };
const PHONE = { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 3 };
const TABLET = { viewport: { width: 1024, height: 1366 } };

interface Visit {
  readonly name: string;
  readonly path: string;
  // "loading": shot while the page is held; "pending": shot while the run is held; "after-run": shot after a run.
  readonly moment?: "loading" | "pending" | "after-run";
  // "explanation": a loaded profile page, shot only once its explanation heading is shown; "error": the own error
  // boundary, shot only once its heading is shown.
  readonly ready?: "explanation" | "error";
}

const STATES: readonly Visit[] = [
  { name: "st-01", path: "/ho-so/kb-dang-tai", moment: "loading" },
  { name: "st-02", path: "/" },
  { name: "st-03", path: "/?kich-ban=kb-danh-sach-rong" },
  { name: "st-04", path: "/ho-so/khong-co-minh-hoa" },
  { name: "st-05", path: "/ho-so/kb-mat-ket-noi" },
  { name: "st-06", path: "/ho-so/kb-chua-san-sang" },
  { name: "st-07", path: "/ho-so/kb-tu-choi-danh-gia" },
  { name: "st-08", path: "/ho-so/kb-cho-kich-ban", moment: "pending" },
  { name: "st-09", path: "/ho-so/mh-01", moment: "after-run" },
  { name: "st-10", path: "/ho-so/mh-02", moment: "after-run" },
  { name: "st-11", path: "/ho-so/kb-khong-doi", moment: "after-run" },
  { name: "st-12", path: "/ho-so/mh-03", moment: "after-run" },
  { name: "st-13", path: "/ho-so/kb-tu-choi-tinh", moment: "after-run" },
  { name: "st-14", path: "/ho-so/kb-quy-tac-loi", ready: "explanation" },
  { name: "st-15", path: "/ho-so/kb-loi-he-thong" },
  { name: "st-16", path: "/duong-dan-khong-co-minh-hoa" },
  { name: "st-17", path: "/ho-so/kb-loi-hien-thi", ready: "error" },
];

const LOADED: readonly Visit[] = [
  { name: "s2-mh-01", path: "/ho-so/mh-01", ready: "explanation" },
  { name: "s2-mh-02", path: "/ho-so/mh-02", ready: "explanation" },
  { name: "s2-mh-03", path: "/ho-so/mh-03", ready: "explanation" },
  { name: "stress", path: "/ho-so/mh-ho-so-minh-hoa-co-ma-rat-dai-de-kiem-tra-viec-xuong-dong-01", ready: "explanation" },
];

function suffix(language: Language): string {
  return language === "vi" ? "" : "-en";
}

async function setLanguage(context: BrowserContext, baseURL: string, language: Language): Promise<void> {
  await context.addCookies([{ name: COOKIE, value: language, url: baseURL }]);
}

async function visit(page: Page, item: Visit, language: Language): Promise<void> {
  const texts = TEXTS[language];
  if (item.moment === "loading") {
    await page.goto(item.path, { waitUntil: "commit" });
    await page.getByText(texts.loading).first().waitFor({ state: "visible" });
    return;
  }
  await page.goto(item.path);
  if (item.moment === undefined) {
    // A profile page streams its loading state first: wait until it is replaced, and for a loaded page until its
    // explanation heading is shown, so the image never shows the loading state.
    if (item.path.startsWith("/ho-so/")) {
      await page.getByText(texts.loading).first().waitFor({ state: "hidden", timeout: 30000 });
    }
    if (item.ready === "explanation") {
      await page.getByRole("heading", { name: texts.explanation }).waitFor({ state: "visible", timeout: 30000 });
    }
    if (item.ready === "error") {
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

// Takes one full-page image; at 390 × 844 the layout viewport is checked first and a mismatch is recorded.
async function shoot(page: Page, file: string, width: Width, problems: string[], written: string[]): Promise<void> {
  if (width === "390") {
    const found = await page.evaluate(() => ({
      layout: document.documentElement.clientWidth,
      page: document.documentElement.scrollWidth,
    }));
    if (found.layout !== 390 || found.page > found.layout) {
      problems.push(`${file}: layout viewport ${found.layout} px, page ${found.page} px`);
    }
  }
  // The sticky top bar is drawn once at the top of a full-page image (a style of this spec only; the product keeps
  // the bar sticky). It stays a positioned box, so the settings panel keeps its place against it.
  await page.addStyleTag({ content: "header { position: relative !important; }" });
  await page.screenshot({ path: join(SHOT_DIR, file), fullPage: true, animations: "disabled" });
  written.push(file);
}

// Every state and loaded screen in both languages and both themes, then the open settings menu on S2.
async function shootAll(page: Page, baseURL: string, width: Width): Promise<void> {
  const problems: string[] = [];
  const written: string[] = [];
  for (const language of LANGUAGES) {
    await setLanguage(page.context(), baseURL, language);
    for (const theme of ["light", "dark"] as const) {
      await page.emulateMedia({ colorScheme: theme });
      for (const item of [...STATES, ...LOADED]) {
        await visit(page, item, language);
        await shoot(page, `${item.name}-${width}-${theme}${suffix(language)}.png`, width, problems, written);
      }
      await page.goto("/ho-so/mh-01");
      await page.getByRole("heading", { name: TEXTS[language].explanation }).waitFor({ state: "visible", timeout: 30000 });
      await page.getByRole("button", { name: TEXTS[language].settings }).click();
      await shoot(page, `menu-open-${width}-${theme}${suffix(language)}.png`, width, problems, written);
    }
  }
  test.info().annotations.push({ type: "screenshots", description: `${written.length} written` });
  expect(problems).toEqual([]);
}

function apiBase(): string {
  const base = (process.env["CREDIT09_API_BASE"] ?? "").replace(/\/+$/, "");
  if (base === "") {
    throw new Error("the API base setting is not set");
  }
  return base;
}

// The identifiers of the served profiles, read from the service list; the body is kept in memory only.
async function servedIds(request: APIRequestContext): Promise<string[]> {
  let body: unknown;
  try {
    body = await (await request.get(`${apiBase()}/applications`, { failOnStatusCode: false })).json();
  } catch {
    throw new Error("GET /applications: the service did not answer");
  }
  const result = (body as { result?: { applications?: Array<{ id?: unknown }> } } | null)?.result;
  return (result?.applications ?? []).map((item) => item.id).filter((id): id is string => typeof id === "string");
}

async function shootServed(page: Page, request: APIRequestContext, width: Width): Promise<void> {
  const problems: string[] = [];
  const written: string[] = [];
  const ids = await servedIds(request);
  expect(ids.length).toBeGreaterThan(0);
  await page.emulateMedia({ colorScheme: "light" });
  for (const id of ids) {
    await page.goto(`/ho-so/${encodeURIComponent(id)}`);
    await page.getByText(TEXTS.vi.loading).first().waitFor({ state: "hidden", timeout: 30000 });
    await page.getByRole("heading", { name: TEXTS.vi.explanation }).waitFor({ state: "visible", timeout: 30000 });
    await shoot(page, `syn-${id.replace(/[^a-z0-9-]/gi, "-")}-${width}-light.png`, width, problems, written);
  }
  test.info().annotations.push({ type: "screenshots", description: `${written.length} written` });
  expect(problems).toEqual([]);
}

test.describe("desktop 1440 × 900", () => {
  test.use(DESKTOP);

  test("fixture screenshots at desktop width, both languages and themes, and the pair set from the settings menu", async ({ page, baseURL }) => {
    test.skip(SERVICE_MODE, "fixture screenshots are taken with fixture mode on");
    test.setTimeout(1200000);
    await shootAll(page, baseURL ?? "", "desktop");
    const problems: string[] = [];
    const written: string[] = [];
    await setLanguage(page.context(), baseURL ?? "", "vi");
    await page.emulateMedia({ colorScheme: "dark" });
    await page.goto("/ho-so/mh-01");
    await page.getByRole("heading", { name: TEXTS.vi.explanation }).waitFor({ state: "visible", timeout: 30000 });
    const settings = page.getByRole("button", { name: TEXTS.vi.settings });
    await settings.click();
    await page.getByRole("radio", { name: TEXTS.vi.light }).check();
    await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
    await page.keyboard.press("Escape");
    await shoot(page, "s2-mh-01-desktop-menu-light.png", "desktop", problems, written);
    await settings.click();
    await page.getByRole("radio", { name: TEXTS.vi.dark }).check();
    await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
    await page.keyboard.press("Escape");
    await shoot(page, "s2-mh-01-desktop-menu-dark.png", "desktop", problems, written);
    expect(problems).toEqual([]);
  });

  test("synthetic-service screenshots of each served profile at desktop width, light theme", async ({ page, request }) => {
    test.skip(!SERVICE_MODE, "synthetic-service screenshots are taken with fixture mode off");
    test.setTimeout(300000);
    await shootServed(page, request, "desktop");
  });
});

test.describe("phone 390 × 844", () => {
  test.use(PHONE);

  test("fixture screenshots at 390 × 844, both languages and themes", async ({ page, baseURL }) => {
    test.skip(SERVICE_MODE, "fixture screenshots are taken with fixture mode on");
    test.setTimeout(1200000);
    await shootAll(page, baseURL ?? "", "390");
  });

  test("synthetic-service screenshots of each served profile at 390 × 844, light theme", async ({ page, request }) => {
    test.skip(!SERVICE_MODE, "synthetic-service screenshots are taken with fixture mode off");
    test.setTimeout(300000);
    await shootServed(page, request, "390");
  });
});

test.describe("tablet 1024 × 1366", () => {
  test.use(TABLET);

  test("fixture screenshots at tablet width, one per screen and language, light theme", async ({ page, baseURL }) => {
    test.skip(SERVICE_MODE, "fixture screenshots are taken with fixture mode on");
    const problems: string[] = [];
    const written: string[] = [];
    await page.emulateMedia({ colorScheme: "light" });
    for (const language of LANGUAGES) {
      await setLanguage(page.context(), baseURL ?? "", language);
      await visit(page, { name: "s1", path: "/" }, language);
      await shoot(page, `s1-tablet-light${suffix(language)}.png`, "tablet", problems, written);
      await visit(page, { name: "s2", path: "/ho-so/mh-01", ready: "explanation" }, language);
      await shoot(page, `s2-mh-01-tablet-light${suffix(language)}.png`, "tablet", problems, written);
      await visit(page, { name: "s3", path: "/ho-so/mh-01", moment: "after-run" }, language);
      await shoot(page, `s3-mh-01-tablet-light${suffix(language)}.png`, "tablet", problems, written);
      for (const item of LOADED.filter((entry) => entry.name === "stress")) {
        await visit(page, item, language);
        await shoot(page, `stress-tablet-light${suffix(language)}.png`, "tablet", problems, written);
      }
    }
    expect(problems).toEqual([]);
  });
});
