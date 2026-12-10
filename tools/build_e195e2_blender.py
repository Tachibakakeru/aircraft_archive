"""Original E195-E2 exterior. Metre stations follow Embraer APM 5824 fig. 2.2."""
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

LENGTH = 41.60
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
MAIN = (19.59,20.93,3.81)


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


def body():
    fuselage=loft('Pressure shell',HULL,'white')
    belly=loft('Wing body fairing',BELLY,'white')
    panels.open_wheel_bay(fuselage,*NOSE,3.23)
    for obj in (fuselage,belly):
        panels.open_wheel_bay(obj,*MAIN,3.23)
    for side in (-1,1):
        glazing('Front windshield',[(1.40,87.8),(1.83,36),(2.55,35),(2.20,88)],
                side,'windshield')
        glazing('Sliding side window',[(1.91,33),(3.22,13),(3.20,34),(2.58,34)],side,'cockpit')
        for i in range(36):
            s=6.54+i*.735
            if 16.1<s<18.15: continue
            p=[shell(s+.136*math.cos(rad(a)),14+7.4*math.sin(rad(a)),side,.017) for a in range(0,360,12)]
            d.mesh('Passenger window',p,[tuple(range(len(p)))],'glass','fuselage')
        for station in (4.71 if side==1 else 4.27,16.35,17.35,32.87):
            emergency=16<station<18
            low=1 if emergency else -24
            for a,b,l,h in [(station,station+.025,low,49),(station+.84,station+.865,low,49),
                             (station,station+.865,48,49),(station,station+.865,low,low+1)]:
                glazing('Exit seal',[(a,l),(b,l),(b,h),(a,h)],side,'fuselage','trim')


def wing(side):
    tag='L' if side==1 else 'R'
    le=lambda y:14.63+.525*y+max(0,y-15.4)*.29
    te=lambda y:20.89+.024*y+max(0,y-6)*.342
    w=d.Surface(le,te,lambda y:2.47+.083*y,lambda y:.134-.0033*y,(0,1,0),UP,side)
    box=w.solid('Wing torsion box '+tag,[.85,1.55,3.9,6,10,13.1,15.45],.169,.67,'white','wing')
    panels.open_wheel_bay(box,*MAIN,2.73)
    w.solid('Root nose',[.85,1.82],0,.168,'white','wing')
    root=w.solid('Root trailing edge',[.85,1.82],.674,1,'white','wing')
    panels.open_wheel_bay(root,*MAIN,3.23)
    for i,(u,v) in enumerate(((1.86,4.49),(4.55,7.88),(7.94,11.66),(11.72,15.45))):
        key=f'slat_{tag}_{i}'
        a,b=w.point(u,.12),w.point(v,.12)
        d.joint(key,a,b-a,rad(19),'slats','wing',probe=w.point((u+v)/2,0),want=DOWN)
        ob=w.solid(key,[u,v],0,.158,'control','wing',key)
        panels.move_panel(ob,key,(.30,0,-.07))
    for i,(u,v) in enumerate(((1.87,5.97),(6.04,12.27))):
        key=f'flap_{tag}_{i}'
        flap=w.hinged(key,u,v,.688,rad(32),'flaps','wing','control',DOWN,slide=(-.45,0,-.10))
        for y in ((4.15,) if i==0 else (7.6,10.65)):
            panels.flap_fairing(w,y,flap)
    w.hinged('aileron_'+tag,12.36,15.45,.689,rad(19),'ailerons','wing','control',UP if side==1 else DOWN)
    for i,(u,v) in enumerate(((2.03,4.33),(4.40,5.94),(6.08,8.58),(8.65,10.44),(10.51,12.18))):
        key=f'spoiler_{tag}_{i}'
        a,b=w.point(u,.48,1),w.point(v,.48,1)
        d.joint(key,a,b-a,rad(43),'spoilers','wing',probe=w.point((u+v)/2,.65,1),want=UP)
        w.skin_panel(key,u,v,.48,.657,1,'control','wing',key,.018)
    tip=d.Surface(le,lambda y:te(15.45)+(le(17.56)+.065-te(15.45))*(y-15.45)/2.11,
                  w.height,w.tc,(0,1,0),UP,side)
    tip.solid('Swept raked tip '+tag,[15.46,16.5,17.15,17.56],0,1,'white','wingtip')


def tail():
    fin=d.Surface(lambda z:34.48+.86*(z-4.4),lambda z:39.55+.265*(z-4.4),
                  lambda z:0,lambda z:.093-.005*(z-4.4),UP,(0,1,0))
    fin.solid('Vertical fin',[4.38,5.2,8.8,10.62],0,.715,'blue','vstab')
    fin.hinged('rudder',4.48,10.62,.729,rad(25),'rudder','vstab','control',(0,1,0))
    for s in (-1,1):
        h=d.Surface(lambda y:34.45+.985*y,lambda y:41.18-.048*y,
                    lambda y:3.95+.15*y,lambda y:.107-.008*y,(0,1,0),UP,s)
        tag='L' if s==1 else 'R'
        key='trim_'+tag
        d.joint(key,h.point(.45,.36),(0,1,0),rad(5),'trim','hstab')
        h.solid('Horizontal stabilizer '+tag,[.34,1.22,3,5],0,.699,'white','hstab',key)
        h.hinged('elevator_'+tag,.74,5,.717,rad(23),'elevators','hstab','control',DOWN,parent=key)


