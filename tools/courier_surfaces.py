"""Cessna SkyCourier. Independent high wing and swept T tail in metres."""
from courier_frame import *
from an28_surfaces import loft,tabrow,rodfoil
W,HT,VT,WT='wing','hstab','vstab','wingtip'
ROOT,BREAK,LAST,END=1.159,7.347,10.827,B/2
TIP=1.047
CHORD=(40.97-TIP*(END-BREAK))/(END+BREAK)
def datum(y):return 3.332+.033*max(0,y-ROOT)
def wing(j,t):
    def q(y):return clamp((y-BREAK)/(END-BREAK))
    def chord(y):return mix(CHORD,TIP,q(y))
    def leading(y):return 5.765+.251*q(y)
    def pt(y,f,h=0):
        return P(leading(y)+chord(y)*f,j*y,datum(y)+.062*(.342-f)+h)
    def top(y,x,l):
        return pt(y,x,chord(y)*(.073*x*(1-x)+l*(.001+d.naca(x,.153-.045*q(y)))))
    def row(y,a,b,fun=top):
        return tabrow(lambda x,l:fun(y,x,l),a,b,32)
    loft('Wing centre',[row(y,.00001,1) for y in span(0,ROOT,10)],'pearl')
    # Upper saddle fairing over the 77-inch cargo cabin.
    table=[(3.67,.202,2.988),(4.101,.556,3.063),(4.915,.829,3.217),
        (5.514,.914,3.372),(6.439,.983,3.427),(7.541,.946,3.246),(8.201,.812,3.138),
        (8.776,.309,3.061)]
    def shoulder(s):
        w,z=c.profile(table,s)
        return [P(s,j*w*signed(cos(a),.635),2.931+(z-2.931)*signed(sin(a),.524))
            for a in span(0,pi/2,29)]
    strip('Shoulder',[shoulder(s) for s in span(3.67,8.776,92)],'pearl',W)
    for a,b,stop in [(ROOT,BREAK,.698),(BREAK,LAST,.739)]:
        for lo,hi,mat in [(.00001,.079,'prop'),(.079,stop,'pearl')]:
            loft('Spar box',[row(y,lo,hi) for y in span(a,b,21)],mat)
        for y in span(a+.064,b-.074,7):
            strip('Skin splice',[[top(v,f,1)+Z*.0016 for f in ease(.088,stop-.002,28)] for v in (y-.002,y+.002)],'dural',W)
    a=P(6.906,1.637*j,1.019)
    b=pt(5.19,.366,-.107)
    for l,r,col in [(0,.127,'pearl'),(.127,.876,'prop'),(.876,1,'pearl')]:
        rodfoil('Lift strut' if col=='prop' else 'Strut shoe',a.lerp(b,l),a.lerp(b,r),.166,.048,col)
    for p in (a,b):
        oval('Strut fillet',p,(.276,.121,.111),'pearl',W)
        boss('Strut pin',p-Z*.049,X,.024,.439,'metal',part=W)
    for y in [2.63,3.732]:
        oval('Light rim',pt(y,.019),(.056,.106,.066),'steel',W)
        oval('Landing light',pt(y,.013),(.053,.088,.056),'lamp',W)
    def fence(x,l):
        return top(8.78,x,l)+Z*l*(.089*(1-x/.58)**1.43+.012)
    loft('Fence',[[p+Y*f for p in tabrow(fence,.00001,.58,36)] for f in (-.009,.009)],'pearl',WT)
    loft('Fence boot',[[p+Y*f for p in tabrow(lambda x,l:fence(x,l)+Z*l*.002,.00001,.134,23)] for f in (-.01,.01)],'prop',WT)
    def tip(y,x,l):
        f=(y-LAST)/(END-LAST)
        h=math.sqrt(1-.999*f*f)
        return pt(y,.335+(x-.335)*(.719+.281*h),chord(y)*(.069*x*(1-x)+l*(.001+d.naca(x,.11)))*h)
    for lo,hi,col in [(.00001,.079,'prop'),(.079,1,'pearl')]:
        loft('Rounded cap',[row(y,lo,hi,tip) for y in ease(LAST,END,22)],col,WT)
    p=pt(10.913,.108)
    oval('Position socket',p,(.127,.079,.039),'metal',WT)
    oval('Position light',p+Y*.043*j,(.101,.051,.035),'maple' if j>0 else 'green',WT)

    # Straight inboard flap panel with dropped pivots, tapered aileron.
    for outer,start,stop,ratio in [(False,ROOT+.023,BREAK-.012,.711),(True,BREAK+.013,LAST-.013,.759)]:
        k=('aileron_' if outer else 'flap_')+t
        def pivot(y):return pt(y,ratio-.009 if outer else .743,0 if outer else -.265)
        u=(pivot(stop)-pivot(start)).normalized()*j
        if outer:
            joint(k,pivot(start),u,rad(-j*17.5),'ailerons',W,motion=[(-1,-1),(0,0),(1,1)])
        else:joint(k,pivot(start),u,rad(-35),'flaps',W)
        def tapered(y,x,l):
            f=clamp((x-ratio)/.041)
            return pt(y,x,chord(y)*(.072*x*(1-x)+l*(.0012+d.naca(x,.151-.047*q(y))*math.sqrt(f*(2-f)))))
        ranges=[(start,stop,1)]
        if j<0 and outer:ranges=[(start,7.873,1),(7.873,9.191,.919),(9.191,stop,1)]
        for a,b,frac in ranges:
            loft('Aileron' if outer else 'Trailing flap',[row(y,ratio,frac,tapered) for y in span(a,b,16)],'pearl',W,k)
            if frac==1:continue
            v=(pt(b,.926)-pt(a,.926)).normalized()*j
            joint('roll_tab',pt(a,.926),v,rad(13),'roll_trim',W,k,motion=[(-1,-1),(0,0),(1,1)])
            loft('Roll tab',[row(y,.933,1,tapered) for y in span(a+.014,b-.014,12)],'pearl',W,'roll_tab')
            for y in [a+.088,b-.088]:
                boss('Roll pin',pt(y,.926),v,.005,.039,'metal','roll_tab',W)
                pin('Tab lug',pt(y,.91),pt(y,.926),.004,'steel',k,W)
        for y in ([7.78,9.391,10.447] if outer else [1.553,3.773,5.518,7.06]):
            p=pivot(y)
            boss('Pivot',p,u,.011,.087,'steel',k,W)
            for v in [-1,1]:
                m=p+v*u*.03
                if outer:
                    pin('Bracket',m,pt(y,.691)+.03*v*u,.007,'metal',part=W)
                else:
                    loft('Bracket',[[r+u*o for r in [m,pt(y,.664,-.041)+v*u*.03,pt(y,.571,-.049)+v*u*.03]]
                        for o in [-.006,.006]],'pearl')
            pin('Swing arm',p,pt(y,.812,-.013),.011,'dural',k,W)
            if not outer:
                pin('Swing link',p,pt(y,.94,-.009),.015,'pearl',k,W)
                oval('Hinge cap',p,(.037,.021,.027),'pearl',W,k)
