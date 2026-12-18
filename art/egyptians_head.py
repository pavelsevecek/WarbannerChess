"""Linen fillets, rows of short braids, and the paired plumes of the royal guard."""
from math import sin, cos, pi
from forge import V, TAU, VOID, HIDE, CLOTH, PLUME, TRIM, GOLD
from soldier import shell, edge, stud, tube
from egyptians_inlay import LAPIS, TURQUOISE, CARNELIAN
import king_face


def feather(p,base,axis,width,tilt,color):
    # Splayed vanes, with a split tip and a gold quill running up the centre.
    base,axis=V(base),V(axis)
    across=V((cos(tilt),sin(tilt),0))
    n=axis.cross(across).normalized()
    def quill(t):
        return base+axis*t+V((0,-.22*axis.length*t*t,.007*sin(t*pi)))
    for s in [-1,1]:
        for k in range(14):
            rows=[]
            for u in (0,.37,.8,1.):
                def point(t):
                    w=width*sin(pi*t)**.48
                    return quill(t)+across*(s*u*w)+axis*(.093*u*(1-t*.76))-.004*u*u*n
                a,b=point((k+.6)/15),point((k+1.63-u*.18)/15)
                rows.append([a,b,b+n*.003,a+n*.003][::s])
            p.rings(rows,TRIM if k==12 else color)
    tube(p,GOLD,[quill(i/16)+n*.004 for i in range(17)],.0026)


def braids(p):
    shell(p,VOID,[(.946,.057,.066),(.968,.057,.062),(.988,.044,.052),
            (1.002,.021,.026),(1.008,.005,.006)],n=40)
    for i in range(43):
        a=TAU*i/43
        forward=max(0,cos(a))
        cutoff=min(1.,max(0.,(a-.76)*4),max(0.,(TAU-.76-a)*4))
        bottom=.947-cutoff*(.097-.018*forward)+.003*sin(3*i)
        path=[]
        for j in range(12):
            t=j/11
            b=a-.34*(1-t)
            r=.064*sin((.06+t*.44)*pi)
            path.append(V((r*sin(b),r*1.105*cos(b)-.002,1.002-.051*t*t)))
        for j in range(1,10):
            t=j/9
            path.append(V(((.064+.008*t)*sin(a),(.071+.006*t)*cos(a)-.002-.011*t,
                           .951+(bottom-.951)*t)))
        tube(p,VOID,path,.0059,8)
        if cutoff>.5:
            for j in (13,15,17,19):
                p.rod(GOLD if j==19 and i%3==0 else HIDE,path[j],path[j+1],.006,.0055,n=8)
            p.ball(VOID,path[-1],(.0057,.0057,.006),n=8,m=5)


def fillet(p,r,wide):
    z=.951 if wide else .955
    h=.024 if wide else .012
    rows=shell(p,CLOTH if wide else GOLD,[(z-h*.5,r,r*1.113,0,-.002),
                 (z+h*.5,r-.001,r*1.113-.002,0,-.002)],n=56,cap=False)
    for row in rows:
        edge(p,row,.0024,TRIM)
    for i in range(28):
        a=TAU*i/28
        c=V(((r+.001)*sin(a),r*1.113*cos(a)-.002,z))
        stud(p,c,.003,GOLD if wide else LAPIS)
    for m,w,d in [(TRIM,.012,0),(TURQUOISE,.009,.002),(LAPIS,.005,.005)]:
        p.ball(m,(0,r*1.113+d,z),(w,.004,w*1.25))


def head(joint,role):
    portrait=joint("head","EgyptianPortrait",(0,.013,.843),"chest")
    king_face.portrait(portrait,joint)
    name={"pawn":"LinenFillet","knight":"GuardPlumes","bishop":"PriestSidelock"}[role]
    p=joint("headdress",name,portrait.pivot,"head")
    for s in (-1,1):
        # Trace the lower eyelid in kohl and sweep it out to the temple.
        line=[]
        for k in range(17):
            t=k/8-1
            _,z=king_face._eye(t)
            line.append((s*(18.2+8.5*t)*.001,(king_face._orb(t,z)+.53)*.001,z*.001))
        for x in (28,31,34):
            z=924+(x-27)*.24
            y=king_face._surface(x,z,*king_face._profile(z,king_face._PROFILE))
            line.append((s*x*.001,(y+.67)*.001,z*.001))
        tube(p,VOID,line,.0011)
    if role=="bishop":
        # A shaven crown and a single beaded side lock leave the priest bareheaded.
        for s in (-1,1):
            edge(p,[V((s*.055+.011*cos(a),.003,.887+.013*sin(a))) for a in
                   [k*TAU/20 for k in range(20)]],.0025,GOLD)
            stud(p,(s*.055,.004,.874),.005,TURQUOISE)
        for k in (-1,0,1):
            c=V((.042,-.017+.008*k,.966))
            pts=[c,(.054,-.012+.008*k,.95),(.062,-.005+.008*k,.916),
                 (.069,.006+.008*k,.88),(.073,.022+.008*k,.846),(.071,.032+.008*k,.826)]
            tube(p,VOID,pts,.006)
            for a,b in zip(pts[1:-1],pts[2:]):
                p.rod(GOLD,a,V(a).lerp(V(b),.14),.0066)
            p.ball(LAPIS,pts[-1],(.006,.006,.009))
        fillet(p,.053,False)
        return
    braids(p)
    fillet(p,.071,True)
    if role=="pawn":
        for s in (-1,1):
            rows=[]
            for k in range(12):
                t=k/11
                c=V((s*(.012+.036*t),-.079-.032*t+.009*sin(5*t),.95-.115*t))
                w=.011+.004*t
                rows.append([c+V((u*w,y,0)) for u,y in [(-1,0),(-1,.005),(1,.005),(1,0)]])
            p.rings(rows,CLOTH)
            tube(p,TRIM,[row[0] for row in rows],.0015)
            tube(p,GOLD,rows[-1],.002)
        return
    crown=shell(p,CLOTH,[(.96,.073,.081,0,-.002),(.985,.071,.079,0,-.004),
                  (1.015,.059,.059,0,-.012),(1.031,.04,.042,0,-.017),
                  (1.036,.021,.022,0,-.018)],n=40)
    for row in crown[1:]:
        edge(p,row,.0027,GOLD)
    for s in (-1,1):
        feather(p,(s*.014,-.018,1.029),(s*.057,-.017,.141),.035,s*.36,CLOTH)
    p.ball(TRIM,(0,.063,.984),(.021,.011,.021))
    p.ball(CARNELIAN,(0,.071,.984),(.016,.006,.016))
