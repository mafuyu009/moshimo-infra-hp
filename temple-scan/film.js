import * as THREE from 'three';
import { W, H, C, lines, solid, partMeshes, terrain, finisher } from './gfx.js';
import { buildPagoda, hall, BASE, EAVE_Y, PODIUM, TOP, ROOF_TOP, HALF } from './pagoda.js';

THREE.ColorManagement.enabled = false;
const J = (u) => fetch(u).then((r) => r.json()), [T, city, globe, tmeta, basin] = await Promise.all(['timeline.json', 'data/city.json', 'data/globe.json', 'data/terrain.json', 'data/basin.json'].map(J));
const cv = document.createElement('canvas'); cv.width = W; cv.height = H; document.body.append(cv);
const R3 = new THREE.WebGLRenderer({ canvas: cv, preserveDrawingBuffer: true, antialias: false, alpha: false }); R3.setSize(W, H, false); R3.outputColorSpace = THREE.LinearSRGBColorSpace; R3.autoClear = false;
const fin = finisher(R3), US = 1.5, ui = document.createElement('canvas'); ui.width = W * US; ui.height = H * US; const g = ui.getContext('2d'); const uiTex = new THREE.CanvasTexture(ui); uiTex.minFilter = uiTex.magFilter = THREE.LinearFilter; uiTex.generateMipmaps = false; uiTex.premultiplyAlpha = true;

// ---------------------------------------------------------------- helpers
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, k) => a + (b - a) * k, rad = Math.PI / 180;
const lin = (a, b, t) => cl((t - a) / (b - a)), ss = (a, b, t) => { const x = lin(a, b, t); return x * x * (3 - 2 * x); }, out = (a, b, t) => 1 - (1 - lin(a, b, t)) ** 3, io = (a, b, t) => { const x = lin(a, b, t); return x < .5 ? 4 * x ** 3 : 1 - (2 - 2 * x) ** 3 / 2; };
const spring = (t, f = 2.2, z = .55) => { if (t <= 0) return 0; const w = 2 * Math.PI * f, d = w * Math.sqrt(1 - z * z); return 1 - Math.exp(-z * w * t) * (Math.cos(d * t) + z * w / d * Math.sin(d * t)); };
const kf = (t, ...k) => { for (let i = 0; i + 1 < k.length; i++) if (t < k[i + 1][0] || i + 2 === k.length) { const e = ss(k[i][0], k[i + 1][0], t), a = k[i][1], b = k[i + 1][1]; return Array.isArray(a) ? a.map((v, n) => mix(v, b[n], e)) : mix(a, b, e); } };
const rnd = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

// ---------------------------------------------------------------- world, in kilometres, Tō-ji at the origin
const ER = 6371, LAT = city.lat, LON = city.lon, sf = Math.sin(LAT * rad), cf = Math.cos(LAT * rad);
const enu = (lon, lat, h = 0) => { const f = lat * rad, l = (lon - LON) * rad, r = ER + h, X = r * Math.cos(f) * Math.cos(l), Z = r * Math.sin(f); return [r * Math.cos(f) * Math.sin(l), X * cf + Z * sf - ER, X * sf - Z * cf]; };
const cam = new THREE.PerspectiveCamera(36, W / H, 1, 1e5), far = new THREE.Scene(), near1 = new THREE.Scene(), near2 = new THREE.Scene(), planet = new THREE.Group(); far.add(planet); planet.position.y = -ER;
const ball = new THREE.Mesh(new THREE.SphereGeometry(ER * .9985, 96, 64), new THREE.ShaderMaterial({ uniforms: { uA: { value: 1 }, sf: { value: sf }, cf: { value: cf } },
  vertexShader: 'varying vec3 l,w,n;void main(){l=normalize(position);vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;n=normalize(mat3(modelMatrix)*position);gl_Position=projectionMatrix*viewMatrix*q;}',
  fragmentShader: `uniform float uA,sf,cf;varying vec3 l,w,n;float gr(float x){float f=x/15.,d=fwidth(f);return 1.-smoothstep(0.,1.3,abs(fract(f-.5)-.5)/max(d,1e-5));}
  void main(){float z=l.y*sf-l.z*cf,x=l.y*cf+l.z*sf;float la=degrees(asin(clamp(z,-1.,1.))),lo=degrees(atan(l.x,x));vec3 v=normalize(cameraPosition-w);float f=1.-max(dot(normalize(n),v),0.);
  vec3 c=vec3(.006,.020,.026)+vec3(.05,.30,.29)*pow(f,2.6)+vec3(.35,1.,.92)*pow(f,9.)*.55;c+=vec3(.17,.80,.72)*.085*max(gr(la),abs(la)<84.?gr(lo):0.)*(1.-f*.6);gl_FragColor=vec4(c*uA,1.);}` })); planet.add(ball);
const off = (p) => [p[0], p[1] + ER, p[2]], dotP = []; for (let i = 0; i < globe.dots.length; i += 2) dotP.push(...off(enu(globe.dots[i], globe.dots[i + 1], 6)));
const dg = new THREE.BufferGeometry(); dg.setAttribute('position', new THREE.Float32BufferAttribute(dotP, 3));
const dots = new THREE.Points(dg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uA: { value: 1 }, s: { value: 66 }, sw: { value: 0 } },
  vertexShader: `uniform float s,sw;varying float f;void main(){vec4 w=modelMatrix*vec4(position,1.);vec3 n=normalize(mat3(modelMatrix)*position);f=max(dot(n,normalize(cameraPosition-w.xyz)),0.);gl_Position=projectionMatrix*viewMatrix*w;gl_PointSize=min(s*4100./gl_Position.w,26.);}`,
  fragmentShader: 'uniform float uA;varying float f;void main(){float d=length(gl_PointCoord-.5);float a=smoothstep(.5,.36,d)*uA*(.10+.62*f*f);gl_FragColor=vec4(vec3(.17,.78,.72)*a,a);}' })); dots.frustumCulled = false; planet.add(dots);
const strip = (a, h, o) => { const r = []; for (const c of a) for (let i = 0; i + 3 < c.length; i += 2) r.push(...o(enu(c[i], c[i + 1], h)), ...o(enu(c[i + 2], c[i + 3], h)), 1); return r; };
const coast = lines(strip(globe.coast, 8, off), { w: 1.5, col: [.45, 1, .92], a: .5, bias: 0 }); planet.add(coast);
const jcoast = lines(strip(globe.japan, 0, (p) => p), { w: 2, col: C.pale, a: 0, bias: 0, depth: false }); jcoast.renderOrder = 3;
const tj = await terrain('data/japan.png', tmeta.japan, enu, 150, { ex: 1, cell: 1410, cint: 500, sea: true, rad: 1150 }), tk = await terrain('data/kinki.png', tmeta.kinki, enu, 260, { ex: 1, cell: 85, cint: 100, sea: false, rad: 46 });
tj.renderOrder = 2; near1.add(tj, jcoast); near2.add(tk);
const km = (a) => { const r = []; for (const c of a) for (let i = 0; i + 3 < c.length; i += 2) r.push(c[i] / 1000, .06, c[i + 1] / 1000, c[i + 2] / 1000, .06, c[i + 3] / 1000, 1); return r; }, bm = lines(km(basin.m), { w: 1.7, a: 0, col: [.55, 1, .93], depth: false }), br = lines(km(basin.r), { w: 1.9, a: 0, col: C.gold, depth: false }); near2.add(bm, br); bm.renderOrder = br.renderOrder = 4;

