"""Kx and Trekker. Specified rotor diameters and independent airframe
stations. Tail blades are on the port side on both installations.
Colours and controls represent a civil demonstration, not a maintenance rig.
"""
from agusta_light import *

def tail(h):
    a=h.trek
    P=h.P
    # Low slab stabilizer, with downturned tips only on the Trekker.
    s,z,w=(8.976,1.918,1.647) if a else (8.573,1.971,1.44)
    for j,tag in SIDES:
        def point(r,dx=0,dz=0):return P(s+.039*r+dx,w*j*r,z+dz)
        rows=[(0,.488),(.186,.472),(.871,.414),(.973,.336),(1,.226)] if a else [
              (0,.511),(.871,.509),(.954,.482),(.984,.438),(1,.357)]
        foil('Tailplane',[(point(r),ch) for r,ch in rows],-F,U,'trim','hstab',tc=.156)
        if a:
            foil('Wing tip',[(point(.926+r*.064,.003+r*.054,-r*.131),.34-r*.112)
                 for r in (0,.142,.39,.747,.942,1)],-F,(U*.65+j*.76*Y).normalized(),'trim','hstab',tc=.129)
        rod('Position light',point(.984,.102,.018),point(.984,.178,.018),.023,'ruby' if j>0 else 'green','hstab')
    # Different upper fin sweep and ventral fin proportions.
    up=[(9.622,2.114,1.067),(9.864,2.32,.958),(10.279,2.825,.689),
        (10.818,3.487,.421),(10.864,3.502,.377)] if a else [
        (9.227,2.167,.974),(9.327,2.318,.944),(9.965,3.121,.768),
        (10.296,3.536,.636),(10.381,3.572,.503)]
    down=[(9.369,1.899,.842),(9.514,1.728,.708),(9.945,1.287,.46),
          (10.201,1.183,.297)] if a else [(9.027,1.866,.938),(9.319,1.602,.716),
                                         (9.898,1.026,.361),(9.953,.989,.249)]
    for arr in [up,down]:
        foil('Fin',[(P(s,0,z),c) for s,z,c in arr],-F,Y,'trim','vstab',tc=.116)
    tip=up[-1]
    oval('Beacon',P(tip[0]+.081,0,tip[1]+.004),(.052,.03,.024),'ruby','vstab')
    end=P(down[-1][0]+.173,0,down[-1][1]+.021)
    rail('Bumper',[end,end-F*.249-U*.123,end-F*.552-U*.2,end-F*.759-U*.239,end-F*.916-U*.211],
         .012,'steel','vstab')
    rail('Cover',[h.skin(1,s,pi/2,.002) for s in span(6.191 if a else 5.664,h.T-.328,29)],
         .037,'trim','vstab')
    Z=2.328 if a else 2.345
    T=P(h.T,.395 if a else .347,Z)
    oval('Tail gear',P(h.T,0,Z),(.169,.149,.131),'trim','vstab')
    rod('Output shaft',P(h.T,.103,Z),T-Y*.039,.048,'steel','vstab',None,18)
    spin('tailshaft',T,Y,-224,'vstab')
    rod('Tail spindle',T-.073*Y,T+.059*Y,.06,'silvergrey','vstab','tailshaft',22)
    rod('Spider',T+.053*Y,T+.098*Y,.028,'silver','vstab','tailshaft')
    for i in range(2):
        key='tailshaft_'+str(i)
        v=Matrix.Rotation(rad(61 if a else 87)+i*pi,3,Y)@U
        C=Y.cross(v)
        def pt(r,u=0,z=0):return T+r*v+C*u+Y*z
        joint(key,pt(.164),v,rad(-16),'yaw','vstab','tailshaft')
        rod('Pitch fork',pt(.032),pt(.168),.029,'steel','vstab','tailshaft')
        rod('Tail pitch link',pt(.031,.016,.08),pt(.154,.009,.012),.009,'silver','vstab','tailshaft')
        rod('Tail root',pt(.139),pt(.247),.023,'silvergrey','vstab',key)
        rod('Blade bolt',pt(.233,0,-.039),pt(.233,0,.039),.016,'silver','vstab',key)
        def section(r):
            chord=facing(.053,.164,.18,.308,r)
            bend=Matrix.Rotation(rad(-5+2*r),3,v)
            return [pt(r)+bend@((u-.281)*C+Y*math.copysign(d.naca(u,.12),sin(t)))*chord
                     for t in span(0,tau,23)[:-1] for u in [.5-.5*cos(t)]]
        regions=[(.186,.264,'silver'),(.264,.512,'white'),(.512,.637,'ruby'),(.637,.745,'white'),
                 (.745,.867,'ruby'),(.867,.936,'white'),(.936,.964,'stripe')]
        for l,r,col in regions:
            strip('Tail blade',[section(x) for x in span(l,r,4)],col,'vstab',key,True,True)
    return T,point(.731)


