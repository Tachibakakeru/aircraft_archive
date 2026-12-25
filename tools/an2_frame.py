"""An-2 transport, late 7.20 m tail. Stations measured aft in the flight line.
PZL operating manual (1970) fig. 1.1. Ground scene is on all three wheels.
The parked attitude must rotate the control axes as well as the mesh.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from airframe_parts import *
from build_an8 import rail,SIDES,LABELS,ease
from build_an70 import configure
from coaler_gear import rolling
from transport_parts import animate,linear_gear_motion
from regional_gear import mix,clamp
QA=Path(__file__).resolve().parents[1]/'models_src/qa317/colt'
L,B,LOW=12.40,18.176,14.236
FLIGHT=12.735
ATT=rad(11.5)
M,R,TR=2.937,.40,.235
AXLE=8.23
TW=M+AXLE*cos(ATT)+(R-TR)*sin(ATT)
TZ=R+AXLE*sin(ATT)+(TR-R)*cos(ATT)
F=Vector((cos(ATT),0,sin(ATT)))
U=Vector((-sin(ATT),0,cos(ATT)))
Y=Vector((0,1,0))
G=Vector((0,0,1))
ORIGIN=Vector((3.687,0,R))
ZP=2.475
def P(s,y,h):return ORIGIN+F*(M-s)+Y*y+U*(h-R)
def body(v):
    q=Vector(v)-ORIGIN
    return Vector((M-q.dot(F),q.y,R+q.dot(U)))
def setup(stage=True):
    d.ROOT=QA if stage else QA.parents[2]
    (d.ROOT/'models/blender').mkdir(exist_ok=True,parents=True)
    configure()
    c.SCALE=12/L
    d.X=lambda s:L/2-s
    for k,v in dict(pearl=(.825,.846,.859),enamel=(.014,.093,.298),case=(.15,.258,.29),
        band=(.018,.143,.388),cream=(.944,.807,.293),cloth=(.657,.047,.04),fabric=(.798,.821,.841),
        exhaust=(.23,.168,.134),wire=(.177,.193,.198),canopy=(.036,.103,.153),
        lens=(.042,.129,.204),dove=(.646,.693,.726),lead=(.207,.246,.284)).items():
        d.M[k]=c.material(k,v,.5 if k=='wire' else .127)
def pin(name,p,q,r,mat='steel',key=None,part='gear',n=18):
    rod(name,p,q,r,mat,part,key,n)
def boss(name,p,axis,r,w,mat='steel',key=None,part='gear',n=24):
    pin(name,p-axis*w*.5,p+axis*w*.5,r,mat,key,part,n)
def block(name,a,b,l,r,h,t,col,part='fuselage',key=None):
    strip(name,[[P(s,y,z) for y,z in ((l,h),(l,t),(r,t),(r,h))] for s in (a,b)],col,part,key,True,True)
def cross(name,pts,thick,w,mat,part='gear',key=None):
    # Streamlined strut, long axis pointing approximately forward
    s,e=pts
    u=(e-s).normalized()
    v=u.cross(F).normalized()
    a=v.cross(u)
    strip(name,[[s.lerp(e,f)+(v*thick*cos(t)+a*w*sin(t))*(1-.06*sin(pi*f)) for t in span(0,tau,24)[:-1]]
        for f in span(0,1,5)],mat,part,key,True,True)
def gear():
    for j,t in SIDES:
        p=P(M,j*1.70,R)
        k='wheel_'+t
        joint(k,p,Y,math.tau*6,'wheels','gear')
        rolling(p,k,sign=j,dimensions=(R,.26))
        foot=p-j*Y*.179
        pin('Through axle',foot-j*Y*.048,p-j*Y*.121,.046,'steel')
        boss('Trunnion',foot,Y,.073,.084,'steel')
        for s in [2.245,4.075]:
            q=P(s,j*.428,1.724)
            pin('Wishbone',foot,q,.0295,'control')
            pin('Shoe',q,foot.lerp(q,.893),.044,'steel')
            boss('Fork bolt',foot.lerp(q,.077),Y,.023,.094,'steel')
        top=P(3.236,j*.854,2.219)
        # The two locating brackets are attached to the longeron, not the wing.
        pin('Strut fitting',top-Y*j*.106,top+Y*j*.016,.085,'alloy')
        pad('Root boot',top-U*.049,F,Y,U,.186,.118,.129,'pearl','gear')
        q=foot.lerp(top,.22)
        pin('Oleo rod',foot,q,.047,'chrome')
        cross('Shock strut',(q,top),.069,.119,'pearl')
        for f in (.2,.242,.827):
            boss('Strut band',foot.lerp(top,f),(top-foot).normalized(),.081,.028,'alloy')
        cross('Gusset',(top,foot.lerp(top,.69)),.079,.188,'pearl')
        rail('Brake line',[foot.lerp(top,u)-F*.087-Y*j*.041 for u in (.06,.165,.43,.81)],.006,'graphite','gear')
    p=P(TW,0,TZ)
    top=p+F*.14+U*.338
    pin('Tail oleo',top+G*.038,top+U*.21,.046,'chrome')
    pin('Tail mount',top+U*.158,top+U*.414,.065,'alloy')
    joint('fork',top,G,rad(39),'steer','gear')
    boss('Fork swivel',top,G,.072,.092,'dusk','fork')
    for j,_ in SIDES:
        v=p+Y*j*.141
        rail('Trailing fork',[v,v+F*.157+U*.199,top+Y*j*.14-U*.055,top-U*.016],.026,'steel','gear','fork')
        boss('Fork end',v,Y,.038,.049,'steel','fork')
        boss('Tail stud',v+Y*j*.024,Y,.024,.021,'chrome','fork',n=8)
    joint('wheel_N',p,Y,math.tau*6*R/TR,'wheels','gear',parent='fork')
    rolling(p,'wheel_N',sign=1,dimensions=(TR,.21))
    boss('Tail inboard cap',p-Y*.097,Y,.083,.022,'control','wheel_N')

def finish(anchors):
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    labels=dict(LABELS,steer=('尾輪偏轉','Tailwheel swivel','尾輪の旋回'),
        pitch=('槳距 17°–32°','Blade pitch 17°–32°','プロペラピッチ 17°–32°'),
        cargo_aft=('客門 − ／ 貨門 ＋','Entry − / Cargo +','乗降扉 − ／ 貨物扉 ＋'),
        flaps=('上下翼襟翼','Upper & lower flaps','上下翼フラップ'),
        slats=('上翼自動縫翼','Automatic upper slats','上翼の自動スラット'),
        ailerons=('差動副翼','Differential ailerons','差動補助翼'),
        roll_trim=('左副翼配平','Port trim tab','左補助翼トリム'),
        cooling_L=('引擎冷卻葉片','Cowl gills','カウルフラップ'))
    signed={'steer','rudder','ailerons','elevators','trim','yaw_trim','roll_trim','cargo_aft'}
    controls=[(k,tr(*v),-1 if k in signed else 0) for k,v in labels.items() if any(r['channel']==k for r in d.RIG.values())]
    def timeline():
        end=animate(True)
        # Animate each signed roll command against the flap-dependent travel limit.
        import numpy as np
        for tag in ('L','R'):
            a=d.RIG['aileron_'+tag]
            ob=a['object']
            ob.animation_data_clear()
            def roll(t):
                cmd=np.interp(t,[0,.78,.9,1.2,1.54,1.69,2.24],[0,1,1,0,-1,-1,0])
                flap=np.interp(t,[0,.82,1.6,2.24],[0,1,.61,0])
                amt=np.interp(cmd,*zip(*a['motion']))
                return amt*(1-flap/15) if amt>0 else amt
            c.keyframe_joint(a,[(i/60,roll(i/60)) for i in range(137)])
        for r in d.RIG.values():linear_gear_motion(r['object'])
        return end
    d.export_model('an2','an2','SKY ARCHIVE / Antonov An-2 utility transport',controls,anchors,timeline,
        takeoff=dict(batch=312,revision=5,rigidBatches=True,wheelRadius=R*12/L,wheelCycleTurns=6,engines=1,
            takeoffFlaps=.625,viewExtent=round(6.12*B/L,3),tailRise=ATT,tailRotation=rad(7.5),
            propellerBlades=4,aileronUpStop=rad(12),fixedGear=True,tailwheel=True,concept=False))

# Five port lights including the one carried by the man door. The opposite
# wall has a sixth porthole and there is one small tail compartment window.
DA,DB=5.674,7.204
PA,PB=6.034,6.844
Z0,Z1=1.873,3.333
ZW=2.919
SHELL=[(1.425,.793,1.693,3.267,2.1),(1.76,.797,1.687,3.252,2.12),
 (2.18,.803,1.661,3.186,2.22),(2.555,.816,1.637,3.263,2.48),
 (3.033,.838,1.601,3.625,3.14),(3.468,.85,1.584,3.731,3.65),
 (5.345,.85,1.591,3.697,3.88),(7.24,.85,1.623,3.631,3.88),
 (7.74,.763,1.713,3.615,3.15),(8.822,.584,1.935,3.594,2.6),
 (10.747,.307,2.317,3.54,2.06),(11.553,.203,2.51,3.477,2),
 (11.628,.163,2.561,3.42,2),(11.698,.106,2.61,3.36,2)]
def skin(j,s,z,h=0):
    w,lo,hi,n=c.profile(SHELL,s)
    a=abs(2*(z-lo)/(hi-lo)-1)
    return P(s,j*(w*max(0,1-a**n)**(1/n)+h),z)
def curve(j,s,a,h=0):
    w,lo,hi,n=c.profile(SHELL,s)
    def pow2(t):return math.copysign(abs(t)**(2/n),t)
    return P(s,j*(w+h)*pow2(cos(a)),(hi+lo)/2+pow2(sin(a))*(hi-lo)*.5)
def side(name,j,v,w,bot,top,col,key=None,off=0,n=12,m=6):
    strip(name,[[skin(j,s,z,off) for z in span(bot,top,m)] for s in span(v,w,n)],col,'fuselage',key)
def contour(box,t):
    a,b,l,h,ra=box
    z=mix(l,h,t)
    f=max(0,ra-min(z-l,h-z))
    dx=ra-math.sqrt(max(0,ra*ra-f*f))
    return a+dx,b-dx,z
def border(name,box,gauge,col,key,depth=0,j=1):
    # Sweep a thin rounded jamb or double-sided liner around an aperture
    a,b,l,h,r=box
    def path(d,y):
        return [skin(j,s+(r+d)*cos(a),z+(r+d)*sin(a),y)
                for i,(s,z) in enumerate(((b-r,h-r),(a+r,h-r),(a+r,l+r),(b-r,l+r)))
                for a in span(i*pi/2,(i+1)*pi/2,16)]
    strip(name,[path(d,y) for d,y in gauge],col,'fuselage',key,True)
def ports(s,j,key=None):
    def ring(r,y):return [skin(j,s+r*cos(t),ZW+r*sin(t),y) for t in span(0,tau,44)[:-1]]
    strip('Window gasket',[ring(r,y) for r,y in ((.17,0),(.167,.007),(.156,.009),(.152,-.018),(.164,-.021))],
        'dusk','fuselage',key,True)
    strip('Cabin glass',[ring(r,y) for r,y in ((.16,.003),(.136,.008),(.098,.014),(.045,.017),(.009,.019))],
        'lens','fuselage',key,True,True)
    strip('Inner reveal',[ring(.161,-.018),ring(.152,-.044),ring(.163,-.046)],'control','fuselage',key,True)
def pad(name,p,f,u,v,x,y,z,col,part='fuselage',key=None):
    # Soft corners on canvas pads, roof brow, instrument box etc.
    rows=[]
    for t,k in [(-1,.74),(-.86,.918),(-.58,.99),(0,1),(.54,.99),(.84,.93),(1,.74)]:
        def sn(q):return math.copysign(abs(q)**.41,q)
        rows.append([p+v*(z*t)+k*(f*(x*sn(cos(a)))+u*(y*sn(sin(a)))) for a in span(0,tau,36)[:-1]])
    strip(name,rows,col,part,key,True,True)
def seating():
    block('Deck',3.348,7.155,-.589,.589,1.817,1.856,'steel')
    block('Walkway',3.347,7.11,-.343,.343,1.852,1.86,'graphite')
    block('Bulkhead',7.11,7.134,-.685,.685,1.856,3.339,'dove')
    block('Rear partition',7.103,7.108,-.297,.297,1.86,3.252,'slate')
    for j,t in SIDES:
        # Side-facing folding canvas seats leave a clear aisle to the exit.
        for i in range(6):
            x=3.576+i*.372
            w=.172
            pad('Seat sling',P(x,j*.549,2.311),F,Y,U,w,.197,.033,'cloth')
            pad('Backrest',P(x,j*.746,2.535),F,U,Y,w,.177,.023,'slate')
            for l in [-1,1]:
                pin('Lap belt',P(x+w*l*.762,j*.733,2.359),P(x+w*l*.22,j*.519,2.369),.015,'graphite',part='fuselage')
            for y in (.384,.682):
                pin('Stanchion',P(x,j*y,2.272),P(x,j*(y-.032),1.864),.013,'steel',part='fuselage')
            pin('Seat frame',P(x,j*.36,2.278),P(x,j*.748,2.278),.016,'alloy',part='fuselage')
        for z in (2.138,2.707,3.202):
            pin('Stringer',P(3.514,j*.746,z),P(7.105 if j<0 else 5.569,j*.746,z),.012,'alloy',part='fuselage')
    for j in (-1,1):
        s=6.44+j*.161
        rail('Retractable stirrup',[P(s,.623,1.81),P(s,.787,1.54),P(s,.804,1.427)],.015,'steel')
    pin('Footrest',P(6.262,.804,1.427),P(6.617,.804,1.427),.021,'graphite',part='fuselage')
def skin_panels():
    for j,t in SIDES:
        # Raised glasshouse is open at the top forward of the centre section.
        for a,b,angle in [(1.425,1.87,90),(1.87,3.467,34)]:
            strip('Forebody',[[curve(j,s,t) for t in span(-pi/2,rad(angle),50)]
                for s in span(a,b,42)],'pearl','fuselage')
        for a,b in ((7.269,8.35),(8.35,11.698)):
            strip('Tail barrel',[[curve(j,s,t) for t in span(-pi/2,pi/2,57)]
                for s in span(a,b,69)],'pearl','fuselage')
        for low,angle,k in [(Z0-.01,-pi/2,-1),(Z1+.01,pi/2,1)]:
            def row(s):
                w,b,h,n=c.profile(SHELL,s)
                end=math.asin(k*abs(2*(low-b)/(h-b)-1)**(n/2))
                return [curve(j,s,t) for t in span(end,angle,20)]
            strip('Lower shell' if k<0 else 'Crown',[row(s) for s in span(3.467,7.269,72)],'pearl','fuselage')
        def band(a,b,k=None):
            for u,v,col in [(Z0-.01,ZW-.274,'pearl'),(ZW-.274,ZW-.233,'band'),
                    (ZW-.233,ZW-.192,'white'),(ZW-.192,ZW+.202,'band'),(ZW+.202,Z1+.01,'pearl')]:
                side('Window band',j,a,b,u,v,col,k,n=max(4,int((b-a)*19)))
        band(3.467,DA-.01 if j>0 else 7.269)
        if j>0:band(DB+.01,7.269)
        for a,b in ((1.425,3.467),(7.269,10.21)):
            for bottom,top,col in [(-.274,-.233,'band'),(-.192,.202,'band')]:
                def row(s):
                    dz=max(0,s-7.269)*.091
                    return [skin(j,s,ZW+dz+z*min(1,(10.217-s)*.33),.005) for z in span(bottom,top,8)]
                strip('Tapered stripe',[row(s) for s in span(a,b,67)],col,'fuselage')
        for i in range(4 if j==1 else 6):ports(3.822+.487*i,j)
        for s in [1.681,3.484,5.541,7.309,8.47,9.704,10.73]:
            a=34 if s<3 else 90
            rail('Shell seam',[curve(j,s,t,.002) for t in span(-pi/2+.02,rad(a)-.02,52)],.002,'dove')
    strip('Tail closure',[[curve(j,11.698,t) for j in (-1,1)] for t in span(-pi/2,pi/2,40)],'pearl','fuselage')
    seating()
    for j,t in SIDES:
        a=5.66 if j>0 else 7.124
        side('Cabin lining',j,3.471,a,1.906,3.311,'dove',off=-.037,n=40,m=30)
        for i in range(4 if j==1 else 6):
            s=3.822+.487*i
            strip('Interior glass',[[skin(j,s+r*cos(t),ZW+r*sin(t),-.044) for t in span(0,tau,44)[:-1]]
                for r in [.158,.088,.012]],'glass','fuselage',None,True,True)
        for i in range(4 if j==1 else 7):
            s=3.588+.487*i
            rail('Frame',[skin(j,s,z,-.049) for z in span(2.377,3.282,12)],.01,'alloy')
        side('Aft panel',j,7.675,8.565,2.321,2.498,'pearl',off=.004)
        for s in [7.876,8.339,8.763]:
            border('Inspection seam',(s-.12,s+.12,2.374,2.517,.041),[(0,.008),(.004,.008)],'alloy',None,j=j)
    from build_an124 import stencil
    for j,t in SIDES:
        stencil('AN-2',lambda a,b:skin(j,2.024+j*(a-.5)*.376,2.836+b*.14,.021),'white')
    # Aerial mast; wire runs to the fixed fin, clear of the balanced rudder.
    pin('Aerial mast',P(3.176,0,3.54),P(3.203,0,4.235),.016,'coral',part='cockpit')
    pin('Insulator',P(3.202,0,4.212),P(3.214,0,4.257),.022,'white',part='cockpit')
    pin('HF aerial',P(3.21,0,4.244),P(11.066,0,5.564),.003,'wire',part='fuselage',n=8)

def doors():
    cargo=(DA,DB,Z0,Z1,.278)
    inner=(PA,PB,Z0+.02,Z1-.02,.198)
    # The small door folds inwards for boarding. During loading the outer
    # panel opens first and the same door then props it near frame 15.
    q=P(6.439,.879,3.361)
    joint('freight',q,F,rad(91),'cargo_aft','fuselage',motion=[(-1,0),(0,0),(.51,1),(1,1)])
    p=P(PB,.761,ZW)
    joint('entry',p,U,rad(-115),'cargo_aft','fuselage',parent='freight',
        motion=[(-1,.793),(0,0),(.535,0),(1,1)])
    for s in (5.976,6.882):
        x=P(s,.879,3.361)
        boss('Lift pin',x,F,.015,.153,'steel','freight','fuselage')
        for sign in (-1,1):
            boss('Hinge socket',x+F*sign*.066,F,.022,.033,'dove',None,'fuselage')
            pin('Header plate',x+F*sign*.066,skin(1,s-sign*.066,3.439),.016,'dove',part='fuselage')
        pin('Hinge leaf',x,skin(1,s,3.255),.019,'control','freight','fuselage')
    for z in [2.151,3.047]:
        x=P(PB,.761,z)
        boss('Entry pin',x,U,.014,.133,'steel','entry','fuselage')
        for sign in (-1,1):
            y=x+U*sign*.052
            boss('Entry knuckle',y,U,.021,.03,'alloy','freight','fuselage')
            pin('Fixed arm',y,skin(1,PB+.079,z+sign*.052,-.029),.012,'dove','freight','fuselage')
        pin('Entry strap',x,skin(1,PB-.081,z,-.025),.012,'dove','entry','fuselage')
    # Nested rounded cutouts. Break the cross sections at each tangent and
    # at the paint edges so the stripes match the adjacent fixed skin.
    outer=(DA-.01,DB+.01,Z0-.01,Z1+.01,.288)
    aperture=(PA-.008,PB+.008,Z0+.012,Z1-.012,.206)
    def limits(z,o):
        a,b,l,h,r=o
        if z<l or z>h:return (PA+PB)/2,(PA+PB)/2
        return contour(o,(z-l)/(h-l))[:2]
    def rect(o):return lambda z:o[:2]
    def rr(o):return lambda z:limits(z,o)
    def fill(n,k,left,right,lo,hi):
        zs={lo,hi,ZW-.274,ZW-.233,ZW-.192,ZW+.202}
        for a,b,l,h,r in [cargo,inner,aperture,outer]:
            zs.update(ease(l,l+r,16)+ease(h-r,h,16))
        zs=sorted(z for z in zs if lo<=z<=hi)
        def color(z):
            return 'band' if -.274<z-ZW<-.233 or -.192<z-ZW<.202 else 'pearl'
        # Batch each continuous strip at its paint breaks.
        for h in [0,-.039]:
            prev=None
            rows=[]
            for a,b in zip(zs,zs[1:]):
                if b-a<.00001:continue
                if max(right(z)-left(z) for z in (a,b))<.0002:continue
                mat=color((a+b)/2) if not h else 'dove'
                if prev!=mat or abs(end-a)>.00001:
                    if rows:strip(n,rows,prev,'fuselage',k)
                    rows=[[skin(1,s,a,h) for s in span(left(a),right(a),3)]]
                rows.append([skin(1,s,b,h) for s in span(left(b),right(b),3)])
                prev,end=mat,b
            if rows:strip(n,rows,prev,'fuselage',k)
    for i in (0,1):
        def between(n,key,big,small,lo,hi):
            left,right=(big,small) if i==0 else (small,big)
            fill(n,key,lambda z:left(z)[i],lambda z:right(z)[i],lo,hi)
        between('Jamb crown',None,rect(outer),rr(outer),Z0-.01,Z1+.01)
        between('Cargo frame','freight',rr(cargo),rr(aperture),Z0+.012,Z1-.012)
    for l,h in [(Z0,Z0+.012),(Z1-.012,Z1)]:
        fill('Door rail','freight',lambda z:rr(cargo)(z)[0],lambda z:rr(cargo)(z)[1],l,h)
    fill('Boarding panel','entry',lambda z:rr(inner)(z)[0],lambda z:rr(inner)(z)[1],Z0+.02,Z1-.02)
    for box,key in ((outer,None),(aperture,'freight'),(cargo,'freight'),(inner,'entry')):
        border('Jamb edge',box,[(0,-.039),(0,0)],'graphite',key)
        if box in (outer,aperture):
            border('Jamb seal',box,[(0,.0015),(.009,.002)],'steel',key)
    ports(6.429,1,'entry')
    x=skin(1,6.135,2.527,.013)
    boss('Latch',x,Y,.035,.034,'alloy','entry','fuselage')
    pin('Latch handle',x+Y*.022,x+Y*.022-F*.135,.013,'chrome','entry','fuselage')
    pin('Inside handle',x-Y*.075,x-Y*.075-F*.146,.011,'gold','entry','fuselage')
    for a in (5.83,7.056):
        for z in (2.226,2.912):
            boss('Catch',skin(1,a,z,.001),Y,.033,.01,'alloy','freight','fuselage')
    # Small ball at the top of the inboard leaf, shown in the bracing position.
    x=skin(1,6.199,3.259,-.046)
    pin('Stay fitting',x,x-Y*.069,.014,'steel','entry','fuselage')
    boss('Stay ball',x-Y*.077,F,.021,.041,'steel','entry','fuselage')

def flightdeck():
    # Lower triangular observation lights, projecting side windows and
    # the eyebrow are three separate curtains around the real windscreen.
    stations=[
      ((1.869,0,3.255),(1.858,0,3.286),(2.312,0,3.717),(2.47,0,3.784)),
      ((1.907,.36,3.162),(1.888,.439,3.245),(2.328,.39,3.719),(2.474,.371,3.768)),
      ((2.147,.671,2.947),(2.019,.82,3.179),(2.443,.74,3.66),(2.555,.643,3.771)),
      ((2.459,.711,2.925),(2.368,1.009,3.136),(2.649,.961,3.602),(2.729,.823,3.736)),
      ((2.9,.754,2.93),(2.863,1.014,3.108),(2.989,.967,3.574),(2.988,.848,3.711)),
      ((3.207,.794,2.969),(3.18,.99,3.121),(3.222,.935,3.566),(3.174,.813,3.693)),
      ((3.469,.823,3.038),(3.469,.851,3.153),(3.469,.783,3.517),(3.469,.638,3.652))]
    for j,t in SIDES:
        rows=[[P(s,j*y,z) for s,y,z in st] for st in stations]
        def frame(line,r=.017,col='pearl'):rail('Canopy bow',line,r,col,'cockpit')
        for n,(a,b) in enumerate(zip(rows,rows[1:])):
            for k in range(3):
                glass=(k==1 or (k==0 and n in (2,3,4)) or (k==2 and n in (0,1,2,3)))
                col=('glass' if k==1 and n<2 else 'canopy') if glass else 'pearl'
                strip('Faceted windshield' if glass else 'Quarter cowl',[[v[k].lerp(v[k+1],f) for f in (0,1)]
                      for v in [a,b]],col,'windshield' if glass else 'cockpit')
            if n>0:
                frame(b[:2],.012)
                frame(b[2:],.014)
            frame(a[1:3],.018)
            frame([a[0],b[0]],.014)
            frame([a[3],b[3]],.024)
            frame([a[2],b[2]],.014)
            frame([a[1],b[1]],.021)
        frame(rows[-1],.019)
        # No straight seam between the curved forward deck and flat panes.
        strip('Canopy sill',[[p[0],curve(j,s[0][0],rad(33.4)),P(s[0][0],.54*j,2.862)]
              for p,s in zip(rows,stations)],'pearl','cockpit')
        strip('Cabin front seal',[[curve(j,1.87,t),P(1.902,0,2.882)] for t in span(rad(32),pi/2,32)],'pearl','cockpit')
        strip('Cabin back seal',[[curve(j,3.467,t),P(3.461,0,2.925)] for t in span(rad(32),pi/2,32)],'pearl','cockpit')
        def crown(p):
            s,y,z=body(p[3])
            return [P(s,y*(1-u),z+u*(2-u)*(3.786-z)) for u in span(0,1,19)]
        strip('Flight deck crown',[crown(r) for r in rows[1:]],'pearl','cockpit')
        boss('Wiper drive',P(1.863,j*.372,3.251),F,.023,.044,'steel',part='windshield')
        pin('Wiper arm',P(1.842,j*.371,3.246),P(2.053,j*.108,3.512),.007,'ink',part='windshield')
        pin('Wiper blade',P(1.91,j*.133,3.348),P(2.189,j*.079,3.648),.01,'rubber',part='windshield')
        pad('Crew seat',P(2.896,.419*j,2.449),F,Y,U,.233,.173,.062,'graphite','cockpit')
        pad('Crew back',P(3.12,.419*j,2.665),Y,U,F,.174,.195,.041,'slate','cockpit')
        pin('Control column',P(2.633,j*.414,2.179),P(2.674,j*.414,2.761),.016,'ink',part='cockpit')
        rail('Yoke',[P(2.683,j*.414+.139*cos(a),2.766+.085*sin(a)) for a in span(.75*pi,2.25*pi,25)],.012,'ink','cockpit')
        for u in (-.195,-.067,.067,.195):
            for z in (2.598,2.733):
                p=P(2.376,j*(.279+.78*u),z)
                boss('Dial rim',p,F,.057,.032,'steel',part='cockpit')
                boss('Instrument',p-F*.017,F,.048,.013,'ink',part='cockpit')
                pin('Needle',p-F*.026,p-F*.026+Y*u*.154+U*.024,.003,'white',part='cockpit')
    block('Instrument panel',2.238,2.36,-.51,.51,2.496,2.816,'graphite','cockpit')
    block('Front floor',1.964,3.36,-.464,.464,1.934,1.969,'steel','cockpit')
    block('Cockpit partition',3.327,3.351,-.503,.503,1.988,3.416,'slate','cockpit')
