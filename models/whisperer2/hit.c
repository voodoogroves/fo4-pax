/* Nearest hits of rays on one armor piece set. cc -O3 -shared -fPIC -fopenmp. tris: n x 9 floats; rays: m x 6 (origin, unit direction); out: distance or -1 */
#include <math.h>
void hits(const float *t, int n, const float *r, int m, float *out) {
  #pragma omp parallel for schedule(static)
  for (int i = 0; i < m; i++) { const float *o = r + 6*i, *d = o + 3; float best = 1e9f;
    for (int k = 0; k < n; k++) { const float *a = t + 9*k; float e[3], f[3], s[3], h[3], q[3];
      for (int j = 0; j < 3; j++) { e[j] = a[3+j]-a[j]; f[j] = a[6+j]-a[j]; s[j] = o[j]-a[j]; }
      h[0]=d[1]*f[2]-d[2]*f[1]; h[1]=d[2]*f[0]-d[0]*f[2]; h[2]=d[0]*f[1]-d[1]*f[0]; float det=e[0]*h[0]+e[1]*h[1]+e[2]*h[2]; if (fabsf(det)<1e-9f) continue;
      float u=(s[0]*h[0]+s[1]*h[1]+s[2]*h[2])/det; if (u<0||u>1) continue; q[0]=s[1]*e[2]-s[2]*e[1]; q[1]=s[2]*e[0]-s[0]*e[2]; q[2]=s[0]*e[1]-s[1]*e[0];
      float v=(d[0]*q[0]+d[1]*q[1]+d[2]*q[2])/det; if (v<0||u+v>1) continue; float x=(f[0]*q[0]+f[1]*q[1]+f[2]*q[2])/det; if (x>0&&x<best) best=x; }
    out[i] = best < 1e8f ? best : -1; } }
