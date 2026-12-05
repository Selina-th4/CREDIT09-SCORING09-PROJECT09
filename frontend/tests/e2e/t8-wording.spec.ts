import { readFileSync } from "node:fs";
import { join } from "node:path";

import { expect, type Page, test } from "@playwright/test";

import { checkEnvelope } from "../../src/lib/envelope";
import { stateOf } from "../../src/lib/state";
import { fillScenario, gotoLoaded, waitForRunOutcome } from "./support/page-checks";

// T-8 wording: every simulated output carries its simulated mark and statement; an envelope whose simulated is
// not true, of another api_version or not shaped as the envelope, shows the system fault (ST-15).

test.skip(process.env["CREDIT09_FIXTURE_MODE"] === "off", "runs on the fixtures only");

const FIXTURES = join(process.cwd(), "fixtures");

function fixture(name: string): unknown {
  return JSON.parse(readFileSync(join(FIXTURES, name), "utf8"));
}

export function stateOfBody(body: unknown): string {
  return stateOf({
    endpoint: "assessment",
    outcome: { kind: "response", httpStatus: 200, check: checkEnvelope(body) },
    classOf: () => undefined,
  });
}

test("an envelope whose simulated is not true is a system fault", () => {
  const check = checkEnvelope(fixture("bad-not-simulated.json"));
  expect(check.ok).toBe(false);
  expect(check.ok ? "" : check.reason).toBe("not-simulated");
  expect(stateOfBody(fixture("bad-not-simulated.json"))).toBe("ST-15");
});

test("an envelope of another api_version is a system fault", () => {
  const check = checkEnvelope(fixture("bad-api-version.json"));
  expect(check.ok ? "" : check.reason).toBe("api-version");
  expect(stateOfBody(fixture("bad-api-version.json"))).toBe("ST-15");
});

test("a body that is not the envelope is a system fault", () => {
  const check = checkEnvelope(fixture("bad-not-envelope.json"));
  expect(check.ok ? "" : check.reason).toBe("not-envelope");
  expect(stateOfBody(fixture("bad-not-envelope.json"))).toBe("ST-15");
});

test("a simulated assessment envelope is shown", () => {
  expect(stateOfBody(fixture("assessment-mh-01.json"))).toBe("loaded");
});

test("planted control: the same assessment with simulated false is caught", () => {
  const planted = { ...(fixture("assessment-mh-01.json") as Record<string, unknown>), simulated: false };
  expect(stateOfBody(planted)).toBe("ST-15");
});

test("the page language follows the choice, Vietnamese by default", async ({ page }) => {
  await page.goto("/");
  await expect(page.locator("html")).toHaveAttribute("lang", "vi");
  await page.context().addCookies([{ name: "credit09-lang", value: "en", url: page.url() }]);
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("lang", "en");
});

// The English badge, statement, footer and demo badge, written here by hand.
const BADGE_EN = "Simulated";
const EXPLANATION_HEADING_EN = "Why this result";
const DEMO_BADGE_EN = "Illustrative data";
const STATEMENT_EN = "A scenario result is a simulated response of the model, not a cause. The system recommends no action.";
const FOOTER_EN =
  "The score, grade and limit above are simulated results for research, not an official credit score, not a policy and not an offer of credit.";

test("on English pages each score and limit has its badge, and the statement, footer and demo badge are English", async ({ page }) => {
  await page.goto("/");
  await page.context().addCookies([{ name: "credit09-lang", value: "en", url: page.url() }]);
  for (const path of ["/ho-so/mh-01", "/ho-so/mh-02", "/ho-so/mh-03"]) {
    await page.goto(path);
    // Read only the loaded page, never the loading state.
    await page.getByRole("heading", { name: EXPLANATION_HEADING_EN }).waitFor({ state: "visible", timeout: 30000 });
    const ledger = await scoreAndLimitContexts(page);
    expect(ledger.length, path).toBeGreaterThan(0);
    expect(await ledgerCellsWithoutBadge(page, BADGE_EN), path).toEqual([]);
    expect(await page.locator("footer").innerText(), path).toContain(FOOTER_EN);
    expect(await page.locator("body").innerText(), path).toContain(STATEMENT_EN);
    expect(await page.locator("body").innerText(), path).toContain(DEMO_BADGE_EN);
  }
  // Planted control: on the same page, the ledger with its English badge elements taken away (the cell labels kept) is
  // caught by the same check.
  await removeText(page, "main section", BADGE_EN);
  expect(await ledgerCellsWithoutBadge(page, BADGE_EN)).toEqual(["result.shown_score", "result.limit"]);
});