def main(h,blade_fn=None,*,mast=None,lean=None):
    a=getattr(h,'trek',False)
    medium=blade_fn is not None
    height=mast or ((3.675 if h.big else 3.322) if medium else (3.191 if a else 3.123))
    O=h.P(h.M,0,height)
    A=Matrix.Rotation(rad(lean or (5 if medium else 4.1 if a else 4.5)),3,Y)@U
    X=Y.cross(A)
    spin('mainshaft',O,A,54,'wing')
    def disc(name,rows,col,moving=True):
        strip(name,[[O+A*z+r*(X*cos(t)+Y*sin(t)) for t in span(0,tau,36)[:-1]] for z,r in rows],
              col,'wing' if moving else 'engine','mainshaft' if moving else None,True,True)
    disc('Gearbox',[(-.813,.183),(-.598,.127),(-.414,.096),(-.335,.089)],'silvergrey',False)
    disc('Rotating mast',[(-.355 if mast else -.379,.047),(-.163,.046),(-.077,.062),(.057,.061)],'silver')
    disc('Swashplate',[(-.281,.062),(-.266,.148),(-.235,.148),(-.212,.067)],'steel')
    disc('Star',[(-.062,.104),(-.041,.203),(.036,.197),(.046,.096)],'silvergrey')
    disc('Nut',[(.038,.063),(.087,.052)],'steel')
    if medium:
        disc('Hub cap',[(.058,.059),(.103,.226),(.148,.228),(.179,.134),(.197,.031)],'saffron' if getattr(h,'big',False) else 'ruby')
    elif a:
        disc('Hub cap',[(.067,.061),(.08,.221),(.102,.223),(.128,.146),(.139,.033)],'saffron')
    for i in range(3):
        R=X*cos(i*tau/3)+Y*sin(i*tau/3)
        rod('Servo',O+.142*R-.525*A,O+.122*R-.331*A,.029,'steel','engine')
        rod('Servo shaft',O+.122*R-.36*A,O+.119*R-.257*A,.012,'silver','engine')
    count_blades=5 if medium else 4
    for i in range(count_blades):
        ang=i*tau/count_blades+(.715 if a else .357)
        v=X*cos(ang)+Y*sin(ang)
        C=-A.cross(v)
        axis=(v+.023*A).normalized()
        N=C.cross(axis)
        key='mainshaft_'+str(i)
        def pt(r,x=0,z=0):return O+axis*r+C*x+N*z
        joint(key,pt(.318),axis,rad(13),'collective','wing','mainshaft')
        rod('Pitch bearing',pt(.159),pt(.391),.071,'kevlar','wing','mainshaft',24)
        for j in (-1,1):
            rod('Damper',pt(.134,.125*j),pt(.311,.061*j),.027,'silvergrey','wing','mainshaft')
            rod('Clevis',pt(.341,.029*j),pt(.576,.061*j),.024,'steel','wing',key)
        rod('Horn',pt(.245,.044),pt(.258,.119),.023,'silvergrey','wing','mainshaft')
        rod('Pitch link',pt(.258,.119),pt(.109,.069,-.226),.011,'silver','wing','mainshaft')
        rod('Grip root',pt(.358),pt(.617),.038,'silver','wing',key)
        for r in (.536,.673):
            rod('Bolt',pt(r,0,-.05),pt(r,0,.049),.017,'steel','wing',key)
        rod('Collar',pt(.427),pt(.461),.055,('blue','ruby','green','stripe','white')[i],'wing',key)
        if medium:
            blade_fn(v,h,pt,axis,C,N,key)
            continue
        def profile(r):
            turn=Matrix.Rotation(rad(9*(1-r/h.R)),3,axis)
            tip=facing(0,1,5.218,5.415,r)**1.62
            chord=facing(.113,.327 if a else .306,.504,.771,r)*(1-.31*tip)
            return [pt(r,.079*tip)+turn@((u-.263)*C+N*math.copysign(d.naca(u,.119),sin(t)))*chord
                    for t in span(0,tau,28)[:-1] for u in [.5-.5*cos(t)]]
        paint=[(.482,.753,8,'steel'),(.753,2.031,8,'graphite'),(2.031,3.847,9,'white' if a else 'graphite'),
               (3.847,4.32,4,'white' if a else 'ruby'),(4.32,4.798,4,'white'),(4.798,5.194,4,'white' if a else 'ruby'),
               (5.194,5.409,11,'stripe' if a else 'white')]
        for l,r,count,mat in paint:
            strip('Composite blade',[profile(t) for t in span(l,r,count)],mat,'wing',key,True,True)
    return O

