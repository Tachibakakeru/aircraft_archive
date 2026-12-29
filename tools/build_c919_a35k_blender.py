"""Original C919, A350-1000 and A330neo exteriors. Blender -b --factory-startup -P this_file -- c919|a35k|a338|a339.

Stations (metres) per COMAC ACAP 02-02/02-09/07-02 and Airbus AC 2-2-0,
2-3-0, 2-9-0 and 7-2-0. Section curves, hinges and timing are illustrative.
"""
import math
import sys
from pathlib import Path
from functools import partial
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_e195e2_blender as jets
from build_e195e2_blender import d,c,panels,rad,UP,DOWN

MODEL=sys.argv[-1] if __name__=='__main__' else 'c919'
NEO=MODEL in ('a338','a339')
SHORT=MODEL=='a338'
NINE=MODEL=='a359'
assert NEO or NINE or MODEL in ('c919','a35k')
WIDE=NEO or NINE or MODEL=='a35k'
SIDES=((1,'L'),(-1,'R'))
def a330_geometry(SHORT):
    # A330 AC (Dec 2025) figs 2-2-0, 2-7-0, 7-2-0. The shorter airframe
    # loses separate plugs ahead and aft of the wing, and gets the taller fin.
    SHIFT=3.195 if SHORT else 0.
    AFT=5.33 if SHORT else 0.
    L,TIP,FIN=(58.82,32.,17.39) if SHORT else (63.66,32.,16.79)
    NLG,BASE,TRACK=6.67,25.375-SHIFT,10.684
    ENGINE=(21.05-SHIFT,9.37,2.63)
    HULL=[(0,.03,4.67,.05),(.25,.63,4.68,.57),(.93,1.27,4.72,1.09),
          (1.78,1.72,4.77,1.48),(2.52,2.06,4.89,1.95),(3.75,2.45,4.98,2.48),
          (5.31,2.742,5.05,2.768),(7.7,2.82,5.08,2.82),(48.8-AFT,2.82,5.11,2.82),
          (52.9-AFT,2.72,5.24,2.725),(56.78-AFT,2.31,5.71,2.24),
          (59.88-AFT,1.57,6.37,1.54),(61.63-AFT,.97,6.89,.96),(62.84-AFT,.32,7.35,.33)]
    BELLY=[(s-SHIFT,r,z,h) for s,r,z,h in
           [(19.48,1.2,3.8,.16),(22,2.97,3.5,1.16),(28,3.47,3.41,1.46),
            (34.2,3.47,3.41,1.46),(36.9,3,3.41,1.17),(39.29,1.57,3.77,.12)]]
    NOSE=(3.04,7.45,.76)
    MAIN=(NLG+BASE-1.88,NLG+BASE+1.88,6.04)
    WHEEL_Z,NOSE_Z=.70,.525
    ROOF,PIVOT=5.24,4.01
    DOORS=(5.85,14.56,32.77,45.63) if SHORT else (5.85,17.74,35.96,50.96)
    CARGO=((9.53,2.70,2.78,1.68),(38.98 if SHORT else 44.36,2.72,2.88,1.68))
    return locals()

AFT=0.
if NEO:
    globals().update(a330_geometry(SHORT))
elif WIDE:
    L,TIP,FIN=73.79,32.375,17.26
    NLG,BASE,TRACK=4.63,32.484,10.734
    ENGINE=(25.78,10.50,2.73)
    # Radius, centre height, vertical semi-axis. Tailcone ends before the stabilizer tip.
    HULL=[(0,.03,4.13,.05),(.32,.73,4.18,.54),(1.12,1.38,4.39,1.06),
          (2.05,1.86,4.81,1.58),(3.08,2.27,5.18,2.21),(4.45,2.68,5.36,2.77),
          (6.8,2.952,5.46,3.035),(9,2.97,5.465,3.045),(58.55,2.97,5.465,3.045),
          (62,2.75,5.63,2.83),(66.5,1.93,6.08,2.07),(70,1.03,6.55,1.12),
          (71.9,.42,6.7,.43),(72.25,.245,6.70,.26)]
    BELLY=[(23,1.36,3.72,.16),(27,3.16,3.61,1.18),(33,3.48,3.47,1.49),
           (39.6,3.48,3.47,1.49),(43.4,3.02,3.57,1.19),(47.6,1.6,3.65,.14)]
    NOSE=(.92,5.39,.79)
    MAIN=(34.89,39.32,6.02)
    WHEEL_Z,NOSE_Z=.635,.525
    ROOF,PIVOT=5.34,4.01
    DOORS=(6.33,22.91,41.94,59.58)
    CARGO=((15.2,2.8,3.12,1.75),(53.8,2.8,3.28,1.75))
    if NINE:
        # AC A350 July 2026 pp. 50-51, 110, 120-123, 472. Do not scale the -1000:
        # identical nose, different plugs, chord, door spacing, bogies and tyre section.
        L,FIN=66.80,17.02
        BASE,TRACK=28.665,10.600
        ENGINE=(21.97,10.50,2.73)
        HULL=[(s-6.99 if s>55 else s,r,z,h) for s,r,z,h in HULL]
        BELLY=[(s-3.81,r,z,h) for s,r,z,h in BELLY]
        MAIN=(31.31,35.28,6.02)
        WHEEL_Z=.70
        DOORS=tuple(x-.575 for x in (6.82,18.86,37.93,52.55))
        CARGO=((11.68-1.455,2.91,3.12,1.76),(47.30-1.425,2.85,3.23,1.75))
