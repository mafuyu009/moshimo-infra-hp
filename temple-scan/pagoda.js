// Tō-ji's five-storied pagoda as geometry, in metres. y = 0 is the ground, the podium top is 1.2, the tip is 56.0
// (54.8 m above the podium). Heights and the 5.2 m eaves come from published figures; the finer parts are modelled
// from photographs and are approximate. Every storey is its own part, so it can be lifted, shifted or burned alone.
export const PODIUM = 1.2, TOP = 56, ROOF_TOP = 41;
const BODY = [4.75, 4.40, 4.08, 3.78, 3.50], EAVE = [9.95, 9.50, 9.12, 8.78, 8.50];
export const BASE = [1.2, 10.85, 17.6, 24.35, 31.1], EAVE_Y = [7.2, 4.3, 4.3, 4.3, 4.3], RISE = [2.45, 2.45, 2.45, 2.45, 5.6];
export const HALF = { BODY, EAVE };
const WOOD = 0, TILE = 1, WALL = 2, BRONZE = 3, PILLAR = 4, STONE = 5, DOOR = 6;

export class Part {                                   // triangles (position, kind, aux) + line segments (a, b, weight)
  constructor() { this.p = []; this.k = []; this.l = []; }
  tri(a, b, c, k, x = 0) { this.p.push(...a, ...b, ...c); for (let i = 0; i < 3; i++) this.k.push(k, Array.isArray(x) ? x[i] : x); }
  quad(a, b, c, d, k, x = 0) { const y = Array.isArray(x) ? x : [x, x, x, x]; this.tri(a, b, c, k, [y[0], y[1], y[2]]); this.tri(a, c, d, k, [y[0], y[2], y[3]]); }
  line(a, b, w = 1) { this.l.push(...a, ...b, w); }
  poly(ps, w = 1, closed = false) { for (let i = 0; i + 1 < ps.length; i++) this.line(ps[i], ps[i + 1], w); if (closed) this.line(ps[ps.length - 1], ps[0], w); }
  // box from centre, half sizes and a horizontal unit axis (ax, az)
  box(c, hx, hy, hz, k, w = 0, ax = 1, az = 0) {
    const P = (i, j, m) => [c[0] + i * hx * ax - m * hz * az, c[1] + j * hy, c[2] + i * hx * az + m * hz * ax], v = [];
    for (const j of [-1, 1]) v.push(P(-1, j, -1), P(1, j, -1), P(1, j, 1), P(-1, j, 1));
    const f = [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]];
    for (const [a, b, d, e] of f) this.quad(v[a], v[b], v[d], v[e], k);
    if (w) for (let i = 0; i < 4; i++) { this.line(v[i], v[(i + 1) % 4], w); this.line(v[4 + i], v[4 + (i + 1) % 4], w); this.line(v[i], v[4 + i], w); }
  }
  beam(a, b, hw, hh, k, w = 0) {                      // straight member between two points
    const dx = b[0] - a[0], dz = b[2] - a[2], L = Math.hypot(dx, dz) || 1, nx = -dz / L * hw, nz = dx / L * hw;
    const c = (p, s, t) => [p[0] + nx * s, p[1] + hh * t, p[2] + nz * s];
    const A = [c(a, -1, -1), c(a, 1, -1), c(a, 1, 1), c(a, -1, 1)], B = [c(b, -1, -1), c(b, 1, -1), c(b, 1, 1), c(b, -1, 1)];
    for (let i = 0; i < 4; i++) this.quad(A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i], k);
    this.quad(B[0], B[1], B[2], B[3], k);
    if (w) { this.line(A[0], B[0], w); this.line(A[1], B[1], w); }
  }
  lathe(x, z, prof, n, k, w = 0, ribs = 0) {          // prof = [[r, y], ...]
    const at = (r, y, i) => [x + r * Math.cos(i / n * 2 * Math.PI), y, z + r * Math.sin(i / n * 2 * Math.PI)];
    for (let j = 0; j + 1 < prof.length; j++) for (let i = 0; i < n; i++) this.quad(at(...prof[j], i), at(...prof[j], i + 1), at(...prof[j + 1], i + 1), at(...prof[j + 1], i), k);
    if (w) for (const [r, y] of prof) if (r > .02) for (let i = 0; i < n; i++) this.line(at(r, y, i), at(r, y, i + 1), w);
    if (ribs) for (let i = 0; i < n; i += Math.round(n / ribs)) for (let j = 0; j + 1 < prof.length; j++) this.line(at(...prof[j], i), at(...prof[j + 1], i), w || .5);
  }
}
const SIDES = [0, 1, 2, 3].map((i) => { const c = [1, 0, -1, 0][i], s = [0, 1, 0, -1][i]; return (o, u, y) => [o * c - u * s, y, o * s + u * c]; }); // outward, along, up

