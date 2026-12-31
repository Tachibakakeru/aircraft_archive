"""Independent Robinson cabin cutaways, in metres. See models/blender/rotor-rob.md."""
from math import cos, sin, pi, tau, sqrt
from typing import NamedTuple
from executive_interiors import Parts, PALETTE, arc

PALETTE.update(
    robJet=(.012,.015,.019), robPanel=(.046,.052,.062), robLip=(.085,.097,.119),
    robAsh=(.31,.354,.396), robCloud=(.583,.655,.683), robSnow=(.82,.84,.81),
    robSand=(.724,.515,.313), robCream=(.837,.699,.486), robHide=(.46,.262,.139),
    robWeave=(.15,.18,.216), robChar=(.09,.105,.126), robStone=(.562,.571,.576),
    robNavy=(.027,.05,.103), robIndigo=(.056,.105,.17), robDenim=(.083,.152,.215),
    robUmber=(.41,.187,.073), robOak=(.272,.137,.065), robGrain=(.32,.17,.079),
    robGold=(.899,.606,.28), robSteel=(.44,.5,.556), robBelt=(.035,.038,.055),
    robMint=(.146,.731,.398), robTeal=(.021,.321,.332), robOff=(.196,.056,.012),
    robRuby=(.717,.029,.012), robLemon=(.93,.73,.054), robApricot=(1,.32,.042),
    robDusk=(.044,.26,.567), robClay=(.41,.16,.037), robIce=(.386,.754,.982))

SIDES=(-1,1)
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
BLACK,FACE,EDGE='robJet','robPanel','robLip'
WHITE,METAL,RED='robSnow','robSteel','robRuby'


class Cabin(NamedTuple):
    deck: str
    suite: str
    seats: int
    w: float  # half beam
    h: float
    c: float  # seat centre
    pan: float
    nose: float
    panel: float
    end: float
    post: float
    rake: float
    sill: float
    arch: float
    lining: str
    trim: str
    insert: str
    welt: str


BETA=Cabin('R22 Beta II','Six-hole · VHF',2,.528,1.209,.245,.33,-1.056,-.527,.575,
           -.648,.411,.437,.137,'robSnow','robAsh','robCloud','robStone')
RAVEN=Cabin('R44 Raven II','Aspen EFD 1000H / 500H',4,.602,1.257,.287,.39,-1.132,-.58,1.224,
            -.716,.478,.484,.148,'robCream','robSand','robCream','robHide')
CADET=Cabin('R44 Cadet','Aspen EFD 1000H · Training',2,.602,1.257,.287,.388,-1.132,-.58,1.224,
            -.716,.478,.484,.148,'robStone','robChar','robWeave','robAsh')
NXG=Cabin('R66 NxG Riviera','Garmin G500H TXi · GTN 750Xi',5,.696,1.276,.336,.461,-1.185,-.632,1.335,
          -.737,.474,.514,.129,'robChar','robNavy','robIndigo','robUmber')
TYPES=dict(r22=BETA,r44=RAVEN,r44cadet=CADET,r66=NXG)


def span(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]


def cable(a,m,r,points,n=8):
    # Continuous, mitred section for tubing and piping along the shell.
    import numpy as np
    p=np.array(points,dtype=float)
    tang=np.gradient(p,axis=0)
    tang/=np.linalg.norm(tang,axis=1)[:,None]
    u=np.eye(3)[np.argmin(abs(tang[0]))]
    rows=[]
    for q,t in zip(p,tang):
        u=u-t*(u@t)
        u/=np.linalg.norm(u)
        v=np.cross(t,u)
        rows.append([q+r*(cos(i*tau/n)*u+sin(i*tau/n)*v) for i in range(n)])
    # Kit.loft uses the end-to-end direction to infer winding. A return
    # bend can finish behind the starting plane. Our rings already have
    # the correct orientation (u cross v = local tangent).
    vs,fs=a.groups[m]
    start=len(vs)
    for i,row in enumerate(rows):
        off=len(vs)
        vs.extend(row)
        if i:
            for q in range(n):
                c=off+q
                d=off+(q+1)%n
                fs.extend(((c-n,d-n,d),(c-n,d,c)))
    for q in range(1,n-1):
        fs.extend(((start,start+q+1,start+q),(off,off+q,off+q+1)))


def band(a,m,pts,width,depth):
    # Project the belt width into each local section. The lap belt returns
    # vertically at the attachment, where a fixed vertical width folds flat.
    import numpy as np
    half_width=np.linalg.norm(width)
    thick=np.linalg.norm(depth)
    rows=[]
    for p,t in zip(pts,np.gradient(np.array(pts),axis=0)):
        t/=np.linalg.norm(t)
        w=width-t*(t@width)
        w*=half_width/np.linalg.norm(w)
        v=np.cross(t,w)*(thick/half_width)
        rows.append([p+i*w+j*v for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))])
    a.loft(m,rows)


def crown(s):
    return s.h-s.arch


def side_x(s,y):
    # Lower return and head rail, with a convex waist at elbow level.
    return s.w-.027*max(0,1-y/.43)**2-.036*max(0,(y-.72)/.45)**2


def door(o,s,a,j,rear):
    # Front and rear openings use the same raked B pillar. The hinge axis is
    # outboard of the lip so that the seal stays on the jamb when opened.
    seam=.327 if s is BETA else .293 if s is not NXG else .321
    z0,r0=(seam,.213 if s is BETA else .101) if rear else (s.post,s.rake)
    z1,r1=(s.end-.143,.093) if rear else (seam,.213 if s is BETA else .101)
    top=crown(s)
    bot=.108 if rear else .079
    def pos(t,y,d=0):
        left=z0+y*r0+.044
        right=z1+y*r1-.063
        return (j*(side_x(s,y)+d),y,left+(right-left)*t)
    b=Parts()
    # A pressed lower door card with sloping sill and rolled window surround.
    def ledge(u):
        return s.sill+(.051 if rear else 0)+.057*u-.024*sin(u*pi)
    def section(u,y0,y1,depth,offset=0):
        return [pos(u,y,d+offset) for y,d in ((y0,-depth),(y0,depth),(y1,depth),(y1,-depth))]
    b.loft(FACE,[section(t,bot,ledge(t),.011) for t in span(0,1,18)])
    b.loft(BLACK,[section(t,top-.069,top-.023,.014) for t in span(0,1,10)])
    for u in (0,1):
        b.loft(BLACK,[[pos(t,y,d) for t,d in ((u,-.013),(u,.013),
                     (u+.052*(1-2*u),.013),(u+.052*(1-2*u),-.013))]
                     for y in span(bot,top-.024,18)])
    # Rounded glass reveal warped onto the trapezoidal frame.
    for d,m,r in [(-.006,BLACK,.014),(-.018,EDGE,.004)]:
        ring=[]
        for u,v in arc(.89,1,.099,9):
            u+=.5
            y=ledge(u)+(v+.5)*(top-.067-ledge(u))
            ring.append(pos(u,y,d))
        cable(b,m,r,ring+ring[:2])
    mat=EDGE if s is BETA else 'robNavy' if s is NXG else 'robChar' if s is CADET else 'robHide'
    b.loft(mat,[[pos(t+.5,.5*(bot+ledge(t+.5))+(ledge(t+.5)-bot-.066)*v,d)
                  for t,v in arc(.847,1,.153,8)] for d in (-.009,-.023)])
    for u in (.09,.91):
        for y in (bot+.062,ledge(u)-.056):
            x,_,z=pos(u,y,-.024)
            b.pin(METAL,x,y,z,.005,-j*.003,0)
    # Loop pull, separate latch, release tab and map pocket.
    h=ledge(.68)-.06
    cable(b,METAL,.005,[pos(u,h+dy,d) for u,dy,d in ((.56,0,-.017),(.56,-.018,-.052),
                                           (.575,-.026,-.057),(.727,-.026,-.057),(.74,-.018,-.052),(.74,0,-.019))])
    x,y,z=pos(.859,h-.052,-.028)
    b.pin('chrome',x,y,z,.018,-j*.012,0)
    b.rod(BLACK,(x-j*.012,y,z),(x-j*.018,y+.051,z-.046),.01)
    b.box(RED,(x-j*.021,y+.047,z-.042),(.009,.011,.011))
    if not rear or s in (RAVEN,NXG):
        # Slidable fresh air vent in the forward corner of the glazing.
        rail=[pos(.228+u,ledge(.228)+.111+v,-.006) for u,v in arc(.293,.182,.024)]
        cable(b,METAL,.003,rail+rail[:2])
        x,y,z=pos(.33,ledge(.228)+.111,-.006)
        b.pin(BLACK,x,y,z,.011,-j*.014,0)
    if not rear and s in (CADET,RAVEN):
        # Document holder on the lower front door, with the taller
        # training book visible in the right footwell on the Cadet.
        if s is CADET and j>0:
            b.loft('robDusk',[section(t,.161,.367,.006,-.029) for t in span(.137,.454,9)])
            b.loft(WHITE,[section(t,.365,.371,.004,-.029) for t in span(.148,.449,9)])
            for i in range(4):
                y=.346-.014*i
                b.rod(WHITE,pos(.163,y,-.036),pos(.326-.022*i,y,-.036),.0018,5)
        b.loft(BLACK,[section(t,.137,.256 if s is CADET else .302,.008,-.039)
                      for t in span(.12,.478,9)])
        cable(b,EDGE,.005,[pos(t,.256 if s is CADET else .302,-.048) for t in span(.12,.478,12)])
    if rear or s is NXG:
        b.loft(BLACK,[section(u,bot+.046,bot+.15+.022*cos(u*tau),.014,-.03)
                      for u in span(.188,.731,10)])
        cable(b,s.welt,.004,[pos(u,bot+.15+.022*cos(u*tau),-.046) for u in span(.188,.731,10)])
    # Door aperture backing and double knuckle hinge.
    for z,r in ([(z1,r1)] if rear else [(z0,r0),(z1,r1)]):
        def jamb(y,d,f):
            return (j*(side_x(s,y)+d),y,z+r*y+f)
        a.loft(BLACK,[[jamb(y,d,f) for d,f in ((-.041,-.023),(.006,-.023),(.006,.023),(-.041,.023))]
                       for y in span(.02,top+.009,19)])
        a.loft(FACE,[[jamb(y,d,f) for d,f in ((-.042,-.071),(-.034,-.071),(-.034,.054),(-.042,.054))]
                     for y in span(.018,top+.012,20)])
        cable(a,s.lining if rear else EDGE,.012,[jamb(y,-.04,0) for y in span(.045,top,17)])
    for y in (.223,.686):
        axis_x=j*(s.w+.039)
        a.rod(METAL,(axis_x,y-.038,z0+r0*(y-.038)),(axis_x,y-.006,z0+r0*(y-.006)),.01)
        a.rod(EDGE,(j*(side_x(s,y)-.015),y-.022,z0+r0*(y-.022)),(axis_x,y-.022,z0+r0*(y-.022)),.009)
        b.rod('chrome',(axis_x,y,z0+r0*y),(axis_x,y+.04,z0+r0*(y+.04)),.009)
        b.rod(METAL,(axis_x,y+.018,z0+r0*(y+.018)),pos(.027,y+.018,.005),.008)
    a.loft(s.lining,[[pos(u,y,d) for y,d in ((.003,-.022),(.003,.018),(bot-.037,.018),(bot-.037,-.022))]
                       for u in span(-.068,1.07,12)])
    a.loft(BLACK,[section(u,top-.012,top+.03,.022) for u in span(-.068,1.07,10)])
    a.loft(FACE,[section(u,bot-.045,bot+.013,.005,-.036) for u in span(-.06,1.063,11)])
    a.loft(FACE,[section(u,top-.035,top,.004,-.034) for u in span(-.065,1.08,10)])
    a.loft(METAL,[section(u,bot-.041,bot-.037,.024) for u in span(.018,.982,10)])
    name='Cabin '+('rear' if rear else 'front')+(' R' if j>0 else ' L')+' door'
    den=sqrt(1+r0*r0)
    o.joint(b,name,'cabin_doors' if rear else 'crew_door',(j*(s.w+.039),0,z0),
            (0,1/den,r0/den),j*69*pi/180)


