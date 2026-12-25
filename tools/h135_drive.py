"""H135 T3H. Bearingless 4-blade head, mast inclined forward 5 degrees,
compact twin engine deck, no stabilizer end plates. T3H geometry is distinct
from the pre-T3 helicopter. Composite flexures use rigid display pivots.
"""
from h135_frame import *
from fenestron import fenestron

AX=F*sin(rad(5))+U*cos(rad(5))
TOP=P(M,0,3.491)
FAN=P(9.147,0,2.16)

def bearingless(ctr,normal,radius,n,coat,tip,angle=0):
    key='mainshaft'
    spin(key,ctr,normal,43,'wing')
    forward=Y.cross(normal).normalized()
    def lathe(label,rows,mat,moving=True):
        strip(label,[[ctr+z*normal+r*(forward*cos(a)+Y*sin(a)) for a in span(0,tau,36)[:-1]]
              for z,r in rows],mat,'wing' if moving else 'engine',key if moving else None,True,True)
    lathe('Gearbox',[(-.638,.258),(-.478,.24),(-.363,.172),(-.312,.14)],'silvergrey',False)
    lathe('Rotating mast',[(-.359,.074),(-.264,.077),(-.129,.08),(-.06,.103),(0,.15)],'steel')
    lathe('Swashplate',[(-.232,.133),(-.219,.204),(-.193,.201),(-.169,.156)],'silvergrey')
    lathe('Upper flange',[(-.078,.102),(-.063,.214),(.046,.21),(.081,.161)],'steel')
    lathe('Hub dome',[(.043,.329),(.067,.312),(.122,.24),(.154,.156),(.168,.08),(.173,.008)],coat)
    for a in span(.41,tau+.41,3)[:-1]:
        v=forward*cos(a)+Y*sin(a)
        rod('Servo',ctr-.633*normal+.29*v,ctr-.339*normal+v*.206,.029,'steel','engine')
        rod('Servo shaft',ctr-.34*normal+v*.206,ctr-.226*normal+v*.153,.014,'silvergrey','engine')
    for i in range(n):
        a=angle+tau*i/n
        v=forward*cos(a)+Y*sin(a)
        chord=-normal.cross(v)
        k=key+'_'+str(i)
        joint(k,ctr+.494*v,v,rad(11),'collective','wing',key)
        def pt(r,y=0,z=0):return ctr+v*r+chord*y+normal*z
        strip('Composite flexbeam',[[pt(r,cos(t)*w,sin(t)*h) for t in span(0,tau,20)[:-1]]
              for r,w,h in [(.153,.131,.039),(.279,.102,.031),(.388,.076,.026),(.49,.064,.022)]],
              'fabric','wing',key,True,True)
        rod('Pitch bearing',pt(.45),pt(.541),.053,'silvergrey','wing',key,20)
        rod('Grip root',pt(.519),pt(.811),.041,'steel','wing',k,20)
        for j in (-1,1):
            rod('Clevis',pt(.528,0,j*.032),pt(.752,.015,j*.026),.019,'steel','wing',k)
        rod('Pitch horn',pt(.419,0,-.019),pt(.448,.126,-.051),.017,'silver','wing',key)
        rod('Pitch link',pt(.158,.11,-.187),pt(.448,.126,-.051),.01,'steel','wing',key)
        rod('Blade pin',pt(.719,0,-.049),pt(.719,0,.047),.021,'silvergrey','wing',k)
        rod('ID ring',pt(.61),pt(.641),.054,('blue','ruby','stripe','green','white')[i],'wing',k,20)
        def section(u,t):
            f=.5-.5*cos(t)
            r=u*radius
            chordlen=facing(.142,.279,.139,.275,u)*facing(1,.729,.985,1,u)
            z=math.copysign(d.naca(f,.127),sin(t))
            twist=Matrix.Rotation(rad(10.1-9.8*u),3,v)
            return pt(r,max(0,u-.978)**2*85,.045*u**2)+twist@((f-.25)*chord+z*normal)*chordlen
        for a,b,clr in ((.134,.227,'silvergrey'),(.227,.941,'kevlar'),(.941,1,tip)):
            strip('H135 blade' if n==4 else 'BMR five-blade',[[section(r,t) for t in span(0,tau,26)[:-1]] for r in span(a,b,22 if b-a>.4 else 6)],
                  clr,'wing',k,True,True)
        rail('Wear strip',[section(r,0) for r in span(.255,.93,12)],.003,'silvergrey','wing',k)

