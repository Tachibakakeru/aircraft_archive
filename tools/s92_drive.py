"""S-92 production tail, sweeping tip blades and engine installation.
S-92A RFM Part 2, section I, and S-92A+ brochure pp. 4, 5 and 14.
"""
from s92_frame import *
A=Matrix.Rotation(rad(3.53),3,Y)@U
X=Y.cross(A)
O=P(M,0,4.397)
B=-cos(rad(20))*Y+sin(rad(20))*U
H=P(T,-.648,5.47-1.675*cos(rad(20)))

def rotor():
    spin('mainshaft',O,A,38,'wing')
    def disc(name,rows,col,key='mainshaft'):
        strip(name,[[O+z*A+r*(X*cos(t)+Y*sin(t)) for t in span(0,tau,35)[:-1]] for z,r in rows],
              col,'wing',key,True,True)
    disc('Gearbox',[(-1.19,.431),(-.827,.466),(-.661,.308),(-.516,.204),(-.423,.193)],'steel',None)
    disc('Rotating mast',[(-.467,.144),(-.393,.134),(-.173,.152),(.137,.166)],'silvergrey')
    disc('Swashplate',[(-.374,.189),(-.368,.363),(-.318,.386),(-.287,.335)],'seal')
    disc('Star',[(-.106,.18),(-.07,.314),(.061,.33),(.094,.227)],'steel')
    disc('Spinner',[(.105,.094),(.143,.155),(.151,.395),(.166,.479),(.192,.447),(.266,.287),(.303,.141),(.312,.041)],'ocean')
    for i in range(3):
        v=X*cos(tau*i/3)+Y*sin(tau*i/3)
        rod('Servo shaft',O-.732*A+.414*v,O-.35*A+.313*v,.026,'silver','wing')
    for i in range(4):
        theta=.273+i*pi/2
        v=cos(theta)*X+sin(theta)*Y
        C=-A.cross(v)
        cone=rad(1.8)
        direction=cos(cone)*v+sin(cone)*A
        up=cos(cone)*A-sin(cone)*v
        def pt(r,b=0,w=0):return O+direction*r+C*b+up*w
        k='mainshaft_'+str(i)
        joint(k,pt(.76),direction,rad(14),'collective','wing','mainshaft')
        # X-shaped absorber fitted above the rotor head.
        rod('Pendulum arm',pt(.126,.126,.111),pt(.395,.395,.113),.034,'seal','wing','mainshaft')
        rod('Inertia mass',pt(.318,.462,.124),pt(.473,.303,.124),.059,'graphite','wing','mainshaft')
        for j in [-1,1]:
            rod('Drag hinge',pt(.17,.093*j),pt(.568,.096*j),.061,'silvergrey','wing','mainshaft')
            rod('Clevis',pt(.764,.066*j),pt(1.068,.091*j),.044,'silvergrey','wing',k)
            rod('Blade pin',pt(.961,.081*j,-.068),pt(.961,.081*j,.078),.024,'steel','wing',k)
        rod('Pitch bearing',pt(.39),pt(.857),.107,'graphite','wing','mainshaft',22)
        rod('Grip root',pt(.742),pt(1.203),.079,'steel','wing',k,21)
        rod('Pitch link',pt(.271,.212,-.342),pt(.642,.229,-.06),.019,'silver','wing','mainshaft')
        rod('Horn',pt(.615,.054),pt(.642,.229,-.06),.031,'graphite','wing','mainshaft')
        rod('Lead-lag damper',pt(.134,-.245),pt(.573,-.118),.039,'steel','wing','mainshaft')
        def section(r):
            # 24.24 inch chord, 13 deg geometric twist. The last segment
            # tapers, sweeps aft and droops 20 degrees independently.
            a=facing(0,1,7.94,8.561,r)
            twist=Matrix.Rotation(rad(13*(1-r/R)),3,direction)
            center=pt(r,.314*a**1.241,-.621*a*math.tan(rad(20)))
            ch=.615696*facing(.394,1,1.014,1.459,r)*(1-.463*a)
            return [center+twist@((x-.262)*C+math.copysign(d.naca(x,.115),sin(t))*up)*ch
                    for t in span(0,tau,27)[:-1] for x in [.5-.5*cos(t)]]
        for a,b,col,n in [(1.006,1.46,'steel',6),(1.46,6.894,'graphite',21),(6.894,7.335,'enamel',3),
                          (7.335,7.94,'coral',3),(7.94,8.328,'enamel',6),(8.328,8.563,'coral',4)]:
            strip('Main blade',[section(r) for r in span(a,b,n)],col,'wing',k,True,True)
    return O

