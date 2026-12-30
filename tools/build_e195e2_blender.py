"""Original E2 exteriors. Metre stations follow Embraer APM 5824 figs. 2.1 and 2.2."""
import math
import sys
from pathlib import Path
from functools import partial

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_a321neo_blender as panels
import build_dreamlifter_blender as d
import build_concorde_blender as c

E190 = sys.argv[-1]=='e190e2'
MODEL = 'e190e2' if E190 else 'e195e2'
# Different plugs forward and aft of the wing, measured from the gear and door stations.
SHIFT = 2.94 if E190 else 0
SHORTER = 5.27 if E190 else 0
LENGTH = 36.33 if E190 else 41.60
TIP = 16.86 if E190 else 17.56
FIN = 10.72 if E190 else 10.62
X = lambda s: LENGTH/2-s
rad = math.radians
UP, DOWN = d.UP, d.DOWN
# Radius, centre height and half-height derived from front and side elevations.
HULL = [(0,.025,2.52,.03),(.18,.34,2.55,.24),(.7,.67,2.63,.49),
        (1.55,.99,2.79,.78),(2.3,1.23,2.98,1.10),(3.1,1.42,3.16,1.43),
        (4.3,1.50,3.25,1.58),(6,1.51,3.25,1.62),(32.9,1.51,3.25,1.62),
        (35.2,1.38,3.35,1.49),(37.6,1.04,3.67,1.09),(39.7,.62,3.91,.65),
        (41.2,.19,4.08,.23),(41.60,.044,4.10,.085)]
BELLY = [(11.7,.9,2.18,.06),(14.3,1.63,2.14,.52),(17.7,1.76,2.10,.71),
         (21.6,1.76,2.10,.71),(24.5,1.58,2.17,.47),(26.2,1,2.28,.09)]
NOSE = (1.82,5.02,.49)
MAIN = (19.08-SHIFT,20.88-SHIFT,3.81)
HULL = [(s-SHORTER if s>30 else s,r,z,h) for s,r,z,h in HULL]
BELLY = [(s-SHIFT,r,z,h) for s,r,z,h in BELLY]


def loft(name,profile,material):
    return c.loft(name,[(X(s),y,z,h) for s,y,z,h in c.sampled(profile,.24)],
                  d.M[material],'fuselage',sides=64)


def shell(s,angle,side,offset=.012):
    y,z,h=c.profile(HULL,s)
    return Vector((X(s),side*(y+offset)*math.cos(rad(angle)),z+(h+offset)*math.sin(rad(angle))))


def glazing(name,quad,side,part,material='glass'):
    # Tessellate on the compound nose curvature so the pane cannot sink into the shell.
    points=[]
    for i in range(9):
        u=i/8
        for j in range(7):
            v=j/6
            weights=((1-u)*(1-v),u*(1-v),u*v,(1-u)*v)
            s,angle=[sum(q[k]*w for q,w in zip(quad,weights)) for k in (0,1)]
            points.append(shell(s,angle,side,.021))
    d.mesh(name,points,d.grid_faces(9,7,False,False),material,part)


def flight_deck_window(side, front, *, brow=3.62, post_base=2.38, side_end=3.76, low_corner=.07):
    # The front and sliding panes meet at a raked post. Set their sill and
    # header in elevation: interpolating polar angles makes the side glass taper away.
    def point(u,v):
        z=brow+.60*v
        post=post_base+.45*v
        if front:
            _,centre,h=c.profile(HULL,post-.065)
            outer=math.degrees(math.asin((z-centre)/h))
            angle=88.6+(outer-88.6)*u
            lo,hi=1.4,post
            for _ in range(20):
                s=(lo+hi)/2
                _,centre,h=c.profile(HULL,s)
                if centre+h*math.sin(rad(angle))<z: lo=s
                else: hi=s
            s=(lo+hi)/2
        else:
            s=post+(side_end-.16*v-post)*u
            z-=low_corner*u*(1-v)
            _,centre,h=c.profile(HULL,s)
            angle=math.degrees(math.asin((z-centre)/h))
        return shell(s,angle,side,.014)

    # Rounded corners and sampled straight edges keep the seal on the nose skin.
    rim=[]
    rx,ry=(.045,.083) if front else (.072,.13)
    for cx,cy,a in [(1-rx,ry,-90),(1-rx,1-ry,0),(rx,1-ry,90),(rx,ry,180)]:
        arc=[(cx+rx*math.cos(rad(a+18*k)),cy+ry*math.sin(rad(a+18*k))) for k in range(6)]
        if rim:
            x,y=rim[-1]
            rim.extend((x+(arc[0][0]-x)*k/8,y+(arc[0][1]-y)*k/8) for k in range(1,8))
        rim.extend(arc)
    x,y=rim[-1]
    rim.extend((x+(rim[0][0]-x)*k/8,y+(rim[0][1]-y)*k/8) for k in range(1,8))
    def ring(scale):
        return [point(.5+(u-.5)*scale,.5+(v-.5)*scale) for u,v in rim]

    name='Front windshield' if front else 'Sliding side window'
    part='windshield' if front else 'cockpit'
    n=len(rim)
    faces=d.grid_faces(6,n,caps=False)
    faces.extend((5*n+j,5*n+(j+1)%n,6*n) for j in range(n))
    glass=[p for k in (.94,.80,.64,.48,.32,.16) for p in ring(k)]+[point(.5,.5)]
    d.mesh(name,glass,faces,'glass',part)
    d.mesh(name+' seal',ring(1)+ring(.94),d.grid_faces(2,n,caps=False),'trim',part)


