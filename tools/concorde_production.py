"""Production Concorde. Longitudinal +X forward, port +Y, dimensions in m.
The loft is fitted to the general arrangement, not station tooling.
"""
from math import pi, tau, sin, cos, sqrt, radians, copysign
from mathutils import Vector

# Left passenger doors, right service doors and two aft service doors.
# Positive side in archive Y-up space is starboard.
DOORS = [(i,side,x,.76 if passenger else .61,z,1.67 if passenger else 1.22)
         for i,(x,z) in enumerate(((18.23,4.88),(4.20,4.74),(-14.12,4.81)))
         for side in (-1,1) for passenger in [side<0 and i<2]]
HOLD = -17.65

def setup(api):
    global c, mesh,rod,steel,dark,glass,white,grey,trim,rubber,navy,red,green,light,bronze
    c=api
    mesh,rod=c.mesh,c.rod
    steel,dark,glass,white,grey,rubber,navy=c.steel,c.dark,c.glass,c.white,c.gray,c.rubber,c.stripe
    trim=c.material('Satin aluminium',(.31,.37,.44),.67)
    red=c.material('Safety red',(.78,.032,.016))
    green=c.material('Starboard light',(.02,.64,.36))
    light=c.material('Lens',(.98,.93,.72),.24)
    bronze=c.material('Heat treated nickel',(.31,.225,.166),.67)

def strip(label,rows,mat,part,j=None,wrap=False,smooth=True):
    m=len(rows[0])
    faces=[(a*m+b,a*m+(b+1)%m,(a+1)*m+(b+1)%m,(a+1)*m+b)
           for a in range(len(rows)-1) for b in range(m if wrap else m-1)]
    return mesh(label,[v for row in rows for v in row],faces,mat,part,j,smooth)

def tube(label,points,r,mat,part,j=None):
    # Parallel-transport the cross section so each seal is one smooth tube.
    p=list(map(Vector,points))
    rows=[]
    for i,v in enumerate(p):
        tangent=(p[min(i+1,len(p)-1)]-p[max(0,i-1)]).normalized()
        if not i: normal=tangent.orthogonal().normalized()
        normal=(normal-tangent*normal.dot(tangent)).normalized()
        cross=tangent.cross(normal)
        rows.append([v+r*(normal*cos(a)+cross*sin(a)) for a in (k*tau/10 for k in range(10))])
    strip(label,rows,mat,part,j,True)

def box(label,p,size,mat,part='fuselage',j=None,r=.015):
    x,y,z=p
    a,b,h=[v*.5 for v in size]
    r=min(r,a*.8,b*.8,h*.8)
    rows=[]
    for dz,d in [(-h,r*.6),(-h+r,0),(h-r,0),(h,r*.6)]:
        rows.append([(x+sx*(a-r)+(r-d)*cos(t),y+sy*(b-r)+(r-d)*sin(t),z+dz)
            for k,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
            for t in (pi/2*(k+i/3) for i in range(4))])
    m=len(rows[0])
    return mesh(label,sum(rows,[]),[tuple(reversed(range(m))),tuple(range(3*m,4*m))]+
                [(i*m+k,i*m+(k+1)%m,(i+1)*m+(k+1)%m,(i+1)*m+k) for i in range(3) for k in range(m)],mat,part,j)

def nacelle_ring(label,y,z,stations,mat,part='engine',j=None):
    return strip(label,[[(x,y+r*cos(t),z+h*sin(t)) for t in (i*tau/48 for i in range(48))]
                       for x,r,h in stations],mat,part,j,True)

