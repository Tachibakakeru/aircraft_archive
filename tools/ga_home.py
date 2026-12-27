"""Van's and Sling cutaways, metres. See models/blender/ga-home.md.

The panel plane is at z = -.63, the front seat pans straddle zero.
Aft of the rollover structure the two-seat aircraft have baggage, not seats.
"""
from math import cos, sin, pi, tau, radians, sqrt
from typing import NamedTuple

from executive_interiors import Parts, PALETTE, arc
from rotor_interiors import shoulder_webbing

PALETTE.update(
    hmBlack=(.011,.014,.019), hmPewter=(.175,.198,.221), hmBiscuit=(.66,.60,.48),
    hmMist=(.41,.524,.612), hmLake=(.08,.21,.455), hmRibbon=(.024,.05,.174),
    hmIce=(.696,.75,.792), hmBlue=(.004,.407,.815), hmRose=(.54,.017,.021),
    hmPiping=(.286,.348,.394), hmFelt=(.071,.084,.107), hmFlax=(.545,.51,.46),
    hmInk=(.034,.058,.095), hmOat=(.75,.698,.61), hmNut=(.285,.213,.156),
    hmGlass=(.031,.077,.091), hmPearl=(.695,.71,.686), hmSlate=(.082,.109,.143))
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
LR=(-1,1)
JET,RED,STEEL='hmBlack','hmRose','chrome'
PANEL=-.63


class Cell(NamedTuple):
    deck: str
    suite: str
    w: float      # half beam
    h: float
    sill: float
    track: float  # half distance between sticks
    seat: float   # top of pan
    row: float    # rear seat offset or zero
    end: float    # aft bulkhead
    lining: str
    skin: str
    inset: str
    belt: str


TEN=Cell('RV-10','3 EFIS / IFR',.613,1.323,.598,.302,.287,.796,1.81,
         'hmPewter','hmMist','hmIce','charcoal')
FOURTEEN=Cell('RV-14A','SkyView HDX',.584,1.185,.568,.278,.217,0,1.192,
              'hmPearl','hmFlax','hmRibbon','hmRibbon')
TWO=Cell('Sling 2','MGL EFIS',.59,1.205,.595,.294,.245,0,1.14,
         'hmPiping','hmLake','hmIce','charcoal')
TSI=Cell('Sling TSi','G3X Touch',.59,1.264,.613,.29,.266,.757,1.74,
         'hmInk','hmInk','hmOat','hmPewter')
CELLS=dict(rv10=TEN,rv14=FOURTEEN,sling2=TWO,slingtsi=TSI)


def steps(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]


def pipe(k,m,path,r,n=8):
    # Smoothly bend a tube in a plane normal to X (or a shallow lateral bend).
    rows=[]
    for i,(x,y,z) in enumerate(path):
        _,p,q=path[max(0,i-1)]
        _,a,b=path[min(i+1,len(path)-1)]
        d=((a-p)**2+(b-q)**2)**.5
        rows.append([(x+r*cos(t),y+(b-q)*r*sin(t)/d,z-(a-p)*r*sin(t)/d)
                     for t in steps(0,tau,n)[:-1]])
    k.loft(m,rows)


def hoop(k,m,w,sill,h,z,r=.018,depth=.032,sweep=0):
    # At 180 degrees the chord is perpendicular to the initial tangent.
    # Build in two quadrants so loft can infer the winding without ambiguity.
    for start in (0,pi/2):
        k.loft(m,[[((w+dw)*cos(t),sill+(h-sill+dw)*sin(t),z+dz+sweep*sin(t))
                   for dw,dz in arc(2*r,depth,.005,3)] for t in steps(start,start+pi/2,20)])


def bowl(k,m,x,y,z,stations,axis=1,n=18):
    i,j=(axis+1)%3,(axis+2)%3
    rows=[]
    for d,r in stations:
        ring=[]
        for t in steps(0,tau,n)[:-1]:
            p=[x,y,z]
            p[axis]+=d
            p[i]+=r*cos(t)
            p[j]+=r*sin(t)
            ring.append(p)
        rows.append(ring)
    k.loft(m,rows)


def sides(k,c,s,z0,z1,bottom,top,m):
    # Tangent transition from the belly to the vertical window sill.
    def section(y):
        x=c.w-.079*max(0,1-y/.31)**2
        return [(s*(x+dx),y,z) for dx,z in ((0,z0),(.019,z0),(.019,z1),(0,z1))]
    k.loft(m,[section(y) for y in steps(bottom,top,10)])


def post(k,c,s,z0,z1,start,limit,cut=None):
    # One continuous curved return from the belt line onto the roof.
    # Front and rear reveals have independent corner radii and rake.
    def strip(a,b,left,right,m):
        rows=[]
        for t in steps(a,b,max(4,int(32*(b-a)))):
            l,r=left(t),right(t)
            rows.append([(s*(c.w+d)*cos(t),c.sill+(c.h-c.sill+d)*sin(t),z)
                         for d,z in ((0,l),(.025,l),(.025,r),(0,r))])
        k.loft(m,rows)

    if not cut:
        strip(start,limit,lambda t:z0,lambda t:z1,c.lining)
        return
    a,b,r1,r2,rake=cut
    def edge(t,r):
        u=min(1,min(t-a,b-t)*.635/r)
        return r*(1-sqrt(max(0,1-(1-u)**2)))
    def f(t):return z0+.042+edge(t,r1)
    def g(t):return z1-.043-edge(t,r2)-rake*((t-a)/(b-a))**2
    strip(start,a,lambda t:z0,lambda t:z1,c.lining)
    strip(b,limit,lambda t:z0,lambda t:z1,c.lining)
    strip(a,b,lambda t:z0,f,c.lining)
    strip(a,b,g,lambda t:z1,c.lining)
    for line,d in ((f,-.004),(g,.004)):
        strip(a,b,lambda t:line(t)+d-.006,lambda t:line(t)+d+.006,'rubber')
    for t in (a,b):
        strip(t-.009,t+.009,lambda u:f(t),lambda u:g(t),'rubber')


