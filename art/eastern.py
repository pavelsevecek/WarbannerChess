"""Field dress shared by the Middle Eastern spearman, horseman and vizier.
Use the existing infantry atlas, mounts, joints and world-space footwork.
"""
from math import sin, cos, pi
from forge import V, TAU, GOLD, TRIM, PLATE, HIDE, HORSE, CLOTH, VOID, IRON, PLUME
from soldier import shell, edge, tube, stud, MAIL, gauntlet
from eastern_head import head, dress, feather
from eastern_arms import spear as pawn_weapon, saber as rider_weapon, thrust as weapon_pose
from eastern_arms import shield, staff, rosette


def cuirass(p,robe=False):
    # A fitted hide coat over mail. Shoulder straps disappear beneath the scarf.
    shell(p,MAIL,[(.57,.087,.072),(.716,.105,.073),(.787,.105,.069),
                  (.82,.074,.061),(.851,.044,.041)])
    mat=CLOTH if robe else HIDE
    rows=shell(p,mat,[(.588,.109,.087),(.609,.103,.082),(.651,.102,.079),
                  (.699,.116,.089),(.753,.123,.093),(.787,.113,.085),
                  (.812,.093,.072),(.822,.078,.061)],n=36)
    for i in [1,2,5]:
        edge(p,rows[i],.002,TRIM if robe else HORSE)
        for k in range(0,36,3):
            stud(p,rows[i][k]+V((0,0,.005)),.003,GOLD if robe else PLATE)
    # Fluted round breast mirror with a central eight-pointed ornament.
    c=V((-.019,.089,.741))
    for mat,lo,hi,r,r2 in [(IRON,-.012,.006,.061,.062),(GOLD,.006,.012,.062,.058),
                          (TRIM,.012,.015,.053,.052),(PLATE,.015,.018,.049,.043)]:
        p.rod(mat,c+V((0,lo,0)),c+V((0,hi,0)),r,r2,32)
    rosette(p,c+V((0,.018,0)),.042)
    for k in range(16):
        a=TAU*k/16
        stud(p,c+V((.055*cos(a),.013,.055*sin(a))),.0028,GOLD)
    # Bias-cut sash, solid at the selvedge with two raised seams.
    rows=[]
    for i in range(21):
        t=i/20
        x=.091-.191*t
        y=.054+.055*sin(pi*t)**.73+.017*sin(pi*t)**2
        z=.819-.226*t
        row=[]
        for k in range(9):
            u=k/8-.5
            row.append(V((x+u*.049,y-.034*u*(1-2*t)+.003*sin(16*u+.6*t),z-.044*u)))
        rows.append(row+[v-V((0,.009,0)) for v in reversed(row)])
    p.rings(rows,PLUME)
    for k in [0,2,8]:
        tube(p,GOLD if k==0 or (robe and k==8) else CLOTH,[row[k] for row in rows],.0018)
    for k in range(3):
        z=.793+.013*k
        def wrinkle(a,v,i):
            v.z+=.006*sin(3*a+k)-.014*cos(a)
            return v
        collar=shell(p,CLOTH if k<2 else PLUME,[(z,.107-k*.009,.092-.007*k),
            (z+.012,.111-k*.01,.094-.007*k),(z+.027,.089-k*.01,.074-.006*k)],wrinkle,36)
        if k==0:
            edge(p,collar[0],.002,GOLD)


