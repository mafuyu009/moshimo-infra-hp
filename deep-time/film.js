// Deep Time: every frame is a pure function of t. window.seek(t) paints it; tools/render.mjs captures it.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { TexturePass } from 'three/addons/postprocessing/TexturePass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { VS, DUST, SPACE, FINAL } from './shaders.js';

export const DUR = 10, CUT = { fall: 2.9, hit: 5.2, veil: 7.5 };
const qs = new URLSearchParams(location.search), S = +(qs.get('s') || 1);
const W = Math.round(1080 * S), H = Math.round(1920 * S), ASP = W / H;
const out = document.getElementById('c'); out.width = W; out.height = H; const ctx = out.getContext('2d');
const v3 = (x, y, z) => new THREE.Vector3(x, y, z), D = Math.PI / 180;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, k) => a + (b - a) * k;
const pr = (t, a, b) => cl((t - a) / (b - a)), ss = (t, a, b) => { const k = pr(t, a, b); return k * k * (3 - 2 * k); };
const io = (k, p = 3) => k < .5 ? .5 * (2 * k) ** p : 1 - .5 * (2 - 2 * k) ** p, oo = (k, p = 3) => 1 - (1 - cl(k)) ** p;
const geo = (la, lo) => v3(Math.cos(la * D) * Math.cos(lo * D), Math.sin(la * D), -Math.cos(la * D) * Math.sin(lo * D));

const R = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
R.setPixelRatio(1); R.setSize(W, H, false); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.autoClear = false;
const HF = { type: THREE.HalfFloatType, depthBuffer: false };
const rtSpace = new THREE.WebGLRenderTarget(W, H, HF), rtDust = new THREE.WebGLRenderTarget(W >> 1, H >> 1, HF);
const rtRock = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }), rtMix = new THREE.WebGLRenderTarget(W, H, HF);

const tex = (u, srgb) => new THREE.TextureLoader().loadAsync(u).then(t => { t.wrapS = THREE.RepeatWrapping; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; return t; });
const bin = u => fetch(u).then(r => r.arrayBuffer());
const [day, night, cloud, nb, rb] = await Promise.all([tex('assets/earth-blue-marble.jpg', 1), tex('assets/earth-night.jpg', 1), tex('assets/clouds.jpg', 0), bin('assets/noise96.bin'), bin('assets/rock.bin')]);
const n3 = new THREE.Data3DTexture(new Uint8Array(nb), 96, 96, 96); n3.format = THREE.RGFormat; n3.minFilter = n3.magFilter = THREE.LinearFilter; n3.wrapS = n3.wrapT = n3.wrapR = THREE.RepeatWrapping; n3.unpackAlignment = 1; n3.needsUpdate = true;
const face = new FontFace('Arch', 'url(assets/archivo.woff2)', { weight: '100 900', stretch: '62% 125%' }); document.fonts.add(await face.load());

const U = {}; const u = (k, v) => U[k] = { value: v };
u('uCam', v3()); u('uR', v3()); u('uU', v3()); u('uF', v3()); u('uSun', v3()); u('uSunL', v3()); u('uW', 1); u('uI', geo(21.3, -89.5)); u('uTan', .4); u('uAsp', ASP); u('uT', 0); u('uDustA', 0); u('uDustT', 0); u('uCore', 0); u('uVeil', 0); u('uVeilA', 0);
u('uN3', n3); u('uRot', new THREE.Matrix3()); u('uDay', day); u('uNight', night); u('uCloud', cloud); u('uDust', rtDust.texture); u('uStars', 1); u('uLights', 0); u('uHaze', 1); u('uSunI', 7); u('uSunSize', .006); u('uStreak', 0); u('uPix', 0); u('uShock', 0); u('uExp', 1); u('uBolA', v3()); u('uBolB', v3()); u('uBol', 0); u('uDis', 0); u('uStr', 1); u('uShear', 0); u('uEmb', 0); u('uWx', v3());
const tri = new THREE.PlaneGeometry(2, 2), oc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
const quad = fs => { const s = new THREE.Scene(); const m = new THREE.Mesh(tri, new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VS, fragmentShader: fs, uniforms: U, depthTest: false, depthWrite: false })); m.frustumCulled = false; s.add(m); return s; };
const sDust = quad(DUST), sSpace = quad(SPACE);
u('tA', rtSpace.texture); u('tB', rtRock.texture); u('uRk', 0);
const sMix = quad(`precision highp float; in vec2 vUv; out vec4 o; uniform sampler2D tA,tB; uniform float uRk,uW; void main(){ vec4 r=texture(tB,vUv)*uRk; o=vec4(texture(tA,vUv).rgb*(1.-r.a)+r.rgb,1.)*uW; }`);
sMix.children[0].material.blending = THREE.CustomBlending; Object.assign(sMix.children[0].material, { transparent: true, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor });

