// node live/tempo.js <folder>: time per picture at phone size (software drawing, only good for comparing two versions)
const { chromium } = require('playwright'),
  http = require('http'),
  fs = require('fs'),
  path = require('path'),
  root = __dirname + '/' + process.argv[2] + '/';
(async () => {
  let bytes = 0;
  const srv = http
    .createServer((q, r) => {
      const u = q.url.split('?')[0].slice(1) || 'index.html';
      fs.readFile(root + u, (e, d) => {
        bytes += d?.length || 0;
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
  await p.goto(`http://localhost:${srv.address().port}/?fest`);
  await p.waitForSelector('body.da', { timeout: 60000 });
  const start = bytes,
    o = {};
  for (const t of [0.3, 2.5, 5.5])
    o[t] = await p.evaluate(async t => {
      await probe.bereit(t);
      const g = probe.ren.getContext(),
        px = new Uint8Array(4),
        Z = [];
      for (let i = 0; i < 6; i++) {
        const a = performance.now();
        probe.geh(t + i * 0.002);
        g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, px);
        Z.push(performance.now() - a);
      }
      Z.sort((a, b) => a - b);
      return Math.round(Z[2]);
    }, t);
  o.canvas = await p.evaluate(() => {
    const c = document.getElementById('bild');
    return c.width + 'x' + c.height;
  });
  await p.waitForTimeout(500);
  console.log(process.argv[2], JSON.stringify(o), 'before start', (start / 1e6).toFixed(1), 'MB, total', (bytes / 1e6).toFixed(1));
  await b.close();
  srv.close();
})();
