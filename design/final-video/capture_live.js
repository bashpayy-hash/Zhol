// Live layers of zhol.live for the video (owner, 1 Dec 2026: «всё ещё не хватает динамики на сайте… чтобы… элементы
// там постепенно появлялись, то хотя бы… процентажи»). For each screen it saves three pictures and the boxes:
//   <id>-base.jpg   the page with the animated elements hidden (what stays put),
//   <id>-full.jpg   the page with the elements, but their counted numbers blank and their bars empty,
//   <id>-parts.jpg  the same with the inner parts that come in on their own (only where a shot has them),
// and live.json: each element's box in CSS pixels of a 1460 × 913 window, how it moves, and each number to count.
// The video (hf/build.py) shows windows into these pictures and counts the numbers itself, so nothing is redrawn by
// hand. The stylesheet can be swapped for a local one (argument 2) so a fix shows before it is deployed.
//   NODE_PATH=/opt/node-tools/node_modules node capture_live.js hf/assets/live [site/assets/zhol.css]
const { chromium } = require('playwright');
const fs = require('fs');
const out = process.argv[2], css = process.argv[3];
const W = 1460, H = 913;
const STILL = '.asst-bubble,.asst-launch{visibility:hidden !important} canvas{visibility:hidden !important} '
  + '*,*::before,*::after{transition:none !important;animation:none !important} textarea::placeholder{color:transparent !important} '
  + '.rd-row.flash{box-shadow:none !important} *:focus{outline:none !important} [data-hv]{visibility:hidden !important} [data-tc]{color:transparent !important} [data-hb]{visibility:hidden !important}';

const SHOTS = [
  { id: 'home', url: '/', at: async p => 0,
    els: [['.landing-hero .kicker', 'rise'], ['.landing-hero h1', 'lines'], ['.landing-hero .lead', 'lines'],
          ['.landing-hero .actions .btn', 'pop', 1], ['.landing-hero .hero-quick', 'rise'], ['.landing-hero .hero-proof', 'rise']] },
  { id: 'radar', url: '/radar', at: async p => 0,
    els: [['.rd-cover .kicker', 'rise'], ['.rd-cover h1', 'lines'], ['.rd-cover .lead', 'lines'], ['.rd-cover-small', 'rise', 1],
          ['.rd-below > .stack', 'rise'], ['#rd-brief li', 'rise', 1]] },
  // the list on the Brenner route: its events have different chances (owner, 1 Dec 2026: «3 раза 93% встречается. Это не
  // сильно круто»)
  { id: 'list', url: '/radar',
    prep: async p => {
      const sel = p.locator('#rd-route');
      const opts = await sel.locator('option').allTextContents();
      const want = opts.find(o => /Milano/.test(o) && /M[üu]nchen/.test(o) && /Brenner/.test(o)) || opts[1];
      await sel.selectOption({ label: want }); await p.waitForTimeout(1500);
    },
    at: async p => top(p, '.rd-row', 100),
    els: [['.rd-row', 'rise', 1]], count: '.rd-row .rd-p', bars: '.rd-row .rd-bar i' },
  { id: 'route', url: '/radar',
    prep: async p => {
      const sel = p.locator('#rd-route');
      const opts = await sel.locator('option').allTextContents();
      const want = opts.find(o => /Milano/.test(o) && /M[üu]nchen/.test(o) && /Brenner/.test(o)) || opts.find(o => /Brenner/.test(o)) || opts[1];
      await sel.selectOption({ label: want }); await p.waitForTimeout(1500);
      console.log('route', want);
    },
    at: async p => top(p, '.rd-below', 150),
    els: [['#rd-route', 'pop'], ['#rd-brief li', 'rise', 1]] },
  // what it costs and the best plan, on an event whose chance is not 93% (the road hauliers' stoppage, priced per vehicle)
  { id: 'plan', url: '/radar', dialog: true,
    prep: async p => {
      await p.locator('#rd-route').selectOption({ value: '' }); await p.waitForTimeout(1200);   // the route step is remembered
      const rows = p.locator('.rd-row').filter({ hasText: /hauliers|autotrasport/i });
      const row = (await rows.count()) ? rows.first() : p.locator('.rd-row').filter({ hasText: /Holiday truck ban/ }).first();
      await row.scrollIntoViewIfNeeded();
      await row.locator('.rd-open').click({ force: true }); await p.waitForTimeout(1500);
    },
    at: null,
    els: [['dialog.ex .ex-card', 'dialog'], ['dialog.ex .ex-math li', 'pop', 1, 1]],
    count: 'dialog.ex .ex-chance b', bars: 'dialog.ex .ex-pbar i', mark: 'dialog.ex .ex-gist' },
  { id: 'risk', url: '/risk-report', at: async p => top(p, '.rp-save', 86),
    els: [['.rp-save', 'rise'], ['.rp-save-row > div', 'rise', 1, 1], ['.rp-tile', 'rise', 1], ['#rp-est', 'rise']],
    count: '.rp-save-big' },
  { id: 'report', url: '/report', at: async p => top(p, '#tell', 60),
    els: [['#tell .kicker', 'rise'], ['#tell h2', 'lines'], ['.rp-chat .asst-msg', 'rise', 1], ['.rp-chat .asst-compose', 'rise']],
    type: ['.rp-chat textarea', 'Queue at the Brenner, southbound, about 4 km. Trucks stopped since 6:30.'] },
];

