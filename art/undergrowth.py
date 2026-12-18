"""Wind-bent fescue, dock leaves, timothy and small meadow flowers.

All dimensions are in board squares. The second glTF UV component is the
distance up the stem, shared by the grains and petals at each attachment.
"""
from math import sin, cos, tau
from random import Random

import bpy
import numpy as np


def linear(rgb):
    return tuple(((c/255+.055)/1.055)**2.4 for c in bytes.fromhex(rgb))


GREENS=[linear(c) for c in ("64743b","71803c","485b32","83863f","647237","727134")]
DRY=[linear(c) for c in ("a08c4a","b3a161","928152","897943")]
LEAVES=[linear(c) for c in ("466331","577433","667d37","435734")]
HUSK=linear("bea062")
PETALS=[linear(c) for c in ("ece3bb","ddaa3c","b5a4ae")]


class Meadow:
    """Batch open leaf ribbons with one shared vertex color per point."""

    def __init__(self):
        self.verts=[]
        self.faces=[]
        self.colors=[]
        self.uv=[]
        self.rng=Random(3714)

    def point(self,x,y,z,u,v,color,k=1.):
        self.verts.append((x,y,z))
        self.colors.append((k*color[0],k*color[1],k*color[2],1.))
        self.uv.append((u,1-v))

    def tuft(self,x,y,z,length,age):
        r=self.rng
        rand=r.uniform
        base=r.choice(DRY if r.random()<age else GREENS)
        turn=rand(0,tau)
        scale=rand(.68,1.18)
        for i in range(r.randint(4,8)):
            # Offset emergence points within a tussock. Successive leaves
            # twist away from the prevailing westerly as they uncurl.
            a=turn+i*2.4+rand(-.56,.56)
            dx,dy=cos(a),sin(a)
            lean=rand(.18,1.11)
            h=length*rand(.63,1.13)
            reach=h*lean
            h*=1.-.34*lean**2
            w=rand(.0023,.0051)*(.82+2*length)
            bx=x+dx*reach*.18
            by=y+dy*reach*.18
            tx=bx+dx*reach+h*.14
            ty=by+dy*reach
            color=base if r.random()>.23 else r.choice(DRY if r.random()<age+.04 else GREENS)
            k=scale*rand(.74,1.24)
            n=len(self.verts)
            self.point(bx+dy*w,by-dx*w,z,0,0,color,k*.19)
            self.point(bx-dy*w,by+dx*w,z,1,0,color,k*.27)
            if r.random()<.51:
                self.point(tx,ty,z+h,.5,1,color,k*1.49)
                self.faces.append((n,n+1,n+2))
            else:
                mx=bx+.27*(tx-bx)
                my=by+.27*(ty-by)
                twist=a+rand(-.47,.47)
                wx,wy=w*.68*sin(twist),-w*.68*cos(twist)
                self.point(mx+wx,my+wy,z+h*.66,0,.56,color,k*.86)
                self.point(mx-wx,my-wy,z+h*.66,1,.56,color,k*1.12)
                self.point(tx,ty,z+h,.5,1,color,k*rand(1.13,1.78))
                self.faces.extend(((n,n+1,n+3,n+2),(n+2,n+3,n+4)))

    def rosette(self,x,y,z,size):
        # Spring leaves splay out from a basal crown. The pale, folded
        # midrib runs through the widest part of each dark leaf.
        rand=self.rng.uniform
        color=self.rng.choice(LEAVES)
        start=rand(0,tau)
        for i in range(self.rng.randint(5,8)):
            a=start+2.4*i+rand(-.24,.24)
            dx,dy=cos(a),sin(a)
            reach=size*rand(.41,1.)
            lift=size*rand(.41,.87)
            w=size*rand(.106,.223)
            n=len(self.verts)
            self.point(x,y,z,.5,0,color,.27)
            for t,b,h in [(.57,.86,.88),(.87,.65,1.)]:
                for u in (-1,0,1):
                    bend=t*reach
                    self.point(x+bend*dx-u*b*w*dy,y+bend*dy+u*b*w*dx,
                               z+lift*h-abs(u)*w*.35,.5+.5*u,t,color,1.27 if not u else .79)
            self.point(x+dx*reach,y+dy*reach,z+lift*.91,.5,1,color,1.03)
            self.faces.extend(((n,n+2,n+1),(n,n+3,n+2),(n+1,n+2,n+5,n+4),
                               (n+2,n+3,n+6,n+5),(n+4,n+5,n+7),(n+5,n+6,n+7)))

    def inflorescence(self,x,y,z,height,petals=None):
        # Grains grow in alternating ranks on a slender arched stem.
        rand=self.rng.uniform
        a=rand(0,tau)
        dx,dy=cos(a),sin(a)
        bend=height*rand(.04,.28)
        def pos(t):
            return x+t*t*(dx*bend+.12*height),y+t*t*dy*bend,z+t*height
        n=len(self.verts)
        for t in (0.,.52,1.):
            bx,by,bz=pos(t)
            w=.0021-.00124*t
            for u in (-1,1):
                self.point(bx+u*w*dy,by-u*w*dx,bz,.5+.5*u,t,HUSK,.14+.72*t)
        self.faces.extend(((n,n+1,n+3,n+2),(n+2,n+3,n+5,n+4)))
        if petals:
            bx,by,bz=pos(1.)
            for i in range(6):
                b=a+tau*i/6
                tx,ty=.017*cos(b),.017*sin(b)
                n=len(self.verts)
                self.point(bx,by,bz,.5,.97,HUSK)
                self.point(bx+tx+.39*ty,by+ty-.39*tx,bz+.004,0,1,petals)
                self.point(bx+tx-.39*ty,by+ty+.39*tx,bz+.005,1,1,petals)
                self.faces.append((n,n+1,n+2))
        else:
            for i in range(7):
                t=.715+i*.032
                b=a+i*2.4
                wx,wy=cos(b)*.008,sin(b)*.008
                bx,by,bz=pos(t)
                tx,ty,tz=pos(t+.104)
                n=len(self.verts)
                self.point(bx,by,bz,.5,t,HUSK,.53)
                self.point(tx+wx,ty+wy,tz,1,t+.104,HUSK,1.32)
                self.point(bx+.73*wx+.42*wy,by+.73*wy-.42*wx,bz+height*.032,0,t+.032,HUSK,.84)
                self.faces.append((n,n+1,n+2))

    def finish(self,name="Meadow",atlas=None):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts,[],self.faces,shade_flat=False)
        mesh.update()
        color=mesh.color_attributes.new(name="Leaf",type='FLOAT_COLOR',domain='POINT')
        color.data.foreach_set("color",np.asarray(self.colors,dtype='f').ravel())
        uv=mesh.uv_layers.new(name="Stems")
        indices=np.empty(len(mesh.loops),dtype='i')
        mesh.loops.foreach_get("vertex_index",indices)
        uv.data.foreach_set("uv",np.asarray(self.uv,dtype='f')[indices].ravel())
        mat=bpy.data.materials.new("Meadow • grass and wildflowers" if name=="Meadow" else name)
        mat.use_nodes=True
        tree=mat.node_tree
        leaf=tree.nodes.new("ShaderNodeVertexColor")
        leaf.layer_name=color.name
        leaf.location=(-515,325)
        surface=tree.nodes.get("Principled BSDF")
        surface.inputs["Roughness"].default_value=.87
        tree.links.new(leaf.outputs["Color"],surface.inputs["Base Color"])
        if atlas:
            # Match the game's cutout material in the editable scene. Vertex
            # alpha distinguishes leafy sprays from opaque bark or flowers.
            tex=tree.nodes.new("ShaderNodeTexImage")
            tex.image=atlas
            tex.location=(-800,-280)
            mask=tree.nodes.new("ShaderNodeMath")
            mask.operation='GREATER_THAN'
            mask.inputs[1].default_value=.5
            mask.location=(-515,25)
            mix=tree.nodes.new("ShaderNodeMixRGB")
            mix.location=(-300,185)
            mix.inputs[2].default_value=(1,1,1,1)
            tint=tree.nodes.new("ShaderNodeMixRGB")
            tint.blend_type='MULTIPLY'
            tint.inputs[0].default_value=1.
            tint.location=(-98,324)
            alpha=tree.nodes.new("ShaderNodeMath")
            alpha.operation='MAXIMUM'
            alpha.location=(-195,-235)
            link=tree.links.new
            link(leaf.outputs["Alpha"],mask.inputs[0])
            link(mask.outputs[0],alpha.inputs[0])
            link(tex.outputs["Alpha"],alpha.inputs[1])
            link(alpha.outputs[0],surface.inputs["Alpha"])
            link(mask.outputs[0],mix.inputs[0])
            link(tex.outputs["Color"],mix.inputs[1])
            link(leaf.outputs["Color"],tint.inputs[1])
            link(mix.outputs[0],tint.inputs[2])
            link(tint.outputs[0],surface.inputs["Base Color"])
        mesh.materials.append(mat)
        obj=bpy.data.objects.new(name,mesh)
        bpy.context.collection.objects.link(obj)


