"""Final archive series. Run through build_airframe_batch.py in Blender.
Stations are measured aft from the nose; all surfaces use the same aircraft datum.
The animation is an educational kinematic approximation, not a maintenance rig.
"""
import sys
from fleet44 import TYPES,DETAIL
from airframe_parts import *
id=sys.argv[-1]
if id in ('c929','c939'):
    raise SystemExit('Use build_comac_studies.py or build_airframe_batch.py for this concept.')
a=TYPES[id]
L,B,H=a.size
u=L*.001
tip,ht=B/(2*u),H/u
W,R,Z,C,T,N=a.cabin
le,ch,tc,sweep,level,rise,end=a.wing
fin,ft,fc,hs,th,tail=a.tail
nb,ex,eng,ez,rp,nr=a.power
nose,main,track,rw,axles,pairs,gear=a.gear
k=a.layout
light=L<11
cargo=id in ('an8','an12','an22','an26','an32','an70','an72','an74','an124','an132','an178')
front=id in ('belugaxl','an124')
glazed=id in ('an8','an10','an12','an22','an30')
sides=[(1,'L'),(-1,'R')]
reset(L,a.paint)

def P(s,y,z):return Vector(((500-s)*u,y*u,z*u))
def ell(n,s,y,z,length,w,h,color,part,key=None):
    return oval(n,P(s,y,z),(length*u,w*u,h*u),color,part,key)
def bar(n,p,q,r,color,part,key=None):
    return rod(n,P(*p),P(*q),r*u,color,part,key)
def revolve(n,s,y,z,sections,color,key=None):
    d.revolve(n,P(s,y,z),[(l*u,r*u) for l,r in sections],color,'engine',key,48,True)

# Loft the actual upper/lower profiles independently. Rounded rectangular
# commuter sections blend continuously to elliptical noses and tail cones.
def sections():
    mid,droop=DETAIL[id][-2:]
    # Elliptic nose stations resolve the radome and the windscreen shoulder.
    rows=[(0,.007,droop,.009),(.005*C,.077*mid/.5,droop,.079),
          (.026*C,.182*mid/.5,droop,.186),(.094*C,.322*mid/.5,droop*.978,.333),
          (.25*C,mid,droop*.91,.48+.46*(mid-.46)),(.63*C,.49+.51*mid,droop*.64,.71),
          (C,.90,droop*.28,.874),(C+.64*W,.983,-.01,.98),(C+1.10*W,1,0,1)]
    if k in ('cub','acro','biplane'):
        rows=[(ex+.23*nr,.37,-.1,.37),(ex+.90*nr,.53,-.08,.49),(C*.93,.95,-.08,.77),
              (C+W*.68,1,.06,1.04),(C+W*1.5,1,.06,1.04)]
    if k=='biplane':
        rows[1]=(ex+1.06*nr,.50,-.04,.46)
    if k=='whale':
        rows=[(0,.02,-.25,.02),(5,.32,-.25,.32),(24,.75,-.16,.66),(42,.87,.08,.97),
              (70,.97,.41,1.35),(114,1.25,.78,1.77),(164,1.40,.91,1.91),
              (586,1.40,.91,1.91),(680,1.28,.83,1.73),(785,.83,.55,1.04),
              (886,.47,.59,.52),(965,.21,.78,.21),(1000,.028,.85,.029)]
    elif k=='survey':
        rows=[(0,.01,-.19,.015),(16,.51,-.16,.49),(67,.857,-.12,.79),
              (116,.98,.01,1.0),(159,1,.17,1.17),(207,1,.15,1.15),(263,1,0,1)]
    elif k=='ruslan':
        rows=[(0,.014,-.21,.02),(8,.38,-.18,.37),(37,.77,-.16,.76),
              (73,.96,-.05,.955),(112,1,0,1)]
    elif k=='boat':
        rows=[(0,.015,-.12,.012),(23,.53,-.19,.42),(121,.9,-.17,.75),
              (164,.96,-.07,.91),(233,1,0,1),(398,.94,.07,.93),
              (507,.65,.16,.8),(574,.28,-.29,.267),(650,.131,-.357,.125),(723,.112,-.31,.119),(791,.121,.36,.142),
              (933,.104,.79,.109),(1000,.035,.83,.034)]
    if id=='an14':
        # The cabin roof continues into the high tail boom. Most of the
        # narrowing is below the windows, rising to meet the twin tail.
        rows.extend([(385,1,.04,1.04),(457,.976,.09,.997),(548,.861,.316,.799),
                     (655,.697,.606,.536),(807,.443,.91,.343),
                     (933,.23,1.016,.232),(1000,.023,1.03,.03)])
    if rows[-1][0]<T:
        high=1.14 if k in ('vision','diamond','acro') else 1
        if k=='vision':high=1.01
        if high>1:rows.append(((rows[-1][0]+T)*.5,1,.10,high))
        if k=='vision':rows.extend([(458,.93,-.15,.75),(522,.83,-.195,.697)])
        slim=k in ('diamond','vision','twin','acro','cub')
        aft=.88 if cargo else .46
        if k=='diamond':aft=.19
        if gear=='tail':aft=-.59
        rows.extend([(T,.724,-.18,.642) if k=='vision' else (T,.87 if slim else 1,.02,.91 if slim else 1),
                     (T+(1000-T)*.34,.48 if slim else .835,aft*.42,.56 if slim else .77),
                     (T+(1000-T)*.68,.22 if slim else .48,aft*.81,.25 if slim else .46),
                     (976,.091 if slim else .19,aft,.102 if slim else .185),(1000,.023,aft,.031)])
    assert all(l[0]<r[0] for l,r in zip(rows,rows[1:])),rows
    return rows
rows=sections()
# Dense curved caps, coarser straight pressure barrel. All adjacent
# sectors share stations so closing the door does not leave a crack.
station_grid=[]
for q,r in zip(rows,rows[1:]):
    cuts=max(4,math.ceil((r[0]-q[0])/(5.8 if q[0]<C or q[0]>=T else 11)))
    station_grid.extend(span(q[0],r[0],cuts)[:-1])
def station(s):
    w,z,h=c.profile(rows,s)
    return w*W,Z+z*R,h*R
def skin(s,t,off=0,side=1):
    w,z,h=station(s)
    power=1-(1-DETAIL[id][5])*min(1,w/W)**3
    def sp(x):return math.copysign(abs(x)**power,x)
    keel=1
    if k=='boat' and t>pi/2:keel=.75+.39*abs(cos(t))**9
    return P(s,side*(w+off)*sp(sin(t)),z+(h+off)*sp(cos(t))*keel)

def panel(n,fn,quad,part,key=None,radius=.18,mat='glass'):
    # Keep rubber seals proportional even on the small two-seaters.
    # fn takes station units. P performs the single conversion to metres.
    lift=(131 if k in ('acro','biplane') else 54) if n.startswith('Windshield') else 30
    if k=='vision' and n in ('Door light','Cabin glazing'):lift=85
    pane(n,lambda s,t,h:fn(s,t,h*lift),quad,part,key,mat,radius)


