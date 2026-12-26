"""Aircraft Industries L 410 NG, dimensions in metres, fuselage stations aft of nose.
Reference axes and photo stations from the Aircraft Industries NG catalogue pp 1-10.
Door sequence follows L-410 family AFM §7. Travel stops are illustrative.
"""
from functools import lru_cache
from airframe_parts import *
from transport_parts import animate, braked_wheel, propeller

L=15.10
def X(s):return L/2-s
def P(s,y,z):return Vector((X(s),y,z))
SIDES=[(1,'L'),(-1,'R')]
# station, half-beam, keel, crown, exponent of the rounded rectangular section
LOFT=[
 (0,.008,1.294,1.31,2),(.024,.159,1.22,1.40,2),(.092,.298,1.15,1.49,2),
 (.25,.458,1.068,1.59,2),(.43,.53,1.01,1.672,2.08),(.89,.665,.933,1.833,2.19),
 (1.56,.796,.853,1.98,2.34),(2.01,.866,.81,2.041,2.43),(2.33,.918,.795,2.093,2.63),
 (2.397,.93,.792,2.141,2.68),(2.6,.962,.788,2.334,2.76),(2.94,.994,.785,2.64,2.75),
 (3.19,1.011,.781,2.786,2.56),(3.56,1.027,.78,2.863,2.45),
 (4.1,1.035,.78,2.88,2.4),(8.44,1.035,.78,2.88,2.4),
 (9.05,1.031,.819,2.887,2.37),(9.8,.978,.908,2.878,2.31),
 (10.73,.834,1.079,2.841,2.15),(11.96,.624,1.394,2.77,2.07),
 (12.69,.492,1.61,2.694,2.04),(13.48,.328,1.915,2.615,2.04),
 (13.74,.241,2.075,2.583,2),(13.86,.12,2.202,2.525,2),(13.91,.012,2.34,2.397,2)]
@lru_cache(maxsize=None)
def ring(s):return c.profile(LOFT,s)
def width(s,z):
    w,k,t,n=ring(s)
    return w*max(0,1-abs((2*z-k-t)/(t-k))**n)**(1/n)
def sidewall(s,z,side,h=0):return P(s,side*(width(s,z)+h),z)
def lower(s,y):
    w,k,t,n=ring(s)
    return k+.5*(t-k)*(1-max(0,1-abs(y/w)**n)**(1/n))
def stations(a,b,ds=.095):
    return sorted(set(span(a,b,math.ceil((b-a)/ds))+[s for s,*_ in LOFT if a<s<b]))
def cosine(a,b,n=18):
    return [a+(b-a)*(.5-.5*cos(t)) for t in span(0,pi,n)]
