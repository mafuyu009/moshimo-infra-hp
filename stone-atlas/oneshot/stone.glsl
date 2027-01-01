#version 300 es
precision highp float; precision highp int;
uniform vec2 R; uniform vec3 cam;            // centre x, y and width of the view; the country is 1 wide
uniform float ph, fire, landW, weight, lean, now;      // lean: how far the camera tips towards the horizon
uniform vec4 beam[5];       // place x, y, height, brightness
uniform sampler2D land; out vec4 o;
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
// swell: waves near the size of the picture, whatever the zoom, each a whole number of cycles per loop
vec3 swell(vec2 p, float w){ vec3 r = vec3(0.); float L = .052; for (int i = 0; i < 9; i++) { float k = band(L/w, .42, 1.15); if (k > 0.) { float a = -2.15 + .75*sin(float(i)*2.4); vec2 d = vec2(cos(a), sin(a)); float n = 5. + float((i*3)%4), x = dot(p,d)*TAU/L - ph*n + float(i)*1.7 + .9*sin(dot(p, vec2(-d.y,d.x))*TAU/L*.55 + float(i) + ph*2.); r += k*vec3(sin(x)*L*.16, d*cos(x)); } L *= 1.52; } return r; }
const float F = 4.2;                                                              // camera distance in picture widths
vec2 project(vec3 P){ float c = cos(lean), s = sin(lean); vec3 r = vec3((P.xy - cam.xy)/cam.z, P.z/cam.z) - vec3(0., -F*s, F*c); return F*vec2(r.x, dot(r, vec3(0.,c,s)))/dot(r, vec3(0.,s,-c)); }
float coast(vec2 p){ return texture(land, vec2(p.x, -p.y)/landW + .5).r; }

