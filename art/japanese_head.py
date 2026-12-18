"""Jingasa, crested kabuto and folded monk's hood in infantry rest space."""
from math import cos, sin, pi
from forge import V, TAU, TRIM, GOLD, CLOTH, PLUME, VOID, IRON, SILVER
from soldier import tube, shell, stud, edge
from japanese_royals import mon
import king_face


def jingasa(p):
    # A shallow hat with a turned lip, dark underside and radial ribs.
    brim=shell(p,VOID,[(.948,.059,.064),(.95,.131,.139),
          (.955,.133,.14),(.966,.113,.118),(.995,.053,.054),
          (1.021,.014,.014)],n=48)
    edge(p,brim[2],.0028,GOLD)
    cover=shell(p,CLOTH,[(.956,.132,.14),(.961,.125,.13),
          (.984,.084,.086),(1.012,.04,.041),(1.023,.015,.015)],n=48)
    for i in range(0,48,4):
        tube(p,PLUME,[row[i] for row in cover],.0018)
    edge(p,cover[1],.0015,TRIM)
    p.rod(TRIM,(0,0,1.018),(0,0,1.028),.021,.013,n=20)
    stud(p,(0,0,1.029),.008,GOLD)
    mon(p,(0,.088,.988),.028,(0,.52,.86))
    # Chin ties pass in front of the ears and meet below the jaw.
    for s in (-1,1):
        for d in (-1,1):
            tube(p,CLOTH,[(s*.076,.041*d,.964),(s*.049,.019*d,.912),
                 (s*.039,.031,.878),(s*.026,.044,.856),(0,.049,.851)],.004)
        tube(p,CLOTH,[(0,.049,.851),(s*.031,.057,.845),
             (s*.023,.054,.837),(0,.049,.851)],.0045)


def kabuto(p):
    dome=shell(p,VOID,[(.933,.067,.068),(.956,.069,.071),(.979,.064,.065),
         (1.002,.047,.051),(1.016,.025,.028),(1.019,.012,.016)],n=48)
    for i in range(0,48,3):
        tube(p,TRIM,[row[i] for row in dome],.0022)
    edge(p,dome[1],.004,GOLD)
    p.rod(GOLD,(0,0,1.016),(0,0,1.03),.021,.012)
    # Overlapping shikoro plates flare around the ears and nape.
    for i in range(4):
        def arc(t,k):
            a=pi+(k/16-1)*(2.24+.18*t)
            r=.111-.011*i-.013*t
            return V((r*sin(a),r*cos(a)-.015,.855+.019*i+.023*t+.021*cos(a)))
        rows=[]
        for t in (0,.19,1):
            path=[arc(t,k) for k in range(33)]
            rows.append(path+[v-V((0,0,.006)) for v in reversed(path)])
        p.rings(rows,VOID)
        tube(p,GOLD if i==0 else PLUME,rows[0][:33],.003)
        for k in range(2,32,3):
            tube(p,CLOTH,[arc(t,k)+V((0,0,.003)) for t in (0,.5,1)],.0036)
    p.ball(VOID,(0,.064,.943),(.071,.038,.009),(-8,0,0))
    # Wide forked kuwagata, with a folded ridge down each blade. Reserve
    # the tall, fine crescent for the shogun.
    for s in (-1,1):
        rows=[]
        for x,z,w in [(.012,.959,.01),(.03,.968,.015),(.054,.996,.016),
                      (.089,1.038,.023),(.118,1.078,.027),(.14,1.096,.002)]:
            rows.append([V((s*(x-w*u*.75),.086-.24*(z-.96)+v*.007,z+w*u*.7))
                         for u,v in [(1,0),(0,1),(-1,0),(0,-1)][::-s]])
        p.rings(rows,GOLD,False)
        tube(p,TRIM,[row[1] for row in rows],.0021)
    mon(p,(0,.09,.972),.029)
    # Sculpted iron half-mask with folded cheek plates and a gilt grille.
    shell(p,IRON,[(.848,.019,.012,0,.036),(.855,.031,.019,0,.039),
           (.867,.039,.028,0,.034),(.882,.046,.035,0,.029),
           (.903,.049,.032,0,.026),(.912,.044,.027,0,.024)])
    shell(p,VOID,[(.888,.016,.011,0,.053),(.896,.018,.015,0,.056),
           (.902,.013,.014,0,.055),(.917,.006,.005,0,.05)])
    p.ball(VOID,(0,.062,.875),(.03,.004,.011))
    for s in (-1,1):
        tube(p,VOID,[(s*.01,.055,.898),(s*.031,.048,.903),
              (s*.043,.034,.909),(s*.047,.011,.912)],.006)
        tube(p,TRIM,[(s*.009,.065,.888),(s*.026,.059,.89),
              (s*.043,.036,.897),(s*.046,.015,.902)],.002)
        stud(p,(s*.048,.024,.897),.004,GOLD)
        p.rod(SILVER,(s*.02,.064,.885),(s*.017,.069,.865),.004,.0006,7)
    for i in range(-2,3):
        p.box(TRIM,(.0055*i,.066-.0002*i*i,.875),(.003,.003,.01),.001)


def hood(p):
    # The cowl opens around the face, with folds radiating from the chin.
    rows=[]
    for z,r,opening,drift in [(.788,.116,.18,-.012),(.836,.09,.28,-.009),
          (.856,.075,.41,-.012),(.89,.069,.71,-.009),(.939,.068,.78,-.006),
          (.966,.072,.61,-.005),(.984,.063,.32,-.01),(1.003,.049,.04,-.012),
          (1.016,.023,.003,-.016),(1.019,.002,.001,-.016)]:
        line=[]
        for k in range(41):
            a=pi-(k/20-1)*(pi-opening)
            w=r*(1+.047*sin(11*a+z*31))
            line.append(V((w*sin(a),w*cos(a)+drift,z+.006*cos(a))))
        rows.append(line+[V((v.x*.91,v.y*.91,v.z-.006)) for v in reversed(line)])
    p.rings(rows,CLOTH)
    for k in (0,40):
        tube(p,PLUME,[row[k] for row in rows],.0055)
    for k in range(3):
        def fold(a,v,i):
            v.z+=.008*sin(4*a+k)-.017*cos(a)
            return v
        z=.789+.021*k
        w=.115-.012*k
        c=shell(p,CLOTH if k!=1 else PLUME,[(z,w,.101-.01*k),
           (z+.018,w+.006,.108-.01*k),(z+.04,w-.014,.087-.01*k)],fold,36)
        edge(p,c[0],.002,TRIM)


def head(joint,role):
    portrait=joint("head","GuardPortrait",(0,.013,.843),"chest")
    king_face.portrait(portrait,joint)
    label,sculpt={"pawn":("Jingasa",jingasa),"knight":("Kabuto",kabuto),
                  "bishop":("MonkHood",hood)}[role]
    hat=joint("headgear",label,portrait.pivot,"head")
    if role!="bishop":
        shell(hat,VOID,[(.872,.041,.034,0,-.023),(.928,.05,.044,0,-.016),
                    (.96,.051,.054,0,-.007),(.997,.028,.03)])
        shell(hat,CLOTH,[(.941,.058,.059),(.96,.059,.06)])
    sculpt(hat)
