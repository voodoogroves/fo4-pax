/* Carve one armor texture out of stone: kingstone IN OUT, both written and read by kingstone.py.
   The stone is laid on in space, from three sides, and the cracks are the walls between cells in space, so neither breaks at the texture's seams. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef struct { float p[3][3], n[3][3], uv[3][2]; } Tri;
static float clampf(float v, float a, float b) { return v<a?a:v>b?b:v; }
static float step_(float a, float b, float v) { v=clampf((v-a)/(b-a),0,1); return v*v*(3-2*v); }
static float hash(int x, int y, int z, int k) { unsigned h=x*374761393u+y*668265263u+z*2147483647u+k*1274126177u; h=(h^(h>>13))*1274126177u; h^=h>>16; h*=2246822519u; h^=h>>13; return (h&0xffffff)/16777216.f; }
static float noise(const float *p, float size, int k) { float q[3]; int c[3]; for (int i=0;i<3;i++) { float v=p[i]/size; c[i]=floorf(v); q[i]=v-c[i]; q[i]=q[i]*q[i]*(3-2*q[i]); }
  float s=0; for (int i=0;i<8;i++) s+=hash(c[0]+(i&1),c[1]+(i>>1&1),c[2]+(i>>2),k)*((i&1)?q[0]:1-q[0])*((i>>1&1)?q[1]:1-q[1])*((i>>2)?q[2]:1-q[2]); return s; }
/* how far a point is from the nearest wall between two cells */
static float wall(const float *p, float size, int k) { int c[3]; float a[3]={0,0,0}, best=1e9; for (int i=0;i<3;i++) c[i]=floorf(p[i]/size);
  float s[125][3]; int n=0; for (int x=-2;x<3;x++) for (int y=-2;y<3;y++) for (int z=-2;z<3;z++,n++) { for (int i=0;i<3;i++) { int o[3]={x,y,z}; s[n][i]=(c[i]+o[i]+hash(c[0]+x,c[1]+y,c[2]+z,k+i))*size-p[i]; }
    float d=s[n][0]*s[n][0]+s[n][1]*s[n][1]+s[n][2]*s[n][2]; if (d<best) { best=d; memcpy(a,s[n],12); } }
  float w=1e9; for (int j=0;j<n;j++) { float e[3],l=0,d=0; for (int i=0;i<3;i++) { e[i]=s[j][i]-a[i]; l+=e[i]*e[i]; } if (l<1e-6f) continue; l=sqrtf(l); for (int i=0;i<3;i++) d+=(s[j][i]+a[i])*.5f*e[i]/l; if (d<w) w=d; }
  return w; }
static int M; static unsigned char *stone;
static void sample(float u, float v, float *o) { u=(u-floorf(u))*M-.5f; v=(v-floorf(v))*M-.5f; int x=floorf(u),y=floorf(v); u-=x; v-=y;
  for (int k=0;k<3;k++) { float s=0; for (int i=0;i<4;i++) s+=stone[3*(((y+(i>>1)+M)%M)*M+(x+(i&1)+M)%M)+k]*((i&1)?u:1-u)*((i>>1)?v:1-v); o[k]=s; } }
/* kingstone bc1 N IN OUT: rgba to BC1 with its mip levels. kingstone bc5 N IN OUT RGBA STRENGTH DOWN: the game's bumps (rgb) with our cracks (the fourth channel of a
   texture twice the size) cut into them; DOWN: 1 if green points down the texture, -1 if up. */
static void bc4(const unsigned char *b, unsigned char *o) { int hi=0,lo=255; for (int i=0;i<16;i++) { if (b[i]>hi) hi=b[i]; if (b[i]<lo) lo=b[i]; } o[0]=hi; o[1]=lo; unsigned long long w=0;
  if (hi>lo) for (int i=0;i<16;i++) { int k=(int)((hi-b[i])*7.f/(hi-lo)+.5f); unsigned long long q=k==0?0:k==7?1:k+1; w|=q<<(3*i); } for (int i=0;i<6;i++) o[2+i]=w>>(8*i); }
