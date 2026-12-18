"""The falcon ram, a pylon gate and twin obelisks carried on four wheels."""
from math import cos, pi, sin, tau

from egyptians_inlay import CARNELIAN, LAPIS, TURQUOISE
from forge import V, CLOTH, GOLD, IRON, PLUME, SILVER, TRIM, VOID, WOOD
from rook import SIDES, SiegePart, bolt
from soldier import tube
from soldier_surfaces import armor_material
import rook_carriage
import rook_motion
import rook_ram


UP=V((0,0,1))


def falcon(p):
    # The hollow cast socket widens into the head. Each cross section
    # describes the crown and cheek below it, with a slight ridge over the eyes.
    def cast(mat,profile):
        rows=[]
        for y,r,lo,hi in profile:
            row=[]
            for k in range(28):
                a=tau*k/28
                row.append((r*cos(a)*(1-.12*sin(a)),y,(hi+lo-(hi-lo)*sin(a))*.5))
            rows.append(row)
        p.rings(rows,mat)
    cast(GOLD,[(.392,.069,.343,.48),(.406,.082,.333,.49),
               (.45,.088,.331,.502),(.482,.084,.335,.504),
               (.507,.076,.344,.499),(.534,.064,.355,.482),
               (.552,.049,.368,.464),(.568,.032,.386,.441)])
    # Concentric inlays separate the feathers from the iron shaft.
    for y,r,w,mat in [(.391,.076,.011,GOLD),(.403,.083,.009,LAPIS),
                       (.412,.087,.008,TURQUOISE),(.422,.089,.007,GOLD)]:
        p.rod(mat,(0,y,.411),(0,y+w,.411),r,r+.002,n=28)
    # The lower mandible fills out the casting behind the hooked striking edge.
    cast(TRIM,[(.514,.048,.363,.419),(.551,.04,.364,.416),
               (.574,.036,.374,.407),(.603,.022,.391,.409)])
    cast(VOID,[(.527,.046,.391,.441),(.568,.042,.383,.43),(.602,.026,.397,.429)])
    cast(GOLD,[(.537,.044,.396,.448),(.555,.043,.391,.456),
               (.577,.039,.395,.454),(.593,.033,.397,.446),
               (.606,.03,.385,.438),(.613,.024,.368,.427),
               (.620,.017,.393,.414)])
    for s in SIDES:
        # A curled tip with a dark horn edge, a nostril and kohl under the eye.
        tube(p,TRIM,[(s*.033,.576,.41),(s*.029,.599,.408),
                     (s*.018,.61,.391),(s*.011,.611,.368)],.0035)
        p.ball(VOID,(s*.04,.561,.43),(.004,.009,.005),(18,0,12*s),n=9,m=5)
        center=V((s*.065,.519,.445))
        n=V((s*.85,.526,.04))
        for mat,h,r in [(LAPIS,.003,.024),(GOLD,.008,.019),
                        (VOID,.012,.0135),(TURQUOISE,.015,.01),(VOID,.017,.0068)]:
            p.rod(mat,center+n*(h-.007),center+n*h,r+.001,r,20)
        p.ball(SILVER,center+n*.018+V((0,.003,.003)),(.0025,)*3,n=8,m=4)
        for mat,r,coords in [
            (LAPIS,.007,[(.082,.437,.445),(.082,.474,.464),(.072,.508,.47),
                         (.053,.535,.467),(.04,.553,.446)]),
            (TRIM,.004,[(.08,.437,.453),(.077,.474,.472),(.069,.507,.478),
                        (.05,.535,.474),(.035,.553,.449)]),
            (LAPIS,.006,[(.082,.441,.411),(.085,.471,.422),(.077,.496,.417),
                         (.066,.521,.423),(.053,.542,.443)]),
            (LAPIS,.008,[(.077,.503,.418),(.075,.498,.389),
                         (.068,.482,.36),(.061,.465,.35)]),
            (TURQUOISE,.004,[(.084,.455,.405),(.081,.483,.405),(.077,.492,.39),
                             (.068,.478,.361)])]:
            tube(p,mat,[(s*x,y,z) for x,y,z in coords],r,8)


