"""Independent Airbus light helicopter cabins. Metres, X right, Y up, Z aft.
The unglazed apertures look through to the site's apron. See rotor-ec.md.
"""
from math import pi, sin, cos, tau
from typing import NamedTuple

from executive_interiors import Parts, PALETTE, arc

PALETTE.update(
    ecPitch=(.012,.017,.022), ecMat=(.038,.047,.064), ecPanel=(.082,.096,.118),
    ecPewter=(.215,.246,.275), ecTi=(.47,.519,.546), ecType=(.77,.822,.838),
    ecAlert=(.79,.038,.014), ecOrange=(.997,.35,.028), ecLime=(.53,.82,.154),
    ecGold=(1,.686,.059), ecLED=(.032,.848,.414), ecIce=(.136,.683,.924),
    ecGlass=(.011,.049,.074), ecLamp=(1,.947,.766), ecSmoke=(.34,.40,.43),
    ecInk=(.034,.071,.11), ecNavy=(.068,.154,.244), ecDenim=(.129,.26,.35),
    ecDove=(.661,.69,.708), ecOlive=(.204,.242,.139), ecSage=(.36,.39,.248),
    ecHaze=(.617,.594,.52), ecMint=(.834,.90,.902), ecBlue=(.012,.235,.495),
    ecWave=(.019,.385,.467), ecBerry=(.62,.061,.087), ecChalk=(.86,.833,.771),
    ecBiscuit=(.63,.419,.259), ecOat=(.763,.568,.391), ecCord=(.283,.158,.087),
    ecStrap=(.059,.069,.078), ecMoss=(.097,.123,.098), ecSeal=(.024,.028,.03))
SIDES=(-1,1)


class Cell(NamedTuple):
    # Side break stations and windshield bows measured relative to seat rails.
    w: float             # half beam at the sidewall
    h: float
    post: float
    jamb: float
    rear: float
    tuck: float          # sidewall tumblehome
    toe: float
    nose: float
    header: float
    rake: float
    belt: float
    pilot: float
    trim: str
    hide: str
    insert: str
    floor: str
    suite: str
    deck: str


CELLS={
    'h125':Cell(.749,1.245,.441,1.354,1.424,.072,-.854,-1.214,-.39,.423,.365,
                .396,'ecDove','ecInk','ecNavy','ecPanel','G500H TXi / VEMD','AS350 B3e'),
    'h130':Cell(.891,1.318,.493,1.507,1.577,.108,-.819,-1.211,-.221,.513,.405,
                -.465,'ecHaze','ecOlive','ecSage','ecMat','G500H TXi / VEMD','EC130 T2'),
    'h135':Cell(.751,1.267,.46,1.475,2.884,.067,-.842,-1.296,-.21,.50,.429,
                .392,'ecDove','ecNavy','ecDenim','ecPewter','Helionix','EC135 T3H'),
    'h140':Cell(.789,1.386,.493,1.738,3.294,.052,-.914,-1.377,-.235,.594,.366,
                .414,'ecMint','ecPanel','ecPewter','ecSmoke','Helionix','H140 HEMS demonstrator'),
    'h145':Cell(.801,1.351,.407,1.652,3.369,.094,-.884,-1.328,-.315,.467,.461,
                .405,'ecChalk','ecBiscuit','ecOat','ecCord','Helionix','BK117 D-3')
}


def trim(a,m,p,sz,r=.009,axis=2):
    """Short filleted extrusion for small fittings, simpler than upholstery."""
    i,j=(axis+1)%3,(axis+2)%3
    rows=[]
    for s in SIDES:
        row=[]
        for u,v in arc(sz[i],sz[j],r,3):
            pt=list(p)
            pt[i]+=u
            pt[j]+=v
            pt[axis]+=s*sz[axis]/2
            row.append(pt)
        rows.append(row)
    a.loft(m,rows)


def bead(a,m,points,r,n=7):
    for p,q in zip(points,points[1:]):
        a.rod(m,p,q,r,n)


def band(a,m,points,width,thickness=.005):
    """Flat woven webbing, not circular harness tubes."""
    rows=[]
    for n,(x,y,z) in enumerate(points):
        p,q=points[max(0,n-1)],points[min(len(points)-1,n+1)]
        dy,dz=q[1]-p[1],q[2]-p[2]
        d=thickness/(2*(dy*dy+dz*dz)**.5)
        rows.append([(x+i*width/2,y+j*dz*d,z-j*dy*d)
                     for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))])
    a.loft(m,rows)


def frame(a,map_pt,mat,win,r=.17,seal='ecSeal'):
    """Panel between a four-sided boundary and a radiused, raked aperture.

    map_pt(u,v,d) maps depth d normal to a door/ceiling. The peripheral
    web reaches all four outer corners even for the sloping quarterlights.
    win = left & right sill, left & right header, lower & upper jambs.
    """
    b,c,h,right_header,l,f,g,j=win
    def inside(u,v,d):
        return map_pt((l+(f-l)*u)*(1-v)+(g+(j-g)*u)*v,
                      (b+(c-b)*u)*(1-v)+(h+(right_header-h)*u)*v,d)
    base=list(arc(1,1,r,6))
    rim=[]
    for i,(x,y) in enumerate(base):
        rim.append((x,y,i%6 in (2,3)))
        if i%6==5:
            ex,ey=base[(i+1)%len(base)]
            for t in (.2,.4,.6,.8):
                rim.append((x+t*(ex-x),y+t*(ey-y),False))
    # Project to the boundary with an explicit corner bisector.
    sections=[]
    for x,y,corner in rim:
        u,v=x+.5,y+.5
        m=max(abs(x),abs(y))*2
        s,q=x/m+.5,y/m+.5
        if corner:
            s,q=float(x>0),float(y>0)
        sections.append((map_pt(s,q,0),map_pt(s,q,.024),
                         inside(u,v,.024),inside(u,v,0)))
    for i,p in enumerate(sections):
        a.loft(mat,[p,sections[(i+1)%len(sections)]],False)
    pts=[inside(x+.5,y+.5,-.001) for x,y,_ in rim]
    bead(a,seal,pts+pts[:1],.011,8)


def wall(s,y):
    q=y/s.h
    return s.w-s.tuck*(max(0,(q-.516)/.403)**2+.48*max(0,1-q/.29)**2)


def glazing(o,k,s):
    """Separate windshield, footlights, overhead apertures and door skins."""
    a=Parts()
    w,h=s.w,s.h
    top=h-.115
    sky=k in ('h125','h145')
    for side in SIDES:
        # Compound bows. Floor follows the nose rather than protruding
        # through the lower windows at the two outboard corners.
        def bow(u,v):
            t=pi*.5*u
            y=v*top
            edge=s.toe+s.rake*v**(1.67 if k=='h130' else 1.31)
            apex=s.nose+.11*(1-min(v/.33,1))**2+(s.header-s.nose)*v**2.45
            z=apex+(edge-apex)*(1-cos(t))**(.82 if k=='h135' else 1.06)
            return (side*wall(s,y)*sin(t),y,z)
        for level,rad in ((0,.036),(s.belt/top,.022),(1,.038)):
            bead(a,'ecMat',[bow(i/18,level) for i in range(19)],rad,10)
        for u in ([0,1] if side==1 else [1]):
            bead(a,'ecMat',[bow(u,i/15) for i in range(16)],.026 if u else .019,10)
        a.loft(s.floor,[[(x,-.036,z),(x,0,z),(x,0,s.toe+.024),(x,-.036,s.toe+.024)]
                        for x,_,z in (bow(i/18,0) for i in range(19))])
        # Aft boundary of the roof follows the actual curved windscreen edge.
        start=max(s.header,s.toe+s.rake)+.047
        a.loft('ecPanel',[[(x,top,z),(x,h+.018,z),(x,h+.018,start),
                             (x,h,start),(x,h-.013,z+.031)]
                          for x,_,z in (bow(i/18,1) for i in range(19))])
        # Parked wipers: top-mounted on 135, low sweep on the BK117 family.
        high=k=='h135'
        level=.903 if high else s.belt/top+.036
        blade=[tuple(v+(0,.008,-.023)[j] for j,v in enumerate(bow(.08+.56*i/10,level-.055*i/10)))
               for i in range(11)]
        bead(a,'ecPitch',blade,.007)
        a.rod('ecPewter',blade[5],bow(.11 if not high else .55,1 if high else s.belt/top),.008)
        # Rain gutter and moulded ceiling shoulder.
        a.loft(s.trim,[[(side*x,y,z) for x,y in
             ((wall(s,top)+.031,h+.025),(wall(s,top)-.065,h+.025),(wall(s,top)-.065,h),
              (wall(s,top)-.029,h-.026),(wall(s,top)-.008,h-.057),
              (wall(s,top),top),(wall(s,top)+.031,top))]
             for z in (s.toe+s.rake-.014,s.rear)])
        edge=wall(s,top)-.05
        stop=.48 if k=='h125' else 1.075
        if sky:
            frame(a,lambda u,v,d:(side*u*edge,h+d,start+(stop-start)*v),s.trim,
                  (.073,.113,.928,.889,.35,.951,.37,.947) if k=='h125'
                  else (.094,.136,.877,.921,.443,.948,.474,.933),.185)
        else:
            stop=start
        a.box(s.trim,(side*edge/2,h+.014,(s.rear+stop)/2),(edge,.028,s.rear-stop))
        # Forward side glass, sliding ventilation pane and lower trim.
        def door(u,v,d):
            y=v*top
            z=s.toe+s.rake*v**(1.67 if k=='h130' else 1.31)
            return (side*(wall(s,y)+d),y,z+(s.post-z)*u)
        bottom={'h125':.345,'h130':.318,'h135':.386,'h140':.354,'h145':.325}[k]
        pane=(bottom,bottom+(.101 if k=='h130' else .032),.895,.95,.063,.936,.067,.924)
        if k=='h125':
            for v0,v1,cut in ((0,.332,(.132,.167,.94,.94,.047,.937,.059,.934)),
                              (.332,1,(.061,.036,.898,.93,.061,.93,.068,.928))):
                frame(a,lambda u,v,d:door(u,v0+v*(v1-v0),d),'ecMat',cut)
        else:
            frame(a,door,'ecMat' if k in ('h130','h140') else s.trim,pane,.155)
        bead(a,'ecPanel',[door(1,i/12,-.007) for i in range(13)],.028)
        if side==-1 or k!='h130':
            for v in (.54,.806):
                a.rod('ecPitch',door(.205,v,-.007),door(.867,v,-.007),.007)
            for u in (.249,.57):
                bead(a,'ecPewter',[door(u,.54+.266*j/6,-.009) for j in range(7)],.005)
            a.rod('ecMat',door(.562,.58,-.018),door(.562,.659,-.021),.011)
        # Grab and recessed rotating door release.
        v=.346 if k=='h125' else bottom-.046
        a.line('ecMat',.014,door(.337,v,0),door(.385,v,-.043),
               door(.673,v,-.043),door(.706,v,0))
        a.pin('ecTi',*door(.822,v,0),.027,-side*.017,0)
        a.rod('ecAlert',door(.822,v,-.022),door(.895,v+.051,-.022),.011)
        for u in (.24,.71):
            a.pin('ecPewter',*door(.025,u,-.022),.012,.073,1)
    a.box(s.floor,(0,-.018,(s.toe+s.rear)/2),(2*w,.036,s.rear-s.toe))
    o.save(a,'Cabin canopy and footwells')


