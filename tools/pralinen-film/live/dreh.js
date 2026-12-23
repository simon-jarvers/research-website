// node live/dreh.js <t:mx:my:zx:zy,…> <prefix>: desktop pictures with the pointer (mx, my) and dragging (zx, zy) applied
const { chromium } = require('playwright'),
  http = require('http'),
  fs = require('fs'),
  path = require('path'),
  root = (process.env.SEITE || __dirname + '/../../..') + '/';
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
    p = await b.newPage({ viewport: { width: 960, height: 540 } });
  p.on('pageerror', e => console.log(e.message));
  await p.goto(`http://localhost:${srv.address().port}/pralinen/?fest`);
  await p.waitForSelector('body.da');
  let i = 0;
  for (const s of process.argv[2].split(',')) {
    const [t, a, c, d, e] = s.split(':').map(Number);
    await p.evaluate(
      ([t, a, c, d, e]) => {
        probe.geh(t);
        probe.blick(a || 0, c || 0);
        probe.zug(d || 0, e || 0);
      },
      [t, a, c, d, e],
    );
    await p.screenshot({ path: `${process.argv[3]}_${i++}.png` });
  }
  await b.close();
  srv.close();
})();
