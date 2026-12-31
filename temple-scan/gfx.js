// Shared drawing kit: line batches, solids with scan / burn / night-light shading, terrain, and the "filmed monitor" finish.
import * as THREE from 'three';
export const W = 1080, H = 1920;
export const C = { teal: [.17, .80, .72], pale: [.80, 1, .95], red: [1, .29, .10], gold: [1, .72, .34], ink: [.012, .030, .036] };
const res = { value: new THREE.Vector2(W, H) };
const NOISE = `float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
`;
// uScan: everything above this height is still unbuilt. uBurn 0..1: eaten from the top down along noise.
const LIFE = `uniform float uScan,uBase,uBurn,uGhost;varying vec3 vL;
float life(out float glow){float y=vL.y+uBase;float n=n3(vL*vec3(.55,.8,.55)+uBase)*.7+n3(vL*2.3)*.3;float b=(1.-uBurn)*1.5-.25-(y/56.*.55+n*.5);glow=0.;
 if(uBurn>0.){if(b<0.)return 0.;glow=max(glow,smoothstep(.13,0.,b)*1.05);}
 if(y>uScan){return uGhost;}glow=max(glow,uScan>900.?0.:exp(-(uScan-y)*3.2));return 1.;}
`;
export function lines(data, o = {}) {                 // data: ax ay az bx by bz weight ...
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([0, -1, 0, 1, -1, 0, 1, 1, 0, 0, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
  const b = new THREE.InstancedInterleavedBuffer(new Float32Array(data), 7); g.setAttribute('a', new THREE.InterleavedBufferAttribute(b, 3, 0)); g.setAttribute('b', new THREE.InterleavedBufferAttribute(b, 3, 3)); g.setAttribute('k', new THREE.InterleavedBufferAttribute(b, 1, 6));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: o.depth !== false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    uniforms: { res, uW: { value: o.w ?? 1.6 }, uCol: { value: new THREE.Vector3(...(o.col ?? C.teal)) }, uHot: { value: new THREE.Vector3(...(o.hot ?? C.red)) }, uA: { value: o.a ?? 1 }, uBias: { value: o.bias ?? .0004 }, uScan: { value: 1e9 }, uBase: { value: 0 }, uBurn: { value: 0 }, uGhost: { value: 0 }, uFar: { value: new THREE.Vector2(1e9, 2e9) }, uDraw: { value: 1 }, uGrow: { value: 1e9 } },
    vertexShader: `attribute vec3 a,b;attribute float k;uniform vec2 res;uniform float uW,uBias,uGrow;varying vec3 vL;varying float vE,vH,vK,vD;
    vec3 gr(vec3 p){p.y*=clamp((uGrow-length(p.xz))/160.,0.,1.);return p;}
    void main(){vec4 A=projectionMatrix*modelViewMatrix*vec4(gr(a),1.),B=projectionMatrix*modelViewMatrix*vec4(gr(b),1.);float n=.02*max(A.w,B.w)+1e-5;
     if(A.w<n&&B.w<n){gl_Position=vec4(2,2,2,1);return;}if(A.w<n)A=mix(A,B,(n-A.w)/(B.w-A.w));if(B.w<n)B=mix(B,A,(n-B.w)/(A.w-B.w));
     vec2 s=A.xy/A.w*res*.5,e=B.xy/B.w*res*.5,d=e-s;float L=length(d);d=L>1e-4?d/L:vec2(1,0);float w=uW*k,hw=max(w,1.)*.5+.8;vec4 q=mix(A,B,position.x);
     vec2 p=mix(s,e,position.x)+vec2(-d.y,d.x)*position.y*hw;gl_Position=vec4(p/(res*.5)*q.w,q.z-uBias*q.w,q.w);vL=mix(a,b,position.x);vE=position.y*hw;vH=max(w,1.)*.5;vK=min(w,1.);vD=q.w;}`,
    fragmentShader: NOISE + LIFE + `uniform vec3 uCol,uHot;uniform float uA;uniform vec2 uFar;varying float vE,vH,vK,vD;
    void main(){float g;float l=life(g);float a=clamp(vH+.5-abs(vE),0.,1.)*vK*uA*l*(1.-smoothstep(uFar.x,uFar.y,vD));if(a<.003)discard;gl_FragColor=vec4(mix(uCol,uHot*1.7,clamp(g,0.,1.))*a*(1.+g),a);}` });
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.u = m.uniforms; return mesh;
}
export function solid(pos, kind, o = {}) {            // kind: (material id, aux) per vertex
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3)); g.setAttribute('kind', new THREE.BufferAttribute(new Float32Array(kind), 2));
  const m = new THREE.ShaderMaterial({ side: THREE.DoubleSide, transparent: !!o.clear, depthWrite: !o.clear, blending: o.clear ? THREE.AdditiveBlending : THREE.NormalBlending, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1,
    uniforms: { uCol: { value: new THREE.Vector3(...(o.col ?? C.teal)) }, uHot: { value: new THREE.Vector3(...C.red) }, uA: { value: 1 }, uReal: { value: 0 }, uScan: { value: 1e9 }, uBase: { value: 0 }, uBurn: { value: 0 }, uGhost: { value: 0 }, uGrow: { value: 1e9 }, uFar: { value: new THREE.Vector2(1e9, 2e9) }, uLit: { value: 1 } },
    vertexShader: `attribute vec2 kind;varying vec3 vL,vW;varying vec2 vK;varying float vD;uniform float uGrow;void main(){vec3 p=position;p.y*=clamp((uGrow-length(p.xz))/160.,0.,1.);vL=position;vK=kind;vec4 w=modelMatrix*vec4(p,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;vD=gl_Position.w;}`,
    fragmentShader: NOISE + LIFE + `uniform vec3 uCol,uHot;uniform float uA,uReal,uLit;uniform vec2 uFar;varying vec3 vW;varying vec2 vK;varying float vD;
    vec3 lamp(vec3 p,vec3 n,vec3 q){vec3 d=q-p;float r=length(d);return vec3(1.,.64,.31)*pow(max(dot(n,d/r)*.9+.1,0.),1.4)*(1./(1.+r*r*.0032));}
    void main(){float g;float l=life(g);if(l<.5)discard;vec3 n=normalize(cross(dFdx(vW),dFdy(vW)));vec3 v=normalize(cameraPosition-vW);if(dot(n,v)<0.)n=-n;
     float k=floor(vK.x+.5),lam=max(dot(n,normalize(vec3(.45,.75,.55))),0.),fr=pow(1.-max(dot(n,v),0.),3.);
     vec3 t=vec3(.007,.020,.025)+uCol*(lam*lam*.105+fr*.07+(k==1.?.010:0.));if(k==4.)t=uHot*(.35+.65*lam+fr*.5);
     vec3 al=k==0.?vec3(.25,.155,.095):k==1.?vec3(.135,.137,.140):k==2.?vec3(.42,.33,.235):k==3.?vec3(.23,.24,.19):k==4.?vec3(.5,.3,.17):k==6.?vec3(.13,.075,.05):vec3(.32,.32,.31);
     if(k==1.&&vK.y<90.){float s=abs(fract(vK.y/.4)-.5)*2.;al*=.55+.75*smoothstep(.2,.8,1.-s);}if(k==0.)al*=.8+.4*n3(vL*vec3(3.,14.,3.));
     vec3 L=vec3(0);for(int i=0;i<4;i++){float a=float(i)*1.5708+.7854;L+=lamp(vW,n,vec3(cos(a)*21.,2.,sin(a)*21.));L+=.42*lamp(vW,n,vec3(cos(a)*13.,vL.y+uBase-5.,sin(a)*13.));}
     float un=smoothstep(.1,-.8,n.y);vec3 r=al*(L*(3.1+4.6*un)*uLit+vec3(.085,.10,.14)*(.5+.6*max(n.y,0.))+vec3(.36,.40,.50)*lam*lam*.9)+vec3(.12,.14,.18)*fr*.35*step(.5,k)*step(k,1.5);r=r*1.5/(1.+r*.95);
     vec3 c=mix(t,r,uReal)+uHot*g*1.5;c=mix(c,vec3(.012,.030,.036),smoothstep(uFar.x,uFar.y,vD));gl_FragColor=vec4(c*(${o.clear ? 'uA' : '1.'}),uA);}` });
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.u = m.uniforms; return mesh;
}
export const partMeshes = (P, o = {}) => { const g = new THREE.Group(), k = []; for (let i = 0; i < P.k.length; i++) k.push(P.k[i]); g.s = solid(P.p, k, o); g.l = lines(P.l, o); g.add(g.s, g.l); g.each = (f) => { f(g.s.u); f(g.l.u); }; return g; };