// ---------------------------------------------------------------- city and temple, in metres, pagoda at the origin
const town = new THREE.Scene(), blds = new THREE.Group(), temple = new THREE.Group(); town.add(blds, temple);
{ const p = [], k = [], l = [];
  for (const b of city.b) { const h = b[0], n = (b.length - 1) / 2, v = []; for (let i = 0; i < n; i++) v.push([b[1 + 2 * i], b[2 + 2 * i]]);
    for (let i = 0; i < n; i++) { const [x, z] = v[i], [X, Z] = v[(i + 1) % n]; p.push(x, 0, z, X, 0, Z, X, h, Z, x, 0, z, X, h, Z, x, h, z); for (let j = 0; j < 6; j++) k.push(9, 0); l.push(x, h, z, X, h, Z, 1); if (Math.hypot(x, z) < 420) l.push(x, 0, z, x, h, z, .6); }
    for (const t of THREE.ShapeUtils.triangulateShape(v.map((q) => new THREE.Vector2(...q)), [])) for (const i of t) { p.push(v[i][0], h, v[i][1]); k.push(9, 0); } }
  blds.s = solid(p, k); blds.l = lines(l, { w: 1.2, a: .5 }); blds.add(blds.s, blds.l); }
const flat = (a, y, w = 1) => { const r = []; for (const c of a) for (let i = 0; i + 3 < c.length; i += 2) r.push(c[i], y, c[i + 1], c[i + 2], y, c[i + 3], w); return r; };
const roads = lines([0, 1, 2, 3].flatMap((k) => flat(city.roads.filter((r) => r[0] === k).map((r) => r.slice(1)), .3, [.8, 1.3, 2, 3.2][k])), { w: 1.3, a: .42, col: [.5, .95, .9] }), rail = lines(flat(city.rail, .5), { w: 1.6, a: .5, col: C.gold });
const fence = lines(flat([city.precinct], 1, 1), { w: 5, col: C.red, a: 0, depth: false }), pond = lines(flat(city.pond, .2), { w: 1.4, a: .6, col: [.4, .8, 1] }); town.add(roads, rail, fence, pond);
const fp = city.precinct.reduce((a, _, i) => (i % 2 ? a : [...a, new THREE.Vector2(city.precinct[i], city.precinct[i + 1])]), []).slice(0, -1), plate = new THREE.Mesh(new THREE.ShapeGeometry(new THREE.Shape(fp)), new THREE.MeshBasicMaterial({ color: new THREE.Color(...C.red), transparent: true, opacity: 0, depthWrite: false, depthTest: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending }));
plate.geometry.rotateX(Math.PI / 2); town.add(plate);
const HGT = { 金堂: [17.5, true], 講堂: [14.5], 食堂: [13], 南大門: [12.5], 灌頂院: [11], 御影堂: [9], 東大門: [9], 慶賀門: [8.5], 北大門: [8.5], 蓮華門: [8] }, halls = {}, plain = [];
for (const h of city.temple) { const [ht, two] = HGT[h.n] || [7], m = partMeshes(hall(h.box, ht, h.n in HGT && ht > 10 ? 3 : 1.6, two), { a: 1, w: 1.9 }), c = [0, 1, 2, 3].reduce((a, i) => [a[0] + h.box[2 * i] / 4, a[1] + h.box[2 * i + 1] / 4], [0, 0]); m.c = c; m.h = ht; temple.add(m); if (['南大門', '金堂', '講堂', '食堂'].includes(h.n)) halls[h.n] = m; else plain.push(m); }
const AX = Object.values(halls).reduce((a, m) => a + m.c[0] / 4, 0), axis = lines([AX, .6, -175, AX, .6, 40, 1], { w: 5, col: C.red, a: 0, depth: false }); town.add(axis);
const tower = new THREE.Group(), B = buildPagoda(), st = B.storeys.map((p) => partMeshes(p, { w: 1.5, a: .85 })), so = partMeshes(B.sorin, { w: 1.5, a: .95 }), pi = partMeshes(B.pillar, { w: 2, col: C.red, a: 1, depth: false }), po = partMeshes(B.podium, { w: 1.5, a: .8 }); tower.add(...st, so, pi, po); town.add(tower);
pi.s.material.depthTest = false; pi.s.renderOrder = 5; pi.l.renderOrder = 6;
const all = [...st, so, po], grid = (() => { const l = []; for (let i = -40; i <= 40; i++) l.push(-200, 0, i * 5, 200, 0, i * 5, i % 4 ? .5 : 1, i * 5, 0, -200, i * 5, 0, 200, i % 4 ? .5 : 1); return lines(l, { w: 1.3, a: .16 }); })(); town.add(grid);
const ground = new THREE.Mesh(new THREE.CircleGeometry(420, 64).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ transparent: true, uniforms: { uR: { value: 0 }, uA: { value: 1 }, uS: { value: new THREE.Color(0) } }, vertexShader: 'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform float uR,uA;uniform vec3 uS;varying vec3 p;void main(){float r=length(p.xz);vec3 c=vec3(.012,.030,.036)*(1.-uR)+uR*(vec3(.30,.17,.075)*exp(-r*r/620.)+vec3(.010,.016,.028));c+=uS*exp(-r*r/2600.)*1.6;c=mix(c,uS,smoothstep(40.,190.,r)*(1.-uR));gl_FragColor=vec4(c,smoothstep(420.,150.,r)*mix(1.,uA,step(9.7,max(abs(p.x),abs(p.z)))));}' })); ground.position.y = -.05; ground.renderOrder = -1; town.add(ground);
const embers = (() => { const n = 1700, p = [], s = []; for (let i = 0; i < n; i++) { p.push((rnd(i) - .5) * 17, rnd(i + 9e3) * 50, (rnd(i + 5e3) - .5) * 17); s.push(rnd(i + 2e3), rnd(i + 7e3)); } const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); q.setAttribute('s', new THREE.Float32BufferAttribute(s, 2));
  const m = new THREE.Points(q, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: { value: 0 }, uA: { value: 0 } }, vertexShader: 'attribute vec2 s;uniform float t;varying float a;void main(){float k=fract(s.x+t*(.5+.6*s.y));vec3 p=position;p.y+=k*22.;p.x+=sin(k*7.+s.x*40.)*2.5+k*6.;p.z+=cos(k*6.+s.y*40.)*2.5;a=(1.-k)*smoothstep(0.,.1,k);gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);gl_PointSize=(3.+13.*s.y*s.y)*190./gl_Position.w;}', fragmentShader: 'uniform float uA;varying float a;void main(){float d=length(gl_PointCoord-.5);float k=smoothstep(.5,.1,d)*a*uA;gl_FragColor=vec4(vec3(1.,.40,.10)*k*2.6,k);}' })); m.frustumCulled = false; town.add(m); return m; })();

