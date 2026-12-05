import { readdirSync, readFileSync } from "node:fs";

import { describe, expect, it } from "vitest";

// The style scales: every CSS module and the global style file use the spacing and radius scales of the tokens file,
// no colour literal and no font size outside the type tokens; the tokens file itself is the one place of literal
// values. The layout measures of the page design are each found in the styles by name.

const SOURCE = new URL("../../src/", import.meta.url);
const TOKENS_PATH = "styles/tokens.css";

// The spacing scale (--space-* and --gutter) and the radius scale (--radius-*) in px, written here by hand.
const SPACE_PX = new Set([0, 2, 4, 8, 12, 16, 18, 22, 24, 26, 28]);
const RADIUS_PX = new Set([0, 2, 8, 10, 12, 14, 999]);

// Literal values outside the scales that a rule needs, each with its file, property, value and reason.
const EXCEPTIONS: ReadonlyArray<{ file: string; property: string; value: string; reason: string }> = [
  { file: "styles/globals.css", property: "margin", value: "-1px", reason: "the screen-reader-only text pattern" },
  { file: "components/settings-menu.module.css", property: "border-radius", value: "50%", reason: "the circle of a radio and its dot" },
  { file: "components/ledger.module.css", property: "padding-block", value: "0.25em", reason: "the ledger figure room, in em of the figure size" },
  {
    file: "components/ledger.module.css",
    property: "padding-top",
    value: "calc(var(--text-verdict) * 0.25)",
    reason: "the same figure room above the grade content",
  },
];

