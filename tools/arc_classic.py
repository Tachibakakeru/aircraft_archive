"""Early jet flight decks with representative passenger or freight sections.

Metres, starboard / up / aft. Photos and the limits of each fit in
models/blender/arc-classic.md. No exterior or data files are written here.
"""
from math import cos, sin, pi, tau, radians
from typing import NamedTuple

import numpy as np

from executive_interiors import PALETTE, Parts, arc
from ga_jet import ring, strip, trim
from cabin_decks import MD_MIXED
from rotor_interiors import shoulder_webbing

PALETTE.update(
    acDuck=(.146,.347,.373), acLake=(.06,.142,.175), acMist=(.313,.425,.445),
    acCoal=(.037,.044,.052), acPlate=(.138,.17,.213), acSteel=(.245,.268,.29),
    acViolet=(.052,.067,.176), acSlate=(.084,.119,.203), acSeam=(.15,.19,.252),
    acNavy=(.015,.031,.072), acMarine=(.031,.073,.217), acBlue=(.026,.115,.376),
    acIvory=(.854,.822,.753), acCream=(.719,.649,.489), acNut=(.239,.101,.06),
    acStrap=(.074,.073,.072), acFelt=(.236,.222,.2), acPearl=(.69,.688,.65),
    acFlame=(.671,.127,.048), acOchre=(.667,.354,.069), acMilk=(.936,.938,.86),
    acFlax=(.518,.456,.344), acSignal=(.865,.067,.013), acCitrus=(.89,.698,.039),
    acAmber=(.932,.336,.047), acGlow=(.955,.822,.447), acSpring=(.05,.654,.138),
    acIce=(.415,.525,.611), acGreen=(.06,.196,.113), acBurgundy=(.356,.037,.057),
    acBlack=(.008,.011,.015), acWalnut=(.177,.075,.028), acAlum=(.532,.57,.603)
)
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
BOTH=(-1,1)


class Fit(NamedTuple):
    deck: str
    suite: str
    engines: int
    # Half beam at windscreen, seat rail, deck height, centre windshield half
    # width, corner post, rear edge of sliding pane, rake, aft bulkhead.
    shell: tuple
    plate: str
    trim: str
    seat: str
    width: float
    height: float
    windows: int
    # Longitudinal pitch, opening, height, corner radius, centre above carpet.
    pane: tuple


FITS={
    'b707':Fit('707-320','707 analogue',4,(1.274,.587,1.938,0,.739,.076,.354,2.231),
               'acSteel','acPearl','acSlate',3.54,2.192,10,(.508,.254,.349,.092,1.149)),
    'b727':Fit('727-200','727 analogue',3,(1.282,.56,1.951,0,.782,.168,.376,2.061),
               'acPlate','shell','acViolet',3.56,2.11,11,(.508,.247,.356,.099,1.124)),
    'dc9':Fit('DC-9-30','DC-9 analogue',2,(1.206,.597,1.884,.293,.937,.214,.317,1.549),
              'acDuck','acMist','acLake',3.142,2.057,8,(.559,.259,.334,.079,1.108)),
    'md80':Fit('MD-82','MD-80 EFIS',2,(1.212,.599,1.896,.296,.937,.21,.323,1.653),
               'acSteel','acPearl','acCoal',3.142,2.057,11,(.559,.265,.343,.095,1.102)),
    'concorde':Fit('Concorde 102','Concorde analogue',4,(1.046,.471,1.811,0,.679,.041,.529,2.296),
                   'acSteel','acPlate','suede',2.63,1.96,15,(.344,.102,.178,.048,1.086)),
}


def transfer(a,b,fn):
    """Place a locally authored subassembly. Only proper rotations here."""
    for m,(points,faces) in b.groups.items():
        vs,fs=a.groups[m]
        off=len(vs)
        vs.extend(fn(*v) for v in points)
        fs.extend(tuple(off+i for i in tri) for tri in faces)


def stem(a,mat,x,y,z,r,d,n=10):
    a.rod(mat,(x,y,z),(x,y,z+d),r,n)


def mark(a,mat,x,y,z,tilt,length,width):
    """Short radial inlay, extruded to hold up in grazing views."""
    cs,sn=cos(tilt),sin(tilt)
    a.loft(mat,[[(x+cs*u-sn*v,y+sn*u+cs*v,t)
                 for u,v in ((0,-width),(length,-width),(length,width),(0,width))]
                for t in (z,z+.0009)])


def instrument(a,x,y,z,r,angle=1.19,scale='ivory',ticks=8):
    # z is the fascia. Concentric parts share a centre, not a front plane.
    n=20 if r>.032 else 14
    stem(a,'bezel',x,y,z,r,.009,n)
    stem(a,'acBlack',x,y,z+.009,r*.886,.002,n)
    ring(a,'acAlum',(x,y,z+.0096),r*.966,r*.908,2,n)
    for i in range(ticks):
        t=3.97-4.83*i/(ticks-1)
        mark(a,scale if i!=ticks-1 else 'acSignal',x+r*.693*cos(t),
             y+r*.693*sin(t),z+.0114,t,r*.15,r*.025)
    mark(a,'acMilk',x-.116*r*cos(angle),y-.116*r*sin(angle),z+.0125,angle,.806*r,r*.027)
    if r>.033:
        stem(a,'alloy',x,y,z+.013,r*.083,.003,8)
        a.box('acPlate',(x,y-r*.403,z+.012),(r*.582,.007,.0014))


def live(o,a,kind,x,y,r,z=-.632,square=False):
    """Keep the cover glass just forward of its ring."""
    side=r*2
    trim(a,'acCoal',(x,y,z+.005),(side+.017,side+.017,.011),.011)
    if square:
        trim(a,'ink',(x,y,z+.013),(side+.006,side+.006,.009),.009)
    else:
        stem(a,'ink',x,y,z+.011,r+.005,.009,28)
        ring(a,'acAlum',(x,y,z+.021),r+.003,r+.001,2,28)
    for dx in BOTH:
        for dy in BOTH:
            stem(a,'alloy',x+(r+.001)*dx,y+(r+.001)*dy,z+.011,.0023,.002,6)
    o.displays.append(dict(kind=kind,centre=[x,y,z+.022],w=side,h=side))


def rotary(a,x,y,z,r=.013,angle=.9):
    stem(a,'bezel',x,y,z,1.225*r,.006)
    stem(a,'acPearl',x,y,z+.006,r,.015,12)
    mark(a,'acCoal',x,y,z+.0211,angle,.91*r,.0014)


def flag(a,x,y,z,mat,w=.029,h=.016):
    a.box('bezel',(x,y,z+.003),(w+.004,h+.004,.007))
    a.box(mat,(x,y,z+.007),(w,h,.004))
    a.box('ivory',(x,y,z+.009),(w*.61,.002,.001))


def row(a,x,y,z,n,spacing,mode='toggle'):
    for i in range(n):
        v=x+(i-(n-1)/2)*spacing
        if mode=='toggle':
            stem(a,'bezel',v,y,z,.009,.005,8)
            a.rod('acPearl',(v,y,z+.005),(v,y+(.009 if i%3 else -.009),z+.024),.0036,6)
            a.box('acMilk',(v,y+.018,z+.001),(.014,.002,.0016))
        elif mode=='knob':
            rotary(a,v,y,z,.011,i*.83)
        elif mode=='breaker':
            stem(a,'bezel',v,y,z,.009,.016,8)
            a.box('acPearl',(v,y-.014,z+.001),(.014,.002,.0017))
        else:
            flag(a,v,y,z,mode,spacing*.76,.013)


def plate(a,x,y,z,w,h,mat):
    trim(a,mat,(x,y,z-.006),(w,h,.012),.009)
    for dx in BOTH:
        for dy in BOTH:
            stem(a,'alloy',x+dx*(w*.5-.01),y+dy*(h*.5-.01),z,.003,.002,6)


def engine_index(a,x,y,z,n):
    """Engraved engine indices follow the centre stack and station panels."""
    shapes={1:[(-.27,.25),(0,.5),(0,-.5)],
            2:[(-.32,.29),(-.19,.5),(.21,.5),(.32,.27),(-.32,-.5),(.32,-.5)],
            3:[(-.31,.5),(.31,.5),(0,.066),(.25,.026),(.32,-.196),(.198,-.5),(-.32,-.5)],
            4:[(.2,-.5),(.2,.5),(-.32,-.168),(.338,-.168)]}
    a.box('acBlack',(x,y,z+.002),(.033,.021,.004))
    a.line('acMilk',.0011,*[(x+.014*u,y+.014*v,z+.0048) for u,v in shapes[n]])


def boeing(o,k,s,a):
    four=k=='b707'
    # A separate flight director panel, central annunciators, and a much
    # narrower three-engine stack on the 727. Basic T is mirrored by station.
    center=.379 if four else .337
    plate(a,0,.854,-.632,center*2,.46,s.plate)
    for side in BOTH:
        x=side*s.shell[1]
        plate(a,side*(.726 if four else .695),.819,-.632,.676 if four else .688,.483,s.plate)
        live(o,a,'attitude',x,.943,.067 if four else .073)
        live(o,a,'hsi',x,.776,.068)
        for i,(dx,y,r) in enumerate([(-.149,.948,.058),(.146,.949,.059),
                                      (-.141,.788,.053),(.142,.797,.05),
                                      (.257,.932,.044),(.266,.791,.045)]):
            u=x+(dx if side<0 else -dx)
            if abs(dx)>.23:
                u=x+side*(dx+.041)
            instrument(a,u,y,-.632,r,2.518-.491*i,ticks=12)
        row(a,x,.636,-.63,5,.05,'knob')
        row(a,side*.935,.679,-.632,4,.04,'acLake')
        if four:
            for y in (.62,.738,.874,.989):
                rotary(a,side*.991,y,-.632,.015)
        else:
            trim(a,'acCoal',(side*.853,.611,-.621),(.264,.069,.021),.008)
            row(a,side*.854,.61,-.609,6,.037)
            a.box('acSignal',(side*.839,1.064,-.568),(.069,.026,.069))
        flag(a,side*.488,1.046,-.631,'acAmber',.054,.018)
    # Five rows and a pair of flap indicators, versus the JT8D group.
    r=.036 if four else .037
    for j in range(s.engines):
        x=(j-(s.engines-1)/2)*(.092 if four else .098)-(.035 if four else .019)
        live(o,a,'engine'+str(j+1),x,1.008,r)
        for m in range(4):
            instrument(a,x,.926-m*.084,-.632,r+.001,2.62-.433*m+.047*j,
                       'acMilk' if m!=2 else 'acIce',10)
        engine_index(a,x,1.066,-.631,j+1)
        for line in range(4):
            # White scale inlays and short amber/red sectors, offset from
            # the pointer plane. These are illustrative, not calibrated limits.
            y=.926-line*.084
            for t0,t1,col in ((-.08,.52,'acAmber'),(-.79,-.26,'acSignal')):
                a.line(col,.0011,*[(x+r*.867*cos(t),y+r*.867*sin(t),-.62)
                     for t in np.linspace(t0,t1,6)])
    if o.id=='b704':
        # Customer instrument scale markers on the Conway installation.
        for x in (-.173,-.081,.011,.103):
            for m in range(3):flag(a,x+.032,.947-.084*m,-.586,'acOchre',.009,.011)
    if four:
        instrument(a,-.293,.962,-.632,.051,1.61)
        instrument(a,-.294,.823,-.632,.052,2.18)
        row(a,-.288,.701,-.632,3,.039,'acAmber')
        for y in (.799,.893):
            instrument(a,.205,y,-.632,.037,1.55)
        trim(a,'acPearl',(0,1.14,-.561),(.587,.071,.057),.027)
        for j in range(4):
            flag(a,(j-1.5)*.116,1.141,-.532,'acBurgundy',.071,.044)
        trim(a,'jetIron',(0,.543,-.565),(.562,.147,.134),.018)
        trim(a,'acAmber',(0,.548,-.49),(.182,.108,.014),.034)
        for side in BOTH:
            for dz in (-.035,.035):
                rotary(a,side*.176,.545+dz,-.497,.016)
                rotary(a,side*.237,.545+dz,-.497,.011)
    else:
        live(o,a,'standby',-.254,.96,.049,square=True)
        instrument(a,-.255,.821,-.632,.049,.91)
        instrument(a,.166,.907,-.632,.039,2.431)
        row(a,.208,.702,-.632,4,.041,'acLake')
        trim(a,'acPlate',(0,1.118,-.544),(.826,.084,.089),.022)
        row(a,0,1.121,-.498,7,.064,'knob')
        for side in BOTH:
            flag(a,.313*side,1.118,-.499,'acAmber',.112,.033)
        trim(a,'acPlate',(0,.542,-.566),(.511,.141,.136),.021)
        trim(a,'ink',(0,.547,-.489),(.223,.104,.015),.017)
        for j in range(2):
            row(a,-.172,.527+.045*j,-.497,3,.041,'knob')
            row(a,.174,.527+.045*j,-.497,3,.041)
    return (.307,.897) if four else (.269,.903)


def md_guidance(a,x,digits):
    """Recessed selector windows. Values illustrate the mode panel at rest."""
    trim(a,'bezel',(x,1.139,-.527),(.103,.033,.009),.006)
    a.box('acBlack',(x,1.139,-.521),(.095,.026,.004))
    for j,digit in enumerate(digits):
        cx=x+(j-(len(digits)-1)/2)*.015
        for i,(dx,dy) in enumerate(((0,1),(1,.5),(1,-.5),(0,-1),(-1,-.5),(-1,.5),(0,0))):
            if int('3f 06 5b 4f 66 6d 7d 07 7f 6f'.split()[int(digit)],16)&(1<<i):
                a.box('acAmber',(cx+dx*.005,1.139+dy*.0093,-.518),
                      (.0015,.0076,.0014) if dx else (.009,.0015,.0014))


