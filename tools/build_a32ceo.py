"""First-generation A318, A319 and A320. See individual Airbus AC 2-2-0
and 2-7-0 drawings, not the NEO nacelle or door layout. Distances in m.
"""
import sys
from airframe_parts import *
from build_a220 import bd,settings
from classic_shell import pressure,window
from classic_fans import short_haul
from transport_parts import braked_wheel
import build_a321neo_blender as ac

# Length, WB, intake, rear door, forward and aft hold, exit(s), number of
# windows before/after, apron height, span, tip and fin colours.
TYPES={
    'a318':(31.45,10.25,8.81,23.41,7.89,18.97,[12.89],12,16,12.56,34.10,(.055,.178,.438)),
    'a319':(33.84,11.04,9.52,25.81,8.16,20.56,[13.68],13,19,11.76,34.10,(.022,.071,.165)),
    'a320':(37.57,12.64,11.12,29.53,8.16,22.69,[14.43,15.28],15,24,11.76,35.80,(.94,.177,.044))
}

def fence(w,tag):
    # Arrow-shaped wing tip fence with a short lower lobe; wrap the tip
    # with a tapered fairing instead of abruptly terminating the airfoil.
    y=16.9
    z=w.height(y)
    nose=w.le(y)
    f=w.side
    def point(s,r,h):return bd.P(nose+s,f*r,z+h)
    def edge(dh,le,te,r):
        return [point(le+(te-le)*u,r+sign*max(.002,d.naca(u,.041)*(te-le)),dh)
                for sign in (1,-1) for u in (span(0,1,22) if sign>0 else span(1,0,22))]
    rows=[(-.491,.682,.827,17.011),(-.442,.627,.857,17.01),(-.207,.338,1.099,17.008),
          (-.04,.118,1.323,17.006),(0,.066,1.417,17.006),(.136,.306,1.439,17.006),
          (.642,1.168,1.713,17.02),(.736,1.349,1.773,17.021),(.749,1.404,1.741,17.021)]
    strip('Wing tip fence '+tag,[edge(*r) for r in rows],'blue','wingtip',None,True,True)
    w.solid('Tip transition '+tag,[16.897,16.971,17.011],0,1,'white','wingtip')
    oval('Position lamp',point(.183,17.004,.018),(.124,.046,.053),'red' if f>0 else 'green','wingtip')

class Wing:
    # AC 2-2-0. Move the inboard hinge behind the gear leg envelope.
    stroke=(-.602,0,-.139)
    def __init__(self,k):self.k=k
    def geometry(self):
        edges=[2.79,4.605,6.45,8.12,9.85,11.46]
        self.spans=[(a+.036,b-.036) for a,b in zip(edges,edges[1:])]
        return ac.wing_le,ac.wing_te,lambda y:3.196+.108*(y-2),lambda y:.135-.003*y,2.30,6.45,16.9,edges,[
            (2.422,5.38),(6.12,8.58),(8.64,11.43),(11.49,14.21),(14.27,16.805)],[
            (2.392,6.398,.907,[4.87]),(6.512,12.264,.745,[8.30,11.91])],[(12.40,16.586)]
    def cut(self,ob):
        a,b,_=ac.MAIN_BAY
        ac.open_wheel_bay(ob,a,b,3.952,2.808)
        if ob.name.startswith(('Wing torsion','Root trailing','Rear spar')):
            ac.open_wheel_bay(ob,a,b,2.126,3.499)
    def finish(self,w,f,tag):
        if self.k=='a320':ac.build_sharklet(w,tag)
        else:fence(w,tag)
        w.solid('Outer trailing edge',[16.63,16.9],.701,1,'white','wingtip')

