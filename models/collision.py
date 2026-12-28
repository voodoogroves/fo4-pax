#!/usr/bin/env python3
"""The invisible collision surface of a vanilla model, which can sit above the visible one. Standard library.

  python3 collision.py MODEL.nif        the size of every collision shape, beside the visible model's

The crosshair and falling things meet the collision, not the picture. On an enlarged crate the gap was 2.2 units, more than a pinned tape is thick, so the
tape could be seen and not taken (Zimonja and the Atom Cats' billboard, 2026-12-28). Put a pinned thing on this surface: `parse`, then `tris` on each
hknpCompressedMeshShapeData. Reads the Havok 2014 data inside bhkPhysicsSystem; sizes are at scale 1, before the reference's own scale.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nifpreview as N

U = 1 / 0.0142875                                        # game units in one Havok unit
def parse(path):
    nif=N.Nif(path); out=[]
    for kind,o,s in nif.blocks:
        if kind!='bhkPhysicsSystem': continue
        b=bytes(nif.d[o:o+s]); at=b.index(b'\x57\xe0\xe0\x57'); b=b[at:]
        p=b.index(b'__classnames__'); secs={}
        for i in range(3):
            q=p+i*64; tag=b[q:q+19].split(b'\0')[0].decode(); secs[tag]=struct.unpack_from('<7I',b,q+20)
        cn=secs['__classnames__'][0]; dt=secs['__data__']; base=dt[0]
        D=b[base:]
        loc={}
        for q in range(dt[1],dt[2],8):
            a,c=struct.unpack_from('<iI',D,q)
            if a>=0: loc[a]=c
        glo={}
        for q in range(dt[2],dt[3]-11,12):
            a,_,c=struct.unpack_from('<iII',D,q)
            if a>=0: glo[a]=c
        objs={}
        for q in range(dt[3],min(dt[4],len(D))-11,12):
            a,_,c=struct.unpack_from('<iII',D,q)
            if a>=0: objs[a]=b[cn+c:b.index(b'\0',cn+c)].decode()
        out.append((D,loc,glo,objs))
    return out
def tris(D,loc,o):
    A={a-o:(b,n) for a,b,n in [(a,loc[a],struct.unpack_from('<I',D,a+8)[0]) for a in loc if o<=a<o+0xd0]}
    lo=struct.unpack_from('<3f',D,o+32); hi=struct.unpack_from('<3f',D,o+48)
    sec,ns=A[0x50]; pr,_=A[0x60]; si=A.get(0x70,(0,0))[0]; pv=A.get(0x80,(0,0))[0]; sv=A.get(0x90,(0,0))[0]
    out=[]
    for k in range(ns):
        q=sec+96*k; c=struct.unpack_from('<6f',D,q+48); fp,sh,pm,dr=struct.unpack_from('<4I',D,q+72); npv=D[q+88]
        def v(i):
            if i<npv:
                w,=struct.unpack_from('<I',D,pv+4*(fp+i)); t=(w&0x7ff,w>>11&0x7ff,w>>22)
                return tuple((c[j]+t[j]*c[3+j])*U for j in range(3))
            j,=struct.unpack_from('<H',D,si+2*((sh>>8)+i-npv)); w,=struct.unpack_from('<Q',D,sv+8*j)
            t=(w&0x1fffff,w>>21&0x1fffff,w>>42); m=(0x1fffff,0x1fffff,0x3fffff)
            return tuple((lo[j]+t[j]*(hi[j]-lo[j])/m[j])*U for j in range(3))
        for x in range(pm>>8,(pm>>8)+(pm&255)):
            a=D[pr+4*x:pr+4*x+4]
            if a==b'\xde\xad\xde\xad': continue
            P=[v(i) for i in a]; out.append((P[0],P[1],P[2]))
            if a[2]!=a[3]: out.append((P[0],P[2],P[3]))
    return out
def convex(D,loc,o):
    """hknpConvexShape: vertices as an offset array at 0x30."""
    n,off=struct.unpack_from('<HH',D,o+0x30); return [tuple(c*U for c in struct.unpack_from('<3f',D,o+0x30+off+16*i)) for i in range(n)]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)

    def box(points):
        return [(round(min(p[i] for p in points), 1), round(max(p[i] for p in points), 1)) for i in range(3)]
    print("visible", box([v for s in N.Nif(sys.argv[1]).shapes() for v in s["verts"]]))
    for D, loc, _, objs in parse(sys.argv[1]):
        for at, kind in objs.items():
            if kind == "hknpCompressedMeshShapeData":
                print("mesh", box([p for t in tris(D, loc, at) for p in t]))
            elif kind in ("hknpConvexPolytopeShape", "hknpCapsuleShape"):
                print(kind, box(convex(D, loc, at)))