// The score cell and the limit cell of the ledger (each found by its value element) that hold no element whose whole
// text is the badge; a cell label that holds the same word does not count.
async function ledgerCellsWithoutBadge(page: Page, badge: string): Promise<string[]> {
  const ledger = page.locator("main section").first();
  const missing: string[] = [];
  for (const path of ["result.shown_score", "result.limit"]) {
    const cell = ledger.locator("div").filter({ has: page.locator(`[data-api-path="${path}"]`) }).first();
    if ((await cell.getByText(badge, { exact: true }).count()) === 0) {
      missing.push(path);
    }
  }
  return missing;
}

// Removes from the first element matched by `selector` every element whose whole text is `text`.
async function removeText(page: Page, selector: string, text: string): Promise<void> {
  await page.locator(selector).first().evaluate((root, wanted) => {
    Array.from(root.querySelectorAll("*"))
      .filter((element) => (element.textContent ?? "").trim() === wanted)
      .forEach((element) => element.remove());
  }, text);
}

// The badge and the statement, written here by hand (never read from the copy module).
const BADGE = "Mô phỏng";
const DEMO_BADGE = "Dữ liệu minh hoạ";
const STATEMENT = "Kết quả kịch bản là phản ứng mô phỏng của mô hình, không phải nguyên nhân. Hệ thống không khuyến nghị hành động nào.";

// The text of the nearest row or cell around each rendered score and limit, one entry per value element.
async function scoreAndLimitContexts(page: Page): Promise<Array<{ path: string; context: string }>> {
  return page.locator('[data-api-path$="shown_score"], [data-api-path$=".limit"], [data-api-path="result.limit"]')
    .evaluateAll((nodes) => nodes.map((node) => ({
      path: node.getAttribute("data-api-path") ?? "",
      context: (node.closest("tr, li, section > div") as HTMLElement | null)?.innerText ?? "",
    })));
}

export function withoutBadge(contexts: ReadonlyArray<{ path: string; context: string }>, badge: string = BADGE): string[] {
  return contexts.filter((item) => !item.context.includes(badge)).map((item) => item.path);
}

async function runOnce(page: Page, path: string): Promise<void> {
  await page.goto(path);
  await fillScenario(page, path, "vi");
  await page.getByRole("button", { name: "Chạy kịch bản" }).click();
  await expect(page.getByRole("heading", { name: "Kết quả kịch bản" })).toBeVisible();
}

test("each rendered score and limit has the Mô phỏng badge beside it", async ({ page }) => {
  // Planted control: a score with no badge in its row is caught.
  expect(withoutBadge([{ path: "result.shown_score", context: "Điểm tín dụng mô phỏng 612,3" }])).toEqual(["result.shown_score"]);
  for (const path of ["/ho-so/mh-01", "/ho-so/mh-02", "/ho-so/mh-03"]) {
    await page.goto(path);
    // Read only the loaded page, never the loading state.
    await page.getByRole("heading", { name: "Vì sao có kết quả này" }).waitFor({ state: "visible", timeout: 30000 });
    const ledger = await scoreAndLimitContexts(page);
    expect(ledger.length, path).toBeGreaterThan(0);
    expect(withoutBadge(ledger), path).toEqual([]);
  }
  await runOnce(page, "/ho-so/mh-01");
  const result = await scoreAndLimitContexts(page);
  expect(result.some((item) => item.path.startsWith("result.difference."))).toBe(true);
  expect(withoutBadge(result)).toEqual([]);
});

// Each rendered score and limit (one entry per value element) whose nearest row or cell holds no element whose whole
// text is the badge; a label that holds the same word ("Simulated score") does not count.
async function valuesWithoutBadgeElement(page: Page, badge: string): Promise<{ read: number; missing: string[] }> {
  return page.locator('[data-api-path$="shown_score"], [data-api-path$=".limit"], [data-api-path="result.limit"]')
    .evaluateAll((nodes, wanted) => {
      const missing: string[] = [];
      for (const node of nodes) {
        const context = node.closest("tr, li, section > div");
        const holds = context !== null && Array.from(context.querySelectorAll("*")).some((element) => (element.textContent ?? "").trim() === wanted);
        if (!holds) {
          missing.push(node.getAttribute("data-api-path") ?? "");
        }
      }
      return { read: nodes.length, missing };
    }, badge);
}