def belt(p,robe=False):
    if not robe:
        def folds(a,v,k):
            d=.005*cos(14*a+.4*k)
            v.x+=sin(a)*d
            v.y+=cos(a)*d
            v.z+=.011*sin(4*a)*(1-k/4)
            return v
        hem=shell(p,MAIL,[(.404,.145,.114),(.439,.144,.112),(.497,.128,.103),
                           (.542,.114,.094),(.592,.097,.084)],folds,48)
        edge(p,hem[0],.004,CLOTH)
        edge(p,hem[1],.002,TRIM)
        coat=shell(p,HIDE,[(.492,.138,.112),(.507,.135,.114),
                   (.57,.121,.105),(.598,.107,.085)],folds,48)
        edge(p,coat[0],.003,HORSE)
        for i in range(0,48,3):
            stud(p,coat[1][i],.003,PLATE)
        p.box(HIDE,(.13,-.018,.52),(.052,.087,.076),.011)
        p.box(HORSE,(.145,-.018,.54),(.033,.088,.036),.008)
        stud(p,(.163,-.018,.532),.005)
        # Curved sidearm in its sheath, suspended from a pair of straps.
        def at(t):
            return V((-.134-.017*t,.041-.311*t,.535-.226*t+.069*t*t))
        tube(p,HIDE,[at(i/14) for i in range(15)],.016,10)
        for t in (0,.25,.91):
            p.rod(TRIM,at(t),at(t+.069),.018,.017)
        tube(p,HORSE,[at(0),at(-.21),at(-.26)+V((0,0,.015))],.01)
        p.rod(GOLD,at(0)+V((0,.02,-.035)),at(0)+V((0,-.02,.035)),.005)
        stud(p,at(-.26)+V((0,0,.015)),.012,GOLD)
    rows=shell(p,PLUME if robe else HORSE,[(.55,.131,.11),(.56,.133,.111),
               (.59,.125,.1),(.606,.115,.094)],n=40)
    for i in (0,1,3):
        edge(p,rows[i],.0025,GOLD if robe else HIDE)
    for k in range(0,40,2):
        stud(p,rows[1][k].lerp(rows[2][k],.5),.004,TRIM)
    p.rod(TRIM,(0,.102,.575),(0,.117,.575),.03,.029,12)
    rosette(p,V((0,.117,.575)),.026)


def arm(upper,fore,hand,s):
    shoulder,elbow,wrist=upper.pivot,fore.pivot,hand.pivot
    def sleeve(a,v,k):
        q=elbow.lerp(shoulder,(v.z-elbow.z)/(shoulder.z-elbow.z))
        return v+V((q.x,q.y,0))
    shell(upper,MAIL,[(.6,.029,.034),(.644,.036,.039),(.708,.051,.054),
               (.777,.049,.057),(.798,.045,.04)],sleeve)
    band=shell(upper,HIDE,[(.622,.041,.045),(.636,.042,.046),(.648,.041,.047)],sleeve)
    edge(upper,band[-1],.002,TRIM)
    # One scalloped gold shoulder lame leaves the rings of the sleeve visible.
    def shoulder_line(a,v,k):
        v.z-=(.027*s*sin(a)+.009*cos(5*a))*(1-k/5)
        v.x-=s*.005*k
        return v
    x=shoulder.x+s*.019
    cap=shell(upper,GOLD,[(.754,.058,.079,x,0),(.766,.061,.082,x,0),
          (.787,.057,.074,x,0),(.812,.049,.059,x,0),(.826,.026,.039,x,0),
          (.829,.01,.017,x,0)],shoulder_line,28)
    edge(upper,cap[0],.003,IRON)
    edge(upper,cap[1],.002,TRIM)
    for k in range(0,28,2):
        stud(upper,cap[1][k],.003,PLATE)
        tube(upper,TRIM,[cap[1][k],cap[2][k+1],cap[3][k],cap[4][k+1]],.0018)
    # Long, flared bracer with a raised diamond lattice.
    fore.ball(HIDE,elbow,(.037,.042,.041))
    axis=(wrist-elbow).normalized()
    lateral=axis.cross(V((0,0,1))).normalized()
    normal=axis.cross(lateral)
    def at(t,a,r):
        return elbow.lerp(wrist,t)+r*(lateral*cos(a)+normal*sin(a))
    for mat,profile in [(HIDE,[(0,.035),(.32,.038),(.92,.024),(1.12,.022)]),
                        (GOLD,[(.19,.04),(.29,.041),(.56,.035),(.95,.027),(1.02,.029)])]:
        rows=[[at(t,TAU*k/20,r) for k in range(20)] for t,r in profile]
        fore.rings(rows,mat)
    for i in [0,1,3,4]:
        edge(fore,rows[i],.002,IRON if i in (0,4) else TRIM)
    for k in range(8):
        for delta in [-1,1]:
            path=[at(.29+.66*t,(k+t*delta)*pi/4,.0415-.014*t) for t in (0,.25,.5,.75,1)]
            tube(fore,TRIM,path,.0013,5)
    gauntlet(hand,s)
    return cap