export async function terrain(url, meta, enu, n, o) {
  const im = new Image(); im.src = url; await im.decode(); const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0); const d = x.getImageData(0, 0, c.width, c.height).data;
  const N = c.width * c.height, a = new Float32Array(N * 2); for (let i = 0; i < N; i++) { a[2 * i] = (d[4 * i] * 256 + d[4 * i + 1]) / 16 - 100; a[2 * i + 1] = d[4 * i + 2] / 255; }
  const tex = new THREE.DataTexture(a, c.width, c.height, THREE.RGFormat, THREE.FloatType); tex.magFilter = tex.minFilter = THREE.LinearFilter; tex.needsUpdate = true;
  const pos = [], uv = [], ix = [], Hh = (i, j) => a[2 * (Math.min(c.height - 1, Math.round(j * (c.height - 1))) * c.width + Math.min(c.width - 1, Math.round(i * (c.width - 1))))];
  for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) { const lon = meta.w + (meta.e - meta.w) * i / n, lat = meta.n + (meta.s - meta.n) * j / n; pos.push(...enu(lon, lat, Math.max(0, Hh(i / n, j / n)) / 1000 * o.ex)); uv.push(i / n, j / n); if (i < n && j < n) { const k = j * (n + 1) + i; ix.push(k, k + n + 1, k + 1, k + 1, k + n + 1, k + n + 2); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ix);
  const m = new THREE.ShaderMaterial({ transparent: true, uniforms: { t: { value: tex }, px: { value: new THREE.Vector2(1 / c.width, 1 / c.height) }, cell: { value: o.cell }, cint: { value: o.cint }, uA: { value: 0 }, sea: { value: o.sea ? 1 : 0 }, rad: { value: o.rad } },
    vertexShader: 'varying vec2 vU;varying vec3 vP;void main(){vU=uv;vP=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `uniform sampler2D t;uniform vec2 px;uniform float cell,cint,uA,sea,rad;varying vec2 vU;varying vec3 vP;
    void main(){vec2 q=texture2D(t,vU).rg;float h=q.r;vec2 s=vec2(texture2D(t,vU+vec2(px.x,0.)).r-texture2D(t,vU-vec2(px.x,0.)).r,texture2D(t,vU+vec2(0.,px.y)).r-texture2D(t,vU-vec2(0.,px.y)).r)/cell;
     float sh=clamp(.34+(s.x*.75+s.y*.75)*1.5,0.,1.),el=clamp(h/(cint*9.),0.,1.);float f=h/cint,w=fwidth(f);float cl=(1.-smoothstep(0.,1.4,abs(fract(f-.5)-.5)/max(w,1e-4)))*step(.4,f)*(1.-smoothstep(.25,.7,w));
     vec2 c=fract(gl_FragCoord.xy/5.)-.5;float lum=(.10+.62*sh)*(.42+.58*sqrt(el));float ht=smoothstep(.0,.16,sqrt(lum)*.62-length(c));
     vec3 col=vec3(.17,.80,.72)*(lum*.34+ht*lum*1.0)+vec3(.45,1.,.92)*cl*.30;float wt=smoothstep(.35,.65,q.g);
     col=mix(col,sea>.5?vec3(.004,.016,.021):vec3(.02,.13,.17)*(.45+.55*step(.5,fract(gl_FragCoord.y/7.))),wt);
     float e=1.-smoothstep(rad*.62,rad,length(vP.xz));gl_FragColor=vec4(col,uA*e);}` });
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.u = m.uniforms; return mesh;
}
// ---- finish: scene + interface -> glow and blur pyramid -> a camera filming that monitor
export function finisher(renderer) {
  const rt = (w, h, s = 0) => new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: s, depthBuffer: s > 0, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
  const A = rt(W, H, 4), Cc = rt(W, H), P = [2, 4, 8, 16, 32].map((d) => [rt(W / d | 0, H / d | 0), rt(W / d | 0, H / d | 0)]);
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), sc = new THREE.Scene(); sc.add(quad); quad.frustumCulled = false;
  const V = 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', mat = (u, f) => new THREE.ShaderMaterial({ uniforms: u, vertexShader: V, fragmentShader: 'varying vec2 v;' + f, depthTest: false, depthWrite: false });
  const comp = mat({ a: { value: A.texture }, ui: { value: null }, dim: { value: 1 } }, 'uniform sampler2D a,ui;uniform float dim;void main(){vec4 u=texture2D(ui,v);gl_FragColor=vec4(texture2D(a,v).rgb*dim*(1.-u.a)+u.rgb,1.);}');
  const blur = mat({ a: { value: null }, d: { value: new THREE.Vector2() } }, 'uniform sampler2D a;uniform vec2 d;void main(){vec3 c=texture2D(a,v).rgb*.227;c+=(texture2D(a,v+d*1.385).rgb+texture2D(a,v-d*1.385).rgb)*.316;c+=(texture2D(a,v+d*3.231).rgb+texture2D(a,v-d*3.231).rgb)*.0703;gl_FragColor=vec4(c,1.);}');
  const fin = mat({ c0: { value: Cc.texture }, b1: { value: P[0][0].texture }, b2: { value: P[1][0].texture }, b3: { value: P[2][0].texture }, b4: { value: P[3][0].texture }, b5: { value: P[4][0].texture }, R: { value: new THREE.Matrix3() }, pose: { value: new THREE.Vector4(1, 0, 0, 0) }, fz: { value: 0 }, ap: { value: 0 }, led: { value: 0 }, t: { value: 0 }, gl: { value: 0 }, bloom: { value: 1 }, fade: { value: 1 } },
    `uniform sampler2D c0,b1,b2,b3,b4,b5;uniform mat3 R;uniform vec4 pose;uniform float fz,ap,led,t,gl,bloom,fade;
    float hs(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
    vec3 S(vec2 u,float r){vec3 a=texture2D(c0,u).rgb,b=texture2D(b1,u).rgb;if(r<3.)return mix(a,b,r/3.);vec3 c=texture2D(b2,u).rgb;if(r<7.)return mix(b,c,(r-3.)/4.);vec3 d=texture2D(b3,u).rgb;if(r<16.)return mix(c,d,(r-7.)/9.);vec3 e=texture2D(b4,u).rgb;return mix(d,e,clamp((r-16.)/20.,0.,1.));}
    void main(){vec2 p=(v*2.-1.)*vec2(.5625,1.);const float f=3.4;vec3 rd=vec3(p,-f),n=R*vec3(0,0,1);float s=-f*n.z/dot(rd,n);vec3 hit=vec3(0,0,f)+rd*s,l=transpose(R)*hit;
     float c=cos(pose.w),q=sin(pose.w);vec2 m=mat2(c,-q,q,c)*l.xy/pose.x+pose.yz;vec2 u=m/vec2(1.125,2.)+.5;
     if(gl>0.){float b=floor(u.y*34.+floor(t*30.)*7.);float g=hs(vec2(b,floor(t*30.)));u.x+=(g-.5)*step(.62,hs(vec2(b*1.7,floor(t*30.)+3.)))*gl*.22;}
     float r=abs(hit.z-fz)*ap*pose.x;vec2 px=1./vec2(1080.,1920.);vec2 cu=u;float cell=0.;
     if(led>0.){vec2 G=vec2(360.,640.);vec2 k=u*G,ce=(floor(k)+.5)/G;cell=led*(1.-smoothstep(1.,9.,r));cu=mix(u,ce,cell);}
     vec2 ca=(v-.5)*(.0011+.004*gl);vec3 col=vec3(S(cu+ca,r).r,S(cu,r).g,S(cu-ca,r).b);
     if(cell>0.){vec2 k=fract(u*vec2(360.,640.));float sx=k.x*3.;vec3 sub=vec3(smoothstep(.5,.2,abs(sx-.5)),smoothstep(.5,.2,abs(sx-1.5)),smoothstep(.5,.2,abs(sx-2.5)));float ro=smoothstep(.5,.34,abs(k.y-.5));col=mix(col,col*(sub*2.1+.18)*ro*1.25,cell);}
     vec3 glow=max(texture2D(b2,u).rgb-.05,0.)*.34+max(texture2D(b3,u).rgb-.04,0.)*.42+max(texture2D(b4,u).rgb-.03,0.)*.40+max(texture2D(b5,u).rgb-.02,0.)*.34;col+=glow*bloom;
     col*=.965+.035*sin(u.y*1920.*1.5708);vec2 e=smoothstep(vec2(0.),vec2(.004,.0022),u)*smoothstep(vec2(0.),vec2(.004,.0022),1.-u);col*=e.x*e.y;
     col=col/(1.+max(max(col.r,max(col.g,col.b))-.82,0.)*.75);
     col*=1.-.42*smoothstep(.45,1.12,length((v-.5)*vec2(1.15,1.45)));col+=(hs(v*731.+t)-.5)*.022;gl_FragColor=vec4(max(col,0.)*fade,1.);}`);
  const acc = rt(W, H), one = rt(W, H), add = mat({ a: { value: one.texture }, k: { value: 1 } }, 'uniform sampler2D a;uniform float k;void main(){gl_FragColor=vec4(texture2D(a,v).rgb*k,1.);}'), show = mat({ a: { value: acc.texture } }, 'uniform sampler2D a;void main(){gl_FragColor=vec4(texture2D(a,v).rgb,1.);}'); add.blending = THREE.CustomBlending; add.blendSrc = add.blendDst = THREE.OneFactor; add.transparent = true;
  const pass = (m, to) => { quad.material = m; renderer.setRenderTarget(to); renderer.render(sc, cam); };
  return { target: A, begin() { renderer.setRenderTarget(acc); renderer.setClearColor(0, 1); renderer.clear(); }, end() { pass(show, null); }, run(o, weight = 1) {
    comp.uniforms.ui.value = o.ui; comp.uniforms.dim.value = o.dim ?? 1; pass(comp, Cc); let src = Cc;
    for (const [a, b] of P) { blur.uniforms.a.value = src.texture; blur.uniforms.d.value.set(1 / a.width, 0); pass(blur, b); blur.uniforms.a.value = b.texture; blur.uniforms.d.value.set(0, 1 / a.height); pass(blur, a); src = a; }
    const m = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(o.rx || 0, o.ry || 0, 0, 'YXZ')), u = fin.uniforms, z = o.zoom ?? 1; u.R.value.setFromMatrix4(m);
    u.pose.value.set(z, ((o.cx ?? 540) / 1080 - .5) * 1.125, (.5 - (o.cy ?? 960) / 1920) * 2, o.rz || 0); const f = new THREE.Vector3((((o.fx ?? o.cx ?? 540) - (o.cx ?? 540)) / 1080) * 1.125 * z, ((o.cy ?? 960) - (o.fy ?? o.cy ?? 960)) / 1920 * 2 * z, 0).applyMatrix4(m);
    u.fz.value = f.z; u.ap.value = o.ap ?? 0; u.led.value = o.led ?? 0; u.t.value = o.t; u.gl.value = o.glitch ?? 0; u.bloom.value = o.bloom ?? 1; u.fade.value = o.fade ?? 1; pass(fin, one); add.uniforms.k.value = weight; pass(add, acc);
  } };
}