def opening_door(hull, key, station, width, sill, height, side, cargo=False, inward=False, stairs=False):
    # Cut a recessed opening with jambs and an inner wall so the open door reveals a hold.
    top = sill + height
    depth=max(2.08,max(row[1] for row in HULL))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(X(station+width/2),side*(.32+depth/2),(sill+top)/2))
    cutter = bpy.context.object
    cutter.dimensions = (width,depth,height)
    bpy.context.view_layer.objects.active = hull
    cut = hull.modifiers.new(key,'BOOLEAN')
    cut.operation = 'DIFFERENCE'
    cut.object = cutter
    bpy.ops.object.modifier_apply(modifier=cut.name)
    bpy.data.objects.remove(cutter, do_unlink=True)

    def skin(s,z):
        radius,centre,h = c.profile(HULL,s)
        return Vector((X(s),side*radius*math.sqrt(1-((z-centre)/h)**2),z))

    mid = station+width/2
    if stairs:
        hinge=skin(mid,sill)+Vector((0,side*.035,0))
        d.joint(key,hinge,(1,0,0),-side*rad(126),'cabin_doors','fuselage')
        for j in range(7):
            z=sill+height*(j+.925)/7.42
            p=skin(mid,z)
            d.extrude('Airstair tread '+str(j),[(X(station+dx),p.y-side*dy,z-.51*dy)
                      for dx,dy in ((.08,.05),(width-.08,.05),(width-.08,.29),(.08,.29))],
                      (0,0,.045),'trim','fuselage',key)
    elif cargo:
        if inward:
            # 737 MAX: top hinge within the skin thickness. Stow the curved leaf
            # under the cabin floor, with its upper and lower edges level.
            upper = skin(mid,top-.012)
            lower = skin(mid,sill+.012)
            hinge = upper - Vector((0,side*.018,0))
            travel = -math.atan2(upper.z-lower.z,abs(upper.y-lower.y))
        else:
            hinge = skin(mid,top) + Vector((0,side*.025,.012))
            travel = rad(153)
        d.joint(key,hinge,(1,0,0),side*travel,key,'fuselage')
    else:
        # A linked arm carries the door forward, leaving the inner face towards the cabin.
        channel = 'cabin_doors'
        arm = key+'_arm'
        post = skin(station+.065,sill+height*.53)
        end = post-Vector((width*.65,0,0))
        d.joint(arm,post,UP,-side*rad(151),channel,'fuselage')
        c.rod('Door hinge arm '+key,post,end,.032,d.M['steel'],'fuselage',arm)
        d.joint(key,end,UP,side*rad(151),channel,'fuselage',arm)
    # A narrow reveal separates the detachable curved skin from the stationary jamb.
    rows = 17
    points = []
    for j in range(rows):
        z = sill+.012+(height-.024)*j/(rows-1)
        for s,depth in [(station+.012,0),(station+width-.012,0),
                        (station+width-.012,.027),(station+.012,.027)]:
            p = skin(s,z)
            p.y -= side*depth
            points.append(p)
    d.mesh('Door skin '+key,points,d.grid_faces(rows,4),'white','fuselage',key)
    grip = skin(mid,sill+height*.42)+Vector((0,side*.009,0))
    c.rod('Handle '+key,grip-Vector((.085,0,0)),grip+Vector((.085,0,0)),
          .015,d.M['trim'],'fuselage',key)
    backing = [(X(s),side*.324,z) for s,z in
               [(station,sill),(station+width,sill),(station+width,top),(station,top)]]
    d.mesh('Inner liner '+key,backing,[(0,1,2,3)],'dark','fuselage')


def body():
    fuselage=loft('Pressure shell',HULL,'white')
    belly=loft('Wing body fairing',BELLY,'white')
    panels.open_wheel_bay(fuselage,*NOSE,3.23)
    for obj in (fuselage,belly):
        panels.open_wheel_bay(obj,*MAIN,3.23)
    for side in (-1,1):
        flight_deck_window(side,front=True)
        flight_deck_window(side,front=False)
        exit_stations=(14.06,) if E190 else (16.35,17.35)
        for i in range(29 if E190 else 36):
            s=6.54+i*.735
            if (13.86<s<15.12 if E190 else 16.1<s<18.15): continue
            p=[shell(s+.136*math.cos(rad(a)),14+7.4*math.sin(rad(a)),side,.017) for a in range(0,360,12)]
            d.mesh('Passenger window',p,[tuple(range(len(p)))],'glass','fuselage')
        for station in exit_stations:
            low=1
            for a,b,l,h in [(station,station+.025,low,49),(station+.84,station+.865,low,49),
                             (station,station+.865,48,49),(station,station+.865,low,low+1)]:
                glazing('Exit seal',[(a,l),(b,l),(b,h),(a,h)],side,'fuselage','trim')
        tag = 'L' if side==1 else 'R'
        opening_door(fuselage,'front_'+tag,4.71 if side==1 else 4.27,
                     .94 if side==1 else .75,2.79,1.82,side)
        opening_door(fuselage,'aft_'+tag,32.87-SHORTER,.75,2.83,1.76,side)
    opening_door(fuselage,'cargo_fwd',6.82,1.00,1.82,.90,-1,True)
    opening_door(fuselage,'cargo_aft',29.83-SHORTER,.98,2.08,.87,-1,True)


