"""Sikorsky S-92A+ offshore transport. Metres from radar nose.
OEM multi-mission brochure pp 5,7,14 and Offshore Norge 074 Appendix E3.
Longitudinal datum closes the two swept discs over the 20.88 m D-value.
"""
from bell_singles import *
from build_an124 import stencil

D,R,M=20.88,8.585,5.85
T=M+D-R-1.675
def P(s,y,z):return Vector((D/2-R+M-s,y,z))

# Use a deep semi-square pressure section amidships. After the cabin the
# lower skin sweeps up into a 1.9 m wide ramp under the narrow tailboom.
BODY=[(0,.012,1.087,1.122,2),(.043,.222,.938,1.252,2),(.175,.508,.808,1.404,2.17),
      (.453,.752,.72,1.538,2.386),(.724,.871,.707,1.651,2.587),(1.02,.969,.662,1.821,2.81),
      (1.343,1.053,.628,2.122,3.091),(1.751,1.106,.596,2.581,3.231),
      (2.007,1.154,.58,2.799,3.544),(2.41,1.196,.566,2.923,3.894),
      (2.946,1.224,.56,2.958,4.114),(3.718,1.234,.55,2.985,4.378),
      (6.281,1.236,.542,3.032,4.566),(8.695,1.231,.554,3.026,4.679),
      (9.648,1.22,.617,3.019,4.72),(10.186,1.198,.704,2.914,4.624),
      (10.767,1.172,.918,2.829,4.472),(11.661,1.086,1.479,2.647,4.086),
      (12.167,1.009,1.939,2.505,3.738),(12.451,.873,2.116,2.441,3.107),
      (12.777,.574,2.24,2.371,2.801),(12.846,.103,2.29,2.323,2.119)]
LO,HI=-.804,.947
@lru_cache(maxsize=26000)
def dims(s):return c.profile(BODY,s)

def skin(j,s,t,d=0):
    w,b,h,n=dims(s)
    si=sin(t)
    f=0 if abs(t)>pi/2-.000001 else max(0,1-abs(si)**n)**(1/n)
    return P(s,j*(w+d)*f,.5*(b+h)+(.5*(h-b)+d)*si)
def sector(j,l,r,t0=LO,t1=HI):
    def pt(u,v,d=0):
        t=t0+(t1-t0)*v
        a=l(t) if callable(l) else l
        b=r(t) if callable(r) else r
        return skin(j,a+(b-a)*u,t,d)
    return pt

def keel(j,s,y):
    w,b,h,n=dims(s)
    return P(s,j*y,.5*(b+h)-.5*(h-b)*max(0,1-(y/w)**n)**(1/n))

def belly(j):
    for a,b,cut,n in [(0,1.23,0,26),(1.23,2.848,.352,11),(2.848,9.121,0,15),
                      (9.121,12.118,.95,36),(12.118,12.846,0,18)]:
        def row(s):
            end=abs(skin(j,s,LO).y)
            return [keel(j,s,y) for y in span(cut,end,19)]
        strip('Belly',[row(s) for s in span(a,b,n)],'coat','fuselage')
    def well(s,y):return keel(j,s,y)
    def liner(s,y):return P(s,j*y,1.316)
    for s in [1.23,2.848]:
        strip('Well lip',[[fn(s,y) for y in span(0,.352,9)] for fn in (well,liner)],'seal','gear')
    strip('Well lip',[[fn(s,.352) for s in span(1.23,2.848,18)] for fn in (well,liner)],'seal','gear')
    pad('Wheelhouse',P(2.039,.176*j,1.328),F,Y,U,.81,.176,.012,'kevlar','gear')

