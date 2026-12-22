"""Original 737 MAX family. Boeing D6-38A004 Rev K 2.2, 2.3, 2.7.
Metres, nose +X. Run in a fresh Blender background process with -- b37m/b38m/b39m.
"""
import math
import sys
from functools import partial
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_e195e2_blender as jets
from build_e195e2_blender import panels, c, d, rad, UP, DOWN

# Overall length (including swept tips), gear wheelbase, exit centres, aft hold,
# aft entry. Wing and rear shell have separate reference stations.
MODEL=sys.argv[-1]
LENGTH,BASE,EXITS,HOLD,ENTRY={
    'b37m':(35.56,13.36,(14.48,15.44),24.05,27.97),
    'b38m':(39.47,15.60,(16.71,17.68),27.97,31.88),
    'b39m':(42.11,17.17,(18.29,19.25),30.61,34.52)
}[MODEL]
MG=4.09+BASE
ENG=MG-6.69
END=LENGTH-.35
NOSE=(1.77,4.69,.485)
MAIN=(MG-.74,MG+.74,3.36)
X=lambda s:LENGTH/2-s
HULL=[(0,.035,2.71,.055),(.20,.41,2.75,.31),(.76,.80,2.82,.57),
      (1.50,1.13,2.93,.81),(1.96,1.30,3.08,1.02),(2.45,1.48,3.23,1.34),
      (3.34,1.70,3.31,1.70),(4.52,1.85,3.32,1.89),(5.96,1.88,3.32,1.98),
      (ENTRY-.82,1.88,3.32,1.98),(ENTRY+.96,1.78,3.47,1.82),
      (END-4.3,1.39,3.90,1.36),(END-2.4,.91,4.39,.85),
      (END-1,.52,4.78,.48),(END,.215,5.02,.205)]
BELLY=[(MG+x,y,z,h) for x,y,z,h in [
    (-8,.8,2.41,.18),(-5,1.83,2.35,.77),(-2,2.02,2.26,1.05),
    (1.18,2.04,2.26,1.06),(3,1.79,2.31,.91),(4.68,.82,2.30,.23)]]


def exit_outline(s,side,full=False):
    half=.42 if full else .30
    low=-15 if full else -4
    high=36 if full else 28
    for a,b,l,h in [(s-half,s-half+.036,low,high),(s+half-.036,s+half,low,high),
                    (s-half,s+half,high-1,high),(s-half,s+half,low,low+1)]:
        jets.glazing('Exit seal',[(a,l),(b,l),(b,h),(a,h)],side,'fuselage','trim')


def body():
    hull=jets.loft('Pressure shell',HULL,'white')
    belly=jets.loft('Wing body fairing',BELLY,'white')
    panels.open_wheel_bay(hull,*NOSE,2.91)
    for ob in (hull,belly):
        panels.open_wheel_bay(ob,*MAIN,2.91)
    for side,tag in [(1,'L'),(-1,'R')]:
        for front in (True,False):
            jets.flight_deck_window(side,front,brow=3.72,post_base=2.52,side_end=3.58,low_corner=.11)
        jets.glazing('Rear quarter light',[(3.64,10),(4.19,15),(4.12,31),(3.47,36)],side,'cockpit')
        jets.opening_door(hull,'front_'+tag,(5.03-.43) if side==1 else (4.67-.35),
                          .86 if side==1 else .70,2.88,1.85 if side==1 else 1.68,side)
        jets.opening_door(hull,'aft_'+tag,ENTRY-.39,.78,2.77,1.81,side)
        for s in EXITS:
            exit_outline(s,side)
        if MODEL=='b39m':
            exit_outline(26.70,side,True)
        # Two overwing hatches; the MAX 9 illustrated here has an active mid exit.
        windows=[s for s in EXITS]
        for start,stop in [(6.02,EXITS[0]-.56),(EXITS[1]+.63,ENTRY-.81)]:
            windows.extend(start+i*.508 for i in range(int((stop-start)/.508)+1))
        for s in windows:
            if (MODEL=='b39m' and abs(s-26.70)<.61) or MG-5.55<s<MG-5.04:continue
            p=[jets.shell(s+.129*math.cos(rad(a)),10.4+5.85*math.sin(rad(a)),side,.015) for a in range(0,360,12)]
            d.mesh('Passenger window',p,[tuple(range(len(p)))],'glass','fuselage')
    # D6-38A004 §2.7.7: 1.22 m clear width. The curved leaf and handle
    # hang below the top of the recess, leaving 0.89 / 0.84 m usable height.
    for key,centre,sill,cut_height in [('cargo_fwd',8.53,1.61,1.049),
                                      ('cargo_aft',HOLD,1.63,.986)]:
        jets.opening_door(hull,key,centre-.61,1.22,sill,cut_height,-1,True,inward=True)
    d.revolve('APU outlet',(X(END-.18),0,5.02),[(0,.21),(.19,.17),(.19,.145),(.05,.13)],'steel','fuselage')
    for s in (7.2,ENTRY-3.0):
        d.extrude('VHF aerial',[(X(s),0,5.26),(X(s+.2),0,5.64),(X(s+.27),0,5.64),(X(s+.31),0,5.25)],
                  (0,.047,0),'white','fuselage')


