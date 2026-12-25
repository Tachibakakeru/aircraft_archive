"""Robinson power units and two-blade teetering rotor systems.
Main chord and linear washout use POH section 1. Pitch travel and linkages
illustrate the action. The GLB demonstration uses reduced shaft rates.
"""
from bell_singles import *

def head(h,O,A,tail=False):
    name,part=('tailshaft','vstab') if tail else ('mainshaft','wing')
    R=h.TR if tail else h.R
    speed=53 if h.beta else 41
    ratio=(47/11*1.5) if h.beta else (57/11*31/27)
    spin(name,O,A,speed*ratio if tail else speed,part)
    B=U if tail else Y
    X=B.cross(A)
    t0=rad(59 if tail else 12)
    b=cos(t0)*X+sin(t0)*B
    c=A.cross(b)
    if tail:
        rod('Tail spindle',O-.074*A,O+.047*A,.042,'steel',part,name,22)
        rod('Pitch spider',O+A*.039,O+A*.078,.023,'silver',part,name,18)
        r=.112
        chord=.102 if h.beta else .14 if h.jet else .13
    else:
        def disc(label,items,mat,key=name):
            strip(label,[[O+t*A+r*(X*cos(u)+B*sin(u)) for u in span(0,tau,26)[:-1]] for t,r in items],
                  mat,part,key,True,True)
        disc('Gearbox',[(-.441,.091),(-.316,.066),(-.21,.057)],'steel',None)
        disc('Rotating mast',[(-.248,.037),(-.079,.042),(-.021,.058),(.054,.063)],'silver')
        disc('Swashplate',[(-.195,.076),(-.174,.128),(-.158,.116),(-.146,.064)],'silvergrey')
        disc('Hub nut',[(.049,.042),(.067,.048),(.078,.044),(.081,.025)],'silvergrey')
        rod('Teeter hinge',O+.029*A-.087*c,O+.029*A+.087*c,.028,'silver',part,name,20)
        r=.309 if h.beta else .377
        chord=.18288 if h.beta else .2921 if h.jet else .254
        outer=.19558 if h.beta else .30988 if h.jet else .26924
        twist=rad(8 if h.beta else 4 if h.jet else 6)
    for i in range(2):
        k=name+'_'+str(i)
        v=b*(1-2*i)
        W=A.cross(v)
        P=O if tail else O-A*.023
        def pt(s,t=0,z=0):return P+s*v+t*W+z*A
        joint(k,pt(r),v,rad(-16 if tail else 13),'yaw' if tail else 'collective',part,name)
        if tail:
            rod('Pitch fork',pt(.027),pt(.122),.019,'steel',part,name)
            rod('Tail pitch link',pt(.022,.005,.051),pt(.123,.018,.012),.006,'silver',part,name)
            rod('Tail root',pt(.104),pt(.208),.024,'silvergrey',part,k)
            foil('Root shank',[(pt(.173),.031),(pt(.221),.073),(pt(.236),chord)],-W,A,'steel',part,k)
            for l,u,col in [( .236,R*.698,'kevlar'),(R*.698,R*.841,'enamel'),(R*.841,R,'kevlar')]:
                foil('Tail blade',[(pt(l),chord),(pt(u),chord)],-W,A,col,part,k)
            continue
        for j in (-1,1):
            rod('Yoke',pt(0,j*.064,.051),pt(.176,j*.043),.019,'silvergrey',part,name)
            rod('Coning pin',pt(.114,j*.041,.021),pt(.114,j*.079,.021),.023,'silver',part,name)
            rod('Clevis',pt(r-.015,j*.039),pt(r+.102,j*.034),.017,'steel',part,k)
        rod('Pitch link',pt(.069,.071,-.146),pt(.199,.084,-.021),.008,'silver',part,name)
        rod('Horn',pt(.197,.023),pt(.199,.084,-.021),.014,'silvergrey',part,name)
        rod('Pitch bearing',pt(.128),pt(r+.018),.061,'steel',part,name,24)
        rod('Grip root',pt(r-.048),pt(r+.169),.039,'silvergrey',part,k,22)
        def section(s):
            f=(s-r)/(R-r)
            theta=(.78-f)*twist
            w=facing(.069,chord,r+.072,r+.276,s)+(outer-chord)*max(0,f)
            row=[]
            for t in span(0,tau,32)[:-1]:
                u=(1-cos(t))*.5
                z=(max(.002,d.naca(u,.119)) if abs(sin(t))>1e-6 else 0)*(1 if t<pi else -1)
                row.append(pt(s,w*((.25-u)*cos(theta)-z*sin(theta)),w*(z*cos(theta)+(.25-u)*sin(theta))))
            return row
        for l,u,col,n in [(r+.072,r+.319,'silvergrey',7),(r+.319,R-.282,'kevlar',41),
                         (R-.282,R-.244,'white',2),(R-.244,R,'saffron',4)]:
            if h.jet and col=='kevlar':
                for j in range(8):
                    lo=l+(u-l)*j/8
                    hi=l+(u-l)*(j+1)/8
                    strip('Main blade',[section(x) for x in span(lo,hi,7)],'enamel' if j%2 else 'saffron',part,k,True,True)
            else:strip('Main blade',[section(x) for x in span(l,u,n)],col,part,k,True,True)

