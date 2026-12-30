"""Light aircraft, modelled in metres from nose stations.
Blender -b -P tools/build_light_aircraft.py -- citationm2
See models/blender/README.md for the reference log and limits of the rigs.
"""

import sys
from pathlib import Path
from math import sin, cos, pi, tau, radians as rad, sqrt, asin
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_dreamlifter_blender as d
from build_dreamlifter_blender import mesh, joint, c, tr, grid_faces, extrude
from light_specs import TYPES, LINES

from build_bizjets import JETS
MODEL = sys.argv[-1]
ID = "citationxls" if MODEL=="citation" else MODEL
if ID in JETS:
    raise ValueError(f"Rebuild with tools/build_bizjets.py -- {ID}")
if ID in ('da50','m700','tbm910','tbm960','denali','pc12pro'):
    raise ValueError(f"Rebuild with tools/build_tourers.py -- {ID}")
a = TYPES[ID]
lines=LINES.get(ID)
TBM=ID in ('tbm910','tbm960')
L, B, H = a.size
TIP = B / 2
W, R, Z = a.body
N, base, track, tyre = a.gear
M = N + base
JET = bool(a.turbine)
CJ = ID in ("cj1","cj2","cj3","cj4")
SMALL = CJ or ID in ("citationm2", "citationcj3", "citationcj4")
SPLIT = SMALL or ID == "citationxls"
TRI = ID in ('f900lx','f8x')
FALCON = ID.startswith('f') and ID!='f10x'
SMALL = SMALL or ID in ('pc24','hondajet','phenom100ex','phenom300ev')
PA = ID in ("m350","m500","m700","tbm910","tbm960")
TURBOPROP = ID in ("m500","m700","tbm910","tbm960","pc12pro","denali")
PILOT = ID == "pilot100i"
BON = ID == "bonanza"
XL = ID == "citationxls"
XJET = ID in ("c750","c750p")
LONG = ID == "citationlong"
WIDE = JET and not (XL or SMALL)
TWIN_MAIN = WIDE or ID == 'pc24'
UNSEAT = 1 / 6  # Longitude: push the plug inside before guiding it upwards.
FIXED = PILOT
# Later Citation variants, PA-46 and the Bonanza were still using a
# sealed lower wing and a shallow painted nose recess.
POCKET = not FIXED and (JET or BON or PA)
SIDES = ((1, "L"), (-1, "R"))
X = lambda s: L / 2 - s
c.SCALE = 12 / L
bpy.ops.wm.read_factory_settings(use_empty=True)
for key, rgb in dict(
    white=(0.928, 0.957, 0.982),
    control=(0.841, 0.9, 0.942),
    glass=(0.024, 0.078, 0.116),
    mask=(0.018, 0.038, 0.059),
    trim=(0.32, 0.39, 0.44),
    dark=(0.036, 0.05, 0.07),
    steel=(0.56, 0.62, 0.68),
    red=(0.9, 0.07, 0.045),
    green=(0.03, 0.88, 0.39),
    blue=a.color,
    gold=(0.77, 0.49, 0.19),
    rubber=(0.021, 0.025, 0.032),
).items():
    d.M[key] = c.material(key, rgb, 0.54 if key == "steel" else 0)


def rod(name, p, q, r, mat, part, j=None):
    return c.rod(name, p, q, r, d.M[mat], part, j, 16)


def surface(name, rows, mat, part, j=None, closed=False):
    return mesh(name, sum(rows, []), grid_faces(len(rows), len(rows[0]), closed, closed), mat, part, j)


def rail(name, pts, r, mat, part, j=None):
    for p, q in zip(pts, pts[1:]):
        rod(name, p, q, r, mat, part, j)


def smooth(f):
    return f * f * (3 - 2 * f)


def lerp(a, b, t):
    return a + (b - a) * t


def span(a, b, n):
    return [lerp(a, b, i / n) for i in range(n + 1)]


def power(f, k):
    return abs(f) ** k * (1 if f >= 0 else -1)


def arc(u):
    return 0.5 - 0.5 * cos(pi * u)


def ell(name, p, scale, mat, part, j=None):
    return surface(
        name,
        [
            [
                (
                    p[0] + scale[0] * sin(t),
                    p[1] + scale[1] * cos(t) * cos(u),
                    p[2] + scale[2] * cos(t) * sin(u),
                )
                for u in span(0, tau, 20)[:-1]
            ]
            for t in span(-1.545, 1.545, 20)
        ],
        mat,
        part,
        j,
        True,
    )


# Vertical and transverse laws are independent. In particular the cockpit
# crown climbs much later than the cheeks. The empennage has a raised keel.
nose, roof, _, tail, finish, up = a.profile
start = 0 if JET else a.prop[1]


def section(s):
    u = min(1, max(0, (s - start) / (nose - start)))
    f = min(1, max(0, (s - tail) / (finish - tail)))
    p = min(1, max(0, (s - nose) / (roof - nose)))
    if lines and JET:
        # Keep the cheeks round, but let the radome slope up to the
        # bottom of the windscreen instead of the previous flat shelf.
        w=(u*(2-u))**(.536+(lines.bow-.536)*smooth(min(1,u*2.21)))
        taper=.67 if ID=='hondajet' else .47 if FALCON else .54
        cheek=taper*u+(1-taper)*w+.085*sqrt(u)*(1-u)**3
        rise=lines.nose_z+(lines.brow-lines.nose_z)*cheek
        rise+=(1-lines.brow)*(p+p*(1-p)*(1.1*p-.032))
        low=lines.nose_z-(1+lines.nose_z)*(w*.82+.18*smooth(u))
    elif JET:
        w = (u * (2 - u)) ** 0.61
        rise = -0.363 + 0.713 * w + 0.65 * (0.52 * p + 0.48 * smooth(p))
        if ID == 'hondajet':
            # Shallow dolphin nose; continue rising into the base of the glass.
            rise=-.363+.705*u**.69+.658*(.81*p+.19*smooth(p))
        low = -0.363 - 0.637 * w
    else:
        w = 0.66 + 0.34 * sin(u * pi / 2)
        rise = (0.18 if PA else 0.31) + (0.16 if PA else 0.083) * u
        rise += (1 - rise) * smooth(p)
        low = -0.60 - 0.4 * sin(pi * u * 0.5)
        if TURBOPROP:
            w *= 0.87 + 0.13 * u
        if BON:
            w *= 0.92 + 0.08 * u
        if lines:
            # Match spinner, cabin height and windscreen shoulder.
            inlet=.577 if ID=='da50' else .522 if TBM else .63 if ID=='m700' else .498
            w=inlet+(1-inlet)*(u*(2-u))**lines.bow
            rise=lines.brow-(.153 if TBM else .115)*(1-u)**1.16
            rise+=(1-lines.brow)*(p+.91*p*(1-p)*(2*p-1))
            low=-.617-.383*sin(pi*u*.5)
    if f and lines:
        # Smooth radius derivative at the start of the aft cone.
        w=1-.952*f**lines.taper
        rise=1-(1-up)*f**(lines.taper+.276)
        low=-1+(up+.87)*(.61*f**1.285+.39*smooth(f))
    elif f:
        w = 1 - 0.952 * f ** (1.07 if PA else 1.318)
        rise = 1 - (1 - up) * f ** (1.19 if PA else 1.78)
        low = -1 + (up + 0.87) * (0.8 * f + 0.2 * smooth(f) if PA else smooth(f))
    return max(0.012, W * w), Z + R * (rise + low) * 0.5, max(0.012, R * (rise - low) * 0.5)


def point(s, t, side=1, offset=0):
    w, z, h = section(s)
    k = lines.section if lines else 0.947 if SMALL else 0.911 if JET else 0.757 if PA else 0.726
    return Vector((X(s), side * (w + offset) * power(cos(t), k), z + (h + offset) * power(sin(t), k)))


def band(label, s0, s1, lo, hi, side, mat, part, j=None, off=0.003, n=9, m=8):
    return surface(
        label, [[point(s, t, side, off) for t in span(lo, hi, m)] for s in span(s0, s1, n)], mat, part, j
    )


def citation_pane(u,v,front):
    # Use a shared sill and top rail at the post. A fixed skin angle would
    # bow the side windows downward over the rising cockpit shoulder.
    a0,post,_,top,_,aft=a.glass
    jamb=lerp(post+.02,top,v)
    z=Z+R*lerp(.126,.605 if ID=='cj4' else .581,v)
    if front:
        center=lerp(a0-.058,roof-.595,v)
        _,axis,h=section(center)
        s=lerp(center,jamb,u*u)
        z=lerp(axis+h-.00041,z,u*u)
    else:
        s=lerp(jamb+.055,aft-lines.pillar*v,u)
        z+=R*u*lerp(-.012,.016,v)
    _,axis,h=section(s)
    return s,asin(power(max(-.99998,min(.99998,(z-axis)/h)),1/lines.section))


