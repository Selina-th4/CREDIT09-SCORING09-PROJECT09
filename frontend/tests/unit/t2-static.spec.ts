import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative } from "node:path";
import { fileURLToPath } from "node:url";

import * as ts from "typescript";
import { describe, expect, it } from "vitest";

// Static boundary check on the syntax tree of the interface sources: no arithmetic or relational operator on
// non-literal operands, no Math., no number parsing or rounding call, no array sorting, filtering or reducing,
// outside the formatting module, the placement module and the tests. Each allowed exception is one line of
// t2-allow-list.txt: <path> | <construct> | <reason>.

const ROOT = fileURLToPath(new URL("../../", import.meta.url));
const EXEMPT = new Set(["src/lib/format.ts", "src/lib/input-grammar.ts", "src/lib/placement.ts"]);
const OPERATORS = new Set<ts.SyntaxKind>([
  ts.SyntaxKind.PlusToken, ts.SyntaxKind.MinusToken, ts.SyntaxKind.AsteriskToken, ts.SyntaxKind.SlashToken,
  ts.SyntaxKind.PercentToken, ts.SyntaxKind.AsteriskAsteriskToken, ts.SyntaxKind.LessThanToken,
  ts.SyntaxKind.GreaterThanToken, ts.SyntaxKind.LessThanEqualsToken, ts.SyntaxKind.GreaterThanEqualsToken,
  ts.SyntaxKind.PlusEqualsToken, ts.SyntaxKind.MinusEqualsToken, ts.SyntaxKind.AsteriskEqualsToken,
  ts.SyntaxKind.SlashEqualsToken, ts.SyntaxKind.PercentEqualsToken, ts.SyntaxKind.AsteriskAsteriskEqualsToken,
]);
const PARSING_CALLS = new Set(["parseInt", "parseFloat", "Number"]);
const REFUSED_METHODS = new Set(["toFixed", "toPrecision", "sort", "toSorted", "filter", "reduce", "reduceRight"]);

export interface Violation {
  readonly path: string;
  readonly construct: string;
}

function isLiteral(node: ts.Expression): boolean {
  return ts.isNumericLiteral(node) || ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node);
}

export function violations(path: string, text: string): Violation[] {
  const kind = path.endsWith(".tsx") ? ts.ScriptKind.TSX : ts.ScriptKind.TS;
  const source = ts.createSourceFile(path, text, ts.ScriptTarget.Latest, true, kind);
  const found: Violation[] = [];
  const add = (node: ts.Node): void => {
    found.push({ path, construct: node.getText(source) });
  };
  const visit = (node: ts.Node): void => {
    if (ts.isBinaryExpression(node) && OPERATORS.has(node.operatorToken.kind)
        && !(isLiteral(node.left) && isLiteral(node.right))) {
      add(node);
    } else if ((ts.isPrefixUnaryExpression(node) || ts.isPostfixUnaryExpression(node))
        && (node.operator === ts.SyntaxKind.PlusPlusToken || node.operator === ts.SyntaxKind.MinusMinusToken)) {
      add(node);
    } else if (ts.isPrefixUnaryExpression(node)
        && (node.operator === ts.SyntaxKind.MinusToken || node.operator === ts.SyntaxKind.PlusToken)
        && !isLiteral(node.operand)) {
      add(node);
    } else if (ts.isPropertyAccessExpression(node) && ts.isIdentifier(node.expression)
        && node.expression.text === "Math") {
      add(node);
    } else if (ts.isCallExpression(node)) {
      const callee = node.expression;
      if (ts.isIdentifier(callee) && PARSING_CALLS.has(callee.text)) {
        add(node);
      } else if (ts.isPropertyAccessExpression(callee)
          && (REFUSED_METHODS.has(callee.name.text)
            || (ts.isIdentifier(callee.expression) && callee.expression.text === "Number"
              && (callee.name.text === "parseInt" || callee.name.text === "parseFloat")))) {
        add(node);
      }
    }
    ts.forEachChild(node, visit);
  };
  visit(source);
  return found;
}

export function allowList(text: string): Violation[] {
  return text.split("\n")
    .map((line) => line.trim())
    .filter((line) => line !== "" && !line.startsWith("#"))
    .map((line) => {
      const [path = "", construct = ""] = line.split(" | ");
      return { path, construct };
    });
}

function sources(): string[] {
  const files: string[] = [];
  const walk = (folder: string): void => {
    for (const name of readdirSync(folder)) {
      const full = join(folder, name);
      if (statSync(full).isDirectory()) {
        walk(full);
      } else if (/\.(ts|tsx|mts)$/.test(name)) {
        files.push(relative(ROOT, full));
      }
    }
  };
  walk(join(ROOT, "src"));
  for (const name of readdirSync(ROOT)) {
    if (/\.config\.(ts|mts)$/.test(name)) {
      files.push(name);
    }
  }
  return files.filter((path) => !EXEMPT.has(path));
}

