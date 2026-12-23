// node live/punkte.js <phone|desktop>: the name beside a dot appears after a tap, keeps its distance and goes away again
const { chromium } = require('playwright'),
  http = require('http'),
  fs = require('fs'),
  path = require('path'),
  root = (process.env.SEITE || __dirname + '/../../..') + '/',
  H = process.argv[2] === 'phone';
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
      await b.newContext({ viewport: H ? { width: 390, height: 844 } : { width: 900, height: 560 }, hasTouch: H, isMobile: H })
    ).newPage(),
    E = [];
  p.on('pageerror', e => E.push(e.message));
  await p.goto(`http://localhost:${srv.address().port}/pralinen/?fest`);
  await p.waitForSelector('body.da');
  await p.evaluate(() => probe.bereit(2.5));
  const N = () =>
    p.evaluate(() =>
      [...document.querySelectorAll('#punkte button')]
        .map(b => {
          const s = [...b.querySelectorAll('span')].find(s => s.offsetWidth),
            r = s.getBoundingClientRect(),
            d = b.getBoundingClientRect(),
            q = (parseFloat(getComputedStyle(b, '::before').width) * 1.7) / 2;
          return [+getComputedStyle(s).opacity, Math.round(d.left + d.width / 2 - q - r.right), Math.round(r.left)];
        })
        .map((x, i) => [i, ...x])
        .filter(x => x[1] > 0.05),
    );
  const o = {},
    s = '#punkte button:nth-child(6)';
  if (H) await p.tap(s);
  else await p.click(s);
  await p.waitForTimeout(700);
  o.nachTipp = await N();
  await p.screenshot({ path: `live/punkte_${process.argv[2]}.png` });
  await p.waitForTimeout(3000);
  o.spaeter = await N();
  if (!H) {
    await p.mouse.move(300, 300);
    await p.hover('#punkte button:nth-child(2)');
    await p.waitForTimeout(600);
    o.maus = await N();
    await p.mouse.move(300, 300);
    await p.waitForTimeout(600);
    o.weg = await N();
  }
  console.log(process.argv[2], JSON.stringify(o), E.join());
  await b.close();
  srv.close();
})();
