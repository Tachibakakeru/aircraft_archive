"""Antonov An-178 UR-EXP. Tandem undercarriage and loading position.
Body stations measured from the nose. Port Y+, up Z+. Metres.
See Antonov An-178 English booklet pp. 5, 9 and underside photos of UR-EXP.
Axle stations, movement and bearings reconstructed, not engineering drawings.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from airframe_parts import *
from build_an8 import rail,SIDES,XAX,YAX,ZAX,LABELS,ease
from coaler_gear import (pin,boss,phase,smooth,sample,rolling,cylinder,panel)
from regional_gear import mix,clamp,ease01
import an148_gear as shared

L,B,H=32.23,30.57,9.57
NOSE=2.879
NR=shared.NR
AXLES=(13.35,14.87)
MAIN=sum(AXLES)/2
TRACK=2.109
MR,WIDTH=.56,.45
MY,MZ=1.68,1.365
IN,BOTTOM=.167,.659
RIM=1.69
TOP,ARCH=1.789,1.718
ROOF=1.502
M0,M1=AXLES[0]-.748,AXLES[1]+.748
CY=MY+MR-MZ
BOARD=MY+MZ-BOTTOM
FOLD=smooth(6,52)
ANGLE=-rad(1.55)
TILT=smooth(3,28)
QA=Path(__file__).resolve().parents[1]/'models_src/qa317/freight'

def X(s):return L*.5-s
def P(s,y,z):return Vector((X(s),y,z))

def setup(stage=True):
    shared.setup(False)
    d.ROOT=QA if stage else QA.parents[2]
    (d.ROOT/'models/blender').mkdir(parents=True,exist_ok=True)
    c.SCALE=12/L
    d.X=X
    for k,rgb in [('mist',(.32,.369,.427)),('dove',(.253,.291,.343)),('fog',(.302,.337,.375)),
                  ('nose',(.119,.141,.17)),('walk',(.254,.299,.317)),('rim',(.78,.793,.805))]:
        d.M[k]=c.material(k,rgb,.21)

def compress(s,amount):
    """Trailing link angle which puts a radius-.56 m tyre exactly at ground.
    Each axle needs its own stroke because the body pitches around the nose."""
    pitch=ANGLE*amount
    x=NOSE-s+.471
    a=MR-.764
    r=math.hypot(.471,a)
    ref=math.atan2(a,.471)
    rise=MR-NR+x*sin(pitch)-(.764-NR)*cos(pitch)
    return math.asin(rise/r)-ref-pitch

def suspension(j,s,tag):
    key='gear_'+tag
    k='link_'+tag
    w='wheel_'+tag
    up=P(s-.471,j*MY,MZ)
    low=P(s-.471,j*1.739,.764)
    hub=P(s,j*TRACK,MR)
    inside=P(s,j*1.739,MR)
    # Each support folds separately. During ground loading its trailing
    # link swings about the lower knuckle, shortening the hydraulic leg.
    joint(key,up,(j,0,0),-pi/2,'gear','gear',motion=FOLD)
    joint(k,low,YAX,1,'loading','gear',key,motion=[(t,compress(s,f)) for t,f in TILT])
    joint(w,hub,YAX,tau,'wheels','gear',k)
    a=P(s-.635,j*MY,MZ)
    b=P(s+.545,j*MY,MZ)
    pin('Pivot sleeve',a+Vector((-.075,0,0)),b+Vector((.069,0,0)),.061,'dove',key,32)
    for p in (a,b):
        pin('Trunnion bracket',p,p+Vector((0,-j*.046,ROOF-MZ)),.026)
    pin('Main upright',up,low,.074,'alloy',key,28)
    for h in (.18,.686,.813):
        boss('Clamp',up.lerp(low,h),(low-up).normalized(),.082,.031,'steel',key)
    boss('Link pin',low,YAX,.044,.159,'steel',key)
    boss('Hub bearing',low,YAX,.086,.121,'alloy',k)
    rail('Swing arm',[low,low.lerp(inside,.45)+Vector((0,0,-.026)),inside],.069,'control','gear',k)
    boss('Lower fork',inside,YAX,.071,.107,'alloy',k)
    pin('Stub axle',inside,hub,.056,'steel',k,28)
    rolling(hub,w,False,j,(MR,WIDTH))
    for h in (.254,.274,.294,.314):
        boss('Disc',hub+Vector((0,-j*h,0)),YAX,.18,.012,'graphite',k)
    for z in [-1,1]:
        boss('Caliper',hub+Vector((.156*z,-j*.291,0)),YAX,.044,.078,'steel',k)
    rail('Brake pipe',[low+Vector((-.06,-j*.093,.023)),inside+Vector((.11,-j*.071,-.003)),
                       inside+Vector((0,-j*.038,0)),hub+Vector((0,-j*.298,0))],.009,'rubber','gear',k)
    top=P(s+.409,j*1.616,MZ-.133)
    tip=inside+Vector((-.088,-.123*j,.071))
    pin('Rear brace',up.lerp(low,.33),P(s+.436,j*MY,MZ),.035,'alloy',key)
    pin('Shock eye',P(s+.409,j*MY,MZ-.061),top,.045,'steel',key)
    pin('Shock lug',tip,inside,.046,'control',k)
    oil='oleo'+tag
    cylinder(oil,'loading',YAX,top,lambda f:low+Matrix.Rotation(compress(s,f),3,'Y')@(tip-low),
             TILT,.036,.78)
    jack=d.RIG['jack_'+oil]
    jack['parent']=key
    ob=jack['object']
    ob.parent=d.RIG[key]['object']
    ob.matrix_parent_inverse=ob.parent.matrix_world.inverted()

    # Retract jack on the forward cheek, clear of the moving trailing arm.
    support=P(s-.594,j*.781,1.439)
    attach=P(s-.594,j*1.729,1.224)
    pin('Actuator bracket',support,P(s-.594,j*.781,ROOF),.027)
    pin('Crank',up.lerp(low,.235),attach,.024,'control',key)
    cylinder('fold'+tag,'gear',(j,0,0),support,
             lambda f:up+Matrix.Rotation(-j*pi/2*f,3,'X')@(attach-up),FOLD,.027,.58)

def curve(u):
    v=1-u
    return Vector((v**3*RIM+3*v*v*u*2.163+3*v*u*u*2.452+u**3*ARCH,
                   v**3*BOTTOM+3*v*v*u*.838+3*v*u*u*1.752+u**3*TOP))

def arc(u,h=0):
    t=(curve(u+.0001)-curve(u-.0001)).normalized()
    return curve(u)+Vector((-t.y,t.x))*h

def doors(j,t):
    # UR-EXP in flight has a continuous double scallop between the legs.
    # Attach the cut-outs to a single longitudinal support. Its circular
    # apertures expose the sides of both main wheels in the stowed pose.
    name='guard_'+t
    pin('Main trunnion',P(M0+.017,j*MY,MZ),P(M1-.017,j*MY,MZ),.032)
    pivot=P(M0,j*MY,MZ)
    joint(name,pivot,(j,0,0),-pi/2,'gear','gear',motion=FOLD)
    def shield(s,r,h=0):return P(s,j*(BOARD-h),MZ+r-MY)
    radius=.582
    for i,s in enumerate(AXLES):
        lo,hi=(M0,MAIN) if i==0 else (MAIN,M1)
        def edge(x):return math.sqrt(max(0,radius**2-(s-x)**2))
        for a,b in ((lo,s-radius),(s-radius,s+radius),(s+radius,hi)):
            u=a+.006 if a==M0 else a
            v=b-.006 if b==M1 else b
            xs=ease(u,v,64 if b-a>1 else 6)
            strip('Wheel aperture',[[P(x,j*r,BOTTOM) for r in (IN,CY-edge(x))] for x in ease(a,b,64)],'dove','gear')
            strip('Beam shield',[[shield(x,r) for r in (CY+edge(x)+.006,RIM-.004)] for x in xs],'mist','gear',name)
            strip('Beam rim',[[shield(x,CY+edge(x)+.006,h) for h in (0,.012)] for x in xs],'steel','gear',name)
        for x in (s-.691,s+.647):
            pin('Shield stay',P(x,j*MY,MZ),shield(x,RIM-.047,.011),.022,'steel',name)
            boss('Shield foot',shield(x,RIM-.047,.01),YAX,.039,.02,'alloy',name)
            boss('Guard clevis',P(x,j*MY,MZ),XAX,.047,.035,'steel',name)
    for r in (.026,.067):
        pin('Bridge stiffener',shield(M0+.035,RIM-r,.011),shield(M1-.035,RIM-r,.011),.009,'steel',name)
    def p(s,u,h=0):
        y,z=arc(u,h)
        return P(s,j*y,z)
    k='cover_'+t
    joint(k,P(M0,j*ARCH,TOP),(j,0,0),rad(69.7),'gear','gear',
        motion=[(u,1-f**1.62) for u,f in FOLD])
    panel('Curved guard',p,M0+.004,M1-.004,.003,.991,'dove',k,46,.016)
    for s in [M0+.066,MAIN,M1-.066]:
        rail('Guard rib',[p(s,u,.025) for u in span(.058,.921,32)],.008,'steel','gear',k)
        a=P(s,j*ARCH,TOP)
        boss('Door spindle',a,XAX,.012,.105,'chrome')
        boss('Door hinge',a,XAX,.019,.061,'steel',k)
        pin('Leaf bracket',a,p(s,.923,.01),.013,'alloy',k)
        for sign in (-1,1):
            q=a+Vector((sign*.046,0,0))
            pin('Hinge pad',q,q+Vector((0,-j*.121,0)),.011)
    for u in (.066,.678):
        pin('Stringer',p(M0+.104,u,.021),p(M1-.104,u,.021),.009,'steel',k)
    for s in (M0,M1):
        strip('Main bay web',[[p(s,u),P(s,j*IN,mix(BOTTOM,ROOF,u))] for u in span(0,1,44)],'liner','gear')
    strip('Well ceiling',[[P(s,j*y,z) for y,z in ((IN,ROOF),(1.539,ROOF),(ARCH-.036,TOP))] for s in (M0,M1)],'liner','gear')
    strip('Inner girder',[[P(s,j*IN,z) for z in (BOTTOM,ROOF)] for s in (M0,M1)],'liner','gear')
    strip('Central keel',[[P(s,j*y,BOTTOM) for y in (0,IN)] for s in (M0,M1)],'dove','gear')
    for u in [.22,.52,.82]:
        pin('Longeron',P(M0,j*(IN+.006),mix(BOTTOM,ROOF,u)),P(M1,j*(IN+.006),mix(BOTTOM,ROOF,u)),.009,'steel')

def gear():
    with shared.datum(L,NOSE-shared.NOSE):
        shared.nose()
    for j,t in SIDES:
        for i,s in enumerate(AXLES):suspension(j,s,t+str(i))
        doors(j,t)

def demo():
    from transport_parts import linear_gear_motion
    shared.demonstrator()
    def times(curve):
        return [(0,0)]+[(5+2*t,v) for t,v in curve]+[(10-2*t,v) for t,v in reversed(curve)]
    for r in d.RIG.values():
        if r['channel']!='loading':continue
        obj=r['object']
        obj.animation_data_clear()
        seq=times(r.get('motion',[(0,0),(1,1)]))
        c.keyframe_joint(r,seq)
        if 'travel' in r:
            for t,f in seq:
                obj.location=Vector(r['pivot'])+Vector(r['travel'])*f
                obj.keyframe_insert('location',frame=1+60*t)
        linear_gear_motion(obj)
    root=bpy.data.objects.new('Loading attitude',None)
    bpy.context.collection.objects.link(root)
    root.location=P(NOSE,0,NR)
    bpy.context.view_layer.update()
    inverse=root.matrix_world.inverted()
    for obj in list(d.OBJECTS)+[r['object'] for r in d.RIG.values()]:
        if obj.parent is None:
            obj.parent=root
            obj.matrix_parent_inverse=inverse
    c.keyframe_joint(dict(object=root,axis=YAX,angle=ANGLE),times(TILT))
    linear_gear_motion(root)
    return 601

def finish(anchors,labels=LABELS):
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    labels=dict(labels,loading=('主輪下跪與裝卸','Main gear kneeling and loading','主脚のニーリングと荷役'))
    controls=[(k,tr(*v),-1 if k in ('steer','ailerons','rudder','elevators') else 0)
        for k,v in labels.items() if any(r['channel']==k for r in d.RIG.values())]
    d.export_model('an178','an178','SKY ARCHIVE / Antonov An-178',controls,anchors,demo,
        takeoff=dict(batch=312,revision=5,wheelRadius=MR*12/L,wheelCycleTurns=6,engines=2,
        takeoffFlaps=.5,rigidBatches=True,viewExtent=round(6.12*B/L,3),
        tilt=TILT,kneelPivot=c.world(P(NOSE,0,NR)),kneelAngle=ANGLE,
        fixedGear=False,tailwheel=False,concept=False))

if __name__=='__main__':
    setup(True)
    gear()
    finish(dict(gear=P(MAIN,TRACK,.61)))