def engine(side):
    pos=(X(13.46),4.87*side,1.76)
    x,y,z=pos
    tag='L' if side==1 else 'R'
    def shell_ring(name,profile,mat,joint=None):
        return d.revolve(name+' '+tag,pos,profile,mat,'engine',joint,sides=64)
    shell_ring('PW1900G inlet lip',[(.18,1.01),(.035,.985),(0,1.055),(.045,1.14),(.19,1.205)],'steel')
    shell_ring('Fan casing',[(.19,1.205),(.65,1.27),(1.38,1.28),(2.04,1.235)],'white')
    shell_ring('Fan duct',[(.18,1.015),(.47,.994),(.70,.993)],'dark')
    k=c.rotor('fan_'+tag,pos,42)
    c.rotor_blades('Swept fan '+tag,pos,[(.56,.22,-.11),(.41,.96,-.045),(.45,.973,.13),(.61,.29,.16)],
                   18,.018,d.M['steel'],k)
    shell_ring('Spinner',[(.22,.009),(.32,.16),(.59,.272),(.69,.28)],'steel',k)
    shell_ring('Core and exhaust',[(.69,.99),(.72,.04),(1.96,.91),(2.68,.89),(3.36,.74),(3.95,.43),(4.05,.04)],'dark')
    k='reverse_'+tag
    d.joint(k,pos,(1,0,0),0,'reverse','engine')
    sleeve=shell_ring('Translating sleeve',[(2.06,1.231),(2.61,1.20),(3.31,1.036),(3.46,.94),(3.44,.916)],'white',k)
    sleeve['slide']=(-.45,0,0)
    shell_ring('Reverser cascade',[(2.03,1.12),(2.58,1.09)],'trim')
    d.extrude('Engine pylon '+tag,[(x-.94,y,z+1.02),(x-1.78,y,z+1.41),(x-5.38,y,2.97),(x-4.05,y,2.60)],
              (0,.34,0),'white','engine')


def gear():
    for tag,side in [('nose',0),('L',1),('R',-1)]:
        main=side!=0
        wc=Vector((X(20.26 if main else 4.55),side*3.365,.53 if main else .30))
        pv=Vector((wc.x+.1,wc.y,2.51 if main else 2.44))
        fold='gear_'+tag
        d.joint(fold,pv,(1,0,0) if main else (0,1,0),rad(90),'gear','gear',probe=wc,
                want=(0,-side,0) if main else d.FWD,motion=d.GEAR_TRAVEL)
        c.rod('Upper oleo '+tag,pv,pv.lerp(wc,.64),.122,d.M['trim'],'gear',fold)
        c.rod('Piston '+tag,pv.lerp(wc,.60),wc,.084,d.M['steel'],'gear',fold)
        c.rod('Drag brace '+tag,pv+Vector((.31,0,0)),pv.lerp(wc,.47),.054,d.M['steel'],'gear',fold)
        wheel='wheel_'+tag
        track=.255 if main else .167
        d.joint(wheel,wc,(0,1,0),rad(180),'wheels','gear',parent=fold)
        c.rod('Axle '+tag,wc-Vector((0,track,0)),wc+Vector((0,track,0)),.073,d.M['steel'],'gear',fold)
        for sign in (-1,1):
            d.wheel(tag,wc+Vector((0,sign*track,0)),wheel,wc.z,.29 if main else .195)
    for side,tag in [(1,'L'),(-1,'R')]:
        panels.bay_panel('nose_door_'+tag,NOSE[0]+.012,NOSE[1]-.012,.012,NOSE[2]-.012,side,
                         partial(panels.lower_shell,HULL),-side*87,hinge_outside=True)
        def underside(s,y):
            if y<=1.51:return panels.lower_shell(BELLY,s,y)
            return 1.74+.29*(y-1.51)
        panels.bay_panel('main_door_'+tag,MAIN[0]+.012,MAIN[1]-.012,.012,MAIN[2]-.012,side,
                         underside,100,hinge_aft=True)


def build():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    c.SCALE=12/LENGTH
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
    controls=[(k,c.tr('後緣襟翼','Trailing-edge flaps','後縁フラップ') if k=='flaps' else label,low)
              for k,label,low in panels.CONTROLS]
    controls.append(('wheels',c.tr('機輪旋轉','Wheel rotation','車輪回転'),0))
    stations=dict(cockpit=(3.0,1.1,4.1),windshield=(2.0,.6,4.0),fuselage=(10,0,4.87),
                  wing=(20,9,3.3),wingtip=(24.8,17,3.89),engine=(14.5,4.87,1.78),
                  hstab=(38.5,3,4.4),vstab=(38.4,0,8.1),gear=(20.26,3.365,.53))
    anchors={k:(X(s),y,z) for k,(s,y,z) in stations.items()}
    d.export_model('e195e2','e195e2','SKY ARCHIVE / Embraer E195-E2',controls,anchors)


if __name__=='__main__':
    build()