def shell(o,s):
    a=Parts()
    top=crown(s)
    edge=side_x(s,top)
    roof=edge-.114
    front=s.post+s.rake*top
    end=s.end
    # The cheek and the floor contract around the pedals instead of ending
    # in a vertical firewall. Each half is lofted along a quarter ellipse.
    for j in SIDES:
        door(o,s,a,j,False)
        if s is not BETA:
            door(o,s,a,j,True)
        z0=(.327 if s is BETA else end-.143)
        rake=.213 if s is BETA else .093
        a.loft(s.lining,[[(j*(side_x(s,y)+d),y,z) for d,z in
                 ((-.021,z0+rake*y),(.019,z0+rake*y),(.019,end+.008),(-.021,end+.008))]
                 for y in span(.002,top+.03,22)])
        # Follow the roof shoulder around the rear corners as well.
        a.loft(s.lining,[[(j*x,y,z) for x,z in ((roof-.045,end-.003),
                       (xx,end-.003),(xx,end+.024),(roof-.045,end+.024))]
                       for t in span(0,pi/2,18)
                       for y,xx in [(top+(s.arch-.008)*sin(t),roof+(edge-roof)*cos(t))]])
        a.loft(FACE,[[(j*(side_x(s,y)+d),y,z) for z,d in ((s.post-.023,-.013),
                 (s.post-.023,.018),(end,.018),(end,-.013))] for y in span(-.013,.026,4)])
        # Compound wraparound windscreen, centre bow and lower nose cap.
        def chin(t):
            return (j*side_x(s,.143)*sin(t),.273-.136*sin(t)**1.55,
                    s.nose+(s.post+s.rake*.121-s.nose)*(1-cos(t)))
        ts=span(0,pi*.5,33)
        a.loft(FACE,[[(x,y,z),(x,y-.023,z+.014),(x,.001,z+.011),(x,-.029,z),
                       (x,-.029,s.post+.043),(x,.001,s.post+.043)]
                      for x,y,z in map(chin,ts)])
        cable(a,BLACK,.014,list(map(chin,ts)))
        cable(a,s.lining,.007,[(x,y-.02,z+.016) for x,y,z in map(chin,ts)])
        brow=[]
        for t in ts:
            u=sin(t)
            brow.append((j*roof*u,s.h-.009,(front-.194)+.194*(1-cos(t))))
        cable(a,BLACK,.018,brow)
        a.loft(s.lining,[[(x,y,z),(x,y+.023,z),(x,y+.023,front+.043),(x,y,front+.043)]
                          for x,y,z in brow])
        # Radiused shoulder and ceiling. Leave two physical roof lights.
        shoulder=[]
        for t in span(0,pi/2,17):
            x=roof+(edge-roof)*cos(t)
            y=top+(s.arch-.009)*sin(t)
            shoulder.append([(j*(x+d),y+e,z) for d,e,z in
                              ((0,0,front-.013),(.013,.017,front-.013),
                               (.013,.017,end+.02),(0,0,end+.02))])
        a.loft(s.lining,shoulder)
        cable(a,BLACK,.013,[row[0] for row in shoulder])
        # Long, narrow roof light on the Beta.
        p,q=(.152,roof-.036) if s is BETA else (.157,roof-.063)
        l,r=(front+.086,.326) if s is BETA else (front+.139,.32 if s is NXG else .239)
        for x0,x1,z0,z1 in ((0,p,front,end),(q,roof,front,end),(p,q,front,l),(p,q,r,end)):
            a.box(s.lining,(j*(x0+x1)/2,s.h+.004,(z0+z1)/2),(x1-x0,.026,z1-z0))
        corners=[(j*((p+q)*.5+u),s.h-.009,(l+r)*.5+v) for u,v in arc(q-p,r-l,.036)]
        cable(a,EDGE,.009,corners+corners[:2])
        for z in ([.364] if s is BETA else [.476,end-.178]):
            cable(a,s.welt,.005,[(j*.074,s.h-.011,z),(j*roof,s.h-.011,z)]+
                  [(row[0][0],row[0][1],z) for row in shoulder[::-1][1:]])
    # The two windscreen halves share one curved centre strip.
    bow=[(0,.273+(s.h-.282)*t,s.nose+(front-.194-s.nose)*t**1.94)
         for t in span(0,1,30)]
    cable(a,BLACK,.013,bow,12)
    cable(a,METAL,.004,[(x,y,z+.011) for x,y,z in bow])
    a.box(FACE,(0,-.018,(s.post+end)/2),(2*side_x(s,0),.036,end-s.post+.038))
    a.loft(s.lining,[[(d*(side_x(s,y)-.012),y,end+e) for d,e in
                    ((-1,0),(1,0),(1,.03),(-1,.03))] for y in span(0,top,18)]+
                    [[(d*roof,s.h,end+e) for d,e in ((-1,0),(1,0),(1,.03),(-1,.03))]])
    a.pad(FACE,(0,.224,end-.014),(2*s.w-.124,.454,.034),.041)
    o.save(a,'Cabin canopy and liners')


def footwell(a,s):
    # Separate moulded mats, toe stops and floor variation. The NxG uses
    # narrow boards running fore/aft with staggered grain and plank ends.
    if s is NXG:
        for i in range(16):
            x=(i-7.5)*.078
            z0=s.post-.233*(1-(x/.62)**2)
            for z1 in (.267+.09*((i*3)%7),s.end-.023):
                a.box(('robGrain','robOak','robUmber','robOak')[i%4],
                      (x,.004,(z0+z1)/2),(.077,.009,z1-z0-.002))
                for n in range(3):
                    v=x+.021*(n-1)+.002*(i%5)
                    a.box('robGrain' if i%2 else 'robOak',(v,.009,(z0+z1)/2),(.0017,.0017,(z1-z0)*(.78+.05*n)))
                z0=z1
    for j in SIDES:
        x=j*s.c
        mat='robStone' if s is BETA else 'robHide' if s is RAVEN else 'robWeave'
        if s is not NXG:
            a.pad(mat,(x,.006,-.37),(s.pan+.025,.012,.891 if s is BETA else .976),.052,1)
            a.pad(EDGE,(x,.014,-.416),(s.pan-.098,.005,.367),.026,1)
            for i in range(12):
                a.box(FACE,(x,.017,-.542+.022*i),(s.pan-.109,.003,.006))
        if s is RAVEN:
            a.pad('robHide',(x,.006,.754),(.499,.011,.832),.047,1)
            a.pin(EDGE,x-j*.145,.011,.65,.056,.019,1)
            a.pin(BLACK,x-j*.145,.03,.65,.044,.001,1)
        # A document sleeve against the outer footwell.
        z=s.post+.203
        a.pad(EDGE,(j*(s.w-.081),.156,z),(.025,.159,.179),.025,0)
        a.pad('robNavy' if j>0 else WHITE,(j*(s.w-.098),.189,z),(.016,.184,.172),.01,0)
        a.pad(BLACK,(j*(s.w-.112),.119,z),(.011,.111,.186),.013,0)
        for y in (.212,.244):
            a.box('robIce' if j>0 else 'robAsh',(j*(s.w-.107),y,z),(.002,.007,.149))


