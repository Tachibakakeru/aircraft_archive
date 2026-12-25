"""Antonov An-72, long-span production transport. Stations in metres.
Photos for profile, windows and door appear in models/blender/README.md.
Dimensions of unavailable frames, linkages and apertures are reconstructed.
Run in background Blender. Use --stage to write the independent assembly.
"""
import sys
from pathlib import Path
from functools import lru_cache
sys.path.insert(0,str(Path(__file__).resolve().parent))
import coaler_gear as g
import coaler_tail as tail
import coaler_wing as wing
import coaler_d36 as jet
from coaler_gear import X, P, L, B, H, FLOOR, LABELS, SIDES, XAX, YAX, ZAX
from airframe_parts import *
from build_an70 import configure
from build_an8 import rail, ease
from transport_parts import animate, linear_gear_motion

F=4.37
W=1.526
M=2.29
T=3.782
A=5.51
D=A+.8
LOW=1.251
HIGH=LOW+1.65
REAR=5.665+10.485
QA=g.QA/'body'
# Forward pressure shell, from rounded tip through the low sloping radome.
# The last dimension is the top centre before the flight deck cut.
ROWS=[(0,.012,1.573,1.56,1.585),(.012,.084,1.574,1.508,1.642),
 (.061,.179,1.578,1.438,1.727),(.216,.355,1.608,1.335,1.859),
 (.442,.518,1.635,1.239,1.998),(.798,.706,1.69,1.141,2.176),
 (1.255,.91,1.756,1.046,2.374),(1.682,1.058,1.822,.975,2.546),
 (1.93,1.138,1.865,.94,2.64),(2.48,1.294,1.984,.869,2.87),
 (3.175,1.419,2.144,.807,3.328),(g.N0,1.46,2.20,.798,3.421),
 (3.79,1.495,2.258,.798,3.634),(F,W,M,.798,T)]
@lru_cache(None)
def dims(s):return tuple(c.profile(ROWS,s))
def clamp(t):return min(1,max(t,0))
def step(t):
    u=clamp(t)
    return u*u*(3-2*u)
def blend(a,b,t):return a*(1-t)+b*t

def wall(s,z,j=1,h=0):
    w,m,b,t=dims(s)
    u=(z-m)/((t-m) if z>=m else (m-b))
    return P(s,j*(w*max(0,1-u*u)**(.5 if z>=m else 1/2.48)+h),z)
def floor(s,y):
    w,z,b,t=dims(s)
    exp=blend(2,2.48,step((s-2.94)/2.95))
    a=z-(z-b)*math.sqrt(max(0,1-abs(y/w)**exp))
    # Match the paired door curvature and the shallow chin land.
    f=step((s-2.52)/(g.N0-2.52))*(1-step((s-g.N1)/.92))
    return blend(a,.798+.325*y*y,f*(1-step((abs(y)-g.NW-.032)/.46)))

def lower(j,polar=None):
    # The airframe stops at the front aperture, then fairs around the
    # main keel doors. No original tube behind the retracting wheels.
    n=g.NW+.032
    def underside(s,y):
        a=step((s-8.77)/(g.M0-8.77))*(1-step((s-g.M1)/1.59))
        base=blend(floor(s,y),g.KZ,a*(1-step((y-g.KY)/.544)))
        return P(s,j*y,base)
    def line(s):
        w,m,b,t=dims(s)
        k=step((s-6.102)/2.39)
        return blend(n,g.KY,k)
    nose=[(0,.216,20),(.216,.443,17),(.443,1.93,42)] if polar else [(0,.216,20),(.216,1.93,42)]
    for a,b,nn in nose+[(1.93,2.52,17)]:
        strip('Chin',[[underside(s,dims(s)[0]*sin(u)) for u in span(0,pi/2,40)]
             for s in span(a,b,nn)],'graphite' if polar and b<=.443 else 'white','fuselage')
    # Beside the main wheel wells the lower lobe of the cabin is open
    # between the inner keel and a long ledge behind the oleo mounts.
    for a,b,ns in [(2.52,g.N0,24),(g.N0,F,22),(F,g.N1,15),(g.N1,A,9),(A,D,8),(D,7.89,20),
                   (7.89,g.M0,48),(g.M0,g.M1,8),(g.M1,REAR-.064,48)]:
        seq=span(a,b,ns)
        if a!=g.N0 and a!=F:
            if a==g.M0:
                strip('Central keel',[[underside(s,0),underside(s,g.KY-.002)] for s in seq],'control','fuselage')
            else:
                strip('Chin',[[underside(s,line(s)*u) for u in span(0,1,16)] for s in seq],'white','fuselage')
        def rim(s):
            w=dims(s)[0]
            u=1.044 if a==g.M0 else line(s)
            if polar and j==1 and D<=a<g.M0:
                return [underside(s,y) for y in span(u,wall(s,polar.base).y,38)]
            if a==A and j==1:return [underside(s,y) for y in span(u,wall(s,LOW).y,30)]
            return [underside(s,w*sin(t)) for t in span(math.asin(u/w),pi/2,38)]
        strip('Jaw',list(map(rim,seq)),'white','fuselage')
    # Wear strips along the lower fixed keel. Behind the bulbous front
    # cap only, close the inboard face where the sponson blends in.
    for a,b in ((8.05,g.M0),(g.M1,g.S1)):
        def foot(s):return g.shape(g.keel(j,s,g.KY),s,j)
        strip('Skirt',[[foot(s),P(s,j*abs(foot(s).y),max(1.122,foot(s).z+.006))]
              for s in span(a,b,64)],'control','fuselage')

# Longitudinal glass boundaries. The centre mullion is narrow and the
# swept triangular picker window sits BETWEEN windshield and sliding pane.
GL0=2.64
GL1=3.166
BOT=[(1.93,0),(2.48,.967),(3.22,1.32),(3.89,1.45),(F,wall(F,GL0).y)]
TOP=[(2.53,0),(2.862,.832),(2.978,.951),(3.627,1.198),(F,wall(F,GL1).y)]
def station(i,u,rows):
    return tuple(blend(a,b,u) for a,b in zip(rows[i],rows[i+1]))
