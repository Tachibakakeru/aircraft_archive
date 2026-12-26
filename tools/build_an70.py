"""An-70 second prototype UR-NTK, prior to the additional nose sensor.

Stations aft of radome in metres. See fleet44_references.json for technical
data. Hidden hinges and internal structure are reconstructed for exhibition.
"""
from functools import lru_cache
from airframe_parts import *
from build_an8 import rail,LABELS,SIDES,XAX,YAX,ZAX
from transport_parts import animate, braked_wheel
from antonov_tails import tail_unit
from fleet44 import TYPES

L,B,H=TYPES['an70'].size
NOSE,MAIN,TRACK=4.46,18.44,2.605
N0,N1,NW=3.69,6.85,.869
M0,M1,MW=16.106,21.51,.689
START,FLOOR=7.95,1.684
RAMP,END=START+18.60,33.79
HW=2.024
# nose, radius, widest point, keel and crown
SKIN=[
 (0,.015,2.933,2.908,2.949),(.091,.238,2.964,2.752,3.173),
 (.31,.496,3.006,2.578,3.426),(.649,.729,3.066,2.376,3.747),
 (1.089,.961,3.129,2.2,4.086),(1.774,1.27,3.226,1.991,4.551),
 (2.288,1.516,3.341,1.882,4.834),(3.202,1.956,3.536,1.701,5.646),
 (3.679,2.134,3.636,1.615,5.935),(4.76,2.394,3.753,1.48,6.291),
 (6.66,2.639,3.842,1.299,6.542),(9.46,2.734,3.869,1.131,6.648),
 (12.,2.744,3.861,1.103,6.681),(21.,2.744,3.861,1.103,6.681),
 (24.,2.722,3.885,1.144,6.706),(RAMP,2.666,3.954,1.252,6.725),
 (28.5,2.589,4.261,1.853,6.753),(30.,2.481,4.579,2.492,6.764),
 (32.,2.299,4.987,3.304,6.771),(END,2.098,5.358,4.071,6.772),
 (34.81,1.861,5.529,4.39,6.764),(36.66,1.393,5.835,4.967,6.762),
 (38.32,1.051,6.103,5.522,6.718),(39.47,.802,6.226,5.812,6.626),
 (40.05,.55,6.257,5.913,6.584),(40.49,.254,6.263,6.069,6.437),
 (L,.024,6.256,6.233,6.285)]
def X(s):return L/2-s
def P(s,y,z):return Vector((X(s),y,z))
def block(name,a,b,l,r,bottom,top,mat='steel',part='fuselage',key=None):
    mesh(name,[P(s,y,z) for s in (a,b) for y,z in ((l,bottom),(r,bottom),(r,top),(l,top))],
         grid_faces(2,4),mat,part,key,False)
def pin(name,a,b,r,mat='steel',part='gear',key=None,n=14):
    rod(name,P(*a),P(*b),r,mat,part,key,n)
@lru_cache(None)
def dims(s):return tuple(c.profile(SKIN,s))
def keel_exp(s):
    x=min(1,max(0,(s-4.6)/3),max(0,(35-s)/5))
    return 2+4.5*x*x*(3-2*x)
def point(s,theta,j,h=0):
    w,z,b,t=dims(s)
    dz=(t-z+h)*sin(theta) if theta>=0 else -(z-b+h)*math.sqrt(max(0,1-cos(theta)**keel_exp(s)))
    return P(s,j*(w+h)*cos(theta),z+dz)
def phi(s,z):
    _,m,b,t=dims(s)
    if z>=m:return math.asin(min(1,(z-m)/(t-m)))
    return -math.acos(max(0,1-((m-z)/(m-b))**2)**(1/keel_exp(s)))
def wall(s,z,j,h=0):
    p=point(s,phi(s,z),j)
    return p+Vector((0,j*h,0))
def bottom(s,y):
    w,z,b,_=dims(s)
    return z-(z-b)*math.sqrt(1-abs(y/w)**keel_exp(s))
def lettering(text,s0,z0,width,height,j,mat):
    # Convert Blender's bundled regular font into strokes on the curved skin.
    font=bpy.data.curves.new('Stencil','FONT')
    font.body=text
    font.resolution_u=3
    ob=bpy.data.objects.new('Stencil',font)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.update()
    src=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    x,y=zip(*[v.co.xy for v in src.vertices])
    def mapped(a,b):
        h=(b-min(y))/(max(y)-min(y))
        s=s0+j*(width*((a-min(x))/(max(x)-min(x))-.5)+.136*height*h)
        return wall(s,z0+height*h,j,.034)
    mesh('Identity '+text,[mapped(a,b) for a,b in zip(x,y)],[tuple(p.vertices) for p in src.polygons],mat,'fuselage',smooth=False)
    bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.curves.remove(font)

def port(s,z,j,r,key=None):
    for scale,layer,mat in [(1.14,.021,'steel'),(1,.027,'gasket'),(.872,.032,'port')]:
        strip('Cabin glazing',[[wall(s+r*f*cos(t),z+r*f*sin(t),j,layer)
               for t in span(0,tau,30)[:-1]] for f in [scale,.77*scale,.44*scale,.006]],mat,'fuselage',key,True)

def configure():
    reset(L,'blue')
    for k,rgb in dict(blade=(.029,.042,.059),steel=(.292,.34,.387),chrome=(.614,.686,.734),
              alloy=(.571,.632,.689),control=(.766,.809,.844),rubber=(.019,.022,.026),
              dusk=(.134,.163,.19),slate=(.119,.197,.308),graphite=(.058,.073,.089),
              azure=(.02,.184,.531),navy=(.008,.056,.239),gasket=(.011,.018,.029),
              port=(.019,.073,.104),lamp=(.943,.922,.867)).items():
        d.M[k]=c.material(k,rgb,.562 if k in ('chrome','steel') else .17)
    d.X=X

