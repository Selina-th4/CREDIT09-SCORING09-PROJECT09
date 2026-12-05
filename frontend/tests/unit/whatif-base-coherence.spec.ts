import { readdirSync, readFileSync } from "node:fs";
import { isDeepStrictEqual } from "node:util";

import * as ts from "typescript";
import { describe, expect, it, vi } from "vitest";

import { readTypedValue } from "../../src/lib/input-grammar";
import { FIXTURE_SCENARIOS, fixtureRequest, type TransportResult } from "../../src/server/fixture-transport";
import { DEFAULT_TYPED, TYPED_SCENARIOS, type TypedEntry, typedFor } from "../e2e/support/typed-scenarios";

// Each evaluated What-if answer of the fixtures holds together with the assessment and the profile served for the same
// page and with the values typed there (tests/e2e/support/typed-scenarios.ts), as the engine computes them:
// (1) the base side holds exactly the fields of the assessment, as both are computed on the one stored profile row, and
// the base points of each edited field equal the assessment's points of that field;
// (2) a side is flagged limit-excluded exactly when its income (the typed one, else the profile's) is missing or not
// positive, a flagged side has no limit, the limit-excluded warning is served exactly when a side is flagged, and the
// limit change is null exactly then and otherwise the scenario limit less the base limit (the missing-income rule the
// fixtures serve is the one that excludes; the other rules are not modelled);
// (3) the edited fields are the typed fields, in typed order;
// (4) each warning-range, cross-field and score-clipped warning is served exactly when its condition holds for the
// typed values, the profile and the two sides, in the envelope list and in the result list;
// (5) the score changes, the grade flag, the reason-code lists and each edited field's change follow the two sides.
// Every profile of the transport table and every scenario is resolved through the transport itself, as a page path
// does. A pair is left out when its What-if answer is not evaluated, when its assessment answer holds no result, or when
// the scenario serves a fault in place of the assessment (its page never shows a What-if result). The no-change answer
// is left out of parts 3 and 4: it is served beside a typed value. A failure names the fixture files, the part and the
// fields, codes or sides, never a value.

vi.mock("server-only", () => ({}));

const TRANSPORT = new URL("../../src/server/fixture-transport.ts", import.meta.url);
const FIXTURES = new URL("../../fixtures/", import.meta.url);
// The fields of the assessment that each side of a What-if difference carries.
const BASE_FIELDS = [
  "score", "shown_score", "decimals", "clipped", "approximate", "grade", "grade_info", "limit", "limit_excluded", "reason_codes",
] as const;
// The income field of the fixtures, the one the missing-income rule reads.
const INCOME_FIELD = "truong_thu_nhap_mh";
// The scenario whose answer is the no-change answer.
const NO_CHANGE = "kb-khong-doi";
const RANGE_CODE = "value-outside-warning-range";
const CLIPPED_CODE = "score-clipped";
const LIMIT_CODE = "limit-excluded";
// Codes whose condition no part checks: the no-change answer, and the model-clip warning no fixture serves.
const UNCHECKED_CODES = ["no-change", "value-beyond-model-clip"] as const;
const SIDES = ["base", "scenario"] as const;

type Body = Readonly<Record<string, unknown>>;

interface Pair {
  readonly name: string;
  readonly assessmentFile: string;
  readonly whatifFile: string;
  readonly result: Body;
  readonly difference: Body;
  readonly whatif: Body;
  readonly profile: Body;
}

interface Range {
  readonly low: number;
  readonly high: number;
}

interface Rules {
  readonly hard: ReadonlyMap<string, Range>;
  readonly warning: ReadonlyMap<string, Range>;
  readonly cross: ReadonlyArray<{ readonly code: string; readonly edited: string; readonly base: string }>;
}