def md90_pack(o,a):
    # MD-90 Flight Deck photograph: one engine panel with twin arc columns,
    # a narrow system display and a separate fuel diagram to its right.
    trim(a,'acPlate',(-.028,.845,-.628),(.224,.412,.008),.015)
    trim(a,'acBlack',(-.028,.832,-.621),(.201,.364,.007),.018)
    # A single texture for the four lower arcs. Keep a 3D, unpowered
    # instrument face under the texture for the stand-alone GLB and Blend.
    o.displays.append(dict(kind='mdEis',centre=[-.028,.835,-.610],w=.192,h=.172))
    def unmeasured(x,y,z,spacing=.009):
        for j in (-1,0,1):
            a.box('acAlum',(x+spacing*j,y,z),(spacing*.65,.0016,.0008))
    for x in (-.081,.025):
        for y in (.88,.79):
            stem(a,'acCoal',x,y,-.617,.038,.002,36)
            for m in range(41):
                t=4.09-5.05*m/40
                mark(a,'acSignal' if m>35 else 'acMilk',x+.034*cos(t),y+.034*sin(t),
                     -.614,t+pi,.006 if m%5==0 else .003,.00072)
            stem(a,'alloy',x,y,-.614,.0028,.0015)
            unmeasured(x,y-.026,-.612)
            a.box('acNavy',(x,y-.026,-.614),(.034,.014,.002))
        trim(a,'acSlate',(x,.706,-.615),(.058,.039,.005),.004)
        a.box('acBlack',(x,.706,-.611),(.052,.033,.004))
        unmeasured(x,.706,-.608,.012)
        stem(a,'alloy',x,.652,-.623,.007,.005)
    trim(a,'acCoal',(.15,.842,-.626),(.124,.401,.013),.012)
    for j in range(6):
        y=.994-j*.058
        a.box('acBlack',(.15,y,-.616),(.102,.052,.007))
        a.box('acPearl',(.15,y+.012,-.611),(.031,.002,.001))
        for side in BOTH:
            a.box('acNavy',(.15+side*.023,y-.007,-.611),(.033,.014,.002))
            unmeasured(.15+side*.023,y-.007,-.609)
    trim(a,'acPlate',(.27,.917,-.628),(.106,.144,.009),.012)
    for i in range(2):
        for j in range(3):
            flag(a,.251+.036*i,.956-.036*j,-.623,'acFlax',.028,.027)
    trim(a,'acCoal',(.276,.742,-.628),(.121,.182,.011),.013)
    for x,y in ((.243,.791),(.309,.791),(.276,.756)):
        a.box('acAlum',(x,y,-.621),(.056,.036,.004))
        a.box('ink',(x,y,-.618),(.052,.032,.004))
        unmeasured(x,y,-.615,.012)
    for side in BOTH:
        rotary(a,.276+.035*side,.685,-.621,.009)


def douglas(o,k,s,a):
    md=k=='md80'
    efis=md and o.id not in ('md81','md83')
    eis=o.id=='md90'
    # DC-9 has the three frontal windshield panes. The glareshield follows
    # the pedestal width, with flight guidance windows on the later MD panel.
    plate(a,0,.853,-.632,.807,.422,s.plate)
    for side in BOTH:
        x=side*s.shell[1]
        plate(a,side*.711,.829,-.632,.596,.461,s.plate)
        if efis:
            live(o,a,'pfd',x,.945,.067,square=True)
            live(o,a,'nav',x,.775,.067,square=True)
            for i in range(3):
                instrument(a,x+side*.147,.976-.128*i,-.632,.05,i*.54+1.61)
                instrument(a,x-side*.129,.962-.126*i,-.632,.042,2.43-.31*i)
            flag(a,x+.097*side,1.035,-.631,'acGreen',.103)
            row(a,side*.877,.701,-.632,4,.039,'knob')
            row(a,x,.647,-.632,6,.034,'acBlack')
        else:
            live(o,a,'attitude',x,.944,.066)
            live(o,a,'hsi',x,.791,.065)
            for j,(dx,v,r) in enumerate([(-.135,.944,.052),(-.139,.802,.048),
                                         (.136,.945,.056),(.139,.799,.049),
                                         (.248,.945,.036),(.253,.806,.04)]):
                u=x+dx*side
                instrument(a,u,v,-.632,r,2.481-.38*j,ticks=11)
                # Half divisions and paired index bugs on the two larger
                # flight instruments. Keep the card behind the needle.
                if r>=.048:
                    for i in range(10):
                        t=3.97-4.83*(i+.5)/10
                        mark(a,'acMilk',u+.764*r*cos(t),v+.764*r*sin(t),
                             -.6207,t,.076*r,.011*r)
                    for t in (.82,2.16):
                        mark(a,'acOchre',u+.902*r*cos(t),v+.902*r*sin(t),
                             -.619,t,.096*r,.03*r)
            row(a,x,.659,-.632,5,.049)
            row(a,side*.885,.68,-.632,3,.049,'knob')
            flag(a,x,1.037,-.632,'ink',.127,.023)
        for y in (.85,.923,.989):
            rotary(a,side*.929,y,-.631,.011)
        for i,m in enumerate(('acAmber','acBurgundy')):
            flag(a,side*(.737+.087*i),1.097,-.54,m,.069,.028)
    if eis:
        md90_pack(o,a)
    for i,x in enumerate((-.081,.025) if efis else (-.07,.041)):
        live(o,a,'engine'+str(i+1),x,.972,.038,square=eis)
        if md:engine_index(a,x,1.036,-.623 if eis else -.631,i+1)
        if not eis:
            for j in range(3):
                instrument(a,x,.88-j*.093,-.632,.042,2.461-j*.288,ticks=10)
    if efis:
        round_adi=o.id in ('md87','md90')
        live(o,a,'attitude' if round_adi else 'standby',-.295,.956,.047,square=not round_adi)
        instrument(a,-.295,.811,-.632,.053,1.58)
        if not eis:
            for i in range(3):
                instrument(a,.131,.973-.094*i,-.632,.041,1.27-i*.35)
            trim(a,'acBlack',(.232,.842,-.623),(.103,.292,.023))
            for i in range(6):
                if o.id=='md88':
                    for dx in BOTH:flag(a,.232+.021*dx,.951-i*.043,-.611,'acPlate',.031,.026)
                else:flag(a,.232,.951-i*.043,-.611,'acAmber',.072,.018)
        for j in range(5):
            flag(a,-.192,.956-.056*j,-.632,'acCoal',.05,.035)
    else:
        # Backup horizon on the DC-9 is a small round gyro above the
        # two standby dials, not the electronic standby screen of the MD.
        live(o,a,'attitude',-.311,.951,.043)
        for i,x in enumerate((-.07,.041),1):
            if not md:engine_index(a,x,1.041,-.631,i)
            for j in range(3):
                y=.88-j*.093
                for n in range(9):
                    t=3.97-4.83*(n+.5)/9
                    mark(a,'acPearl',x+.031*cos(t),y+.031*sin(t),-.6206,t,.003,.00048)
                for n in range(6):
                    t=.48-n*.094
                    mark(a,'acGreen',x+.026*cos(t),y+.026*sin(t),-.6206,t,.002,.00145)
        # Port lamp column stays outboard of the round bezels. The
        # starboard group stops below the gear selector's recessed slot.
        for x,n in ((-.371,5),(.345,3)):
            for j in range(n):
                flag(a,x,.681+.043*j,-.63,'acCoal' if j!=2 else 'acBurgundy',.036,.026)
        # Two columns left of the EPR gauges, clear of the slat lights.
        for j in range(6):
            for dx in (-.017,.017):
                flag(a,-.19+dx,.951+.011*j,-.611,'acBlack',.026,.006)
        for i,x in enumerate((-.303,-.197,.144,.246)):
            for j in range(4 if i>1 else 2):
                instrument(a,x,.694+j*.092,-.632,.04,1.812+j*.35-i*.28)
        trim(a,'alloy',(-.19,.963,-.622),(.076,.141,.021))
        row(a,-.193,.919,-.611,2,.029)
    trim(a,'acCoal',(0,1.124,-.573),(1.127 if md else .934,.106,.084),.021)
    for i in range(5 if md else 3):
        x=(i-(2 if md else 1))*(.198 if md else .268)
        if md:
            md_guidance(a,x,('11800','145','270','03000','11800')[i])
            for j in range(9):
                t=3.94-j*.59
                mark(a,'acPearl',x-.074+.023*cos(t),1.123+.023*sin(t),-.531,t,.003,.00077)
        else:flag(a,x,1.139,-.531,'ink',.094,.029)
        rotary(a,x-.074,1.123,-.532,.017)
        row(a,x,1.093,-.53,3,.031,'acPlate')
    # Weather radar and the radio blocks, with an additional CDU on MD-82.
    trim(a,s.plate,(0,.548,-.551),(.741,.157,.16),.015)
    if eis:
        o.display(a,'keys',-.166,.552,-.44,.177,.113)
        trim(a,'acBlack',(0,.553,-.463),(.143,.112,.018),.01)
        for side in BOTH:
            for y in (.529,.572):rotary(a,side*.043,y,-.452,.011)
    else:
        wx=-.067 if efis else -.037 if o.id=='md83' else 0
        trim(a,'acBlack',(wx,.545,-.464),(.189,.134,.016),.026)
        for i in range(2):
            row(a,-.273,.518+i*.055,-.471,3,.054,'knob')
        if md:
            for r in (.032,.056,.08):
                a.line('acDuck',.00092,*[(wx+r*sin(i*.059),.508+r*cos(i*.059),-.454) for i in range(-20,21)])
            for side in BOTH:rotary(a,wx+side*.076,.501,-.455,.007)
    if md and o.id!='md81':
        o.display(a,'keys',.166,.552,-.44,.177,.113)
        for i in range(3):
            row(a,.313,.512+.036*i,-.47,3,.023,'acPlate')
    else:
        # Short-stack radio fit on early deliveries. The -40 reference
        # cockpit has the later green navigation unit alongside the radar.
        if o.id in ('dc94','dc95'):
            plate(a,.224,.549,-.462,.224,.141,'acPlate')
            trim(a,'acBlack',(.176,.558,-.456),(.104,.093,.012),.007)
            for j in range(5):
                for i in range(2):
                    a.box('acGreen',(.151+i*.051,.59-.015*j,-.449),
                          (.034 if j%2 else .023,.003,.001))
            for i in range(4):
                for j in range(6):
                    a.box('acCoal',(.243+.023*i,.504+.018*j,-.457),(.019,.014,.012))
                    a.box('acIvory',(.243+.023*i,.504+.018*j,-.450),(.006,.002,.002))
        else:
            for i in range(3):
                row(a,.215,.512+.043*i,-.47,5,.042,'acCoal' if i!=1 else 'knob')
        for side in BOTH:
            rotary(a,side*.066,.5,-.455,.011)
            for j in range(4):
                a.box('acIvory',(side*.083,.555+.012*j,-.455),(.006,.002,.002))
    if k=='dc9':
        # Twin analogue instrument panels, individual retainers, bugs on
        # the EPR bezels and the discrete leading-edge status block.
        for side in BOTH:
            for x in (.429,.983):
                for y in (.622,1.018):
                    a.pin('acAlum',side*x,y,-.624,.006,.005,2)
                    a.box('acCoal',(side*x,y,-.621),(.008,.002,.002))
            for j in range(5):
                x=side*(.494+.048*j)
                a.box('acIvory',(x,.702,-.621),(.021,.003,.003))
            for j in range(4):
                flag(a,side*(.502+.044*j),1.119,-.57,'acBlack',.038,.015)
        for x in (-.07,.041):
            for dx in (-.018,.018):
                flag(a,x+dx,1.015,-.62,'acOchre',.007,.008)
        if o.id!='dc91':
            for n,col in enumerate(('acAmber','acGreen','acBlack')):
                flag(a,-.193,.839+.021*n,-.631,col,.058,.012)
        else:
            plate(a,-.193,.86,-.631,.074,.054,'acCoal')
    return .345,.881


def supersonic(o,s,a):
    plate(a,0,.851,-.632,.547,.501,s.plate)
    for side in BOTH:
        plate(a,side*.57,.877,-.632,.569,.446,s.plate)
        x=side*.536
        live(o,a,'attitude',x,.957,.071)
        live(o,a,'hsi',x,.789,.065)
        for j,(offset,y,r) in enumerate([(-.149,.961,.052),(-.139,.789,.047),
                                          (.148,.969,.059),(.155,.799,.054),
                                          (.261,.949,.036),(.249,.758,.036)]):
            instrument(a,x+side*offset,y,-.632,r,2.1-j*.231,ticks=12)
        flag(a,x,1.055,-.631,'acCitrus',.12,.019)
        row(a,side*.707,.689,-.632,4,.046,'knob')
        for i in range(5):
            flag(a,side*(.393+.091*i),1.089,-.631,'acGlow',.076,.013)
        # Ribbed end cheeks either side of the raised AFCS panel.
        for i in range(7):
            a.box('alloy',(side*(.513+.044*i),1.152,-.587),(.037,.057,.105))
    live(o,a,'standby',-.217,.983,.034,square=True)
    instrument(a,-.216,.873,-.632,.035,.94)
    for i in range(4):
        x=(i-1.5)*.084-.014
        live(o,a,'engine'+str(i+1),x,.954,.031)
        for j in range(4):
            instrument(a,x,.879-j*.075,-.632,.034,2.67-.365*j,ticks=9)
        flag(a,x,1.035,-.632,'acNut',.065,.033)
    row(a,.003,1.077,-.631,6,.049,'knob')
    for i in range(6):
        row(a,.21,.667+i*.035,-.631,2,.039,'acLake' if i%2 else 'acBurgundy')
    trim(a,'acSteel',(0,1.185,-.538),(.972,.146,.136),.023)
    for j in range(4):
        x=(j-1.5)*.182
        flag(a,x,1.221,-.469,'ink',.129,.043)
        row(a,x,1.158,-.469,3,.044,'knob')
    for side in BOTH:
        rotary(a,side*.418,1.175,-.469,.019)
    return .217,.99


def flight_instruments(o,k,s):
    a=Parts()
    half={'b707':1.069,'b727':1.057,'dc9':1.028,'md80':1.036,'concorde':.876}[k]
    a.pad('acCoal',(0,.814,-.758),(half*2,.538,.225),.063)
    a.pad('charcoal',(0,1.111,-.841),(half*2+.042,.086,.557),.077,1)
    if k in ('b707','b727'):
        if o.id.startswith('b74'):
            from arc_jumbo import main_panel
            gx,gy=main_panel(o,s,a)
        else:gx,gy=boeing(o,k,s,a)
    elif k in ('dc9','md80'):
        gx,gy=douglas(o,k,s,a)
    else:
        gx,gy=supersonic(o,s,a)
    trim(a,'ink',(gx,gy,-.62),(.047,.153 if k!='concorde' else .096,.026),.012)
    for j in (-1,0,1):
        flag(a,gx+j*.024,gy+(.103 if k!='concorde' else .073),-.622,'acGreen',.016,.018)
    arm=Parts()
    arm.rod('alloy',(gx,gy,-.596),(gx,gy-.05,-.507),.011)
    arm.rod('acBlack',(gx,gy-.046,-.527),(gx,gy-.055,-.501),.015)
    arm.pin('acOchre' if k=='b707' else 'acPearl',gx-.016,gy-.054,-.499,.026,.032,0)
    arm.pin('bezel',gx-.017,gy-.054,-.499,.011,.034,0)
    o.joint(arm,s.deck+' gear','gear',(gx,gy,-.603),X,-1.036)
    o.save(a,'Flight instruments '+s.deck)


