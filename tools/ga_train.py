"""Five original training aircraft sections. See models/blender/ga-train.md.
Metres, +X starboard, +Y up. Z=0 is the centre of the front seat pans.
"""
from math import sin, cos, pi, tau, radians, sqrt
from typing import NamedTuple

from executive_interiors import PALETTE, Parts, arc
from rotor_interiors import shoulder_webbing

PALETTE.update(
    trNight=(.012,.016,.024), trGraphite=(.042,.05,.061), trJet=(.078,.087,.099),
    trFog=(.29,.32,.36), trTrim=(.502,.54,.55), trPaper=(.89,.87,.81),
    trCloud=(.727,.713,.667), trSlate=(.115,.152,.193), trWine=(.222,.047,.035),
    trTweed=(.495,.273,.174), trBuff=(.77,.585,.386), trCaramel=(.434,.281,.159),
    trCadet=(.035,.091,.157), trSteel=(.173,.244,.296), trAzure=(.02,.193,.605),
    trFire=(.724,.028,.014), trGrass=(.068,.566,.312), trWeb=(.028,.032,.039))
B,G,D,F,T,W,C='trNight','trGraphite','trJet','trFog','trTrim','trPaper','trCloud'
R,A,M='trFire','trAzure','chrome'
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
SIDES=(-1,1)


class Cell(NamedTuple):
    deck: str
    suite: str
    w: float       # half beam
    h: float       # footwell to crown
    c: float       # seat offset
    pan: float     # top of front seat
    face: float    # panel station
    rear: float    # second row centre, if present
    end: float     # baggage bulkhead
    liner: str
    hide: str
    fabric: str


PIPER=Cell('PA-28-181 Archer II','Analogue · NAV/COM',.533,1.222,.254,.313,-.575,.736,1.59,'trBuff','trWine','trTweed')
DIAMOND=Cell('DA20-C1','Garmin G500 TXi',.55,1.094,.264,.202,-.611,0,.932,C,T,'trFog')
MENTOR=Cell('P-Mentor','Garmin G3X · GTN 650Xi',.575,1.166,.286,.273,-.642,0,1.035,F,'trSlate',T)
DIESEL=Cell('P2010 TDI','Garmin G1000 NXi · CD-170',.57,1.244,.282,.32,-.625,.813,1.72,C,F,'trSlate')
TWIN=Cell('P2006T NG','Garmin G1000 NXi · GCU 477',.61,1.287,.30,.335,-.666,.847,1.925,D,'trCloud','trCaramel')
WARRIOR=Cell('PA-28-161 Warrior II','NAV/COM · O-320',.531,1.207,.251,.303,-.58,.718,1.564,'trCloud','trCadet','trFog')
DAKOTA=Cell('PA-28-236 Dakota','MP · RPM · O-540',.533,1.222,.254,.319,-.579,.757,1.614,'trBuff','trCaramel','trBuff')
ARROW=Cell('PA-28R-201 Arrow III','RG · IO-360',.532,1.215,.252,.31,-.577,.741,1.601,'trPaper','trSteel','trSlate')
CLASSICS=(WARRIOR,DAKOTA,ARROW)

def family(s):
    return PIPER if s in CLASSICS else s

CELLS=dict(warrior2=WARRIOR,dakota=DAKOTA,arrow3=ARROW,pa28=PIPER,da20=DIAMOND,pmentor=MENTOR,p2010=DIESEL,p2006t=TWIN)


def steps(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]


def ring(p,m,x,y,z,r,depth,bore,axis=2,n=24):
    # Hollow sleeve or bezel with front and back faces.
    def contour(t,rad):
        q=[x,y,z]
        q[axis]+=t
        return [tuple(q[j]+(0,rad*cos(u),rad*sin(u))[(j-axis)%3] for j in range(3))
                for u in (tau*i/n for i in range(n))]
    for a,b in ((0,depth),):
        vs,fs=p.groups[m]
        start=len(vs)
        for t,rad in ((a,r),(b,r),(b,bore),(a,bore)):
            vs.extend(contour(t,rad))
        for i in range(4):
            for j in range(n):
                def idx(row,col):
                    return start+(row%4)*n+(col%n)
                q,s,t,u=idx(i,j),idx(i,j+1),idx(i+1,j+1),idx(i+1,j)
                fs.extend(((q,s,t),(q,t,u)))


def hoop(p,m,w,low,h,z,thick,rake=0,limit=1):
    # Bilateral elliptical rib, swept aft at the crown.
    rows=[]
    for t in steps(-limit*pi/2,limit*pi/2,32):
        rows.append([((w+v*thick)*sin(t),low+(h-low+v*thick)*cos(t),
                      z+cos(t)*rake+d*thick) for v,d in ((0,-.5),(1,-.5),(1,.5),(0,.5))])
    p.loft(m,rows)


def roof(p,m,w,low,h,a,b,limit=1):
    rows=[]
    for t in steps(-limit*pi/2,limit*pi/2,30):
        rows.append([((w+r)*sin(t),low+(h-low+r)*cos(t),z)
                     for r,z in ((0,a),(.026,a),(.026,b),(0,b))])
    p.loft(m,rows)


def reveal(p,m,x,a,b,lo,hi,sill,r,lean=0,taper=0,continuous=False):
    """Liner around an open port. Matched inner and outer contours are
    bridged by individual closed strips. No backing across the opening."""
    span=b-a
    zc=(a+b)/2
    yc=(hi+sill)/2-.015
    sign=1 if x>0 else -1
    def outline(gap):
        pts=[]
        for z,y in arc(span-2*gap,hi-sill-.03-2*gap,r-gap*.35,7):
            t=(y+yc-sill)/(hi-sill)
            pts.append((y+yc,zc+z+lean*t*(.5-z/span)-taper*t*(.5+z/span)))
        return pts
    # Insert corner rays into the sight-line fan. A direct correspondence
    # between unequal radii folds the lower panel at the raked jamb.
    from math import atan2
    eye=(yc,zc+(lean-taper)*.22)
    rings=[[(hi,b),(hi,a),(lo,a),(lo,b)]]+[outline(g) for g in (.017,.028,.038)]
    def cross(u,v):
        return u[0]*v[1]-u[1]*v[0]
    def project(loop,t):
        ray=(cos(t),sin(t))
        for i,(y,z) in enumerate(loop):
            side=(loop[i-1][0]-y,loop[i-1][1]-z)
            den=cross(ray,side)
            if abs(den)<1e-10:
                continue
            point=(y-eye[0],z-eye[1])
            length=cross(point,side)/den
            u=cross(point,ray)/den
            if length>0 and -.00001<=u<=1.00001:
                return (eye[0]+length*ray[0],eye[1]+length*ray[1])
        raise ValueError('Incomplete window perimeter')
    angles=[]
    for t in sorted(atan2(z-eye[1],y-eye[0]) for loop in rings for y,z in loop):
        if not angles or t-angles[-1]>.0005:
            angles.append(t)
    rims=[[project(loop,t) for t in angles] for loop in rings]
    for j,(mat,dx) in enumerate(((m,0),(T,-.003),(B,-.005))):
        outer,inner=rims[j:j+2]
        if continuous:
            # One flat annulus per face, with separate edge returns. Shared normals
            # on capped radial wedges used to cast spokes across the flat trim.
            def band(a,b,x0,x1,reverse):
                vs,fs=p.groups[mat]
                n=len(a)
                offset=len(vs)
                vs.extend((x+sign*depth,y,z)for loop,depth in ((a,x0),(b,x1))for y,z in loop)
                for i in range(n):
                    start=offset+i
                    end=offset+(i+1)%n
                    for face in ((start,end,end+n),(start,end+n,start+n)):
                        fs.append(face[::-1] if reverse else face)
            band(outer,inner,dx,dx,sign>0)
            band(outer,inner,.022,.022,sign<0)
            band(inner,inner,dx,.022,sign>0)
            band(outer,outer,dx,(.022,0,-.003)[j],sign<0)
            continue
        for i in range(len(inner)):
            corners=(outer[i-1],outer[i],inner[i],inner[i-1])
            p.loft(mat,[[(x+sign*d,y,z) for y,z in corners] for d in (dx,.022)])



def hatch(o,s,sign,a,b,back,ch,angle):
    p=Parts()
    x=sign*s.w
    top=s.h-(.16 if family(s) is PIPER else .137)
    sill=.611 if s is TWIN else .569 if s is DIESEL else .596
    r=.126 if s is TWIN else .087 if s is DIESEL else .058
    reveal(p,s.liner,x,a,b,.066,top,sill,r,.107 if not back else .012,
           .132 if back and s is TWIN else .055 if back else .008,continuous=s in CLASSICS)
    z=(a+b)/2
    # Separate moulded inserts, contrasting pull and release.
    p.pad(s.hide if family(s) is PIPER else G,(x-sign*.007,.324,z),(.012,.437,b-a-.053),.044,0)
    if family(s) is PIPER:
        for y in (.238,.252,.478,.492):
            p.box('trTweed',(x-.015*sign,y,z),(.006,.005,b-a-.065))
        if sign<0 and (s not in CLASSICS or not back):
            pane=[(x,.76+y,a+.197+zz) for zz,y in arc(.197,.137,.044)]
            p.line(T,.004,*pane,pane[0])
            p.box(M,(x+.01,.836,a+.197),(.023,.015,.035))
        if s in CLASSICS:
            # Moulded passenger-side pockets and a stitched sill. On the
            # ingress side the whole assembly belongs to the opening door.
            inner=x-sign*.027
            panel=s.fabric if s is not DAKOTA else 'trTweed'
            if back or sign>0:
                length=(b-a)*(.58 if s is WARRIOR else .71)
                p.pad(panel,(inner,.223,z),(.021,.148,length),.027,0)
                p.pad(B,(inner-sign*.008,.299,z),(.017,.007,length-.034),.003,1)
                p.rod(s.hide,(inner-sign*.011,.29,z-length/2),(inner-sign*.011,.29,z+length/2),.007)
                for dz in (-1,1):
                    p.pin(M,inner-sign*.013,.27,z+dz*(length/2-.023),.005,.006,0)
            p.pad(s.hide,(x-sign*.013,.566,z),(.036,.029,b-a-.066),.012,0)
    else:
        p.pad(F if s is DIESEL else D,(x-.015*sign,.244,z),(.01,.21,b-a-.118),.057,0)
        p.line(T,.005,(x-.021*sign,.336,a+.09),(x-.021*sign,.358,z),(x-.021*sign,.381,b-.093))
    if ch:
        p.pad(B,(x-.018*sign,.504,a+.18),(.014,.052,.166),.019,0)
        p.line(M,.011,(x-.026*sign,.502,a+.119),(x-.036*sign,.491,a+.147),
               (x-.034*sign,.511,a+.228))
    grip=.039 if s is TWIN else .034 if s is DIESEL else .023
    p.line(s.hide if family(s) is PIPER else D,.015,(x-.01*sign,.436,z-.105),
           (x-sign*grip,.409,z-.071),(x-sign*grip,.399,z+.139),(x-sign*.01,.42,z+.166))
    tag=('Rear' if back else 'Front')+(' right' if sign>0 else ' left')
    if ch:
        o.joint(p,tag+' door',ch,(x+.019*sign,.54,a),Y,sign*radians(angle))
    else:
        o.save(p,'Cabin '+tag+' wall')


