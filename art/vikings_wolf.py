"""A snarling wolf forged around the socket of the Norse ram. +Y is forward."""
from math import cos, sin, tau
from forge import V, IRON, SILVER, PLATE, VOID, TRIM, GOLD
from soldier import tube


def casting(p,metal,sections):
    # Broad planes along the bridge of the nose, bevels under the jowls.
    outline=[(1,0),(.91,-.57),(.63,-.87),(.27,-1),(-.27,-1),(-.63,-.87),
             (-.91,-.57),(-1,0),(-.87,.55),(-.54,.9),(-.24,1),(.24,1),(.54,.9),(.87,.55)]
    p.rings([[(x*w,y,(hi+lo+z*(hi-lo))*.5) for x,z in outline]
             for y,w,lo,hi in sections],metal,False)


def ear(p,s):
    # The swept tips must clear the chain pins at full backswing.
    # Flatten the front of each ear for a recessed, gilt-edged panel.
    rows=[]
    for x,y,z,w,d in [(.059,.456,.462,.047,.06),(.064,.447,.504,.04,.046),
                      (.105,.441,.579,.002,.004)]:
        rows.append([V((s*x+w*u,y-d*v-s*.36*w*u,z)) for u,v in
                     [(1,.35),(.76,0),(-.76,0),(-1,.35),(-.73,.8),(0,1),(.73,.8)]])
    p.rings(rows,PLATE,False)
    inset=[V((s*.038,.457,.504)),V((s*.09,.4385,.504)),V((s*.1,.4425,.569))]
    base=len(p.verts)
    p.verts.extend(inset)
    p.face(list(range(base,base+3))[::-s],VOID)
    tube(p,GOLD,inset,.004,6,True)


def mask(p,s):
    # Layered, backward-pointing locks cast in relief on the cheeks.
    for i in range(3):
        y=.478-.012*i
        z=.456-.033*i
        root=V((s*.079,y,z))
        tip=V((s*(.125-.005*i),.345+.013*i,z+.044-.049*i))
        rows=[]
        for t,h,w in [(0,.01,.006),(.3,.031,.021),(.62,.026,.017),(1,.002,.002)]:
            pt=root.lerp(tip,t)
            rows.append([pt+V((s*w*u,0,h*v)) for u,v in
                         [(0,-1),(-1,0),(0,1),(.66,.73),(1,0),(.73,-.56)][::-s]])
        p.rings(rows,PLATE if i%2 else IRON,False)
        tube(p,TRIM,[row[1 if s>0 else 4] for row in rows],.0035,6)

    # Recessed amber eye under a heavy angular brow. The inner point of
    # the brow continues into the gold fillet down the bridge of the snout.
    rot=(0,-21*s,39*s)
    p.ball(VOID,(s*.063,.493,.458),(.013,.029,.017),rot)
    p.ball(GOLD,(s*.070,.499,.46),(.009,.018,.009),rot)
    p.ball(VOID,(s*.076,.506,.46),(.005,.005,.0055),rot,12,6)
    brow=[(.018,.533,.456,.007),(.04,.516,.47,.011),(.067,.495,.484,.013),
          (.093,.467,.492,.011),(.111,.418,.501,.001)]
    p.rings([[(s*(x+u*w),y+v*w,z+h*w) for u,v,h in
              [(-1,-1,0),(0,-.55,1),(1,.75,.6),(.75,1,-.5),(0,.4,-1)][::-s]]
             for x,y,z,w in brow],GOLD,False)
    tube(p,TRIM,[(s*.102,.454,.453),(s*.089,.48,.438),(s*.063,.508,.434),
                 (s*.046,.535,.416)],.004,6)
    tube(p,GOLD,[(s*.063,.426,.502),(s*.029,.462,.499),(s*.019,.515,.465),
                 (s*.014,.546,.444),(s*.01,.585,.438)],.004,6)


def fang(p,s,y,z,x,r,h):
    # Flare the root into the jaw, then hook the tip back into the mouth.
    direction=1 if h>0 else -1
    rows=[]
    for t,dx,dy,radius in [(-.38,-.65*r,0,r),(.15,0,0,r),(.59,0,-.001,.64*r),
                           (1,-.003,-.008,.0006)]:
        rows.append([(s*(x+dx)+radius*cos(a),y-direction*radius*sin(a)+dy,z-h*t)
                     for a in (tau*i/9 for i in range(9))])
    p.rings(rows,SILVER)


def build(p):
    # Chased bronze ferrule, flared skull, long wedge-shaped muzzle.
    casting(p,TRIM,[(.366,.074,.34,.48),(.39,.089,.322,.498),(.408,.086,.32,.5)])
    casting(p,PLATE,[(.383,.081,.333,.489),(.411,.103,.318,.505),(.447,.108,.328,.502),
                     (.475,.095,.37,.494),(.503,.068,.39,.472),(.534,.049,.383,.444),
                     (.572,.042,.375,.438),(.605,.045,.377,.435)])
    # Inside the open jaws, a blackened core carries the load behind the fangs.
    casting(p,VOID,[(.437,.069,.327,.408),(.49,.052,.335,.418),
                    (.55,.033,.33,.393),(.589,.029,.334,.382)])
    casting(p,IRON,[(.404,.058,.307,.355),(.461,.062,.306,.368),
                    (.517,.046,.296,.34),(.565,.035,.304,.333),(.596,.033,.319,.345)])
    for s in (-1,1):
        ear(p,s)
        mask(p,s)
        tube(p,TRIM,[(s*.057,.447,.333),(s*.046,.507,.31),
                     (s*.034,.564,.319),(s*.027,.593,.335)],.004)
        for y,z,x,r,h in [(.498,.403,.053,.008,.023),(.517,.4,.048,.008,.027),
                          (.536,.391,.044,.008,.024),(.566,.389,.036,.012,.049),
                          (.544,.325,.033,.007,-.022),(.587,.334,.028,.008,-.027)]:
            fang(p,s,y,z,x,r,h)

    # Squared striking face at the same reach as the other suspended rams.
    casting(p,IRON,[(.578,.038,.389,.438),(.595,.046,.387,.445),
                    (.61,.043,.389,.44),(.620,.036,.395,.435)])
    for s in (-1,1):
        p.ball(VOID,(s*.019,.62,.418),(.011,.0025,.007),(0,18*s,0),12,6)
    tube(p,TRIM,[(0,.618,.399),(0,.603,.379),(0,.575,.375)],.0025)

    # Broaden the silhouette from above. Enlarge around the striking face
    # so the muzzle still hits at the shared ram reach on frame 21.
    for v in p.verts:
        v.x*=1.25
        v.y=.620+(v.y-.620)*1.16
        v.z=p.pivot.z+(v.z-p.pivot.z)*1.16
