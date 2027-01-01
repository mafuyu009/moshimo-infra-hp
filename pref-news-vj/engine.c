// 粒子＋ポリゴンの描画。リニアな float 画像に足し込む。
// gcc -O3 -march=native -ffast-math -shared -fPIC engine.c -o engine.so -lm
#include <math.h>
#include <stdint.h>
#define MIN(a,b) ((a)<(b)?(a):(b))
#define MAX(a,b) ((a)>(b)?(a):(b))

// 三角形: v = [sx,sy,z]*3 を nt 個。奥行きだけでなく面の色も塗る。
void raster(int nt, const float *v, const float *col, int W, int H, float *img, float *zb) {
  for (int t = 0; t < nt; t++) {
    const float *p = v + 9 * t;
    if (p[2] < 2.f || p[5] < 2.f || p[8] < 2.f) continue;
    float x0 = p[0], y0 = p[1], x1 = p[3], y1 = p[4], x2 = p[6], y2 = p[7];
    float area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0);
    if (fabsf(area) < 1e-4f) continue;
    int xa = MAX(0, (int)floorf(MIN(x0, MIN(x1, x2)))), xb = MIN(W - 1, (int)ceilf(MAX(x0, MAX(x1, x2))));
    int ya = MAX(0, (int)floorf(MIN(y0, MIN(y1, y2)))), yb = MIN(H - 1, (int)ceilf(MAX(y0, MAX(y1, y2))));
    float ia = 1.f / area, iz0 = 1.f / p[2], iz1 = 1.f / p[5], iz2 = 1.f / p[8];
    for (int y = ya; y <= yb; y++) {
      float py = y + .5f;
      for (int x = xa; x <= xb; x++) {
        float px = x + .5f;
        float w0 = ((x1 - px) * (y2 - py) - (x2 - px) * (y1 - py)) * ia;
        float w1 = ((x2 - px) * (y0 - py) - (x0 - px) * (y2 - py)) * ia;
        float w2 = 1.f - w0 - w1;
        if (w0 < -1e-4f || w1 < -1e-4f || w2 < -1e-4f) continue;
        float z = 1.f / (w0 * iz0 + w1 * iz1 + w2 * iz2);
        int i = y * W + x;
        if (z < zb[i]) {
          zb[i] = z;
          img[3 * i] = col[3 * t]; img[3 * i + 1] = col[3 * t + 1]; img[3 * i + 2] = col[3 * t + 2];
        }
      }
    }
  }
}

// 面の番号と奥行きだけを書く。色は後で画素ごとに計算する。
void rasterid(int nt, const float *v, const int32_t *id, int W, int H, int32_t *ib, float *zb) {
  for (int t = 0; t < nt; t++) {
    const float *p = v + 9 * t;
    if (p[2] < 2.f || p[5] < 2.f || p[8] < 2.f) continue;
    float x0 = p[0], y0 = p[1], x1 = p[3], y1 = p[4], x2 = p[6], y2 = p[7], area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0);
    if (fabsf(area) < 1e-4f) continue;
    int xa = MAX(0, (int)floorf(MIN(x0, MIN(x1, x2)))), xb = MIN(W - 1, (int)ceilf(MAX(x0, MAX(x1, x2))));
    int ya = MAX(0, (int)floorf(MIN(y0, MIN(y1, y2)))), yb = MIN(H - 1, (int)ceilf(MAX(y0, MAX(y1, y2))));
    float ia = 1.f / area, i0 = 1.f / p[2], i1 = 1.f / p[5], i2 = 1.f / p[8];
    for (int y = ya; y <= yb; y++) for (int x = xa; x <= xb; x++) {
      float px = x + .5f, py = y + .5f, w0 = ((x1 - px) * (y2 - py) - (x2 - px) * (y1 - py)) * ia, w1 = ((x2 - px) * (y0 - py) - (x0 - px) * (y2 - py)) * ia, w2 = 1.f - w0 - w1;
      if (w0 < -1e-4f || w1 < -1e-4f || w2 < -1e-4f) continue;
      float z = 1.f / (w0 * i0 + w1 * i1 + w2 * i2); int i = y * W + x;
      if (z < zb[i]) { zb[i] = z; ib[i] = id[t]; }
    }
  }
}

