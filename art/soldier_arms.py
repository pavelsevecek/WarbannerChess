"""Weapons in the soldier's rest pose. Distances are fractions of standing height."""
from math import cos, sin, radians, tau

from forge import V, SILVER, IRON, TRIM, HIDE, WOOD, CLOTH, FELT


def sword(p):
    """A tapered, fullered blade with a forged cross, leather grip and wheel pommel."""
    hand = V((.162, .181, .584))
    tilt, roll = radians(19), radians(-27)
    axis = V((0, sin(tilt), cos(tilt)))
    across = V((cos(roll), sin(roll)*cos(tilt), -sin(roll)*sin(tilt)))
    normal = axis.cross(across)

    def at(x, y, z):
        return hand + x*across + y*normal + z*axis

    # Two raised lands flank the shallow fuller. The groove runs out before
    # the tip, which gradually becomes a stiff diamond section.
    rows = []
    for h, w, d, groove in [
            (.049, .0163, .00245, .27), (.077, .0156, .00235, .44),
            (.177, .0138, .00196, .44), (.307, .0116, .00161, .37),
            (.355, .0108, .00155, .21), (.372, .0105, .00152, .03),
            (.415, .0093, .00138, .02), (.463, .0070, .00114, .01),
            (.497, .0046, .00091, .01), (.520, .00012, .00008, .01)]:
        land = .09 + groove*.66
        section = [(1, 0), (.84, .32), (land, 1), (0, 1-groove),
                   (-land, 1), (-.84, .32)]
        rows.append([at(s*x*w, s*y*d, h) for s in (1, -1) for x, y in section])
    # Continuous polish along the fuller and both cutting edges.
    def blade_uv(v):
        d=v-hand
        return .5+12*d.dot(across), .05+1.68*d.dot(axis)
    p.rings(rows, SILVER, smooth=False, planar=blade_uv)

    # Forge a single slightly swept quillon with octagonal section and
    # flared, bevelled tips. Its section winds around the local X axis.
    outline = [(1, .47), (.61, 1), (-.61, 1), (-1, .47),
               (-1, -.47), (-.61, -1), (.61, -1), (1, -.47)]
    arm = [(.012, .053, .0074, .0067), (.024, .055, .0058, .0046),
           (.043, .058, .0044, .004), (.055, .061, .0046, .005),
           (.064, .065, .0056, .0069), (.066, .066, .0047, .0053)]
    sections = [(-x, h, a, b) for x, h, a, b in reversed(arm)]
    sections += [(0, .052, .009, .010)] + arm
    p.rings([[at(x, a*y, h+b*z) for y, z in outline] for x, h, a, b in sections],
            SILVER, smooth=False)

    def collar(mat, a, b, radius):
        p.rod(mat, at(0, 0, a), at(0, 0, b), radius, n=12)

    collar(HIDE, -.058, .049, .0089)
    for i in range(14):
        z = -.053+i*.0068
        p.rod(HIDE, at(0, 0, z), at(0, 0, z+.005), .0089, .00975, 10)
    for z in (-.058, .039):
        collar(IRON, z, z+.007, .0102)
        collar(TRIM, z+.002, z+.0046, .0105)

    def disk(mat, a, b, r, r2):
        p.rod(mat, at(0, a, -.075), at(0, b, -.075), r, r2, 18)

    disk(IRON, -.005, .005, .020, .020)
    for s in (-1, 1):
        disk(SILVER, s*.0048, s*.0095, .020, .015)
        disk(TRIM, s*.0094, s*.0103, .013, .012)
        disk(IRON, s*.0102, s*.011, .0096, .0091)
        disk(SILVER, s*.0109, s*.0123, .0042, .003)
    collar(SILVER, -.098, -.094, .0042)


