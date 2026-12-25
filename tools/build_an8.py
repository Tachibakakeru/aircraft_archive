"""An-8 production transport, CCCP-13361 livery study in metres.
Station s aft from navigator's nose, y port, z above ground. See references
in fleet44_references.json. Hatch linkage, sections and stops are illustrative.
"""
from functools import lru_cache
from airframe_parts import *
from transport_parts import animate, braked_wheel

L,B,H=30.74,37.,10.05
SIDES=((1,'L'),(-1,'R'))
XAX,YAX,ZAX=(1,0,0),(0,1,0),(0,0,1)
NOSE,MAIN,TRACK=4.97,13.34,1.955
N0,N1,NW=4.566,6.98,.572
M0,M1,IN,OUT=12.953,16.04,1.347,2.563
AE,BE=18.36,25.76
P0,P1=10.02,10.99
CZ=2.85
def X(s):return L/2-s
def P(s,y,z):return Vector((X(s),y,z))
def ease(a,b,n):return [a+(b-a)*(.5-.5*cos(t)) for t in span(0,pi,n)]
def curve(ps,s):return c.profile(ps,s)[0]
def path(rows):return [P(*p) for p in rows]
def rail(name,pts,r,mat,part='fuselage',key=None):
    rows=[]
    up=Vector(ZAX)
    for i,p in enumerate(pts):
        w=(pts[min(len(pts)-1,i+1)]-pts[max(i-1,0)]).normalized()
        if abs(w.dot(up))>.998:up=Vector(XAX) if abs(w.x)<.95 else Vector(YAX)
        v=w.cross(up).normalized()
        up=v.cross(w)
        rows.append([p+r*(up*cos(t)+v*sin(t)) for t in span(0,tau,10)[:-1]])
    strip(name,rows,mat,part,key,True,True)

def rib(name,ps,r,mat,part='fuselage',key=None):
    rail(name,path(ps),r,mat,part,key)

def plate(name,a,b,lo,hi,base,top,mat,part='fuselage',key=None):
    mesh(name,[P(s,y,z) for s in (a,b) for y,z in [(lo,base),(hi,base),(hi,top),(lo,top)]],
         grid_faces(2,4),mat,part,key,False)

# Separate upper/lower sections preserve the shoulder below the stepped cockpit
# and a constant-width opening below the upswept cargo crown.
STATIONS=[
 (0,.025,2.685,2.66,2.715),(.047,.212,2.685,2.517,2.855),
 (.29,.526,2.704,2.263,3.057),(.79,.841,2.734,1.977,3.343),
 (1.26,1.068,2.795,1.803,3.551),(1.94,1.298,2.832,1.573,3.745),
 (2.56,1.452,2.851,1.412,3.882),(3.015,1.528,2.854,1.317,3.968),
 (3.446,1.59,2.85,1.239,4.218),(3.827,1.643,2.85,1.178,4.482),
 (4.118,1.68,2.85,1.143,4.614),(4.881,1.742,2.85,1.058,4.724),
 (6.376,1.788,2.85,.983,4.803),(8.326,1.825,2.85,.931,4.831),
 (10.02,1.834,2.85,.925,4.842),(15.95,1.834,2.85,.925,4.842),
 (17.18,1.764,2.85,.925,4.842),(AE,1.475,2.85,.925,4.842),
 (21.18,1.475,3.32,1.932,4.871),(24.24,1.475,3.83,3.015,4.904),
 (BE,1.475,4.0833,3.553,4.935),(26.74,1.21,4.19,3.773,4.963),
 (27.88,.822,4.292,3.913,4.956),(28.64,.696,4.351,3.954,4.932),
 (29.33,.646,4.375,3.97,4.924),(29.973,.488,4.388,4.018,4.867),
 (30.48,.32,4.401,4.142,4.716),(30.74,.059,4.392,4.35,4.47)]
@lru_cache(None)
def dims(s):
    w,z,b,t=c.profile(STATIONS,s)
    if AE<=s<=BE:z=CZ+(s-AE)/6
    return w,z,b,t

def point(s,a,j,h=0):
    w,z,b,t=dims(s)
    return P(s,(w+h)*j*cos(a),z+((t-z if a>=0 else z-b)+h)*sin(a))

def bottom(s,y):
    w,z,b,t=dims(s)
    return z-(z-b)*math.sqrt(max(0,1-(y/w)**2))

def wall(s,z,j,h=0):
    w,mid,b,t=dims(s)
    return P(s,j*(h+w*math.sqrt(max(0,1-((z-mid)/(t-mid if z>mid else mid-b))**2))),z)