def bogie(j,side):
    main=j!=0
    s,r,b=(8.658,.261,1.111) if main else (2.458,.224,1.016)
    o=P(s,j*1.59,r)
    p=P(s,j*1.59,b)
    leg='leg_'+side
    wh='wheel_'+side
    joint(leg,p,Y,rad(90 if main else -90),'gear','gear',
          motion=[(0,0),(.041,0),(.953,1),(1,1)])
    rod('Trunnion',p-.212*Y,p+.212*Y,.067,'steel','gear',leg,19)
    for v in (-1,1):
        a=p+.201*v*Y
        rod('Socket',a,a+v*.068*Y,.079,'kevlar','gear',None,24)
        rod('Mount',a+v*.049*Y,a+v*.049*Y+.268*U,.032,'steel','gear')
    knee=o.lerp(p,.417)
    rod('Outer barrel',knee,p,.066,'enamel','gear',leg,22)
    rod('Seal',knee,knee+.052*U,.075,'seal','gear',leg,23)
    rod('Oleo',o,knee+.023*U,.041,'silver','gear',leg,20)
    rod('Stub axle',o-.157*Y,o+.157*Y,.047,'steel','gear',leg)
    # Keep the torque links and brake hoses on the rotating leg.
    tip=o.lerp(knee,.654)+(.12 if main else -.113)*F
    for t in [.104,1.154]:
        rod('Scissors',o.lerp(knee,t),tip,.019,'seal','gear',leg)
    for t in (o,tip,knee):
        rod('Link pin',t-.055*Y,t+.055*Y,.013,'silvergrey','gear',leg)
    rail('Hydraulic line',[p-.061*F,knee-.08*F,o-.06*F,o],.011,'sole','gear',leg)
    joint(wh,o,Y,4*tau,'wheels','gear',leg)
    for v in (-1,1):
        center=o+v*(.161 if main else .149)*Y
        width=.167 if main else .141
        tire('Tyre',center,r,width,wh)
        q=center+v*.526*width*Y
        rod('Wheel rim',q,q+v*.012*Y,r*.495,'enamel','gear',wh,28)
        rod('Dust cover',q+.009*v*Y,q+.032*v*Y,r*.198,'silvergrey','gear',wh,18)
        for t in span(0,tau,8)[:-1]:
            a=q+r*.357*(cos(t)*U+sin(t)*F)
            rod('Bolt',a+v*.011*Y,a+v*.02*Y,.012,'silvergrey','gear',wh,8)

TANK=[(4.511,.146,1.172,.996,1.124),(4.616,.55,1.491,.859,1.302),
      (4.902,.712,1.732,.793,1.438),(5.287,.788,1.836,.741,1.559),
      (6.331,.793,1.837,.691,1.699),(7.683,.793,1.837,.677,1.745),
      (8.932,.794,1.836,.662,1.724),(9.737,.794,1.836,.701,1.548),
      (10.017,.782,1.794,.762,1.398),(10.38,.664,1.715,.849,1.138),
      (10.589,.401,1.563,.937,1.02),(10.654,.082,1.517,.956,.99)]
def pontoon(j):
    @lru_cache(maxsize=1024)
    def dim(s):return c.profile(TANK,s)
    def side(s,t):
        w,y,b,h=dim(s)
        def root(x):return math.copysign(abs(x)**.584,x)
        return P(s,j*(y+w*root(cos(t))),.5*(h+b)+.5*(h-b)*root(sin(t)))
    def bot(s,y):
        w,q,b,h=dim(s)
        return P(s,j*y,.5*(b+h)-.5*(h-b)*max(0,1-abs((y-q)/w)**3.425)**.292)
    # Fixed tanks wrap around three surfaces of the wheel bay. Cut a
    # matching opening in the actual lower skin for both tyres.
    for a,b,count in [(4.511,8.233,42),(8.233,9.949,24),(9.949,10.654,17)]:
        strip('Sponson',[[side(s,t) for t in span(0,pi,29)] for s in span(a,b,count)],'coat','gear')
        for i in ([0,1] if a==8.233 else [2]):
            def base(s):
                w,y,_,_=dim(s)
                x=y-w if i!=1 else 1.946
                z=y+w if i!=0 else 1.246
                return [bot(s,t) for t in span(x,z,16)]
            strip('Sponson', [base(s) for s in span(a,b,count)],'coat','gear')
    for s in (4.511,10.654):
        strip('Fairing cap',[[side(s,t) for t in span(0,tau,37)[:-1]],
                        [P(s,j*dim(s)[1],sum(dim(s)[2:])*.5)]*37],'coat','gear',closed=True)
    for points in [[(s,y) for s in span(8.233,9.949,25)] for y in (1.246,1.946)]+[
                   [(s,y) for y in span(1.246,1.946,15)] for s in (8.233,9.949)]:
        strip('Wheel liner',[[bot(s,y) for s,y in points],
                              [P(s,j*y,1.433) for s,y in points]],'seal','gear')
    pad('Bay roof',P(9.091,j*1.596,1.448),F,Y,U,.858,.35,.015,'sole','gear')
    for s in (5.26,8.031,9.917):
        rail('Panel',[side(s,t)+j*.002*Y for t in span(-1.52,2.948,30)],.009,'silvergrey','gear')
    sheet('Sponson flash',lambda u,v:side(6.148+1.086*u*(1-.925*v)-.812*v,-.917+1.621*v)+.004*j*Y,'coral','gear',nu=28,nv=21)
    oval('Lamp',side(9.62,.37),(.096,.04,.057),'red' if j==1 else 'green','gear')

