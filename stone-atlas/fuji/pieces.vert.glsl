#version 300 es
precision highp float; precision highp int; precision highp sampler2D;
layout(location=0) in vec3 aP; layout(location=1) in uint aI; layout(location=2) in vec3 aN; layout(location=3) in float aE; layout(location=4) in vec4 aQ; layout(location=5) in vec4 aM;      // place in the mountain, piece, normal, edge; place and normal in the brick it becomes
uniform sampler2D data; uniform float t, scale, leave, home, real; uniform vec2 bars[5]; uniform vec3 eye, look, right, up; uniform vec4 lens; uniform vec2 phase; uniform mat4 sunM; uniform bool fromSun;                              // phase: lift, sort; bars: when each column starts and how long it takes; real: how much of the photo is still on the stone
out vec3 vP, vRest, vN, vRN; out float vE, vClick, vOre, vFly, vReal; flat out vec4 vSeed; flat out float vKind; invariant gl_Position;
mat3 spin(vec3 a, float x){ a = normalize(a); float c = cos(x), s = sin(x), k = 1. - c; return mat3(a.x*a.x*k + c, a.x*a.y*k + a.z*s, a.x*a.z*k - a.y*s, a.x*a.y*k - a.z*s, a.y*a.y*k + c, a.y*a.z*k + a.x*s, a.x*a.z*k + a.y*s, a.y*a.z*k - a.x*s, a.z*a.z*k + c); }
float ss(float a, float b, float x){ x = clamp((x - a)/(b - a), 0., 1.); return x*x*(3. - 2.*x); }
const vec4 CLOUD[5] = vec4[5](vec4(-.215,.02,.515,.205), vec4(.235,.0,.395,.170), vec4(-.045,-.10,.165,.085), vec4(.135,-.07,.085,.064), vec4(.285,-.06,.100,.046));      // where each mineral gathers, and how widely
void main(){
  ivec2 at = ivec2(int(aI) % 256*3, int(aI)/256); vec4 A = texelFetch(data, at, 0), B = texelFetch(data, at + ivec2(1,0), 0), C = texelFetch(data, at + ivec2(2,0), 0);
  int kind = int(A.w + .5); vec3 rest = A.xyz, slot = B.xyz, r = C.xyz, pos = rest, rel = aP*scale - rest, axis = r.yzx - .5 + 1e-3, N = aN; float full = B.w, high = C.w, ang = 0., size = 1., ore = 0., fly = 0., click = 0., own = real;
  float t1 = phase.x + 1.9*(1. - high) + .42*r.x, back = home + 2.25*high + .30*(r.z - .5);                                   // lifts from the top down, returns from the foot up
  if (t > t1 && t < back + 1.5) {
    own *= t > home ? 1. : 1. - ss(.30, 1.0, t - t1); float u = t - t1, g = ss(0., 1.5, u), s2 = ss(phase.y + .45*(1. - high) + .35*r.y, phase.y + 1.55 + .45*(1. - high) + .35*r.y, t); vec2 away = normalize(rest.xy + 1e-4);
    pos += vec3(away*(.07*g + .03*u)*(.25 + r.y), (.060*g + .060*u)*(.35 + 1.1*r.z)); pos.xy += vec2(-away.y, away.x)*.05*g*u*(r.x - .2);
    vec4 cl = CLOUD[kind]; float ph = 6.2831853*r.x + (.55 + .5*r.y)*(t - phase.y), cz = 2.*fract(r.z*7.13 + r.y) - 1., rr = cl.w*pow(.06 + .94*fract(r.y*5.37 + r.z), .40); vec3 cloud = cl.xyz + rr*vec3(sqrt(1. - cz*cz)*cos(ph), sqrt(1. - cz*cz)*sin(ph), cz*.92);
    pos = mix(pos, cloud, s2); pos.xy += vec2(-pos.y, pos.x)*.55*s2*(1. - s2)*4.*.35; ang = .9*u*(.3 + r.y)*g;
    float tb = bars[kind].x + bars[kind].y*full, x = clamp((t - tb + 1.05)/1.05, 0., 1.); pos = vec3(mix(pos.xy, slot.xy, 1. - pow(1. - x, 2.6)), mix(pos.z + .05*sin(3.1416*x), slot.z, x*x));                  // drops into its place in the bar
    float tl = leave + .85*(1. - full) + .40*r.x, s4 = ss(tl, tl + 1.7, t), e = max(0., t - leave), x5 = clamp((t - back + 1.25)/1.25, 0., 1.), k5 = mix(x5*x5*x5, 1. - pow(1. - x5, 3.), x5);
    float ra = .10 + .42*sqrt(r.y), an = 6.2831853*r.x + 1.05*e, hz = .02 + .60*r.z + .55*ss(home - .55, home + .9, t);      // the swirl rises, so the pieces still waiting hang above the slope
     if (t > tl) { pos = mix(slot, vec3(ra*cos(an), ra*sin(an), hz), s4); float r0 = mix(length(pos.xy), length(rest.xy), k5), a0 = atan(pos.y, pos.x + 1e-5), a1 = atan(rest.y, rest.x + 1e-5), da = mod(a1 - a0 + 3.14159, 6.2831853) - 3.14159, a2 = a0 + da*k5; pos = vec3(r0*vec2(cos(a2), sin(a2)), mix(pos.z, rest.z, k5) + .05*sin(3.1416*k5)); }
    float turn2 = s4*(1. - k5); ang = mix(ang, 0., ss(.25, 1., x)) + turn2*(2. + 3.*r.y + .5*e); float brick = ss(.05, .75, x)*(1. - ss(.10, .85, x5));
    rel = mix(rel, aQ.xyz*.01, brick); N = normalize(mix(aN, aM.xyz, brick) + 1e-4); ore = ss(0., .9, u)*(1. - ss(back - .45, back + .30, t)); fly = clamp(g*(1. - ss(.6, 1., x)) + turn2, 0., 1.); size = mix(1., .80, s2*(1. - ss(.2, .8, x)));
    click = t > tb ? exp(-(t - tb)*4.5)*(t < tl ? 1. : 0.) : 0.; if (t > back) click = exp(-(t - back)*3.6); }
  mat3 M = spin(axis, ang); vec3 W = pos + M*(rel*size); vN = M*N; vRN = aN; vP = W; vRest = aP*scale; vE = aE; vSeed = vec4(r, high); vKind = float(kind); vOre = ore; vFly = fly; vClick = click; vReal = own;
  if (fromSun) { gl_Position = sunM*vec4(W, 1.); return; }
  vec3 q = W - eye; float d = dot(q, look), n = lens.x*.25, f = lens.x*30. + 2.; gl_Position = vec4(2.*lens.y*dot(q, right), lens.y*dot(q, up)/.8888889, ((f + n)*d - 2.*f*n)/(f - n), d);
}
