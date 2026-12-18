"""A continuous field of worn turf, compacted earth and battlefield debris."""
import random
import forge
from forge import *

rnd=random.Random(770)
rand=rnd.uniform


def ground_maps():
    forge.rng=np.random.default_rng(711)
    y,x=np.mgrid[0:N,0:N]/N
    # Reuse small octave fields at different scales to keep peak memory low.
    fields=[field(2**i).astype('f') for i in range(2,10)]
    cloud=sum(f*.78**i for i,f in enumerate(fields))
    fine=sum(fields[4:])
    blade=field(65,320)+field(205,105)+field(163,318)
    rocks=np.clip((fields[5]+fields[6]*.4+fields[3]*.3)-1.35,0,1)
    green=np.array([76,94,48])/255
    earth=np.array([166,131,93])/255
    color=np.empty((6*N,6*N,3),dtype='f')
    height=np.empty((6*N,6*N),dtype='f')
    for j in range(6):
        for i in range(6):
            tile=np.s_[j*N:j*N+N,i*N:i*N+N]
            a,b=((x+i-3)*16/6,(y+j-3)*16/6)
            ax=a+.012*cloud+.006*fine
            by=b+.012*np.roll(cloud,130,axis=0)+.006*fields[-2]
            edge=np.maximum(abs(ax),abs(by))
            ruts=np.minimum(abs(np.sin(pi*ax)),abs(np.sin(pi*by)))/pi
            grass=np.clip(.5 + np.sign(np.sin(pi*ax)*np.sin(pi*by))*ruts*23,0,1)
            grass=np.where(edge<4,grass,np.clip(.66+(edge-4.7)*.37+cloud*.28,0,1))
            trail=np.clip(1-abs(edge-4.14)*4,0,1)
            grass*=1-trail
            border=np.clip(1-(ruts*21),0,1)*(edge<4.055)
            # Bare patches, pebbles, crushed leaves and exposed soil in the ruts.
            turf=green*(1+.113*cloud+.091*blade+.09*fine)[:,:,None]
            mud=earth*(1+.073*cloud+.068*fine+.06*fields[-1])[:,:,None]
            patch=np.clip(.17*fields[2]+.09*cloud-.25,0,.8)
            turf+=(patch[:,:,None]*[.29,.11,.038])
            dirt=mud + rocks[:,:,None]*[.113,.134,.164]
            c=dirt*(1-grass[:,:,None])+turf*grass[:,:,None]
            c*=(1-.26*border-.23*trail-.1*np.clip(edge-4,0,1))[:,:,None]
            color[tile]=c
            height[tile]=.012*cloud+.008*fine+.011*blade*grass+.025*rocks+.021*grass-.026*border
    image_file("field",color)
    gy,gx=np.gradient(height)
    normal=np.stack([-gx*12,-gy*12,np.ones_like(height)],axis=2)
    normal/=np.linalg.norm(normal,axis=2)[:,:,None]
    image_file("field_normal",normal*.5+.5,True)


def elevation(x,y):
    edge=max(abs(x),abs(y))
    hill=sin(1.5*x+.9*y)*.26+cos(2.4*y-.4*x)*.17+sin(1.6*y+1.3*x)*.14
    return (.006*sin(13*x-4*y)*cos(12*y+2*x)
           +max(0,min((edge-4.14)*.41,1))*hill
           +max(0,min((edge-7)*.27,1.5))*(.6+hill))


def land():
    p=Part("Field")
    axis=np.concatenate(([-100,-35,-16,-12,-10,-9],np.linspace(-8,8,193),[9,10,12,16,35,100]))
    n=len(axis)
    for y in axis:
        for x in axis:
            p.verts.append(V((x,y,elevation(x,y))))
    for j in range(n-1):
        for i in range(n-1):
            a=j*n+i
            p.face([a,a+1,a+n+1,a+n],STONE,True)
    p.uvs=[(.5+p.verts[k].x/16,.5+p.verts[k].y/16) for face in p.faces for k in face]
    p.finish()
    mat=bpy.data.materials.new("Grass and compacted earth")
    mat.use_nodes=True
    p.mesh.materials[0]=mat
    nodes=mat.node_tree.nodes
    bs=nodes.get("Principled BSDF")
    bs.inputs['Roughness'].default_value=.89
    for name,y in [('field',400),('field_normal',0)]:
        tex=nodes.new("ShaderNodeTexImage")
        tex.location=(-780,y)
        tex.image=bpy.data.images.load(str(OUT/(name+".png")))
        tex.image.filepath="//../assets/"+name+".png"
        if y:
            mat.node_tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
        else:
            tex.image.colorspace_settings.name='Non-Color'
            normal=nodes.new('ShaderNodeNormalMap')
            normal.location=(-415,y)
            mat.node_tree.links.new(tex.outputs[0],normal.inputs['Color'])
            mat.node_tree.links.new(normal.outputs[0],bs.inputs['Normal'])


