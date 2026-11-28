// Renders the two app screens that go on the devices in the slide-4 scenes: Google Maps (left) and zhol (right).
// node screens.js <W> <H>   writes gmaps-screen.png and zhol-screen.png at W x H (2x)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const W = +process.argv[2] || 600, H = +process.argv[3] || 450;
const gm = fs.readFileSync(path.join(__dirname, 'gmaps.svg'), 'utf8').replace('<svg ', `<svg width="${Math.round(Math.min(W, H) * 0.15)}" height="${Math.round(Math.min(W, H) * 0.215)}" `);
const logo = 'data:image/png;base64,' + fs.readFileSync(path.join(__dirname, 'zhol-logo.png')).toString('base64');
const base = `* { margin: 0; box-sizing: border-box } html, body { width: ${W}px; height: ${H}px; overflow: hidden; font-family: Arial, sans-serif }`;
// a simple map: two roads, a tunnel in the hills, the route straight into it (Maps) or around it over the pass (zhol)
const map = (route) => `<svg viewBox="0 0 600 450" width="${W}" height="${H}" preserveAspectRatio="xMidYMid slice" style="position:absolute; inset:0">
<rect width="600" height="450" fill="#eef0e6"/>
<path d="M0 120 C120 90 200 160 330 110 S520 60 600 90 L600 0 L0 0Z" fill="#d6e6c8"/>
<ellipse cx="350" cy="200" rx="120" ry="70" fill="#cfdcc0"/>
<path d="M300 470 C300 360 320 260 350 200" stroke="#fff" stroke-width="26" fill="none"/>
<path d="M350 200 C370 130 360 60 380 -20" stroke="#fff" stroke-width="26" fill="none"/>
<path d="M300 300 C220 260 200 190 240 140 C280 90 330 70 372 40" stroke="#fff" stroke-width="20" fill="none"/>
<path d="M60 470 C120 380 200 330 300 300" stroke="#fff" stroke-width="16" fill="none"/>
<rect x="326" y="186" width="48" height="30" rx="15" fill="#9aa0a6"/>
${route}
</svg>`;
const gmaps = `<!doctype html><style>${base}</style><body>
${map(`<path d="M300 470 C300 360 320 260 350 200 C370 130 360 60 380 -20" stroke="#1967d2" stroke-width="26" fill="none" stroke-linecap="round"/>
<path d="M300 470 C300 360 320 260 350 200 C370 130 360 60 380 -20" stroke="#4285f4" stroke-width="17" fill="none" stroke-linecap="round"/>
<circle cx="301" cy="400" r="13" fill="#fff" stroke="#1967d2" stroke-width="6"/>`)}
<div style="position:absolute; left:${W * 0.05}px; top:${H * 0.05}px; right:${W * 0.05}px; height:${Math.min(W, H) * 0.27}px; background:#fff; border-radius:999px; box-shadow:0 2px 6px rgba(0,0,0,.25); display:flex; align-items:center; gap:${W * 0.03}px; padding:0 ${W * 0.04}px">
${gm}<div style="flex:1; height:${H * 0.035}px; border-radius:9px; background:#dadce0"></div></div>
<div style="position:absolute; left:${W * 0.05}px; bottom:${H * 0.05}px; width:${W * 0.62}px; height:${Math.min(W, H) * 0.22}px; background:#fff; border-radius:${H * 0.04}px; box-shadow:0 2px 6px rgba(0,0,0,.25); display:flex; align-items:center; padding-left:${W * 0.04}px">
<p style="font-size:${Math.min(W, H) * 0.14}px; font-weight:700; color:#188038; white-space:nowrap">12 min</p></div>
</body>`;
const zhol = `<!doctype html><style>${base}</style><body style="background:#f6f3ea">
${map(`<path d="M300 470 C300 360 320 260 350 200" stroke="#a2311e" stroke-width="9" fill="none" stroke-dasharray="4 14" stroke-linecap="round"/>
<g transform="translate(350 200) scale(1.5)"><circle r="26" fill="#a2311e"/><path d="M-11 -11 L11 11 M11 -11 L-11 11" stroke="#fff" stroke-width="7" stroke-linecap="round"/></g>
<path d="M300 470 C300 380 300 330 300 300 C220 260 200 190 240 140 C280 90 330 70 372 40" stroke="#2f6b4a" stroke-width="22" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`)}
<div style="position:absolute; left:0; top:0; right:0; height:${H * 0.27}px; background:#f6f3ea; border-bottom:2px solid #e2dbcc; display:flex; align-items:center; padding-left:${W * 0.05}px">
<img src="${logo}" style="height:${H * 0.2}px"></div>
<div style="position:absolute; right:${W * 0.05}px; bottom:${H * 0.06}px; background:#2f6b4a; color:#fff; border-radius:999px; padding:${H * 0.025}px ${W * 0.04}px; font-size:${H * 0.09}px; font-weight:700">Take the pass</div>
</body>`;
(async () => {
  const b = await chromium.launch();
  for (const [name, html] of [['gmaps-screen.png', gmaps], ['zhol-screen.png', zhol]]) {
    const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 2 });
    await p.setContent(html); await p.waitForTimeout(200);
    await p.screenshot({ path: path.join(__dirname, name) }); await p.close();
  }
  await b.close(); console.log('ok', W, H);
})();
