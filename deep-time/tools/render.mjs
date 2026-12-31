// node tools/render.mjs --at 0.5,1.2 | --from 0 --to 10  [--s 0.5] [--fps 30] [--jobs 3] [--out out/frames]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const req = createRequire('/opt/node-tools/'); let pw; try { pw = createRequire(import.meta.url)('playwright'); } catch { pw = req('playwright'); }
const a = Object.fromEntries(process.argv.slice(2).join(' ').split('--').filter(Boolean).map(x => { const [k, ...v] = x.trim().split(/\s+/); return [k, v.join(' ')]; }));
const root = path.resolve(import.meta.dirname, '..'), out = path.resolve(root, a.out || 'out/frames'); fs.mkdirSync(out, { recursive: true });
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.jpg': 'image/jpeg', '.png': 'image/png', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { const p = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (!p.startsWith(root) || !fs.existsSync(p)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': mime[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); }).listen(0, '127.0.0.1'); await new Promise(r => srv.once('listening', r));
const fps = +(a.fps || 30), ts = a.at ? a.at.split(',').map(t => [t, +t]) : Array.from({ length: Math.round((+(a.to || 10) - +(a.from || 0)) * fps) }, (_, i) => { const n = Math.round(+(a.from || 0) * fps) + i; return [String(n).padStart(4, '0'), n / fps]; });
const todo = ts.filter(([n]) => a.at || !fs.existsSync(`${out}/${n}.jpg`)); let i = 0; const t0 = Date.now();
await Promise.all(Array.from({ length: Math.min(+(a.jobs || 1), todo.length) }, async () => {
  const b = await pw.chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); const p = await b.newPage(); p.on('console', m => m.type() === 'error' && console.log('page:', m.text().slice(0, 1500))); p.on('pageerror', e => console.log('error:', e.message)); p.setDefaultTimeout(180000);
  await p.goto(`http://127.0.0.1:${srv.address().port}/index.html?render=1&s=${a.s || 1}${a.q ? '&' + a.q : ''}`); await p.waitForFunction('window.ready');
  while (i < todo.length) { const [n, t] = todo[i++], s = Date.now(); const d = await p.evaluate(t => window.grab(t), t); fs.writeFileSync(`${out}/${n}.jpg`, Buffer.from(d.split(',')[1], 'base64')); if (a.at) console.log(n, Date.now() - s, 'ms'); }
  await b.close(); }));
console.log(`${todo.length} frames in ${((Date.now() - t0) / 1000).toFixed(1)} s`); srv.close();