def doors(o,c,fixed):
    ten=c is TEN
    a,b=(-.548,.444) if ten else (-.516,.405)
    low=.203 if ten else .286
    crown=1.21 if ten else 1.32
    sill=c.sill
    for s,side in zip(LR,('port','starboard')):
        sides(fixed,c,s,-1.095,a-.005,0,sill,c.lining)
        sides(fixed,c,s,a-.005,b+.005,0,low-.01,c.lining)
        hatch=1.253 if ten else 1.203
        if s<0:
            # Real left-side access to the baggage bay, below the quarter light.
            sides(fixed,c,s,b+.005,hatch,0,sill,c.lining)
            sides(fixed,c,s,hatch,c.end-.039,0,.174,c.lining)
            sides(fixed,c,s,c.end-.039,c.end,0,sill,c.lining)
            lid=Parts()
            sides(lid,c,s,hatch+.005,c.end-.044,.186,sill-.016,c.lining)
            mid=(hatch+c.end-.039)/2
            lid.pad('hmFelt',(-c.w+.005,.38,mid),(.019,.323,c.end-hatch-.104),.038,0)
            lid.pin(STEEL,-c.w+.013,.246,mid,.019,.014,0)
            lid.box('alloy',(-c.w+.029,.246,mid+.015),(.008,.015,.058))
            o.joint(lid,'Cabin baggage hatch','cargo_aft',(-c.w-.024,sill-.012,mid),Z,radians(-72))
        else:
            sides(fixed,c,s,b+.005,c.end,0,sill,c.lining)
        post(fixed,c,s,b+.005,c.end,0,pi/2,
             (.041,.935,.073,.146,.325) if ten else (.074,.827,.118,.168,.486))
        post(fixed,c,s,a-.052,b+.005,crown+.012,pi/2)
        post(fixed,c,s,a-.052,a-.005,0,crown+.012)
        door=Parts()
        sides(door,c,s,a,b,low,sill,c.lining)
        post(door,c,s,a,b,0,crown,(.054,crown-.183,.116,.081,0) if ten
             else (.066,crown-.135,.155,.102,.043))
        door.pad(c.skin,(s*(c.w-.016),sill-.137,(a+b)/2),
                 (.032,.219,b-a-.072),.064,0,.012)
        # Padded elbow ledge, lock spindle, latch and return pull.
        if ten:
            door.pad('hmPewter',(s*(c.w-.042),.41,.007),(.055,.052,.478),.024,0,.017)
            door.pad('hmInk',(s*(c.w-.036),.299,-.019),(.018,.108,.58),.04,0)
            door.pin(STEEL,s*(c.w-.048),.502,-.306,.031,s*.027,0)
            door.line('alloy',.012,(s*(c.w-.044),.503,-.302),(s*(c.w-.062),.489,-.252),
                      (s*(c.w-.062),.488,-.156))
        else:
            door.pad('hmOat',(s*(c.w-.033),.431,-.05),(.014,.081,.65),.034,0)
            door.line('charcoal',.014,(s*(c.w-.031),.497,.112),(s*(c.w-.068),.497,.078),
                      (s*(c.w-.068),.497,-.109),(s*(c.w-.031),.497,-.137))
            door.pin(STEEL,s*(c.w-.058),.492,.272,.026,s*.032,0)
            door.box(RED,(s*(c.w-.059),.492,.24),(.017,.015,.087))
        x,y=s*(c.w+.023)*cos(crown),sill+(c.h-sill+.023)*sin(crown)
        for z in (a+.148,b-.136):
            door.pin('alloy',x+s*.017,y-.014,z-.046,.012,.092)
        o.joint(door,'Gull wing '+side,'cabin_doors',(x,y,0),Z,s*radians(78))
    # Unobstructed curved windscreen on the Sling. RV-10 has a central brace.
    hoop(fixed,'rubber',c.w-.016,sill,c.h-.004,a-.049,.012,.024,-.006)
    if ten:
        fixed.rod('charcoal',(0,.908,-.911),(0,c.h-.014,a-.061),.011)
        fixed.pad('hmPewter',(0,c.h-.038,.375),(.225,.066,1.82),.062,1,.018)
        for z in (-.275,.173,.663,1.069):
            for s in LR:
                bowl(fixed,STEEL,s*.064,c.h-.073,z,[(-.009,.026),(0,.033),(.006,.033)])
                fixed.pin(JET,s*.064,c.h-.086,z,.021,.006,1)
                fixed.box('alloy',(s*.064,c.h-.086,z),(.039,.005,.005))
    else:
        fixed.pad('hmSlate',(0,c.h-.027,.112),(.156,.047,1.286),.063,1)
        for z in (-.217,.412):
            fixed.pad('lamp',(0,c.h-.053,z),(.081,.009,.068),.026,1)
        for s in LR:
            fixed.rod('hmPewter',(s*.07,c.h-.065,-.461),(s*.07,c.h-.065,-.279),.01)



def bubbles(o,c,fixed):
    rv=c is FOURTEEN
    glass=Parts()
    y=c.sill
    z=.418 if rv else .383
    hoop(fixed,c.lining,c.w-(.034 if rv else .067),y,c.h-.041,z,.024,.05,.078 if rv else .021)
    hoop(fixed,'hmInk',c.w-(.051 if rv else .074),y,c.h-.053,z-.026,.009,.012,.078 if rv else .021)
    for s in LR:
        sides(fixed,c,s,-1.095,c.end,0,y-.012,c.lining)
        fixed.box('alloy',(s*(c.w-.02),y-.01,.037),(.056,.02,2.21))
        for p in steps(-.91,.95,15):
            fixed.pin(STEEL,s*(c.w-.038),y-.001,p,.004,.003,1)
        if rv:
            for p in (-.67,-.22,.326):
                fixed.box('hmPearl',(s*(c.w-.018),.363,p),(.043,.37,.039))
            for p in (.228,.442):
                fixed.box('hmPearl',(s*(c.w-.021),p,.061),(.042,.032,.532))
            glass.pad('hmPearl',(s*c.w,y+.025,-.221),(.041,.038,1.185),.012,0)
            glass.box('hmLake',(s*c.w,y+.048,-.221),(.044,.009,1.185))
            for p in steps(-.7,.316,12):
                glass.pin('alloy',s*(c.w-.023),y+.027,p,.004,s*.008,0)
        else:
            fixed.box('charcoal',(s*c.w,y+.006,.239),(.025,.011,1.63))
            glass.box('hmPearl',(s*(c.w+.014),y+.056,-.016),(.048,.048,.984))
            glass.box('rubber',(s*(c.w+.022),y+.08,-.016),(.016,.007,.984))
            for p in (-.417,.346):
                glass.pin(STEEL,s*(c.w-.009),y+.055,p,.021,s*.042,0)
                glass.pin('alloy',s*(c.w-.015),y+.055,p,.008,s*.012,0)
    if rv:
        hoop(glass,'hmPearl',c.w,y+.041,c.h,.348,.017,.038,.077)
        hoop(glass,'hmLake',c.w+.016,y+.041,c.h+.016,.362,.008,.014,.077)
        # Bow ahead of the instruments rotates with the tilting frame.
        hoop(glass,'hmPearl',c.w,y+.031,.933,-.838,.021,.044,-.084)
        glass.pad('hmSlate',(0,c.h-.03,.404),(.105,.042,.053),.014)
        glass.rod('alloy',(-.044,c.h-.059,.398),(.046,c.h-.059,.398),.009)
        o.joint(glass,'Tip up canopy','cabin_doors',(0,y+.016,-.862),X,radians(-49))
        fixed.rod('hmPearl',(0,c.h-.065,.52),(0,.994,1.193),.019)
    else:
        hoop(fixed,'rubber',c.w-.009,y,c.h-.012,-.55,.017,.034,.08)
        hoop(glass,'alloy',c.w+.026,y+.055,c.h+.031,-.492,.014,.023,.08)
        hoop(glass,'hmPearl',c.w+.026,y+.055,c.h+.031,.466,.019,.036,.011)
        glass.pad('hmBlack',(0,c.h+.002,-.401),(.113,.029,.048),.015)
        glass.rod('alloy',(-.041,c.h-.019,-.401),(.041,c.h-.019,-.401),.007)
        o.joint(glass,'Sliding canopy','canopy',(0,y,0),Y,0,(0,0,.697))


def airframe(o,c):
    k=Parts()
    k.pad('hmFelt',(0,-.022,(c.end-1.095)/2),(c.w*2-.142,.044,c.end+1.095),.035,1)
    k.box(c.lining,(0,.283,-1.097),(c.w*2-.034,.58,.031))
    for s in LR:
        k.pad('rubber',(s*c.track,.007,-.679),(.367,.014,.725),.052,1)
        for x in steps(-.13,.13,9):
            k.box('hmFelt',(s*c.track+x,.016,-.775),(.012,.004,.393))
    # Knee panels close the gaps left by a rounded instrument brow.
    for s in LR:
        k.box('hmSlate',(s*(c.w-.09),.55,-.718),(.106,.182,.081))
    k.box('hmSlate',(0,.571,-.754),(c.w*2-.166,.168,.029))
    k.box('hmSlate',(0,.411,-1.078),(c.w*2-.06,.221,.063))
    if c.row:
        doors(o,c,k)
    else:
        bubbles(o,c,k)
    o.save(k,'Cabin structure')


def bolster(k,m,x,y,z,rake,profile):
    # Loft width, fore-aft thickness and curvature independently up the back.
    k.loft(m,[[(x+u,y+d,z+rake*d+v+dz) for u,v in arc(w,b,min(.036,b*.45),4)]
              for d,w,b,dz in profile])


