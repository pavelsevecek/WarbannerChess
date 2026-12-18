"""King in a belted houppelande, mantle of state and a collar of ermine."""
import bpy
from math import sin,cos,pi
from forge import V, TAU, PLATE as ERMINE, PLUME as VELVET, GOLD, TRIM, GEM, HIDE, CLOTH, FELT, IRON, VOID, STONE
from soldier import SoldierPart, armor_material, shell, edge, tube, stud
import king_face
import king_crown
import king_regalia
import king_robes
import king_motion


def jewel(p,pt,r,normal=(0,1,0)):
    n=V(normal).normalized()
    c=V(pt)
    p.rod(TRIM,c-n*r*.48,c+n*r*.08,r,r,12,False)
    p.rod(GOLD,c+n*r*.08,c+n*r*.23,r,r*.82,12,False)
    p.rod(GEM,c+n*r*.23,c+n*r*.5,.71*r,.59*r,10,False)
    p.rod(GEM,c+n*r*.5,c+n*r*.59,.60*r,.37*r,10,False)


def girdle(p):
    shell(p,CLOTH,[(.515,.104,.084),(.571,.119,.109),(.635,.115,.10)])
    def curve(a,v,k):
        v.z-=.011*cos(a)**2
        return v
    rows=shell(p,HIDE,[(.562,.123,.116),(.569,.126,.119),(.6,.125,.118),
                   (.607,.121,.114)],curve,60)
    for k in (1,2):
        edge(p,rows[k],.0021,TRIM)
    for i in range(1,24):
        a=TAU*i/24
        n=V((sin(a),cos(a),0))
        at=V((.127*n.x,.12*n.y,.584-.011*n.y**2))
        if i%2:
            stud(p,at,.004,GOLD)
        else:
            jewel(p,at,.009,n)
    for s in (-1,1):
        for x in (.016,.031):
            p.box(GOLD,(x*s,.124,.573),(.005,.005,.034),.0014)
        p.box(TRIM,(0,.122,.573+.016*s),(.067,.007,.005),.001)
        jewel(p,(s*.025,.125,.573),.0068)
    jewel(p,(0,.127,.573),.022)


def ermine(p):
    # A rounded fur capelet, cut to the fall of the shoulders.
    def shape(a,v,k):
        v.z+=.044*abs(sin(a))**3*(1-k/9)-.023*max(0,cos(a))**6*(1-k/8)
        f=.0015*sin(34*a+.81*k)+.001*sin(21*a)
        v.x+=sin(a)*f
        v.y+=cos(a)*f
        v.y-=.018*max(0.,-cos(a))*(1-k/9)
        return v
    collar=shell(p,ERMINE,[(.726,.177,.098),(.724,.185,.108),(.733,.19,.114),
                 (.759,.183,.11),(.782,.173,.094),(.797,.15,.084),
                 (.808,.107,.075),(.817,.075,.067),(.823,.06,.059),
                 (.821,.051,.049)],shape,96,False)
    edge(p,collar[1],.0055,ERMINE)
    edge(p,collar[0],.002,TRIM)
    for row,count in ((2,24),(4,20)):
        for i in range(count):
            idx=(round(i*96/count)+(1 if row==2 else 3))%96
            a=pi-TAU*idx/96
            n=V((sin(a),cos(a),.18 if row==2 else .53)).normalized()
            top=collar[row+1][idx]+n*.001
            bottom=collar[row][idx]+n*.001
            tip=top.lerp(bottom,.68+.09*sin(i*4.92))
            p.rod(VOID,top,tip,.0012,.0023,6)
            stud(p,tip,.0026,VOID)
            tangent=V((n.y,-n.x,0))
            for sign in (-1,1):
                stud(p,top+tangent*.0031*sign,.00148,IRON)
    # A linked collar of state, with a row of jeweled rosettes.
    for s in (-1,1):
        links=[V((s*x,y,z)) for x,y,z in [
            (0,.116,.675),(.036,.112,.694),(.07,.11,.718),
            (.104,.096,.752),(.118,.078,.79),(.103,.051,.812),
            (.081,.019,.822),(.076,-.016,.823),(.083,-.061,.804)]]
        for d in (-.005,.005):
            tube(p,TRIM,[v+V((d*s,0,0)) for v in links],.002,6)
        for k,(a,b) in enumerate(zip(links,links[1:])):
            for i in range(1,5):
                at=a.lerp(b,i/5)
                stud(p,at,.0046,GOLD if i!=3 else FELT)
            if k in (0,1,2,3,4):
                jewel(p,b,.010 if k<3 else .014,(.28*s,1,.17*k))
    center=V((0,.119,.661))
    for i in range(12):
        a=TAU*i/12
        c=center+V((.026*sin(a),0,.027*cos(a)))
        stud(p,c,.006,TRIM)
        stud(p,c+V((0,.004,0)),.0036,FELT if i%2 else GOLD)
    jewel(p,center,.024)
    stud(p,(0,.121,.626),.0065,GOLD)
    p.ball(FELT,(0,.12,.615),(.006,.006,.01),n=10,m=7)


