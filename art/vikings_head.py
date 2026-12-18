"""Spectacle helmets, swept hair and ring-bound beard braids."""
from math import sin, cos, pi
from forge import V, TAU, WOOD, HORSE, HIDE, CLOTH, PLUME, IRON, PLATE, TRIM, GOLD, SILVER, SKIN, STONE
from soldier import shell, edge, tube, stud
from queen_hair import _lock
import king_face


def hair(p,role):
    elder=role=="bishop"
    # Use the dappled hair and muzzle tiles of the soldier atlas for the seer.
    base,light,shadow=(SKIN,PLUME,STONE) if elder else (WOOD,HORSE,HIDE)
    # Coarse locks fan out at the ends over the mail collar and cloak.
    for i in range(35):
        phase=i*2.4
        a=pi+1.72*(i/17-1)
        end=821+17*sin(phase)+27*abs(i/17-1)
        line=[]
        for k in range(7):
            t=k/6
            w=53+13*t+6*sin(phase+3*t)+26*t**5
            b=a+.064*sin(t*8+phase)
            line.append((w*sin(b),w*cos(b)-5,965+(end-965)*t,
                         8*(1-.96*t**5)))
        _lock(p,line,i,.82,6,1,base if i%4 else light)
    # Recessed shadow behind the chin. Keep the moustache above the lip.
    shell(p,shadow,[(.816,.029,.017,0,.078),(.846,.04,.028,0,.053),
                    (.866,.042,.029,0,.037),(.881,.034,.024,0,.026)])
    for s in (-1,1):
        for k in range(6):
            _lock(p,[(s*x,y+k*.85,z-.97*k,r) for x,y,z,r in
                  [(0,53,899,1),(12,56,896,3.3),(24,54,889,4.1),
                   (33,55,879,3.1),(42,50,877,1.8),(47,46,881,.3)]],
                  9*k+s,.81,6,mat=light if k%3==1 else base)
    for i in range(-16,17):
        u=i/16
        x=45*sin(1.39*u)
        end=818+21*u*u+6*sin(i*3.1)
        path=[(x*.93,51-35*u*u,879+32*u*u,2.7),
              (x,58-27*u*u,874+13*u*u,5.4),
              (x*1.02,65-19*u*u,858+8*u*u,6.3)]
        for k in range(1,5):
            t=k/4
            path.append((x*(1-.45*t)+3*sin(i+3*t),66+29*t-13*u*u+3*cos(2*i+t),
                         858+(end-858)*t,5.2*(1-.89*t**4)))
        _lock(p,path,i,.97,6,1,(light,base,base,shadow,base)[i%5])
    # Three cords exchange places over and under each other at each crossing.
    for s in (-1,1):
        length=.107 if elder else .077
        def braid(t):
            return V((s*(.018+.004*sin(t*5)),.085+.045*t,.842-length*t))
        for k in range(3):
            cord=[]
            for i in range(31):
                t=i/30
                a=TAU*(1.75*t+k/3)
                cord.append(braid(t)+V((.008*sin(a),.004*sin(2*a),0)))
            tube(p,light if k==1 else base,cord,.0064)
        for a,b,mat in [(.72,.88,TRIM),(.72,.75,GOLD),(.85,.88,GOLD)]:
            p.rod(mat,braid(a),braid(b),.015,n=12)
        for k in range(7):
            a=TAU*k/7
            p.rod(base,braid(.87),braid(1.)+V((.012*cos(a),.011*sin(a),-.01)),
                  .006,.001,6)