def tower(h):
    P=h.P
    O=P(h.M,0,h.H-.081)
    A=Matrix.Rotation(rad(3.31 if h.beta else 3.7),3,Y)@U
    X=Y.cross(A)
    def center(z):return O+(z-O.z)*A/A.z
    h0=1.632 if h.beta else 1.706
    def collar(z,f):
        return [center(z)+f*(X*.291*cos(t)+Y*.106*sin(t)) for t in span(0,tau,37)[:-1]]
    base=.878 if h.beta else 1.331 if h.jet else 1.231
    strip('Pylon',[collar(z,f) for z,f in [(h0,base),(h0+.052,base*1.015),
              (O.z-.31,.544 if h.beta else .702),(O.z-.286,.53 if h.beta else .691)]],
          'coat','engine',closed=True,caps=True)
    for j in (-1,1):
        for n in range(-2,3):
            r=.53 if h.beta else .69
            p=center(O.z-.397)+X*n*.034+Y*j*(.106*r+.006)
            rod('Vent',p,p+A*.081,.006,'ink','engine',None,8)
        rod('Servo rod',center(h0)+Y*.028*j,center(O.z-.214)+Y*.091*j,.009,'steel','engine')
    # Stationary race below the rotating member, with a running clearance.
    strip('Fixed race',[[O+A*z+r*(cos(t)*X+sin(t)*Y) for t in span(0,tau,31)[:-1]]
          for z,r in [(-.227,.069),(-.221,.118),(-.201,.114),(-.201,.061),(-.227,.069)]],
          'steel','engine',closed=True)
    head(h,O,A)
    return O