static void bc1(unsigned char b[16][3], unsigned char *o) { float m[3]={0,0,0},x[3]={1,1,1}; for (int i=0;i<16;i++) for (int k=0;k<3;k++) m[k]+=b[i][k]/16.f;
  for (int r=0;r<6;r++) { float n[3]={0,0,0}; for (int i=0;i<16;i++) { float d=0; for (int k=0;k<3;k++) d+=(b[i][k]-m[k])*x[k]; for (int k=0;k<3;k++) n[k]+=d*(b[i][k]-m[k]); } float l=sqrtf(n[0]*n[0]+n[1]*n[1]+n[2]*n[2]); if (l<1e-6f) break; for (int k=0;k<3;k++) x[k]=n[k]/l; }
  float hi=-1e9,lo=1e9; for (int i=0;i<16;i++) { float d=0; for (int k=0;k<3;k++) d+=(b[i][k]-m[k])*x[k]; hi=fmaxf(hi,d); lo=fminf(lo,d); } float in=(hi-lo)/16; hi-=in; lo+=in;
  int e[2]; for (int j=0;j<2;j++) { float t=j?lo:hi; int q[3]; for (int k=0;k<3;k++) { float top=k==1?63:31; q[k]=clampf((m[k]+t*x[k])*top/255+.5f,0,top); } e[j]=q[0]<<11|q[1]<<5|q[2]; }
  if (e[0]<e[1]) { int t=e[0]; e[0]=e[1]; e[1]=t; } unsigned w=0; if (e[0]!=e[1]) { float p[4][3]; for (int j=0;j<2;j++) { p[j][0]=(e[j]>>11)*255/31.f; p[j][1]=(e[j]>>5&63)*255/63.f; p[j][2]=(e[j]&31)*255/31.f; }
    for (int k=0;k<3;k++) { p[2][k]=(2*p[0][k]+p[1][k])/3; p[3][k]=(p[0][k]+2*p[1][k])/3; } for (int i=0;i<16;i++) { float best=1e9; int at=0; for (int j=0;j<4;j++) { float d=0; for (int k=0;k<3;k++) d+=(b[i][k]-p[j][k])*(b[i][k]-p[j][k]); if (d<best) { best=d; at=j; } } w|=(unsigned)at<<(2*i); } }
  o[0]=e[0]; o[1]=e[0]>>8; o[2]=e[1]; o[3]=e[1]>>8; for (int i=0;i<4;i++) o[4+i]=w>>(8*i); }