def airframe():
    # Short metal nose probe and tapered exhaust fairing at the fin root.
    global shell
    shell=[(-31.05,.035,6.39,.042),(-30.71,.13,6.34,.115),(-29,.33,6.17,.31),
           (-26,.60,5.95,.58),(-23,.84,5.74,.84),(-20,1.06,5.54,1.17),
           (-17.6,1.28,5.43,1.46),(-13,1.435,5.4,1.66),(16.6,1.435,5.4,1.66),
           (18.9,1.391,5.4,1.63),(21.4,1.24,5.41,1.52),(22.6,1.147,5.41,1.39),(23.98,.985,5.38,1.15)]
    c.loft('Fuselage pressure shell',c.sampled(shell,.18),white,'fuselage',sides=80)
    c.joint('nose',(24,0,5.32),(0,1,0),radians(12.5),'nose','nose')
    c.RIG['nose']['motion']=[(0,0),(.25,0),(.55,.4),(1,1)]
    nose=[(24,.98,5.36,1.145),(25,.843,5.26,.955),(26.5,.63,5.16,.673),
          (28,.412,5.035,.428),(29.65,.198,4.95,.198),(30.65,.044,4.9,.043)]
    # Recess the upper sector for the retractable six-pane visor.
    def contour(x,a):
        ry,z,rz=c.profile(nose,x)
        return (x,ry*sin(a),z+rz*cos(a))
    def throat(x):
        return max(0,min(1,(26.78-x)/.62))
    def crown(x,a):
        px,y,z=contour(x,a)
        # A diagonal lower parting line gives the chin room at 12.5 degrees.
        rim=(.028+.234*max(0,5.32-z))*max(0,25-x)
        return (px+rim,y,z-throat(x)*.538*max(0,1-(abs(a)/.969)**10))
    xs=[x for x,*_ in c.sampled(nose,.068)]
    strip('Droop nose fairing',[[crown(x,k*pi/64) for k in range(-64,64)] for x in xs],white,'nose','nose',True)
    rod('Nose probe',(30.62,0,4.9),(31.05,0,4.88),.021,steel,'nose','nose')
    for x in (24.095,28.86,30.31):
        tube('Radome split',[crown(x,k*pi/32) for k in range(-32,33)],.008,trim,'nose','nose')
    # A rounded pressure bulkhead stays with the windscreen as the nose drops.
    c.loft('Pressure bulkhead',[(23.89,.935,5.035,.674),(24.04,.876,5.034,.651),
        (24.16,.754,5.065,.576),(24.29,.618,5.11,.495),(24.38,.18,5.19,.34)],grey,'cockpit',sides=48)
    for s in (-1,1):
        def screen(u,v):
            a=.032+u*.98
            x=23.98-.81*v-.19*u
            ry,z,rz=c.profile(shell,x)
            return (x,s*(ry+.016)*sin(a),z+(rz+.016)*cos(a))
        def pane(label,fn):
            strip(label,[[fn(i/12,k/6) for k in range(7)] for i in range(13)],glass,'cockpit')
            for v in (0,1):
                tube('Windscreen seal',[fn(i/12,v) for i in range(13)],.018,trim,'cockpit')
                tube('Windscreen frame',[fn(v,i/12) for i in range(13)],.016,trim,'cockpit')
        pane('Main windscreen',screen)
        # Glazed forward pressure face, exposed as the visor drops clear.
        def forward(u,v):
            a=.032+.957*u
            x=23.993
            ry,z,rz=c.profile(shell,23.98)
            return (x,s*(ry-.028)*sin(a),5.754+(1-v)*((z-5.754)+(rz-.038)*cos(a)))
        pane('Forward pressure glass',forward)
        tube('Screen wiper', [forward(.19,.85),forward(.42,.64),forward(.87,.73)],.009,steel,'cockpit')
        tube('Screen wiper blade',[forward(.29,.61),forward(.84,.734)],.013,dark,'cockpit')
        for i,(a,b) in enumerate(((22.88,22.07),(21.97,21.35))):
            def sidepane(u,v):
                x=a+(b-a)*u+(.39 if i==0 else .08)*(1-u)*(1-v)
                ry,z,rz=c.profile(shell,x)
                ang=.35+.45*v-(.09*u if i else 0)
                return (x,s*(ry+.02)*cos(ang),z+(rz+.02)*sin(ang))
            pane('DV glazing' if i==0 else 'Quarter light',sidepane)
        # Folded side rails close the visor recess without a floating lip.
        strip('Visor rail',[[(px,yy+s*.009,zz+.006) for a in (.914,.943,.971,.981)
                             for px,yy,zz in [crown(x,s*a)]]
            for x in [24.046+k*.052 for k in range(50)]],trim,'nose','nose')
        for i,(a,b) in enumerate(((.008,.33),(.348,.658),(.678,.96))):
            def visor(u,v):
                angle=a+(b-a)*v
                x=24.046+u*(2.735-.36*angle**2)
                _,y,z=contour(x,s*angle)
                return (x,y,z+.016)
            start=len(c.OBJECTS)
            strip('Sliding visor pane',[[visor(u/18,v/7) for v in range(8)] for u in range(19)],glass,'nose','nose')
            for v in (0,1):
                tube('Visor edge',[visor(v,k/7) for k in range(8)],.011,steel,'nose','nose')
            tube('Visor mullion',[visor(k/12,1) for k in range(13)],.012,trim,'nose','nose')
            if i==0:tube('Visor centre',[visor(k/12,0) for k in range(13)],.01,trim,'nose','nose')
            for ob in c.OBJECTS[start:]:
                ob['slide']=(.27,0,-.681)
                ob['slideEnd']=.25
    cabin()
    fin()