def tail(height):
    extra=height-11.76
    y0=5.55
    def front(z):
        return ac.LENGTH-7.48+.785*(z-5.64)/(1+extra/6.12)
    def back(z):
        return ac.LENGTH-2.27+.241*(z-5.64)/(1+extra/6.12)
    fin=d.Surface(front,back,lambda z:0,lambda z:.122-.007*(z-5),(0,0,1),(0,1,0))
    fin.solid('Swept vertical stabilizer',span(5.10,height-.164,28),0,.739,'blue','vstab',nf=20)
    fin.hinged('rudder',y0+.027,height-.195,.759,rad(27),'rudder','vstab','control',(0,1,0))
    fin.solid('Fin heel',[5.10,y0],.739,1,'blue','vstab')
    cap=d.Surface(lambda z:front(z)+.104*((z-height+.164)/.164)**2,
                  lambda z:back(z)-.071*((z-height+.164)/.164)**2,
                  lambda z:0,lambda z:fin.tc(z)*(1-.37*((z-height+.164)/.164)**2),(0,0,1),(0,1,0))
    cap.solid('Rounded cap',span(height-.164,height,10),0,1,'blue','vstab',nf=22)
    fillet=d.Surface(lambda z:ac.LENGTH-8.93+.20*(z-5.40)+1.78*((z-5.40)/.75)**.55,
                     lambda z:front(z)+.52,lambda _:0,lambda _:.16,(0,0,1),(0,1,0))
    fillet.solid('Dorsal fillet',span(5.40,6.15,21),0,1,'blue','vstab')
    for f,tag in bd.SIDES:
        h=d.Surface(lambda y:ac.LENGTH-6.02+.657*y,lambda y:ac.LENGTH-2.05+.239*y,
                    lambda y:4.35+.10*y,lambda _:.096,(0,1,0),(0,0,1),f)
        parent='trim_'+tag
        joint(parent,h.point(1.3,.29),(0,1,0),rad(7),'trim','hstab')
        h.solid('Stabilizer root sleeve',span(.45,1.62,7),0,.72,'white','hstab',parent,nf=16)
        h.solid('Trimmable stabilizer',span(1.62,6.225,16),0,.72,'white','hstab',parent,nf=16)
        h.hinged('elevator_'+tag,1.658,6.10,.739,rad(25),'elevators','hstab','control',(0,0,1),parent=parent)
        h.solid('Tailplane tip',[6.144,6.225],.72,1,'white','hstab',parent)

