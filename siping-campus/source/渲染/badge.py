"""门侧深色浮雕校徽。按用户提供的门侧近照描出轮廓，尺寸与墙面位置为估计。"""
import numpy as np
import shapely as sh
import mapbox_earcut as ear
from shapely import affinity
from math import sin,cos,pi

def build():
    faces=[]
    meshes={}
    def save(label):
        m=np.asarray(faces,dtype='f')
        a,b,c=m[:,:9].reshape(-1,3,3).transpose(1,0,2)
        meshes['正门校徽 · '+label]=m[np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-8]
        faces.clear()
    def extrude(shape,base,depth,colour):
        for g in sh.get_parts(sh.make_valid(shape)):
            if g.geom_type!='Polygon' or g.area<1e-7:continue
            g=sh.orient_polygons(g)
            loops=[np.array(l.coords)[:-1] for l in [g.exterior,*g.interiors]]
            ends=np.cumsum(list(map(len,loops)),dtype='u4')
            pts=np.vstack(loops)
            front=[(13+x,2.23+y,-.681-base-depth) for x,y in pts]
            back=[(13+x,2.23+y,-.681-base) for x,y in pts]
            for a,b,c in ear.triangulate_float64(pts,ends).reshape(-1,3):
                faces.append((*front[c],*front[b],*front[a],*colour,9))
                faces.append((*back[a],*back[b],*back[c],*dark,9))
            i=0
            for end in ends:
                for j in range(i,end):
                    t=j+1 if j+1<end else i
                    faces.append((*front[j],*front[t],*back[t],*edge,9))
                    faces.append((*front[j],*back[t],*back[j],*edge,9))
                i=end
    dark=(43,45,47);edge=(51,53,54);pewter=(83,87,89);letters=(91,95,97)
    def disc(r):return sh.Point(0,0).buffer(r,quad_segs=56)
    def ring(r,b):return disc(r).difference(disc(b))
    extrude(ring(1.186,.802),-.004,.057,dark)
    extrude(ring(1.19,1.14),.051,.043,pewter)
    extrude(ring(.848,.79),.051,.047,pewter)
    save('同济大学 · 双层铸环')
    def stroke(points,r):return sh.LineString(points).buffer(r,quad_segs=3)
    def bez(points):
        t=np.linspace(0,1,12)[:,None]
        a,b,c,d=np.asarray(points,float)
        return (1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*d
    # 手工描绘龙舟两端、船舷与三位划桨者。局部坐标以校徽中心为原点。
    boat=[stroke(bez([(-.661,-.212),(-.582,-.68),(.493,-.71),(.635,-.234)]),.058),
          stroke(bez([(-.661,-.212),(-.712,.047),(-.618,.187),(-.657,.368)]),.042),
          stroke(bez([(-.656,.266),(-.672,.453),(-.515,.361),(-.558,.483)]),.034),
          stroke(bez([(-.647,.324),(-.594,.379),(-.517,.354),(-.489,.319)]),.029),
          stroke(bez([(.635,-.234),(.738,.047),(.505,.25),(.63,.403)]),.046),
          stroke(bez([(.603,.264),(.711,.321),(.668,.513),(.478,.613)]),.033),
          stroke(bez([(.642,.469),(.755,.333),(.715,.226),(.684,.168)]),.021)]
    for x in [-.31,0,.31]:
        boat.extend([
            affinity.rotate(affinity.scale(sh.Point(x-.024,.289).buffer(.048,quad_segs=7),xfact=1.16,yfact=.72),-24),
            stroke(bez([(x+.013,.257),(x-.182,.122),(x-.212,-.079),(x-.10,-.19)]),.044),
            stroke(bez([(x-.1,-.176),(x-.08,-.188),(x+.014,-.199),(x+.087,-.218)]),.024),
            stroke([(x+.087,-.218),(x+.139,-.424)],.017),
            stroke([(x+.016,.265),(x+.121,.287),(x+.214,.282)],.016),
            stroke(bez([(x-.106,.126),(x-.08,.059),(x-.06,.043),(x+.053,.045)]),.018),
            stroke([(x+.16,.27),(x-.193,-.599)],.014),
            stroke([(x-.144,-.486),(x-.193,-.599)],.021),
            stroke([(x-.101,-.178),(x-.063,-.259),(x-.229,-.417)],.019)])
    symbol=sh.union_all(boat).simplify(.0014)
    # 内部造型用隐蔽的深色铸接脚固定到墙面。
    for x,y in [(-.614,.286),(.61,.303),(0,-.54)]:
        extrude(sh.Point(x,y).buffer(.028,quad_segs=6),-.003,.063,dark)
    extrude(symbol,.045,.056,pewter)
    save('同舟共济 · 三人、船身与桨')
    # 环上中文使用原工程校名笔画，裁掉灯点和边缘噪声。
    gray=np.fromfile('name.gray','u1').reshape(108,576)
    for j,(a,b) in enumerate([(0,133),(133,296),(296,458),(458,576)]):
        spans=[]
        for y in range(7,104):
            for l,r in np.where(np.diff(np.r_[0,(gray[y,a:b]>145).astype(int),0]))[0].reshape(-1,2):
                spans.append(sh.box(l,-y,r,1-y))
        glyph=sh.union_all(spans).simplify(.74)
        x0,y0,x1,y1=glyph.bounds
        glyph=affinity.translate(glyph,-(x0+x1)/2,-(y0+y1)/2)
        glyph=affinity.scale(glyph,.00219,.00219,origin=(0,0))
        glyph=affinity.translate(glyph,0,.989)
        extrude(affinity.rotate(glyph,(1.5-j)*26.7,origin=(0,0)),.052,.036,letters)
    save('中文校名 · 原题字')
    # 按实物外环的罗马体结构勾画各字母，避免系统字体依赖。
    paths={
        'T':[[(0,8),(0,10),(7,10),(7,8)],[(3.5,10),(3.5,0)],[(2,0),(5,0)]],
        'O':[[(3.5,10),(1.6,9.5),(.45,7.7),(0,5),(.45,2.3),(1.6,.52),(3.5,0),(5.4,.52),(6.55,2.3),(7,5),(6.55,7.7),(5.4,9.5),(3.5,10)]],
        'N':[[(0,0),(0,10),(7,0),(7,10)], [(-1,0),(1.2,0)],[(5.8,10),(8,10)],[(-1,10),(0,10)]],
        'G':[[(6.6,8.2),(5.3,9.6),(3.2,10),(1.3,9.2),(.38,7.67),(0,5),(.4,2.4),(1.8,.56),(3.5,0),(6.55,.72),(6.55,4.1)],[(4.6,4.1),(7.48,4.1)]],
        'J':[[(2,10),(6.4,10)],[(4.45,10),(4.45,2.4),(3.92,.89),(2.88,0),(1.65,0),(.45,.88)]],
        'I':[[(1.5,10),(5.5,10)],[(3.5,10),(3.5,0)],[(1.5,0),(5.5,0)]],
        'U':[[(-1,10),(1.45,10)],[(0,10),(0,3.4),(.5,1.45),(1.8,.27),(3.5,0),(5.5,.55),(6.74,2.24),(7,3.5),(7,10)],[(5.7,10),(8,10)]],
        'V':[[(0,10),(3.5,.03),(7,10)],[(-1.1,10),(1.48,10)],[(5.52,10),(8.1,10)]],
        'E':[[(6.8,8.58),(6.8,10),(0,10),(0,0),(6.8,0),(7.19,1.7)],[(0,5.19),(5,5.19)],[(5,6.24),(5,4.14)]],
        'R':[[(0,0),(0,10),(4.35,10),(6.1,9.5),(7,8.2),(6.86,6.58),(5.74,5.39),(4.35,5),(0,5)],[(3.3,5),(6.9,0),(8,0)],[(-1,0),(1.29,0)]],
        'S':[[(6.19,8.2),(5.21,9.6),(3.31,10),(1.31,9.52),(.46,8.22),(.67,6.88),(2.26,5.62),(5.28,4.51),(6.58,3.35),(6.6,1.8),(5.58,.51),(3.52,0),(1.6,.47),(.3,1.89)]],
        'Y':[[(0,10),(3.5,5),(7,10)],[(3.5,5),(3.5,0)],[(2,0),(5,0)],[(-1,10),(1.4,10)],[(5.6,10),(8,10)]],
        '1':[[(.6,7.3),(3.8,10),(3.8,0)],[(2.1,0),(5.5,0)]],
        '9':[[(.8,.19),(3.4,.33),(5.8,2.45),(6.5,5.47),(6.1,8.41),(4.72,9.8),(2.8,10),(1.1,9.36),(.42,7.7),(.67,5.61),(1.81,4.55),(3.85,4.37),(5.98,5.57)]],
        '7':[[(0,8.56),(0,10),(7,10),(2,0)]]}
    paths['0']=paths['O']
    def letter(ch,s):
        g=sh.union_all([stroke(p,.622 if ch.isalpha() else .986) for p in paths[ch]])
        return affinity.scale(affinity.translate(g,-3.5,-5),s,s,origin=(0,0))
    weights=[.68 if i=='I' else .83 if i=='J' else .89 if i==' ' else 1 for i in 'TONGJI UNIVERSITY']
    offset=0
    for ch,width in zip('TONGJI UNIVERSITY',weights):
        theta=181*(offset+width/2)/sum(weights)-90.5
        offset+=width
        if ch==' ':continue
        g=affinity.translate(letter(ch,.0174),0,-.983)
        extrude(affinity.rotate(g,theta,origin=(0,0)),.052,.035,letters)
    for j,ch in enumerate('1907'):
        g=affinity.translate(letter(ch,.0125),0,.701)
        g=affinity.rotate(g,(1.5-j)*11.72,origin=(0,0))
        extrude(g,.019,.077,pewter)
        extrude(g.representative_point().buffer(.006,quad_segs=5),-.002,.028,dark)
    save('TONGJI UNIVERSITY · 1907')
    return meshes
