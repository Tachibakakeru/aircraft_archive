"""Leonardo / Kopter interiors. Metres, X right, Y up, Z aft.
Photo references, layout choices and approximations in rotor-leo.md.
"""
from math import cos, sin, tau, pi
from typing import NamedTuple
import numpy as np
from rotor_interiors import shoulder_webbing
from executive_interiors import Parts, PALETTE, arc

PALETTE.update(
    leoCarbon=(.018,.023,.03), leoSteel=(.115,.146,.178), leoLiner=(.64,.665,.67),
    leoPewter=(.335,.381,.401), leoPale=(.79,.81,.787), leoSlate=(.076,.09,.113),
    leoLead=(.218,.246,.269), leoOcean=(.024,.091,.211), leoSurf=(.058,.167,.296),
    leoSky=(.293,.449,.564), leoWool=(.58,.632,.692), leoCream=(.835,.758,.625),
    leoSaddle=(.38,.211,.123), leoOak=(.179,.084,.047), leoClay=(.356,.091,.063),
    leoMarine=(.026,.053,.088), leoStrap=(.037,.041,.054), leoOrange=(.954,.135,.037),
    leoSignal=(.989,.684,.037), leoFlax=(.515,.384,.246), leoStorm=(.163,.183,.21),
    leoIce=(.4,.794,.941), leoJade=(.054,.612,.335), leoWarm=(1,.863,.664))
SIDES = (-1,1)
X,Y,Z = (1,0,0),(0,1,0),(0,0,1)
B = .53  # cabin threshold aft of the cockpit datum


class Frame(NamedTuple):
    deck: str
    suite: str
    width: float
    height: float
    length: float
    pilot: float
    foot: float   # half cockpit beam
    roof: float
    bow: float    # projection of the nose at the windshield belt
    rake: float
    pillar: float
    crown: float  # curved side return
    console: float
    trim: str
    cushion: str
    insert: str
    belt: str
    # Window bay lengths (forward fixed, sliding, trailing fixed), glass lower/
    # upper height, corner radius. A zero indicates no forward fixed window.
    bays: tuple


TYPES = {
    'heli': Frame('AW139','Honeywell Primus Epic',2.10,1.42,2.70,.507,.96,1.48,
                  1.305,.626,.816,.094,.375,'leoLiner','leoMarine','leoSurf','leoStrap',
                  (.12,1.74,.84,.47,1.19,.094)),
    'aw109': Frame('AW109 Trekker','Genesys Aerosystems',1.56,1.29,2.08,.404,.76,1.36,
                   1.281,.696,.65,.121,.188,'leoWool','leoOcean','leoSky','leoStrap',
                   (.13,1.53,.42,.50,1.068,.126)),
    'aw119': Frame('AW119Kx','Garmin G1000H',1.61,1.28,2.10,.393,.795,1.36,
                   1.153,.541,.633,.092,.19,'leoCream','leoFlax','leoCream','leoOak',
                   (.16,1.19,.75,.474,1.085,.096)),
    'aw169': Frame('AW169','Integrated glass cockpit · dual touch',2.05,1.32,2.77,.476,.914,1.433,
                   1.183,.592,.746,.075,.34,'leoPale','leoPewter','leoWool','leoMarine',
                   (.132,1.865,.773,.414,1.113,.099)),
    'aw189': Frame('AW189','Integrated avionics · AMLCD',2.43,1.42,3.47,.531,1.046,1.5,
                   1.37,.704,.884,.061,.42,'leoPale','leoMarine','leoOcean','leoStorm',
                   (.872,1.698,.9,.353,1.205,.119)),
    'aw09': Frame('AW09','Garmin G3000H · development layout',1.59,1.42,2.13,.38,.765,1.42,
                  1.053,.463,.666,.11,.15,'leoPale','leoLead','leoStorm','leoOrange',
                  (.099,.968,1.063,.39,1.217,.132))
}


def plate(a,mat,p,size,r=.012,axis=2,n=3):
    """Small fittings with radiused corners and no heavy upholstery bevel."""
    i,j=(axis+1)%3,(axis+2)%3
    def point(u,v,d):
        xyz=list(p)
        xyz[axis]+=d
        xyz[i]+=u
        xyz[j]+=v
        return tuple(xyz)
    a.loft(mat,[[point(u,v,d*size[axis]*.5) for u,v in arc(size[i],size[j],r,n)]
                for d in SIDES])


def aperture(a,fn,w,h,r,mat,thick=.026,lip=.011):
    """Through opening in a mapped patch. Web, stepped reveal and rubber seal.
    fn(u,v,d) follows the local fuselage section; d increases outboard.
    """
    def contour(ww,hh,rad,d):
        # Subdivide the straight portions as well, keeping seals against
        # the curved windshield and the bowed doors instead of a chord.
        points=list(arc(ww,hh,rad,6))
        row=[]
        for i,(x,y) in enumerate(points):
            xx,yy=points[(i+1)%len(points)]
            steps=10 if i%6==5 else 1
            for j in range(steps):
                row.append(fn(.5+(x+(xx-x)*j/steps)/w,.5+(y+(yy-y)*j/steps)/h,d))
        return row
    # Match points on four corner radii to the four rectangular corners.
    outer=contour(w,h,.0004,0)
    def inner(dw,d):
        return contour(w-2*dw,h-2*dw,r,d)
    # A web is a hollow annulus. Determine its inward-facing side in
    # parameter space, independently of which side of the aircraft it is on.
    # Kit.loft's solid end-cap heuristic would turn one of these rings over.
    du=np.subtract(fn(1,.5,0),fn(0,.5,0))
    dv=np.subtract(fn(.5,1,0),fn(.5,0,0))
    outward=np.subtract(fn(.5,.5,.02),fn(.5,.5,0))
    reverse=np.dot(np.cross(du,dv),outward)>0
    def join(m,*loops):
        verts,faces=a.groups[m]
        n=len(loops[0])
        for j,row in enumerate(loops):
            start=len(verts)
            verts.extend(row[::-1] if reverse else row)
            if j:
                for i in range(n):
                    p,q=start+i,start+(i+1)%n
                    faces.extend(((p-n,q-n,q),(p-n,q,p)))
    join(mat,outer,inner(lip,.001),inner(lip+.009,.009))
    # Overlap the rubber and trim by 0.6 mm to seal their independently
    # quantized edges, including the corners of the quarter windows.
    join('leoCarbon',inner(lip+.0084,.0084),inner(lip+.016,.008),
         inner(lip+.019,.014),inner(lip+.019,thick),contour(w,h,.0004,thick),outer)


def patch(a,fn,u,v,mat,depth=.027,n=9):
    rows=[]
    for i in range(n+1):
        t=v[0]+(v[1]-v[0])*i/n
        rows.append([fn(p,t,d) for p,d in ((u[0],0),(u[1],0),(u[1],depth),(u[0],depth))])
    a.loft(mat,rows)


def greenhouse(o,k,f):
    a=Parts()
    h,c,w=f.roof,f.pilot,f.foot
    light=k in ('aw109','aw119','aw09')
    bubble=k=='aw09'
    # Compound windscreen: windscreen bow, quarter pillar, rising lower
    # sill and a tapered, separately framed foot well on each side.
    split=.41 if bubble else .535 if light else .593
    belt=-.673 if bubble else -.758 if k=='aw119' else -.83
    for s in SIDES:
        def edge(t):
            return (f.pillar+(.055 if bubble else .03)*sin(pi*t)-.086*t*t,
                    belt+(.265 if bubble else .395)*t*t)
        def screen(u,t,d):
            x,z=edge(t)
            front=-f.bow+f.rake*t**(2.9 if bubble else 2.25)
            return (s*(u*x+u*d),split+t*(h-.105-split),
                    front+(z-front)*u**(1.7 if bubble else 2.45)-d)
        def chin(u,t,d):
            x,y,z=screen(u,0,d)
            return (x*(.872+.128*t),y*t,z+(.125 if bubble else .053)*(1-t)**2)
        aperture(a,screen,f.pillar,h-.105-split,.112 if bubble else .082,'leoSlate',.034,.015)
        aperture(a,chin,f.pillar,split,.094,'leoSteel',.04,.031 if bubble else .061)
        for i in (0,1):
            pts=[screen(i,t/10,-.006) for t in range(11)]
            if i or s>0:a.line('leoCarbon',.022 if i else .019,*pts)
        # Side door follows the sloped corner post, narrowing at the roof.
        def door(u,t,d):
            p=t*(h-.105)
            x,_,z=(screen(1,(p-split)/(h-.105-split),0) if p>split else chin(1,p/split,0))
            return (x*(1-u)+s*((w-.098*t**4-.04*(1-t)**4)*u
                               +.049*sin(pi*u)+d),p,z+(B-z)*u)
        cut=.263 if k in ('aw189','aw09') else .302 if k=='aw109' else .30
        def upper(u,v,d):
            return door(u,cut+v*(1-cut),d)
        aperture(a,upper,1.09,h*(1-cut),.117 if light else .098,'leoSteel',.037,.036)
        if k in ('aw189','aw09','aw119'):
            aperture(a,lambda u,t,d:door(u,t*cut,d),1.08,h*cut,.078,'leoSlate',.034,.043)
        else:
            for j in range(6):patch(a,door,(j/6,(j+1)/6),(0,cut),'leoSlate',n=3)
            p=door(.671,.143,-.011)
            plate(a,'leoCarbon',p,(.03,.133,.386),.023,0)
            for t in (0,.022,.044):
                a.box('leoPewter',(p[0]-.018*s,p[1]+t,p[2]),(.009,.006,.347))
        a.line('leoCarbon',.017,*[door(u/10,cut,-.003) for u in range(11)])
        # Latch, pull and split hinge knuckles.
        for t in (.23,.73):
            p=door(.039,t,-.008)
            a.pin('leoLead',p[0],p[1]-.046,p[2],.015,.092,1)
            a.pin('chrome',p[0],p[1]-.013,p[2],.016,.026,1)
        x,y,z=door(.825,cut-.031,-.001)
        a.pin('leoCarbon',x,y,z,.037,-s*.041,0)
        plate(a,'red',(x-s*.05,y,z-.039),(.018,.024,.124),.009,0)
        a.line('leoPewter',.012,*[door(u,cut-.10,d) for u,d in
                                   ((.607,0),(.645,-.042),(.798,-.042),(.828,0))])
        # Raised crown with a skylight swept back from the windscreen.
        def crown(u,v,d):
            x,_,z=screen(u,1,0)
            return (x+(s*(w-.098)*u-x)*v,
                    h-.105*(1-v)**3-.052*sin(pi*v/2)*u**4+d,z+(B-z)*v)
        patch(a,crown,(0,.287),(0,1),'leoSteel')
        for lo,hi in ((0,.121),(.732 if light else .836,1)):
            patch(a,crown,(.287,1),(lo,hi),'leoSteel')
        end=.732 if light else .836
        aperture(a,lambda u,v,d:crown(.287+.713*u,.121+(end-.121)*v,d),
                 .55,.72,.082,'leoLead',.032,.02)
        a.loft('leoSteel',[[door(t,1,0),door(t,1,.03),crown(1,t,.027),crown(1,t,0)]
                          for t in (i/12 for i in range(13))])
        # Overlap the two curved header seams with an inboard rubber bead.
        # The window reveal and crown have different tessellation at the join.
        a.line('leoCarbon', .006, *[door(j/32,1,-.003) for j in range(33)])
        # The floor follows both the curved sill and the lower front door edge.
        for fn in (lambda u:chin(u,0,0),lambda u:door(u,0,0)):
            a.loft('leoSlate',[[fn(t),(fn(t)[0],-.04,fn(t)[2]),(0,-.04,B),(0,0,B)]
                               for t in (i/12 for i in range(13))])
        plate(a,'leoCarbon',(s*c,.006,-.398),(.407,.012,.751),.04,1)
        for i in range(9):
            a.box('leoSteel',(s*c,.014,-.749+i*.042),(.335,.004,.012))
        # Two-part pantograph wiper, parked either side of the post.
        if not bubble:
            a.line('leoCarbon',.006,screen(.097,.01,.039),screen(.084,.373,.046),
                   screen(.123,.677,.043))
            a.line('leoCarbon',.009,*[screen(.123,t/12,.045) for t in range(3,12)])
    o.save(a,'Crew glazing and floor')


