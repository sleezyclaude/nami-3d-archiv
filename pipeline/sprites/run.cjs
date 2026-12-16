// node run.cjs <spec.json> <outDir> <worker> <nWorkers> [first] [last]  -> outDir/nami_0001.png ... + meta_wN.jsonl
const { chromium } = require(process.env.HOME + '/tools/node_modules/playwright'); const fs = require('fs'); const path = require('path');
const [specF, dir, w, n, a, b] = process.argv.slice(2);
(async () => {
  const br = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell' });
  const pg = await br.newPage(); pg.on('pageerror', e => console.error('ERR', e.message)); pg.on('console', m => console.log('LOG', m.text()));
  await pg.setContent('<html><body></body></html>');
  await pg.addScriptTag({ content: 'window.SPEC = ' + fs.readFileSync(specF, 'utf8') + ';' });
  await pg.addScriptTag({ path: path.join(__dirname, 'sprites.js') });
  const total = await pg.evaluate(() => window.SPR.FRAMES); fs.mkdirSync(dir, { recursive: true });
  const f0 = a ? +a : 0, f1 = b ? +b : total - 1; const metaF = path.join(dir, `meta_w${w}.jsonl`); fs.writeFileSync(metaF, '');
  for (let f = f0; f <= f1; f++) {
    if ((f - f0) % +n !== +w) continue;
    const r = await pg.evaluate((f) => window.SPR.drawSprite(f), f);
    fs.writeFileSync(path.join(dir, `nami_${String(f + 1).padStart(4, '0')}.png`), Buffer.from(r.url.split(',')[1], 'base64'));
    for (const L in (r.layers || {})) { const d2 = path.join(dir, 'L_' + L); fs.mkdirSync(d2, { recursive: true }); fs.writeFileSync(path.join(d2, `nami_${String(f + 1).padStart(4, '0')}.png`), Buffer.from(r.layers[L].split(',')[1], 'base64')); }
    fs.appendFileSync(metaF, JSON.stringify(r.meta) + '\n');
  }
  const fails = await pg.evaluate(() => (window.CONT_FAILS || []).length); console.log('done w' + w, 'CONT_FAILS', fails); await br.close();
})();