N0,N1=1.36,3.35
M0,M1=6.11,7.09
NW=.292
# Missing bands in the shell are real openings. Landing gear wells and doors
# get their own wall returns. No opaque inner skin across a moving panel.
def main_shell(side):
    apertures=([(7.66,8.10,.97,2.457),(8.10,8.91,.97,2.457)] if side>0 else
               [(3.287,3.984,1.019,2.087)])
    breaks=sorted(set([0,N0,N1,M0,M1,13.91]+[x for a,b,*_ in apertures for x in (a,b)]))
    for a,b in zip(breaks,breaks[1:]):
        cuts=next(((l,h) for f,r,l,h in apertures if f<=a and b<=r),None)
        def bounds(s):
            w,k,t,n=ring(s)
            if N0<=a<N1:k=lower(s,NW)
            if M0<=a<M1:k=1.235
            return (k,*cuts,t) if cuts else (k,t)
        for j in range(0,len(bounds(a)),2):
            rows=[]
            for s in stations(a,b):
                k,t=bounds(s)[j:j+2]
                rows.append([sidewall(s,z,side) for z in cosine(k,t,42 if not cuts else 19)])
            strip('Pressure shell',rows,'white','fuselage')
    for s in (0,13.91):
        _,k,t,_=ring(s)
        strip('End plug',[[P(s,0,z),sidewall(s,z,side)] for z in cosine(k,t,28)],'white','fuselage')
    for a,b,h,top in apertures:
        crew=side<0
        narrow=not crew and b<=8.10
        key='crew_door' if crew else 'cargo_leaf' if narrow else 'cabin'
        pivot=sidewall((a+b)/2,h if crew else top,side,.046)
        joint(key,pivot,(1,0,0),rad(109 if crew else 87),
              'crew_door' if crew else 'cabin_doors','fuselage',
              motion=None if crew else [(0,0),(.35,0),(1,1)] if narrow else [(0,0),(.65,1),(1,1)])
        def wall(s,z,o=0):return sidewall(s,z,side,o)
        for s in (a,b):
            strip('Door frame',[[wall(s,z),wall(s,z,-.064)] for z in span(h,top,26)],'trim','fuselage')
        for z in (h,top):
            strip('Door lintel',[[wall(s,z),wall(s,z,-.1)] for s in span(a,b,12)],'trim','fuselage')
        def door(s):
            levels=span(h+.009,top-.009,23)
            return [wall(s,z,-.001) for z in levels]+[wall(s,z,-.037) for z in levels[::-1]]
        strip('Door skin '+key,[door(s) for s in span(a+.009,b-.009,14)],'white','fuselage',key,True,True)
        if not narrow:
            s=(a+b)/2
            rod('Latch base',wall(s-.08,1.435,.006),wall(s+.08,1.435,.006),.022,'steel','fuselage',key)
            rod('Latch lever',wall(s-.065,1.445,.033),wall(s+.037,1.445,.033),.014,'ink','fuselage',key)
        if crew:
            for z in (1.29,1.59,1.89):
                rod('Crew entry tread',wall(a+.091,z,-.106),wall(b-.091,z,-.106),.039,'steel','fuselage',key)
                for s in (a+.115,b-.115):
                    rod('Step bracket',wall(s,z,-.031),wall(s,z,-.117),.015,'steel','fuselage',key)
    # The port entry carries its own rear window and seal.
    for s in ([4.73,5.18,5.68,6.19,6.715,7.24,8.5] if side>0 else [4.73,5.18,5.68,6.19,6.715,7.24,7.76,8.28,8.8]):
        key='cabin' if s==8.5 else None
        pane('Cabin glazing',lambda x,z,h:sidewall(x,z,side,h if h>=0 else h-.037),
             [(s-.166,1.808),(s+.166,1.808),(s+.166,2.19),(s-.166,2.19)],
             'fuselage',key,color='smoke',radius=.39)
    if side>0:
        glass=6.715
        for z in (1.514,2.295):
            tube('Exit marking',[sidewall(s,z,side,.008) for s in span(glass-.265,glass+.265,8)],.008,'red','fuselage')
        for s in (glass-.265,glass+.265):
            tube('Exit marking',[sidewall(s,z,side,.01) for z in span(1.514,2.295,16)],.008,'red','fuselage')
    for a,b in ((.485,3.21),(4.08,5.52),(7.71 if side<0 else 8.96,13.48)):
        for delta,mat,wt in [(0,'paint',.027),(.063,'ink',.01)]:
            def line(s,t,o):
                z=1.38+.19*min(1,max(0,s/3.15))+.62*max(0,(s-8.93)/4.55)**1.73+delta+t
                return sidewall(s,z,side,.009)
            patch('Twin coach line',line,a,b,-wt,wt,mat,'fuselage',ns=40,nt=2)
    for s in (2.19,11.83):
        tube('Panel joint',[sidewall(s,z,side,.001) for z in cosine(.987 if s<N1 else ring(s)[1],ring(s)[2],50)],.005,'trim','fuselage')