def knob(a,x,y,z,r=.012,up=False,mat='leoLead'):
    axis=1 if up else 2
    a.pin('leoCarbon',x,y,z,r*1.19,.009,axis)
    a.pin(mat,x,y+.009*up,z+.009*(not up),r,.013,axis)
    a.box('leoPale',(x,y+(.022 if up else .004),z+(-.004 if up else .022)),
          (.002,.002 if up else .009,.009 if up else .002))


def keyset(a,x,y,z,n,m,dx=.019,dz=.018,up=True,light='leoPale'):
    for i in range(n):
        for j in range(m):
            u=x+(i-(n-1)*.5)*dx
            v=(j-(m-1)*.5)*dz
            a.box('leoCarbon',(u,y+.004 if up else y+v,z+v if up else z+.004),
                  (dx*.81,.009 if up else dz*.79,dz*.79 if up else .009))
            a.box(light if (i+j)%4 else 'leoPewter',
                  (u,y+.009 if up else y+v+.002,z+v-.002 if up else z+.009),
                  (dx*.42,.0015 if up else .0026,.0026 if up else .0015))


def clock(a,x,y,z,r,face='leoCarbon',theta=.98):
    a.rod('leoSteel',(x,y,z),(x,y,z+.013),r*1.21,28)
    a.rod(face,(x,y,z+.013),(x,y,z+.015),r,28)
    for i in range(24):
        t=i*tau/24
        p,q=r*cos(t),r*sin(t)
        b=.72 if i%3==0 else .835
        a.rod('leoPale',(x+p*b,y+q*b,z+.016),(x+p*.96,y+q*.96,z+.016),.00093,5)
    a.line('leoWarm',.0015,(x,y,z+.017),(x+r*cos(theta)*.72,y+r*sin(theta)*.72,z+.017))
    a.line('leoOrange',.001,(x,y,z+.018),(x-.59*r,y-.35*r,z+.018))
    a.pin('chrome',x,y,z+.017,.003,.003)


def glass(o,a,kind,x,y,z,w,h):
    o.display(a,kind,x,y,z,w,h)
    if kind=='standby':return
    keyset(a,x,y-h/2-.007,z-.005,10,1,w/11,.009,False)
    if o.id not in ('aw189','aw169'):
        for s in SIDES:
            p=x+s*(w/2+.0175)
            keyset(a,p,y,z-.007,1,6,.013,h*.11,False)
            for sign in SIDES:knob(a,p,y+sign*h*.415,z-.01,.008)



# Tiny engraved legends are geometry, including in the portable exports.
# 3 x 5 strokes grouped in horizontal runs keep the vertex count modest.
LETTERS={
    'A':(2,5,7,5,5),'B':(6,5,6,5,6),'C':(3,4,4,4,3),'D':(6,5,5,5,6),
    'E':(7,4,6,4,7),'F':(7,4,6,4,4),'G':(3,4,5,5,3),'H':(5,5,7,5,5),
    'I':(7,2,2,2,7),'J':(1,1,1,5,2),'K':(5,5,6,5,5),'L':(4,4,4,4,7),
    'M':(5,7,7,5,5),'N':(5,7,7,7,5),'O':(2,5,5,5,2),'P':(6,5,6,4,4),
    'R':(6,5,6,5,5),'S':(3,4,2,1,6),'T':(7,2,2,2,2),'U':(5,5,5,5,7),
    'V':(5,5,5,5,2),'W':(5,5,7,7,5),'X':(5,5,2,5,5),'Y':(5,5,2,2,2),
    '0':(7,5,5,5,7),'1':(2,6,2,2,7),'3':(6,1,2,1,6),'6':(3,4,7,5,7),
    '8':(7,5,7,5,7),'9':(7,5,7,1,6),' ': (0,)*5}


def legend(a,text,centre,size,normal=2,side=1,mat='leoPale'):
    p=list(centre)
    horizontal=2 if normal==0 else 0
    vertical=2 if normal==1 else 1
    for j,letter in enumerate(text):
        for i,bits in enumerate(LETTERS[letter]):
            n=0
            while n<3:
                if not bits & (4>>n):
                    n+=1
                    continue
                start=n
                while n<3 and bits & (4>>n):n+=1
                u=(j-(len(text)-1)/2)*4+(n+start-3)/2
                p[horizontal]=centre[horizontal]+u*size*side
                p[vertical]=centre[vertical]+(2-i)*size
                # Flat letter strokes point into the room.
                vertices,faces=a.groups[mat]
                idx=len(vertices)
                for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1)):
                    q=p.copy()
                    q[horizontal]+=dx*(n-start)*size*.49
                    q[vertical]+=dy*size*.5
                    vertices.append(q)
                if normal==0 and side<0:
                    faces.extend(((idx,idx+2,idx+1),(idx,idx+3,idx+2)))
                else:faces.extend(((idx,idx+1,idx+2),(idx,idx+2,idx+3)))


def fascia(a,k,f,z):
    p={
        'aw109':(-.116,.886),'aw119':(-.224,.803),'heli':(-.026,.79),
        'aw169':(-.196,.773),'aw189':(.004,.915),'aw09':(0,.812)}[k]
    code=f.deck.split()[0].upper()
    plate(a,'leoCarbon',(*p,z+.003),(.086,.023,.006),.004)
    legend(a,code,(*p,z+.0065),.0028)
    if k=='aw09':return
    # Sloping lower panel in front of the radio stack, with circuit
    # protectors, inset annunciators and control heads below the main screen.
    count={'heli':13,'aw109':7,'aw119':4,'aw169':11,'aw189':15}[k]
    low={'heli':.421,'aw109':.389,'aw119':.38,'aw169':.432,'aw189':.411}[k]
    step=.025 if k!='aw109' else .023
    u0=-.029 if k=='aw119' else 0
    plate(a,'leoCarbon',(u0,low,z+.022),(count*step+.016,.055,.026),.009)
    for i in range(count):
        u=u0+step*(i-(count-1)*.5)
        a.pin('leoLead',u,low-.005,z+.034,.009,.007)
        a.pin('leoCarbon',u,low-.005,z+.041,.007,.009)
        a.box('leoWarm' if i%5 else 'leoSignal',(u,low+.013,z+.036),(.012,.003,.003))
    if k in ('heli','aw169','aw189'):
        # Brake/gear area, mechanical lever with tyre-shaped grip.
        x=f.console*.5+.009
        plate(a,'leoSlate',(x,.451,z+.02),(.069,.119,.059),.012)
        plate(a,'leoCarbon',(x,.448,z+.051),(.024,.067,.005),.009)
        legend(a,'GEAR',(x,.496,z+.051),.0022)
        a.line('chrome',.006,(x,.433,z+.05),(x,.42,z+.095))
        a.pin('leoCarbon',x-.018,.42,z+.097,.018,.036,0)
        a.pin('leoPewter',x-.019,.42,z+.097,.009,.038,0)
        for j in range(3):a.pin('leoJade',x+.024,.434+j*.016,z+.052,.004,.004)
    for s in SIDES:
        if k in ('aw109','aw119'):continue
        x=s*(.555 if k=='aw169' else .641)
        for j in range(4):
            a.box('leoCarbon',(x,.552+j*.012,z+.008),(.083,.006,.014))