def spectacle(p,rider):
    # A ridge and four riveted plates form the bowl. Cheek guards flare
    # away from the jaw so the beard clears the rim as the head turns.
    cap=shell(p,PLATE,[(.943,.065,.068),(.966,.066,.069),(.99,.058,.06),
              (1.012,.034,.038),(1.022,.014,.018),(1.024,.003,.004)],n=40)
    for i in range(0,40,10):
        tube(p,IRON,[row[i] for row in cap],.0065)
        tube(p,TRIM,[row[i]*1.003 for row in cap],.0031)
        for k in (1,2,3):
            stud(p,cap[k][i]+V((0,0,.006)),.0037,GOLD)
    band=shell(p,TRIM,[(.939,.068,.071),(.944,.069,.072),
               (.958,.069,.072),(.962,.067,.07)],n=40)
    for i in (0,2):
        edge(p,band[i],.002,GOLD)
    for i in range(0,40,2):
        stud(p,band[1][i].lerp(band[2][i],.46),.0032,SILVER)
    for s in (-1,1):
        arc=[]
        for i in range(24):
            a=TAU*i/24
            x=.027+.023*cos(a)
            arc.append(V((s*x,.066-.019*(x/.05)**2,.924+.014*sin(a)+.005*cos(a))))
        tube(p,IRON,arc,.0056,8,True)
        tube(p,GOLD if rider else TRIM,[v+V((0,.005,0)) for v in arc],.0016,5,True)
        tube(p,TRIM,[(s*.001,.071,.941),(s*.017,.067,.937),
             (s*.042,.058,.943),(s*.057,.039,.949)],.005)
        tube(p,IRON,[(s*.045,.05,.922),(s*.056,.034,.929),(s*.061,.027,.944)],.0055)
        cheek=shell(p,PLATE,[(.866,.005,.009,s*.057,.001),
             (.878,.009,.021,s*.058,.003),(.917,.009,.032,s*.059,.004),
             (.946,.008,.03,s*.055,.004)],n=16)
        tube(p,TRIM,[row[8] for row in cheek],.0028)
        for k in [1,2]:
            stud(p,cheek[k][4*s],.004,GOLD)
    p.loft(IRON,[(.886,.006,.005,0,.066),(.893,.01,.006,0,.068),
           (.927,.007,.006,0,.064),(.948,.014,.007,0,.068)],10)
    tube(p,GOLD,[(0,.074,.945),(0,.07,.925),(0,.074,.894)],.0023)
    if not rider:
        p.rod(TRIM,(0,0,1.018),(0,0,1.031),.017,.009)
        return
    # Swept crest of the mounted guard. A low gilt spine supports the plume.
    tube(p,GOLD,[(0,.073,.955),(0,.058,.994),(0,.023,1.024),
          (0,-.028,1.026),(0,-.065,.993),(0,-.075,.954)],.007)
    for i in range(29):
        x=.014*sin(i*2.1)
        path=[(x*1000,35-i*3,1006,3),(x*1200,47-i*4,1042,5.2),
              (x*1200,23-i*5,1067-i*.7,5.8),(x*900,-43-i*5,1074-i*1.6,5),
              (x*800,-116-i*3,1046-i*2.8,3.9),(x*600,-156-i*2,1019-i*3.4,.4)]
        _lock(p,path,i,.87,6,1,CLOTH if i%4 else PLUME)


def seer(p):
    # Swept-back locks meet behind the ears. Keep the receding hairline
    # clear of the raised brow and the strap crossing the forehead.
    shell(p,SKIN,[(.95,.048,.045,0,-.003),(.972,.045,.045),
                  (.992,.03,.03),(.998,.009,.01)],n=32)
    for i in range(-15,16):
        u=i/15
        w=u*u
        h=sin(i*3.7)*2
        path=[(39*u,47-25*w,959-17*w+4*sin(abs(u)*pi)+h,2.5),
              (46*u,47-26*w,976-23*w+h,5.6),
              (52*u,30-25*w,997-34*w+h,6.4),
              (55*u,1-23*w,1004-43*w+h,6.2),
              (50*u,-36-5*w,995-46*w+h,6.7),
              (34*u,-57,972-31*w+h,6.3),
              (15*u,-66,948-11*w,4.7),
              (10*u,-69,929-6*w,2.4)]
        _lock(p,path,i,.83,7,2,PLUME if i%5==0 else SKIN)
    # A short tied braid at the nape reads from the player's overhead view.
    for k in range(3):
        path=[]
        for i in range(37):
            t=i/36
            a=TAU*(2.4*t+k/3)
            path.append((11*sin(a)+9*t*t,-69-14*t+6*sin(2*a),944-123*t,8-3*t))
        _lock(p,path,k,.94,7,1,PLUME if k==1 else SKIN)
    for z in (.936,.842):
        t=(.944-z)/.123
        at=V((.009*t*t,-.069-.014*t,z))
        p.rod(TRIM,at,at+V((0,0,.01)),.02-.003*t,n=16)
        p.rod(GOLD,at,at+V((0,0,.003)),.021-.003*t,n=16)
    # Leather eye patch and narrow strap.
    p.ball(HIDE,(-.019,.053,.924),(.017,.005,.013),n=18)
    tube(p,HIDE,[(-.049,.022,.936),(-.035,.045,.924),(-.015,.056,.924),
                 (.017,.049,.948),(.041,.02,.959)],.0034)


def head(joint,role):
    portrait=joint("head","NorsePortrait",(0,.013,.843),"chest")
    king_face.portrait(portrait,joint)
    name="SeerBraids" if role=="bishop" else "SpectacleHelmet"
    detail=joint("helm",name,portrait.pivot,"head")
    hair(detail,role)
    if role=="bishop":
        seer(detail)
    else:
        spectacle(detail,role=="knight")