// The pages and runs read for the badge in both languages: the three profiles, the stress profile, the page whose
// What-if rules failed (ST-14), and the evaluated runs ST-9, ST-10 and ST-11.
const BADGE_PAGES = [
  "/ho-so/mh-01",
  "/ho-so/mh-02",
  "/ho-so/mh-03",
  "/ho-so/mh-ho-so-minh-hoa-co-ma-rat-dai-de-kiem-tra-viec-xuong-dong-01",
  "/ho-so/kb-quy-tac-loi",
] as const;
const BADGE_RUNS = ["/ho-so/mh-01", "/ho-so/mh-02", "/ho-so/kb-khong-doi"] as const;
const BADGE_TEXTS: Readonly<Record<"vi" | "en", { badge: string; explanation: string; run: string; result: string }>> = {
  vi: { badge: BADGE, explanation: "Vì sao có kết quả này", run: "Chạy kịch bản", result: "Kết quả kịch bản" },
  en: { badge: BADGE_EN, explanation: EXPLANATION_HEADING_EN, run: "Run scenario", result: "Scenario result" },
};

for (const language of ["vi", "en"] as const) {
  test(`every rendered score and limit, the waterfall sum row and the before/after table included, has its badge, ${language}`, async ({ page, baseURL }) => {
    test.setTimeout(120000);
    const texts = BADGE_TEXTS[language];
    await page.context().addCookies([{ name: "credit09-lang", value: language, url: baseURL ?? "" }]);
    for (const path of BADGE_PAGES) {
      await gotoLoaded(page, path);
      await page.getByRole("heading", { name: texts.explanation }).waitFor({ state: "visible", timeout: 30000 });
      const found = await valuesWithoutBadgeElement(page, texts.badge);
      expect(found.read, path).toBeGreaterThan(0);
      expect(found.missing, path).toEqual([]);
    }
    for (const path of BADGE_RUNS) {
      await gotoLoaded(page, path);
      await fillScenario(page, path, language);
      await page.getByRole("button", { name: texts.run }).click();
      await waitForRunOutcome(page, texts.result);
      const found = await valuesWithoutBadgeElement(page, texts.badge);
      expect(found.missing.length, `${path} run`).toBe(0);
      expect(await page.locator('form [data-api-path^="result.difference."][data-api-path$="shown_score"]').count(), `${path} run`).toBeGreaterThan(0);
    }
  });
}

test("planted control: the before/after table with its badge elements taken away is caught, its labels kept", async ({ page, baseURL }) => {
  await page.context().addCookies([{ name: "credit09-lang", value: "en", url: baseURL ?? "" }]);
  await gotoLoaded(page, "/ho-so/mh-01");
  await page.locator("#kich-ban-truong-0").fill("200,000");
  await page.getByRole("button", { name: "Run scenario" }).click();
  await waitForRunOutcome(page, "Scenario result");
  expect((await valuesWithoutBadgeElement(page, BADGE_EN)).missing).toEqual([]);
  await removeText(page, "form table", BADGE_EN);
  const missing = (await valuesWithoutBadgeElement(page, BADGE_EN)).missing;
  expect(missing).toContain("result.difference.base.shown_score");
  expect(missing).toContain("result.difference.scenario.shown_score");
});

// The footer statement, written here by hand (never read from the copy module).
const FOOTER_STATEMENT =
  "Điểm, bậc và hạn mức trên đây là kết quả mô phỏng phục vụ nghiên cứu, không phải điểm tín dụng chính thức, không phải chính sách hay đề nghị cấp tín dụng.";

export function hasFooterStatement(text: string): boolean {
  return text.includes(FOOTER_STATEMENT);
}

