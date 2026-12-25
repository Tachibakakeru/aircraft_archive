"""Dash 8-402. Bombardier airport planning manual, fig. 2-2 through 2-4,
2-20 through 2-25 and footprint fig. 7-1. Standard tires, passenger doors."""
from classic_transport import *
from build_b707 import rounded
import antonov_power as pw
L=32.83
N=1.849
M=N+13.99
Y=4.40
A=M-.636
B=M+3.136
NOSE=(.452,2.241,.387)
HULL=[(0,.022,1.215,.028),(.099,.274,1.249,.167),(.34,.546,1.323,.293),
    (.878,.819,1.453,.492),(1.408,.998,1.613,.699),(1.897,1.115,1.795,.915),
    (2.565,1.233,1.985,1.143),(3.704,1.309,2.097,1.261),(5.024,1.345,2.131,1.297),
    (19.517,1.345,2.276,1.297),(22.463,1.343,2.31,1.295),(24.447,1.309,2.356,1.23),
    (25.432,1.218,2.444,1.081),(27.376,.992,2.654,.837),(29.607,.657,2.846,.568),
    (30.472,.359,2.975,.342),(31.04,.127,3.025,.153)]
def airstair(x0,x1,z0,z1):
    k='airstair'
    pv=P(x0,1.122,1.374)
    angle=rad(137)
    joint(k,pv,(1,0,0),-angle,'cabin_doors','fuselage')
    for s in (x0,x1):
        strip('Jamb',[[bd.wall(s,z,1),P(s,.428,z)] for z in span(z0,z1,29)],'steel','fuselage')
    strip('Door surround',[[bd.wall(s,z0,1),P(s,.428,z0),P(s,.428,z1),bd.wall(s,z1,1)] for s in span(x0,x1,12)],
        'sand','fuselage')
    for j,mat in enumerate(('graphite','white')):
        strip('Airstair shell',[[bd.wall(s,z,1,h) for h,g in ((.011*j,1),(-.036+.032*j,-1))
            for z in span(z0+.025+j*.018,z1-.024-j*.021,36)[::g]]
            for s in span(x0+.017+j*.019,x1-.017-j*.019,14)],mat,'fuselage',k,True,True)
    for i,z in enumerate(span(1.591,2.833,6)):
        t='step_'+str(i)
        joint(t,P(x0,.858,z),(1,0,0),angle-pi/2,'cabin_doors','fuselage',k,
             motion=[(0,0),(.433,0),(.91,1),(1,1)])
        strip('Stair tread',[[P(s,.858+y,z+u) for y,u in [(-.013,-.091),(-.013,.091),(.013,.091),(.013,-.091)]]
            for s in (x0+.117,x1-.117)],'trim','fuselage',t,True,True)
        rod('Safety stripe',P(x0+.114,.842,z+.082),P(x1-.114,.842,z+.082),.011,'gold','fuselage',t)
    for i,s in enumerate((x0+.086,x1-.086)):
        rod('Stringer',P(s,.858,1.492),P(s,.858,2.936),.029,'steel','fuselage',k)
        for z in (1.744,2.691):
            rod('Tread bracket',P(s,.858,z),bd.wall(s,z,1,-.013),.023,'trim','fuselage',k)
        for n,z in enumerate((2.272,2.873)):
            a=f'arm_{i}_{n}'
            c0=P(s,.761,z)
            joint(a,c0,(1,0,0),angle-pi,'cabin_doors','fuselage',k)
            rod('Arm',c0,c0+Vector((0,0,-.571)),.017,'steel','fuselage',a)
            if n==0:
                key=f'handrail_{i}'
                joint(key,P(s,.761,z-.571),(1,0,0),pi-angle,'cabin_doors','fuselage',a)
                sx=s+(.039 if i else -.039)
                rod('Handrail',P(sx,.761,z-.63),P(sx,.761,z+.082),.018,'graphite','fuselage',key)
            rod('Handrail elbow',P(s-.035,.761,z-.571),P(s+.035,.761,z-.571),.013,'silver','fuselage',a)

def doors(name,a,b,lo,hi,f,tag,ex,ang):
    if name=='entry':return airstair(a,b,lo,hi)
    if name=='cargo_aft':return bd.door(name,a,b,lo,hi,f,tag,False,128)
    # Short link swings forward and out, opposite crank keeps door parallel.
    bd.door(name,a,b,lo,hi,f,tag,False,0)
    if name=='bag':
        for id in ('bag_R','bag_R_arm'):d.RIG[id]['channel']='cargo_fwd'