def high_shell(o,s):
    # PA-28 has a single entry and three lights per side. High-wing
    # Tecnams have a separate aft-right boarding door and no centre mullion.
    p=Parts()
    pa=family(s) is PIPER
    a,b,c,d,angles={
        PIPER:(-.488,.235,.302,.929,(62 if s in CLASSICS else 67,0)),
        DIESEL:(-.531,.259,.327,1.143,(59,56)),
        TWIN:(-.544,.204,.299,1.202,(64,53))}[family(s)]
    top=s.h-(.16 if pa else .137)
    roof(p,s.liner,s.w,top+.008,s.h,a+.125,s.end)
    for z in (a+.139,b+.031,d+.045):
        hoop(p,s.liner,s.w-.007,top+.008,s.h-.009,z,.013)
    for hand in SIDES:
        front='cabin_doors' if s is not TWIN else 'crew_door' if hand<0 else 'service_door'
        aft='cabin_doors' if s is TWIN else 'service_door'
        hatch(o,s,hand,a,b,False,None if pa and hand<0 else front,angles[0])
        hatch(o,s,hand,c,d,True,None if pa or hand<0 else aft,angles[1])
        x=s.w*hand
        p.box(s.liner,(x+.009*hand,.03,(a+d)*.5),(.026,.065,d-a))
        p.box(M,(x-.009*hand,.058,(a+b)*.5),(.025,.009,b-a))
        p.box(s.liner,(x+.01*hand,top/2,(b+c)/2),(.027,top,c-b-.019))
        p.box(T,(x-.005*hand,.79,(b+c)/2),(.011,.473,.016))
        # Screen pillars rake up to the leading edge of the roof.
        p.pad(s.liner,(x+.009*hand,.365,(-.995+a)/2),(.035,.737,.973+a),.034,0)
        p.line(s.liner,.028,(x,.678,a-.044),(x,top+.04,a-.044),(x,top+.04,a+.14))
        p.line(s.liner,.022,(x,.697,-.916),(x,top+.015,a-.041))
        p.rod(B,(x-.019*hand,.693,-.908),(x-.019*hand,top+.01,a-.04),.008)
        if pa:
            reveal(p,s.liner,x,d+.009,s.end,0,top,.601,.091,0,.273,continuous=s in CLASSICS)
            if s in CLASSICS:
                p.pad(s.liner,(x+.013*hand,top+.014,(a+s.end)/2),(.037,.021,s.end-a),.008,0)
                p.box(s.liner,(x+.01*hand,top*.5,d+.004),(.03,top,.014))
                p.pad(s.hide,(x-.019*hand,.295,s.rear),(.041,.062,.358),.028,0)
                p.box(T,(x-.014*hand,.47,s.rear),(.01,.012,.309))
        else:
            p.pad(s.liner,(x+.009*hand,top/2,(d+s.end)/2),(.034,top,s.end-d-.017),.028,0)
            p.line(T,.009,(x,.593,d+.037),(x,.661,s.end-.064))
        for z in (-.019,s.rear):
            xx=.257*hand
            p.pad(s.liner,(xx,s.h-.023,z),(.132,.042,.241),.043,1)
            for pos in (-.059,.052):
                p.pin(D,xx,s.h-.055,z+pos,.042,.014,1)
                p.pin(B if pos>0 else W,xx,s.h-.059,z+pos,.031,.008,1)
                if pos>0:p.box(T,(xx,s.h-.061,z+pos),(.058,.004,.006))
    hoop(p,s.liner,s.w-.019,top+.015,s.h-.015,a-.039,.026,.091)
    p.line(D,.021,(-s.w,.73,-.927),(0,.753,-.983),(s.w,.73,-.927))
    if pa:
        p.rod(D,(0,.75,-.982),(0,s.h-.01,a+.068),.021)
        p.rod(T,(0,.769,-.96),(0,s.h-.02,a+.082),.006)
        if s not in CLASSICS:
            p.box('trWine',(-.512,.32,-.617),(.021,.173,.156))
            p.pin(B,-.508,.32,-.617,.064,.015,0)
            p.rod(R,(-.484,.32,-.617),(-.484,.362,-.634),.011)
        else:
            # Finish the glare shield corners and sun visor pivots.
            for side in SIDES:
                x=side*(s.w-.021)
                p.pad(s.liner,(x,.767,-.652),(.038,.094,.288),.027,0)
                p.rod(M,(side*.148,s.h-.058,-.446),(side*.351,s.h-.105,-.446),.006)
                p.pad(F if s is WARRIOR else s.hide,(side*.226,s.h-.087,-.374),
                      (.216,.014,.151),.027,1)
                for u in (.151,.302):
                    p.pin(M,side*u,s.h-.103,-.421,.008,.017,1)
    if s is TWIN:
        p.pad(G,(0,s.h-.018,.485),(.26,.05,.302),.085,1)
        p.pin(R,0,s.h-.058,.485,.076,.021,1)
        p.rod('amber',(0,s.h-.068,.439),(0,s.h-.068,.531),.014)
    else:
        p.pad(s.liner,(0,s.h-.017,.254),(.137,.044,1.05),.047,1)
        for i in range(14):
            p.box(D,(0,s.h-.041,.064+i*.009),(.083,.006,.003))
    o.save(p,'Cabin headliner and pillars')


def bubble(o,s):
    p,q=Parts(),Parts()
    da=s is DIAMOND
    low=.533 if da else .587
    end=.496 if da else .429
    for hand in SIDES:
        x=hand*s.w
        p.loft(s.liner,[[(hand*(s.w-d),y,z) for d,z in
                ((v,-.996),(v,s.end),(v-.024,s.end),(v-.024,-.996))]
                for y,v in ((0,.048),(.137,.019),(.28,.001),(low,0))])
        p.pad(F if da else D,(x-.012*hand,.346,-.204),(.016,.286,.753),.061,0)
        if da:
            for z in steps(-.511,.103,16):
                p.rod(G,(x-.024*hand,.245,z),(x-.024*hand,.398,z+.031),.003)
            p.rod(G,(x-.025*hand,.398,-.521),(x-.025*hand,.398,.146),.008)
        else:
            p.line(F,.012,(x-.027*hand,.42,-.484),(x-.027*hand,.252,-.254),
                   (x-.027*hand,.42,-.079))
        p.box(M,(x,low+.005,-.095),(.034,.014,1.66))
        q.line(D,.016,(x,low+.04,-.569 if not da else -.77),(x,low+.04,end))
        q.rod(M,(x,low+.04,-.31),(x-.058*hand,low+.082,-.248),.01)
        q.rod(B,(x-.058*hand,low+.082,-.248),(x-.058*hand,low+.082,-.173),.014)
    if da:
        # Rear-hinged DA canopy, opaque crown and fixed triangular quarter ports.
        hoop(q,C,s.w,low+.032,s.h,end,.039,-.047)
        roof(q,C,s.w,low+.032,s.h,-.186,end-.031,.485)
        hoop(q,G,s.w,low+.033,s.h,-.771,.02,.584)
        for hand in SIDES:
            x=.442*hand
            p.line(C,.022,(x,.562,.54),(x,.791,.56),(x,.726,.784),(x,.594,.893),(x,.562,.54))
        roof(p,C,.455,.557,s.h-.15,.556,s.end,.596)
        o.joint(q,'DA20 rear bow','cabin_doors',(0,low+.04,end),X,radians(36))
    else:
        # Rail separation allows the moving bow to telescope over the turtledeck.
        hoop(p,G,s.w-.053,low+.012,s.h-.079,-.649,.029,.329)
        hoop(q,G,s.w,low+.036,s.h,-.567,.026,.319)
        hoop(q,F,s.w,low+.036,s.h,end,.034,-.044)
        roof(q,D,s.w,low+.036,s.h,-.252,end-.04,.19)
        q.pad(T,(0,s.h-.02,.021),(.057,.033,.204),.024,1)
        p.pad(F,(0,low-.046,.982),(1.02,.08,.074),.032,1)
        roof(p,F,s.w-.068,low+.016,s.h-.101,end+.064,s.end)
        o.joint(q,'Mentor sliding hood','cabin_doors',(0,low,0),X,0,(0,.055,.61))
    o.save(p,'Cabin composite tub')


def cushion(p,m,x,z,base,tilt,stations):
    # Upright upholstery sections (height above pan, full width, depth, offset).
    p.loft(m,[[(x+dx,base+u,z+tilt*u+extra+dz)
               for dx,dz in arc(width,depth,.034,6)] for u,width,depth,extra in stations])


def belt(p,x,y,z,tilt,top,hand,paired,classic=False):
    # Park each lap strap on the seat and run the webbing over the bolsters.
    for d in SIDES:
        p.line('trWeb',.006,(x+.172*d,y-.041,z-.205),(x+.163*d,y+.019,z-.194))
        p.loft('trWeb',[[(x+d*u,y+h+t,z+v+r)
                          for t,r in ((0,-.019),(.005,-.019),(.005,.019),(0,.019))]
                         for u,h,v in ((.166,.019,-.194),(.121,.031,-.175),(.018,.077,-.143))])
        if d==hand or paired:
            off=.076 if paired else .13
            # Keep the strap in front of the full depth of the raised
            # side rolls and the Dakota's upper transverse seam.
            shoulder_webbing(p,'trWeb',[(x+d*off,y+top-.03,z+tilt*top-.077),
                                       (x+d*off,y+top-.114,z+tilt*(top-.114)-(.104 if classic else .089)),
                                       (x+d*.066,y+.231,z+tilt*.231-.112),
                                       (x+d*.011,y+.082,z-.143)],.036,.004)
            p.pad('alloy',(x+d*off,y+top-.031,z+tilt*top-.066),(.053,.026,.03),.007)
    p.pad(M,(x,y+.078,z-.144),(.071,.046,.02),.009)
    p.pad(B,(x,y+.078,z-.158),(.059,.036,.011),.006)
    p.box(R,(x,y+.081,z-.165),(.037,.016,.006))