def side_glass(label,g,pts,col,part,key=None,r=.175):
    # Side glazing is nearly flat. Keep the curved perimeter and economise
    # on interior rings. Build the clear aperture rather than a dark decal.
    border=outline(lambda u,v:Vector((u,v)),[(0,0),(1,0),(1,1),(0,1)],.001,5)
    edge=outline(lambda u,v:Vector((u,v)),pts,r,5)
    center=sum(edge,Vector((0,0)))/len(edge)
    def row(x,d):return [g(*center.lerp(pt,x),d) for pt in edge]
    strip(label+' surround',[[g(*a.lerp(b,t)) for a,b in zip(border,edge)] for t in span(0,1,5)],col,part,key,True)
    strip(label+' rubber',[row(1,0),row(.989,.006),row(.921,.009),row(.907,-.008)],'sole',part,key,True)
    strip(label+' glass',[row(t,-.007) for t in span(.911,.001,5)],'tint',part,key,True)

def exit_panel(j,fn,key,pts,part,paint):
    # Removable exits are shown held outboard of the aperture so the
    # release can be inspected. No fictitious hinge on cockpit windows.
    slide(key,'crew_door',part,Y*j*.616)
    sill(fn,'Exit shell',part,None,'seal')
    g=quad(fn,.042,.958,.045,.955)
    sill(g,'Panel lining',part,key,'sole')
    side_glass('Exit',g,pts,paint,part,key,r=.146)
    latch(g,.741,.091,part,key)
    rod('Latch guard',g(.707,.09,.007),g(.707,.09,.023),.023,'coral',part,key,12)
    return g

def wind(j,side):
    radome=lambda t:facing(.849,.638,LO,-.09,t)+.316*facing(0,1,-.09,.176,t)
    post=lambda t:facing(1.581,2.036,.176,HI,t)
    split=.176
    sheet('Nose',sector(j,0,radome,LO,pi/2),'coat',nu=28,nv=35)
    glazed('Chin light',sector(j,radome,post,LO,split),[(.103,.07),(.968,.099),(.957,.921),(.157,.947)],'coat',r=.328)
    def roof(t):return post(t)+.127*facing(0,1,HI,pi/2,t)
    @lru_cache(maxsize=4096)
    def sill_at(t):
        # Lay out the lower seal by physical height on the nose, not by
        # fractional distance along a family of unequal cockpit meridians.
        a,b=radome(t),roof(t)
        for _ in range(17):
            mid=(a+b)*.5
            if skin(j,mid,t).z<1.806-.09*cos(t)**3:a=mid
            else:b=mid
        return min(.302*max(0,(t-split)/.12),max(.045,(b-radome(t))/(roof(t)-radome(t))))
    def pane(u,v,d=0):
        t=split+(pi/2-split)*(1-(1-v)**1.712)
        start=sill_at(t)
        u=start*(u/.25) if u<.25 else start+(u-.25)*(1-start)/.75
        return skin(j,radome(t)+(roof(t)-radome(t))*u,t,d)
    curved_window('Windscreen',pane,[(.25,.109),(.916,.095),(.875,.954),(.25,.955)],
                  'coat',r=.083,edge_steps=21,rings=26)
    rail('Wiper blade',edge(pane,.299,.475,.753,.328,24,.022),.013,'sole','windshield')
    rail('Wiper arm',edge(pane,.524,.401,.121,.54,18,.035),.012,'seal','windshield')
    light=skin(j,.57,-.64,.022)
    ax=Vector((.73,.23*j,-.456)).normalized()
    rod('Landing lamp',light-.066*ax,light+.046*ax,.085,'kevlar','cockpit',None,23)
    rod('Recess',light+.04*ax,light+.052*ax,.073,'silver','cockpit',None,24)
    rod('Beam',light+.052*ax,light+.06*ax,.059,'ice','cockpit',None,23)
    sheet('Cheek',sector(j,post,2.871,LO,split),'coat','cockpit',nu=22,nv=19)
    f=sector(j,post,2.871,split,HI)
    exit_panel(j,f,'pilot_'+side,[(.083,.112),(.939,.086),(.912,.935),(.062,.903)],'cockpit','coat')
    glazed('Skylight',sector(j,roof,2.871,HI,pi/2),
           [(.142,.103),(.905,.127),(.779,.658),(.224,.761)],'coat',r=.376)
    rail('Float pack',[skin(j,s,-.671,.019) for s in span(1.57,2.799,23)],.104,'linen','gear')
    for s in (1.591,2.774):oval('End cap',skin(j,s,-.671,.019),(.095,.106,.109),'linen','gear')