def well(f,tag,trunnion=(3.385,2.55)):
    P=bd.P
    a,b,_=ac.MAIN_BAY
    for s in (a,b):
        strip('Main well bulkhead',[[P(s,f*y,1.569+.066*y*y),P(s,f*y,3.609)]
              for y in span(0,2.126,21)],'bay','gear')
    strip('Well roof',[[P(s,0,3.61),P(s,2.126*f,3.61),P(s,2.126*f,3.503)] for s in (a,b)],'bay','gear')
    strip('Saddle',[[P(s,y*f,z) for y,z in [(1.904,3.60),(2.088,3.584),(2.158,3.534),(2.33,3.486),
          (2.48,3.457)]] for s in (a-.026,b+.026)],'white','fuselage')
    def cover(name,start,end,y0,y1,z,first,last,angle,motion,part=None):
        k=part or name+'_'+tag
        def point(s,y,dz=0):return P(s,f*y,z(s,y)+dz)
        if not part:
            joint(k,first,last-first,rad(angle),'gear','gear',motion=motion,
                  probe=point(start+.091,y0+.043 if y0<.1 and y1<1 else y1-.071),want=(0,0,-1))
        strip(name,[[point(s,y,dz) for dz,yy in [(0,span(y0,y1,16)),(.019,span(y1,y0,16))] for y in yy]
              for s in span(start,end,30)],'white','gear',k,True,True)
    z=lambda s,y:bd.depth(s,y)-.013
    cover('nose_door',1.898,4.759,.009,.573,z,P(1.89,f*.618,z(1.89,.618)-.095),
          P(4.76,f*.618,z(4.76,.618)-.095),83,d.FOLDING_DOOR_TRAVEL)
    cover('Nose leg cover',4.792,5.592,.008,.251,z,None,None,0,None,'gear_nose')
    low=lambda s,y:1.569+.066*y*y
    cover('main_door',a+.018,b-.018,.012,2.084,low,P(a,f*.006,1.548),P(b,f*.006,1.548),87,d.FOLDING_DOOR_TRAVEL)
    # Contoured upper leg fairing follows the strut. A fixed rim runs up
    # to the cut wing skin; the centre doors re-close after the legs clear.
    pv=P((a+b)/2-.207,f*trunnion[0],trunnion[1])
    inv=Matrix.Rotation(f*rad(102),3,'X')
    def leaf(s,y,dz=0):
        z=1.858+.219*(y-2.084)+.058*(s-(a+b)/2)**2
        return pv+inv@(P(s,y*f,z+dz)-pv)
    lip=3.406 if trunnion[1]>2.60 else 3.438
    strip('Leg fairing',[[leaf(s,y,dz) for dz,yy in [(0,span(2.11,lip,16)),(.029,span(lip,2.11,16))]
          for y in yy] for s in span(a+.018,b-.018,19)],'white','gear','gear_'+tag,True,True)
    for y in (2.493,3.108):
        t=(3.355-y)/1.94
        rod('Arm',leaf((a+b)/2-.165,y,.01),pv.lerp(P((a+b)/2,3.795*f,.578),t),.026,'steel','gear','gear_'+tag)
    # An articulated outboard link closes the shoulder after the strut.
    shoulder='shoulder_door_'+tag
    joint(shoulder,P(a,3.962*f,2.708),(1,0,0),f*rad(62),'gear','gear',
          motion=[(0,1),(.83,1),(1,0)])
    strip('Well side return',[[P(s,f*y,z) for y,z in [(lip+.024,2.162),(3.552,2.19),
            (3.737,2.31),(3.862,2.505),(3.952,2.708)]] for s in span(a+.016,b-.016,16)],'white','gear',shoulder)
    strip('Shoulder lip',[[P(s,f*y,z) for y,z in [(3.945,2.697),(3.971,2.766),(3.95,2.9),(3.871,3.02)]]
          for s in (a,b)],'white','gear')
    # Bridge the shallow shoulder well to the arch. The wing skin is
    # relieved for the gear and does not form a continuous ceiling here.
    strip('Shoulder ceiling',[[P(s,f*y,2.808) for y in (2.119,3.956)]
          for s in (a,b)],'bay','gear')
    strip('Arch return',[[P(s,f*2.126,z) for z in (2.808,3.503)] for s in (a,b)],'trim','gear')
    for s in (a,b):
        strip('Well end return',[[P(s,f*y,1.862+.218*(y-2.11)),P(s,f*y,2.81)]
            for y in span(2.11,3.703,16)],'bay','gear')

def gear(wb,tyres=None,trunnion=(3.385,2.55)):
    P=bd.P
    for tag,f in [('nose',0),('L',1),('R',-1)]:
        k='gear_'+tag
        y=f*3.795
        x=5.07+(wb if f else 0)
        r,width,gap=(.578,.417,.46355) if f else (.315,.185,.25)
        if tyres:r,width,gap=tyres[bool(f)]
        pivot=P(x-.207 if f else x,f*trunnion[0],trunnion[1] if f else 2.70)
        wheel=P(x,y,r)
        joint(k,pivot,(1,0,0) if f else (0,1,0),rad(102 if f else 92),'gear','gear',
              probe=wheel,want=(0,-f,0) if f else (1,0,0),motion=d.GEAR_TRAVEL)
        rod('Gear cylinder',pivot,pivot.lerp(wheel,.61),.143 if f else .093,'control','gear',k,24)
        rod('Polished piston',pivot.lerp(wheel,.52),wheel,.094 if f else .064,'silver','gear',k,22)
        rod('Drag brace',pivot+Vector((.33 if f else .65,0,.02)),pivot.lerp(wheel,.52),.048,'steel','gear',k)
        tube('Torque links',[pivot.lerp(wheel,.542),pivot.lerp(wheel,.696)-Vector((.205,0,0)),
            pivot.lerp(wheel,.826)],.032,'trim','gear',k)
        parent=k
        if not f:
            parent='steer_nose'
            joint(parent,P(x,y,.704),(0,0,1),rad(45),'steer','gear',k)
        rod('Axle',wheel-Vector((0,gap,0)),wheel+Vector((0,gap,0)),.062,'steel','gear',parent,22)
        wk='wheel_'+tag
        joint(wk,wheel,(0,1,0),5*tau,'wheels','gear',parent)
        for side in (-1,1):
            braked_wheel(tag+str(side),P(x,y+gap*side,r),wk,r,width)
    for f,tag in bd.SIDES:well(f,tag,trunnion)

