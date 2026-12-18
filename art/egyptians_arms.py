"""Cast khopesh blades, arched scarab shields and the winged ankh."""
from math import cos, sin, pi, tau, radians
from forge import V, WOOD, HIDE, CLOTH, GOLD, TRIM, SILVER, IRON
from egyptians_inlay import LAPIS, TURQUOISE, CARNELIAN
from soldier import stud, tube
from bishop_arms import _haft, _turn, _band


def pawn_weapon(p):
    # The outside of the sickle carries the edge. Return the point to the
    # axis of the grip so the existing descending cut still finds its mark.
    hand=V((.162,.181,.584))
    tilt,roll=radians(19),radians(-17)
    axis=V((0,sin(tilt),cos(tilt)))
    span=V((cos(roll),sin(roll)*cos(tilt),-sin(roll)*sin(tilt)))
    normal=axis.cross(span)
    def at(h,x=0,d=0):
        return hand+axis*h+span*x+normal*d
    def oval(mat,levels):
        p.rings([[at(h,w*cos(i*tau/18),d*sin(i*tau/18)) for i in range(18)]
                 for h,w,d in levels],mat)
    # Wound leather grip, flared lotus pommel and gilded guard.
    p.rod(HIDE,at(-.062),at(.052),.011)
    for i in range(8):
        a=-.055+.012*i
        p.rod(TRIM,at(a),at(a+.003),.0116)
    oval(GOLD,[(-.096,.027,.016),(-.09,.027,.016),(-.073,.016,.014),
               (-.064,.014,.013),(-.056,.014,.014)])
    oval(LAPIS,[(-.093,.0278,.0165),(-.088,.0268,.0165)])
    oval(TRIM,[(.035,.014,.013),(.044,.016,.014),(.06,.033,.016),(.068,.033,.016)])
    oval(GOLD,[(.061,.0335,.0163),(.068,.034,.0167),(.071,.026,.011)])
    for s in (-1,1):
        stud(p,at(.054,0,.015*s),.0075,GOLD)
        stud(p,at(.054,0,.019*s),.0048,TURQUOISE)
    # Blade sections from the rectangular shank through the sweeping belly.
    # Keep a thick spine, a shallow central channel and a polished bevel.
    profile=[(.062,-.015,.015),(.096,-.016,.016),(.186,-.012,.013),
             (.209,-.013,.018),(.224,-.009,.036),(.246,.012,.072),
             (.272,.036,.098),(.298,.053,.115),(.324,.063,.126),
             (.351,.067,.13),(.375,.065,.129),(.4,.059,.124),
             (.425,.05,.113),(.446,.04,.1),(.47,.028,.078),
             (.491,.015,.052),(.505,.008,.031),(.512,.004,.017),
             (.52,-.0002,.0002)]
    section=[(1,0),(.71,.74),(.37,1.),(.16,.68),(.06,.92),
             (0,.53),(0,-.53),(.06,-.92),(.16,-.68),(.37,-1.),(.71,-.74)]
    start=len(p.verts)
    n=len(section)
    for i,(z,a,b) in enumerate(profile):
        d=min(.005,(b-a)*.24)
        p.verts.extend(at(z,a+(b-a)*u,v*d) for u,v in section)
        if i:
            for j in range(n):
                mat=SILVER if j in (0,n-1) else TRIM if j in (2,3,7,8) else GOLD
                lo=start+(i-1)*n+j
                hi=start+(i-1)*n+(j+1)%n
                p.face([lo,hi,hi+n,lo+n],mat)
    p.face(list(range(start+n-1,start-1,-1)),TRIM)
    p.face(list(range(len(p.verts)-n,len(p.verts))),SILVER)
    for s in (-1,1):
        tube(p,TRIM,[at(h,-.003,s*.005) for h in (.075,.137,.192)],.0017)
        for h in (.088,.11,.132):
            stud(p,at(h,-.003,s*.005),.0038,LAPIS)


