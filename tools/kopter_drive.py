"""Kopter AW09. THI figure 9 and photos of the development aircraft.
Units are metres, X forward and Y left. Pitch changes and panel hinges
are illustrative. Tail blade clocking estimated from the port view.
"""
from kopter_frame import *
from fenestron import fenestron

def tail(h):
    P=h.P
    beam=[(5.15,.489,2.26,.321),(5.526,.461,2.21,.286),(5.898,.344,2.163,.253),
          (6.252,.254,2.087,.222),(6.523,.221,2.065,.202),(7.358,.197,2.039,.191),
          (8.019,.169,2.008,.179),(8.583,.144,1.988,.162),(9.116,.143,1.971,.155)]
    def tube(s,t,o=0):
        w,z,r=c.profile(beam,s)
        return P(s,(w+o)*cos(t),z+(r+o)*sin(t))
    for a,b,col in [(5.15,5.87,'flame'),(5.87,6.381,'silvergrey'),(6.381,8.722,'pewter'),
                    (8.722,9.116,'flame')]:
        strip('Tail boom',[[tube(s,t) for t in span(0,tau,44)[:-1]] for s in span(a,b,17)],col,'vstab',closed=True)
    for s in (5.893,6.354,7.256,7.75,8.698):
        rail('Clamp',[tube(s,t,.004) for t in span(0,tau,33)],.009,'silvergrey','vstab')
    rail('Cover',[tube(x,pi/2,.003) for x in span(5.859,9.069,31)],.035,'pewter','vstab')
    for j,tag in SIDES:
        def tab(r):return P(8.364+.054*r,j*r,2.013-.012*r)
        foil('Stabilizer',[(tab(y),ch) for y,ch in [(0,.573),(.32,.575),(1.418,.517),(1.435,.52)]],
             -F,U,'coat','hstab',tc=.131)
        foil('End paint',[(tab(y),ch) for y,ch in [(1.435,.52),(1.516,.474),(1.56,.291)]],
             -F,U,'flame','hstab',tc=.131)
        rod('Strobe',tab(1.532),tab(1.532)+U*.039,.017,'ruby' if j>0 else 'green','hstab')
    # No crossbar through the swept annulus; a continuous lip follows
    # the shroud profile. Ducted rotor and guide vanes are separate.
    B=P(9.796,0,1.965)
    shape=[(0,1.187),(17,.979),(48,.933),(75,.928),(102,.968),(130,.921),(168,.888),
           (182,.863),(219,.907),(247,.912),(273,.922),(301,.902),(336,.94),(360,1.187)]
    fenestron(B,shape,'coat','saffron',(13,39,63,99,139,193,219,243,279,319),6,1.21)
    def panel(t):
        w=.973-.021*t
        x=9.301+.787*t
        return P(x+w*.25,0,2.684+.726*t),w
    # Swept upper fin and short tail bumper. Tip of fin sets the length.
    for a,b,col in [(0,.318,'flame'),(.318,.497,'coat'),(.497,.865,'flame'),(.865,.902,'coat'),(.902,1,'flame')]:
        foil('Upper fin',[panel(t) for t in span(a,b,6)],-F,Y,col,'vstab',tc=.117)
    foil('Bumper',[(P(9.312,0,1.295),1.034),(P(9.544,0,.959),.722),(P(9.631,0,.87),.571)],
          -F,Y,'coat','vstab',tc=.173)
    rail('Tail skid',[P(10.112,0,1.161),P(10.347,0,1.168),P(10.514,0,1.296),P(10.413,0,1.45)],
         .019,'steel','vstab')
    for j in (-1,1):
        p=P(10.289,.062*j,3.179)
        pad('Insignia',p,F,Y,U,.095,.003,.029,'enamel','vstab')
        pad('Insignia',p,F,Y,U,.031,.003,.094,'enamel','vstab')
    return B-.077*Y,tab(1.218)

def rotor_blade(v,h,pt,axis,C,N,key):
    def section(x):
        f=x/h.R
        sweep=facing(0,1,.934,1,f)**1.72
        twist=Matrix.Rotation(rad(9.6-9.1*f),3,axis)
        w=facing(.128,.324,.097,.194,f)*(1-.38*sweep)
        return [pt(x,.112*sweep,-.026*sweep)+twist@((u-.273)*C+N*math.copysign(d.naca(u,.129),sin(t)))*w
              for t in span(0,tau,25)[:-1] for u in [.5-.5*cos(t)]]
    for a,b,n,col in [(.471,1.052,11,'pewter'),(1.052,4.87,27,'kevlar'),
                       (4.87,5.217,4,'coat'),(5.217,5.474,11,'ruby')]:
        strip('Main blade',[section(x) for x in span(a,b,n)],col,'wing',key,True,True)
    rail('Shield',[section(t)[0] for t in span(1.052,4.873,25)],.006,'silver','wing',key)