// The roof: concave slope, corners that sweep up and slightly out.
export function roofAt(E, ye, rise, Wt, o, u) {       // o = 0 at the eave .. 1 at the top, u = -1..1 along the side
  const W = E + (Wt - E) * o, q = Math.abs(u) ** 3.4 * (1 - o) ** 2;
  return { w: W + .28 * q, y: ye + rise * (.62 * o + .38 * o * o) + .82 * q };
}
export function roof(P, E, ye, rise, Wt, tile = .4, nu = 28, nv = 9) {
  for (const S of SIDES) {
    const at = (o, u) => { const r = roofAt(E, ye, rise, Wt, o, u); return [S(r.w, u * r.w, r.y), u * r.w]; };
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) {
      const u0 = i / nu * 2 - 1, u1 = (i + 1) / nu * 2 - 1, a = at(j / nv, u0), b = at(j / nv, u1), c = at((j + 1) / nv, u1), d = at((j + 1) / nv, u0);
      P.quad(a[0], b[0], c[0], d[0], TILE, [a[1], b[1], c[1], d[1]]);
    }
    const edge = [], low = [];
    for (let i = 0; i <= nu; i++) { const a = at(0, i / nu * 2 - 1)[0]; edge.push(a); low.push([a[0] * .985, a[1] - .42, a[2] * .985]); }
    for (let i = 0; i < nu; i++) P.quad(low[i], low[i + 1], edge[i + 1], edge[i], TILE, 99);
    P.poly(edge, 1.7); P.poly(low, .8);
    for (let s = -E + tile / 2; s < E; s += tile) {   // rows of round tiles run straight up the slope until they meet the hip
      const ps = []; for (let j = 0; j <= 6; j++) { const o = j / 6, W = E + (Wt - E) * o; if (Math.abs(s) > W) break; const r = roofAt(E, ye, rise, Wt, o, s / W); ps.push(S(r.w, s, r.y + .03)); }
      if (ps.length > 1) P.poly(ps, .34);
    }
    const hip = []; for (let j = 0; j <= 8; j++) { const p = at(j / 8, 1)[0]; hip.push([p[0], p[1] + .16, p[2]]); }
    for (let j = 0; j < 8; j++) P.beam(hip[j], hip[j + 1], .2, .2, TILE, 0);
    P.poly(hip.map((p) => [p[0], p[1] + .2, p[2]]), 1.6);
    const h = hip[0]; P.box([h[0] * .985, h[1] + .28, h[2] * .985], .2, .34, .2, TILE, 0, Math.SQRT1_2, Math.SQRT1_2);
  }
}
function storey(i) {
  const P = new Part(), b = BODY[i], E = EAVE[i], ye = EAVE_Y[i], hc = i ? 2.55 : 5.1, r = i ? .25 : .32, last = i === 4;
  const Wt = last ? .8 : BODY[i + 1] + .75, xs = [-b, -b * .345, b * .345, b];
  for (const S of SIDES) {
    P.quad(S(b - .12, -b, 0), S(b - .12, b, 0), S(b - .12, b, hc + 2.2), S(b - .12, -b, hc + 2.2), WALL);
    for (const x of xs.slice(0, 3)) { const c = S(b, x, 0); P.lathe(c[0], c[2], [[r, 0], [r, hc]], 10, WOOD); for (const d of [-r, r]) P.line(S(b + .06, x + d, 0), S(b + .06, x + d, hc), .8); }
    for (const [y, h, o] of [[.22, .16, .12], [hc * .76, .13, .1], [hc - .05, .15, .14], [hc + .22, .1, .2]]) { P.beam(S(b + o, -b - .3, y), S(b + o, b + .3, y), .13, h, WOOD); P.line(S(b + o + .13, -b - .3, y + h), S(b + o + .13, b + .3, y + h), .9); }
    const d = b * .345 - r, y1 = hc * .7;             // centre bay: double doors, side bays: slatted windows
    for (const s of [-1, 1]) {
      P.box(S(b - .02, s * d / 2, y1 / 2 + .2), .05, y1 / 2 - .18, d / 2 - .04, DOOR, 0, ...axis(S)); P.poly([S(b + .05, s * .04, .4), S(b + .05, s * d, .4), S(b + .05, s * d, y1), S(b + .05, s * .04, y1)], .8, true);
      const w0 = b * .345 + r + .15, w1 = b - r - .15, n = 9, lo = i ? .5 : 1.7;
      for (let k = 0; k <= n; k++) { const x = s * (w0 + (w1 - w0) * k / n); P.beam(S(b - .03, x, lo), S(b - .025, x + .001, y1), .035, .02, DOOR); P.line(S(b + .03, x, lo), S(b + .03, x, y1), .45); }
      P.poly([S(b + .04, s * w0, lo), S(b + .04, s * w1, lo), S(b + .04, s * w1, y1), S(b + .04, s * w0, y1)], .8, true);
    }
    const ax = axis(S), top = ye + .35;               // three-step brackets carrying the eaves
    for (const x of [...xs, -b * .67, 0, b * .67]) {
      const col = xs.includes(x), corner = Math.abs(x) === b;
      if (!col) { P.box(S(b + .05, x, hc + .75), .1, .3, .14, WOOD, 0, ...ax); continue; }
      for (let k = 0; k < 3; k++) {
        const o = .62 * k, y = hc + .5 + .56 * k * (top - hc - .6) / 1.7;
        if (!corner || x > 0) P.box(S(b + o / 2 + .15, x, y), o / 2 + .35, .12, .12, WOOD, .5, ...ax);
        P.box(S(b + o, x, y + .2), .12, .12, .62, WOOD, .5, ...ax);
        for (const s of [-.52, 0, .52]) P.box(S(b + o, x + s, y + .4), .17, .1, .17, WOOD, 0, ...ax);
      }
    }
    P.beam(S(b + 1.75, -b - 1.75, top - .1), S(b + 1.75, b + 1.75, top - .1), .14, .14, WOOD, 1);
    const q = (u) => .82 * Math.abs(u) ** 3.4;        // two tiers of parallel rafters, lifting towards the corners
    for (let s = -E + .3; s <= E - .29; s += .44) {
      const m = Math.abs(s), mid = E * .8, up = q(s / E);
      if (m < mid) P.beam(S(Math.max(b, m), s, top + .28), S(mid, s, ye - .1 + up * .55), .085, .1, WOOD, .35);
      P.beam(S(Math.max(mid - .7, m), s, ye + .06 + up * .5), S(E - .12, s, ye - .5 + up), .07, .085, WOOD, .35);
    }
    const n = 14; for (let k = 0; k < n; k++) {       // boards above the rafters
      const u0 = k / n * 2 - 1, u1 = (k + 1) / n * 2 - 1;
      P.quad(S(b, u0 * b, top + .45), S(b, u1 * b, top + .45), S(E * .985, u1 * E, ye - .4 + q(u1)), S(E * .985, u0 * E, ye - .4 + q(u0)), WOOD, 1);
    }
    const c = S(E - .1, E - .1, ye + .82 - .75); P.lathe(c[0], c[2], [[.02, c[1]], [.13, c[1] - .12], [.17, c[1] - .48]], 8, BRONZE, .5);
    P.beam(S(b, b, top + .2), S(E, E, ye + .3), .16, .2, WOOD, .8);
    if (i) {                                          // balcony with its railing
      const g = b + .95; P.box(S(b + .45, 0, .02), .5, .1, g, WOOD, .6, ...ax);
      for (const [y, h] of [[.42, .035], [.66, .035], [.95, .06]]) { P.beam(S(g - .05, -g - (y > .9 ? .35 : 0), y), S(g - .05, g + (y > .9 ? .35 : 0), y), .045, h, WOOD); P.line(S(g, -g - (y > .9 ? .35 : 0), y), S(g, g + (y > .9 ? .35 : 0), y), y > .9 ? .9 : .55); }
      for (let k = 0; k <= 6; k++) { const x = (k / 6 * 2 - 1) * (g - .06); P.box(S(g - .05, x, .5), .05, .45, .05, WOOD, 0, ...ax); P.line(S(g, x, .1), S(g, x, .95), .6); }
    }
  }
  for (const x of [-1, 1]) for (const z of [-1, 1]) { P.lathe(x * b * .345, z * b * .345, [[r, 0], [r, ye + .3]], 10, WOOD); P.line([x * b * .345, 0, z * b * .345], [x * b * .345, ye + .3, z * b * .345], .9); }
  roof(P, E, ye, RISE[i], Wt);
  return P;
}
const axis = (S) => { const a = S(1, 0, 0); return [a[0], a[2]]; };

