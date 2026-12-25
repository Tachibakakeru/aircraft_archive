"""Antonov An-22A UR-09307. Stations aft of the nose, dimensions in metres.

Carrier drawing pp 12–15: level hold 26.4 m, 6.3 m ramp, clear width 4.4 m.
See fleet44_references.json for the photographic and systems references.
"""
from functools import lru_cache
from airframe_parts import *
from build_an8 import rail, LABELS, SIDES, XAX, YAX, ZAX
from transport_parts import animate, braked_wheel
from antonov_tails import tail_unit
from fleet44 import TYPES

L,B,H = TYPES['an22'].size
NOSE,MAIN,TRACK = 7.80,25.07,3.35
N0,N1,NW = 4.22,8.008,.918
M0,M1,MW = 21.392,30.678,1.091
FLOOR,START = 2.12,8.051
RAMP,END = START+26.4, START+42.4
# Lower opening through the upswept hull. Allow for structure either
# side of a clear 4.4 m ramp. Shoulders narrow aft of the pressure box.
HW = 2.252
DA,DB = 19.451,20.721
SKIN = [
 (0,.016,4.317,4.291,4.339),(.075,.254,4.318,4.029,4.541),
 (.279,.594,4.32,3.773,4.819),(.628,.915,4.323,3.486,5.183),
 (1.175,1.218,4.335,3.168,5.488),(1.923,1.478,4.359,2.91,5.642),
 (2.356,1.632,4.37,2.794,5.801),(3.669,1.993,4.404,2.479,6.672),
 (4.58,2.232,4.438,2.314,6.982),(6.927,2.611,4.529,2.012,7.304),
 (9.945,2.871,4.549,1.761,7.465),(13.18,2.934,4.552,1.625,7.478),
 (25,2.934,4.552,1.596,7.478),(32,2.926,4.552,1.608,7.478),
 (RAMP,2.92,4.55,1.68,7.478),(39,2.856,4.882,2.79,7.541),
 (44,2.69,5.625,4.095,7.627),(48,2.453,6.376,5.432,7.706),
 (END,2.305,6.81,6.03,7.769),(51.945,2.038,6.999,6.356,7.807),
 (53.78,1.947,7.16,6.57,7.839),(55.26,1.89,7.25,6.739,7.866),
 (56.67,1.621,7.306,6.905,7.766),(57.55,.967,7.321,7.131,7.558),
 (L,.044,7.329,7.297,7.359)]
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
    # Raised shoulders stay elliptical. The hold needs a shallow lower
    # arc under the 4.4 m wide floor, blending into the nose and ramp.
    q=min(1,max(0,(s-5.44)/3.55),max(0,(37.88-s)/3.42))
    return 2+5.5*q*q*(3-2*q)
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
def chin(s):
    return 1.68+(s-RAMP)*.271
def hem(s):
    return -math.acos(HW/dims(s)[0])
def band(s):
    return c.profile([(2.,2.92),(5.,3.896),(9.,4.788),(13.,4.906),
            (18.,4.728),(28.,4.321),(33.,4.273),(38.,4.426),
            (44.,5.529),(48.,6.584)],s)[0]

def shell(j):
    # Actual openings; do not run a second continuous colour layer behind
    # a moving hatch. Keep the side of the cargo box above each wheel cut.
    cuts=[0,.279,1.175,2.356,N0,N1,13.18,DA,DB,M0,M1,RAMP,39.,44.,48.,END,53.78,L]
    for a,b in zip(cuts,cuts[1:]):
        skirt=M0<=a<M1
        cargo=RAMP<=a<END
        door=a==DA
        def first(s):
            if a==N0:return -math.acos(NW/dims(s)[0])
            if cargo:return hem(s)
            if skirt:return phi(s,3.775)
            return -pi/2
        ss=span(a,b,max(11,math.ceil((b-a)/.136)))
        def panel(lower,upper,color,n):
            strip('Pressure shell',[[point(s,theta,j) for theta in span(lower(s),upper(s),n)]
                    for s in ss],color,'fuselage')
        if a>=2.356 and b<=48:
            join=lambda s:phi(s,band(s)-.414*min(1,(s-2.36)/7,(48-s)/6))
            if door:
                panel(first,lambda s:phi(s,2.026),'alloy',17)
                panel(lambda s:phi(s,3.776),join,'alloy',8)
            else:panel(first,join,'alloy',32)
            panel(join,lambda s:pi/2,'white',38)
        else:panel(first,lambda s:pi/2,'white',58)
        if skirt:
            # Continue only the centre belly, between the two separate wells.
            strip('Keel',[[P(s,j*y,bottom(s,y)) for y in span(0,TRACK-MW,20)] for s in ss],'alloy','fuselage')
        if cargo:
            strip('Ramp cheek',[[P(s,j*HW,chin(s)+.226),point(s,hem(s),j)] for s in ss],'alloy','fuselage')
    for s in [0,L]:
        strip('Pressure cap',[[point(s,t,j),P(s,0,dims(s)[1])] for t in span(-pi/2,pi/2,28)],'white','fuselage')
    for a,b,lo,hi,clr in [(2.61,47.5,-.409,-.069,'navy'),(3.3,47.,.012,.292,'gold'),(15.,43.,-.022,.031,'azure')]:
        def stripe(s):
            f=min(1,(s-a)/7,(b-s)/8)
            return [wall(s,band(s)+z*f,j,.021) for z in span(lo,hi,7)]
        strip('Long sweep',[stripe(s) for s in span(a+.014,b-.014,170)],clr,'fuselage')
    for s,z in [(8.89,4.183),(10.501,4.199),(12.431,4.196),(14.11,4.208),(22.458,4.884),(31.911,4.772)]:
        port(s,z,j,.174)
    port(6.871,5.962,j,.134)
    for i in range(2):
        s=17.16+i*.908
        strip('Prop warning',[[point(x,t,j,.034) for t in span(-.308,.351,24)]
              for x in [s-.051,s+.051]],'red','fuselage')
    lettering('UR-09307',39.11,5.817,3.186,.511,j,'navy')
    lettering('ANTONOV AIRLINES',12.96,5.686,4.152,.271,j,'navy')
    lettering('ANTONOV 22A',5.892,4.879,1.973,.172,j,'navy')
    for z,m in [(5.567,'gold'),(5.699,'azure')]:
        strip('Flag',[[wall(s,h,j,.029) for h in (z,z+.13)] for s in span(7.73,8.29,7)],m,'fuselage')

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

