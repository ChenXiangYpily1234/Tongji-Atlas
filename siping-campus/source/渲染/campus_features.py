"""Static campus detail. Local and campus axes are X, height, Z, in metres."""
from math import acos, atan2, cos, pi, sin, tan
import numpy as np
import shapely as sh
import mapbox_earcut as ear

SHOWCASE = (183383484, 183383485, 490938546, 183388130, 183388131)
LAWNS = SHOWCASE + (1536414898, 189478401, 191911299, 179222576)
TRACKS = (176687553, 379036006)
SOCCER = (1364682823, 1364682819, 379035412, 24474430, 1364682820, 1364682821)
BASKET = (49263172, 183383969, 183383970, 183383971, 1361623733)
TENNIS = (140957512, 183383512, 183383513)
WHITE = (248, 246, 228)
UP = np.array([0., 1., 0.])


class Mesh:
    def __init__(self):
        self.rows = []

    def tri(self, a, b, c, color, k):
        self.rows.append((*a, *b, *c, *color, k))

    def quad(self, a, b, c, d, color, k):
        self.tri(a, b, c, color, k)
        self.tri(c, d, a, color, k)

    def surface(self, g, y, color, k, bottom=None):
        if g.is_empty:
            return
        if hasattr(g, 'geoms'):
            for part in g.geoms:
                self.surface(part, y, color, k, bottom)
            return
        if g.geom_type != 'Polygon':
            return
        rings = [np.asarray(r.coords)[:-1] for r in (g.exterior, *g.interiors)]
        xy = np.vstack(rings)
        ends = np.cumsum(list(map(len, rings)), dtype='uint32')
        p = np.column_stack([xy[:,0], np.full(len(xy), y), xy[:,1]])
        for a,b,c in ear.triangulate_float64(xy, ends).reshape(-1,3):
            self.tri(p[a], p[c], p[b], color, k)
        if bottom is not None:
            for ring in rings:
                for (x,z),(u,v) in zip(ring, np.roll(ring,1,axis=0)):
                    self.quad((x,y,z),(u,y,v),(u,bottom,v),(x,bottom,z),np.multiply(color,.83),k)

    def box(self, center, size, col, k):
        p = np.array(center) + .5*np.array(size)*np.array([
            [-1,-1,-1],[1,-1,-1],[1,-1,1],[-1,-1,1],
            [-1,1,-1],[1,1,-1],[1,1,1],[-1,1,1]])
        for i in range(4):
            j = (i+1)%4
            self.quad(p[i],p[i+4],p[j+4],p[j],col,k)
        self.quad(*p[:4],col,k)
        self.quad(*p[4:][::-1],col,k)

    def tube(self, a, b, r, col=WHITE, k=9, n=8):
        d = np.subtract(b,a,dtype=float)
        d /= np.linalg.norm(d)
        u = np.cross(d, UP if abs(d[1])<.99 else [1,0,0])
        u /= np.linalg.norm(u)
        t = np.arange(n)[:,None]*2*pi/n
        ring = r*(u*np.cos(t)+np.cross(d,u)*np.sin(t))
        for i,q in enumerate(ring):
            p = ring[i-1]
            self.quad(a+p,a+q,b+q,b+p,col,k)
            self.tri(a,a+q,a+p,col,k)
            self.tri(b,b+p,b+q,col,k)

    def array(self, center=(0,0), axes=None):
        m = np.array(self.rows, float)
        if axes is not None:
            p = m[:,:9].reshape(-1,3,3)
            p[:,:,[0,2]] = p[:,:,[0,2]] @ axes + center
        m = m.astype('f')
        a,b,c = m[:,:9].reshape(-1,3,3).transpose(1,0,2)
        assert np.isfinite(m).all()
        return m[np.linalg.norm(np.cross(b-a,c-a),axis=1) > 2e-8]


def grass_grid(mesh, polygon, step, y):
    x0,z0,x1,z1 = polygon.bounds
    for x in np.arange(x0,x1,step):
        for z in np.arange(z0,z1,step):
            cell = polygon.intersection(sh.box(x,z,x+step,z+step))
            if cell.is_empty:
                continue
            light = .5 + .21*sin(.14*x+.09*z) + .16*cos(.21*z-.07*x) + .13*sin(.54*x-.42*z)
            dry = max(0., .48*sin(.093*x-.173*z)+.29*cos(.39*x+.53*z)-.15)
            color = np.array([np.interp(light,[0,.45,1],channel) for channel in
                              zip((54,96,44),(76,130,52),(136,168,72))])
            color = (1-dry)*color + dry*np.array([132,142,78])
            mesh.surface(cell,y,color*(1+.035*cos(pi*(x-x0)/step)),2)


