"""The fifth legion. Segmented armour, leather aprons and a laurel-stitched sagum."""
from math import cos, sin, pi, degrees
from forge import V, TAU, HIDE, GOLD, TRIM, CLOTH, PLUME, IRON, SILVER, PLATE
from soldier import tube, shell, edge, stud, gauntlet, MAIL, buckle
from romans_infantry import arm as pawn_arm, leg, dress, bind as bind_pawn
from romans_head import head
from romans_arms import pawn_weapon, rider_weapon, shield, rider_shield, staff

weapon_pose=None
staff_drop_roll=90


def phalera(p,center,r,normal=(0,1,0)):
    """An embossed sun disc on a silver base."""
    n=V(normal).normalized()
    x=n.cross(V((0,0,1))).normalized()
    z=x.cross(n)
    c=V(center)
    for mat,a,b,w in [(HIDE,-.32,-.1,1.1),(TRIM,-.11,0,1),(SILVER,0,.07,.84),
                      (IRON,.07,.11,.75),(GOLD,.11,.27,.37)]:
        p.rod(mat,c+n*r*a,c+n*r*b,r*w,n=20)
    for i in range(10):
        a=TAU*i/10
        d=r*(x*cos(a)+z*sin(a))
        p.rod(GOLD,c+.28*d+n*(r*.17),c+.75*d+n*(r*.13),.104*r,.023*r,n=6)
    stud(p,c+n*r*.26,r*.22,TRIM)


def cuirass(p,robe=False):
    shell(p,MAIL,[(.55,.102,.079),(.71,.114,.087),(.77,.116,.083),
                   (.795,.1,.07),(.826,.046,.042)])
    # Broad overlapping hoops, with turned lips and tiny brass tie plates.
    for i in range(6):
        z=.579+.024*i
        a=.118+.003*i
        b=.097+.0023*i
        rows=shell(p,PLATE,[(z,a,b),(z+.004,a+.002,b+.002),
                   (z+.027,a,b),(z+.032,a-.005,b-.005)],n=48,cap=False)
        edge(p,rows[0],.0022,IRON)
        edge(p,rows[1],.0013,SILVER)
        for s in (-1,1):
            p.box(TRIM,(s*.016,b+.002,z+.014),(.023,.005,.011),.0025)
            stud(p,(s*.022,b+.005,z+.014),.003,GOLD)
            for k in [6,17]:
                stud(p,rows[1][s*k].lerp(rows[2][s*k],.49),.0036,TRIM)
        p.box(HIDE,(0,b+.004,z+.014),(.019,.005,.006),.0015)
    def lift(a,v,k):
        v.z+=.017*sin(a)**2-.009*cos(a)
        return v
    panel=shell(p,PLATE,[(.721,.135,.115),(.731,.133,.114),(.762,.128,.107),
        (.789,.113,.091),(.809,.085,.065)],lift,48)
    for i in [0,2,4]:
        edge(p,panel[i],.0026,TRIM)
    for s in (-1,1):
        path=[(s*.073,-.077,.734),(s*.072,-.067,.797),(s*.074,0,.815),
              (s*.072,.073,.785),(s*.071,.093,.737),(s*.07,.097,.706)]
        tube(p,HIDE,path,.012,8)
        phalera(p,(s*.07,.101,.749),.022,(s*.43,1,.12))
        p.box(GOLD,(s*.07,.106,.713),(.026,.008,.013),.003,(0,0,-s*21))
    if robe:
        for z in (.705,.652):
            for i in [-1,0,1]:
                phalera(p,(.05*i,.121-.009*i*i,z),.022,(i*.32,1,0))
    # Folded wool neck cloth and the two tails of the knot.
    scarf=shell(p,CLOTH,[(.784,.083,.078),(.801,.096,.085),(.817,.079,.064),
                     (.831,.059,.057),(.839,.05,.05)],lift,36)
    edge(p,scarf[2],.0036,PLUME)
    p.ball(CLOTH,(0,.092,.784),(.021,.018,.014))
    for s in (-1,1):
        p.box(CLOTH,(s*.014,.106,.759),(.02,.014,.055),.005,(17,-s*19,0))


def belt(p,robe=False):
    strap=shell(p,HIDE,[(.542,.133,.117),(.55,.135,.118),
                (.586,.129,.112),(.592,.127,.11)],n=40)
    for k in (0,3):
        edge(p,strap[k],.0026,TRIM)
    for i in range(20):
        a=i*TAU/20
        if i==0:
            continue
        c=V((.135*sin(a),.117*cos(a),.565))
        p.box(TRIM,c,(.029,.007,.031),.003,(0,0,-degrees(a)))
        stud(p,c+V((.006*sin(a),.006*cos(a),0)),.005,GOLD)
    buckle(p,0,.123,.565,.063,.043)