def entry(j,rib,edge):
    # UR-09307, both access tunnels run through the front of the pods.
    # Only the outside hatch and steps are visible in the exterior photo.
    tag='L' if j>0 else 'R'
    outer,inner,ladder=[n+tag for n in ('entry_','inside_','ladder_')]
    a,b=DA,DB
    def lip(s,i):
        _,y,z=edge[i]
        return rib(s)(y,z)
    def jamb(s):
        path=[rib(s)(y,z) for _,y,z in edge]
        return path+[P(s,j*y,z) for y,z in [(4.032,1.74),(3.442,1.901),
                    (2.902,2.071),(2.247,FLOOR),(2.247,3.789)]]
    for s in [a,b]:
        row=jamb(s)
        mesh('Passage wall',row,[tuple(range(len(row)))],'control','fuselage',smooth=False)
        rail('Door frame',row[:len(edge)],.012,'graphite')
    strip('Tunnel ceiling',[[P(s,j*2.247,3.789),lip(s,0)] for s in span(a,b,15)],'control','fuselage')
    strip('Threshold',[jamb(s)[len(edge)-1:-1] for s in span(a,b,15)],'dusk','fuselage')
    for y,h in [(3.04,2.068),(3.443,1.925),(3.951,1.784)]:
        block('Tread',a+.028,b-.028,j*(y-.1),j*y,h-.054,h,'alloy')
    block('Tunnel light',a+.315,b-.315,j*2.8,j*2.882,3.734,3.766,'lamp')
    # Inner pressure hatch swings clear of the passage, into the hold.
    joint(inner,P(a+.05,j*2.201,FLOOR),ZAX,j*rad(91),'cabin_doors','fuselage',
          motion=[(0,0),(.39,0),(1,1)])
    block('Inner hatch',a+.077,b-.043,j*2.242,j*2.291,2.178,3.732,'control','fuselage',inner)
    for f in (.25,.76):
        s=a+.077+(b-a-.12)*f
        pin('Handle',(s,j*2.197,2.861),(s,j*2.197,3.103),.024,'ink','fuselage',inner)
        for z in (2.873,3.09):
            pin('Grip anchor',(s,j*2.197,z),(s,j*2.246,z),.016,'steel','fuselage',inner)
    for f,mat in ((.147,'steel'),(.112,'port')):
        oval('Sight glass',P(a+.36,j*2.244,3.459),(f,.057-f*.136,f),mat,'fuselage',inner)
    # Convex outboard door rotates on stand-off hinges. Taper the aft edge
    # of its return, so the curved corners clear the fixed surround.
    pivot=P(a+.022,j*4.905,2.166)
    joint(outer,pivot,ZAX,-j*rad(136),'cabin_doors','fuselage',
          motion=[(0,0),(.528,1),(1,1)])
    def hatch(u,i,d):
        y=abs(lip(b,i).y)-d
        p=lip(a+.052+u*(b-a-.084-.459*(4.905-y)**2),i)
        return p-Vector((0,j*d,(p.z-2.735)*.034))
    strip('Curved hatch',[[hatch(u,i,d) for d,ii in [(0,range(len(edge))),
        (.046,reversed(range(len(edge))))] for i in ii]
        for u in span(0,1,15)],'alloy','fuselage',outer,True,True)
    for u in (.119,.874):
        rail('Hatch rib',[hatch(u,i,.052) for i in range(1,len(edge)-1)],.018,'steel','fuselage',outer)
    for z in (2.336,3.214):
        pin('Hinge barrel',(a+.022,j*4.905,z),(a+.022,j*4.905,z+.137),.031,'steel','fuselage',outer)
        pin('Hinge arm',(a+.022,j*4.905,z+.068),(a+.103,j*4.771,z+.068),.023,'steel','fuselage',outer)
    pin('Hand grip',(b-.308,j*4.883,2.727),(b-.127,j*4.883,2.727),.019,'ink','fuselage',outer)
    for s in (b-.294,b-.142):
        pin('Grip anchor',(s,j*4.883,2.727),(s,j*4.796,2.727),.015,'steel','fuselage',outer)
    for y in (2.691,3.225):
        pin('Rail handle',(b-.098,j*3.124,y),(b-.098,j*3.618,y),.022,'chrome','fuselage')
        for at in (3.152,3.59):
            pin('Wall bracket',(b-.098,j*at,y),(b,j*at,y),.021,'steel','fuselage')
    # A detachable ladder in the Schiphol photographs. For the interactive
    # demonstration it stows vertically and swings out once the door clears.
    h=1.797
    distance=1.871
    cant=.529
    def step(s,u):return (s,j*(y-u*sin(cant)),h+u*cos(cant))
    y=4.319
    tray='tray_'+tag
    slide(tray,'cabin_doors','fuselage',(0,j*.31,0),motion=[(0,0),(.485,0),(.621,1),(1,1)])
    lo,hi=a+.491,b-.194
    pin('Ladder pin',(lo-.058,j*y,h),(hi+.058,j*y,h),.031,'steel','fuselage',tray)
    joint(ladder,P(b,j*y,h),XAX,-j*(cant+math.acos(-(h-.0265)/distance)),'cabin_doors','fuselage',tray,
          motion=[(0,0),(.622,0),(.693,.072),(.921,.93),(1,1)])
    for s in (lo,hi):
        pin('Ladder rail',(s,j*y,h),step(s,distance),.023,'steel','fuselage',ladder)
        oval('Ladder foot',P(*step(s,distance)),(.027,.028,.026),'graphite','fuselage',ladder)
    for s in span(.066,distance-.196,6):
        pin('Rung',step(lo,s),step(hi,s),.023,'chrome','fuselage',ladder)


