"""Mesh helpers: read a binary STL, check it is printable, render a preview.

Deliberately standalone - numpy, scipy and Pillow only, no slicer and no
Blender. Used to verify what housekit.py produced, independently of the tool
that produced it.
"""
import struct
import numpy as np

def read_stl(path):
    with open(path,'rb') as f:
        head=f.read(84)
        n=struct.unpack('<I',head[80:84])[0]
        data=np.frombuffer(f.read(n*50), dtype=np.uint8).reshape(n,50)
    tri = data[:,12:48].copy().view('<f4').reshape(n,3,3).astype(np.float64)
    V = tri.reshape(-1,3); F = np.arange(len(V)).reshape(-1,3)
    return V,F

def weld(V, F, tol=1e-6):
    key = np.round(V / tol).astype(np.int64)
    _, inv, idx = np.unique(key, axis=0, return_inverse=True, return_index=True)[0:3] if False else (None, None, None)
    uniq, inv = np.unique(key, axis=0, return_inverse=True)
    Vw = np.zeros((len(uniq), 3))
    np.add.at(Vw, inv, V)
    cnt = np.bincount(inv, minlength=len(uniq)).reshape(-1, 1)
    Vw /= cnt
    Fw = inv[F]
    good = (Fw[:, 0] != Fw[:, 1]) & (Fw[:, 1] != Fw[:, 2]) & (Fw[:, 0] != Fw[:, 2])
    return Vw, Fw[good], int((~good).sum())

def edge_stats(F):
    e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    und = np.sort(e, axis=1)
    uniq, counts = np.unique(und, axis=0, return_counts=True)
    # directed duplicates => inconsistent winding
    du, dc = np.unique(e, axis=0, return_counts=True)
    return uniq, counts, int((dc > 1).sum())

def edge_stats(F):
    e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    und = np.sort(e, axis=1)
    uniq, counts = np.unique(und, axis=0, return_counts=True)
    # directed duplicates => inconsistent winding
    du, dc = np.unique(e, axis=0, return_counts=True)
    return uniq, counts, int((dc > 1).sum())

def props(V, F):
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    n = np.cross(b - a, c - a)
    area = 0.5 * np.linalg.norm(n, axis=1)
    vol = np.einsum('ij,ij->i', a, np.cross(b, c)) / 6.0
    return n, area, vol

def look(eye_dir, up=(0,0,1)):
    f = np.array(eye_dir,float); f/=np.linalg.norm(f)
    u = np.array(up,float)
    if abs(np.dot(f,u))>0.99: u=np.array([0,1,0.0])
    r = np.cross(u,f); r/=np.linalg.norm(r)
    u2 = np.cross(f,r)
    return np.stack([r,u2,f])          # rows: right, up, forward(view dir away from camera)

def render(V,F,direction,W=900,H=700,margin=0.05,light=(0.3,0.4,0.9),bg=255):
    M = look(direction)
    P = V @ M.T                         # x=right, y=up, z=depth (larger = farther)
    mn,mx = P.min(0),P.max(0)
    span = (mx-mn)[:2]
    s = min(W*(1-2*margin)/max(span[0],1e-9), H*(1-2*margin)/max(span[1],1e-9))
    ox = W/2 - (mn[0]+mx[0])/2*s; oy = H/2 + (mn[1]+mx[1])/2*s
    sx = P[:,0]*s+ox; sy = oy-P[:,1]*s; sz = P[:,2]
    img = np.full((H,W),bg,np.uint8); zb = np.full((H,W),np.inf)
    n = np.cross(V[F[:,1]]-V[F[:,0]], V[F[:,2]]-V[F[:,0]])
    ln = np.linalg.norm(n,axis=1); ln[ln==0]=1; n = n/ln[:,None]
    L = np.array(light,float); L/=np.linalg.norm(L)
    shade = np.clip(0.25+0.75*np.abs(n@L),0,1)
    # back-face cull using view dir
    vd = np.array(direction,float); vd/=np.linalg.norm(vd)
    facing = (n@vd) < 0   # normal toward camera
    for i in np.where(facing)[0]:
        a,b,c = F[i]
        x = np.array([sx[a],sx[b],sx[c]]); y=np.array([sy[a],sy[b],sy[c]]); z=np.array([sz[a],sz[b],sz[c]])
        x0,x1 = int(max(0,np.floor(x.min()))), int(min(W-1,np.ceil(x.max())))
        y0,y1 = int(max(0,np.floor(y.min()))), int(min(H-1,np.ceil(y.max())))
        if x1<x0 or y1<y0: continue
        X,Y = np.meshgrid(np.arange(x0,x1+1)+0.5, np.arange(y0,y1+1)+0.5)
        d = (y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
        if abs(d)<1e-12: continue
        w0 = ((y[1]-y[2])*(X-x[2])+(x[2]-x[1])*(Y-y[2]))/d
        w1 = ((y[2]-y[0])*(X-x[2])+(x[0]-x[2])*(Y-y[2]))/d
        w2 = 1-w0-w1
        m = (w0>=0)&(w1>=0)&(w2>=0)
        if not m.any(): continue
        zz = w0*z[0]+w1*z[1]+w2*z[2]
        sub = zb[y0:y1+1, x0:x1+1]
        upd = m & (zz<sub)
        sub[upd]=zz[upd]
        img[y0:y1+1,x0:x1+1][upd] = np.uint8(40+200*shade[i])
    return img, s