def panel(o,k,f):
    a=Parts()
    light=k in ('aw109','aw119','aw09')
    # Contour stations from centre to the outer knee cut-out. Narrow bridge
    # on the AW09. AW189 has a distinct double-height central eyebrow.
    edges={
        'heli':[(0,.46,.991),(.238,.46,.991),(.451,.504,.955),(.69,.504,.941),(.758,.536,.908),(.787,.599,.836)],
        'aw109':[(0,.459,.943),(.428,.459,.943),(.529,.515,.91),(.586,.558,.864),(.61,.642,.792)],
        'aw119':[(0,.438,.887),(.259,.438,.887),(.433,.483,.862),(.507,.536,.794),(.541,.613,.747)],
        'aw169':[(0,.491,.945),(.219,.491,.945),(.482,.51,.916),(.586,.529,.886),(.607,.589,.827)],
        'aw189':[(0,.499,1.027),(.206,.499,1.027),(.328,.499,.967),(.658,.499,.959),(.744,.518,.926),(.791,.589,.838)],
        'aw09':[(0,.539,.84),(.251,.539,.84),(.293,.558,.812),(.301,.599,.772)]}[k]
    z={'heli':-.545,'aw109':-.531,'aw119':-.547,'aw169':-.565,'aw189':-.582,'aw09':-.499}[k]
    y={'heli':.715,'aw109':.699,'aw119':.679,'aw169':.695,'aw189':.71,'aw09':.693}[k]
    off=.105 if k=='aw119' else 0
    profile=[(-x,b,h) for x,b,h in edges[:0:-1]]+edges
    a.loft('leoSlate', [[(off+x,v,z-d) for v,d in
            ((b+.023,.196 if not light else .133),(h-.044,.155),(h,.034),(h,0),(b,0))]
            for x,b,h in profile])
    a.loft('leoCarbon',[[(x+off,h+v,z+d) for v,d in
           ((-.042,-.179),(.004,-.042),(.015,.048),(.008,.068),(-.004,.065),(-.017,.01))]
           for x,b,h in profile])
    for s in SIDES:
        x=off+s*edges[-1][0]
        a.line('leoCarbon',.02,*[(off+s*p,h,z+.051) for p,_,h in edges[-4:]],
               (x,y,z+.039),(x,y-.072,z+.026))
        for j in range(3):
            a.box('leoSteel',(off+s*(edges[1][0]*.58+.019*j),edges[0][2]-.06,z+.005),(.012,.013,.012))
    if k=='heli':
        for s in SIDES:
            glass(o,a,'pfd',.592*s,y,z+.03,.166,.23)
            glass(o,a,'eng' if s<0 else 'nav',.366*s,y,z+.03,.166,.23)
            clock(a,s*.226,.873,z,.032,theta=s*1.9)
            keyset(a,s*.177,.68,z,4,4,.023,.024,False)
            knob(a,s*.734,.682,z,.019)
        plate(a,'leoCarbon',(0,.666,z+.006),(.141,.174,.012))
        a.box('leoLiner',(0,.669,z+.014),(.114,.142,.004))
        for j in range(7):
            a.box('leoSlate',(-.007,.712-j*.014,z+.017),(.077-(j%3)*.009,.003,.001))
        glass(o,a,'standby',.119,.883,z+.03,.081,.068)
        keyset(a,-.063,.882,z,6,2,.024,.024,False,'leoJade')
        # Checklist spring clip, hinge barrel and the shallow strip of
        # keyed controls between the two left and right display pairs.
        plate(a,'leoSteel',(0,.742,z+.021),(.108,.024,.009),.005)
        a.pin('leoPewter',-.041,.748,z+.029,.006,.082,0)
        for side in SIDES:
            a.box('leoLead',(side*.032,.735,z+.028),(.009,.026,.006))
            plate(a,'leoCarbon',(side*.17,.803,z+.01),(.097,.06,.017),.007)
            for i in range(5):
                a.box('leoPewter',(side*.17,.783+i*.01,z+.021),(.076,.003,.005))
            knob(a,side*.734,.751,z,.018)
    elif k=='aw109':
        for x,kind in ((-.329,'pfd'),(.063,'eng'),(.282,'pfd')):
            glass(o,a,kind,x,y,z+.029,.152,.218)
        glass(o,a,'standby',-.112,.684,z+.028,.073,.068)
        clock(a,-.211,.685,z,.026,'leoMarine')
        keyset(a,-.124,.789,z,3,3,.026,.024,False)
        keyset(a,0,.503,z,12,2,.023,.023,False,'leoIce')
        # Two rows of tactile toggles stand proud of the radio shelves.
        for side in SIDES:
            plate(a,'leoCarbon',(side*.234,.524,z+.018),(.158,.067,.045),.008)
            for j in range(6):
                u=side*.234+.023*(j-2.5)
                a.pin('leoLead',u,.513,z+.038,.009,.012)
                a.rod('leoPewter',(u,.513,z+.049),(u,.526,z+.068),.004)
                a.box('leoJade' if j==2 else 'leoPale',(u,.546,z+.042),(.012,.005,.004))
        for s in SIDES:
            knob(a,.472*s,.763,z,.018)
            a.box('red',(.47*s,.682,z+.021),(.021,.048,.036))
    elif k=='aw119':
        # Right-biased Garmin installation and small backup attitude unit.
        for x,kind in ((.056,'eng'),(.358,'pfd')):
            glass(o,a,kind,x,y,z+.028,.235,.178)
        glass(o,a,'standby',.004,.505,z+.029,.085,.063)
        for i in range(2):clock(a,-.278+i*.102,.692,z,.039,theta=i*2.09+.77)
        keyset(a,-.212,.582,z,9,2,.021,.022,False)
        keyset(a,.316,.534,z,10,1,.026,.031,False,'leoJade')
        for s in SIDES:knob(a,.193+s*.066,.491,z)
        # G1000H split panel with vertically paired encoders in the spine.
        plate(a,'leoCarbon',(.207,.674,z+.009),(.042,.175,.016),.005)
        for yy in (.614,.671,.731):
            knob(a,.207,yy,z+.017,.014)
            a.box('leoPale',(.207,yy+.019,z+.018),(.019,.002,.002))
        plate(a,'leoCarbon',(.004,.55,z+.01),(.116,.016,.015),.006)
        keyset(a,.005,.551,z+.018,6,1,.016,.011,False,'leoJade')
    elif k=='aw169':
        for i,x in enumerate((-.389,0,.389)):
            glass(o,a,('pfd','sys','pfd')[i],x,y,z+.029,.266,.203)
        for s in SIDES:
            plate(a,'leoCarbon',(.193*s,.625,z+.01),(.085,.094,.019))
            knob(a,.193*s,.63,z+.018,.021)
            keyset(a,.193*s,.593,z+.019,3,1,.019,.01,False)
        glass(o,a,'standby',.194,.791,z+.029,.074,.063)
        keyset(a,0,.856,z,7,1,.026,.019,False)
        # Independent right-side tablet bracket.
        a.rod('leoLead',(.564,.666,z-.066),(.687,.666,z-.037),.016)
        glass(o,a,'nav',.716,.655,z+.004,.142,.118)
        for side in SIDES:
            # Clamp feet and articulated wrist behind the outboard tablet.
            a.box('leoSteel',(.716+.068*side,.655,z-.014),(.022,.17,.012))
            for j in SIDES:
                a.box('leoCarbon',(.716+.068*side,.655+.079*j,z+.001),(.027,.013,.035))
            a.rod('leoSteel',(side*.038,.956,z-.101),(side*.066,1.052,z-.173),.009)
            a.pin('leoCarbon',side*.067,1.052,z-.173,.014,.03)
        a.pin('leoSteel',.687,.666,z-.049,.04,.027)
        a.line('leoStrap',.004,(.756,.579,z),(.738,.54,z-.008),
               (.668,.53,z-.033),(.579,.561,z-.058))
    elif k=='aw189':
        for i,x in enumerate((-.54,-.249,.249,.54)):
            glass(o,a,('pfd','eng','sys','pfd')[i],x,y,z+.029,.254,.203)
            keyset(a,x,y+.112,z+.022,9,1,.025,.012,False)
        glass(o,a,'standby',.153,.919,z+.028,.065,.056)
        clock(a,0,.677,z,.032,'leoSteel')
        # Raised central strip with the single clock set into a rectangular
        # flange and the upper data plate between the screen pairs.
        plate(a,'leoSteel',(0,.837,z+.005),(.167,.174,.012),.014)
        plate(a,'leoCarbon',(0,.89,z+.014),(.126,.032,.009),.006)
        a.box('leoLiner',(0,.89,z+.019),(.086,.009,.002))
        for side in SIDES:
            for y0 in (.635,.719,.77,.907):
                a.pin('leoPewter',side*.053,y0,z+.01,.004,.006)
            for i in range(3):
                u=side*(.393+i*.037)
                a.line('leoStrap',.006,(u,.488,z-.053),(u,.397,z-.044),
                       (u*.81,.351,z-.068),(u*.68,.389,z-.086),(u*.68,.476,z-.106))
        for s in SIDES:
            for j in range(2):knob(a,s*.717,.659+.083*j,z,.021)
            # Exposed heat sink stacks and restrained wire loom.
            for j in range(12):
                a.box('leoCarbon',(s*(.424+.011*j),.459,z-.058),(.006,.085,.098))
            a.line('leoOrange',.004,(s*.473,.442,z-.06),(s*.436,.398,z-.071),(s*.213,.406,z-.055))
    else:
        glass(o,a,'eng',-.135,y,z+.028,.213,.156)
        glass(o,a,'pfd',.135,y,z+.028,.213,.156)
        keyset(a,0,.572,z,8,1,.022,.014,False,'leoOrange')
        a.line('leoCarbon',.019,(-.302,.571,z-.043),(-.487,.487,z-.044),(-.668,.472,z-.061))
        # Development cockpit photograph shows a square electronic standby
        # on a shallow, peaked bridge, not a centreline round clock.
        a.loft('leoSteel',[[(x,h,d) for x,h in ((-.184,.82),(.18,.82),(.107,.896),
                                                (.061,.924),(-.066,.924),(-.13,.889))]
                            for d in (z-.091,z+.018)])
        glass(o,a,'standby',.007,.876,z+.042,.063,.052)
        for i,m in enumerate(('leoSignal','leoOrange')):
            a.box(m,(.071+.031*i,.858,z+.024),(.024,.02,.014))
        plate(a,'leoCarbon',(-.192,.865,z-.025),(.082,.053,.063),.008)
        a.pin('leoStorm',-.202,.868,z+.009,.018,.008)
        a.pin('leoPewter',-.169,.868,z+.009,.009,.006)
        a.rod('leoCarbon',(-.169,.888,z-.048),(-.169,.948,z-.057),.003)
    fascia(a,k,f,z)
    o.save(a,'Flight instruments')
    pedestal(o,k,f,z)



def pedestal(o,k,f,z):
    a=Parts()
    w=f.console
    y={'heli':.383,'aw109':.337,'aw119':.313,'aw169':.377,'aw189':.358,'aw09':.292}[k]
    stop={'heli':.384,'aw109':.264,'aw119':.293,'aw169':.195,'aw189':.417,'aw09':.098}[k]
    edge={'heli':.43,'aw109':.294,'aw119':.232,'aw169':.374,'aw189':.502,'aw09':.175}[k]
    a.loft('leoCarbon',[[(u,b+d,v) for u,d in arc(width,hh,.016,4)]
                        for v,width,b,hh in ((z-.15,edge,.26,.52),(z-.01,edge,.26,.52),
                                                (z+.09,w,y/2,y),(stop-.051,w,y/2,y),
                                                (stop,w-.019,y*.46,y*.92))])
    for s in SIDES:
        a.line('leoLead',.007,(s*(w/2-.005),y,z+.092),(s*(w/2-.005),y,stop-.048))
    def tile(x,b,ww,dd):
        plate(a,'leoSteel',(x,y+.004,b),(ww,.01,dd),.008,1)
        for s in SIDES:
            for t in SIDES:
                a.pin('leoPewter',x+s*(ww/2-.007),y+.009,b+t*(dd/2-.007),.0024,.0018,1)
    def screen(x,b,ww,dd,touch=False):
        # Recessed flat displays on a horizontal pedestal, shown in standby.
        plate(a,'leoCarbon',(x,y+.014,b),(ww+.009,.011,dd+.009),.005,1)
        a.box('ink',(x,y+.02,b),(ww,.003,dd))
        if touch:
            for i in range(3):
                for j in range(3):
                    u=x+(i-1)*ww*.318
                    v=b+(j-1)*dd*.317
                    a.box('leoSurf' if i!=j else 'leoSteel',(u,y+.022,v),(ww*.287,.001,dd*.287))
                    a.box('leoIce',(u,y+.023,v),(ww*.161,.001,.002))
        else:
            for i in range(5):
                for s in SIDES:
                    a.box('leoJade' if i!=2 else 'leoWarm',(x+s*ww*.247,y+.022,b+dd*.151*(i-2)),
                          (ww*(.16+.06*((i+s)%4)),.001,.002))
    def fms(x,b,ww):
        tile(x,b,ww,.224)
        screen(x,b-.054,ww*.71,.078)
        for s in SIDES:keyset(a,x+s*ww*.43,y+.01,b-.054,1,5,.01,.015)
        keyset(a,x,y+.01,b+.046,7,6,ww/8,.017)
    def bank(x,b,n=4,ww=.117):
        tile(x,b,ww,.086)
        for i in range(n):
            u=x+ww*.864*((i+.5)/n-.5)
            knob(a,u,y+.01,b+.011,.008,True)
            a.box('leoWarm',(u,y+.011,b-.019),(.011,.002,.002))
    if k=='heli':
        for s in SIDES:
            fms(.126*s,-.312,.116)
            bank(.125*s,-.148)
            tile(s*.124,.071,.116,.332)
            keyset(a,.124*s,y+.01,.174,5,5,.019,.02)
            for j in range(3):knob(a,s*.124,y+.01,-.049+.054*j,.021,True)
        tile(0,-.23,.119,.384)
        keyset(a,0,y+.01,-.261,6,8,.017,.021)
        bank(0,.011)
        tile(0,.154,.12,.182)
        screen(0,.154,.099,.095,True)
    elif k=='aw109':
        tile(0,-.346,.163,.149)
        keyset(a,0,y+.011,-.358,6,4,.023,.024)
        for j in range(3):bank(0,-.209+j*.094,5,.161)
        tile(0,.116,.164,.165)
        for s in SIDES:
            a.box('leoCarbon',(s*.039,y+.012,.112),(.041,.008,.115))
            a.line('chrome',.006,(s*.039,y+.01,.119),(s*.039,y+.041,.08))
            plate(a,'red',(s*.039,y+.05,.072),(.035,.023,.03),.009)
    elif k=='aw119':
        fms(0,-.322,.169)
        bank(0,-.158,3,.166)
        tile(0,-.013,.163,.185)
        for j in range(2):
            screen(0,-.063+.078*j,.09,.046)
            for s in SIDES:knob(a,s*.066,y+.011,-.063+.078*j,.013,True)
        tile(0,.155,.162,.13)
        keyset(a,0,y+.01,.156,5,3,.026,.028)
    elif k=='aw169':
        for s in SIDES:
            tile(s*.082,-.35,.156,.199)
            screen(s*.082,-.35,.137,.148,True)
            bank(s*.08,-.194,4,.151)
            tile(s*.086,.003,.132,.268)
            keyset(a,s*.087,y+.01,-.027,4,5,.025,.023)
            knob(a,s*.082,y+.01,.079,.027,True)
        a.line('leoCarbon',.009,(0,y,-.114),(0,y+.045,-.089),(0,y+.045,.087),(0,y,.139))
    elif k=='aw189':
        for s in SIDES:
            fms(.137*s,-.359,.126)
            bank(.137*s,-.196,4,.122)
            bank(.137*s,-.099,3,.122)
            tile(.137*s,.066,.126,.223)
            tile(.137*s,.264,.126,.151)
            keyset(a,.137*s,y+.01,.261,5,4,.021,.024)
        tile(0,-.281,.132,.386)
        for j in range(3):
            keyset(a,0,y+.011,-.268+.052*j,5,1,.021,.031)
        for s in SIDES:
            knob(a,s*.031,y+.01,-.408,.019,True)
            knob(a,s*.031,y+.01,-.333,.014,True)
        tile(0,.129,.131,.411)
        for j in range(3):bank(0,.068+.1*j,3,.129)
    else:
        tile(0,-.303,.137,.171)
        screen(0,-.309,.107,.133,True)
        tile(0,-.161,.134,.097)
        keyset(a,0,y+.01,-.161,4,3,.023,.021)
        bank(0,-.051,3,.131)
        # The flight-test fit has a yellow-bezel unit and a separate
        # pushbutton unit below the radios. The sole standby is up on the brow.
        plate(a,'leoSteel',(0,.443,z+.006),(.187,.135,.044),.009)
        plate(a,'leoSignal',(-.043,.447,z+.032),(.096,.089,.017),.006)
        a.box('ink',(-.043,.453,z+.041),(.082,.061,.004))
        for i in range(5):
            a.box('leoCarbon',(-.071+i*.014,.413,z+.042),(.009,.006,.003))
        plate(a,'leoCarbon',(.05,.444,z+.031),(.073,.109,.017),.005)
        a.box('leoSurf',(.05,.477,z+.041),(.061,.023,.004))
        keyset(a,.05,.428,z+.04,3,4,.018,.015,False,'leoJade')
    o.save(a,'Pedestal')


