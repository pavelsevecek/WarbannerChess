"""The bishop's two-peaked cloth mitre and trailing embroidered bands."""
from math import pi, sin

from forge import CLOTH, FELT, GOLD, PLUME, TRIM, V
from soldier import edge, shell, stud, tube


# Half width, distance to center of the stiffened face, and depth of the
# turned-in sides. The two horns flatten as they rise, opening at the crown.
_SECTIONS=[(.946,.067,.079,.056),(.964,.071,.081,.055),
           (.984,.075,.08,.045),(1.004,.077,.078,.035),
           (1.022,.074,.074,.027),(1.04,.067,.07,.021),
           (1.06,.055,.066,.014),(1.08,.042,.061,.009),
           (1.10,.026,.056,.005),(1.118,.009,.052,.002),(1.124,.002,.05,.001)]


def _section(z):
    for a,b in zip(_SECTIONS,_SECTIONS[1:]):
        if z<=b[0]:
            t=(z-a[0])/(b[0]-a[0])
            return tuple(v+(w-v)*t for v,w in zip(a[1:],b[1:]))
    return _SECTIONS[-1][1:]


def _horn(p,s):
    def point(z,u,d=0):
        w,h,curl=_section(z)
        front=h-curl*(.66*u*u+.34*u**6)
        return V((w*u,.013+s*(front+d)-.076*(z-.946),z))
    def band(z,lo,hi,d,n=16):
        outside=[point(z,lo+(hi-lo)*k/n,d) for k in range(n+1)]
        outside=outside[::-s]
        return outside+[v-V((0,.005*s,0)) for v in reversed(outside)]
    levels=[q[0] for q in _SECTIONS]
    p.rings([band(z,-1,1,0) for z in levels],CLOTH)
    for side in (-1,1):
        tube(p,TRIM,[point(z,side) for z in levels],.0023)
        tube(p,FELT,[point(z,side*.912,.0013) for z in levels],.00145)
        for z in (1.002,1.025,1.047,1.067,1.086):
            stud(p,point(z,side*.825,.001),.002,GOLD)
    # The raised embroidery conforms to the arched front and back panels.
    def braid(profile,mat,d):
        rows=[]
        for z,half in profile:
            u=half/_section(z)[0]
            rows.append(band(z,-u,u,d,6))
        p.rings(rows,mat)
    braid([(z,min(.013,w*.57)) for z,w,*_ in _SECTIONS],PLUME,.001)
    braid([(.982,.012),(.992,.012),(1.,.005),(1.032,.005),
           (1.038,.011),(1.0385,.023),(1.039,.031),
           (1.055,.031),(1.0555,.023),(1.056,.011),(1.062,.005),
           (1.075,.005),(1.082,.011),(1.09,.011)],GOLD,.0024)
    center=point(1.047,0,.003)
    p.rod(TRIM,center,center+V((0,.002*s,0)),.0075,.006,8)
    stud(p,center+V((0,.002*s,0)),.0041,FELT)
    return point


def mitre(p):
    shell(p,CLOTH,[(.956,.066,.073,0,.012),(.98,.062,.064,0,.011),
                   (.992,.056,.053,0,.009),(1.002,.042,.041,0,.009),
                   (1.007,.016,.019,0,.009)],n=32)
    panels={s:_horn(p,s) for s in (-1,1)}
    # Soft gussets between the two peaks. The linen folds in at the temples.
    for s in (-1,1):
        rows=[]
        for k in range(7):
            z=.949+.077*k/6
            row=[]
            for j in range(13):
                t=j/12
                h=z-k/6*.033*sin(pi*t)**2
                pt=panels[-1](h,s).lerp(panels[1](h,s),t)
                pt.x-=s*(.001+.02*k/6*sin(pi*t)**4)
                row.append(pt)
            rows.append(row[::s]+[v-V((s*.004,0,0)) for v in row[::-s]])
        p.rings(rows,PLUME)
        tube(p,TRIM,rows[-1][:13],.0015)
    # Gold-edged fabric band.
    rows=shell(p,FELT,[(.946,.073,.083,0,.013),(.949,.075,.085,0,.013),
                       (.969,.078,.085,0,.012),(.972,.077,.083,0,.011)],n=48)
    for row in rows[1:3]:
        edge(p,row,.0023,GOLD)
    for i in range(0,48,2):
        v=rows[1][i].lerp(rows[2][i],.5)
        stud(p,v,.0044 if i%6==0 else .0022,TRIM)
    # Fit the band to the temples. The two peaks open out above the brow.
    for v in p.verts:
        f=min(1.,max(0.,(v.z-.967)/.075))
        f=f*f*(3-2*f)
        v.x*=.742+.20*f
        v.y=.004+(v.y-.013)*(.711+.16*f)
    # Infulae fall clear of the hair and the back of the gorget.
    for s in (-1,1):
        def tape(t):
            def at(u,d):
                return V((s*(.023+.025*t)+u*.011,-.049-.039*t-.010*sin(5*t)+d,
                          .948-.109*t+.003*s*u*t))
            return [at(-1,0),at(1,0),at(1,.003),at(-1,.003)]
        ends=[0,.15,.39,.6,.79,.82,.89,.92,1.]
        for i,(a,b) in enumerate(zip(ends,ends[1:])):
            p.rings([tape(b),tape(a)],GOLD if i in (4,6) else CLOTH,False,i==7)
        for k in range(2):
            tube(p,TRIM,[tape(t)[k] for t in ends],.0011)
        tube(p,FELT,tape(1.)[:2],.0019)
