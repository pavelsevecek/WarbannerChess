"""Wheeled dragon ship. The ram swings in the open bay under the deck."""
from math import sin, cos, tau, pi, sqrt

from forge import V, WOOD, HORSE, SKIN, IRON, GOLD, VOID, SILVER, TRIM, CLOTH, PLUME, JADE
from rook import SiegePart, bolt
from soldier import tube
from soldier_surfaces import armor_material
import rook_carriage
import rook_ram
import rook_motion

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


def hull(s,t,h):
    # The strakes draw up to a pair of narrow stems. An arch at each end
    # leaves a clear channel for the iron ram at full extension and recoil.
    y=t*(.406+.081*h)
    x=(.183+.094*h)*sqrt(1-.999*t*t)
    sheer=t*t*(.04+.078*t**4)
    arch=max(0,min(1,(abs(t)-.603)*4.4))
    z=.249+.485*h+sheer+(.347-.22*sheer)*arch*(1-h)
    return V((s*x,y,z))


def planking(p,s):
    # Lapstrake planks have a step at the overlap. UVs follow the sweep
    # of the grain right up to the sharp bend at the stem and sternpost.
    for i in range(9):
        rows=[]
        for k in range(41):
            t=sin(pi*(k-20)/40)
            n=V((s*cos(t*pi*.5),.6*t,0)).normalized()
            a=hull(s,t,i/9)
            b=hull(s,t,(i+1)/9)
            rows.append([a-.023*n,a+.003*n,a.lerp(b,.11)+.007*n,b,b-.023*n][::-s])
        def grain(pt):
            return .1+i*.09+(pt.z-.24-.485*i/9)*1.36,.5+pt.y*.95
        p.rings(rows,[WOOD,SKIN,WOOD,HORSE][i%4],False,True,grain)
        path=[hull(s,sin(pi*(k-20)/40),i/9) for k in range(41)]
        tube(p,TRIM if i in [1,7] else VOID,path,.0035,5)
        if i<5:
            for t in [-.58,-.26,0,.26,.58]:
                q=hull(s,t,(i+.4)/9)
                bolt(p,q+X*s*.006,(s,0,0),.005,IRON)
    for h,mat,r in [(1,VOID,.016),(1.023,GOLD,.004),(.96,CLOTH,.009)]:
        tube(p,mat,[hull(s,sin(pi*(k-22)/44),h) for k in range(45)],r,8)
    for k in range(-2,3):
        t=.389*k
        pt=hull(s,t,.806)
        n=V((s*sqrt(1-t*t),.64*t,0)).normalized()
        p.rod(IRON,pt-.014*n,pt+.045*n,.027,n=10)
        shield(p,pt+n*.049,n,.092,k*pi/4)
    for d in SIDES:
        # Diagonal timber knees and wrought straps transfer the load to
        # the axle beds. The longest knees frame the openings at the ends.
        p.beam(WOOD,(s*.159,d*.211,.24),(s*.171,d*.204,.715),.053,.053,.003)
        p.beam(WOOD,(s*.167,d*.206,.269),(s*.163,-d*.198,.677),.045,.051)
        start,end=V((s*.179,d*.266,.228)),V((s*.143,d*.353,.626))
        p.beam(IRON,start,end,.032,.039)
        for t in (.15,.58,.91):
            bolt(p,start.lerp(end,t)+X*s*.015,(s,0,0),.009,GOLD)


def deck(p):
    for d in SIDES:
        p.box(WOOD,(0,d*rook_ram.SPAN,.715),(.471,.049,.05),.003)
        p.box(IRON,(0,d*.301,.657),(.317,.037,.041),.004)
        # A dark timber arch over the opening of the ram bay.
        for s in SIDES:
            p.beam(SKIN,(s*.199,d*.235,.424),(s*.135,d*.321,.638),.049,.045)
            p.beam(WOOD,(s*.122,d*.316,.638),(s*.064,d*.441,.772),.05,.034)
        for z in [.675,.724,.767]:
            p.box(TRIM,(0,d*(.339+(z-.676)*1.04),z),(.245-.91*(z-.675),.035,.03),.003)
    for i in range(-8,9):
        y=.051*i
        w=.26*sqrt(1-(y/.463)**2)
        z=.749+.05*(y/.443)**4
        p.box(HORSE if i%3 else WOOD,(0,y,z),(w*2,.05,.02),.002)
        for s in SIDES:
            bolt(p,(s*(w-.034),y,z+.01),UP,.004)
    p.box(WOOD,(0,-.047,.788),(.107,.18,.058),.006)
    for s in SIDES:
        p.box(IRON,(s*.04,-.047,.8),(.023,.185,.038),.004)
        for d in SIDES:
            bolt(p,(s*.04,-.046+d*.062,.82),UP,.008,TRIM)


