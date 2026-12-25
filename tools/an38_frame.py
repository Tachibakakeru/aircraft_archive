"""An-38-100, first flying example 3810001. Stations in metres aft from the nose, +Y port. See README."""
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

QA=Path(__file__).resolve().parents[1]/'models_src/qa317/vostok'
L,B,H=15.67,22.07,5.05
X,Y,Z=[Vector(v) for v in [(1,0,0),(0,1,0),(0,0,1)]]
def P(s,y,z):return Vector((L/2-s,y,z))
def init(stage):
    d.ROOT=QA if stage else QA.parents[2]
    (d.ROOT/'models/blender').mkdir(exist_ok=True,parents=True)
    configure()
    c.SCALE=12/L
    d.X=lambda s:L/2-s
    for k,col in dict(ivory=(.891,.89,.877),azure=(.021,.177,.53),gold=(.97,.557,.024),rubber=(.095,.113,.132),lacquer=(.632,.019,.028),oxide=(.422,.014,.012),
            dural=(.46,.487,.524),lower=(.534,.558,.594),seal=(.055,.045,.051),jade=(.014,.168,.159),
            marine=(.054,.151,.194),bench=(.09,.142,.247),metal=(.215,.266,.289),prop=(.026,.043,.078),
            ambertip=(.982,.581,.087),exhaust=(.19,.136,.109),bronze=(.452,.366,.204)).items():
        d.M[k]=c.material(k,col,.53 if k in ('dural','lower','metal') else .125)

# AMM 006: 1.90 x 2.138 m barrel, threshold 1.123 m. Stations from the
# elevation of 3810001, with the tapered cargo opening between 21 and 27.
A,RISE,RUN=10.03,.989,2.238
END=A+RUN
def keel(s):return .802+(s-A)*RISE/RUN
def half(s):return .7-(s-A)*.2/RUN
POD=[(0,.014,1.194,1.179,1.164,0),(.026,.1,1.244,1.176,1.109,0),
    (.091,.189,1.341,1.178,1.056,0),(.23,.304,1.445,1.192,.986,.023),
    (.435,.437,1.554,1.205,.881,.047),(.83,.614,1.744,1.255,.811,.089),
    (1.09,.703,1.851,1.326,.754,.168),(1.313,.77,2.068,1.466,.734,.216),
    (1.787,.882,2.492,1.675,.699,.337),(2.057,.92,2.625,1.734,.686,.421),
    (2.61,.947,2.773,1.774,.673,.512),(3.198,.95,2.823,1.764,.685,.559),
    (5.21,.95,2.877,1.816,.739,.589),(7.248,.95,2.925,1.83,.787,.641),
    (8.89,.95,2.955,1.859,.817,.693),(9.887,.95,2.963,1.873,.825,.722),
    (A,.942,2.967,1.893,keel(A),.722),
    (10.753,.863,2.97,2.042,keel(10.753),.665),(11.51,.76,2.983,2.172,keel(11.51),.604),
    (END,.644,2.998,2.403,keel(END),.531),(12.866,.531,3.021,2.572,2.043,.394),
    (13.445,.384,3.053,2.705,2.313,.237),(14.151,.24,3.063,2.836,2.588,.092),
    (14.784,.146,3.048,2.933,2.807,.024),(15.081,.082,3.019,2.945,2.883,.0),
    (15.21,.019,2.993,2.967,2.941,.0)]
from functools import lru_cache
@lru_cache(None)
def section(s):
    w,t,h,b,f=c.profile(POD,s)
    return w,t,h,keel(s) if A<=s<=END else b,f
def signpow(a,n):return math.copysign(abs(a)**n,a)
def radius(s):return .967-.361*clamp((s-1.51)/1.085)+.31*clamp((s-9.88)/3.39)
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

F='fuselage'
WIN=(3.372,4.851,5.755,6.538,7.343,8.154,9.405)
def wall(j,s,z,h=0):
    return skin(j,s,level(s,z))+Y*j*h