function sorin() {                                    // finial: base, bowl, lotus, nine rings, water flame, jewels
  const P = new Part(), y = 0;
  P.box([0, y + .45, 0], .85, .45, .85, BRONZE, 1); P.box([0, y + .95, 0], 1, .08, 1, BRONZE, 1);
  P.lathe(0, 0, [[.8, y + 1.03], [.74, y + 1.35], [.52, y + 1.62], [.2, y + 1.75]], 20, BRONZE, .7, 10);
  P.lathe(0, 0, [[.2, y + 1.75], [.5, y + 1.95], [.78, y + 2.15], [.2, y + 2.2]], 20, BRONZE, .7, 10);
  P.lathe(0, 0, [[.15, y + 2.1], [.13, y + 14]], 10, BRONZE, .5, 4);
  for (let i = 0; i < 9; i++) { const r = .8 - .034 * i, c = y + 2.75 + i * .85; P.lathe(0, 0, [[.16, c], [r - .1, c + .04], [r, c - .1], [r, c + .2], [r - .1, c + .16], [.16, c + .1]], 24, BRONZE, .7); }
  for (let s = 0; s < 4; s++) {                       // four openwork flame plates
    const c = Math.cos(s * Math.PI / 2 + Math.PI / 4), z = Math.sin(s * Math.PI / 2 + Math.PI / 4), f = [[.1, 10.5], [.42, 10.65], [.6, 11.05], [.48, 11.35], [.62, 11.75], [.42, 12.1], [.4, 12.5], [.12, 13.0]].map(([r, h]) => [r * c, y + h, r * z]);
    for (let i = 0; i + 1 < f.length; i++) P.quad([0, f[i][1], 0], f[i], f[i + 1], [0, f[i + 1][1], 0], BRONZE); P.poly(f, .9);
  }
  P.lathe(0, 0, [[.05, y + 13.25], [.3, y + 13.5], [.05, y + 13.75]], 14, BRONZE, .8, 6); P.lathe(0, 0, [[.05, y + 13.9], [.36, y + 14.25], [.24, y + 14.55], [.01, y + 15]], 14, BRONZE, .8, 6);
  return P;
}
function pillar() {                                   // three trunks joined end to end (joint heights are schematic)
  const P = new Part(), h = ROOF_TOP - PODIUM, j = [0, .35 * h, .68 * h, h];
  for (let i = 0; i < 3; i++) P.lathe(0, 0, [[.56 - .06 * i, j[i] + .06], [.52 - .06 * i, j[i + 1] - .06]], 12, PILLAR, 1.4, 6);
  for (const k of [1, 2]) P.lathe(0, 0, [[.68 - .06 * k, j[k] - .3], [.68 - .06 * k, j[k] + .3]], 12, PILLAR, 1.8);
  return P;
}
function podium() {
  const P = new Part(); P.box([0, .5, 0], 8.7, .5, 8.7, STONE, 1.2); P.box([0, 1.1, 0], 8.9, .1, 8.9, STONE, 1.2); P.box([0, .1, 0], 9.6, .1, 9.6, STONE, .8);
  for (const S of SIDES) for (let k = 0; k < 5; k++) P.box(S(8.9 + .32 * (4 - k), 0, .12 + k * .22), .2 + .32 * k * 0 + .16, .12, 1.7, STONE, .7, ...axis(S));
  P.lathe(0, 0, [[1.1, 1.2], [1.05, 1.32], [.6, 1.34]], 14, STONE, 1);
  return P;
}
export const buildPagoda = () => ({ storeys: [0, 1, 2, 3, 4].map(storey), sorin: sorin(), pillar: pillar(), podium: podium() });

