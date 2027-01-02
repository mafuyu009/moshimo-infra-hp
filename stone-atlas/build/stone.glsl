#version 300 es
precision highp float; precision highp int; precision highp sampler2DShadow;
const float TAU = 6.2831853;
vec3 h3(ivec2 p, int s){ uvec3 v = uvec3(ivec3(p, s)) * 1664525u + 1013904223u; v.x += v.y*v.z; v.y += v.z*v.x; v.z += v.x*v.y; v ^= v >> 16u; v.x += v.y*v.z; v.y += v.z*v.x; v.z += v.x*v.y; return vec3(v) * (1./4294967295.); }
vec3 noised(vec2 x, int s){ vec2 i = floor(x), f = x - i; ivec2 p = ivec2(i); vec2 u = f*f*f*(f*(f*6.-15.)+10.), du = 30.*f*f*(f*(f-2.)+1.); float a = h3(p,s).x, b = h3(p+ivec2(1,0),s).x, c = h3(p+ivec2(0,1),s).x, d = h3(p+ivec2(1,1),s).x; float k1 = b-a, k2 = c-a, k4 = a-b-c+d; return vec3(a+k1*u.x+k2*u.y+k4*u.x*u.y-.5, du*vec2(k1+k4*u.y, k2+k4*u.x)); }
const mat2 RT = mat2(.8,.6,-.6,.8);
vec3 fbm(vec2 p, float f, int n, int s, float px){      // value and slope; octaves finer than a pixel fade out
  vec3 r = vec3(0.); float a = .5; mat2 m = mat2(f,0.,0.,f); for (int i = 0; i < n; i++) { float w = 1. - smoothstep(.22, .6, f*px); if (w <= 0.) break; vec3 k = noised(m*p, s+i); r += a*w*vec3(k.x, transpose(m)*k.yz); m = RT*m*2.03; f *= 2.03; a *= .5; } return r; }
// relief whose grain stays fixed to the stone but always suits the zoom: lo and hi are features per picture width
vec3 skin(vec2 q, float w, float lo, float hi, int s){ vec3 r = vec3(0.); float n0 = floor(log2(lo*.6/w)); for (int i = 0; i < 9; i++) { float n = n0 + float(i), f = exp2(n), rel = f*w, k = smoothstep(lo*.6, lo*1.2, rel)*(1. - smoothstep(hi*.7, hi*1.4, rel)); if (rel > hi*1.4) break; if (k <= 0.) continue; float a = n*2.4, c = cos(a), b = sin(a); mat2 m = mat2(c,b,-b,c); vec3 g = noised(m*q*f + n*17.3, s + int(n)); r += k*vec3(g.x*lo/rel, transpose(m)*g.yz); } return r; }
vec3 crease(vec2 q, float w, float lo, float hi, int s){ vec3 r = vec3(0.); float n0 = floor(log2(lo*.6/w)); for (int i = 0; i < 9; i++) { float n = n0 + float(i), f = exp2(n), rel = f*w, k = smoothstep(lo*.6, lo*1.2, rel)*(1. - smoothstep(hi*.7, hi*1.4, rel)); if (rel > hi*1.4) break; if (k <= 0.) continue; float a = n*2.4, c = cos(a), b = sin(a); mat2 m = mat2(c,b,-b,c); vec3 g = noised(m*q*f + n*17.3, s + int(n)); float e = sqrt(g.x*g.x + .0025), d = g.x/e; r += k*vec3((.22 - e)*lo/rel, -d*(transpose(m)*g.yz)); } return r; }
struct Cell { ivec2 id; float d; vec2 n; float e; vec2 l; };   // nearest cell, distance to its border, border direction, random value of that border, place within the cell
Cell cells(vec2 p, mat2 A, int s){ vec2 q = A*p, i = floor(q), f = q - i; ivec2 b = ivec2(i), mg = ivec2(0); vec2 mr = vec2(0.); float md = 9.;
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { ivec2 c = ivec2(x,y); vec2 r = vec2(c) + .12 + .76*h3(b+c,s).xy - f; float d = dot(r,r); if (d < md) { md = d; mr = r; mg = c; } }
  md = 9.; vec2 mn = vec2(1.,0.); ivec2 other = mg; for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) { ivec2 c = mg + ivec2(x,y); if ((x == 0 && y == 0) || abs(x*y) == 4) continue; vec2 r = vec2(c) + .12 + .76*h3(b+c,s).xy - f, k = r - mr; float l = length(k); float d = dot(.5*(mr+r), k/l); if (d < md) { md = d; mn = k/l; other = c; } }
  vec2 g = transpose(A)*mn; float L = length(g); Cell c; c.id = b + mg; c.d = md/L; c.n = g/L; ivec2 a1 = b+mg, a2 = b+other; c.e = h3(a1+a2, s+77).x; c.l = -mr; return c; }
