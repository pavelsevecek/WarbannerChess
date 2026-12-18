"""Articulated medieval combatants. Blender units equal the width of one square.
+Y points toward the opponent. Each moving assembly has its own NLA tracks.
"""
from forge import *

ZERO=(0,0,0)
parts=[]


def joint(name,pivot=ZERO,parent=None):
    p=Part(name,pivot,parent)
    parts.append(p)
    return p


def star(p,x,y,z,r,mat=TRIM):
    # Raised four-point heraldic star and central boss.
    for i in range(4):
        t=i*pi/2
        p.rod(mat,(x,y,z),(x+cos(t)*r*.78,y,z+sin(t)*r),r*.27,.0004,4,False)
    p.ball(GEM,(x,y,z),(r*.18,r*.13,r*.18),n=8,m=5)


def blade(p,x,y,z,length):
    p.rod(HIDE,(x,y,z-.105),(x,y,z+.088),.017)
    p.ball(TRIM,(x,y,z-.113),(.026,.026,.026))
    p.box(TRIM,(x,y,z+.074),(.176,.029,.019),.009)
    for s in [-1,1]:
        p.ball(TRIM,(x+s*.093,y,z+.074),(.017,.026,.024))
    p.loft(SILVER,[(z+.086,.029,.009,x,y),(z+length*.72,.021,.008,x,y),
                   (z+length-.061,.017,.007,x,y),(z+length,.001,.001,x,y)],
           4,smooth=False)
    p.rod(IRON,(x,y,z+.083),(x,y,z+length*.70),.008,.002,6)
    star(p,x,y+.015,z+.078,.042)


def shield(p,x,y,z,large):
    for depth,width,mat in [(0,1.,TRIM),(.012,.88,PLATE),(.019,.68,CLOTH)]:
        w=(.141 if large else .124)*width
        h=(.208 if large else .17)*width
        def row(t,f):
            return [(x+w*i*f/4,y+depth+d-(i/4)**2*.036*f,z+h*t)
                    for d,ran in [(-.018,range(-4,5)),(0,range(4,-5,-1))] for i in ran]
        p.rings([row(-1.13,.016),row(-.64,.63),row(-.23,.94),row(.81,1),row(1,.07)],mat,False)
    star(p,x,y+.023,z,.107)
    for s in (-1,1):
        for t in [-.19,.22,.69]:
            p.ball(TRIM,(x+s*.114,y-.019,z+t*.17),(.007,.007,.007),n=7,m=4)


def mantle(p,role):
    regal=role in ("queen","king")
    length=.676 if regal else .29
    def drape(t,u,extra=0):
        width=.145+.074*t
        fold=.015*cos(u*4*pi+.48*t)*(.38+t)
        return (width*u+.019*t*t, -.129-.096*t+.060*u*u+fold-extra,
                .732-length*t+.049*t*u*u+.007*t*sin(u*17))
    # Real thickness at the selvedge keeps the folds visible from both sides.
    levels=[0,.18,.39,.64,.87,.913,.945,1.]
    for i,(a,b) in enumerate(zip(levels,levels[1:])):
        rows=[]
        for t in [a,b]:
            rows.append([drape(t,j/16.,d) for d,ran in
                [(0,range(16,-17,-1)),(-.007,range(-16,17))] for j in ran])
        p.rings(rows,TRIM if i==5 else CLOTH,False,False)
    for s in (-1,1):
        p.path(TRIM,[drape(t,s,.002) for t in levels],.0045)
    y=drape(.42,0)[1]-.032
    star(p,0,y,.737-length*.42,.097 if regal else .062)
    if regal:
        for s in (-1,1):
            p.path(TRIM,[(0,y,.737-length*.42+.100),(s*.087,y,.737-length*.42),
                         (0,y-.014,.737-length*.42-.136)],.0045)


