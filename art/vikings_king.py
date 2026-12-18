"""A silver-bearded sea king, in a wolf mantle, with a short iron hammer."""
from math import sin, cos, pi
from forge import V, TAU, CLOTH, PLUME, TRIM, GOLD, SILVER, IRON, HIDE, VOID
from soldier import shell, edge, tube, stud
from vikings_royals import UP, brooch, pelt, plait
from king_robes import outer, train_point
from king_crown import _hair
from eastern_royals import livery
import king


def crown(p):
    _hair(p)
    cap=shell(p,IRON,[(.946,.06,.063),(.962,.066,.067),(.986,.063,.064),
              (1.003,.058,.058),(1.029,.044,.044),(1.042,.023,.023),
              (1.045,.012,.012)],n=48)
    for k in range(0,48,6):
        tube(p,TRIM,[row[k] for row in cap],.0045,6)
    p.rod(GOLD,(0,0,1.043),(0,0,1.053),.017,.009,n=12)
    # A broad brow-band bears eight stepped, diamond-shaped points.
    band=shell(p,TRIM,[(.95,.064,.067),(.954,.071,.074),
               (.976,.072,.076),(.984,.066,.069)],n=64)
    for row in band[1:3]:
        edge(p,row,.0037,GOLD)
    for i in range(8):
        a=TAU*i/8
        n=V((sin(a),cos(a),0))
        x=n.cross(UP)
        h=.086+(.045 if i in (0,4) else .013 if i%2==0 else 0)
        def point(u,t,d=0):
            return UP*(.965+t*h)+x*u*.029+n*(.068+.016*t+d)
        rows=[]
        for t,w in [(0,.9),(.25,.63),(.42,1),(.62,.51),(1,.055)]:
            rows.append([point(w*u,t,d) for u,d in
                   [(-1,0),(0,-.01),(1,0),(.79,.007),(0,.013),(-.79,.007)]])
        p.rings(rows,GOLD,False)
        for s in (-1,1):
            tube(p,TRIM,[point(0,.221,.013),point(s*.53,.42,.011),
                      point(0,.716,.013)],.0025)
        king.jewel(p,point(0,.426,.011),.012,n)
        for k in range(1,5):
            b=a+TAU*k/40
            stud(p,(.072*sin(b),.076*cos(b),.965),.0038,GOLD)
    brooch(p,(0,.079,.972),.022)


def mantle(p):
    # The dark pelt frames two brooches. A pair of loose chains supports
    # the hammer pendant under the braided beard.
    shell(p,IRON,[(.697,.136,.098),(.745,.149,.108),(.787,.133,.093),
                   (.812,.098,.075),(.828,.064,.062)],n=36)
    pelt(p,(0,-.074,.791),.151,.065,.066,IRON,VOID)
    for s in (-1,1):
        pelt(p,(s*.122,-.009,.764),.093,.105,.078,IRON,VOID)
        pelt(p,(s*.086,-.004,.809),.057,.078,.04,IRON,VOID)
        brooch(p,(s*.114,.122,.752),.044,(s*.25,1,.12))
    for j in range(2):
        links=[]
        for k in range(29):
            t=k/14-1
            pt=V((.11*t,.127-.004*t*t,.736-(.048+.033*j)*(1-t*t)))
            links.append(pt)
            stud(p,pt,.0048,GOLD if k%2 else TRIM)
        tube(p,GOLD,links,.0026)
    p.box(GOLD,(0,.124,.638),(.013,.009,.039),.003)
    p.box(TRIM,(0,.124,.622),(.043,.013,.019),.003)
    king.jewel(p,(0,.131,.622),.006)