def cockpit(j):
    cockpit_panes=[
      [(2.247,1.549),(2.279,1.146),(3.299,1.162),(3.216,1.548)],
      [(2.304,1.116),(2.789,.823),(3.514,.928),(3.317,1.127)],
      [(2.855,.793),(3.591,.643),(3.973,.823),(3.559,.908)],
      [(3.685,.636),(4.365,.528),(4.36,.811),(4.014,.811)],
      [(4.438,.53),(4.948,.513),(4.873,.776),(4.439,.799)],
      [(3.376,1.133),(3.633,.935),(3.991,.879),(3.772,1.09)]]
    for q in cockpit_panes:
        pane('Flight deck glass',lambda s,t,h:point(s,t,j,h),q,'windshield',radius=.074,off=.028)
    # The opaque nose projects well ahead of the glazed lower gallery.
    # Glazing splays round the chin, with two panes either side of the blister.
    for quad in [
        [(.165,-1.519),(.219,-.738),(.716,-.722),(.638,-1.518)],
        [(.242,-.679),(.341,-.493),(.762,-.372),(.707,-.658)],
        [(.823,-.312),(.777,.017),(1.201,.067),(1.236,-.292)],
        [(.775,-.664),(.814,-.365),(1.245,-.346),(1.26,-.649)],
        [(.807,-1.064),(.772,-.727),(1.262,-.704),(1.273,-1.244)]]:
        pane('Navigator glass',lambda s,t,h:point(s,t,j,h),
             quad,'windshield',off=.023,radius=.067)
    if j==1:
        strip('Chin pod',[[P(s,w*cos(t),z+h*sin(t)) for t in span(0,tau,33)[:-1]]
              for s,w,z,h in c.sampled([(.707,.08,3.61,.14),(.778,.197,3.418,.174),
              (1.162,.267,3.192,.29),(1.97,.246,2.899,.38),
              (2.726,.173,2.667,.235),(3.247,.042,2.604,.076)],.079)],
              'white','cockpit',None,True,True)
    for f in (.459,.652):
        rail('Nose probe',[point(.145,-f,j,.016),point(.12,-f,j,.087)+Vector((.094,0,0))],
             .012,'chrome','cockpit')
    rail('Wiper arm',[point(2.208,1.212,j,.046),point(2.704,1.378,j,.059),
                     point(2.992,1.411,j,.063)],.016,'steel','windshield')
    rail('Static probe',[point(2.622,.137,j,.01),point(2.555,.137,j,.263),
             point(2.555,.137,j,.263)+Vector((.372,0,.019))],.024,'chrome','cockpit')
    rail('Escape hatch',[wall(s,h,j,.016) for s,h in [(5.862,5.171),(6.481,5.17),
                   (6.481,5.589),(5.862,5.59),(5.862,5.171)]],.012,'steel','cockpit')
    for s in [6.282,14.79,28.91]:
        z=dims(s)[3]
        if j==1:oval('Beacon',P(s,0,z),(.104,.066,.086),'red','cockpit')
    if j==1:
        block('Flight deck',2.646,6.726,-1.48,1.48,4.718,4.83,'dusk','cockpit')
        block('Divider',6.735,6.774,-1.649,1.649,4.401,6.015,'control','cockpit')
        block('Glareshield',2.624,3.331,-1.146,1.146,5.252,5.458,'ink','cockpit')
    y=j*.685
    oval('Flight seat',P(4.018,y,5.227),(.316,.314,.117),'navy','cockpit')
    oval('Flight backrest',P(4.279,y,5.633),(.134,.313,.468),'navy','cockpit')
    for i in range(4):
        pin('Dial',(3.353,y+.147*i-.219,5.389),(3.334,y+.147*i-.219,5.389),.064,'glass','cockpit')