def head(p,role):
    # Rolled brow, slotted visor, projecting beak and riveted cheek plates.
    king=role=="king"
    queen=role=="queen"
    p.loft(IRON,[(.704,.117,.095),(.746,.109,.097),(.812,.071,.073)])
    p.loft(PLATE,[(.787,.087,.095,0,-.012),(.878,.091,.101,0,-.006),
                  (.916,.074,.084),(.944,.046,.053),(.958,.009,.021)],24)
    p.loft(VOID,[(.826,.084,.096,0,.009),(.866,.088,.105,0,.009)])
    p.loft(PLATE,[(.856,.096,.119,0,.002),(.87,.096,.12,0,.002),
             (.897,.085,.098),(.927,.06,.069),(.95,.026,.036)],20)
    p.loft(TRIM,[(.854,.096,.12,0,.002),(.862,.097,.121,0,.002)])
    p.loft(PLATE,[(.761,.055,.072,0,.018),(.781,.072,.096,0,.02),
                 (.82,.088,.128,0,.023),(.84,.089,.113,0,.009)],12,smooth=False)
    p.rod(TRIM,(0,.126,.838),(0,.122,.863),.006)
    p.rod(IRON,(0,.149,.82),(0,.094,.763),.005,.002)
    for s in (-1,1):
        p.ball(TRIM,(s*.093,.014,.843),(.006,.015,.015),n=9,m=6)
        p.ball(PLATE,(s*.086,-.024,.815),(.011,.053,.054))
        for i in range(4):
            p.box(VOID,(s*(.021+.013*i),.138-.009*i,.811),(.005,.011,.029),.001,
                  (19,s*10,-s*30))
        for i in range(3):
            p.ball(TRIM,(s*(.026+.022*i),.12-.01*i,.867),(.004,.004,.004),n=6,m=4)
    p.ball(CLOTH,(0,0,.929),(.093,.091,.07))
    p.rod(GOLD,(0,0,.876),(0,0,.94),.099,.111,20)
    p.rod(IRON,(0,0,.889),(0,0,.921),.106,.11,20)
    for i in range(12):
        a=i*TAU/12
        h=(1.052 if queen else 1.01)-.047*(i%2)
        p.rod(GOLD,(.091*sin(a),.091*cos(a),.927),
             (.121*sin(a),.121*cos(a),h),.031,.003,5,False)
        p.ball(GOLD,(.12*sin(a),.12*cos(a),h),(.008,.008,.012),n=8,m=5)
        p.ball(GEM,(.109*sin(a),.109*cos(a),.905),(.01,.01,.016),n=8,m=5)
    if king:
        p.box(GOLD,(0,0,1.05),(.026,.023,.158),.005)
        p.box(GOLD,(0,0,1.077),(.112,.024,.023),.005)
    else:
        # Braids fall below the edge of the queen's coronet.
        for s in [-1,1]:
            for i in range(9):
                p.ball(HORSE,(s*(.075+.006*sin(i*2)),-.066-.009*i,.865-.029*i),
                       (.026,.025,.035),n=9,m=5)


def staff(p,x,y,z):
    p.rod(TRIM,(x,y,.111),(x,y,1.101),.017,.014)
    p.rod(HIDE,(x,y,z-.06),(x,y,z+.06),.02)
    for h,r in [(.13,.025),(.954,.031),(1,.025),(1.04,.041)]:
        p.ball(TRIM,(x,y,h),(r,r,.02))
    p.ball(GEM,(x,y,1.11),(.043,.043,.061))
    for i in range(4):
        t=i*pi/2
        p.path(TRIM,[(x,y,1.023),(x+.073*sin(t),y+.073*cos(t),1.105),(x,y,1.192)],.009)
    p.rod(TRIM,(x,y,1.18),(x,y,1.254),.025,.001)


