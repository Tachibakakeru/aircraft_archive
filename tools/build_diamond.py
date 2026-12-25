"""Diamond DA42-VI & DA62. Separate metric lofts and door layouts.
See models/blender/README.md for the AFM, EASA sheets and photo references.
All s stations measured aft of the nose; port positive Y, height above ground Z.
"""
import sys
from functools import lru_cache
from airframe_parts import *
from transport_parts import braked_wheel, animate

MODEL=sys.argv[-1]
assert MODEL in ('da42','da62')
SIX=MODEL=='da62'
SIDES=((1,'L'),(-1,'R'))
if SIX:
    L,B,H=9.19,14.55,2.82
    FRONT,WB=1.54,1.91
    TYRE,NR=.215,.215
    Y,Z,PROP,PR=1.746,1.325,1.839,.97
    WING=2.802
    N0,N1,NW=.565,1.994,.204
    BAG=(.684,1.605)
    SCREEN,POST,PILLAR,REAR=2.042,2.672,3.553,4.627
    SILL=1.188
    TOP,BOTTOM,LINE='anthracite','midnight','azure'
    STATIONS=[(0,.008,1.2,1.217),(.072,.11,1.158,1.279),(.296,.233,1.104,1.366),
        (.596,.338,1.05,1.47),(.975,.445,.989,1.554),(1.676,.548,.922,1.678),
        (2.016,.603,.859,1.709),(2.336,.644,.731,1.935),(2.683,.679,.656,2.137),
        (3.108,.693,.624,2.231),(3.414,.699,.619,2.246),(3.853,.697,.643,2.236),
        (4.34,.684,.713,2.188),(4.957,.571,.808,2.049),(5.547,.412,.939,1.908),
        (6.134,.276,1.048,1.833),(6.604,.19,1.155,1.827),(7.079,.124,1.096,1.845),
        (7.876,.108,1.003,1.912),(8.28,.086,.982,1.935),(8.387,.058,.99,1.872)]
else:
    L,B,H=8.56,13.55,2.49
    FRONT,WB=1.489,1.735
    TYRE,NR=.1905,.177
    Y,Z,PROP,PR=1.662,1.246,1.611,.95
    WING=2.542
    N0,N1,NW=.568,1.844,.186
    BAG=(.591,1.332)
    SCREEN,POST,PILLAR,REAR=1.872,None,3.194,4.357
    SILL=1.259
    TOP,BOTTOM,LINE='garnet','graphite','ivory'
    STATIONS=[(0,.01,1.023,1.04),(.038,.063,.978,1.097),(.219,.173,.927,1.171),
        (.555,.286,.888,1.252),(.957,.373,.852,1.333),(1.433,.453,.81,1.419),
        (1.862,.514,.744,1.511),(2.161,.556,.681,1.724),(2.681,.586,.615,1.899),
        (3.074,.595,.599,1.953),(3.336,.597,.6,1.962),(3.82,.583,.684,1.933),
        (4.365,.517,.766,1.803),(4.938,.373,.835,1.611),(5.509,.263,.919,1.47),
        (5.995,.182,.977,1.419),(6.348,.122,1.019,1.413),(6.742,.099,.971,1.405),
        (7.333,.081,.902,1.448),(7.603,.064,.882,1.548),(7.664,.031,.901,1.477)]
MAIN=FRONT+WB
END=STATIONS[-1][0]
CABIN_END=5.42 if SIX else REAR
def X(s):return L/2-s
def P(s,y,z):return Vector((X(s),y,z))
def ease(a,b,n):return [a+(b-a)*(.5-.5*cos(t)) for t in span(0,pi,n)]
@lru_cache(None)
def ring(s):
    w,k,t=c.profile(STATIONS,s)
    # Straight lower hinge rails for the longitudinal nose doors.
    ramp=1.03-.087*(s-N0) if SIX else .890-.091*(s-N0)
    mix=max(0,min(1,(s-N0+.21)/.21,(N1+.31-s)/.31))
    power=1-.265*min(1,max(0,(s-.07)/.83),max(0,(5.78-s)/1.23))
    return w,k+(ramp-k)*mix,t,power
def sp(x,r):return math.copysign(abs(x)**r,x)
def body(s,a,side,h=0):
    w,k,t,p=ring(s)
    return P(s,side*(w+h)*sp(sin(a),p),(k+t)/2+((t-k)/2+h)*sp(cos(a),p))
def angle(s,z):
    w,k,t,p=ring(s)
    return math.acos(sp(max(-1,min(1,(2*z-t-k)/(t-k))),1/p))
def wall(s,z,side,h=0):return body(s,angle(s,z),side,h)
def keel(s,y):
    w,k,t,p=ring(s)
    return (k+t)/2-(t-k)/2*max(0,1-(abs(y)/w)**(2/p))**(.5*p)
def sill(s):
    if s<PILLAR:return SILL+((PILLAR-s)/(PILLAR-SCREEN))**1.71*(.245 if SIX else .123)
    return SILL+(.036 if SIX else .014)*(s-PILLAR)
def band(s):
    w,k,t,p=ring(s)
    return k+(t-k)*c.profile([(0,.368),(.767,.234),(1.74,.19),(3.25,.336),
                  (4.346,.28),(5.833,.31),(6.487,.54),(END,.412)],s)[0]
