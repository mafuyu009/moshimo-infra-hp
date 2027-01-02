#version 300 es
precision highp float; precision highp int; precision highp sampler2D;
layout(location=0) in vec3 aP; layout(location=1) in uint aI; layout(location=2) in vec3 aN; layout(location=3) in float aE;
uniform sampler2D data; uniform float t, scale, done, heal; uniform vec3 eye, look, right, up, start; uniform vec4 lens, part; uniform mat4 sunM; uniform bool fromSun;
out vec3 vP, vRest, vN, vRN; out float vE, vClick, vFree, vSort; flat out vec4 vSeed; flat out vec3 vTint; invariant gl_Position;
mat3 spin(vec3 a, float x){ a = normalize(a); float c = cos(x), s = sin(x), k = 1. - c; return mat3(a.x*a.x*k + c, a.x*a.y*k + a.z*s, a.x*a.z*k - a.y*s, a.x*a.y*k - a.z*s, a.y*a.y*k + c, a.y*a.z*k + a.x*s, a.x*a.z*k + a.y*s, a.y*a.z*k - a.x*s, a.z*a.z*k + c); }
float ss(float a, float b, float x){ x = clamp((x - a)/(b - a), 0., 1.); return x*x*(3. - 2.*x); }
void main(){
  ivec2 at = ivec2(int(aI) % 256*3, int(aI)/256); vec4 A = texelFetch(data, at, 0), B = texelFetch(data, at + ivec2(1,0), 0), C = texelFetch(data, at + ivec2(2,0), 0);
  vec3 P = aP*scale, c = A.xyz, rel = P - c, pos = c, axis = vec3(B.zw, C.x) - .5 + 1e-3; float kind = A.w, size = 1., ang = 0.; vClick = 0.; vFree = 0.; vSort = 0.; vec3 tint = vec3(kind, C.yz);
  if (kind < .5) { if (t < done) {                                                 // the opening surface: cracks, lifts, and parts into three streams of colour
      float u = max(0., t - B.x), g = ss(0., 1.1, u); vec2 dir = normalize(c.xy - start.xy + 1e-4); pos += vec3(dir*(.010*g + .016*u*u)*(.5 + B.z), .004*g + .013*u*u*(.35 + B.w)); ang = (.10*g + .55*u*u)*(.5 + B.w);
      float q = ss(part.x + .8*C.x, part.y - .7 + .7*C.x, t); int k = int(B.z*2.999); float rr = .10 + .62*B.w, a = float(k)*2.0944 + .6 + 2.1*rr + .45*(t - part.x); vec3 arm = vec3(rr*cos(a), rr*sin(a), .10 + .30*C.x + .12*sin(a*2.)); pos = mix(pos, arm, q); vClick = ss(-.45, 0., t - B.x)*exp(-max(0., t - B.x)*3.2); size = (1. + 1.7*q)*(1. - ss(part.y - .5 + .6*C.x, part.y + .5 + .6*C.x, t)); ang += 2.5*q; vFree = clamp(g + q, 0., 1.); vSort = .85*ss(part.x - .6, part.x + 1., t); tint.y = k == 0 ? .20 : k == 1 ? .50 : .84; tint.z = 1. + (k == 0 ? -.45 : k == 1 ? .25 : .9)*vFree; }
  else if (t > done) { float h = heal + .55*min(length(c.xy - start.xy)/.2, 1.) + .15*C.x; size = step(h, t); pos.z += .00015; vClick = exp(-max(0., t - h)*7.)*(1. - ss(heal + .80, heal + 1.03, t)); } }      // at the end the last light closes the cracks again
  else if (t < B.x + B.y) {                                                        // everything else waits in a slow whirl, then is drawn into its place
      float x = clamp((t - B.x)/B.y, 0., 1.), k = mix(x*x*x, 1. - pow(1. - x, 3.), x), e = 1. - k, wait = max(0., B.x - t); float r0 = length(c.xy), th = atan(c.y, c.x + 1e-5) + e*(1.7 + 1.6*B.z) + .30*wait, r = mix(.34 + .52*B.w, r0, k);
      pos = vec3(r*cos(th), r*sin(th), mix(.10 + .62*C.x*C.x, c.z, k) + .05*sin(3.1416*k)); ang = e*(2.5 + 4.*B.z) + .45*wait; size = ss(part.z + 1.1*C.x, part.z + 1.1*C.x + .7, t)*mix(.8, 1., k); vFree = e; tint.z *= 1. + .8*e; }
  else vClick = exp(-(t - B.x - B.y)*4.5)*(t < done ? 1. : 0.);
  mat3 M = spin(axis, ang); vec3 W = pos + M*(rel*size); vN = M*aN; vRN = aN; vP = W; vRest = P; vE = aE; vSeed = vec4(B.zw, C.x, C.y); vTint = tint;
  if (fromSun) { gl_Position = sunM*vec4(W, 1.); return; }
  vec3 r = W - eye; float d = dot(r, look), n = lens.x*.25, f = lens.x*30. + 2.; gl_Position = vec4(2.*lens.y*dot(r, right), lens.y*dot(r, up)/.8888889, ((f + n)*d - 2.*f*n)/(f - n), d); if (size <= 0.) gl_Position = vec4(2., 2., 2., 1.);
}