def upper(parent,role):
    torso=joint("Breastplate",(0,0,.43),parent)
    torso.origin.z+=.093
    torso.obj.location=torso.origin
    slim=.87 if role=="queen" else 1
    torso.loft(PLATE,[(.417,.125,.097),(.502,.127*slim,.097),(.552,.132*slim,.1),
                    (.643,.182*slim,.144),(.714,.166,.119),(.744,.109,.091)])
    torso.loft(TRIM,[(.482,.135,.11),(.503,.136,.11)])
    torso.loft(HIDE,[(.457,.143,.115),(.488,.143,.112)])
    torso.box(TRIM,(0,.116,.474),(.068,.017,.053),.006)
    for i in range(3):
        z=.503+i*.034
        torso.loft(TRIM,[(z,.136+i*.012,.104+i*.011),(z+.008,.14+i*.012,.109+i*.011)])
    star(torso,0,.145,.669,.073)
    torso.loft(TRIM,[(.717,.126,.124),(.727,.126,.122),(.738,.112,.108),(.766,.103,.1)])
    cape=joint("Mantle",(0,-.082,.722),torso)
    mantle(cape,role)
    cape.clip("idle",[(0,ZERO),(27,(-5,1,1)),(65,(-1,-2,-1)),(90,ZERO)])
    cape.clip("walk",[(0,(-7,1,0)),(12,(-16,-4,1)),(24,(-7,1,0))])
    cape.clip("attack",[(0,ZERO),(10,(-12,-3,2)),(18,(-27,7,0)),(36,ZERO)])
    cape.clip("die",[(0,ZERO),(10,(-14,0,2)),(31,(0,0,0))])
    if role in ("king","queen"):
        torso.loft(PLATE,[(.702,.194,.144),(.75,.157,.132),(.778,.118,.11)],40,16,.047)
        torso.loft(TRIM,[(.704,.196,.147),(.712,.195,.146)],40,16,.047)
    helm=joint("Helm",(0,0,.754),torso)
    head(helm,role)
    torso.clip("idle",[(0,ZERO),(44,(-2,1,2),(0,0,.012)),(90,ZERO)])
    helm.clip("idle",[(0,ZERO),(26,(2,0,-9)),(63,(-4,1,7)),(90,ZERO)])
    torso.clip("walk",[(0,(5,0,-8)),(12,(5,0,8)),(24,(5,0,-8))])
    torso.clip("attack",[(0,ZERO),(10,(-12,0,28)),(17,(27,0,-22),(0,.055,-.035)),
                         (22,(21,0,-16)),(36,ZERO)])
    torso.clip("die",[(0,ZERO),(8,(-24,2,13)),(23,(6,0,-11)),(33,ZERO)])
    helm.clip("die",[(0,ZERO),(10,(-32,0,24)),(31,(23,0,-12))])
    for s in (-1,1):
        shoulder=(s*.181,0,.679)
        elbow=(s*.227,.04,.522)
        wrist=(s*.229,.197,.566)
        a=joint("Sword_arm" if s<0 else "Guard_arm",shoulder,torso)
        f=joint("Gauntlet",elbow,a)
        a.rod(IRON,shoulder,elbow,.067,.051)
        for j in range(3):
            z=.598+j*.051
            x=s*(.208-j*.01)
            w=.068+.008*j
            a.loft(PLATE,[(z,w,.093,x,0),(z+.013,w,.096,x,0),
                          (z+.051,w*.74,.075,x,0),(z+.067,w*.34,.041,x,0)],14)
            a.loft(TRIM,[(z-.002,w*1.016,.094,x,0),(z+.007,w*1.01,.097,x,0)])
            for sgn in [-1,1]:
                a.ball(TRIM,(x+s*w*.855,sgn*.05,z+.018),(.005,.006,.006),n=7,m=4)
        a.ball(IRON,elbow,(.066,.062,.061))
        f.rod(PLATE,elbow,wrist,.068,.041)
        f.rod(TRIM,(s*.229,.14,.55),(s*.229,.164,.557),.055,.056)
        f.ball(HIDE,wrist,(.044,.045,.043))
        for j in range(3):
            f.ball(IRON,(s*.258,.221,.544+j*.02),(.019,.028,.011),n=8,m=5)
        if s<0:
            if role=="queen":
                staff(f,*wrist)
            else:
                blade(f,*wrist,.59)
            a.clip("attack",[(0,ZERO),(9,(75,0,-22)),(17,(31,0,15)),(26,(12,0,14)),(36,ZERO)])
            f.clip("attack",[(0,ZERO),(10,(14,0,0)),(17,(-103,0,-3)),(24,(-93,0,0)),(36,ZERO)])
        elif role=="queen":
            f.ball(TRIM,(s*.229,.201,.632),(.043,.043,.043))
            f.rod(PLATE,(s*.229,.201,.621),(s*.229,.201,.64),.071)
            star(f,s*.229,.267,.635,.042)
        else:
            shield(f,s*.229,.249,.562,role=="king")
        a.clip("walk",[(0,(s*18,0,0)),(12,(-s*18,0,0)),(24,(s*18,0,0))])
        a.clip("die",[(0,ZERO),(16,(48,s*49,-s*33)),(33,(39,-s*55,0))])
        f.clip("die",[(0,ZERO),(19,(-36,s*26,0)),(33,(-77,s*5,0))])