def mottle_ground_base(G):
    mesh = Mesh()
    grass_grid(mesh,G,14.,0.)
    return mesh.array()


def lawns(A, path):
    mesh = Mesh()
    rng = np.random.default_rng(441)
    paths = [sh.LineString(p).buffer(2.05,quad_segs=2) for tags,p in A.values()
             if tags.get('highway') in ('footway','path','steps','cycleway')]
    paths.extend([sh.Polygon(A[189478410][1]), sh.LineString(A[189478400][1]).buffer(3)])
    for i in LAWNS:
        g = sh.Polygon(A[i][1]).buffer(0)
        # Keep mapped paths and waterways clear, including breaks in the kerb.
        cuts = sh.union_all([p for p in paths if g.intersects(p)])
        if i != 179222576:
            curb = g.boundary.buffer(.13,join_style=2).difference(cuts)
            mesh.surface(curb,.19,(182,176,159),13,.05)
        g = g.difference(cuts)
        grass_grid(mesh,g,3.2,.145)
        if i not in SHOWCASE:
            continue
        inside = g.buffer(-.29)
        if i == 490938546:
            inside = inside.difference(path.buffer(1.1)).difference(sh.box(36,328,52,348))
        x,z,u,v = inside.bounds
        p = rng.uniform([x,z],[u,v],(6000,2))
        roots = p[sh.contains_xy(inside,*p.T)][:1300]
        assert len(roots)==1300
        for j,(x,z) in enumerate(roots):
            root = np.array([x,.145,z])
            a = rng.uniform(0,2*pi)
            for b in (a,a+2.1,a+4.2):
                d = np.array([cos(b),0,sin(b)])
                side = .021*np.cross(d,UP)
                col = np.array([123,166,65])*rng.uniform(.72,1.19)
                if j%7:
                    mid = root+.046*UP+.027*d
                    mesh.quad(root-side,root+side,mid+side,mid-side,col,18)
                    mesh.tri(mid-side,mid+side,mid+rng.uniform(.03,.103)*UP+.057*d,col*1.1,18)
                else:
                    tip = root+.055*UP+.072*d
                    mesh.quad(root,tip+side*1.6,tip+.033*d+.009*UP,tip-side*1.6,(155,185,79),18)
    return mesh.array()


def frame(g):
    corners = np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]
    edges = np.diff(corners, axis=0)[:2]
    lengths = np.linalg.norm(edges, axis=1)
    u = edges[lengths.argmax()]/lengths.max()
    return corners.mean(0), np.array([u,[-u[1],u[0]]]), max(lengths), min(lengths)


def remove_old_fields(A, base):
    # Only the old horizontal sports layers, including their raised linework.
    p = base[:,:9].reshape(-1,3,3)
    mask = (base[:,12]==0) & np.isin(p[:,0,1],np.array([.33,.36,.38,.4,.42,.43],'f'))
    ids = np.flatnonzero(mask & (np.ptp(p[:,:,1],axis=1)==0))
    old = sh.union_all([sh.Polygon(A[i][1]).buffer(.25) for i in TRACKS+SOCCER+BASKET+TENNIS])
    x,_,z = p[ids].mean(1).T
    base[ids[sh.contains_xy(old,x,z)],12] = -1


def arc(x,z,r,start=0,end=2*pi):
    t = np.linspace(start,end,max(12,round((end-start)*18))+1)
    return np.column_stack([x+r*np.cos(t), z+r*np.sin(t)])