def hull():
    # Cut the skin at the door perimeters. Only the removable patch carries
    # its own window, paint and latch. Inner liners stay with the fuselage.
    start=rows[0][0]
    wide=k=='whale'
    f=113 if wide else 68
    mouth=1.31 if wide else 0
    if front:
        pivot=P(f,0,skin(f,0).z/u+2)
        joint('nose_hatch',pivot,(0,-1,0),rad(84 if wide else 81),'nose_hatch','fuselage')
        d.RIG['nose_hatch']['travel']=(u*7,0,u*5)
    ramp0=T+6
    ramp1=T+(995-T)*.67
    cut=2.14
    if cargo:
        joint('cargo_ramp',skin(ramp0,pi),(0,-1,0),rad(28),'cargo_aft','fuselage')
        d.RIG['cargo_ramp']['travel']=(-3*u,0,-7*u)
    left=min(T-W*.94,C+(1.37 if light else 1.10)*W)
    width=min(W*(.91 if L<18 else .64),(T-left)*.58)
    if k in ('king','kingER','twin','diamond','vision','tecnam','strut','cub','acro','boat','biplane') or gear=='pod' and L<20:
        left=T-width-5
    if k=='whale':left=164
    if k=='ruslan':left=150
    if k=='biplane':left=535
    if id=='p2006t':left=567;width=53
    if k=='vision':left=364;width=74
    if k=='survey':left=555;width=42
    if k=='blown':left=C+.755*W;width=.43*W
    right=left+width
    top,low=(.81,2.29)
    if level<0 and left<=le+ch and right>=le:low=1.985
    if level>0 and left<=le+ch and right>=le:top=1.10
    if k in ('diamond','vision','boat','twin'):low=1.72
    if k=='vision':low=1.61
    if id in ('p2006t','l410ng'):top,low=.89,1.667
    if k=='acro':top,low=.33,1.59
    if k=='blown':top,low=1.43,2.33
    if wide:top,low=1.70,2.49
    if k=='biplane':top=.83
    # A plug moves outward before slewing forward. Rear utility doors slide aft.
    out=1.22*W
    slide('cabin_track','cabin_doors','fuselage',(0,out*u*.28,0),motion=[(0,0),(.26,1),(1,1)])
    hatch='cabin'
    hinge=skin(left,pi/2)
    if k in ('diamond','vision','acro','boat'):
        hinge=skin(left,top)
        joint(hatch,hinge,(1,0,0),rad(73),'cabin_doors','fuselage','cabin_track',
              motion=[(0,0),(.26,0),(1,1)])
    else:
        joint(hatch,hinge,(0,0,-1),rad(82),'cabin_doors','fuselage','cabin_track',
              motion=[(0,0),(.26,0),(1,1)])
    for side,tag in sides:
        fn=lambda s,t,v=0:skin(s,t,v,side)
        areas=[]
        if front:areas.append((start,f,0 if wide else mouth,mouth if wide else pi,'nose_hatch'))
        if cargo:areas.append((ramp0,ramp1,cut,pi,'cargo_ramp'))
        if side==1:areas.append((left,right,top,low,hatch))
        breaks=sorted({start,1000}|{m for box in areas for m in box[:2]})
        angles_all=sorted({0,pi}|{q for rect in areas for q in rect[2:4]})
        arc_grid=[v for lo,hi in zip(angles_all,angles_all[1:]) for v in span(lo,hi,max(5,math.ceil((hi-lo)*18)))[:-1]]+[pi]
        for x,y in zip(breaks,breaks[1:]):
            section=next((e for e in areas if e[0]<=x and e[1]>=y),None)
            angles=sorted({0,pi}|(set(section[2:4]) if section else set()))
            stations=[x]+[s for s in station_grid if x+.01<s<y-.01]+[y]
            for t,b in zip(angles,angles[1:]):
                key=section[4] if section and section[2]<=t and b<=section[3] else None
                arcs=[v for v in arc_grid if t-1e-7<=v<=b+1e-7]
                def inset(s,v):
                    if not key:return s,v
                    margin=.78 if key==hatch else 1.3
                    s=s+margin*((x+y-2*s)/(y-x)) if key!='nose_hatch' else s-margin*(s-x)/(y-x)
                    v=v+(.014*(b-v)/(b-t) if t>0 else 0)-(.014*(v-t)/(b-t) if b<pi else 0)
                    if wide and key=='nose_hatch':v-=.06*(v/b)*max(0,1-s/45)**2
                    return s,v
                def leaf(s,v,h=0):
                    return fn(*inset(s,v),h)
                strip('Pressure shell '+tag,[[leaf(s,v) for v in arcs] for s in stations],
                      'white','fuselage',key)
                if not key:continue
                depth=6 if key==hatch else 11
                if key=='nose_hatch':
                    # Solid bulkhead stays behind the moving nose. Following
                    # the thin nose to its tip would leave a second closed nose.
                    strip('Cargo bulkhead',[[fn(y,v).lerp(P(y,0,station(y)[1]+(R*.86 if wide else 0)),w)
                          for w in (0,.999)] for v in arcs],'ink','fuselage')
                    if wide:
                        strip('Cargo sill',[[fn(s,b+.022).lerp(P(s,0,fn(s,b+.022).z/u),q) for q in (0,1)]
                              for s in stations],'smoke','fuselage')
                else:
                    strip('Recess liner',[[fn(s,v,-depth) for v in arcs] for s in stations],'ink','fuselage')
                limits=[[(x,v) for v in arcs],[(y,v) for v in arcs]]
                if t>0:limits.append([(s,t) for s in stations])
                if b<pi:limits.append([(s,b) for s in stations])
                for edge in limits:
                    if key=='nose_hatch' and edge[0][0]==edge[-1][0]==x:continue
                    strip('Hatch reveals',[[fn(s,v,h) for h in (-depth,0)] for s,v in edge],'smoke','fuselage')
                    strip('Seal',[[leaf(s,v,.3),leaf(s+(x+y-2*s)*.012,v+(t+b-2*v)*.017,.3)]
                               for s,v in edge],'ink','fuselage',key)
                strip('Door lining',[[leaf(s,v,-min(1.3,station(s)[0]*.22)) for v in arcs] for s in stations],'silver','fuselage',key)
                if key=='cargo_ramp':
                    for r in span(2.4,3.,4):
                        rod('Ramp rail',leaf(x+1,r,-2.4),leaf(y-1,r,-2.4),.72*u,'silver','fuselage',key)
                if key==hatch:
                    rod('Latch',fn(y-width*.29,min(1.85,low-.1),1.5),fn(y-width*.12,min(1.85,low-.1),1.5),1.4*u,'silver','fuselage',key)
                    tstop=max(top+.17,min(low-.13,1.5))
                    rod('Door stop',fn(x+4,tstop-.08,-3.75),fn(x+4,tstop,-3.75),.49*u,'silver','fuselage','cabin_track')
                    panel('Door light',fn,[(left+.25*width,top+.17),(right-.25*width,top+.17),
                         (right-.25*width,top+.57),(left+.25*width,top+.57)],'fuselage',key,.38)
        # Pinstripe follows the upsweep and stops at the entry cutout.
        for s0,s1 in ([(max(start+15,C),left),(right,940)] if side==1 else [(max(start+15,C),940)]):
            if s1<=s0:continue
            if front:s0=max(f,s0)
            if s1<=s0:continue
            for bias,hue,w in [(0,'paint',.115),(.153,'silver',.035)]:
                strip('Cheat line',[[fn(s,1.74+bias+v-.5*max(0,(s-620)/320)**2,.61)
                      for v in [0,w]] for s in span(s0,s1,65)],hue,'fuselage')
        # Multi-pane windscreen. Beluga flight deck is below its upper hatch.
        t0,t1=(1.4,1.88) if wide else (.027,1.21)
        if k in ('diamond','acro','boat','vision'):t0=.04
        if k in ('cub','biplane'):t0=.29
        if k=='ruslan':t0,t1=.018,.81
        length=W*(1.85 if light else 1.13 if L<20 else .84)
        if k=='acro':length=W*3.63
        if k=='diamond':length=W*(2.32 if id=='da42' else 2.07)
        if k=='boat':length=W*2.05
        if k=='vision':length=W*1.98
        if id=='p2006t':length=1.62*W
        if k in ('diamond','boat','vision','acro'):t1=1.39
        if k in ('strut','biplane','tecnam'):t1=1.445
        if k in ('king','kingER'):t1=1.32;length=W*1.48
        if k=='blown':length=.70*W
        if k=='survey':t1=.998
        n=1 if k in ('acro','boat','diamond') else 2 if light else 3
        tops=[(C+.075*W,t0)]+[(C+length*i/n,(t0+.16 if wide else .45)+.26*i/n) for i in range(1,n+1)]
        bottoms=[(C-.355*W,t0+.017)]+[(C+length*i/n-.09*W,t1+.07*i/n) for i in range(1,n+1)]
        if n==1:
            tops[1]=(C+length,.27 if k=='acro' else .42)
            bottoms[1]=(C+length-.19*W,t1)
        if k in ('strut','tecnam','cub','biplane'):
            tops[0]=(C+.13*W,.079)
            bottoms[0]=(C-.30*W,.088)
        if k=='liner':
            tops=[(60,.053),(77,.47),(92,.55),(114,.67)]
            bottoms=[(47,.063),(69,1.14),(89,1.18),(108,1.08)]
        if k=='ruslan':tops[1:]=[(s,t*.76) for s,t in tops[1:]]
        if wide:
            # The windscreen passes below the raised cargo hood and
            # traverses both cheeks. It stays on the fixed flight deck.
            tops=[(18,1.33),(35,1.47),(53,1.6),(65,1.72)]
            bottoms=[(11,1.41),(31,1.88),(50,1.94),(63,1.965)]
        for j in range(n):
            panel('Windshield '+tag,fn,[tops[j],tops[j+1],bottoms[j+1],bottoms[j]],
                  'windshield',radius=.12 if n>1 else .26)
        if glazed:
            # The An-30 has a panoramic navigator station under the stepped
            # flight deck. The transports have a narrower lower window band.
            wideview=k=='survey'
            ns=(.025,.135,.34,.51,.68) if wideview else (.062,.248,.43,.617)
            for m,(startx,endx) in enumerate(zip(ns,ns[1:])):
                x,y=startx*C,(endx-.015)*C
                for lo,hi in ([(.08+.158*m,1.46),(1.55,2.90-.187*m)] if wideview else [(1.28,2.19)]):
                    panel('Navigator glazing',fn,[(x,lo),(y,lo+.054),(y,hi-.04),(x,hi)],'cockpit',radius=.127)
        startwin=C+length+W*.16
        if left<=startwin+W*.5:startwin=right+6
        last=T if left<T-W*1.25 else left-3
        if N and last>startwin:
            step=(last-startwin)/N
            for i in range(N):
                x=startwin+i*step
                ww=min(.77*step,.73*W if light else .43*W, (355 if N>=14 else 413)/u/1000)
                if side==1 and left<x+ww and right>x:continue
                high=.81 if light else 1.1 if L<20 else 1.23
                if k in ('king','kingER'):high=.94;ww=min(.7*step,.54*W)
                if k in ('strut','tecnam','biplane'):high=.99;ww=min(.72*step,.68*W)
                if k in ('diamond','twin','vision'):ww=step*.79
                if id=='p2006t':high=.92;ww=.42*step
                if k=='survey':high=1.26
                if k=='ruslan':high=.89
                bottom=high+min(1.58-high,(.58 if k in ('diamond','twin','vision','strut') else .49)/(R*u))
                panel('Cabin glazing',fn,[(x+.09*ww,high),(x+ww,high),(x+.93*ww,bottom),(x,bottom)],
                      'fuselage',radius=(.46 if k in ('king','kingER') else .16 if k in ('strut','tecnam','cub','biplane') else .23 if light else .45))
    for x in (start,1000):
        w,z,h=station(x)
        if wide and x==start:
            for side,tag in sides:
                rim=skin(x,mouth,0,side)
                strip('Radome tip',[[skin(x,v,0,side).lerp(P(x-.09,0,rim.z/u),q)
                      for q in (0,1)] for v in span(mouth,pi,44)],'white','fuselage')
            continue
        ell('End cap',x,0,z,.55,w,h,'silver','fuselage','nose_hatch' if front and x==start else None)
    for side,tag in sides:
        ell('Flight deck seat',C+.57*W,side*W*.4,Z+.2*R,W*.2,W*.24,R*.51,'smoke','cockpit')
    ell('Dorsal aerial',T-12,0,station(T)[1]+station(T)[2],8,1.9,4,'silver','fuselage')
    if k=='survey':
        # Five belly camera apertures on the survey version. Relative
        # stations are indicative, not a survey payload installation plan.
        for x in (288,355,415,510,570):
            ell('Camera frame',x,0,Z-R,17,14,3,'silver','fuselage')
            ell('Camera port',x,0,Z-R-1,13,11,3,'glass','fuselage')
    if k=='boat':
        for side,tag in sides:
            ell('Seawing',436,side*98,80,137,104,28,'white','fuselage')
            ell('Seawing chine',439,side*98,72,138,104,22,'ink','fuselage')


