"""Independent Bell crew stations and continuous cabins. See rotor-bell.md.

Stations in metres, positive Z aft. Right seat is the primary station.
"""
from math import pi, sin, cos, tau
from typing import NamedTuple
import numpy as np
from executive_interiors import Parts, PALETTE, arc

PALETTE.update(
    bellInk=(.012,.016,.021), bellGraphite=(.047,.055,.068), bellBoot=(.023,.025,.029),
    bellSlate=(.116,.135,.158), bellBelt=(.043,.041,.042), bellStone=(.50,.51,.505),
    bellSilk=(.773,.755,.695), bellWarm=(.84,.765,.593), bellWheat=(.66,.438,.237),
    bellOak=(.238,.126,.071), bellTeal=(.065,.139,.15), bellMist=(.53,.63,.64),
    bellDenim=(.057,.115,.265), bellNavy=(.035,.067,.131), bellSteel=(.28,.309,.333),
    bellPearl=(.674,.705,.704), bellApricot=(.874,.369,.098), bellMoss=(.22,.29,.26),
    bellSea=(.112,.211,.279), bellMaroon=(.43,.085,.065), bellMoon=(.873,.94,.967))
SIDES=(-1,1)


class Cabin(NamedTuple):
    half: float       # main cabin
    h: float
    crew: float       # half-width at front seats
    c: float          # crew seat centre from centreline
    end: float        # station at rear liner
    start: float      # start of main door aperture
    brow: float       # roof tangent, station
    sill: float       # lower windshield break
    nose: float
    tuck: float       # crown radius
    liner: str
    cushion: str
    trim: str
    suite: str
    deck: str


BELL={
    'bell505': Cabin(.710,1.35,.710,.352,1.405,.525,-.389,.352,-1.067,.207,
                     'bellGraphite','bellWheat','bellOak','Garmin G1000H NXi','505 Jet Ranger X'),
    'bell407': Cabin(.682,1.20,.639,.320,2.156,.626,-.465,.416,-1.022,.145,
                     'bellSilk','bellMist','bellTeal','Garmin G1000H NXi','407GXi'),
    'bell429': Cabin(.760,1.24,.760,.394,2.639,.668,-.332,.482,-1.205,.183,
                     'bellStone','bellWarm','bellGraphite','Bell BasiX-Pro','429 DPIFR'),
    'bell412': Cabin(1.20,1.35,.915,.480,3.382,.752,-.599,.459,-1.152,.117,
                     'bellPearl','bellDenim','bellNavy','Bell BasiX-Pro','SUBARU 412EPX'),
    'bell525': Cabin(1.095,1.37,1.036,.517,4.292,.696,-.278,.411,-1.396,.232,
                     'bellSilk','bellPearl','bellSea','Garmin G5000H','525 Relentless')
}


def frame(a,mat,loops):
    """Closed section swept round a window. Each loop is one successive reveal."""
    for i in range(len(loops[0])):
        a.loft(mat,[[r[t] for r in loops] for t in (i-1,i)],caps=False)


def window(a,s,x,lo,hi,bottom,top,sill,r,trim,rake=0.,drop=0.,sweep=0.):
    # Line a shaped opening with a bevel, black weatherstrip and return flange.
    # All four boundaries are continuous even at the oblique front edge.
    w=hi-lo
    def contour(depth,edge):
        if edge is None:
            return [(s*(x+depth),y+(bottom+top)/2,z+(lo+hi)/2)
                    for z,y in arc(w,top-bottom,.009,6)]
        base=sill+edge
        crown=top-.051-edge
        return [(s*(x+depth),y+(base+crown)/2-drop*(.5-z/w),
                 z+(lo+hi)/2+rake*(y/(crown-base))*(.5-z/w))
                for z,y in arc(w-.118-edge*2,crown-base,r-edge,6)]
    def rim(depth,edge=None):
        return [(xx,y,z+sweep*(hi-z)/w*(y-bottom)/(top-bottom))
                for xx,y,z in contour(depth,edge)]
    frame(a,trim,[rim(.001),rim(.001,0),rim(.026,.006),rim(.036,.006),rim(.036)])
    frame(a,'bellInk',[rim(.012,.003),rim(.013,.017),rim(.038,.017),rim(.038,.003)])


def skylight(a,s,h,span,first):
    # Recessed flange and rolled seal, without an opaque lid.
    width=span*.473
    def loop(y,margin):
        if margin is None:
            return [(s*(span/2+x),h+y,(first+.469)/2+z)
                    for x,z in arc(span,.469-first,.001,6)]
        return [(s*(span*.714+x),h+y,(first+.398)/2+z+.079*x)
                for x,z in arc(width-margin,.251-first-margin,.077-margin,6)]
    frame(a,'bellGraphite',[loop(0,None),loop(0,0),loop(.033,.021),loop(.033,None)])
    frame(a,'bellInk',[loop(.004,0),loop(.003,.033),loop(.034,.033),loop(.034,.019)])


def canopy(o,k,p):
    a=Parts()
    h,c,w=p.h,p.crew,p.half
    # Floor tapers to the chin and splays behind the cockpit in the 412.
    stations=[(p.nose+.102,c*.771),(-.733,c),(.47,c),(p.start,w),(p.end,w)]
    a.loft('bellSlate', [[(-b,-.041,z),(b,-.041,z),(b,0,z),(-b,0,z)]
                         for z,b in stations])
    a.box('bellNavy' if k=='bell412' else 'bellGraphite',
          (0,.002,(p.start+p.end)/2),(w*2-.042,.004,p.end-p.start))
    # Closed gable. Roll the barrel shoulders into the headliner.
    a.pad(p.liner,(0,h/2,p.end+.016),(2*w+.006,h,.05),p.tuck,2,.006)
    a.pad(p.trim,(0,h*.49,p.end-.013),(w*1.815,h*.856,.027),p.tuck,2,.01)
    a.pad('bellSlate' if k=='bell505' else p.liner,(0,h*.507,p.end-.029),
          (w*1.73,h*.752,.021),p.tuck*.71)
    top=h-.151
    for s in SIDES:
        # Separate the wraparound windshield from the curved chin glazing.
        # 505 and 525 have particularly deep uninterrupted forward lights.
        splash=[(0,.032,p.nose+.102),(.69*c,.032,p.nose+.102),(c,.033,-.731)]
        cross=[(0,p.sill,p.nose),(.51*c,p.sill-.015,p.nose+.044),
               (.834*c,p.sill-.053,p.nose+.14),(c,p.sill-.087,-.731)]
        beam=[(0,h,p.brow),(.59*c,h-.017,p.brow+.024),(.81*c,h-.058,p.brow+.07),
              (c,top,p.brow+.104)]
        def path(nodes,rad,mat='bellGraphite'):
            a.line(mat,rad,*[(s*x,y,z) for x,y,z in nodes])
        path(splash,.033)
        path(beam,.032)
        cut=.448 if k=='bell412' else .034
        front=p.brow+.104
        shift=front+.728
        cross[-1]=(c,cross[-1][1],-.728+shift*max(0,cross[-1][1]-cut)/(top-cut))
        path([(c,cut,-.728),beam[-1]],.032)
        if k=='bell412':
            path([splash[-1],(c,cut,-.728)],.032)
        if k in ('bell407','bell412','bell429'):
            path(cross,.023)
            path([splash[1],cross[2]],.016)
        else:
            path([splash[1],cross[2],cross[-1]],.015)
        if s>0:
            path([splash[0],cross[0],(0,h*.65,p.nose+.119),beam[0]],.024)
            path([(0,h*.61,p.nose+.109),(0,h,p.brow+.016)],.011,'bellSteel')
        if k in ('bell429','bell412','bell525'):
            path([(.12,p.sill,p.nose+.011),(.46*c,.604,p.nose+.089),
                  (.805*c,.649,p.nose+.195)],.009,'bellInk')
            path([(.62*c,.548,p.nose+.135),(.85*c,.709,p.nose+.206)],.012,'bellBoot')
        # Fixed cockpit lights, separate upper and lower panes on the EPX.
        window(a,s,c,-.728,.47,cut,top,.523 if k=='bell412' else
               (.097 if k in ('bell525','bell505') else .254),
               .075 if k=='bell412' else .115,'bellGraphite',.009,.003,shift)
        if k=='bell412':
            window(a,s,c,-.728,.47,.032,.444,.08,.066,'bellMoss')
            a.line('bellInk',.016,(s*c,.45,-.728),(s*c,.45,.47))
        if k in ('bell505','bell407','bell412'):
            # Sliding storm pane, latch and tracks.
            for y in (.536,.748):
                a.box('bellBoot',(s*(c-.006),y,-.075),(.016,.014,.586))
            for z in (-.36,-.087,.216):
                a.box('bellBoot',(s*(c-.006),.642,z),(.016,.214,.014))
            a.pin('bellSteel',s*(c-.008),.641,-.087,.018,-s*.019,0)
        # Door header and deep post where pilot and passenger stations meet.
        a.loft(p.liner,[[(s*b,.003,z),(s*(b+.031),.003,z),
                         (s*(b+.031),top+.012,z),(s*b,top+.012,z)]
                        for z,b in [(.47,c),(p.start-.005,w)]])
        a.box('bellGraphite',(s*c,.017,-.131),(.067,.035,1.197))
        a.line('bellSteel',.014,(s*(c-.005),.296,.464),(s*(c-.041),.212,.344),
               (s*(c-.041),.212,.186),(s*(c-.005),.296,.157))
        a.box('bellGraphite',(s*c,.3,.293),(.021,.091,.311))
        a.box('red',(s*(c-.017),.312,.386),(.018,.023,.092))
        for y in (.158,.862):
            a.pin('bellSteel',s*(c+.018),y,.463,.013,.089,1)
        # Roof centre and sectioned radii at five different crown tangencies.
        roof=[(p.brow,c),(.469,c),(p.start,w),(p.end+.016,w)]
        def profile(b,z,t):
            return [(s*(b-p.tuck+(p.tuck+d)*cos(t)),top+(.151+d)*sin(t),z)
                    for d in (0,.033)]
        for j,(z,b) in enumerate(roof[:-1]):
            seg=roof[j:j+2]
            if not j and k in ('bell407','bell412','bell525'):
                skylight(a,s,h,c-p.tuck,p.brow)
            else:
                a.loft(p.liner if j else 'bellGraphite',
                       [[(s*x,h+y,u) for x,y in [(0,0),(d-p.tuck,0),(d-p.tuck,.033),(0,.033)]]
                        for u,d in seg])
            for t in np.linspace(0,pi/2,9)[:-1]:
                a.loft(p.liner if j else 'bellGraphite',
                       [profile(d,u,t)+profile(d,u,t+pi/16)[::-1] for u,d in seg])
        a.box('bellSlate',(s*c,top+.018,(front+.47)/2),(.064,.055,.47-front))
        a.box('bellSteel',(s*w,.015,(p.end+p.start)/2),(.09,.031,p.end-p.start))
        a.box('bellBoot',(s*w,top+.009,(p.end+p.start)/2),(.04,.017,p.end-p.start))
        for x in (s*(p.c-.147),s*(p.c+.147)):
            a.box('bellSteel',(x,.008,.208),(.03,.016,.654))
            a.box('bellInk',(x,.017,.208),(.008,.003,.644))
        a.pad('bellBoot',(s*p.c,.005,-.47),(.405,.008,.661),.043,1)
        for n in range(15):
            a.box('bellSlate',(s*p.c,.011,-.747+n*.039),(.364,.004,.009))
    o.save(a,'Cabin canopy and chin bows')