def infantry(root,role):
    hips=joint("Hips",(0,0,.078),root)
    hips.loft(CLOTH,[(.16,.185,.152),(.49,.169,.124),(.58,.13,.10)],40,10,.064)
    z=.166
    hips.loft(TRIM,[(z,.187,.154),(z+.013,.187,.154)],40,10,.063)
    for i in range(12):
        t=i*TAU/12
        hips.box(PLATE,(.155*sin(t),.127*cos(t),.485),(.069,.017,.145),.006,(13,0,-30*i))
    for s in (-1,1):
        x=s*.095
        thigh=joint("Cuisses",(x,0,.525),hips)
        shin=joint("Greaves",(x,.021,.303),thigh)
        thigh.rod(IRON,(x,0,.532),(x,.022,.296),.074,.052)
        thigh.rod(PLATE,(x,.022,.407),(x,.021,.336),.071,.057)
        shin.ball(PLATE,(x,.046,.302),(.058,.054,.054))
        shin.loft(PLATE,[(.137,.038,.043,x,0),(.233,.057,.067,x,0),
                   (.271,.052,.058,x,.014),(.303,.052,.052,x,.021)],12)
        for z in [.149,.244,.281]:
            shin.rod(HIDE,(x,0,z),(x,0,z+.014),.05 if z==.149 else .062)
        shin.rod(IRON,(x,0,.116),(x,0,.164),.047,.043)
        shin.loft(HIDE,[(.071,.052,.093,x,.034),(.095,.052,.098,x,.036),
                      (.126,.048,.065,x,.008),(.148,.04,.048,x,0)])
        shin.ball(IRON,(x,.086,.096),(.051,.061,.023))
        thigh.clip("walk",[(0,(s*31,0,0)),(6,(s*5,0,0)),(12,(-s*31,0,0)),
                           (18,(-s*5,0,0)),(24,(s*31,0,0))])
        shin.clip("walk",[(0,ZERO),(6,(-24+22*s,0,0)),(12,ZERO),(18,(-24-22*s,0,0)),(24,ZERO)])
        thigh.clip("die",[(0,ZERO),(12,(63,0,0)),(28,(12,-s*22,0))])
        shin.clip("die",[(0,ZERO),(11,(-84,0,0)),(30,(-17,0,0))])
    hips.clip("walk",[(0,ZERO,(0,0,-.037)),(6,(0,3,0)),(12,ZERO,(0,0,-.037)),
                       (18,(0,-3,0)),(24,ZERO,(0,0,-.037))])
    hips.clip("die",[(0,ZERO),(10,(-15,0,0),(0,-.068,-.092)),
                      (25,(3,86,8),(-.33,-.13,.053)),(33,(0,92,7),(-.36,-.13,.025))])
    upper(hips,role)


def build(role):
    if role=="pawn":
        from soldier import build as foot_soldier
        foot_soldier()
        return
    if role=="knight":
        from knight import build as cavalry
        cavalry()
        return
    if role=="bishop":
        from bishop import build as prelate
        prelate()
        return
    parts.clear()
    root=joint("Root")
    root.obj.scale=(1,1,1) if role=="rook" else (.86,.89,1)
    root.obj.location.z=-.079 if role=="rook" else -.071
    if role=="rook":
        tower(root)
    else:
        infantry(root,role)
    for p in parts:
        p.finish()