def aft_doors(o,k,s):
    a=Parts()
    w,h=s.w,s.h
    twin=k not in ('h125','h130')
    for side,tag in ((-1,'L'),(1,'R')):
        # H125 right forward door takes up most of the B-post bay.
        extension=k=='h125' and side==1
        f=s.post+(.299 if extension else 0)
        if extension:
            frame(a,lambda u,v,d:(wall(s,v*(h-.115))+d,v*(h-.115),s.post+u*.295),
                  s.trim,(.404,.423,.934,.933,.085,.905,.088,.932),.211)
        b=s.jamb
        def jamb(z):
            return [(side*(wall(s,y)+.006),y,z) for y in ((h-.115)*j/18 for j in range(19))]
        for z in (f,b):
            bead(a,s.trim,jamb(z),.026,10)
            bead(a,'ecSeal',[(x+side*.021,y,z) for x,y,z in jamb(z)],.008)
        for y,off in ((.024,.012),(h-.118,.019)):
            trim(a,'ecPewter',(side*(wall(s,y)+off),y,(f+b)/2),(.089,.035,b-f),.007,0)
            a.rod('ecTi',(side*wall(s,y),y,f),(side*wall(s,y),y,b),.009)
        # A deep return hides the clearance gap around each sliding leaf.
        for y0,y1 in ((.002,.047),(h-.137,h-.082)):
            a.loft('ecPanel',[[(side*(wall(s,y)+d),y,z) for y,d in
                ((y0,-.021),(y0,.089),(y1,.089),(y1,-.021))] for z in (f,b)])
        for z0,z1 in ((f-.012,f+.027),(b-.026,b+.015)):
            a.loft('ecPanel',[[(side*(wall(s,y)+d),y,z) for d,z in
                ((-.008,z0),(.026,z0),(.026,z1),(-.008,z1))]
                for y in [i*(h-.109)/20 for i in range(21)]])
        if twin:
            rear={'h135':[(1,(.461,.466,.923,.839,.094,.535,.115,.836))],
                  'h140':[(1,(.415,.397,.928,.851,.066,.595,.071,.779))],
                  'h145':[(.625,(.461,.438,.906,.873,.079,.921,.084,.922)),
                          (1,(.46,.477,.856,.79,.114,.578,.093,.888))]}[k]
            z=b
            for prop,cut in rear:
                end=b+(s.rear-b)*prop
                frame(a,lambda u,v,d:(side*(wall(s,v*(h-.115))+d),v*(h-.115),z+u*(end-z)),
                      s.trim,cut,.175 if k=='h145' else .223)
                z=end
            # Split aft loading doors with strongly raked upper returns.
            def leaf(u,v,d):
                return (side*u*wall(s,v*(h-.088)),v*(h-.088),
                        s.rear+(.062+(.223 if k=='h140' else .166)*v)*(1-u*u)+d)
            frame(a,leaf,s.trim,(.395,.47,.781,.697,.101,.894,.119,.849),.227)
            for u in (0,.986):
                bead(a,'ecPewter',[leaf(u,v/12,-.006) for v in range(13)],.015)
            for y in (.19,.83):
                a.pin('ecTi',*leaf(.972,y,-.016),.017,.101,1)
                trim(a,'ecPewter',leaf(.907,y+.04,-.007),(.091,.048,.023))
            trim(a,'ecMat',leaf(.141,.271,-.014),(.134,.055,.028))
            a.rod('ecAlert',leaf(.095,.267,-.036),leaf(.158,.29,-.032),.011)
            for v in (0,1):
                a.loft(s.trim,[[leaf(u,v,0),leaf(u,v,.022),
                             (side*u*wall(s,v*(h-.088)),v*h+.018,s.rear+.032),
                             (side*u*wall(s,v*(h-.088)),v*h+.018,s.rear-.012)]
                            for u in (i/12 for i in range(13))])
        else:
            a.loft(s.trim,[[(side*(wall(s,y)+t),y,z) for t,z in
                    ((-.083,b),(.006,b),(.006,s.rear),(-.083,s.rear))]
                    for y in [h*i/16 for i in range(17)]])
        # Rails behind the window reveal rather than through the seats.
        dr=Parts()
        def slider(u,v,d):
            y=.055+v*(h-.199)
            return (side*(wall(s,y)+.056+d),y,f+.034+u*(b-f-.068))
        cut={'h125':(.374,.391,.946,.928,.065,.937,.053,.912),
             'h130':(.398,.562,.955,.946,.048,.954,.074,.871),
             'h135':(.406,.406,.931,.924,.052,.94,.055,.947),
             'h140':(.365,.351,.952,.887,.057,.949,.044,.911),
             'h145':(.406,.36,.939,.898,.062,.931,.071,.942)}[k]
        if extension:cut=(.432,.45,.957,.922,.085,.902,.084,.891)
        frame(dr,slider,s.trim,cut,.237 if extension else .154)
        for u in (.014,.986):
            bead(dr,'ecSeal',[slider(u,i/14,0) for i in range(15)],.007)
        for v in (.015,.983):
            dr.rod('ecPewter',slider(.018,v,0),slider(.982,v,0),.008)
        dr.line('ecMat',.012,slider(.236,.269,.007),slider(.278,.269,-.035),
                slider(.618,.298,-.035),slider(.668,.298,.007))
        dr.pin('ecPewter',*slider(.104,.242,0),.031,-side*.021,0)
        dr.rod('ecAlert',slider(.104,.242,-.024),slider(.181,.306,-.025),.012)
        dr.rod('ecTi',slider(.113,.115,-.004),slider(.891,.115,-.004),.006)
        for u in (.102,.89):
            for v in (.067,.17):
                dr.pin('ecTi',*slider(u,v,0),.006,-side*.004,0)
        if extension:
            for y in (.255,.833):
                dr.pin('ecPewter',w+.059,y,b-.046,.018,.095,1)
                trim(dr,'ecTi',(w+.053,y+.047,b-.097),(.021,.052,.098),axis=0)
            o.joint(dr,'Cabin extension R','cabin_doors',(w+.067,0,b-.035),(0,1,0),-1.117)
        else:
            o.joint(dr,'Cabin sliding door '+tag,'cabin_doors',slider(.5,.5,0),
                    (0,1,0),0,(side*.18,0,b-f-.075))
    if not twin:
        a.pad(s.trim,(0,h/2,s.rear),((w-.073)*2,h,.057),.113)
        trim(a,s.hide,(0,.637,s.rear-.037),(w*1.85,.874,.042),.096)
        for x in (-.26,.26):
            trim(a,'ecPewter',(x,h-.121,s.rear-.039),(.321,.079,.052))
            for r in range(5):
                a.box('ecPitch',(x,h-.144+r*.012,s.rear-.067),(.276,.006,.006))
    o.save(a,'Cabin jambs and rear wall')


def key(a,x,y,z,m='ecMat',w=.015,h=.014):
    a.box(m,(x,y,z),(w,h,.007))
    a.box('ecType',(x,y,z+.004),(w*.47,.0016,.001))


def knob(a,x,y,z,r=.012):
    for m,depth,size,offset in (('ecPitch',.011,1.32,0),('ecPewter',.009,1,.011),
                                ('ecMat',.01,.91,.02)):
        a.pin(m,x,y,z+offset,r*size,depth)
    a.box('ecType',(x,y+r*.46,z+.031),(.002,.72*r,.002))


def telltales(a,x,y,z,n,rows,spacing=.026):
    trim(a,'ecPitch',(x,y,z),(n*spacing+.008,rows*.016+.009,.011),.005)
    for i in range(n):
        for j in range(rows):
            color='ecGold' if i==1 and j==0 else 'ecAlert' if i==n-1 and j==1 else 'ecPewter'
            u=x+(i-(n-1)/2)*spacing
            v=y+(j-(rows-1)/2)*.016
            a.box('ecPanel',(u,v,z+.006),(spacing-.002,.014,.003))
            for d in (-.0025,.0025):
                a.box(color,(u,v+d,z+.008),(spacing*.61,.002,.001))


def rotor_dial(o,a,x,y,z):
    # LCD dual tachometer. The site animates the scale on the circular face.
    for mat,r,t in [('ecPewter',.041,.012),('ecPitch',.037,.017)]:
        a.rod(mat,(x,y,z),(x,y,z+t),r,28)
    o.display(a,'dial',x,y,z+.018,.065,.065)


def single_panel(o,k):
    a=Parts()
    tx=k=='h130'
    # The TXi is on the pilot side of the two vertically stacked VEMD
    # pages. The sightseeing ship has a port-side shroud and a blank insert.
    x=-.274 if tx else .032
    z=-.494 if tx else -.507
    hi=.882 if tx else .854
    w=.794 if tx else .955
    for d,mat,t in [(-.161,'ecMat',.265),(-.028,'ecPanel',.056)]:
        a.loft(mat,[[(x+u,y,z+d+v) for u,v in arc(size,t,.022,5)]
                    for y,size in ((.413,w-.201),(.453,w-.076),(.724,w), (hi-.028,w-.021))])
    # Rolled glare hood wraps around the outside of the panel.
    for side in SIDES:
        a.loft('ecPitch', [[(x+side*(sx+q),yy+dy,z+zz)
                 for q,dy,zz in ((-.011,0,.071),(.015,.009,.071),(.015,.009,-.212),(-.011,0,-.212))]
                 for sx,yy in ((w/2-.017,.627),(w/2,.762),(w/2-.006,hi-.031),
                               (w/2-.037,hi-.002))])
    a.pad('ecMat',(x,hi,z-.078),(w-.041,.036,.322),.04,1)
    screen=x+(-.176 if tx else .204)
    engine=x+(.047 if tx else -.035)
    o.display(a,'pfd',screen,.616,z+.027,.256,.169)
    for i in SIDES:
        knob(a,screen+i*.129,.524,z+.027,.009)
    for y,kind in ((.718,'eng'),(.603,'sys')):
        o.display(a,kind,engine,y,z+.028,.111,.084)
        for side in SIDES:
            for r in range(4):
                key(a,engine+side*.071,y+(r-1.5)*.021,z+.016,w=.011,h=.012)
    o.display(a,'touch',engine,.493,z+.028,.123,.071)
    telltales(a,screen+(-.044 if tx else .046),.772,z+.009,6,3)
    rotor_dial(o,a,screen+(.098 if tx else -.101),.769,z+.005)
    spare=x+(.204 if tx else -.197)
    o.display(a,'standby',spare,.672,z+.027,.073,.072)
    for i in range(3):
        knob(a,spare+(i-1)*.043,.547,z+.006)
    trim(a,'ecMat',(screen,.472,z+.005),(.238,.053,.013))
    for i in range(8):
        key(a,screen+(i-3.5)*.026,.472,z+.017,'ecAlert' if i==7 else 'ecPewter',.018,.026)
    if tx:
        # Recessed eyeball outlets below the lower radio, not another
        # row of rectangular keys. The two balls point different ways.
        for side in SIDES:
            u=engine+side*.053
            a.pin('ecPitch',u,.423,z-.014,.033,.033)
            a.pin('ecPewter',u,.423,z+.018,.028,.012)
            a.pin('ecMat',u,.423,z+.03,.025,.009)
            a.pin('ecPitch',u+.004*side,.427,z+.039,.018,.003)
            for j in SIDES:
                a.rod('ecPanel',(u-.009,.426+.004*j,z+.043),
                      (u+.009,.431+.004*j,z+.043),.002)
        trim(a,'ecPanel',(.044,.665,z+.004),(.129,.264,.009),.015)
        for side in SIDES:
            for j in SIDES:
                a.pin('ecTi',.046+side*.051,.665+j*.116,z+.01,.003,.004)
        a.line('ecMat',.015,(-.125,.426,z-.02),(-.08,.387,z+.062),
               (.054,.387,z+.062),(.074,.451,z-.027))
    else:
        trim(a,'ecMat',(-.307,.636,z+.012),(.132,.216,.026),.012)
        for i in range(4):
            for j in range(5):
                a.pin('ecPewter',-.35+i*.028,.561+j*.037,z+.026,.009,.008)
                a.pin('ecPitch',-.35+i*.028,.561+j*.037,z+.034,.007,.006)
    o.save(a,'Flight instruments')