def surfaces(j,polar=None):
    # Loft up to each windshield sill using the same edge vertices. End
    # panels meet the cylindrical cabin at the exact circular section.
    for a,b,n in ([(0,.216,20),(.216,.443,17),(.443,1.93,42)] if polar else [(0,.216,20),(.216,1.93,42)]):
        def row(s):
            w,m,_,t=dims(s)
            return [P(s,j*w*cos(v),m+(t-m)*sin(v)) for v in span(0,pi/2,38)]
        strip('Radar dome',list(map(row,span(a,b,n))),'graphite' if polar and b<=.443 else 'white','fuselage')
    for i in range(4):
        def ledge(u):
            s,y=station(i,u,BOT)
            w,m,_,_=dims(s)
            phi=math.acos(min(1,y/w))
            return [P(s,j*w*cos(v),m+(GL0-m)*sin(v)/sin(phi)) for v in span(0,phi,38)]
        us=span(0,1,28)
        strip('Windshield sill',list(map(ledge,us)),'white','cockpit')
        def bw(u,v,h=0):
            s,y=station(i,u,BOT)
            a,b=station(i,u,TOP)
            z=blend(GL0,GL1,v)
            r=wall(F,z).y-blend(BOT[-1][1],TOP[-1][1],v)
            return P(blend(s,a,v)-h*(1-i*.33),j*(blend(y,b,v)+r*(u if i==3 else 0)+h*(.28 if not i else .92)),z+h*.22)
        if i==3:
            strip('Aft post',[[bw(u,v) for v in span(0,1,12)] for u in us],'white','cockpit')
        else:
            for lo,hi in ((0,.028),(.97,1)):
                strip('Wind post',[[bw(u,v) for v in span(0,1,8)] for u in (lo,hi)],'white','cockpit')
                strip('Wind rail',[[bw(u,v) for v in (lo,hi)] for u in us],'white','cockpit')
            for a,b,mat in ((.026,.058,'gasket'),(.058,.073,'steel'),(.073,.081,'graphite')):
                for u,v in ((a,b),(1-b,1-a)):
                    strip('Gasket',[[bw(x,y,.004) for x in (u,v)] for y in span(a,1-a,12)],mat,'windshield')
                    strip('Weatherstrip',[[bw(x,y,.004) for x in span(b,1-b,12)] for y in (u,v)],mat,'windshield')
            strip('Flight glass',[[bw(u,v,.004) for v in span(.081,.919,9)] for u in span(.081,.919,14)],'deckglass','windshield')
            if not i:
                p=bw(.842,.005,.032)
                rod('Wiper pivot',bw(.842,.005),p,.024,'steel','windshield')
                rod('Wiper arm',p,bw(.406,.162,.042),.009,'graphite','windshield')
                rod('Blade',bw(.146,.123,.039),bw(.68,.203,.039),.012,'gasket','windshield')
        # Rounded crown. A quarter ellipse radiates towards the centreline
        # from the upper window line and ends at the cabin circular frame.
        def crown(u):
            s,y=station(i,u,TOP)
            phi=math.acos((GL1-M)/(T-M))
            return [P(F+(s-F)*sin(v)/sin(phi),j*y*sin(v)/sin(phi),M+(T-M)*cos(v))
                    for v in span(0,phi,24)]
        strip('Eyebrow',list(map(crown,us)),'white','cockpit')
    # Radome seal, two banks of static ports and the direct vision hatch.
    w,m,_,t=dims(2.18)
    y=station(0,(2.18-1.93)/(.55),BOT)[1]
    a=math.acos(y/w)
    rail('Radome seam',[P(2.18,j*w*cos(v),m+(GL0-m)*sin(v)/sin(a)) for v in span(a,0,32)]+
        [P(2.18,j*w*cos(v),floor(2.18,w*cos(v))) for v in span(0,pi/2,30)[1:]],.006,'steel')
    tip=[P(0,w*cos(v),1.573+.012*sin(v)) for w in [.012] for v in span(0,tau,28)[:-1]]
    if j>0:mesh('Radome cap',tip,[tuple(range(28))],'graphite' if polar else 'white','fuselage')

def block(name,a,b,lo,hi,base,top,mat,part='fuselage',key=None):
    mesh(name,[P(s,y,z) for s in (a,b) for y,z in ((lo,base),(hi,base),(hi,top),(lo,top))],
         grid_faces(2,4),mat,part,key,False)

def cabin(j,polar=None):
    # Start at the spring line of the forward section. The portion below
    # it was cut for wheel wells; split those sides around the entry too.
    phi=math.asin((HIGH-M)/(T-M))
    if polar and j==1:polar.apertures()
    sections=[(A,D),(g.M0,REAR)] if polar and j==1 else [(F,A),(A,D),(D,REAR)]
    for a,b in sections:
        z1=phi if j==1 and a==A else 0
        strip('Spine',[[P(s,j*W*cos(t),M+(T-M)*sin(t)) for t in span(z1,pi/2,52)]
                        for s in span(a,b,round((b-a)*3))],'white','fuselage')
    for s in (8.775,15.647):
        if not polar or s>10:port(s,2.513,j,.117)
    if j==1:entry()
    elif polar:polar.escape_hatch(j)
    else:
        pane('Rescue hatch',lambda u,v,h:wall(u,v,j,h),[(14.997,2.314),(15.507,2.314),
           (15.507,3.229),(14.997,3.229)],'fuselage',color='white',radius=.223,off=.008)

def port(s,z,j,r,key=None):
    def pt(t,a,h):return wall(s+r*a*cos(t),z+r*a*sin(t),j,h)
    for mat,lo,hi,h in [('steel',1.15,1.03,.008),('gasket',1.03,.89,.011),('port',.9,.007,.013)]:
        strip('Porthole',[[pt(t,a,h) for t in span(0,tau,40)[:-1]] for a in (lo,hi)],mat,'fuselage',key,True)

def contour(s0,s1,z0,z1,r,n=12):
    return [(s+r*cos(a),z+r*sin(a)) for i,(s,z) in enumerate(
        [(s1-r,z1-r),(s0+r,z1-r),(s0+r,z0+r),(s1-r,z0+r)])
        for a in span(i*pi/2,(i+1)*pi/2,n)]

def rounded(s0,s1,z0,z1,r):
    # Arc-length samples on the vertical edge avoid chords cutting the barrel.
    q=contour(s0,s1,z0,z1,r)
    out=[]
    for i,a in enumerate(q):
        b=q[(i+1)%len(q)]
        out.extend([(blend(a[0],b[0],f),blend(a[1],b[1],f))
                    for f in span(0,1,24 if (i+1)%13==0 else 1)[:-1]])
    return out

