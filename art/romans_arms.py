"""Roman blades, curved shields and the legion's eagle standard."""
from math import cos, sin, radians, pi, tau
from forge import V, GOLD, TRIM, SILVER, PLATE, IRON, VOID, CLOTH, HIDE, WOOD, HORSE
from soldier import stud, tube
from bishop_arms import _haft, _turn, _band


def _sword(p,cavalry):
    # Both swords follow the cut of the infantry rig. The flared shoulder,
    # waisted blade and long triangular point distinguish the gladius.
    tilt,roll=radians(19),radians(-27)
    up=V((0,sin(tilt),cos(tilt)))
    across=V((cos(roll),sin(roll)*cos(tilt),-sin(roll)*sin(tilt)))
    normal=up.cross(across)
    center=V((.162,.181,.584))
    def at(h,x=0,y=0):
        return center+h*up+x*across+y*normal
    def oval(mat,levels):
        rows=[[at(h,w*cos(i*tau/20),d*sin(i*tau/20)) for i in range(20)] for h,w,d in levels]
        p.rings(rows,mat)
    widths=[(.056,.019),(.214,.017),(.431,.015),(.48,.011),(.509,.004)]
    if not cavalry:
        widths=[(.056,.026),(.097,.025),(.226,.021),(.307,.022),
                (.379,.024),(.401,.023),(.455,.014)]
    rows=[]
    for h,w in widths+[(.52,.00021)]:
        rows.append([at(h,x*w,y*min(.0046,w*.22)) for x,y in
                    [(1,0),(.77,.61),(.18,.89),(0,1),(-.18,.89),(-.77,.61),
                     (-1,0),(-.77,-.61),(-.18,-.89),(0,-1),(.18,-.89),(.77,-.61)]])
    p.rings(rows,SILVER,False)
    for s in (-1,1):
        tube(p,TRIM,[at(h,0,s*.0045) for h in (.065,.158,.234)],.0011,5)
        for h in (.091,.111,.131):
            tube(p,GOLD,[at(h+z,x,s*.0045) for x,z in
                        [(0,.01),(.006,0),(0,-.01),(-.006,0)]],.0011,5,True)
    # Finger grooves, a domed walnut guard, turned pommel and gilt ferrules.
    p.rod(HIDE,at(-.055),at(.047),.011)
    for i in range(5):
        h=-.048+i*.016
        p.rod(TRIM,at(h),at(h+.004),.012,.011,12)
    oval(WOOD,[(.031,.015,.012),(.037,.031,.019),(.045,.043,.023),(.059,.045,.024)])
    oval(TRIM,[(.057,.045,.024),(.061,.045,.024),(.065,.039,.02)])
    oval(GOLD,[(.057,.046,.025),(.059,.046,.025)])
    oval(HORSE,[(-.104,.009,.008),(-.096,.023,.019),(-.082,.032,.025),
                (-.066,.03,.024),(-.055,.021,.016),(-.049,.013,.012)])
    oval(TRIM,[(-.084,.032,.025),(-.079,.034,.026),(-.074,.033,.026)])
    for h in (-.103,-.052,.031):
        p.rod(GOLD,at(h-.003),at(h+.003),.014,.015)
    for s in (-1,1):
        stud(p,at(-.08,0,s*.026),.006,GOLD)
        for i in (-1,0,1):
            stud(p,at(.049,.024*i,s*(.023-.004*abs(i))),.004,GOLD)


def pawn_weapon(p):
    _sword(p,False)


def rider_weapon(p):
    _sword(p,True)


def shield(p):
    """Legionary scutum with a rolled rim and a riveted square boss plate."""
    profile=[(-.251,.122),(-.249,.134),(-.241,.144),(-.231,.15),
             (-.217,.152),(.217,.152),(.231,.15),(.241,.144),(.249,.134),(.251,.122)]
    _shield(p,profile,False)