def tuft(p,x,y,length,mat):
    z=elevation(x,y)-.008
    for i in range(rnd.randint(4,8)):
        t=rand(0,TAU)
        h=length*rand(.58,1.2)
        dx,dy=cos(t)*h,sin(t)*h
        w=rand(.003,.009)
        a=len(p.verts)
        p.verts.extend([V((x+dx*.26-w,y+dy*.26,z)),V((x+dx*.26+w,y+dy*.26,z)),
                        V((x+dx*.74+.016,y+dy*.74,z+h))])
        if i%2:
            p.verts[a].y-=w
            p.verts[a+1].y+=w
        p.face([a,a+1,a+2],mat,False,lambda v:(v.x%1,v.y%1))


def debris(p):
    for _ in range(15500):
        x,y=rand(-7.7,7.7),rand(-7.7,7.7)
        edge=max(abs(x),abs(y))
        if edge < 4:
            grassy=(int(x+4)+int(y+4))%2==0
            if not grassy and rand(0,1)<.92:
                continue
            size=rand(.034,.084)
        elif edge < 4.32:
            continue
        else:
            size=rand(.061,.206)
        tuft(p,x,y,size,JADE if rand(0,1)<.92 else FELT)
    for _ in range(1280):
        x,y=rand(-7,7),rand(-7,7)
        inner=max(abs(x),abs(y))<4.24
        size=rand(.009,.038) if inner else rand(.013,.084)
        if rand(0,1)<.45:
            continue
        p.ball(STONE,(x,y,elevation(x,y)-size*.16),
               (size*1.36,size,size*rand(.27,.79)),(rand(-18,18),0,rand(0,180)),n=6,m=3)


def relics(p):
    for s in (-1,1):
        for k in range(9):
            # Worn, pegged stakes at the edge of the playable field.
            for x,y in [(s*4.115,k-4),(k-4,4.115*s)]:
                z=elevation(x,y)
                p.rod(WOOD,(x,y,z-.048),(x,y,z+.041),.057,.05,8,False)
                p.rod(GOLD,(x,y,z+.025),(x,y,z+.038),.052,n=8)
                p.rod(STONE,(x,y,z+.041),(x,y,z+.045),.043,.042,8,False)
        for t in (-1,1):
            for i in range(8):
                x,y=rand(4.67,6.22)*s,rand(.53,4.46)*t
                z=elevation(x,y)
                p.rod(WOOD,(x,y,z-.09),(x+rand(-.32,.34),y+rand(-.45,.41),z+.135),.029,.012,8,False)
            # Splintered barricades guard the approaches beyond each army.
            for i in range(7):
                x,y=(4.7+rand(-.11,.14))*s,(2.4+i*.253)*t
                z=elevation(x,y)
                h=rand(.32,.74)
                tip=V((x+rand(-.1,.1),y-.19*t,z+h))
                p.rod(WOOD,(x,y,z-.08),tip,.084,.053,8,False)
                p.rod(HORSE,tip,tip+V((0,-.046*t,.132)),.053,.003,8,False)
            p.rod(WOOD,(s*4.63,t*2.22,.202),(s*4.63,t*4.03,.261),.059,.065)
            for i in range(4):
                x,y=rand(4.64,5.47)*s,rand(.33,2.1)*t
                z=elevation(x,y)
                tip=V((x+.149*s,y+.19*t,z+rand(.41,.72)))
                p.rod(WOOD,(x,y,z-.048),tip,.015)
                p.rod(SILVER,tip,tip+V((.027*s,.03*t,.128)),.035,.001,4,False)
            x,y=4.71*s,1.52*t
            z=elevation(x,y)
            p.rod(IRON,(x,y,z-.042),(x,y,z+.046),.231,.219,16)
            p.rod(WOOD,(x,y,z+.043),(x,y,z+.057),.203,n=16)
            p.ball(IRON,(x,y,z+.059),(.075,.075,.054))
            for i in range(8):
                p.rod(IRON,(x,y,z+.057),(x+.227*cos(i*pi/4),y+.227*sin(i*pi/4),z+.048),.015,.01)
            # Ragged standards in the two livery colors.
            flag=Part("Standard_N" if t==1 else "Standard_S")
            x,y=4.59*s,4.14*t
            flag.rod(WOOD,(x,y,-.08),(x,y,1.46),.033,.019)
            flag.rod(TRIM,(x,y,1.44),(x,y,1.61),.057,.002,6,False)
            flag.rod(IRON,(x-.05*s,y,1.33),(x+.66*s,y,1.33),.017)
            for i in range(20):
                a=i/20
                b=a+.05
                idx=len(flag.verts)
                for u,h in [(a,0),(a,1),(b,1),(b,0)]:
                    flag.verts.append(V((x+s*(u*.61+.012),y+.062*sin(u*11)+.093*h,
                                         1.31-h*(.55+.21*abs(sin(2*pi*u))))))
                flag.face([idx,idx+1,idx+2,idx+3],TRIM if i in [1,18] else CLOTH,True)
            flag.finish()


def build():
    ground_maps()
    land()
    p=Part("Grasses")
    debris(p)
    p.finish()
    p=Part("Outworks")
    relics(p)
    p.finish()