def entry():
    key='entry_L'
    p=P(A-.135,1.658,2.25)
    # Paired cranks unseat the curved plug before the panel turns. Hold the
    # panel parallel during extraction, then fold it forward on the wrists.
    q=P(A+.039,1.615,2.25)
    lead=g.smooth(3,21)
    rotate=g.smooth(17,55)
    motion=[(f/60,g.sample(lead,f/60)*33+g.sample(rotate,f/60)*110) for f in range(61)]
    joint('arms_L',p,ZAX,-rad(1),'cabin_doors','fuselage',motion=motion)
    wrist=[(f/60,degrees-g.sample(rotate,f/60)*169) for f,(_,degrees) in enumerate(motion)]
    joint(key,q,ZAX,rad(1),'cabin_doors','fuselage','arms_L',motion=wrist)
    def loop(u,h):
        return [wall(s,z,1,h) for s,z in rounded(A+u,D-u,LOW+u,HIGH-u,.13-u)]
    def shell(u,h):
        return [wall(s,z,1,h) for s,z in rounded(A+u,D-u,LOW+u,HIGH-u,.0002)]
    strip('Door surround',[shell(0,0),loop(.0003,0)],'white','fuselage',closed=True)
    strip('Jamb',[loop(.0003,0),loop(.008,-.014),loop(.008,-.103)],'graphite','fuselage',closed=True)
    strip('Threshold seal',[loop(.017,-.077),loop(.017,-.005),loop(.024,.001)],'gasket','fuselage',key,True)
    strip('Door rim',[loop(.024,.001),loop(.042,.002)],'white','fuselage',key,True)
    strip('Door inner edge',[loop(.017,-.077),loop(.042,-.077)],'control','fuselage',key,True)
    for h,m in [(.002,'white'),(-.077,'control')]:
        # Inner ring approaches the aperture centre. Window projects on both sides.
        border=rounded(A+.042,D-.042,LOW+.042,HIGH-.042,.088)
        strip('Entry panel',[[wall(blend(u,.5*(A+D),f),blend(v,2.51,f),1,h) for u,v in border]
                 for f in span(0,1,28)[:-1]],m,'fuselage',key,True)
    sc=(A+D)/2
    port(sc,2.51,1,.103,key)
    for r,m,a,b in [(.119,'steel',-.075,-.111),(.103,'graphite',-.111,-.123),(.09,'port',-.123,-.124)]:
        rod('Inside door window',wall(sc,2.51,1,a),wall(sc,2.51,1,b),r,m,'fuselage',key,40)
    for z in (1.914,2.392):
        arm=P(A-.135,1.658,z)
        rod('Door standoff',P(A-.145,1.488,z),arm,.016,'control','fuselage')
        rod('Door bearing',arm-Vector((0,0,.056)),arm+Vector((0,0,.056)),.026,'steel','fuselage')
        end=P(A+.039,1.615,z)
        rail('Door hinge',[arm,P(A-.041,1.648,z),end],.016,'alloy','fuselage','arms_L')
        rod('Wrist',end-Vector((0,0,.043)),end+Vector((0,0,.043)),.024,'steel','fuselage','arms_L')
        rod('Wrist lug',end,wall(A+.046,z,1,-.021),.019,'control','fuselage',key)
    for side in (1,-1):
        a=wall(D-.178,1.864,1,.026 if side==1 else -.127)
        rod('Door catch',a,a-Vector((0,side*.056,0)),.047,'steel','fuselage',key)
        rod('Door lever',a-Vector((.11,0,0)),a+Vector((.116,0,0)),.018,'graphite','fuselage',key)
    rail('Hand grip',[wall(A+.161,z,1,-.074-u) for z,u in ((1.812,0),(1.78,.057),(1.632,.057),(1.601,0))],
         .014,'steel','fuselage',key)
    for s in (A+.08,D-.08):
        for z in (1.421,2.756):
            block('Door latch',s-.014,s+.014,wall(s,z).y-.124,wall(s,z).y-.059,z-.028,z+.028,'steel','fuselage',key)


def cushion(name,s,y,z,w,h,length,tilt,m='slate',part='cockpit'):
    def section(a,r):
        return [P(s+tilt*(v-z)+a,y+u,v) for u,v in
           contour(-w+r,w-r,z-h+r,z+h-r,min(.054,h*.59,w*.63)-r,5)]
    r=min(h*.32,w*.3,.023)
    strip(name,[section(a,p) for a,p in ((-length,r),(-length+.013,0),(length-.013,0),(length,r))],
        m,part,None,True,True)