def ram(joint):
    # Share the paired chain suspension and iron hoops with the timber rams.
    for s,end in [(-1,"Rear"),(1,"Front")]:
        y=s*rook_ram.SPAN
        sling=joint(("sling",s),"Sling_"+end,(0,y,rook_ram.PIVOT),"chassis")
        rook_ram._suspension(sling,y)
    beam=joint("ram","Battering_ram",(0,rook_ram.SPAN,rook_ram.HEIGHT),("sling",1))
    rook_ram._log(beam)
    rook_ram._ironwork(beam)
    falcon(joint("head","Falcon_head",(0,.4,.41),"ram"))


def glyphs(p,pt):
    # Ankh and a short column of water signs running down each jamb.
    tube(p,LAPIS,[pt(.021*sin(tau*k/24),.555+.032*cos(tau*k/24))
                  for k in range(24)],.006,7,True)
    for path in [[(0,.524),(0,.444)],[(-.035,.512),(.035,.512)]]:
        tube(p,LAPIS,[pt(x,z) for x,z in path],.0075,8)
    for z in [.394,.375]:
        tube(p,TURQUOISE,[pt(i*.011,z+.008*(i%2)) for i in range(-3,4)],.004,6)
    p.ball(CARNELIAN,pt(0,.627),(.016,.009,.016),n=12,m=6)


def eye(p,s,outer):
    # The upper lid, brow, cheek and spiral tail of the Eye of Horus in relief.
    def pt(y,z,h=.009):
        return V((s*(outer(.494+z)+h),s*y,.494+z))
    def line(path,r,mat=LAPIS):
        tube(p,GOLD,[pt(y,z,.006) for y,z in path],r+.003,7)
        tube(p,mat,[pt(y,z,.011) for y,z in path],r,7)
    def lid(t):
        return -.114+.198*t,.014+.058*sin(pi*t)+.012*t
    line([(y-.005,z+.057-.012*t) for t in [k/16 for k in range(17)]
          for y,z in [lid(t)]]+[(.127,.069),(.186,.056)],.0115)
    line([lid(i/16) for i in range(17)]+[(.122,.022),(.173,.022),(.18,.029)],.01)
    line([(-.114+.198*t,.014-.035*sin(pi*t)+.012*t) for t in
          (k/16 for k in range(17))],.006)
    tail=[(.048,.01),(.072,-.038),(.101,-.065)]
    for i in range(27):
        a=-2.17+i*.196
        r=.052-.00155*i
        tail.append((.133+r*cos(a),-.028+r*sin(a)))
    line(tail,.006)
    line([(-.039,-.019),(-.02,-.074),(-.034,-.116)],.009)
    n=V((s,0,0))
    for h,r,mat in [(.011,.04,GOLD),(.016,.032,TURQUOISE),(.021,.022,LAPIS)]:
        c=pt(-.019,.026,h)
        p.rod(mat,c-n*.008,c,r,n=24)
    bolt(p,pt(-.011,.035,.021),n,.005,SILVER)


def block(p,mat,profile):
    """Square, battered sides described by the four limits of each course."""
    p.rings([[(lo,-depth,z),(hi,-depth,z),(hi,depth,z),(lo,depth,z)]
             for z,lo,hi,depth in profile],mat,False)


