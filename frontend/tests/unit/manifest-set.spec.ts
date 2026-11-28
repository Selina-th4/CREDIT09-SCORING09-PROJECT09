import { readFileSync } from "node:fs";

import { describe, expect, it } from "vitest";

// The direct packages and exact versions approved for this folder; the manifest must hold exactly these.
const APPROVED: Readonly<Record<string, string>> = {
  next: "16.4.6",
  react: "19.3.1",
  "react-dom": "19.3.1",
  "server-only": "0.0.1",
  "@axe-core/playwright": "4.14.0",
  "@playwright/test": "1.65.1",
  "@types/node": "22.20.5",
  "@types/react": "19.3.0",
  "@types/react-dom": "19.3.0",
  typescript: "6.0.3",
  vitest: "5.1.0",
};

const EXACT_VERSION = /^\d+\.\d+\.\d+$/;

interface Manifest {
  dependencies?: Record<string, string>;
  devDependencies?: Record<string, string>;
  peerDependencies?: Record<string, string>;
  optionalDependencies?: Record<string, string>;
  engines?: Record<string, string>;
}

const manifest = JSON.parse(readFileSync(new URL("../../package.json", import.meta.url), "utf8")) as Manifest;

describe("the manifest package set", () => {
  it("declares exactly the approved direct packages at their exact versions", () => {
    const declared = { ...manifest.dependencies, ...manifest.devDependencies };
    expect(declared).toEqual(APPROVED);
  });

  it("names no package twice and holds no other dependency list", () => {
    const runtime = Object.keys(manifest.dependencies ?? {});
    const development = Object.keys(manifest.devDependencies ?? {});
    expect(runtime.filter((name) => development.includes(name))).toEqual([]);
    expect(manifest.peerDependencies).toBeUndefined();
    expect(manifest.optionalDependencies).toBeUndefined();
  });

  it("uses exact versions only", () => {
    for (const version of Object.values({ ...manifest.dependencies, ...manifest.devDependencies })) {
      expect(version).toMatch(EXACT_VERSION);
    }
  });

  it("pins the Node.js version", () => {
    expect(manifest.engines).toEqual({ node: "22.12.0" });
  });
});
