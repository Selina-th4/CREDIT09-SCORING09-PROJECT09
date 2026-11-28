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

test.fixme("the reasons on the screen are in the fixture order (waits for the S2 reason list and waterfall of STEP 9.2)", async () => {});

test.fixme("the refusals and warnings on the screen are in the fixture order (waits for the S3 notices of STEP 9.2)", async () => {});
