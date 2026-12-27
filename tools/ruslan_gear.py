"""An-124-100 independent legs, wheel wells and ground-loading linkage.

Metres from the nose, positive y to port. Sources in fleet44_references.json.
Pivot locations and door profiles are reconstructed, not maintenance data.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from airframe_parts import *
from build_an8 import rail, SIDES, XAX, YAX, ZAX
from transport_parts import braked_wheel
from fleet44 import TYPES

L,B,H=TYPES['an124'].size
NOSE=10.04
MAIN=NOSE+22.9
TRACK=4.
PITCH=1.65
M0,M1=MAIN-2.5*PITCH,MAIN+2.5*PITCH
FLOOR=2.65
LOW,JOIN,ARC,R=1.958,3.091,3.079,2.136
CUT=rad(75)
EDGE=JOIN+R*sin(CUT)
ELEV=ARC-R*cos(CUT)
MZ,MY=1.716,4.067
NZ,NY=2.294,1.004
NW=.762
N0,N1=7.539,9.729
F0,F1=9.731,10.514

def X(s):return L*.5-s
def P(s,y,z):return Vector((X(s),y,z))
def phase(a,b,count=None):
    n=count or (b-a)
    return [((a+(b-a)*i/n)/60,(i/n)**2*(3-2*i/n)) for i in range(n+1)]

# One path table for all rotators. Cold starts and end stops share the
# exact same frames as the glTF demo.
STROKE=phase(11,49)
FOLD=[(0,0),*STROKE,(1,1)]
SHUT=[*phase(0,10),(50/60,1),*((t,1-v) for t,v in phase(51,60))]
LATCH=[(0,1),*((t,1-v) for t,v in phase(50,60))]
# Kneel while the free-rolling nose wheels remain on the ground.
# Solve the floor angle from the nose strut arc. Main legs follow that
# angle individually, so the front two compress and rear two extend.
ANGLE=rad(3.5)
KNEE=ANGLE+math.acos(((NZ-.635)*cos(ANGLE)-(MAIN-NOSE)*sin(ANGLE)+.075)/(NZ-.56))
PULL=[(0,0),*phase(20,45,64),(1,1)]
def inclination(f):
    dx=MAIN-NOSE+(NZ-.56)*sin(KNEE*f)
    dz=NZ-.635-(NZ-.56)*cos(KNEE*f)
    return math.atan2(dz,dx)+math.asin(.075/math.hypot(dx,dz))
TILT=[(t,inclination(f)/ANGLE) for t,f in PULL]
TELESCOPE=[(t,math.tan(inclination(f))/math.tan(ANGLE)) for t,f in PULL]

def pin(name,p,q,r,material='steel',key=None,n=16):
    return rod(name,p,q,r,material,'gear',key,n)

def plate(name,a,b,l,r,bottom,top,mat='steel',key=None):
    return mesh(name,[P(s,y,z) for s in (a,b) for y,z in ((l,bottom),(r,bottom),(r,top),(l,top))],
                grid_faces(2,4),mat,'gear',key,False)

def shell(name,fn,a,b,lo,hi,mat,key=None,n=24,thick=.021,reverse=False):
    # Two skins and the four machined edges; keep long sides smooth.
    sign=-1 if reverse else 1
    for suffix,h,color in [(' lining',thick*sign,'primer'),('',0,mat)]:
        strip(name+suffix,[[fn(s,q,h) for q in span(lo,hi,n)] for s in span(a,b,4)],color,'gear',key)
    for u in [a,b]:
        strip(name+' rim',[[fn(u,q,h) for h in [0,sign*thick]] for q in span(lo,hi,n)],mat,'gear',key)
    for q in (lo,hi):
        strip(name+' bead',[[fn(u,q,h) for h in [0,sign*thick]] for u in span(a,b,4)],mat,'gear',key)

def lower_z(y):
    u=max(0,min(1,(JOIN-y)/(JOIN-LOW)))
    return ARC-R+.302*u**5

def lower(j,s,y,h=0):
    return P(s,j*y,lower_z(y)+h)

def roll(j,s,t,h=0):
    return P(s,j*(JOIN+(R-h)*sin(t)),ARC-(R-h)*cos(t))

def ring(name,top,end,r,bore,mat,key):
    n=(end-top).normalized()
    ax=Vector(XAX)
    ay=n.cross(ax)
    strip(name,[[p+radius*(cos(t)*ax+sin(t)*ay) for t in span(0,tau,32)[:-1]]
                for p,radius in ((top,bore),(top,r),(end,r),(end,bore),(top,bore))],mat,'gear',key,True)

def running(tag,s,y,nose=False,steering=0):
    # Each leg carries its own oleo, indexed torque links, axle and pair
    # of grooved tyres. Steering is upstream of wheel spin.
    j=1 if y>0 else -1
    r,w,gap=(.56,.45,.816) if nose else (.635,.51,.995)
    key='gear_'+tag
    a=P(s,y,NZ) if nose else P(s,j*MY,MZ)
    b=P(s,y,r)
    bearing=Vector((0,.169,0)) if nose else Vector((.174,0,0))
    axis=YAX if nose else XAX
    pivot=-rad(108) if nose else -j*rad(90)
    pin('Trunnion',a-bearing,a+bearing,.097,'steel')
    for sign in (-1,1):
        tr=a+sign*bearing*.88
        pin('Bearing web',tr,P(X(tr.x),tr.y,2.605),.064,'steel')
    root=None
    if nose:
        root='kneel_'+tag
        joint(root,a,YAX,-KNEE,'loading','gear',motion=PULL)
        pin('Trunnion sleeve',a-bearing*.57,a+bearing*.57,.117,'alloy',root)
    joint(key,a,axis,pivot,'gear','gear',root,motion=FOLD)
    def arm(t):return a.lerp(b,t)
    for lo,hi,size,mat in [(0,.49,.095,'control'),(.125,.176,.111,'steel'),
                            (.381,.399,.112,'steel'),(.453,.515,.115,'alloy')]:
        ring('Upper barrel',arm(lo),arm(hi),size,.087 if size==.095 else .093,mat,key)
    lower=key
    if not nose:
        # Take up a short stroke before the twin tyres roll inwards.
        # The outer tyre is the lowest point early in retraction.
        unload='shorten_'+tag
        curve=[(0,0),*phase(2,14),(23/60,1),*((t,1-v) for t,v in phase(24,36)),(1,0)]
        joint(unload,a,YAX,0,'gear','gear',key,motion=curve)
        d.RIG[unload]['travel']=tuple((a-b)*(.124/(a.z-b.z)))
        ring('Metering collar',arm(.371),arm(.397),.085,.081,'steel',unload)
        # All rows stay on the ground when the fuselage inclines. Each
        # stroke is about the centre axle, not a pitch of the wheel group.
        lower='oleo_'+tag
        joint(lower,a,YAX,0,'loading','gear',unload,motion=TELESCOPE)
        d.RIG[lower]['travel']=tuple((a-b)*((MAIN-s)*math.tan(ANGLE)/(a.z-b.z)))
    pin('Piston',arm(.309),arm(.817),.069,'chrome',lower,22)
    pin('End collar',arm(.733),arm(.773),.09,'steel',lower,22)
    low=lower
    if steering:
        low='steer_'+tag
        joint(low,arm(.789),ZAX,rad(steering),'steer','gear',lower)
    pin('Fork',arm(.789),arm(1),.101,'steel',low,22)
    cross=Vector((0,gap*.514,0))
    pin('Axle',b-cross,b+cross,.084,'steel',low,22)
    for sign in (-1,1):
        t=Vector((0,.045*sign,0))
        rail('Torque link',[arm(.736)+t,arm(.758)+t+Vector((-.132 if nose else -.194,0,0)),arm(.813)+t],
                .018,'steel','gear',lower)
    wheel='wheel_'+tag
    joint(wheel,b,YAX,tau,'wheels','gear',low)
    for i in (-1,1):
        at=b+Vector((0,i*gap/2,0))
        if not nose:
            pin('Brake pack',b+Vector((0,.198*i,0)),b+Vector((0,.266*i,0)),.224,'dusk',low,32)
            # Fixed brake lines travel with each steering fork, not with the spinning rim.
            def hose(u,x,side):return arm(u)+Vector((x,side*i,0))
            rail('Metered brake line',[hose(.79,.061,.052),hose(.865,.106,.064),
                hose(.909,.137,.105),hose(.909,.14,.202)],.011,'dusk','gear',low)
            pin('Brake union',hose(.909,.14,.144),hose(.909,.14,.192),.02,'chrome',low,n=6)
        braked_wheel('Nose' if nose else 'Main',at,wheel,r,w/1.023,cap=.02)
    if not nose:drag_link(tag,a,b,j)

def drag_link(tag,a,b,j):
    # Planar two-bar stay in a plane forward of the cylinder.
    pivot=a+Vector((.277,0,0))
    foot=Vector((.601,.741))
    lug=Vector(((b.y-a.y)*.28*j,-.28*(a.z-b.z)))
    def pos(p):return pivot+Vector((0,j*p.x,p.y))
    shaft=.641
    def solve(t):
        x=-t*pi/2
        pt=Vector((lug.x*cos(x)-lug.y*sin(x),lug.x*sin(x)+lug.y*cos(x)))
        beam=pt-foot
        h=(shaft*shaft/beam.length_squared-.25)**.5
        return (pt+foot)*.5+Vector((-beam.y,beam.x))*h,pt
    kn=solve(0)[0]
    pin('Stay mount',pos(foot),pos(foot)+Vector((0,0,.155)),.054)
    pin('Drag tongue',a.lerp(b,.28)+Vector((.091,0,0)),pos(lug),.042,'steel','gear_'+tag)
    for i,base in enumerate((foot,lug)):
        path=[]
        for t,f in STROKE:
            k,end=solve(f)
            u=kn-base
            v=k-(end if i else base)
            ang=math.atan2(u.x*v.y-u.y*v.x,u.dot(v))+(pi/2*f if i else 0)
            path.append((t,ang))
        key='brace_'+tag+str(i)
        joint(key,pos(base),(j,0,0),1,'gear','gear','gear_'+tag if i else None,
              motion=[(0,0),*path,(1,path[-1][1])])
        pin('Drag brace',pos(base),pos(kn),.033,'alloy',key)
        for p in [base,kn] if not i else [base]:
            dx=Vector((.053,0,0))
            pin('Knee' if p==kn else 'Stay bush',pos(p)-dx,pos(p)+dx,.043,'chrome',key)

def stow(j,side):
    """Ten separate curved gates, lower seals close again with gear down."""
    for i in range(5):
        s=MAIN+PITCH*(i-2)
        tag=side+str(i)
        a,b=s-PITCH/2+.004,s+PITCH/2-.004
        running(tag,s,j*TRACK,steering=[9,4.5,0,0,0][i])
        name='lower_'+tag
        joint(name,lower(j,s,LOW),XAX,-j*rad(84),'gear','gear',motion=SHUT)
        shell('Lower door',lambda s,y,h:lower(j,s,y,h),a,b,LOW+.005,JOIN-.005,'control',name)
        name='upper_'+tag
        joint(name,P(s,j*JOIN,ARC),XAX,j*rad(50),'gear','gear',motion=LATCH)
        shell('Upper door',lambda s,q,h:roll(j,s,q,h),a,b,.003,CUT-.002,'control',name,n=34)
        strip('Top overlap',[[P(x,j*(JOIN+u),ARC-R+.038) for u in (-.042,.027)] for x in (a-.003,b+.003)],'slate','gear',name)
        # Structural returns at the fore and aft lips of the moving sector.
        for x in (a+.095,b-.095):
            rail('Rolled reinforcement',[roll(j,x,v,.042) for v in span(.025,CUT-.015,31)],
                 .024,'primer','gear',name)
        for x in (a+.18,b-.18):
            rail('Keel rib',[lower(j,x,v,.036) for v in span(LOW+.1,JOIN-.085,17)],.021,'primer','gear','lower_'+tag)
    # A common roof and fixed side wall above the curved shutter track.
    a,b=M0,M1
    plate('Main roof',a,b,j*LOW,j*4.836,2.562,2.613,'dusk')
    strip('Main inner wall',[[P(u,j*(LOW-.008),z) for z in (lower_z(LOW),2.595)] for u in (a-.03,b+.03)],'primer','gear')
    strip('Drum wall',[[roll(j,u,t,.108) for t in span(CUT-.08,rad(129),32)] for u in (a,b)],'primer','gear')
    # Backing strips stop light through the butt joints without binding.
    for x in span(a,b,5):
        strip('Ring land',[[roll(j,u,q,.092) for q in span(-.028,CUT+.08,28)]
              for u in (x-.056,x+.056)],'slate','gear')
        strip('Keel land',[[lower(j,u,q,.092) for q in span(LOW,JOIN+.041,18)]
              for u in (x-.056,x+.056)],'slate','gear')
    for s in (a-.008,b+.008):
        seq=[lower(j,s,y) for y in span(LOW,JOIN,24)]+[roll(j,s,u) for u in span(0,CUT,36)[1:]]
        mesh('Wheel frame',seq+[P(s,j*EDGE,2.613),P(s,j*(LOW-.017),2.613),P(s,j*(LOW-.017),lower_z(LOW))],[tuple(range(len(seq)+3))],'primer','gear',smooth=False)
    strip('Ring transom',[[P(u,j*v,2.613) for u in (a,b)] for v in (4.81,EDGE-.074)],'dusk','gear')
    strip('Inner return',[[P(u,j*v,lower_z(v)+.073) for u in (a,b)] for v in (LOW-.02,LOW+.042)],'dusk','gear')
    strip('Upper return',[[roll(j,u,t,.082) for u in (a,b)] for t in (CUT-.056,CUT+.024)],'dusk','gear')


def chin(s,y):
    return 2.065-.056*(s-7.52)+.064*(y/1.77)**2

def nose(side,j,cap=None):
    ledge=2.603 if cap else 2.637
    tag='N'+side
    y=j*NY
    running(tag,NOSE,y,True,steering=56)
    for i,sign in enumerate((-1,1)):
        lip=y+sign*NW
        # The forward pair closes round the deployed strut. The side
        # shoulder doors remain attached to the inside of the visor.
        for aft in (False,True):
            a,b=(F0,F1) if aft else (N0,N1)
            key=('cuff_' if aft else 'cover_')+tag+str(i)
            k=sign*rad(89)
            p0=P(a,lip,chin(a,lip)-.023)
            p1=P(b,lip,chin(b,lip)-.023)
            joint(key,p0,p0-p1,k,'gear','gear',None if aft else cap,motion=SHUT)
            def patch(u,v,left,right,dz=0,hinge=key):
                shell('Fork door' if aft else 'Visor leaf',lambda s,r,h:P(s,r,chin(s,r)+dz+h),
                      u,v,left,right,'control',hinge,n=10)
            tip=y+.006*sign
            if aft:
                # With gear down the skins sit almost flush, leaving a
                # U-shaped relief around the barrel. A short overlapping
                # shutter fills it only after the leg is stowed.
                notch=y+sign*.168
                aft_edge=NOSE+.181
                patch(a+.005,aft_edge,lip-sign*.005,notch)
                patch(aft_edge,b-.005,lip-sign*.005,tip)
                leaf='insert_'+tag+str(i)
                joint(leaf,p0,p0-p1,0,'gear','gear',key,
                      motion=[(0,1),*((t,1-v) for t,v in phase(50,59)),(1,0)])
                d.RIG[leaf]['travel']=(0,sign*.178,.012)
                patch(a+.006,aft_edge+.025,y+sign*.193,tip,.034,leaf)
                for u in (a+.049,aft_edge-.052,b-.081):
                    lim=y+sign*(.439 if u<aft_edge else .049)
                    pin('Chin rib',P(u,lim,chin(u,lim)+.032),P(u,lip-.062*sign,chin(u,lip)+.032),
                        .017,'primer',key)
            else:
                patch(a+.005,b-.005,lip-sign*.005,tip)
                for u in span(a+.05,b-.05,4):
                    pin('Chin rib',P(u,tip+.048*sign,chin(u,tip)+.033),
                          P(u,lip-.062*sign,chin(u,lip)+.033),.017,'primer',key)
        # The fore wall swings with the visor. A fixed outboard rebate
        # backs the vertical joint but stays clear of the moving panel.
        strip('Front well rebate',[[P(s,lip+sign*.015,z) for z in (chin(s,lip),ledge)]
                     for s in (N1-.026,F0+.026)],'primer','gear')
        for a,b,h,key in [(N0-.02,N1,3.532,cap),(F0,F1+.02,ledge,None)]:
            strip('Front well',[[P(u,lip+sign*.005,z) for z in (chin(u,lip),h)]
                         for u in span(a,b,12)],'primer','gear',key)
            strip('Chin lip',[[P(u,v,chin(u,v)+.105) for v in [lip+.006*sign,lip-.047*sign]]
                         for u in span(a,b,12)],'dusk','gear',key)
    for a,b,key in [(N0-.010,N0+.033,cap),(F1-.033,F1+.010,None)]:
        strip('Well corner',[[P(s,v,chin(s,v)+.083) for v in span(y-NW-.01,y+NW+.01,17)]
                for s in (a,b)],'dusk','gear',key)
    for s,h,key in [(N0-.007,3.532,cap),(F1+.007,ledge,None)]:
        strip('Front rib',[[P(s,v,z) for z in (chin(s,v),h)] for v in span(y-NW-.02,y+NW+.02,11)],'primer','gear',key)
    plate('Chin roof',N0,N1,y-NW,y+NW,3.447,3.49,'primer',cap)
    plate('Strut plate',F0,F1,y-NW,y+NW,2.557,2.597,'primer')
    strip('Forward well back',[[P(N1-.003,v,z) for z in (2.565,3.49)] for v in span(y-NW-.009,y+NW+.009,11)],'primer','gear',cap)
    for sign in (-1,1):
        pin('Torque bearing',P(NOSE+.1,y+sign*.111,2.4),
              P(NOSE+.401,y+sign*.111,2.561),.026,'alloy')

    jack(j,side)

def jack(j,side):
    # With the visor raised but the intermediate ramp still folded,
    # two jacking shoes extend first. Pitch begins once both have landed.
    s,y=10.573,j*2.139
    height=1.807
    stop=.003
    origin=P(s,y,height)
    ring('Jack body',P(s,y,2.565),P(s,y,1.992),.151,.135,'steel',None)
    plate('Jack end',s-.161,s+.161,y-.161,y+.161,2.557,2.603,'dusk')
    def support(f):
        a=inclination(f)
        dz=(MAIN-s)*math.tan(a)+.635*(1-1/cos(a))
        return (height-stop-dz)/(height-stop)
    travel=[(0,0),*phase(9,19),*((t,support(f)) for t,f in PULL[1:])]
    for i in range(4):
        k=f'lift_{side}{i}'
        joint(k,origin,YAX,0,'loading','gear',motion=travel)
        d.RIG[k]['travel']=(0,0,-(height-stop)*(i+1)/4)
        r=.131-i*.018
        ring('Jack tube',P(s,y,2.55-.012*i),P(s,y,2.002-.035*i),r,r-.013,
             'chrome' if i%2 else 'alloy',k)
    pivot=P(s,y,height+.072)
    q='shoe_'+side
    joint(q,pivot,YAX,-ANGLE,'loading','gear',k,motion=TILT)
    # Round pressed sole with turned-up edge and radial webs, seen on
    # UR-82029 in Linz. The loading pad moves with the final sleeve.
    strip('Pad',[[P(s+r*cos(t),y+r*sin(t),height+dz) for t in span(0,tau,40)[:-1]]
            for r,dz in [(.058,0),(.309,0),(.323,.009),(.326,.025),(.32,.033),
                         (.304,.033),(.30,.024),(.116,.029),(.098,.037),(.058,.037)]],
          'alloy','gear',q,True,True)
    for az in span(0,tau,8)[:-1]:
        dx,dy=cos(az),sin(az)
        mesh('Pad rib',[P(s+dx*r-dy*d,y+dy*r+dx*d,height+dz)
                for d in (-.009,.009) for r,dz in ((.082,.026),(.299,.021),(.297,.036),(.091,.059))],
                grid_faces(2,4),'steel','gear',q,False)
    cross=Vector((0,.135,0))
    pin('Ankle',pivot-cross,pivot+cross,.042,'alloy',q)
    for sign in (-1,1):
        u=pivot+Vector((0,sign*.108,0))
        for dx in (-.17,.17):
            pin('Foot stay',u,u+Vector((dx,0,-.037)),.022,'steel',q)

def animate_ruslan():
    """Extend the 5 s flight / ground cycle with a separate kneel cycle."""
    from transport_parts import animate,linear_gear_motion
    animate()
    def times(curve):
        return [(0,0)]+[(5+1.8*t,v) for t,v in curve]+[(9-1.8*t,v) for t,v in reversed(curve)]
    for joint in d.RIG.values():
        ch=joint['channel']
        if ch not in ('cabin_doors','cargo_aft','loading'):continue
        obj=joint['object']
        obj.animation_data_clear()
        seq=joint.get('motion',[(0,0),(1,1)])
        # The folding rear bulkhead and its sliding extension have
        # different key counts. Keep all offsets at subframe precision.
        curve=times(seq) if ch=='loading' else ([(0,0)]+
            [(3.24+.74*t,v) for t,v in seq]+[(5-.74*t,v) for t,v in reversed(seq)])
        c.keyframe_joint(joint,curve)
        if 'travel' in joint:
            for t,v in curve:
                obj.location=Vector(joint['pivot'])+Vector(joint['travel'])*v
                obj.keyframe_insert('location',frame=1+60*t)
        linear_gear_motion(obj)
    # Pivot the entire airframe about the middle pair of main-gear axles.
    # Do not bake world tilt into the local axes of the landing gear.
    root=bpy.data.objects.new('Loading attitude',None)
    bpy.context.collection.objects.link(root)
    root.location=P(MAIN,0,.635)
    bpy.context.view_layer.update()
    inverse=root.matrix_world.inverted()
    for obj in list(d.OBJECTS)+[r['object'] for r in d.RIG.values()]:
        if obj.parent is None:
            obj.parent=root
            obj.matrix_parent_inverse=inverse
    c.keyframe_joint(dict(object=root,axis=YAX,angle=ANGLE),times(TILT))
    linear_gear_motion(root)
    return 541


def fixture():
    """Build just the gear in the scratch area. Never replace the aircraft."""
    from build_an8 import LABELS
    from build_an70 import configure
    configure()
    d.X=X
    d.ROOT=Path(__file__).resolve().parents[1]/'models_src/qa317/ruslan'
    c.SCALE=12/L
    (d.ROOT/'models/blender').mkdir(exist_ok=True,parents=True)
    d.M['primer']=c.material('primer',(.236,.305,.187),.3)
    joint('visor',P(6.735,0,7.914),YAX,-rad(96),'loading','fuselage',motion=[*phase(0,17),(1,1)])
    for j,t in SIDES:
        stow(j,t)
        nose(t,j,'visor')
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    labels=dict(LABELS,loading=('裝載前傾','Kneel','機首下げ'))
    controls=[(k,tr(*labels[k]),-1 if k=='steer' else 0) for k in ('gear','wheels','steer','loading')]
    d.export_model('an124','an124','Isolated An-124 gear fixture',controls,
                   dict(gear=P(MAIN,4,.73)),animate_ruslan,takeoff={"tilt":TILT})

if __name__=='__main__':
    fixture()