def track(mesh,L,W,south):
    # The measuring line is 30 cm outside the inside kerb.
    lane = 1.22
    radius = min(36.5,W/2-8*lane-.1)
    half = (400-2*pi*(radius+.30))/4
    axis = sh.LineString([(-half,0),(half,0)])
    def stadium(r):
        return axis.buffer(r,quad_segs=48)
    mesh.surface(stadium(radius),.345,(86,139,69),2)
    for j in range(9):
        r = radius+j*lane
        if j<8:
            mesh.surface(stadium(r+lane).difference(stadium(r)),.35,
                         (176,65,48) if j%2 else (194,77,55),24)
        mesh.surface(stadium(r+.052).difference(stadium(r-.052)),.375,WHITE,1)
    mesh.surface(sh.box(half-.14,radius,half+.14,radius+8*lane),.378,WHITE,1)
    for j in range(8):
        x = half-2*pi*lane*j
        z = radius+lane*j
        mesh.surface(sh.box(x-.089,z,x+.089,z+lane),.378,WHITE,1)
    for side in (-1,1):
        x = side*half
        apron = sh.Point(x,0).buffer(radius,quad_segs=48).intersection(
            sh.box(min(x,side*L),-radius,max(x,side*L),radius))
        mesh.surface(apron,.35,(161,68,51),24)
        if side<0:
            paint = arc(x-20,-14,6,pi/2,1.5*pi) if south else arc(x-17,0,9,pi/2,1.5*pi)
        else:
            x += 8 if south else 0
            paint = arc(x+21,0,1.0675)
            for sign in (-1,1):
                mesh.surface(sh.LineString([(x+21,0),(x+11,sign*3.15)]).buffer(.064),.375,WHITE,1)
        mesh.surface(sh.LineString(paint).buffer(.067),.375,WHITE,1)
    z = -radius+1.36
    mesh.surface(sh.box(-31,z-.66,16,z+.66),.366,(177,72,56),24)
    mesh.surface(sh.box(16,z-1.33,25,z+1.33),.369,(220,193,138),24)
    for a in (z-.66,z+.66):
        mesh.surface(sh.box(-31,a-.048,16,a+.048),.375,WHITE,1)
    mesh.surface(sh.box(14,z-.66,14.25,z+.66),.375,WHITE,1)
    return stadium(radius-.4)


def court(mesh,L,W,sport):
    lines = []
    def line(*points):
        lines.append(sh.LineString(points))
    def rect(l,w):
        lines.append(sh.box(-l,-w,l,w).boundary)
    if sport=='soccer':
        l,w = L/2-.63,W/2-.63
        scale = min(1.,l/52.5,w/34.)
        for j in range(12):
            mesh.surface(sh.box(-L/2+L*j/12,-W/2,-L/2+L*(j+1)/12,W/2),.405,
                         (80,143,65) if j%2 else (103,159,76),2)
        rect(l,w)
        line((0,-w),(0,w))
        line(*arc(0,0,9.15*scale))
        mesh.surface(sh.Point(0,0).buffer(.23*scale),.435,WHITE,1)
        for s in (-1,1):
            x = s*l
            for depth,width in [(16.5,20.16),(5.5,9.16)]:
                d,b = x-s*depth*scale,width*scale
                line((x,-b),(d,-b),(d,b),(x,b))
            spot = x-s*11*scale
            mesh.surface(sh.Point(spot,0).buffer(.2*scale),.435,WHITE,1)
            a = acos(5.5/9.15)
            line(*arc(spot,0,9.15*scale,(s+1)*pi/2-a,(s+1)*pi/2+a))
            h,b = .435+2.44*scale,3.66*scale
            mesh.tube((x,h,-b),(x,h,b),.062)
            for t in (-1,1):
                angle = atan2(-t,-s)
                line(*arc(x,t*w,scale,angle-pi/4,angle+pi/4))
                mesh.tube((x,.405,t*b),(x,h,t*b),.062)
                mesh.tube((x,h,t*b),(x+s*1.65*scale,.405,t*b),.041)
    elif sport=='basketball':
        terra = (172,82,57)
        mesh.surface(sh.box(-L/2,-W/2,L/2,W/2),.405,terra,24)
        scale = min(1.,(L-1.2)/28,(W-1.1)/15)
        l,w = 14*scale,7.5*scale
        mesh.surface(sh.box(-l,-w,l,w),.412,(57,122,158),24)
        rect(l,w)
        line((0,-w),(0,w))
        line(*arc(0,0,1.8*scale))
        for s in (-1,1):
            x = s*l
            f,b = x-s*5.8*scale,2.45*scale
            mesh.surface(sh.box(min(x,f),-b,max(x,f),b),.42,terra,24)
            line((x,-b),(f,-b),(f,b),(x,b))
            line(*arc(f,0,1.8*scale))
            hoop = x-s*1.575*scale
            a = np.arcsin(6.6/6.75)
            line((x,s*6.6*scale),*arc(hoop,0,6.75*scale,(s+1)*pi/2-a,(s+1)*pi/2+a),(x,-s*6.6*scale))
            post = x+s*.38
            board = x-s*1.2*scale
            mesh.tube((post,.405,0),(post,3.83,0),.095,(53,78,97))
            mesh.tube((post,3.83,0),(board,3.83,0),.076)
            mesh.box((board,3.91,0),(.077,1.05,1.8),WHITE,9)
            mesh.tube((board,3.48,0),(hoop,3.48,0),.032,(235,88,28))
            for j in range(24):
                def rim(t):
                    return (hoop+.225*cos(t*pi/12),3.48,.225*sin(t*pi/12))
                mesh.tube(rim(j),rim(j+1),.022,(238,83,22),9,5)
    else:
        mesh.surface(sh.box(-L/2,-W/2,L/2,W/2),.405,(63,132,89),24)
        scale = min(1.,(L-1)/23.77,(W-1)/10.97)
        l,w = 11.885*scale,5.485*scale
        mesh.surface(sh.box(-l,-w,l,w),.415,(55,116,158),24)
        rect(l,w)
        for s in (-1,1):
            b = 4.115*scale
            line((-l,s*b),(l,s*b))
            line((s*6.4*scale,-b),(s*6.4*scale,b))
            mesh.tube((0,.405,s*(w+.8)),(0,1.51,s*(w+.8)),.055,(52,69,64))
        line((-6.4*scale,0),(6.4*scale,0))
        # An open net with a sagging white headband.
        for j in range(81):
            z = (w+.8)*(j/40-1)
            h = 1.34+.17*(j/40-1)**2
            mesh.quad((0,.45,z),(0,h,z),(0,h,z+.014),(0,.45,z+.014),(37,53,54),9)
            if j:
                for k in range(7):
                    y = .46+k*.116 if k<6 else h
                    y0 = y if k<6 else prev
                    d = .014 if k<6 else .05
                    mesh.quad((0,y0,last),(0,y,z),(0,y+d,z),(0,y0+d,last),
                              WHITE if k==6 else (37,53,54),9)
            last,prev = z,h
    paint = sh.union_all([g.buffer(.075 if sport=='soccer' else .052,cap_style=2) for g in lines])
    mesh.surface(paint,.43,WHITE,1)