// A temple hall from its real footprint rectangle: body, columns, hip-and-gable roof. Heights are approximate.
export function hall(corners, h, over = 3, two = false) {
  const P = new Part(), c = [0, 1, 2, 3].map((i) => [corners[2 * i], corners[2 * i + 1]]), cx = (c[0][0] + c[2][0]) / 2, cz = (c[0][1] + c[2][1]) / 2;
  let a = [c[1][0] - c[0][0], c[1][1] - c[0][1]], d = [c[2][0] - c[1][0], c[2][1] - c[1][1]]; if (Math.hypot(...a) < Math.hypot(...d)) [a, d] = [d, a];
  const L = Math.hypot(...a) / 2, W = Math.hypot(...d) / 2, X = [a[0] / L / 2, a[1] / L / 2], Z = [-X[1], X[0]], at = (x, y, z) => [cx + X[0] * x + Z[0] * z, y, cz + X[1] * x + Z[1] * z];
  const tier = (bl, bw, y0, y1, el, ew, rise, rl, rw) => {      // walls y0..y1, eaves el x ew, roof up to a ridge or a smaller ring
    for (const s of [-1, 1]) { P.quad(at(-bl, y0, s * bw), at(bl, y0, s * bw), at(bl, y1, s * bw), at(-bl, y1, s * bw), 2); P.quad(at(s * bl, y0, -bw), at(s * bl, y0, bw), at(s * bl, y1, bw), at(s * bl, y1, -bw), 2);
      const nx = Math.max(3, Math.round(bl / 2.2)), nz = Math.max(2, Math.round(bw / 2.2)); for (let i = 0; i <= nx; i++) P.line(at((i / nx * 2 - 1) * bl, y0, s * bw), at((i / nx * 2 - 1) * bl, y1, s * bw), .8); for (let i = 1; i < nz; i++) P.line(at(s * bl, y0, (i / nz * 2 - 1) * bw), at(s * bl, y1, (i / nz * 2 - 1) * bw), .8); }
    const n = 6, pr = (v) => ({ l: el + (rl - el) * v, w: ew + (rw - ew) * v, y: y1 - .3 + rise * (.5 * v + .5 * v * v) }), up = (u, v) => .7 * Math.abs(u) ** 4 * (1 - v) ** 2;
    for (let j = 0; j < n; j++) for (let i = 0; i < 12; i++) for (const s of [-1, 1]) { const A = pr(j / n), B = pr((j + 1) / n), u0 = i / 6 - 1, u1 = (i + 1) / 6 - 1, v0 = j / n, v1 = (j + 1) / n;
      P.quad(at(u0 * A.l, A.y + up(u0, v0), s * A.w), at(u1 * A.l, A.y + up(u1, v0), s * A.w), at(u1 * B.l, B.y + up(u1, v1), s * B.w), at(u0 * B.l, B.y + up(u0, v1), s * B.w), 1, [u0 * A.l, u1 * A.l, u1 * B.l, u0 * B.l]);
      P.quad(at(s * A.l, A.y + up(u0, v0), u0 * A.w), at(s * A.l, A.y + up(u1, v0), u1 * A.w), at(s * B.l, B.y + up(u1, v1), u1 * B.w), at(s * B.l, B.y + up(u0, v1), u0 * B.w), 1, [u0 * A.w, u1 * A.w, u1 * B.w, u0 * B.w]); }
    for (const s of [-1, 1]) { const e = [], f = []; for (let i = 0; i <= 12; i++) { const u = i / 6 - 1; e.push(at(u * el, y1 - .3 + up(u, 0), s * ew)); f.push(at(s * el, y1 - .3 + up(u, 0), u * ew)); } P.poly(e, 1.5); P.poly(f, 1.5);
      for (const t of [-1, 1]) { const g = []; for (let j = 0; j <= n; j++) { const A = pr(j / n); g.push(at(s * A.l, A.y + up(1, j / n) + .1, t * A.w)); } P.poly(g, 1.2); }
      for (let x = -rl; x <= rl; x += 1.1) { const g = []; for (let j = 0; j <= n; j += 2) { const A = pr(j / n); g.push(at(x, A.y + .05, s * A.w)); } P.poly(g, .45); } }
    P.line(at(-rl, y1 - .3 + rise, 0), at(rl, y1 - .3 + rise, 0), 2);
  };
  const bl = L - over, bw = W - over;
  if (two) { tier(bl, bw, 0, h * .33, L, W, h * .13, bl - 1, bw - 1); tier(bl - 1.6, bw - 1.6, h * .42, h * .6, L - .4, W - .4, h * .43, L - W * .75, .3); } else tier(bl, bw, 0, h * .46, L, W, h * .57, L - W * .75, .3);
  return P;
}
