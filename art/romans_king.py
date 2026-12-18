"""The emperor in a fringed paludamentum, carrying the eagle of state."""
from math import cos, sin, pi
from forge import V, TAU, GOLD, TRIM, PLUME, PLATE, WOOD, HORSE, VOID, IRON, HIDE
from soldier import shell, stud, tube
from queen_hair import _lock
from king_robes import train_point, outer
from romans_royals import UP, leaf, fibula, wreath, meander
from eastern_royals import livery
import king


def crown(p):
    # Short rows of curls below the imperial laurel, swept over the brow.
    shell(p,IRON,[(.948,.048,.056),(.963,.055,.058),(.986,.046,.051),
                  (1.002,.028,.033),(1.007,.006,.006)],n=32)
    for i in range(34):
        a=i*TAU/34
        end=912+32*cos(a)+3*sin(5*a)
        path=[]
        for j in range(13):
            t=j/12
            u=a-.7+.7*t+.094*sin(10*t)
            r=52*sin(t*pi*.65)+3*sin(20*t+3*a)
            path.append((r*sin(u),(r+3)*cos(u),1005+(end-1005)*t*t,
                         (4+4*t)*(1-.92*t**12)))
        _lock(p,path,i,.88,7,2,IRON if i%7 else HORSE)
    for i in range(17):
        a=TAU*(i+.5)/17
        path=[]
        for k in range(17):
            t=k/16
            b=a+.107*sin(t*TAU)
            r=54+5*sin(t*pi)
            path.append((r*sin(b),(r+3)*cos(b),950+18*cos(a)+8*cos(t*TAU)-22*t,
                         5.5*(1-.96*t**3)))
        _lock(p,path,13+i,.9,6,1,IRON)
    wreath(p,.061,.962,1.26)
    fibula(p,(0,.073,.979),.017)


def drape(p):
    # The cloak gathers at a gold clasp over the right shoulder, then
    # broadens and hangs in folds over the opposite arm.
    def fold(u,t,d=0):
        x=.124-.302*u
        w=.03+.116*u
        y=.109+.04*sin(pi*u)-.065*u**5+.007*cos(8*pi*t)+d
        z=.793+.019*u-(.036+.196*t)*sin(pi*u)*.57-w*t
        return V((x,y,z))
    shell(p,PLUME,[(.727,.159,.108),(.774,.171,.108),(.803,.137,.094),
               (.825,.081,.071),(.831,.056,.057)],n=52)
    for lo,hi,mat in [(0,.054,TRIM),(.054,.742,PLUME),(.742,.755,GOLD),
                      (.755,.965,HIDE),(.965,1,TRIM)]:
        rows=[]
        for k in range(41):
            line=[fold(k/40,lo+(hi-lo)*i/27) for i in range(28)]
            rows.append(line+[q-V((0,.018,0)) for q in reversed(line)])
        p.rings(rows,mat)
    for t in (0,.73,.968):
        tube(p,GOLD,[fold(k/40,t,.001) for k in range(41)],.0025)
    meander(p,lambda u,v:fold(u,.857+.067*v,.004),10,.0017)
    for i in range(22):
        b=fold(.02+.046*i,1)
        p.rod(TRIM,b,b-UP*(.007+.011*i/21),.002,.0035,6)
    fibula(p,(.116,.124,.776),.046,(.33,1,.11))
    for i in range(3):
        a=.115+.023*(i-1)
        tube(p,TRIM,[(a,.12,.763),(a,.128,.726)],.0024)
        p.ball(GOLD,(a,.128,.723),(.005,.005,.01))


