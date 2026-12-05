import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative } from "node:path";
import { fileURLToPath } from "node:url";

import type { ReactNode } from "react";
import * as ts from "typescript";
import { describe, expect, it } from "vitest";

import { railPlacement, waterfallPlacement } from "../../src/lib/placement";

// Static boundary check on the syntax tree of the interface sources: no arithmetic, relational or bitwise operator
// on non-literal operands, no Math (also through an alias, globalThis or a string key), no Intl number formatter, no
// number parsing or rounding call (also on any object, through an alias, or through call, apply or bind), no array
// sorting, filtering, reducing, reversing or slicing (also called by a string key or through call, apply or bind),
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
  ts.SyntaxKind.AmpersandToken, ts.SyntaxKind.BarToken, ts.SyntaxKind.CaretToken,
  ts.SyntaxKind.LessThanLessThanToken, ts.SyntaxKind.GreaterThanGreaterThanToken,
  ts.SyntaxKind.GreaterThanGreaterThanGreaterThanToken, ts.SyntaxKind.AmpersandEqualsToken,
  ts.SyntaxKind.BarEqualsToken, ts.SyntaxKind.CaretEqualsToken, ts.SyntaxKind.LessThanLessThanEqualsToken,
  ts.SyntaxKind.GreaterThanGreaterThanEqualsToken, ts.SyntaxKind.GreaterThanGreaterThanGreaterThanEqualsToken,
]);
const PARSING_CALLS = new Set(["parseInt", "parseFloat", "Number"]);
const REFUSED_METHODS = new Set([
  "toFixed", "toPrecision", "toLocaleString", "sort", "toSorted", "filter", "reduce", "reduceRight", "reverse",
  "toReversed", "slice", "splice", "toSpliced", "findLast", "flatMap",
]);
// Lookups that may select by a name or a code, refused only when their callback compares or computes numbers.
const LOOKUP_METHODS = new Set(["find", "findIndex", "findLastIndex"]);
const EQUALITY = new Set<ts.SyntaxKind>([
  ts.SyntaxKind.EqualsEqualsEqualsToken, ts.SyntaxKind.ExclamationEqualsEqualsToken, ts.SyntaxKind.EqualsEqualsToken,
  ts.SyntaxKind.ExclamationEqualsToken,
]);

// Whether a callback compares or computes numbers: an arithmetic, relational or bitwise operator, or an equality with
// a number literal.
function comparesNumbers(callback: ts.Node): boolean {
  let found = false;
  const look = (node: ts.Node): void => {
    if (found) {
      return;
    }
    if (ts.isBinaryExpression(node) && (OPERATORS.has(node.operatorToken.kind)
        || (EQUALITY.has(node.operatorToken.kind) && (ts.isNumericLiteral(node.left) || ts.isNumericLiteral(node.right))))) {
      found = true;
      return;
    }
    ts.forEachChild(node, look);
  };
  look(callback);
  return found;
}

export interface Violation {
  readonly path: string;
  readonly construct: string;
}

const BINDERS = new Set(["call", "apply", "bind"]);

// Whether an expression names a refused method or a parse function: `x.sort`, `Number.parseInt`, `parseFloat`.
function refusedName(expression: ts.Expression): boolean {
  if (ts.isIdentifier(expression)) {
    return PARSING_CALLS.has(expression.text);
  }
  return ts.isPropertyAccessExpression(expression)
    && (REFUSED_METHODS.has(expression.name.text) || PARSING_CALLS.has(expression.name.text));
}

// Whether an identifier is used as a value held in another name: the initial value of a variable, the right side of
// an assignment, or the value of an object property.
function isAliasValue(node: ts.Identifier): boolean {
  const parent = node.parent;
  return (ts.isVariableDeclaration(parent) && parent.initializer === node)
    || (ts.isBinaryExpression(parent) && parent.operatorToken.kind === ts.SyntaxKind.EqualsToken && parent.right === node)
    || (ts.isPropertyAssignment(parent) && parent.initializer === node)
    || ts.isShorthandPropertyAssignment(parent);
}

function isLiteral(node: ts.Expression): boolean {
  return ts.isNumericLiteral(node) || ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node);
}

function scriptKind(path: string): ts.ScriptKind {
  return path.endsWith(".tsx") ? ts.ScriptKind.TSX : ts.ScriptKind.TS;
}