def deck(h):
    a=h.trek
    P=h.P
    # Upper fuselage: wide shoulders for the twin PW207C, single narrow
    # spinal cowling for the longitudinal PT6B with a bifurcated exhaust.
    rows=([(2.381,.147,1.981,2.103),(2.671,.432,1.98,2.228),(3.244,.615,1.974,2.376),
           (3.699,.649,2.021,2.699),(4.082,.669,2.007,2.738),(4.829,.688,1.881,2.737),
           (5.344,.654,1.831,2.631),(5.823,.598,1.814,2.529),(6.424,.453,1.786,2.235),
           (7.136,.346,1.836,2.165),(7.93,.211,1.99,2.157)]
         if a else [(2.131,.183,1.916,2.1),(2.434,.33,1.905,2.279),(2.907,.412,1.906,2.611),
            (3.211,.44,1.933,2.703),(3.769,.462,1.921,2.711),(4.627,.454,1.85,2.682),
            (5.223,.411,1.841,2.561),(5.794,.366,1.838,2.377),(6.361,.311,1.801,2.141),(6.884,.221,1.864,2.057)])
    l,r=(4.388,5.684) if a else (3.893,5.201)
    z=2.241 if a else 2.342
    low=-.317 if a else -.29
    for j,tag in SIDES:
        def skin(x,t,d=0):
            w,bot,top=c.profile(rows,x)
            return P(x,j*(w+d)*abs(cos(t))**.663,.5*(bot+top)+(.5*(top-bot)+d)*math.copysign(abs(sin(t))**.72,t))
        for m,n,u,v in [(rows[0][0],l,-pi/2,pi/2),(l,r,-pi/2,low),(l,r,.967,pi/2),(r,rows[-1][0],-pi/2,pi/2)]:
            strip('Engine cover',[[skin(x,t) for t in span(u,v,26 if v-u>2 else 10)] for x in span(m,n,23)],'coat','engine')
        def panel(u,v,d=0):return skin(l+.018+(r-l-.036)*u,low+.035+(.901-low)*v,d)
        k='inspection_'+tag
        p,q=panel(0,1,.064),panel(1,1,.064)
        joint(k,p,p-q,rad(j*79),'engine_access','engine')
        sheet('Inspection',panel,'coat','engine',k,22,16)
        sheet('Fire blanket',lambda u,v:panel(.021+.958*u,.049+.913*v,-.016),'silvergrey','engine',k,14,11)
        sill(panel,'Seal','engine',k)
        for x in (.064,.901):
            rod('Hinge arm',panel(x,.938),p.lerp(q,x),.012,'steel','engine',k)
            rail('Fastener',edge(panel,x-.021,.097,x+.022,.097,3,.011),.012,'steel','engine',k)
        if a:
            for x in (.237,.711):
                sheet('Vent',lambda u,v:panel(x+.046*u,.239+.431*v,.006),'graphite','engine',k,4,8)
        else:
            sheet('Intake',lambda u,v:panel(.196+.197*u,.127+.858*v,.008),'ink','engine',k,14,14)
            for x in span(.201,.39,11):
                rail('Grill',edge(panel,x,.135,x,.98,12,.011),.004,'silvergrey','engine',k)
        for t in (l-.123,l-.229,l-.335):
            rail('Louver',[skin(t-.056*v,.053+v*.482,.007) for v in span(0,1,12)],.021,'graphite','engine')
        y=.249 if a else 0
        if a or j>0:
            def center(u):return P(l+(r-l)*u,j*y,z)
            for t,b,w,col in [(-.121,.156,.143,'graphite'),(.147,.312,.2,'steel'),
                               (.296,.513,.188,'silvergrey'),(.499,.846,.214,'graphite'),(.831,1.131,.166,'steel')]:
                rod('PW207C' if a else 'PT6B',center(t),center(b),w,col,'engine',None,29)
            for x in (.17,.273,.535,.784):
                rod('Band',center(x),center(x+.026),.219,'silver','engine',None,28)
            for x in (.087,.874):
                pad('Engine mount',center(x)-U*.188,F,Y,U,.029,.201,.087,'steel','engine')
        for x in (l+.271,l+.699):
            rail('Line',[P(x+.054*t,j*(y+.229*sin(t)),z+.226*cos(t)) for t in span(.374,2.67,15)],
                 .012,'saffron','engine')
        rod('Pump',P(l+.331,j*(y+.172),z-.073),P(l+.604,j*(y+.172),z-.073),.068,'ruby','engine',None,19)
        rail('Fuel hose',[P(l+t,j*(y+b),z+d) for t,b,d in
            [(.563,.198,-.075),(.635,.234,-.036),(.658,.224,.106),(.981,.223,.131),(1.004,.175,.095)]],.012,'steel','engine')
        W=.197 if a else .129
        mid=P(6.178,.66*j,2.363) if a else P(5.584,.543*j,2.321)
        axis=(-F+Y*j*(.557 if a else .956)+U*(.392 if a else -.257)).normalized()
        B=U.cross(axis).normalized()
        C=axis.cross(B)
        strip('Tailpipe',[[mid+x*axis+(B*cos(t)+C*sin(t))*W*b for t in span(0,tau,36)[:-1]] for x,b in
              [(-.741,.62),(-.465,.776),(-.27,.912),(-.124,.967),(-.018,1),(.002,.982),
               (.002,.921),(-.146,.863),(-.204,.826)]],'silvergrey','engine',closed=True)
        rod('Exhaust core',mid-axis*.192,mid-axis*.079,.89*W,'ink','engine',None,32)
    for x in (l-.032,r+.028):
        pad('Bulkhead',P(x,0,z-.046),F,Y,U,.021,.498 if a else .26,.211,'graphite','engine')
    return P(l+.57,.609 if a else .46,z)


def fit(h,anchors):
    T,S=tail(h)
    anchors.update(vstab=T,hstab=S,wing=main(h),engine=deck(h))