def empennage(h):
    P=h.P
    a,b=(2.033,1.391) if h.beta else (2.519,1.641) if h.jet else (2.394,1.503)
    H=1.86 if h.beta else 2.155 if h.jet else 2.014
    r=.156 if h.beta else .224
    last=h.tail
    half=.543 if h.beta else .868
    def boom(t,d=1):
        w=(r*(1-t)+(.061 if h.beta else .086)*t)*d
        return [P(a+(last-a)*t,w*cos(u),b+(H-b)*t+w*sin(u)) for u in span(0,tau,37)[:-1]]
    strip('Tail cone',[boom(t) for t in span(0,1,35)],'sunset' if h.jet else 'coat','fuselage',closed=True,caps=True)
    for t in (.048,.172,.329,.644,.836,.959):
        strip('Skin lap',[boom(t,1.018),boom(t+.0037,1.018)],'coat','fuselage',closed=True)
    for k in range(2 if h.jet else 1):
        p=P(a+.327+.967*k,0,b+r-.013+.112*k)
        rod('Aerial',p,p-.26*F+.409*U,.009,'silvergrey','fuselage')
    pos=.759 if h.beta else .79
    p=P(a+(last-a)*pos,0,b+(H-b)*pos+r*.559)
    rod('Light mount',p-.017*U,p+.025*U,.038,'steel','fuselage')
    oval('Anti collision',p+.042*U,(.032,.032,.046),'flame','fuselage')
    q=last-(.863 if h.beta else 1.113)
    z=H-(H-b)*(last-q)/(last-a)
    ch=.211 if h.beta else .324
    for j in [-1,1]:
        foil('Symmetric stabilizer',[(P(q,j*w,z),c) for w,c in [(0,ch),(.976*half,ch),(half,ch*.97)]],
             -F,U,'coat','hstab',tc=.105)
    # Upper fin is swept back. The lower fin and curved stinger extend
    # below the gearbox. Leave a gap on the port side for the tail rotor.
    scale=.689 if h.beta else 1.
    for sign in [-1,1]:
        stations=[(P(last+scale*x,-.061,H+sign*scale*z),scale*c) for x,z,c in
                   ((-.203,0,.483),(-.106,.382,.412),(.027,.966,.303),
                    (.029,.987,.286))] if sign==1 else [
                   (P(last+x*scale,-.061,H+z*scale),c*scale) for x,z,c in
                   ((-.203,0,.484),(.013,-.637,.332),(.033,-.703,.304))]
        foil('Fin',stations,-F,Y,'sunset' if h.jet else 'coat','vstab',tc=.103)
    bottom=P(last+.093*scale,-.059,H-.687*scale)
    rail('Stinger',[bottom,bottom-F*.117-U*.058,bottom-.203*F-.061*U],.014,'steel','vstab')
    for j in [-1,1]:
        def legend(u,v):
            t=.899+(u-.5)*.078*j
            w=(r*(1-t)+(.061 if h.beta else .086)*t)+.0018
            return P(a+(last-a)*t,j*w*cos((v-.5)*.441),b+(H-b)*t+w*sin((v-.5)*.441))
        sheet('Caution panel',lambda u,v:legend(1.142*u-.071,1.39*v-.195),'flame','fuselage',nu=17,nv=5)
        boom_text('DANGER',lambda u,v:legend(u,v)+Y*.0025*j,'white')
    if not h.beta:
        pts=[P(last-1.268,0,H-.176),P(last-1.132,0,H-.457),P(last-.949,0,H-.622),
             P(last-.625,0,H-.675),bottom,bottom-F*.379]
        rail('Tail bumper',pts,.012,'enamel','vstab')
        for p,q0 in zip(pts,pts[1:]):
            for t in span(0,.93,3):
                rod('Warning band',p.lerp(q0,t),p.lerp(q0,t+.07),.013,'flame','vstab',None,9)
    O=P(last,.222 if h.beta else .258,H)
    rod('Output shaft',O-Y*.289,O-Y*.047,.046,'steel','vstab',None,22)
    oval('Tail gearbox',O-Y*.222,(.118,.08,.073),'silvergrey','vstab')
    head(h,O,Y,True)
    return O,P(q,half*.68,z)

