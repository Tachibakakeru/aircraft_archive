"""DC-10 Series 10 and 40. SI stations, passenger variant with lower galley.
The common pressure vessel, gear and controls live in build_dc10_md11.
"""
from classic_transport import *
from classic_fans import front
import boeing_classic as skin

def setup_finish(pw):
    colors={'keyline':(.044,.071,.114),'coral':(.86,.078,.048),
            'belt':(.066,.131,.245) if pw else (.055,.177,.341),
            'blue':(.731,.055,.057) if pw else (.539,.612,.689),
            'silvercoat':(.556,.634,.688) if pw else (.77,.828,.887),
            'dark':(.037,.051,.066),'redline':(.65,.048,.044)}
    for key,rgb in colors.items():d.M[key]=c.material('Douglas '+key,rgb)
    d.M['alloyskin']=c.material('Douglas aluminium',(.674,.733,.788),.48)
    d.M['mask']=d.M['trim']
    d.wheel=wheel

def rudder(fin,j,a,b,pw):
    # Both panels have a second hinge aft of the first. Angles here are
    # illustrative. The second segment inherits the sweep of its carrier.
    base='rudder_'+str(j)
    for name,start,stop,throw,parent in [(base,.665,.824,19,None),(base+'_aft',.838,1,11,base)]:
        p=fin.point(a,start)
        joint(name,p,fin.point(b,start)-p,rad(throw),'rudder','vstab',parent,
              probe=fin.point((a+b)*.5,stop),want=(0,1,0))
        fin.solid(name,span(a,b,10),start,stop,'blue' if pw else 'control','vstab',name,nf=13)
    # Hinge access covers move with the forward leaf.
    for t in (.165,.51,.845):
        z=a+t*(b-a)
        for f in (-1,1):
            strip('Rudder hinge cover',[[fin.point(h,u,f,f*.006) for u in span(.765,.816,6)]
                  for h in (z-.035,z+.035)],'redline' if pw else 'steel','vstab',base)

def elevators(stab,tag,tip,key):
    for label,a,b in [('',1.986,6.245),('_outer',6.293,tip-.073)]:
        name='elevator_'+tag+label
        p=stab.point(a,.689)
        joint(name,p,stab.point(b,.689)-p,rad(22),'elevators','hstab',key,
              probe=stab.point((a+b)*.5,1),want=d.DOWN)
        stab.solid(name,span(a,b,10),.689,1,'control','hstab',name,nf=15)
    for sign in (-1,1):
        strip('Tailplane leading edge',[[stab.point(y,u,sign,sign*.006) for u in span(.011,.057,12)]
              for y in span(3.05,tip-.054,22)],'steel','hstab',key)

def hold(key,a,b,lo,hi,f):
    # Fluted lining, scuff rails and roof lamps sit inside the permanent
    # cargo tunnel. Rollers on the floor are already supplied by bd.door.
    n=8 if key=='cargo_fwd' else 5 if key=='cargo_aft' else 3
    for s in span(a+.07,b-.07,n):
        tube('Hold stiffener',[P(s,f*y,z) for y,z in
             [(.401,lo+.102),(.401,hi-.153),(.50,hi-.052),(.866,hi-.052)]],
             .022,'steel','fuselage')
    for h in (.17,.38,.66):
        z=lo+h*(hi-lo)
        rod('Hold restraint rail',P(a+.036,f*.432,z),P(b-.036,f*.432,z),.018,'silver','fuselage')
    for x in span(a+.217,b-.217,2 if n==8 else 1):
        rod('Hold downlight',P(x-.106,f*.733,hi-.079),P(x+.106,f*.733,hi-.079),.028,'ice','fuselage')
    for x in (a+.062,b-.062):
        rod('Sill guide',P(x,f*.49,lo+.051),bd.wall(x,lo+.051,f,-.139),.021,'gold','fuselage')

