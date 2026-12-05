import { readFileSync } from "node:fs";
import { join } from "node:path";

import { expect, type Page, test } from "@playwright/test";

import { fillScenario, gotoLoaded } from "./support/page-checks";

// T-5 order: the fixtures hold reasons, refusals and warnings in an order no sort would give, so a screen that
// sorts them cannot pass; the screen order must equal the fixture order.

test.skip(process.env["CREDIT09_FIXTURE_MODE"] === "off", "runs on the fixtures only");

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
  await gotoLoaded(page, "/ho-so/mh-01");
  const list = page.getByRole("list", { name: "Lý do chính" }).locator(REASON_LABELS);
  const bars = page.getByRole("list", { name: "Từ điểm khởi đầu tới điểm mô phỏng" }).locator(REASON_LABELS);
  expect((await list.allInnerTexts()).map((text) => text.trim())).toEqual(expected);
  expect((await bars.allInnerTexts()).map((text) => text.trim())).toEqual(expected);
  // Planted control: the same read on the reason list with its rows put in reverse order differs from the fixture order.
  await page.getByRole("list", { name: "Lý do chính" }).evaluate((element) => {
    Array.from(element.children).reverse().forEach((item) => element.append(item));
  });
  expect((await list.allInnerTexts()).map((text) => text.trim())).not.toEqual(expected);
});

// Runs the What-if panel of a profile once and waits until its messages are shown.
async function showMessages(page: Page, path: string): Promise<void> {
  await gotoLoaded(page, path);
  await fillScenario(page, path, "vi");
  await page.getByRole("button", { name: "Chạy kịch bản" }).click();
  await expect(page.locator("[data-message]").first()).toBeVisible();
}

// The positions in the API's list of the messages shown, in screen order (under the inputs, then in the notice).
async function messageOrder(page: Page): Promise<number[]> {
  const order = await page.locator("[data-message]").evaluateAll((nodes) => nodes.map((node) => node.getAttribute("data-message") ?? ""));
  return order.map((value) => Number(value));
}

test("the refusals and warnings on the screen are in the fixture order", async ({ page }) => {
  const refusals = fixture("whatif-refused-input.json").refusals as { code: string }[];
  const warnings = fixture("whatif-warnings.json").warnings as { code: string }[];
  const inOrder = (list: readonly unknown[]): number[] => list.map((_item, index) => index);
  await showMessages(page, "/ho-so/mh-03");
  expect(await messageOrder(page)).toEqual(inOrder(refusals));
  await showMessages(page, "/ho-so/mh-02");
  expect(await messageOrder(page)).toEqual(inOrder(warnings));
  // Planted control: the same read, with the first message moved after the last one on the page, differs from the
  // fixture order.
  await page.evaluate(() => {
    const messages = Array.from(document.querySelectorAll("[data-message]"));
    const first = messages[0];
    const last = messages[messages.length - 1];
    if (first !== undefined && last !== undefined && first !== last) {
      last.after(first);
    }
  });
  expect(await messageOrder(page)).not.toEqual(inOrder(warnings));
});