def shell(side):
    a,b=BAG
    cuts=sorted([0,.181,a,N0,b,N1,SCREEN,PILLAR,REAR,5.42 if SIX else 5.12,6.03,END]+([POST] if SIX else []))
    for lo,hi in zip(cuts,cuts[1:]):
        mid=(lo+hi)/2
        baggage=a<mid<b
        opening=SCREEN<mid<CABIN_END
        def low(s):
            w,k,t,p=ring(s)
            return pi-math.asin((NW/w)**(1/p)) if N0<mid<N1 else pi
        def stripe(s):return angle(s,band(s))
        def top(s):return angle(s,sill(s)) if opening else (2.003 if baggage else 0)
        # Split the belly and accent directly into the hull, including
        # the curved transition into the aft boom. No coplanar colour layers.
        def accent(s):return stripe(s)-.035
        for start,end,m,n in ((low,stripe,BOTTOM,23),(stripe,accent,LINE,3),(accent,top,TOP,39)):
            strip('Pressure shell',[[body(s,t,side) for t in span(start(s),end(s),n)]
                   for s in span(lo,hi,max(5,math.ceil((hi-lo)/.027)))],m,'fuselage')
        if baggage:
            patch('Foredeck',lambda s,t,h:body(s,t,side),lo,hi,0,.455,TOP,'fuselage',ns=18,nt=16)
    for s in (0,END):
        strip('End cap',[[body(s,t,side),P(s,0,body(s,t,side).z)] for t in span(0,pi,28)],TOP,'fuselage')
    tube('Radome seam',[body(N0-.048,t,side,.001) for t in span(0,pi,38)],.002,'steel','fuselage')
    # Two individually opening lids over lined, separate lockers.
    k='locker_'+('L' if side==1 else 'R')
    def pt(s,t,h=0):return body(s,t,side,h)
    u,v=pt(a,.446,.034),pt(b,.446,.034)
    joint(k,u,u-v,rad(83*side),'cargo_fwd' if side==1 else 'nose_hatch','fuselage')
    def panel(s):
        return [pt(s,t,h) for h,ts in ((.001,span(.488,1.969,26)),(-.017,span(1.969,.488,26))) for t in ts]
    strip('Luggage lid',[panel(s) for s in span(a+.012,b-.014,22)],TOP,'fuselage',k,True,True)
    def lining(s,t):
        pos=pt(s,t,-.028)
        depth=min(abs(pos.y),NW+.017)
        return P(s,side*depth,pos.z)
    for x in (a,b):
        strip('Locker wall',[[pt(x,t),lining(x,t)] for t in span(.455,2.003,26)],'bay','fuselage')
    strip('Locker back',[[lining(s,t) for t in span(.455,2.003,26)] for s in span(a,b,21)],'bay','fuselage')
    for t in (.455,2.003):
        strip('Locker ledge',[[pt(s,t),lining(s,t)] for s in span(a,b,21)],'bay','fuselage')
    for f in (.183,.817):
        z=u.lerp(v,f)
        rod('Lid pin',u.lerp(v,f-.047),u.lerp(v,f+.047),.008,'steel','fuselage')
        rod('Lid link',z,pt(a+(b-a)*f,.562),.008,'ink','fuselage',k)
        s=a+(b-a)*f
        rod('Recess latch',pt(s-.041,1.675,.008),pt(s+.041,1.675,.008),.009,'steel','fuselage',k)

def glazed(side,k,a,b,style):
    """Generate the rim, glazing and door as adjacent patches sharing
    boundaries. A transparent window never has opaque 'skin' underneath it.
    """
    front=style=='screen'
    up=style in ('pilot','rear')
    seam=.019 if k else 0
    top=.174 if up else 0
    def point(s,t,h=0):
        return body(s,top+(angle(s,sill(s))-top)*t,side,h)
    if up:
        patch('Roof arch',lambda s,t,h:body(s,t,side),a,b,0,top,TOP,'fuselage',ns=22,nt=12)
    s0,s1=a+seam,b-(.053 if k=='canopy' else seam)
    u0,u1=(.024 if up else 0),1-seam
    if k:
        for x,y in ((a,s0-.004),(s1+(.036 if k=="canopy" else .007),b)):
            patch('Door post',point,x,y,0,1,'bay','cockpit',ns=4,nt=41)
            strip('Door jamb',[[point(y if x==a else x,t,h) for h in [0,-.043]]
                     for t in span(.01,1,42)],'trim','cockpit')
        for lo,hi in ((0,max(0,u0-.005)),(u1+.006,1)):
            if lo<hi:patch('Door stop',point,s0,s1,lo,hi,'bay','cockpit',ns=32,nt=2)
    if k and up:
        def zroof(t):return point(s0+(s1-s0)*t,0).z
        slope=(zroof(.8)-zroof(.2))/.6
        height=max(zroof(t)-slope*t for t in span(0,1,29))+.019
        p,q=[P(s,.171*side,height+slope*t) for t,s in enumerate((s0,s1))]
        joint(k,p,p-q,rad((78 if style=='rear' else 83)*side),
              'cabin_doors' if style=='rear' else ('crew_door' if side>0 else 'service_door'),'cockpit')
        for f in (.207,.814):
            rod('Roof pin',p.lerp(q,f-.048),p.lerp(q,f+.048),.012,'steel','cockpit')
            rod('Door knuckle',p.lerp(q,f),point(s0+(s1-s0)*f,.147),.009,'trim','cockpit',k)
            rod('Hinge foot',p.lerp(q,f),body(s0+(s1-s0)*f,.107,side),.012,'steel','cockpit')
    def shape(s):
        f=(s-s0)/(s1-s0)
        def corner(x,r):
            return r-math.sqrt(max(0,r*r-max(0,r-x)**2))
        if front:
            # Wraparound hood, wide lower corners. The windscreen narrows
            # into the opaque roof forward of the passenger arch.
            w=0 if SIX else .529*max(0,(f-.365)/.635)**.57
            g=.584+.286*(1-math.exp(-8*f))-.068*f**3
            bends=corner(f-.027,.15)+corner(.956-f,.097)
            return w,min(.89,g-bends)
        if style=='pilot':
            return .202+.021*f,.729-.052*f
        if style=='aft':
            return .361+.147*f,.825-.096*f
        return (.203+.106*f if SIX else .18+.303*f),.687-.172*f**2
    def segment(start,end,mat,kind,key=k,count=24):
        strip(kind,[[point(x,t) for t in span(start(x),end(x),count)]
                    for x in span(s0,s1,44)],mat,'cockpit' if k else 'fuselage',key)
    def windows(s):
        f=(s-s0)/(s1-s0)
        t,g=shape(s)
        def arc(x,r):return r-math.sqrt(max(0,r*r-max(0,r-x)**2))
        l,r=(.045,.94) if front else ((.129,.873) if style=='aft' else (.076,.917))
        bow=arc(max(0,f-l),.107)+arc(max(0,r-f),.142)
        return l,r,t+(0 if front else bow*.83),g-(0 if front else bow*.81)
    left,right=windows(s0)[:2]
    x1,x2=[s0+x*(s1-s0) for x in (left,right)]
    cap='windshield' if front else 'fuselage'
    for x,y in ((s0,x1),(x2,s1)):
        patch('Frame post',point,x,y,u0,u1,TOP,cap,k,ns=6,nt=37)
    xs=sorted(set(ease(x1,x2,58)+([s0+.365*(s1-s0)] if front and not SIX else [])))
    # The two halves meet on an optically clear centre line.
    for part,mat,name,fr,to,n in [(cap,TOP,'Hood roof',0,1,11),(cap,'gasket','Top seal',1,2,2),
               (cap,'acrylic','Windshield pane' if front else 'Cabin glazing pane',2,3,31),
               (cap,'gasket','Bottom seal',3,4,3),(cap,TOP,'Sill panel',4,5,14)]:
        if front and SIX and fr<2:continue
        def row(x):
            l,r,t,g=windows(x)
            spans=(u0,t,t+(.014 if t else 0),g-.015,g,u1)
            return [point(x,a) for a in span(spans[fr],spans[to],n)]
        strip(name,[row(x) for x in xs],mat,part,k)
    for s in (x1,x2):
        lo,hi=windows(s)[2:]
        tube('Rubber seal',[point(s,t) for t in span(lo,hi,19)],.007,'ink',cap,k)
    if k:
        for t in [u1]+([u0] if up else []):
            strip('Sill edge',[[point(x,t,h) for h in (0,-.023)] for x in span(s0,s1,31)],'ink','cockpit',k)
        for x in (s0,s1):
            strip('Door edge',[[point(x,t,h) for h in (0,-.021)] for t in span(u0,u1,37)],'ink','cockpit',k)
        rod('Handle',point(s1-.281,.915,.012),point(s1-.143,.915,.012),.016,'steel','cockpit',k)
        rod('Inner grip',point(s1-.274,.91,-.039),point(s1-.132,.91,-.031),.017,'ink','cockpit',k)
    if style=='pilot' or k=='canopy':
        x=s1-(.501 if SIX else .414)
        t=.569 if SIX else .677
        tube('Storm window',[point(x+.091*sp(cos(f),.52),t+.074*sp(sin(f),.52),.005)
                  for f in span(0,tau,28)],.004,'steel','cockpit',k)
        rod('Vent knob',point(x,t-.074),point(x,t-.074,.023),.007,'silver','cockpit',k)