def hammer(p):
    c=p.pivot+UP*.339
    p.rod(HIDE,p.pivot-UP*.107,c,.013,.015)
    for s in (-1,1):
        tube(p,TRIM,[p.pivot+V((.014*cos(i*TAU/12),s*.014*sin(i*TAU/12),
                           .063+.0026*i)) for i in range(78)],.0023)
    for z in (-.105,-.047,.058,.144,.235,.264):
        q=p.pivot+UP*z
        p.rod(TRIM,q-.007*UP,q+.007*UP,.018,.018)
        p.rod(GOLD,q-.003*UP,q+.003*UP,.019,.019)
    # Octagonal shoulders turn out into two heavy, bevelled striking faces.
    profile=[(.032,.032,.051),(.058,.026,.042),(.089,.033,.052),
             (.095,.037,.056),(.102,.037,.056),(.107,.032,.049)]
    rows=[]
    for x,y,z in [(-x,y,z) for x,y,z in profile[::-1]]+profile:
        rows.append([c+V((x,u*y,v*z)) for u,v in [(1,.7),(.69,1),(-.69,1),
                      (-1,.7),(-1,-.7),(-.69,-1),(.69,-1),(1,-.7)]])
    p.rings(rows,IRON,False)
    for k in [0,2,4,7,9,11]:
        tube(p,SILVER if k in (0,11) else GOLD,rows[k],.0034,6,True)
    p.box(TRIM,c,(.073,.07,.113),.008)
    p.box(GOLD,c+UP*.058,(.045,.046,.012),.004)
    for s in (-1,1):
        brooch(p,c+V((0,.036*s,0)),.033,(0,s,0))
        for sign in (-1,1):
            tube(p,GOLD,[c+V((s*x,sign*y,z)) for x,y,z in
                    [(.04,.031,0),(.059,.028,.025),(.086,.033,0),
                     (.059,.028,-.025),(.04,.031,0)]],.0024)
    p.ball(GOLD,p.pivot-UP*.114,(.017,.017,.014))


def knotwork(p):
    # Long, looping beasts on the back of the train. Crossing sections are
    # offset in depth so the gilt cords weave over and under one another.
    def at(a,s):
        x=.516*sin(a)+.231*s*sin(3*a)
        z=.213*cos(a)-.037*cos(3*a)
        return train_point(x,.473-z,.008+.006*s*cos(3*a))
    for s in (-1,1):
        path=[at(i*TAU/128,s) for i in range(128)]
        tube(p,TRIM,path,.008,7,True)
        tube(p,GOLD,[pt+V((0,-.006,0)) for pt in path],.004,6,True)
        # A pair of linked diamonds forms the central eye of the knot.
        for side in (-1,1):
            path=[]
            for i in range(65):
                a=i*TAU/64
                x=sin(a)*.32*(1-.55*abs(cos(a)))
                z=.473+s*.057+.107*cos(a)*(1-.55*abs(sin(a)))
                path.append(train_point(x+.014*side,z,.008+s*.004*sin(a)))
            tube(p,GOLD,path,.0036,6)
    for t in (.235,.711):
        for r in (.029,.019):
            tube(p,GOLD,[train_point(r/.18*sin(i*pi/16),t+r/.76*cos(i*pi/16),.005)
                        for i in range(32)],.003,6,True)


def decorate(j):
    # Shorten the base locks and let two tied plaits sway with the jaw.
    for v in j['beard'].verts:
        if v.z<.853:
            v.z=.853+(v.z-.853)*.64
            v.y=.065+(v.y-.065)*.75
    for s in (-1,1):
        def strand(t):
            return V((s*(.031-.01*t+.011*t*t),.063+.083*sin(t*1.51),.86-.114*t))
        plait(j['beard'],strand,.018,2.1)
        livery(j['fore',s],{CLOTH:HIDE,PLUME:IRON})
        # Two embroidered strips form a wide border on the coat.
        for i in range(2):
            path=[]
            for k in range(87):
                t=k/86
                a=s*(.38+(-1)**i*.112*sin(t*TAU*6))
                path.append(outer(a,.15+.402*t)+V((0,.004,0)))
            tube(j['gown'],GOLD if i else TRIM,path,.0036)


def build():
    king.build(collar=mantle,crown=crown,scepter=hammer,emblem=knotwork,decorate=decorate)