def build(elevation,coverage):
    grass=Meadow()
    r=grass.rng
    rand=r.uniform
    for i in range(-9,9):
        for j in range(-9,9):
            inside=-4<=i<4 and -4<=j<4
            for _ in range(153 if inside else 77):
                x,y=i+r.random(),j+r.random()
                edge=max(abs(x),abs(y))
                if edge>8.7 or 4.<edge<4.31:
                    continue
                # Coherent, interleaved patches of short turf, taller
                # meadow grass and sun-bleached clumps on the open slopes.
                patch=.5+.28*sin(7.3*x+3.12*y+sin(y*13))+.22*cos(8.2*y-3*x)
                cover=coverage(x,y)
                density=(.091+.909*cover)*(.34+.84*patch)
                if inside:
                    if (x%1-.5)**2+(y%1-.5)**2<.019:
                        density*=.28
                else:
                    density*=min(1.,(8.7-edge)*.59)
                if r.random()>density:
                    continue
                warmth=.5+.32*sin(x*1.7-y*3.4+sin(y*5))+.18*cos(4.12*x+2.91*y)
                age=.035+.4*warmth**3+.24*(1-cover)
                if inside:
                    z=elevation(x,y)-.005
                    height=rand(.026,.047)*(.84+.52*patch)*(.81+.19*cover)
                else:
                    z=elevation(x,y)-.013
                    height=rand(.085,.182)*(.73+.55*patch)*(.64+.36*cover)
                if r.random()<.048 and cover>.48:
                    grass.rosette(x,y,z,height*1.14)
                else:
                    grass.tuft(x,y,z,height,age)
                if not inside and cover>.62 and r.random()<.036:
                    petals=r.choice(PETALS) if r.random()<.23 else None
                    for _ in range(r.randint(3,6)):
                        a,b=x+rand(-.083,.083),y+rand(-.083,.083)
                        lift=height*rand(1.05,1.53)+(.017 if petals else .051)
                        grass.inflorescence(a,b,elevation(a,b)-.011,lift,petals)
    grass.finish()