// A spacing value in a relative unit, or scaled by a factor inside calc(): outside the px scale unless excepted.
const RELATIVE_SPACING = /\d(?:em|rem|vw|vh|svh|dvh|lvh|vmin|vmax|ch|ex)(?![a-z])|\d%|calc\([^;]*[*/]/;

interface Declaration {
  readonly file: string;
  readonly property: string;
  readonly value: string;
}

function declarationsOf(file: string, text: string): Declaration[] {
  const bare = text.replace(/\/\*[\s\S]*?\*\//g, "");
  const found: Declaration[] = [];
  for (const match of bare.matchAll(/([-a-zA-Z]+)\s*:\s*([^;{}]+);/g)) {
    const property = (match[1] ?? "").toLowerCase();
    if (!property.startsWith("--")) {
      found.push({ file, property, value: (match[2] ?? "").trim() });
    }
  }
  return found;
}

function cssFiles(): string[] {
  return readdirSync(SOURCE, { recursive: true, encoding: "utf8" })
    .map((name) => name.split("\\").join("/"))
    .filter((name) => name.endsWith(".css") && name !== TOKENS_PATH)
    .sort();
}

const SPACING = /^(margin|padding|gap|row-gap|column-gap)(-[a-z-]+)?$/;
const RADIUS = /^border(-[a-z]+)*-radius$/;
const COLOUR = /#[0-9a-fA-F]{3,8}\b|\b(rgba?|hsla?|hwb|lab|lch|oklab|oklch|color-mix)\(|\b(white|black|red|green|blue|gray|grey|orange|yellow|purple|pink|brown)\b/;
const TYPE_TOKEN = /^var\(--text-[a-z-]+\)$/;

function pxValues(value: string): number[] {
  return Array.from(value.matchAll(/(-?\d*\.?\d+)px/g)).map((match) => Math.abs(Number(match[1])));
}

function excepted(item: Declaration): boolean {
  return EXCEPTIONS.some((entry) => entry.file === item.file && entry.property === item.property && entry.value === item.value);
}

// The declarations that leave the scales, as "file: property: value".
export function scaleProblems(declarations: readonly Declaration[]): string[] {
  const problems: string[] = [];
  for (const item of declarations) {
    if (excepted(item)) {
      continue;
    }
    const where = `${item.file}: ${item.property}: ${item.value}`;
    if (SPACING.test(item.property) && (pxValues(item.value).some((px) => !SPACE_PX.has(px)) || RELATIVE_SPACING.test(item.value))) {
      problems.push(`${where} (spacing outside the scale)`);
    }
    if (RADIUS.test(item.property)) {
      // Every percentage radius is outside the scale unless excepted by its file, property and value.
      if (pxValues(item.value).some((px) => !RADIUS_PX.has(px)) || /\d%/.test(item.value)) {
        problems.push(`${where} (radius outside the scale)`);
      }
    }
    if (item.property === "font-size" && !TYPE_TOKEN.test(item.value) && item.value !== "inherit") {
      problems.push(`${where} (font size outside the type tokens)`);
    }
    if (COLOUR.test(item.value)) {
      problems.push(`${where} (colour literal)`);
    }
  }
  return problems;
}

function readAll(): { declarations: Declaration[]; tokens: string } {
  const declarations = cssFiles().flatMap((file) => declarationsOf(file, readFileSync(new URL(file, SOURCE), "utf8")));
  return { declarations, tokens: readFileSync(new URL(TOKENS_PATH, SOURCE), "utf8") };
}

function has(declarations: readonly Declaration[], file: string | null, property: string, value: RegExp): boolean {
  return declarations.some((item) => (file === null || item.file === file) && item.property === property && value.test(item.value));
}

// The layout measures of the page design, each with the declarations that carry it.
const MEASURES: ReadonlyArray<{ measure: string; found: (declarations: readonly Declaration[], tokens: string) => boolean }> = [
  {
    measure: "page: content width at most 1320 px, centred",
    found: (d, t) => t.includes("--content-max: 1320px;") && has(d, "styles/globals.css", "max-width", /^var\(--content-max\)$/)
      && has(d, "styles/globals.css", "margin", /^0 auto$/),
  },
  {
    measure: "page: gutter 28 px, 16 px below 820 px",
    found: (d, t) => t.includes("--gutter: 28px;") && /@media \(max-width: 819px\) \{\s*:root \{\s*--gutter: 16px;/.test(t)
      && has(d, "styles/globals.css", "padding", /var\(--gutter\)$/),
  },
  {
    measure: "top bar: at least 64 px high",
    found: (d) => has(d, "components/top-bar.module.css", "min-height", /^64px$/),
  },
  {
    measure: "top bar: search at most 420 px wide",
    found: (d) => has(d, "components/top-bar.module.css", "max-width", /^420px$/),
  },
  {
    measure: "ledger: three cells in the ratio 1.25 : 1 : 1.1",
    found: (d) => has(d, "components/ledger.module.css", "flex", /^1 1 calc\(2 \* var\(--space-cell\)\)$/)
      && has(d, "components/ledger.module.css", "flex-grow", /^1\.25$/)
      && has(d, "components/ledger.module.css", "flex-grow", /^1\.1$/)
      && has(d, "components/ledger.module.css", "flex-basis", /^calc\(2\.5 \* var\(--space-cell\)\)$/)
      && has(d, "components/ledger.module.css", "flex-basis", /^calc\(2\.2 \* var\(--space-cell\)\)$/),
  },
  {
    measure: "ledger: cell padding 22 × 26 px",
    found: (d, t) => t.includes("--space-pad: 22px;") && t.includes("--space-cell: 26px;")
      && has(d, "components/ledger.module.css", "padding", /^var\(--space-pad\) var\(--space-cell\)$/),
  },
  {
    measure: "main grid (≥ 1100 px): ratio 1.35 : 1, gap 24 px",
    found: (d, t) => t.includes("--space-6: 24px;")
      && has(d, "styles/globals.css", "grid-template-columns", /^minmax\(0, 1\.35fr\) minmax\(0, 1fr\)$/)
      && has(d, "styles/globals.css", "gap", /^var\(--space-6\)$/),
  },
  {
    measure: "panels: padding 22 × 24 px",
    found: (d) => has(d, "styles/globals.css", "padding", /^var\(--space-pad\) var\(--space-6\)$/),
  },
  {
    measure: "reason row: marker column 28 px, label, points column",
    found: (d) => has(d, "components/reason-list.module.css", "grid-template-columns", /^(28px|var\(--space-7\)) minmax\(0, 1fr\) auto$/),
  },
  {
    measure: "waterfall row: label, track and value columns in the ratio 1.1 : 2.4 : 56 px",
    found: (d) => has(d, "components/waterfall.module.css", "grid-template-columns",
      /^minmax\(0, 1\.1fr\) minmax\(0, 2\.4fr\) minmax\(56px, max-content\)$/),
  },
  {
    measure: "waterfall row: height at least 34 px",
    found: (d) => has(d, "components/waterfall.module.css", "min-height", /^34px$/),
  },
];

describe("style scales", () => {
  it("reads every CSS module and the global style file", () => {
    const files = cssFiles();
    expect(files).toContain("styles/globals.css");
    expect(files.filter((file) => file.endsWith(".module.css")).length).toBeGreaterThan(10);
    expect(files).not.toContain(TOKENS_PATH);
  });

  it("every spacing, radius, font size and colour of the styles is a token or on the scales", () => {
    expect(scaleProblems(readAll().declarations)).toEqual([]);
  });

  it("planted control: an off-scale spacing, an off-scale radius, a colour literal and a literal font size are caught", () => {
    const planted = declarationsOf("planted.module.css",
      ".a { padding: 3px var(--space-2); border-radius: 5px; color: #fff; font-size: 13px; margin: -1px; }");
    expect(scaleProblems(planted)).toHaveLength(5);
    // The same values written with the tokens are not caught.
    const tokens = declarationsOf("planted.module.css",
      ".a { padding: var(--space-hair) var(--space-2); border-radius: var(--radius-mark); color: var(--ink); font-size: var(--text-hint); }");
    expect(scaleProblems(tokens)).toEqual([]);
  });

  it("planted control: a percentage radius, an em spacing and a scaled calc spacing are caught unless named; the named literals pass", () => {
    const planted = declarationsOf("components/planted.module.css",
      ".a { border-radius: 40%; padding: 0.5em; margin-top: calc(var(--text-verdict) * 0.5); }");
    expect(scaleProblems(planted)).toHaveLength(3);
    // The same 50% radius and em room in a file that is not named are caught too.
    const unnamed = declarationsOf("components/planted.module.css",
      ".a { border-radius: 50%; padding-block: 0.25em; padding-top: calc(var(--text-verdict) * 0.25); }");
    expect(scaleProblems(unnamed)).toHaveLength(3);
    const named = [
      ...declarationsOf("components/settings-menu.module.css", ".a { border-radius: 50%; }"),
      ...declarationsOf("components/ledger.module.css", ".b { padding-block: 0.25em; padding-top: calc(var(--text-verdict) * 0.25); }"),
    ];
    expect(scaleProblems(named)).toEqual([]);
    // A sum of tokens inside calc() is not a scaled value.
    expect(scaleProblems(declarationsOf("components/planted.module.css", ".a { padding: 0 calc(var(--space-6) + var(--space-3)); }")))
      .toEqual([]);
  });

  it.each(MEASURES.map((item) => [item.measure, item] as const))("section 12 measure: %s", (_name, item) => {
    const { declarations, tokens } = readAll();
    expect(item.found(declarations, tokens)).toBe(true);
  });

  it("planted control: a waterfall column ratio other than 1.1 : 2.4 is not found as the measure", () => {
    const { declarations, tokens } = readAll();
    const changed = declarations.map((item) => (item.file === "components/waterfall.module.css" && item.property === "grid-template-columns"
      ? { ...item, value: item.value.replace("2.4fr", "2fr") }
      : item));
    const measure = MEASURES.find((item) => item.measure.startsWith("waterfall row: label"));
    expect(measure?.found(declarations, tokens)).toBe(true);
    expect(measure?.found(changed, tokens)).toBe(false);
  });
});