def shield(p):
    """Bowed wooden heater with rawhide binding and a pale winged device."""
    hand = V((-.162, .181, .584))
    cant = radians(17)
    right = V((cos(cant), sin(cant), 0))
    front = V((-sin(cant), cos(cant), 0))
    up = V((0, 0, 1))

    def at(x, y, z):
        return hand + x*right + y*front + z*up

    def surface(x, z, offset=0):
        return at(x, .067 - 1.42*x*x + offset, z)

    def linen(v):
        delta = v - hand
        return .5 + delta.dot(right)*3.3, .568 + delta.z*2.45

    def boards(v):
        u, w = linen(v)
        return w, u

    # Share vertices across the bowed planks. The outer surface faces +Y.
    profile = [(-.206, .002), (-.192, .021), (-.168, .048), (-.136, .074),
               (-.098, .095), (-.052, .111), (-.003, .122), (.046, .127),
               (.103, .130), (.145, .130), (.154, .127), (.160, .120)]
    divisions = 16
    perimeter = []
    for depth, mat, uv in [(0, CLOTH, linen), (-.010, WOOD, boards)]:
        for j, (z, width) in enumerate(profile):
            start = len(p.verts)
            for k in range(divisions+1):
                x = width*(2*k/divisions-1)
                p.verts.append(surface(x, z, depth))
                if j and k:
                    b = start+k
                    a = b-divisions-1
                    quad = [a-1, b-1, b, a]
                    p.face(quad if depth == 0 else quad[::-1], mat, True, uv)

    # The binding turns over the rim onto the inside instead of ending in
    # an untextured knife edge. The narrow outer lip is darkened by wear.
    perimeter.extend((w, z) for z, w in profile)
    perimeter.extend((.12-.24*k/divisions, .160) for k in range(1, divisions))
    perimeter.extend((-w, z) for z, w in reversed(profile))
    rim = [(.935, -.0106), (1.0, -.011), (1.012, -.0095),
           (1.012, .0009), (1.0, .0023), (.927, .0023), (.918, .001)]
    last = len(p.verts)
    for scale, d in rim:
        p.verts.extend(surface(x*scale, z*scale, d) for x, z in perimeter)
    n = len(perimeter)
    for i, mat in enumerate([HIDE, IRON, HIDE, IRON, HIDE, IRON]):
        for j in range(n):
            a = last+i*n+j
            b = last+i*n+(j+1)%n
            p.face([a, a+n, b+n, b], mat, False, linen)

    def rivet(x, z, radius, d):
        center = surface(x, z, d)
        normal = (front + right*(2.84*x)).normalized()
        p.rod(IRON, center-normal*.0007, center+normal*.0005, radius*1.18, n=7)
        p.rod(TRIM, center+normal*.0004, center+normal*.0021, radius, radius*.53, 7)

    for sign in (-1, 1):
        for z, width in profile[2:-1]:
            rivet(sign*width*.965, z*.965, .00205, .0023)
    for i in range(-2, 3):
        rivet(.045*i, .154, .00205, .0023)

    # Heraldic wings are laid into the same curve as the ground cloth.
    # Vertical slices keep the paint flush even at the rolled edges.
    def inlay(sign, strips, mat=FELT, offset=.00085):
        for x, lo, hi in strips:
            p.verts.extend([surface(sign*x, lo, offset), surface(sign*x, hi, offset)])
        base = len(p.verts)-2*len(strips)
        for i in range(len(strips)-1):
            a = base+2*i
            q = [a, a+1, a+3, a+2]
            p.face(q if sign>0 else q[::-1], mat, True, linen)

    for s in (-1, 1):
        inlay(s, [(0, -.028, .021), (.026, -.013, .064), (.051, .019, .087),
                  (.078, .046, .1), (.098, .071, .112), (.111, .117, .118)])
        for i in range(3):
            x = .102-.011*i
            z = .067-.044*i
            inlay(s, [(.012, z-.111+.027*i, z-.084+.028*i),
                      (.038, z-.091+.016*i, z-.051+.016*i),
                      (x-.018, z-.045, z-.022), (x, z-.003, z)])
        inlay(s, [(0, -.152, .007), (.012, -.11, -.006), (.021, -.074, -.04)])
        # Worn flecks and cuts run across the ivory and expose the dye.
        for x, z, span in [(.075, .073, .017), (.061, .041, .011),
                           (.028, -.018, .017), (.049, .057, .006)]:
            z += .008*s
            inlay(s, [(x, z, z+.001), (x+span*.4, z+.004, z+.008),
                      (x+span, z+.013, z+.0135)], CLOTH, .00155)

    # Dished reinforcement above the hand. Rivets pass through the wood.
    def boss(mat, d, d2, r, r2):
        p.rod(mat, surface(0, .003, d), surface(0, .003, d2), r, r2, 24)

    boss(IRON, -.003, .0026, .038, .037)
    boss(TRIM, .0026, .0032, .036, .034)
    boss(IRON, .0032, .004, .033, .031)
    boss(SILVER, .004, .01, .026, .023)
    boss(SILVER, .01, .016, .023, .016)
    boss(SILVER, .016, .019, .016, .006)
    for i in range(6):
        angle = tau*i/6
        x = cos(angle)*.031
        rivet(x, .003+sin(angle)*.031, .002, .004+1.42*x*x)

    # Back face: split lines between the vertical planks and an iron bow
    # handle. Broad leather mounting tabs wrap over its ends.
    for x in (-.094, -.047, 0, .047, .094):
        bottom = -.196 if x == 0 else (-.162 if abs(x)<.06 else -.094)
        p.rod(HIDE, surface(x, bottom, -.0098), surface(x, .148, -.0098), .0009, n=5)
    p.rod(HIDE, at(0, 0, -.059), at(0, 0, .059), .009, n=12)
    for s in (-1, 1):
        p.rod(IRON, at(0, 0, .051*s), at(0, 0, .061*s), .010, n=10)
        p.rod(IRON, at(0, 0, .054*s), at(0, .054, .074*s), .007, .009, 8)
        p.box(HIDE, at(0, .053, .074*s), (.038, .009, .058),
              bevel=.002, rot=(0, 0, 17))
        for z in (.054, .094):
            p.rod(TRIM, at(0, .046, z*s), at(0, .051, z*s), .003, .0045, 8)