# Paired upper and lower skins at cosine-spaced chord positions. Splitting
# the original foil prevents a second, unbroken wing under the moving parts.
def section_patch(name,fn,a0,a1,f0,f1,mat,part,key=None,n=12):
    grid=[f0+(f1-f0)*(.5-.5*cos(t)) for t in span(0,pi,16)]
    def outline(x):
        return [fn(x,f,h) for h,seq in ((1,grid),(-1,grid[::-1])) for f in seq]
    strip(name,[outline(x) for x in span(a0,a1,n)],mat,part,key,True,True)

def chord(v):
    cut=0
    if end=='upsweep':cut=.39*(max(0,(v-.936)/.064))**1.48
    if end=='round':cut=.87*(max(0,(v-.912)/.088))**2.2
    if end=='rake':cut=.54*(max(0,(v-.90)/.1))**1.6
    return (ch+(tc-ch)*v)*(1-cut)
def wp(v,f=.25):
    rake=(.75 if end=='rake' else .36 if end=='round' else 0)*(ch+(tc-ch)*v-chord(v)) if v>.9 else 0
    z=Z+R*level+rise*v
    if end=='upsweep' and v>.936:
        t=(v-.936)/.064
        z+=.202*tc*t**2
        rake+=.40*tc*t**1.8
    return (le+sweep*v+rake+f*chord(v),z)