def _wings(p,at,span,root,depth,rise):
    """Paired, ribbed pinions following either a flat disk or a curved shield."""
    for s in (-1,1):
        for i in range(7):
            reach=span*(1-.047*i)
            rows=[]
            for k in range(13):
                t=k/12
                x=root*(1-t)+reach*t
                z=span*(.098-.033*i-.029*i*t+.084*sin(t*pi)+rise*t)
                h=span*(.018+.017*t)*(1-.88*t**12)
                rows.append([at(s*x,z+v*h,u*depth) for u,v in
                         [(-.72,-1),(.72,-1),(1,-.65),(1,.65),
                          (.72,1),(-.72,1),(-1,.65),(-1,-.65)][::s]])
            p.rings(rows,(GOLD,LAPIS,GOLD,TURQUOISE,GOLD,LAPIS,GOLD)[i],False)
            tube(p,TRIM,[row[4] for row in rows],span*.01,5)


def _scarab(p,at):
    # Raised gold legs meet the sun above a domed, split lapis shell.
    for s in (-1,1):
        for points in [[(.018,.031),(.045,.068),(.031,.098),(.021,.104)],
                       [(.018,0),(.047,-.022),(.069,-.021),(.09,-.012)],
                       [(.011,-.027),(.043,-.048),(.042,-.071),(.074,-.082)]]:
            tube(p,TRIM,[at(s*x,z,.004) for x,z in points],.0055,7)
            tube(p,GOLD,[at(s*x,z,.007) for x,z in points],.0032,7)
    _wings(p,lambda x,z,d:at(x,z+.017,d+.006),.115,.021,.004,.4)
    for mat,r,d in [(TRIM,.038,.003),(GOLD,.033,.005),(LAPIS,.03,.008)]:
        p.ball(mat,at(0,.001,d),(r,.017,r*1.37),n=24,m=12)
    tube(p,GOLD,[at(0,z,.026-.01*(z/.041)**2) for z in (-.038,-.027,-.012,0,.017)],.0026)
    tube(p,GOLD,[at(x,.014-.005*(x/.03)**2,.024-.011*(x/.03)**2)
                 for x in (i*.005 for i in range(-6,7))],.003)
    p.ball(GOLD,at(0,.044,.009),(.019,.013,.012))
    p.ball(TURQUOISE,at(0,.045,.014),(.014,.01,.009))
    for mat,r,d in [(IRON,.035,.004),(GOLD,.032,.009),(CARNELIAN,.026,.012)]:
        p.rod(mat,at(0,.124,d-.007),at(0,.124,d),r,n=32)
    for i in range(-5,6):
        a=i*.284
        def pt(r):
            return at(r*sin(a),.124+r*cos(a),.004)
        p.rod(GOLD,pt(.041),pt(.072 if i%2==0 else .061),.003,.001,6)
    # A lotus fan below the scarab.
    for i in range(-3,4):
        a=i*.263
        path=[at(sin(a)*d,-.164+cos(a)*d,.005) for d in (.006,.044,.083-.004*abs(i))]
        p.rod(TRIM,path[0],path[1],.003,.009,8)
        p.rod(GOLD,path[1],path[2],.009,.0006,8)