def tail():
    rows=[(9.1,.551,2.166,2.967),(9.661,.511,2.104,3.09),(10.557,.479,2.051,3.128),
          (11.288,.426,2.02,3.043),(12.126,.388,2.028,2.932),(13.176,.324,2.012,2.812),
          (14.126,.269,2.003,2.68),(14.582,.266,1.994,2.656),(15.29,.217,2.042,2.623),(15.633,.091,2.147,2.459)]
    def point(s,t,d=0):
        w,b,h=c.profile(rows,s)
        def sign(t):return math.copysign(abs(t)**.631,t)
        return P(s,(w+d)*sign(cos(t)),(b+h)*.5+((h-b)*.5+d)*sign(sin(t)))
    patch('Tail cone',point,9.1,15.633,0,tau,'ocean','fuselage',ns=56,nt=36)
    for s in (12.451,13.764,14.372):
        rail('Splice',[point(s,t,.003) for t in span(0,tau,33)],.011,'silvergrey','fuselage')
    rail('Drive tunnel',[point(s,pi/2,-.022) for s in span(9.937,14.819,24)],.061,'ocean','fuselage')
    for j,_ in SIDES:
        stencil('S-92A+',lambda u,v:point(13.277+1.297*j*(u-.5),(-.32+.699*v) if j>0 else pi+.32-.699*v,.009),'enamel')
    foil('Tail pylon',[(P(a+.25*(b-a),0,z),b-a) for z,a,b in [
       (2.108,13.961,15.372),(2.241,14.013,15.719),(2.587,14.254,15.926),
       (3.046,14.662,16.237),(3.751,15.284,16.841),(4.155,15.681,17.069),
       (4.283,15.79,17.089),(4.32,15.969,17.07)]],-F,Y,'ocean','vstab',tc=.218)
    oval('Angle drive',P(T,-.037,3.708),(.312,.294,.286),'silvergrey','vstab')
    oval('Beacon',P(16.016,0,4.341),(.061,.067,.088),'ruby','vstab')
    # Starboard-only horizontal stabilizer with a diagonal brace.
    for low,hi,col in [(0,3.158,'ocean'),(3.158,3.412,'coral')]:
        foil('Right stabilizer',[(P(14.587+.031*y,-y,2.247+.048*y),1.515-.214*y) for y in span(low,hi,8)],
             -F,U,col,'hstab',tc=.153)
    rod('Diagonal brace',P(14.919,-.089,3.125),P(14.768,-1.905,2.341),.046,'ocean','hstab',None,18)
    rod('Brace boot',P(14.783,-1.722,2.42),P(14.765,-1.944,2.323),.06,'silvergrey','hstab')
    # Canted rotor on the starboard side. Measure the 3.35 m disc about
    # the actual shaft, not the projected vertical diameter.
    spin('tailshaft',H,B,152,'vstab')
    rod('Output shaft',H-B*.674,H-B*.049,.134,'steel','vstab',None,26)
    rod('Tail spindle',H-B*.11,H+B*.106,.147,'graphite','vstab','tailshaft',22)
    rod('Pitch spider',H+B*.071,H+B*.135,.083,'steel','vstab','tailshaft',18)
    for i in range(4):
        v=Matrix.Rotation(rad(22+90*i),3,B)@F
        aft=-B.cross(v)
        def pt(r,b=0,z=0):return H+r*v+b*aft+z*B
        key='tailshaft_'+str(i)
        joint(key,pt(.237),v,rad(16),'yaw','vstab','tailshaft')
        rod('Pitch fork',pt(.076),pt(.252),.047,'steel','vstab','tailshaft')
        rod('Tail pitch link',pt(.051,.038,.127),pt(.236,.032,.014),.018,'silver','vstab','tailshaft')
        rod('Tail root',pt(.199),pt(.423),.036,'silvergrey','vstab',key)
        for lo,hi,col in [(.327,.549,'steel'),(.549,1.486,'graphite'),(1.486,1.559,'enamel'),(1.559,1.661,'saffron')]:
            foil('Tail blade',[(pt(r),.273*facing(.436,1,.331,.517,r)) for r in span(lo,hi,4)],aft,B,col,'vstab',key)
    return H,P(14.975,-2.412,2.356)

