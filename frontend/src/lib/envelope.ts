import type { CodeRecord, Envelope, EnvelopeStatus } from "./api-types";

// Shape check of a response body; anything that is not the v1 envelope with simulated true is a system fault.
export type EnvelopeCheck =
  | { ok: true; envelope: Envelope<unknown> }
  | { ok: false; reason: "not-envelope" | "api-version" | "not-simulated" };

const STATUSES: readonly EnvelopeStatus[] = ["ready", "not-ready", "evaluated", "refused", "error"];
const SIDES: readonly (string | null)[] = ["base", "scenario", null];

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function isCodeRecord(value: unknown): value is CodeRecord {
  if (!isRecord(value)) {
    return false;
  }
  const field = value["field"];
  const side = value["side"];
  return (
    typeof value["code"] === "string" &&
    (typeof field === "string" || field === null) &&
    (typeof side === "string" || side === null) &&
    SIDES.includes(side)
  );
}

function isCodeList(value: unknown): value is CodeRecord[] {
  return Array.isArray(value) && value.every(isCodeRecord);
}

export function checkEnvelope(body: unknown): EnvelopeCheck {
  if (!isRecord(body)) {
    return { ok: false, reason: "not-envelope" };
  }
  const status = body["status"];
  const result = body["result"];
  const statement = body["statement"];
  if (
    typeof status !== "string" ||
    !STATUSES.includes(status as EnvelopeStatus) ||
    !isCodeList(body["refusals"]) ||
    !isCodeList(body["warnings"]) ||
    !(result === null || isRecord(result)) ||
    !(statement === undefined || typeof statement === "string")
  ) {
    return { ok: false, reason: "not-envelope" };
  }
  if (body["api_version"] !== "v1") {
    return { ok: false, reason: "api-version" };
  }
  if (body["simulated"] !== true) {
    return { ok: false, reason: "not-simulated" };
  }
  return { ok: true, envelope: body as unknown as Envelope<unknown> };
}