def harness(k,c,x,h,z,rake,shoulder,rear):
    web=c.belt
    rv=c is FOURTEEN
    # Straps follow a continuous section over the crown rather than clipping
    # through the upper back. RV-14 shoulder straps meet at the aft anchor.
    for s in LR:
        a=x+s*(.053 if rv else .083)
        path=[(x+s*.031,h+.028,z-.164),(x+s*.062,h+.051,z-.087),
              (a,h+.144,z+rake*.144-.068),
              (a,h+shoulder-.057,z+rake*(shoulder-.057)-.073),
              (a,h+shoulder+.017,z+rake*shoulder-.057),
              (a,h+shoulder+.025,z+rake*shoulder+.026)]
        if rv:
            path.append((x+s*.014,.866,1.14))
        elif c is TWO:
            path.append((a,h+shoulder-.045,.384))
        else:
            attach=z+rake*(shoulder-.144)+.049
            path.extend([(a,h+shoulder-.062,z+rake*shoulder+.077),
                         (a,h+shoulder-.144,attach)])
            k.pin('alloy',a,h+shoulder-.144,attach-.009,.023,.029)
        shoulder_webbing(k,web,path,.045,.004)
        mid=.25 if c is TWO else .274
        p=z+rake*mid-.074
        k.pad('alloy',(a,h+mid,p),(.056,.042,.012),.009)
        k.box(web,(a,h+mid,p-.008),(.041,.023,.007))
        k.box(STEEL,(a,h+mid-.004,p-.012),(.043,.005,.004))
        if c is TEN:
            k.loft('hmPewter',[[(a+u,h+d,z+rake*d-.075+v)
                                  for u,v in arc(.069,.018,.008,3)]
                                 for d in (.315,.455)])
            k.box('hmIce',(a,h+.382,z+.382*rake-.087),(.014,.052,.006))
        k.loft(web,[[(x+s*u,h+y+dy,z+p+dz) for dy,dz in arc(.007,.049,.003,3)]
                    for u,y,p in ((.016,.022,-.174),(.141,.035,-.168),
                                   (.213,.044,-.139),(.241,-.045,-.128))])
        k.box('alloy',(x+s*.047,h+.034,z-.174),(.028,.012,.056))
    if rv:
        k.pad(web,(x,h+.014,z-.294),(.043,.007,.214),.009,1)
        k.pin(STEEL,x,h+.017,z-.395,.019,.008,1)
    k.pad(STEEL,(x,h+.043,z-.174),(.063,.018,.063),.015,1)
    k.pin(JET,x,h+.052,z-.174,.022,.013,1)
    k.box(RED if not rv else STEEL,(x,h+.067,z-.174),(.036,.008,.013))


def seat(k,c,x,off=0):
    rv=c is FOURTEEN
    two=c is TWO
    rear=bool(off)
    h=c.seat+(.049 if rear else 0)
    z=off+(.165 if rv else .157)
    w=.437 if rv else .457 if rear else .465
    rake=.328 if rv else .173 if two else .209
    shoulder=.518 if rv else .524 if two else .589 if rear else .636
    # Bases are set back from the outboard control columns. Two short thigh
    # cushions leave a real cut-out around each gaiter on Sling 2.
    for s in LR:
        k.box('alloy',(x+s*.15,(h-.101)*.5,off+.013),(.033,h-.101,.379))
        if c is TEN and not rear:
            k.box(STEEL,(x+s*.15,.024,-.005),(.046,.025,.527))
    k.pad('hmFelt',(x,h-.105,off),(.401,.044,.396),.032,1)
    k.pad(c.skin,(x,h-.057,off+.003),(w,.097,.402),.049,1,.026)
    if rv:
        k.loft(c.inset,[[(x+dx,h-.005+dy,t) for dx,dy in arc(width,.018,.007,3)]
                        for t,width in [(-.188,.108),(-.121,.265),(.168,.269)]])
        k.pad(c.skin,(x,h-.025,-.194),(w,.064,.074),.028,1,.016)
        for s in LR:
            k.pad(c.skin,(x+s*.174,h-.014,-.011),(.097,.06,.348),.039,1,.015)
    else:
        k.pad(c.inset,(x,h-.014,off-.023),(w-.138,.032,.353),.052,1,.012)
        for s in LR:
            k.pad(c.skin,(x+s*(w/2-.033),h-.014,off-.005),(.073,.068,.384),.03,1,.021)
            if two:
                k.pad(c.inset,(x+s*.147,h-.048,-.212),(.158,.092,.087),.033,1,.02)
        for p in (-.111,-.046,.019,.084):
            k.box('hmPiping' if c is TEN else c.skin,(x,h+.002,off+p),(w-.15,.002,.003))
    if rv:
        k.box(c.lining,(x,h+.19,.291),(.409,.376,.049))
        bolster(k,c.skin,x,h,z,rake,[(-.029,w,.085,0),(.036,w,.103,0),
                  (.421,w,.099,0),(.491,w-.008,.101,0),(.518,w-.042,.063,.008)])
        bolster(k,c.inset,x,h,z,rake,[(.044,.23,.012,-.053),(.287,.235,.02,-.052),
                 (.392,.16,.014,-.051),(.421,.109,.008,-.05)])
    elif two:
        bolster(k,c.skin,x,h,z,rake,[(-.02,w,.083,0),(.165,w,.116,0),
               (.412,w-.007,.119,0),(.503,w-.038,.099,0),(.524,w-.088,.071,0)])
        for s in LR:
            k.pin(STEEL,x+s*.068,h+.502,z+rake*.507,.01,.083,1)
        k.pad(c.skin,(x,h+.628,z+rake*.61),(.368,.155,.106),.062,2,.021)
        k.pad(c.inset,(x,h+.628,z+rake*.61-.045),(.223,.131,.028),.036,2,.009)
        for d in (.605,.651):
            k.box(c.skin,(x,h+d,z+rake*.61-.059),(.219,.002,.002))
    elif c is TEN:
        bolster(k,c.skin,x,h,z,rake,[(-.047,w,.083,0),(.075,w,.118,0),
                (.344,w-.018,.124,.003),(.477,.391,.113,.002),
                (shoulder-.048,.269,.105,.004),(shoulder,.222,.087,.011)])
        bolster(k,c.skin,x,h,z,rake,[(shoulder-.163,.276,.114,0),
                (shoulder,.253,.113,.013),(shoulder+.056,.221,.09,.018),
                (shoulder+.082,.167,.07,.019),(shoulder+.089,.103,.055,.018)])
    else:
        # TSi front buckets taper continuously into integrated head restraints.
        bolster(k,c.skin,x,h,z,rake,[(-.025,w,.077,0),(.104,w,.128,.008),
               (.435,.447,.132,.009),(.583,.346,.117,0),(.664,.258,.101,.008),
               (.696,.224,.075,.008),(.711,.151,.046,.009)])
        bolster(k,c.inset,x,h,z,rake,[(.463,.228,.025,-.055),(.647,.208,.038,-.048),
               (.694,.18,.026,-.03),(.704,.142,.018,-.021)])
    if not rv:
        for s in LR:
            bolster(k,c.skin,x+s*(w*.5-.047),h,z,rake,
                    [(.028,.071,.062,-.029),(.118,.095,.101,-.044),
                     (.264,.081,.095,-.034),(.416,.079,.083,-.026),(.459,.052,.036,-.027)])
        # A ribbed insert on the TSi, horizontally divided panels on the 2.
        if c is TSI:
            for p in range(-3,4):
                bolster(k,c.inset,x+p*.041,h,z,rake,[(.061,.038,.022,-.056),
                        (.178,.04,.04,-.055),(.413,.039,.031,-.057),(.474,.032,.019,-.06)])
        else:
            for j in range(5 if two else 3):
                d=.062+j*(.081 if two else .124)
                bolster(k,c.inset if two else c.skin,x,h,z,rake,
                        [(d,w-.173,.018,-.054),(d+.016,w-.165,.029,-.056),
                         (d+(.061 if two else .104),w-.165,.029,-.056),
                         (d+(.079 if two else .122),w-.173,.018,-.054)])
        if c.row and not rear:
            k.pad('hmFelt',(x,h+.129,.282),(.323,.186,.061),.04)
            k.pad(c.skin,(x,h+.123,.306),(.32,.165,.027),.032)
            k.box('hmPiping',(x,h+.203,.317),(.293,.009,.009))
    if c is TEN:
        # Tall one-piece squab with a separately bound shoulder pad.
        for d in LR:
            k.line('hmPiping',.003,(x+d*.184,h+.377,z+.01),
                   (x+d*.149,h+.468,z+.038),(x+d*.125,h+shoulder-.042,z+rake*shoulder-.066),
                   (x+d*.105,h+shoulder+.054,z+rake*shoulder-.036),
                   (x+d*.072,h+shoulder+.072,z+rake*shoulder-.019))
            if rear:
                k.pin('hmPewter',x+d*.181,h-.051,off+.118,.025,d*.03,0)
    if rv:
        # Folded returns and lightening beads on the low metal seat backs.
        for v in (.114,.183,.252,.321):
            k.pad(c.lining,(x,h+v,.319),(.354,.021,.019),.008)
            for d in LR:k.pin('alloy',x+d*.159,h+v,.328,.004,.006)
    if two:
        for d in LR:
            k.line('hmIce',.003,(x+d*.147,h+.062,z-.049),(x+d*.154,h+.39,z+.006),
                   (x+d*.132,h+.472,z+.025),(x+d*.102,h+.504,z+.029))
            k.pin('hmPiping',x+d*.068,h+.519,z+rake*.507,.019,.013,1)
    harness(k,c,x,h,z,rake,shoulder,rear)