def hold():
    # Narrow the forward metre at the pressure bulkhead, as shown in
    # the operator's plan. The flat floor begins aft of the nose well.
    strip('Hold deck',[[P(s,y,z) for y,z in [(-w,FLOOR),(w,FLOOR),
           (w,FLOOR-.064),(-w,FLOOR-.064)]] for s,w in
           [(START,1.699),(START+.491,1.981),(START+1.154,2.2),(RAMP,2.2)]],
           'dusk','fuselage',None,True,True)
    block('Forward bulkhead',START-.032,START,-1.833,1.833,FLOOR,6.314,'control')
    block('Pressure door',START,START+.029,-.398,.398,FLOOR,3.997,'dusk')
    oval('Pressure porthole',P(START+.033,0,3.59),(.013,.119,.119),'glass','fuselage')
    for j,t in SIDES:
        block('Tie rail',START+.046,RAMP,j*1.452,j*1.549,FLOOR,FLOOR+.023)
        for s in span(12.53,RAMP-.3,24):
            pin('Tie eye',(s,j*1.5,FLOOR+.021),(s,j*1.5,FLOOR+.032),.033,'ink','fuselage',n=8)
            if DA-.21<s<DB+.14:continue
            rail('Frame rib',[P(s,j*y,z) for y,z in [(2.219,FLOOR),(2.294,2.543),(2.294,5.809),
               (1.914,6.292),(1.291,6.642),(0,6.685)]],.041,'steel')
        for a,b,z in ((13.18,DA,2.138),(DA,DB,3.883),(DB,RAMP,2.138)):
            block('Inner lining',a,b,j*2.237,j*2.25,z,5.956,'control')
        block('Monorail',11.143,40.089,j*1.182,j*1.293,6.402,6.496,'steel')
        for s in (14.889,32.451):
            block('Chain hoist',s,s+.51,j*1.018,j*1.454,6.128,6.452,'gold')
        for s in span(12.75,33.12,7):
            block('Hold light',s,s+.67,j*.88,j*.946,6.617,6.719,'lamp')
    # Ramp and aft pressure panel have separate hinges. The overhead panel
    # lifts into the aft crown and carries the two suspended tracks.
    k='ramp'
    split=RAMP+6.30
    joint(k,P(RAMP,0,FLOOR),YAX,rad(-29.4),'cargo_aft','fuselage',
          motion=[(0,0),(.24,0),(.94,1),(1,1)])
    a,b=RAMP+.044,split-.042
    def floor(s):return FLOOR+(s-RAMP)*.269
    strip('Load ramp',[[P(max(s,RAMP+.044+(floor(s)-z)*.649),y,z) for y,z in [(-2.201,floor(s)),(2.201,floor(s)),
          (2.201,chin(s)+.237),(1.776,chin(s)+.107),(1.013,chin(s)+.036),(0,chin(s)),
          (-1.013,chin(s)+.036),(-1.776,chin(s)+.107),(-2.201,chin(s)+.237)]]
          for s in span(a,b,29)],'alloy','fuselage',k,True,True)
    for y in (-1.5,1.5):
        strip('Skid lane',[[P(s,d,floor(s)+.014) for d in (y-.418,y+.418)]
              for s in (a+.02,b-.022)],'dusk','fuselage',k)
    for s in span(a+.18,b-.05,24):
        pin('Ramp grip',(s,-2.117,floor(s)+.019),(s,2.117,floor(s)+.019),.017,'steel','fuselage',k,n=8)
    # At full stroke, run the shallow hinged toes out to meet the apron.
    for j,t in SIDES:
        toe='toe_'+t
        p=b-.068
        joint(toe,P(p,0,floor(p)+.092),YAX,rad(-184.66),'cargo_aft','fuselage',k,
              motion=[(0,0),(.65,0),(1,1)])
        u,v=j*.68,j*2.166
        pin('Toe shaft',(p,u,floor(p)+.092),(p,v,floor(p)+.092),.044,'steel','fuselage',toe)
        for y in (j*.849,j*1.451,j*1.941):
            pin('Toe bracket',(p,y,floor(p)),(p,y,floor(p)+.092),.026,'steel','fuselage',k)
        strip('Threshold shoe',[[P(p-s,y,floor(p)+.092-s*.269+z)
              for s,z in [(.036,-.018),(.053,.043),(1.73,.034),(1.764,.009)]]
              for y in [u,v]],'steel','fuselage',toe,True,True)
    up='upper_hatch'
    joint(up,P(END-.05,0,6.21),YAX,rad(-16.74),'cargo_aft','fuselage',
          motion=[(0,0),(.72,1),(1,1)])
    strip('Rear panel',[[P(max(s,split+.049+.301*(.188-off)),y,chin(s)+.191-.187*(1-(y/2.213)**2)+off) for off,ys in
          [(.0,span(-2.213,2.213,28)),(.132,span(2.213,-2.213,28))] for y in ys]
          for s in span(split+.038,END-.097,35)],'alloy','fuselage',up,True,True)
    for j,_ in SIDES:
        pin('Panel track',(split+.122,j*1.22,chin(split+.122)+.213),
            (END-.164,j*1.22,chin(END-.164)+.213),.057,'steel','fuselage',up)
        for s in span(split+.34,END-.39,9):
            pin('Hatch rib',(s,j*1.891,chin(s)+.247),(s,j*.145,chin(s)+.138),.043,'steel','fuselage',up)
    for s in (RAMP,END):
        strip('Transom',[[P(s,y,bottom(s,y)),P(s,y,chin(s)+.238)] for y in span(-HW,HW,52)],
              'alloy','fuselage')


STROKE=[((10+i)/60,t*t*(3-2*t)) for i in range(41) for t in (i/40,)]
FOLD=[(0,0),*STROKE,(1,1)]
LATCH=[(0,1),(51/60,1),(54/60,.79),(59/60,.037),(1,0)]
CYCLE=[(0,0),(2/60,.124),(8/60,1),*LATCH[1:]]

def pod(j):
    # Long sponson with a flattened underside and a soft shoulder. The roof,
    # side and return beneath the lip are never carried across the bay mouth.
    def rib(s):
        factor,h,mid=c.profile([(14.28,.24,2.782,3.06),(14.49,.49,2.791,3.07),
           (15.128,.776,2.82,3.18),(16.415,.91,2.791,3.29),(M0,1,2.696,3.35),
           (M1,1,2.696,3.35),(32,.892,2.736,3.35),(34.166,.73,2.872,3.437),
           (35.46,.513,3.051,3.148),(36.69,.313,3.387,2.909),(37.717,.058,3.796,2.588)],s)
        def pt(y,z):
            return P(s,j*(mid+(y-TRACK)*factor),h+(z-2.696)*factor)
        return pt
    # Fixed cross-sectional path runs from the inboard edge of the roof
    # round the outer flank to the outboard door hinge.
    outline=[(2.244,3.759),(2.542,3.959),(2.927,4.043),(3.355,4.052),
       (3.873,3.982),(4.312,3.797),(4.694,3.352),(4.855,2.845),
       (4.814,2.331),(4.713,2.074),(4.611,1.898),(4.441,1.72)]
    pts=c.sampled([(i,*p) for i,p in enumerate(outline)],.25)
    for a,b,n in [(14.28,DA,35),(DA,DB,17),(DB,M0,7),(M0,M1,18),(M1,37.717,51)]:
        def section(s):
            p=rib(s)
            row=[p(y,z) for _,y,z in pts]
            if a!=M0:
                row+=[p(y,z) for y,z in ((3.846,1.289),(3.291,1.25),(2.763,1.287),
                       (2.304,1.353),(1.936,1.624),(1.787,2.771))]
            return row
        rows=[section(s) for s in span(a,b,n)]
        if a==DA:
            strip('Pod return',[row[len(pts)-1:-1] for row in rows],'alloy','fuselage')
            strip('Pod header',[row[:22] for row in rows],'alloy','fuselage')
            entry(j,rib,pts[21:])
        else:
            strip('Pod crown',rows,'alloy','fuselage',closed=a!=M0,caps=False)
            for i,s in ((0,a),(-1,b)):
                if s in (14.28,37.717,M0,M1) and a!=M0:
                    mesh('Pod end',rows[i],[tuple(range(len(rows[i])))],'alloy','fuselage',smooth=False)
    p=rib(14.28)
    oval('Pod intake',p(3.35,2.697),(.108,.294,.261),'gasket','fuselage')
    oval('Intake core',p(3.35,2.697)+Vector((.078,0,0)),(.063,.249,.221),'ink','fuselage')
    for s in (17.16,18.068):
        strip('Prop warning',[[rib(x)(y+.022,z+.018 if z>2.71 else z-.019) for _,y,z in pts]
              for x in (s-.052,s+.052)],'red','fuselage')
    for s in (18.779,21.11,30.77,31.26):
        rail('Panel',[rib(s)(y+.011,z+.01 if z>2.71 else z-.007) for _,y,z in pts],.013,'steel')
    for z in (2.371,2.978):
        oval('Bleed vent',P(16.546,j*(4.60 if z<2.6 else 4.679),z),(.174,.064,.163),'graphite','fuselage')
    oval('Approach light',P(14.781,j*3.193,1.976),(.112,.158,.132),'lamp','fuselage')
    # Close the two pressure-shell returns behind the bay sidewalls.
    for s in (M0,M1):
        strip('Pressure return',[[point(s,t,j),P(s,j*(TRACK-MW),point(s,t,j).z)]
              for t in span(-math.acos((TRACK-MW)/dims(s)[0]),phi(s,3.79),17)],'steel','fuselage')