def arm(upper,fore,hand,s):
    a,b,c=upper.pivot,fore.pivot,hand.pivot
    def bend(u,v,k):
        q=b.lerp(a,(v.z-b.z)/(a.z-b.z))
        return v+V((q.x,q.y,.007*cos(u)))
    sleeve=shell(upper,CLOTH,[(.59,.034,.04),(.631,.046,.048),(.647,.048,.052),
                  (.717,.051,.054),(.793,.047,.052)],bend,n=28)
    for k in [1,2]:
        edge(upper,sleeve[k],.003,TRIM)
    # Four nested shoulder plates carried by the upper arm.
    for i in range(4):
        z=.66+.032*i
        w=.053+i*.004
        cap=shell(upper,PLATE,[(z,w,w+.005),(z+.006,w+.002,w+.007),
                   (z+.039,w-.002,w+.003),(z+.05,w-.009,w-.002),
                   (z+.067 if i==3 else z+.052,.019,.027)],bend,28)
        edge(upper,cap[0],.0026,IRON)
        edge(upper,cap[1],.0018,TRIM)
        for k in [4,10]:
            stud(upper,cap[1][k*s].lerp(cap[2][k*s],.41),.004,GOLD)
    fore.ball(MAIL,b,(.039,.041,.042))
    d=(c-b).normalized()
    x=d.cross(V((0,0,1))).normalized()
    y=d.cross(x)
    def cuff(t,r):
        return [b.lerp(c,t)+r*(x*cos(k*TAU/20)+y*sin(k*TAU/20)) for k in range(20)]
    fore.rings([cuff(t,r) for t,r in [(0,.033),(.24,.04),(.46,.037),
                (1.,.025),(1.18,.022)]],HIDE)
    for t,r in [(.21,.041),(.36,.04),(.91,.029),(1.01,.027)]:
        fore.rings([cuff(t,r),cuff(t+.056,r)],TRIM,True,False)
        edge(fore,cuff(t,r),.0016,GOLD)
    for i in range(0,20,2):
        stud(fore,cuff(.285,.041)[i],.0037,GOLD)
    gauntlet(hand,s)
    return cap


def mantle(p):
    # Embroider the fifth legion's numeral directly on the folds of the wool.
    def cloth(x,z,h=0):
        t=(.805-z)/.405
        u=x/(.116+.044*t)
        return V((x-.014*t,-.103-.084*t-.026*sin(pi*t)+.04*u*u
                +.008*cos(11*u+1.4*t)-h,z+.026*t*u*u))
    def across(u,t):
        return cloth(u*(.116+.044*t),.805-.405*t)
    for a,b,mat in [(0,.068,PLUME),(.068,.836,CLOTH),(.836,.856,GOLD),
                    (.856,.919,PLUME),(.919,.936,GOLD),(.936,1,CLOTH)]:
        rows=[]
        count=max(1,round((b-a)*16))
        for k in range(count+1):
            line=[across(i/24,b-(b-a)*k/count) for i in range(-24,25)]
            rows.append(line+[v+V((0,.006,0)) for v in reversed(line)])
        p.rings(rows,mat,True,False)
    for s in (-1,1):
        tube(p,TRIM,[across(s,i/24) for i in range(25)],.0034)
        def at(t,w=0,h=.004):
            a=t*2.56+.053
            return cloth(s*(.093+w)*sin(a),.621-(.096+w)*cos(a),h)
        tube(p,TRIM,[at(i/32) for i in range(33)],.0027)
        for i in range(11):
            for side in [-1,1]:
                a=at(i/11)
                b=at((i+1.2)/11,.017*side)
                c=a.lerp(b,.51)-V((0,.003,0))
                p.rod(GOLD,a,c,.0015,.006,n=6)
                p.rod(GOLD,c,b,.006,.0005,n=6)
        tube(p,GOLD,[cloth(s*.041*t,.577+.1*t,.004) for t in (i/14 for i in range(15))],.006)
        tube(p,GOLD,[cloth(s*x,.677,.004) for x in [.027,.055]],.004)
    stud(p,cloth(0,.53,.004),.009,GOLD)
    for k in range(19):
        stud(p,across(k/10-.9,.888)-V((0,.002,0)),.0046,TRIM)


def barding(p,poll):
    # A gold-bordered breast band, pendant discs and cheek pieces on the bridle.
    for s in (-1,1):
        def band(a):
            return V((s*.209*sin(a),.235+.242*cos(a),.647+.048*a))
        path=[band(k*1.63/32) for k in range(33)]
        tube(p,CLOTH,path,.025,12)
        for h in (-.022,.022):
            tube(p,GOLD,[q+V((0,0,h)) for q in path],.0035)
        for a in (.36,.78,1.2,1.59):
            n=V((s*sin(a),cos(a),0))
            phalera(p,band(a)+.027*n,.027,n)
            start=band(a)+.017*n-V((0,0,.016))
            end=start-V((0,0,.068))
            p.rod(HIDE,start,end,.016,.009,n=8)
            stud(p,end,.011,TRIM)
        phalera(p,(s*.21,-.283,.682),.067,(s,0,0))
        phalera(poll,(s*.079,.418,1.074),.027,(s,.38,0))
    phalera(p,(0,.516,.65),.058)
    # A short brush between the ears, in the rider's colours.
    for k in range(-8,9):
        t=k/8
        a=V((.009*cos(k*2.4),.435+.03*t,1.104))
        b=V((.024*cos(k*2.4),.419+.068*t,1.209-.027*t*t))
        poll.rod(PLUME if k%3 else CLOTH,a,b,.009,.011,n=8)
    poll.rod(TRIM,(0,.439,1.097),(0,.435,1.137),.036,.039,n=20)
    poll.rod(GOLD,(0,.435,1.133),(0,.434,1.141),.04,n=20)