// ---------------------------------------------------------------- interface
const css = (c, a = 1) => `rgba(${c.map((v) => Math.round(cl(v) * 255)).join(',')},${a})`, INK = css([.93, 1, .98]), TEAL = css([.36, .88, .80]), DIM = css([.36, .88, .80], .55), RED = css([1, .34, .15]), GOLD = css([1, .78, .42]);
const F = { d: (s, w = 700) => `${w} ${s}px "Chakra Petch"`, m: (s) => `500 ${s}px "IBM Plex Mono"`, k: (s) => `800 ${s}px "Shippori Mincho"` };
const GL = 'ABCDEFGHKLMNPRSTUVXYZ0123456789/<>[]=+';
const dec = (s, p, seed = 1) => { if (p >= 1) return s; let r = ''; const n = s.length; for (let i = 0; i < n; i++) { const q = p * (n + 5) - i; r += q <= 0 ? '' : q >= 5 || s[i] === ' ' ? s[i] : GL[Math.floor(rnd(i * 7 + seed * 31 + Math.floor(q * 2) * 13) * GL.length)]; } return r; };
const txt = (s, x, y, f, c = INK, o = {}) => { g.font = f; g.letterSpacing = (o.ls ?? 0) + 'px'; g.textAlign = o.al || 'left'; g.textBaseline = 'alphabetic'; g.globalAlpha = o.a ?? 1; if (o.plate) { const w = g.measureText(s).width, h = o.plate; g.fillStyle = o.pc || css(C.ink, .82); const x0 = g.textAlign === 'right' ? x - w : g.textAlign === 'center' ? x - w / 2 : x; g.fillRect(x0 - 16, y - h * .92, w + 32, h * 1.22); } g.fillStyle = c; g.fillText(s, x, y); g.globalAlpha = 1; };
const ln = (p, c = TEAL, w = 2, a = 1, k = 1) => { if (k <= 0) return; let L = 0; const d = []; for (let i = 1; i < p.length; i++) { d.push(Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1])); L += d[i - 1]; } let r = L * cl(k); g.globalAlpha = a; g.strokeStyle = c; g.lineWidth = w; g.beginPath(); g.moveTo(...p[0]); for (let i = 1; i < p.length && r > 0; i++) { const q = Math.min(1, r / (d[i - 1] || 1)); g.lineTo(mix(p[i - 1][0], p[i][0], q), mix(p[i - 1][1], p[i][1], q)); r -= d[i - 1]; } g.stroke(); g.globalAlpha = 1; };
const ring = (x, y, r, c, w = 2, a = 1, a0 = 0, a1 = Math.PI * 2) => { g.globalAlpha = a; g.strokeStyle = c; g.lineWidth = w; g.beginPath(); g.arc(x, y, Math.max(0, r), a0, a1); g.stroke(); g.globalAlpha = 1; };
const vis = (t, a, b, i = .3, o = .16) => lin(a, a + i, t) * (1 - lin(b - o, b, t));
const say = (t, a, b, rows, y = 1420, o = {}) => { if (t < a || t > b) return; const f = 1 - lin(b - .14, b, t); let Y = y; rows.forEach(([s, size, col, font], i) => { txt(dec(s, lin(a + i * .10, a + i * .10 + .34, t), i + a), o.x ?? 100, Y, (font || F.d)(size), col || INK, { a: f, ls: size > 60 ? -1 : 1.5 }); Y += (rows[i + 1]?.[1] || size) * 1.06 + (size > 60 && rows[i + 1]?.[1] < 60 ? 20 : 0); }); };
const proj = (v) => { const q = new THREE.Vector3(...v).project(cam); return [(q.x * .5 + .5) * W, (.5 - q.y * .5) * H, q.z < 1]; };
const CH = [['LOCATE', 0], ['PLAN', T.plan], ['HEIGHT', T.scan], ['FLOORS', T.floors], ['PILLAR', T.pillar], ['QUAKE', T.quake], ['FIRE', T.fire]];
const chapters = (t) => { if (t >= T.end) return; const n = CH.findLastIndex((c) => t >= c[1]), w = 112; for (let i = 0; i < 7; i++) { const x = 100 + i * (w + 13), e = i < 6 ? CH[i + 1][1] : T.end, p = i < n ? 1 : i > n ? 0 : (t - CH[i][1]) / (e - CH[i][1]); g.fillStyle = css([.36, .88, .80], .22); g.fillRect(x, 250, w, 5); g.fillStyle = i === n ? RED : TEAL; g.fillRect(x, 250, w * p, 5); } txt(dec(`0${n + 1} ${CH[n][0]}`, lin(CH[n][1], CH[n][1] + .3, t), n + 40), 100, 306, F.d(34), INK, { ls: 3 }); txt('東寺', 980, 308, F.k(38), INK, { al: 'right' }); };

// ---------------------------------------------------------------- the film
let S = {};
const setU = (u, k, v) => { if (u[k]) u[k].value = v; };
function rig(o) {                                     // camera from azimuth, pitch, distance; up follows the pitch so a straight-down view is stable
  const { az, el, d, at, fov = 36, scale = 1 } = o, a = az * rad, e = el * rad, s = (v) => v * scale; cam.fov = fov; cam.position.set(s(at[0] + d * Math.sin(a) * Math.cos(e)), s(at[1] + d * Math.sin(e)), s(at[2] + d * Math.cos(a) * Math.cos(e)));
  cam.up.set(-Math.sin(a) * Math.sin(e), Math.cos(e), -Math.cos(a) * Math.sin(e)); cam.lookAt(s(at[0]), s(at[1]), s(at[2])); if (o.roll) cam.rotateZ(o.roll); cam.near = Math.max(.02 * d, o.near || 0) * scale; cam.far = (o.far || d * 40 + 3000) * scale; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); }
function draw(scene, clearDepth = true) { R3.setRenderTarget(fin.target); if (clearDepth) R3.clearDepth(); R3.render(scene, cam); }