def nose_bay():
    # Forward pair closes with the leg down. The aft edge wraps around
    # the narrow exposed strut, with a small final closure plate.
    a,b,w,h=N0,N1,NW,4.363
    block('Nose roof',a,b,-w,w,h,h+.033,'dusk','gear')
    for s in (a,b):
        strip('Bay head',[[P(s,u,z) for z in (bottom(s,u),h)] for u in span(-w,w,38)],'dusk','gear')
        strip('Bay end lip',[[P(s+d,u,bottom(s+d,u)+.095) for d in ((-.076,.078) if s==a else (-.037,.034))]
              for u in span(-w,w,38)],'graphite','gear')
    for j,side in SIDES:
        lip=j*w
        strip('Bay wall',[[P(s,lip,z) for z in (bottom(s,w),h)] for s in span(a,b,49)],'dusk','gear')
        strip('Forward lip',[[P(s,j*u,bottom(s,u)+.069) for u in (w-.094,w+.013)]
              for s in span(a,6.755,33)],'graphite','gear')
        strip('Hinge liner',[[P(s,j*(w-.012),bottom(s,w)+dz) for dz in (.03,.17)]
              for s in span(a,b,39)],'graphite','gear')
        strip('Hinge rail',[[P(s,j*u,bottom(s,u)+.144) for u in (w-.099,w+.012)]
              for s in span(a,b,39)],'steel','gear')
        for s in span(a+.148,b-.144,7):
            pin('Bay rib',(s,lip,bottom(s,w)+.163),(s,lip,h),.028)
        for i,(u,v) in enumerate(((a,6.919),(6.919,7.486),(7.486,b))):
            # The wheels clear the aft panel as they swing forward.
            # Only the two leaves ahead of the strut need to open.
            key=None
            if i==0:
                key='cover_N'+side
                p,q=[P(s,lip,bottom(s,w)-.023) for s in (u,v)]
                joint(key,p,q-p,rad(98),'gear','gear',probe=P(u,0,bottom(u,0)),
                      want=(0,0,-1),motion=(CYCLE if j<0 else [(0,0),(2/60,0),(9/60,1),(51/60,1),(58/60,0),(1,0)]))
            def pt(s,r,d):return P(s,j*r,bottom(s,r)+d)
            low=.261 if i in (1,2) else .013
            strip('Nose leaf',[[pt(s,r,z) for z,rs in ((0,span(low,w-.024,21)),
                 (.027,span(w-.024,low,21))) for r in rs]
                 for s in span(u+.009,v-.009,31)],'alloy','gear',key,True,True)
            if j==1 and i==0:
                strip('Rebate',[[pt(s,r,.042) for r in (-.049,.063)] for s in span(u+.01,v-.01,23)],
                      'graphite','gear',key)
            if i in (0,1):
                s0=6.896 if i==0 else 6.943
                strip('Stop lip',[[pt(s,r,.053) for r in span(.272,w-.029,21)]
                    for s in span(s0-.022,s0+.02,4)],'graphite','gear',key)
            for f in (.179,.764):
                s=u+(v-u)*f
                rail('Inner arch',[pt(s,r,.034) for r in span(low+.069,w-.129,16)],.017,'steel','gear',key)
    # Slide the strut slot open while both forward leaves swing out.
    slide('cover_slot','gear','gear',(0,.522,0),motion=CYCLE)
    strip('Slot shutter',[[P(s,y,bottom(s,y)+z) for z,ys in
          ((.082,span(-.295,.295,15)),(.104,span(.295,-.295,15))) for y in ys]
          for s in span(6.789,7.507,24)],'alloy','gear','cover_slot',True,True)
    # The second shutter slides in the opposite direction. This keeps
    # its entire stroke ahead of the forward freight bulkhead.
    slide('cover_notch','gear','gear',(0,-.509,0),motion=LATCH)
    strip('Notch',[[P(s,y,bottom(s,y)+z) for z,ys in
          ((.118,span(-.288,.288,15)),(.143,span(.288,-.288,15))) for y in ys]
          for s in span(7.427,b-.014,22)],'dusk','gear','cover_notch',True,True)

def main_bay(j,t):
    # The close-up of the displayed aircraft shows a curved panel lying
    # against the outside of the pod, with the wheels visible from the side.
    # Guide radii and the concealed drive are inferred, not factory drawings.
    a,b,y=M0,M1,TRACK
    h,r=2.706,1.613
    alpha=math.asin((MW+.087)/r)
    def arc(s,u,off=0):
        return P(s,j*(y+(r+off)*sin(u)),h-(r+off)*cos(u))
    def sill(d):return h-math.sqrt((r-.12)**2-d**2)
    for sign in (-1,1):
        v=y+MW*sign
        strip('Bay wall',[[P(s,j*v,z) for z in (sill(MW),3.751)] for s in (a,b)],'dusk','gear')
        if sign<0:
            strip('Keel return',[[P(s,j*v,z) for z in (bottom(s,v),sill(MW))]
                  for s in span(a,b,22)],'alloy','gear')
        for s in span(a+.112,b-.107,8):
            pin('Pod stiffener',(s,j*v,sill(MW)+.033),(s,j*v,3.697),.024)
        strip('Closed stop',[[arc(s,sign*u,-.097) for u in span(.691,.838,8)] for s in (a,b)],'dusk','gear')
    block('Well roof',a,b,j*(y-MW),j*(y+MW),3.743,3.781,'dusk','gear')
    for s in (a,b):
        strip('Bay head',[[P(s,j*(y+d),z) for z in (sill(d),3.746)] for d in span(-MW,MW,32)],'dusk','gear')
        strip('Edge seal',[[arc(s+d,u,-.066) for d in (-.112,.112)] for u in span(-alpha,alpha,39)],'graphite','gear')
        strip('Guide frame',[[arc(s+d,u,-.096) for d in (-.165,.165)] for u in span(-alpha,alpha,36)],'steel','gear')
    k='cover_'+t
    joint(k,P(a,j*y,h),XAX,j*rad(92.5),'gear','gear',motion=LATCH)
    strip('Rolling shield',[[arc(s,u,d) for d,us in [(0,span(-alpha,alpha,53)),
            (-.026,span(alpha,-alpha,53))] for u in us]
            for s in span(a+.036,b-.036,44)],'alloy','gear',k,True,True)
    for s in span(a+.172,b-.172,10):
        rail('Sliding rib',[arc(s,u,-.033) for u in span(-alpha+.035,alpha-.035,34)],.018,'steel','gear',k)
    for s in [a+.433,b-1.114]:
        for v in span(s,s+.59,8):
            rail('Louvre',[arc(v,u,.012) for u in span(.334,.612,7)],.019,'graphite','gear',k)