def power():
    # CT7-8A6 installation with central doghouse. The inlet plug and
    # scalloped tailpipe are open rings, not black discs on closed caps.
    p='engine'
    fair=[(2.568,.209,2.819,2.934),(2.894,.514,2.71,3.084),(3.472,.729,2.66,3.241),
          (4.416,.836,2.634,3.436),(5.437,.897,2.626,3.567),(6.371,.875,2.724,3.613),
          (7.534,.843,2.799,3.592),(8.877,.705,2.703,3.445),(9.73,.54,2.719,3.113)]
    def row(s):
        w,b,h=c.profile(fair,s)
        return [P(s,w*cos(t),.5*(h+b)+.5*(h-b)*sin(t)) for t in span(0,tau,33)[:-1]]
    strip('Doghouse',[row(s) for s in span(2.568,9.73,43)],'ocean',p,closed=True,caps=True)
    for j,side in SIDES:
        key='cowl_'+side
        def pt(s,y=0,z=0):return P(s,j*(1.041+y),3.265+z)
        joint(key,pt(6.086,.109,.392),F,rad(j*68),'engine_access',p)
        def shell(s,t,r=.377):
            return pt(s,r*cos(t),r*sin(t))
        def panel(u,v,d=0):
            return shell(6.423+1.526*u,-1.12+2.411*v,.377+d)
        # The exposed side lifts on the upper longitudinal hinge.
        sheet('Engine cover',panel,'ocean',p,key,18,22)
        sill(panel,'Engine lip',p,key,'seal')
        for u in (.089,.886):
            a=panel(u,.997)
            b=Vector((a.x,j*1.15,3.657))
            rod('Fastener',b-.058*F,b+.058*F,.021,'steel',p,key)
            rod('Cowl stay',a,b,.019,'silvergrey',p,key)
        for u in span(.186,.633,6):
            rod('Vent',panel(u,.211,.007),panel(u+.107,.211,.007),.009,'graphite',p,key)
        patch('Case',shell,6.38,7.985,1.355,tau-1.174,'ocean',p,off=.377,ns=11,nt=28)
        def ring(name,rows,col,cap=False):
            strip(name,[[shell(s,t,r) for t in span(0,tau,36)[:-1]] for s,r in rows],col,p,closed=True,caps=cap)
        ring('Inlet lip',[(6.397,.377),(6.24,.393),(6.074,.392),(6.021,.356),
                          (6.018,.312),(6.064,.283),(6.144,.276)],'ocean')
        ring('Intake throat',[(6.128,.277),(6.375,.259),(6.379,.01)],'dark')
        ring('Particle separator',[(5.827,.048),(5.841,.118),(5.898,.164),(6.127,.169),(6.382,.134)],'graphite',True)
        ring('Inlet band',[(6.021,.345),(6.018,.331)],'silvergrey')
        for t in span(0,tau,5)[:-1]:
            rod('Strake',shell(6.11,t,.143),shell(6.183,t,.291),.019,'steel',p)
        for a,b,r,col in [(6.286,6.638,.232,'steel'),(6.589,6.849,.195,'graphite'),
                          (6.819,7.126,.164,'silver'),(7.112,7.616,.246,'silvergrey'),(7.597,8.124,.261,'bronze')]:
            rod('CT7 core',pt(a),pt(b),r,col,p,None,26)
            rod('Flange',pt(b-.065),pt(b-.041),r+.014,'steel',p,None,28)
        for i in range(4):
            rail('Pipe',[shell(6.506+1.275*u,.136*i+.252*sin(tau*u),.29+.005*i) for u in span(0,1,19)],.013,'bronze' if i%2 else 'silver',p)
        rod('Starter',pt(6.691,.162,-.142),pt(7.111,.162,-.142),.074,'graphite',p,None,21)
        ring('Exhaust plenum',[(7.988,.378),(8.203,.389),(8.44,.354),(8.56,.323),(8.841,.264),(9.31,.112)],'ocean',True)
        # The last section of exhaust turns outward on each side.
        axis=(-.531*F+j*Y+.124*U).normalized()
        sidevec=axis.cross(U).normalized()
        high=sidevec.cross(axis).normalized()
        out=pt(8.696,.403,.079)
        for a,col in [([(-.51,.313),(-.237,.321),(-.067,.342),(.031,.338),(.037,.319)],'seal'),
                      ([(.037,.319),(-.041,.311),(-.138,.293),(-.14,.004)],'sole')]:
            strip('Exhaust',[[out+x*axis+r*(1.124*sidevec*cos(t)+high*sin(t)) for t in span(0,tau,37)[:-1]] for x,r in a],
                  col,p,closed=True)
        rail('Duct fairing',[pt(s,.168,-.462) for s in span(6.626,7.731,9)],.078,'ocean',p)
    return P(7.47,1.412,3.31)

def fit(hooks):
    d.M['bronze']=c.material('bronze',(.391,.285,.194),.59)
    hooks['vstab'],hooks['hstab']=tail()
    hooks['wing']=rotor()
    hooks['engine']=power()
