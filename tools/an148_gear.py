"""An-148-100. Dimensions from Antonov standard specification sections 06, 32,
52 and figures 32-01 / 32-02. Skin, link lengths and timing fitted to drawings.
Metres, stations aft from tip, Y port, Z above empty static ground.
"""
import sys
from contextlib import contextmanager
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from airframe_parts import *
from build_an8 import SIDES, XAX, YAX, ZAX, rail, ease, LABELS
from coaler_gear import rolling, panel, cylinder, boss, pin, phase, back, pair, smooth
from regional_gear import clip, clamp, mix, ease01
from build_an70 import configure

L,B,H=29.13,28.91,8.19
TRACK=2.0
NOSE=2.804
MAIN=NOSE+10.517
M0,M1=MAIN-.802,MAIN+.615
MY,MZ=1.72,1.505
NR,MR=.589/2,.965/2
NP,NZ=NOSE+.056,1.431
NW=.376
N0,N2,N1=1.293,2.572,3.116
NC=1.920
FLOOR=1.785
BELLY=.817
CENTRE=BELLY+1.675
STOW=pi/2
PITCH=rad(96)
DRIVE=smooth(10,49)
FOLD=smooth(5,55)
IN=.136
BOTTOM=.754
ARCH=1.615
TOP=1.802
CEILING=1.724
RIM=1.648
CY=MY-MZ+MR
QA=Path(__file__).resolve().parents[1]/'models_src/qa317/regjet'

# A section keeps its own local stations on the stretched An-158.
# Translate geometry and its pivots at construction, never scale the wheels.
ORIGIN=L*.5
OUTBOARD=0
@contextmanager
def datum(length,shift=0,outboard=0):
    global ORIGIN,OUTBOARD
    previous=ORIGIN,OUTBOARD
    OUTBOARD=outboard
    ORIGIN=length*.5-shift
    try:
        yield
    finally:
        ORIGIN,OUTBOARD=previous

def X(s):return ORIGIN-s
def P(s,y,z):return Vector((X(s),y+math.copysign(OUTBOARD,y) if OUTBOARD else y,z))

def setup(stage):
    configure()
    d.X=X
    c.SCALE=12/L
    d.ROOT=QA if stage else Path(__file__).resolve().parents[1]
    (d.ROOT/'models/blender').mkdir(parents=True,exist_ok=True)
    for k,col in dict(liner=(.33,.357,.282),sky=(.043,.358,.764),ocean=(.009,.082,.231),
             milk=(.924,.961,.99),ice=(.647,.732,.781),brass=(.694,.443,.071)).items():
        d.M[k]=c.material(k,col,.2)

def nose_bottom(s,y):return .963+.26*y*y

