"""Flowering mountain cherries for the temple grounds."""
from math import cos, sin, tau
from random import Random

import bpy
import numpy as np
from forge import OUT, V
from undergrowth import Meadow, linear

UP=V((0,0,1))
BARK=[linear(c) for c in ("382730","4c3033","603c38","704940")]
ROSE=[linear(c) for c in ("eb799f","ffaec6","ffc0d4","ffd1de","ffe5e8","fff0ed")]
LEAVES=[linear(c) for c in ("918236","846039")]


def blossoms():
    """Paint four sprays with crooked stems, bronze leaves and five-petalled flowers."""
    rng=Random(715)
    rand=rng.uniform
    size=512
    atlas=np.zeros((2*size,2*size,4),dtype='f')
    for index in range(4):
        u,v=(index%2)*size,(index//2)*size
        tile=atlas[v:v+size,u:u+size]

        def dab(x,y,r,angle,width=0,twig=False):
            left,right=max(5,int(x-r-2)),min(size-5,int(x+r+3))
            low,high=max(5,int(y-r-2)),min(size-5,int(y+r+3))
            if left>=right or low>=high:
                return
            py,px=np.ogrid[low:high,left:right]
            dx,dy=px-x,py-y
            if width:
                along=(dx*cos(angle)+dy*sin(angle))/r
                across=(dy*cos(angle)-dx*sin(angle))/width
                if twig:
                    d=np.maximum(abs(along),abs(across)+.21*along)
                    color=np.asarray(BARK[2])
                else:
                    d=abs(across)+along**2+.054*np.sin(along*31)
                    light=.87+.23*along+.19*np.sign(across)
                    color=light[:,:,None]*rng.choice(LEAVES)
                alpha=np.clip(.5+(1-d)*width,0,1)
            else:
                # Notched petal tips, rose folds and a ring of pollen.
                theta=5*(np.arctan2(dy,dx)-angle)
                t=np.hypot(dx,dy)/r
                edge=.77+.21*np.cos(theta)-.105*np.exp(-32*(1-np.cos(theta)))
                alpha=np.clip(.5+(edge-t)*r,0,1)
                light=.68+.32*t+.072*np.sin(theta)
                color=light[:,:,None]*rng.choice(ROSE)
                color[t<.27]=linear("bf3e62")
                color[(t<.19)|((t<.31)&(np.cos(theta*2)>.71))]=linear("ffd67a")
            patch=tile[low:high,left:right]
            patch[:,:,:3]+=alpha[:,:,None]*(color-patch[:,:,:3])
            patch[:,:,3]=np.maximum(patch[:,:,3],alpha)

        def stem(a,b,w):
            dab((a.real+b.real)/2,(a.imag+b.imag)/2,abs(b-a)*.55,np.angle(b-a),w,True)

        buds=[]
        bend=rand(-43,43)
        root=256+5j
        for i in range(1,15):
            t=i/14
            tip=256+bend*t*t+rand(-9,9)+(5+426*t)*1j
            stem(root,tip,5.6-4*t)
            root=tip
            reach=rand(135,201)*(1-.65*t**3)*(-1 if i%2 else 1)
            rise=rand(38,104)-t*26
            fork=tip
            for k in range(1,6):
                f=k/5
                end=tip+reach*f+(rise*f*f+rand(-11,11))*1j
                stem(fork,end,3.3-1.8*f)
                fork=end
                bud=end+complex(rand(-29,29),rand(-19,39))
                stem(end,bud,1.4)
                buds.append(bud)
                for j in range(3):
                    a=rand(0,tau)
                    dab(bud.real+19*cos(a),bud.imag+19*sin(a),rand(17,26),a,rand(4,8))
        rng.shuffle(buds)
        for bud in buds:
            for j in range(rng.randint(5,10) if index!=3 else 4):
                a=rand(0,tau)
                d=rand(2,37)
                dab(bud.real+d*cos(a),bud.imag+d*sin(a),rand(10,19),a)

    image=bpy.data.images.new("blossoms",width=size*2,height=size*2,alpha=True)
    image.pixels.foreach_set(atlas.ravel())
    image.filepath_raw=str(OUT/'blossoms.png')
    image.file_format='PNG'
    image.save()
    image.filepath="//../assets/blossoms.png"
    return image


def radial(a):
    return V((cos(a),sin(a),0))


def limb(p,path,radii,n):
    # Transport the ridges of the bark around each bend in the wood.
    rand=p.rng.uniform
    flutes=[(rand(.86,1.13),p.rng.choice(BARK)) for _ in range(n)]
    for j,(center,r) in enumerate(zip(path,radii)):
        axis=(path[min(j+1,len(path)-1)]-path[max(j-1,0)]).normalized()
        u=(u-axis*u.dot(axis)).normalized() if j else axis.orthogonal().normalized()
        v=axis.cross(u)
        start=len(p.verts)
        for i,(scale,bark) in enumerate(flutes):
            a=tau*i/n+.14*j
            point=center+(u*cos(a)+v*sin(a))*r*scale*rand(.93,1.07)
            p.point(*point,i/n,j,bark,rand(.81,1.12))
            p.normals.append((0,0,0))
            if j:
                a,b=start+i,start+(i+1)%n
                p.faces.append((a-n,b-n,b,a))


def spray(p,base,center,r):
    # Fine three-dimensional forks carry loose whorls of painted branchlets.
    rand=p.rng.uniform
    pink=rand(.81,1.)
    spin=rand(0,tau)
    for i in range(9):
        out=radial(spin+2.4*i)
        side=out.cross(UP)
        root=center
        if i%2:
            origin=base.lerp(center,rand(.22,.72))
            root=origin+out*r*rand(.38,.77)+UP*r*rand(.06,.48)
            elbow=origin.lerp(root,.61)+side*r*rand(-.19,.19)-UP*.012
            limb(p,[origin,elbow,root],[.0042,.0023,.0009],3)
        pitch=rand(-.19,.74) if i%2 else rand(.57,1.55)
        along=out*cos(pitch)+UP*sin(pitch)
        length=r*rand(.97,1.57)
        width=r*rand(.52,.89)
        # Roll and bow each spray so that no view sees a flat row of blooms.
        normal=side.cross(along)
        roll=rand(-.86,.86)
        lateral=side*cos(roll)+normal*sin(roll)
        crown=normal*cos(roll)-side*sin(roll)
        tile=p.rng.randrange(4)
        light=rand(.74,1.) if i%2 else rand(.85,1.)
        for v in (0.,.5,1.):
            for w in (-1,0,1):
                point=root+along*length*v+lateral*w*width+crown*r*(.49*v*(1.-v)-.21*w*w)
                # Meadow flips V. The stem begins at the bottom of each tile.
                p.point(*point,(tile%2+.5+.49*w)/2,1-(tile//2+.01+.98*v)/2,
                        (1.,pink,.36+.64*pink),light*(.55+.45*v))
                p.colors[-1]=(*p.colors[-1][:3],.25)
                p.normals.append((UP+out*(.83-.44*v)+side*w*.47).normalized())
                if v and w!=-1:
                    k=len(p.verts)-1
                    p.faces.append((k-4,k-3,k,k-1))


def tree(name,x,y,h,seed,atlas):
    p=Meadow()
    p.normals=[]
    p.rng=Random(seed)
    rand=p.rng.uniform
    spin=rand(0,tau)
    lean=radial(spin)
    across=UP.cross(lean)
    # A flared foot, low crook and a second bend above the first forks.
    trunk=[lean*d+across*rand(-.018,.018)+UP*z for z,d in
           ((-.02,0),(.06,.009),(.18,.061),(.28,.055),(.38,-.006),
            (.49,-.026),(.62,.036),(.75,.044),(.91,.001))]
    limb(p,trunk,[.057,.041,.031,.03,.026,.022,.017,.01,.003],10)
    for i in range(5):
        direction=radial(spin+tau*i/5+rand(-.35,.35))
        limb(p,[trunk[1],direction*.056+UP*.021,direction*rand(.1,.16)-UP*.013],
             [.025,.018,.004],5)

    # Stagger the forks around the trunk. Lower boughs reach sideways before
    # turning up, while the short leaders stand almost upright at the crown.
    for i in range(8):
        a=spin+i*2.4+rand(-.29,.29)
        out=radial(a)
        side=UP.cross(out)
        if i<7:
            root=trunk[3+i//2]
            tip=out*(rand(.26,.31)-.0038*i*i)+UP*(.52+.055*i+rand(-.044,.044))
            bend=side*rand(-.075,.075)
            fork=root.lerp(tip,.65)+bend-UP*.054
            path=[root,root.lerp(fork,.43)+UP*.034,fork,
                  fork.lerp(tip,.63)-UP*.03-bend*.33,tip]
            limb(p,path,[.019-.001*i,.014,.01,.006,.002],6)
        else:
            fork,tip=trunk[-2:]
        spray(p,path[-2] if i<7 else fork,tip,rand(.105,.135))
        for s in (-1,1):
            end=tip+side*s*rand(.097,.153)-out*rand(.013,.109)+UP*rand(-.084,.036)
            crotch=fork.lerp(end,.62)+out*rand(-.04,.04)-UP*.024
            limb(p,[fork,crotch,end],[.008,.005,.0015],4)
            spray(p,crotch,end,rand(.081,.115))

    scale=h/max(z for _,_,z in p.verts)
    p.verts=[(x+u*scale,y+v*scale,z*scale) for u,v,z in p.verts]
    p.finish(name,atlas)
    bpy.data.meshes[name].normals_split_custom_set_from_vertices(p.normals)