def helionix(o,k):
    a=Parts()
    # width and shoulder profiles are independent of display spacing.
    z,cap,xs,ys,profile={
        'h135':(-.498,.839,(-.288,.047,.293),.606,
                ((.375,.168),(.439,.397),(.533,.483),(.781,.506),(.839,.465))),
        'h140':(-.556,.871,(-.322,.023,.296),.642,
                ((.376,.205),(.418,.361),(.488,.435),(.826,.469),(.871,.445))),
        'h145':(-.527,.893,(-.331,.038,.313),.646,
                ((.365,.188),(.425,.273),(.456,.468),(.844,.485),(.893,.455)))
    }[k]
    for material,offset,thick in (('ecMat',-.139,.264),('ecPanel',-.006,.014)):
        a.loft(material,[[(u,y,z+offset+v) for u,v in arc(2*w,thick,.037)]
                         for y,w in profile])
    w=profile[-1][1]
    a.pad('ecMat',(0,cap,z-.092),(2*w+.044,.042,.345),.061,1,.014)
    for side in SIDES:
        # H135's two swept rounded wings vs the deep D3 hood.
        end={'h135':.582,'h140':.659,'h145':.521}[k]
        a.loft('ecPitch',[[(side*(x+u),y,z-.08+v) for u,v in arc(.032,d,.014)]
                          for x,y,d in ((w+.034,end,.173),(w+.048,end+.055,.243),
                                        (w+.043,cap-.032,.301),(w+.016,cap,.312),(w-.01,cap+.013,.315))])
    for i,x in enumerate(xs):
        wide=.196 if k!='h135' else .18
        height=.247 if k!='h135' else .236
        o.display(a,('nav' if k=='h135' else 'pfd','eng','pfd')[i],x,ys,z+.029,wide,height)
        for side in SIDES:
            for j in range(8):
                key(a,x+side*(wide/2+.007),ys+(j-3.5)*height/8,z+.03,w=.008,h=.017)
            for j in range(6):
                key(a,x+(j-2.5)*wide/6,ys+side*(height/2+.007),z+.03,w=.015,h=.008)
        knob(a,x+wide/2,ys-height/2-.011,z+.026,.008)
    gap=(xs[0]+xs[1])/2
    o.display(a,'standby',gap,ys+.051,z+.028,.07,.074)
    telltales(a,0,cap-.047,z+.014,10 if k=='h145' else 8,2,.024)
    for i in range(2):
        for j in range(3):
            key(a,gap+.023*(j-1),ys-.085+i*.024,z+.009,
                'ecLED' if i==0 and j==0 else 'ecMat',.019,.016)
    for side in SIDES:
        x=xs[1]+side*.079
        knob(a,x,ys-.175,z+.003,.012)
        a.rod('ecTi',(x-.035,ys-.175,z+.003),(x-.035,ys-.161,z+.031),.0045)
        a.pin('ecGold',x-.035,ys-.161,z+.028,.006,.007)
        a.pin('ecPitch',.195*side,ys-.17,z+.001,.028,.015)
        a.pin('ecMat',.195*side,ys-.17,z+.016,.021,.005)
        for j in range(4):
            a.box('ecPewter',(.195*side,ys-.182+.008*j,z+.022),(.028,.002,.003))
    o.save(a,'Flight instruments')


def pedestal(o,k):
    a=Parts()
    twin=k not in ('h125','h130')
    x,z,end,w,peak={
        'h125':(0,-.54,.223,.181,.44),
        'h130':(-.212,-.55,-.065,.179,.428),
        'h135':(0,-.562,.212,.192,.397),
        'h140':(-.021,-.608,.308,.216,.42),
        'h145':(-.013,-.59,.261,.209,.416)
    }[k]
    slope=.265 if twin else .341
    flat=.278 if twin else .255
    start=z+.055
    mid=start+slope
    a.loft('ecPanel',[[(x+u,y+v,p) for u,v in arc(w,2*y,.015,4)]
                      for p,y in ((z-.152,peak/2),(start,peak/2),(mid,flat/2),(end,flat/2))])
    top=Parts()
    length=(slope**2+(peak-flat)**2)**.5
    top.box('ecMat',(x,.004,length/2),(w-.009,.009,length))
    if twin:
        # Twin Helionix controllers sit on the sloping part of the tunnel.
        for i in SIDES:
            u=x+i*w*.24
            trim(top,'ecPitch',(u,.012,.11),(w*.45,.016,.205),.01,1)
            trim(top,'ecGlass',(u,.021,.103),(w*.398,.004,.165),.006,1)
            rows=5 if k=='h140' else 4
            for row in range(rows):
                for col in range(3):
                    cx=u+.024*(col-1)
                    cz=.04+.146*row/rows
                    top.box('ecNavy',(cx,.024,cz),(.021,.002,.137/rows))
                    top.box('ecIce' if row==0 else 'ecType',(cx,.026,cz),(.013,.001,.003))
                    top.box('ecSmoke',(cx,.026,cz+.007),(.009,.001,.0015))
            top.box('ecLED',(u,.022,.194),(.019,.003,.002))
    else:
        trim(top,'ecPitch',(x,.013,.118),(.152,.018,.092),.009,1)
        top.box('ecGlass',(x,.023,.12),(.106,.006,.066))
        for j in range(4):
            top.box('ecIce' if j==1 else 'ecDove',(x-.011,.027,.1+j*.013),(.069,.001,.004))
        for i in SIDES:
            top.pin('ecTi',x+i*.066,.022,.132,.011,.013,1)
            for j in range(3):
                top.box('ecMat',(x+i*.063,.015,.025+j*.016),(.019,.014,.013))
        for j in range(5):
            top.box('ecAlert' if j==0 else 'ecPewter',(x+.021*(j-2),.015,.04),(.018,.014,.025))
    for n in range(2 if twin else 3):
        zz=length-.025-n*.033
        for j in range(7):
            u=x+.022*(j-3)
            top.box('ecPewter',(u,.012,zz),(.018,.009,.024))
            top.box('ecPitch',(u,.019,zz),(.015,.007,.018))
            top.box('ecLED' if (j+n)%5==1 else 'ecType',(u,.023,zz),(.007,.002,.003))
    for mat,(vertices,faces) in top.groups.items():
        v,f=a.groups[mat]
        n=len(v)
        v.extend((u,peak+(y*slope-p*(peak-flat))/length,
                    start+(p*slope+y*(peak-flat))/length) for u,y,p in vertices)
        f.extend(tuple(i+n for i in tri) for tri in faces)
    nrows={'h125':4,'h130':2,'h135':4,'h140':5,'h145':5}[k]
    for row in range(nrows):
        p=mid+.063+row*.062
        trim(a,'ecMat',(x,flat+.005,p),(w-.009,.014,.06),.005,1)
        for i in SIDES:
            for d,r,m in ((.01,.013,'ecTi'),(.017,.011,'ecPitch')):
                a.pin(m,x+i*(w/2-.026),flat+d,p,r,.012,1)
        if row==0:
            a.box('ecGlass',(x,flat+.013,p),(.088,.004,.024))
            for j in range(5):
                a.box('ecIce',(x+.015*(j-2),flat+.016,p),(.008,.003,.01))
        else:
            for j in range(5):
                q=x+.02*(j-2)
                a.pin('ecPewter',q,flat+.012,p,.007,.009,1)
                a.rod('ecTi',(q,flat+.021,p),(q,flat+.039,p+.006*(-1)**j),.003)
                a.box('ecLamp',(q,flat+.013,p-.017),(.011,.002,.003))
    for i in SIDES:
        a.rod('ecTi',(x+i*(w*.5-.004),peak,start),(x+i*(w*.5-.004),flat,mid),.005)
    o.save(a,'Pedestal')


def overhead(o,k,s):
    a=Parts()
    twin=k not in ('h125','h130')
    y=s.h-.078
    length,front,back,rows={
        'h125':(.485,.126,.149,3),'h130':(.578,.168,.176,4),
        'h135':(.59,.159,.282,6),'h140':(.628,.125,.291,6),'h145':(.648,.134,.253,7)
    }[k]
    z=-.359 if k!='h125' else -.405
    a.loft('ecMat',[[(u,y+.047+v,p) for u,v in arc(size*2,.102,.016)]
                  for size,p in ((front*.667,z),(front,z+.099),(back,z+length-.053),(back*.953,z+length))])
    for row in range(rows):
        t=(row+.5)/rows
        zz=z+.094+t*(length-.115)
        sw=front+(back-front)*t-.018
        count=int(sw/.019)
        trim(a,'ecPanel',(0,y-.009,zz),(2*sw,.011,.056),.006,1)
        for i in range(count):
            x=(i-(count-1)/2)*.036
            a.box('ecDove',(x,y-.015,zz-.02),(.017,.002,.002))
            if row==1 and i in (1,2):
                mov=Parts()
                trim(a,'ecPitch',(x,y-.017,zz),(.03,.006,.035),.004,1)
                pv=(x,y-.033,zz)
                trim(mov,'ecMat',pv,(.023,.012,.029),.004,0)
                mov.box('ecIce' if i==1 else 'ecGold',(x,y-.04,zz-.008),(.014,.003,.003))
                o.joint(mov,'Avionics master' if i==1 else 'Cabin lights',
                        'display' if i==1 else 'light',pv,(1,0,0),.39)
            elif row>=rows-2:
                a.pin('ecPitch',x,y-.014,zz,.012,-.01,1)
                a.pin('ecPewter',x,y-.024,zz,.007,-.004,1)
            else:
                a.pin('ecPitch',x,y-.014,zz,.01,-.007,1)
                a.rod('ecTi',(x,y-.02,zz),(x,y-.041,zz+.006*(-1)**i),.004)
                if row==0 and i in (0,count-1):
                    trim(a,'ecAlert',(x,y-.035,zz),(.019,.026,.027),.003,0)
    for j in SIDES:
        u=j*.042
        a.pin('ecTi',u,y-.012,z+.052,.019,-.01,1)
        a.pin('ecPitch',u,y-.022,z+.052,.016,-.019,1)
        a.box('ecType',(u,y-.042,z+.06),(.003,.002,.011))
    # Brake lever and guarded fuel cutoff. The light singles have a longer
    # pull handle than the central T-shaped lever of the twin installations.
    arm=.122 if twin else .193
    a.rod('ecMat',(-.024,y,z+.029),(-.024,y-.096,z+.029-arm),.011)
    a.rod('ecAlert' if twin else 'ecPitch',(-.073,y-.096,z+.029-arm),
          (.024,y-.096,z+.029-arm),.016)
    if not twin:
        a.rod('ecPewter',(.054,y,z+.013),(.054,y-.048,z-.073),.009)
        trim(a,'ecAlert',(.054,y-.05,z-.072),(.058,.039,.028),.008)
    else:
        a.line('ecPitch',.008,(.119,y-.003,z+.185),(.119,y-.049,z+.185),
               (.119,y-.049,z+.23),(.119,y-.003,z+.23))
    o.save(a,'Ceiling controls')