def aft():
    profile=[(0,1.071),(13,.843),(35,.725),(62,.775),(98,.773),(121,.796),(154,.738),
             (173,.92),(180,.973),(188,.932),(216,.772),(247,.723),(271,.714),(316,.741),(347,.859),(360,1.071)]
    d.M['pewter']=d.M['seal']
    fenestron(FAN,profile,'saffron','enamel',(0,29,65,109,147,180,209,245,289,327),11)
    for name,sections,col in [
        ('Dorsal fin',[(2.724,8.484,9.679),(2.81,8.516,9.701),(2.94,8.611,9.714),
                       (3.533,9.038,10.012),(3.754,9.208,10.113)],'saffron'),
        ('Fin band',[(3.754,9.208,10.113),(3.819,9.251,10.146),(3.844,9.322,10.166)],'ruby')]:
        foil(name,[(P(a+(b-a)*.25,0,z),b-a) for z,a,b in sections],-F,Y,col,'vstab',tc=.152)
    # The forward fillet must end outside the *entire* duct clearance circle.
    foil('Fin transition',[(P(a+(b-a)/4,0,z),b-a) for z,a,b in
         [(2.171,8.017,8.474),(2.271,8.122,8.46),(2.42,8.244,8.559),(2.562,8.354,8.679),
          (2.705,8.457,8.878),(2.772,8.513,8.943)]],-F,Y,'saffron','vstab',tc=.279)
    rod('Top trim',P(9.818,0,3.831),P(10.244,0,3.841),.012,'steel','vstab')
    oval('Beacon',P(9.512,0,3.856),(.055,.042,.044),'ruby','vstab')
    oval('Rear light',P(10.119,0,2.154),(.046,.03,.03),'enamel','vstab')
    def beam(s,a,e=0):
        y,z,h=c.profile([(4.606,.336,2.152,.19),(5.01,.399,2.163,.207),(5.37,.342,2.155,.215),
                         (5.87,.223,2.093,.247),(7.48,.187,2.062,.196),(8.558,.164,2.052,.181)],s)
        return P(s,(y+e)*cos(a),z+(h+e)*sin(a))
    strip('Tail cone',[[beam(s,t) for t in span(0,tau,44)[:-1]] for s in span(4.606,8.558,44)],
          'saffron','fuselage',closed=True,caps=True)
    for j,tag in SIDES:
        def side(s,a,e):return beam(s,a if j>0 else pi-a,e)
        strip('Tail belt',[[side(s,t,.006) for t in span(-.72,-.484,4)] for s in span(5.146,8.324,33)],'ruby','fuselage')
        boom_text('H135',lambda u,v:side(6.111+.884*(u if j>0 else 1-u),.146+.617*v,.006),'kevlar')
        for a,b,col in ((.023,1.471,'saffron'),(1.471,1.561,'ruby')):
            foil('Stabilizer '+tag,[(P(7.569+.042*y,j*y,2.017),.549-.039*y) for y in span(a,b,8)],
                 -F,U,col,'hstab',tc=.126)
        oval('Position light',P(7.638,1.548*j,2.021),(.026,.017,.019),'red' if j==1 else 'green','hstab')
    for s in (5.866,7.132,8.169):
        strip('Tail joint',[[beam(s+e,t,.002) for t in span(0,tau,38)[:-1]] for e in (-.006,.006)],'seal','fuselage',closed=True)
    for s,t in ((5.299,5.899),(5.912,7.116),(7.151,8.454)):
        rail('Shaft tunnel',[beam(u,pi/2,-.041) for u in span(s,t,16)],.068,'saffron','engine')
    foil('Tail ventral',[(P(7.171,0,1.92),.291),(P(7.119,0,1.664),.184)],-F,Y,'ruby','vstab')