def column(o,k,s,a,side):
    x=s.shell[1]*side
    y,z,span,travel,turn={
        'b707':(.655,-.238,.192,.054,64),'b727':(.659,-.214,.19,.066,65),
        'dc9':(.655,-.207,.184,.053,63),'md80':(.644,-.22,.183,.061,62),
        'concorde':(.675,-.239,.159,.049,49)
    }[k]
    # Fixed column with an open sliding hub. The sleeve remains engaged
    # through the fore/aft stroke, independently of the wheel rotation.
    base=-.523
    for j in range(4):
        trim(a,'acNut' if k=='concorde' else 'rubber',(x,.043+j*.018,base),
             (.163-.014*j,.022,.171-.013*j),.047,1)
    if k=='concorde':
        a.pin('acSteel',x,.114,base,.069,y-.148,1)
        a.pin('alloy',x,.115,base,.073,.019,1)
    elif k in ('dc9','md80'):
        trim(a,'acCoal',(x,(y+.104)/2,base),(.094,y-.098,.079),.019,1)
        for d in BOTH:
            a.box('alloy',(x+d*.039,(y+.109)/2,base+.04),(.004,y-.181,.002))
    else:
        a.rod(s.plate,(x,.113,base),(x,y,-.536),.052,16)
        a.rod('acCoal',(x,.422,-.53),(x,.471,-.531),.057,16)
    a.pad(s.plate,(x,y,-.536),(.137,.147,.115),.044)
    # The hub is coaxial with a hollow shaft and an exposed trim ring.
    front=z-.118
    stop=-.452
    def bore(rad,u):
        return [(x+rad*cos(t),y+rad*sin(t),u) for t in np.arange(20)*tau/20]
    for r,sign in ((.028,-1),(.042,1)):
        strip(a,'charcoal',bore(r,stop),bore(r,front),
              lambda p:sign*np.array([p[0]-x,p[1]-y,0]),True)
    ring(a,'alloy',(x,y,front),.0421,.0279,2)
    stem(a,'acCoal',x,y,-.481,.043,.029,18)
    b=Parts()
    # Allow enough travel inside the column even with the 727's deeper wheel.
    stem(b,'acSteel',x,y,-.377,.02,z+.379)
    if k=='concorde':
        # Concorde's M-shaped controls have no lower transverse rim.
        stem(b,'bezel',x,y,z-.036,.062,.062,22)
        stem(b,'acCoal',x,y,z+.026,.052,.012,22)
        for d in BOTH:
            b.rod('acBlack',(x,y+.018,z),(x+d*.031,y+.096,z),.022)
            b.rod('acBlack',(x+d*.027,y+.087,z),(x+d*.099,y+.178,z-.019),.018)
            b.rod('acBlack',(x+d*.094,y+.174,z-.019),(x+d*span,y+.116,z+.008),.021)
            b.rod('acCoal',(x+d*.116,y+.158,z-.012),(x+d*span,y+.113,z+.008),.018)
            trim(b,'acCoal',(x+d*.097,y+.176,z-.011),(.036,.045,.041),.01)
            stem(b,'acAlum',x+d*.096,y+.18,z+.011,.009,.004)
        trim(b,'bezel',(x,y+.081,z),(.064,.062,.043),.023)
    elif k in ('b707','b727'):
        for d in BOTH:
            def pt(dx,dy,dz=0):
                return (x+d*dx,y+dy,z+dz)
            if k=='b707':
                b.line('bezel',.018,pt(.024,-.027),pt(.119,-.027),pt(.16,-.006),
                       pt(.186,.036),pt(span,.127,-.008),pt(.177,.166,-.006))
                b.rod('rubber',pt(span,.067),pt(.186,.144,-.005),.024)
                trim(b,'jetIron',pt(.181,.162),(.043,.047,.061),.019)
                stem(b,'acPearl',*pt(.179,.168,.031),.011,.007)
                for j in range(3):
                    stem(b,'acBlack',*pt(.179,.077+.022*j,.009),.012,.011)
            else:
                b.line('bezel',.019,pt(.028,-.051),pt(.142,-.051),pt(.171,-.028),
                       pt(span,.084),pt(.173,.133,.003))
                b.rod('acBlack',pt(.185,.025),pt(.185,.111),.023)
                trim(b,'bezel',pt(.179,.129,.013),(.052,.062,.053),.017)
                stem(b,'acSignal' if side==d else 'acPearl',*pt(.177,.137,.041),.009,.005)
        b.pad('acBlack',(x,y+.013,z),(.098,.157,.079),.032)
        if k=='b727':
            # Clip and folded checklist on the captain's control column.
            wide=.182 if side<0 else .104
            trim(b,'acPearl',(x,y+.03,z+.046),(wide,.191,.009),.007)
            for j in range(10):
                b.box('alloy',(x,y+.094-.014*j,z+.051),(.76*wide if j%3 else wide*.57,.002,.0013))
            trim(b,'acCoal',(x,y+.122,z+.053),(.083,.021,.029))
        else:
            trim(b,'alloy',(x,y+.017,z+.04),(.071,.096,.007))
            stem(b,'bezel',x,y+.043,z+.044,.023,.004,14)
            for i in range(4):
                b.box('acBlack',(x,y+.009-i*.009,z+.044),(.049,.002,.002))
    else:
        # The Douglas rim rounds continuously into the upper thumb rests.
        for d in BOTH:
            pts=[(x+d*.015,y-.043,z)]
            for t in np.linspace(0,pi/2,6):
                pts.append((x+d*(.101+.083*sin(t)),y+.043-.086*cos(t),z-.006*sin(t)))
            pts.extend([(x+d*span,y+.091,z-.009),(x+d*.156,y+.144,z-.004)])
            b.line('acBlack',.018,*pts)
            b.rod('bezel',pts[-3],pts[-2],.023)
            trim(b,'acCoal',pts[-1],(.057,.062,.058),.018)
            stem(b,'acAlum',x+d*.152,y+.148,z+.026,.009,.006)
            if k=='md80':
                for j in range(2):
                    stem(b,'bezel',x+d*(.172-.009*j),y+.132,z+.027,.005,.006)
            else:
                b.pin('acCitrus',x+d*.179,y+.153,z,.008,d*.011,0)
        trim(b,'acBlack',(x,y+.029,z),(.117,.183,.083),.015)
        trim(b,'acCoal',(x,y+.113,z+.019),(.129,.039,.074),.015)
        card='acMilk' if k=='md80' and side>0 else 'acPlate'
        trim(b,card,(x,y+.023,z+.048),(.112,.157,.012),.013)
        for j in range(11):
            b.box('acPearl' if card=='acPlate' else 'acCoal',
                  (x,y+.082-j*.011,z+.055),(.083 if j%3 else .069,.002,.001))
        if k=='md80':
            b.pin('acCoal',x-.058,y+.119,z+.056,.013,.116,0)
    o.joint(b,s.deck+' wheel '+str(side),'ailerons',(x,y,z),Z,-radians(turn),(0,0,travel))


def rudder(o,k,s,a,side):
    spread,base,reach,width,angle={
        'b707':(.134,.085,-.867,.139,17),'b727':(.136,.076,-.871,.135,19),
        'dc9':(.139,.08,-.864,.118,16),'md80':(.139,.083,-.882,.124,16),
        'concorde':(.119,.064,-.933,.114,14)
    }[k]
    for foot in BOTH:
        x=s.shell[1]*side+foot*spread
        a.box('acCoal',(x,.023,reach+.071),(.116,.038,.346))
        a.box('alloy',(x,base-.021,reach),(.078,.025,.093))
        b=Parts()
        # The foot moves forward on its own side. Toe-brake rotation is omitted.
        if k=='b707':
            b.rod('acSteel',(x,base+.023,reach),(x,base+.138,reach+.122),.021)
            for j in BOTH:
                b.box('alloy',(x+j*.061,base+.172,reach+.129),(.016,.147,.044))
            for j in range(5):
                b.pin('rubber',x-width/2,base+.112+j*.029,reach+.15,.011,width,0)
        elif k=='b727':
            b.line('alloy',.017,(x,base+.009,reach),(x,base+.062,reach+.112),
                   (x,base+.172,reach+.129))
            trim(b,'acSteel',(x,base+.158,reach+.136),(width,.149,.024),.022)
            for j in range(6):
                b.box('acBlack',(x,base+.107+j*.02,reach+.151),(.103,.012,.009))
            b.pin('acPearl',x-width/2,base+.218,reach+.152,.012,width,0)
        elif k=='concorde':
            for d in BOTH:
                b.rod('acAlum',(x+d*.039,base+.011,reach),(x+d*.046,base+.141,reach+.142),.012)
            b.pin('rubber',x-width/2,base+.12,reach+.145,.015,width,0)
            trim(b,'acSteel',(x,base+.172,reach+.133),(width,.131,.029),.019)
            for j in range(3):
                b.box('acCoal',(x+(j-1)*.031,base+.177,reach+.15),(.018,.101,.007))
        else:
            b.line('alloy',.016,(x,base+.009,reach),(x,base+.089,reach+.105),
                   (x,base+.165,reach+.101))
            trim(b,'acAlum',(x,base+.153,reach+.121),(width,.14,.023),.023)
            for j in range(4):
                b.box('acCoal',(x,base+.126+.023*j,reach+.138),(width-.021,.009,.014))
            b.pin('bezel',x-width*.5,base+.091,reach+.14,.014,width,0)
            if k=='md80':
                for d in BOTH:
                    b.box('alloy',(x+d*.059,base+.143,reach+.136),(.012,.147,.022))
        o.joint(b,s.deck+' tread '+str(side)+' '+str(foot),'rudder',
                (x,base,reach),X,-foot*radians(angle))


def trim_wheels(o,k,s,a,x,y,z):
    if k in ('dc9','md80'):
        # A split longitudinal grip on the left of the Douglas quadrant.
        # Both halves travel together. Narrow datum strip alongside the slot.
        u=-x+.034
        a.box('acPlate',(u,y-.029,z),(.062,.038,.276))
        a.box('ink',(u,y-.007,z),(.022,.006,.217))
        for i in range(11):
            a.box('acMilk' if i!=5 else 'acSpring',(u-.021,y-.006,z+.021*(i-5)),(.013,.006,.004))
        b=Parts()
        for side in BOTH:
            v=u+side*.008
            for end in BOTH:
                b.box('alloy',(v,y+.027,z+end*.038),(.005,.031,.012))
            trim(b,'acMilk',(v,y+.051,z),(.014,.03,.103),.013,0)
        o.joint(b,s.deck+' longitudinal trim','trim',(u,y-.072,z),X,radians(12))
        return
    # Rim and index marks stay on the same carrier. The Concorde has a
    # single alternating light and dark trim wheel at the left side.
    for sign in ((-1,) if k=='concorde' else BOTH):
        b=Parts()
        u=x*sign
        r=.108 if k=='concorde' else .109
        b.pin('acCoal',u-.011,y,z,r,.022,0)
        for j in range(22):
            t=j*tau/22
            b.pin('acMilk' if j%2 else 'bezel',u-.012,y+r*sin(t),z+r*cos(t),.006,.024,0)
        b.pin('alloy',u-.017,y,z,.021,.034,0)
        if k=='concorde':
            transfer(a,b,lambda x,y,z:(x,y,z))
        else:
            o.joint(b,s.deck+' trim '+str(sign),'trim',(u,y,z),X,2.11)


def quadrant(o,k,s):
    a=Parts()
    c=k=='concorde'
    md=k in ('dc9','md80')
    width,y,z,h,d,travel={
        'b707':(.532,.507,-.109,.17,.042,41),
        'b727':(.473,.519,-.114,.151,.05,45),
        'dc9':(.501,.489,-.128,.143,.048,46),
        'md80':(.511,.497,-.143,.15,.048,46),
        'concorde':(.494,.481,-.091,.146,.041,38)
    }[k]
    trim(a,s.plate,(0,y*.5,-.037),(width-.064,y,1.131),.036,0)
    trim(a,'acCoal',(0,y-.009,-.086),(width-.056,.027,.868),.027,1)
    # Place whole comms boxes horizontally. Face details point up.
    radios=Parts()
    for sign in BOTH:
        x=sign*width*.211
        if k=='md80' and sign>0:
            plate(radios,x,0,.017,.192,.29,'acSteel')
            trim(radios,'ink',(x,.08,.021),(.145,.087,.01))
            for i in range(5):
                row(radios,x,.004-i*.026,.018,6,.025,'acCoal')
        elif k=='concorde':
            plate(radios,x,.005,.016,.196,.281,s.plate)
            if sign<0:
                stem(radios,'bezel',x,.013,.016,.069,.047,20)
                stem(radios,'acPlate',x,.013,.064,.062,.019,20)
                row(radios,x,-.103,.017,4,.037,'knob')
            else:
                row(radios,x,.082,.017,3,.044,'acMilk')
                for j in range(3):
                    row(radios,x,.024-j*.056,.017,4,.04)
        else:
            for j in range(2):
                v=.087-j*.158
                plate(radios,x,v,.018,width*.387,.148,'acPlate' if k=='b727' else s.plate)
                flag(radios,x,v+.039,.018,'ink',.122,.029)
                row(radios,x,v-.014,.018,3 if md else 4,.041,'knob')
                row(radios,x,v-.05,.018,5,.026,'acCoal')
    transfer(a,radios,lambda x1,y1,z1:(x1,y+z1,.281-y1))
    if k=='b727':
        trim(a,'acPlate',(0,y+.019,.534),(.376,.057,.191),.023,1)
        a.pin('bezel',0,y+.048,.53,.081,.044,1)
        a.pin('acCoal',0,y+.092,.53,.064,.025,1)
        for j in BOTH:
            for u in range(3):
                a.pin('alloy',.133*j,y+.046,.47+.058*u,.015,.024,1)
    if c:
        for side in BOTH:
            for j in range(4):
                x=side*(.114+.026*j)
                a.pin('acBlack',x,y+.005,-.325,.009,.031,1)
                a.box('acSignal' if j==0 else 'acMilk',(x,y+.037,-.325),(.013,.006,.023))
        a.pin('acAmber',.145,y+.005,-.389,.044,.009,1)
    elif md:
        for i in range(2):
            a.pin('acCitrus',-.016+.032*i,y+.007,.032,.012,.031,1)
            trim(a,'acMilk',(.136+.049*i,y+.018,-.338),(.039,.042,.047),.008,0)
    else:
        for j in range(s.engines):
            a.box('bezel',((j-(s.engines-1)*.5)*.041,y+.017,.047),(.028,.034,.076))
            a.box('acSignal',((j-(s.engines-1)*.5)*.041,y+.036,.059),(.018,.009,.019))
    b=Parts()
    for j in range(s.engines):
        x=(j-(s.engines-1)*.5)*d
        trim(a,'ink',(x,y+.008,z-.034),(.021,.012,.25),.009,1)
        for i in range(6):
            a.box('acMilk',(x+.014,y+.01,z+.042-i*.035),(.007,.004,.003))
        if c:
            b.loft('acSteel',[[(x+dx,v,z+dz+off) for dx,dz in
                    ((-.012,-.018),(.012,-.018),(.012,.018),(-.012,.018))]
                    for v,off in ((y+.041,0),(y+.106,.007),(y+h,.016))])
            b.pin('acSteel',x-.019,y+h,z+.015,.028,.038,0)
            b.pin('acAlum',x-.017,y+h,z+.015,.029,.025,0)
            b.box('acBlack',(x,y+.073,z+.033),(.018,.046,.014))
        elif md:
            b.line('alloy',.011,(x,y+.037,z),(x,y+.088,z+.012),(x,y+h,z-.008))
            b.pin('acBlack',x-.022,y+h,z-.012,.029,.044,0)
            b.pin('acSteel',x-.017,y+h,z-.012,.03,.032,0)
            # Reverser triggers and the autothrottle disconnect buttons.
            b.rod('acCoal',(x,y+h-.023,z-.011),(x,y+h+.04,z-.071),.009)
            b.pin('bezel',x-.019,y+h+.041,z-.073,.014,.038,0)
            if k=='md80':
                b.pin('acMilk',x-.018,y+h+.041,z-.073,.015,.029,0)
                b.pin('acSignal',x*2.08,y+h,z-.012,.011,.009*np.sign(x),0)
        else:
            b.box('alloy',(x,y+.035+(h-.035)/2,z),(.014,h-.035,.029))
            if k=='b707':
                b.pin('acIvory',x-.019,y+h,z,.026,.038,0)
                b.pin('acCoal',x-.013,y+h,z,.027,.026,0)
                b.box('acMilk',(x,y+h+.027,z),(.006,.002,.031))
                b.rod('chrome',(x,y+h-.026,z-.007),(x,y+h+.037,z-.038),.008)
                b.pin('bezel',x-.017,y+h+.037,z-.042,.012,.034,0)
            else:
                trim(b,'acIvory',(x,y+h,z),(.043,.052,.064),.018,0)
                b.box('acBlack',(x,y+h+.026,z),(.018,.003,.03))
                b.rod('alloy',(x,y+h-.023,z-.01),(x,y+h+.031,z-.056),.009)
                b.pin('acNut',x-.021,y+h+.031,z-.056,.014,.042,0)
        # Stepped spindle and end stop on the curved actuator. All parts
        # are attached to the moving stem, not the pedestal behind it.
        off=.015 if c else -.012 if md else 0
        half=.019 if c or k=='b707' else .022 if md else .0215
        for sign in BOTH:
            face=x+sign*half
            b.pin('acSteel' if md or k=='b727' else 'acCoal',
                  face,y+h,z+off,.013 if c else .011,sign*.0017,0)
            b.pin('acAlum',face+sign*.00165,y+h,z+off,.0043,sign*.0011,0)
        if k=='b727':
            for shift in (-.009,.009):
                b.box('acCoal',(x+shift,y+h,z+.032),(.002,.026,.0016))
        elif c:
            b.pin('acNut',x+.009,y+h,z+.015,.0284,.004,0)
    o.joint(b,s.deck+' thrust','power',(0,y,z),X,-radians(travel))
    trim_wheels(o,k,s,a,width/2-.004,y+.037,z+.013)
    if not c:
        for side in BOTH:
            x=side*({'b707':.172,'b727':.147,'dc9':.164,'md80':.166}[k])
            pos=z+(.051 if md and side>0 else -.01)
            ch='flaps' if side>0 else 'spoilers'
            length=.127 if ch=='flaps' else .143
            trim(a,'ink',(x,y+.009,pos),(.03,.015,.187),.008,1)
            for j in range(6 if side>0 else 3):
                a.box('acCitrus' if k=='md80' and side>0 else 'acMilk',
                      (x+side*.026,y+.013,pos-.049+j*.027),(.016,.005,.004))
            b=Parts()
            if md and side>0:
                b.line('alloy',.009,(x,y+.04,pos),(x,y+.077,pos-.009),
                       (x+.024,y+length,pos-.016))
                trim(b,'acCoal',(x+.025,y+length,pos-.016),(.038,.027,.054),.009,0)
                if k=='md80':
                    b.pin('acCitrus',x+.042,y+length,pos-.016,.012,.008,0)
            else:
                b.rod('acAlum',(x,y+.04,pos),(x,y+length,pos-.024),.009)
                if side<0:
                    b.pin('acBlack' if md else 'acPearl',x-.025,y+length,pos-.024,.016,.05,0)
                    b.pin('acCoal',x-.009,y+length,pos-.024,.017,.018,0)
                else:
                    trim(b,'acIvory',(x,y+length,pos-.024),(.046,.029,.067),.011,0)
            o.joint(b,s.deck+' '+ch,ch,(x,y,pos),X,radians(38 if side>0 else 44))
    o.save(a,'Pedestal '+s.deck)
    a=Parts()
    for side in BOTH:
        column(o,k,s,a,side)
        rudder(o,k,s,a,side)
    o.save(a,'Control columns and pedal rails')


