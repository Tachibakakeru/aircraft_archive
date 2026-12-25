"""Antonov's related four-engine transports, 1 Blender metre per metre.
An-10 (early airliner, endplate fins) and An-12 (civil freighter).
Station s is measured aft from nose glazing. See models/blender/README.md.
Blender executes this file afresh per variant via build_airframe_batch.py.
"""
import sys
from functools import lru_cache
from airframe_parts import *
from transport_parts import animate,braked_wheel
from build_an8 import rail,curve,control
from fleet44 import TYPES

ID=sys.argv[sys.argv.index('--')+1]
assert ID in ('an10','an12')
FREIGHT=ID=='an12'
L,B,H=TYPES[ID].size
SIDES=((1,'L'),(-1,'R'))
XAX,YAX,ZAX=(1,0,0),(0,1,0),(0,0,1)
MAIN,NOSE,TRACK=14.56,4.98,2.46
N0,N1,NW=4.563,7.014,.578
M0,M1=MAIN-1.266,MAIN+1.266
AFT,END=19.65,27.968
CZ=3.079
ACCENT='azure' if FREIGHT else 'vermilion'

def X(s):return L/2-s
def P(s,y,h):return Vector((X(s),y,h))
def link(name,key,a,b,r,mat='steel',part='gear',n=16):
    rod(name,P(*a),P(*b),r,mat,part,key,n)
def bar(name,a,b,u,v,z,h,mat='steel',part='gear',key=None):
    mesh(name,[P(s,y,t) for s in (a,b) for y,t in [(u,z),(v,z),(v,h),(u,h)]],
         grid_faces(2,4),mat,part,key,False)

# Nose shape changes from a circular glazed tip to a high brow, then a
# round pressure section. The aft fuselages diverge at station 18.
STATIONS=[
 (0,.028,3.064,3.037,3.094),(.043,.239,3.071,2.886,3.257),
 (.235,.497,3.091,2.594,3.526),(.507,.764,3.115,2.353,3.738),
 (1.115,1.064,3.14,2.019,4.005),(1.606,1.221,3.153,1.817,4.176),
 (2.297,1.414,3.165,1.628,4.332),(2.956,1.561,3.165,1.491,4.443),
 (3.411,1.643,3.146,1.436,4.568),(3.986,1.747,3.126,1.332,4.941),
 (4.358,1.798,3.112,1.288,5.038),(5.714,1.923,3.083,1.145,5.176),
 (7.541,2.015,CZ,1.047,5.24),(9.512,2.05,CZ,1.008,5.25),
 (17.736,2.05,CZ,1.008,5.25)]
if FREIGHT:
    STATIONS+=[
       (18.408,2.021,CZ,1.194,5.25),(AFT,1.957,CZ,1.875,5.25),(21.22,1.822,3.303,2.271,5.25),
       (24.706,1.616,3.999,3.311,5.247),(END,1.261,4.515,4.237,5.292),
       (28.84,1.079,4.693,4.303,5.409),(29.954,.924,4.81,4.36,5.506),
       (30.86,.787,4.94,4.436,5.588),(31.944,.663,5.036,4.567,5.67),
       (32.428,.528,5.104,4.672,5.563),(32.926,.321,5.164,4.939,5.431),
       (L,.08,5.172,5.117,5.226)]
else:
    STATIONS+=[
       (20.86,2.026,CZ,1.036,5.25),(22.93,1.933,3.154,1.196,5.25),
       (24.653,1.803,3.299,1.506,5.238),(26.548,1.561,3.481,1.941,5.211),
       (28.62,1.241,3.762,2.472,5.164),(30.11,.972,4.019,2.932,5.106),
       (31.53,.721,4.192,3.454,5.011),(32.72,.491,4.342,3.895,4.919),
       (33.477,.302,4.457,4.202,4.781),(L,.035,4.52,4.486,4.554)]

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

def line(s):
    if FREIGHT:
        # Side stripe turns sharply towards the tailcone.
        return curve([(1.613,3.287),(5.12,3.459),(15.11,3.459),
                      (19.52,3.462),(19.79,3.531),(27.15,4.863),(28.587,5.04)],s)
    return curve([(1.614,3.209),(5.84,3.448),(24.971,3.448),(26.166,3.501),(31.496,4.482)],s)
def stripe(a,b,j,k=None):
    n=max(5,math.ceil((b-a)/.081))
    def edge(s):
        return curve([(1.612,.002),(4.27,.23),(19.55,.23),(27.08,.095),(28.58,.001)] if FREIGHT
                     else [(1.614,.004),(4.712,.276),(21.58,.276),(27.41,.214),(31.48,.007)],s)
    def row(s,h1,h2,off):
        return [wall(s,line(s)+h*edge(s),j,off) for h in span(h1,h2,6)]
    for u,v,mat,off in ([(-2.43,1.21,'white',.006),(-1,1,ACCENT,.011),(-1.85,-1.52,ACCENT,.011)]
         if FREIGHT else [(-1.25,1.22,'white',.006),(-1,1,ACCENT,.011)]):
        strip('Waist stripe',[row(s,u,v,off) for s in span(a,b,n)],mat,'fuselage',k)

def circle(s,z,j,k=None,r=.192):
    for f,g,mat,h in ((1.102,1,'chrome',.016),(1,.933,'gasket',.024),(.935,.008,'port',.028)):
        strip('Cabin light',[[wall(s+d*r*cos(t),z+d*r*sin(t),j,h) for t in span(0,tau,33)[:-1]]
                 for d in span(f,g,3)],mat,'fuselage',k,True)
    if k:
        strip('Inner rim',[[wall(s+d*r*cos(t),z+d*r*sin(t),j,-.058) for t in span(0,tau,30)[:-1]]
             for d in [1,.003]],'port','fuselage',k,True)

def doors(j):
    # station, width, sill, clear height, name, channel, slide inboard
    if j>0:
        yield (11.471,.8,2.373,1.48,'entry_front','cabin_doors',0)
        if not FREIGHT:yield (21.702,.8,2.373,1.48,'entry_aft','cabin_doors',0)
    elif not FREIGHT:
        yield (10.652,.79,2.492,.98,'baggage','cargo_fwd',.142)
        yield (23.718,1.3,2.373,1.5,'freight','cargo_aft',.519)