def body(k,plan,*,middle=None,bulk=None,window_rows=None):
    length,wb,_,rear,front,aft,exits,before,after,*_=plan
    fairing=c.loft('Belly fillet',[(ac.station_x(s),y,z,r) for s,y,z,r in c.sampled(ac.FAIRING,.128)],
                   d.M['white'],'fuselage',sides=72)
    ac.open_wheel_bay(fairing,*ac.MAIN_BAY[:2],3.73,3.8)
    ac.radome_seam()
    for s in (7.35,length-11.86):
        foil('VHF antenna',[(bd.P(s,0,5.71),.209),(bd.P(s+.189,0,6.018),.088)],(-1,0,0),(0,1,0),'white','fuselage')
    d.revolve('APU outlet',bd.P(length-.33,0,4.607),[(0,.207),(.316,.142),(.321,.118),(.206,.116)],'trim','fuselage')
    m=5.07+wb
    for f,tag in bd.SIDES:
        cuts=[('fore',4.633,5.447,3.196,5.011),('aft',rear-.408,rear+.408,3.209,5.003)]
        if k=='a321':
            for label,station in [('forward_exit',13.84),('aft_exit',24.79)]:
                cuts.append((label,station-.402,station+.402,3.209,4.942))
        elif middle:cuts.append(('mid',middle-.415,middle+.415,3.24,4.76))
        if f<0:
            if bulk:cuts.append(('lower_hold',bulk-.414,bulk+.414,2.33,3.165))
            cuts+=[('cargo_fwd',front-.87,front+.87,2.101,3.228),('cargo_aft',aft-.87,aft+.87,2.109,3.236)]
            if k=='a320':cuts.append(('lower_hold',25.884,26.696,2.33,3.165))
        pressure(f,tag,length,cuts,[(1.88,4.78,.59,3.72),(4.78,5.62,.275,3.52),(m-.72,m+.72,0,3.61)])
        ac.cockpit_pane('Windshield',ac.WINDSCREEN,f,ac.front_glass_point)
        for name,quad in ac.SIDE_PANES:ac.cockpit_pane(name,quad,f,ac.side_glass_point)
        tube('Wiper',[ac.front_glass_point(u,v,f,.037) for u,v in ((.691,4.186),(.529,4.248),(.214,4.251))],
             .014,'ink','windshield')
        for s in (1.15,1.49):
            rod('Pitot probe',ac.shell_point(s,-11,f),ac.shell_point(s-.19,-13,f,.125),.019,'steel','cockpit')
        for s in exits:
            ac.outline('Overwing hatch',s-.291,s+.291,-6.5,20.5,f)
            ac.glazing('Release',s-.109,s+.109,17,18,f,'fuselage','trim')
        for s in window_rows or span(6.138,exits[0]-.756,before-1)+exits+span(exits[-1]+.731,rear-1.218,after-1):
            window(s,4.05,f,.125,.174)
        for s in ((5.04,13.84,24.79,rear) if k=='a321' else (5.04,middle,rear) if middle else (5.04,rear)):
            patch('Door step',lambda x,z,h:bd.wall(x,z,f,h),s-.429,s+.429,3.107,3.162,'steel','fuselage',off=.019,nt=3)
        for j in (0,1):
            s0=rear+.976+.289*j
            patch('Tail sweep',lambda x,t,h:bd.section(x,2.29-.418*(x-s0)+t,f,h),
                  s0,s0+4.926,0,.082 if j else .21,'gold' if j else 'blue','fuselage',off=.021,ns=47,nt=5)

