"""Mielec An-28. Stations in metres aft from the nose, +Y port. See README."""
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

QA=Path(__file__).resolve().parents[1]/'models_src/qa317/cash'
L,B,H=13.10,22.06,4.90
X,Y,Z=[Vector(v) for v in [(1,0,0),(0,1,0),(0,0,1)]]
def P(s,y,z):return Vector((L/2-s,y,z))
def init(stage):
    d.ROOT=QA if stage else QA.parents[2]
    (d.ROOT/'models/blender').mkdir(exist_ok=True,parents=True)
    configure()
    c.SCALE=12/L
    d.X=lambda s:L/2-s
    for k,col in dict(ivory=(.864,.842,.816),azure=(.021,.177,.53),gold=(.97,.557,.024),rubber=(.095,.113,.132),lacquer=(.542,.009,.021),oxide=(.422,.014,.012),
            dural=(.46,.487,.524),lower=(.534,.558,.594),seal=(.055,.045,.051),jade=(.014,.168,.159),
            marine=(.054,.151,.194),bench=(.09,.142,.247),metal=(.215,.266,.289),prop=(.026,.043,.078),
            ambertip=(.982,.581,.087),exhaust=(.19,.136,.109),bronze=(.452,.366,.204)).items():
        d.M[k]=c.material(k,col,.53 if k in ('dural','lower','metal') else .125)
# Rear portal from frames 21 to 27, actual opening rather than skinned-on doors.
A,RISE=7.81,.982
RUN=math.sqrt(2.4**2-RISE**2)
END=A+RUN
def keel(s):return .922+(s-A)*RISE/RUN
def half(s):return .7-(s-A)*.2/RUN
POD=[(0,.012,1.109,1.096,1.084,0),(.019,.088,1.165,1.093,1.025,0),
    (.093,.203,1.249,1.102,.945,0),(.226,.327,1.345,1.115,.873,.01),
    (.503,.476,1.499,1.149,.811,.049),(.807,.618,1.657,1.204,.757,.138),
    (1.133,.736,1.806,1.315,.713,.219),(1.303,.793,1.931,1.401,.697,.262),
    (1.851,.937,2.474,1.678,.661,.366),(2.106,.981,2.626,1.715,.649,.401),
    (2.567,1.011,2.754,1.768,.649,.429),(3.154,1.024,2.825,1.785,.653,.507),
    (4.551,1.029,2.912,1.792,.677,.614),(6.276,1.029,2.973,1.826,.727,.708),
    (7.209,1.012,2.997,1.858,.786,.75),(A,.986,3.013,1.899,keel(A),.748),
    (8.372,.925,3.029,1.988,keel(8.372),.69),(9.02,.826,3.049,2.159,keel(9.02),.639),
    (END,.676,3.071,2.477,keel(END),.541),(10.47,.56,3.085,2.598,2.115,.412),
    (11.166,.377,3.102,2.765,2.427,.225),(11.638,.265,3.109,2.852,2.611,.108),
    (12.131,.158,3.089,2.933,2.77,.019),(12.426,.106,3.06,2.961,2.857,.0),
    (12.577,.027,3.024,2.98,2.939,.0)]
from functools import lru_cache
@lru_cache(None)
def section(s):
    w,t,h,b,f=c.profile(POD,s)
    return w,t,h,keel(s) if A<=s<=END else b,f
def signpow(a,n):return math.copysign(abs(a)**n,a)
def radius(s):return .967-.279*clamp((s-1.51)/1.085)+.31*clamp((s-7.2)/3.39)
def skin(j,s,a,dz=0):
    w,t,h,b,f=section(s)
    a=rad(a)
    p=radius(s)
    if a>=0:r,z=w*signpow(cos(a),p),h+(t-h)*signpow(sin(a),p)
    else:r,z=f+(w-f)*signpow(cos(a),p),h+(h-b)*signpow(sin(a),p)
    return P(s,j*(r+dz*cos(a)),z+dz*sin(a))
def level(s,z):
    w,t,h,b,f=section(s)
    return math.degrees(math.asin(signpow(max(-1,min(1,(z-h)/((t-h) if z>=h else (h-b)))),1/radius(s))))