STROKE=[((10+i)/60,t*t*(3-2*t)) for i in range(41) for t in (i/40,)]
FOLD=[(0,0),*STROKE,(1,1)]
LATCH=[(0,1),(51/60,1),(54/60,.79),(59/60,.037),(1,0)]


def leg(tag,ax,y):
    # Main pivot in front of axle, so each wheel sweeps into its own
    # station in the pod. The stay scissors between the inboard brake faces.
    nose=tag=='N'
    dx,h,theta=(0.,2.226,rad(94)) if nose else (.456,1.652,rad(72))
    s=ax-dx
    key='gear_'+tag
    joint(key,P(s,y,h),YAX,theta,'gear','gear',motion=FOLD)
    block('Bearing web',s-.066,s+.066,y-.075,y+.075,h,3.09 if nose else 2.465,'steel','gear')
    pin('Bearing',(s,y-.092,h),(s,y+.092,h),.076)
    def arm(t):return P(s+t*dx,y,h-t*(h-.56))
    def seg(a,b,r,m):
        rod('Upper barrel',arm(a),arm(b),r,m,'gear',key,22)
    seg(0,.524,.083,'control')
    seg(.481,.849,.058,'chrome')
    for f in [.171,.448,.492]:seg(f,f+.035,.097,'steel')
    low=key
    if nose:
        low='steer'
        joint(low,arm(.717),ZAX,rad(55),'steer','gear',key)
    rod('Fork',arm(.797),arm(1),.079,'steel','gear',low,20)
    pin('Axle',(ax,y-.407,.56),(ax,y+.407,.56),.067,'alloy','gear',low)
    for j,t in SIDES:
        rail('Scissors',[arm(.51)+Vector((.031,j*.065,0)),arm(.663)+Vector((.168,j*.074,0)),
             arm(.78)+Vector((.016,j*.056,0))],.018,'dusk','gear',key)
    wheel='wheel_'+tag
    joint(wheel,arm(1),YAX,tau,'wheels','gear',low)
    for j,t in SIDES:
        braked_wheel(t,P(ax,y+j*.36,.56),wheel,.56,.45/1.026,cap=.013)
    # Solve the pins of the drag brace in a local aft/up plane.
    base=Vector((.72 if nose else .585,.37))
    root=Vector((.184+dx*.39,-.39*(h-.56)))
    size=(base-root).length*.52
    def linkage(f):
        a=f*theta
        end=Vector((root.x*cos(a)-root.y*sin(a),root.x*sin(a)+root.y*cos(a)))
        v=end-base
        elbow=(base+end)*.5-Vector((-v.y,v.x))*math.sqrt(size**2/v.length_squared-.25)
        return elbow,end
    def at(v):return P(s+v.x,y,h+v.y)
    k=linkage(0)[0]
    for i,node in enumerate([base,root]):
        kr='brace_'+tag+str(i)
        path=[]
        for t,f in STROKE:
            knee,b=linkage(f)
            u=k-node
            v=knee-(b if i else node)
            a=math.atan2(u.x*v.y-u.y*v.x,u.dot(v))-(theta*f if i else 0)
            while path and path[-1][1]-a>pi:a+=tau
            while path and a-path[-1][1]>pi:a-=tau
            path.append((t,a))
        joint(kr,at(node),YAX,1,'gear','gear',key if i else None,
              motion=[(0,0),*path,(1,path[-1][1])])
        rod('Side stay',at(node),at(k),.031,'steel','gear',kr)
        cross=Vector((0,.073,0))
        rod('Link bush',at(node)-cross,at(node)+cross,.041,'chrome','gear',kr)
    rod('Knee',at(k)-cross,at(k)+cross,.034,'alloy','gear','brace_'+tag+'0')
    rod('Side lug',arm(.39),at(root),.042,'alloy','gear',key)
    rod('Stay mount',at(base),P(s+base.x,y,3.093 if nose else 2.465),.038,'steel','gear')

def nose_bay():
    a,b,w,h=N0,N1,NW,3.081
    block('Nose roof',a,b,-w,w,h,h+.03,'dusk','gear')
    for s in [a,b]:
        strip('Bay head',[[P(s,u,z) for z in (bottom(s,u),h)] for u in span(-w,w,31)],'dusk','gear')
        strip('Nose lip',[[P(x,y,bottom(x,y)+.088) for x in (s-.083,s+.083)]
              for y in span(-w,w,31)],'graphite','gear')
    for j,side in SIDES:
        lip=j*w
        strip('Bay wall',[[P(s,lip,z) for z in (bottom(s,w),h)] for s in span(a,b,37)],'dusk','gear')
        strip('Hinge rail',[[P(s,j*u,bottom(s,u)+.102) for u in (w-.088,w+.011)]
              for s in span(a,b,39)],'steel','gear')
        for s in span(a+.13,b-.13,7):
            pin('Bay rib',(s,lip,bottom(s,w)+.151),(s,lip,h),.019)
        key='cover_N'+side
        p,q=[P(s,lip,bottom(s,w)-.048) for s in (a,b)]
        joint(key,p,q-p,rad(101),'gear','gear',probe=P(a,0,bottom(a,0)),want=(0,0,-1),
              motion=[(0,1),(51/60,1),(54/60,.42),(57/60,0),(1,0)] if j==1 else
                     [(0,1),(54/60,1),(57/60,.63),(59/60,.158),(1,0)])
        def pt(s,r,d):return P(s,j*r,bottom(s,r)+d)
        strip('Nose leaf',[[pt(s,r,z) for z,rs in ((0,span(.011,w-.019,22)),
                 (.028,span(w-.019,.011,22))) for r in rs]
                 for s in span(a+.021,b-.021,44)],'alloy','gear',key,True,True)
        if j==1:
            strip('Rebate',[[pt(s,r,.066) for r in (-.041,.063)] for s in span(a+.021,b-.021,29)],
                  'graphite','gear',key)
        for s in span(a+.241,b-.241,5):
            rail('Inner arch',[pt(s,r,.031) for r in span(.088,w-.096,16)],.014,'steel','gear',key)