def doors(o,k,p):
    a=Parts()
    w,h=p.half,p.h
    top=h-.157
    for s,hand in zip(SIDES,'LR'):
        # (end station, action, sill, corner radius, number of lights)
        if k=='bell505':
            layout=[(1.309,'aft' if s<0 else 'fixed',.223,.115,1)]
        elif k=='bell407':
            layout=[(1.034,'fore' if s<0 else 'fixed',.485,.053,1),
                    (2.018,'aft',.488,.089,1)]
        elif k=='bell429':
            layout=[(1.242,'fore',.291,.093,1),(2.247,'slide',.327,.14,1)]
        elif k=='bell412':
            layout=[(1.357,'fore',.551,.06,1),(3.066,'slide',.528,.078,2)]
        else:
            layout=[(1.535,'fore',.371,.133,1),(2.607,'slide',.37,.151,1),
                    (3.432,'fixed',.383,.145,1),(4.212,'fixed',.397,.149,1)]
        z0=p.start
        for i,(z1,mode,sill,r,num) in enumerate(layout):
            b=Parts()
            x=w if mode!='fixed' else w-.053
            lo,hi=z0+.012,z1-.012
            for j in range(num):
                l=lo+(hi-lo)*j/num
                u=lo+(hi-lo)*(j+1)/num
                window(b,s,x,l,u,.039,top,sill,r,p.liner,
                       -.036 if mode=='aft' else .036 if mode=='fore' else 0)
                b.pad(p.trim,(s*x,sill*.44,(l+u)/2),(.012,sill*.52,u-l-.063),.04,0)
                if k=='bell412':
                    for q in range(4):
                        b.box('bellDenim',(s*(x-.007),.139+.046*q,(l+u)/2),
                              (.008,.037,u-l-.082))
                if k=='bell525':
                    # Red emergency-release moulding follows the large lights.
                    for y in (sill-.012,top-.032):
                        b.box('bellMaroon',(s*(x-.002),y,(l+u)/2),(.006,.009,u-l-.256))
            for z in (lo,hi):
                b.box('bellBoot',(s*(x+.012),(.039+top)/2,z),(.023,top-.04,.01))
            if mode=='fixed':
                o.save(b,'Cabin quarter '+hand+str(i))
            else:
                rear=mode=='aft'
                slide=mode=='slide'
                latch=lo+.074 if rear or slide else hi-.074
                sign=1 if rear or slide else -1
                y=sill-.056
                b.pad('bellGraphite',(s*x,y,latch+sign*.055),(.019,.069,.184),.024,0)
                b.pin('bellSteel',s*x,y,latch,.03,-s*.025,0)
                b.box('red',(s*(x-.028),y,latch+sign*.056),(.017,.024,.129))
                b.box('lamp',(s*(x-.038),y,latch+sign*.1),(.003,.012,.013))
                for yy in (.079,top-.055):
                    for zz in (lo+.04,hi-.04):
                        b.pin('bellSteel',s*x,yy,zz,.006,-s*.005,0)
                if slide:
                    b.line('bellSteel',.012,(s*x,sill+.12,lo+.034),
                           (s*(x-.047),sill+.173,lo+.034),
                           (s*(x-.047),sill+.339,lo+.034),(s*x,sill+.392,lo+.034))
                    for yy in (.022,top+.02):
                        a.box('bellSteel',(s*(w+.045),yy,(z0+p.end)/2),(.025,.02,p.end-z0))
                        a.box('bellBoot',(s*(w+.057),yy,(z0+p.end)/2),(.006,.009,p.end-z0))
                    o.joint(b,'Cabin slider '+hand,'cabin_doors',(s*x,.5,z0),(0,1,0),
                            0,(s*.122,0,(z1-z0)*.918))
                else:
                    pivot=z1 if rear else z0
                    for yy in (.107,top-.204):
                        b.pin('bellSteel',s*(w+.048),yy,pivot,.012,.09,1)
                        b.box('bellSteel',(s*(w+.039),yy+.047,pivot+(-.032 if rear else .032)),
                              (.015,.041,.073))
                        for d in (-.026,.092):
                            a.pin('bellGraphite',s*(w+.048),yy+d,pivot,.014,.024,1)
                            a.box('bellGraphite',(s*(w+.028),yy+d+.012,
                                  pivot+(.014 if rear else -.014)),(.044,.02,.03))
                    deg={'bell505':82,'bell407':75 if rear else 71,'bell525':78}.get(k,68)
                    o.joint(b,'Cabin '+('rear hinge ' if rear else 'extension ')+hand,
                            'cabin_doors',(s*(w+.048),0,pivot),(0,1,0),
                            s*(-1 if rear else 1)*deg*pi/180)
            z0=z1
        # Recess the aft jamb behind the pleated 412 liner. Its trailing
        # edge starts crossing the jamb before the slider is fully outboard.
        a.box(p.liner,(s*(w-.026),top/2,(z0+p.end)/2),
              (.02,top,p.end-z0))
        a.box(p.trim,(s*(w-.031),.244,(z0+p.end)/2),(.017,.43,p.end-z0-.015))
        if k in ('bell429','bell412','bell525'):
            a.line('bellSteel',.015,(s*(w-.02),.478,p.start-.02),
                   (s*(w-.066),.543,p.start-.02),(s*(w-.066),.777,p.start-.02),
                   (s*(w-.02),.84,p.start-.02))
            a.box('bellGraphite',(s*(w-.052),top+.043,p.start+.23),(.041,.057,.247))
            a.box('green',(s*(w-.074),top+.043,p.start+.23),(.006,.047,.216))
            for j in range(4):
                a.box('lamp',(s*(w-.078),top+.043,p.start+.176+j*.037),(.004,.019,.015))
    o.save(a,'Cabin jambs and runners')


def stencil(a,text,x,y,z,size,mat='bellMoon',ceiling=False):
    # Small vector placards, no texture maps or platform fonts. Three columns
    # by five rows, reading left to right when looking up at the bus panel.
    letters={
        '0':'02EC0','2':'0286CE','4':'068 2E','5':'2068EC','7':'02C','9':'8602EC',
        'A':'C315E 68','B':'C015769 67BDC','E':'20CE 68','F':'C02 68',
        'G':'20CE87','I':'02 1D CE','L':'0CE','P':'C0286','R':'C0286 7E',
        'S':'2068EC','T':'02 1D','W':'0C7E2','X':'0E 2C'}
    pitch=size*.25
    for i,char in enumerate(text):
        for line in letters[char].split():
            path=[]
            for code in line:
                row,col=divmod(int(code,16),3)
                u=x+((i-(len(text)-1)/2)*3.65+col-1)*pitch
                t=(2-row)*pitch
                path.append((u,y,z-t) if ceiling else (u,y+t,z))
            for start,end in zip(path,path[1:]):
                a.rod(mat,start,end,size*.063,5)


def rotary(a,x,y,z,r=.012,axis=2):
    a.pin('bellBoot',x,y,z,r,.011,axis)
    a.pin('bellSteel',x,y+(axis==1)*.011,z+(axis==2)*.011,r*.78,.009,axis)
    if axis==2:
        a.box('bellMoon',(x,y+.34*r,z+.021),(.002,r,.002))
    else:
        a.box('bellMoon',(x,y+.021,z-.34*r),(.002,.002,r))


def bank(a,x,y,z,n,d=.026,axis=2):
    for i in range(n):
        u=x+(i-(n-1)/2)*d
        led=('bellStone','green','bellStone','bellSlate','amber')[i%5]
        if axis==2:
            a.box('bellBoot',(u,y,z),(d*.821,.018,.013))
            a.box(led,(u,y+.002,z+.007),(d*.54,.003,.002))
        else:
            a.box('bellBoot',(u,y,z),(d*.821,.013,.02))
            a.box(led,(u,y+.007,z-.003),(d*.54,.002,.003))


def glass(o,a,kind,x,y,z,w,h,keys=True):
    o.display(a,kind,x,y,z,w,h)
    if not keys:
        return
    for d in SIDES:
        n=8 if h>.177 else 6
        for j in range(n):
            yy=y+h*(j/(n-1)-.5)*.715
            a.box('bellSlate',(x+d*(w/2+.01),yy,z+.001),(.012,.011,.006))
            a.box('bellPearl',(x+d*(w/2+.01),yy,z+.005),(.006,.0015,.001))
        for t in SIDES:
            rotary(a,x+d*(w/2+.014),y+t*(h/2-.006),z-.002,.0095)
    bank(a,x,y-h/2-.01,z-.003,10,w/11)