def surface():
    stations=sorted(set(sum((span(a[0],b[0],max(3,int(24*(b[0]-a[0])))) for a,b in zip(POD,POD[1:])),[])))
    def stops(s):
        w,t,h,b,f=section(s)
        r=clamp((s-.28)/1.77)
        v=clamp((s-7.441)/4.27)
        z=1.201+.228*r+.022*s+.942*v**1.37
        thickness=.117*(1-.91*v**2)*(.072+.928*r)
        hood=mix(42,49,clamp((s-.5)/.772))
        return [-90,level(s,z-thickness),level(s,z),level(s,z+thickness),hood,90]
    for j,tag in SIDES:
        for a,b,names in [(0,.276,['ivory']),(.276,1.304,['ivory','gold','azure','ivory','graphite']),
             (1.304,11.656,['ivory','gold','azure','ivory','ivory']),(11.656,12.577,['ivory'])]:
            xs=[a]+[s for s in stations if a<s<b]+[b]
            for i,col in enumerate(names):
                rows=[]
                for s in xs:
                    bot,top=stops(s)[i:i+2] if len(names)>1 else (-90,90)
                    rows.append([skin(j,s,q) for q in span(bot,top,78 if len(names)==1 else [35,6,6,31,21][i])])
                strip('Pod skin',rows,col,'fuselage')
        for a,b in [(0,A),(A,END),(END,12.577)]:
            xs=[a]+[s for s in stations if a<s<b]+[b]
            strip('Lower longeron',[[P(s,j*y,section(s)[3]) for y in (half(s) if a==A else 0,section(s)[4])] for s in xs],
                'ivory','fuselage')
    for s in [0,12.577]:
        strip('End cap',[[skin(j,s,a) for a in span(-90,90,32)] for j in (1,-1)],'ivory','fuselage')
    windows()

WINDOWS=(3.057,3.961,4.879,5.753,6.721)
def windows():
    for j,tag in SIDES:
        def glass(s,a,dz):return skin(j,s,a,dz)
        windshield=[(1.281,87.5),(1.396,46),(1.922,48),(1.846,87.75)]
        pane('Front light',glass,windshield,'windshield',radius=.064,off=.018)
        pane('Inner windshield',lambda s,a,h:skin(j,s,a,-h),windshield,'cockpit',radius=.087,off=.028)
        q,p=skin(j,1.214,49,.026),skin(j,1.435,58,.035)
        pin('Wiper arm',q,p,.012,'graphite',part='windshield')
        rail('Blade',[skin(j,s,58,.036) for s in span(1.366,1.703,14)],.009,'seal','windshield')
        side=[(1.431,42),(1.62,22.6),(1.833,9.3),(2.456,5.433),(2.501,14.102),
              (2.466,32.863),(2.314,41.379),(1.957,44.033)]
        pane('Quarter light',glass,side,'windshield',radius=.287,off=.017)
        pane('Storm light',glass,[(1.632,31),(1.781,22.1),(1.946,21),(1.864,32)],
             'windshield',color='graphite',radius=.42,off=.031)
        rail('Windscreen frame',[skin(j,1.31+.122*cos(rad(a)),a,.006) for a in span(45,90,24)],.006,'lower')
        for s in WINDOWS+(7.589,):
            w,h,z=(.246,.213,1.878+.025*s) if s<7 else (.105,.09,2.054)
            pane('Cabin light',glass,[(x,level(x,u)) for x,u in [(s-w,z-h),(s+w,z-h),(s+w,z+h),(s-w,z+h)]],
                 'fuselage',radius=.29,off=.008)
        s=WINDOWS[-1]
        z=1.986
        def roundcorner(t):
            return s+.352*signpow(cos(t),.404),z+.496*signpow(sin(t),.404)
        for i,col in [(0,'azure'),(.023,'ivory')]:
            def ring(t):
                x,u=roundcorner(t)
                return [skin(j,s+(x-s)*r,level(s+(x-s)*r,z+(u-z)*r),.006) for r in (1-i,.978-i)]
            strip('Emergency exit piping',[ring(t) for t in span(0,tau,82)],col,'fuselage')
        pin('Egress handle',skin(j,s,-3,.016),skin(j,s,-8,.018),.01,'lacquer',part='fuselage')
        from build_an124 import stencil
        def lettering(legend,mid,w,z,h,col):
            def place(u,v):
                s=mid+j*(u-.5)*w
                return skin(j,s,level(s,z+h*v+(.021*(s-mid))),.0087)
            stencil(legend,place,col)
        lettering('UR-28768',8.523,1.403,2.337,.221,'graphite')
        lettering('ANTONOV 28',2.16,.682,1.224,.094,'azure')
        for s in (.422,1.161):
            probe=skin(j,s,-6,.007)
            pin('Pitot stem',probe,probe+j*.122*Y+X*.053,.012,'lower',part='fuselage')
            pin('Pitot probe',probe+j*.122*Y+X*.053,probe+j*.122*Y+X*.236,.009,'steel',part='fuselage')
        probe=skin(j,.894,74)
        pin('Sensor',probe,probe+.124*Z+.049*X,.009,'steel',part='windshield')
    for s,z,h in [(2.747,2.752,.428),(3.662,2.832,.359),(6.542,2.972,.341)]:
        pin('Whip',P(s,0,z),P(s+.061,0,z+h),.012,'ivory',part='fuselage')
        oval('Antenna boot',P(s,0,z+.019),(.111,.057,.047),'metal','fuselage')