def fields(A):
    parts = []
    infields = []
    for i in TRACKS+SOCCER+BASKET+TENNIS:
        tags,p = A[i]
        center,axes,L,W = frame(sh.Polygon(p))
        count = {49263172:2,140957512:3}.get(i,1)
        if count>1:
            # The mapped long edge runs across the combined bank of courts.
            axes = np.array([axes[1],-axes[0]])
            L,W = W,L
        for j in range(count):
            m = Mesh()
            if i in TRACKS:
                infields.append((center,axes,track(m,L,W,i==379036006)))
            else:
                if i in SOCCER:
                    # Some mapped pitch corners cross the running lanes. Keep the
                    # exact local frame, fitting the playing rectangle inside the kerb.
                    for origin,basis,inside in infields:
                        delta = (center-origin) @ basis.T
                        if inside.contains(sh.Point(delta)):
                            corners = np.array([[-1,-1],[-1,1],[1,1],[1,-1]])*[L/2,W/2] @ axes @ basis.T
                            scale = next(r/1000 for r in range(1000,0,-1)
                                         if inside.contains(sh.Polygon(delta+corners*r/1000)))
                            L,W = L*scale,W*scale
                court(m,L,W/count,tags['sport'])
            parts.append(m.array(center+axes[1]*W*((j+.5)/count-.5),axes))
    return np.vstack(parts)