def skin(x,z,s,offset=.012):
    ry,zc,rz=c.profile(shell,x)
    return (x,s*(ry*sqrt(max(0,1-((z-zc)/rz)**2))+offset),z)

def cabin():
    # Separate glazing band and metal reveal, interrupted at galleys and exits.
    for s in (-1,1):
        for count,x0,x1 in [(20,16.6,5.75),(30,2.62,-13.18)]:
            for i in range(count):
                x=x0+(x1-x0)*i/(count-1)
                def oval(r):
                    return [skin(x+.088*r*copysign(abs(cos(t))**.81,cos(t)),5.93+.126*r*copysign(abs(sin(t))**.81,sin(t)),s,.014)
                            for t in (j*tau/24 for j in range(24))]
                strip('Window reveal',[oval(1.14),oval(1)],trim,'fuselage',wrap=True)
                mesh('Pressure window',oval(1),[tuple(range(24))],glass,'fuselage')
        for x,h in [(19.88,.23),(-19.3,.19)]:
            rod('Static port',skin(x,5.46,s),skin(x,5.46,s,.026),.028,trim,'fuselage')
        for z,w,mat in [(5.635,.036,navy),(5.57,.012,red)]:
            strip('Cabin stripe',[[skin(x,z+d,s,.009) for d in (0,w)] for x in [-18.6+i*.20 for i in range(191)]],mat,'fuselage')
    for i,side,x,w,z,h in DOORS+[(3,1,HOLD,.76,4.04,1.52)]:
        s=-side
        for sign in (-1,1):
            for k in range(2):
                x0=x+sign*(w/2+.019)
                u=[skin(x0,z+j*h/12,s,.008) if k==0 else
                   skin(x-w/2+j*w/12,z+h/2+sign*(h/2+.016),s,.008) for j in range(13)]
                tube('Pressure seal',u,.009,trim,'fuselage')
        if not i:
            v=[skin(x+.072*cos(t),z+.86+.09*sin(t),s,.021) for t in (a*tau/20 for a in range(20))]
            mesh('Door port',v,[tuple(range(20))],glass,'fuselage')
        tube('Handle',[skin(x+a,z+.59,s,.025) for a in (-.104,.104)],.019,trim,'fuselage')
    # Cabin, seen through open doorways. Batch identical fabric by material.
    seat=c.material('Seat leather',(.04,.082,.16))
    carpet=c.material('Aisle carpet',(.075,.11,.16))
    box('Cabin floor',(2.12,0,4.765),(35.15,2.14,.059),carpet)
    box('Cabin ceiling',(2.12,0,6.737),(35.15,1.22,.067),grey)
    # Keep sight lines into the cabin and through to the opposite service
    # door. All liners remain behind the moving leaf and its folding arm.
    for i,side,x,w,z,h in DOORS:
        s=-side
        box('Door sill',(x,s*.99,z-.019),(w+.03,.384,.032),trim)
        for d in (-1,1):
            edge=x+d*(w/2+.07)
            box('Galley reveal',(edge,s*.874,z+.733),(.061,.248,1.414),grey)
            rod('Vestibule handrail',(edge,s*.738,z+.349),(edge,s*.738,z+1.226),
                .018,steel,'fuselage')
        box('Doorway lamp',(x,s*.619,z+h+.047),(.401,.103,.044),light)
        box('Exit housing',(x,s*.688,z+h+.046),(.244,.049,.083),navy)
        box('Exit strip',(x,s*.717,z+h+.046),(.181,.012,.037),green)
    for x in (18.955,-14.93):
        box('Galley bulkhead',(x,0,5.673),(.062,.731,1.748),grey)
        box('Galley inset',(x-.04,0,5.674),(.036,.63,1.58),seat)
        for z in (5.172,5.53,5.89,6.226):
            box('Galley panel',(x-.073,0,z),(.035,.584,.304),trim)
            box('Galley latch',(x-.096,0,z+.065),(.022,.172,.027),light)
    for s in (-1,1):
        for x in [15.67-i*1.054 for i in range(10)]+[2.39-i*1.065 for i in range(15)]:
            for y in (.48,.963):
                box('Seat pan',(x,s*y,5.16),(.49,.441,.128),seat,r=.054)
                box('Seat back',(x-.225,s*y,5.535),(.116,.445,.852),seat,r=.054)
                box('Headrest',(x-.205,s*y,5.95),(.149,.352,.19),grey,r=.059)
            box('Seat pedestal',(x,s*.70,4.96),(.278,.611,.32),trim)
            box('Aisle armrest',(x,s*.257,5.37),(.42,.052,.064),grey)
        for x,l in ((11.1,10.86),(-5.22,16.32)):
            box('Overhead stowage',(x,s*.77,6.48),(l,.44,.264),grey,r=.12)
            box('Cabin strip light',(x,s*.54,6.332),(l,.052,.042),light)
            for i in range(round(l/1.07)):
                station=x-l/2+(i+.5)*1.064
                box('Locker latch',(station,s*.544,6.454),(.138,.026,.039),trim)
                box('Locker break',(station-.51,s*.713,6.344),(.013,.279,.018),trim)
        for x in (17.35,5.1,3.32,-15.03):
            box('Vestibule cabinet',(x,s*.694,5.49),(.65,.65,1.38),grey)
            for k in range(4):
                box('Drawer face',(x+(.34 if x in (17.35,3.32,-15.03) else -.34),s*.694,5.02+k*.284),(.02,.55,.25),trim)
    box('Rear partition',(-15.47,0,5.50),(.085,1.98,1.62),grey)
    for x in (19.81,-20.35):
        box('Pressure partition',(x,0,5.43),(.055,1.57,1.42),grey)
    box('Aft hold floor',(HOLD,0,4.196),(2.3,.736,.052),trim)
    for n in range(10):
        x=HOLD-.96+n*.213
        rod('Hold skid',(x,-.335,4.228),(x,.335,4.228),.013,steel,'fuselage')
    for x in (HOLD-1,HOLD+1):
        box('Hold partition',(x,0,5.137),(.038,1.14,1.796),grey)
    box('Hold overhead',(HOLD,0,5.978),(2.14,1.45,.044),trim)
    box('Hold lighting',(HOLD,0,5.94),(.963,.113,.024),light)
    for k in range(3):
        box('Aft cargo bag',(HOLD+.47*(k-1),-.227,4.495),(.46,.53,.50),carpet if k==1 else bronze,r=.065)
        box('Luggage strap',(HOLD+.47*(k-1),-.227,4.495),(.058,.55,.51),grey)
    # Leave the central hatch clear: it swings up and to port. Retaining nets
    # separate the two stowage areas from the loading passage.
    for sign in (-1,1):
        for k in range(4):
            x=8.515+sign*(.835+.39*k)
            box('Lower freight bundle',(x,0,4.31),(.38,.88,.524),carpet,r=.08)
            box('Cargo strap',(x,0,4.31),(.049,.90,.54),bronze)
        x=8.515+sign*.606
        for i in range(9):
            y=(i-4)*.142
            rod('Cargo restraint',(x,y,3.968),(x,y,4.676),.009,trim,'fuselage',None,8)
        for i in range(5):
            z=4.019+i*.15
            rod('Cargo net',(x,-.586,z),(x,.586,z),.009,trim,'fuselage',None,8)
        box('Hold lamp',(x,0,4.69),(.104,.284,.048),light)
    for dx in (-.367,-.183,0,.183,.367):
        rod('Hold roof stiffener',(8.515+dx,-.55,4.712),(8.515+dx,.59,4.712),.012,trim,'fuselage')
    box('Baggage light',(8.515,.212,4.693),(.228,.176,.033),light)
    for x in (19.51,-10.95):
        ry,z,rz=c.profile(shell,x)
        strip('VHF blade',[[(x+u+radius*cos(a),.024*sin(a),z+rz+h)
            for a in (j*tau/20 for j in range(20))] for u,radius,h in
            ((.2,.196,-.04),(.192,.183,.04),(.05,.077,.218),(.05,.01,.236))],grey,'fuselage',wrap=True)
    for x in (13.12,-9.12):
        rod('Anti collision beacon',(x,0,7.04),(x,0,7.13),.068,red,'fuselage')