def seats(o,s,rear=False):
    p=Parts()
    row=s.rear if rear else 0
    top,tilt,width={
        PIPER:(.471,.178,.424),DIAMOND:(.542,.383,.435),MENTOR:(.688,.216,.441),
        DIESEL:(.725,.148,.434),TWIN:(.748,.177,.464)}[family(s)]
    y=s.pan+(.026 if rear else 0)
    if rear and family(s) is PIPER:
        p.pad(s.hide,(0,y-.061,row),(.918,.111,.398),.058,1,.031)
        if s in CLASSICS:
            # The upholstery already supplies two complete backs. The old
            # bench mesh protruded through both. Keep the cross member low.
            p.pad(s.hide,(0,y+.018,row+.208),(.917,.119,.077),.033,2,.012)
            p.pad(s.hide,(0,y+.064,row+.166),(.068,.196,.088),.022)
            for hand in SIDES:
                p.pad(D,(hand*.231,.111,row-.01),(.38,.22,.297),.025)
        else:p.pad(s.hide,(0,y+.163,row+.224),(.91,.473,.11),.066,2,.031)
    if s is DIAMOND:
        p.pad(C,(0,.068,.06),(.972,.137,.341),.049,1)
        p.pad(C,(0,.314,.408),(.975,.619,.107),.048)
    for side in SIDES:
        x=side*(s.c if not rear else (.224 if family(s) is PIPER else s.c-.031))
        z=row+(.196 if s is DIAMOND else .167)
        if s is not DIAMOND:
            for d in SIDES:
                u=x+d*width*.315
                p.pad(D,(u,.023,row),(.047,.036,.531),.012,1)
                p.box(M,(u,.044,row),(.021,.008,.482))
                p.line(D,.022,(u,.043,row-.181),(u,y-.089,row+.084),(u,y-.089,row-.161),(u,.043,row+.16))
            p.pad(G,(x,y-.119,row),(width*.9,.062,.354),.028,1)
        # Seat pans of the stick aircraft have two separate thigh extensions.
        if s in (DIAMOND,MENTOR):
            p.pad(s.hide,(x,y-.053,row+.046),(width,.091,.294),.053,1,.029)
            for d in SIDES:
                p.pad(s.hide,(x+.147*d,y-.039,row-.116),(.139,.096,.222),.044,1,.027)
                p.pad(s.fabric,(x+.138*d,y-.006,row-.111),(.09,.037,.178),.028,1,.018)
            p.pad(s.fabric,(x,y-.012,row+.058),(.317,.036,.263),.024,1,.011)
        else:
            if not rear or family(s) is not PIPER:
                p.pad(s.hide,(x,y-.064,row),(width,.115,.426),.062,1,.031)
            p.pad(s.fabric,(x,y-.014,row-.006),(width*.744,.033,.375),.031,1,.012)
        if family(s) is PIPER:
            profiles={
                WARRIOR:[(-.08,.39,.092,0),(.052,.409,.10,0),(.272,.402,.104,0),
                         (.39,.387,.096,0),(.448,.339,.081,0),(.47,.265,.047,0)],
                DAKOTA:[(-.08,.394,.095,0),(.063,.432,.132,0),(.18,.425,.136,0),
                        (.345,.419,.134,0),(.407,.398,.121,0),(.451,.356,.096,0),(.474,.293,.047,0)],
                ARROW:[(-.08,.39,.096,0),(.065,.421,.116,0),(.195,.395,.117,0),
                       (.308,.422,.124,0),(.399,.394,.112,0),(.452,.329,.091,0),(.474,.241,.049,0)]}
            cushion(p,s.hide,x,z,y,tilt,profiles.get(s,[(-.08,.393,.09,0),(.024,.423,.12,0),
                    (.381,.421,.117,0),(.449,.374,.1,0),(.47,.32,.055,0)]))
            cushion(p,s.fabric,x,z,y,tilt,[(.019,.258,.041,-.052),(.058,.302,.061,-.05),
                    (.387,.301,.061,-.05),(.419,.246,.037,-.052)])
            if s is DAKOTA:
                for v in steps(.079,.364,6):
                    p.line(s.hide,.004,(x-.138,y+v,z-.08+v*.157),(x,y+v+.018,z-.078+v*.157),
                           (x+.138,y+v,z-.08+v*.157))
                if not rear:
                    p.pad(s.fabric,(x,y+.157,z+.131),(.334,.227,.021),.025)
                    p.rod(s.hide,(x-.151,y+.235,z+.145),(x+.151,y+.235,z+.145),.008)
            elif s is ARROW:
                for u in (-.113,.113):
                    cushion(p,s.hide,x+u,z,y,tilt,[(.033,.071,.071,-.062),(.21,.081,.082,-.056),(.368,.058,.054,-.053)])
                    p.pad(s.hide,(x+u,y-.006,row-.008),(.071,.042,.364),.028,1,.014)
            if s in CLASSICS:
                for d in SIDES:
                    p.rod(s.hide,(x+d*.169,y-.009,row-.178),(x+d*.169,y-.009,row+.141),.01)
                if s is not DAKOTA and not rear:
                    p.pad(s.fabric,(x,y+.162,z+.113),(.293,.193,.022),.026,2,.009)
                    for i in range(2):
                        p.pad(T,(x,y+.226+i*.011,z+.129),(.223,.008,.019),.003)
                    p.pad(s.hide,(x,y+.149,z+.142),(.307,.149,.026),.023,2,.009)
            for u in steps(-.119,.119,5 if s is WARRIOR else 2 if s in (DAKOTA,ARROW) else 9):
                if s is ARROW and u:continue  # keep the raised leather rolls clear
                p.rod(s.hide,(x+u,y+.053,z-.072),(x+u,y+.387,z-.012),.0029)
                p.rod(s.hide,(x+u,y+.004,row-.178),(x+u,y+.004,row+.12),.0027)
            if not rear:
                for d in SIDES:
                    p.pin(M,x+d*.051,y+.443,z+.082,.008,.118,1)
                p.pad(s.hide,(x,y+.574,z+.089),(.302 if s is DAKOTA else .271,.148 if s is ARROW else .115,.108),.042,2,.021)
                p.pad(s.fabric,(x,y+.574,z+.041),(.244,.1,.031),.036,2,.007)
            for d in SIDES:
                # The cloth channels turn around a separate welt at the shoulder.
                if s in CLASSICS:
                    # Follow the front tangent of each loft station. A straight
                    # chord passes inside the convex backrest at the shoulder.
                    edge=[(x+d*(w/2-.034),y+u,z+tilt*u-depth/2-.0007)
                          for u,w,depth,_ in profiles[s][1:-1]]
                    _,h,v=edge[-1]
                    p.line('trPaper' if s is DAKOTA else 'trBuff',.0026,*edge,(x,h,v))
                else:
                    p.line('trBuff',.003,(x+d*.189,y+.029,z-.046),
                           (x+d*.188,y+.374,z+.013),(x+d*.169,y+.429,z+.031),
                           (x+d*.139,y+.455,z+.044),(x,y+.461,z+.046))
                p.line(s.hide,.004,(x+d*.15,y+.001,row+.126),
                       (x+d*.15,y+.001,row-.166),(x+d*.135,y-.024,row-.198))
        elif s is DIAMOND:
            cushion(p,T,x,z,y,tilt,[(-.024,.407,.084,0),(.138,.421,.126,0),
                                    (.412,.38,.108,0),(.546,.349,.08,0)])
            for d in SIDES:
                cushion(p,F,x+.154*d,z,y,tilt,[(.029,.072,.118,-.027),(.164,.089,.14,-.024),
                         (.39,.059,.113,-.021),(.508,.041,.088,-.01)])
            cushion(p,C,x,z,y,tilt,[(.006,.26,.065,-.044),(.13,.28,.092,-.049),
                                    (.461,.261,.077,-.041),(.534,.254,.051,-.03)])
            p.pad(F,(x,y+.642,z+.243),(.277,.168,.084),.043,2,.022)
            for d in SIDES:
                # Formed foam bolsters wrap the control-stick cutout.
                p.line(T,.004,(x+d*.099,y+.008,row-.197),(x+d*.085,y+.011,row-.155),
                       (x+d*.085,y+.011,row-.061),(x+d*.061,y+.009,row-.027),
                       (x,y+.009,row-.019))
                p.pad(D,(x+d*.082,y+.535,z+.142),(.064,.032,.037),.009)
                p.pin(M,x+d*.082,y+.535,z+.119,.009,.008)
        elif s is MENTOR:
            cushion(p,s.hide,x,z,y,tilt,[(-.052,width,.104,0),(.114,width,.134,0),
                (.321,.368,.117,0),(.46,.405,.098,0),(.555,.304,.079,0),
                (.648,.249,.077,0),(.693,.211,.041,0)])
            p.pad(s.fabric,(x,y+.603,z+.08),(.218,.135,.079),.048,2,.014)
            for d in SIDES:
                # Split padded channel running past the thigh supports.
                p.pad(F,(x+d*.139,y+.01,row-.116),(.088,.024,.185),.032,1,.007)
                for j in range(4):
                    p.pad(C,(x+d*.139,y+.023,row-.172+j*.038),(.074,.009,.028),.012,1)
                p.line(D,.003,(x+d*.09,y+.551,z+.036),(x+d*.1,y+.607,z+.037),
                       (x+d*.085,y+.655,z+.043),(x,y+.664,z+.045))
            for i in range(5):
                a=.015+i*.091
                cushion(p,s.fabric,x,z,y,tilt,[(a,.235,.042,-.052),
                        (a+.04,.279,.067,-.058),(a+.089,.248,.047,-.051)])
            for d in SIDES:
                for i in range(6):
                    u=.052+.07*i
                    cushion(p,C,x+d*.06,z,y,tilt,[(u-.026,.073,.008,-.09),
                        (u,.098,.013,-.09),(u+.026,.073,.008,-.09)])
                for i in range(4):
                    p.pad(C,(x+d*.062,y+.01,row-.033+i*.041),(.102,.016,.034),.014,1)
                p.line('trSteel',.004,(x+d*.168,y+.034,z-.064),(x+d*.157,y+.337,z+.013),
                       (x+d*.178,y+.454,z+.053),(x+d*.124,y+.54,z+.076))
        else:
            # Open headrest bridge. The NG has a wider quilted insert, curved
            # ivory shoulder panel and armrest. The TDI has map pockets aft.
            ng=s is TWIN
            shoulder=top-.227
            cushion(p,s.hide,x,z,y,tilt,[(-.062,width*.93,.095,0),(.041,width,.138,0),
                    (.285,width*.963,.117,0),(shoulder-.04,.369,.096,0),(shoulder,.348,.099,0)])
            for d in SIDES:
                cushion(p,s.hide,x+d*.116,z,y,tilt,[(shoulder-.013,.116,.101,0),
                        (shoulder+.053,.079,.092,0),(shoulder+.089,.075,.091,0)])
                p.rod(T,(x+d*.16,y+.129,z+tilt*.129-.057),(x+d*.148,y+shoulder,z+tilt*shoulder-.048),.002)
            cushion(p,s.hide,x,z,y,tilt,[(shoulder+.069,.306,.094,0),
                   (top-.061,.29,.112,0),(top-.014,.255,.096,0),(top,.208,.058,0)])
            p.pad(s.hide,(x,y+top-.084,z+tilt*top-.067),(.223,.133,.053),.046,2,.016)
            high=shoulder-(.07 if ng else .026)
            cushion(p,s.fabric,x,z,y,tilt,[(.019,.286,.051,-.046),
                    (.153,.302,.055,-.046),(high-.021,.267,.054,-.046),(high,.234,.039,-.046)])
            if ng:
                for d in SIDES:
                    # Contrasting inner binding follows the headrest aperture.
                    p.line('trCaramel',.003,(x,y+shoulder,z+tilt*shoulder-.052),
                           (x+d*.061,y+shoulder,z+tilt*shoulder-.052),
                           (x+d*.075,y+shoulder+.053,z+tilt*shoulder-.036),
                           (x+d*.064,y+shoulder+.069,z+tilt*shoulder-.037),
                           (x,y+shoulder+.069,z+tilt*shoulder-.037))
                    p.pin(M,x+d*.181,y+.016,row+.143,.019,.008,1)
                # Raised, individually faceted diamonds, clipped to the inlay.
                for flat in (False,True):
                    for j in range(7 if flat else 9):
                        for i in range(4-j%2):
                            u=(i-1.5+.5*(j%2))*.065
                            v=.055+.043*j
                            def stitch(r,t,lift):
                                if flat:return (x+u+r,y+.003+lift,row+v+t-.193)
                                return (x+u+r,y+v+t,z+tilt*(v+t)-.073-lift)
                            p.loft(s.fabric,[[stitch(dx*f,dy*f,h) for dx,dy in
                                    ((.031,0),(0,.04),(-.031,0),(0,-.04))] for f,h in ((1,-.001),(.53,.006))])
            else:
                for d in SIDES:
                    p.rod(T,(x+d*.099,y+.037,z-.069),(x+d*.095,y+.473,z+.001),.0026)
                if not rear:
                    p.pad(F,(x,y+.163,z+.093),(.337,.206,.066),.026)
                    for u in steps(-.145,.145,17):
                        p.rod(T,(x+u,y+.214,z+.124),(x+u*.982,y+.258,z+.132),.0043)
                    p.rod(D,(x-.155,y+.268,z+.13),(x+.155,y+.268,z+.13),.006)
                    # Elastic pocket visible through the extra right-hand door.
                    for u in steps(-.143,.143,12):
                        p.line('trSteel',.004,(x+u*.93,y+.074,z+.126),
                               (x+u,y+.163,z+.131),(x+u*.99,y+.213,z+.126))
                    p.pad(W,(x+.037,y+.267,z+.115),(.144,.096,.008),.007)
                    for j in range(3):
                        p.box(T,(x+.037,y+.286+j*.008,z+.12),(.103,.002,.002))
        belt(p,x,y,z,tilt,top if family(s) in (DIAMOND,PIPER) else top-.236,side,s is DIAMOND,s in CLASSICS)
    if s is MENTOR:
        p.pad(F,(0,.223,.111),(.092,.144,.229),.027,1)
        p.pad(D,(0,.298,.108),(.087,.044,.242),.016,1)
        for d in SIDES:
            p.pin(M,s.c*d-.025,.325,.174,.031,.053,0)
    if s is TWIN and not rear:
        p.pad(D,(0,.324,.052),(.119,.36,.218),.031,0)
        p.pad(C,(0,.515,.035),(.125,.049,.254),.024,1,.014)
    o.save(p,'Cabin '+('rear' if rear else 'front')+' seats')


