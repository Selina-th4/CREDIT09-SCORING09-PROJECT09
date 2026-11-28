import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

import { expect, test } from "@playwright/test";

// T-7 field names: the fixtures use invented field names and an invented cross-field rule only; the screens take
// every name and label from /whatif/rules and /applications/{id}.

const FIXTURES = join(process.cwd(), "fixtures");
const INVENTED = new Set(["truong_thu_nhap_mh", "truong_khoan_tra_mh", "truong_doi_chieu_mh"]);
const FIELD_KEYS = new Set(["field", "edited_field", "base_field"]);
const NAMED_LISTS = new Set(["fields", "editable_fields"]);

export function fieldNames(node: unknown, parent = ""): string[] {
  if (Array.isArray(node)) {
    return node.flatMap((item) => fieldNames(item, parent));
  }
  if (typeof node !== "object" || node === null) {
    return [];
  }
  const names: string[] = [];
  for (const [key, value] of Object.entries(node as Record<string, unknown>)) {
    if (FIELD_KEYS.has(key) && typeof value === "string") {
      names.push(value);
    } else if (key === "name" && NAMED_LISTS.has(parent) && typeof value === "string") {
      names.push(value);
    } else if (key === "edited_field_points" && typeof value === "object" && value !== null) {
      names.push(...Object.keys(value));
    } else {
      names.push(...fieldNames(value, key));
    }
  }
  return names;
}

export function foreignNames(node: unknown): string[] {
  return fieldNames(node).filter((name) => !INVENTED.has(name));
}

for (const file of readdirSync(FIXTURES).filter((name) => name.endsWith(".json"))) {
  test(`fixture ${file} names invented fields only`, () => {
    expect(foreignNames(JSON.parse(readFileSync(join(FIXTURES, file), "utf8")))).toEqual([]);
  });
}

test("the cross-field rule of the fixtures is the invented one", () => {
  const rules = JSON.parse(readFileSync(join(FIXTURES, "rules.json"), "utf8"));
  expect(rules.result.cross_field_rules).toEqual([
    { name: "mh-tra-tren-doi-chieu", code: "cross-field-mh-tra-tren-doi-chieu", edited_field: "truong_khoan_tra_mh", base_field: "truong_doi_chieu_mh" },
  ]);
});

test("planted control: a fixture naming another field is caught", () => {
  const planted = { result: { fields: [{ name: "ten_cot_khac_mh", value: 1 }], warnings: [{ code: "x", field: "truong_thu_nhap_mh" }] } };
  expect(foreignNames(planted)).toEqual(["ten_cot_khac_mh"]);
});

test.fixme("the screens render the comparison line and the cross-field sentence from the fixtures (waits for the S3 field groups and notices of STEP 9.2)", async () => {});
