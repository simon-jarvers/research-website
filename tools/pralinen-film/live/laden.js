// node live/laden.js <prefix>: the loading bar on a slow phone connection: wait, choose the photos, start again, errors of others
const { chromium } = require('playwright'),
  http = require('http'),
  fs = require('fs'),
  path = require('path'),
  root = (process.env.SEITE || __dirname + '/../../..') + '/';
const TYP = { '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2', '.html': 'text/html', '.webp': 'image/webp' };
(async () => {
  const srv = http
    .createServer((q, r) => {
      const u = q.url.split('?')[0].slice(1).replace(/\/$/, '/index.html');
      fs.readFile(root + u, async (e, d) => {
        r.writeHead(e ? 404 : 200, { 'content-type': TYP[path.extname(u)] || 'application/octet-stream' });
        if (/basis.bin/.test(u))
          for (let i = 0; i < d.length && !r.destroyed; i += 7e4, await new Promise(f => setTimeout(f, 100)))
            r.write(d.subarray(i, i + 7e4));
        else r.write(d || '');
        r.end();
      });
    })
    .listen(0);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }),
    c = await b.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }),
    url = `http://localhost:${srv.address().port}/pralinen/`,
    warte = ms => new Promise(f => setTimeout(f, ms)),
    stand = p =>
      p.evaluate(() => [
        +document.getElementById('balken').getAttribute('aria-valuenow'),
        document.documentElement.className,
        document.body.classList.contains('da'),
      ]);
  const geduldig = async () => {
    const p = await c.newPage(),
      weg = [];
    await p.goto(url);
    await p.evaluate(() =>
      setTimeout(() => {
        throw Error('from a browser extension');
      }),
    );
    await p.evaluate(() => void Promise.reject(Error('also from an extension')));
    for (let i = 0; i < 60; i++) {
      const s = await stand(p);
      weg.push(s[0]);
      if (i === 5) await p.screenshot({ path: process.argv[2] + '_balken.png' });
      if (s[2]) break;
      await warte(500);
    }
    await warte(500);
    console.log('waiting', weg.join(' '), await stand(p), weg.every((x, i) => !i || x >= weg[i - 1]) ? 'ok' : 'BACKWARDS');
    await p.screenshot({ path: process.argv[2] + '_da.png' });
  };
  const eilig = async () => {
    const p = await c.newPage();
    await p.goto(url);
    await warte(2000);
    await p.locator('#warte button').tap();
    await warte(6000);
    const s = await stand(p);
    console.log('photos chosen', s, s[1].includes('ohne') && !s[2] ? 'ok' : 'WRONG');
    await p.screenshot({ path: process.argv[2] + '_fotos.png' });
    await p.locator('#nochmal button').tap();
    await p.waitForSelector('body.da', { timeout: 40000 });
    console.log('started again', await stand(p));
  };
  await Promise.all([geduldig(), eilig()]);
  await b.close();
  srv.close();
})();
