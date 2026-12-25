"""Light twins: distinct booms, tailplane planforms and engine decks."""
from light_twins import *
from fenestron import fenestron
from h135_drive import bearingless

def empennage(b,stations,fan,shape,diameter,angles,clr):
    def beam(s,a,e=0):
        w,z,h=c.profile(stations,s)
        return b.p(s,(w+e)*cos(a),z+(h+e)*sin(a))
    start,end=stations[0][0],stations[-1][0]
    strip('Tail boom',[[beam(s,t) for t in span(0,tau,42)[:-1]]
          for s in span(start,end,46)],clr,'fuselage',closed=True,caps=True)
    for j,tag in SIDES:
        def side(s,a,e):return beam(s,a if j>0 else pi-a,e)
        if b.new:
            def flash(u,v):
                return side(6.163+u*3.07+.528*v,-.802+v*1.201,.005)
            sheet('Tail flash',flash,'marine',nu=24,nv=13)
            sheet('Stripe',quad(lambda u,v,d:side(6.893+u*.16+.459*v,-.797+v*1.188,.011),
                                0,1,0,1),'linen',nu=5,nv=14)
            boom_text('H140',lambda u,v:side(7.533+.865*(u if j>0 else 1-u),-.426+.571*v,.011),'enamel')
        else:
            for l,h,t in ((-.447,-.31,'saffron'),(-.259,-.151,'ruby')):
                sheet('Livery',lambda u,v:side(6.024+3.451*u,l+(h-l)*v,.004),t,nu=32,nv=3)
            boom_text('H145',lambda u,v:side(6.731+.854*(u if j>0 else 1-u),.033+.632*v,.008),'enamel')
    for s in (6.41,7.973,9.032):
        strip('Lacing',[[beam(s+e,a,.003) for a in span(0,tau,36)[:-1]] for e in [-.008,.008]],'seal','fuselage',closed=True)
    rail('Driveshaft tunnel',[beam(s,pi/2,-.057) for s in span(start+.114,end,33)],.078,clr,'engine')
    d.M['pewter']=d.M['carbon'] if b.new else d.M['polar']
    fenestron(fan,shape,clr,'enamel',angles,11,diameter=diameter)

def fin(p,name,ribs,col):
    foil(name,[(p(a+.25*(b-a),0,z),b-a) for z,a,b in ribs],-F,Y,col,'vstab',tc=.169)

def t_tail(b):
    p=b.p
    fan=p(10.438,0,2.074)
    empennage(b,[(5.354,.379,2.236,.214),(5.922,.343,2.173,.212),(6.638,.274,2.162,.26),
                (8.141,.205,2.093,.219),(9.557,.174,2.035,.169)],fan,
                [(0,1.274),(17,.973),(40,.796),(59,.735),(93,.756),(131,.708),(161,.819),
                 (181,.888),(226,.769),(258,.836),(272,.88),(307,.723),(341,.944),(360,1.274)],
                1.09,(0,27,69,110,145,180,207,249,290,325),'enamel')
    fin(p,'Fin root',[(2.028,9.189,9.858),(2.193,9.26,9.791),(2.471,9.53,9.891),
                (2.713,9.751,10.311),(2.821,9.839,10.393)],'enamel')
    fin(p,'Fin',[(2.682,9.76,10.971),(2.766,9.821,11.044),(2.87,9.924,11.094),
             (3.393,10.349,11.297),(3.754,10.683,11.413),(3.817,10.797,11.453)],'marine')
    # Swept tips and a broad, rounded centre fairing above the vertical fin.
    for j,tag in SIDES:
        foil('T plane '+tag,[(p(a+.25*(c2-a),j*y,z),c2-a) for y,z,a,c2 in
             [(0,3.791,10.703,11.685),(.158,3.79,10.719,11.68),(.335,3.782,10.763,11.669),
              (.502,3.771,10.835,11.65),(.691,3.751,10.921,11.614),(.854,3.747,10.982,11.578),
              (1.094,3.739,11.058,11.528),(1.294,3.731,11.094,11.49),(1.465,3.725,11.121,11.454),
              (1.578,3.723,11.172,11.447),(1.635,3.717,11.202,11.435),(1.662,3.694,11.222,11.43),
              (1.674,3.659,11.239,11.416),(1.685,3.591,11.255,11.398),(1.688,3.566,11.291,11.376)]],
             -F,U,'enamel','hstab',tc=.126)
        oval('Nav light',p(11.306,j*1.671,3.589),(.054,.023,.029),'red' if j>0 else 'green','hstab')
    oval('Beacon base',p(11.051,0,3.836),(.059,.043,.024),'seal','hstab')
    oval('Flash',p(11.051,0,3.864),(.03,.03,.026),'ruby','hstab')
    oval('Keel pad',p(10.357,0,1.195),(.146,.084,.064),'seal','vstab')
    return dict(hstab=p(11.387,1.071,3.761),vstab=p(10.437,.117,2.823))