function towerState(o) {                              // every property, every frame
  const real = o.real || 0, scan = o.scan ?? 1e9, burn = o.burn || 0;
  st.forEach((m, i) => { const y = BASE[i] + (o.lift?.[i] || 0); m.position.set(o.sx?.[i] || 0, y, o.sz?.[i] || 0); m.rotation.set(0, 0, o.tilt?.[i] || 0); });
  so.position.set(o.sx?.[5] || 0, ROOF_TOP + (o.lift?.[5] || 0), 0); so.rotation.z = o.tilt?.[5] || 0; pi.position.set(o.px || 0, PODIUM, 0); pi.rotation.z = o.pt || 0; po.position.set(0, 0, 0);
  [...st, so, po].forEach((m, i) => { const base = i < 5 ? BASE[i] : i === 5 ? ROOF_TOP : 0; m.each((u) => { u.uScan.value = scan; u.uBase.value = base; u.uBurn.value = i === 6 ? 0 : burn; u.uCol.value.set(...(o.col || C.teal)); u.uHot.value.set(...(o.hot || C.red)); u.uFar.value.set(1e9, 2e9); }); m.l.u.uGhost.value = o.ghost ?? 0; m.l.u.uA.value = (o.la ?? .85) * (1 - real * .96); m.s.u.uReal.value = real; m.s.u.uLit.value = o.lit ?? 1; m.s.visible = !(o.xray && i !== 6); m.visible = true; m.l.material.depthTest = !o.xray; });
  if (o.xray) { so.l.u.uCol.value.set(...(o.spire || C.gold)); so.l.u.uA.value = .95; }
  pi.visible = !!o.pillar; pi.each((u) => { u.uScan.value = o.pscan ?? 1e9; u.uBase.value = PODIUM; }); pi.s.u.uA.value = 1; pi.l.u.uA.value = o.pillar || 0;
}
function townState(o) {
  blds.visible = !!o.city; blds.s.u.uGrow.value = blds.l.u.uGrow.value = o.grow ?? 1e9; blds.l.u.uA.value = .5 * (o.city || 0); for (const u of [blds.s.u, blds.l.u]) u.uFar.value.set(o.f0 ?? 700, o.f1 ?? 1400);
  roads.visible = rail.visible = pond.visible = !!o.city; roads.u.uA.value = .8 * (o.city || 0); rail.u.uA.value = .55 * (o.city || 0); pond.u.uA.value = .6 * (o.city || 0); for (const m of [roads, rail]) m.u.uFar.value.set(o.f0 ?? 700, o.f1 ?? 1400);
  fence.visible = plate.visible = (o.fence || 0) > 0; fence.u.uA.value = o.fence || 0; plate.material.opacity = (o.plate || 0); temple.visible = !!o.halls; grid.visible = !!o.grid; grid.u.uA.value = .2 * (o.grid || 0); grid.u.uFar.value.set(60, 210);
  axis.visible = (o.axis || 0) > 0; axis.scale.z = 1; axis.u.uA.value = o.axis || 0; ground.visible = !!o.ground; ground.material.uniforms.uR.value = o.gr || 0; tower.visible = !!o.tower; embers.visible = (o.ember || 0) > 0; embers.material.uniforms.uA.value = o.ember || 0; embers.material.uniforms.t.value = o.t;
}

// 0 to 10 s: one unbroken move from the globe to the temple grounds
function descent(t) {
  const spin = (1 - out(-.35, T.lock, t)) * -205, dive = io(T.lock - .25, T.land + .15, t), late = ss(T.land - 1.2, T.plan, t), k = Math.exp(mix(Math.log(21500), Math.log(1.15), dive)), push = mix(1, .47, io(T.land, T.plan + .4, t));
  const p2 = io(T.plan + .2, T.plan + 1.0, t), p3 = io(T.scan - 1.05, T.scan, t), p1 = io(T.land - .3, T.land + 1.3, t);
  const o = { az: mix(0, -24, late) + 10 * ss(T.land, T.scan, t) - 6 * p3, el: mix(90, 40, late) - 6 * p2 - 12 * p3, d: k * push * mix(1, .84, p2) * mix(1, .44, p3), at: [0, 0, 0], fov: 36 };
  o.at = [mix(-.070 * p1, -.078, p2) * (1 - p3), mix(.03, .004, late) + .014 * p3, mix(-.050 * p1, -.062, p2) * (1 - p3)]; const alt = o.d;
  R3.setRenderTarget(fin.target); R3.setClearColor(new THREE.Color(...C.ink), 1); R3.clear();
  const f = (a, b) => 1 - lin(Math.log(a), Math.log(b), Math.log(alt));       // 1 below a km, 0 above b km
  rig({ ...o, far: alt * 2 + 16000 }); planet.setRotationFromAxisAngle(new THREE.Vector3(0, sf, -cf), spin * rad); ball.material.uniforms.uA.value = mix(1, .35, f(300, 4000)); dots.material.uniforms.uA.value = 1 - f(1500, 6000); dots.visible = alt > 1400; coast.u.uA.value = .55 * (1 - f(1500, 5000)); coast.visible = alt > 1400;
  if (alt > 4) draw(far);
  tj.u.uA.value = f(3800, 10500) * (1 - f(24, 60)); jcoast.u.uA.value = .8 * f(4000, 11000) * (1 - f(20, 70)); if (tj.u.uA.value > 0) draw(near1);
  tk.u.uA.value = f(110, 330) * mix(1, .5, f(1.2, 5)); if (tk.u.uA.value > 0) { bm.u.uA.value = .55 * f(45, 110) * mix(1, .25, f(1.4, 4)); br.u.uA.value = .6 * f(45, 110) * mix(1, .3, f(1.4, 4)); rig({ ...o, far: 140 }); draw(near2); }
  const cityA = f(4, 11); S.alt = alt; S.spin = spin;
  if (cityA > 0) {
    rig({ ...o, scale: 1000, near: .002, far: 9 }); const rise = (a) => spring(t - a, 1.6, .6);
    townState({ t, city: cityA * mix(1, .6, p3), grow: mix(-50, 1700, ss(T.land - .9, T.land + .7, t)), fence: ss(T.land, T.land + .25, t) * (1 - .75 * ss(T.plan, T.plan + .5, t)) * (1 - p3), plate: .16 * ss(T.land, T.land + .3, t) * (1 - ss(T.plan - .1, T.plan + .4, t)), halls: t > T.plan - .1, axis: ss(T.plan + .1, T.plan + .7, t) * (1 - p3), tower: t > T.plan + 1.1, f0: alt * 1000 + 260, f1: alt * 1000 + 1350 });
    axis.scale.z = 1; const seq = ['南大門', '金堂', '講堂', '食堂']; seq.forEach((n, i) => { const a = T.plan + .15 + i * .3125; halls[n].scale.y = Math.max(.001, rise(a)); halls[n].l.u.uCol.value.set(...(t < a + .5 ? C.pale : C.teal)); }); plain.forEach((m, i) => { m.scale.y = Math.max(.001, rise(T.plan + .5 + rnd(i) * .7)); m.l.u.uA.value = .45; });
    towerState({ scan: mix(0, 58, ss(T.plan + 1.25, T.plan + 2.1, t)), col: C.pale, la: 1 }); tower.scale.setScalar(1); draw(town);
  } }

