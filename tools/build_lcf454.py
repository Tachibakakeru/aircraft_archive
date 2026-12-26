"""747-400 LCF: original twin lobe, PW4062, open hold & 747-400 truck geometry."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
if sys.argv[-1]!='dreamlifter':
    sys.argv.append('dreamlifter')
from build_dreamlifter_blender import *
import build_b748 as base
from classic_transport import gear,air,save,setup,fairing,P,panels,animation
import airliner_detail as detail
import build_dreamlifter_blender as d
from light_wells import recess
from airframe_parts import strip
from build_c5m_blender import knuckle
d.LENGTH=71.68

def build_engine(side, y, n):
    """PW4062: hollow inlet with fan and spinner, short fan cowl, core cowl, exhaust plug, pylon."""
    zc=2.67 if n==1 else 3.77
    s0=21.06 if n==1 else 30.44
    centre = (X(s0), side*y, zc)
    tag = f'{"L" if side > 0 else "R"}{n}'
    revolve(f'Fixed inlet outer barrel {tag}',centre,[(.02,1.20),(0,1.27),(.1,1.36),(.5,1.45),
            (.99,1.474)],'blue','engine')
    fan_cowl(centre,tag)
    revolve(f'Fixed aft nacelle shell {tag}',centre,[(2.18,1.477),(3.0,1.46),(3.9,1.36),
            (3.95,1.30)],'blue','engine')
    revolve(f'Inlet lip {tag}', centre, [(0, 1.27), (.02, 1.20), (.25, 1.17), (.95, 1.16)], 'metal', 'engine')
    revolve(f'Fan disc {tag}', centre, [(.95, 1.16), (.96, .32)], 'dark', 'engine')
    fan = c.rotor(f'pw4062_rotor_{tag}',centre,29)
    revolve(f'Spinner {tag}', centre, [(.97, .34), (.75, .27), (.5, .15), (.36, .01)], 'metal', 'engine', fan)
    c.rotor_blades(f'PW4062 fan blade row {tag}',centre,
                   [(.81,.28,-.050),(.72,1.12,.060),(.86,1.12,.102),(.90,.28,.031)],
                   38,.030,M['metal'],fan)
    revolve(f'Fan exit {tag}', centre, [(3.95, 1.30), (3.6, 1.26), (3.6, .96)], 'dark', 'engine')
    revolve(f'Core cowl {tag}', centre, [(3.6, .96), (4.3, .93), (5.5, .62), (5.55, .58)], 'metal', 'engine')
    revolve(f'Exhaust plug {tag}', centre, [(5.3, .56), (5.55, .42), (6.4, .16), (6.7, .01)], 'dark', 'engine')
    detail.plumbing((centre[0]-.66,centre[1],centre[2]),.924,1.16)
    extrude('Pylon '+tag,[(X(s0+ds), side*y, zc+dz) for ds,dz in
        [(1.2,1.393),(2.57,1.813),(7.72,3.05),(6.92,1.651),(4.96,1.506),(2.3,1.53)]],(0,.42,0),'white','engine')

def empennage():
    # Vertical tail (1.5 m taller than the 747-400); its tip overhangs the tail cone to 71.68 m.
    fin = Surface(lambda z: 56.9+1.147*(z-10.9), lambda z: 65.3+.6*(z-10.9), lambda z: 0, lambda z: .10,
                  (0, 0, 1), (0, 1, 0))
    fin.solid('Vertical stabilizer', [8.8, 15, 21.2], 0, .696, 'blue', 'vstab', 'swing_vstab')
    fin.solid('Fin cap', [21.2, 21.54], 0, 1, 'blue', 'vstab', 'swing_vstab')
    fin.solid('Fin heel',[8.8,10.213],.696,1,'blue','vstab','swing_vstab')
    for name,start,end in [('rudder_lower',10.35,15.575),('rudder_upper',15.74,21.066)]:
        fin.hinged(name,start,end,.70,rad(25),'rudder','vstab','blue',PORT,parent='swing_vstab')
    # Keep a real root fitting on the fixed side of the trim pivot.
    rod('Trim axle',(X(62.84),-1.49,7.92),(X(62.84),1.49,7.92),.136,M['steel'],'hstab','swing_hstab')
    joint('stabilizer',(X(62.84),0,7.92),(0,1,0),rad(5),'trim','hstab','swing_hstab')
    # Horizontal stabilizer, 22.17 m span, inboard and outboard elevators each side.
    for side in (1, -1):
        tag = 'L' if side > 0 else 'R'
        hs = Surface(lambda y: 58.9+.734*(y-1), lambda y: 65.8+.317*(y-1), lambda y: 7.6+y*math.tan(rad(7)),
                     lambda y: .09, (0, 1, 0), UP, side)
        hs.solid(f'Horizontal stabilizer {tag}', [0, 5.5, 10.6], 0, .716, 'white', 'hstab', 'stabilizer')
        hs.solid(f'Stabilizer tip {tag}', [10.6, 11.085], 0, 1, 'white', 'hstab', 'stabilizer')
        hs.trailing(f'Stabilizer {tag}', .72, 0, 10.6,
                    [(f'elevator_{tag}_in', 2.78, 5.6, rad(22), 'elevators', DOWN, None),
                     (f'elevator_{tag}_out', 5.7, 10.55, rad(22), 'elevators', DOWN, None)],
                    'hstab', 'white', 'stabilizer')

    for key in ('rudder_lower','rudder_upper'):knuckle(fin,key,.7)
    for side,tag in air.SIDES:
        hs.side=side
        for part in ('in','out'):knuckle(hs,'elevator_'+tag+'_'+part,.72)

def glazing():
    # Flight deck glazing, the nose's main-deck window row and door outlines; all-white body, no logos.
    for side in (-1, 1):
        skin_patch('Windshield', 4.45, 5.55, 38, 86, 'glass', 'windshield', side)
        skin_patch('Side window 1', 5.7, 6.45, 30, 62, 'glass', 'windshield', side)
        skin_patch('Side window 2', 6.6, 7.2, 30, 56, 'glass', 'windshield', side)
        for n in range(11):
            skin_patch('Nose window', 2.2+n*.48, 2.42+n*.48, 11, 17, 'glass', 'cockpit', side, lift=.012, ns=1, na=1)
        for s0, s1, a0, a1 in ((8.3, 8.35, -8, 26), (9.25, 9.3, -8, 26), (8.3, 9.3, 25, 26), (8.3, 9.3, -8, -7)):
            skin_patch('Crew door outline', s0, s1, a0, a1, 'control', 'cockpit', side, lift=.012)


def barrel(name,a,b,part,hinge=None):
    count=math.ceil((b-a)/.18)
    rows=[[hull_point(s,k*math.tau/SIDES) for k in range(SIDES)] for s in base.span(a,b,count)]
    if part=='cockpit':
        # Replace the original circular lower lobe with the 747 nose-section
        # stations used by the wheel door seals. Keep the raised upper deck.
        for row in rows:
            for i,pt in enumerate(row):
                theta=i*math.tau/SIDES
                if math.sin(theta)>=0:continue
                r,z,h=c.profile(base.HULL,LENGTH/2-pt.x)
                pt.y=r*math.cos(theta)
                pt.z=z+h*math.sin(theta)
    ob=mesh(name,[p for row in rows for p in row],grid_faces(len(rows),SIDES,caps=False),'white',part,hinge)
    bpy.context.view_layer.update()
    return ob

def bay():
    pivot=(X(BREAK),4.254,7.91)
    for part in ('fuselage','vstab','hstab'):
        joint('swing_'+part,pivot,(0,0,1),rad(93),'swingtail',part,probe=(X(TAILCONE),0,8),want=PORT)
    nose=barrel('Flight deck and nose section',0,DOME0,'cockpit')
    shell=barrel('Enlarged cargo fuselage',DOME0,BREAK,'fuselage')
    barrel('Swing tail fuselage',BREAK+.04,TAILCONE,'fuselage','swing_fuselage')
    for ob,(a,b,w),z in [(nose,base.NOSE,4.977),(shell,base.MAIN,4.81),(shell,base.BODY,4.747)]:
        recess(ob,(X(b),-w,0),(X(a),w,z))
    ob=fairing([(s+base.DM,r,z,h) for s,r,z,h in [(24.091,2.62,3.515,.417),(27.571,3.78,3.389,1.262),
        (32.685,4.214,3.345,1.57),(39.733,4.14,3.356,1.584),(42.81,3.54,3.436,1.306),(45.535,2.68,3.884,.226)]])
    panels.open_wheel_bay(ob,*base.BODY,4.75)
    # The aft split is open. Raised deck and rails terminate on either side of the seam.
    def rib(s,angle,offset):
        p=hull_point(s,rad(angle),offset)
        # The lower lobe is under the deck. End the hoops at its edges.
        if p.z<5.16:
            p.y=math.copysign(3.102+offset,p.y)
            p.z=5.16
        return p
    for a,b,j in [(14.84,48.49,None),(48.56,54.23,'swing_fuselage')]:
        w=2.966 if j else 3.036
        extrude('Roller deck',[(X(u),v,5.074) for u,v in [(a,-w),(a,w),(b,w),(b,-w)]],
                (0,0,.115),'trim','fuselage',j)
        for side in (1,-1):
            for y in (.853,2.363):
                for z in (-.167,.167):
                    rod('Pallet rail',(X(a),side*y+z,5.15),(X(b),side*y+z,5.15),.044,M['metal'],'fuselage',j)
                for i in range(int((b-a)*1.73)):
                    x=X(a+.224+i/1.73)
                    rod('Cargo roller',(x,side*y-.142,5.178),(x,side*y+.142,5.178),.069,M['steel'],'fuselage',j,14)
            for deg in (23,52):
                sidept=hull_point(a,rad(deg),-.175)
                rod('Luminaire rail',(X(a),side*sidept.y,sidept.z),(X(b),side*sidept.y,sidept.z),
                    .052,M['ice'],'fuselage',j)
        for s in base.span(a+.098,b-.106,round((b-a)/1.44)+1):
            strip('Hold frame',[[rib(s+dx,t,q) for t in range(-24,205,4)]
                for dx,q in [(-.055,-.015),(-.055,-.111),(.055,-.111),(.055,-.015)]],'metal','fuselage',j)
        s=b-.058 if not j else a+.059
        strip('Swing joint',[[hull_point(s+u,k*math.tau/SIDES,q) for k in range(SIDES)] for u,q in
              [(-.039,.023),(.039,.023),(.039,-.139),(-.039,-.139)]],'control','fuselage',j,True,True)
        s=54.25 if j else 14.85
        mesh('Pressure partition',[hull_point(s,k*math.tau/SIDES) for k in range(SIDES)],
             [tuple(range(SIDES))],'bay','fuselage',j)
    for z in (6.6,9.66):
        rod('Pivot pin',(pivot[0],4.254,z-.432),(pivot[0],4.254,z+.432),.112,M['steel'],'fuselage')
        for i in range(3):
            j='swing_fuselage' if i==1 else None
            offset=-.284+i*.284
            rod('Swing socket',(pivot[0],4.254,z+offset-.128),(pivot[0],4.254,z+offset+.128),
                .183,M['blue'],'fuselage',j,28)
            rod('Hinge lug',(pivot[0],4.254,z+offset),(pivot[0]+(-.772 if j else .772),3.571,z+offset),
                .114,M['white'],'fuselage',j)
    glazing()
    empennage()

def run():
    with setup(LENGTH,base.HULL,base.NOSE,base.MAIN,base.N,base.MID,11,base.R,.635,3.677,4.81):
        d.wheel=detail.wheel
        bay()
        for f,tag in air.SIDES:
            air.wing(f,tag,base.Wing())
            build_engine(f,11.44,1)
            build_engine(f,21.,2)
        gear(base.kit,.284)
        for f,tag in air.SIDES:base.body_truck(f,tag)
        detail.hardware()
        for f,tag in air.SIDES:
            d.RIG['nose_door_fwd_'+tag].update(angle=-f*1.536,travel=(0,f*.26,-.06))
        detail.label()
        anchors=dict(cockpit=P(4,0,8.6),windshield=P(5,1.3,8.8),fuselage=P(30,0,12.1),
            engine=P(22.5,11.44,2.67),wingtip=P(47,32.,7.8),wing=P(36,15,5.2),
            vstab=P(66,0,18),hstab=P(65,7,8.8),gear=P(base.MID,5.5,1))
    save('dreamlifter','747-400 LCF / PW4062',anchors,4,6.43,base.R,45,
        extra=dict(slats=('克魯格襟翼','Krueger flaps','クルーガーフラップ'),
                   swingtail=('擺尾式貨艙門','Swing tail','スイングテール貨物扉')),nativeTrucks=True)

if __name__=='__main__':run()
