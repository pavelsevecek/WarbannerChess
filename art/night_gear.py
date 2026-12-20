"""Shared night equipment. Each mesh is local to the joint that wears it."""
from math import cos, sin
import bpy
import soldier, eastern, vikings, romans, celts
from forge import GOLD, HIDE, IRON, TRIM, VOID, WOOD, TAU
from soldier import SoldierPart, armor_material, tube


def bare_arms():
    # The day meshes batch shields into the glove or the rider's bracer.
    # Use the same sculptors and pivots, stopping before the shield is added.
    glove=SoldierPart("Gauntlet",(-.162,.15,.582))
    soldier.gauntlet(glove,-1)
    glove.finish()
    upper=SoldierPart("Joint_Shoulder",(-.117,0,.795))
    hand=SoldierPart("Joint_Wrist",glove.pivot)
    for i,kit in enumerate([soldier,eastern,vikings,romans,celts]):
        name="knights" if kit==soldier else kit.__name__
        fore=SoldierPart(name+"_bracer",(-.155,.012,.617))
        kit.arm(upper,fore,hand,-1)
        fore.finish()
        fore.obj.location.x+=i*.15
    for part in (upper,hand):
        bpy.data.objects.remove(part.obj,do_unlink=True)


def torch():
    p=SoldierPart("Torch")
    p.rod(WOOD,(0,0,-.114),(0,0,.279),.012,.015)
    p.rod(HIDE,(0,0,-.056),(0,0,.056),.015)
    for z in (-.115,-.058,.053,.218,.249):
        p.rod(TRIM,(0,0,z),(0,0,z+.008),.017)
    p.loft(IRON,[(.226,.016,.016),(.26,.019,.019),(.282,.039,.039),(.29,.04,.04)])
    # Pitch-soaked wick held in a flared, pierced iron basket.
    p.loft(VOID,[(.285,.034,.034),(.322,.041,.041),(.342,.031,.031)],12)
    for i in range(8):
        a=TAU*i/8
        p.box(IRON,(.042*cos(a),.042*sin(a),.313),(.006,.012,.057),.001,(0,8,i*45))
    for z,r in [(.28,.041),(.324,.048)]:
        p.rod(TRIM,(0,0,z),(0,0,z+.009),r,r+.001,16)
    p.finish()


def lantern():
    # Six panes between slender ribs, a vented cap and a hanging loop.
    p=SoldierPart("Lantern")
    p.loft(IRON,[(-.077,.047,.047),(-.069,.055,.055),(-.05,.046,.046)],12)
    for z in (-.055,.047):
        p.rod(GOLD,(0,0,z),(0,0,z+.008),.055,n=12)
    for i in range(6):
        a=TAU*i/6
        x,y=.047*cos(a),.047*sin(a)
        p.rod(TRIM,(x,y,-.05),(x,y,.05),.005,n=6)
    p.loft(TRIM,[(.054,.062,.062),(.059,.062,.062),(.079,.022,.022)],12,smooth=False)
    p.rod(IRON,(0,0,.077),(0,0,.087),.017)
    tube(p,GOLD,[(.014*cos(i*TAU/16),0,.098+.014*sin(i*TAU/16)) for i in range(16)],.003,closed=True)
    p.finish()
    glass=SoldierPart("Panes")
    glass.loft(GOLD,[(-.048,.046,.046),(.048,.046,.046)],6,smooth=False)
    glass.finish()
    p.obj.location.x=glass.obj.location.x=.23


def build():
    armor_material()
    bare_arms()
    torch()
    lantern()