slatted=id in ('acj220','belugaxl','c929','c939','an70','an71','an72','an74','an124','an148','an158','an178')
spoilers=slatted or id in ('an22','an140','l410ng','c408','visionjet')
def wing(side,tag):
    def pt(v,f,upper=0):
        s,z=wp(v,f)
        camber=.016*sin(pi*f)
        return P(s,side*v*tip,z+chord(v)*(camber+upper*d.naca(f,.149-.052*v)))
    def panel_joint(name,channel,v,b,h,angle,up):
        p,q=pt(v,h),pt(b,h)
        key=name+'_'+tag
        joint(key,p,q-p,rad(angle),channel,'wing',probe=pt((v+b)/2,1 if h>.4 else 0),want=(0,0,up))
        return key
    a0=max(W*.93/tip,.127)
    if id=='an124' or k=='blown':a0=.21
    if gear=='nacelle':a0=(eng[0]+1.05*nr)/tip
    if id=='an178':a0=.21
    if k=='whale':a0=.164
    outer=.67 if light else .716
    if k=='acro':outer=a0
    last=.895 if end in ('round','rake') else .935 if end=='upsweep' else .957
    section_patch('Wing fillet',pt,W*.46/tip,a0,0,1,'white','wing')
    section_patch('Tip fairing',pt,last,1,0,1,'white','wingtip',n=21)
    for j,(a0,b) in enumerate([(a0,outer),(outer,last)]):
        if b<=a0:continue
        trailing=.701 if j==0 else .74
        leading=.129 if slatted else 0
        recess=spoilers and not j
        section_patch('Main wing box',pt,a0,b,leading,.49 if recess else trailing,'white','wing')
        if slatted:
            key=panel_joint('slat'+str(j),'slats',a0,b,leading,19,-1)
            d.RIG[key]['travel']=(.04*chord(b)*u,0,-.011*chord(b)*u)
            # Keep a fixed nose section at each pylon. The slat segments
            # share the actuation shaft, not a continuous solid leading edge.
            gap=.011 if sweep>150 else .006
            start=a0+gap
            for y in eng:
                lo,hi=(y-1.19*nr)/tip,(y+1.19*nr)/tip
                if lo>=b or hi<=start:continue
                if lo-start>gap+.003:
                    section_patch('Slat',pt,start,lo-gap,0,leading-.009,'silver','wing',key)
                section_patch('Pylon glove',pt,max(start,lo),min(b,hi),0,leading,'white','wing')
                start=min(b,hi+gap)
            if b>start+gap+.003:
                section_patch('Slat',pt,start,b-gap,0,leading-.009,'silver','wing',key)
        if recess:
            # Recessed floor, actuator ram and internal ribs seen when raised.
            section_patch('Spoiler bay floor',lambda v,f,h:pt(v,f,-.65+.35*h),a0,b,.49,trailing,'silver','wing')
            for i in range(4):
                va=a0+(b-a0)*i/4
                vb=va+(b-a0)/4
                p,q=pt(va,.49,1),pt(vb,.49,1)
                key='spoiler_'+tag+str(i)
                joint(key,p,q-p,rad(44),'spoilers','wing',probe=pt(va,.68),want=(0,0,1))
                section_patch('Lift dump panel',lambda v,f,h:pt(v,f,.9+.1*h),va+.0035,vb-.0025,
                              .491,trailing-.008,'white','wing',key)
                vm=(va+vb)/2
                rod('Bay rib',pt(va,.49),pt(va,.698),1*u,'ink','wing')
                rod('Hydraulic cylinder',pt(vm,.509,-.06),pt(vm,.627,.12),min(1.29, .010*chord(vm))*u,'smoke','wing')
                rod('Spoiler link',pt(vm,.536,.56),pt(vm,.65,.68),min(.78,.006*chord(vm))*u,'silver','wing',key)
        if not j:
            key=panel_joint('flap','flaps',a0,b,trailing,36 if not light else 31,-1)
            tracks=slatted or k in ('regional','strut','tecnam','propfan','ramp','freight','contra','classic','commuter','survey')
            ext=.113 if tracks else .028
            d.RIG[key]['travel']=(-ext*chord(b)*u,0,-ext*.25*chord(b)*u)
            section_patch('Flap',pt,a0+(.009 if sweep>150 else .002),b-.004,trailing+.014,1,'white','wing',key)
            for i,v in enumerate(span(a0+.054,b-.043,3 if L>=35 else 2)):
                x,z=wp(v,trailing)
                r=chord(v)
                if not tracks:
                    rod('Flap horn',pt(v,.722,-.74),pt(v,.76,-1.37),r*.012*u,'silver','wing',key)
                    continue
                # Fairings are two shells separated at the carriage, never
                # a fixed canoe running across the entire flap travel.
                for moving in (False,True):
                    sections=[(.037,.016),(.067,.031),(.158,.026),(.292,.009),(.345,.001)] if moving else [
                        (-.33,.001),(-.257,.022),(-.142,.035),(-.092,.032),(-.058,.019)]
                    base=z-.086*r
                    strip('Aft carriage' if moving else 'Track shroud',
                          [[P(x+f*r,side*tip*v+w*r*cos(t),base+w*r*sin(t)) for t in span(0,tau,18)[:-1]]
                          for f,w in c.sampled(sections,.025)],'white','wing',key if moving else None,True,True)
                rod('Carriage bracket',pt(v,.805,-.9),P(x+.09*r,side*tip*v,z-.087*r),.009*r*u,'silver','wing',key)
        else:
            key=panel_joint('aileron','ailerons',a0,b,trailing,22,-side)
            section_patch('Aileron',pt,a0+.004,b-.004,trailing+.016,1,'white','wing',key)
    x,z=wp(1)
    if end in ('shark','fin','fence'):
        for sign in ([1,-1] if end=='fence' else [1]):
            height=tc*(1.43 if end=='shark' else .82 if end=='fin' else .60 if sign>0 else .35)
            if id=='p2006t':height=tc*1.01
            def wt(v,f,h):
                lean=(.7 if end=='shark' else .5)*tc
                return P(x+lean*v+(f-.25)*tc*(.84-.64*v),side*(tip-tc*.085*(1-v)**3+
                           d.naca(f,.085)*tc*h*(1-v*.74)),z+sign*height*v**1.38)
            section_patch('Winglet',wt,0,.86,0,1,'paint','wingtip')
            section_patch('Winglet cap',wt,.86,1,0,1,'silver','wingtip')
    if end=='tank':ell('Wing tip tank',x,side*(tip-11),z,69,14,14,'paint','wingtip')
    ell('Navigation light',x,side*(tip-2),z,4,2,2,'red' if side>0 else 'green','wingtip')
    if k in ('strut','cub'):
        for f in (.23,.67):
            rod('Lift strut',P(le+ch*.15,side*W*.75,Z-R*.63),pt(.53,f,-.8),u*(3.1 if f<.5 else 2),'silver','wing')
    if k=='biplane':
        def lower(v,f,h):
            t=max(0,(v-.899)/.03)
            trim=.46*(1-math.sqrt(max(.003,1-t*t)))
            return pt(v,trim+(1-2*trim)*f,h*(1-2*trim))+P(540,0,-1.71*R)
        section_patch('Lower root',lower,.049,.13,0,1,'white','wing')
        section_patch('Lower plane',lower,.13,.899,0,.73,'white','wing')
        joint('lower_flap_'+tag,lower(.1,.73,0),lower(.86,.73,0)-lower(.1,.73,0),rad(31),'flaps','wing',
              probe=lower(.25,.96,0),want=(0,0,-1))
        section_patch('Lower trailing edge',lower,.14,.893,.76,1,'white','wing','lower_flap_'+tag)
        section_patch('Lower wing tip',lower,.899,.929,0,1,'white','wing',n=14)
        for v in (.132,.664):
            for f in (.17,.60):rod('Interplane strut',lower(v,f,1),pt(v,f,-1),u*4,'silver','wing')
        for x,y in ((.13,.66),(.66,.13)):
            rod('Flying wire',lower(x,.23,1),pt(y,.24,-1),u*.62,'ink','wing')