function unexplained(found: Violation[], allowed: Violation[]): Violation[] {
  return found.filter((v) => !allowed.some((a) => a.path === v.path && a.construct === v.construct));
}

describe("static boundary check", () => {
  it("finds no refused construct in the interface sources outside the allow-list", () => {
    const allowed = allowList(readFileSync(join(ROOT, "t2-allow-list.txt"), "utf8"));
    const found = sources().flatMap((path) => violations(path, readFileSync(join(ROOT, path), "utf8")));
    expect(unexplained(found, allowed)).toEqual([]);
  });

  it("every allow-list line names a construct that is still present", () => {
    const allowed = allowList(readFileSync(join(ROOT, "t2-allow-list.txt"), "utf8"));
    const found = sources().flatMap((path) => violations(path, readFileSync(join(ROOT, path), "utf8")));
    for (const entry of allowed) {
      expect(found.some((v) => v.path === entry.path && v.construct === entry.construct)).toBe(true);
    }
  });

  // Planted controls: each refused construct, written into a small source, must be found.
  const PLANTED: ReadonlyArray<string> = [
    "const a = b + 1;",
    "const a = b - c;",
    "const a = b * 2;",
    "const a = b / c;",
    "const a = b % 3;",
    "const a = b ** 2;",
    "const a = b < c;",
    "const a = b >= 4;",
    "a += b;",
    "i++;",
    "const a = -b;",
    "const a = Math.round(b);",
    "const a = parseFloat(b);",
    "const a = Number(b);",
    "const a = Number.parseInt(b, 10);",
    "const a = b.toFixed(2);",
    "const a = list.sort();",
    "const a = list.filter((x) => x);",
    "const a = list.reduce((x, y) => x, 0);",
    "const a = <p>{score + 1}</p>;",
  ];

  for (const snippet of PLANTED) {
    it(`planted control is refused: ${snippet}`, () => {
      expect(violations("planted.tsx", snippet).length).toBeGreaterThan(0);
    });
  }

  it("allowed constructs are not refused", () => {
    const allowedSnippet = [
      "const a = 1 + 2;",
      "const b = `${x}${y}`;",
      "const c = x === y;",
      "const d = -1;",
      "const e = list.map((x) => x);",
    ].join("\n");
    expect(violations("allowed.ts", allowedSnippet)).toEqual([]);
  });

  // Each exported function of a formatting source takes one value parameter and at most one more parameter, named
  // `language` with the type `Language`, and returns `string`; every other shape is listed as a problem.
  function formattingProblems(text: string): string[] {
    const source = ts.createSourceFile("format.ts", text, ts.ScriptTarget.Latest, true);
    const exported = source.statements.filter(ts.isFunctionDeclaration)
      .filter((fn) => fn.modifiers?.some((m) => m.kind === ts.SyntaxKind.ExportKeyword));
    const problems: string[] = exported.length === 0 ? ["no exported function"] : [];
    for (const fn of exported) {
      const name = fn.name?.getText(source) ?? "(anonymous)";
      const [, second, ...rest] = fn.parameters;
      if (fn.parameters.length === 0 || rest.length > 0) {
        problems.push(`${name}: ${fn.parameters.length} parameters`);
      }
      if (second !== undefined
          && (second.name.getText(source) !== "language" || second.type?.getText(source) !== "Language")) {
        problems.push(`${name}: second parameter ${second.getText(source)}`);
      }
      if (fn.type?.getText(source) !== "string") {
        problems.push(`${name}: returns ${fn.type?.getText(source) ?? "an inferred type"}`);
      }
    }
    return problems;
  }

  it("the formatting module exports only functions of one value (and the page language) to a string", () => {
    expect(formattingProblems(readFileSync(join(ROOT, "src/lib/format.ts"), "utf8"))).toEqual([]);
  });

  it("planted control: a second parameter of another name or type, or a third parameter, is refused", () => {
    expect(formattingProblems("export function f(value: number, language: Language = \"vi\"): string { return \"\"; }")).toEqual([]);
    expect(formattingProblems("export function f(value: number, scale: Language): string { return \"\"; }")).toHaveLength(1);
    expect(formattingProblems("export function f(value: number, language: number): string { return \"\"; }")).toHaveLength(1);
    expect(formattingProblems("export function f(value: number, language: Language, extra: number): string { return \"\"; }")).toHaveLength(1);
    expect(formattingProblems("export function f(value: number): number { return 0; }")).toHaveLength(1);
  });
});