def linkage(tag,s,y,h,sign,angle):
    # Equal bars going over centre in the narrow space between the two tyres.
    # Side view in metres, with +x pointing along the retraction path.
    base=Vector((.61,.31))
    lower=Vector((.192,-.89))
    size=(base-lower).length*.512
    def points(q):
        t=q*abs(angle)
        joint2=Vector((.192*cos(t)+.89*sin(t),.192*sin(t)-.89*cos(t)))
        delta=joint2-base
        elbow=(joint2+base)/2+Vector((-delta.y,delta.x))*math.sqrt(size**2/delta.length_squared-.25)
        return elbow,joint2
    def at(p):return P(s-p.x*sign,y,h+p.y)
    k0=points(0)[0]
    for i,node in enumerate([base,lower]):
        key='brace_'+tag+str(i)
        origin=k0-node
        path=[]
        for t,f in STROKE:
            k,b=points(f)
            v=k-(b if i else base)
            a=math.atan2(origin.y*v.x-origin.x*v.y,origin.dot(v))*sign
            if i:a-=angle*f
            while path and a-path[-1][1]>pi:a-=tau
            while path and a-path[-1][1]<-pi:a+=tau
            path.append((t,a))
        joint(key,at(node),YAX,1,'gear','gear','gear_'+tag if i else None,
              motion=[(0,0),*path,(1,path[-1][1])])
        rod('Side stay',at(node),at(k0),.042,'alloy','gear',key)
        cross=Vector((0,.089,0))
        rod('Link bush',at(node)-cross,at(node)+cross,.06,'chrome','gear',key)
    rod('Knee',at(k0)-cross,at(k0)+cross,.046,'chrome','gear','brace_'+tag+'0')
    pin('Stay mount',(s-.61*sign,y,h+.31),(s-.61*sign,y,4.364 if tag=="N" else 3.75),.062,'steel')
    pin('Side lug',(s-.192*sign,y,h-.89),(s,y,h-.89),.053,'steel','gear','gear_'+tag)

def leg(tag,s,y):
    nose=tag=='N'
    sign=1 if nose else -1
    r,w,sp=(.725,.58,.447) if nose else (.875,.73,.548)
    h=3.329 if nose else 2.641
    angle=rad(-91 if nose else 91)
    k='gear_'+tag
    joint(k,P(s,y,h),YAX,angle,'gear','gear',motion=FOLD)
    pin('Bearing',(s,y-.135,h),(s,y+.135,h),.097)
    block('Bearing web',s-.094,s+.094,y-.12,y+.12,h,4.357 if nose else 3.727,'steel','gear')
    pin('Upper barrel',(s,y,h),(s,y,r+.672),.111,'control','gear',k,24)
    for z in [h-.243,h-.719,r+.696]:
        pin('Stop ring',(s,y,z),(s,y,z+.058),.132,'steel','gear',k,24)
    pin('Chrome slider',(s,y,r+.445),(s,y,r+.743),.073,'chrome','gear',k,20)
    lower=k
    if nose or tag.endswith('0'):
        lower='steer' if nose else 'caster_'+tag
        joint(lower,P(s,y,r+.5),ZAX,rad(35 if nose else 7.5),'steer','gear',k)
    pin('Trailing fork',(s-.079,y,r+.487),(s-.114,y,r+.119),.073,'steel','gear',lower)
    pin('Beam link',(s-.114,y,r+.119),(s,y,r),.076,'steel','gear',lower)
    pin('Axle',(s,y-sp-.041,r),(s,y+sp+.041,r),.083,'steel','gear',lower)
    pin('Fork head',(s-.079,y,r+.466),(s+.038,y,r+.471),.067,'alloy','gear',lower)
    rail('Oleo line',[P(s+sign*dx,y+.068,z) for dx,z in [(.031,r+.702),(.126,r+.859),
           (.133,h-.222),(.084,h-.115)]],.014,'graphite','gear',k)
    axle='wheel_'+tag
    joint(axle,P(s,y,r),YAX,tau,'wheels','gear',lower)
    for j,t in SIDES:
        braked_wheel(t,P(s,y+j*sp,r),axle,r,w/1.026)
    linkage(tag,s,y,h,sign,angle)

def gear():
    nose_bay()
    leg('N',NOSE,0)
    for j,t in SIDES:
        pod(j)
        y=j*TRACK
        main_bay(j,t)
        for i in range(3):
            leg(t+str(i),MAIN+(i-1)*2.55,y)

def configure():
    reset(L,'blue')
    for k,rgb in dict(blade=(.029,.042,.059),steel=(.292,.34,.387),chrome=(.614,.686,.734),
              alloy=(.571,.632,.689),control=(.766,.809,.844),rubber=(.019,.022,.026),
              dusk=(.134,.163,.19),slate=(.119,.197,.308),graphite=(.058,.073,.089),
              azure=(.02,.184,.531),navy=(.008,.056,.239),gasket=(.011,.018,.029),
              port=(.019,.073,.104),lamp=(.943,.922,.867)).items():
        d.M[k]=c.material(k,rgb,.562 if k in ('chrome','steel') else .17)
    d.X=X