def flight_deck():
    part='cockpit'
    def box(name,s,v,lo,hi,b,t,mat):block(name,s,v,lo,hi,b,t,mat,part)
    def pipe(name,p,q,r,m,n=12):rod(name,P(*p),P(*q),r,m,part,None,n)
    # Deck above the nose-wheel roof with a stepped aisle down to the hold.
    box('Cockpit floor',2.587,5.223,-.961,.961,1.711,1.753,'graphite')
    box('Glareshield',2.426,2.958,-.773,.773,2.512,2.621,'graphite')
    box('Fascia',2.611,2.925,-.827,.827,2.138,2.517,'steel')
    box('Pedestal',2.814,3.839,-.164,.164,1.742,2.161,'dusk')
    box('Overhead',3.312,4.153,-.266,.266,3.391,3.467,'dusk')
    for i in range(4):
        box('Quadrant',3.01,3.36,-.14+i*.073,-.08+i*.073,2.154,2.172,'graphite')
        y=(i-1.5)*.073
        pipe('Lever',(3.187,y,2.16),(3.155,y,2.293),.009,'chrome')
        pipe('Grip',(3.155,y-.029,2.293),(3.155,y+.029,2.293),.018,'gasket')
        box('Switch box',3.323+i*.129,3.439+i*.129,-.131,.131,3.369,3.392,'ink')
        for j in range(8):
            pipe('Toggle',(3.375+i*.129,j*.03-.108,3.349),(3.375+i*.129,j*.03-.108,3.381),.006,'alloy',8)
    def face(y,z,r,i):
        # Marks are strips on the dial plane, not a bank of cylinders.
        xyz=lambda u,v,h=0:P(2.947+h,y+u*r,z+v*r)
        if i in [0,1,2,3]:
            box('Mounting',2.925,2.931,y-r,y+r,z-r,z+r,'ink')
        pipe('Gauge bezel',(2.925,y,z),(2.936,y,z),r,'graphite',30)
        pipe('Gauge ring',(2.936,y,z),(2.939,y,z),r*.921,'steel',32)
        pipe('Gauge dial',(2.939,y,z),(2.944,y,z),.886*r,'gasket',32)
        v=[];quads=[]
        def line(a,b,c,d,w):
            k=w*.5/math.hypot(c-a,d-b)
            p,q=(d-b)*k,(a-c)*k
            quads.append(tuple(range(len(v),len(v)+4)))
            v.extend([xyz(a+p,b+q),xyz(a-p,b-q),xyz(c-p,d-q),xyz(c+p,d+q)])
        for k,t in enumerate(span(-2.61,2.61,30 if i<4 else 20)):
            x=.61 if k%5==0 else .725
            line(sin(t)*x,cos(t)*x,.829*sin(t),.829*cos(t),.041 if k%5==0 else .023)
        if not i:
            for h in (-1,1):
                arc=[xyz(.534*cos(t),h*.534*sin(t),-.002) for t in span(0,pi,19)]
                mesh('Artificial horizon',arc,[tuple(range(len(arc)))],'blue' if h==1 else 'liner',part, smooth=False)
            for h in (-1,1):line(h*.122,0,h*.462,0,.063)
            for b in (-.268,-.129,.129,.268):line(-.139,b,.139,b,.026)
        elif i==1:
            line(-.265,0,.265,0,.05)
            line(0,-.342,0,.361,.049)
            line(-.116,-.248,.116,-.248,.034)
            line(-.339,.394,.357,-.442,.033)
        else:
            t=i*.755+.52
            line(-.21*sin(t),-.21*cos(t),.688*sin(t),.688*cos(t),.063)
            pipe('Gauge hub',(2.944,y,z),(2.95,y,z),r*.076,'alloy')
        mesh('Dial ticks',v,quads,'control',part,smooth=False)
    box('Central stack',2.921,2.937,-.125,.124,2.159,2.279,'graphite')
    for k in range(3):
        box('Tuner bank',2.937,2.944,-.104,.104,2.165+k*.033,2.194+k*.033,'ink')
        for s in (-1,1):
            pipe('Tuning knob',(2.941,s*.089,2.179+k*.033),(2.958,s*.089,2.179+k*.033),.01,'steel')
    box('Navigation head',3.622,3.799,-.12,.12,2.15,2.184,'ink')
    box('Navigation display',3.633,3.765,.012,.109,2.184,2.185,'port')
    for u in span(-.097,-.013,4):
        for s in span(3.645,3.769,5):
            box('Keycap',s-.009,s+.009,u-.007,u+.007,2.181,2.188,'alloy')

    for j,t in SIDES:
        y=j*.537
        for s,b in ((3.496,y),(4.638,j*.688)):
            cushion('Seat',s,b,2.059,.233,.07,.239,0)
            cushion('Backrest',s+.19,b,2.423,.227,.354,.067,.179)
            cushion('Headrest',s+.273,b,2.875,.145,.109,.062,0,'dusk')
            box('Seat pedestal',s-.162,s+.15,b-.15,b+.15,1.748,2.061,'steel')
            for x in (-1,1):
                pipe('Headrest pin',(s+.255,b+x*.082,2.739),(s+.275,b+x*.082,2.81),.013,'steel')
                pipe('Armrest',(s+.167,b+x*.237,2.237),(s-.115,b+x*.237,2.237),.026,'dusk')
        pipe('Yoke column',(3.191,y,1.752),(3.075,y,2.397),.034,'graphite')
        pipe('Steering spindle',(3.066,y,2.389),(3.139,y,2.389),.051,'graphite')
        rail('Control wheel',[P(3.151,y+v,h) for v,h in [(-.134,2.491),(-.146,2.404),(-.127,2.357),
               (-.051,2.353),(0,2.39),(.051,2.353),(.127,2.357),(.146,2.404),(.134,2.491)]],.015,'ink',part)
        # Cropped central radio stack and two large primary instruments
        # with four auxiliaries, surrounded by smaller annunciators.
        for i,(b,h,r) in enumerate(((.518,2.434,.072),(.518,2.281,.066),
                (.379,2.445,.048),(.379,2.319,.054),(.649,2.445,.044),
                (.649,2.311,.051),(.744,2.361,.036),(.766,2.202,.036),
                (.297,2.224,.031),(.298,2.421,.031),(.177,2.454,.037),
                (.086,2.449,.041),(.164,2.335,.037),(.056,2.34,.038))):
            face(j*b,h,r,i)
        for b,h in ((.249,2.304),(.378,2.206),(.749,2.282),(.662,2.214)):
            u=b*j
            box('Radio',2.918,2.937,u-.043,u+.043,h-.034,h+.034,'ink')
            for x in (-.027,.027):pipe('Radio knob',(2.937,u+x,h),(2.964,u+x,h),.012,'graphite')
            for i in range(3):
                box('Caution',2.937,2.938,u-.033+.025*i,u-.013+.025*i,h+.018,h+.026,
                    ('alloy','amber','red')[i])
        for i in range(4):
            u=.242*j
            box('Annunciator bank',2.927,2.94,u-.023,u+.023,2.39+.032*i,2.416+.032*i,'ink')
            for x in (-.01,.01):
                box('Lamp',2.938,2.941,u+x-.008,u+x+.008,2.399+.032*i,2.41+.032*i,
                    ('steel','amber','control','steel')[i])
        box('Flare shield return',2.912,3.09,j*.754,j*.861,2.426,2.566,'graphite')
        pipe('Hand grip',(3.151,y-.14,2.381),(3.151,y-.151,2.491),.021,'graphite')
        pipe('Hand grip',(3.151,y+.14,2.381),(3.151,y+.151,2.491),.021,'graphite')
        for k in (-1,1):
            pipe('Yoke button',(3.151,y+.15*k,2.485),(3.151,y+.15*k,2.498),.012,'red' if k==j else 'steel')
        pipe('Yoke boss',(3.132,y,2.39),(3.167,y,2.39),.039,'dusk',24)
        for i in [-1,1]:
            u=y+i*.123
            box('Pedal',2.927,2.984,u-.063,u+.063,1.852,1.996,'steel')
    s=5.193
    strip('Cabin bulkhead',[[wall(v,z,j,-.061) for j in (-1,1)] for z in span(1.142,3.616,36)
             for v in (s,)],'liner','cockpit')
    block('Compartment door',s+.042,s+.07,-.33,.33,1.722,3.163,'dusk')
    block('Access light',s+.071,s+.077,-.13,.13,3.087,3.154,'lamp')
    for i in range(3):
        block('Steps',5.253+.129*i,5.38+.129*i,-.329,.329,1.171,1.623-.161*i,'steel')