def interior():
    # A stepped floor covers the undercarriage carry-through and drops at
    # the entry sill. The aisle remains open between the rear door leaves.
    for a,b,z in [(2.3,3.27,1.448),(3.27,5.81,.992),(5.81,7.22,1.30),(7.22,9.64,.974)]:
        strip('Cabin floor',[[sidewall(s,z,side,-.008) for side in (-1,1)] for s in stations(a,b)],'ink','fuselage')
    for s in (4.084,9.53):
        strip('Lined partition',[[sidewall(s,z,side,-.015) for side in (-1,1)] for z in span(1.005,2.82,20)],'trim','fuselage')
    for s in (4.46,5.22,5.98,6.74,7.50,8.27,9.04):
        for y in ([-.7,-.211] if s>7.5 else [-.7,-.211,.687]):
            oval('Seat base',P(s,y,1.405),(.262,.22,.072),'smoke','fuselage')
            oval('Headrest',P(s+.187,y,1.69),(.078,.221,.334),'navy','fuselage')
            rod('Seat leg',P(s,y,1.37),P(s,y,1.30 if 5.81<s<7.22 else 1.014),.04,'steel','fuselage')

def flight_deck(side):
    # Stations on the inclined canopy. A tangential offset can't be used
    # across the centre mullion, where the hull is nearly horizontal.
    def top(s,y,h):
        w,k,t,n=ring(s)
        return P(s,side*y,t-lower(s,y)+k+h)
    pane('Windshield',top,[(2.531,.065),(2.705,.630),(3.117,.557),(2.933,.076)],
         'windshield',radius=.056,off=.028)
    pane('Corner pane',top,[(2.724,.698),(2.891,.88),(3.194,.818),(3.118,.631)],
         'windshield',radius=.055,off=.028)
    pane('Sliding window',lambda x,z,h:sidewall(x,z,side,h),
         [(2.968,2.158),(3.793,2.185),(3.764,2.545),(3.274,2.545),(3.047,2.411)],
         'windshield',radius=.102,off=.026)
    tube('Windscreen wiper',[top(s,y,.071) for s,y in [(2.46,.035),(2.634,.109),(2.859,.204)]],
         .012,'ink','windshield')
    rod('Wiper blade',top(2.567,.112,.082),top(3.094,.238,.082),.014,'ink','windshield')
    rod('Air data probe',P(2.04,.72*side,1.235),P(1.92,.971*side,1.205),.021,'steel','cockpit')
    rod('Pitot tip',P(1.92,.971*side,1.205),P(1.679,.971*side,1.205),.012,'steel','cockpit')
    oval('Navigator beacon',P(2.557,.946*side,1.59),(.069,.028,.025),'steel','cockpit')
    # Baggage service cover and two recessed grip plates on the extended nose.
    def side_skin(x,z,h=0):return sidewall(x,z,side,h)
    pane('Nose locker',side_skin,[(.932,1.064),(2.055,.985),(2.045,1.668),(1.169,1.605)],
         'cockpit',color='white',radius=.123,off=.019)
    for s in (1.38,1.855):
        rod('Recessed latch',side_skin(s,1.444,.024),side_skin(s+.071,1.449,.024),.024,'steel','cockpit')

def forward_bay(side,tag):
    # Doors split along the keel. The shock strut and steering fork fold
    # ahead of the attachment as a unit before the doors meet.
    # Close the forward and aft leaves again after extension. The small
    # strut doors remain parted. All three sections hinge near the sill.
    def outer(s,y,h=0):return P(s,side*y,lower(s,y)+h)
    for kind,lo,hi,rest in [('front',N0,2.461,0),('strut',2.461,2.724,.471),('aft',2.724,N1,0)]:
        key='nose_cover_'+kind+'_'+tag
        joint(key,P(2.20,side*.323,.856),(1,0,.067),rad(94*side),'gear','gear',
              motion=[(0,rest),(.102,1),(.8,1),(1,0)])
        strip('Nose leaf',[[outer(s,y,.003) for y in span(.0007,NW-.007,9)]+
              [outer(s,y,.006 if y>.254 else .016) for y in span(NW-.007,.0007,9)] for s in stations(lo+.002,hi-.002)],
              'white','gear',key,True,True)
        if side>0:
            strip('Keel seal',[[outer(s,y,.022) for y in span(-.008,.008,4)]
                  for s in stations(lo+.006,hi-.006)],'rubber','gear',key)
        for s in (lo+.04,hi-.04):
            rod('Leaf knuckle',outer(s,.233,.011),outer(s,.271,.012),.006,'steel','gear',key)
    strip('Nose cover jamb',[[outer(s,NW,.046),outer(s,NW-.046,.044),outer(s,NW-.049,.035)]
          for s in stations(N0,N1)],'trim','gear')
    strip('Steering well',[[outer(s,NW),P(s,side*NW,1.591),P(s,0,1.591)] for s in stations(N0,N1)],
          'bay','gear')
    for s in (N0,N1):
        strip('Nose well bulkhead',[[outer(s,y),P(s,side*y,1.591)] for y in span(0,NW,16)],'bay','gear')

