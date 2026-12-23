"""旗面、草梢、艇的运动。时间以秒计。"""
from 几何 import *
poles=[(-81.7,-149.22),(-79,-151),(-76.3,-152.78)]
def flags():
    for i,(x,y) in enumerate(poles):
        col=[(28,78,161),(203,25,21),(236,237,225)][i]
        def point(a,b,d=0):return (x-a,y+d,19.55-b-(0 if i==1 else .41))
        for j in range(54):
            for k in range(32):
                a=j*.05;b=k*.05625
                quad(point(a,b),point(a+.05,b),point(a+.05,b+.05625),point(a,b+.05625),col,90+i)
        if i==1:
            for a,b,r in [(.45,.45,.27),(.9,.18,.09),(1.08,.36,.09),(1.08,.63,.09),(.9,.81,.09)]:
                th=-pi/2 if r>.1 else atan2(.45-b,.45-a)
                ray=[(a+rr*cos(th+n*pi/5),b+rr*sin(th+n*pi/5)) for n in range(10) for rr in [r if n%2==0 else r*.382]]
                for d in [-.016,.016]:
                    for l,q in enumerate(ray):tri(point(a,b,d),point(*ray[l-1],d),point(*q,d),(253,207,36),91)
        else:
            for d in (-.016,.016):
                for j in range(64):
                    def polar(r,n):return point(1.35+r*cos(n*pi/32),.9+r*sin(n*pi/32),d)
                    quad(polar(.45,j),polar(.45,j+1),polar(.41,j+1),polar(.41,j),ivory if i==0 else (31,74,134),90+i)
                for j in range(3):
                    a=1.09+.23*j
                    quad(point(a,.97,d),point(a+.18,.85,d),point(a+.18,.62,d),point(a,.85,d),ivory if i==0 else (31,74,134),90+i)
        finish('嘉园广场 · '+['蓝旗','国旗','白旗'][i])
def flutter(v,i,t):
    x,y=poles[i]
    a=x-v[:,0];b=v[:,2]-18.60
    q=pi*t
    w=3.62*a-3*q+.68*b+.35*i+.32*sin(2*q)
    drag=a*(.101*np.sin(w)+.046*np.sin(1.6*w+q*1.8-.74*b)+.145*cos(q+.6*i))
    return np.c_[x-.907*a-.4*drag,v[:,1]-.4*a+.907*drag,v[:,2]-.099*a+.056*a*np.sin(2.62*a-2*q+b)]
def blades(field):
    import shapely
    rng=np.random.default_rng(6418)
    pts=rng.uniform([157,-109],[203,-72],(181000,2))
    for x,y in pts[shapely.contains_xy(field,pts[:,0],pts[:,1])]:
        h=rng.uniform(.054,.144);w=rng.uniform(.006,.013);a=rng.uniform(0,2*pi)
        dx=w*cos(a);dy=w*sin(a)
        tri((x-dx,y-dy,.044),(x+dx,y+dy,.044),(x+3*dy-.02,y-3*dx,.044+h),
            (rng.integers(100,160),rng.integers(137,195),rng.integers(54,84)),18)
    finish('艺嘉楼草坪 · 随风草梢')
def voyage(t):
    # First pass follows the original single-boat shot.  The 80–100 s
    # finale moves the reconstructed fleet through the same water corridor.
    if t < 70:
        u=min(47.,max(11.,t))
        return np.array([-209+2.62*(u-28),101.,-.73])
    u=min(100.,max(80.,t))
    return np.array([-222+2.05*(u-80),101.,-.73])

def action(t):
    import 泛舟
    poses=泛舟.matrices(t-26)
    poses[:,:3,3]+=voyage(t)
    return poses
