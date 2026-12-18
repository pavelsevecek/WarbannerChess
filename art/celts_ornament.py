"""Shared enamel colors and embossed triple spirals for the Celtic pieces."""
from math import sin, cos
from forge import V, TAU, SILVER, TRIM, GOLD, CLOTH, HIDE
from soldier import tube, stud


class Enamel(int):
    def __new__(cls,r,g,b,tile=SILVER):
        mat=int.__new__(cls,tile)
        mat.tint=(r,g,b,1.)
        return mat


GREEN=Enamel(.025,.40,.196)
COPPER=Enamel(.73,.243,.085)
AMBER=Enamel(.95,.42,.044)
MOSS=Enamel(.25,.60,.433,CLOTH)
PINE=Enamel(.041,.313,.18,CLOTH)


def plaid(p,at,nx,ny,reverse=False):
    """Dye the crossing bands of warp and weft on a curved panel."""
    widths=(0,.21,.41,.46,.5,.71,.92,1)
    def cuts(n):
        return [(i+d)/n for i in range(n) for d in widths[:-1]]+[1.]
    xs,ys=cuts(nx),cuts(ny)
    for j,v in enumerate(ys):
        for i,u in enumerate(xs):
            k=len(p.verts)
            p.verts.append(at(u,v))
            if i and j:
                a,b=(q%7 for q in (i-1,j-1))
                if 2 in (a,b):
                    mat=TRIM
                elif 6 in (a,b):
                    mat=HIDE
                else:
                    mat=(CLOTH,MOSS,PINE)[int(a>=4)+int(b>=4)]
                quad=[k-len(xs)-1,k-len(xs),k,k-1]
                p.face(quad[::-1] if reverse else quad,mat,True)


def triskele(p,center,r,normal=(0,1,0)):
    """Triple spiral brooch. The three curls wind out from one central boss."""
    c=V(center)
    n=V(normal).normalized()
    u=n.orthogonal().normalized() if abs(n.z)>.98 else n.cross(V((0,0,1))).normalized()
    v=u.cross(n)
    for mat,w,b,h in [(TRIM,1,-.23,.03),(GOLD,.96,.025,.12),(GREEN,.85,.1,.145)]:
        p.rod(mat,c+n*r*b,c+n*r*h,w*r,n=32)
    for i in range(3):
        a=TAU*i/3
        arm=u*cos(a)+v*sin(a)
        curl=v*cos(a)-u*sin(a)
        path=[]
        for k in range(29):
            t=k/28
            ang=t*TAU*1.21
            w=.43-.372*t
            path.append(c+r*(n*.161+arm*(.43-w*cos(ang))+curl*w*sin(ang)))
        tube(p,GOLD,path,.038*r,6)
        stud(p,path[-1],.073*r,AMBER)
    stud(p,c+n*r*.165,.125*r,GOLD)
