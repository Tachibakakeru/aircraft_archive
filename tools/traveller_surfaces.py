"""P2012 high wing, low tail. Distances aft of nose and from centreline in m.
Use actual area to solve for tip chord. STOL stations from Tecnam plan view.
"""
from traveller_frame import *
import traveller_frame as g
from an28_surfaces import loft,tabrow
W,HT,VT,WT='wing','hstab','vstab','wingtip'
def plan(stol):
    end,area,chord,brk,ail,le=(8.30,30.60,2.018,4.16,6.12,4.294) if stol else (7,25.40,1.969,3.21,4.979,4.335)
    return end,brk,ail,le,chord,(area-chord*(end+brk))/(end-brk)
def wing(j,t):
    stol=g.STOL
    end,brk,ail,le,root,tip=plan(stol)
    last=end-(.354 if stol else .319)
    def q(y):return clamp((y-brk)/(end-brk))
    def chord(y):return mix(root,tip,q(y))
    def leading(y):return le+.149*q(y)
    def pt(y,x,h=0):
        return P(leading(y)+chord(y)*x,j*y,2.365+.0244*max(0,y-2.869)+.053*(.34-x)+h)
    def top(y,x,l):
        return pt(y,x,chord(y)*(.081*x*(1-x)+l*(.0012+d.naca(x,.154-.047*q(y)))))
    def row(y,a,b,fun=top):
        return tabrow(lambda x,l:fun(y,x,l),a,b,29)
    loft('Wing centre',[row(y,.00001,1) for y in span(0,.874,10)],'pearl')
    # Flap cutouts on BOTH sides of the nacelle and another break at taper.
    for a,b,stop in [(.874,1.895,.778),(1.895,2.595,.778),(2.595,brk,.778),(brk,ail,.778),(ail,last,.744)]:
        inside=a==1.895
        for f,h,col in ([(.079,stop,'pearl')] if inside else [(.00001,.034,'graphite'),(.034,.058,'metal'),(.058,stop,'pearl')]):
            loft('Spar box',[row(y,f,h) for y in span(a,b,19)],col)
        if inside:continue
        for y in span(a+.062,b-.048,6):
            strip('Skin splice',[[top(v,f,1)+Z*.0014 for f in ease(.059,stop-.002,19)] for v in (y-.0017,y+.0017)],'ice',W)
    def cap(y,x,l):
        f=(y-last)/(end-last)
        h=math.sqrt(1-.995*f*f)
        return pt(y,.906+(x-.906)*(.612+.388*h),chord(y)*(.069*x*(1-x)+l*(.001+d.naca(x,.11)))*h+.142*f**2.71)
    loft('Rounded tip',[row(y,.00001,1,cap) for y in ease(last,end,36)],'pearl',WT)
    p=pt(last-.049,.033)
    oval('Lens',p,(.068,.124,.037),'graphite',WT)
    for dy in [-.063,.063]:
        oval('Wing light',p+X*.055+Y*dy,(.024,.044,.02),'lamp' if dy<0 else ('maple' if j>0 else 'green'),WT)
    for y in (brk-.37,brk+.181):
        boss('Fuel filler',top(y,.393,1),Z,.048,.006,'metal',part=W)
        boss('Fuel cap',top(y,.393,1)+Z*.005,Z,.033,.004,'ice',part=W)
    for y in (brk-.111,ail-.097):
        pin('Flap reference probe',pt(y,.576,-.048),pt(y,.64,-.232),.013,'dural',part=W)
    for i,(start,stop) in enumerate([(.896,1.806),(2.683,brk-.015),(brk+.015,ail-.018),(ail+.017,last-.015)]):
        outer=i==3
        k=('aileron_' if outer else 'flap_'+str(i)+'_')+t
        ratio=.761 if outer else .791
        def pivot(y):return pt(y,.752 if outer else .823,0 if outer else -.141)
        u=(pivot(stop)-pivot(start)).normalized()*j
        if outer:
            joint(k,pivot(start),u,rad(-20*j),'ailerons',W,motion=[(-1,-1 if j>0 else -.75),(0,0),(1,.75 if j>0 else 1)])
        else:joint(k,pivot(start),u,rad(-35 if stol else -30),'flaps',W)
        def tapered(y,x,l):
            f=clamp((x-ratio)/.037)
            return pt(y,x,chord(y)*(.078*x*(1-x)+l*(.0011+d.naca(x,.15-.044*q(y))*math.sqrt(f*(2-f)))))
        ranges=[(start,stop,1)]
        if j>0 and outer:ranges=[(start,start+.591,.923),(start+.591,stop,1)]
        for a,b,frac in ranges:
            loft('Aileron' if outer else 'Trailing flap',[row(y,ratio,frac,tapered) for y in span(a,b,16)],'pearl',W,k)
            if frac==1:continue
            v=(pt(b,.93)-pt(a,.93)).normalized()*j
            joint('roll_tab',pt(a,.93),v,rad(30),'roll_trim',W,k,motion=[(-1,-28/30),(0,0),(1,1)])
            loft('Roll tab',[row(y,.938,1,tapered) for y in span(a+.013,b-.013,12)],'pearl',W,'roll_tab')
            for y in [a+.088,b-.088]:
                boss('Roll pin',pt(y,.93),v,.005,.037,'metal','roll_tab',W)
                pin('Tab lug',pt(y,.91),pt(y,.93),.004,'steel',k,W)
        if outer and j<0:
            strip('Fixed tab line',[[tapered(y,x,1)+Z*.002 for x in [.922,.928]] for y in span(start,start+.591,13)],'metal',W,k)
        for y in [start+.112,stop-.112]+([(start+stop)*.5] if i>1 else []):
            p=pivot(y)
            boss('Pivot',p,u,.008,.067,'steel',k,W)
            for sign in [-1,1]:
                m=p+sign*u*.023
                if outer:
                    pin('Bracket',m,pt(y,.724)+.023*sign*u,.005,'metal',part=W)
                else:
                    loft('Bracket',[[r+u*o for r in [m,pt(y,.749,-.024)+sign*u*.023,pt(y,.689,-.038)+sign*u*.023]]
                        for o in [-.004,.004]],'pearl')
            pin('Swing arm',p,pt(y,.851,-.011),.008,'dural',k,W)
            if not outer:
                pin('Swing link',p,pt(y,.959,-.006),.008,'pearl',k,W)
                oval('Hinge cap',p,(.024,.013,.016),'pearl',W,k)
