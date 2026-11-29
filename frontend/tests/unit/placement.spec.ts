import { describe, expect, it } from "vitest";

import { gradeSteps, railPlacement, waterfallPlacement, type WaterfallPlacement } from "../../src/lib/placement";

// Expected fractions are written by hand from the inputs.
const PLAIN_ROW: WaterfallPlacement = {
  start: { style: { "--bar-left": "0.0000%", "--bar-width": "71.4286%" }, tone: "start" },
  bars: [
    { style: { "--bar-left": "71.4286%", "--bar-width": "28.5714%" }, tone: "positive" },
    { style: { "--bar-left": "57.1429%", "--bar-width": "42.8571%" }, tone: "negative" },
    { style: { "--bar-left": "57.1429%", "--bar-width": "0.0000%" }, tone: "neutral" },
  ],
  total: { style: { "--bar-left": "0.0000%", "--bar-width": "57.1429%" }, tone: "total" },
};

describe("placement module", () => {
  it("places the running bars, their colour class and the sum bar", () => {
    expect(waterfallPlacement({ start: 50, bars: [20, -30, 0], clipped: false })).toEqual(PLAIN_ROW);
  });

  it("spans a domain below zero", () => {
    expect(waterfallPlacement({ start: -10, bars: [30], clipped: false })).toEqual({
      start: { style: { "--bar-left": "0.0000%", "--bar-width": "33.3333%" }, tone: "start" },
      bars: [{ style: { "--bar-left": "0.0000%", "--bar-width": "100.0000%" }, tone: "positive" }],
      total: { style: { "--bar-left": "33.3333%", "--bar-width": "66.6667%" }, tone: "total" },
    });
  });

  it("draws no sum bar for a clipped row", () => {
    const placed = waterfallPlacement({ start: 50, bars: [20], clipped: true });
    expect(placed.total).toBeNull();
    expect(placed.bars).toHaveLength(1);
  });

  it("places the common range and the markers on the accepted range", () => {
    expect(railPlacement({ hardLow: 0, hardHigh: 200, warningLow: 50, warningHigh: 150, base: 100, typed: 250 })).toEqual({
      warning: { "--bar-left": "25.0000%", "--bar-width": "50.0000%" },
      base: { "--marker-left": "50.0000%" },
      typed: { "--marker-left": "100.0000%" },
    });
    expect(railPlacement({ hardLow: 0, hardHigh: 200, warningLow: 50, warningHigh: 150, base: null, typed: null }).base)
      .toBeNull();
  });

  it("planted control: a placement that colours by position instead of sign is caught", () => {
    const byPosition = (): WaterfallPlacement => ({
      ...PLAIN_ROW,
      bars: PLAIN_ROW.bars.map((bar, index) => ({ ...bar, tone: index === 0 ? "negative" : "positive" })),
    });
    expect(byPosition()).not.toEqual(waterfallPlacement({ start: 50, bars: [20, -30, 0], clipped: false }));
  });
});

// Expected step classes are written by hand: rank 1 is the leftmost step.
const GRADE_STEPS: ReadonlyArray<{ rank: number; count: number; steps: readonly string[] | null }> = [
  { rank: 3, count: 5, steps: ["inactive", "inactive", "active", "inactive", "inactive"] },
  { rank: 1, count: 5, steps: ["active", "inactive", "inactive", "inactive", "inactive"] },
  { rank: 5, count: 5, steps: ["inactive", "inactive", "inactive", "inactive", "active"] },
  { rank: 1, count: 1, steps: ["active"] },
  { rank: 0, count: 5, steps: null },
  { rank: 6, count: 5, steps: null },
  { rank: 2.5, count: 5, steps: null },
  { rank: -1, count: 5, steps: null },
  { rank: 1, count: 0, steps: null },
  { rank: 2, count: 4.5, steps: null },
  { rank: Number.NaN, count: 5, steps: null },
];

describe("grade step classes", () => {
  for (const { rank, count, steps } of GRADE_STEPS) {
    it(`rank ${rank} of ${count} gives ${steps === null ? "no scale" : steps.join(" ")}`, () => {
      expect(gradeSteps(rank, count)).toEqual(steps);
    });
  }

  it("planted control: a scale that counts the active step from the right is caught", () => {
    const fromRight = ["inactive", "inactive", "inactive", "active", "inactive"];
    expect(gradeSteps(2, 5)).not.toEqual(fromRight);
  });
});
