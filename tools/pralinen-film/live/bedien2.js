// node live/bedien2.js <w>x<h>[m] <a|b|c>: scrolling, dragging and buttons as a visitor would use them
const { chromium } = require('playwright'),
  http = require('http'),
  fs = require('fs'),
  path = require('path'),
  root = (process.env.SEITE || __dirname + '/../../..') + '/';
const gr = process.argv[2],
  teil = process.argv[3],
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
  await p.goto(`http://localhost:${srv.address().port}/pralinen/?fest`);
  await p.waitForSelector('body.da', { timeout: 60000 });
  const o = { teil },
    W = () => p.evaluate(() => probe.wo().map(x => +x.toFixed(2))),
    St = () =>
      p.evaluate(() => {
        const s = probe.stand();
        return [+s.t.toFixed(2), s.geladen, s.textures, s.geometries];
      });
  const roll = x => p.evaluate(x => scrollTo(0, ((document.getElementById('film').offsetHeight - innerHeight) * x) / 10.65), x),
    zug = async (a, b, dx, dy) => {
      await p.mouse.move(a, b);
      await p.mouse.down();
      for (let i = 1; i <= 6; i++) await p.mouse.move(a + (dx * i) / 6, b + (dy * i) / 6);
      await p.mouse.up();
      await p.waitForTimeout(900);
    };
  if (teil === 'a') {
    o.weg = [];
    for (const x of [1.2, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5, 8.5, 10.65, 5.5, 0]) {
      await roll(x);
      await p.waitForTimeout(3300);
      o.weg.push(await St());
    }
  }
  if (teil === 'b') {
    await zug(w * 0.6, h * 0.6, w * 0.16, -h * 0.08);
    o.tuete = await W();
    await p.screenshot({ path: 'live/i1.png' });
    await roll(1.3);
    await p.waitForTimeout(4000);
    o.zurueck = await W();
    await zug(w * 0.4, h * 0.5, w * 0.12, 0);
    await p.screenshot({ path: 'live/i2.png' });
    await p.evaluate(() => probe.bereit(3.5));
    await p.evaluate(() => probe.zug(1.2, 0.2));
    await p.screenshot({ path: 'live/i3.png' });
    await p.evaluate(() => probe.bereit(7.5));
    await p.evaluate(() => probe.zug(2.6, 0.1));
    await p.screenshot({ path: 'live/i4.png' });
  }
  if (teil === 'c') {
    await p.waitForTimeout(500);
    await p.evaluate(() => document.body.classList.remove('still'));
    await p.click('#sprache');
    o.sprache =
      (await p.textContent('#sprache')) +
      ' ' +
      (await p.evaluate(() => [...document.querySelectorAll('h1')].find(e => e.offsetWidth)?.innerText));
    await p.click('#spiel');
    await p.waitForTimeout(2500);
    o.laeuft = await p.textContent('#spiel');
    await p.mouse.wheel?.(0, 10).catch(() => {});
    await p.evaluate(() => dispatchEvent(new WheelEvent('wheel')));
    await p.waitForTimeout(500);
    o.stopp = await p.textContent('#spiel');
    o.t = await St();
    o.breit = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    await p.evaluate(() => probe.bereit(0.02));
    await p.screenshot({ path: `live/k${w}.png` });
    await p.evaluate(() => probe.bereit(5.5));
    await p.screenshot({ path: `live/l${w}.png` });
  }
  if (teil === 'd') {
    const D = () =>
      p.evaluate(() => [
        getComputedStyle(document.getElementById('punkte')).visibility,
        [...document.querySelectorAll('#punkte button')].findIndex(b => b.hasAttribute('aria-current')),
      ]);
    o.anfang = await D();
    await roll(2.5);
    await p.waitForTimeout(3500);
    o.erste = await D();
    await p.click('#punkte button:nth-child(4)');
    await p.waitForTimeout(5000);
    o.vierte = [...(await D()), ...(await St())];
    await p.click('#punkte button:nth-child(7)');
    await p.waitForTimeout(5000);
    o.siebte = [...(await D()), ...(await St())];
    await roll(10.65);
    await p.waitForTimeout(3000);
    o.ende = await D();
  }
  console.log(JSON.stringify(o), [...E].filter(x => !/GPU stall|parallel_shader/.test(x)).join('\n'));
  await b.close();
  srv.close();
})();