def d3_tail(b):
    p=b.p
    fan=p(10.55,0,2.124)
    empennage(b,[(5.606,.378,2.132,.276),(6.173,.32,2.083,.283),(7.989,.244,2.072,.227),
                 (9.72,.187,2.074,.182)],fan,
             [(0,1.339),(14,1.117),(32,.869),(63,.823),(99,.846),(133,.843),(169,1.109),
              (180,1.14),(197,1.049),(217,.958),(256,.999),(293,.935),(331,.954),(354,1.287),(360,1.339)],
              1.15,(0,28,66,109,148,180,208,246,289,328),'marine')
    fin(p,'Intake fillet',[(2.093,9.197,9.782),(2.344,9.359,9.764),
        (2.706,9.597,10.061),(2.89,9.743,10.349)],'marine')
    fin(p,'Cap',[(2.733,9.627,11.174),(2.837,9.718,11.222),(2.977,9.802,11.254),(3.483,10.091,11.467),
                 (3.905,10.388,11.604),(3.965,10.421,11.604)],'marine')
    fin(p,'Underfin',[(1.048,10.281,10.71),(1.104,10.209,11.066),
                (1.257,10.091,11.195),(1.543,9.827,11.274)],'marine')
    for j,tag in SIDES:
        foil('Low stabilizer '+tag,[(p(8.912+.024*y,j*y,2.024),.395-.053*y) for y in span(0,1.331,15)],
            -F,U,'marine','hstab',tc=.145)
        oval('Light',p(8.946,j*1.331,2.02),(.035,.024,.027),'red' if j>0 else 'green','hstab')
    oval('Beacon',p(10.636,0,3.948),(.058,.044,.052),'ruby','vstab')
    return dict(hstab=p(8.919,.934,2.031),vstab=p(10.443,.149,2.934))