def install():
    for j,t in SIDES:
        wing(j,t)
        stabilizer(j,t)
    vertical()

# T tail on a swept vertical fin. The tailplane tips set overall length.
def stabilizer(j,t):
    def hp(s,y,h=0):return P(s,j*y,5.789+h+.022*(s-14.993))
    def lead(y):return 13.992+.663*y
    def edge(y):return 15.891+.308*y
    def hinge(y):return 15.306+.385*y
    def point(s,y,l):
        ch=edge(y)-lead(y)
        return hp(s,y,l*(.002+ch*d.naca(clamp((s-lead(y))/ch),.107)))
    def row(y,a,b):return tabrow(lambda s,l:point(s,y,l),a,b,35)
    for a,b in [(0,.318),(.318,2.742)]:
        for boot in [True,False]:
            def piece(y):
                seam=lead(y)+.112
                end=hinge(y)-.027 if a else edge(y)-.023
                return row(y,lead(y),seam) if boot else row(y,seam,end)
            loft('Tail boot' if boot else 'Tailplane',[piece(y) for y in span(a,b,16)],
                'prop' if boot else 'pearl',HT)
    k='elev_'+t
    ax=(hp(hinge(2),2)-hp(hinge(0),0)).normalized()*j
    joint(k,hp(hinge(.346),.346),ax,rad(24),'elevators',HT,motion=[(-1,-15/24),(0,0),(1,1)])
    def head(y):return hinge(y)+.017
    for a,b,cut in [(.343,.589,0),(.589,2.156,.115),(2.156,2.742,0)]:
        loft('Elevator',[row(y,head(y),edge(y)-cut) for y in span(a,b,13)],'pearl',HT,k)
    # The outer leading corner balances the elevator ahead of the hinge.
    loft('Elevator horn',[row(y,lead(y)+v,min(L,edge(y))) for y,v in [(2.759,.193),(2.899,.231),
           (2.934,.258),(2.952,.29),(2.963,.32)]],'pearl',HT,k)
    pin('Horn spar',hp(16.501,2.69),hp(16.501,2.827),.015,'dural',k,HT)
    for y in (.441,1.438,2.582):
        m=hp(hinge(y),y)
        boss('Elevator pin',m,ax,.012,.096,'metal',k,HT)
        pin('Elevator arm',m,m-.092*X,.01,'metal',k,HT)
        for l in [-.037,.037]:pin('Elevator clevis',m+l*ax,m+l*ax+.087*X,.009,'dural',part=HT)
    name='trim_'+t
    vx=(hp(edge(2),2)-hp(edge(0),0)).normalized()*j
    def tab(y):return hp(edge(y)-.105,y)
    joint(name,tab(.686),vx,rad(13),'trim',HT,k,motion=[(-1,-1),(0,0),(1,.5)])
    loft('Elevator tab',[row(y,edge(y)-.095,edge(y)) for y in span(.602,2.144,10)],'pearl',HT,name)
    for y in [.725,2.037]:
        p=tab(y)
        boss('Trim pin',p,vx,.005,.051,'dural',name,HT)
        pin('Trim rod',p,p-X*.038,.004,'dural',name,HT)
        pin('Trim socket',p+vx*.018,p+vx*.018+X*.048,.005,'metal',k,HT)