def shell(j):
    apertures=list(doors(j))
    cuts={0,.313,1.577,3.21,N0,N1,M0,M1,17.639,L,31.143}
    if FREIGHT:cuts.update([AFT,END,29.353])
    else:cuts.update([25.595,27.772,30.83])
    for a,width,*_ in apertures:cuts.update([a,a+width])
    cuts=sorted(cuts)
    for a,b in zip(cuts,cuts[1:]):
        doorway=next((v for v in apertures if a==v[0]),None)
        def row(s,lo,hi):
            w,z,bh,_=dims(s)
            l=-pi/2
            if a==N0:l=-math.acos(NW/w)
            if a==M0:l=phi(s,2.31)
            if FREIGHT and a==AFT:l=phi(s,2.433+(s-AFT)*.25)
            if not FREIGHT and a==25.595:l=-math.acos(.259/w)
            if lo is not None:l=phi(s,lo)
            h=pi/2 if hi is None else phi(s,hi)
            return [point(s,t,j) for t in span(l,h,62 if not doorway else 32)]
        for lo,hi in ([(None,doorway[2]),(doorway[2]+doorway[3],None)] if doorway else [(None,None)]):
            ss=span(a,b,max(6,math.ceil((b-a)/.088)))
            strip('Pressure shell',[row(s,lo,hi) for s in ss],'white','fuselage')
        if a not in (M0,) and not (FREIGHT and a==AFT):
            # Lower band stops at each actual cut-out.
            def grey(s):
                w,_,_,_=dims(s)
                t=-1.569
                if a==N0:t=-math.acos(NW/w)
                if not FREIGHT and a==25.595:t=-math.acos(.259/w)
                end=phi(s,doorway[2] if doorway else line(s)-(.57 if FREIGHT else .364))
                return [point(s,u,j,.005) for u in span(t,end,32)]
            if a>=1.577 and b<= (END if FREIGHT else 31.143):
                strip('Lower skin',[grey(s) for s in ss],'alloy','fuselage')
    start=1.612
    for a,width,z,h,k,ch,r in apertures:
        stripe(start,a,j)
        hatch(j,a,width,z,h,k,ch,r)
        start=a+width
    stripe(start,28.58 if FREIGHT else 31.48,j)
    if FREIGHT:
        windows=([6.15,7.68,9.159,10.372,15.318,16.489,17.627,18.825]
                 if j>0 else [6.15,7.68,9.159,15.318,16.489,17.627])
    else:
        windows=[5.781,6.935,7.95,8.864,14.015,15.196,16.237,17.374,18.43,19.483,20.429]
        if j<0:windows+=[21.196]
        windows+=([24.227,25.342,26.343] if j>0 else [25.342,26.343])
        windows+=[27.236,28.207]
    for s in windows:circle(s,line(s),j,r=.192 if s<27 else .099)
    if FREIGHT:
        # Service/escape hatch outlines around existing round windows.
        for s in ([7.68,16.489] if j>0 else [7.68]):
            rail('Exit frame',[wall(s+.339*math.copysign(abs(cos(t))**.31,cos(t)),
                line(s)-.024+.433*math.copysign(abs(sin(t))**.31,sin(t)),j,.022)
                for t in span(0,tau,74)],.012,'steel')
            rod('Exit catch',wall(s-.094,line(s)-.349,j,.03),wall(s+.094,line(s)-.349,j,.03),
                .017,'chrome','fuselage')
    for s in (5.375,7.556,10.49,16.958,18.294,21.173,25.204,29.212):
        if N0<=s<=N1 or any(a<=s<=a+w for a,w,*_ in apertures):continue
        left=.04 if FREIGHT and AFT<s<END else -.293 if 11.4<s<18.223 else -1.564
        rail('Station seam',[point(s,t,j,.003) for t in span(left,1.567,59)],.0038,'silver')

def hatch(j,a,width,z,height,k,ch,inset):
    b=a+width
    top=z+height
    p=k+'_shoe'
    # Clear the stop before the hinge turns or the top rollers slide aft.
    slide(p,ch,'fuselage',(0,-j*(inset or .223),0),motion=[(0,0),(.28,1),(1,1)])
    stage=[(0,0),(.28,0),(1,1)]
    if inset:
        slide(k,ch,'fuselage',(-width-.061,0,0),p,stage)
        guide=wall(b,top-.048,j,-inset-.079)
        rod('Slide rail',guide+Vector((width-.135,0,0)),guide-Vector((width+.05,0,0)),
            .022,'steel','fuselage',p)
        for s in (a+.184,b-.184):
            rod('Truck',P(s,guide.y,top-.043),wall(s,top-.043,j,-.044),.034,'steel','fuselage',k)
    else:
        axle=wall(b-.031,z+.7,j,-.21)
        joint(k,axle,ZAX,rad(-j*127),ch,'fuselage',p,motion=stage)
        for h in (z+.33,top-.295):
            rod('Door spindle',P(b-.031,axle.y,h-.095),P(b-.031,axle.y,h+.095),.022,'steel','fuselage',p)
            rod('Door lug',P(b-.031,axle.y,h),wall(b-.118,h,j,-.024),.021,'steel','fuselage',k)
    for s in (a,b):
        strip('Door jamb',[[wall(s,t,j,o) for o in (0,-.076)] for t in span(z,top,26)],'steel','fuselage')
    for t in (z,top):
        strip('Door sill',[[wall(s,t,j,o) for o in (0,-.084)] for s in span(a,b,12)],'steel','fuselage')
    strip('Plug door',[[wall(s,t,j,o) for o,ts in [(0,span(z+.012,top-.012,24)),(-.043,span(top-.012,z+.012,24))]
                 for t in ts] for s in span(a+.014,b-.014,15)],'white','fuselage',k,True,True)
    def base(s):return min(top-.012,line(s)-(.57 if FREIGHT else .364))
    strip('Lower door',[[wall(s,t,j,.007) for t in span(z+.013,base(s),7)]
             for s in span(a+.016,b-.016,12)],'alloy','fuselage',k)
    if k=='baggage':
        strip('Waist stripe',[[wall(s,t,j,.012) for t in span(line(s)-.273,top-.012,4)]
              for s in span(a+.016,b-.016,8)],ACCENT,'fuselage',k)
    else:
        stripe(a+.016,b-.016,j,k)
        middle=(a+b)/2
        circle(middle,line(middle),j,k)
    for h in (.029,-.068):
        rod('Door handle',wall(a+.13,z+.478,j,h),wall(a+.314,z+.478,j,h),.021,'steel','fuselage',k)

def deck(a,b,z,part='fuselage'):
    def row(s):
        return [wall(s,t,j,-.085) for j,t in ((-1,z-.052),(1,z-.052),(1,z),(-1,z))]
    strip('Cabin floor',[row(s) for s in span(a,b,56)],'dusk',part,None,True,True)