def pedals(o,s,a):
    # Opposed pedal pairs above the slotted boots.
    z=s.panel-.039
    for j in SIDES:
        for d in SIDES:
            x=j*s.c+d*(.066 if s is BETA else .081)
            a.pad(BLACK,(x,.017,z),(.045,.008,.157),.016,1)
            a.pad(EDGE,(x,.021,z),(.032,.003,.13),.01,1)
            b=Parts()
            if s is NXG:
                # Smooth barrel with a silver outer end. The inboard leg
                # arches out of the wood floor, the outboard leg is straight.
                if j*d<0:
                    cable(b,BLACK,.012,[(x,.036,z),(x,.067,z+.001),
                          (x,.111,z+.018),(x,.134,z+.018),(x,.165,z-.014)])
                else:
                    b.rod(BLACK,(x,.036,z+.017),(x,.168,z-.014),.012)
            else:
                b.rod(FACE,(x,.036,z),(x,.098,z+.021),.012)
                b.rod(BLACK,(x,.095,z+.021),(x,.167,z-.014),.012)
            reach=.065 if s is BETA else .092
            b.pin(BLACK,x-d*.014,.168,z-.014,.014,d*(reach+.014),0)
            if s is NXG:
                b.pin(METAL,x-d*.015,.168,z-.014,.015,d*.006,0)
                b.pin(EDGE,x+d*.083,.168,z-.014,.015,d*.009,0)
            else:
                for i in range(7):
                    b.pin(EDGE,x+d*(.006+i*reach/7),.168,z-.014,.0149,d*.002,0)
            if j>0 and s is not BETA:
                # Pilot-only adjustment pin in the pedal attachment, in
                # its neutral detent. The instructor pedals have no pin.
                b.rod(EDGE,(x,.135,z+.006),(x,.163,z-.011),.016)
                b.pin(METAL,x-d*.021,.151,z-.004,.006,d*.042,0)
                b.pin('chrome',x-d*.021,.151,z-.004,.004,-d*.006,0)
            b.pin(METAL,x+d*reach,.168,z-.014,.011,d*.002,0)
            name=('Pilot' if j>0 else 'Left seat')+(' RH' if d>0 else ' LH')
            o.joint(b,name+' pedal','yaw',(x,.026,z),X,-d*.245)
    # A transverse tube ahead of the pedals supports avionics brackets.
    a.pin(BLACK,-s.w+.109,.326,z-.086,.016,2*(s.w-.109),0)
    for j in SIDES:
        a.pin(METAL,j*(s.w-.149),.326,z-.086,.019,.014,0)
        a.rod(FACE,(j*(s.w-.124),.326,z-.086),(j*(s.w-.057),.24,z+.085),.012)


def collective(o,s,a,j):
    # Right seat: pilot's lever. The removable left stick has no duplicate
    # starter or governor switch. Keep both original pivots and travel.
    outer=j<0
    x=-(s.c+s.pan*.5+.026) if outer else .052 if s is BETA else .059
    y=.177 if outer else .249
    z=.341
    a.pad(EDGE,(x,y*.435,z),(.042,y*.87,.063),.016)
    a.pin(METAL,x-.016,y,z,.028,.032,0)
    b=Parts()
    slope=.056/.385
    up=1/sqrt(1+slope*slope)
    def point(t,u=0,v=0):
        return (x+u,y+slope*t+v*up,z-t+v*up*slope)

    def sleeve(mat,*profile):
        b.loft(mat,[[point(t,r*cos(q*tau/20),r*sin(q*tau/20)) for q in range(20)]
                    for t,r in profile])

    if getattr(o,'derivative',None)=='cabrig2':
        # G2 RFM 7. Two-part grip with friction on the shank. The twist
        # sleeve and the moving index are built on this axis in deck550.
        sleeve(METAL,(.032,.012),(.056,.012),(.067,.016),(.103,.016),(.118,.012),(.361,.012))
        sleeve(BLACK,(.042,.016),(.046,.023),(.061,.023),(.064,.016))
        for n in range(10):
            u,v=cos(n*tau/10)*.023,sin(n*tau/10)*.023
            b.rod(FACE,point(.046,u,v),point(.061,u,v),.0015)
        sleeve(EDGE,(.126,.014),(.134,.023),(.143,.023),(.149,.019),
               (.218,.019),(.229,.023),(.237,.023),(.24,.016))
        for i in range(8):
            t=.149+.009*i
            sleeve(BLACK,(t,.019),(t+.002,.02),(t+.005,.019))
        sleeve(WHITE,(.237,.018),(.241,.018))
        sleeve(FACE,(.242,.018),(.248,.019),(.34,.019),(.346,.018))
        sleeve(METAL,(.348,.017),(.354,.017))
        sleeve(BLACK,(.355,.018),(.367,.018),(.372,.014))
        if not outer:
            b.rod(METAL,point(.37),point(.377),.008)
            b.rod(METAL,point(.377),point(.39,0,.006),.003)
            b.rod(RED,point(.388,0,.005),point(.394,0,.008),.004)
        o.joint(b,'Instructor collective' if outer else 'Pilot collective','collective',(x,y,z),X,.29)
        return
    # Torque tube and collar. Keep the boot over the instructor's locking
    # pins; the pilot's aft friction lever is separate from the throttle.
    sleeve(FACE,(.031,.013),(.044,.015),(.071,.015),(.076,.0135),(.376,.0135))
    if outer:
        sleeve(BLACK,(.041,.017),(.052,.02),(.062,.018),(.068,.021),
               (.076,.018),(.083,.02),(.091,.017),(.103,.016))
    else:
        b.rod(EDGE,point(.067,-.017),point(.067,.017),.016)
        b.rod(METAL,point(.067,-.018),point(.067,-.016),.008)
        b.rod(FACE,point(.067,0,.012),point(.047,0,.047),.006)
        b.rod(BLACK,point(.053,0,.038),point(.039,0,.059),.009)

    if s is BETA:
        # Later R22 fixed plastic hand rest, separated from the moving
        # rubber grip by an exposed neck. Short placard on the bare tube.
        sleeve(EDGE,(.15,.014),(.158,.018),(.211,.018),(.216,.016))
        sleeve(METAL,(.216,.014),(.223,.014))
        sleeve(BLACK,(.223,.018),(.228,.019),(.346,.019),(.356,.019))
        b.rod('robLemon',point(.106,0,.013),point(.146,0,.013),.002)
    elif s is NXG:
        # Riviera trim. Return the covering around the ends of the grip;
        # the turbine lever carries a momentary governor trim toggle.
        sleeve(EDGE,(.173,.0135),(.184,.017),(.207,.017))
        sleeve('robUmber',(.207,.016),(.213,.021),(.222,.022),
               (.34,.022),(.35,.021),(.355,.017))
        b.rod('robHide',point(.219,-.015,.015),point(.344,-.015,.015),.0011)
    else:
        # Raven II and Cadet share the R44 rubber grip and shoulder.
        sleeve(FACE,(.182,.014),(.191,.017),(.209,.017))
        sleeve(BLACK,(.209,.018),(.214,.0215),(.344,.0215),(.354,.019))

    if outer:
        start=.356 if s is BETA else .355 if s is NXG else .354
        sleeve(BLACK,(start,.018),(.377,.018),(.383,.015),(.385,.009))
    else:
        if s is BETA:
            sleeve(FACE,(.356,.017),(.373,.017),(.377,.014))
            end=.377
        elif s is NXG:
            sleeve(BLACK,(.355,.018),(.36,.021),(.377,.021),(.382,.017))
            end=.382
        else:
            sleeve(EDGE,(.354,.018),(.36,.019),(.374,.019),(.378,.016))
            end=.378
        # Pilot end switch: latched governor on the pistons, sprung and
        # centred BEEP on the RR300. Only Raven II and R66 get push-start.
        b.rod(METAL,point(end-.001),point(end+.003),.008,6)
        tip=point(end+.015,0,0 if s is NXG else .006)
        b.rod('chrome',point(end+.003),tip,.0025)
        b.rod(BLACK,tip,point(end+.019,0,0 if s is NXG else .008),.004)
        if s in (RAVEN,NXG):
            b.rod(METAL,point(.367,0,.016),point(.367,0,.023),.008)
            b.rod(BLACK,point(.367,0,.023),point(.367,0,.027),.0055)
    o.joint(b,'Instructor collective' if outer else 'Pilot collective',
            'collective',(x,y,z),X,.29 if s is BETA else .32)