// ---- asteroid and debris
const rs = new THREE.Scene(), rc = new THREE.PerspectiveCamera(50, ASP, .02, 80);
const NU = 1101, NV = 551, f = new Float32Array(rb), g = new THREE.BufferGeometry(), ib = new THREE.InterleavedBuffer(f, 6);
g.setAttribute('position', new THREE.InterleavedBufferAttribute(ib, 3, 0)); g.setAttribute('normal', new THREE.InterleavedBufferAttribute(ib, 3, 3));
{ const ix = new Uint32Array((NU - 1) * (NV - 1) * 6); let k = 0; for (let j = 0; j < NV - 1; j++) for (let i = 0; i < NU - 1; i++) { const a = j * NU + i, b = a + 1, c = a + NU, d = c + 1; ix[k++] = a; ix[k++] = b; ix[k++] = c; ix[k++] = b; ix[k++] = d; ix[k++] = c; } g.setIndex(new THREE.BufferAttribute(ix, 1)); }
const heat = { value: 0 };
const rockMat = new THREE.MeshStandardMaterial({ color: 0x8d8379, roughness: 1, metalness: 0, side: THREE.DoubleSide });
rockMat.onBeforeCompile = s => { s.uniforms.uN3 = U.uN3; s.uniforms.uHeat = heat;
  s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=position;');
  s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nprecision highp sampler3D; uniform sampler3D uN3; uniform float uHeat; varying vec3 vO; float nn(vec3 p){ return texture(uN3,p*1.7).r*.55+texture(uN3,p*4.9).g*.30+texture(uN3,p*12.).g*.15; }')
    .replace('#include <color_fragment>', '#include <color_fragment>\nfloat nz=nn(vO); diffuseColor.rgb*=.45+1.0*nz;')
    .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n{ float e=.004; vec3 gd=vec3(nn(vO+vec3(e,0,0))-nz,nn(vO+vec3(0,e,0))-nz,nn(vO+vec3(0,0,e))-nz)/e; vec3 gv=normalize(normalMatrix*gd+1e-5)*min(1.,length(gd)*.07); normal=normalize(normal-gv*.42); }'); };
rockMat.defines = {};
const rock = new THREE.Mesh(g, rockMat); rock.castShadow = rock.receiveShadow = true; rock.frustumCulled = false;
// normalMatrix is a vertex uniform; expose it to the fragment stage
{ const o = rockMat.onBeforeCompile; rockMat.onBeforeCompile = s => { o(s); s.uniforms.normalMatrix = { value: rock.normalMatrix }; s.fragmentShader = s.fragmentShader.replace('uniform float uHeat;', 'uniform float uHeat; uniform mat3 normalMatrix;'); }; }
rs.add(rock);
const rnd = (s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; })(66);
const NB = 150, bg = new THREE.IcosahedronGeometry(1, 3); { const p = bg.attributes.position; for (let i = 0; i < p.count; i++) { const q = v3().fromBufferAttribute(p, i), w = 1 + .30 * Math.sin(q.x * 3.1 + 1) * Math.sin(q.y * 2.7) + .16 * Math.sin(q.z * 6.1 + q.x * 4) + .08 * Math.sin(q.y * 13 + q.z * 9); p.setXYZ(i, q.x * w * 1.25, q.y * w * .8, q.z * w); } bg.computeVertexNormals(); }
const deb = new THREE.InstancedMesh(bg, new THREE.MeshStandardMaterial({ color: 0x8d8379, roughness: 1, flatShading: true }), NB); deb.frustumCulled = false; rs.add(deb);
const DB = Array.from({ length: NB }, () => ({ p: v3((rnd() - .5) * 11, (rnd() - .5) * 15, -rnd() * 20 - .5), s: .010 + .075 * rnd() ** 4, a: v3(rnd() - .5, rnd() - .5, rnd() - .5).normalize(), w: (rnd() - .5) * 2.4, v: v3((rnd() - .5) * .1, (rnd() - .5) * .1, 0) }));
const key = new THREE.DirectionalLight(0xfff0de, 9); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -2, right: 2, top: 2, bottom: -2, near: .1, far: 12 }); key.shadow.bias = -.0012; key.shadow.normalBias = .012; rs.add(key, key.target);
const fill = new THREE.DirectionalLight(0x5f8fd8, .07); rs.add(fill, fill.target);