def hatch():
    part='fuselage'
    u=(P(END,0,keel(END))-P(A,0,keel(A))).normalized()
    n=u.cross(Y)
    def q(t,y,h):return P(A,0,keel(A))+u*t+Y*y+n*h
    for j,tag in SIDES:
        k='entry_'+tag
        p=q(0,.7*j,.027)
        a=(q(2.4,.5*j,.027)-p).normalized()
        # Positive: port leaf, then stair. Negative: release the stair from
        # the sill and retain it against the inside face in the display.
        motion=([(-1,1),(-.832,1),(-.056,0),(0,0),(.52,1),(1,1)] if j==1
                else [(-1,1),(-.268,0),(0,0),(1,0)])
        joint(k,p,a,rad(-j*97),'cargo_aft',part,motion=motion)
        def point(t,f,h):return q(t,mix(-.127+j*.005,(.692-t/12)*j,f),h-.031*sin(f*pi)*min(1,t*5,(2.4-t)*5))
        def panel(name,lo,hi,y0,y1,z0,z1,col):
            def section_at(t):
                return [point(t,y,h) for h,sign in [(z1,1),(z0,-1)]
                         for y in span(y0,y1,19)[::sign]]
            strip(name,[section_at(t) for t in span(lo,hi,19)],col,part,k,True,True)
        panel('Entry shell',.008,2.392,0,1,-.014,0,'ivory')
        panel('Entry lining',.017,2.381,.009,.983,-.024,-.014,'control')
        panel('Entry rail',.018,2.378,.016,.039,-.036,-.023,'metal')
        for t in (.052,.41,.82,1.19,1.59,2.024,2.349):
            panel('Entry bead',t-.012,t+.012,.01,.977,-.038,-.02,'dural')
        for t in [.237,1.974]:
            r=p+a*t
            boss('Pivot pin',r,a,.014,.129,'steel',k,'fuselage')
            pin('Fixed leaf',r-n*.035+Y*.027*j,r,.016,'steel',part=part)
            pin('Swing leaf',point(t+.045,.905,-.009),r+a*.039,.013,'dural',k,part)
        if j==1:
            h=point(.633,.192,.023)
            boss('Latch',h,n,.034,.053,'metal',k,part)
            pin('Handle',h+.029*n,h+.16*u+.029*n,.013,'lacquer',k,part)
            joint('release',p,a,rad(-97),'cargo_aft',part,motion=[(-1,1),(-.832,1),(-.056,0),(0,0),(1,0)])
            mount=q(.07,.249,-.174)
            boss('Stair axle',mount,Y,.016,.504,'metal','release',part)
            joint('stairs',mount,Y,rad(-76),'cargo_aft',part,'release',
                  motion=[(-1,0),(0,0),(.491,0),(1,1)])
            for f in (-1,1):
                x=mount+Y*f*.231
                pad('Stair stringer',x+u*.627,u,Y,n,.626,.016,.035,'metal',part,'stairs')
                for i in range(5):
                    boss('Tread bolt',x+u*(.194+i*.251),Y,.016,.049,'steel','stairs',part)
            # Top surface becomes level as the stair reaches its passenger stop.
            m=Matrix.Rotation(rad(76),3,Y)@X
            h=Matrix.Rotation(rad(76),3,Y)@Z
            for i in range(5):
                loc=mount+u*(.194+i*.251)
                pad('Tread',loc,m,Y,h,.077,.226,.012,'dural',part,'stairs')
                for f in [-1,0,1]:
                    pad('Tread grip',loc+m*.044*f+h*.013,m,Y,h,.009,.209,.003,'graphite',part,'stairs')
        rail('Doorpost',[q(t,j*(.729-t/12),-.024) for t in (0,2.4)],.024,'metal')
    for t,w in ((-.021,.722),(2.427,.532)):
        pin('Door sill',q(t,-w,-.016),q(t,w,-.016),.018,'steel',part='fuselage')
    for y in (.011,.474):
        pin('Hinge socket',q(-.047,y,-.152),q(.049,y,-.174),.016,'metal',part='fuselage')

