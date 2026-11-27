// Renders on-brand social images (PNG) from a JSON spec, using real app screenshots.
// Usage: node render_images.mjs spec.json
// Requires Playwright (resolved from PLAYWRIGHT_PATH or the TraderSync frontend's node_modules).
import { readFileSync, mkdirSync, writeFileSync, rmSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

// Playwright: PLAYWRIGHT_PATH if set, else the one installed in this repo (npm install), else the TraderSync frontend's.
async function loadPlaywright() {
  if (process.env.PLAYWRIGHT_PATH) return import(pathToFileURL(process.env.PLAYWRIGHT_PATH).href);
  try { return await import('playwright'); } catch {}
  for (const p of [resolve(process.cwd(), 'node_modules/playwright/index.mjs'), 'D:/claude/tradersync-frontend-v5/node_modules/playwright/index.mjs']) {
    try { return await import(pathToFileURL(p).href); } catch {}
  }
  throw new Error('Playwright not found. Run: npm install && npx playwright install chromium');
}
const { chromium } = await loadPlaywright();

const spec = JSON.parse(readFileSync(process.argv[2], 'utf-8'));
const base = dirname(resolve(process.argv[2]));
const fileUrl = (p) => pathToFileURL(resolve(base, p)).href;
const logo = fileUrl(spec.logo);

const SIZES = { x: [1600, 900], ig: [1080, 1350], fb: [1080, 1350], fbwide: [1200, 630] };

/** Absolute-positioned purple outlines over an image, coordinates in the image's own pixels. */
const outlines = (img, boxes = []) => boxes.map((b) => {
  const [x, y, w, h] = b.box;
  return `<div class="hl ${b.thin ? 'thin' : ''}" style="left:${(x / img.w) * 100}%;top:${(y / img.h) * 100}%;width:${(w / img.w) * 100}%;height:${(h / img.h) * 100}%"></div>`;
}).join('');

const shot = (s) => s.image ? `
  <div class="shot" style="width:${s.image.width}px">
    <img src="${fileUrl(s.image.src)}">
    ${s.image.dim ? `<div class="dim"></div>` : ''}
    ${outlines(s.image, s.image.highlights)}
  </div>` : '';

const page = (s) => {
  const [W, H] = SIZES[s.size];
  const wide = s.size === 'x' || s.size === 'fbwide';
  const titleSize = s.titleSize || (wide ? 60 : (s.image ? 64 : 84));
  return `<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{width:${W}px;height:${H}px;overflow:hidden;font-family:Manrope,Arial,sans-serif;color:#fff;
 background:radial-gradient(ellipse 70% 60% at ${wide ? '78% 50%' : '85% 8%'}, rgba(101,99,240,.38), transparent 70%),
 radial-gradient(ellipse 60% 50% at ${wide ? '95% 95%' : '0% 100%'}, rgba(40,90,255,.22), transparent 70%), #0C0C1F;}
.wrap{position:absolute;inset:0;padding:${wide ? '80px 88px' : '96px 88px'};display:flex;${wide ? 'flex-direction:row;align-items:center;gap:64px' : 'flex-direction:column;gap:56px'}${!s.image && !wide ? ';justify-content:center;padding-bottom:180px' : ''}}
.text{${wide ? 'flex:0 0 620px' : ''};display:flex;flex-direction:column;gap:28px}
.label{font-size:${wide ? 22 : 26}px;font-weight:800;letter-spacing:.18em;color:#6563F0;text-transform:uppercase}
.title{font-size:${titleSize}px;line-height:1.08;font-weight:800;letter-spacing:-.02em}
.body{font-size:${wide ? 28 : 36}px;line-height:1.35;color:#C9C9D6;font-weight:600;max-width:${wide ? 560 : 880}px}
.media{${wide ? 'flex:1' : 'flex:1'};display:flex;align-items:center;justify-content:center;min-height:0}
.shot{position:relative;border-radius:22px;overflow:hidden;border:1px solid rgba(255,255,255,.10);
 box-shadow:0 30px 80px rgba(0,0,0,.55),0 0 0 8px rgba(101,99,240,.10)}
.shot img{display:block;width:100%}
.dim{position:absolute;inset:0;background:rgba(0,0,0,.28)}
.hl{position:absolute;border:4px solid #6563F0;border-radius:12px;box-shadow:0 0 0 9999px transparent,0 0 28px rgba(101,99,240,.75);background:rgba(101,99,240,.12)}
.hl.thin{border-width:2px;box-shadow:0 0 14px rgba(101,99,240,.5);background:transparent}
.cta{display:inline-block;margin-top:24px;background:#6563F0;color:#fff;font-weight:800;font-size:44px;padding:30px 52px;border-radius:999px;align-self:flex-start}
.url{font-size:34px;color:#C9C9D6;font-weight:700}
.foot{position:absolute;left:${wide ? 88 : 88}px;right:${wide ? 88 : 88}px;bottom:${wide ? 44 : 56}px;display:flex;justify-content:space-between;align-items:center}
.note{font-size:${wide ? 18 : 22}px;color:#8C8CA3;font-weight:600}
.logo{height:${wide ? 26 : 32}px;opacity:.95}
.count{font-size:22px;color:#8C8CA3;font-weight:700;letter-spacing:.1em}
</style></head><body><div class="wrap">
 <div class="text">
  ${s.label ? `<div class="label">${s.label}</div>` : ''}
  ${s.title ? `<div class="title">${s.title}</div>` : ''}
  ${s.body ? `<div class="body">${s.body}</div>` : ''}
  ${s.cta ? `<div class="cta">${s.cta}</div>${s.url ? `<div class="url">${s.url}</div>` : ''}` : ''}
 </div>
 ${s.image ? `<div class="media">${shot(s)}</div>` : ''}
</div>
<div class="foot"><div class="note">${s.note || (s.counter || '')}</div><img class="logo" src="${logo}"></div>
</body></html>`;
};

const browser = await chromium.launch();
for (const s of spec.slides) {
  const [W, H] = SIZES[s.size];
  const p = await browser.newPage({ viewport: { width: W, height: H } });
  // Local images only load from a file:// page, so write the HTML next to the spec first.
  const tmp = resolve(base, `.render-${s.file.replace(/[\/]/g, "_")}.html`);
  writeFileSync(tmp, page(s), 'utf-8');
  await p.goto(pathToFileURL(tmp).href, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  const broken = await p.evaluate(() => [...document.images].filter((i) => !i.naturalWidth).map((i) => i.src));
  if (broken.length) console.log('WARNING missing images:', broken.join(', '));
  const out = resolve(base, spec.outDir, s.file);
  mkdirSync(dirname(out), { recursive: true });
  await p.screenshot({ path: out });
  // Instagram's API only accepts JPEG: export a .jpg twin of every .png.
  if (/\.png$/i.test(out)) await p.screenshot({ path: out.replace(/\.png$/i, '.jpg'), type: 'jpeg', quality: 92 });
  rmSync(tmp);
  await p.close();
  console.log('saved', s.file);
}
await browser.close();