def fin():
    # Swept dorsal fillet. Extend the bottom of the rudder to the tapered tailcone.
    sections=[(6.08,-23.80),(6.52,-20.),(6.95,-13.45),(7.27,-16.21),(7.73,-18.05),
              (8.4,-19.42),(10.66,-21.83),(11.34,-22.55),(11.40,-22.68)]
    def thickness(z):return .16-.019*(z-6.1)
    hinge=-24.17
    rows=[]
    for z,front in c.sampled(sections,.105):
        rows.append([(hinge+(front-hinge)*(1+cos(a))*.5,thickness(z)*sin(a)*(1-.36*cos(a)),z)
                   for a in (tau*k/54 for k in range(54))])
    strip('Fin airfoil',rows,white,'vstab',wrap=True)
    mesh('Fin cap',rows[-1],[tuple(range(54))],grey,'vstab')
    for n,(za,zb) in enumerate(((6.609,9.28),(9.308,11.381))):
        name='rudder_'+str(n)
        c.joint(name,(hinge-.026,0,za),(0,0,1),radians(20),'rudder','vstab')
        rows=[]
        for i in range(13):
            z=za+(zb-za)*i/12
            rear=-26.82+(z-6.6)*.322
            rows.append([(hinge-.046+(rear-hinge+.046)*(1-cos(a))*.5,thickness(z)*sin(a)*(.68+.28*cos(a)),z)
                         for a in (tau*k/32 for k in range(32))])
        strip('Balanced '+name,rows,white,'vstab',name,True)
        for row in (rows[0],rows[-1]):mesh('Rudder end',row,[tuple(range(32))],grey,'vstab',name)
    for z in (7.98,10.1):
        c.loft('Rudder servo fairing',[(x,r,z,r*.72) for x,r in [(-24.12,.05),(-23.85,.225),(-23.32,.20),(-22.61,.062)]],grey,'vstab',sides=26)
    rod('Tail navigation lamp',(-31.045,0,6.39),(-31.05,0,6.39),.031,light,'vstab')