def guides(w,guide,tag,i,u,v,stroke,front,end):
    # Translate the guides independently of slat rotation, keeping the back
    # of each rod inside the torsion box throughout the stroke.
    for f in (.22,.78):
        y=u+(v-u)*f
        a=w.point(y,front)
        b=w.point(y,end)-Vector((stroke+.08,0,0))
        rod=c.rod(f'Slat guide {tag} {i}',a,b,.015,d.M['steel'],'wing',guide,sides=10)
        rod['slide']=(stroke,0,-.017 if E190 else -.047)


def wing(side):
    tag='L' if side==1 else 'R'
    le=lambda y:14.56-SHIFT+.548*y+max(0,y-15.45)*.49
    te=lambda y:21.13-SHIFT+.011*y+max(0,y-5.6)*.325
    w=d.Surface(le,te,lambda y:2.63+.083*y,lambda y:.134-.0033*y,(0,1,0),UP,side)
    box=w.spoiler_box('Wing torsion box '+tag,[.85,1.55,3.9,5.6,10,13.1,15.45],.169,.70,'white',
                      ((2.03,4.33),(4.40,5.94),(6.08,8.58),(8.65,10.44),(10.51,12.18)),.48,.657)
    panels.open_wheel_bay(box,*MAIN,2.73)
    w.solid('Root nose',[.85,1.82],0,.168,'white','wing')
    w.solid('Pylon leading edge '+tag,[4.65,5.12],0,.168,'white','wing')
    root=w.solid('Root trailing edge',[.85,1.82],.701,1,'white','wing')
    panels.open_wheel_bay(root,*MAIN,3.23)
    if E190:
        guide='leading_edge_tracks_'+tag
        d.joint(guide,w.point(6,.15),(0,1,0),0,'slats','wing')
    for i,(u,v) in enumerate(((1.96,4.54),(5.18,7.88),(7.94,11.66),(11.72,15.45))):
        key=f'slat_{tag}_{i}'
        a,b=w.point(u,.12),w.point(v,.12)
        d.joint(key,a,b-a,rad(19),'slats','wing',probe=w.point((u+v)/2,0),want=DOWN)
        sections = [u,5.6,v] if u<5.6<v else [u,v]
        ob=w.solid(key,sections,0,.158,'control','wing',key)
        panels.move_panel(ob,key,(.30,0,-.07))
        if E190: guides(w,guide,tag,i,u,v,.30,.146,.169)
    for i,(u,v,hinge) in enumerate(((1.87,5.58,.88),(5.64,12.27,.80))):
        key=f'flap_{tag}_{i}'
        fixed=w.solid('Rear spar '+tag,[u,v],.701,hinge-.012,'white','wing')
        panels.open_wheel_bay(fixed,*MAIN,2.70)
        flap=w.hinged(key,u,v,hinge,rad(32),'flaps','wing','control',DOWN)
        panels.move_panel(flap,key,(-.42,0,-.07))
        for y in ((4.15,) if i==0 else (7.6,10.65)):
            panels.flap_fairing(w,y,flap,hinge)
    w.hinged('aileron_'+tag,12.36,15.45,.715,rad(19),'ailerons','wing','control',UP if side==1 else DOWN)
    for i,(u,v) in enumerate(w.spoiler_spans):
        w.spoiler(f'spoiler_{tag}_{i}',u,v,.48,.657,43)
    tip=d.Surface(le,lambda y:te(15.45)+(le(TIP)+.065-te(15.45))*(y-15.45)/(TIP-15.45),
                  w.height,w.tc,(0,1,0),UP,side)
    tip.solid('Swept raked tip '+tag,[15.46,16.155 if E190 else 16.5,TIP-.41,TIP],0,1,'white','wingtip')


