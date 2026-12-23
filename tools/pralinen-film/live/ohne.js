// node live/ohne.js <prefix>: the page when the 3D scene cannot start: no JavaScript, no WebGL, script or data missing
const { chromium } = require('playwright'),
  http = require('http'),
  fs = require('fs'),
  path = require('path'),
  root = (process.env.SEITE || __dirname + '/../../..') + '/';
const TYP = { '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2', '.html': 'text/html' };
(async () => {
  const srv = http
    .createServer((q, r) => {
      const u = q.url.split('?')[0].slice(1).replace(/\/$/, '/index.html');
      fs.readFile(root + u, (e, d) => {
        r.writeHead(e ? 404 : 200, { 'content-type': TYP[path.extname(u)] || 'application/octet-stream' });
        r.end(d);
      });
    })
    .listen(0);
  const b = await chromium.launch({ args: ['--disable-gpu', '--disable-3d-apis'] });
  await Promise.all(
    ['kein-js', 'kein-webgl', 'kein-skript', 'keine-daten'].map(async (fall, i) => {
      const size = i % 2 ? { width: 390, height: 844 } : { width: 1280, height: 720 };
      const p = await (await b.newContext({ viewport: size, javaScriptEnabled: fall !== 'kein-js' })).newPage();
      if (fall === 'kein-skript') await p.route('**/alle.min.js', r => r.abort());
      if (fall === 'keine-daten') await p.route('**/basis.bin', r => r.abort());
      await p.goto(`http://localhost:${srv.address().port}/pralinen/`);
      await p.waitForSelector('html.ohne', { timeout: 30000, state: 'attached' }).catch(() => console.log(fall, 'NO FALLBACK'));
      const sichtbar = await p.locator('#sorten h3:visible').count();
      console.log(fall, 'visible varieties', sichtbar, sichtbar === 7 ? 'ok' : 'WRONG');
      await p.screenshot({ path: `${process.argv[2]}_${fall}.png` });
    }),
  );
  await b.close();
  srv.close();
})();
