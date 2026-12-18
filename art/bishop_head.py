"""A visored episcopal helm. Z up, face along +Y, in the infantry rest pose."""
from math import cos, pi, sin

from forge import CLOTH, FELT, GOLD, IRON, PLATE, PLUME, SILVER, TRIM, VOID, V
from soldier import MAIL, edge, shell, stud, tube


def _helm(p):
    # Narrow coif tucked into the gorget and dark lining behind the open oculars.
    shell(p,MAIL,[(.831,.046,.052,0,.012),(.85,.053,.057,0,.011),
                  (.874,.056,.064,0,.012),(.896,.058,.069,0,.01),
                  (.925,.057,.065,0,.012),(.944,.053,.053,0,.013)],n=40)
    shell(p,VOID,[(.902,.057,.072,0,.012),(.918,.061,.074,0,.013),
                  (.933,.061,.076,0,.013),(.951,.059,.069,0,.012)],n=36)
    # A forged brow overhangs the eye slit, sweeping down to the nape.
    def sweep(a,v,i):
        v.z-=(.009+.041*(1-i/5))*min(1.,(1-cos(a))**2)
        v.y+=.006*max(0.,1-abs(a)/.66)**2
        return v
    brow=shell(p,PLATE,[(.931,.066,.076,0,.015),(.934,.068,.078,0,.015),
                        (.939,.067,.077,0,.015),(.946,.066,.076,0,.014),
                        (.96,.065,.074,0,.013),(.981,.059,.068,0,.011)],sweep,48)
    edge(p,brow[0],.0019,IRON)
    edge(p,brow[1],.0015,SILVER)
    for i in (3,7,15,18,21,27,30,33,41,45):
        stud(p,brow[2][i],.0018,TRIM)

    # The lower visor folds over the cheekbones and turns up toward the pivots.
    cuts=[(.853,.04,.057,.004),(.856,.046,.063,.006),
          (.867,.053,.071,.007),(.874,.057,.073,.009),
          (.882,.061,.075,.012),(.887,.062,.076,.013),
          (.898,.064,.078,.015),(.903,.064,.078,.016),
          (.91,.064,.078,.018),(.917,.064,.077,.017),
          (.918,.063,.076,.015)]
    def point(a,k,d=0):
        z,w,h,ridge=cuts[k]
        z+=.056*(abs(a)/1.62)**3*(1-.75*k/10)
        z+=.003*sin(3*a)**2*k/10
        y=.014+(h-d)*cos(a)+ridge*max(0.,1-abs(a)/.93)**2
        return V((-(w-d)*sin(a),y,z))
    # Cut twin rows of narrow ventilation slits with rolled, darkened returns.
    half=[.061,.157,.221,.308,.372,.459,.523,.61,.674,.761,.825,
          .904,1.,1.1,1.23,1.32,1.42,1.52,1.62]
    angles=[-a for a in reversed(half)]+[0.]+half
    n=len(angles)
    base=len(p.verts)
    p.verts.extend(point(a,k) for k in range(len(cuts)) for a in angles)
    for k in range(len(cuts)-1):
        for i in range(n-1):
            start=base+k*n+i
            face=[start,start+1,start+1+n,start+n]
            slot=min(abs(angles[i]),abs(angles[i+1]))
            if (k==5 and slot in half[1:10:2]) or (k==3 and slot in half[1:6:2]):
                inset=len(p.verts)
                p.verts.extend(point(angles[j],q,.005) for j,q in
                               ((i,k),(i+1,k),(i+1,k+1),(i,k+1)))
                for m in range(4):
                    nxt=(m+1)%4
                    p.face([face[m],face[nxt],inset+nxt,inset+m],IRON)
                p.face([inset+j for j in range(4)],VOID)
            else:
                p.face(face,SILVER if k in (0,8,9) else PLATE,True)
    tube(p,IRON,[point(a,10,.001) for a in angles],.0011)
    # Turn the top lip back to the dark lining behind the slit.
    start=len(p.verts)
    p.verts.extend(point(a,10,.021) for a in angles)
    for i in range(n-1):
        t=base+10*n+i
        p.face([t,t+1,start+i+1,start+i],IRON)
    # Narrow nasal links the two eye bars. Side wings slide over the aventail.
    tube(p,TRIM,[(0,.095,.943),(0,.1,.933),(0,.107,.918),
                 (0,.11,.91),(0,.103,.893)],.0025)
    for s in (-1,1):
        for i in [2,7]:
            stud(p,point(.92*s,i),.0021)
    def wing(a,v,j):
        v.z+=.021*max(0,cos(a))**2+.014*max(0,-cos(a))
        return v
    for k in range(2):
        z=.847+.018*k
        rows=shell(p,PLATE,[(z,.059+.002*k,.066,0,.009),
                            (z+.006,.06+.002*k,.067,0,.009),
                            (z+.027,.058+.002*k,.067,0,.009)],wing,32,False)
        p.rings([[(v.x*.84,.009+(v.y-.009)*.84,v.z+.002)
                  for v in rows[0]],rows[0]],IRON,True,False)
        edge(p,rows[0],.0015,IRON)
    for s in (-1,1):
        stud(p,(s*.06,.009,.859),.0023)
        for x,h,r,mat in [(.058,.068,.011,IRON),(.068,.07,.009,TRIM),
                          (.07,.071,.006,PLATE),(.071,.073,.0035,GOLD)]:
            p.rod(mat,(x*s,.014,.917),(h*s,.014,.917),r,n=12)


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


def _mitre(p):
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
    # Circlet and infulae.
    rows=shell(p,FELT,[(.946,.073,.083,0,.013),(.949,.075,.085,0,.013),
                       (.969,.078,.085,0,.012),(.972,.077,.083,0,.011)],n=48)
    for row in rows[1:3]:
        edge(p,row,.0023,GOLD)
    for i in range(0,48,2):
        v=rows[1][i].lerp(rows[2][i],.5)
        stud(p,v,.0044 if i%6==0 else .0022,TRIM)
    for s in (-1,1):
        def tape(t):
            def at(u,d):
                return V((s*(.027+.021*t)+u*.011,-.068-.021*t-.009*sin(5*t)+d,
                          .948-.109*t+.003*s*u*t))
            return [at(-1,0),at(1,0),at(1,.003),at(-1,.003)]
        ends=[0,.15,.39,.6,.79,.82,.89,.92,1.]
        for i,(a,b) in enumerate(zip(ends,ends[1:])):
            p.rings([tape(b),tape(a)],GOLD if i in (4,6) else CLOTH,False,i==7)
        for k in range(2):
            tube(p,TRIM,[tape(t)[k] for t in ends],.0011)
        tube(p,FELT,tape(1.)[:2],.0019)


def head(p):
    _helm(p)
    _mitre(p)
