"""DHC-6-400. GA drawing and PSM 1-64-POH §§7.17–18. A9EA stops."""
from otter_frame import *
from an28_surfaces import loft,tabrow,rodfoil
W,HT,VT,WT='wing','hstab','vstab','wingtip'
ROOT,BREAK,SPLIT,LAST=.967,2.844,5.946,9.526
CHORD=1.983
def datum(y):return 2.974+math.tan(rad(3))*max(y-BREAK,0)
def wing(j,t):
    def pt(y,f,h=0):
        return P(5.287+CHORD*f,j*y,datum(y)+CHORD*.032*(.32-f)+h)
    def skin(y,x,l):
        return pt(y,x,CHORD*(.071*x*(1-x)+l*max(.001,d.naca(x,.157))))
    def row(y,a,b,fun=skin):return tabrow(lambda x,l:fun(y,x,l),a,b,30)
    loft('Wing centre',[row(y,.0001,1) for y in span(0,ROOT,10)],'royal')
    for a,b in [(ROOT,BREAK),(BREAK,LAST)]:
        for lo,hi,col in [(0,.067,'prop'),(.067,.684,'royal')]:
            loft('Spar box',[row(y,lo,hi) for y in span(a,b,13)],col)
        strip('Wing underside',[[skin(y,x,-1)-Z*.002 for x in ease(.068,.683,28)] for y in (a,b)],'pearl',W)
        for i in range(1,6):
            y=mix(a,b,i/6)
            strip('Rib station',[[skin(s,f,1)+Z*.0011 for f in ease(.068,.682,22)] for s in [y-.002,y+.002]],'navy',W)
    # Off-centre strut, faired knuckles and forward spar tie.
    a=P(6.222,1.012*j,1.149)
    b=pt(5.943,.374,-.105)
    rodfoil('Lift strut',a,b,.143,.038,'pearl')
    for p in (a,b):
        oval('Strut boot',p,(.167,.121,.079),'pearl',W)
        boss('Strut pin',p-Z*.038,X,.032,.303,'metal',part=W)
    for i in [0,1]:
        y=3.537+.202*i
        oval('Lamp rim',pt(y,.017),(.068,.104,.079),'steel',W)
        oval('Landing light',pt(y,.012),(.061,.085,.062),'lamp',W)
    # Fence at 80% of semispan and elliptical cap. Keep all lights in span.
    def fence(x,l):
        return skin(7.925,x,l)+Z*l*(.08*(1-x/.659)+.018)
    loft('Fence',[[q+Y*f for q in tabrow(fence,.0001,.653,33)] for f in (-.006,.006)],'royal',WT)
    end=B/2
    def tip(y,x,l):
        f=(y-LAST)/(end-LAST)
        h=math.sqrt(1-.9995*f*f)
        return pt(y,.276+(x-.276)*h,CHORD*(.073*x*(1-x)+l*max(.001,d.naca(x,.149)))*h)
    loft('Rounded tip',[row(y,.0001,.988,tip) for y in ease(LAST,end,28)],'royal',WT)
    p=pt(9.801,.063)
    oval('Position socket',p,(.103,.071,.043),'metal',WT)
    oval('Position light',p+Y*.059*j,(.066,.038,.038),'maple' if j>0 else 'green',WT)

    # Two distinct hinge lines with offset brackets on each panel.
    # The axis stays straight across the engine station on the inboard pair.
    for outer,lo,hi in [(False,ROOT+.027,SPLIT-.014),(True,SPLIT+.014,LAST-.018)]:
        k='droop_'+t if outer else 'fore_'+t
        q='aileron_'+t if outer else 'flap_'+t
        h=lambda y:pt(y,.709,-.158)
        r=lambda y:pt(y,.844,-.004) if outer else pt(y,.864,-.101)
        u=(h(hi)-h(lo)).normalized()*j
        joint(k,h(lo),u,rad(-26 if outer else -40),'flaps',W)
        if outer:
            motion=[(-1,1 if j==1 else -16/17.5),(0,0),(1,-16/17.5 if j==1 else 1)]
            joint(q,r(lo),u,rad(17.5),'ailerons',W,k,motion=motion)
        else:joint(q,r(lo),u,rad(-22.5),'flaps',W,k)
        def aft(y,x,l,a):
            f=clamp((x-a)/.05)
            return pt(y,x,CHORD*(.07*x*(1-x)+l*(.0016+d.naca(x,.142)*math.sqrt(f*(2-f)))))
        def panel(name,a,b,start,stop,key):
            mid=sorted(set([*span(a,b,9)]+([BREAK] if a<BREAK<b else [])))
            loft(name,[row(y,start,stop,lambda y,x,l:aft(y,x,l,start)) for y in mid],'pearl',W,key)
            strip('Upper paint',[[aft(y,x,1,start)+Z*.0015 for x in ease(start+.001,stop,30)] for y in mid],
                  'royal',W,key)
        panel('Fore flap',lo,hi,.694,.831 if outer else .845,k)
        if not outer:panel('Trailing flap',lo,hi,.855,1,q)
        else:
            ranges=[(lo,6.178,None),(6.178,7.114,'geared'),(7.114,8.819,None)]
            ranges.extend([(8.819,9.422,'manual'),(9.422,hi,None)] if j>0 else [(8.819,hi,None)])
            for a,b,fn in ranges:
                panel('Aileron',a,b,.857,.942 if fn else 1,q)
                if not fn:continue
                m='aileron_geared_'+t if fn=='geared' else 'roll_tab'
                if fn=='geared':
                    # Track differential roll with a reversed axis. Droop is
                    # inherited from the carrier, not re-applied to the tab.
                    joint(m,pt(a,.951),u,rad(-17.5),'ailerons',W,q,motion=motion)
                else:joint(m,pt(a,.951),u,rad(15),'roll_trim',W,q,motion=[(-1,-1),(0,0),(1,1)])
                panel('Roll tab',a+.009,b-.009,.958,1,m)
                for y in [a+.041,b-.041]:
                    boss('Roll pin',pt(y,.951),u,.004,.027,'metal',m,W)
                    pin('Tab lug',pt(y,.935),pt(y,.951),.004,'steel',q,W)
        # Five rear-spar hanger stations per wing (Viking §6).
        for y in ([6.326,9.219] if outer else [1.38,3.287,5.551]):
            def hinge(v,root,arm,parent,child):
                boss('Pivot',v,u,.012,.068,'steel',child,W)
                for sign in [-1,1]:
                    m=v+sign*u*.025
                    pin('Bracket',m,root+sign*u*.025,.009,'metal',parent,W)
                    pin('Brace',m,root+sign*u*.025+X*.066,.008,'dural',parent,W)
                pin('Swing arm',v,arm,.01,'steel',child,W)
            hinge(h(y),pt(y,.655,-.061),pt(y,.741,-.04),None,k)
            hinge(r(y),pt(y,.822,-.016),pt(y,.891,-.015),k,q)