def wheel(name,hub,key,r,width):
    first=len(d.OBJECTS)
    skin.wheel(name,hub,key,r,width)
    if name=='nose':
        # Keep the 25-inch axle spread. The inner end ring must stop
        # outside the steering cylinder rather than run through its side.
        for ob in d.OBJECTS[first:]:
            if ob.name.startswith('Bearing collar'):
                for v in ob.data.vertices:
                    u=v.co.y-hub.y
                    v.co.y=hub.y+math.copysign(.509*width+(abs(u)-.509*width)*.38,u)

def livery(f,tag,cuts,pw,end):
    air.windows(f,(6.07,.765,[(1.974,2.686),(2.76,3.285),(3.635,3.794)]),post_margin=.014)
    pane('Rear side glass',lambda s,z,o:bd.wall(s,z,f,o),[(3.716,5.882),(4.159,5.901),
        (4.11,6.697),(3.869,6.771)],'cockpit',radius=.12)
    for x in (1.742,2.024):
        rod('Static probe',bd.wall(x,5.031,f,.008),bd.wall(x-.179,5.071,f,.149),.022,'steel','cockpit')
    # Leave room under the glass at the crown. One radome seam, not two.
    strip('Radome break',[[bd.section(x+.363*(1-cos(a))*.5,a,f,.012) for x in (.837,.859)]
          for a in span(0,pi,92)],'trim','fuselage')
    # Follow the actual glazing. The blade sits outboard of the convex pane.
    glass=d.BY_NAME['Front windshield'].data
    def wipe(i,j,h):
        p=glass.vertices[i*25+j].co.copy()
        return p+Vector((.68*h,.38*h*f,.82*h))
    mount=bd.wall(2.047,5.846,f,0)
    fulcrum=mount+Vector((0,.071*f,.015))
    rod('Wiper pivot',mount,fulcrum,.031,'trim','windshield')
    tube('Wiper arm',[fulcrum,wipe(1,22,.078),wipe(3,13,.091),wipe(3,13,.037)],.011,'ink','windshield')
    tube('Wiper blade',[wipe(3,j,.034) for j in range(3,24,2)],.013,'ink','windshield')
    for i in range(3):
        x=2.19+.141*i
        patch('Static port',lambda a,b,o:bd.wall(a,b,f,o),x,x+.069,5.41,5.465,'trim','cockpit',off=.014,ns=3,nt=3)
    # Terminate the line at each opening. Separate ribbons ride the door
    # track so they remain aligned when the passenger doors retract upwards.
    scheme=[(-.494,-.432,'redline'),(-.422,.354,'belt'),(.36,.397,'steel')] if pw else [
        (-.798,-.443,'redline'),(-.441,-.238,'ice'),(-.236,.231,'belt')]
    def paint(a,b,key=None):
        def point(x,u):
            nose=min(1,max(.014,(x-2.024)/2.6))
            aft=min(1,max(0,(x-42.222)/1.296))
            t=(.053+.947*nose*nose*(3-2*nose))*(1-.941*aft*aft)
            z=5.879+u*t+.218*aft*aft-.419*(1-nose)**2
            return bd.wall(x,z,f,.011 if key else .007)
        # Keep the painted band below the quarter-light until the last post.
        for lo,hi,col in scheme:
            strip('Cheatline '+col,[[point(x,v) for v in span(lo,hi,max(4,round((hi-lo)*19)))]
                for x in bd.steps(a,b,.09)],col,'fuselage',key)
    last=2.149
    for name,a,b,lo,hi in cuts:
        hold=name.startswith('cargo')
        key=name if hold else name+'_'+tag
        if not hold:
            paint(last,a-.011)
            paint(a+.053,b-.053,key)
            last=b+.011
            skin.surround((a+b)*.5,lo+.065,(b-a)/2-.063,hi-lo-.12,f,key)
            # Mark the two sides of the operating handle.
            for u in (-.069,.061):
                patch('Exit release',lambda s,z,o:bd.wall(s,z,f,o),a+.154,a+.284,
                      lo+.797+u,lo+.819+u,'coral','fuselage',key,off=.023,ns=5,nt=2)
        else:
            for x in span(a+.157,b-.157,6 if b-a>1 else 2):
                patch('Hold latch',lambda s,z,o:bd.wall(s,z,f,o),x-.046,x+.046,
                      lo+.119,lo+.178,'keyline','fuselage',key,off=.021,ns=4,nt=3)
    paint(last,43.518)
    # Separate rows for galley breaks and the door 3 cross-aisle.
    for x,y,n in [(6.13,13.576,14),(15.732,25.366,18),(27.52,40.602,24)]:
        for j,s in enumerate(span(x,y,n-1)):
            if (pw and x<7 and j in (1,2)) or (not pw and x>27 and j==21):continue
            window(s,5.879,f,.139,.196)
    for i in range(4):
        x=end-5.59+.351*i
        strip('APU louvre',[[bd.section(s,t,f,.012)for s in (x,x+.201)]
              for t in span(2.12,2.222,5)],'graphite','fuselage')