def cyclic_grip(c,k,x,z,pv):
    # The singles turn back across the knee before the grip turns upright.
    # The twin sticks rise towards the hand without the transverse elbow.
    if k=='h125':
        path=[(0,.19,-.037),(0,.276,-.057),(.007,.361,-.048),
              (.019,.419,-.017),(.043,.449,.016),(.069,.457,.056),(.082,.467,.084)]
    elif k=='h130':
        path=[(0,.208,-.048),(0,.303,-.066),(.005,.381,-.055),
              (.013,.434,-.018),(.024,.456,.029),(.029,.465,.087)]
    elif k=='h145':
        path=[(0,.27,-.007),(0,.357,.01),(0,.427,.047),(0,.474,.092)]
    else:
        path=[(0,.21,.004),(0,.313,.024),(0,.408,.073),(0,.477,.092)]
    tube=[pv]+[(x+u,y,z+t) for u,y,t in path]
    bead(c,'ecMat',tube,.015,16)
    for pt in tube[1:-1]:
        c.pin('ecMat',pt[0],pt[1]-.009,pt[2],.015,.018,1)
    x,_,p=tube[-1]
    if k in ('h125','h130'):
        c.rod('ecPanel',tube[-2],tube[-1],.018)
        # Offset thumb shelf, projecting stacked red buttons and trigger.
        profile=[(.455,0,0,.033,.04),(.475,.003,.005,.048,.053),
                 (.524,.003,.002,.045,.051),(.566,0,-.012,.043,.054),
                 (.596,-.009,-.034,.055,.057),(.615,-.019,-.046,.062,.047)]
        buttons=[(-.043,.632,.009,False),(-.042,.611,.009,False),
                 (-.021,.626,.009,False),(.004,.641,.009,True),(.004,.621,.007,True)]
        head=(-.02,-.041,.069,.052)
        trim(c,'ecPanel',(x-.022,.579,p-.018),(.036,.036,.044),.01)
        c.pin('ecPitch',x-.023,.58,p+.002,.009,.009)
        c.pin('ecPewter',x-.023,.58,p+.01,.005,.004)
        trim(c,'ecAlert',(x,.576,p-.05),(.015,.034,.015),.004,0)
    elif k=='h145':
        # D-3: flared thumb pad on the left, tall twin wells on the right.
        profile=[(.465,0,0,.04,.043),(.488,-.004,0,.054,.056),
                 (.515,-.006,0,.038,.049),(.576,.009,-.011,.044,.054),
                 (.602,.013,-.016,.057,.053),(.614,.014,-.018,.063,.049)]
        head=(.001,-.02,.085,.051)
        buttons=[(-.035,.63,.008,True),(-.015,.64,.011,False),(.007,.636,.007,True),
                 (.031,.644,.01,True),(-.018,.617,.01,False),(.006,.616,.007,False),
                 (.032,.619,.011,True)]
        for j in range(12):
            y=.516+.006*j
            c.rod('ecMat',(x+.011+j*.0014,y,p+.004-j*.001),
                  (x+.014+j*.0014,y+.004,p-.012-j*.001),.0018,6)
        c.pin('ecPitch',x-.009,.553,p-.008,.01,-.015,0)
        c.pin('ecAlert',x-.024,.553,p-.008,.007,-.006,0)
    else:
        # H135 reference also used for the obscured H140 hand controls.
        profile=[(.464,0,0,.036,.04),(.482,0,0,.046,.052),(.536,0,-.012,.038,.047),
                 (.578,-.007,-.032,.044,.057),(.612,-.014,-.043,.067,.055)]
        head=(-.015,-.044,.078,.058)
        buttons=[(-.04,.625,.009,False),(-.022,.641,.008,True),(-.017,.616,.011,False),
                 (.006,.637,.009,True),(.008,.615,.008,False)]
        if k=='h135':
            for j in range(3):
                c.pin('ecMat',x-.002*j,.512+j*.023,p-.008-j*.01,.021,.008,1)
        else:
            # The H140 cabin view does not resolve the individual switches.
            buttons=[]
            trim(c,'ecPanel',(x-.015,.626,p-.014),(.066,.039,.006),.008)
        c.rod('ecPitch',(x,.599,p-.061),(x,.563,p-.055),.007)
    c.loft('ecPanel',[[(x+dx+u,y,p+t+v) for u,v in arc(w,d,.018,5)]
                      for y,dx,t,w,d in profile])
    dx,t,w,d=head
    trim(c,'ecMat',(x+dx,.626,p+t),(w,.051,d),.014)
    face=p+t+d/2
    for u,y,r,red in buttons:
        c.pin('ecPitch',x+u,y,face-.005,r+.002,.012)
        c.pin('ecAlert' if red else 'ecPewter',x+u,y,face+.007,r*.72,.005)
        if not red:c.pin('ecMat',x+u,y,face+.012,r*.55,.002)


def collective_grip(c,k,u,pv):
    def axis(t):
        return (u,.276+(.143-t)*.173,t)
    c.rod('ecMat',pv,axis(-.214),.015)
    if k in ('h125','h130'):
        # Twist sleeve with longitudinal fluting and end stops. EC130's
        # outboard installation exposes the gaiter beside the left seat.
        if k=='h130':
            c.loft('ecSmoke',[[(u+a,axis(t)[1]+b,t) for a,b in arc(w,h,.014)]
                    for t,w,h in ((.131,.057,.049),(.099,.063,.064),(.059,.053,.048),
                                  (.042,.054,.05),(-.022,.038,.036))])
            c.rod('ecTi',axis(-.019),axis(-.197),.018)
        else:
            c.rod('ecPanel',axis(.11),axis(-.072),.019)
            c.rod('ecPitch',axis(-.07),axis(-.19),.018)
        for t in (-.07,-.19):
            c.rod('ecPewter',axis(t+.005),axis(t-.006),.025)
        for j in range(14):
            angle=tau*j/14
            c.rod('ecMat',*((u+.018*cos(angle),axis(t)[1]+.018*sin(angle),t)
                             for t in (-.076,-.186)),.0032,6)
        trim(c,'ecPanel',(u,.352,-.229),(.057,.051,.079),.013,0)
        for i in SIDES:
            trim(c,'ecPitch',(u+i*.016,.382,-.244),(.018,.014,.026),.004,0)
        c.pin('ecMat',u,.377,-.213,.014,.011,1)
        c.pin('ecGold' if k=='h130' else 'ecPewter',u,.388,-.213,.008,.006,1)
        return
    if k=='h145':
        # Curved neck with a two-level switch box and a recessed end button.
        c.loft('ecMat',[[(u+a,y+b,t) for a,b in arc(w,d,.021)]
                for t,y,w,d in ((.04,.294,.033,.034),(-.054,.31,.038,.042),
                    (-.114,.323,.043,.047),(-.16,.342,.044,.043),(-.216,.355,.039,.037))])
        trim(c,'ecPanel',(u,.357,-.237),(.066,.048,.083),.012,0)
        trim(c,'ecMat',(u,.387,-.256),(.066,.026,.041),.006,0)
        trim(c,'ecPitch',(u-.021,.404,-.256),(.017,.013,.025),.004,0)
        for t in (-.158,-.099):
            c.pin('ecPitch',u-.022,axis(t)[1]+.011,t,.004,-.002,0)
        c.rod('ecPitch',(u,.339,-.23),(u-.018,.318,-.23),.012)
        c.pin('ecAlert',u-.015,.318,-.23,.014,-.014,0)
        c.pin('ecPitch',u-.029,.318,-.23,.011,-.001,0)
        c.pin('ecOrange',u-.03,.318,-.23,.004,-.001,0)
        keys=[(0,.4,-.256,.009),(.021,.4,-.256,.009),(-.023,.381,-.216,.006),
              (-.009,.381,-.216,.005),(.006,.381,-.216,.007),(.022,.381,-.216,.009)]
    else:
        c.rod('ecPitch',axis(-.043),axis(-.212),.021)
        trim(c,'ecPanel',(u,.354,-.238),(.064,.052,.09),.008,0)
        if k=='h140':
            trim(c,'ecMat',(u,.382,-.238),(.055,.006,.079),.006,1)
            return
        for j in range(12):
            t=j*tau/12
            c.rod('ecPanel',*((u+.021*cos(t),axis(p)[1]+.021*sin(t),p)
                                for p in (-.05,-.194)),.002,6)
        for j in (-1,0,1):
            c.pin('ecPitch',u+j*.02-.008,.386,-.261,.011,.016,0)
        trim(c,'ecAlert',(u+.02,.389,-.208),(.014,.022,.021),.004,0)
        keys=[(-.019,.38,-.23,.007),(0,.38,-.23,.011),(.021,.38,-.23,.007),
              (-.015,.38,-.208,.007)]
    for dx,y,t,r in keys:
        c.pin('ecPitch',u+dx,y,t,r,.008,1)
        c.pin('ecAlert' if dx==-.023 else 'ecPewter',u+dx,y+.008,t,r*.73,.004,1)