def tower(root):
    cart=joint("Axles",(0,0,.176),root)
    cart.box(WOOD,(0,0,.201),(.546,.666,.133),.018)
    cart.box(TRIM,(0,0,.257),(.572,.676,.049),.009)
    for s in (-1,1):
        for t in (-1,1):
            x,y=s*.283,t*.206
            wheel=joint("Wheel",(x,y,.187),cart)
            def disk(mat,r,d):
                wheel.rod(mat,(x-d,y,.187),(x+d,y,.187),r,n=24)
            disk(IRON,.118,.042)
            disk(WOOD,.099,.048)
            disk(TRIM,.042,.069)
            for j in range(4):
                wheel.box(TRIM,(x,y,.187),(.104,.016,.207),.004,(j*45,0,0))
            wheel.clip('walk',[(f,(-15*f,0,0)) for f in range(0,25,4)])
    wall=joint("Belfry",(0,0,.218),cart)
    for s in (-1,1):
        for t in (-1,1):
            wall.box(IRON,(s*.232,t*.237,.596),(.068,.072,.74),.006)
        for j in range(8):
            h=.308+j*.077
            wall.box(WOOD,(s*.212,0,h),(.062,.451,.071),.006)
            if j not in (2,3,4) or s<0:
                wall.box(WOOD,(0,s*.214,h),(.452,.062,.071),.006)
            else:
                for t in (-1,1):
                    wall.box(WOOD,(t*.181,s*.214,h),(.096,.062,.071),.006)
        for t in (-1,1):
            wall.box(WOOD,(s*.253,0,.575),(.032,.057,.716),.007,(t*39,0,0))
            for z in (.32,.579,.833):
                wall.ball(TRIM,(s*.275,t*.23,z),(.021,.022,.021),n=8,m=5)
        wall.box(PLATE,(0,s*.263,.789),(.544,.043,.107),.009)
    for z in (.372,.875):
        wall.box(IRON,(0,0,z),(.576,.566,.036),.008)
    wall.box(CLOTH,(0,-.264,.598),(.322,.02,.44),.009)
    wall.box(TRIM,(0,-.275,.404),(.316,.015,.027))
    star(wall,0,-.286,.613,.143)
    for s in [-1,1]:
        for i in range(7):
            wall.box(WOOD,(s*.299,0,.331+i*.074),(.023,.149,.021),.005)
        for t in [-1,1]:
            wall.box(HIDE,(s*.299,t*.078,.596),(.022,.022,.651),.004)
    deck=joint("Battlements",(0,0,.92),wall)
    deck.box(WOOD,(0,0,.919),(.65,.65,.098),.012)
    deck.box(IRON,(0,0,.964),(.673,.673,.04),.009)
    deck.box(WOOD,(0,0,.984),(.566,.566,.03))
    for i in (-1,0,1):
        for j in (-1,0,1):
            if not (i or j):
                continue
            deck.box(WOOD,(i*.259,j*.259,1.042),(.146,.146,.147),.009)
            deck.box(PLATE,(i*.259,j*.259,1.109),(.156,.156,.028),.008)
    deck.rod(TRIM,(0,0,.993),(0,0,1.388),.018,.013)
    deck.ball(TRIM,(0,0,1.392),(.029,.029,.036))
    flag=joint("Pennant",(0,0,1.269),deck)
    flag.loft(PLUME,[(1.175,.011,.008,.016,0),(1.263,.174,.017,.174,0),
                     (1.343,.049,.01,.05,0)],10)
    for clip,end in [("idle",90),("walk",24),("attack",36)]:
        flag.clip(clip,[(0,ZERO),(end*.25,(-6,-8,22)),(end*.61,(6,2,-24)),(end,ZERO)])
    ram=joint("Battering_ram",(0,.212,.544),wall)
    ram.rod(WOOD,(0,-.175,.544),(0,.39,.544),.092)
    ram.rod(IRON,(0,.316,.544),(0,.437,.544),.112,.094)
    ram.rod(TRIM,(0,.369,.544),(0,.392,.544),.116)
    ram.rod(TRIM,(0,.428,.544),(0,.49,.544),.078,.002,8)
    ram.clip("attack",[(0,ZERO),(12,ZERO,(0,-.118,0)),(17,ZERO,(0,.458,0)),
                       (21,ZERO,(0,.381,0)),(36,ZERO)])
    wall.clip("attack",[(0,ZERO),(12,(6,0,0)),(17,(-7,0,0)),(36,ZERO)])
    wall.clip("walk",[(0,ZERO),(6,(0,3,0)),(18,(0,-3,0)),(24,ZERO)])
    wall.clip("die",[(0,ZERO),(11,(-7,25,4)),(25,(0,81,12),(-.333,0,.064)),
                     (33,(0,77,8),(-.321,0,.042))])
    deck.clip("die",[(0,ZERO),(19,(12,21,27),(0,.08,.12)),(33,(28,53,47),(.19,.06,-.16))])


