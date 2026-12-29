"""Embraer 175 E1, enhanced wingtip. APM-2259 fig 2.2, dimensions in metres."""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_e195e2_blender as jets
from build_e195e2_blender import c,d,panels,UP,DOWN,rad

import airliner_detail as detail
TYPE=sys.argv[-1]
STRETCH=TYPE=='e195'  # Embraer 195 APM 1997, section 2, figures 2.1 and 2.2
FIRST=TYPE in ('e170','e190','e195')
LONG=TYPE in ('e190','e195')
LENGTH=38.65 if STRETCH else 36.24 if LONG else 29.90 if FIRST else 31.68
TIP=14.36 if LONG else 13.0 if FIRST else 14.325
DL=LENGTH-31.68
DM=3.24 if STRETCH else 2.43 if LONG else -.89 if FIRST else 0
opening=detail.door if FIRST else jets.opening_door
X=lambda s:LENGTH/2-s
MAIN=(14.35+DM,16.15+DM,3.38 if LONG else 3.00)
NOSE=(1.44,4.70,.48)
# E-Jet nose and circular cabin, with the shortened first-generation aft taper.
HULL=[(s,r,z-.22,h) for s,r,z,h in jets.HULL if s<=6]+[
    (23.96,1.51,3.03,1.62),(26.6,1.30,3.27,1.39),
    (29.7,.85,3.59,.88),(31.15,.41,3.81,.45),(31.68,.125,3.92,.145)]
BELLY=[(8.83,.75,2.19,.24),(11.52,1.68,2.18,.95),(13.75,1.74,2.13,1.02),
       (16.45,1.74,2.13,1.02),(18.42,1.56,2.25,.85),(19.81,.55,2.52,.16)]


HULL=[(s+(DL if s>6 else 0),r,z,h) for s,r,z,h in HULL]
BELLY=[(s+DM,r,z,h) for s,r,z,h in BELLY]

def body():
    shell=jets.loft('Pressure shell',HULL,'white')
    belly=jets.loft('Wing body fairing',BELLY,'white')
    panels.open_wheel_bay(shell,*NOSE,2.98)
    for obj in (shell,belly):
        panels.open_wheel_bay(obj,MAIN[0],MAIN[1]+(.18 if FIRST else 0),MAIN[2],2.79)
    for side,tag in [(1,'L'),(-1,'R')]:
        for front in (True,False):
            jets.flight_deck_window(side,front,brow=3.4)
        # Two pairs of main doors, no overwing exit on this E175.
        for i in range(31 if STRETCH else 25 if LONG else 17 if FIRST else 19):
            s=6.49+i*(.758 if STRETCH else .84)
            if STRETCH and i==14:
                # The single overwing exit per side encloses a normal window.
                for half,offset,col in [(.294,.008,'trim'),(.272,.012,'white')]:
                    points=[]
                    for j in range(33):
                        h=(.534 if col=='trim' else .51)*math.sin(math.pi*(j/32-.5))
                        r=half-.072+math.sqrt(max(0,.072**2-max(0,abs(h)-.462)**2))
                        for sign in (-1,1):
                            points.append(jets.shell(s+sign*r,9+math.degrees(math.asin(h/1.62)),side,offset))
                    d.mesh('Overwing exit '+tag,points,d.grid_faces(33,2,False,False),col,'fuselage')
            pts=[jets.shell(s+.143*math.cos(rad(a)),13+7.4*math.sin(rad(a)),side,.016)
                 for a in range(0,360,12)]
            d.mesh('Passenger window',pts,[tuple(range(len(pts)))],'glass','fuselage')
        opening(shell,'front_'+tag,4.71 if side==1 else 4.27,
                          .94 if side==1 else .76,2.58,1.80,side)
        opening(shell,'aft_'+tag,23.04+DL,.75,2.41,1.76,side)
    opening(shell,'cargo_fwd',6.82,1,1.69,.89,-1,True)
    opening(shell,'cargo_aft',20.25+DL,.98,1.69,.87,-1,True)
    d.revolve('APU outlet',(X(31.53+DL),0,3.92),[(0,.135),(.15,.111),(.15,.086),(.05,.09)],'steel','fuselage')
    for s in (7.9,24.8+DL):
        d.extrude('VHF aerial',[(X(s),0,4.62),(X(s+.20),0,4.93),
                  (X(s+.27),0,4.93),(X(s+.31),0,4.62)],(0,.036,0),'white','fuselage')