def serpent(p,profile,mat):
    # The x-axis runs through the carving. The other axis follows its
    # spine so the section stays continuous through the tightest curves.
    path=[V((0,y,z)) for y,z,w,h in profile]
    rows=[]
    for i,(_,_,w,h) in enumerate(profile):
        dz=path[min(i+1,len(path)-1)]-path[max(i-1,0)]
        side=dz.cross(X).normalized()
        rows.append([path[i]+X*w*cos(tau*j/16)+side*h*sin(tau*j/16) for j in range(16)])
    p.rings(rows,mat)
    return rows


def prow(p):
    spine=serpent(p,[(.364,.66,.036,.029),(.423,.717,.045,.048),
                    (.473,.792,.047,.052),(.461,.856,.043,.047),
                    (.409,.916,.04,.04),(.376,.974,.033,.037),
                    (.386,1.032,.037,.045),(.419,1.065,.041,.045),
                    (.458,1.059,.04,.041),(.493,1.042,.033,.029),
                    (.543,1.045,.029,.025),(.558,1.065,.036,.028),
                    (.566,1.077,.032,.015)],HORSE)
    for k in [0,8,4,12]:
        tube(p,GOLD,[row[k] for row in spine],.0055)
    for k in [2,3,4,5]:
        tube(p,TRIM,spine[k],.005,7,True)
    # Open jaws, bronze-capped snout, curled lower lip and inlaid teeth.
    serpent(p,[(.414,1.027,.027,.023),(.449,1.001,.032,.019),
          (.489,.979,.028,.013),(.534,.966,.024,.012),(.547,.975,.017,.008)],TRIM)
    p.ball(GOLD,(0,.552,1.057),(.038,.029,.022))
    for s in SIDES:
        p.ball(VOID,(s*.031,.559,1.055),(.008,.012,.007),n=10,m=5)
        p.ball(VOID,(s*.038,.443,1.064),(.01,.024,.019),n=12,m=6)
        p.ball(GOLD,(s*.045,.449,1.063),(.007,.013,.011),n=10,m=6)
        p.ball(IRON,(s*.051,.452,1.063),(.003,.004,.008),n=8,m=4)
        tube(p,TRIM,[(s*.045,.484,1.064),(s*.042,.441,1.089),
             (s*.041,.387,1.102),(s*.034,.363,1.13)],.008)
        p.rod(GOLD,(s*.035,.394,1.071),(s*.061,.319,1.147),.019,.0008,9)
        for y,z,h in [(.488,1.025,.023),(.518,1.025,.02),(.54,1.026,.034)]:
            p.rod(SILVER,(s*.016,y,z),(s*.016,y-.007,z-h),.008,.0008,7)
        # Chased double braid on the cheeks of the curling neck.
        for d in SIDES:
            path=[]
            for i in range(26):
                k=1+int(i/5)
                row=spine[k][0 if s>0 else 8].lerp(spine[k+1][0 if s>0 else 8],i%5/5)
                path.append(row+V((s*.004,d*.015*sin(i*pi/5),.006*cos(i*pi/5))))
            tube(p,GOLD,path,.0034,6)
    for y,z in [(.361,.929),(.341,.972),(.346,1.025),(.371,1.06)]:
        p.rod(TRIM,(0,y+.021,z),(0,y-.039,z+.032),.022,.001,7)


def stern(p):
    # Taper the tail into a spiral rising above the rear rail.
    path=[(-.362,.656,.034,.036),(-.429,.74,.044,.043),(-.479,.815,.041,.042)]
    for i in range(32):
        u=i/31
        a=pi-.38-u*tau*1.19
        r=.113*(1-u)+.019
        path.append((-.365+cos(a)*r,.858+sin(a)*r,.035-.024*u,.036-.024*u))
    rows=serpent(p,path,HORSE)
    for i in [0,4,8,12]:
        tube(p,GOLD,[row[i] for row in rows],.0044)
    for row in rows[2::4]:
        tube(p,TRIM,row,.004,6,True)
    p.ball(GOLD,(0,*path[-1][:2]),(.022,.022,.022))


