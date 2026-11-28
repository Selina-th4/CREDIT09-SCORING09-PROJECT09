import "server-only";

// The two non-secret settings, read on the server only. Fixture mode stays on unless the value is exactly "off";
// the API base has no default, so a service is called only when both are set explicitly.
export type Source =
  | { kind: "fixtures" }
  | { kind: "service"; apiBase: string }
  | { kind: "misconfigured" };

export function readSource(): Source {
  if (process.env["CREDIT09_FIXTURE_MODE"] !== "off") {
    return { kind: "fixtures" };
  }
  const apiBase = process.env["CREDIT09_API_BASE"];
  if (apiBase === undefined || apiBase === "") {
    return { kind: "misconfigured" };
  }
  return { kind: "service", apiBase: apiBase.replace(/\/+$/, "") };
}
