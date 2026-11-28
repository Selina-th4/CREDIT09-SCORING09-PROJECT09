import { describe, expect, it } from "vitest";

import {
  formatAmount,
  formatNumber,
  formatNumberChange,
  formatOptionalPoints,
  formatPoints,
  formatScore,
  formatScoreChange,
  formatSignedPoints,
  type UnitCount,
} from "../../src/lib/format";

// Expected texts are written by hand; none is produced by the module under test.
const SCORES: ReadonlyArray<[UnitCount & { approximate: boolean }, string]> = [
  [{ units: 6123, decimals: 1, approximate: false }, "612,3"],
  [{ units: 6123, decimals: 1, approximate: true }, "≈ 612,3"],
  [{ units: 5, decimals: 2, approximate: false }, "0,05"],
  [{ units: -5, decimals: 2, approximate: false }, "−0,05"],
  [{ units: 0, decimals: 2, approximate: false }, "0"],
  [{ units: -0, decimals: 0, approximate: false }, "0"],
  [{ units: 1234567, decimals: 0, approximate: false }, "1.234.567"],
  [{ units: 1234567, decimals: 2, approximate: false }, "12.345,67"],
  [{ units: -1000, decimals: 0, approximate: false }, "−1.000"],
  [{ units: 99999999, decimals: 1, approximate: false }, "9.999.999,9"],
  [{ units: 12.5, decimals: 1, approximate: false }, "—"],
  [{ units: 10, decimals: -1, approximate: false }, "—"],
];

const SCORE_CHANGES: ReadonlyArray<[UnitCount, string]> = [
  [{ units: 88, decimals: 1 }, "+8,8"],
  [{ units: -88, decimals: 1 }, "−8,8"],
  [{ units: 0, decimals: 1 }, "0"],
  [{ units: 3, decimals: 3 }, "+0,003"],
];

const POINTS: ReadonlyArray<[UnitCount, string, string]> = [
  [{ units: 215, decimals: 1 }, "21,5 điểm", "+21,5 điểm"],
  [{ units: -380, decimals: 1 }, "−38,0 điểm", "−38,0 điểm"],
  [{ units: 0, decimals: 1 }, "0 điểm", "0 điểm"],
  [{ units: 5480, decimals: 0 }, "5.480 điểm", "+5.480 điểm"],
];

const NUMBERS: ReadonlyArray<[number | null, string, string, string]> = [
  [150000, "150.000", "+150.000", "150.000 ĐVT"],
  [12345.75, "12.345,75", "+12.345,75", "12.345,75 ĐVT"],
  [-12500, "−12.500", "−12.500", "−12.500 ĐVT"],
  [0.00042, "0,00042", "+0,00042", "0,00042 ĐVT"],
  [0, "0", "0", "0 ĐVT"],
  [-0, "0", "0", "0 ĐVT"],
  [1500000.5, "1.500.000,5", "+1.500.000,5", "1.500.000,5 ĐVT"],
  [null, "—", "—", "—"],
  [Number.NaN, "—", "—", "—"],
];

function mismatches<T>(format: (value: T) => string, table: ReadonlyArray<readonly [T, string]>): number {
  return table.filter(([value, expected]) => format(value) !== expected).length;
}

describe("formatting module", () => {
  it("places the decimal point of a served score", () => {
    for (const [value, expected] of SCORES) {
      expect(formatScore(value)).toBe(expected);
    }
  });

  it("signs a score change and prints zero as 0", () => {
    for (const [value, expected] of SCORE_CHANGES) {
      expect(formatScoreChange(value)).toBe(expected);
    }
  });

  it("prints points plain and signed", () => {
    for (const [value, plain, withSign] of POINTS) {
      expect(formatPoints(value)).toBe(plain);
      expect(formatSignedPoints(value)).toBe(withSign);
    }
    expect(formatOptionalPoints({ units: null, decimals: 1 })).toBe("—");
  });

  it("prints every other number with all its served digits", () => {
    for (const [value, plain, change, amount] of NUMBERS) {
      expect(formatNumber(value)).toBe(plain);
      expect(formatNumberChange(value)).toBe(change);
      expect(formatAmount(value)).toBe(amount);
    }
  });

  it("planted control: a formatter that divides and rounds is caught by the table", () => {
    const rounding = (value: UnitCount & { approximate: boolean }): string =>
      (value.units / 10 ** value.decimals).toFixed(1).replace(".", ",");
    expect(mismatches(rounding, SCORES)).toBeGreaterThan(0);
    expect(mismatches(formatScore, SCORES)).toBe(0);
  });
});
