"""Gilt settings and livery shared by the two members of the eastern court."""
from math import sin, cos
from forge import TAU, V, TRIM, GOLD, GEM, FELT
from soldier import stud, tube

UP=V((0,0,1))


def livery(p,tiles):
    """Move a surface to a different swatch, preserving the local UVs."""
    for i,(u,v) in enumerate(p.uvs):
        src=int(4*u)+4*int(4*v)
        if src in tiles:
            dst=tiles[src]
            p.uvs[i]=(u+(dst%4-src%4)*.25,v+(dst//4-src//4)*.25)


def star(p,center,r,normal=(0,1,0)):
    """Eight chased rays, dark recesses, a faceted stone and a bead at each tip."""
    n=V(normal).normalized()
    x=n.cross(UP).normalized()
    z=x.cross(n)
    c=V(center)
    def ray(i):
        a=TAU*i/16
        return (sin(a)*x+cos(a)*z)*r*(.6 if i%2 else 1)
    def ring(f,d):
        return [c+f*ray(i)+n*r*d for i in range(16)]
    p.rings([ring(.89,-.15),ring(1,0),ring(.92,.082)],TRIM,False)
    p.rings([ring(.86,.078),ring(.67,.16),ring(.54,.19)],GOLD,False)
    for i in range(0,16,2):
        stud(p,c+ray(i)*.93+n*r*.045,r*.074,FELT)
    for mat,t0,t1,r0,r1 in [(TRIM,.14,.22,.48,.48),(GOLD,.22,.25,.48,.4),
                           (GEM,.25,.35,.38,.35),(GEM,.35,.45,.35,.21)]:
        p.rod(mat,c+n*t0*r,c+n*t1*r,r0*r,r1*r,8,False)


def necklace(p,points,count,r):
    """A string of pearls on a fine gold chain."""
    path=list(map(V,points))
    tube(p,GOLD,path,r*.42,5)
    for i in range(count):
        t=i*(len(path)-1)/(count-1)
        k=min(int(t),len(path)-2)
        stud(p,path[k].lerp(path[k+1],t-k),r,GOLD if i%4==0 else FELT)


def build(role):
    if role=="king":
        import eastern_king
        eastern_king.build()
    elif role=="queen":
        import eastern_queen
        eastern_queen.build()
    else:
        raise ValueError(role)
