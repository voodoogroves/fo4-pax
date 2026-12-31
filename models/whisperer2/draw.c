/* Offline picture of a scene of textured triangles: alpha test, one sun with shadow, ambient occlusion from many shadow maps.
   draw SCENE OUT.ppm W H   (scene written by scene.py). Built by scene.py with cc -O3 -fopenmp. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef struct { float p[3][3], uv[3][2], n[3][3], glow; int tex; unsigned char col[4]; } Tri;
typedef struct { int w, h; unsigned char *px; float mean; } Tex;
typedef struct { float o[3], r[3], u[3], f[3], half, persp; int x, y, w, h; } Cam;
static Tri *T; static Tex *X; static int nt, nx, nc; static Cam *C; static float bg[3];
static float dot(const float *a, const float *b) { return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]; }
static void nrm(float *a) { float l = sqrtf(dot(a,a)); if (l < 1e-9f) l = 1; for (int i=0;i<3;i++) a[i]/=l; }
static void texel(const Tex *t, float u, float v, unsigned char *o) {
  int x=(int)floorf((u-floorf(u))*t->w), y=(int)floorf((v-floorf(v))*t->h);
  if (x>=t->w) x=t->w-1; if (y>=t->h) y=t->h-1; memcpy(o, t->px+4*(y*t->w+x), 4); }
#define SM 1024
static float lo[3], hi[3], mid[3], rad;
typedef struct { float r[3], u[3], f[3]; float *z; } Map;
static void basis(Map *m) { float up[3]={0,0,1}; if (fabsf(m->f[2])>.95f) { up[0]=1; up[2]=0; }
  m->r[0]=m->f[1]*up[2]-m->f[2]*up[1]; m->r[1]=m->f[2]*up[0]-m->f[0]*up[2]; m->r[2]=m->f[0]*up[1]-m->f[1]*up[0]; nrm(m->r);
  m->u[0]=m->r[1]*m->f[2]-m->r[2]*m->f[1]; m->u[1]=m->r[2]*m->f[0]-m->r[0]*m->f[2]; m->u[2]=m->r[0]*m->f[1]-m->r[1]*m->f[0]; }
static void into(const Map *m, const float *p, float *o) { float d[3]={p[0]-mid[0],p[1]-mid[1],p[2]-mid[2]}; float s=SM*.49f/rad;
  o[0]=SM*.5f+dot(d,m->r)*s; o[1]=SM*.5f-dot(d,m->u)*s; o[2]=dot(d,m->f); }
static void shade_map(Map *m) {
  basis(m); m->z=malloc(sizeof(float)*SM*SM); for (int i=0;i<SM*SM;i++) m->z[i]=1e9f;
  for (int i=0;i<nt;i++) { Tri *t=T+i; float q[3][3]; for (int k=0;k<3;k++) into(m,t->p[k],q[k]);
    float a=(q[1][0]-q[0][0])*(q[2][1]-q[0][1])-(q[2][0]-q[0][0])*(q[1][1]-q[0][1]); if (fabsf(a)<1e-9f) continue;
    int x0=fmaxf(0,fminf(q[0][0],fminf(q[1][0],q[2][0]))),x1=fminf(SM-1,fmaxf(q[0][0],fmaxf(q[1][0],q[2][0])));
    int y0=fmaxf(0,fminf(q[0][1],fminf(q[1][1],q[2][1]))),y1=fminf(SM-1,fmaxf(q[0][1],fmaxf(q[1][1],q[2][1])));
    for (int y=y0;y<=y1;y++) for (int x=x0;x<=x1;x++) { float px=x+.5f,py=y+.5f;
      float b=((px-q[0][0])*(q[2][1]-q[0][1])-(q[2][0]-q[0][0])*(py-q[0][1]))/a, c=((q[1][0]-q[0][0])*(py-q[0][1])-(px-q[0][0])*(q[1][1]-q[0][1]))/a;
      if (b<0||c<0||b+c>1) continue; float z=q[0][2]+b*(q[1][2]-q[0][2])+c*(q[2][2]-q[0][2]); if (z>=m->z[y*SM+x]) continue;
      if (t->tex>=0) { unsigned char o[4]; float e=1-b-c; texel(X+t->tex,e*t->uv[0][0]+b*t->uv[1][0]+c*t->uv[2][0],e*t->uv[0][1]+b*t->uv[1][1]+c*t->uv[2][1],o); if (o[3]<100) continue; }
      m->z[y*SM+x]=z; } } }
static float lit(const Map *m, const float *p, float bias) { float q[3]; into(m,p,q); int x=q[0],y=q[1]; if (x<0||y<0||x>=SM||y>=SM) return 1; return q[2]-bias<m->z[y*SM+x]; }
int main(int c, char **v) {
  FILE *f=fopen(v[1],"rb"); if (!f) return 1; int W=atoi(v[3]),H=atoi(v[4]); int ok=fread(&nx,4,1,f); X=calloc(nx+1,sizeof(Tex));
  for (int i=0;i<nx;i++) { ok+=fread(&X[i].w,4,2,f); X[i].px=malloc(4*X[i].w*X[i].h); ok+=fread(X[i].px,4,X[i].w*X[i].h,f); }
  ok+=fread(&nt,4,1,f); T=malloc(sizeof(Tri)*nt); ok+=fread(T,sizeof(Tri),nt,f); ok+=fread(&nc,4,1,f); C=malloc(sizeof(Cam)*nc); ok+=fread(C,sizeof(Cam),nc,f); ok+=fread(bg,4,3,f); fclose(f);
  for (int k=0;k<3;k++) { lo[k]=1e9; hi[k]=-1e9; } for (int i=0;i<nt;i++) for (int j=0;j<3;j++) for (int k=0;k<3;k++) { lo[k]=fminf(lo[k],T[i].p[j][k]); hi[k]=fmaxf(hi[k],T[i].p[j][k]); }
  for (int k=0;k<3;k++) { mid[k]=(lo[k]+hi[k])/2; rad+=(hi[k]-lo[k])*(hi[k]-lo[k])/4; } rad=sqrtf(rad);
  enum { N=72 }; static Map M[N]; for (int i=0;i<N;i++) { float z=1-1.25f*(i+.5f)/N, r=sqrtf(1-z*z), a=i*2.39996f; M[i].f[0]=-r*cosf(a); M[i].f[1]=-r*sinf(a); M[i].f[2]=-z; }
  #pragma omp parallel for schedule(dynamic)
  for (int i=0;i<N;i++) shade_map(M+i);
  float bias=rad*.006f; unsigned char *out=malloc(3*W*H); for (int i=0;i<W*H;i++) for (int k=0;k<3;k++) out[3*i+k]=bg[k];
  for (int q=0;q<nc;q++) { Cam *K=C+q; const int S=2; int w=K->w*S,h=K->h*S; float *z=malloc(4*w*h); int *id=malloc(4*w*h); float *bb=malloc(8*w*h); for (int i=0;i<w*h;i++) { z[i]=1e9; id[i]=-1; }
    float sc=h*.5f/K->half; float (*P)[3][3]=malloc(sizeof(float)*9*nt);
    #pragma omp parallel for
    for (int i=0;i<nt;i++) for (int k=0;k<3;k++) { float d[3]; for (int j=0;j<3;j++) d[j]=T[i].p[k][j]-K->o[j]; float e=dot(d,K->f), g=K->persp>0?K->persp/(K->persp+e):1; P[i][k][0]=w*.5f+dot(d,K->r)*sc*g; P[i][k][1]=h*.5f-dot(d,K->u)*sc*g; P[i][k][2]=e; }
    #pragma omp parallel for schedule(static)
    for (int band=0;band<16;band++) { int b0=h*band/16,b1=h*(band+1)/16-1; for (int i=0;i<nt;i++) { float (*s)[3]=P[i]; Tri *t=T+i;
      float a=(s[1][0]-s[0][0])*(s[2][1]-s[0][1])-(s[2][0]-s[0][0])*(s[1][1]-s[0][1]); if (fabsf(a)<1e-9f) continue; if (K->persp>0&&(s[0][2]<-K->persp*.9f)) continue;
      int x0=fmaxf(0,fminf(s[0][0],fminf(s[1][0],s[2][0]))),x1=fminf(w-1,fmaxf(s[0][0],fmaxf(s[1][0],s[2][0]))),y0=fmaxf(b0,fminf(s[0][1],fminf(s[1][1],s[2][1]))),y1=fminf(b1,fmaxf(s[0][1],fmaxf(s[1][1],s[2][1])));
      for (int y=y0;y<=y1;y++) for (int x=x0;x<=x1;x++) { float px=x+.5f,py=y+.5f; float b=((px-s[0][0])*(s[2][1]-s[0][1])-(s[2][0]-s[0][0])*(py-s[0][1]))/a, e=((s[1][0]-s[0][0])*(py-s[0][1])-(px-s[0][0])*(s[1][1]-s[0][1]))/a;
        if (b<0||e<0||b+e>1) continue; float d=s[0][2]+b*(s[1][2]-s[0][2])+e*(s[2][2]-s[0][2]); int o=y*w+x; if (d>=z[o]) continue;
        if (t->tex>=0) { unsigned char q4[4]; float g=1-b-e; texel(X+t->tex,g*t->uv[0][0]+b*t->uv[1][0]+e*t->uv[2][0],g*t->uv[0][1]+b*t->uv[1][1]+e*t->uv[2][1],q4); if (q4[3]<100) continue; }
        z[o]=d; id[o]=i; bb[2*o]=b; bb[2*o+1]=e; } } }
    float sun[3],rim[3]; for (int k=0;k<3;k++) { sun[k]=-.45f*K->r[k]+.55f*K->u[k]-.7f*K->f[k]; rim[k]=.7f*K->r[k]+.45f*K->u[k]+.55f*K->f[k]; } nrm(sun); nrm(rim); Map L={.f={-sun[0],-sun[1],-sun[2]}}; shade_map(&L);
    #pragma omp parallel for schedule(dynamic,8)
    for (int y=0;y<K->h;y++) for (int x=0;x<K->w;x++) { float acc[3]={0,0,0}; for (int j=0;j<S*S;j++) { int o=(y*S+j/S)*w+x*S+j%S; int i=id[o]; if (i<0) { for (int k=0;k<3;k++) acc[k]+=bg[k]/255*bg[k]/255; continue; }
        Tri *t=T+i; float b=bb[2*o],e=bb[2*o+1],g=1-b-e,p[3],n[3]; for (int k=0;k<3;k++) { p[k]=g*t->p[0][k]+b*t->p[1][k]+e*t->p[2][k]; n[k]=g*t->n[0][k]+b*t->n[1][k]+e*t->n[2][k]; } nrm(n); if (dot(n,K->f)>0) for (int k=0;k<3;k++) n[k]=-n[k];
        unsigned char q4[4]={255,255,255,255}; if (t->tex>=0) texel(X+t->tex,g*t->uv[0][0]+b*t->uv[1][0]+e*t->uv[2][0],g*t->uv[0][1]+b*t->uv[1][1]+e*t->uv[2][1],q4);
        float s=0,sw=0,pp[3]; for (int k=0;k<3;k++) pp[k]=p[k]+n[k]*bias*.8f; for (int m=0;m<N;m++) { float d=-dot(n,M[m].f); if (d<=0) continue; sw+=d; s+=d*lit(M+m,pp,bias); } float ao=sw>0?s/sw:0; ao=.06f+.94f*ao;
        float ds=dot(n,sun); ds=ds>0?ds*lit(&L,pp,bias):0; float dr=dot(n,rim); dr=dr>0?dr:0;
        for (int k=0;k<3;k++) { float a=q4[k]/255.f*t->col[k]/255.f; a*=a; float amb[3]={.62f,.68f,.78f},key[3]={1.55f,1.42f,1.2f}; acc[k]+=a*(amb[k]*ao+key[k]*ds+.35f*dr*ao)+a*t->glow; } }
      for (int k=0;k<3;k++) { float a=sqrtf(acc[k]/(S*S))*255; out[3*((K->y+y)*W+K->x+x)+k]=a>255?255:a; } }
    free(z); free(id); free(bb); free(P); free(L.z); }
  f=fopen(v[2],"wb"); fprintf(f,"P6 %d %d 255\n",W,H); fwrite(out,3,W*H,f); fclose(f); return 0; }
