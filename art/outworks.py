"""The broken stockades, abandoned equipment and field signs on either flank."""
from math import sin, cos, sqrt, pi
from random import Random
from forge import Part, V, TAU, HIDE, WOOD, HORSE, IRON, SILVER, FELT, TRIM, GOLD, CLOTH, PLUME

Z=V((0,0,1))
X=V((1,0,0))
Y=V((0,1,0))


def axes(d):
    u=d.orthogonal().normalized()
    return u,d.cross(u).normalized()


def timber(p,a,b,r,seed=0):
    # Cut along the grain, with a small taper and the occasional flat spot.
    d=(b-a).normalized()
    u,v=axes(d)
    scale=.84/(b-a).length
    rays=[(cos(t)*u+sin(t)*v)*(1+.07*sin(5*t+seed)) for t in
          (TAU*j/9+seed for j in range(9))]
    p.rings([[a+q*r for q in rays],[b+q*(r*.92) for q in rays]],WOOD,False,True,
            lambda pt:(.07+(pt-a).dot(d)*scale,.48+(pt-a).dot(u+v)*2.95+.124*sin(seed)))


def band(p,a,b,r,style=IRON,n=10):
    p.rod(style,a,b,r,n=n,smooth=False)


def standard(p,x,y,foot,side,team):
    """The cords and crossbar stay fixed while the silk below them moves."""
    root=V((x,y,0))
    h=X*side
    timber(p,root+Z*(foot-.13),root+Z*1.465,.026)
    for z,top,r,mat in [(foot-.025,foot+.085,.035,IRON),(foot+.08,foot+.097,.036,TRIM),
                        (.64,.74,.028,HIDE),(.63,.648,.029,TRIM),(.74,.754,.029,TRIM),
                        (1.24,1.405,.027,IRON),(1.38,1.412,.031,TRIM),
                        (1.402,1.46,.023,GOLD)]:
        band(p,root+Z*z,root+Z*top,r,mat)
    # A gilded socket and diamond-section spear finial.
    tip=root+Z*1.46
    p.ball(TRIM,tip,(.033,.033,.029),n=10,m=5)
    p.rings([[tip+Z*z+r*d for d in (X,.45*Y,-X,-.45*Y)]
             for z,r in [(.012,.009),(.064,.047),(.178,.001)]],GOLD,False)
    cross=root+Z*1.32
    timber(p,cross-h*.064,cross+h*.753,.018)
    for t in (-.059,.748):
        band(p,cross+h*(t-.019),cross+h*(t+.019),.021,TRIM)
        p.ball(GOLD,cross+h*t,(.025,.024,.024),n=8,m=4)
    for k in range(6):
        c=cross+h*(.083+.119*k)
        band(p,c-h*.014,c+h*.014,.021,HIDE)
        p.box(HIDE,c-.017*Z,(.027,.013,.037))
        band(p,c-.028*Z-Y*.011,c-.028*Z+Y*.011,.005,TRIM,6)

    # Share edges across all the dyed panels, including the winged device.
    # This keeps the embroidery flush with the creases as the flag flutters.
    cloth=Part("Standard_N" if team>0 else "Standard_S")
    phase=side*1.29+.45*team
    lengths=[0,.052,.1,.128,.163,.226,.272,.305,.336,.384,.44,.5,
             .57,.625,.68,.74,.794,.825,.858,.88,.923,.964,1]
    columns=[-x for x in reversed(lengths[1:])]+lengths

    def seams(t):
        u=abs(t)
        crown=.174 if u>=.272 else .105+.046*max(0,1-abs(u-.13)*7.6)
        crest=.315-.155*u
        chest=crest-.111*max(0,1-(u/.133)**6)
        wing=crest+.142*(1-u/.825)
        flight=.46-.316*u
        hem=.73+.157*min(1.,u*1.28)-.054*abs(sin(pi*u*5.8))**12+.014*sin(t*37+phase)
        # Heights measured down from the crossbar.
        return [0,.026,.04,.059,.065,crown,.184,
                max(.19,chest),max(.20,wing),
                max(.22,flight+.014),max(.228,flight+.074),
                max(.24,flight+.097),max(.252,flight+.152),
                max(.274,flight+.17),max(.287,flight+.213)+.043*max(0.,1-u*4.5),
                .715,.727,.735,max(.75,hem),max(.759,hem+.009)]

    def dye(u,j):
        if .923<u<.964 or .858<u<.88:
            return FELT
        if u>.964 or j in (0,18):
            return PLUME
        if j in (1,3,15):
            return GOLD
        if j==5 and u<.272:
            return GOLD
        if j==7 and u<.825:
            return FELT
        if j in (9,11,13) and u<(.794 if j==9 else .68 if j==11 else .44):
            return FELT
        if j in (8,10,12) and u<.128:
            return FELT
        return CLOTH

    for i,t in enumerate(columns):
        for j,d in enumerate(seams(t)):
            breeze=sin(7*t+2*d+phase)+.44*sin(t*15-3*d)
            q=root+h*(.381+.316*t+.04*d)+Z*(1.292-d+.009*d*sin(8*t))
            q.y+=d*(.084*breeze+.083*team)
            cloth.verts.append(q)
            if i and j:
                a=len(cloth.verts)-1
                indices=[a-21,a-1,a,a-20]
                mat=dye(.5*abs(t+columns[i-1]),j-1)
                cloth.face(indices[::side],mat,True,
                           lambda pt:(.04+side*(pt.x-x)*1.265,.08+pt.z-.44))
    cloth.finish()