def pod(j,tag):
    # The lower contour is also the guide for the sliding external shield.
    # It stays outside the pressure shell as the wheel passes underneath.
    a,b,y=M0,M1,TRACK
    h,r=1.794,.982
    alpha=math.asin((MW+.042)/r)
    def arc(s,u,off=0):return P(s,j*(y+(r+off)*sin(u)),h-(r+off)*cos(u))
    rim=math.asin(MW/(r-.096))
    def sill(t):return h-math.sqrt((r-.096)**2-t**2)
    # Pod shoulder tapers into the underside before the ramp.
    def station(s):
        return c.profile([(10.22,.044,2.361,1.655),(10.45,.357,2.417,1.713),
             (11.11,.642,2.517,1.776),(13.97,.933,2.59,1.79),(a,1,y,h),
             (b,1,y,h),(23.13,.874,2.572,1.814),(24.52,.636,2.493,1.916),
             (25.38,.421,2.427,2.016),(26.571,.047,2.286,2.156)],s)
    def rib(s,u):
        m,w,z=station(s)
        return P(s,j*max(2.004,w+m*.886*sin(u)),z-m*.886*cos(u))
    for l,u in ((10.22,a),(a,b),(b,26.571)):
        ts=span(rim,pi+.719,44) if l==a else span(0,tau,68)[:-1]
        strip('Pod crown',[[rib(s,t) for t in ts] for s in span(l,u,61)],'alloy','fuselage',closed=l!=a)
    for s in (10.22,26.571):
        mesh('Pod tip',[rib(s,t) for t in span(0,tau,40)[:-1]],[tuple(range(40))],'alloy','fuselage')
    for s in [11.47,13.59,15.46,21.98,23.06,24.69]:
        rail('Pod seam',[rib(s,t) for t in span(0,pi,32)],.009,'steel')
    for sign in (-1,1):
        v=y+MW*sign
        top=2.464 if sign<0 else 2.326
        strip('Bay wall',[[P(s,j*v,z) for z in (sill(MW),top)] for s in (a,b)],'dusk','gear')
        if sign<0:
            strip('Keel return',[[P(s,j*v,z) for z in (bottom(s,v),sill(MW))]
                  for s in span(a,b,22)],'alloy','gear')
        strip('Closed stop',[[arc(s,sign*u,-.093) for u in span(alpha-.045,rim+.05,8)] for s in (a,b)],'dusk','gear')
    block('Well roof',a,b,j*(y-MW),j*(y+.543),2.456,2.484,'dusk','gear')
    for s in (a,b):
        strip('Bay head',[[P(s,j*(y+d),z) for z in (sill(d),min(2.474,h+math.sqrt(.884**2-d**2)))]
              for d in span(-MW,MW,32)],'dusk','gear')
        strip('Edge seal',[[arc(s+d,u,-.066) for d in (-.081,.081)] for u in span(-alpha,alpha,39)],'graphite','gear')
        strip('Pressure return',[[point(s,t,j),P(s,j*(y-MW),point(s,t,j).z)]
              for t in span(-math.acos((y-MW)/dims(s)[0]),phi(s,2.55),19)],'steel','fuselage')
    k='cover_'+tag
    joint(k,P(a,j*y,h),XAX,j*rad(93),'gear','gear',motion=LATCH)
    strip('Rolling shield',[[arc(s,u,d) for d,us in [(0,span(-alpha,alpha,42)),
            (-.021,span(alpha,-alpha,42))] for u in us] for s in span(a+.017,b-.017,38)],'alloy','gear',k,True,True)
    for s in span(a+.109,b-.109,10):
        rail('Sliding rib',[arc(s,u,-.026) for u in span(-alpha+.034,alpha-.034,24)],.014,'steel','gear',k)
    for i in range(3):
        leg(tag+str(i),MAIN+(i-1)*1.50,j*TRACK)


def stripe(s):
    return c.profile([(.01,2.893),(2.,2.79),(7.,2.774),(19.,2.784),(25.,2.81),
        (27.,2.913),(29.,3.26),(31.,3.954),(33.,4.738),(35.,5.422),(38.,6.08)],s)[0]