def stick(o,s,a):
    # The T-bar is shown with the right side lowered. Both grips share
    # the column pivot; the grip-height teeter is fixed in this exhibit.
    z=-.164 if s is BETA else -.178
    y=.24
    a.loft(BLACK,[[(u,t,z+v) for u,v in arc(w,w*1.14,.025)]
                   for t,w in ((.181,.103),(.2,.088),(.209,.094),(.221,.067),(.227,.076),(.238,.05))])
    b=Parts()
    centre=.715 if s is BETA else .727 if s is not NXG else .763
    apex=(0,centre,z+.026)
    b.rod(BLACK,(0,y+.007,z),apex,.0168,16)
    b.pin(EDGE,0,centre,z-.01,.026,.061)
    b.pin('chrome',0,centre,z+.05,.011,.006)
    for j in SIDES:
        x=s.c*j
        h=centre-j*(.109 if s is BETA else .122)
        end=(x,h,z+.041)
        cable(b,FACE,.0145,[apex,(x*.33,centre-j*.082,z+.034),
                             (x*.47,centre-j*.101,z+.039),end],12)
        b.rod(BLACK,(x*.49,centre-j*.102,z+.038),(x*.815,h+j*.009,z+.04),.0175,12)
        b.rod(METAL,(x*.461,centre-j*.099,z+.038),(x*.485,centre-j*.101,z+.038),.0175,12)
        # Slender placard stripes along the cross tube.
        for v in (-.007,0,.007):
            b.rod('robAsh',(x*.52,centre-j*.103+v,z+.055),
                  (x*.77,h+j*.012+v,z+.056),.001,5)
        b.pad(BLACK,end,(.063,.054,.059),.013)
        tip=(x,h-j*.109,z+.09)
        b.rod('robUmber' if s is NXG else EDGE,end,tip,.0203,14)
        b.rod(BLACK,(x,h-j*.098,z+.085),tip,.021,14)
        b.box(FACE,(x,h,z+.072),(.054,.043,.006))
        for i in (-1,0,1):
            b.pin('chrome',x+i*.016,h,z+.075,.004,.006)
            b.box(WHITE,(x+i*.016,h-.008,z+.076),(.007,.002,.001))
        b.pin(RED,x+.011,h+.013,z+.076,.005,.006)
        b.rod(BLACK,(x,h-j*.029,z+.029),(x,h-j*.064,z+.037),.006)
    if s is not BETA:
        cable(b,METAL if s is CADET else BLACK,.004,[(.041+.041*cos(t),centre-.051+.048*sin(t),z+.009)
                             for t in span(1.18*pi,2.92*pi,27)])
    if s is RAVEN:
        # Yellow sleeve at the elbow, carried with the T-bar.
        b.rod('robLemon',(.063,centre-.055,z+.031),(.101,centre-.085,z+.035),.021,16)
        b.rod(BLACK,(.102,centre-.086,z+.035),(.11,centre-.09,z+.035),.018,16)
    elif s is CADET:
        b.pad(EDGE,(.091,centre-.073,z+.04),(.057,.029,.038),.009)
        for u in (.075,.102):
            b.pin(METAL,u,centre-.072,z+.056,.004,.006)
    elif s is NXG:
        for j in SIDES:
            b.rod(METAL,(j*.104,centre-j*.078,z+.033),
                  (j*.118,centre-j*.087,z+.035),.017)
            b.pin(EDGE,s.c*j,centre-j*.122,z+.048,.029,.018)
    else:
        # R22's compact central fitting with a transverse lock and nut.
        b.pin(METAL,-.032,centre-.049,z+.022,.009,.064,0)
        for j in SIDES:
            b.rod(EDGE,(j*.023,centre-.049,z+.022),(j*.036,centre-.049,z+.022),.013,6)
    o.joint(b,'Teeter bar','ailerons',(0,y,z),Z,-.107)
    o.rig[-1]['pitch']=.128


def controls(o,s):
    a=Parts()
    footwell(a,s)
    pedals(o,s,a)
    for j in SIDES:
        collective(o,s,a,j)
    if getattr(o,'derivative',None)!='cabrig2':stick(o,s,a)
    o.save(a,'Cabin controls and footwells')


# Compact raised numerals on the mechanical instruments and radio strips.
SEGMENTS=('abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg')
def number(a,text,x,y,z,h,m=WHITE):
    for i,ch in enumerate(text):
        cx=x+(i-(len(text)-1)*.5)*h*.747
        if ch=='.':
            a.box(m,(cx,y-.43*h,z),(.15*h,.15*h,.0005))
            continue
        for t,u,v in zip('abcdefg',(0,.252,.252,0,-.252,-.252,0),(.5,.25,-.25,-.5,-.25,.25,0)):
            if t in SEGMENTS[int(ch)]:
                a.box(m,(cx+h*u,y+h*v,z),((.103 if u else .478)*h,(.46 if u else .1)*h,.00042))


def wheel(a,x,y,z,r=.008,m=EDGE):
    a.pin(BLACK,x,y,z,r*1.15,.006)
    a.pin(m,x,y,z+.005,r,.011)
    a.box(WHITE,(x,y+r*.39,z+.016),(.0016,.81*r,.0009))


