// node spur.js <quer|hoch> <out.json>: records where the words stand and where the colour spreads from, 40 times per scroll unit, for a stage of 1600x900 or 450x900
const { chromium } = require('playwright'),
  http = require('http'),
  fs = require('fs'),
  path = require('path'),
  root = (process.env.BLOCK || __dirname + '/block') + '/',
  [art, out] = process.argv.slice(2);
(async () => {
  const srv = http
    .createServer((q, r) =>
      fs.readFile(root + (q.url.slice(1) || 'index.html'), (e, d) => {
        r.writeHead(e ? 404 : 200, {
          'content-type': { '.js': 'text/javascript', '.woff2': 'font/woff2' }[path.extname(q.url)] || 'text/html',
        });
        r.end(
          q.url.endsWith('regie.js')
            ? String(d)
                .replace('ren.render(szene, kam);', '')
                .replace(/\bch\.arc\(cx, cy,/, 'self.mitte=[cx/hinten.width,cy/hinten.height];ch.arc(cx, cy,')
            : d,
        );
      }),
    )
    .listen(0);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }),
    p = await b.newPage({ viewport: art == 'hoch' ? { width: 450, height: 900 } : { width: 1600, height: 900 } });
  p.on('pageerror', e => console.log(e.message));
  await p.goto('http://localhost:' + srv.address().port + '/');
  await p.waitForSelector('body.da', { timeout: 30000 });
  const d = await p.evaluate(() => {
    const W = [...document.querySelectorAll('.wort')],
      o = { persp: 0, breite: W.map(e => parseFloat(e.style.width)), worte: W.map(() => ({ ab: -1, m: [], o: [] })), mitte: {} },
      K = Math.floor(block.ENDE * 40 + 1e-6);
    for (let k = 0; k <= K; k++) {
      self.mitte = null;
      block.ausgabe(k / 40);
      if (self.mitte) o.mitte[k] = self.mitte.map(x => +x.toFixed(3));
      o.persp = +parseFloat(document.getElementById('worte').style.perspective).toFixed(2);
      W.forEach((e, i) => {
        const w = o.worte[i],
          a = +e.style.opacity;
        if (a <= 0.01) return;
        if (w.ab < 0) w.ab = k;
        const m = new DOMMatrix(e.style.transform.replace(/translate\(0(px)?, ?-50%\)/, ''));
        w.m.push([...m.toFloat64Array()].map(x => +x.toPrecision(6)));
        w.o.push(+a.toFixed(3));
      });
    }
    return o;
  });
  fs.writeFileSync(out, JSON.stringify(d));
  console.log(
    art,
    d.persp,
    d.breite.join(),
    d.worte.map(w => w.ab + '+' + w.o.length).join(' '),
    Object.keys(d.mitte).length,
    fs.statSync(out).size >> 10,
    'KB',
  );
  await b.close();
  srv.close();
})();