async function top(p, sel, y) {
  return p.evaluate(([s, y]) => { const e = document.querySelector(s); return Math.max(0, Math.round(e.getBoundingClientRect().top + scrollY - y)); }, [sel, y]);
}

// boxes of the elements, line by line for 'lines', in viewport CSS pixels, clipped to the window
async function boxes(p, spec) {
  return p.evaluate(([spec, W, H]) => {
    const clip = r => { const x0 = Math.max(0, r.left), y0 = Math.max(66, r.top), x1 = Math.min(W, r.right), y1 = Math.min(H, r.bottom);
      return x1 - x0 > 2 && y1 - y0 > 2 ? [Math.round(x0), Math.round(y0), Math.round(x1 - x0), Math.round(y1 - y0)] : null; };
    const res = [];
    for (const [sel, anim, all, level] of spec.els) {
      const nodes = [...document.querySelectorAll(sel)].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.bottom > 66 && r.top < H; });
      for (const e of (all ? nodes : nodes.slice(0, 1))) {
        if (anim === 'lines') {
          const rg = document.createRange(); rg.selectNodeContents(e);
          const lines = [];
          for (const r of rg.getClientRects()) {
            const l = lines.find(q => Math.abs(q.top - r.top) < 6);
            if (l) { l.left = Math.min(l.left, r.left); l.right = Math.max(l.right, r.right); l.top = Math.min(l.top, r.top); l.bottom = Math.max(l.bottom, r.bottom); }
            else lines.push({ left: r.left, right: r.right, top: r.top, bottom: r.bottom });
          }
          lines.forEach(l => { const b = clip({ left: l.left - 6, right: l.right + 6, top: l.top - 4, bottom: l.bottom + 6 }); if (b) res.push({ sel, anim: 'line', level: level || 0, box: b }); });
        } else {
          const b = clip(e.getBoundingClientRect());
          if (b) res.push({ sel, anim, level: level || 0, box: b });
        }
        e.setAttribute('data-hv-' + (level || 0), '');
      }
    }
    const style = e => { const c = getComputedStyle(e); return { size: parseFloat(c.fontSize), weight: c.fontWeight, color: c.color, ls: c.letterSpacing, lh: c.lineHeight }; };
    const counts = spec.count ? [...document.querySelectorAll(spec.count)].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.bottom > 66 && r.top < H; }).map(e => {
      const rg = document.createRange(); rg.selectNodeContents(e); const r = rg.getBoundingClientRect();
      const align = getComputedStyle(e.parentElement).textAlign;
      const st = style(e);                                    // read the colour before it is blanked
      e.setAttribute('data-tc', '');
      return { text: e.textContent.trim(), box: [r.left, r.top, r.width, r.height].map(v => Math.round(v * 10) / 10), align: /right|end/.test(align) ? 'right' : 'left', ...st };
    }) : [];
    const bars = spec.bars ? [...document.querySelectorAll(spec.bars)].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.bottom > 66 && r.top < H; }).map(e => {
      const r = e.getBoundingClientRect(); const c = getComputedStyle(e);
      e.setAttribute('data-hb', '');
      return { box: [r.left, r.top, r.width, r.height].map(v => Math.round(v * 10) / 10), color: c.backgroundColor, radius: c.borderRadius };
    }) : [];
    let marks = [];
    if (spec.mark) { const e = document.querySelector(spec.mark); if (e) { const rg = document.createRange(); rg.selectNodeContents(e);
      const lines = [];
      for (const r of rg.getClientRects()) { const l = lines.find(q => Math.abs(q.top - r.top) < 6); if (l) { l.left = Math.min(l.left, r.left); l.right = Math.max(l.right, r.right); } else lines.push({ left: r.left, right: r.right, top: r.top, bottom: r.bottom }); }
      marks = lines.map(l => [l.left - 4, l.top, l.right - l.left + 8, l.bottom - l.top].map(v => Math.round(v))); } }
    let type = null;
    if (spec.type) { const e = document.querySelector(spec.type[0]); if (e) { const r = e.getBoundingClientRect(); const c = getComputedStyle(e);
      type = { text: spec.type[1], box: [r.left + parseFloat(c.paddingLeft), r.top + parseFloat(c.paddingTop), r.width, r.height].map(v => Math.round(v)), ...style(e) }; } }
    return { els: res, counts, bars, marks, type };
  }, [spec, W, H]);
}