def nose():
    g='gear_N'
    a=P(NP,0,NZ)
    b=P(NOSE,0,NR)
    joint(g,a,YAX,-PITCH,'gear','gear',motion=DRIVE)
    joint('steer_N',P(NOSE,0,.895),ZAX,rad(55),'steer','gear',g)
    joint('wheel_N',b,YAX,tau,'wheels','gear','steer_N')
    boss('Front bearing',a,YAX,.043,.661)
    boss('Trunnion drum',a,YAX,.064,.167,'control',g)
    def at(z):return P(NOSE+.056*clamp((z-.784)/(NZ-.784)),0,z)
    for u,v,r,m in [(NZ,1.278,.064,'steel'),(1.30,1.021,.077,'control'),(1.055,.968,.085,'steel'),(.995,.852,.056,'chrome')]:
        pin('Front upright' if u>=1 else 'Chrome tube',at(u),at(v),r,m,g,24)
    k='steer_N'
    boss('Swivel',at(.817),ZAX,.081,.146,'steel',k)
    pin('Plunger',at(.803),at(.491),.042,'chrome',k)
    for j,t in SIDES:
        pin('Steering rack',P(NOSE-.050,j*.052,.814),P(NOSE-.05,j*.154,.814),.031,'dusk',k,22)
        pin('End cap',P(NOSE-.050,j*.149,.814),P(NOSE-.05,j*.163,.814),.028,'chrome',k)
        rail('Steering line',[P(NOSE-.082,j*.098,.817),P(NOSE-.12,j*.091,.794),
                   P(NOSE-.106,j*.038,.743),P(NOSE-.034,j*.034,.754)],.006,'rubber','gear',k)
        p=b+Vector((0,.138*j,0))
        rolling(p,'wheel_N',True,j,(NR,.183))
        pin('Chin bracket',P(NP,.320*j,NZ),P(NP,.320*j,NC),.027)
        off=Vector((0,j*.025,0))
        rail('Scissors',[at(.764)+off,P(NOSE-.146,0,.651)+off,P(NOSE-.085,0,.423)+off],.012,'alloy','gear',k)
    boss('Scissor pin',P(NOSE-.146,0,.651),YAX,.022,.082,'alloy',k)
    boss('Fork top',at(.493),YAX,.049,.086,'steel',k)
    rail('Fork',[at(.496),P(NOSE-.077,0,.479),P(NOSE-.093,0,.4),b],.033,'steel','gear',k)
    boss('Axle',b,YAX,.036,.311,'steel',k)
    for j,t in SIDES:
        for i,(u,v,m) in enumerate([(N0,N2,pair(0,9,50,60)),(N2,N1,[(0,1),*back(49,60)])]):
            key=f'cover_N{t}{i}'
            def surf(s,y,h=0):return P(s,j*y,nose_bottom(s,y)+h)
            joint(key,surf(u,NW-.001),(j,0,0),rad(87 if not i else 74),'gear','gear',motion=m)
            panel('Nose door',surf,u+.004,v-.004,.002,NW-.004,'ice',key,20,.012)
            for s in (u+.047,v-.047):
                rail('Door return',[surf(s,y,.017) for y in span(.022,NW-.028,10)],.007,'steel','gear',key)
            for y in [.046,NW-.076]:
                pin('Leaf stiffener',surf(u+.041,y,.016),surf(v-.041,y,.016),.006,'alloy',key)
        strip('Nose well lining',[[P(s,j*NW,z) for z in (nose_bottom(s,NW),NC)] for s in (N0,N1)],'liner','gear')
    for s in (N0,N1):
        strip('Nose well web',[[P(s,y,z) for z in (nose_bottom(s,y),NC)] for y in span(-NW,NW,32)],'liner','gear')
    strip('Nose well roof',[[P(s,y,NC) for y in (-NW,NW)] for s in (N0,N1)],'liner','gear')
    # Offset retract crank. The cylinder follows it through the whole arc.
    base=P(NP+.134,.096,1.888)
    tip=P(NP-.129,.096,NZ+.092)
    pin('Ram clevis',base,P(NP+.134,.096,NC+.004),.026)
    pin('Front crank',a,tip,.022,'steel',g)
    cylinder('nose','gear',YAX,base,lambda f:a+Matrix.Rotation(-PITCH*f,3,'Y')@(tip-a),DRIVE,.022,.72)

def stay(j,t):
    s=M0+.142
    foot=Vector((.903,1.615))
    lug=Vector((1.872,1.177))
    radius=.5005*(lug-foot).length
    def pos(v):return P(s,j*v.x,v.y)
    def elbow(f):
        angle=-f*STOW
        dy,dz=lug-Vector((MY,MZ))
        b=Vector((MY+dy*cos(angle)-dz*sin(angle),MZ+dy*sin(angle)+dz*cos(angle)))
        v=b-foot
        return (b+foot)/2-Vector((-v.y,v.x))*math.sqrt(radius**2/v.length_squared-.25),b
    knee=elbow(0)[0]
    pin('Stay bracket',pos(foot),P(s,j*foot.x,CEILING),.023)
    pin('Knee lug',pos(lug),P(MAIN-.406,j*1.86,1.18),.028,'steel','gear_'+t)
    for i,base in enumerate([foot,lug]):
        key='stay_'+t+str(i)
        schedule=[]
        for u,f in FOLD:
            kn,b=elbow(f)
            v=knee-base
            w=kn-(b if i else base)
            schedule.append((u,math.atan2(v.x*w.y-v.y*w.x,v.dot(w))+STOW*f*i))
        joint(key,pos(base),(j,0,0),1,'gear','gear','gear_'+t if i else None,motion=schedule)
        pin('Lock strut',pos(base),pos(knee),.024,'control',key)
        boss('Stay eye',pos(base),XAX,.039,.064,'steel',key)
        if not i:
            boss('Knee',pos(knee),XAX,.038,.079,'chrome',key)
            v=Vector((.028,0,0))
            pin('Lock spring',pos(foot.lerp(knee,.14))+v,pos(foot.lerp(knee,.86))+v,.011,'brass',key)