def hold(polar=None):
    # The floor, two roller tracks and the tip-up side benches are based
    # on the An-72 loading photograph in Авиация и Время, issue 3/2008.
    a=5.253
    floor_end=REAR-.06
    strip('Cargo decking',[[P(s,y,z) for y,z in ((-1.075,FLOOR),(1.075,FLOOR),(1.075,1.169),
          (1.046,1.144),(-1.046,1.144),(-1.075,1.169))] for s in (a,floor_end)],'dusk','fuselage',None,True,True)
    for y in (-.72,0,.72):
        for i in range(-3,4):
            v=y+i*.057
            block('Longitudinal grip',5.71,floor_end-.014,v-.005,v+.005,FLOOR,FLOOR+.004,'steel')
    block('Ceiling panel',a,REAR,-.728,.728,3.372,3.397,'steel')
    for i in range(9):
        block('Hold light',5.864+1.155*i,6.304+1.155*i,-.109,.109,3.36,3.376,'lamp')
    def unit(name,s0,s1,path,mat):
        strip(name,[[P(s,j*y,z) for y,z in path] for s in (s0,s1)],mat,'fuselage',closed=True,caps=True)
    for j,tag in SIDES:
        y=j*.437
        for x in (y-.081,y+.081):
            block('Roller channel',5.695,floor_end,x-.012,x+.012,1.171,1.202,'alloy')
        for s in span(5.754,floor_end-.058,59):
            rod('Cargo roller',P(s,y-.071,1.194),P(s,y+.071,1.194),.023,'chrome','fuselage')
        for y in (.284,.614):
            rail('Crane runway',[P(s,j*y,3.331) for s in (5.423,REAR)],.018,'alloy')
        rail('Pipe',[P(s,.896*j,3.175) for s in (5.244,REAR)],.014,'control')
        skin=[(1.068,FLOOR),(1.174,1.407),(1.25,1.852),(1.25,2.656),
              (1.204,2.821),(1.11,2.986),(.848,3.26),(.727,3.372)]
        for lo,hi in (([(a,A-.021),(D+.021,REAR-.061)] if j==1 else [(a,REAR-.061)])):
            if polar and j==1 and lo>D:polar.lining(lo,hi,skin)
            else:strip('Liner',[[P(s,j*x,z) for x,z in skin] for s in (lo,hi)],'dusk','fuselage')
            for s in (lo,hi):
                seal=[(y,z) for y,z in skin if LOW-.25<z<HIGH+.17]
                strip('Return',[[P(s,j*y,z),wall(s,z,j,-.012)] for y,z in seal],'steel','fuselage')
        if j==1:
            strip('Entrance tread',[[P(s,y,z) for y,z in ((.896,FLOOR),(1.078,FLOOR),
                  (1.136,1.229),(1.136,LOW-.017),(.896,LOW-.017))] for s in (A+.012,D-.012)],'steel','fuselage',None,True,True)
            for s in (A+.048,A+.197,A+.346,A+.496,A+.645,A+.778):
                block('Threshold grip',s-.011,s+.011,.918,1.106,LOW-.017,LOW-.012,'alloy')
            strip('Door lintel',[[P(s,j*y,z) for y,z in skin[5:]] for s in (A-.021,D+.021)],'dusk','fuselage')
        for s in span(6.555,15.948,15):
            if polar and j==1 and 7.71<s<8.36:s=7.665
            rail('Cabin rib',[P(s,j*(x-.022),z) for x,z in skin],.019,'alloy')
        for s in (8.775,15.647):
            if polar and s<10:continue
            rod('Inside window',P(s,j*1.255,2.513),P(s,j*1.227,2.513),.123,'steel','fuselage',n=32)
            rod('Inner glass',P(s,j*1.228,2.513),P(s,j*1.212,2.513),.099,'port','fuselage',n=32)
        for s in span(6.761,15.291,17):
            if polar and j==1 and 7.285<s<8.766:continue
            # Packed backrest against the wall, a separate folded squab
            # with retaining belt and lower hinge rather than one long block.
            unit('Folding back',s-.222,s+.222,[(1.142,1.679),(1.202,1.695),
                 (1.231,2.236),(1.183,2.242)],'slate')
            unit('Folded seat',s-.218,s+.218,[(1.054,1.666),(1.131,1.653),
                 (1.176,2.111),(1.096,2.123)],'liner')
            unit('Tie strap',s-.012,s+.012,[(1.04,1.666),(1.055,1.665),
                 (1.104,2.115),(1.086,2.123)],'graphite')
            rod('Squab hinge',P(s-.228,j*1.069,1.625),P(s+.228,j*1.069,1.625),.019,'steel','fuselage')
            rod('Bracket',P(s,j*1.104,1.304),P(s,j*1.069,1.629),.016,'alloy','fuselage')


# Rear opening. On the production airframe the upper fairing runs aft
# and up as a single cradle, not the two cheek leaves of the early aircraft.
RL=4.214
UP=rad(11.36)
RW=1.171
JW=1.204
S2=REAR+RL*cos(UP)+.022
S3=23.879
ZH=FLOOR+RL*sin(UP)
BEAM=ZH-.066
PAD=RL-.056
DOWN=math.asin((FLOOR-.004)/math.hypot(PAD,.058))-math.atan2(.058,PAD)

def sill(s):
    if s<=S2:
        u=clamp((s-REAR)/(S2-REAR))
        return blend(1.265,ZH+.022,u)-.017*sin(pi*u)
    return blend(ZH+.022,3.761,clamp((s-S2)/(S3-S2)))

