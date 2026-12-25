"""An-140-100 semi-lever nose gear and transverse trailing-arm main gear.
Datum: fuselage tip, positive station aft, Y port, Z above level ground.
NAU figures 1.1, 5.1, 5.4 and 5.5. External door contours and jack stroke
are reconstructed. A closed main well has a visible wheel cover.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from functools import lru_cache
from airframe_parts import *
from build_an8 import SIDES, XAX, YAX, ZAX, rail, ease, LABELS
from coaler_gear import rolling, panel, cylinder, boss, pin, phase, back, pair, smooth
from transport_parts import animate,linear_gear_motion
from build_an70 import configure

L,B,H=22.605,25.505,8.232
NOSE=2.487
MAIN=NOSE+8.125
TRACK=1.590
FLOOR=1.592
BELLY=.962
CENTRE=BELLY+1.41
NP=NOSE+.068
NZ=1.407
NW=.347
N0,N2,N1=1.008,2.266,2.772
M0,M1=MAIN-.699,MAIN+.519
MZ=1.162
IN=.310
BOTTOM=.716
OUT=1.268
ARCH=1.677
TOP=1.524
STOW=rad(84.45)
PITCH=rad(98.3)
DRIVE=smooth(11,48)
FOLD=smooth(4,51)
QA=Path(__file__).resolve().parents[1]/'models_src/qa317/region'
def X(s):return L*.5-s
def P(s,y,z):return Vector((X(s),y,z))
def clamp(x):return max(0.,min(1.,x))
def ease01(x):
    v=clamp(x)
    return v*v*(3-2*v)
def mix(a,b,t):return a+t*(b-a)

def setup(stage=False):
    configure()
    d.X=X
    c.SCALE=12/L
    d.ROOT=QA if stage else Path(__file__).resolve().parents[1]
    (d.ROOT/'models/blender').mkdir(parents=True,exist_ok=True)
    for k,col in dict(liner=(.245,.301,.204),sky=(.005,.265,.532),ocean=(.015,.057,.158),
             milk=(.924,.961,.99),ice=(.647,.732,.781),brass=(.694,.443,.071)).items():
        d.M[k]=c.material(k,col,.2)

def nose_bottom(s,y):
    return 1.005+.25*y*y

def nose():
    g='gear_N'
    a=P(NP,0,NZ)
    b=P(NOSE,0,.3)
    joint(g,a,YAX,-PITCH,'gear','gear',motion=DRIVE)
    joint('steer_N',P(NOSE,0,.884),ZAX,rad(55),'steer','gear',g)
    joint('wheel_N',b,YAX,tau,'wheels','gear','steer_N')
    boss('Front bearing',a,YAX,.041,.558)
    boss('Trunnion drum',a,YAX,.059,.167,'control',g)
    def at(z):return P(NOSE+(.068*clamp((z-.765)/(NZ-.765))),0,z)
    for u,v,r,m in [(NZ,1.231,.064,'steel'),(1.264,.986,.075,'white'),(1,.961,.082,'steel'),(.966,.797,.053,'chrome')]:
        pin('Front upright' if u>.98 else 'Chrome tube',at(u),at(v),r,m,g,24)
    k='steer_N'
    boss('Swivel',at(.804),ZAX,.071,.133,'steel',k)
    pin('Plunger',at(.797),at(.517),.042,'chrome',k)
    for j,_ in SIDES:
        pin('Steering unit',P(NOSE-.062,j*.053,.838),P(NOSE-.062,j*.128,.838),.036,'dusk',k,22)
        pin('Actuator cap',P(NOSE-.062,j*.128,.838),P(NOSE-.062,j*.137,.838),.029,'chrome',k,22)
        rail('Steering line',[P(NOSE-.087,j*.088,.837),P(NOSE-.13,j*.082,.812),
                   P(NOSE-.097,j*.038,.746),P(NOSE-.035,j*.038,.747)],.007,'rubber','gear',k)
    boss('Fork top',at(.532),YAX,.049,.084,'steel',k)
    rail('Fork',[at(.533),P(NOSE-.069,0,.465),P(NOSE-.064,0,.382),b],.041,'steel','gear',k)
    boss('Axle',b,YAX,.037,.367,'steel',k)
    for j,t in SIDES:
        p=b+Vector((0,.165*j,0))
        rolling(p,'wheel_N',True,j,(.600/2,.220))
        pin('Chin bracket',P(NP,.257*j,NZ),P(NP,.257*j,1.989),.025)
        off=Vector((0,j*.029,0))
        rail('Scissors',[at(.78)+off,P(NOSE-.164,0,.657)+off,P(NOSE-.065,0,.469)+off],.012,'alloy','gear',k)
    boss('Scissor pin',P(NOSE-.164,0,.657),YAX,.021,.094,'alloy',k)
    # Two small aft curtains stay open when down; both forward leaves
    # cycle around the rolling pair, then meet ahead of the leg.
    for j,t in SIDES:
        for i,(u,v,m) in enumerate([(N0,N2,pair(0,10,49,60)),(N2,N1,[(0,1),*back(48,60)])]):
            key=f'cover_N{t}{i}'
            def surf(s,y,h=0):return P(s,j*y,nose_bottom(s,y)+h)
            p=surf(u,NW-.001)
            joint(key,p,(j,0,0),rad(88 if not i else 55),'gear','gear',motion=m)
            panel('Nose door',surf,u+.003,v-.003,.002,NW-.004,'control',key,16,.012)
            for s in (u+.053,v-.053):
                rail('Door return',[surf(s,y,.017) for y in span(.022,.319,9)],.007,'steel','gear',key)
        strip('Nose well lining',[[P(s,j*NW,z) for z in (nose_bottom(s,NW),1.992)] for s in (N0,N1)],'liner','gear')
    for s in (N0,N1):
        strip('Nose well web',[[P(s,y,z) for z in (nose_bottom(s,y),1.992)] for y in span(-NW,NW,36)],'liner','gear')
    strip('Nose well roof',[[P(s,y,1.992) for y in (-NW,NW)] for s in (N0,N1)],'liner','gear')
    base=P(2.71,.123,1.882)
    tip=P(NP-.069,.123,NZ+.104)
    pin('Ram clevis',base,P(2.71,.123,1.995),.024)
    pin('Front crank',a,tip,.024,'steel',g)
    cylinder('nose','gear',YAX,base,lambda f:a+Matrix.Rotation(-PITCH*f,3,'Y')@(tip-a),DRIVE,.021,.66)

def stay(j,t):
    # A folding lock at the forward edge of the gear aperture.
    s=M0+.111
    foot=Vector((.958,1.461))
    lug=Vector((TRACK,MZ-.289))
    r=.5*(lug-foot).length+.001
    def pos(p): return P(s,j*p.x,p.y)
    def xyz(f):
        a=STOW*f
        b=Vector((TRACK-.289*sin(a),MZ-.289*cos(a)))
        v=b-foot
        return (b+foot)/2-Vector((-v.y,v.x))*math.sqrt(r*r/v.length_squared-.25),b
    kn=xyz(0)[0]
    pin('Stay bracket',pos(foot),P(s,j*.958,1.565),.022)
    pin('Knee lug',pos(lug),P(MAIN-.329,j*TRACK,lug.y),.027,'steel','gear_'+t)
    for i,base in enumerate([foot,lug]):
        key='stay_'+t+str(i)
        seq=[]
        for u,f in FOLD:
            knee,b=xyz(f)
            v=kn-base
            w=knee-(b if i else base)
            seq.append((u,math.atan2(v.x*w.y-v.y*w.x,v.dot(w))+STOW*f*i))
        joint(key,pos(base),(j,0,0),1,'gear','gear','gear_'+t if i else None,motion=seq)
        pin('Lock strut',pos(base),pos(kn),.019,'alloy',key)
        boss('Stay eye',pos(base),XAX,.032,.051,'steel',key)
        if not i:
            boss('Knee',pos(kn),XAX,.031,.064,'chrome',key)
            v=Vector((.024,0,0))
            pin('Lock spring',pos(foot.lerp(kn,.18))+v,pos(foot.lerp(kn,.87))+v,.009,'brass',key)

def leg(j,t):
    g='gear_'+t
    w='wheel_'+t
    y=j*TRACK
    u=MAIN-.334
    a=P(u,y,MZ)
    b=P(u,y,.675)
    c0=P(MAIN,y,.405)
    joint(g,a,(j,0,0),-STOW,'gear','gear',motion=FOLD)
    joint(w,c0,YAX,tau,'wheels','gear',g)
    pin('Main trunnion',P(M0+.05,y,MZ),P(MAIN+.468,y,MZ),.038)
    pin('Pivot sleeve',P(u-.052,y,MZ),P(MAIN+.301,y,MZ),.057,'steel',g,28)
    for s in (M0+.05,MAIN+.468):
        pin('Trunnion bracket',P(s,y,MZ),P(s,y,TOP),.029)
    pin('Main upright',a,b,.059,'alloy',g,24)
    for h in [.69,.842,1.093]:
        boss('Clamp',P(u,y,h),ZAX,.069,.031,'steel',g)
    path=[b,P(u+.017,y,.569),P(u+.116,y,.472),c0]
    rail('Swing arm',path,.049,'graphite','gear',g)
    pivot=P(u+.128,y,.482)
    top=P(MAIN+.055,y,MZ)
    for p in (top,pivot,b):
        boss('Trailing eye',p,YAX,.057,.104,'steel',g)
    for h,e,r,m in [(0,.45,.056,'control'),(.39,.48,.065,'steel'),(.455,.91,.039,'chrome'),(.86,1,.049,'steel')]:
        pin('Oleo',top.lerp(pivot,h),top.lerp(pivot,e),r,m,g,24)
    boss('Stub axle',c0,YAX,.051,.487,'steel',g)
    for sign in (-1,1):
        delta=Vector((0,sign,0))
        p=c0+delta*.232
        rolling(p,w,False,sign,(.810/2,.320))
        for f in (.043,.054,.065):
            boss('Disc',c0+delta*f,YAX,.152,.009,'steel',g)
        boss('Brake',c0+delta*.057+Vector((.136,0,0)),YAX,.033,.037,'dusk',g)
    rail('Brake line',[a+Vector((.057,0,-.083)),b+Vector((.054,0,0)),b+Vector((.03,0,-.11)),pivot+Vector((0,0,-.046)),c0+Vector((0,0,-.047))],.008,'gasket','gear',g)
    # The outer hub cap ends up flush with the lower skin. It is a
    # continuation of the rotating wheel, not a plug switched by visibility.
    p=c0+Vector((0,j*.39,0))
    strip('Wheel cover',[[p+Vector((r*cos(a),j*h,r*sin(a))) for a in span(0,tau,64)[:-1]]
             for r,h in [(.185,.002),(.187,.01),(.16,.013),(.018,.021)]],'ice','gear',w,True,True)
    stay(j,t)
    base=P(M0+.048,j*1.077,1.374)
    tip=P(M0+.048,j*1.635,1.02)
    pin('Actuator bracket',base,P(M0+.048,j*1.077,1.556),.02)
    pin('Crank',P(u,y,1.018),tip,.018,'steel',g)
    cylinder('fold'+t,'gear',(j,0,0),base,lambda f:a+Matrix.Rotation(-j*STOW*f,3,'X')@(tip-a),FOLD,.018,.78)

# Outer skin of a main cover. Cubic control points fitted to the curved
# shoulder in the factory front view. Local normal inset for the liner.
def curve(u):
    h=1-u
    return Vector((h**3*OUT+3*h*h*u*1.89+3*h*u*u*2.126+u**3*ARCH,
                   h**3*BOTTOM+3*h*h*u*.725+3*h*u*u*1.232+u**3*TOP))
def arc(u,depth):
    v=(curve(u+.0001)-curve(u-.0001)).normalized()
    return curve(u)+Vector((-v.y,v.x))*depth

def doors(j,t):
    k='cover_'+t
    def p(s,u,h=0):
        y,z=arc(u,h)
        return P(s,j*y,z)
    pivot=P(M0,j*ARCH,TOP)
    # Open skirt waits for the rolling pair; the extended strut remains
    # exposed, the full tire travels inside the pod well.
    joint(k,pivot,(j,0,0),rad(63),'gear','gear',motion=[(0,1),*back(47,60)])
    panel('Curved guard',p,M0+.004,M1-.004,0,.995,'ice',k,40,.015)
    for s in [M0+.042,M1-.042]:
        rail('Guard rib',[p(s,u,.022) for u in span(.055,.913,27)],.008,'steel','gear',k)
    for u in [.092,.73]:
        pin('Guard stiffener',p(M0+.05,u,.022),p(M1-.05,u,.022),.008,'control',k)
    for s in [M0+.207,M1-.184]:
        boss('Door hinge',p(s,.984),XAX,.021,.075,'steel',k)
    for u in [.33,.39,.45]:
        pin('Latch',p(M1-.038,u,-.002),p(M1-.057,u,-.002),.006,'graphite',k)
    # A circular recess on its inner rim, open outboard for the tyre to
    # enter. The fixed surrounding belly is cut back along the swept path.
    for s in (M0,M1):
        strip('Main bay web',[[p(s,u),P(s,j*IN,mix(BOTTOM,TOP,u))] for u in span(0,1,40)],'liner','gear')
    strip('Well ceiling',[[P(s,j*y,TOP) for y in (IN,ARCH)] for s in (M0,M1)],'liner','gear')
    strip('Inner girder',[[P(s,j*IN,z) for z in (BOTTOM,TOP)] for s in (M0,M1)],'liner','gear')
    strip('Central keel',[[P(s,j*y,BOTTOM) for y in (0,IN)] for s in (M0,M1)],'ice','gear')
    def inner(s):
        # round off both inner corners beside the exposed hub
        return max(IN+.001,.818-math.sqrt(max(0,.432**2-(s-MAIN)**2)))
    for a,b in [(M0,MAIN-.432),(MAIN-.432,MAIN+.432),(MAIN+.432,M1)]:
        strip('Wheel aperture',[[P(s,j*y,BOTTOM) for y in (IN,inner(s))] for s in ease(a,b,56)],'ice','gear')
    for a,b in [(M0,MAIN-.432),(MAIN-.432,MAIN+.432),(MAIN+.432,M1)]:
        def outer(s):
            return .818+math.sqrt(max(0,.432**2-(s-MAIN)**2))
        strip('Door flange',[[P(s,j*y,BOTTOM) for y in (outer(s),OUT)] for s in ease(a+.005 if a==M0 else a,b-.005 if b==M1 else b,58)],'ice','gear',k)
    for s in (M0+.003,M1-.003):
        pin('Web edging',P(s,j*IN,BOTTOM+.013),P(s,j*1.24,BOTTOM+.013),.004,'alloy')
    for u in [.22,.49,.82]:
        pin('Longeron',P(M0,j*(IN+.006),mix(BOTTOM,TOP,u)),P(M1,j*(IN+.006),mix(BOTTOM,TOP,u)),.009,'steel')

def gear():
    nose()
    for j,t in SIDES:
        leg(j,t)
        doors(j,t)

def clip():
    end=animate(precise_slides=True)
    for r in d.RIG.values():linear_gear_motion(r['object'])
    return end

def finish(anchors,labels=LABELS,meta=None):
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    controls=[(k,tr(*v),-1 if k in ('steer','ailerons','rudder','trim','yaw_trim','ail_trim','elevators','spoilers') else 0)
        for k,v in labels.items() if any(r['channel']==k for r in d.RIG.values())]
    d.export_model('an140','an140','SKY ARCHIVE / Antonov An-140-100',controls,anchors,clip,
        takeoff=dict(batch=312,revision=5,wheelRadius=.405*12/L,wheelCycleTurns=6,engines=2,
        propellerBlades=6,takeoffFlaps=.375,betaProp=True,rigidBatches=True,
        viewExtent=round(6.12*B/L,3),fixedGear=False,tailwheel=False,concept=False,**(meta or {})))

if __name__=='__main__':
    setup(True)
    gear()
    finish(dict(gear=P(MAIN,TRACK,.61)))