else:
    L,TIP,FIN=38.9,17.9,11.95
    NLG,BASE,TRACK=5.28,13.4685,7.62
    ENGINE=(12.08,6.13,2.04)
    HULL=[(0,.026,3.02,.035),(.23,.62,3.06,.45),(.86,1.13,3.18,.93),
          (1.66,1.44,3.46,1.35),(2.43,1.70,3.68,1.78),(3.28,1.87,3.84,2.01),
          (4.95,1.98,3.88,2.08),(29.04,1.98,3.88,2.08),(31.5,1.86,3.96,1.96),
          (34,1.49,4.22,1.54),(36.72,.87,4.62,.91),(38.5,.36,4.81,.38),
          (38.9,.14,4.83,.15)]
    BELLY=[(10,.82,2.65,.20),(13.6,2.05,2.54,.86),(16.6,2.23,2.49,.98),
           (19.55,2.23,2.49,.98),(21.63,2,2.56,.8),(24.42,1.1,2.61,.21)]
    NOSE=(2.21,5.86,.535)
    MAIN=(17.96,19.54,4.32)
    WHEEL_Z,NOSE_Z=.5842,.381
    ROOF,PIVOT=3.57,2.74
    DOORS=(4.65,30.45)
    CARGO=((7.41,1.76,2.07,1.23),(26.04,1.75,2.14,1.22))

def X(s):
    return L/2-s


def windows(side,layout=None,*,post_margin=None):
    # The A350 mask wraps around a third pane. C919 has only two panes per side.
    # Coordinates are measured on the skin at constant sill / header elevations.
    if layout:
        sill,height,posts=layout
    elif NEO:
        sill,height=5.77,.816
        posts=[(2.61,3.27),(3.72,4.1),(4.73,4.54)]
    elif WIDE:
        sill,height=6.02,.86
        posts=[(3.05,3.79),(4.21,4.72),(5.12,5.01)]
    else:
        sill,height=4.24,.73
        posts=[(2.24,2.86),(3.89,3.60)]
    def p(j,u,v,lift):
        z=sill+v*height
        q=[a+(b-a)*v for a,b in posts]
        if j==0:
            _,base,h=c.profile(HULL,q[0])
            ang=90+(math.degrees(math.asin((z-base)/h))-90)*u
            lo,hi=.45,q[0]
            for _ in range(20):
                s=(lo+hi)/2
                _,base,h=c.profile(HULL,s)
                if base+h*math.sin(rad(ang))<z:lo=s
                else:hi=s
            s=(lo+hi)/2
        else:
            s=q[j-1]+u*(q[j]-q[j-1])
            z-=(.19 if WIDE else .10)*(j-1+u)/(len(posts)-1)*(1-v)
            _,base,h=c.profile(HULL,s)
            ang=math.degrees(math.asin((z-base)/h))
        return jets.shell(s,ang,side,lift)
    for j,name in enumerate(('Front windshield','Sliding side window','Aft quarter window')[:len(posts)]):
        part='windshield' if j==0 else 'cockpit'
        for backing in (True,False):
            # Rounded arcs along a gridded patch keep the black surround continuous.
            points=[]
            for row in range(17):
                v=row/16
                pad=max(0,.22-min(v,1-v))**2*1.9
                first,last=j==0,j==len(posts)-1
                a=(0 if first else -.009) if backing else .044
                b=1.009 if backing else .96
                if backing and post_margin is not None:
                    # Separate flange on each side of a structural post.
                    a,b=post_margin,1-post_margin
                a+=pad*(.24 if first else .48)
                b-=pad*(1.7 if last else .48)
                for col in range(25):
                    u=a+(b-a)*col/24
                    points.append(p(j,u,(-.105+v*1.21 if backing and WIDE else v if backing else .066+.868*v),
                                    .010 if backing else .017))
            d.mesh(name+' seal' if backing else name,points,d.grid_faces(17,25,False,False),
                   'mask' if backing else 'glass',part)


