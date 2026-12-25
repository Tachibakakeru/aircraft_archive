"""Symmetric zero-dihedral wing, spades, sights, balanced controls and trim.
Span, area and travel per EASA.A.620, horizontal span from AMM ch. 6.
"""
from extrang_frame import *
from an28_surfaces import loft,tabrow
W,HT,VT,WT='wing','hstab','vstab','wingtip'
CHORD=1.644
TIP=10.94/(a.B*.5)-CHORD
SIGNED=[(-1,-1),(0,0),(1,1)]

def bevel(name,p,ax,k,part,foot,tip):
    boss('Pivot',p,ax,.0075,.059,'metal',k,part)
    pin('Hinge cap',p,tip,.006,'steel',k,part)
    for i in (-1,1):
        q=p+ax*.026*i
        pin('Hinge cheek',q,foot+ax*.026*i,.005,'steel',None,part)

def wing(j,t):
    def chord(y):return mix(CHORD,TIP,y/4.15)
    def pt(y,x,l=0):
        width=chord(y)
        return P(2.016+.258*y/4.15+width*x,j*y,1.063+l*(.001+d.naca(x,.152-.036*y/4.15)*width))
    cut=.682
    first=.768
    last=4.063
    def row(fn,u,v,y):return tabrow(lambda x,l:fn(y,x,l),u,v,33)
    def stripe(y):return 'ruby' if y<3.366 else 'pearl' if y<3.493 else 'shade'
    def stripes(start,end):
        pts=[start]+[p for p in (3.366,3.493) if start<p<end]+[end]
        return zip(pts,pts[1:])
    for x,y,edge in ((.251,first,1),(first,last,cut-.012)):
        for l,h in stripes(x,y):
            for u,v,col in ((0,.388,stripe(l)),(.388,edge,'alu')):
                loft('Spar box',[row(pt,u,v,z) for z in span(l,h,21)],col)
    # Continuous, rounded tip. No flap, slat or fictitious winglet.
    def endpt(f,x,l):
        point=pt(last,x,l)
        return pt(last,.50).lerp(point,math.sqrt(max(1e-5,1-f*f)))+j*Y*f*(4.15-last)
    for u,v,col in ((.00001,.388,'shade'),(.388,1,'alu')):
        loft('Tip bow',[row(endpt,u,v,f) for f in ease(0,1,38)],col,WT)
    # Tip sight reference frame and pitot.
    p=pt(4.067,.514)+j*Y*.077
    pin('Sight post',pt(4.061,.5),p,.007,'metal',None,WT)
    pin('Sight baseline',p-F*.329,p+F*.351,.005,'prop',None,WT)
    for firstX,secondX in [(-.239,.026),(-.239,-.239),(-.123,-.239)]:
        pin('Sight triangle',p+F*firstX+U*.27,p+F*secondX,.004,'prop',None,WT)
    pin('Sight vane',p-F*.239+U*.27,p-F*.123+U*.27,.004,'prop',None,WT)
    cap=pt(.937,.235,1)
    boss('Fuel cap',cap,U,.042,.009,'steel',part=W)
    boss('Cap latch',cap+U*.004,U,.027,.008,'metal',part=W)
    if j>0:
        pin('Pitot',pt(3.972,.084),pt(3.972,0)+F*.211,.008,'metal',None,WT)
    key='aileron_'+t
    def hinge(y):return pt(y,cut-.001)
    ax=(hinge(last)-hinge(first)).normalized()*j
    joint(key,hinge(first),ax,rad(-j*30),'ailerons',W,motion=SIGNED)
    def back(y,x,l):
        f=clamp((x-cut-.012)/.05)
        return pt(y,x,l*math.sqrt(f*(2-f)))
    for l,h in stripes(first+.016,last-.014):
        loft('Aileron',[row(back,cut+.012,1,z) for z in span(l,h,38)],stripe(l) if l>3 else 'alu',W,key)
    for y in (.892,1.709,2.684,3.51,3.962):
        bevel('Bearing',hinge(y),ax,key,W,pt(y,cut-.042),pt(y,cut+.072))
    # Underwing spade moves as part of the aileron, not the spar.
    y=2.196
    p=pt(y,.767)-U*.019
    center=p+F*.335-U*.382
    for side in (-1,1):
        v=p+Y*side*.041
        pin('Spade arm',v,center+Y*side*.023-F*.084,.012,'steel',key,W)
        boss('Arm shoe',v,Y,.024,.039,'metal',key,W)
    loft('Spade',[tabrow(lambda x,l:center+Y*off+F*((.5-x)*(.276-abs(off)*.216))+U*l*(.001+.22*d.naca(x,.069)),0,1,26) for off in span(-.148,.148,31)],'shade',W,key)
    pin('Spade stripe',center+Y*.146+F*.112,center-Y*.146+F*.112,.004,'ruby',key,W)
    # Root cuff.
    loft('Root fairing',[[pt(y,x,l)+U*l*r for l in (1,-1) for x in ease(.002,.982,38)[::l]]
            for y,r in ((.27,.036),(.338,.024),(.375,.009),(.388,.003),(.413,.001))],'ruby',W)