static inline void dab(float x, float y, float r, const float *c, float e, int W, int H, float *img) {
  if (r < 0.95f) {                       // 小さい粒はバイリニア
    int xi = (int)floorf(x - .5f), yi = (int)floorf(y - .5f);
    if (xi < 0 || yi < 0 || xi >= W - 1 || yi >= H - 1) return;
    float fx = x - .5f - xi, fy = y - .5f - yi;
    float w[4] = {(1 - fx) * (1 - fy) * e, fx * (1 - fy) * e, (1 - fx) * fy * e, fx * fy * e};
    int id[4] = {yi * W + xi, yi * W + xi + 1, (yi + 1) * W + xi, (yi + 1) * W + xi + 1};
    for (int k = 0; k < 4; k++) for (int q = 0; q < 3; q++) img[3 * id[k] + q] += w[k] * c[q];
    return;
  }
  float R = r * 1.25f, iR2 = 1.f / (R * R), nrm = e * 3.f / (3.14159f * R * R);
  int xa = MAX(0, (int)floorf(x - R)), xb = MIN(W - 1, (int)ceilf(x + R));
  int ya = MAX(0, (int)floorf(y - R)), yb = MIN(H - 1, (int)ceilf(y + R));
  for (int yy = ya; yy <= yb; yy++) for (int xx = xa; xx <= xb; xx++) {
    float dx = xx + .5f - x, dy = yy + .5f - y, q = 1.f - (dx * dx + dy * dy) * iR2;
    if (q <= 0) continue;
    float w = q * q * nrm; int i = 3 * (yy * W + xx);
    img[i] += w * c[0]; img[i + 1] += w * c[1]; img[i + 2] += w * c[2];
  }
}

// 粒: p0→p1 (シャッターの間の移動)を線状に散らして描く。xray!=0 は奥行き判定なし。
void grains(int n, const float *p0, const float *p1, const float *col, const float *rad,
            const uint8_t *xray, int W, int H, float *img, const float *zb, float eps) {
  for (int k = 0; k < n; k++) {
    const float *a = p0 + 3 * k, *b = p1 + 3 * k, *c = col + 3 * k;
    if (a[2] < 4.f || b[2] < 4.f) continue;
    if (c[0] + c[1] + c[2] < 1e-5f) continue;
    float dx = b[0] - a[0], dy = b[1] - a[1], L = sqrtf(dx * dx + dy * dy);
    if (L > 260.f) continue;
    float r = rad[k];
    int m = 1 + (int)(L / MAX(1.f, r * .9f)); if (m > 40) m = 40;
    float e = 1.f / m;
    for (int s = 0; s < m; s++) {
      float u = m == 1 ? .5f : (s + .5f) / m;
      float x = a[0] + dx * u, y = a[1] + dy * u, z = a[2] + (b[2] - a[2]) * u;
      if (x < -20 || y < -20 || x > W + 20 || y > H + 20) continue;
      int xi = MIN(W - 1, MAX(0, (int)x)), yi = MIN(H - 1, MAX(0, (int)y));
      if (!xray[k] && z > zb[yi * W + xi] + eps) continue;
      dab(x, y, r, c, e, W, H, img);
    }
  }
}

// アンチエイリアス付きの線分を、表示画像(0..1)の上にアルファ合成する。
void aaline(float x0, float y0, float x1, float y1, float w, const float *c, float al, int W, int H, float *img) {
  float dx = x1 - x0, dy = y1 - y0, L2 = dx * dx + dy * dy; if (L2 < 1e-6f) return;
  int xa = MAX(0, (int)(MIN(x0, x1) - w - 1)), xb = MIN(W - 1, (int)(MAX(x0, x1) + w + 1));
  int ya = MAX(0, (int)(MIN(y0, y1) - w - 1)), yb = MIN(H - 1, (int)(MAX(y0, y1) + w + 1));
  for (int y = ya; y <= yb; y++) for (int x = xa; x <= xb; x++) {
    float px = x + .5f - x0, py = y + .5f - y0, u = (px * dx + py * dy) / L2;
    u = u < 0 ? 0 : u > 1 ? 1 : u;
    float ex = px - u * dx, ey = py - u * dy, d = sqrtf(ex * ex + ey * ey), q = w * .5f + .5f - d;
    if (q <= 0) continue; if (q > 1) q = 1;
    float A = q * al; int i = 3 * (y * W + x);
    for (int k = 0; k < 3; k++) img[i + k] += (c[k] - img[i + k]) * A;
  }
}