def install():
    for j,t in SIDES:
        wing(j,t)
        stabilizer(j,t)
    vertical()

def stabilizer(j,t):
    # The elevator horns extend slightly ahead of the hinge outboard.
    def hp(x,y,z=0):return P(x,j*y,1.687+.021*(x-10.66)+z)
    def nose(y):return 10.242+.172*y+.073*clamp((y-2.704)/.121)**1.72
    def point(s,y,l):
        ch=L-nose(y)
        return hp(s,y,l*(.0019+ch*d.naca(clamp((s-nose(y))/ch),.114)))
    def row(y,b,e):return tabrow(lambda x,l:point(x,y,l),b,e,29)
    for a,b in [(0,.159),(.159,2.496),(2.496,2.825)]:
        seam=lambda y:nose(y)+.101
        end=11.278 if not a else 11.339 if a<2 else 11.168
        loft('Tail boot',[row(y,nose(y),seam(y)) for y in ease(a,b,25)],'graphite',HT)
        loft('Tailplane',[row(y,seam(y),end) for y in ease(a,b,25)],'pearl',HT)
    k='elev_'+t
    up,dn=(24,11) if g.STOL else (23,13)
    joint(k,hp(11.367,.172),Y,rad(up),'elevators',HT,motion=[(-1,-dn/up),(0,0),(1,1)])
    for a,b,cut in [(.178,1.196,.108),(1.196,2.498,0)]:
        loft('Elevator',[row(y,11.389,L-cut) for y in span(a,b,13)],'pearl',HT,k)
    loft('Elevator horn',[row(y,11.213,L) for y in span(2.515,2.825,15)],'pearl',HT,k)
    pin('Horn link',hp(11.518,2.449),hp(11.518,2.558),.016,'dural',k,HT)
    for y in (.472,1.343,2.392):
        p=hp(11.367,y)
        boss('Elevator pin',p,Y,.009,.068,'metal',k,HT)
        pin('Elevator rod',p,p-.076*X,.008,'steel',k,HT)
        for q in [-.026,.026]:
            pin('Elevator clevis',p+Y*q,p+Y*q+.097*X,.007,'metal',part=HT)
    key='trim_'+t
    def tab(y):return hp(11.701,y)
    up,dn=(2,38) if g.STOL else (8,21)
    joint(key,tab(.486),Y,rad(dn),'trim',HT,k,motion=[(-1,-1),(0,0),(1,up/dn)])
    loft('Elevator tab',[row(y,11.712,L) for y in span(.193,1.181,12)],'pearl',HT,key)
    for y in [.494,1.069]:
        p=tab(y)
        boss('Trim pin',p,Y,.005,.042,'dural',key,HT)
        pin('Trim rod',p,p-.032*X,.004,'metal',key,HT)
        pin('Trim socket',p+.014*Y,p+.014*Y+.033*X,.004,'steel',k,HT)
