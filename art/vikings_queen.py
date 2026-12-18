"""A shieldmaiden with a winged gold circlet and a two-handed battle axe."""
from math import sin, cos, pi
from forge import V, TAU, HIDE, VOID, IRON, TRIM, GOLD, CLOTH, SILVER, PLATE, HORSE, PLUME
from soldier import tube, stud, edge, shell
from vikings_royals import plait, brooch, pelt
from eastern_royals import livery
from queen_hair import _scalp, _section
import vikings_axe_motion
import queen


def wing(p,s):
    # Each vane has its own raised quill and a two-sided folded surface.
    for k in range(6):
        start=V((s*(.055+.009*k),.004-.006*k,.96-.006*k))
        end=V((s*(.102+.009*k),-.077-.009*k,1.121-.028*k))
        mid=V((s*(.097+.008*k),-.014-.012*k,.97-.01*k))
        spine=[]
        rows=[]
        for j in range(12):
            t=j/11
            pt=start*(1-t)**2+mid*(2*t*(1-t))+end*t*t
            tangent=((mid-start)*(1-t)+(end-mid)*t).normalized()
            x=tangent.cross(V((s*.58,1,0))).normalized()
            n=x.cross(tangent)
            w=(.014+.006*(k==0))*(.03+sin(pi*t)**.73)
            rows.append([pt+w*(u*x+v*n) for u,v in
                         [(1,0),(.38,-.19),(0,-.44),(-.85,-.15),
                         (-1,0),(-.15,.29),(0,.4),(.74,.15)]])
            spine.append(rows[-1][6])
        p.rings(rows,GOLD if k in (0,5) else SILVER,False)
        tube(p,TRIM,spine,.0016)
        for j in (4,6,8):
            tube(p,GOLD,[spine[j],rows[j+1][7],rows[j+2][0]],.0011,5)
    brooch(p,(s*.058,.008,.948),.024,(s,.28,0))


def headdress(p,joint):
    _scalp(p)
    # Twin fair braids follow the moving hair rig down the free shoulder.
    hair=joint('tresses','LooseHair',(0,0,0))
    for s in (-1,1):
        def strand(t):
            z=933-t*(362-18*s)
            x,w,y,bow=_section(z)
            return V((x+s*w*.45,y-8+3*cos(9*t),z))*.001
        plait(hair,strand,.028,3.7)
        def temple(t):
            return V((s*(.044+.01*sin(pi*t)),.013+.021*t,.938-.111*t))
        plait(p,temple,.0085,2.9)
        wing(p,s)

    def fit(a,v,k):
        v.z-=.011*max(0,cos(a))**9*(1-k/4)
        return v
    band=shell(p,TRIM,[(.957,.056,.059),(.959,.063,.064),
              (.976,.064,.064),(.981,.057,.06)],fit,56)
    for row in band[1:3]:
        edge(p,row,.0026,GOLD)
    for k in range(0,56,2):
        stud(p,band[1][k].lerp(band[2][k],.51),.0036,GOLD)
    for s in (-1,1):
        tube(p,GOLD,[(s*.05,.043,.965),(s*.028,.059,.984),
                     (s*.013,.056,1.005),(0,.046,1.034)],.004)
    brooch(p,(0,.062,.979),.026)
    queen.jewel(p,(0,.054,1.011),.008)


def tunic(p,s):
    # A flared wool panel on each thigh, with an underlayer of mail. The
    # two hems pull apart with the long step into the overhead strike.
    def at(u,t):
        a=.108+u*(pi-.17)
        fold=(.007+.005*t)*sin(22*u+1.44*t)+.005*sin(43*u)
        h=.54-.255*t-.059*t*u+.026*t*sin(pi*u)
        h-=.038*t*max(0,1-8*u)+.006*t*cos(35*u)
        return V((s*sin(a)*(.113+.054*t+fold),
              cos(a)*(.1+.052*t+fold)-s*.033*t,h))
    for start,end,mat in [(0,.75,CLOTH),(.75,.763,TRIM),(.763,.885,HIDE),
                       (.885,.899,GOLD),(.899,.935,CLOTH),(.935,1,PLUME)]:
        rows=[]
        for t in (start,(start+end)*.5,end):
            line=[at(i/54,t) for i in range(55)][::s]
            rows.append(line+[V((v.x*.96,v.y*.96,v.z)) for v in line[::-1]])
        p.rings(rows,mat,True,False)
    for i in (-1,1):
        tube(p,GOLD,[at(k/144,.821+.047*i*sin(TAU*k/16))
                     for k in range(145)],.0024,6)
    tube(p,TRIM,[at(.014,t/16) for t in range(17)],.0032)
    tube(p,GOLD,[at(.033,t/16) for t in range(17)],.0018)


def decorate(j):
    # A dark leather bodice, silver mail and double chains between the
    # paired oval brooches frame the gold knot at the throat.
    livery(j['chest'],{PLATE:HIDE,SILVER:TRIM})
    livery(j['hips'],{PLATE:PLUME})
    for s in (-1,1):
        arm=j['upper',s]
        livery(arm,{PLATE:CLOTH})
        pelt(arm,(s*.115,-.001,.78),.067,.081,.058,HORSE,HIDE)
        brooch(j['chest'],(s*.08,.091,.772),.026,(s*.47,1,.15))
        for key in ('fore','shin','foot'):
            livery(j[key,s],{PLATE:HIDE,SILVER:IRON})
    for h in (.058,.081):
        chain=[]
        for i in range(-10,11):
            t=i*.1
            pt=V((t*.08,.121-.026*t*t,.764-h*(1-t*t)))
            chain.append(pt)
            stud(j['chest'],pt,.0037,TRIM if i%2 else GOLD)
        tube(j['chest'],TRIM,chain,.0024)
    queen.jewel(j['chest'],(0,.122,.673),.012)


def build():
    queen.build(headdress=headdress,coat=tunic,held=vikings_axe_motion,decorate=decorate)