def loft_aft():
    # Bottom panel is deliberately absent under the hatch, leaving two
    # structural cheeks tying the wing carry-through to the dorsal spine.
    def cheek(s,j,f):
        z=sill(s)
        h=step((s-REAR)/2.34)
        r=step((s-S2)/(S3-S2))
        v=wall(REAR,1.265)
        t=blend(-math.acos(v.y/W),pi*.5,f)
        dz=((T-M)*sin(t) if t>=0 else -(M-.798)*math.sqrt(1-cos(t)**2.48))
        y0=W*cos(t)
        z0=M+dz
        y1,k=c.profile([(0,JW,0),(.127,1.376,.195),(.328,1.432,.477),(.529,1.318,.805),
                        (.65,1.212,.889),(.77,.9,.955),(.9,.385,.989),(1,0,1)],f)
        y=blend(blend(y0,y1,h),JW*cos(f*pi/2),r)
        u=blend(blend((z0-1.265)/(T-1.265),k,h),sin(f*pi/2),r)
        height=T+.37*step((s-REAR)/(S3-REAR))
        return P(s,j*y,blend(z,height,u))
    for j,t in SIDES:
        ss=span(REAR,S2,45)+span(S2,S3,38)[1:]
        strip('Tail cheeks',[[cheek(s,j,f) for f in span(0,1,56)] for s in ss],'white','fuselage')
        for a,b in [(REAR,S2),(S2,S3)]:
            strip('Hatch beam',[[cheek(s,j,0),P(s,j*JW,sill(s)-.028),P(s,j*JW,sill(s)+.012)]
                   for s in span(a,b,42)],'steel','fuselage')
        # Complete the pressure-shell joint behind the wheel fairings.
        strip('End frame',[[wall(s,z,j) for z in span(1.265,M,32)]
            for s in (REAR-.064,REAR)],'white','fuselage')
        # Taper the lip of each longeron down to the ramp flange. The
        # 8 mm seam leaves the edge of the rotating panel unobstructed.
        def lip(s):
            depth=c.profile([(0,.047),(.16,.116),(.36,.141),(.8,.146),
                       (RL-.72,.112),(RL-.25,.067),(RL-.06,.044),(RL,.031)],s-REAR)[0]
            h=FLOOR+math.tan(UP)*(s-REAR)-depth
            return [cheek(s,j,0),P(s,j*(JW+.015),sill(s)-.041),
                    P(s,j*1.191,h+.017),P(s,j*1.179,h),P(s,j*1.179,sill(s)-.016)]
        strip('Beam skirt',[lip(s) for s in span(REAR,S2-.007,80)],'white','fuselage',None,True,True)
        # Tailplane pedestal terminates above the sliding clamshell.
        seq=ease(S3,tail.STING,58)
        def tip(s):
            u=clamp((s-S3)/(tail.STING-S3))
            return [(JW*(1-u**1.28)**.68+.008*u)*cos(v) for v in span(0,pi/2,26)]
        def top(s):
            u=clamp((s-S3)/(tail.STING-S3))
            return [P(s,j*y,3.761+.243*u+(.391*(1-u**1.4)+.017*u)*sin(v))
                    for y,v in zip(tip(s),span(0,pi/2,26))]
        def bot(s):
            u=clamp((s-S3)/(tail.STING-S3))
            return [P(s,j*y,3.761+.243*u-(.107*(1-u)+.017*u)*sin(v))
                    for y,v in zip(tip(s),span(0,pi/2,26))]
        strip('Sting crown',[top(s) for s in seq],'white','fuselage')
        strip('Sting belly',[bot(s) for s in seq],'white','fuselage')
        mesh('Tail cap',top(tail.STING)+bot(tail.STING)[-1:0:-1],[tuple(range(53))],'white','fuselage')
        strip('Sting flange',[[p,P(S3,p.y,3.793)] for p in bot(S3)],'dusk','fuselage')
        # Sill extends to the chord of the rear portal at frame 30.
        strip('Aft threshold',[[P(REAR-.064,j*y,FLOOR),P(REAR-.064,j*y,floor(REAR,y))]
             for y in span(0,1.07,26)],'steel','fuselage')
        strip('Outside corner',[[P(REAR-.064,j*y,floor(REAR,y)),P(REAR-.064,j*y,.933+.28*((y-1.06)/.14))]
             for y in span(1.06,1.20,12)],'control','fuselage')
        rail('Guide rail',[P(s,j*1.197,sill(s)-.012) for s in ss],.009,'chrome')
        rail('Carriage track',[P(s,j*1.212,sill(s)+.045) for s in ss],.016,'graphite')
        strip('Portal liner',[[cheek(s,j,f)+Vector((0,-j*.019,-.012)) for f in span(.035,.98,38)]
             for s in span(REAR+.005,S2-.418,30)],'steel','fuselage')
        for s in span(REAR+.226,S2-.466,8):
            rail('Portal hoops',[cheek(s,j,f)+Vector((0,-j*.034,-.027)) for f in span(.035,.997,28)],.017,'alloy')
        for s in span(REAR+.201,S2-.133,8):
            block('Side lock',s-.047,s+.047,j*1.19,j*1.227,sill(s)-.023,sill(s)+.058,'steel')
    return cheek

