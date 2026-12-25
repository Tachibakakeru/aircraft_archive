"""Antonov An-24 derivatives. Stations in metres aft of the nose.
Geometry is original. Sources and approximations in models/blender/README.md.
Run via build_airframe_batch.py in background Blender.
"""
import sys
from functools import lru_cache
from airframe_parts import *
from transport_parts import animate,braked_wheel
from build_an8 import rail,curve,control
from fleet44 import TYPES

ID=sys.argv[sys.argv.index('--')+1]
assert ID in ('an24','an26','an30','an32','an132')
HOT=ID=='an32'
PW=ID=='an132'
HIGH=HOT or PW
SURVEY=ID=='an30'
FREIGHT=ID=='an26' or HIGH
L,B,H=TYPES[ID].size
SIDES=((1,'L'),(-1,'R'))
XAX,YAX,ZAX=(1,0,0),(0,1,0),(0,0,1)
MAIN,TRACK=(10.79 if SURVEY else 10.27),3.95
if PW:MAIN=10.89
NOSE=MAIN-(8.55 if PW else 7.6 if HIGH else 7.7 if SURVEY else 7.65 if FREIGHT else 7.85)
NR=.35
MR=.525 if FREIGHT else .45
N0,N1,NW=NOSE-1.57,NOSE+.393,.464
M0,M1,MW=MAIN-2.808,MAIN+.46,.627
HINGE=2.68
CZ=2.239
SPIN=3.17 if FREIGHT else 3.095
PROP=6.33 if SURVEY else 5.93 if FREIGHT else 5.86
LEAD=8.08 if SURVEY else 8.136 if FREIGHT else 8.035
if HOT:PROP,SPIN,LEAD=5.348,4.207,7.854
if PW:PROP,SPIN,LEAD=5.978,3.614,9.124

def X(s):return L/2-s
def P(s,y,h):return Vector((X(s),y,h))
def link(name,key,a,b,r,mat='steel',part='gear',n=16):
    rod(name,P(*a),P(*b),r,mat,part,key,n)
def bar(name,a,b,u,v,z,h,mat='steel',part='gear',key=None):
    mesh(name,[P(s,y,t) for s in (a,b) for y,t in [(u,z),(v,z),(v,h),(u,h)]],
         grid_faces(2,4),mat,part,key,False)

STATIONS=[
 (0,.018,1.65,1.619,1.684),(.049,.237,1.648,1.513,1.77),
 (.204,.444,1.664,1.359,1.925),(.521,.688,1.695,1.203,2.13),
 (.842,.856,1.779,1.051,2.302),(1.224,1.011,1.866,.933,2.457),
 (1.724,1.112,1.96,.854,2.627),(2.092,1.183,1.998,.83,2.736),
 (2.586,1.265,2.101,.806,3.246),(2.791,1.292,2.139,.802,3.442),
 (3.153,1.331,2.171,.791,3.557),(4.113,1.416,2.205,.789,3.659),
 (5.49,1.45,CZ,.789,3.689),(14.084,1.45,CZ,.789,3.689)]
if PW:
    # An-132D on rollout. No flight-test boom attached to the radome.
    STATIONS=[(0,.021,1.527,1.507,1.548),(.019,.121,1.529,1.41,1.648),
        (.098,.281,1.547,1.296,1.826),(.32,.479,1.588,1.152,2.048),
        (.762,.769,1.685,1.051,2.254),(1.117,.954,1.774,.95,2.404),
        (1.556,1.083,1.882,.87,2.575),(1.932,1.178,1.975,.838,2.789),
        (2.36,1.247,2.076,.822,3.333),(2.593,1.287,2.114,.818,3.483),
        (3.101,1.358,2.175,.805,3.622),(4.279,1.427,2.216,.793,3.686),
        (5.694,1.45,CZ,.789,3.689),(14.084,1.45,CZ,.789,3.689)]
if SURVEY:
    # An-30B side profile. The step is a second, raised flight deck.
    STATIONS=[(0,.014,1.984,1.969,1.999),(.012,.109,1.984,1.87,2.104),
        (.052,.234,1.99,1.718,2.254),(.153,.413,1.995,1.554,2.431),
        (.366,.649,2.002,1.343,2.608),(.731,.867,2.026,1.174,2.79),
        (1.152,1.016,2.055,1.097,2.921),(1.577,1.136,2.098,1.059,3.032),
        (2.051,1.212,2.124,1.009,3.127),(2.312,1.246,2.167,.979,3.19),
        (2.498,1.265,2.18,.948,3.34),(2.886,1.309,2.19,.91,3.749),
        (3.184,1.345,2.193,.872,3.878),(3.632,1.388,2.203,.854,3.906),
        (4.578,1.423,2.225,.811,3.866),(6.467,1.45,CZ,.789,3.69),
        (14.21,1.45,CZ,.789,3.689)]
@lru_cache(None)
def dims(s):return tuple(c.profile(STATIONS,s))
def point(s,t,j,h=0):
    w,z,b,u=dims(s)
    return P(s,j*(w+h)*cos(t),z+((u-z if t>=0 else z-b)+h)*sin(t))
def bottom(s,y):
    w,z,b,_=dims(s)
    return z-(z-b)*math.sqrt(max(0,1-(y/w)**2))
def phi(s,h):
    w,z,b,u=dims(s)
    return math.asin(max(-1,min(1,(h-z)/(u-z if h>=z else z-b))))
def wall(s,h,j,off=0):
    return point(s,phi(s,h),j)+Vector((0,j*off,0))

# The nose and both main struts rotate FORWARD. Use a complete 60 fps
# schedule so the strut brace and wheel centres agree in the GLB and viewer.
# Ease out of the near-straight knee before accelerating. At constant
# strut rate the two arms separate by 4.8 mm between the first two keys.
STROKE=[((12+n)/60,u*u*(3-2*u)) for n in range(37) for u in (n/36,)]
FOLD=[(0,0),*STROKE,(1,1)]
CYCLE=[(0,0),(.16667,1),(.83333,1),(1,0)]
OPEN=[(0,1),(.83333,1),(1,0)]
def wheels(tag,parent,s,y,r,w,off):
    k='wheel_'+tag
    joint(k,P(s,y,r),YAX,tau,'wheels','gear',parent)
    for j,t in SIDES:braked_wheel(t,P(s,y+j*off,r),k,r,w)
    link('Axle',parent,(s,y-off-.028,r),(s,y+off+.028,r),.053)

def floor(s,y):
    return 1.917+.173*y*y

def bay(y,a,b,w,roof,base):
    # Open lower aperture. Small recessed stops seal the gaps around the
    # moving panels but don't pass across the tyre path.
    for j,_ in SIDES:
        strip('Well wall',[[P(s,y+j*w,h) for h in (base(s,w)-(.028 if not y and s>NOSE-.54 else 0),roof)]
              for s in span(a,b,32)],'dusk','gear')
        for s in (a,b):
            strip('Well rib',[[P(s,y+j*u,h) for h in (base(s,u)-(.012 if not y and s==a else 0),roof)] for u in span(0,w,16)],
                  'dusk','gear')
        strip('Shoulder',[[P(s,y+j*u,base(s,u)+.043) for u in (w-(.053 if s< (M0+2.1 if y else NOSE-.582) else .001),w+.019)]
              for s in span(a,b,36)],'graphite','gear')
    for u in (a,b):
        strip('Recess',[[P(s,y+v,base(s,v)+.054) for v in span(-w,w,28)]
              for s in (u-(.011 if u==b else .024),u+.048)],'graphite','gear')
    bar('Well roof',a,b,y-w,y+w,roof,roof+.009,'dusk')

def leaf(k,y,j,a,b,w,base,direction,angle,motion,parent=None,lo=.003):
    edge=w-(.024 if direction>0 else .028 if not y and not FREIGHT else .014)
    f=.035 if direction>0 else -.02
    if PW and not y:
        edge=w-.058
        f=-.082 if a==N0 else -.068
    if direction>0 and parent is None:lo=.023
    axis=(NOSE-.54,N1) if direction>0 else (a,b)
    p,q=[P(s,y+j*w,base(s,w)+f) for s in axis]
    joint(k,p,q-p,rad(angle),'gear','gear',parent,probe=P(a,y,base(a,0)),
          want=(0,0,direction),motion=motion)
    strip('Door',[[P(s,y+u*j,base(s,u)+h) for h,ys in
              [(0,span(lo,edge,13)),(.014,span(edge,lo,13))] for u in ys]
          for s in span(a+.013,b-((.089 if SURVEY else .046) if b==N1 else .013),16)],'alloy','gear',k,True,True)
    if PW and not y:
        # Two hinge straps per leaf. The moving eye turns about a pin
        # carried on the fixed outer rim. Both ends of each strap meet
        # physical geometry, including in the gear-down pose.
        unit=(q-p).normalized()
        for u in (.194,.785):
            v=a+u*(b-a)
            axis_pt=p.lerp(q,u)
            pin_end=axis_pt+unit*.057
            rod('Spindle',axis_pt-unit*.061,pin_end,.011,'chrome','gear')
            for t in (-1,1):
                a0=axis_pt+unit*(.049*t)
                out=P(v+.049*t,j*(w+.034),base(v+.049*t,w+.034)+.028)
                rod('Hinge foot',a0,out,.014,'steel','gear')
            outward=Vector((0,j,0))
            normal=unit.cross(outward)
            strip('Pivot eye',[[axis_pt+unit*h+(outward*cos(phi)+normal*sin(phi))*r
                  for phi in span(0,tau,19)[:-1]] for h,r in ((-.028,.012),(-.028,.019),
                  (.028,.019),(.028,.012),(-.028,.012))],'steel','gear',k,True)
            for t in (-1,1):
                end=P(v+.014*t,j*(edge-.047),base(v+.014*t,edge-.047)+.007)
                root=axis_pt+unit*(t*.014)
                rod('Strap',root+(end-root).normalized()*.016,end,.011,'chrome','gear',k)
        # Recessed liner masks the hinge slot when closed.
        strip('Bay lip',[[P(v,j*x,base(v,x)+.026) for x in (w-.088,w+.016)] for v in span(a,b+.025 if a==N0 else b,41)],
              'steel','gear')