def nose_gear():
    key='gear_N'
    pivot=P(2.575,0,1.093)
    wheel=P(2.93,0,.295)
    joint(key,pivot,(0,1,0),rad(-124),'gear','gear',motion=[(0,0),(.105,0),(.78,1),(1,1)])
    rod('Trunnion pin',P(2.575,-.294,1.093),P(2.575,.294,1.093),.029,'steel','gear')
    rod('Forward jack',pivot,P(2.593,0,.697),.068,'white','gear',key,24)
    rod('Oleo chrome',P(2.593,0,.721),P(2.603,0,.488),.045,'steel','gear',key,24)
    fork='steer_nose'
    joint(fork,P(2.603,0,.488),(0,0,1),rad(27),'steer','gear',key)
    rod('Trailing fork',P(2.599,-.148,.478),P(2.599,.148,.478),.039,'white','gear',fork)
    rod('Nose axle',P(2.93,-.155,.295),P(2.93,.155,.295),.042,'steel','gear',fork)
    for side,tag in SIDES:
        tube('Fork link',[P(s,.139*side,z) for s,z in [(2.599,.478),(2.543,.411),(2.93,.295)]],
             .039,'white','gear',fork)
        rod('Fork brace',P(2.599,.14*side,.478),P(2.883,.14*side,.292),.021,'steel','gear',fork)
    joint('wheel_N',wheel,(0,1,0),tau*5,'wheels','gear',fork)
    braked_wheel('Steering',wheel,'wheel_N',.295,.186)

# Lower pod cross section runs from the keel, out under the tyre and back to
# the top of the blister. The two curved covers are part of that contour.
BELLY=[(0,.774),(.205,.716),(.426,.641),(.696,.586),(.95,.59),
       (1.22,.657),(1.419,.717),(1.565,.786),(1.652,.865),(1.669,.942)]
