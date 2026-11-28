import type { CodeRecord } from "./api-types";
import type { EnvelopeCheck } from "./envelope";

// The screen state of one upstream answer, chosen by the HTTP status and the envelope status; the class of a
// refusal code is read from /codes. "loaded" means the result is shown.

export type Endpoint = "list" | "profile" | "assessment" | "whatif" | "rules";

export type ScreenState =
  | "loaded"
  | "ST-3"
  | "ST-4"
  | "ST-5"
  | "ST-6"
  | "ST-7"
  | "ST-9"
  | "ST-10"
  | "ST-11"
  | "ST-12"
  | "ST-13"
  | "ST-14"
  | "ST-15";

export type Outcome =
  | { readonly kind: "response"; readonly httpStatus: number; readonly check: EnvelopeCheck }
  | { readonly kind: "unreachable" }
  | { readonly kind: "identifier-rejected" }
  | { readonly kind: "misconfigured" };

export interface StateInput {
  readonly endpoint: Endpoint;
  readonly outcome: Outcome;
  // The class of a code in /codes, or undefined when /codes does not hold it.
  readonly classOf: (code: string) => string | undefined;
}

function hasCode(records: readonly CodeRecord[], code: string): boolean {
  return records.some((record) => record.code === code);
}

function isEmptyList(result: unknown): boolean {
  if (typeof result !== "object" || result === null) {
    return false;
  }
  const applications = (result as { applications?: unknown }).applications;
  return Array.isArray(applications) && applications.length === 0;
}

export function stateOf(input: StateInput): ScreenState {
  const { endpoint, outcome } = input;
  if (outcome.kind === "identifier-rejected") {
    return "ST-4";
  }
  if (outcome.kind === "unreachable") {
    return endpoint === "rules" ? "ST-14" : "ST-5";
  }
  if (outcome.kind === "misconfigured" || !outcome.check.ok) {
    return endpoint === "rules" ? "ST-14" : "ST-15";
  }
  const envelope = outcome.check.envelope;
  const status = outcome.httpStatus;
  if (endpoint === "rules") {
    return status === 200 && envelope.status === "ready" ? "loaded" : "ST-14";
  }
  if (status === 503 || envelope.status === "not-ready") {
    return "ST-6";
  }
  if (status === 404) {
    return hasCode(envelope.refusals, "application-not-found") ? "ST-4" : "ST-15";
  }
  if (status === 422 && envelope.status === "refused") {
    if (endpoint === "assessment") {
      return "ST-7";
    }
    if (endpoint === "whatif") {
      return envelope.refusals.some((record) => input.classOf(record.code) === "evaluation") ? "ST-13" : "ST-12";
    }
    return "ST-15";
  }
  if (status !== 200) {
    return "ST-15";
  }
  if (endpoint === "list" && envelope.status === "ready") {
    return isEmptyList(envelope.result) ? "ST-3" : "loaded";
  }
  if (endpoint === "whatif" && envelope.status === "evaluated") {
    if (hasCode(envelope.warnings, "no-change")) {
      return "ST-11";
    }
    return envelope.warnings.length === 0 ? "ST-9" : "ST-10";
  }
  if ((endpoint === "profile" && envelope.status === "ready")
      || (endpoint === "assessment" && envelope.status === "evaluated")) {
    return "loaded";
  }
  return "ST-15";
}