def shell(j):
    # Hatched apertures go through the pressure shell, even beneath the
    # blue cheatline. Work from the same developed panel on both sides.
    doors=[(8.91,9.578,4.04,5.395),(21.943,22.664,4.09,5.445),
           (23.314,24.132,2.697,3.956)]
    if j==1:doors.append((6.877,7.862,1.796,3.649))
    cuts=sorted(set([0,.31,1.089,2.288,N0,N1,10.22,M0,M1,RAMP,28.5,30.,32.,END,36.66,38.,L]+
                    [v for door in doors for v in door[:2]]))
    def band(ss,lo,hi,door=None):
        # Trim the stripe to the movable door, without a second layer
        # fixed to the sill. Split the top and bottom paint on the boundary.
        def cell(low,high,mat,n,h=0):
            strip('Hatch skin' if door else 'Pressure shell',[[point(s,u,j,h)
                  for u in span(low(s),high(s),n)] for s in ss],mat,'fuselage',door)
        s=ss[len(ss)//2]
        if .31<=s<38 and lo(s)<phi(s,stripe(s))<hi(s):
            def edge(s):return phi(s,stripe(s))
            def blue(s):return phi(s,stripe(s)+.105*min(1,(s-.27)/3,(38.5-s)/6))
            cell(lo,edge,'alloy',31)
            cell(edge,blue,'navy',4)
            cell(blue,hi,'white',42)
        else:cell(lo,hi,'white' if point(s,lo(s),j).z>stripe(s) or s<.31 or s>=38 else 'alloy',39)
    for a,b in zip(cuts,cuts[1:]):
        def low(s):
            if a==N0:return -math.acos(NW/dims(s)[0])
            if M0<=a<M1:return phi(s,2.534)
            if RAMP<=a<END:return -math.acos(HW/dims(s)[0])
            return -pi/2
        ss=span(a,b,max(10,math.ceil((b-a)/.11)))
        top=lambda s:pi/2
        door=next((item for item in doors if a==item[0]),None)
        if door:
            _,_,h0,h1=door
            band(ss,low,lambda s:phi(s,h0))
            band(ss,lambda s:phi(s,h1),top)
            k='door_'+('L' if j>0 else 'R')+str(doors.index(door))
            c0=wall(a,min(h1,max(h0,dims(a)[1])),j,.112)
            # Hinges outside the mould line let the curved leaf swing clear.
            joint(k,c0,ZAX,-j*rad(91),'cabin_doors','fuselage')
            xs=span(a+.026,b-.026,15)
            band(xs,lambda s:phi(s,h0+.025),lambda s:phi(s,h1-.025),k)
            for s in (xs[0],xs[-1]):
                rail('Hatch edging',[wall(s,z,j) for z in span(h0+.026,h1-.026,21)],.016,'steel','fuselage',k)
            for z in (h0+.026,h1-.026):
                rail('Hatch edging',[wall(s,z,j) for s in xs],.016,'steel','fuselage',k)
            for z in (h0+.321,h1-.319):
                pin('Knuckle',(a,c0.y,z-.081),(a,c0.y,z+.081),.042,'alloy','fuselage',k)
                rod('Hinge strap',wall(a+.055,z,j,.034),P(a,c0.y,z),.026,'steel','fuselage',k)
            port((a+b)/2,h1-.417,j,.105,k)
            rod('Hatch latch',wall(b-.173,h1-.586,j,.036),wall(b-.054,h1-.586,j,.041),.021,'dusk','fuselage',k)
            for u in (a,b):
                strip('Hatch reveal',[[wall(u,z,j),P(u,j*1.87,z)] for z in span(h0,h1,18)],'steel','fuselage')
            for z in (h0,h1):
                strip('Hatch sill',[[wall(s,z,j),P(s,j*1.87,z)] for s in ss],'steel','fuselage')
        else:band(ss,low,top)
        if M0<=a<M1:
            strip('Keel',[[P(s,j*y,bottom(s,y)) for y in span(0,TRACK-MW,20)] for s in ss],'alloy','fuselage')
        if RAMP<=a<END:
            strip('Ramp cheek',[[point(s,low(s),j),P(s,j*HW,chord(s)+.064)] for s in ss],'alloy','fuselage')
    for s in (0,L):
        mesh('Pressure cap',[point(s,t,j) for t in span(-pi/2,pi/2,30)],[tuple(range(31))],'white','fuselage')
    for s,z,r in ((5.477,4.459,.395),(12.68,3.189,.099),(25.02,4.355,.082),(30.97,5.23,.085)):
        port(s,z,j,r)
    lettering('ANTONOV  70',5.875,3.183,1.761,.204,j,'navy')
    lettering('UR-NTK',27.116,4.471,2.292,.456,j,'navy')
    for z,m in [(4.168,'gold'),(4.312,'azure')]:
        strip('Flag',[[wall(s,h,j,.024) for h in (z,z+.144)] for s in span(6.369,7.064,10)],m,'fuselage')
    for s in (12.326,13.226):
        strip('Prop warning',[[point(x,t,j,.017) for t in span(-.384,.682,28)] for x in (s-.033,s+.033)],'red','fuselage')

def cockpit(j):
    # Three flat-sided windscreens per crew position, distinct from
    # An-22's lower glazing gallery. Use the crown tangent at the centre bar.
    for q in [
        [(2.173,1.554),(2.376,1.019),(3.225,1.103),(3.044,1.553)],
        [(2.455,.98),(3.169,.662),(3.711,.833),(3.283,1.068)],
        [(3.267,.631),(4.199,.471),(4.21,.747),(3.792,.81)]]:
        pane('Flight deck glass',lambda s,u,h:point(s,u,j,h),q,'windshield',radius=.066,off=.027)
    rail('Wiper',[point(2.187,1.245,j,.046),point(2.541,1.286,j,.063),
                       point(2.834,1.331,j,.063)],.017,'steel','windshield')
    rail('Pitot',[point(3.524,.041,j,.01),point(3.516,.043,j,.188),
          point(3.516,.043,j,.188)+Vector((.387,0,.031))],.021,'chrome','cockpit')
    rail('Radome joint',[point(1.78,t,j,.007) for t in span(-pi/2,pi/2,48)],.009,'alloy','cockpit')
    if j==1:
        for s in (6.06,11.36,23.334):
            oval('Beacon',P(s,0,dims(s)[3]),(.118,.064,.098),'red','cockpit')
        block('Flight deck',2.41,6.635,-1.261,1.261,3.76,3.836,'dusk','cockpit')
        block('Glareshield',2.682,3.313,-1.204,1.204,4.183,4.48,'ink','cockpit')
        block('Divider',6.711,6.746,-1.616,1.616,3.708,5.872,'control','cockpit')
    y=j*.647
    oval('Flight seat',P(4.073,y,4.212),(.314,.287,.118),'navy','cockpit')
    oval('Flight backrest',P(4.311,y,4.581),(.116,.292,.472),'navy','cockpit')
    for i in range(3):
        block('Display',3.315,3.355,y-.324+i*.233,y-.119+i*.233,4.221,4.44,'glass','cockpit')

def chord(s):
    return 1.252+(s-RAMP)*(4.071-1.252)/(END-RAMP)

def hold():
    # Corridor clear of the side wells. Width is measured on the deck,
    # not across the skin. Four hoists share the two overhead beams.
    block('Hold deck',START,RAMP,-2.,2.,FLOOR-.064,FLOOR,'dusk')
    block('Forward bulkhead',START-.035,START,-1.86,1.86,FLOOR,5.728,'control')
    for j,t in SIDES:
        y=j*1.226
        block('Monorail',START,29.17,y-.061,y+.061,5.83,5.933,'steel')
        for s in [13.18,25.11]:
            block('Winch',s-.211,s+.211,y-.109,y+.109,5.482,5.873,'dusk')
            pin('Lifting cable',(s,y,5.508),(s,y,5.253),.014,'steel','fuselage')
            rail('Hook',[P(s+.079*cos(t),y,5.204+.083*sin(t)) for t in span(-3.877,.78,17)],.021,'gold')
        for s in [8.15,9.83,11.65,13.724,16.04,18.44,20.853,21.723,22.956,24.854,26.15,28.44]:
            rail('Frame rib',[P(s,j*u,z) for u,z in [(2.021,2.541),(2.158,3.792),(1.992,5.29),(1.623,5.92),
                 (.522,6.31),(0,6.32)]],.056,'alloy')
            pin('Hold light',(s-.177,j*1.532,5.772),(s+.177,j*1.532,5.772),.039,'lamp','fuselage')
        for u in [.417,1.673]:
            block('Tie rail',START,RAMP-.08,j*u-.04,j*u+.04,FLOOR,FLOOR+.012,'alloy')
            for s in span(START+.283,RAMP-.265,24):
                pin('Roller',(s,j*u-.057,FLOOR),(s,j*u+.057,FLOOR),.047,'steel','fuselage')
        block('Well liner',M0,M1,j*1.906,j*1.923,FLOOR,2.472,'alloy')
    # Downward-opening load ramp, then the two side leaves. Use a pivot
    # on the lower sill so the heel cannot dig into the aft bulkhead.
    seam=30.046
    pivot=P(RAMP,0,chord(RAMP))
    run=seam-RAMP-.04
    slope=math.atan2(chord(seam)-chord(RAMP),seam-RAMP)
    length=run/math.cos(slope)
    a=-(slope+math.asin((pivot.z-.001)/length))
    joint('ramp',pivot,YAX,a,'cargo_aft','fuselage',motion=[(0,0),(.54,1),(1,1)])
    def rampheight(s):return chord(s)+.432-.306*(s-RAMP)/run
    # A hinged threshold overlaps the inboard end of the deck so a vehicle
    # doesn't have to bridge the gap left by the offset main hinge.
    joint('threshold',P(RAMP,0,FLOOR+.062),YAX,a,'cargo_aft','fuselage',
          motion=[(0,0),(.54,1),(1,1)])
    strip('Threshold',[[P(RAMP+u,y,FLOOR+.062+.300*u+z)
          for y,z in [(-1.976,0),(1.976,0),(1.976,h),(-1.976,h)]]
          for u,h in [(-.047,.007),(.097,.026),(.624,.026),(.714,.005)]],
          'steel','fuselage','threshold',True,True)
    strip('Ramp board',[[P(s,y,z) for y,z in ((-2.,chord(s)),(2.,chord(s)),(2.,rampheight(s)),(-2.,rampheight(s)))]
         for s in span(RAMP+.021,RAMP+run,30)],'alloy','fuselage','ramp',True,True)
    for j,t in SIDES:
        for y in [.418,1.271,1.679]:
            strip('Ramp grip',[[P(s,j*y+d,rampheight(s)+.008) for d in (-.067,.067)]
                  for s in span(RAMP+.029,RAMP+run,23)],'graphite','fuselage','ramp')
        for s in span(RAMP+.828,RAMP+run-.11,10):
            pin('Grip rib',(s,j*.474,rampheight(s)+.022),(s,j*1.228,rampheight(s)+.022),.016,
                'steel','fuselage','ramp')
        k='clamshell_'+t
        joint(k,P(seam,j*2.061,chord(seam)+.047),(-1,0,math.tan(slope)),-j*rad(114),
              'cargo_aft','fuselage',motion=[(0,0),(.54,0),(1,1)])
        strip('Tail leaf',[[P(s,j*u,chord(s)+h) for u,h in [(.014,0),(2.,0),(2.,.076),(.014,.081)]]
              for s in span(seam+.045,END-.072,29)],'alloy','fuselage',k,True,True)
        for s in span(seam+.21,END-.156,7):
            pin('Door rib',(s,j*.088,chord(s)+.086),(s,j*1.898,chord(s)+.086),.031,'steel','fuselage',k)
        strip('Lower stripe',[[P(s,j*u,chord(s)-.012) for u in (1.761,1.871)]
              for s in span(seam+.051,END-.081,13)],'navy','fuselage',k)

ENGINES=[(8.443,12.326,5.742),(14.396,14.087,5.567)]
def engine(j,tag,i):
    from antonov_contra import rotor
    u0,s,z=ENGINES[i]
    y=j*u0
    name=tag+str(i)
    rotor(P,s,y,z,name,sv=True)
    rotor(P,s+.9,y,z,name,True,True)
    # D-27 installation: upper intake, sail above the wing and oval aft
    # duct under it. Keep an actual hole behind the outer service panel.
    shape=[(1.241,.416,.014,.424),(1.326,.547,.034,.573),(1.551,.662,.059,.693),
           (1.89,.711,.071,.748),(2.81,.735,.069,.783),(3.776,.718,.094,.789),
           (4.31,.666,.096,.759),(4.715,.544,.059,.714),(5.121,.474,-.021,.518),
           (5.444,.411,-.048,.388)]
    def at(u,t,h=0):
        w,a,b=c.profile(shape,u)
        return P(s+u,y+j*(w+h)*cos(t),z+a+(b+h)*sin(t))
    lo,hi=1.709,2.826
    bottom,top=-.827,.497
    for a,b in ((1.241,lo),(lo,hi),(hi,5.444)):
        strip('Nacelle shell',[[at(u,t) for t in (span(top,tau+bottom,55) if a==lo else span(0,tau,66)[:-1])]
             for u in span(a,b,max(11,math.ceil((b-a)*16)))],'white','engine',closed=a!=lo)
        for start,end in [(bottom+.034,bottom+.166),(pi-bottom-.166,pi-bottom-.034)]:
            if a!=lo or start>pi:
                strip('Duct blue',[[at(u,t,.012) for t in (start,end)] for u in span(a,b,29)],'navy','engine')
    strip('Gearbox',[[at(1.241,t),P(s+1.241,y,z)] for t in span(0,tau,66)],'steel','engine')
    key='cowling_'+name
    p,q=at(lo,top,.061),at(hi,top,.061)
    joint(key,p,q-p,rad(78),'engine_access','engine',probe=at(lo,bottom),want=(0,j,0))
    strip('Curved access',[[at(u,t,h) for h,ts in [(0,span(bottom+.023,top-.024,26)),
          (-.026,span(top-.024,bottom+.023,26))] for t in ts]
          for u in span(lo+.018,hi-.017,17)],'white','engine',key,True,True)
    strip('Duct blue',[[at(u,t,.012) for t in (bottom+.034,bottom+.166)] for u in span(lo+.019,hi-.019,14)],
          'navy','engine',key)
    for u in (1.852,2.671):
        rail('Cowl former',[at(u,t,-.036) for t in span(bottom+.118,top-.11,20)],.016,'steel','engine',key)
        rod('Latch',at(u,-.491,.011),at(u+.079,-.491,.011),.019,'dusk','engine',key)
    for f in (.062,.487,.813):
        rod('Hinge',p.lerp(q,f),p.lerp(q,f+.117),.026,'chrome','engine',key)
    rod('Powerplant core',P(s+lo-.031,y,z),P(s+hi+.084,y,z),.427,'steel','engine',n=38)
    for u in span(lo+.085,hi-.091,6):
        rod('Powerplant ring',P(s+u-.019,y,z),P(s+u+.019,y,z),.457,'chrome','engine',n=38)
    for t,m in ((-.477,'gold'),(-.201,'dusk'),(.067,'alloy'),(.285,'steel')):
        rail('Powerplant pipe',[P(s+u,y+j*r*cos(t),z+r*sin(t)) for u,r in
             [(lo,.413),(lo+.191,.515),((hi+lo)/2,.537),(hi-.131,.509),(hi,.416)]],.019,m,'engine')
    for u in (1.617,3.099,4.122,5.282):
        rail('Nacelle joint',[at(u,t,.005) for t in span(0,tau,50)],.01,'steel','engine')
    strip('Intake lip',[[P(s+u,y+r*cos(t),z+.776+.482*r*sin(t)) for t in span(0,tau,38)[:-1]]
         for u,r in [(2.611,.297),(1.981,.535),(1.383,.508),(1.301,.476),(1.372,.414),(1.821,.361)]],
          'alloy','engine',None,True)
    oval('Intake shadow',P(s+1.404,y,z+.776),(.039,.433,.205),'gasket','engine')
    strip('Saddle',[[P(s+u,y+w*cos(t),z+v+height*sin(t)) for t in span(0,tau,38)[:-1]]
         for u,w,v,height in c.sampled([(1.81,.139,.759,.118),(2.366,.489,.862,.326),
           (3.556,.61,.942,.571),(3.959,.494,.916,.438),(4.456,.29,.874,.245),(4.731,.05,.857,.088)],.071)],
         'white','engine',None,True,True)
    strip('Exhaust',[[P(s+u,y+r*cos(t),z+h+r*sin(t)*.881)
          for t in span(0,tau,32)[:-1]] for u,h,r in [(5.44,-.048,.413),(5.627,-.065,.398),
          (5.73,-.072,.379),(5.73,-.072,.331),(5.224,-.061,.311)]],'steel','engine',None,True)
    oval('Exhaust throat',P(s+5.281,y,z-.071),(.024,.365,.322),'dark','engine')

def rail_socket(ob,p,u,reach,large=False):
    """Bore the aft spar along the stroke. Recess a concentric liner clear
    of the moving eye, including the swept-back Ruslan wing at full travel."""
    import bmesh
    v=Vector((u.y,-u.x,0)).normalized()
    h=v.cross(u)
    if h.z<0:h=-h
    width,height,offset=(.124,.095,.033) if large else (.076,.072,.027)
    def circle(t):return v*cos(t)+h*sin(t)
    angles=span(0,tau,24)[:-1]
    cutter=bpy.data.meshes.new('Mandrel')
    verts=[p-u*s+h*(offset+height*sin(t))+v*(width*cos(t))
           for s in (-.21,reach+.23) for t in angles]
    cutter.from_pydata(verts,[],grid_faces(2,24))
    tool=bpy.data.objects.new('Guide bore',cutter)
    bpy.context.collection.objects.link(tool)
    try:
        for data in (ob.data,cutter):
            bm=bmesh.new()
            bm.from_mesh(data)
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            bm.to_mesh(data)
            bm.free()
            data.update()
        old=len(ob.data.vertices)
        boolean=ob.modifiers.new('Rail bore','BOOLEAN')
        boolean.operation='DIFFERENCE'
        boolean.solver='EXACT'
        boolean.object=tool
        with bpy.context.temp_override(object=ob,active_object=ob):
            bpy.ops.object.modifier_apply(modifier=boolean.name)
        assert len(ob.data.vertices)>old,(ob.name,p)
    finally:
        bpy.data.objects.remove(tool,do_unlink=True)
        bpy.data.meshes.remove(cutter)
    inner=.046 if large else .036
    front=.142 if large else .102
    for name,mat,a,b,r in [('Bearing liner','dusk',front,reach+.18,inner+.009),
                           ('Guide collar','steel',front-.01,front+.018,inner+.013)]:
        strip(name,[[p-u*s+circle(t)*radius for t in angles]
             for s,radius in ((a,inner),(a,r),(b,r),(b,inner),(a,inner))],mat,'wing',None,True)


def track(key,joints,channel,segments,parent=None,spar=None):
    """Sliding rails centred on the translation, with non-rotating eyes.
    Two concentric stages keep the long Fowler track below the spoiler
    pocket even when stowed. Shorter rails retract through the spar face.
    """
    travel=Vector(d.RIG[key]['travel'])
    u=travel.normalized()
    f=Vector((0,1,0))
    v=f.cross(u)
    k='rail_'+key
    slide(k,channel,'wing',tuple(travel),parent)
    if segments==2:slide('sleeve_'+key,channel,'wing',tuple(.5*travel),parent)
    r=.016 if segments==2 else .012
    for hinge in joints:
        p=hinge+Vector((0,0,-.054 if segments==2 else -.013))
        if spar is not None:rail_socket(spar,p,u,travel.length/segments)
        end=p-travel/segments-u*(.108 if segments==2 else .055)
        rod('Track piston',p,end,r,'chrome','wing',k,16)
        if segments==2:
            # At least 0.05 m overlap at full stroke. Four rings including
            # the inside of the sleeve and the annular end faces.
            layers=[(.045,.029),(.396,.029),(.396,.020),(.045,.020),(.045,.029)]
            strip('Track sleeve',[[p-u*a+(f*cos(t)+v*sin(t))*rad0
                  for t in span(0,tau,18)[:-1]] for a,rad0 in layers],
                  'dusk','wing','sleeve_'+key,True)
            rod('Track bracket',p,hinge,.026,'graphite','wing',k)
        rod('Track pin',hinge-f*r*2.5,hinge+f*r*2.5,1.85*r,'steel','wing',k)

def wing(j,t):
    def le(y):return 13.467+max(0,y-2.7)*.319
    def te(y):return 19.892+max(0,y-2.7)*.096
    def z(y):return 6.772-max(0,y-2.7)*.0257
    w=d.Surface(le,te,z,lambda y:.158-.0023*y,YAX,ZAX,j)
    w.solid('Wing centre',span(0,2.7,16),0,1,'white','wing',nf=61)
    w.solid('Wing shoulder',span(2.7,3.014,5),0,1,'white','wing',nf=61)
    # The outboard box retains a bottom skin and system bay beneath each panel.
    a0,mid,end,tip=3.014,10.616,16.299,21.649
    f0,f1=.652,.856
    inner_box=w.solid('Inboard box',span(a0,mid,25),.139,f0,'white','wing',nf=41)
    ss=list(span(mid,end,3))
    leaves=[(a+.011,b-.011) for a,b in zip(ss,ss[1:])]
    outer_box=w.spoiler_box('Outboard box',span(mid,end,25),.139,f0,'white',leaves,.472,.644)
    for i,(a,b) in enumerate(leaves):
        w.spoiler('spoiler_'+t+str(i),a+.008,b-.008,.481,.641,46)
    w.solid('Tip box',span(end,tip,25),.139,.731,'white','wing',nf=44)
    # Both engine pylons interrupt the movable leading edge.
    for i,(a,b) in enumerate(zip([a0,7.481,9.407,13.418,15.344],[7.481,9.407,13.418,15.344,tip])):
        if i%2:
            w.solid('Nacelle bridge',span(a,b,17),0,.139,'white','wing',nf=31)
            continue
        k='slat_'+t+str(i)
        p,q=w.point(a,.137),w.point(b,.137)
        joint(k,p,q-p,rad(18 if i==0 else 25),'slats','wing',probe=w.point(a,0),want=(0,0,-1))
        # The inboard device droops under the nose. Further out the slat
        # leaves a slot, carried by a pair of curved tracks.
        d.RIG[k]['travel']=(.156 if i==0 else .325,0,-.037)
        w.solid('Droop nose' if not i else 'Slat',span(a+.053,b-.053,25),0,.1376,'control','wing',k,nf=27)
        track(k,[w.point(y,.137) for y in (a+.697,b-.697)],'slats',1)
    # Two independently cut double-slotted flaps. The rear element rides
    # the front carriage. Sixty degrees plus twenty relative yields eighty.
    for i,(aa,bb) in enumerate([(a0,mid),(mid,end)]):
        a,b=aa+(.117 if i==0 else .017),bb-.017
        main='flap_'+t+str(i)
        for k,parent,lo,hi,deg,shift in [(main,None,f0+.0014,f1,60,.646),
                    (main+'_aft',main,f1+.0018,1,20,.145)]:
            p,q=[w.point(y,lo) for y in (a,b)]
            joint(k,p,q-p,rad(deg),'flaps','wing',parent,probe=w.point(a,hi),want=(0,0,-1))
            d.RIG[k]['travel']=(-shift,0,-.048 if not parent else -.044)
            w.solid('Rear Fowler' if parent else 'Main Fowler',span(a,b,32),lo,hi,'control','wing',k,nf=28)
            track(k,[w.point(y,lo) for y in (a+.481,b-.802)],'flaps',1 if parent else 2,parent,None if parent else (inner_box,outer_box)[i])
            for center in (8.443,14.396):
                l,r=max(center-.766,a),min(center+.766,b)
                if l<r:
                    strip('Slipstream panel',[[w.point(y,f,-1,-.007) for f in span(lo+.002,hi-.002,12)]
                            for y in span(l,r,14)],'steel','wing',k)
        for y in (a+.481,b-.802):
            # The fixed nose fairing ends before the rear spar. Only
            # the movable tail of the canoe travels with the main carrier.
            h=(te(y)-le(y))*.052
            def canoe(name,key,profile):
                strip(name,[[w.point(y+.096*r*cos(u),f,0,z+.101*r*sin(u)) for u in span(0,tau,26)[:-1]]
                     for f,z,r in c.sampled(profile,.01)],'alloy','wing',key,True,True)
            canoe('Forward fairing',None,[(.357,-h*.98,.137),(.47,-h-.035,.782),
                 (.55,-h-.093,1),(.614,-h-.126,.826),(.641,-h-.134,.718)])
            canoe('Aft fairing',main,[(.661,-h-.131,.663),(.712,-h-.136,.874),
                 (.796,-h-.138,.884),(.867,-h-.146,.506),(.922,-h-.153,.035)])
            rod('Carriage',w.point(y,.71,0,-h-.138),w.point(y,.714,-1,.058),.038,'steel','wing',main)
    a,b=end+.091,tip-.089
    k='aileron_'+t
    p,q=w.point(a,.763),w.point(b,.763)
    joint(k,p,q-p,rad(24),'ailerons','wing',probe=w.point(a,1),want=(0,0,j))
    w.solid('Aileron',span(a,b,32),.763,1,'control','wing',k,nf=26)
    def rounded(y):
        r=(w.point(y,.763,1)-w.point(y,.763)).length
        return [w.point(y,.763-.029*cos(t0),0,r*sin(t0)) for t0 in span(-pi/2,pi/2,29)]
    strip('Hinge nose',[rounded(y) for y in span(a,b,32)],'control','wing',k)
    for y in [3.742,6.101,8.443,10.616,14.396,16.333,19.394]:
        rail('Wing seam',[w.point(y,f,1,.006) for f in span(.143,.459,26)],.008,'alloy','wing')
    strip('Red tip',[[w.point(y,.5-r*cos(u),0,h*sin(u)) for u in span(0,tau,64)[:-1]]
          for y,r,h in [(tip,.499,.103),(21.83,.491,.091),(21.924,.487,.069),
                         (22.003,.446,.037),(22.03,.408,.012)]],'red','wingtip',None,True,True)
    oval('Position light',w.point(21.94,.084),(.124,.071,.057),'red' if j==1 else 'green','wingtip')
    oval('Landing light',w.point(9.117,.012,-1),(.119,.183,.101),'lamp','wing')

def build():
    before=d.X
    try:
        configure()
        for j,t in SIDES:
            shell(j)
            pod(j,t)
            cockpit(j)
            wing(j,t)
            for i in range(2):engine(j,t,i)
        nose_bay()
        leg('N',NOSE,0)
        hold()
        vs,hs=tail_unit('an70')
        for ob in d.OBJECTS:ob['modelLabel']=True
        prepare_skin()
        anchors=dict(cockpit=P(4.772,.203,6.273),windshield=P(2.637,.628,5.019),
            fuselage=P(26.,2.57,4.066),gear=P(MAIN,TRACK,.56),
            engine=P(14.087,14.396,5.567),wing=P(18.729,16.345,6.53),wingtip=P(20.194,21.923,6.344),
            vstab=vs,hstab=hs)
        labels=dict(LABELS,slats=('機翼及平尾前緣裝置','Wing and stabilizer leading edges','主翼・水平尾翼前縁装置'),
            spoilers=('擾流板','Spoilers','スポイラー'),
            reverse=('反推槳距','Reverse pitch','逆ピッチ'),
            ailerons=('副翼','Ailerons','補助翼'),
            cabin_doors=('人員艙門','Personnel doors','乗降扉'),
            cargo_aft=('後貨艙與裝卸坡道','Clamshells and ramp','後部貨物扉とランプ'))
        controls=[(k,tr(*v),-1 if k in ('steer','ailerons','elevators','rudder') else 0)
            for k,v in labels.items() if any(r['channel']==k for r in d.RIG.values())]
        d.export_model('an70','an70','SKY ARCHIVE / An-70 UR-NTK',controls,anchors,animate,
            takeoff=dict(batch=312,revision=3,wheelRadius=.56*12/L,wheelCycleTurns=6,
                 engines=4,propellerBlades=8,betaProp=True,rotorRows=2,takeoffFlaps=.41667,
                 viewExtent=round(6.1*B/L,3),fixedGear=False,tailwheel=False,concept=False))
    finally:d.X=before

if __name__=='__main__':build()