def baggage(o,s):
    p=Parts()
    a=s.rear+.413 if s.rear else .464
    y={DIAMOND:.496,MENTOR:.362,PIPER:.314,DIESEL:.244,TWIN:.186}[family(s)]
    b=s.end-.047
    z=(a+b)/2
    width=2*s.w-(.105 if s.rear else .204)
    p.pad(s.liner,(0,y/2,z),(width,y,b-a),.036,1)
    p.pad(D,(0,y+.009,z),(width-.014,.016,b-a-.024),.016,1)
    p.pad(s.liner,(0,(s.h-.185)/2,s.end),(s.w*(1.927 if s.rear else 1.62),s.h-.185,.037),.117)
    if s.rear:
        p.pad(s.liner,(0,s.h-.174,s.end),(s.w*1.79,.345,.041),.146)
        # Return the aft jamb into the curved crown. Its sill is fixed but
        # the upper joint follows each PA-28's individual headliner height.
        jamb_top=s.h-.128 if s in CLASSICS else 1.028
        for d in SIDES:
            p.pad(s.liner,(d*(s.w-.045),(jamb_top+.008)/2,s.end),
                  (.103,jamb_top-.008,.053),.027)
            if s in CLASSICS:
                p.box(s.liner,(d*(s.w-.053),s.h-.162,s.end+.004),(.114,.054,.034))
        p.loft(s.liner,[[(s.w*sin(t),s.h-.163+.164*cos(t),z)
                    for t in steps(-pi/2,pi/2,24)] for z in (s.end-.018,s.end+.024)])
    for d in SIDES:
        x=d*(width/2-.057)
        p.box(T,(x,y+.017,z),(.023,.007,b-a-.063))
        for u in (a+.06,b-.06):
            ring(p,M,x,y+.041,u,.024,.006,.019)
    # A soft flight bag, zip, loop handles and a smaller folder. Demonstration load.
    bx=-.121 if s is not MENTOR else .109
    depth=min(.238,b-a-.072)
    height=.143 if s is DIAMOND else .192 if s is not TWIN else .254
    p.pad('trCadet',(bx,y+.018+height/2,z),(.386,height,depth),.046,2,.024)
    for off in (-.123,.123):
        p.pad(D,(bx+off,y+.023+height/2,z),(.026,height+.009,depth+.008),.029,0)
    p.line('trWeb',.009,(bx-.068,y+height+.016,z),(bx-.047,y+height+.063,z),
           (bx+.047,y+height+.063,z),(bx+.068,y+height+.016,z))
    p.rod(T,(bx-.166,y+height*.73,z-depth/2),(bx+.163,y+height*.73,z-depth/2),.003)
    for i,m in enumerate(('trWine',W,'trWine')):
        p.pad(m,(-bx*2.08,y+.026+i*.014,z),(.224,.013,depth),.019,1)
    if s is DIAMOND:
        for x in steps(-.366,.366,10):
            p.line(G,.003,(x,y+.028,a+.026),(x,y+height+.048,a+.058),
                   (x,y+height+.082,z),(x,y+height+.048,b-.058),(x,y+.028,b-.026))
        for zz in steps(a+.064,b-.064,6):
            level=y+height+.082-.034*abs(zz-z)/(z-a-.058)
            p.rod(G,(-.371,level,zz),(.371,level,zz),.003)
    if s is TWIN:
        p.pad('trCaramel',(.23,y+.178,z),(.214,.219,depth),.034)
        p.pad(D,(.23,y+.289,z),(.124,.038,.04),.012)
    o.save(p,'Cabin baggage shelf and restraints')


