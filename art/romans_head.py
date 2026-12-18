"""Imperial helmets, horsehair crests and a lion skin for the aquilifer."""
from math import cos, sin, pi
from forge import V, TAU, WOOD, HORSE, HIDE, VOID, IRON, SILVER, PLATE, CLOTH, PLUME, TRIM, GOLD
from soldier import tube, stud, edge, shell
from queen_hair import _lock
import king_face


def crest(p,rider):
    # The cavalry's transverse fan is taller than the legionary's narrow brush.
    def at(a,r,w=0):
        v=V((w,r*sin(a),.974+r*cos(a)))
        if rider:
            v.xy=v.y,-v.x
        return v
    p.rod(TRIM,(0,0,1.001),(0,0,1.028),.018,.009)
    span=1.14 if rider else 1.32
    def arch(r,w):
        return [at(span*(k/21-1),r,w) for k in range(43)]
    rows=[]
    for i in range(43):
        a=span*(i/21-1)
        rows.append([at(a,r,w) for r,w in
                     [(.052,-.012),(.066,-.017),(.066,.017),(.052,.012)]])
    p.rings(rows,IRON)
    for s in (-1,1):
        tube(p,GOLD,arch(.066,s*.017),.0027)
        tube(p,TRIM,arch(.052,s*.012),.002)
        for k in range(-8,9):
            stud(p,at(span*k/8,.059,s*.015),.0034,GOLD)
    for i in range(61):
        a=(i/30-1)*span
        for j in (-1,0,1):
            strand=[]
            for k in range(6):
                t=k/5
                r=.063+t*((.083 if rider else .052)+.003*sin(i*4+j))
                w=j*(.009+.009*t)+t*.003*sin(2*i+4*j)
                b=a*(1+.066*t)+.012*t*sin(7*i+j)
                if not rider:
                    b-=.19*t*t
                strand.append((*at(b,r,w)*1000,6*(1-.91*t**7)))
            _lock(p,strand,i+j,.76,5,1,PLUME if (i+3*j)%5==0 else CLOTH)


def galea(p,role):
    # Deep neck guard with a flared lip, fixed brow reinforcement and two
    # hinged cheek plates. The cheek curves leave the mouth and eyes free.
    helmet=shell(p,PLATE,[(.932,.062,.062),(.953,.063,.068),
        (.981,.059,.062),(.997,.047,.048),(1.009,.024,.027),(1.012,.005,.005)],n=40)
    edge(p,helmet[0],.0037,TRIM)
    for h,rad in [(.945,.066),(.951,.066),(.958,.065)]:
        edge(p,[V((rad*sin(k*TAU/48),1.09*rad*cos(k*TAU/48),h)) for k in range(48)],
             .0022,GOLD if h==.951 else TRIM)
    rows=[]
    for i in range(41):
        a=pi+(i/20-1)*1.48
        rows.append([V((w*sin(a),d*cos(a),z+.033*(1+cos(a))))
                    for z,w,d in [(.914,.054,.054),(.88,.069,.071),(.86,.082,.104),
                                  (.868,.082,.106),(.889,.074,.075),(.936,.06,.062)]])
    p.rings(rows,PLATE)
    for k in (2,4):
        tube(p,TRIM,[row[k] for row in rows],.0028)
    ridge=[]
    for i in range(25):
        t=i/12-1
        ridge.append([(.067*t,.07-.041*t*t+d*(1-.9*t*t),.953-.007*t*t+h)
                      for d,h in [(-.005,-.006),(.019,-.007),(.019,0),(-.01,.005)]])
    p.rings(ridge,TRIM)
    tube(p,GOLD,[r[1] for r in ridge],.002)
    for s in (-1,1):
        for k in [0,1]:
            tube(p,TRIM,[(s*.005,.066,.962+k*.007),(s*.02,.06,.973+k*.006),
                 (s*.038,.05,.971+k*.006),(s*.05,.04,.962+k*.007)],.0024)
        plate=[]
        for z,x,y,w in [(.852,.032,.039,.004),(.868,.041,.033,.021),
                (.886,.044,.034,.019),(.907,.052,.026,.017),
                (.924,.055,.016,.016),(.941,.052,.016,.024)]:
            plate.append([V((s*(x+.008*cos(a)-.012*sin(a)),y+w*sin(a),z))
                           for a in (s*k*TAU/16 for k in range(16))])
        p.rings(plate,TRIM if role=="knight" else PLATE)
        for k in [-4,4]:
            tube(p,GOLD,[r[k*s] for r in plate],.0022)
        tube(p,TRIM,[r[0] for r in plate],.003)
        for k in [1,3,5]:
            stud(p,plate[k][0],.0038,GOLD)
        p.rod(IRON,(s*.052,.008,.936),(s*.066,.008,.936),.015)
        stud(p,(s*.067,.008,.936),.009,GOLD)
    if role!="bishop":
        crest(p,role=="knight")