def body():
    shell=jets.loft('Pressure shell',HULL,'white')
    belly=jets.loft('Wing body fairing',BELLY,'white')
    panels.open_wheel_bay(shell,*NOSE,4.96 if WIDE else 3.31)
    for ob in (shell,belly):
        panels.open_wheel_bay(ob,*MAIN,ROOF)
    for side,tag in SIDES:
        windows(side)
        width=1.07 if NEO else 1.15 if WIDE else .93
        for i,s in enumerate(DOORS):
            jets.opening_door(shell,f'door{i+1}_{tag}',s,width,(4.68+.14*i if NEO else 5.1+.05*i if WIDE else 3.45+.04*i),
                              2.05 if WIDE else 1.88,side)
        for i in range((63 if SHORT else 73) if NEO else 73 if NINE else 85 if WIDE else 47):
            s=7.36+.59*i if NEO else 7.99+.605*i if WIDE else 6.31+.51*i
            if any(q-.26<s<q+width+.26 for q in DOORS):continue
            if not WIDE and 14.82<s<17.05:continue
            glass=[jets.shell(s+.15*math.cos(rad(a)),(13+4.5*math.sin(rad(a)) if WIDE
                    else 15+5.6*math.sin(rad(a))),side,.015) for a in range(0,360,12)]
            d.mesh('Passenger window',glass,[tuple(range(len(glass)))],'glass','fuselage')
        if not WIDE:
            for s in (15.07,16.12):
                for a,b,lo,hi in [(s,s+.025,-4,32),(s+.8,s+.825,-4,32),
                                   (s,s+.825,31,32),(s,s+.825,-4,-3)]:
                    jets.glazing('Exit seal',[(a,lo),(b,lo),(b,hi),(a,hi)],side,'fuselage','trim')
                jets.glazing('Exit glass',[(s+.26,10),(s+.56,10),(s+.56,20),(s+.26,20)],side,'fuselage')
    for key,values in zip(('cargo_fwd','cargo_aft'),CARGO):
        jets.opening_door(shell,key,*values,-1,True)
    if NINE:jets.opening_door(shell,'bulk_door',49.515,.95,3.29,1.76,-1,True,inward=True)
    end=HULL[-1]
    d.revolve('APU exhaust',(X(end[0]),0,end[2]),[(-.01,end[1]),(.003,end[1]*.8)],'dark','fuselage',caps=True)

