"""DC-9-32, MD-82 and 717-200. McDonnell Douglas and Boeing ACAP
general arrangement, apron clearances and door envelope sheets.
The common Douglas nose, wing box family and station plugs are intentional."""
from classic_transport import *
import sys
from dataclasses import dataclass
from classic_fans import front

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
ID=sys.argv[-1]
A=VARIANTS[ID]
MD=ID=='md80'
B=ID=='b717'
L=A.length
M=A.nose+A.base
D=A.floor-2.254
def hull():
    # Same load-bearing front pressure section, distinct afterbodies.
    z=2.789+D
    rows=[(0,.026,2.17+D,.031),(.11,.362,2.191+D,.294),(.424,.713,2.256+D,.507),
          (1.082,1.097,2.387+D,.762),(1.617,1.286,2.442+D,.938),(2.373,1.455,2.594+D,1.274),
          (3.698,1.628,2.761+D,1.703),(5.58,1.676,z,1.812),(A.intake-1.831,1.676,z,1.812)]
    for t,r,q,h in ([(14.153,1.671,2.812,1.781),(11.066,1.58,2.864,1.698),(9.45,1.411,3.011,1.554),
            (7.512,1.167,3.14,1.39),(5.66,.783,3.311,1.146),(3.621,.197,3.583,.774),
            (3.387,.082,3.596,.654)] if MD else
           [(13.622,1.667,2.819,1.789),(10.613,1.614,2.879,1.712),(8.513,1.43,2.998,1.561),
            (6.422,1.085,3.261,1.311),(4.841,.693,3.582,.955),(3.605,.287,3.828,.661),
            (3.529,.203,3.854,.634)] if B else
           [(12.011,1.656,2.81,1.774),(9.417,1.581,2.891,1.678),(7.909,1.415,3.019,1.494),
            (5.778,1.062,3.375,1.063),(4.038,.54,3.632,.565),(3.76,.349,3.653,.405),(3.412,.039,3.631,.062)]):
        rows.append((L-t,r,q+D,h))
    return rows

class Wing:
    stroke=(-.385,0,-.039) if not MD else (-.468,0,-.048)
    def geometry(self):
        x0,x1,x2=A.wing
        tip=A.span/2-.438
        kink=4.83 if MD else 4.345
        le=lambda y:x0+.547*y
        te=lambda y:x1+.093*y+.138*max(0,y-kink)
        h=lambda y:1.536+D+.044*y
        tc=lambda y:.143-.00349*y
        e=11.631 if MD else 9.971
        self.spans=[(3.346,kink-.064),(kink+.054,(kink+e)/2-.058),((kink+e)/2+.052,e-.011)]
        q=span(1.962,tip-.074,5)
        slats=[(u+.025,v-.025) for u,v in zip(q,q[1:])]
        flaps=[(3.334,kink-.052,.783,()),(kink+.056,e,.781,())]
        return le,te,h,tc,3.334,kink,tip,None,slats,flaps,[(e+.125,tip-.091)]
    def cut(self,ob):
        panels.open_wheel_bay(ob,*MAIN,kit.crown+.046)
        panels.open_wheel_bay(ob,*MAIN[:2],1.776,kit.roof_h)
    def finish(self,w,f,tag):
        tip=A.span/2-.438
        rows=[]
        for t in span(0,1,22):
            y=tip+.438*sin(t*pi/2)
            x=w.le(tip)+.541*t
            length=(w.te(tip)-w.le(tip))*(1-.632*t*t)
            rows.append([P(x+r*length,f*y,w.height(y)+u*max(.001,d.naca(r,.092)*length))
                       for u in (1,-1) for r in span(0,1,18)[::u]])
        strip('Sculpted wingtip',rows,'white','wingtip',None,True,True)
        oval('Position light',rows[12][3],(.1,.039,.035),'red' if f>0 else 'green','wingtip')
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
    crown=1.956+D
    roof_h=2.39+D
    partition=(.178,1.564,A.track/2-.129)
    def underside(self,y):return .912+D+.069*min(y,1.56)**2+.218*max(0,y-1.56)
    def roof(self,y):return max(self.crown,self.roof_h-.023-5*max(0,y-1.448))