def cabin():
    if not SIX:
        joint('canopy',P(SCREEN-.011,0,1.544),(0,1,0),rad(63),'canopy','windshield')
        rod('Canopy pin',P(SCREEN-.011,-.22,1.544),P(SCREEN-.011,.22,1.544),.017,'steel','windshield')
    for side,tag in SIDES:
        if SIX:
            glazed(side,None,SCREEN,POST,'screen')
            glazed(side,'front_'+tag,POST,PILLAR,'pilot')
        else:
            glazed(side,'canopy',SCREEN,PILLAR,'screen')
            rod('Hood arm',P(SCREEN-.011,side*.18,1.544),body(SCREEN+.035,.456,side),.011,'steel','windshield','canopy')
        glazed(side,'rear' if side>0 else None,PILLAR,REAR,'rear')
        # DA62 triangular quarter-lights at the third row.
        if SIX:
            glazed(side,None,REAR,CABIN_END,'aft')
        strip('Cabin rim',[[wall(x,sill(x),side,h) for h in (0,-.036)]
              for x in span(SCREEN,CABIN_END,80)],'ink','cockpit')
        for x in (SCREEN,CABIN_END):
            strip('Bulkhead',[[body(x,t,side),P(x,0,body(x,t,side).z)]
                  for t in span(0,angle(x,.966),51)],'bay','cockpit')
        for x in ([POST,PILLAR] if SIX else [PILLAR]):
            strip('Canopy arch',[[body(x,a,side,h) for h in (0,-.028)]
                  for a in span(0,angle(x,sill(x)),40)],'trim','cockpit')
        if SIX:
            rod('Step',P(4.679,side*.568,.887),P(4.75,side*.797,.484),.021,'steel','fuselage')
            rod('Tread',P(4.651,side*.797,.484),P(4.864,side*.797,.484),.028,'ink','fuselage')
        else:
            rod('Step',P(4.32,side*.408,.888),P(4.462,side*.677,.449),.018,'steel','fuselage')
            rod('Tread',P(4.368,side*.677,.449),P(4.545,side*.677,.449),.02,'ink','fuselage')
    strip('Carpet',[[wall(x,.963,side,-.011) for side in (-1,1)]
          for x in span(SCREEN,CABIN_END,71)],'bay','cockpit')
    for x,n,spread in ([(3.15,2,.286),(4.022,3,.382),(4.792,2,.202)] if SIX else
                       [(2.834,2,.25),(3.745,2,.237)]):
        for y in span(-spread,spread,n-1):
            wide=.172 if n==3 or x>4.5 else .198
            z=1.159 if SIX else 1.085
            if x>4.5:z-=.042
            oval('Seat base',P(x,y,z-.096),(.177,wide*.91,.115),'ink','cockpit')
            oval('Seat cushion',P(x,y,z),(.215,wide,.076),'leather','cockpit')
            oval('Bolster',P(x+.156,y,z+.258),(.074,wide,.283),'leather','cockpit')
            oval('Panel',P(x+.103,y,z+.253),(.027,wide*.694,.225),'trim','cockpit')
            oval('Headrest',P(x+.209,y,z+.498),(.084,.126,.109),'leather','cockpit')
            for dy in (-.112,.112):
                rod('Belt',P(x-.184,y+dy,z+.05),P(x+.098,y+dy,z+.044),.012,'ink','cockpit')
    s=2.546 if SIX else 2.247
    z=1.464 if SIX else 1.313
    oval('Glare shield',P(s-.057,0,z+.159),(.174,.496,.043),'ink','cockpit')
    for side,tag in SIDES:
        y=side*.224
        for off,w,h,m in [(0,.202,.152,'ink'),(.012,.161,.097,'display')]:
            strip('Glass flight deck',[[P(s+x,y+v,z+u) for u,v in [(-h,-w),(-h,w),(h,w),(h,-w)]]
                     for x in (-.025+off,off)],m,'cockpit',closed=True,caps=True)
        for sign in (-1,1):
            for dz in (-.09,-.031,.027,.09):
                rod('Avionics knob',P(s,y+sign*.181,z+dz),P(s+.026,y+sign*.181,z+dz),.012,'trim','cockpit')
        rod('Centre stick',P(s+.417,y,.99),P(s+.368,y,z-.074),.018,'steel','cockpit')
        rod('Grip',P(s+.368,y,z-.074),P(s+.394,y,z+.029),.026,'ink','cockpit')
        rod('FADEC lever',P(s+.233,side*.029,1.082),P(s+.143,side*.029,z-.113),.013,'steel','cockpit')
        oval('Lever grip',P(s+.143,side*.029,z-.113),(.034,.028,.025),'ink','cockpit')
    for x in ([5.57,5.99] if SIX else [4.76,5.17]):
        z=ring(x)[2]
        foil('Com antenna',[(P(x,0,z-.023),.138),(P(x+.097,0,z+.181),.042)],(-1,0,0),(0,1,0),TOP,'fuselage',tc=.175)

def axle(tag,pt,parent,r,w):
    key='wheel_'+tag
    joint(key,pt,(0,1,0),tau*5,'wheels','gear',parent)
    braked_wheel(tag,pt,key,r,w)