def wing(side,tag,plan=None):
    if plan:
        le,te,h,tc,root,kink,tip,spoilers,slats,flap_edges,ailerons=plan.geometry()
    elif NEO:
        # Six spoiler panels, seven slats, flap tracks 2-5, two ailerons.
        le=lambda y:20.21-SHIFT+.608*y+.57*max(0,1-abs(y-6)/4)
        te=lambda y:34.01-SHIFT+.066*y+.346*max(0,y-9.37)
        h=lambda y:4.515+.085*y
        tc=lambda y:.133-.00139*y
        root,kink,tip=3.54,9.37,28.85
        spoilers=[3.84,6.66,kink,12.54,15.24,17.84,20.42]
        slats=[(3.8,8.93),(9.83,13.12),(13.22,16.35),(16.45,19.55),
               (19.65,22.83),(22.93,25.91),(26.01,28.79)]
        flap_edges=[(root,kink-.05,.905,[7.46]),(kink+.06,20.54,.821,[10.88,14.21,17.65])]
        ailerons=[(20.66,24.64),(24.75,tip-.095)]
        rise,sweep=1.29,43.97-SHIFT-le(tip)
    elif WIDE:
        le=lambda y:24.85-(3.81 if NINE else 0)+.72*y
        te=lambda y:40.91-(4.21 if NINE else 0)+.02*y+.433*max(0,y-10.4)
        h=lambda y:4.64+.09*y
        tc=lambda y:.126-.00135*y
        root,kink,tip=3.54,10.4,29.38
        spoilers=[3.94,7.19,kink,12.85,15.18,17.33,19.32,21.26]
        slats=[(4.18,10.13),(10.92,14.2),(14.3,17.3),
               (17.4,20.27),(20.37,23.39),(23.49,26.44),(26.54,29.3)]
        flap_edges=[(root,kink-.04,.879,[7.93]),(kink+.04,21.33,.826,[12.57,16.98])]
        ailerons=[(21.43,25.44),(25.55,tip-.09)]
        rise,sweep=2.17,4.6
    else:
        le=lambda y:12.6+.548*y
        te=lambda y:20.45+.016*y+.35*max(0,y-5.9)
        h=lambda y:2.998+.093*y
        tc=lambda y:.135-.0026*y
        root,kink,tip=2.24,5.9,16.45
        spoilers=[2.49,4.19,kink,8.53,10.67,12.79]
        slats=[(2.42,5.8),(6.48,8.87),(8.95,11.54),(11.62,14.02),(14.10,16.4)]
        flap_edges=[(root,kink-.035,.89,[5.02]),(kink+.04,12.93,.799,[8.63,12.02])]
        ailerons=[(13.02,tip-.05)]
        rise,sweep=.96,2.10
    w=d.Surface(le,te,h,tc,(0,1,0),UP,side)
    spans=plan.spans if plan else [(a+.034,b-.034) for a,b in zip(spoilers,spoilers[1:])]
    box=w.spoiler_box('Wing torsion box '+tag,[1.2,root,kink,tip]+getattr(plan,'extra_stations',[]),.17,.70,'white',spans,.485,.665)
    def cut(ob):
        # Narrow high pocket under the fuselage, shallow outboard cut below
        # the rear spar. A single roof height can punch through the upper skin.
        if plan:
            plan.cut(ob)
            return
        panels.open_wheel_bay(ob,*MAIN,4.665 if NEO else 4.84 if WIDE else 3.145)
        if ob==box or ob.name.startswith('Root trailing'):
            panels.open_wheel_bay(ob,*MAIN[:2],2.75 if WIDE else 2.185,ROOF)
    cut(box)
    cut(w.solid('Root trailing edge',[1.2,root-.025],.701,1,'white','wing'))
    w.solid('Root nose',[1.2,slats[0][0]-getattr(plan,'slat_gap',.18) if slats else root],0,.169,'white','wing')
    for i,(u,v) in enumerate(spans):
        w.spoiler(f'spoiler_{tag}_{i}',u,v,.485,.665,43)
    guide='leading_edge_tracks_'+tag
    if not slats:
        w.solid('Fixed leading edge '+tag,[root,kink,tip],0,.169,'white','wing')
    else:
        d.joint(guide,w.point(kink,.15),(0,1,0),0,'slats','wing')
    for i,(u,v) in enumerate(slats):
        if i and u-slats[i-1][1]>.3:
            w.solid('Pylon leading edge '+tag,[slats[i-1][1]+.108,u-.113],0,.169,'white','wing')
        droop=not plan and WIDE and not NEO and i==0
        key=('droop_' if droop else 'slat_')+tag+'_'+str(i)
        a,b=w.point(u,.123),w.point(v,.123)
        d.joint(key,a,b-a,rad(13 if droop else 20),'slats','wing',probe=w.point((u+v)/2,0),want=DOWN)
        ob=w.solid(key,[u,v],0,.157,'control','wing',key)
        if droop:
            panels.move_panel(ob,key,(.123,0,-.05))
            continue
        stroke=min(.47,.087*(te(v)-le(v)))
        panels.move_panel(ob,key,(stroke,0,-.063))
        jets.guides(w,guide,tag,i,u,v,stroke,.141,.173)
    for i,(u,v,f,tracks) in enumerate(flap_edges):
        key=f'flap_{tag}_{i}'
        spar=w.solid('Rear spar '+tag,[u,v],.701,f-(.036 if WIDE else .012),'white','wing')
        if i==0:cut(spar)
        if not plan and WIDE and not NEO:
            # Dropped hinge: the flap translates aft by turning about a lower axis.
            a,b=[w.point(y,f,0,-.78) for y in (u,v)]
            d.joint(key,a,b-a,rad(34),'flaps','wing',probe=w.point((u+v)/2,1),want=DOWN)
            ob=w.solid(key,[u,v],f,1,'control','wing',key)
            # Swept, lowered axes also pull the skin inboard. The outer
            # segment needs more lateral compensation than the inner one.
            panels.move_panel(ob,key,(-.14,side*(.092 if i==0 else .27),-.015))
        else:
            ob=w.hinged(key,u,v,f,rad(34),'flaps','wing','control',DOWN)
            panels.move_panel(ob,key,plan.stroke if plan else (-.86,0,-.093) if NEO else (-.56,0,-.074))
        for y in tracks:
            panels.flap_fairing(w,y,ob,f)
    for i,(u,v) in enumerate(ailerons):
        w.hinged(f'aileron_{tag}_{i}',u,v,.72,rad(19),'ailerons','wing','control',UP if side==1 else DOWN)
    if plan:
        plan.finish(w,side,tag)
        return
    # Roll the thickness normal outward with the tip to keep a finite leading-edge radius.
    verts=[]
    for i in range(25):
        a=math.pi*i/50
        s=math.sin(a)
        t=1-math.cos(a)
        y=tip+(TIP-tip-(.0155 if NEO else .012))*s
        z=h(y)+rise*t
        front=le(tip)+(TIP-tip)*.60*s+(sweep-(TIP-tip)*.60)*t
        chord=(te(tip)-le(tip))*(1-.88*s)
        for sign in (1,-1):
            for j in (range(15) if sign==1 else reversed(range(15))):
                f=.5-.5*math.cos(math.pi*j/14)
                thick=sign*max(.006,d.naca(f,tc(y))*chord)
                verts.append((X(front+chord*f),side*(y-thick*s),z+thick*math.cos(a)))
    if NEO:
        # Match the span at the outer skin, not the tip chord centreline.
        span_scale=(TIP-tip)/(max(abs(y) for x,y,z in verts)-tip)
        verts=[(x,side*(tip+(abs(y)-tip)*span_scale),z) for x,y,z in verts]
    d.mesh('Swept raked tip '+tag,verts,d.grid_faces(25,30),'white','wingtip')


