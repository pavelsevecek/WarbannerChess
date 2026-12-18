"""Goldwork, inlaid faience and linen shared by the Egyptian court."""
from math import sin, cos, pi
from forge import V, TAU, TRIM, GOLD, VOID, SKIN, STONE
from soldier import tube, stud, edge
from egyptians_inlay import LAPIS, TURQUOISE, CARNELIAN

UP=V((0,0,1))
FRONT=V((0,1,0))


def clear(p):
    """Redress a joint without moving its pivot or the attached equipment."""
    for data in (p.verts,p.faces,p.uvs,p.smooth,p.inlays):
        data.clear()
    return p


def tint(j,king=False):
    # Match the warmth of the other guards. Keep the whites of the eyes clear.
    for k in ["head",("lid",1),("lid",-1)]+[(limb,s) for s in (-1,1)
            for limb in ("upper","fore","hand","thigh","shin","foot")]:
        p=j[k]
        for i,(u,v) in enumerate(p.uvs):
            tile=int(4*u)+4*int(4*v)
            if (tile==SKIN and (k!="head" or v>.8)) or (king and tile==STONE):
                p.inlays.append((i,i+1,(.79,.57,.45,1.)))


def kohl(p,face):
    # Continue the dark line of the eyelid to either temple.
    for s in (-1,1):
        path=[]
        for k in range(21):
            t=k/20
            x=25.2+t*14
            z=924+4*t*t
            y=face._surface(x,z,*face._profile(z,face._PROFILE))
            path.append(V((s*x,y+.47,z))*.001)
        tube(p,VOID,path,.00116)


def cobra(p,base,scale):
    def at(x,y,z):
        return V(base)+V((x,y,z))*(scale*.001)
    def line(mat,pts,r):
        tube(p,mat,[at(*q) for q in pts],r*.001*scale)
    p.loft(GOLD,[(at(0,0,z).z,w*.001*scale,d*.001*scale,0,at(0,y,0).y)
                 for z,w,d,y in [(0,9,8,0),(15,7,7,5),(36,20,8,7),
                                  (46,19,7,6),(52,10,7,5),(55,7,6,5)]],n=24)
    for s in (-1,1):
        line(LAPIS,[(s*x,y,z) for x,y,z in [(4,9,9),(8,13,28),(15,13,39),
                                            (13,12,46),(6,12,49)]],2.1)
        stud(p,at(s*10,15,41),.0035*scale,TURQUOISE)
    for i in range(7):
        line(TRIM,[(-5,15,21+i*4.5),(5,15,21+i*4.5)],1.25)
    p.ball(GOLD,at(0,12,56),V((.011,.014,.009))*scale,n=20)
    for s in (-1,1):
        stud(p,at(s*8,20,58),.0026*scale,VOID)
    p.ball(CARNELIAN,at(0,8,70),V((.009,.006,.009))*scale)


def collar(p,queen=False):
    # A broad semicircle of beads follows the front of the shoulders,
    # becoming narrower at the nape. Each concentric band is set separately.
    w=.134 if queen else .157
    d=.119 if queen else .121
    h=.108 if queen else .147
    def at(a,t,offset=0):
        f=max(0,cos(a))
        z=.833-t*(.053+.023*abs(sin(a))**3+(h-.053)*f*f)
        x=(.044+(w-.044)*t+offset)*sin(a)
        y=.006+(.043+(d-.043)*sin(pi*.5*t)+offset-.028*max(0,-cos(a))*t)*cos(a)
        return V((x,y,z+offset*.44))
    def row(t):
        return [at(pi-TAU*k/80,t) for k in range(80)]
    ends=[0,.064,.158,.22,.33,.418,.482,.583,.65,.73,.8,.866,.935,1]
    mats=[GOLD,LAPIS,GOLD,TURQUOISE,TRIM,GOLD,CARNELIAN,GOLD,LAPIS,TRIM,TURQUOISE,LAPIS,GOLD]
    for a,b,m in zip(ends,ends[1:],mats):
        p.rings([row(b),row(a)],m,True,False)
    for t in (0,.158,.33,.482,.583,.73,.935,1):
        edge(p,row(t),.0019,GOLD)
    for i in range(57):
        a=-pi*.52+i*pi*1.04/56
        tube(p,TRIM,[at(a,t,.001) for t in ends[2:]],.0014)
        stud(p,at(a,.369,.002),.0033,GOLD)
        if i%2==0:
            p.ball(GOLD,at(a,1,.001)-UP*.004,(.004,.004,.008),n=9,m=6)
    scarab(p,at(0,.945,.006)-UP*.015,.023 if queen else .028)


def scarab(p,center,r):
    c=V(center)
    def stone(mat,pt,x,y,z):
        p.ball(mat,pt,(r*x,r*y,r*z),n=16,m=9)
    stone(TRIM,c,.89,.33,1.12)
    stone(TURQUOISE,c+FRONT*r*.18,.71,.4,1.)
    for s in (-1,1):
        stone(LAPIS,c+FRONT*r*.32+V((s*.31,0,-.19))*r,.28,.28,.69)
    stone(GOLD,c+UP*r*1.03,.47,.26,.37)
    tube(p,GOLD,[c+V((0,.56,z))*r for z in (-.75,.41)],.059*r)


def armband(p,a,b,r):
    """A deep blue cuff between paired rolled gold borders."""
    a,b=V(a),V(b)
    for m,u,v,k in [(GOLD,0,.15,1.04),(LAPIS,.15,.36,1),
                     (TURQUOISE,.36,.64,1),(LAPIS,.64,.85,1),(GOLD,.85,1,1.04)]:
        p.rod(m,a.lerp(b,u),a.lerp(b,v),r*k,n=24)


def build(role):
    if role=="king":
        from egyptians_king import build
    elif role=="queen":
        from egyptians_queen import build
    else:
        raise ValueError(role)
    build()
