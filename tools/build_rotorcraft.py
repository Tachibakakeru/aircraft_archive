"""Rotorcraft, axis +X forward, +Y port, +Z up. Run with Blender -b -P ... -- h125."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from airframe_parts import *
from rotorcraft_specs import TYPES

ID=sys.argv[-1]
a=TYPES[ID]
D,H,R=a.envelope,a.height,a.diameter/2
reset(D,a.tint)
family=a.family
rob=family=='robin'
egg=family=='egg'
large=a.gear=='retract'
duct=a.tail_blades<0
T=a.tail_dia/2
W=a.width/2
M=a.mast
F=a.nose
E=a.cabin
X=lambda s: D/2-R+M-s
P=lambda s,y,z: Vector((X(s),y,z))
from rotorcraft_specs import OUTLINES
shape=OUTLINES[ID]
high_pylon=family in ('puma','hawk','super') or ID=='bell412'
A=M+D-R-(T+.20 if duct else T)
Z=H*shape.tip if duct else min(H*(.76 if high_pylon else shape.tip),H-T-.05)
hub=H-.115
mast=P(M,0,hub)
floor=H*(.168 if large else .139 if egg else .128)
roof=H*(.661 if large else .602 if rob else .65 if egg else .684)
if family=='huey': roof+=.036*H
radial=(roof-floor)*.5
equator=floor+radial
curve={'robin':.946,'egg':1.028,'huey':.756,'puma':.819,'hawk':.788,'med':.879,
       'dolphin':.924,'super':.876,'agusta':.94,'eco':.98}.get(family,.90)
bubble=rob or egg or ID in ('h130','aw09','bell505')
shoulder=E+(.57 if rob else .51 if egg else .87)*W
taper=E+W*(1.09 if rob else 1.31 if egg else 2.07)
nose_z=equator-shape.nose*radial
# Independent keel, shoulder and roof curves. The forward post climbs
# towards the mast, without shearing the nose-gear opening.
profile=[(0,.012,nose_z,.014)]
for n in range(1,19):
    t=n*pi/36
    f=1-cos(t)
    width=sin(t)**(.98 if bubble else 1.17 if large else 1.04)
    height=sin(t)**(1.28 if bubble else 1.55 if large else 1.44)
    low=nose_z-(nose_z-floor)*sin(t)**(.95+shape.chin)
    high=nose_z+(roof-nose_z)*height*(1-shape.rake*.47*(1-f)**1.32)
    high-=(.147 if rob or egg else .084 if bubble else .067)*radial*f**2
    low+=.11*radial*f*(1-f)
    profile.append((F*f,W*width*(1-.095*(1-f)),(high+low)/2,(high-low)/2))
drop=shape.fall
attachment=H*shape.root
profile.extend([(F+.36*(E-F),W*1.018,equator+.014*radial,radial*1.019),
                (E,W*(1-drop*.88),equator+(.12 if egg else .31*drop)*radial,radial*(1-drop)),
                (shoulder,W*(.447 if rob else .63 if egg else .77),
                 equator+radial*(.20 if rob else .268),radial*(.546 if rob else .607 if egg else .737)),
                (taper,W*(.093 if rob else .255),attachment,radial*(.115 if rob else .231)),
                (taper+.16*W,W*.067,attachment,radial*.066)])
def power(f):return math.copysign(abs(f)**curve,f)
def skin(side):
    def point(s,t,off=0):
        w,z,h=c.profile(profile,s)
        climb=max(0,sin(t))
        shear=shape.rake*W*climb**1.58*min(s/F,1)*max(0,1-(max(0,s-F)/(E-F))**.87)
        return P(s+shear,side*(w+off)*power(cos(t))*(1-.11*climb**2),z+(h+off)*power(sin(t)))
    return point

def rear_compartment(l,r,low,hi):
    inside=.094
    def cross(s,t):
        return [skin(i)(s,t,-inside) for i in (-1,1)]
    for t in (low,hi):
        strip('Compartment liner',[cross(s,t) for s in span(l,r,23)],'ink','cockpit')
    for s in (l,r):
        strip('Cabin divider',[cross(s,t) for t in span(low,hi,32)],'dark','cockpit')
    z=max(cross(s,low)[0].z for s in (l,r))+.025
    half=.434*W
    triple=ID=='r66'
    for side in ((1,0,-1) if triple else (1,-1)):
        y=half*(.831 if triple else .548)*side
        if ID=='r44cadet':
            # Two hatch lids over the lower baggage compartments.
            corners=[P(s,yy*side,z) for s,yy in [(l+.045,.005),(r-.045,.005),
                     (r-.045,half),(l+.045,half)]]
            d.extrude('Cargo deck',corners,(0,0,.031),'silver','cockpit')
            rod('Recessed handle',P(l+.14,y-.042,z+.021),P(l+.14,y+.042,z+.021),
                .012,'ink','cockpit')
            for u in (.081,.348):
                rod('Rub strip',P(l+.053,u*side,z+.019),P(r-.056,u*side,z+.019),
                    .006,'dark','cockpit')
        else:
            oval('Rear cushion',P(r-.309,y,z+.085),(.225,.123 if triple else .182,.082),'silver','cockpit')
            oval('Rear seat back',P(r-.143,y,z+.313),(.083,.123 if triple else .177,.258),'silver','cockpit')
            oval('Headrest',P(r-.14,y,z+.594),(.064,.108,.08),'ink','cockpit')
            rod('Harness',P(r-.258,y+.1*side,z+.173),P(r-.058,y-.093*side,z+.491),
                .017,'dark','cockpit')


def cabin(side):
    q=skin(side)
    tag='L' if side>0 else 'R'
    front=E if not a.windows else F+min(W*(1.47 if rob else 1.25),.56*(E-F))
    low=-.35 if large else -.74 if ID=='r22' else -.95 if bubble else -.83
    hi=.977 if bubble else .89
    doors=[(F,front,'crew_door')]
    if a.windows:
        jump=(E-front)/a.windows
        doors.append((front,front+min(a.windows,2)*jump,'cabin_doors'))
    if large:
        # Split the keel along the nose wheel opening, below the chin glass.
        l,r=F-.71*W,F-.14*W
        patch('Chin fairing',q,0,l,-pi/2,pi/2,'white','cockpit',ns=28,nt=40)
        patch('Chin fairing',q,l,r,-1.31,pi/2,'white','cockpit',ns=12,nt=40)
        patch('Chin fairing',q,r,F,-pi/2,pi/2,'white','cockpit',ns=6,nt=40)
        # Straight-sided recess: offsetting a curved belly inward used to
        # pinch the roof of the well into the last part of the tyre sweep.
        def recess(s,u,off=0):
            rim=q(s,-1.31)
            return P(s,rim.y*u,floor+.656*W)
        patch('Nose well',recess,l,r,0,1,'ink','gear')
        strip('Nose jamb',[[q(s,-1.31),recess(s,1)] for s in span(l,r,12)],'ink','gear')
        for s in (l,r):
            strip('Nose bulkhead',[[q(s,-pi/2+u*(pi/2-1.31)),recess(s,u)] for u in span(0,1,12)],'ink','gear')
    else:
        patch('Chin fairing',q,0,F,-pi/2,pi/2,'white','cockpit',ns=35,nt=40)
    patch('Aft shell',q,E,taper+.16*W,-pi/2,pi/2,'white','fuselage',ns=31,nt=40)
    for l,r in ((-pi/2,low),(hi,pi/2)):
        patch('Keel' if l<0 else 'Crown',q,F,E,l,r,'white','fuselage',ns=26)
    # Continuous compound windscreen from the centre frame to the raked post.
    def front_window(u,v,off):
        theta=pi*.5*u
        station=F*(.002+.966*(1-cos(theta)))
        lowline=(-.69 if bubble else -.29 if family in ('puma','hawk','huey') else -.158)
        bottom=lowline*(.62+.38*u)
        top=1.518-(.41 if bubble else .56)*u**2
        return q(station,bottom+(top-bottom)*v,off)
    pane('Windshield',front_window,[(.019,.01),(.015,.992),(.982,.969),(.989,.037)],
         'windshield',radius=.096 if bubble else .063,off=.027)
    if not bubble and (not large or family in ('puma','hawk')):
        pane('Chin glazing',q,[(.075*F,-1.29),(.088*F,-.37),(.92*F,-.34),(.81*F,-.902)],
             'cockpit',radius=.212,off=.022)
    elif bubble:
        pane('Lower vision',q,[(.07*F,-1.324),(.085*F,-.799),(.957*F,-.769),(.813*F,-1.095)],
             'cockpit',radius=.16,off=.021)
    if not large and not rob:
        pane('Overhead light',q,[(F+.02,hi+.066),(F+.018,1.384),(front-.14,1.32),(front-.047,hi+.057)],
             'cockpit',color='smoke',radius=.21,off=.014)
    for l,r,key in doors:
        j=key+tag
        if key=='crew_door' or rob or egg:
            joint(j,q(l,0,.055),(0,0,1),-side*rad(58),'cargo_aft' if ID=='r44cadet' and l!=F else key,'fuselage')
        else:
            # Two pivots imitate the plug-out and slide motion.
            slide(j,key,'fuselage',(-.73*(r-l),side*.41*W,0))
        if rob and key=='cabin_doors':
            # Do not leave a false back face behind the cargo / passenger
            # doors. The two jambs stay fixed when the doors swing away.
            if side>0: rear_compartment(l,r,low,hi)
        else:
            patch('Door recess',q,l,r,low,hi,'ink','fuselage',off=-.073)
        for s in (l,r):
            strip('Post',[[q(s,t,h) for h in (-.074,0)] for t in span(low,hi,24)],'silver','fuselage')
        for t in (low,hi):
            strip('Sill',[[q(s,t,h) for h in (-.074,0)] for s in span(l,r,12)],'silver','fuselage')
        for off,mat in ((.007,'white'),(-.007,'silver')):
            patch('Entry skin',q,l+.009,r-.009,low+.012,hi-.012,mat,'fuselage',j,off,nt=24)
        rod('Handle',q(r-.20,-.28,.034),q(r-.064,-.28,.034),.017,'silver','fuselage',j)
        if key=='crew_door' and not rob and not egg:
            for t in (-.24,.563):
                rod('Door hinge',q(l+.015,t,.027),q(l+.015,t+.068,.027),.014,'silver','fuselage',j)
    if doors[-1][1]<E:
        patch('Rear cabin',q,doors[-1][1],E,low,hi,'white','fuselage',nt=24)
    sill=shape.pilot
    pane('Pilot door window',q,[(F+.04,sill),(F+.049,hi-.045),
        (front-.087,hi-.082),(front-.048,sill+(.199 if bubble else .088))],
        'cockpit',doors[0][2]+tag,off=.026,radius=.229 if egg else .157)
    for n in range(a.windows):
        l=front+n*jump
        r=l+jump
        key='cabin_doors'+tag if n<2 else None
        inset=min(.079,jump*.088)
        sill=-.057 if ID=='r44cadet' else shape.sill
        pane('Side glass',q,[(l+inset,sill),(l+inset*1.23,.723),(r-inset*(1.76 if n==a.windows-1 else 1.09),.69),(r-inset,sill+.024)],
             'fuselage',key,'smoke' if ID=='r44cadet' else 'glass',shape.corner,.024)
    for start,end in ((E,shoulder+.33*(taper-shoulder)),):
        for k,mat in ((-.84,'paint'),(-.53,'ink')):
            patch('Lower sweep',q,start,end,k-.05,k+.037,mat,'fuselage',off=.012)
    for l,r,key in doors:
        if large:
            patch('Door stripe',q,l+.012,r-.012,-.315,-.244,'paint','fuselage',key+tag,.015)
            continue
        if bubble and key=='crew_door': continue
        patch('Door stripe',q,l+.012,r-.012,-.808,-.779,'ink','fuselage',key+tag,.015)
        patch('Door stripe',q,l+.012,r-.012,-.766,-.703,'paint','fuselage',key+tag,.015)
    if large:
        patch('Keel stripe',q,F,E,-.63,-.44,'paint','fuselage',off=.014)
    elif doors[-1][1]<E:
        patch('Aft stripe',q,doors[-1][1],E,-.808,-.779,'ink','fuselage',off=.015)
        patch('Aft stripe',q,doors[-1][1],E,-.766,-.703,'paint','fuselage',off=.015)
    if not rob and not egg:
        rod('Wiper',q(.821*F,.009,.042),q(.373*F,.86,.051),.011,'dark','windshield')
    if not large and not rob and not egg:
        tube('Step',[q(F+.3,-1.232,-.038),P(F+.37,side*1.07*W,floor-.099),
             P(E-.13,side*1.07*W,floor-.099),q(E-.05,-1.232,-.038)],.019,'silver','gear')

def machinery():
    z=roof+.048*H
    if rob:
        c.loft('Mast fairing',[(X(s),w,zz,h) for s,w,zz,h in
              c.sampled([(M-.42,.028,roof-.18,.08),(M-.18,.25,roof,.27),(M+.14,.27,roof,.31),
                         (M+.47,.075,roof-.11,.076)],.067)],d.M['paint'],'engine')
        c.loft('Gearbox skirt',[(X(M+q*W),W*w,roof+.008*H,H*h) for q,w,h in
                  [(-.71,.025,.006),(-.52,.231,.078),(-.13,.38,.119),(.37,.347,.082),(.68,.079,.023)]],
                  d.M['paint'],'engine')
        for k,r0,r1 in ((0,.313,.23),(1,.23,.154)):
            strip('Mast shroud',[[P(M+r*W*cos(t),r*W*.681*sin(t),height) for t in span(0,tau,28)[:-1]]
                for r,height in [(r0,roof+.054*H+k*(hub-roof-.164-.054*H)/2),
                                 (r1,roof+.054*H+(k+1)*(hub-roof-.164-.054*H)/2)]],
                  'white','engine',None,True,True)
        if ID=='r66':
            oval('Turbine cowling',P(E+.19,0,floor+.246),(.537,.472,.29),'paint','engine')
            rod('Turbine outlet',P(E+.28,0,floor+.294),P(E+.757,0,floor+.322),.112,'silver','engine')
            rod('Exhaust throat',P(E+.75,0,floor+.322),P(E+.767,0,floor+.322),.092,'dark','engine')
        else:
            oval('Crankcase',P(E+.21,0,floor+.275),(.515,.36,.24),'silver','engine')
        for side in (-1,1):
            for n in range(0 if ID=='r66' else 6):
                rod('Cooling bank',P(E+.03,side*.395,floor+.15+.044*n),P(E+.52,side*.356,floor+.15+.044*n),.019,'dark','engine')
            rod('Engine cradle',P(E-.13,side*.41,floor+.025),P(E+.67,side*.21,equator),.025,'ink','engine')
    else:
        oval('Transmission',P(M+.25*W,0,roof-.015),(.95*W,.59*W,.10*H),'silver','engine')
        for i in range(a.engines):
            y=(i-.5*(a.engines-1))*.78*W
            # Turbine shoulders are far shorter on long-cabin transports.
            start=M+(-.46 if family in ('puma','hawk') else -.26 if a.engines==2 else .035)*W
            exit_s=min(E+1.43*W, M+(2.84 if large else 1.79 if egg else 2.15)*W)
            width=W*(.38 if a.engines==2 else .50)
            h=.077*H if egg else .094*H
            z=roof+(.032 if not egg else .018)*H
            profile=[(start-.32*W,.03,z-.125,.035),(start,width*.70,z,h*.775),
                     (start+.45*W,width,z,h),(exit_s-.655*W,width*.91,z-.073,h*.86),
                     (exit_s,width*.605,z-.141,h*.55)]
            sections=c.sampled(profile,.086)
            strip('Turboshaft nacelle',[[(X(s),y+w*cos(u),zz+hh*sin(u)) for u in span(0,tau,32)[:-1]]
                   for s,w,zz,hh in sections],'paint','engine',None,True,True)
            oval('Intake',P(start-.116*W,y,z+.017),(.164*W,width*.62,h*.615),'dark','engine')
            for j in range(5):
                yy=y+width*.19*(j-2)
                rod('Intake grille',P(start-.26*W,yy,z-.27*h),P(start-.235*W,yy,z+.37*h),.009,'silver','engine')
            tip=P(exit_s+.24*W,y*1.31,z-.114)
            vec=Vector((.18,0,0))
            rod('Exhaust',P(exit_s-.368*W,y,z-.126),tip,.54*h,'silver','engine',n=28)
            rod('Exhaust throat',tip,tip-vec*.024,.46*h,'dark','engine',n=28)
    if not rob:
        # Blend the engine deck into the fairing over the tail boom.
        rows=[(M-.18*W,.26*W,roof-.044*H,.064*H),
              (M+.37*W,.68*W,roof-.073*H,.123*H),
              (max(E+.486*W,M+.64*W),.647*W,roof-.087*H,.151*H),
              (taper,.327*W,attachment+.029*H,.126*H),
              (taper+.84*W,.143*W,attachment,.037*H)]
        c.loft('Dorsal fairing',[(X(s),w,z,h) for s,w,z,h in c.sampled(rows,.082)],d.M['white'],'fuselage')
        for sign in (-1,1):
            for i in range(6 if not egg else 0):
                ss=start+.421*W+i*.055*W
                y=sign*(.756 if a.engines==2 else .48)*W
                rod('Vent',P(ss,y,roof+.022*H),P(ss+.021,y*.973,roof-.017*H),.011,'ink','engine')
    rod('Mast',P(M,0,roof),mast,.062*W,'silver','wing')
    for z,r in ((hub-.20,.26),(hub-.107,.174),(hub,.209)):
        rod('Swashplate',P(M,0,z-.029),P(M,0,z+.029),W*r,'ink','wing',n=24)

cant=Matrix.Rotation(rad(-12 if ID=='h160' else 0),3,'X')

def rotor(center,r,n,tail=False):
    # Pitch hinges rotate with the parent hub, not around a fixed world axis.
    key='tailshaft' if tail else 'mainshaft'
    part='vstab' if tail else 'wing'
    axis=cant@Vector((0,1,0)) if tail else Vector((0,0,1))
    sense=-1 if ID.startswith(('h1','h2')) else 1
    spin(key,center,axis,157 if tail else sense*39,part)
    boss=.126 if tail else .055
    rod('Rotor head',center-axis*(.027*r),center+axis*(.017*r),boss*r,'silver',part,key,26)
    chord=r*(.133 if tail and not duct else .193 if tail else .066 if n<4 else .058)
    for i in range(n):
        angle=(.57 if tail and not duct else 0)+tau*i/n+(.14*sin(i*2.73) if tail and duct else 0)
        if tail and ID=='bell429' and i%2: angle-=.46
        v=cant@Vector((cos(angle),0,sin(angle))) if tail else Vector((cos(angle),sin(angle),0))
        tangent=axis.cross(v)
        root=.174 if tail else .119
        p=center+v*(root*r)
        rod('Blade grip',center+v*.02*r,p,.035*r if tail else .014*r,'silver',part,key)
        if not tail:
            rod('Pitch link',center+v*.135*W-Vector((0,0,.20)),p-.046*tangent,.018,'silver',part,key)
        j=key+'_'+str(i)
        joint(j,p,v,rad(12 if tail else 10*sense),'yaw' if tail else 'collective',part,key)
        def blade(f,scale):
            sweep=.0
            if not tail and ID=='h160':
                sweep=.021*sin(pi*min(1,max(0,(f-.57)/.39)))-.021*max(0,(f-.91)/.09)**2
            elif not tail and (a.blades>=4 or ID=='r66'):
                sweep=-.019*max(0,(f-.903)/.097)**2
            return (center+v*(r*f)+tangent*(r*sweep*sense),chord*scale)
        for seq,mat in [([(root,.45),(root+.055,.965),(.47,1),(.57,1),(.66,.999),(.74,.997),(.82,.987),(.90,.965),(.946,.937)],'ink'),
                        ([(.946,.937),(.975,.902)],'gold'),([(.975,.902),(1,.725)],'dark')]:
            foil('Tail blade' if tail else 'Main blade',[blade(f,w) for f,w in seq],tangent,axis,mat,part,j,.115)

def tail():
    # Ring and tip path share a centre; the duct bore is open on both sides.
    axis=P(A,0,Z)
    r=T+.178
    base_z=attachment
    boom_start=E+(.18 if rob else .62)*W
    h=.118*W if rob else .126*W if egg else .358*W if duct else .282*W
    tip_z=H*shape.tip if high_pylon else Z
    end=A-(T+.037 if duct else .78*W*shape.rake_fin if high_pylon else .20*W if ID=='md530f' else 0)
    stations=[(boom_start,h*1.20,base_z,h*1.3),(taper,h,base_z,h),
              (taper+.48*(end-taper),h*.706,base_z+.44*(tip_z-base_z),h*.79),
              (end,h*.43,tip_z,h*.59)]
    stations_boom=stations
    c.loft('Tail boom',[(X(s),w,z,v) for s,w,z,v in c.sampled(stations,.125)],d.M['paint'],'fuselage')
    if duct:
        def ductpoint(station,y,z):
            return axis+cant@(P(station,y,z)-axis)
        # Broaden the last section to fair the tail cone into the duct.
        for sign in (-1,1):
            strip('Fenestron shoulder',[[ductpoint(lerp_s,sign*(.125+.009*sin(u)),Z+dz)
                for lerp_s,dz in [(A-r-1.56*W,(tip_z-base_z)*-.27+.121*W*sin(u)),
                         (A-r-.36*W,.352*r*sin(u)),(A-(r-.045)*cos(u),(r-.045)*sin(u))]]
                for u in span(-.867,.923,26)],'paint','vstab')
        contour=[(r-.033,-.127),(r,-.086),(r,.084),(r-.035,.13),(T+.061,.13),
                 (T+.034,.116),(T+.021,.087),(T+.021,-.086),(T+.045,-.126),(r-.033,-.127)]
        strip('Fenestron lip',[[ductpoint(A+v*cos(u),y,Z+v*sin(u)) for u in span(0,tau,64)[:-1]] for v,y in contour],
              'paint','vstab',None,True)
        for i in range(9):
            u=tau*i/9
            rod('Stator',axis+cant@Vector((0,-.092,0)),ductpoint(A+cos(u)*(T+.048),-.092,Z+sin(u)*(T+.048)),.014,'silver','vstab')
        rod('Stator boss',axis+cant@Vector((0,-.108,0)),axis,.12*T,'ink','vstab')
        rotor(axis,T,-a.tail_blades,True)
    else:
        y=(.41 if large else .304)*W
        if high_pylon:
            oval('Gearbox shoulder',P(end,0,tip_z),(.35*W,.182*W,.17*W),'paint','vstab')
        if ID=='md530f':
            rod('Gearbox extension',P(end-.19,0,Z),axis,.075,'silver','vstab')
        rod('Tail shaft',axis,axis+Vector((0,y,0)),.072*W,'silver','vstab')
        rotor(axis+Vector((0,y,0)),T,a.tail_blades,True)
    # Match the fin to the housing circumference or to the inclined gearbox.
    root=Z+T+.084 if duct else tip_z-.052
    ztop=H-.087
    if high_pylon:ztop=Z+.22*W
    rake=shape.rake_fin*W
    leading=A-(rake if high_pylon else .36*W if not rob else .145)
    rootch=(.454 if rob else .861 if ID=='md530f' else .755 if egg else .983 if not high_pylon else 1.134)*W
    tipch=(.282 if rob else .458 if ID=='md530f' else .407 if egg else .527)*W
    def fin_point(f):
        z=root+(ztop-root)*f
        return axis+cant@(P(leading+rake*f,0,z)-axis)
    stations=[(fin_point(f),((1-f)*rootch+f*tipch)*rounding)
              for f,rounding in [(0,1),(.13,1),(.63,1),(.885,1),(.954,.976),(.984,.932),(1,.81)]]
    foil('Tail fin',stations,(-1,0,0),(0,1,0),'paint','vstab')
    if not duct:
        deep=(.32 if high_pylon else .86 if rob else .593)*W
        foil('Ventral fin',[(P(end,0,tip_z+.031),.76*rootch),
             (P(end+.118*W,0,tip_z-.7*deep),.49*rootch),
             (P(end+.244*W,0,tip_z-deep),.31*rootch)],(-1,0,0),(0,1,0),'ink','vstab')
        if rob:
            tube('Tail guard',[P(A-.428*W,0,Z-.058),P(A+.143*W,0,Z-deep),
                        P(A+.592*W,0,Z-deep-.016)],.012,'silver','vstab')
    oval('Beacon',fin_point(1)+Vector((-.029,0,.032)),(.052,.044,.039),'red','vstab')
    t_tail=egg or ID=='h140'
    pos=leading+rake+.035 if t_tail else A-max(shape.stabilizer*W,T+.58*W if ID in ('bell505','r22','r44','r44cadet','r66','bell525','aw189') else 0)
    z=ztop if t_tail else c.profile(stations_boom,pos)[1]
    span_y=(1.46 if rob else 1.512 if ID=='md530f' else 1.37 if egg else 2.68 if ID=='s92' else 1.811)*W
    sweep=(.26 if t_tail else .10 if rob else .145)*W
    for sign in ((-1,) if ID in ('s92','h215','h225') else (-1,1)):
        p=P(pos+sweep,sign*span_y,z+.039)
        foil('Stabilizer',[(P(pos,0,z),.626*W),(P(pos+.85*sweep,.90*sign*span_y,z+.035),.426*W),
              (p,.363*W)],(-1,0,0),(0,0,1),'white','hstab')
        if ID in ('h160','h135','h145','bell407','bell429','aw119','aw109','aw169') or egg:
            foil('Endplate',[(p-Vector((0,0,.295*W)),.266*W),(p,.55*W),
                 (p+Vector((-.181*W,0,.37*W)),.268*W)],(-1,0,0),(0,1,0),'paint','hstab')
        if ID=='h160':
            foil('Double stabilizer',[(P(pos,0,z+.39*W),.557*W),(p+Vector((-.18*W,0,.37*W)),.235*W)],
                 (-1,0,0),(0,0,1),'white','hstab')
        oval('Navigation',p,(.073,.037,.04),'red' if sign>0 else 'green','hstab')
    return axis,P(pos,.67*span_y*sign,z)

def gear():
    if not large:
        track=.5*{'md500e':1.97,'md530f':1.97,'h125':2.17,'h130':2.03,'h145':2.4,
                   'r22':1.78,'r44':2.16,'r44cadet':2.16,'r66':2.16,'bell412':2.89}.get(ID,W*2.52)
        for sign in (-1,1):
            y=track*sign
            bend=F-.13*W
            strip('Skid',[[P(s,y+.045*cos(t),z+.045*sin(t)) for t in span(0,tau,16)[:-1]]
                  for s,z in c.sampled([(bend-.448*W,.245),(bend-.317*W,.145),
                      (bend-.151*W,.071),(bend,.045),(E+.79*W,.045),(E+1.12*W,.079)],.093)],
                  'ink','gear',None,True,True)
            for station in (F+.29*W,E+.32*W):
                tube('Cross tube',[P(station,y,.05),P(station-.042,y*.89,floor*.61),
                    P(station-.088,y*.653,floor-.021),skin(sign)(station-.095,-1.246,-.074)],.044,'silver','gear')
                rod('Shoe',P(station-.092,y,.055),P(station+.092,y,.055),.053,'silver','gear')
        return P(E,track,.1)
    for sign in (-1,0,1):
        r=(.175 if not sign else .226)*W
        s=(F-.425*W if not sign else E-.19*W)
        y=W*1.092*sign
        top=floor+.053*W
        top-=.108*W if sign and ID in ('h160','aw169') else 0
        z=top+.302*W
        if sign:
            # Fairings share the rectangular door cut but not the upper
            # shoulder, fore and aft tapers or wing-body junction.
            fore,aft,lip,upsweep,exponent={
                's92':(2.32,1.69,.29,.22,.60),
                'h160':(.84,1.07,.32,.245,.81),
                'h175':(1.01,1.56,.30,.182,.76),
                'h215':(1.32,.90,.325,.102,.67),
                'h225':(1.42,1.16,.334,.177,.724),
                'bell525':(.78,1.47,.295,.225,.91),
                'aw169':(.724,1.128,.318,.124,.782),
                'aw189':(.937,1.37,.307,.198,.721)
            }[ID]
            l,h=s-1.25*r,s+1.25*r
            def pod(u,t,off=0):
                rear=u>h
                v=max(0,(u-h)/(aft*W-1.25*r) if rear else (l-u)/(fore*W-1.25*r))
                q=(1-min(1,v*v))**(exponent if rear else .53)
                root=max(0,sin(t))**2
                center=y-sign*W*((.111 if ID=="s92" else .18)*root*q+.251*v*v)
                dy=(.224/cos(.965))*q*cos(t)
                dz=(lip if sin(t)>0 else .302/sin(.965))*q*sin(t)
                rise=(upsweep if rear else .067)*v*v
                return P(u,center+W*dy,z+W*(dz+rise))
            for i,j in ((s-fore*W,l),(h,s+aft*W)):
                patch('Sponson',pod,i,j,-pi,pi,'white','gear',nt=48,ns=30)
            patch('Sponson',pod,l,h,-.965,pi+.965,'white','gear',nt=48)
            def stripe(u,t,off):
                v=(u-s)/(W*(aft if u>s else fore))
                angle=t+.13*v+.38*v*v
                return pod(u,angle if sign>0 else pi-angle)+Vector((0,sign*.005,0))
            patch('Pod trim',stripe,s-fore*.91*W,s+aft*.94*W,-.224,.116,'paint','gear',ns=30,nt=4)
        # Telescope each section into the leg above it. Moving the full
        # extended strut by the wheel stroke protruded through the fairing.
        key='gear'+str(sign)
        stops=[(0,0),(.18,0),(.77,1),(1,1)]
        count=math.ceil((top-r)/(.186*W))
        step=(top-r)/count
        for i in range(count):
            stage=key if not i else key+'oleo'+str(i)
            pos=r+step*i
            slide(stage,'gear','gear',(0,0,z-pos),motion=stops)
            rod('Oleo',P(s,y,pos),P(s,y,pos+step+.009),(.038+.008*i)*W,
                'silver' if i%2==0 else 'ink','gear',stage)
        joint('wheel'+key,P(s,y,r),(0,1,0),tau*4,'wheels','gear',key)
        for offset in ((-.079,.079) if not sign or ID in ('h175','h215','h225','s92') else (0,)):
            tire('Tyre',P(s,y+offset*W,r),r,W*.119,'wheel'+key)
        for side in (-1,1):
            k=key+'bay'+str(side)
            if not sign:
                l,h=F-.71*W,F-.14*W
                q=skin(side)
                hinge=q(l,-1.31,.008)
                joint(k,hinge,q(h,-1.31,.008)-hinge,-side*rad(85),'gear','gear',
                      motion=[(0,1),(.8,1),(1,0)])
                patch('Nose doors',q,l+.005,h-.005,-pi/2+.003,-1.313,'white','gear',k,off=.005)
                continue
            edge=y+.224*W*side
            joint(k,P(s,edge,top),(1,0,0),side*rad(86),'gear','gear',
                  motion=[(0,1),(.8,1),(1,0)])
            d.extrude('Gear doors',[P(s+dx,yy,top) for dx,yy in
                [(-r*1.25,edge),(r*1.25,edge),(r*1.25,y+.005*side),(-r*1.25,y+.005*side)]],
                (0,0,.012),'white','gear',k)
    return P(E-.19*W,W*1.012,.23*W)

for side in (-1,1):
    cabin(side)
machinery()
rotor(mast,R,a.blades)
fin,stab=tail()
foot=gear()
light=skin(1)(.205*F,-pi/2)
oval('Lamp shield',light,(.110,.105,.077),'ink','cockpit')
oval('Landing light',light+Vector((.063,0,-.029)),(.058,.075,.046),'gold','cockpit')
rod('Radio aerial',skin(1)(E+.16,-pi/2,-.028),skin(1)(E+.16,-pi/2,.191)+Vector((-.116,0,0)),.015,'ink','fuselage')
labels=dict(collective=('主旋翼總距','Collective pitch','コレクティブピッチ'),yaw=('尾槳變距','Tail rotor pitch','テールローターピッチ'),
            crew_door=('駕駛艙門','Cockpit doors','操縦席ドア'),cabin_doors=('客艙門','Cabin doors','客室ドア'),
            cargo_aft=('行李艙門','Baggage doors','荷物室扉'),wheels=('輪胎','Wheels','車輪'),gear=('起落架','Landing gear','降着装置'))
anchors=dict(fuselage=P(E-.32,.95*W,equator),cockpit=P(F,W*.64,equator),windshield=P(F*.44,0,nose_z+.55*radial),
             engine=P(M+.61,.33,roof+.24),wing=mast,vstab=fin,hstab=stab,gear=foot)
finish(ID,ID.upper(),anchors,labels,dict(rotorcraft=True,mainDiameter=2*R,overall=D,fixedGear=not large))