def lion(p):
    # A complete skin is draped over the helmet. Locks spread from the
    # animal's brow to the shoulder line, leaving the human face exposed.
    shell(p,WOOD,[(.949,.075,.075),(.985,.081,.079),(1.023,.066,.07),
                   (1.049,.037,.043),(1.053,.008,.013)],n=32)
    for i in range(57):
        a=pi+2.47*(i/28-1)
        for j in range(3):
            strand=[]
            for k in range(7):
                t=k/6
                b=a+.071*sin(i*3+5*t)+.056*j
                r=.044+(.065-.004*j)*sin(t*2.27)+.025*t**3
                h=1.039-t*(.21-.066*j+.019*cos(i*4))+.026*sin(t*pi)
                strand.append((r*sin(b)*1000,(r*cos(b)-.043*t*t)*1000,h*1000,
                               14*(1-.96*t**3)))
            _lock(p,strand,i+j,.85,6,1,(HORSE,WOOD,WOOD,HIDE,WOOD)[(i+3*j)%5])
    # The shorter, swept locks frame the brow and break up the pelt's outline.
    for k in range(-18,19):
        u=k/18
        path=[(54*u,59-32*u*u,1010,7),(69*u,36-35*u*u,1043-12*u*u,10),
              (81*u,-3-28*u*u,1068-25*u*u+4*sin(3*k),9),
              (94*u,-59,1063-29*u*u,6),(91*u,-89,1030-32*u*u+9*sin(k),.4)]
        _lock(p,path,k,.93,6,2,HORSE if k%4 else WOOD)
    for s in (-1,1):
        p.ball(WOOD,(s*.061,.022,1.04),(.022,.013,.022),(0,s*28,-s*28))
        p.ball(HIDE,(s*.062,.031,1.041),(.016,.009,.015),(0,s*28,-s*28))
        p.ball(WOOD,(s*.037,.058,.993),(.037,.026,.046),(0,s*13,0))
        p.ball(VOID,(s*.034,.082,1.),(.013,.006,.007),(0,-s*14,0))
        p.ball(GOLD,(s*.034,.086,1.),(.006,.003,.005))
        stud(p,(s*.034,.09,1.),.0028,VOID)
        tube(p,HORSE,[(s*.009,.085,.997),(s*.032,.083,1.011),
            (s*.056,.07,1.014),(s*.071,.033,.998)],.008)
        p.ball(HORSE,(s*.024,.091,.967),(.028,.025,.022))
        p.rod(SILVER,(s*.043,.098,.962),(s*.04,.106,.936),.008,.0012,n=10)
        for x in (.019,.033):
            stud(p,(s*x,.115,.966),.002,HIDE)
    p.ball(WOOD,(0,.081,.994),(.025,.023,.037))
    p.ball(VOID,(0,.112,.981),(.021,.012,.01))
    tube(p,HIDE,[(0,.115,.977),(0,.117,.961)],.0026)


def head(joint,role):
    portrait=joint("head","RomanPortrait",(0,.013,.843),"chest")
    king_face.portrait(portrait,joint)
    name={"pawn":"Galea","knight":"CavalryGalea","bishop":"LionPelt"}[role]
    helmet=joint("helm",name,portrait.pivot,"head")
    galea(helmet,role)
    if role=="bishop":
        lion(helmet)