function towerShot(o) { R3.setRenderTarget(fin.target); R3.setClearColor(new THREE.Color(...(o.sky || C.ink)), 1); R3.clear(); rig({ near: .3, far: 900, ...o.cam }); townState({ grid: 1 - (o.real || 0), ground: 1, tower: 1, halls: 0, gr: o.real || 0, ...o.town, t: o.t }); towerState(o);
  ground.material.uniforms.uS.value.setRGB(...(o.sky || C.ink));
  if (o.mirror) { tower.scale.y = -1; ground.visible = grid.visible = false; draw(town); tower.scale.y = 1; ground.visible = true; ground.material.uniforms.uA.value = 1 - .34 * o.mirror; } else ground.material.uniforms.uA.value = 1; draw(town); }
const scanY = (t) => mix(2.2, 57.5, io(T.scan - .3, T.top, t));

function scene(t) {
  let mon = { zoom: 1.06, ap: 0, rx: 0, ry: 0 };
  const tall = 182, ty = 21; if (t < T.scan) { descent(t); mon = { zoom: kf(t, [0, 1.16], [T.lock, 1.05], [T.land, 1.05], [T.scan, 1.09]), ry: kf(t, [0, -.13], [T.lock, -.05], [T.land, .10], [T.scan, -.06]), rx: kf(t, [0, .10], [T.lock, .02], [T.scan, -.05]), rz: kf(t, [0, -.035], [T.lock, 0], [T.scan, .012]), ap: kf(t, [0, 30], [T.lock, 24], [T.scan, 30]), cy: 975, fy: kf(t, [0, 1380], [T.lock, 1100], [T.land + .3, 960], [T.scan, 1200]) }; }
  else if (t < T.floors) { const s = t - T.scan, y = scanY(t), pull = io(T.scan + 1.1, T.top + .1, t);
    towerShot({ t, scan: y, ghost: .20, la: .8, cam: { az: mix(38, 24, ss(0, 3.75, s)) - 5 * pull, el: mix(-9, 4, pull), d: mix(36, tall, pull), at: [mix(1, .8, pull), mix(Math.max(5, y * .85 - 1), ty, pull), 0], fov: 34 } });
    mon = { zoom: mix(1.10, 1.05, pull), ry: mix(.13, -.06, pull), rx: -.03, ap: mix(26, 18, pull), cy: 970, fx: 540, fy: 1000 }; }
  else if (t < T.pillar) { const s = t - T.floors, lift = [0, 1, 2, 3, 4, 5].map((i) => { const a = T.floors + .08 + (5 - i) * .13, b = T.restack + i * .09; return i * 7.2 * (spring(t - a, 1.5, .62) - lin(b, b + .12, t) ** 2 * spring(t - a, 1.5, .62)); }); lift[5] = lift[4] + (lift[5] - lift[4]) * .35; const e = ss(0, .8, s) * (1 - ss(T.restack, T.pillar, t));
    towerShot({ t, lift, la: .8, cam: { az: 24 + 22 * ss(0, 3.2, s), el: mix(4, 13, e), d: mix(tall, 166, e), at: [mix(.8, 4.5, e), mix(ty, mix(23, 53, ss(.9, 2.7, s)), e), 0], fov: 34 } }); S.lift = lift; mon = { zoom: 1.06, ry: kf(t, [T.floors, .10], [T.pillar, -.06]), rx: .03, ap: 24, cy: 965, fx: 600, fy: 900 }; }
  else if (t < T.quake) { const s = t - T.pillar, k = io(.55, 2.7, s);
    towerShot({ t, xray: 1, pillar: 1, la: mix(.42, .30, ss(0, .5, s)), pscan: mix(60, -2, 0), cam: { az: 46 + 26 * ss(0, 3.1, s), el: mix(1, 4, k), d: mix(40, tall, k), at: [mix(0, 1.5, k), mix(45, ty, k), 0], fov: 34 } });
    pi.each((u) => { u.uScan.value = 1e9; }); mon = { zoom: mix(1.12, 1.05, k), ry: mix(-.15, .06, k), rx: .02, ap: mix(52, 22, k), cy: 970, fx: 540, fy: 960 }; }
  else if (t < T.fire) { const s = t - T.quake, env = ss(0, .35, s) * (1 - .82 * ss(3.1, 4.3, s)), P0 = 1.6, ph = (i) => 2 * Math.PI * (s / P0) - i * .95; const sx = [0, 1, 2, 3, 4, 5].map((i) => 1.5 * env * (.10 + .30 * i) * Math.sin(ph(i)) + env * .75 * (i % 2 ? 1 : -1) * (i > 0 ? 1 : 0) * Math.sin(2 * Math.PI * s / .53)), tilt = [0, 1, 2, 3, 4, 5].map((i) => -env * .022 * Math.cos(ph(i) - .5)); const gq = env * (.35 * Math.sin(s * 23) + .22 * Math.sin(s * 37 + 1));
    sx.forEach((v, i) => (sx[i] = v + gq)); sx[5] = sx[4] - Math.sin(tilt[4]) * (ROOF_TOP - BASE[4]); tilt[5] = tilt[4] * 1.5; S.sx = sx; S.gq = gq; S.env = env;
    towerShot({ t, sx, tilt, la: .85, xray: 0, px: gq, pt: -env * .004 * Math.sin(ph(3)), cam: { az: 0 + 5 * ss(0, 4.4, s), el: 3, d: mix(176, tall, ss(0, 4.4, s)), at: [1.5 + gq * .5, ty + env * .15 * Math.sin(s * 41), 0], fov: 34 } });
    mon = { zoom: 1.06, ry: .05 * Math.sin(s * .9), ap: 18, cy: 965 + env * 5 * Math.sin(s * 47), cx: 540 + env * 6 * Math.sin(s * 39), fy: 1000 }; }
  else if (t < T.end) { const s = t - T.fire, n = T.burns.findLastIndex((b) => t >= b), rb = t >= T.rebuild, len = (T.burns[n + 1] ?? T.rebuild) - T.burns[n], bt = n === 3 ? len * .85 : len * .74, p = rb ? 0 : lin(-.10, bt, t - T.burns[n]), scan = rb ? mix(0, 58, io(T.rebuild, T.end - .1, t)) : mix(0, 58, n === 0 ? 1 : 1);
    const re = !rb && n < 3 && t - T.burns[n] > bt ? lin(bt, len, t - T.burns[n]) : 0; S.n = rb ? 4 : n + 1; S.rb = rb;
    towerShot({ t, burn: rb || re ? 0 : p, sky: rb ? C.ink : mixc(C.ink, [.085, .018, .006], Math.sin(Math.PI * cl(p * 1.1))), scan: re ? 58 * re : scan, ghost: rb ? .10 : .07, la: .85, col: rb ? C.teal : mixc(C.teal, C.red, .75), hot: rb ? C.gold : C.red, cam: { az: 5 + 26 * ss(0, 3.1, s), el: mix(3, -3, ss(0, 3.1, s)), d: mix(tall, 172, ss(0, 4, s)), at: [4.6, 20.4, 0], fov: 34 }, town: { ember: rb ? 1 - ss(T.rebuild, T.rebuild + .5, t) : 1 } });
    mon = { zoom: 1.08, ry: -.07 + .04 * s, rx: -.02, ap: 24, cy: 965, fy: 1000 }; }
  else { const s = t - T.end, r = ss(-.05, .75, s), k = out(0, 2.5, s); towerShot({ t, real: r, mirror: r, la: .85, lit: ss(0, .9, s), sky: mixc(C.ink, [.012, .022, .050], r), cam: { az: 31 + 9 * k, el: mix(-5, 1.6, k), d: mix(64, 176, k), at: [0, mix(30, 20.6, k), 0], fov: 34 } }); mon = { zoom: 1.05, ry: .03 * (1 - k), ap: 8, cy: 965, fy: 900, bloom: .62 }; }
  return mon; }
