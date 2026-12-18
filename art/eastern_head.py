"""Wrapped helmets, the vizier's turban and the riders' and guards' portraits."""
from math import cos, sin, pi
from forge import V, TAU, TRIM, GOLD, PLATE, VOID, HORSE, CLOTH, PLUME, FELT
from soldier import tube, shell, stud, edge
from queen_hair import _lock
from eastern_arms import rosette
import bishop_portrait
import king_face


def beard(p,role):
    # Trimmed sides, a thick curled moustache and locks tapering down over the scarf.
    length={"pawn":.067,"knight":.049,"bishop":.097}[role]
    def z(t):
        return .875-length*t
    shell(p,VOID,[(z(1),.009,.008,0,.097),(z(.67),.028,.018,0,.073),
                  (z(.38),.037,.026,0,.048),(.863,.042,.026,0,.035),
                  (.879,.038,.024,0,.031),(.885,.03,.021,0,.027)])
    for s in (-1,1):
        for k in range(5):
            _lock(p,[(s*x,y,h,r) for x,y,h,r in [
                (43-k,11+3*k,933-4*k,1),(45-k,14+4*k,907,4),
                (43-k,21+4*k,888,5),(40-k,34+3*k,869,5),(31-k,51+2*k,845,1)]],
                17*s+k,.91,6,mat=VOID if k%2 else HORSE)
        for k in range(4):
            _lock(p,[(s*x,y+k,h-1.4*k,r) for x,y,h,r in [
                (1,54,898,1),(6,60,895,3),(14,61,893,3.6),
                (23,59,886,4),(26,60,876,4),(29,61,866,1)]],
                32*s+k,.92,7,mat=HORSE if k==2 else VOID)
    for i in range(-14,15):
        u=i/14
        wave=sin(3.713*i)
        x=44*sin(1.25*u)
        path=[(x*.92,48-26*u*u,881+25*u*u,2),
              (x,58-29*u*u,877+16*u*u,4.3),(x*1.05,62-20*u*u,867+11*u*u,5.3)]
        for k in range(1,6):
            t=k/5
            path.append((x*(1-.75*t*t)+2.8*sin(k+3*i),62+41*t-18*u*u+wave*3,
                         865-length*t*(890-310*u*u)+3*wave,5.6*(1-.97*t**6)))
        _lock(p,path,i,.89,6,mat=HORSE if i%4==0 else VOID)


def feather(p,base,length,width,mat=PLUME):
    rows=[]
    spine=[]
    for i in range(19):
        t=i/18
        pt=base+length*V((.033*sin(4*t),-.62*t**1.73,t-.64*t**4))
        blade=width*(.021+sin(pi*t)**.58)*(.95+.07*cos(i*4))
        normal=V((0,1-2.56*t**3,1.07*t**.73)).normalized()
        rows.append([pt+V((blade*cos(k*pi/4),0,0))+normal*.21*blade*sin(k*pi/4) for k in range(8)])
        spine.append(pt+normal*.21*blade)
    p.rings(rows,mat)
    tube(p,TRIM,spine,.0015)


def headdress(p,role):
    vizier=role=="bishop"
    rider=role=="knight"
    # A fabric fall frames the cheeks, covering the ears and nape.
    rows=[]
    for i in range(8):
        t=i/7
        row=[]
        for k in range(37):
            a=pi+(k/18-1)*(2.4+.19*t)
            r=.054+.012*t+.024*t**4+.003*sin(13*a+t)
            row.append(V((r*sin(a),r*cos(a)-.016*t*t,.966-.157*t+.011*t*cos(a))))
        rows.append(row+[v*.94+V((0,0,v.z*.06)) for v in reversed(row)])
    p.rings(rows,CLOTH)
    for i in [0,36]:
        tube(p,PLUME,[row[i] for row in rows],.0027)

    if vizier:
        shell(p,PLUME,[(.949,.061,.062),(.992,.076,.078),
              (1.046,.059,.063,0,-.007),(1.069,.028,.042,0,-.009),
              (1.076,.008,.011,0,-.009)],n=40)
    else:
        # Fluted conical steel cap with a gilded finial.
        shell(p,PLATE,[(.949,.063,.064),(.981,.059,.059),(.997,.049,.049),
                        (1.013,.031,.031),(1.022,.015,.015),(1.026,.004,.004)],n=40)
        for i in range(12):
            a=TAU*i/12
            tube(p,TRIM,[(r*sin(a),r*cos(a),z) for r,z in
                         [(.06,.98),(.05,.997),(.032,1.013),(.012,1.025)]],.0018)
        shell(p,GOLD,[(1.018,.019,.019),(1.025,.015,.015),(1.028,.008,.008),
                  (1.036,.007,.007),(1.057,.001,.001)],n=16)

    # Each winding has a folded lip, changing tilt and an overlapping seam.
    for i in range(7 if vizier else 4):
        z=.946+i*(.014 if vizier else .0103)
        r=(.075+.011*sin(i*pi/6) if vizier else .068+.005*sin(i*pi/3))
        def fold(a,v,k):
            tilt=.012*sin(a+i*.37)*(-1 if i%2 else 1)
            v.z+=tilt+.005*cos(a)+.002*sin(6*a+i)
            v.y-=.011*i/6
            return v
        mat=(FELT if i%3!=2 else GOLD) if vizier else (CLOTH if i%2 else PLUME)
        rows=shell(p,mat,[(z-.01,r-.016,r-.014),(z-.005,r,r+.003),
                    (z+.005,r+.002,r+.005),(z+.014,r-.005,r),
                    (z+.015,r-.021,r-.015)],fold,44)
        edge(p,rows[1],.0016,GOLD if vizier or rider else CLOTH)
    if rider or vizier:
        badge=V((0,.088 if vizier else .078,.979 if vizier else .966))
        p.rod(TRIM,badge-V((0,.017,0)),badge,.016,.021)
        rosette(p,badge,.027)
    if rider:
        feather(p,V((0,0,1.032)),.181,.031)
        feather(p,V((0,0,1.028)),.133,.021,FELT)
    if vizier:
        # Gem-set cap at the apex, with chains draped around the rolled linen.
        shell(p,TRIM,[(1.065,.036,.044,0,-.009),(1.075,.025,.029,0,-.01),
              (1.081,.011,.014,0,-.01)])
        stud(p,(0,-.01,1.083),.012,PLUME)
        for side in [-1,1]:
            for k in range(15):
                a=side*pi*k/14
                stud(p,(.091*sin(a),.091*cos(a)-.005,.986-.023*sin(a)**2),.0033,GOLD)


def head(joint,role):
    portrait=joint("head","GuardPortrait",(0,.013,.843),"chest")
    king_face.portrait(portrait,joint)
    beard(portrait,role)
    headdress(joint("wrap","Turban",portrait.pivot,"head"),role)


def dress(j):
    bishop_portrait.dress([j["head"],j["lid",-1],j["lid",1]])
    from bishop_motion import EYELIDS
    from soldier_motion import curve
    for s in (-1,1):
        for action,keys in EYELIDS.items():
            j["lid",s].clip(action,[(t,king_face.blink(s,curve(t,keys)[0])) for t in range(keys[-1][0]+1)])