def ring(s,z,w,h,r,n=8):
    # Four runs around the rounded opening, including the straight jambs.
    out=[]
    for i,(u,v) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        a=i*pi/2
        x,y=s+u*(w-r),z+v*(h-r)
        out.extend((x+r*cos(t),y+r*sin(t)) for t in span(a,a+pi/2,n)[:-1])
        end=(x+r*cos(a+pi/2),y+r*sin(a+pi/2))
        dest=(s-u*(w-r),z+v*h) if i%2==0 else (s+u*w,z-v*(h-r))
        out.extend((mix(end[0],dest[0],t),mix(end[1],dest[1],t)) for t in span(0,1,21)[:-1])
    return out
def foil_line(j,s,z,w,h,r,col,key=None,offset=.006,stroke=.018):
    strip('Piping',[[wall(j,x,u,offset) for x,u in ring(s,z,w+k,h+k,r+k)]
         for k in [0,stroke]],col,F,key,True)
def access(j):
    # Port rear door hinged at its front jamb. Starboard front door at aft jamb.
    s,w,h,z,k,ch=((WIN[-1],.35,.775,1.123+.775,'pax','cabin_doors') if j>0 else
        (WIN[0],.325,.7,1.123+.7,'crew','service_door'))
    a,b=s-.48,s+.48
    axis=P(s-j*(w+.011),j*.996,z)
    joint(k,axis,Z,rad(-106),ch,F)
    def band(name,fromring,toring,col,part=None,n=8):
        def interp(A,B,t):
            x,y,o=[mix(u,v,t) for u,v in zip(A,B)]
            return wall(j,x,y,o)
        strip(name,[[interp(A,B,t) for A,B in zip(fromring,toring)] for t in span(0,1,n)],col,F,part,True)
    def edge(r,o):
        return [(x,u,o) for x,u in ring(s,z,w+r,h+r,.098+r)]
    # Rectangular boundary in station & section-angle space around the jamb.
    outer=[]
    for x,u in [(b,90),(a,90),(a,-90),(b,-90)]:
        if u>0:to=(a,90) if x==b else (a,-90)
        else:to=(b,-90) if x==a else (b,90)
        outer.extend([(x,skin(j,x,u).z,0)]*7)
        outer.extend([(mix(x,to[0],t),skin(j,mix(x,to[0],t),mix(u,to[1],t)).z,0)
                      for t in span(0,1,21)[:-1]])
    band('Pressed surround',outer,edge(0,0),'ivory',n=26)
    band('Door rebate',edge(0,0),edge(0,-.049),'metal')
    band('Door rim',edge(-.009,0),edge(-.009,-.031),'dural',k)
    for dz,col in [(0,'ivory'),(-.031,'control')]:
        band('Door slab',edge(-.009,dz),[(s,z,dz)]*len(outer),col,k,24)
    foil_line(j,s,z,w+.002,h+.002,.10,'lacquer',stroke=.026)
    for r in [-.643,.62]:
        base=axis+Z*r*h
        boss('Hinge barrel',base,Z,.014,.091,'steel',k,F)
        pin('Strap',base,wall(j,s-j*(w-.065),base.z,.008),.013,'metal',k,F)
        pin('Hinge heel',base+.036*Z,wall(j,s-j*(w+.082),base.z+.036,.01),.012,'lower',part=F)
    for f in [-1,1]:
        q=wall(j,s+j*(w-.111),1.666,.026 if f==1 else -.06)
        boss('Latch escutcheon',q,Y,.055,.022,'metal',k,F)
        pin('Grip',q+Y*f*j*.013,q+Y*f*j*.013+Z*.136,.016,'graphite',k,F)
    return a,b