def wings():
    # Leading edge stations from the general arrangement, with twist outboard.
    leading=[(1,13.9),(1.44,12.72),(2,10.36),(3,6.63),(4,3.52),(5,.87),(6,-1.49),
             (7,-3.50),(8,-5.09),(9,-6.62),(10,-8.17),(11,-9.69),(12,-11.58),
             (12.45,-12.87),(12.71,-14.07),(12.78,-14.71)]
    def trailing(y):return 4.4-.50*(max(0,y-7.74)/5.04)**1.48
    for s in (-1,1):
        rows=[]
        for y,lead in c.sampled(leading,.085):
            edge=-14.4-min(1,max(0,(y-11.98)/.80))*.95
            pts=[]
            for i in range(48):
                a=i*tau/48
                f=(1-cos(a))*.5
                t=max(.029,(lead-edge)*.0156)
                z=trailing(y)+(.13*sin(f*pi)-.20*(1-f)**6*min(1,max(0,(y-7.74)/2.6)))*min(1,(y-1)/7)
                x=lead+(edge-lead)*f
                # Taper into the passenger sill and keep the intake roof level.
                t*=1-.37*min(1,max(0,4-y))*min(1,max(0,(x+.5)/3))
                z+=t*sin(a)*(1.12-.57*f)
                pts.append((x,s*y,z))
            rows.append(pts)
        strip('Ogival delta '+str(s),rows,white,'wing',wrap=True)
        mesh('Tip closure',rows[-1],[tuple(range(48))],grey,'wing')
        # Two outboard panels, one inboard, with underside actuator fairings.
        for n,(ya,yb) in enumerate(((1.465,4.03),(7.786,9.92),(9.967,11.95))):
            j=f'elevon_{s}_{n}'
            za,zb=trailing(ya),trailing(yb)
            pivot=(-14.448,s*ya,za)
            axis=Vector((0,1,s*(zb-za)/(yb-ya))).normalized()
            c.joint(j,pivot,tuple(axis),radians(15),'ailerons' if n else 'elevons','wing')
            rows=[]
            for i in range(13):
                y=ya+(yb-ya)*i/12
                length=2.48-.038*y-.27*max(0,y-10)
                rows.append([(-14.453-length*(1-cos(a))/2,s*y,za+(zb-za)*i/12+.07*sin(a)*(1+.44*cos(a)))
                            for a in (k*tau/28 for k in range(28))])
            strip('Elevon skin '+j,rows,white,'wing',j,True)
            for row in (rows[0],rows[-1]):mesh('Elevon end',row,[tuple(range(28))],trim,'wing',j)
            for y in (ya+.30,yb-.30):
                z=trailing(y)-.054
                for name,data,joint in [('PFCU cover',[(-14.38,.09),(-14.01,.113),(-13.48,.089),(-13.02,.018)],None),
                                         ('PFCU arm',[(-15.45,.012),(-14.94,.057),(-14.55,.091)],j)]:
                    ring=[[(x,s*y+r*cos(a),z+r*1.15*sin(a)) for a in (tau*k/20 for k in range(20))] for x,r in data]
                    strip(name,ring,grey,'wing',joint,True)
        for ya,yb in ((1,1.43),(4.05,7.75),(11.98,12.78)):
            rows=[]
            for i in range(17):
                y=ya+(yb-ya)*i/16
                x1=-14.4-(.95*i/16 if ya>10 else 0)
                x2=(-16.01+.51*i/16 if ya>10 else -16.92+.038*y)
                rows.append([((x1+x2)/2+(x1-x2)/2*cos(a),s*y,trailing(y)+.046*sin(a)) for a in (k*tau/24 for k in range(24))])
            strip('Fixed trailing bridge',rows,white,'wing',wrap=True)
            for row in (rows[0],rows[-1]):mesh('Bridge edge',row,[tuple(range(24))],grey,'wing')
        rod('Navigation lens',(-14.81,s*12.72,3.91),(-15.32,s*12.72,3.90),.058,green if s<0 else red,'wing')