test("the footer statement is on every page", async ({ page }) => {
  // Planted control: a page text without the statement is caught by the same helper.
  expect(hasFooterStatement("Tra cứu hồ sơ")).toBe(false);
  // Planted control on the real page: the statement taken out of the real footer is caught.
  await gotoLoaded(page, "/");
  expect(hasFooterStatement(await page.locator("footer").innerText())).toBe(true);
  await removeText(page, "footer", FOOTER_STATEMENT);
  expect(hasFooterStatement(await page.locator("footer").innerText())).toBe(false);
  const paths = ["/", "/?kich-ban=kb-danh-sach-rong", "/ho-so/mh-01", "/ho-so/khong-co-minh-hoa",
    "/ho-so/kb-mat-ket-noi", "/ho-so/kb-chua-san-sang", "/ho-so/kb-loi-he-thong", "/duong-dan-khong-co-minh-hoa"];
  for (const path of paths) {
    await gotoLoaded(page, path);
    expect(hasFooterStatement(await page.locator("footer").innerText()), path).toBe(true);
  }
});

// The list items that do not hold the text.
export function itemsWithout(items: readonly string[], text: string): string[] {
  return items.filter((item) => !item.includes(text));
}

test("each What-if state shows its statement and each synthetic profile its Dữ liệu minh hoạ badge", async ({ page }) => {
  await page.goto("/");
  const items = await page.locator(".profile-list li").allInnerTexts();
  expect(items.length).toBeGreaterThan(0);
  expect(itemsWithout(items, DEMO_BADGE)).toEqual([]);
  // Planted control: the same check on the page with the badge taken from the list items is caught.
  await removeText(page, ".profile-list", DEMO_BADGE);
  expect(itemsWithout(await page.locator(".profile-list li").allInnerTexts(), DEMO_BADGE).length).toBeGreaterThan(0);
  for (const path of ["/ho-so/mh-01", "/ho-so/mh-02", "/ho-so/kb-khong-doi"]) {
    await runOnce(page, path);
    const text = await page.locator("body").innerText();
    expect(text, path).toContain(STATEMENT);
    expect(text, path).toContain(DEMO_BADGE);
  }
});

// The What-if states read for the statement, with what each run waits for: the held run (ST-8), an evaluated run
// (ST-9), a refused input (ST-12) and a refused evaluation (ST-13).
const STATEMENT_STATES: ReadonlyArray<{ path: string; wait: "busy" | "result" | "alert" }> = [
  { path: "/ho-so/kb-cho-kich-ban", wait: "busy" },
  { path: "/ho-so/mh-01", wait: "result" },
  { path: "/ho-so/mh-03", wait: "alert" },
  { path: "/ho-so/kb-tu-choi-tinh", wait: "alert" },
];

const RUN_TEXTS = {
  vi: { statement: STATEMENT, typed: "200.000", run: "Chạy kịch bản", result: "Kết quả kịch bản" },
  en: { statement: STATEMENT_EN, typed: "200,000", run: "Run scenario", result: "Scenario result" },
} as const;

test("the What-if statement is shown on the held, evaluated and refused runs, in both languages", async ({ page, baseURL }) => {
  test.setTimeout(120000);
  for (const language of ["vi", "en"] as const) {
    const texts = RUN_TEXTS[language];
    await page.context().addCookies([{ name: "credit09-lang", value: language, url: baseURL ?? "" }]);
    for (const state of STATEMENT_STATES) {
      await gotoLoaded(page, state.path);
      await page.locator("#kich-ban-truong-0").fill(texts.typed);
      await page.getByRole("button", { name: texts.run }).click();
      if (state.wait === "busy") {
        await page.locator("[aria-busy=\"true\"]").first().waitFor({ state: "visible" });
      } else if (state.wait === "result") {
        await page.getByRole("heading", { name: texts.result }).waitFor({ state: "visible" });
      } else {
        await waitForRunOutcome(page, null);
      }
      expect(await page.locator("body").innerText(), `${state.path} ${language}`).toContain(texts.statement);
    }
    // Planted control: the same read on the page with the statement taken away is caught. The statement is its own
    // paragraph of the What-if panel (the first form of the page is the top-bar search).
    await page.getByText(texts.statement, { exact: true }).evaluateAll((nodes) => {
      nodes.forEach((node) => node.remove());
    });
    expect(await page.locator("body").innerText(), language).not.toContain(texts.statement);
  }
});
