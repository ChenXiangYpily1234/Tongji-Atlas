"""从工程中的济海全景相机位置出六面视图，再按球面射线写入 2:1 全景图。"""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess, numpy as np, cv2
from math import sin,cos,pi
from PIL import Image
root=Path(__file__).resolve().parents[1]
work=root/'.work'
w,h=3072,1728
lens=10.06
dirs=[(0,0),(pi/2,0),(pi,0),(-pi/2,0),(0,pi/2),(0,-pi/2)]
views=[]
with TemporaryDirectory(dir=work) as td:
    p=Path(td)
    for f in [*work.glob('*.bin'),work/'light.metal',work/'pbr.rgba']:
        if f.name!='camera.bin':(p/f.name).symlink_to(f.resolve())
    keys=np.array([[-172,38,92,a,b,lens,180,0,1,26,99,-172,92,470] for a,b in dirs],'f')
    keys.tofile(p/'camera.bin')
    cmd=[str(work/'render'),str(w),'4','1','0','6']
    with subprocess.Popen(cmd,cwd=p,stdout=subprocess.PIPE) as proc:
        for a,b in dirs:
            pix=np.frombuffer(proc.stdout.read(w*h*4),'u1').reshape(h,w,4)[:,:,:3].copy()
            views.append(pix)
        assert proc.wait()==0
W,H=6144,3072
pic=np.zeros((H,W,3),'u1')
az=((np.arange(W,dtype='f')+.5)/W-.5)*2*pi
for i in range(0,H,64):
    el=(.5-(np.arange(i,i+64,dtype='f')[:,None]+.5)/H)*pi
    f=np.stack([np.sin(az)*np.cos(el),np.sin(el)*np.ones_like(az),np.cos(az)*np.cos(el)],-1)
    limit=np.max(abs(f),axis=2)
    for (a,b),tex in zip(dirs,views):
        forward=np.array([sin(a)*cos(b),sin(b),cos(a)*cos(b)],'f')
        right=np.array([cos(a),0,-sin(a)],'f')
        up=np.array([-sin(b)*sin(a),cos(b),-sin(b)*cos(a)],'f')
        depth=f@forward
        mask=depth>=limit-1e-6
        if not np.any(mask):continue
        q=f[mask]*(w*lens/36/depth[mask,None])
        x=q@right+w/2-.5
        y=h/2-.5-q@up
        # 各面留有小量重叠以容纳边缘采样
        assert x.min()>0 and x.max()<w and y.min()>0 and y.max()<h
        for j in range(0,len(q),30000):
            sl=slice(j,j+30000)
            r,c=np.nonzero(mask) if j==0 else (r,c)
            pic[i+r[sl],c[sl]]=cv2.remap(tex,x[sl],y[sl],cv2.INTER_CUBIC).reshape(-1,3)
meta=Image.Exif()
meta[33432]='Map (c) OpenStreetMap contributors, ODbL 1.0 | https://www.openstreetmap.org/copyright'
xmp=b'<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description xmlns:GPano="http://ns.google.com/photos/1.0/panorama/" GPano:ProjectionType="equirectangular" GPano:UsePanoramaViewer="True" GPano:FullPanoWidthPixels="6144" GPano:FullPanoHeightPixels="3072" GPano:CroppedAreaImageWidthPixels="6144" GPano:CroppedAreaImageHeightPixels="3072" GPano:CroppedAreaLeftPixels="0" GPano:CroppedAreaTopPixels="0"/></rdf:RDF></x:xmpmeta>'
Image.fromarray(pic).save(root.parent/'私有模型/济海全景.jpg',quality=96,subsampling=0,exif=meta,xmp=xmp)