static int pack(int c, char **v) { int five=!strcmp(v[1],"bc5"),n=atoi(v[2]),ch=five?3:4; unsigned char *p=malloc(n*n*ch); FILE *f=fopen(v[3],"rb"); if (!f||fread(p,ch,n*n,f)!=n*n) return 1; fclose(f);
  if (five) { unsigned char *q=malloc(16*n*n); f=fopen(v[5],"rb"); if (!f||fread(q,4,4*n*n,f)!=4*n*n) return 1; fclose(f); float s=atof(v[6]),down=atof(v[7]),*h=malloc(4*n*n);
    for (int y=0;y<n;y++) for (int x=0;x<n;x++) { int a=4*(2*y*2*n+2*x)+3; h[y*n+x]=-(q[a]+q[a+4]+q[a+8*n]+q[a+8*n+4])/1020.f; }
    for (int y=0;y<n;y++) for (int x=0;x<n;x++) { int i=y*n+x; float dx=h[y*n+(x+1<n?x+1:x)]-h[y*n+(x?x-1:x)], dy=h[(y+1<n?y+1:y)*n+x]-h[(y?y-1:y)*n+x]; if (dx==0&&dy==0) continue;
      float a=p[3*i]/127.5f-1-s*dx,b=p[3*i+1]/127.5f-1-s*dy*down,l=sqrtf(a*a+b*b); if (l>.95f) { a*=.95f/l; b*=.95f/l; } p[3*i]=clampf((a+1)*127.5f+.5f,0,255); p[3*i+1]=clampf((b+1)*127.5f+.5f,0,255); } }
  f=fopen(v[4],"wb"); for (;;n/=2) { int w=n<4?1:n/4,z=five?16:8; unsigned char *o=malloc(w*w*z);
    #pragma omp parallel for
    for (int by=0;by<w;by++) for (int bx=0;bx<w;bx++) { unsigned char b[16][3],r[2][16]; for (int i=0;i<16;i++) { int x=bx*4+i%4,y=by*4+i/4; if (x>=n) x=n-1; if (y>=n) y=n-1; for (int k=0;k<3;k++) b[i][k]=p[ch*(y*n+x)+k]; r[0][i]=b[i][0]; r[1][i]=b[i][1]; }
      if (five) { bc4(r[0],o+16*(by*w+bx)); bc4(r[1],o+16*(by*w+bx)+8); } else bc1(b,o+8*(by*w+bx)); }
    fwrite(o,z,w*w,f); free(o); if (n==1) break;
    for (int y=0;y<n/2;y++) for (int x=0;x<n/2;x++) for (int k=0;k<ch;k++) { int a=ch*(2*y*n+2*x)+k; int t=p[a]+p[a+ch]+p[a+ch*n]+p[a+ch*n+ch]; p[ch*(y*(n/2)+x)+k]=(t+2)/4; } }
  fclose(f); return 0; }