def nosegear():
    # The fork rakes forward on the ground. The bolt sits aft of the
    # wheel, so the same rotation lifts the wheel into the forward bay.
    z=1.15 if SIX else 1.038
    s=FRONT+(.231 if SIX else .194)
    for side,tag in SIDES:
        a,b=(P(x,side*(NW+.008),keel(x,NW)-(.032 if SIX else .021)) for x in (N0,N1))
        key='nose_panel_'+tag
        joint(key,a,b-a,rad(-side*91),'gear','gear',
              motion=[(0,1),(.783,1),(.965 if side<0 else 1,0)]+([(1,0)] if side<0 else []))
        def lip(x,y,h):return P(x,y*side,keel(x,y)+h)
        strip('Nose door',[[lip(x,y,h) for sign,h in [(1,-.003),(-1,.005)]
                            for y in span(.002,NW-.009,14)[::sign]]
              for x in span(N0+.007,N1-.007,53)],BOTTOM,'gear',key,True,True)
        if side<0:
            strip('Door seal',[[lip(x,y,h) for y,h in ((.014,.001),(.014,.011),(-.018,.011),
                     (-.018,.008),(.008,.008),(.008,.001))]
                     for x in span(N0+.009,N1-.009,58)],'gasket','gear',key,True,True)
        for t in (.091,.893):
            p=a.lerp(b,t)
            rod('Door pin',a.lerp(b,t-.024),a.lerp(b,t+.024),.009,'steel','gear')
            x=N0+(N1-N0)*t
            rod('Knuckle',p,lip(x,NW-.026,0),.009,'steel','gear',key)
            rod('Anchor',p,lip(x,NW+.025,.012),.008,'ink','gear')
        strip('Rim',[[lip(x,y,.014) for y in (NW-.021,NW)] for x in span(N0,N1,55)],'bay','gear')
        for x,sign in ((N0,1),(N1,-1)):
            strip('Traverse',[[lip(i,y,.017) for i in (x,x+sign*.029)] for y in span(0,NW,20)],'ink','gear')
            strip('Stop',[[lip(x,y,0),P(x,y*side,ring(x)[2]-.128)] for y in span(0,NW,24)],'bay','gear')
        strip('Lining',[[lip(x,NW,0),P(x,side*NW,ring(x)[2]-.128)]
               for x in span(N0,N1,48)],'bay','gear')
        for x in span(N0+.082,N1-.082,5):
            rod('Door screw',lip(x,NW-.029,-.006),lip(x,NW-.029,.002),.006,'steel','gear',key)
        x=N1+.112
        for r,v,mat in [(.077,.05,'gasket'),(.062,.056,'lamp')]:
            oval('Taxi lamp',P(x,.252*side,keel(x,.252)+.014),(r,r*.72,v),mat,'gear')
    strip('Bay roof',[[P(x,y,ring(x)[2]-h) for y,h in
            ((-NW,.128),(-.112,.034),(-.081,.026),(.081,.026),(.112,.034),(NW,.128))]
            for x in span(N0,N1,37)],'bay','gear')
    key='gear_N'
    p=P(s,0,z)
    w=P(FRONT,0,NR)
    joint(key,p,(0,1,0),rad(-83 if SIX else -80.4),'gear','gear',motion=[(0,0),(.055,0),(.769,1),(1,1)])
    rod('Nose pin',P(s,-NW,z),P(s,NW,z),.032,'steel','gear')
    rod('Upper ram',p,p.lerp(w,.411),.043,'trim','gear',key,28)
    rod('Seal ring',p.lerp(w,.405),p.lerp(w,.424),.047,'red','gear',key,32)
    rod('Lower ram',p.lerp(w,.409),p.lerp(w,.686),.031,'steel','gear',key,28)
    tube('Fork scissors',[p.lerp(w,.332),p.lerp(w,.522)+Vector((-.118,0,0)),p.lerp(w,.626)],.012,'ink','gear',key)
    sw='steering'
    joint(sw,p.lerp(w,.68),w-p,rad(21),'steer','gear',key)
    rod('Crown',p.lerp(w,.669),p.lerp(w,.721),.041,'ink','gear',sw,24)
    for side,_ in SIDES:
        off=(.136 if SIX else .118)*side
        tube('Nose yoke',[p.lerp(w,.719),p.lerp(w,.756)+Vector((0,off,0)),P(FRONT,off,NR)],.019,'trim','gear',sw)
    rod('Axle',P(FRONT,-.115,NR),P(FRONT,.115,NR),.018,'steel','gear',sw)
    axle('N',w,sw,NR,.149 if SIX else .116)

def main_gear(side,tag,prof):
    def V(y,z,x=MAIN):return P(x,side*y,z)
    key='gear_'+tag
    y0,z0=(1.618,.934) if SIX else (1.566,.854)
    a=V(y0,z0)
    b=V(1.475,TYRE)
    joint(key,a,(1,0,0),rad(-side*(78.65 if SIX else 81.4)),'gear','gear',motion=[(0,0),(.039,0),(.91,1),(1,1)])
    rod('Trunnion',V(y0,z0,MAIN-.097),V(y0,z0,MAIN+.097),.033,'steel','gear')
    rod('Barrel',a,V(1.389,.495),.039,'trim','gear',key,28)
    rod('Damper',V(1.389,.509),V(1.324,TYRE),.024,'steel','gear',key,28)
    rod('Axle',V(1.324,TYRE),b,.025,'steel','gear',key)
    tube('Scissor',[V(1.402,.558),V(1.365,.402,MAIN+.084),V(1.338,.293)],.012,'ink','gear',key)
    tube('Brake line',[V(y0-.053,z0-.027),V(1.37,.446),V(1.331,TYRE),V(1.338,TYRE)],.008,'ink','gear',key)
    axle(tag,b,key,TYRE,.148)
    # An outboard link panel follows the leg and covers only the strut slot.
    key='shield_'+tag
    m=1.707 if SIX else 1.659
    f,g=[prof(m,MAIN+ds,-.016) for ds in (-.134,.134)]
    joint(key,f,g-f,rad(-side*111),'gear','gear',motion=[(0,1),(.45,.93),(.797,.484),(1,0)])
    def recess(y):
        return -.043*min(1,max(0,(m-y)/.079))*max(0,1-((y-y0)/.155)**2)**2
    def panel(y):
        w=.124+.036*(m-y)
        return [prof(y,MAIN+x,h+recess(y)) for step,h in [(1,-.003),(-1,.007)] for x in span(-w,w,14)[::step]]
    strip('Main panel',[panel(y) for y in span(1.151,m-.012,19)],BOTTOM,'gear',key,True,True)
    for t in (.224,.773):
        rod('Panel pin',f.lerp(g,t-.089),f.lerp(g,t+.089),.01,'steel','gear')
        rod('Panel arm',f.lerp(g,t),prof(m-.046,MAIN+.268*(t-.5),recess(m-.046)+.002),.009,'trim','gear',key)
    tube('Stiffener',[prof(y,MAIN+.089,recess(y)+.009) for y in span(1.176,y0-.115,14)],.009,'steel','gear',key)

