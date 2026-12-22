// node pose.js <frames per unit> <out.json>: the approved blocking, sampled for the renderer (16:9)
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path'),root=__dirname+'/block/';
(async()=>{const srv=http.createServer((q,r)=>fs.readFile(root+(q.url.slice(1)||'index.html'),(e,d)=>{r.writeHead(e?404:200,{'content-type':{'.js':'text/javascript','.woff2':'font/woff2'}[path.extname(q.url)]||'text/html'});r.end(d)})).listen(0);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}),p=await b.newPage({viewport:{width:320,height:180}});p.on('pageerror',e=>console.log(e.message));
await p.goto('http://localhost:'+srv.address().port+'/');await p.waitForSelector('body.da',{timeout:30000});
const d=await p.evaluate(n=>{const f=[];for(let k=0;k<=Math.floor(block.ENDE*n+1e-6);k++)f.push(block.ausgabe(k/n));return{n,ruhe:block.ruhe(),f}},+process.argv[2]);fs.writeFileSync(process.argv[3],JSON.stringify(d));console.log(d.f.length,'frames',JSON.stringify(d.f[40].kam),d.f[40].n);await b.close();srv.close()})();
