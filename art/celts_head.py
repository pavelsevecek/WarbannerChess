"""Swept copper hair, the boar crest and a druid's wreath of oak and mistletoe."""
from math import cos, sin, pi
from forge import V, TAU, WOOD, HORSE, HIDE, IRON, GOLD, SILVER, TRIM, VOID, SKIN
from soldier import shell, edge, stud, tube
from queen_hair import _lock
from celts_ornament import Enamel, AMBER, GREEN, COPPER, triskele
import king_face


CHESTNUT=Enamel(.96,.42,.21,HORSE)
AUBURN=Enamel(.87,.51,.29,WOOD)
ASH=Enamel(.47,.48,.45,SKIN)
SAGE=Enamel(.17,.48,.098)


def _strand(p,path,seed,mat):
    # _lock's hand-laid fibre UVs bypass the automatic tint on the sides.
    start=len(p.uvs)
    _lock(p,path,seed,.86,6,2,mat)
    if hasattr(mat,"tint"):
        p.inlays.append((start,len(p.uvs),mat.tint))


def _hair(p,role):
    elder=role=="bishop"
    rider=role=="knight"
    colors=(ASH,SKIN,SKIN,ASH,SKIN) if elder else (AUBURN,CHESTNUT,HORSE,CHESTNUT,AUBURN)
    # Soft underlayer behind the ears, then a fan of waves at the nape.
    shell(p,colors[0],[(.86,.028,.017,0,-.042),(.89,.044,.023,0,-.036),
          (.926,.05,.031,0,-.025),(.95,.05,.04,0,-.013),
          (.971,.046,.047),(.995,.027,.036),(.999,.009,.01)])
    for i in range(33):
        a=pi+1.76*(i/16-1)
        end=(797 if elder else 855)+11*cos(i*1.8)+15*abs(i/16-1)
        path=[]
        for k in range(8):
            t=k/7
            b=a+.085*sin(t*7+i*2.36)
            r=51+11*sin(t*pi)+6*t+(.03 if rider else .115)*(967-end)*t**3
            path.append((r*sin(b),r*cos(b)-7-17*t**4,963+(end-963)*t,8+2*sin(t*pi)-7.6*t**5))
        _strand(p,path,i,colors[i%5])
    if not rider:
        # The foot soldier combs stiff, lime-set locks away from the brow.
        # The elder's softer crown parts at the center under his wreath.
        for i in range(-14,15):
            u=i/14
            wave=sin(2.36*i)
            h=7*wave-26*u*u
            if elder:
                path=[(26*u,47-17*u*u,956,4),(42*u,42-25*u*u,984+h,7),
                      (53*u,12-19*u*u,1006+h,8),(54*u,-32,998+h,8),
                      (44*u,-57,966+h,6),(38*u,-68,924+h,.6)]
            else:
                path=[(40*u,49-24*u*u,953-11*u*u+3*wave,3),
                      (48*u,51-28*u*u,979+h,6),(55*u,30-30*u*u,1005+h,8),
                      (59*u,1-28*u*u,1021+h,8),(57*u,-38,1024+h,6),
                      (67*u+8*wave,-79+27*u*u,1036+h-16*u*u,.35)]
            _strand(p,path,i,colors[i%5])
        for k in range(-10,11):
            u=k/10
            _strand(p,[(48*u,1,985-18*u*u,6),(47*u,-38,998-28*u*u,9),
                       (53*u,-58,982-31*u*u,9),(62*u,-86,975-39*u*u+7*sin(3*k),.35)],
                    k,colors[(k+3)%5])
    for s in (-1,1):
        # Brush the long moustache around the corners of the mouth.
        for i in range(8):
            path=[(s*x,y+.58*i,z-.93*i,r) for x,y,z,r in
                    [(1,54,899,2),(13,57,898,3.1),(24,55,892,4),
                     (34,54,884,4.3),(41,52,866,3.6),(46,54,850,2.5),(53,59,845,.2)]]
            _strand(p,path,s*13+i,colors[(i+1)%5])
    if not elder:
        return
    # A full, long forked beard with a shadow below the chin.
    shell(p,ASH,[(.787,.015,.011,0,.084),(.83,.033,.018,0,.057),
                  (.864,.037,.018,0,.04),(.88,.03,.016,0,.033)])
    for i in range(-18,19):
        u=i/18
        x=42*sin(1.48*u)
        end=729+45*u*u+18*cos(5*u)+11*sin(i*2.36)
        strand=[(x,49-39*u*u,876+34*u*u,3),
                (x,60-28*u*u,872+5*u*u,4.7),(x,74-18*u*u,853,5.4)]
        for k in range(1,7):
            t=k/6
            strand.append((x*(1.1-.39*t)+5*sin(5*t+i),
                           74+69*t-21*u*u+4*cos(i+6*t),853+(end-853)*t,6*(1-.94*t**3)))
        _strand(p,strand,i,colors[i%5])


def oak_leaf(p,base,axis,side,mat):
    """A folded leaf with rounded lobes and a raised central vein."""
    normal=side.cross(axis).normalized()
    ribs=[]
    rows=[]
    for i,w in enumerate([.04,.35,.72,.41,.92,.57,1,.58,.91,.49,.63,.46,.02]):
        t=i/12
        q=base+axis*t+normal*(.12*axis.length*sin(t*pi))
        ribs.append(q)
        ridge=normal*side.length*.36*w
        rows.append([q-side*w,q+ridge,q+side*w,q-ridge])
    p.rings(rows,mat)
    tube(p,GOLD,ribs,.0008,5)