def chair(p,part):
    pad('Seat cushion',p+Z*.368,X,Y,Z,.202,.183,.062,'bench',part)
    pad('Seat back',p+Z*.722-X*.201,Y,Z-X*.1,X,.181,.342,.046,'bench',part)
    pad('Headrest',p+Z*.992-X*.229,Y,Z,X,.148,.077,.041,'control',part)
    for l in [-1,1]:
        for f in [-1,1]:
            q=p+Y*l*.157+X*f*.159
            pin('Seat legs',q,q+.329*Z,.014,'metal',part=part)
        pin('Armrest stay',p+l*Y*.193-X*.105+Z*.371,p+l*Y*.193-X*.105+Z*.537,
            .012,'steel',part=part)
        pad('Armrest',p+l*Y*.193+Z*.545,X,Y,Z,.162,.018,.02,'metal',part)

def interior():
    def panel(name,s0,s1,w,h,z,col,part='fuselage'):
        pad(name,P((s0+s1)/2,0,z),X,Y,Z,(s1-s0)/2,w,h,col,part)
    panel('Aisle',2.327,A-.064,.834,.041,1.059,'marine')
    panel('Carpet',2.602,A-.083,.277,.008,1.101,'rubber')
    strip('Cockpit deck',[[P(s,sg*w,z) for sg,z in [(-1,1.013),(1,1.013),(1,1.086),(-1,1.086)]]
        for s,w in [(1.042,.328),(1.593,.61),(2.157,.767),(2.381,.814)]],
        'metal','cockpit',None,True,True)
    for j,t in SIDES:
        for lo,hi,col in [(-21,28,'ivory'),(28,90,'control')]:
            strip('Inner liner',[[skin(j,s,a,-.043) for a in span(lo,hi,24)] for s in span(2.55,END,54)],
                col,'fuselage')
        for s in (2.633,3.573,4.432,5.35,6.217,7.227,7.854,8.532,9.241):
            rail('Roof bow',[skin(j,s,a,-.066) for a in span(31,90,34)],.016,'dural')
        pad('Cabin partition',P(2.55,j*.558,1.784),Y,Z,X,.291,.691,.033,'control')
        for s in (2.89,3.757,4.61,5.478,6.354,7.235):
            if j<0 or s<7:chair(P(s,.622*j,1.11),'fuselage')
            if j<0:chair(P(s,-.216,1.11),'fuselage')
        pad('Side lining',P(5.131,j*.89,1.391),X,Z,Y,2.527,.252,.014,'ivory')
        pad('Overhead duct',P(5.156,j*.738,2.431),X,Y,Z,2.543,.081,.057,'control')
        rail('Hoist track',[skin(j,s,73,-.092) for s in span(2.55,9.114,37)],.023,'dural')
        for s in WINDOWS:
            pad('Inner reveal',P(s,j*.93,1.878+.025*s),X,Z,Y,.261,.233,.013,'dural')
            pad('Inner light',P(s,j*.915,1.878+.025*s),X,Z,Y,.234,.201,.009,'marine')
            boss('Reading lamp',P(s,j*.708,2.371),Z,.032,.017,'lamp',part='fuselage')
        chair(P(2.024,.438*j,1.086),'cockpit')
        yoke=P(1.754,j*.389,1.697)
        pin('Control shaft',P(1.48,j*.389,1.627),yoke,.027,'graphite',part='cockpit')
        rail('Control wheel',[yoke+Z*(.103*sin(t))+Y*(.161*cos(t)) for t in span(rad(139),rad(401),25)],
             .016,'graphite','cockpit')
        for l in [-1,1]:
            pin('Wheel spoke',yoke,yoke+Y*l*.132-Z*.054,.012,'graphite',part='cockpit')
    panel('Console',1.258,2.09,.151,.185,1.249,'jade','cockpit')
    for y in (-.098,-.065,.065,.098):
        pin('Throttle',P(1.736,y,1.42),P(1.817,y,1.576),.012,'graphite',part='cockpit')
        boss('Knob',P(1.817,y,1.576),Y,.026,.029,'lacquer',part='cockpit')
    panel('Cockpit brow',1.415,1.59,.541,.028,1.866,'graphite','cockpit')
    panel('Pilot panel',1.472,1.503,.554,.198,1.648,'jade','cockpit')
    for z in [1.556,1.667,1.778]:
        for y in span(-.494,.494,11):
            q=P(1.509,y,z)
            boss('Bezel',q,X,.044,.027,'ink',part='cockpit')
            pin('Gauge needle',q-X*.014,q-X*.014+.032*(Z*cos(y*26)+Y*sin(y*26)),.002,'lamp',part='cockpit')
    panel('Cockpit lintel',2.496,2.598,.367,.083,2.429,'control')

