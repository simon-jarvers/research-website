// node live/ganz.js <prefix>: data used step by step on a phone, and pictures of the way from the bag to the photos
const { chromium } = require('playwright'),
  http = require('http'),
  fs = require('fs'),
  path = require('path'),
  zlib = require('zlib'),
  root = (process.env.SEITE || __dirname + '/../../..') + '/';
const TYP = {
  '.js': 'text/javascript',
  '.json': 'application/json',
  '.woff2': 'font/woff2',
  '.html': 'text/html',
  '.webp': 'image/webp',
  '.svg': 'image/svg+xml',
};
(async () => {
  let bytes = 0;
  const srv = http
    .createServer((q, r) => {
      const u = q.url.split('?')[0].slice(1).replace(/\/$/, '/index.html');
      fs.readFile(root + u, (e, d) => {
        const typ = TYP[path.extname(u)] || 'application/octet-stream',
          zip = !e && /html|script|json|svg/.test(typ); // as GitHub Pages does
        if (zip) d = zlib.gzipSync(d);
        r.writeHead(e ? 404 : 200, { 'content-type': typ, ...(zip ? { 'content-encoding': 'gzip' } : {}) });
        if (d) bytes += d.length;
        r.end(d);
      });
    })
    .listen(0);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }),
    url = `http://localhost:${srv.address().port}/pralinen/`;
  const mb = () => (bytes / 1e6).toFixed(1) + ' MB',
    warte = ms => new Promise(f => setTimeout(f, ms));
  const handy = { viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, hasTouch: true, isMobile: true };
  for (const [name, o] of [
    ['phone', handy],
    ['desktop', { viewport: { width: 1280, height: 720 } }],
  ].filter(x => !process.argv[3] || x[0] === process.argv[3])) {
    bytes = 0;
    const c = await b.newContext(o),
      p = await c.newPage(),
      err = [];
    p.on('pageerror', e => err.push(e.message));
    p.on('response', r => r.status() > 399 && err.push(r.status() + ' ' + r.url()));
    await p.goto(url);
    await p.waitForSelector('body.da', { timeout: 60000 });
    await warte(1500);
    const start = mb();
    await p.screenshot({ path: `${process.argv[2]}_${name}_0.png` });
    await p.locator('#leiste a').click();
    await warte(2500);
    const direkt = mb(),
      oben = await p.evaluate(() => Math.round(document.getElementById('alle-sorten').getBoundingClientRect().top));
    await p.screenshot({ path: `${process.argv[2]}_${name}_direkt.png` });
    const H = o.viewport.height,
      ende = await p.evaluate(() => document.getElementById('film').offsetHeight - 2 * document.getElementById('buehne').offsetHeight);
    let i = 1;
    for (const x of [0, 0.3, 0.55, 0.8]) {
      await p.evaluate(y => scrollTo(0, y), ende + x * H);
      await warte(2200);
      await p.screenshot({ path: `${process.argv[2]}_${name}_${i++}.png` });
    }
    await p.evaluate(() => scrollTo(0, 1e6));
    await warte(900);
    await p.screenshot({ path: `${process.argv[2]}_${name}_5.png` });
    for (let k = 0; k <= 10; k++) {
      await p.evaluate(y => scrollTo(0, y), (ende * k) / 10);
      await warte(500);
    }
    await warte(1500);
    const breit = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    console.log(name, { start, direkt, ganz: mb(), oben, breit, err });
    await c.close();
  }
  await b.close();
  srv.close();
})();