def panel(label, outline, side, part, j=None, mat="glass", off=0.019):
    # Round each corner on the parametric skin, then interpolate across the
    # panel so glazing does not sink below the curved cabin.
    if XJET and part=='windshield':
        # 750: low sill, swept windscreen post, small aft quarter light.
        outline=([(1.638,1.544),(1.901,.764),(2.276,.328),(2.742,.681),(2.547,1.546)] if label.startswith("Windshield")
            else [(2.314,.301),(2.786,.678),(3.143,.61),(3.156,.225)] if label.startswith("Cockpit")
            else [(3.197,.221),(3.186,.603),(3.483,.559),(3.56,.215)])
    cj_pane=CJ and part=="windshield"
    if cj_pane:
        outline=[(0,0),(1,0),(1,1),(0,1)]
    mid = sum((Vector(v) for v in outline), Vector((0.0, 0.0))) / len(outline)
    loop = []
    for i, pt in enumerate(outline):
        p = Vector(pt)
        radius=.199 if lines and ID in ('da50','hondajet','phenom100ex','phenom300ev') else .115
        q = p.lerp(Vector(outline[i - 1]), radius)
        r = p.lerp(Vector(outline[(i + 1) % len(outline)]), radius)
        loop += [q.lerp(p, t).lerp(p.lerp(r, t), t) for t in [0, 0.25, 0.5, 0.75, 1]]
        loop += [
            p.lerp(Vector(outline[(i + 1) % len(outline)]), t)
            for t in [0.22, 0.34, 0.46, 0.58, 0.69, 0.8]
        ]

    if lines and len(outline)>10:
        loop=list(map(Vector,outline))

    def patch(suf, rings, m):
        if lines:
            # A real fan closes the pane without a tiny open ring of almost
            # coincident vertices, which collapsed under uint16 quantisation.
            fill=not suf
            rim=rings[:-1] if fill else rings
            for inward in ([False,True] if j else [False]):
                def at(v, h):
                    if cj_pane:
                        v=citation_pane(*v,label.startswith("Windshield"))
                    return point(*v,side,-h-.006 if inward else h)
                edge=list(reversed(loop)) if inward else loop
                verts=[at(mid.lerp(v,k),h) for k,h in rim for v in edge]
                faces=grid_faces(len(rim),len(edge),True,False)
                if fill:
                    end=len(verts)
                    verts.append(at(mid,rings[-1][1]))
                    for n in range(len(edge)):
                        faces.append((end-len(edge)+n,end-len(edge)+(n+1)%len(edge),end))
                mesh(label+(' inside' if inward else '')+suf,verts,faces,m,part,j)
            return
        rows = [[point(*mid.lerp(v, k), side, h) for v in loop] for k, h in rings]
        mesh(label + suf, sum(rows, []), grid_faces(len(rows), len(loop), True, False), m, part, j)
        if j:
            # Glass on the cabin side of the lined door must travel with it too.
            inside = [[point(*mid.lerp(v, k), side, -h-.006) for v in reversed(loop)]
                      for k, h in rings]
            mesh(label + " inside" + suf, sum(inside, []),
                 grid_faces(len(inside), len(loop), True, False), m, part, j)

    patch(" gasket", [(1.015, off - 0.005), (0.906, off + 0.001)], "mask")
    patch(
        "",
        [
            (0.924, off + 0.002),
            (0.8, off + 0.005),
            (0.62, off + 0.005),
            (0.4, off + 0.005),
            (0.2, off + 0.005),
            (.01, off + .005),
        ],
        mat,
    )


def nose_pivot_height():
    extra = .218 if ID in ("pc12pro","denali","pc24","hondajet","phenom100ex","phenom300ev") else .165 if ID=="cj4" else .131
    return section(N)[1] - section(N)[2] + extra


def nose_well():
    r = tyre * 0.79
    z = nose_pivot_height()
    length = z + 0.072
    w = r * 0.596 * (1.14 if WIDE else 0.50) + 0.048
    if POCKET:w+=.048
    if ID=="f8x":w+=.074
    if ID=="hondajet":w+=.058
    edge = -pi / 2 + min(0.97, w / section(N)[0])
    if lines:
        # Keep the wheel bay open through the taper of the radome.
        narrowest=min(section(s)[0] for s in (N,N-length if JET else N+length))
        edge=-pi/2+asin(min(.93,(w/narrowest)**(1/lines.section)))
    return (N - length, N + 0.10, edge) if JET else (N - 0.10, N + length, edge)


def inspection_port():
    # The M350's forward baggage compartment starts immediately aft of the firewall.
    return start + 0.15, 1.428 if ID == "m350" else nose - 0.12, 0.045, 1.15


def baggage_bay(s0, s1, lo, hi):
    # Leave a pocket above the opening for the Longitude's sliding panel.
    # A shallow copy of the skin behind the door would obstruct the travel.
    back = .157 if JET and not WIDE else .39

    def inner(s, t):
        return (X(s), back, point(s, t).z)

    surface("Luggage lining", [[inner(s, t) for t in (lo, hi)] for s in span(s0, s1, 12)],
            "trim", "fuselage")
    # Recessed fabric restraint webbing and flush runners on the sill.
    for s in span(s0 + 0.12, s1 - 0.12, 5):
        surface("Luggage webbing", [[(X(st), back + 0.006, point(st, t).z)
                                     for st in (s - 0.011, s + 0.011)] for t in (lo, hi)],
                "dark", "fuselage")
    for t in span(lo + 0.10, hi - 0.10, 3):
        surface("Luggage webbing", [[(X(s), back + 0.009, point(s, a).z)
                                     for a in (t - 0.009, t + 0.009)] for s in span(s0, s1, 12)],
                "dark", "fuselage")
    for s in span(s0 + 0.11, s1 - 0.11, 3):
        lip = point(s, lo)
        rod("Luggage runner", (lip.x, back, lip.z), (lip.x, lip.y - 0.09, lip.z),
            0.008, "steel", "fuselage")
    for s in (s0, s1):
        surface("Luggage jamb", [[point(s, t), inner(s, t)] for t in span(lo, hi, 24)],
                "trim", "fuselage")
    for t in (lo, hi):
        rows = []
        for s in span(s0, s1, 12):
            lip = point(s, t)
            stop = lip - Vector((0, 0.035, 0)) if LONG and t == hi else inner(s, t)
            rows.append([lip, stop])
        surface("Luggage sill", rows, "trim" if t == lo else "dark", "fuselage")


def citation_stair(s0,s1,key):
    """Stow both frames vertically, release the outer flight after clearing the door."""
    x=X((s0+s1)*.5)
    wide=ID=="cj4"
    reach=.634 if wide else .582 if ID=="cj3" else .552
    half=.237 if wide else .202
    origin=Vector((x,.494,Z-.517))
    knee=origin+Vector((0,-.071,reach))
    joint("upper_steps",origin,(1,0,0),rad(-136),"cabin_doors","fuselage",
          motion=[(0,0),(.45,0),(.8,1),(1,1)])
    joint("lower_steps",knee,(1,0,0),-pi,"cabin_doors","fuselage",parent="upper_steps",
          motion=[(0,0),(.75,0),(1,1)])
    d.RIG[key]["motion"]=[(0,0),(.43,1),(1,1)]
    d.RIG[key]["angle"]=rad(-171)
    for lower in (False,True):
        k="lower_steps" if lower else "upper_steps"
        p=knee if lower else origin
        sign=-1 if lower else 1
        width=half-.039*lower
        def at(dx,dist,off=0):
            return p+Vector((dx,(-.071*dist/reach if not lower else -.086*min(1,dist/.068))+off,sign*dist))
        for h in (-1,1):
            path=[at(h*width,u) for u in ((0,.068,reach) if lower else (0,reach))]
            rail("Stair rail",path,.014,"steel","fuselage",k)
            if not lower:
                rod("Step hinge",at(h*width,.004),at(h*width,.025,-.11),.012,"trim","fuselage",k)
                rod("Knee pin",knee+Vector((h*(half-.057),0,0)),knee+Vector((h*(half+.022),0,0)),.017,"dark","fuselage",k)
        for u in ((.312,.769) if wide else (.773,)):
            # At full deployment, -136 or -316 degrees about X. Tread tops end up horizontal.
            for name,dy,dz,mat in [("Step tread",.053,.0,"steel"),("Non skid",.046,.012,"dark")]:
                def pt(h,v):
                    return at(h*width,reach*u)+sign*Vector((0,-.719*v*dy+.695*dz,-.695*v*dy-.719*dz))
                extrude(name,[pt(h,v) for h,v in ((-1,-1),(1,-1),(1,1),(-1,1))],
                        (0,sign*.006,-sign*.006),mat,"fuselage",k)
    # Rounded latch fittings around the glazing retain the same hinge as the glazing.
    for t in (-.78,-.42,.025,.593):
        for loc in (s0+.071,s1-.06):
            ell("Door locking pin",point(loc,t,1,-.021),(.012,.016,.012),"steel","fuselage",key)


def citation_lines(side, doors, stations):
    """Wrap the cheat lines around the actual oval, clipping at both door jambs."""
    style = {
        "c750": ((-.326,.061,"blue"),(-.232,.012,"gold"),(-.40,.009,"trim")),
        "c750p": ((-.335,.104,"blue"),(-.202,.029,"trim"),(-.481,.018,"gold")),
        "cj1": ((-.352,.026,"blue"),(-.299,.012,"gold")),
        "cj2": ((-.414,.046,"blue"),(-.338,.009,"gold"),(-.308,.009,"blue")),
        "cj3": ((-.342,.031,"blue"),(-.28,.011,"trim"),(-.239,.018,"gold")),
        "cj4": ((-.438,.092,"blue"),(-.313,.017,"gold"),(-.265,.009,"trim")),
    }[ID]
    for l,r in zip(stations,stations[1:]):
        if r<=nose:continue
        leaf=next((q[-1] for q in doors if q[0]<=l and r<=q[1]),None)
        entry=leaf and leaf.startswith("cabin_doors")
        inset,end=(.045,.031) if entry else (.012,.012) if leaf else (.003,.003)
        if r-l<=inset+end:continue
        for mid,width,col in style:
            rows=[]
            for s in span(l+inset,r-end,max(10,int((r-l)*20))):
                u=(s-nose)/(finish-nose)
                curve={"c750":.535*u**4-.08*sin(2*pi*u),"c750p":.84*u**5-.132*sin(pi*u),"cj1":.48*u**5, "cj2":.61*u**4-.048*sin(pi*u),
                       "cj3":.43*u**3+.043*sin(2*pi*u),
                       "cj4":.68*u**4-.111*sin(1.25*pi*u)}[ID]
                ang=mid+curve
                rows.append([point(s,ang+f*width*min(1,.19+11*u),side,.014 if leaf else .006)
                             for f in (-1,-.5,0,.5,1)])
            anchored=XJET and leaf and not entry and ang-width<-.195
            surface("Sweep paint "+col,rows,col,"fuselage",None if anchored else leaf)
    # Radome joint, static ports and flush baggage access on the nose.
    band("Radome seal",1.053,1.064,-.85,pi/2,side,"trim","fuselage",off=.004,n=2,m=50)
    band("Nose locker rim",1.306,1.904,-.14,.389,side,"trim","fuselage",off=.005)
    band("Nose locker lid",1.316,1.894,-.125,.375,side,"white","fuselage",off=.009)
    for s in (1.386,1.813):
        ell("Flush latch",point(s,-.075,side,.012),(.037,.009,.016),"steel","fuselage")
    for s in (2.285,2.36):
        ell("Static port",point(s,-.201,side,.005),(.017,.007,.017),"trim","fuselage")
    if side<0:
        # Solid aft RH escape plug. The last light belongs to the cabin.
        s=a.windows[-1][0]+dict(c750=.726,c750p=.719,cj1=.537,cj2=.563,cj3=.572,cj4=.648)[ID]
        rim=[]
        for inset in (0,.016):
            line=[]
            for u in span(0,tau,65)[:-1]:
                t=.054+(.531-inset/R)*power(sin(u),.398)
                loc=s+(.242-inset)*power(cos(u),.398)
                line.append(point(loc,t,side,.011))
            rim.append(line)
        mesh("Escape hatch reveal",sum(rim,[]),grid_faces(2,64,True,False),"trim","fuselage")
        band("Exit release",s-.06,s+.06,.425,.454,side,"trim","fuselage",off=.008)
    if side>0:
        for s in [3.946,4.373] if ID!="cj4" else [4.773,5.261]:
            ell("Navigation aerial",point(s,pi/2),(.125,.086,.026),"control","fuselage")
        for s,h in [(a.turbine[0]-.42,.145),(tail+.56,.121)]:
            p=point(s,pi/2)
            surface("Dorsal aerial",[[p+Vector((-.094*t+f*.074*(1-.59*t),.012*g,h*t))
                    for f,g in [(-1,0),(0,1),(1,0),(0,-1)]] for t in span(-.031,1,6)],"control","fuselage",None,True)