def dial(a,x,y,z,r,angle):
    for mat,t,d,v in [('bellBoot',.015,.00,1),('bellSteel',.004,.014,.924),
                      ('bellInk',.003,.018,.88)]:
        a.rod(mat,(x,y,z+d),(x,y,z+d+t),r*v,36)
    for i in range(41):
        t=(i-20)*.133
        def pt(f):
            return x+f*r*sin(t),y+f*r*cos(t),z+.022
        a.rod('bellMoon' if i<36 else 'red',pt(.79),pt(.59 if i%5==0 else .71),.0011,5)
        if 14<i<34:
            a.rod('green',pt(.838),(x+.838*r*sin(t+.133),y+.838*r*cos(t+.133),z+.022),.001,5)
    a.rod('lamp',(x,y,z+.024),(x+r*.685*sin(angle),y+r*.685*cos(angle),z+.024),.0017)
    a.pin('bellSteel',x,y,z+.021,.004,.006)


def panel(o,k,p):
    a=Parts()
    # Profile supplied in width stations: (x, bottom, top). Box folded into
    # the stepped brow, with a separate rolled anti-glare lip and returns.
    def hood(profile,face,depth,z=-.499):
        for s in SIDES:
            a.loft(face,[[(s*x,y,v) for y,v in [(b,z),(t,z),(t,z-depth),(b,z-depth*.87)]]
                         for x,b,t in profile])
            a.loft('bellBoot',[[(s*x,t+dy,z+dz) for dy,dz in
                   [(0,-depth),(.022,-depth),(.022,.069),(.017,.081),(.004,.081),(0,.071)]]
                   for x,b,t in profile])
            for (x,_,t),(u,_,v) in zip(profile,profile[1:]):
                a.rod('bellGraphite',(s*x,t+.014,z+.078),(s*u,v+.014,z+.078),.011)
            x,b,t=profile[-1]
            a.pad('bellGraphite',(s*x,(t+b)/2,z-depth*.4),(.032,t-b+.018,depth+.07),.035,0)
        a.pad('bellGraphite',(0,.316,z-.149),(.235,.639,.291),.048,1)
    if k=='bell505':
        hood([(0,.511,.904),(.112,.511,.904),(.157,.511,.858),
              (.321,.526,.858),(.352,.561,.826)],'bellGraphite',.234)
        for s in SIDES:
            glass(o,a,'pfd' if s>0 else 'nav',s*.154,.727,-.472,.211,.158)
            a.box('bellBoot',(s*.354,.681,-.536),(.059,.146,.108))
            for n in range(7):
                a.box('bellSlate',(s*.355,.628+.017*n,-.481),(.043,.005,.017))
            bank(a,s*.222,.84,-.495,5,.025)
            for n in range(3):
                rotary(a,s*(.039+.048*n),.565,-.498,.014)
        glass(o,a,'standby',-.027,.865,-.472,.101,.043,False)
        # Raised, stepped louvre assembly, with centre control tab.
        for s in SIDES:
            x=s*.355
            for j in SIDES:
                a.box('bellInk',(x+j*.027,.685,-.473),(.008,.14,.031))
            a.box('bellSlate',(x,.687,-.463),(.011,.114,.007))
            a.pad('bellSteel',(x,.693,-.454),(.019,.012,.013),.005)
            for j in range(3):
                a.box('bellStone',(s*.193,.813+j*.005,-.491),(.04,.002,.004))
        stencil(a,'BELL505',-.223,.593,-.497,.013)
        a.pad('bellBoot',(0,.73,-.483),(.059,.192,.029),.006)
        for j in range(8):
            bank(a,0,.653+j*.022,-.465,2,.024)
    elif k=='bell407':
        hood([(0,.478,.936),(.076,.478,.936),(.134,.478,.85),
              (.292,.526,.85),(.329,.554,.809)],'bellStone',.245)
        for s in SIDES:
            glass(o,a,'pfd' if s>0 else 'nav',s*.144,.707,-.472,.211,.158)
            dial(a,s*.042,.881,-.497,.041,1.29 if s>0 else -1.07)
            a.pad('bellStone',(s*.371,.708,-.547),(.098,.173,.114),.043)
            for y in (.673,.754):
                a.pin('bellGraphite',s*.373,y,-.49,.034,.018)
                a.pin('bellInk',s*.373,y,-.472,.023,.006)
                a.box('bellSteel',(s*.373,y,-.464),(.038,.006,.005))
            bank(a,s*.196,.824,-.494,4)
        a.pad('bellGraphite',(-.033,.54,-.494),(.289,.059,.021),.01)
        for n in range(5):
            rotary(a,-.133+n*.047,.543,-.483,.014)
        a.box('red',(.077,.544,-.475),(.024,.029,.024))
        a.pin('bellInk',-.202,.553,-.498,.026,.009)
        stencil(a,'407GXI',-.256,.557,-.496,.012,'bellInk')
        stencil(a,'ALT',.042,.867,-.474,.006)
        # Staggered inner GDU rotary encoders between the two displays.
        for side in SIDES:
            a.pad('bellSlate',(side*.015,.711,-.49),(.026,.16,.014),.004)
            for n in range(3):
                rotary(a,side*.015,.702+n*.035,-.482,.009)
            for j in range(2):
                a.box('bellBoot',(side*.015,.652+j*.018,-.48),(.021,.013,.012))
        a.box('bellInk',(.089,.542,-.47),(.027,.047,.024))
        a.box('red',(.089,.546,-.455),(.013,.023,.012))
    elif k=='bell429':
        hood([(0,.438,.958),(.145,.438,.955),(.381,.443,.921),
              (.485,.496,.885),(.537,.543,.831)],'bellSlate',.305)
        for x,kind in [(-.363,'pfd'),(-.126,'eng'),(.361,'pfd')]:
            glass(o,a,kind,x,.667,-.472,.157,.212)
        glass(o,a,'nav',.105,.675,-.472,.142,.137)
        glass(o,a,'touch',.105,.531,-.472,.142,.048,False)
        # Three small standby instruments over the navigation stack.
        a.pad('bellGraphite',(.105,.807,-.491),(.189,.065,.018),.009)
        a.pin('bellBoot',.105,.808,-.48,.03,.012)
        a.pin('bellSea',.105,.808,-.468,.025,.003)
        for j in range(5):
            y=-.0025-.005*j
            a.box('bellOak',(.105,.808+y,-.464),(.049*cos(j*.31),.005,.002))
        a.box('bellMoon',(.105,.808,-.462),(.047,.002,.002))
        a.box('amber',(.105,.809,-.46),(.021,.004,.002))
        for s in SIDES:
            dial(a,.105+s*.063,.808,-.48,.026,1.3*s)
            a.pad('bellGraphite',(s*.209,.871,-.489),(.354,.055,.026),.013)
            for n in range(3):
                rotary(a,s*(.13+n*.088),.87,-.476)
            bank(a,s*.209,.87,-.473,3,.023)
            bank(a,s*.322,.492,-.495,6,.024)
        bank(a,-.116,.484,-.495,5)
        stencil(a,'429',0,.913,-.497,.014)
    elif k=='bell412':
        hood([(0,.485,.969),(.398,.485,.961),(.588,.487,.928),
              (.652,.577,.859)],'bellGraphite',.337)
        for s in SIDES:
            glass(o,a,'pfd',s*.479,.692,-.472,.153,.204)
            glass(o,a,'nav' if s<0 else 'eng',s*.256,.692,-.472,.153,.204)
            a.pad('bellSlate',(s*.398,.859,-.492),(.396,.067,.022),.005)
            bank(a,s*.391,.851,-.473,10,.029)
            for n in (0,1):
                rotary(a,s*(.225+n*.34),.859,-.477,.013)
                rotary(a,s*(.218+n*.305),.539,-.497,.012)
            a.box('red',(s*.139,.91,-.481),(.046,.03,.032))
            stencil(a,'FIRE',s*.139,.91,-.464,.009)
            bank(a,s*.359,.531,-.495,7)
        glass(o,a,'standby',.031,.875,-.472,.103,.044,False)
        glass(o,a,'nav',0,.707,-.472,.146,.136)
        glass(o,a,'touch',0,.56,-.472,.146,.051,False)
        # Outboard return panels below the corners of the wide hood.
        for s in SIDES:
            a.pad('bellSlate',(s*.627,.684,-.5),(.078,.216,.041),.017)
            for j in range(2):
                y=.638+.086*j
                a.pin('bellBoot',s*.628,y,-.482,.031,.032)
                a.pin('bellInk',s*.628,y,-.45,.022,.005)
                a.box('bellSteel',(s*.628,y,-.444),(.035,.005,.004))
            a.line('red',.008,(s*.628,.634,-.578),(s*.684,.629,-.563),
                   (s*.724,.635,-.519))
    else:
        hood([(0,.553,.986),(.169,.553,.986),(.303,.553,.925),
              (.712,.553,.916),(.79,.614,.875)],'bellGraphite',.385)
        for s in SIDES:
            glass(o,a,'pfd',s*.509,.722,-.472,.284,.188,False)
            glass(o,a,'sys' if s>0 else 'nav',s*.182,.722,-.472,.284,.188,False)
            for x in (.182,.509):
                bank(a,s*x,.587,-.495,9,.029)
            for n in range(9):
                a.box('bellSlate',(s*.754,.61+n*.026,-.494),(.027,.013,.018))
            rotary(a,s*.108,.928,-.493,.021)
            a.box('red',(s*.047,.877,-.487),(.072,.035,.021))
            stencil(a,'FIRE',s*.047,.877,-.475,.012)
        glass(o,a,'standby',0,.943,-.472,.079,.045,False)
        # Full-height central annunciator strip of the four-screen deck.
        a.pad('bellBoot',(0,.73,-.486),(.052,.206,.025),.006)
        for n in range(4):
            a.box('bellSlate',(0,.687+n*.032,-.471),(.039,.025,.009))
            for j in range(2):
                a.box('bellPearl',(0,.684+n*.032+j*.006,-.466),(.019,.002,.002))
        for j in range(6):
            bank(a,0,.604+j*.041,-.493,2,.028)
    o.save(a,'Flight instruments')