def empennage():
    hz=ht*th
    base=station(876)[1]
    xr,te,xh,ct,dh=DETAIL[id][:5]
    rounded=tail in ('round','acro','twin')
    # A straight hinge and separate fixed root/tip inserts leave the aft
    # cone and vertical surfaces out of the elevator's swept volume.
    taper=.817 if rounded else .936
    def outline(v):
        start=xr+(xh-xr)*v
        width=(te-xr)*(1-v)+ct*v
        t=max(0,(v-taper)/(1-taper))
        shrink=1-math.sqrt(max(.004,1-t*t))
        return start+.42*width*shrink,width*(1-shrink)
    for side,tag in sides:
        def hp(v,f,h=0):
            x,width=outline(v)
            z=base+(ht-base-3)*v if tail=='vee' else hz+v*dh
            return P(x+f*width,side*v*hs,z+h*width*d.naca(f,.106-.029*v))
        a0=max(.092,(18 if tail=='tee' else W*.47)/hs)
        if tail not in ('twin','vee'):a0=max(a0,(.17*(te-xr)+2)/hs)
        limit=min(taper,.824) if tail in ('twin','endplates') or id=='an10' else taper
        seam=.684 if tail not in ('round','acro') else .57
        section_patch('Tail root',hp,0,a0,0,1,'white','hstab',n=4)
        section_patch('Tailplane',hp,a0,limit,0,seam-.008,'white','hstab')
        section_patch('Tail tip',hp,limit,1,0,1,'white','hstab',n=19)
        key='elevator_'+tag
        joint(key,hp(a0,seam),hp(limit,seam)-hp(a0,seam),rad(23),'elevators','hstab',
              probe=hp(.5,1),want=(0,0,1))
        section_patch('Pitch surface',hp,a0+(.029 if tail=='vee' else .009),limit-(.029 if tail=='vee' else .009),seam+.012,1,'white','hstab',key)
        if tail=='vee':
            # Twin ventral fins emerge from the narrow underside of the cone.
            z=station(858)[1]
            foil('Ventral fin',[(P(895,side*26,z-53),45*u),(P(849,side*16,z-29),78*u),
                                 (P(806,side*7,z-2),108*u)],
                 (-1,0,0),(0,1,0),'paint','vstab')
        elif tail=='endplates' or id=='an10':
            y=side*hs*.915
            z=hz+dh*.915
            foil('Auxiliary fin',[(P(897,y,z-38),58*u),(P(861,y,z),122*u),
                                   (P(897,y,z+(55 if tail=='endplates' else 8)),64*u)],
                 (-1,0,0),(0,1,0),'paint','vstab')
    if tail=='vee':return
    for side,tag in (sides if tail=='twin' else [(0,'C')]):
        y=side*hs*.91
        z0=hz-(.58 if id=='an14' else .35)*(ht-hz) if side else base
        z1=ht-36 if tail=='radar' else ht
        # Linearly swept rudder hinge with a smoothly faired dorsal root.
        # Only the fixed leading edge inherits the dorsal fillet.
        hinge0=fin+(982-fin)*(.57 if rounded else .647)
        hinge1=ft+fc*(.59 if rounded else .651)
        cap=.78 if rounded else .954
        def vp(v,f,h=0):
            t=max(0,(v-cap)/(1-cap))
            bend=1-math.sqrt(max(.004,1-t*t))
            ax=hinge0+(hinge1-hinge0)*v
            dx=fin+(ft-fin)*v+max(0,ft-fin)*.225*(1-(1-v)**9)*(1-v)
            end=982+(ft+fc-982)*v
            width=end-dx
            x=dx+(ax-dx)*(f/.66) if f<=.66 else ax+(end-ax)*(f-.66)/.34
            return P(ax+(x-ax)*(1-bend),y+d.naca(f,.105-.027*v)*width*(1-bend)*h,z0+(z1-z0)*v)
        # Preserve a continuous fixed spar through the tailplane junction.
        bottom=max(hz+dh*.91+11 if side else hz+14,base+(.0 if side else .55)*R)
        if tail=='tee':bottom=base+.53*R
        if tail=='radar':bottom=max(bottom,base+25)
        begin=max(.04,(bottom-z0)/(z1-z0))
        finish=min(cap,((hz-14 if tail=='tee' else z1-33 if tail=='radar' else z1)-z0)/(z1-z0))
        assert begin<finish-.15,(id,begin,finish)
        section_patch('Fin fillet',vp,0,begin,0,1,'white','vstab',n=17)
        section_patch('Vertical fin',vp,begin,finish,0,.652,'white','vstab',n=18)
        section_patch('Fin crown',vp,finish,1,0,1,'paint','vstab',n=18)
        key='rudder_'+tag
        p=vp(begin,.66)
        joint(key,p,vp(finish,.66)-p,rad(26),'rudder','vstab')
        section_patch('Yaw surface',vp,begin+(.026 if tail=='radar' else .006),finish-.006,.674,1,'paint','vstab',key,n=20)
    if tail not in ('tee','twin'):
        ell('Tailplane saddle',865,0,(hz+base)*.5,89,W*.23,abs(hz-base)*.56+7,'white','hstab')
    if tail=='tee':ell('Fin bullet',ft+.45*fc,0,hz,min(.82*fc,999-ft-.45*fc),10,11,'white','hstab')
    if tail=='radar':
        ell('Radar mount',737,0,ht-35,55,26,26,'white','vstab')
        ell('Radar disc',737,0,ht-20,157,157,20,'smoke','vstab')
        ell('Radome',737,0,ht-15,153,153,15,'white','vstab')
        revolve('Auxiliary exhaust',919,0,base-4,[(0,20),(58,14)],'silver')
        revolve('Auxiliary nozzle',974,0,base-4,[(0,12),(5,12)],'dark')


beta=id in ('dhc6-400','c408','l410ng','kingair260','kingair360','kingair360er','an28','an38','an70','an132','an140')
def propeller(s,y,z,n,tag,sign,r,spinner):
    center=P(s,y,z)
    key='prop_'+tag
    spin(key,center,(sign,0,0),248,'engine')
    revolve('Spinner',s,y,z,[(-spinner,.36),(-.78*spinner,r*.089),(-.41*spinner,r*.129),
        (0,r*.148),(.074*r,r*.143)],'silver',key)
    for i in range(n):
        theta=tau*i/n+pi*.5
        dy,dz=cos(theta),sin(theta)
        blade=key+'_'+str(i)
        axis=(0,dy,dz)
        parent=key
        if beta:
            parent='beta_'+blade
            joint(parent,center,axis,rad(-31*sign),'reverse','engine',key)
            rod('Pitch bearing',center,center+Vector(axis)*r*.18*u,.044*r*u,'silver','engine',parent)
        if id!='carboncub':
            joint(blade,center,axis,rad(46*sign),'pitch','engine',parent)
        else:blade=key
        def blade_section(t):
            sweep=(.18 if id=='an70' else .051)*t**3
            width=(.036+.055*sin(t*pi))*(1-.56*t**4)
            beta=sign*rad(45-t*32)
            row=[]
            for q in span(0,tau,14)[:-1]:
                dx=width*(cos(q)*sin(beta)+.164*sin(q)*cos(beta))
                tang=width*(cos(q)*cos(beta)-.164*sin(q)*sin(beta))+sign*sweep
                row.append(P(s+r*dx,y+r*(dy*t-tang*dz),z+r*(dz*t+tang*dy)))
            return row
        for x,endp,mat in ((.112,.926,'smoke'),(.926,.965,'gold'),(.965,1,'ink')):
            strip('Twisted blade',[blade_section(t) for t in span(x,endp,13 if x<.5 else 3)],mat,'engine',blade,True,True)

