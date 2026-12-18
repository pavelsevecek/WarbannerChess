"""Leaf blades with figure hilts, bronze-spined oval shields and the druid's oak staff."""
from math import sin, cos, pi, radians
from forge import V, TAU, CLOTH, TRIM, SILVER, GOLD, IRON, HIDE, WOOD, HORSE
from soldier import tube, stud
from bishop_arms import _haft, _turn, _band
from celts_head import oak_leaf, SAGE
from celts_ornament import AMBER, GREEN, COPPER, triskele


def _blade(p,rider):
    tilt,roll=radians(19),radians(-23)
    up=V((0,sin(tilt),cos(tilt)))
    span=V((cos(roll),sin(roll)*cos(tilt),-sin(roll)*sin(tilt)))
    front=up.cross(span)
    grip=V((.162,.181,.584))
    def at(h,x=0,d=0):
        return grip+up*h+span*x+front*d
    total=.577 if rider else .52
    rows=[]
    for t,w in [(0,.021),(.07,.021),(.24,.017),(.45,.019),(.63,.024),
                (.726,.025),(.815,.022),(.907,.015),(.967,.006),(1,.00023)]:
        h=.057+t*(total-.057)
        w*=.86 if rider else 1.
        rows.append([at(h,w*x,y*min(.005,.26*w)) for x,y in
                     [(1,0),(.73,.48),(.2,.76),(0,1),(-.2,.76),(-.73,.48),
                      (-1,0),(-.73,-.48),(-.2,-.76),(0,-1),(.2,-.76),(.73,-.48)]])
    p.rings(rows,SILVER,False)
    p.rod(HIDE,at(-.057),at(.058),.011,n=16)
    for k in range(-5,6):
        p.rod(GOLD if k%4==0 else TRIM,at(k*.009),at(k*.009+.003),.0125,n=14)
    # An anthropomorphic hilt. The upright figure's feet form the guard,
    # with a pair of upswept arms flanking the head on the pommel.
    p.rod(TRIM,at(.032),at(.055),.013,.021)
    p.rod(TRIM,at(-.083),at(-.046),.008,.019)
    p.ball(GOLD,at(-.088),(.016,.016,.02),(-19,0,0))
    for s in (-1,1):
        tube(p,TRIM,[at(.044),at(.047,s*.021),at(.062,s*.036)],.009,9)
        tube(p,GOLD,[at(-.055),at(-.059,s*.024),at(-.081,s*.037)],.007,9)
        stud(p,at(.062,s*.036),.011,GOLD)
        stud(p,at(-.081,s*.037),.009,GREEN)
        stud(p,at(-.089,s*.006,.014),.0022,IRON)
        p.rod(GOLD,at(.051,0,.017*s),at(.16,0,.005*s),.004,.001,n=7)
        for h in (.09,.12,.15):
            tube(p,TRIM,[at(h+dh,x,s*.004) for x,dh in
                         [(-.013,0),(0,.012),(.013,0)]],.00145)
        stud(p,at(.05,0,s*.018),.006,GREEN)


def pawn_weapon(p):
    _blade(p,False)


def rider_weapon(p):
    _blade(p,True)


