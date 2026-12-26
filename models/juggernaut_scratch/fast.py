"""Same picture as nifpreview.render, one process per view."""
import runpy, os, math, struct, zlib, multiprocessing as mp
N=runpy.run_path(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/nifpreview.py"); VIEWS=N["VIEWS"]; vb=N["view_basis"]
def _view(v):
    parts,size,cols,centre,radius=_J; big=size*2; scale=big*.47/radius; B=vb(VIEWS[v][1],VIEWS[v][2])
    px=bytearray([245])*(big*big*3); dep=[math.inf]*(big*big)
    for num,(sh,tris) in parts:
        col=cols[(num-1)%len(cols)][1]; P={}
        for i in {i for t in tris for i in t}:
            q=[sh["verts"][i][a]-centre[a] for a in range(3)]; x,y,z=(sum(q[a]*ax[a] for a in range(3)) for ax in B); P[i]=(big/2+x*scale,big/2-y*scale,z)
        for t in tris:
            (x0,y0,z0),(x1,y1,z1),(x2,y2,z2)=(P[i] for i in t); area=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
            if abs(area)<1e-9: continue
            nx=((y1-y0)*(z2-z0)-(z1-z0)*(y2-y0))/scale; ny=((z1-z0)*(x2-x0)-(x1-x0)*(z2-z0))/scale; nz=area/scale/scale
            l=.3+.7*abs(nz)/(math.sqrt(nx*nx+ny*ny+nz*nz) or 1); c=bytes(int(k*l) for k in col)
            xa=max(0,int(min(x0,x1,x2))); xb=min(big,int(max(x0,x1,x2))+1); d1=(y2-y0)/area; d2=-(y1-y0)/area; dz=d1*(z1-z0)+d2*(z2-z0)
            for py in range(max(0,int(min(y0,y1,y2))),min(big,int(max(y0,y1,y2))+1)):
                cy=py+.5; cx=xa+.5
                b1=((cx-x0)*(y2-y0)-(x2-x0)*(cy-y0))/area; b2=((x1-x0)*(cy-y0)-(cx-x0)*(y1-y0))/area; z=z0+b1*(z1-z0)+b2*(z2-z0); k=py*big+xa
                for _ in range(xa,xb):
                    if b1>=0 and b2>=0 and b1+b2<=1 and z<dep[k]: dep[k]=z; px[3*k:3*k+3]=c
                    b1+=d1; b2+=d2; z+=dz; k+=1
    rows=[]
    for y in range(size):
        a=px[6*big*y:6*big*y+3*big]; b=px[6*big*y+3*big:6*big*y+6*big]; r=bytearray(3*size)
        for c in range(3): r[c::3]=bytes((p+q+s+u)>>2 for p,q,s,u in zip(a[c::6],a[c+3::6],b[c::6],b[c+3::6]))
        rows.append(bytes(r))
    return rows
def render(parts,size,path,cols):
    global _J
    used=[sh["verts"][i] for _,(sh,tr) in parts for t in tr for i in t]; ce=tuple((min(p[a] for p in used)+max(p[a] for p in used))/2 for a in range(3))
    _J=(parts,size,cols,ce,max(math.dist(p,ce) for p in used))
    kids=[]
    for v in range(6):
        r,w=os.pipe(); pid=os.fork()
        if pid==0:
            os.close(r); ok=1
            try:
                with os.fdopen(w,"wb") as f: f.write(b"".join(_view(v)))
                ok=0
            finally: os._exit(ok)
        os.close(w); kids.append((pid,r))
    V=[]
    for pid,r in kids:
        with os.fdopen(r,"rb") as f: d=f.read()
        os.waitpid(pid,0); assert len(d)==3*size*size,"a view failed"
        V.append([d[3*size*y:3*size*(y+1)] for y in range(size)])
    raw=b"".join(b"\0"+V[r*3][y]+V[r*3+1][y]+V[r*3+2][y] for r in (0,1) for y in range(size))
    ch=lambda t,d: struct.pack(">I",len(d))+t+d+struct.pack(">I",zlib.crc32(t+d))
    open(path,"wb").write(b"\x89PNG\r\n\x1a\n"+ch(b"IHDR",struct.pack(">IIBBBBB",size*3,size*2,8,2,0,0,0))+ch(b"IDAT",zlib.compress(raw,6))+ch(b"IEND",b""))
