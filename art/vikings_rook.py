"""Wolf-headed siege ram with shielded oak trestles and a raven pennon."""
from math import cos, sin, tau, pi, sqrt, radians
from forge import V, WOOD, HORSE, SKIN, IRON, GOLD, VOID, HIDE, TRIM, CLOTH, PLUME, JADE, FELT
from rook import SiegePart, bolt
from soldier import tube
from soldier_motion import curve
from soldier_surfaces import armor_material
import rook_carriage
import rook_ram
import rook_motion
import vikings_wolf

SIDES=(-1,1)
UP=V((0,0,1))
X=V((1,0,0))
Y=V((0,1,0))


def shield(p,at,n,r,offset):
    # Planked rounds with a curved painted quartering, iron rim and domed umbo.
    c=V(at)
    u=UP.cross(n)
    def radial(a):
        return u*cos(a)+UP*sin(a)
    p.rod(WOOD,c-.012*n,c,.99*r,n=32)
    for j in range(-2,3):
        x=(j+.5)*r*.345
        h=sqrt(.94*r*r-x*x)
        p.rod(VOID,c-.012*n+u*x-UP*h,c-.012*n+u*x+UP*h,.0012,n=4)
    for i in range(32):
        def point(k,t):
            a=(i+k)*tau/32+offset+.47*t
            return c+n*.001+t*r*radial(a)
        start=len(p.verts)
        for j,t in enumerate([.2,.44,.68,.96]):
            p.verts.extend([point(k,t) for k in (0,1)])
            if j:
                a=start+2*j-2
                p.face([a,a+2,a+3,a+1],CLOTH if i%16<8 else PLUME)
        if i%8==0:
            tube(p,TRIM,[point(0,t)+n*.001 for t in (.2,.44,.68,.96)],.0022,5)
        if i%2==0:
            bolt(p,point(.5,.837),n,.0035,IRON)
    for mat,t,z,w in [(IRON,.972,-.004,.0067),(GOLD,.918,.002,.0021),
                      (TRIM,.338,.001,.0048)]:
        tube(p,mat,[c+radial(i*tau/32)*t*r+n*z for i in range(32)],w,6,True)
    p.rings([[c+h*n*r+radial(tau*i/16)*r*t for i in range(16)]
             for h,t in [(0,.31),(.086,.293),(.226,.20),(.277,.075)]],IRON)
    bolt(p,c+r*.27*n,n,.007,GOLD)


def trestle(p,s):
    # Raked posts straddle the swinging beam. Iron shoes pin their feet
    # to the sills and a pair of braces runs down to a common heel.
    n=s*X
    p.box(HORSE,(s*.21,0,.257),(.083,.704,.054),.005)
    for d in SIDES:
        foot=V((s*.21,d*.289,.235))
        top=V((s*.21,d*rook_ram.SPAN,.736))
        p.beam(WOOD,foot,top,.076,.079,.005)
        p.beam(SKIN,(s*.21,d*.016,.278),(s*.21,d*.211,.638),.057,.055,.005)
        for t in (.103,.848):
            center=foot.lerp(top,t)
            p.box(IRON,center,(.086,.087,.055),.003,(d*10.85,0,0))
            bolt(p,center+.043*n,n,.011,TRIM)
            bolt(p,center+d*.044*Y,d*Y,.009,GOLD)
        for i in range(4):
            pt=foot.lerp(top,.242+i*.018)
            tube(p,JADE,[pt+V((x*.041,y*.042,d*y*.008)) for x,y in
                 [(1,.8),(.8,1),(-.8,1),(-1,.8),(-1,-.8),(-.8,-1),(.8,-1),(1,-.8)]],.0046,6,True)
    p.box(WOOD,(s*.211,0,.685),(.079,.557,.069),.005)
    # Painted caps on the side rails identify the army from overhead.
    rail=V((s*.211,0,.721))
    p.box(CLOTH,rail,(.068,.307,.006),.002)
    braid(p,rail-.15*Y+.005*UP,rail+.15*Y+.005*UP,UP,.021)
    for d in SIDES:
        p.box(IRON,rail+d*.26*Y-.036*UP,(.084,.021,.074),.003)
        bolt(p,rail+d*.26*Y+.001*UP,UP,.008,GOLD)
    p.box(WOOD,(s*.26,0,.537),(.035,.657,.073),.004)
    for i in (-1,1,0):
        at=V((s*(.284 if i else .309),i*.223,.52 if i else .544))
        p.rod(IRON,at-n*.047,at,.027,n=12)
        shield(p,at,n,.114 if i else .137,i*pi/3)