R,NR=.36,.2975
TRACK=1.70
MAIN,NOSE=5.18,.78
def gear():
    for j,t in SIDES:
        p=P(MAIN,j*TRACK,R)
        k='wheel_'+t
        joint(k,p,Y,math.tau*6,'wheels','gear')
        rolling(p,k,sign=j,dimensions=(R,.32))
        foil('Gear stub',[(P(s,j*y,z),ch) for s,y,z,ch in
            [(4.28,.44,.926,1.64),(4.279,.889,.94,1.596),(4.386,1.257,.979,1.234),
             (4.473,1.513,.998,.863),(4.536,1.689,1.01,.64),(4.598,1.716,1.02,.532)]],-X,Z,'ivory','gear',tc=.146)
        oval('Trunnion blister',P(4.773,j*1.525,.914),(.327,.153,.163),'ivory','gear')
        b=p-Y*j*.248
        a=P(4.752,j*1.439,.786)
        pin('Main cylinder',a,a.lerp(b,.463),.072,'metal')
        pin('Sliding piston',a.lerp(b,.45),b,.043,'chrome')
        pin('Axle',b,p-Y*j*.171,.041,'steel')
        boss('Brake plate',b,Y,.117,.033,'metal')
        m=P(5.453,1.456*j,.963)
        pin('Trailing leg',b,m,.046,'dural')
        pin('Brace root',m,P(5.33,j*.938,.929),.039,'steel')
        h=P(4.679,j*1.513,.535)
        pin('Torque link',a*.7+b*.3,h,.018,'steel')
        pin('Lower link',h,b+Z*.029,.017,'metal')
        for y in [a,h]:boss('Outer bolt',y,Y,.029,.154,'steel')
        rail('Brake line',[P(4.713,j*1.407,.944),a-Y*j*.079,h-.034*Y*j,b-.038*j*Y],.007,'graphite','gear')
    p=P(NOSE,0,NR)
    top=P(.501,0,.682)
    k='fork'
    joint(k,top,Z,rad(50),'steer','gear')
    joint('wheel_N',p,Y,math.tau*6,'wheels','gear',parent=k)
    rolling(p,'wheel_N',front=True,sign=1,dimensions=(NR,.185))
    oval('Nose plinth',P(.496,0,.831),(.226,.138,.113),'ivory','gear')
    boss('Steering sleeve',top+Z*.071,Z,.068,.138,'alloy')
    p0=P(.501,0,.472)
    pin('Nose piston',top-Z*.017,p0,.037,'chrome',k)
    boss('Steering collar',p0+Z*.137,Z,.062,.073,'steel',k)
    for l in [-1,1]:
        a=p0+Y*l*.129
        b=p+Y*l*.129
        pin('Fork yoke',p0,a,.026,'metal',k)
        pin('Nose fork',a,b,.023,'alloy',k)
        pin('Fork gusset',a+X*.041,b,.016,'steel',k)
        boss('Stub axle',b,Y,.038,.039,'steel',k)
        h=p0+X*.106+l*.036*Y+.066*Z
        pin('Torque link',p0-.027*X,h,.013,'steel',k)
        pin('Fixed link',h,top-Z*.095,.013,'steel',k)