def intakes():
    # Olympus: two intake boxes per side. The front ramps form the upper duct wall.
    for s in (-1,1):
        for n,cy in enumerate((5.,6.75)):
            y=cy*s
            rings=[(-3.23,.852,3.106,4.262),(-3.39,.857,3.06,4.275),(-4.85,.867,2.973,4.29),
                   (-6.46,.87,2.91,4.29),(-12,.87,2.91,4.235),(-14.1,.834,2.94,4.196),(-15.4,.754,2.996,4.169)]
            def rounded(x,r,b,t):
                pts=[]
                for i in range(4):
                    a=.079 if x>-14 else .16
                    for k in range(6):
                        q=(i+k/5)*pi/2
                        pts.append((x,y+(r-a)*(1 if i in (0,3) else -1)+a*cos(q),(t-a if i<2 else b+a)+a*sin(q)))
                return pts
            strip('Tapered Olympus nacelle',[rounded(*row) for row in c.sampled(rings[::-1],.37)],white,'engine',wrap=True)
            strip('Stainless intake lips',[rounded(*row) for row in [rings[0],(-3.206,.825,3.132,4.23),(-3.24,.795,3.149,4.212)]],steel,'engine',wrap=True)
            # Fixed tunnel, upper and lower surfaces split for variable ramps.
            for edge in (-1,1):
                strip('Splitter wall',[[(x,y+edge*.796,z) for z in (b,t)] for x,b,t in
                    [(-3.24,3.145,4.218),(-4.85,3.07,4.218),(-5.41,3.04,4.183)]],trim,'engine')
            strip('Inlet floor',[[(x,y+a,z) for a in (-.797,.797)] for x,z in
                [(-3.23,3.15),(-3.76,3.097),(-4.65,3.055),(-5.42,3.04)]],grey,'engine')
            for end,x,dx,z,ang in [('forward',-3.26,-1.055,4.105,-17),('rear',-5.393,1.055,4.105,17)]:
                key=f'ramp_{s}_{n}_{end}'
                c.joint(key,(x,y,z),(0,1,0),radians(ang),'intake','engine')
                box('Compression ramp',(x+dx/2,y,z),(abs(dx),1.557,.034),trim,'engine',key)
                for i in (-.54,0,.54):
                    rod('Ramp rib',(x,y+i,z-.02),(x+dx,y+i,z-.02),.008,steel,'engine',key)
            # Fixed bleed strip is recessed above the variable throat.
            box('Bleed plenum',(-4.328,y,4.234),(.57,1.58,.028),dark,'engine')
            for x in (-4.529,-4.397,-4.271,-4.139):
                rod('Bleed lip',(x,y-.77,4.21),(x,y+.77,4.21),.006,steel,'engine')
            rows=[]
            for x,f in ((-5.407,0),(-5.69,.12),(-6.21,.54),(-6.72,.93),(-7.15,1)):
                row=[]
                for i in range(64):
                    a=i*tau/64
                    u,v=cos(a),sin(a)
                    r=(1-f)/max(abs(u)/.797,abs(v)/.571)+f*.555
                    row.append((x,y+u*r,3.61-.04*f+v*r))
                rows.append(row)
            strip('Diffuser',rows,dark,'engine',wrap=True)
            centre=(-6.92,y,3.57)
            rotor=c.rotor(f'olympus_rotor_{s}_{n}',centre,42)
            rod('Compressor face',(-7.12,y,3.57),(-7.17,y,3.57),.55,dark,'engine',sides=40)
            nacelle_ring('Compressor cone',y,3.57,[(-7.06,.16,.16),(-6.89,.158,.158),(-6.72,.11,.11),(-6.57,.012,.012)],steel,j=rotor)
            c.rotor_blades('First LP stage',centre,[(0,.15,-.06),(.03,.53,.014),(.11,.53,.070),(.10,.15,.085)],27,.022,steel,rotor)
            for k in range(7):
                a=k*tau/7
                rod('Intake vane',(-6.64,y+.153*cos(a),3.57+.153*sin(a)),(-6.76,y+.552*cos(a),3.57+.552*sin(a)),.017,trim,'engine')
            nacelle_ring('Jet pipe',y,3.60,[(-15.28,.71,.61),(-15.74,.695,.602),(-16.53,.646,.549),(-16.53,.556,.483),(-15.47,.53,.463)],dark)
            for k in range(24):
                t=k*tau/24
                strip('Primary nozzle petal',[[(x,y+r*cos(a),3.6+.859*r*sin(a)) for a in (t,t+.12,t+.25)]
                        for x,r in ((-15.44,.708),(-15.84,.711),(-16.58,.662))],steel if k%2 else trim,'engine')
                a=t+.12
                rod('Reheat flare strut',(-15.74,y+.147*cos(a),3.6+.137*sin(a)),(-15.7,y+.514*cos(a),3.6+.448*sin(a)),.012,bronze,'engine')
            rod('Exhaust recess',(-15.46,y,3.60),(-15.41,y,3.60),.525,dark,'engine',sides=44)
            for a in (.186,.353):
                nacelle_ring('Afterburner ring',y,3.60,[(-15.81,a,.89*a),(-15.796,a+.021,.89*a+.02)],bronze)
            for x in (-5.88,-7.369,-10.84,-14.041):
                for side in (-1,1):
                    if n==0 and side==s or n==1 and side==-s:continue
                    r,b,t=c.profile(rings[::-1],x)
                    rod('Nacelle panel seam',(x,y+r*side,b+.12),(x,y+r*side,t-.12),.009,trim,'engine')

