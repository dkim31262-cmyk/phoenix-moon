// Moon Art · Grand Lunar Hall, grand edition: original moonlit castle in two ranges, rose-window moon, kintsugi seams, glory rays, shooting stars, still water.
const W = 1290, H = 2796, MX = 645, MY = 1330, MR = 300;
function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const f1 = n => n.toFixed(1);
function phasePath(cx, cy, r, p) {               // p: 0 new, .25 first quarter, .5 full, .75 last quarter
  const f = (1 - Math.cos(2 * Math.PI * p)) / 2, wax = p < 0.5;
  if (f < 0.02) return '';
  if (f > 0.98) return `M${cx},${cy - r} A${r},${r} 0 1 1 ${cx},${cy + r} A${r},${r} 0 1 1 ${cx},${cy - r} Z`;
  const rx = f1(r * Math.abs(1 - 2 * f));
  const s1 = wax ? 1 : 0, s2 = wax ? (f > 0.5 ? 1 : 0) : (f > 0.5 ? 0 : 1);
  return `M${cx},${cy - r} A${r},${r} 0 0 ${s1} ${cx},${cy + r} A${rx},${r} 0 0 ${s2} ${cx},${cy - r} Z`;
}
function arch(x0, x1, springY, rr) {            // pointed (lancet) arch, two circular arcs
  const r = (x1 - x0) * rr, cxL = x0 + r, cxR = x1 - r, ax = (x0 + x1) / 2;
  const ay = springY - Math.sqrt(r * r - (cxL - ax) ** 2);
  return { d: `M${x0},2400 L${x0},${springY} A${r},${r} 0 0 1 ${ax},${f1(ay)} A${r},${r} 0 0 1 ${x1},${springY} L${x1},2400`, ay, r, cxL, cxR };
}
function build({ words, quiet }) {
  const R = rng(1717);
  let s = '';
  // sky and halo
  s += `<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#03050C"/><stop offset=".42" stop-color="#0A1130"/><stop offset=".78" stop-color="#16204A"/><stop offset="1" stop-color="#0B1028"/></linearGradient>
  <radialGradient id="halo" cx="${MX}" cy="${MY}" r="760" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#F3E3B0" stop-opacity=".30"/><stop offset=".45" stop-color="#F3E3B0" stop-opacity=".10"/><stop offset="1" stop-color="#F3E3B0" stop-opacity="0"/></radialGradient>
  <radialGradient id="moonfill" cx="${MX - 70}" cy="${MY - 80}" r="${MR * 1.25}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#FBF5E4"/><stop offset=".7" stop-color="#EEDFB6"/><stop offset="1" stop-color="#D9C38C"/></radialGradient>
  <linearGradient id="gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8E6A12"/><stop offset=".5" stop-color="#C99A2E"/><stop offset="1" stop-color="#9C7418"/></linearGradient>
  <linearGradient id="mist" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8CA0DC" stop-opacity="0"/><stop offset=".5" stop-color="#8CA0DC" stop-opacity=".13"/><stop offset="1" stop-color="#8CA0DC" stop-opacity="0"/></linearGradient>
  <filter id="soft"><feGaussianBlur stdDeviation="9"/></filter>
  <filter id="glow" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="7"/></filter>
  <filter id="haze" x="-.5" y="-.5" width="2" height="2"><feGaussianBlur stdDeviation="70"/></filter>
  <clipPath id="moonclip"><circle cx="${MX}" cy="${MY}" r="${MR}"/></clipPath>
  <radialGradient id="rayfade" cx="${MX}" cy="${MY}" r="1050" gradientUnits="userSpaceOnUse"><stop offset=".28" stop-color="#fff" stop-opacity="1"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
  <mask id="raymask" maskUnits="userSpaceOnUse" x="0" y="0" width="${W}" height="${H}"><rect width="${W}" height="${H}" fill="url(#rayfade)"/></mask>
  <linearGradient id="water" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0E1740"/><stop offset="1" stop-color="#04060F"/></linearGradient>
  <linearGradient id="farfade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#16204E"/><stop offset="1" stop-color="#0C1332"/></linearGradient>
  </defs>
  <rect width="${W}" height="${H}" fill="url(#sky)"/>
  <ellipse cx="640" cy="700" rx="1100" ry="150" transform="rotate(-28 640 700)" fill="#9FB1E8" opacity=".10" filter="url(#haze)"/>
  <circle cx="${MX}" cy="${MY}" r="760" fill="url(#halo)"/>`;
  // glory rays: thin wedges from the moon, fading out
  s += `<g mask="url(#raymask)" fill="#F3E3B0" opacity="${quiet ? .5 : 1}">`;
  for (let k = 0; k < 36; k++) {
    const a0 = (k * 10 - 1.1) * Math.PI / 180, a1 = (k * 10 + 1.1) * Math.PI / 180, L = 1150;
    s += `<path d="M${MX},${MY} L${f1(MX + L * Math.cos(a0))},${f1(MY + L * Math.sin(a0))} L${f1(MX + L * Math.cos(a1))},${f1(MY + L * Math.sin(a1))} Z" opacity="${k % 2 ? .035 : .06}"/>`;
  }
  s += `</g>`;
  // denser small stars along the haze band
  for (let i = 0; i < 260; i++) { const t = R() * 2 - 1, off = (R() - .5) * 260; const x = 640 + t * 1100 * Math.cos(-28 * Math.PI / 180) - off * Math.sin(-28 * Math.PI / 180); const y = 700 + t * 1100 * Math.sin(-28 * Math.PI / 180) + off * Math.cos(-28 * Math.PI / 180); if (x < 0 || x > W || y < 0 || Math.hypot(x - MX, y - MY) < 520) continue; s += `<circle cx="${f1(x)}" cy="${f1(y)}" r="${f1(0.5 + R() * 0.9)}" fill="#F2EBDD" opacity="${(0.2 + R() * 0.5).toFixed(2)}"/>`; }
  // stars
  const bright = [];
  for (let i = 0; i < 460; i++) {
    const x = R() * W, y = R() * 2250, d = Math.hypot(x - MX, y - MY);
    if (d < 520) continue;
    const r = 0.6 + R() ** 3 * 2.2, a = 0.25 + R() * 0.65;
    s += `<circle cx="${f1(x)}" cy="${f1(y)}" r="${f1(r)}" fill="#F2EBDD" opacity="${a.toFixed(2)}"/>`;
    if (r > 2.2 && bright.length < 14) bright.push([x, y]);
  }
  for (const [x, y] of bright) {                 // four-point sparkle
    s += `<path d="M${f1(x)},${f1(y - 14)} L${f1(x + 2)},${f1(y - 2)} L${f1(x + 14)},${f1(y)} L${f1(x + 2)},${f1(y + 2)} L${f1(x)},${f1(y + 14)} L${f1(x - 2)},${f1(y + 2)} L${f1(x - 14)},${f1(y)} L${f1(x - 2)},${f1(y - 2)} Z" fill="#F3E3B0" opacity=".85"/>`;
  }
  // shooting stars: a fading tail and a bright head, kept clear of the clock and the Lock Screen widgets
  [[1250, 120, 1040, 280, 'ss1'], [430, 120, 190, 280, 'ss2'], [1275, 1540, 1200, 1596, 'ss3']].forEach(([x1, y1, x2, y2, id]) => {
    s += `<defs><linearGradient id="${id}" gradientUnits="userSpaceOnUse" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}"><stop offset="0" stop-color="#FFF6D8" stop-opacity="0"/><stop offset="1" stop-color="#FFF6D8" stop-opacity=".95"/></linearGradient></defs>`;
    s += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="url(#${id})" stroke-width="3" stroke-linecap="round"/><circle cx="${x2}" cy="${y2}" r="4" fill="#FFF6D8"/><circle cx="${x2}" cy="${y2}" r="12" fill="#FFF6D8" opacity=".25" filter="url(#glow)"/>`;
  });
  // one quiet constellation, top right and top left
  const cons = [[[960, 420], [1040, 470], [1120, 455], [1180, 520]], [[120, 520], [190, 470], [260, 505]]];
  for (const c of cons) {
    s += `<polyline points="${c.map(p => p.join(',')).join(' ')}" fill="none" stroke="#E8C872" stroke-opacity=".28" stroke-width="1.5"/>`;
    for (const [x, y] of c) s += `<circle cx="${x}" cy="${y}" r="3" fill="#F3E3B0"/>`;
  }
  // lancet arch frame
  const A = arch(110, 1180, 1460, 0.8), B = arch(136, 1154, 1460, 0.8);
  s += `<path d="${A.d}" fill="none" stroke="#E8C872" stroke-opacity=".8" stroke-width="3.5"/>`;
  s += `<path d="${B.d}" fill="none" stroke="#E8C872" stroke-opacity=".55" stroke-width="1.5"/>`;
  // jamb jewels: beads, and every fourth a small waxing crescent
  for (let y = 1480, k = 0; y < 2120; y += 34, k++) for (const x of [123, 1167]) {
    if (k % 4 === 2) s += `<path d="${phasePath(x, y, 8, 0.18)}" fill="#F3E3B0"/>`;
    else s += `<circle cx="${x}" cy="${y}" r="2.6" fill="#E8C872" opacity=".7"/>`;
  }
  // pinnacles where the arch springs
  for (const x of [123, 1167]) {
    s += `<path d="M${x - 20},1468 L${x},1350 L${x + 20},1468 Z" fill="#0A1130" stroke="#E8C872" stroke-width="2" stroke-opacity=".85"/>`;
    s += `<line x1="${x}" y1="1350" x2="${x}" y2="1322" stroke="#E8C872" stroke-width="2"/><circle cx="${x}" cy="1316" r="5" fill="#F3E3B0"/>`;
    for (const t of [.3, .55, .8]) { const yy = 1350 + 118 * t, hw = 20 * t; s += `<line x1="${f1(x - hw)}" y1="${f1(yy)}" x2="${f1(x + hw)}" y2="${f1(yy)}" stroke="#E8C872" stroke-opacity=".5" stroke-width="1.2"/>`; }
  }
  const ay = A.ay;
  // no apex star: the Lock Screen widgets sit right there
  // rose window: rings, spokes, ticks, eight phases
  const ringA = quiet ? .35 : .7;
  s += `<g opacity="${ringA}">`;
  s += `<circle cx="${MX}" cy="${MY}" r="360" fill="none" stroke="#E8C872" stroke-width="2"/>`;
  s += `<circle cx="${MX}" cy="${MY}" r="470" fill="none" stroke="#E8C872" stroke-width="2"/>`;
  s += `<circle cx="${MX}" cy="${MY}" r="482" fill="none" stroke="#E8C872" stroke-width="1"/>`;
  for (let k = 0; k < 8; k++) {
    const a = (k * 45 + 22.5) * Math.PI / 180;
    s += `<line x1="${f1(MX + 360 * Math.cos(a))}" y1="${f1(MY + 360 * Math.sin(a))}" x2="${f1(MX + 470 * Math.cos(a))}" y2="${f1(MY + 470 * Math.sin(a))}" stroke="#E8C872" stroke-width="1.5" stroke-opacity=".6"/>`;
  }
  for (let k = 0; k < 72; k++) {
    const a = k * 5 * Math.PI / 180, l = k % 6 === 0 ? 22 : 10;
    s += `<line x1="${f1(MX + 482 * Math.cos(a))}" y1="${f1(MY + 482 * Math.sin(a))}" x2="${f1(MX + (482 + l) * Math.cos(a))}" y2="${f1(MY + (482 + l) * Math.sin(a))}" stroke="#E8C872" stroke-width="${k % 6 === 0 ? 2 : 1.2}"/>`;
  }
  for (let i = 0; i < 8; i++) {
    const th = (90 - i * 45) * Math.PI / 180, x = MX + 415 * Math.cos(th), y = MY + 415 * Math.sin(th);
    s += `<circle cx="${f1(x)}" cy="${f1(y)}" r="30" fill="#141C3E" stroke="#E8C872" stroke-width="1.5"/>`;
    const d = phasePath(+f1(x), +f1(y), 30, i / 8);
    if (d) s += `<path d="${d}" fill="#F3E3B0"/>`;
  }
  s += `</g>`;
  // the moon, its seas and its gold seams
  const moonOp = 1;
  s += `<g opacity="${moonOp}"><circle cx="${MX}" cy="${MY}" r="${MR}" fill="url(#moonfill)"/>`;
  s += `<g clip-path="url(#moonclip)" filter="url(#soft)" fill="#BFA66E" opacity=".30">`;
  for (const [dx, dy, rx, ry] of [[-95, -85, 95, 72], [40, -115, 72, 56], [95, 25, 84, 62], [-25, 60, 62, 46], [-160, 45, 52, 74], [25, 160, 74, 42], [150, -50, 40, 36]]) s += `<ellipse cx="${MX + dx}" cy="${MY + dy}" rx="${rx}" ry="${ry}"/>`;
  s += `</g><g clip-path="url(#moonclip)" fill="none" stroke="#A88C52" stroke-opacity=".22" stroke-width="2">`;
  for (const [dx, dy, r] of [[-200, -150, 18], [180, 140, 24], [-120, 200, 14], [210, -160, 12], [-230, 120, 20], [60, -230, 16]]) s += `<circle cx="${MX + dx}" cy="${MY + dy}" r="${r}"/>`;
  s += `</g>`;
  const seams = [
    [[-300, -130], [-210, -95], [-120, -40], [-60, -18], [-40, 12], [20, -8], [60, -22], [110, 25], [150, 60], [215, 82], [300, 118]],
    [[-40, 12], [-22, 70], [-30, 118], [5, 170], [28, 240], [20, 300]],
    [[60, -22], [80, -80], [92, -135], [70, -190], [78, -300]],
    [[150, 60], [178, 120], [205, 180], [240, 230]],
    [[-120, -40], [-150, 30], [-205, 70]],
  ];
  s += `<g clip-path="url(#moonclip)" fill="none" stroke-linejoin="round" stroke-linecap="round">`;
  for (const p of seams) { const pts = p.map(([x, y]) => `${MX + x},${MY + y}`).join(' '); s += `<polyline points="${pts}" stroke="url(#gold)" stroke-width="7"/><polyline points="${pts}" stroke="#FFF0B8" stroke-width="1.6" stroke-opacity=".9"/>`; }
  s += `</g></g>`;
  // the far castle: a paler second range behind, for depth and scale
  const far = [[20, 70, 1950, 180], [245, 60, 1870, 230], [360, 70, 1930, 170], [480, 55, 1970, 140], [600, 60, 1990, 130],
               [690, 60, 1990, 130], [810, 55, 1970, 140], [930, 70, 1930, 170], [1045, 60, 1870, 230], [1270, 70, 1950, 180]];
  let fc = `<path d="M0,2200 L1290,2200 L1290,2420 L0,2420 Z"/>`;
  for (const [cx, w, top, sp] of far) {
    fc += `<rect x="${cx - w / 2}" y="${top}" width="${w}" height="${2420 - top}"/>`;
    fc += `<path d="M${cx - w / 2 - 8},${top + 2} L${cx},${top - sp} L${cx + w / 2 + 8},${top + 2} Z"/>`;
  }
  s += `<g fill="url(#farfade)">${fc}</g>`;
  const R3 = rng(9090);
  for (const [cx, w, top] of far) for (let y = top + 36; y < 2150; y += 64) if (R3() < 0.45) s += `<rect x="${cx - 3}" y="${y}" width="6" height="11" rx="3" fill="#F5C86A" opacity="${quiet ? .3 : .5}"/>`;
  // the near castle: towers rise higher at the sides, and stay under the rose window in the middle
  const towers = [[60, 90, 2080, 170], [175, 100, 1960, 260], [300, 110, 2060, 0], [420, 90, 1990, 180], [530, 70, 2070, 170],
                  [760, 70, 2070, 170], [870, 90, 1990, 180], [990, 110, 2060, 0], [1115, 100, 1960, 260], [1230, 90, 2080, 170]];
  let c = '';
  c += `<path d="M570,${H} L570,2010 L720,2010 L720,${H} Z"/><path d="M560,2012 L645,1860 L730,2012 Z"/><rect x="643.5" y="1834" width="3" height="28"/>`; // great keep
  c += `<path d="M0,2160 L1290,2160 L1290,${H} L0,${H} Z"/>`;            // curtain wall
  for (let x = 0; x < W; x += 44) c += `<rect x="${x}" y="2136" width="26" height="26"/>`;
  c += `<path d="M590,2160 L590,2090 L700,2090 L700,2160 Z"/>`;          // gatehouse
  for (let x = 592; x < 700; x += 22) c += `<rect x="${x}" y="2072" width="13" height="20"/>`;
  for (const [cx, w, top, sp] of towers) {
    c += `<rect x="${cx - w / 2}" y="${top}" width="${w}" height="${H - top}"/>`;
    if (sp) c += `<path d="M${cx - w / 2 - 10},${top + 2} L${cx},${top - sp} L${cx + w / 2 + 10},${top + 2} Z"/><rect x="${cx - 1.5}" y="${top - sp - 26}" width="3" height="28"/>`;
    else for (let x = cx - w / 2; x < cx + w / 2 - 6; x += 22) c += `<rect x="${x}" y="${top - 20}" width="14" height="22"/>`;
  }
  c += `<path d="M0,2330 C120,2300 210,2350 330,2320 C460,2290 560,2345 690,2318 C820,2292 930,2348 1060,2322 C1150,2304 1230,2330 1290,2318 L1290,${H} L0,${H} Z"/>`;
  s += `<g stroke="#2E3B78" stroke-opacity=".75" stroke-width="5">${c}</g><g fill="#060914">${c}</g>`;
  // lit windows
  const R2 = rng(4242);
  let win = '';
  const gateWin = `<circle cx="645" cy="2140" r="26" fill="#F5C86A" opacity=".35" filter="url(#glow)"/><path d="M627,2160 L627,2122 A18,18 0 0 1 663,2122 L663,2160 Z" fill="#F5C86A" opacity=".85"/>`;
  for (const [cx, w, top] of towers) {
    for (let y = top + 40; y < 2290; y += 78) {
      const cols = w > 95 ? [-w / 4, w / 4] : [0];
      for (const ox of cols) if (R2() < 0.5) {
        const x = cx + ox;
        win += `<circle cx="${f1(x)}" cy="${y + 14}" r="13" fill="#F5C86A" opacity=".35" filter="url(#glow)"/><path d="M${f1(x - 6)},${y + 22} L${f1(x - 6)},${y + 6} A6,6 0 0 1 ${f1(x + 6)},${y + 6} L${f1(x + 6)},${y + 22} Z" fill="#F5C86A" opacity="${quiet ? .55 : .9}"/>`;
      }
    }
  }
  // a small lit rose window in the keep: the moon's wheel, echoed
  const kw = `<circle cx="645" cy="2042" r="30" fill="#F5C86A" opacity=".30" filter="url(#glow)"/><circle cx="645" cy="2042" r="19" fill="#F5C86A" opacity="${quiet ? .55 : .9}"/>` +
    Array.from({ length: 8 }, (_, k) => { const a = k * 45 * Math.PI / 180; return `<line x1="645" y1="2042" x2="${f1(645 + 19 * Math.cos(a))}" y2="${f1(2042 + 19 * Math.sin(a))}" stroke="#060914" stroke-width="2"/>`; }).join('') +
    `<circle cx="645" cy="2042" r="6" fill="#060914"/>`;
  s += win + gateWin + kw;
  s += `<rect x="0" y="2180" width="${W}" height="260" fill="url(#mist)"/>`;
  // still water under the words: the moon's light and the castle's windows mirrored
  s += `<rect x="0" y="2560" width="${W}" height="${H - 2560}" fill="url(#water)"/><line x1="0" y1="2560" x2="${W}" y2="2560" stroke="#2E3B78" stroke-opacity=".6" stroke-width="2"/>`;
  const R4 = rng(31);
  for (let y = 2574; y < H - 10; y += 11) {
    const t = (y - 2574) / (H - 2574), hw = 40 + R4() * 120 * (1 - t * .5), ox = (R4() - .5) * 30;
    s += `<rect x="${f1(MX - hw + ox)}" y="${y}" width="${f1(hw * 2)}" height="3" rx="1.5" fill="#F3E3B0" opacity="${((quiet ? .3 : .55) * (1 - t * .8)).toFixed(2)}"/>`;
  }
  for (const [cx] of towers) if (R4() < .7) s += `<rect x="${cx - 4}" y="2574" width="8" height="${f1(24 + R4() * 40)}" rx="4" fill="#F5C86A" opacity="${quiet ? .3 : .5}" filter="url(#glow)"/>`;
  if (quiet) s += `<rect width="${W}" height="${H}" fill="#03050C" opacity=".30"/>`;
  return s;
}
module.exports = { build, W, H };