def stake(p,base,top,r,rng,broken):
    # Rough posts retain the bark except for the pale adze cuts at the crown.
    d=(top-base).normalized()
    u,v=axes(d)
    angles=[TAU*(i+rng.uniform(-.13,.13))/9 for i in range(9)]
    rays=[r*(u*cos(t)+v*sin(t))*rng.uniform(.89,1.07) for t in angles]
    def grain(pt):
        return .08+.86*(pt-base).dot(d)/(top-base).length,.5+2.3*(pt-base).dot(u+v)
    lower=[base+q for q in rays]
    mid=[base.lerp(top,.62)+q*.96 for q in rays]
    cuts=[top+q*.88-d*rng.uniform(.002,.047) for q in rays]
    p.rings([lower,mid,cuts],WOOD,False,False,grain)
    if broken:
        # Irregular spikes and open splits across the snapped end.
        points=[top+q*.75+d*(rng.uniform(.048,.123) if i%2 else .01)
                for i,q in enumerate(rays)]
    else:
        peak=top+d*rng.uniform(.112,.178)+u*rng.uniform(-.025,.025)
        points=[peak+q*.053 for q in rays]
    p.rings([cuts,points],HORSE,False)
    for i in (1,4,6):
        pt=cuts[i]
        # Shallow axe marks running down into the darker wood.
        start=len(p.verts)
        p.verts.extend([pt,pt.lerp(cuts[i+1],.39),pt.lerp(mid[i],.596)+rays[i]*.065])
        p.face([start,start+2,start+1],HIDE)


