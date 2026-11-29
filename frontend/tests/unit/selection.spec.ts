import { describe, expect, it } from "vitest";

import type {
  CodeRecord,
  CrossFieldRule,
  EditableFieldRule,
  EditablePoints,
  ProfileField,
  ReasonCode,
} from "../../src/lib/api-types";
import {
  comparisonFields,
  type IndexedRecord,
  recordsInNotice,
  recordsUnderField,
  requestEdits,
  systemFaultOnce,
  waterfallEditableRows,
} from "../../src/lib/selection";

// Inputs and expected rows are written by hand; field and feature names are invented.
function reason(feature: string): ReasonCode {
  return {
    feature, direction: "lowers risk", points: 10,
    label_en: "x", label_mark: "derived", label_vi: "x", label_vi_short: "x",
  };
}

function editable(field: string, points: number | null): EditablePoints {
  return { field, points, label_en: "x", label_mark: "official", label_vi: "x", label_vi_short: "x" };
}

const CASES: ReadonlyArray<{
  name: string;
  reasons: ReasonCode[];
  editable: EditablePoints[];
  expected: Array<{ index: number; field: string }>;
}> = [
  {
    name: "keeps every entry with points whose field is no reason's feature, in API order",
    reasons: [reason("yeu_to_mh_c"), reason("yeu_to_mh_a")],
    editable: [editable("truong_thu_nhap_mh", 155), editable("truong_khoan_tra_mh", -45)],
    expected: [{ index: 0, field: "truong_thu_nhap_mh" }, { index: 1, field: "truong_khoan_tra_mh" }],
  },
  {
    name: "does not repeat an entry whose field is also a reason's feature",
    reasons: [reason("truong_thu_nhap_mh"), reason("yeu_to_mh_a")],
    editable: [editable("truong_thu_nhap_mh", 155), editable("truong_khoan_tra_mh", 31)],
    expected: [{ index: 1, field: "truong_khoan_tra_mh" }],
  },
  {
    name: "gives no row for an entry with empty points",
    reasons: [reason("yeu_to_mh_c")],
    editable: [editable("truong_thu_nhap_mh", null), editable("truong_khoan_tra_mh", 31)],
    expected: [{ index: 1, field: "truong_khoan_tra_mh" }],
  },
  {
    name: "keeps an entry with zero points",
    reasons: [],
    editable: [editable("truong_khoan_tra_mh", 0)],
    expected: [{ index: 0, field: "truong_khoan_tra_mh" }],
  },
  {
    name: "keeps the API order, not an order of size",
    reasons: [],
    editable: [editable("truong_khoan_tra_mh", 3), editable("truong_thu_nhap_mh", 900)],
    expected: [{ index: 0, field: "truong_khoan_tra_mh" }, { index: 1, field: "truong_thu_nhap_mh" }],
  },
  {
    name: "gives no row when there is no entry",
    reasons: [reason("yeu_to_mh_c")],
    editable: [],
    expected: [],
  },
];

function rowsOf(reasons: ReasonCode[], entries: EditablePoints[]): Array<{ index: number; field: string }> {
  return waterfallEditableRows(reasons, entries).map((row) => ({ index: row.index, field: row.entry.field }));
}

describe("waterfall editable-field rows", () => {
  for (const item of CASES) {
    it(item.name, () => {
      expect(rowsOf(item.reasons, item.editable)).toEqual(item.expected);
    });
  }

  it("planted control: a selection that keeps every entry is caught", () => {
    const keepsAll = [{ index: 0, field: "truong_thu_nhap_mh" }, { index: 1, field: "truong_khoan_tra_mh" }];
    expect(rowsOf([reason("truong_thu_nhap_mh")], [editable("truong_thu_nhap_mh", 155), editable("truong_khoan_tra_mh", null)]))
      .not.toEqual(keepsAll);
  });
});

function rule(name: string): EditableFieldRule {
  return {
    name, label_en: "x", label_mark: "official", label_vi: "x", label_vi_short: "x",
    rule: { integer: false, sign: "positive" },
    hard_range: { low: 1, high: 2 }, warning_range: { low: 1, high: 2 }, levels: null, range_codes: [],
  };
}

const FIELDS = [rule("truong_thu_nhap_mh"), rule("truong_khoan_tra_mh")];