def pier(p,s):
    def outer(z):
        return .253-.055*(z-.25)
    def depth(z):
        return .32-.095*(z-.25)
    for lo,hi,mat,extra in [(.231,.268,WOOD,0),(.268,.281,TRIM,.003),
                           (.281,.304,LAPIS,0),(.304,.316,GOLD,.003),
                           (.316,.666,CLOTH,0),(.666,.68,GOLD,.003),
                           (.68,.714,LAPIS,0),(.714,.738,TRIM,.004)]:
        rows=[]
        for z in (lo,hi):
            left,right=sorted((s*(.124-extra),s*(outer(z)+extra)))
            rows.append((z,left,right,depth(z)+extra))
        block(p,mat,rows)
    for d in SIDES:
        def at(x,z):
            return V((s*(outer(z)+.124)*.5+x,d*(depth(z)+.005),z))
        glyphs(p,at)
        # A rounded gold bead runs up each corner of the painted timber.
        for inner in (False,True):
            tube(p,GOLD,[(s*(.124 if inner else outer(z)),d*depth(z),z)
                         for z in [.271,.715]],.008,8)
        for z in (.295,.697):
            bolt(p,at(0,z),(0,d,0),.007,GOLD)
        for i in (-1,1):
            y=d*(.218+.013*i)
            tube(p,TRIM if i==1 else GOLD,[(s*outer(z),y,z) for z in [.316,.666]],.004)
        for i in range(6):
            z=.349+i*.055
            c=V((s*outer(z),d*(depth(z)-.035),z))
            bolt(p,c,(s,0,0),.008,GOLD if i%2 else TURQUOISE)
    eye(p,s,outer)


def winged_sun(p,d):
    def at(x,z,h=.005):
        return V((x,d*(.282+h),.84+z))
    # Two fans of graduated flight feathers with raised gold quills.
    for s in SIDES:
        def point(t,k):
            x=.04+.189*t
            rise=.032+.021*t+.021*t*t
            return at(s*(x-k*.023),rise-k*(.109-.069*t),.009)
        for i in range(10):
            a,b=i*.1,(i+1)*.1
            base=len(p.verts)
            p.verts.extend([point(a,0),point(a,1),point(b,1),point(b,0)])
            p.face(list(range(base,base+4))[::-d*s],TURQUOISE if i%2 else LAPIS)
            tube(p,GOLD,[point(a,0),point(a,1)],.0024)
        tube(p,GOLD,[point(1,0),point(1,1)],.003)
        for k in [0,.32,1]:
            tube(p,GOLD,[point(i*.1,k) for i in range(11)],.004)
    for h,r,mat in [(.013,.071,TRIM),(.017,.064,GOLD),(.02,.055,LAPIS),
                    (.025,.051,GOLD),(.027,.043,CARNELIAN)]:
        p.rod(mat,at(0,0,h-.01),at(0,0,h),r,n=36)
    p.ball(CARNELIAN,at(0,0,.026),(.042,.009,.042),n=24,m=10)


def lintel(p):
    for d in SIDES:
        p.box(WOOD,(0,d*rook_ram.SPAN,.715),(.44,.049,.052),.004)
        p.box(TRIM,(0,d*.271,.713),(.467,.032,.042),.004)
    p.box(CLOTH,(0,0,.831),(.46,.564,.202),.004)
    for z,mat in [(.736,GOLD),(.751,LAPIS),(.922,LAPIS),(.935,GOLD)]:
        p.box(mat,(0,0,z),(.476,.58,.014),.002)
    for d in SIDES:
        winged_sun(p,d)
        # Gold and lapis reed panels along the narrow sides.
        for i in range(-5,6):
            y=i*.047
            p.box(GOLD,(d*.232,y,.835),(.01,.03,.121),.002)
            p.box(LAPIS if i%2 else TURQUOISE,(d*.237,y,.835),(.004,.021,.109),.001)


def cornice(p):
    # A concave, striped cavetto above a torus, flaring out on all four sides.
    p.box(TRIM,(0,0,.947),(.501,.608,.029),.009)
    for i in range(4):
        n=V((0,1,0)) if i%2==0 else V((1,0,0))
        if i>=2:
            n=-n
        right=UP.cross(n)
        count=25 if i%2==0 else 31
        def at(u,t):
            grow=.062*t**2
            return (right*u*(.243+.052*(i%2)+grow)+n*(.295-.052*(i%2)+grow)
                    +UP*(.954+.114*t))
        for k in range(count):
            base=len(p.verts)
            for j in range(8):
                p.verts.extend([at(2*l/count-1,j/7) for l in (k,k+1)])
                if j:
                    a=base+2*j
                    mat=(LAPIS,GOLD,TURQUOISE,GOLD)[k%4]
                    p.face([a-2,a-1,a+1,a],mat,True)
    for z,mat,span,h in [(1.068,GOLD,.626,.018),(1.084,CLOTH,.63,.018),
                         (1.096,TRIM,.63,.009)]:
        p.box(mat,(0,0,z),(span,span+.104,h),.003)
    p.box(CLOTH,(0,0,1.102),(.591,.695,.014),.002)


