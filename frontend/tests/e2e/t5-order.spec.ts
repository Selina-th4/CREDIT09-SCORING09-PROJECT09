import { readFileSync } from "node:fs";
import { join } from "node:path";

import { expect, test } from "@playwright/test";

// T-5 order: the fixtures hold reasons, refusals and warnings in an order no sort would give, so a screen that
// sorts them cannot pass; the screen order must equal the fixture order.

const FIXTURES = join(process.cwd(), "fixtures");

function fixture(name: string): any {
  return JSON.parse(readFileSync(join(FIXTURES, name), "utf8"));
}

export function isSorted(values: readonly (string | number)[]): boolean {
  const ascending = values.every((value, index) => index === 0 || values[index - 1]! <= value);
  const descending = values.every((value, index) => index === 0 || values[index - 1]! >= value);
  return ascending || descending;
}

test("the reasons of a fixture are in no sorted order by feature or by size of points", () => {
  const reasons = fixture("assessment-mh-01.json").result.reason_codes as { feature: string; points: number }[];
  expect(isSorted(reasons.map((r) => r.feature))).toBe(false);
  expect(isSorted(reasons.map((r) => Math.abs(r.points)))).toBe(false);
});

test("the refusals of a fixture are in no sorted order by code", () => {
  const refusals = fixture("whatif-refused-input.json").refusals as { code: string }[];
  expect(isSorted(refusals.map((r) => r.code))).toBe(false);
});

test("the warnings of a fixture are in no sorted order by code", () => {
  const warnings = fixture("whatif-warnings.json").warnings as { code: string }[];
  expect(isSorted(warnings.map((w) => w.code))).toBe(false);
});

test("planted control: a sorted list is recognised as sorted", () => {
  expect(isSorted(["a", "b", "c"])).toBe(true);
  expect(isSorted([3, 2, 1])).toBe(true);
});

// The short labels of the reason rows in a list named by its heading, in screen order.
const REASON_LABELS = '[data-api-path^="result.reason_codes."][data-api-path$=".label_vi_short"]';

test("the reasons on the screen are in the fixture order", async ({ page }) => {
  const expected = (fixture("assessment-mh-01.json").result.reason_codes as { label_vi_short: string }[])
    .map((reason) => reason.label_vi_short);
  // Planted control: the same labels in a sorted order differ from the fixture order.
  expect([...expected].sort()).not.toEqual(expected);
  await page.goto("/ho-so/mh-01");
  const list = page.getByRole("list", { name: "Lý do chính" }).locator(REASON_LABELS);
  const bars = page.getByRole("list", { name: "Từ điểm khởi đầu tới điểm mô phỏng" }).locator(REASON_LABELS);
  expect((await list.allInnerTexts()).map((text) => text.trim())).toEqual(expected);
  expect((await bars.allInnerTexts()).map((text) => text.trim())).toEqual(expected);
});

test.fixme("the refusals and warnings on the screen are in the fixture order (waits for the S3 notices of STEP 9.2)", async () => {});
