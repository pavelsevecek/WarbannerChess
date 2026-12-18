"""Twisted hair, wolf pelts and interwoven goldwork for the Norse court."""
from math import sin, cos, pi
from forge import V, TAU, TRIM, GOLD, GEM, WOOD, HORSE, IRON
from queen_hair import _lock
from soldier import tube, stud

UP=V((0,0,1))


def brooch(p,pt,r,normal=(0,1,0)):
    n=V(normal).normalized()
    u=n.cross(UP).normalized()
    v=u.cross(n)
    c=V(pt)
    p.rod(TRIM,c-r*.22*n,c,r,r,n=32)
    p.rod(IRON,c,c+r*.05*n,r*.91,n=32)
    for k in range(16):
        a=k*TAU/16
        stud(p,c+r*.94*(u*sin(a)+v*cos(a)),r*.064,GOLD)
    # Two cords cross above and below one another at each quarter turn.
    for s in (-1,1):
        path=[]
        for i in range(48):
            a=i*TAU/48
            path.append(c+r*((u*sin(a)+v*cos(a))*(.606+s*.191*sin(4*a))
                        +n*(.12+.06*s*cos(4*a))))
        tube(p,GOLD,path,.057*r,6,True)
    p.rod(GOLD,c,c+r*.18*n,r*.35,n=8)
    p.rod(GEM,c+r*.18*n,c+r*.3*n,r*.305,r*.203,n=8,smooth=False)


def plait(p,spine,width,turns):
    """Three figure-eight strands. The raised half crosses over its neighbor."""
    for i in range(3):
        rows=[]
        count=int(turns*16)
        for k in range(count+1):
            t=k/count
            q=spine(t)
            a=TAU*(turns*t+i/3)
            w=width*(1-.37*t)
            q+=w*V((.64*sin(a),.275*sin(2*a),0))
            rows.append((*q*1000,w*445))
        _lock(p,rows,i,.92,8,2,HORSE if i==1 else WOOD)
    end=spine(1)
    for z,f in [(-.39,.79),(-.25,.82),(0,.75),(.22,.8)]:
        c=end+UP*width*z
        p.rod(GOLD if f>.78 else TRIM,c,c+UP*width*.19,width*f,n=14)
    for i in range(-3,4):
        tip=end-width*V((-.25*i,.24*sin(2*i),2.4-.05*i*i))
        _lock(p,[(*end*1000,width*260),(*((tip+end)*500),width*275),(*tip*1000,.4)],i)


def pelt(p,center,rx,ry,rz,mat,shade):
    """Shape staggered layers of guard hairs over a dense undercoat."""
    c=V(center)
    p.ball(shade,c,(rx*.95,ry*.92,rz*.93),n=26,m=12)
    for row,count in enumerate([24,29,32]):
        for i in range(count):
            a=TAU*(i+row*.5)/count
            wave=sin(i*2.399+row)
            path=[]
            for k in range(6):
                t=k/5
                b=.16+.5*row+t*(1.16+.18*wave)
                q=a+.097*wave*t
                f=sin(b)*(.952+.155*t)+.25*t*t*t
                d=V((rx*f*cos(q),ry*f*sin(q),rz*(cos(b)-.62*t*t)))
                w=.145*min(rx,ry)*(.063+sin(pi*t)**.58)*(1+.17*wave)
                path.append((*(c+d)*1000,1000*w))
            _lock(p,path,i,.7,6,1,shade if wave<-.4 else mat)


def build(role):
    if role=="king":
        from vikings_king import build
    elif role=="queen":
        from vikings_queen import build
    else:
        raise ValueError(role)
    build()