def wing(side):
    tag='L' if side==1 else 'R'
    le=lambda y:10.48+DM+.535*y
    te=lambda y:16.48+DM+.012*y+max(0,y-4.84)*.269
    w=d.Surface(le,te,lambda y:2.19+.084*y,lambda y:.136-.0035*y,(0,1,0),UP,side)
    box=w.spoiler_box('Wing torsion box '+tag,[.83,1.57,3.4,4.84,9.7,12.10],.169,.70,'white',
                      ((1.95,3.44),(3.50,4.78),(4.9,6.74),(6.82,8.13),(8.2,9.51)),.48,.657)
    panels.open_wheel_bay(box,*MAIN,2.34)
    w.solid('Root nose',[.83,1.81],0,.168,'white','wing')
    w.solid('Pylon leading edge '+tag,[3.93,4.36],0,.168,'white','wing')
    root=w.solid('Root trailing edge',[.83,1.81],.701,1,'white','wing')
    panels.open_wheel_bay(root,*MAIN,2.79)
    guide='leading_edge_tracks_'+tag
    d.joint(guide,w.point(5,.15),(0,1,0),0,'slats','wing')
    for i,(u,v) in enumerate(((1.90,3.85),(4.42,6.71),(6.77,9.36),(9.42,12.1))):
        key=f'slat_{tag}_{i}'
        a,b=w.point(u,.12),w.point(v,.12)
        d.joint(key,a,b-a,rad(19),'slats','wing',probe=w.point((u+v)/2,0),want=DOWN)
        ob=w.solid(key,[u,4.84,v] if u<4.84<v else [u,v],0,.158,'control','wing',key)
        panels.move_panel(ob,key,(.28,0,-.07))
        jets.guides(w,guide,tag,i,u,v,.28,.146,.169)
    for i,(u,v,hinge) in enumerate(((1.87,4.80,.88),(4.88,9.58,.80))):
        key=f'flap_{tag}_{i}'
        fixed=w.solid('Rear spar '+tag,[u,v],.701,hinge-.012,'white','wing')
        panels.open_wheel_bay(fixed,*MAIN,2.45)
        flap=w.hinged(key,u,v,hinge,rad(32),'flaps','wing','control',DOWN)
        panels.move_panel(flap,key,(-.38,0,-.07))
        for y in ((3.84,) if i==0 else (6.24,8.52)):
            panels.flap_fairing(w,y,flap,hinge)
    w.hinged('aileron_'+tag,9.66,12.1,.715,rad(19),'ailerons','wing','control',UP if side==1 else DOWN)
    for i,(u,v) in enumerate(w.spoiler_spans):
        w.spoiler(f'spoiler_{tag}_{i}',u,v,.48,.657,43)
    # E1 enhanced wingtip: swept, canted outboard beyond the aileron.
    if FIRST:
        # First-generation E-Jets have upright winglets, unlike the enhanced E175.
        rows=[]
        for t in detail.span(0,1,27):
            y=12.124+(TIP-12.124)*t
            rise=1.437*(t**(3.42 if LONG else 1.62))
            chord=(te(12.1)-le(12.1))*(1-.694*t)
            rows.append([(X(le(12.1)+(2.176 if LONG else 1.38)*t+chord*u),
                     side*(y-sg*min(TIP-y,d.naca(u,.081)*chord*t)),
                     w.height(12.1)+rise+sg*d.naca(u,.081)*chord*(1-.865*t))
                     for sg in (1,-1) for u in detail.span(0,1,18)[::sg]])
        detail.strip('Canted winglet '+tag,rows,'blue','wingtip',None,True,True)
        return
    stations=[12.11,12.38,12.68,13.03,13.67,TIP]
    def u(y):return (y-12.1)/(TIP-12.1)
    tip=d.Surface(lambda y:le(12.1)+2.21*u(y)**1.22,
                  lambda y:te(12.1)+.96*u(y),lambda y:w.height(12.1)+1.28*u(y)**1.55,
                  lambda y:.091-.036*u(y),(0,1,0),UP,side)
    tip.solid('Swept raked tip '+tag,stations,0,1,'blue','wingtip')