const mixc = (a, b, k) => a.map((v, i) => mix(v, b[i], k));

// ---------------------------------------------------------------- overlays, drawn in screen pixels on top of the scene
const HL = [['南大門', 'SOUTH GATE'], ['金堂', 'MAIN HALL'], ['講堂', 'LECTURE HALL'], ['食堂', 'DINING HALL']], FL = [['初重', '1ST'], ['二重', '2ND'], ['三重', '3RD'], ['四重', '4TH'], ['五重', '5TH']];
function label(p, x, y, jp, en, k, o = {}) {           // leader line from a point in the scene to a two-language tag
  if (k <= 0) return; const r = x > p[0], c = o.c || TEAL, w = o.w ?? 1; ln([[p[0], p[1]], [mix(p[0], x, .35), y - 12], [r ? x - 14 : x + 14, y - 12]], c, 2.5, .9, lin(0, .5, k)); ring(p[0], p[1], 7, c, 3, lin(0, .2, k)); const q = lin(.3, 1, k); if (q <= 0) return;
  const al = r ? 'left' : 'right'; if (jp) txt(jp, x, y, F.k(o.js || 40), o.ic || INK, { al, a: q, plate: o.js || 40, pc: o.pc }); if (en) txt(dec(en, q, y), x + (o.pc ? (r ? -14 : 14) : 0), y + (jp ? (o.js || 40) * (o.pc ? .32 : .1) + (o.es || 27) * 1.18 : 0), F.d(o.es || 27), o.pc ? INK : TEAL, { al, a: q, ls: 1.5 }); }
const num = (v) => v >= 1000 ? Math.round(v / 100) * 100 : v >= 100 ? Math.round(v / 10) * 10 : v >= 10 ? Math.round(v) : v.toFixed(1);
const comma = (n) => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ',');