def turbine_deck():
    # Separate transmission doghouse, service openings & two angled exhausts.
    hull=[(1.468,.244,2.331,2.435),(1.763,.504,2.31,2.512),(2.147,.628,2.278,2.637),
          (2.617,.729,2.276,2.771),(2.961,.741,2.303,2.843),(3.419,.731,2.278,2.859),
          (3.631,.713,2.277,2.828),(4.173,.656,2.216,2.773),(4.561,.581,2.11,2.662),
          (4.951,.418,2.025,2.489),(5.626,.241,1.921,2.298)]
    def half(s,t,j,e=0):
        w,b,h=c.profile(hull,s)
        z=sin(t)
        return P(s,j*(w+e)*max(0,cos(t))**.72,(b+h)/2+math.copysign(((h-b)/2+e)*abs(z)**.774,z))
    for j,tag in SIDES:
        for a,b,lo,hi in [(1.468,3.092,-1.568,pi/2),(4.178,5.626,-1.567,pi/2),
                          (3.092,4.178,1.186,pi/2),(3.092,4.178,-1.569,-.123)]:
            strip('Engine deck',[[half(s,t,j) for t in span(lo,hi,28 if hi-lo>2 else 12)]
                                for s in span(a,b,23)],'saffron','engine')
        for s,r,h,col in [(3.158,.126,.213,'steel'),(3.277,.117,.153,'seal'),(3.411,.135,.214,'steel'),
                          (3.573,.103,.146,'seal'),(3.698,.149,.184,'silvergrey'),(3.842,.12,.461,'steel')]:
            rod('Arrius',P(s,j*.416,2.585),P(s+h,j*.416,2.585),r,col,'engine',None,22)
        for x in range(5):
            s=3.331+.136*x
            rail('Oil pipe',[P(s,.444*j,2.713),P(s+.031,.562*j,2.68),P(s+.094,.579*j,2.6),
                            P(s+.107,.559*j,2.504)],.011,'gold' if x==2 else 'silver','engine')
        key='inspection_'+tag
        joint(key,P(3.686,.369*j,2.859),F,rad(j*67),'engine_access','engine')
        def cover(u,v,o=0):
            return half(3.109+1.049*u,-.058+1.211*v,j,o)
        sheet('Engine cover',cover,'saffron','engine',key,19,22)
        sill(cover,'Seal','engine',key)
        for u in (.119,.888):
            rod('Latch',cover(u,.199,.001),cover(u,.199,.024),.02,'silvergrey','engine',key)
            rod('Dzus',cover(u,.914,.002),cover(u,.914,.022),.013,'steel','engine',key)
        sheet('Grating',lambda u,v:cover(.519+.312*u,.258+.46*v,.012),'kevlar','engine',key,11,12)
        for t in span(.285,.711,7):
            rail('Louvres',edge(cover,.531,t,.816,t,d=.017),.006,'silvergrey','engine',key)
        oval('Exhaust recess',P(4.748,.434*j,2.406),(.411,.151,.169),'kevlar','engine')
        mouth=P(4.987,.679*j,2.434)
        axis=(-F+.68*j*Y+.136*U).normalized()
        across=axis.cross(U).normalized()
        up=across.cross(axis)
        strip('Exhaust',[[mouth+axis*s+r*(1.04*across*cos(a)+up*sin(a)) for a in span(0,tau,30)[:-1]]
             for s,r in ((-.459,.128),(-.117,.137),(-.007,.129),(0,.126),(-.006,.117),(-.194,.115))],
             'steel','engine',closed=True)
        rod('Jet pipe',mouth-.116*axis,mouth-.096*axis,.119,'dark','engine',None,30)
        loc=P(2.424,j*.403,2.625)
        pad('Intake',loc,F,Y,U,.126,.147,.063,'sole','engine')
        for y in span(-.113,.113,9):
            rod('Screen',loc+.117*F+y*Y-.067*U,loc+.071*F+y*Y+.042*U,.005,'steel','engine')
    strip('Mast shroud',[[TOP+AX*z+r*(F*1.42*cos(a)+Y*sin(a)) for a in span(0,tau,36)[:-1]]
        for z,r in [(-.728,.324),(-.667,.305),(-.542,.28),(-.498,.257),(-.471,.253)]],
        'saffron','engine',closed=True,caps=True)
def fit(anchors):
    bearingless(TOP,AX,R,4,'saffron','stripe',pi/4)
    aft()
    turbine_deck()
    anchors.update(wing=TOP,engine=P(3.659,.706,2.636),hstab=P(7.641,1.001,2.051),vstab=P(9.16,.19,2.851))
