"""Laced armor and the three-disc mon of the ruling house."""
from math import sin, cos
from forge import V, TAU, VOID, IRON, GOLD, TRIM, CLOTH
from soldier import tube, stud

UP=V((0,0,1))


def mon(p,center,r,normal=(0,1,0)):
    c=V(center)
    n=V(normal).normalized()
    x=n.cross(UP).normalized()
    z=x.cross(n)
    p.rod(TRIM,c-n*r*.19,c,r,r*.98,28)
    p.rod(VOID,c,c+n*r*.05,r*.93,r*.92,28)
    tube(p,GOLD,[c+r*(.93*(x*sin(a/32*TAU)+z*cos(a/32*TAU))+.05*n)
                 for a in range(32)],r*.065,6,True)
    for i in range(3):
        a=i/3*TAU
        u=c+.45*r*(x*sin(a)+z*cos(a))
        p.rod(GOLD,u+n*r*.04,u+n*r*.13,.338*r,.306*r,16)


def lames(p,at,count,n=12,laces=6,cord=CLOTH):
    """Rows overlap downwards. The front edge turns under at each seam."""
    for i in range(count):
        def pt(u,t,d=0):
            return at(u,(i+t)/count,d+.004*(1-t))
        rows=[]
        for t in (-.08,0,.24,.83,1.04):
            path=[pt((k/n*2-1),t) for k in range(n+1)]
            rows.append([pt(k/n*2-1,t,-.009) for k in range(n+1)]+path[::-1])
        p.rings(rows,VOID if i%2==0 else IRON,False)
        tube(p,GOLD if i in (0,count-1) else TRIM,rows[1][n+1:],.00205)
        for k in range(laces):
            u=.88*(2*k/(laces-1)-1)
            for s in (-1,1):
                tube(p,cord,[pt(u+s*d,t,.002) for t,d in
                    [(.24,.04),(.54,.016),(.84,.046)]],.00215,5)
            if i==0 or i==count-1:
                stud(p,pt(u,.22,.002),.0026,GOLD)


def sode(p,s,royal=False):
    # Broad rectangular shoulder guards carried on the upper arms.
    size=1 if royal else .82
    c=V((s*(.164 if royal else .135),0,.797))
    def at(u,t,d):
        return c+size*V((s*(.063*(1-t)+.028-.024*u*u+d),
                         -s*u*(.087-.013*t),.008-.161*(1-t)+.01*u*u))
    lames(p,at,6 if royal else 5)
    for u in (-1,1):
        tube(p,TRIM,[at(u,t/6,.002) for t in range(7)],.0035)
    strap=[at(u/10,1,.003) for u in range(-10,11)]
    tube(p,GOLD,strap,.0045)
    for u in [-.75,.75]:
        pt=at(u,1,0)
        tube(p,CLOTH,[pt,pt+V((-.047*s,0,.017)),c+V((-.076*s,-u*.052,0))],.011)
        stud(p,pt,.007,GOLD)
    mon(p,at(0,.57,.006),.035*size,(s,0,.39))


def build(role):
    if role=='king':
        from japanese_king import build
    elif role=='queen':
        from japanese_queen import build
    else:
        raise ValueError(role)
    build()