def tail_bumper():
    from light_wells import recess
    # Tail unit folds aft. Side leaves open clear before the cylinder moves.
    shell_ob=next(ob for ob in c.OBJECTS if ob.name=='Fuselage pressure shell')
    recess(shell_ob,(-26.31,-.352,2),(-23.57,.352,5.64))
    def base(x,y):
        w,z,h=c.profile(shell,x)
        return z-h*sqrt(1-(y/w)**2)
    for s in (-1,1):
        j='bumper_door_'+str(s)
        c.joint(j,(-23.66,s*.34,5.002),tuple(Vector((1,0,-.17)).normalized()),s*radians(86),'gear','gear')
        c.RIG[j]['motion']=[(0,0),(.84,0),(1,1)]
        from mathutils import Matrix
        axis=Vector(c.RIG[j]['axis'])
        pivot=Vector(c.RIG[j]['pivot'])
        rot=Matrix.Rotation(c.RIG[j]['angle'],3,axis)
        c.RIG[j]['angle']*=-1
        strip('Tail clamshell',[[ pivot+rot@(Vector((x,y,base(x,y)-.006))-pivot) for y in [s*(.005+i*.081) for i in range(5)]]
                 for x in [-26.23+k*.16 for k in range(17)]],white,'gear',j)
    box('Bumper bay roof',(-24.96,0,6.28),(2.51,.68,.05),dark,'gear')
    name='tail_bumper'
    c.joint(name,(-24,0,5.7),(0,1,0),radians(72),'gear','gear')
    c.RIG[name]['motion']=[(0,0),(.18,0),(.81,1),(1,1)]
    for a,b,r,m in [(0,.55,.097,grey),(.55,.91,.068,steel),(.91,1,.084,trim)]:
        rod('Bumper damper',(-24-a*.806,0,5.7-a*1.574),(-24-b*.806,0,5.7-b*1.574),r,m,'gear',name)
    x,z=-24.806,4.126
    rod('Bumper axle',(x,-.201,z),(x,.201,z),.036,steel,'gear',name)
    for s in (-1,1):
        for r,w,m in ((.173,.052,rubber),(.079,.063,trim)):
            strip('Bumper roller', [[(x+rr*cos(a),s*(.125+t),z+rr*sin(a)) for a in (i*tau/32 for i in range(32))]
                for rr,t in [(.032,-w),(.87*r,-w),(r,-.73*w),(r,.73*w),(.87*r,w),(.032,w)]],m,'gear',name,True)
        rod('Bumper fork',(-24.64,0,4.45),(x,s*.054,z),.033,steel,'gear',name)