def structure(o,k,s):
    a=Parts()
    w,rail,h,mid,post,split,rake,end=s.shell
    boeing=k in ('b707','b727')
    concorde=k=='concorde'
    toe=1.153 if concorde else 1.083
    crown=h-(.268 if not concorde else .133)
    a.box('acCoal',(0,-.023,(end-1.344)/2),(2*w,.046,end+1.344))
    a.box('acPlate',(0,h*.5,end+.033),(2*w,h,.067))
    trim(a,s.trim,(0,.853,end-.028),(.625,1.708,.056),.058)
    trim(a,'acCoal',(0,1.354,end-.063),(.26,.279,.017),.038)
    trim(a,'alloy',(.211,.859,end-.079),(.136,.027,.024))
    # Centre crown including the longitudinal overhead console.
    a.box(s.trim,(0,h+.018,(end-.906)/2),(w*1.049,.036,end+.906))
    for side in BOTH:
        front=-1.258
        sill=[(0,toe,front)]
        head=[(0,crown,front+rake)]
        if mid:
            sill.append((side*mid,toe+.019,front+.026))
            head.append((side*(mid-.058),crown,front+rake+.022))
        sill.extend([(side*post,toe-.031,-1.014),(side*(w-.082),toe-.13,split),
                     (side*w,toe-.146,.604)])
        head.extend([(side*(post-.091),crown+.016,-1.014+rake*.711),
                     (side*(w-.229),crown-.054,split+.033),
                     (side*(w-.172),crown-.096,.604)])
        def roof(pt):
            return (pt[0]*.679,h,pt[2])
        for j,(p,q) in enumerate(zip(sill,head)):
            if (j or (side==1 and not mid)):
                r=.024 if j==0 or (mid and j==1) else (.044 if j==len(head)-1 else .031)
                a.rod('acBlack',p,q,r+.006,12)
                a.rod(s.trim,np.add(p,(0,0,.018)),np.add(q,(0,0,.018)),r,12)
            if j==0:
                continue
            left,right=sill[j-1],sill[j]
            below=[(x,0,z) for x,y,z in (left,right)]
            strip(a,'acPlate' if boeing else s.plate,[left,right],below,(-side,0,1))
            left,right=head[j-1],head[j]
            upper=[roof(left),roof(right)]
            # Eyebrow cut-outs between the side post and overhead, kept open
            # on the Boeing and Douglas flight decks.
            if j==len(head)-2 and not concorde and not o.id.startswith('b74'):
                quad=np.array([left,right,upper[1],upper[0]])
                midpt=quad.mean(0)
                inset=[midpt+(v-midpt)*p for v,p in zip(quad,(.613,.479,.682,.644))]
                strip(a,s.trim,quad.tolist(),inset,(-side,-1,0),True)
                a.line('bezel',.012,*inset,inset[0])
            else:
                strip(a,s.trim,[left,right],upper,(-side,-1,1))
            strip(a,s.trim,upper,[(0,h,v[2]) for v in upper],(0,-1,0))
        a.line('bezel',.039,*sill)
        a.line(s.trim,.043,*head)
        # Arc from the rear window jamb to the aft equipment wall.
        profile=[(side*w,0),(side*w,sill[-1][1])]
        profile.extend([head[-1][:2],roof(head[-1])[:2],(0,h)])
        strip(a,s.trim,[(x,y,.604) for x,y in profile],[(x,y,end) for x,y in profile],
              (-side,-1,0))
        # Window sill, adjustable lamp base and the side writing surfaces.
        x=(w-.206)*side
        a.pad(s.plate,(x,.394,.005),(.247,.783,1.182),.053,0)
        trim(a,'acCoal',(x,.792,.063),(.223,.019,.938),.029,1)
        a.pin('acBlack',x,.806,.267,.048,.007,1)
        ring(a,'chrome',(x,.815,.267),.05,.043)
        if not concorde:
            for j in range(4 if boeing else 3):
                a.pin('alloy',x,.806,.153-.064*j,.017,.019,1)
                a.pin('bezel',x,.827,.153-.064*j,.013,.009,1)
        else:
            a.pin('acNut',x,.806,.069,.062,.012,1)
            a.pin('acSignal',x,.821,.069,.054,.01,1)
        if side<0:
            # Steering wheel / tiller on the left wall.
            zhub=-.271
            if o.id.startswith('b74'):
                x+=.158
                zhub=-.184
                trim(a,'acSteel',(x-.064,.759,zhub),(.261,.107,.271),.035,1)
            hub=(x,.846,zhub)
            a.pin('acCoal',x,.805,zhub,.031,.055,1)
            grip=Parts()
            if boeing:
                points=[(x+.076*cos(t),.865,zhub+.113*sin(t)) for t in np.arange(24)*tau/24]
                grip.line('bezel',.012,*points,points[0])
                for j in (0,8,16):
                    grip.rod('acSteel',hub,points[j],.009)
            else:
                grip.line('bezel',.014,hub,(x+.049,.895,-.258),(x+.055,.899,-.163))
            o.joint(grip,'Captain tiller','steer',hub,(0,1,0),1.16)
        elif k=='md80':
            trim(a,'acIvory',(x,.812,.391),(.174,.014,.194),.006,1)
            for j in range(9):
                a.box('acSteel',(x,.82,.317+j*.019),(.126,.001,.002))
        if k in ('dc9','md80'):
            # Outboard brow handles and roller shades.
            p,q=head[0 if not mid else 1],head[1 if not mid else 2]
            a.rod('acCoal',p,q,.026)
            a.line('acBlack',.012,(side*.823,1.315,-1.013),(side*.843,1.337,-.958),
                   (side*.881,1.438,-.896))
        for j in BOTH:
            a.box('alloy',(rail*side+j*.17,.014,.299),(.023,.02,.727))
        a.box('rubber',(rail*side,.009,-.716),(.444,.012,.729))
    if concorde:
        # Streamlined folding visor frame outside the fixed two-pane screen.
        b=Parts()
        for side in BOTH:
            b.line('acCoal',.018,(0,1.239,-1.598),(side*.742,1.204,-1.432),
                   (side*.604,1.656,-1.282),(0,1.681,-1.31))
            for x in (.268,.479):
                b.rod('acCoal',(x*side,1.22,-1.561+x*.194),
                      (side*(x-.079),1.666,-1.304),.012)
        b.rod('acCoal',(0,1.239,-1.598),(0,1.681,-1.31),.026)
        o.joint(b,'Visor ribs','nose',(0,.945,-1.151),X,-.456,(0,-.292,-.186))
    o.save(a,'Glazing posts and deck')


def overhead(o,k,s):
    h=s.shell[2]
    w,l,lanes,panels={
        'b707':(.781,1.554,4,5),'b727':(.754,1.116,3,4),
        'dc9':(.863,1.153,4,4),'md80':(.875,1.302,5,4),
        'concorde':(.719,1.376,4,6)
    }[k]
    a=Parts()
    skin='acCoal' if k in ('dc9','md80','concorde') else s.plate
    aft=.15 if k=='concorde' else 0
    trim(a,skin,(0,h-.057,l*.5-.701+aft),(w+.054,.119,l+.134),.041,1)
    # Subpanels form channels. The 707's upper banks are circuit breakers,
    # while Concorde carries four red engine fire handles across the front.
    top=Parts()
    if o.id.startswith('b74'):
        from arc_jumbo import jumbo_overhead
        jumbo_overhead(top,o.id,w)
        panels=0
    for j in range(panels):
        v=-.48+j*(l-.214)/panels
        length=(l-.214)/panels
        for i in range(lanes):
            x=(i-(lanes-1)*.5)*w/lanes
            mat='acPearl' if k=='b707' and j>=3 else ('acPlate' if k=='b727' else 'acCoal')
            plate(top,x,v,.018,w/lanes-.006,length-.007,mat)
            if k=='concorde' and j==0:
                flag(top,x,v,.02,'acSignal',.101,.045)
                trim(top,'acBurgundy',(x,v,.043),(.069,.031,.039),.008)
                for n in BOTH:
                    top.box('acMilk',(x+n*.026,v,.064),(.009,.026,.004))
            elif k=='b707' and j>=3:
                for t in range(5):
                    row(top,x,v+(t-2)*.042,.019,5,.034,'breaker')
            elif i in (0,lanes-1) and j in (1,2):
                instrument(top,x,v+.013,.018,.045 if lanes<5 else .036,.87+j*.215)
                row(top,x,v-.062,.018,3,.038,'acLake')
            else:
                mode=(i+j)%3
                row(top,x,v+length*.24,.018,3,.041,('toggle','knob','acAmber')[mode])
                row(top,x,v-length*.16,.018,3,.041,('acCoal','toggle','knob')[mode])
                if length>.23:
                    row(top,x,v-.092,.018,4,.032,'breaker')
    transfer(a,top,lambda x,y,z:(x,h-.116-z,aft+y))
    u=h-.116
    for side in BOTH:
        x=(w*.5+.098)*side
        trim(a,s.trim,(x,h-.043,-.043),(.133,.087,.868),.033,1)
        for z in (-.284,.194):
            a.pin('bezel',x,h-.085,z,.046,-.026,1)
            a.pin('lamp' if z<0 else 'alloy',x,h-.111,z,.034,-.006,1)
        # Arch-mounted lights with a knurled adjustment ring.
        a.pin('acSteel',x,h-.087,-.076,.053,-.011,1)
        for j in range(4):
            a.box('bezel',(x,h-.101,-.105+.019*j),(.068,.009,.006))
    for j,ch in enumerate(('display','light')):
        x=(-.5+j)*.131
        z=-.697+aft
        a.box('acPlate',(x,u-.009,z),(.114,.021,.084))
        a.pin('bezel',x,u-.019,z,.022,-.009,1)
        b=Parts()
        b.rod('acAlum',(x,u-.032,z),(x,u-.078,z-.012),.006,10)
        trim(b,'acMilk' if j else 'acAmber',(x,u-.079,z-.012),(.026,.019,.021),.007)
        o.joint(b,s.deck+' '+ch,ch,(x,u-.029,z),X,-.627)
    o.save(a,'Overhead '+s.deck)


