import { describe, expect, it } from "vitest";

import { COPY_EN, COPY_VI, GRADE_NAMES_EN, OWN_SENTENCES, OWN_SENTENCES_EN } from "../../src/lib/copy";

// The two text sets hold the same keys, no empty text, and no Vietnamese letter in an English text. Planted controls
// show that each check catches what it guards.

const VIETNAMESE_LETTER = /[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]/i;

function keyDifference(left: object, right: object): string[] {
  const a = Object.keys(left);
  const b = Object.keys(right);
  return [...a.filter((key) => !b.includes(key)), ...b.filter((key) => !a.includes(key))];
}

function emptyKeys(set: Readonly<Record<string, string>>): string[] {
  return Object.entries(set).filter(([, text]) => text.trim() === "").map(([key]) => key);
}

function vietnameseKeys(set: Readonly<Record<string, string>>): string[] {
  return Object.entries(set).filter(([, text]) => VIETNAMESE_LETTER.test(text)).map(([key]) => key);
}

// Every own sentence of a set, with and without its values, both sides.
function ownTexts(set: typeof OWN_SENTENCES): Record<string, string> {
  const texts: Record<string, string> = {};
  for (const [code, template] of Object.entries(set)) {
    texts[`${code}:values`] = template({ field: "F", base: "B", a: "1", b: "2", identifier: "X" }, "base");
    texts[`${code}:none`] = template({}, null);
  }
  return texts;
}

describe("copy parity", () => {
  it("both interface text sets hold the same keys and no empty text", () => {
    expect(keyDifference(COPY_VI, COPY_EN)).toEqual([]);
    expect(emptyKeys({ ...COPY_VI })).toEqual([]);
    expect(emptyKeys({ ...COPY_EN })).toEqual([]);
  });

  it("both sentence sets hold the same codes and every English sentence is free of Vietnamese letters", () => {
    expect(keyDifference(OWN_SENTENCES, OWN_SENTENCES_EN)).toEqual([]);
    expect(vietnameseKeys(ownTexts(OWN_SENTENCES_EN))).toEqual([]);
    expect(emptyKeys(ownTexts(OWN_SENTENCES_EN))).toEqual([]);
  });

  it("no English interface text or grade name holds a Vietnamese letter", () => {
    expect(vietnameseKeys({ ...COPY_EN })).toEqual([]);
    expect(vietnameseKeys({ ...GRADE_NAMES_EN })).toEqual([]);
  });

  it("planted control: a missing key, an empty text and a Vietnamese word in English are caught", () => {
    const missing = Object.fromEntries(Object.entries(COPY_EN).filter(([key]) => key !== "runLabel"));
    expect(keyDifference(COPY_VI, missing)).toEqual(["runLabel"]);
    expect(emptyKeys({ ...COPY_EN, runLabel: " " })).toEqual(["runLabel"]);
    expect(vietnameseKeys({ ...COPY_EN, runLabel: "Chạy kịch bản" })).toEqual(["runLabel"]);
  });
});
