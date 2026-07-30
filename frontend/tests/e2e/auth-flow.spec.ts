import { test, expect } from "@playwright/test";

// NOTE: requires the full docker-compose stack running locally, and a known test
// user's credentials passed via environment variables — see README for setup.
// This suite is intentionally NOT run in the base CI pipeline (no seeded test data
// or live backend in that environment); it's meant for local pre-deploy verification.
const TEST_USERNAME = process.env.E2E_TEST_USERNAME ?? "";
const TEST_PASSWORD = process.env.E2E_TEST_PASSWORD ?? "";

test.describe("Authentication flow", () => {
  test("unauthenticated user is redirected to login", async ({ page }) => {
    await page.goto("/");
    await expect(page).toHaveURL(/\/login/);
    await expect(page.getByText("Sign in to TestOps AI")).toBeVisible();
  });

  test.skip(!TEST_USERNAME, "Set E2E_TEST_USERNAME / E2E_TEST_PASSWORD to run this test");
  test("valid login redirects to dashboard and shows user info", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Username").fill(TEST_USERNAME);
    await page.getByLabel("Password").fill(TEST_PASSWORD);
    await page.getByRole("button", { name: "Sign in" }).click();

    await expect(page).toHaveURL("/");
    await expect(page.getByText("TestOps AI")).toBeVisible();
    await expect(page.getByText(TEST_USERNAME)).toBeVisible();
  });

  test.skip(!TEST_USERNAME, "Set E2E_TEST_USERNAME / E2E_TEST_PASSWORD to run this test");
  test("sign out returns user to login and blocks protected routes", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Username").fill(TEST_USERNAME);
    await page.getByLabel("Password").fill(TEST_PASSWORD);
    await page.getByRole("button", { name: "Sign in" }).click();
    await expect(page).toHaveURL("/");

    await page.getByRole("button", { name: "Sign out" }).click();
    await expect(page).toHaveURL(/\/login/);

    await page.goto("/query");
    await expect(page).toHaveURL(/\/login/);
  });
});
