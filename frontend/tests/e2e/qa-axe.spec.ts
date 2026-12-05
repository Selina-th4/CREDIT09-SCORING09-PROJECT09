import AxeBuilder from "@axe-core/playwright";
import { expect, type Page, test } from "@playwright/test";

import { fillScenario, phoneWidthProblems, waitForRunOutcome } from "./support/page-checks";

// Accessibility by axe-core on every state and loaded screen of the fixtures, both themes, both languages, at desktop
// width and on a 390 × 844 phone: no issue of impact serious or critical; issues of lower impact are listed as an
// annotation.

test.skip(process.env["CREDIT09_FIXTURE_MODE"] === "off", "runs on the fixtures only");

type Language = "vi" | "en";
const LANGUAGES: readonly Language[] = ["vi", "en"];

// Screen texts, written here by hand (never read from the copy module).
const TEXTS: Readonly<Record<Language, { loading: string; explanation: string; run: string; result: string; error: string }>> = {
  vi: { loading: "Đang tải kết quả hồ sơ…", explanation: "Vì sao có kết quả này", run: "Chạy kịch bản", result: "Kết quả kịch bản", error: "Đã xảy ra sự cố" },
  en: { loading: "Loading the profile result…", explanation: "Why this result", run: "Run scenario", result: "Scenario result", error: "Something went wrong" },
};

const BLOCKING_IMPACTS: readonly string[] = ["serious", "critical"];

interface Visit {
  readonly name: string;
  readonly path: string;
  // "loading": read while the page is held; "pending": read while the run is held; "after-run": read after a run.
  readonly moment?: "loading" | "pending" | "after-run";
  // "explanation": a loaded profile page, read only once its explanation heading is shown.
  readonly ready?: "explanation";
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
  { name: "ST-14", path: "/ho-so/kb-quy-tac-loi", ready: "explanation" },
  { name: "ST-15", path: "/ho-so/kb-loi-he-thong" },
  { name: "ST-16", path: "/duong-dan-khong-co-minh-hoa" },
  { name: "ST-17", path: "/ho-so/kb-loi-hien-thi" },
  { name: "S2 mh-01", path: "/ho-so/mh-01", ready: "explanation" },
  { name: "S2 mh-02", path: "/ho-so/mh-02", ready: "explanation" },
  { name: "S2 mh-03", path: "/ho-so/mh-03", ready: "explanation" },
  { name: "stress", path: "/ho-so/mh-ho-so-minh-hoa-co-ma-rat-dai-de-kiem-tra-viec-xuong-dong-01", ready: "explanation" },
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
    // A profile page streams its loading state first: read it only once that state is replaced.
    if (item.path.startsWith("/ho-so/")) {
      await page.getByText(texts.loading).first().waitFor({ state: "hidden", timeout: 30000 });
    }
    if (item.ready === "explanation") {
      await page.getByRole("heading", { name: texts.explanation }).waitFor({ state: "visible", timeout: 30000 });
    }
    if (item.name === "ST-17") {
      // The own error boundary is drawn on the client after the loading state is gone.
      await page.getByRole("heading", { name: texts.error }).first().waitFor({ state: "visible", timeout: 30000 });
    }
    return;
  }
  await fillScenario(page, item.path, language);
  await page.getByRole("button", { name: texts.run }).click();
  if (item.moment === "pending") {
    await page.locator("[aria-busy=\"true\"]").first().waitFor({ state: "visible" });
    return;
  }
  await waitForRunOutcome(page, texts.result);
}

// The axe issues of the page: blocking ones returned, the others added to `minor`.
async function axeProblems(page: Page, label: string, minor: string[]): Promise<string[]> {
  const results = await new AxeBuilder({ page }).analyze();
  const blocking: string[] = [];
  for (const violation of results.violations) {
    const impact = violation.impact ?? "no impact";
    const line = `${label}: ${violation.id} (${impact}, ${violation.nodes.length} node(s))`;
    if (BLOCKING_IMPACTS.includes(impact)) {
      blocking.push(line);
    } else {
      minor.push(line);
    }
  }
  return blocking;
}

async function runAll(page: Page, baseURL: string, width: string, theme: "light" | "dark", language: Language): Promise<void> {
  await page.context().addCookies([{ name: "credit09-lang", value: language, url: baseURL }]);
  await page.emulateMedia({ colorScheme: theme });
  const blocking: string[] = [];
  const minor: string[] = [];
  for (const item of VISITS) {
    await visit(page, item, language);
    if (width === "390") {
      blocking.push(...(await phoneWidthProblems(page)).map((problem) => `${item.name} ${width} ${theme} ${language}: ${problem}`));
    }
    blocking.push(...await axeProblems(page, `${item.name} ${width} ${theme} ${language}`, minor));
  }
  test.info().annotations.push({ type: "axe-minor", description: minor.length === 0 ? "none" : minor.join("; ") });
  expect(blocking).toEqual([]);
}

test.describe("desktop 1440 × 900", () => {
  test.use({ viewport: { width: 1440, height: 900 } });

  for (const language of LANGUAGES) {
    for (const theme of ["light", "dark"] as const) {
      test(`axe finds no serious or critical issue on any state at desktop width, ${theme} theme, ${language}`, async ({ page, baseURL }) => {
        test.setTimeout(300000);
        await runAll(page, baseURL ?? "", "desktop", theme, language);
      });
    }
  }

  test("planted control: text with no contrast and an image with no name are serious or critical issues", async ({ page }) => {
    await page.goto("/");
    await page.evaluate(() => {
      const faint = document.createElement("p");
      faint.textContent = "Chữ không đọc được";
      faint.style.color = "#66746F";
      faint.style.background = "#4F5E5B";
      const picture = document.createElement("img");
      picture.src = "data:image/gif;base64,R0lGODlhAQABAAAAACw=";
      document.querySelector("main")?.append(faint, picture);
    });
    const blocking = await axeProblems(page, "planted", []);
    expect(blocking.some((line) => line.includes("color-contrast"))).toBe(true);
    expect(blocking.some((line) => line.includes("image-alt"))).toBe(true);
  });
});

test.describe("phone 390 × 844", () => {
  test.use({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 3 });

  for (const language of LANGUAGES) {
    for (const theme of ["light", "dark"] as const) {
      test(`axe finds no serious or critical issue on any state at 390 × 844, ${theme} theme, ${language}`, async ({ page, baseURL }) => {
        test.setTimeout(300000);
        await runAll(page, baseURL ?? "", "390", theme, language);
      });
    }
  }
});