def bench(k):
    # Continuous folding seat with a stepped top and a shared lower cushion.
    k.pad('hmInk',(0,.144,.764),(1.021,.269,.391),.053,1)
    k.pad('hmInk',(0,.269,.736),(1.062,.116,.459),.058,1,.027)
    bolster(k,'hmInk',0,.317,.919,.179,[(-.036,1.057,.094,0),(.414,1.051,.114,0),
                                      (.467,1.005,.089,0)])
    for s in LR:
        x=s*.264
        k.pad('hmOat',(x,.318,.724),(.355,.043,.395),.044,1,.016)
        bolster(k,'hmOat',x,.317,.919,.179,[(.024,.322,.033,-.054),(.326,.33,.048,-.049),
                    (.429,.291,.042,-.048),(.472,.242,.058,-.03),
                    (.622,.22,.091,.006),(.647,.187,.046,.005)])
        for j in range(-3,4):
            for i in range(4):
                def p(dx,dy):
                    y=.386+.083*i+dy
                    return (x+j*.04+dx,y,.919+.179*(y-.317)-.074)
                k.line('hmBiscuit',.0017,p(-.02,0),p(0,.0415),p(.02,0))
                k.line('hmBiscuit',.0017,p(-.02,0),p(0,-.0415),p(.02,0))
        # Continuous TSi bench with separate quilted seating positions.
        for j in range(-3,4):
            for i in range(3):
                zz=.601+.092*i
                k.line('hmBiscuit',.0017,(x+j*.04-.02,.341,zz),
                       (x+j*.04,.341,zz+.046),(x+j*.04+.02,.341,zz))
                k.line('hmBiscuit',.0017,(x+j*.04-.02,.341,zz),
                       (x+j*.04,.341,zz-.046),(x+j*.04+.02,.341,zz))
        k.pad(JET,(s*.091,.365,.826),(.039,.058,.084),.012)
        k.box(RED,(s*.091,.398,.816),(.032,.008,.042))
        shoulder_webbing(k,'hmPewter',[(s*.099,.354,.829),(s*.298,.392,.814),
              (s*.422,.715,.92),(s*.457,.777,.963),(s*.51,.632,1.013)],.043,.005)
        k.loft('hmPewter',[[(s*u,.346+dy,.813+dz) for dy,dz in arc(.006,.042,.002,3)]
                             for u in (.098,.464)])


def baggage(k,c):
    rv=c is FOURTEEN
    start=1.203 if c.row else .416
    level=.309 if c.row else .174 if rv else .312
    length=c.end-start
    mid=start+length/2
    k.box('hmPearl' if rv else 'hmFelt',(0,level/2,mid),(2*c.w-.067,level,length))
    # Formed aft bulkhead and visible ribs. Leave a true opening to the TSi
    # long-item bay instead of painting a rectangle on the divider.
    m=c.lining
    top=c.h if c.row else .965
    def wall(x,w,lo,hi):
        k.box(m,(x,(lo+hi)/2,c.end),(w,hi-lo,.033))
    if c is TSI:
        wall(-.221,.706,level,1.021)
        wall(.49,.153,level,1.021)
        wall(.273,.282,.649,1.021)
        k.box('hmSlate',(.273,.295,c.end+.316),(.308,.027,.669))
        k.box('hmSlate',(.273,.664,c.end+.316),(.308,.027,.669))
        for x in (.12,.426):
            k.box('hmSlate',(x,.481,c.end+.316),(.025,.355,.669))
        k.box(JET,(.273,.48,c.end+.65),(.328,.38,.026))
        k.pad('hmBlack',(-.043,.681,c.end-.102),(.193,.751,.179),.023,1)
        for s in LR:
            k.rod('hmPewter',(s*.51,.632,1.013),(s*.585,.624,1.013),.014)
            k.pin('alloy',s*.493,.632,1.013,.023,s*.027,0)
        for x in (.134,.412):
            k.box('hmPiping',(x,.479,c.end-.019),(.013,.361,.016))
        k.box('hmPiping',(.273,.649,c.end-.019),(.289,.018,.016))
        for x in (.153,.393):
            k.box('hmFelt',(x,.313,c.end+.288),(.033,.015,.642))
            for v in (.357,.473,.591):
                k.pin('alloy',x+(-.019 if x<.2 else .019),v,c.end-.033,.005,.009)
    else:
        wall(0,c.w*2,level,c.sill)
    # Half ellipse above the baggage floor, following the crown.
    base=1.021 if c is TSI else c.sill
    w=(c.w-(.053 if c is TWO else 0))*sqrt(1-((base-c.sill)/(c.h-c.sill))**2)
    k.loft(m,[[(w*cos(t),base+(top-base)*sin(t),z) for t in steps(0,pi,31)]
              for z in (c.end-.016,c.end+.017)])
    if not c.row:
        hoop(k,m,c.w-(0 if rv else .053),c.sill,top,c.end,.019,.051)
        if c is TWO:
            # Under the movable bubble, the fixed turtledeck wraps down
            # over the baggage bay. The side lights stay genuinely open.
            for s in LR:
                for lo,hi in ((.0,.108),(.921,pi/2)):
                    k.loft(m,[[ (s*(w0+d)*cos(t),c.sill+(h0+d)*sin(t),z)
                             for z,w0,h0,d in ((.401,.518,.56,0),(.401,.518,.56,.015),
                                               (1.13,.53,.369,.015),(1.13,.53,.369,0))]
                             for t in steps(lo,hi,14)])
                k.line('alloy',.009,(s*.298,1.051,.403),(s*.312,.895,1.131))
        for s in LR:
            k.line(m,.018,(s*c.w,c.sill,.43),(s*c.w,c.sill,c.end))
        if rv:
            for y in steps(.267,.764,6):
                k.box(m,(0,y,c.end-.033),(.834,.033,.044))
            for x in steps(-.441,.441,5):
                k.box('grey',(x,level+.002,mid),(.002,.004,length))
                for z in steps(.485,1.12,9):
                    k.pin('alloy',x,level+.004,z,.004,.003,1)
            for s in LR:
                k.pin('alloy',s*c.track,.868,c.end-.074,.023,.058)
                k.rod('hmRibbon',(s*c.track,.866,1.127),(s*c.track,.87,1.162),.014)
        else:
            k.box(m,(0,.412,.421),(1.073,.237,.028))
            for s in LR:
                k.pad('hmFelt',(s*.256,.412,.392),(.439,.201,.03),.028)
                for x in steps(-.192,.192,16):
                    k.rod('hmPewter',(s*.256+x,.354,.377),(s*.256+x*.99,.49,.367),.006,6)
                k.box('hmPewter',(s*.256,.491,.369),(.425,.021,.021))
                shoulder_webbing(k,'charcoal',[(s*.246,.534,.428),(s*.244,.329,.779),
                     (s*.261,.389,1.02),(s*.261,.651,1.122)],.046,.006)
                k.pin(STEEL,s*.261,.651,1.112,.021,.023)
                k.pad('hmPewter',(s*.249,.345,.788),(.058,.019,.081),.008,1)
                k.box('hmBlack',(s*.249,.356,.788),(.04,.006,.05))
                k.pin(STEEL,s*.219,.363,.79,.005,s*.062,0)
                for j in range(4):
                    k.box('hmPewter',(s*.251,.368,.778+j*.006),(.023,.004,.002))
    if c is TEN:
        for y in (.405,.556,.721):
            k.box('hmSlate',(0,y,c.end-.028),(.923,.033,.028))
        for s in LR:
            k.pad('hmMist',(s*.579,.448,.811),(.04,.244,.573),.062,0)
            k.pin('alloy',s*.549,.503,.669,.037,s*.019,0)
            k.pin('hmBlack',s*.545,.503,.669,.03,s*.006,0)
    if c in (TEN,FOURTEEN):
        # A loose weekend bag illustrates the extent and use of the bay.
        x=.171 if c is TEN else -.197
        z=mid+.022
        k.pad('hmNut' if c.row else 'hmSlate',(x,level+.127,z),(.443,.252,.324),.071,2,.047)
        k.pad('hmFelt',(x,level+.117,z-.154),(.336,.165,.052),.035,2,.019)
        k.box('brass',(x,level+.16,z-.181),(.281,.005,.003))
        for s in LR:
            shoulder_webbing(k,'charcoal',[(x+s*.119,level+.059,z-.186),
              (x+s*.119,level+.191,z-.186),(x+s*.119,level+.255,z-.115),
              (x+s*.119,level+.255,z+.097),(x+s*.119,level+.138,z+.168)],.032,.004)
        k.line('charcoal',.013,(x-.12,level+.25,z),(x-.061,level+.301,z),
               (x+.061,level+.301,z),(x+.12,level+.25,z))


