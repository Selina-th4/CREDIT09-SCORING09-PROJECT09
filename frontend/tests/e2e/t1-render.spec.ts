import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

import { expect, type Page, test } from "@playwright/test";

import { fillScenario, gotoLoaded } from "./support/page-checks";

// T-1 render: the expected screen texts are written by hand in tests/e2e/expectations/, one table per fixture,
// never produced by the formatting module. Each entry names the API path of a value element and its text.

test.skip(process.env["CREDIT09_FIXTURE_MODE"] === "off", "runs on the fixtures only");

const FRONTEND = process.cwd();
const EXPECTATIONS = join(FRONTEND, "tests", "e2e", "expectations");
const FIXTURES = join(FRONTEND, "fixtures");

interface Expectation {
  fixture: string;
  route: string;
  values: { path: string; text: string }[];
}

function valueAt(root: unknown, path: string): unknown {
  let node: unknown = root;
  for (const key of path.split(".")) {
    if (typeof node !== "object" || node === null || !Object.prototype.hasOwnProperty.call(node, key)) {
      return undefined;
    }
    node = (node as Record<string, unknown>)[key];
  }
  return node;
}

export function unresolved(table: Expectation): string[] {
  const file = join(FIXTURES, table.fixture);
  if (!existsSync(file)) {
    return [table.fixture];
  }
  const fixture: unknown = JSON.parse(readFileSync(file, "utf8"));
  return table.values.filter((entry) => valueAt(fixture, entry.path) === undefined).map((entry) => entry.path);
}

// The empty-value mark. For the paths of `result.editable_points` only, an expected "—" is also read as "no element
// carries this path": the assessment tables list them with "—" because no element prints them. Every other path
// needs an element, and one expected "—" must print it.
const EMPTY = "—";
const EDITABLE_POINTS = /^result\.editable_points\.\d+\.points$/;

export interface FoundValue {
  path: string;
  text: string;
}

// Every problem between a table and the value elements found on the screen: a path with no element, or an element
// whose text differs from the hand-written text of its path.
export function mismatches(table: Expectation, found: readonly FoundValue[]): string[] {
  const problems: string[] = [];
  for (const entry of table.values) {
    const texts = found.filter((value) => value.path === entry.path).map((value) => value.text);
    if (texts.length === 0 && !(entry.text === EMPTY && EDITABLE_POINTS.test(entry.path))) {
      problems.push(`${entry.path}: no element`);
    }
    for (const text of texts) {
      if (text !== entry.text) {
        problems.push(`${entry.path}: "${text}" instead of "${entry.text}"`);
      }
    }
  }
  return problems;
}

async function valuesOnScreen(page: Page): Promise<FoundValue[]> {
  return page.locator("[data-api-path]").evaluateAll((elements) => elements.map((element) => ({
    path: element.getAttribute("data-api-path") ?? "",
    text: (element as HTMLElement).innerText.trim(),
  })));
}

const TABLES: Array<{ name: string; table: Expectation }> = readdirSync(EXPECTATIONS)
  .filter((name) => name.endsWith(".json"))
  .map((name) => ({ name, table: JSON.parse(readFileSync(join(EXPECTATIONS, name), "utf8")) as Expectation }));

test("there is one expectation table or more", () => {
  expect(TABLES.length).toBeGreaterThan(0);
});

for (const { name, table } of TABLES) {
  test(`expectation table ${name} names its fixture and paths that exist in it`, () => {
    expect(unresolved(table)).toEqual([]);
    expect(table.values.length).toBeGreaterThan(0);
  });
}

test("planted control: a table with a missing fixture or an absent path is caught", () => {
  expect(unresolved({ fixture: "khong-co-minh-hoa.json", route: "/", values: [{ path: "result", text: "x" }] }))
    .toEqual(["khong-co-minh-hoa.json"]);
  expect(unresolved({ fixture: "assessment-mh-01.json", route: "/", values: [{ path: "result.khong_co", text: "x" }] }))
    .toEqual(["result.khong_co"]);
});

test("the lookup page renders its heading", async ({ page }) => {
  await page.goto("/");
  await expect(page.locator("h1")).toHaveText("Tra cứu hồ sơ");
});

test("each value element shows the hand-written text of its API path", async ({ page }) => {
  // Planted controls: a wrong text, a missing element and an element shown on a path expected empty are caught.
  const planted: Expectation = {
    fixture: "assessment-mh-01.json",
    route: "/",
    values: [
      { path: "result.shown_score", text: "612,3" },
      { path: "result.limit", text: "150.000 ĐVT" },
      { path: "result.editable_points.1.points", text: EMPTY },
    ],
  };
  expect(mismatches(planted, [
    { path: "result.shown_score", text: "6123" },
    { path: "result.editable_points.1.points", text: "0 điểm" },
  ])).toEqual([
    "result.shown_score: \"6123\" instead of \"612,3\"",
    "result.limit: no element",
    "result.editable_points.1.points: \"0 điểm\" instead of \"—\"",
  ]);
  expect(mismatches(planted, [
    { path: "result.shown_score", text: "612,3" },
    { path: "result.limit", text: "150.000 ĐVT" },
  ])).toEqual([]);
  // A path outside `result.editable_points` expected "—" with no element is caught.
  expect(mismatches({ fixture: "assessment-mh-03-limit-excluded.json", route: "/", values: [{ path: "result.limit", text: EMPTY }] }, []))
    .toEqual(["result.limit: no element"]);

  const assessmentTables = TABLES.filter(({ table }) => table.fixture.startsWith("assessment-"));
  expect(assessmentTables.length).toBeGreaterThan(0);
  for (const { name, table } of assessmentTables) {
    await gotoLoaded(page, table.route);
    expect(mismatches(table, await valuesOnScreen(page)), name).toEqual([]);
  }
});