kit=Gear()
NOSE=(.541,2.791,.551)
MAIN=(M-.64,M+.64,kit.outer)
R=.508 if MD else .466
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
        wk='wheel_'+tag
        d.joint(wk,ax,(0,1,0),tau,'wheels','gear',parent=key)
        for g in (-1,1):
            pt=ax+Vector((0,g*.315,0))
            d.wheel(tag,pt,wk,R,.291)
            rod('Bearing',pt+Vector((0,g*.145,0)),pt+Vector((0,g*.164,0)),.099,'trim','gear',wk)
        low=lambda s,t:.89+D+.084*min(t,1.58)**2+.187*max(0,t-1.58)
        high=lambda t:kit.roof_h-.04-.483*min(1,max(0,(t-1.519)/.205))
        xs=span(0,outer,80)
        for x in a,b:
            strip('Jamb',[[P(x,f*t,low(x,t)),P(x,f*t,high(t))] for t in xs],'white','gear')
        strip('Roof',[[P(x,f*t,high(t)) for t in xs] for x in (a,b)],'white','gear')
        strip('Keel',[[P(x,f*t,low(x,t)) for t in (0,.282)] for x in (a,b)],'white','gear')
        strip('Well lip',[[P(x,f*outer,z) for z in (low(x,outer)-.214,high(outer))] for x in (a,b)],'white','gear')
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
        for s in (M-.145,M+.115):
            rod('Cover stay',leaf(s,2.047,.02),pv.lerp(ax,.247),.016,'trim','gear',key)

def engine(f,tag):
    center=P(A.intake,f*A.offset,A.hub)
    rr=A.radius
    x=A.intake
    loc,rev,shell=front(center,tag,24 if B else 34 if MD else 33,A.fan,A.fan+.048,rr,rr*.991,1.684,'white',False)
    # The pylons meet the engine core aft of the opening fan panels.
    end=5.825 if B else 6.623 if MD else 5.536
    thin=rr*(.671 if B else .733)
    ramp=end-(1.131 if B else 1.086)
    rev('Tapered tailpipe',[(1.696,.99*rr),(2.376,.982*rr),(3.249,.937*rr),(ramp-.308,thin*1.071),
        (ramp-.064,thin),(ramp-.042,thin*.84),(ramp-.462,thin*.799),(ramp-.673,.023)],'white')
    rev('Exhaust liner',[(ramp-.61,.001),(ramp-.48,thin*.762),(ramp-.019,thin*.898),(ramp-.014,thin*.854)],'ink')
    rev('Exhaust bullet',[(ramp-.557,thin*.527),(ramp-.19,thin*.395),(ramp-.032,.022)],'trim')
    for s in [1.73,2.393]:
        rad0=rr*(.993 if s<2 else .984)
        rev('Panel join',[(s,rad0),(s+.017,rad0)],'trim')
    foil('Rear pylon',[(loc(2.297,-f*(A.offset-.89),-.234),3.903),
         (loc(2.538,-f*(A.offset-1.79),-.091),2.996),(loc(2.786,-f*rr*.691,0),2.598)],
          (-1,0,0),d.UP,'white','engine',tc=.088)
    # Inboard cowl is split along a high longitudinal pin.
    d.RIG['fan_cowl_'+tag+str(-f)]['angle']=rad(-f*7)
    for sign in (-1,1):
        k='bucket_'+tag+str(sign)
        pivot=loc(end-.011,0,sign*.033)
        d.joint(k,pivot,(0,1,0),rad(-sign*79),'reverse','engine')
        prof=[(ramp+.018,thin),(ramp+.149,thin*.994),(end-.152,thin*.819),(end,thin*.799)]
        mid=90*(1-sign)
        shell('Reverser bucket',prof,mid-85.2,mid+85.2,'steel',k)
        for g in (-1,1):
            rod('Bucket hinge',loc(ramp-.161,g*thin*.995,0),loc(end-.251,g*thin*.904,0),
                .026,'trim','engine')