def overhead(o,k,f):
    a=Parts()
    width,fore,rear,banks,cols={
        'heli':(.422,-.546,.276,5,5),'aw109':(.301,-.446,.162,3,4),
        'aw119':(.311,-.513,.078,4,4),'aw169':(.415,-.437,.231,4,5),
        'aw189':(.456,-.533,.359,6,6),'aw09':(.332,-.438,.083,3,4)}[k]
    y=f.roof-.128
    plate(a,'leoCarbon',(0,y+.062,(fore+rear)/2),(width,.124,rear-fore),.039,1)
    dz=(rear-fore-.032)/banks
    for s in SIDES:
        for i in range(banks):
            z=fore+.016+dz*(i+.5)
            plate(a,'leoSlate',(s*width*.241,y-.005,z),(width*.462,.011,dz-.006),.007,1)
            dx=width*.426/cols
            for j in range(cols):
                p=s*(.026+(j+.21)*dx)
                a.box('leoPale',(p,y-.012,z-.039),(.018,.002,.002))
                if i==0 and j==1:
                    legend(a,'MFD' if s<0 else 'LTS',(p,y-.013,z+.036),.002,1)
                    # Rocker clears the bottom of its two stationary cheeks.
                    for sign in SIDES:
                        a.box('leoLead',(p+.014*sign,y-.02,z),(.004,.018,.037))
                    b=Parts()
                    plate(b,'leoOrange' if s<0 else 'leoWarm',(p,y-.026,z),(.018,.012,.035),.005,0)
                    b.box('leoCarbon',(p,y-.032,z+.008),(.012,.002,.004))
                    o.joint(b,'MFD bus' if s<0 else 'Cabin light rocker',
                            'display' if s<0 else 'light',(p,y-.026,z),X,.39)
                elif (i==1 and j in (0,1)) and (s==1 or k not in ('aw119','aw09')):
                    plate(a,'red',(p,y-.026,z),(.025,.033,.054),.007,0)
                    a.box('leoPale',(p,y-.043,z-.014),(.018,.002,.004))
                elif (i+j)%4==0:
                    a.pin('leoLead',p,y-.01,z,.013,-.022,1)
                    a.box('leoWarm',(p,y-.033,z+.006),(.003,.002,.011))
                else:
                    a.pin('leoCarbon',p,y-.011,z,.011,-.005,1)
                    a.rod('chrome',(p,y-.016,z),(p,y-.037,z+.007),.004,7)
                    a.box('leoJade' if j%2 else 'leoSignal',(p,y-.013,z+.035),(.014,.002,.005))
    o.save(a,'Overhead switchboard')


def cyclic_grip(b,k,s,x,z,q,t):
    # Keep the floor bearing and hand station fixed. The lower tube runs
    # inboard of the pilot's knee before returning to the palm.
    def shaft(points):
        b.loft('leoCarbon', [[(x-s*u+r*cos(i*tau/16),h,d+r*sin(i*tau/16))
                              for i in range(16)] for u,h,d,r in points])
    base=(0,.155,z,.017)
    if k=='aw09':
        shaft([base,(0,.294,z,.017),(0,.373,q-.02,.017),(0,t-.109,q,.017)])
    elif k in ('aw109','aw119'):
        shaft([base,(.034,.244,z,.016),(.054,.316,z+.008,.016),
               (.051,.371,q-.02,.016),(.037,.398,q-.012,.018),(0,t-.133,q,.019)])
        b.pin('leoPewter',x,t-.137,q,.021,.017,1)
        b.pin('leoSteel',x,t-.137,q,.022,.004,1)
    else:
        elbow=.077 if k=='aw189' else .052
        shaft([base,(elbow*.77,.254,z,.017),(elbow,.353,q-.034,.018),
               (elbow,.412,q-.018,.018),(elbow*.84,.452,q,.018)])
        b.line('leoCarbon',.018,(x-s*elbow,.414,q-.018),(x-s*elbow*.82,.45,q),
               (x-s*elbow*.52,.465,q),(x,.465,q),(x,t-.118,q))
        b.pin('leoSteel',x-s*elbow*.42,.465,q,.02,.008*s,0)
    # Sculpted waist and thumb shelf, ending in the appropriate control head.
    palm=[(-.143,0,.021),(-.129,.002,.023),(-.094,.009,.019),
          (-.073,.008,.021),(-.046,0,.024),(-.019,-.005,.021)]
    if k=='aw09':
        palm=[(-.143,0,.017),(-.111,.004,.019),(-.08,.003,.016),(-.019,0,.018)]
    shaft([(0,t+h,q+d,r) for h,d,r in palm])
    def key(dx,dy,r,mat='leoCarbon',depth=.029):
        b.pin('leoSteel',x+dx,t+dy,q+depth-.004,r+.003,.006)
        b.pin(mat,x+dx,t+dy,q+depth+.002,r,.008)
    if k=='aw189':
        # AAIB G-MCGT, fig B-2: scalloped lower edge and separated trim hats.
        for dx,dy,r in ((-.023,.002,.025),(.021,.003,.026),(-.036,-.014,.014)):
            b.rod('leoCarbon',(x+dx,t+dy,q-.024),(x+dx,t+dy,q+.029),r,20)
        plate(b,'leoCarbon',(x,t+.014,q),(.067,.038,.055),.017)
        key(-.021,.004,.011)
        key(.022,.003,.011,'leoPewter')
        key(-.036,-.014,.006,'leoLead')
        plate(b,'leoLead',(x,t+.022,q+.031),(.016,.009,.011),.003)
    elif k=='heli':
        b.loft('leoCarbon',[[(x+u,t+v,q+d) for u,v in
                ((-.045,-.015),(-.035,-.029),(.037,-.029),(.049,-.012),
                 (.031,.011),(.006,.029),(-.035,.028),(-.048,.015))] for d in (-.023,.03)])
        plate(b,'red',(x-.023,t+.006,q+.036),(.019,.028,.014),.005)
        key(.005,.006,.009)
        key(-.022,-.015,.005,'leoPewter')
    elif k in ('aw109','aw119'):
        if k=='aw109':
            # Trekker: the flat hood wraps around the edges of a sloping
            # switch plate. A square silver hat sits over the trim wand.
            b.loft('leoCarbon',[[(x+u,t+v,q+d) for u,v in
                    ((-.05,-.012),(-.035,-.024),(.029,-.024),(.047,-.006),
                     (.049,.013),(.041,.022),(-.041,.022),(-.052,.014))]
                    for d in (-.033,.029)])
            plate(b,'leoSteel',(x+.009,t+.01,q+.033),(.027,.019,.011),.005)
            key(-.009,-.009,.011)
            key(-.021,.012,.005,'red')
            plate(b,'leoPewter',(x+.009,t+.01,q+.04),(.022,.013,.007),.004)
            b.rod('chrome',(x+.019,t-.008,q+.027),(x+.03,t-.014,q+.044),.003)
            b.pin('leoSteel',x+.03,t-.014,q+.041,.004,.007)
            for sign in SIDES:
                b.pin('leoPewter',x+sign*.038,t+.012,q+.028,.002,.004)
        else:
            # Kx option shown by Leonardo: projecting outer paddles under
            # separate rounded guards and a light identification band.
            plate(b,'leoCarbon',(x,t,q),(.093,.047,.057),.013)
            b.pin('leoPale',x,t-.134,q,.0235,.021,1)
            for i in range(3):
                b.box('leoSteel',(x,t-.129+i*.005,q+.0236),(.021,.0016,.0014))
            for sign in SIDES:
                u=x+sign*.038
                b.pin('leoSteel',u,t,q-.024,.018,.055)
                b.pin('leoCarbon',u,t,q+.031,.016,.004)
                plate(b,'red',(u,t,q+.04),(.017,.027,.015),.006)
                b.box('leoWarm',(u,t+.003,q+.048),(.01,.003,.002))
            key(-.009,-.009,.011)
            key(.012,.007,.007,'leoLead')
    elif k=='aw169':
        plate(b,'leoCarbon',(x,t,q),(.067,.059,.058),.023)
        b.pin('leoSteel',x,t+.019,q,.023,.016,1)
        b.pin('leoCarbon',x,t+.035,q,.02,.002,1)
        b.box('leoPewter',(x,t+.037,q),(.003,.002,.036))
        key(-.018,-.008,.01)
    else:
        plate(b,'leoCarbon',(x,t,q),(.061,.055,.061),.016)
        key(-.012,0,.007,'leoLead')
        key(.012,.004,.006,'red')
    if k in ('heli','aw189','aw109','aw119'):
        for h in (-.049,-.071):
            key(-.012,h,.005,'red',.026)


