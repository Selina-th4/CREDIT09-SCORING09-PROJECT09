import { expect, type Page, test } from "@playwright/test";

// The 390 px check: on every state and loaded screen of the fixtures, in both themes and both languages, the layout
// viewport of a 390 × 844 phone is 390 px wide and the page is not wider than it.

test.skip(process.env["CREDIT09_FIXTURE_MODE"] === "off", "runs on the fixtures only");

test.use({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 3 });

type Language = "vi" | "en";
const LANGUAGES: readonly Language[] = ["vi", "en"];

// Screen texts, written here by hand (never read from the copy module).
const TEXTS: Readonly<Record<Language, { loading: string; run: string; result: string }>> = {
  vi: { loading: "Đang tải kết quả hồ sơ…", run: "Chạy kịch bản", result: "Kết quả kịch bản" },
  en: { loading: "Loading the profile result…", run: "Run scenario", result: "Scenario result" },
};
// A value inside the grammar of each language, read as two hundred thousand.
const TYPED: Readonly<Record<Language, string>> = { vi: "200.000", en: "200,000" };

interface Visit {
  readonly name: string;
  readonly path: string;
  // "loading": read while the page is held; "pending": read while the run is held; "after-run": read after a run.
  readonly moment?: "loading" | "pending" | "after-run";
}

const VISITS: readonly Visit[] = [
  { name: "ST-1", path: "/ho-so/kb-dang-tai", moment: "loading" },
  { name: "ST-2", path: "/" },
  { name: "ST-3", path: "/?kich-ban=kb-danh-sach-rong" },
  { name: "ST-4", path: "/ho-so/khong-co-minh-hoa" },
  { name: "ST-5", path: "/ho-so/kb-mat-ket-noi" },
  { name: "ST-6", path: "/ho-so/kb-chua-san-sang" },
  { name: "ST-7", path: "/ho-so/kb-tu-choi-danh-gia" },
  { name: "ST-8", path: "/ho-so/kb-cho-kich-ban", moment: "pending" },
  { name: "ST-9", path: "/ho-so/mh-01", moment: "after-run" },
  { name: "ST-10", path: "/ho-so/mh-02", moment: "after-run" },
  { name: "ST-11", path: "/ho-so/kb-khong-doi", moment: "after-run" },
  { name: "ST-12", path: "/ho-so/mh-03", moment: "after-run" },
  { name: "ST-13", path: "/ho-so/kb-tu-choi-tinh", moment: "after-run" },
  { name: "ST-14", path: "/ho-so/kb-quy-tac-loi" },
  { name: "ST-15", path: "/ho-so/kb-loi-he-thong" },
  { name: "ST-16", path: "/duong-dan-khong-co-minh-hoa" },
  { name: "ST-17", path: "/ho-so/kb-loi-hien-thi" },
  { name: "S2 mh-01", path: "/ho-so/mh-01" },
  { name: "S2 mh-02", path: "/ho-so/mh-02" },
  { name: "S2 mh-03", path: "/ho-so/mh-03" },
  { name: "stress", path: "/ho-so/mh-ho-so-minh-hoa-co-ma-rat-dai-de-kiem-tra-viec-xuong-dong-01" },
];

async function visit(page: Page, item: Visit, language: Language): Promise<void> {
  const texts = TEXTS[language];
  if (item.moment === "loading") {
    await page.goto(item.path, { waitUntil: "commit" });
    await page.getByText(texts.loading).first().waitFor({ state: "visible" });
    return;
  }
  await page.goto(item.path);
  if (item.moment === undefined) {
    return;
  }
  await page.locator("#kich-ban-truong-0").fill(TYPED[language]);
  await page.getByRole("button", { name: texts.run }).click();
  if (item.moment === "pending") {
    await page.locator("[aria-busy=\"true\"]").first().waitFor({ state: "visible" });
    return;
  }
  await page.getByRole("heading", { name: texts.result }).or(page.getByRole("alert")).first().waitFor({ state: "visible" });
}

async function widthProblems(page: Page): Promise<string[]> {
  const found = await page.evaluate(() => ({
    layout: document.documentElement.clientWidth,
    page: document.documentElement.scrollWidth,
  }));
  const problems: string[] = [];
  if (found.layout !== 390) {
    problems.push(`the layout viewport is ${found.layout} px, not 390`);
  }
  if (found.page > found.layout) {
    problems.push(`the page is ${found.page} px wide, wider than the viewport`);
  }
  return problems;
}

for (const language of LANGUAGES) {
  for (const theme of ["light", "dark"] as const) {
    test(`every state at 390 × 844 in the ${theme} theme, ${language}, keeps the page inside a 390 px layout viewport`, async ({ page, baseURL }) => {
      test.setTimeout(180000);
      await page.context().addCookies([{ name: "credit09-lang", value: language, url: baseURL ?? "" }]);
      await page.emulateMedia({ colorScheme: theme });
      const problems: string[] = [];
      for (const item of VISITS) {
        await visit(page, item, language);
        problems.push(...(await widthProblems(page)).map((problem) => `${item.name}: ${problem}`));
      }
      expect(problems).toEqual([]);
    });
  }
}

test("planted control: a page made wider than the phone viewport is caught", async ({ page }) => {
  await page.goto("/");
  expect(await widthProblems(page)).toEqual([]);
  await page.evaluate(() => {
    const wide = document.createElement("div");
    wide.style.width = "600px";
    wide.style.height = "1px";
    document.body.appendChild(wide);
  });
  expect((await widthProblems(page)).length).toBeGreaterThan(0);
});