def leg(thigh,shin,boot,s):
    h,k,a=thigh.pivot,shin.pivot,boot.pivot
    def bend(t,v,i):
        q=h if v.z>k.z else a
        center=k.lerp(q,(v.z-k.z)/(q.z-k.z))
        return v+V((center.x,center.y,0))
    # Overlapping halves of a mail skirt move with the knees.
    shell(thigh,CLOTH,[(.262,.041,.049),(.298,.052,.062),
                        (.411,.062,.069),(.535,.051,.064)],bend)
    def pleat(a,v,k):
        d=.004*sin(8*a+k*.28)
        v.x+=d*sin(a)
        v.y+=d*cos(a)
        v.z+=.009*sin(3*a)+.013*s*sin(a)
        return bend(a,v,k)
    hem=shell(thigh,MAIL,[(.318,.077,.093),(.349,.078,.093),(.386,.079,.094),
              (.448,.067,.082),(.491,.055,.073)],pleat,40)
    edge(thigh,hem[0],.003,TRIM)
    edge(thigh,hem[1],.0018,HIDE)
    shell(shin,HIDE,[(.05,.031,.036),(.089,.029,.031),(.167,.036,.043),
                 (.219,.042,.049),(.257,.044,.049),(.302,.04,.048)],bend)
    for z,r in [(.08,.031),(.223,.044),(.26,.045)]:
        band=shell(shin,HORSE,[(z,r,r+.006),(z+.016,r+.002,r+.009)],bend)
        edge(shin,band[1],.0017,TRIM)
        stud(shin,band[1][6 if s==1 else 18],.003)
    x,y=a.xy
    shell(boot,VOID,[(0,.033,.077,x,y+.037),(.012,.034,.08,x,y+.037)])
    shell(boot,HIDE,[(.009,.034,.08,x,y+.037),(.026,.034,.082,x,y+.041),
              (.039,.032,.074,x,y+.036),(.049,.031,.052,x,y+.014),
              (.063,.03,.041,x,y),(.089,.029,.032,x,y)])


def mantle(p):
    # A long folded cloth with an embroidered, asymmetric tail.
    def point(t,u):
        return V((u*(.113-.019*t)+.082*t*t,
             -.088-.097*t+.038*u*u-.033*sin(pi*t)+.013*sin(13*u+3*t),
             .809-.421*t+.037*t*u+.038*t*u*u+.012*sin(8*u)*t))
    levels=[0,.16,.27,.45,.67,.88,.903,.951,.969,1]
    for i,(a,b) in enumerate(zip(levels,levels[1:])):
        rows=[]
        for t in (a,b):
            row=[point(t,1-k/16) for k in range(33)]
            rows.append(row+[q+V((0,.006,0)) for q in reversed(row)])
        p.rings(rows,GOLD if i in (5,7) else CLOTH,True,False)
    for s in (-1,1):
        tube(p,TRIM,[point(t,s) for t in levels],.002)
    for i in range(9):
        pt=point(1,i/4-1)
        stud(p,pt,.005,TRIM)
        p.rod(PLUME,pt,pt+V((.004,-.005,-.024)),.003,.007,6)


def barding(p,poll):
    # A tasseled breast strap, gilt pendants and a high poll plume.
    for s in (-1,1):
        path=[]
        for i in range(16):
            t=i/15
            a=t*1.42
            pt=V((s*.201*sin(a),.235+.236*cos(a),.647+.082*t))
            path.append(pt)
            if i%3==2:
                drop=pt+V((.004*s,.005,-.056+.014*t))
                tube(p,GOLD,[pt,drop],.003)
                stud(p,drop,.009,GOLD)
                p.rod(PLUME,drop,drop-V((0,0,.058)),.006,.019,9)
        tube(p,CLOTH,path,.014,9)
        tube(p,GOLD,[q+V((0,0,.012)) for q in path],.003)
    rosette(p,V((0,.487,.654)),.045)
    poll.rod(TRIM,(0,.459,1.125),(0,.455,1.174),.021,.013)
    feather(poll,V((0,.455,1.168)),.189,.035)