// 奥行き判定つきの線。p=[x0,y0,z0,x1,y1,z1]。明るい方を残す合成なので、線が重なっても白飛びしない。
void zlines(int n, const float *p, const float *col, const float *wd, const uint8_t *xray, int W, int H, float *img, const float *zb, float eps, float rel) {
  for (int k = 0; k < n; k++) {
    const float *a = p + 6 * k, *c = col + 3 * k;
    float m = MAX(c[0], MAX(c[1], c[2])); if (m < .004f) continue;
    float x0 = a[0], y0 = a[1], x1 = a[3], y1 = a[4], i0 = 1.f / a[2], i1 = 1.f / a[5];
    if (MAX(x0, x1) < -4 || MAX(y0, y1) < -4 || MIN(x0, x1) > W + 4 || MIN(y0, y1) > H + 4) continue;
    float dx = x1 - x0, dy = y1 - y0; int sx = fabsf(dx) >= fabsf(dy);
    float L = sx ? dx : dy; if (fabsf(L) < 1e-3f) continue;
    if (L < 0) { float t; t = x0; x0 = x1; x1 = t; t = y0; y0 = y1; y1 = t; t = i0; i0 = i1; i1 = t; dx = -dx; dy = -dy; L = -L; }
    float s0 = sx ? x0 : y0, s1 = sx ? x1 : y1, g = (sx ? dy : dx) / L, cs = 1.f / sqrtf(1 + g * g), hw = wd[k] * .5f + .5f, ex = hw / cs;
    int lim = sx ? W : H, lm2 = sx ? H : W;
    int a0 = MAX(0, (int)floorf(s0)), a1 = MIN(lim - 1, (int)floorf(s1));
    for (int s = a0; s <= a1; s++) {
      float u = (s + .5f - s0) / L; u = u < 0 ? 0 : u > 1 ? 1 : u;
      float cap = MIN(1.f, MIN(s + 1.f, s1) - MAX((float)s, s0)); if (cap <= 0) continue;
      float q = (sx ? y0 : x0) + g * (s + .5f - s0), z = 1.f / (i0 + (i1 - i0) * u);
      int b0 = MAX(0, (int)floorf(q - ex)), b1 = MIN(lm2 - 1, (int)floorf(q + ex));
      for (int b = b0; b <= b1; b++) {
        float cv = hw - fabsf(b + .5f - q) * cs; if (cv <= 0) continue; if (cv > 1) cv = 1; cv *= cap;
        int i = sx ? b * W + s : s * W + b;
        if (!xray[k] && z > zb[i] * (1 + rel) + eps) continue;
        for (int j = 0; j < 3; j++) { float v = c[j] * cv; if (v > img[3 * i + j]) img[3 * i + j] = v; }
      }
    }
  }
}

/* 動きのぶれ: シャッターが開いている間の K 台のカメラで、同じ地面が画面のどこに見えるか（3x3行列 M）をたどり、n 回重ねる */
void zblur(const float *img, int W, int H, const double *M, int K, int n, const float *jit, float *out) {
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
        float px[8], py[8], a[3] = {0, 0, 0}, tot = 0; int o = y * W + x;
        for (int k = 0; k < K; k++) { const double *m = M + 9 * k; double w = m[6] * x + m[7] * y + m[8]; if (w < 1e-6 && w > -1e-6) w = 1e-6; px[k] = (m[0] * x + m[1] * y + m[2]) / w; py[k] = (m[3] * x + m[4] * y + m[5]) / w; }
        for (int s = 0; s < n; s++) {
            float t = (s + jit[o]) / n * (K - 1); int i = (int)t; if (i > K - 2) i = K - 2; t -= i;
            float u = px[i] + (px[i + 1] - px[i]) * t - .5f, v = py[i] + (py[i + 1] - py[i]) * t - .5f, wt = (u >= -.5f && u < W - .5f && v >= -.5f && v < H - .5f) ? 1.f : 1e-4f;
            if (!(u > 0)) u = 0; if (u > W - 1.01f) u = W - 1.01f; if (!(v > 0)) v = 0; if (v > H - 1.01f) v = H - 1.01f;
            int i0 = (int)u, j0 = (int)v; float fx = u - i0, fy = v - j0; const float *p = img + 3 * (j0 * W + i0), *q = p + 3 * W;
            for (int c = 0; c < 3; c++) a[c] += wt * ((p[c] * (1 - fx) + p[c + 3] * fx) * (1 - fy) + (q[c] * (1 - fx) + q[c + 3] * fx) * fy);
            tot += wt;
        }
        for (int c = 0; c < 3; c++) out[3 * o + c] = a[c] / tot;
    }
}
