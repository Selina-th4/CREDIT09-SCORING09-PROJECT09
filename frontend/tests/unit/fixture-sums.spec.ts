import { readdirSync, readFileSync } from "node:fs";

import { describe, expect, it } from "vitest";

// Every result of the fixtures adds up as the API defines its parts: the start points, the points of the reason codes
// and the other points equal the shown score exactly, in units of 10^-decimals, because the other points are the
// shown score less the start points and the reason points; a clipped result serves no other points (null). Objects
// that carry a shown score but no start points or no other points (the two sides of a What-if difference) are named
// here, so a new kind of object is seen.

const FIXTURES = new URL("../../fixtures/", import.meta.url);

interface FoundResult {
  readonly file: string;
  readonly place: string;
  readonly result: Readonly<Record<string, unknown>>;
}

// Every object holding `shown_score`, with its place in the file ("$" the root, then keys and list positions).
function resultsIn(node: unknown, place: string, file: string): FoundResult[] {
  if (Array.isArray(node)) {
    return node.flatMap((item, index) => resultsIn(item, `${place}.${index}`, file));
  }
  if (typeof node !== "object" || node === null) {
    return [];
  }
  const record = node as Record<string, unknown>;
  const own = Object.hasOwn(record, "shown_score") ? [{ file, place, result: record }] : [];
  return [...own, ...Object.entries(record).flatMap(([key, value]) => resultsIn(value, `${place}.${key}`, file))];
}

function fixtureResults(): FoundResult[] {
  return readdirSync(FIXTURES)
    .filter((name) => name.endsWith(".json"))
    .sort()
    .flatMap((name) => resultsIn(JSON.parse(readFileSync(new URL(name, FIXTURES), "utf8")), "$", name));
}

function hasParts(result: Readonly<Record<string, unknown>>): boolean {
  return Object.hasOwn(result, "start_points") && Object.hasOwn(result, "other_points");
}

// The results that do not add up exactly, and the clipped results that serve other points.
export function sumProblems(found: readonly FoundResult[]): string[] {
  const problems: string[] = [];
  for (const { file, place, result } of found) {
    if (!hasParts(result)) {
      continue;
    }
    const start = result["start_points"];
    const other = result["other_points"];
    const shown = result["shown_score"];
    const decimals = result["decimals"];
    if (result["clipped"] === true) {
      if (other !== null) {
        problems.push(`${file} ${place}: clipped with other points ${String(other)}`);
      }
      continue;
    }
    const reasons = Array.isArray(result["reason_codes"])
      ? (result["reason_codes"] as unknown[]).map((item) => (typeof item === "object" && item !== null ? (item as Record<string, unknown>)["points"] : undefined))
      : [];
    const points = reasons.filter((value): value is number => typeof value === "number");
    if (typeof start !== "number" || typeof other !== "number" || typeof shown !== "number" || points.length !== reasons.length) {
      problems.push(`${file} ${place}: start ${String(start)}, reasons ${JSON.stringify(reasons)}, other ${String(other)}, shown ${String(shown)}: not all numbers`);
      continue;
    }
    const reasonSum = points.reduce((total, value) => total + value, 0);
    const sum = start + reasonSum + other;
    if (sum !== shown) {
      problems.push(`${file} ${place}: start ${start} + reasons ${reasonSum} + other ${other} = ${sum} against shown ${shown} (gap ${sum - shown} units, decimals ${String(decimals)})`);
    }
  }
  return problems;
}

// The objects with a shown score that carry no start points or no other points, each as "file place".
function partlessPlaces(found: readonly FoundResult[]): string[] {
  return found.filter(({ result }) => !hasParts(result)).map(({ file, place }) => `${file} ${place}`);
}

describe("the fixtures' results add up", () => {
  it("every unclipped result adds up to its shown score in units, and every clipped result serves no other points", () => {
    expect(sumProblems(fixtureResults())).toEqual([]);
  });

  it("the objects with a shown score but no start or other points are the two sides of each What-if difference", () => {
    expect(partlessPlaces(fixtureResults())).toEqual([
      "whatif-evaluated.json $.result.difference.base",
      "whatif-evaluated.json $.result.difference.scenario",
      "whatif-limit-excluded.json $.result.difference.base",
      "whatif-limit-excluded.json $.result.difference.scenario",
      "whatif-long-labels.json $.result.difference.base",
      "whatif-long-labels.json $.result.difference.scenario",
      "whatif-no-change.json $.result.difference.base",
      "whatif-no-change.json $.result.difference.scenario",
      "whatif-warnings.json $.result.difference.base",
      "whatif-warnings.json $.result.difference.scenario",
    ]);
  });

  it("planted control: the real mh-01 result with its other points raised by one unit is caught", () => {
    const found = fixtureResults().filter(({ file }) => file === "assessment-mh-01.json");
    expect(found).toHaveLength(1);
    expect(sumProblems(found)).toEqual([]);
    const planted = found.map((item) => ({ ...item, result: { ...item.result, other_points: (item.result["other_points"] as number) + 1 } }));
    expect(sumProblems(planted).length).toBeGreaterThan(0);
  });

  it("planted control: the real clipped mh-02 result given other points of 0 is caught", () => {
    const found = fixtureResults().filter(({ file }) => file === "assessment-mh-02-clipped.json");
    expect(found).toHaveLength(1);
    expect(sumProblems(found)).toEqual([]);
    const planted = found.map((item) => ({ ...item, result: { ...item.result, other_points: 0 } }));
    expect(sumProblems(planted).length).toBeGreaterThan(0);
  });
});