def tail():
    fin=d.Surface(lambda z:END-7.3+.845*(z-5),lambda z:END-1.85+.262*(z-5),
                  lambda z:0,lambda z:.103-.006*(z-5),UP,(0,1,0))
    d.extrude('Dorsal fillet',[(X(END-11.2),0,5.09),(X(END-7.24),0,6.3),
                               (X(END-5.65),0,6.60),(X(END-5.91),0,4.68)],(0,.19,0),'blue','vstab')
    fin.solid('Vertical fin',[4.8,6.31,10.4,12.30],0,.709,'blue','vstab')
    fin.hinged('rudder',5.35,12.30,.742,rad(28),'rudder','vstab','control',(0,1,0))
    for side,tag in [(1,'L'),(-1,'R')]:
        h=d.Surface(lambda y:END-5.81+.713*y,lambda y:END-1.82+(LENGTH-END+1.82)*y/7.175,
                    lambda y:4.38+.14*y,lambda y:.10-.004*y,(0,1,0),UP,side)
        key='trim_'+tag
        d.joint(key,h.point(.55,.38),(0,1,0),rad(5),'trim','hstab')
        h.solid('Horizontal stabilizer '+tag,[.32,1.31,4,7.175],0,.705,'white','hstab',key)
        h.hinged('elevator_'+tag,1.13,7.175,.718,rad(23),'elevators','hstab','control',DOWN,parent=key)


def split_tip(w,tag):
    # Both blades meet at the outer wing. Plan-view sweep differs at each tip.
    for upper in (True,False):
        sections=([(16.74,0,0,1),(16.98,.13,.09,.94),(17.21,.41,.32,.86),
                   (17.96,1.94,1.91,.25)] if upper else
                  [(16.74,0,.12,.86),(17.14,-.37,.69,.63),(17.94,-.98,1.48,.195)])
        pts=[]
        for y,rise,sweep,scale in sections:
            for sign in (1,-1):
                for i in range(13):
                    f=(i if sign==1 else 12-i)/12
                    chord=scale*(w.te(16.74)-w.le(16.74))
                    r=sign*max(.004,d.naca(f,.093)*chord)
                    pts.append((X(w.le(16.74)+sweep+f*chord),
                                w.side*min(17.96,y+(r*(-.82 if upper else .57) if y>16.74 else 0)),w.height(16.74)+rise+r*.53))
        d.mesh(('Upper winglet ' if upper else 'Lower foil ')+tag,pts,d.grid_faces(len(sections),26),
               'blue' if upper else 'control','wingtip')