function isObject(value: unknown): value is Body {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function isNumber(value: unknown): value is number {
  return typeof value === "number";
}

// Equal within a relative 1e-9, as a difference of two floating-point scores may round.
function close(found: unknown, expected: number): boolean {
  return isNumber(found) && Math.abs(found - expected) <= 1e-9 * Math.max(1, Math.abs(found), Math.abs(expected));
}

// The profile identifiers of the transport table, read from its source (the table is not exported).
function profileIdentifiers(): string[] {
  const source = ts.createSourceFile("fixture-transport.ts", readFileSync(TRANSPORT, "utf8"), ts.ScriptTarget.Latest, true);
  const found: string[] = [];
  const visit = (node: ts.Node): void => {
    if (ts.isVariableDeclaration(node) && ts.isIdentifier(node.name) && node.name.text === "PROFILES"
        && node.initializer !== undefined && ts.isObjectLiteralExpression(node.initializer)) {
      for (const property of node.initializer.properties) {
        if (ts.isPropertyAssignment(property) && (ts.isStringLiteral(property.name) || ts.isIdentifier(property.name))) {
          found.push(property.name.text);
        }
      }
    }
    ts.forEachChild(node, visit);
  };
  visit(source);
  return found;
}

// The fixture files whose parsed content equals a served body, by name.
function fixtureNamesOf(body: unknown): string {
  const names = readdirSync(FIXTURES)
    .filter((name) => name.endsWith(".json"))
    .sort()
    .filter((name) => isDeepStrictEqual(JSON.parse(readFileSync(new URL(name, FIXTURES), "utf8")), body));
  return names.length === 0 ? "(no fixture file)" : names.join(" or ");
}

// The value of each field of a served profile, by field name.
function profileValues(answer: TransportResult): Body {
  const body = answer.kind === "response" && answer.httpStatus === 200 ? answer.body : undefined;
  const result = isObject(body) ? body["result"] : undefined;
  const fields = isObject(result) ? result["fields"] : undefined;
  const values: Record<string, unknown> = {};
  for (const field of Array.isArray(fields) ? fields : []) {
    const name: unknown = isObject(field) ? field["name"] : undefined;
    if (isObject(field) && typeof name === "string") {
      values[name] = field["value"];
    }
  }
  return values;
}

// Every profile and scenario through the transport: the compared pairs, and the names left out with their reason.
async function resolvePairs(): Promise<{ pairs: Pair[]; leftOut: string[] }> {
  const names = [...profileIdentifiers(), ...Object.keys(FIXTURE_SCENARIOS)];
  const answers = await Promise.all(names.map(async (name) => {
    const segment = encodeURIComponent(name);
    const [assessment, whatif, profile] = await Promise.all([
      fixtureRequest("GET", `/applications/${segment}/assessment`),
      fixtureRequest("POST", `/applications/${segment}/whatif`),
      fixtureRequest("GET", `/applications/${segment}`),
    ]);
    return { name, assessment, whatif, profile };
  }));
  const pairs: Pair[] = [];
  const leftOut: string[] = [];
  for (const { name, assessment, whatif, profile } of answers) {
    const scenario = Object.hasOwn(FIXTURE_SCENARIOS, name) ? FIXTURE_SCENARIOS[name] : undefined;
    if (scenario?.overrides.assessment !== undefined) {
      leftOut.push(`${name} (a fault in place of the assessment)`);
      continue;
    }
    const assessmentBody = assessment.kind === "response" && assessment.httpStatus === 200 ? assessment.body : undefined;
    const result = isObject(assessmentBody) ? assessmentBody["result"] : undefined;
    if (!isObject(result)) {
      leftOut.push(`${name} (no assessment result)`);
      continue;
    }
    const whatifBody = whatif.kind === "response" && whatif.httpStatus === 200 ? whatif.body : undefined;
    const whatifResult = isObject(whatifBody) ? whatifBody["result"] : undefined;
    const difference = isObject(whatifResult) && whatifResult["status"] === "evaluated" ? whatifResult["difference"] : undefined;
    if (!isObject(difference) || !isObject(whatifBody)) {
      leftOut.push(`${name} (no evaluated What-if answer)`);
      continue;
    }
    pairs.push({
      name,
      assessmentFile: fixtureNamesOf(assessmentBody),
      whatifFile: fixtureNamesOf(whatifBody),
      result,
      difference,
      whatif: whatifBody,
      profile: profileValues(profile),
    });
  }
  return { pairs, leftOut };
}

function rangeOf(value: unknown): Range | undefined {
  const low: unknown = isObject(value) ? value["low"] : undefined;
  const high: unknown = isObject(value) ? value["high"] : undefined;
  return isNumber(low) && isNumber(high) ? { low, high } : undefined;
}

// The hard and warning ranges of each editable field and the cross-field rules, as the rules route serves them.
async function resolveRules(): Promise<Rules> {
  const answer = await fixtureRequest("GET", "/whatif/rules");
  const body = answer.kind === "response" ? answer.body : undefined;
  const result: Body = isObject(body) && isObject(body["result"]) ? body["result"] : {};
  const hard = new Map<string, Range>();
  const warning = new Map<string, Range>();
  const fields: unknown = result["editable_fields"];
  for (const field of Array.isArray(fields) ? fields : []) {
    const name: unknown = isObject(field) ? field["name"] : undefined;
    if (isObject(field) && typeof name === "string") {
      const hardRange = rangeOf(field["hard_range"]);
      const warningRange = rangeOf(field["warning_range"]);
      if (hardRange !== undefined) {
        hard.set(name, hardRange);
      }
      if (warningRange !== undefined) {
        warning.set(name, warningRange);
      }
    }
  }
  const rules: unknown = result["cross_field_rules"];
  const cross = (Array.isArray(rules) ? rules : []).flatMap((rule: unknown) => {
    const code: unknown = isObject(rule) ? rule["code"] : undefined;
    const edited: unknown = isObject(rule) ? rule["edited_field"] : undefined;
    const base: unknown = isObject(rule) ? rule["base_field"] : undefined;
    return typeof code === "string" && typeof edited === "string" && typeof base === "string" ? [{ code, edited, base }] : [];
  });
  return { hard, warning, cross };
}

function label(pair: Pair): string {
  return `${pair.assessmentFile} / ${pair.whatifFile} (${pair.name})`;
}

function sideOf(pair: Pair, side: (typeof SIDES)[number]): Body {
  const found = pair.difference[side];
  return isObject(found) ? found : {};
}

// The warning records of the envelope list and of the result list, each list named.
function warningLists(pair: Pair): Array<[string, Body[]]> {
  const result = pair.whatif["result"];
  const lists: Array<[string, unknown]> = [["warnings", pair.whatif["warnings"]], ["result.warnings", isObject(result) ? result["warnings"] : undefined]];
  return lists.map(([name, list]) => [name, (Array.isArray(list) ? list : []).filter(isObject)]);
}

function missingIncome(value: unknown): boolean {
  return !(isNumber(value) && Number.isFinite(value) && value > 0);
}

// Each pair whose base side differs from its assessment, as "assessment file / What-if file (name): fields".
export function baseProblems(pairs: readonly Pair[]): string[] {
  const problems: string[] = [];
  for (const pair of pairs) {
    const base: Body = isObject(pair.difference["base"]) ? pair.difference["base"] : {};
    const fields: string[] = BASE_FIELDS.filter((field) => !(Object.hasOwn(base, field) && Object.hasOwn(pair.result, field)
      && isDeepStrictEqual(base[field], pair.result[field])));
    const edited: Body = isObject(pair.difference["edited_field_points"]) ? pair.difference["edited_field_points"] : {};
    const editable: unknown[] = Array.isArray(pair.result["editable_points"]) ? (pair.result["editable_points"] as unknown[]) : [];
    for (const [field, points] of Object.entries(edited)) {
      const entry = editable.find((item) => isObject(item) && item["field"] === field);
      if (!isObject(entry) || !isObject(points) || !isDeepStrictEqual(entry["points"], points["base"])) {
        fields.push(`edited_field_points.${field}.base`);
      }
    }
    if (fields.length > 0) {
      problems.push(`${pair.assessmentFile} / ${pair.whatifFile} (${pair.name}): ${fields.join(", ")}`);
    }
  }
  return problems;
}

// Part 2: the limit flags, limits, limit-excluded warning and limit change of each pair against its incomes.
export function limitProblems(pairs: readonly Pair[]): string[] {
  const problems: string[] = [];
  for (const pair of pairs) {
    const typedIncome = typedFor(pair.name).find((entry) => entry.field === INCOME_FIELD);
    const income = { base: pair.profile[INCOME_FIELD], scenario: typedIncome === undefined ? pair.profile[INCOME_FIELD] : typedIncome.value };
    const fields: string[] = [];
    let flagged = false;
    for (const name of SIDES) {
      const side = sideOf(pair, name);
      const expected = missingIncome(income[name]);
      flagged = flagged || expected;
      if (side["limit_excluded"] !== expected) {
        fields.push(`${name}.limit_excluded`);
      }
      if (expected && side["limit"] !== null) {
        fields.push(`${name}.limit`);
      }
    }
    for (const [list, records] of warningLists(pair)) {
      if (records.some((record) => record["code"] === LIMIT_CODE) !== flagged) {
        fields.push(`${list}: ${LIMIT_CODE}`);
      }
    }
    const change = pair.difference["limit_change"];
    const baseLimit = sideOf(pair, "base")["limit"];
    const scenarioLimit = sideOf(pair, "scenario")["limit"];
    if (flagged ? change !== null : !(isNumber(baseLimit) && isNumber(scenarioLimit) && close(change, scenarioLimit - baseLimit))) {
      fields.push("limit_change");
    }
    if (fields.length > 0) {
      problems.push(`${label(pair)}: part 2: ${fields.join(", ")}`);
    }
  }
  return problems;
}

// Part 3: the edited fields of each pair against the fields typed on its page.
export function editedProblems(pairs: readonly Pair[]): string[] {
  const problems: string[] = [];
  for (const pair of pairs.filter((item) => item.name !== NO_CHANGE)) {
    const typed = typedFor(pair.name).map((entry) => entry.field);
    const points = pair.difference["edited_field_points"];
    const edited = isObject(points) ? Object.keys(points) : [];
    if (!isDeepStrictEqual(edited, typed)) {
      problems.push(`${label(pair)}: part 3: edited ${edited.join(", ") || "no field"}, typed ${typed.join(", ") || "no field"}`);
    }
  }
  return problems;
}

function listed(values: readonly string[]): string {
  return values.length === 0 ? "none" : values.join(", ");
}

// Part 4: the warning-range, cross-field and score-clipped warnings of each pair against their conditions.
export function warningProblems(pairs: readonly Pair[], rules: Rules): string[] {
  const problems: string[] = [];
  const known = new Set<string>([RANGE_CODE, CLIPPED_CODE, LIMIT_CODE, ...UNCHECKED_CODES, ...rules.cross.map((rule) => rule.code)]);
  for (const pair of pairs.filter((item) => item.name !== NO_CHANGE)) {
    const typed: readonly TypedEntry[] = typedFor(pair.name);
    const outside = typed.filter((entry) => {
      const range = rules.warning.get(entry.field);
      return range !== undefined && (entry.value < range.low || entry.value > range.high);
    }).map((entry) => entry.field).sort();
    const crossing = rules.cross.filter((rule) => {
      const entry = typed.find((item) => item.field === rule.edited);
      const base = pair.profile[rule.base];
      return entry !== undefined && isNumber(base) && entry.value > base;
    }).map((rule) => rule.code).sort();
    const clipped = SIDES.filter((name) => sideOf(pair, name)["clipped"] === true).map(String).sort();
    const fields: string[] = [];
    for (const [list, records] of warningLists(pair)) {
      const range = records.filter((record) => record["code"] === RANGE_CODE).map((record) => String(record["field"])).sort();
      if (!isDeepStrictEqual(range, outside)) {
        fields.push(`${list}: ${RANGE_CODE} on ${listed(range)}, expected on ${listed(outside)}`);
      }
      const cross = records.map((record) => String(record["code"])).filter((code) => rules.cross.some((rule) => rule.code === code)).sort();
      if (!isDeepStrictEqual(cross, crossing)) {
        fields.push(`${list}: cross-field ${listed(cross)}, expected ${listed(crossing)}`);
      }
      const sides = records.filter((record) => record["code"] === CLIPPED_CODE).map((record) => String(record["side"])).sort();
      if (!isDeepStrictEqual(sides, clipped)) {
        fields.push(`${list}: ${CLIPPED_CODE} on ${listed(sides)}, expected on ${listed(clipped)}`);
      }
      const unknown = records.map((record) => String(record["code"])).filter((code) => !known.has(code));
      if (unknown.length > 0) {
        fields.push(`${list}: unknown ${unknown.join(", ")}`);
      }
    }
    if (fields.length > 0) {
      problems.push(`${label(pair)}: part 4: ${fields.join("; ")}`);
    }
  }
  return problems;
}

function features(side: Body): string[] {
  const codes = side["reason_codes"];
  return (Array.isArray(codes) ? codes : []).flatMap((code: unknown) => {
    const feature: unknown = isObject(code) ? code["feature"] : undefined;
    return typeof feature === "string" ? [feature] : [];
  });
}

// Part 5: the changes, the grade flag, the reason-code lists and each edited field's change against the two sides.
export function differenceProblems(pairs: readonly Pair[]): string[] {
  const problems: string[] = [];
  for (const pair of pairs) {
    const base = sideOf(pair, "base");
    const scenario = sideOf(pair, "scenario");
    const fields: string[] = [];
    for (const [change, value] of [["score_change", "score"], ["shown_score_change", "shown_score"]] as const) {
      const before = base[value];
      const after = scenario[value];
      if (!(isNumber(before) && isNumber(after) && close(pair.difference[change], after - before))) {
        fields.push(change);
      }
    }
    if (pair.difference["grade_changed"] !== (base["grade"] !== scenario["grade"])) {
      fields.push("grade_changed");
    }
    const before = features(base);
    const after = features(scenario);
    const lists = isObject(pair.difference["reason_codes"]) ? pair.difference["reason_codes"] : {};
    const expected: ReadonlyArray<[string, string[]]> = [
      ["added", after.filter((feature) => !before.includes(feature))],
      ["removed", before.filter((feature) => !after.includes(feature))],
      ["kept", after.filter((feature) => before.includes(feature))],
    ];
    for (const [list, wanted] of expected) {
      if (!isDeepStrictEqual(lists[list], wanted)) {
        fields.push(`reason_codes.${list}`);
      }
    }
    const edited = isObject(pair.difference["edited_field_points"]) ? pair.difference["edited_field_points"] : {};
    for (const [field, points] of Object.entries(edited)) {
      const from: unknown = isObject(points) ? points["base"] : undefined;
      const to: unknown = isObject(points) ? points["scenario"] : undefined;
      const change: unknown = isObject(points) ? points["change"] : undefined;
      const holds = from === null || to === null ? change === null : isNumber(from) && isNumber(to) && close(change, to - from);
      if (!holds) {
        fields.push(`edited_field_points.${field}.change`);
      }
    }
    if (fields.length > 0) {
      problems.push(`${label(pair)}: part 5: ${fields.join(", ")}`);
    }
  }
  return problems;
}

// The parts that find a problem in the pairs.
function partsCaught(pairs: readonly Pair[], rules: Rules): number[] {
  const found: Array<[number, string[]]> = [
    [1, baseProblems(pairs)],
    [2, limitProblems(pairs)],
    [3, editedProblems(pairs)],
    [4, warningProblems(pairs, rules)],
    [5, differenceProblems(pairs)],
  ];
  return found.filter(([, problems]) => problems.length > 0).map(([part]) => part);
}

// The real mh-01 pair, which every part finds clean.
async function realPair(): Promise<{ pair: Pair; rules: Rules }> {
  const [{ pairs }, rules] = await Promise.all([resolvePairs(), resolveRules()]);
  const real = pairs.filter((pair) => pair.name === "mh-01");
  expect(real).toHaveLength(1);
  const pair = real[0] as Pair;
  expect(partsCaught([pair], rules)).toEqual([]);
  return { pair, rules };
}

describe("the base side of each evaluated What-if answer", () => {
  it("equals the assessment served for the same profile, field by field", async () => {
    const { pairs, leftOut } = await resolvePairs();
    const context = `compared: ${pairs.map((pair) => pair.name).join(", ")}; left out: ${leftOut.join(", ")}`;
    expect(pairs.length, context).toBeGreaterThan(0);
    expect(baseProblems(pairs), context).toEqual([]);
  }, 20000);

  it("planted control: the real mh-01 pair with its base limit_excluded flipped in memory is caught", async () => {
    const { pairs } = await resolvePairs();
    const real = pairs.filter((pair) => pair.name === "mh-01");
    expect(real).toHaveLength(1);
    expect(baseProblems(real)).toEqual([]);
    const planted = real.map((pair) => {
      const base: Body = isObject(pair.difference["base"]) ? pair.difference["base"] : {};
      return { ...pair, difference: { ...pair.difference, base: { ...base, limit_excluded: !base["limit_excluded"] } } };
    });
    const found = baseProblems(planted);
    expect(found).toHaveLength(1);
    expect(found[0]).toContain("limit_excluded");
  }, 20000);
});

describe("each evaluated What-if answer against its incomes, typed values and sides", () => {
  it("flags a side limit-excluded exactly when its income is missing or not positive, with the warning and the limit change to match", async () => {
    const { pairs, leftOut } = await resolvePairs();
    expect(pairs.length).toBeGreaterThan(0);
    expect(limitProblems(pairs), `left out: ${leftOut.join(", ")}`).toEqual([]);
  }, 20000);

  it("lists as edited fields the fields typed on its page, in typed order", async () => {
    const { pairs } = await resolvePairs();
    expect(pairs.length).toBeGreaterThan(0);
    expect(editedProblems(pairs)).toEqual([]);
  }, 20000);

  it("serves each warning-range, cross-field and score-clipped warning exactly when its condition holds", async () => {
    const [{ pairs }, rules] = await Promise.all([resolvePairs(), resolveRules()]);
    expect(pairs.length).toBeGreaterThan(0);
    expect(rules.warning.size).toBeGreaterThan(0);
    expect(warningProblems(pairs, rules)).toEqual([]);
  }, 20000);

  it("holds changes, a grade flag, reason-code lists and edited-field changes that follow its two sides", async () => {
    const { pairs } = await resolvePairs();
    expect(pairs.length).toBeGreaterThan(0);
    expect(differenceProblems(pairs)).toEqual([]);
  }, 20000);

  it("has a pair for every page that types values of its own", async () => {
    const { pairs, leftOut } = await resolvePairs();
    const names = new Set(pairs.map((pair) => pair.name));
    expect(Object.keys(TYPED_SCENARIOS).filter((name) => !names.has(name)), `left out: ${leftOut.join(", ")}`).toEqual([]);
  }, 20000);

  it("reads each typed text as its value in its page language, inside its field's hard range", async () => {
    const rules = await resolveRules();
    const entries: Array<[string, TypedEntry]> = [
      ...DEFAULT_TYPED.map((entry): [string, TypedEntry] => ["default", entry]),
      ...Object.entries(TYPED_SCENARIOS).flatMap(([page, list]) => list.map((entry): [string, TypedEntry] => [page, entry])),
    ];
    expect(entries.length).toBeGreaterThan(1);
    const problems: string[] = [];
    for (const [page, entry] of entries) {
      for (const language of ["vi", "en"] as const) {
        if (JSON.stringify(readTypedValue(entry[language], language)) !== JSON.stringify({ kind: "number", value: entry.value })) {
          problems.push(`${page} ${entry.field} ${language}: the text does not read as its value`);
        }
      }
      const hard = rules.hard.get(entry.field);
      if (hard === undefined || entry.value < hard.low || entry.value > hard.high) {
        problems.push(`${page} ${entry.field}: outside the hard range`);
      }
    }
    expect(problems).toEqual([]);
  }, 20000);

  it("planted control: the real mh-01 pair with its scenario flagged limit-excluded is caught by part 2 only", async () => {
    const { pair, rules } = await realPair();
    const scenario = sideOf(pair, "scenario");
    const planted: Pair = { ...pair, difference: { ...pair.difference, scenario: { ...scenario, limit_excluded: true } } };
    expect(partsCaught([planted], rules)).toEqual([2]);
  }, 20000);

  it("planted control: the real mh-01 pair with an edited field that was not typed is caught by part 3 only", async () => {
    const { pair, rules } = await realPair();
    const editable: unknown[] = Array.isArray(pair.result["editable_points"]) ? (pair.result["editable_points"] as unknown[]) : [];
    const other = editable.find((item) => isObject(item) && item["field"] !== INCOME_FIELD);
    expect(isObject(other)).toBe(true);
    const field = isObject(other) ? String(other["field"]) : "";
    const points: unknown = isObject(other) ? other["points"] : null;
    const edited: Body = isObject(pair.difference["edited_field_points"]) ? pair.difference["edited_field_points"] : {};
    const planted: Pair = {
      ...pair,
      difference: { ...pair.difference, edited_field_points: { ...edited, [field]: { base: points, scenario: points, change: points === null ? null : 0 } } },
    };
    expect(partsCaught([planted], rules)).toEqual([3]);
  }, 20000);

  it("planted control: the real mh-01 pair with a warning-range record for an income inside its range is caught by part 4 only", async () => {
    const { pair, rules } = await realPair();
    const record = { code: RANGE_CODE, field: INCOME_FIELD, side: null };
    const result: Body = isObject(pair.whatif["result"]) ? pair.whatif["result"] : {};
    const add = (list: unknown): unknown[] => [...(Array.isArray(list) ? list : []), record];
    const planted: Pair = {
      ...pair,
      whatif: { ...pair.whatif, warnings: add(pair.whatif["warnings"]), result: { ...result, warnings: add(result["warnings"]) } },
    };
    expect(partsCaught([planted], rules)).toEqual([4]);
  }, 20000);

  it("planted control: the real mh-01 pair with its shown score change raised by one unit is caught by part 5 only", async () => {
    const { pair, rules } = await realPair();
    const change = pair.difference["shown_score_change"];
    const planted: Pair = { ...pair, difference: { ...pair.difference, shown_score_change: (isNumber(change) ? change : 0) + 1 } };
    expect(partsCaught([planted], rules)).toEqual([5]);
  }, 20000);
});
