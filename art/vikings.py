"""Norse warband in the same rest space as the mounted and infantry rigs."""
from math import cos, sin, pi
from forge import V, TAU, HIDE, WOOD, HORSE, GOLD, TRIM, CLOTH, PLUME, IRON, VOID, SILVER
from soldier import tube, shell, edge, stud, gauntlet, MAIL, buckle
from soldier_motion import curve
from eastern_head import dress
from vikings_head import head
from vikings_arms import axe as pawn_weapon, sword as rider_weapon, shield, staff
from vikings_royals import brooch, pelt


def weapon_pose(j,pose,t,action):
    if action=="kneel":
        # The bearded edge hangs below a sword point. Rest it on the field.
        pitch,roll,yaw=pose["hand",1]
        pose["hand",1]=(pitch+curve(t,[(20,0),(39,12)])[0],roll,yaw)


def trim(p,line,width,cycles):
    """A pair of crossing gold threads raised over a dark leather ground."""
    for s in (-1,1):
        path=[]
        for i in range(cycles*8+1):
            u=i/(cycles*8)
            a=TAU*cycles*u
            path.append(line(u,s*width*sin(a),.002*s*cos(a)))
        tube(p,GOLD if s==1 else TRIM,path,width*.31,5)


def cuirass(p,robe=False):
    shell(p,MAIL,[(.565,.107,.08),(.644,.105,.08),(.744,.126,.092),
                  (.783,.122,.087),(.817,.097,.067),(.838,.056,.04)],n=36)
    # Sleeveless wool over the hauberk. The front opening falls in a long V.
    def crease(a,v,k):
        f=.004*cos(14*a+.66*k)
        v.x+=f*sin(a)
        v.y+=f*cos(a)
        v.z-=.051*max(0,cos(a))**9*k/5
        return v
    rows=shell(p,CLOTH,[(.565,.119,.094),(.618,.115,.088),(.688,.125,.096),
                (.741,.135,.104),(.781,.124,.097),(.81,.113,.083)],crease,48)
    edge(p,rows[-1],.006,HIDE)
    for s in (-1,1):
        path=[(s*.092,.026,.825),(s*.092,.071,.789),
              (s*.081,.086,.725),(s*.065,.092,.655),(s*.067,.078,.585)]
        tube(p,HIDE,path,.01)
        for a,b in zip(path,path[1:]):
            stud(p,V(a).lerp(V(b),.51)+V((0,.009,0)),.0038,GOLD)
        brooch(p,(s*.087,.092,.758),.027,(s*.45,1,0))
    for i in range(2):
        line=[V((.083*x,.118-.026*x*x,.753-(.048+i*.026)*(1-x*x)))
              for x in (k/10 for k in range(-10,11))]
        tube(p,TRIM,line,.0021)
        for k in range(2,20,2):
            stud(p,line[k],.0045,GOLD if i==0 else SILVER)
    # The seer's pelt and pendant hang over the embroidered under-robe.
    if robe:
        pelt(p,(0,-.063,.79),.134,.065,.052,IRON,VOID)
        tube(p,HIDE,[(0,.12,.678),(0,.117,.648)],.004)
        brooch(p,(0,.116,.638),.024)
    shell(p,HIDE,[(.789,.086,.069),(.837,.06,.054)])
    collar=shell(p,PLUME,[(.806,.074,.071),(.828,.071,.063),(.844,.056,.049)])
    edge(p,collar[1],.003,GOLD)


