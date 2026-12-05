import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

import { expect, type Page, test } from "@playwright/test";

import { fillScenario } from "./support/page-checks";

// T-7 field names: the fixtures use invented field names and an invented cross-field rule only; the screens take
// every name and label from /whatif/rules and /applications/{id}; every field label of the What-if form names an
// element that is on the page.

test.skip(process.env["CREDIT09_FIXTURE_MODE"] === "off", "runs on the fixtures only");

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

test("the screens render the comparison line and the cross-field sentence from the fixtures", async ({ page }) => {
  // The texts below are built by hand from the labels of application-mh-02.json and rules.json.
  const comparison = "Giá trị đối chiếu minh hoạ (chỉ để đối chiếu)";
  const cross = "Khoản trả minh hoạ đang lớn hơn Giá trị đối chiếu minh hoạ của hồ sơ. Vui lòng kiểm tra lại; đây là cảnh báo, không phải từ chối.";
  await page.goto("/ho-so/mh-02");
  await page.getByRole("heading", { name: "Vì sao có kết quả này" }).waitFor({ state: "visible", timeout: 30000 });
  const text = await page.locator("body").innerText();
  expect(text).toContain(comparison);
  for (const name of INVENTED) {
    expect(text, name).not.toContain(name);
  }
  await fillScenario(page, "/ho-so/mh-02", "vi");
  await page.getByRole("button", { name: "Chạy kịch bản" }).click();
  await expect(page.getByText(cross)).toBeVisible();
  expect(await page.locator("body").innerText()).not.toContain("cross-field-mh-tra-tren-doi-chieu");
  // Planted control: the same sentence shown without its labels is caught by the same check.
  await page.evaluate((sentence) => {
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    for (let node = walker.nextNode(); node !== null; node = walker.nextNode()) {
      if (node.textContent === sentence) {
        node.textContent = "Có hai giá trị của hồ sơ cần kiểm tra lại; đây là cảnh báo, không phải từ chối.";
      }
    }
  }, cross);
  expect(await page.getByText(cross).count()).toBe(0);
});

type Language = "vi" | "en";
const LANGUAGES: readonly Language[] = ["vi", "en"];
// Screen texts, written here by hand (never read from the copy module).
const EXPLANATION: Readonly<Record<Language, string>> = { vi: "Vì sao có kết quả này", en: "Why this result" };
const PROFILES = ["/ho-so/mh-01", "/ho-so/mh-02", "/ho-so/mh-03", "/ho-so/mh-ho-so-minh-hoa-co-ma-rat-dai-de-kiem-tra-viec-xuong-dong-01"];
const WHATIF_FORM = "form:has(#kich-ban-truong-0)";

async function openProfile(page: Page, baseURL: string, path: string, language: Language): Promise<void> {
  await page.context().addCookies([{ name: "credit09-lang", value: language, url: baseURL }]);
  await page.goto(path);
  await page.getByRole("heading", { name: EXPLANATION[language] }).waitFor({ state: "visible", timeout: 30000 });
}

// Every label of the What-if form whose `for` names an element that is not on the page.
async function labelsWithoutTarget(page: Page, path: string, language: Language): Promise<string[]> {
  const found = await page.locator(WHATIF_FORM).evaluate((form) => Array.from(form.querySelectorAll("label[for]"))
    .map((label) => ({ id: label.getAttribute("for") ?? "", text: (label.textContent ?? "").trim() }))
    .filter((label) => document.getElementById(label.id) === null));
  return found.map((label) => `${path} ${language}: label "${label.text}" points to #${label.id}, which is not on the page`);
}

test.describe("desktop 1440 × 900, field labels", () => {
  test.use({ viewport: { width: 1440, height: 900 } });

  for (const language of LANGUAGES) {
    test(`every field label of the What-if form points to an element of the page, ${language}`, async ({ page, baseURL }) => {
      const problems: string[] = [];
      for (const path of PROFILES) {
        await openProfile(page, baseURL ?? "", path, language);
        expect(await page.locator(`${WHATIF_FORM} label[for]`).count(), path).toBeGreaterThan(0);
        problems.push(...(await labelsWithoutTarget(page, path, language)));
      }
      expect(problems).toEqual([]);
    });
  }

  test("planted control: a field label whose input is taken off the page is caught", async ({ page, baseURL }) => {
    await openProfile(page, baseURL ?? "", "/ho-so/mh-01", "vi");
    expect(await labelsWithoutTarget(page, "/ho-so/mh-01", "vi")).toEqual([]);
    await page.locator("#kich-ban-truong-1").evaluate((input) => {
      input.remove();
    });
    expect((await labelsWithoutTarget(page, "/ho-so/mh-01", "vi")).length).toBeGreaterThan(0);
  });
});
