import { readFileSync } from "node:fs";

import { describe, expect, it } from "vitest";

// Contrast pairs of the design, computed from the tokens file in both themes.
// The two pairs marked decorative there carry their values in text and are not measured.
const PAIRS: ReadonlyArray<{ fore: string; back: string; need: number }> = [
  { fore: "ink", back: "surface", need: 4.5 },
  { fore: "ink", back: "bg", need: 4.5 },
  { fore: "muted", back: "surface", need: 4.5 },
  { fore: "muted", back: "sunk", need: 4.5 },
  { fore: "accent-ink", back: "accent", need: 4.5 },
  { fore: "accent", back: "surface", need: 3 },
  { fore: "brass", back: "brass-bg", need: 4.5 },
  { fore: "up", back: "surface", need: 4.5 },
  { fore: "down", back: "surface", need: 4.5 },
  { fore: "warn", back: "warn-bg", need: 4.5 },
  { fore: "field-line", back: "surface", need: 3 },
  { fore: "warn", back: "surface", need: 3 },
  { fore: "down", back: "down-bg", need: 4.5 },
  { fore: "down", back: "sunk", need: 4.5 },
  { fore: "field-line", back: "sunk", need: 3 },
  // Warning text and the warned input border inside a field group.
  { fore: "warn", back: "sunk", need: 4.5 },
];

const TOKENS = readFileSync(new URL("../../src/styles/tokens.css", import.meta.url), "utf8");

function block(selector: string): Map<string, string> {
  const start = TOKENS.indexOf(`${selector} {`);
  if (start < 0) {
    throw new Error(`block not found: ${selector}`);
  }
  const end = TOKENS.indexOf("}", start);
  const colours = new Map<string, string>();
  for (const match of TOKENS.slice(start, end).matchAll(/--([a-z-]+):\s*(#[0-9A-Fa-f]{6});/g)) {
    colours.set(match[1] ?? "", match[2] ?? "");
  }
  return colours;
}

function luminance(hex: string): number {
  const channels = [1, 3, 5].map((index) => parseInt(hex.slice(index, index + 2), 16) / 255);
  const [r, g, b] = channels.map((c) => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4));
  return 0.2126 * (r ?? 0) + 0.7152 * (g ?? 0) + 0.0722 * (b ?? 0);
}

function ratio(fore: string, back: string): number {
  const a = luminance(fore);
  const b = luminance(back);
  return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
}

const THEMES: ReadonlyArray<{ name: string; colours: Map<string, string> }> = [
  { name: "light", colours: block(":root") },
  { name: "dark", colours: block(':root[data-theme="dark"]') },
];

describe("contrast of the token pairs", () => {
  for (const theme of THEMES) {
    for (const pair of PAIRS) {
      it(`${theme.name}: ${pair.fore} on ${pair.back} meets ${pair.need}`, () => {
        const fore = theme.colours.get(pair.fore);
        const back = theme.colours.get(pair.back);
        expect(fore, `--${pair.fore} missing`).toBeDefined();
        expect(back, `--${pair.back} missing`).toBeDefined();
        expect(ratio(fore ?? "", back ?? "")).toBeGreaterThanOrEqual(pair.need);
      });
    }
  }

  it("the system dark block repeats the explicit dark block", () => {
    const start = TOKENS.indexOf('@media (prefers-color-scheme: dark)');
    const inner = TOKENS.indexOf(':root:not([data-theme="light"]) {', start);
    const end = TOKENS.indexOf("}", inner);
    const system = new Map<string, string>();
    for (const match of TOKENS.slice(inner, end).matchAll(/--([a-z-]+):\s*(#[0-9A-Fa-f]{6});/g)) {
      system.set(match[1] ?? "", match[2] ?? "");
    }
    expect(system).toEqual(block(':root[data-theme="dark"]'));
  });
});