def vertical():
    # High horn ahead of the hinge. Forward fin and lower rudder tie into
    # the moulded spine and red belly at the same longitudinal stations.
    pivot=6.339
    def lead(z):return 5.664+.504*(z-1.668)/.854
    def trail(z):return min(7.11,7.11-.383*(z-.991))
    def edge(z):return pivot-.034
    def face(z,s,j):
        x=clamp((s-lead(z))/(trail(z)-lead(z)))
        return P(s,j*((.004+(trail(z)-lead(z))*d.naca(x,.112))*(1-.58*clamp((z-2.483)/.037)**2)),z)
    def section(z,l,h,fn):
        return [fn(z,s,j) for j in (1,-1) for s in ease(l,h,39)[::j]]
    loft('Fin',[section(z,lead(z),edge(z),face) for z in span(1.501,2.287,60)],'alu',VT)
    joint('rudder',P(pivot-.014,0,1.012),U,rad(30),'rudder',VT,motion=SIGNED)
    def aft(z,s,j):
        l=clamp((s-pivot+.004)/.066)
        p=face(z,s,j)
        p.y*=.148+.852*math.sqrt(l*(2-l))
        return p
    for lo,hi,col in ((.951,1.006,'ruby'),(1.006,1.107,'alu'),(1.107,1.235,'ruby'),(1.235,2.296,'alu')):
        loft('Rudder',[section(z,pivot-.004,trail(z)-.052*max(0,(.991-z)/.04)**2,aft) for z in span(lo,hi,39)],col,VT,'rudder')
    loft('Horn balance',[section(z,lead(z),trail(z),face) for z in span(2.296,a.H,35)],'alu',VT,'rudder')
    for j,t in SIDES:
        for lo,hi in ((1.743,1.948),(2.192,2.288)):
            strip('Fin stripe',[[face(z,mix(lead(z)+.017,edge(z),f),j)+Y*j*.002
                for f in span(0,1,26)] for q in span(0,1,21) for z in [mix(lo,hi,q)]],'shade',VT)
        for lo,hi in ((1.798,1.953),(2.228,2.294)):
            strip('Rudder stripe',[[aft(z,mix(pivot+.037,trail(z)-.012,f),j)+Y*j*.003
                for f in span(0,1,26)] for q in span(0,1,8) for z in [mix(lo,hi,q)]],'shade',VT,'rudder')
    for z in (1.073,1.769,2.193):
        p=P(pivot-.014,0,z)
        bevel('Fin',p,U,'rudder',VT,p+F*.07,p-F*.066)
    pin('Tiller horn',P(6.426,-.136,1.005),P(6.426,.136,1.005),.009,'metal','rudder',VT)

def horizontal(j,t):
    h=1.486
    def leading(y):return 5.536+.293*y/1.65
    def trailing(y):return 6.712-.249*y/1.65
    def hinge(y):return 6.092+.078*y/1.65
    def mid(y,s):return P(s,y*j,h)
    def skin(y,s,l):
        x=clamp((s-leading(y))/(trailing(y)-leading(y)))
        return mid(y,s)+U*l*(.002+(trailing(y)-leading(y))*d.naca(x,.098))
    def row(y,x,z,fun):
        return [fun(y,s,l) for l in (1,-1) for s in ease(x,z,28)[::l]]
    # Narrow inboard tail fairing. Elevator root set back to clear the rudder.
    for lo,hi,col in ((0,.244,'ruby'),(.244,.318,'pearl'),(.318,1,'alu')):
        loft('Stabilizer' if hi==1 else 'Leading fillet',[row(y,mix(leading(y),hinge(y)-.034,lo),
             mix(leading(y),hinge(y)-.034,hi),skin) for y in span(.059,1.469,48)],col,HT)
    k='elev_'+t
    ax=(mid(1,hinge(1))-mid(0,hinge(0))).normalized()*j
    joint(k,mid(.3,hinge(.3)-.018),ax,rad(25),'elevators',HT,motion=SIGNED)
    def rear(y,s,l):
        f=clamp((s-hinge(y)+.006)/.065)
        return skin(y,s,l*(.084+.916*math.sqrt(f*(2-f))))
    for y0,y1 in ((.201,.42),(.42,1.016),(1.016,1.486)):
        has_trim=j<0 and y0==.42
        def end(y):return mix(hinge(y),trailing(y),.742) if has_trim else trailing(y)
        def rear_start(y):return hinge(y)-.006
        def te(y):return min(end(y),trailing(y)-.402*max(0,(.417-y)/.216)**1.196)
        loft('Elevator' if y0==.42 else 'Elevator skin',
            [row(y,rear_start(y),te(y),rear) for y in span(y0,y1,27)],'alu',HT,k)
        if has_trim:
            start=y0+.012
            last=y1-.012
            tab='trim_R'
            ax2=(mid(last,end(last))-mid(start,end(start))).normalized()*j
            joint(tab,mid(start,end(start)+.009),ax2,rad(35),'trim',HT,parent=k,motion=SIGNED)
            loft('Trim tab',[row(y,end(y)+.012,trailing(y),rear) for y in span(start,last,32)],'dural',HT,tab)
            for y in (.528,.904):
                p=mid(y,end(y)+.009)
                boss('Trim pin',p,ax2,.006,.052,'metal',tab,HT)
                pin('Tab lug',p,p-F*.04,.004,'steel',tab,HT)
                for s in (-1,1):pin('Trim ear',p+ax2*.02*s,p+ax2*.02*s+F*.035,.004,'steel',k,HT)
    def tip(y,s,l):
        q=clamp((y-1.486)/.164)
        return mid(y,s).lerp(skin(y,s,l),1-.85*q**4)
    loft('Elevator horn',[row(y,leading(y)+.034, trailing(y)-.061*clamp((y-1.585)/.065)**2,tip)
        for y in span(1.486,1.65,32)],'shade',HT,k)
    for y in (.268,.854,1.347):
        p=mid(y,hinge(y)-.018)
        bevel('Stabilizer',p,ax,k,HT,p+F*.062,p-F*.062)

def install(cfg):
    vertical()
    for j,t in SIDES:
        wing(j,t)
        horizontal(j,t)