def install():
    for j,t in SIDES:
        wing(j,t)
        stabilizer(j,t)
    vertical()
    anniversary()

def stabilizer(j,t):
    # Horizontal surface at the fin. Separate horns, hinge sockets and tabs.
    def hp(s,y,h=0):return P(s,j*y,3.019+h)
    def fixed(y,g):
        return tabrow(lambda x,l:hp(13.107+.826*x,y,l*g*(.001+1.489*d.naca(x*.554,.109))),0,1,36)
    loft('Tailplane',[fixed(a,f) for a,f in [(0,1),(1,1),(2.213,1),(2.892,1)]],'royal',HT)
    strip('Tail boot',[[hp(13.107+.826*x,y,l*(.004+1.489*d.naca(x*.554,.109))) for l in (1,-1)
           for x in ease(0,.147,16)[::-l]] for y in (0,2.892)],'prop',HT)
    loft('Tail tip',[fixed(2.892+.091*sin(a),.789+.211*cos(a)) for a in span(0,pi/2,24)],'royal',HT)
    k='elev_'+t
    joint(k,hp(13.961,.366),Y,rad(25),'elevators',HT,motion=[(-1,-16/25),(0,0),(1,1)])
    def leaf(y,end=14.587):
        return tabrow(lambda s,l:hp(s,y,l*(.003+.061*(1-((s-14.016)/.583)**2)*
               min(1,math.sqrt(max(0,(s-13.996)/.035))))),13.996,end,32)
    for a,b,h in [(.365,.69,14.587),(.69,2.524,14.411),(2.524,2.997,14.587)]:
        loft('Elevator',[leaf(y,h) for y in span(a,b,8)],'royal',HT,k)
    # Outboard balance horn extends ahead of the pivot, beside the tip.
    def horn(y,scale):
        return tabrow(lambda x,l:hp(13.318+x*1.254,y,scale*l*(.003+1.26*d.naca(x,.106))),0,1,38)
    loft('Elevator horn',[horn(y,v) for y,v in [(3.008,.841),(3.049,.824),(3.096,.776),
         (3.127,.692),(3.14,.507),(3.145,.157)]],'royal',HT,k)
    pin('Horn spar',hp(14.17,2.898),hp(14.17,3.064),.021,'metal',k,HT)
    for y in [.455,1.725,2.857]:
        q=hp(13.961,y)
        boss('Elevator pin',q,Y,.016,.096,'metal',k,HT)
        pin('Elevator arm',q,q-.091*X,.011,'metal',k,HT)
        for l in [-.038,.038]:pin('Elevator clevis',q+l*Y,q+l*Y+.08*X,.012,'dural',part=HT)
    tab='trim_'+t
    if j>0:joint(tab,hp(14.429,.7),Y,rad(20),'trim',HT,k,motion=[(-1,-1.25),(0,0),(1,1)])
    else:joint(tab,hp(14.429,.7),Y,rad(24),'flaps',HT,k)
    # Right-hand flap interconnect has a -12 deg rig angle at clean.
    ang=Matrix.Rotation(rad(0 if j>0 else -12),3,Y)
    def striprow(y):
        return tabrow(lambda x,l:hp(14.429,y)+ang@(-X*x+Z*l*(.019-.082*x)),.017,.164)
    loft('Elevator tab',[striprow(y) for y in span(.699,2.515,8)],'royal',HT,tab)
    for y in [.752,2.461]:
        q=hp(14.429,y)
        boss('Trim pin',q,Y,.007,.051,'dural',tab,HT)
        pin('Trim rod',q,q-X*.034,.005,'dural',tab,HT)
        pin('Trim socket',q+Y*.018,q+Y*.018+X*.061,.006,'metal',k,HT)

