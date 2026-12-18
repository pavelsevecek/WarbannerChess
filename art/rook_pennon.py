"""Silk field, swallowtails and socketed standard above the assault deck."""
from math import cos, sin, sqrt, pi, degrees, radians
from mathutils import Quaternion

from forge import V, TAU, GOLD, TRIM, HIDE, IRON, WOOD, JADE, FELT, PLUME, CLOTH
from soldier import tube


def _standard(p):
    def shaft(mat, bottom, top, r, taper=None):
        p.rod(mat,(0,-.16,bottom),(0,-.16,top),r,taper,n=12)

    p.box(IRON,(0,-.16,1.089),(.065,.064,.009),.002)
    for x in [-.024,.024]:
        for y in [-.184,-.136]:
            p.rod(TRIM,(x,y,1.093),(x,y,1.097),.004,.003,n=6)
    shaft(IRON,1.093,1.116,.028,.017)
    shaft(IRON,1.116,1.18,.017)
    for z in [1.121,1.172]:
        shaft(TRIM,z,z+.006,.018)
    shaft(WOOD,1.176,1.535,.0128,.0085)
    for z in [1.35,1.53]:
        shaft(TRIM,z,z+.009,.0122)
        shaft(GOLD,z+.003,z+.005,.0127)
    p.ball(TRIM,(0,-.16,1.541),(.013,.013,.009),n=12,m=6)
    p.loft(GOLD,[(1.546,.004,.004,0,-.16),(1.553,.011,.009,0,-.16),
                 (1.575,.0006,.0006,0,-.16)],n=6,smooth=False)
    # Three leather loops over hemp whipping around the pole.
    for z in [1.377,1.448,1.519]:
        shaft(HIDE,z-.008,z+.008,.0119)
        for h in [-.006,.006]:
            tube(p,JADE,[(.0119*cos(TAU*i/12),-.16+.0119*sin(TAU*i/12),z+h)
                         for i in range(12)],.0016,n=5,closed=True)
        p.box(HIDE,(.013,-.16,z),(.016,.006,.011),.001)
        p.rod(GOLD,(.017,-.164,z),(.017,-.156,z),.0025,n=8)


# The seam at every tenth of the fly is a straight, sloping hinge. Rotating
# about that line keeps adjacent strips in contact even as the fabric twists.
def _center(u):
    return V((.009+.39*u, -.16-.135*u+.017*sin(TAU*1.63*u),
              1.45-.014*sin(pi*u)+.008*u*sin(TAU*1.43*u)))


def _across(u):
    return V((.005*u*sin(7*u), (.013*sin(12*u)+.006*sin(21*u))*sqrt(u),
              .082*(1-.08*u)))


def _cloth(u,v,tail):
    if u>.5:
        # The two tapering streamers separate at the midpoint of the fly.
        v += (1-abs(v))*(u-.5)*1.965*tail
        if v<0 and u>.9:
            u -= (u-.9)*.35
    elif .214<=u<=.286 and v==-.24:
        v += .18*sqrt(max(0,1-((u-.25)/.036)**2))
    elif u in (.153,.347):
        # Taper the embroidered keep and flare the base and corbels.
        u += (1 if u<.25 else -1)*{-.543:-.027,-.45:-.009,-.24:-.006,.409:-.027}.get(v,0)
    pt = _center(u)+_across(u)*v
    pt.y += .0016*sin(10*pi*u)**2*sin(TAU*(u+.85*v))
    return pt


def _dye(u,v):
    if abs(v)>.962:
        return PLUME
    if abs(v)>.89 or .024<u<.042:
        return GOLD
    if u>.5:
        return GOLD if abs(v)<.066 else CLOTH
    # Three merlons over a vaulted gate and an arrow loop. The device is
    # part of the cloth topology to avoid decals peeling off in the wind.
    d=abs(u-.25)
    if d>.13 or abs(v)>.655 or (-.543<v<.409 and d>.097):
        return CLOTH
    if (v>.493 and .026<d<.078) or (v<-.24 and d<.036) or (.105<v<.275 and d<.013):
        return CLOTH
    return FELT


def _panel(p,columns,rows):
    def uv(pt):
        return (.05+2.17*pt.x,.5+3.6*(pt.z-1.45))

    for side in [-1,1]:
        start=len(p.verts)
        for u in columns:
            for v in rows:
                pt=_cloth(u,v,1 if rows[-1]>0 else -1)
                pt.y+=side*.00034
                p.verts.append(pt)
        for i,(a,b) in enumerate(zip(columns,columns[1:])):
            for k,(c,d) in enumerate(zip(rows,rows[1:])):
                n=start+i*len(rows)+k
                ids=[n,n+len(rows),n+len(rows)+1,n+1]
                p.face(ids if side<0 else ids[::-1],_dye((a+b)/2,(c+d)/2),True,uv)


def build(joint):
    _standard(joint("mast","Standard",(0,-.16,1.084),"crown"))
    stations=[0,.024,.042,.074,.1,.12,.153,.172,.2,.214,.224,.237,.25,
              .263,.276,.286,.3,.328,.347,.38,.4,.425,.45,.475,.5]
    field=[-1,-.962,-.89,-.78,-.655,-.543,-.45,-.24,0,.105,.275,
           .337,.409,.493,.655,.78,.89,.962,1]
    tail=[0,.066,.21,.44,.65,.81,.89,.962,1]
    for i in range(10):
        parent=("flag",i-1) if i else "mast"
        p=joint(("flag",i),f"Silk_{i}",_center(i/10),parent)
        if i<5:
            _panel(p,[u for u in stations if i/10<=u<=(i+1)/10],field)
        else:
            columns=[(4*i+j)/40 for j in range(5)]
            _panel(p,columns,tail)
            _panel(p,columns,[-v for v in reversed(tail)])


def _heading(clip,t,u):
    def gust(mid,width):
        return max(0,1-abs(t-mid)/width)**2

    phase=TAU*(1.27*u-t/30)
    wind=(5+14*u)*sin(phase)+(2+5*u)*sin(2*phase-.6)
    if clip=="idle":
        return wind + 6*sin(TAU*(t/90-.35*u))
    if clip=="walk":
        return -24+wind+6*sin(phase-TAU*t/30)
    if clip=="attack":
        return wind+7*gust(11+5*u,9)-14*gust(21+5*u,7)+10*gust(28+4*u,8)
    # The standard topples backwards. The pennon trails it and settles.
    rest=min(1,max(0,(t-29)/13))
    return (1-rest)*(wind+29*gust(27+6*u,10))+rest*(10-5*u)


def animate(j):
    for i in range(10):
        axis=_across(i/10).normalized()
        for clip,end in [("idle",90),("walk",30),("attack",48),("die",48)]:
            keys=[]
            for f in range(end+1):
                angle=_heading(clip,f,i/10)
                if i:
                    angle-=_heading(clip,f,(i-1)/10)
                rot=Quaternion(axis,radians(angle)).to_euler()
                keys.append((f,tuple(map(degrees,rot))))
            j["flag",i].clip(clip,keys)