def rider_shield(p):
    profile=[(.211*sin(i*pi/32),.154*cos(i*pi/32)) for i in range(-15,16)]
    _shield(p,profile,True)


def _shield(p,profile,oval):
    hand=V((-.162,.181,.584))
    angle=radians(18)
    right=V((cos(angle),sin(angle),0))
    front=V((-sin(angle),cos(angle),0))
    up=V((0,0,1))
    curve=1.19 if oval else 2.12
    def at(x,z,d=0):
        return hand+right*x+up*z+front*(.071-curve*x*x+d)
    def cloth(v):
        offset=v-hand
        return .5+offset.dot(right)*2.82,.5+offset.z*1.84
    def planks(v):
        u,v=cloth(v)
        return v,u
    # The cloth wraps a stack of curved, vertically grained planks.
    count=20
    for depth,mat,uv in [(0,CLOTH,cloth),(-.012,WOOD,planks)]:
        for i,(z,w) in enumerate(profile):
            for k in range(count+1):
                p.verts.append(at(w*(2*k/count-1),z,depth))
                if i and k:
                    b=len(p.verts)-1
                    face=[b-count-2,b-1,b,b-count-1]
                    p.face(face if depth==0 else face[::-1],mat,True,uv)
    ring=[(w,z) for z,w in profile]
    ring.extend((profile[-1][1]*(1-2*i/count),profile[-1][0]) for i in range(1,count))
    ring.extend((-w,z) for z,w in profile[::-1])
    ring.extend((profile[0][1]*(2*i/count-1),profile[0][0]) for i in range(1,count))
    for depth,scale,mat in [(-.0126,.957,IRON),(-.013,1.01,TRIM),(.003,1.01,GOLD),
                            (.003,.949,IRON),(.004,.926,GOLD)]:
        path=[at(x*scale,z*scale,depth) for x,z in ring]
        if scale==.957:
            last=path
        else:
            p.rings([path,last],mat,False,False,cloth)
            last=path
    if oval:
        pins=[(.149*cos(i*tau/26),.206*sin(i*tau/26)) for i in range(26)]
    else:
        pins=[(s*.148,k*.043) for s in (-1,1) for k in range(-5,6)]
        pins.extend((k*.04,s*.244) for s in (-1,1) for k in range(-3,4))
    for x,z in pins:
        stud(p,at(x,z,.003),.0032,IRON)
    for i in range(-2,3):
        tube(p,HIDE,[at(i*.05,z,-.012) for z in (-.15,.15)],.001)
    p.rod(WOOD,hand-.069*up,hand+.069*up,.01)
    for s in (-1,1):
        p.rod(IRON,hand+s*.06*up,at(0,s*.081,-.011),.009,.013)
        p.rod(TRIM,at(0,s*.081,-.019),at(0,s*.081,-.012),.017)
    # Raised gilt feathers around a pair of thunderbolts. A shadow strip
    # under each ribbon keeps the gold legible on ivory as well as navy.
    def ribbon(points,s,k):
        path=[V((s*x,k*z)) for x,z,w in points]
        for mat,offset,extra in [(IRON,.0017,.002),(GOLD,.003,0)]:
            rows=[]
            for i,v in enumerate(path):
                t=(path[min(len(path)-1,i+1)]-path[max(0,i-1)]).normalized()
                shade=V((-t.y,t.x))*(points[i][2]+extra)
                rows.append([at(*(v+a*shade),offset+b) for a,b in
                             [(-1,-.001),(-1,0),(0,.0015),(1,0),(1,-.001)]])
            p.rings(rows,mat,False)
    for s in (-1,1):
        for k in (-1,1):
            for i in range(5):
                extra=i*.009
                height=.145-i*.017 if oval else .194-i*.024
                start=.034+.015*i
                end=(.072 if oval else .116)+extra*.38
                ribbon([(.042,.037,.005),(start,.058,.01),
                        ((start+end)*.54,height*.75,.008),(end,height,.0008)],s,k)
            if not oval:
                ribbon([(.015,.048,.007),(.048,.127,.009),
                        (.023,.122,.008),(.063,.209,.0007)],s,k)
        top=.184 if oval else .218
        ribbon([(0,.059,.006),(0,top-.033,.006),(0,top-.027,.015),(0,top,.0008)],1,s)
        ribbon([(.056,0,.008),(.087,.009,.009),(.086,-.01,.009),(.13,0,.0008)],s,1)
    if not oval:
        for width,d,mat in [(.059,.005,IRON),(.054,.007,TRIM),(.05,.009,PLATE)]:
            rows=[[at(width*i/8,z*width,d+h) for z,h in
                   [(-1,-.003),(-1,0),(1,0),(1,-.003)]] for i in range(-8,9)]
            p.rings(rows,mat,False)
        for s in (-1,1):
            for k in (-1,1):
                stud(p,at(.044*s,.044*k,.01),.004,GOLD)
    for mat,r,h in [(TRIM,.05,.012),(GOLD,.046,.016),(IRON,.042,.018)]:
        p.rod(mat,at(0,0,-.004),at(0,0,h),r,n=32)
    p.ball(SILVER,at(0,0,.015),(.039,.041,.039),n=24,m=12)
    stud(p,at(0,0,.055),.006,GOLD)


