import "server-only";

import type { WhatIfRequest } from "../lib/api-types";
import { fixtureRequest, type TransportResult } from "./fixture-transport";
import { readSource } from "./settings";

// The server-only client of the scoring API. Every call has caching off and a timeout; upstream headers are not
// passed on and no request or response body is logged. A scenario name selects a fixture scenario in fixture
// mode only; it is never sent upstream.
export const UPSTREAM_TIMEOUT_MS = 15000;
export const MAX_IDENTIFIER_LENGTH = 64;

export type UpstreamResult =
  | TransportResult
  | { kind: "identifier-rejected" }
  | { kind: "misconfigured" };

// The typed identifier becomes exactly one encoded path segment, or is refused locally (shown as not found).
// "." and ".." are refused too: an address resolves them away, so they are never one segment. An identifier holding
// "/" is refused as well: a server that decodes the path before routing would read it as two segments.
export function identifierSegment(identifier: string): string | null {
  if (identifier === "" || identifier === "." || identifier === ".." || identifier.includes("/")
    || identifier.length > MAX_IDENTIFIER_LENGTH) {
    return null;
  }
  return encodeURIComponent(identifier);
}

async function call(method: "GET" | "POST", path: string, body?: string, scenario?: string): Promise<UpstreamResult> {
  const source = readSource();
  if (source.kind === "fixtures") {
    return fixtureRequest(method, path, scenario);
  }
  if (source.kind === "misconfigured") {
    return { kind: "misconfigured" };
  }
  try {
    const response = await fetch(`${source.apiBase}${path}`, {
      method,
      headers: body === undefined ? { accept: "application/json" } : {
        accept: "application/json",
        "content-type": "application/json",
      },
      body,
      cache: "no-store",
      redirect: "error",
      signal: AbortSignal.timeout(UPSTREAM_TIMEOUT_MS),
    });
    let parsed: unknown;
    try {
      parsed = await response.json();
    } catch (error) {
      // A body that is not JSON is passed on as "no body"; the envelope check turns it into a system fault.
      if (error instanceof SyntaxError) {
        parsed = undefined;
      } else {
        // Any other failure while the body is read (a time-out, an abort, a lost connection) is the same failure as
        // one before the answer arrives.
        return { kind: "unreachable" };
      }
    }
    return { kind: "response", httpStatus: response.status, body: parsed };
  } catch {
    // Network error, refused connection or timeout.
    return { kind: "unreachable" };
  }
}

export function getApplications(scenario?: string): Promise<UpstreamResult> {
  return call("GET", "/applications", undefined, scenario);
}

export function getRules(scenario?: string): Promise<UpstreamResult> {
  return call("GET", "/whatif/rules", undefined, scenario);
}

export function getCodes(scenario?: string): Promise<UpstreamResult> {
  return call("GET", "/codes", undefined, scenario);
}

export async function getApplication(identifier: string, scenario?: string): Promise<UpstreamResult> {
  const segment = identifierSegment(identifier);
  return segment === null ? { kind: "identifier-rejected" } : call("GET", `/applications/${segment}`, undefined, scenario);
}

export async function getAssessment(identifier: string, scenario?: string): Promise<UpstreamResult> {
  const segment = identifierSegment(identifier);
  return segment === null
    ? { kind: "identifier-rejected" }
    : call("GET", `/applications/${segment}/assessment`, undefined, scenario);
}

// The request body is passed on as the text the browser sent; the API validates it.
export async function postWhatIf(identifier: string, requestText: string, scenario?: string): Promise<UpstreamResult> {
  const segment = identifierSegment(identifier);
  return segment === null
    ? { kind: "identifier-rejected" }
    : call("POST", `/applications/${segment}/whatif`, requestText, scenario);
}

export type { WhatIfRequest };