// ---- post
const comp = new EffectComposer(R, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType }));
const tp = new TexturePass(rtMix.texture), bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), .5, .75, 1.0);
const fin = new ShaderPass(new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VS, fragmentShader: FINAL, depthTest: false, depthWrite: false, uniforms: { tDiffuse: { value: null }, uSunS: { value: v3() }, uAsp: { value: ASP }, uFlash: { value: 0 }, uCA: { value: .02 }, uSeed: { value: 0 }, uFade: { value: 1 }, uStreakC: { value: v3(.35, .55, .8) } } }));
comp.addPass(tp); comp.addPass(bloom); comp.addPass(fin); const F = fin.uniforms;

function view(cam, tgt, roll, vf, up = v3(0, 1, 0)) {
  const w = tgt.clone().sub(cam).normalize(), r = v3().crossVectors(w, up).normalize(), y = v3().crossVectors(r, w);
  const c = Math.cos(roll), s = Math.sin(roll); U.uR.value.copy(r).multiplyScalar(c).addScaledVector(y, s); U.uU.value.copy(y).multiplyScalar(c).addScaledVector(r, -s); U.uF.value.copy(w); U.uCam.value.copy(cam); U.uTan.value = Math.tan(vf * D / 2); U.uPix.value = 2 * U.uTan.value / H;
}
const dirAt = (x, y) => U.uF.value.clone().addScaledVector(U.uR.value, x * U.uTan.value * ASP).addScaledVector(U.uU.value, y * U.uTan.value).normalize();
function sunScreen() { const s = U.uSun.value, z = s.dot(U.uF.value); if (z <= 0) return F.uSunS.value.set(.5, .5, 0);
  const x = s.dot(U.uR.value) / z / U.uTan.value / ASP, y = s.dot(U.uU.value) / z / U.uTan.value; const b = U.uCam.value.dot(s), q = Math.sqrt(Math.max(0, U.uCam.value.lengthSq() - b * b)); const vis = b < 0 ? ss(q, .995, 1.02) : 1;
  F.uSunS.value.set(x * .5 + .5, y * .5 + .5, vis * ss(1.5 - Math.max(Math.abs(x), Math.abs(y)), 0, .5)); }
const shake = (t, a) => [a * (Math.sin(t * 61) + .6 * Math.sin(t * 97 + 1)), a * (Math.sin(t * 71 + 2) + .6 * Math.sin(t * 113))];