function overlay(t) {
  g.setTransform(US, 0, 0, US, 0, 0); g.clearRect(0, 0, W, H); g.lineCap = 'butt'; g.lineJoin = 'miter';
  if (t < T.end) { g.fillStyle = css([.4, .9, .85], .16); for (let y = 150; y < H; y += 162) for (let x = 54; x < W; x += 162) { g.fillRect(x - 6, y - .75, 12, 1.5); g.fillRect(x - .75, y - 6, 1.5, 12); }
    g.fillStyle = css([.4, .9, .85], .30); for (let i = 0; i < 80; i++) { const y = ((i * 24 + (t < T.land ? S.alt ** .25 * 260 : t * 14)) % H + H) % H; g.fillRect(18, y, i % 5 ? 9 : 20, 2); g.fillRect(W - 18 - (i % 5 ? 9 : 20), y, i % 5 ? 9 : 20, 2); } }
  { const a = t < T.end ? .80 : .55, G = g.createLinearGradient(0, 1210, 0, 1470); G.addColorStop(0, css(C.ink, 0)); G.addColorStop(1, css(C.ink, a)); g.fillStyle = G; g.fillRect(0, 1210, W, H - 1210); }
  chapters(t);
  if (t < T.scan) {
    const lk = io(.7, T.lock, t), pre = 1 - ss(T.land - .5, T.land - .1, t), r = mix(430, 118, lk) + 26 * (1 - spring(t - T.lock, 2.4, .4)) * (t > T.lock ? 1 : 0), c = t > T.lock ? RED : TEAL, [x, y] = [540, 960];
    if (pre > 0) { const a = pre; for (let i = 0; i < 4; i++) ring(x, y, r, c, 5, a, i * Math.PI / 2 + .32 + lk * 2.4, i * Math.PI / 2 + 1.25 + lk * 2.4); ring(x, y, r + 26, c, 1.5, a * .6); for (let i = 0; i < 72; i++) { const q = i * 5 * rad - lk * 1.2, l = i % 6 ? 8 : 20; ln([[x + Math.cos(q) * (r + 34), y + Math.sin(q) * (r + 34)], [x + Math.cos(q) * (r + 34 + l), y + Math.sin(q) * (r + 34 + l)]], c, 2, a * .7); }
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) ln([[x + dx * 20, y + dy * 20], [x + dx * (r - 22), y + dy * (r - 22)]], c, 2, a * .55); ln([[0, y], [x - r - 70, y]], c, 1.5, a * .4); ln([[x + r + 70, y], [W, y]], c, 1.5, a * .4); }
    say(t, -1, T.lock + .35, [["JAPAN'S TALLEST PAGODA", 42, TEAL], ['NEVER TOPPLED', 88], ['BY AN EARTHQUAKE', 88]], 1408);
    if (t > T.lock - .1 && t < T.land) { const a = vis(t, T.lock, T.land, .15); txt(dec(`${LAT.toFixed(4)} N`, lin(T.lock, T.lock + .4, t), 3), x + 205, y - 26, F.m(30), INK, { a, plate: 30 }); txt(dec(`${LON.toFixed(4)} E`, lin(T.lock + .08, T.lock + .5, t), 5), x + 205, y + 22, F.m(30), INK, { a, plate: 30 }); }
    if (t > T.lock + .3 && t < T.land + .1) { const a = vis(t, T.lock + .35, T.land + .1, .2), km = S.alt >= 1.95; txt('ALTITUDE', 100, 1400, F.d(38), TEAL, { a, ls: 3 }); txt(comma(num(S.alt)), 100, 1524, F.m(138), INK, { a, ls: -6 }); { const w = g.measureText(comma(num(S.alt))).width; txt('km', 100 + w + 24, 1524, F.d(60), TEAL, { a }); } }
    const nm = (jp, en, a0, a1) => { const a = lin(a0, a0 * .8, S.alt) * lin(a1, a1 * 1.25, S.alt); if (a > 0 && t > T.lock) { txt(jp, 540, 620, F.k(118), INK, { al: 'center', a }); txt(en, 540, 684, F.d(46), TEAL, { al: 'center', a, ls: 14 }); } }; nm('日本', 'JAPAN', 6500, 700); nm('京都', 'KYOTO', 120, 9);
    if (t > T.land) { const k = vis(t, T.land, T.plan, .6), p = proj([-120, 0, -70]); if (k > 0) label(p, 560, 560, '東寺', 'TŌ-JI', k, { c: RED, js: 104, es: 50, pc: css([.55, .10, .03], .9) }); say(t, T.land + .3, T.plan, [['A TEMPLE IN KYOTO', 42, TEAL], ['FOUNDED IN 796', 88]], 1452); }
    if (t > T.plan) { HL.forEach(([jp, en], i) => { const a = T.plan + .25 + i * .3125, m = halls[jp], k = vis(t, a, T.scan - .75, .4), p = proj([m.c[0], m.h, m.c[1]]); if (k > 0) label(p, p[0] + (i ? 200 : -150), p[1] - 58, jp, en, k); });
      const q = vis(t, T.plan + 1.5, T.scan + .1, .4); if (q > 0) label(proj([0, 44, 0]), 600, 440, '五重塔', 'FIVE-STORIED PAGODA', q, { c: RED, js: 66, es: 30, pc: css([.55, .10, .03], .9) }); say(t, T.plan + .2, T.scan - .1, [['GATE AND HALLS', 42, TEAL], ['ON ONE LINE', 88]], 1452); } }
  else if (t < T.floors) {
    const y = cl(scanY(t), 0, TOP), h = cl(y - PODIUM, 0, 54.8), e = ss(T.scan + 1.5, T.scan + 2.1, t);
    if (e > 0) { const az = Math.atan2(cam.position.x, cam.position.z), at = (m) => proj([14 * Math.cos(az), m, -14 * Math.sin(az)]), P0 = at(PODIUM), P1 = at(Math.max(PODIUM, y)); ln([P0, P1], INK, 4, e); for (let m = 0; m <= Math.min(h, 54.8); m += 5) { const p = at(PODIUM + m), l = m % 10 ? 14 : 28; ln([p, [p[0] + l, p[1]]], INK, 3, e); if (m % 10 === 0 && m) txt(String(m), p[0] + 40, p[1] + 9, F.m(28), INK, { a: e * .9 }); } const p = at(y); ln([[p[0] - 300, p[1]], [p[0] + 34, p[1]]], RED, 4, e); }
    txt(dec("JAPAN'S TALLEST", lin(T.scan + .1, T.scan + .5, t), 8), 100, 1408, F.d(42), TEAL, { ls: 1.5 }); txt(h.toFixed(1), 96, 1572, F.d(190), INK, { ls: -6 }); { const w = g.measureText(h.toFixed(1)).width; txt('m', 96 + w + 22, 1572, F.d(92), RED); } say(t, T.top + .55, T.floors, [['ALL TIMBER, BUILT 1644', 42, INK]], 1640);
    const q = vis(t, T.top + .3, T.floors, .4); if (q > 0) { const a = proj([-HALF.BODY[0], 8.3, HALF.BODY[0]]), b = proj([-HALF.EAVE[0], 8.3, HALF.BODY[0]]); ln([[a[0], a[1] - 30], [a[0], a[1] + 30]], RED, 4, q); ln([[b[0], b[1] - 30], [b[0], b[1] + 30]], RED, 4, q); ln([a, b], RED, 4, q); txt('5.2 m', b[0] - 18, b[1] - 4, F.m(42), INK, { al: 'right', a: q }); txt('EAVES', b[0] - 18, b[1] + 34, F.d(30), RED, { al: 'right', a: q, ls: 1.5 }); } }
  else if (t < T.pillar) {
    FL.forEach(([jp, en], i) => { const a = T.floors + .35 + (4 - i) * .14, k = vis(t, a, T.restack, .35), p = proj([HALF.EAVE[i] * .98, BASE[i] + EAVE_Y[i] + (S.lift?.[i] || 0), HALF.EAVE[i] * .5]); if (k > 0 && p[1] > 330 && p[1] < 1330) label(p, Math.max(800, p[0] + 70), p[1] - 34, jp, en, k, { js: 50, es: 32 }); });
    say(t, T.floors + .25, T.pillar, [['FIVE FLOORS,', 88], ['SIMPLY STACKED', 88], ['WOODEN JOINTS, NOT NAILS', 40, TEAL]], 1452); }
  else if (t < T.quake) {
    const k1 = vis(t, T.pillar + .25, T.quake, .45), k2 = vis(t, T.pillar + .9, T.quake, .45), a = proj([.6, 47.5, 0]), b = proj([.5, 24, 0]); if (k1 > 0) label(a, 720, Math.max(400, a[1] - 60), '相輪', 'SPIRE', k1, { c: GOLD, js: 60, es: 34 }); if (k2 > 0) label(b, 706, b[1] - 60, '心柱', 'CENTRAL PILLAR', k2, { c: RED, js: 60, es: 30, pc: css([.55, .10, .03], .9) });
    for (const q of [.35, .68]) { const k = vis(t, T.pillar + 1.7, T.quake, .3), p = proj([0, PODIUM + q * 39.8, 0]); if (k > 0) { ln([[p[0] - 64, p[1]], [p[0] + 64, p[1]]], INK, 3, k); } }
    say(t, T.pillar + .3, T.quake, [['3 TRUNKS JOINED END TO END', 40, RED], ['IT HOLDS THE SPIRE,', 78], ['NOT THE FLOORS', 78]], 1460); }
  else if (t < T.fire) {
    const s = t - T.quake; for (let i = 0; i < 5; i++) { const p = proj([14.5, BASE[i] + 3, 0]), k = vis(t, T.quake + .2 + i * .06, T.fire, .3), v = (S.sx[i] - S.gq) * 34; g.globalAlpha = k; g.fillStyle = css([.36, .88, .80], .35); g.fillRect(p[0] - 62, p[1] - 1.5, 124, 3); g.fillStyle = Math.abs(v) > 20 ? RED : TEAL; g.fillRect(p[0] + Math.min(0, v), p[1] - 9, Math.abs(v), 18); g.fillStyle = INK; g.fillRect(p[0] - 1.5, p[1] - 16, 3, 32); g.globalAlpha = 1; }
    const tr = (f, y, c, n, amp) => { const p = []; for (let i = 0; i <= 200; i++) { const q = s - (200 - i) * .012; p.push([330 + i * 2.8, y - (q > 0 ? f(q) * amp : 0)]); } ln(p, c, 3.5, .95); txt(n, 100, y + 9, F.d(28), c, { ls: 1.5 }); }, en = (q) => ss(0, .35, q) * (1 - .82 * ss(3.1, 4.3, q));
    if (t < T.zero) { tr((q) => en(q) * (.6 * Math.sin(q * 23) + .4 * Math.sin(q * 37 + 1) + .35 * Math.sin(q * 61)), 1612, RED, 'GROUND', 22); tr((q) => en(q) * Math.sin(2 * Math.PI * q / 1.6 - 3.8), 1572, TEAL, '5TH FLOOR', 26); }
    say(t, T.quake + .15, T.zero, [['EACH FLOOR SWAYS', 82], ['ON ITS OWN', 82]], 1430); const z = t - T.zero; if (z > 0 && t < T.fire) { const a = 1 - lin(T.fire - .12, T.fire, t); txt('0', 92, 1632, F.d(330), RED, { a }); say(t, T.zero + .05, T.fire, [['TIMES TOPPLED', 66], ['BY AN EARTHQUAKE', 66]], 1530, { x: 330 }); } txt('MOTION EXAGGERATED', 980, 372, F.d(28), css([.62, .95, .90], .9), { al: 'right', ls: 1 }); }
  else if (t < T.end) {
    T.burns.forEach((b, i) => { const k = lin(b, b + .1, t); if (k <= 0) return; const now = !S.rb && S.n === i + 1, y = 480 + i * 118; txt([1055, 1270, 1563, 1635][i], 980, y, F.m(now ? 104 : 74), now ? INK : css([1, .34, .15], .9), { al: 'right', ls: -3, plate: now ? 88 : 0, pc: css([.80, .14, .03], .95) }); ln([[980 - (now ? 262 : 180), y - 26], [980 - (now ? 262 : 180) - 60, y - 26]], RED, 4, .9); });
    if (!S.rb) { say(t, T.fire - .1, T.rebuild, [['FIRE IS WHAT BROUGHT IT DOWN', 40, RED]], 1402); txt(`${S.n}`, 92, 1632, F.d(300), RED); txt(S.n > 1 ? 'TIMES' : 'TIME', 310, 1530, F.d(66), INK); txt('BURNED DOWN', 310, 1602, F.d(66), INK); }
    else say(t, T.rebuild + .02, T.end, [['AND REBUILT', 88], ['EVERY TIME', 88], ['THIS IS THE FIFTH TOWER, 1644', 40, GOLD]], 1452); }
  else { const s = t - T.end, a = 1; txt('東寺', 92, 1536, F.k(200), css([1, .97, .92], ss(.12, .55, s)), { ls: -8 }); txt(dec('TŌ-JI, KYOTO', lin(.35, .75, s), 9), 520, 1424, F.d(54), INK, { ls: 0 }); txt(dec('FIVE-STORIED PAGODA', lin(.5, .95, s), 4), 520, 1478, F.d(33), GOLD); txt(dec('REBUILT 1644', lin(.6, 1.05, s), 6), 520, 1524, F.d(33), GOLD); ['Map data © OpenStreetMap contributors, Overture Maps', 'Terrain: Mapzen, AWS Terrain Tiles.  Coastline: Natural Earth'].forEach((q, i) => txt(q, 104, 1612 + i * 30, F.d(22, 500), css([.84, .89, .92], .75 * ss(.6, 1, s)))); }
  uiTex.needsUpdate = true; }