def signed(k,axis,pt,pos,neg,channel,part,parent=None):
    # Each side of a reversible slider is scaled to its own mechanical stop.
    ext=max(abs(pos),abs(neg))
    joint(k,pt,axis,rad(ext),channel,part,parent,motion=[(-1,neg/ext),(0,0),(1,pos/ext)])

def wing(side,tag):
    # Constant sweep outer panels break at the nacelle. The tip of the
    # 42 is essentially vertical, the longer 62 has a low swept extension.
    joint_y=2.117 if SIX else 1.99
    outer=6.764 if SIX else 6.475
    def le(y):return WING+.01745*max(0,y-joint_y)-.165*max(0,1.014-y)
    def te(y):
        return WING+(1.618 if SIX else 1.561)-(.118 if SIX else .109)*max(0,y-joint_y)+.231*max(0,1.175-y)
    def height(y):
        return (.994 if SIX else .905)+(.091 if SIX else .08749)*(y-.855)
    w=d.Surface(le,te,height,lambda y:(.205 if SIX else .198)-.012*y,(0,1,0),(0,0,1),side)
    def prof(y,s,h=0,f=-1):return w.point(y,(s-le(y))/(te(y)-le(y)),f,h)
    cen=.889 if SIX else .8965
    R=.26 if SIX else .235
    ymin,ymax=cen-R,1.735 if SIX else 1.683
    def gap(y):
        g=.148-.04*(y-1.151) if y>1.047 else .012
        return max(g,math.sqrt(max(0,R*R-(y-cen)**2)))
    for a,b in ((.285,ymin),(ymax,joint_y),(joint_y,outer)):
        w.solid('Wing box',span(a,b,29),0,.774,TOP,'wing',nf=38)
    # Circular well and narrowing strut slot. Actual opening on the underside.
    ys=sorted(set(ease(ymin,ymax,125)+[1.047,1.048]))
    def roof(y):
        x=MAIN-gap(y)
        z=MAIN+gap(y)
        return [prof(y,s,0,1) for s in ease(le(y),x,26)[:-1]+span(x,z,17)[:-1]+ease(z,le(y)+.774*(te(y)-le(y)),11)]
    strip('Wing cover',[roof(y) for y in ys],TOP,'wing')
    for sign in (-1,1):
        strip('Wheel cutout',[[prof(y,s) for s in ease(le(y),MAIN-gap(y),27)] if sign<0
              else [prof(y,s) for s in ease(MAIN+gap(y),le(y)+.774*(te(y)-le(y)),16)]
              for y in ys],BOTTOM,'wing')
        strip('Wheel well',[[prof(y,MAIN+sign*gap(y),0,f) for f in (-1,.982)] for y in ys],'bay','gear')
        strip('Wheel seal',[[prof(y,MAIN+sign*(gap(y)+h),-.003) for h in (0,.007)] for y in ys],'gasket','gear')
    strip('Crown',[[prof(y,MAIN+f*gap(y),-.002,1) for f in span(-1,1,19)] for y in ys],'bay','gear')
    for y in [ys[0],ys[-1]]:
        strip('End rib',[[prof(y,s,0,f) for f in (-1,.982)]
              for s in span(MAIN-gap(y),MAIN+gap(y),17)],'bay','gear')
    main_gear(side,tag,prof)
    base=.729 if SIX else .635
    w.solid('Root trailing fairing',span(.321,base-.018,14),.774,1,TOP,'wing',nf=18)
    for y in span(base+.013,1.129,7):
        strip('Non slip strip',[[w.point(i,f,1,.004) for i in (y,y+.021)]
              for f in span(.104,.753,19)],'gasket','wing')
    # Rib-mounted flap hinges, with a distinct inner and outer panel.
    end=4.71 if SIX else 4.375
    for k,a,b,count in [('inner',base,joint_y-.008,4),('outer',joint_y+.008,end,6)]:
        key=k+'_'+tag
        p,q=[w.point(y,.789,0,-.115) for y in (a,b)]
        joint(key,p,q-p,rad(42),'flaps','wing',probe=w.point(b,1),want=(0,0,-1))
        w.solid('Flap '+k,span(a,b,29),.787,1,TOP,'wing',key,nf=18)
        for y in span(a+.061,b-.065,count-1):
            v=p.lerp(q,(y-a)/(b-a))
            rod('Flap spindle',v-Vector((0,.016,0)),v+Vector((0,.016,0)),.012,'steel','wing')
            rod('Flap horn',v,w.point(y,.867,0,-.019),.011,'steel','wing',key)
            rod('Hinge mount',v,w.point(y,.715,0,-.049),.014,'trim','wing')
            # The actuator shoe follows the surface under the trailing edge.
            strip('Flap shoe',[[v+Vector((-dx,.019*cos(r),.016*sin(r)+dx*.052)) for r in span(0,tau,18)[:-1]]
                 for dx in span(.013,.149,8)],TOP,'wing',key,True,True)
    a,b=end+.019,outer-.033
    w.solid('Aileron spar',span(a,b,21),.774,.824,TOP,'wing')
    k='aileron_'+tag
    p,q=[w.point(y,.847) for y in (a,b)]
    signed(k,(q-p)*side,p,25 if side>0 else -15,-15 if side>0 else 25,'ailerons','wing')
    w.solid('Aileron',span(a,b,26),.841,1,TOP,'wing',k,nf=18)
    for y in span(a+.074,b-.074,3):
        rod('Roll bearing',w.point(y,.812),w.point(y,.832),.004,'steel','wing')
        rod('Aileron hinge',w.point(y,.83),w.point(y,.89),.007,'ink','wing',k)
    w.solid('Tip block',span(outer-.02,outer,3),.774,1,TOP,'wing')
    # Leading edge protective strips and contrasting rear nacelle filler caps.
    strip('TKS leading edge',[[w.point(y,f,sg,.002*sg) for sg in (-1,1)
          for f in ease(.075,.001,17)[::-sg]] for y in span(joint_y+.022,outer-.053,41)],'steel','wing')
    if side>0:
        tube('Pitot',[w.point(3.72,.29,-1),w.point(3.72,.252,0,-.184),w.point(3.72,.057,0,-.191)],.009,'steel','wing')
    ch=te(outer)-le(outer)
    # Centre line swept in Y/Z. The transverse normal rotates continuously
    # with the tip so its airfoil remains normal to that curved line.
    if SIX:
        tip=[(0,0,0,0,ch,0,.057),(.18,.171,.027,.062,.904,12,.052),(.32,.303,.066,.197,.756,22,.046),
             (.45,.423,.128,.364,.553,29,.031),(.524,.484,.166,.502,.393,32,.021),
             (.552,.505,.18,.582,.263,34,.008)]
    else:
        tip=[(0,0,0,0,ch,0,.059),(.121,.117,.012,.095,.861,12,.052),(.209,.205,.053,.216,.709,44,.041),
             (.279,.243,.127,.31,.523,78,.025),(.649,.266,.494,.622,.252,86,.022),
             (.803,.28,.647,.775,.146,85,.016),(.854,.288,.695,.858,.067,86,.008)]
    def tip_section(t):
        y,z,l,c0,beta,r=c.profile(tip,t)
        return [P(le(outer)+l+c0*(.5-.5*cos(u)),side*(outer+y-r*sin(u)*sin(rad(beta))),
                  height(outer)+z+r*sin(u)*cos(rad(beta))) for u in span(0,tau,56)[:-1]]
    stop=tip[-1][0]
    for a,b,m in ((0,.659,TOP),(.659,.698,LINE),(.698,1,BOTTOM)):
        strip('Swept tip',[tip_section(t) for t in span(a*stop,b*stop,27)],m,'wingtip',closed=True,caps=True)
    oval('ACL',P(le(outer)+.219,side*(B/2-.055),height(outer)+.055),(.078,.055,.042),
         'red' if side>0 else 'green','wingtip')
    return w