def _vexillum(p):
    # A short pleated standard on gilt toggles. Each face has its own
    # lettering so the inscription reads from either side of the board.
    def at(x,z,d=0):
        billow=.008*cos(x*84+2*z)+.012*(.527-z)
        return p.pivot+V((x,.025+billow+d,z-.012*(1-(x/.11)**2)))
    def uv(v):
        a=v-p.pivot
        return .5+3.85*a.x,.5+3.9*(a.z-.443)
    def strip(a,b,mat):
        rows=[]
        for i in range(41):
            x=.11*(i/20-1)
            rows.append([at(x,z,d) for d,z in [(-.003,a),(.003,a),(.003,b),(-.003,b)]])
        p.rings(rows,mat,True,True,uv)
    strip(.359,.367,TRIM)
    strip(.367,.37,GOLD)
    strip(.37,.511,CLOTH)
    strip(.511,.518,GOLD)
    strip(.518,.53,HIDE)
    for s in (-1,1):
        tube(p,GOLD,[at(s*.104,.36),at(s*.104,.518)],.006)
        for z in (.382,.499):
            tube(p,TRIM,[at(i*.005,z,s*.003) for i in range(-20,21)],.002)
    a=p.pivot+V((0,.018,.541))
    p.rod(TRIM,a-V((.129,0,0)),a+V((.129,0,0)),.007)
    for s in (-1,1):
        p.ball(GOLD,a+V((s*.133,0,0)),(.011,.011,.011))
    for i in range(-3,4):
        p.rod(HIDE,at(i*.033,.52),a+V((i*.033,0,0)),.005)
    for i in range(-12,13):
        x=i*.0087
        d=.027+.009*cos(i*pi/3)
        p.rod(TRIM,at(x,.36),at(x,.36-d),.0024,.0036,6)
        stud(p,at(x,.36-d),.0032,GOLD)
    letters=[
        [(1,2.78),(.82,3),(-.74,3),(-1,2.6),(-1,1.94),(-.73,1.5),
         (.73,1.5),(1,1.16),(1,.38),(.7,0),(-.76,0),(-1,.25)],
        [(-1,0),(-1,3),(.57,3),(1,2.59),(1,1.93),(.56,1.53),(-1,1.53)],
        [(0,.49),(1,-.28),(.21,0),(.67,.12),(1,.62),(1,2.4),
         (.59,3),(-.59,3),(-1,2.4),(-1,.62),(-.59,0),(.21,0)],
        [(-1,0),(-1,3),(.57,3),(1,2.59),(1,1.93),(.56,1.53),
         (-1,1.53),(-.4,1.53),(1,0)]]
    for s in (-1,1):
        for i,letter in enumerate(letters):
            for mat,d,r in [(IRON,.004,.0046),(GOLD,.0067,.0028)]:
                tube(p,mat,[at(-s*((i-1.5)*.046+x*.014),.419+z*.016,d*s)
                            for x,z in letter],r,6)
        for i in range(-2,3):
            stud(p,at(i*.036,.395,s*.004),.0042,GOLD)