def shell(j):
    for a,b in zip([0,.289,1.28,3.14,N0,N1,P0,P1,M0,M1,AE,BE,28.98],
                   [.289,1.28,3.14,N0,N1,P0,P1,M0,M1,AE,BE,28.98,L]):
        def row(s):
            w,z,bottom_z,top=dims(s)
            lo,hi=-pi/2,pi/2
            if a==N0:lo=-math.acos(NW/w)
            if a==M0:lo=math.asin((2.348-z)/(z-bottom_z))
            if a==AE:lo=0
            if a==P0:lo=math.asin((3.493-z)/(top-z))
            return [point(s,t,j) for t in span(lo,hi,43)]
        ss=span(a,b,max(8,math.ceil((b-a)/.085)))
        strip('Pressure shell',[row(s) for s in ss],'alloy','fuselage')
        if a==P0:
            strip('Entry sill',[[point(s,t,j) for t in span(-pi/2,math.asin((1.616-CZ)/(CZ-.925)),17)]
                  for s in ss],'alloy','fuselage')
        if a==M0:
            strip('Tunnel skin',[[P(s,y*j,bottom(s,y)) for y in span(0,IN,18)] for s in ss],'alloy','fuselage')
    # Light alloy dividers leave a visible frame between the dark nose panes.
    for s,cuts in ((.026,(-1.42,1.457)),(.497,(-1.29,1.416)),(1.298,(-1.28,1.41))):
        rail('Frame bow',[point(s,t,j,.024) for t in span(*cuts,38)],.016,'alloy','windshield')
    for angles in ((-.18,-.26),(.73,.61)):
        for u,v,t in ((.03,.497,angles[0]),(.497,1.298,angles[1])):
            rail('Mullion',[point(s,t,j,.024) for s in span(u,v,16)],.018,'alloy','windshield')
    # The aerial navigator sees through three bands of individually framed lights.
    for u,v,cuts in [(.025,.492,(-1.42,-.18,.73,1.464)),(.501,1.299,(-1.28,-.26,.61,1.41))]:
        for lo,hi in zip(cuts,cuts[1:]):
            pane('Navigator',lambda s,t,h:point(s,t,j,h),[(u,lo),(v,lo),(v,hi),(u,hi)],
                 'windshield',radius=.094,off=.017)
    def nosepaint(s):
        trim=curve([(1.298,.791),(2.61,.849),(3.34,.992),(3.893,1.54)],s)
        return [point(s,a,j,.008) for a in span(trim,pi/2,27)]
    strip('Glare shield',[nosepaint(s) for s in span(1.306,3.887,34)],'graphite','cockpit')
    for args in [[(3.045,1.563),(3.229,.934),(3.889,.996),(3.771,1.566)],
                 [(3.269,.911),(3.52,.675),(4.113,.723),(3.932,.977)],
                 [(3.566,.659),(4.436,.569),(4.376,.938),(3.969,.957)],
                 [(4.489,.556),(5.195,.483),(5.087,.882),(4.423,.937)]]:
        pane('Pilot pane',lambda s,a,h:point(s,a,j,h),args,'windshield',radius=.08,off=.023)
    rail('Centre post',[point(s,1.569,j,.031) for s in span(3.048,3.784,20)],.019,'alloy','windshield')
    for a in (1.025,1.526):
        rail('Wiper arm',[point(3.14+t*.358,a-.062*t,j,.038) for t in span(0,1,6)],.01,'ink','windshield')
    # Three-piece side belt, follows the rear cargo chine upwards.
    def belt(s):
        z=curve([(1.437,2.694),(4.28,2.873),(18.25,2.873),(25.712,4.135)],s)
        half=curve([(1.437,.003),(4.28,.198),(18.26,.198),(25.712,.012)],s)
        return z-half,z+half
    for a,b in ((1.437,P0),(P1,AE),(AE,25.712)):
        strip('Cobalt band',[[wall(s,z,j,.008) for z in span(
               max(belt(s)[0],dims(s)[1] if a==AE else -1),belt(s)[1],8)] for s in span(a,b,126)],
              'stripe','fuselage')
    for s in (5.791,7.94,9.091,12.402,13.92,15.421,16.88,18.965):
        port(s,2.87 if s<AE else 3.134,j)
    for s in (7.16,9.78,11.218,17.483,22.931,26.83):
        rail('Skin joint',[point(s,t,j,.0025) for t in span(-1.57 if s<AE or s>BE else .013,1.565,53)],.004,'steel')
    entry(j)
    registration(j)

def port(s,z,j,key=None):
    for a,b,mat,h in ((.173,.148,'chrome',.014),(.149,.133,'ink',.019),(.134,.001,'window',.021)):
        strip('Round window',[[wall(s+r*cos(t),z+r*sin(t),j,h) for t in span(0,tau,29)[:-1]]
            for r in span(a,b,3)],mat,'fuselage',key,True)

def entry(j):
    k='entry_'+('L' if j>0 else 'R')
    axis=wall(P0,2.79,j,.044)
    joint(k,axis,ZAX,rad(-j*97),'cabin_doors','fuselage')
    for u,v,mat in [(1.629,2.676,'alloy'),(2.676,3.071,'stripe'),(3.071,3.481,'alloy')]:
        strip('Side door',[[wall(s,z,j,o) for o,zs in ((0,span(u,v,18)),(-.028,span(v,u,18))) for z in zs]
              for s in span(P0+.014,P1-.014,13)],mat,'fuselage',k,True,True)
    port(10.551,2.87,j,k)
    for t in [2.44,3.28]:
        rod('Entry hinge',P(P0,j*1.878,t-.068),P(P0,j*1.878,t+.068),.028,'steel','fuselage',k)
        rod('Link',P(P0,j*1.878,t),wall(P0+.109,t,j),.018,'alloy','fuselage',k)
    for s in (P0,P1):
        strip('Door frame',[[wall(s,z,j,h) for h in (0,-.126)] for z in span(1.616,3.493,25)],'steel','fuselage')
    for z in (1.616,3.493):
        strip('Door sill',[[wall(s,z,j,h) for h in (0,-.146)] for s in (P0,P1)],'steel','fuselage')
    rod('Latch',wall(10.67,2.334,j,.017),wall(10.89,2.334,j,.017),.026,'steel','fuselage',k)