def palisade(p,ground,rng,s,t,count,broken):
    # Each post actually intersects its rail, even over an uneven bank.
    a=ground(s*4.92,t*3.92)+Z*.263
    b=ground(s*4.79,t*(3.92-(count-1)*.239))+Z*.217
    rail=(b-a).normalized()
    timber(p,a-.158*rail,b+.126*rail,.048,count)
    for i in range(count):
        at=a.lerp(b,i/(count-1))
        peg=at-X*s*.082
        foot=ground(peg.x+s*.032,peg.y+rng.uniform(-.057,.057))-Z*.105
        # The points splay in the direction of the approach.
        direction=(peg-foot).normalized()
        snapped=i in broken
        height=rng.uniform(.036,.126) if snapped else rng.uniform(.22,.429)
        top=peg+height*direction
        stake(p,foot,top,rng.uniform(.062,.082),rng,snapped)
        band(p,peg-X*s*.094,peg+X*s*.078,.009,IRON,7)
        if i in (0,count-1,count//2):
            # Rope lashings cross over the bolt head and pass behind the rail.
            for sign in (-1,1):
                for offset in (-.010,.009):
                    c=at-.054*s*X+Z*offset
                    tilt=(Y+Z*.72*sign).normalized()
                    pts=[c+.113*X*cos(q*TAU/10)+.115*tilt*sin(q*TAU/10) for q in range(10)]
                    for j,pt in enumerate(pts):
                        band(p,pt,pts[(j+1)%10],.008,HORSE,5)
    support=ground(a.x+s*.36,a.y-t*.47)
    timber(p,support-Z*.078,a.lerp(b,.19)+Z*.037,.044)


def spear(p,base,tip):
    d=(tip-base).normalized()
    u,v=axes(d)
    timber(p,base,tip-.091*d,.014)
    band(p,base,base+d*.068,.016)
    p.rod(IRON,tip-.168*d,tip-.103*d,.016,.009,8)
    band(p,tip-.161*d,tip-.148*d,.017,TRIM,8)
    p.rings([[tip+d*h+x*w*u+y*r*v for x,y in ((1,0),(0,1),(-1,0),(0,-1))]
             for h,w,r in [(-.125,.008,.01),(-.099,.028,.012),
                           (-.057,.019,.007),(0,.0006,.0005)]],SILVER,False)


def arrow(p,a,b):
    d=(b-a).normalized()
    u,v=axes(d)
    band(p,a,b,.0036,WOOD,5)
    for r in (u,.866*v-u*.5,-.866*v-u*.5):
        start=len(p.verts)
        p.verts.extend([b+d*h+r*k for h,k in [(-.098,0),(-.068,.013),(-.021,.014),(-.026,0)]])
        p.face([start+i for i in range(4)],FELT)
    for h in (.103,.021):
        band(p,b-d*h,b-d*(h-.009),.0048,HIDE,5)


def footing(ground,x,y):
    # Local tangent frame for cast-off gear. Project the high side into the bank.
    a=ground(x,y)
    u=(ground(x+.21,y)-ground(x-.21,y)).normalized()
    n=u.cross(ground(x,y+.21)-ground(x,y-.21)).normalized()
    return a,u,n.cross(u),n


def buckler(p,ground,x,y,spin):
    pt,u,v,n=footing(ground,x,y)
    c=pt+n*.044
    def ray(t):
        return u*cos(t+spin)+v*sin(t+spin)
    # Six joined oak planks and a continuous rolled edge with clenched nails.
    band(p,c-n*.019,c,.224,HIDE,24)
    for i in range(8):
        rows=[]
        for j in range(4):
            h=-.213+.426*(i+(.02+.96*j/3))/8
            w=sqrt(.214**2-h*h)
            rows.append([c+h*ray(0)+b*ray(pi/2)+d*n for b,d in
                         [(-w,-.004),(w,-.004),(w,.011),(-w,.011)]])
        p.rings(rows,WOOD if i!=3 else HIDE,False,True,
                lambda q:(.5+2*(q-c).dot(ray(pi/2)),.5+2*(q-c).dot(ray(0))))
    rim=[[c+a*ray(TAU*i/24)+b*n for a,b in [(.209,-.015),(.209,.014),(.227,.014),(.227,-.015)]]
         for i in range(25)]
    p.rings(rim,IRON,False,False)
    for i in range(12):
        pos=c+.218*ray(TAU*i/12)+.014*n
        band(p,pos,pos+n*.003,.0055,SILVER,6)
    for t in [0,pi/2,pi,pi*1.5]:
        band(p,c+.008*n,c+.212*ray(t)+.008*n,.013,IRON,7)
    band(p,c+n*.012,c+n*.019,.087,IRON,20)
    for i in range(6):
        pos=c+.075*ray(TAU*i/6)
        band(p,pos+n*.018,pos+n*.023,.006,TRIM,6)
    p.rings([[c+h*n+r*ray(TAU*i/16) for i in range(16)]
             for h,r in [(.019,.063),(.044,.059),(.064,.045),(.079,.017)]],SILVER)
    start=c+.14*ray(.84)
    arrow(p,start,start+.335*n+.116*u+.139*v)


def wheel(p,ground,x,y,spin):
    # A splintered section of the tyre is missing, leaving two snapped spokes.
    c,u,v,n=footing(ground,x,y)
    c+=n*.059
    def ray(i):
        a=spin+TAU*i/12
        return cos(a)*u+sin(a)*v
    for i in range(12):
        timber(p,c+.047*ray(i+.5),c+(.308 if i<10 else .149+.065*(i-10))*ray(i+.5),.021,i)
        if i>=10:
            continue
        felloes=[]
        tyre=[]
        for k in range(4):
            radial=ray(i+.008+.984*k/3)
            felloes.append([c+h*n+r*radial for r,h in
                            [(.282,-.031),(.282,.031),(.337,.031),(.337,-.031)]])
            tyre.append([c+h*n+r*radial for r,h in
                         [(.335,-.033),(.335,.033),(.347,.033),(.347,-.033)]])
        p.rings(felloes,WOOD,False,True,lambda pt:(.5+3*(pt-c).dot(ray(i+3.5)),.5+7*(pt-c).dot(n)))
        p.rings(tyre,IRON,False)
        q=c+.309*ray(i+.5)+.031*n
        band(p,q,q+n*.005,.009,IRON,6)
    band(p,c-.076*n,c+.097*n,.062,WOOD,12)
    band(p,c+.057*n,c+.082*n,.065,IRON)
    band(p,c+.096*n,c+.109*n,.038,IRON)
    band(p,c+.104*n,c+.135*n,.025,SILVER,8)


def barrel(p,ground,x,y):
    c=ground(x,y)-Z*.05
    def ray(t):
        return X*cos(t)+Y*sin(t)
    # Bowed staves with a shadow line at each joint and iron hoops.
    shape=[(0,.14),(.071,.154),(.202,.165),(.327,.154),(.4,.14)]
    p.rings([[c+Z*h+ray(i*TAU/16)*(r-.004) for i in range(16)] for h,r in shape],HIDE,False)
    for i in range(16):
        a=i*TAU/16
        lo,hi=ray(a+.004),ray(a+TAU/16-.004)
        def grain(pt):
            return .11+1.94*(pt-c).z, .5+.11*sin(i)+3.8*(pt-c).dot(ray(a+pi/2))
        p.rings([[c+Z*h+v*(r-t) for v,t in [(lo,0),(hi,0),(hi,.01),(lo,.01)]]
                 for h,r in shape],WOOD,False,True,grain)
    for h,r in [(.024,.151),(.119,.164),(.274,.164),(.369,.151)]:
        band(p,c+h*Z,c+(h+.021)*Z,r)
    band(p,c+.4*Z,c+.401*Z,.132,WOOD,16)
    for i in range(-2,3):
        a=.045*i
        b=sqrt(.129**2-a*a)
        band(p,c+a*Y-b*X+.401*Z,c+a*Y+b*X+.401*Z,.0026,HIDE,4)
    band(p,c+.071*X+.4*Z,c+.071*X+.409*Z,.019,HORSE,8)


def chest(p,ground,x,y,angle):
    c=ground(x,y)+Z*.102
    u=V((cos(angle),sin(angle),0))
    v=Z.cross(u)
    def board(a,b,d,l,w,h,mat=WOOD):
        def grain(pt):
            return .5+(pt-c).dot(u)*1.7,.5+((pt-c).dot(v)+(pt-c).z)*1.34
        p.box(mat,c+a*u+b*v+d*Z,(l,w,h),0,(0,0,angle*180/pi),grain)
    board(0,0,0,.449,.32,.282,HIDE)
    for i in range(4):
        for s in (-1,1):
            board(0,s*.161,(i-1.5)*.068,.463,.018,.066)
            board(s*.231,0,(i-1.5)*.068,.017,.32,.066)
        board(0,(i-1.5)*.081,.145,.466,.079,.021)
    for s in (-1,1):
        board(s*.157,0,.158,.032,.354,.012,IRON)
        for side in (-1,1):
            board(s*.157,.172*side,0,.033,.012,.315,IRON)
            for h in (-.063,.096):
                pt=c+.157*u*s+side*.175*v+h*Z
                band(p,pt,pt+side*.009*v,.009,TRIM,6)
    board(0,-.174,.075,.057,.009,.069,IRON)


def build(elevation):
    def ground(x,y):
        return V((x,y,elevation(x,y)))
    p=Part("Outworks")
    rng=Random(2102)
    for s,t,n,gaps in [(-1,1,7,(3,)),(1,1,6,(1,2)),(-1,-1,6,(4,)),(1,-1,8,(2,6))]:
        standard(p,s*4.665,t*4.136,elevation(s*4.665,t*4.136),s,t)
        palisade(p,ground,rng,s,t,n,gaps)
        # Arrow strikes gather in small, uneven volleys.
        for _ in range(rng.randrange(3,7)):
            x=s*rng.uniform(4.54,5.25)
            y=t*rng.uniform(1.96,2.36)
            c=ground(x,y)
            arrow(p,c-.039*Z,c+V((s*rng.uniform(.04,.177),t*rng.uniform(.082,.194),
                                  rng.uniform(.189,.332))))
    for x,y in [(-5.39,2.11),(-5.76,2.36),(5.51,-2.53),(5.79,3.58)]:
        barrel(p,ground,x,y)
    for x,y,a in [(-5.92,1.77,.4),(5.54,-1.99,-.53),(5.61,4.1,-.28)]:
        chest(p,ground,x,y,a)
    wheel(p,ground,5.24,1.18,.23)
    wheel(p,ground,-5.69,-2.28,2.08)
    for x,y,a in [(-4.94,1.11,.81),(5.05,-.61,-.77),(-5.14,-1.53,2.54)]:
        buckler(p,ground,x,y,a)
    for x,y,dx,dy in [(-5.22,.77,.43,-.73),(4.83,-1.43,.29,.12),(-5.41,-1.12,.24,.17),
                      (4.89,1.47,.53,-.74),(-5.24,3.43,-.53,.72),(5.35,-3.94,.38,.48)]:
        c=ground(x,y)
        spear(p,c-.05*Z,c+V((dx,dy,.62)))
    for x,y,dx,dy in [(4.66,.18,.97,.53),(-4.8,-.322,-.91,-.41),(-5.35,2.67,-.68,.76),
                      (5.52,2.57,.41,-.96),(-5.36,-3.49,-.46,.92),(4.95,-1.51,.46,-.11)]:
        a=ground(x,y)
        b=ground(x+dx,y+dy)
        stake(p,a,b,.046,rng,True)
        timber(p,a+.09*Y,b.lerp(a,.43)+.147*Y,.029)
    p.finish()