def wing(side,tag):
    le=lambda y:MG-5.69+.442*y
    te=lambda y:MG+1.36+.016*y+max(0,y-5.83)*.297
    w=d.Surface(le,te,lambda y:2.29+.114*max(0,y-2),lambda y:.128-.0026*y,(0,1,0),UP,side)
    for key,us,a,b in [('Wing torsion box ',[.94,2,3.52,5.83,8,11.7,14.13,16.74],.155,.686),
                       ('Root trailing ',[.94,2],.687,1)]:
        ob=w.solid(key+tag,us,a,b,'white','wing')
        panels.open_wheel_bay(ob,*MAIN,2.91)
    w.solid('Root nose',[.94,2,4.49,5.14],0,.154,'white','wing')
    # Underside panels flip forward around their leading hinges.
    for i,(u,v) in enumerate(((2.08,2.69),(2.74,3.34))):
        k=f'krueger_{tag}_{i}'
        a,b=w.point(u,.028,-1,-.08),w.point(v,.028,-1,-.08)
        d.joint(k,a,b-a,rad(126),'slats','wing',probe=w.point(u,.12,-1),want=DOWN)
        points=[w.point(y,.028+.084*j/9,-1,-depth) for depth in (.03,.054) for y in (u,v) for j in range(10)]
        faces=d.grid_faces(2,10,False,False)
        faces += [tuple(i+20 for i in f) for f in faces]
        border=[*range(10),*range(19,9,-1)]
        faces.extend((a,b,b+20,a+20) for a,b in zip(border,border[1:]+border[:1]))
        d.mesh(k,points,faces,'control','wing',k)
    guide='leading_edge_tracks_'+tag
    d.joint(guide,w.point(6,.15),(0,1,0),0,'slats','wing')
    for i,(u,v) in enumerate(((5.23,7.56),(7.64,10.61),(10.69,13.65),(13.73,16.66))):
        k=f'slat_{tag}_{i}'
        a,b=w.point(u,.118),w.point(v,.118)
        d.joint(k,a,b-a,rad(21),'slats','wing',probe=w.point(u,0),want=DOWN)
        ob=w.solid(k,[u,5.83,v] if u<5.83 else [u,v],0,.147,'control','wing',k)
        panels.move_panel(ob,k,(.31,0,-.10))
        jets.guides(w,guide,tag,i,u,v,.31,.139,.155)
    for i,(u,v,hinge) in enumerate(((2.09,5.81,.925),(5.89,13.48,.747))):
        k=f'flap_{tag}_{i}'
        fixed=w.solid('Rear spar '+tag,[u,v],.687,hinge-.009,'white','wing')
        panels.open_wheel_bay(fixed,*MAIN,2.91)
        a,b=w.point(u,hinge),w.point(v,hinge)
        d.joint(k,a,b-a,rad(28),'flaps','wing',probe=w.point(u,1),want=DOWN)
        split=hinge+.67*(1-hinge)
        main=w.solid(k,[u,v],hinge,split,'control','wing',k)
        panels.move_panel(main,k,(-.51,0,-.08))
        aft=k+'_aft'
        p,q=w.point(u,split),w.point(v,split)
        d.joint(aft,p,q-p,rad(11),'flaps','wing',parent=k,probe=w.point(u,1),want=DOWN)
        leaf=w.solid(aft,[u,v],split+.005,1,'control','wing',aft)
        panels.move_panel(leaf,aft,Vector(main['slide'])+Vector((-.15,0,-.025)))
        for y in ((4.26,) if i==0 else (7.25,10.05,12.65)):
            panels.flap_fairing(w,y,main,hinge)
    w.hinged('aileron_'+tag,13.57,16.69,.701,rad(19),'ailerons','wing','control',UP if side==1 else DOWN)
    for i,(u,v) in enumerate(((2.28,3.96),(4.06,5.80),(5.95,7.73),(7.83,9.64),(9.74,11.51),(11.61,13.36))):
        key=f'spoiler_{tag}_{i}'
        a,b=w.point(u,.485,1),w.point(v,.485,1)
        d.joint(key,a,b-a,rad(43),'spoilers','wing',probe=w.point((u+v)/2,.66,1),want=UP)
        w.skin_panel(key,u,v,.485,.658,1,'control','wing',key,.019)
    split_tip(w,tag)