void main(){
  vec2 s = (gl_FragCoord.xy - .5*R)/R.x; float w = cam.z, cl = cos(lean), sl = sin(lean), away = F*cl/(F*cl - s.y*sl), px = w/R.x*away*mix(1., 1./cl, .6);
  vec3 ray = vec3(s.x, F*sl + s.y*cl, -F*cl + s.y*sl); vec2 p = cam.xy + w*(vec2(0., -F*sl) + away*ray.xy), down = ray.xy/-ray.z;      // where this pixel meets the stone, and how the view runs on below it
  vec3 wv = swell(p, w); p += wv.yz*w*.0075;                                        // the sheet flexes as the swell passes
  vec3 V = normalize(vec3(-s*.42, 1.)); float far = smoothstep(.12, .9, w);
  // where the land ends
  vec2 e = vec2(.0022, 0.); float rag = fbm(p, 60., 3, 900, px).x; float cd = coast(p) + rag*.0045; vec2 cg = vec2(coast(p+e.xy)-coast(p-e.xy), coast(p+e.yx)-coast(p-e.yx))/(2.*e.x); float in_ = smoothstep(-px, px, cd);
  vec3 sky = vec3(.38,.67,.61), col = vec3(0.);
  vec3 L = normalize(vec3(.30,.62,.60));
  if (in_ > 0.) {
    vec2 warp = vec2(fbm(p, 11., 3, 11, px).x, fbm(p, 11., 3, 15, px).x)*.030 + vec2(fbm(p, 70., 3, 31, px).x, fbm(p, 70., 3, 35, px).x)*.0052 + vec2(skin(p, w, 14., 420., 37).x, skin(p, w, 14., 420., 139).x)*w*.020;
    vec2 q = p + warp; float ang = -1.02;
    // fracture network, four generations; only those that suit the zoom are drawn
    float line = 0., shade = 0., near = 0., plate = 0., pw = 0.; vec2 bump = vec2(0.);
    float size[4] = float[4](.165, .060, .0215, .0092);
    for (int i = 0; i < 4; i++) { float r = size[i]/w, k = band(r, i == 0 ? .05 : .060, i == 0 ? 9. : 1.6); if (k < .01) continue;
      Cell c = cells(q + float(i)*3.1, grain(ang + (i == 3 ? 1.15 : i == 1 ? .22 : 0.), size[i], size[i]*(i == 3 ? 1.9 : 3.4)), 100+i*10); vec3 h = h3(c.id, 300+i);
      float show = i == 3 ? smoothstep(.50, .72, c.e) : smoothstep(.06, .30, c.e), wd = (i == 0 ? 1.9 : i == 1 ? 1.6 : i == 2 ? 1.25 : .85)*(.55 + .8*c.e), x = c.d/px, breakup = .55 + .9*fbm(p, 260., 2, 91, px).x + .45*c.e;
      line = max(line, k*show*(1. - smoothstep(wd*.4, wd*1.35, x))*clamp(breakup,0.,1.)); shade += k*show*exp(-x/(3. + 5.*c.e))*.5; near += k*show*c.e*exp(-c.d/(w*(.008 + .030*h.y)));
      float lr = log(r/.25), a = exp(-lr*lr*.55)*(i == 3 ? .5 : 1.); plate += a*k*(h.x - .5); pw += a*k; bump += a*k*(h.yz - .5)*(h.x > .5 ? 1. : .5); }
    plate /= max(pw, .5); bump /= max(pw, .5);
    // skin: leathery micro relief, frost that gathers along the cracks
    vec3 m0 = crease(p + warp*.25, w, 26., 110., 41), m1 = skin(p, w, 110., 420., 441); float cloud = fbm(q, 16., 5, 61, px).x, mott = skin(q, w, 7., 120., 1065).x;
    vec2 micro = m0.yz*.050 + m1.yz*.052; float flake = skin(q*mat2(.75,.66,-1.6,1.9), w, 38., 420., 741).x; float frost = smoothstep(.02, .26, flake + .55*near - .42)*smoothstep(.10, .55, near)*.85;
    vec2 slope = wv.yz*.30 + bump*.46 + micro; float rim = 1. - smoothstep(.0, .013, cd); slope -= cg*rim*.9;
    vec3 N = normalize(vec3(-slope, 1.)), Rf = reflect(-V, N); float facing = dot(Rf, L);
    float broad = smoothstep(.40, 1.04, facing), tight = pow(max(facing,0.), 46.), lit = broad*broad*.50 + tight*.26;
    float body = .40 + 1.75*plate + .22*cloud + .10*mott + .50*m0.x + .20*s.y; vec3 base = mix(vec3(.017,.064,.072), vec3(.140,.345,.325), clamp(body,0.,1.)); base = mix(base, vec3(.15,.26,.20), .40*smoothstep(.55,1.1,body));
    // play of colour, a little below the skin: each grain is lit at its own angle, so a band of light rolls through it as the swell passes
    vec3 glow = vec3(0.); vec2 deep = p - V.xy*w*.05 + wv.yz*w*.010; vec2 tilt = wv.yz*.44 + V.xy*.8 + micro*.5 + vec2(.10, -.42)*lean; float lv = log(w*.15)/log(2.6), lf = floor(lv + .5);
    for (int i = 0; i < 3; i++) { float n = lf + float(i) - 1., sz = pow(2.6, n), r = sz/(w*.15), k = 1. - pow(log(r)/log(2.6)/1.5, 2.); k *= k; if (abs(log(r)/log(2.6)) >= 1.5) continue; int sd = 500 + int(n)*7; vec2 u = deep/sz, j = deep + sz*(vec2(fbm(u, 1.1, 3, sd+3, px/sz).x, fbm(u, 1.1, 3, sd+4, px/sz).x)*.85 + vec2(fbm(u, 9., 3, sd+5, px/sz).x, fbm(u, 9., 3, sd+6, px/sz).x)*.14); float an = -1.0 + .55*mod(n, 3.);
      Cell c = grains(j, grain(an, sz*.8, sz*1.9), sd); vec3 h = h3(c.id, sd+1), h2 = h3(c.id, sd+2); vec2 nc = (h.xy - .5)*1.35; float th = h2.x*TAU; vec2 dir = vec2(cos(th), sin(th));
      vec2 dd = tilt - nc + c.l*(h.z*.9 + .25); float fl = exp(-dot(dd,dd)*mix(4.6, 2.7, far))*smoothstep(.005, .07, c.d);
      vec2 along = vec2(dot(u,dir), dot(u,vec2(-dir.y,dir.x))); float fib = fbm(vec2(along.x*.10, along.y), 22., 3, sd+9, px/sz).x + .6*fbm(vec2(along.x*.3, along.y), 5., 2, sd+10, px/sz).x; float hh = .10 + .44*h2.y + .46*pow(h2.z, 2.2)*step(.50, h2.y) + .13*(dd.x+dd.y) + .16*fib;
      glow += k*fl*hue(clamp(hh,0.,.999))*clamp(.80 + 1.05*fib, .1, 1.8)*(.55 + 1.1*h.z); }
    float veil = smoothstep(-.25, .28, skin(p, w, 1.7, 9., 1171).x*.9 + .55*fire - .30 + .16*far); glow *= veil*fire*(1. - .6*frost)*(.55 + .9*clamp(.5 + plate, 0., 1.));
    col = base*(.55 + .60*clamp(.5 + .5*(wv.y*.3 + wv.z*.8), 0., 1.)) + glow*(.66 + .58*far) + sky*lit*(.55 + .55*clamp(.5 + plate, 0., 1.))*(1. - .62*far); col *= 1. - .55*clamp(shade, 0., 1.)*(1. - line); col += frost*vec3(.10,.165,.15)*(.35 + 1.3*lit); col = mix(col, vec3(.36,.60,.55)*(.62 + 1.0*lit), line*(.62 + .25*lit)*(1. - .30*far));
    col *= 1. + clamp(dot(micro, normalize(vec2(-.5,-.8))), -.5, .8)*1.5*(1. - lit)*(1. - .5*far);      // the grain still reads where no light falls
    float pool = 0., spot = 0.; for (int i = 0; i < 5; i++) { float d = length(p - beam[i].xy)/w, k = min(beam[i].w, 1.5)*(.45 + .7*beam[i].z); pool = max(pool, k*exp(-d*13.)); spot += k*(exp(-d*d*9000.)*.9 + exp(-d*85.)*.30); } col = col*(1. + .55*pool) + vec3(.35,.62,.56)*pool*.16 + vec3(.9,1.,.92)*spot;   // the ground lit by the pillars
    // the raw ironstone edge
    float crust = 1. - smoothstep(.0045, .0075, cd + mott*.007); vec3 iron = mix(vec3(.030,.018,.014), vec3(.215,.105,.056), clamp(.42 + 2.5*m0.x + cloud, 0., 1.))*(.35 + 1.9*broad*broad + .7*max(dot(N,L),0.)); col = mix(col, iron, crust*.92);
  }
  if (in_ < 1.) {                                                                   // dark water around the stone
    vec2 rp = skin(p, w, 8., 130., 1281).yz*.045; vec3 N = normalize(vec3(-(wv.yz*.16 + rp + vec2(0.)), 1.)), Rf = reflect(-V, N); float f = dot(Rf, L); vec3 sea = vec3(.006,.020,.024) + (1. - .65*lean)*sky*(pow(max(f,0.), 7.)*.20 + pow(max(f,0.), 60.)*.25);
    float sh = smoothstep(-.035, .0, coast(p + vec2(.010,.017))); sea *= 1. - .75*sh; sea += vec3(.010,.050,.052)*exp(cd*32.); col = mix(sea, col, in_); }
  // the cut side of the slab, seen once the camera leans: ironstone with a seam of opal
  if (lean > .002 && in_ < 1. && cd > -.10) { const float TH = .058; float hit = -1., prev = cd, top = -1.; for (int i = 1; i <= 16; i++) { float z = TH*float(i)/16.; vec2 q = p + down*z; float c = coast(q) + fbm(q, 60., 3, 900, px).x*.0045; top = max(top, c); if (hit < 0. && c > 0.) { hit = z - TH/16.*c/max(c - prev, 1e-5); break; } prev = c; }
    float a = smoothstep(-px, px, top)*(1. - in_); if (a > 0.) { float z = clamp(hit < 0. ? TH : hit, 0., TH)/TH; vec2 q = p + down*z*TH, n = -normalize(vec2(coast(q+e.xy)-coast(q-e.xy), coast(q+e.yx)-coast(q-e.yx)) + 1e-6); float al = dot(q, vec2(-n.y, n.x)); vec3 g1 = fbm(vec2(q.x*1.3 + q.y, z*TH*2.2), 90., 4, 1400, px); float sun = .30 + .70*max(dot(n, normalize(vec2(-.55,-.8))), 0.);
      vec3 wall = mix(vec3(.030,.017,.013), vec3(.250,.118,.060), clamp(.45 + 1.5*g1.x + .2*sin(z*26. + g1.x*9.), 0., 1.))*sun*(1.15 - .85*z); float vein = fbm(q, 17., 4, 1520, px).x, seam = smoothstep(.0, .07, .03 + .26*vein - abs(z - .36 - .30*fbm(q, 22., 2, 1500, px).x))*(.55 + .9*smoothstep(-.1, .3, fbm(vec2(q.x + q.y, z*TH), 120., 2, 1530, px).x)); wall += seam*hue(.18 + .55*fbm(q, 13., 3, 1510, px).x + .22 + .05*sin(now + al*30.))*fire*(.40 + .6*sun); wall += vec3(.16,.26,.24)*smoothstep(.10, .0, z)*.7; col = mix(col, wall, a); } }
  // pillars of light standing on the main opal fields
  for (int i = 0; i < 5; i++) { if (beam[i].w <= 0.) continue; vec2 a = project(vec3(beam[i].xy, 0.)), b = project(vec3(beam[i].xy, beam[i].z)); float L = max(length(b - a), 1e-4); vec2 d = (b - a)/L, r = s - a; float u = dot(r, d)/L, x = abs(dot(r, vec2(d.y, -d.x))), big = .72 + .5*beam[i].z;
    float up = smoothstep(-.004/L, .004/L, u)*pow(clamp(1. - u, 0., 1.), .62), foot = length(vec2(r.x, r.y/max(sl, .35))), wd = big*(1. + .35*clamp(u, 0., 1.)); float drift = .84 + .7*fbm(vec2(x*22. + float(i)*7., u*L*6. - now*.5), 1., 3, 1600 + i, .001).x;
    vec3 tint = hue(.47 - .33*cos(TAU*(u*.42 + float(i)*.23 - now*.05))); float core = exp(-pow(x/(.0036*wd), 2.)), inner = exp(-pow(x/(.0105*wd), 2.)), halo = exp(-x/(.021*wd));
    col += beam[i].w*up*(vec3(1.,1.,.94)*core*1.25 + mix(vec3(.70,1.,.92), tint, .55)*inner*.62*drift + tint*halo*.20*drift) + min(beam[i].w, 1.5)*vec3(.85,1.,.94)*(exp(-foot*foot*12000.)*.8 + exp(-foot*80.)*.14); }
  o = vec4(max(col, 0.)*weight, weight);
}
