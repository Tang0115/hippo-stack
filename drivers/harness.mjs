// hippostack headless test harness.
// The tester agent writes a short "journey" script that imports these helpers,
// drives the real app the way a user would, and saves evidence for the owner report.
import { chromium, _electron as electron } from 'playwright';
import { spawnSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const slug = (label) => label.replace(/[^a-z0-9-_]+/gi, '-').toLowerCase();

export class Evidence {
  // opts.repo: the git checkout the journey is testing (default HIPPOSTACK_REPO, then the cwd), so
  // the commit stamp is the worktree's, not the main project's.
  constructor(dir, opts = {}) {
    this.dir = dir;
    this.repo = opts.repo ?? process.env.HIPPOSTACK_REPO ?? process.cwd();
    // auto: every shot also checks the screen at phone width (launchWeb turns this on).
    this.auto = opts.auto ?? false;
    this.autoChecks = 0;
    this.results = [];
    this.shots = [];
    this.recording = null;
    mkdirSync(dir, { recursive: true });
  }

  async shot(page, label) {
    const safe = label.replace(/[^a-z0-9-_]+/gi, '-').toLowerCase();
    const file = join(this.dir, `${String(this.shots.length + 1).padStart(2, '0')}-${safe}.png`);
    await page.screenshot({ path: file, fullPage: true });
    this.shots.push({ label, file });
    if (this.auto) {
      await this.rawDateCheck(page, label);
      await this.contrastCheck(page, label, 'auto-contrast');
      await this.darkCheck(page, label, file);
      await this.phoneCheck(page, label, file);
    }
    return file;
  }

  // Text people can't read against its background (inside <main>, where the app's content is).
  async contrastCheck(page, label, prefix) {
    if (!(await page.locator('main, [role=main]').count())) return [];
    const { findings } = await checkLook(page, { scope: 'main, [role=main]' });
    const low = findings.filter((f) => f.kind === 'low-contrast');
    if (low.length) this.record(`${prefix}-${slug(label)}`, false, low.slice(0, 3).map((f) => `${f.where} ${f.note}`).join('; '));
    return low;
  }

  // The app's own dark mode (a .dark / data-theme="dark" style or prefers-color-scheme): switch it
  // on, re-check contrast, flag glaring light inputs, keep a -dark.png, then switch it back.
  async darkCheck(page, label, file) {
    const how = await page.evaluate(() => {
      const already = document.documentElement.matches('.dark,[data-theme=dark]') || document.body.matches('.dark,[data-theme=dark]');
      let cls = false, media = false;
      for (const sheet of document.styleSheets) {
        let rules; try { rules = sheet.cssRules; } catch { continue; }
        for (const r of rules) {
          if (r.selectorText && /\.dark\b|\[data-theme=["']?dark/.test(r.selectorText)) cls = true;
          if (r.media && /prefers-color-scheme:\s*dark/.test(r.media.mediaText)) media = true;
        }
      }
      return { already, cls, media };
    });
    if (how.already || (!how.cls && !how.media)) return;
    if (how.media) await page.emulateMedia({ colorScheme: 'dark' });
    const before = how.cls ? await page.evaluate(() => {
      const prev = { html: document.documentElement.className, body: document.body.className, theme: document.documentElement.getAttribute('data-theme') };
      document.documentElement.classList.add('dark'); document.body.classList.add('dark');
      document.documentElement.setAttribute('data-theme', 'dark');
      return prev;
    }) : null;
    await page.waitForTimeout(150);
    await this.contrastCheck(page, label, 'auto-dark-contrast');
    const glare = await page.evaluate(() => {
      const lum = (c) => { const m = c.match(/\d+(\.\d+)?/g); if (!m) return 1; const [r, g, b] = m.map(Number);
        const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
      const bgOf = (el) => { for (let e = el; e; e = e.parentElement) { const c = getComputedStyle(e).backgroundColor; if (!/rgba\(\d+, \d+, \d+, 0\)|transparent/.test(c)) return c; } return 'rgb(255,255,255)'; };
      const main = document.querySelector('main, [role=main]') ?? document.body;
      if (lum(bgOf(main)) > 0.2) return [];
      return [...main.querySelectorAll('input:not([type=checkbox]):not([type=radio]), textarea, select')]
        .filter((el) => el.getBoundingClientRect().width > 0 && lum(getComputedStyle(el).backgroundColor) > 0.8)
        .slice(0, 3).map((el) => el.getAttribute('aria-label') || el.name || el.tagName.toLowerCase());
    });
    if (glare.length) this.record(`auto-dark-inputs-${slug(label)}`, false, `bright white fields in dark mode: ${glare.join(', ')}`);
    const darkFile = file.replace(/\.png$/, '-dark.png');
    await page.screenshot({ path: darkFile, fullPage: true });
    this.shots.push({ label: `${label} (dark)`, file: darkFile });
    if (before) await page.evaluate((prev) => {
      document.documentElement.className = prev.html; document.body.className = prev.body;
      if (prev.theme === null) document.documentElement.removeAttribute('data-theme'); else document.documentElement.setAttribute('data-theme', prev.theme);
    }, before);
    if (how.media) await page.emulateMedia({ colorScheme: null });
    await page.waitForTimeout(100);
  }

  // Dates shown to people should read like "Dec 11", not "2026-12-11" (form fields excepted).
  async rawDateCheck(page, label) {
    const hit = await page.evaluate(() => {
      const root = document.querySelector('main, [role=main]') ?? document.body;
      const m = (root.innerText || '').match(/\b\d{4}-\d{2}-\d{2}\b/);
      return m ? m[0] : null;
    });
    if (hit) this.record(`auto-raw-date-${label.replace(/[^a-z0-9-_]+/gi, '-').toLowerCase()}`, false, `raw date "${hit}" shown; format it for people`);
  }

  // Automatic, so a cheaper model can't skip it: the same screen at 390px wide must fit.
  async phoneCheck(page, label, file) {
    const original = page.viewportSize();
    if (!original || original.width <= 500) return;
    await page.setViewportSize({ width: 390, height: original.height });
    await page.waitForTimeout(150);
    const r = await checkNoOverflow(page);
    // Buttons stretched tall by a flex row at phone width (e.g. align-items: stretch).
    const tall = await page.evaluate(() => [...document.querySelectorAll('button, [role=button], a.button')]
      .filter((b) => { const r = b.getBoundingClientRect(); if (!r.width || !r.height) return false;
        const lh = parseFloat(getComputedStyle(b).lineHeight) || parseFloat(getComputedStyle(b).fontSize) * 1.3;
        return r.height > Math.max(56, lh * 2.6) && (b.innerText || '').trim().split('\n').length === 1; })
      .slice(0, 3).map((b) => `"${(b.innerText || '').trim().slice(0, 20)}" ${Math.round(b.getBoundingClientRect().height)}px tall`));
    // Long-text stress: user content (inside <main>) swapped for long unbroken words, measured,
    // then put back, so overflow from long names is caught even with short test data.
    const stressed = await page.evaluate(() => {
      const main = document.querySelector('main, [role=main]');
      if (!main) return 0;
      const skip = new Set(['BUTTON', 'LABEL', 'OPTION', 'SELECT', 'SCRIPT', 'STYLE', 'TEXTAREA', 'NAV', 'TH']);
      const walker = document.createTreeWalker(main, NodeFilter.SHOW_TEXT);
      const saved = [];
      for (let n = walker.nextNode(); n; n = walker.nextNode()) {
        if (!n.nodeValue.trim() || skip.has(n.parentElement?.tagName) || n.parentElement?.closest('button, nav, label, select')) continue;
        saved.push([n, n.nodeValue]);
        n.nodeValue = 'W'.repeat(60);
      }
      window.__hippostackSaved = saved;
      return saved.length;
    });
    let long = { pass: true };
    if (stressed) {
      long = await checkNoOverflow(page);
      await page.evaluate(() => { for (const [n, v] of window.__hippostackSaved ?? []) n.nodeValue = v; delete window.__hippostackSaved; });
    }
    const phoneFile = file.replace(/\.png$/, '-phone.png');
    await page.screenshot({ path: phoneFile, fullPage: true });
    this.shots.push({ label: `${label} (phone)`, file: phoneFile });
    await page.setViewportSize(original);
    await page.waitForTimeout(100);
    this.autoChecks++;
    const safe = label.replace(/[^a-z0-9-_]+/gi, '-').toLowerCase();
    if (!r.pass) this.record(`auto-phone-fit-${safe}`, false, `at phone width: ${r.note}`);
    if (tall.length) this.record(`auto-tall-buttons-${safe}`, false, `buttons stretched tall at phone width: ${tall.join(', ')}`);
    if (r.pass && !long.pass) this.record(`auto-long-text-${safe}`, false, `long names/text at phone width: ${long.note}`);
  }

  record(ruleId, pass, note = '') {
    this.results.push({ ruleId, pass, note });
  }

  get summary() {
    const passed = this.results.filter((r) => r.pass).length;
    return { passed, failed: this.results.length - passed };
  }

  async save() {
    const file = join(this.dir, 'results.json');
    const git = (...a) => spawnSync('git', ['-C', this.repo, ...a], { encoding: 'utf8' });
    const head = git('rev-parse', 'HEAD');
    // Stamp the code version, so shipping can tell whether the proof is still current.
    const commit = head.status === 0 ? head.stdout.trim() : null;
    const dirty = commit ? git('status', '--porcelain').stdout.trim().length > 0 : null;
    writeFileSync(
      file,
      JSON.stringify(
        { summary: this.summary, results: this.results, shots: this.shots, recording: this.recording, commit, dirty },
        null,
        2,
      ),
    );
    return file;
  }
}

// Evidence lives in a temp dir when the caller gives none, so checks never fail for lack of a path.
function evidenceFor(dir, repo, auto) {
  return new Evidence(dir ?? join(process.env.TMPDIR ?? '/tmp', `hippostack-ev-${process.pid}-${Date.now()}`), { repo, auto });
}

export async function launchWeb(url, opts = {}) {
  // storage: { key: value } put into localStorage before the first page script runs (test data).
  // auto (default true): phone-width check on every shot + console/crash errors recorded.
  const { headless = true, evidenceDir, viewport = { width: 1280, height: 800 }, storage, repo, auto = true } = opts;
  const browser = await chromium.launch({ headless });
  const context = await browser.newContext({
    viewport,
    ...(evidenceDir ? { recordVideo: { dir: evidenceDir, size: viewport } } : {}),
  });
  if (storage) {
    await context.addInitScript((entries) => {
      if (sessionStorage.getItem('__hippostack_seeded')) return; // seed once; reloads keep the app's own changes
      for (const [k, v] of entries) localStorage.setItem(k, v);
      sessionStorage.setItem('__hippostack_seeded', '1');
    }, Object.entries(storage).map(([k, v]) => [k, typeof v === 'string' ? v : JSON.stringify(v)]));
  }
  const page = await context.newPage();
  await page.goto(url);
  const evidence = evidenceFor(evidenceDir, repo, auto);
  if (auto) watchErrors(page, evidence);
  return {
    browser,
    context,
    page,
    evidence,
    // Closing the context flushes the video; keep it under a stable name for the report.
    async close() {
      const video = page.video();
      await context.close();
      if (video && evidenceDir) {
        const target = join(evidenceDir, 'recording.webm');
        await video.saveAs(target);
        await video.delete();
        evidence.recording = target;
      }
      await browser.close();
    },
  };
}

export async function launchElectron(appPath, opts = {}) {
  const { evidenceDir, args = [] } = opts;
  // Test data stays separate: a fresh, empty profile per run, never the owner's real app data.
  const userDataDir = opts.userDataDir ?? mkdtempSync(join(tmpdir(), 'hippostack-electron-'));
  const app = await electron.launch({
    args: [appPath, `--user-data-dir=${userDataDir}`, ...args],
    env: { ...process.env, HIPPOSTACK_HIDDEN: '1' },
    ...(evidenceDir ? { recordVideo: { dir: evidenceDir } } : {}),
  });
  const page = await app.firstWindow();
  // Keep the window off the owner's screen; it still renders for screenshots.
  await app.evaluate(({ BrowserWindow }) => {
    for (const w of BrowserWindow.getAllWindows()) {
      w.setPosition(-10000, -10000);
      w.setSkipTaskbar?.(true);
    }
  });
  const evidence = evidenceFor(evidenceDir);
  return {
    app,
    page,
    evidence,
    async close() {
      const video = page.video();
      await app.close();
      if (video && evidenceDir) {
        const target = join(evidenceDir, 'recording.webm');
        await video.saveAs(target);
        await video.delete();
        evidence.recording = target;
      }
    },
  };
}

async function isShown(page, selector) {
  const loc = page.locator(selector);
  if ((await loc.count()) === 0) return false;
  return loc.first().isVisible();
}

// Click a point that is inside the page but outside the popup and its trigger.
async function clickOutside(page, avoid) {
  const vp = page.viewportSize() ?? { width: 1280, height: 800 };
  const boxes = [];
  for (const sel of avoid) {
    const b = await page.locator(sel).first().boundingBox();
    if (b) boxes.push(b);
  }
  const candidates = [
    [vp.width - 5, vp.height - 5],
    [vp.width - 5, 5],
    [5, vp.height - 5],
    [vp.width / 2, vp.height - 5],
  ];
  const inside = ([x, y]) =>
    boxes.some((b) => x >= b.x && x <= b.x + b.width && y >= b.y && y <= b.y + b.height);
  const [x, y] = candidates.find((c) => !inside(c)) ?? candidates[0];
  await page.mouse.click(x, y);
}

export async function checkClickOutsideCloses(page, { trigger, popup }) {
  const ruleId = 'click-outside-closes';
  await page.click(trigger);
  if (!(await isShown(page, popup))) {
    return { ruleId, pass: false, note: `${popup} did not open after clicking ${trigger}` };
  }
  await clickOutside(page, [trigger, popup]);
  await page.waitForTimeout(150);
  const open = await isShown(page, popup);
  return { ruleId, pass: !open, note: open ? `${popup} stayed open after clicking outside` : 'closed' };
}

export async function checkEscCloses(page, { trigger, popup }) {
  const ruleId = 'esc-closes';
  await page.click(trigger);
  if (!(await isShown(page, popup))) {
    return { ruleId, pass: false, note: `${popup} did not open after clicking ${trigger}` };
  }
  await page.keyboard.press('Escape');
  await page.waitForTimeout(150);
  const open = await isShown(page, popup);
  return { ruleId, pass: !open, note: open ? `${popup} stayed open after Esc` : 'closed' };
}

async function countVisible(page, selector) {
  const loc = page.locator(selector);
  let visible = 0;
  for (let i = 0; i < (await loc.count()); i++) if (await loc.nth(i).isVisible()) visible++;
  return visible;
}

export async function checkNoStackedDialogs(page, { trigger, dialog }) {
  const ruleId = 'no-stacked-dialogs';
  await page.click(trigger);
  await page.waitForTimeout(150);
  if ((await countVisible(page, dialog)) === 0) {
    return { ruleId, pass: false, note: `${dialog} did not open after clicking ${trigger}` };
  }
  // Second open while the first is still showing: force, because a real modal may cover the trigger.
  await page.click(trigger, { force: true }).catch(() => {});
  await page.waitForTimeout(150);
  const visible = await countVisible(page, dialog);
  if (visible === 0) {
    // A toggle closes on the second click, so stacking can't happen; say so instead of a bare pass.
    return { ruleId, pass: true, note: 'trigger is a toggle (second click closed it); stacking not possible' };
  }
  return {
    ruleId,
    pass: visible <= 1,
    note: visible <= 1 ? `${visible} dialog visible` : `${visible} dialogs stacked`,
  };
}

// Measure the action by a number shown on screen (`counter`) or by how many `items` exist.
export async function checkDoubleClickOnce(page, { button, counter, items }) {
  const ruleId = 'double-click-once';
  const read = items
    ? () => page.locator(items).count()
    : async () => Number.parseInt((await page.locator(counter).innerText()).trim(), 10);
  const before = await read();
  await page.dblclick(button);
  await page.waitForTimeout(200);
  const rose = (await read()) - before;
  const note = rose === 1 ? 'action ran once'
    : rose === 0 ? 'action ran 0 times: the button did nothing'
    : `action ran ${rose} times on one double-click`;
  return { ruleId, pass: rose === 1, note };
}

// Content must fit the window width; optionally check at a narrower width, then restore.
export async function checkNoOverflow(page, { width } = {}) {
  const ruleId = 'no-overflow';
  const original = page.viewportSize();
  if (width) {
    await page.setViewportSize({ width, height: original?.height ?? 800 });
    await page.waitForTimeout(100);
  }
  const { scroll, client, offscreen } = await page.evaluate(() => {
    const client = document.documentElement.clientWidth;
    // Visible elements whose box runs past the right edge (catches overflow hidden by CSS).
    const offscreen = [...document.body.querySelectorAll('*')]
      .filter((el) => {
        const r = el.getBoundingClientRect();
        return r.width > 0 && r.height > 0 && r.right > client + 1 && getComputedStyle(el).visibility !== 'hidden';
      })
      .slice(0, 3)
      .map((el) => el.id ? `#${el.id}` : el.tagName.toLowerCase());
    return { scroll: document.documentElement.scrollWidth, client, offscreen };
  });
  if (width && original) await page.setViewportSize(original);
  const pass = scroll <= client + 1 && offscreen.length === 0;
  const note = pass
    ? `fits (${scroll}px in ${client}px)`
    : scroll > client + 1
      ? `content ${scroll}px wide in a ${client}px window`
      : `cut off at the right edge: ${offscreen.join(', ')}`;
  return { ruleId, pass, note };
}

// Record console errors, page crashes and failed requests as `errors-visible` failures.
// Call right after launch; returns a function that stops watching.
const watched = new WeakMap(); // page -> Set of Evidence already watching it
export function watchErrors(page, evidence) {
  const set = watched.get(page) ?? new Set();
  if (set.has(evidence)) return () => {};
  set.add(evidence);
  watched.set(page, set);
  const onConsole = (msg) => {
    if (msg.type() === 'error') evidence.record('errors-visible', false, `console error: ${msg.text()}`);
  };
  const onPageError = (err) => evidence.record('errors-visible', false, `page crashed: ${err.message}`);
  const onFailed = (req) =>
    evidence.record('errors-visible', false, `request failed: ${req.url()} (${req.failure()?.errorText ?? 'unknown'})`);
  page.on('console', onConsole);
  page.on('pageerror', onPageError);
  page.on('requestfailed', onFailed);
  return () => {
    watched.get(page)?.delete(evidence);
    page.off('console', onConsole);
    page.off('pageerror', onPageError);
    page.off('requestfailed', onFailed);
  };
}

// Assertions that observe the page and record the result themselves, with a screenshot,
// so a journey can't record a pass it never saw. They wait up to `timeout` ms (default 2000)
// for the expected state, because many apps redraw a moment after a click.
async function settle(check, timeout) {
  const end = Date.now() + timeout;
  for (;;) {
    const r = await check();
    if (r.ok || Date.now() >= end) return r;
    await new Promise((res) => setTimeout(res, 100));
  }
}

export async function expectVisible(page, evidence, id, selector, { timeout = 2000 } = {}) {
  const loc = page.locator(selector);
  const { ok: shown } = await settle(async () => ({ ok: (await loc.count()) > 0 && (await loc.first().isVisible()) }), timeout);
  await evidence.shot(page, id);
  evidence.record(id, shown, shown ? `${selector} visible` : `${selector} not visible`);
  return shown;
}

export async function expectText(page, evidence, id, selector, expected, { timeout = 2000 } = {}) {
  const loc = page.locator(selector);
  const { ok: pass, seen } = await settle(async () => {
    const seen = (await loc.count()) > 0 ? (await loc.first().innerText()).trim() : null;
    return { ok: typeof expected === 'string' ? seen === expected : expected.test(seen ?? ''), seen };
  }, timeout);
  await evidence.shot(page, id);
  evidence.record(id, pass, pass ? `saw "${seen}"` : `expected ${expected}, saw "${seen}"`);
  return pass;
}

// What a user can interact with: the accessibility tree, plus clickable things that have no
// proper role (a div with a click handler), which keyboard and screen-reader users can't reach.
export async function discover(page) {
  const aria = await page.locator('body').ariaSnapshot();
  const clickableWithoutRole = await page.evaluate(() => {
    const roles = new Set(['button', 'link', 'menuitem', 'tab', 'checkbox', 'radio', 'option', 'switch']);
    const native = new Set(['A', 'BUTTON', 'INPUT', 'SELECT', 'TEXTAREA', 'SUMMARY', 'LABEL']);
    return [...document.body.querySelectorAll('*')]
      .filter((el) => !native.has(el.tagName) && !roles.has(el.getAttribute('role') ?? ''))
      .filter((el) => el.hasAttribute('onclick') || getComputedStyle(el).cursor === 'pointer')
      .filter((el) => !el.parentElement || getComputedStyle(el.parentElement).cursor !== 'pointer')
      .slice(0, 20)
      .map((el) => `${el.tagName.toLowerCase()}${el.id ? '#' + el.id : ''} "${el.textContent.trim().slice(0, 30)}"`);
  });
  return { aria, clickableWithoutRole };
}

// Look check: things that make an interface hard to use or look machine-made.
// Returns { ruleId: 'look', pass, findings: [{ kind, where, note }] }.
// baseline: findings from before the change (e.g. a run on the main branch); those are skipped,
// so only problems the job introduced are reported. Repeats of the same element are merged.
export async function checkLook(page, { scope = 'body', baseline = [] } = {}) {
  const findings = await page.evaluate((scopeSel) => {
    const root = document.querySelector(scopeSel) ?? document.body;
    const out = [];
    const name = (el) => `${el.tagName.toLowerCase()}${el.id ? '#' + el.id : ''} "${(el.textContent || '').trim().slice(0, 30)}"`;
    const parse = (c) => {
      const m = c.match(/rgba?\(([^)]+)\)/);
      if (!m) return null;
      const [r, g, b, a = 1] = m[1].split(/[ ,/]+/).filter(Boolean).map(Number);
      return { r, g, b, a };
    };
    const lum = ({ r, g, b }) => {
      const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
      return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
    };
    const bgOf = (el) => {
      for (let e = el; e; e = e.parentElement) {
        const c = parse(getComputedStyle(e).backgroundColor);
        if (c && c.a > 0) return c;
      }
      return { r: 255, g: 255, b: 255, a: 1 };
    };
    const visible = (el) => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(el).visibility !== 'hidden'; };
    const emoji = /^\s*\p{Extended_Pictographic}/u;

    for (const el of [root, ...root.querySelectorAll('*')]) {
      if (!visible(el)) continue;
      const cs = getComputedStyle(el);
      const clip = cs.backgroundClip || cs.webkitBackgroundClip;
      if ((clip === 'text' || cs.webkitBackgroundClip === 'text') && /gradient/.test(cs.backgroundImage)) {
        out.push({ kind: 'gradient-text', where: name(el), note: 'gradient-filled text' });
        continue;
      }
      const ownText = [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
      if (ownText) {
        const fg = parse(cs.color);
        if (fg && fg.a > 0) {
          const bg = bgOf(el);
          const mix = { r: fg.r * fg.a + bg.r * (1 - fg.a), g: fg.g * fg.a + bg.g * (1 - fg.a), b: fg.b * fg.a + bg.b * (1 - fg.a) };
          const [hi, lo] = [lum(mix), lum(bg)].sort((x, y) => y - x);
          const ratio = (hi + 0.05) / (lo + 0.05);
          const size = parseFloat(cs.fontSize);
          const large = size >= 24 || (size >= 18.66 && Number(cs.fontWeight) >= 700);
          if (ratio < (large ? 3 : 4.5)) out.push({ kind: 'low-contrast', where: name(el), note: `contrast ${ratio.toFixed(1)}:1` });
        }
      }
      const interactive = el.matches('button, a[href], input, select, textarea, [role=button], [role=menuitem], [role=tab]');
      if (interactive) {
        if (emoji.test(el.textContent || '')) out.push({ kind: 'emoji-icon', where: name(el), note: 'emoji used as an icon' });
        const r = el.getBoundingClientRect();
        if (r.width < 24 || r.height < 24) out.push({ kind: 'tiny-target', where: name(el), note: `${Math.round(r.width)}x${Math.round(r.height)}px, under 24px` });
      }
    }
    return out;
  }, scope);
  const key = (f) => `${f.kind}|${f.where}`;
  const known = new Set(baseline.map(key));
  const seen = new Set();
  const fresh = [];
  let skipped = 0;
  for (const f of findings) {
    if (seen.has(key(f))) continue;
    seen.add(key(f));
    if (known.has(key(f))) skipped++;
    else fresh.push(f);
  }
  return { ruleId: 'look', pass: fresh.length === 0, findings: fresh, skipped };
}