def exhibit():
    """Static exhibit. Nose toward local -Z, wheel contact plane at .96 m."""
    mesh = Mesh()
    metal,trim,dark = (165,169,170),(117,126,130),(34,39,42)
    theta = np.arange(24)*pi/12
    def oval(x,y,z,w,h):
        return np.column_stack((x+w*np.cos(theta),y+h*np.sin(theta),np.full(24,z)))

    def join(a,b,col,k=9):
        for i in range(len(a)):
            mesh.quad(a[i-1],a[i],b[i],b[i-1],col,k)

    def loft(rings):
        for j,(a,b) in enumerate(zip(rings,rings[1:])):
            grey = 152+(j*13)%23
            join(a,b,(grey,grey+2,grey+3))
        for ring in (rings[0][::-1],rings[-1]):
            for j,p in enumerate(ring):
                mesh.tri(ring.mean(0),ring[j-1],p,trim,9)

    def plate(points,offset,col=metal):
        a = np.asarray(points)-np.multiply(offset,.5)
        b = a+offset
        join(a,b,col)
        for i in range(2,len(a)):
            mesh.tri(a[0],a[i],a[i-1],col,9)
            mesh.tri(b[0],b[i-1],b[i],col,9)

    profile = [(-6.375,.025,.027),(-5.78,.235,.25),(-5.02,.46,.48),
               (-4.44,.57,.60),(-3.66,.64,.68),(-2.7,.69,.76),(-1.75,.74,.83),
               (-.75,.855,.86),(.58,.93,.86),(1.6,.965,.82),(2.86,.96,.76),
               (4.35,.94,.70),(5.75,.93,.62),(6.67,.92,.53),(7.33,.9,.46)]
    cy = 2.91
    loft([oval(0,cy,z,w,h) for z,w,h in profile])
    mesh.tube((0,cy,-7.825),(0,cy,-6.375),.019,trim,9,12)
    mesh.tube((0,cy,-6.66),(0,cy,-6.31),.033,metal,9,12)

    # Gold glazed bubble with longitudinal rails and three transverse bows.
    glass = []
    for z,w,h,y in [(-3.44,.05,.06,3.56),(-3.07,.32,.36,3.55),(-2.68,.435,.58,3.56),
                    (-2.23,.46,.65,3.58),(-1.74,.44,.58,3.62),(-1.25,.36,.41,3.65),
                    (-.76,.27,.245,3.7),(-.34,.04,.04,3.75)]:
        t = np.linspace(0,pi,17)
        glass.append(np.column_stack([w*np.cos(t),y+h*np.sin(t),np.full(len(t),z)]))
    for a,b in zip(glass,glass[1:]):
        for j in range(16):
            mesh.quad(a[j],b[j],b[j+1],a[j+1],(222,168,56),4)
        for j in (0,16):
            mesh.tube(a[j],b[j],.046,trim)
    for row in (glass[1],glass[2],glass[5]):
        for a,b in zip(row,row[1:]):
            mesh.tube(a,b,.028,trim)
    plate([(0,3.39,3.20),(0,3.28,7.36),(0,5.31,7.26),(0,5.31,6.17)],(.135,0,0))
    plate([(0,3.34,6.61),(0,3.34,7.54),(0,5.24,7.39),(0,5.24,7.15)],(.145,0,0),trim)

    def wheel(x,z,r):
        mesh.box((x,.55,z),(.95,.82,.95),(181,176,163),13)
        y = .96+r
        mesh.tube((x,y,z),(.48*x,2.48,z+.18),.079,trim)
        mesh.tube((x,y+.12,z),(.53*x,2.32,z-.56),.046,metal)
        def axle(w,r,c,k):
            mesh.tube((x-w,y,z),(x+w,y,z),r,c,k,24)
        axle(.105,r,(35,34,33),1)
        axle(.112,.55*r,metal,9)
        axle(.121,.29*r,trim,9)
    wheel(0,-3.25,.266)
    for s in (-1,1):
        wheel(s*1.54,1.51,.36)
        # Half-oval inlet lips and recessed shadow, outside the fuselage skin.
        def cheek(z,w,h,shift):
            t = np.linspace(-pi/2,pi/2,17)
            return np.column_stack([s*(shift+w*np.cos(t)),cy+h*np.sin(t),np.full(len(t),z)])
        lip = cheek(-2.37,.52,.61,.715)
        inside = cheek(-2.37,.45,.54,.735)
        back = cheek(-2.04,.39,.47,.735)
        join(lip,inside,metal)
        join(inside,back,(53,59,60))
        join(lip,cheek(-1.25,.44,.65,.75),metal)
        join(cheek(-1.25,.44,.65,.75),cheek(1.18,.17,.58,.79),trim)
        for j in range(1,16):
            mesh.tri(back[0],back[j],back[j+1],dark,1)
        mesh.box((s*.713,cy,-2.18),(.049,1.22,.67),trim,9)
        nozzle = [oval(s*.453,cy,z,r,r) for z,r in [(7.16,.442),(7.65,.414),(7.825,.396),
                                                         (7.825,.335),(7.39,.32)]]
        for j,(a,b) in enumerate(zip(nozzle,nozzle[1:])):
            join(a,b,[trim,(81,88,89),metal,dark][j])
        for i,p in enumerate(nozzle[-1]):
            mesh.tri((s*.453,cy,7.39),p,nozzle[-1][i-1],(19,22,23),1)

        def wing(x):
            t = (x-.68)/4.16
            lead = -1.43+(x-.68)*tan(55*pi/180)
            chord = 4.28-3.28*t
            return np.array([(s*x,2.86-.16*t+dy*(1-.68*t),lead+c*chord)
                             for c,dy in [(0,0),(.06,.093),(.28,.162),(.67,.115),(1,0),
                                          (.68,-.058),(.24,-.082),(.04,-.043)]])
        loft([wing(x) for x in (.68,1.41,2.03,2.82,3.56,4.22,4.84)])
        for x in (2.02,3.56):
            top = wing(x)[:4]
            for a,b in zip(top,top[1:]):
                plate([a,b,b+.156*UP,a+.156*UP],(.023,0,0),trim)
        plate([(s*.69,3.07,4.44),(s*3.09,3.14,6.77),(s*3.04,3.14,7.62),
               (s*.68,3.07,6.68)],(0,.096,0))
        plate([(s*.45,2.44,4.81),(s*.88,1.74,6.53),(s*.95,1.72,7.19),
               (s*.47,2.45,6.76)],(.069,0,0),trim)
        # Streamlined display tanks, pylons and tail vanes.
        x = s*2.52
        mesh.box((x,2.54,2.37),(.115,.46,1.36),trim,9)
        mesh.box((s*3.46,2.59,3.59),(.095,.25,1.04),metal,9)
        loft([oval(x,2.118,z,r,r) for z,r in [(.37,.02),(.63,.155),(1.1,.23),(1.65,.25),
                                               (2.61,.25),(3.25,.19),(3.87,.075),(4.14,.015)]])
        for t in (-1,1):
            plate([(x,2.12,3.31),(x+t*.46,2.12,3.94),(x+t*.47,2.12,4.13),
                   (x,2.12,4.01)],(0,.035,0))
        plate([(x,2.13,3.45),(x,2.49,4.03),(x,2.48,4.14),(x,2.13,4.)],(.035,0,0))

        # Segmented stencil projected onto the faceted nose, reading outward on each side.
        def flank(u,v):
            z = -3.64+s*u
            zs,ws,hs = zip(*profile)
            w,h = np.interp(z,zs,ws),np.interp(z,zs,hs)
            angle = np.arcsin(v/h)
            mid = (np.floor(angle*12/pi)+.5)*pi/12
            x = w*(cos(pi/24)-v/h*sin(mid))/cos(mid)
            return (s*(x+.003),cy+v,z)
        strokes = [(-.147,.244,.147,.31),(.081,.014,.147,.274),(.081,-.274,.147,-.014),
                   (-.147,-.31,.147,-.244),(-.147,-.274,-.081,-.014),
                   (-.147,.014,-.081,.274),(-.147,-.033,.147,.033)]
        for j,digit in enumerate('82254'):
            for index in {'8':'0123456','2':'01346','5':'02356','4':'1256'}[digit]:
                a,b,c,d = strokes[int(index)]
                offset = (j-2)*.39
                # Break each stroke where the fuselage taper changes.
                edges = np.linspace(b,d,9)
                cuts = sorted([a+offset,c+offset]+[s*(z+3.64) for z,_,_ in profile
                                                   if a+offset<s*(z+3.64)<c+offset])
                for left,right in zip(cuts,cuts[1:]):
                    for v,w in zip(edges,edges[1:]):
                        mesh.quad(flank(left,v),flank(right,v),flank(right,w),
                                  flank(left,w),(176,48,44),1)

    yaw = -25*pi/180
    axes = np.array([[cos(yaw),-sin(yaw)],[sin(yaw),cos(yaw)]])
    plane = mesh.array((44,338),axes)
    paving = Mesh()
    t = np.linspace(-1,1,67)
    curve = np.column_stack((45+22*t,327.5+4.4*t*t+1.24*np.sin(4*t)))
    path = sh.LineString(curve)
    for j,(a,b) in enumerate(zip(curve,curve[1:])):
        d = (b-a)/np.linalg.norm(b-a)
        n = np.array([-d[1],d[0]])
        a,b = a+.018*d,b-.018*d
        for side in (-1,1):
            flag = sh.Polygon([a+side*.015*n,b+side*.015*n,b+side*.88*n,a+side*.88*n])
            paving.surface(flag,.192,np.array([161,158,150])+((j*7+side*3)%19),24,.144)
    return np.vstack([plane,paving.array()]),path


