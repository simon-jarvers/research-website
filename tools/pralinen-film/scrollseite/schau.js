// node fs.js <w>x<h>[m] <t,...> <prefix>: screenshots of the final page
const { chromium } = require('playwright'),
  http = require('http'),
  fs = require('fs'),
  path = require('path'),
  root = __dirname + '/final/',
  [gr, pos, pre] = process.argv.slice(2),
  [w, h] = gr.replace('m', '').split('x').map(Number),
  m = gr.endsWith('m');
(async () => {
  const srv = http
    .createServer((q, r) =>
      fs.readFile(root + (q.url.slice(1) || 'index.html'), (e, d) => {
        r.writeHead(e ? 404 : 200, {
          'content-type':
            { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2', '.webp': 'image/webp' }[
              path.extname(q.url)
            ] || (q.url == '/' ? 'text/html' : 'application/octet-stream'),
        });
        r.end(d);
      }),
    )
    .listen(0);
  const b = await chromium.launch(),
    c = await b.newContext({ viewport: { width: w, height: h }, isMobile: m, hasTouch: m, deviceScaleFactor: 1 }),
    p = await c.newPage(),
    err = [];
  p.on('pageerror', e => err.push(e.message));
  p.on('console', x => x.type() == 'error' && err.push(x.text()));
  let f4 = 0;
  p.on('response', r => {
    if (r.status() > 399) f4++;
  });
  await p.goto('http://localhost:' + srv.address().port);
  await p.waitForFunction(() => film.stand().packs && film.stand().geladen == film.stand().packs, null, { timeout: 30000 });
  if (!process.env.LEISTE) await p.addStyleTag({ content: '#leiste{display:none!important}' });
  const P = pos.includes(':')
    ? (([a, z, s]) => {
        const o = [];
        for (let x = a; x <= z + 1e-6; x += s) o.push(x);
        return o;
      })(pos.split(':').map(Number))
    : pos.split(',').map(Number);
  let mx = 0,
    un = 0;
  for (const x of P) {
    await p.evaluate(x => film.geh(x), x);
    await p
      .waitForFunction(
        x => {
          const s = film.stand(),
            k = Math.min(426, Math.max(0, s.t * 40));
          return Math.abs(s.t - x) < 0.02 && s.gemalt && +s.gemalt.split('+')[0] == Math.floor(k);
        },
        x,
        { timeout: 4000 },
      )
      .catch(() => un++);
    await p.waitForTimeout(40);
    mx = Math.max(mx, await p.evaluate(() => film.stand().offen));
    await p.screenshot({ path: `${__dirname}/${pre}_${x.toFixed(3).padStart(6, '0')}.png` });
  }
  console.log(
    gr,
    '404:',
    f4,
    'errors:',
    err.slice(0, 3),
    'not exact:',
    un,
    'decoded max:',
    mx,
    'overflow:',
    await p.evaluate(() => document.documentElement.scrollWidth - innerWidth),
  );
  await b.close();
  srv.close();
})();