def fan(s,y,z,tag):
    center=P(s,y,z)
    key='rotor_'+tag
    spin(key,center,(1,0,0),510,'engine')
    count=20 if id=='acj220' else 26 if id=='belugaxl' else 30 if id=='an124' else 22
    outline=[(.25,.17,-.06),(.23,.48,-.04),(.15,.83,.068),(.21,1,.13),
             (.34,1,.13+4.3/count),(.35,.86,.071+4.3/count),(.39,.51,-.041+4.3/count),(.37,.17,-.021)]
    c.rotor_blades('Fan blades',center,[(dx*rp*u,m*rp*u,t) for dx,m,t in outline],
                   count,.023*rp*u,d.M['silver'],key)
    revolve('Fan duct',s,y,z,[(.45*rp,rp),(.52*rp,rp)],'dark')
    revolve('Spinner',s,y,z,[(dx*rp,m*rp) for dx,m in [(-.013,.009),(.017,.08),(.13,.18),(.32,.232)]],'smoke',key)
    if id in ('acj220','belugaxl','c929','c939'):
        # An individual spinner marking is part of the rotor, not the intake.
        strip('Spinner spiral '+tag,[[P(s+rp*(.01+.25*t),y+rp*(.08+.15*t)*cos(7*t+q),
              z+rp*(.08+.15*t)*sin(7*t+q)) for q in (0,.29)] for t in span(0,1,42)],'white','engine',key)

def engine(i,y,tag):
    s=ex+(sweep*(abs(y)-eng[0])/tip*.86 if i else 0)
    z=ez+(rise*(abs(y)-eng[0])/tip if i else 0)
    if k=='boat':s+=21
    if id=='an124' and i:z+=8
    r=nr
    pusher=k=='boat'
    forward=1 if pusher else -1
    if nb:
        sign=-1 if y<0 and id in ('da42','da62','seminole') else 1
        propeller(s,y,z,nb,tag,sign,rp,ex if eng==(0,) and not pusher else .29*rp)
        if id in ('an22','an70'):
            propeller(s+.28*rp,y,z,6 if id=='an70' else 4,tag+'b',-1,.987*rp,.24*rp)
            s+=.28*rp
        s-=forward*.13*rp
    else:fan(s,y,z,tag)
    px,pz=wp(abs(y)/tip,.33)
    reach=max(r*2.71,(px-s)*.86) if nb else r*2.81
    if k=='kingER':reach+=19
    if y and nb:reach=min(reach,(wp(abs(y)/tip,.624)[0]-s)/1.023)
    if pusher:reach=78
    if not y and nb and not pusher:reach=C-s+22
    def at(v):return s-forward*v*reach
    def ring(v,m,t):
        return P(at(v),y+m*r*sin(t),z+m*r*cos(t))
    def shell(name,profile,mat,ang=(0,tau),key=None):
        strip(name,[[ring(v,m,t) for t in span(*ang,50 if ang==(0,tau) else 24)] for v,m in profile],mat,'engine',key)
    mouth=.72 if nb else rp/r*1.009
    shell('Intake lip',[(.123,mouth),(.046,mouth),(.021,mouth+.006),(.007,mouth+.021),
        (.002,mouth+.042),(.001,.902),(.005,.918),(.019,.942),(.038,.961),(.065,.973)],'silver')
    shell('Inlet wall',[(.12,mouth),(.26,mouth)],'ink')
    # Independently hinged cowls. Separate internal cylinders, compressor
    # case and tubing stay in the bay with the cowl open.
    stop=.57 if nb else .53
    if pusher:stop=.42
    casing=[(v,m) for v,m in c.sampled([(.068,.975),(.16,1),(.29,.999),(stop,.936)],.035)]
    for side,letter in sides:
        t0,t1=(.19,2.75) if side>0 else (-.19,-2.75)
        key='cowl_'+tag+letter
        joint(key,ring(.07,1,t0),(1,0,0),rad(48),'engine_access' if nb else 'fan_cowl','engine',
              probe=ring(.32,1,t1),want=(0,side,0))
        shell('Cowl panel',casing,'white',(t0,t1),key)
        rod('Cowl latch',ring(.23,1.01,.8*t1),ring(.28,1.01,.8*t1),r*.031*u,'silver','engine',key)
    shell('Spine',casing,'white',(-.18,.18))
    shell('Keel',casing,'paint',(2.76,tau-2.76))
    for v,w,m,color in ((.115,stop,.727,'ink'),(.147,.195,.83,'silver'),(.31,.37,.81,'smoke'),
                          (.436,.46,.84,'silver'),(.49,stop,.86,'smoke')):
        revolve('Powerplant '+tag,at(v),y,z,[(0,r*m),(at(w)-at(v),r*m)],color)
    if id in ('an2','an14'):
        for theta in span(0,tau,9)[:-1]:
            rod('Radial cylinder',ring(.215,.31,theta),ring(.215,.885,theta),.139*r*u,'silver','engine')
            rod('Cylinder head',ring(.215,.79,theta),ring(.215,.884,theta),.156*r*u,'smoke','engine')
    for t in span(0,tau,10)[:-1]:
        rod('Accessory line',ring(.15,.837,t),ring(.517,.84,t+.45),r*.037*u,'silver','engine')
    if not nb:
        rev=None
        if k not in ('vision','blown'):
            rev='sleeve_'+tag
            slide(rev,'reverse','engine',(-.139*reach*u,0,0))
            shell('Reverser cascade',[(stop,.789),(.72,.762)],'dark')
            for t in span(0,tau,34)[:-1]:
                rod('Cascade vane',ring(stop,.792,t),ring(.71,.771,t+.16),u*r*.021,'silver','engine')
        shell('Bypass nozzle',[(stop+.003,.935),(.74,.845),(.765,.811),(.765,.784),(.54,.849)],'white',key=rev)
        revolve('Core exhaust',s,y,z,[(reach*v,m*r) for v,m in ((.41,.59),(.8,.574),(.931,.454),(.95,.446))],'smoke')
        revolve('Tail cone',s,y,z,[(reach*.94,r*.32),(reach*.976,r*.23),(reach*1.07,r*.069)],'silver')
    else:
        shell('Tapered nacelle',c.sampled([(stop,.934),(.688,.891),(.786,.79),(.914,.58),(1,.185),(1.023,.01)],.026),'white')
        for side in (-1,1):
            bar('Exhaust duct',(at(.64),y+side*r*.64,z-.46*r),(at(.792),y+side*r*.88,z-.6*r),
                .12*r,'smoke','engine')
        if k=='kingER':
            # Raised aft nacelle tank, faired down before the flap. The
            # standard 360 shares the wing planform, not this crown.
            sections=[(314,.12,.18),(340,.64,.39),(388,.81,.46),(423,.66,.40),(438,.35,.31),(446,.025,.19)]
            strip('Extended range nacelle tank',[[P(q,y+r*w*cos(t),pz+r*(h+.76*w*sin(t)))
                  for t in span(0,tau,44)[:-1]] for q,w,h in c.sampled(sections,5)],'white','engine',None,True,True)
            ell('Nacelle filler',392,y,pz+43,4,4,1,'silver','engine')
    if y and nb and not slatted:
        # The engine blends into a formed leading-edge saddle. It narrows
        # before the flap spar, leaving the moving trailing edge clear.
        end0=wp(abs(y)/tip,.44 if spoilers else .58)[0]
        forjoin=at(.72)
        profiles=[(0,.625,0),(.34,.70,.34),(.61,.69,.73),(.84,.53,.96),(1,.117,1)]
        strip('Nacelle saddle',[[P(forjoin+(end0-forjoin)*q,y+scale*r*cos(t),
              z+(pz-z)*mix+r*scale*.79*sin(t)) for t in span(0,tau,32)[:-1]]
              for q,scale,mix in c.sampled(profiles,.079)],'white','engine',None,True,True)
    if y or pusher or not nb:
        # Swept pylons between discrete engine stations and the wing box.
        if k=='vision':
            px,pz=526,Z+R*.29
            saddle=[(456,1,201,3),(478,10,198,14),(531,15,193,26),
                    (577,11,190,29),(610,1,185,4)]
            strip('Dorsal engine saddle',[[P(q,w*cos(t),cz+h*sin(t)) for t in span(0,tau,40)[:-1]]
                  for q,w,cz,h in c.sampled(saddle,4)],'white','engine',None,True,True)
        elif not y:px,pz=(526,Z+R*.68)
        reachWing=chord(abs(y)/tip)
        # Terminate the pylon between the leading slat and the flap spar.
        fore=px-.045*reachWing
        if not nb and k not in ('vision','blown'):
            # A narrow pylon shoe mounts on the fixed fan case. Start
            # sweeping the pylon aft only after it clears the sliding sleeve.
            foil('Pylon',[(P(at(.294),y,z+.74*r),reach*.267*u),
                          (P(at(.32),y,z+.995*r),reach*.27*u),
                          (P(fore,y,pz),reachWing*.307*u)],(-1,0,0),(0,1,0),'white','engine',tc=.145)
        else:
            foil('Pylon',[(P(at(.43),y,z),reach*.309*u),(P(fore,y,pz),reachWing*.307*u)],(-1,0,0),(0,1,0),'white','engine',tc=.148)