def piston(h):
    P=h.P
    bay='engine'
    # Lycoming horizontally opposed. Four cylinders on R22, six on R44.
    x,z=(1.589,.84) if h.beta else (2.861,1.029)
    n=2 if h.beta else 3
    def at(s,y=0,v=0):return P(x+s,y,z+v)
    pad('Crankcase',at(.227),F,Y,U,.257,.108,.123,'seal',bay)
    for j in (-1,1):
        for i in range(n):
            s=.071+.176*i+.034*j
            def q(y,v=0):return at(s,j*y,v)
            rod('Barrel',q(.092),q(.304),.073,'silvergrey',bay,None,21)
            for l in span(.146,.284,6):
                rod('Cooling fins',q(l),q(l+.012),.083,'steel',bay,None,19)
            pad('Rocker box',q(.318),F,Y,U,.067,.039,.069,'silver',bay)
            rail('Exhaust pipe',[q(.265,-.041),q(.273,-.135),at(s+.065,j*.258,-.196),
                      at(.289,j*.178,-.249)],.021,'steel',bay)
            rail('Plug lead',[q(.289,.037),q(.277,.106),q(.13,.123),at(.039,.095*j,.111)],.007,'ink',bay)
        rod('Muffler',at(.247,.044*j,-.243),at(.443,.167*j,-.233),.054,'silvergrey',bay)
        if h.beta:
            a,b=P(1.492,j*.338,.457),P(2.076,j*.346,.462)
            e=P(1.613,j*.409,1.151)
            f=P(2.188,j*.271,1.234)
            for p,q0 in [(a,b),(a,e),(e,b),(b,f),(e,f),(b,P(2.076,0,.462))]:
                rod('Truss',p,q0,.019,'kevlar',bay)
            p=P(1.748,j*.151,.522)
            rod('Mount',p,a,.014,'silvergrey',bay)
            rod('Exhaust',at(.421,.151*j,-.233),at(.538,.283*j,-.24),.026,'steel',bay)
            rod('Pipe outlet',at(.538,.283*j,-.24),at(.541,.286*j,-.241),.02,'sole',bay)
    m=P(h.M+.096,0,1.518 if h.beta else 1.586)
    rod('Main drive',m-U*.224,m+U*.271,.085,'steel',bay,None,25)
    rod('Bevel case',m-U*.171,m+U*.067,.16,'silvergrey',bay,None,22)
    for j in (-1,1):
        rod('Mount strut',m+j*.088*Y,m-U*.271-F*.278+Y*.273*j,.019,'steel',bay)
        rod('Mount strut',m+j*.088*Y,m-U*.223-F*.387-Y*.038*j,.016,'seal',bay)
    # Twin sheaves and grouped V belts. Air scoop and fan are hollow.
    start=.431 if h.beta else .621
    top=.439 if h.beta else .414
    rod('Coupling',at(.33),at(start+.106),.048,'seal',bay)
    rod('Transmission shaft',m-U*.123,at(start,0,top),.043,'silver',bay)
    for zc in (0,top):
        rod('Sheave',at(start-.046,0,zc),at(start+.057,0,zc),.133,'steel',bay,None,28)
    for s in span(start-.028,start+.038,1 if h.beta else 3):
        for j in (-1,1):
            pad('V belt',at(s,.135*j,top/2),F,Y,U,.008,.008,top*.508,'sole',bay)
    shaft=at(start,0,top)
    rod('Drive shaft',shaft,P(h.M,0,z+top),.041,'silver',bay)
    if h.beta:
        # End the shell around the truss, leave motor and pipes visible.
        for j in (-1,1):
            rod('Engine brace',P(1.543,j*.355,.512),P(1.962,j*.233,.751),.016,'kevlar',bay)
            rod('Rear mount',P(2.067,j*.344,.464),P(2.035,j*.183,.806),.019,'kevlar',bay)
            sheet('Aft bulkhead',lambda u,v:h.skin(j,h.end,-.13+1.701*v).lerp(P(h.end,0,1.319),u),
                  'seal',bay,nu=9,nv=21)
    o=P(2.372 if h.beta else h.end-.101,0,.851 if h.beta else 1.042)
    r=.185 if h.beta else .192
    spin('fan',o,F,112,bay)
    strip('Shroud',[[o+s*F+r*k*(Y*sin(t)+U*cos(t)) for t in span(0,tau,38)[:-1]]
          for s,k in [(.267,1.191),(.102,1.274),(.069,1.252),(.047,1.071),(.009,1.039),
                      (-.019,1.081),(-.022,1.044),(.042,.953),(.204,.971)]],'seal',bay,closed=True)
    rod('Backplate',o+F*.198,o+F*.205,.189,'sole',bay,None,31)
    rod('Blower',o+.038*F,o+.172*F,.043,'silvergrey',bay,'fan',19)
    for t in span(0,tau,12)[:-1]:
        v=Y*cos(t)+U*sin(t)
        w=F.cross(v)
        foil('Fan',[(o+.118*F+.022*v,.043),(o+.094*F+.169*v,.086)],w*.643-F*.766,
             F*.643+w*.766,'steel',bay,'fan',tc=.091)
    if h.cadet:
        pad('Carb heat box',at(.118,0,-.148),F,Y,U,.134,.109,.036,'steel',bay)
        rail('Inlet hose',[at(.17,0,-.15),at(.31,.117,-.181),at(.49,.184,-.123)],.031,'seal',bay)
    else:rod('Intake',at(.196,0,-.116),at(.197,0,-.219),.071,'steel',bay)
    return at(.21,.356,0)