def stepdoor():
    j=-1
    # Keep the edges on separate seals. Upper leaf opens first and
    # remains open until the last step is back against the sill.
    for upper,lo,hi,k in [(True,.037,HI,'entry'),(False,LO,.037,'stair')]:
        f=sector(j,3.079,4.321,lo,hi)
        g=quad(f,.018,.982,.039,.97)
        at=1 if upper else 0
        p=g(.12,at)
        p.y=-1.273
        angle=-103 if upper else 149
        seq=[(0,0),(.391,1),(1,1)] if upper else [(0,0),(.401,0),(1,1)]
        joint(k,p,F,rad(angle),'cabin_doors','fuselage',motion=seq)
        sill(f,'Entry jamb','fuselage',None,'seal')
        sill(g,'Inside edge','fuselage',k,'sole')
        if upper:
            side_glass('Entry light',g,[(.307,.134),(.711,.134),(.717,.686),(.309,.686)],'coat','fuselage',k,.194)
        else:
            sheet('Door skin',g,'coat','fuselage',k,22,21)
            for v in (.098,.351,.603,.851):
                pt=g(.5,v,-.134)
                pad('Step',pt,F,Y,U,.461,.103,.023,'silver','fuselage',k)
                for a in [-.067,0,.067]:
                    rod('Tread',pt+Y*a-.026*U-F*.438,pt+Y*a-.026*U+F*.438,.01,'sole','fuselage',k,8)
            for u in (.086,.914):
                rail('Stringer',edge(g,u,.038,u,.936,16,-.109),.037,'steel','fuselage',k)
        for u in (.136,.864):
            q=g(u,at)
            q.y=p.y
            rod('Knuckle',q-.064*F,q+.064*F,.017,'silvergrey','fuselage',k)
            rod('Attachment',q,g(u,.918 if upper else .078,.006),.015,'silver','fuselage',k)
        latch(g,.752,.109 if upper else .876,'fuselage',k)

def flank(j,side):
    wind(j,side)
    for a,b,col in [(2.871,4.321,'coat'),(4.321,9.338,'ocean'),(9.338,12.846,'ocean')]:
        sheet('Crown',sector(j,a,b,HI,pi/2),col,nu=25,nv=16)
    sheet('Post',sector(j,2.871,3.079),'coat')
    if j<0:stepdoor()
    else:
        sheet('Forward liner',sector(j,3.079,4.321,LO,.013),'coat')
        exit_panel(j,sector(j,3.079,4.321,.013,HI),'exit_L',
                   [(.22,.17),(.677,.171),(.675,.788),(.218,.783)],'fuselage','coat')
    limits=[4.321,5.067,5.863,6.669,7.493,8.265,9.338]
    for i,(a,b) in enumerate(zip(limits,limits[1:])):
        sheet('Lower wall',sector(j,a,b,LO,.007),'coat')
        f=sector(j,a,b,.007,HI)
        if i==5:
            g=exit_panel(j,f,'rear_'+side,[(.209,.131),(.741,.131),(.743,.759),(.214,.759)],'fuselage','ocean')
            continue
        panes=[(.17,.091),(.833,.091),(.829,.641),(.172,.641)]
        side_glass('Cabin pane',f,panes,'coat','fuselage',r=.243)
    low=sector(j,9.338,12.846,LO,HI)
    sheet('Tip shell',low,'ocean',nu=39,nv=25)
    for s in (5.844,6.692,9.317):
        rail('Frame',edge(sector(j,s,s+.01),0,.068,0,.941,14,.002),.006,'seal','fuselage')
    rod('Handle',skin(j,4.448,-.27,.021),skin(j,4.643,-.27,.021),.018,'steel','fuselage')