def fin_cap(fin,pw,top,base):
    fin.solid('Tail fin',span(base,top,39),0,.636,'blue','vstab',nf=36)
    for sign in (1,-1):
        strip('Fin leading boot',[[fin.point(z,r,sign,sign*.007) for r in span(.0002,.024,10)]
              for z in span(11.23,top-.02,46)],'steel','vstab')
        for z in (12.471,14.425,16.907):
            strip('Fin inspection seam',[[fin.point(z+v,r,sign,sign*.008) for r in span(.077,.59,25)]
                  for v in (0,.013)],'silvercoat','vstab')
        if not pw:
            for z,col in [(15.53,'belt'),(15.862,'redline')]:
                strip('Fin sash',[[fin.point(z+t+.42*r,r,sign,sign*.012) for r in span(.05,.606,19)]
                      for t in span(0,.241,4)],col,'vstab')

def gear_dress(m,n,kit,pw):
    # Hydraulic supply follows the fixed sleeve. The lower brake circuit
    # follows the truck, leaving the knuckle clear as the bogie tilts.
    for f,tag in air.SIDES:
        y=f*5.335
        key='gear_'+tag
        for v in (-.061,.061):
            tube('Brake supply',[P(m+v,y+f*a,z) for a,z in
                 [(.172,2.94),(.189,2.341),(.183,1.861),(.179,1.659),(.109,1.524)]],.012,'graphite','gear',key)
        for i in (-1,1):
            tube('Brake conduit',[P(m+x,y+f*i*.197,.824+h) for x,h in
                 [(-.822,-.108),(-.68,.025),(-.38,.036),(.385,.036),(.68,.025),(.822,-.108)]],
                 .017,'graphite','gear','bogie_'+tag)
        for z in (1.751,2.128,2.803):
            rod('Hose clamp',P(m-.085,y+f*.169,z),P(m+.085,y+f*.169,z),.022,'steel','gear',key)
        rod('Landing lamp',P(n-.124,f*.106,1.831),P(n-.233,f*.106,1.831),.092,'trim','gear','gear_nose')
        rod('Lamp lens',P(n-.233,f*.106,1.831),P(n-.24,f*.106,1.831),.073,'white','gear','gear_nose')
    if pw:
        tube('Centre service line',[P(m+x,.156,z) for x,z in [(.8,3.12),(.787,2.791),(.776,2.263),(.769,1.557)]],
            .016,'graphite','gear','gear_center')