def collective_grip(b,k,u):
    # Axial sections along the lever. No independent throttle motion.
    def sleeve(rows):
        b.loft('leoCarbon',[[(u+shift+r*cos(i*tau/16),.359-d*.33+r*sin(i*tau/16),d)
                              for i in range(16)] for d,shift,r in rows])
    def switch(x,z,mat='red',y=.45):
        plate(b,'leoCarbon',(u+x,y,z),(.016,.008,.023),.004,1)
        plate(b,mat,(u+x,y+.008,z),(.012,.013,.02),.003,1)
    def hat(x,z,y=.45):
        b.pin('leoSteel',u+x,y-.003,z,.011,.008,1)
        b.pin('leoCarbon',u+x,y+.005,z,.008,.007,1)
        b.box('leoPewter',(u+x,y+.012,z),(.003,.002,.011))
    root=[(.208,0,.018),(.069,0,.019)]
    if k=='aw189':
        sleeve(root+[(.008,0,.022),(-.013,0,.026),(-.027,0,.022),
                     (-.079,.004,.019),(-.117,0,.026),(-.15,0,.022)])
        # Two lower lobes under a fan of three guarded switches.
        b.loft('leoCarbon',[[(u+dx,h,d) for dx,d in
                ((-.032,-.196),(0,-.209),(.032,-.196),(.035,-.133),
                 (.024,-.122),(-.026,-.127),(-.035,-.137))] for h in (.393,.45)])
        for j in (-1,0,1):switch(.021*j,-.188+abs(j)*.009)
        hat(-.011,-.148)
        hat(.023,-.137)
        b.pin('leoLead',u,.395,-.144,.01,-.013,1)
        for d in (-.038,-.059):b.pin('leoLead',u+.015,.359-d*.33,d,.006,.013,0)
    elif k=='heli':
        sleeve(root+[(.014,0,.023),(-.05,-.003,.021),(-.105,-.009,.023),(-.14,-.011,.024)])
        plate(b,'leoCarbon',(u,.422,-.162),(.071,.056,.096),.012,1)
        for sign in SIDES:
            switch(.023*sign,-.187)
            switch(.007*sign,-.134)
            b.pin('leoLead',u+.006*sign,.449,-.182,.004,.012,1)
        hat(-.014,-.16)
        hat(.018,-.156)
    elif k=='aw109':
        sleeve(root+[(.012,0,.023),(-.063,0,.023),(-.1,.008,.021),(-.14,.013,.022)])
        plate(b,'leoCarbon',(u,.417,-.164),(.069,.058,.092),.018,1)
        plate(b,'leoSteel',(u-.026,.448,-.165),(.016,.025,.081),.007,1)
        for j in range(3):switch(-.009+j*.016,-.191+j*.005,y=.446)
        for j in range(2):switch(.002+j*.016,-.161,y=.446)
        hat(-.005,-.134,.446)
    elif k=='aw119':
        sleeve(root+[(.021,0,.019),(.01,0,.025),(-.105,0,.025),(-.121,0,.019),(-.149,0,.017)])
        for d in (.009,-.103):
            b.rod('leoSteel',(u,.359-.33*d,d),(u,.361-.33*d,d-.006),.026,16)
        plate(b,'leoSteel',(u,.421,-.165),(.07,.05,.082),.011,1)
        for sign in SIDES:switch(.016*sign,-.187,'leoCarbon',.446)
        hat(-.006,-.157,.446)
        b.pin('red',u+.022,.446,-.143,.008,.009,1)
    elif k=='aw169':
        # G-UNIB Fig 9: sleeve collar and skewed head. Omit hoist options.
        sleeve(root+[(.014,0,.019),(.009,0,.024),(-.008,0,.024),
                     (-.012,0,.021),(-.111,0,.021),(-.14,0,.019)])
        b.loft('leoCarbon',[[(u+x,h,d) for x,d in
                  ((-.031,-.202),(.03,-.19),(.035,-.126),(-.033,-.139))]
                            for h in (.394,.45)])
        for j in (0,1):switch(-.015+.023*j,-.184+.005*j)
        hat(-.009,-.153)
        hat(.021,-.144)
    else:
        # AW09 flight report describes one guarded engine selector.
        sleeve(root+[(.008,0,.019),(-.012,0,.023),(-.089,0,.021),(-.139,0,.019)])
        plate(b,'leoCarbon',(u,.41,-.152),(.05,.047,.068),.018,1)
        switch(0,-.162,'leoLead',.434)
        for sign in SIDES:
            plate(b,'leoSteel',(u+.01*sign,.442,-.162),(.004,.017,.03),.003,0)
        b.pin('leoPewter',u-.013,.45,-.176,.003,.026,0)


def levers(o,k,f):
    a=Parts()
    lite=k in ('aw109','aw119','aw09')
    for s in SIDES:
        x=s*f.pilot
        side='right' if s>0 else 'left'
        # Corrugated gaiter moves with the cranked cyclic. A narrow free gap
        # above a fixed centre bearing avoids intersection under compound tilt.
        z=-.255 if lite else -.272
        y=.071
        a.pin('leoLead',x,.012,z,.079,.029,1)
        a.pin('leoCarbon',x,.041,z,.052,.016,1)
        b=Parts()
        b.loft('leoCarbon',[[(x+r*cos(i*tau/16),y+t,z+r*sin(i*tau/16)) for i in range(16)]
                             for t,r in ((0,.058),(.011,.064),(.02,.05),(.03,.058),(.04,.042),(.052,.05),
                                         (.065,.032),(.076,.038),(.087,.021))])
        lean=.058 if lite else .086
        q=z+lean
        t=.566 if lite else .631
        cyclic_grip(b,k,s,x,z,q,t)
        o.joint(b,'Cyclic '+side,'ailerons',(x,y,z),Z,-.137 if lite else -.158)
        o.rig[-1]['pitch']=.129 if lite else .144
        # Both pilots use a left-hand collective. Preserve the outboard gap
        # on the port side and the centre-console clearance on starboard.
        u=x-(.239 if lite and s<0 else .249 if lite else .264)
        pv=(u,.268,.263)
        a.pin('leoSteel',u-.027,.268,.263,.053,.054,0)
        a.box('leoSteel',(u,.139,.264),(.047,.249,.083))
        b=Parts()
        collective_grip(b,k,u)
        o.joint(b,'Collective '+side,'collective',pv,X,.352)
        for sign in SIDES:
            p=x+(.101 if lite else .114)*sign-s*(.025 if lite else 0)
            toe=-.55 if k=='aw09' else -.604 if lite else -.684
            if k in ('aw109','aw119'):
                # Two centre uprights and outward horizontal bars. Both
                # product photos show open space below the pedal tubes.
                p-=sign*.048
            a.box('leoSteel',(p,.033,toe-.001),(.048,.024,.273))
            a.box('leoCarbon',(p,.046,toe-.001),(.026,.003,.236))
            b=Parts()
            plate(b,'leoLead',(p,.061,toe),(.053,.015,.089),.007,1)
            if k in ('aw109','aw119'):
                trek=k=='aw109'
                b.line('leoSteel',.011,(p,.064,toe+.012),(p,.107,toe+.023),
                       (p,.198,toe-.006))
                b.pin('leoCarbon',p-sign*.012,.198,toe-.006,.017,.129*sign,0)
                b.pin('leoLead',p-sign*.014,.198,toe-.006,.019,.024*sign,0)
                b.pin('leoPewter',p+sign*.117,.198,toe-.006,.016,.005*sign,0)
                b.pin('leoPewter',p,.078,toe+.02,.012,.018)
                if trek:
                    b.pin('leoSteel',p,.138,toe+.005,.01,.083*sign,0)
                    for h in range(4):
                        b.pin('leoCarbon',p+sign*(.052+h*.008),.138,toe+.005,.014,.004*sign,0)
                else:
                    b.pin('leoCarbon',p,.129,toe+.012,.014,.088*sign,0)
                    b.pin('leoPewter',p+sign*.052,.129,toe+.012,.015,.012*sign,0)
                    b.rod('leoSteel',(p+sign*.087,.129,toe+.012),(p+sign*.102,.083,toe-.008),.006)
            else:
                for j in SIDES:
                    b.line('leoSteel',.009,(p+j*.019,.067,toe+.006),(p+j*.045,.137,toe+.041),
                           (p+j*.047,.207,toe-.002))
                b.pin('leoPewter',p-.063,.207,toe-.002,.014,.126,0)
                plate(b,'leoCarbon',(p,.189,toe+.018),(.119,.074,.023),.011)
                for i in range(4):
                    b.box('leoLead',(p,.163+i*.017,toe+.031),(.103,.005,.006))
            o.joint(b,'Pedal '+side+(' outer' if sign==s else ' inner'),'yaw',
                    (p,.062,toe),X,0,(0,0,-sign*.058))
    o.save(a,'Control bearings')