def _oval(p,width,height):
    # Curved plank core, dyed hide facing and a folded, riveted bronze rim.
    hand=V((-.162,.181,.584))
    a=radians(16)
    x=V((cos(a),sin(a),0))
    y=V((-sin(a),cos(a),0))
    z=V((0,0,1))
    def at(u,v,d=0):
        return hand+x*(u*width)+z*(v*height)+y*(.07-.027*u*u-.007*v*v+d)
    def uv(q):
        return .5+.46*(q-hand).dot(x)/width,.5+.46*(q.z-hand.z)/height
    def ring(r,d):
        return [at(r*sin(a),r*cos(a),d) for a in (i*TAU/64 for i in range(64))]
    first=len(p.verts)
    p.rings([ring(k/12,-.012) for k in range(1,13)],WOOD,True,False,uv)
    p.face(list(range(first+63,first-1,-1)),WOOD,False,uv)
    p.rings([ring(k/12,0) for k in range(12,0,-1)],CLOTH,True,False,uv)
    p.face(list(range(len(p.verts)-64,len(p.verts))),CLOTH,False,uv)
    prev=ring(.95,-.013)
    for r,d,m in [(1,-.013,HIDE),(1.013,-.009,TRIM),(1.013,-.002,TRIM),
                  (.999,.003,GOLD),(.95,.003,GOLD),(.924,.003,GREEN),(.909,.002,TRIM)]:
        row=ring(r,d)
        p.rings([prev,row],m,False,False)
        prev=row
    for i,q in enumerate(ring(.973,.003)):
        if i%2==0:
            stud(p,q,.0032,IRON)
    for i in range(-2,3):
        tube(p,HIDE,[at(i*.32,v*.7,-.012) for v in (-1,0,1)],.0012)
    p.rod(HIDE,hand-z*.064,hand+z*.064,.012)
    for s in (-1,1):
        p.rod(TRIM,hand+z*(s*.055),at(0,s*.27,-.012),.009,.013)
        p.rod(GOLD,at(0,s*.27,-.018),at(0,s*.27,-.011),.016)
    # Spindle-shaped boss with ridged extensions along the grain.
    rows=[]
    for i in range(45):
        v=(i-22)/25
        w=.049+.076*(1-abs(v))+.255*max(0,cos(v*pi*1.96))**1.5
        d=.011+.027*(1-abs(v))**3
        rows.append([at(w*u,v,.001+d*f) for u,f in
                     [(-1,0),(-.73,-.12),(.73,-.12),(1,0),(.46,.58),(0,1),(-.46,.58)]])
    p.rings(rows,TRIM,False)
    tube(p,GOLD,[row[5] for row in rows],.0027)
    for s in (-1,1):
        tube(p,GOLD,[row[0 if s<0 else 3] for row in rows],.002)
        stud(p,at(0,s*.854,.009),.009,GREEN)
    # Revolving pairs of scrolls. Each trumpet flares into a gold-edged spiral.
    for s in (-1,1):
        for side in (-1,1):
            path=[]
            for k in range(41):
                t=k/40
                a=TAU*1.27*t
                r=.292-.249*t
                u=.469-r*cos(a)
                v=.484-.09*side*s+r*.626*sin(a)
                path.append(at(u*side,v*s,.004))
            tube(p,TRIM,path,.007,7)
            tube(p,GREEN,[q+y*.004 for q in path],.0048,7)
            stud(p,path[-1]+y*.004,.009,GOLD)
            tube(p,GOLD,[q+y*.008 for q in path],.001,5)
            # A fine stroke ties each scroll to the crossbar.
            path=[at(u*side,v*s,.004) for u,v in
                  [(.469-.292,.484-.09*side*s),(.162,.30),(.206,.214),(.355,.158),(.563,.151),(.704,.19)]]
            tube(p,GOLD,path,.005,7)
            stud(p,path[-1],.008,AMBER)
    for m,r,d in [(TRIM,.055,.016),(GOLD,.05,.024),(IRON,.045,.03)]:
        p.rod(m,at(0,0,.002),at(0,0,d),r,n=28)
    triskele(p,at(0,0,.036),.043,y)


def shield(p):
    _oval(p,.147,.261)


def rider_shield(p):
    _oval(p,.136,.215)


def staff(p):
    _haft(p)
    _turn(p,WOOD,(.48,.017),(.538,.019),(.582,.026),(.62,.018),(.66,.012))
    for h in (.492,.514,.558,.573):
        _band(p,h,.025 if h>.55 else .021,.006)
    def at(x,z,y=0):
        return p.pivot+V((x,y,z))
    # The gilded crescent cradles an emerald sun between two living boughs.
    arcs=[]
    for i in range(49):
        a=2.29*(i/24-1)
        r=.013*(1-.96*(i/24-1)**2)
        arcs.append([at((.079+r*cos(b))*sin(a),.728-(.079+r*cos(b))*cos(a),r*sin(b))
                     for b in (TAU*k/10 for k in range(10))])
    p.rings(arcs,GOLD)
    p.rod(TRIM,at(0,.644),at(0,.688),.013,.006,n=12)
    for s in (-1,1):
        triskele(p,at(0,.705,.009*s),.041,(0,s,0))
        branch=[(0,.559),(.033,.596),(.073,.615),(.11,.663),(.114,.709),
                (.096,.742),(.093,.775)]
        path=[at(x*s,h) for x,h in branch]
        for i,(a,b) in enumerate(zip(path,path[1:])):
            r=.018-.0025*i
            p.rod(WOOD,a,b,r,r-.002,n=9)
            p.ball(WOOD,a,(r,r,r),n=10,m=6)
        for side in (-1,1):
            tube(p,TRIM,[q+V((0,side*(.016-.0025*k),0)) for k,q in enumerate(path)],.0026)
        for i,(x,h) in enumerate(branch[2:]):
            for k in (0,1):
                axis=V((s*(.045-.019*k-.005*i),.016*(1-2*k),.007+.026*k+.006*i))
                side=V((-axis.z,0,axis.x)).normalized()*.015
                oak_leaf(p,at(x*s,h),axis,side,GREEN if (i+k)%2 else SAGE)
            for k in (-1,1):
                stud(p,at(s*x,h,.012*k),.008,AMBER)