def hull():
    # Door apertures share the exact meridians of the skin.
    if JET:
        ell(
            "Wing belly fairing",
            (X(M - 0.27), 0, a.wz + 0.096),
            (0.137 * L, W * 1.09, 0.355 if WIDE else 0.194),
            "control",
            "fuselage",
        )
    for side, tag in SIDES:
        doors = []
        for loc, width, orient, role in a.doors:
            if (orient > 0) != (side > 0):
                continue
            s0, s1 = loc, loc + width
            wide_hold = WIDE and role == "cargo_aft"
            lo, hi = (
                ((-1.09, 0.77) if JET else (-0.86, 0.76)) if role == "cabin_doors" else (-0.55, 0.46)
            )
            if role=='crew_door':
                lo,hi=(-.455,1.04) if ID=='da50' else (-.54,.824)
            if role=='service_door' and ID=='da50':
                lo,hi=-.37,.81
            if wide_hold:
                lo, hi = (-.195,.482) if XJET else (-0.423, 0.25) if LONG else (-0.57, 0.24)
            if BON or PILOT:
                lo=(-.135 if PILOT else -.208) if role=='cabin_doors' else -.271
                if role=='cargo_aft':hi=.704
            if PA:
                if role == "cabin_doors":
                    lo, hi = -0.68, 0.021
                elif role == "service_door":
                    lo, hi = 0.021, 0.76
                else:
                    lo = -0.44
            key = role + tag
            pivot = point(s0, lo, side)
            if wide_hold and LONG:
                joint(key, (X(s0), 0, Z), (1, 0, 0), rad(54), role, "fuselage",
                      motion=[(0, 0), (UNSEAT, 0), (1, 1)])
            elif wide_hold:
                # Latitude: the lower sill carries the fold-down step.
                pivot = point(s0, lo, side, 0.025)
                axis = point(s1, lo, side, 0.025) - pivot
                joint(key, pivot, axis, rad(92 if XJET else 74 if FALCON else 126), role, "fuselage")
                p = point(loc + 0.26, -.031 if XJET else -0.16, side, -0.085)
                q = point(s1 - 0.26, -.031 if XJET else -0.16, side, -0.085)
                inset = Vector((0, -0.095, 0.131))
                extrude("Integral tread", [p, q, q + inset, p + inset],
                        (0, 0.014, 0.018), "rubber", "fuselage", key)
                for v in (p, q):
                    rod("Step mount", v + Vector((0, 0.077, 0)), v, 0.021, "steel", "fuselage", key)
            elif abs(orient) == 1:
                pivot.y = side * (max(section(s0)[0],section(s1)[0]) + 0.051)
                joint(key, pivot, (0, 0, 1), -side * rad(69), role, "fuselage")
            else:
                top = role in ("cargo_aft", "service_door", "crew_door")
                pivot = point(s0, hi if top else lo, side, 0.01)
                axis = point(s1, hi if top else lo, side, 0.01) - pivot
                if PA:
                    pivot.y = side * (W + 0.04)
                joint(key, pivot, axis, side * rad(-103 if top else 108 if TBM else 119), role, "fuselage")
            doors.append((s0, s1, lo, hi, key))
            if wide_hold or (JET and role=="cargo_aft"):
                baggage_bay(s0, s1, lo, hi)
            else:
                depth=(.613 if CJ else .47 if JET else .329) if role in ('cabin_doors','service_door') else .15
                band("Recess " + key, s0, s1, lo, hi, side, "dark", "fuselage", off=-depth)
                for t in (lo, hi):
                    surface("Sill", [[point(s, t, side, h) for h in [-depth, 0]]
                                     for s in span(s0, s1, 10)], "trim", "fuselage")
                for s in (s0, s1):
                    surface("Jamb", [[point(s, t, side, h) for h in [-depth, 0]]
                                     for t in span(lo, hi, 24)], "trim", "fuselage")
            for off, mat in [(0.007, "white"), (-0.013, "trim")]:
                band(
                    "Hatch " + key,
                    s0 + (0.042 if abs(orient)==1 else .009),
                    s1 - (0.028 if abs(orient)==1 else .009),
                    lo + 0.012,
                    hi - 0.012,
                    side,
                    mat,
                    "fuselage",
                    key,
                    off,
                    12,
                    24,
                )
            level = (lo + hi) * 0.5 if PA else -.094 if XJET and wide_hold else -0.32 if wide_hold else 0.01
            rod(
                "Handle",
                point(loc + width * 0.7, level, side, 0.025),
                point(loc + width * 0.89, level, side, 0.025),
                0.013,
                "steel",
                "fuselage",
                key,
            )
            if MODEL!='citation' and role=='cabin_doors':
                # A cutaway view into the entry, fitted to each opening. The aft
                # PA-46 upper and lower leaves share this cabin, not two entryways.
                ceiling=.76 if PA else hi
                def at(u,v,gap):
                    return point(lerp(s0,s1,u),lerp(lo,ceiling,v),side,-gap)
                for level in ((.025,.049) if PA else (.07,.103)):
                    rod('Non-skid threshold',at(.048,level,.133 if PA else .056),at(.952,level,.133 if PA else .056),.009,'steel','fuselage')
                # The inside release and latch housing stay on the moving door.
                u=.743 if abs(orient)==1 else .532
                base=point(lerp(s0,s1,u),lerp(lo,hi,.56),side,-.024)
                ell('Latch bezel',base,(min(.079,width*.131),.014,.027),'dark','fuselage',key)
                rod('Interior release',base+Vector((-.048,-.018*side,0)),base+Vector((.044,-.018*side,.007)),.009,'steel','fuselage',key)
                if JET:
                    # Recessed cabinet and a separate illuminated grab rail.
                    for level in (.23,.364,.498,.632):
                        surface('Drawer front',[[at(x,z,.581 if CJ else .432) for x in span(.173,.798,7)]
                            for z in span(level,level+.122,4)],'steel','fuselage')
                        rod('Flush handle',at(.38,level+.064,.569 if CJ else .423),at(.57,level+.064,.569 if CJ else .423),.009,'dark','fuselage')
                    rail('Grab bar',[at(.951 if CJ else .873,v,gap+(.106 if CJ else 0)) for v,gap in ((.32,.461),(.35,.36),(.76,.36),(.793,.461))],.014,'steel','fuselage')
                    for u in (.26,.47,.68):
                        ell('Entry lamp',at(u,.798,.588 if CJ else .454),(.021,.012,.016),'gold','fuselage')
                else:
                    # Visible seat, headrest, harness webbing and floor rails.
                    for u in (.22,.76):
                        rod('Floor runner',at(u,.078,.32),at(u,.078,.101),.012,'steel','fuselage')
                    for t,h,sx,sy,sz in ((.45,.222,.275,.076,.043),(.694,.458,.071,.081,.133),(.708,.744,.084,.063,.049)):
                        ell('Entry upholstery',at(t,h,.224),(sx*width,sy,sz),'steel','fuselage')
                    rail('Shoulder harness',[at(t,h,.142) for t,h in ((.685,.642),(.686,.446),(.52,.284),(.251,.277))],.011,'dark','fuselage')
                    ell('Buckle',at(.52,.284,.142),(.021,.014,.017),'red','fuselage')
            if CJ and role=="cabin_doors":
                citation_stair(s0,s1,key)
            if abs(orient) == 2 and role == "cabin_doors":
                for t in [-0.47, -0.14] if PA else [-0.67, -0.22, 0.23, 0.59]:
                    rod(
                        "Boarding step",
                        point(s0 + 0.045, t, side, -0.051),
                        point(s1 - 0.045, t, side, -0.051),
                        0.043,
                        "steel",
                        "fuselage",
                        key,
                    )
        if not JET:
            doors.append((*inspection_port(), "access_" + tag))
        b0, b1, edge = nose_well()
        stations = sorted(
            set(
                [start, nose, roof, tail, finish]
                + ([] if FIXED else [b0, b1])
                + [s for r in doors for s in r[:2]]
            )
        )
        for l, r in zip(stations, stations[1:]):
            doors_here = [row for row in doors if row[0] <= l and r <= row[1]]
            ranges = (
                [(-pi / 2, doors_here[0][2]), (doors_here[-1][3], pi / 2)]
                if doors_here
                else [(-pi / 2, pi / 2)]
            )
            part = "engine" if not JET and r <= nose else "cockpit" if r <= roof else "fuselage"
            if not FIXED and b0 <= l and r <= b1:
                ranges[0] = (edge, ranges[0][1])
                if lines or POCKET:
                    high=nose_pivot_height()+tyre*.79+.055
                    if JET:high+=(nose_pivot_height()-.79*tyre)*sin(rad(24 if WIDE or XL else 15))
                    def ceiling(s,t):
                        pt=point(s,t,side)
                        return Vector((pt.x,pt.y,high))
                    surface("Nose well roof",[[ceiling(s,t) for t in span(-pi/2,edge,8)]
                             for s in span(l,r,18)],"dark","gear")
                    surface("Well side",[[point(s,edge,side),ceiling(s,edge)]
                             for s in span(l,r,18)],"trim","gear")
                    for s in (l,r):
                        if s in (b0,b1):
                            surface("Bulkhead",[[point(s,t,side),ceiling(s,t)]
                                    for t in span(-pi/2,edge,9)],"trim","gear")
                else:
                    band("Nose well roof", l, r, -pi / 2, edge, side, "dark", "gear", off=-0.185)
            if not FIXED and b0 <= l and r <= b1 and not lines and not POCKET:
                surface(
                    "Well side",
                    [[point(s, edge, side, h) for h in [0, -0.185]] for s in span(l, r, 17)],
                    "trim",
                    "gear",
                )
                for s in (l, r):
                    if s == b0 or s == b1:
                        surface(
                            "Bulkhead",
                            [
                                [point(s, t, side, h) for h in [0, -0.185]]
                                for t in span(-pi / 2, edge, 9)
                            ],
                            "trim",
                            "gear",
                        )
            for low, high in ranges:
                ts = span(low, high, max(8, round((high - low) * (36 if CJ or XJET else 17))))
                ss = span(l, r, max(6, int(145 * (r - l) / L)))
                if l == start or r == finish:
                    ss = [lerp(l, r, arc(t)) for t in span(0, 1, 40)]
                surface("Cabin loft", [[point(s, t, side) for t in ts] for s in ss], "white", part)
        if CJ or XJET:citation_lines(side,doors,stations)
        for mid, width, col in [] if CJ or XJET else [(-0.22, 0.082, "blue"), (-0.095, 0.019, "gold")]:
            for l, r in zip(stations, stations[1:]):
                if r <= nose:
                    continue
                key = next((q[-1] for q in doors if q[0] <= l and r <= q[1]), None)
                rows = []
                margin = 0.01 if WIDE and key == "cargo_aftL" else 0.001
                for s in span(l + margin, r - margin, max(8, int((r - l) * 17))):
                    f = (s - nose) / (finish - nose)
                    y = mid + 0.19 * f - 0.24 * sin(f * pi * 1.4) + 0.30 * f**3
                    if BON or PILOT:y+=.319
                    rows.append(
                        [point(s, y + v * width, side, 0.017 if key else 0.007) for v in [-1, 0, 1]]
                    )
                surface("Coach line", rows, col, "fuselage", key)
        A, B, C, D, E, F = a.glass
        if BON or PILOT:
            B,D=B-.115,B-.029
        if lines:
            C+=.018 if FALCON else .023 if JET else .012
            E+=.054 if FALCON else .032 if JET else -.015
        panel(
            "Windshield " + tag,
            [(A + 0.018, 1.545), (B, C + 0.114), (D, E), (D if BON or PILOT else roof - 0.22, 1.545)] if not lines else
            [(A+.023,1.548),(A+(B-A)*.5,.784),(B,C+.169 if JET else C+.193),(D,E),
             (D+.056 if TBM or ID=="da50" else roof-.163 if FALCON else roof-.118,1.546)],
            side,
            "windshield",
        )
        if ID=='hondajet':
            panel('Windshield brow '+tag,[(B+.002,C+.119),(D,E-.015),(D+.123,E-.024),(B+.104,C+.078)],side,
                  'windshield',mat='mask',off=.018)
        def glazing_joint(station, height):
            return next((k for l,r,lo,hi,k in doors if l < station < r and lo < height < hi), None)

        side_joint = glazing_joint((B + F) / 2, (C + E) / 2)
        if lines:
            sideglass=[(a.doors[0][0]+.032 if TBM or ID=="da50" else B+.032,C+.128 if JET else C+.103),(a.doors[0][0]+.11 if TBM or ID=="da50" else D+.033,E-.012),(F-lines.pillar,E-.079),
                       (F,C+.219 if ID=="hondajet" else C+.088)]
            if FALCON or ID in ('pc12pro','denali'):
                # Quarter light separated by a sloping, painted frame.
                cut=F-.419*(F-D)
                panel('Quarter light '+tag,[(cut+.009,C+.121),(cut-.026,E-.066),
                      (F-lines.pillar,E-.119),(F,C+.114)],side,'windshield',side_joint)
                sideglass[2:]=[(cut-.067,E-.054),(cut-.029,C+.124)]
        panel(
            "Cockpit side " + tag,
            sideglass if lines else [(B + (.174 if BON or PILOT else .034), C + 0.059), (D + (.147 if BON or PILOT else .034), E - 0.032), (F - 0.162, E - 0.14) if ID=="hondajet" else (F - 0.064, E - 0.068), (F, C + 0.047)],
            side,
            "windshield", side_joint, off=.024 if side_joint else .019,
        )
        if XJET:panel('Quarter light '+tag,[(0,0)],side,'windshield')
        panes=a.windows
        if side<0 and ID=="cj4":
            panes=[(panes[0][0]-.865,panes[0][1]),*panes]
        for s, width in panes:
            t = 0.286 if JET else 0.34
            key = glazing_joint(s, t)
            if lines and (JET or TURBOPROP):
                t+=.035 if ID.startswith('phenom') else .009
                poly=[(s+width*.5*power(cos(u),lines.oval),
                       t+lines.window*power(sin(u),lines.oval)) for u in span(0,tau,56)[:-1]]
            elif JET or TURBOPROP:
                poly = [
                    (
                        s + width / 2 * power(cos(u), 0.70),
                        t + (.268 if TURBOPROP else 0.212 if SMALL else 0.192) * power(sin(u), 0.73),
                    )
                    for u in span(0, tau, 14)[:-1]
                ]
            else:
                poly = [
                    (s - width / 2, 0.065),
                    (s - width * 0.48, 0.67),
                    (s + width * 0.39, 0.635),
                    (s + width / 2, 0.067),
                ]
            panel("Cabin window " + tag, poly, side, "fuselage", key, off=0.024)
        if JET:
            for t in [0.8, 1.1]:
                rod(
                    "Pitot probe",
                    point(A - 0.28, -t / 2, side),
                    point(A - 0.51, -t / 2, side, 0.089),
                    0.013,
                    "steel",
                    "cockpit",
                )
    if LONG:
        for ob in d.OBJECTS:
            if ob.get("joint") == "cargo_aftL":
                ob["slide"], ob["slideEnd"] = (0, -0.235, 0.032), UNSEAT
    if not JET:
        w, z, h = section(start)
        ell("Rounded cowl", (X(start), 0, z), (0.091, w, h), "white", "engine")
        for side, tag in SIDES:
            if not TURBOPROP:
                ell(
                    "Cooling inlet",
                    (X(start) + 0.047, side * w * 0.739, z + 0.012),
                    (0.033, w * 0.327, h * 0.218),
                    "dark",
                    "engine",
                )
            else:
                p = point(0.91, -0.27, side)
                q = p + Vector((-0.255, side * 0.21, -0.08))
                rod("PT6 exhaust", p, q, 0.099, "steel", "engine")
                rod("Outlet", q, q + (q - p) * 0.031, 0.082, "dark", "engine")
    if not JET:
        w, z, h = section(finish)
        ell("Tail fillet", (X(finish), 0, z), (0.056, w, h), "white", "fuselage")
    if JET or PA:
        w, z, h = section(finish)
        rod("Tail cone", (X(finish), 0, z), (X(finish) + 0.084, 0, z), w, "trim", "fuselage")


