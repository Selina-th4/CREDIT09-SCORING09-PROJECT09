import { afterEach, describe, expect, it, vi } from "vitest";

import { getApplications, identifierSegment } from "../../src/server/api-client";

// The server client of the scoring API, with the service source set and the network replaced by a stub: any failure
// while the answer's body is read (a time-out, an abort, a lost connection) is the unreachable outcome (ST-5), as a
// failure before the answer is; only a body that is not JSON stays an answer with no body (shown as a system fault).
// An identifier holding "/" is refused locally, as it could not stay one path segment on the service.

vi.mock("server-only", () => ({}));
vi.mock("../../src/server/settings", () => ({
  readSource: () => ({ kind: "service", apiBase: "http://scoring.test" }),
}));

// An answer whose body read ends with `failure`.
function answerFailingWith(failure: Error): Response {
  return { status: 200, json: () => Promise.reject(failure) } as unknown as Response;
}

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("reading the answer of the scoring API", () => {
  it("a time-out while the body is read gives the unreachable outcome", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => answerFailingWith(new DOMException("The operation timed out.", "TimeoutError"))));
    expect(await getApplications()).toEqual({ kind: "unreachable" });
  });

  it("an abort while the body is read gives the unreachable outcome", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => answerFailingWith(new DOMException("The operation was aborted.", "AbortError"))));
    expect(await getApplications()).toEqual({ kind: "unreachable" });
  });

  it("a connection lost while the body is read gives the unreachable outcome", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => answerFailingWith(new TypeError("terminated"))));
    expect(await getApplications()).toEqual({ kind: "unreachable" });
  });

  it("planted control: a body that is not JSON gives an answer with no body, not the unreachable outcome", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => answerFailingWith(new SyntaxError("Unexpected token < in JSON"))));
    expect(await getApplications()).toEqual({ kind: "response", httpStatus: 200, body: undefined });
  });
});

describe("the identifier as one path segment", () => {
  it("an identifier holding \"/\" is refused locally, as \".\" and \"..\" are", () => {
    expect(identifierSegment("a/b")).toBeNull();
    expect(identifierSegment("/")).toBeNull();
    expect(identifierSegment("..")).toBeNull();
  });

  it("planted control: an identifier with no \"/\" is encoded as one segment", () => {
    expect(identifierSegment("mh-01")).toBe("mh-01");
    expect(identifierSegment("a b")).toBe("a%20b");
  });
});