fixed=gear in ('tail','fixed')
def landing(tag,y,forward=False):
    x=nose if forward else main
    if not forward and gear=='wing':x=min(x,le+.465*ch)
    r=rw*(.41 if gear=='tail' else .79) if forward else rw
    m=1 if forward else axles
    n=(2 if L>20 else 1) if forward else pairs
    w=.52*r
    half=r*(.91 if n==2 else .58)
    run=r*(1.13*m+.275)
    base=station(x)
    belly=base[1]-base[2]
    parent=None
    if fixed:
        attach=P(x+17,y*.29,belly+R*.29)
        rod('Fixed spring leg',attach,P(x,y,r),.122*r*u,'silver','gear')
        if not forward:
            rod('Drag brace',P(x+70,y*.29,belly+R*.2),P(x,y,r*1.19),.073*r*u,'smoke','gear')
        if id=='extrang' and not forward:ell('Wheel spat',x+6,y,r*1.52,61,17,r*.89,'paint','gear')
    else:
        # Oleo compresses as wheels are drawn into the well. The fairing
        # is faired into the hull or nacelle, not a rectangular guard plate.
        bay=y
        if not forward and gear in ('wing','body'):bay=math.copysign(.46*W,y)
        if not forward and gear=='boat':bay=math.copysign(24,y)
        if forward or gear in ('wing','body'):
            floor=belly+(.06 if forward else .235)*R
        elif gear=='nacelle':floor=Z+.43*R-nr
        elif gear=='boat':floor=89
        else:floor=Z-.947*R
        floor=max(floor,1.46*r)
        center=floor+1.43*r
        zhigh=center+1.58*r
        if not forward and gear in ('pod','nacelle'):
            inside=gear=='nacelle'
            breadth=max(half*1.31,nr*.97 if inside else r*1.59)
            zhigh=max(zhigh, Z+R*.895 if inside else Z+.06*R)
            if id in ('p2006t','l410ng'):zhigh=max(zhigh,Z+.26*R)
            extent=run+max(r*2.45,42 if inside else 57)
            if id in ('l410ng','p2006t'):extent=60 if id=='l410ng' else 77
            facing=math.copysign(1,y)
            # A single loft curves from the lower lip into the belly; the
            # inner half is longer to avoid a floating pod on wide tracks.
            inner=breadth if inside else max(breadth,abs(y)-.26*W)
            def cross(q,t):
                width=inner if sin(t)<0 else breadth
                r0=math.sqrt(max(.000001,1-max(0,(abs(q)-run)/(extent-run))**2))
                return P(x+q,y+facing*width*sin(t)*r0,
                         floor+.5*(zhigh-floor)*(1+r0*cos(t)))
            lip1=pi-math.asin(half/breadth)
            lip2=-pi+math.asin(half/inner)
            arcs=span(lip2,lip1,37)
            for sign in (-1,1):
                # End jambs finish the throat between the curved pod and
                # the flat door rail. Leave space for the last pair of tyres.
                strip('Well ends',[[P(x+sign*run,y+half*t,floor+dh) for dh in (-.012*r,.49*r)]
                      for t in [-1.08,1.08]],'silver','gear')
                strip('Sponson cap',[[cross(sign*q,t) for t in arcs+span(lip1,lip2+tau,13)[1:-1]]
                      for q in (run+(extent-run)*sin(a) for a in span(0,pi/2,21))],'white','gear',None,True,False)
                strip('Well jamb',[[cross(q,t) if not h else P(x+q,y+sign*half,floor)
                    for h in [0,1]] for q in [-run,run] for t in [lip1 if sign==facing else lip2]],'silver','gear')
            strip('Sponson shoulder',[[cross(q,t) for t in arcs] for q in [-run,run]],'white','gear')
        # Stagger the two bay types. Side pods have transverse sliding
        # leaves. Inboard-moving struts need the leaves parked fore and aft.
        for sign in (-1,1):
            key='bay_'+tag+str(sign)
            timing=[(0,0),(.845,0),(1,1)]
            if bay==y:
                slide(key,'gear','gear',(0,-sign*half*1.055*u,-r*.208*u),motion=timing)
                strip('Wheel bay leaf',[[P(x+s,bay+sign*(half*1.055+v),floor+r*(.208+.04*(v/half)**2)+dz)
                   for v,dz in [(0,0),(half*.48,0),(half,0),(half,.063*r),(half*.48,.063*r),(0,.063*r)]]
                   for s in [-run,run]],'white','gear',key,True,True)
            else:
                slide(key,'gear','gear',(sign*run*1.035*u,0,-r*.216*u),motion=timing)
                strip('Wheel bay leaf',[[P(x+sign*(run*1.035+s),bay+v,floor+r*(.216+.05*(v/half)**2)+dz)
                       for v,dz in [(-half,0),(0,0),(half,0),(half,.076*r),(0,.076*r),(-half,.076*r)]]
                       for s in [0,run]],'white','gear',key,True,True)
        parent='gear_'+tag
        # Inboard translation and telescopic stroke use distinct phases.
        slide(parent,'gear','gear',(0,(bay-y)*u,(center-r)*u),motion=[(0,0),(.12,0),(.82,1),(1,1)])
        bar('Lower oleo',(x,y,r),(x,y,r*2.12),.134*r,'silver','gear',parent)
        bar('Fork',(x,y,r),(x-.37*r,y,r*1.77),.107*r,'ink','gear',parent)
        # Match the lower end of the cylinder to the translated wheel fork.
        support='oleo_'+tag
        offset=Vector((0,(bay-y)*u,(center-r)*u))
        vec=Vector((0,(bay-y)*u,(center-r)*u))
        segments=8 if gear=='nacelle' and not forward else 4
        for j in range(segments):
            h=j/segments
            key=support+str(j)
            slide(key,'gear','gear',offset*(1-h),motion=[(0,0),(.12,0),(.82,1),(1,1)])
            origin=P(x,y,r*1.67)+vec*h
            rod('Sleeve',origin,origin+vec*(1.07/segments),.119*r*u*(1+h*.81),'silver' if j<2 else 'smoke','gear',key)
        if m>1:
            key='bogie_'+tag
            joint(key,P(x,y,r),(0,-1,0),rad(7 if id=='belugaxl' else 3),'gear','gear',parent,
                 motion=[(0,0),(.09,1),(.21,0),(1,0)])
            parent=key
            bar('Bogie beam',(x-1.12*r*(m-1),y,r),(x+1.12*r*(m-1),y,r),r*.179,'silver','gear',key)
    for j in range(m):
        sx=x+(j-(m-1)/2)*2.24*r
        key='wheel_'+tag+(str(j) if m>1 else '')
        joint(key,P(sx,y,r),(0,1,0),5*tau,'wheels','gear',parent)
        for v in ([-.412,.412] if n==2 else [0]):
            tire('Tyre '+tag,P(sx,y+v*r,r),r*u,w*u,key)
        if n>1:bar('Axle',(sx,y-.4*r,r),(sx,y+.4*r,r),.16*r,'silver','gear',key)


