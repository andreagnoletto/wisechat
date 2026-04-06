import { test, expect } from "@playwright/test";

test("login then logout", async ({ page }) => {
  test.setTimeout(60000);

  // Collect console errors
  const pageErrors: string[] = [];
  page.on("pageerror", (err) => pageErrors.push(`[pageerror] ${err.message}`));

  // Go to login page
  await page.goto("http://localhost/login", { waitUntil: "networkidle" });
  await page.waitForTimeout(1000);
  await page.screenshot({ path: "screenshots/01-login-page.png" });

  // Fill login form
  const usernameInput = page.locator('input[type="text"]').first();
  const passwordInput = page.locator('input[type="password"]').first();
  await usernameInput.fill("andreagnoletto4");
  await passwordInput.fill("andre310180!");

  // Click login button
  await page.locator('button:has-text("Entrar")').click();

  // Wait for URL to change away from /login
  await page.waitForURL((url) => !url.pathname.includes("/login"), { timeout: 15000 });
  await page.waitForTimeout(5000); // let page fully render
  await page.screenshot({ path: "screenshots/03-after-login.png" });

  console.log("Current URL after login:", page.url());
  console.log("Page errors so far:", pageErrors.length);
  for (const e of pageErrors) {
    console.log("  ", e.substring(0, 200));
  }

  // Navigate to conversations page (where the USelect is)
  await page.locator('a:has-text("Conversas"), a[href*="conversations"]').first().click();
  await page.waitForTimeout(5000);
  await page.screenshot({ path: "screenshots/04-conversations.png" });
  console.log("Current URL after nav to conversations:", page.url());
  console.log("Page errors after conversations page:", pageErrors.length);
  for (const e of pageErrors) {
    console.log("  ", e.substring(0, 200));
  }

  // Clear errors before logout
  const preLogoutCount = pageErrors.length;

  // Take a screenshot of the page to find the logout button
  await page.screenshot({ path: "screenshots/04-pre-logout.png", fullPage: true });

  // List all buttons on the page
  const allButtons = page.locator("button");
  const btnCount = await allButtons.count();
  console.log(`\nAll buttons on page: ${btnCount}`);
  for (let i = 0; i < btnCount; i++) {
    const text = await allButtons.nth(i).textContent().catch(() => "?");
    const ariaLabel = await allButtons.nth(i).getAttribute("aria-label").catch(() => null);
    console.log(`  Button ${i}: text="${text?.trim()}" aria-label="${ariaLabel}"`);
  }

  // Click the logout button (arrow icon at bottom of sidebar)
  const logoutBtn = page.locator('aside button').last();
  console.log("\nClicking logout button...");
  await logoutBtn.click();

  await page.waitForTimeout(5000);
  await page.screenshot({ path: "screenshots/05-after-logout.png" });
  console.log("Current URL after logout:", page.url());

  // Report new errors after logout
  const newErrors = pageErrors.slice(preLogoutCount);
  console.log(`\n=== ERRORS DURING LOGOUT: ${newErrors.length} ===`);
  for (const e of newErrors) {
    console.log("  ", e.substring(0, 300));
  }
});