const hide = (p, levels) => p.evaluate(levels => {
  document.querySelectorAll('[data-hv]').forEach(e => e.removeAttribute('data-hv'));
  for (const l of levels) document.querySelectorAll('[data-hv-' + l + ']').forEach(e => e.setAttribute('data-hv', ''));
}, levels);

(async () => {
  const b = await chromium.launch({ proxy: { server: process.env.HTTPS_PROXY } });
  const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1.5 });
  if (css) await p.route(/zhol\.css/, r => r.fulfill({ contentType: 'text/css', body: fs.readFileSync(css, 'utf8') }));
  const all = {};
  for (const s of SHOTS) {
    await p.goto('https://zhol.live' + s.url, { waitUntil: 'load', timeout: 60000 }); await p.waitForTimeout(4000);
    await p.addStyleTag({ content: STILL });
    if (s.prep) await s.prep(p);
    if (s.at) { const y = await s.at(p); await p.evaluate(y => window.scrollTo(0, y), y); await p.waitForTimeout(1500); }
    const info = await boxes(p, { els: s.els, count: s.count, bars: s.bars, mark: s.mark, type: s.type });
    const shot = async name => { await p.waitForTimeout(250); await p.screenshot({ path: `${out}/${s.id}-${name}.jpg`, type: 'jpeg', quality: 90 }); };
    const hasParts = info.els.some(e => e.level === 1);
    if (hasParts) { await hide(p, []); await shot('parts'); }
    await hide(p, [1]); await shot('full');
    if (s.dialog) {
      const bd = await p.evaluate(() => getComputedStyle(document.querySelector('dialog.ex'), '::backdrop').backgroundColor);
      info.backdrop = bd;
      await p.keyboard.press('Escape'); await p.waitForTimeout(800);
      await p.evaluate(() => { document.activeElement && document.activeElement.blur(); document.querySelectorAll('.flash').forEach(e => e.classList.remove('flash')); });
      await p.evaluate(() => document.querySelectorAll('[data-tc],[data-hb]').forEach(e => { e.removeAttribute('data-tc'); e.removeAttribute('data-hb'); }));
      await shot('base');
    } else { await hide(p, [0, 1]); await shot('base'); }
    info.parts = hasParts;
    all[s.id] = info;
    console.log(s.id, 'els', info.els.length, 'counts', info.counts.map(c => c.text).join(' '), 'bars', info.bars.length, 'marks', info.marks.length, info.type ? 'type' : '');
  }
  fs.writeFileSync(`${out}/live.json`, JSON.stringify(all, null, 1));
  await b.close();
})();