def braid(p,start,end,n,width):
    # Interlaced gilt bands on the exposed beams.
    axis=(end-start).normalized()
    across=axis.cross(n)
    for side in SIDES:
        line=[]
        for k in range(49):
            a=k*tau/12
            line.append(start.lerp(end,k/48)+side*(width*sin(a)*across+.003*cos(a)*n))
        tube(p,GOLD,line,.003,6)


def yoke(p):
    # Two open crossbeams carry the suspension. The iron straps reach
    # down to the chain pins, leaving room between them for the ears.
    for d in SIDES:
        c=V((0,d*rook_ram.SPAN,.741))
        p.box(HORSE,c,(.567,.076,.066),.004)
        for s in SIDES:
            shoe=c+s*.211*X
            p.box(IRON,shoe,(.09,.084,.076),.004)
            bolt(p,shoe+.038*UP,UP,.017,TRIM)
            bolt(p,shoe+.042*d*Y,d*Y,.014,GOLD)
            p.box(TRIM,c+s*.272*X,(.017,.08,.07),.002)
            bearing=c+s*rook_ram.PIN*X
            p.box(IRON,bearing-.006*UP,(.04,.08,.086),.003)
            bolt(p,bearing+.037*UP,UP,.01,GOLD)
            bolt(p,bearing+.04*d*Y,d*Y,.009,TRIM)
        # Carry the shield colors up onto the front of each crossbeam.
        face=c+.039*d*Y
        p.box(CLOTH,face,(.328,.004,.047),.001)
        braid(p,face-.16*X+.005*d*Y,face+.16*X+.005*d*Y,d*Y,.015)
    # Foot of the standard, socketed in the rear beam.
    c=V((0,-rook_ram.SPAN,.774))
    p.rod(IRON,c-.005*UP,c+.02*UP,.039,.026,12)
    p.rod(TRIM,c+.012*UP,c+.021*UP,.028,n=12)


def raven(p,point,side):
    # Appliqué raven. Follow the folds of the wool on both sides.
    def polygon(mat,points):
        base=len(p.verts)
        verts=[point(x,z) for x,z in points]
        p.verts.extend(verts)
        n=(verts[1]-verts[0]).cross(verts[2]-verts[1])
        p.face(list(range(base,base+len(verts)))[::1 if n.y*side>0 else -1],mat)
    for s in SIDES:
        for i in range(5):
            u=.65-.045*i
            z=.39-.106*i
            def feather(t):
                x=s*(.06*(1-t)+u*t)
                h=(.035-.063*i)*(1-t)+z*t+.037*t*(t-1)
                return (x,h),(x-s*t*.087,h-.091)
            for j in range(8):
                a,b=feather(j/8)
                c,d=feather((j+1)/8)
                polygon(FELT,[a,b,d,c])
            tube(p,GOLD,[point(*feather(j/8)[0]) for j in range(9)],.0016)
    polygon(VOID,[(-.084,.073),(.03,.16),(.089,.062),(.061,-.24),
                  (.114,-.351),(-.119,-.351),(-.061,-.241)])
    polygon(VOID,[(-.074,.061),(-.049,.199),(.045,.208),(.145,.126),(.037,.13),(.043,.009)])
    p.ball(GOLD,point(.014,.159),(.005,.003,.005),n=8,m=5)