def tail():
    z0=H-.084
    ytip=1.865 if SIX else 1.614
    def front(y):return L-(1.096 if SIX else 1.004)+.248*y
    def aft(y):return L-(.034 if SIX else .025)-.063*y
    for side,tag in SIDES:
        w=d.Surface(front,aft,lambda y:z0,lambda y:.119-.013*y,(0,1,0),(0,0,1),side)
        ext=ytip-.112
        w.solid('Horizontal stabilizer',span(0,ext,39),0,.687,TOP,'hstab',nf=31)
        w.solid('Fixed centre',span(0,.094,6),.687,1,TOP,'hstab')
        key='elevator_'+tag
        a,b=[w.point(y,.712) for y in (.105,ext-.014)]
        signed(key,(b-a)*side,a,18 if SIX else 15.5,-15 if SIX else -13,'elevators','hstab')
        # Separate moving trim strip aft of elevator.
        for y1,y2,g in [(.112,.254,1),(.254,.834,.876),(.834,ext-.014,1)]:
            w.solid('Elevator',span(y1,y2,18),.703,g,TOP,'hstab',key,nf=12)
        a,b=[w.point(y,.893) for y in (.268,.821)]
        name='trim_'+tag
        signed(name,(b-a)*side,a,17 if SIX else 28,-35 if SIX else -25,'trim','hstab',key)
        w.solid('Pitch tab',span(.268,.821,23),.892,1,'trim','hstab',name,nf=9)
        rod('Pitch pivot',a,b,.006,'ink','hstab',name)
        for y in (.188,.925,1.377):
            rod('Pitch bearing',w.point(y,.681),w.point(y,.696),.006,'ink','hstab')
            rod('Pitch lug',w.point(y,.692),w.point(y,.721),.007,'steel','hstab',key)
        # Rounded end, with a thin swept tip fence.
        a,b=front(ext),aft(ext)
        r=(b-a)/2
        strip('Stabilizer cap',[[P(a+r-r*cos(u)*math.sqrt(1-t*t),side*(ext+t*.112),
                       z0+.036*sin(u)*math.sqrt(1-t*t)) for u in span(0,tau,40)[:-1]]
                 for t in ease(0,.999,17)],BOTTOM,'hstab',closed=True,caps=True)
    oval('T cap',P(L-.48,0,z0),(.48,.097,.084),TOP,'hstab')
    root=1.003 if SIX else .904
    tip=z0-.156
    def pivot(z):return (8.437 if SIX else 7.754)+(z-root)*(.314 if SIX else .288)
    def leading(z):
        return c.profile([(root,END-.448),(root+.281,END-1.743),
             (root+.394,END-1.719),(root+.43,END-1.518),(root+.525,END-1.103),
             (root+.678,END-.618),(root+.784,END-.481),(z0-.155,L-.823),(z0,L-.948)],z)[0]
    def thick(z):return .095-.036*(z-root)
    def fp(h,t,sign):
        return P(leading(h)+(pivot(h)-.026-leading(h))*t,
                 sign*(.342+.658*math.sqrt(max(0,sin(pi*t))))*thick(h)*min(1,5*math.sqrt(t)),h)
    strip('Fin',[[fp(z,t,i) for i,ts in [(1,ease(0,1,37)),(-1,ease(1,0,37)[:-1])] for t in ts]
          for z in span(root,z0,108)],TOP,'vstab',closed=True,caps=True)
    # Rudder hinge and taper drawn from aft bulkhead to the fin cap.
    p,q=[P(pivot(z),0,z) for z in (root,tip)]
    signed('rudder',q-p,p,30 if SIX else 29,-30 if SIX else -27,'rudder','vstab')
    rod('Rudder post',p,q,.012,'ink','vstab')
    strip('Rudder seal',[[P(pivot(z)+ds,0,z) for ds in (-.045,-.007)]
              for z in span(root,tip,36)],'gasket','vstab')
    def rp(z,f,h):
        end=L-.118+.062*(z-root)
        x=pivot(z)+(end-pivot(z))*f
        return P(x,h*thick(z)*(.348-.264*f),z+max(0,1-(z-root)/.411)**2*f*.149)
    t0,t1=root+.422,tip-.199
    for lo,hi,v,mat in ((root,t0,1,BOTTOM),(t0,t1,.719,TOP),(t1,tip,1,TOP)):
        strip('Rudder',[[rp(z,t,j) for j,ts in ((1,[.006,v]),(-1,[v,.006])) for t in ts]
                       for z in span(lo,hi,25)],mat,'vstab','rudder',True,True)
    p,q=[rp(z,.746,0) for z in (t0+.012,t1-.012)]
    signed('tab',q-p,p,24 if SIX else 43,-22 if SIX else -39,'yaw_trim','vstab','rudder')
    strip('Yaw tab',[[rp(z,t,j) for j,ts in ((1,[.74,1]),(-1,[1,.74])) for t in ts]
                       for z in span(t0+.012,t1-.012,18)],'trim','vstab','tab',True,True)
    rod('Tab spindle',p,q,.007,'steel','vstab','tab')
    for side,_ in SIDES:
        for r,m in ((.12,BOTTOM),(.178,LINE),(.196,BOTTOM)):
            patch('Tail flash',lambda u,t,h:fp(t-u*.125,u,side)+Vector((0,side*.004,0)),
                  .123,.889,tip-r-.017,tip-r,m,'vstab',ns=31,nt=4)
    strip('Top fairing',[[P(pivot(z)-.038+f*(L-.068-pivot(z)+.038),y*(.032-.022*f),z)
                for y,ts in ((1,[0,1]),(-1,[1,0])) for f in ts] for z in span(tip+.017,z0,12)],
                TOP,'vstab',closed=True,caps=True)
    oval('Beacon',P(L-.189,0,z0-.069),(.036,.027,.029),'red','vstab')