def chord(y):
    lead, root, slope, tip, dihedral, rise, cant = a.wing
    t = y / (TIP - cant)
    # Mildly rounded cuff where a swept panel joins the straight root.
    s = lead + y * slope
    width = lerp(root, tip, t)
    # Root fillets taper toward the outboard section. The retracted wheel must
    # fit ahead of the rear spar, especially on the swept Phenom wing.
    cuff={'phenom300ev':.493,'hondajet':.312,'tbm910':.091,'tbm960':.091,
          'pc24':.047,'phenom100ex':.133}.get(ID,0)
    # Straight hinge stations across a swept panel, even at full flap.
    width+=cuff*(1-t)
    if MODEL!='citation' and POCKET:
        # Preserve the planform at the tip. Blend the inboard trailing
        # edge into a local cuff spanning the tyre path at the rear spar.
        y0=track*.5
        run=max(0,min(1,(y-y0)/(.29*TIP)))
        extra={'cj1':.197,'cj2':.271,'cj3':.249,'cj4':.147,'citationm2':.242,'citationcj3':.305,'citationcj4':.147,'citationxls':.095,
               'citationlat':.084,'citationlong':.058,'m350':.042,'m500':.066}.get(ID,0)
        width+=extra*(1-run*run*(3-2*run))
    if ID=='phenom300ev':s+=.284*(1-t)
    return s, width, a.wz + dihedral * y


def wp(y, f, side, face=0):
    s, w, z = chord(y)
    return Vector(
        (
            X(s + f * w),
            side * y,
            z + w * (0.012 * sin(pi * f) + face * max(0.002, d.naca(f, 0.155 - 0.055 * y / TIP))),
        )
    )


def strip(label, left, right, lo, hi, side, part, mat, j=None, upper=1, lower=-1):
    rows = []
    for y in span(left, right, 33 if CJ or XJET else 7):
        row = []
        for face in [upper, lower]:
            for u in (
                span(0, 1, 9 if hi - lo < 0.1 else 19)
                if face == upper
                else span(1, 0, 9 if hi - lo < 0.1 else 19)
            ):
                row.append(wp(y, lerp(lo, hi, arc(u)), side, face))
        rows.append(row)
    return surface(label, rows, mat, part, j, True)


def main_height():
    z=a.wz+a.wing[4]*track/2-(.095 if SMALL or XL else .04)
    if lines:
        z-={'pc24':.089,'m700':.048,'tbm910':.034,'tbm960':.034,'da50':.04,
            'f8x':.034,'f2000lxs':.041,'f900lx':.041,
            'praetor500e':.055,'praetor600e':.055}.get(ID,.013)
    if BON:z-=.121
    if WIDE:z-=.065
    return z


