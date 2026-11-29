// The placement module, the one place with arithmetic on served points: it turns the waterfall bars and the range
// rail into fractions for style properties and colour classes. Nothing it returns is printed; the values printed
// next to the bars come from the API through the formatting module.

export type Tone = "start" | "positive" | "negative" | "neutral" | "total";

export interface BarStyle {
  readonly "--bar-left": string;
  readonly "--bar-width": string;
}

export interface BarPlacement {
  readonly style: BarStyle;
  readonly tone: Tone;
}

export interface WaterfallInput {
  // Unit counts of one decimals: the start points, then every bar in display order.
  readonly start: number;
  readonly bars: readonly number[];
  // A clipped row has no sum bar drawn against the running bars.
  readonly clipped: boolean;
}

export interface WaterfallPlacement {
  readonly start: BarPlacement;
  readonly bars: readonly BarPlacement[];
  readonly total: BarPlacement | null;
}

export interface MarkerStyle {
  readonly "--marker-left": string;
}

export interface RailInput {
  readonly hardLow: number;
  readonly hardHigh: number;
  readonly warningLow: number;
  readonly warningHigh: number;
  readonly base: number | null;
  readonly typed: number | null;
}

export interface RailPlacement {
  readonly warning: BarStyle;
  readonly base: MarkerStyle | null;
  readonly typed: MarkerStyle | null;
}

function percent(fraction: number): string {
  return `${(fraction * 100).toFixed(4)}%`;
}

function clamp(fraction: number): number {
  return Math.min(1, Math.max(0, fraction));
}

function toneOf(points: number): Tone {
  if (points > 0) {
    return "positive";
  }
  return points < 0 ? "negative" : "neutral";
}

export function waterfallPlacement(input: WaterfallInput): WaterfallPlacement {
  const segments: Array<{ from: number; to: number; tone: Tone }> = [{ from: 0, to: input.start, tone: "start" }];
  let running = input.start;
  for (const points of input.bars) {
    segments.push({ from: running, to: running + points, tone: toneOf(points) });
    running += points;
  }
  if (!input.clipped) {
    segments.push({ from: 0, to: running, tone: "total" });
  }
  const ends = segments.flatMap((segment) => [segment.from, segment.to]);
  const low = Math.min(0, ...ends);
  const high = Math.max(0, ...ends);
  const span = high - low === 0 ? 1 : high - low;
  const place = (segment: { from: number; to: number; tone: Tone }): BarPlacement => ({
    style: {
      "--bar-left": percent((Math.min(segment.from, segment.to) - low) / span),
      "--bar-width": percent(Math.abs(segment.to - segment.from) / span),
    },
    tone: segment.tone,
  });
  const placed = segments.map(place);
  const start = placed[0] ?? place({ from: 0, to: 0, tone: "start" });
  return {
    start,
    bars: placed.slice(1, 1 + input.bars.length),
    total: input.clipped ? null : (placed[placed.length - 1] ?? null),
  };
}

export function railPlacement(input: RailInput): RailPlacement {
  const span = input.hardHigh - input.hardLow;
  const at = (value: number): number => (span > 0 ? clamp((value - input.hardLow) / span) : 0);
  const left = at(input.warningLow);
  const right = at(input.warningHigh);
  return {
    warning: { "--bar-left": percent(left), "--bar-width": percent(Math.max(0, right - left)) },
    base: input.base === null ? null : { "--marker-left": percent(at(input.base)) },
    typed: input.typed === null ? null : { "--marker-left": percent(at(input.typed)) },
  };
}

export type StepTone = "active" | "inactive";

// The colour class of each step of the grade scale: `count` steps, step `rank` active, rank 1 the best grade on
// the left. A rank that is not a whole step of a whole count gives no scale (the chip and the name are shown alone).
export function gradeSteps(rank: number, count: number): readonly StepTone[] | null {
  if (!Number.isInteger(rank) || !Number.isInteger(count) || count < 1 || rank < 1 || rank > count) {
    return null;
  }
  return Array.from({ length: count }, (_, index): StepTone => (index + 1 === rank ? "active" : "inactive"));
}