def scepter(p):
    c=p.pivot+UP*.339
    p.rod(HIDE,p.pivot-UP*.102,c,.012,.014)
    for z,w,h in [(-.11,.019,.02),(-.05,.016,.009),(.05,.016,.009),
                  (.176,.018,.02),(.248,.023,.01),(.272,.027,.009)]:
        a=p.pivot+UP*z
        p.rod(TRIM,a,a+UP*h,w,n=16)
        p.rod(GOLD,a,a+UP*.004,w+.001,n=16)
    for k in range(6):
        a=TAU*k/6
        tube(p,GOLD,[p.pivot+V((.013*cos(a+i*.095),.013*sin(a+i*.095),
                                 .062+i*.006)) for i in range(32)],.0016,5)
    # Aquila standing on a gilded globe. The eagle's breast strikes at
    # the same radius as the original scepter's orb.
    p.ball(GOLD,c-UP*.05,(.032,.032,.032),n=24,m=11)
    p.ball(TRIM,c,(.021,.024,.037))
    for s in (-1,1):
        for i in range(8):
            a=c+V((s*(.009+.006*i),0,.009-.004*i))
            b=c+V((s*(.119-.008*i),-.009,.089-.012*i))
            leaf(p,a,b,V((0,1,.1)),.010,GOLD if i%3 else TRIM)
        tube(p,GOLD,[c+V((s*x,0,z)) for x,z in
             [(.005,.005),(.033,.031),(.054,.034),(.087,.05)]],.007)
        for i in range(4):
            leaf(p,c+V((s*.012,0,.005-i*.005)),
                 c+V((s*(.052-.005*i),.006,.022-.013*i)),V((0,1,0)),.006)
    p.ball(GOLD,c+UP*.032,(.018,.017,.019))
    p.rod(GOLD,c+UP*.037,c+V((.027,.004,.036)),.011,.006)
    p.rod(TRIM,c+V((.027,.004,.036)),c+V((.029,.006,.026)),.006,.001)
    stud(p,c+V((.007,.016,.038)),.0027,VOID)
    king.jewel(p,c+V((0,.024,0)),.01)


def insignia(p):
    # A stitched SPQR inside a pair of laurel sprays on the moving train.
    strokes=[
        [(1,1),(.22,1),(0,.77),(.26,.51),(.84,.48),(1,.27),(.81,0),(0,0)],
        [(0,0),(0,1),(.79,1),(1,.82),(1,.65),(.79,.47),(0,.47)],
        [(.56,.21),(.98,-.13),(.77,0),(1,.26),(1,.75),(.78,1),(.23,1),
         (0,.74),(0,.22),(.24,0),(.77,0)],
        [(0,0),(0,1),(.79,1),(1,.82),(1,.65),(.79,.47),(0,.47),(.48,.47),(1,0)]]
    for k,letter in enumerate(strokes):
        line=[]
        for a,b in zip(letter,letter[1:]):
            for i in range(5):
                u,v=V(a).lerp(V(b),i/5)
                line.append(train_point((k-1.5)*.272+(u-.5)*.18,.496-.069*v,.008))
        tube(p,GOLD,line,.0034)
    for s in (-1,1):
        def at(t,u=0):
            a=(.07+.85*t)*pi
            return train_point(s*(.681+u)*sin(a),.462+(.189+.17*u)*cos(a),.007)
        tube(p,TRIM,[at(i/50) for i in range(51)],.0039)
        for i in range(14):
            for side in (-1,1):
                leaf(p,at(i/14),at((i+.97)/14,.116*side),
                     V((0,-1,0)),.0075,GOLD if i%3 else TRIM)
    for t in (.233,.707):
        fibula(p,train_point(0,t,.009),.025,(0,-1,0))


def decorate(j):
    # Crop the chin locks to a short, dark philosopher's beard.
    livery(j['head'],{WOOD:IRON})
    livery(j['beard'],{WOOD:IRON,HORSE:VOID})
    for v in j['beard'].verts:
        if v.z<.856:
            v.z=.856+(v.z-.856)*.31
            v.y=.061+(v.y-.061)*.27
    livery(j['train'],{PLATE:TRIM})
    p=j['gown']
    for s in (-1,1):
        def at(t,v):
            a=s*(.458+.12*v)
            return outer(a,.145+.411*t)+V((sin(a),cos(a),0))*.006
        rows=[]
        for i in range(40):
            pts=[at(i/39,k/4-1) for k in range(9)][::-s]
            rows.append(pts+[v-V((0,.01,0)) for v in pts[::-1]])
        p.rings(rows,HIDE)
        meander(p,lambda t,v:at(t,.74*v)+V((0,.003,0)),11,.0019)
        for v in (-1,1):
            tube(p,GOLD,[at(i/39,v) for i in range(40)],.0021)
        livery(j['fore',s],{PLUME:TRIM,PLATE:GOLD})


def build():
    king.build(collar=drape,crown=crown,scepter=scepter,emblem=insignia,decorate=decorate)
