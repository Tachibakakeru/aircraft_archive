"""Tecnam P2012. AFM figs 1-1 and 7-16. Length datum per EASA.A.637.
+X forward, +Y port, Z up. Traveller Lycoming or MOD2012/250 STOL.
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
from build_an124 import stencil
from functools import lru_cache

QA=Path(__file__).resolve().parents[1]/'models_src/qa317/traveller'
STOL=False
L,H=11.8,4.4
NOSE,MAIN,TRACK=.397,5.197,1.25
R,NR=.274,.211
X,Y,Z=[Vector(v) for v in [(1,0,0),(0,1,0),(0,0,1)]]
F,C='fuselage','cockpit'
def P(s,y,z):return Vector((L/2-s,y,z))
def init(stol,stage):
    global STOL
    STOL=stol
    d.ROOT=QA if stage else QA.parents[2]
    (d.ROOT/'models/blender').mkdir(exist_ok=True,parents=True)
    configure()
    c.SCALE=12/L
    d.X=lambda s:L/2-s
    for k,col in dict(pearl=(.843,.859,.891),ocean=(.009,.061,.22),claret=(.522,.005,.019),champagne=(.526,.315,.107),ice=(.681,.759,.83),italia=(.013,.343,.114),
            gold=(.547,.326,.086),rubber=(.073,.092,.119),maple=(.713,.015,.021),
            dural=(.482,.514,.57),smoke=(.019,.048,.074),ash=(.078,.081,.087),
            seat=(.067,.103,.187),metal=(.215,.266,.289),prop=(.023,.023,.029),
            teal=(.032,.361,.468),screen=(.009,.04,.059),bronze=(.417,.286,.133)).items():
        d.M[k]=c.material(k,col,.55 if k in ('dural','gold','metal') else .15)
# half-width, roof, belt, keel, upper and lower Lamé exponents
POD=[(0,.006,1.079,1.066,1.053,1,1),(.025,.121,1.165,1.068,.982,1,1),
 (.124,.228,1.253,1.071,.906,.999,.938),(.368,.341,1.359,1.083,.841,.964,.816),
 (.753,.456,1.495,1.125,.787,.918,.749),(1.204,.558,1.642,1.201,.763,.89,.654),
 (1.488,.619,1.738,1.245,.752,.834,.639),(1.901,.701,1.962,1.331,.746,.709,.609),
 (2.422,.759,2.199,1.392,.743,.61,.579),(2.888,.793,2.322,1.448,.736,.539,.541),
 (3.384,.801,2.365,1.501,.723,.504,.509),(4.171,.805,2.373,1.525,.719,.484,.483),
 (5.926,.805,2.373,1.525,.719,.484,.483),(7.133,.804,2.363,1.528,.739,.493,.492),
 (7.82,.783,2.343,1.539,.794,.505,.538),(8.419,.709,2.312,1.581,.91,.557,.618),
 (9.28,.537,2.271,1.659,1.106,.677,.74),(10.123,.399,2.219,1.728,1.298,.755,.814),
 (10.903,.244,2.193,1.808,1.495,.816,.907),(11.165,.18,2.183,1.843,1.571,.897,.916),
 (11.298,.097,2.083,1.868,1.663,.936,.963),(11.351,.019,1.919,1.876,1.804,.984,.99)]
@lru_cache(None)
def section(s):return c.profile(POD,s)
def signed(v,p):return math.copysign(abs(v)**p,v)
def skin(j,s,a,h=0):
    w,t,z,b,u,v=section(s)
    p=u if a>=0 else v
    r=t-z if a>=0 else z-b
    return P(s,j*((w+h)*max(0,cos(a))**p),z+(r+h)*signed(sin(a),p))
def level(s,z):
    w,t,y,b,u,v=section(s)
    return math.asin(signed(max(-1,min(1,(z-y)/max(.0001,(t-y if z>=y else y-b)))),1/(u if z>=y else v)))
def side(j,s,z,h=0):return skin(j,s,level(s,z))+Y*j*h



# Top and bottom leaves share the same unobstructed passenger/cargo opening.
DOORS={'pilot_L':(2.214,3.006,.981,2.134,.104),'pilot_R':(2.214,3.006,.981,2.134,.104),
    'locker':(.809,1.457,.979,1.389,.059),
    'top':(6.452,7.239,1.569,2.179,.075),'stairs':(6.452,7.239,.947,1.569,.075),
    'baggage':(7.239,7.744,.947,2.179,.075),'escape':(6.452,7.239,1.569,2.179,.075)}
PORT=('top','stairs','baggage')
def limits(k,s,margin=0):
    a,b,z,h,r=DOORS[k]
    if k=='locker':h+=.279*(s-1.045)
    if k.startswith('pilot'):h-=max(0,2.606-s)*1.098
    gap=max(0,r-min(s-a,b-s))
    edge=r-math.sqrt(max(0,(r-margin)**2-gap*gap))
    l,r=edge,edge
    if k=='top':l=margin
    if k=='stairs':r=margin
    if k in PORT and ((k=='baggage')==(s<(a+b)/2)):l=r=margin
    return z+l,h-r
def painted(j,xs,lo,hi,k=None):
    part=C if k and k.startswith('pilot') else F
    def skinrow(s):return [skin(j,s,x) for x in span(lo(s),hi(s),66)]
    strip('Door shell' if k else 'Body skin',[skinrow(s) for s in xs],'pearl',part,k)
    def stripe(color,depth,curve,start=0,end=12):
        a=max(start,xs[0])
        b=min(end,xs[-1])
        if b-a<1e-4:return
        rows=[]
        samples=[a]+[x for x in xs if a<x<b]+[b]
        n=30 if depth==.0032 else 9
        for s in samples:
            z,h=curve(s)
            f,g=[min(hi(s),max(lo(s),level(s,v))) for v in [z,h]]
            rows.append([skin(j,s,t,depth) for t in span(f,g,n)])
        if max((q[-1]-q[0]).length for q in rows)>.001:
            strip('Livery',rows,color,part,k)
    if not STOL:
        # I-PDVD: white sweep and narrow blue/silver darts under the cabin.
        def rip(s):return 1.064+.082*s+.0046*s*s
        stripe('ocean',.0032,lambda s:(rip(s),4),0,9.506)
        stripe('ocean',.006,lambda s:(rip(s)-.184*math.sin(pi*(s-1.041)/7.663),rip(s)-.093*math.sin(pi*(s-1.041)/7.663)),1.041,8.704)
        stripe('metal',.0049,lambda s:(rip(s)-.234*math.sin(pi*(s-1.967)/6.194),rip(s)-.162*math.sin(pi*(s-1.967)/6.194)),1.967,8.161)
        stripe('ocean',.0051,lambda s:(rip(s)-.081,rip(s)+.013),2.963,3.182)
    else:
        # Three intersecting sweeps on the STOL demonstrator.
        def arch(s):return 1.093+.137*s-.0099*s*s
        def width(s):return max(0,(s-.58)*.026)
        def low(s):return .671+.206*(s-3.54)-.0063*(s-5.874)**2
        stripe('claret',.0033,lambda s:(low(s),low(s)+.253),2.69,10.22)
        stripe('prop',.005,lambda s:(low(s)-.051,low(s)+.041),3.896,11.13)
        stripe('champagne',.0064,lambda s:(low(s)-.018,low(s)+.039*max(0,s-4.333)),4.333,11.132)
        stripe('claret',.0041,lambda s:(arch(s)+width(s)*.401,1.084+.151*s),.567,10.655)
        stripe('prop',.0077,lambda s:(arch(s)-width(s)*.101,arch(s)+width(s)*.356),1.02,6.057)
        stripe('champagne',.0093,lambda s:(arch(s)+.003,arch(s)+width(s)*.389),1.454,6.057)
        # Two concentric arcs return the gold ribbon towards the belly.
        for col,off,r in [('prop',.0109,.657),('champagne',.0126,.638)]:
            for sign in [-1,1]:
                def bend(s):
                    mid=1.271
                    x=(s-5.956)/r
                    outer=.217*math.sqrt(max(0,1-x*x))
                    inner=(.159+.039*clamp(-x))*math.sqrt(max(0,1-(x/.694)**2))
                    if sign<0 and x<.3:inner=mix(outer,inner,clamp((x+.234)/.534))
                    return sorted((mid+sign*outer,mid+sign*inner))
                stripe(col,off,bend,5.877 if sign<0 else 5.956,5.956+r)
def knots(k,m):
    a,b,z,h,r=DOORS[k]
    return sorted(set(ease(a+m,b-m,49)+[a+r,b-r]))
def outline(k,j,offset,g):
    xs=knots(k,g)
    return [[side(j,s,limits(k,s,g)[0],offset) for s in xs],
            [side(j,xs[-1],z,offset) for z in span(*limits(k,xs[-1],g),30)],
            [side(j,s,limits(k,s,g)[1],offset) for s in reversed(xs)],
            [side(j,xs[0],z,offset) for z in span(*limits(k,xs[0],g)[::-1],30)]]
def aperture(j,k):
    a,b,z,h,r=DOORS[k]
    xs=knots(k,0)
    if k!='top':painted(j,xs,lambda x:-pi/2,lambda x:level(x,limits(k,x)[0]))
    if k!='stairs':painted(j,xs,lambda x:level(x,limits(k,x)[1]),lambda x:pi/2)
    panels={'top':(2,3),'stairs':(0,3),'baggage':(0,1,2)}
    for i in panels.get(k,range(4)):
        strip('Reveal',[outline(k,j,o,0)[i] for o in [0,-.031]],'metal',F)
def light(j,s,k=None):
    pane('Cabin light',lambda x,z,o:side(j,x,z,o if o>0 else o-.027),
            [(s-.246,1.688),(s+.246,1.688),(s+.246,2.064),(s-.246,2.064)],F,k,'smoke',.436,.019)
def doorway(j,k):
    a,b,z,h,r=DOORS[k]
    u=(a+b)*.5
    crew=k.startswith('pilot')
    part=C if crew else F
    if crew or k=='baggage':
        sign=1 if crew else -1
        base=P(a-.008 if crew else b+.009,j*(.773 if crew else .822),1.484)
        joint(k,base,Z,rad(-sign*j*(83 if crew else 113)),'crew_door' if crew else 'cargo_aft',part)
        for v in ([1.173,1.46] if crew else [1.221,1.951]):
            m=base+Z*(v-base.z)
            boss('Jamb hinge',m,Z,.011,.053,'metal',k,part)
            pin('Hinge leaf',m,side(j,a+.042 if crew else b-.044,v,.012),.007,'dural',k,part)
            pin('Fixed plate',m+Z*.024,side(j,a-.047 if crew else b+.048,v+.024,.011),.009,'metal',part=part)
    else:
        down=k=='stairs'
        axis=Vector((-1,.193,.279)).normalized() if k=='locker' else -X
        base=P(u,.507 if k=='locker' else .832*j,z-.029 if down else h+.047 if k=='locker' else h+.025)
        ch={'stairs':'cabin_doors','top':'cabin_doors','escape':'service_door','locker':'cargo_fwd'}[k]
        joint(k,base,axis,rad(j*(139 if down else -103)),ch,part)
        for f in [-.323,.323]:
            m=base+(b-a)*f*axis
            boss('Top hinge',m,axis,.009,.077,'metal',k,part)
            s=L*.5-m.x
            v=limits(k,s)[0 if down else 1]
            pin('Plate',m,side(j,s,v+(.037 if down else -.041),.011),.008,'steel',k,part)
            s+=.024
            pin('Frame lug',m+axis*.024,side(j,s,v+(-.044 if down else .048),.005),.007,'metal',part=part)
    gap=.011 if k=='locker' else .008
    xs=knots(k,gap)
    painted(j,xs,lambda s:level(s,limits(k,s,gap)[0]),lambda s:level(s,limits(k,s,gap)[1]),k)
    def wrap(o,gap):return sum([ls[:-1] for ls in outline(k,j,o,gap)],[])
    strip('Door rim',[wrap(o,gap) for o in [0,-.026]],'metal',part,k,True)
    strip('Lining',[[side(j,s,u,-.026) for u in span(*limits(k,s,gap),32)] for s in xs],'dural',part,k)
    strip('Bead',[wrap(.012,m) for m in (gap,gap+.007)],'metal',part,k,True)
    if crew:
        pane('Crew quarter',lambda x,u,o:side(j,x,u,o if o>0 else o-.026),
            [(2.311,1.568),(2.899,1.652),(2.875,2.061),(2.636,2.064)],C,k,'smoke',.221,.019)
    elif k in ('top','escape'):
        light(j,u,k)
        stencil('EXIT',lambda f,v:side(j,u+j*.112*(f-.5),2.102+v*.033,.018),'maple',part,k)
        pin('Emergency handle',side(j,u+.157,1.624,-.048),side(j,u-.157,1.624,-.048),.015,'maple',k,part)
    elif k=='stairs':
        for i in range(2):
            p=P(u,.731,1.123+.294*i)
            # Open staircase treads point up when ramp leaf is deployed.
            pad('Recess',p+Y*.013,X,Y,Z,.298,.021,.119,'ash',F,k)
            pitch=rad(-139)
            D=Y*cos(pitch)+Z*sin(pitch)
            N=Z*cos(pitch)-Y*sin(pitch)
            pad('Tread',p-Y*.032,X,D,N,.302,.113,.014,'metal',F,k)
            for n in [-1,0,1]:pad('Grip',p-Y*.032+D*(n*.058)+N*.019,X,D,N,.285,.007,.007,'rubber',F,k)
        for l in [-1,1]:
            rail('Stair jamb',[side(j,u+l*.326,v,-.064) for v in span(1.047,1.511,18)],.027,'dural',F,k)
    elif k=='baggage':
        for v in (1.117,1.49,1.821,2.062):
            rail('Luggage rib',[side(j,s,v,-.04) for s in span(a+.082,b-.077,13)],.021,'dural',F,k)
    stem=side(j,b-.124 if crew else u,1.458 if crew else z+.095,.021)
    boss('Latch',stem,Y,.019,.019,'metal',k,part)
    pin('Lever',stem+Y*.009*j,stem+Y*.012*j+X*.092,.009,'steel',k,part)

def shell():
    for j,tag in SIDES:
        last=0
        for k in (['locker'] if j>0 else [])+['pilot_'+tag]+(list(PORT) if j>0 else ['escape'])+['end']:
            s=DOORS[k][0] if k!='end' else POD[-1][0]
            if s>last:
                ts=[last]+sorted(x for x in [r[0] for r in POD] if last<x<s)+[s]
                xs=sorted(set(x for a,b in zip(ts,ts[1:]) for x in span(a,b,max(6,int((b-a)*38)))))
                painted(j,xs,lambda s:-pi/2,lambda s:pi/2)
            if k=='end':break
            aperture(j,k)
            doorway(j,k)
            last=DOORS[k][1]
        for s in [3.532,4.366,5.19,6.029]:light(j,s)
        def glass(u,v,o):
            a=rad(mix(90.0,14.1+25.7*v,u))
            target=mix(1.762-.142*math.sin(pi*.614*u)**3,2.125-.131*u*u,v)
            p,q=1.37,2.746
            for _ in range(16):
                x=(p+q)*.5
                if skin(j,x,a).z<target:p=x
                else:q=x
            return skin(j,(p+q)/2,a,o)
        pane('Front glazing',glass,[(0,.011),(.999,.036),(.99,.989),(0,.998)],'windshield',color='smoke',radius=.119,off=.019)
        if j==1:rail('Centre bar',[glass(0,v,.018) for v in span(.015,.992,17)],.023,'prop','windshield')
        for s in (.721,1.51,3.134,7.816):
            rail('Panel line',[skin(j,s,t,.0045) for t in span(-pi*.5,pi*.5,97)],.0021,'metal')
        for s in [.722,1.511]:
            for t in span(-1.326,1.49,13):
                boss('Nose fastener',skin(j,s,t,.006),Y*cos(t)*j+Z*sin(t),.0051,.008,'metal',part=F,n=8)
        if not STOL:
            stencil('I-PDVD',lambda u,v:side(j,8.926+j*(u-.5)*1.098,1.793+.263*v,.013),'prop',F)
            stencil('TECNAM',lambda u,v:side(j,1.989+j*(u-.5)*.211,1.474+.037*v,.014),'pearl',F)
        else:
            rail('Access line',[side(j,8.667+.703*signed(cos(t),.44),1.642+.137*signed(sin(t),.47),.004) for t in span(0,tau,83)],.0037,'metal')
        # Cockpit step fixed below each door.
        for s in [2.551,2.919]:
            pin('Step leg',P(s,j*.479,.837),P(s,j*.654,.604),.011,'steel',part=F)
        pad('Footplate',P(2.735,j*.655,.601),X,Y,Z,.199,.075,.012,'ash')
    for s in [0,POD[-1][0]]:
        strip('End cap',[[skin(j,s,t) for t in span(-pi/2,pi/2,65)] for j in [-1,1]],'pearl',F)
    for s in (1.879,3.276,6.164,6.897,7.074):
        up=1 if s>6.8 else -1
        p=P(s,0,section(s)[1 if up>0 else 3])
        pad('Antenna',p+Z*.078*up-X*.042,X,Y,Z*up-X*.46,.027,.008,.097,'pearl')
        oval('Foot',p,(.093,.037,.023),'dural',F)
def gear():
    for j,t in SIDES:
        k='wheel_'+t
        p=P(MAIN,TRACK*j,R)
        joint(k,p,Y,tau*6,'wheels','gear')
        rolling(p,k,sign=j,dimensions=(R,.172))
        for i in range(12):
            u=X*cos(tau*i/12)+Z*sin(tau*i/12)
            pin('Brake vent',p+.059*u+.09*Y*j,p+.102*u+.09*Y*j,.008,'ash',k)
            boss('Cover bolt',p+.109*u+.09*Y*j,Y,.006,.008,'metal',k,n=6)
        def boot(y,s,z,l,r):
            return [P(s+l*cos(a),j*y,z+r*sin(a)*(1-.153*cos(a))) for a in span(0,tau,58)[:-1]]
        stations=[(.434,5.041,.815,.817,.113),(.604,5.078,.821,.685,.134),
            (.726,5.097,.831,.609,.162),(.865,5.121,.829,.521,.144),
            (1.069,5.152,.832,.42,.132),(1.18,5.178,.833,.332,.127),
            (1.214,5.179,.841,.274,.098),(1.237,5.181,.844,.169,.058),(1.245,5.187,.843,.075,.022)]
        strip('Leg fairing',[boot(v,*c.profile(stations,v)) for v in span(.434,1.245,31)],'pearl','gear',None,True,True)
        q=p-.142*j*Y
        a=P(5.148,1.099*j,.786)
        strip('Socket',[boot(*v) for v in [(1.034,5.176,.746,.177,.069),(1.101,5.168,.694,.199,.085),(1.154,5.157,.739,.147,.05)]],'pearl','gear',None,True,True)
        pin('Strut barrel',a,a.lerp(q,.52),.047,'pearl')
        pin('Oleo',q,a.lerp(q,.49),.031,'chrome')
        pin('Main spindle',q,p-.094*j*Y,.034,'steel')
        boss('Brake flange',p-.114*j*Y,Y,.108,.025,'metal')
        m=q-X*.104+Z*.139
        for direction in [-1,1]:
            o=Y*direction*.028
            pin('Upper link',m+o,a.lerp(q,.456)+o,.012,'steel')
            pin('Lower link',m+o,q+o+.044*Z,.011,'dural')
        pin('Torque pivot',m-Y*.048,m+Y*.048,.018,'metal')
        rail('Brake line',[a+X*.087,a.lerp(q,.45)+X*.062,q+X*.073+Z*.084,q+.038*Z],.007,'ash','gear')
    top=P(NOSE-.026,0,.746)
    p=P(NOSE,0,NR)
    k='fork'
    joint(k,top,Z,rad(38),'steer','gear')
    joint('wheel_N',p,Y,tau*6,'wheels','gear',parent=k)
    rolling(p,'wheel_N',True,1,(NR,.121))
    oval('Chin',top+Z*.107,(.199,.133,.109),'pearl','gear')
    boss('Strut barrel',top+.057*Z,Z,.037,.139,'metal')
    boss('Steering collar',top-Z*.035,Z,.031,.04,'steel',k)
    a=top-Z*.241
    pin('Fork centre',a,top-Z*.042,.022,'chrome',k)
    for j in (-1,1):
        b=a+j*.092*Y
        q=p+j*.092*Y
        pin('Yoke',a,b,.019,'dural',k)
        pin('Fork leg',b,q,.017,'pearl',k)
        pin('Fork brace',b-.066*Z,q-X*.016,.015,'pearl',k)
        boss('Fork bolt',q,Y,.021,.032,'steel',k)
    m=top-.096*X-.138*Z
    pin('Torque arm',top-.016*X-.039*Z,m,.012,'pearl',k)
    pin('Torque link',a+.009*X,m,.01,'pearl',k)
def interior():
    pad('Floor',P(5.098,0,.921),X,Y,Z,2.986,.594,.016,'ash')
    pad('Threshold',P(7.074,.609,.926),X,Y,Z,.519,.043,.014,'metal')
    for j,t in SIDES:
        for s in [3.111,3.94,4.78,5.629,6.378,7.874]:
            rail('Frame',[skin(j,s,t,-.054) for t in span(.39,pi*.5,22)],.016,'ice')
        pad('Liner',P(4.739,.745*j,1.359),X,Y,Z,1.617,.012,.324,'ice')
    for s,w in [(.728,.342),(1.557,.43),(8.125,.539)]:
        pad('Bulkhead',P(s,0,1.19 if s<2 else 1.532),X,Y,Z,.016,w,.177 if s<2 else .596,'metal')
    for s in [.726,1.554]:
        w=section(s)[0]
        strip('Nose locker bulkhead',[[skin(j,s,t,-.019) for t in span(-1.55,1.55,42)] for j in [-1,1]],'metal',F)
    pad('Luggage mat',P(1.112,0,.962),X,Y,Z,.391,.366,.015,'ash')
    for i in [-1,0,1]:
        pad('Rack',P(1.139,.161*i,.986),X,Y,Z,.351,.014,.008,'dural')
    def seat(s,y,part=F):
        p=P(s,y,.931)
        for label,spanx,spany,h,z in [('Cushion',.207,.182,.069,.339),('Seat shoulder',.067,.183,.281,.645),('Headrest',.061,.113,.096,.977)]:
            a=0 if label=='Cushion' else .184 if label=='Seat shoulder' else .216
            strip(label,[[p-X*(a+spanx*signed(cos(t),.51)*cos(v)**.28+(.032*sin(v) if label=='Seat shoulder' else 0))+Y*spany*signed(sin(t),.51)*cos(v)**.28+Z*(z+h*signed(sin(v),.52))
                  for t in span(0,tau,28)[:-1]] for v in span(-1.553,1.553,13)],'seat',part,None,True,True)
        for f in [-1,1]:
            for l in (-1,1):
                a=p+.149*f*X+l*.146*Y
                pin('Leg',a,a+Z*.31,.012,'metal',part=part)
            pad('Armrest',p+.194*f*Y+.488*Z,X,Y,Z,.143,.015,.024,'metal',part)
            rail('Seat piping',[p+Y*.181*f+Z*(.436+.44*q)-X*(.172+.055*q) for q in span(0,1,6)],.006,'ice',part)
    for j,t in SIDES:
        seat(2.766,.334*j,C)
        for s in [3.633,4.461,5.287,6.122]+([6.943] if j<0 else []):seat(s,.44*j)
        q=P(2.362,.318*j,1.509)
        rail('Yoke',[q+Y*.117*cos(t)+Z*.069*sin(t) for t in span(rad(154),rad(386),20)],.016,'ash',C)
        pin('Control column',P(2.12,.318*j,1.509),q,.019,'metal',part=C)
        pin('Yoke shaft',q,q-.065*Z,.013,'ash',part=C)
        pad('Sill',P(2.648,.621*j,.947),X,Y,Z,.312,.045,.019,'metal',C)
    for j in [-1,0,1]:
        x=P(2.128,.354*j,1.463)
        pad('Garmin G1000 bezel',x,X,Y,Z,.018,.168,.111,'ash',C)
        pad('PFD',x-X*.021,X,Y,Z,.004,.137,.093,'screen',C)
        pin('Attitude line',x-X*.026-.103*Y,x-X*.026+.103*Y,.003,'teal',part=C)
    pad('Panel top',P(2.046,0,1.593),X,Y,Z,.108,.549,.023,'ash',C)
    pad('Panel',P(2.086,0,1.466),X,Y,Z,.034,.546,.133,'metal',C)
    pad('Pedestal',P(2.411,0,1.121),X,Y,Z,.311,.131,.181,'ash',C)
    for i in range(6):
        p=P(2.376,-.102+.041*i,1.299)
        pin('Power lever',p,p+X*.044+Z*.099,.008,'metal',part=C)
        boss('Power knob',p+X*.044+Z*.099,Y,.02,.031,('prop','seat','maple')[i//2],part=C)