def registration(j):
    # Individual vector strokes keep the period registration on the curved skin.
    shapes={'C':[(.98,.86),(.82,1),(.18,1),(0,.87),(0,.13),(.18,0),(.82,0),(.98,.14)],
            'P':[(0,0),(0,1),(.8,1),(1,.872),(1,.596),(.8,.47),(0,.47)],
            '-':[(.16,.5),(.84,.5)],'1':[(.22,.75),(.58,1),(.58,0)],
            '3':[(0,.88),(.182,1),(.82,1),(1,.87),(1,.61),(.78,.514),(.26,.514),(.78,.514),(1,.4),(1,.12),(.82,0),(.17,0),(0,.12)],
            '6':[(1,.857),(.84,1),(.17,1),(0,.86),(0,.13),(.164,0),(.804,0),(1,.14),(1,.4),(.806,.55),(.22,.55),(0,.4)]}
    for i,glyph in enumerate('CCCP-13361'):
        for (u,v),(x,y) in zip(shapes[glyph],shapes[glyph][1:]):
            ds,dz=j*(x-u)*.26411,(y-v)*.49
            norm=math.hypot(ds,dz)
            def pt(t,w):
                s=20.84+j*(i-5+.77*u)*.343+t*ds-w*dz/norm
                return wall(s,3.752+.49*v+t*dz+w*ds/norm+.043*(s-20.84),j,.014)
            strip('Registration',[[pt(t,w) for w in (-.023,.023)]
                  for t in span(-.012/norm,1+.012/norm,6)],'ink','fuselage')