def shield(p):
    hand=V((-.162,.181,.584))
    angle=radians(15)
    right=V((cos(angle),sin(angle),0))
    front=V((-sin(angle),cos(angle),0))
    up=V((0,0,1))
    def at(x,z,d=0):
        return hand+right*x+up*z+front*(.066-1.38*x*x+d)
    def cloth(v):
        q=v-hand
        return .5+3.1*q.dot(right),.5+1.88*q.z
    def wood(v):
        return cloth(v)[::-1]
    # Straight lower corners, a gently narrowing waist and a high arched top.
    profile=[(-.22,.129),(-.218,.139),(-.212,.143),(-.204,.145),(.076,.136)]
    profile.extend((.076+.156*sin(k*pi/42),.136*cos(k*pi/42)) for k in range(1,21))
    count=20
    for depth,mat,uv in [(0,CLOTH,cloth),(-.011,WOOD,wood)]:
        for j,(z,w) in enumerate(profile):
            for k in range(count+1):
                p.verts.append(at(w*(2*k/count-1),z,depth))
                if j and k:
                    i=len(p.verts)-1
                    quad=[i-count-2,i-1,i,i-count-1]
                    p.face(quad if depth==0 else quad[::-1],mat,True,uv)
    rim=[(w,z) for z,w in profile]+[(-w,z) for z,w in reversed(profile)]
    rim.extend((.129*(2*i/count-1),-.22) for i in range(1,count))
    outer=[at(x*.95,z*.95,-.012) for x,z in rim]
    for factor,d,mat in [(1,-.012,HIDE),(1.01,-.009,TRIM),(1.01,.002,TRIM),
                         (.995,.004,GOLD),(.954,.004,GOLD),(.943,.003,IRON),(.933,.001,TRIM)]:
        inner=[at(x*factor,z*factor,d) for x,z in rim]
        p.rings([inner,outer],mat,False,False,cloth)
        outer=inner
    for i in range(-8,9):
        a=i*pi/16
        stud(p,at(.133*sin(a),.074+.151*cos(a),.004),.0035,TRIM)
    for s in (-1,1):
        for i in range(8):
            stud(p,at(s*(.141-.0011*i),-.204+i*.035,.004),.0033,TRIM)
        tube(p,HIDE,[at(s*.069,z,-.012) for z in (-.204,.186)],.002)
        p.rod(TRIM,hand+up*.054*s,at(0,.075*s,-.011),.008,.014)
    p.rod(HIDE,hand-up*.061,hand+up*.061,.011)
    for z in (-.198,-.177):
        tube(p,GOLD,[at(k*.013,z,.003) for k in range(-10,11)],.003)
    for k in range(-8,9):
        pos=at(k*.015,-.187,.003)
        p.rod(TURQUOISE if k%2 else LAPIS,pos-front*.004,pos+front*.001,.007,n=4,smooth=False)
    _scarab(p,at)


def staff(p):
    _haft(p)
    # The flared foot of the ankh rises from a blue and gold papyrus socket.
    _turn(p,TRIM,(.479,.015),(.506,.018),(.523,.032),(.563,.032),(.589,.025),(.71,.015))
    for z,r in [(.487,.019),(.523,.033),(.559,.034),(.589,.026),(.61,.025)]:
        _band(p,z,r,.006)
    for i in range(12):
        a=tau*i/12
        t=V((cos(a),sin(a),0))
        p.rod(TURQUOISE if i%2 else LAPIS,p.pivot+t*.032+V((0,0,.529)),
              p.pivot+t*.032+V((0,0,.554)),.006,n=7)
    _turn(p,GOLD,(.607,.025),(.629,.023),(.681,.016),(.71,.016),n=12)
    center=p.pivot+V((0,0,.705))
    face=V((0,1,0))
    # A broad open loop with a pinched base and polished rolled edges.
    loop=[]
    for i in range(48):
        a=tau*i/48
        loop.append(center+V((.051*sin(a)*(1+.45*cos(a)),0,.071+.065*cos(a))))
    rows=[]
    for i,pt in enumerate(loop):
        side=(loop[(i+1)%48]-loop[i-1]).normalized().cross(face)
        rows.append([pt+face*d+side*w for d,w in [(-.008,-.012),(.008,-.012),
                 (.011,-.008),(.011,.008),(.008,.012),(-.008,.012),(-.011,.008),(-.011,-.008)]])
    p.rings(rows+[rows[0]],GOLD,False,False)
    for s in (-1,1):
        tube(p,TRIM,[pt+face*.011*s for pt in loop],.0027,6,True)
    _wings(p,lambda x,z,d:center+V((x,d,z-.009)),.176,.014,.012,-.054)
    for s in (-1,1):
        for mat,r,d in [(TRIM,.044,.017),(GOLD,.041,.021),(LAPIS,.034,.024),
                        (GOLD,.029,.026),(CARNELIAN,.024,.03)]:
            p.rod(mat,center,center+s*face*d,r,r*.95,n=32)
        for i in range(12):
            a=tau*i/12
            stud(p,center+face*s*.024+V((.03*sin(a),0,.03*cos(a))),.0021,TURQUOISE)