def furnishings(o,c):
    k=Parts()
    for s in LR:
        seat(k,c,s*c.track)
    o.save(k,'Cabin front pair')
    k=Parts()
    if c is TEN:
        for s in LR:
            seat(k,c,s*.278,c.row)
        k.pad('hmSlate',(0,.143,.765),(1.054,.278,.391),.025,1)
        k.pad(c.skin,(0,.357,.771),(.092,.153,.391),.04,1)
    if c is TSI:
        bench(k)
    if c.row:
        o.save(k,'Cabin second row')
        k=Parts()
    baggage(k,c)
    o.save(k,'Cabin baggage area')


def sticks(o,c):
    mounts=Parts()
    for s,side in zip(LR,('L','R')):
        x=s*c.track
        k=Parts()
        if c is TEN:
            z=-.333
            profile=[(.127,0),(.201,.002),(.272,.023),(.324,.034),(.394,.028),
                     (.446,.019),(.468,.019)]
            tip=.611
            pipe(k,'charcoal',[(x,y,z+dz) for y,dz in profile],.018,12)
            bowl(k,'alloy',x,.212,z+.005,[(0,.022),(.013,.022),(.018,.019)])
            bowl(k,'rubber',x,.45,z+.02,[(0,.034),(.01,.035),(.019,.022),
                    (.039,.019),(.093,.023),(.119,.028),(.144,.032),(.161,.027)])
            k.pad('charcoal',(x,tip,z+.026),(.077,.053,.062),.022)
            k.pin('alloy',x,tip,z+.053,.017,.008)
            k.pin('hmPiping',x,tip,z+.059,.012,.007)
            for sign in LR:
                k.pin('grey',x+sign*.025,tip-.009,z+.051,.006,.009)
            rud,tilt=12,9
        elif c is FOURTEEN:
            z=-.306
            pipe(k,'hmPearl',[(x,y,z+dz) for y,dz in [(.127,0),(.227,.005),(.307,.015),
                          (.352,.021),(.383,.015),(.409,-.012),(.437,-.057),(.473,-.069)]],.014,14)
            bowl(k,JET,x,.466,z-.069,[(0,.019),(.006,.022),(.022,.021),(.076,.019),
                         (.114,.021),(.153,.023),(.171,.031),(.184,.027)])
            k.pad('rubber',(x,.642,z-.064),(.079,.035,.077),.016,1,.009)
            k.box(RED,(x,.62,z-.1),(.02,.021,.017))
            k.pin(RED,x-.023,.643,z-.028,.006,.006)
            k.pin(JET,x,.642,z-.027,.009,.008)
            k.rod(STEEL,(x+.02,.644,z-.026),(x+.022,.653,z-.012),.003)
            rud,tilt=13,10
        elif c is TWO:
            z=-.322
            pipe(k,'alloy',[(x,y,z+dz) for y,dz in [(.127,0),(.238,-.003),(.284,-.014),
                         (.333,-.048),(.366,-.061),(.391,-.061)]],.016,12)
            for i in range(6):
                bowl(k,'rubber',x,.387+.026*i,z-.061,[(0,.018),(.003,.023),
                         (.023,.023),(.026,.018)])
            bowl(k,JET,x,.543,z-.061,[(0,.022),(.012,.02),(.022,.009)])
            k.pin('hmPewter',x,.565,z-.061,.008,.004,1)
            rud,tilt=14,11
        else:
            z=-.355
            pipe(k,'hmSlate',[(x,y,z+dz) for y,dz in [(.127,0),(.215,.002),(.297,.025),
                         (.343,.031),(.402,.021),(.435,.013)]],.017,12)
            bowl(k,'rubber',x,.426,z+.013,[(0,.032),(.012,.033),(.03,.02),
                       (.099,.021),(.128,.031),(.147,.029)])
            bowl(k,JET,x,.571,z+.014,[(-.036,.022),(-.025,.035),(.018,.037),
                       (.034,.033),(.038,.03)],2,24)
            for dx,dy in ((0,.005),(.019,-.007),(0,-.018),(-.019,-.007)):
                k.pin('hmPewter',x+dx,.571+dy,z+.051,.006,.005)
            k.box('grey',(x,.59,z+.052),(.022,.005,.003))
            k.pin('hmPewter',x,.603,z+.013,.009,.008,1)
            rud,tilt=11,10
        name=c.deck+' column '+side
        o.joint(k,name,'ailerons',(x,.13,z),Z,radians(-rud))
        o.rig[-1]['pitch']=radians(tilt)
        mounts.pad('alloy',(x,.025,z),(.156,.021,.125),.018,1)
        bowl(mounts,c.skin if c is TWO else 'hmFelt',x,.035,z,
             [(0,.058),(.013,.061),(.024,.048),(.034,.05),(.044,.036),
              (.057,.04),(.069,.028),(.075,.029),(.084,.02)],1,12)
        for dx in LR:
            for dz in LR:
                mounts.pin(STEEL,x+dx*.067,.035,z+dz*.048,.004,.003,1)
    o.save(mounts,'Stick sockets')


def pedals(o,c):
    vans=c in (TEN,FOURTEEN)
    k=Parts()
    for s,side in zip(LR,('L','R')):
        x=s*c.track
        k.rod('alloy',(x-.18,.366,-.941),(x+.18,.366,-.941),.014)
        for d in LR:
            k.box('alloy',(x+d*.167,.38,-.943),(.032,.055,.046))
            k.box('hmPewter',(x+d*.167,.415,-.995),(.021,.048,.136))
        for d,foot in zip(LR,('left','right')):
            p=Parts()
            xc=x+d*(.102 if vans else .096)
            z=-.938
            if vans:
                k.pin('hmPewter',xc-.076,.366,z,.018,.152,0)
                # Top hung pedals with a separate toe brake face, side yokes
                # and a cross tube. The 14A has pierced-looking grip inserts.
                w=.117 if c is TEN else .132
                for u in LR:
                    a=xc+u*w/2
                    p.rod(c.lining,(a,.345,z),(a,.106,z+.064),.009)
                    p.pin('alloy',a-.011,.135,z+.061,.013,.022,0)
                p.pin('alloy',xc-w*.5-.01,.106,z+.064,.014,w+.02,0)
                p.pad('alloy' if c is TEN else 'hmPearl',(xc,.179,z+.053),(w-.012,.124,.015),.017)
                if c is TEN:
                    for y in steps(.138,.224,5):
                        p.box('rubber',(xc,y,z+.063),(.086,.005,.007))
                else:
                    for u in (-.035,0,.035):
                        for y in (.151,.184,.217):
                            p.pin('hmSlate',xc+u,y,z+.06,.011,.003)
                angle=10 if c is TEN else 11
            else:
                a=xc+d*.045
                if c is TWO:
                    p.box('hmPewter',(a,.242,z+.007),(.029,.206,.025))
                    p.box('alloy',(xc,.125,z+.008),(.133,.042,.055))
                    p.box('rubber',(xc,.125,z+.039),(.116,.037,.012))
                else:
                    p.rod('alloy',(a,.345,z),(a,.152,z+.033),.014)
                    p.pin('alloy',xc-.066,.143,z+.035,.021,.132,0)
                    p.pin('rubber',xc-.052,.143,z+.035,.024,.104,0)
                    for u in steps(-.042,.042,6):
                        p.pin('hmPewter',xc+u,.143,z+.035,.025,.003,0)
                angle=13 if c is TWO else 14
            o.joint(p,side+' '+foot+' pedal','rudder',(xc,.366,z),X,d*radians(angle))
    o.save(k,'Rudder cross shafts')