def glass(j):
    # Navigator's lower greenhouse, with continuous paired metal dividers.
    for a,b in ((.044,.716),(.771,1.637)):
        for low,high in ((-1.422,-.069),(-.032,.572),(.623,1.528)):
            pane('Nose light',lambda s,t,h:point(s,t,j,h),
                 [(a,low),(b,low),(b,high),(a,high)],'windshield',radius=.083,off=.024)
    for s in (.048,.744,1.644):
        rail('Nose bow',[point(s,t,j,.023) for t in span(-1.439,1.57,42)],.026,'white','windshield')
    for t in (-.047,.598):
        rail('Nose bar',[point(s,t,j,.021) for s in span(.051,1.647,19)],.024,'white','windshield')
    def brow(s):
        base=curve([(1.658,.051 if not FREIGHT else .39),(2.68,.391),(3.24,.578),(4.06,1.497)],s)
        return [point(s,t,j,.009) for t in span(base,1.571,21)]
    strip('Anti glare',[brow(s) for s in span(1.67,4.055,34)],
          'gasket' if FREIGHT else 'slate','cockpit')
    # Front, chamfered corner, triangular quarter window and upper skylight.
    for q in [[(3.288,1.553),(3.373,1.122),(4.016,1.131),(4.032,1.552)],
              [(3.399,1.104),(3.657,.731),(4.203,.916),(4.046,1.104)],
              [(3.683,.705),(4.596,.609),(4.255,.89),(4.218,.896)],
              [(4.105,1.095),(4.314,.917),(4.653,.638),(4.839,1.023)],
              [(4.711,.594),(5.395,.519),(5.361,.967),(4.91,1.008)],
              [(5.449,.51),(6.107,.47),(5.96,.891),(5.417,.964)],
              [(4.152,1.217),(4.416,1.139),(4.641,1.399),(4.237,1.526)]]:
        pane('Pilot pane',lambda s,t,h:point(s,t,j,h),q,'windshield',off=.024,radius=.084)
    for t in (.855,1.212):
        rail('Wiper',[point(3.477+u*.468,t+.073*u,j,.047) for u in span(0,1,7)],.012,'ink','windshield')
    rail('Sensor stalk',[P(3.231,j*1.542,2.681),P(3.084,j*1.818,2.603),
        P(2.651,j*1.818,2.603)],.018,'silver','cockpit')
    seat=P(4.923,.662*j,3.073)
    oval('Seat back',seat,(.154,.271,.41),'slate','cockpit')
    oval('Cushion',P(4.726,.662*j,2.819),(.296,.289,.106),'slate','cockpit')
    for n in range(8):
        y=j*(.209+.209*(n%4))
        h=3.195+(n//4)*.202
        link('Dial',None,(4.25,y,h),(4.282,y,h),.087,'gasket','cockpit')
        link('Gauge',None,(4.282,y,h),(4.287,y,h),.075,'glass','cockpit')
    link('Pitot',None,(4.363,.188*j,4.967),(4.292,.212*j,5.218),.024,'chrome','cockpit')
    if not FREIGHT:
        for n,(a,b,z) in enumerate(((1.769,4.399,3.354),(2.761,5.856,3.575),
                                     (4.329,6.989,3.794),(6.165,7.611,4.031),
                                     (6.24,7.994,4.263),(6.293,8.342,4.48))):
            strip('Flying stripe',[[wall(s,z+(s-a)*.036-.169*(1-f),
                j,.017) for f in span(0,1,5) for s in [a+.039+u*(b-a-.097)+f*.095]]
                for u in span(0,1,32)],ACCENT,'fuselage')

def cockpit():
    for j,t in SIDES:glass(j)
    oval('Nose disc',P(.041,0,3.066),(.04,.191,.191),'chrome','windshield')
    oval('Navigation light port',P(.025,0,3.066),(.024,.148,.148),'glass','windshield')
    oval('Chin fairing',P(2.248,0,1.844),(1.066,.773,.579),'steel','cockpit')
    bar('Navigator desk',1.18,2.041,-.493,.493,2.633,2.695,'dusk','cockpit')
    bar('Dash',3.923,4.253,-1.131,1.131,3.027,3.583,'dusk','cockpit')
    deck(3.892,7.417,2.496,'cockpit')
    for s in (6.161,7.912,19.113):
        rail('Whip',[P(s,0,dims(s)[3]-.05),P(s+.168,0,dims(s)[3]+.327)],.024,'steel')
    for s in (0,L):
        strip('End closure',[[point(s,t,1),point(s,t,-1)] for t in span(-pi/2,pi/2,29)],'alloy','fuselage')

# The four-engined pair uses the same undercarriage. Both struts swing
# INBOARD about longitudinal pivots. The nose swings aft, unlike the mains.
FOLD=[(0,0),(.18,0),(.82,1),(1,1)]
SHUT=[(0,0),(.161,1),(.846,1),(.978,0),(1,0)]
SKIRT=[(0,1),(.858,1),(1,0)]

def wheels(k,parent,s,y,r,w,off):
    joint(k,P(s,y,r),YAX,tau,'wheels','gear',parent)
    for j,t in SIDES:
        braked_wheel(t,P(s,y+j*off,r),k,r,w)
    link('Axle',parent,(s,y-off-.059,r),(s,y+off+.059,r),.071)

def nose():
    a=5.452
    for j,t in SIDES:
        strip('Nose liner',[[P(s,j*NW,h) for h in (bottom(s,NW),2.449)]
              for s in span(N0,N1,31)],'dusk','gear')
        for s in (N0,N1):
            strip('Nose stop',[[P(s,y*j,h) for h in (bottom(s,y),2.449)] for y in span(0,NW,12)],'dusk','gear')
        strip('Door reveal',[[P(s,j*y,bottom(s,y)+.056) for y in span(NW-.113,NW+.015,6)]
              for s in span(N0,N1,49)],'graphite','gear')
        for u,v in ((N0,N0+.065),(N1-.069,N1)):
            strip('Stop',[[P(s,j*y,bottom(s,y)+.048) for y in span(0,NW,12)]
                  for s in (u,v)],'graphite','gear')
        for i,(sa,sb) in enumerate(((N0,a),(a,N1))):
            key='nose_door_'+t+str(i)
            p,q=(P(s,j*NW,bottom(s,NW)-.026) for s in (sa,sb))
            joint(key,p,q-p,rad(91),'gear','gear',probe=P(sa,0,bottom(sa,0)),
                  want=(0,0,-1),motion=SKIRT if not i else SHUT)
            strip('Nose cover',[[P(s,y*j,bottom(s,y)+h) for h,ys in
                 [(0,span(.003,NW-.024,15)),(.021,span(NW-.024,.003,15))] for y in ys]
                 for s in span(sa+.011,sb-.011,24)],'alloy','gear',key,True,True)
            if not i:
                strip('Overlap strip',[[P(s,y*j,bottom(s,y)-.019) for y in span(.021,.546,18)]
                      for s in (sb-.04,sb+.041)],'steel','gear',key)
            if j>0:
                strip('Centre lip',[[P(s,y,bottom(s,y)+.032) for y in (-.028,.03)]
                      for s in span(sa+.014,sb-.014,22)],'graphite','gear',key)
            for s in span(sa+.096,sb-.096,4):
                rail('Lightener',[P(s,j*y,bottom(s,y)+.027) for y in span(.055,NW-.136,14)],
                     .014,'steel','gear',key)
            for n in (.1,.82):
                rod('Door pin',p.lerp(q,n),p.lerp(q,n+.074),.027,'steel','gear',key)
    bar('Nose roof',N0,N1,-NW,NW,2.449,2.456,'dusk')
    k='gear_N'
    s=NOSE
    h=1.853
    joint(k,P(s,0,h),YAX,rad(91),'gear','gear',motion=FOLD)
    link('Trunnion',None,(s,-.384,h),(s,.384,h),.087)
    for j,_ in SIDES:
        bar('Mount',s-.091,s+.091,j*.361,j*.413,1.765,2.45)
        link('Yoke',k,(s,j*.3,h),(s,j*.074,1.445),.048,'alloy')
        link('Brace',k,(s+.203,j*.23,h-.068),(s+.059,j*.053,1.236),.023)
        link('Stay',k,(s+.15,j*.193,1.649),(s,j*.241,h),.028)
        link('Taxi lamp',k,(s-.054,j*.119,1.153),(s-.178,j*.119,1.153),.079,'ink')
        link('Lens',k,(s-.18,j*.119,1.153),(s-.192,j*.119,1.153),.068,'lamp')
    link('Barrel',k,(s,0,h),(s,0,1.032),.11,'alloy',n=22)
    for z in (1.032,1.22,1.589):link('Collar',k,(s,0,z),(s,0,z+.046),.132)
    link('Ram',k,(s,0,1.049),(s,0,.817),.073,'chrome',n=24)
    joint('steer',P(s,0,.827),ZAX,rad(35),'steer','gear',k)
    link('Fork','steer',(s,0,.834),(s,0,.386),.078,'steel',n=24)
    rail('Scissors',[P(s,0,.766),P(s+.179,0,.64),P(s+.028,0,.482)],.026,'silver','gear','steer')
    wheels('wheel_N','steer',s,0,.45,.30,.273)

# Wheel well stations. Keep the thin lower doors clear of the tyre sweep
# with a folded inboard pair and a separate curved side panel.
IN,ELBOW,OUT=.156,1.007,1.954
PIVOT=2.395
ROOF=2.306
def base(y):
    return curve([(IN,1.014),(ELBOW,1.083),(OUT,1.306),(2.68,1.389),(3.035,1.594)],y)

def pod(j,tag):
    # Rounded sponsons run into the fuselage both fore and aft. End rings
    # are nested inside the pressure shell, clear of the entry and cargo deck.
    def section(s):
        center,amount=c.profile([(11.586,1.394,.041),(11.712,1.709,.242),(11.915,1.891,.531),
           (12.344,2.112,.848),(M0,2.217,1),(M1,2.217,1),(16.757,2.118,.872),
           (17.91,1.857,.495),(18.589,1.684,.243),(18.964,1.531,.018)],s)
        def p(y,h):return P(s,j*(center+amount*(y-2.217)),1.875+amount*(h-1.875))
        def edge(t):
            y,h=c.profile([(0,3.058,1.916),(.124,3.002,2.12),(.313,2.789,2.308),
                           (.55,2.426,2.385),(.811,2.038,2.388),(1,1.79,2.362)],t)
            return p(y,h)
        upper=[edge(t) for t in span(0,1,27)]
        return upper
    for a,b in ((11.586,M0),(M0,M1),(M1,18.964)):
        strip('Pod crown',[section(s) for s in span(a,b,38)],'alloy','gear')
        if a==M0:continue
        rows=[]
        for s in span(a,b,38):
            p=section(s)[0]
            r=(p.z-1.875)/.041
            rows.append([p+Vector((0,j*r*(y-3.058),r*(h-1.916))) for y,h in
                        [skirt_profile(t) for t in span(0,1,29)]+[(1.62,1.274),(1.279,1.725)]])
        strip('Pod belly',rows,'alloy','gear')
    for s in (M0,M1):
        edge=[(v,base(v)) for v in span(IN,OUT,24)]+[skirt_profile(t) for t in span(.999,.047,22)]+[(2.96,2.057)]
        strip('Well wall',[[P(s,j*y,h),P(s,j*min(2.734,y),ROOF)] for y,h in edge],'dusk','gear')
    strip('Liner',[[P(s,IN*j,h) for h in (base(IN),ROOF)] for s in (M0,M1)],'dusk','gear')
    strip('Well roof',[[P(s,y*j,ROOF) for y in span(IN,2.745,20)] for s in (M0,M1)],'dusk','gear')
    strip('Crown liner',[[P(s,j*v,h) for v,h in ((2.745,ROOF),(2.948,2.087),(3.01,1.882),(2.934,1.819))]
               for s in (M0,M1)],'steel','gear')
    strip('Centre keel',[[P(s,j*y,base(IN)) for y in (0,IN)] for s in (M0,M1)],'alloy','gear')
    for s in span(M0+.151,M1-.151,6):
        link('Cross frame',None,(s,j*.239,2.287),(s,j*2.718,2.287),.022)
    # The port pod carries a round intake.
    if j>0:
        for a,b,r,mat in ((11.887,12.077,.149,'silver'),(11.879,11.893,.116,'ink')):
            link('Intake',None,(a,2.181,1.906),(b,2.181,1.906),r,mat,n=30)
    for s in (12.631,16.194,16.334,16.461):
        rail('Pod band',section(s),.005,'steel','gear')
    # Inner leaves close with gear extended. In transit, the secondary
    # hinge folds back on the first. Outer fairing follows only at uplock.
    for i,(a,b) in enumerate(((IN,ELBOW),(ELBOW,OUT))):
        k='well_door_'+tag+str(i)
        joint(k,P(MAIN,j*a,base(a)+(.069 if i else -.029)),XAX,
              rad(j*(157 if i else -88)),'gear','gear','well_door_'+tag+'0' if i else None,motion=SHUT)
        strip('Lower door',[[P(s,j*v,base(v)+h) for h,vs in
               ((0,span(a+.016,b-.014,21)),(.022,span(b-.014,a+.016,21))) for v in vs]
               for s in (M0+.009,M1-.009)],'alloy','gear',k,True,True)
        for s in span(M0+.149,M1-.149,6):
            rail('Door rib',[P(s,j*v,base(v)+.026) for v in span(a+.102,b-.105,15)],.015,'steel','gear',k)
        for s in (M0+.125,M1-.392):
            h=base(a)+(.069 if i else -.029)
            link('Door pin',k,(s,j*a,h),(s+.247,j*a,h),.024)
    k='fair_door_'+tag
    joint(k,P(MAIN,j*3.076,1.925),XAX,rad(115*j),'gear','gear',motion=SKIRT)
    def lower(s,t,h):
        v,z=skirt_profile(t)
        return P(s,j*(v-h*cos(t*pi/2)),z+h*sin(t*pi/2))
    # A narrow trapezoidal strut cover between two radiused cheeks.
    def border(t):return .414+.321*(1-t)**2
    for e in (-1,1):
        # Short cross-sections keep the cap triangles on the curved edge.
        strip('Fixed cheek',[[lower(MAIN+e*s,t,h) for s,h in
              ((border(t),0),(1.269,0),(1.269,.025),(border(t),.025))]
              for t in span(0,1,38)],'alloy','gear',None,True,True)
        strip('Cheek seam',[[lower(MAIN+e*(border(t)+f),t,.054)
              for f in (-.092,.051)] for t in span(.079,1,46)],'graphite','gear')
        strip('Cheek ledge',[[P(MAIN+e*s,j*v,base(v)+.076)
              for v in span(OUT-.116,OUT+.159,19)] for s in (.298,1.255)],'graphite','gear')
        strip('Seal return',[[P(MAIN+e*s,j*v,z) for v,z in
              ((1.983,base(1.983)+.071),(2.023,1.323),(2.034,1.313))]
              for s in (.397,.477)],'graphite','gear')
    strip('Pod shield',[[lower(MAIN+e*(border(t)-.023-.6*h),t,h)
           for e,h in ((-1,0),(1,0),(1,.03),(-1,.03))]
           for t in span(.027,.99,38)],'alloy','gear',k,True,True)
    for s in span(MAIN-.262,MAIN+.262,2):
        rail('Hood rib',[lower(s,t,.035) for t in span(.123,.87,17)],.022,'steel','gear',k)
    for s in (MAIN-.485,MAIN+.229):
        link('Door pin',k,(s,j*3.076,1.925),(s+.256,j*3.076,1.925),.033)
    for a,h in ((IN,.049),(ELBOW,-.014),(OUT,.043)):
        strip('Door seat',[[P(s,y*j,base(y)+h) for y in span(max(0,a-.052),a+.052,10)]
               for s in ((MAIN-.373,MAIN+.373) if a==OUT else (M0+.003,M1-.003))],'graphite','gear',None if a==IN else 'well_door_'+tag+str(int(a==OUT)))
    for s in (M0,M1):
        strip('Door stop',[[P(u,j*v,base(v)+.071) for v in span(IN,OUT,19)]
            for u in (s-.049,s+.049)],'graphite','gear')

def skirt_profile(t):
    return c.profile([(0,3.058,1.916),(.171,3.034,1.613),(.32,2.911,1.468),
                      (.561,2.685,1.389),(.826,2.274,1.34),(1,OUT,base(OUT))],t)

def main(j,tag):
    pod(j,tag)
    k='gear_'+tag
    s=MAIN
    y=TRACK*j
    h=1.817
    p=P(s,PIVOT*j,h)
    joint(k,p,XAX,rad(-90*j),'gear','gear',motion=FOLD)
    link('Main trunnion',None,(s-.466,p.y,h),(s+.466,p.y,h),.083,n=28)
    for e in (1,-1):
        u=s+.433*e
        bar('Bearing',u-.055,u+.055,p.y-.098,p.y+.098,h-.071,ROOF)
        link('Main fork',k,(s+e*.307,p.y,h),(s+e*.026,y,1.319),.054,'alloy')
        link('Stay',k,(s+e*.345,p.y,h-.018),(s+e*.091,y,h-.164),.024,'chrome')
    link('Barrel',k,(s,y,1.016),(s,p.y,h),.123,'alloy',n=24)
    for a in (1.028,1.139,1.484):
        yc=y-(a-1.016)/.801*.065*j
        link('Collar',k,(s,yc,a),(s,yc,a+.056),.148,n=22)
    link('Ram',k,(s,y,.525),(s,y,1.068),.085,'chrome',n=22)
    link('Bogie pin',k,(s,y-.087,.628),(s,y+.087,.628),.101,n=28)
    link('Beam',k,(s-.59,y,.525),(s+.59,y,.525),.063,'steel',n=20)
    for i,e in enumerate((-1,1)):
        link('Drag truss',k,(s,y,.862),(s+e*.492,y,.519),.041,'alloy')
        wheels('wheel_'+tag+str(i),k,s+e*.594,y,.525,.30,.254)
    rail('Pressure hose',[P(s-.09,y,.762),P(s-.199,y,1.003),P(s-.182,y,1.477),
         P(s-.248,p.y,1.697)],.017,'graphite','gear',k)

# AI-20 nacelles, AV-68I type propellers. The outboard nacelles are staggered
# aft of the inner pair. Keep the 4.50 m diameter through the full pitch sweep.
def power(j,tag,i):
    y=j*(4.857 if i==0 else 9.666)
    s=9.745+i*.789
    z=4.496-i*.159
    label=tag+str(i)
    key='prop_'+label
    pivot=P(s,y,z)
    spin(key,pivot,(-1,0,0),230,'engine')
    spinner=[(-.782,.006),(-.717,.128),(-.537,.254),(-.291,.343),
             (-.053,.383),(.225,.406),(.351,.404)]
    for a,b,mat in [(-.782,-.579,'azure' if FREIGHT else 'silver'),
                    (-.579,.273,'chrome'),(.276,.351,'gasket')]:
        strip('AV hub',[[P(s+u,y+r*cos(t),z+r*sin(t)) for t in span(0,tau,35)[:-1]]
               for u in span(a,b,14) for r in [curve(spinner,u)]],mat,'engine',key,True,True)
    for blade in range(4):
        ang=rad(32+90*blade+i*33+j*13)
        axis=Vector((0,cos(ang),sin(ang)))
        k=key+'_'+str(blade)
        joint(k,pivot,axis,rad(-56),'pitch','engine',key)
        rod('Blade cuff',pivot+axis*.353,pivot+axis*.55,.097,'steel','engine',k,n=19)
        def row(r):
            beta=rad(curve([(.416,44),(.931,30),(1.564,20),(2.25,12)],r))
            chord=curve([(.412,.082),(.619,.134),(1.169,.162),(1.744,.155),
                         (2.095,.097),(2.216,.052),(2.25,.001)],r)
            def p(t):
                a=chord*cos(t)
                b=chord*.139*sin(t)
                u=a*cos(beta)-b*sin(beta)
                return P(s+a*sin(beta)+b*cos(beta),y+r*axis.y-u*axis.z,z+r*axis.z+u*axis.y)
            return [p(t) for t in span(0,tau,17)[:-1]]
        for a,b,mat,n in ((.435,.559,'steel',6),(.559,2.107,'blade',26),(2.107,2.25,'gold',10)):
            strip('AV blade',[row(t) for t in span(a,b,n)],mat,'engine',k,True,True)
    # Oval front, lower oil cooler scoop, smooth transition into the wing
    # above the exhaust. The removable upper fairing has no underlying skin.
    stations=[(.388,.471,-.546,.488),(.47,.594,-.779,.611),
         (.605,.727,-.904,.681),(1.068,.768,-.952,.729),
         (1.591,.781,-.927,.798),(2.614,.757,-.791,.889),
         (3.378,.678,-.601,.764),(3.987,.482,-.346,.615),(4.321,.164,.028,.492)]
    def cow(u,t,off=0):
        w,b,h=c.profile(stations,u)
        return P(s+u,y+(w+off)*cos(t),z+(b+h)*.5+((h-b)*.5+off)*sin(t))
    a,b=.718,1.483
    for u,v in ((.388,a),(b,4.321)):
        strip('Engine nacelle',[[cow(x,t) for t in span(0,tau,47)[:-1]]
              for x in span(u,v,14 if u==.388 else 35)],'alloy','engine',None,True,True)
    strip('Lower case',[[cow(x,t) for t in span(pi-.214,tau+.214,32)]
          for x in span(a,b,12)],'alloy','engine')
    k='hood_'+label
    t=.214 if j<0 else pi-.214
    p,q=(cow(u,t,.022) for u in (a,b))
    joint(k,p,q-p,rad(105),'engine_access','engine',probe=cow(1.11,pi/2),want=ZAX)
    strip('Access panel',[[cow(u,t,h) for h,ts in [(0,span(.236,pi-.236,34)),(-.024,span(pi-.236,.236,34))]
          for t in ts] for u in span(a+.016,b-.015,12)],'alloy','engine',k,True,True)
    for u in (.073,.74):
        rod('Cowl pin',p.lerp(q,u),p.lerp(q,u+.137),.032,'steel','engine',k)
    for u,v in ((.612,.639),(.667,.696)):
        strip('Ring trim',[[cow(x,t,.01) for t in span(0,tau,47)[:-1]]
               for x in (u,v)],ACCENT,'engine',None,True)
    for u,v,key0 in ((a+.018,b-.018,k),(b+.004,2.536,None)):
        for t in (.342,.419) if j>0 else (pi-.419,pi-.342):
            strip('Nacelle trim',[[cow(x,angle,.009) for angle in (t,t+.044)]
                 for x in span(u,v,10)],ACCENT,'engine',key0)
    for lo,hi,r,mat in ((.388,.989,.354,'steel'),(.737,1.216,.518,'chrome'),(1.216,1.546,.566,'graphite')):
        link('Reducer',None,(s+lo,y,z),(s+hi,y,z),r,mat,'engine',32)
    for u in span(.785,1.456,6):
        link('Flange',None,(s+u,y,z),(s+u+.025,y,z),.567,'steel','engine',30)
    for yy in (-.32,-.17,-.01,.195,.304):
        rail('Oil line',[P(s+.777,y+yy,z+.427),P(s+.872,y+yy,z+.554),
             P(s+1.315,y+yy-.042,z+.594),P(s+1.413,y+yy-.033,z+.49)],.018,'warm','engine')
    for r,mat,off in ((1.105,'steel',.384),(.927,'ink',.378),(.766,'dark',.366)):
        oval('Intake',P(s+off,y,z-.565),(.049,r*.352,r*.136),mat,'engine')
    for u in (1.698,2.687,3.483):
        rail('Cowl seam',[cow(u,t,.006) for t in span(0,tau,51)],.006,'steel','engine')
    for u in span(1.711,1.972,6):
        rail('Cooler vent',[cow(u,t+(0 if j>0 else pi+.42),.011) for t in span(-.289,-.084,8)],
             .016,'dusk','engine')
    strip('Jet pipe',[[P(s+x,y+r*cos(t),z+h+.665*r*sin(t)) for t in span(0,tau,28)[:-1]]
          for x,h,r in [(2.453,-.654,.328),(2.984,-.782,.367),(3.404,-.835,.316),
                        (3.515,-.849,.298),(3.515,-.849,.266),(3.074,-.758,.307)]],'steel','engine',None,True)
    oval('Exhaust throat',P(s+3.173,y,z-.811),(.028,.307,.199),'dark','engine')

def wing(j,tag):
    half=B/2
    def le(y):return 11.338+max(0,y-4.85)*.188
    def te(y):return 15.582+.031*y
    def height(y):return 5.005-max(0,y-9.692)*.0524
    w=d.Surface(le,te,height,lambda y:.182-.00365*y,YAX,ZAX,j)
    for u,v,end in ((.01,2.156,1),(2.156,4.85,.68),(4.85,9.69,.68),
                    (9.69,11.901,.68),(11.901,half-.227,.726)):
        # Physical slot for the thin pop-up roll-control blade. It translates
        # with the upward aileron on this wing only.
        if u!=4.85:w.solid('Main wing box',span(u,v,18),0,end,'white','wing',nf=37)
        else:
            # Retain the round leading edge across the recessed bay.
            ys=sorted(span(u,v,24)+[6.15,6.162,8.696,8.708])
            fs=[.3045*(1-cos(t)) for t in span(0,pi,29)]+[.615,.628,.642,.647,end]
            strip('Main wing box',[[w.point(y,f,side,-w.well_depth(y,f)
                  if side==1 and 6.162<=y<=8.696 and .60901<f<.647 else 0)
                  for side,fr in ((1,fs),(-1,reversed(fs))) for f in fr]
                  for y in ys],'white','wing',None,True,True)
    k='interceptor_'+tag
    slide(k,'ailerons','wing',(0,0,.124),motion=[(-1,max(0,-j)),(0,0),(1,max(0,j))])
    strip('Spoiler blade',[[w.point(y,f,1,h) for f,h in ((.625,-.151),(.63,-.151),(.63,-.003),(.625,-.003))]
          for y in span(6.217,8.644,20)],'steel','wing',k,True,True)
    for y in (6.291,8.552):
        link('Slide block',None,(le(y)+(te(y)-le(y))*.616,j*y,height(y)+.071),
              (le(y)+(te(y)-le(y))*.616,j*y,height(y)+.154),.01,'steel','wing')
    a,b=2.21,11.849
    guides=[2.552,4.251,6.373,8.844,11.431]
    for name,f,g,r,deg in [('vane',.716,.786,.466,15.5),('flap',.814,1,.885,35)]:
        k=name+'_'+tag
        p,q=(w.point(y,f+.024,0,-r) for y in (a,b))
        joint(k,p,q-p,rad(deg),'flaps','wing',probe=w.point(a,g),want=(0,0,-1))
        w.solid(name.capitalize(),sorted(span(a,b,33)+[4.85,9.692]),f,g,'control','wing',k,nf=20)
        for y in guides:
            rod('Flap carrier',w.point(y-.072,f+.012,-1,.017),
                w.point(y-.072,f+.033,0,-.351 if name=='flap' else -.3),.021,'steel','wing',k)
    for y in guides:
        rail('Flap rail',[w.point(y,f,0,h) for f,h in ((.616,-.15),(.745,-.318),(.909,-.429),(.98,-.568))],
              .022,'steel','wing')
        strip('Flap fairing',[[w.point(y+.059*cos(t),f,0,h+.074*r*sin(t)) for t in span(0,tau,21)[:-1]]
              for f,h,r in [(.442,-.159,.11),(.558,-.242,1),(.64,-.292,.877),(.698,-.316,.15)]],
              'alloy','wing',None,True,True)
    for u,v,key in ((.679,.712,None),(.785,.805,'vane_'+tag)):
        strip('Slot lip',[[w.point(y,f,1,-.006) for f in span(u,v,7)]
              for y in span(a,b,34)],'steel','wing',key)
    for i,(u,v) in enumerate(((11.958,15.253),(15.301,half-.254))):
        tab=None if i else (12.495,14.731,'roll_trim')
        control(w,'aileron_'+tag+str(i),'ailerons','wing',u,v,.751,22,j,tab,6,j)
    for y in (4.85,9.691,11.888,15.277):
        rail('Wing seam',[w.point(y,t,1,.005) for t in span(.018,.674,21)],.006,'silver','wing')
    strip('Wing end',[[P(14.973-r*cos(t),j*(half-y),height(half)+h*sin(t))
          for t in span(0,tau,43)[:-1]] for y,r,h in [(.241,1.086,.123),(.116,1.072,.101),(.037,.896,.059),(0,.563,.011)]],
          'alloy','wingtip',None,True,True)
    oval('Position light',P(14.128,j*(half-.131),height(half)),(.154,.095,.06),'red' if j>0 else 'green','wingtip')
    oval('Landing light',w.point(7.646,.009,-1,.011),(.053,.254,.093),'lamp','wing')

def cushion(name,p,r,mat,part):
    # Small cabin objects use fewer sections than full-size fairings.
    x,y,z=p
    strip(name,[[Vector((x+r[0]*sin(t),y+r[1]*cos(t)*cos(a),z+r[2]*cos(t)*sin(a)))
                 for a in span(0,tau,14)[:-1]] for t in span(-1.53,1.53,9)],mat,part,None,True,True)

def interior():
    deck(7.419,AFT if FREIGHT else 25.485,2.363)
    for j,t in SIDES:
        for s in span(7.588,19.329 if FREIGHT else 25.146,20 if FREIGHT else 30):
            if 10.552<s<13.458 or s>21.542:continue
            rail('Body rib',[point(s,u,j,-.105) for u in span(phi(s,2.361),1.562,34)],
                 .024,'silver')
        link('Ceiling light',None,(7.624,.566*j,4.473),(19.335 if FREIGHT else 24.991,.566*j,4.473),
             .043,'lamp','fuselage')
        if FREIGHT:
            for y in (.626,1.263):
                bar('Freight rail',7.455,AFT,j*y-.041,j*y+.041,2.362,2.377,'steel','fuselage')
                for s in span(7.511,AFT-.141,17):
                    link('Tie down',None,(s,y*j,2.372),(s,y*j,2.384),.051,'graphite','fuselage')
            for y in (.28,.959):
                bar('Load stripe',7.454,AFT,j*y-.017,j*y+.017,2.361,2.367,'gold','fuselage')
        else:
            # Display seat sections on both sides of the two clear vestibules.
            for s in [8.111,9.062,10.013,14.015,15.196,16.237,17.374,18.43,19.483,20.429]:
                bar('Seat mount',s-.104,s+.217,j*.362,j*1.664,2.366,2.659,'steel','fuselage')
                for y in (.54,1.011,1.49):
                    cushion('Upholstery',P(s,y*j,2.734),(.314,.228,.117),'slate','fuselage')
                    cushion('Seat',P(s+.231,y*j,3.046),(.108,.227,.427),'slate','fuselage')
                    cushion('Headrest',P(s+.215,y*j,3.391),(.111,.196,.111),'alloy','fuselage')
            for a,b in ((7.649,10.406),(13.666,21.278)):
                bar('Overhead rack',a,b,.875*j,1.55*j,4.007,4.124,'alloy','fuselage')
                link('Rack trim',None,(a,j*.879,4.136),(b,j*.879,4.136),.024,'warm','fuselage')
        bar('Aisle edge',7.46,19.611 if FREIGHT else 24.987,.219*j,.252*j,2.363,2.368,'silver','fuselage')
    if FREIGHT:cargo()
    else:skid()

def skid():
    a,b=25.595,27.772
    pivot=P(a+.071,0,bottom(a,0)+.084)
    angle=rad(32)
    inv=Matrix.Rotation(-angle,3,'Y')
    def foot(s,y,h):return pivot+inv@(P(s,y,bottom(s,y)+h)-pivot)
    k='skid'
    joint(k,pivot,YAX,angle,'gear','gear',motion=FOLD)
    strip('Tail skid cover',[[foot(s,y,h) for h,ys in
          [(0,span(-.241,.241,13)),(.032,span(.241,-.241,13))] for y in ys]
          for s in span(a+.038,b-.032,22)],'alloy','gear',k,True,True)
    for j,_ in SIDES:
        strip('Skid pocket',[[P(s,j*.259,z) for z in (bottom(s,.259)+.013,2.963)]
              for s in span(a+.009,b-.009,27)],'graphite','gear')
        rod('Skid tube',pivot+Vector((0,.142*j,0)),foot(b-.231,.12*j,.091),.038,'steel','gear',k)
        rod('Shoe',foot(b-.883,.132*j,-.016),foot(b-.161,.132*j,-.034),.048,'graphite','gear',k)
    bar('Skid roof',a,b,-.26,.26,2.963,2.985,'graphite')
    u=foot(a+.51,0,.341)
    v=foot(b-.263,0,.051)
    rod('Skid damper',u,u.lerp(v,.574),.089,'steel','gear',k)
    rod('Shock rod',u.lerp(v,.571),v,.047,'chrome','gear',k)
    rod('Arm',pivot,u,.058,'graphite','gear',k)

def cargo():
    # Forward portion split along the keel. The narrow aft section lifts
    # first so the two inboard-folding leaves can lie beside the opening.
    split=24.58
    W=1.314
    def level(s):return 2.433+(s-AFT)*.25
    def width(s):return W-max(0,s-split)*.093
    def rim(s,j):return P(s,width(s)*j,level(s)-.078)
    def lip(s,y,h):return P(s,y,level(s)-.078+h-.038*(1-(y/width(s))**2))
    for j,t in SIDES:
        def fillet(s):
            edge=wall(s,level(s),j)
            p=rim(s,j)
            return [edge.lerp(p,f)-Vector((0,0,.028*sin(pi*f))) for f in span(0,1,8)]
        strip('Cargo chine',[fillet(s) for s in span(AFT,END,91)],'alloy','fuselage')
        for s in (AFT,END):
            def post(y):
                f=max(0,(y-width(s))/(abs(fillet(s)[0].y)-width(s)))
                low=bottom(s,y)
                hi=lip(s,min(y,width(s)),0).z+.078*f
                return [P(s,y*j,low),P(s,y*j,max(low+.002,hi))]
            strip('End web',[post(y) for y in span(0,abs(fillet(s)[0].y),29)],'steel','fuselage')
        rail('Opening seal',[rim(s,j) for s in span(AFT,END,53)],.013,'ink')
        k='clam_'+t
        p,q=[rim(s,j) for s in (AFT,split)]
        joint(k,p,q-p,rad(68),'cargo_aft','fuselage',probe=lip(AFT,0,0),want=ZAX,
              motion=[(0,0),(.378,0),(1,1)])
        strip('Inner leaf',[[lip(s,j*y,h) for h,ys in ((0,span(.009,W-.028,15)),
             (.039,span(W-.028,.009,15))) for y in ys]
             for s in span(AFT+.041,split-.022,34)],'alloy','fuselage',k,True,True)
        for s in span(AFT+.235,split-.223,9):
            rod('Cargo stiffener',lip(s,.084*j,.047),lip(s,j*(W-.117),.047),.019,'steel','fuselage',k)
        for s in span(AFT+.33,split-.35,4):
            rod('Cargo hinge',lip(s,j*(W-.041),.022),lip(s+.161,j*(W-.041),.022),
                .022,'graphite','fuselage',k)
    k='upper_hatch'
    joint(k,P(END-.042,0,level(END)-.041),YAX,rad(-10.1),'cargo_aft','fuselage',
          motion=[(0,0),(.352,1),(1,1)])
    strip('Upward leaf',[[lip(s,y*(width(s)-.035),h) for h,ys in
          [(0,span(-1,1,25)),(.039,span(1,-1,25))] for y in ys]
          for s in span(split+.027,END-.059,32)],'alloy','fuselage',k,True,True)
    for s in span(split+.195,END-.171,6):
        rail('Aft rib',[lip(s,y,.052) for y in span(.112-width(s),width(s)-.112,14)],
             .018,'steel','fuselage',k)

def registration(j):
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
    center=18.545 if FREIGHT else 22.891
    for i,glyph in enumerate('CCCP-11935' if FREIGHT else 'CCCP-11172'):
        for (u,v),(x,y) in zip(shapes[glyph],shapes[glyph][1:]):
            ds,dz=j*(x-u)*.26411,(y-v)*.49
            norm=math.hypot(ds,dz)
            def pt(t,w):
                s=center+j*(i-5+.77*u)*.343+t*ds-w*dz/norm
                return wall(s,(line(s)+.394 if FREIGHT else 3.934)+.49*v+t*dz+w*ds/norm,j,.014)
            strip('Registration',[[pt(t,w) for w in (-.023,.023)]
                  for t in span(-.012/norm,1+.012/norm,6)],'ink','fuselage')


def tail():
    # Two different tailplanes and dorsal blend profiles. Early An-10A has
    # endplates plus a short ventral strake, not the late twin belly fins.
    root=25.205 if FREIGHT else 27.065
    half=5.941 if FREIGHT else 6.101
    level=5.127 if FREIGHT else 4.741
    for j,tag in SIDES:
        w=d.Surface(lambda y:root+.278*y,lambda y:root+4.382-.086*y,
             lambda y:level+.023*y,lambda y:.137-.0053*y,YAX,ZAX,j)
        w.solid('Tailplane',span(.019,half,47),0,.631,'white','hstab',nf=31)
        w.solid('Tail root',span(.028,1.57,15),.631,1,'white','hstab',nf=14)
        control(w,'elevator_'+tag,'elevators','hstab',1.626,half-.127,.663,24,1,(2.19,4.814,'trim'),12)
        mid=root+2.765
        z=level+.023*half
        if FREIGHT:
            strip('Stabilizer tip',[[P(mid-r*cos(t),j*(half+delta),z+h*sin(t))
                  for t in span(0,tau,39)[:-1]]
                  for delta,r,h in [(-.018,1.046,.102),(.084,1.011,.076),(.144,.816,.051),(.18,.474,.008)]],
                  'alloy','hstab',None,True,True)
            for a,b in ((30.731,31.227),(31.281,31.708),(31.755,32.119)):
                pane('Aft pane',lambda s,t,h:point(s,t,j,h),
                     [(a,.086),(b,.085),(b-.045,.677),(a+.028,.701)],'fuselage',radius=.083)
        else:
            # Cambered plate with separate upper and lower taper.
            foil('End fin',[(P(mid-.401+.068*abs(dz),j*(half+.024),z+dz),ch)
                 for dz,ch in ((-1.456,1.031),(-1.392,1.123),(-1.24,1.153),
                            (-.086,1.611),(0,1.632),(.079,1.586),(1.312,.995),(1.392,.792))],
                 (-1,0,0),YAX,'white','hstab',tc=.071)
            link('Side light',None,(mid+.547,half*j,z+.026),(mid+.617,half*j,z+.026),
                 .042,'red' if j>0 else 'green','hstab')
    if not FREIGHT:
        foil('Belly fin',[(P(s,0,z),ch) for s,z,ch in ((28.536,2.821,3.404),
                (28.571,2.566,3.159),(29.26,2.119,2.219),(29.73,1.939,1.317))],
                (-1,0,0),YAX,'alloy','vstab',tc=.062)
    contour=([(4.956,19.513),(5.268,20.859),(6.114,23.392),(7.273,27.298),
             (7.453,27.649),(11.213,29.237),(11.38,29.363),(H,29.572)] if FREIGHT else
             [(4.917,14.012),(5.258,14.961),(5.589,21.267),(6.089,28.224),
              (6.294,28.647),(10.152,30.391),(10.273,30.492),(H,30.741)])
    low=6.183 if FREIGHT else 5.491
    def le(z):return curve(contour,z)
    def hing(z):return (30.545 if FREIGHT else 31.179)-.046*(z-low)
    def back(z):return (31.99 if FREIGHT else 32.88)-.195*(z-low)
    def radius(z):return .283-.033*(z-4.917)
    def skin(z,t,j,h=0):
        u=.5-.5*cos(t)
        return P(le(z)+(hing(z)-le(z)-.04)*u,
                 j*(h+radius(z)*min(1,t*2.5)*(.42+.58*max(0,sin(t))**.74)),z)
    strip('Fin',[[skin(z,t,j) for j,ts in ((1,span(0,pi,34)),(-1,span(pi,0,34)[:-1])) for t in ts]
          for z in sorted(set(span(contour[0][0],H,112)+[p[0] for p in contour]))],
          'white','vstab',None,True,True)
    a,b=(P(hing(z),0,z) for z in (low,H-.018))
    joint('rudder',a,b-a,rad(27),'rudder','vstab')
    rod('Tail spar',a,b,.021,'dusk','vstab',n=22)
    def vane(u,v,f,g,k):
        strip('Rudder tab' if k!='rudder' else 'Rudder',[[P(hing(z)+(back(z)-hing(z))*t,
              j*radius(z)*(.449-.384*t),z) for j,ts in ((1,[f,g]),(-1,[g,f])) for t in ts]
              for z in span(u,v,16)],'control','vstab',k,True,True)
    for u,v,g in ((low+.011,low+.87,1),(low+.87,low+2.277,.715),(low+2.277,H-.049,1)):
        vane(u,v,.041,g,'rudder')
    a,b=[P(hing(z)+.749*(back(z)-hing(z)),0,z) for z in (low+.901,low+2.242)]
    joint('rudder_tab',a,b-a,rad(15),'yaw_trim','vstab','rudder')
    vane(low+.901,low+2.242,.751,1,'rudder_tab')
    strip('Fin fillet',[[P(hing(z)+t,j*(.141-.061*t),z)
          for j,row in ((1,(0,1.62)),(-1,(1.62,0))) for t in row]
          for z in span(5.234 if FREIGHT else 4.571,low-.026,16)],'white','vstab',None,True,True)
    for j,_ in SIDES:
        for delta,mat in ((.061,'chrome'),(.006,'vermilion')):
            lo=H-3.144
            strip('Fin flash',[[skin(z,t,j,.011-delta*.066)
                  for t in span(1.263-delta,pi-.143+delta,21)]
                  for z in span(lo-delta,lo+.771+delta,15)],mat,'vstab')
        rail('Fin boot',[skin(z,.02,j,.009) for z in span(H-3.951,H-.179,43)],.019,'steel','vstab')

def build():
    from build_an8 import LABELS
    labels=dict(LABELS,ailerons=('副翼與聯動擾流板','Ailerons and interceptors','補助翼とスポイラー'),
                cabin_doors=('左側登機門','Port entrance','左舷乗降扉') if FREIGHT else
                  ('前後登機門','Forward and aft entrances','前後の乗降扉'))
    labels["roll_trim"]=("副翼配平","Aileron trim","補助翼トリム")
    if not FREIGHT:
        labels.update(cargo_fwd=('前行李艙滑門','Baggage hatch','前方手荷物扉'),
                      cargo_aft=('後貨艙滑門','Sliding cargo door','後方貨物スライド扉'),
                      gear=('起落架與尾撐','Landing gear and tail bumper','降着装置とテールスキッド'))
    reset(L,'blue')
    for k,rgb in dict(blade=(.024,.047,.121),steel=(.272,.331,.386),chrome=(.59,.656,.714),
              alloy=(.609,.656,.725),control=(.728,.775,.811),rubber=(.018,.021,.026),
              dusk=(.132,.157,.187),slate=(.128,.233,.31),graphite=(.058,.073,.089),
              azure=(.043,.128,.377),vermilion=(.608,.022,.029),gasket=(.012,.021,.031),
              port=(.019,.073,.104),lamp=(.916,.926,.97),warm=(.41,.313,.16)).items():
        d.M[k]=c.material(k,rgb,.585 if k in ('chrome','alloy','steel') else .19)
    save=d.X
    try:
        d.X=X
        for j,t in SIDES:
            shell(j)
            main(j,t)
            for i in (0,1):power(j,t,i)
            wing(j,t)
            registration(j)
        tail()
        cockpit()
        interior()
        nose()
    finally:d.X=save
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    opts=dict(batch=312,revision=3,wheelRadius=.525*12/L,wheelCycleTurns=6,
              engines=4,propellerBlades=4,takeoffFlaps=25/35,viewExtent=round(6.1*B/L,3),
              fixedGear=False,tailwheel=False,concept=False)
    anchors=dict(cockpit=P(4.625,.59,4.793),windshield=P(1.081,.789,3.276),
              fuselage=P(16.671,1.98,3.356),gear=P(MAIN,2.456,.525),engine=P(9.318,4.87,4.916),
              wing=P(12.627,8.391,5.296),wingtip=P(14.986,18.663,4.548),
              vstab=P(L-3,.165,H-1.738),hstab=P(L-4.689,4.475,5.287 if FREIGHT else 4.921))
    controls=[(k,tr(*v),-1 if k in ('ailerons','elevators','rudder','trim','roll_trim','yaw_trim','steer') else 0)
              for k,v in labels.items() if any(r['channel']==k for r in d.RIG.values())]
    d.export_model(ID,ID,'SKY ARCHIVE / Antonov '+('An-12 / CCCP-11935' if FREIGHT else 'An-10 / CCCP-11172'),
                   controls,anchors,animate,takeoff=opts)

if __name__=='__main__':build()