def tail(*, e175=False,classic190=False,root_height=4.48):
    fin=d.Surface(lambda z:34.48-SHORTER+.86*(z-4.4),lambda z:39.55-SHORTER+.265*(z-4.4),
                  lambda z:0,lambda z:.093-.005*(z-4.4),UP,(0,1,0))
    fin.solid('Vertical fin',[4.38,5.2,8.8,FIN],0,.715,'blue','vstab')
    fin.hinged('rudder',root_height,FIN,.729,rad(25),'rudder','vstab','control',(0,1,0))
    # Embraer APM 2259 / 5824 §2.2.9. Gross planform includes the portion
    # inside the tail cone. Reconstruct the root from the tabulated area.
    span = 6.04 if classic190 else 5.0 if e175 else 4.92
    tip = 1.42 if e175 else 1.46
    root = (26 if classic190 else 23.25)/span - tip
    leading = 41.60-SHORTER-(5.36 if e175 else 5.25)
    sweep = (3.32 if e175 else 3.26)/span
    level = 3.69 if e175 else 3.94
    for s in (-1,1):
        h=d.Surface(lambda y:leading+sweep*y,
                    lambda y:leading+root+(sweep+(tip-root)/span)*y,
                    lambda y:level+.13*y,lambda y:.107-.008*y,(0,1,0),UP,s)
        tag='L' if s==1 else 'R'
        key='trim_'+tag
        d.joint(key,h.point(.45,.36),(0,1,0),rad(5),'trim','hstab')
        h.solid('Horizontal stabilizer '+tag,[.34,1.12,3,span-.20],0,.697,'white','hstab',key)
        h.solid('Stabilizer tip '+tag,[span-.196,span],0,1,'white','hstab',key)
        h.solid('Stabilizer inboard '+tag,[.34,1.09],.70,1,'white','hstab',key)
        h.hinged('elevator_'+tag,1.16,span-.26,.717,rad(23),'elevators','hstab','control',DOWN,parent=key)