def stack(o,k,kind,x,y,w,h,buttons=0):
    z=PANEL+.027
    o.display(k,kind,x,y,z,w,h)
    if buttons:
        for u in steps(-w*.39,w*.39,buttons-1):
            k.box('hmPewter',(x+u,y-h/2-.006,z+.001),(.013,.006,.005))
        for d in LR:
            knob(k,x+d*(w/2-.006),y-h/2-.006,z,.008)


def knob(k,x,y,z,r=.011):
    bowl(k,'charcoal',x,y,z,[(-.002,r*1.12),(.004,r*1.12),(.006,r),(.017,r),(.02,r*.82)],2,12)
    k.box('ivory',(x,y+r*.45,z+.021),(.002,r*.7,.002))


def radio(k,x,y,w=.154):
    k.pad(JET,(x,y,PANEL+.011),(w,.044,.021),.006)
    k.box('hmGlass',(x,y,PANEL+.022),(w-.07,.026,.002))
    for u in steps(-.028,.028,7):
        k.box('cyan',(x+u,y,PANEL+.0235),(.004,.008,.001))
    for s in LR:
        knob(k,x+s*(w*.5-.017),y,PANEL+.021,.01)


def bank(o,k,x,y,n,step=.03,keys=False):
    z=PANEL
    k.pad('charcoal',(x,y,z+.004),(n*step+.006,.053,.01),.009)
    for i in range(n):
        a=x+step*(i-(n-1)/2)
        move=keys and i in (0,n-1)
        m=Parts() if move else k
        mat=RED if keys and i==0 else 'ivory' if move else 'hmPewter'
        k.box(JET,(a,y,z+.008),(step*.91,.044,.002))
        m.pad(mat,(a,y,z+.019),(step*.746,.034,.009),.004)
        m.box('green' if not move else JET,(a,y+.009,z+.024),(step*.49,.004,.002))
        if move:
            o.joint(m,'Avionics switch' if i==0 else 'Lighting switch',
                    'display' if i==0 else 'light',(a,y,z+.019),X,.31)


def vent(k,x,y):
    z=PANEL
    bowl(k,'alloy',x,y,z,[(0,.035),(.009,.039),(.018,.033)],2,24)
    k.pin(JET,x,y,z+.017,.028,.005)
    for dy in (-.013,0,.013):
        k.box('hmPewter',(x,y+dy,z+.023),(.043,.003,.006))


def flap(o,k,x,y,c):
    z=PANEL
    p=Parts()
    if c is TSI:
        k.pin('charcoal',x,y,z,.033,.009)
        for t in (-1.11,-.37,.37,1.11):
            k.pin('ivory',x+.026*sin(t),y+.026*cos(t),z+.009,.0027,.002)
        p.pin(JET,x,y,z+.011,.016,.018)
        p.rod('hmPiping',(x-.012,y+.006,z+.033),(x+.009,y-.005,z+.033),.007)
        p.pin('lamp',x-.011,y+.006,z+.038,.003,.003)
        o.joint(p,'Flap selector','flaps',(x,y,z),Z,-2.22)
    else:
        k.pin('alloy',x,y,z,.013,.006)
        dz=.02 if c is TWO else .028
        p.rod(STEEL,(x,y,z+.009),(x,y+.012,z+dz+.008),.004)
        if c is TWO:
            p.pin('charcoal',x-.012,y+.012,z+dz+.009,.006,.024,0)
        elif c is TEN:
            p.pad('hmIce',(x,y+.014,z+dz+.014),(.029,.011,.018),.005,1)
        else:
            p.box('hmPewter',(x,y+.013,z+dz+.01),(.016,.014,.012))
        o.joint(p,'Flap switch','flaps',(x,y,z+.009),X,.75)