def nose():
    s=NOSE
    bay(0,N0,N1,NW,1.928,bottom)
    for j,t in SIDES:
        if PW:
            # On the rollout photographs two short outward-facing panels
            # remain exposed next to the strut, the long pair is shut.
            leaf('nose_door_'+t+'0',0,j,N0,s-.484,NW,bottom,-1,96,CYCLE)
            leaf('nose_door_'+t+'2',0,j,s-.459,N1,NW,bottom,-1,119,OPEN)
            strip('Joint lip',[[P(v,j*u,bottom(v,u)+e) for u in span(.002,NW-.064,25)]
                  for v,e in [(s-.538,.011),(s-.53,.022),(s-.421,.022)]],
                  'steel','gear','nose_door_'+t+'0')
            continue
        # An-26 forward pair opens outward, middle and aft pairs inward.
        # The smaller An-24 bay has just front and rear pairs.
        m=s-.54
        n=s-.212 if FREIGHT else m
        leaf('nose_door_'+t+'0',0,j,N0,m if FREIGHT else n,NW,bottom,-1,94,CYCLE)
        if FREIGHT:leaf('nose_door_'+t+'1',0,j,m,n,NW,bottom,1,88,CYCLE)
        leaf('nose_door_'+t+'2',0,j,n,N1,NW,bottom,1,88,OPEN)
        start=m if FREIGHT else n
        strip('Rim',[[P(a,j*u,bottom(a,u)-.022) for u in (NW-.071,NW+.012)]
              for a in span(start+.009,N1,27)],'graphite','gear')
        # Overlap is carried below the inward moving panel.
        strip('Cross joint',[[P(v,j*u,bottom(v,u)-.027) for u in span(.001,NW-.045,21)]
              for v in (start-.034,start+.066)],'steel','gear','nose_door_'+t+'0')
        if FREIGHT:
            strip('Cross joint',[[P(v,j*u,bottom(v,u)-.025) for u in span(.072,NW-.081,21)]
                  for v in (n-.049,n+.044)],'steel','gear','nose_door_'+t+'1')
    h=1.495
    k='gear_N'
    joint(k,P(s,0,h),YAX,rad(-90),'gear','gear',motion=FOLD)
    neck=.276 if SURVEY else .409
    if SURVEY:
        for side,_ in SIDES:
            bar('Bearing bracket',s-.067,s+.067,side*.246,side*.272,1.496,1.93,'steel')
    link('Trunnion',None,(s,-neck,h),(s,neck,h),.044 if SURVEY else .063)
    for j,_ in SIDES:
        link('Yoke',k,(s,j*(.195 if SURVEY else .253),h),(s-.061,j*.044,1.208),.039,'alloy')
        link('Actuator',k,(s+.049,j*.147,h),(s+.124,j*.097,1.055),.024)
        link('Taxi lamp',k,(s+.026,j*.113,1.179),(s-.084,j*.113,1.179),.063,'ink')
        link('Lens',k,(s-.084,j*.113,1.179),(s-.096,j*.113,1.179),.054,'lamp')
    link('Barrel',k,(s,0,h),(s,0,.948),.082,'alloy',n=24)
    for z in (.931,1.204,1.388):link('Collar',k,(s,0,z),(s,0,z+.034),.095)
    link('Ram',k,(s,0,.957),(s,0,.741),.052,'chrome',n=24)
    joint('steer',P(s,0,.741),ZAX,rad(45),'steer','gear',k)
    link('Fork','steer',(s,0,.752),(s,0,.317),.047,'steel',n=24)
    rail('Scissors',[P(s,0,.726),P(s+.148,0,.578),P(s+.024,0,.451)],.02,'silver','gear','steer')
    wheels('N','steer',s,0,NR,.25,.211 if PW else .226)

def brace(j,tag,y):
    # Solve two equal rigid links in the nacelle plane. The upper link pivots
    # on the well, the lower is parented to the strut, not a stretching rod.
    upper=Vector((1.104,2.956))
    low=Vector((0,1.198))
    length=(upper-low).length*.5007
    def plan(t):
        a=pi/2*t
        b=Vector(((HINGE-low.y)*sin(a),HINGE-(HINGE-low.y)*cos(a)))
        d=b-upper
        knee=(b+upper)*.5+Vector((d.y,-d.x))*math.sqrt(length**2/d.length_squared-.25)
        return knee,b
    elbow=plan(0)[0]
    def pos(v):return P(MAIN-v.x,y+j*.184,v.y)
    for i,node in enumerate((upper,low)):
        points=[]
        for time,t in STROKE:
            k,b=plan(t)
            delta=(k-(upper if not i else b))
            u=elbow-node
            ang=math.atan2(u.y*delta.x-u.x*delta.y,u.dot(delta))
            if i:ang+=pi/2*t
            while points and ang-points[-1][1]>pi:ang-=tau
            while points and ang-points[-1][1]<-pi:ang+=tau
            points.append((time,ang))
        key='brace_'+tag+str(i)
        joint(key,pos(node),YAX,1,'gear','gear',None if not i else 'gear_'+tag,
              motion=[(0,0),*points,(1,points[-1][1])])
        rod('Link',pos(node),pos(elbow),.028,'alloy','gear',key)
        a=pos(node)
        rod('Clevis',a-Vector((0,.048,0)),a+Vector((0,.048,0)),.046,'steel','gear',key)
    rod('Knee',pos(elbow)-Vector((0,.042,0)),pos(elbow)+Vector((0,.042,0)),.043,'chrome','gear','brace_'+tag+'0')
    rod('Lug',pos(low),P(MAIN,y,low.y),.047,'steel','gear','gear_'+tag)
    rod('Brace clevis',pos(upper),P(MAIN-upper.x,y+j*MW,upper.y),.053,'steel','gear')

def main(j,tag):
    s,y,h=MAIN,TRACK*j,HINGE
    bay(y,M0,M1,MW,3.284,floor)
    for t,suffix in SIDES:
        k='well_door_'+tag+suffix
        # The little spring-loaded cut-outs at the aft edge sit open
        # around the deployed drag brace. The long leaves close again.
        leaf(k,y,t,M0,s-.597,MW,floor,-1,92,CYCLE)
        strip('Door shoulder',[[P(v,y+t*u,floor(v,u)+q) for q,us in
             ((0,span(.338,MW-.014,8)),(.014,span(MW-.014,.338,8))) for u in us]
             for v in (s-.59,s-.191)],'alloy','gear',k,True,True)
        leaf('tab_door_'+tag+suffix,y,t,s-.592,s-.186,.332,floor,-1,77,[(0,1),(.15,1),(.2,0),(1,0)],k)
    k='aft_door_'+tag
    joint(k,P(M1-.046,y,2.012),YAX,rad(-87),'gear','gear',motion=OPEN)
    strip('Rear leaf',[[P(v,y+u,floor(v,u)+q) for q,us in
            ((0,span(-MW+.034,MW-.034,24)),(.014,span(MW-.016,-MW+.016,24))) for u in us]
          for v in (s-.173,M1-.068)],'alloy','gear',k,True,True)
    k='gear_'+tag
    joint(k,P(s,y,h),YAX,rad(-90),'gear','gear',motion=FOLD)
    link('Trunnion',None,(s,y-MW,h),(s,y+MW,h),.078)
    link('Barrel',k,(s,y,h),(s,y,1.14),.092,'alloy',n=26)
    for side,_ in SIDES:
        link('Yoke',k,(s,y+side*.299,h),(s,y+side*.026,2.268),.042,'alloy')
    for z in (1.14,1.286,1.816,2.365):
        link('Collar',k,(s,y,z),(s,y,z+.038),.122)
    link('Ram',k,(s,y,1.156),(s,y,MR),.052,'chrome',n=28)
    rail('Scissors',[P(s+.03,y,1.18),P(s+.227,y,.922),P(s+.058,y,MR+.163)],.021,'steel','gear',k)
    brace(j,tag,y)
    wheels(tag,k,s,y,MR,.39 if HOT else .4 if FREIGHT else .3,.309 if FREIGHT else .259)

# The forward fuselage is related. From the wing trailing edge aft, the
# passenger tailcone and the freight opening have separate sections.
R0,R1=16.18,19.33
TILT=math.atan2(1.54,3.15)
RAMP=math.hypot(1.54,3.15)
def sill(s):return 1.47+(s-R0)*1.54/3.15
if FREIGHT:
    STATIONS+=[(15.17,1.45,CZ,.84,3.689),(R0,1.45,2.32,1.136,3.689),
               (17.91,1.402,2.699,2.121,3.689),(R1,1.241,3.019,2.996,3.689),
               (20.46,.981,3.204,3.015,3.709),(21.695,.664,3.374,3.059,3.832),
               (22.84,.36,3.644,3.337,3.973),(23.877 if PW else 23.54,.18,3.866,3.677,4.031),
               (L,.027,3.963,3.91,3.996)]
else:
    STATIONS+=[(15.25,1.45,CZ,.823,3.689),(16.33,1.437,2.296,.907,3.689),
               (17.78,1.395,2.39,1.099,3.689),(19,1.312,2.525,1.366,3.689),
               (20.241,1.12,2.688,1.72,3.701),(21.462,.809,2.911,2.116,3.705),
               (22.51,.496,3.141,2.571,3.711),(23.237,.201,3.376,3.111,3.67),
               (L,.029,3.522,3.481,3.566)]

def line(s):
    if SURVEY:return 1.918+.015*max(0,s-13)+.049*max(0,s-17)
    if HOT:return 1.778+.006*s+max(0,s-14.87)*.19
    if FREIGHT:return 1.791+.0011*s+max(0,s-14.86)*.208
    return 2.312-.043*max(0,2.91-s)+max(0,s-19.37)*.06

def band(a,b,j,k=None):
    if b<=a:return
    if SURVEY:return survey_paint(a,b,j,k)
    if PW:return
    if HOT:
        for lo,hi in ((.075,.132),(.22,.538)):
            def row(s):
                f=curve([(1.446,.418),(3.4,.943),(5.3,1),(14.68,1),(16.18,.03)],s)
                return [wall(s,line(s)+h*f,j,.014) for h in span(lo,hi,8)]
            strip('Highland stripe',[row(s) for s in span(a,b,max(9,math.ceil((b-a)*17)))],
                  'blade','fuselage',k)
        return
    for u,v in ([(-.031,.031)] if FREIGHT else [(-.374,-.173),(.162,.39)]):
        def row(s):
            f=min(1,(22.02-s)*.58) if not FREIGHT else 1
            return [wall(s,min(line(s)+z*f,2.609 if k=='baggage' else 8),j,.012) for z in span(u,v,5)]
        strip('Coach line',[row(s) for s in span(a,b,max(9,math.ceil((b-a)*15)))],'azure','fuselage',k)

def circle(s,z,j,k=None,r=.18):
    for f,g,mat,h in ((1.09,1,'chrome',.014),(1,.93,'gasket',.02),(.932,.001,'port',.024)):
        strip('Cabin light',[[wall(s+d*r*cos(t),z+d*r*sin(t),j,h) for t in span(0,tau,35)[:-1]]
             for d in span(f,g,3)],mat,'fuselage',k,True)
    if k:
        strip('Interior window',[[wall(s+d*r*cos(t),z+d*r*sin(t),j,-.052) for t in span(0,tau,33)[:-1]]
             for d in [1,.003]],'port','fuselage',k,True)

def doors(j):
    if PW:
        if j>0:yield (4.254,.741,1.47,1.41,'crew','crew_door')
        else:yield (4.395,.735,1.47,1.41,'entry','cabin_doors')
    elif SURVEY:
        if j>0:yield (16.011,.766,1.504,1.404,'entry','cabin_doors')
        else:yield (4.942,.838,1.486,1.31,'service','service_door')
    elif FREIGHT:
        if j<0:yield (4.169,.6,1.47,1.4,'entry','cabin_doors')
    else:
        if j>0:
            yield (15.94,.746,1.48,1.419,'entry','cabin_doors')
            yield (4.47,1.014,1.481,1.144,'baggage','cargo_fwd')
        else:yield (17.171,.784,1.492,1.328,'hold','cargo_aft')

