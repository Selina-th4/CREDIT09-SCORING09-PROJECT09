import { join } from "node:path";

import { type APIRequestContext, expect, type Page, test } from "@playwright/test";

// The screenshots of the QA pass, written only under the folder named by CREDIT09_QA_SHOT_DIR. On the fixtures:
// every state and loaded screen at desktop width and at 390 × 844 in both themes, one pair set by the theme toggle,
// and one tablet image per screen. On the synthetic service (fixture mode off): the profile page of each served
// profile at desktop width and at 390 × 844, light theme only. The spec records; it judges no pixel, but each
// 390 × 844 image is taken only after the layout viewport is checked to be 390 px wide.

const SHOT_DIR = process.env["CREDIT09_QA_SHOT_DIR"] ?? "";
const SERVICE_MODE = process.env["CREDIT09_FIXTURE_MODE"] === "off";

test.skip(SHOT_DIR === "", "writes screenshots only when the screenshot folder setting is set");

// Screen texts, written here by hand (never read from the copy module).
const LOADING_SENTENCE = "Đang tải kết quả hồ sơ…";
const EXPLANATION_HEADING = "Vì sao có kết quả này";
const INCOME_LABEL = "Thu nhập minh hoạ";
const RUN_LABEL = "Chạy kịch bản";
const RESULT_HEADING = "Kết quả kịch bản";
const THEME_TOGGLE_LABEL = "Đổi giao diện sáng / tối";

type Width = "desktop" | "390" | "tablet";

const DESKTOP = { viewport: { width: 1440, height: 900 } };
const PHONE = { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 3 };
const TABLET = { viewport: { width: 1024, height: 1366 } };

interface Visit {
  readonly name: string;
  readonly path: string;
  // "loading": shot while the page is held; "pending": shot while the run is held; "after-run": shot after a run.
  readonly moment?: "loading" | "pending" | "after-run";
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
  { name: "st-14", path: "/ho-so/kb-quy-tac-loi" },
  { name: "st-15", path: "/ho-so/kb-loi-he-thong" },
  { name: "st-16", path: "/duong-dan-khong-co-minh-hoa" },
  { name: "st-17", path: "/ho-so/kb-loi-hien-thi" },
];

const LOADED: readonly Visit[] = [
  { name: "s2-mh-01", path: "/ho-so/mh-01" },
  { name: "s2-mh-02", path: "/ho-so/mh-02" },
  { name: "s2-mh-03", path: "/ho-so/mh-03" },
  { name: "stress", path: "/ho-so/mh-ho-so-minh-hoa-co-ma-rat-dai-de-kiem-tra-viec-xuong-dong-01" },
];

async function visit(page: Page, item: Visit): Promise<void> {
  if (item.moment === "loading") {
    await page.goto(item.path, { waitUntil: "commit" });
    await page.getByText(LOADING_SENTENCE).first().waitFor({ state: "visible" });
    return;
  }
  await page.goto(item.path);
  if (item.moment === undefined) {
    return;
  }
  await page.getByLabel(INCOME_LABEL, { exact: true }).fill("200.000");
  await page.getByRole("button", { name: RUN_LABEL }).click();
  if (item.moment === "pending") {
    await page.locator("[aria-busy=\"true\"]").first().waitFor({ state: "visible" });
    return;
  }
  await page.getByRole("heading", { name: RESULT_HEADING }).or(page.getByRole("alert")).first().waitFor({ state: "visible" });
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
  await page.screenshot({ path: join(SHOT_DIR, file), fullPage: true, animations: "disabled" });
  written.push(file);
}

async function shootAll(page: Page, width: Width): Promise<void> {
  const problems: string[] = [];
  const written: string[] = [];
  for (const theme of ["light", "dark"] as const) {
    await page.emulateMedia({ colorScheme: theme });
    for (const item of [...STATES, ...LOADED]) {
      await visit(page, item);
      await shoot(page, `${item.name}-${width}-${theme}.png`, width, problems, written);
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
    await page.getByText(LOADING_SENTENCE).first().waitFor({ state: "hidden", timeout: 30000 });
    await page.getByRole("heading", { name: EXPLANATION_HEADING }).waitFor({ state: "visible", timeout: 30000 });
    await shoot(page, `syn-${id.replace(/[^a-z0-9-]/gi, "-")}-${width}-light.png`, width, problems, written);
  }
  test.info().annotations.push({ type: "screenshots", description: `${written.length} written` });
  expect(problems).toEqual([]);
}

test.describe("desktop 1440 × 900", () => {
  test.use(DESKTOP);

  test("fixture screenshots at desktop width, both themes, and the pair set by the theme toggle", async ({ page }) => {
    test.skip(SERVICE_MODE, "fixture screenshots are taken with fixture mode on");
    test.setTimeout(600000);
    await shootAll(page, "desktop");
    const problems: string[] = [];
    const written: string[] = [];
    await page.emulateMedia({ colorScheme: "dark" });
    await page.goto("/ho-so/mh-01");
    const toggle = page.getByRole("button", { name: THEME_TOGGLE_LABEL });
    await toggle.click();
    await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
    await shoot(page, "s2-mh-01-desktop-toggle-light.png", "desktop", problems, written);
    await toggle.click();
    await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
    await shoot(page, "s2-mh-01-desktop-toggle-dark.png", "desktop", problems, written);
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

  test("fixture screenshots at 390 × 844, both themes", async ({ page }) => {
    test.skip(SERVICE_MODE, "fixture screenshots are taken with fixture mode on");
    test.setTimeout(600000);
    await shootAll(page, "390");
  });

  test("synthetic-service screenshots of each served profile at 390 × 844, light theme", async ({ page, request }) => {
    test.skip(!SERVICE_MODE, "synthetic-service screenshots are taken with fixture mode off");
    test.setTimeout(300000);
    await shootServed(page, request, "390");
  });
});

test.describe("tablet 1024 × 1366", () => {
  test.use(TABLET);

  test("fixture screenshots at tablet width, one per screen, light theme", async ({ page }) => {
    test.skip(SERVICE_MODE, "fixture screenshots are taken with fixture mode on");
    const problems: string[] = [];
    const written: string[] = [];
    await page.emulateMedia({ colorScheme: "light" });
    await visit(page, { name: "s1", path: "/" });
    await shoot(page, "s1-tablet-light.png", "tablet", problems, written);
    await visit(page, { name: "s2", path: "/ho-so/mh-01" });
    await shoot(page, "s2-mh-01-tablet-light.png", "tablet", problems, written);
    await visit(page, { name: "s3", path: "/ho-so/mh-01", moment: "after-run" });
    await shoot(page, "s3-mh-01-tablet-light.png", "tablet", problems, written);
    expect(problems).toEqual([]);
  });
});