def barrel():
    for f,tag in air.SIDES:
        ds=[('aft',21.487,22.273,1.49,3.149)]
        if f==1:ds+=[('entry',4.569,5.331,1.392,2.972),('cargo_aft',22.996,24.391,1.512,3.178)]
        else:ds.append(('bag',4.584,5.376,1.442,2.945))
        pressure(f,tag,31.04,ds,[(*NOSE,2.222)],door=doors)
        air.windows(f,(2.282,.418,[(1.801,2.272),(2.273,2.572),(2.806,2.947)]))
        pitot(f,.887,1.627)
        for a,b,n in [(5.994,10.743,10),(11.98,15.035,7),(15.966,20.954,10)]:
            for x in span(a,b,n-1):window(x,2.321+.0112*x,f,.128,.167)
        seams(6.574,1.412,.239,1.337,f)
        foil('Strake',[(P(17.74,f*.738,1.231),3.662),(P(17.831,f*.833,.937),3.127)],
            (-1,0,0),(0,1,0),'white','fuselage',tc=.019)
        for i,col in enumerate(('blue','gold')):
            patch('Aft stripe',lambda x,t,h:bd.section(x,2.23-.294*(x-25)+t,f,h),25.166,30.726,
                i*.522,.498+i*.143,col,'fuselage',off=.012,ns=37,nt=6)
    c.loft('Wing centre fairing',[(bd.X(x),r,z,h) for x,r,z,h in c.sampled([(11.856,.201,3.301,.158),
        (12.813,.957,3.406,.273),(13.663,1.272,3.392,.365),(15.994,1.229,3.462,.325),
        (17.124,.847,3.468,.219),(18.319,.337,3.387,.149)],.108)],d.M['white'],'fuselage',sides=66)

def nose_gear():
    class Kit:
        nose_pair=(.1905,.1651)
        bar_scale=.587
        nose_hinge=1.239
    air.rolling_gear('nose',0,Kit())
    for f,tag in air.SIDES:
        for i,(a,b) in enumerate(((.463,1.457),(1.47,2.227))):
            k='nose_door_'+tag+str(i)
            panels.bay_panel(k,a,b,.009,.374,f,lambda s,y:bd.depth(s,y)-.006,-f*90,hinge_outside=True)
            hinge_offset(k,-.041 if not i else -.038)
            if i==0:d.RIG[k]['motion']=[(0,0),(.14,1),(.83,1),(1,0)]

def main_gear(f,tag):
    k='gear_'+tag
    wk='wheel_'+tag
    y=Y*f
    center=P(M,y,.4064)
    pv=P(M+.13,y,2.823)
    joint(k,pv,(0,1,0),rad(92),'gear','gear',motion=d.GEAR_TRAVEL)
    rod('Shock strut',pv,pv.lerp(center,.649),.105,'trim','gear',k)
    rod('Piston',pv.lerp(center,.61),center,.069,'steel','gear',k)
    rod('Axle',center-Vector((0,.273,0)),center+Vector((0,.273,0)),.061,'steel','gear',k)
    joint(wk,center,(0,1,0),tau,'wheels','gear',k)
    for g in (-1,1):
        yy=y+g*.2667
        d.wheel(tag,P(M,yy,.4064),wk,.4064,.22352)
        rod('Hub trim',P(M,yy+g*.104,.4064),P(M,yy+g*.122,.4064),.112,'silver','gear',wk)
        rod('Side stay',pv+Vector((0,g*.366,-.052)),pv.lerp(center,.423),.046,'silver','gear',k)
        tube('Scissor',[pv.lerp(center,.601),pv.lerp(center,.728)+Vector((-.214,0,0)),pv.lerp(center,.869)],.033,'trim','gear',k)
        lift=lambda x,h:2.061+.115*h*h+.024*(x-A)
        for i,(a,b) in enumerate(((A+.014,M+.453),(M+.469,B-.014))):
            key='pod_door_'+tag+str(g)+'_'+str(i)
            joint(key,P(a,y+g*.46,lift(a,.46)-.034),(1,0,-.024),g*rad(89),'gear','gear',
                  motion=[(0,0),(.125,1),(.834,1),(1,0)] if i else d.FOLDING_DOOR_TRAVEL)
            strip('Main gear door',[[P(x,y+g*h,lift(x,h)+dz) for dz,o in [(0,1),(.023,-1)]
                 for h in span(.006,.463,14)[::o]] for x in span(a,b,12)],'white','gear',key,True,True)