def leg_detail(name,x,y):
    nose=name=='nose_gear'
    for z in ([1.085,1.985,2.075,2.825,3.135] if nose else [1.985,2.085,2.45,3.12,3.239]):
        r=.147 if nose else .181
        rod('Torque collar',(x,y,z),(x,y,z+.052),r,trim,'gear',name,32)
    for side in (-1,1):
        dy=side*(.064 if nose else .091)
        bx=x-(.13 if nose else .162)
        pts=[(x,y+dy,2.44),(bx-.192,y+dy,2.16),(x,y+dy,1.85)]
        tube('Torque links',pts,.031,grey,'gear',name)
        for a,b,h in pts:rod('Scissor pin',(a,b-.028,h),(a,b+.028,h),.044,trim,'gear',name)
        if not nose:
            tube('Hydraulic flex line',[(x-.15,y+dy,1.97),(x-.27,y+dy,1.63),
                 (x-.32,y+dy,1.27),(x-.24,y+dy,1.08),(x-.105,y+dy,.99)],.021,dark,'gear',name)
            rod('Hose fitting',(x-.274,y+dy,1.63),(x-.28,y+dy,1.58),.03,steel,'gear',name)
        tube('Brake hose' if not nose else 'Steering feed',[(bx,y+dy,z) for z in [1.33 if nose else 1.9,2.6,3.48]],.014,dark,'gear',name)
        if nose:
            rod('Taxi light housing',(x+.092,y+dy*1.73,2.695),(x+.18,y+dy*1.73,2.695),.087,trim,'gear',name)
            rod('Taxi light lens',(x+.18,y+dy*1.73,2.695),(x+.194,y+dy*1.73,2.695),.074,light,'gear',name)
    if not nose:
        start=len(c.OBJECTS)
        # Forward water deflector and its two stays (BEA F-BTSC fig. 4).
        # Attach to the beam rather than to the spinning wheel hubs.
        strip('Water deflector', [[(x+1.288+u,y+.659*j/16,.18+h+.014*(j/16)**4)
            for u,h in ((-.098,0),(.069,-.009),(.107,.004),(.087,.023),
                        (.008,.034),(-.099,.029))] for j in range(-16,17)],grey,'gear',name,True)
        for sign in (-1,1):
            ys=y+sign*.081
            rod('Deflector stay',(x+.65,ys,.6),(x+1.314,ys,.212),.022,steel,'gear',name)
            rod('Deflector bracket',(x+.61,ys,.69),(x+1.026,ys,.384),.036,grey,'gear',name)
        for dx in (.85,1.06,1.198):
            z=.60-(dx-.65)*.584
            rod('Deflector tie',(x+dx,y-.10,z),(x+dx,y+.10,z),.026,trim,'gear',name)
        rod('Bogey trunnion',(x,y-.22,.73),(x,y+.22,.73),.15,grey,'gear',name,24)
        for a in (-1,1):
            tube('Brake feed',[(x+.10*a,y,.928),(x+.52*a,y,.785),(x+.65*a,y,.722)],.019,bronze,'gear',name)
            for b in (-1,1):
                for d in (.159,.178,.198):
                    rod('Carbon brake stator',(x+.65*a,y+b*d,.60),(x+.65*a,y+b*(d+.009),.60),.218,trim,'gear',name,28)
        for ob in c.OBJECTS[start:]:
            ob['slide']=(0,0,.20)
            ob['slideEnd']=.30