def controls(o,k,x):
    side='L' if x<0 else 'R'
    twin=k not in ('h125','h130')
    a=Parts()
    z={'h125':-.309,'h130':-.32,'h135':-.312,'h140':-.344,'h145':-.333}[k]
    c=Parts()
    for j in range(6):
        a.pin('ecMat' if j%2 else 'ecPitch',x,.009+.009*j,z,.069-.0058*j,.01,1)
    a.pin('ecTi',x,.062,z,.031,.007,1)
    pv=(x,.082,z)
    c.pin('ecMat',x,.073,z,.022,.041,1)
    cyclic_grip(c,k,x,z,pv)
    o.joint(c,'Cyclic '+side,'ailerons',pv,(0,0,1),-.128 if twin else -.143)
    o.rig[-1]['pitch']=.113 if twin else .101
    # Collective pivot carried by its own inboard or port-side bracket.
    u=x-.258
    a.pad('ecMat',(u,.124,.138),(.061,.23,.182),.026,0)
    a.pin('ecTi',u-.026,.218,.143,.031,.052,0)
    c=Parts()
    pv=(u,.276,.143)
    c.pin('ecPewter',u-.022,.276,.143,.023,.044,0)
    collective_grip(c,k,u,pv)
    o.joint(c,'Collective '+side,'collective',pv,(1,0,0),.362 if twin else .418)
    for i in SIDES:
        u=x+i*(.103 if twin else .094)
        b=Parts()
        p=-.637 if twin else -.593
        a.box('ecMat',(u,.008,p+.026),(.119,.016,.26))
        for j in SIDES:
            a.rod('ecPewter',(u+j*.048,.024,p-.082),(u+j*.048,.024,p+.161),.009)
            b.rod('ecPanel',(u+j*.038,.055,p+.058),(u+j*.038,.184,p-.015),.009)
        b.pin('ecTi',u-.058,.055,p+.058,.014,.116,0)
        trim(b,'ecPitch',(u,.184,p),(.136,.075,.032),.012)
        for j in range(4):
            b.box('ecPewter',(u,.161+j*.015,p+.018),(.118,.004,.006))
        o.joint(b,'Pedal '+side+('1' if i<0 else '2'),'yaw',
                (u,.057,p+.058),(1,0,0),0,(0,0,-i*.045))
    o.save(a,'Control mounts '+side)


def seat(a,k,s,x,z,w,style,d=1):
    """Seat coordinates use positive local Z towards the backrest."""
    front=style=='crew'
    bench=style=='bench'
    medical=style=='medic'
    ht=.341 if not bench else .366
    hide=s.hide
    face=s.insert
    if medical:
        hide,face=('ecInk','ecBlue') if k=='h135' else ('ecPanel','ecWave')
    if front and k=='h145':hide,face='ecOat','ecChalk'
    def pt(u,y,r):return x+u,y,z+d*r
    pitch=.171 if bench else .192
    for i in SIDES:
        u=i*w*.326
        if not bench:
            trim(a,'ecTi',pt(u,.016,.008),(.032,.029,.511 if front else .404),.006,1)
            for j in range(4):
                a.pin('ecPitch',*pt(u,.031,-.2+.034*j),.004,.003,1)
            for j in SIDES:
                a.rod('ecPewter',pt(u,.04,j*.139),pt(u,.251,-j*.125),.016)
                a.pin('ecTi',*pt(u-.018,.139,.011),.023,.036,0)
        a.box('ecMat',pt(u,.229,.033),(.03,.053,.311))
        a.pin('ecPewter',*pt(i*(w/2-.019),ht-.018,pitch),.046,i*.019,0)
        a.pin('ecTi',*pt(i*w/2,ht-.018,pitch),.025,i*.006,0)
    if front:
        a.line('ecTi',.006,pt(-.096,.214,-.113),pt(-.096,.217,-.208),
               pt(.096,.217,-.208),pt(.096,.214,-.113))
        a.rod('ecGold',pt(-.057,.216,-.208),pt(.057,.216,-.208),.009)
        a.rod('ecPitch',pt(w/2,.311,.189),pt(w/2,.251,.049),.009)
        a.pin('ecPewter',*pt(w/2,.25,.044),.017,.009,0)
    elif not bench:
        trim(a,'ecMat',pt(0,.161,0),(w*.567,.206,.243),.024,1)
    a.pad(hide,pt(0,ht-.055,0),(w,.105,.392),.054,1,.022)
    a.pad(face,pt(0,ht-.004,-.028),(w*.744,.039,.339),.042,1,.013)
    for row in range(3 if k in ('h125','h130') else 2):
        a.box(hide,pt(0,ht+.015,-.128+.061*row),(w*.687,.002,.003))
    # Tapered shoulder shells, scalloped lumbar panels and contrasting welt.
    shape={
        'h125':[(0,.93),(.174,.884),(.426,1),(.518,.873),(.617,.665)],
        'h130':[(0,.89),(.195,.818),(.471,.93),(.561,.798),(.678,.553)],
        'h135':[(0,.97),(.287,.958),(.493,.989),(.563,.876)],
        'h140':[(0,.932),(.245,.884),(.489,.921),(.636,.711)],
        'h145':[(0,.943),(.177,.889),(.473,1),(.581,.835),(.663,.647)]
    }[k]
    if bench:shape=[(u*.9,l) for u,l in shape]
    for m,scale,offset,t in ((hide,1,.014,.101),(face,.697,-.045,.054)):
        a.loft(m,[[pt(u,ht+v,pitch+offset+r+v*.133)
                   for u,r in arc(w*f*scale,t,.039,4)] for v,f in shape])
    high=ht+shape[-1][0]
    if k=='h125':
        # Pronounced central seam and the two curved kidney panels on 8948.
        for side in SIDES:
            a.loft('ecNavy',[[pt(side*u+v,ht+y,pitch-.073+y*.133+r)
                   for v,r in arc(b,.024,.009,3)]
                   for y,u,b in ((.037,.048,.061),(.113,.065,.089),
                                 (.301,.068,.083),(.397,.044,.048))])
            bead(a,'ecDenim',[pt(side*u,ht+y,pitch-.086+y*.133)
                 for y,u in ((.047,.019),(.142,.024),(.292,.028),(.394,.019))],.002)
    elif k=='h130':
        # Wide stitched shoulders, orange piping and a reinforced webbing guide.
        for side in SIDES:
            bead(a,'ecOrange',[pt(side*w*f*.448,ht+dy,pitch-.035+dy*.133)
                 for dy,f in shape],.004)
            trim(a,'ecMoss',pt(side*w*.231,high-.075,pitch-.011),(.083,.047,.023),.011)
        for j in range(3):
            v=.139+j*.068
            a.rod('ecMoss',pt(-.096,ht+v,pitch-.073+v*.133),
                  pt(.096,ht+v,pitch-.073+v*.133),.0025)
    elif k=='h145':
        # A single transverse harness bar and the horizontal leather rolls
        # are especially visible from the narrow gap between the middle seats.
        trim(a,'ecCord',pt(0,high-.072,pitch-.008),(w*.65,.052,.021),.013)
        a.rod('ecTi',pt(-w*.30,high-.078,pitch-.024),
              pt(w*.30,high-.078,pitch-.024),.009)
        for j in range(4):
            y=.094+j*.113
            a.pad(face,pt(0,ht+y,pitch-.065+y*.133),
                  (w*.366,.107,.032),.023,2,.008)
    elif medical and k=='h135':
        trim(a,'ecMint',pt(0,high-.035,pitch-.012),(.277,.089,.036),.016)
        for side in SIDES:
            a.rod('ecBlue',pt(side*.144,.418,pitch-.004),
                  pt(side*.147,high-.036,pitch+.063),.015)
    for i in SIDES:
        bead(a,'ecOrange' if k=='h130' else s.trim,
             [pt(i*w*f*.337,ht+v,pitch-.066+v*.133) for v,f in shape],.0022,5)
    if k=='h140':
        a.line('ecMat',.013,pt(-.107,high-.012,pitch+.105),pt(-.065,high+.109,pitch+.105),
               pt(.065,high+.109,pitch+.105),pt(.107,high-.012,pitch+.105))
        for side in SIDES:
            a.rod('ecPewter',pt(side*.139,high-.229,pitch+.159),
                  pt(side*.092,high+.037,pitch+.106),.012)
            a.pin('ecTi',*pt(side*.105,high-.008,pitch+.105),.018,.021,2)
        trim(a,'ecPanel',pt(0,high+.106,pitch+.104),(.144,.036,.042),.014)
        for t in range(4):
            trim(a,'ecPewter',pt(0,high-.064-.064*t,pitch+.161-.008*t),
                 (.216,.031,.014),.011)
    else:
        hh=.125 if bench else .152
        for i in SIDES:
            a.pin('ecTi',*pt(i*.049,high-.014,pitch+.09),.009,.072,1)
        a.pad(hide,pt(0,high+.043,pitch+.063),(w*.594,hh,.127),.052,2,.021)
        trim(a,face,pt(0,high+.046,pitch),(.51*w,hh*.73,.02),.037)
    if not bench:
        # Expandable map pocket with a folded card and elastic mouth.
        trim(a,hide,pt(0,.581,pitch+.113),(w*.781,.204,.051),.026)
        trim(a,'ecType',pt(.03,.686,pitch+.126),(.153,.072,.009),.006)
        a.box('ecBlue',pt(.03,.702,pitch+.132),(.129,.009,.003))
        a.rod('ecStrap',pt(-.37*w,.664,pitch+.142),pt(.37*w,.664,pitch+.142),.006)
    strap='ecChalk' if k=='h145' else 'ecStrap'
    for i in SIDES:
        u=i*w*.231
        top=high-.075
        trim(a,'ecPitch',pt(u,top,pitch+.002),(.066,.029,.022),.007)
        band(a,strap,[pt(u,top,pitch+.006),pt(u,top-.016,pitch-.032),
                      pt(i*w*.197,.52,pitch-.087),pt(i*w*.169,.409,.063),
                      pt(i*.023,ht+.032,-.039)],.038)
        trim(a,'ecTi',pt(i*w*.201,.554,pitch-.091),(.052,.042,.011),.006)
        trim(a,strap,pt(i*w*.201,.554,pitch-.097),(.032,.02,.007),.003)
        band(a,strap,[pt(i*w*.465,ht-.027,.091),pt(i*w*.405,ht+.027,.045),
                     pt(i*.026,ht+.032,-.039)],.035)
    a.pin('ecPitch',*pt(0,ht+.019,-.043),.034,.023,1)
    a.pin('ecTi',*pt(0,ht+.042,-.043),.023,.006,1)
    a.box('ecAlert',pt(0,ht+.047,-.043),(.026,.005,.012))