def ramp():
    # Width specified between the jambs, per Lockheed Martin p.14.
    for j,_ in SIDES:
        u=[keel(j,s,.95) for s in span(9.121,12.118,42)]
        strip('Ramp jamb',[u,[Vector((q.x,q.y,max(q.z,2.245))) for q in u]],'seal','fuselage')
    # A tapered shell stays with the lower platform while the upper
    # panel rises separately. A short gap keeps the rollers off the lip.
    for a,b,k,angle in [(9.121,10.942,'ramp',-27),(10.942,12.118,'upper',134)]:
        top=k=='upper'
        hinge=keel(1,b if top else a,0)
        hinge.z+=-.077 if top else .039
        if not top:hinge.x-=.028
        seq=[(0,0),(.433,1),(1,1)] if top else [(0,0),(.46,0),(1,1)]
        joint(k,hinge,Y,rad(angle),'cargo_aft','fuselage',motion=seq)
        def g(u,v,d=0):
            s=a+.043+(b-a-.084)*u
            return keel(1 if v>.5 else -1,s,abs(v-.5)*1.846)+d*U
        sheet('Ramp skin',g,'coat','fuselage',k,22,19)
        def inner(u,v,d=0):
            pt=g(u,v,.055+d)
            if not top:pt.z=.746+.446*u+d
            return pt
        sheet('Inner liner',inner,'seal','fuselage',k,22,19)
        strip('Ramp lip',[loop(g),loop(inner)],'steel','fuselage',k,True)
        for y in (-.676,.676):
            p=hinge+Y*y
            rod('Ramp hinge',p-Y*.062,p+Y*.062,.021,'silvergrey','fuselage',k,15)
            rod('Hinge ear',p,inner(.948 if top else .043,.5+y/1.846),.02,'steel','fuselage',k)
        if top:
            rod('Upper door lever',g(.55,.437,-.019),g(.55,.562,-.019),.021,'steel','fuselage',k)
        else:
            for t in (.238,.762):
                rail('Guide rail',edge(inner,.028,t,.966,t,15,.016),.025,'silvergrey','fuselage',k)
                for x in span(.05,.91,9):
                    mid=inner(x,t,.037)
                    rod('Roller',mid-.09*Y,mid+.09*Y,.026,'silver','fuselage',k)

def cabin():
    def seat(s,y,part='fuselage',face=1):
        a=P(s,y,1.286)
        for name,pt,w,l,h,col in [('Bucket',a,.214,.196,.064,'kevlar'),('Back',a-.213*face*F+.305*U,.191,.054,.303,'calf'),('Headrest',a-.235*face*F+.661*U,.117,.074,.106,'sole')]:
            def root(t):return math.copysign(abs(t)**.51,t)
            strip(name,[[pt+U*z*h+f*(F*l*root(cos(t))+Y*w*root(sin(t))) for t in span(0,tau,13)[:-1]]
                      for z,f in [(-1,.724),(-.829,.988),(.784,1),(1,.785)]],col,part,closed=True,caps=True)
        for j in (-1,1):
            b=a+j*.113*Y
            rod('Harness',b-.153*F*face+.569*U,a+.061*U,.019,'saffron',part,None,7)
            rod('Seat leg',b,b-.367*U,.025,'silvergrey',part,None,7)
    pad('Floor',P(5.951,0,.899),F,Y,U,3.151,1.002,.029,'seal')
    for j in (-1,1):
        pad('Flight deck',P(2.307,.585*j,1.027),F,Y,U,.618,.227,.018,'seal','cockpit')
        pad('Tunnel wall',P(2.089,.354*j,1.173),F,Y,U,.764,.01,.143,'kevlar','cockpit')
    # Type-specific 19-pax configuration, entry aisle across from L1.
    for i,s in enumerate((3.802,4.992,5.842,6.678,7.522,8.423)):
        for y in ((.539,) if not i else ((.79,.317,-.731) if i<3 else (.794,.315,-.315,-.794))):
            seat(s,y,face=-1 if not i else 1)
    for j in [-1,1]:
        y=j*.517
        seat(2.494,y,'cockpit')
        rail('Cyclic',[P(2.076,y,1.047),P(2.146,y,1.41),P(2.276,y,1.619)],.021,'sole','cockpit')
        rod('Collective',P(2.596,y+.246,1.211),P(2.12,y+.246,1.58),.018,'steel','cockpit')
    pad('Console',P(2.143,0,1.464),F,Y,U,.542,.169,.122,'sole','cockpit')
    pad('Glareshield',P(1.714,0,1.729),F,Y,U,.163,.858,.194,'kevlar','cockpit')
    for i in range(5):
        a=P(1.887,(i-2)*.327,1.728)
        pad('PFD',a,F,Y,U,.024,.139,.142,'screen' if i%2 else 'hems','cockpit')
        for y in (-.117,.117):
            rod('Tape',a-F*.027+Y*y-U*.112,a-F*.027+Y*y+.112*U,.006,'linen','cockpit')
    pad('Ramp threshold',P(9.001,0,.72),F,Y,U,.112,.931,.035,'seal')
    pad('Hold partition',P(8.913,0,1.804),F,Y,U,.036,1.029,.921,'seal')
    for j in (-1,1):
        pad('Stowage shelf',P(9.654,.424*j,1.425),F,Y,U,.66,.395,.018,'silvergrey')
        pad('Dry bag',P(9.532,.425*j,1.671),F,Y,U,.411,.301,.21,'hems')
        for x in (9.323,9.722):
            pad('Tie down',P(x,.425*j,1.671),F,Y,U,.023,.305,.215,'sole')