def deck(b):
    p=b.p
    if b.new:
        # Arrius 2E shoulders, high wedge behind the mast on the prototype.
        table=[(1.781,.166,2.281,2.368),(2.256,.444,2.214,2.505),
            (3.034,.658,2.134,2.629),(3.515,.704,2.128,2.784),(3.881,.72,2.165,2.826),
            (4.752,.682,2.118,2.799),(5.153,.628,2.089,2.707),
            (5.728,.479,2.018,2.475),(6.431,.252,2.044,2.36)]
        s0,s1=3.976,5.026
        z,r=2.544,.118
        exhaust=(5.706,.807,2.533)
        pitch=61
    else:
        # BK117 D3: twin Arriel 2E cans, longer trunk and a stepped intake.
        table=[(1.432,.183,2.309,2.36),(2.149,.438,2.279,2.662),
            (2.771,.611,2.184,2.797),(3.101,.737,2.159,2.895),
            (3.646,.759,2.135,2.942),(4.141,.738,2.129,2.89),
            (4.843,.694,2.087,2.768),(5.488,.566,1.998,2.599),(6.234,.307,1.973,2.342)]
        s0,s1=3.978,4.942
        z,r=2.558,.141
        exhaust=(5.565,.771,2.541)
        pitch=59
    for j,tag in SIDES:
        def half(s,t,w=0):
            y,l,h=c.profile(table,s)
            return p(s,j*(y+w)*max(0,cos(t))**.659,(l+h)/2+math.copysign(((h-l)*.5+w)*abs(sin(t))**.728,t))
        for a,u,l,h in [(table[0][0],s0,-pi/2,pi/2),(s1,table[-1][0],-pi/2,pi/2),
                        (s0,s1,1.175,pi/2),(s0,s1,-pi/2,-.044)]:
            strip('Engine spine',[[half(x,t) for t in span(l,h,26 if h-l>2 else 9)]
                  for x in span(a,u,27 if a!=s0 else 14)],'enamel','engine')
        key='inspection_'+tag
        joint(key,p(s0+.487,j*.412,2.881),F,rad(j*pitch),'engine_access','engine')
        def hatch(u,v,d=0):return half(s0+.016+(s1-s0-.032)*u,.011+1.096*v,d)
        sheet('Engine cover',hatch,'enamel','engine',key,18,15)
        sill(hatch,'Baffle','engine',key)
        sheet('Screen',lambda u,v:hatch(.519+.329*u,.194+.573*v,.013),'carbon','engine',key,11,13)
        for v in span(.233,.734,7):
            rail('Louvre',edge(hatch,.536,v,.837,v,n=7,d=.019),.007,'seal','engine',key)
        for x in (.144,.893):rod('Dzus',hatch(x,.188,.002),hatch(x,.188,.016),.024,'steel','engine',key,16)
        pad('Firewall',p((s0+s1)/2,.211*j,z),F,Y,U,.558,.019,.187,'graphite','engine')
        pad('Trunk sill',p((s0+s1)/2,.431*j,z-.155),F,Y,U,.539,.164,.013,'seal','engine')
        for a,x,q,mat in ((.002,.191,1.1,'steel'),(.177,.254,.997,'graphite'),(.405,.24,1.152,'silvergrey'),
                      (.628,.091,1.083,'steel'),(.704,.482,.92,'seal')):
            rod('Arrius 2E' if b.new else 'Arriel 2E',p(s0+a,j*.383,z),p(s0+a+x,j*.383,z),q*r,mat,'engine',None,24)
        for x in [.174,.302,.427,.713]:
            rail('Pipe',[p(s0+x+a,j*y,z+t) for a,y,t in [(0,.426,.119),(.074,.561,.086),
                      (.086,.571,-.021),(.112,.542,-.067),(.179,.431,-.115)]],
                 .012,'gold' if x==.427 else 'silver','engine')
        # Use annular engine joints, oil filter and external inspection fittings.
        for a in (.193,.412,.615):
            rod('Casing band',p(s0+a,j*.383,z),p(s0+a+.024,j*.383,z),1.203*r,'silver','engine',None,26)
        rod('Filter',p(s0+.136,.543*j,z-.09),p(s0+.379,.543*j,z-.09),.045,'ruby','engine',None,20)
        for a in (.141,.31):
            rod('Support',p(s0+a,.509*j,z-.142),p(s0+a,.544*j,z-.091),.012,'steel','engine')
        exhaust_s,Y0,h=exhaust
        a=(-F+Y*j*(.698 if b.new else .485)+U*.146).normalized()
        v=a.cross(U).normalized()
        w=v.cross(a)
        q=p(exhaust_s,j*Y0,h)
        oval('Black surround',p(exhaust_s-.191,j*.491,h-.04),(.407,.197,.169),'carbon','engine')
        strip('Outlet',[[q+a*s+u*(v*cos(t)+w*sin(t)) for t in span(0,tau,29)[:-1]]
            for s,u in [(-.507,.156),(-.116,.145),(-.015,.142),(0,.139),(-.012,.133),(-.296,.129)]],
            'steel','engine',closed=True)
        rod('Exhaust core',q-.159*a,q-.118*a,.131,'sole','engine',None,24)
        if not b.new:
            pad('Intake border',p(2.902,j*.578,2.609),F,Y,U,.182,.097,.189,'marine','engine')
            pad('Inlet',p(2.893,j*.611,2.61),F,Y,U,.173,.083,.154,'carbon','engine')
            for s in span(2.789,3.004,7):rod('Guard',p(s,j*.693,2.537),p(s,j*.693,2.688),.005,'steel','engine')
        else:
            pad('Intake port',p(3.551,j*.675,2.542),F,Y,U,.246,.029,.069,'graphite','engine')
            for s in span(3.461,3.688,8):rod('Louvre',p(s,j*.709,2.519),p(s,j*.709,2.569),.005,'seal','engine')
    return p(s1-.137,.647,z+.136)

def drive(b,anchors):
    axis=Matrix.Rotation(rad(3 if b.new else 4),3,Y)
    h=b.p(b.M,0,3.392 if b.new else 3.447)
    bearingless(h,axis@U,b.R,5,'graphite' if b.new else 'enamel','stripe',rad(21 if b.new else 34))
    strip('Mast ramp',[[h+(axis@U)*z+r*(1.33*(axis@F)*cos(a)+Y*sin(a)) for a in span(0,tau,31)[:-1]]
          for z,r in [(-.781,.51),(-.717,.41),(-.551,.337),(-.501,.26)]],
          'enamel','engine',closed=True,caps=True)
    anchors.update(wing=h,engine=deck(b))
    anchors.update(t_tail(b) if b.new else d3_tail(b))