let useRock = false;
function scene(t) {
  Object.assign(U.uT, { value: t }); for (const k of ['uDustA', 'uDustT', 'uCore', 'uVeil', 'uVeilA', 'uShock', 'uBol', 'uLights', 'uDis', 'uShear', 'uEmb']) U[k].value = 0; U.uStr.value = 1; U.uWx.value.set(0, 0, 0); U.uI.value.copy(I);
  U.uStars.value = 1; U.uHaze.value = 1; U.uSunI.value = 2.2; U.uExp.value = 1; U.uRot.value.identity(); F.uFlash.value = 0; F.uCA.value = .006; F.uFade.value = 1; F.uStreakC.value.set(.35, .55, .8); bloom.strength = .20; bloom.radius = .7; bloom.threshold = 1; useRock = false; heat.value = 0;
  if (t < CUT.fall) shot1(t); else if (t < CUT.hit) shot2(t); else shot34(t);
}
function shot1(t) {
  const k = t / CUT.fall, e = k + .10 * Math.sin(k * Math.PI) ; useRock = true;
  view(v3(0, 0, 0), v3(.02 * k, 0, -1), mix(.05, -.03, k), 46);
  const de = dirAt(mix(.20, .30, e), mix(.02, .13, e)); U.uCam.value.copy(de).multiplyScalar(-mix(12.5, 10.2, e));
  U.uSun.value.copy(dirAt(mix(.50, .62, e), mix(.52, .60, e))); U.uSunL.value.copy(U.uR.value).multiplyScalar(.80).addScaledVector(U.uU.value, .52).addScaledVector(U.uF.value, .42).normalize(); U.uSunI.value = 3.0; U.uHaze.value = 1.5; U.uStars.value = .75; F.uStreakC.value.set(.62, .52, .44); U.uRot.value.setFromMatrix4(new THREE.Matrix4().makeRotationY(2.2 + t * .03));
  rc.fov = 46; rc.updateProjectionMatrix(); rc.position.set(0, 0, 0); rc.up.copy(U.uU.value); rc.lookAt(U.uF.value);
  rock.position.set(mix(-.62, -1.02, e), mix(-.42, -.86, e), mix(-1.95, -3.35, e)); rock.rotation.set(.5 + t * .10, .9 + t * .16, .62 + t * .05); rock.scale.setScalar(1);
  key.position.copy(rock.position).addScaledVector(v3(.80, .50, -.62).normalize(), 6); key.target.position.copy(rock.position); key.intensity = 11; fill.position.copy(rock.position).add(v3(.4, .5, .4)); fill.target.position.copy(rock.position); fill.intensity = .10;
  debris(t, 1, v3(-.05 * t, -.10 * t, .55 * t));
}
function debris(t, a, o) { const m = new THREE.Matrix4(), q = new THREE.Quaternion(); DB.forEach((d, i) => { q.setFromAxisAngle(d.a, d.w * t + i); const p = d.p.clone().addScaledVector(d.v, t).add(o); m.compose(p, q, v3(1, 1, 1).multiplyScalar(d.s * a * (p.z < -.6 ? 1 : 0))); deb.setMatrixAt(i, m); }); deb.instanceMatrix.needsUpdate = true; }
function shot2(t) {
  const k = pr(t, CUT.fall, CUT.hit), T = t - CUT.fall; useRock = k < .62;
  const c = v3(0, 0, mix(1.300, 1.235, k)); const sh = shake(t, .0016 * ss(k, .55, 1) + .004 * ss(k, .86, 1));
  view(c, c.clone().add(v3(-.05 + sh[0], .80 + sh[1], mix(-.66, -.70, k))), mix(-.10, -.05, k), 52, v3(0, 0, 1));
  U.uSun.value.set(.10, 1, mix(-.565, -.545, k)).normalize(); U.uSunL.value.set(.10, 1, mix(-.20, -.16, k)).normalize(); U.uSunI.value = 2.5; U.uHaze.value = 1.05; U.uStars.value = .7; F.uStreakC.value.set(.30, .52, .95);
  U.uRot.value.setFromMatrix4(new THREE.Matrix4().makeRotationX(.5).multiply(new THREE.Matrix4().makeRotationY(+(qs.get('ry') || 1.1) + T * .012)));
  // the rock leaves the camera and falls toward the horizon
  const z = oo(k / .92, 2.2), hx = mix(-.30, .10, z), hy = mix(.86, -.24, k ** 1.25 * .35 + z * .65), rr = mix(.20, .010, oo(cl(k / .62), 2.6));
  rc.fov = 52; rc.updateProjectionMatrix(); rc.position.set(0, 0, 0); rc.up.set(0, 1, 0); rc.lookAt(0, 0, -1);
  const dz = .43 / rr * .9, ty = Math.tan(26 * D); rock.position.set(hx * ty * ASP * dz, hy * ty * dz, -dz); rock.rotation.set(1.2 + T * .7, 2.2 + T * .5, .3 + T * .3);
  key.position.copy(rock.position).add(v3(1.4, -1.2, -4.6)); key.target.position.copy(rock.position); key.intensity = 12; fill.position.copy(rock.position).add(v3(0, -1, .5)); fill.target.position.copy(rock.position); fill.intensity = .5;
  debris(0, 0, v3());
  const ig = ss(k, .40, .72); U.uBol.value = ig * mix(.35, 1.6, ss(k, .6, 1)) * (1 + .18 * Math.sin(t * 83) * ig); const bx = hx * ASP, by = hy; const hd = mix(.010, .030, ss(k, .5, 1)); U.uBolB.value.set(bx, by, hd); const L = .95 * ss(k, .46, .95); U.uBolA.value.set(bx - .30 * L - .001, by + .92 * L + .002, 0);
  F.uFlash.value = ss(k, .955, 1) * .75; bloom.strength = mix(.20, .34, ig); U.uExp.value = mix(1, .82, ss(k, .7, .95));
}
const I = U.uI.value.clone(), YUP = v3(0, 1, 0);
const SKY = [0, 2.5, -1.4, 1.2, 0]; // longitude offsets of successive cloud maps through the time lapse
function shot34(t) {
  const T = t - CUT.hit, q = ss(t, 7.35, 9.45), p = pr(t, CUT.hit, 7.6);
  // camera: oblique over the impact, one continuous pull back to the whole globe
  const s0 = v3().crossVectors(v3(0, 1, 0), I).normalize(), n0 = v3().crossVectors(I, s0);
  const near = I.clone().addScaledVector(n0, -.50).addScaledVector(s0, .16).normalize().multiplyScalar(mix(1.74, 2.02, oo(p, 1.6)));
  const far = v3(0, .36, 1).normalize().multiplyScalar(5.45); const dn = near.length(), df = far.length();
  const a = near.clone().normalize(), b = far.clone().normalize(), an = Math.acos(a.dot(b)) , cdir = a.clone().multiplyScalar(Math.sin((1 - q) * an)).addScaledVector(b, Math.sin(q * an)).normalize();
  const cam = cdir.multiplyScalar(mix(dn, df, io(q, 1.6))); const tg = I.clone().multiplyScalar(1.0).addScaledVector(n0, -.13).multiplyScalar(1 - ss(t, 7.35, 8.9)).add(v3(0, -.16 * ss(t, 7.9, 9.4), 0));
  const sh = shake(t, .010 * Math.exp(-T * 2.6)); tg.x += sh[0]; tg.y += sh[1];
  view(cam, tg, mix(-.10, 0, q), 44);
  // sun: high over the impact, then low on the right so the last frame carries a terminator
  const sa = I.clone().addScaledVector(s0, .62).addScaledVector(n0, .42).normalize(), sb = v3(.95, .16, -.20).normalize(); U.uSunL.value.copy(sa).lerp(sb, ss(t, 7.6, 9.1)).normalize(); U.uSun.value.copy(U.uSunL.value);
  // planet spin: 66 million years of days, landing on Japan
  const yaw0 = 0, yawEnd = (150 + 90 - 720) * D; const spin = ss(t, 7.72, 9.75) ** .8; const yaw = mix(yaw0, yawEnd, spin) + T * .006 * (1 - spin); U.uRot.value.setFromMatrix4(new THREE.Matrix4().makeRotationY(yaw)); U.uI.value.copy(I).applyAxisAngle(YUP, -yaw); // the impact site turns with the planet
  U.uSunI.value = mix(2.5, 2.5, q); U.uHaze.value = mix(1.7, 1.2, q); U.uStars.value = .8;
  // the blast: a plume until ~6.6 s, then it overruns its own edge, tears apart and is gone before the planet starts to turn
  const base = .03 + .30 * oo(pr(T, 0, 3.4), 2.1), go = pr(t, 6.45, 7.75), A = base + 1.55 * go ** 2.1, dis = ss(t, 6.55, 7.68);
  U.uDustA.value = dis < 1 ? A : 0; U.uStr.value = A / base; U.uDis.value = dis; U.uDustT.value = T; U.uCore.value = (2.2 * Math.exp(-T * 2.2) + .95) * (1 - ss(t, 6.5, 7.4));
  U.uShock.value = .05 + .50 * T; if (T > 2.4) U.uShock.value = 0;
  // the dust settles within a decade, so the sky is clear again before the counter has lost its first few million years
  U.uVeil.value = mix(-.1, 4.4, ss(t, 6.55, 7.95)); U.uVeilA.value = ss(t, 6.6, 7.35) * (1 - ss(t, 7.95, 8.75)); U.uShear.value = 1.5 * pr(t, 6.9, 8.7) ** 1.5; U.uEmb.value = ss(t, 6.9, 7.2) * (1 - ss(t, 7.35, 7.8));
  { const x = cl(pr(t, 7.9, 9.62)) * 3.9999, i = Math.floor(x); U.uWx.value.set(SKY[i], SKY[i + 1], t < 7.9 ? 0 : ss(x - i, .15, .85)); if (t >= 9.62) U.uWx.value.set(0, 0, 0); }
  U.uLights.value = ss(t, 8.85, 9.5);
  F.uFlash.value = Math.exp(-T * 15) * 1.0; F.uCA.value = .006 + .10 * Math.exp(-T * 4.5); bloom.strength = .20 + .35 * Math.exp(-T * 3); U.uExp.value = mix(.90, 1, q); F.uStreakC.value.set(0, 0, 0);
}