def engineer(o,k,s):
    # These side panels are authored facing +Z then installed facing port.
    # u increases towards the rear. Upper controls tilt into the aisle.
    w,_,h,*_,end=s.shell
    centre,length,top,join,offset={
        'b707':(1.402,1.409,1.754,1.282,1.088),
        'b727':(1.324,1.242,1.712,1.147,1.091),
        'concorde':(1.428,1.522,1.641,1.021,.931)
    }[k]
    f=Parts()
    g=Parts()
    mount=Parts()
    c=k=='concorde'
    skin='acPlate' if k=='b727' else s.plate
    trim(mount,skin,(offset+.076,join*.5,centre),(.146,join,length+.031),.043,0)
    trim(mount,'acPearl',(offset-.101,.586,centre),(.232,.039,length+.014),.042,1)
    mount.box('acCoal',(offset-.176,.61,centre),(.064,.009,length-.056))
    mount.box('acIvory',(offset-.119,.619,centre+.129),(.153,.009,.281))
    for i in range(7):
        mount.box('acSteel',(offset-.113,.624,centre+.047+i*.024),(.117,.001,.003))
    for j in range(3):
        row(f,0,.24+j*.08,.019,13 if c else 11,.064,'breaker')
    trim(g,skin,(0,(top+join)/2,-.036),(length+.022,top-join,.084),.027)
    if k=='b707':
        # Separate generator channels, electrical bus and four fuel controls.
        for j in range(4):
            x=(j-1.5)*.246-.176
            plate(f,x,.938,.028,.237,.622,skin)
            instrument(f,x,1.132,.028,.067,2.147-j*.321,ticks=11)
            engine_index(f,x,1.221,.029,j+1)
            f.box('acIce',(x,.757,.029),(.194,.003,.002))
            for dx in BOTH:
                instrument(f,x+.052*dx,.986,.028,.042,.987+dx*.512)
            row(f,x,.88,.028,3,.055,'acAmber')
            row(f,x,.803,.028,3,.057)
            row(f,x,.711,.028,3,.06,'knob')
            plate(g,x,1.515,.024,.233,.417,'acSteel')
            for t in (1.433,1.574):
                row(g,x,t,.024,4,.046)
                row(g,x,t-.052,.024,4,.046,'bezel')
            row(g,x,1.656,.024,3,.059,'knob')
        plate(f,.493,.939,.029,.356,.622,'acPlate')
        instrument(f,.498,1.103,.03,.099,.747,ticks=14)
        for j in range(2):
            instrument(f,.424+.157*j,.902,.029,.062,2.238-j)
            instrument(g,.415+.157*j,1.572,.026,.061,2.82-j)
        row(f,.494,.756,.029,4,.064,'knob')
        row(g,.494,1.394,.028,5,.057,'breaker')
    elif k=='b727':
        # Sloped upper air / pressurisation group at the right. Vertical
        # generator columns below, with protected amber indicators.
        plate(g,-.224,1.418,.022,.736,.511,skin)
        for i in range(3):
            x=-.451+i*.212
            instrument(g,x,1.471,.022,.044,2.38-.31*i)
            engine_index(g,x,1.546,.023,i+1)
            g.box('acMilk',(x,1.331,.024),(.16,.003,.002))
            row(g,x,1.59,.022,4,.038)
            row(g,x,1.377,.022,3,.047,'acAmber')
            row(g,x,1.276,.022,3,.049,'knob')
            plate(f,x,.874,.024,.202,.48,skin)
            stem(f,'acNavy',x,.842,.024,.051,.035,14)
            row(f,x,.953,.024,3,.041,'acAmber')
            row(f,x,.718,.024,3,.044)
            row(f,x,1.037,.024,3,.05,'knob')
        plate(g,.379,1.417,.023,.436,.513,skin)
        for i in range(2):
            for j in range(2):
                instrument(g,.264+i*.149,1.298+j*.165,.023,.063,1.77-i*.541)
                instrument(f,.276+i*.132,.849+j*.147,.023,.054,.51+i*.384)
        row(g,.373,1.597,.023,5,.066,'knob')
        row(f,.352,.699,.024,5,.071,'acGreen')
        for j in range(3):
            flag(f,.53,.899+j*.078,.022,'acCoal',.094,.052)
    else:
        # Concorde: dense transfer/trim station. Eleven miniature tank
        # quantity indicators flank four feed columns and their guarded taps.
        plate(f,-.361,.811,.023,.754,.385,skin)
        for j in range(11):
            x=-.668+.126*(j%6)
            v=.758 if j<6 else .908
            instrument(f,x,v,.023,.047,.46+(j%4)*.53,ticks=9)
            flag(f,x,v-.063,.023,'acBurgundy',.043,.014)
        for j in range(4):
            x=.117+.153*j
            plate(f,x,.812,.024,.144,.377,skin)
            instrument(f,x,.912,.024,.048,1.43+j*.161)
            row(f,x,.809,.024,3,.033,'acAmber')
            row(f,x,.733,.024,2,.058)
            row(f,x,.668,.024,2,.063,'knob')
        for col in range(3):
            x=(col-1)*.495
            plate(g,x,1.323,.026,.482,.566,skin)
            for j in range(4):
                instrument(g,x+(j-1.5)*.105,1.497,.026,.041,1.26+j*.334)
            for j in range(3):
                y=1.367-.106*j
                row(g,x-.099,y,.026,4,.061,('knob','toggle','acBurgundy')[j])
                row(g,x+.124,y,.026,3,.056,('acGreen','knob','toggle')[j])
        for d in BOTH:
            trim(g,'acSignal',(.618+d*.045,1.112,.061),(.036,.069,.05),.014)
    if o.id.startswith('b74'):
        from arc_jumbo import engineer_panel
        engineer_panel(f,g,o.id)
    if o.id in ('b701','b702','b703'):
        # Wet-takeoff panel. Static fittings, not an injection simulation.
        plate(f,-.137,.53,.023,.524,.121,'acPlate')
        row(f,-.146,.546,.024,4,.08,'acAmber')
        row(f,-.147,.497,.024,4,.08)
    elif o.id in ('b721c','b721qc','b722f','b703c'):
        plate(f,0,.538,.023,.448,.107,'acCoal')
        row(f,-.039,.538,.024,4,.064,'acAmber')
        rotary(f,.152,.54,.028,.026)
    transfer(mount,f,lambda x,y,z:(offset-z,y,centre+x))
    a=.414 if c else .321
    transfer(mount,g,lambda x,y,z:(offset-z*cos(a)-(y-join)*sin(a),
                                  join+(y-join)*cos(a)-z*sin(a),centre+x))
    # Docket rail, phone and curled cord along the aft jamb.
    target=centre+length/2-.014
    mount.line('acCoal',.021,(offset-.078,.779,target),(offset-.11,.805,target),
               (offset-.116,1.062,target),(offset-.073,1.081,target))
    cable=[(offset-.103+.015*cos(t),.804-.005*t,target+.014*sin(t))
           for t in np.linspace(0,11*tau,85)]
    mount.line('bezel',.003,*cable)
    o.save(mount,'Avionics engineer '+s.deck)


def chair(k,s,observer=False):
    a=Parts()
    h,w,d={
        'b707':(1.216,.488,.471),'b727':(1.174,.49,.463),'dc9':(1.152,.472,.458),
        'md80':(1.217,.473,.477),'concorde':(1.131,.452,.437)
    }[k]
    if observer:
        w-=.036
        d-=.042
    mat=s.seat
    pad='acPearl' if k=='b727' else ('acFelt' if k=='md80' else mat)
    trim(a,'acSteel',(0,.189,0),(w*.763,.327,d*.807),.043,1)
    for side in BOTH:
        a.box('bezel',(side*.142,.052,0),(.053,.049,d+.076))
        a.line('acAlum',.014,(side*w*.363,.144,.085),(side*w*.446,.226,-.027),
               (side*w*.446,.235,-.11))
        a.pin('bezel',side*w*.42,.231,-.11,.032,side*.028,0)
    a.pad(mat,(0,.401,0),(w,.131,d),.065,1,.024)
    if k=='b727':
        # Divided fleece pad at the forward edge of the pilot cushion.
        for side in BOTH:
            a.pad(pad,(side*.136,.469,-.113),(.191,.059,.217),.041,1,.014)
        a.pad(pad,(0,.464,.067),(w,.069,.203),.04,1,.018)
    else:
        a.pad(pad,(0,.462,-.018),(w*.866,.067,d*.822),.043,1,.015)
    profile={'b707':(.93,1,.86,.773),'b727':(.876,.977,.899,.734),
             'dc9':(.936,.966,.821,.807),'md80':(.924,.943,.879,.825),
             'concorde':(1,.983,.87,.719)}[k]
    a.loft(mat,[[(u,y,z+v) for u,v in arc(w*t,.117,.052)]
                for (y,z),t in zip(((.389,.189),(.576,.214),(h-.079,.286),(h,.28)),profile)])
    a.pad(pad,(0,.235+h*.5,.184),(w*.807,h-.486,.094),.064,2,.024)
    trim(a,'acStrap',(0,h-.33,.321),(w*.792,.339,.051),.029)
    for side in BOTH:
        x=side*w*.485
        a.rod('acSteel',(x,.581,.23),(x,.72,.105),.021)
        a.pad('acNut' if k=='b707' else 'acCoal',(x,.734,.018),(.061,.063,.36),.026,0,.011)
        shoulder_webbing(a,'acStrap',[(side*.062,h-.149,.352),(side*.073,h+.012,.342),
            (side*.08,h+.018,.196),(side*.091,h-.122,.124),
            (side*.069,.661,.101),(side*.02,.508,-.039)],.042,.005)
        a.rod('acStrap',(side*w*.441,.507,.031),(side*.027,.514,-.036),.017,8)
        trim(a,'chrome',(side*.077,h+.015,.25),(.054,.012,.071),.006,1)
    trim(a,'alloy',(0,.517,-.037),(.063,.021,.069),.011,1)
    a.pin('acSignal',0,.529,-.037,.019,.006,1)
    return a


def flight_crew(o,k,s):
    a=Parts()
    w,rail,h,*_,end=s.shell
    for d in BOTH:
        transfer(a,chair(k,s),lambda x,y,z:(x+rail*d,y,z+.338))
    if s.engines>2:
        engineer(o,k,s)
        z0={'b707':1.393,'b727':1.293,'concorde':1.444}[k]
        x0=.368 if k=='concorde' else .51
        transfer(a,chair(k,s,True),lambda x,y,z:(x0-z,y,z0+x))
        trim(a,'acCoal',(x0,.023,z0),(.631,.037,.603),.039,1)
        a.pin('alloy',x0,.039,z0,.239,.037,1)
        # A stepped communications and breaker rack on the port wall.
        board=Parts()
        n=5 if k=='b707' else 7 if k=='b727' else 4
        for i in range(n):
            y=.749+i*.128
            plate(board,0,y,.014,.813,.121,s.plate)
            for j in BOTH:
                row(board,0,y+j*.023,.014,15,.049,'breaker')
        transfer(a,board,lambda x,y,z:(-w+.163+z,y,end-.619-x))
        a.box('acPlate',(-w+.078,.913,end-.619),(.177,1.31,.844))
        a.pad(s.seat,(-w+.212,.382,end-.618),(.279,.396,.764),.064)
    else:
        # Two-pilot flight deck. Stowed jump seat and documents at the rear.
        bundle=Parts()
        for i in range(5 if k=='dc9' else 6):
            y=.736+.134*i
            plate(bundle,0,y,.017,.617,.129,s.plate)
            row(bundle,0,y-.027,.017,12,.048,'breaker')
            row(bundle,0,y+.028,.017,12,.048,'breaker')
        transfer(a,bundle,lambda x,y,z:(w-.196-z,y,end-.39+x))
        a.pad(s.plate,(w-.111,.926,end-.384),(.161,1.162,.699),.04,0)
        trim(a,'acCoal',(-.691,.741,end-.054),(.508,.906,.094),.062)
        a.pad(s.seat,(-.691,.823,end-.149),(.427,.717,.127),.057)
        for j in BOTH:
            a.rod('acStrap',(-.691+j*.132,1.129,end-.227),(-.691,.578,end-.229),.017)
        a.pad('acSteel',(.634,.443,end-.122),(.509,.838,.21),.043)
        for j in range(3):
            trim(a,s.seat,(.626,.187+j*.235,end-.24),(.36,.172,.039),.014)
            a.box('alloy',(.627,.237+j*.235,end-.264),(.106,.014,.022))
    o.save(a,'Flight crew seats and rear racks')


def port(a,s,side,z):
    # Subdivide each wall bay into four fan-shaped webs. Identical, flat
    # side-of-cabin boundary curves ensure that adjacent bays meet exactly.
    pitch,width,height,r,middle=s.pane
    w=s.width*.5
    low=middle-height*.5-.102
    high=middle+height*.5+.136
    edge=[]
    n=7
    for p,q in ((1,1),(-1,1),(-1,-1),(1,-1)):
        for j in range(n):
            t=j*2/(n-1)-1
            v=high if q==1 else low
            u=p*pitch*.5
            if t*p*q<0:
                v+=(middle-v)*abs(t)*.953
            else:
                u*=1-.953*abs(t)
            edge.append((side*w,v,z+u))
    for mat,offset,step in (('acPearl',.052,0),('acIvory',.027,-.011),
                            ('acMilk',.012,.004),('acFlax',.004,.044),('acCoal',0,.061)):
        frame=[(side*(w+step),middle+v,z+u)
               for u,v in arc(width+offset*2,height+offset*2,r+offset,n)]
        # At the narrow lip normals must point into the opening.
        facing=0 if mat=='acCoal' else -side
        strip(a,mat,edge,frame,lambda p:(facing,1.8*(middle-p[1]),1.8*(z-p[2])),True)
        edge=frame


def door(o,k,s,a,zone):
    w=s.width/2
    h=s.height
    span,high={'b707':(.864,1.83),'b727':(.864,1.83),'dc9':(.864,1.83),
               'md80':(.864,1.83),'concorde':(.76,1.67)}[k]
    centre=zone-.721
    for j in BOTH:
        u=centre+j*(span+.287)/2
        a.box('acPearl',(-w,h*.5,u),(.062,h,.287))
        a.box('acSteel',(-w+.038,high*.5,centre+j*(span+.02)/2),(.023,high,.019))
        a.box('acFlax',(-w+.054,high*.5,centre+j*(span-.034)/2),(.014,high,.069))
    for v in (.014,high-.018):
        a.box('acFlax',(-w+.054,v,centre),(.014,.059,span-.051))
    a.box('acPearl',(-w,(h+high)*.5,centre),(.058,h-high,span))
    a.box('acMilk',(w,h*.5,zone-.721),(.055,h,1.442))
    a.box('acIvory',(0,h+.016,zone-.721),(s.width,.032,1.442))
    # Main entry liner, pressure seal and a real viewing port, lifted
    # diagonally out from its jamb to approximate the compound plug linkage.
    b=Parts()
    ph=1.184 if k=='concorde' else 1.368
    def opening(u,v,r):
        return list(arc(u,v,r,6))
    prior=[(-w+.012,high*.5+v,centre+u) for u,v in opening(span-.068,high-.069,.083)]
    for mat,radius,depth in [('acPearl',.122,.012),('acFlax',.105,.023),('acSteel',.088,-.012)]:
        row1=[(-w+depth,ph+v,centre+u) for u,v in opening(2*radius,2.42*radius,.87*radius)]
        strip(b,mat,prior,row1,(1,0,0),True)
        prior=row1
    trim(b,'acFlax',(-w+.034,.889,centre),(.02,.181,.452),.034,0)
    b.pin('alloy',-w+.041,.9,centre-.135,.049,.054,0)
    b.rod('acSignal' if k=='concorde' else 'acSteel',(-w+.089,.9,centre-.135),
          (-w+.089,.94,centre+.135),.024,12)
    for j in BOTH:
        b.box('acCoal',(-w+.041,.607,centre+j*span*.38),(.026,.766,.027))
    if k in ('b727','md80'):
        trim(b,'acIvory',(-w+.078,.359,centre),(.128,.469,span*.633),.047,0)
        b.box('acBurgundy',(-w+.147,.551,centre),(.008,.043,.167))
    o.joint(b,'Cabin entry '+s.deck,'cabin_doors',(-w,.94,centre),Y,0,(-.707,0,-.39))


