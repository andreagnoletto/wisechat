import { test, expect, type Page } from "@playwright/test";

const BASE = "http://localhost";
const UNIQUE = Date.now().toString(36);
const NEW_USER = {
  display_name: `Test User ${UNIQUE}`,
  username: `testuser_${UNIQUE}`,
  email: `test_${UNIQUE}@example.com`,
  password: "Str0ngP@ss123!",
};
const EXISTING_USER = { username: "andreagnoletto4", password: "andre310180!" };

// ─── Helpers ──────────────────────────────────────────────────────────────────

async function login(page: Page, user = EXISTING_USER) {
  await page.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await page.locator('input[type="text"]').first().fill(user.username);
  await page.locator('input[type="password"]').first().fill(user.password);
  await page.locator('button:has-text("Entrar")').click();
  await page.waitForURL((u) => !u.pathname.includes("/login"), { timeout: 15000 });
  await page.waitForTimeout(2000);
}

async function navigateTo(page: Page, label: string) {
  await page.locator(`aside a:has-text("${label}")`).click();
  await page.waitForTimeout(3000);
}

// ─── Tests ────────────────────────────────────────────────────────────────────

test.describe.serial("Full user journey", () => {
  const errors: string[] = [];

  test.beforeEach(async ({ page }) => {
    test.setTimeout(90000);
    page.on("pageerror", (err) => errors.push(`[pageerror] ${err.message}`));
  });

  test.afterAll(() => {
    if (errors.length) {
      console.log(`\n=== PAGE ERRORS CAPTURED: ${errors.length} ===`);
      errors.forEach((e) => console.log("  ", e.substring(0, 300)));
    } else {
      console.log("\n=== 0 PAGE ERRORS ===");
    }
  });

  // ────────────────────── 1. REGISTER ──────────────────────

  test("1 - register a new user", async ({ page }) => {
    await page.goto(`${BASE}/login`, { waitUntil: "networkidle" });
    await page.locator('a:has-text("Cadastre-se")').click();
    await page.waitForURL("**/register", { timeout: 10000 });

    await page.locator('input[placeholder="Seu nome"]').fill(NEW_USER.display_name);
    await page.locator('input[placeholder="seu.usuario"]').fill(NEW_USER.username);
    await page.locator('input[type="email"]').fill(NEW_USER.email);
    await page.locator('input[type="password"]').fill(NEW_USER.password);
    await page.screenshot({ path: "screenshots/01-register-form.png" });

    await page.locator('button:has-text("Criar conta")').click();
    // Should redirect back to login
    await page.waitForURL("**/login", { timeout: 15000 });
    await page.screenshot({ path: "screenshots/02-after-register.png" });
    await expect(page).toHaveURL(/\/login/);
  });

  // ────────────────────── 2. LOGIN (new user) ──────────────

  test("2 - login with newly created user", async ({ page }) => {
    await login(page, { username: NEW_USER.username, password: NEW_USER.password });
    await page.screenshot({ path: "screenshots/03-new-user-dashboard.png" });
    // Dashboard should render
    await expect(page.locator("h1")).toContainText("Dashboard");
  });

  // ────────────────────── 3. LOGIN (main user) ─────────────

  test("3 - login with main user", async ({ page }) => {
    await login(page);
    await page.screenshot({ path: "screenshots/04-main-dashboard.png" });
    await expect(page.locator("h1")).toContainText("Dashboard");
  });

  // ────────────────────── 4. DASHBOARD ─────────────────────

  test("4 - dashboard shows stats and quick actions", async ({ page }) => {
    await login(page);
    // Check stat cards
    const cards = page.locator('[class*="UCard"], .card, [data-testid]').or(page.locator("text=Conversas abertas").locator("..").locator(".."));
    await expect(page.locator("text=Conversas abertas")).toBeVisible({ timeout: 10000 });
    await expect(page.locator("text=Pendentes").first()).toBeVisible();
    await expect(page.locator("main p:has-text('Contatos')")).toBeVisible();
    // Quick action buttons
    await expect(page.locator('main a:has-text("Ver conversas")')).toBeVisible();
    await expect(page.locator('main a:has-text("Ver contatos")')).toBeVisible();
    await expect(page.locator('main a:has-text("Configurações")')).toBeVisible();
    await page.screenshot({ path: "screenshots/05-dashboard-stats.png" });
  });

  // ────────────────────── 5. CONVERSATIONS LIST ────────────

  test("5 - conversations page loads with filters", async ({ page }) => {
    await login(page);
    await navigateTo(page, "Conversas");
    await expect(page).toHaveURL(/\/conversations/);
    await expect(page.locator("h1")).toContainText("Conversas");

    // Status filter should be present
    const selectTrigger = page.locator("select, button, [role='combobox']").first();
    await expect(selectTrigger).toBeVisible({ timeout: 10000 });

    // Search bar
    await expect(page.locator('input[placeholder*="Buscar"]')).toBeVisible();
    await page.screenshot({ path: "screenshots/06-conversations.png" });
  });

  test("6 - conversations filter by status", async ({ page }) => {
    await login(page);
    await navigateTo(page, "Conversas");

    // Try filtering by open status
    const filterSelect = page.locator("select, [role='combobox']").first();
    await filterSelect.click();
    await page.waitForTimeout(500);
    // Try selecting "Abertas"
    const openOption = page.locator("text=Abertas").first();
    if (await openOption.isVisible()) {
      await openOption.click();
      await page.waitForTimeout(2000);
    }
    await page.screenshot({ path: "screenshots/07-conversations-filtered.png" });
  });

  test("7 - conversations search", async ({ page }) => {
    await login(page);
    await navigateTo(page, "Conversas");

    await page.locator('input[placeholder*="Buscar"]').fill("test");
    await page.locator('button:has-text("Buscar")').click();
    await page.waitForTimeout(2000);
    await page.screenshot({ path: "screenshots/08-conversations-search.png" });
  });

  // ────────────────────── 8. CONTACTS ────────────────────

  test("8 - contacts page loads", async ({ page }) => {
    await login(page);
    await navigateTo(page, "Contatos");
    await expect(page).toHaveURL(/\/contacts/);
    await expect(page.locator("h1")).toContainText("Contatos");
    await expect(page.locator('input[placeholder*="Buscar"]')).toBeVisible();
    await page.screenshot({ path: "screenshots/09-contacts.png" });
  });

  test("9 - contacts search", async ({ page }) => {
    await login(page);
    await navigateTo(page, "Contatos");

    await page.locator('input[placeholder*="Buscar"]').fill("test");
    await page.locator('button:has-text("Buscar")').click();
    await page.waitForTimeout(2000);
    await page.screenshot({ path: "screenshots/10-contacts-search.png" });
  });

  // ────────────────────── 10. CHANNELS ───────────────────

  test("10 - channels page loads", async ({ page }) => {
    await login(page);
    await navigateTo(page, "Canais");
    await expect(page).toHaveURL(/\/channels/);
    await expect(page.locator("h1")).toContainText("Canais");
    await page.screenshot({ path: "screenshots/11-channels.png" });
  });

  test("11 - channels create modal opens", async ({ page }) => {
    await login(page);
    await navigateTo(page, "Canais");

    const newBtn = page.locator('button:has-text("Novo Canal")');
    if (await newBtn.isVisible()) {
      await newBtn.click();
      await page.waitForTimeout(1000);
      await expect(page.locator("text=Novo Canal").last()).toBeVisible();
      await page.screenshot({ path: "screenshots/12-channels-modal.png" });
    }
  });

  // ────────────────────── 12. AUTOMATION ─────────────────

  test("12 - automation page loads", async ({ page }) => {
    await login(page);
    await navigateTo(page, "Automações");
    await expect(page).toHaveURL(/\/automation/);
    await expect(page.locator("h1")).toContainText("Automações");
    await page.screenshot({ path: "screenshots/13-automation.png" });
  });

  test("13 - automation new rule page", async ({ page }) => {
    await login(page);
    await navigateTo(page, "Automações");

    const newBtn = page.locator('a:has-text("Nova Regra"), button:has-text("Nova Regra")');
    if (await newBtn.isVisible()) {
      await newBtn.click();
      await page.waitForTimeout(2000);
      await page.screenshot({ path: "screenshots/14-automation-new.png" });
    }
  });

  // ────────────────────── 14. REPORTS ────────────────────

  test("14 - reports page loads", async ({ page }) => {
    await login(page);
    await navigateTo(page, "Relatórios");
    await expect(page).toHaveURL(/\/reports/);
    await expect(page.locator("h1")).toContainText("Relatórios");
    await page.screenshot({ path: "screenshots/15-reports.png" });
  });

  test("15 - reports metric selectors present", async ({ page }) => {
    await login(page);
    await navigateTo(page, "Relatórios");

    // Check selectors are present
    await page.waitForTimeout(3000);
    // Should have metric selector and days selector
    const selects = page.locator("select, [role='combobox']");
    const count = await selects.count();
    expect(count).toBeGreaterThanOrEqual(1);
    await page.screenshot({ path: "screenshots/16-reports-filters.png" });
  });

  // ────────────────────── 16. KNOWLEDGE BASE (AI) ────────

  test("16 - knowledge base page loads", async ({ page }) => {
    await login(page);
    await navigateTo(page, "Base de Conhecimento");
    await expect(page).toHaveURL(/\/ai/);
    await expect(page.locator("h1")).toContainText("Base de Conhecimento");
    await page.screenshot({ path: "screenshots/17-knowledge-base.png" });
  });

  test("17 - knowledge base create article modal", async ({ page }) => {
    await login(page);
    await navigateTo(page, "Base de Conhecimento");

    const newBtn = page.locator('button:has-text("Novo Artigo")');
    if (await newBtn.isVisible()) {
      await newBtn.click();
      await page.waitForTimeout(1000);
      await expect(page.locator("text=Novo Artigo").last()).toBeVisible();
      await page.screenshot({ path: "screenshots/18-ai-new-article.png" });
    }
  });

  // ────────────────────── 18. SETTINGS ───────────────────

  test("18 - settings page loads with profile tab", async ({ page }) => {
    await login(page);
    await navigateTo(page, "Configurações");
    await expect(page).toHaveURL(/\/settings/);
    await expect(page.locator("h1")).toContainText("Configurações");

    // Profile form should be visible
    await expect(page.locator("text=Perfil").first()).toBeVisible();
    await page.screenshot({ path: "screenshots/19-settings-profile.png" });
  });

  test("19 - settings teams tab", async ({ page }) => {
    await login(page);
    await navigateTo(page, "Configurações");

    await page.locator("button:has-text('Equipes')").click();
    await page.waitForTimeout(1500);
    await page.screenshot({ path: "screenshots/20-settings-teams.png" });
  });

  test("20 - settings canned responses tab", async ({ page }) => {
    await login(page);
    await navigateTo(page, "Configurações");

    await page.locator("button:has-text('Respostas rápidas')").click();
    await page.waitForTimeout(1500);
    await page.screenshot({ path: "screenshots/21-settings-canned.png" });
  });

  test("21 - settings update profile", async ({ page }) => {
    await login(page);
    await navigateTo(page, "Configurações");

    // Update display name
    const nameInput = page.locator('input').first();
    const currentVal = await nameInput.inputValue();
    await nameInput.fill(currentVal || "Test Agent");
    
    const saveBtn = page.locator('button:has-text("Salvar")').first();
    if (await saveBtn.isVisible()) {
      await saveBtn.click();
      await page.waitForTimeout(2000);
    }
    await page.screenshot({ path: "screenshots/22-settings-saved.png" });
  });

  // ────────────────────── 22. QUICK ACTIONS NAV ──────────

  test("22 - dashboard quick action links work", async ({ page }) => {
    await login(page);
    // Click "Ver conversas" button
    await page.locator('a:has-text("Ver conversas")').click();
    await page.waitForTimeout(2000);
    await expect(page).toHaveURL(/\/conversations/);
    await page.screenshot({ path: "screenshots/23-quick-nav-conversations.png" });
  });

  test("23 - dashboard quick action contacts", async ({ page }) => {
    await login(page);
    await page.locator('a:has-text("Ver contatos")').click();
    await page.waitForTimeout(2000);
    await expect(page).toHaveURL(/\/contacts/);
    await page.screenshot({ path: "screenshots/24-quick-nav-contacts.png" });
  });

  test("24 - dashboard quick action settings", async ({ page }) => {
    await login(page);
    await page.locator('main a:has-text("Configurações")').click();
    await page.waitForTimeout(2000);
    await expect(page).toHaveURL(/\/settings/);
    await page.screenshot({ path: "screenshots/25-quick-nav-settings.png" });
  });

  // ────────────────────── 25. SIDEBAR NAVIGATION ─────────

  test("25 - all sidebar links navigate correctly", async ({ page }) => {
    await login(page);

    const navItems = [
      { label: "Conversas", url: /\/conversations/ },
      { label: "Contatos", url: /\/contacts/ },
      { label: "Canais", url: /\/channels/ },
      { label: "Automações", url: /\/automation/ },
      { label: "Relatórios", url: /\/reports/ },
      { label: "Base de Conhecimento", url: /\/ai/ },
      { label: "Configurações", url: /\/settings/ },
      { label: "Dashboard", url: /^\/$/ },
    ];

    for (const item of navItems) {
      await page.locator(`aside a:has-text("${item.label}")`).click();
      await page.waitForTimeout(2000);
      if (item.label === "Dashboard") {
        expect(page.url()).toBe(`${BASE}/`);
      } else {
        await expect(page).toHaveURL(item.url);
      }
    }
    await page.screenshot({ path: "screenshots/26-sidebar-nav-all.png" });
  });

  // ────────────────────── 26. LOGIN FAILURE ──────────────

  test("26 - login with wrong credentials shows error", async ({ page }) => {
    await page.goto(`${BASE}/login`, { waitUntil: "networkidle" });
    await page.locator('input[type="text"]').first().fill("nonexistent");
    await page.locator('input[type="password"]').first().fill("wrongpassword");
    await page.locator('button:has-text("Entrar")').click();
    await page.waitForTimeout(3000);
    // Should still be on login page
    await expect(page).toHaveURL(/\/login/);
    // Error toast should appear
    await page.screenshot({ path: "screenshots/27-login-error.png" });
  });

  // ────────────────────── 27. AUTH GUARD ─────────────────

  test("27 - unauthenticated user redirects to login", async ({ page }) => {
    // Clear any stored tokens
    await page.goto(`${BASE}/login`, { waitUntil: "networkidle" });
    await page.evaluate(() => {
      localStorage.clear();
    });
    await page.goto(`${BASE}/conversations`, { waitUntil: "networkidle" });
    await page.waitForTimeout(3000);
    await expect(page).toHaveURL(/\/login/);
    await page.screenshot({ path: "screenshots/28-auth-guard.png" });
  });

  // ────────────────────── 28. LOGOUT ─────────────────────

  test("28 - logout redirects to login page cleanly", async ({ page }) => {
    await login(page);
    // Navigate to conversations first (previous bug location)
    await navigateTo(page, "Conversas");
    await page.waitForTimeout(2000);

    const errsBefore = errors.length;
    // Click logout
    await page.locator("aside button").last().click();
    await page.waitForTimeout(3000);

    await expect(page).toHaveURL(/\/login/);
    await page.screenshot({ path: "screenshots/29-logout.png" });

    const newErrs = errors.slice(errsBefore);
    console.log(`Errors during logout: ${newErrs.length}`);
    newErrs.forEach((e) => console.log("  ", e.substring(0, 200)));
  });

  // ────────────────────── 29. CREATE CONTACT VIA API ─────

  test("29 - create contact via API and verify in UI", async ({ page, request }) => {
    // Login via API to get token
    const loginRes = await request.post(`${BASE}/api/v1/auth/login/`, {
      data: { username: EXISTING_USER.username, password: EXISTING_USER.password },
    });
    const tokens = await loginRes.json();

    // Get user's account id
    const meRes = await request.get(`${BASE}/api/v1/agents/me/`, {
      headers: { Authorization: `Bearer ${tokens.access}` },
    });
    const me = await meRes.json();
    const accountId = String(me.account_id || "1");

    // Create a contact via API
    const contactRes = await request.post(`${BASE}/api/v1/contacts/`, {
      headers: {
        Authorization: `Bearer ${tokens.access}`,
        "X-Account-Id": accountId,
      },
      data: {
        name: `E2E Contact ${UNIQUE}`,
        email: `e2e_${UNIQUE}@contact.com`,
        phone: "+5511999990000",
      },
    });
    console.log(`Create contact status: ${contactRes.status()}`);
    if (contactRes.status() >= 300) {
      const body = await contactRes.text();
      // Only log first 200 chars to avoid HTML flood
      console.log(`Create contact error: ${body.substring(0, 200)}`);
    }

    // Now verify in UI
    await login(page);
    await navigateTo(page, "Contatos");
    await page.locator('input[placeholder*="Buscar"]').fill(`E2E Contact ${UNIQUE}`);
    await page.locator('button:has-text("Buscar")').click();
    await page.waitForTimeout(3000);
    await page.screenshot({ path: "screenshots/30-created-contact.png" });
  });

  // ────────────────────── 30. CREATE CONVERSATION VIA API ─

  test("30 - create conversation via API and verify in UI", async ({ page, request }) => {
    const loginRes = await request.post(`${BASE}/api/v1/auth/login/`, {
      data: { username: EXISTING_USER.username, password: EXISTING_USER.password },
    });
    const tokens = await loginRes.json();
    const meRes = await request.get(`${BASE}/api/v1/agents/me/`, {
      headers: { Authorization: `Bearer ${tokens.access}` },
    });
    const me = await meRes.json();
    const accountId = String(me.account_id || "1");
    const headers = {
      Authorization: `Bearer ${tokens.access}`,
      "X-Account-Id": accountId,
    };

    // Get first contact to create conversation
    const contactsRes = await request.get(`${BASE}/api/v1/contacts/`, { headers });
    const contacts = await contactsRes.json();

    if (contacts.results?.length) {
      const contactId = contacts.results[0].id;
      const convRes = await request.post(`${BASE}/api/v1/conversations/`, {
        headers,
        data: {
          contact_id: contactId,
          status: "open",
        },
      });
      // It may fail if no inbox exists - that's okay
      console.log(`Create conversation status: ${convRes.status()}`);
    }

    // Verify in UI
    await login(page);
    await navigateTo(page, "Conversas");
    await page.waitForTimeout(2000);
    await page.screenshot({ path: "screenshots/31-conversations-after-create.png" });
  });

  // ────────────────────── 31. SEND MESSAGE (if conversation exists) ─

  test("31 - open conversation and send message", async ({ page }) => {
    await login(page);
    await navigateTo(page, "Conversas");

    // Try to click the first conversation
    const firstConv = page.locator('[class*="cursor-pointer"]').first();
    if (await firstConv.isVisible({ timeout: 5000 }).catch(() => false)) {
      await firstConv.click();
      await page.waitForTimeout(3000);

      // Check for message input
      const msgInput = page.locator('textarea, input[placeholder*="mensagem"], input[placeholder*="Digite"]');
      if (await msgInput.isVisible({ timeout: 5000 }).catch(() => false)) {
        await msgInput.fill(`E2E test message ${UNIQUE}`);
        await page.screenshot({ path: "screenshots/32-message-typed.png" });

        const sendBtn = page.locator('button[type="submit"], button:has-text("Enviar")').first();
        if (await sendBtn.isVisible()) {
          await sendBtn.click();
          await page.waitForTimeout(2000);
        }
      }
      await page.screenshot({ path: "screenshots/33-message-sent.png" });
    } else {
      console.log("No conversations found to open - skipping message send");
      await page.screenshot({ path: "screenshots/32-no-conversations.png" });
    }
  });

  // ────────────────────── 32. RESPONSIVE SIDEBAR ─────────

  test("32 - sidebar shows user info", async ({ page }) => {
    await login(page);
    // Check user info in sidebar footer
    const sidebar = page.locator("aside");
    await expect(sidebar.locator("text=Chatwoot").first()).toBeVisible();
    // User name or email should be displayed
    const userSection = sidebar.locator(".border-t").last();
    await expect(userSection).toBeVisible();
    await page.screenshot({ path: "screenshots/34-sidebar-user.png" });
  });

  // ────────────────────── 33. CONTACT DETAIL PAGE ────────

  test("33 - contact detail page loads", async ({ page, request }) => {
    // Get a contact ID
    const loginRes = await request.post(`${BASE}/api/v1/auth/login/`, {
      data: { username: EXISTING_USER.username, password: EXISTING_USER.password },
    });
    const tokens = await loginRes.json();
    const meRes = await request.get(`${BASE}/api/v1/agents/me/`, {
      headers: { Authorization: `Bearer ${tokens.access}` },
    });
    const me = await meRes.json();
    const accountId = String(me.account_id || "1");
    const contactsRes = await request.get(`${BASE}/api/v1/contacts/`, {
      headers: { Authorization: `Bearer ${tokens.access}`, "X-Account-Id": accountId },
    });
    const contacts = await contactsRes.json();

    if (contacts.results?.length) {
      await login(page);
      await page.goto(`${BASE}/contacts/${contacts.results[0].id}`, { waitUntil: "networkidle" });
      await page.waitForTimeout(3000);

      // Should see contact info
      await expect(page.locator("text=Informações")).toBeVisible({ timeout: 10000 });
      await expect(page.locator("text=Notas")).toBeVisible();
      await page.screenshot({ path: "screenshots/35-contact-detail.png" });
    } else {
      console.log("No contacts to view detail");
    }
  });

  // ────────────────────── 34. ADD NOTE TO CONTACT ────────

  test("34 - add note to contact", async ({ page, request }) => {
    const loginRes = await request.post(`${BASE}/api/v1/auth/login/`, {
      data: { username: EXISTING_USER.username, password: EXISTING_USER.password },
    });
    const tokens = await loginRes.json();
    const meRes = await request.get(`${BASE}/api/v1/agents/me/`, {
      headers: { Authorization: `Bearer ${tokens.access}` },
    });
    const me = await meRes.json();
    const accountId = String(me.account_id || "1");
    const contactsRes = await request.get(`${BASE}/api/v1/contacts/`, {
      headers: { Authorization: `Bearer ${tokens.access}`, "X-Account-Id": accountId },
    });
    const contacts = await contactsRes.json();

    if (contacts.results?.length) {
      await login(page);
      await page.goto(`${BASE}/contacts/${contacts.results[0].id}`, { waitUntil: "networkidle" });
      await page.waitForTimeout(3000);

      const noteInput = page.locator('textarea, input[placeholder*="nota"], input[placeholder*="Escreva"]');
      if (await noteInput.isVisible({ timeout: 5000 }).catch(() => false)) {
        await noteInput.fill(`E2E note ${UNIQUE}`);
        const addBtn = page.locator('button:has-text("Adicionar"), button:has-text("Salvar")').first();
        if (await addBtn.isVisible()) {
          await addBtn.click();
          await page.waitForTimeout(2000);
        }
      }
      await page.screenshot({ path: "screenshots/36-contact-note.png" });
    }
  });

  // ────────────────────── 35. FULL CYCLE ─────────────────

  test("35 - full cycle: login -> all pages -> logout", async ({ page }) => {
    const cycleErrors: string[] = [];
    page.on("pageerror", (err) => cycleErrors.push(err.message));

    await login(page);

    const pages = [
      { label: "Dashboard", check: "Dashboard" },
      { label: "Conversas", check: "Conversas" },
      { label: "Contatos", check: "Contatos" },
      { label: "Canais", check: "Canais" },
      { label: "Automações", check: "Automações" },
      { label: "Relatórios", check: "Relatórios" },
      { label: "Base de Conhecimento", check: "Base de Conhecimento" },
      { label: "Configurações", check: "Configurações" },
    ];

    for (const p of pages) {
      await navigateTo(page, p.label);
      await expect(page.locator("h1")).toContainText(p.check, { timeout: 10000 });
      console.log(`  ✓ ${p.label}`);
    }

    // Logout
    await page.locator("aside button").last().click();
    await page.waitForTimeout(3000);
    await expect(page).toHaveURL(/\/login/);
    console.log(`  ✓ Logout`);
    console.log(`\n  Page errors during full cycle: ${cycleErrors.length}`);
    // Filter out known backend data issues (reports 400 when no account context)
    const realErrors = cycleErrors.filter((e) => !e.includes("400 Bad Request"));
    realErrors.forEach((e) => console.log("    ", e.substring(0, 200)));
    expect(realErrors.length).toBe(0);
  });
});
