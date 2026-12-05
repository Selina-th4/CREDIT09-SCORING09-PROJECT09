import { readFileSync } from "node:fs";
import { join } from "node:path";

import { type APIRequestContext, type APIResponse, expect, type Page, test } from "@playwright/test";

import type {
  ApplicationResult,
  ApplicationsResult,
  AssessmentResult,
  CodeEntry,
  EditableFieldRule,
  RulesResult,
} from "../../src/lib/api-types";
import { FALLBACK_SENTENCE, OWN_SENTENCES, sentenceFor } from "../../src/lib/copy";
import { checkEnvelope } from "../../src/lib/envelope";
import { formatNumber, formatPoints, formatScore, formatSignedPoints } from "../../src/lib/format";
import { gotoLoaded } from "./support/page-checks";

// The pass on the synthetic service: the shape of every body the screens read, the copy of the service code list,
// and the screens with no fixture behind them. Bodies stay in memory; a failure names only the endpoint, the API
// path and the rule broken, never a served value.

test.skip(process.env["CREDIT09_FIXTURE_MODE"] !== "off", "runs only against the synthetic service, with fixture mode off");

// Screen texts, written here by hand (never read from the copy module).
const SOURCE_SERVICE = "Nguồn: dịch vụ chấm điểm cục bộ";
const DEMO_BADGE = "Dữ liệu minh hoạ";
const BADGE = "Mô phỏng";
const FOOTER_STATEMENT =
  "Điểm, bậc và hạn mức trên đây là kết quả mô phỏng phục vụ nghiên cứu, không phải điểm tín dụng chính thức, không phải chính sách hay đề nghị cấp tín dụng.";
const WHATIF_STATEMENT =
  "Kết quả kịch bản là phản ứng mô phỏng của mô hình, không phải nguyên nhân. Hệ thống không khuyến nghị hành động nào.";
const NO_CHANGE_SENTENCE = "Kịch bản không thay đổi giá trị nào so với hồ sơ gốc; kết quả giống hồ sơ gốc.";
const REFUSED_NOTICE = "Chưa chạy được kịch bản. Vui lòng xem các lỗi dưới từng ô.";
const NO_SCENARIO_RESULT = "Chưa có kết quả kịch bản";
const OUTSIDE_COMMON = "nằm ngoài khoảng thường gặp";
const NOT_FOUND_HEADING = "Không tìm thấy hồ sơ";
const RESULT_HEADING = "Kết quả kịch bản";
const RUN_LABEL = "Chạy kịch bản";
const WATERFALL_HEADING = "Từ điểm khởi đầu tới điểm mô phỏng";
const LOADING_SENTENCE = "Đang tải kết quả hồ sơ…";
const EXPLANATION_HEADING = "Vì sao có kết quả này";
const CROSS_FIELD_SENTENCE =
  "Thu nhập minh hoạ đang lớn hơn Giá trị đối chiếu minh hoạ của hồ sơ. Vui lòng kiểm tra lại; đây là cảnh báo, không phải từ chối.";

// Invented values for the code sentences, as in the copy unit spec.
const VALUES = { field: "Thu nhập minh hoạ", base: "Giá trị đối chiếu minh hoạ", a: "1.000", b: "9.000.000", identifier: "mh-09" };

function apiBase(): string {
  const base = (process.env["CREDIT09_API_BASE"] ?? "").replace(/\/+$/, "");
  if (base === "") {
    throw new Error("the API base setting is not set");
  }
  return base;
}