def shell(o,k,s):
    a=Parts()
    h,w=s.height,s.width*.5
    fwd=4.36
    length=s.pane[0]*s.windows
    end=fwd+length
    middle=(fwd+end)*.5
    _,_,wh,_,eye=s.pane
    low=eye-wh*.5-.102
    high=eye+wh*.5+.136
    # A separate cabin vignette, with a shut flight-deck partition.
    trim(a,'acPearl',(0,h*.5,fwd-1.473),(w*2,h,.062),.062)
    trim(a,'acSteel',(0,.889,fwd-1.423),(.674,1.78,.032),.041)
    trim(a,'alloy',(.197,.952,fwd-1.393),(.126,.019,.024))
    door(o,k,s,a,fwd)
    carpet={'b707':'acFelt','b727':'acNavy','dc9':'acNut','md80':'acSlate','concorde':'acCoal'}[k]
    a.box(carpet,(0,-.022,middle-.721),(2*w,.044,length+1.442))
    for side in BOTH:
        # Extrude only the shoulders and the kick panel. No pane underneath.
        roof=[(side*w*(.392+.608*cos(t)),high+(h-high)*sin(t))
              for t in np.linspace(0,pi*.5,17)]
        roof.append((0,h))
        lower=[(side*w*(.856+.144*sin(t)),low-low*cos(t)) for t in np.linspace(0,pi*.5,13)]
        for curve in (lower,roof):
            strip(a,'acIvory',[(x,y,fwd) for x,y in curve],[(x,y,end) for x,y in curve],
                  lambda v:(-side,h*.5-v[1],0))
        for i in range(s.windows):
            z=fwd+(i+.5)*s.pane[0]
            if o.id=='b722f':
                a.box('acIvory',(side*w,(low+high)*.5,z),(.021,high-low,s.pane[0]))
            else:port(a,s,side,z)
            if k in ('dc9','md80'):
                a.box('acFlax',(side*(w-.002),eye,z-s.pane[0]*.5),(.004,high-low,.004))
            if k=='concorde':
                trim(a,'acMilk',(side*(w-.009),eye-.131,z),(.018,.029,.074),.011,0)
        a.box('acSteel',(side*w*.867,.067,middle),(.05,.134,length))
        a.box('acFlax',(side*(w-.008),low,middle),(.016,.02,length))
        if o.id in SERIES:
            if o.id=='b722f':
                for station in np.arange(fwd+.12,end-.16,.28):
                    a.box('acOchre',(side*1.273,.008,station),(.024,.006,.17))
            else:
                a.box(s.seat,(side*(w-.012),low+.03,middle),(.012,.019,length-.012))
                a.box('acFlax',(side*.196,.002,middle),(.013,.003,length-.012))
    # Rear bulkhead and period-specific passenger information panels.
    a.pad('acPearl',(0,h*.5,end+.03),(w*2,h,.061),.23)
    trim(a,'acSteel',(0,.807,end-.022),(.764,1.601,.031),.04)
    if k=='md80':
        # Interior partition details, kept clear of the last row's tray.
        trim(a,'acIvory',(0,.859,end-.043),(.695,1.416,.017),.061)
        for side in BOTH:
            trim(a,'acAlum',(side*.364,.812,end-.044),(.016,1.49,.016),.005)
            for j in range(7):
                a.box('acCoal',(side*.618,.231+j*.028,end-.012),(.25,.012,.018))
        trim(a,'acPlate',(.24,.938,end-.063),(.126,.15,.022),.021)
        a.rod('acAlum',(.188,.939,end-.081),(.286,.939,end-.081),.012)
        trim(a,'acCoal',(0,1.369,end-.057),(.317,.091,.013),.012)
        for j in range(5):
            a.box('acMilk',(-.105+.048*j,1.37,end-.066),(.023,.018,.006))
    if k=='concorde':
        # Fixed seven-segment Mach 2.00 display, separate from live instruments.
        trim(a,'acBlack',(0,1.697,fwd-1.381),(.487,.177,.05),.027)
        for j in range(3):
            x=(j-1)*.106
            for v in BOTH:
                a.box('acAmber',(x,1.697+.051*v,fwd-1.352),(.057,.009,.012))
                a.box('acAmber',(x+.031*v,1.697+v*.027,fwd-1.352),(.009,.045,.012))
                if j:
                    a.box('acAmber',(x-.031*v,1.697+v*.027,fwd-1.352),(.009,.045,.012))
            if not j:
                a.box('acAmber',(x,1.697,fwd-1.352),(.059,.009,.012))
        a.box('acAmber',(-.053,1.652,fwd-1.352),(.014,.014,.009))
    else:
        for side in BOTH:
            trim(a,'acBurgundy',(.574*side,1.68,end-.021),(.183,.071,.022))
            for j in range(4):
                a.box('lamp',(.574*side-.049+.032*j,1.68,end-.035),(.017,.033,.006))
    o.save(a,'Cabin apertures '+s.deck)
    return fwd,end


def repeat(o,a,name,stations):
    start=len(o.meshes)
    o.save(a,name)
    for e in o.meshes[start:]:
        e['repeatZ']=stations


def carry_on(a,x,y,z,col):
    a.pad(col,(x,y+.098,z),(.287,.185,.477),.046,1,.017)
    for j in BOTH:
        trim(a,'acStrap',(x,y+.096,z+j*.135),(.293,.19,.028),.03,2)
    u=x-np.sign(x)*.162
    a.line('acCoal',.009,(x,y+.087,z-.071),(u,y+.087,z-.071),
           (u,y+.087,z+.071),(x,y+.087,z+.071))


def stowage(o,k,s,fwd,end):
    # Transverse profiles and hinge types are tied to the cabin variant,
    # not to the flight-deck family. Dimensions include the lower PSU.
    h,w=s.height,s.width*.5
    length=end-fwd
    z=(fwd+end)/2
    a=Parts()
    inner,low,count={'b707':(.897,1.624,4),'b727':(.866,1.611,5),
        'dc9':(.743,1.549,4),'md80':(.684,1.587,6),'concorde':(.614,1.529,5)}[k]
    open_rack=k in ('b707','dc9') and o.id!='dc95'
    for side in BOTH:
        run=w-inner-.102
        x=side*(inner+run*.5)
        a.pad('acPearl',(x,low,z),(run,.093,length),.031,2,.006)
        a.box('acCoal' if k=='md80' else 'acFlax',(side*inner,low-.012,z),
              (.034,.069,length))
        if k=='b707':
            a.line('acAlum',.014,(side*inner,low+.096,fwd),(side*inner,low+.096,end))
            # Slung hat shelf, valance and vertical brackets, open above.
            for j in range(9):
                pos=fwd+.036+j*(length-.072)/8
                a.line('acFlax',.013,(side*inner,low+.026,pos),(side*inner,low+.117,pos),
                       (side*(inner+.303),low+.354,pos),(side*(inner+.356),h-.081,pos))
                trim(a,'acIvory',(side*(inner+.283),low-.074,pos),(.411,.053,.062),.018)
            trim(a,'acIvory',(side*(inner+.183),low+.004,z),(.068,.272,length),.023,2)
            a.box('acNut',(side*(inner+.144),low-.061,z),(.01,.009,length))
        elif k=='dc9' and open_rack:
            # Early DC-9 valance and open rack.
            a.box('acDuck',(side*(inner+.081),low+.113,z),(.143,.196,length))
            a.box('acMilk',(side*inner,low+.211,z),(.045,.029,length))
            for pos in np.linspace(fwd+.042,end-.042,count+1):
                trim(a,'acFlax',(side*(inner+.007),low+.113,pos),(.012,.18,.035),.004,0)
                a.line('acAlum',.012,(side*inner,low+.219,pos),
                       (side*(inner+.144),low+.369,pos),(side*(inner+.18),h-.016,pos))
        if open_rack:
            for j in (1,3):
                carry_on(a,side*(inner+.379),low+.048,fwd+(j-.31)*length/count,
                         'acNut' if j==1 else 'acSlate')
        else:
            # Close each bin with a cambered front. One working door for
            # each aircraft equipped with hinged overhead cupboards.
            bw=length/count
            high=h-.135
            for j in range(count+1):
                t=fwd+bw*j
                trim(a,'acIvory',(x,low+(high-low)*.5,t),(run,high-low,.032),.046,2)
            for j in range(count):
                t=fwd+bw*(j+.5)
                moving=side==1 and j==2 and (k in ('b727','md80') or o.id=='dc95')
                lid=Parts() if moving else a
                rise=high-low-.082
                front=side*(inner-.032)
                lid.pad('acMilk' if k=='md80' else 'acIvory',
                        (front,low+.059+rise*.5,t),(.048,rise,bw-.057),.037,0,.009)
                trim(lid,'alloy',(front-side*.028,low+.128,t),(.018,.05,.137),.017,0)
                trim(lid,'acCoal',(front-side*.038,low+.132,t),(.009,.025,.096),.009,0)
                if k=='b727':
                    for d in BOTH:
                        lid.box('acAlum',(front-side*.026,low+.177,t+d*bw*.401),(.008,.186,.012))
                elif k=='concorde':
                    lid.box('acSteel',(front-side*.026,low+.083,t),(.004,.01,bw-.071))
                if moving:
                    carry_on(a,x,low+.047,t,'acMarine')
                    o.joint(lid,'Cabin locker '+s.deck,'overhead_bin',
                            (front,high-.018,t),Z,-radians(78 if k=='b727' else 76))
        # Louvered service strip and individually modelled reading lights.
        n={'b707':5,'b727':6,'dc9':5,'md80':6,'concorde':5}[k]
        if k=='dc9' or (k=='md80' and not mixed(o.id)):n=SERIES[o.id][3]
        for j in range(n):
            t=fwd+.57+j*SERIES[o.id][2] if k=='dc9' else fwd+(j+.5)*length/n
            if k=='md80':
                pitch=SERIES[o.id][2]
                if mixed(o.id):
                    forward,_,start=mixed_layout(o.id)
                    t=fwd+(forward[j] if j<len(forward) else start+(j-len(forward))*pitch)
                else:
                    t=fwd+.625+j*pitch
            trim(a,'acFlax' if k=='b707' else 'acPearl',(x,low-.051,t),(.44,.027,.371),.023,1)
            four=mixed(o.id) and j<len(mixed_layout(o.id)[0])
            lamps=2 if four or k=='concorde' or (s.engines==2 and side<0) else 3
            if k=='md80':
                for j in range(5):
                    a.box('acSlate',(x,low-.066,t-.153+j*.008),(.282,.004,.004))
                for sign in BOTH:
                    a.pin('acAlum',x+sign*.18,low-.064,t+.136,.008,-.006,1)
            for i in range(lamps):
                v=x+(i-((lamps-1)*.5 if k=='md80' else 1))*.116
                a.pin('acSteel',v,low-.065,t-.074,.039,-.013,1)
                a.pin('lamp',v,low-.078,t-.074,.028,-.009,1)
                a.pin('acCoal',v,low-.064,t+.049,.033,-.017,1)
                a.pin('alloy',v,low-.081,t+.049,.02,-.008,1)
                a.box('acAmber',(v,low-.067,t+.123),(.042,.009,.022))
            if k=='md80':
                a.box('acIvory',(side*(inner-.022),low-.013,t),(.011,.034,.056))
        if k=='b727':
            trim(a,'acCoal',(side*.048,h-.018,z),(.079,.047,length),.013,2)
            for j in range(9):
                base=fwd+(j+.5)*length/9
                trim(a,'acPearl',(side*.42,h-.037,base),(.595,.037,.546),.018,1)
                trim(a,'lamp',(side*.442,h-.058,base),(.447,.011,.427),.015,1)
                if j%3==1:
                    a.box('acAmber',(side*.201,h-.067,base),(.082,.016,.306))
        elif k=='md80':
            a.box('acGlow',(side*.553,h-.114,z),(.071,.051,length))
            trim(a,'acIvory',(side*.644,h-.054,z),(.183,.087,length),.037,2)
        elif k=='b707':
            trim(a,'acIvory',(side*.401,h-.058,z),(.257,.114,length),.032,2)
            for j in range(6):
                a.box('lamp',(side*.181,h-.033,fwd+(j+.5)*length/6),(.347,.062,length/6-.057))
        elif k=='dc9':
            trim(a,'acMilk',(side*.489,h-.043,z),(.348,.079,length),.039,2)
            a.box('lamp',(side*.345,h-.083,z),(.104,.022,length))
        else:
            trim(a,'acIvory',(side*.417,h-.078,z),(.184,.164,length),.064,2)
            a.box('acGlow',(side*.347,h-.149,z),(.041,.047,length))
    o.save(a,'Cabin stowage '+s.deck)