def student_controls(o,s):
    p=Parts()
    da,pm,pa,ng=s is DIAMOND,s is MENTOR,family(s) is PIPER,s is TWIN
    for side in SIDES:
        x=side*s.c
        tag='Left' if side<0 else 'Right'
        q=Parts()
        if da or pm:
            y=.122 if da else .158
            z=-.226 if da else -.264
            p.pad(G,(x,y/2-.006,z),(.126,y-.012,.114),.023,1)
            # Pleated boot moves with the stick. Bound its base well above
            # the stationary mount even at the combined roll/pitch extremes.
            q.pin(B,x,y+.009,z,.031,.084,1)
            for i in range(5):
                q.pin(D,x,y+.017*i+.015,z,.052-.006*i,.016,1)
            u=.46 if da else .536
            if da:
                q.rod(G,(x,y+.05,z),(x,u-.021,z+.021),.016)
                q.pad(B,(x,u,z+.022),(.041,.126,.051),.02,1,.011)
                q.pad(B,(x,u+.058,z+.032),(.048,.053,.071),.021,2,.014)
                q.pin(M,x,u+.06,z+.067,.016,.005)
                q.pin(G,x,u+.06,z+.072,.011,.004)
                q.pin(R,x,u+.079,z+.017,.006,.009,1)
            else:
                q.line(D,.017,(x,y+.057,z),(x,.258,z-.064),(x,.334,z-.061),(x,.448,z+.013))
                q.pad(B,(x,u-.045,z+.016),(.047,.131,.056),.023,1,.014)
                q.pad(G,(x,u+.027,z+.024),(.073,.092,.068),.033,2,.016)
                q.pin(B,x,u+.019,z+.057,.023,.005)
                for d in SIDES:
                    q.pad(D,(x+.009*d,u+.018,z+.065),(.015,.021,.009),.003)
                    q.box(W,(x+.009*d,u+.018,z+.07),(.007,.003,.002))
                q.pin(R,x-.019,u+.066,z+.009,.008,.012,1)
                q.pad(B,(x,u+.054,z+.058),(.042,.011,.005),.004)
            o.joint(q,tag+' centre stick','ailerons',(x,y,z),Z,-.25 if da else -.222)
            o.rig[-1]['pitch']=.19 if da else .204
        else:
            y=.545 if pa else .583 if ng else .558
            z=-.278 if pa else -.295 if ng else -.303
            # The full stroke is inside the collar, with an annular air gap.
            ring(p,G,x,y,s.face,.033,.131,.017)
            ring(p,M,x,y,s.face+.123,.03,.012,.016)
            q.pin(M,x,y,s.face+.077,.013,z-s.face-.069)
            if pa:
                q.pad(B,(x,y,z),(.088,.071,.076),.022)
                q.pad(M,(x,y,z+.039),(.061,.053,.006),.006)
                q.box('trWine',(x,y,z+.044),(.044,.034,.006))
            else:
                q.loft(B,[[(x+f*w,y+v,z+t) for f,t in
                          ((-1,-.023),(1,-.023),(1,.018),(-1,.018))]
                          for v,w in ((-.032,.126),(-.013,.113),(.035,.043),(.046,.021))])
                q.loft(T,[[(x+f*w,y+v,z+t) for f,t in
                          ((-1,.017),(1,.017),(1,.022),(-1,.022))]
                          for v,w in ((-.014,.093),(.025,.033),(.032,.013))])
                q.pad(G,(x,y+.002,z+.022),(.086,.023,.009),.008)
                if ng:
                    q.pad(D,(x,y+.053,z),(.071,.018,.049),.008)
            for d in SIDES:
                profile=([(.025,0),(.094,-.022),(.118,-.007),(.122,.082)] if pa else
                         [(.063,-.021),(.133,-.028),(.152,-.013),(.156,.073),(.133,.135)] if ng else
                         [(.075,-.018),(.122,-.028),(.132,-.008),(.132,.086),(.114,.115)])
                q.line(B,.016 if pa else .018,*[(x+d*a,y+b,z) for a,b in profile])
                xx=x+d*profile[-1][0]
                yy=y+profile[-1][1]
                q.pad(B,(xx,yy,z),(.038 if pa else .057,.057,.053),.018,2,.012)
                if pa:
                    for j in range(4):
                        q.pin(G,xx,y+.002+j*.016,z,.019,.009,1)
                else:
                    q.pad(D,(xx,yy+.003,z+.025),(.044,.036,.006),.014)
                if d<0:
                    q.pin(R,xx-.008,yy+.026,z,.006,.008,1)
                    q.box(F,(xx+.01,yy+.026,z),(.01,.009,.021))
            o.joint(q,tag+' control wheel','ailerons',(x,y,z),Z,-.91 if pa else -.852 if ng else -.8,
                    (0,0,.039 if pa else .045))
        # Each of the four pedals has its own hinge and signed direction.
        for d in SIDES:
            q=Parts()
            px=x+d*(.091 if pa else .086 if da else .097)
            z=s.face-(.151 if da else .162 if pm else .175)
            y=.098 if da else .12 if pm else .138
            if da or pa:
                pivot=(px,.309 if da else .338,z-.05)
                q.line(D,.011,pivot,(px,y+.036,z-.04),(px,y,z))
                q.pin(M,px-.053,y,z,.012,.106,0)
                if da:
                    for f in SIDES:
                        q.rod(F,(px+f*.038,y,z),(px+f*.036,y+.079,z-.027),.006)
                    q.pin(D,px-.042,y+.079,z-.027,.014,.084,0)
                else:
                    for f in SIDES:
                        q.rod(M,(px+f*.033,y,z),(px+f*.033,y+.076,z-.017),.007)
                    q.pad(F,(px,y+.066,z-.009),(.097,.072,.022),.013)
                    for j in range(4):
                        q.box(B,(px,y+.043+j*.014,z+.005),(.081,.005,.006))
                p.pin(D,px-.064,pivot[1]+.026,pivot[2],.016,.128,0)
                p.rod(G,(px,pivot[1]+.026,-.99),(px,pivot[1]+.026,pivot[2]),.014)
                throw=.22 if pa else .268
            else:
                # PM fig. 7-2 and TDI fig. 7-4 show matching floor-mounted rockers.
                pivot=(px,.048,z+.019)
                p.pin(G,px-.076,.048,z+.019,.012,.152,0)
                p.box(D,(px,.024,z+.019),(.144,.021,.067))
                q.rod(F,(px,.065,z+.019),(px,y,z-.016),.012)
                q.pin(M,px-.054,y,z,.013,.108,0)
                for f in SIDES:
                    q.rod(T,(px+f*.041,y,z),(px+f*.041,y,z-.028),.008)
                q.rod(D,(px-.032,.068,z-.067),(px-.032,y,z-.024),.009)
                if ng:
                    q.line(G,.007,(px-.047,y,z),(px-.047,y+.092,z-.027),
                           (px+.047,y+.092,z-.027),(px+.047,y,z))
                    q.pad(D,(px,y+.075,z-.025),(.105,.051,.019),.011)
                    for t in (-.011,0,.011):
                        q.rod(F,(px-.045,y+.075+t,z-.014),(px+.045,y+.075+t,z-.014),.002)
                else:
                    q.loft(F,[[(px+a,y+v,z+t+w) for a,w in
                         ((-.046,0),(.046,0),(.046,.006),(-.046,.006))]
                         for v,t in ((-.011,.01),(.012,.012),(.044,-.019),(.062,-.022),
                                     (.089,-.014),(.106,-.008),(.112,-.017))])
                    q.pin(D,px-.046,y+.108,z-.006,.005,.092,0)
                    q.pin(M,px-.048,y,z,.014,.005,0)
                throw=-.231
            o.joint(q,tag+(' port' if d<0 else ' starboard')+' pedal','rudder',pivot,X,d*throw)
    o.save(p,'Pedestal column bearings and footwell')



def gauge(p,x,y,z,r,index):
    p.pin(D,x,y,z,r,.008)
    p.pin(B,x,y,z+.008,r*.922,.004)
    if index==1:
        # Split sky / earth disk, bounded by a single rim.
        for d in SIDES:
            p.loft('blue' if d==1 else 'walnut',[[(x+r*.74*cos(t),y+d*r*.74*sin(t),z+v)
                      for t in steps(0,pi,14)] for v in (.012,.013)])
        p.box('amber',(x,y,z+.015),(1.28*r,.004,.002))
    elif index==3:
        p.box(W,(x,y,z+.013),(1.25*r,.003,.002))
        p.box(W,(x,y,z+.013),(.004,.63*r,.002))
    else:
        a=index*2.441
        p.rod(W,(x,y,z+.014),(x+r*.712*cos(a),y+r*.712*sin(a),z+.014),.00155,6)
        if index in (2,4):
            p.rod(T,(x,y,z+.014),(x-.34*r,y+.24*r,z+.014),.002,6)
    p.pin(T,x,y,z+.014,.004,.002)
    for i in range(24 if r>.03 else 16):
        a=tau*i/(24 if r>.03 else 16)
        dx,dy=r*sin(a),r*cos(a)
        t=.684 if i%4==0 else .78
        p.rod('trGrass' if index>6 and i in (2,3,4) else W,
              (x+.86*dx,y+.86*dy,z+.013),(x+t*dx,y+t*dy,z+.013),.001 if r>.03 else .00078,5)


def tach(o,p,x,y,z,r):
    p.pin(D,x,y,z,r,.009)
    p.pin(B,x,y,z+.009,r*.918,.003)
    o.displays.append(dict(kind='dial',centre=[x,y,z+.013],w=r*1.81,h=r*1.81))


def screen(o,p,x,y,z,w,h,kind,knobs):
    rim=.032 if knobs else .013
    p.pad(B,(x,y,z+.009),(w+rim*2,h+.037,.021),.009)
    p.box('ink',(x,y,z+.021),(w,h,.003))
    o.displays.append(dict(kind=kind,centre=[x,y,z+.023],w=w,h=h))
    for side in SIDES:
        xx=x+side*(w/2+rim*.55)
        for yy in steps(y-h/2-.005,y+h/2-.007,knobs-1) if knobs>1 else (y-h/2-.009,):
            p.pin(F,xx,yy,z+.02,.01,.006)
            p.pin(D,xx,yy,z+.026,.008,.009)
        if knobs:
            for n in range(4):
                p.box(D,(xx,y-.027+n*.017,z+.021),(.014,.012,.006))
    for xx in steps(x-w*.45,x+w*.45,11 if knobs else 7):
        p.box(D,(xx,y-h/2-.009,z+.021),(.014,.009,.005))
        p.box(T,(xx,y-h/2-.008,z+.024),(.006,.0015,.001))


def breakers(p,x,y,z,n,m,pitch):
    p.box(G,(x+(n-1)*pitch/2,y+(m-1)*pitch/2,z+.003),(pitch*n,pitch*m,.007))
    for i in range(n):
        for j in range(m):
            u=x+i*pitch
            v=y+j*pitch
            p.pin(F,u,v,z+.006,.007,.004)
            p.pin(B,u,v,z+.01,.005,.008)
            p.box(T,(u,v-pitch*.371,z+.007),(.012,.002,.002))


def rocker(o,p,x,y,z,material,ch=None):
    p.box(B,(x,y,z+.006),(.021,.039,.013))
    q=Parts() if ch else p
    q.pad(material,(x,y,z+.024),(.016,.032,.009),.004)
    q.box(W if material!=W else G,(x,y-.008,z+.029),(.009,.002,.002))
    if ch:
        o.joint(q,'Avionics master' if ch=='display' else 'Panel lights',ch,
                (x,y,z+.024),X,.34)


