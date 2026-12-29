"""High-mounted An-32 AI-20 and An-132D PW150A external installations.
Shared wing and well datum. Stations are measured aft from the nose in m.
"""
from airframe_parts import *
from build_an8 import rail,curve

def P(s,y,h):return Vector((d.X(s),y,h))

def rotor(tag,s,y,z,pw,reverse=False,*,classic=False):
    k='prop_'+tag
    p=P(s,y,z)
    spin(k,p,(-1,0,0),269 if pw else 226,'engine')
    spinner=([(-.488,.004),(-.441,.12),(-.283,.234),(-.149,.295),(.122,.329),(.302,.334)]
          if pw else [(-.729,.003),(-.687,.096),(-.455,.243),(-.292,.33),(.084,.382),(.321,.377)])
    for a,b,m in ((spinner[0][0],.235,'gasket' if pw else 'graphite'),(.235,spinner[-1][0],'steel')):
        strip('AV hub',[[P(s+u,y+r*cos(t),z+r*sin(t)) for t in span(0,tau,49)[:-1]]
             for u in span(a,b,26) for r in [curve(spinner,u)]],m,'engine',k,True,True)
    count=4 if classic else 6 if pw else 4
    radius=1.98 if classic else 2.0575 if pw else 2.35
    root=.326 if pw else .391
    for i in range(count):
        a=tau*i/count+rad(17 if pw else 42)
        axis=Vector((0,cos(a),sin(a)))
        key=k+'_'+str(i)
        parent=k
        if reverse:
            parent=k+'_beta_'+str(i)
            joint(parent,p,axis,rad(39),'reverse','engine',k)
            rod('Pitch bearing',p+axis*.203,p+axis*.263,.088,'steel','engine',parent)
        joint(key,p,axis,rad(-61 if pw else -57),'pitch','engine',parent)
        rod('Blade cuff',p+axis*(root-.087),p+axis*(root+.091),.079 if pw else .096,'steel','engine',key,24)
        # Keep the blade tip on its specified circle even with the R408
        # sweep. Chord and twist are visual fits, not airfoil design data.
        def row(f):
            twist=rad(curve([(.17,49),(.41,32),(.79,18),(1,13)],f))
            if classic:
                chord=curve([(.16,.074),(.38,.146),(.73,.143),(.965,.096),(1,.079)],f)
                sweep=.018*f
            elif pw:
                chord=curve([(.16,.068),(.314,.127),(.523,.148),(.83,.134),(.984,.088),(1,.021)],f)
                sweep=curve([(.16,0),(.396,-.039),(.759,-.021),(.906,.036),(1,.125)],f)
            else:
                chord=curve([(.16,.072),(.365,.162),(.59,.17),(.896,.121),(.976,.082),(1,.003)],f)
                sweep=.014*f
            def xyz(t):
                a,b=chord*cos(t),chord*.13*sin(t)
                u=sweep+a*cos(twist)-b*sin(twist)
                r=math.sqrt((f*radius)**2-u*u)
                return P(s+a*sin(twist)+b*cos(twist),y+r*axis.y+u*axis.z,z+r*axis.z-u*axis.y)
            return [xyz(t) for t in span(0,tau,22)[:-1]]
        for a,b,mat,n in (((.352 if reverse else root)/radius,.239,'steel',7),(.239,.951,'dark' if pw else 'blade',32),(.951,1,'gold',12)):
            strip('Swept blade' if pw else 'AV blade',[row(v) for v in span(a,b,n)],mat,'engine',key,True,True)