def obelisk(p,s):
    x=s*.21
    for z,w,h,mat in [(1.12,.164,.03,TRIM),(1.141,.149,.014,LAPIS),(1.153,.14,.011,GOLD)]:
        p.box(mat,(x,0,z),(w,w,h),.002)
    def width(z):
        return .063-(z-1.157)*.097
    for z0,z1,mat in [(1.157,1.382,CLOTH),(1.382,1.393,LAPIS)]:
        rows=[]
        for z in (z0,z1):
            w=width(z)
            rows.append([(x-w,-w,z),(x+w,-w,z),(x+w,w,z),(x-w,w,z)])
        p.rings(rows,mat,False)
    p.rings([[(x-w,-w,z),(x+w,-w,z),(x+w,w,z),(x-w,w,z)]
             for w,z in [(.042,1.393),(.042,1.401),(.001,1.478)]],GOLD,False)
    for i in range(4):
        n=V((cos(pi*i/2),sin(pi*i/2),0))
        across=UP.cross(n)
        def pt(u,z):
            return V((x,0,z))+n*(width(z)+.002)+across*u
        for side in SIDES:
            tube(p,GOLD,[pt(side*width(z),z) for z in [1.157,1.388]],.0038)
        tube(p,GOLD,[pt(.024*cos(a),1.27+.087*sin(a)) for a in
                    (tau*k/24 for k in range(24))],.0034,6,True)
        bolt(p,pt(0,1.316),n,.012,CARNELIAN)
        for j in range(3):
            z=1.284-j*.03
            tube(p,LAPIS,[pt(-.012,z),pt(0,z-.011),pt(.012,z)],.0036,6)


def sanctuary(p):
    cornice(p)
    for s in SIDES:
        obelisk(p,s)
    # Inlaid scarab on the roof, visible even at the steepest camera angle.
    for s in SIDES:
        for j in range(3):
            y=.097-.09*j
            tube(p,GOLD,[(s*.051,y*.55,1.114),(s*.133,y,1.114),
                         (s*.11,1.63*y-.022,1.114),(s*.055,2.08*y-.012,1.114)],.008)
    p.ball(GOLD,(0,0,1.112),(.094,.147,.042),n=32,m=12)
    p.ball(LAPIS,(0,.08,1.13),(.071,.055,.025),n=20,m=10)
    for s in SIDES:
        p.ball(TURQUOISE,(s*.037,-.044,1.132),(.042,.087,.028),n=18,m=10)
    p.ball(GOLD,(0,.215,1.111),(.077,.077,.017),n=24,m=10)
    p.ball(CARNELIAN,(0,.215,1.12),(.064,.064,.019),n=24,m=10)


def build():
    armor_material("siege","Falcon gate • painted cedar and gilded bronze")
    root=SiegePart("Root")
    j={}
    def joint(key,name,pivot,parent):
        p=j[key]=SiegePart(name,pivot,root if parent is None else j[parent])
        return p
    rook_carriage.build(joint)
    ram(joint)
    for s,label in [(-1,"Left"),(1,"Right")]:
        pier(joint(("truss",s),"Pylon_"+label,(s*.19,0,.235),"chassis"),s)
    lintel(joint("joists","Sun_gate",(0,0,.715),"chassis"))
    sanctuary(joint("crown","Sanctuary",(0,0,.947),"chassis"))
    root.finish()
    for p in j.values():
        p.finish()
        if p.mesh and p.mesh.validate():
            raise ValueError("Invalid geometry on "+p.obj.name)
    rook_motion.animate(j)
