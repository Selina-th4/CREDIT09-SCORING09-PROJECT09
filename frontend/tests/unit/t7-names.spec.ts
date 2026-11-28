import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative } from "node:path";
import { fileURLToPath } from "node:url";

import { describe, expect, it } from "vitest";

// No real column name appears in the interface sources or fixtures. The names are read at run time from the
// committed label document (its first table column), so the check itself holds none of them.

const ROOT = fileURLToPath(new URL("../../", import.meta.url));
const LABELS = join(ROOT, "../docs/business-labels-vi.md");
const NAME_CELL = /^\| `([A-Z][A-Z0-9_]+)` \|/;

function realNames(): string[] {
  return readFileSync(LABELS, "utf8").split("\n")
    .map((line) => NAME_CELL.exec(line)?.[1])
    .filter((name): name is string => name !== undefined);
}

function files(folder: string, pattern: RegExp): string[] {
  const found: string[] = [];
  const walk = (current: string): void => {
    for (const name of readdirSync(current)) {
      const full = join(current, name);
      if (statSync(full).isDirectory()) {
        walk(full);
      } else if (pattern.test(name)) {
        found.push(full);
      }
    }
  };
  walk(folder);
  return found;
}

export function namesIn(text: string, names: readonly string[]): string[] {
  return names.filter((name) => new RegExp(`(^|[^A-Za-z0-9_])${name}([^A-Za-z0-9_]|$)`).test(text));
}

describe("field names", () => {
  const names = realNames();

  it("reads the real names from the label document", () => {
    expect(names.length).toBeGreaterThan(0);
  });

  it("finds no real column name in the sources or the fixtures", () => {
    const checked = [
      ...files(join(ROOT, "src"), /\.(ts|tsx|css)$/),
      ...files(join(ROOT, "fixtures"), /\.json$/),
    ];
    const hits = checked.flatMap((path) =>
      namesIn(readFileSync(path, "utf8"), names).map((name) => `${relative(ROOT, path)}: ${name}`));
    expect(hits).toEqual([]);
  });

  it("planted control: a source holding a real name is caught", () => {
    const first = names[0] ?? "";
    expect(namesIn(`const field = "${first}";`, names)).toContain(first);
    expect(namesIn('const field = "truong_thu_nhap_mh";', names)).toEqual([]);
  });
});