def pedestal(o,k,p):
    a=Parts()
    width,cap,end,count={'bell505':(.165,.212,.012,2),'bell407':(.155,.266,.239,3),
                         'bell429':(.208,.257,.421,5),'bell412':(.286,.302,.525,6),
                         'bell525':(.328,.346,.437,4)}[k]
    # The bridge run falls away under the switches, keeping the pilot's
    # collective quadrant to its right. Half-width is reduced beside the grip.
    a.loft('bellGraphite', [[(s*b,y,z) for s,y in [(-1,0),(1,0),(1,t),(-1,t)]]
                            for z,t,b in [(-.531,.51,width*.57),(-.315,cap,width/2),
                                          (end,cap,width/2)]])
    for s in SIDES:
        a.line('bellSteel',.007,(s*width*.57,.509,-.53),
               (s*width/2,cap,-.315),(s*width/2,cap,end))
        a.box('bellBoot',(s*width*.501,cap*.54,-.149),(.006,.106,.213))
        for j in range(9):
            a.box('bellSlate',(s*(width/2+.004),cap*.54,-.231+.02*j),(.004,.093,.008))
    # Sloping stack. Sweep actual switch plates onto inclined mounting face.
    b=Parts()
    slope=np.arctan2(.51-cap,.216)
    length=np.hypot(.51-cap,.216)
    if k=='bell525':
        # Two portrait GTC units on the angled console, with horizontal
        # dynamic surfaces on a short upright shelf under the instrument brow.
        a.pad('bellSlate',(0,.443,-.438),(.384,.207,.119),.027)
        # Individual illuminated knobs below the two inset touch displays.
        for side in SIDES:
            for j in range(3):
                x=side*(.072+.033*j)
                a.pin('bellBoot',x,.354,-.382,.012,.018)
                a.pin('bellMoss',x,.354,-.364,.01,.003)
                a.pin('bellInk',x,.354,-.361,.008,.008)
        for s in SIDES:
            glass(o,a,'touch',s*.105,.445,-.353,.096,.141,False)
            rotary(a,s*.18,.433,-.378,.012)
        for j in range(3):
            bank(a,0,.405+j*.044,-.374,2,.023)
        bank(b,0,.01,length-.019,9,.032,1)
    else:
        n={'bell505':4,'bell407':3,'bell429':4,'bell412':5}[k]
        for j in range(n):
            z=(j+.5)*length/n
            b.pad('bellSlate',(0,.004,z),(width-.018,.008,length/n-.008),.008,1)
            if k=='bell407' and j==1:
                b.box('bellInk',(0,.009,z),(.087,.004,.052))
                bank(b,0,.013,z,5,.015,1)
            elif k=='bell412' and j==3:
                for q in range(3):
                    rotary(b,(q-1)*.068,.009,z,.015,1)
            else:
                for s in SIDES:
                    rotary(b,s*(width/2-.028),.009,z,.011,1)
                bank(b,0,.012,z,round((width-.082)/.022),.022,1)
                b.box('bellPearl',(0,.009,z-.019),(width-.081,.002,.002))
    for mat,(v,f) in b.groups.items():
        out,faces=a.groups[mat]
        start=len(out)
        out.extend((x,.51+y*cos(slope)-z*sin(slope),-.531+y*sin(slope)+z*cos(slope))
                   for x,y,z in v)
        faces.extend(tuple(start+i for i in tri) for tri in f)
    pitch=(end+.309)/count
    for j in range(count):
        z=-.309+pitch*(j+.5)
        mat='bellSlate' if (j%2 or k=='bell412') else 'bellGraphite'
        a.pad(mat,(0,cap+.006,z),(width-.017,.012,pitch-.008),.008,1)
        if k=='bell525' and j==count-1:
            a.pad('bellBoot',(0,cap+.014,z),(width-.035,.011,pitch-.035),.024,1)
            a.pad('bellGraphite',(0,cap+.02,z),(width-.055,.006,pitch-.055),.019,1)
            continue
        for s in SIDES:
            for t in SIDES:
                a.pin('bellSteel',s*(width/2-.017),cap+.011,z+t*(pitch/2-.016),.002,.003,1)
        if (k=='bell407' and j==2) or (k=='bell505' and j==1):
            a.box('bellBoot',(0,cap+.013,z),(width-.041,.005,pitch-.027))
            for t in SIDES:
                a.box('amber',(t*.027,cap+.016,z),(.006,.003,pitch-.039))
        elif (k=='bell412' and j in (2,4)) or (k=='bell429' and j==3):
            for s in SIDES:
                a.pad('bellBoot',(s*width*.216,cap+.025,z),(.073,.038,.065),.009,1)
                a.pad('red',(s*width*.216,cap+.047,z),(.067,.023,.055),.008,1)
                a.box('lamp',(s*width*.216,cap+.059,z),(.035,.002,.005))
        elif j%2==0:
            for t in SIDES:
                bank(a,0,cap+.016,z+.019*t,int((width-.034)/.024),.024,1)
            if k=='bell525':
                for n in range(5):
                    rotary(a,(n-2)*.056,cap+.015,z+.061,.014,1)
        else:
            for t in SIDES:
                rotary(a,t*(width/2-.033),cap+.014,z,.015,1)
            a.box('bellInk',(0,cap+.014,z-.021),(width-.101,.007,.027))
            for i in range(4):
                a.box('cyan',((i-1.5)*.014,cap+.018,z-.021),(.008,.002,.007))
            bank(a,0,cap+.016,z+.024,int((width-.085)/.02),.02,1)
    o.save(a,'Pedestal')


def overhead(o,k,p):
    a=Parts()
    width,rows,cols,depth={'bell505':(.238,3,6,.39),'bell407':(.272,5,7,.562),
                           'bell429':(.389,6,9,.643),'bell412':(.454,8,10,.87),
                           'bell525':(.341,4,8,.496)}[k]
    z0=p.brow+.067
    y=p.h-.049
    a.pad('bellGraphite',(0,y+.033,z0+depth/2),(width,.066,depth),.047,1)
    # Switch guards, breaker combs and rheostats.
    for j in range(rows):
        z=z0+(j+.5)*depth/rows
        a.pad('bellSlate',(0,y-.006,z),(width-.023,.013,depth/rows-.009),.008,1)
        if j==0:
            for s,ch in zip(SIDES,['display','light']):
                x=s*width*.216
                a.box('bellInk',(x,y-.014,z),(.07,.008,.067))
                for t in SIDES:
                    a.box('bellSteel',(x+t*.03,y-.03,z),(.005,.033,.064))
                b=Parts()
                b.pad('red' if s<0 else 'bellPearl',(x,y-.039,z),(.04,.02,.05),.008,1)
                b.box('lamp' if s<0 else 'bellInk',(x,y-.05,z+.01),(.022,.002,.006))
                stencil(b,'PWR' if s<0 else 'LTS',x,y-.05,z-.007,.009,
                        'bellMoon' if s<0 else 'bellInk',True)
                o.joint(b,'Bell '+ch+' rocker',ch,(x,y-.039,z),(1,0,0),-.47)
            continue
        for i in range(cols):
            d=(width-.043)/cols
            x=(i-(cols-1)*.5)*d
            if j==rows-1 and k in ('bell407','bell412','bell429'):
                for dz in (-.021,.016):
                    a.pin('bellInk',x,y-.013,z+dz,.011,-.015,1)
                    a.pin('bellSteel',x,y-.028,z+dz,.006,-.005,1)
            elif (j+i)%4==0:
                a.pin('bellBoot',x,y-.012,z,.014,-.024,1)
                a.box('bellPearl',(x,y-.037,z+.006),(.003,.002,.012))
            elif k=='bell525' or j==2:
                a.box('bellGraphite',(x,y-.018,z),(.028,.016,.043))
                a.box('green' if i%3==0 else 'bellPearl',(x,y-.027,z),(.015,.003,.005))
            else:
                a.pin('bellInk',x,y-.013,z,.009,-.006,1)
                a.rod('chrome',(x,y-.017,z),(x,y-.041,z+(.012 if i%3 else -.012)),.004)
                a.box('bellPearl',(x,y-.014,z+.028),(.019,.002,.004))
        for s in SIDES:
            a.pin('bellSteel',s*(width*.5-.017),y-.013,z,.003,-.003,1)
    # Compass pod and overhead rotor brake on the mechanical decks.
    a.pad('bellBoot',(0,p.h-.092,p.brow+.018),(.118,.099,.074),.025)
    a.pad('bellInk',(0,p.h-.093,p.brow+.057),(.096,.043,.006),.019)
    for i in range(-4,5):
        a.box('lamp',(i*.009,p.h-.099,p.brow+.061),(.002,.017 if i%2==0 else .009,.002))
    if k in ('bell407','bell429','bell412'):
        x=-width/2-.037
        a.pad('bellSlate',(x,y+.021,.111),(.074,.075,.142),.022,1)
        a.line('bellSteel',.012,(x,y,.111),(x,y-.065,.02),(x,y-.074,-.128))
        a.rod('red',(x,y-.074,-.128),(x,y-.069,-.031),.017)
    o.save(a,'Electrical overhead')


