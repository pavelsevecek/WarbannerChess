"""Shared court regalia, checked wool and braided copper hair."""
from math import cos, sin, pi
from forge import V, TAU, GOLD, TRIM, WOOD, HORSE
from soldier import stud, tube, edge, shell
from celts_ornament import GREEN, AMBER, triskele

UP=V((0,0,1))
FRONT=V((0,1,0))


def clear(p):
    for data in (p.verts,p.uvs,p.faces,p.smooth,p.inlays):
        data.clear()
    return p


def copper(p,king=False):
    # Retain the directional strand textures of the two different atlases.
    for i,(u,v) in enumerate(p.uvs):
        mat=int(4*u)+4*int(4*v)
        if mat not in (WOOD,HORSE):
            continue
        if king:
            color=(.29,.076,.034,1.) if mat==WOOD else (.34,.109,.043,1.)
        else:
            color=(.68,.243,.146,1.) if mat==WOOD else (.71,.35,.239,1.)
        p.inlays.append((i,i+1,color))


def braid(p,center,width,turns,normal=FRONT):
    """Three interwoven strands and a flared gold tie along a curved lock."""
    tangent=(center(1)-center(0)).normalized()
    side=tangent.cross(normal).normalized()
    out=side.cross(tangent)
    for k in range(3):
        path=[]
        for i in range(14*turns+1):
            t=i/(14*turns)
            a=TAU*(t*turns+k/3)
            path.append(center(t)+width*(side*sin(a)+.41*out*sin(2*a)))
        tube(p,WOOD if k!=1 else HORSE,path,width*.78,8)
    c=center(1.)
    p.rod(GOLD,c-tangent*width,c+tangent*width,1.63*width,1.35*width,n=14)
    p.rod(GREEN,c-tangent*.39*width,c+tangent*.21*width,1.59*width,n=14)
    p.rod(WOOD,c+tangent*width,c+tangent*width*3.7,1.4*width,.001,n=12)


def torc(p,w,d,h):
    """The twisted gold collar ends in two open, flaring terminals."""
    def pos(t,phase=0,r=0):
        a=.244+(TAU-.488)*t
        twist=t*TAU*16+phase
        return V(((w+r*sin(twist))*sin(a),.006+(d+r*sin(twist))*cos(a),
                  .828-h*max(0,cos(a))**2+r*cos(twist)))
    for i in range(3):
        tube(p,TRIM if i==0 else GOLD,[pos(k/192,TAU*i/3,.0035)
                                      for k in range(193)],.0041,6)
    for t,s in [(0,1),(1,-1)]:
        c=pos(t)
        end=c+V((-s*.006,.007,-.007))
        p.rod(GOLD,c,end,.009,.014,n=18)
        stud(p,end+FRONT*.005,.008,GREEN)


def circlet(p,w,king=False):
    """A braided brow band with open scrolls and drops of amber."""
    def point(a,z,d=0):
        return V(((w+d)*sin(a),.002+(w+.002+d)*cos(a),z))
    rows=shell(p,GREEN,[(.949,w,w+.002,0,.002),(.971,w,w+.002,0,.002)],n=64)
    for row in rows:
        edge(p,row,.0035,GOLD)
    n=8 if king else 6
    for s in (-1,1):
        tube(p,GOLD,[point(a,.96+s*.007*cos(a*n),.002+.0014*s*sin(a*n))
             for a in (TAU*i/144 for i in range(144))],.002,6,True)
    for i in range(n):
        a=i*TAU/n
        stud(p,point(a,.96,.003),.005,AMBER)
        h=(.061 if king else .046)*(.68+.32*max(0,cos(a)))
        for s in (-1,1):
            # Outward-rising filigree ends in two small inward scrolls.
            def at(u,t):
                return point(a+s*u*pi/n,.969+h*t,.008*t)
            path=[at(0,0),at(.57,.16),at(.77,.43),at(.64,.74),at(0,1)]
            tube(p,GOLD,path,.0038,8)
            tube(p,TRIM,[at(.4-.38*cos(t)*(1-.87*t/TAU),.412+.229*sin(t)*(1-.87*t/TAU))
                          for t in (k*TAU/24 for k in range(25))],.0025,6)
        stud(p,point(a,.969+h,.009),.0062,GOLD)
        stud(p,point(a,.969+h,.013),.0044,GREEN)
    triskele(p,(0,w+.01,.974),.019 if king else .015)


def build(role):
    if role=="king":
        from celts_king import build
    elif role=="queen":
        from celts_queen import build
    else:
        raise ValueError(role)
    build()
