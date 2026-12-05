import { readFileSync } from "node:fs";

import { describe, expect, it } from "vitest";

import type { CodeEntry, CodeRecord, CrossFieldRule } from "../../src/lib/api-types";
import {
  FALLBACK_SENTENCE,
  NOT_READY_SENTENCE,
  OWN_SENTENCES,
  SYSTEM_FAULT_SENTENCE,
  type SentenceValues,
  sentenceFor,
} from "../../src/lib/copy";

// Copy completeness against the /codes fixture: every code has its sentence, its class sentence or its state; a code
// absent from /codes gets the fallback and is never shown raw.

function fixture<T>(name: string): T {
  const envelope = JSON.parse(readFileSync(new URL(`../../fixtures/${name}`, import.meta.url), "utf8")) as { result: T };
  return envelope.result;
}

const CODES = fixture<{ codes: CodeEntry[] }>("codes.json").codes;
const CROSS = fixture<{ cross_field_rules: CrossFieldRule[] }>("rules.json").cross_field_rules.map((rule) => rule.code);
const CLASS_OF = new Map(CODES.map((entry) => [entry.code, entry.class]));
const VALUES = { field: "Thu nhập minh hoạ", base: "Giá trị đối chiếu minh hoạ", a: "1.000", b: "9.000.000", identifier: "mh-09" };
// Invented English labels and ends, written by hand.
const VALUES_EN = { field: "Illustrative income", base: "Illustrative reference value", a: "1,000", b: "9,000,000", identifier: "mh-09" };

function record(entry: CodeEntry): CodeRecord {
  return { code: entry.code, field: "truong_thu_nhap_mh", side: entry.side === "none" ? null : "scenario" };
}

export function keysMissingFromCodes(keys: readonly string[], codes: readonly CodeEntry[]): string[] {
  return keys.filter((key) => !codes.some((entry) => entry.code === key));
}