def trijet(f,tag,pw,wing,tail,datum,length):
    # The #2 intake is ahead of the fin. Its thrust axis follows the
    # installation slope. The PW duct swells aft of the lip and at the fan.
    z=(2.36 if pw else 2.34) if f else datum+(.858 if pw else .786)
    x=((wing-.29) if pw else wing+.308) if f else tail+(.067 if pw else .274)
    r=1.186 if pw else 1.099
    outer=(1.451 if pw else 1.401) if f else (1.505 if pw else 1.406)
    depth=1.782 if pw else 1.609
    paint='blue' if pw and not f else 'silvercoat'
    loc,rev,shell=front(P(x,8.18*f,z),tag,46 if pw else 38,r,r+.112,outer,outer-.008,depth,paint,
                       True,0 if f else 38,foil_width=.477,shrouds=(.485,.743) if pw else (.671,))
    for sign in (-1,1):
        k='fan_cowl_'+tag+str(sign)
        # Accessories remain with the fixed case when the hood opens.
        # The two installations have different case lengths / harness stations.
        def cyl(u,t,gap):
            return loc(u,sign*(r+gap)*sin(t),(r+gap)*cos(t))
        for i,(t,u) in enumerate(((1.16,1.005),(1.85,1.40),(2.15,1.18)) if pw
                                 else ((1.271,1.235),(1.985,.914))):
            rod('Accessory body',cyl(u-.119,t,.114),cyl(u+.104,t,.114),.063,'trim','engine',n=18)
            rod('Accessory flange',cyl(u-.134,t,.114),cyl(u-.104,t,.114),.071,'steel','engine',n=18)
            rod('Accessory cap',cyl(u-.155,t,.114),cyl(u-.134,t,.114),.045,'gold','engine')
            tube('Accessory union',[cyl(u-.155,t,.114),cyl(u-.20,t,.114),
                cyl(u-.21,t+.133,.122),cyl(u-.21,t+.174,.061)],.013,'steel','engine')
        for i in (0,1):
            angle=(.78 if pw else .904)+i*.072
            tube('Case harness',[cyl(u,angle+t,.123+i*.012) for u,t in
                 [(.569,0),(.802,0),(1.015,-.104),(depth-.173,-.104),(depth-.09,-.19)]],
                 .011,'gold' if i else 'trim','engine')
        # Pressed inside stiffening beads follow each translating hinge leaf.
        for u in (.813,depth-.24):
            pts=[loc(u,sign*(outer-.031)*sin(t),(outer-.031)*cos(t))
                 for t in span(.363,2.365 if not f else 3.011,30)]
            strip('Cowl stiffener',[[p+Vector((x,-sign*h*sin(t),-h*cos(t)))
                    for x,h in [(-.019,-.015),(-.015,.007),(.015,.007),(.019,-.015)]]
                    for p,t in zip(pts,span(.363,2.365 if not f else 3.011,30))],'steel','engine',k)
        for deg in (52,104,127):
            strip('Access plate',[[loc(u,sign*(outer+.018)*sin(a),(outer+.018)*cos(a))
                for a in span(rad(deg),rad(deg+4),5)]for u in (.665,.755)],'trim','engine',k)
        strip('Intake index',[[loc(u,sign*(outer+.016)*sin(a),(outer+.016)*cos(a))
             for a in span(rad(18),rad(176 if f else 139),44)]for u in (.66,.677)],'coral' if f else 'steel','engine',k)
    if f:
        # Keep the rear strut clear of the moving cascade sleeve.
        foil('Engine pylon '+tag,[(loc(depth+.079,0,1.234),2.304),
            (loc(2.554,0,1.618),3.28),(loc(3.449,0,2.122),3.645),(loc(5.42,0,2.446),3.142)],
             (-1,0,0),(0,1,0),'white','engine',tc=.114)
        a=depth+.023
        if pw:
            core=[(a,.828),(2.613,.889),(3.705,.883),(4.34,.786),(4.924,.713),
                  (5.195,.638),(5.205,.607),(5.105,.59),(4.74,.427)]
            plug=[(4.697,.525),(5.234,.48),(5.701,.29),(5.931,.098),(5.961,.028)]
            sleeve=[(a,outer-.009),(2.16,1.435),(2.62,1.414),(3.12,1.357),(3.58,1.286),(3.848,1.231)]
        else:
            core=[(a,.729),(2.631,.881),(3.139,.934),(3.742,.887),(4.288,.78),(4.61,.694),
                  (4.626,.654),(4.598,.624),(4.314,.517)]
            plug=[(4.28,.547),(4.816,.487),(5.15,.361),(5.47,.192),(5.73,.05),(5.75,.021)]
            sleeve=[(a,outer-.009),(2.078,outer-.024),(2.433,1.354),(2.802,1.313),(3.139,1.256),(3.36,1.203)]
        rev('Free turbine',c.sampled(core[:6],.12)+core[6:],'trim')
        for u,h in core[2:5]:
            rev('Core join',[(u-.014,h+.009),(u+.026,h+.004)],'steel')
        rev('Core plug',c.sampled(plug,.083),'graphite')
        rev('Fan barrel',[(a+.001,r+.052),(2.475,r+.039),(sleeve[-1][0]-.022,r-.039),
             (sleeve[-1][0]-.015,r-.066)],'bay')
        sleeve=c.sampled(sleeve,.112)
        shell('Fan spine',sleeve,-16,16,paint)
        slide('sleeve_'+tag,'reverse','engine',(-.646 if pw else -.573,0,0))
        shell('Reversing sleeve',sleeve,16.33,343.67,paint,'sleeve_'+tag,112)
        for u in span(a+.02,a+(.607 if pw else .539),18):
            rev('Stationary vanes',[(u,r+.061),(u+.013,r+.124)],'steel')
        return
    end=length-x
    rear=end-(3.039 if pw else 2.691)
    def ring(s,w):return [loc(s,w*cos(a),w*sin(a)-.049*(s-depth)) for a in span(0,tau,96)[:-1]]
    # A radial section revolved about the straight channel. Keep a hollow
    # nozzle and a separate cone instead of plugging the exit with a cap.
    if pw:
        shell_r=[(depth+.014,outer-.003),(2.16,1.552),(2.715,1.583),(3.233,1.552),
                 (4.536,1.481),(5.913,1.447),(6.773,1.479),(7.576,1.56),
                 (8.482,1.616),(rear-1.895,1.619)]
        lip=1.649
    else:
        shell_r=[(depth+.014,outer-.003),(2.382,1.433),(3.336,1.465),
                 (4.381,1.48),(7.862,1.477),(rear-1.895,1.46)]
        lip=1.495
    strip('Fin duct',[ring(u,w) for u,w in c.sampled(shell_r,.155)],paint,'engine',None,True)
    # A separate pylon blends into the fuselage, behind the intake saddle.
    # Keep the centre bore and both access covers free.
    foil('Lower duct fillet',[(P(x+3.486,0,7.863),2.14),(P(x+3.437,0,8.196),2.251),
          (P(x+3.163,0,8.478),1.956),(P(x+3.151,0,8.709),1.903)],
          (-1,0,0),(0,1,0),paint,'vstab',tc=.284)
    for i in (2,3,4):
        u,w=shell_r[i]
        strip('Duct joint',[ring(u+t,w+.006)for t in (-.014,.014)],'trim','engine',None,True)
    strip('Tail cascade channel',[ring(u,w) for u,w in [(rear-1.895,lip-.045),(rear-1.89,lip-.132),
          (rear+.792,lip-.132),(rear+1.019,lip-.188),(end-.96,1.097),(end-.914,1.021),
          (end-1.22,.948),(end-1.421,.451)]],'trim','engine',None,True)
    for u in span(rear-1.846,rear-1.277,20):
        strip('Tail cascade',[ring(u,lip-.118),ring(u+.021,lip-.051)],'steel','engine',None,True)
    key='sleeve_C'
    slide(key,'reverse','engine',(-.596,0,-.0292))
    for start,stop,parent in ((-.51,.51,None),(.516,pi-.516,key),
          (pi-.51,pi+.51,None),(pi+.516,tau-.516,key)):
        rows=[]
        # A rounded return closes the aft edge over the core, with clearance
        # to slide over the fixed nozzle. The forward lip clears the cascades.
        rim=[(s,0,.022) for s in span(rear-1.877,rear-.144,11)]
        for s,outer_in,inner_in in rim+[(rear-.037,.006,.042),(rear+.033,.026,.081),
                                        (rear+.081,.064,.104),(rear+.094,.089,.108)]:
            rows.append([loc(s,w*sin(a),w*cos(a)-.049*(s-depth))
                for w,g in [(lip-outer_in,1),(lip-inner_in,-1)] for a in span(start,stop,45)[::g]])
        strip('Tail reverse sleeve' if parent else 'Tail rail',rows,paint,'engine',parent,True,True)
    strip('Tail plug',[ring(u,w) for u,w in [(end-1.454,.581),(end-.822,.525),(end-.336,.372),(end,.099),
        (end,.075),(end-.052,.039)]],'graphite','engine',None,True)