def gauge(o,a,x,y,z,kind,r=.043):
    # Dial case, gasket and flange screws. Only the tachometer is driven.
    for u in SIDES:
        for v in SIDES:
            a.pin(METAL,x+r*u*.84,y+r*v*.84,z,.0018,.003)
    if kind=='rotor':
        o.display(a,'dial',x,y,z+.007,1.50*r,1.50*r)
    for m,d,w,t in ((BLACK,.001,1,.006),(EDGE,.006,.936,.002),
                    (BLACK,.007,.883,.001)):
        a.rod(m,(x,y,z+d),(x,y,z+d+t),r*w,40)
    if kind=='rotor':
        return
    z+=.009
    if kind=='att':
        for j in SIDES:
            a.loft('robDusk' if j>0 else 'robClay',
                   [[(x+r*.786*cos(t),y+j*r*.786*sin(t),z+q)
                     for t in span(0,pi,24)] for q in (0,.001)])
            a.box('robLemon',(x+j*r*.42,y,z+.002),(.022,.002,.001))
            for i in range(1,4):
                a.box(WHITE,(x,y+j*i*.005,z+.002),(.014 if i%2 else .023,.001,.001))
        a.pin(WHITE,x,y,z+.001,.002,.002)
        return
    full=kind in ('clock','alt','asi','hdg')
    scale=50 if kind=='alt' else 60
    for i in range(scale if full else 51):
        t=-i*tau/scale+pi*.5+(0 if full else 2.6)
        u,v=cos(t),sin(t)
        major=i%5==0
        col=WHITE
        if kind=='asi' and 6<=i<=37:
            col='robMint' if i<32 else 'robLemon' if i<37 else RED
        if kind in ('man','cat') and 31<=i<45:
            col='robMint'
        a.rod(col,(x+r*.826*u,y+r*.826*v,z),
                  (x+r*(.652 if major else .749)*u,y+r*(.652 if major else .749)*v,z),
                  .019*r if major else .011*r,5)
        if major and (r>.03 or i%15==0):
            val={'clock':i//5 or 12,'asi':i//5*10,'alt':i//5,'hdg':i*6//10,
                 'vsi':abs(25-i)*2//5,'man':5+i//2,'cat':abs(25-i)*2}.get(kind,0)
            number(a,str(val),x+r*.539*u,y+r*.539*v,z+.00064,.141*r)
    angle=dict(asi=1.562,alt=.742,hdg=1.25,man=-2.56,vsi=3.15,cat=1.12,clock=-.72)[kind]
    for t,l in [(angle,.716)]+([(angle+1.81,.392)] if kind in ('alt','clock') else []):
        a.rod(WHITE,(x-r*.185*cos(t),y-r*.185*sin(t),z+.0016),
              (x+r*l*cos(t),y+r*l*sin(t),z+.0016),r*.033,6)
    if kind in ('asi','vsi','man','cat'):
        for i in (0,1):
            a.box(METAL,(x,y-r*(.227+.074*i),z+.0007),(r*(.29-.11*i),r*.027,.0006))
    a.pin(EDGE,x,y,z+.0016,r*.104,.0019)
    a.pin(METAL,x,y,z+.0035,r*.044,.0008)
    if kind in ('alt','clock','hdg'):
        wheel(a,x-.76*r,y-.69*r,z-.006,.119*r)


def screen(o,a,kind,x,y,z,w,h):
    o.display(a,kind,x,y,z,w,h)
    a.pad(BLACK,(x,y-h/2-.014,z-.007),(w+.026,.023,.019),.006)
    for j in SIDES:
        wheel(a,x+j*(w*.5-.005),y-h/2-.014,z,.0065)
        a.box(METAL,(x+.016*j,y-h/2-.013,z+.003),(.011,.002,.002))
    for n in range(4):
        a.box(EDGE,(x+w/2+.007,y+(.2-.118*n)*h,z),(.006,.012,.006))


def panel(o,s):
    a=Parts()
    z=s.panel
    w,h,y,count={BETA:(.335,.297,.708,11),RAVEN:(.459,.322,.74,14),
                 CADET:(.348,.315,.741,12),NXG:(.502,.252,.771,6)}[s]
    # Discrete pod taper and glare hood rather than a full-width dashboard.
    a.loft(FACE,[[(x,y+v+dy,z+d) for x,v in arc(w*ratio,h*scale,r,9)]
                for d,ratio,scale,r,dy in ((-.242,.684,.61,.056,-.04),
                 (-.186,.881,.857,.074,-.017),(-.082,1,.99,.052,0),
                 (-.013,1,1,.043,0),(-.005,.975,.976,.038,0))])
    a.pad('robChar' if s is not NXG else BLACK,(0,y,z-.004),(w-.02,h-.021,.012),.042)
    visor=[(x,y+v,z) for x,v in arc(w,h,.043,12) if v>0]
    a.loft(BLACK,[[(x,y0,z+d) for y0,d in ((v-.005,-.062),(v+.009,-.062),
                     (v+.009,.041),(v-.005,.041))] for x,v,z in visor])
    cable(a,'robUmber' if s is NXG else EDGE,.003,[(x,v,z+.041) for x,v,z in visor])
    # Master caution bank and ignition/clutch at the lower corners.
    row=y+h/2-.027
    for n in range(count):
        x=(n-(count-1)/2)*(.027 if s is NXG else .0196)
        if s is NXG:
            a.box(FACE,(x,row,z+.004),(.025,.014,.006))
            a.box('robApricot' if n in (1,3) else 'robOff',(x,row,z+.008),(.021,.009,.002))
        else:
            a.pin(BLACK,x,row,z+.002,.008,.005)
            a.pin(RED if n==2 else 'robApricot' if n in (0,7) else 'robOff',x,row,z+.007,.006,.003)
            a.box('robGold',(x-.002,row+.002,z+.01),(.003,.001,.001))
            a.box(WHITE,(x,row-.011,z+.003),(.01,.0015,.001))
    if s is NXG:
        screen(o,a,'eng',-.161,.757,z+.009,.097,.145)
        screen(o,a,'pfd',.072,.757,z+.009,.292,.145)
        for j in SIDES:
            a.pin('robDusk' if j<0 else RED,j*.189,.634,z-.011,.014,.031)
            a.box('chrome',(j*.189,.634,z+.02),(.011,.004,.003))
    else:
        for j in SIDES:
            x=j*(w*.5-.049)
            yy=y-h*.5+.043
            if j<0:
                a.pad(BLACK,(x,yy,z+.007),(.031,.041,.011),.004)
                a.pad(RED,(x,yy-.009,z+.018),(.018,.024,.014),.004)
            else:
                a.pin(BLACK,x,yy,z+.002,.019,.007)
                a.pin(METAL,x,yy,z+.009,.011,.015)
                a.box(BLACK,(x,yy,z+.024),(.013,.004,.002))
                for t in span(.18,pi-.18,5):
                    a.pin(WHITE,x+.023*cos(t),yy+.023*sin(t),z+.002,.001,.001)
        if s is BETA:
            for i,kind in enumerate(('vsi','asi','rotor','att','alt','man')):
                gauge(o,a,.096*(i%3-1),.764-.096*(i//3),z+.002,kind)
        else:
            dual=s is RAVEN
            for j,kinds in ((-1,('asi','alt')),(1,('rotor','man'))):
                for n,kind in enumerate(kinds):
                    gauge(o,a,j*(.158 if dual else .103),.794-.099*n,z+.002,kind)
            if dual:
                gauge(o,a,-.131,.623,z+.002,'clock',.024)
                screen(o,a,'nav',-.052,.75,z+.009,.071,.166)
                screen(o,a,'pfd',.052,.75,z+.009,.071,.166)
            else:
                screen(o,a,'pfd',0,.748,z+.009,.076,.169)
                # The photographed trainer has a three-lamp module above the cowl.
                a.pad(EDGE,(0,.914,z-.012),(.089,.038,.025),.013)
                for i,m in enumerate((RED,'robIce','robMint')):
                    a.pin(m,.024*(i-1),.917,z,.006,.005)
            for j in (SIDES if not dual else (1,)):
                # Optional pilot-side GPS and Cadet instructor's tablet.
                x=j*(.339 if dual else .31 if j>0 else .304)
                dy=.555 if dual else .607 if j<0 else .564
                a.rod(FACE,(x,.312,z-.119),(x,dy,z-.049),.016)
                a.pin(METAL,x,.328,z-.122,.027,.034)
                if dual:
                    a.pad(FACE,(x,dy,z-.061),(.191,.218,.137),.048)
                else:
                    a.pad(BLACK,(x,dy,z-.032),(.191 if j<0 else .146,.256 if j<0 else .209,.039),.021)
                screen(o,a,'nav',x,dy,z+.019,.132 if dual else .148 if j<0 else .103,
                       .137 if dual else .21 if j<0 else .155)
    if s is NXG:
        # Flat cantilevered shade and the two side cheeks visible in the
        # Riviera brochure. The narrow lower rack has fluted cooling slots.
        a.pad('robChar',(0,.904,z-.034),(.588,.012,.226),.018,1)
        a.rod('robUmber',(-.276,.903,z+.079),(.276,.903,z+.079),.004)
        for j in SIDES:
            a.pad(EDGE,(j*.248,.858,z-.025),(.013,.088,.124),.016,0)
            for n in range(11):
                a.box(EDGE,(j*.131,.438+n*.014,z-.018),(.015,.006,.066))
            a.box(FACE,(j*.125,.509,z-.018),(.014,.182,.071))
    elif s is CADET:
        # Individual ball clamps for the asymmetric navigation displays.
        for j in SIDES:
            u=.31 if j>0 else -.304
            a.pin(FACE,u,.405,z-.092,.031,.034,1)
            a.pin(METAL,u-.024,.425,z-.092,.01,.048,0)
            a.pin(BLACK,u+.026*j,.425,z-.092,.017,.012*j,0)
            cable(a,BLACK,.004,[(u+.039*j,.491,z-.055),(u+.062*j,.419,z-.078),
                                 (u+.041*j,.361,z-.102),(u,.347,z-.115)])
    elif s is RAVEN:
        for j in SIDES:
            a.pad(EDGE,(.339+j*.08,.543,z+.006),(.014,.151,.014),.006)
            for n in range(5):
                a.box(FACE,(.339+j*.08,.505+n*.023,z+.015),(.011,.016,.006))
        a.pad(BLACK,(.339,.658,z+.012),(.179,.018,.106),.009,1)
    else:
        # Lipped housing and countersunk fixings around the short pod.
        for j in SIDES:
            for i in range(4):
                a.pin(METAL,j*.155,.621+.051*i,z+.002,.004,.003)
            cable(a,EDGE,.003,[(j*.163,.649,z+.005),(j*.163,.788,z+.005),
                              (j*.152,.832,z+.007),(j*.136,.84,z+.007)])
    # Magnetic compass hung from the canopy centre strip.
    py=s.h-.133
    pz=s.nose+((s.post+s.rake*crown(s)-.194)-s.nose)*((py-.273)/(s.h-.282))**1.94
    a.rod(BLACK,(0,py,pz),(0,py,pz+.067),.009)
    a.pad(FACE,(0,py,pz+.066),(.074,.072,.063),.017)
    a.pad(BLACK,(0,py,pz+.099),(.064,.047,.007),.01)
    for i in range(-6,7):
        a.box(WHITE,(i*.0046,py+.012,pz+.104),(.001,.01 if i%3==0 else .005,.002))
    number(a,'33',0,py-.004,pz+.104,.011)
    a.box(RED,(0,py+.014,pz+.106),(.002,.019,.001))
    o.save(a,'Flight instruments')


def radio(a,y,z,station,value):
    # Rubber keys, concentric selector, lit frequency window and memory bank.
    a.pad(BLACK,(0,y,z+.006),(.174,.046,.019),.005)
    a.pad(FACE,(0,y,z+.015),(.17,.043,.005),.004)
    a.box(BLACK,(0,y+.004,z+.018),(.105,.022,.003))
    number(a,value,0,y+.004,z+.020,.011,('robMint','robIce','robLemon')[station])
    for j in SIDES:
        wheel(a,j*.069,y+.002,z+.017,.008)
    for n in range(-4,5):
        x=n*.0128
        a.box(EDGE,(x,y-.014,z+.02),(.01,.007,.006))
        a.box(WHITE,(x,y-.014,z+.023),(.004,.001,.001))


def piston_gauges(o,s,a,y,z):
    # Make an inclined shelf, including all the small engine needles, in a
    # local XY plane and then turn it about the lower transverse edge.
    b=Parts()
    tall=s is not RAVEN
    b.pad(EDGE,(0,.08,-.003),(.193,.171,.016),.008)
    if tall:
        for i,kind in enumerate(('clock','cat')):
            gauge(o,b,-.054,.051+.067*i,.004,kind,.026)
    else:
        b.box(BLACK,(-.059,.102,.006),(.054,.024,.008))
        number(b,'24.8',-.059,.102,.011,.011,'robApricot')
        wheel(b,-.069,.034,.006,.008)
    # Three twin-needle engine/fuel clusters.
    for k in range(3):
        v=.044+.043*k
        b.pad(BLACK,(.033,v,.006),(.103,.036,.005),.008)
        for j in SIDES:
            x=.033+j*.024
            b.pad(FACE,(x,v,.009),(.042,.026,.003),.005)
            for n in range(13):
                t=.824+1.5*n/12
                b.rod('robMint' if n in range(3,9) else RED if n==2 else WHITE,
                      (x+.018*cos(t),v-.009+.018*sin(t),.011),
                      (x+.022*cos(t),v-.009+.022*sin(t),.011),.00077,5)
            theta=1.132+((k*3+j)%4)*.278
            b.rod(WHITE,(x,v-.01,.012),(x+.021*cos(theta),v-.01+.021*sin(theta),.012),.001,5)
            b.pin(METAL,x,v-.009,.011,.002,.002)
            b.box(WHITE,(x,v-.017,.009),(.013,.001,.001))
    b.box(BLACK,(0,.009,.007),(.055,.01,.004))
    number(b,'22' if s is BETA else '44',0,.009,.01,.0057)
    tilt=-.49 if s is BETA else -.533
    for m,(vs,fs) in b.groups.items():
        verts,faces=a.groups[m]
        start=len(verts)
        verts.extend((x,y+h*cos(tilt)-d*sin(tilt),z+h*sin(tilt)+d*cos(tilt)) for x,h,d in vs)
        faces.extend([(i+start,j+start,k+start) for i,j,k in fs])


def breakers(o,a,y,z,jet):
    a.pad(FACE,(0,y,z-.007),(.191,.068,.016),.008)
    for i in range(6):
        x=(i-2.5)*.023
        a.pad(BLACK,(x,y,z+.002),(.021,.042,.007),.004)
        a.box(WHITE,(x,y+.026,z+.002),(.012,.002,.001))
        mat=RED if i==5 else WHITE if not jet else METAL
        if i in (1,3):
            b=Parts()
            b.pad(mat,(x,y,z+.017),(.015,.029,.008),.003)
            b.box(EDGE,(x,y+.006,z+.021),(.008,.002,.002))
            b.box('robMint',(x,y-.009,z+.021),(.008,.003,.002))
            o.joint(b,'Instrument bus' if i==3 else 'Panel lights','display' if i==3 else 'light',
                    (x,y,z+.016),X,.46 if i==3 else -.46)
        else:
            a.pad(mat,(x,y,z+.011),(.014,.029,.012),.003)
            a.box('robChar',(x,y+.005,z+.017),(.007,.002,.001))
    for j in SIDES:
        wheel(a,j*.081,y,z+.001,.008)
        a.pin('chrome',j*.084,y-.023,z+.001,.002,.003)


def pedestal(o,s):
    a=Parts()
    jet=s is NXG
    z=s.panel
    base=.401 if s is BETA else .426 if not jet else .448
    lip=z+(.079 if s is BETA else .086 if not jet else .092)
    # The foot of the stack turns into a low, flat console between the seats.
    a.loft(BLACK,[[(u,y,(nose+aft)/2+v) for u,v in arc(width,aft-nose,.014)]
                  for y,nose,aft,width in [(.007,z-.217,-.025,.199),(.138,z-.212,-.025,.199),
                  (.184,z-.205,-.052,.191),(.189,z-.204,lip+.058,.191),
                  (.243,z-.201,lip+.005,.193),(base,z-.18,lip,.193),
                  (base+.142,z-.193,z,.193),(.665,z-.199,z-.012,.198)]])
    a.pad(FACE,(0,.181,-.235),(.191,.014,.354),.017,1)
    if jet:
        a.pad(EDGE,(0,.559,z+.028),(.204,.217,.064),.012)
        screen(o,a,'nav',0,.561,z+.075,.157,.14)
        radio(a,.41,lip,1,'124.75')
        breakers(o,a,.352,lip+.008,True)
        radio(a,.286,lip+.015,0,'1200')
        for j in SIDES:
            a.pin('chrome',j*.055,.221,lip+.03,.013,.031)
            a.pin(RED if j>0 else 'robDusk',j*.055,.221,lip+.061,.013,.011)
    else:
        piston_gauges(o,s,a,base,lip)
        breakers(o,a,base-.041,lip+.004,False)
        n=2 if s is BETA else 3
        for i in range(n):
            radio(a,base-.103-.048*i,lip+.009+i*.005,i,
                  (('121.50','1200') if s is BETA else
                   ('124.85','118.60','1200') if s is RAVEN else
                   ('123.45','130.75','1200'))[i])
        # Red locking mixture knob and adjacent carburettor heat on the
        # carburetted examples. The injected Raven has no carb-heat pull.
        for j in ((-1,) if s is RAVEN else SIDES):
            x=.069*j
            zz=-.294 if s is not BETA else -.278
            a.pin(METAL,x,.187,zz,.018,.009,1)
            a.pin('chrome',x,.196,zz,.006,.037,1)
            a.pin(BLACK if j>0 else RED,x,.226,zz,.016,.023,1)
            a.pin(WHITE,x,.249,zz,.007,.002,1)
    for j in SIDES:
        for n in range(9):
            # Rows of cooling slots on the side of the pedestal.
            a.box(EDGE,(j*.099,.288+n*.014,z-.093),(.005,.005,.104))
        a.pin(METAL,j*.071,.187,-.098,.009,.011,1)
        a.pin(EDGE,j*.071,.198,-.098,.012,.009,1)
    a.pad(FACE,(0,.114,.178),(.104,.224,.474),.018,1)
    a.pad(EDGE,(-.029,.226,.09),(.044,.009,.211),.009,1)
    for n in range(7):
        a.pin(BLACK,-.029,.231,.009+.026*n,.009,.005,1)
        a.pin(WHITE,-.029,.235,.009+.026*n,.006,.003,1)
    a.pin(METAL,-.028,.227,.242,.011,.043,1)
    a.pin(BLACK,-.028,.261,.242,.017,.019,1)
    o.save(a,'Pedestal')


def seat_bin(a,s,x,z,w,d,vent):
    # Actual under-pan void, forward piano hinge and recessed catches.
    face=z-d*.5
    a.pad(EDGE,(x,.023,z),(w,.026,d),.022,1)
    for j in SIDES:
        a.box(FACE,(x+j*(w*.5-.012),.13,z),(.018,.211,d-.023))
        a.box(BLACK,(x,.13,z+j*(d*.5-.012)),(w-.021,.209,.018))
        for n in range(4):
            a.pin(METAL,x+j*(w*.5-.027),.059+.046*n,face,.0028,-.003)
        a.box(EDGE,(x+j*(w*.5-.035),.237,z),(.047,.009,d-.025))
    if vent:
        a.pad(EDGE,(x,.133,face),(.256,.146,.012),.02)
        for n in range(9):
            a.box(BLACK,(x,.08+n*.013,face-.008),(.224,.007,.009))
    else:
        a.pad(EDGE,(x,.14,face),(w*.5,.075,.011),.009)
        a.pad(BLACK,(x,.14,face-.006),(w*.48,.061,.006),.006)
        a.pad('robCloud',(x,.139,face-.009),(w*.441,.049,.003),.004)
        for n in range(4):
            a.box(EDGE,(x,.125+n*.009,face-.011),(w*(.327 if n<3 else .273),.002,.001))
    for n in range(10):
        a.pin(METAL if n%2 else EDGE,x+(n-5)*w*.084,.243,face+.005,.006,w*.083,0)
    a.pad(BLACK,(x,.243,z),(w,.017,d),.022,1)


def cushion(a,s,x,z,w,d):
    h=.337 if s is not NXG else .356
    # Tucked perimeter, raised side bolsters and inset seat insert. The
    # cushion leading edge rolls all the way under the thigh.
    a.loft(s.trim,[[(x+u,sy,z+v) for u,v in arc(w-dw,d-dw,r,7)]
                  for sy,dw,r in ((.247,.024,.023),(.26,.002,.032),(.295,0,.042),
                                 (h-.014,.004,.048),(h,.028,.045),(h+.004,.057,.028))])
    cable(a,s.welt,.0018,[(x+u,.295,z+v) for u,v in list(arc(w,d,.042,9))+[(w*.5,d*.5-.042)]],6)
    if s is BETA:
        for u in (-1,0,1):
            for v in (-1,0,1):
                a.pad(s.insert,(x+u*w*.204,h+.004,z+v*d*.276),
                      (w*.202,.018,d*.276),.015,1,.008)
    elif s is CADET:
        for u in range(6):
            a.pad(s.insert,(x+(u-2.5)*w*.11,h+.004,z),
                  (w*.111,.019,d*.818),.019,1,.007)
    else:
        a.pad(s.insert,(x,h+.002,z),(.61*w,.02,d*.812),.035,1,.009)
        if s is NXG:
            for u in range(-7,8):
                a.rod('robDenim',(x+u*w*.035,h+.012,z-d*.313),
                      (x+u*w*.035,h+.012,z+d*.319),.0014,5)
        else:
            for j in SIDES:
                for q in range(6):
                    x0=x+j*(.079+.009*q)
                    a.rod(s.trim,(x0,h+.012,z+.143),(x0-j*.008,h+.012,z+.099-q*.006),.0012,5)
    for j in SIDES:
        a.pad(s.trim,(x+j*w*.388,h-.004,z),(.164*w,.046,d*.855),.026,1,.015)
        for i in range(21):
            a.box(s.welt,(x+j*w*.387,h+.019,z+(i-10)*d*.036),(.0016,.0014,.007))
    return h


def backrest(a,s,x,z,w,rear):
    # Use local y stations for the independent back pads and shoulder rolls.
    if s is NXG:
        profile=[(.403,.85,.078),(.428,.959,.114),(.555,.99,.118),(.699,.92,.114),
                 (.855,.803,.119),(.894,.748,.107),(.914,.675,.075),(.92,.551,.049)]
    elif s is RAVEN:
        profile=[(.414,.714,.08),(.427,.874,.108),(.49,.991,.139),(.622,1,.129),
                 (.707,.956,.12),(.789,.846,.111),(.817,.753,.091),(.825,.613,.063)]
    elif s is CADET:
        profile=[(.423,.762,.07),(.44,.925,.098),(.481,.985,.121),(.719,.927,.13),
                 (.763,.832,.11),(.792,.782,.082),(.799,.712,.044)]
    else:
        profile=[(.395,.863,.064),(.422,.975,.093),(.489,1,.128),(.623,.989,.118),
                 (.717,.886,.102),(.76,.806,.09),(.771,.687,.068)]
    def mid(y):
        return z+.17*(y-.418)
    a.loft(s.trim,[[(x+u,y,mid(y)+v) for u,v in arc(w*ratio,t,.043,7)] for y,ratio,t in profile])
    # Stitched perimeter around the shaped pad. Textured insets in the NxG.
    for j in SIDES:
        cable(a,s.welt,.0021,[(x+j*(w*ratio*.5-.013),y,mid(y)-t*.28)
                               for y,ratio,t in profile],6)
    outline=profile[1:-1]
    a.loft(s.insert,[[(x+u,y,mid(y)-t*.501+v) for u,v in arc(w*ratio*.574,.028,.012)]
                      for y,ratio,t in outline])
    for j in SIDES:
        cable(a,s.welt,.0018,[(x+j*w*ratio*.283,y,mid(y)-t*.521-.006)
                                for y,ratio,t in outline],6)
        a.loft(s.trim,[[(x+j*w*ratio*.363+u,y,mid(y)-t*.396+v)
                          for u,v in arc(w*ratio*.187,t*.428,.021)]
                         for y,ratio,t in outline])
    if s is NXG:
        for n in range(-8,9):
            cable(a,'robDenim',.0015,[(x+w*n*ratio*.031,y,mid(y)-t*.501-.014)
                                      for y,ratio,t in outline[:-2]],5)
        a.pin('robUmber',x,.84,mid(.84)-.063,.022,-.011)
        a.pin('robGold',x,.84,mid(.84)-.074,.016,-.002)
        a.pin('robNavy',x,.84,mid(.84)-.076,.011,-.001)
    elif s is CADET:
        for n in range(-3,4):
            cable(a,'robChar',.0015,[(x+w*ratio*.071*n,y,mid(y)-t*.501-.014)
                                      for y,ratio,t in outline],5)
    else:
        t,ratio,dep=outline[-2]
        for j in SIDES:
            for n in range(3):
                u=x+j*(.016+n*.008)
                a.rod(s.trim,(u,t,mid(t)-dep*.5-.014),(u+j*.006,t-.068,mid(t-.068)-.078),.0011,5)
        a.rod(s.welt,(x-w*.275,t,mid(t)-dep*.5-.014),(x+w*.275,t,mid(t)-dep*.5-.014),.0015,7)
    # Rear face, steel frame and textile chart pocket visible from aft.
    if s is BETA:
        # Two panel joints stop short of the piping on the small backrest.
        for y in (.507,.647):
            a.rod(s.welt,(x-.091,y,mid(y)-.078),(x+.091,y,mid(y)-.078),.002)
        for j in SIDES:
            cable(a,s.welt,.002,[(x+j*.031,y,mid(y)-t*.501-.015)
                                  for y,ratio,t in outline])
    elif s is RAVEN and rear:
        # Rounded shoulder wings and double-needle return seam.
        for j in SIDES:
            a.loft(s.trim,[[(x+j*w*ratio*.399+u,y,mid(y)-t*.413+v)
                           for u,v in arc(.065,.075,.024)] for y,ratio,t in outline])
            cable(a,'robHide',.002,[(x+j*w*ratio*.395,y,mid(y)-t*.413-.038)
                                    for y,ratio,t in outline])
    elif s is NXG and rear:
        for j in SIDES:
            cable(a,'robUmber',.0025,[(x+j*u,y,mid(y)-.073) for u,y in
                   ((.071,.803),(.053,.778),(.035,.768),(0,.766))])
            a.pad('robNavy',(x+j*.117,.578,mid(.578)-.058),(.056,.237,.047),.023)
    top=profile[-1][0]
    for j in SIDES:
        u=x+j*w*.313
        a.rod(BLACK,(u,.229,z+.023),(u,top-.061,mid(top)+.034),.014)
        a.pin(METAL,u,.46,z+.059,.015,.021)
    if not rear and s is not BETA:
        a.pad(FACE,(x,.56,mid(.56)+.068),(w*.787,.312,.025),.038)
        a.pad(s.trim,(x,.579,mid(.56)+.082),(w*.75,.28,.019),.031)
        a.pad('robNavy' if x>0 else 'robCloud',(x,.54,mid(.56)+.101),(w*.492,.16,.015),.005)
        a.pad(s.insert,(x,.514,mid(.56)+.113),(w*.667,.137,.022),.023)
        a.rod(s.welt,(x-w*.322,.579,mid(.56)+.121),(x+w*.322,.579,mid(.56)+.121),.003)
    return top


def belts(a,s,x,z,w,rear,top):
    j=-1 if x<0 else 1
    out=x+j*.397*w
    buckle=x-j*w*.352
    y=.424 if s is not NXG else .45
    zz=z-.144
    # Inclined three-point webbing with inertia reel, bright release and
    # folded tongue. Keep the shoulder strap in front of the curved back.
    reel_x=(x+j*.121 if abs(x)<.01 else j*(s.w-.123))
    reel_z=(s.end-.063 if rear or s is BETA else .517 if s is not NXG else .554)
    reel_y=crown(s)-.061
    a.pad(BLACK,(reel_x,reel_y,reel_z),(.061,.067,.043),.014)
    a.pin(METAL,reel_x,reel_y+.015,reel_z-.021,.007,-.005)
    band(a,'robBelt',[(reel_x,reel_y,reel_z-.025),
            (out,top+.027,z+.024),(x+j*w*.271,top-.039,z-.037),
            (x,.635,z-.08),(buckle,y,zz)],(.0185*j,-.012,0),(0,0,.0027))
    band(a,'robBelt',[(out,.293,z-.05),(out,.369,z-.13),
                       (x,.38,zz-.042),(buckle,y,zz)],(0,.0183,0),(0,0,.0026))
    a.rod(BLACK,(x-j*.367*w,.257,z-.078),(buckle,y,zz),.014)
    a.pad(METAL,(buckle,y,zz),(.065,.056,.026),.009)
    a.pad(BLACK,(buckle,y,zz-.014),(.048,.04,.012),.006)
    a.pad(RED,(buckle-j*.023,y,zz-.022),(.013,.035,.009),.003)
    a.box(METAL,(buckle,y,zz-.021),(.012,.027,.003))


def seats(a,s):
    for rear in ([False,True] if s.seats>2 else [False]):
        z=s.end-.359 if rear else .196
        w=(.395 if s is NXG else .426) if rear else s.pan
        d=(.411 if s is NXG else .389) if rear else .396 if s is BETA else .422
        if rear:
            positions=[-.415,0,.415] if s is NXG else [-.265,.265]
        else:
            positions=[-s.c,s.c]
        for x in positions:
            seat_bin(a,s,x,z,w-.018,d-.011,x==0)
            cushion(a,s,x,z,w,d)
            back=z+d*.5-.038
            top=backrest(a,s,x,back,w,rear)
            belts(a,s,x,back,w,rear,top)
        if not rear and s is not BETA:
            a.pin(BLACK,-s.w+.09,.738,.466,.016,2*(s.w-.09),0)
            for j in SIDES:
                a.rod(FACE,(j*(s.w-.112),.203,.39),(j*(s.w-.112),.738,.466),.013)
                a.pin(METAL,j*(s.w-.118),.738,.466,.02,.016,0)


def furniture(o,s):
    a=Parts()
    seats(a,s)
    o.save(a,'Cabin seats and restraints')



def headset(a,x,y,z,m):
    # A suspended aviation headset, individual ear seals, bridge, plug,
    # microphone boom and the flexible lead back to the roof jacks.
    a.pin(METAL,x,y+.112,z,.006,-.066)
    a.pin(BLACK,x,y+.112,z-.067,.011,-.006)
    for d,r in ((.106,.006),(.119,.004)):
        cable(a,BLACK,r,[(x+d*cos(t),y+d*sin(t),z-.039) for t in span(-.279,pi+.279,29)])
    cable(a,EDGE,.013,[(x+.102*cos(t),y+.102*sin(t),z-.039) for t in span(.82,2.31,13)])
    for j in SIDES:
        a.rod(METAL,(x+j*.106,y-.011,z-.039),(x+j*.094,y-.075,z-.049),.005)
        a.pad(BLACK,(x+j*.073,y-.067,z-.056),(.032,.109,.081),.034,0,.012)
        a.pad(m,(x+j*.095,y-.067,z-.056),(.036,.091,.072),.032,0,.011)
        a.pin(METAL,x+j*.096,y-.067,z-.091,.011,-.004)
    cable(a,FACE,.0035,[(x-.09,y-.061,z-.09),(x-.081,y-.087,z-.14),
                      (x-.042,y-.112,z-.158),(x+.019,y-.112,z-.162)])
    a.pad(BLACK,(x+.017,y-.112,z-.162),(.044,.024,.028),.01)
    cable(a,BLACK,.003,[(x+.106,y-.085,z-.056),(x+.13,y-.134,z-.066),
            (x+.143,y-.139,z-.059),(x+.161,y-.117,z-.042),(x+.151,y+.018,z-.04),
            (x+.146,y+.161,z-.071),(x+.122,y+.195,z-.097)])
    a.pad(FACE,(x+.122,y+.192,z-.097),(.066,.033,.058),.008)
    a.pin('chrome',x+.122,y+.191,z-.097,.005,-.027,1)


def cargo(a,s):
    # Cadet: dropped footwells in front, a raised carpeted deck with two
    # underfloor locker lids behind them, and an exposed seat crossbeam.
    end=s.end
    for j in SIDES:
        a.pad('robWeave',(j*.304,.024,.593),(.442,.044,.26),.032,1)
        x=j*.281
        for d in SIDES:
            a.box(FACE,(x+d*.211,.118,.929),(.019,.211,.416))
            a.box(BLACK,(x,.118,.948+d*.204),(.418,.211,.023))
        a.pad(EDGE,(x,.226,.943),(.475,.024,.445),.023,1)
        a.pad('robWeave',(x,.241,.943),(.448,.014,.403),.024,1)
        for i in range(13):
            a.pin(METAL if i%2 else BLACK,x-.195+.03*i,.239,.734,.005,.029,0)
        for d in SIDES:
            a.pin(BLACK,x+d*.19,.249,1.111,.015,.004,1)
            a.pin(METAL,x+d*.19,.253,1.111,.009,.002,1)
            a.box(BLACK,(x+d*.19,.255,1.111),(.002,.001,.01))
        # Short tie-down eyes on each outboard rail.
        for zz in (.794,1.091):
            a.pad(METAL,(j*.502,.237,zz),(.04,.013,.054),.006,1)
            cable(a,BLACK,.004,[(j*.502,.243+.028*sin(t),zz+.018*cos(t))
                                 for t in span(0,pi,10)])
    a.pad(FACE,(0,.133,.595),(.182,.267,.362),.016)
    a.pad(EDGE,(0,.272,.816),(.093,.026,.639),.013,1)
    for j in SIDES:
        a.pin('chrome',j*.029,.285,.6,.009,.009,1)
        a.pin(RED if j<0 else BLACK,j*.029,.293,.6,.007,.011,1)
    a.pad('robWeave',(0,.486,end-.047),(.988,.347,.068),.043)
    for i in range(14):
        a.pin(METAL,(i-6.5)*.068,.632,end-.081,.003,-.004)
    # Shallow aluminium edge trims around the removable floor panels.
    for side in SIDES:
        x=side*.27
        for j in SIDES:
            a.box(EDGE,(x+j*.224,.249,.94),(.008,.008,.363))
            a.pin(METAL,x+j*.224,.252,.81,.004,.003,1)
        a.pad(BLACK,(x,.249,1.112),(.112,.011,.028),.008,1)
        a.box('robWeave',(x,.255,1.112),(.085,.006,.009))
    # One soft flight bag on the left leaves the other lid and latch exposed.
    x,z=-.273,.929
    a.pad('robNavy',(x,.361,z),(.346,.22,.245),.041,2,.019)
    for d in SIDES:
        a.pad(EDGE,(x,.344,z+.127*d),(.239,.139,.021),.027)
        a.box(METAL,(x,.405,z+.14*d),(.206,.003,.002))
        a.box('robGold',(x-.095,.393,z+.142*d),(.008,.021,.002))
        u=x+d*.111
        a.loft('robBelt',[[(u+dx,y+d*dy,z+v+d*dz) for dx,d in
                          ((-.014,-1),(.014,-1),(.014,1),(-.014,1))]
                          for y,v,dy,dz in ((.254,-.14,0,-.002),(.427,-.14,0,-.002),
                           (.471,-.115,.002,-.002),(.474,-.10,.002,0),(.474,.10,.002,0),
                           (.471,.115,.002,.002),(.439,.14,0,.002),(.254,.14,0,.002))])
        a.pad(METAL,(u,.351,z-.144),(.035,.052,.007),.004)
        a.pad(BLACK,(u,.361,z-.148),(.021,.015,.003),.003)
        a.pad(BLACK,(u,.338,z-.148),(.021,.011,.003),.003)
    cable(a,BLACK,.009,[(x-.076,.467,z),(x-.068,.511,z),(x-.049,.518,z),
                       (x+.049,.518,z),(x+.068,.511,z),(x+.076,.467,z)])


def vent(a,x,y,z,m):
    a.pad(m,(x,y,z),(.151,.018,.065),.012,1)
    a.pad(BLACK,(x,y-.009,z),(.135,.006,.049),.013,1)
    for n in range(9):
        a.box(EDGE,(x+(n-4)*.014,y-.014,z),(.004,.004,.042))
    a.box(METAL,(x,y-.017,z),(.116,.003,.002))
    a.box(EDGE,(x+.016,y-.019,z),(.02,.006,.008))


def overhead(o,s):
    a=Parts()
    h=s.h-.009
    if s is BETA:
        # The R22 has no rear seating bay or the long air-conditioning trunk.
        a.pad(s.lining,(0,.956,s.end-.031),(.91,.375,.055),.052)
        headset(a,.197,.961,s.end-.059,'robAsh')
        a.pad(EDGE,(-.316,1.078,.47),(.158,.078,.079),.018)
        for n in range(3):
            a.pin('chrome',-.362+n*.045,1.079,.431,.011,-.003)
            a.pin(BLACK,-.362+n*.045,1.079,.427,.006,-.002)
        a.pad(BLACK,(0,h-.018,.291),(.113,.035,.314),.017,1)
        a.pad('lamp',(0,h-.039,.199),(.075,.007,.052),.009,1)
        for j in SIDES:
            a.rod(METAL,(j*.409,.73,.525),(j*.371,.925,.524),.007)
    else:
        # Raised rear air return and structural liner around the mast.
        a.loft(s.lining,[[(x,y,z) for x,z in ((-r,s.end+.006),(-r,s.end-t),
                  (r,s.end-t),(r,s.end+.006))] for y,r,t in
                  ((.884,.171,.052),(.931,.244,.107),(1.053,.272,.13),(h,.293,.135))])
        a.pad(FACE,(0,1.013,s.end-.127),(.201,.104,.024),.019)
        for i in range(8):
            a.box(BLACK,(0,.978+i*.01,s.end-.14),(.176,.006,.006))
        if s is CADET:
            cargo(a,s)
            headset(a,.262,.974,s.end-.121,'robWeave')
        if s is RAVEN:
            a.pad('robHide',(0,.224,.913),(.093,.416,.518),.032)
            a.pad(s.trim,(0,.438,.902),(.106,.058,.476),.023,1)
            a.pad(FACE,(0,.246,.647),(.084,.127,.013),.012)
            for j in SIDES:
                a.pin(METAL,.021*j,.271,.634,.009,-.005)
                a.pin(BLACK,.021*j,.271,.629,.006,-.003)
        if s is NXG:
            a.pad(s.trim,(0,h-.026,.511),(.242,.063,1.137),.059,1)
            for j in SIDES:
                cable(a,'robUmber',.003,[(j*.102,h-.053,z) for z in (.024,.89,1.01)])
            for z in (.108,.843):
                for x in ((-.053,.053) if z<.6 else (-.079,0,.079)):
                    a.pin(EDGE,x,h-.056,z,.035,-.009,1)
                    a.pin(METAL,x,h-.065,z,.03,-.005,1)
                    a.pin(BLACK,x,h-.069,z,.026,-.006,1)
                    for i in range(-2,3):
                        a.box(EDGE,(x+i*.009,h-.076,z),(.003,.003,.042-abs(i)*.005))
            a.pad(FACE,(0,h-.077,.564),(.122,.044,.19),.015,1)
            a.pin(BLACK,0,h-.113,.508,.023,-.047)
            a.pin('robTeal',0,h-.113,.46,.017,-.003)
            a.pin(RED,.04,h-.098,.518,.004,-.002,1)
        else:
            a.pad(s.lining,(0,h-.053,.452),(.928,.107,.254),.051,1)
            for j in SIDES:
                if s is RAVEN:
                    for x in (.121,.302):
                        vent(a,j*x,h-.106,.403,FACE)
                else:
                    vent(a,j*.306,h-.106,.46,FACE)
                for z in (.54,.394):
                    a.pin(EDGE,j*.416,h-.107,z,.011,-.006,1)
                    a.pin(METAL,j*.416,h-.113,z,.006,-.003,1)
                a.pad(FACE,(j*.214,h-.106,.531),(.169,.011,.042),.007,1)
                a.pad('lamp',(j*.214,h-.113,.532),(.143,.004,.027),.005,1)
    # Pull handle and chain at the centre of the roof, adjustable map
    # lights, headset sockets and a guarded ceiling switch.
    z=.371 if s is BETA else .404 if s is NXG else .451
    y=h-(.039 if s is BETA else .057 if s is NXG else .106)
    a.pad(BLACK,(0,y-.012,z),(.086,.022,.159),.014,1)
    for i in range(10):
        a.pin(METAL,0,y-.02-i*.009,z,.003,-.006,1)
        a.pin('chrome',0,y-.025-i*.009,z,.001,-.005,1)
    a.pin(BLACK,-.052,y-.112,z,.009,.104,0)
    for j in SIDES:
        for i in range(2):
            a.pin('chrome',j*.023,y-.022,z-.048+.093*i,.009,-.005,1)
            a.pin(BLACK,j*.023,y-.027,z-.048+.093*i,.006,-.002,1)
        a.pin(BLACK,j*.107,h-.002,.015,.021,-.023,1)
        a.pin(METAL,j*.107,h-.025,.015,.016,-.006,1)
        a.pin('lamp',j*.107,h-.031,.015,.013,-.004,1)
    a.pin(METAL,0,y-.02,z+.058,.004,-.018,1)
    a.pin(RED,0,y-.038,z+.058,.006,-.008,1)
    o.save(a,'Cabin rear fittings and ceiling')


def cameras(o,s):
    labels=[]
    def add(zh,en,ja,eye,target,fov):
        labels.append([zh,en,ja])
        o.view(eye,target,fov)
    h=s.h
    c=s.c
    p=s.panel
    add('座艙全景','Cockpit','コックピット全景',(0,h-.179,.286),(0,.56,p+.08),77)
    add('右座駕駛','Right pilot','右操縦席',(c,h-.226,.21),(.054,.674,p),69)
    add('左座視野','Left seat','左席',(-c+.057,h-.18,.084),(-.055,.669,p+.043),77)
    add('雙桿與中央台','Controls and stack','操縦桿と中央コンソール',
        (.302,.818,.103),(-.038,.383,p+.237),76)
    add('主儀表板','Instrument cluster','計器盤',(.067,.849,p+.435),(.009,.692,p),59)
    if s is BETA:
        add('雙座與肩帶','Seats and harnesses','座席とベルト',
            (0,1.041,-.363),(0,.593,.382),74)
        add('座墊下收納','Under-seat bins','座席下収納',
            (.213,.363,-.382),(.244,.189,.078),66)
        add('耳機與後壁','Headset and aft wall','ヘッドセットと後壁',
            (-.313,.931,.132),(.273,.893,.52),68)
    else:
        if s is CADET:
            add('後部載物區','Aft cargo area','後部荷物室',
                (-.347,.976,.547),(.116,.319,.917),80)
            add('後艙地板蓋','Locker lids','床下収納の蓋',
                (.401,.654,.995),(-.245,.203,.818),79)
        else:
            add('後排三席' if s is NXG else '後排雙席','Rear bench' if s is NXG else 'Rear pair',
                '後部3席' if s is NXG else '後部2席',
                (0,h-.221,.312),(0,.581,s.end-.18),84)
            add('後座側視','Across the cabin','後席側面',
                (-s.w+.13,.87,.633),(.259,.526,s.end-.21),77)
        add('後座望向駕駛艙' if s is not CADET else '載物區向前','Looking forward','前方を望む',
            (.015,h-.257,s.end-.189),(0,.708,p),68)
    add('頂棚與通風','Roof and ventilation','天井と換気口',
        (-.281,.59,.073),(.026,h-.024,.276),84)
    add('前艙門' if s is BETA else '後艙門','Pilot door' if s is BETA else 'Rear door',
        '操縦席ドア' if s is BETA else '後部ドア',
        (-.08,.796,.083 if s is BETA else .641),
        (s.w,.576,.016 if s is BETA else .829),84)
    if s is NXG:
        add('遮光罩與航電架','Shade and avionics rack','遮光板と機器架',
            (-.419,.86,-.196),(-.124,.647,p),53)
    elif s is BETA:
        add('橫桿與中央接頭','T-bar pivot','横棒の支点',(.18,.958,.162),(0,.693,-.146),53)
    elif s is CADET:
        add('右側導航架與文件','Right mount and documents','右側架台と書類',
            (.109,.823,.098),(.401,.429,-.49),57)
    else:
        add('右側導航器','Right navigation pod','右側の航法装置',
            (.131,.796,-.098),(.336,.554,p),46)
    return labels


def build(o,k):
    s=TYPES[k]
    shell(o,s)
    controls(o,s)
    panel(o,s)
    pedestal(o,s)
    furniture(o,s)
    overhead(o,s)
    return dict(suite=s.suite,deck=s.deck,engines=1,width=2*s.w,height=s.h-.009,
                seats=s.seats,labels=cameras(o,s))