def surface():
    stations=sorted(set(sum((span(a[0],b[0],max(3,int(20*(b[0]-a[0])))) for a,b in zip(POD,POD[1:])),[])))
    for j,tag in SIDES:
        a,b=access(j)
        for lo,hi in [(0,a),(b,POD[-1][0])]:
            xs=[lo]+[s for s in stations if lo<s<hi]+[hi]
            strip('Pod skin',[[skin(j,s,q) for q in span(-90,90,104)] for s in xs],'ivory',F)
        for lo,hi in [(0,A),(A,END),(END,POD[-1][0])]:
            xs=[lo]+[s for s in stations if lo<s<hi]+[hi]
            strip('Lower longeron',[[P(s,j*y,section(s)[3]) for y in (half(s) if lo==A else 0,section(s)[4])] for s in xs],'ivory',F)
        strip('Glare shield',[[skin(j,s,a,.006) for a in span(90-44*clamp((s-.367)/.952),90,36)]
              for s in span(.367,1.292,45)],'graphite','windshield')
        def glass(s,a,h):return skin(j,s,a,h)
        pane('Pilot light',glass,[(1.19,87.2),(1.318,47.5),(1.818,50.6),(1.638,87.2)],
             'windshield',radius=.081,off=.021)
        pane('Side glazing',glass,[(1.404,42.7),(1.648,17.4),(1.889,8.1),(2.405,6.7),
             (2.409,28.5),(2.294,39),(1.914,44.4)],'windshield',radius=.224,off=.019)
        pane('Air vent',glass,[(1.724,32),(1.803,21),(1.937,18.6),(2.055,26),(2.037,34),(1.866,37.5)],
             'windshield',color='marine',radius=.432,off=.036)
        rail('Windshield wiper',[skin(j,x,q,.044) for x,q in [(1.096,61),(1.237,65),(1.412,71)]],.011,'metal','windshield')
        rail('Rubber insert',[skin(j,x,71,.043) for x in span(1.214,1.588,12)],.008,'graphite','windshield')
        for i,s in enumerate(WIN):
            h=1.938+.008*s
            k='pax' if j==1 and i==6 else 'crew' if j==-1 and i==0 else None
            pane('Cabin light',lambda x,u,o:wall(j,x,u,o if o>0 else o-.033),
                 [(s-.233,h-.201),(s+.233,h-.201),(s+.233,h+.201),(s-.233,h+.201)],
                 F,k,'marine',.261,.013)
            if (not i and j==1) or (i==6 and j==-1):
                foil_line(j,s,h+.008,.31,.4575,.129,'lacquer',stroke=.032)
                pin('Exit handle',wall(j,s,h-.405,.019),wall(j,s,h-.25,.019),.019,'metal',part=F)
        from build_an124 import stencil
        def mark(legend,mid,width,z,h,col='lacquer',key=None):
            stencil(legend,lambda u,v:wall(j,mid+j*(u-.5)*width,z+v*h,.014),col,key=key)
        # Split the prototype number where it crosses the port door.
        if j==1:
            mark('38',9.426,.391,2.295,.257,'graphite','pax')
            mark('10001',10.21,.805,2.295,.257,'graphite')
        else:mark('3810001',10.022,1.376,2.51,.234,'graphite')
        if j>0:
            mark('ANTONOV',2.635,1.766,1.195,.196)
            mark('38',4.197,.739,1.164,.322)
            mark('100',4.959,.492,1.226,.173)
        else:
            mark('ANTONOV',4.722,1.766,1.195,.196)
            mark('38',2.556,.698,1.173,.304)
            mark('100',1.864,.456,1.241,.162)
        for u,v,col in [(0,.27,'lacquer'),(.31,.344,'metal')]:
            strip('Racing stripe',[[skin(j,9.934+1.487*(a+90)/180+t,a,.007)
                  for t in span(u,v,8)] for a in span(-90,90,129)],col,F)
        for s in [.423,1.517]:
            p=skin(j,s,-8)
            pin('Probe mount',p,p+Y*j*.098,.018,'metal',part=F)
            pin('Pitot',p+Y*j*.098,p+Y*j*.098+X*.234,.009,'steel',part=F)
    for s in [0,POD[-1][0]]:
        strip('End cap',[[skin(j,s,a) for a in span(-90,90,44)] for j in (1,-1)],'ivory',F)
    for s,h in [(3.183,.322),(4.313,.267),(10.091,.207)]:
        a=P(s,0,section(s)[1])
        oval('Antenna boot',a,(.11,.054,.037),'metal',F)
        pin('Whip',a,a+h*Z-.099*X,.013,'ivory',part=F)

