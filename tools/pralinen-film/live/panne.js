// node live/panne.js <kontext|netz|schwach|leiste|finger>: things that go wrong on real phones, one per run
const { chromium } = require('playwright'),
  http = require('http'),
  fs = require('fs'),
  path = require('path'),
  root = (process.env.SEITE || __dirname + '/../../..') + '/',
  teil = process.argv[2];
(async () => {
  let aus = teil === 'netz' ? 6 : 0;
  const wege = [],
    srv = http
      .createServer((q, r) => {
        const u = q.url.split('?')[0].slice(1).replace(/\/$/, '/index.html');
        wege.push(u);
        if (/lebkuchen/.test(u) && aus-- > 0) {
          r.writeHead(503);
          return r.end();
        }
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
    p = await b.newPage({ viewport: { width: 360, height: 640 }, hasTouch: true, isMobile: true }),
    E = [];
  p.on('pageerror', e => E.push(e.message));
  p.on('console', m => /error|warn/.test(m.type()) && !/GPU stall|parallel_shader/.test(m.text()) && E.push(m.text().slice(0, 200)));
  await p.goto(`http://localhost:${srv.address().port}/pralinen/?fest`);
  await p.waitForSelector('body.da', { timeout: 60000 });
  const o = { teil },
    roll = x => p.evaluate(x => scrollTo(0, ((document.getElementById('film').offsetHeight - innerHeight) * x) / 10.65), x),
    St = () =>
      p.evaluate(() => {
        const s = probe.stand();
        return [+s.t.toFixed(2), s.KL, s.geladen];
      }),
    Bg = () => p.evaluate(() => probe.farbe()),
    w = ms => p.waitForTimeout(ms),
    bis = async f => {
      for (let i = 0; i < 60; i++) {
        if (await p.evaluate(f)) return i * 0.5;
        await w(500);
      }
      return 'NEVER';
    };
  if (teil === 'kontext') {
    await roll(2.5);
    o.vorher = await bis(() => probe.stand().geladen[0] === '1');
    await p.evaluate(() => {
      const g = probe.ren.getContext();
      self.x = g.getExtension('WEBGL_lose_context');
      x.loseContext();
    });
    await w(1500);
    o.weg = await St();
    await p.evaluate(() => x.restoreContext());
    await w(800);
    o.wiederNach = await bis(() => probe.stand().geladen[0] === '1' && document.getElementById('bild').style.opacity === '');
    await p.evaluate(() => probe.bereit(2.5));
    await p.screenshot({ path: 'live/panne_kontext.png' });
    await p.evaluate(() => probe.bereit(5.5));
    await p.screenshot({ path: 'live/panne_kontext2.png' });
  }
  if (teil === 'netz') {
    await roll(2.5);
    o.offenNach = await bis(() => probe.stand().geladen[0] === '1');
    o.versuche = wege.filter(x => /lebk/.test(x)).length;
    o.st = await St();
  }
  if (teil === 'schwach') {
    await p.evaluate(() => probe.scharf());
    await roll(2.5);
    await w(2500);
    o.start = await p.evaluate(() => probe.guete());
    await bis(() => {
      probe.schwach(33);
      return probe.guete()[1] > 0;
    });
    o.gewuenscht = await p.evaluate(() => probe.guete());
    o.farbeVor = await Bg();
    await roll(3.5);
    await w(3000);
    o.nachWechsel = await p.evaluate(() => probe.guete());
    o.farbe = await Bg();
    await bis(() => {
      probe.schwach(33);
      return probe.guete()[2];
    });
    await roll(4.5);
    await w(3000);
    o.zurueck = await p.evaluate(() => probe.guete());
    o.farbe2 = await Bg();
  }
  if (teil === 'leiste') {
    await roll(3.5);
    await w(2500);
    o.vor = await Bg();
    await p.evaluate(() => dispatchEvent(new Event('resize')));
    await w(100);
    o.gleich = await Bg();
    await p.setViewportSize({ width: 360, height: 580 });
    await w(1200);
    o.kleiner = await Bg();
    await p.screenshot({ path: 'live/panne_leiste.png' });
  }
  if (teil === 'finger') {
    await roll(2.5);
    await w(2500);
    const c = await p.context().newCDPSession(p),
      T = (type, x, y) => c.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x, y }] });
    await T('touchStart', 80, 300);
    for (let i = 1; i < 9; i++) await T('touchMove', 80 + i * 25, 300);
    o.gedreht = await p.evaluate(() => probe.wo());
    await T('touchEnd');
    await w(300);
    o.nachher = await p.evaluate(() => probe.wo());
  }
  console.log(JSON.stringify(o), E.join(' | '));
  await b.close();
  srv.close();
})();