def wing(side, tag):
    lead, root, slope, tc, dih, rise, cant = a.wing
    end = TIP - cant
    cut = end * a.flap
    count = a.brakes
    first = W * (1.342 if TBM else 1.15)
    brake_start=max(first,track/2+(.543 if POCKET else .18)) if lines or POCKET else first
    def track_stations(n):
        left=lerp(first,cut,n/a.flaps)+(.045 if XJET and not n else .064 if LONG and n==0 else .014)
        right=lerp(first,cut,(n+1)/a.flaps)-.014
        for frac in (.23,.8):
            pos=lerp(left,right,frac)
            yield max(pos,track/2+(.394 if WIDE else .253)) if n==0 and (lines or POCKET) else pos
    if XJET:
        start=first+.067
        strip("Leading edge",.022,start-.006,0,.432,side,"wing","white")
        strip("Leading edge closure",end-.086,end,0,.155,side,"wing","white")
        strip("Centre box nose",start,end,.155,.432,side,"wing","white")
        for i in range(3):
            lo=lerp(start,end,i/3)+(.053 if i==0 else .006)
            hi=lerp(start,end,(i+1)/3)-(.158 if i==2 else .011)
            name=f"slat_{tag}_{i}"
            joint(name,wp(lo,.14,side),wp(hi,.14,side)-wp(lo,.14,side),side*rad(17),"slats","wing")
            d.RIG[name]["travel"]=(.151,side*.049,-.059)
            strip("Slat",lo,hi,0,.15,side,"wing","steel",name)
    else:
        strip("Leading edge", 0.022, end, 0.0, 0.432, side, "wing", "white")
    strip("Rear spar", 0.022, end, 0.694, 0.717, side, "wing", "trim")
    strip("Fillet", 0.022, first-(.019 if XJET else 0), 0.717, 1, side, "wing", "white")
    if not count:
        strip("Wing box", 0.022, end, 0.432, 0.694, side, "wing", "white")
    else:
        # Separate recessed skin, lift-dump rams and shallow brake leaves.
        strip("Centre box", 0.022, brake_start, 0.432, 0.694, side, "wing", "white")
        strip("Outboard box", cut, end, 0.432, 0.694, side, "wing", "white")
        strip(
            "Brake well",
            brake_start,
            cut,
            0.432,
            0.694,
            side,
            "wing",
            "white" if lines else "trim",
            upper=0.29,
            lower=-0.29 if SPLIT and MODEL!='citation' else -1,
        )
        for n in range(count):
            l = lerp(brake_start, cut, n / count)
            r = lerp(brake_start, cut, (n + 1) / count)
            strip("Well rib", l, l + 0.025, 0.432, 0.694, side, "wing", "control")
            for sign in [1, -1] if SPLIT and MODEL!='citation' and (count == 1 or n == count - 1) else [1]:
                key = f"brake_{tag}_{n}_{sign}"
                p = wp(l, 0.445, side, sign)
                limit=(55 if n<3 else 40 if sign>0 else 35.4) if ID=="cj4" else 68 if CJ and sign<0 else 36 if XJET and not n else 49
                joint(key, p, wp(r, 0.445, side, sign) - p, rad(limit) * side * sign,
                      "lift_dump" if ID=="cj4" and n<3 else "spoilers", "wing")
                # Split speed brakes retain their full chord beside the tracks.
                spans=[(l+(.096 if LONG else .079 if XJET else .033),r-(.036 if XJET else .015))]
                if sign<0:
                    for row in range(a.flaps):
                        for pos in track_stations(row):
                            gap=.043*chord(pos)[1]+.017
                            spans=[(x,y) for low,high in spans
                                   for x,y in [(low,min(high,pos-gap)),(max(low,pos+gap),high)] if y-x>.027]
                    left=l+.033
                    for low,high in spans+[(r-.015,r-.015)]:
                        if low-left>.013:
                            strip('Track saddle',left+.006,low-.006,.432,.694,side,'wing','white',upper=-.29,lower=-1)
                        left=high
                for low,high in spans:
                    strip("Brake leaf",low,high,.445,.685,side,"wing","control",key,sign,sign*.82)
                y=sum(max(spans,key=lambda p:p[1]-p[0]))/2
                rod(
                    "Actuator",
                    wp(y, 0.481, side, sign * 0.42),
                    wp(y, 0.64, side, sign * 0.57),
                    0.013,
                    "steel",
                    "wing",
                )
                rod(
                    "Crank",
                    wp(y, 0.51, side, sign * 0.78),
                    wp(y, 0.64, side, sign * 0.84),
                    0.009,
                    "trim",
                    "wing",
                    key,
                )
    for n in range(a.flaps):
        l = lerp(first, cut, n / a.flaps) + (.045 if XJET and not n else .064 if LONG and n==0 else .014)
        r = lerp(first, cut, (n + 1) / a.flaps) - 0.014
        k = f"flap_{tag}_{n}"
        p = wp(l, 0.744, side, -0.9)
        joint(k, p, wp(r, 0.744, side, -0.9) - p, -side * rad(a.angle), "flaps", "wing")
        if XJET:d.RIG[k]["travel"]=(-.202,side*.122,-.026)
        strip("Flap panel", l, r, 0.734, 1, side, "wing", "control", k)
        if JET:
            for y in track_stations(n):
                s, w, z = chord(y)
                P = wp(y, 0.724, side, -1)
                P.z -= 0.035 * w
                for name, prof, j in [
                    ("Fixed rail", [(0, 0.003), (0.067, 0.019), (0.154, 0.026), (.193 if CJ else .213, .019 if CJ else .025)], None),
                    (
                        "Moving canoe",
                        [(.318 if CJ else .269, 0.020 if CJ else .024), (.364 if CJ else .316, 0.023), (0.458, 0.016), (0.542, 0.003)],
                        k,
                    ),
                ]:
                    d.revolve(
                        name + " " + k,
                        P + Vector((0.241 * w, 0, 0)),
                        [(w * x, w * q) for x, q in prof],
                        "control",
                        "wing",
                        j,
                        24,
                        True,
                    )
                if POCKET:P.x+=(.068 if MODEL=="citation" else .047)*w
                rod("Track pin", P, P + Vector((0, 0, 0.039 * w)), 0.009, "steel", "wing")
    k = "aileron_" + tag
    l = cut + (.126 if XJET else 0.025)
    r = end - 0.026
    p = wp(l, 0.742, side)
    joint(k, p, wp(r, 0.742, side) - p, rad(19), "ailerons", "wing")
    if CJ:
        d.RIG[k].update(angle=rad(23.5),motion=stops(23.5,20.5,side>0))
    strip("Aileron", l, r, 0.739, 1, side, "wing", "control", k)
    rows = []
    for t in span(0, 1, 28):
        z = rise * t * t
        y = end + cant * (sin(t * pi / 2) if rise > 0.32 else t)
        if lines:
            bend=1.87 if FALCON else 2.71 if ID.startswith('praetor') else 2.23
            z=rise*t**bend
            if rise>.18:
                y=end+cant*(1-(1-t)**(1.55 if FALCON else 1.29 if TBM else 1.76))
        f = (1 - 0.66 * t**1.35) if rise > 0.09 else sqrt(1 - 0.98 * t**3)
        row = []
        for sign in [1, -1]:
            for u in span(0, 1, 18):
                v = arc(u if sign == 1 else 1 - u)
                p = wp(end, lerp(0.48 * (1 - f), 0.48 * (1 - f) + f, v), side)
                th = sign * max(0.0018, d.naca(v, 0.103) * tc * f)
                turn = t * 1.51 if rise > 0.09 else t * 0.2
                row.append(
                    (p.x - rise * (lines.sweep if lines else 0.68) * t * t, side * (y - th * sin(turn)), p.z + z + th * cos(turn))
                )
        rows.append(row)
    scale = cant / (max(abs(v[1]) for row in rows for v in row) - end)
    rows = [[(x, side * (end + (abs(y) - end) * scale), z) for x, y, z in row] for row in rows]
    surface("Tip fairing " + tag, rows, "blue" if rise > 0.1 else "control", "wingtip", None, True)
    ell("Navigation lamp", rows[8][0], (0.037, 0.018, 0.019), "red" if side > 0 else "green", "wingtip")


def stops(up,down,positive=True):
    scale=max(up,down)
    neg,pos=(down,up) if positive else (up,down)
    return [(-1,-neg/scale),(0,0),(1,pos/scale)]