def belly(y):return c.profile(BELLY,y)[0]
def sponson(side,tag):
    def skin(s,y,h=0):return P(s,side*y,belly(y)+h)
    # Fore and aft fairings are rounded boattails, the centre stays hollow.
    def profile(s,f):
        pts=[skin(s,y) for y in span(0,1.669,36)]
        pts.extend(P(s,side*y,z) for y,z in [(1.661,1.058),(1.621,1.135),(1.569,1.174),
             (1.401,1.20),(1.102,1.221),(.885,1.255),(.653,1.263),(0,1.267)])
        return [P(s,0,1.08).lerp(p,f) for p in pts]
    for a,b,tail in [(5.153,M0,False),(M1,7.616,True)]:
        rows=[]
        for t in span(0,pi/2,26):
            s=b-(b-a)*cos(t) if not tail else a+(b-a)*cos(t)
            rows.append(profile(s,max(.005,sin(t))))
        strip('Belly fillet',rows,'white','gear')
        strip('Wheel well end',[[P(s,0,1.009),v] for v in rows[-1]],'bay','gear')
    strip('Pod crown',[profile(s,1)[36:] for s in span(M0,M1,12)],'white','gear')
    strip('Blister hinge return',[[P(s,side*y,z) for y,z in
          [(1.664,1.006),(1.651,.990),(1.642,.921),(1.628,.864)]]
          for s in span(M0,M1,9)],'trim','gear')
    strip('Centre web',[[skin(s,y) for y in span(0,.375,12)] for s in span(M0,M1,8)],'white','gear')
    for label,start,end,pivot,deg in [('inner',.376,.949,.376,-81),('outer',.951,1.663,1.669,166)]:
        key='blister_'+label+'_'+tag
        joint(key,skin(6.6,pivot),(1,0,0),rad(deg*side),'gear','gear',
              motion=[(0,0 if label=='inner' else 1),(.061,1),(.823,1),(1,0)])
        strip('Wheel cover '+label,[[skin(s,y) for y in span(start,end,22)]+[
            skin(s,y,.011) for y in span(end,start,22)] for s in span(M0+.002,M1-.002,9)],
            'white','gear',key,True,True)
    strip('Lapped rubber seal',[[skin(s,y,.021) for y in span(.922,.971,5)]
          for s in span(M0+.006,M1-.006,8)],'rubber','gear','blister_outer_'+tag)
    key='gear_'+tag
    pivot=P(6.6,1.493*side,1.047)
    centre=P(6.6,1.825*side,.378)
    joint(key,pivot,(1,0,0),rad(-108*side),'gear','gear',motion=[(0,0),(.066,0),(.815,1),(1,1)])
    rod('Trunnion pin',P(M0-.026,1.493*side,1.047),P(M1+.026,1.493*side,1.047),.034,'steel','gear')
    rod('Main oleo',pivot,P(6.6,1.565*side,.715),.073,'white','gear',key,24)
    rod('Chromed piston',P(6.6,1.565*side,.718),P(6.6,1.617*side,.396),.048,'steel','gear',key,20)
    rod('Axle sleeve',P(6.6,1.612*side,.378),P(6.6,1.825*side,.378),.064,'white','gear',key,20)
    for f in (-1,1):
        rod('Swing brace',P(6.6+.248*f,1.493*side,1.047),P(6.6,1.62*side,.38),.027,'white','gear',key)
    tube('Torque link',[P(s,side*y,z) for s,y,z in [(6.6,1.56,.737),(6.785,1.565,.627),(6.60,1.61,.485)]],
         .015,'steel','gear',key)
    tube('Brake hose',[P(s,y*side,h) for s,y,h in [(6.54,1.48,.894),(6.535,1.542,.74),(6.49,1.555,.593),(6.572,1.634,.448),(6.64,1.69,.411)]],.011,'ink','gear',key)
    rod('Torque bush',P(6.785,side*1.529,.627),P(6.785,side*1.601,.627),.023,'white','gear',key)
    key2='wheel_'+tag
    joint(key2,centre,(0,1,0),5*tau,'wheels','gear',key)
    braked_wheel('Main '+tag,centre,key2,.378,.244)

