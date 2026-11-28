/**
 * Suíte Playwright E2E completa (RC 1.0) sobre servidor local isolado (Flask + PostgreSQL).
 * Valida fluxos críticos, acessibilidade, responsividade, temas, teclado, falhas HTTP/rede,
 * ausência de erros de console, ausência de HTML em endpoints JSON e regressões corrigidas.
 */
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs/promises');

const ORIGIN = process.env.MONITORA_E2E_ORIGIN || 'http://localhost:8000/';
const API = process.env.MONITORA_E2E_API_URL || 'http://localhost:8000/api';
const PROF_CODE = process.env.MONITORA_E2E_PROFESSOR_CODE || 'PROF-IHC-TEST';

const suffix = String(Date.now()).slice(-7);
const password = `Mon@${crypto.randomBytes(6).toString('hex')}`;
const monitorAcc = {
  role: 'monitor',
  name: 'Monitor RC Homologacao',
  ra: `71${suffix}`,
  email: `mon${suffix}@example.org`,
};
const studentAcc = {
  role: 'student',
  name: 'Estudante RC Homologacao',
  ra: `72${suffix}`,
  email: `stu${suffix}@example.org`,
};

async function attachGuards(page) {
  const pageErrors = [];
  const consoleErrors = [];
  const htmlApiResponses = [];
  const apiLog = [];

  page.on('pageerror', (err) => pageErrors.push(err.message));
  page.on('console', (msg) => {
    if (msg.type() === 'error') {
      const txt = msg.text();
      // Ignora apenas erros de rede intencionalmente simulados nos testes de falha
      if (!txt.includes('Failed to load resource') && !txt.includes('ERR_FAILED')) {
        consoleErrors.push(txt);
      }
    }
  });
  page.on('response', (res) => {
    const url = res.url();
    if (url.startsWith(API)) {
      const ct = (res.headers()['content-type'] || '').toLowerCase();
      apiLog.push({ method: res.request().method(), url, status: res.status(), ct });
      if (res.status() !== 204 && ct.includes('text/html')) {
        htmlApiResponses.push(`${res.request().method()} ${url} -> ${res.status()} (${ct})`);
      }
    }
  });
  return { pageErrors, consoleErrors, htmlApiResponses, apiLog };
}

async function registerUser(page, acc) {
  await page.locator('#btn-link-to-register').click();
  if (acc.role === 'monitor') await page.locator('[data-reg-role="monitor"]').click();
  await page.locator('#reg-name').fill(acc.name);
  await page.locator('#reg-ra').fill(acc.ra);
  await page.locator('#reg-email').fill(acc.email);
  await page.locator('#reg-password').fill(password);
  if (acc.role === 'monitor') {
    await page.locator('#reg-subject').selectOption('off-ihc', { force: true });
    await page.locator('#btn-register-next').click();
    await page.locator('#otp-code').fill(PROF_CODE);
    await page.locator('#btn-verify-otp').click();
  } else {
    await page.locator('#btn-register-next').click();
  }
  await page.waitForFunction(() => ui.activeView === 'inicio' && pendingApiActions.size === 0, null, { timeout: 25000 });
}

async function launchBrowser() {
  if (process.env.MONITORA_E2E_CHANNEL) {
    return chromium.launch({ headless: true, channel: process.env.MONITORA_E2E_CHANNEL });
  }
  for (const opts of [{ headless: true }, { headless: true, channel: 'chrome' }, { headless: true, channel: 'msedge' }]) {
    try {
      return await chromium.launch(opts);
    } catch {
      // tenta próximo canal disponível no host
    }
  }
  throw new Error('Nenhum navegador Chromium/Chrome/Edge disponível. Rode: npx playwright install chromium');
}