def chair(a,k,f,x,z,w,face=1,pilot=False):
    """Seat local +d is towards the back. The webbing follows the cushion
    profile, passes over the upper guides and returns to the inertia reels.
    """
    wide=k in ('aw189','heli','aw169')
    utility=k in ('aw189','aw169') and not pilot
    club=k=='aw119' and not pilot
    race=k=='aw09'
    low=k=='aw109' and not pilot
    offshore=k=='heli' and not pilot
    cloth,insert,belt=f.cushion,f.insert,f.belt
    if pilot and not race:
        cloth='leoSlate'
        insert={'aw109':'leoOcean','aw119':'leoSaddle','aw169':'leoSteel',
                'aw189':'leoLead','heli':'leoWool'}[k]
        belt='leoStrap'
    floor=.328 if pilot else .307 if low else .322
    height=1.04 if pilot else .964 if not utility else .904
    if race:height=1.103
    def p(dx,h,d):return (x+dx,h,z+d*face)
    # Track shoes, crash rails, base and seat pan.
    for s in SIDES:
        u=w*.315*s
        if pilot:
            plate(a,'leoLead',p(u,.021,0),(.037,.036,.565),.009,1)
            for i in range(5):
                a.pin('leoCarbon',*p(u,.037,-.258+i*.024),.005,.004,1)
            plate(a,'leoCarbon',p(u,.062,.051),(.052,.047,.337),.016,1)
            a.line('leoPewter',.012,p(u,.081,-.091),p(u,floor-.026,.119))
            a.line('leoSteel',.014,p(u,.081,.164),p(u,floor-.031,-.131))
            a.pin('leoLead',*p(u-.025,.182,.031),.029,.05,0)
            # Tilt trunnions and side pull levers.
            a.pin('leoPewter',*p(s*(w/2-.047),.367,.154),.032,s*.049,0)
            a.line('leoLead',.009,p(s*w/2,.365,.154),p(s*w/2,.34,.075),p(s*w/2,.34,-.009))
            a.rod('leoOrange',p(s*w/2,.34,-.009),p(s*w/2,.34,-.066),.013,8)
        elif utility:
            a.line('leoSteel',.019,p(u,.031,.15),p(u,.205,.155),
                   p(u,floor-.026,-.097),p(u,floor-.026,-.176))
            a.line('leoLead',.016,p(u,.033,-.117),p(u,.094,-.117),p(u,.28,.112))
            plate(a,'leoCarbon',p(u,.033,.009),(.052,.039,.39),.012,1)
            a.pin('leoPewter',*p(u-.017,.227,.132),.028,.034,0)
        elif race:
            a.line('leoPewter',.017,p(u,.041,-.161),p(u,.16,-.087),p(u,floor,.173))
            plate(a,'leoSlate',p(u,.039,0),(.048,.052,.409),.014,1)
            a.line('leoLead',.014,p(u,.041,.153),p(u,floor,-.139))
        elif not club:
            a.line('leoSteel',.016,p(u,.015,-.163),p(u,.197,-.099),p(u,floor,.132))
            a.line('leoLead',.012,p(u,.015,.172),p(u,floor,.041))
            plate(a,'leoLead',p(u,.025,0),(.041,.039,.393),.011,1)
    if pilot:
        # Fore/aft position release, seat-height crank and cable loops.
        for j in range(3):
            a.line('leoCarbon',.005,p(-.066+.024*j,.064,.15),p(-.066+.024*j,.141,.18),
                   p(-.018+.024*j,.169,.161),p(-.018+.024*j,.3,.117))
        a.line('leoPewter',.007,p(-.111,.281,-.185),p(-.11,.26,-.226),p(.11,.26,-.226),p(.111,.281,-.185))
        a.rod('leoCarbon',p(-.071,.26,-.226),p(.071,.26,-.226),.013)
    plate(a,'leoCarbon' if not club else 'leoSaddle',p(0,floor-.029,0),(w,.052,.405),.042,1,4)
    # A rolled waterfall edge, raised thigh bolsters and inset centre panel.
    a.loft(cloth,[[p(u,floor+y,d+v) for u,v in arc(ww,dd,r,4)]
                  for y,ww,dd,r,d in ((-.006,w-.024,.39,.046,.002),(.012,w,.434,.043,-.012),
                                      (.061,w,.43,.043,-.016),(.085,w-.024,.404,.04,-.012))])
    plate(a,insert,p(0,floor+.086,-.029),(w*.748,.019,.343),.05,1,4)
    # Lumbar taper and independent shoulder wings. The hard back extends past
    # the inner cushion. The cabin behind the crew sees the actual seat backs.
    sections=[(.357,.183,.83),(.483,.182,1),(.62,.204,.94),
              (.769,.223,1),(.871,.236,.978),(height,.246,.821)]
    if race:sections[-1:]=[(.988,.25,.717),(height,.26,.581)]
    if club:sections[-1]=(.987,.24,.972)
    for mat,d,thick,ratio in (('leoSteel' if not club else 'leoSaddle',.035,.059,1),
                              (cloth,-.003,.092,.973),(insert,-.041,.043,.735)):
        a.loft(mat,[[p(u,y,v+mid+d) for u,v in arc(w*ratio*mult,thick,.03,3)]
                    for y,mid,mult in sections])
    # Piping at the front waterfall edge and around the bolster seams.
    piping='leoSaddle' if club else 'leoSky' if k in ('aw109','aw189') else 'leoLead'
    for side in SIDES:
        a.line(piping,.0026,*[p(side*w*mult*.361,y,mid-.054) for y,mid,mult in sections])
    a.line(piping,.0025,p(-w*.39,floor+.064,-.228),p(w*.39,floor+.064,-.228))
    if offshore:
        # IOGP cabin in the Energy Services brochure has an open trapezoidal
        # extension, dark surround and an independent blue lumbar insert.
        plate(a,'leoMarine',p(0,.681,.133),(.282,.447,.038),.045)
        plate(a,'leoSurf',p(0,.678,.108),(.215,.347,.032),.039)
        a.line('leoCarbon',.018,p(-.126,.904,.251),p(-.104,1.174,.255),
               p(-.079,1.208,.255),p(.079,1.208,.255),p(.104,1.174,.255),p(.126,.904,.251))
        a.rod('leoSteel',p(-.112,1.091,.255),p(.112,1.091,.255),.013)
        for j in SIDES:
            a.line('leoPewter',.012,p(.158*j,.054,.09),p(.158*j,.24,-.123),
                   p(.158*j,.297,-.123))
    elif utility:
        top=1.211 if k=='aw169' else 1.268
        if k=='aw189':
            # Strap rollers under the high crossbar and four exposed
            # catches at the seat-pan mounting shoes.
            for s in SIDES:
                a.pin('leoLead',*p(s*.109-.017,1.077,.277),.026,.034,0)
                a.pin('leoOrange',*p(s*.109-.009,1.077,.277),.027,.018,0)
                for d in (-.141,.137):
                    plate(a,'leoSteel',p(s*w*.328,.061,d),(.064,.044,.073),.009)
                    a.pin('leoPewter',*p(s*w*.328,.084,d),.013,.01,1)
        else:
            # Paired lower tubes form a separate suspension brace on AW169.
            for j in SIDES:
                a.line('leoLead',.013,p(j*.127,.105,.12),p(j*.061,.187,.061),
                       p(j*.129,.282,-.091))
                plate(a,'leoWool',p(j*.132,.613,.138),(.063,.368,.087),.023)
            a.pin('leoPewter',*p(-.134,.184,.054),.014,.268,0)
        a.line('leoCarbon',.015,p(-.131,.854,.257),p(-.119,top-.04,.278),p(-.093,top,.278),
               p(.093,top,.278),p(.119,top-.04,.278),p(.131,.854,.257))
        for y in (.983,top-.105):a.line('leoSteel',.013,p(-.123,y,.27),p(.123,y,.27))
    elif race:
        # Upholstered shoulders and a through hand slot. Four edges follow
        # the seat rake, leaving the upper aperture open from either side.
        for j in SIDES:
            a.loft(cloth,[[p(j*u,yy,v+dep) for u,v in
                   ((.035,-.052),(span,-.039),(span,.042),(.035,.05))]
                   for yy,span,dep in ((1.069,.112,.26),(1.155,.093,.27),(1.194,.068,.278))])
            plate(a,'leoCarbon',p(j*.084,1.012,.185),(.064,.033,.018),.007)
        plate(a,cloth,p(0,1.198,.277),(.147,.044,.096),.019,2,5)
    elif club:
        plate(a,insert,p(0,1.041,.222),(w*.789,.147,.128),.046,2,5)
        for j in SIDES:
            u=j*w*.409
            a.loft('leoCream',[[p(u+xv,yy,dd+v) for xv,v in arc(.069,t,.027,4)]
                      for yy,dd,t in ((.414,.132,.134),(.566,.128,.159),
                                      (.716,.161,.129),(.836,.189,.079))])
            a.line('leoFlax',.002,p(u,.447,.065),p(u,.566,.048),p(u,.715,.094),p(u,.834,.149))
        for j in range(5):
            a.line('leoFlax',.002,p(0,.474+j*.098,.107+j*.011),
                   p(.129,.474+j*.098,.107+j*.011))
            a.line('leoFlax',.002,p(0,.474+j*.098,.107+j*.011),
                   p(-.129,.474+j*.098,.107+j*.011))
    else:
        for s in SIDES:
            a.pin('leoPewter',*p(s*.068,height-.04,.239),.009,.135,1)
        plate(a,cloth,p(0,height+.081,.222),(w*.674,.15,.129),.047,2,4)
        plate(a,insert,p(0,height+.084,.16),(w*.532,.115,.024),.037,2,4)
    if low:
        for i in SIDES:
            a.line('leoSky',.003,p(i*.118,.455,.107),p(i*.119,.695,.142),
                   p(i*.074,.814,.158),p(0,.888,.169))
            a.pin('chrome',*p(i*.081,.954,.162),.016,-face*.011)
        for y0,d in ((.587,.132),(.757,.155)):
            a.rod('leoSky',p(-.122,y0,d),p(.122,y0,d),.002)
    # Fabric envelope on the hard shell, welt, snap and a partly visible card.
    plate(a,'leoSteel' if not club else 'leoFlax',p(0,.64,.29),(w*.747,.266,.047),.03)
    plate(a,'leoPale',p(-.021,.776,.289),(w*.49,.091,.009),.009)
    a.box('leoOrange',p(-.021,.799,.296),(w*.409,.008,.004))
    plate(a,cloth,p(0,.661,.317),(w*.716,.223,.021),.018)
    a.rod('leoLead',p(-.336*w,.772,.33),p(.336*w,.772,.33),.006,7)
    a.pin('leoPewter',*p(0,.73,.327),.009,.006*face)
    # Flat ribbons, hip webbing, rotary buckle, upper shoulder guides.
    y0=.552 if not club else .476
    for s in SIDES:
        if not club:
            high=1.011 if race or pilot else .917 if utility else .96
            u=s*w*.244
            plate(a,'leoCarbon',p(u,high-.083,.302),(.077,.121,.058),.015)
            plate(a,'leoPewter',p(u,high,.188),(.067,.025,.038),.008)
            shoulder_webbing(a,belt,[
                p(u,high-.058,.3375),p(u,high+.023,.3205),p(u,high+.032,.1725),
                p(u,high-.014,.1635),p(s*.067,.731,.1255),p(s*.024,y0,.0645)
            ],.036,.007)
            if utility or pilot:
                plate(a,'leoStrap',p(s*.079,.805,.131),(.052,.146,.022),.011)
        a.loft(belt,[[p(u,y+h,d+v) for v,h in ((0,-.019),(0,.019),(.009,.019),(.009,-.019))]
                     for u,y,d in ((s*(w/2-.014),.373,.103),(s*w*.386,.437,.021),
                                   (s*w*.23,.447,.039),(s*.024,y0,.053))])
        plate(a,'leoPewter',p(s*.047,y0-.017,.048),(.043,.034,.014),.005)
    a.pin('leoCarbon',*p(0,y0,.071),.039,-face*.039)
    a.pin('leoPewter',*p(0,y0,.032),.025,-face*.006)
    a.box('leoOrange' if not race else 'leoSignal',p(0,y0,.021),(.044,.012,.009))


def places(o,k,f):
    a=Parts()
    for s in SIDES:chair(a,k,f,s*f.pilot,.202,.384 if f.width<1.8 else .428,pilot=True)
    o.save(a,'Cabin pilot seats')
    # Aft-facing first passenger rows back up to the crew, then forward-
    # facing rows. AW09 leaves its sloping rear hold clear for loading.
    stations,centres,w={
        'heli':((-.358,1.476,2.337),(-.695,-.231,.231,.695),.43),
        'aw109':((-.351,1.726),(-.447,0,.447),.417),
        'aw119':((-.366,1.733),(-.469,0,.469),.459),
        'aw169':((-.369,2.407),(-.673,-.221,.221,.673),.419),
        'aw189':((-.363,1.412,2.273,3.11),(-.873,-.398,.398,.873),.448),
        'aw09':((.873,),(-.586,-.195,.195,.586),.372)}[k]
    for index,pos in enumerate(stations):
        a=Parts()
        face=-1 if pos<0 else 1
        z=B+abs(pos)
        if k=='aw119':
            plate(a,'leoSaddle',(0,.139,z),(1.397,.278,.409),.051,1)
            plate(a,'leoOak',(0,.145,z-face*.205),(1.31,.217,.017),.038)
            for x in centres:
                plate(a,'leoFlax',(x,.15,z-face*.221),(.404,.166,.017),.013)
                plate(a,'chrome',(x,.195,z-face*.231),(.104,.023,.014),.009)
        elif k=='heli':
            for v in (-.113,.125):
                a.line('leoLead',.027,(-.862,.216,z+v),(.862,.216,z+v))
        elif k=='aw109':
            # Common bolster bridges the separate seating positions.
            plate(a,'leoOcean',(0,.31,z-.138*face),(1.303,.103,.132),.044,1,5)
            for side in SIDES:
                plate(a,'leoSurf',(side*.223,.674,z+.199*face),(.066,.537,.094),.026)
                a.rod('leoLead',(side*.574,.232,z-.148),(side*.574,.232,z+.148),.025)
        for x in centres:chair(a,k,f,x,z,w,face)
        o.save(a,'Cabin passenger row '+str(index+1))
    return 2+len(stations)*len(centres)