def flagpole():
    """Tongji Siping Road Library Front Plaza ceremonial flag platform & Five-Star Red Flag."""
    cx, cz = -1.65, 185.5
    m = Mesh()

    def tapered_cyl(x, z, y0, y1, r0, r1, col, k, n=16):
        ang = np.linspace(0, 2 * pi, n, endpoint=False)
        p0 = [(x + r0 * cos(a), y0, z + r0 * sin(a)) for a in ang]
        p1 = [(x + r1 * cos(a), y1, z + r1 * sin(a)) for a in ang]
        for i in range(n):
            j = (i + 1) % n
            m.quad(p0[i], p1[i], p1[j], p0[j], col, k)
        for i in range(1, n - 1):
            m.tri(p0[0], p0[i], p0[i + 1], col, k)
            m.tri(p1[0], p1[i + 1], p1[i], col, k)

    def sphere(x, y, z, r, col, k, nu=16, nv=10):
        lats = np.linspace(-pi / 2, pi / 2, nv + 1)
        lons = np.linspace(0, 2 * pi, nu, endpoint=False)
        for i in range(nv):
            y0, r0 = y + r * sin(lats[i]), r * cos(lats[i])
            y1, r1 = y + r * sin(lats[i + 1]), r * cos(lats[i + 1])
            for j in range(nu):
                jn = (j + 1) % nu
                a0, a1 = lons[j], lons[jn]
                p00 = (x + r0 * cos(a0), y0, z + r0 * sin(a0))
                p01 = (x + r0 * cos(a1), y0, z + r0 * sin(a1))
                p10 = (x + r1 * cos(a0), y1, z + r1 * sin(a0))
                p11 = (x + r1 * cos(a1), y1, z + r1 * sin(a1))
                if i == 0:
                    m.tri(p00, p11, p10, col, k)
                elif i == nv - 1:
                    m.tri(p00, p01, p10, col, k)
                else:
                    m.quad(p00, p01, p11, p10, col, k)

    # 3-tier white granite & marble dais seated solidly at y=0
    m.box((cx, 0.21, cz), (5.8, 0.42, 5.8), (224, 220, 212), 13)
    m.box((cx, 0.53, cz), (4.6, 0.22, 4.6), (236, 234, 228), 13)
    m.box((cx, 0.75, cz), (3.4, 0.22, 3.4), (240, 238, 233), 13)

    # Front south ceremonial steps
    for sy, sh_h, sz, d_step, col in [
        (0.105, 0.21, cz - 2.95, 0.50, (232, 228, 220)),
        (0.315, 0.21, cz - 2.55, 0.45, (236, 232, 224)),
        (0.530, 0.22, cz - 2.15, 0.45, (240, 238, 232)),
        (0.750, 0.22, cz - 1.75, 0.45, (242, 240, 235)),
    ]:
        m.box((cx, sy, sz), (2.2, sh_h, d_step), col, 13)

    # White marble balustrade on Tier 3 (open 2.24 m south entrance)
    marble = (242, 240, 235)
    posts = [
        (cx - 1.58, cz - 1.58), (cx - 1.12, cz - 1.58),
        (cx + 1.12, cz - 1.58), (cx + 1.58, cz - 1.58),
        (cx - 1.58, cz), (cx + 1.58, cz),
        (cx - 1.58, cz + 1.58), (cx, cz + 1.58), (cx + 1.58, cz + 1.58),
    ]
    for px, pz in posts:
        m.box((px, 1.25, pz), (0.13, 0.78, 0.13), marble, 13)
        m.box((px, 1.68, pz), (0.15, 0.09, 0.15), marble, 13)

    spans = [
        ((cx - 1.58, cz - 1.58), (cx - 1.12, cz - 1.58)),
        ((cx + 1.12, cz - 1.58), (cx + 1.58, cz - 1.58)),
        ((cx - 1.58, cz - 1.58), (cx - 1.58, cz)),
        ((cx - 1.58, cz), (cx - 1.58, cz + 1.58)),
        ((cx + 1.58, cz - 1.58), (cx + 1.58, cz)),
        ((cx + 1.58, cz), (cx + 1.58, cz + 1.58)),
        ((cx - 1.58, cz + 1.58), (cx, cz + 1.58)),
        ((cx, cz + 1.58), (cx + 1.58, cz + 1.58)),
    ]
    for (x0, z0), (x1, z1) in spans:
        mx, mz = 0.5 * (x0 + x1), 0.5 * (z0 + z1)
        wx = max(0.08, abs(x1 - x0))
        wz = max(0.08, abs(z1 - z0))
        m.box((mx, 1.56, mz), (wx, 0.07, wz), marble, 13)
        m.box((mx, 0.94, mz), (wx, 0.07, wz), marble, 13)
        for t in (0.25, 0.5, 0.75):
            bx, bz = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
            m.box((bx, 1.25, bz), (0.055, 0.56, 0.055), (235, 233, 227), 13)

    # Polished red-granite plinth + brushed steel collar + tapered flagpole + gilded finial
    tapered_cyl(cx, cz, 0.86, 1.28, 0.48, 0.36, (128, 58, 48), 33, 12)
    tapered_cyl(cx, cz, 1.28, 1.38, 0.24, 0.17, (216, 220, 224), 9, 16)
    tapered_cyl(cx, cz, 1.35, 18.60, 0.135, 0.062, (216, 220, 224), 9, 16)
    tapered_cyl(cx, cz, 18.56, 18.64, 0.11, 0.09, (236, 198, 78), 34, 16)
    sphere(cx, 18.78, cz, 0.19, (236, 198, 78), 34, 16, 10)
    m.tube((cx + 0.09, 1.80, cz), (cx + 0.09, 18.42, cz), 0.009, (226, 226, 222), 1, 6)

    # Wind-rippled 3D Five-Star Red Flag (2.88 m x 1.92 m, hoisted y=16.38..18.30)
    yaw = 28.0 * pi / 180.0
    dx_f, dz_f = cos(yaw), sin(yaw)
    nx_f, nz_f = -sin(yaw), cos(yaw)
    ox, oz = cx + 0.07 * dx_f, cz + 0.07 * dz_f
    y_top, h_flag, w_flag = 18.30, 1.92, 2.88

    def flag_pt(u, v):
        s, t = u / 30.0, v / 20.0
        fx = w_flag * (s - 0.035 * s * s)
        dy = -0.14 * (s ** 1.7)
        w = (0.18 * sin(5.6 * s - 1.35 * t) + 0.07 * sin(11.0 * s - 2.2 * t + 0.7)) * (s ** 1.15)
        return np.array([ox + fx * dx_f + w * nx_f, y_top - h_flag * t + dy, oz + fx * dz_f + w * nz_f])

    def flag_normal(u, v):
        eps = 0.05
        du = flag_pt(min(30.0, u + eps), v) - flag_pt(max(0.0, u - eps), v)
        dv = flag_pt(u, min(20.0, v + eps)) - flag_pt(u, max(0.0, v - eps))
        n = np.cross(dv, du)
        ln = np.linalg.norm(n)
        return n / ln if ln > 1e-9 else np.array([nx_f, 0.0, nz_f])

    nu, nv = 60, 40
    us = np.linspace(0.0, 30.0, nu + 1)
    vs = np.linspace(0.0, 20.0, nv + 1)
    grid = np.array([[flag_pt(u, v) for v in vs] for u in us])
    for i in range(nu):
        for j in range(nv):
            sleeve = i == 0
            shade = 1.0 - 0.10 * sin(5.6 * (i / nu) - 1.35 * (j / nv))
            col = (245, 244, 240) if sleeve else np.clip(np.array([182, 4, 4]) * shade, 110, 198)
            m.quad(grid[i, j], grid[i, j + 1], grid[i + 1, j + 1], grid[i + 1, j], col, 1)

    for gy in (y_top - 0.06, y_top - h_flag + 0.06):
        tapered_cyl(cx, cz, gy - 0.025, gy + 0.025, 0.082, 0.082, (236, 198, 78), 34, 12)

    # Exact GB 12982-2004 vector golden stars on BOTH sides of the waving cloth
    star_gold = (252, 214, 34)
    stars = [(5.0, 5.0, 3.0, -pi / 2.0)] + [
        (su, sv, 1.0, atan2(5.0 - sv, 5.0 - su))
        for su, sv in [(10.0, 2.0), (12.0, 4.0), (12.0, 7.0), (10.0, 9.0)]
    ]
    for cu, cv, R_star, ang0 in stars:
        r_in = R_star * 0.381966
        c_pt = flag_pt(cu, cv)
        c_n = flag_normal(cu, cv)
        rim = []
        mid = []
        for idx in range(10):
            ang = ang0 + idx * (pi / 5.0)
            rad = R_star if idx % 2 == 0 else r_in
            pu, pv = cu + rad * cos(ang), cv + rad * sin(ang)
            mu, mv = cu + 0.5 * rad * cos(ang), cv + 0.5 * rad * sin(ang)
            rim.append((flag_pt(pu, pv), flag_normal(pu, pv)))
            mid.append((flag_pt(mu, mv), flag_normal(mu, mv)))
        for side in (1.0, -1.0):
            off = 0.006 * side
            pc = c_pt + off * c_n
            for idx in range(10):
                jn = (idx + 1) % 10
                m0, mn0 = mid[idx]
                m1, mn1 = mid[jn]
                r0, rn0 = rim[idx]
                r1, rn1 = rim[jn]
                pm0, pm1 = m0 + off * mn0, m1 + off * mn1
                pr0, pr1 = r0 + off * rn0, r1 + off * rn1
                if side > 0:
                    m.tri(pc, pm1, pm0, star_gold, 1)
                    m.quad(pm0, pm1, pr1, pr0, star_gold, 1)
                else:
                    m.tri(pc, pm0, pm1, star_gold, 1)
                    m.quad(pm0, pr0, pr1, pm1, star_gold, 1)

    return m.array()


def build(A,G):
    aircraft,path = exhibit()
    return {'校园 · 斑驳草坪与绿地':lawns(A,path),
            '校园地标 · 退役强5战机 82254':aircraft,
            '校园地标 · 国旗台与五星红旗':flagpole(),
            '校园 · 操场跑道与球场花纹':fields(A)}