def passenger_chair(a,k,x,width,premium,upholstery):
    # Backrest stations specify the taper at waist, shoulders and crown.
    # The forward seatbelt rests above the cushion with a centre lap buckle.
    mat,insert,top,profile={
        'b707':('acFlax','acCream',1.081,(.96,1,.98,.948)),
        'b727':('acViolet','acSlate',1.105,(.946,.998,.976,.813)),
        'dc9':('acFlame','acFlame',1.048,(1,.973,.949,.937)),
        'md80':('acMarine','acBlue',1.083,(.947,1,.863,.792)),
        'concorde':('acNavy','acMarine',1.104,(1,.959,.893,.813))
    }[k]
    if k in ('b707','b727','md80'):mat=upholstery
    if k=='md80':
        insert={'acLake':'acDuck','acMarine':'acBlue','acBlue':'acSlate',
                'acFlame':'acNut','acBurgundy':'acViolet','acNavy':'acMarine'}[mat]
    if k=='dc9':
        mat=upholstery
        insert={'acLake':'acDuck','acDuck':'acMarine','acFlame':'acFlame',
                'acMarine':'acBlue','acBurgundy':'acViolet'}[mat]
    if premium:
        top=1.117
        mat,insert='acNavy','acMarine'
    w=width-.055
    d=.457 if k!='concorde' else .482
    a.pad(mat,(x,.406,0),(w,.13,d),.044,1,.018)
    a.pad(insert,(x,.463,-.021),(w*.93,.049,d*.812),.023,1,.011)
    back=[]
    for y,t,zsize,z in ((.403,profile[0],.102,.169),(.66,profile[1],.117,.197),
                        (top-.074,profile[2],.107,.24),(top,profile[3],.081,.241)):
        back.append([(x+u,y,z+v) for u,v in arc(w*t,zsize,.041)])
    a.loft(mat,back)
    if k=='b707':
        a.pad('acCream',(x,.753,.149),(w*.826,.493,.094),.048,2,.022)
        for i in range(4):
            a.rod('acFlax',(x+(i-1.5)*.078,.551,.101),(x+(i-1.5)*.078,.969,.101),.0024,6)
        # Cloth antimacassar folds over the shoulder at the same inclination.
        cover=[]
        def hem(y,z,theta):
            cover.append([(x+u,top+y+t*sin(theta),z-t*cos(theta))
                         for u,t in arc(w*.816,.006,.0024,3)])
        hem(-.144,.095,0)
        hem(-.059,.095,0)
        for t in np.linspace(0,pi/2,7):
            hem(-.013+.019*sin(t),.114-.019*cos(t),t)
        for t in np.linspace(pi/2,pi,7):
            hem(-.013+.019*sin(t),.269-.019*cos(t),t)
        hem(-.044,.293,pi)
        hem(-.072,.298,pi)
        a.loft('acMilk',cover)
        a.rod('acCream',(x-w*.394,top-.063,.301),(x+w*.394,top-.063,.301),.0016,6)
    elif k=='b727':
        a.pad('acSlate',(x,.729,.145),(w*.859,.434,.09),.042,2,.017)
        a.pad(mat,(x,top-.071,.167),(w*.946,.17,.137),.056,2,.023)
        for i in range(5):
            a.rod('acSeam',(x+(i-2)*.067,.547,.099),(x+(i-2)*.067,.88,.099),.0027,6)
        for i in range(5):
            a.box('acSeam',(x,.575+.071*i,.098),(.324,.005,.003))
    elif k=='dc9':
        a.pad(insert,(x,.756,.137),(w*.887,.534,.101),.061,2,.021)
        # Early SAS cabin photo: white removable cloth wrapped over the
        # seat crown. Stop the rear hem above the folding tray latch.
        if mat in ('acLake','acDuck','acMarine'):
            cover=[]
            for y,z,angle in ((.896,.083,0),(.989,.083,0),(1.013,.086,.32),
                               (1.036,.107,.90),(1.052,.156,1.48),
                               (1.052,.266,pi/2),(1.043,.284,2.36),
                               (1.024,.296,pi),(.998,.3,pi)):
                cover.append([(x+u,y+t*sin(angle),z-t*cos(angle))
                              for u,t in arc(w*.641,.004,.0016,3)])
            a.loft('acMilk',cover)
            a.rod('acIvory',(x-w*.312,.903,.0805),(x+w*.312,.903,.0805),.0013,6)
        for side in BOTH:
            a.line('acOchre',.003,(x+side*.156,.558,.086),(x+side*.156,.949,.086),
                   (x+side*.132,.995,.086))
        trim(a,'acIvory',(x,.64,.259),(w*.893,.312,.041),.038)
        trim(a,'acNut',(x,.548,.281),(w*.758,.091,.014),.012)
        # Pocket insert and sewn lip below the tray's swept area.
        a.box('acFlax',(x,.594,.282),(w*.759,.009,.016))
        a.box('acMilk',(x-.018,.622,.281),(w*.49,.052,.004))
        for i in range(3):
            a.box('acSignal' if not i else 'acDuck',
                  (x-.023,.64-.011*i,.284),(w*(.395-.064*i),.004,.001))
    elif k=='md80':
        a.pad(insert,(x,.712,.141),(w*.911,.421,.093),.057,2,.016)
        a.pad('acNavy' if premium else mat,(x,top-.034,.174),
              (w*(1.046 if premium else .924),.202,.153),.071,2,.029)
        if not premium:
            if mat in ('acLake','acBlue'):
                # Cloth headrest cover over the rounded top on period rows.
                # Rotate the thickness axis at the crown so that the fabric
                # neither inverts its back face nor collapses on horizontal runs.
                a.loft('acMilk',[[(x+q*w,top+y+dr*sin(t),z-dr*cos(t))
                    for q,dr in ((-.32,0),(.32,0),(.32,.006),(-.32,.006))]
                    for y,z,t in ((-.082,.092,0),(.017,.092,.17),(.058,.111,.85),
                                  (.072,.156,pi/2),(.071,.221,1.91),(.042,.251,2.52),
                                  (.004,.274,pi))])
            elif mat in ('acBurgundy','acNavy'):
                for side in BOTH:
                    a.pad(mat,(x+side*w*.357,top-.038,.111),(.083,.155,.098),.037,2,.01)
            elif mat=='acFlame':
                trim(a,'acNut',(x,top-.013,.094),(w*.683,.114,.027),.03)
            for side in BOTH:
                a.line('acSeam',.0028,(x+side*w*.296,.536,.092),
                       (x+side*w*.296,.824,.092),(x+side*w*.244,.883,.099))
        for j in range(3):
            a.box('acSignal' if not j else 'acDuck',(x,.637-.013*j,.28),(w*(.398-j*.053),.004,.002))
        if premium:
            for side in BOTH:
                a.pad('acNavy',(x+side*w*.41,top-.039,.122),(.091,.168,.121),.041)
                a.rod('acSeam',(x+side*w*.28,.561,.094),(x+side*w*.28,.88,.094),.003)
    else:
        a.pad('acMarine',(x,.744,.149),(w*.742,.476,.099),.093,2,.024)
        for side in BOTH:
            a.pad('acNavy',(x+side*w*.411,.763,.128),(.074,.457,.143),.036,2,.017)
            a.line('acIce',.003,(x+side*w*.33,.581,.083),(x+side*w*.33,.865,.083),
                   (x+side*w*.284,.939,.102))
        a.pad('acNavy',(x,top-.01,.181),(w*.939,.186,.189),.067,2,.023)
        trim(a,'acPearl',(x,top-.079,.259),(.033,.046,.024))
    if k!='dc9':
        trim(a,'acCoal',(x,.559,.267),(w*.832,.147,.011),.019)
        trim(a,'acIvory',(x+.024,.596,.274),(w*.546,.122,.009),.004)
        trim(a,'acSlate' if k!='b707' else 'acNut',(x,.544,.28),(w*.788,.106,.014),.014)
    # Sewn card pocket and latch plate above each belt clasp.
    pocket='acNut' if k in ('b707','dc9') else 'acSlate'
    for d2 in BOTH:
        u=x+d2*w*(.367 if k=='dc9' else .386)
        a.rod(pocket,(u,.504,.289),(u,.591,.289),.003,6)
        a.pin('acAlum',x+d2*.025,.51,-.083,.0033,.004,1)
    if k!='dc9':
        for i in range(3):
            a.box('acCitrus' if not i else 'acCoal',
                  (x+.016,.642-i*.01,.2795),(w*(.392-i*.047),.004,.002))
    for j in BOTH:
        a.rod('acStrap',(x+j*w*.419,.497,.088),(x+j*.023,.501,-.081),.014,8)
    trim(a,'acAlum',(x,.502,-.081),(.076,.018,.048),.006,1)
    a.box('acCoal',(x+.012,.512,-.081),(.047,.007,.033))


def seatblock(o,k,s,stations,premium=False):
    rows=Parts()
    label='Cabin first' if premium else 'Cabin economy'
    if premium:
        layout=(2,2)
        pitch=.616
    else:
        layout=(3,3) if k in ('b707','b727') else ((2,2) if k=='concorde' else (2,3))
        pitch={'b707':.477,'b727':.475,'dc9':.472,'md80':.47,'concorde':.477}[k]
    aisle=-.244 if layout==(2,3) else 0
    nearest=None
    clearance=.257 if premium else (.237 if k!='concorde' else .23)
    for side,n in zip(BOTH,layout):
        separation=n*pitch
        xc=aisle+side*(clearance+separation*.5)
        for dz in (-.126,.093):
            rows.pin('acSteel',xc-separation*.488,.336,dz,.022,separation*.976,0)
        for d in BOTH:
            x=xc+d*separation*.314
            trim(rows,'alloy',(x,.038,0),(.057,.059,.434),.017,1)
            rows.line('acSteel',.026,(x,.057,.184),(x,.324,.091),(x,.333,-.136),(x,.057,-.12))
            if k=='concorde' or premium:
                rows.box('acCoal',(x,.185,0),(.04,.254,.198))
        for i in range(n+1):
            u=aisle+side*(clearance+i*pitch)
            if k=='dc9':
                trim(rows,'acIvory',(u,.472,.073),(.041,.321,.263),.048,0)
                trim(rows,'acIvory',(u,.626,-.007),(.048,.071,.409),.026,0)
                trim(rows,'acNut',(u,.667,-.012),(.044,.019,.327),.008,1)
                rows.pin('acSteel',u-.024,.624,-.171,.013,.048,0)
                rows.pin('acCoal',u-.026,.624,-.171,.008,.052,0)
                trim(rows,'acSteel',(u,.678,-.102),(.033,.006,.062),.003,1)
            elif k=='concorde' or premium:
                trim(rows,'acSteel',(u,.454,.019),(.05,.339,.358),.024,0)
                rows.pad('acNavy',(u,.634,-.022),(.075,.061,.431),.024,0,.012)
                rows.pin('acAlum',u-.039,.609,-.176,.016,.078,0)
            else:
                rows.rod('alloy',(u,.339,.14),(u,.618,.09),.016)
                trim(rows,'alloy',(u,.606,-.008),(.04,.042,.377),.014,0)
                trim(rows,'acNut' if k=='b707' else 'acCoal',(u,.637,-.017),(.047,.039,.38),.017,0)
                rows.pin('acPearl',u-.024,.598,-.123,.009,.048,0)
                if k=='md80':
                    trim(rows,'acAlum',(u,.658,-.116),(.031,.007,.113),.003,1)
                    rows.pin('acCoal',u,.662,-.143,.009,.003,1)
                    for j in range(3):
                        rows.box('acPlate',(u,.663,-.11+.013*j),(.015,.004,.006))
        for i in range(n):
            x=aisle+side*(clearance+(i+.5)*pitch)
            passenger_chair(rows,k,x,pitch,premium,s.seat)
            active=side==1 and i==0 and k!='concorde' and not premium
            if k in ('b707','b727'):
                # Retaining catch is mounted to the back shell above the tray.
                trim(rows,'acSteel',(x,.993 if active else .975,.29),
                     (.041,.027,.047 if active else .036),.006)
            if active:
                nearest=x
                continue
            mat='acPlate' if k=='concorde' else 'acPearl'
            trim(rows,mat,(x,.832,.311),(.363,.243,.018),.025)
            trim(rows,'alloy',(x,.975,.311),(.056,.018,.03))
            # Two-piece back-shell latch and a captive centre screw.
            rows.pin('acSteel',x,.974,.326,.008,.004)
            rows.box('acCoal',(x,.974,.3305),(.01,.0018,.0014))
            for d in BOTH:
                rows.pin('acSteel',x+.16*d,.731,.316,.011,.006)
                rows.rod('acSteel',(x+.16*d,.732,.304),(x+.16*d,.49,.253),.008)
    repeat(o,rows,label,stations)
    if nearest is not None:
        hinges=Parts()
        for d in BOTH:
            hinges.rod('alloy',(nearest+.174*d,.511,.258),(nearest+.174*d,.711,.334),.008)
        trim(hinges,'alloy',(nearest,.993,.319),(.068,.019,.027),.007)
        repeat(o,hinges,'Cabin tray fittings',stations)
        # Only the near tray operates. The remaining repetitions stay stowed.
        shadow=Parts()
        trim(shadow,'acPearl',(nearest,.842,.34),(.361,.237,.018),.019)
        repeat(o,shadow,'Cabin stowed trays',stations[1:])
        pivot=(nearest,.713,stations[0]+.34)
        b=Parts()
        b.pad('acIvory',(nearest,.842,pivot[2]),(.361,.239,.02),.019)
        trim(b,'acPearl',(nearest,.84,pivot[2]-.012),(.333,.205,.008),.016)
        stem(b,'acFlax',nearest+.105,.886,pivot[2]-.019,.042,.005,20)
        b.pin('acSteel',nearest-.145,.716,pivot[2],.012,.29,0)
        o.joint(b,'Cabin table '+s.deck,'tray',pivot,X,pi*.5)
    return len(stations)*sum(layout)


def service(o,k,s,fwd,end):
    a=Parts()
    # Entrance exhibits independent of the closed cockpit door.
    if k=='b707':
        # Coat locker and lined curtains.
        a.pad('acWalnut',(1.148,.859,fwd-.68),(.847,1.729,1.128),.064)
        for i in range(2):
            trim(a,'acNut',(.716,.875,fwd-.947+i*.54),(.024,1.612,.523),.043,0)
            a.box('champagne',(.697,.904,fwd-.738+i*.113),(.024,.217,.017))
        for d in BOTH:
            for i in range(6):
                a.pin('acNut',d*(.813+.093*i),.052,fwd+.081,.052,1.571,1)
    elif k=='b727':
        a.pad('acPearl',(1.081,.81,fwd-.671),(.867,1.609,1.201),.073)
        for j in range(3):
            z=fwd-1.038+.363*j
            trim(a,'acSteel',(.625,.491,z),(.039,.902,.337),.027,0)
            a.box('alloy',(.599,.783,z),(.041,.034,.264))
            a.box('acSignal',(.597,.568,z),(.028,.061,.103))
            trim(a,'acPlate',(.637,1.227,z),(.042,.426,.343),.018,0)
            a.box('acBlack',(.61,1.223,z),(.023,.278,.255))
        a.box('acBlack',(1.063,1.617,fwd-.68),(.802,.019,1.137))
        trim(a,'acPearl',(0,1.681,end-.069),(.418,.148,.037))
        a.box('acCoal',(0,1.68,end-.098),(.294,.054,.027))
    elif k=='dc9':
        a.pad('acDuck',(.917,.646,fwd-.652),(.923,1.283,1.202),.067)
        trim(a,'acMilk',(.917,1.283,fwd-.653),(.952,.043,1.201),.054,1)
        for i in range(2):
            trim(a,'acIvory',(.449,.568,fwd-.944+.581*i),(.024,1.023,.533),.026,0)
            a.box('acSteel',(.431,.891,fwd-.944+.581*i),(.021,.027,.289))
        for j in range(3):
            a.pin('acAlum',.777,1.309,fwd-.934+j*.27,.073,.234,1)
            t=fwd-.934+j*.27
            a.pin('acCoal',.777,1.544,t,.06,.028,1)
            a.line('acCoal',.011,(.714,1.501,t),(.667,1.501,t),
                   (.667,1.369,t),(.714,1.369,t))
            a.pin('acAlum',.777,1.572,t,.023,.015,1)
        for i in range(2):
            t=fwd-.944+.581*i
            for j in range(3):
                a.box('acFlax',(.434,.237+.194*j,t),(.008,.008,.481))
                trim(a,'acSteel',(.427,.308+.194*j,t),(.017,.031,.128),.006,0)
                a.box('acCoal',(.416,.308+.194*j,t),(.006,.017,.096))
            for j in range(6):
                a.box('acMist',(.434,1.02-.014*j,t),(.01,.006,.243))
    elif k=='md80':
        # Forward closet and coat hangers visible in the N223AA cabin view.
        a.pad('acSlate',(.997,.88,fwd-.65),(.849,1.712,1.079),.062)
        for t in (fwd-.94,fwd-.495):
            for j in range(4):
                y=.28+.237*j
                trim(a,'acPlate',(.567,y,t),(.022,.214,.398),.012,0)
                a.box('acAlum',(.547,y+.052,t),(.016,.023,.153))
                a.pin('acCoal',.553,y-.016,t,.012,-.014,0)
            trim(a,'acSteel',(.568,1.41,t),(.019,.502,.391),.031,0)
            a.pin('acMilk',.559,1.491,t-.13,.021,-.025,0)
        for d in BOTH if mixed(o.id) else ():
            x=d*.926
            z=fwd+mixed_layout(o.id)[1]
            trim(a,'acPearl',(x,.794,z),(1.012,1.587,.074),.127)
            a.line('acCoal',.009,(x-.222,1.295,z-.072),(x,1.407,z-.072),
                   (x+.222,1.295,z-.072),(x-.222,1.295,z-.072))
            a.rod('alloy',(x,1.406,z-.072),(x,1.478,z-.068),.009)
            trim(a,'acBurgundy',(x-d*.391,1.467,z-.046),(.167,.063,.019))
    else:
        # Narrow Concorde galley with urns and a bank of shallow drawers.
        trim(a,'acSteel',(.818,.682,fwd-.691),(.702,1.375,1.133),.051)
        for i in range(2):
            v=fwd-.961+.544*i
            for j in range(4):
                trim(a,'acPearl',(.453,.155+j*.226,v),(.037,.209,.515),.014,0)
                a.box('alloy',(.426,.181+j*.226,v),(.024,.019,.165))
            a.pin('acCoal',.769,1.369,v,.094,.247,1)
            a.pin('acAlum',.769,1.604,v,.1,.028,1)
            a.pin('bezel',.769,1.641,v,.039,.033,1)
    o.save(a,'Cabin service '+s.deck)