def frame(stage,pod):
    setup(stage,D)
    for k,v in dict(coat=(.932,.943,.976),ocean=(.019,.064,.298),graphite=(.048,.056,.078),
                     coral=(.821,.022,.045),alloy=(.494,.537,.593)).items():
        d.M[k]=c.material(k,v,.22)
    for j,tag in SIDES:
        flank(j,tag)
        belly(j)
        pontoon(j)
        bogie(j,tag)
    bogie(0,'N')
    cabin()
    ramp()
    livery()
    hooks=dict(cockpit=P(2.281,1.141,2.121),windshield=P(1.428,.748,2.089),
               fuselage=P(5.686,1.222,1.983),gear=P(8.658,1.802,.271))
    if not pod:
        from s92_drive import fit
        fit(hooks)
    return hooks

def livery():
    """Split the actual skin at the paint boundaries, keeping windows open.
    Coordinates follow the skin even where it bends around the aft ramp.
    Split leaves keep their own local pivot. No floating decal planes.
    """
    targets={'Crown','Post','Entry light surround','Exit surround',
             'Cabin pane surround','Lower wall','Tip shell','Door skin','Cheek'}
    def level(p,layer):
        s=D/2-R+M-p.x
        y=facing(0,1,3.17,8.64,s)
        # Drooping stripe seen on Bristow's offshore fleet, without
        # individual operator markings or registration.
        z=3.0-1.82*y**1.17+.31*y**4
        width=max(0,min(1,(s-3.161)*.944,(8.622-s)*.436))
        return p.z-z-[0,.418*width,.538*width][layer]
    def split(poly,layer):
        a=poly[-1]; t=level(a,layer)
        low=[]; high=[]
        for b in poly:
            v=level(b,layer)
            if (t>0)!=(v>0):
                mid=a.lerp(b,t/(t-v))
                low.append(mid)
                high.append(mid)
            (high if v>0 else low).append(b)
            a=b; t=v
        return low,high
    for obj in list(d.OBJECTS):
        if obj.name.split('.')[0] not in targets:continue
        if obj.get('joint','').startswith('pilot'):continue
        data=obj.data
        pts=[v.co.copy() for v in data.vertices]
        groups={}
        data.calc_loop_triangles()
        for tri in data.loop_triangles:
            poly=[pts[i] for i in tri.vertices]
            for layer,col in enumerate(['coat','coral','coat','ocean']):
                if not poly:break
                piece,poly=split(poly,layer) if layer!=3 else (poly,[])
                if len(piece)>2:
                    v,f=groups.setdefault(col,([],[]))
                    for k in range(1,len(piece)-1):
                        if (piece[k]-piece[0]).cross(piece[k+1]-piece[0]).length<1.e-8:continue
                        f.append((len(v),len(v)+1,len(v)+2))
                        v.extend([piece[0],piece[k],piece[k+1]])
        for col,(v,f) in groups.items():
            if f:mesh('Livery '+obj.name.split('.')[0],v,f,col,obj['partId'],obj.get('joint'))
        d.OBJECTS.remove(obj)
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.meshes.remove(data)
