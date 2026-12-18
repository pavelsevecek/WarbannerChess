"""Egyptian riding pad, flank cloth, baggage and breast collar. +Y is forward."""
from math import cos, exp, sin
from forge import V, TAU, GOLD, TRIM, WOOD, HIDE, CLOTH, PLUME, VOID
from soldier import tube, stud, shell, edge
from egyptians import disk
from egyptians_inlay import LAPIS, TURQUOISE, CARNELIAN


def _cloth(p,s):
    # Leave the ridge of the hump bare. Folds fan down from the saddle,
    # gathering into a fringed hem that clears the animal's knee and hock.
    def at(u,t,out=0):
        y=-.378+.531*u+.019*t*(1-u)**5
        hump=exp(-((y+.196)/.138)**4)
        z=.576+.07*(2*u-1)**2
        z+=t*(.966-.048*(1-u)**6-.02*u**5-z)
        x=.196-.023*(1-u)**5-.017*u**5
        x-=.035*t**4+(.112-.088*hump)*t**6
        x+=.005*sin(53*u+2*t)*(1-t)
        return V((s*(x+out),y,z))

    def row(t,out):
        return [at(i/48,t,out) for i in range(49)][::s]
    levels=[0,.036,.062,.166,.185,.207,.29,.44,.58,.69,.77,.842,.9,.95,1]
    mats=[LAPIS,GOLD,LAPIS,TURQUOISE,GOLD]
    for i,(a,b) in enumerate(zip(levels,levels[1:])):
        p.rings([row(t,0)+row(t,-.008)[::-1] for t in (a,b)],
                mats[i] if i<len(mats) else CLOTH,True,False)
    for t in (0,1):
        tube(p,GOLD,row(t,-.003),.005)
    for u in (0,1):
        tube(p,GOLD,[at(u,t,-.003) for t in levels],.005)

    # Stepped gold chevrons and turquoise beads follow the woven border.
    for i in range(12):
        path=[at((i+d)/12,.081+.03*k,.002) for d,k in
              [(0,0),(.16,0),(.16,1),(.35,1),(.35,2),(.65,2),(.65,1),(.84,1),(.84,0),(1,0)]]
        tube(p,GOLD,path,.0026)
        stud(p,at((i+.5)/12,.092,.002),.005,TURQUOISE)
    for i in range(17):
        q=at(i/16,0)
        d=V((s*.09,.065*cos(2*i),-1))
        length=.057 if i%2==0 else .037
        p.rod(TRIM,q,q+d*.017,.0036,n=6)
        stud(p,q+d*.013,.009,GOLD)
        p.rod(PLUME if i%2 else TURQUOISE,q+d*.016,q+d*length,.005,.012,n=9)


def _seat(p):
    # A low padded tree immediately in front of the hump and a raised pommel.
    shell(p,WOOD,[(.907,.143,.116,0,.025),(.965,.17,.14,0,.017),
                  (.985,.162,.138,0,.012)])
    pad=shell(p,HIDE,[(.966,.17,.146,0,.012),(.99,.173,.15,0,.012),
                      (1.018,.152,.136,0,.012),(1.029,.122,.12,0,.012)])
    edge(p,pad[1],.004,GOLD)
    edge(p,pad[2],.003,LAPIS)
    rim=shell(p,WOOD,[(.95,.113,.038,0,.132),(1.007,.12,.028,0,.136),
                     (1.048,.101,.023,0,.143),(1.065,.078,.015,0,.147)])
    for row in rim[1:]:
        edge(p,row,.003,GOLD)
    disk(p,(0,.166,1.038),.022)


def _bag(p,s):
    def profile(rows):
        return [(z,w,d,s*x,-.238) for z,w,d,x in rows]
    bag=shell(p,HIDE,profile([(.693,.03,.066,.215),(.712,.042,.084,.215),
            (.79,.041,.089,.212),(.825,.036,.085,.207),(.847,.02,.076,.203)]))
    edge(p,bag[1],.0028,TRIM)
    # The lid folds down to a clasp on the outside face of the pouch.
    lid=shell(p,CLOTH,profile([(.776,.01,.078,.247),(.793,.014,.086,.244),
        (.826,.022,.09,.232),(.85,.033,.087,.205),(.858,.024,.078,.2)]))
    edge(p,lid[0],.0035,GOLD)
    edge(p,lid[1],.0025,LAPIS)
    for dy in (-.05,.05):
        strap=[(s*x,-.238+dy,z) for x,z in [(.157,.909),(.19,.865),
               (.233,.851),(.251,.818),(.26,.783),(.255,.712),(.228,.692)]]
        tube(p,HIDE,strap,.008)
        stud(p,strap[4],.009,GOLD)
    disk(p,(s*.257,-.238,.777),.022,(s,0,0))


def _quiver(p):
    # The arrows rake aft, above the right-hand bag and clear of the elbow.
    case=shell(p,HIDE,[(.672,.015,.015,.208,-.027),(.704,.021,.022,.213,-.043),
                (.842,.027,.029,.227,-.107),(.968,.038,.047,.227,-.165)],n=20)
    for row in case:
        edge(p,row,.003,GOLD)
    shell(p,LAPIS,[(.914,.036,.042,.227,-.14),(.96,.039,.047,.227,-.161)],n=20)
    shell(p,VOID,[(.967,.033,.042,.227,-.165),(.97,.033,.042,.227,-.165)],n=20)
    disk(p,(.263,-.15,.938),.017,(1,0,0))
    for i in range(7):
        a=TAU*i/7
        foot=V((.227+.021*cos(a),-.151+.026*sin(a),.943))
        tip=V((.231+.034*cos(a),-.232+.039*sin(a),1.096+.024*cos(3*a)))
        d=(tip-foot).normalized()
        p.rod(WOOD,foot,tip,.0035,n=8)
        for k in range(3):
            b=a+TAU*k/3
            v=V((cos(b),sin(b),0))
            w=d.cross(v).normalized()*.001
            rows=[]
            for h,width in [(.067,.003),(.047,.011),(.015,.012),(.009,.003)]:
                c=tip-h*d
                rows.append([c-w,c+width*v-w,c+width*v+w,c+w])
            p.rings(rows,PLUME if k else TURQUOISE,False)
        p.rod(GOLD,tip-.012*d,tip,.004,n=7)


def _collar(p):
    # Heavy beaded straps dip beneath the root of the neck.
    for s in (-1,1):
        path=[V((s*x,y,z)) for x,y,z in [
              (.121,.115,.934),(.158,.182,.857),(.171,.25,.789),
              (.164,.315,.747),(.143,.376,.711),(.104,.416,.682),
              (.056,.434,.657),(0,.439,.648)]]
        for i,m in enumerate([GOLD,LAPIS,TURQUOISE,LAPIS,GOLD]):
            tube(p,m,[q+V((0,0,.011*(i-2))) for q in path],.007,8)
        for k in range(2,7):
            q=path[k]-V((0,0,.026))
            p.rod(GOLD,q,q-V((0,0,.029)),.004,.011,n=8)
            stud(p,q-V((0,0,.029)),.008,CARNELIAN)
    disk(p,(0,.45,.638),.042)


def build(p):
    _seat(p)
    for s in (-1,1):
        _cloth(p,s)
        _bag(p,s)
    _quiver(p)
    _collar(p)