def engine(side,*,cf34=False,installation=None,target=False,suffix="",reverse=True,fixed_pipe=False):
    pos=(X(10.25),4.15*side,1.28) if cf34 else (X(13.46-SHIFT),4.87*side,1.76)
    # CF34-8E fan diameter 46.2 in. Its core projects behind a shorter bypass duct.
    radial=.632 if cf34 else 1
    axial=.815 if cf34 else 1
    count=28 if cf34 else 18
    inlet='CF34' if cf34 else 'PW1900G'
    if installation:
        pos,inlet,diameter,axial,count,pylon=installation
        radial=diameter/(2*.9271)
    def section_size(profile):
        return [(length*axial,r*radial) for length,r in profile]
    x,y,z=pos
    tag='L' if side==1 else 'R'
    tag+=suffix
    def shell_ring(name,profile,mat,joint=None):
        return d.revolve(name+' '+tag,pos,section_size(profile),mat,'engine',joint,sides=64)
    shell_ring(inlet+' inlet lip',[(.18,1.01),(.035,.985),(0,1.055),(.045,1.14),(.19,1.205)],'steel')
    # Keep the service lines proud of the FJ44 casing under the outer door.
    shell_ring('Fan casing',[(.20,1.12),(.37,1.072),(.62,1.065),(1.42,1.049),(2.03,1.048)]
               if fixed_pipe else [(.20,1.12),(.62,1.15),(1.42,1.13),(2.03,1.09)],'trim')
    shell_ring('Fan duct',[(.18,1.015),(.47,.95),(.70,.95)],'dark')
    profile=[(.20,1.206),(.65,1.27),(1.38,1.28),(2.035,1.235)]
    for half in (-1,1):
        key=f'cowl_{tag}_{half}'
        hinge=(x-.20*axial,y+half*.29*radial,z+1.27*radial)
        d.joint(key,hinge,(1,0,0),half*rad(41 if inlet=='CF34-10E' else (3 if half==-side else 49) if inlet in ('CF34-8C','CF34-3A1','CF34-3B1') else (18 if half==-side else 49) if inlet=='CF34-10A' else 31 if inlet=="GE9X" else 37 if inlet in ('GE9X','GE90','CF6-80C2','GEnx-1B') else 55),'fan_cowl','engine')
        # Upright fixed spine between hinges. Outer and inner skins close each shell edge.
        for start,stop,moving in [(0,13,False),(13.6,179.45,True)]:
            vertices=[]
            for depth,radius in section_size(profile):
                angles=[rad(start+(stop-start)*n/32) for n in range(33)]
                section=[(a,radius) for a in angles]+[(a,radius-(.011 if fixed_pipe else .016 if inlet=="HF120" else .025)) for a in reversed(angles)]
                vertices.extend((x-depth,y+half*r*math.sin(a),z+r*math.cos(a)) for a,r in section)
            d.mesh(('Fan cowl ' if moving else 'Nacelle spine ')+key,vertices,d.grid_faces(4,66),
                   'white','engine',key if moving else None)
    k=c.rotor('fan_'+tag,pos,42)
    blades=[(.56,.22,-.11),(.41,.915,-.045),(.45,.9271,.13),(.61,.29,.16)]
    c.rotor_blades('Swept fan '+tag,pos,[(x*axial,r*radial,a*radial) for x,r,a in blades],
                   count,.018,d.M['steel'],k)
    cone=[(.22,.009),(.32,.16),(.59,.272),(.69,.28)]
    marked=inlet in ('CFM56-7B','CFM56-5C','Trent 500','Trent 900','RB211','CF34-10E','Trent 7000','GE90','GE9X','GEnx-1B','CF6-80C2')
    shell_ring('Spinner',cone,'dark' if marked else 'steel',k)
    if marked:
        # Paint follows the conical profile and shares the fan pivot.
        stripe=[]
        for i in range(121):
            t=i/120
            for r in (.012+.24*t,.044+.214*t):
                for (x0,r0),(x1,r1) in zip(cone,cone[1:]):
                    if r<=r1:
                        depth=x0+(x1-x0)*(r-r0)/(r1-r0)
                        break
                a=1.6-7.75*t
                stripe.append((x-depth*axial+.002,y+(r+.002)*radial*math.cos(a),
                               z+(r+.002)*radial*math.sin(a)))
        d.mesh('Spinner spiral '+tag,stripe,d.grid_faces(121,2,False,False),'white','engine',k)
    shell_ring('Core and exhaust',[(.69,.99),(.72,.04),(1.96,.91),(2.68,.89),(3.36,.74),(3.95,.43),(4.05,.04)],'dark')
    if fixed_pipe:
        # Original 525 series. Single circular mixed nozzle, without bucket doors.
        shoulder,exit_radius={"FJ44-1A":(3.57,.684),"FJ44-2C":(3.73,.723),
                              "FJ44-3A":(3.91,.754),"FJ44-4A":(4.04,.796)}[inlet]
        shell_ring("Aft nacelle",[(2.04,1.235),(2.36,1.234),(2.92,1.201),(shoulder,1.095),
                   (4.29,.94),(4.78,exit_radius+.069)],"white")
        shell_ring("Tailpipe rim",[(4.77,exit_radius+.063),(4.92,exit_radius+.031),
                   (5.21,exit_radius),(5.21,exit_radius-.036)],"steel")
        shell_ring("Nozzle liner",[(5.21,exit_radius-.036),(4.22,exit_radius-.053),(4.18,.044)],"dark")
        shell_ring("Nozzle centrebody",[(4.17,.288),(4.42,.244),(4.77,.091),(4.844,.012)],"trim")
        return
    if target:
        # Two opposed buckets at the nozzle, rotating about transverse pins.
        shell_ring('Bypass duct',[(2.06,1.235),(3.20,1.165),(3.93,1.025),(3.99,.986)],'white')
        shell_ring('Tailpipe',[(3.96,.94),(4.05,.85),(4.07,.813)],'steel')
        shell_ring('Exhaust liner',[(4.055,.839),(4.05,.01)],'dark')
        for sign in (1,-1):
            key=f'bucket_{tag}_{sign}'
            pivot=(x-5.51*axial,y,z)
            d.joint(key,pivot,(0,1,0),-sign*rad(87),'reverse','engine')
            vertices=[]
            for depth,radius in section_size([(4.02,1.025),(4.75,.976),(5.51,.895),(5.48,.845)]):
                for i in range(41):
                    a=math.pi*(.006+.988*i/40)
                    vertices.append((x-depth,y+radius*math.cos(a),z+sign*radius*math.sin(a)))
            d.mesh('Target door '+key,vertices,d.grid_faces(4,41,False,False),'white','engine',key)
        return
    if inlet=='CFM56-5C':
        # A340-200/300 AC 7-2 and Airbus Safety First 03, pp. 1-2.
        # Four sector doors around the fan duct. The pins stay on the
        # fixed beams, with the forward lip swinging away from the core.
        assert reverse and installation
        def pt(s,r,t):
            return (x-s*axial,y+r*radial*math.sin(t),z+r*radial*math.cos(t))
        def panel(name,outline,a,b,mat,hinge=None):
            verts=[pt(s,r,a+(b-a)*j/22) for s,r in outline for j in range(23)]
            d.mesh(name+' '+tag,verts,d.grid_faces(len(outline),23,False,False),mat,'engine',hinge)
        shell_ring('Reverser forward flange',[(2.051,1.231),(2.102,1.227),(2.102,1.155)],'white')
        for i in range(4):
            t=math.pi*(.25+i*.5)
            key=f'reverse_{tag}_{i}'
            d.joint(key,pt(2.97,1.007,t),(0,-math.cos(t),math.sin(t)),rad(42),'reverse','engine')
            profile=[(2.12,1.225),(2.58,1.197),(2.97,1.158),(3.133,1.138)]
            cross=profile+[(s,r-.045) for s,r in reversed(profile)]+profile[:1]
            panel('Pivot door',cross,t-.541,t+.541,'white',key)
            a,b=t+.55,t+math.pi/2-.55
            panel('Fixed reverser beam',[(2.103,1.227),(2.58,1.197),(3.19,1.131)],a,b,'white')
            panel('Beam lining',[(2.12,1.16),(3.19,1.06)],a+.034,b-.034,'trim')
        shell_ring('Common nozzle',[(3.19,1.131),(3.53,1.103),(4.06,1.03),(4.65,.852)],'white')
        shell_ring('Exhaust rim',[(4.65,.852),(4.73,.821),(4.73,.779)],'steel')
        shell_ring('Exhaust liner',[(4.73,.779),(4.04,.695),(3.87,.44)],'dark')
        shell_ring('Exhaust cone',[(3.92,.36),(4.32,.21),(4.54,.018)],'steel')
        d.extrude('Engine pylon '+tag,[(x-a,y,b) for a,b in pylon],(0,.345*radial,0),'white','engine')
        return
    k='reverse_'+tag
    if reverse:d.joint(k,pos,(1,0,0),0,'reverse','engine')
    else:k=None
    # The top strip is fixed to the pylon. Only the surrounding sleeve translates.
    sleeve_profile=[(2.06,1.231),(2.61,1.20),(3.31,1.036),(3.46,.94),(3.44,.916)]
    for start,stop,name,hinge in [(13,347,'Translating sleeve' if reverse else 'Fixed bypass nozzle',k),(-12.6,12.6,'Reverser spine',None)]:
        count=1+math.ceil((stop-start)/5)
        angles=[rad(start+(stop-start)*i/(count-1)) for i in range(count)]
        verts=[(x-depth,y+r*math.sin(a),z+r*math.cos(a)) for depth,r in section_size(sleeve_profile) for a in angles]
        if inlet=='GEnx-1B':
            # 787 serrated bypass nozzle shares the sleeve translation.
            for j,a in enumerate(angles):
                for ring in (3,4):
                    idx=ring*count+j
                    bx,by,bz=verts[idx]
                    verts[idx]=(bx-.185*axial*(1+math.cos(18*a))/2,by,bz)
        ob=d.mesh(name+' '+tag,verts,d.grid_faces(len(sleeve_profile),count,False,False),'white','engine',hinge)
        if hinge:
            ob['slide']=(-.45*axial,0,0)
    if reverse:shell_ring('Reverser cascade',[(2.03,1.12),(2.58,1.09)],'trim')
    if installation:
        if pylon:
            d.extrude('Engine pylon '+tag,[(x-a,y,b) for a,b in pylon],(0,.345*radial,0),'white','engine')
        shell_ring('Exhaust cone',[(3.92,.36),(4.16,.21),(4.45,.018)],'steel')
        return
    if cf34:
        d.extrude('Engine pylon '+tag,[(x-.8,y,z+.68),(x-1.48,y,z+.91),
                  (x-3.64,y,2.68),(x-3.58,y,2.27)],(0,.28,0),'white','engine')
        return
    d.extrude('Engine pylon '+tag,[(x-.94,y,z+1.02),(x-1.78,y,z+1.41),(x-5.38,y,2.97),(x-4.05,y,2.60)],
              (0,.34,0),'white','engine')