def drive(h):
    P=h.P
    # Raised forward gearbox, and a single central Arriel exhausting aft.
    rows=[(2.057,.113,2.241,2.447),(2.413,.418,2.173,2.652),(2.753,.524,2.163,2.819),
          (3.003,.652,2.199,3.14),(3.451,.686,2.244,3.173),(4.013,.658,2.213,3.106),
          (4.673,.587,2.191,3.004),(5.19,.441,2.175,2.871),(5.467,.317,2.25,2.734),
          (5.706,.176,2.181,2.528)]
    def point(x,t,j,d=0):
        w,b,z=c.profile(rows,x)
        return P(x,j*(w+d)*abs(cos(t))**.718,(b+z)*.5+((z-b)*.5+d)*math.copysign(abs(sin(t))**.873,t))
    for j,tag in SIDES:
        # Cut through the shell; two separate hatches per side. Leave a
        # narrow spine supporting the rotor mast and the inlet screen.
        for a,b in [(2.057,3.036),(3.761,3.826),(5.113,5.706)]:
            strip('Deck',[[point(x,t,j) for t in span(-pi/2,pi/2,33)] for x in span(a,b,26)],'flame','engine')
        for a,b,k in [(3.036,3.761,'service_'+tag),(3.826,5.113,'access_'+tag)]:
            for u,v in [(-pi/2,.238),(.929,pi/2)]:
                strip('Frame',[[point(x,t,j) for t in span(u,v,16)] for x in span(a,b,19)],'flame','engine')
            def cover(u,v,d=0):return point(a+.014+(b-a-.028)*u,.26+.649*v,j,d)
            p=cover(0,1,.064)
            q=cover(1,1,.064)
            joint(k,p,p-q,rad(65*j),'engine_access','engine')
            sheet('Cowl',cover,'flame','engine',k,21,17)
            sheet('Inside',lambda u,v:cover(u,v,-.017),'pewter','engine',k,20,14)
            sill(cover,'Flange','engine',k)
            for u in (.069,.84):
                rod('Link',cover(u,.931),p.lerp(q,u),.013,'steel','engine',k)
                rail('Catch',edge(cover,u,.103,u+.064,.103,3,.009),.009,'silver','engine',k)
            if a>3.8:
                for u in (.602,.672,.742):
                    rail('Louvre',edge(cover,u,.546,u+.031,.784,11,.009),.013,'kevlar','engine',k)
            else:
                rod('Output mount',P(3.387,j*.175,2.844),P(3.519,j*.437,2.887),.103,'silvergrey','engine')
                rail('Line',[P(3.533,j*y,z) for y,z in ((.226,2.826),(.391,2.852),(.437,2.974),(.216,3.011))],
                     .012,'silver','engine')
        def grille(u,v,d=0):return point(3.843+.49*u,1.018+.37*v,j,d+.011)
        sheet('Intake',grille,'sole','engine',nu=15,nv=8)
        for t in span(0,1,9):rail('Inlet screen',edge(grille,t,0,t,1,9,.004),.005,'pewter','engine')
    pad('Firewall',P(4.481,0,2.523),F,Y,U,.698,.423,.024,'seal','engine')
    def core(s):return P(s,0,2.816-.137*(s-3.954))
    for a,b,w,col in [(3.56,3.936,.138,'kevlar'),(3.914,4.227,.192,'steel'),
                      (4.217,4.603,.205,'pewter'),(4.584,4.922,.187,'graphite'),(4.899,5.328,.156,'steel')]:
        rod('Arriel 2K',core(a),core(b),w,col,'engine',None,28)
    for t in (4.225,4.369,4.564):
        rod('Band',core(t),core(t+.034),.214,'silver','engine',None,26)
    for j,tag in SIDES:
        rod('Starter',core(4.094)+Y*.19*j,core(4.421)+Y*.193*j,.077,'silvergrey','engine',None,21)
        rail('Fuel line',[core(x)+j*Y*y+U*z for x,y,z in [(4.349,.237,.031),(4.517,.272,.067),
                      (4.694,.242,.089),(4.802,.199,.048),(4.851,.171,.019)]],.012,'ruby','engine')
    def nozzle(s,w,t):return P(s,w*sin(t),2.726+.079*(s-5.369)+w*cos(t))
    strip('Nozzle',[[nozzle(s,w,t) for t in span(0,tau,38)[:-1]]
         for s,w in [(5.126,.168),(5.34,.217),(5.567,.226),(5.886,.224),(5.899,.208),(5.504,.188)]],
         'bronze','engine',closed=True)
    rod('Exhaust core',P(5.604,0,2.744),P(5.71,0,2.753),.204,'sole','engine',None,32)
    return P(4.213,.581,2.847)

def fit(h,a):
    from agusta_drive import main
    d.M['bronze']=c.material('bronze',(.539,.289,.087),.521)
    T,S=tail(h)
    a.update(wing=main(h,rotor_blade,mast=3.543,lean=3.4),engine=drive(h),hstab=S,vstab=T)