// ---- type: one thin wide line, digits roll like an odometer
function label(t) {
  let v = null, a = 1;
  if (t < CUT.fall) { v = mix(1, 66, oo(pr(t, 0, 1.75), 2.6)); a = 1 - ss(t, CUT.fall - .12, CUT.fall); }
  else if (t > 7.7) { v = mix(66, 0, ss(t, 8.30, 9.12)); a = ss(t, 7.75, 8.05); }
  if (v === null || a <= 0) return;
  { const y = H * .765, gr = ctx.createLinearGradient(0, y - 150 * S, 0, y + 150 * S), k = a * (t < CUT.fall ? .62 : .30); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(.5, `rgba(0,0,0,${k})`); gr.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = gr; ctx.fillRect(0, y - 150 * S, W, 300 * S); } const px = 47 * S, y = H * .775; ctx.save(); ctx.font = `330 expanded ${px}px Arch`; ctx.letterSpacing = `${px * .17}px`; ctx.textBaseline = 'alphabetic'; ctx.shadowColor = 'rgba(0,0,0,.55)'; ctx.shadowBlur = 14 * S; ctx.fillStyle = '#f4f1ea';
  const gone = ss(t, 9.03, 9.11), to = ss(t, 9.12, 9.26), dw = ctx.measureText('0').width, word = 'MILLION YEARS AGO', ww = ctx.measureText(word).width, sp = px * .42, tot = dw * 2 + sp + ww, x0 = (W - tot + px * .17) / 2;
  if (gone < 1) { ctx.globalAlpha = a * (1 - gone); ctx.fillText(word, x0 + dw * 2 + sp, y); const ones = v % 10, tens = Math.floor(v / 10) + cl(ones - 9), oy = px * 1.12;
    ctx.beginPath(); ctx.rect(x0 - px, y - px * .92, dw * 2 + px + sp * .4, px * 1.12); ctx.clip();
    [[tens, x0, 1], [v, x0 + dw, 0]].forEach(([n, x, lead]) => { const i = Math.floor(n + 1e-6), fr = n - i; [[i, 0], [i + 1, 1]].forEach(([d, s]) => { if (lead && d === 0) return; const g = String(((d % 10) + 10) % 10), gw = ctx.measureText(g).width; ctx.fillText(g, x + (dw - gw) / 2, y + (s - fr) * oy * (t < 5 ? 1 : 1)); }); }); }
  ctx.restore();
  if (to > 0) { ctx.save(); ctx.font = `330 expanded ${px}px Arch`; const ls = mix(.52, .34, oo(pr(t, 9.08, 10), 3)) * px; ctx.letterSpacing = `${ls}px`; ctx.fillStyle = '#f4f1ea'; ctx.globalAlpha = to; const w = ctx.measureText('TODAY').width; ctx.fillText('TODAY', (W - w + ls) / 2, y); ctx.restore(); }
}