def hatch():
    # Closed: gasket at sill and two rails on the sloping fuselage. Lower
    # and level the carriage before drawing it under the cabin floor.
    base=P(A,0,keel(A))
    angle=math.atan2(RISE,RUN)
    u=-X*cos(angle)+Z*sin(angle)
    n=-u.cross(Y)
    k='freight'
    slide('shuttle','cargo_aft',F,tuple(X*2.48),motion=[(0,0),(.34,0),(1,1)])
    pivot=P(A-.298,0,.675)
    lug=P(A-.043,0,.765)
    turn=2*math.atan2(.09,.255)
    joint('lower',pivot,Y,-turn,'cargo_aft',F,parent='shuttle',motion=[(0,0),(.19,1),(1,1)])
    joint(k,lug,Y,turn,'cargo_aft',F,parent='lower',motion=[(0,0),(.05,.05/.19),
          (.19,1-angle/turn*.14/.29),(.34,1-angle/turn),(1,1-angle/turn)])
    def pt(f,l,h):
        return base+u*(math.hypot(RISE,RUN)*f)+Y*l*(.692-.2*f)+n*(h-.037*(1-l*l))
    def layer(name,a,b,lo,hi,mat):
        strip(name,[[pt(f,l,h) for h,sign in [(lo,1),(hi,-1)] for l in span(-1,1,31)[::sign]]
                   for f in span(a,b,12)],mat,F,k,True,True)
    layer('Cargo door',.006,.994,-.024,.001,'ivory')
    layer('Liner',.008,.99,.001,.02,'dural')
    for i in range(8):
        a=.036+i*.131
        layer('Cross rib',a,a+.012,.02,.034,'lower')
    for y in [-.528,0,.528]:
        p=pivot+Y*y
        q=P(A-2.87,y,.675)
        pin('Shuttle rail',p,q,.016,'steel',part=F)
        pin('Rail mount',q,q+Z*.14,.024,'metal',part=F)
        pad('Cargo trolley',p,X,Y,Z,.049,.057,.023,'metal',F,'shuttle')
        link=p-Y*.042
        q=lug+(y-.042)*Y
        pin('Trolley link',link,q,.012,'steel','lower',F)
        boss('Roller shaft',q,Y,.022,.045,'steel','lower',F)
        pin('Door eye',q,q-.092*X+.02*Z,.013,'metal',k,F)
    for j,t in SIDES:
        for f in (.09,.74):
            a=pt(f,j*.95,0)
            boss('Door guide',a,Y,.027,.057,'metal',k,F)
        rail('Fixed seal',[P(s,j*(half(s)+.024),keel(s)+.025) for s in [A,END]],.019,'metal')
        rail('Removable panel', [P(s,j*section(s)[4],section(s)[3]-.002) for s in span(END,END+.348,12)],.006,'dural')
    for s in (END+.005,END+.349):
        r=section(s)
        pin('Panel piping',P(s,-r[4],r[3]),P(s,r[4],r[3]),.006,'metal',part=F)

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
    panel('Aisle',2.625,A-.041,.804,.039,1.083,'marine')
    panel('Carpet',2.691,A-.064,.13,.003,1.126,'rubber')
    strip('Cockpit deck',[[P(s,sg*w,z) for sg,z in [(-1,1.017),(1,1.017),(1,1.086),(-1,1.086)]]
        for s,w in [(1.14,.337),(1.609,.602),(2.187,.777),(2.742,.791)]],
        'metal','cockpit',None,True,True)
    for j,t in SIDES:
        for s in (2.804,3.91,4.434,5.301,6.151,6.953,7.754,8.566,9.873,10.34,10.979,11.54):
            rail('Roof bow',[skin(j,s,a,-.061) for a in span(39,90,31)],.016,'dural')
        pad('Cabin partition',P(2.735,j*.541,1.797),Y,Z,X,.323,.708,.032,'control')
        # 26-place layout: 8 pairs, 10 singles. Leave both doorways clear.
        if j>0:
            for i in range(10):
                chair(P(3.135+.62*i,.619,1.123),F)
        s=WIN[-1 if j>0 else 0]
        pad('Threshold',P(s,j*.837,1.106),X,Y,Z,.323 if j>0 else .287,.04,.017,'lower',F)
        for i in range(3):
            pin('Threshold strip',P(s-.264,j*(.809+.023*i),1.124),P(s+.264,j*(.809+.023*i),1.124),.003,'metal',part=F)
        for s in (10.29,10.992,11.487):
            rail('Hold rib',[skin(j,s,a,-.047) for a in span(-89,89,49)],.017,'dural')
        for z in (1.684,2.08):
            pad('Baggage shelf',P(10.49,j*.559,z),X,Y,Z,.48,.193,.018,'lower',F)
            for s in (10.066,10.897):
                pin('Shelf cable',P(s,j*.395,z),P(s,j*.594,z+.509),.007,'metal',part=F)
        for y in (.41,.59):
            rail('Rear roller channel',[P(s,j*y,1.14) for s in [9.53,9.996]],.009,'steel')
        if j<0:
            for i in range(8):
                s=4.085+.689*i
                for y in (-.219,-.629):chair(P(s,y,1.123),F)
        pad('Overhead duct',P(6.36,j*.64,2.567),X,Y,Z,2.507,.084,.058,'control')
        rail('Hoist track',[skin(j,s,73,-.088) for s in span(2.89,11.718,53)],.017,'dural')
        for i,s in enumerate(WIN):
            if (j>0 and i==6) or (j<0 and i==0):continue
            z=1.938+.008*s
            pad('Inner reveal',P(s,j*.902,z),X,Z,Y,.249,.213,.011,'dural')
            pad('Inner light',P(s,j*.887,z),X,Z,Y,.217,.185,.006,'marine')
            boss('Reading lamp',P(s,j*.633,2.495),Z,.037,.012,'lamp',part=F)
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
TRACK=1.717
MAIN,NOSE=7.03,.78
def gear():
    for j,t in SIDES:
        p=P(MAIN,j*TRACK,R)
        k='wheel_'+t
        joint(k,p,Y,math.tau*6,'wheels','gear')
        rolling(p,k,sign=j,dimensions=(R,.32))
        foil('Gear stub',[(P(s,j*y,z),ch) for s,y,z,ch in
            [(6.13,.44,.926,1.64),(6.129,.889,.94,1.596),(6.236,1.257,.979,1.234),
             (6.323,1.513,.998,.863),(6.386,1.689,1.01,.64),(6.448,1.716,1.02,.532)]],-X,Z,'ivory','gear',tc=.146)
        oval('Trunnion blister',P(6.623,j*1.525,.914),(.327,.153,.163),'ivory','gear')
        b=p-Y*j*.248
        a=P(6.602,j*1.439,.786)
        pin('Main cylinder',a,a.lerp(b,.463),.072,'metal')
        pin('Sliding piston',a.lerp(b,.45),b,.043,'chrome')
        pin('Axle',b,p-Y*j*.171,.041,'steel')
        boss('Brake plate',b,Y,.117,.033,'metal')
        m=P(7.303,1.456*j,.963)
        pin('Trailing leg',b,m,.046,'dural')
        pin('Brace root',m,P(7.18,j*.938,.929),.039,'steel')
        h=P(6.529,j*1.513,.535)
        pin('Torque link',a*.7+b*.3,h,.018,'steel')
        pin('Lower link',h,b+Z*.029,.017,'metal')
        for y in [a,h]:boss('Outer bolt',y,Y,.029,.154,'steel')
        rail('Brake line',[P(6.563,j*1.407,.944),a-Y*j*.079,h-.034*Y*j,b-.038*j*Y],.007,'graphite','gear')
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