def wing(side,tag):
    def le(y):return 5.394+.063*max(0,y-2.8)
    def te(y):return 8.693-.203*max(0,y-2.8)
    def z(y):return 2.981+.016*y
    w=d.Surface(le,te,z,lambda y:.134-.002*y,(0,1,0),(0,0,1),side)
    w.solid('Centre section',[0,.84,1.03],0,1,'white','wing',nf=26)
    w.solid('Inboard nose',[1.03,2.8,3.12],0,.705,'white','wing',nf=26)
    w.solid('Nose boot',[3.12,6,9.56],0,.094,'ink','wing',nf=17)
    w.spoiler_box('Wing spar '+tag,[3.12,5.99,6.18,9.56],.094,.705,'white',[(3.27,5.917)],.504,.673)
    w.spoiler('spoiler_'+tag+'0',3.307,5.88,.515,.657,55)
    for i,(a,b) in enumerate(((1.073,2.778),(2.819,6.035))):
        key='flap_'+tag+str(i)
        p,q=[w.point(y,.724,0,-.201) for y in (a,b)]
        joint(key,p,q-p,rad(26),'flaps','wing',probe=w.point(a,.94),want=(0,0,-1))
        w.solid('Fowler fore element',[a,b],.721,.836,'control','wing',key,nf=14)
        p,q=[w.point(y,.859,0,-.087) for y in (a,b)]
        sub='flap_aft_'+tag+str(i)
        joint(sub,p,q-p,rad(16),'flaps','wing',key,probe=w.point(a,.99),want=(0,0,-1))
        w.solid('Fowler aft element',[a,b],.851,1,'control','wing',sub,nf=12)
        for y in (a+.125,b-.125):
            o=w.point(y,.72,0,-.205)
            tip=w.point(y,.813,0,-.129)
            rod('Track link',o,tip,.022,'steel','wing',key)
            rod('Carriage leg',tip,w.point(y,.81,0,-.014),.016,'steel','wing',key)
            oval('Track shroud aft',w.point(y,.78,0,-.171),(.17,.043,.055),'white','wing',key)
            oval('Track shroud nose',w.point(y,.626,0,-.186),(.15,.048,.068),'white','wing')
    w.hinged('aileron_'+tag,6.084,9.51,.727,rad(22),'ailerons','wing','control',(0,0,side))
    # Roll-control tab forward of the outboard aileron, independent of spoilers.
    w.skin_panel('Inspection plate',8.13,9.17,.47,.646,1,'control','wing',None,.004)
    w.solid('Tip fairing',[9.56,9.648],0,1,'red','wingtip',nf=18)
    # Taper to a rounded cap rather than fitting the predecessor's tip tanks.
    foil('Tip lens',[(P(6.11,side*9.648,z(9.648)),1.468),(P(6.152,side*9.705,z(9.672)),1.24),
                    (P(6.185,side*9.732,z(9.7)),.88),(P(6.24,side*9.74,z(9.74)),.284)],
         (-1,0,0),(0,0,1),'white','wingtip',tc=.108)
    oval('Position light',P(5.912,side*9.696,z(9.65)),(.152,.034,.054),
         'red' if side>0 else 'green','wingtip')

def tail():
    # The fin grows out of a dorsal fillet. A raked rudder, not a tail
    # cone, defines the aft datum of 15.10 m.
    h=d.Surface(lambda z:11.21+.83*(z-2.535)+.102*max(0,(z-5.73)/.24)**2,
                lambda z:13.803+1.297*(z-2.535)/3.435,
                lambda z:0,lambda z:.105,(0,0,1),(0,1,0))
    h.solid('Dorsal spine',[2.5,3.148,4.78,5.63,5.726],0,.702,'white','vstab',nf=21)
    h.solid('Fixed fin heel',[2.53,2.739],.702,1,'white','vstab',nf=9)
    h.hinged('rudder',2.759,5.713,.727,rad(26),'rudder','vstab','control',(0,1,0))
    h.solid('Fin cap',span(5.735,5.97,12),0,1,'paint','vstab',nf=20)
    foil('Fin fillet',[(P(10.85,0,2.778),2.973),(P(11.6,0,2.953),2.001),(P(11.928,0,3.146),1.153)],
           (-1,0,0),(0,1,0),'white','vstab',tc=.057)
    for side,tag in SIDES:
        w=d.Surface(lambda y:11.761+.13*y,lambda y:13.56-.15*y,lambda y:3.216+.132*y,
            lambda y:.111,(0,1,0),(0,0,1),side)
        w.solid('Stabilizer nose',[0,1.46,3.31],0,.132,'ink','hstab',nf=14)
        w.solid('Stabilizer spar',[0,1.46,3.31],.132,.63,'white','hstab',nf=14)
        from pitch_trim import tab_joint
        k='elevator_'+tag
        trim='trim_'+tag
        p=w.point(.287,.654)
        joint(k,p,w.point(3.275,.654)-p,side*rad(24),'elevators','hstab')
        a,b=.597,2.178
        w.solid('Elevator front',[.287,a,b,3.275],.654,.877,'control','hstab',k)
        for left,right in ((.287,a-.012),(b+.012,3.275)):
            w.solid('Elevator edge',[left,right],.877,1,'control','hstab',k)
        tab_joint(trim,w.point(a,.889),w.point(b,.889),k,16,13)
        w.solid('Elevator trim tab',[a,b],.889,1,'white','hstab',trim)
        rod('Trim hinge',w.point(a,.884),w.point(b,.884),.004,'steel','hstab',trim)
        w.solid('Stabilizer cap',[3.31,3.375],0,1,'red','hstab',nf=16)
        foil('Ventral strake',[(P(11.63,.258*side,1.58),1.95),(P(11.56,.333*side,1.304),1.665),
                (P(11.52,.35*side,1.227),1.183)],(-1,0,0),(0,1,0),'white','vstab',tc=.033)
    rod('Fin beacon',P(14.51,0,5.942),P(14.679,0,5.944),.020,'red','vstab')