def doors(o,k,f):
    """Outboard-mounted roller leaves. The carrier translates on a slight
    diagonal because the interior joint API exposes one linear slide only.
    """
    shell=Parts()
    h,w,L=f.height,f.width/2,f.length
    solid,span,tail,sill,top,r=f.bays
    large=w>.9
    high=h-(.088 if large else .093)
    low=.066
    mat=f.trim
    # A flat, recessed doorway with a curved cantrail and kick panel at
    # every station. Door glazing lives on the moving leaf only.
    for s in SIDES:
        def curve(y):
            return w-f.crown*(max(0,(y-high)/(h-high))**1.74
                              +.53*max(0,(low-y)/low)**1.53)
        for bottom,cap in ((0,low),(high,h)):
            shell.loft(mat,[[(s*(curve(y)+d),y,z) for d,z in
                             ((0,B),(.028,B),(.028,B+L),(0,B+L))]
                             for y in (bottom+(cap-bottom)*j/9 for j in range(10))])
        def fixed(u,t,d):
            y=low+(high-low)*t
            return (s*(w+d),y,B+u)
        def post(u,v):
            patch(shell,fixed,(u,v),(0,1),mat,n=2)
        # Fixed front light on the AW189. The Trekker's aft web is solid.
        if k=='aw189':
            aperture(shell,lambda u,t,d:fixed(u*solid,t,d),solid,high-low,.126,mat,.029,.097)
        else:post(0,solid)
        end=solid+span
        if k=='aw109' or k=='aw09':
            post(end,L)
            if k=='aw109':
                plate(shell,'leoLead',(s*(w-.008),.708,B+L-.214),(.013,.328,.208),.026,0)
                for j in range(7):
                    shell.box('leoCarbon',(s*(w-.016),.61+j*.032,B+L-.214),(.009,.009,.16))
        else:
            if k=='aw189':
                v0,v1,start,finish=.245,1.286,end+.035,L-.047
            elif k=='aw119':
                v0,v1,start,finish=.45,1.112,end+.063,end+.353
            elif k=='aw169':
                v0,v1,start,finish=.637,1.107,end+.069,end+.445
            else:
                v0,v1,start,finish=.445,1.186,end+.053,end+.682
            post(end,start)
            post(finish,L)
            patch(shell,fixed,(start,finish),(0,(v0-low)/(high-low)),mat,n=1)
            patch(shell,fixed,(start,finish),((v1-low)/(high-low),1),mat,n=1)
            aperture(shell,lambda u,t,d:(s*(w+d),v0+t*(v1-v0),B+start+u*(finish-start)),
                     finish-start,v1-v0,.097,mat,.028,.023)
        # Continuous seal around the jamb and metal guides outside the liner.
        for y in (low,high):
            shell.box('leoCarbon',(s*(w+.006),y,B+solid+span/2),(.047,.027,span+.042))
            shell.line('leoPewter',.009,(s*(w+.035),y,B+solid),(s*(w+.035),y,B+L))
        for u in (solid,end):
            shell.box('leoSlate',(s*(w+.008),.5*(high+low),B+u),(.047,high-low,.026))
            for y in (.143,high-.094):
                shell.pin('chrome',s*w,y,B+u,.013,-s*.024,0)
        # Integral cabin step stays with the fixed floor.
        shell.line('leoLead',.022,(s*(w-.015),-.027,B+solid+.118),
                   (s*(w+.235),-.187,B+solid+.138),(s*(w+.235),-.187,B+end-.138),
                   (s*(w-.015),-.027,B+end-.118))
        plate(shell,'leoSlate',(s*(w+.222),-.177,B+solid+span*.5),(.134,.028,span-.264),.046,1)
        for j in range(3):
            shell.box('leoSignal',(s*(w+.18+j*.04),-.161,B+solid+span*.5),(.007,.003,span-.321))
        a=Parts()
        start=B+solid-.012
        size=span+.024
        x=s*(w+.063)
        def leaf(u,y,d):
            return (x+s*(d-.008*sin(pi*(y-low)/(high-low))**2),y,start+u)
        def web(u,v,y,t):
            patch(a,leaf,(u,v),(y,t),mat,n=4)
        # Door window cutouts plus perimeter returns. Additional lower
        # opening on the high-visibility Kopter doors.
        web(0,size,top,high+.014)
        if k=='aw09':
            aperture(a,lambda u,v,d:leaf(size*u,low-.014+v*(sill-low+.014),d),
                     size,sill-low+.014,.07,mat,.022,.044)
        else:web(0,size,low-.014,sill)
        n=1 if k in ('aw119','aw09') else 2
        for j in range(n):
            if k=='aw109':
                near=(.063,.838)[j]
                far=(.784,size-.066)[j]
            elif k=='aw119':
                near,far=.086,size-.098
            else:near,far=size*j/n,size*(j+1)/n
            if j==0 and near:web(0,near,sill,top)
            if j and near>prev:web(prev,near,sill,top)
            if j==n-1 and far<size:web(far,size,sill,top)
            prev=far
            aperture(a,lambda u,v,d:leaf(near+(far-near)*u,sill+v*(top-sill),d),
                     far-near,top-sill,r,mat,.026,.052 if large else .038)
            if large:
                p=leaf((near+far)*.5,top-.024,-.004)
                a.box('red',p,(.006,.024,.087))
                legend(a,'EXIT',(p[0]-s*.004,p[1],p[2]),.0036,0,s,'leoWarm')
        for y in (low+.027,high-.033):
            plate(a,'leoPewter',leaf(size/2,y,-.003),(.013,.021,size-.061),.01,0)
            for j in (.115,.862):
                p=leaf(j*size,y,.007)
                a.pin('leoSteel',*p,.019,s*.037,0)
                a.pin('chrome',p[0]+s*.037,p[1],p[2],.011,.006*s,0)
        # Recessed release, hinge pin, pull loop. On the AW09 the handle
        # sits on the mullion between the two lights.
        y=sill-.061 if k!='aw09' else sill
        plate(a,'leoSteel',leaf(.18,y,-.007),(.023,.085,.223),.022,0)
        a.pin('leoPewter',*leaf(.124,y,-.016),.024,-s*.016,0)
        plate(a,'leoOrange',leaf(.185,y,-.034),(.019,.026,.162),.009,0)
        a.line('leoLead',.012,*[leaf(u,y-.013,d) for u,d in
                                  ((.345,-.003),(.383,-.046),(.544,-.046),(.578,-.003))])
        if k in ('aw189','aw169'):
            for u in (.045,size-.045):
                a.line('leoPewter',.009,*[leaf(u,v,d) for v,d in
                              ((.616,.004),(.651,-.01),(.86,-.01),(.895,.004))])
        elif k=='aw119':
            plate(a,'leoOak',leaf(.746,.329,-.005),(.018,.048,.691),.022,0)
            plate(a,'leoSaddle',leaf(.773,.294,-.007),(.023,.022,.607),.009,0)
        elif k=='heli':
            for j in range(2):
                plate(a,'leoSteel',leaf(.455+.842*j,.253,-.004),(.014,.165,.674),.029,0)
                for i in range(4):
                    a.box('leoCarbon',leaf(.455+.842*j,.216+.025*i,-.012),(.003,.007,.537))
        o.joint(a,'Cabin sliding door '+('R' if s>0 else 'L'),'cabin_doors',
                (x,.5*h,start+size*.5),Y,0,(s*.143,0,span-.029))
    o.save(shell,'Cabin side frames and thresholds')


def ceiling(o,k,f):
    a=Parts()
    h,w,L=f.height,f.width*.5,f.length
    end=B+L
    large=w>.9
    mat=f.trim
    # Flared transition from the narrower crew section. The beam is shaped
    # around the passage rather than sealing the two rooms.
    for s in SIDES:
        a.loft(mat,[[(s*x,y,z) for x,z in
                     ((f.foot-.109*(y/h)**4,B-.019),(w+.018,B-.019),
                      (w+.018,B+.018),(f.foot-.109*(y/h)**4,B+.018))]
                    for y in (0,.32,.69,h-.137,h)])
        pole=s*(f.foot-.037)
        a.line('leoPewter',.014,(pole,.518,B+.023),(pole,.553,B+.075),
               (pole,.958,B+.075),(pole,.993,B+.023))
    a.box('leoLead',(0,(h+f.roof)/2-.019,B),(f.foot*2,f.roof-h+.096,.056))
    a.box(mat,(0,h+.023,B+L/2),(2*w,.046,L))
    a.box('leoSteel' if k!='aw119' else 'leoSaddle',(0,-.024,B+L/2),(2*w,.048,L))
    # Floor patterns, sockets and recessed cargo mounting strips.
    runners={
        'aw09':(.159,.49,.652),'aw119':(.615,),'aw109':(.154,.593),
        'heli':(.238,.698),'aw169':(.098,.52,.824),'aw189':(.256,.542,.724,1.02)}[k]
    for s in SIDES:
        for u in runners:
            x=s*u
            a.box('leoPewter',(x,.004,B+.5*L),(.036,.008,L-.035))
            a.box('leoCarbon',(x,.009,B+.5*L),(.01,.004,L-.045))
            for j in range(int((L-.095)/.153)):
                a.pin('leoCarbon',x,.008,B+.091+j*.153,.009,.003,1)
        if large:
            a.box('leoSignal',(s*(w-.101),.004,B+L*.5),(.011,.008,L-.035))
        if k=='heli':
            plate(a,'leoClay',(s*.459,.004,B+.5*L),(.407,.007,L-.059),.021,1)
            a.line('leoPewter',.017,(s*.684,h,B+.559),(s*.684,h-.093,B+.693),
                   (s*.684,h-.093,B+1.694),(s*.684,h,B+1.841))
        if k=='aw169':
            a.box('leoSteel',(s*.105,h-.006,B+L*.5),(.039,.013,L-.116))
            a.box('leoCarbon',(s*.105,h-.013,B+L*.5),(.013,.004,L-.124))
        if k=='aw09':
            plate(a,'leoLead',(s*.341,h-.009,B+.886),(.111,.025,1.433),.044,1)
            plate(a,'lamp',(s*.341,h-.023,B+.886),(.055,.007,1.389),.022,1)
        if k=='aw119':
            plate(a,'leoOak',(s*.439,h-.015,B+L*.5),(.065,.031,L-.068),.023,1)
            a.box('leoWarm',(s*.433,h-.032,B+L*.5),(.019,.007,L-.114))
    for j in range(1,round(L/.68)):
        a.box('leoLead',(0,.003,B+j*L/round(L/.68)),(2*w-.201,.006,.009))
    count={'heli':3,'aw169':2,'aw189':4,'aw09':2,'aw109':3,'aw119':2}[k]
    for i in range(count):
        z=B+(i+.5)*L/count
        if k=='aw189':
            plate(a,'leoLiner',(0,h-.01,z),(1.335,.032,.759),.133,1,5)
            plate(a,'leoPale',(0,h-.027,z),(1.267,.015,.702),.098,1,5)
            a.pin('leoIce',0,h-.035,z,.041,-.009,1)
        elif k=='aw109':
            plate(a,'leoPewter',(0,h-.008,z),(.299,.025,.621),.075,1)
            plate(a,'leoPale',(0,h-.021,z),(.259,.021,.566),.071,1)
            plate(a,'lamp',(0,h-.036,z),(.089,.011,.298),.023,1)
        elif k=='heli':
            plate(a,'leoLead',(0,h-.015,z),(.351,.032,.829),.055,1)
            for j in range(5):
                a.box('leoCarbon',(0,h-.032,z+.191+.025*j),(.202,.004,.011))
            plate(a,'lamp',(0,h-.031,z-.098),(.128,.011,.328),.041,1)
        # Reading lights and adjustable eyeball vents. AW09 uses the
        # central air trunk, with strips either side.
        for s in SIDES:
            x=s*{'aw189':.795,'aw109':.434,'aw119':.301,
                 'heli':.463,'aw169':.63,'aw09':.077}[k]
            plate(a,mat if k!='aw09' else 'leoSteel',(x,h-.023,z),(.143,.05,.327),.054,1,4)
            a.pin('leoLead',x,h-.048,z-.071,.05,-.013,1)
            a.pin('leoCarbon',x,h-.06,z-.071,.039,-.012,1)
            a.pin('leoPewter',x+.004*s,h-.071,z-.078,.026,-.008,1)
            for j in range(3):
                a.box('leoCarbon',(x+.004*s,h-.08,z-.078+.011*(j-1)),(.037,.003,.004))
            a.pin('leoPewter',x,h-.048,z+.055,.041,-.009,1)
            a.pin('leoWarm',x,h-.057,z+.055,.029,-.006,1)
            a.box('leoSteel',(x,h-.051,z+.118),(.023,.011,.016))
    o.save(a,'Cabin crown and deck')



