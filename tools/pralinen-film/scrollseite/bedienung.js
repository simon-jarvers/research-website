// controls and smoothness of the final page
const { chromium } = require('playwright'),
  http = require('http'),
  fs = require('fs'),
  path = require('path'),
  root = __dirname + '/final/';
(async () => {
  const srv = http
    .createServer((q, r) =>
      fs.readFile(root + (q.url.slice(1) || 'index.html'), (e, d) => {
        r.writeHead(e ? 404 : 200, {
          'content-type':
            { '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2', '.webp': 'image/webp' }[path.extname(q.url)] ||
            (q.url == '/' ? 'text/html' : 'application/octet-stream'),
        });
        r.end(d);
      }),
    )
    .listen(0);
  const b = await chromium.launch(),
    p = await b.newPage({ viewport: { width: 1280, height: 720 } }),
    err = [];
  p.on('pageerror', e => err.push(e.message));
  p.on('console', x => x.type() == 'error' && err.push(x.text()));
  await p.goto('http://localhost:' + srv.address().port);
  await p.waitForFunction(() => film.stand().packs && film.stand().geladen == film.stand().packs, null, { timeout: 30000 });
  const S = () => p.evaluate(() => film.stand());
  await p.click('#spiel');
  const a = (await S()).t;
  await p.waitForTimeout(3000);
  const c = (await S()).t;
  await p.click('#spiel');
  const d = (await S()).t;
  await p.waitForTimeout(500);
  const e = (await S()).t;
  await p.mouse.move(600, 300);
  await p.mouse.wheel(0, 3000);
  await p.waitForTimeout(1200);
  const f = await S();
  const ganz = /\+0\.0/.test(f.gemalt) && Math.abs(f.t * 40 - Math.round(f.t * 40)) < 1e-6;
  await p.click('#sprache');
  const en = await p.evaluate(() => [...document.querySelectorAll('.wort [lang=en] h2')].filter(x => x.offsetParent).length);
  await p.waitForTimeout(4200);
  const op = await p.evaluate(() => getComputedStyle(leiste).opacity);
  await p.evaluate(() => scrollTo(0, 1e9));
  await p.waitForTimeout(1500);
  const z = await S();
  await p.setViewportSize({ width: 900, height: 620 });
  await p.waitForTimeout(600);
  const g = await S();
  console.log(JSON.stringify({ play: [a, c, d, e], wheel: f, ganz, en, op, end: z.t, resize: g.t, idle: !g.laeuft, err }));
  await b.close();
  srv.close();
})();