def power(f,tag):
    y=Y*f
    x=11.22
    z=3.17
    d.M['gasket']=d.M['ink']
    pw.rotor(tag,x,y,z,True,True)
    def q(x0,t,r,h):
        return P(x0,y+r*math.copysign(abs(cos(t))**.798,cos(t)),z+h*sin(t))
    def ring(s,w,h,n=54):
        return [q(s,t,w,h) for t in span(0,tau,n)[:-1]]
    strip('Gearbox lip',[ring(u,w,h) for u,w,h in [(11.532,.322,.321),(11.678,.448,.413),(11.972,.533,.441)]],
        'white','engine',None,True,True)
    d.revolve('PW150 core',P(11.822,y,z),[(0,.123),(.424,.30),(1.329,.323),(1.79,.159)],'trim','engine')
    for i in range(5):
        d.revolve('Pipe',P(12.126+i*.218,y,z),[(0,.314),(.028,.344),(.047,.344),(.075,.312)],'silver','engine')
    for g in (-1,1):
        k='cowl_'+tag+str(g)
        joint(k,P(12,y+g*.256,z+.501),(1,0,0),rad(g*46),'fan_cowl','engine')
        strip('Service cowl',[[q(s,t if g>0 else pi-t,.541+.042*u-h,.456+.079*u-h)
            for h,sign in [(0,1),(.012,-1)] for t in span(-.576,1.186,25)[::sign]]
            for u in span(0,1,21) for s in [11.986+u*1.347]],'white','engine',k,True,True)
        rod('Accessory line',P(12.206,y+g*.316,3.036),P(13.355,y+g*.37,3.207),.034,'gold','engine')
    strip('Fixed upper cover',[[q(11.98+1.492*u,t,.541+.042*u,.456+.079*u)
        for t in span(1.201,pi-1.201,14)] for u in span(0,1,24)],'white','engine')
    strip('Accessory collar',[[q(s,t,.583,.535) for t in span(0,tau,52)[:-1]]
          for s in (13.341,13.496)],'white','engine',None,True)
    for g in (-1,1):
        strip('Lower nacelle chin',[[q(11.98+1.36*u,t if g==1 else pi-t,
               .54+.042*u,.455+.08*u) for t in span(-pi/2,-.588,22)] for u in span(0,1,13)],'white','engine')
    # Inlet below the gearbox and fixed lower lip.
    strip('Oil cooler',[[P(s,y+w*cos(t),h+r*sin(t)) for t in span(0,tau,44)[:-1]] for s,w,h,r in
          [(11.88,.336,2.589,.187),(11.688,.357,2.601,.201),(11.638,.386,2.598,.23),
           (11.746,.412,2.581,.276),(12.817,.456,2.568,.316),(13.542,.483,2.549,.321)]],
           'white','engine',None,True)
    oval('Intake',P(11.832,y,2.594),(.032,.346,.212),'ink','engine')
    def pod(s,t,w,bot,top):
        a=math.copysign(abs(cos(t))**.658,cos(t))
        b=math.copysign(abs(sin(t))**(.264 if sin(t)<0 else .737),sin(t))
        return P(s,y+w*a,(top+bot+b*(top-bot))/2)
    def low(x):return 2.061+.024*(x-A)
    for st in [[(13.49,.583,2.226,3.694),(14.126,.624,2.156,3.872),(14.731,.658,2.091,4.041),(A,.656,low(A),4.026)],
              [(B,.622,low(B),3.536),(19.251,.512,2.187,3.254),(19.782,.303,2.331,2.919),
               (20.011,.18,2.365,2.752)]]:
        strip('PW150 nacelle',[[pod(s,t,w,bot,top) for t in span(0,tau,64)[:-1]]
                for s,w,bot,top in c.sampled(st,.066)],'white','engine',None,True,True)
    for g in (-1,1):
        def arc(s):
            w=.656-.034*(s-A)/(B-A)
            t0=-math.acos((.476/w)**(1/.658))
            return [P(s,y+.476*g,low(s)+.026)]+[pod(s,t if g==1 else pi-t,w,low(s),
                  4.026-.49*(s-A)/(B-A)) for t in span(t0,pi/2,29)]
        strip('Aft nacelle',[arc(s) for s in span(A,B,41)],'white','engine')
        strip('Gear bay sidewall',[[P(s,y+g*.476,low(s)+.026),P(s,y+g*.476,3.337),P(s,y,3.337)]
            for s in span(A,B,7)],'bay','gear')
    d.revolve('Jet pipe',P(19.915,y,2.557),[(0,.186),(.219,.17),(.232,.147),(.095,.137),(.088,.001)],'trim','engine')
    main_gear(f,tag)

def tracks(wing,y,flap,hinge):
    p=wing.point(y,hinge,-1)-Vector((0,0,.139))
    d.revolve('Fixed flap track fairing',p,[(-.809,.012),(-.619,.074),(-.295,.12),(-.136,.098)],
        'white','wing',sides=32,caps=True)
    rod('Flap carriage rail',p+Vector((.185,0,0)),p+Vector((-.321,0,-.119)),.032,'steel','wing')
    ob=d.revolve('Moving flap track fairing tail',p,[(-.083,.098),(.121,.111),(.344,.085),(.682,.009)],
        'white','wing',flap['joint'],sides=32,caps=True)
    ob['slide']=tuple(flap['slide'])