def leg(j,t):
    g='gear_'+t
    w='wheel_'+t
    y=j*TRACK
    u=MAIN-.419
    a=P(u,MY*j,MZ)
    b=P(u,y,.916)
    axle=P(MAIN,y,MR)
    joint(g,a,(j,0,0),-STOW,'gear','gear',motion=FOLD)
    joint(w,axle,YAX,tau,'wheels','gear',g)
    pin('Main trunnion',P(M0+.063,MY*j,MZ),P(MAIN+.553,MY*j,MZ),.044)
    pin('Pivot sleeve',P(u-.073,MY*j,MZ),P(MAIN+.472,MY*j,MZ),.069,'control',g,32)
    for s in (M0+.063,MAIN+.553):
        pin('Trunnion bracket',P(s,MY*j,MZ),P(s,(ARCH-.088)*j,TOP),.032)
    def strut(h):return a.lerp(b,h)
    pin('Main upright',a,b,.078,'control',g,24)
    for h in [.17,.693,.878]:
        boss('Clamp',strut(h),(b-a).normalized(),.085,.037,'steel',g)
    rail('Swing arm',[b,P(u+.003,y,.853),P(u+.357,y,.51),axle],.06,'graphite','gear',g)
    pin('Rear brace',strut(.765),P(MAIN+.348,j*MY,MZ),.042,'alloy',g)
    pivot=P(MAIN+.006,y,.638)
    pin('Oleo fork',P(MAIN-.134,y,.644),pivot,.046,'control',g)
    top=P(MAIN+.294,MY*j,MZ)
    for p in (top,pivot,b):
        boss('Trailing eye',p,YAX,.066,.133,'steel',g)
    for h,e,r,m in [(0,.44,.062,'control'),(.41,.49,.071,'steel'),(.47,.92,.044,'chrome'),(.88,1,.054,'steel')]:
        pin('Oleo',top.lerp(pivot,h),top.lerp(pivot,e),r,m,g,24)
    boss('Stub axle',axle,YAX,.055,.637,'steel',g)
    for sign in (-1,1):
        delta=Vector((0,sign,0))
        p=axle+delta*.29
        rolling(p,w,False,sign,(MR,.305))
        for f in (.075,.091,.108,.124):
            boss('Disc',axle+delta*f,YAX,.174,.011,'steel',g)
        boss('Brake',axle+delta*.092+Vector((.149,0,0)),YAX,.047,.061,'dusk',g)
    rail('Brake pipe',[strut(.185)+Vector((.076,0,0)),b+Vector((.064,0,0)),b+Vector((.049,0,-.11)),pivot+Vector((.045,0,-.068)),axle+Vector((.088,0,.034))],.009,'rubber','gear',g)
    # Wheel flow shield on the outboard KT-263. This disk comes flush
    # with the belly while the folding stay draws the rolling pair in.
    p=axle+Vector((0,j*.44,0))
    strip('Wheel cover',[[p+Vector((r*cos(a),j*h,r*sin(a))) for a in span(0,tau,68)[:-1]]
             for r,h in [(.216,.008),(.223,.016),(.207,.021),(.027,.029)]],'ice','gear',w,True,True)
    stay(j,t)
    base=P(M0+.061,j*.829,1.542)
    tip=P(M0+.061,j*1.866,1.356)
    pin('Actuator bracket',base,P(M0+.061,j*.829,CEILING),.028)
    pin('Crank',strut(.241),tip,.025,'steel',g)
    cylinder('fold'+t,'gear',(j,0,0),base,lambda f:a+Matrix.Rotation(-j*STOW*f,3,'X')@(tip-a),FOLD,.023,.625)

def curve(u):
    v=1-u
    return Vector((v**3*RIM+3*u*v*v*1.842+3*v*u*u*2.054+u**3*ARCH,
                   v**3*BOTTOM+3*u*v*v*1.005+3*v*u*u*1.552+u**3*TOP))
def arc(u,h):
    v=(curve(u+.0001)-curve(u-.0001)).normalized()
    return curve(u)+Vector((-v.y,v.x))*h