Cell grains(vec2 p, mat2 A, int s){ vec2 q = A*p, i = floor(q), f = q - i; ivec2 b = ivec2(i); float d1 = 9., d2 = 9.; Cell c; c.e = 0.; c.n = vec2(0.); for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { ivec2 k = ivec2(x,y); vec2 v = vec2(k) + .08 + .84*h3(b+k,s).xy - f; float d = length(v); if (d < d1) { d2 = d1; d1 = d; c.id = b + k; c.l = -v; } else d2 = min(d2, d); } c.d = (d2 - d1)*.5; return c; }
mat2 grain(float ang, float across, float along){ float c = cos(ang), s = sin(ang); return mat2(s/across, c/along, -c/across, s/along); }      // cells stretched along a direction
float band(float r, float lo, float hi){ return smoothstep(lo*.55, lo, r) * (1. - smoothstep(hi, hi*1.9, r)); }
vec3 hue(float h){ h = fract(h); vec3 c[7] = vec3[7](vec3(.16,.10,.75), vec3(.04,.30,.95), vec3(.03,.56,.72), vec3(.08,.80,.44), vec3(.62,.86,.14), vec3(1.,.50,.08), vec3(.98,.16,.10)); float x = h*6.; int i = int(x); return mix(c[i], c[min(i+1,6)], smoothstep(0.,1.,fract(x))); }
// glints: single grains, each a tiny mirror with its own slope, so they spark one after another as the light goes by
float glints(vec2 q, float w, vec2 a, float px, int s){ float r = 0., n0 = ceil(log2(46./w)); for (int i = 0; i < 3; i++) { float n = n0 + float(i), f = exp2(n), x = log2(f*w/46.), k = smoothstep(0., .9, x)*(1. - smoothstep(1.3, 2.4, x)); if (k <= 0.) continue; float an = n*2.4, c = cos(an), b = sin(an); vec2 u = mat2(c,b,-b,c)*q*f + n*9.7, id = floor(u); vec3 h = h3(ivec2(id), s + int(n)), g = h3(ivec2(id), s + 40 + int(n)); if (h.z < .35) continue;
  float d = length(u - id - .2 - .6*h.xy)/f/px; vec2 e = (g.xy - .5)*1.9 + a; r += k*exp(-dot(e,e)*26.)*exp(-d*d/(1.2 + 3.*g.z*g.z))*(.5 + g.z); } return r; }