def _wreath(p):
    def at(a,h=0):
        return V((.064*sin(a),.069*cos(a),.954+.009*cos(a)+h))
    tube(p,TRIM,[at(i*TAU/48) for i in range(48)],.006,8,True)
    for s in (-1,1):
        for i in range(10):
            a=s*(.015+.323*i)
            out=V((sin(a),cos(a),0))
            tangent=V((s*cos(a),-s*sin(a),0))
            q=at(a)
            for j in (-1,1):
                direction=tangent*.033+out*.006+V((0,0,.012+.017*j))
                oak_leaf(p,q,direction,out.cross(direction).normalized()*.011,
                         SAGE if (i+j)%3==0 else GREEN)
            if i%2==1:
                for k in (-1,0,1):
                    stud(p,q+out*.009+tangent*k*.006+V((0,0,.007*abs(k))),.0048,GOLD)
    triskele(p,(0,.071,.962),.015)


def _boar(p):
    # A cast boar poised on four legs, with a comb of bristles and upturned tusks.
    p.box(TRIM,(0,-.005,1.029),(.042,.129,.009),.003)
    p.ball(TRIM,(0,-.015,1.071),(.026,.057,.032),n=20,m=12)
    p.ball(GOLD,(0,.029,1.074),(.029,.033,.037))
    p.ball(TRIM,(0,.055,1.068),(.023,.032,.024),(-20,0,0))
    p.rod(GOLD,(0,.066,1.063),(0,.091,1.054),.019,.013,n=16)
    for i in range(14):
        t=i/13
        a=V((0,-.062+.10*t,1.085+.018*t))
        p.rod(COPPER,a,a+V((0,-.009,.012+.012*sin(t*pi))),.006,.001,n=6)
    for s in (-1,1):
        for y in (-.048,.027):
            knee=V((s*.017,y,1.047))
            p.rod(TRIM,knee,(s*.016,y,1.069),.007,.012)
            p.rod(GOLD,knee,knee+V((0,.005,-.015)),.007,.005)
        p.rod(GOLD,(s*.015,.039,1.091),(s*.023,.022,1.117),.009,.0004,n=8)
        stud(p,(s*.021,.061,1.076),.004,VOID)
        tube(p,SILVER,[(s*.013,.07,1.051),(s*.022,.077,1.058),(s*.022,.071,1.068)],.0026)
        stud(p,(s*.006,.092,1.055),.0027,IRON)
    tube(p,GOLD,[(0,-.063,1.076),(0,-.079,1.083),(0,-.085,1.076),
                 (0,-.08,1.069),(0,-.075,1.071)],.0028)


def _helm(p):
    shell(p,TRIM,[(.939,.061,.063),(.958,.062,.065),(.986,.052,.06),
                  (1.009,.038,.046),(1.024,.023,.037),(1.028,.012,.029)],n=36)
    brow=shell(p,GREEN,[(.94,.064,.065),(.944,.065,.068),(.957,.064,.067)],n=44)
    edge(p,brow[0],.003,GOLD)
    edge(p,brow[-1],.0027,GOLD)
    for k in range(22):
        stud(p,brow[1][2*k].lerp(brow[2][2*k],.4),.003,GOLD)
    for s in (-1,1):
        tube(p,GOLD,[(s*.018,.057,.962),(s*.017,.052,.99),(s*.014,.038,1.013),
                    (s*.012,0,1.027),(s*.017,-.05,1.004),(s*.026,-.057,.964)],.003)
        triskele(p,(s*.058,0,.975),.022,(s,0,.24))
        # Hinged cheek plate leaves room for the moustache.
        flap=shell(p,TRIM,[(.87,.006,.007,s*.05,.019),(.89,.008,.023,s*.057,.016),
                (.914,.009,.023,s*.059,.016),(.942,.008,.018,s*.058,.017)],n=16)
        for k in (0,8):
            tube(p,GOLD,[row[k] for row in flap],.0023)
        for z in (.894,.932):
            stud(p,(s*.066,.014,z),.006,GREEN)
    _boar(p)


def head(joint,role):
    portrait=joint("head","CelticPortrait",(0,.013,.843),"chest")
    king_face.portrait(portrait,joint)
    name={"pawn":"CopperLocks","knight":"BoarHelm","bishop":"OakWreath"}[role]
    detail=joint("helm",name,portrait.pivot,"head")
    hair=joint("hair","DruidLocks",portrait.pivot,"head") if role=="bishop" else detail
    _hair(hair,role)
    if role=="knight":
        _helm(detail)
    elif role=="bishop":
        _wreath(detail)
    else:
        brow=shell(detail,HIDE,[(.944,.054,.056),(.951,.055,.058)],n=36,cap=False)
        edge(detail,brow[0],.0016,TRIM)
        edge(detail,brow[1],.0016,TRIM)
        stud(detail,(0,.058,.948),.007,GOLD)
        stud(detail,(0,.063,.948),.004,AMBER)