def seating(o,k,s):
    # Positive direction faces the windscreen, negative faces the tail.
    a=Parts()
    crew=[s.pilot,-s.pilot] if k!='h130' else [s.pilot,.118,.602]
    for n,x in enumerate(crew):
        seat(a,k,s,x,.117,.403 if k!='h130' else .42,'crew')
        if not n or k not in ('h125','h130'):
            controls(o,k,x)
    o.save(a,'Cabin front seats')
    a=Parts()
    if k=='h125':
        for i in SIDES:
            trim(a,'ecPanel',(i*.348,.145,.988),(.681,.27,.418),.031)
            for j in SIDES:
                seat(a,k,s,i*.348+j*.172,.995,.335,'bench')
                a.pin('ecTi',i*.348+j*.236,.224,.764,.029,.02)
                a.pin('ecPitch',i*.348+j*.236,.224,.784,.016,.005)
            a.box('ecMat',(i*.348,.137,.772),(.43,.089,.018))
            a.box('ecTi',(i*.348,.163,.761),(.118,.016,.011))
        n=4
    elif k=='h130':
        for x in (-.609,-.203,.203,.609):
            seat(a,k,s,x,1.08,.393,'tour')
            for j in SIDES:
                a.rod('ecTi',(x+j*.13,.213,.945),(x+j*.13,.041,1.216),.019)
        n=4
    elif k=='h145':
        for x in (-.475,0,.475):
            seat(a,k,s,x,.92,.429,'pax',-1)
            seat(a,k,s,x,2.801,.429,'pax')
        seat(a,k,s,-.474,1.847,.427,'pax',-1)
        seat(a,k,s,0,1.838,.427,'pax')
        n=8
    elif k=='h140':
        seat(a,k,s,.366,.932,.414,'medic',-1)
        seat(a,k,s,.366,2.605,.414,'medic')
        n=2
    else:
        seat(a,k,s,.358,1.938,.414,'medic')
        n=1
    o.save(a,'Cabin seating')
    return n+len(crew)


def cameras(o,k,s):
    labels=[]
    def add(eye,target,fov,zh,en,ja):
        o.view(eye,target,fov)
        labels.append([zh,en,ja])
    port=k=='h130'
    pilot=s.pilot
    x=-.179 if port else 0
    add((x,1.028,.245),(x,.571,-.564),78,'駕駛艙全景','Flight deck','操縦室全景')
    add((pilot,1.007,.106),(pilot*.722,.661,-.567),73,
        '左座駕駛' if port else '右座駕駛','Left pilot' if port else 'Right pilot',
        '左操縦席' if port else '右操縦席')
    add((.602 if port else -pilot,1.018,.081),(x if port else -pilot*.57,.608,-.565),78,
        '前排乘客' if k in ('h125','h130') else '左座駕駛',
        'Front passenger' if k in ('h125','h130') else 'Left pilot',
        '前列乗客席' if k in ('h125','h130') else '左操縦席')
    add((x+.012,.849,.167),(x,.27,-.232),68,'操縱桿與中控台','Controls and pedestal','操縦桿と中央卓')
    add((x*.55,.728,.162),(0,s.h-.104,-.159),66,'頂板與旋翼煞車','Overhead and rotor brake','天井操作盤とローターブレーキ')
    if k in ('h125','h130'):
        add((-.129 if port else 0,.997,.474 if port else .363),(0,.653,1.204 if port else 1.111),81,
            '觀光四人座' if port else '雙人椅組','Four tour seats' if port else 'Split benches',
            '遊覧用の後列席' if port else '分割式ベンチ')
        add((-.204 if port else 0,1.036,1.095 if port else .985),(x,.703,-.498),76,
            '後排前望','Forward from rear row','後列から前方')
        add((.408,.943,.776),(-s.w,.594,.852),75,'左側滑門','Port sliding door','左側スライドドア')
        add((-.405,.722,.825),(.515,.462,.385),77,'座椅與收納','Seat fittings and stowage','座席と収納')
    elif k=='h145':
        add((.468,1.09,1.159),(-.142,.668,2.706),78,'三排客艙','Three cabin rows','三列の客室')
        add((.425,1.031,2.705),(-.137,.693,.746),77,'後排前望','Forward from aft row','後列から前方')
        add((.58,.882,1.751),(-.411,.698,1.757),82,'錯向雙座','Offset middle pair','互い違いの中央席')
        add((-.556,1.031,1.23),(.693,.655,.986),79,'右側滑門','Starboard sliding door','右側スライドドア')
    else:
        add((-.203,1.037,s.rear-.175),(-.098,.478,.757),76,
            '後門裝載視角','From loading doors','後部搬入口から')
        add((-.088,1.024,.625),(-.033,.456,s.rear-.359),79,
            '救護艙全景','Medical cabin','救急キャビン')
        if k=='h140':
            add((-.423,.953,2.212),(.538,.665,1.847),71,
                '監視器與氣瓶架','Monitor and cylinder rack','モニターとボンベ架台')
        else:
            add((.304,.944,1.716),(.397,.664,.658),68,
                '機載醫療櫃','Medical cabinet','医療機器ラック')
        add((.332,1.05,1.312),(-.352,.311,1.779),83,'擔架固定座','Stretcher mount','担架固定部')
    if k=='h125':
        add((.251,.793,.472),(-.177,.664,1.153),56,
            '雙人椅與肩帶扣','Paired backrests','二人掛け席と肩ベルト')
    elif k=='h130':
        add((-.061,.67,-.033),(-.246,.423,-.472),52,
            '雙出風球與電台','Eyeball vents and radio','吹出口と無線機')
    elif k=='h135':
        add((-.151,.714,2.681),(.345,.315,2.507),61,
            '後艙急救背袋','Aft equipment bags','後部の救急バッグ')
    elif k=='h140':
        add((.121,1.123,1.376),(.367,.965,.734),57,
            '開孔頭枕骨架','Open headrest frame','ヘッドレストフレーム')
    else:
        add((.223,.902,.292),(.238,1.152,.057),62,
            '頂掛耳機','Suspended headset','吊り下げ式ヘッドセット')
    return labels


def air_outlet(a,x,y,z,r):
    for mat,b,d in (('ecPewter',1,0),('ecType',.87,.007),('ecMat',.732,.011),('ecPitch',.54,.015)):
        a.pin(mat,x,y-d,z,r*b,-.008,1)
    for i in (-1,0,1):
        a.box('ecSmoke',(x+.007*i,y-.024,z),(.002,.003,r*.79))


def cabin_liner(o,k,s):
    a=Parts()
    w,h=s.w,s.h
    # Moulded overhead channels, service panels and floor tie-downs.
    if k=='h125':
        trim(a,'ecSmoke',(0,h-.013,.729),(.306,.042,1.159),.096,1)
        for j in SIDES:
            trim(a,'ecDove',(j*.391,h-.018,.815),(.334,.044,.505),.081,1)
            for i in SIDES:
                x=j*.391+i*.087
                air_outlet(a,x,h-.041,.805,.037)
                a.pin('ecLamp',x,h-.041,.927,.03,-.006,1)
            for z in (.477,.656):
                a.pin('ecPewter',j*.109,h-.035,z,.033,-.021,1)
                a.pin('ecPitch',j*.109,h-.056,z,.025,-.009,1)
        for i in range(10):
            a.box('ecMat',(0,h-.037,.834+.022*i),(.193,.006,.011))
        # Front seat-mounted fire bottle, sling and document wallet.
        a.pin('ecAlert',-.467,.124,.202,.063,.31)
        for z in (.253,.444):
            a.pin('ecMat',-.467,.124,z,.067,.023)
        a.pin('ecTi',-.467,.124,.514,.025,.041)
        a.rod('ecPitch',(-.467,.146,.547),(-.412,.163,.482),.012)
        trim(a,'ecNavy',(-.345,.186,-.704),(.396,.28,.07),.035)
        trim(a,'ecType',(-.367,.304,-.698),(.253,.115,.032),.008)
        trim(a,'ecGold',(-.347,.235,-.663),(.067,.037,.009))
        for i in SIDES:
            a.rod('ecPewter',(-.345+i*.141,.019,-.688),(-.345+i*.141,.314,-.769),.009)
    elif k=='h130':
        # Broad EC130 roof fairing, sculpted ventilation ducts above the tour row.
        a.pad('ecMat',(0,h-.007,.747),(.684,.079,.934),.231,1,.019)
        trim(a,'ecPewter',(0,h-.046,.716),(.495,.018,.717),.128,1)
        trim(a,'ecHaze',(0,h-.057,.742),(.419,.009,.625),.097,1)
        for j in SIDES:
            trim(a,'ecMoss',(j*.436,h-.016,.68),(.209,.048,1.019),.092,1)
            for z in (.274,.607,.788):
                air_outlet(a,j*.44,h-.041,z,.038)
                a.pin('ecLamp',j*.44,h-.043,z+.083,.022,-.009,1)
            for i in range(8):
                a.box('ecMat',(j*.084,h-.062,.537+.021*i),(.104,.004,.009))
        # Two passenger footrests run up to the chin glazing.
        for x in (.118,.583):
            trim(a,'ecInk',(x,.019,-.442),(.335,.034,.415),.042,1)
            a.line('ecPewter',.016,(x-.128,.024,-.531),(x-.128,.131,-.62),
                   (x+.128,.131,-.62),(x+.128,.024,-.531))
            a.rod('ecPitch',(x-.11,.132,-.621),(x+.11,.132,-.621),.022)
            for n in range(8):
                a.box('ecPanel',(x,.037,-.317-.025*n),(.274,.003,.009))
        # Coiled headset cord with padded ear cups hung at starboard trim.
        a.line('ecPitch',.011,(.659,1.176,.321),(.655,1.206,.421),(.657,1.17,.514))
        for z in (.319,.514):
            a.rod('ecMat',(.658,1.176,z),(.66,1.079,z),.009)
            a.pin('ecSeal',.659,1.044,z-.028,.056,.054)
            a.pin('ecOlive',.659,1.044,z-.021,.058,.042)
        bead(a,'ecPitch',[(.681+.008*cos(i*.84),.993-.004*i,.321+.008*sin(i*.84))
                          for i in range(63)],.0028)
        a.rod('ecPitch',(.681,.746,.329),(.865,.524,.288),.004)
    elif k=='h135':
        for j in SIDES:
            trim(a,'ecSmoke',(j*.483,h-.015,1.638),(.187,.034,2.334),.058,1)
            for z in (.681,1.28,1.892,2.465):
                trim(a,'ecMat',(j*.483,h-.038,z),(.081,.014,.294),.024,1)
                trim(a,'ecLamp',(j*.483,h-.048,z),(.062,.009,.269),.021,1)
            air_outlet(a,j*.146,h-.031,.532,.042)
            air_outlet(a,j*.146,h-.031,2.354,.042)
        trim(a,'ecDove',(0,h-.018,1.536),(.434,.043,2.341),.068,1)
        for i in range(5):
            a.rod('ecPewter',(-.088+i*.044,h-.045,.79),(-.088+i*.044,h-.045,1.55),.011)
        for i in range(3):
            trim(a,'ecBlue',(0,h-.06,1.723+i*.148),(.212,.038,.083),.017,1)
            for j in SIDES:
                a.pin('ecGold',.058*j,h-.079,1.723+i*.148,.021,-.01,1)
        # Medical gas line, recognisable hanging reel and interphone.
        bead(a,'ecBlue',[(-.31+.031*cos(i*.66),h-.03-.004*i,.822+.031*sin(i*.66))
                         for i in range(97)],.005)
        a.line('ecBlue',.005,(-.31,h-.03,.822),(-.31,h-.019,.759),(-.017,h-.027,.759))
        a.pin('ecMat',-.286,h-.411,.838,.011,-.04,1)
    elif k=='h140':
        # Four straight rails in the demonstration HEMS ceiling, side task
        # lights and an equipment strip in the raised centre channel.
        for side in SIDES:
            for u in (.158,.445):
                x=u*side
                trim(a,'ecSmoke',(x,h-.014,1.747),(.041,.029,2.898),.009,1)
                a.box('ecPanel',(x,h-.03,1.747),(.017,.007,2.886))
                for i in range(28):
                    a.pin('ecPitch',x,h-.034,.371+.101*i,.005,-.002,1)
            for z in (.966,2.481):
                trim(a,'ecTi',(.529*side,h-.013,z),(.118,.034,1.138),.017,1)
                trim(a,'ecLamp',(.529*side,h-.031,z),(.096,.012,1.109),.015,1)
                for j in SIDES:
                    a.pin('ecPitch',.529*side,h-.037,z+j*.45,.032,-.008,1)
                    a.pin('ecType',.529*side,h-.045,z+j*.45,.025,-.005,1)
            for z in (.551,1.364,2.246,2.91):
                air_outlet(a,.077*side,h-.012,z,.036)
        for z in (.967,1.801,2.623):
            trim(a,'ecDove',(0,h-.017,z),(.223,.039,.298),.068,1)
            trim(a,'ecMat',(0,h-.04,z),(.158,.013,.098),.043,1)
            for side in SIDES:
                a.pin('ecTi',.034*side,h-.048,z,.022,-.012,1)
    else:
        # Padded BK117 transport headliner, long centre air box and individual
        # passenger service units. The side glazing has separate sill pockets.
        a.pad('ecHaze',(0,h-.009,1.775),(.422,.08,2.837),.118,1,.022)
        trim(a,'ecChalk',(0,h-.051,1.779),(.373,.017,2.627),.088,1)
        for z in (.724,1.526,2.397,3.006):
            trim(a,'ecPewter',(0,h-.067,z),(.281,.023,.199),.045,1)
            for i in SIDES:
                air_outlet(a,.082*i,h-.08,z,.038)
            a.pin('ecLamp',0,h-.08,z,.03,-.008,1)
        for i in SIDES:
            for z in (1.439,2.327,2.989):
                trim(a,'ecHaze',(.456*i,h-.011,z),(.197,.036,.384),.038,1)
                trim(a,'ecLamp',(.456*i,h-.032,z),(.047,.012,.284),.019,1)
            for z in (2.03,2.756):
                a.pad('ecBiscuit',(.749*i,.235,z),(.067,.297,.587),.062,0)
                trim(a,'ecOat',(.721*i,.307,z),(.058,.032,.503),.015,0)
                for t in SIDES:
                    a.pin('ecTi',.692*i,.304,z+t*.207,.008,-i*.006,0)
    # Exposed floor tracks, joining plates and quick-release points.
    if k in ('h135','h140','h145'):
        tracks={'h135':(.057,.619),'h140':(.035,.64),'h145':(-.624,-.211,.209,.624)}[k]
        for x in tracks:
            length=s.rear-.565
            a.box('ecTi',(x,.005,.504+length/2),(.031,.009,length))
            a.box('ecPanel',(x,.011,.504+length/2),(.014,.004,length-.01))
            for j in range(23):
                a.pin('ecPitch',x,.013,.526+j*length/23,.009,.002,1)
    else:
        for side in SIDES:
            for z in (.509,.704):
                a.pin('ecTi',side*.529,.002,z,.029,.005,1)
                a.pin('ecPitch',side*.529,.007,z,.02,.003,1)
                a.rod('ecPewter',(side*.499,.013,z),(side*.558,.013,z),.004)
    o.save(a,'Cabin lining and fittings')


