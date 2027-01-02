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
uniform vec4 run[2]; uniform vec4 sun; uniform vec3 sunC; uniform mat4 sunM; uniform sampler2DShadow shade; uniform float now, fire, wide, snow, dawn, real, zoom, bevel; uniform sampler2D relief, picT, mask, trees; uniform float ebb; uniform vec3 eye0, look0, right0, up0; uniform float f0;      // the photo, and the spot it was taken from
in vec3 vP, vRest, vN, vRN; in float vE, vClick, vOre, vFly, vReal; flat in vec4 vSeed; flat in float vKind; out vec4 o;      // vOre: 0 the mountain's own stone, 1 pure mineral
const vec3 BODY[5] = vec3[5](vec3(.27,.36,.42), vec3(.010,.085,.058), vec3(.070,.036,.026), vec3(.150,.185,.036), vec3(.175,.145,.30)); const float HUE[5] = float[5](.155, .500, .870, .655, .012), FIRE[5] = float[5](.34, .50, .56, .36, .46), METAL[5] = float[5](.60, 1.05, 1.35, .90, 1.05);
float lightAt(vec3 P, vec3 N){ vec4 q = sunM*vec4(P + N*.0016, 1.); vec3 c = q.xyz*.5 + .5; if (any(lessThan(c, vec3(0.))) || any(greaterThan(c, vec3(1.)))) return 1.; float r = 0.; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) r += texture(shade, vec3(c.xy + vec2(x,y)*1.1/1536., c.z - .0018)); return r/9.; }
vec3 film(vec3 y){ vec3 a = 1. - .52*y; return (sqrt(a*a + .64*y) - a)/.32; }      // undoes the picture's tone curve, so the photo comes out as it was
float hgt(vec2 p){ return texture(relief, vec2(p.x, -p.y)/wide + .5).r; }
uniform float lake;
void main(){
  if (vP.z < lake) discard;
  float w = lens.x; vec3 N = normalize(vN), V = normalize(eye - vP); if (dot(N, V) < 0.) N = -N; float NV = max(dot(N, V), .02), depth = dot(vP - eye, look), px = depth/lens.y/R.x/max(NV, .38); int kind = int(vKind + .5); bool top = vRN.z > .35; float ore = vOre, rock = 1. - ore;
  vec2 tg = normalize(vec2(-vRN.y, vRN.x) + 1e-5), p = top ? vRest.xy : vec2(dot(vRest.xy, tg), vRest.z) + vSeed.xy*4.;
  // light running over the stone
  vec2 sc = vec2(dot(vP - eye - look*depth, right), dot(vP - eye - look*depth, up))*lens.y/depth, aim[2]; float near_[2], wash = 0., pulse = 0.; vec2 turn = vec2(0.);
  for (int i = 0; i < 2; i++) { float h = dot(sc, run[i].xy) - run[i].z; aim[i] = run[i].xy*h*(i == 0 ? 2.5 : 1.7); near_[i] = run[i].w; wash += run[i].w*exp(-h*h*(i == 0 ? 11. : 5.)); pulse += run[i].w*exp(-pow((h - .10)/.085, 2.)); turn -= run[i].xy*run[i].w*tanh(h*1.6)*.75; }
  float far = smoothstep(.12, .9, w), line = 0., crack = 0., plate = vSeed.x - .5, cloud = 0., white = 0., gully = 0.; vec2 bump = vec2(0.); vec3 rn = N;
  if (top && rock > 0.) {
    vec2 warp = vec2(fbm(p, 11., 3, 11, px).x, fbm(p, 11., 3, 15, px).x)*.030 + vec2(fbm(p, 70., 3, 31, px).x, fbm(p, 70., 3, 35, px).x)*.0052, q = p + warp; float ang = -1.02, pw = 0., size[3] = float[3](.165, .060, .0215); plate = 0.;
    for (int i = 0; i < 3; i++) { float r = size[i]/w, k = band(r, i == 0 ? .05 : .060, i == 0 ? 9. : 1.6); if (k < .01) continue;
      Cell c = cells(q + float(i)*3.1, grain(ang + (i == 1 ? .22 : 0.), size[i], size[i]*3.4), 100+i*10); vec3 h = h3(c.id, 300+i);
      float show = smoothstep(.06, .30, c.e), wd = (i == 0 ? 1.9 : i == 1 ? 1.6 : 1.25)*(.55 + .8*c.e), x = c.d/px, breakup = .55 + .9*fbm(p, 260., 2, 91, px).x + .45*c.e;
      line = max(line, k*show*(1. - smoothstep(wd*.4, wd*1.35, x))*clamp(breakup,0.,1.)); crack += k*show*exp(-x/(3. + 5.*c.e))*.5; float lr = log(r/.25), a = exp(-lr*lr*.55); plate += a*k*(h.x - .5); pw += a*k; bump += a*k*(h.yz - .5)*(h.x > .5 ? 1. : .5); }
    plate /= max(pw, .5); bump /= max(pw, .5); cloud = fbm(q, 16., 5, 61, px).x; plate = mix(plate, vSeed.x - .5, .45);
    float e = .0022, z0 = hgt(p); vec2 gr = vec2(hgt(p + vec2(e,0)) - hgt(p - vec2(e,0)), hgt(p + vec2(0,e)) - hgt(p - vec2(0,e)))/(2.*e); gully = (hgt(p + vec2(.006,0)) + hgt(p - vec2(.006,0)) + hgt(p + vec2(0,.006)) + hgt(p - vec2(0,.006)) - 4.*z0)*90.;
    rn = normalize(vec3(-gr*1.45, 1.)); rn = normalize(mix(N, rn, .85*rock*(1. - vFly)));
    float lace = fbm(p, 34., 4, 2210, px).x, fine = fbm(p, 210., 3, 2230, px).x, edge = .112 + .050*lace + .022*fine - .024*clamp(gully, -1., 1.); white = smoothstep(-.005, .009, vRest.z - edge)*snow*rock; }
  float wr = mix(w, w*.45, ore); vec3 m0 = crease(p, wr, 26., 110., 41); vec2 micro = m0.yz*.050 + skin(p, w, 110., 420., 441).yz*.040; float calm = 1. - .72*white;
  vec2 slope = (bump*.95*rock + micro*mix(.8, 1.25, float(top)))*calm; vec3 T = top ? vec3(1,0,0) : vec3(tg, 0.), B = top ? vec3(0,1,0) : vec3(0,0,1); vec3 n = normalize(rn - T*slope.x*.8 - B*slope.y*.8);
  if (bevel > 0.) { vec3 a = dFdx(vP), b = dFdy(vP); float k = dot(N, cross(a, b)); vec3 G = (cross(b, N)*dFdx(vE) + cross(N, a)*dFdy(vE))/(abs(k) < 1e-12 ? 1e-12 : k); float l = length(G); if (l > 1e-6) n = normalize(n - G/l*.75*bevel*(1. - smoothstep(0., .20, vE))*mix(.5, 1., ore)); }      // worn edges that catch the light
  float broad = 0., tight = 0., spark = 0.; for (int i = 0; i < 2; i++) { vec2 e = slope + aim[i] - ore*(vSeed.yz - .5)*.9; float q2 = dot(e, e), h = length(aim[i]); broad += near_[i]*exp(-q2*4.2); tight += near_[i]*exp(-q2*34.); float seen = near_[i]*exp(-h*h*1.6); if (seen > .02) spark += seen*glints(p, w, aim[i]*.8 + slope*.5, px, 1700); } if (rock > .5) spark += (.30 + .40*white)*glints(p, w, .75*vec2(cos(now*11.), sin(now*11.)) + slope*.4, px, 2300);
  float lit = broad*.34 + tight*.34, body = .38 + .95*plate + .95*cloud + .50*m0.x - .30*clamp(gully, -1., 1.); vec3 base = mix(vec3(.007,.030,.040), vec3(.070,.190,.200), clamp(body,0.,1.)); base = mix(base, vec3(.13,.21,.18), .40*smoothstep(.55,1.1,body)); float metal = .5;
  // play of colour a little below the skin: each grain answers one angle of light; as pure mineral it keeps to its own hue
  vec3 glow = vec3(0.); vec2 V2 = vec2(dot(V, right), dot(V, up)), deep = p - V2*w*.02, tilt = turn - sc*.34 + micro*.5 + N.xy*mix(.35, .9, ore); float gs = mix(.10, .045, ore), lv = log(w*gs)/log(2.6), lf = floor(lv + .5);
  for (int i = 0; i < 3; i++) { float m = lf + float(i) - 1., sz = pow(2.6, m), r = sz/(w*gs), x = log(r)/log(2.6)/1.5; if (abs(x) >= 1.) continue; float k = 1. - x*x; k *= k; int sd = 500 + int(m)*7; vec2 u = deep/sz, j = deep + sz*(vec2(fbm(u, 1.1, 3, sd+3, px/sz).x, fbm(u, 1.1, 3, sd+4, px/sz).x)*.85 + vec2(fbm(u, 9., 3, sd+5, px/sz).x, fbm(u, 9., 3, sd+6, px/sz).x)*.14); float an = -1.0 + .55*mod(m, 3.);
    Cell c = grains(j, grain(an, sz*.8, sz*1.9), sd); vec3 h = h3(c.id, sd+1), h2 = h3(c.id, sd+2); vec2 nc = (h.xy - .5)*1.35; float th = h2.x*TAU; vec2 dir = vec2(cos(th), sin(th)), dd = tilt - nc + c.l*(h.z*.9 + .25); float fl = max(exp(-dot(dd,dd)*mix(4.6, 2.7, max(far, ore))), .42*ore)*smoothstep(.005, .07, c.d);
    vec2 along = vec2(dot(u,dir), dot(u,vec2(-dir.y,dir.x))); float fib = fbm(vec2(along.x*.10, along.y), 22., 3, sd+9, px/sz).x + .6*fbm(vec2(along.x*.3, along.y), 5., 2, sd+10, px/sz).x, hh = .10 + .44*h2.y + .46*pow(h2.z, 2.2)*step(.50, h2.y) + .13*(dd.x+dd.y) + .16*fib; hh = mix(hh, HUE[kind] + .07*(h2.y - .5) + .04*fib, smoothstep(.2, .7, ore));
    glow += k*fl*hue(clamp(hh,0.,.999))*clamp(.80 + 1.05*fib, .1, 1.8)*(.55 + 1.1*h.z); }
  float veil = mix(smoothstep(-.20, .30, fbm(vRest.xy, 3.1, 4, 1171, px).x + .30*cloud + .30*fire - .22), 1., ore); glow *= veil*mix(fire, 1., ore)*(.55 + .9*clamp(.5 + plate, 0., 1.))*(.50 + 1.25*wash)*mix(1., FIRE[kind], ore)*(1. - .92*white);
  if (!top && rock > 0.) { vec2 a = vec2(vRest.x + vRest.y*.7, vRest.z); float strat = fbm(vec2(a.x*.55, a.y*2.6), 70., 5, 1400, px).x; base = mix(base, mix(vec3(.018,.019,.020), vec3(.150,.100,.070), clamp(.40 + 1.5*strat + .10*sin(a.y*190. + strat*14. + a.x*6.), 0., 1.)), rock*.9); glow *= mix(1., .55, rock); }
  base = mix(base, vec3(.50,.60,.66)*(.88 + .22*cloud + .05*plate - .16*clamp(gully, -1., 1.)), white); metal = mix(metal, .15, white); base = mix(base, BODY[kind]*(.62 + .75*vSeed.y + .9*m0.x), ore); metal = mix(metal, METAL[kind], ore);
  // light on the form
  float sh = lightAt(vP, N), dif = max(dot(n, sun.xyz), 0.)*sh*sun.w, lift = .50 + .50*n.z; vec3 Rf = reflect(-V, n); float Fr = .04 + .96*pow(1. - NV, 5.);
  vec3 room = mix(vec3(.004,.016,.019), mix(vec3(.10,.22,.21), vec3(.34,.20,.14), dawn*.6), smoothstep(-.2, 1., Rf.z)) + vec3(.75,1.,.95)*pow(max(dot(Rf, normalize(vec3(-.55,-.35,.62))), 0.), 24.)*1.1 + sunC*pow(max(dot(Rf, sun.xyz), 0.), 60.)*1.6*sh*sun.w;
  vec3 col = base*(.50 + .50*wash)*lift*mix(1., .34, white)*mix(vec3(1.), vec3(1.10,.92,.88), dawn) + base*dif*sunC*mix(2.0, 1.0, white) + glow*(.66 + .58*far)*(.70 + .75*dif) + (vec3(.38,.67,.61)*broad*.30 + vec3(.80,1.,.92)*tight*.34)*(.55 + .55*clamp(.5 + plate, 0., 1.))*(1. - .50*far)*mix(float(top), .55, ore);
  col *= 1. - .50*clamp(crack, 0., 1.)*(1. - line)*rock*(1. - .6*white); col = mix(col, vec3(.36,.60,.55)*(.50 + lit), line*(.42 + .25*lit)*(1. - .45*far)*rock*(1. - .85*white)); col += (line*pulse*vec3(.75,1.,.90)*(.85 - .35*far) + clamp(crack,0.,1.)*pulse*vec3(.10,.22,.20))*rock*(1. - .7*white); col += spark*vec3(.90,1.,.95)*(1.5 - .6*far);
  col += room*(Fr*.9 + .05*metal + .30*metal*ore); col += glow*ore*.30;
  // joints between pieces
  float fw = max(fwidth(vE), 1e-4), gap = (1. - smoothstep(.0, 1.6*fw, vE)), rim = (1. - smoothstep(.04 + fw, .11 + 2.5*fw, vE))*(1. - gap), J = mix(.34*(1. - .62*white), 1., ore);
  col *= 1. - .50*gap*J; col += rim*J*(vec3(.16,.30,.27)*(.20 + .7*dif + .6*wash)*mix(.55, 1., ore) + glow*.25);
  col += vClick*(mix(vec3(.30,.62,.55), vec3(.9,.72,.42), .25)*(.30 + 1.1*pow(1. - NV, 2.)) + glow*.7 + rim*.7)*mix(1., .55, bevel);
  // the photo, thrown back onto the mountain from where it was taken
  if (vReal > 0.) { vec3 d = vRest - eye0; vec2 uv = vec2(dot(d, right0), dot(d, up0))*f0/dot(d, look0); uv = vec2(uv.x, uv.y*.5625) + .5; vec3 ph = film(texture(picT, uv).rgb); float seam = 1. - smoothstep(0., 1.5*fw + .02, vE);
    ph *= mix(1., .55 + .5*dif, smoothstep(.02, .25, vFly)*float(!top)) * (1. - .55*seam*smoothstep(.0, .15, vFly)); ph += (seam*1.2 + .06)*pulse*vec3(.55,1.,.90)*float(top); col = mix(col, ph, smoothstep(0., 1., vReal)); }
  if (real > 0.) { vec2 uv = (gl_FragCoord.xy/R - .5)/zoom + .5; vec4 f = texture(trees, uv); col = mix(col, film(mix(f.rgb, texture(picT, uv).rgb, texture(mask, uv).b*ebb)), f.a*real); }      // the trees and the lake stay where they are, in front
  o = vec4(max(col, 0.), clamp((depth - lens.z)/depth*lens.w, -1., 1.));
}