def strut_panel(tag,side,start,end,inner,outer,profile,opening,*,front,rear):
    # The shallow shield lies outboard of the leg. Its pivot runs fore/aft,
    # unlike the broad transverse gate that used to hang behind both tyres.
    key='main_door_leg_'+tag
    a=Vector((X(start),side*outer,profile(start,outer)))
    b=Vector((X(end),side*outer,profile(end,outer)))
    d.joint(key,a,a-b,side*rad(opening),'gear','gear',motion=d.FOLDING_DOOR_TRAVEL)
    # Narrow the shield toward its foot. The two adjoining cheek panels
    # stay on the wing, closing the unused corners around the extended leg.
    def point(s,y):
        return (X(s),side*y,profile(s,y))
    foot0,foot1=start+front+.09,end-rear-.13
    top0,top1=start+front,end-rear
    def leaf(name,limit0,limit1,other0,other1,hinge):
        pts=[point(limit0,inner),point(other0,inner),point(other1,outer),point(limit1,outer)]
        d.extrude(name,pts,(0,0,.018),'control','gear',hinge)
    leaf(key,foot0,top0,foot1,top1,key)
    leaf('Cheek fore '+tag,start,start,foot0-.014,top0-.014,None)
    leaf('Cheek aft '+tag,foot1+.014,top1+.014,end,end,None)


def exposed_well(tag,side,station,start,end,y0,radius,outer,profile,hinge_z):
    # A tire-sized round opening and an inboard fixed lip. The outer annulus
    # clears the wheel during travel and returns flush at both end stops.
    verts=[]
    for border in (False,True):
        for i in range(64):
            a=i*math.tau/64
            x,y=math.cos(a),math.sin(a)
            if border:
                r=min(((station-start) if x>=0 else (end-station))/max(abs(x),1e-9),
                      ((outer-y0) if y>=0 else (y0-.008))/max(abs(y),1e-9))
            else:
                r=radius
            s,u=station-x*r,y0+y*r
            verts.append((X(s),side*u,profile(s,u)))
    faces=d.grid_faces(2,64,True,False)
    d.mesh('Wheel rim '+tag,verts,faces[32:],'white','gear')
    key='well_arc_'+tag
    d.joint(key,(X(end),0,hinge_z),(0,1,0),rad(90),'gear','gear',
            motion=[(0,0),(.14,1),(.83,1),(1,0)])
    d.mesh('Wheel rim outer '+tag,verts,faces[:32],'control','gear',key)