from classic_stairs import stairs
STAIR=(31.05,34.427,.512,3.151) if MD else (24.71,27.99,.512,3.151)
def shell():
    if not B:stairs(STAIR,10)
    # All three cargo arrangements are loaded on the port side.
    fairing([(M-4.823,1.119,1.586+D,.092),(M-3.861,1.543,1.574+D,.417),
        (M-1.829,1.862,1.54+D,.592),(M+1.483,1.881,1.564+D,.592),(M+3.16,1.488,1.684+D,.342),
        (M+3.808,1.135,1.713+D,.059)])
    a=A.floor
    for f,tag in air.SIDES:
        doors=[('fore',3.929,4.79,a,a+1.879 if f==1 else a+1.505)]
        if MD and f==1:doors.append(('aft',28.494,29.167,a,a+1.512))
        if f>0:
            for i,s in enumerate(A.hold):
                name='cargo_fwd' if i==0 else 'cargo_aft' if s==A.hold[-1] else 'cargo_mid'
                half=.457 if name=='cargo_aft' and not MD else .6731
                z=max(bd.ring(s+delta)[1] for delta in (-half,0,half))
                doors.append((name,s-half,s+half,z+.091,z+(.866 if ID=='dc9' else .811)))
        pressure(f,tag,HULL[-1][0],doors,[(*NOSE,2.634+D),(*MAIN[:2],0,kit.roof_h)]+([] if B else [STAIR]),-48)
        air.windows(f,(3.199+D,.53,[(1.925,2.432),(2.663,2.912),(3.399,3.468)]))
        pane('Brow window',lambda x,z,h:bd.wall(x,z+D,f,h),[(2.472,3.799),(2.976,3.791),(2.955,4.088),(2.724,4.016)],
              'cockpit',radius=.242)
        pitot(f,.941,2.281+D)
        for x in A.exits:seams(x,a+.396,.283,1.015,f)
        limit=28.21 if MD else A.intake-.563
        for x in span(5.447,A.exits[0]-.689,32 if MD else 22 if B else 20)+list(A.exits)+span(
                A.exits[1]+.691,limit,11 if MD else 10):
            window(x,a+1.072,f,.132,.185)
        if MD:
            for x in (29.686,30.146):window(x,a+1.093,f,.119,.178)
        for j,col in enumerate(('blue','gold')):
            patch('Tail ribbon',lambda x,t,h:bd.section(x,2.306-(x-A.intake)*.116+t,f,h),
                A.intake+1.303,L-3.941,j*.336,.332+j*.099,col,'fuselage',off=.019,ns=64,nt=6)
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
    fin=d.Surface(lambda z:x+(u-x)*t(z),lambda z:L-4.113+2.793*t(z),lambda z:0,
        lambda z:.104-.024*t(z),d.UP,(0,1,0))
    fin.solid('Swept fin',span(base,top,19),0,.651,'blue','vstab',nf=21)
    fin.solid('Root',[base,base+.47],.652,1,'white','vstab')
    fin.solid('Tip',[top-.75,top],.652,1,'blue','vstab')
    fin.hinged('rudder',base+.599,top-1.038,.692,rad(26),'rudder','vstab','control',(0,1,0))
    z=top-.489
    for f,tag in air.SIDES:
        tip=A.tail
        h=d.Surface(lambda y:u+.274+.65*y,lambda y:v+.229+.167*y,
            lambda y:z-.014*y,lambda y:.106-.005*y,(0,1,0),d.UP,f)
        k='trim_'+tag
        d.joint(k,h.point(.39,.31),(0,1,0),rad(3.249),'trim','hstab')
        rod('Trim spindle',P(u+1.356,f*.046,z),P(u+1.356,f*.637,z),.104,'trim','vstab')
        h.solid('Horizontal stabilizer '+tag,[.474,tip],0,.633,'white','hstab',k,nf=21)
        h.hinged('elevator_'+tag,.557,tip-.076,.685,rad(22),'elevators','hstab','control',d.DOWN,parent=k)
        h.solid('Tip closure',[tip-.051,tip],.633,1,'white','hstab',k)
    d.revolve('Stabilizer bullet',P(L-4.846,0,z),[(0,.041),(.539,.277),(1.472,.359),
        (2.337,.39),(3.635,.247),(4.77,.076),(4.846,.019)],'white','vstab')
    foil('Dorsal strake',[(P(x-.87,0,4.385+D),2.174),(P(x+.606,0,5.094+D),1.241)],
         (-1,0,0),(0,1,0),'blue','vstab',tc=.063)

HULL=hull()
def build():
    with setup(L,HULL,NOSE,MAIN,A.nose,M,A.track,R,.296,1.649+D,kit.roof_h,False):
        shell()
        chassis()
        for f,tag in air.SIDES:
            air.wing(f,tag,Wing())
            engine(f,tag)
        empennage()
        anchors=dict(windshield=P(1.872,.867,3.473+D),cockpit=P(2.81,1.261,3.352+D),
             fuselage=P(7.842,1.676,2.628+D),wing=P(M,7.786,2.096),wingtip=P(A.wing[2],A.span/2-.159,2.162+D),
             engine=P(A.intake+.376,A.offset,A.hub+.389),gear=P(M,A.track/2,R),hstab=P(L-1.616,4.704,A.top-.49),
             vstab=P(L-5.011,0,A.top-1.86))
    save(ID,A.title,anchors,2,6.32,R,extra=dict(stairs=('機尾登機梯','Ventral airstair','後部エアステア'),cargo_mid=('中段貨艙門','Mid cargo door','中央貨物扉'),
        reverse=('蚌殼式反推門','Bucket reversers','バケット式逆推力装置')))
if __name__=='__main__':build()