def upper_door(cheek):
    ch='cargo_aft'
    # Internal pressure panel folds up first. The fairing follows on
    # a separate inclined path and flattens as it nears the rear stop.
    p=P(S2-.258,0,3.512)
    joint('pressure',p,YAX,-pi/2,ch,'fuselage',motion=g.equivalent(g.smooth(0,14)))
    for j,_ in SIDES:
        rod('Pressure axle',P(S2-.258,j*1.079,3.512),P(S2-.258,j*1.213,3.512),.028,'steel','fuselage','pressure')
    block('Pressure face',S2-.302,S2-.237,-1.143,1.143,ZH+.006,3.522,'dusk','fuselage','pressure')
    for z in span(ZH+.078,3.471,5):
        block('Pressure rib',S2-.318,S2-.222,-1.128,1.128,z-.021,z+.021,'alloy','fuselage','pressure')
    for y in span(-1.064,1.064,7):
        block('Pressure beam',S2-.33,S2-.219,y-.015,y+.015,ZH+.013,3.47,'steel','fuselage','pressure')
    key='fairing'
    joint(key,P(S2,0,BEAM),YAX,-rad(25.35),ch,'fuselage',motion=g.equivalent(g.smooth(11,33)))
    d.RIG[key]['travel']=(-(S3-S2-.34),0,3.46-BEAM)
    def mark(s,y,x=0):
        t=(s-S2)/(S3-S2)
        h=blend(BEAM,3.554,t)+blend(.07,.105,t)*(y/1.187)**2
        return P(s,y,h+x)
    a,b=S2+.006,S3-.006
    for h,m in ((0,'white'),(.055,'steel')):
        strip('Sliding fairing',[[mark(s,y,h) for y in span(-1.187,1.187,48)] for s in span(a,b,36)],m,'fuselage',key)
    for s in (a,b):
        strip('Rear fairing seal',[[mark(s,y,h) for h in (0,.055)] for y in span(-1.187,1.187,48)],'graphite','fuselage',key)
    for j,t in SIDES:
        strip('Fairing return',[[mark(s,j*1.187,h) for h in (0,.055)] for s in span(a,b,36)],'white','fuselage',key)
        # The cranked upper shutter follows an inclined track. Each moving
        # shoe rides a continuous fixed guide computed from the paired
        # translation and rotation, keeping a tangible joint in the open pose.
        root=P(S2,j*1.177,BEAM)
        for u in (.041,):
            y=j*1.074
            point=mark(a+u,y,.203)
            def track(f):
                q=root+Matrix.Rotation(-rad(25.35)*f,3,'Y')@(point-root)
                return q+Vector(d.RIG[key]['travel'])*f
            rail('Upper runner',[track(f) for f in span(0,1,84)],.009,'steel')
            for f in span(.02,.98,9):
                t0=track(f)
                s=g.L/2-t0.x
                lo,hi=0,1
                for _ in range(14):
                    md=(lo+hi)/2
                    if cheek(s,j,md).z>t0.z+.052:hi=md
                    else:lo=md
                end=cheek(s,j,lo)
                rail('Slide bracket',[t0,t0+Vector((0,0,.052)),end-Vector((0,.009*j,0))],.007,'graphite')
                rod('Slide stop',end-Vector((0,.018*j,0)),end,.016,'steel','fuselage')
            # Cart keeps a constant attitude on the guide, irrespective of
            # the shutter's pitch. Its wheel rides underneath the rail.
            shoe='roller_'+t
            joint(shoe,point,YAX,rad(25.35),ch,'fuselage',key,motion=d.RIG[key]['motion'])
            ctr=point-Vector((.0122,0,.02568))
            v=Vector((0,.013,0))
            rod('Upper shoe',ctr-v,ctr+v,.0188,'chrome','fuselage',shoe,28)
            rod('Shoe axle',ctr-1.76*v,ctr+1.76*v,.0048,'steel','fuselage',shoe)
            u0=point-v*(2.26*j)
            rod('Slide foot',u0,mark(a+u,u0.y,.038),.008,'alloy','fuselage',key)
            rod('Slider pin',u0-.5*v,u0+.5*v,.007,'steel','fuselage',key)
            rod('Roller arm',u0,ctr-v*(1.67*j),.006,'steel','fuselage',shoe)
        for y in (.29,.812,1.143):
            rod('Hatch stringer',mark(a,j*y,.055),mark(b,j*y,.055),.015,'alloy','fuselage',key)
    for s in span(a+.132,b-.132,7):
        rail('Fairing frame',[mark(s,y,.06) for y in span(-1.15,1.15,28)],.013,'alloy','fuselage',key)


def ramp():
    ch='cargo_aft'
    # The centre carriage first descends while levelling, then takes
    # the entire ramp forward. A positive command retains the sill hinge.
    def neg(seq):return [(-t,v) for t,v in reversed(seq)]+[(1,0)]
    truck=neg(g.smooth(45,60))
    stroke=[(i/480,step((i/8-35)/9)) for i in (0,*range(280,353),480)]
    arm=.371
    base=.441
    reach=FLOOR-base
    theta0=math.acos(.5*reach/arm)
    limit=math.acos(.5*(reach-.692)/arm)-theta0
    fold=neg(stroke)
    drop=neg([(t,(reach-2*arm*cos(theta0+limit*v))/.692) for t,v in stroke])
    roll=[(-t,v*UP) for t,v in reversed(g.smooth(29,42)) if t>0]+[(t,v*(UP+DOWN)) for t,v in g.smooth(28,60)]
    p=P(REAR,0,FLOOR)
    joint('carrier',p,YAX,0,ch,'fuselage',motion=truck)
    d.RIG['carrier']['travel']=(RL+.089,0,0)
    joint('lift',p,YAX,0,ch,'fuselage','carrier',motion=drop)
    d.RIG['lift']['travel']=(0,0,-.692)
    key='ramp'
    joint(key,p,YAX,-1,ch,'fuselage','lift',motion=roll)
    def q(u,y,h=0):
        return P(REAR+u*cos(UP)-h*sin(UP),y,FLOOR+u*sin(UP)+h*cos(UP))
    # Eight lateral beams with flanges, three longitudinal supports and a
    # central touch pad. Outer skin tapers into the aft wedge.
    profile=[(.02,.023,.006),(.147,.083,.041),(.32,.131,.105),(.78,.14,.144),
             (RL-.71,.102,.063),(RL-.254,.061,.025),(RL-.078,.035,.009),(RL,.026,.004)]
    def stock(u,y):
        side,cam=c.profile(profile,u)
        return side+cam*(1-(y/RW)**2)
    stations=sorted(set(span(.02,RL,63)+[v[0] for v in profile]))
    ys=span(-RW,RW,42)
    strip('Ramp skin',[[q(s,y,-stock(s,y)) for y in ys] for s in stations],'white','fuselage',key)
    strip('Ramp floor',[[q(s,y,h) for y,h in [(-RW,0),(RW,0),(RW,-.021),(-RW,-.021)]]
          for s in (.02,RL)],'dusk','fuselage',key,True,True)
    for s in (.02,RL):
        strip('Ramp end',[[q(s,y,-stock(s,y)),q(s,y,-.019)] for y in ys],'steel','fuselage',key)
    for y in (-RW,RW):
        strip('Ramp edge',[[q(s,y,-stock(s,y)),q(s,y,-.019)] for s in stations],'control','fuselage',key)
    for s in span(.216,RL-.263,8):
        strip('Crossmember',[[q(s+x,y,h) for x,h in [(-.024,-.021),(.024,-.021),(.017,-stock(s,y)),
              (-.017,-stock(s,y))]] for y in ys],'alloy','fuselage',key,True,True)
    for y in (-1.067,0,1.067):
        strip('Ramp stringer',[[q(s,y+x,h) for x,h in [(-.02,-.021),(.02,-.021),(.02,-stock(s,y)),(-.02,-stock(s,y))]]
              for s in stations],'alloy','fuselage',key,True,True)
    strip('Ground cushion',[[q(PAD+r*cos(t),r*sin(t),h) for t in span(0,tau,32)[:-1]]
         for r,h in ((.039,-.026),(.044,-.033),(.035,-.046),(.017,-.055),(.004,-.058))],
         'rubber','fuselage',key,True,True)
    for j,t in SIDES:
        for r in (.162,.596,.844,1.072):
            y=j*r
            strip('Wear rail',[[q(s,y+x,h) for x,h in [(-.035,.0),(.035,.0),(.035,.009),(-.035,.009)]]
                   for s in (.086,RL-.087)],'alloy','fuselage',key,True,True)
        rod('Ramp pin',P(REAR,j*1.034,FLOOR),P(REAR,j*1.128,FLOOR),.014,'steel','fuselage',key,16)
        rod('Bearing cleat',P(REAR,j*1.065,FLOOR),q(.148,j*1.065,-.03),.013,'graphite','fuselage',key)
        rod('Sill shaft',P(REAR,j*.037,FLOOR),P(REAR,j*1.059,FLOOR),.009,'alloy','fuselage','lift')
        lo,hi='link_low_'+t,'link_high_'+t
        root=P(REAR-.006,j*.044,base)
        knee=P(REAR-.006,j*(.044+arm*sin(theta0)),base+reach*.5)
        mid=knee+Vector((.019,0,0))
        mount=P(REAR-.025,j*.044,FLOOR)
        joint(lo,root,XAX,-j*limit,ch,'fuselage','carrier',motion=fold)
        joint(hi,mid,XAX,2*j*limit,ch,'fuselage',lo,motion=fold)
        rod('Bottom arm',root,knee,.007,'chrome','fuselage',lo)
        rod('Scissor pin',knee,mid,.008,'ink','fuselage',lo)
        rod('Top arm',mid,mount,.007,'chrome','fuselage',hi)
        rod('Top pin',P(REAR,j*.044,FLOOR),mount,.008,'steel','fuselage','lift')
        # Fixed rails, rolling guide and housing outside the floor.
        rod('Ramp guide',P(REAR-RL-.224,j*.117,.535),P(REAR-.044,j*.117,.535),.014,'steel','fuselage')
        strip('Guide web',[[P(s,j*.117,z) for z in (.545,floor(s,.117))] for s in span(REAR-RL-.224,REAR-.044,40)],'steel','fuselage')
        rod('Carriage wheel',P(REAR-.08,j*.077,.552),P(REAR-.08,j*.102,.552),.037,'graphite','fuselage','carrier',20)
        rail('Carriage fork',[P(REAR-.08,j*.085,.552),P(REAR-.082,j*.085,.427),root],.009,'alloy','fuselage','carrier')