def collective_lever(b,k,x):
    """Grip and switch box, in the existing lever's neutral position."""
    def stud(u,y,z,r=.007,mat='bellSteel'):
        b.pin('bellInk',x+u,y-.002,z,r+.003,.006,1)
        b.pin(mat,x+u,y+.004,z,r,.008,1)

    if k=='bell525':
        # The inceptor rises out of the armrest. Sculpt the heel of the
        # grip and flare the thumb shelf separately from the switch plate.
        b.loft('bellBoot',[[(x+dx+u,y,z+v) for u,v in arc(w,d,r,5)]
                          for y,dx,z,w,d,r in [
                              (.546,0,-.057,.053,.052,.024),
                              (.566,0,-.051,.048,.049,.021),
                              (.603,-.006,-.041,.045,.057,.02),
                              (.623,-.005,-.051,.062,.077,.024),
                              (.64,0,-.057,.105,.094,.026),
                              (.652,0,-.057,.099,.09,.023)]])
        b.pad('bellGraphite',(x,.653,-.057),(.101,.009,.092),.023,1)
        b.pad('bellApricot',(x+.035,.659,-.058),(.027,.006,.056),.009,1)
        stud(.036,.662,-.052,.006,'bellBoot')
        for u in (-.031,-.003):
            stud(u,.658,-.077,.008,'bellSlate')
        stud(-.015,.658,-.041,.011,'bellGraphite')
        b.pin('bellSteel',x-.015,.669,-.041,.013,.004,1)
        return

    # Coaxial collars and grip relief follow the inclined tube rather than
    # parallel floor-aligned cylinders. Keep the journal and travel unchanged.
    def point(z):
        return (x,.405-(z+.06)*.17,z)

    def sleeve(mat,z0,z1,r):
        b.rod(mat,point(z0),point(z1),r,18)

    b.line('bellGraphite',.017,(x,.29,.389),(x,.339,.231),point(.181),point(-.076))
    if k=='bell505':
        # Fixed handgrip. IDLE/FLY is an electrical thumb switch.
        sleeve('bellSteel',.131,.15,.022)
        sleeve('bellBoot',-.055,.131,.023)
        for j in range(14):
            z=-.045+j*.012
            sleeve('bellSlate',z,z+.002,.0236)
        sleeve('bellGraphite',-.066,-.048,.026)
        b.loft('bellGraphite',[[(x+u,y,-.09+v) for u,v in arc(w,d,.013)]
                               for y,w,d in [(.38,.051,.054),(.401,.066,.076),
                                             (.425,.076,.082),(.434,.07,.076)]])
        b.box('bellInk',(x+.035,.412,-.087),(.008,.031,.044))
        b.pin('bellSteel',x+.037,.412,-.087,.009,.006,0)
        b.rod('red',(x+.042,.412,-.087),(x+.049,.416,-.098),.006)
        for j in range(3):
            b.box('bellPearl',(x+.011,.435,-.109+j*.01),(.017,.0015,.002))
    elif k=='bell407':
        # Single throttle. The panel projects inboard of the stem on the
        # pilot station. Its lower left corner carries a guarded switch.
        sleeve('bellSteel',-.049,.147,.019)
        sleeve('bellBoot',-.027,.119,.024)
        for j in range(16):
            t=j*tau/16
            u,v=.023*cos(t),.023*sin(t)
            b.rod('bellSlate',(x+u,point(-.023)[1]+v,-.023),
                  (x+u,point(.115)[1]+v,.115),.0016,6)
        for z in (-.039,.119):
            sleeve('bellSteel',z,z+.011,.026)
        # Set the outer instructor head inboard of the curved door seal.
        # Its guard and switches sit on the same mounting plate.
        if x < 0:
            x += .013
        b.pad('bellGraphite',(x-.01,.409,-.085),(.094,.052,.064),.008,1)
        for u,z in [(-.024,-.089),(0,-.089),(.024,-.079)]:
            stud(u,.435,z,.006)
        for u in (-.011,.011):
            b.box('bellSteel',(x+u,.441,-.089),(.002,.012,.031))
        b.box('red',(x-.041,.427,-.052),(.016,.016,.013))
        b.pin('bellBoot',x,.412,-.055,.015,.014)
    elif k=='bell429':
        # Two indexed grips, with different tactile surfaces and a narrow
        # aft extension of the control head alongside the forward grip.
        sleeve('bellSlate',-.046,.055,.023)
        sleeve('bellBoot',.06,.165,.024)
        for z in (-.048,.055,.165):
            sleeve('bellSteel',z,z+.005,.025)
        for j in range(8):
            z=.067+j*.012
            sleeve('bellGraphite',z,z+.003,.025)
        for z in (-.029,.078):
            b.box('bellPearl',(x,point(z)[1]+.024,z),(.005,.003,.015))
        b.pad('bellSlate',(x,.412,-.099),(.086,.053,.081),.014,1)
        b.pad('bellGraphite',(x+.031,.407,-.055),(.026,.049,.068),.009,1)
        for s in SIDES:
            b.pad('bellBoot',(x+s*.028,.44,-.118),(.022,.009,.035),.004,1)
            b.box('red',(x+s*.028,.447,-.118),(.015,.012,.024))
            stud(s*.025,.439,-.079,.005)
        stud(0,.439,-.092,.01,'bellGraphite')
        b.pin('bellSteel',x,.45,-.092,.012,.004,1)
    else:  # 412EPX. Long divided barrel, broad rectangular control head.
        for z in (-.043,.061):
            sleeve('bellBoot',z,z+.1,.023)
            sleeve('bellSlate',z+.004,z+.095,.0235)
        sleeve('bellSteel',.057,.061,.024)
        sleeve('bellGraphite',.161,.178,.026)
        sleeve('bellSteel',-.058,-.043,.026)
        b.pad('bellGraphite',(x,.405,-.1),(.101,.059,.099),.009,1)
        b.pad('bellBoot',(x,.435,-.1),(.095,.005,.093),.006,1)
        for u in (-.041,.041):
            for z in (-.139,-.061):
                b.pin('bellSteel',x+u,.437,z,.0027,.002,1)
        for u in (-.03,0,.03):
            stud(u,.437,-.128,.007,'bellGraphite')
        for u in (-.019,.013):
            b.box('bellSlate',(x+u,.438,-.102),(.023,.003,.021))
            stud(u,.44,-.102,.005,'bellBoot')
        stud(-.023,.437,-.073,.008)
        b.pin('bellGraphite',x-.023,.449,-.073,.005,.002,1)
        b.pad('bellInk',(x+.026,.442,-.078),(.025,.013,.031),.005,1)
        b.box('bellPearl',(x+.026,.449,-.087),(.011,.001,.002))


