"""Folded laurel leaves, imperial fibulae and embroidered Greek key borders."""
from math import sin, cos, pi
from forge import V, TAU, FELT, TRIM, GOLD, GEM, HIDE
from soldier import tube, stud

UP=V((0,0,1))


def leaf(p,base,tip,out,width,mat=GOLD):
    """Hammered leaf with a raised midrib and two concave lobes."""
    d=(tip-base).normalized()
    across=out.cross(d).normalized()
    n=d.cross(across)
    rows=[]
    spine=[]
    for i in range(10):
        t=i/9
        w=width*(.025+sin(pi*t)**.82*(1.22-.52*t))
        center=base.lerp(tip,t)+n*(w*.34)
        rows.append([center+w*(across*a+n*b) for a,b in
            [(1,0),(.44,.06),(0,.46),(-.44,.06),(-1,0),(-.6,-.21),(0,-.16),(.6,-.21)]])
        spine.append(rows[-1][2])
    p.rings(rows,mat,False)
    tube(p,TRIM if mat==GOLD else GOLD,spine[:-1],.094*width,5)


def wreath(p,r,h,scale=1.):
    # Opposing sprays converge above the forehead, tied at the nape.
    def at(a,d=0):
        return V(((r+d)*sin(a),.002+(r+.004+d)*cos(a),h+.012*cos(a)))
    tube(p,HIDE,[at(i*TAU/56,-.003) for i in range(56)],.006,7,True)
    for s in (-1,1):
        tube(p,GOLD,[at(s*pi*i/32,.002) for i in range(33)],.0032)
        for i in range(11):
            a=pi-.285*i
            start=at(s*a,.002)
            for j in (0,1):
                tip=at(s*(a-.53+.16*j),.011+.006*j)
                tip.z+=scale*((.016 if not j else .044)+.014*(1-i/10)*j)
                n=V((sin(a*s),cos(a),.16))
                leaf(p,start,tip,n,.0105*scale,GOLD if j else TRIM)
            stud(p,at(s*a,.007),.0045,GOLD)
            if i%2==0:
                stud(p,at(s*a,.01)+.006*UP,.0033,FELT)
    p.ball(GOLD,at(pi,.004),(.012,.007,.009))


def fibula(p,center,r,normal=(0,1,0)):
    n=V(normal).normalized()
    u=n.cross(UP).normalized()
    v=u.cross(n)
    c=V(center)
    p.rod(TRIM,c-n*r*.22,c,r*.95,r,24,False)
    p.rod(HIDE,c,c+n*r*.06,r*.87,n=24)
    for i in range(12):
        a=i*TAU/12
        d=u*cos(a)+v*sin(a)
        stud(p,c+r*d*.945,r*.078,GOLD)
        p.rod(GOLD,c+r*(.29*d+.084*n),c+r*(.76*d+.09*n),.117*r,.06*r,7)
    p.rod(TRIM,c,c+n*r*.2,.42*r,.36*r,10)
    p.rod(GEM,c+n*r*.2,c+n*r*.36,.32*r,.21*r,10,False)


def meander(p,at,count,r):
    """Trace a continuous squared spiral around the garment's folds."""
    path=[]
    for i in range(count):
        for u,v in [(0,-1),(.8,-1),(.8,.5),(.4,.5),(.4,0),(.6,0),
                    (.6,-.5),(.2,-.5),(.2,1),(1,1)]:
            path.append(at((i+u)/count,v))
    path.append(at(1,-1))
    tube(p,GOLD,path,r,5)


def build(role):
    if role=="king":
        from romans_king import build
    elif role=="queen":
        from romans_queen import build
    else:
        raise ValueError(role)
    build()
