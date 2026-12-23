"""米制几何。顶点按东、北、高排列，最后四列是 sRGB 和材质号。"""
from math import sin,cos,pi,atan2,hypot,sqrt
from pathlib import Path
import numpy as np
try:
    import mapbox_earcut
except ModuleNotFoundError:
    # The production machine may not have the optional C++ earcut wheel.  GEOS
    # triangulation is slower but keeps the same polygon-with-holes contract.
    mapbox_earcut = None
from shapely.geometry import Polygon,Point,LineString,box as rect
from shapely.geometry.polygon import orient
from shapely.affinity import rotate,translate
src=Path(__file__).resolve().parent
work=src.parent/'.work'
parts={}
faces=[]
ivory=(221,218,206); shell=(192,190,181); glass=(72,111,132); steel=(159,167,167)
coal=(58,65,68); frame=(113,119,118); porcelain=(237,235,224)
def tri(a,b,c,col,k):
    faces.append((*a,*b,*c,*col,k))
def quad(a,b,c,d,col,k):
    tri(a,b,c,col,k); tri(c,d,a,col,k)
def finish(name,x=0,y=0,ang=0):
    if not faces:return
    a=np.asarray(faces,'f'); faces.clear()
    v=a[:,:9].reshape(-1,3,3)
    if ang or x or y:
        c,s=cos(ang),sin(ang)
        v[:]=v@np.array([[c,s,0],[-s,c,0],[0,0,1]],'f')+[x,y,0]
    a=a[np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)>1e-7]
    assert np.isfinite(a).all(),name
    assert name not in parts,name
    parts[name]=a
def box(x,y,z,w,d,h,col=ivory,k=22,ang=0):
    u,v=cos(ang)*w/2,sin(ang)*w/2
    r,t=-sin(ang)*d/2,cos(ang)*d/2
    pts=[(x-u-r,y-v-t),(x+u-r,y+v-t),(x+u+r,y+v+t),(x-u+r,y-v+t)]
    b=[(*q,z) for q in pts];a=[(*q,z+h) for q in pts]
    quad(*a,col,k);quad(*b[::-1],col,k)
    for i in range(4):quad(b[i-1],b[i],a[i],a[i-1],col,k)
def rod(a,b,r,col=steel,k=9,n=8):
    u=np.subtract(b,a);u=u/np.linalg.norm(u)
    v=np.cross(u,(1,0,0) if abs(u[2])>.95 else (0,0,1))
    v*=r/np.linalg.norm(v);w=np.cross(u,v)
    ring=[v*cos(i*2*pi/n)+w*sin(i*2*pi/n) for i in range(n)]
    for i,q in enumerate(ring):
        p=ring[i-1];quad(a+p,a+q,b+q,b+p,col,k)
    for i in range(2,n):
        tri(a+ring[0],a+ring[i],a+ring[i-1],col,k)
        tri(b+ring[0],b+ring[i-1],b+ring[i],col,k)
def slab(pg,z,col,k=22,down=False):
    if pg.is_empty:return
    if not isinstance(pg,Polygon):
        if hasattr(pg,'geoms'):
            for p in pg.geoms:slab(p,z,col,k,down)
        return
    if mapbox_earcut is not None:
        rings=[np.array(q.coords[:-1]) for q in [pg.exterior,*pg.interiors]]
        p=np.concatenate(rings)
        idx=mapbox_earcut.triangulate_float64(p,np.cumsum(list(map(len,rings)),dtype='uint32')).reshape(-1,3)
        pts=[(*xy,z) for xy in p]
        for i,j,l in idx:tri(pts[i],pts[l if down else j],pts[j if down else l],col,k)
    else:
        from shapely.ops import triangulate
        for t in triangulate(pg):
            if not pg.covers(t.representative_point()):
                continue
            q=list(t.exterior.coords)[:3]
            a,b,c=((*q[0],z),(*q[1],z),(*q[2],z))
            tri(a,c,b,col,k) if down else tri(a,b,c,col,k)
def prism(pg,z,h,col=ivory,k=22):
    if pg.is_empty:return
    if not isinstance(pg,Polygon):
        for p in pg.geoms:prism(p,z,h,col,k)
        return
    pg=orient(pg)
    slab(pg,z+h,col,k);slab(pg,z,col,k,True)
    for ring in [pg.exterior,*pg.interiors]:
        for a,b in zip(ring.coords,ring.coords[1:]):
            quad((*a,z),(*b,z),(*b,z+h),(*a,z+h),col,k)
def strip(a,b,z,w,h,col,k=9):
    dx=b[0]-a[0];dy=b[1]-a[1]
    box(a[0]+dx*.5,a[1]+dy*.5,z,hypot(dx,dy),w,h,col,k,atan2(dy,dx))
