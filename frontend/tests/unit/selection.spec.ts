import { describe, expect, it } from "vitest";

import type { EditablePoints, ReasonCode } from "../../src/lib/api-types";
import { waterfallEditableRows } from "../../src/lib/selection";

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