def build(k):
    plan=TYPES[k]
    length,wb,inlet,rear,_,_,_,_,_,height,width,color=plan
    small=k=='a318'
    delta=round(16.90-wb,2)
    shift=round(44.51-length,2)
    hull=[(s-shift if s>30 else s,w,z,r) for s,w,z,r in ac.HULL]
    stations=[(s,w,z-r,z+r) for s,w,z,r in hull]
    main=5.07+wb
    fair=[(plan[4]+1.039,1.43,2.66,.1),(main-4.403,2.,2.68,.53),(main-1.47,2.22,2.60,.92),
          (min(main+1.866,plan[5]-1.71),2.20,2.67,.44),(plan[5]-1.04,1.42,2.73,.09)]
    bd.materials(length)
    d.M['blue']=c.material('Tail',color,.16)
    d.M['gold']=c.material('Stripe',(.371,.649,.924) if small else (.819,.095,.054) if k=='a319' else (.195,.24,.269),.16)
    d.M['seal']=d.M['ink']
    d.M['cockpit_glass']=d.M['glass']
    cfg=dict(HULL=hull,FAIRING=fair,HEIGHT=height,LENGTH=length,HALF_SPAN=width/2,WING_SHIFT=delta,
             TAIL_SHIFT=shift,SHORT=True,UPDATED=True,A319=k=='a319',MAIN_BAY=(main-.72,main+.72,2.88))
    with settings((bd.air,dict(NEO=False,WIDE=False)),(ac,cfg),(d,dict(X=ac.station_x)),(bd,dict(ST=stations,L=length))):
        body(k,plan)
        for f,tag in bd.SIDES:
            bd.air.wing(f,tag,Wing(k))
            short_haul(bd.P(inlet,5.75*f,1.759 if small else 1.708),tag,small,'blue' if k=='a319' else 'white')
        tail(height)
        gear(wb)
        P=bd.P
        anchors=dict(cockpit=P(3.58,0,5.25),windshield=P(2.42,1.013,4.407),fuselage=P(8.657,1.991,3.778),
             gear=P(main,3.78,.869),engine=P(inlet+.557,5.75,1.802),wing=P(main+.766,9,3.767),
             wingtip=P(inlet+11.336,width/2-.05,5.172 if k!='a320' else 6.42),
             vstab=P(length-3.46,0,9.46),hstab=P(length-2.146,4.89,4.863))
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    labels=dict(bd.LABELS,trim=('水平安定面配平','Stabilizer trim','水平安定板トリム'))
    if small:labels['reverse']=('翻門式反推','Pivoting reverser doors','反転ドア式逆噴射')
    if k=='a320':labels['lower_hold']=('散裝貨艙門','Bulk cargo door','バルク貨物扉')
    controls=[(a,tr(*t),-1 if a in ('steer','ailerons','rudder','elevators','trim') else 0) for a,t in labels.items()]
    engine='CFM56-5B' if small else 'IAE V2500-A5'
    d.export_model(k,k,'SKY ARCHIVE / '+k.upper()+' / '+engine,controls,anchors,bd.demo,
         takeoff=dict(batch=429,revision=1,engines=2,wheelRadius=.578*c.SCALE,takeoffFlaps=.48,
                     wheelCycleTurns=5,viewExtent=7.27 if small else 6.94 if k=='a319' else 6.54,fixedGear=False,tailwheel=False,concept=False))
if __name__=='__main__':build(sys.argv[-1])