export function violations(path: string, text: string): Violation[] {
  const source = ts.createSourceFile(path, text, ts.ScriptTarget.Latest, true, scriptKind(path));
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
    } else if (ts.isPrefixUnaryExpression(node) && node.operator === ts.SyntaxKind.TildeToken) {
      add(node);
    } else if (ts.isPrefixUnaryExpression(node)
        && (node.operator === ts.SyntaxKind.MinusToken || node.operator === ts.SyntaxKind.PlusToken)
        && !isLiteral(node.operand)) {
      add(node);
    } else if (ts.isPropertyAccessExpression(node) && ts.isIdentifier(node.expression)
        && node.expression.text === "Math") {
      add(node);
    } else if (ts.isIdentifier(node) && node.text === "Math"
        && !(ts.isPropertyAccessExpression(node.parent) && node.parent.expression === node)) {
      // Math reached through an alias or as a property of another object.
      add(node);
    } else if (ts.isPropertyAccessExpression(node) && node.name.text === "NumberFormat") {
      // The number formatter, on Intl or reached through globalThis.
      add(node);
    } else if (ts.isElementAccessExpression(node) && ts.isStringLiteral(node.argumentExpression)
        && (node.argumentExpression.text === "NumberFormat" || node.argumentExpression.text === "Math"
          || (ts.isIdentifier(node.expression) && node.expression.text === "Number"
            && (node.argumentExpression.text === "parseInt" || node.argumentExpression.text === "parseFloat")))) {
      // The number formatter, Math reached by a string key, or a parse function of Number by a string key.
      add(node);
    } else if (ts.isIdentifier(node) && PARSING_CALLS.has(node.text) && isAliasValue(node)) {
      // A parse function or Number held in another name, so a later call by that name is not seen.
      add(node);
    } else if (ts.isNewExpression(node) && ts.isIdentifier(node.expression) && node.expression.text === "Number") {
      add(node);
    } else if (ts.isIdentifier(node) && node.text === "Number" && ts.isCallExpression(node.parent)
        && node.parent.arguments.some((argument) => argument === node)) {
      // Number passed as a callback reads every element as a number.
      add(node);
    } else if (ts.isCallExpression(node)) {
      const callee = node.expression;
      const callback = node.arguments[0];
      if (ts.isIdentifier(callee) && PARSING_CALLS.has(callee.text)) {
        add(node);
      } else if (ts.isPropertyAccessExpression(callee)
          && (REFUSED_METHODS.has(callee.name.text) || PARSING_CALLS.has(callee.name.text)
            || (ts.isIdentifier(callee.expression) && callee.expression.text === "Number"
              && (callee.name.text === "parseInt" || callee.name.text === "parseFloat")))) {
        // A refused method, or a parse function or Number called on any object (globalThis, window, Number).
        add(node);
      } else if (ts.isPropertyAccessExpression(callee) && BINDERS.has(callee.name.text)
          && refusedName(callee.expression)) {
        // A refused method or a parse function reached through call, apply or bind.
        add(node);
      } else if (ts.isPropertyAccessExpression(callee) && LOOKUP_METHODS.has(callee.name.text)
          && callback !== undefined && comparesNumbers(callback)) {
        add(node);
      } else if (ts.isElementAccessExpression(callee) && ts.isStringLiteral(callee.argumentExpression)
          && REFUSED_METHODS.has(callee.argumentExpression.text)) {
        add(node);
      }
    }
    ts.forEachChild(node, visit);
  };
  visit(source);
  return found;
}

// A value of the placement module may be used only in a `style`, `className` or `key` attribute (or tested against
// null): it is never printed. The placement functions and types are those imported by name or reached through a
// namespace import of the module. An expression holds a placement value when it is a call of a placement function, a
// name bound to a placement value, a member of such, a conditional, `??` or `||` choosing among such, a method call on
// such (except `map`, `flatMap` and `forEach`; a `map` or `flatMap` call holds one when its callback returns one), a
// call with a non-function argument that holds one, an array, object, spread or template literal with a part that
// holds one, or an `await` of such. The names bound to a placement value are the variables and `for…of` variables set
// from such an expression, the parameters typed with a placement type, the parameters of every callback passed to a
// method call on a placement value, and every name assigned such an expression (destructured names included). Every
// JSX child expression and every attribute of a page element other than `style`, `className` and `key` (React takes
// the key and never writes it to the page) is followed to what it prints (through conditionals, `&&`, `||`, `??` and
// `.map` callbacks); a printed expression that names a placement value or holds a call of a placement function is a
// violation. Outside JSX, an assignment to a member or element whose right side holds a placement value, and a call of
// a page-writing method or `alert` with an argument that holds one, are violations. A placement value passed to a
// component passes only when the same file declares that component with the receiving parameter typed with a
// placement type, so the value is followed inside it; a spread attribute of a placement value is a violation.
const PLACEMENT_MODULE = /(^|\/)placement$/;
const ALLOWED_ATTRIBUTES = new Set(["style", "className", "key"]);
// Methods on a placement value whose result does not hold one by itself.
const ELEMENT_METHODS = new Set(["map", "flatMap", "forEach"]);
const MAPPING_METHODS = new Set(["map", "flatMap"]);
// Calls that write their arguments to the page outside JSX.
const PAGE_WRITES = new Set([
  "setAttribute", "setAttributeNS", "append", "prepend", "after", "before", "replaceWith", "replaceChildren",
  "insertAdjacentText", "insertAdjacentHTML", "write", "writeln", "alert",
]);

