"""Long-span sailplanes. Span fractions describe planform breaks, not airfoil data."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from airframe_parts import *

ID=sys.argv[-1]
# Fuselage length, span, cockpit width, cabin end, wing root station,
# tail height, stabilizer span, tips [fraction of semi-span, LE offset, chord, rise].
L,B,W,E,LE,H,HS,paint,plan={
 'ventus3':(6.63,18,.566,2.057,1.695,1.418,2.46,'blue',
   [(0,0,.862,0),(.34,.038,.705,.083),(.68,.179,.512,.243),(.886,.357,.313,.402),(.983,.502,.184,.52),(1,.609,.089,.93)]),
 'arcus':(8.73,20,.712,3.29,2.769,1.773,3.099,'coral',
   [(0,0,1.154,0),(.33,-.268,.918,.133),(.62,-.291,.676,.269),(.89,-.13,.452,.459),(.978,.078,.255,.572),(1,.262,.115,.986)]),
 'as33me':(6.50,18,.563,1.966,1.649,1.468,2.576,'amber',
   [(0,0,.816,0),(.298,.024,.729,.095),(.68,.101,.521,.293),(.897,.247,.342,.436),(.98,.393,.195,.507),(1,.551,.105,.921)]),
 'ask21b':(8.35,17,.70,3.188,2.669,1.55,2.92,'coral',
   [(0,0,1.297,0),(.38,-.121,1.144,.117),(.906,.014,.703,.303),(.99,.072,.634,.343),(1,.106,.552,.354)])}[ID]
W/=2
B/=2
reset(L,paint)
fixed=ID=='ask21b'
electric=ID=='as33me'
double=fixed or ID=='arcus'
P=lambda s,y,z: Vector((L/2-s,y,z))
Z=.637 if double else .548
wing_z=Z+(.056 if fixed else .042)
r=.453 if fixed else .463 if double else .394 if electric else .381
# Separate bow tangent, cockpit shoulder, and boom contraction for each shell.
roundness,shoulder,fall,topsweep,rootwidth,capwidth,tail_chord,rudder_width,hood_slope={
    'ventus3':(.62,.682,21,.214,.621,.296,.355,.203,.108),
    'as33me':(.672,.724,17,.126,.590,.291,.329,.176,.13),
    'arcus':(.591,.728,23,.335,.775,.352,.42,.248,.081),
    'ask21b':(.523,.801,16,.384,.831,.379,.45,.268,.068)}[ID]
def skin(s,t,off=0):
    f=min(1,s/(E*(.523 if electric else .411 if fixed else .477)))
    aft=max(0,(s-E*shoulder)/(L-E*shoulder))
    width=W*(f*(2-f))**roundness*(.216*(1-aft**9)+.784*math.exp(-fall*aft*aft))
    radius=r*(f*(2-f))**(roundness+.048)*(.235*(1-aft**12)+.765*math.exp(-(fall+.923)*aft*aft))
    z=Z+.176*aft-.106*(1-f)**2
    if electric and s>2:
        # The retractable drive needs a deeper spine than the unpowered aft boom.
        fullness=min(1,max(0,(s-2)/.65),max(0,(5.51-s)/.82))
        width=max(width,.147*fullness)
        radius=max(radius,.178*fullness)
    # Flow the canopy rail up over the wing root, preserving a matched sill.
    crown=max(0,1-abs(s-(LE-.06))/.72)
    rail=hood_slope*crown**2+.052*max(0,1-s/.86)**2
    return P(s,(width+off)*cos(t),z+(radius+off)*sin(t)+rail*cos(t)**2)
rim=LE-(.186 if fixed else .098 if double else .036)
for a,b,n in [(0,.317,22),(.317,rim,51),(rim,L-rudder_width-.03,85)]:
    for upper in [True,False]:
        if upper and a==.317:continue
        t0,t1=(.08,pi-.08) if upper else (pi-.08,tau+.08)
        def hull(l,u):
            patch('Crown' if upper else 'Lower hull',skin,l,u,t0,t1,'white','fuselage',
                  ns=max(8,round(n*(u-l)/(b-a))),nt=42)
        if a!=rim or (upper and not electric) or (not upper and fixed):
            hull(a,b)
            continue
        # Real slots in the envelope. Open the paired doors outwards before
        # starting the motion, then close across the empty opening.
        l,u,half=(2.416,4.713,.119) if upper else (LE+.097,LE+.881,.089)
        hull(a,l)
        hull(u,b)
        for side in (-1,1):
            def boundary(s):
                return (pi/2 if upper else 1.5*pi)-side*(1 if upper else -1)*math.asin(half/skin(s,0).y)
            def surface(s,v,offset):
                edge=boundary(s)
                return skin(s,edge+v*((t0 if side==(1 if upper else -1) else t1)-edge),offset)
            def cover(s,v,offset):
                return skin(s,boundary(s)*(1-v)+v*(pi/2 if upper else 1.5*pi),offset)
            patch('Bay lip',surface,l,u,0,1,'white','fuselage',ns=36,nt=24)
            k=('power_bay' if upper else 'wheel_bay')+str(side)
            pivot=cover(l,0,.008)
            joint(k,pivot,cover(u,0,.008)-pivot,side*rad(84 if upper else -83),
                  'mast' if upper else 'gear','engine' if upper else 'gear',
                  motion=[(0,1),(.812,1),(1,0)])
            patch('Clamshell',cover,l+.004,u-.004,.025,.987,'white','engine' if upper else 'gear',k,.004,ns=36,nt=11)
for side in (-1,1):
    theta=-.147 if side>0 else pi+.147
    patch('Flash',skin,.13,.891*L,theta-.065,theta+.065,'paint','fuselage',off=.003,ns=105,nt=3)
# Seal the boom at the fixed fin. A point at the rudder trailing edge
# would leave a thin strip of shell through the lower moving surface.
lip=span(.08,pi-.08,42)[:-1]+span(pi-.08,tau+.08,42)[:-1]
mesh('Tail seal',[skin(L-rudder_width-.03,t) for t in lip],
     [tuple(reversed(range(len(lip))))],'white','fuselage')
panes=[(.317,rim)] if not fixed else [(.317,1.44),(1.45,rim)]
for i,(u,v) in enumerate(panes):
    j='hood_'+str(i)
    # ASK two canopies opening away from the central bow.
    if fixed:
        joint(j,skin(v if i else u,.08),(0,1,0),rad(-62 if i else 63),'canopy','cockpit')
    else:
        joint(j,P(.317,-W-.019,Z+.031),(1,0,0),rad(71),'canopy','cockpit')
    patch('Canopy',skin,u+.004,v-.004,.085,pi-.085,'glass','windshield',j,ns=49,nt=37)
    for x in [u+.005,v-.03]:
        patch('Bow',skin,x,x+.025,.08,pi-.08,'white','cockpit',j,.004,ns=2,nt=32)
    for t in [.08,pi-.141]:
        patch('Sill',skin,u,v,t,t+.061,'silver','cockpit',j,.003,ns=47,nt=2)
    pane('Sliding vent',skin,[(v-.445,.249),(v-.443,.663),(v-.174,.63),(v-.176,.259)],
         'windshield',j,'smoke',.139,.011)
    strip('Cockpit floor',[[skin(s,t,-.018) for t in (.054,pi-.054)] for s in span(u,v,32)],'ink','cockpit')
for station in ([1.023,2.096] if double else [1.182]):
    oval('Seat',P(station,0,Z+.019),(.36,W*.64,.071),'ink','cockpit')
    oval('Seat back',P(station+.257,0,Z+.117),(.081,W*.692,.192),'silver','cockpit')
    oval('Instrument coaming',P(station-.5,0,Z+.084),(.103,W*.802,.123),'dark','cockpit')
    rod('Stick',P(station-.198,0,Z),P(station-.268,0,Z+.184),.017,'silver','cockpit')
def wing(y,f,side,k=0):
    if y>=.962:
        # Smooth the winglet elbow rather than folding a flat end rib.
        start=.962
        tan=.42 if not fixed else .14
        _,_,_,end_h=plan[-1]
        inner=c.profile(plan[:-1],start)
        u=(y-start)/(1-start)
        dz=inner[2]+tan*(y-start)+(end_h-inner[2]-tan*(1-start))*u**2
        lead,ch,_=c.profile(plan,y)
        theta=(math.atan(tan/B+2*(end_h-inner[2]-tan*(1-start))*u/((1-start)*B)))
        th=ch*(k*max(.001,d.naca(f,.134-.061*y))+.012*sin(f*pi))
        return P(LE+lead+f*ch,side*(y*B-th*sin(theta)),wing_z+dz+th*cos(theta))
    for (a,dx,c0,h),(b,ex,c1,j) in zip(plan,plan[1:]):
        if y<=b+.00001:
            t=(y-a)/(b-a)
            ch=c0+(c1-c0)*t
            z=wing_z+h+(j-h)*t
            return P(LE+dx+(ex-dx)*t+f*ch,side*y*B,z+ch*(k*max(.001,d.naca(f,.134-.061*y))+.012*sin(f*pi)))
for side,tag in [(1,'L'),(-1,'R')]:
    def cell(title,a,b,x,y,material='white',j=None,top=1,bot=-1):
        vals=sorted(set([a,b]+[u for u,*_ in plan if a<u<b]+([.962] if a<.962<b else [])))
        rows=[]
        for u,v in zip(vals,vals[1:]):
            for t in span(u,v,6)[:-1]:
                rows.append(t)
        rows.append(b)
        strip(title,[[wing(t,x+(y-x)*(.5-.5*cos(f)),side,k)
            for k in [top,bot] for f in (span(0,pi,9) if k==top else span(pi,0,9))] for t in rows],
            material,'wingtip' if a>=.975 else 'wing',j,True,True)
    cell('Nose box',0,.975,0,.478)
    cell('Root',0,.202,.478,.565)
    cell('Outer box',.445,.975,.478,.565)
    cell('Brake trough',.202,.445,.478,.565,'dark',top=-.604)
    cell('Rear box',0,.975,.565,.766)
    cell('Wingtip',.975,1,0,1,'paint')
    cell('Wing root',0,.062,.766,1)
    cell('Aft tip',.959,.975,.766,1)
    key='brake_'+tag
    travel=.153 if double else .107
    slide(key,'spoilers','wing',(0,0,travel))
    for t in [.236,.407]:
        p=wing(t,.517,side,.031)
        arm=key+'_'+str(t)
        joint(arm,p,(1,0,0),side*rad(75),'spoilers','wing')
        rod('Lift arm',p,p+Vector((0,side*travel*1.041,0)),.007,'silver','wing',arm)
    cell('Brake cap',.206,.441,.493,.551,'white',key,1,.78)
    cell('Air brake',.207,.44,.501,.526,'red',key,.76,-.442)
    # ASK 21 B's last break is the tip, not another aileron station.
    segments=[(.062,.59),(.592,.958)] if fixed else [
        (.062,.59),(.592,plan[3][0]-.002),(plan[3][0],.958)]
    for n,(l,r0) in enumerate(segments):
        assert l < r0 <= .958
        if fixed and not n:
            cell('Fixed root',l,r0,.766,1)
            continue
        j='te_'+tag+str(n)
        p=wing(l,.779,side)
        joint(j,p,wing(r0,.779,side)-p,rad(19 if n else -side*16),
              'ailerons' if n else 'flaps','wing')
        cell('Aileron' if n else 'Flap',l+.002,r0,.789 if ID in ('ventus3','as33me') else .783,1,'white',j)
    ts=HS/2
    # Curved taper with a constant hinge station across the tail.
    axis_s=L-.285
    joint('el_'+tag,P(axis_s,0,H),(0,1,0),rad(21),'elevators','hstab')
    for moving in (False,True):
        rows=[]
        for u in span(.135 if moving else 0,.98 if moving else 1,24):
            w=tail_chord*(1-.22*u-.11*u*u-.137*u**12)*(.414 if moving else 1)
            rows.append((P(axis_s+(.005+.25*w if moving else -.009-.75*w),u*side*ts,
                           H+.012*u*u),w))
        foil('Elevator' if moving else 'Tailplane',rows,(-1,0,0),(0,0,1),
             'white','hstab','el_'+tag if moving else None)
# The fin's trailing edge and rudder nose share a straight hinge line.
# Keep a small physical gap, particularly at the rounded tip and heel.
z0=Z-.026
z1=H-.061
def hinge(z):
    return L-rudder_width-.012+.047*((z-z0)/(z1-z0))
p=P(hinge(z0),0,z0)
joint('rudder',p,P(hinge(z1),0,z1)-p,rad(27),'rudder','vstab')
for moving in (False,True):
    rows=[]
    for t in span(0,1,32):
        z=z0+(z1-z0+(0 if moving else .067))*t
        if moving:
            ch=rudder_width*(1-.313*t-.262*(1-t)**12-.206*t**18)
            s=hinge(z)+.005+.25*ch
        else:
            ch=capwidth+(rootwidth-capwidth)*(1-t)-topsweep*t*(1-t)+.204*max(0,1-t*3.2)**2
            s=hinge(z)-.007-.75*ch
        rows.append((P(s,0,z),ch))
    foil('Rudder' if moving else 'Fin',rows,(-1,0,0),(0,1,0),
         'paint' if moving else 'white','vstab','rudder' if moving else None,.128)
oval('Tailplane fillet',P(L-.365,0,H-.018),(.14,.054,.043),'white','vstab')
s=LE+.325
j=None
if not fixed:
    j='strut'
    joint(j,P(s,0,.493 if double else .462),(0,1,0),rad(101),'gear','gear',motion=[(0,0),(.78,1),(1,1)])
rod('Leg',P(s,0,.492 if double else .461),P(s,0,.174),.039,'silver','gear',j)
joint('wheel',P(s,0,.174),(0,1,0),tau*4,'wheels','gear',j)
tire('Main tyre',P(s,0,.174),.174,.117,'wheel')
if fixed:
    tire('Nose tyre',P(1.17,0,.171),.113,.081,None)
rod('Tail skid',P(L-.521,0,Z+.173),P(L-.463,0,Z+.043),.041,'ink','gear')
tire('Tailwheel',P(L-.463,0,Z+.043),.092,.062,None)
anchors=dict(fuselage=P(.603*L,0,Z+.18),cockpit=P(1,W*.87,Z+.109),windshield=P(.713,0,Z+.26),
             wing=wing(.476,.197,1,1),wingtip=wing(.982,.348,1),hstab=P(L-.386,.61,H),vstab=P(L-.42,0,H-.21),gear=P(s,0,.174))
if electric:
    # Two blades stow longitudinally with the mast. Spinner interlock in viewer.
    foot=P(2.57,0,Z+.04)
    head=foot+Vector((0,0,1.277))
    joint('mast',foot,(0,1,0),rad(-90),'mast','engine',motion=[(0,0),(.786,1),(1,1)])
    foil('Motor arm',[(foot,.17),(head,.112)],(-1,0,0),(0,1,0),'silver','engine','mast',.38)
    oval('Motor pod',head,(.115,.083,.085),'ink','engine','mast')
    p=head+Vector((.136,0,0))
    joint('prop',p,(1,0,0),0,None,'engine','mast')
    d.RIG['prop']['rpm']=76
    for h in (-1,1):
        foil('Propeller',[(p+Vector((0,0,h*t)),.094-t*.09) for t in (.022,.369,.72)],
            (0,1,0),(.162,0,0),'paint','engine','prop')
    anchors['engine']=head
labels=dict(canopy=('座艙罩','Canopy','キャノピー'),flaps=('襟翼','Flaps','フラップ'),
            spoilers=('減速板','Air brakes','エアブレーキ'),ailerons=('副翼','Ailerons','補助翼'),
            elevators=('升降舵','Elevators','昇降舵'),rudder=('方向舵','Rudder','方向舵'),
            gear=('主起落架','Main gear','主脚'),wheels=('機輪旋轉','Wheel rotation','車輪回転'),
            mast=('收回電動馬達','Stow motor','モーター収納'))
finish(ID,ID.upper(),anchors,labels,dict(sailplane=2*B*12/L,fixedGear=fixed))