def empennage():
    # Independent fin rake, root fillet, stabilizer mounting and tip sweep.
    root, cap, width, hs, z0, sweep, ht = a.tail
    bottom = section(root)[1]

    def v(t, f, g=0):
        s = (
            lerp(root, cap, t)
            - (lines.root if lines else .092) * L * max(0, 1 - t * 3) ** 2
            + 0.012 * L * max(0, (t - 0.875) / 0.125) ** 3
        )
        w = lerp(width, ht * 0.91, t) - 0.012 * L * max(0, (t - 0.875) / 0.125) ** 3
        if lines:
            # Blend only the nose of the fin. Keep the rudder hinge straight.
            s += (lines.root*L*max(0,1-t*3)**2 - .012*L*max(0,(t-.875)/.125)**3)*min(1,f/.65)
            w = lerp(width,ht*.91,t)
        z = lerp(bottom, H, t)
        return Vector((X(s + w * f), g * w * max(0.0025, d.naca(f, 0.094)), z))

    def panel(label, fn, l, r, f, g, part, mat, j=None):
        rows = []
        # A separate trim tab needs an actual pocket in the elevator.
        pocket = label == "Elevator" and (CJ or ID in ("bonanza", "m350", "m500"))
        stations = ([l, .146, .184, .186, *span(.22, .438, 5), .474, .476,
                     *span(.52, r, 11)] if pocket else span(l, r, 23))
        for t in stations:
            aft = .869 if pocket and .186 <= t <= .474 else g
            rows.append(
                [
                    fn(t, lerp(f, aft, arc(u)), side)
                    for side in [1, -1]
                    for u in (span(0, 1, 15) if side == 1 else span(1, 0, 15))
                ]
            )
        surface(label, rows, mat, part, j, True)

    if JET and not XL and not FALCON:
        ell(
            "Tailplane glove",
            (X(cap + 0.56 * ht), 0, z0),
            ((.604 if XJET else .86) * ht, 0.139, (H - z0) * (.657 if XJET else .97)),
            "control",
            "vstab",
        )
    panel("Fin", v, 0, 1, 0, 0.675, "vstab", "blue")
    if CJ or XJET:
        for sign in (-1,1):
            for idx,(base,thick,mat) in enumerate([(.596,.037,"white"),(.552,.013,"gold")]):
                rows=[]
                for u in span(.015,.667,36):
                    m=base+(.086 if ID in ("cj1","cj4") else -.065)*sin(u*pi)
                    rows.append([v(t,u,sign)+Vector((0,.004*sign,0)) for t in span(m-thick,m+thick,6)])
                surface("Fin flash "+mat,rows,mat,"vstab")
        # Flush hinge stations in the fixed rear spar.
        for t in (.297,.506,.746):
            rod("Fin hinge socket",v(t-.018,.681),v(t+.018,.681),.009,"trim","vstab")
        ell("Fin beacon",v(.996,.32),(.043,.023,.006),"red","vstab")
    # Clear the upswept tailcone through full rudder travel.
    base_t=dict(cj1=.26,cj2=.27,cj3=.243,cj4=.234).get(ID,.204)
    panel("Fin root", v, 0, base_t-.011, 0.675, 1, "vstab", "blue")
    p = v(0.2, 0.69)
    joint("rudder", p, v(0.944, 0.69) - p, rad(dict(c750=30,c750p=30,cj1=30,cj2=35,cj3=27,cj4=32).get(ID,24)), "rudder", "vstab")
    panel("Rudder", v, base_t,  .524 if XJET else .329 if XL else min(.956,(z0-bottom-.198)/(H-bottom)) if JET else .956, .706 if CJ else .726 if JET else 0.692, 1, "vstab", "control", "rudder")
    if XJET:
        q=v(.532,.69)
        joint('rudder_upper',q,v(.944,.69)-q,rad(18),'rudder','vstab')
        panel('Rudder upper',v,.534,(z0-bottom-.198)/(H-bottom),.726,1,'vstab','control','rudder_upper')
    if XL:
        panel('Tailplane pivot housing',v,.335,.488,.675,1,'vstab','white')
        panel('Upper rudder',v,.496,.947,.726,1,'vstab','control','rudder')
    if JET and not XL:
        t=(z0-bottom-.198)/(H-bottom)
        panel('Tailplane pivot housing',v,t+.008,.96,.675,1,'vstab','white')
    panel("Fin crown", v, 0.961, 1, 0.675, 1, "vstab", "blue")
    for side, tag in SIDES:

        def h(t, f, g=0):
            s = L + (.03743 if XJET else 0) - ht - hs * sweep + hs * sweep * t - (0 if JET else 0.218 * (1 - t))
            w = ht + (1 - t) * min(ht * a.taper, hs * sweep - 0.015 if JET else hs * sweep + 0.218)
            cuff = (
                max(0, 1 - t * 2.7) ** 2 * max(0, L - ht - hs * sweep - cap + 0.16)
                if JET and not XL and not FALCON
                else 0
            )
            return Vector(
                (
                    X(s - cuff + (w + cuff) * f),
                    side * hs * t,
                    z0 + t * hs * (0.006 if ID in ('da50','pc12pro','denali') else 0.013 if JET else 0.047) + g * w * max(0.002, d.naca(f, 0.097)),
                )
            )

        key = "stabilizer_" + tag
        ev = "elevator_" + tag
        p = h(0, 0.335)
        if (JET and not CJ) or PILOT:
            joint(key, p, (0, 1, 0), rad(16 if PILOT else 4), "elevators" if PILOT else "trim", "hstab")
        else:
            key = None
        f = 0.825 if PILOT else 0.65
        panel("Tailplane", h, (.135 if PILOT else .067 if PA else .008), 1, 0, f, "hstab", "white", key)
        p = h(0.107, f + 0.02)
        joint(
            ev,
            p,
            h(0.982, f + 0.02) - p,
            side * rad(11 if PILOT else 22),
            "trim" if PILOT else "elevators",
            "hstab",
            parent=key,
        )
        panel(
            "Anti-servo tab" if PILOT else "Elevator",
            h,
            .186 if FALCON else 0.108,
            0.986,
            f + 0.02,
            1,
            "hstab",
            "control",
            ev,
        )
        if CJ:
            up,down=dict(cj1=(20,15),cj2=(18.5,15),cj3=(20.5,15),cj4=(25.5,12))[ID]
            d.RIG[ev].update(angle=side*rad(up),motion=stops(up,down))
        if (CJ or not JET) and not PILOT:
            k = "tab_" + tag
            p = h(0.19, 0.885, 1)
            joint(k, p, h(0.47, 0.885, 1) - p, side * rad(13), "trim", "hstab", parent=ev)
            if CJ:
                up,down=dict(cj1=(12,20),cj2=(9,23),cj3=(9,17),cj4=(6,14))[ID]
                d.RIG[k].update(angle=side*rad(down),motion=stops(up,down))
            panel(
                "Trim tab",
                lambda t, x, g: h(t, x, g) + Vector((0, 0, 0.006)),
                0.19,
                0.47,
                0.89,
                1,
                "hstab",
                "trim",
                k,
            )


def turbofan(side, tag):
    s, y, z, fan, length, blades = a.turbine
    p = Vector((X(s), side * y, z))
    key = "fan_" + tag
    import build_e195e2_blender as jet

    i = len(d.OBJECTS)
    jet.engine(side, installation=(p, a.engine, fan, length / 5.48, blades, None), target=not CJ,fixed_pipe=CJ)
    if CJ or XJET or MODEL.startswith("citation"):
        from airliner_detail import plumbing
        # The smaller PW545C nacelle leaves less room under the cowl.
        plumbing(p,length/5.48,(.942 if SMALL and MODEL!='citation' else .975)*fan/1.8542)
    if CJ or XJET:
        # Inspections are through the outboard shell. Locate service components
        # in the annulus, behind its inner face, rather than just painting lines.
        scale=fan/1.8542
        def port(t,theta,radius):
            return p+Vector((-t*length/5.48,side*scale*radius*sin(theta),scale*radius*cos(theta)))
        for n in range((7 if ID=="c750p" else 6) if XJET else 3+int(ID[-1])):
            ang=1.32+.125*n
            path=[port(u,ang+.076*smooth((u-1.11)/.46),1.153) for u in span(1.11,1.79,10)]
            rail("Metering lines",path,.004,"gold" if n%3==0 else "steel","engine")
            rod("Line ferrule",path[-2],path[-1],.008,"dark","engine")
        for ang in (.77,2.435):
            rod("Filter housing",port(.721,ang,1.17),port(1.17,ang,1.17),.034*scale,"trim","engine")
            rod("Filter cap",port(1.168,ang,1.17),port(1.224,ang,1.17),.038*scale,"gold","engine")
    if ID in ("cj1","cj2"):
        # Outboard paddle swings into the jet at ground idle, not a reverser.
        init,deploy=(6,54) if ID=="cj1" else (4.5,65)
        hinge=p+Vector((-length*1.035,side*.431*fan,0))
        leaf="paddle_"+tag
        joint(leaf,hinge,(0,0,1),side*rad(init+deploy),"attenuator","engine")
        for z1 in (-.14,.14):
            rod("Attenuator clevis",p+Vector((-.828*length,side*.45*fan,z1*fan)),
                hinge+Vector((0,0,z1*fan)),.014,"steel","engine")
        rod("Paddle axle",hinge-Vector((0,0,.279*fan)),hinge+Vector((0,0,.279*fan)),.013,"trim","engine",leaf)
        surface("Idle thrust paddle",[[hinge+fan*Vector((-.673*t,side*(.673*t*sin(rad(init))-.047*v*v),v*(.292-.067*t**4)))
              for v in span(-1,1,23)]for t in span(.068,1,14)],"dark","engine",leaf)
    if SMALL or TRI:
        # Fixed exhaust on the outboard nacelles.
        for ob in d.OBJECTS[i:]:
            if ob.get("joint", "").startswith("bucket_"):
                ob.parent = None
                ob.matrix_parent_inverse.identity()
                del ob["joint"]
                for v in ob.data.vertices:
                    v.co.x = X(s + 0.743 * length) + (v.co.x - X(s + 0.743 * length)) * 0.73
        for key in list(d.RIG):
            if key.startswith("bucket_" + tag):
                bpy.data.objects.remove(d.RIG.pop(key)["object"], do_unlink=True)
    # Only expose the outboard inspection leaf. The fixed inner skin
    # attaches to the pylon on the fuselage side.
    inner = f"cowl_{tag}_{-side}"
    for ob in d.OBJECTS[i:]:
        if ob.get("joint") == inner:
            ob.parent = None
            ob.matrix_parent_inverse.identity()
            del ob["joint"]
            ob.name = "Inner nacelle " + tag
    bpy.data.objects.remove(d.RIG.pop(inner)["object"], do_unlink=True)
    d.RIG[f"cowl_{tag}_{side}"]["angle"] = side * rad(74 if CJ or XJET else 52)
    rows = []
    if ID=='hondajet':
        # The pylon grows out of the wing forward of the inboard spoiler.
        for t in span(0,1,14):
            rows.append([(X(lerp(5.63,7.342,t)+lerp(.715,.852,t)*f),
                          side*(y-.105+.067*sin(pi*f)*sg),lerp(chord(y)[2],z-.21,t))
                         for sg in [1,-1]
                         for f in (span(.01,.99,16) if sg==1 else span(.99,.01,16))])
        surface("Engine pylon",rows,"control","engine",None,True)
        return
    for t in span(0, 1, 10):
        rows.append(
            [
                (
                    X(s + length * (0.09 + 0.21*t + 0.29*f)),
                    side * lerp(W * 0.50, y - 0.52 * fan, t),
                    z - 0.27 * fan * (1 - t) + sign * 0.057 * fan * sin(pi * f),
                )
                for sign in [1, -1]
                for f in (span(0.01, 0.99, 14) if sign == 1 else span(0.99, 0.01, 14))
            ]
        )
    surface("Engine pylon", rows, "control", "engine", None, True)


def center_engine():
    # Curved tail duct, independent compressor and paired thrust deflectors.
    fan=a.turbine[3]
    intake=.639*L
    reach=.347*L
    def center(t):
        return Vector((X(intake+t*reach),0,Z+R*(1.225-.573*smooth(min(1,t*1.45)))))
    def circle(t,k,theta):
        return center(t)+Vector((0,fan*k*sin(theta),fan*k*cos(theta)))
    for title,profile,mat in [
        ('No.2 bellmouth',[(.047,.493),(.008,.503),(0,.542),(.012,.594),(.052,.626)],'steel'),
        ('Dorsal fairing',[(t,.628-.156*t**2) for t in span(.052,.85,45)],'white'),
        ('Air duct',[(.047,.491),(.12,.523),(.176,.54),(.217,.016)],'dark'),
        ('Tailpipe',[(.78,.49),(.897,.444),(.992,.396),(.984,.329),(.844,.31),(.814,.003)],'dark')]:
        surface(title,[[circle(t,k,u) for u in span(0,tau,60)[:-1]] for t,k in profile],mat,'engine',None,True)
    pos=center(.061)
    k=c.rotor('fan_C',pos,42)
    c.rotor_blades('Center fan',pos,[(p*fan,q*fan,r*fan) for p,q,r in
        [(.07,.124,-.056),(0,.489,-.023),(.04,.495,.074),(.11,.164,.077)]],24,.012,d.M['steel'],k)
    d.revolve('Center spinner',pos,[(-.115,.014),(.064,.148),(.22,.158)],'steel','engine',k)
    for sign in [1,-1]:
        j='bucket_C'+str(sign)
        joint(j,center(.887),(0,1,0),-sign*rad(38),'reverse','engine')
        surface('Central reverser',[[circle(t,r,u+(pi if sign<0 else 0)) for u in span(-1.548,1.548,36)]
                for t,r in [(.849,.519),(.913,.503),(1,.425),(1,.409),(.913,.482),(.85,.501)]],
                'trim','engine',j)