def bodice(p,collar=ermine):
    def gathers(a,v,k):
        fold=(.007*sin(15*a-.4*k)+.003*sin(23*a+.34*k))*min(1,k*.42)
        v.x+=sin(a)*fold
        v.y+=cos(a)*fold
        return v
    shell(p,CLOTH,[(.562,.092,.081),(.596,.107,.094),(.62,.127,.106),
                  (.656,.129,.10),(.72,.122,.096),(.761,.135,.093),
                  (.784,.12,.079),(.813,.078,.062),(.827,.045,.045)],gathers,64)
    for s in (-1,1):
        tube(p,TRIM,[(.019*s,.111,.588),(.019*s,.115,.619),
             (.019*s,.11,.664),(.018*s,.106,.713),(.024*s,.104,.74)],.002)
    high=shell(p,VELVET,[(.80,.069,.06),(.822,.064,.06),(.833,.053,.053),
                          (.837,.051,.051),(.836,.043,.043)],n=40)
    edge(p,high[2],.0022,TRIM)
    collar(p)


def sleeve(upper,fore,s):
    # Accumulated velvet at the elbow and embroidered silk below.
    shoulder,elbow=upper.pivot,fore.pivot
    def puff(a,v,k):
        f=(.005*cos(10*a+.2*k)+.003*sin(15*a-.31*k))*min(1.,(11-k)*.29)
        v.x+=elbow.lerp(shoulder,(v.z-elbow.z)/.186).x+sin(a)*f
        v.y+=cos(a)*f
        v.z+=.006*cos(a+.55*k)
        return v
    shell(upper,VELVET,[(.566,.031,.034),(.579,.042,.046),(.598,.049,.056),
                     (.617,.056,.058),(.64,.056,.058),(.65,.049,.054),
                     (.658,.054,.058),(.678,.05,.053),(.716,.054,.055),
                     (.748,.041,.041),(.772,.034,.034),(.793,.017,.019)],puff,44)
    opening=shell(upper,CLOTH,[(.585,.044,.05),(.59,.05,.054),
                  (.598,.052,.057),(.608,.055,.06),(.613,.054,.06)],puff,44,False)
    for k in (1,3):
        edge(upper,opening[k],.002,TRIM)
    def section(mat,profile):
        rows=[]
        for i,(y,r) in enumerate(profile):
            ring=[]
            for k in range(40):
                a=TAU*k/40
                b=r+(.0018*sin(9*a+.84*i)+.0012*cos(13*a))*(y<.133)
                ring.append(elbow+V((b*cos(a),y,-b*sin(a))))
            rows.append(ring)
        fore.rings(rows,mat)
        return rows
    section(CLOTH,[(-.015,.036),(.01,.045),(.033,.043),(.064,.045),
                   (.086,.036),(.092,.038),(.107,.034),(.121,.035),(.143,.026)])
    cuff=section(VELVET,[(.108,.036),(.116,.038),(.139,.032),(.151,.03)])
    for i in (0,1,2):
        edge(fore,cuff[i],.0021,TRIM)
    for i in range(0,40,4):
        stud(fore,cuff[1][i].lerp(cuff[2][i],.5),.0036,GOLD)
    section(ERMINE,[(.144,.03),(.149,.029),(.161,.026),(.164,.024)])
    section(STONE,[(.154,.019),(.171,.019)])