def pennon(p):
    foot=p.pivot
    p.rod(WOOD,foot,foot+.41*UP,.016,.009)
    for h in (.025,.052,.143,.249,.355,.389):
        r=.022 if h<.1 else .014
        p.rod(TRIM,foot+(h-.006)*UP,foot+(h+.006)*UP,r)
    p.ball(GOLD,foot+.413*UP,(.018,.018,.024))
    p.rod(TRIM,foot+.421*UP,foot+.471*UP,.014,.0005,8)
    # A tapered fly with two scalloped tails. The raven from the old
    # field standard is stitched into the wider panel against the pole.
    def cloth(u,v):
        t=u-.20*max(0,2*u-1)*(1-abs(v))
        return foot+V((.01+.39*t,-.155*t+.028*sin(tau*t*1.18)+.007*t*sin(7*t+3*v),
                       .253-.024*t+.116*v*(1-.29*t)+.011*sin(9*t)*t))
    for s in SIDES:
        for i in range(35):
            for j in range(25):
                p.verts.append(cloth(i/34,j/12-1)+s*.0008*Y)
                if i and j:
                    mat=CLOTH
                    if j in (1,24) or i in (1,34):
                        mat=TRIM
                    elif j in (2,23) or i in (2,33):
                        mat=PLUME
                    k=len(p.verts)-1
                    p.face([k-26,k-1,k,k-25][::-s],mat,True)
        raven(p,lambda x,z: cloth(.337+.414*x*s,1.61*z)+Y*s*.004,s)
    for v in (-.89,0,.89):
        q=cloth(0,v)
        tube(p,HIDE,[q+V((.01,0,0)),q+V((-.01,-.016,0)),q+V((-.027,0,0)),
                     q+V((-.01,.016,0))],.004,6,True)


def collapse(t,parts):
    rook_motion.break_up(t,parts)
    # The jaw lands on the deck after a short drop. As the log swings
    # back, lower the bearings by the rise of the pendulum as well.
    angle,drop=curve(t,[(0,0,0),(7,5,0),(10,10,0),(16,30,.026),
                        (23,46,.045),(27,42,.031),(31,45,.045)])
    lift=(rook_ram.PIVOT-rook_ram.HEIGHT)*(1-cos(radians(angle)))
    offset=(0,parts['joists'][1][1],-drop-lift)
    parts['joists']=(rook_motion.ZERO,offset)
    for s in SIDES:
        parts['sling',s]=((-angle,0,0),offset)
    parts['ram']=((angle,0,0),rook_motion.ZERO)
    # The standard folds at its socket on the rear crossbeam.
    parts['mast']=(parts['mast'][0],rook_motion.ZERO)


def build():
    armor_material('siege','Wolf ram • oak, wrought iron and gilt')
    root=SiegePart('Root')
    j={}
    def joint(key,name,pivot,parent):
        p=j[key]=SiegePart(name,pivot,root if parent is None else j[parent])
        return p
    rook_carriage.build(joint)
    rook_ram.suspended_log(joint)
    vikings_wolf.build(joint('wolf','Wolf_head',(0,.4,rook_ram.HEIGHT),'ram'))
    yoke(joint('joists','Oak_yoke',(0,0,rook_ram.PIVOT),'chassis'))
    for s,label in [(-1,'Left'),(1,'Right')]:
        trestle(joint(('truss',s),'Trestle_'+label,(s*.21,0,.235),'chassis'),s)
    pennon(joint('mast','Raven_pennon',(0,-rook_ram.SPAN,.778),'joists'))
    root.finish()
    for part in j.values():
        part.finish()
        if part.mesh and part.mesh.validate():
            raise ValueError('Invalid geometry on '+part.obj.name)
    rook_motion.animate(j,collapse)