def engine(side,tag):
    def local(t,y=0,z=0):return P(PROP+t,side*Y+y,Z+z)
    p=local(0)
    k='prop_'+tag
    # Both MTV-6-R propellers turn in the same direction.
    spin(k,p,(1,0,0),268,'engine')
    strip('Spinner',[[local(x,r*cos(t),r*sin(t)) for t in span(0,tau,52)[:-1]]
             for x,r in c.sampled([(-.337,.008),(-.297,.037),(-.183,.106),(-.065,.153),
             (.043,.176),(.105,.177)],.013)],'steel' if not SIX else 'midnight','engine',k,True,True)
    rod('Prop drive',local(.086),local(.359),.054,'steel','engine',k,28)
    for i in range(3):
        a=pi*.5+tau*i/3
        ax=Vector((0,cos(a),sin(a)))
        name=k+'_'+str(i)
        joint(name,p,ax,rad(69 if SIX else 67),'pitch','engine',k)
        rod('Pitch collar',p+ax*.145,p+ax*.213,.034,'steel','engine',name,24)
        def blade(t):
            alpha=rad((11 if SIX else 13)+28*(max(0,.75-t)/.75)**1.32-7*(t-.75))
            w=(.032+.047*sin(t*pi*.84))*(1-.47*t**6)
            def pt(u):
                x=-w*(cos(u)*sin(alpha)-.133*sin(u)*cos(alpha))
                h=w*(cos(u)*cos(alpha)+.133*sin(u)*sin(alpha))+.062*t**4
                return local(x,cos(a)*t*PR-sin(a)*h,sin(a)*t*PR+cos(a)*h)
            return [pt(t) for t in span(0,tau,20)[:-1]]
        for lo,hi,m in ((.204,.899,'graphite'),(.899,.922,'ivory'),(.922,.952,'ink'),(.952,.996,'ivory')):
            strip('MT blade',[blade(t) for t in span(lo,hi,26 if lo<.21 else 4)],m,'engine',name,True,True)
    # Sculpted diesel cowling: chin radiator inlet, twin upper air intakes,
    # swelling cam cover followed by a pinched aft fairing over the spar.
    if SIX:
        rows=[(.132,.214,.196,-.018),(.198,.33,.286,-.032),(.312,.372,.394,-.078),(.487,.395,.45,-.117),
              (.787,.376,.445,-.136),(.891,.362,.387,-.112),(1.116,.321,.264,-.015),
              (1.526,.302,.242,-.033),(1.965,.271,.139,-.016),(2.411,.22,.081,-.057),(2.726,.161,.046,-.121)]
    else:
        rows=[(.13,.219,.198,-.014),(.212,.321,.293,-.037),(.294,.364,.385,-.073),(.41,.388,.421,-.091),
              (.773,.364,.438,-.115),(.842,.349,.387,-.092),(1.102,.311,.257,-.022),
              (1.434,.306,.233,-.051),(1.989,.253,.132,-.039),(2.355,.238,.085,-.077),(2.644,.193,.041,-.142)]
    @lru_cache(None)
    def section(s):return c.profile(rows,s)
    def cow(s,t,h=0):
        w,r,z=section(s)
        return local(s,(w+h)*sp(sin(t),.83),z+(r+h)*sp(cos(t),.83))
    def cover(label,a,b,v0,v1,m,key=None,n=14):
        strip(label,[[cow(s,t,h) for sign,h in [(1,0),(-1,-.012)] for t in span(v0,v1,20)[::sign]]
                 for s in span(a,b,n)],m,'engine',key,True,True)
    # Four quadrants of the bowl are rings with cutouts. The two lower
    # halves feed a single broad intake below the gearbox.
    for sign in (1,-1):
        for chin in (False,True):
            angles=span(pi*.5,pi,48) if chin else span(0,pi*.5,48)
            outer=[cow(.327,t*sign) for t in angles]
            outer+=[local(.142,.087*sin(t)*sign,.087*cos(t)) for t in reversed(angles)]
            def opening(v,scale,length):
                u=(v.y-side*Y)*sign
                h=v.z-Z
                if chin:center,width,z,r=.104,.104,-.331,.079
                else:center,width,z,r=.257,.063,.091,.097
                u-=center
                h-=z
                factor=scale/max(1.e-6,(abs(u/width)**4+abs(h/r)**4)**.25)
                return local((.264 if chin else .156)+length+.234*factor*u,sign*(center+factor*u),z+factor*h)
            def bow(v,t):
                q=opening(v,1,0).lerp(v,t)
                q.x+=.027*sin(pi*t)
                return q
            tone=BOTTOM if chin else TOP
            strip('Intake scoop',[[bow(v,t) for v in outer] for t in span(0,1,13)],tone,'engine',closed=True)
            strip('Inlet lip',[[opening(v,r,x) for v in outer] for r,x in
                               [(1,0),(.953,.004),(.927,.024)]],'trim','engine',closed=True)
            strip('Air duct',[[opening(v,r,x) for v in outer] for r,x in
                               [(.927,.024),(.894,.056),(.859,.189)]],'bay','engine',closed=True,caps=False)
            strip('Core screen',[[opening(v,r,.19) for v in outer] for r in [.86,.4,.01]],
                               'gasket','engine',closed=True,caps=True)
    stop=.898 if SIX else .857
    key='bonnet_'+tag
    slide(key,'engine_access','engine',(0,0,.564))
    cover('Removable cowling',.336,stop,-1.304,1.304,TOP,key,24)
    for sign in (1,-1):
        cover('Side seam',.327,stop+.01,sign*1.341,sign*1.411,LINE)
        cover('Chin',.327,stop+.01,sign*1.411,sign*pi,BOTTOM)
        cover('Engine rail',.327,stop+.01,sign*1.341,sign*1.317,'trim')
        for i in (.384,.514,.657,.797):
            rod('Camlock',cow(i,sign*1.207),cow(i,sign*1.207,.008),.007,'steel','engine',key)
        for i in (.509,.629):
            patch('Cooling slit',cow,i,i+.072,sign*1.608,sign*1.806,'ink','engine',off=.004,nt=6)
    strip('Bowl band',[[cow(s,t) for t in span(-1.35,1.35,45)]
                       for s in (.327,.333)],TOP,'engine')
    stop2=rows[-1][0]
    for lo,hi,tone in [(-pi,-1.41,BOTTOM),(-1.41,-1.34,LINE),(-1.34,1.34,TOP),
                       (1.34,1.41,LINE),(1.41,pi,BOTTOM)]:
        strip('Aft nacelle',[[cow(s,t) for t in span(lo,hi,28)]
                     for s in span(stop+.01,stop2,58)],tone,'engine')
    for x,m in ((stop+.01,'bay'),(stop2,TOP)):
        strip('Firewall',[[cow(x,t,h) for t in span(0,tau,45)[:-1]] for h in (0,-.016)],m,'engine',closed=True,caps=True)
    for x in [1.006,1.077,1.148]:
        patch('Extractor',cow,x,x+.044,-.456,.456,'gasket','engine',off=.003,nt=14)
    for x in [1.963,2.038]:
        patch('Fuel trim',cow,x,x+.035,-.739,.739,LINE,'engine',off=.003)
    cap=cow(1.634,.825*side)
    rod('Fuel filler',cap-Vector((0,0,.01)),cap+Vector((0,0,.014)),.047,'steel','engine',n=26)
    # AE300/330: inline four, reduction drive, rail, manifold and turbo.
    rod('Reduction gear',local(.288),local(.465),.166,'trim','engine',n=32)
    rod('Crankcase',local(.408,0,-.048),local(.917,0,-.048),.148,'steel','engine',n=36)
    for i in range(4):
        x=.461+i*.104
        rod('Barrel liner',local(x,0,-.046),local(x,0,.147),.059,'trim','engine',n=22)
        rod('Injector',local(x,0,.157),local(x,.004,.201),.019,'steel','engine')
        tube('Injector line',[local(x,.004,.197),local(x,-.052,.224),local(x,-.12,.142)],.007,'steel','engine')
        tube('Exhaust header',[local(x,.042,.031),local(x,.16,.061),local(.742,.197,-.046)],.023,'bronze','engine')
    rod('Head',local(.422,0,.127),local(.832,0,.127),.068,'graphite','engine',n=28)
    rod('Rail',local(.403,-.119,.143),local(.787,-.12,.145),.016,'gold','engine')
    rod('Turbo',local(.742,.176,-.047),local(.742,.277,-.047),.084,'steel','engine',n=28)
    tube('Charge air',[local(.742,.269,-.047),local(.495,.235,-.113),local(.485,-.207,-.143),local(.763,-.156,.012)],.029,'azure','engine')
    rod('Stack',local(.767,.201,-.103),local(1.013,.235,-.473),.043,'bronze','engine',n=24)
    rod('Exhaust mouth',local(1.01,.235,-.468),local(1.018,.236,-.48),.036,'gasket','engine',n=22)

