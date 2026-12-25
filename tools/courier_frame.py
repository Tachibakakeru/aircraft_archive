"""Textron Model 408, N408FE delivery configuration.
Station in metres aft of nose. Wheel contact plane z=0. Port +Y.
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

QA=Path(__file__).resolve().parents[1]/'models_src/qa317/courier'
ID='c408'
L,B,H=16.80,22.02,6.30
X,Y,Z=[Vector(v) for v in [(1,0,0),(0,1,0),(0,0,1)]]
F,C='fuselage','cockpit'
def P(s,y,z):return Vector((L/2-s,y,z))
def init(stage):
    d.ROOT=QA if stage else QA.parents[2]
    (d.ROOT/'models/blender').mkdir(exist_ok=True,parents=True)
    configure()
    c.SCALE=12/L
    d.X=lambda s:L/2-s
    for k,col in dict(pearl=(.843,.859,.891),purple=(.056,.01,.218),flame=(1,.107,.016),
            gold=(.547,.326,.086),rubber=(.073,.092,.119),maple=(.713,.015,.021),
            dural=(.482,.514,.57),smoke=(.019,.048,.074),ash=(.078,.081,.087),
            seat=(.067,.103,.187),metal=(.215,.266,.289),prop=(.023,.023,.029),
            teal=(.032,.361,.468),screen=(.009,.04,.059),bronze=(.417,.286,.133)).items():
        d.M[k]=c.material(k,col,.55 if k in ('dural','gold','metal') else .15)
# half-width, roof, belt, keel, upper and lower Lamé exponents
POD=[(0,.009,1.43,1.42,1.41,1,1),(.022,.124,1.525,1.424,1.335,1,1),
 (.097,.279,1.637,1.435,1.252,.97,.971),(.276,.482,1.746,1.453,1.148,.94,.893),
 (.57,.671,1.854,1.488,1.091,.91,.761),(.978,.799,1.951,1.512,1.024,.87,.694),
 (1.573,.918,2.062,1.543,.957,.82,.616),(1.864,.954,2.103,1.559,.928,.74,.586),
 (2.127,.987,2.372,1.655,.904,.64,.56),(2.517,1.033,2.683,1.741,.878,.514,.522),
 (2.911,1.067,2.832,1.802,.856,.439,.496),(3.548,1.094,2.964,1.86,.843,.409,.45),
 (4.269,1.106,3.042,1.909,.826,.392,.419),(5.93,1.109,3.068,1.91,.822,.381,.401),
 (7.833,1.109,3.068,1.91,.822,.381,.401),(9.15,1.109,3.068,1.91,.822,.381,.401),
 (10.19,1.106,3.046,1.91,.86,.39,.415),(10.444,1.088,3.025,1.937,.905,.442,.48),
 (11.412,.926,2.936,2.022,1.122,.58,.624),(12.614,.683,2.817,2.151,1.411,.685,.727),
 (13.477,.49,2.695,2.19,1.643,.728,.786),(13.741,.363,2.626,2.21,1.737,.804,.821),
 (13.866,.267,2.544,2.181,1.783,.85,.85),(13.91,.235,2.378,2.108,1.812,.89,.93),
 (14.038,.183,2.218,2.049,1.861,.911,.935),(14.436,.082,2.003,1.976,1.949,.951,.94)]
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


DOORS={
    'pilot_L':(2.49,3.294,1.237,2.541,.134),
    'pilot_R':(2.49,3.294,1.237,2.541,.134),
    'freight':(7.976,10.176,1.044,2.794,.136)}
def limits(k,x,margin=0):
    a,b,z,h,r=DOORS[k]
    d=max(0,r-min(x-a,b-x))
    inset=r-math.sqrt(max(0,(r-margin)**2-d*d))
    return z+inset,h-inset
def painted(j,xs,lo,hi,k=None):
    part=C if k and k.startswith('pilot') else F
    # The purple sweep is part of the loft, including the underside.
    def xy(x):return clamp((x-10.557)/1.087)
    for sideidx,col in enumerate(['pearl','purple']):
        def row(s):
            u,v=lo(s),hi(s)
            split=max(u,min(v,-pi/2+pi*xy(s)))
            y,z=(split,v) if not sideidx else (u,split)
            return [skin(j,s,x) for x in span(y,z,65)]
        rows=[row(x) for x in xs]
        if any((r[-1]-r[0]).length>.0001 for r in rows):
            strip('Door shell' if k else 'Body skin',rows,col,part,k)
def doorway(j,k):
    a,b,z,h,r=DOORS[k]
    pilot=k.startswith('pilot')
    part=C if pilot else F
    if pilot:
        base=P(a-.012,j*1.049,1.873)
        joint(k,base,Z,rad(-j*99),'crew_door',part)
        for v in [1.542,1.877]:
            m=base+Z*(v-base.z)
            boss('Jamb hinge',m,Z,.013,.069,'metal',k,part)
            pin('Hinge leaf',m,side(j,a+.052,v,.005),.01,'dural',k,part)
            pin('Fixed plate',m+Z*.033,side(j,a-.067,v+.033,.009),.01,'metal',part=part)
    else:
        base=P(a,1.122,h+.066)
        joint(k,base,X,rad(101),'cargo_aft',part)
        for x in [a+.204,a+.742,b-.742,b-.204]:
            m=base-X*(x-a)
            boss('Top hinge',m,X,.016,.162,'dural',k,F)
            pin('Hinge leaf',m,side(1,x,h-.071,.007),.013,'metal',k,F)
            pin('Frame lug',m-X*.053,side(1,x+.053,h+.048,.007),.012,'steel',part=F)
    def rows(m):
        return sorted(set(ease(a+m,b-m,42)+[x for x in (a+r,b-r) if a+m<x<b-m]))
    def edge(x,q,m=0):return level(x,limits(k,x,m)[q])
    xs=rows(0)
    painted(j,xs,lambda s:-pi/2,lambda s:edge(s,0))
    painted(j,xs,lambda s:edge(s,1),lambda s:pi/2)
    gap=.008
    xs=rows(gap)
    painted(j,xs,lambda s:edge(s,0,gap),lambda s:edge(s,1,gap),k)
    def outline(o,m):
        ls=rows(m)
        return ([side(j,s,limits(k,s,m)[0],o) for s in ls[:-1]]+
            [side(j,ls[-1],u,o) for u in span(*limits(k,ls[-1],m),32)[:-1]]+
            [side(j,s,limits(k,s,m)[1],o) for s in ls[:0:-1]]+
            [side(j,ls[0],u,o) for u in span(*limits(k,ls[0],m)[::-1],32)[:-1]])
    reveals=[outline(o,0) for o in [0,-.037]]
    strip('Reveal',reveals,'metal',F,None,True)
    strip('Door rim',[outline(o,gap) for o in [0,-.026]],'metal',part,k,True)
    strip('Lining',[[side(j,s,u,-.026) for u in span(*limits(k,s,gap),32)] for s in xs],'dural',part,k)
    strip('Bead',[outline(.004,m) for m in (gap,gap+.015)],'metal',part,k,True)
    if pilot:
        pane('Crew quarter',lambda x,u,o:side(j,x,u,o if o>0 else o-.029),
            [(2.558,2.003),(3.131,2.043),(3.098,2.415),(2.731,2.46)],C,k,'smoke',.214,.015)
        stem=side(j,3.073,1.715,.012)
        boss('Lever seat',stem,Y,.041,.018,'metal',k,part)
        pin('Handle',stem+Y*.02*j,stem+Y*.024*j+X*.12,.017,'dural',k,part)
        stencil('EXIT',lambda u,v:side(j,2.827+j*(u-.5)*.11,1.699+.038*v,.008),'maple',C,k)
        rail('Lock',[side(j,3.026+.137*cos(t),1.718+.116*sin(t),.006) for t in span(-1.02,1.18,20)],.006,'maple',C,k)
    else:
        for y in [.241,.641,1.083,1.559,1.969]:
            rail('Door former',[side(1,a+y,v,-.043) for v in span(z+.061,h-.061,22)],.018,'metal',F,k)
        for x in [a+.382,b-.382]:
            for v in [z+.324,z+.71,z+1.1,z+1.469]:
                boss('Rivet',side(1,x,v,.003),Y,.008,.006,'metal',k,F,n=8)
        pad('Cargo latch',side(1,9.091,1.297,.007),X,Y,Z,.06,.013,.152,'metal',F,k)
        pad('Lever',side(1,9.091,1.306,.022),X,Y,Z,.031,.008,.127,'dural',F,k)
def shell():
    for j,tag in SIDES:
        last=0
        for k in ['pilot_'+tag]+(['freight'] if j>0 else [])+['end']:
            s=DOORS[k][0] if k!='end' else POD[-1][0]
            if s>last:
                ts=[last]+sorted(x for x in [r[0] for r in POD]+[10.557,11.644] if last<x<s)+[s]
                stations=sorted(set(t for a,b in zip(ts,ts[1:]) for t in span(a,b,max(6,int((b-a)*31)))))
                painted(j,stations,lambda s:-pi*.5,lambda s:pi*.5)
            if k=='end':break
            doorway(j,k)
            last=DOORS[k][1]
        # The two swept windscreen panes follow the sloped nose blend.
        def glass(u,v,o):
            # Solve the glass edges against the shell by waterline. Linear
            # stations make the lower seal bow upward in a three-quarter view.
            angle=rad(mix(89.959,13.2+39.8*v,u))
            target=mix(2.111-.165*u**3,2.531-.03*u**2,v)
            a,b=1.842,2.395
            for _ in range(15):
                mid=(a+b)/2
                if skin(j,mid,angle).z<target:a=mid
                else:b=mid
            return skin(j,(a+b)/2,angle,o)
        pane('Windshield',glass,[(.002,.014),(.997,.011),(.981,.987),(.002,.996)],
            'windshield',color='smoke',radius=.073,off=.018)
        rail('Wiper',[glass(x,y,.042) for x,y in [(.996,.0),(.696,.157),(.447,.088)]],.01,'metal','windshield')
        rail('Blade',[glass(x,.085,.05) for x in span(.191,.691,32)],.011,'ash','windshield')
        for s in (.763,1.447,3.557,4.911):
            rail('Panel line',[skin(j,s,t,.002) for t in span(-pi*.5,pi*.5,96)],.0026,'metal')
        rail('Access line',[side(j,1.344+.343*signed(cos(t),.36),1.58+.236*signed(sin(t),.36),.004) for t in span(0,tau,64)],.003,'metal')
        for s in [1.089,1.603]:
            for z in [1.503,1.699]:
                boss('Fastener',side(j,s,z,.002),Y,.011,.012,'metal',part=F)
        # N408FE, 2022 delivery. Body art travels with the port door.
        def title(legend,s,z,w,h,col='pearl',key=None):
            stencil(legend,lambda u,v:side(j,s+j*w*(u-.5),z+h*v,.012),col,F,key)
        title('The World On Time',1.774,1.199,1.329,.123,'rubber')
        key='freight' if j==1 else None
        title('Fed',9.061-j*.411,1.853,1.146,.666,'purple',key)
        title('Ex',9.061+j*.585,1.853,.829,.666,'flame',key)
        title('Feeder',9.061+j*.591,1.526,.784,.23,'purple',key)
        title('N408FE',12.563,2.043,1.465,.292)
        strip('Prop arc',[[side(j,x,z,.004) for z in span(1.177,2.804,35)] for x in (3.88,3.946)],'maple',F)
        for i,ch in enumerate('DANGERPROPARC'):
            title(ch,3.913,2.305-i*.073,.035,.043)
        boss('Probe base',side(j,2.041,1.624),Y,.034,.027,'metal',part=F)
        q=side(j,2.041,1.624,.082)
        pin('Probe stem',q,side(j,2.041,1.624),.012,'metal',part=F)
        pin('Pitot',q,q+.125*X,.009,'steel',part=F)
    for s in [0,POD[-1][0]]:
        strip('End cap',[[skin(j,s,t) for t in span(-pi/2,pi/2,65)] for j in [-1,1]],'purple' if s else 'pearl',F)
    for s in (3.221,4.478,5.538,8.871):
        up=1 if s==8.871 else -1
        b=P(s,0,section(s)[1 if up>0 else 3])
        pad('Antenna',b+Z*.09*up-X*.051,X,Y,Z*up-X*.56,.044,.011,.122,'pearl')
        oval('Foot',b,(.123,.042,.044),'dural',F)

R,NR=.341,.239
TRACK=1.88
NOSE,MAIN=1.074,7.144
def gear():
    for j,t in SIDES:
        k='wheel_'+t
        p=P(MAIN,TRACK*j,R)
        joint(k,p,Y,tau*6,'wheels','gear')
        rolling(p,k,sign=j,dimensions=(R,.212))
        for i in range(16):
            u=X*cos(tau*i/16)+Z*sin(tau*i/16)
            pin('Brake vent',p+.081*u+.111*Y*j,p+.132*u+.111*Y*j,.011,'ash',k)
            boss('Cover bolt',p+.14*u+.111*Y*j,Y,.008,.005,'metal',k,n=6)
        def boot(y,s,z,length,height):
            return [P(s+cos(a)*length,j*y,z+height*sin(a)*(1-.197*cos(a)))
                for a in span(0,tau,58)[:-1]]
        # Broad gear stub carries the diagonal wing strut, no retracting sponson.
        for m,v in [('pearl',[(.803,6.997,.883,.879,.102),(.892,7.017,.883,.831,.103),
                (.973,7.031,.867,.703,.115),(1.079,7.047,.902,.512,.164)]),
                ('prop',[(1.079,7.047,.902,.512,.164),(1.341,7.034,.942,.443,.159),(1.55,7.023,.932,.451,.162)]),
                ('pearl',[(1.55,7.023,.932,.451,.162),(1.609,7.016,.931,.558,.237),
                (1.672,7.009,.916,.612,.259),(1.756,7.027,.921,.566,.249),
                (1.806,7.042,.922,.487,.194),(1.851,7.073,.94,.319,.102),(1.864,7.094,.954,.125,.047)])]:
            strip('Leg fairing',[boot(*x) for x in v],m,'gear',None,True,True)
        q=p-.18*j*Y
        a=P(7.037,1.697*j,.822)
        pin('Strut barrel',a,a.lerp(q,.712),.064,'metal')
        pin('Oleo',q,a.lerp(q,.69),.051,'chrome')
        pin('Main spindle',q,p-.115*j*Y,.042,'steel')
        boss('Brake flange',p-.149*j*Y,Y,.137,.03,'metal')
        for i in range(8):
            v=Z*sin(i*tau/8)+X*cos(i*tau/8)
            boss('Bolt',q+v*.113+j*.014*Y,Y,.012,.018,'steel',n=6)
        m=q-X*.183+Z*.132
        for direction in [-1,1]:
            o=Y*direction*.038
            pin('Upper link',m+o,a.lerp(q,.428)+o,.017,'steel')
            pin('Lower link',m+o,q+o+.044*Z,.016,'dural')
        pin('Torque pivot',m-Y*.067,m+Y*.067,.023,'metal')
        rail('Brake line',[a+X*.114,a.lerp(q,.45)+X*.086,q+X*.092+Z*.095,q+.047*Z],.009,'ash','gear')
    top=P(NOSE-.041,0,.677)
    p=P(NOSE,0,NR)
    k='fork'
    joint(k,top,Z,rad(47),'steer','gear')
    joint('wheel_N',p,Y,tau*6,'wheels','gear',parent=k)
    rolling(p,'wheel_N',True,1,(NR,.136))
    rows=[(1.273,.907,.563,.252),(.988,1.018,.426,.227),(.831,1.076,.341,.188),(.691,1.116,.271,.12)]
    strip('Chin lamp fairing',[[P(x+f*signed(cos(u),.73),w*sin(u),z)
          for u in span(0,tau,48)[:-1]] for z,x,f,w in rows],'pearl','gear',None,True,True)
    for z,s,r in [(.791,.775,.056),(.931,.633,.042)]:
        boss('Taxi rim',P(s,0,z),X,r,.035,'metal')
        boss('Taxi light',P(s-.019,0,z),X,r*.811,.012,'lamp')
    boss('Strut barrel',top+.078*Z,Z,.064,.18,'metal')
    boss('Steering collar',top-Z*.042,Z,.058,.048,'steel',k)
    a=top-Z*.114
    pin('Fork centre',a,top-Z*.041,.036,'chrome',k)
    for j in (-1,1):
        b=a+j*.103*Y
        c=p+j*.103*Y
        pin('Yoke',a,b,.021,'dural',k)
        pin('Fork leg',b,c,.019,'pearl',k)
        pin('Fork brace',b-.076*Z,c-X*.016,.017,'metal',k)
        boss('Fork bolt',c,Y,.027,.039,'steel',k)
    hinge=top-.131*X-.084*Z
    pin('Torque arm',top-.052*X-.04*Z,hinge,.012,'metal',k)
    pin('Torque link',a+.013*X,hinge,.009,'steel',k)

def interior():
    # 23 ft 4 in handling bay. Roller tracks, loading deck, stops, cargo nets.
    pad('Floor',P(7.045,0,.992),X,Y,Z,3.555,.951,.025,'metal')
    pad('Flight deck',P(2.812,0,1.19),X,Y,Z,.654,.796,.024,'ash',C)
    for j,t in SIDES:
        pad('Liner',P(5.682,j*.991,1.937),X,Y,Z,2.141,.014,.889,'pearl')
        if j<0:pad('Liner',P(9.143,-.989,1.937),X,Y,Z,1.314,.014,.883,'pearl')
        for s in [3.771,4.559,5.464,6.418,7.277,7.841,10.266]:
            rail('Frame',[skin(j,s,t,-.066) for t in span(.63,pi*.5,26)],.018,'dural')
        for y in [.152,.681]:
            pad('Track',P(7.041,j*y,1.018),X,Y,Z,3.444,.066,.012,'ash')
            for q in [-1,1]:
                pad('Roller angle',P(7.041,j*y+.063*q,1.033),X,Y,Z,3.433,.009,.011,'steel')
            for u in span(3.733,10.316,37):
                boss('Deck roller',P(u,y*j,1.036),Y,.021,.104,'dural',part=F,n=12)
        for s in span(3.742,10.323,19):
            pad('Tie seat',P(s,j*.881,1.033),X,Y,Z,.053,.034,.009,'ash')
            boss('Restraint',P(s,j*.881,1.042),Z,.021,.009,'dural',part=F,n=12)
    pad('Door bridge',P(9.07,0,1.068),X,Y,Z,1.024,.424,.011,'dural')
    pad('Threshold',P(9.076,.918,1.021),X,Y,Z,.96,.023,.017,'dural')
    for s,w in [(3.476,.921),(10.632,.834)]:
        pad('Bulkhead',P(s,0,1.915),X,Y,Z,.014,w,.815,'dural')
        for z in span(1.211,2.64,7):
            pin('Load retainer',P(s+(.052 if s<4 else -.052),-w,z),P(s+(.052 if s<4 else -.052),w,z),.017,'seat',part=F)
        for y in span(-.777,.777,8):
            pin('Load strap',P(s+(.061 if s<4 else -.061),y,1.093),P(s+(.061 if s<4 else -.061),y,2.667),.012,'bronze',part=F)
    def seat(s,y,part=F):
        p=P(s,y,1.213)
        pad('Seat cushion',p+.311*Z,X,Y,Z,.224,.18,.053,'seat',part)
        pad('Backrest',p+.648*Z-.187*X,Z-.099*X,Y,X,.322,.184,.051,'seat',part)
        pad('Headrest',p+.964*Z-.222*X,X,Y,Z,.062,.149,.071,'dural',part)
        for f in [-1,1]:
            for l in (-1,1):
                a=p+.151*f*X+l*.147*Y
                pin('Leg',a,a+Z*.302,.016,'steel',part=part)
            pad('Armrest',p+.189*f*Y+.487*Z,X,Y,Z,.159,.016,.022,'metal',part)
    for j,t in SIDES:
        seat(3.087,.427*j,C)
        q=P(2.68,j*.399,1.799)
        rail('Yoke',[q+Y*.153*cos(t)+Z*.092*sin(t) for t in span(rad(154),rad(386),20)],.019,'ash',C)
        pin('Control column',P(2.66,j*.399,1.224),q,.027,'metal',part=C)
        pin('Yoke shaft',q,q-.082*Z,.019,'ash',part=C)
        for y in [.189,.504]:
            x=P(2.411,j*y,1.761)
            pad('Garmin G1000 bezel',x,X,Y,Z,.021,.143,.096,'ash',C)
            pad('PFD',x-X*.024,X,Y,Z,.005,.122,.082,'screen',C)
            pin('Attitude line',x-X*.031-.094*Y,x-X*.031+.094*Y,.003,'teal',part=C)
        pad('Sill',P(2.941,.853*j,1.19),X,Y,Z,.274,.084,.017,'metal',C)
    pad('Panel top',P(2.357,0,1.889),X,Y,Z,.139,.71,.034,'ash',C)
    pad('Panel',P(2.369,0,1.726),X,Y,Z,.035,.716,.164,'metal',C)
    pad('Pedestal',P(2.823,0,1.374),X,Y,Z,.354,.184,.159,'ash',C)
    for i in range(6):
        p=P(2.842,-.146+.058*i,1.518)
        pin('Power lever',p,p+X*.057+Z*.138,.009,'metal',part=C)
        boss('Power knob',p+X*.057+Z*.138,Y,.023,.041,('prop','seat','maple')[i//2],part=C)