describe("copy completeness", () => {
  it("gives every code of /codes a sentence that is not the fallback and does not show the code", () => {
    for (const entry of CODES) {
      const sentence = sentenceFor(record(entry), CLASS_OF.get(entry.code), VALUES, CROSS);
      expect(sentence, entry.code).not.toBe(FALLBACK_SENTENCE);
      expect(sentence, entry.code).not.toContain(entry.code);
      expect(sentence.length, entry.code).toBeGreaterThan(0);
    }
  });

  it("names every copy key in /codes", () => {
    expect(keysMissingFromCodes(Object.keys(OWN_SENTENCES), CODES)).toEqual([]);
  });

  it("writes the sentences of the copy table", () => {
    const sentence = (code: string, side: "base" | "scenario" | null, values: SentenceValues = VALUES): string =>
      sentenceFor({ code, field: "truong_thu_nhap_mh", side }, CLASS_OF.get(code), values, CROSS);
    expect(sentence("value-below-hard-range", null)).toBe(
      "Thu nhập minh hoạ thấp hơn mức nhỏ nhất hệ thống chấp nhận (1.000). Vui lòng kiểm tra lại số đã nhập.");
    expect(sentence("value-below-hard-range", null, {})).toBe(
      "Giá trị thấp hơn mức nhỏ nhất hệ thống chấp nhận. Vui lòng kiểm tra lại số đã nhập.");
    expect(sentence("residual-above-tau", "base")).toBe(
      "Hệ thống không giải thích được đủ tin cậy cho hồ sơ gốc nên không hiển thị kết quả. Hãy chọn hồ sơ khác.");
    expect(sentence("k-malformed", "scenario")).toBe("Hệ thống không tính được kết quả cho kịch bản của hồ sơ này.");
    expect(sentence("score-clipped", "scenario")).toBe(
      "Điểm của kịch bản đã chạm giới hạn của thang điểm nên được hiển thị ở mức giới hạn.");
    expect(sentence("cross-field-mh-tra-tren-doi-chieu", null)).toBe(
      "Thu nhập minh hoạ đang lớn hơn Giá trị đối chiếu minh hoạ của hồ sơ. Vui lòng kiểm tra lại; đây là cảnh báo, không phải từ chối.");
    expect(sentence("field-unknown", null)).toBe(SYSTEM_FAULT_SENTENCE);
    expect(sentence("internal-error", null)).toBe(SYSTEM_FAULT_SENTENCE);
    expect(sentence("cut-points-differ", null)).toBe(NOT_READY_SENTENCE);
    expect(sentence("application-not-found", null)).toBe("Không tìm thấy hồ sơ có mã mh-09. Vui lòng kiểm tra lại mã.");
  });

  it("gives every code of /codes an English sentence that is not the fallback and does not show the code", () => {
    const fallbackEn = sentenceFor({ code: "ma-chua-ho-tro-mh", field: null, side: null }, undefined, VALUES, CROSS, "en");
    for (const entry of CODES) {
      const sentence = sentenceFor(record(entry), CLASS_OF.get(entry.code), VALUES_EN, CROSS, "en");
      expect(sentence, entry.code).not.toBe(fallbackEn);
      expect(sentence, entry.code).not.toContain(entry.code);
      expect(sentence.length, entry.code).toBeGreaterThan(0);
    }
  });

  it("writes the English sentences of the copy table", () => {
    const sentence = (code: string, side: "base" | "scenario" | null, values: SentenceValues = VALUES_EN): string =>
      sentenceFor({ code, field: "truong_thu_nhap_mh", side }, CLASS_OF.get(code), values, CROSS, "en");
    expect(sentence("value-below-hard-range", null)).toBe(
      "Illustrative income is below the lowest value the system accepts (1,000). Please check the number you entered.");
    expect(sentence("k-malformed", "scenario")).toBe("The system could not compute a result for the scenario of this profile.");
    expect(sentence("cross-field-mh-tra-tren-doi-chieu", null)).toBe(
      "Illustrative income is greater than the profile's Illustrative reference value. Please check; this is a warning, not a refusal.");
    expect(sentence("application-not-found", null)).toBe("No profile was found with the ID mh-09. Please check the ID.");
    expect(sentence("field-unknown", null)).toBe(
      "The system ran into a problem while handling this request. Please try again later; if it still fails, tell the administrator.");
  });

  it("planted control: a code absent from /codes gets the English fallback, never its text", () => {
    const absent: CodeRecord = { code: "ma-chua-ho-tro-mh", field: null, side: null };
    const sentence = sentenceFor(absent, CLASS_OF.get(absent.code), VALUES_EN, CROSS, "en");
    expect(sentence).toBe("The system returned a message that is not supported yet. Please try again later.");
    expect(sentence).not.toContain(absent.code);
  });

  it("planted control: a code absent from /codes gets the fallback, never its text", () => {
    const absent: CodeRecord = { code: "ma-chua-ho-tro-mh", field: null, side: null };
    const sentence = sentenceFor(absent, CLASS_OF.get(absent.code), VALUES, CROSS);
    expect(sentence).toBe(FALLBACK_SENTENCE);
    expect(sentence).not.toContain(absent.code);
  });

  it("planted control: a copy key absent from /codes is caught", () => {
    expect(keysMissingFromCodes([...Object.keys(OWN_SENTENCES), "ma-gia-mh"], CODES)).toEqual(["ma-gia-mh"]);
  });

  it("gives a cross-field rule code absent from /codes the cross-field sentence", () => {
    const onlyInRules: CodeRecord = { code: "cross-field-mh-chi-trong-quy-tac", field: "truong_khoan_tra_mh", side: null };
    expect(sentenceFor(onlyInRules, CLASS_OF.get(onlyInRules.code), VALUES, [...CROSS, onlyInRules.code])).toBe(
      "Thu nhập minh hoạ đang lớn hơn Giá trị đối chiếu minh hoạ của hồ sơ. Vui lòng kiểm tra lại; đây là cảnh báo, không phải từ chối.");
  });

  it("a served code equal to an inherited key of the copy table gets the fallback, not a function of the table", () => {
    const inherited: CodeRecord = { code: "constructor", field: null, side: null };
    expect(sentenceFor(inherited, "warning", VALUES, CROSS)).toBe(FALLBACK_SENTENCE);
    expect(sentenceFor(inherited, "warning", VALUES_EN, CROSS, "en"))
      .toBe("The system returned a message that is not supported yet. Please try again later.");
    // Planted control: a served code that has its own sentence still gets it through the same lookup.
    expect(sentenceFor({ code: "score-clipped", field: null, side: null }, "warning", VALUES, CROSS)).toBe(
      "Điểm đã chạm giới hạn của thang điểm nên được hiển thị ở mức giới hạn.");
  });

  it("planted control: the same code absent from the cross-field codes gets the fallback, never its text", () => {
    const onlyInRules: CodeRecord = { code: "cross-field-mh-chi-trong-quy-tac", field: "truong_khoan_tra_mh", side: null };
    const sentence = sentenceFor(onlyInRules, CLASS_OF.get(onlyInRules.code), VALUES, CROSS);
    expect(sentence).toBe(FALLBACK_SENTENCE);
    expect(sentence).not.toContain(onlyInRules.code);
  });
});
