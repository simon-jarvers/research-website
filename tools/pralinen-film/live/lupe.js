// node live/lupe.js <klein|gross> <t:x:y:w:h[:zugx],…> <prefix>: close-ups at phone size, drawn at 3 pixels per point
const { chromium } = require('playwright'),
  http = require('http'),
  fs = require('fs'),
  path = require('path'),
  root = (process.env.SEITE || __dirname + '/../../..') + '/',
  [, , art, L, pre] = process.argv;
(async () => {
  const srv = http
    .createServer((q, r) => {
      const u = q.url.split('?')[0].slice(1).replace(/\/$/, '/index.html');
      fs.readFile(root + u, (e, d) => {
        r.writeHead(e ? 404 : 200, {
          'content-type':
            { '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2', '.html': 'text/html' }[path.extname(u)] ||
            'application/octet-stream',
        });
        r.end(d);
      });
    })
    .listen(0);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }),
    p = await (
      await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, hasTouch: true, isMobile: true })
    ).newPage();
  p.on('pageerror', e => console.log(e.message));
  await p.goto(`http://localhost:${srv.address().port}/pralinen/?fest&scharf&${art}`);
  await p.waitForSelector('body.da', { timeout: 60000 });
  let i = 0;
  for (const s of L.split(',')) {
    const [t, x, y, w, h, z] = s.split(':').map(Number);
    await p.evaluate(t => probe.bereit(t), t);
    await p.evaluate(z => probe.zug(z, 0), z || 0);
    await p.screenshot({ path: `${pre}_${i++}.png`, clip: { x, y, width: w, height: h } });
  }
  await b.close();
  srv.close();
})();