def hinge(z):return 14.021+.263*(z-2.01)
def edge(z):return 15.143+.627*(z-2.021)/3.896
def lead(z):
    return c.profile([(1.907,13.722),(2.138,13.441),(2.545,11.615),(2.758,11.946),
          (2.878,12.348),(3.28,12.669),(4.725,13.531),(5.787,14.094),(5.894,14.191),
          (5.935,14.301)],z)[0]
def back(z):return hinge(z)-(.026 if z<5.558 else .422)
def front(z):return hinge(z)+(.020 if z<5.573 else -.361)
def fin(j,x,z,ang=0):
    s=lead(z)
    ch=edge(z)-s
    f=clamp((x-s)/ch)
    return P(x,j*(.003+d.naca(f,.093)*ch+ang),z)
def vertical():
    def web(z,y):
        return tabrow(lambda x,j:fin(j,x,z),lead(z)+.0001,y,31)
    for a,b in [(1.927,5.557),(5.558,5.906)]:
        loft('Vertical fin',[web(z,back(z)) for z in span(a,b,math.ceil(36*(b-a)))],'royal',VT)
    k='rudder'
    u=(P(hinge(4),0,4)-P(hinge(2),0,2)).normalized()
    joint(k,P(hinge(2),0,2),u,rad(21),'rudder',VT,motion=[(-1,-17/21),(0,0),(1,1)])
    def rudder_row(z,a,b):
        return tabrow(lambda x,j:fin(j,x,z),a,b,32)
    for a,b,cut in [(2.003,2.284,0),(2.284,3.891,.183),(3.891,3.96,0),(3.96,5.377,.183),
                     (5.377,5.572,0),(5.573,5.917,0)]:
        zs=span(a,b,max(6,round((b-a)*26)))
        def row(z):
            start=front(z)
            stop=edge(z)-cut
            if a==2.003:stop=mix(start+.113,stop,(z-2.003)/.281)
            if a==5.377 and z>5.57:start=hinge(z)+.020
            return rudder_row(z,start,stop)
        loft('Rudder',[row(z) for z in zs],'royal' if a>5.5 else 'pearl',VT,k)
    # Recessed nose on the rudder ahead of the ribbed skin. Keep the
    # knuckle clear at both stops, including the balance above the post.
    def nose(z):
        return [P(hinge(z)+.026-.03*cos(a),.034*sin(a),z) for a in span(-pi/2,pi/2,24)]
    for a,b in [(2.053,2.154),(2.292,3.276),(3.414,5.195),(5.333,5.548)]:
        strip('Rudder leading edge',[nose(z) for z in span(a,b,20)],'dural',VT,k)
    for z in [2.223,3.345,5.264]:
        q=P(hinge(z),0,z)
        boss('Rudder pin',q,u,.017,.11,'steel',k,VT)
        pin('Rudder arm',q,q-.081*X,.015,'steel',k,VT)
        for v in [-1,1]:
            a=q+u*.042*v
            pin('Fin socket',a,a+X*.094,.012,'metal',part=VT)
    for lo,hi,name in [(2.295,3.879,'yaw_link'),(3.974,5.362,'yaw_tab')]:
        p=P(edge(lo)-.155,0,lo)
        a=P(edge(hi)-.155,0,hi)
        if lo<3:joint(name,p,a-p,rad(-10),'rudder',VT,k,motion=[(-1,-.55),(0,0),(1,1)])
        else:joint(name,p,a-p,rad(25),'yaw_trim',VT,k,motion=[(-1,-1),(0,0),(1,1)])
        loft('Rudder tab',[rudder_row(z,edge(z)-.135,edge(z)) for z in span(lo,hi,24)],'pearl',VT,name)
        for z in (lo+.083,hi-.083):
            q=P(edge(z)-.154,0,z)
            boss('Yaw pin',q,a-p,.006,.081,'steel',name,VT)
            pin('Yaw bar',q,q-X*.031,.005,'metal',name,VT)
            pin('Yaw lug',q+u*.023,q+u*.023+.049*X,.005,'metal',k,VT)
    for j,t in SIDES:
        for z in span(2.31,5.514,41):
            loft('Rudder rib',[[fin(j,x,z,.001)+.003*(Y*cos(l)+Z*sin(l)) for l in span(0,tau,9)[:-1]]
                 for x in span(front(z)+.013,edge(z)-.196,14)],'dural',VT,k)
    lamp=P(14.311,0,5.904)
    oval('Beacon base',lamp,(.075,.053,.023),'metal',VT)
    oval('Beacon',lamp+Z*.013,(.048,.045,.023),'maple',VT)