def engine(side,tag):
    pos=(X(ENG),side*4.82,1.655)
    x,y,z=pos
    def shell(name,profile,mat,k=None):
        d.revolve(name+' '+tag,pos,profile,mat,'engine',k,sides=72)
    shell('LEAP-1B inlet',[(.19,.946),(.04,.934),(0,.98),(.045,1.06),(.20,1.118)],'steel')
    shell('Fan duct',[(.19,.947),(.38,.902),(.72,.90)],'dark')
    shell('Fan casing',[(.21,1.065),(.51,1.092),(1.9,1.05)],'trim')
    rotor=c.rotor('fan_'+tag,pos,44)
    c.rotor_blades('Swept fan '+tag,pos,[(.56,.19,-.11),(.41,.854,-.051),(.45,.875,.16),(.61,.24,.16)],
                   18,.019,d.M['steel'],rotor)
    shell('Spinner',[(.235,.011),(.39,.157),(.59,.237),(.68,.255)],'steel',rotor)
    shell('Core and exhaust',[(.72,.965),(.76,.03),(1.9,.885),(2.72,.817),(3.55,.615),(4.01,.43)],'dark')
    shell('Exhaust cone',[(3.91,.311),(4.23,.15),(4.44,.018)],'steel')
    for half in (-1,1):
        key=f'cowl_{tag}_{half}'
        d.joint(key,(x-.2,y+half*.26,z+1.18),(1,0,0),half*rad(48),'fan_cowl','engine')
        for start,stop,moving in [(0,13,False),(13.6,179.5,True)]:
            verts=[]
            for depth,r in [(.21,1.119),(.7,1.172),(1.14,1.169),(1.65,1.149)]:
                angles=[rad(start+(stop-start)*i/32) for i in range(33)]
                for a,radius in [(a,r) for a in angles]+[(a,r-.021) for a in reversed(angles)]:
                    verts.append((x-depth,y+half*radius*math.sin(a),z+radius*math.cos(a)))
            d.mesh(('Fan cowl ' if moving else 'Nacelle spine ')+key,verts,d.grid_faces(4,66),
                   'white','engine',key if moving else None)
    shell('Stationary cowl ring',[(1.665,1.149),(1.93,1.137)],'white')
    # Chevron lip on translating bypass sleeve. The pylon strip stays fixed.
    k='reverse_'+tag
    d.joint(k,pos,UP,0,'reverse','engine')
    for start,end,name,joint in [(14,346,'Translating sleeve',k),(-13.6,13.6,'Reverser spine',None)]:
        verts=[]
        for depth,r in [(1.946,1.134),(2.39,1.12),(3.08,1.01),(3.10,.985),(2.92,.976)]:
            for i in range(37):
                a=rad(start+(end-start)*i/36)
                serration=.184 if i%2 and depth>=3 and joint else 0
                verts.append((x-depth-serration,y+r*math.sin(a),z+r*math.cos(a)))
        sleeve=d.mesh(name+' '+tag,verts,d.grid_faces(5,37,False,False),'white','engine',joint)
        if joint:sleeve['slide']=(-.39,0,0)
    shell('Reverser cascade',[(1.94,1.047),(2.43,1.039)],'trim')
    d.extrude('Engine pylon '+tag,[(x-.87,y,z+1.08),(x-1.64,y,z+1.35),
              (x-4.8,y,2.86),(x-4.3,y,2.32)],(0,.34,0),'white','engine')


def main_well(side,tag):
    # Exposed outer tyre, circular lip and a separate leg fairing.
    # The lower lip does not sweep over the tyre like an Airbus-style door.
    def shoulder(y):
        return 2.82-.16*max(0,y-1.1)-.20*max(0,y-2.08)
    section=[(0,2.84),(1.52,2.80),(1.94,2.53),(2.62,2.48),(3.36,2.51),(3.36,2.26)]
    points=[(X(s),side*y,z) for s in MAIN[:2] for y,z in section]
    d.mesh('Wheel bay shoulder '+tag,points,d.grid_faces(2,len(section),False,False),'white','wing')
    # Rectangular-to-round wheel recess, tangent to the belly.
    verts=[]
    for outer in (False,True):
        for i in range(64):
            a=i*math.tau/64
            r=.615 if not outer else .738/max(abs(math.cos(a)),abs(math.sin(a)))
            y=1.015+r*math.sin(a)
            verts.append((X(MG)+r*math.cos(a),side*y,1.204+.11*max(0,y-1.12)))
    leaf='main_door_leg_'+tag
    d.joint(leaf,(X(MG+.728),side*1.77,1.66),(0,side,.51),side*rad(87),'gear','gear',
            motion=d.FOLDING_DOOR_TRAVEL)
    panels.bay_panel(leaf,MG-.728,MG+.728,1.77,3.345,side,
                     lambda s,y:1.293+.51*(y-1.77),joint=leaf)
    # The outer arc travels with the strut fairing, leaving room for both tyres.
    faces=d.grid_faces(2,64,True,False)
    d.mesh('Wheel rim '+tag,verts,faces[32:],'white','gear')
    hinge='well_arc_'+tag
    d.joint(hinge,(X(MG+.738),0,1.665),(0,1,0),rad(90),'gear','gear',motion=d.FOLDING_DOOR_TRAVEL)
    d.mesh('Wheel rim outer '+tag,verts,faces[:32],'control','gear',hinge)
    d.extrude('Wheel rim keel '+tag,[(X(s),side*y,1.204) for s,y in
              [(MG-.738,0),(MG+.738,0),(MG+.738,.277),(MG-.738,.277)]],(0,0,.045),'white','gear')
    for s in MAIN[:2]:
        points=[]
        for i in range(21):
            y=1.15+i*(3.36-1.15)/20
            points.extend([(X(s),side*y,shoulder(y)),(X(s),side*y,1.206+.11*(y-1.12)+.52*max(0,y-1.84))])
        d.mesh('Wheel bay shoulder jamb '+tag,points,d.grid_faces(21,2,False,False),'white','wing')