def hatch(a,w,z,h,k,ch,j):
    b=a+w
    p=k+'_lug'
    top=z+h
    offset=.184 if FREIGHT else (.235 if k=='baggage' else .258)
    slide(p,ch,'fuselage',(0,-j*offset,0),motion=[(0,0),(.24,1),(1,1)])
    pin=wall(b-.083,z+.604,j,-.516 if not FREIGHT else -.184)
    joint(k,pin,ZAX,rad(-j*(119 if FREIGHT else 109)),ch,'fuselage',p,motion=[(0,0),(.24,0),(1,1)])
    for height in (z+.319,top-.338):
        link('Hinge',p,(b-.083,pin.y,height-.092),(b-.083,pin.y,height+.092),.019,'chrome','fuselage')
        rod('Door lug',P(b-.083,pin.y,height),wall(b-.14,height,j,-.017),.017,'steel','fuselage',k)
    for s in (a,b):
        strip('Door jamb',[[wall(s,t,j,o) for o in (0,-.064)] for t in span(z,top,23)],'dusk','fuselage')
    for t in (z,top):
        strip('Door sill',[[wall(s,t,j,o) for o in (0,-.071)] for s in span(a,b,12)],'steel','fuselage')
    strip('Plug door',[[wall(s,t,j,o) for o,ts in [(0,span(z+.014,top-.014,24)),(-.041,span(top-.014,z+.014,24))]
             for t in ts] for s in span(a+.013,b-.013,14)],'white','fuselage',k,True,True)
    strip('Lower trim',[[wall(s,t,j,.006) for t in span(z+.014,line(s)-(.02 if FREIGHT else .37),6)]
          for s in span(a+.015,b-.015,12)],'alloy','fuselage',k)
    band(a+.015,b-.015,j,k)
    if k=='baggage':
        # The high stripe continues on the fixed skin above the hatch.
        strip('Header paint',[[wall(s,t,j,.012) for t in span(top+.002,line(s)+.39,7)]
              for s in span(a,b,18)],'azure','fuselage')
    if PW:
        circle((a+b)/2,1.979,j,k,r=.081)
        for side in (a+.049,b-.049):
            strip('Door surround',[[wall(s,t,j,.025) for s in (side-.022,side+.022)] for t in span(z+.031,top-.031,24)],
                  'gold','fuselage',k)
        for side in (z+.056,top-.056):
            strip('Door surround',[[wall(s,t,j,.025) for s in span(a+.032,b-.032,13)]
                   for t in (side-.022,side+.022)],'gold','fuselage',k)
    elif HOT:circle((a+b)/2,2.179,j,k,r=.119)
    elif FREIGHT:circle((a+b)/2,2.555,j,k,r=.05)
    for off in (.03,-.073):
        rod('Handle',wall(a+.103,z+.526,j,off),wall(a+.277,z+.526,j,off),.014,'chrome','fuselage',k)

def shell(j):
    apertures=list(doors(j))
    cuts={0,.846,N0,N1,1.47,3.488,14.11,L}
    if SURVEY:cuts.update((.012,.052,.153,.366,.731,2.16,21.801))
    if FREIGHT:cuts.update((R0-.042,R0,R1))
    else:cuts.update((19.57,21.491))
    for a,width,*_ in apertures:cuts.update([a,a+width])
    cuts=sorted(cuts)
    for a,b in zip(cuts,cuts[1:]):
        door=next((p for p in apertures if a==p[0]),None)
        def row(s,lo=None,hi=None,off=0):
            w,z,bh,_=dims(s)
            minimum=-math.acos((NW+(.023 if off else 0))/w) if N0<=a<N1 else -pi/2
            if FREIGHT and R0-.042<=a<R1:minimum=-math.acos(1.221/w)
            l=minimum if lo is None else phi(s,lo)
            h=pi/2 if hi is None else phi(s,hi)
            return [point(s,t,j,off) for t in span(l,h,52 if lo is None and hi is None else 24)]
        ss=span(a,b,max(7,math.ceil((b-a)/.064)))
        for lo,hi in ([(None,door[2]),(door[2]+door[3],None)] if door else [(None,None)]):
            strip('Pressure shell',[row(s,lo,hi) for s in ss],'white','fuselage')
        if a>=(2.16 if SURVEY else .846) and b<=(R0 if FREIGHT else 19.57):
            strip('Lower skin',[row(s,hi=door[2] if door else line(s)-(.02 if FREIGHT else .37),off=.005)
                  for s in ss],'alloy','fuselage')
    pos=2.168 if SURVEY else .862 if not FREIGHT else 1.445
    for d0 in sorted(apertures):
        band(pos,d0[0],j)
        hatch(*d0,j)
        pos=d0[0]+d0[1]
    band(pos,R0 if FREIGHT else 21.624,j)
    if SURVEY:return survey_ports(j)
    if FREIGHT:
        # Continue the cheatline over the rising lower aft fuselage.
        def lower(s):
            h=line(R0)+(s-R0)*.365
            return math.asin(max(-1,min(1,(h-dims(s)[1])/(dims(s)[3]-dims(s)[1])))) if h>=dims(s)[1] else phi(s,h)
        def trim(s):
            end=max(-math.acos(1.221/dims(s)[0]) if s<R1 else -pi/2,lower(s))
            return [point(s,end+r,j,.009) for r in span(-.015,.015,5)]
        if not HIGH:strip('Tail stripe',[trim(s) for s in span(R0,20.413,78)],'azure','fuselage')
        strip('Lower aft skin',[[point(s,t,j,.005) for t in span(-math.acos(1.221/dims(s)[0]),lower(s)-.01,18)]
                for s in span(R0,R1-.003,49)],'alloy','fuselage')
        if PW:return prototype_markings(j)
        # Four cargo-bay ports per side. Different escape frames. The navigator
        # has a projecting blister to port, the radio operator a small window.
        windows=([7.569,11.81,13.803,15.587] if HOT else [7.19,9.679,13.256,15.223])
        for s in windows:circle(s,2.11,j,r=.18)
        escape=windows[0 if j>0 else 1]
        if HOT and j>0:
            # A 700 mm navigator blister and a tapered afterbody.
            strip('Blister',[[wall(s,2.227+r*sin(t),j,r*cos(t)+.001)
                    for t in span(-pi/2,pi/2,40)] for s,r in
                   [(3.098,.012),(3.151,.182),(3.241,.282),(3.35,.334),(3.448,.35),(3.56,.345)]],
                  'port','windshield')
            strip('Blister tail',[[wall(s,2.227+r*sin(t),j,r*cos(t))
                    for t in span(-pi/2,pi/2,40)] for s,r in
                   [(3.558,.345),(3.711,.307),(3.847,.235),(4.026,.132),(4.14,.009)]],
                  'steel','windshield')
        elif j<0:circle(3.66,2.187,-1,r=.157)
        else:oval('Blister',wall(3.641,2.364,j,-.044),(.343,.297,.418),'glass','windshield')
    else:
        windows=[6.247+i*.903 for i in range(11)]
        for s in windows:circle(s,line(s),j,r=.151)
        escape=windows[2 if j<0 else 7]
    for z in [2.114 if FREIGHT else 2.31]:
        rail('Escape frame',[wall(escape+.266*math.copysign(abs(cos(t))**.39,cos(t)),
                z+.305*math.copysign(abs(sin(t))**.39,sin(t)),j,.018)
                for t in span(0,tau,63)],.009,'steel')
    for s in (3.989,5.658,8.11,11.359,15.773,20.227,22.913):
        rail('Station seam',[point(s,t,j,.0068) for t in span(-1.568,1.566,54)],.0028,'silver')

def survey_paint(a,b,j,k):
    for lo,hi in ((-.12,.103),(.162,.222)):
        def row(s):
            f=curve([(2.168,.108),(4.48,.94),(6.012,1),(17.91,.96),(21.624,.021)],s)
            return [wall(s,line(s)+f*q,j,.011) for q in span(lo,hi,6)]
        strip('Survey stripe',[row(s) for s in span(a,b,max(7,math.ceil((b-a)*16)))],
              'blade','fuselage',k)

def survey_ports(j):
    for s in ([4.098,9.416,14.338] if j>0 else [4.307,7.128,9.505,14.531]):
        circle(s,2.296,j,r=.155)
    # The low port hatch outline does not imply a large freight door.
    if j>0:
        rail('Escape seal',[wall(2.799+.443*math.copysign(abs(cos(t))**.24,cos(t)),
              1.536+.238*math.copysign(abs(sin(t))**.24,sin(t)),j,.017)
              for t in span(0,tau,61)],.012,'graphite')
    for s in (2.154,3.93,6.611,8.199,11.581,15.594,18.82,20.929):
        rail('Station seam',[point(s,t,j,.007) for t in span(-1.567 if s>N1 else -.987,1.562,53)],.0029,'silver')