def build():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    c.SCALE=12/LENGTH
    jets.SHORTER=41.60-LENGTH
    jets.SHIFT=20.26-15.53-DM
    jets.FIN=10.55 if STRETCH else 10.57 if LONG else 9.85 if FIRST else 9.86
    jets.HULL,jets.BELLY,jets.MAIN,jets.NOSE=HULL,BELLY,MAIN,NOSE
    d.X=jets.X=panels.station_x=X
    panels.UPDATED=True
    d.FOLDING_DOOR_TRAVEL=[(0,1),(.83,1),(1,0)]
    for key,rgb in dict(white=(.90,.94,.97),control=(.79,.85,.89),glass=(.029,.078,.115),
                        trim=(.32,.40,.47),dark=(.045,.056,.072),steel=(.43,.50,.54),
                        blue=(.055,.24,.44),rubber=(.025,.028,.031)).items():
        d.M[key]=c.material(key,rgb,.50 if key=='steel' else 0)
    body()
    for side in (-1,1):
        wing(side)
        if not FIRST:
            jets.engine(side,cf34=True)
            continue
        y,z,fan,depth=(4.17,1.39,1.346,.88) if LONG else (4.15,1.28,1.173,.815)
        pos=(X(10.25+DM),y*side,z)
        jets.engine(side,installation=(pos,'CF34-10E' if LONG else 'CF34-8E',fan,depth,24 if LONG else 28,
                    [(.75,1.91),(1.91,2.618),(4.59,2.57),(3.365,1.871)]))
        detail.plumbing(pos,depth,fan/1.8542)
    jets.tail(e175=True,classic190=LONG,root_height=4.67 if FIRST else 4.48)
    d.wheel=detail.wheel
    jets.gear(compact=True,track_override=2.97 if LONG else None)
    if FIRST:detail.hardware();detail.label()
    d.recalc_normals()
    stations=dict(cockpit=(3.0,1.1,3.86),windshield=(2,.6,3.75),fuselage=(10,0,4.65),
                  wing=(15.8,8,3.1),wingtip=(18.9,14.1,4.32),engine=(11.3,4.15,1.28),
                  hstab=(29.5,3,4.4),vstab=(28.4,0,7.8),gear=(15.53,2.60,.435))
    if FIRST:
        stations.update(wing=(15.8+DM,8,3.1),wingtip=(19+DM,TIP-.12,4.2),
            hstab=(29.5+DL,3,4.4),vstab=(28.4+DL,0,7.8),engine=(11.2+DM,y,z),gear=(15.53+DM,2.97 if LONG else 2.6,.435))
    anchors={k:(X(s),y,z) for k,(s,y,z) in stations.items()}
    d.export_model(TYPE if FIRST else 'e175',TYPE if FIRST else 'e175','SKY ARCHIVE / Embraer '+(TYPE.upper() if FIRST else 'E175'),jets.jet_controls(),anchors,jets.ground_demo,
                   takeoff={'wheelRadius':.435*c.SCALE})


if __name__=='__main__':
    build()
    if STRETCH:
        from export_blender_glb import export
        export()