def bulkhead(o,k,f):
    a=Parts()
    h,w,z=f.height,f.width/2,B+f.length
    if k=='aw09':
        # Two sloping loading leaves, central seal and transverse stiffeners.
        # Extra tapered side liners turn in towards the narrower rear floor.
        for s in SIDES:
            def slope(u,y,d):
                return (s*u,y,z-.524*y-.224*max(0,y-.98)+d)
            a.loft('leoLiner',[[slope(.635,y,0),slope(w,y,0),
                                 (s*w,y,z+.014),(s*.635,y,z+.014)]
                                for y in (0,.98,h)])
            a.loft('leoPale',[[slope(.635,y,0),slope(w,y,0),
                                (s*w,y,z-1.013),slope(.635,y,-.032)]
                               for y in (.007,.98,h)])
            a.loft('leoPale',[[slope(u,y,d) for u,d in
                                ((0,0),(.635,0),(.635,.045),(0,.045))] for y in (.98,h)])
            a.loft('leoLiner',[[slope(u,y,d) for u,d in
                                ((.012,0),(.635,0),(.635,.043),(.012,.043))] for y in (0,.98)])
            a.line('leoCarbon',.014,slope(.007,.01,0),slope(.007,.98,0),slope(.637,.98,0),slope(.637,.01,0))
            for v in (.121,.447,.846):
                a.rod('leoPale',slope(.04,v,-.009),slope(.601,v,-.009),.019)
            a.line('leoSteel',.012,slope(.114,.497,-.006),slope(.114,.537,-.053),
                   slope(.114,.694,-.053),slope(.114,.731,-.006))
            for v in (.227,.688):
                a.line('leoLead',.015,slope(.625,v,0),slope(.625,v+.123,0))
                a.line('leoPewter',.012,slope(.625,v+.036,0),slope(.545,v+.036,-.017))
            a.pin('leoOrange',*slope(.112,.326,-.018),.031,-.027)
            for v in (.276,.754):
                a.pin('leoSteel',s*.467,.002,z-v,.047,.014,1)
                a.line('chrome',.005,(s*.447,.016,z-v),(s*.447,.034,z-v),
                       (s*.487,.034,z-v),(s*.487,.016,z-v))
        o.save(a,'Cabin loading doors')
        return
    a.box(f.trim,(0,h/2,z+.027),(2*w,h,.054))
    if k=='aw119':
        for j in range(7):
            plate(a,'leoCream',(j*.204-.612,.718,z-.011),(.197,.995,.027),.051)
        plate(a,'leoOak',(0,1.183,z-.016),(1.36,.074,.031),.032)
        plate(a,'leoWarm',(0,1.184,z-.032),(1.129,.014,.006),.005)
    elif k=='aw109':
        for s in SIDES:
            plate(a,'leoPewter',(s*.324,.61,z-.009),(.632,1.076,.02),.094)
            plate(a,'leoWool',(s*.324,.615,z-.021),(.573,1.017,.008),.065)
        plate(a,'leoSlate',(0,1.183,z-.017),(.76,.086,.046),.026)
        for j in range(11):
            a.box('leoCarbon',(.052*(j-5),1.183,z-.041),(.018,.047,.006))
    elif k=='heli':
        for s in SIDES:
            for i in range(2):
                plate(a,'leoPewter',(s*(.231+.468*i),.679,z-.009),(.44,1.001,.017),.036)
                plate(a,'leoSlate',(s*(.231+.468*i),1.237,z-.027),(.31,.082,.052),.015)
                for j in range(5):
                    a.pin('leoCarbon',s*(.231+.468*i)+.05*(j-2),1.238,z-.051,.014,-.007)
        plate(a,'leoSignal',(0,1.305,z-.016),(.402,.062,.033),.018)
    else:
        plate(a,'leoLiner',(0,h*.48,z-.008),(w*1.824,h*.864,.016),.091)
        plate(a,'leoPale',(0,h*.48,z-.018),(w*1.79,h*.833,.007),.08)
        if k=='aw189':
            plate(a,'leoSteel',(0,.659,z-.025),(.341,1.069,.012),.038)
            plate(a,'leoLiner',(0,.659,z-.036),(.306,1.027,.014),.032)
            a.pin('leoLead',-.11,.661,z-.043,.023,-.018)
            plate(a,'leoCarbon',(-.075,.661,z-.067),(.105,.021,.017),.006)
        else:
            for s in SIDES:
                a.line('leoLead',.007,(s*.495,.116,z-.021),(s*.495,1.172,z-.021))
                plate(a,'leoSteel',(s*.422,1.179,z-.019),(.257,.061,.029),.013)
                for j in range(5):
                    a.box('leoCarbon',(s*.422+.037*(j-2),1.18,z-.035),(.019,.039,.006))
    o.save(a,'Cabin rear liner')


def views(o,k,f):
    labels=[]
    def add(eye,target,fov,*words):
        o.view(eye,target,fov)
        labels.append(list(words))
    lite=f.width<1.8
    c=f.pilot
    h=f.height
    add((0,1.099,.403 if lite else .431),(0,.711,-.57),74,
        '駕駛艙全景','Flight deck','操縦室全景')
    add((c,1.071,.144),(.21 if k=='aw09' else c*.683,.74,-.62),69,
        '右座飛行員','Right pilot','右操縦席')
    add((-c,1.052,.135),(-.093 if k in ('aw119','aw09') else -c*.61,.74,-.636),72,
        '左前座','Left front seat','左前席')
    add((.041,.927,.257),(0,.324,-.125),75,
        '中央台與總距桿','Console and collective','中央卓とコレクティブ')
    add((.018,.756,.037),(0,f.roof-.152,-.124),77,
        '頂板電源與照明','Power and lighting','電源と照明')
    near={'aw09':.122,'aw109':.647,'aw119':.672,'aw169':.661,'heli':.631,'aw189':.64}[k]
    far={'aw09':.567,'aw109':1.422,'aw119':1.422,'aw169':2.092,'heli':1.223,'aw189':2.798}[k]
    gap=(near+far)/2 if lite or k=='aw169' else .885
    point={'aw09':.916,'aw109':1.693,'aw119':1.685,'aw169':2.39,'heli':1.751,'aw189':1.987}[k]
    add((0,h-.225,B+near),(0,.669,B+point),82 if lite else 75,
        '向後看客艙','Cabin looking aft','客室後方')
    add((0,h-.202,B+far),(0,.761,B+(.301 if k!='aw09' else -.375)),79,
        '客艙向前','Cabin looking forward','客室前方')
    add((-.35*f.width,.885,B+gap),(.5*f.width,.685,B+f.bays[0]+f.bays[1]*.5),74,
        '右舷滑門','Starboard sliding door','右側スライドドア')
    if k=='aw09':
        add((.129,.724,B+1.273),(-.149,.511,B+1.941),83,
            '斜背裝載門','Sloping loading doors','後部観音扉')
    elif k=='aw189':
        add((.007,1.069,B+1.86),(.492,.79,B+3.039),78,
            '海上運輸後排','Offshore aft seats','洋上輸送用後席')
    elif k=='aw169':
        add((-.519,1.084,B+1.319),(.377,.696,B+2.442),68,
            '懸架座椅與肩帶','Seat frames and harnesses','座席フレームと肩ベルト')
    elif k=='heli':
        add((-.216,1.08,B+1.802),(.47,.643,B+2.416),77,
            '後排與椅背收納','Rear row and pockets','後列と座席ポケット')
    elif k=='aw119':
        add((-.478,.723,B+.758),(.268,.332,B+1.757),79,
            '皮椅與座下儲物櫃','Leather and underseat lockers','レザーシートと床下収納')
    else:
        add((.54,1.071,B+1.36),(-.3,.72,B+.292),78,
            '後向三座','Three aft-facing seats','後ろ向き三席')
    add((c-.164,.633,-.067),(c,.206,-.662),73,
        '週期變距桿與踏板','Cyclic and pedals','サイクリックとペダル')
    if k=='heli':
        add((-.033,1.18,1.416),(.354,.9,.669),68,
            '海上勤務椅背','Offshore seat frames','洋上輸送用シート')
    elif k=='aw109':
        add((.139,.771,-.022),(-.021,.612,-.52),54,
            '雙開關列與備用表','Toggle banks','スイッチ列と予備計器')
    elif k=='aw119':
        add((-.422,.943,1.765),(.081,.734,2.384),59,
            '皮椅側墊與滾邊','Leather bolsters','革張りのサイドパッド')
    elif k=='aw169':
        add((.362,.963,.036),(.664,.662,-.535),51,
            '右側平板支架','Tablet bracket','タブレット架台')
    elif k=='aw189':
        add((.229,.954,.009),(.021,.779,-.56),56,
            '中央儀表脊板','Centre instrument strip','中央計器列')
    else:
        add((.248,1.126,.822),(.117,1.044,1.638),51,
            '一體椅背與握孔','Integral headrests','一体型ヘッドレスト')
    return labels


def build(o,k):
    f=TYPES[k]
    greenhouse(o,k,f)
    panel(o,k,f)
    overhead(o,k,f)
    levers(o,k,f)
    seats=places(o,k,f)
    ceiling(o,k,f)
    doors(o,k,f)
    bulkhead(o,k,f)
    return dict(suite=f.suite,deck=f.deck,engines=1 if k in ('aw119','aw09') else 2,
                width=f.width,height=f.height,seats=seats,labels=views(o,k,f))