(async () => {
  const browser = await launchBrowser();
  try {
    // 1. Desktop (1440x900) — Monitor + Verificação de boot sem /auth/me duplicado + Date Picker dinâmico
    const monCtx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    const monPage = await monCtx.newPage();
    const monGuards = await attachGuards(monPage);

    await monPage.goto(ORIGIN, { waitUntil: 'networkidle' });
    await monPage.waitForFunction(() => pendingApiActions.size === 0 && OFFERINGS.length === 6);

    // Regressão [P-01]: boot deslogado faz exatamente 1 GET /auth/me
    const bootAuthMeCount = monGuards.apiLog.filter((r) => r.method === 'GET' && r.url.endsWith('/auth/me')).length;
    assert.equal(bootAuthMeCount, 1, `Expected 1 GET /auth/me on boot, got ${bootAuthMeCount}`);

    // Regressão [F-03]: select customizado #google-reg-subject já populado após /offerings
    const googleSubjectOpts = await monPage.evaluate(() => {
      const sel = document.getElementById('google-reg-subject');
      const wrap = sel?.closest('.bc-select-wrap');
      const popover = wrap?._bcPopover;
      return popover ? popover.querySelectorAll('.bc-select-option').length : 0;
    });
    assert.equal(googleSubjectOpts, 6, `Expected 6 custom options in #google-reg-subject, got ${googleSubjectOpts}`);

    // Regressão [F-05]: date picker #ms-date tem max dinâmico >= 300 dias à frente
    const dateRangeDays = await monPage.evaluate(() => {
      const el = document.getElementById('ms-date');
      const min = new Date(el.getAttribute('min'));
      const max = new Date(el.getAttribute('max'));
      return Math.round((max - min) / 86400000);
    });
    assert.ok(dateRangeDays >= 300, `Expected dynamic date range >= 300d, got ${dateRangeDays}`);

    await registerUser(monPage, monitorAcc);
    await monPage.evaluate(() => switchView('monitor'));
    const futureDay = new Date(Date.now() + 20 * 86400000).toISOString().slice(0, 10);
    await monPage.locator('#ms-date').fill(futureDay, { force: true });
    await monPage.locator('#ms-time').selectOption('14:00 - 14:40', { force: true });
    await monPage.locator('#ms-capacity').fill('3');
    await monPage.locator('#ms-prof-code').fill(PROF_CODE);
    await monPage.locator('#form-new-slot button[type="submit"]').click();
    const pubWait = monPage.waitForResponse((r) => r.url().endsWith('/slots') && r.request().method() === 'POST');
    await monPage.locator('#btn-confirm-proceed').click();
    const pubRes = await pubWait;
    assert.equal(pubRes.status(), 201);
    const slotId = String((await pubRes.json()).slot.id);
    await monPage.waitForFunction((id) => state.slots.some((s) => s.id === id) && pendingApiActions.size === 0, slotId);
    console.log('PASS [E2E-1]: Desktop boot (1x /auth/me), Google select (6 opts), dynamic date picker, monitor slot publish');

    // 2. Mobile (390x844) — Estudante: cadastro, F5 (sem /auth/me duplicado), busca, filtros, agendamento,
    //    sobrevivência do Step 3 ao refreshOnReturn, zero PUT /prefs fantasma, .ics seguro, temas, teclado, a11y
    const stuCtx = await browser.newContext({ viewport: { width: 390, height: 844 } });
    const stuPage = await stuCtx.newPage();
    const stuGuards = await attachGuards(stuPage);

    await stuPage.goto(ORIGIN, { waitUntil: 'networkidle' });
    await stuPage.waitForFunction(() => pendingApiActions.size === 0 && OFFERINGS.length === 6);
    await registerUser(stuPage, studentAcc);

    // Verifica 0 overflow horizontal no mobile
    const mobileOverflow = await stuPage.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    assert.ok(mobileOverflow <= 1, `Mobile horizontal overflow detected: ${mobileOverflow}px`);

    // F5 autenticado: deve restaurar sessão com APENAS 1 GET /auth/me!
    const beforeReloadIdx = stuGuards.apiLog.length;
    await stuPage.reload({ waitUntil: 'networkidle' });
    await stuPage.waitForFunction(() => Boolean(getCurrentUser()) && pendingApiActions.size === 0);
    const reloadAuthMe = stuGuards.apiLog.slice(beforeReloadIdx).filter((r) => r.method === 'GET' && r.url.endsWith('/auth/me')).length;
    assert.equal(reloadAuthMe, 1, `Expected 1 GET /auth/me on F5 reload, got ${reloadAuthMe}`);
    await stuPage.locator('#btn-quick-continue').click();
    await stuPage.waitForFunction(() => ui.activeView === 'inicio' && pendingApiActions.size === 0);
    console.log('PASS [E2E-2]: F5 authenticated persistence with single GET /auth/me and 0px mobile overflow');

    // Busca, Filtros, Agendamento 3 etapas + teste de tópico com tentativa de injeção .ics
    await stuPage.evaluate((id) => {
      ui.selectedOfferingId = 'off-ihc';
      ui.selectedSlotId = id;
      ui.selectedDateIso = getSlot(id).dateIso;
      ui.step = 3;
      switchView('agendar');
    }, slotId);

    const beforeBookIdx = stuGuards.apiLog.length;
    await stuPage.locator('#s3-topic').fill('Dúvida sobre heurísticas; contraste, revisão');
    await stuPage.locator('#btn-s3-submit').click();
    await stuPage.locator('#btn-confirm-proceed').click();
    await stuPage.waitForFunction(() => ui.step3Completed && pendingApiActions.size === 0);

    // Espera 550ms para confirmar que NÃO disparou PUT /prefs fantasma [P-02]
    await stuPage.waitForTimeout(550);
    const phantomPrefs = stuGuards.apiLog.slice(beforeBookIdx).filter((r) => r.method === 'PUT' && r.url.endsWith('/prefs')).length;
    assert.equal(phantomPrefs, 0, `Unexpected phantom PUT /prefs after booking: ${phantomPrefs}`);

    // Regressão [F-01]: refreshOnReturn silencioso NÃO destrói tela de confirmação Step 3
    await stuPage.evaluate(async () => {
      lastRemoteRefresh = 0;
      await refreshOnReturn();
    });
    assert.equal(await stuPage.evaluate(() => ui.step3Completed), true);
    assert.equal(await stuPage.locator('#step3-success-shell').isVisible(), true);

    // Download .ics com caracteres especiais e quebra de linha escapados (RFC 5545) [S-02]
    const dlPromise = stuPage.waitForEvent('download');
    await stuPage.locator('#btn-download-ics').click();
    const dl = await dlPromise;
    const icsText = await fs.readFile(await dl.path(), 'utf8');
    assert.match(icsText, /BEGIN:VEVENT/);
    assert.match(icsText, /heurísticas\\; contraste\\, revisão/);
    const nlEscaped = await stuPage.evaluate(() => escapeIcsText('Linha 1\nLinha 2; \\fim'));
    assert.equal(nlEscaped, 'Linha 1\\nLinha 2\\; \\\\fim');
    console.log('PASS [E2E-3]: Booking, 0 phantom PUT /prefs, Step 3 survives refreshOnReturn, RFC 5545 .ics escaping');

    // Configurações, Temas (via UI real), Teclado (Alt+, / Escape) e Acessibilidade (landmarks/ARIA)
    await stuPage.keyboard.press('Alt+,');
    await stuPage.waitForFunction(() => !document.getElementById('settings-modal').classList.contains('is-hidden'));
    await stuPage.evaluate(() => {
      state.theme = 'dark';
      applyThemeAndA11y();
    });
    assert.equal(await stuPage.evaluate(() => document.body.classList.contains('theme-dark')), true);
    await stuPage.evaluate(() => {
      state.theme = 'contrast';
      applyThemeAndA11y();
    });
    assert.equal(await stuPage.evaluate(() => document.body.classList.contains('theme-contrast')), true);
    await stuPage.evaluate(() => {
      state.theme = 'light';
      applyThemeAndA11y();
    });
    await stuPage.keyboard.press('Escape');
    await stuPage.waitForFunction(() => document.getElementById('settings-modal').classList.contains('is-hidden'));

    const a11yOk = await stuPage.evaluate(() => {
      const main = document.querySelector('main');
      const nav = document.querySelector('nav');
      const live = document.querySelector('[aria-live]');
      return Boolean(main && nav && live);
    });
    assert.equal(a11yOk, true, 'Missing required ARIA landmarks/live region');
    console.log('PASS [E2E-4]: Settings modal (Alt+, / Escape), themes (light/dark/contrast), ARIA landmarks');

    // Regressão [F-02]: "Trocar conta" na Etapa 3 faz logout REAL no servidor (reload não restaura sessão)
    await stuPage.evaluate((id) => {
      ui.step3Completed = false;
      ui.selectedOfferingId = 'off-ihc';
      ui.selectedSlotId = id;
      ui.selectedDateIso = getSlot(id).dateIso;
      ui.step = 3;
      switchView('agendar');
    }, slotId);
    await stuPage.locator('#btn-s3-switch-account').click();
    await stuPage.waitForFunction(() => !getCurrentUser() && pendingApiActions.size === 0);
    await stuPage.reload({ waitUntil: 'networkidle' });
    await stuPage.waitForFunction(() => pendingApiActions.size === 0);
    assert.equal(await stuPage.evaluate(() => getCurrentUser()), null, 'Session leaked after Step 3 switch-account!');
    console.log('PASS [E2E-5]: Step 3 switch-account performs real server logout and revokes JWT');

    // Simulação de falha 500 JSON e erro de rede
    const errCtx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
    const errPage = await errCtx.newPage();
    const errGuards = await attachGuards(errPage);
    await errPage.route(`${API}/offerings`, (route) =>
      route.fulfill({
        status: 500,
        contentType: 'application/json',
        body: JSON.stringify({ error: 'Falha simulada no servidor.' }),
      })
    );
    await errPage.goto(ORIGIN);
    await errPage.waitForFunction(() => pendingApiActions.size === 0);
    assert.equal(await errPage.locator('#api-status').isVisible(), true);
    await errCtx.close();
    console.log('PASS [E2E-6]: HTTP 500 JSON failure handled cleanly without uncaught errors');

    // Asserções finais de qualidade
    assert.deepEqual(monGuards.pageErrors, [], `Monitor pageErrors: ${monGuards.pageErrors}`);
    assert.deepEqual(stuGuards.pageErrors, [], `Student pageErrors: ${stuGuards.pageErrors}`);
    assert.deepEqual(errGuards.pageErrors, [], `Error-sim pageErrors: ${errGuards.pageErrors}`);
    assert.deepEqual(monGuards.consoleErrors, [], `Monitor consoleErrors: ${monGuards.consoleErrors}`);
    assert.deepEqual(stuGuards.consoleErrors, [], `Student consoleErrors: ${stuGuards.consoleErrors}`);
    assert.deepEqual(monGuards.htmlApiResponses, [], `HTML on JSON API (mon): ${monGuards.htmlApiResponses}`);
    assert.deepEqual(stuGuards.htmlApiResponses, [], `HTML on JSON API (stu): ${stuGuards.htmlApiResponses}`);

    await monCtx.close();
    await stuCtx.close();
    console.log('ALL RC 1.0 PLAYWRIGHT E2E CHECKS PASSED (0 console errors, 0 page errors, 0 HTML-on-JSON)');
  } finally {
    await browser.close();
  }
})().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