def engine(side,tag):
    # NG H85 nacelle. Drop the belly intake below the propeller shaft,
    # transition the top line into the wing, and leave the service cut-out open.
    y=2.41*side
    z=2.539
    propeller(P,4.16,y,z,5,tag,1,1.15,.443)
    nose=[(4.268,.185,2.335,2.736),(4.34,.267,2.212,2.792),(4.481,.34,2.106,2.829),
         (4.73,.384,2.078,2.854),(5.226,.422,2.086,2.9),(5.476,.438,2.121,3.018),
         (5.739,.461,2.163,3.109),(6.16,.457,2.213,3.188),(6.675,.403,2.346,3.169),
         (7.113,.245,2.604,3.1),(7.449,.079,2.864,3.008)]
    def skin(s,t,r=0):
        w,low,high=c.profile(nose,s)
        return P(s,y+side*(w+r)*sin(t),(low+high)*.5+((high-low)*.5+r)*cos(t))
    key='cowling_'+tag
    a,b=4.634,5.334
    f,g=.261,2.297
    p=skin(a,f,.029)
    joint(key,p,skin(b,f,.029)-p,rad(-side*73),'engine_access','engine')
    for l,r in ((4.268,a),(b,7.449)):
        strip('Engine shell',[[skin(s,t) for t in span(0,tau,56)[:-1]] for s in stations(l,r,.049)],'white','engine',closed=True)
    patch('Engine keel',skin,a,b,g,tau+f,'white','engine',ns=12,nt=42)
    strip('Service bonnet',[[skin(s,t,.001) for t in span(f+.017,g-.017,26)]+
          [skin(s,t,-.011) for t in span(g-.017,f+.017,26)] for s in span(a+.008,b-.008,14)],
         'white','engine',key,True,True)
    for s in (4.268,a,b,7.449):
        strip('Engine baffle',[[skin(s,t),skin(s,t+pi)] for t in span(0,pi,28)],'ink','engine')
    rod('Accessory case',P(4.296,y,z),P(5.76,y,z),.203,'steel','engine',None,32)
    for s,r in ((4.722,.249),(4.92,.236),(5.104,.26),(5.262,.222)):
        rod('Turbine flange',P(s,y,z),P(s+.05,y,z),r,'trim','engine',None,32)
    for i in range(3):
        tube('Fuel line',[P(s,y+side*(.258+.019*sin(7*s)),z+.088*(i-1)) for s in span(a,b,13)],
             .011,'gold' if i==1 else 'steel','engine')
    for s in (4.753,4.947,5.128):
        for t in span(0,tau,19)[:-1]:
            p=P(s,y+.242*sin(t),z+.242*cos(t))
            rod('Flange stud',p,p+Vector((.041,0,0)),.009,'ink','engine',None,6)
    for dz in (-.101,.119):
        p=P(4.982,y+.277*side,z+dz)
        rod('Service filter',p,p+Vector((-.219,0,0)),.043,'white','engine',None,16)
        rod('Filter nut',p,p+Vector((.019,0,0)),.023,'trim','engine',None,6)
        tube('Oil feed',[p,P(4.86,y+.29*side,z+dz),P(4.77,y+.259*side,z+.144)],.011,'ink','engine')
    rod('Drive shaft',P(4.171,y,z),P(4.39,y,z),.125,'trim','engine',None,32)
    # A rolled, flattened D-shaped intake lip and a recessed ramp.
    def duct(s,r):
        return [P(s,y+r*.251*math.copysign(abs(cos(t))**.76,cos(t)),
             2.231+r*(.106 if sin(t)>0 else .16)*math.copysign(abs(sin(t))**.77,sin(t))) for t in span(0,tau,40)[:-1]]
    strip('Intake lip',[duct(s,r) for s,r in [(4.54,1.19),(4.32,1.109),(4.293,1.03),
          (4.291,.957),(4.298,.917)]],'steel','engine',closed=True)
    strip('Intake throat',[duct(s,r) for s,r in [(4.298,.917),(4.339,.881),(4.349,.01)]],
          'dark','engine',closed=True)
    for sign in (1,-1):
        a0=P(5.535,y+sign*.334,2.537)
        b0=P(5.95,y+sign*.593,2.477)
        rod('Exhaust',a0,b0,.109,'steel','engine',None,32)
        rod('Exhaust throat',b0,b0+(b0-a0).normalized()*.007,.089,'ink','engine',None,32)
    oval('Oil cooler',P(4.79,y,2.065),(.251,.163,.104),'control','engine')

