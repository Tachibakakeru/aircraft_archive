"""727 series. D6-58324 pp. 12–19, short vs long plugs each side of the wing."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from boeing_classic import DECK,cli,loading_door,hatch_ports,load_floor
from boeing_classic import wiper,wheel,detailing,cove,Barrel,paint,surround,wing_lines,cowl_marks,loading_bay
from classic_transport import *
from classic_stairs import stairs
from classic_fans import front
from build_b707 import nose,cockpit,leading,rounded

TYPES=dict(b721='100 / JT8D-7',b721c='100C / JT8D-7',b721qc='100QC / JT8D-9',
           b727='200 / JT8D-9',b722a='200 Advanced / JT8D-15',b722f='200F Advanced / JT8D-17A')
K=cli('b727',TYPES) if __name__=='__main__' else 'b727'
SHORT=K.startswith('b721')
FREIGHT=K=='b722f'
LOAD=K in ('b721c','b721qc','b722f')
ADV=K in ('b722a','b722f')
S=-3.05 if SHORT else 0
D=-6.09 if SHORT else 0
L=46.68+D
N=4.60
M=23.88+S
HULL=nose(-.397)+[(x+D,r,z,h) for x,r,z,h in [(26.545,1.88,3.222,1.992),(29.31,1.818,3.275,1.939),
    (32.379,1.632,3.464,1.771),(34.839,1.442,3.681,1.539),(37.86,1.148,3.987,1.181),
    (39.817,.827,4.171,.912),(40.49,.713,4.216,.79)]]
class Gear:
    wheel=staticmethod(wheel)
    main_pair=(.377,.361)
    bar_scale=.87
    nose_pair=(.253,.252)
    split=.481
    outer=3.655
    nose_hinge=2.06
    partition=(.247,1.999,2.842)
    crown=2.542
    roof_h=2.967
    def underside(self,y):return 1.154+.048*min(1.88,y)**2+.219*max(0,y-1.88)
    def roof(self,y):return max(self.crown,self.roof_h-.024-6*max(0,y-1.564))
kit=Gear()
MAIN=M-.791,M+.791,kit.outer
NOSE=2.361,5.101,.497
STAIR=(32.722+D,36.974+D,.57,3.986)
class Wing:
    slat_gap=.044
    stroke=(-.655,0,-.064)
    def geometry(self):
        le=lambda y:16.21+S+.737*y
        te=lambda y:26.367+S-.119*y+.57*max(0,y-7.777)
        h=lambda y:2.187+.076*y
        tc=lambda y:.142-.0023*y
        self.spans=[(2.524,3.766),(3.835,5.071),(5.171,6.127),(7.859,8.978),
            (9.051,10.061),(10.143,11.328),(11.413,12.446)]
        q=span(7.037,15.774,4)
        slats=[(u+.033,v-.033) for u,v in zip(q,q[1:])]
        flaps=[(2.521,6.047,.834,(4.411,5.889)),(7.854,12.523,.774,(8.391,10.59,12.231))]
        return le,te,h,tc,2.521,7.777,15.854,None,slats,flaps,[(6.181,7.69),(12.641,15.776)]
    def cut(self,ob):
        panels.open_wheel_bay(ob,*MAIN[:2],3.821,kit.crown+.076)
        if ob.name.startswith("Root trailing"):
            panels.open_wheel_bay(ob,25.56+S,27.14+S,2.054,2.844)
        panels.open_wheel_bay(ob,*MAIN[:2],1.61,kit.roof_h)
    def finish(self,w,f,tag):
        cove(w,self.geometry()[9],.012)
        wing_lines(w,14.61,[5.04,7.777,9.42,11.23,13.64])
        rounded(w,f,15.854,16.46,1.104,.477)
        leading(w,tag,[(2.523,6.722,3)])
        # Three separate Fowler elements stacked along the deployed chord.
        for j,(u,v,frac,_) in enumerate(self.geometry()[9]):
            root=f'flap_{tag}_{j}'
            rem=1-frac
            x=frac+.418*rem
            for ob in d.OBJECTS:
                if ob.get('joint')!=root:continue
                if 'slide' in ob:del ob['slide']
                if not ob.name.startswith('flap_'):continue
                for p in ob.data.vertices:
                    y=abs(p.co.y)
                    # Preserve an airfoil all the way to the first slot.
                    # Clamping the chord used to fold the last four rows
                    # of each skin into the end cap.
                    c=w.te(y)-w.le(y)
                    station=(bd.L/2-p.co.x-w.le(y))/c
                    t=frac+(station-frac)*.418
                    p.co=w.point(y,t,1 if p.co.z>w.height(y) else -1)
                ob.data.update()
            d.RIG[root]['travel']=self.stroke
            parent=root
            for i,(left,right) in enumerate(((x+.0035,1-.256*rem),(1-.256*rem+.0035,1))):
                key=f'flap_panel_{tag}_{j}_{i}'
                a,b=[w.point(y,left) for y in (u,v)]
                joint(key,a,b-a,rad(6),'flaps','wing',parent=parent,probe=w.point((u+v)/2,right),want=d.DOWN)
                w.solid('Fowler segment',[u,v],left,right,'control','wing',key)
                d.RIG[key]['travel']=(-.118,0,-.026)
                parent=key

def engines(f,tag):
    loc,rev,shell=front(P(30.291+D,2.82*f,3.843),tag,33,.516,.579,.701,.697,1.469,'white',False)
    cowl_marks(loc,rev,.701,tag)
    rev('Tailpipe',[(1.48,.697),(2.263,.692),(3.578,.593),(4.141,.503),(4.154,.479),(3.861,.445),(3.761,.01)],'steel')
    rev('Exhaust core',[(3.779,.352),(4.322,.024)],'ink')
    foil('Rear pylon',[(loc(2.303,-f*1.494,-.308),3.453),(loc(2.281,-f*.43,.02),2.299)],
        (-1,0,0),d.UP,'white','engine',tc=.128)
    d.RIG['fan_cowl_'+tag+str(-f)]['angle']=rad(-f*14)
    if ADV:
        # Aft acoustic sleeve and band joints of the later pods.
        rev('Tailpipe band',[(2.678,.673),(2.711,.674),(2.742,.669)],'trim')
        rev('Tailpipe shroud',[(3.133,.637),(3.345,.623),(3.589,.601)],'white')
    buckets(loc,tag,4.186,.507)

def buckets(loc,tag,x,r):
    for f in (-1,1):
        key='bucket_'+tag+str(f)
        joint(key,loc(x+.851,0,f*.026),(0,1,0),rad(-f*72),'reverse','engine')
        strip('Reverse deflector',[[loc(x+u,(r-h)*sin(t),f*(r-h)*cos(t))
            for wall,g in [(0,1),(.021,-1)] for h in [wall+.132*u] for t in span(-1.489,1.489,36)[::g]]
            for u in span(0,.866,17)],'trim','engine',key,True,True)

def aft(x,y,z):
    return P(x+D,y,z)

def intake():
    P=aft
    # Raised S-duct, with the real rotor represented down in the rear fuselage.
    key='fan_C'
    spin(key,P(37.3,0,4.235),(1,0,0),119,'engine')
    def shape(t,v,r):
        oval=.106*max(0,1-t*2)**2 if SHORT else 0
        return P(30.09+5.685*t,(r+oval)*sin(v),6.478-2.244*(3*t*t-2*t**3)+(r-oval)*cos(v))
    def point(t,v):return shape(t,v,.65)
    strip('Intake duct',[[point(t,a) for a in span(0,tau,61)[:-1]] for t in span(0,1,69)],'trim','engine',None,True)
    strip('Duct lip',[[shape(x/5.685,v,r) for v in span(0,tau,81)[:-1]]
         for x,r in [(.265,.648),(.07,.65),(.009,.678),(0,.704),(.028,.744),(.21,.758)]],'steel','engine',None,True)
    d.revolve('Fan backing',P(37.31,0,4.234),[(0,.02),(.025,.471),(.134,.451)],'ink','engine')
    d.revolve('Spinner',P(37.018,0,4.234),[(0,.006),(.127,.126),(.221,.126)],'trim','engine',key)
    for i in range(33):
        strip('Buried compressor blade',[[P(37.188+.056*cos(a),r*cos(t),4.234+r*sin(t))
            for a in span(0,tau,12)[:-1] for t in [i*tau/33+.089*sin(a)+r*.326]]
            for r in span(.116,.463,8)],'graphite','engine',key,True,True)
    d.revolve('Exhaust lip',P(40.309,0,4.227),[(0,.697),(.254,.633),(.287,.569),(.077,.536),(.017,.011)],'steel','engine')
    buckets(lambda x,y,z:P(x,y,4.227+z),'C',40.622,.611)
    def duct(s,r,z,h,t):
        a=.106*max(0,1-(s-30.09)/2.84)**2 if SHORT else 0
        return P(s,(r+a)*sin(t),z+(h-a)*cos(t))
    strip('Duct fairing',[[duct(s,r,z,h,t) for t in span(0,tau,72)[:-1]]
        for s,r,z,h in c.sampled([(30.284,.758,6.478,.758),(31.351,.791,6.467,.817),
        (32.783,.873,6.226,1.058),(34.613,1.015,5.932,1.409),(36.94,.836,5.443,1.921),
        (38.842,.469,5.151,1.255),(39.77,.242,4.64,.538)],.107)],'white','engine',None,True)
    foil('Intake foot',[(P(30.751,0,5.014),5.761),(P(30.273,0,5.963),5.736)],
        (-1,0,0),(0,1,0),'white','vstab',tc=.119)

def empennage():
    P=aft
    fin=d.Surface(lambda z:34.751+D+1.323*(z-6.071),lambda z:41.219+D+.839*(z-6.071),
        lambda z:0,lambda z:.102,d.UP,(0,1,0))
    fin.solid('Swept fin',span(5.114,10.16,22),0,.641,'navy','vstab',nf=21)
    fin.solid('Rudder foot',[5.114,6.242],.642,1,'white','vstab')
    fin.solid('Tail cap',[9.404,10.16],.642,1,'navy','vstab')
    for i,(u,v) in enumerate(((6.413,7.525),(7.585,9.296))):
        fin.hinged('rudder'+str(i),u,v,.688,rad(25),'rudder','vstab','control',(0,1,0))
    d.revolve('Tailplane spindle fairing',P(40.111,0,9.862),[(0,.047),(1.111,.386),(2.412,.498),
        (4.529,.326),(6.569,.025)],'white','vstab')
    for f,tag in air.SIDES:
        rod('Trim spindle',P(42,f*.113,9.806),P(42,f*.781,9.806),.113,'steel','vstab')
        h=d.Surface(lambda y:40.589+D+.677*y,lambda y:45.39+D+.189*y,lambda y:9.806+.012*y,
                 lambda y:.102-.0031*y,(0,1,0),d.UP,f)
        key='trim_'+tag
        joint(key,h.point(.644,.387),(0,1,0),rad(4),'trim','hstab')
        h.solid('Horizontal stabilizer '+tag,[.59,5.45],0,.649,'white','hstab',key,nf=21)
        h.hinged('elevator_'+tag,.712,5.394,.687,rad(23),'elevators','hstab','control',d.DOWN,parent=key)
        h.solid('Tip cap',[5.406,5.45],.649,1,'white','hstab',key)

def build():
    with setup(L,HULL,NOSE,MAIN,N,M,5.72,.565,.346,2.023,kit.roof_h,False):
        barrel=Barrel()
        fairing([(u+S,r,z,h) for u,r,z,h in [(16.049,1.41,2.369,.152),(18.79,1.882,2.401,.953),(21.126,2.214,2.357,1.202),
             (24.73,2.283,2.347,1.207),(25.501,1.716,2.433,.381),(25.574,1.07,2.41,.152)]])
        air.rolling_gear('nose',0,kit)
        stairs(STAIR,13,edging=True)
        strip('Well divider',[[P(s,0,z) for z in (1.153,2.891)] for s in MAIN[:2]],'white','gear')
        for f,tag in air.SIDES:
            # D6-58324 §2.7, nominal door centre lines and clear sizes.
            # The short body has a mid-cabin galley and a ventral aft
            # entrance. Only the long passenger body has aft side doors.
            a=5.03 if f==1 else 13.4 if SHORT else 6.78
            width,height=(.86,1.83) if f>0 else (.84,1.65)
            doors=[('entry',a-width/2,a+width/2,2.789,2.789+height)]
            if not (FREIGHT or SHORT):doors.append(('aft',29.22,29.98,2.923,4.443))
            if LOAD and f>0:
                doors.append(('cargo_main',8.97,12.37,2.793,4.973))
                if not FREIGHT:loading_bay(8.97,12.37,2.783)
                load_floor(5.67 if FREIGHT else 8.82,27.9 if FREIGHT else 12.48,2.783,K=='b721qc',FREIGHT)
            if f<0:
                if SHORT:
                    doors+=[('cargo_fwd',10.46,11.68,1.452,2.342),('cargo_aft',23.62,24.84,1.61,2.50)]
                else:
                    doors+=[('cargo_fwd',10.995,12.365,1.452,2.522),('cargo_aft',26.515,27.885,1.48,2.6)]
            pressure(f,tag,40.49+D,doors,[(*NOSE,3.158),(*MAIN[:2],0,kit.roof_h),STAIR],-52,loading_door,barrel)
            cockpit(f,-.397)
            paint(K,doors,f,tag,3.895,31.36+D)
            if not FREIGHT:
                if LOAD and f>0:
                    row(5.871,8.598,6,3.895,f)
                    hatch_ports(8.97,12.37,3.895,6)
                    row(12.681,15.736,7,3.895,f)
                elif SHORT and f<0:
                    row(5.77,12.486,14,3.895,f)
                    row(14.218,15.736,4,3.895,f)
                else:
                    row(a+.921,18.736+S,(26 if f>0 else 22)-(6 if SHORT else 0),3.895,f)
                row(19.319+S,20.983+S,4,3.895,f)
                row(21.502+S,24.227 if SHORT else 28.696,12 if SHORT else 15,3.895,f)
                for x in (19.319+S,20.983+S):surround(x,3.255,.255,.97,f)
            air.rolling_gear(tag,f,kit)
            air.bay(f,tag,kit)
            # The offset link swings the exposed lip inwards before the
            # inner leaf clears the keel. Chamfer the underside, retain
            # the 2 mm reveal at the inner skin.
            root=kit.partition[0]
            for ob in d.RIG['main_door_inner_'+tag]['object'].children:
                if ob.type!='MESH':continue
                for vertex in ob.data.vertices:
                    if abs(vertex.co.y-f*root)<1e-4 and vertex.co.z<kit.underside(root):
                        vertex.co.y+=f*.026
                ob.data.update()
            hinge_offset('nose_door_fwd_'+tag,-.123)
            hinge_offset('nose_door_leg_'+tag,-.064)
            for ob in d.OBJECTS:
                if ob.name.startswith('Wheel bay shoulder return') and ob.data.vertices[0].co.y*f>0:
                    for v in ob.data.vertices:v.co.y+=f*.212
            air.wing(f,tag,Wing())
            engines(f,tag)
        intake()
        empennage()
        detailing(kit,True)
        anchors=dict(windshield=P(2.175,1.083,4.121),cockpit=P(3.335,1.365,3.881),
            fuselage=P(8.963,1.866,3.342),wing=P(24.288+S,9.772,3.266),gear=P(M,2.86,.565),
            wingtip=P(29.68+S,16.273,3.481),engine=aft(30.83,2.82,4.382),
            hstab=aft(44.938,4.319,9.83),vstab=aft(40.188,0,8.512))
    save(K,'Boeing 727-'+TYPES[K],anchors,3,6.435,.565,revision=3,
         extra=dict(DECK,stairs=('機尾登機梯','Ventral airstair','後部エアステア'),slats=('克魯格襟翼與縫翼','Krueger flaps and slats','クルーガーとスラット')))
if __name__=='__main__':build()