def propeller():
    blades, hub, radius, axis = a.prop
    p = Vector((X(hub * 0.47), 0, axis))
    k = c.rotor("prop", p, 52)
    d.revolve(
        "Spinner",
        (X(0), 0, axis),
        [((hub-.106) * t, 0.144 * sqrt(t * (2 - t))) for t in span(0.001, 1, 21)],
        "steel",
        "engine",
        k,
    )
    rod('Prop shaft',p,Vector((X(start+.008),0,axis)),.064,'trim','engine',k)
    for i in range(blades):
        b = tau * i / blades
        v = Vector((0, cos(b), sin(b)))
        q = Vector((0, -sin(b), cos(b)))
        key = k
        if not PILOT:
            key = f"pitch_{i}"
            joint(key, p, v, rad(31), "pitch", "engine", parent=k)
        if TURBOPROP:
            key2 = f"beta_{i}"
            joint(key2, p, v, rad(-38), "reverse", "engine", parent=key)
            rod("Blade ferrule", p + v * 0.126, p + v * 0.196, 0.031, "steel", "engine", key)
            key = key2
        for u0, u1, mat in [(0.114, 0.916, "dark"), (0.916, 0.946, "gold"), (0.946, 1, "white")]:
            rows = []
            for t in span(u0, u1, 22):
                chord = (0.033 + 0.046 * sin(t * pi * 0.87)) * sqrt(1 - 0.99 * t**12)
                twist = 0.87 - 0.63 * t
                rows.append(
                    [
                        p
                        + v * (radius * t)
                        + q * ((.115 if ID=='tbm960' else .054 if ID=='tbm910' else .061) * t**4 + chord * cos(w) * cos(twist))
                        + Vector((chord * cos(w) * sin(twist) + 0.011 * sin(w), 0, 0))
                        for w in span(0, tau, 20)[:-1]
                    ]
                )
            surface("Twisted blade", rows, mat, "engine", key, True)
    if TURBOPROP:
        ell("Lower induction", (X(hub), 0, axis - 0.253), (0.081, 0.199, 0.065), "dark", "engine")
    else:
        for side, tag in SIDES:
            rod(
                "Exhaust stack",
                point(nose - 0.29, -0.91, side),
                point(nose - 0.16, -0.91, side, 0.133),
                0.037,
                "steel",
                "engine",
            )
    from engine_bay import powerplant

    first, last, lo, hi = inspection_port()
    powerplant(ID, X, start + 0.095, last + 0.04, W, axis)
    rim = [point(last + 0.06, t, side, -0.009) for side in (1, -1)
           for t in span(-side*pi/2, side*pi/2, 40)[:-1]]
    if (lines or POCKET) and nose_well()[0]<last+.06<nose_well()[1]:
        # Route the rear firewall over the well instead of through it.
        lip=nose_well()[2]
        rim=[point(last+.06,t,side,-.009) for side in (1,-1)
             for t in span(lip if side>0 else pi/2,pi/2 if side>0 else lip,40)[:-1]]
        p=point(last+.06,lip,-1,-.009)
        rim+=[p,Vector((p.x,p.y,nose_pivot_height()+tyre*.79+.055)),
              Vector((p.x,-p.y,nose_pivot_height()+tyre*.79+.055))]
    mesh("Firewall", rim, [tuple(range(len(rim)))], "trim", "engine", smooth=False)
    for side, tag in SIDES:
        k = "access_" + tag
        p = point(last, hi, side, 0.024)
        hinge = point(first, hi, side, 0.024) - p
        joint(k, p, hinge, side * rad(66), "engine_access", "engine")
        for t in (lo, hi):
            surface("Access rim", [[point(s, t, side, off) for off in (0, -0.025)]
                                    for s in span(first, last, 20)], "trim", "engine")
            # Overlap the panel edge from inside, leaving travel clearance.
            inset = .052 if t == lo else -.052
            surface("Access rim seal", [[point(s, a, side, -.025) for a in (t, t+inset)]
                                         for s in span(first, last, 20)], "dark", "engine")
        for s in (first, last):
            surface("Access jamb", [[point(s, t, side, off) for off in (0, -0.025)]
                                     for t in span(lo, hi, 22)], "trim", "engine")
            inset = .019 if s == first else -.019
            surface("Access jamb seal", [[point(x, t, side, -.024) for x in (s, s+inset)]
                                          for t in span(lo, hi, 22)], "dark", "engine")
        rows = []
        for s in span(first + 0.006, last - 0.006, 20):
            rows.append([point(s, t, side, off) for off, a0, a1 in
                         [(0.005, lo + 0.014, hi - 0.014), (-0.005, hi - 0.014, lo + 0.014)]
                         for t in span(a0, a1, 18)])
        surface("Inspection hatch", rows, "control", "engine", k, True)
        for s in span(first + 0.062, last - 0.069, 3):
            rod(
                "Cowl fastener",
                point(s, lo + 0.10, side, 0.003),
                point(s, lo + 0.10, side, 0.017),
                0.012,
                "trim",
                "engine",
                k,
            )


def gear(side, tag):
    front = not side
    r = tyre * (0.79 if front else 1)
    y = side * track / 2
    x = X(N if front else M)
    z = (
        nose_pivot_height()
        if front
        else main_height()
    )
    dual = WIDE if front else TWIN_MAIN
    wheelwidth = r * 0.596
    half = wheelwidth * (1.14 if dual else 0.5)
    k = None
    p = Vector((x, y, z))
    hub = Vector((x, y, r))
    if not FIXED:
        k = "leg_" + tag
        axis = (0, 1, 0) if front else (1, 0, 0)
        sense = (-1 if JET else 1) if front else -side
        joint(
            k,
            p,
            axis,
            sense * rad((114 if WIDE else 110 if XL else 105) if front and JET else 90),
            "gear",
            "gear",
            motion=[(0, 0), (0.18, 0), (0.83, 1), (1, 1)],
        )
        if front:
            # Leave only slim strut cheeks open in the extended position.
            for sign in [-1, 1]:
                l, h, edge = nose_well()
                if ID == 'pc24':
                    # The forward panel closes in front of the extended strut.
                    split = N - .45
                    if sign == -1:
                        joint("nose_door_front",point(l,-pi/2,1,.011),(0,1,0),
                              rad(-89),"gear","gear",
                              motion=[(0,0),(.16,1),(.84,1),(1,0)])
                    band("Nose bay leaf front",l,split-.008,-pi/2,edge,sign,
                         "control","gear","nose_door_front",.011,14,6)
                    l = split
                key = "nose_door_" + str(sign)
                pivot = point(l, edge, sign, 0.011 if JET else .054)
                joint(
                    key,
                    pivot,
                    point(h, edge, sign, 0.011 if JET else .054) - pivot,
                    -sign * rad(88),
                    "gear",
                    "gear",
                    motion=[(0, 1), (0.82, 1), (1, 0)],
                )
                band(
                    "Nose bay leaf",
                    l,
                    h,
                    -pi / 2 + 0.006,
                    edge,
                    sign,
                    "control",
                    "gear",
                    key,
                    0.011,
                    22,
                    6,
                )
        elif lines or POCKET:
            from light_wells import fairings
            fairings(ID,side,tag,x,r,track,z,TWIN_MAIN,k,wp,chord,M)
        else:
            # Small leg-attached outer fairing. Downlocks and PA-46 tyres remain
            # visible. The Bonanza and large Citations cycle the inboard doors.
            edge = half + 0.034
            pts = [
                (x + dx, y + side * edge, z - dz)
                for dx, dz in [
                    (r * 0.4, 0.025),
                    (-r * 0.53, 0.025),
                    (-r * 0.7, (z - r) * 0.77),
                    (r * 0.31, (z - r) * 0.71),
                ]
            ]
            extrude("Leg shield " + tag, pts, (0, 0.009, 0), "control", "gear", k)
            if BON or WIDE:
                y0 = max(0.017, abs(y) - (z - r) - r - 0.091)
                dz = a.wz - half - 0.063
                q = (x, side * y0, dz)
                key = "inner_door_" + tag
                joint(
                    key,
                    q,
                    (1, 0, 0),
                    -side * rad(85),
                    "gear",
                    "gear",
                    motion=[(0, 0), (0.165, 1), (0.85, 1), (1, 0)],
                )
                pts = [
                    (x + dx, side * (y0 + dy), dz)
                    for dx, dy in [
                        (r * 1.13, 0),
                        (-r * 1.13, 0),
                        (-r * 0.93, 2 * r + 0.06),
                        (r, 2 * r + 0.06),
                    ]
                ]
                extrude("Sequenced inner door " + tag, pts, (0, 0, 0.013), "control", "gear", key)
    if front:
        rod("Wheel well clevis", p, p + Vector((0, 0, 0.137)), 0.065, "trim", "gear")
        rod("Trunnion", p - Vector((0, 0.15, 0)), p + Vector((0, 0.15, 0)), 0.046, "trim", "gear", k)
        joint("steer", p, (0, 0, 1), rad(80 if XJET else 81 if MODEL=="citationlat" else 20 if CJ else 26), "steer", "gear", parent=k)
        k = "steer"
    leg = p.lerp(hub, .39 if POCKET and not front else .56)
    if CJ and not front:
        leg.x+=.148*r
    link = hub + Vector((0.52 * r if not front else 0, 0, r * (1.045 if XJET and not front else 1.186 if POCKET or PILOT else .89)))
    if CJ and not front:
        # Link pivot is forward of axle. Keep the lower ram, capped pin and
        # torque links ahead of the rotating wheel envelope.
        link.x-=.028*r
        pin=Vector((0,r*.366,0))
        rod("Drag link pivot",link-pin,link+pin,.109*r,"trim","gear",k)
        for j in (-1,1):
            rod("Drag link end",link+j*pin,link+j*pin*1.091,.075*r,"steel","gear",k)
    rod("Shock body", p, leg, r * 0.214, "trim", "gear", k)
    rod("Oleo", leg, link, r * 0.146, "steel", "gear", k)
    q = leg.lerp(link, 0.55) + Vector((-0.48 * r, 0, 0))
    rail("Scissors", [leg, q, link], r * 0.047, "trim", "gear", k)
    if MODEL!='citation':
        for i,pt in enumerate([leg,q,link]):
            dy=Vector((0,.097*r,0))
            rod('Torque pin',pt-dy,pt+dy,.044*r,'steel','gear',k)
        rod('Oleo gland',leg.lerp(p,.097),leg,.232*r,'steel','gear',k)
        if not front:
            # Follow the leg to the stationary brake fitting, outside the tyre sweep.
            off=Vector((-.184*r,0,0))
            rail('Brake hose',[p.lerp(leg,.32)+off,leg+off,q,link+off],.018*r,'rubber','gear',k)
    if XJET:
        rod("Fork trunnion",link,hub,.05*r,"steel","gear",k)
    for sign in [] if XJET else [1, -1]:
        offset = Vector((0, sign * (half + (.026 if MODEL=='citation' else max(.018,.084*r))), 0))
        rail("Fork", [link, link + offset, hub + offset], r * 0.056, "steel", "gear", k)
    rod(
        "Axle",
        hub - Vector((0, half + (.036 if MODEL=='citation' else max(.035,.14*r)), 0)),
        hub + Vector((0, half + (.036 if MODEL=='citation' else max(.035,.14*r)), 0)),
        0.029,
        "trim",
        "gear",
        k,
    )
    key = "wheel_" + tag
    joint(key, hub, (0, 1, 0), tau * 5, "wheels", "gear", parent=k)
    for delta in [-0.64, 0.64] if dual else [0]:
        centre = hub + Vector((0, delta * wheelwidth, 0))
        rows = []
        for u in span(0, tau, 48)[:-1]:
            rows.append(
                [
                    centre + Vector((cos(u) * r * f, off * wheelwidth, sin(u) * r * f))
                    for f, off in [
                        (0.45, -0.4),
                        (0.704, -0.5),
                        (0.88, -0.47),
                        (0.98, -0.29),
                        *([(1,0)] if MODEL=="citation" else [(.998,-.131),(.978,-.111),(.978,-.088),(1,-.067),(1,.067),(.978,.088),(.978,.111),(.998,.131)]),
                        (0.98, 0.29),
                        (0.88, 0.47),
                        (0.704, 0.5),
                        (0.45, 0.4),
                    ]
                ]
            )
        rows.append(rows[0])
        surface("Tyre " + tag, rows, "rubber", "gear", key, True)
        for sign in ([int(delta>0)*2-1] if XJET else [1, -1]):
            q = centre + Vector((0, sign * wheelwidth * 0.48, 0))
            if MODEL!='citation':
                if XJET:rod("Inside hub face",centre,centre-Vector((0,sign*wheelwidth*.406,0)),r*.482,"steel","gear",key)
                rod('Hub ring',q,q+Vector((0,sign*.002,0)),r*.423,'steel','gear',key)
                rod('Grease cap',q,q+Vector((0,sign*.007,0)),r*.202,'trim','gear',key)
            rod("Hub", centre, q, r * 0.487, "white", "gear", key)
            for n in range(6):
                v = q + Vector((r * 0.316 * cos(tau * n / 6), 0, r * 0.316 * sin(tau * n / 6)))
                rod("Lug", v, v + Vector((0, sign * 0.005, 0)), r * 0.058, "trim", "gear", key)