def belt(p,robe=False):
    if not robe:
        def pleat(a,v,k):
            d=.006*cos(13*a+k*.4)*(1-k/4)
            return v+V((d*sin(a),d*cos(a),.015*cos(4*a)*(1-k/4)))
        hem=shell(p,MAIL,[(.385,.154,.13),(.406,.152,.129),(.45,.147,.121),
                          (.513,.129,.11),(.592,.105,.087)],pleat,n=48)
        edge(p,hem[0],.004,IRON)
        tunic=shell(p,CLOTH,[(.435,.156,.134),(.449,.155,.134),(.48,.144,.125),
                    (.52,.139,.12),(.576,.115,.098)],pleat,n=48)
        for i in (0,1):
            edge(p,tunic[i],.0035,TRIM)
        # A small belt pouch on the axe side and a sheathed seax opposite.
        p.box(HIDE,(.136,-.026,.513),(.05,.097,.071),.012)
        p.box(HORSE,(.151,-.026,.531),(.035,.099,.033),.008)
        stud(p,(.17,-.026,.525),.007,GOLD)
        def knife(t):
            return V((-.145-.018*t,.054-.192*t,.546-.104*t))
        p.rod(HIDE,knife(0),knife(1),.02,.009)
        p.rod(WOOD,knife(-.4),knife(0),.01)
        for k in (-.41,-.035,.06,.88):
            p.rod(TRIM,knife(k),knife(k+.05),.026 if k==-.035 else .017)
    strap=shell(p,HIDE,[(.546,.131,.11),(.552,.132,.111),(.59,.125,.106),
                  (.597,.126,.102)],n=40)
    for i in (0,3):
        edge(p,strap[i],.0028,TRIM)
    for k in range(0,40,2):
        stud(p,strap[1][k].lerp(strap[2][k],.5),.0052,GOLD)
    buckle(p,0,.114,.571,.069,.044)
    for s in (-1,1):
        p.box(HORSE,(s*.059,.099,.569),(.017,.012,.064),.004,(0,0,-s*24))


def arm(upper,fore,hand,s):
    a,b,c=upper.pivot,fore.pivot,hand.pivot
    def bend(t,v,k):
        q=b.lerp(a,(v.z-b.z)/(a.z-b.z))
        v.z+=.008*cos(t)
        return v+V((q.x,q.y,0))
    shell(upper,MAIL,[(.59,.038,.04),(.621,.043,.043),(.698,.051,.053),
          (.76,.055,.061),(.79,.045,.051)],bend)
    cuff=shell(upper,CLOTH,[(.632,.048,.047),(.655,.051,.052),(.72,.054,.058)],bend)
    for row in cuff[:2]:
        edge(upper,row,.0028,TRIM)
    cap=shell(upper,HIDE,[(.705,.061,.069),(.721,.063,.07),(.755,.067,.069),
             (.788,.066,.066),(.819,.039,.047)],bend,n=28)
    pelt(upper,a+V((s*.008,-.005,-.012)),.075,.087,.052,HORSE,HIDE)
    edge(upper,cap[0],.003,TRIM)
    fore.ball(MAIL,b,(.04,.045,.043))
    d=(c-b).normalized()
    x=d.cross(V((0,0,1))).normalized()
    y=d.cross(x)
    def point(t,a,r):
        return b.lerp(c,t)+r*(x*cos(a)+y*sin(a))
    profile=[(0,.037),(.24,.041),(.45,.038),(.94,.026),(1.12,.024)]
    rows=[[point(t,k*TAU/24,r) for k in range(24)] for t,r in profile]
    fore.rings(rows,HIDE)
    for k in range(9):
        a=k*TAU/9
        tube(fore,IRON,[point(t,a,r) for t,r in profile[1:]],.005,6)
        stud(fore,point(.37,a,.045),.0036,GOLD)
    for t,r in [(.24,.046),(.53,.043),(.93,.032),(1.06,.03)]:
        fore.rod(TRIM,point(t,0,0),point(t+.061,0,0),r,r-.001,n=16)
    gauntlet(hand,s)
    return cap