def tail():
    if NEO:
        base,front,back,leading,trailing=7.87,52.42-AFT,60.16-AFT,L-4.53,L-1.43
        span,hs,ht,hz=9.7,55.24-AFT,61.45-AFT,6.81
    elif WIDE:
        base,front,back,leading,trailing=6.85,60.23,69.61,70.55,73.59
        span,hs,ht,hz=9.395,60.75,71.41,6.73
    if NINE:
        front,back,leading,trailing,hs,ht=[t-6.99 for t in (front,back,leading,trailing,hs,ht)]
    elif not WIDE:
        base,front,back,leading,trailing=4.88,30.16,36.18,36.37,38.27
        span,hs,ht,hz=6.30,32.48,37.24,4.64
    def ramp(a,b):
        return lambda z:a+(b-a)*(z-base)/(FIN-base)
    v=d.Surface(ramp(front,leading),ramp(back,trailing),lambda z:0,lambda z:.089,UP,(0,1,0))
    v.solid('Vertical fin',[base,base+.93,FIN-.53,FIN],0,.695,'blue','vstab')
    v.hinged('rudder',base+(.99 if WIDE else .27),FIN,.71,rad(26),'rudder','vstab','control',(0,1,0))
    for side,tag in SIDES:
        key='trim_'+tag
        leading_tip,back_tip=(L-2.02,L) if NEO else (L-1.54,L) if WIDE else (37.09,38.35)
        h=d.Surface(lambda y:hs+(leading_tip-hs)*y/span,lambda y:ht+(back_tip-ht)*y/span,
                    lambda y:hz+.117*y,lambda y:.099,(0,1,0),UP,side)
        d.joint(key,h.point(.5,.4),(0,1,0),rad(5),'trim','hstab')
        h.solid('Horizontal stabilizer '+tag,[.47,1.27,span],0,.688,'white','hstab',key)
        h.hinged('elevator_'+tag,1.78 if WIDE else 1.11,span,.71,rad(23),'elevators','hstab','control',DOWN,parent=key)

def engine(side):
    s,y,z=ENGINE
    if NEO:
        nacelle=('Trent 7000',2.8448,1.387,20,
                 [(1.23,4.28),(2.25,4.76),(8.03,5.53),(6.07,4.43)])
    elif WIDE:
        nacelle=('Trent XWB-84' if NINE else 'Trent XWB-97',2.9972,1.64,22,
                 [(1.39,4.44),(2.88,4.96),(9.1,5.59),(7.04,4.61)])
    else:
        nacelle=('LEAP-1C',1.9812,1.03,18,
                 [(.89,3.16),(1.67,3.49),(5.41,3.63),(4.45,3.04)])
    jets.engine(side,installation=((X(s),side*y,z),*nacelle))


