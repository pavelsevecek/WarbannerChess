"""Field quarters pitched beyond the two armies, scaled in board squares."""
from math import sin, cos, pi
from forge import V, Part, TAU, WOOD, HIDE, IRON, CLOTH, PLUME, TRIM, FELT, STONE, VOID

UP=V((0,0,1))


def canvas(p,rows,cloth):
    """A strip of sewn panels sharing vertices, with the warp along each seam."""
    n=len(rows[0])
    offset=len(p.verts)
    p.verts.extend(pt for row in rows for pt in row)
    for j in range(len(rows)-1):
        for i in range(n-1):
            k=offset+j*n+i
            p.face([k,k+1,k+1+n,k+n],cloth(i,j),True)


def stay(p,start,end):
    peg=end+UP*.057
    p.rod(WOOD,end-UP*.084,peg+UP*.022,.016,.012,6)
    bow=start.lerp(peg,.55)-UP*.023
    p.rod(FELT,start,bow,.006,n=4)
    p.rod(FELT,bow,peg,.006,n=4)


def pennon(p,base):
    p.rod(WOOD,base,base+UP*.375,.013,.009,7)
    p.ball(TRIM,base+UP*.375,(.023,.023,.032),n=7,m=4)
    # A turn in the tapering fabric catches light on both faces.
    def point(i,k):
        f=i/12
        return base+V((.51*f,.061*sin(8*f)+.11*f,
                        .35-.05*f+.033*sin(f*6)-k*(1-.91*f)*.177))
    rows=[[point(i,k) for i in range(13)] for k in (1.,.89,.11,0.)]
    for flip in (1,-1):
        canvas(p,rows[::flip],lambda i,j:CLOTH if j==1 else TRIM)


def pavilion(p,at,r):
    # A centre pole, twelve eave ties and a loosely stretched canvas cone.
    count=12
    width=6
    steps=count*width
    def base(i,scale=1.):
        a=TAU*i/steps
        return at(r*scale*sin(a),-r*scale*cos(a))
    ground=[base(i,1.09) for i in range(steps+1)]
    eave=max(v.z for v in ground)+r*.869
    c=at(0,0)
    crown=V((c.x,c.y,eave+r*.868))
    p.rod(WOOD,c-UP*.09,crown,.037,.026,9)
    p.rod(CLOTH,crown-UP*.072,crown+UP*.032,.131,.039,16)
    p.rod(TRIM,crown+UP*.026,crown+UP*.062,.046,.031,12)
    pennon(p,crown+UP*.054)

    def rim(i,scale):
        v=base(i,scale-.018*sin(pi*i/width)**2+.009*sin(19*TAU*i/steps))
        v.z=eave-.041*sin(pi*i/width)**2
        return v
    roof=[]
    for f in (0.,.046,.21,.46,.69,.86,.953):
        row=[]
        for i in range(steps+1):
            pt=rim(i,1.).lerp(crown,f)
            pt.z+=sin(f*pi)*(-.097+.02*sin(pi*i/width)**2+.009*cos(i*pi/2))
            row.append(pt)
        roof.append(row)
    canvas(p,roof,lambda i,j:PLUME if j==0 else CLOTH if i//width%3==0 else FELT)
    # The opening exposes the dark interior. Pin the two flaps back at the waist.
    wall=[]
    for f in (0.,.1,.33,.66,.94,1.):
        row=[]
        for i in range(1,steps):
            side=1 if i<steps/2 else -1
            tuck=max(0.,1.-min(i-1,steps-i-1)/6)
            k=i+side*tuck*(1-f)*3.6
            v=base(k,1.087+.013*cos(k*2*pi/3))
            v.z-=.084
            v=v.lerp(rim(k,.954),f)
            row.append(v)
        wall.append(row)
    canvas(p,wall,lambda i,j:HIDE if j==0 else CLOTH if i in (0,steps-3) else FELT)
    canvas(p,[row[::-1] for row in wall],lambda i,j:VOID)
    # Scalloped valance and a narrow metallic braid along the binding.
    rows=[]
    for f in (1.,.87,.18,0.):
        row=[]
        for i in range(steps+1):
            v=rim(i,1.003)
            v.z-=f*(.087+.05*sin(pi*i/width)**2)
            row.append(v)
        rows.append(row)
    canvas(p,rows,lambda i,j:TRIM if not j else CLOTH)
    for i in range(0,steps,width):
        p.rod(WOOD,base(i,.943)-UP*.08,rim(i,.943),.016,n=6)
        if i:
            stay(p,rim(i,1.),base(i,1.52))


def wedge(p,at,canvas_color):
    # A low two-pole shelter. The foot of each slope conforms to the bank.
    c=at(0,0)
    peak=c.z+.929
    def ridge(y):
        pt=at(0,y)
        pt.z=peak-.048*(1-(y/.59)**2)
        return pt
    p.rod(WOOD,ridge(-.635),ridge(.635),.024,n=7)
    for s in (-1,1):
        roof=[]
        for u in (0.,.096,.37,.61,.84,1.):
            row=[]
            for j in range(17):
                v=s*(j-8)/8
                pt=at(s*(.569+.025*cos(5*pi*v)),v*.59)
                pt.z-=.104
                pt=pt.lerp(ridge(v*.59),u)
                pt.z-=(.061-.023*cos(5*pi*v))*sin(pi*u)
                row.append(pt)
            roof.append(row)
        canvas(p,roof,lambda i,j:HIDE if j==0 else CLOTH if i in (0,15) else canvas_color)
        for row1,row2 in zip(roof,roof[1:]):
            # Rear canvas, with a dark lining toward the open end.
            a,b=row1[8+8*s],row2[8+8*s]
            for direction,dye in ((-s,canvas_color),(s,VOID)):
                idx=len(p.verts)
                p.verts.extend([a,b,ridge(.59)-UP*1.31])
                p.face([idx,idx+1,idx+2][::direction],dye)
        canvas(p,[row[::-1] for row in roof],lambda i,j:VOID)
        top=ridge(.575*s)
        p.rod(WOOD,at(0,.575*s)-UP*.09,top+UP*.078,.021,.016,7)
        stay(p,top+UP*.026,at(.21*s,.988*s))
        for y in (-.53,0,.53):
            foot=at(.637*s,y)
            p.rod(WOOD,foot-UP*.059,foot+UP*.062,.012,n=5)


def build(elevation):
    for side in (1,-1):
        p=Part("Camp_N" if side==1 else "Camp_S")

        def pitch(x,y,turn):
            def at(u,v):
                a=side*(-x+u*cos(turn)-v*sin(turn))
                b=side*(y+v*cos(turn)+u*sin(turn))
                return V((a,b,elevation(a,b)))
            return at

        if side==1:
            pavilion(p,pitch(4.3,8.99,.18),.78)
            wedge(p,pitch(2.4,8.79,-.28),STONE)
            wedge(p,pitch(6.18,9.09,.33),FELT)
        else:
            pavilion(p,pitch(4.82,9.025,.35),.798)
            wedge(p,pitch(2.45,8.82,-.22),FELT)
            wedge(p,pitch(6.62,8.82,-.13),STONE)

        # Quartermaster's stores on the approach to the pavilion.
        at=pitch(3.31 if side==1 else 3.29,8.08,.06)
        for i in range(2):
            c=at(.335*i,0)+UP*.066
            p.box(WOOD,c,(.29,.282,.241),.011)
            for s in (-1,1):
                p.box(IRON,c+V((.094*s,0,0)),(.022,.294,.245))
        p.finish()
