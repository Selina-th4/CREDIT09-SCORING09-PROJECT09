import { describe, expect, it } from "vitest";

import { readTypedValue, type TypedValue } from "../../src/lib/input-grammar";

// Hand-written table of typed texts and the value sent; ambiguous cases included.
const CASES: ReadonlyArray<[string, TypedValue]> = [
  ["1234", { kind: "number", value: 1234 }],
  ["1.234", { kind: "number", value: 1234 }],
  ["12.345.678", { kind: "number", value: 12345678 }],
  ["1.234,5", { kind: "number", value: 1234.5 }],
  ["1,234", { kind: "number", value: 1.234 }],
  ["0,5", { kind: "number", value: 0.5 }],
  ["-12", { kind: "number", value: -12 }],
  ["−12,75", { kind: "number", value: -12.75 }],
  ["  42 ", { kind: "number", value: 42 }],
  ["0", { kind: "number", value: 0 }],
  ["1.23", { kind: "text", value: "1.23" }],
  ["1234.567", { kind: "text", value: "1234.567" }],
  ["1 234", { kind: "text", value: "1 234" }],
  ["1e5", { kind: "text", value: "1e5" }],
  [",5", { kind: "text", value: ",5" }],
  ["5,", { kind: "text", value: "5," }],
  ["1,2,3", { kind: "text", value: "1,2,3" }],
  ["--5", { kind: "text", value: "--5" }],
  ["+5", { kind: "text", value: "+5" }],
  ["mười", { kind: "text", value: "mười" }],
  ["", { kind: "empty" }],
  ["   ", { kind: "empty" }],
];

// English pages: "," marks groups of three digits and "." comes before the fraction digits.
const CASES_EN: ReadonlyArray<[string, TypedValue]> = [
  ["1234", { kind: "number", value: 1234 }],
  ["1,234", { kind: "number", value: 1234 }],
  ["12,345,678", { kind: "number", value: 12345678 }],
  ["1,234.5", { kind: "number", value: 1234.5 }],
  ["1.234", { kind: "number", value: 1.234 }],
  ["0.5", { kind: "number", value: 0.5 }],
  ["−12.75", { kind: "number", value: -12.75 }],
  ["1,23", { kind: "text", value: "1,23" }],
  ["1234,567", { kind: "text", value: "1234,567" }],
  ["1.234,5", { kind: "text", value: "1.234,5" }],
  [".5", { kind: "text", value: ".5" }],
  ["5.", { kind: "text", value: "5." }],
  ["", { kind: "empty" }],
];

function mismatches(read: (typed: string) => TypedValue, table: ReadonlyArray<[string, TypedValue]> = CASES): number {
  return table.filter(([typed, expected]) => JSON.stringify(read(typed)) !== JSON.stringify(expected)).length;
}

describe("input grammar", () => {
  it("reads each typed text as the table says", () => {
    for (const [typed, expected] of CASES) {
      expect(readTypedValue(typed)).toEqual(expected);
    }
  });

  it("reads each typed text by the English grammar on English pages", () => {
    for (const [typed, expected] of CASES_EN) {
      expect(readTypedValue(typed, "en")).toEqual(expected);
    }
  });

  it("planted control: the Vietnamese grammar on an English page is caught by the English table", () => {
    expect(mismatches((typed) => readTypedValue(typed, "vi"), CASES_EN)).toBeGreaterThan(0);
    expect(mismatches((typed) => readTypedValue(typed, "en"), CASES_EN)).toBe(0);
  });

  it("planted control: a parser that reads any leading number is caught by the table", () => {
    const loose = (typed: string): TypedValue => {
      const value = Number.parseFloat(typed.replace(",", "."));
      return Number.isNaN(value) ? { kind: "text", value: typed } : { kind: "number", value };
    };
    expect(mismatches(loose)).toBeGreaterThan(0);
    expect(mismatches(readTypedValue)).toBe(0);
  });
});