def boots(shin,shoe,s):
    # The lining closes the gown above the cuffs. The hidden thighs are
    # animation pivots only, so the knees cannot cut through the silk.
    def calf(a,v,k):
        v.x+=s*(.078-.012*(v.z-.047)/.243)
        v.y+=-.07*s+(.032+.025*s)*(v.z-.047)/.243
        return v
    shell(shin,HIDE,[(.038,.028,.038),(.074,.032,.038),(.084,.034,.04),
          (.093,.029,.037),(.106,.033,.038),(.121,.029,.036),
          (.159,.037,.038),(.174,.038,.041),(.183,.041,.042),
          (.191,.039,.042),(.202,.034,.036)],calf,28)
    def foot(a,v,k):
        v.x*=1+.132*sin(a)-.35*max(0,cos(a))**2
        v.x+=shoe.pivot.x-.006*s*max(0,cos(a))
        v.y+=shoe.pivot.y
        return v
    outsole=shell(shoe,VOID,[(.003,.038,.077,0,.037),(.008,.041,.077,0,.037),
                   (.016,.041,.078,0,.037)],foot,32)
    edge(shoe,outsole[2],.0021,HIDE)
    shell(shoe,HIDE,[(.014,.04,.081,0,.037),(.026,.04,.082,0,.038),
          (.036,.038,.074,0,.032),(.043,.035,.064,0,.023),
          (.057,.032,.048,0,.01),(.072,.03,.038,0,.003)],foot,32)
    band=shell(shoe,HIDE,[(.048,.033,.054,0,.015),(.054,.034,.052,0,.013),
             (.062,.034,.049,0,.011)],foot)
    edge(shoe,band[0],.0013,TRIM)
    jewel(shoe,shoe.pivot+V((.032*s,.012,.01)),.007,(s,0,0))


def build(*,collar=ermine,crown=king_crown.build,scepter=king_regalia.scepter,
          emblem=king_robes.eagle,decorate=None):
    armor_material('sovereign','Royal household • velvet, damask and ermine')
    bpy.context.scene.frame_end=king_motion.FRAMES['idle']
    root=SoldierPart('Root')
    root.obj.location.z=-.003
    root.finish()
    j={}
    def joint(key,label,pt,parent=None):
        p=j[key]=SoldierPart(label,pt,j[parent] if parent is not None else root)
        return p

    girdle(joint('hips','JeweledBelt',(0,0,.52)))
    bodice(joint('chest','ErmineAndChain',(0,0,.606),'hips'),collar)
    head=joint('head','KingPortrait',(0,.009,.846),'chest')
    king_face.build(head,joint)
    crown(joint('crown','StateCrown',head.pivot,'head'))
    for s,label in [(-1,'Left'),(1,'Right')]:
        joint(('thigh',s),'Joint_'+label+'Thigh',(.055*s,0,.52),'hips')
        shin=joint(('shin',s),label+'Boot',(.066*s,.032-.045*s,.29),('thigh',s))
        foot=joint(('foot',s),label+'Shoe',(.078*s,-.07*s,.047),('shin',s))
        boots(shin,foot,s)
        upper=joint(('upper',s),label+'Sleeve',(s*.118,0,.789),'chest')
        fore=joint(('fore',s),label+'Cuff',(s*.145,0,.603),('upper',s))
        hand=joint(('hand',s),label+'Hand',(s*.145,.162,.603),('fore',s))
        sleeve(upper,fore,s)
        king_regalia.hand(hand,s)
    grip=j['hand',1].pivot+king_motion.HOLD
    scepter(joint('scepter','Scepter',grip,('hand',1)))
    king_robes.gown(joint('gown','DamaskGown',(0,0,0)))
    king_robes.train(joint('train','RoyalMantle',(0,0,0)),emblem)
    if decorate:
        decorate(j)
    for p in j.values():
        p.finish()
        if p.mesh and p.mesh.validate():
            raise ValueError('Invalid mesh '+p.obj.name)
    king_motion.animate(j)