LABELS={
    'ailerons':('副翼','Ailerons','補助翼'),'flaps':('雙縫襟翼','Double-slotted flaps','二重隙間フラップ'),
    'elevators':('升降舵','Elevators','昇降舵'),'trim':('配平','Trim','トリム'),'rudder':('方向舵','Rudder','方向舵'),
    'spoilers':('地面擾流板','Ground spoilers','グラウンドスポイラー'),
    'gear':('起落架','Landing gear','降着装置'),'wheels':('機輪','Wheels','車輪'),
    'steer':('前輪轉向','Nose steering','前輪操向'),
    'cabin_doors':('後客門與貨門','Passenger and cargo doors','後部搭乗扉と貨物扉'),
    'crew_door':('機組員入口','Crew door','乗員ドア'),
    'reverse':('反槳','Reverse pitch','逆ピッチ'),'pitch':('槳距','Blade pitch','プロペラピッチ'),
    'engine_access':('引擎檢修蓋','Engine access','エンジンカウル')}

def build():
    reset(L,'blue')
    for mat,rgb in dict(navy=(.018,.093,.297),control=(.797,.863,.909),steel=(.446,.503,.56),
                trim=(.23,.29,.34),bay=(.091,.123,.169),actuator=(.284,.342,.269),rubber=(.021,.023,.027)).items():
        d.M[mat]=c.material(mat,rgb,.6 if mat=='steel' else .08)
    save=d.X
    try:
        d.X=X
        for side,tag in SIDES:
            main_shell(side)
            flight_deck(side)
            forward_bay(side,tag)
            sponson(side,tag)
            wing(side,tag)
            engine(side,tag)
        nose_gear()
        tail()
        interior()
    finally:d.X=save
    oval('Light recess',P(.354,0,1.057),(.172,.323,.092),'smoke','cockpit')
    for y in (-.19,0,.19):
        oval('Landing light',P(.249,y,1.047),(.078,.074,.062),'white','cockpit')
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    opts=dict(batch=312,revision=3,wheelRadius=.378*12/L,wheelCycleTurns=5,fixedGear=False,
        tailwheel=False,takeoffFlaps=18/42,betaProp=True,concept=False,engines=2,
        propellerBlades=5,viewExtent=round(6.1*19.48/L,3))
    anchors=dict(cockpit=P(1.982,.514,1.96),windshield=P(2.638,.385,2.331),
        fuselage=P(8.457,.912,2.083),engine=P(4.65,2.41,2.54),
        wingtip=P(6.11,9.67,3.14),wing=P(6.38,5.04,3.243),
        hstab=P(12.335,2.635,3.676),vstab=P(13.825,0,5.37),gear=P(6.60,1.826,.378))
    controls=[(k,tr(*names),-1 if k in ('ailerons','elevators','steer','rudder') else 0)
              for k,names in LABELS.items()]
    d.export_model('l410ng','l410ng','SKY ARCHIVE / L 410 NG / Aircraft Industries NG catalogue, illustrated rig',
                   controls,anchors,animate,takeoff=opts)

if __name__=='__main__':build()