def placard(a,model,x,y,z):
    # Inlaid seven-segment identification plaque. Local, unlit graphics.
    glyph={'h':'bcefg','0':'abcdef','1':'bc','2':'abdeg','3':'abcdg','4':'bcfg','5':'acdfg'}
    trim(a,'ecPitch',(x,y,z),(.071,.025,.005),.003)
    for n,c in enumerate(model):
        for i,(u,v,horiz) in enumerate(((0,1,1),(1,.5,0),(1,-.5,0),(0,-1,1),
                                       (-1,-.5,0),(-1,.5,0),(0,0,1))):
            if 'abcdefg'[i] in glyph[c]:
                a.box('ecType',(x+.013*(n-1.5)+.004*u,y+.007*v,z+.003),
                      (.007 if horiz else .0015,.0015 if horiz else .006,.001))
    for j in SIDES:
        a.pin('ecTi',x+.031*j,y,z+.003,.0015,.001)


def finishing(o,k,s):
    """Independent fittings based on the panel photos of each version."""
    a=Parts()
    # A compass on the instrument coaming or centre post. The card and
    # centre index are fixed; only the main instruments use live artwork.
    q,y,z={'h125':(.019,.911,-.547),'h130':(-.164,.94,-.569),
           'h135':(0,.964,-.74),'h140':(0,1.035,-.751),'h145':(0,.957,-.576)}[k]
    if k in ('h135','h140'):
        a.rod('ecPitch',(0,y,z-.041),(0,y+.044,s.nose+(s.header-s.nose)*((y+.044)/(s.h-.115))**2.45),.014)
    else:
        trim(a,'ecPitch',(q,y-.049,z-.03),(.072,.033,.073),.007)
    trim(a,'ecMat',(q,y,z-.028),(.107,.078,.088),.021)
    trim(a,'ecPitch',(q,y,z+.017),(.09,.051,.012),.012)
    for j in range(-6,7):
        a.box('ecType',(q+j*.006,y-.004,z+.024),(.0016,.018 if j%3==0 else .008,.002))
    a.box('ecGold',(q,y+.016,z+.024),(.002,.014,.003))
    if k=='h125':
        placard(a,k,-.171,.765,-.501)
        # Pilot chart clip, upper eyebrow screws and tie-downs.
        trim(a,'ecMat',(-.283,.429,-.548),(.196,.055,.143),.014,1)
        a.rod('ecTi',(-.376,.431,-.469),(-.186,.431,-.469),.006)
        # Retaining jaw, folded reference paper and spring tabs.
        trim(a,'ecChalk',(-.278,.46,-.526),(.165,.008,.104),.005,1)
        for j in range(6):
            a.box('ecSmoke',(-.281,.465,-.562+j*.012),(.114,.002,.002))
        for u in (-.341,-.227):
            a.line('ecTi',.004,(u,.43,-.469),(u,.469,-.477),(u,.469,-.501))
        for x in (-.353,-.222):
            a.pin('ecPewter',x,.428,-.466,.009,.008)
        # Retaining tether beside the engine selector.
        a.line('ecAlert',.004,(.34,.466,-.47),(.341,.441,-.455),(.328,.416,-.439))
        trim(a,'ecAlert',(.328,.38,-.439),(.029,.081,.006),.005)
        for i in range(6):
            a.box('ecType',(.328,.36+.008*i,-.435),(.016,.002,.001))
    elif k=='h130':
        placard(a,k,.034,.711,-.479)
        for i in range(5):
            a.box('ecPewter',(.034,.663-i*.009,-.478),(.062-.004*i,.002,.002))
        # EC130 passenger side of the centre post has an extended handrail.
        a.line('ecPanel',.017,(.071,.426,-.652),(.182,.425,-.59),
               (.55,.425,-.563),(.728,.424,-.72),(.815,.425,-.697))
        a.rod('ecMat',(.192,.424,-.59),(.548,.425,-.564),.022)
        a.rod('ecMat',(.082,.425,-.642),(.035,.423,-.885),.019)
    elif k=='h135':
        placard(a,k,-.139,.514,-.491)
        # Small recording camera and its clamp on the centre windshield tube.
        trim(a,'ecSeal',(-.007,.889,-.812),(.097,.054,.077),.008)
        trim(a,'ecPewter',(-.007,.889,-.771),(.068,.041,.008),.004)
        trim(a,'ecGlass',(-.007,.889,-.766),(.051,.032,.006),.002)
        a.pin('ecAlert',.031,.895,-.768,.003,.005)
        for side in SIDES:
            a.pin('ecPewter',side*.042,.902,-.815,.012,side*.012,0)
            a.pin('ecTi',side*.052,.902,-.815,.006,side*.007,0)
            a.rod('ecMat',(side*.047,.902,-.815),(side*.029,.937,-.833),.007)
        a.pin('ecSeal',-.007,.889,-.853,.02,-.026)
        a.pin('ecGlass',-.007,.889,-.879,.014,-.003)
        a.line('ecMat',.005,(.037,.889,-.821),(.059,.875,-.823),(.059,.826,-.889),(0,.839,-.954))
    elif k=='h140':
        placard(a,k,-.15,.63,-.546)
        # Dedicated outboard mount observed in the H140 demonstration cabin.
        a.line('ecMat',.012,(-.432,.521,-.696),(-.561,.521,-.695),(-.586,.588,-.674))
        a.pin('ecPewter',-.56,.519,-.695,.026,.026)
        trim(a,'ecMat',(-.571,.619,-.653),(.133,.17,.023),.014)
        trim(a,'ecPewter',(-.571,.619,-.638),(.086,.127,.009),.012)
        a.pin('ecPitch',-.562,.526,-.682,.019,.059,0)
        for j in range(4):
            a.box('ecMat',(-.571,.599+.012*j,-.632),(.045,.006,.004))
        a.line('ecStrap',.004,(-.571,.547,-.646),(-.558,.499,-.622),
               (-.482,.483,-.632),(-.42,.499,-.676))
        for side in SIDES:
            trim(a,'ecPitch',(-.571+side*.047,.619,-.631),(.022,.111,.021),.006)
            a.pin('ecTi',-.571,.619+side*.047,-.633,.004,.002)
    else:
        placard(a,k,-.145,.613,-.52)
        # Headset hanging from the starboard header (D-3, s/n 21059).
        a.line('ecPewter',.008,(.249,1.342,.046),(.249,1.284,.046),
               (.249,1.284,.074),(.249,1.299,.074))
        for j in SIDES:
            bead(a,'ecPitch',[(.247+.078*cos(t),1.154+.139*sin(t),.061+.012*j)
                               for t in [pi*n/18 for n in range(19)]],.008)
            x=.247+j*.076
            a.pin('ecMat',x,1.119,.061,.062,j*.035,0)
            a.pin('ecSeal',x,1.119,.061,.059,-j*.022,0)
            a.pin('ecPitch',x-j*.022,1.119,.061,.037,-j*.002,0)
        a.line('ecMat',.004,(.166,1.108,.051),(.154,1.065,.011),(.183,1.046,-.058))
        a.pad('ecSeal',(.186,1.044,-.064),(.028,.022,.037),.009)
        # BK117 dual hand pulls and hinged visor brackets by the skylights.
        for side in SIDES:
            a.line('ecPanel',.012,(side*.674,.882,-.447),(side*.608,.884,-.38),
                   (side*.573,1.028,-.282),(side*.663,1.087,-.252))
            for x in (.278,.473):
                a.pin('ecPewter',side*x,1.296,-.285,.014,side*.049,0)
            trim(a,'ecSmoke',(side*.405,1.305,-.217),(.301,.018,.121),.023,1)
    # Contrast welts and non-slip heel mats at each equipped crew station.
    for x in ([s.pilot,-s.pilot] if k not in ('h125','h130') else [s.pilot]):
        trim(a,'ecMat',(x,.004,-.494),(.391,.007,.589),.039,1)
        for side in SIDES:
            for j in range(11):
                a.box('ecPewter',(x+side*.119,.009,-.472+j*.017),(.088,.002,.003))
            a.rod('ecSmoke',(x+side*.179,.01,-.736),(x+side*.179,.01,-.233),.0025)
    o.save(a,'Cockpit fittings')


