import { expect, test } from "@playwright/test";
test("sign in, score, compare, export, retrieve and end session", async ({
  page,
}) => {
  await page.goto("/");
  await page.getByLabel("Password").fill(process.env.OPERATOR_PASSWORD!);
  await page.getByRole("button", { name: "Sign in" }).click();
  const queue = page.getByRole("button", { name: "APS-0043" });
  await expect(queue).toBeVisible();
  await page.getByText("Import batch").click();
  const sample = await page.request.get("/api/sample");
  expect(sample.ok()).toBeTruthy();
  const file = page.locator("input[type=file]");
  await file.setInputFiles({
    name: "broken.csv",
    mimeType: "text/csv",
    buffer: Buffer.from("invalid\n"),
  });
  await expect(page.getByRole("alert")).toBeVisible();
  await file.setInputFiles({
    name: "test.csv",
    mimeType: "text/csv",
    buffer: await sample.body(),
  });
  await expect(page.getByText("CSV import", { exact: true })).toBeVisible();
  await expect(queue).toBeVisible();
  await page.getByRole("button", { name: "Robust", exact: true }).click();
  await expect(page.locator(".herofoot b").first()).toHaveText("23.9");
  await page.getByRole("button", { name: "Compare plans" }).click();
  await expect(page.getByText("Regret by scenario")).toBeVisible();
  await page.keyboard.press("Escape");
  await page.getByLabel("Add slot").click();
  await expect(page.getByLabel("Review slots")).toHaveValue("9");
  await expect(page.locator(".queue")).toHaveAttribute("aria-busy", "false");
  await queue.click();
  await expect(page.getByText("Reference outcome")).toBeVisible();
  await page.getByText("Done").click();
  const [download] = await Promise.all([
    page.waitForEvent("download"),
    page.getByText("Export CSV").click(),
  ]);
  expect(download.suggestedFilename()).toMatch(/robust-9.csv/);
  await page.getByText("Batches", { exact: true }).click();
  await page
    .locator("button.record")
    .filter({ hasText: "CSV import" })
    .first()
    .click();
  await expect(queue).toBeVisible();
  await page.getByText("Models", { exact: true }).click();
  await expect(page.getByText("aps-1.0", { exact: true })).toBeVisible();
  await expect(page.getByRole("button", { name: "Activate" })).toHaveCount(0);
  await page.getByText("Planner", { exact: true }).click();
  await page.setViewportSize({ width: 390, height: 844 });
  await page.getByLabel("Search cases").fill("0043");
  await expect(page.locator("tbody tr")).toHaveCount(1);
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth),
  ).toBeLessThanOrEqual(390);
  await page.locator(".account button").first().click();
  await page.getByText("Sign out").click();
  await expect(page.getByLabel("Password")).toBeVisible();
});
