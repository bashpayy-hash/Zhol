// Slide-4 tablet screens, made to read at a glance when the tablet is only ~60 px on the slide:
// one idea per screen, big shapes, no small text.
//   gmaps2.png  Google Maps: a fat blue route straight up into the tunnel, the Google Maps pin at the end, no warning
//   zhol2.png   zhol: the zhol logo, the tunnel crossed out in red, a fat green route around it over the pass
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const pin = fs.readFileSync(path.join(__dirname, 'gmaps.svg'), 'utf8').replace(/^<svg[^>]*>/, '').replace(/<\/svg>\s*$/, '');
const logo = 'data:image/png;base64,' + fs.readFileSync(path.join(__dirname, 'zhol-logo.png')).toString('base64');
const page = (W, H, body) => `<!doctype html><style>*{margin:0} html,body{width:${W}px;height:${H}px;overflow:hidden}</style><body>${body}</body>`;
// Google Maps, portrait 300 x 400
const gmaps = page(300, 400, `<svg viewBox="0 0 300 400" width="300" height="400">
<rect width="300" height="400" fill="#eef0eb"/>
<path d="M0 70 C80 40 170 95 300 55 L300 0 L0 0Z" fill="#cfe5c4"/>
<path d="M0 300 C60 280 90 330 160 400 L0 400Z" fill="#cfe5c4"/>
<path d="M-20 250 C80 230 200 280 320 240" stroke="#fff" stroke-width="22" fill="none"/>
<path d="M150 420 L150 -20" stroke="#fff" stroke-width="30" fill="none"/>
<g transform="translate(150 150)"><path d="M-46 22 L-46 -6 A46 46 0 0 1 46 -6 L46 22Z" fill="#9aa0a6"/><path d="M-28 22 L-28 -2 A28 28 0 0 1 28 -2 L28 22Z" fill="#5f6368"/></g>
<path d="M150 400 L150 175" stroke="#1967d2" stroke-width="34" stroke-linecap="round"/>
<path d="M150 400 L150 175" stroke="#4285f4" stroke-width="24" stroke-linecap="round"/>
<g transform="translate(108 20) scale(0.92)">${pin}</g>
</svg>`);
// zhol, landscape 360 x 300
const zhol = page(360, 300, `<div style="position:absolute;inset:0;background:#f6f3ea"></div>
<svg viewBox="0 0 360 300" width="360" height="300" style="position:absolute;inset:0">
<rect y="84" width="360" height="216" fill="#ece7d9"/>
<path d="M180 320 L180 150" stroke="#fff" stroke-width="26"/>
<path d="M180 300 L180 250 C 90 240 70 150 140 110 L 200 84" stroke="#2f6b4a" stroke-width="26" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
<g transform="translate(180 168)"><circle r="40" fill="#a2311e"/><path d="M-17 -17 L17 17 M17 -17 L-17 17" stroke="#fff" stroke-width="12" stroke-linecap="round"/></g>
</svg>
<div style="position:absolute;left:0;top:0;right:0;height:84px;display:flex;align-items:center;justify-content:center;background:#f6f3ea;border-bottom:3px solid #e2dbcc"><img src="${logo}" style="height:64px"></div>`);
(async () => {
  const b = await chromium.launch();
  for (const [name, html, W, H] of [['gmaps2.png', gmaps, 300, 400], ['zhol2.png', zhol, 360, 300]]) {
    const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 3 });
    await p.setContent(html); await p.waitForTimeout(200);
    await p.screenshot({ path: path.join(__dirname, name) }); await p.close();
  }
  await b.close(); console.log('ok');
})();