test("each What-if result value shows the hand-written text of its API path", async ({ page }) => {
  // Planted control: a result value printed without its unit is caught.
  expect(mismatches(
    { fixture: "whatif-evaluated.json", route: "/", values: [{ path: "result.difference.base.limit", text: "15.000 ĐVT" }] },
    [{ path: "result.difference.base.limit", text: "15.000" }],
  )).toEqual(["result.difference.base.limit: \"15.000\" instead of \"15.000 ĐVT\""]);

  // The profile table: base values and the comparison line of the What-if panel, before any run.
  const profileTables = TABLES.filter(({ table }) => table.fixture.startsWith("application-"));
  expect(profileTables.length).toBeGreaterThan(0);
  for (const { name, table } of profileTables) {
    await gotoLoaded(page, table.route);
    expect(mismatches(table, await valuesOnScreen(page)), name).toEqual([]);
  }

  // The What-if tables: the values set for the page typed, one run, then the result values.
  const whatIfTables = TABLES.filter(({ table }) => table.fixture.startsWith("whatif-"));
  expect(whatIfTables.length).toBeGreaterThan(0);
  for (const { name, table } of whatIfTables) {
    await gotoLoaded(page, table.route);
    await fillScenario(page, table.route, "vi");
    await page.getByRole("button", { name: "Chạy kịch bản" }).click();
    await expect(page.getByRole("heading", { name: "Kết quả kịch bản" })).toBeVisible();
    expect(mismatches(table, await valuesOnScreen(page)), name).toEqual([]);
  }
});

function tableNamed(name: string): Expectation {
  const found = TABLES.find((item) => item.name === name);
  if (found === undefined) {
    throw new Error(`no expectation table ${name}`);
  }
  return found.table;
}

function textOf(table: Expectation, path: string): string {
  return table.values.find((entry) => entry.path === path)?.text ?? "";
}

async function runWhatIf(page: Page, route: string): Promise<void> {
  await gotoLoaded(page, route);
  await fillScenario(page, route, "vi");
  await page.getByRole("button", { name: "Chạy kịch bản" }).click();
  await expect(page.getByRole("heading", { name: "Kết quả kịch bản" })).toBeVisible();
}

// Sets the text of the first value element of a path on the real page.
async function plantText(page: Page, path: string, text: string): Promise<void> {
  await page.locator(`[data-api-path="${path}"]`).first().evaluate((element, planted) => {
    element.textContent = planted;
  }, text);
}

// Removes every value element of a path from the real page.
async function removeValues(page: Page, path: string): Promise<void> {
  await page.locator(`[data-api-path="${path}"]`).evaluateAll((elements) => elements.forEach((element) => element.remove()));
}

test("planted control on the real page: a wrong text and a removed value element of the profile page are caught", async ({ page }) => {
  const table = tableNamed("assessment-mh-01.json");
  await gotoLoaded(page, table.route);
  expect(mismatches(table, await valuesOnScreen(page))).toEqual([]);
  await plantText(page, "result.shown_score", "0");
  await removeValues(page, "result.reason_codes.0.points");
  const found = mismatches(table, await valuesOnScreen(page));
  expect(found).toContain(`result.shown_score: "0" instead of "${textOf(table, "result.shown_score")}"`);
  expect(found).toContain("result.reason_codes.0.points: no element");
});

test("planted control on the real page: a wrong text and a removed value element of a What-if result are caught", async ({ page }) => {
  const table = tableNamed("whatif-evaluated.json");
  await runWhatIf(page, table.route);
  expect(mismatches(table, await valuesOnScreen(page))).toEqual([]);
  await plantText(page, "result.difference.base.limit", "15.000");
  await removeValues(page, "result.difference.scenario.shown_score");
  const found = mismatches(table, await valuesOnScreen(page));
  expect(found).toContain(`result.difference.base.limit: "15.000" instead of "${textOf(table, "result.difference.base.limit")}"`);
  expect(found).toContain("result.difference.scenario.shown_score: no element");
});

test("planted control on the real page: a removed limit element of a profile whose limit is excluded is caught", async ({ page }) => {
  const table = tableNamed("assessment-mh-03-limit-excluded.json");
  await gotoLoaded(page, table.route);
  expect(mismatches(table, await valuesOnScreen(page))).toEqual([]);
  await removeValues(page, "result.limit");
  expect(mismatches(table, await valuesOnScreen(page))).toContain("result.limit: no element");
});

test("planted control on the real page: removed limit elements of a What-if result with no scenario limit are caught", async ({ page }) => {
  const table = tableNamed("whatif-limit-excluded.json");
  await runWhatIf(page, table.route);
  expect(mismatches(table, await valuesOnScreen(page))).toEqual([]);
  await removeValues(page, "result.difference.scenario.limit");
  await removeValues(page, "result.difference.limit_change");
  const found = mismatches(table, await valuesOnScreen(page));
  expect(found).toContain("result.difference.scenario.limit: no element");
  expect(found).toContain("result.difference.limit_change: no element");
});