const blur = t => +qs.get('mb') === 0 ? 1 : t < CUT.fall ? 2 : t < CUT.hit ? (t > 4.2 ? 4 : 2) : t < 5.7 ? 3 : t < 6.7 ? 1 : t < 7.6 ? 3 : t < 9.5 ? 6 : 2;
window.seek = t => {
  const N = blur(t), sh = .5 / 30; // 180 degree shutter
  R.setRenderTarget(rtMix); R.setClearColor(0, 0); R.clear(); U.uW.value = 1 / N;
  for (let i = 0; i < N; i++) {
    const lim = [CUT.fall, CUT.hit, DUR].find(c => t < c - 1e-6) ?? DUR, ti = Math.min(t + (N > 1 ? sh * i / N : 0), lim - 1e-4);
    scene(ti); U.uRk.value = +useRock;
    R.setRenderTarget(rtDust); R.clear(); if (U.uDustA.value > 0) R.render(sDust, oc);
    R.setRenderTarget(rtSpace); R.render(sSpace, oc);
    if (useRock) { R.setRenderTarget(rtRock); R.clear(true, true, true); R.render(rs, rc); }
    R.setRenderTarget(rtMix); R.render(sMix, oc);
  }
  scene(t); sunScreen(); F.uSeed.value = Math.round(t * 30) % 977; R.setRenderTarget(null);
  comp.render(1 / 30); ctx.globalAlpha = 1; ctx.drawImage(R.domElement, 0, 0, W, H); label(t);
};
window.grab = (t, q = .95) => { window.seek(t); return out.toDataURL('image/jpeg', q); };
window.ready = true;
if (!qs.has('render')) { const t0 = performance.now(); const loop = () => { window.seek(((performance.now() - t0) / 1000) % DUR); requestAnimationFrame(loop); }; loop(); }
