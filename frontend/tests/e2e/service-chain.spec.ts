import { join } from "node:path";

import { type APIRequestContext, type APIResponse, expect, type Page, type Route, test } from "@playwright/test";

import type {
  ApplicationResult,
  ApplicationsResult,
  AssessmentResult,
  EditableFieldRule,
  RulesResult,
} from "../../src/lib/api-types";
import { formatNumber, formatPoints, formatScore, formatSignedPoints } from "../../src/lib/format";
import { gotoLoaded, phoneWidthProblems, waitForRunOutcome } from "./support/page-checks";

// The service chain: browser, interface server, proxy route and the synthetic service, with fixture mode off. Each check
// is its own test and starts with a planted control: the check run on a planted fault must report it (pure data, or the
// real chain with the answer changed in flight). Bodies stay in memory; a failure names only the endpoint, the API path
// and the rule broken, never a served value.

test.skip(process.env["CREDIT09_FIXTURE_MODE"] !== "off", "runs only against the synthetic service, with fixture mode off");

const COOKIE = "credit09-lang";
const SHOT_DIR = process.env["CREDIT09_QA_SHOT_DIR"] ?? "";
const PROXY_PATTERN = "**/api/ho-so/*/kich-ban";
const UNKNOWN_ID = "khong-co-ho-so-tong-hop";
const EMPTY_EDITS = "{\"edits\":[]}";

type Language = "vi" | "en";

interface Texts {
  readonly source: string;
  readonly fixtureSource: string;
  readonly loading: string;
  readonly explanation: string;
  readonly footer: string;
  readonly demoBadge: string;
  readonly badge: string;
  readonly run: string;
  readonly result: string;
  readonly refusedNotice: string;
  readonly noResult: string;
  readonly noChange: string;
  readonly outsideCommon: string;
  readonly whatifStatement: string;
  readonly notFound: string;
}

// Screen texts, written here by hand (never read from the copy module).
const TEXTS: Readonly<Record<Language, Texts>> = {
  vi: {
    source: "Nguồn: dịch vụ chấm điểm cục bộ",
    fixtureSource: "Nguồn: dữ liệu minh hoạ cố định",
    loading: "Đang tải kết quả hồ sơ…",
    explanation: "Vì sao có kết quả này",
    footer: "Điểm, bậc và hạn mức trên đây là kết quả mô phỏng phục vụ nghiên cứu, không phải điểm tín dụng chính thức, không phải chính sách hay đề nghị cấp tín dụng.",
    demoBadge: "Dữ liệu minh hoạ",
    badge: "Mô phỏng",
    run: "Chạy kịch bản",
    result: "Kết quả kịch bản",
    refusedNotice: "Chưa chạy được kịch bản. Vui lòng xem các lỗi dưới từng ô.",
    noResult: "Chưa có kết quả kịch bản",
    noChange: "Kịch bản không thay đổi giá trị nào so với hồ sơ gốc; kết quả giống hồ sơ gốc.",
    outsideCommon: "nằm ngoài khoảng thường gặp",
    whatifStatement: "Kết quả kịch bản là phản ứng mô phỏng của mô hình, không phải nguyên nhân. Hệ thống không khuyến nghị hành động nào.",
    notFound: "Không tìm thấy hồ sơ",
  },
  en: {
    source: "Source: local scoring service",
    fixtureSource: "Source: fixed illustrative data",
    loading: "Loading the profile result…",
    explanation: "Why this result",
    footer: "The score, grade and limit above are simulated results for research, not an official credit score, not a policy and not an offer of credit.",
    demoBadge: "Illustrative data",
    badge: "Simulated",
    run: "Run scenario",
    result: "Scenario result",
    refusedNotice: "The scenario could not run. Please see the message under each field.",
    noResult: "No scenario result yet",
    noChange: "The scenario changes no value of the base profile; the result is the same as the base profile.",
    outsideCommon: "outside the common range",
    whatifStatement: "A scenario result is a simulated response of the model, not a cause. The system recommends no action.",
    notFound: "Profile not found",
  },
};

const GRADE_NAMES_EN: Readonly<Record<string, string>> = {
  G7: "Very low risk",
  G6: "Low risk",
  G5: "Fairly low risk",
  G4: "Medium risk",
  G3: "Fairly high risk",
  G2: "High risk",
  G1: "Very high risk",
};