def hinge(z):return 10.652+.293*(z-2.17)
def edge(z):return 11.23+.246*(z-2.17)
def lead(z):
    return c.profile([(2.099,10.694),(2.171,9.762),(2.227,8.621),(2.336,9.354),
        (2.411,9.507),(3.288,10.149),(4.257,10.887),(4.338,10.959),
        (4.385,11.039),(4.401,11.066)],z)[0]
def fin(j,s,z,o=0):
    x=lead(z)
    ch=edge(z)-x
    return P(s,j*(.004+d.naca(clamp((s-x)/ch),.101)*ch+o),z)
def vertical():
    def row(z,b,e):return tabrow(lambda x,l:fin(l,x,z),b,e,28)
    hue='claret' if g.STOL else 'ocean'
    loft('Vertical fin',[row(z,lead(z),hinge(z)-.032) for z in span(2.164,4.306,108)],hue,VT)
    loft('Vertical fin',[row(z,lead(z),edge(z)) for z in ease(4.306,4.4,24)],hue,VT)
    for j,t in SIDES:
        strip('Fin boot',[[fin(j,lead(z)+s,z,.003) for s in ease(0,.064,18)]
            for z in span(2.435,4.292,69)],'graphite',VT)
        strip('Fin trim',[[fin(j,lead(z)+s,z,.0046) for s in (.069,.089)]
            for z in span(2.442,4.248,63)],'ice',VT)
    k='rudder'
    ax=(P(hinge(3),0,3)-P(hinge(2),0,2)).normalized()
    joint(k,P(hinge(2),0,2),ax,rad(26 if g.STOL else 22),'rudder',VT,motion=[(-1,-1),(0,0),(1,1)])
    for a,b,cut in [(2.231,2.659,0),(2.659,3.517,.089),(3.517,4.284,0)]:
        loft('Rudder',[row(z,hinge(z)+.015,edge(z)-cut) for z in span(a,b,23)],hue,VT,k)
    for z in [2.396,3.261,4.112]:
        p=P(hinge(z),0,z)
        boss('Rudder pin',p,ax,.009,.075,'steel',k,VT)
        pin('Rudder arm',p,p-X*.096,.008,'metal',k,VT)
        for l in [-1,1]:
            m=p+l*.028*ax
            pin('Fin socket',m,m+X*.063,.007,'metal',part=VT)
    v=(P(edge(3),0,3)-P(edge(2),0,2)).normalized()
    name='yaw_tab'
    joint(name,P(edge(3)-.081,0,3),v,rad(6),'yaw_trim',VT,k,motion=[(-1,-1),(0,0),(1,1)])
    loft('Rudder tab',[row(z,edge(z)-.074,edge(z)) for z in span(2.676,3.498,23)],hue,VT,name)
    for z in (2.787,3.389):
        p=P(edge(z)-.081,0,z)
        boss('Yaw pin',p,v,.004,.04,'steel',name,VT)
        pin('Yaw rod',p,p-X*.027,.003,'metal',name,VT)
        pin('Yaw lug',p+v*.013,p+v*.013+.027*X,.003,'metal',k,VT)
    oval('Beacon',P(11.704,0,4.321),(.036,.026,.027),'maple',VT)
    for j,t in SIDES:
        if g.STOL:
            for key in [None,k]:
                def band(z):
                    a,b=(lead(z),hinge(z)-.036) if not key else (hinge(z)+.019,edge(z))
                    if z<2.38:a=max(9.391,a)
                    return [fin(j,x,z,.004) for x in span(a,b,23)]
                for a,b,col in [(2.177,2.461,'champagne'),(2.461,2.488,'ice')]:
                    strip('Gold sash',[band(z) for z in span(max(a,2.244 if key else 2.177),b,12)],col,VT,key)
        def label(s,z,w,h,col):
            stencil('TECNAM',lambda u,v:fin(j,s+j*(u-.5)*w+(v-.5)*.023,z+h*v,.01),col,VT)
        label(10.156,2.287,.524,.077,'prop') if g.STOL else label(10.34,2.768,.663,.135,'pearl')
        if not g.STOL:
            for i,col in enumerate(['italia','pearl','maple']):
                strip('Tricolore',[[fin(j,10.461+j*((i+f)*.062-.101+(2.67-z)*.832),z,.009) for z in span(2.563,2.693,11)] for f in (0,1)],col,VT)
