"""X-01 logo parody: a broken-up Vitruvian figure, coloured by limb. Drawn from scratch.
Run: python3 -I models/logo_x01.py OUT.png   (needs ffmpeg)"""
import math, subprocess, sys
P, SS = 700, 2                      # panel size, supersampling
S = P * SS; K = S / 1000
BG=(226,226,222); INK=(45,48,52); GRN=(28,98,66); BLU=(28,66,122); YEL=(236,180,40); RED=(200,62,38); BLK=(24,24,26)
mir = lambda p: [(1000-x, y) for x, y in p]
def circ(x, y, r): return [(x+r*math.cos(t*math.pi/40), y+r*math.sin(t*math.pi/40)) for t in range(80)]
def arc(a, b, ro=410, ri=358):
    t = [math.radians(a+(b-a)*i/50) for i in range(51)]
    return [(500+ro*math.cos(v), 500+ro*math.sin(v)) for v in t]+[(500+ri*math.cos(v), 500+ri*math.sin(v)) for v in t[::-1]]
HEAD = circ(500, 255, 40)
BODY = [(432,318),(568,318),(578,345),(556,440),(560,560),(440,560),(444,440),(422,345)]
STRAIGHT = [(442,578),(558,578),(536,800),(536,862),(566,905),(434,905),(464,862),(464,800)]
SPREAD = [(574,560),(598,600),(690,700),(792,742),(772,792),(742,800),(650,736),(576,628)]
RAISED = [(588,318),(602,350),(700,296),(812,204),(700,256)]
LEVEL = [(596,366),(700,362),(900,374),(900,384),(700,396),(592,398)]
def ring(feet):                     # gaps at the hands, and at the feet when feet=1
    r = [arc(-128,-52)]
    side = [arc(-34,-23), arc(-10,37 if feet else 90)]
    if feet: side.append(arc(59,78))
    return r + side + [mir(s) for s in side]
def panel(c, feet=1):
    im = bytearray(bytes(BG)*(S*S))
    def fill(poly, col):
        q = [(x*K, y*K) for x, y in poly]
        for y in range(max(0,int(min(p[1] for p in q))), min(S,int(max(p[1] for p in q))+2)):
            yc = y+.5; xs = []
            for (x1,y1),(x2,y2) in zip(q, q[1:]+q[:1]):
                if (y1<=yc)!=(y2<=yc): xs.append(x1+(yc-y1)*(x2-x1)/(y2-y1))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                a, b = max(0,round(a)), min(S,round(b))
                if b>a: im[(y*S+a)*3:(y*S+b)*3] = bytes(col)*(b-a)
    for r in ring(feet): fill(r, c['ring'])
    fill(HEAD, c.get('head', c['core'])); fill(BODY, c['core']); fill(STRAIGHT, c['straight'])
    if c.get('joined'): fill([(440,555),(560,555),(558,582),(442,582)], c['core'])   # no line at the hip
    for k, p in (('spread',SPREAD),('raised',RAISED),('level',LEVEL)):
        fill(p, c[k]); fill(mir(p), c[k])
    return im
PANELS = [
  dict(ring=INK, core=INK, straight=INK, spread=INK, raised=INK, level=INK),
  dict(ring=GRN, core=GRN, straight=GRN, spread=GRN, raised=YEL, level=RED),
  dict(ring=INK, core=INK, straight=BLU, spread=GRN, raised=YEL, level=RED),
  dict(ring=BLK, head=GRN, core=BLU, straight=BLU, spread=GRN, raised=RED, level=YEL, feet=0, joined=1),   # chosen (owner, 2026-12-29)
]
ims = [panel(c, c.get('feet', 1)) for c in PANELS]
out = bytearray()
for pair in (ims[:2], ims[2:]):
    for y in range(S):
        for im in pair: out += im[y*S*3:(y+1)*S*3]
subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{2*S}x{2*S}','-i','-',
  '-vf',f'scale={2*P}:-1:flags=area',sys.argv[1]], input=bytes(out), check=True)