def doors(j,t):
    k='cover_'+t
    g='gear_'+t
    def p(s,u,h=0):
        y,z=arc(u,h)
        return P(s,j*y,z)
    pivot=P(M0,j*ARCH,TOP)
    # Articulated side door and trunnion-mounted shield (section 52-70).
    joint(k,pivot,(j,0,0),rad(73),'gear','gear',motion=[(u,1-f**1.58) for u,f in FOLD])
    panel('Curved guard',p,M0+.005,M1-.005,.006,.987,'ice',k,44,.014)
    for s in [M0+.056,M1-.042]:
        rail('Guard rib',[p(s,u,.022) for u in span(.058,.918,32)],.008,'alloy','gear',k)
    for u in [.086,.763]:
        pin('Guard stiffener',p(M0+.052,u,.021),p(M1-.041,u,.021),.008,'control',k)
    for s in [M0+.202,M1-.176]:
        # A fixed coaxial pivot spans two shorter ears on the trunnion.
        a=P(s,j*ARCH,TOP)
        boss('Door spindle',a,XAX,.011,.139,'chrome')
        boss('Door hinge',a,XAX,.020,.076,'steel',k)
        for dx in (-.057,.057):
            v=a+Vector((dx,0,0))
            rail('Pivot ear',[v,P(s-dx,j*(ARCH-.045),TOP-.004),P(s-dx,j*(MY-.046),MZ+.080)],.011,'control','gear')
            boss('Eye',v,XAX,.016,.017,'alloy')
        pin('Leaf bracket',a,p(s,.927,.006),.014,'alloy',k)
    for s in (M0,M1):
        strip('Main bay web',[[p(s,u),P(s,j*IN,mix(BOTTOM,CEILING,u))] for u in span(0,1,44)],'liner','gear')
    strip('Well ceiling',[[P(s,j*y,z) for y,z in ((IN,CEILING),(1.474,CEILING),(ARCH-.023,TOP))] for s in (M0,M1)],'liner','gear')
    strip('Inner girder',[[P(s,j*IN,z) for z in (BOTTOM,CEILING)] for s in (M0,M1)],'liner','gear')
    strip('Central keel',[[P(s,j*y,BOTTOM) for y in (0,IN)] for s in (M0,M1)],'ice','gear')
    # The lower panel is attached to the beam and rotates with the leg,
    # allowing the deployed and retracted states to share an actual mesh.
    def plate(s,y,h=0):return P(s,j*(MY+MZ-BOTTOM-h),MZ+y-MY)
    radius=.504
    for a,b in [(M0,MAIN-radius),(MAIN-radius,MAIN+radius),(MAIN+radius,M1)]:
        def gap(s):return math.sqrt(max(0,radius**2-(s-MAIN)**2))
        strip('Wheel aperture',[[P(s,j*y,BOTTOM) for y in (IN,CY-gap(s))] for s in ease(a,b,72)],'ice','gear')
        aa,bb=a+.006 if a==M0 else a,b-.006 if b==M1 else b
        strip('Beam shield',[[plate(s,y) for y in (CY+gap(s)+.004,RIM-.004)] for s in ease(aa,bb,72)],'ice','gear',g)
    for s in (M0+.192,M1-.169):
        pin('Shield stay',P(s,j*MY,MZ),plate(s,RIM-.09),.023,'control',g)
        boss('Shield foot',plate(s,RIM-.09,.013),YAX,.042,.025,'alloy',g)
    for u in [.22,.52,.82]:
        pin('Longeron',P(M0,j*(IN+.006),mix(BOTTOM,CEILING,u)),P(M1,j*(IN+.006),mix(BOTTOM,CEILING,u)),.008,'steel')

def gear():
    nose()
    for j,t in SIDES:
        leg(j,t)
        doors(j,t)
def demonstrator():
    # Keep the non-linear spoiler jacks in exact phase with their parent
    # panels. Playback in the website evaluates these same motion tables.
    from transport_parts import linear_gear_motion
    end=clip()
    for r in d.RIG.values():
        if r['channel']!='spoilers' or 'motion' not in r:continue
        obj=r['object']
        obj.animation_data_clear()
        path=r['motion']
        keys=[(.82*t,f) for t,f in path]
        keys.extend((.82+.78*(1-t)/.39,f) for t,f in reversed(path) if .61<t<1)
        keys.append((1.6,next(mix(a,b,(.61-t)/(u-t)) for (t,a),(u,b) in zip(path,path[1:]) if t<=.61<=u)))
        keys.extend((2.24-.64*t/.61,f) for t,f in reversed(path) if t<.61)
        c.keyframe_joint(r,keys)
        if 'travel' in r:
            for t,f in keys:
                obj.location=Vector(r['pivot'])+Vector(r['travel'])*f
                obj.keyframe_insert('location',frame=1+60*t)
        linear_gear_motion(obj)
    return end

def finish(anchors,labels=LABELS,*,model="an148",name="An-148-100",length=L):
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    controls=[(k,tr(*v),-1 if k in ('steer','ailerons','rudder','trim','yaw_trim','ail_trim','elevators') else 0)
        for k,v in labels.items() if any(r['channel']==k for r in d.RIG.values())]
    d.export_model(model,model,'SKY ARCHIVE / Antonov '+name,controls,anchors,demonstrator,
        takeoff=dict(batch=312,revision=5,wheelRadius=MR*12/length,wheelCycleTurns=6,engines=2,
        takeoffFlaps=.5,rigidBatches=True,viewExtent=round(6.12*B/length,3),
        fixedGear=False,tailwheel=False,concept=False))

if __name__=='__main__':
    setup(True)
    gear()
    finish(dict(gear=P(MAIN,TRACK,MR)))