def gear(*,compact=False,track_override=None):
    # The E175 has a 5.20 m main track and smaller wheels. Keep its
    # trunnions, outboard closing panels and stowed tyres in the same bay.
    track_half,axle_z,nose_station=(2.60,.435,4.13) if compact else (3.365,.53,4.55)
    if track_override:track_half=track_override
    # E175 flap begins at 1.87 m. Keep the rotating rim inboard even at full travel.
    split=1.83 if compact else 2.65
    def underside(s,y):
        if compact:return panels.lower_shell(BELLY,s,min(y,1.35))+.28*max(0,y-1.35)
        if y<=1.51:return panels.lower_shell(BELLY,s,y)
        return 1.74+.29*(y-1.51)
    # The pocket spans the belly and both wing roots. Close the shoulder above
    # the stowed struts where the fuselage cut meets the thin trailing edge.
    for side in (-1,1):
        section=[(0,3.18),(1.25,3.08),(1.55,2.83),(2.05,2.74),
                 (3.45,2.76),(3.81,2.60),(3.81,2.405)]
        if compact:
            section=[(0,2.78),(1.25,2.62),(1.55,2.45),(2.05,2.39),
                     (2.63,2.35),(MAIN[2],2.51 if track_override else 2.34),(MAIN[2],2.08)]
        def shoulder(s,y,z):
            # The fairing drops away beneath the inboard flap, aft of the main trunnion.
            ramp=min(1,max(0,(s-19.78+SHIFT)/.55))*min(1,max(0,(y-1.25)/.50))
            return max(underside(s,y),z-.23*ramp)
        stations=[MAIN[0],19.78-SHIFT,20.33-SHIFT,MAIN[1]]
        verts=[(X(s),side*y,shoulder(s,y,z)) for s in stations for y,z in section]
        d.mesh('Wheel bay shoulder',verts,d.grid_faces(len(stations),len(section),False,False),'white','wing')
        for s in MAIN[:2]:
            verts=[]
            for i in range(33):
                y=MAIN[2]*i/32
                top=next(z+(h-z)*(y-u)/(v-u) for (u,z),(v,h) in zip(section,section[1:]) if u<=y<=v)
                verts.extend([(X(s),side*y,shoulder(s,y,top)),(X(s),side*y,underside(s,y))])
            d.mesh('Wheel bay shoulder jamb',verts,d.grid_faces(33,2,False,False),'white','wing')
    for tag,side in [('nose',0),('L',1),('R',-1)]:
        main=side!=0
        wc=Vector((X(20.26-SHIFT if main else nose_station),side*track_half,axle_z if main else .30))
        pv=Vector((wc.x+(.72 if main else .1),wc.y-side*.35,(2.16 if compact else 2.61) if main else 2.44))
        fold='gear_'+tag
        d.joint(fold,pv,(1,0,0) if main else (0,1,0),rad(90),'gear','gear',probe=wc,
                want=(0,-side,0) if main else d.FWD,motion=d.GEAR_TRAVEL)
        knee=wc+Vector((.65,0,.22)) if main else wc
        c.rod('Upper oleo '+tag,pv,pv.lerp(knee,.64),.122,d.M['trim'],'gear',fold)
        lower = fold
        if not main:
            lower = 'steer_nose'
            d.joint(lower,wc,UP,rad(76),'steer','gear',parent=fold)
        c.rod('Piston '+tag,pv.lerp(knee,.60),knee,.084,d.M['steel'],'gear',lower)
        if main:
            c.rod('Trailing link '+tag,knee,wc,.087,d.M['trim'],'gear',fold)
        c.rod('Drag brace '+tag,pv+Vector((.31,0,0)),pv.lerp(wc,.47),.054,d.M['steel'],'gear',fold)
        wheel='wheel_'+tag
        track=(.215 if compact else .255) if main else .167
        d.joint(wheel,wc,(0,1,0),rad(360 if compact else 180),'wheels','gear',parent=lower)
        c.rod('Axle '+tag,wc-Vector((0,track,0)),wc+Vector((0,track,0)),.073,d.M['steel'],'gear',lower)
        for sign in (-1,1):
            d.wheel(tag,wc+Vector((0,sign*track,0)),wheel,wc.z,(.25 if compact else .29) if main else .195)
    for side,tag in [(1,'L'),(-1,'R')]:
        for label,start,end in [('fwd',NOSE[0],3.85),('leg',3.85,NOSE[1])]:
            door='nose_door_'+label+'_'+tag
            panels.bay_panel(door,start+.012,end-.012,.012,NOSE[2]-.012,side,
                             partial(panels.lower_shell,HULL),-side*87,hinge_outside=True)
            if label=='fwd':
                d.RIG[door]['motion']=[(0,0),(.14,1),(.83,1),(1,0)]
        start,end=MAIN[0]+.012,MAIN[1]-.012
        if compact:
            def lip(s,y):
                return 1.405+.19*max(0,y-1.01)
            exposed_well(tag,side,20.26-SHIFT,start,end,.525+(track_half-2.6),.485,split,lip,2.11)
            def cover(s,y):
                return lip(s,split)+.44*(y-split)
        else:
            inner='main_door_inner_'+tag
            d.joint(inner,(X(end),0,1.99),(0,1,0),rad(93),'gear','gear',
                    motion=[(0,0),(.14,1),(.83,1),(1,0)])
            panels.bay_panel(inner,start,end,.012,split,side,underside,joint=inner)
            cover=underside
        strut_panel(tag,side,start,end,split+.016,MAIN[2]-.012,cover,71 if compact else 80,
                    front=.037,rear=.58)