LABELS={
'gear':('起落架','Landing gear','降着装置'),'wheels':('機輪','Wheels','車輪'),
'steer':('前輪轉向','Steering','前輪操向'),
'canopy':('前掀座艙罩','Tip-up canopy','前開きキャノピー'),
'crew_door':('左前鷗翼門','Left front door','左前ガルウィングドア'),
'service_door':('右前鷗翼門','Right front door','右前ガルウィングドア'),
'cabin_doors':('左後客艙門','Rear passenger door','左後部ドア'),
'cargo_fwd':('左機鼻行李艙','Left nose locker','左機首荷物室'),
'nose_hatch':('右機鼻行李艙','Right nose locker','右機首荷物室'),
'flaps':('襟翼','Flaps','フラップ'),'ailerons':('副翼','Ailerons','補助翼'),
'elevators':('升降舵','Elevator','昇降舵'),'rudder':('方向舵','Rudder','方向舵'),
'trim':('俯仰配平','Pitch trim','ピッチトリム'),'yaw_trim':('方向舵配平','Rudder trim','ラダートリム'),
'engine_access':('拆卸上整流罩','Remove engine covers','エンジン上部カウル取外し'),
'pitch':('槳距至順槳','Pitch to feather','プロペラピッチ・フェザー')}

def build():
    reset(L,'white')
    for k,rgb in dict(garnet=(.534,.032,.024),anthracite=(.295,.361,.42),midnight=(.014,.028,.062),
                       graphite=(.091,.105,.124),ivory=(.943,.926,.864),steel=(.436,.504,.552),
                       control=(.803,.866,.928),rubber=(.019,.023,.027),trim=(.211,.235,.255),
                       azure=(.034,.433,.691),lamp=(.971,.986,.944),bronze=(.308,.182,.11),
                       gasket=(.008,.012,.016),acrylic=(.016,.054,.11),bay=(.04,.043,.059),
                       leather=(.168,.131,.108) if SIX else (.769,.69,.575),display=(.022,.299,.391)).items():
        d.M[k]=c.material(k,rgb,.59 if k=='steel' else .19)
    glass=d.M['acrylic']
    glass.diffuse_color[3]=.69
    glass.surface_render_method='BLENDED'
    glass.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.69
    save=d.X
    try:
        d.X=X
        for side,tag in SIDES:
            shell(side)
            wing(side,tag)
            engine(side,tag)
        cabin()
        tail()
        nosegear()
    finally:d.X=save
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    options=dict(batch=312,revision=3,wheelRadius=TYRE*12/L,wheelCycleTurns=5,engines=2,
              propellerBlades=3,takeoffFlaps=20/42,viewExtent=round(6.1*B/L,3),fixedGear=False,tailwheel=False,concept=False)
    anchors=dict(cockpit=P(PILLAR-.237,.471,1.794),windshield=P(SCREEN+.284,.28,1.794),
             fuselage=P(REAR+.375,.416,1.359),gear=P(MAIN,1.475,TYRE),engine=P(PROP+.36,Y+.18,Z),
             wing=P(WING+.55,4.736,1.38),wingtip=P(WING+.655,B/2-.09,1.66),
             vstab=P(L-.827,.064,H-.411),hstab=P(L-.428,1.121,H-.072))
    controls=[(k,tr(*v),-1 if k in ('ailerons','elevators','rudder','trim','yaw_trim','steer') else 0)
              for k,v in LABELS.items() if any(r['channel']==k for r in d.RIG.values())]
    d.export_model(MODEL,MODEL,'SKY ARCHIVE / Diamond '+('DA62' if SIX else 'DA42-VI')+' / DAI, AFM section 1.7, EASA',
                   controls,anchors,animate,takeoff=options)
if __name__=='__main__':build()