def gear():
    for side,tag in [(1,'L'),(-1,'R')]:
        main_well(side,tag)
        panels.bay_panel('nose_door_'+tag,NOSE[0]+.012,NOSE[1]-.012,.012,NOSE[2]-.01,side,
                         partial(panels.lower_shell,HULL),-side*87,hinge_outside=True)
    for tag,side in [('nose',0),('L',1),('R',-1)]:
        wc=Vector((X(MG if side else 4.09),side*2.86,.56 if side else .342))
        pv=Vector((wc.x if side else wc.x-.255,side*2.49,2.035 if side else 2.13))
        fold='gear_'+tag
        d.joint(fold,pv,(1,0,0) if side else (0,1,0),rad(90),'gear','gear',probe=wc,
                want=(0,-side,0) if side else d.FWD,motion=d.GEAR_TRAVEL)
        c.rod('Upper oleo '+tag,pv,pv.lerp(wc,.63),.12,d.M['trim'],'gear',fold)
        lower=fold
        if not side:
            lower='steer_nose'
            d.joint(lower,wc,UP,rad(76),'steer','gear',parent=fold)
        c.rod('Piston '+tag,pv.lerp(wc,.6),wc,.085,d.M['steel'],'gear',lower)
        c.rod('Drag brace '+tag,pv+Vector((.44,0,0)),pv.lerp(wc,.52),.045,d.M['steel'],'gear',fold)
        wheel='wheel_'+tag
        track=.262 if side else .168
        d.joint(wheel,wc,(0,1,0),rad(180),'wheels','gear',parent=lower)
        c.rod('Axle '+tag,wc-Vector((0,track,0)),wc+Vector((0,track,0)),.068,d.M['steel'],'gear',lower)
        for sign in (-1,1):
            d.wheel(tag,wc+Vector((0,sign*track,0)),wheel,wc.z,.38 if side else .206)
        if side:
            c.rod(tag+' hub cap',wc+Vector((0,.452*side,0)),wc+Vector((0,.47*side,0)),.273,
                  d.M['control'],'gear',wheel,sides=36)


def build():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    c.SCALE=12/LENGTH
    jets.HULL=HULL
    panels.UPDATED=True
    d.X=jets.X=panels.station_x=X
    d.FOLDING_DOOR_TRAVEL=[(0,1),(.83,1),(1,0)]
    for key,rgb in dict(white=(.90,.94,.97),control=(.79,.85,.89),glass=(.029,.078,.115),
                        trim=(.32,.40,.47),dark=(.045,.056,.072),steel=(.43,.50,.54),
                        blue=(.045,.22,.45),rubber=(.025,.028,.031)).items():
        d.M[key]=c.material(key,rgb,.50 if key=='steel' else 0)
    body()
    for side,tag in [(1,'L'),(-1,'R')]:
        wing(side,tag)
        engine(side,tag)
    tail()
    gear()
    d.recalc_normals()
    controls=[(k,c.tr('前緣縫翼與克魯格襟翼','Slats and Krueger flaps','スラット・クルーガーフラップ') if k=='slats' else label,lo)
              for k,label,lo in jets.jet_controls()]
    stations=dict(cockpit=(3.6,1.43,4.0),windshield=(2.47,.62,3.98),fuselage=(9,0,5.3),
                  wing=(MG+1,9,3.1),wingtip=(MG+4,17.52,5.07),engine=(ENG+1,4.82,1.65),
                  hstab=(END-2,4.43,5),vstab=(END-3,0,9),gear=(MG,2.86,.56))
    anchors={k:(X(s),y,z) for k,(s,y,z) in stations.items()}
    d.export_model(MODEL,MODEL,'SKY ARCHIVE / Boeing 737 MAX '+MODEL[2],controls,anchors,jets.ground_demo)


if __name__=='__main__':
    build()