def leg(thigh,shin,boot,s):
    a,b,c=thigh.pivot,shin.pivot,boot.pivot
    def bend(t,v,k):
        q=c if v.z<b.z else a
        pt=b.lerp(q,(v.z-b.z)/(q.z-b.z))
        return v+V((pt.x,pt.y,0))
    shell(thigh,PLUME,[(.225,.036,.042),(.262,.049,.056),(.302,.058,.067),
                        (.318,.056,.066),(.363,.067,.076),(.506,.049,.064)],bend)
    shell(shin,HIDE,[(.06,.032,.034),(.142,.035,.038),(.215,.043,.048),
          (.252,.046,.055),(.282,.042,.05)],bend)
    for direction in (1,-1):
        wrap=[]
        for k in range(43):
            t=k/42
            r=.035+t*.014
            u=TAU*direction*(t*2.4+.12)
            wrap.append(bend(u,V((r*sin(u),(r+.006)*cos(u),.078+.177*t)),0))
        tube(shin,HORSE,wrap,.0055)
    for z,w in [(.08,.036),(.238,.048)]:
        band=shell(shin,HIDE,[(z,w,w+.009),(z+.02,w+.002,w+.009)],bend)
        edge(shin,band[0],.0026,TRIM)
        stud(shin,band[1][6*s],.006,GOLD)
    x,y=c.xy
    shell(boot,VOID,[(0,.035,.08,x,y+.038),(.014,.036,.082,x,y+.038)])
    shell(boot,HIDE,[(.011,.036,.083,x,y+.038),(.034,.035,.081,x,y+.04),
          (.053,.034,.062,x,y+.027),(.069,.032,.043,x,y),(.099,.033,.037,x,y)])


def mantle(p):
    # The knot is laid on the same surface as the pleats so it bends
    # with the rider's cloak when it is fitted over the saddle.
    def point(u,t,h=0):
        r=.126+.042*t
        z=.804-.403*t+.038*t*u*u+.013*sin(8*u)*t
        y=-.114-.077*t-.023*sin(pi*t)+.054*u*u+.011*sin(13*u-3*t)
        return V((u*r+.033*t*t,y-h,z))
    levels=(0,.11,.23,.35,.47,.57,.67,.76,.82,.835,.9,.916,.98,1)
    for i,(a,b) in enumerate(zip(levels,levels[1:])):
        rows=[]
        for t in (a,b):
            line=[point(1-j/20,t) for j in range(41)]
            rows.append(line+[q+V((0,.006,0)) for q in reversed(line)])
        p.rings(rows,TRIM if i in (8,10) else HIDE if i==9 else CLOTH,True,False)
    trim(p,lambda u,a,d:point(2*u-1,.867+a/.403,.004+d),.009,9)
    for s in (-1,1):
        tube(p,HIDE,[point(s,t) for t in levels],.004)
        # A pair of interwoven, elongated lozenges in the clan colors.
        rope=[]
        for k in range(48):
            a=k*TAU/48
            x=.12*s+.27*cos(a)
            z=.445+.22*sin(a)
            rope.append(point(x,z,.007+.004*s*cos(2*a)))
        tube(p,TRIM,rope,.007,7,True)
        tube(p,GOLD,[q+V((0,-.006,0)) for q in rope],.002,5,True)
    pelt(p,(0,-.083,.786),.137,.065,.043,HORSE,HIDE)


def barding(p,poll):
    for s in (-1,1):
        def at(t,z=0,d=0):
            return V((s*(.21+d)*sin(t*1.58),.235+(.244+d)*cos(t*1.58),
                      .648+.072*t+z))
        path=[at(i/24) for i in range(25)]
        tube(p,CLOTH,path,.022)
        for h in (-.022,.022):
            tube(p,TRIM,[v+V((0,0,h)) for v in path],.004)
        trim(p,lambda u,a,d:at(u,a,.023+d),.014,4)
        for t in (.33,.62,.91):
            brooch(p,at(t,-.036,.018),.028,(s*sin(t*1.58),cos(t*1.58),0))
        brooch(p,(s*.211,-.28,.68),.069,(s,0,0))
    brooch(p,(0,.51,.65),.055)
    # Gold browband with a matching central clasp between the ears.
    tube(poll,CLOTH,[(.075*sin(a),.431+.068*cos(a),1.089+.031*cos(a))
         for a in (k*pi/24 for k in range(-12,13))],.009)
    brooch(poll,(0,.507,1.131),.03,(0,.75,.66))