function annotate(type: string, description: string): void {
  test.info().annotations.push({ type, description });
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

interface Answer {
  readonly status: number;
  readonly body: unknown;
}

// One call to the service, outside the interface; the body is kept in memory only.
async function service(request: APIRequestContext, method: "GET" | "POST", path: string): Promise<Answer> {
  let response: APIResponse;
  try {
    response = method === "GET"
      ? await request.get(`${apiBase()}${path}`, { failOnStatusCode: false })
      : await request.post(`${apiBase()}${path}`, {
        data: '{"edits":[]}',
        headers: { "content-type": "application/json" },
        failOnStatusCode: false,
      });
  } catch {
    throw new Error(`${method} ${path}: the service did not answer`);
  }
  let body: unknown = undefined;
  try {
    body = await response.json();
  } catch {
    body = undefined;
  }
  return { status: response.status(), body };
}

function resultOf<T>(answer: Answer, label: string): T {
  if (!isRecord(answer.body) || !isRecord(answer.body["result"])) {
    throw new Error(`${label}: no result in the body`);
  }
  return answer.body["result"] as T;
}

function idsOf(answer: Answer): string[] {
  return resultOf<ApplicationsResult>(answer, "GET /applications").applications.map((application) => application.id);
}

// Answer shapes written by hand: a kind, a nullable shape, a fixed set of strings, a list, a map keyed by name, or
// an object with named fields.
type Shape =
  | "any"
  | "string"
  | "number"
  | "integer"
  | "boolean"
  | "true"
  | { readonly nullable: Shape }
  | { readonly oneOf: readonly string[] }
  | { readonly list: Shape }
  | { readonly map: Shape }
  | { readonly object: Readonly<Record<string, Shape>> };

function kindHolds(value: unknown, kind: string): boolean {
  switch (kind) {
    case "any":
      return true;
    case "string":
      return typeof value === "string";
    case "number":
      return typeof value === "number" && Number.isFinite(value);
    case "integer":
      return typeof value === "number" && Number.isInteger(value);
    case "boolean":
      return typeof value === "boolean";
    default:
      return value === true;
  }
}

// A missing field or a wrong type is a problem; a key the shape does not hold is an extra (an added optional field
// is not breaking).
function shapeProblems(value: unknown, shape: Shape, path: string, problems: string[], extras: string[]): void {
  if (typeof shape === "string") {
    if (!kindHolds(value, shape)) {
      problems.push(`${path}: not ${shape}`);
    }
    return;
  }
  if ("nullable" in shape) {
    if (value !== null) {
      shapeProblems(value, shape.nullable, path, problems, extras);
    }
    return;
  }
  if ("oneOf" in shape) {
    if (typeof value !== "string" || !shape.oneOf.includes(value)) {
      problems.push(`${path}: not one of the allowed values`);
    }
    return;
  }
  if ("list" in shape) {
    if (!Array.isArray(value)) {
      problems.push(`${path}: not a list`);
      return;
    }
    value.forEach((item, index) => shapeProblems(item, shape.list, `${path}.${index}`, problems, extras));
    return;
  }
  if (!isRecord(value)) {
    problems.push(`${path}: not an object`);
    return;
  }
  if ("map" in shape) {
    for (const [key, item] of Object.entries(value)) {
      shapeProblems(item, shape.map, `${path}.${key}`, problems, extras);
    }
    return;
  }
  for (const [key, inner] of Object.entries(shape.object)) {
    if (!Object.hasOwn(value, key)) {
      problems.push(`${path}.${key}: missing`);
      continue;
    }
    shapeProblems(value[key], inner, `${path}.${key}`, problems, extras);
  }
  for (const key of Object.keys(value)) {
    if (!Object.hasOwn(shape.object, key)) {
      extras.push(`${path}.${key}`);
    }
  }
}

const LABEL_FIELDS: Readonly<Record<string, Shape>> = {
  label_en: "string",
  label_mark: { oneOf: ["official", "derived"] },
  label_vi: "string",
  label_vi_short: "string",
};

const CODE_RECORD: Shape = {
  object: { code: "string", field: { nullable: "string" }, side: { nullable: { oneOf: ["base", "scenario"] } } },
};

function envelopeShape(result: Shape, withStatement: boolean): Shape {
  const fields: Record<string, Shape> = {
    api_version: { oneOf: ["v1"] },
    simulated: "true",
    status: { oneOf: ["ready", "not-ready", "evaluated", "refused", "error"] },
    refusals: { list: CODE_RECORD },
    warnings: { list: CODE_RECORD },
    result,
  };
  if (withStatement) {
    fields["statement"] = "string";
  }
  return { object: fields };
}

// Points and the shown score are integer counts of units; every other number is any finite number.
const SIDE_FIELDS: Readonly<Record<string, Shape>> = {
  score: "number",
  shown_score: "integer",
  decimals: "integer",
  clipped: "boolean",
  approximate: "boolean",
  grade: "string",
  grade_info: { object: { code: "string", name_vi: "string", rank: "integer", count: "integer" } },
  limit: { nullable: "number" },
  limit_excluded: "boolean",
  reason_codes: {
    list: {
      object: {
        feature: "string",
        direction: { oneOf: ["raises risk", "lowers risk", "no effect"] },
        points: "integer",
        ...LABEL_FIELDS,
      },
    },
  },
};

type Endpoint = "applications" | "application" | "assessment" | "whatif" | "rules" | "codes";

const RANGE: Shape = { object: { low: "number", high: "number" } };

const SHAPES: Readonly<Record<Endpoint, Shape>> = {
  applications: envelopeShape({
    object: { applications: { list: { object: { id: "string", display_name: "string", synthetic: "boolean" } } } },
  }, false),
  application: envelopeShape({
    object: {
      id: "string",
      display_name: "string",
      synthetic: "boolean",
      fields: { list: { object: { name: "string", value: { nullable: "number" }, editable: "boolean", ...LABEL_FIELDS } } },
    },
  }, false),
  assessment: envelopeShape({
    object: {
      ...SIDE_FIELDS,
      start_points: "integer",
      other_points: { nullable: "integer" },
      editable_points: { list: { object: { field: "string", points: { nullable: "integer" }, ...LABEL_FIELDS } } },
    },
  }, true),
  whatif: envelopeShape({
    object: {
      status: { oneOf: ["evaluated", "refused"] },
      refusals: { list: CODE_RECORD },
      warnings: { list: CODE_RECORD },
      difference: {
        nullable: {
          object: {
            simulated: "true",
            statement: "string",
            base: { object: SIDE_FIELDS },
            scenario: { object: SIDE_FIELDS },
            score_change: "number",
            shown_score_change: "integer",
            grade_changed: "boolean",
            limit_change: { nullable: "number" },
            reason_codes: { object: { added: { list: "string" }, removed: { list: "string" }, kept: { list: "string" } } },
            edited_field_points: {
              map: { object: { base: { nullable: "integer" }, scenario: { nullable: "integer" }, change: { nullable: "integer" } } },
            },
          },
        },
      },
    },
  }, true),
  rules: envelopeShape({
    object: {
      editable_fields: {
        list: {
          object: {
            name: "string",
            ...LABEL_FIELDS,
            rule: { object: { integer: "boolean", sign: "string" } },
            hard_range: RANGE,
            warning_range: RANGE,
            levels: { nullable: { list: "any" } },
            range_codes: { list: { object: { code: "string", ends: { map: "number" } } } },
          },
        },
      },
      cross_field_rules: {
        list: { object: { name: "string", code: "string", edited_field: "string", base_field: "string" } },
      },
      never_editable: { list: { object: { class: "string", code: "string" } } },
    },
  }, false),
  codes: envelopeShape({
    object: {
      codes: {
        list: {
          object: {
            code: "string",
            class: "string",
            http_status: { nullable: "integer" },
            side: "string",
            test: "string",
            message_key: "string",
          },
        },
      },
    },
  }, false),
};

function decimalsProblems(value: unknown, path: string): string[] {
  if (Array.isArray(value)) {
    return value.flatMap((item, index) => decimalsProblems(item, `${path}.${index}`));
  }
  if (!isRecord(value)) {
    return [];
  }
  return Object.entries(value).flatMap(([key, item]) => (key === "decimals" && typeof item === "number" && item < 0
    ? [`${path}.${key}: below 0`]
    : decimalsProblems(item, `${path}.${key}`)));
}

function bodyProblems(endpoint: Endpoint, label: string, answer: Answer, extras: string[]): string[] {
  const problems: string[] = [];
  if (answer.status !== 200) {
    problems.push(`${label}: HTTP status is not 200`);
  }
  const check = checkEnvelope(answer.body);
  if (!check.ok) {
    problems.push(`${label}: envelope check refused (${check.reason})`);
  }
  shapeProblems(answer.body, SHAPES[endpoint], `${label} body`, problems, extras);
  const withStatement = endpoint === "assessment" || endpoint === "whatif";
  if (!withStatement && isRecord(answer.body) && Object.hasOwn(answer.body, "statement")) {
    problems.push(`${label} body.statement: present on an endpoint that serves none`);
  }
  problems.push(...decimalsProblems(answer.body, `${label} body`));
  return problems;
}

// Leakage needles, written here by hand; the two HTTP status needles count only as whole numbers that no served
// number formats to, because a served number may hold the same digits.
const TEXT_NEEDLES: readonly string[] = [
  "undefined", "null", "NaN", "Infinity", "[object Object]", "127.0.0.1", "localhost", ":8000", "http://",
  "https://", "Next.js", "This page could not be found", "Internal Server Error", "Error:", "Application error",
  "server-side exception",
];
const STATUS_NEEDLES: readonly string[] = ["404", "500"];

function leaksOn(text: string, served: ReadonlySet<string>): string[] {
  const tokens: readonly string[] = text.match(/\d[\d.,]*\d|\d/g) ?? [];
  return [
    ...TEXT_NEEDLES.filter((needle) => text.includes(needle)),
    ...STATUS_NEEDLES.filter((needle) => tokens.includes(needle) && !served.has(needle)),
  ];
}

function numbersIn(value: unknown): number[] {
  if (typeof value === "number") {
    return [value];
  }
  if (Array.isArray(value)) {
    return value.flatMap((item) => numbersIn(item));
  }
  return isRecord(value) ? Object.values(value).flatMap((item) => numbersIn(item)) : [];
}

function unsigned(text: string): string {
  return text.replace(/^[^0-9]+/, "");
}

// The screen digits of every number in the given bodies, read as a plain number and as a unit count.
function servedDigits(bodies: readonly unknown[], decimals: number): Set<string> {
  const texts = new Set<string>();
  for (const value of bodies.flatMap((body) => numbersIn(body))) {
    texts.add(unsigned(formatNumber(value)));
    if (Number.isInteger(value)) {
      texts.add(unsigned(formatScore({ units: value, decimals, approximate: false })));
    }
  }
  return texts;
}

interface ExpectedText {
  readonly path: string;
  readonly text: string;
}

function missingPaths(screen: string, expected: readonly ExpectedText[]): string[] {
  return expected.filter((item) => !screen.includes(item.text)).map((item) => item.path);
}

// Every served number the profile page prints: score, points, limit, base values, comparison values, range ends.
function expectedDigits(application: ApplicationResult, assessment: AssessmentResult, rules: RulesResult): ExpectedText[] {
  const decimals = assessment.decimals;
  const expected: ExpectedText[] = [
    {
      path: "assessment result.shown_score",
      text: formatScore({ units: assessment.shown_score, decimals, approximate: assessment.approximate }),
    },
    { path: "assessment result.start_points", text: formatPoints({ units: assessment.start_points, decimals }) },
  ];
  if (!assessment.limit_excluded && assessment.limit !== null) {
    expected.push({ path: "assessment result.limit", text: formatNumber(assessment.limit) });
  }
  if (assessment.other_points !== null) {
    expected.push({ path: "assessment result.other_points", text: formatPoints({ units: assessment.other_points, decimals }) });
  }
  assessment.reason_codes.forEach((reason, index) => {
    expected.push({
      path: `assessment result.reason_codes.${index}.points`,
      text: formatSignedPoints({ units: reason.points, decimals }),
    });
  });
  const baseFields = rules.cross_field_rules.map((rule) => rule.base_field);
  application.fields.forEach((field, index) => {
    if (field.value !== null && (field.editable || baseFields.includes(field.name))) {
      expected.push({ path: `application result.fields.${index}.value`, text: formatNumber(field.value) });
    }
  });
  rules.editable_fields.forEach((rule, index) => {
    for (const end of ["low", "high"] as const) {
      expected.push({ path: `rules result.editable_fields.${index}.warning_range.${end}`, text: formatNumber(rule.warning_range[end]) });
      expected.push({ path: `rules result.editable_fields.${index}.hard_range.${end}`, text: formatNumber(rule.hard_range[end]) });
    }
  });
  return expected;
}

// The checks every page on the service must pass: the source line, no fixture badge in the top bar, the footer
// statement, and nothing technical.
async function pageProblems(page: Page, label: string, served: ReadonlySet<string>): Promise<string[]> {
  const problems: string[] = [];
  const text = await page.locator("body").innerText();
  const header = await page.locator("header").first().innerText();
  const footer = await page.locator("footer").first().innerText();
  if (!header.includes(SOURCE_SERVICE)) {
    problems.push(`${label}: the source line does not name the local service`);
  }
  if (header.includes(DEMO_BADGE)) {
    problems.push(`${label}: the fixture badge is in the top bar`);
  }
  if (!footer.includes(FOOTER_STATEMENT)) {
    problems.push(`${label}: no footer statement`);
  }
  for (const needle of leaksOn(text, served)) {
    problems.push(`${label}: technical text "${needle}" on the screen`);
  }
  return problems;
}

async function layoutProblems(page: Page): Promise<string[]> {
  const found = await page.evaluate(() => {
    const root = document.documentElement;
    const cut = Array.from(document.querySelectorAll<HTMLElement>("body *"))
      .filter((element) => getComputedStyle(element).textOverflow === "ellipsis" && element.scrollWidth > element.clientWidth)
      .length;
    return { wider: root.scrollWidth > root.clientWidth, cut };
  });
  const problems: string[] = [];
  if (found.wider) {
    problems.push("the page is wider than the viewport");
  }
  if (found.cut > 0) {
    problems.push(`${found.cut} element(s) cut by an ellipsis`);
  }
  return problems;
}

function fixtureCodes(): string[] {
  const envelope = JSON.parse(readFileSync(join(process.cwd(), "fixtures", "codes.json"), "utf8")) as { result: { codes: CodeEntry[] } };
  return envelope.result.codes.map((entry) => entry.code);
}

function codesDifference(served: readonly string[], fixture: readonly string[]): string {
  const onlyServed = served.filter((code) => !fixture.includes(code));
  const onlyFixture = fixture.filter((code) => !served.includes(code));
  const common = served.filter((code) => fixture.includes(code));
  const commonInFixture = fixture.filter((code) => served.includes(code));
  const sameOrder = common.every((code, index) => commonInFixture[index] === code);
  return `only in the service: ${onlyServed.length === 0 ? "none" : onlyServed.join(", ")}; `
    + `only in the fixture: ${onlyFixture.length === 0 ? "none" : onlyFixture.join(", ")}; `
    + `order of the common codes: ${sameOrder ? "same" : "differs"}`;
}

function endOf(rule: EditableFieldRule, code: string, end: "low" | "high"): number | undefined {
  return rule.range_codes.find((item) => item.code === code)?.ends[end];
}

// Typed values written from the served range ends only: one below the accepted range, and one inside the accepted
// range and outside the common range when the two ranges leave a gap.
function runValues(rule: EditableFieldRule): { below: number | null; outsideCommon: number | null } {
  const hardLow = endOf(rule, "value-below-hard-range", "low");
  const hardHigh = endOf(rule, "value-above-hard-range", "high");
  const commonLow = endOf(rule, "value-outside-warning-range", "low");
  const commonHigh = endOf(rule, "value-outside-warning-range", "high");
  const below = hardLow === undefined ? null : hardLow - 1;
  if (hardLow !== undefined && commonLow !== undefined && hardLow < commonLow) {
    const middle = (hardLow + commonLow) / 2;
    return { below, outsideCommon: rule.rule.integer ? Math.floor(middle) : middle };
  }
  if (hardHigh !== undefined && commonHigh !== undefined && commonHigh < hardHigh) {
    const middle = (commonHigh + hardHigh) / 2;
    return { below, outsideCommon: rule.rule.integer ? Math.ceil(middle) : middle };
  }
  return { below, outsideCommon: null };
}

// Opens the profile, types the text (or nothing), runs, and returns the body of the proxy answer, kept in memory.
async function runOn(page: Page, path: string, rule: EditableFieldRule, typed: string | null): Promise<unknown> {
  await page.goto(path);
  if (typed !== null) {
    await page.getByLabel(rule.label_vi_short, { exact: true }).fill(typed);
  }
  const answered = page.waitForResponse((response) => response.url().includes("/kich-ban"), { timeout: 90000 });
  await page.getByRole("button", { name: RUN_LABEL }).click();
  const response = await answered;
  try {
    return await response.json();
  } catch {
    return undefined;
  }
}

async function shows(page: Page, text: string): Promise<boolean> {
  try {
    await page.getByText(text).first().waitFor({ state: "visible", timeout: 30000 });
    return true;
  } catch {
    return false;
  }
}

async function showsResult(page: Page): Promise<boolean> {
  try {
    await page.getByRole("heading", { name: RESULT_HEADING }).waitFor({ state: "visible", timeout: 30000 });
    return true;
  } catch {
    return false;
  }
}

// The profile page is loaded when the loading sentence is gone and the explanation panel heading is visible.
async function showsLoadedProfile(page: Page): Promise<boolean> {
  try {
    await page.getByText(LOADING_SENTENCE).first().waitFor({ state: "hidden", timeout: 30000 });
    await page.getByRole("heading", { name: EXPLANATION_HEADING }).waitFor({ state: "visible", timeout: 30000 });
    return true;
  } catch {
    return false;
  }
}

test("planted controls: each check of this pass catches a broken body or screen text", () => {
  const good = {
    api_version: "v1",
    simulated: true,
    status: "ready",
    refusals: [],
    warnings: [],
    result: { applications: [{ id: "mh-gia", display_name: "Hồ sơ giả", synthetic: true }] },
  };
  const problemsOf = (body: unknown, shape: Shape): string[] => {
    const problems: string[] = [];
    shapeProblems(body, shape, "body", problems, []);
    return problems;
  };
  expect(problemsOf(good, SHAPES.applications)).toEqual([]);
  const missing = { ...good, result: { applications: [{ id: "mh-gia", synthetic: true }] } };
  expect(problemsOf(missing, SHAPES.applications)).toEqual(["body.result.applications.0.display_name: missing"]);
  const wrongType = { ...good, result: { applications: [{ id: "mh-gia", display_name: "Hồ sơ giả", synthetic: "co" }] } };
  expect(problemsOf(wrongType, SHAPES.applications)).toEqual(["body.result.applications.0.synthetic: not boolean"]);
  // A unit count with a fraction, a missing statement, a statement where none is served, a negative decimals.
  expect(problemsOf(12.5, "integer")).toEqual(["body: not integer"]);
  expect(problemsOf(12, "integer")).toEqual([]);
  const withStatementShape = envelopeShape({ object: { applications: { list: "any" } } }, true);
  expect(problemsOf(good, withStatementShape)).toEqual(["body.statement: missing"]);
  expect(bodyProblems("applications", "GET /gia", { status: 200, body: { ...good, statement: "câu giả" } }, []))
    .toEqual(["GET /gia body.statement: present on an endpoint that serves none"]);
  expect(decimalsProblems({ result: { decimals: -1 } }, "body")).toEqual(["body.result.decimals: below 0"]);
  // Leakage: a status outside the served digits and a host are caught; served digits are not.
  expect(leaksOn("Lỗi 500 khi tải", new Set())).toEqual(["500"]);
  expect(leaksOn("Điểm 500", new Set(["500"]))).toEqual([]);
  expect(leaksOn("thường gặp 1.500.000,5", new Set())).toEqual([]);
  expect(leaksOn("tại http://gia", new Set())).toEqual(["http://"]);
  // Digits: a served text absent from the screen is reported by its path.
  expect(missingPaths("Điểm tín dụng mô phỏng 612,3", [{ path: "a", text: "612,3" }, { path: "b", text: "9.876.543,21" }]))
    .toEqual(["b"]);
});

test("every body the screens read from the synthetic service has the shape of the API contract", async ({ request }) => {
  test.setTimeout(180000);
  const problems: string[] = [];
  const extras: string[] = [];
  const list = await service(request, "GET", "/applications");
  problems.push(...bodyProblems("applications", "GET /applications", list, extras));
  const ids = idsOf(list);
  if (ids.length === 0) {
    problems.push("GET /applications: no profile served");
  }
  for (const id of ids) {
    const segment = `/applications/${encodeURIComponent(id)}`;
    problems.push(...bodyProblems("application", `GET ${segment}`, await service(request, "GET", segment), extras));
    problems.push(...bodyProblems("assessment", `GET ${segment}/assessment`, await service(request, "GET", `${segment}/assessment`), extras));
    problems.push(...bodyProblems("whatif", `POST ${segment}/whatif`, await service(request, "POST", `${segment}/whatif`), extras));
  }
  problems.push(...bodyProblems("rules", "GET /whatif/rules", await service(request, "GET", "/whatif/rules"), extras));
  problems.push(...bodyProblems("codes", "GET /codes", await service(request, "GET", "/codes"), extras));
  annotate("extra-keys", extras.length === 0 ? "none" : extras.join("; "));
  expect(problems).toEqual([]);
});

test("every code of the service code list has its sentence, its class sentence or its state, never the fallback", async ({ request }) => {
  const codes = resultOf<{ codes: CodeEntry[] }>(await service(request, "GET", "/codes"), "GET /codes").codes;
  const rules = resultOf<RulesResult>(await service(request, "GET", "/whatif/rules"), "GET /whatif/rules");
  const crossCodes = rules.cross_field_rules.map((rule) => rule.code);
  const classOf = new Map(codes.map((entry) => [entry.code, entry.class]));
  // Planted control: a code absent from the list gets the fallback, never its text.
  const absent = sentenceFor({ code: "ma-chua-ho-tro-mh", field: null, side: null }, classOf.get("ma-chua-ho-tro-mh"), VALUES, crossCodes);
  expect(absent).toBe(FALLBACK_SENTENCE);
  const problems: string[] = [];
  const crossWithoutRule: string[] = [];
  for (const entry of codes) {
    // The code list serves the committed cross-field rule code, while a service on a synthetic world names its own
    // rule; such a code is a note, not a failure.
    if (entry.code.startsWith("cross-field-") && !crossCodes.includes(entry.code)) {
      crossWithoutRule.push(entry.code);
      continue;
    }
    const sentence = sentenceFor(
      { code: entry.code, field: null, side: entry.side === "none" ? null : "scenario" },
      classOf.get(entry.code),
      VALUES,
      crossCodes,
    );
    if (sentence === FALLBACK_SENTENCE) {
      problems.push(`${entry.code}: takes the fallback sentence`);
    }
    if (sentence.includes(entry.code) || sentence === "") {
      problems.push(`${entry.code}: no screen sentence of its own`);
    }
    if (entry.message_key !== entry.code) {
      problems.push(`${entry.code}: message key differs from the code`);
    }
  }
  // Every served cross-field rule code gets the cross-field sentence, whether the code list holds it or not.
  for (const code of crossCodes) {
    const sentence = sentenceFor({ code, field: null, side: null }, classOf.get(code), VALUES, crossCodes);
    if (sentence !== CROSS_FIELD_SENTENCE) {
      problems.push(`${code}: a served cross-field rule code does not get the cross-field sentence`);
    }
  }
  for (const key of Object.keys(OWN_SENTENCES)) {
    if (!classOf.has(key)) {
      problems.push(`${key}: copy key absent from the service code list`);
    }
  }
  annotate("cross-field-code-without-rule", crossWithoutRule.length === 0
    ? "none"
    : `${crossWithoutRule.join(", ")}: in the code list with no served cross-field rule (the code list serves the committed rule code; a synthetic world names its own rule)`);
  annotate("codes-difference", codesDifference(codes.map((entry) => entry.code), fixtureCodes()));
  expect(problems).toEqual([]);
});

test("the lookup page on the service names its source and lists every served profile", async ({ page, request }) => {
  const list = await service(request, "GET", "/applications");
  const applications = resultOf<ApplicationsResult>(list, "GET /applications").applications;
  await page.goto("/");
  const problems = await pageProblems(page, "/", servedDigits([list.body], 0));
  const items = await page.locator(".profile-list li").allInnerTexts();
  if (items.length !== applications.length) {
    problems.push("/: the list does not hold one item per served profile");
  }
  applications.forEach((application, index) => {
    const item = items[index] ?? "";
    if (!item.includes(application.display_name)) {
      problems.push(`/: item ${index} does not show its display name`);
    }
    if (application.synthetic && !item.includes(DEMO_BADGE)) {
      problems.push(`/: item ${index} has no Dữ liệu minh hoạ badge`);
    }
  });
  expect(problems).toEqual([]);
});

test("each served profile on the service shows its simulated marks, every served digit and nothing technical", async ({ page, request }) => {
  test.setTimeout(180000);
  const ids = idsOf(await service(request, "GET", "/applications"));
  const rulesAnswer = await service(request, "GET", "/whatif/rules");
  const rules = resultOf<RulesResult>(rulesAnswer, "GET /whatif/rules");
  const problems: string[] = [];
  for (const id of ids) {
    const segment = `/applications/${encodeURIComponent(id)}`;
    const applicationAnswer = await service(request, "GET", segment);
    const assessmentAnswer = await service(request, "GET", `${segment}/assessment`);
    const application = resultOf<ApplicationResult>(applicationAnswer, `GET ${segment}`);
    const assessment = resultOf<AssessmentResult>(assessmentAnswer, `GET ${segment}/assessment`);
    const label = `/ho-so/${id}`;
    await page.goto(`/ho-so/${encodeURIComponent(id)}`);
    if (!(await showsLoadedProfile(page))) {
      problems.push(`${label}: the loaded page did not appear`);
      continue;
    }
    const served = servedDigits([applicationAnswer.body, assessmentAnswer.body, rulesAnswer.body], assessment.decimals);
    problems.push(...await pageProblems(page, label, served));
    const text = await page.locator("body").innerText();
    if ((await page.getByText(BADGE, { exact: true }).count()) < 2) {
      problems.push(`${label}: fewer than two Mô phỏng badges`);
    }
    if (application.synthetic && !text.includes(DEMO_BADGE)) {
      problems.push(`${label}: no Dữ liệu minh hoạ badge`);
    }
    for (const path of missingPaths(text, expectedDigits(application, assessment, rules))) {
      problems.push(`${label}: ${path}: the served digits are not on the screen`);
    }
    problems.push(...(await layoutProblems(page)).map((problem) => `${label}: ${problem}`));
    // An editable field that is also a reason's feature, by plain string equality, has one waterfall row only.
    const pairs = assessment.editable_points.filter((entry) => assessment.reason_codes.some((reason) => reason.feature === entry.field));
    const rowLabels = await page.getByRole("list", { name: WATERFALL_HEADING }).locator("li > span:first-child").allTextContents();
    for (const entry of pairs) {
      if (rowLabels.filter((row) => row.trim() === entry.label_vi_short).length !== 1) {
        problems.push(`${label}: the waterfall row of ${entry.field} is not shown exactly once`);
      }
    }
    annotate("same-predictor-name", pairs.length === 0
      ? `${id}: no editable field equal to a reason feature`
      : `${id}: editable field equal to a reason feature: ${pairs.map((entry) => entry.field).join(", ")}`);
  }
  expect(problems).toEqual([]);
});

test("What-if runs on the service reach the no-change, refused-input and warning states", async ({ page, request }) => {
  test.setTimeout(300000);
  const listAnswer = await service(request, "GET", "/applications");
  const ids = idsOf(listAnswer);
  const rulesAnswer = await service(request, "GET", "/whatif/rules");
  const rules = resultOf<RulesResult>(rulesAnswer, "GET /whatif/rules");
  const rule = rules.editable_fields.find((item) => item.levels === null);
  if (rule === undefined) {
    throw new Error("GET /whatif/rules: no numeric editable field");
  }
  const values = runValues(rule);
  const problems: string[] = [];
  if (values.below === null) {
    problems.push("GET /whatif/rules: no lower end of the accepted range in range_codes");
  }
  if (values.outsideCommon === null) {
    annotate("common-range-gap", "no value lies inside the accepted range and outside the common range");
  }
  for (const id of ids) {
    const path = `/ho-so/${encodeURIComponent(id)}`;
    // The page also prints the profile and its assessment (the ledger and the waterfall), so their digits count as
    // served too, each unit count placed with the served decimals of that assessment.
    const segment = `/applications/${encodeURIComponent(id)}`;
    const applicationAnswer = await service(request, "GET", segment);
    const assessmentAnswer = await service(request, "GET", `${segment}/assessment`);
    const decimals = resultOf<AssessmentResult>(assessmentAnswer, `GET ${segment}/assessment`).decimals;
    const pageBodies = [applicationAnswer.body, assessmentAnswer.body, rulesAnswer.body];
    const nothing = await runOn(page, path, rule, null);
    if (!(await showsResult(page))) {
      problems.push(`${path}, nothing typed: no result heading`);
    } else {
      const text = await page.locator("body").innerText();
      if (!text.includes(NO_CHANGE_SENTENCE)) {
        problems.push(`${path}, nothing typed: no no-change sentence`);
      }
      if (!text.includes(WHATIF_STATEMENT)) {
        problems.push(`${path}, nothing typed: no What-if statement`);
      }
    }
    problems.push(...await pageProblems(page, `${path}, nothing typed`, servedDigits([nothing, ...pageBodies], decimals)));

    if (values.below !== null) {
      const refused = await runOn(page, path, rule, formatNumber(values.below));
      if (!(await shows(page, REFUSED_NOTICE))) {
        problems.push(`${path}, below the accepted range: no refused-input notice`);
      } else if (!(await page.locator("body").innerText()).includes(NO_SCENARIO_RESULT)) {
        problems.push(`${path}, below the accepted range: no "no result" line`);
      }
      problems.push(...await pageProblems(page, `${path}, below the accepted range`, servedDigits([refused, ...pageBodies], decimals)));
    }

    if (values.outsideCommon !== null) {
      const warned = await runOn(page, path, rule, formatNumber(values.outsideCommon));
      if (!(await showsResult(page))) {
        problems.push(`${path}, outside the common range: no result heading`);
      } else {
        const text = await page.locator("body").innerText();
        if (!text.includes(OUTSIDE_COMMON)) {
          problems.push(`${path}, outside the common range: no warning sentence`);
        }
        if (!text.includes(WHATIF_STATEMENT)) {
          problems.push(`${path}, outside the common range: no What-if statement`);
        }
      }
      problems.push(...await pageProblems(page, `${path}, outside the common range`, servedDigits([warned, ...pageBodies], decimals)));
    }
  }
  expect(problems).toEqual([]);
});

test("an unknown identifier on the service shows the not-found state", async ({ page, request }) => {
  const unknown = "khong-co-ho-so-tong-hop";
  const problems: string[] = [];
  const answer = await service(request, "GET", `/applications/${unknown}`);
  if (answer.status !== 404) {
    problems.push(`GET /applications/${unknown}: HTTP status is not 404`);
  }
  const check = checkEnvelope(answer.body);
  if (!check.ok || check.envelope.refusals[0]?.code !== "application-not-found") {
    problems.push(`GET /applications/${unknown}: the first refusal is not application-not-found`);
  }
  await gotoLoaded(page, `/ho-so/${unknown}`);
  if (!(await page.locator("body").innerText()).includes(NOT_FOUND_HEADING)) {
    problems.push(`/ho-so/${unknown}: no not-found heading`);
  }
  problems.push(...await pageProblems(page, `/ho-so/${unknown}`, new Set()));
  expect(problems).toEqual([]);
});