function unwrap(expression: ts.Expression): ts.Expression {
  let node = expression;
  while (ts.isParenthesizedExpression(node) || ts.isAsExpression(node) || ts.isNonNullExpression(node)
      || ts.isSatisfiesExpression(node)) {
    node = node.expression;
  }
  return node;
}

function isFunctionValue(expression: ts.Expression): boolean {
  const node = unwrap(expression);
  return ts.isArrowFunction(node) || ts.isFunctionExpression(node);
}

export function printedPlacementValues(path: string, text: string): Violation[] {
  const source = ts.createSourceFile(path, text, ts.ScriptTarget.Latest, true, scriptKind(path));
  const functions = new Set<string>();
  const types = new Set<string>();
  const namespaces = new Set<string>();
  for (const statement of source.statements) {
    if (ts.isImportDeclaration(statement) && ts.isStringLiteral(statement.moduleSpecifier)
        && PLACEMENT_MODULE.test(statement.moduleSpecifier.text)) {
      const clause = statement.importClause;
      const bindings = clause?.namedBindings;
      if (clause !== undefined && bindings !== undefined && ts.isNamedImports(bindings)) {
        for (const element of bindings.elements) {
          const typeOnly = clause.isTypeOnly || element.isTypeOnly;
          (typeOnly ? types : functions).add(element.name.text);
        }
      } else if (bindings !== undefined && ts.isNamespaceImport(bindings)) {
        namespaces.add(bindings.name.text);
      }
    }
  }
  if (functions.size === 0 && types.size === 0 && namespaces.size === 0) {
    return [];
  }
  const derived = new Set<string>();
  const bind = (name: ts.BindingName): void => {
    if (ts.isIdentifier(name)) {
      derived.add(name.text);
      return;
    }
    for (const element of name.elements) {
      if (!ts.isOmittedExpression(element)) {
        bind(element.name);
      }
    }
  };
  const namesType = (node: ts.TypeNode | undefined): boolean => {
    if (node === undefined) {
      return false;
    }
    const typeText = node.getText(source);
    return [...types].some((name) => new RegExp(`\\b${name}\\b`).test(typeText))
      || [...namespaces].some((name) => new RegExp(`\\b${name}\\.`).test(typeText));
  };
  // A call of a placement function, by its imported name or through a namespace import.
  const placementCall = (node: ts.Node): boolean => {
    if (!ts.isCallExpression(node)) {
      return false;
    }
    const callee = unwrap(node.expression);
    if (ts.isIdentifier(callee)) {
      return functions.has(callee.text);
    }
    return ts.isPropertyAccessExpression(callee) && ts.isIdentifier(callee.expression)
      && namespaces.has(callee.expression.text);
  };
  const collect = (node: ts.Node): void => {
    if (ts.isVariableDeclaration(node) && node.initializer !== undefined && placementCall(unwrap(node.initializer))) {
      bind(node.name);
    }
    if ((ts.isParameter(node) || ts.isVariableDeclaration(node)) && namesType(node.type)) {
      bind(node.name);
    }
    ts.forEachChild(node, collect);
  };
  collect(source);

  const holdsPlacement = (expression: ts.Expression): boolean => {
    const node = unwrap(expression);
    if (ts.isIdentifier(node)) {
      return derived.has(node.text);
    }
    if (ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node)) {
      return holdsPlacement(node.expression);
    }
    if (ts.isConditionalExpression(node)) {
      return holdsPlacement(node.whenTrue) || holdsPlacement(node.whenFalse);
    }
    if (ts.isBinaryExpression(node) && (node.operatorToken.kind === ts.SyntaxKind.BarBarToken
        || node.operatorToken.kind === ts.SyntaxKind.QuestionQuestionToken)) {
      return holdsPlacement(node.left) || holdsPlacement(node.right);
    }
    if (ts.isAwaitExpression(node) || ts.isSpreadElement(node)) {
      return holdsPlacement(node.expression);
    }
    if (ts.isArrayLiteralExpression(node)) {
      return node.elements.some((element) => !ts.isOmittedExpression(element) && holdsPlacement(element));
    }
    if (ts.isObjectLiteralExpression(node)) {
      return node.properties.some((property) => (ts.isPropertyAssignment(property) && holdsPlacement(property.initializer))
        || (ts.isShorthandPropertyAssignment(property) && derived.has(property.name.text))
        || (ts.isSpreadAssignment(property) && holdsPlacement(property.expression)));
    }
    if (ts.isTemplateExpression(node)) {
      return node.templateSpans.some((span) => holdsPlacement(span.expression));
    }
    if (!ts.isCallExpression(node)) {
      return false;
    }
    if (placementCall(node)) {
      return true;
    }
    const callee = unwrap(node.expression);
    if ((ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee)) && holdsPlacement(callee.expression)) {
      const method = ts.isPropertyAccessExpression(callee) ? callee.name.text : "";
      if (!ELEMENT_METHODS.has(method) || (MAPPING_METHODS.has(method) && returnsPlacement(node.arguments[0]))) {
        return true;
      }
    }
    return node.arguments.some((argument) => !isFunctionValue(argument) && holdsPlacement(argument));
  };
  // A callback whose returned expression holds a placement value (nested functions are not followed).
  const returnsPlacement = (callback: ts.Expression | undefined): boolean => {
    const fn = callback === undefined ? undefined : unwrap(callback);
    if (fn === undefined || !(ts.isArrowFunction(fn) || ts.isFunctionExpression(fn))) {
      return false;
    }
    if (!ts.isBlock(fn.body)) {
      return holdsPlacement(fn.body);
    }
    let hit = false;
    const returns = (inner: ts.Node): void => {
      if (hit) {
        return;
      }
      if (ts.isReturnStatement(inner) && inner.expression !== undefined) {
        hit = holdsPlacement(inner.expression);
      } else if (!ts.isFunctionLike(inner)) {
        ts.forEachChild(inner, returns);
      }
    };
    ts.forEachChild(fn.body, returns);
    return hit;
  };
  const aliases = (node: ts.Node): void => {
    if (ts.isVariableDeclaration(node) && node.initializer !== undefined && holdsPlacement(node.initializer)) {
      bind(node.name);
    }
    if (ts.isCallExpression(node)) {
      const callee = unwrap(node.expression);
      if ((ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee)) && holdsPlacement(callee.expression)) {
        for (const argument of node.arguments) {
          const callback = unwrap(argument);
          if (ts.isArrowFunction(callback) || ts.isFunctionExpression(callback)) {
            for (const parameter of callback.parameters) {
              bind(parameter.name);
            }
          }
        }
      }
    }
    if (ts.isForOfStatement(node) && holdsPlacement(node.expression)) {
      const target = node.initializer;
      if (ts.isVariableDeclarationList(target)) {
        for (const declaration of target.declarations) {
          bind(declaration.name);
        }
      } else if (ts.isIdentifier(target)) {
        derived.add(target.text);
      }
    }
    if (ts.isBinaryExpression(node) && node.operatorToken.kind === ts.SyntaxKind.EqualsToken
        && ts.isIdentifier(node.left) && holdsPlacement(node.right)) {
      derived.add(node.left.text);
    }
    ts.forEachChild(node, aliases);
  };
  // Repeated until no new name is bound, so the order of the declarations does not matter.
  for (let bound = -1; bound !== derived.size;) {
    bound = derived.size;
    aliases(source);
  }

  // The components declared in this file, each with the props its first parameter types with a placement type.
  const typedProps = new Map<string, Set<string>>();
  const recordComponent = (name: string, fn: ts.SignatureDeclaration): void => {
    const first = fn.parameters[0];
    const props = new Set<string>();
    if (first?.type !== undefined && ts.isTypeLiteralNode(first.type)) {
      for (const member of first.type.members) {
        if (ts.isPropertySignature(member) && namesType(member.type)) {
          props.add(member.name.getText(source));
        }
      }
    }
    typedProps.set(name, props);
  };
  const components = (node: ts.Node): void => {
    if (ts.isFunctionDeclaration(node) && node.name !== undefined) {
      recordComponent(node.name.text, node);
    } else if (ts.isVariableDeclaration(node) && ts.isIdentifier(node.name) && node.initializer !== undefined
        && (ts.isArrowFunction(node.initializer) || ts.isFunctionExpression(node.initializer))) {
      recordComponent(node.name.text, node.initializer);
    }
    ts.forEachChild(node, components);
  };
  components(source);

  const names = (node: ts.Node): boolean => {
    if ((ts.isIdentifier(node) && derived.has(node.text)) || placementCall(node)) {
      return true;
    }
    let hit = false;
    ts.forEachChild(node, (child) => {
      if (!hit && names(child)) {
        hit = true;
      }
    });
    return hit;
  };
  const found: Violation[] = [];
  const printed = (expression: ts.Expression): void => {
    const node = unwrap(expression);
    if (ts.isConditionalExpression(node)) {
      printed(node.whenTrue);
      printed(node.whenFalse);
      return;
    }
    if (ts.isBinaryExpression(node) && node.operatorToken.kind === ts.SyntaxKind.AmpersandAmpersandToken) {
      printed(node.right);
      return;
    }
    if (ts.isBinaryExpression(node) && (node.operatorToken.kind === ts.SyntaxKind.BarBarToken
        || node.operatorToken.kind === ts.SyntaxKind.QuestionQuestionToken)) {
      printed(node.left);
      printed(node.right);
      return;
    }
    if (ts.isJsxElement(node) || ts.isJsxSelfClosingElement(node) || ts.isJsxFragment(node)) {
      // Its own child expressions are visited as JSX children; its attributes are not printed text.
      return;
    }
    if (ts.isCallExpression(node) && ts.isPropertyAccessExpression(node.expression)
        && node.expression.name.text === "map") {
      const callback = node.arguments[0];
      if (callback !== undefined && (ts.isArrowFunction(callback) || ts.isFunctionExpression(callback))) {
        if (names(node.expression.expression)) {
          for (const parameter of callback.parameters) {
            bind(parameter.name);
          }
        }
        if (ts.isArrowFunction(callback) && !ts.isBlock(callback.body)) {
          printed(callback.body);
          return;
        }
        const returns = (inner: ts.Node): void => {
          if (ts.isReturnStatement(inner) && inner.expression !== undefined) {
            printed(inner.expression);
          } else if (!ts.isFunctionLike(inner)) {
            ts.forEachChild(inner, returns);
          }
        };
        ts.forEachChild(callback.body, returns);
        return;
      }
    }
    if (names(node)) {
      found.push({ path, construct: node.getText(source) });
    }
  };
  const visit = (node: ts.Node): void => {
    if (ts.isJsxExpression(node) && node.expression !== undefined
        && (ts.isJsxElement(node.parent) || ts.isJsxFragment(node.parent))) {
      printed(node.expression);
    }
    if (ts.isJsxAttribute(node) && node.initializer !== undefined && ts.isJsxExpression(node.initializer)
        && node.initializer.expression !== undefined) {
      const attribute = node.name.getText(source);
      const tag = node.parent.parent.tagName;
      const component = !ts.isIdentifier(tag) || /^[A-Z]/.test(tag.text);
      if (!component) {
        if (!ALLOWED_ATTRIBUTES.has(attribute)) {
          printed(node.initializer.expression);
        }
      } else if (names(node.initializer.expression) && !(typedProps.get(tag.getText(source))?.has(attribute) ?? false)) {
        found.push({ path, construct: node.getText(source) });
      }
    }
    if (ts.isJsxSpreadAttribute(node) && names(node.expression)) {
      found.push({ path, construct: node.getText(source) });
    }
    if (ts.isBinaryExpression(node) && node.operatorToken.kind >= ts.SyntaxKind.FirstAssignment
        && node.operatorToken.kind <= ts.SyntaxKind.LastAssignment) {
      const target = unwrap(node.left);
      if ((ts.isPropertyAccessExpression(target) || ts.isElementAccessExpression(target)) && holdsPlacement(node.right)) {
        found.push({ path, construct: node.getText(source) });
      }
    }
    if (ts.isCallExpression(node)) {
      const callee = unwrap(node.expression);
      const method = ts.isIdentifier(callee) ? callee.text : ts.isPropertyAccessExpression(callee) ? callee.name.text : "";
      if (PAGE_WRITES.has(method) && node.arguments.some((argument) => holdsPlacement(argument))) {
        found.push({ path, construct: node.getText(source) });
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
    "const a = b | 0;",
    "const a = b & 1;",
    "const a = b ^ c;",
    "const a = b << 1;",
    "const a = b >> 1;",
    "const a = b >>> 0;",
    "a |= b;",
    "const a = ~~b;",
    "const a = n.toLocaleString();",
    "const f = new Intl.NumberFormat(\"vi-VN\");",
    "const a = list.reverse();",
    "const a = list.toReversed();",
    "const a = list.slice(1);",
    "list.splice(0, 1);",
    "const M = Math;",
    "const r = globalThis.Math.round(b);",
    "const a = list[\"sort\"]();",
    "const a = b <= c;",
    "const a = b > c;",
    "a -= b;",
    "a *= b;",
    "a /= b;",
    "a %= b;",
    "a **= b;",
    "a &= b;",
    "a ^= b;",
    "a <<= b;",
    "a >>= b;",
    "a >>>= b;",
    "i--;",
    "const a = +b;",
    "const a = b.toPrecision(3);",
    "const a = list.toSorted();",
    "const a = list.reduceRight((x, y) => x, 0);",
    "const a = parseInt(b, 10);",
    "const a = Number.parseFloat(b);",
    "const a = list.findLast((x) => x);",
    "const a = list.flatMap((x) => [x]);",
    "const a = list.toSpliced(0, 1);",
    "const a = list.sort.call(other);",
    "const a = list.filter.apply(other, [keep]);",
    "const f = new globalThis.Intl.NumberFormat(\"vi-VN\");",
    "const f = new Intl[\"NumberFormat\"](\"vi-VN\");",
    "const a = new Number(b);",
    "const a = list.map(Number);",
    "const a = Number[\"parseFloat\"](b);",
    "const a = list.find((x) => x.rank === 1);",
    "const a = list.findIndex((x) => x.points > limit);",
    "const a = globalThis.parseFloat(b);",
    "const a = window.parseInt(b, 10);",
    "const a = globalThis.Number(b);",
    "const N = Number;",
    "const p = parseFloat;",
    "const r = globalThis[\"Math\"].round(b);",
    "const a = Number.parseInt.call(null, b, 10);",
    "const s = list.sort.bind(list)();",
    "const a = list.findLastIndex((x) => x.points > limit);",
    "const a = Number[\"parseInt\"](b, 10);",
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
      "const f = table[key]?.(values);",
      "const g = list.find((x) => x.name === key);",
      "const h = list.findIndex((x) => x.code === code);",
    ].join("\n");
    expect(violations("allowed.ts", allowedSnippet)).toEqual([]);
  });

  it("a placement style cannot be printed or read as text (each marked line is a type error the typecheck expects)", () => {
    const placed = waterfallPlacement({ start: 10, bars: [5, -3], clipped: false });
    const rail = railPlacement({ hardLow: 0, hardHigh: 10, warningLow: 2, warningHigh: 8, base: 5, typed: null });
    // @ts-expect-error a placement style is not a node that can be printed
    const printed: ReactNode = placed.start.style;
    // @ts-expect-error a member of a bar style cannot be read as text
    const left: string = placed.start.style["--bar-left"];
    // @ts-expect-error a member of a marker style cannot be read as text
    const marker: string | undefined = rail.base?.["--marker-left"];
    expect([printed, left, marker]).toHaveLength(3);
  });

  it("no source prints a value of the placement module", () => {
    const found = sources().flatMap((path) => printedPlacementValues(path, readFileSync(join(ROOT, path), "utf8")));
    expect(found).toEqual([]);
  });

  it("planted control: a printed placement value is refused, a style or className use is not", () => {
    const head = "import { waterfallPlacement, gradeSteps, type BarPlacement } from \"../lib/placement\";\n";
    const printedBar = `${head}const placed = waterfallPlacement(x);\nconst a = <span>{placed.start.style["--bar-left"]}</span>;`;
    const printedParam = `${head}function F({ p }: { p: BarPlacement }) { return <b>{p.tone}</b>; }`;
    const printedStep = `${head}const steps = gradeSteps(1, 3);\nconst a = <p>{steps.map((step) => step)}</p>;`;
    const styled = `${head}const placed = waterfallPlacement(x);\n`
      + "const a = <p>{placed === null ? null : <span style={placed.start.style} className={placed.start.tone} />}</p>;";
    const stepped = `${head}const steps = gradeSteps(1, 3);\n`
      + "const a = <p>{steps === null ? null : steps.map((step) => <span key={step} className={step} />)}</p>;";
    expect(printedPlacementValues("planted.tsx", printedBar).length).toBeGreaterThan(0);
    expect(printedPlacementValues("planted.tsx", printedParam).length).toBeGreaterThan(0);
    expect(printedPlacementValues("planted.tsx", printedStep).length).toBeGreaterThan(0);
    expect(printedPlacementValues("planted.tsx", styled)).toEqual([]);
    expect(printedPlacementValues("planted.tsx", stepped)).toEqual([]);
  });

  // Planted controls: a placement value reaching the page through an attribute, a spread, a component prop, another
  // name, a namespace import, a call, a name set inside a `.map` callback, a method or helper result, a loop variable,
  // a callback parameter, or a write to the page outside JSX, each written into a small source, must be found.
  const PLACEMENT_HEAD = "import { waterfallPlacement, gradeSteps, type BarPlacement } from \"../lib/placement\";\n";
  const NAMESPACE_HEAD = "import * as P from \"../lib/placement\";\n";
  const PLACED = `${PLACEMENT_HEAD}const placed = waterfallPlacement(x);\n`;
  const PLANTED_PLACEMENT: ReadonlyArray<readonly [string, string]> = [
    ["an accessible name", `${PLACED}const a = <span aria-label={placed.start.tone} />;`],
    ["a title from a typed parameter", `${PLACEMENT_HEAD}function F({ p }: { p: BarPlacement }) { return <i title={p.tone} />; }`],
    ["a name set from a member", `${PLACED}const s = placed.start;\nconst a = <b>{s.tone}</b>;`],
    ["a destructured name", `${PLACED}const { start } = placed;\nconst a = <b>{start.tone}</b>;`],
    ["a spread attribute", `${PLACED}const a = <span {...placed.start} />;`],
    ["a prop of a component not declared in the file", `${PLACED}const a = <Other value={placed.start} />;`],
    ["a namespace import", `${NAMESPACE_HEAD}const placed = P.waterfallPlacement(x);\nconst a = <b>{placed.start.tone}</b>;`],
    ["a parameter typed through a namespace import", `${NAMESPACE_HEAD}function F({ p }: { p: P.BarPlacement }) { return <b>{p.tone}</b>; }`],
    ["a member of a call", `${PLACEMENT_HEAD}const a = <b>{waterfallPlacement(input).start.tone}</b>;`],
    ["a name set from a member of a call", `${PLACEMENT_HEAD}const s = waterfallPlacement(input).start;\nconst a = <b>{s}</b>;`],
    ["the list a call returns", `${PLACEMENT_HEAD}const a = <p>{gradeSteps(1, 3)}</p>;`],
    [
      "a name set inside a map callback",
      `${PLACED}const a = <p>{placed.bars.map((bar) => { const t = bar.tone; return <b>{t}</b>; })}</p>;`,
    ],
    ["the result of a find call", `${PLACED}const first = placed.bars.find(() => true);\nconst a = <b>{first?.tone}</b>;`],
    ["the result of an at call", `${PLACED}const bar = placed.bars.at(0);\nconst a = <b>{bar?.tone}</b>;`],
    ["an Array.from copy", `${PLACED}const bars = Array.from(placed.bars);\nconst a = <b>{bars[0]?.tone}</b>;`],
    ["the list Object.values returns", `${PLACED}const parts = Object.values(placed.start);\nconst a = <b>{parts.join(" ")}</b>;`],
    [
      "the result of a helper of the file",
      `${PLACED}const toneOf = (p: unknown) => String(p);\nconst t = toneOf(placed.start);\nconst a = <b>{t}</b>;`,
    ],
    ["a for-of loop variable", `${PLACED}function F() { for (const bar of placed.bars) { return <b>{bar.tone}</b>; } return null; }`],
    ["a forEach callback parameter", `${PLACED}const out: unknown[] = [];\nplaced.bars.forEach((bar) => { out.push(<b>{bar.tone}</b>); });`],
    [
      "a name set inside a some callback",
      `${PLACED}let t = "";\nplaced.bars.some((bar) => { t = bar.tone; return true; });\nconst a = <b>{t}</b>;`,
    ],
    ["a write to the document title", `${PLACED}function F() { document.title = placed.start.tone; return null; }`],
    ["an attribute set by a DOM call", `${PLACED}function F(el: HTMLElement) { el.setAttribute("title", placed.start.tone); return null; }`],
  ];

  for (const [name, snippet] of PLANTED_PLACEMENT) {
    it(`planted control: a placement value printed through ${name} is refused`, () => {
      expect(printedPlacementValues("planted.tsx", snippet).length, snippet).toBeGreaterThan(0);
    });
  }

  it("a placement value in style, className or key, or passed to a component of the same file typed for it, is not refused", () => {
    const styled = `${PLACED}const a = <p>{placed === null ? null : <span style={placed.start.style} className={placed.start.tone} />}</p>;`;
    const stepped = `${PLACEMENT_HEAD}const steps = gradeSteps(1, 3);\n`
      + "const a = <p>{steps === null ? null : steps.map((step) => <span key={step} className={step} />)}</p>;";
    const typed = `${PLACED}function Bar({ placement }: { placement: BarPlacement | null }) {\n`
      + "  return <span className={placement === null ? undefined : placement.tone} />;\n}\n"
      + "const a = <p><Bar placement={placed.start} /></p>;";
    for (const snippet of [styled, stepped, typed]) {
      expect(printedPlacementValues("planted.tsx", snippet), snippet).toEqual([]);
    }
  });

  it("a placement value of a namespace import, or a name set inside a map callback, used only in style, className or key is not refused", () => {
    const namespaced = `${NAMESPACE_HEAD}const placed = P.waterfallPlacement(x);\n`
      + "const a = <span style={placed.start.style} className={placed.start.tone} />;";
    const mapped = `${PLACED}const a = <p>{placed.bars.map((bar, index) => { const t = bar.tone; `
      + "return <span key={`${index}`} className={t} />; })}</p>;";
    for (const snippet of [namespaced, mapped]) {
      expect(printedPlacementValues("planted.tsx", snippet), snippet).toEqual([]);
    }
  });

  it("a placement value taken by a find call, a for-of loop or a forEach callback and used only in className or style is not refused", () => {
    const found = `${PLACED}const first = placed.bars.find(() => true);\nconst a = <span className={first?.tone} />;`;
    const looped = `${PLACED}function F() { for (const bar of placed.bars) { return <span style={bar.style} />; } return null; }`;
    const each = `${PLACED}const out: unknown[] = [];\nplaced.bars.forEach((bar) => { out.push(<span className={bar.tone} />); });`;
    for (const snippet of [found, looped, each]) {
      expect(printedPlacementValues("planted.tsx", snippet), snippet).toEqual([]);
    }
  });

  // The exported functions of a source: function declarations and exported constants holding a function.
  function exportedFunctions(source: ts.SourceFile): Array<{ name: string; fn: ts.SignatureDeclaration }> {
    const exported = (statement: ts.Statement): boolean =>
      ts.canHaveModifiers(statement) && (ts.getModifiers(statement) ?? []).some((m) => m.kind === ts.SyntaxKind.ExportKeyword);
    const list: Array<{ name: string; fn: ts.SignatureDeclaration }> = [];
    for (const statement of source.statements) {
      if (ts.isFunctionDeclaration(statement) && exported(statement)) {
        list.push({ name: statement.name?.getText(source) ?? "(anonymous)", fn: statement });
      } else if (ts.isVariableStatement(statement) && exported(statement)) {
        for (const declaration of statement.declarationList.declarations) {
          const init = declaration.initializer;
          if (init !== undefined && (ts.isArrowFunction(init) || ts.isFunctionExpression(init))) {
            list.push({ name: declaration.name.getText(source), fn: init });
          }
        }
      }
    }
    return list;
  }

  // Each exported function takes one value parameter and at most one more parameter, named `language` with the type
  // `Language`, and returns the named type; every other shape is listed as a problem.
  function shapeProblems(text: string, returns: string): string[] {
    const source = ts.createSourceFile("module.ts", text, ts.ScriptTarget.Latest, true);
    const exported = exportedFunctions(source);
    const problems: string[] = exported.length === 0 ? ["no exported function"] : [];
    for (const { name, fn } of exported) {
      const [, second, ...rest] = fn.parameters;
      if (fn.parameters.length === 0 || rest.length > 0) {
        problems.push(`${name}: ${fn.parameters.length} parameters`);
      }
      if (second !== undefined
          && (second.name.getText(source) !== "language" || second.type?.getText(source) !== "Language")) {
        problems.push(`${name}: second parameter ${second.getText(source)}`);
      }
      if (fn.type?.getText(source) !== returns) {
        problems.push(`${name}: returns ${fn.type?.getText(source) ?? "an inferred type"}`);
      }
    }
    return problems;
  }

  function formattingProblems(text: string): string[] {
    return shapeProblems(text, "string");
  }

  it("the formatting module exports only functions of one value (and the page language) to a string", () => {
    expect(formattingProblems(readFileSync(join(ROOT, "src/lib/format.ts"), "utf8"))).toEqual([]);
  });

  it("the input grammar (part of the formatting module) exports only functions of one text (and the page language)", () => {
    expect(shapeProblems(readFileSync(join(ROOT, "src/lib/input-grammar.ts"), "utf8"), "TypedValue")).toEqual([]);
  });

  // The placement module exports only its three placement functions and nothing else; none of them returns a text,
  // a bare number or an untyped value.
  const PLACEMENT_EXPORTS = ["gradeSteps", "railPlacement", "waterfallPlacement"];

  function placementProblems(text: string): string[] {
    const source = ts.createSourceFile("placement.ts", text, ts.ScriptTarget.Latest, true);
    const exported = exportedFunctions(source);
    const problems: string[] = [];
    const names = exported.map((item) => item.name);
    for (const name of PLACEMENT_EXPORTS) {
      if (!names.includes(name)) {
        problems.push(`${name} is not exported`);
      }
    }
    for (const { name, fn } of exported) {
      const returns = fn.type?.getText(source) ?? "";
      if (!PLACEMENT_EXPORTS.includes(name)) {
        problems.push(`${name} is exported`);
      }
      if (returns === "" || /\b(string|number|any|unknown)\b/.test(returns)) {
        problems.push(`${name}: returns ${returns === "" ? "an inferred type" : returns}`);
      }
    }
    for (const statement of source.statements) {
      const exportedStatement = ts.canHaveModifiers(statement)
        && (ts.getModifiers(statement) ?? []).some((m) => m.kind === ts.SyntaxKind.ExportKeyword);
      if (exportedStatement && ts.isVariableStatement(statement)) {
        for (const declaration of statement.declarationList.declarations) {
          const init = declaration.initializer;
          if (init === undefined || !(ts.isArrowFunction(init) || ts.isFunctionExpression(init))) {
            problems.push(`${declaration.name.getText(source)} is an exported value`);
          }
        }
      }
    }
    return problems;
  }

  it("the placement module exports only its three placement functions, none returning a text or a bare number", () => {
    expect(placementProblems(readFileSync(join(ROOT, "src/lib/placement.ts"), "utf8"))).toEqual([]);
  });

  it("planted control: an exported text function or an exported value of the placement module is refused", () => {
    const text = readFileSync(join(ROOT, "src/lib/placement.ts"), "utf8");
    expect(placementProblems(`${text}\nexport function percentText(fraction: number): string { return ""; }\n`).length)
      .toBeGreaterThan(0);
    expect(placementProblems(`${text}\nexport const SCALE = 100;\n`).length).toBeGreaterThan(0);
  });

  it("planted control: a second parameter of another name or type, or a third parameter, is refused", () => {
    expect(formattingProblems("export function f(value: number, language: Language = \"vi\"): string { return \"\"; }")).toEqual([]);
    expect(formattingProblems("export function f(value: number, scale: Language): string { return \"\"; }")).toHaveLength(1);
    expect(formattingProblems("export function f(value: number, language: number): string { return \"\"; }")).toHaveLength(1);
    expect(formattingProblems("export function f(value: number, language: Language, extra: number): string { return \"\"; }")).toHaveLength(1);
    expect(formattingProblems("export function f(value: number): number { return 0; }")).toHaveLength(1);
    expect(formattingProblems("export const f = (value: number, extra: number): string => \"\";")).toHaveLength(1);
    expect(formattingProblems("export const f = (value: number): number => 0;")).toHaveLength(1);
    expect(shapeProblems("export function r(typed: string, language: Language = \"vi\"): TypedValue { return x; }", "TypedValue"))
      .toEqual([]);
    expect(shapeProblems("export function r(typed: string, extra: number): TypedValue { return x; }", "TypedValue"))
      .toHaveLength(1);
  });
});