def instruments(o,c):
    k=Parts()
    if c is TEN:
        profile=[(0,.917),(.157,.917),(.324,.893),(.41,.861),(.461,.823),(.51,.773),(.553,.725)]
        bottom=.526
    elif c is FOURTEEN:
        profile=[(0,.859),(.214,.854),(.321,.84),(.418,.817),(.476,.786),(.533,.718)]
        bottom=.487
    elif c is TWO:
        profile=[(0,.871),(.093,.867),(.16,.824),(.385,.809),(.452,.792),(.51,.758),(.552,.684)]
        bottom=.522
    else:
        profile=[(0,.904),(.083,.904),(.13,.877),(.173,.853),(.377,.848),
                 (.437,.837),(.488,.81),(.541,.721)]
        bottom=.534
    # Curved brows, raised centre for the map / standby, rounded outer cheeks.
    face='hmPearl' if c is TWO else 'hmSlate' if c is TSI else 'hmPewter' if c is FOURTEEN else 'charcoal'
    curve=[(-x,y) for x,y in profile[:0:-1]]+profile
    k.loft(face,[[(x,y,z) for y,z in [(bottom,PANEL),(top,PANEL),(top,-.805),(bottom,-.805)]]
                 for x,top in curve])
    for mat,height,t,front in [(JET,.011,.023,PANEL+.029),(c.skin,.017,.003,PANEL+.031)]:
        k.loft(mat,[[(x,y+height+dy,z) for dy,z in
                [(-t/2,-.809),(-t/2,front),(.31*t,front+.002),(t/2,front-.003),(t/2,-.809)]]
                for x,y in curve])
    for x,y in curve[::2]:
        k.pin('alloy',x*.967,y-.014,PANEL,.003,.003)
    if c is TEN:
        for s,kind in zip(LR,('pfd','eng')):
            stack(o,k,kind,s*.298,.704,.219,.167,9)
            bank(o,k,s*.289,.568,6,.031,s<0)
            vent(k,s*.49,.575)
            for l in range(2):
                for u in steps(-.026,.026,4):
                    k.pin(JET,s*.228+u,.824+.017*l,PANEL,.006,.009)
        stack(o,k,'nav',0,.778,.247,.192,10)
        stack(o,k,'touch',0,.594,.147,.109)
        stack(o,k,'standby',-.477,.665,.069,.063)
        for y in steps(.648,.741,3):
            for x in (.451,.477,.503):
                k.pin(JET,x,y,PANEL,.009,.012)
                k.pin('grey',x,y,PANEL+.011,.005,.003)
        k.pin(STEEL,-.407,.568,PANEL,.021,.014)
        k.pin(JET,-.407,.568,PANEL+.014,.009,.009)
        # Ringed breaker caps and vertical legends alongside the N25CM map.
        for x in (.451,.477,.503):
            for y in steps(.648,.741,3):
                k.box('hmIce',(x,y-.014,PANEL+.002),(.017,.003,.003))
                k.pin('hmFelt',x,y,PANEL+.014,.004,.004)
        for d in LR:
            k.box('hmSlate',(d*.144,.745,PANEL+.003),(.017,.176,.009))
            for j in range(7):
                k.box('hmPearl',(d*.144,.677+j*.022,PANEL+.008),(.012,.003,.002))
        flap(o,k,-.159,.566,c)
    elif c is FOURTEEN:
        for s,kind in zip(LR,('pfd','eng')):
            stack(o,k,kind,s*.265,.663,.264,.211,8)
            k.box('hmSlate',(s*.106,.667,PANEL+.001),(.002,.348,.002))
            vent(k,s*.479,.537)
        bank(o,k,-.457,.644,3,.029,True)
        bank(o,k,0,.537,5,.032)
        radio(k,0,.609,.167)
        for s in LR:
            k.pad(JET,(s*.048,.708,PANEL+.009),(.052,.117,.018),.006)
        for y in steps(.662,.754,4):
            k.box('hmPewter',(-.048,y,PANEL+.021),(.038,.014,.006))
        for y in (.671,.71,.748):
            knob(k,.048,y,PANEL+.019)
        for x in (-.031,.031):
            for y in (.659,.76):k.pin(STEEL,x,y,PANEL+.018,.0025,.005)
        for i in range(5):
            u=-.064+.032*i
            k.box('ivory',(u,.506,PANEL+.002),(.022,.004,.003))
            k.box('hmPewter',(u,.573,PANEL+.004),(.023,.003,.006))
        k.pin('alloy',0,.811,PANEL,.014,.039)
        k.rod('ivory',(-.041,.811,PANEL+.037),(.041,.811,PANEL+.037),.005)
        for x in steps(-.035,.035,8):
            k.rod(RED,(x-.002,.811,PANEL+.037),(x+.002,.811,PANEL+.037),.0054)
        k.pad('charcoal',(.462,.643,PANEL+.007),(.064,.066,.014),.009)
        for u in (.45,.476):
            k.box('ivory',(u,.643,PANEL+.021),(.019,.034,.014))
        flap(o,k,-.148,.517,c)
    elif c is TWO:
        for s,kind in zip(LR,('pfd','nav')):
            stack(o,k,kind,s*.268,.673,.201,.176)
            for b in LR:
                for y in steps(.606,.746,6):
                    k.box('hmPewter',(s*.268+b*.121,y,PANEL+.014),(.014,.015,.02))
            knob(k,s*.268+.111,.579,PANEL+.027)
            vent(k,s*.493,.573)
            # Backup airspeed and altitude, with fixed dial faces.
            x=s*.064
            k.pin('alloy',x,.79,PANEL,.047,.013)
            k.pin(JET,x,.79,PANEL+.012,.043,.004)
            for t in steps(-2.55,2.55,20):
                k.pin('ivory',x+.037*sin(t),.79+.037*cos(t),PANEL+.016,.0016,.002)
            k.rod('ivory',(x,.79,PANEL+.019),(x+s*.023,.809,PANEL+.019),.0017)
            k.pin(STEEL,x,.79,PANEL+.016,.005,.006)
            for j in range(-4,5):
                a=j*.52
                k.rod('ivory',(x+.031*sin(a),.79+.031*cos(a),PANEL+.017),
                      (x+.039*sin(a),.79+.039*cos(a),PANEL+.017),.0013,6)
            if s>0:
                k.rod('hmIce',(x,.79,PANEL+.02),(x-.013,.777,PANEL+.02),.002)
                k.box('hmSlate',(x+.018,.784,PANEL+.018),(.021,.01,.003))
            else:
                for a in steps(-.5,1.25,8):
                    k.pin('green',x+.034*sin(a),.79+.034*cos(a),PANEL+.017,.002,.003)
        radio(k,0,.688,.178)
        radio(k,0,.638,.178)
        bank(o,k,-.263,.554,7,.026,True)
        bank(o,k,.258,.554,6,.026)
        flap(o,k,-.095,.565,c)
        k.box('hmGlass',(0,.576,PANEL+.005),(.099,.033,.01))
        for x in steps(-.037,.037,4):
            k.pin('green',x,.578,PANEL+.01,.005,.003)
    else:
        for s,kind in zip(LR,('pfd','nav')):
            stack(o,k,kind,s*.272,.716,.226,.165,7)
            bank(o,k,s*.273,.578,8,.029,s<0)
            vent(k,s*.482,.591)
            for y in steps(.66,.735,3):
                k.pin(JET,s*.437,y,PANEL,.008,.013)
        stack(o,k,'standby',0,.826,.072,.067)
        stack(o,k,'touch',0,.662,.16,.069)
        radio(k,0,.744,.168)
        for u in steps(-.068,.068,5):
            knob(k,u,.571,PANEL+.007,.009)
        for y in (.815,.86):
            for x in (-.077,.077):
                k.pin('alloy',x,y,PANEL,.008,.01)
        # N135WT rotary propeller controller and the adjacent annunciators.
        k.pin('charcoal',-.121,.791,PANEL,.029,.006)
        for a in steps(-1.4,1.65,7):
            k.rod('ivory',(-.121+.028*sin(a),.791+.028*cos(a),PANEL+.006),
                  (-.121+.034*sin(a),.791+.034*cos(a),PANEL+.006),.0014,5)
        for d in LR:
            k.pad('hmBlack',(d*.437,.698,PANEL+.002),(.045,.115,.005),.007)
            for y in steps(.66,.735,3):
                k.box('hmIce',(d*.437,y-.013,PANEL+.006),(.026,.003,.003))
                k.pin('hmPewter',d*.437,y,PANEL+.012,.005,.005)
        prop=Parts()
        prop.pin('hmBlue',-.121,.791,PANEL+.007,.014,.017)
        prop.box('hmBlue',(-.115,.784,PANEL+.031),(.014,.031,.014))
        o.joint(prop,'Propeller selector','pitch',(-.121,.791,PANEL),Z,-1.14)
        flap(o,k,.119,.777,c)
    o.save(k,'Flight instruments')


