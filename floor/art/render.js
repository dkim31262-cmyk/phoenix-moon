const { chromium } = require('playwright');
const { build, W, H } = require('./art.js');
const out = process.argv[2];
const words = `<div style="position:absolute;left:0;right:0;top:2364px;text-align:center">
<div style="font-family:'Taviraj',serif;font-size:60px;font-weight:500;color:#E8C872;line-height:1.2">คืนฐาน แล้วกลับไปใช้ชีวิต</div>
<svg width="420" height="40" viewBox="0 0 420 40" style="display:block;margin:10px auto 8px"><line x1="10" y1="20" x2="180" y2="20" stroke="#E8C872" stroke-opacity=".7" stroke-width="1.5"/><line x1="240" y1="20" x2="410" y2="20" stroke="#E8C872" stroke-opacity=".7" stroke-width="1.5"/><circle cx="210" cy="20" r="12" fill="#141C3E" stroke="#E8C872" stroke-width="1.5"/><path d="M210,8 A12,12 0 0 1 210,32 A6,12 0 0 0 210,8 Z" fill="#F3E3B0"/></svg>
<div style="font-family:'Cinzel',serif;font-size:22px;letter-spacing:.12em;color:#F2EBDD;opacity:.82">RESTORE THE FLOOR · RETURN TO LIFE</div></div>`;
const page = (o) => `<!DOCTYPE html><html><head><link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@400;600&family=Taviraj:wght@400;500&display=swap" rel="stylesheet">
<style>html,body{margin:0;background:#03050C}</style></head><body><div style="position:relative;width:${W}px;height:${H}px">
<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg" style="position:absolute;inset:0">${build(o)}</svg>${o.words ? words : ''}</div></body></html>`;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  for (const [name, o] of [['moon-art-grand-lock', { words: true, quiet: false }], ['moon-art-grand-home', { words: false, quiet: true }]]) {
    await p.setContent(page(o), { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: `${out}/${name}-1290x2796.png` });
  }
  await b.close();
})();