def rolling_gear(tag,side,kit=None):
    main=bool(side)
    axle=Vector((X(NLG+BASE if main else NLG),side*TRACK/2,WHEEL_Z if main else NOSE_Z))
    pivot=Vector((axle.x-.09,axle.y-side*.09,PIVOT if main else kit.nose_hinge if kit else (3.46 if WIDE else 2.65)))
    key='gear_'+tag
    d.joint(key,pivot,(1,0,0) if main else (0,1,0),rad((109 if kit and not WIDE else 105) if (kit or WIDE) and not main else 90),'gear','gear',
            probe=axle,want=(0,-side,0) if main else d.FWD,motion=d.GEAR_TRAVEL)
    scale=(kit.bar_scale if kit else 1.45 if WIDE else 1)* (1 if main else .79)
    def bar(name,a,b,r,mat='trim',joint=key):
        c.rod(name+' '+tag,a,b,r*scale,d.M[mat],'gear',joint)
    trailing=main and getattr(kit,'trailing',False)
    knuckle=axle+Vector((.268,0,.215)) if trailing else axle
    bar('Upper oleo',pivot,pivot.lerp(knuckle,.62),.135)
    low=key
    if not main:
        low='steer_nose'
        d.joint(low,axle,UP,rad(76),'steer','gear',parent=key)
    bar('Piston',pivot.lerp(knuckle,.6),knuckle,.097,'steel',low)
    if trailing:
        bar('Trailing link',knuckle,axle,.105)
        bar('Trailing link damper',pivot.lerp(knuckle,.48),axle,.055,'steel')
    for pos in ((-.36,.36) if main and kit and WIDE else (-.405,.405) if main and WIDE else (.39,)):
        start=pivot+Vector((pos,-side*.26,-.08))
        elbow=start.lerp(axle,.29)+Vector((0,-side*(.18 if WIDE else .053),0))
        bar('Drag brace',start,elbow,.054)
        bar('Drag brace lower',elbow,pivot.lerp(knuckle,.57),.043,'steel')
    offsets=(0,)
    if main and WIDE:
        reach=kit.reach if kit else 1.02 if NINE else .9905 if NEO else 1.397
        if NEO or NINE or kit:
            # Positive nose-up pitch (Blender -Y). Level before wheel well entry.
            low='bogie_'+tag
            d.joint(low,axle,(0,-1,0),rad(kit.tilt if kit else -9 if NINE else 14),'gear','gear',parent=key,
                    motion=[(0,0),(.065,1),(.089,1),(.145,0),(1,0)])
        bar('Truck beam',axle+Vector((-reach,0,0)),axle+Vector((reach,0,0)),.118,joint=low)
        offsets=(reach,-reach) if NEO or NINE or (kit and kit.axles==2) else (0,reach,-reach)
    for offset in offsets:
        centre=axle+Vector((offset,0,0))
        suffix='' if not offset else '_front' if offset>0 else '_aft'
        wheel='wheel_'+tag+suffix
        d.joint(wheel,centre,(0,1,0),math.tau,'wheels','gear',parent=low)
        gap,width=(.6985,.53) if NEO and main else (.355,.395) if NEO else ((.70 if offset else .737,.508) if WIDE else (.46355,.4318)) if main else (
                  (.374,.395) if WIDE else (.25,.22352))
        if NINE and main:gap,width=.8675,.53
        if kit:gap,width=kit.main_pair if main else kit.nose_pair
        bar('Axle'+suffix,centre-Vector((0,gap,0)),centre+Vector((0,gap,0)),.078,'steel',low)
        for sign in (1,-1):
            hub=centre+Vector((0,sign*gap,0))
            if hasattr(kit,'wheel'):
                kit.wheel(tag,hub,wheel,hub.z,width)
                continue
            d.wheel(tag,hub,wheel,hub.z,width)
            face=hub+Vector((0,sign*(width/2+.007),0))
            c.rod('Brake cap '+tag,face,face+Vector((0,sign*.017,0)),.21*hub.z,d.M['trim'],'gear',wheel)
            for j in range(8):
                theta=j*math.pi/4
                p=face+Vector((.334*hub.z*math.sin(theta),0,.334*hub.z*math.cos(theta)))
                c.rod('Hub recess '+tag,p,p+Vector((0,sign*.004,0)),hub.z*.057,d.M['dark'],'gear',wheel,8)