// Everything in the film is a piece of stone; this colours one point of one piece.
uniform vec2 R; uniform vec3 eye, look, right, up; uniform vec4 lens;      // lens: picture width, focal length, focus depth, blur
uniform vec4 run[2]; uniform vec4 sun; uniform vec3 sunC; uniform mat4 sunM; uniform sampler2DShadow shade; uniform float now, fire, joint, hot, weight, alpha, landW; uniform sampler2D land;
in vec3 vP, vRest, vN, vRN; in float vE, vClick, vFree, vSort; flat in vec4 vSeed; flat in vec3 vTint; out vec4 o;      // vTint: kind, hue, glow
float coast(vec2 p){ return texture(land, vec2(p.x, -p.y)/landW + .5).r; }
float lightAt(vec3 P, vec3 N){ if (sun.w <= 0.) return 1.; vec4 q = sunM*vec4(P + N*.0012, 1.); vec3 c = q.xyz*.5 + .5; if (any(lessThan(c, vec3(0.))) || any(greaterThan(c, vec3(1.)))) return 1.; float r = 0.; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) r += texture(shade, vec3(c.xy + vec2(x,y)*1.1/1536., c.z - .0016)); return r/9.; }
void main(){
  float w = lens.x; vec3 N = normalize(vN), V = normalize(eye - vP); if (dot(N, V) < 0.) N = -N; float NV = max(dot(N, V), .02), depth = dot(vP - eye, look), px = depth/lens.y/R.x/max(NV, .38); int kind = int(vTint.x + .5); bool flat_ = vRN.z > .6, gem = kind == 9, rich = (kind < 2 && flat_) || gem;
  vec2 tg = normalize(vec2(-vRN.y, vRN.x) + 1e-5), p = flat_ ? vRest.xy : vec2(dot(vRest.xy, tg), vRest.z) + vSeed.xy*4.; if (gem) { flat_ = false; p = vRest.xz*.8 + vec2(.31,.17); } else if (kind > 1) p += vSeed.yz*3.;
  // light running over the stone
  vec2 sc = vec2(dot(vP - eye - look*depth, right), dot(vP - eye - look*depth, up))*lens.y/depth, aim[2]; float near_[2], wash = 0., pulse = 0.; vec2 turn = vec2(0.);
  for (int i = 0; i < 2; i++) { float h = dot(sc, run[i].xy) - run[i].z; aim[i] = run[i].xy*h*(i == 0 ? 2.5 : 1.7); near_[i] = run[i].w; wash += run[i].w*exp(-h*h*(i == 0 ? 11. : 5.)); pulse += run[i].w*exp(-pow((h - .10)/.085, 2.)); turn -= run[i].xy*run[i].w*tanh(h*1.6)*.75; }
  float far = smoothstep(.12, .9, w), line = 0., crack = 0., near = 0., plate = vSeed.x - .5, cloud = 0., mott = 0., frost = 0.; vec2 bump = vec2(0.), q = p, micro; vec3 m0, sky = vec3(.38,.67,.61);
  if (rich) {
    vec2 warp = vec2(fbm(p, 11., 3, 11, px).x, fbm(p, 11., 3, 15, px).x)*.030 + vec2(fbm(p, 70., 3, 31, px).x, fbm(p, 70., 3, 35, px).x)*.0052 + vec2(skin(p, w, 14., 420., 37).x, skin(p, w, 14., 420., 139).x)*w*.020; q = p + warp;
    float ang = -1.02, pw = 0., size[4] = float[4](.165, .060, .0215, .0092); plate = 0.;
    for (int i = 0; i < 4; i++) { float r = size[i]/w, k = band(r, i == 0 ? .05 : .060, i == 0 ? 9. : 1.6); if (k < .01) continue;
      Cell c = cells(q + float(i)*3.1, grain(ang + (i == 3 ? 1.15 : i == 1 ? .22 : 0.), size[i], size[i]*(i == 3 ? 1.9 : 3.4)), 100+i*10); vec3 h = h3(c.id, 300+i);
      float show = i == 3 ? smoothstep(.50, .72, c.e) : smoothstep(.06, .30, c.e), wd = (i == 0 ? 1.9 : i == 1 ? 1.6 : i == 2 ? 1.25 : .85)*(.55 + .8*c.e), x = c.d/px, breakup = .55 + .9*fbm(p, 260., 2, 91, px).x + .45*c.e;
      line = max(line, k*show*(1. - smoothstep(wd*.4, wd*1.35, x))*clamp(breakup,0.,1.)); crack += k*show*exp(-x/(3. + 5.*c.e))*.5; near += k*show*c.e*exp(-c.d/(w*(.008 + .030*h.y)));
      float lr = log(r/.25), a = exp(-lr*lr*.55)*(i == 3 ? .5 : 1.); plate += a*k*(h.x - .5); pw += a*k; bump += a*k*(h.yz - .5)*(h.x > .5 ? 1. : .5); }
    plate /= max(pw, .5); bump /= max(pw, .5); cloud = fbm(q, 16., 5, 61, px).x; mott = skin(q, w, 7., 120., 1065).x;
    float flake = skin(q*mat2(.75,.66,-1.6,1.9), w, 38., 420., 741).x; frost = smoothstep(.02, .26, flake + .55*near - .42)*smoothstep(.10, .55, near)*.85;
    plate = mix(plate, vSeed.x - .5, .35*joint*float(kind == 1)); }
  float wr = kind > 1 ? w*.45 : w; m0 = crease(p, wr, 26., 110., 41); micro = m0.yz*.050 + (rich ? skin(p, w, 110., 420., 441).yz*.052 : vec2(0.));
  vec2 slope = bump*.95 + micro*(flat_ ? 1.25 : .8), lean = flat_ ? N.xy/max(N.z, .3) : vec2(0.); vec3 T = flat_ ? vec3(1,0,0) : vec3(tg, 0.), B = flat_ ? vec3(0,1,0) : vec3(0,0,1); vec3 n = normalize(N - T*slope.x - B*slope.y);
  float broad = 0., tight = 0., spark = 0.; for (int i = 0; i < 2; i++) { vec2 e = slope + aim[i] - lean*1.1; float q2 = dot(e, e), h = length(aim[i]); broad += near_[i]*exp(-q2*4.2); tight += near_[i]*exp(-q2*34.); float seen = near_[i]*exp(-h*h*1.6); if (seen > .02) spark += seen*glints(p, w, aim[i]*.8 + slope*.5 - lean, px, 1700); } if (rich && vFree < .5 && far < .95) spark += .55*(1. - far)*glints(p, w, .75*vec2(cos(now*11.), sin(now*11.)) + slope*.4, px, 2300);      // and a few always twinkle
  float lit = broad*.34 + tight*.34;
  float body = .40 + 1.75*plate + .22*cloud + .10*mott + .50*m0.x + .20*sc.y; vec3 base = mix(vec3(.017,.064,.072), vec3(.140,.345,.325), clamp(body,0.,1.)); base = mix(base, vec3(.15,.26,.20), .40*smoothstep(.55,1.1,body));
  // play of colour, a little below the skin: each grain answers one angle of light, so it flares and turns as the light runs through
  vec3 glow = vec3(0.); vec2 V2 = vec2(dot(V, right), dot(V, up)), deep = p - V2*w*.02; vec2 tilt = turn + sc*.34*vec2(-1.) + micro*.5 + N.xy*(flat_ ? 1.1 : .6); float gs = gem ? .034 : kind > 1 ? .05 : .15, lv = log(w*gs)/log(2.6), lf = floor(lv + .5); float own = gem ? 0. : kind > 1 ? .78 : vSort;
  for (int i = 0; i < (kind > 1 && !gem ? 2 : 3); i++) { float m = lf + float(i) - 1., sz = pow(2.6, m), r = sz/(w*gs), x = log(r)/log(2.6)/1.5; if (abs(x) >= 1.) continue; float k = 1. - x*x; k *= k; int sd = 500 + int(m)*7; vec2 u = deep/sz, j = deep + sz*(vec2(fbm(u, 1.1, 3, sd+3, px/sz).x, fbm(u, 1.1, 3, sd+4, px/sz).x)*.85 + vec2(fbm(u, 9., 3, sd+5, px/sz).x, fbm(u, 9., 3, sd+6, px/sz).x)*.14); float an = -1.0 + .55*mod(m, 3.);
    Cell c = grains(j, grain(an, sz*.8, sz*1.9), sd); vec3 h = h3(c.id, sd+1), h2 = h3(c.id, sd+2); vec2 nc = (h.xy - .5)*1.35; float th = h2.x*TAU; vec2 dir = vec2(cos(th), sin(th));
    vec2 dd = tilt - nc + c.l*(h.z*.9 + .25); float fl = max(exp(-dot(dd,dd)*mix(4.6, 2.7, max(far, vFree))), gem ? .30 : kind > 1 ? .45 : 0.)*(gem ? smoothstep(-.25, .22, c.d) : smoothstep(.005, .07, c.d));
    vec2 along = vec2(dot(u,dir), dot(u,vec2(-dir.y,dir.x))); float fib = fbm(vec2(along.x*.10, along.y), 22., 3, sd+9, px/sz).x + .6*fbm(vec2(along.x*.3, along.y), 5., 2, sd+10, px/sz).x; float hh = .10 + .44*h2.y + .46*pow(h2.z, 2.2)*step(.50, h2.y) + .13*(dd.x+dd.y) + .16*fib; hh = mix(hh, vTint.y + .20*(h2.y - .5) + .10*fib, own);
    if (gem) hh = fract(hh + .55*h2.x + .10*fib); glow += k*fl*hue(clamp(hh,0.,.999))*clamp(.80 + 1.05*fib, .1, 1.8)*(.55 + 1.1*h.z); }
  float veil = kind > 1 ? 1. : smoothstep(-.25, .28, skin(p, w, 1.7, 9., 1171).x*.9 + .55*fire - .30 + .16*far + .5*vFree); glow *= veil*fire*(1. - .6*frost)*(.55 + .9*clamp(.5 + plate, 0., 1.))*(.50 + 1.25*wash)*vTint.z; if (gem) glow *= 2.0; if (kind == 7) glow *= 2.1;
  if (!flat_ && kind < 2) { vec2 a = vec2(vRest.x + vRest.y*.7, vRest.z); float strat = fbm(vec2(a.x*.55, a.y*2.6), 70., 5, 1400, px).x; vec3 own_ = base, iron = mix(vec3(.030,.017,.013), vec3(.250,.118,.060), clamp(.45 + 1.5*strat + .10*sin(a.y*190. + strat*14. + a.x*6.), 0., 1.)); float seam = kind == 1 ? smoothstep(0., .07, .05 + .26*fbm(a, 17., 4, 1520, px).x - abs((a.y + .02)/.058 + .1 - .5*fbm(a, 22., 2, 1500, px).x)) : .75; base = mix(iron, own_, max(.3*float(kind == 0), .85*vFree)); glow *= mix(seam, 1., vFree)*1.5; }
  float metal = .5; if (kind == 4) base = vec3(.030,.115,.060)*(.6 + .9*vSeed.x); else if (kind == 5) base = vec3(.105,.058,.036)*(.7 + .6*vSeed.x); else if (kind == 6) { base = vec3(.34,.27,.19)*(.7 + .5*vSeed.x + .8*m0.x); glow *= .42; metal = .12; } else if (kind == 7) { base = vec3(.15,.215,.215); metal = .6; } else if (kind == 8) base = vec3(.006,.060,.070)*vTint.z; else if (kind == 3) { base *= .7; metal = 1.; } else if (gem) { base = mix(vec3(.010,.035,.055), base, .25); metal = 1.; }
  if (kind == 4) { glow *= .55; metal = .25; } if (kind == 5) { glow *= .25; metal = .25; }
  // light on the form
  float sh = lightAt(vP, N), dif = max(dot(n, sun.xyz), 0.)*sh*sun.w, lift = .55 + .45*n.z, floor_ = kind == 1 && !flat_ ? smoothstep(-.075, .0, vRest.z) : 1.; vec3 Rf = reflect(-V, n); float Fr = .04 + .96*pow(1. - NV, 5.);
  vec3 room = mix(vec3(.004,.016,.019), vec3(.10,.22,.21), smoothstep(-.2, 1., Rf.z)) + vec3(.75,1.,.95)*pow(max(dot(Rf, normalize(vec3(-.55,.35,.62))), 0.), 24.)*1.1 + sunC*pow(max(dot(Rf, sun.xyz), 0.), 60.)*2.6*sh*sun.w;
  vec3 col = base*(.66 + .55*wash)*mix(1., lift, sun.w)*floor_ + base*dif*sunC*1.9 + glow*(.66 + .58*far)*(1. - .35*sun.w + .75*dif)*mix(.6, 1., floor_) + (sky*broad*.40 + vec3(.80,1.,.92)*tight*.42)*(.55 + .55*clamp(.5 + plate, 0., 1.))*(1. - .62*far)*float(flat_ || kind > 1)*(kind == 7 ? .30 : kind > 3 ? .45 : 1.)*(1. - .40*sun.w);
  col *= 1. - .55*clamp(crack, 0., 1.)*(1. - line); col += frost*vec3(.10,.165,.15)*(.35 + 1.3*lit); col = mix(col, vec3(.36,.60,.55)*(.62 + lit), line*(.62 + .25*lit)*(1. - .30*far));
  col += line*pulse*vec3(.75,1.,.90)*(.85 - .35*far) + clamp(crack,0.,1.)*pulse*vec3(.10,.22,.20); col += spark*mix(vec3(.92,1.,.95), hue(vSeed.y*.0 + .5 + .4*sin(p.x*900.)), .25)*(1.9 - .6*far);      // light races along the cracks just ahead, grains spark behind it
  col += room*(Fr*.9 + .05*metal + (kind > 1 || vFree > .01 ? .30*metal : 0.))*mix(sun.w, 1., vFree);
  col += glow*vFree*.35;
  // joints between pieces
  float fw = max(fwidth(vE), 1e-4), gap = (1. - smoothstep(.0, 1.6*fw, vE)), rim = (1. - smoothstep(.04 + fw, .11 + 2.5*fw, vE))*(1. - gap); if (vE > .985 && !rich) { gap = 0.; rim = 0.; } float J = kind == 0 ? .5*vFree : kind == 1 ? joint*(.45 + .55*(1. - far)) : kind == 8 ? .35 : gem ? .10 + .8*vFree : 1.;
  col *= 1. - .55*gap*J; col += rim*J*(vec3(.16,.30,.27)*(.25 + .9*dif + .6*wash) + glow*.25);
  if (kind == 3 && !flat_) { vec2 c = vec2(p.x*330., vRest.z*250.), id = floor(c), f = abs(c - id - .5); vec3 h = h3(ivec2(id), 2100 + int(vSeed.x*900.)); float fine = clamp(1.6 - px*330., 0., 1.); col += step(.42, h.x)*(1. - smoothstep(.24, .34, f.x))*(1. - smoothstep(.20, .32, f.y))*fine*mix(vec3(1.,.66,.30), vec3(.55,1.,.90), step(.45, h.y))*(.35 + .75*h.z)*(1. - vFree); }
  if (kind == 0) { float e2 = vE*vE; col += (exp(-e2*2200.)*vec3(.75,1.,.90)*1.5 + exp(-e2*420.)*vec3(.06,.24,.20))*vClick*(1. - vFree); }
  if (kind > 0) col += vClick*(vec3(.30,.62,.55)*(.35 + 1.1*pow(1. - NV, 2.)) + glow*1.2 + rim*.8);
  if (kind == 8) col = col*(.35 + .5*vTint.z) + vec3(.004,.040,.042)*vTint.z*(1. + 2.*wash);
  o = vec4(max(col, 0.)*weight*alpha, clamp((depth - lens.z)/depth*lens.w, -1., 1.)*weight*alpha);
}