def demo():
    for key, r in d.RIG.items():
        ob = r["object"]
        ob.animation_data_clear()
        ch = r["channel"]
        ob["control"] = ch or "rpm"
        if "rpm" in r:
            steps = [(0, 0), (2.4, 2.4), (5, 2.4)]
        elif ch == "gear":
            m = r["motion"]
            steps = m + [(2.25 - t, v) for t, v in reversed(m)]
        elif ch == "wheels":
            steps = [(0, 0), (0.38, 0.3)]
        elif ch == "reverse":
            steps = [(0, 0), (2.5, 0), (3, 1), (3.6, 0)]
        elif LONG and ch == "cargo_aft":
            # Match the viewer's push, lift, lower and reseat phases in both exports.
            steps = [(0, 0), (3.7 + 0.7 * UNSEAT, 0), (4.4, 1), (5 - 0.6 * UNSEAT, 0), (5, 0)]
            for panel in d.OBJECTS:
                if panel.get("joint") != key:
                    continue
                panel.animation_data_clear()
                for t, v in [(0, 0), (3.7, 0), (steps[1][0], 1), (steps[3][0], 1), (5, 0)]:
                    panel.location = Vector(panel["slide"]) * v
                    panel.keyframe_insert("location", frame=1 + 60 * t)
        elif ch in ("engine_access", "fan_cowl", "service_door", "cabin_doors", "cargo_aft"):
            steps = [(0, 0), (3.7, 0), (4.4, 1), (5, 0)]
        elif ch == "steer":
            steps = [(0, 0), (2.4, 0), (2.8, 1), (3.2, -1), (3.6, 0)]
        else:
            steps = [
                (0, 0),
                (0.93, 1),
                (1.67, -1 if ch in ("ailerons", "elevators", "rudder") else 1),
                (2.25, 0),
            ]
        if CJ and ch=="cabin_doors":
            # Key both legs of the stair on their own segment of door travel.
            a0,a1=(.45,.8) if key=="upper_steps" else (.75,1) if key=="lower_steps" else (0,.43)
            steps=[(0,0),(3.7+.7*a0,0),(3.7+.7*a1,1),(5-.6*a1,1),(5-.6*a0,0),(5,0)]
        c.keyframe_joint(r, steps)
        if 'travel' in r:
            for t,value in steps:
                ob.location=Vector(r['pivot'])+Vector(r['travel'])*value
                ob.keyframe_insert('location',frame=1+60*t)
    return 301


labels = dict(
    gear=("起落架", "Landing gear", "降着装置"),
    wheels=("機輪旋轉", "Wheel rotation", "車輪回転"),
    steer=("前輪轉向", "Steering", "前輪操向"),
    slats=("前緣縫翼","Leading edge slats","前縁スラット"),
    lift_dump=("地面擾流板","Ground spoilers","グラウンドスポイラー"),
    attenuator=("推力衰減板","Thrust attenuators","推力減衰板"),
    flaps=("襟翼（含地面位置）","Flaps incl. ground","フラップ（地上位置含む）") if CJ and ID!="cj4" else ("襟翼", "Flaps", "フラップ"),
    spoilers=("上下減速板", "Split speed brakes", "上下エアブレーキ")
    if SPLIT
    else ("擾流板", "Spoilers", "スポイラー"),
    ailerons=("副翼", "Ailerons", "補助翼"),
    rudder=("方向舵", "Rudder", "方向舵"),
    elevators=("全動平尾", "Stabilator", "全遊動式水平尾翼")
    if PILOT
    else ("升降舵", "Elevators", "昇降舵"),
    trim=("配平", "Trim", "トリム"),
    pitch=("槳距", "Blade pitch", "プロペラピッチ"),
    reverse=("反推", "Reverse", "逆推力"),
    fan_cowl=("風扇整流罩", "Fan cowls", "ファンカウル"),
    crew_door=("前艙門", "Front door", "前部ドア"),
    service_door=("上艙門", "Upper door", "上部ドア"),
    cabin_doors=("下艙門與踏階", "Lower door & steps", "下部ドアとステップ")
    if PA
    else ("客艙門", "Cabin door", "客室ドア"),
    cargo_aft=("行李門", "Baggage hatch", "荷物扉"),
    engine_access=("引擎檢查蓋", "Cowl access", "点検口"),
)
hull()
gear(0, "N")
for side, tag in SIDES:
    wing(side, tag)
    gear(side, tag)
    if JET:
        turbofan(side, tag)
if TRI:
    center_engine()
if not JET:
    propeller()
empennage()
if lines or POCKET:
    from light_wells import main_bay
    bpy.context.view_layer.update()
    skin = [o for o in d.OBJECTS if o.name.startswith((
        'Leading edge','Centre box','Wing box','Rear spar','Cabin loft','Wing belly fairing'))]
    for side,tag in SIDES:
        main_bay(skin,side,X(M),M,tyre,track,main_height(),TWIN_MAIN,wp,chord,mesh)
if lines:
    from airframe_parts import prepare_skin
    prepare_skin()
else:
    d.recalc_normals()
ctrl = [
    (i, tr(*v), -1 if i in ["steer", "elevators", "ailerons", "rudder", "trim"] else 0)
    for i, v in labels.items()
    if any(r["channel"] == i for r in d.RIG.values())
]
eng = (X(a.turbine[0]), *a.turbine[1:3]) if JET else (X(start), 0, a.prop[3])
anchors = dict(
    engine=eng,
    cockpit=point(roof, 0.6),
    windshield=point(a.glass[0] + 0.22, 1.28),
    fuselage=point(0.45 * L, 1.57),
    wing=wp(TIP * 0.53, 0.5, 1, 1),
    wingtip=wp(TIP - a.wing[-1], 0.32, 1, 1),
    vstab=(X(a.tail[1]), 0, H * 0.87),
    hstab=(X(L - 0.81), a.tail[3] * 0.63, a.tail[4]),
    gear=(X(M), track / 2, tyre),
)
opts = dict(
    wheelRadius=tyre * c.SCALE,
    wheelCycleTurns=5,
    fixedGear=FIXED,
    betaProp=TURBOPROP,
    takeoffFlaps=15/a.angle if CJ or XJET else 0.36,
)
if CJ or XJET:
    opts["flapDegrees"]=a.angle
    opts["flightFlapLimit"]=35
if XJET:opts["noseSteering"]=dict(tiller=80,pedals=12,limit=92)
if MODEL=="citationlat":
    # 680A Specification & Description (PDF p. 13). Nose wheel angles, in degrees.
    opts["noseSteering"] = dict(tiller=81, pedals=7, limit=85)
if not JET:
    opts["propellerBlades"] = a.prop[0]
c.SCALE = 12 / L
for ob in d.OBJECTS:ob['modelLabel']=True
if JET:
    for ob in d.OBJECTS:
        ob['modelLabel']=True
        if ob.name.startswith('Main wheel pocket cove'):
            for v in ob.data.vertices:
                s,w,z=chord(abs(v.co.y))
                v.co.x=max(v.co.x,X(s+.72*w))
    from airliner_detail import set_pivot
    for side in [-1,1]:
        name='nose_door_'+str(side)
        set_pivot(name,(0,0,-.088))
        d.RIG[name]['travel']=(0,side*.16,0)
lo, hi = d.export_model(
    MODEL, MODEL, "SKY ARCHIVE / " + ('Citation 560XL / XLS+' if MODEL=='citation' else ID) + " / " + a.engine, ctrl, anchors, demo, takeoff=opts
)
assert max(abs(hi[0] - lo[0] - L), abs(hi[1] - lo[1] - B), abs(hi[2] - H), abs(lo[2])) < 0.042, (lo, hi)