def bay(side,tag,kit=None):
    # Keep the linked shields slender. The curved, powered inner leaf closes at both stops.
    transit=[(0,0),(.14,1),(.83,1),(1,0)]
    split=NLG-(kit.split if kit else .78 if WIDE else .56)
    for name,a,b in [('fwd',NOSE[0],split),('leg',split,NOSE[1])]:
        key='nose_door_'+name+'_'+tag
        panels.bay_panel(key,a+.012,b-.012,.01,NOSE[2]-.012,side,
                         partial(panels.lower_shell,HULL),-side*88,hinge_outside=True)
        if name=='fwd':d.RIG[key]['motion']=transit
    front,end,outer=MAIN
    root,lip,link=(1.155,3.066,5.14) if NEO else (1.04,2.881,5.14) if WIDE else (.80,2.21,3.69)
    if kit:root,lip,link=kit.partition
    def underside(s,y):
        if kit:return kit.underside(y)
        if not WIDE:
            return 1.54+.036*min(y,lip)**2+.39*max(0,y-lip)
        return 2.0+.046*min(y,lip)**2+.446*max(0,y-lip)
    # The central keel separates the wells; the roof steps down towards the trunnions.
    def roof(y):
        if kit:return kit.roof(y)
        edge=2.62 if WIDE else 2.152
        crown=4.61 if NEO else 4.78 if WIDE else 3.105
        if NINE and y>3.26:crown=min(crown,4.54+.11*(y-3.26))
        if NEO and 3.18<=y<4.42:crown=4.36+.13*(y-3.18)
        return min(max(crown,ROOF-.02-12*max(0,y-edge)),underside(front,y)+max(.16,(outer-y)*1.53))
    # With a separate forward-retracting centre leg, keep its aperture open.
    inner=getattr(kit,'center_width',0)
    ys=[inner+(outer-inner)*i/120 for i in range(121)]
    for s in (front,end):
        wall=[(X(s),side*y,z) for y in ys for z in (underside(s,y),roof(y))]
        d.mesh('Wheel bay shoulder jamb',wall,d.grid_faces(len(ys),2,False,False),'white','wing')
    cover=[(X(s),side*y,roof(y)) for s in (front,end) for y in ys]
    d.mesh('Wheel bay shoulder',cover,d.grid_faces(2,len(ys),False,False),'white','wing')
    if kit:
        # Close the outer end of the well under the wing skin.
        verts=[(X(s),side*outer,z) for s in (front,end) for z in (underside(s,outer),roof(outer))]
        d.mesh('Wheel bay shoulder return',verts,[(0,1,3,2)],'white','wing')
    keel=[(X(s),side*y,underside(s,y)) for s in (front,end) for y in (inner,(inner+root)*.5,root-(.002 if kit else .012))]
    d.mesh('Keel',keel,d.grid_faces(2,3,False,False),'white','gear')
    key='main_door_inner_'+tag
    if kit and not WIDE:
        # Compact well: the inner door is carried by a raised, offset hinge.
        d.joint(key,(X(front),side*(root+.371),underside(front,root)+.309),(1,0,0),-side*rad(89),'gear','gear')
        panels.bay_panel(key,front+.014,end-.014,root,lip,side,underside,joint=key)
    else:
        panels.bay_panel(key,front+.014,end-.014,root,lip,side,underside,side*89)
    d.RIG[key]['motion']=transit
    # One outboard hinge and a separate curved fairing immediately beneath it.
    # The central part of the aperture carries the strut. Fore/aft sections rise
    # into the well instead of hanging across the path of the other tyres.
    mid=NLG+BASE
    def point(x,y):
        return Vector((X(x),side*y,underside(x,y)))
    a,b=point(front,outer-.015),point(end,outer-.015)
    key='main_door_leg_'+tag
    axis=a-b
    travel=side*rad(82)
    a+=Vector((0,-side*.23,.24))
    d.joint(key,a,axis,travel,'gear','gear',motion=d.FOLDING_DOOR_TRAVEL)
    for name,lo,hi,r1,r2 in [('leg',lip+.025,link-.016,.29,.43),('hinge',link,outer-.015,.43,.55)]:
        j='main_door_'+name+'_'+tag
        if name=='hinge':
            d.joint(j,a,axis,travel,'gear','gear',motion=d.FOLDING_DOOR_TRAVEL)
        if WIDE:r1,r2=r1+.14,r2+.14
        else:r1,r2=r1+.015,r2+.015
        outline=[point(mid-r1,lo),point(mid+r1,lo),point(mid+r2,hi),point(mid-r2,hi)]
        d.extrude(j,outline,(0,0,.018),'control','gear',j)
    # Recess the two flanks of the trunnion fairing while the wheels pass.
    # The auxiliary pivot represents the linkage, not a separate pilot control.
    flank='bay_flank_'+tag
    if not getattr(kit,'split_cheeks',False):
        d.joint(flank,b,axis,-side*rad(33),'gear','gear',motion=transit)
    for sign,s in ((-1,front+.007),(1,end-.007)):
        verts=[]
        for i in range(25):
            y=lip+.016+(outer-lip-.016)*i/24
            delta=((.44 if WIDE else .29)+(.13 if WIDE else .14)*(y-lip-.025)/(link-.016-lip-.025) if y<link
                   else (.57 if WIDE else .43)+.12*(y-link)/(outer-.015-link))+(.034 if WIDE else .026)
            if kit:delta-=.033 if WIDE else .009
            z=underside(s,y)
            verts.extend([(X(s),side*y,z),(X(mid+sign*delta),side*y,z)])
        if getattr(kit,'split_cheeks',False):
            # Independent fore/aft edges clear the full A380 wheel envelope.
            flank='bay_flank_'+tag+('_fore' if sign<0 else '_aft')
            d.joint(flank,verts[0],Vector(verts[-2])-Vector(verts[0]),rad(88),
                    'gear','gear',probe=verts[1],want=DOWN,motion=transit)
        d.mesh('Cheek '+tag,verts,d.grid_faces(25,2,False,False),'white','gear',flank)