const CUTS = [[T.lock, .35], [T.scan, .6], [T.floors, .35], [T.pillar, .5], [T.quake, .6], ...T.burns.map((b) => [b, .75]), [T.rebuild, .4], [T.end, .5]];
const macro = (t, m, a, hold, len, z, cx, cy) => { if (t < a || t > a + len) return m; const k = io(hold, len, t - a), Z = Math.exp(mix(Math.log(z), Math.log(m.zoom), k)); return { ...m, zoom: Z, cx: mix(cx, m.cx ?? 540, k) + (1 - k) * (t - a) * 60, cy: mix(cy, m.cy ?? 960, k), rx: mix(-.20, m.rx || 0, k), ry: mix(.36, m.ry || 0, k), rz: mix(-.05, m.rz || 0, k), ap: mix(9, m.ap || 0, k), fx: mix(cx - 10, m.fx ?? m.cx ?? 540, k), fy: mix(cy, m.fy ?? m.cy ?? 960, k), led: ss(1.5, 2.6, Z) }; };
const EDGE = [T.scan, T.floors, T.pillar, T.quake, T.zero, ...T.burns, T.rebuild, T.end];   // hard cuts: the shutter never spans one
const FAST = [[T.scan, T.top + .05, 10], [T.top + .4, T.top + 1.1, 16], [T.floors, T.floors + 1, 9], [T.restack, T.pillar, 9], [T.zero + .3, T.zero + 1, 16]];   // passages that need a finer shutter
window.duration = T.duration;
const pose = (t) => { let m = scene(t);
  m = macro(t, m, T.top + .05, .42, .95, 2.7, 330, 1505); m = macro(t, m, T.zero, .40, .90, 3.0, 250, 1515);
  const gl = CUTS.reduce((v, [c, a]) => Math.max(v, t >= c && t < c + .13 ? a * (1 - (t - c) / .13) : 0), 0) + .7 * ss(T.duration - .16, T.duration, t);
  return { t, ui: uiTex, ...m, glitch: gl }; };
// fast passages are averaged over a half-frame shutter; the interface is drawn once per frame
window.seek = (t) => { t = cl(t, 0, T.duration - 1e-4); scene(t); overlay(t); const lo = Math.max(0, ...EDGE.filter((c) => c <= t)), hi = Math.min(T.duration, ...EDGE.filter((c) => c > t)) - 1e-5, n = window.fast ? 1 : t < T.land + .3 ? 6 : t < T.scan ? 3 : FAST.find(([p, q]) => t >= p && t < q)?.[2] ?? 4; fin.begin(); for (let i = 0; i < n; i++) { const o = pose(cl(t + (n > 1 ? ((i + .5) / n - .5) * .5 / T.fps : 0), lo, hi)); o.t = t; fin.run(o, 1 / n); } fin.end(); return true; };
await Promise.all([['700 90px "Chakra Petch"', 'ABCŌō0©'], ['500 30px "Chakra Petch"', 'ABC©'], ['500 90px "IBM Plex Mono"', '0123.,NE m'], ['800 90px "Shippori Mincho"', '東寺日本京都南大門金堂講食五重塔初二三四相輪心柱']].map(([f, s]) => document.fonts.load(f, s))); await document.fonts.ready;
window.gpu = R3.getContext().getParameter(R3.getContext().getExtension('WEBGL_debug_renderer_info')?.UNMASKED_RENDERER_WEBGL || 7937); window.ready = true;