const REQUESTS: ReadonlyArray<{ name: string; typed: Record<string, string>; expected: Array<{ field: string; value: unknown }> }> = [
  { name: "nothing typed sends an empty list", typed: {}, expected: [] },
  { name: "an input cleared after typing counts as not typed", typed: { truong_thu_nhap_mh: "" }, expected: [] },
  {
    name: "a typed number is sent as the grammar reads it",
    typed: { truong_thu_nhap_mh: "1.000,5" },
    expected: [{ field: "truong_thu_nhap_mh", value: 1000.5 }],
  },
  {
    name: "a text outside the grammar is sent as typed",
    typed: { truong_khoan_tra_mh: "12 nghìn" },
    expected: [{ field: "truong_khoan_tra_mh", value: "12 nghìn" }],
  },
  {
    name: "zero and a negative value are sent with no check",
    typed: { truong_thu_nhap_mh: "0", truong_khoan_tra_mh: "−5" },
    expected: [{ field: "truong_thu_nhap_mh", value: 0 }, { field: "truong_khoan_tra_mh", value: -5 }],
  },
  {
    name: "the edits follow the order of editable_fields, not the order of typing",
    typed: { truong_khoan_tra_mh: "7", truong_thu_nhap_mh: "9" },
    expected: [{ field: "truong_thu_nhap_mh", value: 9 }, { field: "truong_khoan_tra_mh", value: 7 }],
  },
  {
    name: "a typed name that is no editable field is not sent",
    typed: { truong_doi_chieu_mh: "5" },
    expected: [],
  },
];

describe("request composition", () => {
  for (const item of REQUESTS) {
    it(item.name, () => {
      expect(requestEdits(FIELDS, item.typed)).toEqual(item.expected);
    });
  }

  it("planted control: a composition that drops the typed text outside the grammar is caught", () => {
    expect(requestEdits(FIELDS, { truong_khoan_tra_mh: "abc" })).not.toEqual([]);
  });
});

function indexed(records: CodeRecord[]): IndexedRecord[] {
  return records.map((record, index) => ({ index, record }));
}

const RECORDS = indexed([
  { code: "value-sign-not-allowed", field: "truong_thu_nhap_mh", side: null },
  { code: "value-above-hard-range", field: "truong_khoan_tra_mh", side: null },
  { code: "field-not-editable", field: "truong_doi_chieu_mh", side: null },
  { code: "ma-chua-ho-tro-mh", field: null, side: null },
  { code: "value-below-hard-range", field: "truong_thu_nhap_mh", side: null },
]);

describe("placing codes", () => {
  it("puts under an input the codes of its field, in API order", () => {
    expect(recordsUnderField(RECORDS, "truong_thu_nhap_mh").map((item) => item.index)).toEqual([0, 4]);
    expect(recordsUnderField(RECORDS, "truong_khoan_tra_mh").map((item) => item.index)).toEqual([1]);
  });

  it("puts in the notice every code whose field is no editable field, in API order", () => {
    expect(recordsInNotice(RECORDS, ["truong_thu_nhap_mh", "truong_khoan_tra_mh"]).map((item) => item.index)).toEqual([2, 3]);
  });

  it("puts every code in the notice when no field is editable", () => {
    expect(recordsInNotice(RECORDS, []).map((item) => item.index)).toEqual([0, 1, 2, 3, 4]);
  });

  it("planted control: a placing that keeps the codes of a field in the notice is caught", () => {
    expect(recordsInNotice(RECORDS, ["truong_thu_nhap_mh"]).map((item) => item.index)).not.toContain(0);
  });

  it("shows the system-fault sentence once, at its first place", () => {
    const lines = [
      { index: 0, sentence: "loi he thong" },
      { index: 1, sentence: "cau khac" },
      { index: 2, sentence: "loi he thong" },
      { index: 3, sentence: "cau thu ba" },
    ];
    expect(systemFaultOnce(lines, "loi he thong").map((line) => line.index)).toEqual([0, 1, 3]);
    expect(systemFaultOnce(lines, "khong co").map((line) => line.index)).toEqual([0, 1, 2, 3]);
  });
});

function profileField(name: string, isEditable: boolean): ProfileField {
  return { name, value: 1, editable: isEditable, label_en: "x", label_mark: "derived", label_vi: "x", label_vi_short: "x" };
}

const CROSS: CrossFieldRule[] = [
  { name: "mh-tra-tren-doi-chieu", code: "cross-field-mh-tra-tren-doi-chieu", edited_field: "truong_khoan_tra_mh", base_field: "truong_doi_chieu_mh" },
];

describe("comparison lines", () => {
  it("shows each field that is not editable and is a cross-field base field, in profile order", () => {
    const fields = [
      profileField("truong_thu_nhap_mh", true),
      profileField("truong_khac_mh", false),
      profileField("truong_doi_chieu_mh", false),
    ];
    expect(comparisonFields(fields, CROSS).map((field) => field.name)).toEqual(["truong_doi_chieu_mh"]);
  });

  it("shows no comparison line without a cross-field rule", () => {
    expect(comparisonFields([profileField("truong_doi_chieu_mh", false)], [])).toEqual([]);
  });

  it("planted control: an editable base field is not shown as a comparison line", () => {
    expect(comparisonFields([profileField("truong_doi_chieu_mh", true)], CROSS)).toEqual([]);
  });
});