def survey_deck():
    for s in [0,L]:
        strip('End cap',[[point(s,t,1),point(s,t,-1)] for t in span(-pi/2,pi/2,39)],'white','fuselage')
    # Rings about the navigator's round sight. The extreme front glass
    # crosses the centreline, unlike the rectangular side lights.
    def front(u,v,r):
        f=math.hypot(u,v)
        t=math.atan2(v,abs(u))
        s=1.82*f*f
        return point(s,t,1 if u>=0 else -1,r*min(f*2,1))+Vector((min(.92*s,r*(1-f)),0,0))
    for y,z,w,h,m in [(0,.071,.175,.105,'port'),(0,-.263,.202,.165,'glass')]:
        # Slightly domed sight glass, with a silver retaining ring.
        for outer,inner,off,color in ((1.07,1,.007,'chrome'),(1,.924,.012,'gasket'),(.929,.003,.016,m)):
            strip('Sight',[[front(y+w*f*cos(a),z+h*f*sin(a),off+.015*(1-f)) for a in span(0,tau,47)[:-1]]
                  for f in span(outer,inner,10)],color,'windshield',None,True)
    pane('Crown',front,[(-.179,.567),(.179,.567),(.231,.718),(-.231,.718)],'windshield')
    pane('Chin',front,[(-.114,-.604),(.114,-.604),(.136,-.456),(-.136,-.456)],'windshield')
    for j,_ in SIDES:
        for quad in [
          [(.023,.243),(.171,.185),(.338,.31),(.182,.463),(.023,.509)],
          [(.197,.148),(.25,.016),(.475,.018),(.371,.279)],
          [(.276,-.028),(.256,-.214),(.186,-.402),(.345,-.33),(.477,-.047)],
          [(.241,.489),(.413,.338),(.552,.238),(.639,.34),(.404,.618),(.279,.671)]]:
            pane('Navigator',lambda x,z,h:front(x*j,z,h),quad,'windshield',color='port',off=.02)
        # Side frames pick up the rings and run back to the nose splice.
        for q in [
          [(.461,.069),(.851,.046),(.886,.447),(.541,.481)],
          [(.514,-.423),(.875,-.416),(.843,-.015),(.453,-.001)],
          [(.598,-.95),(.964,-.92),(.89,-.478),(.542,-.493)],
          [(.932,.042),(1.435,.025),(1.484,.457),(.972,.455)],
          [(.968,-.405),(1.465,-.404),(1.438,-.036),(.926,-.018)],
          [(1.072,-.91),(1.522,-.894),(1.475,-.47),(.988,-.467)],
          [(1.532,.025),(2.067,.015),(2.056,.463),(1.575,.454)],
          [(1.559,-.394),(2.063,-.39),(2.064,-.039),(1.539,-.035)],
          [(1.632,-.872),(2.041,-.821),(2.061,-.458),(1.571,-.459)]]:
            pane('Navigator side',lambda s,t,h:point(s,t,j,h),q,'windshield',radius=.207,color='port')
        strip('Glare shield',[[point(s,t,j,.012) for t in span(curve([(1.134,1.531),(1.44,.853),
              (2.075,.567),(3.302,.65),(4.181,.647)],s),
              curve([(1.134,1.566),(2.293,1.567),(2.447,1.241),(2.762,.812),(3.16,.64),(4.181,.646)],s),22)]
              for s in span(1.134,3.143,52)],
              'slate','cockpit')
        for q in [[(2.407,1.551),(2.512,1.17),(2.938,1.217),(2.912,1.551)],
                  [(2.522,1.142),(2.738,.852),(3.061,.968),(2.962,1.191)],
                  [(2.793,.831),(3.202,.688),(3.066,.936)],
                  [(3.127,.94),(3.263,.684),(3.666,.649),(3.515,.951)],
                  [(3.579,.961),(3.749,.655),(4.198,.672),(4.013,.974)],
                  [(3.082,1.221),(3.222,1.037),(3.515,1.075),(3.458,1.34)]]:
            pane('Raised flight deck',lambda s,t,h:point(s,t,j,h),q,'windshield',off=.02)
        rail('Wiper',[point(s,1.259+.161*(s-2.5),j,.039) for s in span(2.552,2.893,11)],
              .009,'ink','windshield')
        link('Pitot',None,(2.542,j*1.076,1.378),(2.045,j*1.333,1.497),.019,'steel','cockpit')
        oval('Pilot seat',P(3.54,.539*j,2.87),(.201,.223,.233),'dusk','cockpit')
        for n in range(8):
            y=j*(.127+.167*(n%4))
            h=2.983+.145*(n//4)
            link('Dial',None,(2.918,y,h),(2.941,y,h),.067,'ink','cockpit')
            link('Face',None,(2.941,y,h),(2.95,y,h),.052,'glass','cockpit')
    bar('Flight deck',2.513,4.101,-.752,.752,2.455,2.498,'slate','cockpit')
    bar('Panel',2.699,2.919,-.722,.722,2.859,3.214,'gasket','cockpit')
    oval('Navigator seat',P(1.419,0,1.975),(.263,.29,.289),'slate','cockpit')
    for s in (4.082,6.934,15.395):
        rail('Whip',[P(s,0,dims(s)[3]-.028),P(s+.096,0,dims(s)[3]+.247)],.016,'steel')
    # Shallow centreline fairing ahead of the nose doors.
    strip('Chin fairing',[[P(s,.349*r*cos(t),z-.171*r*sin(t)) for t in span(-pi/4,5*pi/4,35)]
          for s,r,z in ((.482,.09,1.34),(.66,.72,1.216),(.876,1,1.125),
                        (1.198,.897,1.069),(1.467,.238,1.081))],'alloy','fuselage',None,True,True)

def cameras():
    # Clear apertures (1986 aerial survey manual, table 2). Three
    # down-looking stations, then symmetric port/starboard obliques.
    # Centres and carriage strokes estimated from the An-30B silhouette.
    for i,(s,y,l,w) in enumerate([(9.806,0,.81,.785),(10.992,0,.37,.39),
                (12.016,0,.39,.39),(14.848,.666,.28,.28),(14.848,-.666,.28,.28)],1):
        c0=rad(28 if y>0 else -28 if y<0 else 0)
        h0=bottom(s,y)-(.136 if y else .108)
        a,b=l/2,w/2
        def lens(u,v,h):
            return P(s+u,y+v*cos(c0)-h*sin(c0),h0+v*sin(c0)+h*cos(c0))
        def slab(name,u,v,p,q,lo,hi,m,key=None):
            mesh(name,[lens(x,dz,h) for x in (u,v) for dz,h in ((p,lo),(q,lo),(q,hi),(p,hi))],
                 grid_faces(2,4),m,'fuselage',key,False)
        # Recess the glass above the tracks. Leave the entire clear
        # aperture free of surrounding fairing and of the open shutter.
        slab('Optical flat',-a,a,-b,b,.046,.052,'port')
        k='shutter_'+str(i)
        travel=l+.114
        slide(k,'photo_ports','fuselage',(travel,0,0))
        slab('Light shield',-a-.023,a+.023,-b-.022,b+.022,-.018,.002,'alloy',k)
        for j,_ in SIDES:
            u=a*j
            slab('Window frame',u-.032 if j<0 else u,u if j<0 else u+.032,-b,b,.019,.199,'steel')
            slab('Window frame',-a-.032,a+.032,b*j,b*j+.041*j,.019,.239,'steel')
            slab('Slide track',-a-travel-.052,a+.057,(b+.04)*j,(b+.063)*j,-.029,.024,'chrome')
            slab('Runner',-a-.013,a+.014,j*(b+.017),j*(b+.032),-.024,-.006,'graphite',k)
            slab('Skid',-a-.012,a+.012,j*(b-.015),j*(b-.035),-.029,-.016,'steel',k)
            strip('Camera cheek',[[lens(u,j*v,h) for v,h in ((b+.056,.008),(b+.065,-.015),
                  (b+.122,.027),(b+.171,.151),(b+.18,.402),(b+.063,.392))]
                  for u in (-a-travel-.034,a+.056)],'alloy','fuselage',None,True,True)
        for u,v in ((-a-travel-.045,-a-.027),(a+.03,a+.072)):
            slab('Shutter well',u,v,-b-.058,b+.058,.017,.28,'alloy')
        for radius,r,m,h in [(1,.913,'steel',.026),(.913,.878,'chrome',.024),
                       (.879,.647,'ink',.023),(.65,.601,'warm',.02),(.602,.001,'glass',.018)]:
            strip('Optical group',[[lens(u*cos(t),u*sin(t),h+.009*f*f)
                  for t in span(0,tau,45)[:-1]] for f in span(radius,r,4) for u in [.919*f*min(a,b)]],
                  m,'fuselage',None,True)
        rod('Camera pedestal',lens(0,0,.168),lens(0,0,.718),.182,'dusk','fuselage',None,n=34)
        rod('Camera barrel',P(s,y,1.443),P(s,y,2.061),min(.253,b),'steel','fuselage',None,n=36)
    for s in [8.076,15.503]:
        for j,_ in SIDES:
            oval('Operator seat',P(s,.721*j,1.829),(.231,.207,.093),'slate','fuselage')
            bar('Seat base',s-.126,s+.108,j*.725-.094,j*.725+.094,1.438,1.82,'steel','fuselage')
    for s in (9.806,14.848):
        for a,b,m in ((.184,.165,'steel'),(.165,.001,'glass')):
            strip('Sky port',[[P(s+r*cos(t),r*sin(t),dims(s+r*cos(t))[3]+.01-.33*(r*sin(t))**2)
                  for t in span(0,tau,47)[:-1]] for r in span(a,b,6)],m,'fuselage',None,True)


def transport_glazing(j):
    # An-32. Front glazing over a shallow dark glare shield, the
    # angular last side window and the small roof lights above.
    strip('Anti glare',[[point(s,t,j,.011) for t in span(curve([(1.05,1.35),(1.368,.931),
          (1.943,.722),(2.653,.603),(3.557,.497)],s),curve([(1.05,1.562),(2.073,1.569),
          (2.285,.898),(2.579,.721),(3.522,.493)],s),19)]
          for s in span(1.059,3.505,50)],'gasket','cockpit')
    for quad in [[(2.125,1.551),(2.159,1.169),(2.63,1.21),(2.627,1.551)],
                 [(2.196,1.141),(2.348,.787),(2.774,.93),(2.662,1.185)],
                 [(2.414,.767),(2.961,.53),(2.845,.894),(2.794,.899)],
                 [(2.901,.902),(3.019,.507),(3.512,.443),(3.312,.864)],
                 [(3.383,.881),(3.611,.442),(4.087,.437),(3.831,.856)],
                 [(2.827,1.199),(2.988,1.027),(3.277,1.094),(3.13,1.382)]]:
        pane('Windshield',lambda s,t,h:point(s,t,j,h),quad,'windshield',radius=.116,off=.019)
    rail('Radome seam',[point(1.081,t,j,.008) for t in span(-1.563,1.563,44)],.009,'steel','cockpit')
    for t in (.998,1.326):
        rail('Wiper',[point(s,t+.133*(s-2.267),j,.036) for s in span(2.247,2.606,9)],.009,'ink','windshield')

def prototype_glazing(j):
    for quad in [[(1.981,1.536),(2.074,.914),(2.544,1.016),(2.433,1.54)],
                 [(2.134,.876),(2.877,.569),(2.626,.977),(2.569,.974)],
                 [(2.723,.958),(2.971,.549),(3.536,.488),(3.268,.918)]]:
        pane('Flight deck glass',lambda s,t,h:point(s,t,j,h),quad,'windshield',
              radius=.109,off=.021)
        c0=sum((Vector(x) for x in quad),Vector((0,0)))/len(quad)
        # Unpainted wide metal reveal.
        q=[c0.lerp(Vector(p),1.042) for p in quad]
        for a,b in zip(q,q[1:]+q[:1]):
            rail('Seal',[point(*a.lerp(b,f),j,.014) for f in span(0,1,16)],.012,'steel','windshield')
    rail('Radome seam',[point(1.126,t,j,.009) for t in span(-.977,1.566,45)],.006,'chrome','cockpit')
    for t in (-.442,.062,.569,1.118):
        rail('Diverter',[point(s,t,j,.011) for s in span(.152,1.109,32)],.006,'silver','cockpit')
    link('Pitot',None,(2.652,j*.982,2.727),(2.536,j*1.246,2.801),.022,'steel','cockpit')
    link('Probe',None,(2.536,j*1.246,2.801),(2.214,j*1.246,2.801),.014,'steel','cockpit')
    rail('Wiper',[point(s,.989+.068*(s-2.08),j,.049) for s in span(2.106,2.491,11)],
          .011,'graphite','windshield')
    oval('Beacon',wall(.986,1.534,j,.012),(.041,.041,.042),'amber','cockpit')

def prototype_markings(j):
    # The white rollout aircraft has no row of passenger windows or
    # a navigator blister. Service markings are painted onto the loft.
    def panel(s1,s2,z1,z2,m):
        strip('Test livery',[[wall(s,z,j,.013) for z in span(z1,z2,12)]
              for s in span(s1,s2,12)],m,'fuselage')
    panel(5.367,5.927,2.704,2.892,'blue')
    panel(5.367,5.927,2.519,2.703,'gold')
    panel(5.97,6.524,2.519,2.892,'green')
    for i in range(26):
        strip('Prop arc warning',[[point(s,t,j,.016) for s in (6.748,6.776)]
             for t in span(-.696+.076*i,-.637+.076*i,5)],'red','fuselage')
    for s in (3.954,7.115,11.213,16.124,20.429):
        rail('Station seam',[point(s,t,j,.008) for t in span(-1.563,1.561,75)],.003,'silver')
    for z in (2.166,2.257):
        panel(5.422,5.725,z,z+.041,'blue')
        panel(6.171,6.396,z,z+.033,'slate')
    for x in (5.792,5.837,5.882,5.927):panel(x,x+.027,2.094,2.284,'steel')
    # The prototype carries a small black title just below the windshield.
    glyphs={'A':'09 40 89 76 16','N':'09 00 89 80','T':'00 80 40 49',
            'O':'10 70 81 88 79 19 08 01 10','V':'00 49 80','-':'24 64',
            '1':'12 40 49','3':'00 70 81 83 64 34 64 86 88 79 09',
            '2':'01 20 60 82 83 09 89','D':'09 00 60 82 87 69 09'}
    for i,ch in enumerate('ANTONOV-132D'):
        def dot(c):
            return wall(2.951+j*((i-5.928)*.123+.011*int(c[0])),2.474-.013*int(c[1]),j,.021)
        pts=[dot(c) for c in glyphs[ch].split()]
        for a,b in zip(pts,pts[1:]):
            rod('Title',a,b,.008,'ink','fuselage',None,7)
    for s in (13.208,15.273):circle(s,2.265,j,r=.159)
    for s in (15.274,):
        rail('Escape frame',[wall(s+.307*math.copysign(abs(cos(t))**.39,cos(t)),
                2.265+.391*math.copysign(abs(sin(t))**.39,sin(t)),j,.014)
                for t in span(0,tau,63)],.012,'gold')
    for z in [5.138,6.073,7.355]:
        s=22.456+.154*(z-4.177)
        oval('Tail hinge cover',P(s-.091,j*.097,z),(.083,.048,.046),'alloy','vstab')

def cockpit():
    if SURVEY:return survey_deck()
    for s in [0,L]:
        strip('End cap',[[point(s,t,1),point(s,t,-1)] for t in span(-pi/2,pi/2,39)],'white','fuselage')
    for j,_ in SIDES:
        if PW:prototype_glazing(j)
        elif HOT:transport_glazing(j)
        else:
            strip('Anti glare',[[point(s,t,j,.013) for t in span(curve([(.003,.07),(.476,.158),
                   (1.461,.326),(2.031,.665),(2.326,1.254)],s),1.568,28)]
                for s in span(.003,2.319,39)],'slate','cockpit')
            rail('Radome seam',[point(.844,t,j,.008) for t in span(-1.567,1.567,44)],.008,'steel','cockpit')
            for points in [[(2.114,1.548),(2.171,1.148),(2.635,1.2),(2.634,1.549)],
                           [(2.185,1.126),(2.349,.806),(2.77,.941),(2.657,1.182)],
                           [(2.381,.782),(2.919,.548),(2.802,.915),(2.769,.936)],
                           [(2.837,.925),(2.961,.53),(3.474,.478),(3.265,.895)],
                           [(3.326,.893),(3.547,.484),(4.013,.472),(3.809,.878)],
                           [(2.731,1.25),(2.891,.986),(3.156,1.064),(3.061,1.426)]]:
                pane('Windshield',lambda s,t,h:point(s,t,j,h),points,'windshield',radius=.116,off=.019)
            for t in (.982,1.318):
                rail('Wiper',[point(s,t+.133*(s-2.267),j,.034) for s in span(2.248,2.608,9)],.008,'ink','windshield')
        if not PW:link('Pitot',None,(2.976,j*1.223,2.487),(2.608,j*1.483,2.558),.018,'steel','cockpit')
        oval('Pilot seat',P(3.45,.538*j,2.336),(.201,.228,.261),'dusk','cockpit')
        for n in range(8):
            y=j*(.136+.169*(n%4))
            z=2.544+(n//4)*.153
            link('Dial',None,(2.748,y,z),(2.792,y,z),.072,'ink','cockpit')
            link('Face',None,(2.792,y,z),(2.8,y,z),.059,'glass','cockpit')
    bar('Flight deck',2.131,4.114,-.853,.853,1.949,1.986,'slate','cockpit')
    bar('Panel',2.486,2.75,-.822,.822,2.428,2.791,'gasket','cockpit')
    for s in (4.131,6.751,13.112):
        rail('Whip',[P(s,0,dims(s)[3]-.034),P(s+.096,0,dims(s)[3]+.279)],.015,'steel')

def interior():
    end=R0-.093 if FREIGHT else 18.726
    def row(s):
        return [wall(s,t,j,-.055) for j,t in ((-1,1.391),(1,1.391),(1,1.441),(-1,1.441))]
    strip('Cabin floor',[row(s) for s in span(3.99,end,54)],'dusk','fuselage',None,True,True)
    # Partition aft of the flight deck. The entrance opens behind this
    # frame, leaving a central door and a step up to the pilots' floor.
    s=4.119
    for j,_ in SIDES:
        strip('Bulkhead',[[point(s,t,j,-.036),P(s,0,point(s,t,j,-.036).z)]
             for t in span(phi(s,1.416),1.567,45)],'alloy','fuselage')
        bar('Door post',s+.004,s+.048,j*.361-.023,j*.361+.023,1.445,3.137,'steel','fuselage')
        for h in (1.676,2.053,2.978):
            bar('Door hinge',s+.023,s+.064,j*.361-.018,j*.361+.018,h,h+.069,'chrome','fuselage')
        if not PW and (j>0 or not FREIGHT):bar('Cabinet',s+.014,s+.052,j*.777-.179,j*.777+.179,2.071,2.814,'silver','fuselage')
    bar('Partition door',s+.002,s+.014,-.334,.334,1.448,3.078,'slate','fuselage')
    bar('Header',s+.013,s+.043,-.374,.374,3.076,3.127,'steel','fuselage')
    bar('Lever',s+.014,s+.063,.166,.291,2.224,2.255,'chrome','fuselage')
    bar('Partition glass',s+.014,s+.022,-.194,.194,2.537,2.876,'port','fuselage')
    for s in span(6.846 if SURVEY else 6.28 if PW else 5.64,15.57,12):
        for side,_ in SIDES:
            rail('Frame',[point(s,u,side,-.08) for u in span(-.548,1.54,24)],.027,'chrome')
    bar('Ceiling light',4.825,15.513,-.064,.064,3.449,3.466,'lamp','fuselage')
    if SURVEY:return cameras()
    if FREIGHT:
        for y in (-.924,-.689,-.112,.112,.689,.924):
            bar('Freight rail',5.136,end,y-.028,y+.028,1.442,1.456,'chrome','fuselage')
        return
    for j,_ in SIDES:
        for s in (6.714,7.617,8.52,9.423,10.326,11.229,12.132,13.035,13.938,14.841):
            for y in (.481, .925):
                u=y*j
                bar('Seat base',s-.205,s+.126,u-.133,u+.133,1.436,1.841,'steel','fuselage')
                oval('Cushion',P(s-.088,u,1.857),(.267,.214,.099),'slate','fuselage')
                oval('Backrest',P(s+.139,u,2.101),(.083,.208,.318),'azure','fuselage')

def loading():
    # One ramp, two mutually exclusive paths. Positive is a ground ramp.
    # Negative unseats the panel, levels it and rolls it under the belly.
    ch='cargo_aft'
    slide('trolley',ch,'fuselage',(3.777,0,0),motion=[(-1,1),(-.499,0),(0,0),(1,0)])
    slide('jack',ch,'fuselage',(0,0,-.928),'trolley',[(-1,1),(-.5,1),(-.281,.075),(0,0),(1,0)])
    p=P(R0,0,1.47)
    full=TILT+math.asin(1.464/RAMP)
    joint('ramp',p,YAX,-full,ch,'fuselage','jack',
             motion=[(-1,TILT/full),(-.282,TILT/full),(0,0),(1,1)])
    def deck(u,y,h):
        return P(R0+u*cos(TILT)-h*sin(TILT),y,1.47+u*sin(TILT)+h*cos(TILT))
    # Fixed centre runner with a contoured belly mounting. A separate
    # pair of guide rails flanks the aperture. Only the back sections
    # follow the ramp down when the side locks are released (fig. 2.3).
    strip('Track mount',[[P(s,y,h) for y,h in ((-.062,.726),(.062,.726),
             (.049,bottom(s,.049)+.007),(-.049,bottom(s,.049)+.007))]
             for s in span(R0-4.048,R0-.059,53)],'alloy','fuselage',None,True,True)
    bar('Centre rail',R0-4.03,R0-.064,-.076,.076,.702,.732,'steel','fuselage')
    link('Track roller','trolley',(R0-.112,-.057,.647),(R0-.112,.057,.647),.054,'chrome','fuselage')
    link('Roller axle','trolley',(R0-.112,-.102,.647),(R0-.112,.102,.647),.016,'steel','fuselage')
    joint('guide',p,YAX,-full,ch,'fuselage',motion=[(-1,0),(0,0),(1,1)])
    for j,_ in SIDES:
        # Forward fairing shaped to the lower fuselage.
        def forward(s):
            f=.03+.97*math.sqrt(max(0,1-((s-(R0-1.629))/1.626)**2))
            return [P(s,j*(1.053+f*.177*cos(t)),bottom(s,1.053+f*.177*cos(t))+.01-f*.121*sin(t))
                    for t in span(0,pi,18)]
        strip('Guide fairing',[forward(s) for s in span(R0-3.247,R0-.014,52)],'alloy','fuselage')
        link('Ramp pin','jack',(R0,j*1.062,1.47),(R0,j*1.168,1.47),.011,'steel','fuselage')
        strip('Ramp cheek',[[point(s,-math.acos(1.221/dims(s)[0]),j),
               P(s,1.259*j,sill(s)-.135),P(s,1.209*j,sill(s)-.152)]
               for s in span(R0,R1,49)],'alloy','fuselage',None,True,True)
        rail('Guide',[deck(u,1.191*j,-.073) for u in span(.07,RAMP-.358,12)],.012,'steel','fuselage','guide')
        # Pair of anti-vortex strakes blending into the rail fairings.
        def vent(s):
            w=dims(s)[0]
            f=math.sqrt(max(0,1-((s-19.24)/3.08)**2))
            y=min(1.238,w*.998)
            top=bottom(s,y)+.039
            z=min(sill(s)-.125,bottom(s,y))
            h=min(z,top-.018)-(.759 if HIGH else .267)*f
            return [P(s,j*v,b) for v,b in ((y-.016,top),(y+.016,top),
                    (y+.066+f*.041,h+.007),(y+.068+f*.041,h),(y+.058+f*.041,h+.009))]
        strip('Tail strake',[vent(s) for s in span(R0+.019,22.273,72)],'alloy','fuselage',None,True,True)
        # Bearings at the leading edge on the travelling cross-head.
        link('Knuckle','ramp',(R0,j*1.093,1.47),(R0,j*1.137,1.47),.023,'chrome','fuselage')
        rod('Knuckle arm',p+Vector((0,1.111*j,0)),deck(.107,j*1.111,-.036),.014,'steel','fuselage','ramp')
        rod('Guide nose',deck(.005,1.191*j,-.011),deck(.083,1.191*j,-.073),.012,'alloy','fuselage','guide')
        bar('Runner shoe',R0-.127,R0-.085,.086*j-.009,.086*j+.009,.548,.66,'steel','fuselage','trolley')
        bar('Hook',R0-.104,R0-.013,.09*j-.01,.09*j+.01,.528,.551,'steel','fuselage','trolley')
    link('Tow rod','jack',(R0,1.083,1.47),(R0,-1.083,1.47),.01,'steel','fuselage')
    bar('Tow yoke',R0-.022,R0+.014,-.078,.078,1.454,1.475,'steel','fuselage','jack')
    strip('Ramp board',[[deck(u,y,h) for y,h in
          ((-1.174,0),(1.174,0),(1.174,-thick),(0,-thick*(1.25 if u<RAMP-.1 else 1)),(-1.174,-thick))]
          for u,thick in ((.028,.028),(.137,.097),(.336,.158),(RAMP-.497,.157),
                          (RAMP-.094,.031),(RAMP-.034,.022))],'steel','fuselage','ramp',True,True)
    for j,_ in SIDES:
        for v in (.179,.696,.943):
            strip('Wear strip',[[deck(u,j*v+w,h) for w,h in [(-.037,.003),(.037,.003),(.037,.012),(-.037,.012)]]
               for u in (.064,RAMP-.162)],'chrome','fuselage','ramp',True,True)
        for u in span(.388,RAMP-.634,12):
            rod('Ramp rib',deck(u,.027*j,-.204),deck(u,j*1.143,-.168),.013,'alloy','fuselage','ramp')
    # Closed outer panel tapers to the loading wedge and rounds into
    # the sill at the forward end. Keep the wheel paths on the inside.
    strip('Ramp shell',[[deck(u,1.174*sin(t),-(edge+curve_height*cos(t)**2))
               for t in span(-pi/2,pi/2,37)]
               for u,edge,curve_height in [(.029,.028,.006),(.132,.096,.043),(.335,.157,.102),
                 (.794,.157,.122),(RAMP-.634,.157,.079),(RAMP-.493,.154,.062),
                 (RAMP-.091,.031,.011),(RAMP-.034,.022,0)]],'alloy','fuselage','ramp')
    # The hinge barrels sit in a recess behind the floor edge.
    for t in (R0-.042,R1):
        h=sill(t)
        edge=1.221
        strip('Threshold',[[P(t,y,h),P(t,y,bottom(t,y))] for y in span(-edge,edge,57)],
              'dusk','fuselage')

def power(j,tag):
    s,y,z=PROP,j*TRACK,SPIN
    if HIGH:
        from antonov_power import installation
        return installation(j,tag,s,y,z,PW,M0,M1,MW,floor)
    k='prop_'+tag
    centre=P(s,y,z)
    spin(k,centre,(-1,0,0),243,'engine')
    spinner=[(-.551,.004),(-.486,.107),(-.299,.21),(-.084,.278),(.174,.303),(.282,.3)]
    for a,b,mat in ((-.551,-.39,'chrome'),(-.39,.17,'azure' if FREIGHT else 'alloy'),(.173,.282,'steel')):
        strip('AV hub',[[P(s+u,y+r*cos(t),z+r*sin(t)) for t in span(0,tau,39)[:-1]]
              for u in span(a,b,12) for r in [curve(spinner,u)]],mat,'engine',k,True,True)
    for i in range(4):
        a=rad(i*90+7+j*11)
        axis=Vector((0,cos(a),sin(a)))
        key=k+'_'+str(i)
        joint(key,centre,axis,rad(-58),'pitch','engine',k)
        rod('Blade cuff',centre+axis*.245,centre+axis*.439,.077,'chrome','engine',key,n=21)
        def row(r):
            beta=rad(curve([(.331,48),(.809,32),(1.319,21),(1.95,13)],r))
            chord=curve([(.326,.069),(.581,.116),(1.033,.138),(1.476,.132),(1.848,.092),(1.931,.05),(1.95,.001)],r)
            def v(t):
                q=chord*cos(t)
                w=chord*.148*sin(t)
                u=q*cos(beta)-w*sin(beta)
                return P(s+q*sin(beta)+w*cos(beta),y+r*axis.y-u*axis.z,z+r*axis.z+u*axis.y)
            return [v(t) for t in span(0,tau,17)[:-1]]
        for a,b,mat,n in ((.342,.485,'steel',6),(.485,1.825,'blade',27),(1.825,1.95,'gold',10)):
            strip('AV blade',[row(r) for r in span(a,b,n)],mat,'engine',key,True,True)
    # The nacelle bottom runs continuously around an open gear well, all
    # the way from the cooler scoop to the tapered aft exhaust fairing.
    sections=[(s+.317,.329,z-.347,z+.35),(s+.447,.484,z-.554,z+.485),
              (s+.77,.612,z-.861,z+.598),(s+1.24,.733,1.946,3.789),
              (M0,.782,1.917,3.812),(8.45,.797,1.917,3.812),
              (9.785,.806,1.917,3.664),(M1,.792,1.917,3.562),
              (11.397,.751,2.056,3.525),(12.242,.588,2.197,3.412),
              (13.015,.339,2.493,3.126),(13.342,.11,2.704,2.933)]
    def cow(v,t,h=0):
        w,lo,hi=c.profile(sections,v)
        # Use a shallow, nearly flat oval bottom at the gear doors.
        zz=(lo+hi)/2
        u=math.copysign(abs(cos(t))**.828,cos(t))
        l=math.copysign(abs(sin(t))**(.141 if sin(t)<0 else .839),sin(t))
        return P(v,y+u*(w+h),zz+l*((hi-lo)*.5+h))
    a,b=s+.595,s+1.35
    for u,v in ((s+.317,a),(b,M0),(M1,13.342)):
        strip('Nacelle',[[cow(x,t if t<pi else t-tau) for t in span(0,tau,58)[:-1]]
              for x in span(u,v,32)],'alloy','engine',None,True,u==s+.317)
    for sign,_ in SIDES:
        def crown(x):
            w,lo,hi=c.profile(sections,x)
            end=math.acos((MW/w)**(1/.828))
            return [P(x,y+sign*MW,floor(x,MW))]+[cow(x,t if sign>0 else (pi-t if t>=0 else -pi-t))
                      for t in span(-end,pi/2,36)]
        strip('Nacelle',[crown(x) for x in span(M0,M1,36)],'alloy','engine')
        for x in (M0,M1):
            strip('Lip',[[crown(x)[1]+Vector((0,-sign*u,.004)),P(x,y+sign*(MW-u),floor(x,MW-u))]
                  for u in span(0,MW,21)],'alloy','engine')
    strip('Aft plug',[[cow(13.342,t),cow(13.342,-t)] for t in span(.002,pi-.002,31)],'steel','engine')
    strip('Lower case',[[cow(v,t) for t in span(-pi-.118,.118,38)]
                         for v in span(a,b,16)],'alloy','engine')
    key='hood_'+tag
    p,q=(P(v,y-j*.759,z-.044) for v in (a,b))
    joint(key,p,q-p,rad(107),'engine_access','engine',probe=cow((a+b)*.5,pi/2),want=ZAX)
    strip('Cowl',[[cow(x,t,h) for h,ts in ((0,span(.149,pi-.149,35)),(-.021,span(pi-.149,.149,35)))
             for t in ts] for x in span(a+.016,b-.018,16)],'white' if not FREIGHT else 'alloy','engine',key,True,True)
    for n in (.08,.733):
        rod('Cowl pin',p.lerp(q,n),p.lerp(q,n+.139),.028,'steel','engine',key)
        rod('Cowl lug',p.lerp(q,n),cow(a+(b-a)*n,.278 if j<0 else pi-.278),.017,'steel','engine',key)
    for u in (.513,.544):
        strip('Case trim',[[cow(s+v,t,.008) for t in span(-pi,pi,56)[:-1]]
              for v in (u,u+.019)],'chrome','engine',None,True)
    for u,v,r,mat in ((.317,.677,.253,'steel'),(.678,.976,.342,'chrome'),(.976,1.405,.389,'dusk')):
        link('Reducer',None,(s+u,y,z),(s+v,y,z),r,mat,'engine',32)
    for u in span(.703,1.272,6):
        link('Flange',None,(s+u,y,z),(s+u+.032,y,z),.408,'steel','engine',31)
    for yy in (-.246,-.136,-.027,.118,.234):
        rail('Oil line',[P(a+.064,y+yy,z+.31),P(a+.145,y+yy,z+.451),
             P(b-.155,y+yy-.037,z+.478),P(b-.094,y+yy-.049,z+.332)],.016,'warm','engine')
    for r,mat,off in ((1,'steel',.453),(.829,'ink',.427),(.681,'dark',.413)):
        oval('Oil cooler',P(s+off,y,z-.508),(.061,r*.284,r*.14),mat,'engine')
    for v in (s+.543,s+1.452 if SURVEY else 7.318,8.15,10.061,11.174,12.721):
        rail('Cowl seam',[cow(v,t,.004) for t in span(-.52,pi+.52,47)],.006,'steel','engine')
    # The oval turbine exhaust exits on the outboard shoulder.
    def pipe(u,r,t):
        return P((9.221 if SURVEY else 8.701)+.927*u+r*.585*cos(t),y+j*(.578+.529*u-.82*r*cos(t)),
                 2.843-u*.344+r*.745*sin(t))
    strip('Exhaust',[[pipe(u,r,t) for t in span(0,tau,43)[:-1]] for u,r in
             ((0,.212),(.514,.269),(.904,.259),(1,.246),(1,.225),(.771,.224),(.459,.215))],
          'steel','engine',None,True)
    strip('Jet core',[[pipe(.842,r,t) for t in span(0,tau,43)[:-1]] for r in (.001,.226)],'dark','engine',None,True)
    if (FREIGHT or SURVEY) and j<0:
        # RU19A auxiliary turbojet is housed in the starboard nacelle only.
        for v in (11.58,11.68,11.78,11.88,11.98):
            rail('Auxiliary inlet',[cow(v,t,.014) for t in span(pi-.131,pi+.229,9)],.029,'graphite','engine')
        link('Auxiliary pipe',None,(12.981,y,2.827),(13.439,y,2.827),.224,'steel','engine',38)
        link('Auxiliary core',None,(13.435,y,2.827),(13.447,y,2.827),.194,'ink','engine',38)

class Wing(d.Surface):
    def point(self,u,f,where=0.,lift=0.):
        p=super().point(u,f,where,lift)
        p.z+=math.tan(rad(3))*(self.te(u)-self.le(u))*(.25-f)
        return p

def response(key,up,down,side=1):
    # Positive channel means the left wing goes up, right goes down.
    d.RIG[key]['motion']=[(-1,-(down/up if side>0 else 1)),(0,0),(1,1 if side>0 else down/up)]

def slat(w,j,tag,n,a,b):
    """A forward camber droop with a slot and two track shoes."""
    key='slat_'+tag+str(n)
    p,q=[w.point(y,.184,0,-.571) for y in (a,b)]
    joint(key,p,q-p,rad(17),'slats','wing',probe=w.point(a,.002),want=(0,0,-1))
    w.solid('Slat nose',span(a,b,34),.0002,.115,'alloy','wing',key,32)
    for y in (a+.507,b-.493):
        # Segmented rub strips on the slat. The fixed edge ends at
        # f=.120 so the strips follow the panel when the slot opens.
        rail('Slat join',[w.point(y,u,1,.004) for u in span(.004,.101,15)],.004,'steel','wing',key)
        rod('Slat shoe',w.point(y,.094,0,-.015),w.point(y,.086,0,-.068),.009,'steel','wing',key)
    if not n:oval('Landing light',w.point(6.876,.007,-1,.011),(.047,.211,.073),'lamp','wing',key)

def flap_panel(w,tag,name,key,a,b,f):
    if not HIGH:
        w.solid('Single slot' if name=='root' else 'Flap',span(a,b,36 if name!='root' else 19),
                 f,1,'control','wing',key,nf=22)
        return
    # Third element (second on the fixed-axis inboard flap).
    w.solid('Flap panel',span(a,b,31),f,.909,'control','wing',key,nf=21)
    p,q=[w.point(y,.912,0,-.092) for y in (a,b)]
    tip=name+'_tip_'+tag
    joint(tip,p,q-p,rad(12),'flaps','wing',key,probe=w.point(a,.998),want=(0,0,-1))
    w.solid('Trailing flap',span(a,b,29),.913,1,'alloy','wing',tip,nf=15)

def wing(j,t):
    half=14.6
    lead=LEAD
    tip=11.084 if PW else 9.9972
    def le(y):return lead+(tip-lead)*max(0,y-4.7)/9.9
    def te(y):return lead+3.5+(tip+1.1042-lead-3.5)*max(0,y-4.7)/9.9
    def height(y):return 3.572-math.tan(rad(2))*max(0,y-9.35)
    w=Wing(le,te,height,lambda y:.18-.005*y,YAX,ZAX,j)
    for u,v,end in ((.003,1.554,1),(1.554,3.018,.683),(3.018,4.856,1),
                    (4.856,9.35,.724),(9.35,14.473,.711)):
        w.solid('Main wing box',span(u,v,24),.12 if HIGH and u>=4.856 else .001,end,'white','wing',nf=41)
    if HIGH:
        for a,b in ((4.856,4.863),(9.364,9.375),(14.422,14.473)):
            w.solid('Slat rib',span(a,b,6),.0002,.12,'white','wing',nf=17)
        slat(w,j,t,0,4.901,9.316)
        slat(w,j,t,1,9.396,14.372)
    a,b=1.567,3.003
    # The lower lip retracts into a pocket below the fixed upper edge.
    strip('Upper cove',[[w.point(y,f,1,h) for h,fs in ((0,span(.683,.749,10)),(-.012,span(.749,.683,10))) for f in fs]
          for y in span(1.554,3.018,22)],'white','wing',None,True,True)
    k='root_flap_'+t
    p,q=(w.point(y,.766,0,-.141) for y in (a,b))
    joint(k,p,q-p,rad(38),'flaps','wing',probe=w.point(a,.986),want=(0,0,-1))
    flap_panel(w,t,'root',k,a,b,.753)
    k='lip_'+t
    p,q=(w.point(y,.69,-1) for y in (a,b))
    joint(k,p,q-p,rad(43),'flaps','wing',probe=w.point(a,.746,-1),want=ZAX,
          motion=[(0,0),(15/38,1),(1,1)])
    strip('Slot seal',[[w.point(y,f,-1,h) for f,h in ((.694,0),(.74,0),(.74,.015),(.694,.015))]
            for y in span(a,b,15)],'alloy','wing',k,True,True)
    # On this type the central flap is single-slot. Only the outboard
    # section travels aft on twin rails, with a separate forward vane.
    a,b=4.873,9.334
    for name,f,g,r,deg in [('vane',.727,.818,.425,17),('flap',.821,1,.806,38)]:
        k=name+'_'+t
        p,q=(w.point(y,f+.011,0,-r) for y in (a,b))
        joint(k,p,q-p,rad(deg),'flaps','wing',probe=w.point(a,g),want=(0,0,-1))
        if name=='flap':flap_panel(w,t,name,k,a,b,f)
        else:w.solid('Vane',span(a,b,36),f,g,'control','wing',k,nf=21)
        for y in (5.719,8.498):
            rod('Carriage',w.point(y-.066,f+.027,-1,.012),
                w.point(y-.066,f+.044,0,-.287 if name=='flap' else -.246),.015,'chrome','wing',k)
    for y in (5.719,8.498):
        rail('Flap rail',[w.point(y,f,0,h) for f,h in ((.606,-.118),(.724,-.234),(.908,-.342),(.985,-.498))],
              .018,'steel','wing')
    for y in (1.896,2.694,5.719,8.498):
        strip('Flap fairing',[[w.point(y+.052*cos(v),f,0,h+.061*r*sin(v)) for v in span(0,tau,25)[:-1]]
               for f,h,r in [(.438,-.128,.12),(.571,-.219,1),(.639,-.261,.866),(.678,-.298,.13)]],
               'alloy','wing',None,True,True)
    for i,(u,v) in enumerate(((9.372,11.894),(11.912,14.431))):
        name='aileron_'+t+str(i)
        # Rounded leading edge rotates about its centre without a slot
        # through the wing when the aileron returns to neutral.
        p,q=(w.point(y,.75) for y in (u,v))
        joint(name,p,q-p,rad(24),'ailerons','wing',probe=w.point(u,1),want=(0,0,j))
        def edge(y):
            r=(w.point(y,.75,1)-w.point(y,.75)).length
            return [w.point(y,.75-.0365*cos(q),0,r*sin(q)) for q in span(-pi/2,pi/2,22)]
        strip('Aileron nose',[edge(y) for y in span(u,v,28)],'control','wing',name)
        if j>0 and not i:
            l,r=10.717,11.617
            for a,b,f in ((u,l,1),(l,r,.917),(r,v,1)):
                w.solid('Control skin',span(a,b,14),.75,f,'control','wing',name,nf=17)
            p,q=(w.point(y,.932) for y in (l,r))
            joint(name+'_tab',p,q-p,rad(7),'roll_trim','wing',name,probe=w.point(l,1),want=ZAX)
            w.solid('Balance tab',span(l+.027,r-.027,11),.932,1,'steel','wing',name+'_tab',nf=9)
        else:w.solid('Control skin',span(u,v,28),.75,1,'control','wing',name,nf=20)
        response(name,24,16,j)
    for y in (4.71,9.35,11.903):
        rail('Wing seam',[w.point(y,f,1,.004) for f in span(.129 if HIGH else .023,.673,24)],.005,'silver','wing')
    strip('Tip',[[P(tip+.5578-r*cos(q),j*(half-u),height(half)+.027*cos(q)+h*sin(q))
          for q in span(0,tau,48)[:-1]] for u,r,h in ((.155,.557,.074),(.079,.53,.061),(.022,.436,.036),(0,.233,.008))],
          'alloy','wingtip',None,True,True)
    oval('Nav light',P(tip+.1918,j*14.519,height(half)+.044),(.143,.067,.051),'red' if j>0 else 'green','wingtip')
    if not HIGH:oval('Landing light',w.point(6.876,.006,-1,.011),(.047,.211,.073),'lamp','wing')

def tail():
    half=5.0675 if FREIGHT else 4.545
    level=3.608 if FREIGHT else 3.312
    root=19.742 if PW else 19.36 if FREIGHT else 19.488
    for j,tag in SIDES:
        w=d.Surface(lambda y:root+.46*y,lambda y:(23.438 if PW else 22.934)-.024*y,
           lambda y:level+.1584*y,lambda y:.132-.0071*y,YAX,ZAX,j)
        if HOT:
            w.solid('Stabilizer',span(.014,.931,15),0,.656,'white','hstab',nf=39)
            w.solid('Stabilizer',span(.931,half-.132,39),.069,.656,'white','hstab',nf=39)
            w.solid('Fixed slot',span(.931,half-.132,39),0,.052,'alloy','hstab',nf=22)
            for u in (.964,2.104,3.524,half-.151):
                rod('Slot bridge',w.point(u,.04),w.point(u,.109),.021,'steel','hstab')
        else:w.solid('Stabilizer',span(.014,half-.132,39),0,.656,'white','hstab',nf=39)
        w.solid('Root fairing',span(.012,.853,12),.654,1,'white','hstab',nf=18)
        k='elevator_'+tag
        control(w,k,'elevators','hstab',.898,half-.154,.689,25,1,(1.215,half-.917,'trim'),25)
        response(k,25,20)
        response(k+'_tab',25,15)
        z=w.height(half)
        v=w.le(half-.132)
        c0=(w.te(half)-v)*.501
        strip('Tail end',[[P(v+c0-c0*r*cos(q),j*(half-dy),z+h*sin(q)) for q in span(0,tau,37)[:-1]]
              for dy,r,h in ((.139,.993,.074),(.073,.944,.064),(.024,.821,.037),(0,.521,.011))],
              'alloy','hstab',None,True,True)
    if PW:
        contour=[(3.501,15.936),(3.706,16.291),(4.444,19.637),
                 (4.822,19.971),(8.432,21.819),(8.721,22.039),(H,22.234)]
    elif FREIGHT:
        contour=[(3.498,14.948),(3.681,15.115),(4.621,18.769),(4.795,19.213),(5.003,19.382),
                 (8.122,20.951),(8.5,21.242),(H,21.562)]
    else:
        contour=[(3.492,15.25),(3.717,15.638),(4.382,19.346),(4.622,19.754),(4.809,19.895),
                 (8.041,21.33),(8.251,21.564),(H,21.915)]
    low=4.177 if FREIGHT else 3.958
    def hinge(z):return (22.456 if PW else 22.019 if FREIGHT else 22.409)+.154*(z-low)
    def rear(z):return (23.569 if HOT else 23.958 if PW else 23.71 if FREIGHT else 23.5)-.035*(z-low)
    def radius(z):return .193-.022*(z-3.51)
    def skin(z,t,j,h=0):
        le=curve(contour,z)
        w=radius(z)*min(1,t*2.67)*(.453+.547*max(0,sin(t))**.566)
        return P(le+(hinge(z)-le-.024)*(.5-.5*cos(t)),j*(w+h),z)
    strip('Fin',[[skin(z,t,j) for j,ts in ((1,span(0,pi,38)),(-1,span(pi,0,38)[:-1])) for t in ts]
          for z in sorted(set(span(contour[0][0],H,101)+[p[0] for p in contour]))],
          'white','vstab',None,True,True)
    a,b=(P(hinge(z),0,z) for z in (low,H-.011))
    joint('rudder',a,b-a,rad(25),'rudder','vstab')
    rod('Rudder spar',a,b,.015,'graphite','vstab')
    def vane(u,v,f,g,k):
        strip('Rudder tab' if k!='rudder' else 'Rudder',[[P(hinge(z)+(rear(z)-hinge(z))*t,
              j*radius(z)*(.445-.365*t),z) for j,ts in ((1,[f,g]),(-1,[g,f])) for t in ts]
              for z in span(u,v,25)],'control','vstab',k,True,True)
    for u,v,g in ((low+.019,low+.623,1),(low+.623,low+2.01,.71),(low+2.01,H-.029,1)):
        vane(u,v,.091,g,'rudder')
    a,b=[P(hinge(z)+.751*(rear(z)-hinge(z)),0,z) for z in (low+.642,low+1.987)]
    joint('rudder_tab',a,b-a,rad(19),'yaw_trim','vstab','rudder')
    vane(low+.646,low+1.984,.752,1,'rudder_tab')
    for j,_ in SIDES:
        if HIGH:
            if HOT:
                for u,v,z,r,m in ((1.559,2.621,H-2.023,H-1.457,'vermilion'),(.487,2.642,H-.477,H-.318,'blade')):
                    strip('Fin flag',[[skin(h,t,j,.008) for t in span(u,v,17)] for h in span(z,r,17)],
                          m,'vstab')
            continue
        strip('Fin emblem',[[P(hinge(z)+t*(rear(z)-hinge(z)),j*(radius(z)*(.445-.365*t)+.006),z)
              for t in span(.047,.99,18)] for z in span(H-2.29,H-1.687,15)],'vermilion','vstab','rudder')
        if SURVEY:
            for lo,hi,m in ((4.82,H-.259,'slate'),(H-1.386,H-.79,'vermilion')):
                h=.017 if m=='vermilion' else .008
                strip('Tail flash',[[skin(z,t,j,h) for t in span(.046,2.466,18)]
                      for z in span(lo,hi,41)],m,'vstab')
        elif not FREIGHT:
            for u,v in ((.881,1.249),(1.366,1.926)):
                strip('Fin stripe',[[skin(z,t,j,.011) for t in span(u,v,16)] for z in span(4.566,7.891,44)],
                      'azure','vstab')
    # Original ventral strake under the tailcone.
    if not FREIGHT:
        foil('Ventral strake',[(P(20.413,0,2.606),2.095),(P(19.343,0,1.819),2.635),
                               (P(17.447,0,1.132),2.075),(P(17.343,0,.86),.722)],(-1,0,0),YAX,'steel','vstab',tc=.043)

def registration(j):
    if PW:return
    # Individual vector strokes keep the period registration on the curved skin.
    shapes={'C':[(.98,.86),(.82,1),(.18,1),(0,.87),(0,.13),(.18,0),(.82,0),(.98,.14)],
            'P':[(0,0),(0,1),(.8,1),(1,.872),(1,.596),(.8,.47),(0,.47)],
            '-':[(.16,.5),(.84,.5)],'1':[(.22,.75),(.58,1),(.58,0)],
            '3':[(0,.88),(.182,1),(.82,1),(1,.87),(1,.61),(.78,.514),(.26,.514),(.78,.514),(1,.4),(1,.12),(.82,0),(.17,0),(0,.12)],
            '6':[(1,.857),(.84,1),(.17,1),(0,.86),(0,.13),(.164,0),(.804,0),(1,.14),(1,.4),(.806,.55),(.22,.55),(0,.4)]}
    shapes.update({
      '2':[(0,.838),(.169,1),(.829,1),(1,.84),(1,.664),(0,.07),(0,0),(1,0)],
      '5':[(1,1),(0,1),(0,.58),(.84,.58),(1,.429),(1,.13),(.83,0),(.172,0),(0,.15)],
      '7':[(0,1),(1,1),(.29,0)],
      '9':[(.115,.145),(.251,0),(.846,0),(1,.186),(1,.86),(.839,1),(.18,1),(0,.835),(0,.595),(.155,.454),(.86,.454),(1,.595)]})
    shapes.update({
       '0':[(.19,0),(.81,0),(1,.19),(1,.81),(.81,1),(.19,1),(0,.81),(0,.19),(.19,0)],
       '4':[(.81,0),(.81,1),(0,.321),(1,.321)],
       '8':[(.5,.528),(.841,.54),(.985,.668),(.985,.849),(.826,1),(.174,1),(.015,.849),
            (.015,.668),(.159,.54),(.841,.47),(1,.336),(1,.16),(.813,0),(.187,0),(0,.16),(0,.336),(.159,.47),(.5,.528)]})
    # Hand-drawn period Cyrillic titles, projected below the coach line.
    shapes.update({
        'А':[(0,0),(.45,1),(.56,1),(1,0),(.84,.34),(.154,.34)],
        'Э':[(.019,.817),(.253,1),(.755,1),(.99,.757),(.99,.259),(.764,0),(.214,0),(0,.16)],
        'Р':shapes['P'],'О':shapes['0'],
        'Ф':[(.5,0),(.5,1),(.5,.84),(.198,.84),(0,.687),(0,.321),(.17,.181),(.79,.181),
             (1,.325),(1,.686),(.799,.84),(.5,.84)],
        'Л':[(0,0),(.112,.04),(.237,.972),(.973,.972),(.973,0)],
        'Т':[(0,1),(1,1),(.5,1),(.5,0)]})
    for i,glyph in enumerate('АЭРОФЛОТ'):
        lines=list(zip(shapes[glyph],shapes[glyph][1:]))
        if glyph=='Э':lines.append(((.32,.5),(1,.5)))
        for (u,v),(x,y) in lines:
            def dot(a,h):
                if SURVEY:return wall(3.204+j*((i-3.808)*.217+.136*a+.034*h),2.258+.158*h,j,.024)
                if HOT:return wall(6.787+j*((i-3.777)*.399+.277*a+.067*h),1.247+.336*h,j,.023)
                s=(6.286 if FREIGHT else 6.998)+j*((i-3.762)*.318+.169*a+.029*h)
                return wall(s,(1.459 if FREIGHT else 1.674)+.187*h,j,.018)
            rod('Title',dot(u,v),dot(x,y),.02 if HOT else .009,'ink','fuselage',None,7)
    if SURVEY or HIGH:return  # registration hidden on the photographed side
    center=15.164 if FREIGHT else 18.67
    width=.455 if FREIGHT else .343
    for i,glyph in enumerate('CCCP-27205' if FREIGHT else '46815'):
        for (u,v),(x,y) in zip(shapes[glyph],shapes[glyph][1:]):
            ds,dz=j*(x-u)*width*.694,(y-v)*.33
            norm=math.hypot(ds,dz)
            def pt(f,w):
                s=center+j*(i-(4.844 if FREIGHT else 2.347)+.694*u)*width+ds*f-w*dz/norm
                return wall(s,(2.544 if FREIGHT else 2.882)+.33*v+dz*f+w*ds/norm,j,.019)
            strip('Registration',[[pt(f,w) for w in (-.015,.015)]
                     for f in span(-.009/norm,1+.009/norm,5)],'ink','fuselage')


def build():
    from build_an8 import LABELS
    labels=dict(LABELS,flaps=('單縫與雙縫襟翼','Single and double-slotted flaps','単隙間・二重隙間フラップ'),
                 cabin_doors=('右前登機門','Forward starboard door','右前方乗降扉') if FREIGHT else
                    ('左後登機門','Aft port door','左後方乗降扉'),
                 roll_trim=('左副翼配平','Left aileron trim','左補助翼トリム'),
                 cargo_aft=('前滑 ← 尾坡道 → 落地','Slide ← ramp → lower','前方格納 ← ランプ → 接地') if FREIGHT else
                    ('後行李艙門','Aft hold','後部手荷物扉'))
    if SURVEY:
        del labels['cargo_aft']
        labels.update(service_door=('右前艙門','Forward service door','右前方扉'),
                      photo_ports=('五扇攝影窗護蓋','Five camera shutters','撮影窓の保護蓋（5枚）'))
    elif not FREIGHT: labels['cargo_fwd']=('前行李艙門','Forward hold','前方手荷物扉')
    if PW:labels['crew_door']=('左前艙門','Port crew door','左前方扉')
    if HIGH:
        labels.update(slats=('兩段前緣縫翼','Two-section leading-edge slats','内外前縁スラット'),
                      flaps=('雙縫與三縫襟翼','Double and triple-slotted flaps','二重・三重隙間フラップ'))
    reset(L,'blue')
    for k,rgb in dict(blade=(.024,.047,.121),steel=(.272,.331,.386),chrome=(.59,.656,.714),
              alloy=(.609,.656,.725),control=(.728,.775,.811),rubber=(.018,.021,.026),
              dusk=(.132,.157,.187),slate=(.128,.233,.31),graphite=(.058,.073,.089),
              azure=(.152,.248,.403),vermilion=(.608,.022,.029),gasket=(.012,.021,.031),
              port=(.019,.073,.104),lamp=(.916,.926,.97),warm=(.41,.313,.16)).items():
        d.M[k]=c.material(k,rgb,.585 if k in ('chrome','alloy','steel') else .19)
    save=d.X
    try:
        d.X=X
        for j,t in SIDES:
            shell(j)
            main(j,t)
            power(j,t)
            wing(j,t)
            registration(j)
        cockpit()
        interior()
        tail()
        nose()
        if FREIGHT:loading()
    finally:d.X=save
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    opts=dict(batch=312,revision=3,wheelRadius=MR*12/L,wheelCycleTurns=6,
              engines=2,propellerBlades=6 if PW else 4,takeoffFlaps=15/38,viewExtent=round(6.1*B/L,3),
              fixedGear=False,tailwheel=False,concept=False)
    anchors=dict(cockpit=P(2.871,.512,3.466),windshield=P(2.556,.864,2.897),
              fuselage=P(13.883,1.439,2.331),gear=P(MAIN,TRACK,MR),engine=P(PROP+.741,TRACK,SPIN+.533),
              wing=P(9.783,7.438,3.792),wingtip=P(10.52,14.444,3.432),
              vstab=P(21.91,.119,7.174),hstab=P(21.356,3.431,4.206 if FREIGHT else 3.941))
    if PW:anchors.update(wing=P(10.327,7.438,3.79),wingtip=P(11.612,14.444,3.432),windshield=P(2.217,.86,2.918))
    if SURVEY:
        anchors.update(windshield=P(.799,.704,2.326),cockpit=P(3.348,.574,3.636))
    signed={'ailerons','elevators','rudder','trim','roll_trim','yaw_trim','steer'}
    if FREIGHT:signed.add('cargo_aft')
    controls=[(k,tr(*v),-1 if k in signed else 0) for k,v in labels.items()]
    d.export_model(ID,ID,'SKY ARCHIVE / Antonov '+('An-32 / high wing engines' if HOT else 'An-132D / rollout' if PW else 'An-30 / survey' if SURVEY else 'An-26 / CCCP-27205' if FREIGHT else 'An-24 / 46815'),
                   controls,anchors,animate,takeoff=opts)

if __name__=='__main__':build()
