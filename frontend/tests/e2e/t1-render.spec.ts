import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

import { expect, test } from "@playwright/test";

// T-1 render: the expected screen texts are written by hand in tests/e2e/expectations/, one table per fixture,
// never produced by the formatting module. Each entry names the API path of a value element and its text.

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

test.fixme("each value element shows the hand-written text of its API path (waits for the S2 ledger, reasons and waterfall of STEP 9.2)", async () => {});

test.fixme("each What-if result value shows the hand-written text of its API path (waits for the S3 result of STEP 9.2)", async () => {});