def hinge(z):return 13.848+.316*(z-1.974)
def edge(z):return 14.721+.228*(z-1.974)
def lead(z):
    return c.profile([(1.927,14.232),(2.146,13.861),(2.568,12.055),(2.786,10.487),
        (2.961,10.871),(3.227,11.929),(3.261,12.149),(3.974,12.632),
        (5.689,13.872),(6.209,14.245),(6.285,14.324)],z)[0]
def fin(j,x,z,offset=0):
    f=lead(z)
    ch=edge(z)-f
    return P(x,j*(.004+d.naca(clamp((x-f)/ch),.095)*ch+offset),z)
def vertical():
    def row(z,a,b):return tabrow(lambda x,j:fin(j,x,z),a,b,40)
    # Trim the base into the rising cone, and fair the tailplane above the rudder.
    def aft(z):return max(lead(z)+.014,hinge(z)-.061)
    for a,b,n in [(2.249,5.522,166),(5.522,6.277,52)]:
        def web(z):return row(z,lead(z)+.0001,edge(z) if a>5 else aft(z))
        loft('Vertical fin',[web(z) for z in span(a,b,n)],'purple',VT)
    for j,t in SIDES:
        strip('Fin boot',[[fin(j,lead(z)+v,z,.003) for v in ease(0,.129,21)] for z in span(3.262,6.263,87)],'prop',VT)
    k='rudder'
    ax=(P(hinge(4),0,4)-P(hinge(2),0,2)).normalized()
    joint(k,P(hinge(2),0,2),ax,rad(30.5),'rudder',VT,motion=[(-1,-1),(0,0),(1,1)])
    for a,b,cut in [(2.011,2.493,0),(2.493,3.834,.128),(3.834,5.461,0)]:
        def leaf(z):
            s=hinge(z)+.024
            if z<2.34:s+=.648*(2.34-z)/.329
            return row(z,s,edge(z)-cut)
        loft('Rudder',[leaf(z) for z in span(a,b,46)],'purple',VT,k)
    # Rounded projecting nose hides the post between hinge knuckles.
    for a,b in [(2.53,3.076),(3.28,4.086),(4.29,5.208),(5.412,5.451)]:
        def nose(z):
            return [P(hinge(z)+.026-.062*cos(x),.032*sin(x),z) for x in span(-pi/2,pi/2,27)]
        strip('Rudder leading edge',[nose(z) for z in span(a,b,18)],'purple',VT,k)
    for z in [2.43,3.178,4.188,5.31]:
        p=P(hinge(z),0,z)
        boss('Rudder pin',p,ax,.014,.139,'steel',k,VT)
        pin('Rudder arm',p,p-.089*X,.012,'steel',k,VT)
        for v in [-1,1]:
            a=p+v*.054*ax
            pin('Fin socket',a,a+X*.122,.01,'metal',part=VT)
    v=(P(edge(3),0,3)-P(edge(2),0,2)).normalized()
    name='yaw_tab'
    joint(name,P(edge(3)-.119,0,3),v,rad(11),'yaw_trim',VT,k,motion=[(-1,-1),(0,0),(1,1)])
    loft('Rudder tab',[row(z,edge(z)-.11,edge(z)) for z in span(2.507,3.822,28)],'purple',VT,name)
    for z in (2.609,3.738):
        p=P(edge(z)-.119,0,z)
        boss('Yaw pin',p,v,.007,.067,'steel',name,VT)
        pin('Yaw rod',p,p-X*.034,.005,'steel',name,VT)
        pin('Yaw lug',p+v*.022,p+v*.022+.053*X,.005,'metal',k,VT)
    oval('Fin cap',P(14.975,0,6.269),(.611,.069,.031),'purple',VT)
    oval('Beacon',P(14.683,0,6.277),(.076,.036,.023),'maple',VT)
    for j,t in SIDES:
        # The letters are split between fin and rudder, with room for the gap.
        def label(text,z,w,h,x,col,part=None):
            stencil(text,lambda u,v:fin(j,x+j*(u-.5)*w,z+v*h,.012),col,VT,part)
        if j==1:
            label('Fed',4.089,.856,.456,13.979,'pearl')
            label('E',4.089,.213,.456,14.792,'flame',k)
            label('x',4.089,.237,.306,15.037,'flame',k)
        else:
            label('Fed',4.089,.789,.456,13.996,'pearl')
            label('Ex',4.089,.453,.456,13.354,'flame')
        for i in range(13):
            strip('Stripes',[[fin(j,s,3.471+.019*(i+f),.009) for s in span(13.242,13.722,16)]
                for f in (0,1)],'maple' if not i%2 else 'pearl',VT)
        strip('Canton',[[fin(j,s,3.471+.019*n,.018) for s in span(13.467-j*.225,13.467,8)]
            for n in (6,13)],'seat',VT)