def anniversary():
    # C-GVKI in June 2015. Split the painted field at the actual rudder cut.
    # Drawn in local surface coordinates so no pixels or meshes bridge the gap.
    half=[(.0,1.02),(.162,.721),(.347,.808),(.255,.276),(.498,.527),
          (.563,.386),(.798,.426),(.708,.169),(.831,.117),(.445,-.217),
          (.502,-.376),(.036,-.302),(.049,-.765)]
    boundary=half+[(-x,z) for x,z in half[:0:-1]]+[half[0]]
    def mid(z):return 14.238+.239*(z-4.031)
    def stripe(z):return 13.277+.053*(z-3.437)+.307*(z-3.437)**2
    for j,t in SIDES:
        strip('Tail sweep',[[fin(j,x,z,.003) for x in span(stripe(z),back(z),20)]
            for z in span(3.109,5.292,49)],'pearl',VT)
        for movable in [False,True]:
            key='rudder' if movable else None
            def clip(z,a,b):
                if movable:return max(a,front(z)+.002),min(b,edge(z)-.193)
                return max(a,stripe(z)),min(b,back(z)-.002)
            verts,faces=[],[]
            for i,z in enumerate(span(3.22,5.411,23)):
                for n in range(20):
                    x=13.24+.102*n+.042*(i%2)
                    a,b=clip(z,-10,40)
                    r=.023+.019*math.sin(pi*i/24)
                    if x-r<a+.021 or x+r>b-.017 or (movable and z>5.284) or (not movable and z>5.229):continue
                    first=len(verts)
                    verts.extend(fin(j,x+r*cos(a),z+r*sin(a),.008) for a in span(0,tau,10)[:-1])
                    faces.append(tuple(range(first,first+10)))
            mesh('Anniversary dots',verts,faces,'gold',VT,key)
            for scale,offset,col in [(1.054,.011,'pearl'),(1,.014,'maple')]:
                verts,faces=[],[]
                stops=sorted(set(z for _,z in half))
                for lo,hi in zip(stops,stops[1:]):
                    centre=(hi+lo)*.5
                    cuts=[lambda u,a=a,b=b,c=c,e=e:mix(a,c,(u-b)/(e-b))
                          for (a,b),(c,e) in zip(boundary,boundary[1:]) if min(b,e)<centre<max(b,e)]
                    cuts.sort(key=lambda fn:fn(centre))
                    for a,b in zip(cuts[0::2],cuts[1::2]):
                        old=None
                        for u in span(lo+.00001,hi-.00001,max(5,round(50*(hi-lo)))):
                            z=4.031+scale*u
                            l,r=clip(z,mid(z)+a(u)*scale,mid(z)+b(u)*scale)
                            if r<l+.0001:
                                old=None
                                continue
                            m=len(verts)
                            verts.extend(fin(j,x,z,offset) for x in span(l,r,8))
                            if old is not None:faces.extend((i,i+1,i+10,i+9) for i in range(old,old+8))
                            old=m
                mesh('Canada maple',verts,faces,col,VT,key)
        for text,x,z,w,h in [('Made',14.234,4.306,.427,.128),('in',14.184,4.135,.143,.124),
                  ('Canada',14.091,3.939,.586,.137)]:
            stencil(text,lambda u,v:fin(j,x+j*w*(u-.5),z+h*v,.019),'pearl',VT)
