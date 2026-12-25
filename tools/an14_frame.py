"""An-14A 'Little Bee'. SI stations aft of nose, port positive.
Photographic references: Antonov 81550, Aviaexport 7-seat diagram, Ulyanovsk rear.
The two hatch leaves occupy an actual cutout in the rising underside of the pod.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from airframe_parts import *
from build_an8 import rail,SIDES,LABELS,ease
from build_an70 import configure
from coaler_gear import rolling
from transport_parts import animate,linear_gear_motion
from regional_gear import mix,clamp
from an2_frame import pad,pin,boss

QA=Path(__file__).resolve().parents[1]/'models_src/qa317/bee'
L,B,H=11.36,21.99,4.632
X,Y,Z=[Vector(v) for v in [(1,0,0),(0,1,0),(0,0,1)]]
def P(s,y,z):return Vector((L/2-s,y,z))
def init(stage):
    d.ROOT=QA if stage else QA.parents[2]
    (d.ROOT/'models/blender').mkdir(exist_ok=True,parents=True)
    configure()
    c.SCALE=12/L
    d.X=lambda s:L/2-s
    for k,col in dict(ivory=(.874,.874,.846),lacquer=(.542,.009,.021),oxide=(.422,.014,.012),
            dural=(.46,.487,.524),lower=(.534,.558,.594),seal=(.055,.045,.051),jade=(.014,.168,.159),
            marine=(.054,.151,.194),bench=(.09,.142,.247),metal=(.215,.266,.289),prop=(.026,.043,.078),
            ambertip=(.982,.581,.087),exhaust=(.19,.136,.109),bronze=(.452,.366,.204)).items():
        d.M[k]=c.material(k,col,.53 if k in ('dural','lower','metal') else .125)
# Each body section has a roof, shoulder, belly and flat keel width.
A,END=5.32,6.92
HALF=.425
def keel(s):return .887+(s-A)*math.sqrt(1.9**2-(END-A)**2)/(END-A)
POD=[(0,.018,1.61,1.595,1.577,.0),(.024,.134,1.693,1.589,1.485,0),
    (.095,.274,1.773,1.577,1.347,.01),(.245,.428,1.881,1.563,1.188,.02),
    (.533,.593,2.024,1.569,1.042,.037),(.884,.719,2.176,1.604,.922,.089),
    (1.315,.798,2.565,1.648,.843,.155),(1.62,.822,2.771,1.683,.817,.237),
    (1.91,.837,2.855,1.704,.8,.314),(2.25,.845,2.883,1.72,.79,.426),
    (2.8,.851,2.928,1.729,.787,.449),(3.72,.851,2.947,1.74,.789,.47),
    (4.82,.846,2.953,1.77,.803,.485),(5.108,.839,2.954,1.82,.837,.488),
    (A,.823,2.959,1.854,keel(A),.485),(5.88,.79,2.975,1.988,keel(5.88),.469),
    (6.62,.701,3.015,2.274,keel(6.62),.456),(END,.636,3.037,2.371,keel(END),.449),
    (7.34,.549,3.071,2.566,2.164,.318),(7.89,.47,3.115,2.709,2.352,.206),
    (8.95,.363,3.182,2.88,2.568,.057),(9.86,.262,3.22,3.017,2.745,.015),
    (10.659,.134,3.197,3.071,2.925,.0),(10.968,.075,3.17,3.101,3.017,0),
    (11.112,.017,3.123,3.102,3.081,0)]
def section(s):
    w,t,h,b,f=c.profile(POD,s)
    if A<=s<=END:b=keel(s)
    return w,t,h,b,f
def signpow(a,n):return math.copysign(abs(a)**n,a)
def skin(j,s,a,dz=0):
    w,t,h,b,f=section(s)
    a=rad(a)
    p=.952-.237*clamp((s-.98)/1.508)+.285*clamp((s-5.1)/3.29)
    if a>=0:r,z=w*signpow(cos(a),p),h+(t-h)*signpow(sin(a),p)
    else:r,z=f+(w-f)*signpow(cos(a),p),h+(h-b)*signpow(sin(a),p)
    return P(s,j*(r+dz*cos(a)),z+dz*sin(a))
def level(s,z,delta=0):
    w,t,h,b,f=section(s)
    p=.952-.237*clamp((s-.98)/1.508)+.285*clamp((s-5.1)/3.29)
    return math.degrees(math.asin(signpow(max(-1,min(1,(z-h)/((t-h) if z>=h else (h-b)))),1/p)))+delta
def surface():
    # Paint divided along the section itself so there is no decal fighting at grazing incidence.
    stations=sorted(set(sum((span(a[0],b[0],max(3,int(31*(b[0]-a[0])))) for a,b in zip(POD,POD[1:])),[])))
    def stops(s):
        w,t,h,b,f=section(s)
        low=mix(1.582,1.396,clamp(s/1.7))
        zlo=mix(1.735,1.805,clamp((s-.05)/1.36))
        zhi=mix(1.879,2.262,clamp(s/1.09))
        v=clamp((s-4.931)/2.642)
        zlo+=.61*v**1.4
        zhi+=.153*v
        # Red upper nose wraps behind the glazing, then tapers to the tail.
        edge=mix(2.193,1.806,clamp((s-.81)/1.313))
        hood=level(s,edge)
        boundary=mix(hood,level(s,max(b+.0006,zhi)),clamp((s-2.122)/.177))
        return [-90,level(s,max(b+.0001,low)),level(s,max(b+.0003,zlo)),
            max(level(s,max(b+.0004,zlo)),boundary),90]
    for j,tag in SIDES:
        for a,b,names in [(0,7.573,['lower','ivory','lacquer','ivory']),(7.573,11.112,['ivory'])]:
            xs=[a]+[s for s in stations if a<s<b]+[b]
            for i,col in enumerate(names):
                rows=[]
                for s in xs:
                    bot,top=stops(s)[i:i+2] if len(names)>1 else (-90,90)
                    rows.append([skin(j,s,q) for q in span(bot,top,64 if len(names)==1 else [25,18,24,42][i])])
                strip('Pod skin' if a==0 else 'Boom',rows,col,'fuselage')
        for a,b in [(0,A),(A,END),(END,11.112)]:
            xs=[a]+[s for s in stations if a<s<b]+[b]
            strip('Lower longeron',[[P(s,j*y,section(s)[3]) for y in (HALF if a==A else 0,section(s)[4])] for s in xs],
                'lower' if b<=END else 'ivory','fuselage')
    for s in [0,11.112]:
        strip('End cap',[[skin(j,s,a) for a in span(-90,90,32)] for j in (1,-1)],
              'lower' if not s else 'ivory','fuselage')
    # The red hood on 81550 starts above a narrow white waist and continues up to the windscreens.
    for j,tag in SIDES:
        def glass(s,a,dz):return skin(j,s,a,dz)
        windshield=[(.881,86.7),(.981,44),(1.493,48),(1.468,87.32)]
        pane('Front light',glass,windshield,'windshield',radius=.087,off=.017)
        pane('Inner windshield',lambda s,a,h:skin(j,s,a,-h),windshield,'cockpit',radius=.087,off=.026)
        q=skin(j,.937,56,.022)
        p=skin(j,1.085,48,.029)
        pin('Wiper arm',q,p,.011,'graphite',part='windshield')
        rail('Blade',[skin(j,s,48,.032) for s in span(1.028,1.327,13)],.009,'seal','windshield')
        pane('Quarter light',glass,[(1.015,41),(1.207,19.1),(1.642,12.1),(1.949,12.6),
                (2.126,22),(2.075,35),(1.76,44.6),(1.516,45.5)],'windshield',radius=.361,off=.021)
        pane('Roof light',glass,[(1.522,84),(1.563,49.9),(1.839,47),(2.024,47.3),
            (1.93,69),(1.785,82)],'windshield',radius=.323,off=.019)
        for i in range(3):
            s=2.948+.855*i
            pane('Cabin light',glass,[(x,level(x,z)) for x,z in [(s-.231,1.822),(s+.231,1.822),
                      (s+.231,2.235),(s-.231,2.235)]],'fuselage',radius=.305,off=.008)
        rail('Frame aft of cockpit',[skin(j,2.132+.196*cos(rad(a)),a,.002) for a in span(-22,90,25)],.005,'dural')
        for a in (.77,1.483):
            q=skin(j,a,-6,.002)
            pin('Static port',q,q+j*.008*Y,.022,'steel',part='fuselage')
        probe=skin(j,.327,-6,.002)
        pin('Pitot stem',probe,probe+j*.109*Y+X*.077,.017,'lower',part='fuselage')
        pin('Pitot probe',probe+j*.109*Y+X*.073,probe+j*.109*Y+X*.29,.008,'steel',part='fuselage')
    pin('Top aerial',P(4.53,0,2.889),P(4.821,0,3.718),.014,'alloy',part='fuselage')
    oval('Antenna boot',P(4.548,0,2.955),(.12,.073,.055),'ivory','fuselage')

def hatch():
    origin=P(A,0,keel(A))
    v=(P(END,0,keel(END))-origin).normalized()
    n=v.cross(Y)
    for j,tag in SIDES:
        k='entry_'+tag
        def q(x,y,z):return origin+x*v+Y*(j*y)+n*z
        def panel(name,lo,hi,y0,y1,z0,z1,col):
            strip(name,[[q(x,y,z) for y,z in [(y0,z0),(y1,z0),(y1,z1),(y0,z1)]] for x in (lo,hi)],
                  col,'fuselage',k,True,True)
        p=q(0,.425,.024)
        joint(k,p,v,rad(-j*102),'cargo_aft','fuselage')
        panel('Entry shell',.009,1.891,.004,.418,-.026,0,'lower')
        panel('Entry lining',.02,1.88,.019,.408,-.033,-.026,'jade')
        panel('Entry rail',.015,1.885,.009,.023,-.044,-.028,'metal')
        for x in [.041,.51,1,1.47,1.862]:
            panel('Entry bead',x-.011,x+.011,.018,.398,-.041,-.031,'metal')
        for x in [.191,.94,1.709]:
            boss('Pivot pin',p+v*x,v,.009,.128,'steel',k,'fuselage')
            pin('Fixed leaf',q(x,.446,-.004),q(x,.425,.024),.013,'steel',part='fuselage')
            pin('Swing leaf',q(x+.038,.398,-.012),q(x+.038,.425,.024),.013,'dural',k,'fuselage')
        if j==1:
            boss('Latch',q(.498,.092,.012),n,.027,.027,'metal',k,'fuselage')
            pin('Handle',q(.498,.092,.029),q(.67,.092,.029),.009,'steel',k,'fuselage')
        rail('Doorpost',[q(t,.446,-.021) for t in (0,1.9)],.021,'jade')
    for t in [0,1.9]:
        s=t+(.017 if t else -.017)
        pin('Door sill',origin+v*s-.478*Y-.011*n,origin+v*s+.478*Y-.011*n,.016,'metal',part='fuselage')

def interior():
    def panel(name,s0,s1,w,h,z,col,part='fuselage'):
        pad(name,P((s0+s1)/2,0,z),X,Y,Z,(s1-s0)/2,w,h,col,part)
    panel('Aisle',1.693,5.305,.605,.031,.957,'metal')
    # Follow the round chin rather than extending a rectangular floor through it.
    strip('Cockpit deck',[[P(s,sg*w,z) for sg,z in [(-1,.956),(1,.956),(1,1.002),(-1,1.002)]]
        for s,w in [(1.08,.207),(1.37,.36),(1.714,.535),(2.026,.593),(2.391,.599)]],
        'metal','cockpit',None,True,True)
    for j in (-1,1):
        pad('Pedestal foot',P(1.386,.093*j,1.098),X,Y,Z,.254,.017,.121,'metal','cockpit')
    for j,t in SIDES:
        for s0,s1 in ((2.39,5.23),(5.23,7.168)):
            for lo,hi,col in [(-39,32,'jade'),(32,90,'control')]:
                strip('Inner liner',[[skin(j,s,a,-.033) for a in span(lo,hi,24)] for s in span(s0,s1,39)],
                    col,'fuselage')
        for st in (2.593,3.387,4.227,5.063,5.71):
            rail('Roof bow',[skin(j,st,a,-.041) for a in span(35,89.997,23)],.014,'lower')
        # Front bulkhead with an arched walk-through and unblocked centre aisle.
        pad('Cabin partition',P(2.391,j*.473,1.782),Y,Z,X,.255,.78,.021,'jade')
        for y in [.231,.554]:
            pin('Seat rails',P(2.45,j*y,.991),P(5.222,j*y,.991),.012,'alloy',part='fuselage')
        for i,s in enumerate([1.89,2.979,3.829,4.679]):
            part='fuselage' if i else 'cockpit'
            foot=P(s,.411*j,.987)
            pad('Seat cushion',foot+Z*.362,X,Y,Z,.218,.182,.055,'bench',part)
            pad('Seat back',foot+Z*.685-X*.198,Y,Z+X*-.126,X,.18,.319,.045,'bench',part)
            pad('Headrest',foot+Z*.973-X*.234,Y,Z,X,.152,.081,.036,'control',part)
            for l in [-1,1]:
                for f in [-1,1]:
                    p=foot+Y*l*.14+X*f*.139
                    pin('Seat legs',p,p+.329*Z,.011,'steel',part=part)
                pin('Armrest stay',foot+l*Y*.194-X*.104+Z*.361,foot+l*Y*.194-X*.104+Z*.523,
                    .012,'steel',part=part)
                pad('Armrest',foot+l*Y*.194+Z*.53,X,Y,Z,.161,.022,.018,'metal',part)
        pad('Side lining',P(3.832,j*.769,1.525),X,Z,Y,1.39,.284,.014,'jade')
        pad('Luggage rail',P(3.93,j*.696,2.382),X,Y,Z,1.373,.06,.041,'control')
        for s in (2.947,3.802,4.657):
            pad('Inner reveal',P(s,j*.764,2.03),X,Z,Y,.248,.224,.013,'ivory')
            pad('Inner light',P(s,j*.745,2.03),X,Z,Y,.214,.19,.007,'marine')
            boss('Reading lamp',P(s,j*.673,2.346),Z,.034,.017,'lamp',part='fuselage')
        yoke=P(1.57,j*.369,1.732)
        pin('Control shaft',P(1.285,j*.369,1.644),yoke,.026,'metal',part='cockpit')
        rail('Control wheel',[yoke+Z*(.117*sin(t))+Y*(.139*cos(t)) for t in span(rad(145),rad(395),23)],
             .015,'graphite','cockpit')
        for l in [-1,1]:
            pin('Wheel spoke',yoke,yoke+Y*l*.125-Z*.047,.012,'graphite',part='cockpit')
    panel('Console',.973,1.835,.144,.211,1.227,'marine','cockpit')
    for j in (-1,1):
        pin('Throttle',P(1.458,j*.057,1.42),P(1.491,j*.057,1.565),.012,'graphite',part='cockpit')
        boss('Knob',P(1.491,j*.057,1.566),Y,.025,.069,'lacquer',part='cockpit')
    panel('Cockpit brow',1.111,1.408,.639,.031,1.942,'graphite','cockpit')
    panel('Pilot panel',1.24,1.323,.602,.208,1.736,'marine','cockpit')
    for z in [1.656,1.767,1.878]:
        for y in span(-.481,.481,9):
            q=P(1.327,y,z)
            boss('Bezel',q,X,.046,.022,'ink',part='cockpit')
            pin('Gauge needle',q-X*.012,q-X*.012+.032*(Z*cos(y*26)+Y*sin(y*26)),.002,'lamp',part='cockpit')
    panel('Cockpit lintel',2.346,2.445,.362,.071,2.534,'jade')

R=.315
TRACK=1.793
MAIN=4.129
NOSE=.603
def gear():
    for j,t in SIDES:
        p=P(MAIN,j*TRACK,R)
        k='wheel_'+t
        joint(k,p,Y,math.tau*6,'wheels','gear')
        rolling(p,k,sign=j,dimensions=(R,.184))
        # Airfoil-shaped carry-through for the wide track fixed gear.
        foil('Gear stub',[(P(3.668,j*y,z),ch) for y,z,ch in
             [(.37,.917,1.619),(.79,.914,1.506),(1.422,.913,1.082),(1.732,.922,.963),
              (1.882,.926,.815),(1.917,.927,.664),(1.929,.928,.391)]],-X,Z,'lower','gear',tc=.158)
        oval('Trunnion blister',P(3.933,j*TRACK,.88),(.434,.127,.112),'lower','gear')
        q=p+j*Y*.142
        u=P(3.775,j*TRACK,.755)
        pin('Outer axle',q+Y*j*.019,p+Y*j*.114,.035)
        pin('Main leg',u,P(3.78,j*TRACK,.899),.056,'steel')
        for l in [-1,1]:
            a=u+l*Y*.137
            b=p+l*Y*.137
            pin('Clevis',u,a,.027,'alloy')
            pin('Drag link',a,b,.022,'steel')
            pin('Link face',a,b+X*.027,.012,'chrome')
            boss('Bolt',b,Y,.038,.029,'steel')
        m=q+Z*.162+X*.137
        w=P(4.176,j*(TRACK+.076),.826)
        pin('Piston',m,m.lerp(w,.443),.021,'chrome')
        pin('Damper',m.lerp(w,.44),w,.036,'steel')
    p=P(NOSE,0,R)
    top=P(.384,0,1.049)
    k='fork'
    joint(k,top,Z,rad(30),'steer','gear')
    joint('wheel_N',p,Y,math.tau*6,'wheels','gear',parent=k)
    rolling(p,'wheel_N',front=True,sign=1,dimensions=(R,.184))
    oval('Nose plinth',P(.42,0,1.09),(.219,.139,.081),'lower','gear')
    boss('Steering sleeve',top,Z,.071,.147,'alloy')
    p0=P(.384,0,.699)
    pin('Nose piston',top-Z*.076,p0,.039,'chrome',k)
    boss('Steering collar',p0+Z*.056,Z,.064,.084,'steel',k)
    for l in [-1,1]:
        a=p0+Y*l*.14
        b=p+Y*l*.14
        pin('Fork yoke',p0,a,.026,'metal',k)
        pin('Nose fork',a,b,.023,'alloy',k)
        pin('Fork gusset',a+X*.041,b,.015,'steel',k)
        boss('Stub axle',b,Y,.038,.039,'steel',k)
        pin('Torque link',p0+Z*.057,p0+X*.056+l*.034*Y+Z*.139,.012,'steel',k)
        pin('Fixed link',p0+X*.056+l*.034*Y+Z*.139,top-Z*.113,.012,'steel',k)
