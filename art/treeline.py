"""Mixed woodland beyond the field. One mesh of limbs, one of leafy sprays."""
import random
from math import cos, sin, sqrt

import bpy
import numpy as np
from forge import OUT, Part, TAU, V, WOOD, HIDE


def _foliage():
    """Four sprays of twigs with individual leaves, painted from base to tip."""
    rng=random.Random(854)
    pick=rng.uniform
    size=512
    pixels=np.zeros((2*size,2*size,4),dtype='f')
    for index in range(4):
        u,v=(index%2)*size,(index//2)*size
        tile=pixels[v:v+size,u:u+size]

        def mark(x,y,angle,length,width,light,stem=False):
            # Signed distance from a tapered twig or a pointed leaf.
            a,b=cos(angle),sin(angle)
            dx,dy=abs(a)*length+width+1,abs(b)*length+width+1
            x0,x1=max(6,int(x-dx)),min(size-6,int(x+dx)+1)
            y0,y1=max(6,int(y-dy)),min(size-6,int(y+dy)+1)
            if x1<=x0 or y1<=y0:
                return
            py,px=np.ogrid[y0:y1,x0:x1]
            h=((px-x)*a+(py-y)*b)/length
            t=((py-y)*a-(px-x)*b)/width
            if stem:
                d=np.maximum(abs(h),abs(t)+.16*h)
                color=np.array([.29,.212,.129])*light
            else:
                d=abs(t)+h*h+.076*np.cos(h*12)
                shade=(.95+.15*h+.094*np.sign(t)+.13*(abs(t)<.115))*light
                color=shade[:,:,None]*[.465,.562,.277]
            region=tile[y0:y1,x0:x1]
            mask=np.clip(.5+(1-d)*width,0,1)
            region[:,:,:3]+=mask[:,:,None]*(color-region[:,:,:3])
            region[:,:,3]=np.maximum(region[:,:,3],mask)

        def twig(x,y,ex,ey,w):
            line=complex(ex-x,ey-y)
            mark((x+ex)*.5,(y+ey)*.5,np.angle(line),abs(line)*.54,w,1,True)

        # The lowest fork remains partly visible through the shaded interior.
        bend=pick(-55,55)
        for k in range(9):
            twig(256+bend*(k/9)**2,14+46*k,256+bend*((k+1)/9)**2,60+46*k,5.5-k*.48)
        for k in range(16):
            t=(k+pick(.1,.9))/16
            sx=256+bend*t*t
            sy=50+t*358
            dx=(-1 if k%2 else 1)*pick(143,184)*(1-t**2.9)
            dy=pick(15,77)+35*(.6-t)
            mx,my=sx+dx*.58,sy+dy*.21
            twig(sx,sy,mx,my,2.7)
            twig(mx,my,sx+dx,sy+dy,1.9)
            for j in range(6):
                f=(j+pick(.43,1.))/6
                x=sx+dx*f
                y=sy+dy*f**2
                cx=x+pick(-28,28)
                cy=y+pick(-32,40)
                twig(x,y,cx,cy,1.4)
                lit=pick(.69,1.09)+.18*t
                for n in range(18 if index!=3 else 12):
                    a=pick(0,TAU)
                    d=pick(3,31)
                    length=pick(8,19)
                    mark(cx+d*cos(a),cy+d*sin(a),a+pick(-.62,.62),length,
                         length*pick(.33,.62),lit*pick(.66,1.23))
    return pixels


def _material():
    pixels=_foliage()
    height,width,_=pixels.shape
    image=bpy.data.images.new("canopy",width=width,height=height,alpha=True)
    image.pixels.foreach_set(pixels.ravel())
    image.filepath_raw=str(OUT/'canopy.png')
    image.file_format='PNG'
    image.save()
    image.filepath="//../assets/canopy.png"
    mat=bpy.data.materials.new("Oak and hornbeam")
    mat.use_nodes=True
    tree=mat.node_tree
    shader=tree.nodes.get('Principled BSDF')
    tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=image
    tex.location=(-710,210)
    hue=tree.nodes.new('ShaderNodeVertexColor')
    hue.layer_name="Foliage"
    hue.location=(-660,-116)
    mix=tree.nodes.new('ShaderNodeMixRGB')
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=1.
    mix.location=(-338,245)
    tree.links.new(tex.outputs['Color'],mix.inputs[1])
    tree.links.new(hue.outputs['Color'],mix.inputs[2])
    tree.links.new(mix.outputs[0],shader.inputs['Base Color'])
    tree.links.new(tex.outputs['Alpha'],shader.inputs['Alpha'])
    shader.inputs['Roughness'].default_value=.89
    return mat


UP=V((0,0,1))


def _radial(a):
    return V((cos(a),sin(a),0))


def _limb(p,path,radii,n,wood):
    # Transport each section along the limb so the bark grain follows the bends.
    cross=V((1,0,0))
    rings=[]
    for i,center in enumerate(path):
        axis=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        cross=(cross-axis*axis.dot(cross)).normalized()
        side=axis.cross(cross)
        rings.append([center+(cross*cos(k*TAU/n)+side*sin(k*TAU/n))*radii[i]
                      for k in range(n)])
    base=len(p.verts)
    p.rings(rings,wood,True,False)
    for j in range(len(path)-1):
        for k in range(n):
            lo=(.04+.91*k/n+wood//4)/4
            hi=(.04+.91*(k+1)/n+wood//4)/4
            a=(.04+.91*j/(len(path)-1)+wood%4)/4
            b=(.04+.91*(j+1)/(len(path)-1)+wood%4)/4
            i=(j*n+k-(len(path)-1)*n)*4
            p.uvs[i:i+4 if i!=-4 else None]=[(a,lo),(a,hi),(b,hi),(b,lo)]
    top=base+(len(path)-1)*n
    p.face(list(range(top,top+n)),wood)


def build(elevation):
    rng=random.Random(2117)
    pick=rng.uniform
    limbs=Part("Grove")
    leaves=Part("Canopy")
    colors=[]
    normals=[]

    def cluster(center,radius,tint,count):
        # A loose whorl of overlapping sprays with rounded crown normals.
        spin=pick(0,TAU)
        for i in range(count):
            a=spin+2.4*i
            out=_radial(a)
            right=_radial(a+TAU/4)
            pitch=pick(.1,.74) if i%2 else pick(.84,1.57)
            along=out*cos(pitch)+UP*sin(pitch)
            width=radius*pick(.55,.89)
            root=center-out*radius*.19-UP*radius*pick(.18,.47)
            end=root+along*radius*pick(1.18,1.57)
            q=len(leaves.verts)
            card=rng.randrange(4)
            light=tint*pick(.77,1.14)
            for point,w,u,v in [(root,-1,0,0),(root,1,1,0),(end,1,1,1),(end,-1,0,1)]:
                leaves.verts.append(point+right*(w*width))
                leaves.uvs.append(((card%2+u)*.5,(card//2+v)*.5))
                normals.append((UP+out*(.8-.33*v)+right*(w*.33)).normalized())
                colors.append((*[min(1.,c*(.42+.58*v)) for c in light],1.))
            leaves.faces.append([q,q+1,q+2,q+3])
            leaves.smooth.append(True)

    def tree(x,y,h):
        # Leave a clearing for the two encampments and their guy ropes.
        if 7.35<abs(y)<11.2 and 1.5<(-x if y>0 else x)<7.35:
            return
        shrub=h<1.45
        # The root flare continues below the hillside, including between samples.
        foot=V((x,y,elevation(x,y)))
        lean=_radial(pick(0,TAU))*pick(.021,.105)
        wood=rng.choice((HIDE,HIDE,WOOD))
        yellow=pick(0,1)
        tint=V((.45+.49*yellow,.68+.13*yellow,.64-.38*yellow))*pick(.71,1.09)
        r=pick(.026,.042)*h
        if shrub:
            for j in range(6):
                d=_radial(2.4*j)*(.45 if j else .09)
                cluster(foot+h*(d+UP*pick(.16,.4)),h*pick(.44,.68),tint,5)
            return
        base=foot+lean*h*.58+UP*h*.31
        main=base+lean*h*.68+UP*h*.32
        kink=_radial(pick(0,TAU))*h*.023
        _limb(limbs,[foot-UP*.39,foot+UP*.09,foot+lean*h*.29+UP*h*.19+kink,
                     base,base.lerp(main,.44)-kink,main],
              [r*1.82,r*1.13,r*.94,r*.83,r*.65,r*.27],7,wood)
        broad=pick(.55,1.18)
        spin=pick(0,TAU)
        for k in range(7):
            f=k/6
            a=spin+2.4*k+pick(-.32,.32)
            out=_radial(a)
            side=_radial(a+TAU/4)
            origin=base.lerp(main,f)-kink*sin(f*TAU*.5)
            spread=h*broad*pick(.21,.34)*(1-.56*f)
            branch=out*spread
            top=origin+branch+UP*h*pick(.127,.244)
            elbow=origin+branch*.56+side*pick(-.28,.28)*spread+(top-origin-branch)*.39
            _limb(limbs,[origin,elbow,top.lerp(elbow,.31)+side*spread*.16,top],
                  [r*.55,r*.39,r*.19,r*.072],5,wood)
            radius=h*pick(.155,.236)
            cluster(top,radius,tint*(.66+.43*f),7)
            fork=origin.lerp(elbow,.92)
            tip=fork+side*pick(-.16,.16)*h+branch*.21+UP*h*pick(.083,.19)
            _limb(limbs,[fork,fork.lerp(tip,.61)-out*.03*h,tip],[r*.28,r*.18,r*.05],3,wood)
            cluster(tip,radius*.86,tint*(.57+.45*f),5)
        cluster(main+UP*h*.17,h*.244,tint,8)

    # Stagger the tree line around openings in the wood, with lower hedgerows
    # in the transition from grazed meadow to the denser forest on the ridge.
    for i in range(4):
        across=_radial(i*TAU/4)
        along=_radial(i*TAU/4+TAU/4)
        for j in range(12):
            depth=pick(10.3,17.85)
            patch=across*depth+along*depth*((j+pick(.22,.78))/6-1)
            for k in range(rng.randint(3,4)):
                pt=patch+_radial(pick(0,TAU))*pick(.32,2.22)
                if max(abs(pt.x),abs(pt.y))>9.33:
                    tree(pt.x,pt.y,pick(1.76,4.55))
        for j in range(9):
            patch=across*pick(9.2,12.6)+along*pick(-10.,10.)
            for k in range(rng.randint(3,6)):
                pt=patch+along*pick(-1.72,1.72)+across*pick(-.57,.57)
                tree(pt.x,pt.y,pick(.43,1.31))
    limbs.finish()
    leaves.finish()
    mesh=leaves.mesh
    layer=mesh.color_attributes.new(name="Foliage",type='FLOAT_COLOR',domain='POINT')
    layer.data.foreach_set('color',np.asarray(colors,dtype='f').ravel())
    mesh.normals_split_custom_set_from_vertices(normals)
    mesh.materials[0]=_material()
