// node render_samurai.js PASTA_SAIDA [inicio] [fim] [passo]
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const out = process.argv[2], a = +(process.argv[3] || 0), b = +(process.argv[4] || 468), st = +(process.argv[5] || 1);
  fs.mkdirSync(out, { recursive: true });
  const br = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'] });
  const p = await br.newPage({ viewport: { width: 400, height: 400 } });
  p.on('pageerror', e => console.log('ERRO', e.message)); p.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') console.log(m.text()); });
  await p.goto('file://' + path.join(__dirname, 'samurai.html')); await p.waitForFunction('window.pronto', null, { timeout: 120000 });
  const t0 = Date.now();
  for (let f = a; f <= b; f += st) {
    const u = await p.evaluate(f => window.frame(f), f);
    fs.writeFileSync(path.join(out, String(f).padStart(5, '0') + '.jpg'), Buffer.from(u.split(',')[1], 'base64'));
    if (f % 30 === 0) console.log('frame', f, ((Date.now() - t0) / 1000).toFixed(0) + 's');
  }
  await br.close();
})();