def cockpit():
    oval('Chin radome',P(2.17,0,1.632),(.986,.666,.473),'steel','cockpit')
    oval('Navigation port',P(.014,0,2.689),(.014,.112,.102),'window','windshield')
    plate('Flight deck',3.81,6.53,-1.032,1.032,2.426,2.499,'dusk','cockpit')
    plate('Navigation desk',1.16,1.54,-.47,.47,2.379,2.464,'dusk','cockpit')
    plate('Fascia',3.775,4.18,-1.08,1.08,3.04,3.458,'graphite','cockpit')
    for j,_ in SIDES:
        rib('Aerial',[(5.56,j*.18,4.679),(5.912,j*.18,5.117)],.022,'steel','cockpit')
        rib('Pitot',[(1.523,j*1.017,2.247),(1.322,j*1.393,2.179),(.917,j*1.39,2.179)],.021,'chrome','cockpit')
        oval('Seat back',P(4.951,j*.57,3.103),(.116,.246,.383),'dusk','cockpit')
        oval('Seat',P(4.742,j*.57,2.827),(.32,.26,.105),'dusk','cockpit')
        rod('Pedestal',P(4.71,j*.57,2.476),P(4.71,j*.57,2.793),.075,'steel','cockpit')
        for i in range(6):
            y=j*(.256+i%3*.223)
            z=3.15+.183*(i//3)
            rod('Instrument',P(4.172,y,z),P(4.193,y,z),.079,'glass','cockpit',n=22)
    for s in (.001,L):
        strip('End cap',[[point(s,t,1),point(s,t,-1)] for t in span(-pi/2,pi/2,31)],
              'alloy','fuselage')

# Production hatch: hinged side leaves, separate overhead central leaf.
# Loading tracks are carried separately and are not part of the moving door.
def cargo():
    # Recess the floor edges under the narrowing frames at the loading sill.
    def cross(s):
        return [wall(s,z,j,-.033) for j,z in ((-1,1.504),(1,1.504),(1,1.61),(-1,1.61))]
    strip('Freight deck',[cross(s) for s in span(7.052,AE-.004,102)],'dusk','fuselage',None,True,True)
    strip('Deck web',[[P(AE,y,h) for h in (bottom(AE,y),1.511)]
          for y in span(-1.061,1.061,38)],'alloy','fuselage')
    for i in range(-5,6):
        y=i*.174
        rod('Sill post',P(AE-.009,y,bottom(AE,y)+.048),P(AE-.009,y,1.536),.019,'steel','fuselage')
    plate('End threshold',AE-.24,AE,-1.072,1.072,1.58,1.628,'steel')
    for y in span(-1.047,1.047,8):
        plate('Deck rail',7.19,AE,y-.025,y+.025,1.608,1.627,'steel')
    for j,tag in SIDES:
        for s in span(7.41,17.257,14):
            if P0-.09<s<P1+.09:continue
            rail('Body frame',[point(s,t,j,-.122) for t in span(-.196 if 11.116<s<18.35 else -.723,1.57,25)],.041,'dusk')
        for s in span(18.85,25.29,8):
            rail('Upper hoop',[point(s,t,j,-.067) for t in span(.123,1.57,22)],.036,'steel')
        a=P(AE,j*1.475,CZ)
        b=P(BE,j*1.475,CZ+(BE-AE)/6)
        k='clamshell_'+tag
        joint(k,a,b-a,rad(77),'cargo_aft','fuselage',probe=P(AE,0,.925),want=(0,j,0),
              motion=[(0,0),(.55,1),(1,1)])
        for s in span(AE+.251,BE-.303,6):
            t=a.lerp(b,(s-AE)/(BE-AE))
            rod('Cargo hinge',t,t+(b-a).normalized()*.188,.043,'steel','fuselage',k)
        # The canted pivot translates the lip aft during opening.
        for s0,s1,last in [(AE+.015,20.341,.005),(20.342,BE-.026,.819)]:
            def leaf(s,u,h):
                l,z,bottom_z,t=dims(s)
                return P(s,j*(1.475-h)*cos(u),z-(z-bottom_z-h)*sin(u))
            u1=math.acos(last/1.475)
            strip('Side leaf',[[leaf(s,u,h) for h,r in [(0,span(.009,u1,30)),(.038,span(u1,.009,30))] for u in r]
                  for s in span(s0,s1,44)],'alloy','fuselage',k,True,True)
            for s in span(s0+.157,s1-.182,4 if last<.1 else 8):
                rail('Leaf rib',[leaf(s,u,.042) for u in span(.078,u1-.041,18)],.018,'dusk','fuselage',k)
        strip('Side stripe',[[P(s,1.483*j*cos(t),dims(s)[1]-(dims(s)[1]-dims(s)[2])*sin(t))
              for t in span(.01,.093*(BE-s)/(BE-AE)+.011,5)] for s in span(AE+.027,BE-.069,36)],
              'stripe','fuselage',k)
    k='upper_hatch'
    joint(k,P(BE-.044,0,3.577),YAX,rad(-24.7),'cargo_aft','fuselage',motion=[(0,0),(.48,0),(1,1)])
    strip('Upper leaf',[[P(s,y,bottom(s,y)+h) for h,r in [(0,span(-.792,.792,20)),(.044,span(.792,-.792,20))]
          for y in r] for s in span(20.355,BE-.079,38)],'alloy','fuselage',k,True,True)
    for y in (-.704,0,.704):
        rail('Channel',[P(s,y,bottom(s,y)+.053) for s in span(20.442,BE-.21,18)],.025,'dusk','fuselage',k)
    rod('Upper pin',P(BE-.064,-.74,3.577),P(BE-.064,.74,3.577),.044,'steel','fuselage',k)

# Gear, ten tyres, three rearward arcs, twin two-axle bogies that stay level.
FOLD=[(0,0),(.167,0),(.825,1),(1,1)]
SHUT=[(0,0),(.15,1),(.84,1),(.944,0),(1,0)]
SKIRT=[(0,1),(.858,1),(1,0)]

def wheels(k,parent,s,y,r,w,off):
    joint(k,P(s,y,r),YAX,2*pi,'wheels','gear',parent)
    for j,_ in SIDES:
        braked_wheel('Inner' if y*j<0 else 'Outer',P(s,y+j*off,r),k,r,w)
    rod('Axle',P(s,y-off-.063,r),P(s,y+off+.063,r),.066,'steel','gear',parent,24)

def leg(k,s,y,z,r):
    a=P(s,y,z)
    joint(k,a,YAX,rad(91),'gear','gear',motion=FOLD)
    rod('Trunnion',P(s,y-.334,z),P(s,y+.334,z),.083,'steel','gear')
    for side in (1,-1):
        plate('Bearing',s-.095,s+.095,y+side*.326,y+side*.391,z-.083,2.454 if k=='gear_N' else 2.306,'steel','gear')
    rod('Upper barrel',a,P(s,y,r+.521),.114,'alloy','gear',k,n=22)
    for v in (r+.521,r+.634,z-.21):
        rod('Oleo collar',P(s,y,v),P(s,y,v+.055),.135,'steel','gear',k,n=24)
    rod('Ram',P(s,y,r+.413),P(s,y,r+.541),.077,'chrome','gear',k,n=20)
    for j,_ in SIDES:
        rod('Yoke',P(s,y+j*.27,z),P(s,y+j*.057,z-.36),.041,'alloy','gear',k)
        rib('Hydraulics',[(s+.094,y+j*.05,r+.563),(s+.158,y+j*.051,r+.671),
                         (s+.148,y+j*.05,z-.168),(s+.093,y+j*.103,z-.085)],.009,'graphite','gear',k)

def nose():
    z=1.875
    for j,tag in SIDES:
        strip('Nose liner',[[P(s,j*NW,h) for h in (bottom(s,NW),2.449)]
              for s in span(N0,N1,31)],'dusk','gear')
        for s in (N0,N1):
            strip('Nose stop',[[P(s,y*j,h) for h in (bottom(s,y),2.449)] for y in span(0,NW,12)],'dusk','gear')
        strip('Door reveal',[[P(s,j*y,bottom(s,y)+.051) for y in span(NW-.096,NW+.015,6)]
              for s in span(N0,N1,49)],'graphite','gear')
        for u,v in ((N0,N0+.061),(N1-.057,N1)):
            strip('Stop',[[P(s,j*y,bottom(s,y)+.044) for y in span(0,NW,12)]
                  for s in (u,v)],'graphite','gear')
        for i,(a,b) in enumerate(((N0,5.478),(5.478,N1)),1):
            start,end=(P(s,j*NW,bottom(s,NW)-.029) for s in (a,b))
            k='nose_door_'+tag+str(i)
            joint(k,start,end-start,rad(93),'gear','gear',probe=P(a,0,bottom(a,0)),want=(0,0,-1),
                  motion=SKIRT if i==1 else SHUT)
            strip('Nose door',[[P(s,y*j,bottom(s,y)+h) for h,r in
                 [(0,span(.003,NW-.029,13)),(.022,span(NW-.029,.003,13))] for y in r]
                 for s in span(a+.012,b-.012,25)],'alloy','gear',k,True,True)
            if i==1:
                strip('Nose seal',[[P(s,y*j,bottom(s,y)-.022) for y in span(.046,.551,14)]
                      for s in (b-.039,b+.038)],'graphite','gear',k)
            if j>0:
                strip('Nose centre lip',[[P(s,y,bottom(s,y)+.032) for y in (-.018,.024)]
                      for s in span(a+.014,b-.014,18)],'graphite','gear',k)
            for s in span(a+.146,b-.146,3):
                rail('Door stiffener',[P(s,j*y,bottom(s,y)+.028) for y in span(.066,NW-.078,14)],
                     .018,'steel','gear',k)
            for u in (.09,.86):
                rod('Door pin',start.lerp(end,u),start.lerp(end,u+.05),.026,'steel','gear',k)
    plate('Nose ceiling',N0,N1,-NW,NW,2.449,2.47,'dusk','gear')
    leg('gear_N',NOSE,0,z,.45)
    k='steer'
    joint(k,P(NOSE,0,.848),ZAX,rad(35),'steer','gear','gear_N')
    rod('Fork',P(NOSE,0,.445),P(NOSE,0,.869),.086,'steel','gear',k,24)
    rib('Scissors',[(NOSE,0,.833),(NOSE+.148,0,.686),(NOSE,0,.482)],.024,'silver','gear',k)
    rod('Taxi lamp',P(NOSE-.072,0,1.148),P(NOSE-.209,0,1.148),.099,'ink','gear','gear_N')
    rod('Lens',P(NOSE-.21,0,1.148),P(NOSE-.219,0,1.148),.088,'lamp','gear','gear_N')
    wheels('wheel_N',k,NOSE,0,.45,.30,.273)

def main(j,tag):
    # Hollow nacelles on the fuselage sides. Keep the load bay intact
    # between the wheel wells and use separate short wheel and long aft doors.
    y=TRACK*j
    z=2.086
    a,b=IN,OUT
    h0=1.044
    def roof(v):
        return curve([(IN,2.318),(2.339,2.318),(2.47,2.294),(OUT,2.21)],v)
    section=span(a,b,36)
    for s in (M0,M1):
        strip('Gear bulkhead',[[P(s,j*v,h) for h in (h0,roof(v))] for v in section],'dusk','gear')
    for v in (a,b):
        strip('Gear liner',[[P(s,j*v,h) for h in (h0,roof(v))] for s in (M0,M1)],'dusk','gear')
    strip('Ceiling',[[P(s,j*v,roof(v)) for v in section] for s in (M0,M1)],'dusk','gear')
    strip('Tunnel return',[[P(s,j*v,h) for v,h in ((a,h0),(a,bottom(s,a)))] for s in span(M0,M1,34)],'alloy','gear')
    for s in span(M0+.144,M1-.144,7):
        rail('Arch',[P(s,j*v,roof(v)-.016) for v in section],.014,'steel','gear')
    def contour(s,t):
        # One smooth spline from the belly into the flat-bottomed fairing.
        y0,jz,amount=c.profile([(11.116,1.47,1.799,.047),(11.225,1.547,1.701,.437),
              (11.71,1.564,1.636,.896),(M0,1.58,1.625,1),(M1,1.58,1.625,1),
              (16.749,1.531,1.624,.946),(17.682,1.398,1.631,.783),
              (18.339,1.171,1.632,.264),(18.35,1.132,1.639,.122)],s)
        yy,h=c.profile([(0,IN,h0),(.24,OUT,h0),(.347,2.674,1.149),
                 (.478,2.751,1.417),(.58,2.764,1.617),(.681,2.713,1.927),
                 (.774,2.604,2.232),(.86,2.438,2.376),(1,1.522,2.44)],t)
        return P(s,j*(y0+amount*(yy-1.58)),jz+amount*(h-1.625))
    for u,v,lo in ((11.116,M0,0),(M0,M1,.24),(M1,18.35,0)):
        strip('Sponson',[[contour(s,t) for t in span(lo,1,49)] for s in span(u,v,42)],'alloy','gear')
    for i,(s0,s1) in enumerate(((M0,14.713),(14.713,M1)),1):
        for sign,edge in ((1,b),(-1,a)):
            far=edge-sign*.6
            k='door_'+tag+str(i)+('outer' if sign>0 else 'inner')
            joint(k,P(s0,j*edge,h0),XAX,rad(89),'gear','gear',probe=P(s0,j*far,h0),
                  want=(0,0,-1),motion=([(0,0),(.027,0),(.154,1),(.835,1),(.909,0),(1,0)] if sign>0 else SHUT) if i!=1 else SKIRT)
            plate('Well door',s0+.002,s1-.002,j*(edge-sign*.011),j*far,h0,h0+.024,'alloy','gear',k)
            if i==1:
                plate('Cross lip',s1-.037,s1+.037,j*(edge-sign*.006),j*(far+sign*.005),
                      h0-.011,h0-.003,'graphite','gear',k)
            if sign==1:
                plate('Main seal',s0+.013,s1-.013,j*(far-.041),j*(far+.036),h0+.061,h0+.066,'graphite','gear',k)
            for s in span(s0+.16,s1-.16,4):
                plate('Bead',s-.019,s+.019,j*(edge-.066*sign),j*(far+sign*.046),h0+.022,h0+.057,'steel','gear',k)
            for s in (s0+.11,s1-.24):
                rod('Door pin',P(s,j*edge,h0+.001),P(s+.128,j*edge,h0+.001),.024,'steel','gear',k)
    k='gear_'+tag
    leg(k,MAIN,y,z,.805)
    rod('Shock piston',P(MAIN,y,.899),P(MAIN,y,1.24),.079,'chrome','gear',k,24)
    rib('Scissors',[(MAIN,y,1.189),(MAIN-.165,y,1.081),(MAIN,y,.951)],.026,'alloy','gear',k)
    joint('bogie_'+tag,P(MAIN,y,.805),YAX,rad(-91),'gear','gear',k,motion=FOLD)
    rod('Beam',P(MAIN-.562,y,.475),P(MAIN+.562,y,.475),.092,'steel','gear','bogie_'+tag,24)
    rod('Bogie horn',P(MAIN,y,.475),P(MAIN,y,.782),.081,'steel','gear','bogie_'+tag)
    rod('Walking pin',P(MAIN,y-.127,.805),P(MAIN,y+.127,.805),.103,'chrome','gear','bogie_'+tag,24)
    for i,ds in enumerate((-.561,.561)):
        wheels('wheel_'+tag+str(i),'bogie_'+tag,MAIN+ds,y,.475,.35,.315)

LABELS={
'gear':('起落架','Landing gear','降着装置'),'wheels':('機輪','Wheels','車輪'),
'steer':('前輪轉向','Nose steering','前輪操向'),
'cabin_doors':('左右登機門','Side doors','左右の搭乗扉'),
'cargo_aft':('後貨艙三片門','Rear cargo doors','後部貨物扉'),
'flaps':('雙縫襟翼','Double-slotted flaps','二重隙間フラップ'),
'ailerons':('分段副翼','Split-span ailerons','分割補助翼'),
'elevators':('升降舵','Elevators','昇降舵'),'rudder':('方向舵','Rudder','方向舵'),
'trim':('俯仰配平','Pitch trim','ピッチトリム'),'yaw_trim':('方向舵配平','Rudder trim','方向舵トリム'),
'engine_access':('引擎整流罩','Engine covers','エンジンカウル'),
'pitch':('槳距至順槳','Pitch to feather','プロペラピッチ・フェザー')}


def power(j,tag):
    # AI-20D with its AV-68D. Both shafts turn the same way.
    y=j*4.666
    s=8.248
    z=3.622
    key='prop_'+tag
    centre=P(s,y,z)
    spin(key,centre,(-1,0,0),225,'engine')
    spinner=[(7.406,.016),(7.502,.146),(7.745,.273),(8.053,.353),
             (8.288,.39),(8.65,.41)]
    for a,b,mat in [(7.406,7.794,'red'),(7.794,8.618,'chrome'),(8.618,8.65,'graphite')]:
        strip('AV spinner',[[P(u,y+r*cos(t),z+r*sin(t)) for t in span(0,tau,42)[:-1]]
               for u in span(a,b,22) for r in [curve(spinner,u)]],mat,'engine',key,True,True)
    for i in range(4):
        v=pi*.361+pi*i/2
        axis=(0,cos(v),sin(v))
        k=key+'_'+str(i)
        joint(k,centre,axis,rad(-54),'pitch','engine',key)
        rod('Prop ferrule',centre+Vector(axis)*.319,centre+Vector(axis)*.531,.098,'steel','engine',k,24)
        def section(r):
            b=rad(curve([(.421,44),(.947,29),(1.56,20),(2.35,13),(2.5,12)],r))
            h=curve([(.411,.082),(.695,.123),(1.339,.177),(1.924,.164),(2.347,.119),(2.467,.074),(2.5,.002)],r)
            pts=[]
            for a in span(0,tau,20)[:-1]:
                p=h*cos(a)
                t=h*.164*sin(a)
                u=p*cos(b)-t*sin(b)
                dx=p*sin(b)+t*cos(b)
                pts.append(P(s+dx,y+r*cos(v)-u*sin(v),z+r*sin(v)+u*cos(v)))
            return pts
        for a,b,mat in ((.424,.567,'graphite'),(.567,2.366,'blade'),(2.366,2.5,'gold')):
            strip('AV blade',[section(r) for r in span(a,b,29 if b-a>1 else 8)],mat,'engine',k,True,True)
    # Upper and lower lips flank the prop reduction gear. Cut a real opening
    # in the forward casing, clear of the fixed wing leading edge.
    stations=[(8.703,.484,3.003,4.247),(8.818,.626,2.898,4.387),(9.148,.706,2.825,4.665),
              (9.564,.732,2.821,4.838),(10.22,.757,2.889,4.942),(11.57,.725,3.187,4.972),
              (12.58,.668,3.754,4.828),(13.421,.501,4.078,4.648),(13.968,.16,4.312,4.465)]
    def cow(x,t,h=0):
        w,lo,hi=c.profile(stations,x)
        return P(x,y+(w+h)*cos(t),(lo+hi)/2+((hi-lo)/2+h)*sin(t))
    u,v=8.93,10.103
    for a,b in ((8.703,u),(v,13.968)):
        strip('Nacelle',[[cow(x,t) for t in span(0,tau,54)[:-1]]
              for x in span(a,b,10 if b==u else 46)],'alloy','engine',None,True,True)
    strip('Lower shell',[[cow(x,t) for t in span(pi-.291,tau+.291,33)] for x in span(u,v,19)],'alloy','engine')
    k='hood_'+tag
    t=.291 if j<0 else pi-.291
    a,b=cow(u,t,.023),cow(v,t,.023)
    joint(k,a,b-a,rad(96),'engine_access','engine',probe=cow(9.513,pi/2),want=ZAX)
    strip('Engine cover',[[cow(x,t,h) for h,ran in [(0,span(.312,pi-.312,27)),(-.019,span(pi-.312,.312,27))] for t in ran]
          for x in span(u+.023,v-.021,16)],'alloy','engine',k,True,True)
    for t in (.13,.81):
        rod('Cowl pin',a.lerp(b,t),a.lerp(b,t+.08),.029,'steel','engine',k)
    rod('Gearbox',P(8.657,y,z),P(9.641,y,z),.349,'steel','engine',n=36)
    for h,rz in ((4.105,.092),(3.121,.161)):
        for r,cx,mat in [(1.11,8.712,'steel'),(.966,8.695,'graphite')]:
            oval('Scoop',P(cx,y,h),(.041,.32*r,rz*r),mat,'engine')
    for a,b,r,mat in ((8.936,9.37,.494,'steel'),(9.37,10.08,.557,'graphite')):
        rod('Compressor',P(a,y,z),P(b,y,z),r,mat,'engine',n=34)
    for s1 in span(9.013,10.106,7):
        rod('Case flange',P(s1,y,z),P(s1+.025,y,z),.579,'chrome','engine',n=32)
    for i in range(6):
        rib('Igniter lead',[(9.061,y-.33+i*.121,4.012),(9.253,y-.339+i*.123,4.253),
               (9.907,y-.362+i*.127,4.276),(10.062,y-.25+i*.103,4.12)],.024,'warm','engine')
    # Aft exhaust, heat shield, side vent and the narrow inlet eyebrow.
    for n in range(6):
        x=10.14+.066*n
        rail('Vent',[cow(x,t,.011) for t in span(-.312,-.097,7)],.017,'dusk','engine')
    strip('Exhaust',[[P(s,y+w*cos(t),h+w*.65*sin(t)) for t in span(0,tau,28)[:-1]]
            for s,w,h in ((11.17,.368,3.373),(11.624,.314,3.297),(12.05,.287,3.25))],
          'steel','engine',None,True,True)
    oval('Exhaust throat',P(12.054,y,3.251),(.02,.25,.16),'dark','engine')
    for i in (-1,1):
        oval('Oil cooler',P(9.223,y+i*.508,3.149),(.325,.133,.113),'steel','engine')


def control(w,k,ch,part,u,v,start,deflection,j,tab=None,tab_angle=18,tab_direction=1):
    a,b=[w.point(y,start) for y in (u,v)]
    joint(k,a,b-a,rad(deflection),ch,part,probe=w.point(u,1),want=(0,0,j))
    strip('Gap seal',[[w.point(y,f) for f in (start-.036,start-.002)]
          for y in span(u,v,18)],'dusk',part)
    if tab:
        l,r,key=tab
        for i,h,f in ((u,l,1),(l,r,.917),(r,v,1)):
            w.solid('Control skin',span(i,h,11),start, f,'control',part,k,nf=17)
        p,q=[w.point(y,.932) for y in (l,r)]
        joint(k+'_tab',p,q-p,rad(tab_angle),key,part,k,probe=w.point(l,1),want=(0,0,tab_direction))
        w.solid('Balance tab',span(l+.027,r-.027,11),.932,1,'steel',part,k+'_tab',nf=9)
    else:w.solid('Control skin',span(u,v,16),start,1,'control',part,k,nf=20)

def wing(j,tag):
    def le(y):return 10.364+max(0,y-4.849)*.183
    def te(y):return 14.665-.009*y
    def height(y):return 4.524-.041*max(0,y-4.849)
    w=d.Surface(le,te,height,lambda y:.177-.0033*y,YAX,ZAX,j)
    for a,b,end in ((.106,1.934,1),(1.934,4.849,.693),(4.849,11.866,.693),(11.866,18.215,.736)):
        w.solid('Main wing box',span(a,b,28),0,end,'alloy','wing',nf=44)
    w.solid('Nacelle fillet',span(3.976,5.347,24),.693,1,'alloy','wing',nf=19)
    for t,(a,b) in enumerate(((1.992,3.939),(5.39,11.819))):
        # The small forward vane and the main flap separate as the carriage
        # rotates. The aft bracket stays with the flap, clear of the guide.
        for name,f,g,r,deg in [('vane',.715,.788,.418,17),('flap',.812,1,.812,38)]:
            k=name+'_'+tag+str(t)
            p,q=(w.point(y,f+.031,0,-r) for y in (a,b))
            joint(k,p,q-p,rad(deg),'flaps','wing',probe=w.point(a,g),want=(0,0,-1))
            w.solid(name.capitalize(),span(a,b,22),f,g,'control','wing',k,nf=19)
            for y in (a+.28,b-.202):
                a0=w.point(y,f+.012,-1,.017)
                end=w.point(y,f+.032,0,-.324 if name=='flap' else -.261)
                rod('Carrier',a0,end,.021,'steel','wing',k)
        for y in (a+.332,b-.272):
            rail('Flap guide',[w.point(y,u,0,h) for u,h in ((.624,-.123),(.734,-.307),(.898,-.418),(.968,-.542))],.023,'steel','wing')
            strip('Track shroud',[[w.point(y+.066*cos(t),f,0,h+.067*r*sin(t))
                   for t in span(0,tau,23)[:-1]] for f,h,r in [(.439,-.165,.09),(.552,-.25,1),(.625,-.294,.971),(.695,-.324,.135)]],
                   'control','wing',None,True,True)
        for f,end,parent in ((.692,.709,None),(.787,.805,'vane_'+tag+str(t))):
            strip('Slot lip',[[w.point(u,x,1,-.005) for x in span(f,end,5)]
                  for u in span(a,b,21)],'steel','wing',parent)
    for i,(a,b) in enumerate(((11.928,14.983),(15.018,18.184))):
        control(w,'aileron_'+tag+str(i),'ailerons','wing',a,b,.758,23,j)
    for u in (5.698,11.87,15.013):
        rail('Wing joint',[w.point(u,f,1,.004) for f in span(.001,.685,21)],.005,'steel','wing')
    strip('Wing cap',[[P(13.616-r*cos(t),j*y,height(y)+h*sin(t)) for t in span(0,tau,44)[:-1]]
           for y,r,h in [(18.196,.881,.106),(18.329,.877,.091),(18.451,.664,.05),(18.5,.312,.009)]],
          'red','wingtip',None,True,True)
    oval('Navigation light',P(12.917,j*18.358,3.972),(.137,.089,.064),'red' if j>0 else 'green','wingtip')
    oval('Landing light',w.point(6.583,.006,-1,.009),(.056,.264,.082),'lamp','wing')

def empennage():
    for j,tag in SIDES:
        w=d.Surface(lambda y:23.045+.252*y,lambda y:26.883-.057*y,
             lambda y:4.475+.023*y,lambda y:.127-.004*y,YAX,ZAX,j)
        w.solid('Tailplane',span(.035,5.836,38),0,.624,'alloy','hstab',nf=32)
        w.solid('Inboard root',span(.051,1.619,12),.624,1,'alloy','hstab',nf=11)
        control(w,'elevator_'+tag,'elevators','hstab',1.71,5.805,.659,24,1,(2.268,4.288,'trim'))
        strip('Red tip',[[P(25.55-r*cos(t),j*y,4.611+h*sin(t)) for t in span(0,tau,32)[:-1]]
              for y,r,h in [(5.834,.977,.098),(5.945,.967,.068),(6.028,.821,.043),(6.081,.416,.008)]],
              'red','hstab',None,True,True)
    def le(z):return curve([(4.695,18.13),(5.172,19.686),(6.177,23.956),(6.629,24.712),
                   (9.828,26.134),(9.969,26.235),(H,26.406)],z)
    def hing(z):return 27.866-.062*(z-5.333)
    def back(z):return 29.312-.238*(z-5.333)
    def radius(z):return .257-.035*(z-4.695)
    def skin(z,t,j,h=0):
        u=.5-.5*cos(t)
        return P(le(z)+(hing(z)-le(z)-.031)*u,j*(h+radius(z)*min(1,t*2.5)*(.42+.58*max(0,sin(t))**.74)),z)
    strip('Fin',[[skin(z,t,j) for j,ts in ((1,span(0,pi,26)),(-1,span(pi,0,26)[:-1])) for t in ts]
          for z in span(4.695,H,104)],'alloy','vstab',None,True,True)
    a,b=(P(hing(z),0,z) for z in (5.33,H-.018))
    joint('rudder',a,b-a,rad(27),'rudder','vstab')
    rod('Tail spar',a,b,.021,'dusk','vstab',n=22)
    def vane(u,v,f,g,k):
        strip('Rudder tab' if k!='rudder' else 'Rudder',[[P(hing(z)+(back(z)-hing(z))*t,
              j*radius(z)*(.449-.384*t),z) for j,ts in ((1,[f,g]),(-1,[g,f])) for t in ts]
              for z in span(u,v,13)],'control','vstab',k,True,True)
    for u,v,g in ((5.338,6.143,1),(6.143,7.225,.715),(7.225,9.98,1)):
        vane(u,v,.038,g,'rudder')
    a,b=[P(hing(z)+.749*(back(z)-hing(z)),0,z) for z in (6.169,7.198)]
    joint('rudder_tab',a,b-a,rad(13),'yaw_trim','vstab','rudder')
    vane(6.169,7.198,.751,1,'rudder_tab')
    # Fixed trailing fillet below the rudder bridges the fin into the tailcone.
    strip('Fin fillet',[[P(hing(z)+t,j*(.132-.061*t),z)
          for j,row in ((1,(0,1.45)),(-1,(1.45,0))) for t in row]
          for z in span(4.51,5.291,12)],'alloy','vstab',None,True,True)
    for j,_ in SIDES:
        strip('Tail flash',[[skin(z,t,j,.009) for t in span(1.704,pi,18)]
              for z in span(7.92,8.754,17)],'red','vstab')
        strip('Moving flash',[[P(hing(z)+(back(z)-hing(z))*f,
              j*(.006+radius(z)*(.449-.384*f)),z) for f in span(.043,.586,8)] for z in span(7.92,8.754,12)],
              'red','vstab','rudder')
        pane('Aft glazing',lambda s,t,h:point(s,t,j,h),
             [(28.364,.12),(29.08,.125),(28.95,.86),(28.414,.898)],'fuselage',off=.011)

def build():
    reset(L,'blue')
    for k,rgb in dict(blade=(.029,.05,.153),steel=(.272,.331,.386),chrome=(.59,.656,.714),alloy=(.622,.669,.723),
              control=(.527,.585,.629),rubber=(.018,.021,.026),dusk=(.132,.157,.187),
              graphite=(.058,.073,.089),stripe=(.041,.117,.383),lens=(.016,.044,.066),
              window=(.029,.072,.101),lamp=(.916,.926,.97),warm=(.41,.313,.16)).items():
        d.M[k]=c.material(k,rgb,.585 if k in ('chrome','alloy','steel') else .19)
    save=d.X
    try:
        d.X=X
        for j,t in SIDES:
            shell(j)
            main(j,t)
            power(j,t)
            wing(j,t)
        empennage()
        cockpit()
        cargo()
        nose()
    finally:d.X=save
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    opts=dict(batch=312,revision=3,wheelRadius=.475*12/L,wheelCycleTurns=6,
              engines=2,propellerBlades=4,takeoffFlaps=.4,viewExtent=round(6.1*B/L,3),
              fixedGear=False,tailwheel=False,concept=False)
    anchors=dict(cockpit=P(4.61,.59,4.658),windshield=P(1.086,.768,3.05),
              fuselage=P(16.858,1.763,2.893),gear=P(MAIN,2.342,.471),engine=P(8.47,4.76,3.534),
              wing=P(12.05,8.611,4.77),wingtip=P(12.986,18.34,4.205),
              vstab=P(26.669,.165,8.529),hstab=P(26.52,4.474,4.788))
    controls=[(k,tr(*v),-1 if k in ('ailerons','elevators','rudder','trim','yaw_trim','steer') else 0)
              for k,v in LABELS.items() if any(r['channel']==k for r in d.RIG.values())]
    d.export_model('an8','an8','SKY ARCHIVE / Antonov An-8 / CCCP-13361',
                   controls,anchors,animate,takeoff=opts)

if __name__=='__main__':build()
