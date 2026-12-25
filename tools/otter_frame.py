"""DHC-6-400 landplane. Metres aft of long nose, +Y port, Z up.
Aircraft 897 / C-GVKI blue and gold demonstrator, 2015.
Viking General Arrangement, PSM 1-64-POH ch.7 and A9EA pp.14–16.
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

QA=Path(__file__).resolve().parents[1]/'models_src/qa317/otter'
ID='dhc6-400'
L,B,H=15.77,19.81,5.94
X,Y,Z=[Vector(v) for v in [(1,0,0),(0,1,0),(0,0,1)]]
F,C='fuselage','cockpit'
def P(s,y,z):return Vector((L/2-s,y,z))
def init(stage):
    d.ROOT=QA if stage else QA.parents[2]
    (d.ROOT/'models/blender').mkdir(exist_ok=True,parents=True)
    configure()
    c.SCALE=12/L
    d.X=lambda s:L/2-s
    for k,col in dict(pearl=(.843,.859,.891),royal=(.012,.047,.274),navy=(.006,.016,.112),
            gold=(.547,.326,.086),rubber=(.073,.092,.119),maple=(.713,.015,.021),
            dural=(.482,.514,.57),smoke=(.019,.048,.074),ash=(.078,.081,.087),
            seat=(.067,.103,.187),metal=(.215,.266,.289),prop=(.023,.023,.029),
            teal=(.032,.361,.468),screen=(.009,.04,.059),bronze=(.417,.286,.133)).items():
        d.M[k]=c.material(k,col,.55 if k in ('dural','gold','metal') else .15)
# half-width, roof, belt, keel, upper and lower Lamé exponents
POD=[(0,.009,1.54,1.529,1.518,1,1),(.026,.114,1.647,1.53,1.406,1,1),
 (.122,.248,1.776,1.532,1.281,.995,.977),(.301,.367,1.868,1.535,1.193,.956,.901),
 (.607,.496,1.973,1.558,1.131,.889,.788),(.931,.574,2.061,1.57,1.063,.816,.754),
 (1.405,.662,2.172,1.592,.991,.748,.692),(1.984,.745,2.299,1.614,.918,.679,.671),
 (2.251,.787,2.363,1.64,.89,.59,.644),(2.492,.831,2.604,1.701,.879,.547,.625),
 (2.787,.868,2.831,1.796,.867,.492,.594),(3.063,.896,2.919,1.832,.859,.467,.582),
 (3.551,.92,2.948,1.858,.847,.449,.557),(4.42,.922,2.953,1.899,.842,.43,.536),
 (5.908,.922,2.948,1.899,.837,.43,.536),(7.21,.922,2.943,1.899,.839,.43,.536),
 (8.974,.918,2.928,1.91,.884,.455,.55),(9.273,.909,2.912,1.939,.921,.466,.566),
 (10.284,.794,2.873,1.967,1.066,.488,.608),(11.542,.624,2.821,2.064,1.247,.552,.66),
 (12.647,.499,2.759,2.102,1.424,.627,.72),(13.537,.337,2.731,2.147,1.559,.731,.824),
 (13.783,.226,2.704,2.161,1.658,.815,.902),(13.901,.161,2.689,2.194,1.748,.885,.938),
 (13.949,.139,2.672,2.238,1.853,.92,.976)]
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

# PSM 1-64-POH §§1.5.6 & 7.2.4. Always provide a real aperture in the
# outer loft. Window rims, registration and livery follow the moving skin.
DOORS={
    'nose_bin':(.698,1.453,1.304,1.832,1.994,.071),
    'pilot_L':(2.472,3.33,1.327,2.424,2.763,.091),
    'pilot_R':(2.472,3.33,1.327,2.424,2.763,.091),
    'ladder':(7.583,8.277,1.315,2.585,2.585,.044),
    'bi_fold':(8.277,9.005,1.315,2.585,2.585,.045),
    'cabin_R':(8.093,8.855,1.315,2.471,2.471,.147),
    'hold':(9.429,10.081,1.302,2.209,2.209,.058)}
def limits(k,x,margin=0):
    a,b,z,lo,hi,r=DOORS[k]
    x=max(a+margin,min(b-margin,x))
    top=mix(lo,hi,(x-a)/(b-a))
    if k.startswith('pilot'):
        top=min(2.751,lo+(x-a)*.952)-.087*clamp((x-3.018)/.312)
        z+=.423*clamp((3.124-x)/.522)
    corner=min(x-a,b-x)
    if k=='ladder':corner=x-a
    if k=='bi_fold':corner=b-x
    inset=r-math.sqrt(max(0,(r-margin)**2-max(0,r-corner)**2))
    return z+inset,top-inset
def stops(s):
    f=clamp((s-1.682)/10.823)
    h=math.sin(f*pi*.578)**1.62
    a=1.008+.816*h+.209*clamp((s-11.29)/4.15)
    w=.16*(.35+.65*h)
    return a,a+w,a+w+.033+.107*h
def painted(j,xs,lo,hi,k=None):
    part=C if k and k.startswith('pilot') else F
    def bands(s):
        bottom,top=lo(s),hi(s)
        return [bottom]+[min(top,max(bottom,level(s,z))) for z in stops(s)]+[top]
    for i,(col,n) in enumerate([('pearl',20),('gold',5),('pearl',5),('royal',39)]):
        # Clip paint bands to the frame. Keep end rows when boundaries meet.
        rows=[]
        for s in xs:
            a,b=bands(s)[i:i+2]
            rows.append([skin(j,s,x) for x in span(a,b,n)])
        if any((r[-1]-r[0]).length>.0003 for r in rows):
            strip('Door shell' if k else 'Body skin',rows,col,part,k)
def doorway(j,k):
    a,b,z,lo,hi,r=DOORS[k]
    pilot=k.startswith('pilot')
    hold=k in ('nose_bin','hold')
    part=C if pilot else F
    if pilot or k in ('bi_fold','cabin_R'):
        rear=k=='bi_fold'
        x=b+.016 if rear else a-.012
        y=.996 if rear else .961 if not pilot else .902
        base=P(x,j*y,1.965)
        ang=177 if rear else 105 if not pilot else 92
        channel='crew_door' if pilot else 'cargo_fwd' if rear else 'service_door'
        joint(k,base,Z,rad(ang if rear else -j*ang),channel,part)
        for v in ([1.915,2.294] if pilot else [1.507,2.28]):
            m=base+Z*(v-base.z)
            boss('Jamb hinge',m,Z,.013,.069,'metal',k,part)
            pin('Hinge leaf',m,side(j,x+(-.063 if rear else .066),v,.005),.01,'dural',k,part)
            pin('Fixed plate',m+Z*.033,side(j,x+(.066 if rear else -.066),v+.033,.009),.01,'metal',part=part)
    elif hold:
        p=side(j,a,lo,.032)
        q=side(j,b,hi,.032)
        if k=='nose_bin':
            p+=Y*.046
            q+=Y*.054
        joint(k,p,p-q,rad(112 if k=='hold' else 98),'cargo_aft' if k=='hold' else 'lower_hold',part)
        for t in [.161,.827]:
            loc=p.lerp(q,t)
            x=mix(a,b,t)
            boss('Bin hinge',loc,p-q,.014,.108,'metal',k,part)
            pin('Bin hanger',side(j,x,mix(lo,hi,t)-.07,.004),loc,.012,'metal',k,part)
    else:
        joint(k,P(a,.947,z-.017),X,rad(-152),'cabin_doors',part)
        for x in [a+.114,b-.114]:
            m=P(x,.947,z-.017)
            boss('Stair hinge',m,X,.021,.116,'steel',k,part)
            pin('Door strap',m,side(1,x,z+.104),.017,'metal',k,part)
    def rows(m):
        return sorted(set(ease(a+m,b-m,42)+[x for x in (a+r,b-r) if a+m<x<b-m]))
    def edge(x,q,m=0):return level(x,limits(k,x,m)[q])
    xs=rows(0)
    painted(j,xs,lambda s:-pi/2,lambda s:edge(s,0))
    painted(j,xs,lambda s:edge(s,1),lambda s:pi/2)
    gap=.009
    xs=rows(gap)
    painted(j,xs,lambda s:edge(s,0,gap),lambda s:edge(s,1,gap),k)
    def outline(o,m):
        ls=rows(m)
        return ([side(j,s,limits(k,s,m)[0],o) for s in ls[:-1]]+
            [side(j,ls[-1],u,o) for u in span(*limits(k,ls[-1],m),32)[:-1]]+
            [side(j,s,limits(k,s,m)[1],o) for s in ls[:0:-1]]+
            [side(j,ls[0],u,o) for u in span(*limits(k,ls[0],m)[::-1],32)[:-1]])
    reveals=[outline(o,0) for o in [0,-.037]]
    if k in ('ladder','bi_fold'):
        # The cargo opening has one continuous sill, no centre mullion.
        n=len(rows(0))-1
        if k=='ladder':
            reveals=[r[n+32:]+r[:n+1] for r in reveals]
        else:reveals=[r[:2*n+33] for r in reveals]
    strip('Reveal',reveals,'metal',F,None,k not in ('ladder','bi_fold'))
    strip('Door rim',[outline(o,gap) for o in [0,-.026]],'metal',part,k,True)
    strip('Lining',[[side(j,s,u,-.026) for u in span(*limits(k,s,gap),32)] for s in xs],'dural',part,k)
    strip('Bead',[outline(.004,m) for m in (gap,gap+.015)],'pearl' if not hold and not pilot else 'navy',part,k,True)
    if pilot:
        pane('Crew quarter',lambda x,u,o:side(j,x,u,o if o>0 else o-.029),
             [(2.631,2.093),(3.131,2.093),(3.175,2.574),(2.937,2.655),(2.675,2.378)],
             C,k,'smoke',.104,.016)
        pane('Triangular vent',lambda x,u,o:side(j,x,u,o if o>0 else o-.029),
             [(2.518,2.096),(2.591,2.096),(2.631,2.306)],C,k,'smoke',.071,.016)
    for f in ([.177,.818] if hold else [.118] if k=='bi_fold' else [.847]):
        x=mix(a,b,f)
        v=z+.098 if hold else (1.943 if pilot else 1.786)
        hh=side(j,x,v,.012)
        boss('Lever seat',hh,Y,.041,.018,'metal',k,part)
        pin('Handle',hh+Y*.02*j,hh+Y*.024*j+X*.092*(1 if f>.5 else -1),.012,'dural',k,part)
    if k=='ladder':steps(a,b)

def steps(a,b):
    z=DOORS['ladder'][2]
    p=P((a+b)*.5,.947,z-.017)
    k='ladder'
    direction=Matrix.Rotation(rad(152),3,X)
    for j in [1,-1]:
        q=p+.267*j*X-Y*.128+Z*.091
        pin('Stair stringer',q,q+Z*1.08-Y*.026,.018,'metal',k,F)
        for i in (0,1,2,3):
            h=q+Z*(.181+i*.252)
            pin('Step stay',h,side(1,L*.5-h.x,h.z,-.024),.011,'metal',k,F)
    for i in range(4):
        m=p+Z*(.272+.252*i)-Y*(.128+.009*i)
        pad('Air stair',m,X,direction@Y,direction@Z,.253,.083,.014,'dural',F,k)
        for x in [-1,0,1]:
            pad('Tread',m+direction@(Z*.016+Y*x*.048),X,direction@Y,direction@Z,.239,.009,.002,'ash',F,k)
    for j in [-1,1]:
        x=.308*j
        # Fold the handrail posts only after the stair clears the surround.
        v=p+X*x+Z*.854-Y*.159
        key='rail_'+('F' if j>0 else 'A')
        boss('Post hinge',v-X*.017*j,X,.019,.079,'steel',k,F)
        joint(key,v,X,rad(-42),'cabin_doors',F,k,motion=[(0,0),(.571,0),(1,1)])
        pin('Post',v,v-Z*.655,.013,'dural',key,F)
        pin('Top grip',v-Z*.645,v-Z*.645+Y*.048,.018,'ash',key,F)

def cabin_light(j,s,k=None):
    h=2.161
    pane('Cabin light',lambda x,z,o:side(j,x,z,o if o>0 else o-.029),
        [(s-.177,h-.184),(s+.177,h-.184),(s+.177,h+.184),(s-.177,h+.184)],
        F,k,'smoke',.388,.011)
def shell():
    for j,tag in SIDES:
        last=0
        doors=(['nose_bin','pilot_L','ladder','bi_fold','hold'] if j==1 else ['pilot_R','cabin_R'])
        for k in doors+['end']:
            s=DOORS[k][0] if k!='end' else POD[-1][0]
            if s>last:
                ts=[last]+[x for x,*_ in POD if last<x<s]+[s]
                stations=sorted(set(t for a,b in zip(ts,ts[1:]) for t in span(a,b,max(5,int((b-a)*21)))))
                painted(j,stations,lambda s:-pi*.5,lambda s:pi*.5)
            if k=='end':break
            doorway(j,k)
            last=DOORS[k][1]
        # §7.2.4. Seven panes on port, eight on starboard.
        for s in [4.117,4.714,5.5,6.019,6.529,7.053]+([7.568] if j<0 else []):
            cabin_light(j,s)
            pad('Inner liner',P(s,j*.868,2.161),X,Z,Y,.207,.208,.012,'dural')
            pad('Inner window',P(s,j*.849,2.161),X,Z,Y,.168,.176,.007,'smoke')
        cabin_light(j,8.656 if j>0 else 8.491,'bi_fold' if j>0 else 'cabin_R')
        def exit_ring(x,y):
            return [side(j,4.714+x*signed(cos(t),.243),2.079+y*signed(sin(t),.243),.009) for t in span(0,tau,96)]
        strip('Exit surround',[exit_ring(.257,.397),exit_ring(.298,.434)],'pearl',F)
        # Front glazing, inset seals and wiping arcs.
        def glass(s,t,o):return skin(j,s,rad(t),o)
        pane('Windshield',glass,[(2.252,89.5),(2.312,39),(2.752,52),(2.768,89.5)],
            'windshield',color='smoke',radius=.055,off=.019)
        pane('Corner light',glass,[(2.308,34),(2.396,18),(2.576,39)],
            'windshield',color='smoke',radius=.083,off=.021)
        rail('Wiper',[glass(s,t,.042) for s,t in [(2.289,62),(2.39,69),(2.51,73)]],.011,'steel','windshield')
        rail('Blade',[glass(s,73,.043) for s in span(2.346,2.68,18)],.01,'ash','windshield')
        def title(legend,s,z,w,h,col= 'pearl'):
            stencil(legend,lambda u,v:side(j,s+j*w*(u-.5),z+h*v,.014),col)
        title('Twin Otter',1.881,1.583,.656,.129,'pearl')
        title('SERIES 400',1.903,1.457,.595,.071,'maple')
        title('VIKING',11.119,2.36,1.824,.235)
        strip('Viking arc',[[side(j,11.093+j*x,2.61+.031*f-.011*x,.015) for x in span(-.933,.119,16)] for f in (0,1)],'pearl',F)
        title('C-GVKI',12.878,2.361,1.349,.204)
        title('50th Anniversary',11.242,1.588,1.814,.121,'navy')
        for s,z in [(2.155,1.806),(3.652,1.419)]:
            a=side(j,s,z,.005)
            pin('Probe stem',a,a+.101*j*Y,.014,'metal',part=F)
            pin('Pitot',a+.101*j*Y,a+.101*j*Y+.223*X,.011,'dural',part=F)
        for s in (2.081,3.468):
            rail('Panel line',[skin(j,s,t,.003) for t in span(-pi*.5,pi*.5,79)],.003,'navy')
    for s in [0,POD[-1][0]]:
        strip('End cap',[[skin(j,s,t) for t in span(-pi/2,pi/2,52)] for j in [-1,1]],'royal',F)
    for s in (3.522,8.313,10.208):
        b=P(s,0,section(s)[1])
        oval('Whip boot',b,(.112,.071,.056),'pearl',F)
        pin('Radio',b,b+Z*.33-X*.14,.012,'pearl',part=F)
    for j,t in SIDES:
        pin('Foot step',P(3.09,j*.547,1.034),P(3.001,j*.974,.641),.022,'pearl',part=C)
        pin('Foot plate',P(2.88,j*.974,.641),P(3.151,j*.974,.641),.024,'metal',part=C)

R,NR=.388,.339
TRACK=1.85
NOSE,MAIN=2.036,6.566
def gear():
    for j,t in SIDES:
        k='wheel_'+t
        p=P(MAIN,TRACK*j,R)
        joint(k,p,Y,tau*6,'wheels','gear')
        rolling(p,k,sign=j,dimensions=(R,.266))
        def boot(y,s,z,length,height):
            return [P(s+cos(a)*length*(.99-.04*cos(a)),j*y,z+height*sin(a)*(1-.26*cos(a)))
                for a in span(0,tau,58)[:-1]]
        strip('Leg fairing',[boot(*v) for v in [(.576,6.29,1.186,.818,.452),
             (.871,6.29,1.157,.746,.364),(.948,6.309,1.143,.643,.312),(1.025,6.331,1.092,.482,.236),
             (1.129,6.38,1.028,.327,.171),(1.259,6.422,.918,.267,.139),
             (1.416,6.468,.783,.227,.105),(1.612,6.519,.621,.201,.096),
             (1.672,6.53,.586,.195,.095)]],'pearl','gear',None,True,True)
        q=p-.203*j*Y
        a=P(6.53,1.643*j,.61)
        pin('Stiffener',q,a,.072,'metal')
        pin('Main spindle',q,p-.141*j*Y,.052,'steel')
        boss('Brake flange',p-.169*j*Y,Y,.144,.034,'metal')
        for i in range(8):
            v=Z*sin(i*tau/8)+X*cos(i*tau/8)
            boss('Bolt',q+v*.116+j*.014*Y,Y,.012,.018,'steel',n=6)
        rail('Brake line',[P(x,j*y,z) for x,y,z in [(6.13,1.153,1.12),(6.276,1.4,.827),
            (6.343,1.62,.636),(6.427,1.636,.443),(6.544,1.656,.462)]],.008,'ash','gear')
        pin('Tie',P(6.421,j*1.64,.556),q,.023,'dural')
    top=P(2.004,0,.804)
    p=P(NOSE,0,NR)
    k='fork'
    joint(k,top,Z,rad(51),'steer','gear')
    joint('wheel_N',p,Y,tau*6,'wheels','gear',parent=k)
    rolling(p,'wheel_N',True,1,(NR,.187))
    oval('Nose collar',P(2.005,0,.952),(.223,.246,.124),'pearl','gear')
    boss('Strut barrel',top+.082*Z,Z,.079,.182,'metal')
    boss('Steering collar',top-Z*.054,Z,.065,.075,'steel',k)
    a=top-Z*.087
    pin('Fork centre',a,top-Z*.016,.04,'chrome',k)
    for j in (-1,1):
        b=a+j*.135*Y
        c=p+j*.135*Y
        pin('Yoke',a,b,.029,'dural',k)
        pin('Fork leg',b,c,.028,'pearl',k)
        pin('Fork brace',b-.095*Z,c-X*.023,.018,'metal',k)
        boss('Fork bolt',c,Y,.037,.055,'steel',k)
    hinge=top+.165*X-.123*Z
    pin('Oleo torque arm',top+.071*X-.042*Z,hinge,.013,'metal',k)
    pin('Oleo link',a+.021*X,hinge,.01,'steel',k)

def interior():
    # Station 111 and 332 partition the 5.61 m cabin from the baggage holds.
    for a,b,w,z,col in [(.48,2.094,.363,1.276,'metal'),(2.227,3.564,.659,1.297,'ash'),
            (3.56,9.173,.849,1.291,'ash'),(9.184,10.94,.499,1.251,'metal')]:
        pad('Floor',P((a+b)*.5,0,z),X,Y,Z,(b-a)*.5,w,.022,col)
    for j,t in SIDES:
        pad('Flight curtain',P(3.528,.574*j,2.049),X,Y,Z,.035,.208,.692,'navy')
        for s in [3.751,4.418,5.11,5.778,6.267,6.827,7.322,8.027,8.997]:
            rail('Frame',[skin(j,s,t,-.051) for t in span(.63,pi*.5,18)],.015,'dural')
        pad('Duct',P(5.565,.679*j,2.646),X,Y,Z,1.949,.091,.074,'pearl')
        for s in [4.044,4.76,5.467,6.179,6.915,7.369]:
            boss('Reading lamp',P(s,.671*j,2.566),Z,.032,.013,'lamp',part=F)
        for a,b in ((.771,1.411),(9.483,10.014)):
            for s in (a,b):
                boss('Tie down',P(s,.341*j,1.306),Z,.039,.019,'metal',part=F)
        pad('Luggage rack',P(10.394,j*.317,1.684),X,Y,Z,.553,.252,.026,'dural')
    for s,w,h,z in [(2.16,.643,.462,1.752),(9.192,.751,.74,2.056),(10.94,.497,.713,2.023)]:
        pad('Bulkhead',P(s,0,z),X,Y,Z,.022,w,h,'dural')
    # Restraint strips on the aft face of the station 332 bulkhead.
    for z in span(1.411,2.591,6):
        pad('Retainer',P(9.228,0,z),X,Y,Z,.016,.684,.075,'seat')
    for y in (-.477,0,.477):
        pin('Restraint',P(9.252,y,1.36),P(9.252,y,2.661),.019,'gold',part=F)
    def seat(s,y,part=F):
        p=P(s,y,1.314)
        pad('Seat cushion',p+.311*Z,X,Y,Z,.224,.18,.053,'seat',part)
        pad('Backrest',p+.648*Z-.187*X,Z-.099*X,Y,X,.322,.184,.051,'seat',part)
        pad('Headrest',p+.964*Z-.222*X,X,Y,Z,.062,.149,.071,'dural',part)
        for f in [-1,1]:
            for l in (-1,1):
                a=p+.151*f*X+l*.147*Y
                pin('Leg',a,a+Z*.302,.016,'steel',part=part)
            pad('Armrest',p+.189*f*Y+.487*Z,X,Y,Z,.159,.016,.022,'metal',part)
    for j,t in SIDES:
        seat(3.066,.397*j,C)
        for y in ([.618,.202] if j>0 else [-.602]):
            for i in range(6):
                seat(3.918+i*.652,y)
        q=P(2.798,j*.399,1.887)
        rail('Yoke',[q+Y*.153*cos(t)+Z*.092*sin(t) for t in span(rad(154),rad(386),20)],.019,'ash',C)
        pin('Control column',P(2.66,j*.399,1.319),q,.027,'metal',part=C)
        pin('Yoke shaft',q,q-.082*Z,.019,'ash',part=C)
        for y in [.189,.504]:
            x=P(2.522,j*y,1.873)
            pad('Primus Apex bezel',x,X,Y,Z,.021,.143,.096,'ash',C)
            pad('PFD',x-X*.024,X,Y,Z,.005,.122,.082,'screen',C)
            pin('Attitude line',x-X*.031-.094*Y,x-X*.031+.094*Y,.003,'teal',part=C)
        pad('Sill',P(2.941,.711*j,1.287),X,Y,Z,.274,.084,.017,'metal',C)
    seat(7.817,-.552)
    pad('Panel top',P(2.446,0,1.994),X,Y,Z,.146,.68,.027,'ash',C)
    pad('Panel',P(2.478,0,1.817),X,Y,Z,.033,.682,.159,'metal',C)
    pad('Overhead',P(2.999,0,2.739),X,Y,Z,.269,.196,.057,'ash',C)
    for i in range(6):
        p=P(3.107,-.146+.058*i,2.672)
        pin('Power lever',p,p+X*.091-Z*.131,.009,'metal',part=C)
        boss('Power knob',p+X*.091-Z*.131,Y,.021,.039,('ash','teal','maple')[i//2],part=C)
    for a,b in [(7.599,9.002),(9.425,10.066),(.737,1.448)]:
        for j in ([1,-1] if a==7.599 else [1]):
            w=.774 if a<9 and a>1 else .586 if a>9 else .297
            pad('Threshold',P((a+b)*.5,j*w,1.278),X,Y,Z,(b-a)/2,.037,.013,'metal')