labels={
'flaps':('襟翼','Flaps','フラップ'),'slats':('前緣縫翼','Slats','スラット'),
'spoilers':('擾流板','Spoilers','スポイラー'),'ailerons':('副翼','Ailerons','エルロン'),
'elevators':('升降舵','Elevators','エレベーター'),'rudder':('方向舵','Rudder','ラダー'),
'gear':('起落架','Landing gear','降着装置'),'wheels':('機輪','Wheels','車輪'),
'pitch':('螺旋槳變距','Propeller pitch','プロペラピッチ'),
'reverse':('反推','Reverse thrust','逆推力'),'fan_cowl':('風扇整流罩','Fan cowls','ファンカウル'),
'engine_access':('引擎檢修蓋','Engine access','エンジンカウル'),
'cabin_doors':('客艙門','Cabin door','客室ドア'),'cargo_aft':('後貨艙跳板','Rear ramp','後部ランプ'),
'nose_hatch':('前貨艙門','Forward cargo door','前部貨物扉')}
if tail=='vee':labels['elevators']=('V 尾舵面','Ruddervators','ラダーベーター')

def animate():
    bpy.context.scene.render.fps=60
    for key,r in d.RIG.items():
        ch=r['channel']
        obj=r['object']
        obj.animation_data_clear()
        if 'rpm' in r:
            track=[(0,0),(.36,.14),(1.82,1.6),(2.3,1.76),(5,1.76)]
        elif ch=='gear':
            steps=r['motion']
            track=steps+[(2.26-t,v) for t,v in reversed(steps)]
        elif ch in ('cabin_doors','cargo_aft','nose_hatch','engine_access','fan_cowl'):
            steps=r.get('motion',[(0,0),(1,1)])
            track=[(0,0)]+[(3.24+.74*t,v) for t,v in steps]+[(5-.74*t,v) for t,v in reversed(steps)]
        elif ch=='reverse':
            track=[(0,0),(2.32,0),(2.69,1),(2.84,1),(3.19,0)]
        elif ch=='wheels':
            track=[(0,0),(.76,.68),(2.26,1)]
        else:
            track=[(0,0),(.82,1),(1.6,-1 if ch in ('ailerons','elevators','rudder') else .61),(2.24,0)]
        if ch=='elevators' and r.get('motion'):
            # Reproduce the different up/down mechanical stops of An-70.
            reverse_stop=r['motion'][0][1]
            track=[(t,value if value>=0 else reverse_stop) for t,value in track]
        c.keyframe_joint(r,track)
        if 'travel' in r:
            for t,value in track:
                obj.location=Vector(r['pivot'])+Vector(r['travel'])*value
                obj.keyframe_insert('location',frame=round(1+60*t))
    return 301

def generate():
    hull()
    if id in ('an22','an70'):
        from antonov_tails import tail_unit
        tail_anchors=tail_unit(id)
    else:
        empennage()
    for side,tag in sides:
        wing(side,tag)
        for i,y in enumerate(eng):
            if y or side>0:engine(i,side*y,tag+str(i))
        landing(tag,side*track)
    if id=='an124':
        landing('NL',15,True)
        landing('NR',-15,True)
    else:landing('N',0,True)
    opts=dict(batch=312,revision=2,wheelRadius=rw*.012,wheelCycleTurns=5,fixedGear=fixed,
              tailwheel=gear=='tail',takeoffFlaps=.40,betaProp=beta,
              concept=k in ('concept','study'),engines=1 if not eng[0] else 2*len(eng))
    if nb:opts['propellerBlades']=nb
    if axles>1:opts['bogiePitch']=7 if id=='belugaxl' else 3
    anchors=dict(cockpit=skin(C+.4*W,.15),windshield=skin(C+.26*W,1.12),fuselage=skin(T-65,.63),
        engine=P(ex,eng[0],ez),wingtip=P(wp(1)[0],tip,wp(1)[1]),wing=P(wp(.56)[0],tip*.56,wp(.56)[1]),
        hstab=P(882,hs*.51,ht*th),vstab=P(ft+.38*fc,hs*.91 if tail=='twin' else 0,ht*.88),
        gear=P(main,track,rw))
    if id in ('an22','an70'):
        anchors['vstab'],anchors['hstab']=tail_anchors
    for ob in d.OBJECTS:
        ob['modelLabel']=True
    prepare_skin()
    opts['viewExtent']=round(max(6.28,6.1*B/L),3)
    controls=[(key,tr(*name),-1 if key in ('ailerons','elevators','rudder') else 0) for key,name in labels.items()
              if any(r['channel']==key for r in d.RIG.values())]
    label=' / CONCEPT ONLY' if opts['concept'] else ' / exterior study'
    d.export_model(id,id,'SKY ARCHIVE / '+id.upper()+label,controls,anchors,animate,takeoff=opts)
if __name__=='__main__':generate()