def engine(j,tag,i):
    from antonov_contra import rotor
    y,z,s=j*(6.866,13.411)[i],6.118,17.16+.058*i
    name=tag+str(i)
    rotor(P,s,y,z,name)
    rotor(P,s+.908,y,z,name,True)
    # NK-12MA: intake below the gearbox, long oval nacelle blended
    # into the wing and a service panel on its outboard side.
    shape=[(1.37,.527,-.048,.562),(1.519,.683,-.124,.797),(1.787,.862,-.148,1.058),
           (2.138,.96,-.082,1.151),(3.414,.989,.012,1.184),
           (4.072,.948,.046,1.171),(5.121,.889,.049,1.08),
           (6.22,.76,.113,.889),(7.279,.614,.269,.731),
           (7.891,.481,.487,.422),(8.294,.248,.578,.202)]
    def at(u,t,h=0):
        w,a,b=c.profile(shape,u)
        return P(s+u,y+j*(w+h)*cos(t),z+a+(b+h)*sin(t))
    lo,hi=2.185,3.721
    bottom,top=-.593,.694
    for a,b in ((1.37,lo),(lo,hi),(hi,8.294)):
        strip('Nacelle shell',[[at(u,t) for t in (span(top,tau+bottom,52) if a==lo else span(0,tau,66)[:-1])]
              for u in span(a,b,math.ceil((b-a)*11))],'white','engine',closed=a!=lo)
    for end in (1.37,8.294):
        strip('Nacelle bulkhead',[[at(end,t),P(s+end,y,z+c.profile(shape,end)[1])]
            for t in span(0,tau,66)],'steel','engine')
    key='cowling_'+name
    p,q=at(lo,top,.077),at(hi,top,.077)
    joint(key,p,q-p,rad(82),'engine_access','engine',probe=at(lo,bottom),want=(0,j,0))
    strip('Curved access',[[at(u,t,h) for h,ts in [(0,span(bottom+.022,top-.024,24)),
          (-.033,span(top-.024,bottom+.022,24))] for t in ts]
          for u in span(lo+.023,hi-.025,19)],'white','engine',key,True,True)
    for u in (2.369,3.378):
        rail('Cowl former',[at(u,t,-.048) for t in span(bottom+.08,top-.087,23)],.026,'steel','engine',key)
        rod('Case latch',at(u,-.431,.011),at(u+.107,-.431,.011),.014,'dusk','engine',key)
    for f in (.091,.537,.879):
        rod('Hinge',p.lerp(q,f),p.lerp(q,f+.083),.034,'chrome','engine',key)
    rod('Powerplant core',P(s+lo-.056,y,z),P(s+hi+.062,y,z),.58,'steel','engine',n=36)
    for u in span(lo+.073,hi-.071,7):
        rod('Powerplant ring',P(s+u-.039,y,z),P(s+u+.039,y,z),.622,'chrome','engine',n=36)
    for t,m in ((-.391,'gold'),(-.187,'graphite'),(.243,'alloy'),(.431,'steel')):
        rail('Powerplant harness',[P(s+u,y+j*r*cos(t),z+r*sin(t)) for u,r in
             [(lo,.549),(lo+.164,.684),((hi+lo)/2,.72),(hi-.151,.68),(hi,.511)]],.031,m,'engine')
    for u in (1.89,4.011,5.34):
        rail('Joint seam',[at(u,t,.004) for t in span(0,tau,54)],.014,'steel','engine')
    for a,b in [(-.52,.21),(pi-.21,pi+.52)]:
        for u in span(4.12,4.57,6):
            rail('Cooling port',[at(u,t,.008) for t in span(a,b,11)],.022,'dusk','engine')
    strip('Chin inlet',[[P(s+u,y+r*cos(t),z-.774+.536*r*sin(t)) for t in span(0,tau,38)[:-1]]
         for u,r in [(2.086,.709),(1.791,.644),(1.477,.587),(1.431,.539),(1.47,.489),(1.821,.461)]],
          'alloy','engine',None,True)
    oval('Intake shadow',P(s+1.541,y,z-.774),(.038,.492,.25),'gasket','engine')
    for f in (0,):
        strip('Exhaust',[[P(s+u,y+f*.37+r*cos(t),z+h+r*sin(t)*.71)
              for t in span(0,tau,28)[:-1]] for u,h,r in
              [(5.47,-.687,.608),(6.312,-.815,.605),(7.08,-.924,.544),
               (7.08,-.924,.498),(6.852,-.879,.49)]],'steel','engine',None,True)
        oval('Exhaust throat',P(s+6.913,y+f*.37,z-.903),(.024,.497,.37),'dark','engine')

