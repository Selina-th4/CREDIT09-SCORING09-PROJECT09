import "server-only";

import { readFile } from "node:fs/promises";
import { join } from "node:path";

// Fixture mode: answers an upstream request from the invented files of frontend/fixtures/, with the HTTP status the
// service would give. No file is created or changed here, and no body is logged.
export type TransportResult =
  | { kind: "response"; httpStatus: number; body: unknown }
  | { kind: "unreachable" };

interface FixtureRoute {
  file: string;
  httpStatus: number;
}

type RouteKind = "list" | "rules" | "codes" | "profile" | "assessment" | "whatif";

interface Scenario {
  // The profile whose files answer every route the scenario does not override.
  standsFor: string;
  unreachable?: true;
  // The method whose answer is held before it is served.
  held?: "GET" | "POST";
  overrides: Partial<Record<RouteKind, FixtureRoute>>;
}

const FIXTURE_FOLDER = join(process.cwd(), "fixtures");
const HELD_MS = 2000;

const PROFILES: Record<string, Partial<Record<RouteKind, FixtureRoute>>> = {
  "mh-01": {
    profile: { file: "application-mh-01.json", httpStatus: 200 },
    assessment: { file: "assessment-mh-01.json", httpStatus: 200 },
    whatif: { file: "whatif-evaluated.json", httpStatus: 200 },
  },
  "mh-02": {
    profile: { file: "application-mh-02.json", httpStatus: 200 },
    assessment: { file: "assessment-mh-02-clipped.json", httpStatus: 200 },
    whatif: { file: "whatif-warnings.json", httpStatus: 200 },
  },
  "mh-03": {
    profile: { file: "application-mh-03.json", httpStatus: 200 },
    assessment: { file: "assessment-mh-03-limit-excluded.json", httpStatus: 200 },
    whatif: { file: "whatif-refused-input.json", httpStatus: 422 },
  },
  "mh-ho-so-minh-hoa-co-ma-rat-dai-de-kiem-tra-viec-xuong-dong-01": {
    profile: { file: "application-mh-01.json", httpStatus: 200 },
    assessment: { file: "stress-long-labels.json", httpStatus: 200 },
    whatif: { file: "whatif-long-labels.json", httpStatus: 200 },
  },
};

const COMMON: Record<"list" | "rules" | "codes", FixtureRoute> = {
  list: { file: "applications.json", httpStatus: 200 },
  rules: { file: "rules.json", httpStatus: 200 },
  codes: { file: "codes.json", httpStatus: 200 },
};

// One scenario name per state that a plain profile cannot show. A name is selected either as the profile
// identifier of a request or as the explicit scenario argument (needed for the paths that carry no identifier).
export const FIXTURE_SCENARIOS: Readonly<Record<string, Scenario>> = {
  "kb-dang-tai": { standsFor: "mh-01", held: "GET", overrides: {} },
  "kb-danh-sach-rong": { standsFor: "mh-01", overrides: { list: { file: "applications-empty.json", httpStatus: 200 } } },
  "kb-mat-ket-noi": { standsFor: "mh-01", unreachable: true, overrides: {} },
  "kb-chua-san-sang": {
    standsFor: "mh-01",
    overrides: {
      list: { file: "error-service-not-ready.json", httpStatus: 503 },
      profile: { file: "error-service-not-ready.json", httpStatus: 503 },
      assessment: { file: "error-service-not-ready.json", httpStatus: 503 },
      whatif: { file: "error-service-not-ready.json", httpStatus: 503 },
      rules: { file: "error-service-not-ready.json", httpStatus: 503 },
    },
  },
  "kb-tu-choi-danh-gia": { standsFor: "mh-01", overrides: { assessment: { file: "assessment-refused.json", httpStatus: 422 } } },
  "kb-cho-kich-ban": { standsFor: "mh-01", held: "POST", overrides: {} },
  "kb-khong-doi": { standsFor: "mh-01", overrides: { whatif: { file: "whatif-no-change.json", httpStatus: 200 } } },
  "kb-khong-han-muc": { standsFor: "mh-03", overrides: { whatif: { file: "whatif-limit-excluded.json", httpStatus: 200 } } },
  "kb-tu-choi-tinh": { standsFor: "mh-01", overrides: { whatif: { file: "whatif-refused-evaluation.json", httpStatus: 422 } } },
  "kb-quy-tac-loi": { standsFor: "mh-01", overrides: { rules: { file: "rules-internal-error.json", httpStatus: 500 } } },
  "kb-loi-he-thong": { standsFor: "mh-01", overrides: { assessment: { file: "error-internal.json", httpStatus: 500 } } },
  "kb-loi-hien-thi": { standsFor: "mh-01", overrides: { assessment: { file: "assessment-render-throws.json", httpStatus: 200 } } },
  // System-fault bodies that no profile serves, each shown as the system fault on a screen.
  "kb-sai-phien-ban": { standsFor: "mh-01", overrides: { assessment: { file: "bad-api-version.json", httpStatus: 200 } } },
  "kb-khong-mo-phong": { standsFor: "mh-01", overrides: { assessment: { file: "bad-not-simulated.json", httpStatus: 200 } } },
  "kb-khong-phai-phong-bi": { standsFor: "mh-01", overrides: { assessment: { file: "bad-not-envelope.json", httpStatus: 200 } } },
  "kb-duong-dan-sai": { standsFor: "mh-01", overrides: { assessment: { file: "error-path-not-found.json", httpStatus: 404 } } },
  "kb-yeu-cau-sai": { standsFor: "mh-01", overrides: { whatif: { file: "error-request-malformed.json", httpStatus: 400 } } },
};