# Three-person common flight deck by family. A cabin is a furnished sample,
# not a claim that every customer used the same pitch or upholstery.
SERIES={
    # ACAP 2.4.1 mixed pitches. Rows shown are the forward cabin sample.
    'md81':('MD-81','acLake',.8382,6),
    'md80':('MD-82','acMarine',.8128,4),
    'md83':('MD-83','acBlue',.8382,6),
    'md87':('MD-87','acFlame',.7874,5),
    'md88':('MD-88','acBurgundy',.8128,6),
    'md90':('MD-90-30','acNavy',.8128,3),
    'dc91':('DC-9-15','acLake',.8382,4),
    'dc92':('DC-9-21','acDuck',.8128,4),
    'dc9': ('DC-9-32','acFlame',.8382,5),
    'dc94':('DC-9-41','acMarine',.8636,6),
    'dc95':('DC-9-51','acBurgundy',.8636,6),
    'b701':('707-120','acFlax',.889,5),
    'b701b':('707-120B','acBurgundy',.864,5),
    'b702':('707-220','acDuck',.864,5),
    'b703':('707-320','acBlue',.889,5),
    'b707':('707-320B','acSlate',.864,5),
    'b703c':('707-320C','acLake',.813,5),
    'b704':('707-420','acNavy',.914,5),
    'b721':('727-100','acBlue',.864,5),
    'b721c':('727-100C','acMist',.813,5),
    'b721qc':('727-100QC','acMarine',.838,5),
    'b727':('727-200','acViolet',.864,6),
    'b722a':('727-200 Advanced','acBurgundy',.813,6),
    'b722f':('727-200F Advanced','acCoal',0,0),
}


def freight_sample(o,s,fwd,end):
    a=Parts()
    middle=(fwd+end)/2
    for side in BOTH:
        for j in range(11):
            z=fwd+.118+j*.518
            a.line('acAlum',.017,(1.66*side,.074,z),(1.729*side,1.144,z),
                   (1.541*side,1.709,z),(1.059*side,2.001,z))
            a.box('acSteel',(1.627*side,.168,z),(.031,.266,.414))
            a.box('lamp',(.739*side,2.042,z),(.102,.022,.426))
        for x in (.284,.889,1.338):
            x*=side
            a.box('acSteel',(x,.008,middle),(.102,.022,end-fwd))
            for z in np.arange(fwd+.093,end-.04,.181):
                a.pin('acAlum',x-.044,.029,z,.021,.088,0)
        for z in np.arange(fwd+.192,end,.449):
            a.box('acOchre',(1.483*side,.041,z),(.116,.074,.078))
    # One restrained sample load. The net returns over the crown to the
    # far rail, with each strand clipped to the edges of the pallet face.
    a.box('acPlate',(0,.081,end-1.198),(2.776,.071,2.243))
    face=end-2.269
    for j in range(3):
        y=.314+j*.394
        n=(5,4,6)[j]
        w=2.658/n
        for i in range(n):
            x=(i-(n-1)/2)*w
            mat=('acFlax','acCream','acPearl','acFlax')[(i+3*j)%4]
            a.pad(mat,(x,y,end-1.198),(w-.009,.387,2.104),.013)
            a.box('acFelt',(x,y,face+.017),(.036,.38,.003))
            if (i+j)%3!=1:
                a.box('acMilk',(x-w*.268,y+.068,face+.016),(.122,.084,.003))
                for dx in (-.044,-.032,-.016,.001,.008,.019,.033):
                    a.box('acCoal',(x-w*.268+dx,y+.074,face+.013),(.004,.04,.002))
    for z in np.arange(end-2.142,end-.183,.292):
        a.line('acCoal',.012,(-1.349,.127,z),(-1.349,1.31,z),(1.349,1.31,z),(1.349,.127,z))
    for side in BOTH:
        # Two diagonal families, slightly offset in depth at the crossings.
        for offset in np.arange(-2.31,1.30,.286):
            low=max(.123,.123-1.34-offset)
            high=min(1.313,.123+1.34-offset)
            if low<high:
                a.line('acStrap',.008,(side*(offset+low-.123),low,face+side*.005),
                       (side*(offset+high-.123),high,face+side*.005))
    for y in (.126,1.314):
        a.line('acCoal',.016,(-1.351,y,face),(1.351,y,face))
    for x in np.arange(-1.273,1.32,.422):
        a.box('acAlum',(x,.089,face-.034),(.092,.055,.036))
        a.box('acOchre',(x,.142,face-.024),(.046,.063,.019))
        a.line('acCoal',.012,(x,.109,face-.012),(x,1.324,face-.012),(x,1.324,end-.12),(x,.128,end-.12))
    for side in BOTH:
        for z in np.arange(fwd+.245,end-.27,.518):
            a.box('acPlate',(side*1.599,.306,z),(.054,.078,.144))
            a.line('acAlum',.011,(side*1.573,.303,z-.05),(side*1.526,.346,z-.045),
                   (side*1.526,.346,z+.045),(side*1.573,.303,z+.05))
    o.save(a,'Freighter roller beds and tied pallet')
    return [fwd+.61,fwd+1.467,fwd+2.238]


def convertible_fittings(o,fwd,end):
    a=Parts()
    for side in BOTH:
        for z in np.arange(fwd+.251,end-.16,.54):
            a.box('acSteel',(side*1.524,.013,z),(.098,.022,.468))
            a.box('acOchre',(side*1.526,.028,z),(.063,.017,.102))
    if o.id=='b721qc':
        for j in range(2):
            z=fwd+2.24+j*1.676
            a.box('acAlum',(0,.011,z),(3.158,.016,.029))
            for x in (-.152,.152):
                a.pin('acCoal',x,.022,z,.012,.006,1)
    o.save(a,'QC seat pallets' if o.id=='b721qc' else 'Convertible restraint fittings')


def mixed(model):
    return model in MD_MIXED


def mixed_layout(model):
    return MD_MIXED[model]


def cabin(o,k,s):
    fwd,end=shell(o,k,s)
    if o.id=='b722f':
        return fwd,end,freight_sample(o,s,fwd,end),0
    if o.id in ('b721c','b721qc','b703c'):convertible_fittings(o,fwd,end)
    stowage(o,k,s,fwd,end)
    service(o,k,s,fwd,end)
    count,pitch,start={
        'b707':(5,.864,.697),'b727':(6,.864,.648),'dc9':(5,.838,.57),
        'md80':(4,.812,2.859),'concorde':(5,.965,.677)
    }[k]
    if o.id in SERIES:
        _,_,pitch,count=SERIES[o.id]
    if k=='md80':start=mixed_layout(o.id)[2] if mixed(o.id) else .625
    rows=[fwd+start+j*pitch for j in range(count)]
    if o.id in ('b701','b703','b704'):
        # Three generous forward pairs followed by the six-abreast cabin.
        rows=[fwd+.577+j*.995 for j in range(3)]+[fwd+3.56,fwd+3.56+pitch]
        seats=seatblock(o,k,s,rows[:3],True)+seatblock(o,k,s,rows[3:])
    else:seats=seatblock(o,k,s,rows)
    if mixed(o.id):
        seats+=seatblock(o,k,s,[fwd+t for t in mixed_layout(o.id)[0]],True)
    return fwd,end,rows,seats


def views(o,k,s,fwd,end,rows):
    labels=[]
    w,x,h,*_,rear=s.shell
    def shot(name,eye,target,fov):
        o.view(eye,target,fov)
        labels.append(name.split('|'))
    shot('機長座位|Captain’s seat|機長席',(-x,1.303,.265),(-.66*x,.923,-.623),71)
    shot('駕駛艙全景|Flight deck|操縦室全景',(0,1.366,.886),(0,.779,-.451),78)
    shot('左側飛行儀表|Captain’s instruments|機長側計器',(-x+.119,1.091,-.048),(-x,.863,-.625),51)
    shot('中央推力台|Thrust quadrant|推力レバー',(.089,1.121,.201),(0,.521,-.092),55)
    shot('中央引擎儀表|Engine instruments|エンジン計器',(.012,1.046,-.089),(0,.828,-.625),52)
    aisle=-.244 if s.engines==2 else 0
    eye=1.436 if k=='concorde' else 1.491
    if mixed(o.id):
        shot('頭等艙與隔板|First class|ファーストクラス',(0,1.45,fwd-.328),(0,.871,fwd+1.729),83)
    elif o.id=='md88':
        shot('旅客座艙|Passenger cabin|旅客室',(aisle,1.514,fwd-.215),(aisle,.968,rows[2]),80)
    elif k=='concorde':
        shot('超音速客艙|Supersonic cabin|超音速客室',(0,eye,fwd-.272),(0,.893,rows[2]),79)
    else:
        shot('旅客座艙|Passenger cabin|旅客室',(aisle,eye,fwd-.392),(aisle,.892,rows[2]),82)
    shot('走道前望|Forward aisle|通路から前方へ',(aisle,eye,end-.175),(aisle,1.02,rows[0]),74)
    if k!='concorde':
        tray=3 if o.id in ('b701','b703','b704') else 0
        shot('座椅餐桌|Seat tray|座席テーブル',(aisle+.268,1.179,rows[tray+1]-.062),
             (aisle+.471,.787,rows[tray]+.377),63)
    else:
        shot('馬赫數顯示|Mach display|マッハ数表示',(-.114,1.224,fwd+.652),(0,1.639,fwd-1.273),49)
    shot('窗邊座位|Window seats|窓側席',(aisle+.052,1.311,rows[-2]-.341),
         (s.width*.5-.335,.871,rows[-2]+.144),69)
    shot('客艙入口|Entry vestibule|乗降口',(.176,1.284,fwd+.185),
         (-s.width*.5,.868,fwd-.712),71)
    if k in ('b727','md80'):
        doorz=fwd+2.5*(end-fwd)/(5 if k=='b727' else 6)
        shot('翻蓋行李櫃|Overhead locker|手荷物入れ',(aisle-.119,1.288,doorz-.469),
             (s.width*.5-.446,1.76,doorz),56)
    elif k=='b707':
        shot('開放式行李架|Hat rack|ハットラック',(.197,1.421,fwd+.365),(-1.321,1.689,fwd+.964),53)
    elif k=='dc9':
        shot('前艙茶水區|Forward galley|前方ギャレー',(-.664,1.463,fwd-.124),(.742,1.018,fwd-.63),72)
    else:
        shot('雙座與小舷窗|Seat pair and windows|二人席と小窓',(.176,1.232,rows[1]-.472),
             (-.784,.917,rows[1]+.049),78)
    shot('操縱盤與腳蹬|Wheel and pedals|操縦輪とペダル',
         (-x+.269,.762,.167),(-x,.471,-.368),83)
    shot('頂板開關|Overhead controls|天井スイッチ',(0,1.113,.388),(0,h-.144,-.124),76)
    if s.engines>2:
        pos={'b707':1.402,'b727':1.324,'concorde':1.428}[k]
        shot('飛航工程師席|Engineer’s station|航空機関士席',
             (-.451,1.427,pos-.197),(w-.196,1.073,pos),66)
        shot('工程師系統台|Systems console|システムパネル',
             (.271,1.341,pos+.038),(w-.219,1.127,pos+.014),74)
    else:
        shot('側窗與斷路器|Sidewall and breakers|側窓とブレーカー',
             (-.074,1.411,.729),(.883,1.034,rear-.43),71)
    return labels


def build(o,k):
    if k.startswith('b74'):
        from arc_jumbo import build_jumbo
        return build_jumbo(o,k)
    if k in SERIES:
        deck,seat,_,_=SERIES[k]
        k='md80' if deck.startswith('MD-') else 'dc9' if deck.startswith('DC-9') else 'b707' if deck.startswith('707') else 'b727'
        s=FITS[k]._replace(deck=deck,seat=seat)
        if k=='dc9':
            s=s._replace(windows=dict(dc91=7,dc92=7,dc9=8,dc94=10,dc95=10)[o.id])
        if k=='md80':
            # The analogue and EFIS fits represent selected aircraft.
            # Preserve 2+2 ahead of the divider only on mixed-class samples.
            suite='MD-90 EFIS / EIS' if o.id=='md90' else 'MD-80 analogue' if o.id in ('md81','md83') else 'MD-80 EFIS'
            s=s._replace(suite=suite,windows=11 if mixed(o.id) else 9 if o.id=='md87' else 10)
        if o.id.startswith('b721'):s=s._replace(windows=10)
    else:s=FITS[k]
    structure(o,k,s)
    flight_instruments(o,k,s)
    quadrant(o,k,s)
    overhead(o,k,s)
    flight_crew(o,k,s)
    fwd,end,rows,passengers=cabin(o,k,s)
    labels=views(o,k,s,fwd,end,rows)
    if o.id=='b722f':
        # Replace all six passenger-only cameras. Keep crew and tiller views.
        shots=[
            ('主貨艙|Cargo deck|主貨物室',(0,1.36,fwd-.172),(0,.818,end-2.3)),
            ('貨盤鎖|Pallet lock|パレットロック',(1.05,.78,fwd+.233),(1.49,.042,fwd+1.097)),
            ('地板滾輪|Floor rollers|床ローラー',(.106,.58,fwd+.226),(.315,.038,fwd+1.063)),
            ('貨網|Cargo net|貨物ネット',(-.56,1.58,fwd+1.364),(-.59,.924,end-2.229)),
            ('前門|Forward entry|前方乗降口',(.204,1.298,fwd+.442),(-1.608,.923,fwd-.723)),
            ('貨艙框架|Frames|フレーム',(-.046,1.077,fwd+.573),(1.507,1.474,fwd+1.803))]
        for i,(name,eye,target) in enumerate(shots,5):
            labels[i]=name.split('|')
            o.views[i]=dict(eye=eye,target=target,fov=72)
    return dict(suite=s.suite,deck=s.deck,engines=s.engines,width=s.width,height=s.height,
                seats=passengers+(3 if s.engines>2 else 2),labels=labels)
