import { readFileSync } from "node:fs";
import { join } from "node:path";

import { expect, type Page, test } from "@playwright/test";

import { checkEnvelope } from "../../src/lib/envelope";
import { stateOf } from "../../src/lib/state";

// T-8 wording: every simulated output carries its simulated mark and statement; an envelope whose simulated is
// not true, of another api_version or not shaped as the envelope, shows the system fault (ST-15).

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

test("the pages are in Vietnamese", async ({ page }) => {
  await page.goto("/");
  await expect(page.locator("html")).toHaveAttribute("lang", "vi");
});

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

export function withoutBadge(contexts: ReadonlyArray<{ path: string; context: string }>): string[] {
  return contexts.filter((item) => !item.context.includes(BADGE)).map((item) => item.path);
}

async function runOnce(page: Page, path: string): Promise<void> {
  await page.goto(path);
  await page.getByLabel("Thu nhập minh hoạ", { exact: true }).fill("200.000");
  await page.getByRole("button", { name: "Chạy kịch bản" }).click();
  await expect(page.getByRole("heading", { name: "Kết quả kịch bản" })).toBeVisible();
}

test("each rendered score and limit has the Mô phỏng badge beside it", async ({ page }) => {
  // Planted control: a score with no badge in its row is caught.
  expect(withoutBadge([{ path: "result.shown_score", context: "Điểm tín dụng mô phỏng 612,3" }])).toEqual(["result.shown_score"]);
  for (const path of ["/ho-so/mh-01", "/ho-so/mh-02", "/ho-so/mh-03"]) {
    await page.goto(path);
    const ledger = await scoreAndLimitContexts(page);
    expect(ledger.length, path).toBeGreaterThan(0);
    expect(withoutBadge(ledger), path).toEqual([]);
  }
  await runOnce(page, "/ho-so/mh-01");
  const result = await scoreAndLimitContexts(page);
  expect(result.some((item) => item.path.startsWith("result.difference."))).toBe(true);
  expect(withoutBadge(result)).toEqual([]);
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
  const paths = ["/", "/?kich-ban=kb-danh-sach-rong", "/ho-so/mh-01", "/ho-so/khong-co-minh-hoa",
    "/ho-so/kb-mat-ket-noi", "/ho-so/kb-chua-san-sang", "/ho-so/kb-loi-he-thong", "/duong-dan-khong-co-minh-hoa"];
  for (const path of paths) {
    await page.goto(path);
    expect(hasFooterStatement(await page.locator("footer").innerText()), path).toBe(true);
  }
});

test("each What-if state shows its statement and each synthetic profile its Dữ liệu minh hoạ badge", async ({ page }) => {
  // Planted control: a list item without the badge is caught.
  expect("Hồ sơ minh hoạ 1".includes(DEMO_BADGE)).toBe(false);
  await page.goto("/");
  const items = await page.locator(".profile-list li").allInnerTexts();
  expect(items.length).toBeGreaterThan(0);
  for (const item of items) {
    expect(item, item).toContain(DEMO_BADGE);
  }
  for (const path of ["/ho-so/mh-01", "/ho-so/mh-02", "/ho-so/kb-khong-doi"]) {
    await runOnce(page, path);
    const text = await page.locator("body").innerText();
    expect(text, path).toContain(STATEMENT);
    expect(text, path).toContain(DEMO_BADGE);
  }
});