def monitor(a,x,y,z,sideways):
    # Case, stand-off bracket, grab handle and a static illustration only.
    def p(u,v,t):return (x-t,y+v,z+u) if sideways else (x+u,y+v,z+t)
    def size(w,h,d):return (d,h,w) if sideways else (w,h,d)
    axis=0 if sideways else 2
    a.pad('ecPanel',p(0,0,0),size(.356,.253,.128),.034,axis,.012)
    trim(a,'ecMat',p(0,.005,.064),size(.339,.213,.012),.012,axis)
    trim(a,'ecGlass',p(-.026,.014,.071),size(.245,.167,.005),.007,axis)
    a.line('ecMat',.013,p(-.106,.108,0),p(-.106,.161,0),p(.106,.161,0),p(.106,.108,0))
    for j in range(3):
        wave=[0,0,.002,.003,0,-.003,.018,-.008,0,.002,.003,.002,0,0] if not j else [
            .009*sin(i*.54) for i in range(14)]
        bead(a,('ecLED','ecIce','ecGold')[j],[p(-.137+.0038*i,.06-.047*j+wave[i%14],.075)
                                                   for i in range(43)],.00125,5)
        for b in range(3):
            a.box(('ecLED','ecIce','ecGold')[j],p(.049+.011*b,.065-.047*j,.075),size(.007,.012,.002))
    for j in range(6):
        trim(a,'ecTi',p(-.126+.037*j,-.088,.074),size(.028,.015,.009),.004,axis)
    for j in range(4):
        a.pin(('ecLime','ecGold','ecBlue','ecPewter')[j],*p(.128,.075-.035*j,.073),
              .012,-.012 if sideways else .012,axis)
    a.pin('ecTi',*p(.128,-.071,.073),.024,-.022 if sideways else .022,axis)


def medical(o,k,s):
    a=Parts()
    new=k=='h140'
    x=-.337 if new else -.315
    foot=3.067 if new else 2.697
    head=.722 if new else .622
    mid=(foot+head)/2
    deck=.354 if new else .221
    sheet='ecBerry' if new else 'ecBlue'
    for i in SIDES:
        u=x+i*.235
        trim(a,'ecTi',(u,.022,mid),(.047,.033,foot-head+.213),.017,1)
        a.box('ecPitch',(u,.039,mid),(.018,.004,foot-head+.204))
        for z in (head+.193,foot-.205):
            trim(a,'ecGold',(u,.069,z),(.068,.062,.134),.011,1)
            a.pin('ecPitch',u-.022,.122,z,.075,.044,0)
            a.pin('ecTi',u-.026,.122,z,.048,.052,0)
            a.pin('ecMat',u-.032,.122,z,.02,.064,0)
            if not new:
                a.rod('ecTi',(u,.12,z),(u,.197,z+.064),.016)
        if new:
            for j in SIDES:
                a.rod('ecTi',(u,.125,mid+j*.943),(u,deck-.031,mid-j*.963),.015)
            a.pin('ecPewter',u-.023,.226,mid,.035,.046,0)
        a.line('ecTi',.017,(u,deck,head+.046),(u,deck-.049,head),
               (u,deck-.049,foot),(u,deck,foot-.036))
        a.line('ecMat' if new else 'ecGold',.014,(u,deck,mid-.419),
               (u,deck+.159,mid-.381),(u,deck+.159,mid+.257),(u,deck,mid+.314))
        for j in range(5):
            a.rod('ecPewter',(u,deck+.01,mid-.317+.121*j),(u,deck+.149,mid-.317+.121*j),.008)
        for j in SIDES:
            a.pin('ecOrange',u-.023,deck+.009,mid+.359*j-.055,.026,.046,0)
    a.pad('ecPewter',(x,deck-.008,mid),(.484,.061,foot-head),.069,1)
    a.pad(sheet,(x,deck+.049,mid+.022),(.439,.085,foot-head-.073),.064,1,.018)
    # A high roll-in back section versus a low extraction board.
    if new:
        a.loft('ecMint',[[(x+u,y+v,z) for u,v in arc(w,.112,.037)]
              for y,z,w in ((deck+.307,head+.101,.361),(deck+.301,head+.146,.417),
                             (deck+.152,head+.592,.421),(deck+.13,head+.623,.398))])
        for i in SIDES:
            u=x+i*.169
            a.rod('ecMat',(u,deck+.031,head+.092),(u,deck+.27,head+.19),.012)
            a.rod('ecGold',(u,deck+.368,head+.168),(u,deck+.195,head+.603),.011)
    else:
        a.pad('ecMint',(x,deck+.141,head+.217),(.357,.107,.304),.05,1,.023)
        for i in SIDES:
            trim(a,'ecGold',(x+i*.18,deck+.151,head+.181),(.064,.151,.21),.026)
    for ratio in (.308,.571,.831):
        z=head+(foot-head)*ratio
        a.loft('ecStrap',[[(u,y+v,z+w) for v,w in arc(.008,.056,.003,3)]
               for u,y in ((x-.223,deck+.031),(x-.208,deck+.088),(x-.185,deck+.098),
                          (x+.185,deck+.098),(x+.208,deck+.088),(x+.223,deck+.031))])
        trim(a,'ecTi',(x+.047,deck+.105,z),(.077,.017,.062),.008,1)
        a.box('ecAlert',(x+.047,deck+.115,z),(.041,.005,.03))
    a.line('ecMat',.014,(x-.192,deck-.03,foot-.061),(x-.192,deck+.091,foot+.06),
           (x+.192,deck+.091,foot+.06),(x+.192,deck-.03,foot-.061))
    o.save(a,'Cabin roll-in stretcher' if new else 'Cabin low rescue sled')
    a=Parts()
    if new:
        trim(a,'ecMint',(.676,.477,1.876),(.117,.93,.536),.052,0)
        for z in (1.752,1.99):
            u=.528
            a.loft('ecWave',[[(u+r*cos(t*pi/12),y,z+r*sin(t*pi/12)) for t in range(24)]
                             for y,r in ((.069,.062),(.09,.086),(.585,.086),(.632,.059),(.646,.025))])
            for y in (.182,.478):
                a.pin('ecStrap',u,y,z,.091,.038,1)
                trim(a,'ecTi',(u-.091,y+.019,z),(.016,.049,.057),axis=0)
            a.pin('ecTi',u,.646,z,.024,.063,1)
            a.pin('ecGold',u,.708,z,.035,.018,1)
            a.pin('ecChalk',u-.013,.68,z,.037,-.069,0)
            a.rod('ecPitch',(u-.085,.68,z),(u-.085,.7,z+.009),.003)
            bead(a,'ecBlue',[(u+.032,.674,z),(u+.08,.684,z),(u+.094,.796,z),(u+.078,.816,z)],.006)
        monitor(a,.528,.945,1.861,True)
        a.rod('ecTi',(-.601,.343,1.029),(-.601,1.254,1.029),.011)
        a.line('ecTi',.006,(-.626,1.248,1.029),(-.469,1.248,1.029),(-.453,1.275,1.029))
        trim(a,'ecMint',(-.492,1.112,1.029),(.118,.208,.052),.036)
        trim(a,'ecBlue',(-.492,1.121,1.029),(.089,.076,.054),.005)
        bead(a,'ecDove',[(-.492,1.026,1.029),(-.493,.786,1.045),
                         (-.46,.628,1.139),(-.382,.526,1.25)],.003)
    else:
        a.pad('ecDove',(.369,.241,.711),(.504,.462,.349),.033)
        for j in range(3):
            trim(a,'ecPanel',(.368,.116+.12*j,.894),(.444,.107,.022),.015)
            trim(a,'ecTi',(.368,.116+.12*j,.912),(.115,.029,.02))
            a.box(('ecBlue','ecGold','ecAlert')[j],(.521,.116+.12*j,.907),(.048,.027,.006))
        monitor(a,.367,.653,.769,False)
        trim(a,'ecMat',(.367,.492,.723),(.106,.146,.09))
        for j in range(2):
            a.pin('ecTi',.603,.563,.674+j*.103,.035,.161,1)
            a.pin('ecGold',.603,.724,.674+j*.103,.016,.024,1)
        bead(a,'ecPitch',[(.127+.018*sin(i*.8),.826-i*.0037,.791+.018*cos(i*.8))
                              for i in range(81)],.0033)
        a.pad('ecAlert',(.351,.174,2.535),(.478,.299,.351),.053,1,.023)
        trim(a,'ecBerry',(.351,.158,2.71),(.326,.162,.037),.026)
        for i in SIDES:
            trim(a,'ecGold',(.351+i*.159,.175,2.534),(.046,.314,.36),.049,0)
        a.line('ecPitch',.012,(.205,.291,2.531),(.282,.389,2.531),
               (.424,.389,2.531),(.5,.291,2.531))
        a.box('ecChalk',(.35,.156,2.731),(.094,.023,.002))
        a.box('ecChalk',(.35,.156,2.732),(.024,.092,.003))
        # A second, upright high-visibility pack behind the red tail bag.
        a.pad('ecLime',(.395,.331,2.319),(.315,.617,.074),.025,1,.015)
        for u in (.301,.489):
            trim(a,'ecInk',(u,.459,2.363),(.039,.298,.016),.007)
        a.line('ecPitch',.011,(.33,.631,2.318),(.35,.671,2.318),
               (.44,.671,2.318),(.46,.631,2.318))
        a.box('ecType',(.395,.491,2.357),(.151,.04,.01))
        a.line('ecPitch',.009,(.264,.201,2.735),(.295,.184,2.752),
               (.409,.184,2.752),(.438,.201,2.735))
    o.save(a,'Cabin medical fittings')


def build(o,k):
    s=CELLS[k]
    twin=k not in ('h125','h130')
    glazing(o,k,s)
    aft_doors(o,k,s)
    if twin:
        helionix(o,k)
    else:
        single_panel(o,k)
    pedestal(o,k)
    overhead(o,k,s)
    finishing(o,k,s)
    count=seating(o,k,s)
    cabin_liner(o,k,s)
    if k in ('h135','h140'):
        medical(o,k,s)
    return dict(suite=s.suite,deck=s.deck,engines=2 if twin else 1,width=2*s.w,
                height=s.h,seats=count,labels=cameras(o,k,s))