def raven(p,point,side):
    # Appliqué raven. Each flight feather follows the belly of the sail.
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
            # Extra spans follow the cambers of the sail on both faces.
            for j in range(8):
                a,b=feather(j/8)
                c,d=feather((j+1)/8)
                polygon(VOID,[a,b,d,c])
            tube(p,GOLD,[point(*feather(j/8)[0]) for j in range(9)],.0025)
    polygon(VOID,[(-.084,.073),(.03,.16),(.089,.062),(.061,-.24),
                  (.114,-.351),(-.119,-.351),(-.061,-.241)])
    polygon(VOID,[(-.074,.061),(-.049,.199),(.045,.208),(.145,.126),(.037,.13),(.043,.009)])
    p.ball(GOLD,point(.014,.159),(.01,.007,.01),n=8,m=5)


def sail(p):
    # Cloth is laced to the yard at ten points and pulled taut at the clews.
    def pt(x,z):
        w=.349-.017*z-.023*(1-z*z)
        y=-.017+.168*(1-z*z)*(1-.76*x*x)+.013*cos(7*pi*x+z)*x*x
        return V((x*w,y,1.159+.298*z+.037*(1-x*x)*max(0,-z)))
    for side in SIDES:
        base=len(p.verts)
        for j in range(25):
            for i in range(43):
                p.verts.append(pt(i/21-1,j/12-1)+Y*.001*side)
                if i and j:
                    a=base+(j-1)*43+i-1
                    mat=PLUME if (i-1)//6%2 else CLOTH
                    if j in [1,24] or i in [1,42]:
                        mat=TRIM
                    p.face([a,a+43,a+44,a+1][::side],mat,True)
        def face(x,z):
            return pt(x*side,z)+Y*side*.005
        for i in range(-5,6,2):
            for s in SIDES:
                tube(p,TRIM,[face(i/7+s*.012,k/12) for k in range(-11,12)],.0022,5)
        for s in SIDES:
            tube(p,GOLD,[face(s*.942,k/12) for k in range(-11,12)],.0037)
            for line in [0,.098]:
                tube(p,GOLD,[face(k/21,s*(.909-line)) for k in range(-20,21)],.0032)
            tube(p,TRIM,[face((k-20)/21,s*(.82+.084*(k%2))) for k in range(41)],.0023)
        for h,r,mat in [(.754,.004,TRIM),(.69,.005,GOLD)]:
            tube(p,mat,[face(h*sin(i*tau/48),h*cos(i*tau/48)) for i in range(48)],r,6,True)
        raven(p,lambda x,z: face(x,z)+Y*side*.005,side)


def rig(p):
    p.rod(WOOD,(0,-.049,.778),(0,-.049,1.537),.023,.014,16)
    for z in (.824,.879,1.392,1.46,1.524):
        p.rod(TRIM,(0,-.049,z-.009),(0,-.049,z+.009),.025 if z<1 else .019)
    p.ball(GOLD,(0,-.049,1.545),(.02,.02,.027))
    p.rod(WOOD,(-.396,-.018,1.481),(.396,-.018,1.481),.014,n=16)
    for i in range(-5,6):
        x=i*.064
        tube(p,JADE,[(x,-.021,1.442),(x,-.034,1.481),(x,-.022,1.497),
                     (x,-.004,1.488),(x,-.011,1.442)],.0045,6)
    for s in SIDES:
        p.rod(GOLD,(s*.36,-.018,1.481),(s*.404,-.018,1.481),.018,.009)
        tube(p,JADE,[(s*.351,-.018,1.481),(0,-.045,1.527)],.0048)
        for d in SIDES:
            tube(p,JADE,[(s*.32,-.018,1.481),(s*.304,d*.161,1.09),
                         (s*.19,d*.322,.743)],.0046,6)
        for d in SIDES:
            tube(p,JADE,[(s*.364,-.01,.862),(s*.246,d*.193,.718)],.0045,6)


def build():
    armor_material('siege','Longship • strakes, gilt and woven wool')
    root=SiegePart('Root')
    j={}
    def joint(key,name,pivot,parent):
        p=j[key]=SiegePart(name,pivot,root if parent is None else j[parent])
        return p
    rook_carriage.build(joint)
    rook_ram.build(joint)
    deck(joint('joists','Longship',(0,0,.715),'chassis'))
    for s in SIDES:
        planking(joint(('truss',s),'Strakes_'+str(s),(s*.191,0,.236),'chassis'),s)
    prow(joint(('screen',1),'Dragon_prow',(0,.377,.68),'chassis'))
    stern(joint(('screen',-1),'Coiled_stern',(0,-.377,.68),'chassis'))
    rig(joint('mast','Yardarm',(0,-.049,.789),'joists'))
    sail(joint('sail','Raven_sail',(0,-.018,1.481),'mast'))
    root.finish()
    for part in j.values():
        part.finish()
        if part.mesh and part.mesh.validate():
            raise ValueError('Invalid geometry on '+part.obj.name)
    rook_motion.animate(j)
