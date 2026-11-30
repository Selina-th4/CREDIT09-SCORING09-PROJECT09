import { expect, type Page, test } from "@playwright/test";

// No text cut: the stress profile (the longest labels, the largest invented figures, a long identifier) wraps at
// desktop width and on a 390 × 844 phone; no element is cut by an ellipsis or by a hidden overflow, and the page is
// not wider than the viewport.

test.skip(process.env["CREDIT09_FIXTURE_MODE"] === "off", "runs on the fixtures only");

const STRESS_PATH = "/ho-so/mh-ho-so-minh-hoa-co-ma-rat-dai-de-kiem-tra-viec-xuong-dong-01";

async function cutProblems(page: Page): Promise<string[]> {
  const found = await page.evaluate(() => {
    const root = document.documentElement;
    let ellipsis = 0;
    let hidden = 0;
    for (const element of Array.from(document.querySelectorAll<HTMLElement>("body *"))) {
      const style = getComputedStyle(element);
      const overflowing = element.scrollWidth > element.clientWidth + 1;
      if (!overflowing || element.clientWidth === 0) {
        continue;
      }
      if (style.textOverflow === "ellipsis") {
        ellipsis += 1;
      } else if (style.overflowX === "hidden" || style.overflowX === "clip") {
        hidden += 1;
      }
    }
    return { wider: root.scrollWidth > root.clientWidth, ellipsis, hidden };
  });
  const problems: string[] = [];
  if (found.wider) {
    problems.push("the page is wider than the viewport");
  }
  if (found.ellipsis > 0) {
    problems.push(`${found.ellipsis} element(s) cut by an ellipsis`);
  }
  if (found.hidden > 0) {
    problems.push(`${found.hidden} element(s) cut by a hidden overflow`);
  }
  return problems;
}

test.describe("desktop 1440 × 900", () => {
  test.use({ viewport: { width: 1440, height: 900 } });

  test("the stress profile wraps at desktop width with no cut text", async ({ page }) => {
    await page.goto(STRESS_PATH);
    expect(await cutProblems(page)).toEqual([]);
  });

  test("the stress profile wraps at desktop width with no cut text, in English", async ({ page, baseURL }) => {
    await page.context().addCookies([{ name: "credit09-lang", value: "en", url: baseURL ?? "" }]);
    await page.goto(STRESS_PATH);
    await expect(page.locator("html")).toHaveAttribute("lang", "en");
    expect(await cutProblems(page)).toEqual([]);
  });

  test("planted control: an element cut by an ellipsis is caught", async ({ page }) => {
    await page.goto(STRESS_PATH);
    await page.evaluate(() => {
      const cut = document.createElement("p");
      cut.textContent = "Một nhãn rất dài được cắt bằng dấu ba chấm để kiểm tra phép kiểm";
      cut.style.width = "60px";
      cut.style.whiteSpace = "nowrap";
      cut.style.overflow = "hidden";
      cut.style.textOverflow = "ellipsis";
      document.querySelector("main")?.append(cut);
    });
    expect(await cutProblems(page)).toContain("1 element(s) cut by an ellipsis");
  });
});

test.describe("phone 390 × 844", () => {
  test.use({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 3 });

  test("the stress profile wraps at 390 × 844 with no cut text", async ({ page }) => {
    await page.goto(STRESS_PATH);
    expect(await cutProblems(page)).toEqual([]);
  });

  test("the stress profile wraps at 390 × 844 with no cut text, in English", async ({ page, baseURL }) => {
    await page.context().addCookies([{ name: "credit09-lang", value: "en", url: baseURL ?? "" }]);
    await page.goto(STRESS_PATH);
    await expect(page.locator("html")).toHaveAttribute("lang", "en");
    expect(await cutProblems(page)).toEqual([]);
  });
});