def wing(j,t):
    def le(y):return 21.26+max(0,y-3.715)*.106
    def te(y):return 29.437-max(0,y-3.715)*.097
    def z(y):return 7.274-max(0,y-13.411)*.028
    w=d.Surface(le,te,z,lambda y:.15-y/1610,YAX,ZAX,j)
    for a,b,end in ((0,3.715,1),(3.715,13.411,.662),(13.411,18.504,.662),(18.504,31.588,.721)):
        w.solid('Main wing box',span(a,b,28),0,end,'white','wing',nf=47)
    for i,(aa,bb) in enumerate([(3.715,8.675),(8.675,13.411),(13.411,18.504)]):
        a,b=aa+.046,bb-.046
        for name,start,end,h,deg in [('vane',.696,.774,.748,16),('flap',.805,1,1.293,38)]:
            k=name+'_'+t+str(i)
            p,q=[w.point(y,start+.018,0,-h) for y in (a,b)]
            joint(k,p,q-p,rad(deg),'flaps','wing',probe=w.point(a,end),want=(0,0,-1))
            w.solid('Deflector' if name=='vane' else 'Fowler',span(a,b,20),start,end,
                    'control','wing',k,nf=19)
            # Dark bands visible along the underside behind the hot section.
            for centre in (6.866,13.411):
                u,v=max(a+.04,centre-.98),min(b-.04,centre+.98)
                if v>u:
                    strip('Exhaust band',[[w.point(y,f,-1,-.01)
                         for f in span(start+.001,end-.001,21)] for y in span(u,v,14)],
                         'graphite','wing',k)
            for y in (a+.671,b-.671):
                pin0=w.point(y,start+.017,-1,.012)
                pin1=w.point(y,start+.038,0,-h*.64)
                rod('Carrier',pin0,pin1,.041,'steel','wing',k)
                rod('Hinge boss',pin1-Vector((0,.069,0)),pin1+Vector((0,.069,0)),.071,'alloy','wing',k)
                if name=='flap':
                    strip('Aft fairing',[[w.point(y+.115*m*cos(u),f,0,l+.106*m*sin(u))
                        for u in span(0,tau,20)[:-1]] for f,l,m in
                       [(.786,-.764,.45),(.839,-.849,1),(.909,-.829,.943),(1.032,-.606,.063)]],
                          'alloy','wing',k,True,True)
        for y in (a+.671,b-.671):
            strip('Forward fairing',[[w.point(y+.119*m*cos(u),f,0,l+.125*m*sin(u))
                  for u in span(0,tau,20)[:-1]] for f,l,m in
                  [(.435,-.367,.13),(.541,-.449,.911),(.628,-.526,1),(.68,-.681,.911),(.741,-.73,.562)]],
                  'alloy','wing',None,True,True)
            rail('Guide',[w.point(y+.156,f,0,h) for f,h in
                 ((.583,-.291),(.644,-.561),(.748,-.687),(.831,-.759),(.902,-.848))],.027,'steel','wing')
        for lo,hi,parent in [(.659,.6945,None),(.772,.8035,'vane_'+t+str(i))]:
            strip('Slot lip',[[w.point(y,f,1,-.012) for f in span(lo,hi,7)] for y in span(a,b,20)],
                  'steel','wing',parent)
    # Three separate aileron sections. The two inboard servo tabs can move
    # relative to the primary surface. Their pivots follow the ailerons.
    def round_leading(key,a,b,hinge,reach):
        def rib(y):
            radius=(w.point(y,hinge,1)-w.point(y,hinge)).length
            return [w.point(y,hinge-reach*cos(q),0,radius*sin(q)) for q in span(-pi/2,pi/2,24)]
        strip('Rounded nose',[rib(y) for y in span(a,b,29)],'control','wing',key)
    def pivot(key,ch,a,b,hinge,deflection,parent=None):
        p,q=w.point(a,hinge),w.point(b,hinge)
        joint(key,p,q-p,rad(deflection),ch,'wing',parent,probe=w.point(a,1),want=(0,0,j))
    for i,(lo,hi) in enumerate(((18.591,22.827),(22.911,27.132),(27.226,31.529))):
        key='aileron_'+t+str(i)
        pivot(key,'ailerons',lo,hi,.763,21)
        round_leading(key,lo,hi,.763,.0396)
        if i==2:
            w.solid('Aileron',span(lo,hi,24),.763,1,'control','wing',key,nf=22)
            continue
        a,b=lo+.594,hi-.376
        for l,r,f in [(lo,a,1),(a,b,.917),(b,hi,1)]:
            w.solid('Aileron',span(l,r,15),.763,f,'control','wing',key,nf=21)
        tab=key+'_tab'
        pivot(tab,'roll_trim',a,b,.932,9,key)
        round_leading(tab,a+.024,b-.024,.932,.0129)
        w.solid('Servo tab',span(a+.024,b-.024,14),.932,1,'steel','wing',tab,nf=12)
    for y in [3.715,8.675,13.411,18.504,22.856,27.177]:
        rail('Wing seam',[w.point(y,f,1,.006) for f in span(.01,.661,30)],.009,'steel','wing')
    strip('Wing end',[[w.point(y,.5-q*cos(f),0,.137*h*sin(f)) for f in span(0,tau,54)[:-1]]
          for y,q,h in [(31.571,.498,1.111),(31.88,.494,1.02),(32.115,.362,.839),(32.2,.196,.171)]],
          'red','wingtip',None,True,True)
    oval('Position light',P(24.518,j*31.911,z(32)),(.212,.117,.093),'red' if j>0 else 'green','wingtip')
    oval('Landing light',w.point(15.41,.011,-1,.028),(.122,.346,.123),'lamp','wing')

def build():
    before=d.X
    try:
        configure()
        for j,t in SIDES:
            shell(j)
            cockpit(j)
            wing(j,t)
            for i in (0,1):engine(j,t,i)
        gear()
        hold()
        vs,hs=tail_unit('an22')
        for ob in d.OBJECTS:ob['modelLabel']=True
        prepare_skin()
        anchors=dict(cockpit=P(4.182,.236,6.823),windshield=P(2.317,.724,5.486),
            fuselage=P(27.119,2.861,4.903),gear=P(MAIN,TRACK,.875),
            engine=P(18.31,6.866,6.118),wing=P(24.182,18.2,7.15),wingtip=P(25.5,31.867,6.762),
            vstab=vs,hstab=hs)
        labels=dict(LABELS,steer=('前輪與首排主輪轉向','Nose and lead main steering','前輪と主脚前列操向'),
            cabin_doors=('兩側登機門與梯子','Crew entrances and ladders','左右の乗降扉と梯子'),
            cargo_aft=('後貨艙門與坡道','Rear door and ramp','後部貨物扉とランプ'),
            roll_trim=('副翼伺服片','Aileron servo tabs','補助翼サーボタブ'))
        controls=[(k,tr(*v),-1 if k in ('steer','roll_trim','ailerons','elevators','rudder') else 0)
            for k,v in labels.items() if any(r['channel']==k for r in d.RIG.values())]
        d.export_model('an22','an22','SKY ARCHIVE / An-22A UR-09307',controls,anchors,animate,
             takeoff=dict(batch=312,revision=3,wheelRadius=.875*12/L,wheelCycleTurns=6,
                  engines=4,propellerBlades=4,rotorRows=2,takeoffFlaps=.542,
                  viewExtent=round(6.1*B/L,3),fixedGear=False,tailwheel=False,concept=False))
    finally:d.X=before

if __name__=='__main__':build()
