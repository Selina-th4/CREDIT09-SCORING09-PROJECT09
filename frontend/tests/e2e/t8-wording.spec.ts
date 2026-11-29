import { readFileSync } from "node:fs";
import { join } from "node:path";

import { expect, test } from "@playwright/test";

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

test.fixme("each rendered score and limit has the Mô phỏng badge beside it (waits for the S2 ledger and the S3 result of STEP 9.2)", async () => {});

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

test.fixme("each What-if state shows its statement and each synthetic profile its Dữ liệu minh hoạ badge (waits for S1 and S3 of STEP 9.2)", async () => {});