def ground_demo():
    # The first 61 frames retain the flight-control/retraction sweep for geometry QA.
    for r in d.RIG.values():
        channel = r['channel']
        if channel == 'steer':
            steps = [(0,0),(1,0),(2,0),(2.25,-1),(2.75,1),(3,0)]
        elif channel in ('cargo_fwd','cargo_aft','bulk_door','cabin_doors','fan_cowl','main_cargo','wing_fold'):
            steps = [(0,0),(1,0),(2,0),(2.35,1),(2.65,1),(3,0)]
        elif 'rpm' in r:
            # keyframe_joint's rotor unit is radians per frame at demo RPM.
            steps = [(0,0),(.25,5),(1,50),(2,110),(3,110)]
        else:
            steps = [(2-t,v) for t,v in reversed(r.get('motion',[(0,0),(1,1)]))]
        if channel=='cargo_aft' and r.get('motion'):
            steps=[(0,0),(2,0)]+[(2+.35*t,v) for t,v in r['motion']]+[(3-.35*t,v) for t,v in reversed(r['motion'])]
            r['object'].animation_data_clear()
        c.keyframe_joint(r,steps)
        if channel=='gear' and 'travel' in r:
            for t,v in r['motion']+steps:
                ob=r['object']
                ob.location=Vector(r['pivot'])+Vector(r['travel'])*v
                ob.keyframe_insert('location',frame=1+60*t)
    for ob in d.OBJECTS:
        if 'slide' in ob:
            if d.RIG[ob['joint']]['channel']=='cargo_aft':
                ob.animation_data_clear()
                unseat=ob.get('slideEnd',1)
                for t,v in [(0,0),(2,0),(2+.35*unseat,1),(3-.35*unseat,1),(3,0)]:
                    ob.location=Vector(ob['slide'])*v
                    ob.keyframe_insert('location',frame=1+60*t)
                continue
            ob.location -= Vector(ob['slide'])
            ob.keyframe_insert('location',frame=121)
    return 181


def build():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    c.SCALE=12/LENGTH
    from airliner_detail import wheel
    d.wheel=wheel
    panels.UPDATED=True
    d.X=panels.station_x=X
    d.FOLDING_DOOR_TRAVEL=[(0,1),(.83,1),(1,0)]
    for key,rgb in dict(white=(.90,.94,.97),control=(.79,.85,.89),glass=(.029,.078,.115),
                        trim=(.32,.40,.47),dark=(.045,.056,.072),steel=(.43,.50,.54),
                        blue=(.055,.24,.44),rubber=(.025,.028,.031)).items():
        d.M[key]=c.material(key,rgb,.50 if key=='steel' else 0)
    body()
    for side in (-1,1):
        wing(side)
        engine(side)
    tail()
    gear()
    d.recalc_normals()
    controls=jet_controls()
    stations=dict(cockpit=(3.0,1.1,4.1),windshield=(2.0,.6,4.0),fuselage=(10,0,4.87),
                  wing=(20-SHIFT,9,3.3),wingtip=(24.8-SHIFT-(17.56-TIP),TIP-.56,3.89),engine=(14.5-SHIFT,4.87,1.78),
                  hstab=(38.5-SHORTER,3,4.4),vstab=(38.4-SHORTER,0,8.1),gear=(20.26-SHIFT,3.365,.53))
    anchors={k:(X(s),y,z) for k,(s,y,z) in stations.items()}
    d.export_model(MODEL,MODEL,'SKY ARCHIVE / Embraer '+('E190-E2' if E190 else 'E195-E2'),controls,anchors,ground_demo)


def jet_controls():
    controls=[(k,c.tr('後緣襟翼','Trailing-edge flaps','後縁フラップ') if k=='flaps' else label,low)
              for k,label,low in panels.CONTROLS]
    controls.append(('wheels',c.tr('機輪旋轉','Wheel rotation','車輪回転'),0))
    controls.extend([
        ('steer',c.tr('前輪轉向','Nosewheel steering','前輪操向'),-1),
        ('fan_cowl',c.tr('風扇整流罩','Fan cowl doors','ファンカウル'),0),
        ('cargo_fwd',c.tr('前貨艙門','Forward cargo door','前方貨物扉'),0),
        ('cargo_aft',c.tr('後貨艙門','Aft cargo door','後方貨物扉'),0),
        ('cabin_doors',c.tr('客艙與勤務門','Passenger and service doors','客室・サービス扉'),0)])
    return controls


if __name__=='__main__':
    build()
