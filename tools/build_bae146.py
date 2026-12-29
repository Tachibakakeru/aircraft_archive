"""BAe 146 and Avro RJ. Dimensions in metres, positive stations aft.
UK.TC.A.00134 and EASA.A.182 for lengths/engines; BAE Systems table
reproduced in Bradford, table 12, for separate short and long wheelbases.
Offsets apply to rigid structural groups, never to the aircraft as a whole.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from classic_transport import *
from build_b707 import rounded
from build_q400 import tracks
import classic_fans
FAMILY={
    'b461':('BAe 146-100',26.19,10.09,21),
    'bae146':('BAe 146-200',28.55,11.20,25),
    'b463':('BAe 146-300',31.00,12.52,29),
    'rj70':('Avro RJ70',26.19,10.09,21),
    'rj85':('Avro RJ85',28.55,11.20,25),
    'rj100':('Avro RJ100',31.00,12.52,29),
}
K=sys.argv[-1] if '--' in sys.argv else 'bae146'
NAME,L,BASE,PANES=FAMILY[K]
RJ=K.startswith('rj')
D=L-28.55                  # aft fuselage and empennage
S=BASE-11.20               # wing group, powerplants and gear

N=2.17
M=N+BASE
Y=2.36
R=.4953
A=M-.765
B=M+.778
NOSE=(.733,2.547,.444)
HULL=[(0,.014,1.471,.018),(.069,.309,1.492,.113),(.342,.69,1.58,.297),(.88,1.012,1.715,.492),
    (1.625,1.279,1.816,.733),(1.992,1.394,1.912,.831),(2.378,1.469,2.043,1.051),
    (2.967,1.601,2.244,1.369),(3.641,1.721,2.391,1.618),(4.676,1.779,2.458,1.774),
    (6.043,1.782,2.467,1.787),(16.728,1.782,2.467,1.787),(18.11,1.767,2.499,1.749),
    (20.19,1.652,2.718,1.571),(21.776,1.406,2.931,1.347),(23.603,1.003,3.199,1.059),
    (24.154,.901,3.279,.934)]
HULL=[(x+(D if x>16 else 0),w,z,h) for x,w,z,h in HULL]

def barrel():
    for f,tag in air.SIDES:
        h=1.829 if f==1 else 1.473
        doors=[('forward',4.428,5.279,1.969,1.969+h),('aft',20.118+D,20.969+D,1.969,1.969+h)]
        if f<0:
            doors.extend([('cargo_fwd',6.139,7.478,.938,1.844),('cargo_aft',16.981+D,18.252+D,.978,1.885)])
        pressure(f,tag,HULL[-1][0],doors,[(*NOSE,2.206),(A,B,0,1.998)],-56)
        air.windows(f,(2.737,.482,[(2.413,2.856),(2.978,3.182),(3.62,3.568)]))
        pitot(f,1.133,2.16)
        for x in span(5.857,19.514+D,PANES-1):window(x,2.938,f,.14,.184)
        if K=='b463':
            # Under-wing exit option. Align the hatch with a real glass station.
            centre=5.857+(19.514+D-5.857)*13/(PANES-1)
            seams(centre,2.312,.254,.914,f)
        for i,col in enumerate(('blue','gold')):
            patch('Cheatline',lambda x,t,h:bd.section(x,1.718+t-.044*max(0,x-18-D),f,h),5.431,19.804+D,
                i*.092,.072+i*.027,col,'fuselage',off=.016,ns=104,nt=4)
    for x in (5.68,17.346+D):
        h=bd.ring(x)[2]
        foil('Blade antenna',[(P(x,0,h-.08),.251),(P(x+.147,0,h+.258),.062)],
            (-1,0,0),(0,1,0),'white','fuselage')
    c.loft('Wing glove',[(bd.X(x+S),r,z,h) for x,r,z,h in c.sampled([(8.025,.318,3.992,.106),
        (9.478,1.48,4.024,.428),(11.111,1.723,4.069,.511),(13.93,1.612,4.116,.395),
        (15.179,.94,4.159,.211),(16.132,.217,4.173,.104)],.093)],d.M['white'],'fuselage',sides=62)

def nose():
    class Kit:
        nose_pair=(.2065,.19558)
        bar_scale=.699
        nose_hinge=1.397
    air.rolling_gear('nose',0,Kit())
    for f,tag in air.SIDES:
        for i,(a,b) in enumerate(((.743,1.741),(1.762,2.533))):
            k='nose_door_'+tag+str(i)
            panels.bay_panel(k,a,b,.009,.427,f,lambda s,y:bd.depth(s,y)-.004,-f*89,hinge_outside=True)
            hinge_offset(k,-.056)
            if i==0:d.RIG[k]['motion']=[(0,0),(.139,1),(.841,1),(1,0)]

def trucks(f,tag):
    # The wheels lift nearly vertically into side fairings. The lower
    # link compensates for roll so the axles finish horizontal.
    k='gear_'+tag
    j='lever_'+tag
    wb='wheel_'+tag
    level='carrier_'+tag
    a=P(M,1.465*f,1.766)
    b=P(M,1.749*f,1.088)
    c0=P(M,Y*f,R)
    joint(k,a,(1,0,0),-f*rad(67.9524),'gear','gear',motion=d.GEAR_TRAVEL)
    joint(j,b,(1,0,0),f*rad(117.9297),'gear','gear',k,motion=d.GEAR_TRAVEL)
    joint(level,c0,(1,0,0),-f*rad(49.9773),'gear','gear',j,motion=d.GEAR_TRAVEL)
    joint(wb,c0,(0,1,0),tau,'wheels','gear',level)
    rod('Axle',c0-Vector((0,.355,0)),c0+Vector((0,.355,0)),.069,'steel','gear',level)
    for g in (-1,1):
        off=Vector((.617*g,0,0))
        rod('Pivot pin',b+off*.869,b+off*1.153,.049,'steel','gear',k)
        rod('Recoil unit',a+off*1.112,a.lerp(b,.668)+off*1.112,.065,'trim','gear',k)
        rod('Sliding stem',a.lerp(b,.601)+off*1.112,b+off*1.112,.044,'steel','gear',k)
        rod('Wheel lever',b+off*.932,c0+off*.932,.057,'trim','gear',j)
        rod('Bogie yoke',c0,c0+off,.048,'steel','gear',level)
        pt=c0+Vector((0,g*.355,0))
        d.wheel(tag,pt,wb,R,.3302)
        rod('Bearing',pt+Vector((0,g*.145,0)),pt+Vector((0,g*.17,0)),.106,'trim','gear',wb)
    # Separate side fairings and hollow bays bounded by fore/aft ribs.
    def low(v):return .711+.066*(v-1.382)**2
    def crown(v):return 2.077-.124*max(0,v-2.46)**2
    def ring(x,u=1):
        def xy(v,z):return P(x,f*(1.254+u*(v-1.254)),1.478+(z-1.478)*u)
        return [xy(v,low(v)) for v in span(.729,2.972,28)]+[xy(2.972+.144*sin(t),
             (crown(2.972)+low(2.972)+(low(2.972)-crown(2.972))*cos(t))/2) for t in span(0,pi,27)[1:-1]]+[
             xy(v,crown(v)) for v in span(2.972,.729,28)]
    for x,dist in [(A,-1.335),(B,1.517)]:
        strip('Wheel blister',[ring(x+dist*sin(t),max(.023,cos(t))) for t in span(0,pi/2,23)],
              'white','gear',None,True,True)
    strip('Belly duct',[[P(x,f*y,bd.depth(x,y)) for y in span(0,.754,12)] for x in span(A,B,21)],'white','gear')
    strip('Sponson',[ring(x)[28:]+ring(x)[:7] for x in span(A,B,19)],'white','gear')
    strip('Inboard liner',[[P(x,f*.72,.776),P(x,f*.72,1.995),P(x,f*2.965,1.995),
        P(x,f*2.965,1.134)] for x in span(A,B,16)],'bay','gear')
    for i,u,v,axis,angle in [(0,1.235,1.819,1.235,85),(2,2.418,2.96,2.967,-104),(1,1.842,2.405,2.967,-104)]:
        leaf='gear_door_'+tag+str(i)
        if i==1:
            joint(leaf,P(M,2.413*f,low(2.413)-.031),(1,0,0),f*rad(163),'gear','gear','gear_door_'+tag+'2',motion=[(0,1),(.83,1),(.89,1),(1,0)])
        else:
            joint(leaf,P(M,axis*f,low(axis)-.009),(1,0,0),f*rad(-angle),'gear','gear',motion=[(0,1),(.817,1),(.894,0),(1,0)] if i else [(0,0),(.136,1),(.831,1),(1,0)])
        strip('Blister door',[[P(x,f*y,low(y)+z) for z,g in [(0,1),(.024,-1)] for y in span(u,v,23)[::g]]
              for x in span(A+.014,B-.014,9)],'white','gear',leaf,True,True)

def power(f,tag):
    for i,(x,y,z) in enumerate(((8.629,4.082,2.241),(9.642,6.765,2.181))):
        loc,rev,shell=classic_fans.front(P(x+S,y*f,z),tag+str(i),32,.509,.595,.736,.725,1.287,'white',False,16)
        rev('LF507 bypass duct' if RJ else 'ALF502 bypass duct',[(1.303,.724),(1.413,.721),(1.937,.684),(2.163,.635),
             (2.193,.601),(2.142,.586),(1.547,.628),(1.547,.419)],'white')
        rev('Exhaust',[(1.502,.456),(2.053,.458),(2.277,.43),(2.636,.339),(2.652,.304),
            (2.173,.271),(2.123,.003)],'trim')
        rev('Nozzle lip',[(2.448,.391),(2.57,.377),(2.664,.342),(2.659,.321)],'steel')
        rev('Tail cone',[(2.113,.201),(2.384,.167),(2.744,.008)],'steel')
        if RJ:
            # LF507 installation. Access band and paired service latches.
            rev('Aft inspection band',[(1.839,.697),(1.863,.695)],'steel')
            for sign in (-1,1):
                for u in (1.47,1.67):
                    oval('Nacelle latch',loc(u,.699*sign,-.086),(.053,.021,.016),'trim','engine')
        foil('Pylon',[(loc(1.31,0,.604),.701),(loc(1.636,0,.887),1.518),
             (loc(2.073,0,1.126),1.773),(loc(2.358,0,1.48),1.514)],
             (-1,0,0),(0,1,0),'white','engine',tc=.117)

class Wing:
    stroke=(-.313,0,-.124)
    def geometry(self):
        self.spans=[(1.95,4.066),(4.143,6.887),(6.968,9.122)]
        return (lambda y:S+9.658+.322*y,lambda y:S+14.079+.089*y,lambda y:4.064-.059*y,
            lambda y:.163-.00525*y,1.868,6.924,12.944,None,[],
            [(1.871,5.589,.746,(3.816,)),(5.677,9.229,.744,(6.491,9.049))],[(9.334,12.91)])
    def cut(self,ob):pass
    def finish(self,w,f,tag):
        rounded(w,f,12.944,13.17,.152,.191)
        for idx in range(2):
            r=d.RIG['flap_'+tag+'_'+str(idx)]
            r['angle']*=33/34

def brakes(f,tag):
    # Hollow, lateral, centre-split tail brake. The fuselage stops
    # at the bulkhead. No duplicate pointed tail inside the leaves.
    k='airbrake_'+tag
    pv=P(24.184+D,f*.918,3.309)
    joint(k,pv,(0,0,1),-f*rad(60),'airbrake','fuselage')
    pts=[(24.181+D,.898,3.286,.924),(24.659+D,.783,3.319,.834),
         (25.523+D,.483,3.379,.632),(26.327+D,.252,3.426,.478),(26.42+D,.211,3.451,.429)]
    def panel(s,t,h=0):
        w,z,b=c.profile(pts,s)
        return P(s,f*(.012+(w-h)*sin(t)),z+(b-h)*cos(t))
    strip('Brake inner',[[panel(s,t,.044) for t in span(.012,pi-.012,39)]
         for s,*_ in c.sampled(pts,.075)],'trim','fuselage',k)
    strip('Airbrake leaf',[[panel(s,t,h) for h,g in [(0,1),(.039,-1)]
          for t in span(.012,pi-.012,41)[::g]] for s,*_ in c.sampled(pts,.074)],'white','fuselage',k,True,True)
    for s in (24.437+D,25.007+D,25.617+D,26.098+D):
        strip('Brake rib',[[panel(s,t,h) for h in (.042,.115)] for t in span(.028,pi-.028,30)],'steel','fuselage',k)
    for z in (3.023,3.543):
        rod('Brake lug',P(24.213+D,.838*f,z),P(24.365+D,.849*f,z),.046,'trim','fuselage',k)
    # Both anchors travel on mirrored arcs, hence the cylinder stays
    # transverse. Counter-rotate the rod ends and nest them telescopically.
    center=P(24.624+D,f*.606,3.312)
    arm='actuator_'+tag
    joint(arm,center,(0,0,1),f*rad(60),'airbrake','fuselage',k)
    rod('Brake bracket',center,P(24.624+D,.776*f,3.312),.061,'trim','fuselage',k)
    rod('Brake clevis',center-Vector((0,0,.096)),center+Vector((0,0,.096)),.036,'steel','fuselage',k)
    def sleeve(name,a,b,r,ri,mat):
        strip(name,[[center+Vector((w*cos(t),-f*u,w*sin(t))) for t in span(0,tau,36)[:-1]]
             for u,w in [(a,ri),(a,r),(b,r),(b,ri),(a,ri)]],mat,'fuselage',arm,True)
    if f==1:
        sleeve('Brake cylinder',0,1.171,.061,.035,'actuator')
        sleeve('Cylinder band',.967,1.042,.071,.045,'steel')
    else:
        rod('Chrome piston',center,center+Vector((0,1.173,0)),.028,'steel','fuselage',arm)
    for i in range(10):
        t=(i+.5)*pi/10
        datum=P(24.157+D,.715*sin(t)*f,3.283+.757*cos(t))
        rod('Pressure frame bolt',datum,datum-Vector((.021,0,0)),.034,'steel','fuselage')
    tube('Bulkhead stiffener',[P(24.158+D,.656*f*sin(t),3.283+.685*cos(t)) for t in span(.003,pi-.003,38)],
         .021,'graphite','fuselage')
    rod('Vertical frame',P(24.163+D,.049*f,2.484),P(24.163+D,.049*f,4.082),.017,'steel','fuselage')
    oval('Aft lamp',P(26.404+D,.134*f,3.453),(.048,.037,.057),'ice','fuselage',k)

def tail_unit():
    height=8.59 if L>30 else 8.61
    fin=d.Surface(lambda z:21.636+D+.729*(z-3.87),lambda z:26.232+D+.448*(z-3.87),
                  lambda z:0,lambda z:.113-.006*(z-3.87),d.UP,(0,1,0))
    fin.solid('Fin',span(4.246,height,19),0,.665,'navy','vstab',nf=23)
    fin.solid('Keel',[4.219,4.482],.666,1,'white','vstab')
    fin.solid('Fin cap',[7.686,height],.666,1,'navy','vstab')
    fin.hinged('rudder',4.571,7.623,.698,rad(27),'rudder','vstab','control',(0,1,0))
    foil('Dorsal fillet',[(P(19.912+D,0,4.194),3.724),(P(22.894+D,0,5.289),1.427)],
        (-1,0,0),(0,1,0),'navy','vstab',tc=.059)
    d.revolve('Top bullet',P(24.591+D,0,8.193),[(0,.018),(.583,.285),(1.513,.312),
        (2.51,.228),(3.807,.073),(3.959,.017)],'white','vstab')
    for f,tag in air.SIDES:
        h=d.Surface(lambda y:24.73+D+.455*y,lambda y:28.108+D+.079*y,lambda y:8.191-.026*y,
                    lambda y:.121-.007*y,(0,1,0),d.UP,f)
        h.solid('Stabilizer',[.148,5.551],0,.624,'white','hstab',nf=22)
        # The 146 trims with a discrete tab on each elevator. Leave a
        # real cut-out so the tab travels with, and relative to, its parent.
        key='elevator_'+tag
        a,b=h.point(.473,.681),h.point(5.482,.681)
        joint(key,a,b-a,rad(24),'elevators','hstab',probe=h.point(3,1),want=d.DOWN)
        h.solid('Elevator '+tag,[.473,5.482],.681,.897,'control','hstab',key)
        for lo,hi in ((.473,.811),(2.942,5.482)):
            h.solid('Tab cheek',[lo,hi],.898,1,'control','hstab',key)
        h.hinged('trim_'+tag,.832,2.921,.909,rad(18),'trim','hstab','steel',d.DOWN,parent=key)
        h.solid('Tip cap',[5.492,5.551],.625,1,'white','hstab')

def build():
    with setup(L,HULL,NOSE,(A,B,0),N,M,Y*2,R,.3048,1.766,1.995,False):
        barrel()
        nose()
        tail_unit()
        for f,tag in air.SIDES:
            with settings((panels,dict(flap_fairing=tracks))):
                air.wing(f,tag,Wing())
            power(f,tag)
            trucks(f,tag)
            brakes(f,tag)
        anchors=dict(windshield=P(2.592,.707,2.915),cockpit=P(3.228,1.422,2.987),
             fuselage=P(8.193,1.722,2.639),gear=P(M,Y,.536),engine=P(9.948+S,6.766,2.854),
             wing=P(12.861+S,8.238,3.697),wingtip=P(14.451+S,13.095,3.278),vstab=P(24.517+D,0,6.193),
             hstab=P(26.777+D,3.281,8.16))
    save(K,NAME+(' / LF507-1F' if RJ else ' / ALF502R-5'),anchors,4,max(6.717,13.17*12/L),R,
        extra=dict(trim=('升降舵配平片','Elevator trim tabs','昇降舵トリムタブ'),airbrake=('機尾減速板','Tail airbrake','尾部エアブレーキ'),
            spoilers=('卸升擾流板','Lift spoilers','リフトスポイラー')),takeoffFlaps=18/33)
if __name__=='__main__':build()