const PROFILE_PATH = /^\/applications\/([^/]+)(\/assessment|\/whatif)?$/;
const NOT_FOUND: FixtureRoute = { file: "error-application-not-found.json", httpStatus: 404 };
const PATH_NOT_FOUND: FixtureRoute = { file: "error-path-not-found.json", httpStatus: 404 };

function pause(ms: number): Promise<void> {
  return new Promise((resolve) => {
    setTimeout(resolve, ms);
  });
}

function routeKind(method: string, path: string): { kind: RouteKind; identifier?: string } | null {
  const key = `${method} ${path}`;
  if (key === "GET /applications") {
    return { kind: "list" };
  }
  if (key === "GET /whatif/rules") {
    return { kind: "rules" };
  }
  if (key === "GET /codes") {
    return { kind: "codes" };
  }
  const profile = PROFILE_PATH.exec(path);
  if (profile === null) {
    return null;
  }
  const identifier = decodeURIComponent(profile[1] ?? "");
  const tail = profile[2];
  if (tail === undefined && method === "GET") {
    return { kind: "profile", identifier };
  }
  if (tail === "/assessment" && method === "GET") {
    return { kind: "assessment", identifier };
  }
  if (tail === "/whatif" && method === "POST") {
    return { kind: "whatif", identifier };
  }
  return null;
}

function defaultRoute(kind: RouteKind, identifier: string | undefined): FixtureRoute {
  if (kind === "list" || kind === "rules" || kind === "codes") {
    return COMMON[kind];
  }
  // Only the table's own keys count: an identifier such as "constructor" is a profile not found.
  const files = identifier === undefined || !Object.hasOwn(PROFILES, identifier) ? undefined : PROFILES[identifier];
  return files?.[kind] ?? NOT_FOUND;
}

export async function fixtureRequest(method: "GET" | "POST", path: string, scenario?: string): Promise<TransportResult> {
  const found = routeKind(method, path);
  let route = PATH_NOT_FOUND;
  if (found !== null) {
    const key = scenario ?? found.identifier ?? "";
    const chosen = Object.hasOwn(FIXTURE_SCENARIOS, key) ? FIXTURE_SCENARIOS[key] : undefined;
    if (chosen !== undefined) {
      if (chosen.unreachable === true) {
        return { kind: "unreachable" };
      }
      if (chosen.held === method) {
        await pause(HELD_MS);
      }
      route = chosen.overrides[found.kind] ?? defaultRoute(found.kind, chosen.standsFor);
    } else {
      route = defaultRoute(found.kind, found.identifier);
    }
  }
  try {
    const text = await readFile(join(FIXTURE_FOLDER, route.file), "utf8");
    return { kind: "response", httpStatus: route.httpStatus, body: JSON.parse(text) as unknown };
  } catch {
    // A missing or unreadable fixture behaves as a service that cannot be reached.
    return { kind: "unreachable" };
  }
}