function apiBase(): string {
  const base = (process.env["CREDIT09_API_BASE"] ?? "").replace(/\/+$/, "");
  if (base === "") {
    throw new Error("the API base setting is not set");
  }
  return base;
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

interface Answer {
  readonly status: number;
  readonly body: unknown;
}

// One call to the service, outside the interface; the body is kept in memory only.
async function service(request: APIRequestContext, method: "GET" | "POST", path: string, data?: string): Promise<Answer> {
  let response: APIResponse;
  try {
    response = method === "GET"
      ? await request.get(`${apiBase()}${path}`, { failOnStatusCode: false })
      : await request.post(`${apiBase()}${path}`, {
        data: data ?? EMPTY_EDITS,
        headers: { "content-type": "application/json" },
        failOnStatusCode: false,
      });
  } catch {
    throw new Error(`${method} ${path}: the service did not answer`);
  }
  let body: unknown;
  try {
    body = await response.json();
  } catch {
    body = undefined;
  }
  return { status: response.status(), body };
}

// One call to the proxy route of the interface, outside the browser.
async function proxyPost(request: APIRequestContext, origin: string, id: string, data: string): Promise<unknown> {
  const response = await request.post(`${origin}/api/ho-so/${encodeURIComponent(id)}/kich-ban`, {
    data,
    headers: { "content-type": "application/json" },
    failOnStatusCode: false,
  });
  try {
    return await response.json();
  } catch {
    return undefined;
  }
}

function resultOf<T>(answer: Answer, label: string): T {
  if (!isRecord(answer.body) || !isRecord(answer.body["result"])) {
    throw new Error(`${label}: no result in the body`);
  }
  return answer.body["result"] as T;
}

interface Served {
  readonly ids: string[];
  readonly rules: RulesResult;
  readonly rule: EditableFieldRule;
}

async function loadServed(request: APIRequestContext): Promise<Served> {
  const list = await service(request, "GET", "/applications");
  const applications = resultOf<ApplicationsResult>(list, "GET /applications").applications;
  if (applications.length === 0) {
    throw new Error("GET /applications: no profile served");
  }
  const rules = resultOf<RulesResult>(await service(request, "GET", "/whatif/rules"), "GET /whatif/rules");
  const rule = rules.editable_fields.find((item) => item.levels === null);
  if (rule === undefined) {
    throw new Error("GET /whatif/rules: no numeric editable field");
  }
  return { ids: applications.map((application) => application.id), rules, rule };
}

function endOf(rule: EditableFieldRule, code: string, end: "low" | "high"): number | undefined {
  return rule.range_codes.find((item) => item.code === code)?.ends[end];
}

// A value below the accepted range that the sign rule still allows: the service checks the sign before the range, so for
// a positive-only field a value of zero or less would be refused for its sign and never reach the range check. One below
// the low end is used when it is positive; otherwise half the low end (a field without an integer rule), otherwise none.
function belowValue(rule: EditableFieldRule, hardLow: number | undefined): number | null {
  if (hardLow === undefined) {
    return null;
  }
  const step = hardLow - 1;
  if (rule.rule.sign !== "positive" || step > 0) {
    return step;
  }
  return hardLow > 0 && !rule.rule.integer ? hardLow / 2 : null;
}

// Values written from the served range ends only: one below the accepted range, one above it, and one inside the
// accepted range and outside the common range when the two ranges leave a gap.
function editValues(rule: EditableFieldRule): { below: number | null; above: number | null; outsideCommon: number | null } {
  const hardLow = endOf(rule, "value-below-hard-range", "low");
  const hardHigh = endOf(rule, "value-above-hard-range", "high");
  const commonLow = endOf(rule, "value-outside-warning-range", "low");
  const commonHigh = endOf(rule, "value-outside-warning-range", "high");
  const below = belowValue(rule, hardLow);
  const above = hardHigh === undefined ? null : hardHigh + 1;
  if (hardLow !== undefined && commonLow !== undefined && hardLow < commonLow) {
    const middle = (hardLow + commonLow) / 2;
    return { below, above, outsideCommon: rule.rule.integer ? Math.floor(middle) : middle };
  }
  if (hardHigh !== undefined && commonHigh !== undefined && commonHigh < hardHigh) {
    const middle = (commonHigh + hardHigh) / 2;
    return { below, above, outsideCommon: rule.rule.integer ? Math.ceil(middle) : middle };
  }
  return { below, above, outsideCommon: null };
}

type Screen = "no-change" | "refused" | "warning";

interface Typed {
  readonly name: string;
  readonly text: string | null;
  readonly screen: Screen;
}

// What is typed for the three outcomes of the What-if panel: nothing, a value below the accepted range, a value outside
// the common range.
function typedSet(rule: EditableFieldRule): Typed[] {
  const values = editValues(rule);
  const set: Typed[] = [{ name: "nothing typed", text: null, screen: "no-change" }];
  if (values.below === null) {
    throw new Error("GET /whatif/rules: no lower end of the accepted range in range_codes");
  }
  set.push({ name: "below the accepted range", text: formatNumber(values.below), screen: "refused" });
  if (values.outsideCommon !== null) {
    set.push({ name: "outside the common range", text: formatNumber(values.outsideCommon), screen: "warning" });
  }
  return set;
}

interface Chain {
  readonly sent: string;
  readonly answer: unknown;
}

// Opens the profile, types the text (or nothing), runs, and returns the request text the browser sent and the answer
// the browser received from the proxy route. With `alter`, the real answer is fetched, changed and handed on.
async function chainRun(
  page: Page,
  id: string,
  rule: EditableFieldRule,
  text: string | null,
  alter?: (answer: Record<string, unknown>) => void,
): Promise<Chain> {
  const handler = async (route: Route): Promise<void> => {
    const upstream = await route.fetch();
    const json: unknown = await upstream.json();
    if (alter !== undefined && isRecord(json)) {
      alter(json);
    }
    await route.fulfill({ status: upstream.status(), contentType: "application/json", body: JSON.stringify(json) });
  };
  if (alter !== undefined) {
    await page.route(PROXY_PATTERN, handler);
  }
  try {
    await page.goto(`/ho-so/${encodeURIComponent(id)}`);
    if (text !== null) {
      await page.getByLabel(rule.label_vi_short, { exact: true }).fill(text);
    }
    const answered = page.waitForResponse(
      (response) => response.url().includes("/kich-ban") && response.request().method() === "POST",
      { timeout: 90000 },
    );
    await page.getByRole("button", { name: TEXTS.vi.run }).click();
    const response = await answered;
    const sent = response.request().postData() ?? "";
    let answer: unknown;
    try {
      answer = await response.json();
    } catch {
      answer = undefined;
    }
    return { sent, answer };
  } finally {
    if (alter !== undefined) {
      await page.unroute(PROXY_PATTERN, handler);
    }
  }
}

// The paths at which two decoded bodies differ: a missing or added key, a different number (exactly, floats included) or
// string, a different list length. No value is returned.
function diffPaths(a: unknown, b: unknown, path: string): string[] {
  if (Array.isArray(a) && Array.isArray(b)) {
    const length = Math.max(a.length, b.length);
    return Array.from({ length }, (_, index) => (index >= a.length || index >= b.length
      ? [`${path}.${index}`]
      : diffPaths(a[index], b[index], `${path}.${index}`))).flat();
  }
  if (isRecord(a) && isRecord(b)) {
    const keys = new Set([...Object.keys(a), ...Object.keys(b)]);
    return [...keys].flatMap((key) => (!Object.hasOwn(a, key) || !Object.hasOwn(b, key)
      ? [`${path}.${key}`]
      : diffPaths(a[key], b[key], `${path}.${key}`)));
  }
  return Object.is(a, b) ? [] : [path];
}

// The proxy answer must be a response outcome whose status and body are the service's own for the same request.
function chainDifferences(answer: unknown, direct: Answer): string[] {
  if (!isRecord(answer) || answer["outcome"] !== "response") {
    return ["the proxy answer is not a response outcome"];
  }
  const status = answer["httpStatus"] === direct.status ? [] : ["httpStatus: differs from the service"];
  return [...status, ...diffPaths(answer["body"], direct.body, "body")];
}

// The smallest step up in magnitude of a finite double.
function nextAway(value: number): number {
  const view = new DataView(new ArrayBuffer(8));
  view.setFloat64(0, value);
  const low = (view.getUint32(4) + 1) >>> 0;
  if (low === 0) {
    view.setUint32(0, (view.getUint32(0) + 1) >>> 0);
  }
  view.setUint32(4, low);
  return view.getFloat64(0);
}

function alterFirst(value: unknown, matches: (item: unknown) => boolean, change: (item: unknown) => unknown): boolean {
  if (Array.isArray(value)) {
    for (let index = 0; index < value.length; index += 1) {
      if (matches(value[index])) {
        value[index] = change(value[index]);
        return true;
      }
      if (alterFirst(value[index], matches, change)) {
        return true;
      }
    }
    return false;
  }
  if (isRecord(value)) {
    for (const key of Object.keys(value)) {
      if (matches(value[key])) {
        value[key] = change(value[key]);
        return true;
      }
      if (alterFirst(value[key], matches, change)) {
        return true;
      }
    }
  }
  return false;
}

function isFloat(item: unknown): boolean {
  return typeof item === "number" && Number.isFinite(item) && !Number.isInteger(item);
}

// Changes the first non-integer number of the proxy body by one unit of its last place.
function nudgeFloat(answer: Record<string, unknown>): void {
  if (!alterFirst(answer["body"], isFloat, (item) => nextAway(item as number))) {
    throw new Error("the planted control found no float in the body to change");
  }
}

function changeString(answer: Record<string, unknown>): void {
  if (!alterFirst(answer["body"], (item) => typeof item === "string", (item) => `${item as string}x`)) {
    throw new Error("the planted control found no string in the body to change");
  }
}

// Every request the browser made: the interface origin only, no port 8000, no health path, and under /api only the
// What-if route.
function contactProblems(urls: readonly string[], origin: string): string[] {
  const problems = new Set<string>();
  for (const raw of urls) {
    if (raw.startsWith("data:") || raw.startsWith("blob:")) {
      continue;
    }
    const url = new URL(raw);
    if (url.origin !== origin) {
      problems.add("a request went to another origin than the interface");
    }
    if (url.port === "8000") {
      problems.add("a request went to port 8000");
    }
    if (url.pathname.endsWith("/health")) {
      problems.add("a request asked for a health path");
    }
    if (url.pathname.startsWith("/api/") && !/^\/api\/ho-so\/[^/]+\/kich-ban$/.test(url.pathname)) {
      problems.add("a request went to a path under /api that is not the What-if route");
    }
  }
  return [...problems];
}

function listProblems(items: readonly string[], names: readonly string[]): string[] {
  const problems: string[] = [];
  if (items.length !== names.length) {
    problems.push("the list does not hold one item per served profile");
  }
  names.forEach((name, index) => {
    if (!(items[index] ?? "").includes(name)) {
      problems.push(`item ${index} does not show its display name`);
    }
  });
  return problems;
}

function sourceProblems(header: string, language: Language): string[] {
  const problems: string[] = [];
  if (!header.includes(TEXTS[language].source)) {
    problems.push("the top bar does not name the local service");
  }
  if (header.includes(TEXTS[language].fixtureSource)) {
    problems.push("the top bar names the fixture source");
  }
  return problems;
}

async function setLanguage(page: Page, baseURL: string | undefined, language: Language): Promise<void> {
  await page.context().addCookies([{ name: COOKIE, value: language, url: baseURL ?? "" }]);
}

async function profileLoaded(page: Page, language: Language): Promise<boolean> {
  try {
    await page.getByText(TEXTS[language].loading).first().waitFor({ state: "hidden", timeout: 30000 });
    await page.getByRole("heading", { name: TEXTS[language].explanation }).waitFor({ state: "visible", timeout: 30000 });
    return true;
  } catch {
    return false;
  }
}

// Reads the page language's screen state after a run: the sentences of the state are on the screen.
async function screenProblems(page: Page, screen: Screen): Promise<string[]> {
  const texts = TEXTS.vi;
  try {
    await waitForRunOutcome(page, texts.result, 30000);
  } catch {
    return [`${screen}: the run showed no outcome`];
  }
  const body = await page.locator("body").innerText();
  const needed = screen === "refused"
    ? [texts.refusedNotice, texts.noResult]
    : screen === "no-change" ? [texts.noChange, texts.whatifStatement] : [texts.outsideCommon, texts.whatifStatement];
  return needed.flatMap((sentence, index) => (body.includes(sentence) ? [] : [`${screen}: sentence ${index} of the state is missing`]));
}

// Exact key sets of every body, written by hand from the API contract: an object holds exactly the named keys; null fits
// anywhere (a body that serves no result, a refused What-if difference).
type KeyShape =
  | "any"
  | { readonly object: Readonly<Record<string, KeyShape>> }
  | { readonly list: KeyShape }
  | { readonly map: KeyShape }
  | { readonly either: readonly KeyShape[] };

function keyed(names: readonly string[], nested: Readonly<Record<string, KeyShape>> = {}): KeyShape {
  const plain: Record<string, KeyShape> = {};
  for (const name of names) {
    plain[name] = "any";
  }
  return { object: { ...plain, ...nested } };
}

function keySetProblems(value: unknown, shape: KeyShape, path: string): string[] {
  if (shape === "any" || value === null) {
    return [];
  }
  if ("either" in shape) {
    return shape.either.some((option) => keySetProblems(value, option, path).length === 0) ? [] : [path];
  }
  if ("list" in shape) {
    return Array.isArray(value) ? value.flatMap((item, index) => keySetProblems(item, shape.list, `${path}.${index}`)) : [path];
  }
  if (!isRecord(value)) {
    return [path];
  }
  if ("map" in shape) {
    return Object.entries(value).flatMap(([key, item]) => keySetProblems(item, shape.map, `${path}.${key}`));
  }
  const names = Object.keys(shape.object);
  if (Object.keys(value).length !== names.length || !names.every((name) => Object.hasOwn(value, name))) {
    return [path];
  }
  return names.flatMap((name) => keySetProblems(value[name], shape.object[name] ?? "any", `${path}.${name}`));
}

const LABEL_KEYS = ["label_en", "label_mark", "label_vi", "label_vi_short"];
const CODE_RECORD = keyed(["code", "field", "side"]);
const SIDE_KEYS = ["score", "shown_score", "decimals", "clipped", "approximate", "grade", "limit", "limit_excluded"];
const SIDE_NESTED: Readonly<Record<string, KeyShape>> = {
  reason_codes: { list: keyed(["feature", "direction", "points", ...LABEL_KEYS]) },
  grade_info: keyed(["code", "name_vi", "rank", "count"]),
};
const RANGE = keyed(["low", "high"]);

function envelopeShape(result: KeyShape, withStatement: boolean): KeyShape {
  return keyed(["api_version", "simulated", "status", ...(withStatement ? ["statement"] : [])], {
    refusals: { list: CODE_RECORD },
    warnings: { list: CODE_RECORD },
    result,
  });
}

const BODY_SHAPES = {
  health: envelopeShape(keyed(["state", "commit"]), false),
  codes: envelopeShape(keyed([], { codes: { list: keyed(["code", "class", "http_status", "side", "message_key", "test"]) } }), false),
  applications: envelopeShape(keyed([], { applications: { list: keyed(["id", "display_name", "synthetic"]) } }), false),
  application: envelopeShape(keyed(["id", "display_name", "synthetic"], {
    fields: { list: keyed(["name", "value", "editable", ...LABEL_KEYS]) },
  }), false),
  assessment: envelopeShape(keyed([...SIDE_KEYS, "start_points", "other_points"], {
    ...SIDE_NESTED,
    editable_points: { list: keyed(["field", "points", ...LABEL_KEYS]) },
  }), true),
  whatif: envelopeShape(keyed(["status"], {
    refusals: { list: CODE_RECORD },
    warnings: { list: CODE_RECORD },
    difference: keyed(["simulated", "statement", "score_change", "shown_score_change", "grade_changed", "limit_change"], {
      base: keyed(SIDE_KEYS, SIDE_NESTED),
      scenario: keyed(SIDE_KEYS, SIDE_NESTED),
      reason_codes: keyed(["added", "removed", "kept"]),
      edited_field_points: { map: keyed(["base", "scenario", "change"]) },
    }),
  }), true),
  rules: envelopeShape(keyed([], {
    editable_fields: {
      list: keyed(["name", "levels", ...LABEL_KEYS], {
        rule: keyed(["integer", "sign"]),
        hard_range: RANGE,
        warning_range: RANGE,
        range_codes: { list: keyed(["code"], { ends: { either: [keyed(["low"]), keyed(["high"]), RANGE] } }) },
      }),
    },
    cross_field_rules: { list: keyed(["name", "code", "edited_field", "base_field"]) },
    never_editable: { list: keyed(["class", "code"]) },
  }), false),
  error: envelopeShape("any", false),
} as const;

// Needles of technical text, written here by hand. The two status needles count only as whole numbers that no served
// number prints as.
const TEXT_NEEDLES: readonly string[] = [
  "undefined", "null", "NaN", "Infinity", "[object Object]", "127.0.0.1", "localhost", ":8000", "http://", "https://",
  "Next.js", "This page could not be found", "Internal Server Error", "Error:", "Application error",
  "server-side exception", "Traceback", "File \"", ".py", "artifacts",
];
const STATUS_NEEDLES: readonly string[] = ["404", "500"];

function leaksOn(text: string, served: ReadonlySet<string>): string[] {
  const tokens: readonly string[] = text.match(/\d[\d.,]*\d|\d/g) ?? [];
  return [
    ...TEXT_NEEDLES.filter((needle) => text.includes(needle)),
    ...STATUS_NEEDLES.filter((needle) => tokens.includes(needle) && !served.has(needle)),
    ...(/[0-9a-f]{40}/.test(text) ? ["a 40-character hexadecimal string"] : []),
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

// The screen digits of every number in the bodies, read as a plain number and as a unit count.
function servedDigits(bodies: readonly unknown[], decimals: number): Set<string> {
  const texts = new Set<string>();
  for (const value of bodies.flatMap((body) => numbersIn(body))) {
    texts.add(formatNumber(value).replace(/^[^0-9]+/, ""));
    if (Number.isInteger(value)) {
      texts.add(formatScore({ units: value, decimals, approximate: false }).replace(/^[^0-9]+/, ""));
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

// The figures the profile page prints: score, points, limit, reason points and the values of the editable fields.
function expectedTexts(application: ApplicationResult, assessment: AssessmentResult): ExpectedText[] {
  const decimals = assessment.decimals;
  const expected: ExpectedText[] = [
    { path: "result.shown_score", text: formatScore({ units: assessment.shown_score, decimals, approximate: assessment.approximate }) },
    { path: "result.start_points", text: formatPoints({ units: assessment.start_points, decimals }) },
  ];
  if (!assessment.limit_excluded && assessment.limit !== null) {
    expected.push({ path: "result.limit", text: formatNumber(assessment.limit) });
  }
  if (assessment.other_points !== null) {
    expected.push({ path: "result.other_points", text: formatPoints({ units: assessment.other_points, decimals }) });
  }
  assessment.reason_codes.forEach((reason, index) => {
    expected.push({ path: `result.reason_codes.${index}.points`, text: formatSignedPoints({ units: reason.points, decimals }) });
  });
  application.fields.forEach((field, index) => {
    if (field.value !== null && field.editable) {
      expected.push({ path: `result.fields.${index}.value`, text: formatNumber(field.value) });
    }
  });
  return expected;
}

// The page text without the identifier the visitor typed: a not-found sentence repeats it by design, so a typed
// identifier that looks like a hash is not a leak.
function withoutEcho(text: string, echoed: string): string {
  return echoed === "" ? text : text.split(echoed).join(" ");
}

async function leakProblems(page: Page, label: string, served: ReadonlySet<string>, echoed = ""): Promise<string[]> {
  const text = withoutEcho(await page.locator("body").innerText(), echoed);
  return leaksOn(text, served).map((needle) => `${label}: technical text "${needle}" on the screen`);
}

interface ErrorCase {
  readonly label: string;
  readonly httpStatus: number;
  readonly status: string;
  readonly code: string;
}

// A code or field name of a refusal for a message; anything that is not a plain name is shown as a question mark.
function nameOf(value: unknown): string {
  return typeof value === "string" && /^[A-Za-z0-9_.-]{1,64}$/.test(value) ? value : "?";
}

// The refusals of a body as `code` or `code@field`, in the served order.
function refusalList(refusals: unknown): string {
  if (!Array.isArray(refusals)) {
    return "none";
  }
  return refusals.map((item) => (isRecord(item) && item["field"] !== null && item["field"] !== undefined
    ? `${nameOf(item["code"])}@${nameOf(item["field"])}`
    : nameOf(isRecord(item) ? item["code"] : undefined))).join(", ");
}

// A proxy answer for one error class: a response outcome with the expected status, envelope status and first refusal
// code, and the body the service gave for the same request.
function errorProblems(proxy: unknown, direct: Answer, expected: ErrorCase): string[] {
  const problems = chainDifferences(proxy, direct).map((path) => `${expected.label}: ${path}`);
  if (isRecord(proxy) && isRecord(proxy["body"])) {
    const body = proxy["body"];
    const refusals = body["refusals"];
    const first = Array.isArray(refusals) && isRecord(refusals[0]) ? refusals[0] : {};
    if (proxy["httpStatus"] !== expected.httpStatus) {
      problems.push(`${expected.label}: the HTTP status is not the expected one`);
    }
    if (body["status"] !== expected.status) {
      problems.push(`${expected.label}: the envelope status is not the expected one`);
    }
    if (first["code"] !== expected.code) {
      problems.push(`${expected.label}: the first refusal is not the expected code (expected ${expected.code}; refusals ${refusalList(refusals)})`);
    }
  }
  return problems;
}

test("planted controls and the contact of the browser: only the interface and the What-if route", async ({ page, request, baseURL }) => {
  test.setTimeout(240000);
  const origin = new URL(baseURL ?? "").origin;
  expect(contactProblems([`${origin}/`, `${origin}/api/ho-so/a/kich-ban`], origin)).toEqual([]);
  const planted = contactProblems(["http://127.0.0.1:8000/api/v1/applications", `${origin}/api/v1/health`], origin);
  expect(planted).toContain("a request went to port 8000");
  expect(planted).toContain("a request went to another origin than the interface");
  expect(planted).toContain("a request asked for a health path");
  expect(planted).toContain("a request went to a path under /api that is not the What-if route");
  const served = await loadServed(request);
  const urls: string[] = [];
  page.on("request", (item) => urls.push(item.url()));
  await page.goto("/");
  for (const id of served.ids) {
    await gotoLoaded(page, `/ho-so/${encodeURIComponent(id)}`);
  }
  await chainRun(page, served.ids[0] ?? "", served.rule, null);
  expect(urls.length).toBeGreaterThan(0);
  expect(contactProblems(urls, origin)).toEqual([]);
});

test("the lookup page lists exactly the served profiles and each profile page loads", async ({ page, request }) => {
  test.setTimeout(180000);
  expect(listProblems(["A", "B"], ["A", "B", "C"])).toEqual([
    "the list does not hold one item per served profile",
    "item 2 does not show its display name",
  ]);
  expect(listProblems(["A", "B"], ["A", "B"])).toEqual([]);
  const list = await service(request, "GET", "/applications");
  const applications = resultOf<ApplicationsResult>(list, "GET /applications").applications;
  await page.goto("/");
  const items = await page.locator(".profile-list li").allInnerTexts();
  const problems = listProblems(items, applications.map((application) => application.display_name));
  for (const application of applications) {
    await page.goto(`/ho-so/${encodeURIComponent(application.id)}`);
    if (!(await profileLoaded(page, "vi"))) {
      problems.push(`/ho-so/${application.id}: the loaded page did not appear`);
    }
  }
  expect(problems).toEqual([]);
});

test("the top bar names the local service and never the fixture source, in both languages", async ({ page, request, baseURL }) => {
  test.setTimeout(180000);
  expect(sourceProblems(TEXTS.vi.fixtureSource, "vi")).toEqual([
    "the top bar does not name the local service",
    "the top bar names the fixture source",
  ]);
  expect(sourceProblems(TEXTS.en.source, "en")).toEqual([]);
  expect(sourceProblems(TEXTS.vi.source, "en")).toEqual(["the top bar does not name the local service"]);
  const served = await loadServed(request);
  const problems: string[] = [];
  for (const language of ["vi", "en"] as const) {
    await setLanguage(page, baseURL, language);
    for (const path of ["/", ...served.ids.map((id) => `/ho-so/${encodeURIComponent(id)}`)]) {
      await page.goto(path);
      if (path !== "/" && !(await profileLoaded(page, language))) {
        problems.push(`${language} ${path}: the loaded page did not appear`);
        continue;
      }
      const header = await page.locator("header").first().innerText();
      problems.push(...sourceProblems(header, language).map((problem) => `${language} ${path}: ${problem}`));
    }
  }
  expect(problems).toEqual([]);
});

test("the figures the profile page prints equal those of the bodies fetched from the service", async ({ page, request }) => {
  test.setTimeout(180000);
  expect(missingPaths("Điểm tín dụng mô phỏng 612,3", [{ path: "a", text: "612,3" }, { path: "b", text: "9.876.543,21" }])).toEqual(["b"]);
  const served = await loadServed(request);
  const problems: string[] = [];
  for (const id of served.ids) {
    const segment = `/applications/${encodeURIComponent(id)}`;
    const application = resultOf<ApplicationResult>(await service(request, "GET", segment), `GET ${segment}`);
    const assessment = resultOf<AssessmentResult>(await service(request, "GET", `${segment}/assessment`), `GET ${segment}/assessment`);
    await page.goto(`/ho-so/${encodeURIComponent(id)}`);
    if (!(await profileLoaded(page, "vi"))) {
      problems.push(`/ho-so/${id}: the loaded page did not appear`);
      continue;
    }
    const text = await page.locator("body").innerText();
    const expected = expectedTexts(application, assessment);
    // The same expectation with one unit more on the shown score must be missing from the screen.
    const planted = expectedTexts(application, { ...assessment, shown_score: assessment.shown_score + 1 });
    expect(missingPaths(text, planted)).toContain("result.shown_score");
    problems.push(...missingPaths(text, expected).map((path) => `/ho-so/${id}: ${path}: the served figure is not on the screen`));
  }
  expect(problems).toEqual([]);
});

test("the What-if answer the browser receives from the proxy equals the service's own, key for key and number for number", async ({ page, request }) => {
  test.setTimeout(480000);
  const served = await loadServed(request);
  const first = served.ids[0] ?? "";
  // Pure controls: a missing key, an added key, a float one step up, a changed string.
  expect(diffPaths({ a: 1 }, { a: 1, b: 2 }, "body")).toEqual(["body.b"]);
  expect(diffPaths({ a: 1, b: 2 }, { a: 1 }, "body")).toEqual(["body.b"]);
  expect(diffPaths({ a: 0.1 }, { a: nextAway(0.1) }, "body")).toEqual(["body.a"]);
  expect(diffPaths({ a: "s" }, { a: "sx" }, "body")).toEqual(["body.a"]);
  expect(diffPaths({ a: [1, 2] }, { a: [1] }, "body")).toEqual(["body.a.1"]);
  // In-flight controls on the real chain: one float one step up, one string, the status.
  const sources: Array<[string, (answer: Record<string, unknown>) => void]> = [
    ["a float changed in flight", nudgeFloat],
    ["a string changed in flight", changeString],
    ["the status changed in flight", (answer) => { answer["httpStatus"] = 418; }],
  ];
  for (const [name, alter] of sources) {
    const chain = await chainRun(page, first, served.rule, null, alter);
    const direct = await service(request, "POST", `/applications/${encodeURIComponent(first)}/whatif`, chain.sent);
    expect(chainDifferences(chain.answer, direct), name).not.toEqual([]);
  }
  const problems: string[] = [];
  for (const id of served.ids) {
    for (const typed of typedSet(served.rule)) {
      const chain = await chainRun(page, id, served.rule, typed.text);
      const direct = await service(request, "POST", `/applications/${encodeURIComponent(id)}/whatif`, chain.sent);
      problems.push(...chainDifferences(chain.answer, direct).map((problem) => `${id}, ${typed.name}: ${problem}`));
    }
  }
  expect(problems).toEqual([]);
});

test("the three What-if outcomes reach their screen states through the proxy", async ({ page, request }) => {
  test.setTimeout(300000);
  const served = await loadServed(request);
  const first = served.ids[0] ?? "";
  const typedAll = typedSet(served.rule);
  const problems: string[] = [];
  let evaluated: unknown;
  for (const id of served.ids) {
    for (const typed of typedAll) {
      const chain = await chainRun(page, id, served.rule, typed.text);
      if (typed.screen === "no-change" && isRecord(chain.answer)) {
        evaluated = chain.answer["body"];
      }
      problems.push(...(await screenProblems(page, typed.screen)).map((problem) => `${id}, ${typed.name}: ${problem}`));
    }
  }
  expect(problems).toEqual([]);
  // In-flight control: the answer of the refused case is replaced by an evaluated body; the refused-input state must
  // then be reported as missing.
  const refused = typedAll.find((typed) => typed.screen === "refused");
  expect(evaluated).toBeDefined();
  await chainRun(page, first, served.rule, refused?.text ?? null, (answer) => {
    answer["httpStatus"] = 200;
    answer["body"] = evaluated;
  });
  expect(await screenProblems(page, "refused")).not.toEqual([]);
});

test("every body of every endpoint has exactly the key sets of the API contract", async ({ request }) => {
  test.setTimeout(240000);
  const served = await loadServed(request);
  const first = served.ids[0] ?? "";
  const problems: string[] = [];
  const check = (name: string, shape: KeyShape, answer: Answer, status: number): void => {
    if (answer.status !== status) {
      problems.push(`${name}: HTTP status is not ${status}`);
    }
    problems.push(...keySetProblems(answer.body, shape, name).map((path) => `${path}: key set differs`));
  };
  // Planted controls on a real assessment body: an extra key, an extra key in a reason code, a missing key.
  const segment = `/applications/${encodeURIComponent(first)}`;
  const real = await service(request, "GET", `${segment}/assessment`);
  const clone = (): Record<string, unknown> => JSON.parse(JSON.stringify(real.body)) as Record<string, unknown>;
  const withExtra = clone();
  (withExtra["result"] as Record<string, unknown>)["extra"] = 1;
  expect(keySetProblems(withExtra, BODY_SHAPES.assessment, "body")).toEqual(["body.result"]);
  const withReasonExtra = clone();
  const reasons = (withReasonExtra["result"] as Record<string, unknown>)["reason_codes"] as Array<Record<string, unknown>>;
  expect(reasons.length).toBeGreaterThan(0);
  (reasons[0] ?? {})["extra"] = 1;
  expect(keySetProblems(withReasonExtra, BODY_SHAPES.assessment, "body")).toEqual(["body.result.reason_codes.0"]);
  const withoutKey = clone();
  delete (withoutKey["result"] as Record<string, unknown>)["limit"];
  expect(keySetProblems(withoutKey, BODY_SHAPES.assessment, "body")).toEqual(["body.result"]);
  expect(keySetProblems(real.body, BODY_SHAPES.assessment, "body")).toEqual([]);
  // The service itself.
  check("GET /health", BODY_SHAPES.health, await service(request, "GET", "/health"), 200);
  check("GET /codes", BODY_SHAPES.codes, await service(request, "GET", "/codes"), 200);
  check("GET /applications", BODY_SHAPES.applications, await service(request, "GET", "/applications"), 200);
  check("GET /whatif/rules", BODY_SHAPES.rules, await service(request, "GET", "/whatif/rules"), 200);
  const values = editValues(served.rule);
  const edits = [values.below, values.above, values.outsideCommon, (served.rule.warning_range.low + served.rule.warning_range.high) / 2]
    .filter((value): value is number => value !== null);
  for (const id of served.ids) {
    const path = `/applications/${encodeURIComponent(id)}`;
    check(`GET ${path}`, BODY_SHAPES.application, await service(request, "GET", path), 200);
    check(`GET ${path}/assessment`, BODY_SHAPES.assessment, await service(request, "GET", `${path}/assessment`), 200);
    for (const rule of served.rules.editable_fields.filter((item) => item.levels === null)) {
      for (const value of [...edits, null]) {
        const body = JSON.stringify({ edits: value === null ? [] : [{ field: rule.name, value }] });
        const answer = await service(request, "POST", `${path}/whatif`, body);
        check(`POST ${path}/whatif`, BODY_SHAPES.whatif, answer, answer.status === 200 ? 200 : 422);
      }
    }
  }
  check(`POST ${segment}/whatif (an element that is not an object)`, BODY_SHAPES.whatif,
    await service(request, "POST", `${segment}/whatif`, "{\"edits\":[[\"x\",1]]}"), 422);
  check(`POST ${segment}/whatif (a body that is not JSON)`, BODY_SHAPES.error, await service(request, "POST", `${segment}/whatif`, "["), 400);
  check(`GET /applications/${UNKNOWN_ID}`, BODY_SHAPES.error, await service(request, "GET", `/applications/${UNKNOWN_ID}`), 404);
  check("GET /not-a-path", BODY_SHAPES.error, await service(request, "GET", "/not-a-path"), 404);
  expect(problems).toEqual([]);
});

test("the error classes the browser can reach come back through the proxy as the service gave them", async ({ page, request, baseURL }) => {
  test.setTimeout(240000);
  const origin = baseURL ?? "";
  const served = await loadServed(request);
  const first = served.ids[0] ?? "";
  const values = editValues(served.rule);
  // Pure controls: the value below the range stays allowed by the sign rule.
  const shaped = (low: number, sign: string, integer: boolean): EditableFieldRule => (
    { rule: { integer, sign }, range_codes: [{ code: "value-below-hard-range", ends: { low } }] } as unknown as EditableFieldRule);
  expect(editValues(shaped(10, "positive", false)).below).toBe(9);
  expect(editValues(shaped(1, "positive", false)).below).toBe(0.5);
  expect(editValues(shaped(0.5, "positive", false)).below).toBe(0.25);
  expect(editValues(shaped(1, "positive", true)).below).toBeNull();
  expect(editValues(shaped(0, "positive", false)).below).toBeNull();
  expect(editValues(shaped(-5, "positive", false)).below).toBeNull();
  expect(editValues(shaped(1, "any", false)).below).toBe(0);
  // Pure controls: the expected status or code changed by one is reported.
  const sample = { outcome: "response", httpStatus: 422, body: { status: "refused", refusals: [{ code: "c", field: null, side: null }] } };
  const same: Answer = { status: 422, body: sample.body };
  const expectedSample: ErrorCase = { label: "sample", httpStatus: 422, status: "refused", code: "c" };
  expect(errorProblems(sample, same, expectedSample)).toEqual([]);
  expect(errorProblems(sample, same, { ...expectedSample, httpStatus: 423 })).toEqual(["sample: the HTTP status is not the expected one"]);
  expect(errorProblems(sample, same, { ...expectedSample, code: "d" })).toEqual(["sample: the first refusal is not the expected code (expected d; refusals c)"]);
  const withField = { ...sample, body: { ...sample.body, refusals: [{ code: "x", field: "F_1", side: null }, { code: "y", field: null, side: null }] } };
  expect(errorProblems(withField, { status: 422, body: withField.body }, expectedSample))
    .toEqual(["sample: the first refusal is not the expected code (expected c; refusals x@F_1, y)"]);
  // The identifier a visitor typed is not a leak, a hash-like text next to it still is.
  const typed = "a".repeat(65);
  expect(leaksOn(`mã ${typed}`, new Set())).toEqual(["a 40-character hexadecimal string"]);
  expect(leaksOn(withoutEcho(`mã ${typed}. Vui lòng kiểm tra lại mã.`, typed), new Set())).toEqual([]);
  expect(leaksOn(withoutEcho(`mã ${typed} ${"b1".repeat(20)}`, typed), new Set())).toEqual(["a 40-character hexadecimal string"]);
  const cases: Array<{ id: string; data: string; expected: ErrorCase }> = [
    { id: UNKNOWN_ID, data: EMPTY_EDITS, expected: { label: "unknown identifier", httpStatus: 404, status: "error", code: "application-not-found" } },
    { id: first, data: "not json", expected: { label: "body that is not JSON", httpStatus: 400, status: "error", code: "request-malformed" } },
    { id: first, data: "{\"edits\":[[\"x\",1]]}", expected: { label: "element that is not an object", httpStatus: 422, status: "refused", code: "scenario-malformed" } },
  ];
  if (values.below !== null) {
    cases.push({
      id: first,
      data: JSON.stringify({ edits: [{ field: served.rule.name, value: values.below }] }),
      expected: { label: "refused input", httpStatus: 422, status: "refused", code: "value-below-hard-range" },
    });
  }
  const problems: string[] = [];
  for (const item of cases) {
    const proxy = await proxyPost(request, origin, item.id, item.data);
    const direct = await service(request, "POST", `/applications/${encodeURIComponent(item.id)}/whatif`, item.data);
    problems.push(...errorProblems(proxy, direct, item.expected));
  }
  // An identifier longer than 64 characters is refused by the proxy itself and shown as not found.
  const long = "a".repeat(65);
  const rejected = await proxyPost(request, origin, long, EMPTY_EDITS);
  if (!isRecord(rejected) || rejected["outcome"] !== "identifier-rejected") {
    problems.push("long identifier: the proxy did not refuse it itself");
  }
  for (const id of [UNKNOWN_ID, long]) {
    await gotoLoaded(page, `/ho-so/${id}`);
    const text = await page.locator("body").innerText();
    if (!text.includes(TEXTS.vi.notFound)) {
      problems.push(`/ho-so/${id.length > 20 ? "long identifier" : id}: no not-found heading`);
    }
    problems.push(...await leakProblems(page, `/ho-so/${id.length > 20 ? "long identifier" : id}`, new Set(), id));
  }
  expect(problems).toEqual([]);
});

test("no page or What-if outcome of the chain shows technical text", async ({ page, request }) => {
  test.setTimeout(480000);
  // Planted controls: each needle is found, a served number equal to a status needle is not.
  for (const needle of TEXT_NEEDLES) {
    expect(leaksOn(`Điểm ${needle} hồ sơ`, new Set()), needle).not.toEqual([]);
  }
  expect(leaksOn("Lỗi 500 khi tải", new Set())).toEqual(["500"]);
  expect(leaksOn("Điểm 500", new Set(["500"]))).toEqual([]);
  expect(leaksOn(`mã ${"a1".repeat(20)}`, new Set())).toEqual(["a 40-character hexadecimal string"]);
  const served = await loadServed(request);
  const problems: string[] = [];
  await page.goto("/");
  problems.push(...await leakProblems(page, "/", new Set()));
  for (const id of served.ids) {
    const segment = `/applications/${encodeURIComponent(id)}`;
    const applicationAnswer = await service(request, "GET", segment);
    const assessmentAnswer = await service(request, "GET", `${segment}/assessment`);
    const decimals = resultOf<AssessmentResult>(assessmentAnswer, `GET ${segment}/assessment`).decimals;
    const digits = servedDigits([applicationAnswer.body, assessmentAnswer.body], decimals);
    await page.goto(`/ho-so/${encodeURIComponent(id)}`);
    if (await profileLoaded(page, "vi")) {
      problems.push(...await leakProblems(page, `/ho-so/${id}`, digits));
    } else {
      problems.push(`/ho-so/${id}: the loaded page did not appear`);
    }
    for (const typed of typedSet(served.rule)) {
      const chain = await chainRun(page, id, served.rule, typed.text);
      problems.push(...(await screenProblems(page, typed.screen)).map((problem) => `${id}, ${typed.name}: ${problem}`));
      problems.push(...await leakProblems(page, `/ho-so/${id}, ${typed.name}`, servedDigits([digits, chain.answer], decimals)));
    }
  }
  expect(problems).toEqual([]);
});

interface EnglishPage {
  readonly header: string;
  readonly footer: string;
  readonly text: string;
  readonly lang: string | null;
  readonly badges: number;
  readonly descriptorInDocument: boolean;
}

const DESCRIPTOR_EN = "Simulated credit assessment";

// An English profile page: the product name, the source line, the badges, the footer statement, the explanation
// heading, the grade name for the served code, the document language, and no Vietnamese heading. At phone width (819 px
// and below) the top bar shows the brand only and hides the product descriptor by choice, so there the descriptor must
// be in the document but need not be visible; at desktop width it must be visible.
function englishProblems(found: EnglishPage, gradeCode: string, phone = false): string[] {
  const english = TEXTS.en;
  const problems: string[] = [];
  if (!found.text.includes("CREDIT09")) {
    problems.push("the brand CREDIT09 is not on the screen");
  }
  if (!found.descriptorInDocument) {
    problems.push("the English product descriptor is not in the document");
  } else if (!phone && !found.text.includes(DESCRIPTOR_EN)) {
    problems.push("the English product descriptor is in the document but not visible on the screen");
  }
  if (!found.header.includes(english.source)) {
    problems.push("the source line is not in English");
  }
  if (found.badges < 2) {
    problems.push("fewer than two Simulated badges");
  }
  if (!found.text.includes(english.demoBadge)) {
    problems.push("no Illustrative data badge");
  }
  if (!found.footer.includes(english.footer)) {
    problems.push("the footer statement is not in English");
  }
  if (!found.text.includes(english.explanation) || found.text.includes(TEXTS.vi.explanation)) {
    problems.push("the explanation heading is not in English");
  }
  const gradeName = GRADE_NAMES_EN[gradeCode];
  if (gradeName !== undefined && !found.text.includes(gradeName)) {
    problems.push("the English grade name of the served code is not shown");
  }
  if (found.lang !== "en") {
    problems.push("the document language is not en");
  }
  return problems;
}

async function readEnglishPage(page: Page): Promise<EnglishPage> {
  return {
    header: await page.locator("header").first().innerText(),
    footer: await page.locator("footer").first().innerText(),
    text: await page.locator("body").innerText(),
    lang: await page.locator("html").getAttribute("lang"),
    badges: await page.getByText(TEXTS.en.badge, { exact: true }).count(),
    descriptorInDocument: ((await page.locator("header").first().textContent()) ?? "").includes(DESCRIPTOR_EN),
  };
}

function plantedEnglishPage(): EnglishPage {
  const english = TEXTS.en;
  return {
    header: english.source,
    footer: english.footer,
    text: `CREDIT09 ${DESCRIPTOR_EN} ${english.demoBadge} ${english.explanation} ${GRADE_NAMES_EN["G1"] ?? ""}`,
    lang: "en",
    badges: 2,
    descriptorInDocument: true,
  };
}

function expectEnglishControls(): void {
  expect(englishProblems(plantedEnglishPage(), "G1")).toEqual([]);
  expect(englishProblems({ ...plantedEnglishPage(), lang: "vi" }, "G1")).toEqual(["the document language is not en"]);
  const hidden = { ...plantedEnglishPage(), text: plantedEnglishPage().text.replace(DESCRIPTOR_EN, "") };
  expect(englishProblems(hidden, "G1")).toEqual(["the English product descriptor is in the document but not visible on the screen"]);
  expect(englishProblems({ ...hidden, descriptorInDocument: false }, "G1")).toEqual(["the English product descriptor is not in the document"]);
  // At phone width a hidden descriptor passes; one that is missing from the document, or a missing brand, does not.
  expect(englishProblems(hidden, "G1", true)).toEqual([]);
  expect(englishProblems({ ...hidden, descriptorInDocument: false }, "G1", true)).toEqual(["the English product descriptor is not in the document"]);
  expect(englishProblems({ ...hidden, text: hidden.text.replace("CREDIT09", "") }, "G1", true)).toEqual(["the brand CREDIT09 is not on the screen"]);
  expect(englishProblems(plantedEnglishPage(), "G1", true)).toEqual([]);
  expect(englishProblems({ ...plantedEnglishPage(), text: plantedEnglishPage().text.replace("CREDIT09", "") }, "G1"))
    .toEqual(["the brand CREDIT09 is not on the screen"]);
  const vietnamese: EnglishPage = {
    header: TEXTS.vi.source,
    footer: TEXTS.vi.footer,
    text: `CREDIT09 ${TEXTS.vi.demoBadge} ${TEXTS.vi.explanation}`,
    lang: "en",
    badges: 0,
    descriptorInDocument: false,
  };
  expect(englishProblems(vietnamese, "G1")).toEqual([
    "the English product descriptor is not in the document",
    "the source line is not in English",
    "fewer than two Simulated badges",
    "no Illustrative data badge",
    "the footer statement is not in English",
    "the explanation heading is not in English",
    "the English grade name of the served code is not shown",
  ]);
}

async function checkEnglishProfiles(page: Page, request: APIRequestContext, baseURL: string | undefined, width: number): Promise<string[]> {
  const served = await loadServed(request);
  await setLanguage(page, baseURL, "en");
  await page.emulateMedia({ colorScheme: "light" });
  const problems: string[] = [];
  for (const id of served.ids) {
    const segment = `/applications/${encodeURIComponent(id)}`;
    const applicationAnswer = await service(request, "GET", segment);
    const assessmentAnswer = await service(request, "GET", `${segment}/assessment`);
    const assessment = resultOf<AssessmentResult>(assessmentAnswer, `GET ${segment}/assessment`);
    await page.goto(`/ho-so/${encodeURIComponent(id)}`);
    if (!(await profileLoaded(page, "en"))) {
      problems.push(`/ho-so/${id}: the loaded English page did not appear`);
      continue;
    }
    const found = await readEnglishPage(page);
    problems.push(...englishProblems(found, assessment.grade_info.code, width === 390).map((problem) => `/ho-so/${id}: ${problem}`));
    const digits = servedDigits([applicationAnswer.body, assessmentAnswer.body], assessment.decimals);
    problems.push(...await leakProblems(page, `/ho-so/${id}`, digits));
    if (width === 390) {
      problems.push(...(await phoneWidthProblems(page)).map((problem) => `/ho-so/${id}: ${problem}`));
    }
    if (SHOT_DIR !== "") {
      await page.addStyleTag({ content: "header { position: relative !important; }" });
      const name = `syn-${id.replace(/[^a-z0-9-]/gi, "-")}-${width === 390 ? "390" : "desktop"}-light-en.png`;
      await page.screenshot({ path: join(SHOT_DIR, name), fullPage: true, animations: "disabled" });
    }
  }
  return problems;
}

test.describe("English profile pages at desktop width", () => {
  test.use({ viewport: { width: 1440, height: 900 } });

  test("each served profile in English shows the English texts and nothing technical", async ({ page, request, baseURL }) => {
    test.setTimeout(300000);
    expectEnglishControls();
    expect(await checkEnglishProfiles(page, request, baseURL, 1440)).toEqual([]);
  });
});

test.describe("English profile pages at 390 × 844", () => {
  test.use({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 3 });

  test("each served profile in English fits the 390 px phone and shows the English texts", async ({ page, request, baseURL }) => {
    test.setTimeout(300000);
    expectEnglishControls();
    expect(await checkEnglishProfiles(page, request, baseURL, 390)).toEqual([]);
    // Planted control: a wrong expected width is reported on the live phone page.
    expect(await phoneWidthProblems(page, 391)).toEqual(["the layout viewport is 390 px, not 391"]);
  });
});