def assembly(polar=None):
    for j,t in SIDES:
        lower(j,polar)
        surfaces(j,polar)
        cabin(j,polar)
    flight_deck()
    hold(polar)
    cheek=loft_aft()
    if polar:polar.cabin(cheek)
    upper_door(cheek)
    ramp()

def clip():
    end=animate()
    for key,r in d.RIG.items():
        if r['part'] in ('wing','wingtip'):
            wing.bind(key,r)
            continue
        if key.startswith('deflector_'):
            # Match the easing and early full extension of the inverted
            # device during the 0–1–0.61–0 flap cycle in the exported clip.
            up=[(.82*f,v) for f,v in r['motion']]
            down=[(2.24-f*.64/.61,v) for f,v in reversed(r['motion']) if f<.61]
            sequence=up+[(1.6,1)]+down
            ob=r['object']
            ob.animation_data_clear()
            c.keyframe_joint(r,sequence)
            for sec,v in sequence:
                ob.location=Vector(r['pivot'])+Vector(r['travel'])*v
                ob.keyframe_insert('location',frame=1+60*sec)
        if r['channel'] in ('steer','wheels','cabin_doors','rudder','elevators','trim','yaw_trim','fan_cowl','reverse') or key.startswith('deflector_'):
            linear_gear_motion(r['object'])
    return end

def build(polar=None):
    model='an74' if polar else 'an72'
    title='An-74 polar transport' if polar else 'An-72 production transport'
    configure()
    d.ROOT=QA if "--stage" in sys.argv else Path(__file__).resolve().parents[1]
    if polar:
        if '--stage' in sys.argv:d.ROOT=polar.stage
        polar.materials()
    (d.ROOT/'models/blender').mkdir(exist_ok=True,parents=True)
    d.M['deckglass']=c.material('Tinted flight glass',(.014,.057,.076),.18)
    glass=d.M['deckglass']
    glass.diffuse_color[3]=.625
    glass.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.625
    g.geometry('white')
    assembly(polar)
    tail.build(polar)
    wing.geometry()
    jet.geometry()
    if polar:polar.finish()
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    labels=dict(LABELS,flaps=('平尾倒置縫翼','Inverted tailplane slats','水平尾翼前縁スラット'),cabin_doors=('左前艙門','Entry door','左前方乗降扉'),
        cargo_aft=('裝載支腳與尾門','Rear cargo bay and props','装載支柱と貨物扉'))
    labels.update(wing.LABELS,**jet.LABELS)
    ctrls=[(k,tr(*v),-1 if k in ('ail_trim','steer','cargo_aft','ailerons','rudder','elevators','yaw_trim','trim') else 0)
          for k,v in labels.items() if any(r['channel']==k for r in d.RIG.values())]
    d.export_model(model,model,'SKY ARCHIVE / Antonov '+title,ctrls,
         dict(engine=P(jet.INTAKE+.24,jet.LATERAL+.69,jet.HEIGHT+.51),wing=P(11.3,7,3.62),wingtip=P(13.46,15.88,2.74),vstab=P(22.17,.24,6.33),hstab=P(25.1,2.83,8.32),gear=P(g.MAIN,g.TRACK,.61),fuselage=P(8.78,1.51,2.63),cockpit=P(3.76,0,3.72),windshield=P(2.67,.8,2.92)),clip,
         takeoff=dict(batch=312,revision=5,wheelRadius=.525*12/g.L,wheelCycleTurns=6,
            engines=2,takeoffFlaps=.42,slidingRamp=True,rigidBatches=True,
            viewExtent=round(6.1*B/g.L,3),fixedGear=False,tailwheel=False,concept=False))

if __name__=='__main__':
    old_root,old_x=d.ROOT,d.X
    try:build()
    finally:d.ROOT,d.X=old_root,old_x