class Wing:
    stroke=(-.272,0,-.123)
    def geometry(self):
        le=lambda y:13.081+.08*y
        te=lambda y:16.843-.056*y-.057*max(0,y-5.266)
        h=lambda y:3.411+.04367*y
        tc=lambda y:.158-.00321*y
        self.spans=[(5.266,7.429),(7.529,9.971)]
        return le,te,h,tc,1.521,5.266,13.969,None,[],[(1.522,3.647,.754,(2.633,)),
                  (5.262,10.014,.749,(6.296,7.979,9.628))],[(10.123,13.909)]
    def cut(self,ob):pass
    def finish(self,w,f,tag):
        w.solid('Upper nacelle saddle',[3.673,5.228],.701,.974,'white','wing')
        rounded(w,f,13.969,14.21,.325,.344)

def tail_unit():
    fin=d.Surface(lambda z:26.605+.565*(z-3.19),lambda z:30.218+.428*(z-3.19),
                  lambda z:0,lambda z:.127-.0052*(z-3.19),d.UP,(0,1,0))
    fin.solid('Fin',span(3.183,8.34,27),0,.644,'navy','vstab',nf=21)
    fin.solid('Pedestal',[3.198,3.794],.644,1,'white','vstab')
    fin.solid('Top cap',[7.548,8.34],.644,1,'navy','vstab')
    fin.hinged('rudder',3.861,7.417,.681,rad(23),'rudder','vstab','control',(0,1,0))
    foil('Fillet',[(P(24.57,0,3.469),4.837),(P(27.431,0,4.155),1.28)],(-1,0,0),(0,1,0),'navy','vstab',tc=.048)
    d.revolve('Upper fairing',P(29.07,0,8.022),[(0,.014),(.439,.178),(1.054,.244),
        (2.515,.194),(3.58,.082),(3.76,.011)],'white','vstab')
    for f,tag in air.SIDES:
        h=d.Surface(lambda y:29.88+.048*y,lambda y:32.046-.026*y,lambda y:7.989+.009*y,
              lambda y:.116-.0038*y,(0,1,0),d.UP,f)
        h.solid('Stabilizer',[.17,4.635],0,.642,'white','hstab',nf=22)
        # Fixed incidence on the Q400. Model the neutral bias produced
        # by the feel/trim units on the same axis as the powered elevator.
        key='trim_'+tag
        a,b=h.point(.321,.683),h.point(4.585,.683)
        joint(key,a,b-a,rad(5),'trim','hstab',probe=h.point(2,1),want=d.UP)
        rod('Trim torque link',a.lerp(b,.07),a.lerp(b,.13),.019,'steel','hstab',key)
        h.hinged('elevator_'+tag,.321,4.585,.683,rad(20),'elevators','hstab','control',d.DOWN,parent=key)
        h.solid('Tip cap',[4.592,4.635],.643,1,'white','hstab')
        oval('Tail navigation lamp',P(31.288,f*4.62,8.039),(.134,.015,.038),'red' if f>0 else 'green','hstab')

def build():
    with setup(L,HULL,NOSE,(A,B,0),N,M,Y*2,.4064,.2794,2.823,3.34,False):
        barrel()
        nose_gear()
        tail_unit()
        for f,tag in air.SIDES:
            with settings((panels,dict(flap_fairing=tracks))):
                air.wing(f,tag,Wing())
            power(f,tag)
        anchors=dict(windshield=P(2.024,.629,2.523),cockpit=P(2.652,1.071,2.512),
             fuselage=P(8.221,1.323,2.202),gear=P(M,Y,.416),engine=P(11.866,Y,3.477),
             wing=P(14.59,8.09,3.91),wingtip=P(14.764,14.067,4.019),vstab=P(29.121,0,5.594),hstab=P(30.951,3.181,8.117))
    save('q400','DHC-8-402 / PW150A / R408',anchors,2,6.43,.4064,revision=3,
        extra=dict(trim=('升降舵配平','Elevator trim','昇降舵トリム'),pitch=('槳葉變距','Propeller pitch','プロペラピッチ'),reverse=('地面反槳','Reverse pitch','リバースピッチ'),
           cargo_fwd=('前行李艙門','Front baggage door','前部手荷物扉'),cargo_aft=('後行李艙門','Aft baggage door','後部手荷物扉'),
           cabin_doors=('前登機梯與後艙門','Airstair and rear doors','前部タラップと後部ドア'),
           fan_cowl=('引擎檢修罩','Engine access panels','エンジン点検扉')),
           mainRpm=1020,propellerBlades=6,betaProp=True,takeoffFlaps=15/35)
if __name__=='__main__':build()