def controls(o,k,p):
    a=Parts()
    fbw=k=='bell525'
    for side,hand in zip(SIDES,'LR'):
        cx=side*p.c
        # Pair of independently rigged yaw pedals. Stand the moving bars
        # clear of their cheeks and run the spindle through the pedal arm.
        for s,foot in zip(SIDES,'LR'):
            x=cx+s*(.106 if p.c<.4 else .132)
            z=-.661 if p.c<.4 else -.711
            y=.051
            b=Parts()
            for d in SIDES:
                a.pad('bellSteel',(x+d*.026,.041,z),(.012,.055,.082),.013,0)
                a.pin('bellGraphite',x+d*.031,y,z,.009,d*.008,0)
            b.pin('bellSlate',x-.019,y,z,.012,.038,0)
            b.rod('bellSteel',(x,y,z),(x,.176,z+.041),.013)
            if k in ('bell505','bell407'):
                b.pin('bellBoot',x-.069,.183,z+.041,.015,.138,0)
                for j in range(6):
                    b.pin('bellSlate',x-.059+j*.022,.183,z+.041,.016,.004,0)
                b.pin('bellSteel',x+s*.063,.183,z+.041,.022,s*.005,0)
            else:
                b.pad('bellSlate',(x,.185,z+.041),(.116,.086,.026),.014)
                for j in range(5):
                    b.box('bellBoot',(x,.153+j*.016,z+.056),(.102,.007,.008))
                b.box('bellPearl',(x,.222,z+.058),(.081,.004,.006))
            o.joint(b,'Pedal '+hand+foot,'yaw',(x,y,z),(1,0,0),-s*.337)
        # Side-stick inceptor mounts on the forward end of the RH armrest
        # on each 525 seat. Earlier ships have a bent floor control column.
        x=cx+(.296 if fbw else 0)
        y,z=(.541,-.057) if fbw else (.087,-.206)
        b=Parts()
        if fbw:
            for sign in SIDES:
                q=cx+sign*.296
                a.pad('bellSlate',(q,.332,.17),(.126,.318,.528),.041,0)
                a.pad('bellPearl',(q,.49,.176),(.134,.068,.548),.052,1)
                a.pad('bellGraphite',(q,.543,.283),(.133,.063,.312),.057,1,.018)
                a.pin('bellBoot',q,.516,-.057,.056,.015,1)
            b.pin('bellGraphite',x,y,z,.027,.051,1)
            grip=.594
            gz=z
        else:
            a.pad('bellGraphite',(x,.038,z),(.162,.054,.163),.028,1)
            shaft={'bell505':.373,'bell407':.337,'bell429':.405,'bell412':.358}[k]
            grip={'bell505':.516,'bell407':.484,'bell429':.544,'bell412':.564}[k]
            gz={'bell505':-.119,'bell407':-.132,'bell429':-.139,'bell412':-.123}[k]
            b.loft('bellBoot',[[(x+r*cos(t),yy,z+r*sin(t)) for t in np.arange(12)*tau/12]
                               for yy,r in [(.089,.057),(.107,.041),(.114,.049),
                                            (.13,.032),(.139,.038),(.157,.024)]])
            b.line('bellGraphite',.017,(x,.151,z),(x,shaft-.056,z-.042),
                   (x,shaft,z-.047),(x,shaft+.051,z-.027),(x,grip-.048,gz),
                   (x,grip,gz))
            b.pin('bellSteel',x,grip-.028,gz,.021,.026,1)
        b.loft('bellBoot',[[(x+r*cos(t),grip+u,gz+v+r*1.23*sin(t))
                            for t in np.arange(14)*tau/14]
                           for u,v,r in [(0,0,.027),(.012,.004,.03),(.032,.004,.022),
                                         (.086,-.004,.02),(.118,-.011,.028)]])
        b.pad('bellGraphite',(x-.009,grip+.123,gz-.012),(.086,.072,.075),.028,2,.013)
        b.pad('bellBoot',(x,grip+.092,gz-.045),(.033,.046,.022),.009)
        for n in range(2 if k=='bell505' else 4):
            u=x-.027+.034*(n%2)
            v=grip+.111+.029*(n//2)
            if k=='bell412' and n==3:continue
            b.pin('bellInk',u,v,gz+.022,.013,.007)
            b.pin(('red','bellSlate','bellSteel','bellMaroon')[n],u,v,gz+.029,.009,.008)
        b.pin('bellApricot' if k=='bell505' else 'bellSteel',x-.047,grip+.134,gz-.009,.011,-.016,0)
        o.joint(b,'Cyclic '+hand,'ailerons',(x,y,z),(0,0,1),-.222 if fbw else -.131)
        o.rig[-1]['pitch']=.183 if fbw else .116
        # The left-hand collective rotates up about a transverse spindle.
        b=Parts()
        if fbw:
            x=cx-.296
            y,z=.546,-.057
        else:
            offset={'bell407':.251,'bell505':.263,'bell429':.256,'bell412':.297}[k]
            x=cx-offset
            y,z=.29,.389
            a.pad('bellSlate',(x,.122,z),(.07,.236,.137),.029,0)
            a.box('bellSlate',(x+.032,.254,z),(.014,.078,.047))
            a.pin('bellGraphite',x+.024,y,z,.037,.016,0)
            b.pin('bellSteel',x-.019,y,z,.038,.038,0)
        collective_lever(b,k,x)
        o.joint(b,'Collective '+hand,'collective',(x,y,z),(1,0,0),.277 if fbw else .335)
    o.save(a,'Control wells and rails')


def webbing(a,path,width,mat='bellBelt'):
    a.loft(mat,[[(x+i*width*.5,y,z+t*.0028) for i,t in
                 [(-1,-1),(1,-1),(1,1),(-1,1)]] for x,y,z in path])


def chair(k,p,w,crew=False):
    """Local seating coordinates. Forward is -Z even on the turned benches."""
    a=Parts()
    bench=k=='bell412' and not crew
    floating=k=='bell505' and not crew
    b={'bell505':.338,'bell407':.308,'bell429':.348,'bell412':.365,'bell525':.37}[k]
    if crew:
        b+=.013
    top={'bell505':1.122,'bell407':1.004,'bell429':1.046,'bell412':1.097,'bell525':1.18}[k]
    body=p.cushion
    edge=p.trim
    # Chassis and seat pan. The 505 aft pan hangs from the rear bulkhead.
    if floating:
        a.pad('bellSlate',(0,.397,.311),(w*.818,.552,.053),.029)
        # Exposed wall pivots, spaced clevis plates and retaining bolts.
        for s in SIDES:
            x=s*w*.34
            a.pad('bellGraphite',(x,.269,.276),(.059,.172,.049),.009)
            for u in (-.021,.021):
                a.box('bellSteel',(x+u,.287,.239),(.009,.077,.095))
                a.pin('bellPearl',x+u,.287,.215,.013,.009*s,0)
            a.pin('bellBoot',x-.031,.287,.215,.009,.062,0)
            a.pin('bellPearl',x,.223,.251,.008,-.009)
        for s in SIDES:
            x=s*w*.34
            a.line('bellSteel',.018,(x,.139,.332),(x,b-.069,-.105),(x,b-.058,.298))
            a.pin('bellBoot',x-.021,b-.036,.186,.033,.042,0)
    elif bench:
        # Vertical legs and a perforated cross-brace, including light
        # through each hole. Cylinders on the ends of the folding tubes.
        for side in SIDES:
            u=side*(w/2-.05)
            a.box('bellStone',(u,.166,.118),(.026,.243,.024))
            a.pin('bellInk',side*w*.494,b-.052,-.162,.021,.005*side,0)
        for yy in (.078,.12):
            a.box('bellStone',(0,yy,.118),(w-.1,.013,.015))
        for n in range(7):
            u=(n-3)*(w-.117)/6
            a.box('bellStone',(u,.099,.118),(.019,.035,.015))
        a.pin('bellGraphite',-w/2,b-.052,-.162,.026,w,0)
        a.pin('bellSteel',-w/2,b-.055,.154,.025,w,0)
        for s in SIDES:
            x=s*(w/2-.05)
            a.box('bellPearl',(x,b-.075,0),(.033,.041,.382))
            a.box('bellPearl',(x,b*.455,.118),(.034,b*.79,.038))
            a.rod('bellStone',(x,.051,.118),(x,b-.079,-.143),.014)
            a.pin('bellSteel',x,.009,.118,.031,.033,1)
            a.box('bellPearl',(x,b+.022,.172),(.022,.221,.061))
            a.pin('bellSlate',x-.023,b-.052,.172,.029,.046,0)
    else:
        for s in SIDES:
            x=s*w*.351
            a.pad('bellSteel',(x,.049,0),(.048,.061,.389),.02,0)
            a.pad('bellSlate',(x,b/2,-.002),(.039,b-.072,.317),.044,0)
            a.box('bellBoot',(x+s*.016,b*.52,.016),(.012,b*.39,.205))
            for z in (-.132,.133):
                a.pin('bellSteel',x,b*.65,z,.015,s*.026,0)
            a.line('bellPearl',.01,(x,.074,.123),(x,b-.067,-.132))
        a.pad('bellGraphite',(0,b-.054,0),(w*.94,.09,.418),.043,1)
        if k=='bell525':
            a.pad('bellGraphite',(0,b*.49,-.094),(w*.63,.184,.213),.029)
            a.pad('bellSea',(0,b*.49,-.196),(w*.56,.139,.026),.014)
            for side in SIDES:
                a.pad('bellMaroon',(w*.217*side,.184,-.211),(.031,.121,.008),.004)
                a.box('bellSteel',(w*.217*side,.217,-.217),(.036,.019,.007))
            a.box('bellMoon',(0,.225,-.211),(.091,.014,.003))
            a.box('bellApricot',(0,b*.51,-.214),(.095,.027,.009))
            a.line('bellBelt',.007,(-.044,b*.51,-.215),(0,b*.41,-.237),(.044,b*.51,-.215))
        elif k=='bell407':
            a.pad('bellTeal',(0,b*.55,-.122),(w*.702,.17,.077),.029)
            for j in range(5):
                a.box('bellGraphite',(0,b*.47+.019*j,-.161),(w*.49,.009,.004))
    # Curved foam cheek profile, rising into the lumbar and shoulder bolsters.
    a.pad(body,(0,b+.027,-.009),(w,.105,.44),.056,1,.026)
    if not bench:
        for s in SIDES:
            a.loft(edge,[[(s*(w*.409+x),b+y,z) for x,y in arc(w*.163,ht,.021,4)]
                         for z,ht in [(-.205,.044),(-.17,.118),(.067,.148),(.178,.089)]])
        a.pad(body,(0,b+.077,-.021),(w*.684,.042,.358),.044,1,.013)
    seat_top=b+(.082 if bench else .099)
    shoulder=top-(.026 if bench else .149 if k in ('bell429','bell525') else .114)
    back=[(b+.052,.186,w*.89,.124),(b+.174,.183,w,.138),
          (b+.305,.219,w*.923,.121),(shoulder-.054,.246,w*.96,.112),
          (shoulder,.252,w*.882,.088)]
    a.loft(body if bench else edge,[[(x,y,z+v) for x,v in arc(width,thick,.046)]
                                   for y,z,width,thick in back])
    # Individual trim patterns: pressed rectangles / piping / diamond stitch /
    # transverse fabric channels / segmented offshore energy-attenuating pads.
    def pillow(lo,hi,offset,width,mat):
        rows=[]
        for t,u in [(0,.81),(.09,.975),(.24,1),(.76,1),(.93,.947),(1,.78)]:
            y=lo+t*(hi-lo)
            z=np.interp(y,[q[0] for q in back],[q[1]-q[3]/2 for q in back])
            rows.append([(x+offset,y,z+v-.012) for x,v in arc(width*u,.049*u,.023,4)])
        a.loft(mat,rows)
    if bench:
        for i in range(7):
            span=(shoulder-b-.092)/7
            pillow(b+.083+i*span,b+.082+(i+1)*span,0,w*.947,body)
        for j in range(4):
            a.pad(body,(0,b+.074,-.165+j*.081),(w*.953,.02,.081),.026,1,.008)
    elif k=='bell525':
        for s in SIDES:
            pillow(b+.091,b+.293,s*w*.168,w*.326,body)
            pillow(b+.296,shoulder-.019,s*w*.168,w*.326,body)
            a.pad(body,(s*w*.169,b+.097,-.05),(w*.329,.028,.282),.025,1,.011)
        a.box('bellMaroon',(0,b+.201,.255),(.014,.148,.012))
    else:
        pillow(b+.081,shoulder-.015,0,w*.697,body)
        if k=='bell429':
            for s in SIDES:
                for i in range(-2,3):
                    x=i*.039
                    for j in range(3):
                        y=b+.25+j*.072
                        z=float(np.interp(y,[q[0] for q in back],[q[1]-q[3]/2 for q in back]))-.038
                        a.rod('bellWheat',(x,y,z),(x+s*.039,y+.072,z+.012),.0017,5)
            for x in (-.088,0,.088):
                for z in (-.151,-.057,.037):
                    a.line('bellWheat',.0016,(x-.041,b+.099,z),(x,b+.099,z+.046),
                           (x+.041,b+.099,z),(x,b+.099,z-.046),(x-.041,b+.099,z))
        else:
            for j in range(3 if k=='bell505' else 5):
                a.box(edge,(0,b+.098,-.122+j*(.101 if k=='bell505' else .056)),(w*.593,.002,.003))
            for s in SIDES:
                seam=[(s*w*.323,y,z-t/2-.03) for y,z,width,t in back]
                a.line('bellWarm' if k=='bell505' else 'bellPearl',.003,*seam)
    if not bench:
        for s in SIDES:
            a.pin('bellSteel',s*.063,shoulder-.012,.25,.011,.087,1)
            if k=='bell429' and not crew:
                # Twin individually bushed stems and the turned release button.
                a.pin('bellGraphite',s*.063,shoulder-.011,.25,.021,.028,1)
                a.pin('bellPearl',s*.063,shoulder+.017,.25,.019,.008,1)
                a.pin('bellSteel',s*.063,shoulder+.005,.239,.006,-.013)
        hw=w*(.637 if k!='bell525' else .774)
        a.pad(edge,(0,top-.069,.245),(hw,.156,.128),.061,2,.029)
        a.pad(body,(0,top-.069,.198),(hw*.951,.142,.091),.056,2,.024)
        if k=='bell525':
            for s in SIDES:
                a.pad(body,(s*hw*.429,top-.069,.154),(.062,.145,.136),.03,0,.015)
    # Inertia-reel shoulder harnesses, buckle tangs and looped lap belts.
    for s in SIDES:
        single=bench or (k=='bell407' and not crew)
        if not single or s<0:
            sx=s*w*(.327 if single else .24)
            webbing(a,[(sx,shoulder-.022,.128),(sx,shoulder-.087,.125),
                       (sx*.924,b+.312,.094),(sx*.817,b+.177,.061),
                       (sx*.719,seat_top+.02,.028),(sx*.253,seat_top+.014,-.045)],.04)
            a.pad('bellGraphite',(sx,shoulder-.023,.158),(.068,.039,.061),.009)
            a.box('bellSteel',(sx,shoulder-.108,.115),(.049,.036,.017))
            a.box('bellBoot',(sx,shoulder-.106,.104),(.035,.014,.007))
        # Lap belt lies over the pan rather than disappearing into the cushion.
        a.loft('bellBelt', [[(s*x,y+dy,z+dz) for dy,dz in
               [(-.003,-.022),(.003,-.022),(.003,.022),(-.003,.022)]]
               for x,y,z in [(w*.472,b+.033,.024),(w*.455,seat_top+.014,-.022),
                              (w*.374,seat_top+.021,-.044),(.042,seat_top+.013,-.059)]])
        a.box('bellSteel',(s*.04,seat_top+.014,-.055),(.04,.022,.04))
    a.pin('bellGraphite',0,seat_top+.004,-.052,.036,.029,1)
    a.pin('bellSteel',0,seat_top+.033,-.052,.026,.006,1)
    a.box('red',(0,seat_top+.042,-.052),(.032,.009,.012))
    if crew:
        # Inboard lumbar wheel, front rail release, stowage pouch and reel.
        a.line('bellSteel',.009,(-.091,b-.049,-.181),(-.09,b-.056,-.24),
               (.09,b-.056,-.24),(.091,b-.049,-.181))
        a.pin('bellBoot',-.064,b-.056,-.24,.017,.128,0)
        for s in SIDES:
            a.pin('bellGraphite',s*w*.429,b+.172,.152,.044,s*.072*w,0)
            a.pin('bellSteel',s*w*.501,b+.172,.152,.019,s*.005,0)
        a.pad('bellBoot',(0,b+.324,.284),(w*.804,.286,.038),.03)
        a.pad('bellStone',(0,b+.299,.306),(w*.68,.203,.02),.017)
        a.pad(edge,(0,b+.259,.318),(w*.775,.163,.041),.021)
        a.box('bellSteel',(0,b+.335,.342),(w*.701,.009,.005))
        a.pad('bellGraphite',(0,shoulder-.043,.292),(.112,.079,.068),.013)
    return a


def seating(o,k,p):
    cache={}
    count=0
    def mount(x,z,w,facing=0,crew=False):
        nonlocal count
        if (w,crew) not in cache:
            cache[w,crew]=chair(k,p,w,crew)
        a=Parts()
        # Quarter turns make the outward-facing 412 aft pairs actual seats.
        u,v=cos(facing*pi/2),sin(facing*pi/2)
        for mat,(verts,tri) in cache[w,crew].groups.items():
            coords=np.asarray(verts)@np.array([[u,0,v],[0,1,0],[-v,0,u]])+[x,0,z]
            a.groups[mat]=coords,tri
        count+=1
        o.save(a,('Cabin crew seat ' if crew else 'Cabin seat ')+str(count))
    for s in SIDES:
        mount(s*p.c,.235,{'bell505':.397,'bell407':.376,'bell429':.389,
                          'bell412':.438,'bell525':.444}[k],crew=True)
    if k=='bell505':
        for x in (-.434,0,.434):
            mount(x,1.026,.415)
    elif k=='bell407':
        for s in SIDES:
            mount(s*.354,.938,.423,2)
        for x in (-.409,0,.409):
            mount(x,1.79,.394)
    elif k=='bell429':
        for x in (-.479,0,.479):
            mount(x,1.013,.463,2)
            mount(x,2.221,.463)
    elif k=='bell412':
        for x in (-.787,-.346,.346,.787):
            mount(x,1.161,.435)
        for i in range(-2,3):
            mount(i*.439,1.973,.432)
        for s in SIDES:
            for z in (2.598,3.059):
                mount(s*.643,z,.452,s)
    else:
        for i,z in enumerate((1.02,2.218,3.059,3.898)):
            for x in (-.781,-.265,.265,.781):
                mount(x,z,.503,2 if i==0 else 0)
    return count


def services(o,k,p):
    a=Parts()
    h,w=p.h,p.half
    def lamp(x,z,dx,dz):
        a.pad('bellSlate',(x,h-.009,z),(dx+.031,.028,dz+.032),.049,1)
        a.pad('lamp',(x,h-.026,z),(dx,.015,dz),.032,1)
    def vent(x,z,box=False):
        if box:
            a.pad('bellSlate',(x,h-.023,z),(.131,.047,.214),.021,1)
            a.box('bellBoot',(x,h-.047,z-.031),(.1,.007,.103))
            for j in range(5):
                a.box('bellStone',(x,h-.054,z-.071+j*.02),(.092,.013,.006))
            a.pin('lamp',x-.017,h-.046,z+.057,.021,-.009,1)
            a.box('bellPearl',(x+.033,h-.048,z+.058),(.017,.023,.047))
        else:
            for r,mat,t in [(.05,'bellGraphite',.013),(.041,'bellSteel',.026),
                            (.029,'bellInk',.031)]:
                a.pin(mat,x,h,z,r,-t,1)
            for j in (-1,0,1):
                a.box('bellPearl',(x+j*.013,h-.031,z),(.004,.009,.042))
            a.pin('bellSteel',x,h,z+.096,.033,-.017,1)
            a.pin('lamp',x,h-.014,z+.096,.022,-.009,1)
    def tiedown(x,z):
        a.pin('bellSteel',x,.004,z,.032,.008,1)
        a.pin('bellBoot',x,.012,z,.026,.003,1)
        a.line('bellPearl',.004,(x-.016,.016,z-.013),(x-.016,.016,z+.014),
               (x+.016,.016,z+.014),(x+.016,.016,z-.013))
    for s in SIDES:
        # VHF headset cables and grab loops at door posts.
        x=s*(p.crew-.087)
        a.line('bellGraphite',.012,(x,.824,.48),(x-s*.024,.884,.431),
               (x-s*.024,1.015,.431),(x,1.041,.48))
        a.pin('bellSteel',x,h-.032,.407,.025,.052,1)
        a.line('bellBelt',.005,(x,h-.031,.407),(x,h-.163,.382),
               (x,h-.183,.392),(x,h-.149,.413),(x,h-.08,.417))
        a.box('bellBoot',(x,h-.089,.413),(.026,.045,.022))
    if k=='bell505':
        lamp(0,.635,.222,.103)
        for s in SIDES:
            vent(s*.354,.659)
            for z in (.593,.818):
                tiedown(s*.526,z)
                tiedown(s*.178,z)
            a.box('bellSlate',(s*.222,.604,p.end-.053),(.028,.998,.058))
        # Bulkhead access panel below roof and electronics enclosure.
        a.pad('bellBoot',(0,1.196,p.end-.039),(.586,.162,.071),.039)
        for j in range(6):
            a.box('bellSlate',(0,1.154+j*.017,p.end-.077),(.478,.009,.005))
        for x in (-.433,0,.433):
            a.box('bellGraphite',(x,.822,1.321),(.251,.56,.047))
            for s in SIDES:
                a.box('bellSteel',(x+s*.117,.742,1.288),(.022,.772,.043))
    elif k=='bell407':
        # Aft-facing seats straddle the narrow cabinet between the seat backs.
        a.pad('bellTeal',(0,.262,.855),(.254,.519,.465),.037,1)
        a.pad('bellMist',(0,.543,1.045),(.241,.085,.577),.042,1,.017)
        for s in SIDES:
            a.pin('bellSteel',s*.055,.583,1.252,.048,.007,1)
            a.pin('bellInk',s*.055,.590,1.252,.042,.002,1)
            # Stepped liners and a narrow chrome rim on the drinks shelf.
            a.pin('bellPearl',s*.055,.592,1.252,.043,.003,1)
            a.pin('bellBoot',s*.055,.595,1.252,.039,.002,1)
            a.pin('bellGraphite',s*.055,.597,1.252,.029,.001,1)
            a.rod('bellTeal',(s*.109,.585,.857),(s*.109,.585,1.266),.004)
            a.box('bellSlate',(s*.369,h-.011,1.34),(.166,.029,1.483))
            for z in (.93,1.48):
                vent(s*.369,z)
            tiedown(s*.519,1.359)
        a.pad('bellTeal',(0,.589,1.078),(.175,.011,.186),.022,1)
        a.pad('bellGraphite',(0,.595,1.078),(.151,.005,.159),.014,1)
        for j in range(3):
            a.box('bellGraphite',(0,.32+j*.052,1.09),(.172,.008,.017))
        lamp(0,1.382,.109,.375)
        for j in range(4):
            a.box('bellTeal',(0,1.06+.022*j,p.end-.05),(.424,.009,.012))
    elif k=='bell429':
        # Shoulder rails, broad central duct with alternating reading spots.
        for s in SIDES:
            a.pad('bellGraphite',(s*.462,h-.018,1.59),(.16,.044,1.862),.067,1)
            a.pad('bellWarm',(s*.319,h-.014,1.59),(.051,.044,1.714),.023,1)
            for z in (1.185,1.916):
                vent(s*.462,z)
            # Club seats use transverse floor tracks, two per row.
            for z in (1.013+s*.147,2.221+s*.147):
                a.box('bellSteel',(0,.006,z),(1.428,.008,.029))
                a.box('bellInk',(0,.011,z),(1.395,.004,.011))
                for n in range(-16,17):
                    a.box('bellStone',(n*.042,.013,z),(.012,.002,.009))
            a.pad('bellGraphite',(s*.471,1.108,p.end-.044),(.332,.118,.045),.041)
            for j in range(9):
                a.box('bellSteel',(s*.471+.026*(j-4),1.108,p.end-.07),(.011,.068,.006))
        vent(0,1.065)
        vent(0,2.061)
        lamp(0,1.655,.311,.502)
        a.pad('bellSlate',(0,.007,1.624),(1.247,.006,.621),.072,1)
        a.pad('bellBelt',(0,.011,1.624),(1.178,.005,.55),.067,1)
        for x in (-.58,.58):
            tiedown(x,1.609)
    elif k=='bell412':
        # Transmission tunnel between the outer-facing two-place benches.
        a.loft('bellPearl', [[(x,y+.66,z) for x,y in arc(width,ht,.087)]
                             for z,width,ht in [(2.323,.58,1.231),(2.448,.701,1.318),
                                                (3.372,.705,1.32)]])
        a.pad('bellNavy',(0,1.207,2.309),(.493,.118,.045),.031)
        for j in range(9):
            a.box('bellSteel',((j-4)*.044,1.205,2.284),(.021,.058,.009))
        for s in SIDES:
            for z in (1.16,1.95,2.766):
                vent(s*.727,z,True)
                a.pad('bellStone',(s*.454,h-.012,z),(.242,.032,.453),.026,1)
                a.pad('bellInk',(s*.454,h-.027,z),(.172,.012,.342),.015,1)
                for j in range(9):
                    a.box('bellPearl',(s*.454,h-.037,z+(j-4)*.036),(.161,.018,.012))
            for z in (.942,1.793):
                pts=[(s*.961,h-.097+.08*cos(t),z+.076*sin(t))
                     for t in np.linspace(0,2*tau,25)]
                a.line('bellGraphite',.004,(s*.961,h,z),*pts,(s*.961,h-.21,z))
                a.box('bellBoot',(s*.961,h-.223,z),(.023,.059,.028))
            for z in (.825,1.598,2.32,3.032):
                tiedown(s*1.121,z)
            a.pad('bellNavy',(s*.362,.799,2.852),(.043,.882,.937),.068,0)
        for z in (1.09,1.871):
            lamp(0,z,.218,.279)
        # Retained extinguisher under the RH forward bench.
        a.pin('red',.721,.169,.986,.062,.315,0)
        a.pin('bellSteel',1.026,.169,.986,.026,.08,0)
        a.box('bellBoot',(1.088,.193,.986),(.049,.062,.024))
        for x in (.767,.981):
            a.pin('bellSteel',x,.169,.986,.065,.021,0)
        a.box('lamp',(.866,.17,.926),(.139,.055,.008))
    else:
        for s in SIDES:
            # Four quick-release rails per half and paired cabin service units.
            for x in (.101,.443,.596,.956):
                a.box('bellSteel',(s*x,.007,2.452),(.023,.008,3.565))
                a.box('bellInk',(s*x,.012,2.452),(.01,.003,3.546))
                for j in range(35):
                    a.box('bellPearl',(s*x,.014,.743+.101*j),(.012,.002,.006))
            for z in (1.269,1.946,2.819,3.682):
                for x in (.279,.753):
                    vent(s*x,z,True)
            for z in (1.382,2.472,3.568):
                lamp(s*.506,z,.189,.587)
            for z in (.811,2.294,3.428):
                x=s*.909
                a.line('bellSlate',.014,(x,h-.03,z),(x,h-.127,z+.051),
                       (x,h-.127,z+.252),(x,h-.03,z+.308))
            # Curved inboard return of each crew seat track.
            for d in (-.12,.12):
                a.line('bellPearl',.009,*[(s*(p.c+d-.209*(1-cos(t))),.019,
                                            .357+.199*sin(t)) for t in np.linspace(0,1.41,10)])
        a.pad('bellSea',(0,h-.021,2.45),(.226,.048,3.428),.084,1)
        for i in range(9):
            z=.975+i*.37
            a.box('bellSteel',(0,h-.049,z),(.163,.009,.018))
    o.save(a,'Cabin passenger services')


def cameras(o,k,p):
    labels=[]
    def view(eye,target,fov,zh,en,ja):
        o.view(eye,target,fov)
        labels.append([zh,en,ja])
    y=min(1.091,p.h-.184)
    c=p.c
    view([0,y,.427],[0,.622,-.461],78,'駕駛艙全景','Flight deck','操縦室全景')
    view([c,y,.242],[c*.615,.731,-.527],68,'右座駕駛','Pilot · right','右操縦席')
    view([-c,y,.236],[-c*.57,.694,-.524],71,'左座駕駛','Copilot · left','左操縦席')
    if k=='bell525':
        view([.571,.966,.22],[.536,.507,-.102],78,
             '側置飛控與觸控台','Side sticks and touch controllers','サイドスティックとタッチパネル')
    else:
        view([.091,.859,.202],[c*.462,.276,-.172],79,
             '週期桿與總距桿','Cyclic and collective','サイクリックとコレクティブ')
    centre=p.brow+{'bell407':.351,'bell429':.388,'bell412':.482,'bell505':.26,'bell525':.315}[k]
    view([0,p.h-.525,.304],[0,p.h-.048,centre],67,
         '頂板與電源','Overhead and power','オーバーヘッドと電源')
    if k=='bell505':
        view([0,.898,.549],[0,.671,1.233],85,
             '後壁三座','Three bulkhead seats','後壁の三席')
        view([0,.981,.912],[0,.672,-.215],82,
             '後座前望','Forward from the rear','後席から前方')
        view([.373,.89,.826],[-.701,.572,.913],78,
             '左後鉸門','Left rear door','左後部ドア')
        view([0,.704,.761],[-.375,.011,.684],74,
             '平地板與繫留環','Flat floor and tie-downs','平床と係留金具')
    elif k=='bell407':
        view([0,.922,1.198],[0,.627,1.918],79,
             '後排三座','Rear bench','後列の三席')
        view([0,.946,1.795],[0,.589,1.001],83,
             '後向雙席與杯架','Rear-facing pair and cupholders','後ろ向き二席とカップホルダー')
        view([.367,.852,1.436],[-.665,.552,1.339],79,
             '左側雙扇門','Left double door','左の両開きドア')
        view([-.113,.831,-.024],[0,.844,-.49],56,
             '備用空速表與高度表','Backup airspeed and altimeter','予備対気速度計と高度計')
    elif k=='bell429':
        view([0,.942,1.086],[0,.619,2.353],76,
             '對坐客艙後排','Club cabin · aft row','対面客室の後列')
        view([-.558,1.021,1.945],[.175,.544,1.069],76,
             '向後座席','Aft-facing row','後ろ向きの列')
        view([.42,.893,1.603],[-.75,.584,1.489],77,
             '延伸門與滑門','Extension and sliding door','補助扉とスライドドア')
        view([-.379,.514,1.621],[.164,1.19,1.772],76,
             '閱讀燈與送風口','Reading lights and air outlets','読書灯と吹出口')
    elif k=='bell412':
        view([0,1.186,.636],[0,.579,1.677],82,
             '前向四席與五席','Rows of four and five','前向きの四席と五席')
        view([1.091,.972,2.463],[.592,.643,2.941],86,
             '傳動箱旁外向席','Transmission-side seats','トランスミッション脇の外向き席')
        view([.214,1.168,1.637],[1.199,.693,1.791],79,
             '雙窗大滑門','Twin-window slider','二窓式スライドドア')
        view([.523,.388,.681],[.879,.168,1.012],74,
             '長椅下方滅火器','Underseat extinguisher','座席下の消火器')
    else:
        view([0,1.012,1.091],[0,.634,2.382],82,
             '海上運輸客艙','Offshore transport cabin','洋上輸送客室')
        view([.613,1.033,2.119],[-.235,.639,.887],80,
             '首排後向四席','Four rear-facing seats','後ろ向きの四席')
        view([.484,.911,1.609],[-1.09,.598,1.665],79,
             '前鉸門與後滑門','Hinged entry and aft slider','前開き扉と後方スライドドア')
        view([.21,.303,3.429],[-.142,.172,3.842],74,
             '最後排與救生衣袋','Last row and vest pouches','最後列と救命胴衣収納')
    if k=='bell505':
        view([.028,.309,.533],[.433,.249,1.291],57,
             '後座吊架','Aft seat brackets','後席取付金具')
    elif k=='bell407':
        view([-.211,.94,1.491],[0,.568,1.164],48,
             '中央扶手與杯架','Centre armrest and cups','中央肘掛けとカップホルダー')
    elif k=='bell429':
        view([.143,.833,.019],[.102,.756,-.485],46,
             '備用儀表列','Standby instruments','予備計器列')
    elif k=='bell412':
        view([-.162,.233,1.504],[-.561,.154,2.02],57,
             '長椅底架','Bench bracing','ベンチの脚組み')
    else:
        view([.074,.846,.089],[0,.495,-.406],53,
             '觸控台與旋鈕','Touch controllers','タッチパネルとノブ')
    return labels


def build(o,k):
    p=BELL[k]
    canopy(o,k,p)
    doors(o,k,p)
    panel(o,k,p)
    pedestal(o,k,p)
    overhead(o,k,p)
    controls(o,k,p)
    count=seating(o,k,p)
    services(o,k,p)
    return dict(suite=p.suite,deck=p.deck,engines=1 if k in ('bell505','bell407') else 2,
                width=2*p.half,height=p.h,seats=count,labels=cameras(o,k,p))