def turbine(h):
    P=h.P
    # RR300 and side-mounted accessories underneath the tailcone.
    def pt(s):return P(s,0,1.051-.047*(s-3.70))
    for a,b,w,c in [(3.14,3.41,.181,'silvergrey'),(3.39,3.602,.246,'steel'),
                    (3.59,3.885,.172,'silvergrey'),(3.884,3.981,.155,'seal')]:
        rod('RR300',pt(a),pt(b),w,c,'engine',None,28)
    for s in (3.451,3.574,3.668,3.787):
        rod('Ring',pt(s),pt(s+.02),.253 if s<3.6 else .181,'silver','engine',None,30)
    for j in (-1,1):
        rod('Starter',pt(3.352)+.255*Y*j,pt(3.782)+.238*Y*j,.077,'seal','engine',None,21)
        for k in [0,1]:
            rail('Oil pipe',[pt(s)+j*Y*y+U*(v+k*.047) for s,y,v in
                 [(3.254,.142,.046),(3.465,.271,.087),(3.669,.313,.109),(3.73,.207,.152)]],.01,'silver','engine')
    strip('Exhaust',[[P(s+.036*sin(t),r*cos(t),z+r*.493*sin(t)) for t in span(0,tau,39)[:-1]]
          for s,r,z in [(3.865,.17,1.095),(4.013,.218,1.211),(4.174,.244,1.247),
                        (4.188,.24,1.247),(4.19,.218,1.247),(4.026,.2,1.211),(3.914,.142,1.102)]],
          'steel','engine',closed=True)
    for y in (-.119,0,.119):rod('Exhaust vane',P(4.18,y,1.143),P(4.18,y,1.349),.004,'seal','engine')
    oval('Turbine outlet',P(3.987,0,1.174),(.039,.232,.13),'sole','engine')
    # Dorsal inlet with louvers above the aft cabin.
    for j in (-1,1):
        def hood(u,v,d=0):
            s=2.03+1.633*u
            b=h.dims(s)[2]-.133
            height=facing(.107,.23,2.051,2.537,s)+facing(0,.204,2.537,3.356,s)
            return P(s,j*(.272+.048*u+d)*cos(v*pi/2),b+(height+d)*sin(v*pi/2))
        sheet('Cowling',hood,'sunset','engine',nu=28,nv=22)
        sheet('Inlet mount',lambda u,v:hood(1,v).lerp(P(3.663,0,1.583),u),
              'sunset','engine',nu=10,nv=21)
        for a in (.558,.657,.756,.855):
            sheet('Intake',lambda u,v:hood(a+.086*u+.042*(1-v),.223+.445*v,.006),'kevlar','engine',nu=9,nv=9)
    rod('Output',pt(3.282),P(2.998,0,1.582),.057,'steel','engine')
    rod('Main drive',P(2.998,0,1.582),P(h.M,0,1.644),.071,'silvergrey','engine')
    rod('Bevel case',P(h.M,0,1.561),P(h.M,0,1.817),.169,'steel','engine',None,25)
    return pt(3.644)+Y*.355

def fit(h,a):
    a['engine']=turbine(h) if h.jet else piston(h)
    a['vstab'],a['hstab']=empennage(h)
    a['wing']=tower(h)+Y*.314