def build():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    c.SCALE=12/L
    jets.X=d.X=panels.station_x=X
    jets.HULL=HULL
    from airliner_detail import wheel
    d.wheel=wheel
    panels.UPDATED=True
    d.FOLDING_DOOR_TRAVEL=[(0,1),(.83,1),(1,0)]
    for key,rgb in dict(white=(.90,.94,.97),control=(.79,.85,.89),glass=(.045,.118,.168),
                        mask=(.012,.022,.042),trim=(.32,.40,.47),dark=(.045,.056,.072),
                        steel=(.43,.50,.54),blue=(.048,.20,.40) if WIDE else (.02,.35,.37),
                        rubber=(.025,.028,.031)).items():
        d.M[key]=c.material(key,rgb,.50 if key=='steel' else 0)
    body()
    rolling_gear('nose',0)
    for side,tag in SIDES:
        wing(side,tag)
        engine(side)
        rolling_gear(tag,side)
        bay(side,tag)
    tail()
    d.recalc_normals()
    stations=dict(cockpit=(4.25,2.35,6.38),windshield=(2.69,.69,6.46),fuselage=(16,0,8.51),
                  wing=(39,15,6.28),wingtip=(48,32,8.4),hstab=(69,5.4,7.47),
                  vstab=(67,0,12.6)) if WIDE else dict(
                  cockpit=(3.26,1.69,4.6),windshield=(1.92,.56,4.56),fuselage=(9.4,0,5.96),
                  wing=(20.8,10.55,4.18),wingtip=(23,17.69,4.9),hstab=(36,3.8,5.13),vstab=(35,0,8.86))
    if NEO:
        stations=dict(cockpit=(4.13,2.11,6.13),windshield=(2.48,.63,6.19),
                      fuselage=(12.81,0,7.91),wing=(31-SHIFT,15,6.05),
                      wingtip=(43-SHIFT,31.75,8.18),hstab=(59.6-AFT,5.12,7.51),
                      vstab=(59.3-AFT,0,12.66))
    if NINE:
        for key in ('wing','wingtip','hstab','vstab'):
            x,y,z=stations[key]
            stations[key]=(x-(3.81 if key in ('wing','wingtip') else 6.99),y,z)
    stations.update(engine=(ENGINE[0]+.94,*ENGINE[1:]),gear=(NLG+BASE,TRACK/2,WHEEL_Z))
    anchors={k:(X(s),y,z) for k,(s,y,z) in stations.items()}
    controls=jets.jet_controls()
    if NINE:controls.append(('bulk_door',c.tr('散裝貨艙門','Bulk cargo door','バルク貨物扉'),0))
    d.export_model(MODEL,MODEL,'SKY ARCHIVE / '+('Airbus A330-800' if SHORT else 'Airbus A330-900' if NEO else 'Airbus A350-900' if NINE else 'Airbus A350-1000' if WIDE else 'COMAC C919'),
                   controls,anchors,jets.ground_demo,takeoff={'wheelRadius':WHEEL_Z*c.SCALE,**({'unloadGear':.065} if NEO or NINE else {})})


if __name__=='__main__':
    build()
