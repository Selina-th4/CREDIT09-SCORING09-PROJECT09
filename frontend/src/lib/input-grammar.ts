// The input grammar of one typed What-if value (part of the formatting module).
// Inside the grammar the text is sent as the number it denotes; outside it the text is sent as typed and the API
// answers. No range, sign or type check is made here.
//
// Grammar: an optional leading "-" or "−"; an integer part of digits, where "." may only mark groups of exactly
// three digits after a first group of one to three digits; an optional "," followed by at least one digit.

export type TypedValue =
  | { readonly kind: "empty" }
  | { readonly kind: "number"; readonly value: number }
  | { readonly kind: "text"; readonly value: string };

const GRAMMAR = /^([-−]?)(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?$/;

export function readTypedValue(typed: string): TypedValue {
  const text = typed.trim();
  if (text === "") {
    return { kind: "empty" };
  }
  const match = GRAMMAR.exec(text);
  if (match === null) {
    return { kind: "text", value: typed };
  }
  const sign = match[1] === "" ? "" : "-";
  const whole = (match[2] ?? "").replace(/\./g, "");
  const fraction = match[3] === undefined ? "" : `.${match[3]}`;
  const value = Number(`${sign}${whole}${fraction}`);
  return Number.isFinite(value) ? { kind: "number", value } : { kind: "text", value: typed };
}