def pedestal(o,c):
    k=Parts()
    if c is FOURTEEN:
        k.pad(c.lining,(0,.109,-.201),(.124,.217,1.06),.023,1)
        k.box('alloy',(0,.485,PANEL),(.204,.014,.054))
        k.box('alloy',(0,.428,PANEL),(.204,.012,.054))
        for x in (-.099,-.059,-.016,.044,.099):
            k.box('alloy',(x,.456,PANEL),(.006,.045,.053))
        k.box('hmPearl',(0,.314,-.592),(.122,.211,.044))
        for x in (-.023,.023):
            for j,y in enumerate(steps(.239,.397,8)):
                k.box('hmPewter',(x,y,-.567),(.026,.013,.009))
                k.box(('amber','hmBlue',RED)[j%3],(x,y,-.561),(.018,.009,.005))
        for d in LR:
            for y in steps(.239,.397,8):
                for u in (-.006,.006):
                    k.pin('alloy',d*.023+u,y,-.558,.0018,.003)
                k.box('charcoal',(d*.044,y,-.569),(.011,.002,.003))
            k.pin('alloy',d*.05,.401,-.57,.004,.004)
        for s in LR:
            for z in steps(-.532,.278,11):
                k.pin('alloy',s*.051,.217,z,.004,.003,1)
        for x,mat,l,ch in [(-.079,JET,.124,'power'),(-.038,JET,.031,None),
                            (.008,'hmBlue',.099,'pitch'),(.079,RED,.105,None)]:
            p=Parts()
            # Four open split bushings about the shafts. A rod pushed
            # through a solid panel would collide before reaching full power.
            for start in (0,pi/2,pi,3*pi/2):
                k.loft(STEEL,[[(x+r*cos(t),.456+r*sin(t),z0)
                       for r,z0 in ((.008,-.652),(.019,-.652),(.019,-.607),
                                     (.014,-.598),(.012,-.587),(.008,-.587))]
                       for t in steps(start,start+pi/2,7)])
            p.pin('alloy',x,.456,-.643,.005,l+.059)
            z=-.584+l
            bowl(p,mat,x,.456,z,[(-.007,.009),(-.001,.018),(.02,.021),(.024,.018)],2)
            p.pin('hmPewter',x,.456,z+.024,.015,.002)
            if mat!=JET:
                for t in steps(0,tau,8)[:-1]:
                    p.pin(mat,x+.019*cos(t),.456+.019*sin(t),z,.003,.019)
            if ch:
                o.joint(p,'Vernier '+ch,ch,(x,.456,z),Z,0,(0,0,-.083 if ch=='power' else -.066))
            else:
                o.save(p,'Mixture' if mat==RED else 'Alternate air')
        selector=-.298
        top=.217
    else:
        ten=c is TEN
        two=c is TWO
        top=.314 if ten else .254 if two else .289
        centre=-.23 if ten else -.321 if two else -.273
        width=.174 if ten else .142 if two else .164
        k.pad('hmSlate' if ten else c.lining,(0,top/2,-.161),(width,top,.985),.028,1)
        if ten:
            k.loft('charcoal',[[ (x,y,z) for x,z in [(-w,-.712),(w,-.712),(w,PANEL),(-w,PANEL)] ]
                               for y,w in [(.28,.081),(.392,.092),(.521,.114),(.533,.132)]])
            stack(o,k,'eng',-.033,.449,.067,.055)
            for y in (.402,.466):
                for x in (.029,.068):
                    knob(k,x,y,PANEL)
            k.box('hmPewter',(0,.352,-.618),(.123,.026,.031))
        else:
            k.loft('hmPewter' if two else 'hmInk',
                   [[(dx*w,y,z) for dx,z in [(-1,-.698),(1,-.698),(1,front),(-1,front)]]
                    for y,w,front in [(top-.019,.069,-.477),(.418,.076,-.535),(.535,.129,PANEL)]])
            k.pin(JET,0,.419,-.56,.054,.047)
            k.pin('alloy',0,.419,-.516,.044,.005)
            k.pin(RED,0,.419,-.511,.017,.029)
            k.box(RED,(0,.395,-.476),(.026,.064,.018))
            k.pin('hmSlate',0,.507,-.612,.017,.051)
            k.rod(RED,(-.039,.507,-.561),(.039,.507,-.561),.01)
        k.pad('hmPewter' if ten else 'hmBiscuit' if two else JET,
              (0,top+.005,centre),(width-.006,.012,.249 if ten else .275),.018,1)
        for d in LR:
            for z in steps(centre-.106,centre+.106,5):
                k.pin('alloy',d*(width/2-.013),top+.011,z,.003,.002,1)
        # RV-10 quadrant has three independent arcs. The two Sling shafts
        # carry opposing transverse grips, with the hand brake parked forward.
        handles=[(-.047,'power'),(.002,'pitch'),(.049,None)] if ten else [(-.03,'power'),(.035,None)]
        for j,(x,ch) in enumerate(handles):
            p=Parts()
            z=centre if ch else centre+(.031 if ten else -.084)
            k.box(JET,(x,top+.011,centre),(.013,.004,.194))
            for t in steps(-.089,.089,8):
                k.box('ivory',(x+.012,top+.012,centre+t),(.006,.002,.003))
            if ten:
                y=top+.145-j*.012
                p.box('alloy',(x,(top+.019+y)/2,z+.059),(.007,y-top-.019,.018))
                if j==0:
                    p.pin(JET,x-.031,y,z+.059,.023,.052,0)
                    for d in (-.026,.014):
                        p.pin('hmPewter',x+d,y,z+.059,.0235,.003,0)
                elif j==1:
                    p.pad('hmBlue',(x,y,z+.059),(.03,.035,.047),.012)
                else:
                    bowl(p,RED,x,y-.02,z+.059,[(0,.012),(.013,.02),(.031,.018),(.04,.007)])
            else:
                height=.14 if two else .169
                y=top+height
                dz=.069 if ch else 0
                p.loft('brass' if two else 'alloy',[
                     [(x+dx,y0,z+dz+u) for dx,u in arc(.008,w,.003,3)]
                     for y0,w in ((top+.018,.017),(y-.023,.019),(y,.039))])
                a=x-.054 if ch else x-.009
                if two:
                    p.pin(JET,a,y,z+dz,.019,.066,0)
                    p.pin('brass',a+.038,y,z+dz,.02,.003,0)
                    p.pin('alloy',a-.002,y,z+dz,.011,.07,0)
                else:
                    p.pad('rubber',(a+.031,y,z+dz),(.072,.043,.047),.018,0,.009)
                    p.pin(STEEL,a+.03,y,z+dz,.021,.005,0)
                    p.pin('hmSlate',a-.006,y,z+dz,.012,.075,0)
            if ch:
                swing= -.655 if ten else -.745 if two else -.704
                o.joint(p,'Quadrant '+ch,ch,(x,top-.04,centre),X,swing)
            else:
                o.save(p,'Mixture control' if ten else 'Hand brake')
        if not ten:
            k.box('hmPewter',(0,top+.005,-.062),(.071,.012,.081))
            k.box(RED,(0,top+.014,-.077),(.031,.013,.022))
        k.pad(c.skin,(0,top+.041,.177),(.145,.083,.283),.036,1,.016)
        if not ten:
            o.save(k,'Pedestal')
            return
        selector=-.452
    k.pin('alloy',0,top,selector,.046,.01,1)
    k.pin(JET,0,top+.01,selector,.032,.006,1)
    k.pin(RED,0,top+.016,selector,.017,.029,1)
    k.pad(RED,(0,top+.037,selector+.019),(.024,.019,.061),.008,1)
    for t in steps(0,tau,12)[:-1]:
        k.pin('hmPewter',.04*sin(t),top+.009,selector+.04*cos(t),.003,.004,1)
    o.save(k,'Pedestal')


def views(o,c):
    labels=[]
    def shot(eye,target,fov,zh,en,ja):
        o.view(eye,target,fov)
        labels.append([zh,en,ja])
    shot((-c.track,c.h-.258,.096),(-.181,.694,-.61),58,'左座視野','Pilot view','左席の視界')
    shot((0,c.h-.339,.245),(0,.603,-.611),61,'儀表全景','Full panel','計器盤全景')
    shot((.044,.794,-.173),(-.15,.679,-.606),47,'航電與開關','Avionics and switches','電子計器とスイッチ')
    if c is FOURTEEN:
        shot((.184,.659,-.098),(-.014,.402,-.495),52,'推拉旋鈕與選油閥','Verniers and fuel selector','プッシュプルノブと燃料セレクター')
    else:
        shot((.173,.664,.026),(0,.383,-.326),57,
             *(['三桿動力座','Engine quadrant','エンジンレバー'] if c is TEN else
               ['油門與手煞車','Throttle and hand brake','スロットルと手動ブレーキ']))
    shot((-.113,.385,-.042),(-.351,.34,-.718),64,'操縱桿與腳蹬','Stick and pedals','操縦桿とペダル')
    if c.row:
        shot((0,1.068,.37),(0,.63,.918),76,
             *(['後排獨立座椅','Separate rear seats','後席の独立シート'] if c is TEN else
               ['後排連椅','Rear bench','後席のベンチシート']))
        shot((.214,1.119,.62),(-.317,.711,.886),65,
             '後座安全帶與側窗','Rear belt and side window','後席のベルトと側窓')
        shot((-.112,1.095,1.176),(.152,.494,1.573),67,
             *(['行李區與旅行袋','Baggage and holdall','荷室と旅行かばん'] if c is TEN else
               ['行李區與長件收納槽','Baggage and ski tunnel','荷室とスキー収納部']))
        shot((.236,.936,1.396),(-.53,.381,1.498),56,'行李艙門','Baggage hatch','荷物扉')
        shot((.095,1.078,-.402),(-.304,.607,.13),72,'前座肩帶與上掀門','Front harness and gull-wing door','前席のベルトとガルウィングドア')
    else:
        shot((0,1.104,-.436),(0,.447,.071),74,'並排雙座','Side-by-side seats','並列の操縦席')
        shot((-.126,.796,-.26),(.285,.428,.105),58,
             *(['五點式安全帶','Five-point harness','5点式ハーネス'] if c is FOURTEEN else
               ['雙色椅面與四點式安全帶','Two-tone seat and four-point harness','ツートンシートと4点式ハーネス']))
        shot((0,.977,.223),(0,.387,.879),65,
             *(['椅背後的行李平台','Baggage shelf','座席後方の荷台'] if c is FOURTEEN else
               ['行李區與固定帶','Baggage and retaining straps','荷室と固定ベルト']))
        shot((.341,.754,.588),(-.288,.412,.966),59,
             *(['艙壁與行李袋','Bulkhead and travel bag','隔壁と旅行かばん'] if c is FOURTEEN else
               ['後側窗與繫環','Quarter window and anchors','後部側窓と固定金具']))
        shot((0,.833,-.179),(-.492,.732,.282),75,
             *(['前掀艙罩與防翻框','Tip-up frame and roll bar','前開きキャノピーとロールバー'] if c is FOURTEEN else
               ['滑動艙罩與導軌','Sliding canopy and tracks','スライドキャノピーとレール']))
    return labels


def build(o,k):
    c=CELLS[k]
    airframe(o,c)
    furnishings(o,c)
    sticks(o,c)
    pedals(o,c)
    instruments(o,c)
    pedestal(o,c)
    return dict(suite=c.suite,deck=c.deck,engines=1,width=c.w*2,height=c.h,
                seats=4 if c.row else 2,labels=views(o,c))