def _eagle(p):
    # The breast sits at the same contact point as the other staff heads.
    center=p.pivot+V((0,0,.705))
    def at(x,y,z):
        return center+V((x,y,z))
    for k in range(-3,4):
        p.rod(TRIM,at(0,-.011,-.018),at(k*.012,-.044,-.088+.004*abs(k)),.007,.011,7)
    p.ball(TRIM,center,(.043,.032,.062),n=20,m=14)
    for s in (-1,1):
        p.rod(TRIM,at(.016*s,0,-.038),at(.018*s,0,-.078),.009)
        for k in range(-1,2):
            x=.022*s+k*.007
            tube(p,GOLD,[at(x,0,-.065),at(x,.015,-.071),at(x,.016,-.083)],.003)
        for i in range(5):
            z=-.037+.014*i
            tube(p,GOLD,[at(x,s*(.029-.006*(x/.025)**2-.002*(i-2)**2),
                            z+.007*abs(x)/.025) for x in (-.026,0,.026)],.004)
        # Overlapping ranks of primaries and short coverts with distinct
        # polished ribs. The outer feathers extend well beyond the banner.
        for layer in range(2):
            for i in range(9):
                rows=[]
                for k in range(11):
                    t=k/10
                    reach=(.98-.4*layer)*(.18-.011*i)
                    x=.019+t*reach
                    z=.031-i*.006+(.074-i*.014)*t+.029*sin(pi*t)
                    y=-.014*t+.012*layer
                    w=(.015-.003*layer)*(1-.94*t**2)
                    rows.append([at(s*(x-u*w*.31),y+v*w*.69,z+u*w)
                                 for u,v in [(1,0),(.56,1),(-.56,1),(-1,0),
                                             (-.56,-1),(.56,-1)][::-s]])
                p.rings(rows,GOLD if layer else TRIM,False)
                for edge in (1,5):
                    tube(p,GOLD,[row[edge] for row in rows],.00165,5)
    p.ball(GOLD,at(-.009,.002,.053),(.028,.027,.033),n=20,m=12)
    # Crooked beak and a garnet-dark eye edged in gold.
    for s in (-1,1):
        stud(p,at(-.021,.023*s,.061),.007,TRIM)
        stud(p,at(-.021,.026*s,.061),.005,VOID)
    rows=[]
    for x,z,r in [(-.026,.057,.014),(-.047,.058,.011),(-.055,.054,.007),
                  (-.06,.047,.005),(-.059,.04,.001)]:
        rows.append([at(x,r*sin(t),z+r*cos(t)) for t in (i*tau/10 for i in range(10))])
    p.rings(rows,TRIM)


def staff(p):
    _haft(p)
    _turn(p,IRON,(.494,.017),(.556,.016),(.613,.014),(.622,.031),(.629,.029))
    for z in (.25,.31,.538,.588,.621):
        _band(p,z,.024 if z!=.621 else .033,.009)
    for z in (.267,.579):
        c=p.pivot+V((0,0,z))
        for s in (-1,1):
            face=V((0,s,0))
            p.rod(TRIM,c,c+face*.023,.031,.033,n=20)
            p.rod(GOLD,c+face*.023,c+face*.028,.033,.031,n=20)
            p.rod(IRON,c+face*.028,c+face*.03,.026,n=20)
            p.ball(GOLD,c+face*.029,(.019,.009,.019))
    _vexillum(p)
    _eagle(p)