def selector(o,p,x,y,z,gear=False):
    p.pad(B,(x,y,z+.005),(.048,.061,.009),.006)
    for d in (-1,0,1):
        p.box(W,(x-.016,y+.019*d,z+.01),(.009,.002,.002))
    q=Parts()
    q.rod(M,(x,y,z+.016),(x,y,z+.048),.005)
    if gear:
        q.pin(M,x-.008,y,z+.049,.019,.016,0)
        q.pin(T,x-.01,y,z+.049,.013,.02,0)
    else:
        if o.id=='pmentor':
            q.pin(G,x,y,z+.036,.011,.021)
            q.pad(F,(x,y,z+.058),(.031,.011,.012),.004)
        elif o.id=='p2006t':
            q.loft(B,[[(x+i*w,y+j*h,z+u) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
                      for w,h,u in ((.008,.007,.029),(.021,.009,.049),(.023,.007,.062))])
            q.pin('amber',x,y-.009,z+.043,.005,.012)
        elif o.id=='da20':
            q.pin(B,x,y,z+.032,.019,.017)
            q.pad(G,(x,y,z+.053),(.029,.011,.019),.004)
        else:
            q.pad(W,(x,y,z+.048),(.042,.014,.029),.006)
        q.box(T,(x,y,z+.063),(.036,.003,.003))
    # Rotate the moving part initially to down (gear) or up (flaps).
    for vertices,_ in q.groups.values():
        for i,(u,v,w) in enumerate(vertices):
            a=.43 if gear else -.397
            vertices[i]=(u,y+(v-y)*cos(a)-(w-z-.016)*sin(a),z+.016+(v-y)*sin(a)+(w-z-.016)*cos(a))
    o.joint(q,'Gear wheel' if gear else 'Flap switch','gear' if gear else 'flaps',
            (x,y,z+.016),X,-.86 if gear else .794)


def stack(p,x,y,z,n,width=.156):
    for j in range(n):
        yy=y-.043*j
        p.pad(B,(x,yy,z+.009),(width,.042,.023),.005)
        for d in SIDES:
            xx=x+d*(width/2-.014)
            p.pin(F,xx,yy,z+.021,.01,.006)
            p.pin(D,xx,yy,z+.027,.009,.009)
            p.box('trCadet',(x+d*.028,yy+.006,z+.022),(.053,.015,.003))
            for i in range(5):
                u=x+d*.028+(i-2)*.008
                p.box(D,(u,yy-.01,z+.022),(.006,.008,.006))
                p.box('amber' if j%2 else 'cyan',(u,yy+.006,z+.024),(.004,.008,.002))


def vent(p,x,y,z):
    p.pin(T,x,y,z,.036,.01)
    p.pin(B,x,y,z+.01,.032,.008)
    for u in (-.012,.012):
        p.box(D,(x,y+u,z+.019),(.054,.004,.009))


def fascia(p,s,low,outline,material):
    # Height function in the frontal plane, constant depth through the cowl.
    z=s.face
    samples=steps(-s.w+.073,s.w-.073,46)
    pts=[(x,outline(x)) for x in samples]
    p.loft(material,[[(x,y,d) for x,y in [(-s.w+.073,low),(s.w-.073,low)]+pts[::-1]]
                     for d in (z-.208,z)])
    p.loft(G,[[(x,y+v,z+t) for v,t in ((-.007,-.223),(.018,-.209),(.021,.032),
                                           (.011,.059),(-.002,.055),(-.009,.029))] for x,y in pts])
    p.line(D,.005,*[(x,y+.005,z+.058) for x,y in pts[::2]])


def classics_panel(o,s):
    # A representative panel for each period. Positions in photos vary by radio fit.
    p=Parts()
    z=s.face
    arrow=s is ARROW
    dak=s is DAKOTA
    fascia(p,s,.416,lambda x:.847-.171*x*x,'trGraphite' if dak else F if arrow else 'trSlate')
    p.pad(G,(0,.511,z+.002),(.922,.192,.018),.038)
    def overlay(kind,x,y,w,h,depth,**info):
        # The portable model retains the engraved physical dial and pointer.
        # The browser adds stencilled faces on top of the physical meshes.
        o.displays.append(dict(kind=kind,centre=[x,y,z+depth],w=w,h=h,**info))
    def instrument(x,y,r,face,idx,depth=0):
        gauge(p,x,y,z+depth,r,idx)
        overlay('paDial',x,y,r*1.798,r*1.798,.019+depth,face=face)
        for a in SIDES:
            for b in SIDES:
                p.pin(M,x+r*.81*a,y+r*.81*b,z+depth,.0025,.006)
    def radio(x,y,n,w):
        stack(p,x,y,z,n,w)
        for j in range(n):
            overlay('paRadio',x,y-j*.043+.006,.098,.016,.026,slot=j)
    # PA-28-161 Fig 7-15 and PA-28-236 Fig 7-15. The flight six-pack
    # remains in front of the left seat. An ADF and clock sit outboard.
    for j,(top,bottom) in enumerate((('ASI','TURN'),('AI','HDG'),('ALT','VSI'),('NAV 1','NAV 2'))):
        x=(-.346 if arrow else -.337 if dak else -.331)+j*(.086 if arrow else .087)
        for row,(y,face) in enumerate(((.752,top),(.662,bottom))):
            instrument(x,y,.0405,face,j+4*row)
    instrument(-.421,.656,.037,'ADF',4)
    instrument(-.423,.733,.026,'UTC',2)
    radio(.044,.777,4 if s is WARRIOR else 5,.15)
    for i in range(3):
        p.pad(B,(-.104+i*.021,.807,z+.005),(.018,.012,.008),.003)
        p.box('amber' if i==2 else 'trWine',(-.104+i*.021,.807,z+.009),(.014,.007,.002))
    for j in range(5):
        x=-.376+j*.066
        p.box(D,(x,.593,z+.019),(.063,.031,.012))
        for d in SIDES:p.pin(T,x+.025*d,.593,z+.024,.002,.003)
    overlay('paScale',-.244,.593,.309,.028,.027)
    if s is WARRIOR:
        # The fixed-pitch trainer carries an RPM dial, not a prop lever.
        p.pad(T,(.239,.714,z+.008),(.193,.161,.016),.016)
        for y in (.657,.706,.766):
            p.pad(G,(.239,y,z+.018),(.176,.038,.009),.006)
            for x in (.166,.312):p.pin(M,x,y,z+.024,.004,.004)
        instrument(.391,.749,.032,'VAC',9)
        p.pad(B,(.392,.663,z+.007),(.088,.036,.01),.005)
        overlay('paPlate',.392,.663,.084,.026,.014,legend='HOURS')
        radio(-.367,.463,1,.147)
    else:
        if arrow:
            instrument(.179,.728,.041,'MP',9)
            instrument(.269,.728,.038,'FUEL',10)
            selector(o,p,.157,.559,z+.011,True)
            # 761-639 VII: three green lamps BELOW the lever, unsafe
            # light at the top of the instrument panel, not a fourth green.
            for x,y in ((.148,.479),(.17,.479),(.159,.5)):
                p.pin(B,x,y,z+.013,.009,.008)
                p.pin('trGrass',x,y,z+.021,.006,.005)
                overlay('paGear',x,y,.014,.014,.027)
            p.pad(B,(.164,.805,z+.007),(.073,.023,.014),.005)
            p.box('trWine',(.164,.805,z+.015),(.066,.018,.002))
            overlay('paUnsafe',.164,.805,.066,.018,.017)
            radio(.385,.753,2,.112)
            p.pad(D,(.37,.64,z+.017),(.144,.047,.012),.007)
            overlay('paPlate',.37,.64,.133,.031,.025,legend='PA-28R-201')
        else:
            radio(.225,.777,2,.161)
            instrument(.37,.748,.035,'VAC',9)
            p.pad(D,(.229,.67,z+.011),(.165,.068,.019),.011)
            p.pad(T,(.229,.67,z+.021),(.09,.057,.008),.007)
            p.pin(B,.226,.68,z+.026,.011,.009)
            p.box(B,(.226,.657,z+.027),(.072,.007,.004))
            # Engine-control instruments straddle the left control column.
            instrument(-.158,.47,.035,'MP',9,.012)
            p.pad(F,(.324,.572,z+.015),(.219,.061,.018),.011)
            for j in range(3):p.pin(B,.233+j*.037,.571,z+.022,.011,.024)
            for dy in (-.009,.009):
                p.box(G,(.376,.571+dy,z+.025),(.082,.006,.003))
                p.box(B,(.372+dy,.571+dy,z+.032),(.013,.012,.016))
    tach(o,p,-.167,.548,z+.013,.039)
    if not arrow:instrument(.169,.458,.029,'AMPS',8,.013)
    if s is WARRIOR:instrument(-.158,.463,.029,'OIL',9,.013)
    if arrow:instrument(-.365,.468,.029,'AMPS',8,.013)
    p.pin(B,-.235,.461,z+.012,.019,.022)
    p.pin(M,-.235,.461,z+.034,.013,.007)
    p.rod(T,(-.235,.461,z+.04),(-.225,.443,z+.071),.003)
    p.pad(B,(-.222,.438,z+.074),(.016,.021,.009),.005)
    for j in range(7):
        rocker(o,p,-.081+j*.03,.544,z+.012,W if j>1 else R,{1:'display',5:'light'}.get(j))
    breakers(p,.21,.441,z+.012,11 if dak else 10,2,.022)
    vent(p,-.403,.548,z+.012)
    if not dak:vent(p,.398,.548,z+.012)
    overlay('paPlate',.008,.573,.212,.013,.027,legend='BAT  ALT  FUEL  BCN  NAV  LTS  PITOT')
    overlay('paPlate',.322,.498,.23,.014,.026,legend='CIRCUIT BREAKERS')
    p.pin(T,0,.826,z-.091,.017,.058,1)
    instrument(0,.90,.039,'COMP',4,-.064)
    p.pin(G,0,.90,z-.128,.043,.065)
    p.pin(B,-s.w+.014,.276,-.374,.074,.019,0)
    p.pin(T,-s.w+.034,.276,-.374,.053,.006,0)
    p.rod(R,(-s.w+.051,.261,-.41),(-s.w+.051,.299,-.332),.009)
    o.save(p,'Flight instruments '+s.deck)


def piper_panel(o,s):
    if s in CLASSICS:return classics_panel(o,s)
    p=Parts()
    z=s.face
    fascia(p,s,.416,lambda x:.846-.171*x*x,F)
    p.pad(G,(0,.516,z+.001),(.929,.202,.017),.038)
    # Early Archer cluster, centre radio stack, right-hand map compartment.
    for row,y in enumerate((.759,.667)):
        for j in range(4):
            gauge(p,-.412+j*.084,y,z,.041,4*row+j)
    for y in (.749,.668):
        gauge(p,-.073,y,z,.029,9 if y>.7 else 10)
    stack(p,.046,.778,z,5,.156)
    p.pad(D,(.301,.71,z+.007),(.286,.146,.021),.022)
    p.pad('trWine',(.301,.71,z+.017),(.261,.121,.009),.014)
    p.pin(M,.302,.749,z+.022,.011,.009)
    for j in range(4):
        p.box(F,(.292,.669+j*.008,z+.023),(.176,.003,.002))
    tach(o,p,-.17,.554,z+.01,.041)
    for j in range(4):
        gauge(p,-.358+j*.066,.461,z+.01,.029,8+j)
    for j in range(7):
        rocker(o,p,-.08+j*.03,.544,z+.01,W if j>1 else R,
               {1:'display',5:'light'}.get(j))
    vent(p,-.398,.548,z+.011)
    vent(p,.399,.549,z+.011)
    breakers(p,.17,.448,z+.01,10,2,.025)
    p.pin(T,0,.828,z-.092,.017,.061,1)
    gauge(p,0,.902,z-.064,.04,4)
    # Period compass can and the red port-side fuel selector.
    p.pin(G,0,.902,z-.128,.043,.065)
    p.pin(B,-s.w+.014,.276,-.374,.074,.019,0)
    p.pin(T,-s.w+.034,.276,-.374,.053,.006,0)
    p.pin(G,-s.w+.04,.276,-.374,.043,.005,0)
    p.rod(R,(-s.w+.051,.261,-.41),(-s.w+.051,.299,-.332),.009)
    p.pin(M,-s.w+.041,.276,-.374,.013,.018,0)
    for j in range(4):
        for y in (.667,.759):
            x=-.412+j*.084
            for d in SIDES:
                for t in SIDES:
                    p.pin(M,x+.033*d,y+.033*t,z,.0027,.006)
    o.save(p,'Flight instruments Archer')


def diamond_panel(o,s):
    p=Parts()
    z=s.face
    fascia(p,s,.34,lambda x:.793*sqrt(1-.71*(x/.509)**2),G)
    screen(o,p,-.187,.536,z,.245,.176,'pfd',0)
    screen(o,p,-.066,.711,z,.068,.075,'standby',0)
    tach(o,p,-.16,.7,z,.038)
    screen(o,p,.045,.581,z,.126,.063,'nav',0)
    stack(p,.045,.503,z,2,.153)
    p.box(B,(.045,.66,z+.007),(.158,.037,.019))
    for j in range(9):
        for i in SIDES:p.box(F,(.045+.014*(j-4),.66+.007*i,z+.018),(.011,.009,.005))
    for j in range(4):
        for i in range(2):gauge(p,.169+i*.072,.404+j*.072,z,.031,8+j*2+i)
    breakers(p,.309,.368,z,7,4,.022)
    gauge(p,-.403,.449,z,.038,3)
    for d in SIDES:vent(p,d*.389,.541,z)
    for j in range(8):
        rocker(o,p,-.434+.022*j,.375,z,W,'light' if j==4 else None)
    p.pin(T,-.211,.375,z,.024,.013)
    p.pin(B,-.211,.375,z+.013,.016,.006)
    for i in range(4):rocker(o,p,-.145+.037*i,.375,z,W if i!=1 else R,'display' if i==2 else None)
    selector(o,p,.067,.38,z)
    for i in range(3):p.pin('trGrass' if i==2 else 'amber',.101,.363+i*.016,z,.005,.009)
    p.box(G,(-.237,.68,z+.004),(.065,.037,.01))
    for j in range(4):p.box('amber' if j==0 else R,(-.261+j*.017,.679,z+.011),(.01,.022,.006))
    # Instrument lighting keys on the bottom lip of the TXi and the
    # individual mounting plates for the eight right-hand gauges.
    for j in range(4):
        for i in range(2):
            u=.169+i*.072
            v=.404+j*.072
            p.pad(D,(u,v,z+.002),(.068,.068,.005),.009)
            ring(p,T,u,v,z+.008,.031,.003,.029,n=16)
            for d in SIDES:p.pin(M,u+d*.027,v+d*.027,z+.004,.0025,.003)
    p.pin(M,-.211,.375,z+.02,.009,.012)
    p.rod(T,(-.21,.375,z+.032),(-.197,.366,z+.047),.004)
    p.pad(B,(-.194,.362,z+.049),(.019,.027,.009),.005)
    o.save(p,'Flight instruments Diamond')


def mentor_panel(o,s):
    p=Parts()
    z=s.face
    def crown(x):
        return .815+.036*max(0,1-(x/.204)**2)**2-.103*(x/.503)**10
    fascia(p,s,.399,crown,D)
    for d in SIDES:
        p.pad(B,(d*.204,.663,z+.006),(.316,.243,.011),.026)
        screen(o,p,d*.204,.66,z+.011,.256,.17,'pfd' if d<0 else 'nav',0)
        vent(p,d*.457,.517,z)
        for j in range(4):
            p.box('trGrass' if d<0 else R,(d*.064+.022*(j-1),.805,z+.008),(.017,.018,.015))
    p.pin(B,0,.719,z,.047,.012)
    screen(o,p,0,.718,z+.012,.057,.055,'standby',0)
    p.pin(G,0,.595,z,.04,.006)
    breakers(p,.39,.566,z,4,7,.026)
    p.pad(B,(-.237,.505,z+.006),(.264,.068,.015),.013)
    for i in range(3):
        x=-.283+i*.043
        p.pin(T,x,.514,z+.014,.01,.012)
        p.rod(M,(x,.514,z+.025),(x,.498,z+.038),.005)
        p.pad(R,(x,.485,z+.04),(.023,.048,.017),.007)
    p.pin(R,-.153,.506,z+.015,.024,.009)
    p.pin(B,-.153,.506,z+.024,.019,.023)
    rocker(o,p,-.342,.507,z+.014,R,'display')
    for i in range(3):rocker(o,p,-.314+.033*i,.429,z,G)
    for i in range(3):p.pin(B,.164+.053*i,.495,z,.017,.031)
    rocker(o,p,.118,.494,z,R)
    selector(o,p,.171,.432,z)
    for i in range(4):rocker(o,p,.224+i*.032,.433,z,G,'light' if i==1 else None)
    p.pad(D,(0,.422,z+.011),(.195,.228,.056),.023)
    screen(o,p,0,.479,z+.04,.15,.061,'touch',0)
    stack(p,0,.405,z+.04,2,.166)
    p.pin(B,0,.846,z-.091,.018,.051,1)
    gauge(p,0,.906,z-.073,.038,6)
    for i in range(3):
        u=-.283+i*.043
        p.pin(M,u-.016,.518,z+.035,.006,.032,0)
        for d in SIDES:
            p.box(R,(u+d*.011,.501,z+.036),(.005,.036,.019))
        p.box('trGrass',(u,.468,z+.015),(.015,.005,.006))
        p.box(W,(u,.534,z+.015),(.031,.002,.004))
    o.save(p,'Avionics Mentor')


def garmin_pair(o,s):
    p=Parts()
    ng=s is TWIN
    z=s.face
    y=.762 if ng else .716
    width=.226 if ng else .218
    def lip(x):
        if ng:return .897-.034*x**2-.11*(x/.54)**12
        return .853+.043*max(0,1-(x/.162)**2)**2-.076*(x/.497)**8
    fascia(p,s,.41 if ng else .442,lip,G if ng else F)
    p.pad(B,(0,y,z+.003),(s.w*2-.161,.243,.013),.067)
    for d,kind in zip(SIDES,('pfd','nav')):
        screen(o,p,(.205 if ng else .193)*d,y,z+.012,width,width*.75,kind,3)
    for j in range(10):
        for d in SIDES:p.box(D,(-.041+d*.007,y-.072+j*.016,z+.016),(.011,.012,.011))
    if ng:
        p.pin(B,.013,.815,z+.012,.044,.01)
        screen(o,p,.013,.815,z+.022,.054,.05,'standby',0)
        selector(o,p,.011,.695,z+.012,True)
        breakers(p,.384,.664,z+.012,5,8,.026)
        for i in range(3):
            p.pad(R,(-.457+.041*i,.456,z+.014),(.026,.051,.027),.009)
        for x in (-.459,-.398):
            p.pin(D,x,.548,z,.022,.022)
            p.rod(T,(x-.008,.56,z+.023),(x+.008,.533,z+.023),.003)
        for i in range(11):
            rocker(o,p,-.156+.031*i,.574,z,R if i in (0,10) else D,{7:'display',4:'light'}.get(i))
        for d in SIDES:vent(p,d*.477,.473 if d>0 else .74,z+.011)
        selector(o,p,.184,.465,z)
        for i in range(4):rocker(o,p,.232+i*.03,.465,z,D)
        for j in range(3):
            u=-.457+.041*j
            p.pin(M,u-.016,.481,z+.019,.006,.032,0)
            for v in (.446,.455,.464):p.box('trWine',(u,v,z+.028),(.019,.002,.005))
        # Physical GCU keys, with a separate twelve-key number block.
        p.pad(D,(0,.46,z+.022),(.225,.139,.055),.021)
        p.pad(B,(0,.46,z+.051),(.203,.12,.012),.011)
        for i in range(10):
            for j in range(4):
                x=-.085+i*.017+(.009 if i>=7 else 0)
                yy=.424+j*.015
                if i>=7:p.pin(F,x,yy,z+.057,.007,.004)
                else:p.box(G,(x,yy,z+.059),(.014,.012,.005))
                p.box(W,(x,yy,z+.063),(.004,.004,.002))
        for d in SIDES:
            p.pin(F,d*.066,.499,z+.057,.012,.017)
            p.pin(G,d*.066,.499,z+.074,.009,.007)
        for i in range(5):p.box(D,(-.036+i*.018,.499,z+.061),(.015,.01,.008))
    else:
        screen(o,p,.002,.756,z+.012,.041,.053,'standby',0)
        gauge(p,.002,.674,z+.013,.024,6)
        breakers(p,.369,.632,z+.012,5,8,.024)
        p.pad(G,(0,.518,z+.011),(.915,.083,.022),.024)
        for i in range(7):
            rocker(o,p,-.154+i*.029,.52,z+.022,R if i==1 else D,{0:'display',4:'light'}.get(i))
        p.pin(T,.079,.518,z+.022,.018,.026)
        selector(o,p,.152,.52,z+.022)
        p.pin(R,-.422,.515,z+.022,.019,.023)
        p.pad(G,(0,.425,z+.007),(.182,.091,.043),.03)
        p.pin(T,0,.424,z+.029,.033,.009)
        p.rod(R,(-.018,.402,z+.046),(.021,.446,z+.046),.009)
        ring(p,M,0,.424,z+.037,.035,.005,.03)
        for a in steps(.28,pi-.28,7):
            p.rod(W,(.025*cos(a),.424+.025*sin(a),z+.04),
                  (.03*cos(a),.424+.03*sin(a),z+.04),.0016)
        for j in range(7):
            u=-.154+j*.029
            for d in SIDES:
                p.box(B,(u+d*.013,.52,z+.027),(.003,.047,.011))
            p.box(W,(u,.547,z+.025),(.019,.003,.004))
        for d in SIDES:vent(p,d*.411,.701 if d<0 else .516,z+.024)
    o.save(p,'Flight instruments '+s.deck)


def pedestal(o,s):
    p=Parts()
    if family(s) is PIPER:
        # Manual flap lever, button, notched quadrant and trim wheel.
        if s in CLASSICS or o.id=='pa28':
            # Real recess, rather than burying the rotating rim in a solid box.
            p.pad(G,(.026,.071,-.008),(.068,.14,.581),.011,1)
            p.pad(G,(-.033,.028,-.008),(.050,.055,.581),.009,1)
            for z0,z1 in ((-.298,-.243),(-.088,.279)):
                p.pad(G,(-.032,.097,(z0+z1)/2),(.047,.087,z1-z0),.011,1)
        else:
            p.pad(G,(0,.071,-.008),(.133,.14,.581),.026,1)
        p.box(B,(.014,.141,-.026),(.037,.009,.368))
        q=Parts()
        q.line(T,.012,(.006,.169,.128),(.014,.183,-.063),(.014,.198,-.124))
        q.rod(B,(.014,.198,-.118),(.014,.209,-.218),.018)
        q.rod(M,(.014,.209,-.218),(.014,.209,-.229),.01)
        o.joint(q,'Ratchet handle','flaps',(.006,.169,.128),X,.755)
        wheel=Parts() if s in CLASSICS or o.id=='pa28' else p
        wheel.pin(B,-.048,.129,-.109,.067,.021,0)
        for a in steps(.41,2.73,12):
            wheel.pin(T,-.047,.129+.066*sin(a),-.109+.066*cos(a),.004,.019,0)
        p.pad(D,(0,.381,-.521),(.168,.128,.12),.041,0)
        p.pin(G,-.079,.4,-.463,.065,.158,0)
        if s in CLASSICS or o.id=='pa28':
            for u in steps(.41,2.73,12):
                wheel.rod(T,(-.049,.129+.048*sin(u),-.109+.048*cos(u)),(-.049,.129+.062*sin(u),-.109+.062*cos(u)),.0018)
            wheel.pin(W,-.049,.184,-.109,.006,.023,0)
            for vertices,_ in wheel.groups.values():
                for i,(x,y,z) in enumerate(vertices):
                    vertices[i]=(x+.013,y+.02,z-.056)
            o.joint(wheel,'Pitch trim wheel','trim',(-.025,.149,-.165),X,-1.24)
        levers=((-.049,B),(.005,A),(.057,R)) if s in (ARROW,DAKOTA) else ((-.019,B),(.046,R))
        for x,m in levers:
            t=Parts() if m in (B,A) or s in CLASSICS else p
            t.rod(T,(x,.464,-.414),(x,.533,-.365),.008)
            t.pin(m,x-.023,.535,-.364,.023,.046,0)
            t.pin(M,x-.024,.535,-.364,.012,.003,0)
            if m==A:o.joint(t,'Propeller governor','pitch',(x,.4,-.463),X,-.88)
            if m==B:o.joint(t,s.deck+' throttle' if s in CLASSICS else 'Archer throttle','power',(x,.4,-.463),X,-.908)
            if m==R and s in CLASSICS:
                t.pin(R,x-.021,.535,-.364,.025,.009,0)
                t.pin(R,x+.011,.535,-.364,.025,.009,0)
                o.joint(t,'Mixture lever','mixture',(x,.4,-.463),X,-.845)
        p.pin(M,-.117,.443,s.face,.007,.068)
        p.pin(B,-.117,.443,s.face+.065,.013,.028)
    else:
        da,pm,ng=s is DIAMOND,s is MENTOR,s is TWIN
        h,width,z={DIAMOND:(.224,.132,-.225),MENTOR:(.271,.133,-.296),
                   DIESEL:(.284,.141,-.326),TWIN:(.301,.187,-.354)}[family(s)]
        p.loft(C if da else D,[[(u*w,v,t) for u,v in ((-1,.004),(1,.004),(1,a),(-1,a))]
                for t,w,a in ((s.face-.029,width*.5,h+.139),(s.face+.109,width*.5,h+.039),
                              (z-.132,width*.5,h),(z+.138,width*.5,h),(.103,.056,h-.088))])
        # Rolled cylinder under the lever arcs. The stems start outside
        # its radius, so that they never cut the top face during operation.
        rad=.093 if ng else .076
        p.pin(G,-width/2,h,z,rad,width,0)
        for d in SIDES:
            p.pin(T,d*(width*.5-.006)-.003,h,z,rad+.002,.006,0)
        track=[(-.049,F),(0,B),(.046,R)] if da else [(-.033,B),(.033,A)] if pm else (
              [(-.049,B),(-.019,B),(.028,A),(.058,A)] if ng else [(0,B)])
        for j,(x,m) in enumerate(track):
            p.pin(B,x-.006,h,z,rad+.002,.012,0)
            for a in steps(-.677,.677,8):
                p.pin(T,x+.009,h+rad*cos(a),z+rad*sin(a),.002,.006,0)
            q=p if m in (R,F) else Parts()
            a=.619 if m==B else -.478
            length=rad+(.066 if m==B else .051)
            def end(r):
                return (x,h+r*cos(a),z+r*sin(a))
            q.rod(M,end(rad+.006),end(length),.005)
            _,y,zz=end(length)
            if da and m==B:
                # DA20-C1 AFM 7.9.2, central T grip, square alternate-air lever on left.
                q.pad(B,(x,y,zz),(.052,.025,.031),.009,0)
                q.box(D,(x,y-.01,zz),(.018,.017,.021))
            elif da and m==F:
                q.pad(G,(x,y,zz),(.024,.031,.03),.004)
            elif m==A:
                q.pad(A,(x,y,zz),(.024 if ng else .035,.038,.047),.011,0)
                for offset in (-.011,0,.011):
                    q.box('blue',(x,y+.018,zz+offset),(.022,.004,.004))
            else:
                grip=.014 if ng or da else .043 if s is DIESEL else .024
                q.pin(m,x-grip,y,zz,.021,2*grip,0)
                q.pin(T if not ng else A,x-grip-.001,y,zz,.012,.002,0)
                if s is DIESEL:q.pin(M,x,y,zz+.015,.014,.011)
                if da and m==R:q.box(M,(x,y-.013,zz+.022),(.018,.03,.006))
            if m not in (R,F):
                o.joint(q,('Power lever ' if m==B else 'Propeller lever ')+str(j+1),
                        'power' if m==B else 'pitch',(x,h,z),X,-1.132 if m==B else .971)
        if ng:
            # Graduations wrap around the NG throttle drum, split between
            # the paired levers and the adjacent blue propeller levers.
            for t in steps(-.937,.937,20):
                yy,zz=h+.094*cos(t),z+.094*sin(t)
                p.pin(W,-.007,yy,zz,.0015,.018 if t>0 else .013,0)
                p.pin(F,.069,yy,zz,.0015,.009,0)
            for d in SIDES:
                p.box(W,(d*.038,h+.005,z+.099),(.043,.016,.008))
                for j in range(3):
                    p.box(B,(d*.038-.012+j*.012,h+.005,z+.104),(.005,.008,.002))
            for d in SIDES:
                p.pin(B,.033*d,.224,z+.138,.018,.038)
                p.pad(D,(.033*d,.224,z+.181),(.043,.042,.022),.01)
        elif da:
            p.pad(B,(0,.197,-.017),(.087,.019,.081),.01,1)
            switch=Parts()
            switch.pad(T,(0,.221,-.017),(.031,.015,.047),.005)
            for d in SIDES:
                switch.box(W,(0,.229,-.017+d*.014),(.022,.002,.004))
                p.box(W,(.027*d,.207,-.017),(.004,.002,.045))
            for d in SIDES:
                p.pad(G,(d*.02,.213,-.017),(.005,.026,.02),.002)
                p.pin(T,d*.019-.002,.221,-.017,.003,.004,0)
            o.joint(switch,'Console trim rocker','trim',(0,.221,-.017),X,.268)
            p.pin(R,0,.321,s.face+.026,.015,.057)
        elif pm:
            p.pad(G,(0,h-.036,-.091),(.102,.031,.094),.017,1)
            p.pin(M,0,h-.024,-.091,.031,.012,1)
            p.box(R,(0,h-.009,-.091),(.016,.012,.047))
    o.save(p,'Pedestal '+s.deck)


def cameras(o,s):
    labels=[]
    def view(words,eye,target,fov):
        labels.append(words.split('|'))
        o.view(eye,target,fov)
    y=s.h-.242
    v=.575 if s is DIAMOND else .641 if s is MENTOR else .645
    view('左座視野|Pilot seat|左席',(-s.c,y,.041),(-.134,v,s.face),64)
    view('雙座儀表全景|Panel overview|計器盤全景',(0,y+.057,.112),(0,v-.065,s.face),66)
    view({PIPER:'圓錶與無線電|Gauges and radios|丸形計器と無線機',
          DIAMOND:'TXi 與發動機錶|TXi and engine gauges|TXi とエンジン計器',
          MENTOR:'G3X 與備用儀表|G3X and standby|G3X と予備計器',
          DIESEL:'雙屏與備用姿態儀|Displays and attitude|二画面と予備姿勢計',
          TWIN:'雙屏與收輪開關|Displays and gear switch|二画面と脚スイッチ'}[family(s)],
          (-.097,v+.176,-.207),(-.084,v+.042,s.face),58)
    view({PIPER:'油門與手動襟翼|Throttle and manual flaps|スロットルと手動フラップ',
          DIAMOND:'油門與混合比|Throttle and mixture|スロットルとミクスチャー',
          MENTOR:'油門與槳距|Throttle and propeller|スロットルとプロペラ',
          DIESEL:'柴油單桿|Diesel power lever|ディーゼル単一レバー',
          TWIN:'航電鍵盤與雙發操縱|GCU and twin quadrant|GCU と双発レバー'}[family(s)],
          (.045,.774,.097) if family(s) is PIPER else (.065,.756,.029),(0,.384 if family(s) is PIPER else .318 if s is not TWIN else .418,-.285 if family(s) is not PIPER else -.226),63)
    view('方向舵腳蹬|Rudder pedals|ラダーペダル',(-s.c+.048,.276,-.369),(-s.c,.174,s.face-.16),54)
    if s.rear:
        view('後排雙座|Rear seating|後席',(0,s.h-.206,.36),(0,.656,s.rear+.18),78)
        view('右後座與側窗|Right seat and window|右後席と窓',(-.328,.846,.563),(.337,.649,s.rear+.112),68)
        view('後座向前看|From the rear row|後席から前方',(.007,s.h-.255,s.rear+.036),(0,.659,-.417),77)
        view('前座與肩帶|Front seats and belts|前席と肩ベルト',(0,s.h-.186,s.face+.105),(.07,.693,.172),68)
        view('後方行李區|Baggage bay|荷物室',(0,s.h-.118,s.rear+.373),(0,.404,s.end-.201),76)
    else:
        view('並排雙座|Side-by-side seating|並列シート',(0,s.h-.113,s.face+.135),(0,.518,.186),79)
        view('右座束帶|Right seat harness|右席のハーネス',(-.117,.768,-.231),(s.c,.408,.186),56)
        view('座後收納|Behind the seats|座席後方の収納',(0,s.h-.137,.39),(0,.559,s.end-.185),78)
        view('左側操縱桿|Left control stick|左操縦桿',(.074,.695,-.073),(-s.c,.374,-.225),63)
        view('艙罩與滑軌|Canopy rails|キャノピーのレール' if s is MENTOR else
             '後掀艙罩|Hinged canopy|後方開閉キャノピー',
             (-.252,.735,-.15),(.46,.818,.166),76)
    if s is ARROW:
        view('收輪選擇器|Gear selector|脚セレクター',(.083,.707,-.164),(.163,.536,s.face),44)
    if s is DAKOTA:
        view('動力錶組|Engine instruments|エンジン計器',(.147,.817,-.164),(.274,.695,s.face),51)
    if s is WARRIOR:
        view('學員側儀表|Student panel|訓練生席の計器',(-.233,.849,-.146),(-.238,.671,s.face),55)
    return labels


def build(o,k):
    s=CELLS[k]
    floor=Parts()
    floor.pad(D,(0,-.027,(s.end-1.02)*.5),(s.w*2+.035,.054,s.end+1.02),.06,1)
    bulk=.467 if s is DIAMOND else .714
    floor.pad(G,(0,bulk/2,-1.011),(s.w*2,bulk,.039),.093)
    for side in SIDES:
        floor.pad('trSlate',(side*s.c,.005,-.596),(.401,.009,.687),.038,1)
        for x in steps(-.141,.141,9):
            floor.box(D,(side*s.c+x,.011,-.68),(.009,.005,.283))
    o.save(floor,'Cabin floor')
    if s.rear:
        high_shell(o,s)
        seats(o,s,True)
    else:
        bubble(o,s)
    seats(o,s)
    baggage(o,s)
    student_controls(o,s)
    {PIPER:piper_panel,DIAMOND:diamond_panel,MENTOR:mentor_panel,
     DIESEL:garmin_pair,TWIN:garmin_pair}[family(s)](o,s)
    pedestal(o,s)
    return dict(suite=s.suite,deck=s.deck,engines=2 if s is TWIN else 1,
                width=s.w*2,height=s.h,seats=4 if s.rear else 2,labels=cameras(o,s))