def installation(j,tag,s,y,z,pw,lo,hi,half,floor):
    rotor(tag,s,y,z,pw)
    # Fixed lower well. Its crown passes inside the elevated engine
    # saddle but leaves the complete wheel envelope open underneath.
    sections=([(s+1.016,.104,2.746,3.126),(s+1.313,.423,2.338,3.612),
               (lo,.807,1.917,3.777),(lo+1.144,.861,1.917,3.858),
               (hi,.796,1.917,3.701),(11.78,.763,1.97,3.582),
               (12.921,.62,2.169,3.421),(13.468,.279,2.262,3.278)]
        if pw else [(s+.514,.087,3.185,3.461),(s+.627,.324,2.915,3.608),
               (s+.816,.466,2.606,3.657),(s+1.152,.572,2.313,3.715),
               (s+1.58,.693,2.053,3.753),
               (lo,.749,1.917,3.795),(lo+1.127,.786,1.917,3.816),
               (hi,.762,1.917,3.757),(11.817,.68,1.994,3.568),
               (12.788,.434,2.116,3.389),(13.194,.293,2.321,3.07)])
    assert all(a[0]<b[0] for a,b in zip(sections,sections[1:]))
    def pod(v,t):
        w,l,h=c.profile(sections,v)
        q=math.copysign(abs(cos(t))**.727,cos(t))
        r=math.copysign(abs(sin(t))**(.169 if sin(t)<0 else .71),sin(t))
        return P(v,y+w*q,(h+l)/2+(h-l)*.5*r)
    for u,v in ((sections[0][0],lo),(hi,sections[-1][0])):
        strip('Nacelle',[[pod(x,t) for t in span(0,tau,59)[:-1]] for x in span(u,v,31)],
               'white' if pw else 'alloy','engine',None,True,False)
        x=u if v==lo else v
        strip('Pod end',[[pod(x,t),pod(x,-t)] for t in span(.001,pi-.001,36)],
              'alloy','engine')
    for sign in (-1,1):
        def edge(x):
            w=c.profile(sections,x)[0]
            a=math.acos((half/w)**(1/.727))
            return [P(x,y+sign*half,floor(x,half))]+[pod(x,t if sign==1 else pi-t)
                        for t in span(-a,pi/2,39)]
        strip('Nacelle',[edge(x) for x in span(lo,hi,33)],'white' if pw else 'alloy','engine')
        for x in (lo,hi):
            def rim(u):
                w=c.profile(sections,x)[0]
                a=math.acos((u/w)**(1/.727))
                return [pod(x,-a if sign==1 else pi+a), P(x,y+sign*u,floor(x,u))]
            strip('Lip',[rim(u) for u in span(0,half,21)],'alloy','engine')
    if not pw:
        for sign in (-1,1):
            for x in (s+1.62,lo+.362,hi+.201):
                rail('Case seam',[pod(x,t if sign==1 else pi-t)+Vector((0,sign*.006,0))
                      for t in span(-.677,.641,41)],.008,'steel','engine')
            strip('Oil line trim',[[pod(x,t if sign==1 else pi-t)+Vector((0,sign*.009,0))
                   for t in (.474,.551)] for x in span(s+1.286,hi+.218,55)],'graphite','engine')
        for v in span(lo+.048,lo+.272,4):
            rail('Cooler gill',[pod(v,t if j>0 else pi-t)+Vector((0,j*.01,0))
                   for t in span(-.198,.084,14)],.014,'steel','engine')
    # Cowling forward section has a removable crown. The two outlines
    # diverge towards the wing. The AI-20 exhaust runs over the wing,
    # the PW150 has a side outlet and a much shorter aft fairing.
    casing=([(.331,.362,-.475,.378),(.536,.55,-.87,.471),(.982,.722,-1.19,.552),
                (1.823,.801,-1.371,.608),(2.699,.841,-1.405,.575),(3.871,.754,-1.236,.407),
                (4.917,.589,-.96,.138),(5.614,.221,-.75,-.216)]
          if pw else [(.35,.406,-.459,.395),(.491,.528,-.613,.477),
                (.871,.657,-.848,.608),(1.346,.706,-1.04,.662),(2.283,.702,-1.112,.647),
                (3.326,.637,-1.09,.523),(4.348,.533,-.878,.326),
                (5.416,.354,-.606,.127),(6.356,.261,-.448,.052)])
    def shell(u,t,h=0):
        w,l,v=c.profile(casing,u)
        # Nothing on the underside of the engine can close off the
        # visible wheel cavity. Rise to meet the well roof at its front.
        l=max(l,3.328-z-.95*max(0,lo-s-u)**2)
        return P(s+u,y+(w+h)*cos(t),z+(l+v)*.5+((v-l)*.5+h)*sin(t))
    a,b=(.665,1.701) if pw else (.742,1.988)
    for u,v in ((casing[0][0],a),(b,casing[-1][0])):
        strip('Engine housing',[[shell(x,t) for t in span(0,tau,57)[:-1]] for x in span(u,v,47)],
              'white' if pw or u==b else 'steel','engine',None,True,True)
    strip('Lower case',[[shell(v,t) for t in span(-pi-.145,.145,42)]
              for v in span(a,b,27)],'white' if pw else 'alloy','engine')
    key='hood_'+tag
    p,q=(P(s+u,y-j*.843,z-.026) for u in (a,b))
    joint(key,p,q-p,rad(107),'engine_access','engine',probe=shell((a+b)/2,pi/2),want=(0,0,1))
    strip('Cowl',[[shell(x,t,h) for h,ts in ((0,span(.173,pi-.173,43)),(-.026,span(pi-.173,.173,43)))
                for t in ts] for x in span(a+.014,b-.015,27)],'white','engine',key,True,True)
    for n in (.111,.778):
        v=a+(b-a)*n
        rod('Cowl pin',p.lerp(q,n),p.lerp(q,n+.084),.029,'steel','engine',key)
        rod('Cowl lug',p.lerp(q,n),shell(v,.248 if j<0 else pi-.248),.016,'steel','engine',key)
        for sign in (-1,1):
            u=.305 if sign>0 else pi-.305
            rail('Latch',[shell(v+h,u,.006) for h in (0,.039,.08)],.014,'slate','engine',key)
    def drum(u,v,r,m):
        rod('Reducer',P(s+u,y,z-.115),P(s+v,y,z-.115),r,m,'engine',None,42)
    for u,v,r,m in ((.353,.766,.251,'chrome'),(.762,1.36,.373,'steel'),(1.36,b+.071,.417,'dusk')):drum(u,v,r,m)
    for v in span(a+.148,b-.089,9):drum(v,v+.028,.421,'steel' if pw else 'chrome')
    for v in span(-.298,.301,7):
        rail('Fuel manifold',[P(s+a+.148,y+v,z+.134),P(s+a+.199,y+v,z+.324),
             P(s+b-.346,y+v+.04,z+.326),P(s+b-.197,y+v,z+.178)],.021,'warm' if v<0 else 'chrome','engine')
    for v in (b+.081,b+.839,b+1.618):
        rail('Firewall',[shell(v,t,.006) for t in span(-.41,pi+.41,53)],.006,'steel','engine')
    # Annular lip with a dark recessed opening and splitter.
    for h,w,r in ([(-.68,.39,.154),(-.981,.299,.129)] if pw else [(-.713,.378,.163)]):
        def scoop(v,t,q):
            return P(s+v,y+w*q*cos(t),z+h+q*r*sin(t))
        strip('Intake lip',[[scoop(v,t,q) for t in span(0,tau,41)[:-1]]
              for v,q in ((.876,1.226),(.583,1.119),(.454,.992),(.427,.917),(.447,.795),(.562,.749))],
              'white' if pw else 'alloy','engine',None,True)
        strip('Intake throat',[[scoop(.475,t,q) for t in span(0,tau,41)[:-1]] for q in (.002,.813)],
              'dark','engine',None,True)
        if not pw:rod('Splitter',P(s+.436,y,z+h-r),P(s+.436,y,z+h+r),.024,'steel','engine')
    if pw:
        def pipe(u,r,t):
            return P(s+2.343+u*.71+r*.773*cos(t),y+j*(.832+u*.476-r*.552*cos(t)),z-.748-.337*u+r*sin(t))
    else:
        def pipe(u,r,t):
            return P(s+5.589+u*.919,y+r*cos(t),z-.179+r*sin(t))
    strip('Tailpipe',[[pipe(u,r,t) for t in span(0,tau,47)[:-1]]
           for u,r in ((0,.266),(.483,.277),(.845,.249),(1,.228),(1,.198),(.681,.191))],
           'warm' if pw else 'steel','engine',None,True)
    strip('Exhaust core',[[pipe(.917,r,t) for t in span(0,tau,47)[:-1]] for r in (.201,.001)],
          'dark','engine',None,True)
    if j<0:
        # APU duct, aft starboard. Does not extend into the undercarriage.
        for v in (11.775,11.892,12.009,12.126):
            rail('Vent',[pod(v,t)+Vector((0,-.01,0)) for t in span(pi-.123,pi+.239,13)],.024,'graphite','engine')
        end=13.635 if pw else 13.418
        rod('Auxiliary pipe',P(12.871,y,2.693),P(end,y,2.693),.219,'steel','engine',None,35)
        rod('Auxiliary core',P(end,y,2.693),P(end+.008,y,2.693),.196,'ink','engine',None,35)
