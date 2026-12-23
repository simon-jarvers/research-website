// node live/probe2.js <w>x<h>[m] <t,t,…> <prefix> [film] [1]: screenshots of the live page
const { chromium } = require('playwright'),
  http = require('http'),
  fs = require('fs'),
  path = require('path'),
  root = (process.env.SEITE || __dirname + '/../../..') + '/';
const [, , gr, ts, pre, ...opt] = process.argv,
  [w, h] = gr.replace('m', '').split('x').map(Number);
(async () => {
  const srv = http
    .createServer((q, r) => {
      const u = q.url.split('?')[0].slice(1).replace(/\/$/, '/index.html');
      fs.readFile(root + u, (e, d) => {
        r.writeHead(e ? 404 : 200, {
          'content-type':
            {
              '.js': 'text/javascript',
              '.webp': 'image/webp',
              '.avif': 'image/avif',
              '.json': 'application/json',
              '.woff2': 'font/woff2',
              '.html': 'text/html',
            }[path.extname(u)] || 'application/octet-stream',
        });
        r.end(d);
      });
    })
    .listen(0);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }),
    p = await b.newPage({ viewport: { width: w, height: h }, hasTouch: gr.endsWith('m'), isMobile: gr.endsWith('m') });
  const E = new Set();
  p.on('pageerror', e => E.add(e.message));
  p.on('console', m => ['error', 'warning'].includes(m.type()) && E.add(m.text().slice(0, 900)));
  p.on('response', r => r.status() > 399 && E.add(r.url()));
  await p.goto(`http://localhost:${srv.address().port}/pralinen/?fest${process.env.L ? '&l=' + process.env.L : ''}`);
  await p
    .waitForFunction(
      () => (window.probe && document.body.classList.contains('da')) || document.getElementById('warte').textContent.includes('could'),
      null,
      { timeout: 60000 },
    )
    .catch(e => E.add('timeout'));
  for (const t of ts.split(',')) {
    await p.evaluate(x => window.probe?.bereit(x), +t);
    await p.screenshot({ path: `${pre}_${(+t).toFixed(3)}.png` });
  }
  console.log(gr, JSON.stringify(await p.evaluate(() => window.probe?.stand())), [...E].join('\n'));
  await b.close();
  srv.close();
})();
