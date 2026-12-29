"""DC-9 Series 10 through 50, MD-80 series, MD-90-30 and 717-200. McDonnell Douglas and Boeing ACAP
general arrangement, apron clearances and door envelope sheets.
The common Douglas nose, wing box family and station plugs are intentional."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from classic_transport import *
from dataclasses import dataclass
from classic_fans import front
import boeing_classic as detail

@dataclass(frozen=True)
class Variant:
    title:str
    length:float
    span:float
    top:float
    nose:float
    base:float
    track:float
    tail:float
    hold:tuple
    intake:float
    offset:float
    hub:float
    fan:float
    radius:float
    wing:tuple
    exits:tuple
    floor:float

VARIANTS={
'dc9':Variant('DC-9-32 / JT8D-9',36.37,28.44,8.46,2.32,16.22,5.,5.61,
    (9.96,23.367),22.85,2.70,2.96,.515,.683,(14.21,19.71,21.12),(15.756,16.802),2.254),
'md80':Variant('MD-82 / JT8D-217',45.06,32.85,9.108,2.32,22.05,5.08,6.125,
    (9.765,16.46,30.01),30.24,2.70,3.484,.627,.839,(19.18,26.018,28.686),(21.902,22.984),2.343),
'b717':Variant('717-200 / BR715',37.80,28.448,8.916,2.31,17.6,4.90,5.61,
    (9.933,24.562),23.706,2.911,3.002,.7366,.974,(15.222,20.942,22.414),(17.356,18.357),2.337)}
# ACAP 2.2 sheets 5–9. The plugs fore and aft of the wing box
# differ. Do not scale the nose, nacelle, rear stairs or wheel diameters.
from dataclasses import replace
for key,deck,power,length,width,base,track,fwd,aft in (
        ('dc91','15','7',31.82,27.25,13.32,5.,8.45,18.57),
        ('dc92','21','11',31.82,28.44,13.32,5.,8.45,18.57),
        ('dc94','41','11',38.28,28.44,17.10,5.,10.07,25.02),
        ('dc95','51','17',40.72,28.45,18.57,4.88,10.08,27.79)):
    shift=base-16.22
    exits=(12.99,) if base<14 else (15.756+shift,16.802+shift)
    VARIANTS[key]=replace(VARIANTS['dc9'],title=f'DC-9-{deck} / JT8D-{power}',
        length=length,span=width,base=base,track=track,
        top=dict(dc91=8.41,dc92=8.36,dc94=8.66,dc95=8.76)[key],tail=5.625 if key=='dc91' else 5.61,
        hold=(fwd,aft),hub=3.15 if base>=17 else 2.96,intake=length-13.52,wing=tuple(x+shift for x in VARIANTS['dc9'].wing),exits=exits)
# Douglas ACAP 2.2, 2.3, 2.6, 2.7. Preserve the centre-wing box relative
# to the main gear. Short-body plugs differ ahead of and behind the wing.
for key,number,engine in [('md81',81,209),('md83',83,219),('md88',88,219)]:
    VARIANTS[key]=replace(VARIANTS['md80'],title=f'MD-{number} / JT8D-{engine}')
for key,length,base,height,stations in [
        ('md87',39.75,19.18,9.40,(8.36,13.59,25.18)),
        ('md90',46.50,23.52,9.40,(9.94,18.15,31.33))]:
    ref=VARIANTS['md80']
    ds=base-ref.base
    v90=key=='md90'
    VARIANTS[key]=replace(ref,length=length,top=height,base=base,hold=stations,
        title='MD-90-30 / IAE V2525-D5' if v90 else 'MD-87 / JT8D-217C',
        wing=tuple(x+ds for x in ref.wing),exits=tuple(x+ds for x in ref.exits),
        nose=2.31 if v90 else ref.nose,span=32.87 if v90 else ref.span,
        intake=32.715 if v90 else 24.93,hub=3.352 if v90 else ref.hub,
        offset=2.90 if v90 else ref.offset,fan=.805 if v90 else ref.fan,
        radius=1.065 if v90 else ref.radius)
ID=sys.argv[-1]
DC=ID.startswith('dc9')
LONG=ID=='dc95'
A=VARIANTS[ID]
MD=ID.startswith('md')
SHORT=ID=='md87'
IAE=ID=='md90'
DETAILED=DC or MD
B=ID=='b717'
L=A.length
M=A.nose+A.base
D=A.floor-2.254
def hull():
    # Same load-bearing front pressure section, distinct afterbodies.
    z=2.789+D
    rows=[(0,.026,2.17+D,.031),(.11,.362,2.191+D,.294),(.424,.713,2.256+D,.507),
          (1.082,1.097,2.387+D,.762),(1.617,1.286,2.442+D,.938),(2.373,1.455,2.594+D,1.274),
          (3.698,1.628,2.761+D,1.703),(5.58,1.676,z,1.812),(min(A.intake-1.831,L-14.56) if MD else A.intake-1.831,1.676,z,1.812)]
    for t,r,q,h in ([(14.153,1.671,2.812,1.781),(11.066,1.58,2.864,1.698),(9.45,1.411,3.011,1.554),
            (7.512,1.167,3.14,1.39),(5.66,.783,3.311,1.146),(3.621,.197,3.583,.774),
            (3.387,.082,3.596,.654)] if MD else
           [(13.622,1.667,2.819,1.789),(10.613,1.614,2.879,1.712),(8.513,1.43,2.998,1.561),
            (6.422,1.085,3.261,1.311),(4.841,.693,3.582,.955),(3.605,.287,3.828,.661),
            (3.529,.203,3.854,.634)] if B else
           [(12.011,1.656,2.81,1.774),(9.417,1.581,2.891,1.678),(7.909,1.415,3.019,1.494),
            (5.778,1.062,3.375,1.063),(4.038,.54,3.632,.565),(3.76,.349,3.653,.405),(3.412,.039,3.631,.062)]):
        rows.append((L-t,r,q+D,h))
    if ID=='md81':
        # Early production round cone, before the flat retrofit.
        rows[-2:]=[(L-4.66,.518,3.50+D,.80),(L-3.77,.257,3.61+D,.403),
                   (L-3.387,.108,3.666+D,.132)]
    return rows

class Wing:
    stroke=(-.385,0,-.039) if not MD else (-.468,0,-.048)
    def geometry(self):
        x0,x1,x2=A.wing
        tip=A.span/2-.438
        kink=4.83 if MD else 4.345
        le=lambda y:x0+(.505 if DC else .547)*y
        te=lambda y:x1+.093*y+.138*max(0,y-kink)
        # ACAP 2.3, G. Retain the centre section at the gear.
        rise={'dc91':2.255,'dc92':2.347,'dc9':2.257,'dc94':2.25,'dc95':2.249}
        h=lambda y:1.536+D+.044*y
        if DETAILED:
            h=lambda y:1.536+D+.044*y+(rise.get(ID,2.625 if IAE else 2.705)-1.536-D-.044*A.span/2)*max(0,y-kink)/(A.span/2-kink)
            self.slat_gap=.068 if MD else .044
            self.extra_stations=[2.254,5.92,8.56,10.82,12.44]
        tc=lambda y:.143-.00349*y
        e=11.631 if MD else 9.971
        self.spans=[(3.346,kink-.064),(kink+.054,(kink+e)/2-.058),((kink+e)/2+.052,e-.011)]
        q=span(1.962,tip-.074,5)
        slats=[(u+.025,v-.025) for u,v in zip(q,q[1:])]
        flaps=[(3.334,kink-.052,.783,()),(kink+.056,e,.781,())]
        if ID=='dc91':slats=[]
        return le,te,h,tc,3.334,kink,tip,None,slats,flaps,[(e+.125,tip-.091)]
    def cut(self,ob):
        panels.open_wheel_bay(ob,*MAIN,kit.crown+.046)
        panels.open_wheel_bay(ob,*MAIN[:2],1.776,kit.roof_h)
    def finish(self,w,f,tag):
        tip=A.span/2-.438
        if DETAILED:
            # Keep the recessed well below a smooth, closed upper fillet.
            # The shoulder of a retracted tyre reaches 2.15 m inboard.
            # A level roof alone leaves a rectangular step at the wing root.
            def crown(y,s):
                t=(s-w.le(y))/(w.te(y)-w.le(y))
                wing=w.point(y,t,1)
                def fade(a,b,x):
                    u=min(1,max(0,(x-a)/(b-a)))
                    return 1-u*u*(3-2*u)
                # Roll the root into the barrel, keeping the taller
                # part of the wheel well inside the pressure shell.
                top=1.914+D+(.361 if MD else .301)*math.exp(-4.25*max(0,y-1.482))
                edge=fade(.549,min(1.831,w.te(y)-M-.112) if s>M else 1.865,abs(s-M))
                crest=top-.044*((s-M)/1.24)**2
                z=wing.z-.024+edge*fade(kit.outer+.004,3.287 if MD else 3.325,y)*(max(wing.z+.018,crest)-wing.z+.024)
                return P(s,f*y,z)
            strip('Curved wing glove '+tag,[[crown(y,s) for s in span(M-1.865,min(M+1.831,w.te(y)-.112),92)]
                for y in span(1.434,3.287 if MD else 3.324,61)],'white','wing')
            detail.wing_lines(w,tip-.473,(5.23,7.104,9.02,11.83,tip-.73),root=3.364)
        rows=[]
        if MD:
            # Match the full-depth rib at the tip joint, thin towards the lens.
            chord=w.te(tip)-w.le(tip)
            fr=[.5-.5*cos(pi*r) for r in span(0,1,36)]
            for t in span(0,1,30):
                y=tip+.438*sin(t*pi/2)
                x=w.le(tip)+.18*sin(t*pi/2)+.20*t**4
                depth=.16+.84*cos(t*pi/2)**.6
                rows.append([P(x+r*chord*(1-.29*t**3),f*y,
                    w.height(y)+u*depth*max(.012,d.naca(r,w.tc(tip))*chord))
                    for u in (1,-1) for r in fr[::u]])
            for y in (4.41,7.87,10.61,13.34,tip-.125):
                strip('Lower skin lap',[[w.point(y+i,r,-1,-.003)
                      for r in span(.276,.546,16)]for i in (-.006,.006)],'trim','wing')
            for y in (5.3,8.77,11.96,14.30):
                strip('Tank inspection plate',[[w.point(y+.115*r*cos(t),.375+.031*r*sin(t),-1,-.005)
                    for t in span(0,tau,32)[:-1]] for r in (.90,1)],'steel','wing',None,True)
        for t in ([] if MD else span(0,1,22)):
            y=tip+.438*sin(t*pi/2)
            x=w.le(tip)+(.331*t+.154*t**4 if DETAILED else .541*t)
            length=(w.te(tip)-w.le(tip))*(1-.357*t**4 if DETAILED else 1-.632*t*t)
            rows.append([P(x+r*length,f*y,w.height(y)+u*max(.001,d.naca(r,.092)*length))
                       for u in (1,-1) for r in span(0,1,18)[::u]])
        strip('Sculpted wingtip',rows,'white','wingtip',None,True,True)
        lamp=rows[12][6 if MD else 3]
        if MD:
            oval('Lens ferrule',lamp,(.121,.047,.036),'trim','wingtip')
            lamp=lamp+Vector((.015,f*.012,.007))
        oval('Position light',lamp,(.1,.039,.035),'red' if f>0 else 'green','wingtip')
        # The DC-9 family has exposed/slender linkages, no large A320 canoes.
        for j,(u,v,frac,_) in enumerate(self.geometry()[9]):
            key=f'flap_{tag}_{j}'
            for y in span(u+.247,v-.246,1 if not j else 2):
                rod('Flap link',w.point(y,frac+.017,-1,-.041),w.point(y,frac+.152,-1,.001),.023,'steel','wing',key)
                moving=d.OBJECTS[-1]
                panels.move_panel(moving,key,self.stroke)
                rod('Flap track',w.point(y,.617,-1),w.point(y,frac-.056,-1,-.037),.025,'steel','wing')

class Gear:
    bar_scale=.72
    main_pair=(.315,.291)
    nose_pair=(.206,.196)
    nose_hinge=1.71+D
    outer=A.track/2+.72
    split=.476
    crown=(1.864 if DC else 1.956)+D
    roof_h=(2.233 if DC else 2.39)+D
    partition=(.178,1.564,A.track/2-.129)
    def underside(self,y):return .912+D+.069*min(y,1.56)**2+.218*max(0,y-1.56)
    def roof(self,y):return max(self.crown,self.roof_h-.023-5*max(0,y-1.448))
kit=Gear()
NOSE=(.541,2.791,.551)
MAIN=(M-.64,M+.64,kit.outer)
R=.508 if MD else .466
def truck_details(ax,pv,key):
    # Brake packs stay with the axle, not the rotating rims.
    for side in (-1,1):
        def at(t,x,y):
            return pv.lerp(ax,t)+Vector((x,side*y,0))
        for y,r,mat in ((.084,.137,'trim'),(.102,.151,'steel'),(.12,.147,'graphite')):
            rod('Brake stack',at(1,0,y),at(1,0,y+.015),r,mat,'gear',key,28)
        for t,x in ((.493,0),(.643,-.167),(.832,0)):
            rod('Scissor pin',at(t,x,.021),at(t,x,.053),.031,'trim','gear',key,16)
            rod('Pin retainer',at(t,x,.051),at(t,x,.059),.018,'gold','gear',key,6)
        tube('Brake hose',[at(.314,-.112,.062),at(.58,-.112,.062),
            at(.663,-.161,.068),at(.8,-.088,.081),at(.95,-.055,.11)],.009,'ink','gear',key)
        for t in (.371,.532):
            rod('Hose ferrule',at(t,-.112,.062),at(t+.023,-.112,.062),.013,'steel','gear',key,10)
    for t,r in ((.19,.121),(.45,.121),(.556,.128),(.76,.085)):
        rod('Oleo gland',pv.lerp(ax,t),pv.lerp(ax,t+.019),r,'steel','gear',key,28)

def chassis():
    air.rolling_gear('nose',0,kit)
    a,b,outer=MAIN
    for f,tag in air.SIDES:
        for name,start,end in [('fwd',NOSE[0],1.852),('leg',1.852,NOSE[1])]:
            key='nose_door_'+name+'_'+tag
            panels.bay_panel(key,start+.014,end-.013,.01,NOSE[2]-.012,f,lambda s,y:bd.depth(s,y)-.005,
                -f*88,hinge_outside=True)
            hinge_offset(key,-.087 if name=='fwd' else -.055)
            if name=='fwd':d.RIG[key]['motion']=[(0,0),(.14,1),(.83,1),(1,0)]
        key='gear_'+tag
        y=A.track/2
        ax=P(M,f*y,R)
        pv=P(M-.057,f*(y-.164),1.734+D)
        joint(key,pv,(1,0,0),-f*rad(94),'gear','gear',motion=d.GEAR_TRAVEL)
        rod('Shock absorber',pv,pv.lerp(ax,.568),.114,'trim','gear',key)
        rod('Piston',pv.lerp(ax,.538),ax,.076,'steel','gear',key)
        rod('Side brace',pv+Vector((.316,0,.011)),pv.lerp(ax,.607),.052,'trim','gear',key)
        tube('Oleo link',[pv.lerp(ax,.494),pv.lerp(ax,.643)-Vector((.167,0,0)),pv.lerp(ax,.832)],.025,'steel','gear',key)
        rod('Axle',ax-Vector((0,.315,0)),ax+Vector((0,.315,0)),.074,'steel','gear',key)
        if DETAILED:truck_details(ax,pv,key)
        wk='wheel_'+tag
        d.joint(wk,ax,(0,1,0),tau,'wheels','gear',parent=key)
        for g in (-1,1):
            pt=ax+Vector((0,g*.315,0))
            d.wheel(tag,pt,wk,R,.291)
            rod('Bearing',pt+Vector((0,g*.145,0)),pt+Vector((0,g*.164,0)),.099,'trim','gear',wk)
        low=lambda s,t:.89+D+.084*min(t,1.58)**2+.187*max(0,t-1.58)
        # Keep the wheel-well liner below the curved fairing.
        high=lambda t:kit.roof_h-.04-(.334*min(1,max(0,(t-1.462)/.23)) if DC else
                                      .483*min(1,max(0,(t-1.519)/.205)))
        xs=span(0,outer,80)
        for x in a,b:
            strip('Jamb',[[P(x,f*t,low(x,t)),P(x,f*t,high(t))] for t in xs],'white','gear')
        strip('Roof',[[P(x,f*t,high(t)) for t in xs] for x in (a,b)],'white','gear')
        strip('Keel',[[P(x,f*t,low(x,t)) for t in (0,.313 if DETAILED else .282)] for x in (a,b)],'white','gear')
        strip('Well lip',[[P(x,f*outer,z) for z in (low(x,outer)-.214,high(outer))] for x in (a,b)],'white','gear')
        if DETAILED:
            for x,direction in ((a,1),(b,-1)):
                for t in (.52,.92,1.297,1.836,2.2,2.57,2.92):
                    rod('Well former',P(x+.001*direction,f*t,low(x,t)+.092),
                        P(x+.001*direction,f*t,high(t)-.022),.007,'steel','gear',None,10)
                for z in (1.682,1.758):
                    rod('Service run',P(x+.004*direction,f*.36,z),
                        P(x+.004*direction,f*2.996,z),.005,'trim','gear',None,10)
        k='main_door_'+tag
        joint(k,P(a,.837*f,1.354+D+(.065 if B else 0)),(1,0,0),-f*rad(84),'gear','gear',motion=[(0,0),(.14,1),(.83,1),(1,0)])
        panels.bay_panel(k,a+.011,b-.011,.319,1.669,f,low,joint=k)
        end=y-.184
        sh='shoulder_door_'+tag
        joint(sh,P(M,(outer-.101)*f,low(a,outer)-.019),(1,0,0),f*rad(83),'gear','gear',motion=d.FOLDING_DOOR_TRAVEL)
        panels.bay_panel(sh,a+.013,b-.013,end+.016,outer-.021,f,low,joint=sh)
        inv=Matrix.Rotation(f*rad(94),3,'X')
        def leaf(s,t,z):return pv+inv@(P(s,f*t,low(s,t)+z)-pv)
        strip('Leg shield',[[leaf(s,t,z) for z,order in [(0,1),(.028,-1)]
            for t in span(1.694,end-.003,21)[::order]] for s in span(a+.013,b-.013,16)],'white','gear',key,True,True)
        if MD:
            for s in (a+.098,b-.098):
                strip('Shield return',[[leaf(s+dx,t,dz) for dx,dz in
                   ((-.022,.027),(-.008,.043),(.008,.043),(.022,.027))]
                   for t in span(1.746,end-.059,14)],'steel','gear',key,True,True)
            for s in (a+.047,b-.047):
                for t in span(1.766,end-.08,4):
                    rod('Shield fastener',leaf(s,t,.001),leaf(s,t,-.003),.011,'trim','gear',key,10)
        for s in (M-.145,M+.115):
            rod('Cover stay',leaf(s,2.047,.02),pv.lerp(ax,.247),.016,'trim','gear',key)

def jt8d_access(loc,shell,tag):
    # Fixed equipment on the case, with separate inner stiffeners on each
    # leaf. Keep clear of the manifold and its full opening envelope.
    dr=A.radius-.683
    for side in (-1,1):
        key='fan_cowl_'+tag+str(side)
        for x,r in ((.55,.654),(1.44,.649),(1.632,.647)):
            r+=dr
            # Scallop the middle frame around the oil line.
            for lo,hi in ([(20,83),(106,175)] if x==1.44 else [(20,175)]):
                shell('Cowl frame',[(x-.011,r+.012),(x+.011,r+.012)],side*lo,side*hi,'trim',key,n=26)
        def point(x,a,r):
            r+=A.fan-.515
            return loc(x,side*sin(rad(a))*r,cos(rad(a))*r)
        for x in (.813,1.303):
            for a in (42,126):
                strip('Accessory housing',[[point(u,a+v,r) for v,r in
                      ((-7,.55),(-7,.583),(-5,.597),(5,.597),(7,.583),(7,.55))]
                      for u in (x,x+.104)],'steel','engine',None,True,True)
                rod('Fitting',point(x+.05,a,.596),point(x+.05,a,.615),.021,'gold','engine',None,8)
        for a in (154,161):
            tube('Harness',[point(.653,a,.593),point(.84,a,.6),point(.94,a-5,.606),
                 point(1.289,a-5,.606),point(1.412,a,.593),point(1.561,a,.58)],.011,'ink','engine')
            for x in (1.001,1.237):
                rod('Harness clip',point(x,a-5,.606),point(x+.029,a-5,.606),.017,'gold','engine',None,10)
        for a in range(10,180,20):
            rod('Flange nut',point(.741,a,.57),point(.726,a,.57),.012,'trim','engine',None,6)

def lower_strake(f,tag,loc,prof,parent=None):
    """Outer lower chine follows the local casing taper, including the D5 sleeve."""
    a=rad(143 if IAE else 139)
    start,end=((2.074,3.81) if IAE else (1.845,4.925) if SHORT else (2.505,4.204))
    def section(t):
        s=start+(end-start)*t
        r=next(r+(s-x)*(v-r)/(y-x) for (x,r),(y,v) in zip(prof,prof[1:]) if x<=s<=y)
        h=.009+(.168 if SHORT else .128)*sin(pi*t)**.56
        return [loc(s,f*((r+dr)*sin(a)+d*cos(a)),(r+dr)*cos(a)-d*sin(a))
                for d,dr in ((-.021,-.008),(-.009,h*.94),(0,h),(.009,h*.94),(.021,-.008))]
    strip('Nacelle strake '+tag,[section(t) for t in span(0,1,36)],
          'white','engine',parent,True,True)

def v2500(f,tag,loc,rev,shell):
    rev('Bypass plenum',[(1.69,1.007),(2.42,.951),(3.62,.843),(4.42,.722),
        (5.13,.598),(5.148,.555),(4.651,.533)],'trim')
    rev('Mixer lining',[(5.136,.549),(4.68,.501),(4.492,.002)],'ink')
    rev('Tail plug',[(4.51,.292),(4.997,.198),(5.195,.012)],'steel')
    key='sleeve_'+tag
    slide(key,'reverse','engine',(-.493,0,0))
    prof=[(1.697,1.058),(2.34,1.029),(3.07,.966),(3.68,.904),(4.036,.856)]
    lower_strake(f,tag,loc,prof,key)
    for lo,hi in [(-79,79),(101,259)]:
        shell('D5 translating sleeve',prof,lo,hi,'white',key,n=56)
        for x in span(1.73,2.141,10):
            r=1.019-.066*(x-1.73)
            shell('Cascade vane',[(x,r),(x+.019,r+.007)],lo+1,hi-1,'steel',n=42)
        for angle in span(lo+2,hi-2,12):
            shell('Cascade rib',[(1.73,1.024),(2.145,.993)],angle-.53,angle+.53,'trim',n=2)
        shell('Sleeve edge',[(1.707,1.062),(1.735,1.061)],lo+.5,hi-.5,'trim',key,n=52)
    for a in (-90,90):
        shell('C duct beam',prof,a-10.5,a+10.5,'white',n=12)
    foil('Rear pylon D5',[(loc(2.591,-f*(A.offset-1.12),-.176),3.273),
         (loc(2.357,-f*(A.offset-1.753),-.002),2.186),(loc(2.269,-f*.956,0),1.812)],
          (-1,0,0),d.UP,'white','engine',tc=.099)

def engine(f,tag):
    center=P(A.intake,f*A.offset,A.hub)
    rr=A.radius
    x=A.intake
    loc,rev,shell=front(center,tag,22 if IAE else 24 if B else 34 if MD else 33,A.fan,A.fan+.048,rr,rr*.991,1.684,'white',IAE)
    if DETAILED:
        detail.cowl_marks(loc,rev,rr,tag)
        jt8d_access(loc,shell,tag)
    if IAE:
        d.RIG['fan_cowl_'+tag+str(-f)]['angle']=rad(-f*5)
        v2500(f,tag,loc,rev,shell)
        return
    # The pylons meet the engine core aft of the opening fan panels.
    end=5.825 if B else 6.623 if MD else 5.536
    thin=rr*(.671 if B else .733)
    ramp=end-(1.131 if B else 1.086)
    tube=[(1.696,.99*rr),(2.376,.982*rr),(3.249,.937*rr),(ramp-.308,thin*1.071),(ramp-.064,thin)]
    if MD:lower_strake(f,tag,loc,tube)
    rev('Tapered tailpipe',tube+[(ramp-.042,thin*.84),(ramp-.462,thin*.799),(ramp-.673,.023)],'white')
    rev('Exhaust liner',[(ramp-.61,.001),(ramp-.48,thin*.762),(ramp-.019,thin*.898),(ramp-.014,thin*.854)],'ink')
    rev('Exhaust bullet',[(ramp-.557,thin*.527),(ramp-.19,thin*.395),(ramp-.032,.022)],'trim')
    for s in [1.73,2.393]:
        rad0=rr*(.993 if s<2 else .984)
        rev('Panel join',[(s,rad0),(s+.017,rad0)],'trim')
    foil('Rear pylon',[(loc(2.297,-f*(A.offset-.89),-.234),3.903),
         (loc(2.538,-f*(A.offset-1.79),-.091),1.829 if LONG else 2.996),(loc(2.786,-f*rr*.691,0),1.578 if LONG else 2.598)],
          (-1,0,0),d.UP,'white','engine',tc=.088)
    # Inboard cowl is split along a high longitudinal pin.
    d.RIG['fan_cowl_'+tag+str(-f)]['angle']=rad(-f*7)
    # The -51 clamshell opens in a plane canted 17 degrees inboard.
    rot=Matrix.Rotation(rad(f*17 if LONG else 0),3,'X')
    for sign in (-1,1):
        k='bucket_'+tag+str(sign)
        pivot=loc(end-.011,0,0)+rot@Vector((0,0,sign*.033))
        d.joint(k,pivot,rot@Vector((0,1,0)),rad(-sign*79),'reverse','engine')
        prof=[(ramp+.018,thin),(ramp+.149,thin*.994),(end-.152,thin*.819),(end,thin*.799)]
        mid=90*(1-sign)-(f*17 if LONG else 0)
        shell('Reverser bucket',prof,mid-85.2,mid+85.2,'steel',k)
        if DETAILED:
            for x,r in ((ramp+.155,thin*.99),(end-.171,thin*.823)):
                shell('Bucket stiffener',[(x-.012,r-.018),(x+.012,r-.021)],mid-78,mid+78,'trim',k,n=36)
            for off in (-54,-27,0,27,54):
                a=rad(mid+off)
                rod('Bucket tie',loc(ramp+.159,(thin*.99-.033)*sin(a),(thin*.99-.033)*cos(a)),
                    loc(end-.163,(thin*.823-.033)*sin(a),(thin*.823-.033)*cos(a)),.01,'trim','engine',k,10)
    # A single fixed actuator fairing at either side, shared by both
    # buckets. Its axis follows the -51 cant.
    for g in (-1,1):
        def pivotpt(s,y,z=0):return loc(s,0,0)+rot@Vector((0,g*y,z))
        if DETAILED:
            strip('Reverser stang',[[pivotpt(s,y+r*cos(t),h*sin(t)) for t in span(0,tau,20)[:-1]]
                 for s,y,r,h in ((ramp-.49,thin+.014,.02,.036),(ramp-.134,thin+.022,.049,.072),
                  (ramp+.149,thin+.039,.032,.064),(end-.23,thin+.014,.036,.058),
                  (end-.012,thin+.008,.042,.062),(end+.053,thin+.008,.022,.018))],
                  'white','engine',None,True,True)
            rod('Bucket hinge',pivotpt(end-.011,thin-.041),pivotpt(end-.011,thin+.063),.045,'trim','engine',None,24)
            rod('Hinge boss',pivotpt(end-.011,thin+.062),pivotpt(end-.011,thin+.072),.027,'steel','engine',None,16)
        else:
            rod('Bucket hinge',pivotpt(ramp-.161,thin*.995),pivotpt(end-.251,thin*.904),.026,'trim','engine')
from classic_stairs import stairs
STAIR=(L-14.01,L-10.633,.512,3.151) if MD else (L-11.66,L-8.38,.512,3.151)
def cockpit(f,dz=0):
    # One eyebrow and a dropped V sill each side. Solve on the curved shell.
    def angle(s,z):
        _,b,t=bd.ring(s)
        return math.acos((2*z-b-t)/(t-b))
    def surface(s,z,h):
        return bd.section(s,angle(s,z),f,h)
    def front(u,v,h):
        z=3.199+dz+.53*v
        end=2.08+.455*v
        t=angle(end,z)*u
        lo,hi=.92,end
        for _ in range(21):
            s=(lo+hi)/2
            if bd.section(s,t,f).z<z:lo=s
            else:hi=s
        return bd.section((lo+hi)/2,t,f,h)
    # Keep centre post, continuous weather seal and exposed metal surround.
    for suffix,mat,margin,h in [(' frame','trim',.012,.009),
                                (' seal','ink',.022,.016),('','glass',.042,.023)]:
        grid=[]
        for v in span(margin,1-margin,16):
            corner=max(0,.135-min(v,1-v))**2*1.7
            grid.extend(front(u,v,h) for u in span(margin+corner,1-margin-corner,24))
        mesh('Front windshield'+suffix,grid,grid_faces(17,25,False,False),mat,'windshield')
    def side(name,p,r=.095):
        # Smooth rows at constant height keep the pointed upper corners
        # of the two separate eyebrow lights clear of the side panes.
        for suffix,mat,margin,h in [(' frame','trim',0,.01),
                                   (' seal','ink',.018,.016),('','glass',.047,.023)]:
            grid=[]
            for v in span(margin,1-margin,20):
                pad=max(0,r-min(v,1-v))**2/(2*r)
                for u in span(margin+pad,1-margin-pad,24):
                    a,b=[(1-v)*p[i][0]+v*p[3-i][0] for i in (0,1)]
                    z,w=[(1-v)*p[i][1]+v*p[3-i][1] for i in (0,1)]
                    grid.append(surface(a+(b-a)*u,z+dz+(w-z)*u,h))
            mesh(name+suffix,grid,grid_faces(21,25,False,False),mat,'cockpit')
    side('Sliding side window',[(2.133,3.186),(2.783,2.988),(2.964,3.729),(2.58,3.729)])
    side('Aft quarter window',[(2.842,2.992),(3.576,3.315),(3.439,3.69),(3.011,3.729)])
    side('Eyebrow pane',[(2.569,3.798),(2.983,3.798),(2.937,4.045),(2.77,3.992)],.147)
    detail.wiper(f)

def door_fittings(doors,f,tag):
    for name,a,b,lo,hi in doors:
        cargo=name.startswith('cargo')
        key=name if cargo else name+'_'+tag
        # The baggage barrier is set behind the arc of the inward plug.
        if cargo:
            if ID=='md83' and name in ('cargo_mid','cargo_aft'):
                # Optional auxiliary tanks occupy the two aft holds.
                # Show the protective bulkhead behind the loading net.
                strip('Tank guard',[[P(x,-.414,z) for z in (lo+.054,hi-.052)]
                      for x in (a-.056,b+.056)],'steel','fuselage')
                for x in span(a+.057,b-.057,5):
                    rod('Guard stringer',P(x,-.402,lo+.061),P(x,-.402,hi-.06),.012,'trim','fuselage')
            for s in (a+.09,b-.09):
                rod('Hold floor runner',P(s,-.329,lo+.012),P(s,.266,lo+.012),.011,'steel','fuselage')
            for s in span(a+.042,b-.042,5):
                rod('Baggage barrier',P(s,-.303,lo+.015),P(s,-.303,hi-.033),.009,'graphite','fuselage')
            for z in span(lo+.029,hi-.047,4):
                rod('Baggage cross strap',P(a+.028,-.294,z),P(b-.028,-.294,z),.009,'trim','fuselage')
            for s in (a+.104,b-.104):
                rod('Net anchor',P(s,-.354,lo+.101),P(s,-.279,lo+.101),.024,'gold','fuselage')
            for s in span(a+.129,b-.129,3):
                patch('Hold latch',lambda u,z,h:bd.wall(u,z,f,h),s-.032,s+.032,lo+.163,lo+.192,
                      'trim','fuselage',key,off=.014,ns=2,nt=2)
        else:
            # Recessed step and lit entry bulkhead behind the door crank.
            for i in range(3):
                rod('Threshold grip',P(a+.052,f*(1.262+.073*i),lo+.005),
                    P(b-.052,f*(1.262+.073*i),lo+.005),.009,'trim','fuselage')
            for x in (a+.135,b-.135):
                for z in (lo+.22,hi-.208):
                    rod('Grab mount',P(x,f*.382,z),P(x,f*.462,z),.018,'trim','fuselage')
            for z,mat,r in ((hi-.145,'trim',.041),(hi-.15,'ice',.027)):
                rod('Entry light',P(a+.242,f*(.405 if mat=='trim' else .434),z),
                    P(b-.242,f*(.405 if mat=='trim' else .434),z),r,mat,'fuselage')
            for z in (lo+.034,lo+.224,hi-.049):
                rod('Vestibule trim',P(a+.02,f*.389,z),P(b-.02,f*.389,z),.011,'trim','fuselage')

def shell():
    if not B:stairs(STAIR,10,edging=DETAILED)
    # All three cargo arrangements are loaded on the port side.
    fairing([(M-4.823,1.119,1.586+D,.092),(M-3.861,1.543,1.574+D,.417),
        (M-1.829,1.862,1.54+D,.592),(M+1.483,1.881,1.564+D,.592),(M+(2.016 if L<33 else 2.48 if SHORT else 3.16),1.488,1.684+D,.342),
        (M+(2.375 if L<33 else 3.125 if SHORT else 3.808),1.135,1.713+D,.059)])
    barrel=detail.Barrel() if DETAILED else None
    a=A.floor
    for f,tag in air.SIDES:
        doors=[('fore',3.929,4.79,a,a+1.879 if f==1 else a+1.505)]
        if MD:
            if f==1 and not SHORT:doors.append(('aft',L-16.566,L-15.893,a,a+1.512))
            if f<0:doors[0]=('fore',4.166,4.852,a,a+1.219)
        if f>0:
            for i,s in enumerate(A.hold):
                name='cargo_fwd' if i==0 else 'cargo_aft' if s==A.hold[-1] else 'cargo_mid'
                half=.457 if name=='cargo_aft' and (not MD or SHORT) else .6731
                z=max(bd.ring(s+delta)[1] for delta in (-half,0,half))
                doors.append((name,s-half,s+half,z+.091,z+(.866 if DETAILED else .811)))
        pressure(f,tag,HULL[-1][0],doors,[(*NOSE,2.634+D),(*MAIN[:2],0,2.071 if DC else 2.21 if MD else kit.roof_h)]+([] if B else [STAIR]),-48,
                 detail.loading_door if DETAILED else None,barrel)
        if DETAILED:
            cockpit(f,D)
            door_fittings(doors,f,tag)
        else:
            air.windows(f,(3.199+D,.53,[(1.925,2.432),(2.663,2.912),(3.399,3.468)]))
            pane('Brow window',lambda x,z,h:bd.wall(x,z+D,f,h),[(2.472,3.799),(2.976,3.791),(2.955,4.088),(2.724,4.016)],
                  'cockpit',radius=.242)
        pitot(f,.941,2.281+D)
        if DETAILED:
            detail.paint(ID,doors,f,tag,a+1.072,min(A.intake+.641,L-14.13) if MD else A.intake+.641)
            for x in A.exits:detail.surround(x,a+.513,.272,.911,f)
            if LONG or MD:
                for s in (2.16,):
                    # Low strake on each cheek, swept into the nose skin.
                    strip('Nose strake',[[bd.wall(x,2.537+D-.082*(x-s)+z,f,h)
                          for h,z in ((-.022,-.018),(w,0),(-.022,.018))]
                          for x,w in ((s,.009),(s+.213,.089),(s+.766,.117),(s+.942,.01))],
                          'white','fuselage',None,True,True)
        else:
            for x in A.exits:seams(x,a+.396,.283,1.015,f)
        limit=A.intake-.83 if SHORT else L-16.873 if MD else A.intake-.563
        first,after={'md87':(26,6),'md90':(35,11),'dc91':(14,9),'dc92':(14,9),'dc9':(19,10),'dc94':(21,12),'dc95':(24,13)}.get(ID,(32 if MD else 22,11 if MD else 10))
        for x in span(5.447,A.exits[0]-.689,first)+list(A.exits)+span(
                A.exits[-1]+.691,limit,after):
            window(x,a+1.072,f,.132,.185)
        if MD:
            # The short body omits the aft service aperture and its pair
            # of aft windows. No false door on the starboard side.
            if not SHORT:
                for x in (L-15.374,L-14.914):window(x,a+1.072,f,.119,.178)
        if DETAILED:continue
        for j,col in enumerate(('blue','gold')):
            patch('Tail ribbon',lambda x,t,h:bd.section(x,2.306-(x-A.intake)*.116+t,f,h),
                A.intake+1.303,L-3.941,j*.336,.332+j*.099,col,'fuselage',off=.019,ns=64,nt=6)
    if MD:
        for f in (1,-1):
            def cheek(s,t,h):return bd.section(s,t,f,h)
            patch('Radome seam',cheek,.489,.504,0,pi,'trim','fuselage',off=.006,ns=2,nt=72)
            if ID=='md80':
                patch('Dark radome cap',cheek,0,.485,0,pi,'ink','fuselage',off=.004,ns=64,nt=80)
            for s in (3.247,3.359):
                for r,h,mat in ((.041,.006,'steel'),(.013,.009,'ink')):
                    strip('Static port',[[bd.wall(s+r*v*cos(t),2.77+D+r*v*sin(t),f,h)
                        for t in span(0,tau,20)[:-1]] for v in (.08,1)],mat,'fuselage',None,True)
        if ID=='md80':
            # Close the paint at the small, finite first fuselage frame.
            pole=P(-.002,0,HULL[0][2])
            edge=[bd.section(0,t,1,.004) for t in span(0,tau,160)[:-1]]
            mesh('Radome crown',[pole]+edge,[(0,1+i,1+(i+1)%len(edge))
                 for i in range(len(edge))],'ink','fuselage')
        # Tailcone APU discharge, stepped flange and service hatch.
        x=HULL[-1][0]
        for r,t,mat in ((.081,.012,'steel'),(.063,.017,'ink')):
            rod('APU outlet',P(x-.035,0,HULL[-1][2]),P(x+t,0,HULL[-1][2]),r,mat,'fuselage',None,36)
        for f in (-1,1):
            rear=L-6.33
            for ang in (1.42,1.98):
                patch('Tailcone access joint',lambda s,t,h:bd.section(s,t,f,h),
                      rear,rear+.71,ang,ang+.012,'trim','fuselage',off=.005,ns=16,nt=1)
            for a0 in (rear,rear+.71):
                patch('Tailcone access joint',lambda s,t,h:bd.section(s,t,f,h),
                      a0,a0+.009,1.42,1.992,'trim','fuselage',off=.005,ns=1,nt=18)
    for x in (7.434,M+2.113):
        z=bd.ring(x)[2]
        foil('Blade antenna',[(P(x,0,z-.036),.251),(P(x+.127,0,z+.393),.086)],
             (-1,0,0),(0,1,0),'white','fuselage')

def empennage():
    # Separate upper stabilizer, bullet tip and aft rudder.
    top=A.top
    base=4.213+D
    u=L-(5.126 if MD else 4.986)
    v=L-1.32
    x=L-(9.963 if MD else 9.184)
    t=lambda h:(h-base)/(top-base)
    def trailing(h):
        tail=L-4.113+2.793*t(h)
        if not (SHORT or IAE):return tail
        # The raised extension grows from the fixed cap above the rudder.
        # Loft one airfoil at each station, never extrapolate NACA past 100%.
        s=max(0,min(1,(h-(top-.834))/.353))
        return tail+.46*s*s*(3-2*s)-.081*max(0,(h-top+.082)/.082)**2
    fin=d.Surface(lambda z:x+(u-x)*t(z),trailing,lambda z:0,
        lambda z:.104-.024*t(z),d.UP,(0,1,0))
    lip=.669 if DETAILED else .651
    cap=1.154 if SHORT or IAE else .938 if DETAILED else .75
    fin.solid('Swept fin',span(base,top-cap if SHORT or IAE else top,29),0,lip,'blue','vstab',nf=21)
    fin.solid('Root',[base,base+(.52 if DETAILED else .47)],lip+.001,1,'white','vstab')
    if SHORT or IAE:
        fin.solid('Raised fin cap',span(top-cap,top,37),0,1,'blue','vstab',nf=43)
    else:
        fin.solid('Tip',[top-cap,top],lip+.001,1,'blue','vstab')
    if MD:
        # Keep the hinge recess clear at full deflection. The edge trim
        # follows each face of the fixed fin, outside the rudder sweep.
        for side in (-1,1):
            strip('Rear spar edging',[[fin.point(z,r,side,side*.003) for r in (.661,.668)]
                 for z in span(base+.54,top-cap-.01,26)],'trim','vstab')
    fin.hinged('rudder',base+.599,top-(cap+.1 if DETAILED else 1.038),.692,rad(26),'rudder','vstab','control',(0,1,0))
    if DETAILED:
        for side in (-1,1):
            flashes={'md81':((0,.065,'gold'),(.132,.065,'ice'),(.264,.065,'ice')),
                     'md83':((0,.052,'gold'),(.108,.196,'ice'),(.346,.032,'gold')),
                     'md87':((0,.078,'ice'),(.115,.053,'gold')),
                     'md90':((0,.114,'ice'),(.157,.053,'gold'),(.258,.045,'ice'))}
            for dz,height,col in flashes.get(ID,((0,.051,'gold'),(.105,.153,'ice'))):
                def flash(u,v):
                    z=base+2.21+dz+v+u*.53
                    chord=fin.te(z)-fin.le(z)
                    return P(fin.le(z)+chord*u,side*(chord*d.naca(u,.104-.024*t(z))+.008),z)
                strip('Fin flash',[[flash(u,v) for v in (0,height)]for u in span(.041,.613,47)],col,'vstab')
    z=top-.489
    # ACAP 2.3, H. Ground height at the outboard tailplane.
    outboard=dict(dc91=7.50,dc92=7.45,dc9=7.50,dc94=7.65,dc95=7.75)
    if SHORT or IAE:
        # Taller cap above the horizontal stabilizer, aft fin extension.
        z=top-.737
    slope=(z-outboard[ID])/A.tail if DC else (z-8.303)/A.tail if MD else .014
    for f,tag in air.SIDES:
        tip=A.tail
        h=d.Surface(lambda y:u+.274+.65*y,lambda y:v+.229+.167*y,
            lambda y:z-slope*y,lambda y:.106-.005*y,(0,1,0),d.UP,f)
        k='trim_'+tag
        d.joint(k,h.point(.39,.31),(0,1,0),rad(3.249),'trim','hstab')
        rod('Trim spindle',P(u+1.356,f*.046,z),P(u+1.356,f*.637,z),.104,'trim','vstab')
        if DETAILED:
            rod('Trim bearing',P(u+1.356,f*.283,z),P(u+1.356,f*.451,z),.152,'steel','vstab',None,32)
            h.solid('Root trailing cuff',[.474,.523],.659,1,'white','hstab',k,nf=13)
        h.solid('Horizontal stabilizer '+tag,span(.474,tip,16) if DETAILED else [.474,tip],0,.658 if DETAILED else .633,'white','hstab',k,nf=21)
        h.hinged('elevator_'+tag,.557,tip-.076,.685,rad(22),'elevators','hstab','control',d.DOWN,parent=k)
        h.solid('Tip closure',[tip-.051,tip],.659 if DETAILED else .633,1,'white','hstab',k)
    d.revolve('Stabilizer bullet',P(L-4.846,0,z),[(0,.041),(.539,.277),(1.472,.359),
        (2.337,.39),(3.635,.247),(4.77,.076),(4.846,.019)],'white','vstab')
    foil('Dorsal strake',[(P(x-.87,0,4.385+D),2.174),(P(x+.606,0,5.094+D),1.241)],
         (-1,0,0),(0,1,0),'blue','vstab',tc=.063)

HULL=hull()
def build():
    with setup(L,HULL,NOSE,MAIN,A.nose,M,A.track,R,.296,1.649+D,kit.roof_h,False):
        shell()
        if DETAILED:d.wheel=detail.wheel
        chassis()
        if DETAILED:
            detail.oleos(kit,True)
            x=M-3.25
            z=bd.ring(x)[2]
            rod('Beacon base',P(x,0,z-.015),P(x,0,z+.036),.085,'trim','fuselage',None,24)
            oval('Beacon lens',P(x,0,z+.047),(.069,.069,.044),'red','fuselage')
            if LONG or MD:
                ax=Vector(d.RIG['wheel_nose']['pivot'])
                for f,tag in air.SIDES:
                    strip('Spray deflector',[[ax+Vector((x,f*y,h)) for y in (.045,.325)]
                          for x,h in ((-.258,.241),(-.343,.079),(-.351,-.048))],'trim','gear','steer_nose')
                    rod('Spray stay',ax+Vector((0,.038*f,.169)),ax+Vector((-.267,.091*f,.228)),
                        .015,'steel','gear','steer_nose')
        for f,tag in air.SIDES:
            air.wing(f,tag,Wing())
            engine(f,tag)
        empennage()
        anchors=dict(windshield=P(1.872,.867,3.473+D),cockpit=P(2.81,1.261,3.352+D),
             fuselage=P(7.842,1.676,2.628+D),wing=P(M,7.786,2.096),wingtip=P(A.wing[2],A.span/2-.159,2.162+D),
             engine=P(A.intake+.376,A.offset,A.hub+.389),gear=P(M,A.track/2,R),hstab=P(L-1.616,4.704,A.top-.49),
             vstab=P(L-5.011,0,A.top-1.86))
    save(ID,A.title,anchors,2,6.32,R,revision=5 if MD else 4 if DETAILED else 1,extra=dict(stairs=('機尾登機梯','Ventral airstair','後部エアステア'),cargo_mid=('中段貨艙門','Mid cargo door','中央貨物扉'),
        reverse=('平移式反推套筒','Translating sleeves','スライド式逆推力装置') if IAE else ('蚌殼式反推門','Bucket reversers','バケット式逆推力装置')))
if __name__=='__main__':build()