int main(int c, char **v) { if (c>4) return pack(c,v); FILE *f=fopen(v[1],"rb"); if (!f) return 1; int N,nt,ok=0; float B[3],K[6]; ok+=fread(&N,4,1,f); ok+=fread(&M,4,1,f); ok+=fread(&nt,4,1,f); ok+=fread(B,4,3,f); ok+=fread(K,4,6,f);
  /* K: size of one stone tile, contrast, how much of the stone's own hue, width of the cracks, how many, dust */
  Tri *T=malloc(sizeof(Tri)*nt); ok+=fread(T,sizeof(Tri),nt,f); unsigned char *mask=malloc(N*N), *bump=malloc(3*N*N); stone=malloc(3*M*M);
  ok+=fread(mask,1,N*N,f); ok+=fread(bump,1,3*N*N,f); ok+=fread(stone,1,3*M*M,f); fclose(f);
  double mean[3]={0,0,0}; for (int i=0;i<M*M;i++) for (int k=0;k<3;k++) mean[k]+=stone[3*i+k]; float g=0; for (int k=0;k<3;k++) { mean[k]/=(double)M*M; g+=mean[k]/3; }
  unsigned char *out=calloc(4,N*N), *glow=calloc(4,N*N), *hit=calloc(1,N*N); float unit=N/1024.f;
  int *own=malloc(4*N*N); for (int i=0;i<N*N;i++) own[i]=-1;
  for (int t=0;t<nt;t++) { float (*u)[2]=T[t].uv; float s[3][2]; for (int i=0;i<3;i++) for (int k=0;k<2;k++) s[i][k]=u[i][k]*N;
    float a=(s[1][0]-s[0][0])*(s[2][1]-s[0][1])-(s[2][0]-s[0][0])*(s[1][1]-s[0][1]); if (fabsf(a)<1e-6f) continue;
    int x0=fmaxf(0,fminf(s[0][0],fminf(s[1][0],s[2][0]))-1),x1=fminf(N-1,fmaxf(s[0][0],fmaxf(s[1][0],s[2][0]))+1),y0=fmaxf(0,fminf(s[0][1],fminf(s[1][1],s[2][1]))-1),y1=fminf(N-1,fmaxf(s[0][1],fmaxf(s[1][1],s[2][1]))+1);
    for (int y=y0;y<=y1;y++) for (int x=x0;x<=x1;x++) { float px=x+.5f,py=y+.5f,b=((px-s[0][0])*(s[2][1]-s[0][1])-(s[2][0]-s[0][0])*(py-s[0][1]))/a,e=((s[1][0]-s[0][0])*(py-s[0][1])-(px-s[0][0])*(s[1][1]-s[0][1]))/a;
      if (b>=-1e-4f&&e>=-1e-4f&&b+e<=1.0001f&&own[y*N+x]<0) own[y*N+x]=t; } }
  #pragma omp parallel for schedule(dynamic,8)
  for (int y=0;y<N;y++) for (int x=0;x<N;x++) { int t=own[y*N+x]; if (t<0) continue; Tri *q=T+t; float s[3][2]; for (int i=0;i<3;i++) for (int k=0;k<2;k++) s[i][k]=q->uv[i][k]*N;
    float a=(s[1][0]-s[0][0])*(s[2][1]-s[0][1])-(s[2][0]-s[0][0])*(s[1][1]-s[0][1]),px=x+.5f,py=y+.5f,b=((px-s[0][0])*(s[2][1]-s[0][1])-(s[2][0]-s[0][0])*(py-s[0][1]))/a,e=((s[1][0]-s[0][0])*(py-s[0][1])-(px-s[0][0])*(s[1][1]-s[0][1]))/a;
    float p[3],n[3],l=0; for (int k=0;k<3;k++) { p[k]=(1-b-e)*q->p[0][k]+b*q->p[1][k]+e*q->p[2][k]; n[k]=(1-b-e)*q->n[0][k]+b*q->n[1][k]+e*q->n[2][k]; l+=n[k]*n[k]; } l=sqrtf(l)+1e-9f; for (int k=0;k<3;k++) n[k]/=l;
    float w[3],ws=0,o[3]={0,0,0},r[3]; for (int k=0;k<3;k++) { w[k]=powf(fabsf(n[k]),4); ws+=w[k]; }
    sample(p[1]/K[0],-p[2]/K[0],r); for (int k=0;k<3;k++) o[k]+=r[k]*w[0]/ws; sample(p[0]/K[0]+.37f,-p[2]/K[0],r); for (int k=0;k<3;k++) o[k]+=r[k]*w[1]/ws; sample(p[0]/K[0],p[1]/K[0]+.61f,r); for (int k=0;k<3;k++) o[k]+=r[k]*w[2]/ws;
    /* the game's own relief: where it bends out is rubbed, where it bends in is dirty */
    float curve=0; for (int d=1;d<=4;d*=2) { int h=d*unit<1?1:d*unit; int xa=x-h<0?0:x-h,xb=x+h>=N?N-1:x+h,ya=y-h<0?0:y-h,yb=y+h>=N?N-1:y+h; curve+=(bump[3*(y*N+xb)]-bump[3*(y*N+xa)]+bump[3*(yb*N+x)+1]-bump[3*(ya*N+x)+1])/255.f; }
    float rub=step_(.10f,.7f,curve), hollow=step_(.10f,.7f,-curve);
    /* the cracks: a few long ones, and hair cracks running off them */
    float j[3]; for (int k=0;k<3;k++) j[k]=p[k]+5.f*(noise(p,11,40+k)-.5f)+1.9f*(noise(p,3.1f,50+k)-.5f)+.7f*(noise(p,1.f,60+k)-.5f);
    float where=noise(p,15,70)*.7f+noise(p,6,71)*.3f, open=step_(1-K[4]-.1f,1-K[4]+.12f,where), d1=wall(j,17,80), thick=K[3]*(.35f+1.3f*noise(p,4,90))*open;
    float deep=thick>.02f?1-step_(thick*.45f,thick,d1):0, near=(1-step_(1.f,6.f,d1))*open, d2=wall(j,5.2f,81), hair=near>.15f?(1-step_(K[3]*.10f,K[3]*.34f,d2))*step_(.45f,.6f,noise(p,5,91)):0;
    float crack=fmaxf(deep,.75f*hair), lip=thick>.02f?step_(thick,thick*1.3f,d1)*(1-step_(thick*1.3f,thick*2.4f,d1)):0;
    float band=mask[y*N+x]/255.f, tone=band>.72f?1:band>.34f?.74f:.52f, old=band>.72f?clampf(1+(band-.90f)*1.1f,.72f,1.08f):1;
    float stain=noise(p,23,100)*.6f+noise(p,7,101)*.4f, drip[3]={p[0]*3.2f,p[1]*3.2f,p[2]*.35f}, run=step_(.55f,.85f,noise(drip,9,102))*(1-fabsf(n[2]));
    float dust=K[5]*clampf(step_(.25f,.95f,n[2])*(.4f+.6f*noise(p,5,103))+.45f*hollow,0,1), shade=tone*old*(.84f+.32f*stain)*(1-.22f*run)*(1+.26f*rub)*(1-.34f*hollow)*(1+.16f*lip);
    for (int k=0;k<3;k++) { float hue=B[k]*((1-K[2])+K[2]*o[k]/(float)mean[k]*g/((o[0]+o[1]+o[2])/3)), lum=1+((o[0]+o[1]+o[2])/3/g-1)*K[1], col=hue*clampf(lum,.35f,1.8f)*shade;
      static const float D[3]={168,163,150}; col+=(D[k]*(.55f+.45f*tone)-col)*dust*.45f; col*=1-.86f*crack; out[4*(y*N+x)+k]=clampf(col,0,255); }
    out[4*(y*N+x)+3]=255*crack;
    /* the light: full in the crack, a soft edge on the stone beside it; then the same in three stretches that follow each other up the suit */
    float lit=fmaxf(crack,.22f*open*(thick>.02f?powf(1-step_(thick*.5f,thick+1.5f,d1),2):0)), way=p[2]/34+1.1f*noise(p,14,110); glow[4*(y*N+x)]=255*lit;
    for (int k=0;k<3;k++) { float s=.5f+.5f*cosf(6.2831853f*(way-k/3.f)); glow[4*(y*N+x)+1+k]=255*lit*s*s; } hit[y*N+x]=1; }
  for (int r=0;r<10;r++) { unsigned char *h=malloc(N*N); memcpy(h,hit,N*N); for (int y=0;y<N;y++) for (int x=0;x<N;x++) if (!h[y*N+x]) for (int k=0;k<4;k++) { int X=x+(k==0)-(k==1),Y=y+(k==2)-(k==3); if (X>=0&&Y>=0&&X<N&&Y<N&&h[Y*N+X]) { memcpy(out+4*(y*N+x),out+4*(Y*N+X),4); memcpy(glow+4*(y*N+x),glow+4*(Y*N+X),4); hit[y*N+x]=1; break; } } free(h); }
  for (int i=0;i<N*N;i++) if (!hit[i]) for (int k=0;k<3;k++) out[4*i+k]=B[k];
  f=fopen(v[2],"wb"); fwrite(out,4,N*N,f); fclose(f);
  if (c==4) for (int k=0;k<4;k++) { char name[4096]; snprintf(name,4096,"%s%d",v[3],k); f=fopen(name,"wb"); int H=N/2; unsigned char *o=malloc(4*H*H);      /* kingstone IN OUT GLOW: four gray pictures, half the size */
    for (int y=0;y<H;y++) for (int x=0;x<H;x++) { int a=4*(2*y*N+2*x)+k,s=(glow[a]+glow[a+4]+glow[a+4*N]+glow[a+4*N+4]+2)/4; for (int i=0;i<4;i++) o[4*(y*H+x)+i]=s; }
    fwrite(o,4,H*H,f); fclose(f); free(o); }
  return 0; }
