"""Factory transports and production freighters, in metres, +Z aft.
References, equipment choices and limits in models/blender/arc-freight.md.

The flight deck and main hold occupy separate demonstration stations. Cargo
frames and floor hardware are instanced along Z, never the entire hold.
"""
from math import pi, sin, cos, radians, tau
import numpy as np
from typing import NamedTuple

from executive_interiors import Parts, PALETTE, arc
from ga_commute import block, tube, ring, repeat, sling, rotary, array

ST,XL,LCF,B6,B7,ATR='beluga belugaxl dreamlifter b763f b77f atr72f'.split()
JETS=(LCF,B6,B7)
SIDES=(-1,1)
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
FRONT=-.659
PALETTE.update(
    frAsh=(.265,.307,.349),frIce=(.683,.754,.775),frDusk=(.09,.126,.172),
    frAzure=(.044,.105,.188),frIndigo=(.035,.052,.099),frSalt=(.716,.694,.613),
    frAL=(.5,.553,.582),frMarine=(.071,.138,.175),frSeal=(.018,.021,.024),
    frSand=(.583,.463,.32),frCoffee=(.203,.12,.076),frClay=(.314,.194,.128),
    frPecan=(.134,.079,.057),frParch=(.786,.749,.641),frNight=(.021,.03,.04),
    frWool=(.65,.628,.577),frSteel=(.123,.183,.248),frTin=(.351,.414,.461),
    frYellow=(.981,.549,.034),frGreen=(.343,.43,.354),frTinGreen=(.422,.452,.239),
    frMint=(.676,.731,.665),frRust=(.412,.112,.058),frWhite=(.848,.854,.829),
    frApricot=(.981,.432,.121),frStraw=(.661,.398,.171),frBox=(.448,.274,.138),
    frTurq=(.029,.316,.384),frBelt=(.067,.075,.093),frBronze=(.441,.306,.206))


class Ship(NamedTuple):
    deck: str
    suite: str
    c: float                # control centres
    w: float                # flight deck half beam
    h: float
    crown: float            # glare shield
    post: float             # front corner
    rake: float
    quarter: float
    aft: float              # flight deck pressure partition
    panel: str
    trim: str
    seat: str
    beam: float             # cargo envelope
    rise: float
    run: float
    entry: str


SPEC={
    ST:Ship('A300-600ST','EFIS / ECAM',.523,1.212,1.767,1.133,.809,.282,.198,1.628,
            'frAsh','frIce','frAzure',7.10,6.70,39.,'crew_door'),
    XL:Ship('A330-743L','A330 EIS / ECAM',.542,1.253,1.811,1.125,.866,.387,.275,1.766,
            'frDusk','frAsh','frIndigo',8.10,7.10,46.,'crew_door'),
    LCF:Ship('747-400 LCF','747 EFIS / EICAS',.503,1.193,1.844,1.172,.782,.323,.306,1.987,
             'frCoffee','frSand','frWool',6.30,6.90,30.,'crew_door'),
    B6:Ship('767-300F LDS','Collins LDS / EICAS',.49,1.184,1.867,1.144,.755,.355,.191,2.438,
            'frBronze','frSalt','frWool',4.76,2.69,37.6,'cabin_doors'),
    B7:Ship('777F','777 EFIS / EICAS',.541,1.269,1.893,1.141,.883,.419,.259,1.864,
            'frClay','frSand','frBronze',5.82,3.16,44.3,'cabin_doors'),
    ATR:Ship('ATR 72-600F','Thales -600',.431,1.042,1.718,1.092,.655,.309,.089,1.464,
             'frSteel','frAsh','frIce',2.55,1.91,17.8,'service_door'),
}


def glazing(o,k,s):
    """Four-corner stations around the windscreen. Omit the inner spans
    entirely and connect lower/upper skins with raked full-depth posts."""
    a=Parts()
    w,h=s.w,s.h
    t=s.trim
    sill=s.crown-.077
    span=h-.173
    a.box('charcoal' if k not in JETS else 'frPecan',(0,-.022,(s.aft-1.08)/2),(2*w,.044,s.aft+1.08))
    a.box(t,(0,h+.019,(s.aft-.58)/2),(w*1.63,.039,s.aft+.58))
    block(a,t,(0,h*.499,s.aft),(2*w,h,.055),.194)
    block(a,s.panel,(0,h*.472,s.aft-.034),(.623,h*.934,.044),.067)
    block(a,'frNight',(0,h*.473,s.aft-.058),(.567,h*.892,.009),.051)
    block(a,t,(0,h*.473,s.aft-.067),(.546,h*.87,.014),.051)
    block(a,'bezel',(.165,.915,s.aft-.084),(.087,.171,.021))
    a.line('chrome',.012,(.166,.872,s.aft-.096),(.166,.894,s.aft-.123),(.068,.894,s.aft-.123))
    # (lower end, upper end) of the centre, A, sliding-window and aft posts.
    for side in SIDES:
        back=.839 if k==B6 else .765
        nodes=[
            ((0,sill,-1.077),(0,span,-1.077+s.rake)),
            ((s.post*side,sill-.05,-.904),((s.post+.038)*side,span-.033,-.904+s.rake*.818)),
            ((w*side,.821 if k in JETS else .774,s.quarter-.257),
             ((w-.095)*side,span-.011,s.quarter-.053)),
            ((w*side,.815,back),((w-.093)*side,span-.01,back-.05))]
        for j,(b,up) in enumerate(nodes):
            if j==0 and side<0:
                continue
            tube(a,'rubber',[b,up],(.04,.054,.034,.051)[j],12)
            tube(a,t,[(x*.979,y,z+.018) for x,y,z in (b,up)],(.039,.047,.031,.047)[j],12)
        # Three distinct open lights on each side. The roof flattens
        # towards the centreline, the sill drops at the slider.
        for j in range(3):
            edge=nodes[j:j+2]
            for idx in (0,1):
                path=[node[idx] for node in edge]
                tube(a,'rubber',path,.024)
                tube(a,t,[(x*.985,y+(.019 if idx else -.019),z) for x,y,z in path],.028)
            lower=[]
            upper=[]
            for low,up in edge:
                x,y,z=low
                dx,dz=(0,-.038) if j==0 else (side*.038,-.012)
                lower.append([(x,y,z),(x,0,z),(x+dx,0,z+dz),(x+dx,y,z+dz)])
                x,y,z=up
                upper.append([(x,y,z),(x*.81,h,z+.053),(x*.81,h+.04,z+.053),(x*1.025,y+.024,z-.018)])
            a.loft(s.panel,lower)
            a.loft(t,upper)
        # Fill the shallow triangular cap between the windshield and roof.
        apex=nodes[0][1][2]+.05
        bend=nodes[1][1]
        a.loft(t,[[(0,y,apex),(.81*bend[0],y,bend[2]+.05),
                   (.81*w*side,y,.169),(0,y,.169)] for y in (h,h+.026)])
        a.box(t,(side*(w-.037),.5*h,(back+s.aft)*.5),(.119,h,s.aft-back+.1))
        a.box(t,(side*(w-.143),h-.083,(back+s.aft)*.5),(.28,.167,s.aft-back+.1))
        a.box(s.panel,(side*(w-.187),.345,.111),(.317,.685,1.438))
        a.pad(t,(side*(w-.182),.676,.124),(.32,.067,1.372),.055,1)
        a.box('rubber',(side*(w-.182),.711,.13),(.246,.015,1.209))
        # The tablet stays forward of the handwheel and the XL sidestick.
        if side<0 or k!=ATR:
            from steering import handwheel
            if k in (ST,XL,ATR):
                handwheel(o,a,side*(w-.239),.719,-.286 if k==XL else -.081,
                          'crank' if k==ATR else 'grip',.058,-1 if k==ATR else 1.23)
            else:
                hub=(side*(w-.302),.848,-.095)
                a.rod('charcoal',(side*(w-.25),.717,-.095),hub,.027)
                grip=Parts()
                grip.line('rubber',.013,hub,*[(hub[0],hub[1]+.084*sin(t),hub[2]+.09*cos(t))
                                               for t in np.linspace(-1.21,1.21,19)],hub)
                o.joint(grip,('Captain' if side<0 else 'First officer')+' tiller','steer',hub,(-side,0,0),1.21)
        # Window latch, grip, recessed headset jack and a document slot.
        u=side*(w-.116)
        a.line('charcoal',.013,(u,.746,.28),(u,.812,.302),(u,.812,.518),(u,.742,.522))
        a.pin('red',u,.823,.426,.013,.012,1)
        block(a,'ink',(u,.724,.062),(.042,.013,.286),.01,1)
        for i in range(2):
            a.pin('chrome',u+side*.042,.719,.646+i*.047,.015,.009,1)
            a.pin('bezel',u+side*.042,.727,.646+i*.047,.009,.004,1)
        # The XL photo shows a perforated mounting plate. The two
        # production Boeing freighters show a tablet mounted in its place.
        if k in (XL,B6,B7,ATR):
            x=side*(w-(.137 if k==XL else .223))
            a.rod('alloy',(x,.708,-.33),(x,.865,-.33),.021)
            block(a,'charcoal',(x,.934,-.33),(.041,.232,.261),.023,0)
            if k in (XL,ATR):
                for j in range(4):
                    for n in range(4):
                        a.pin('chrome',x-side*.022,.873+.043*n,-.415+.056*j,.004,-side*.002,0)
                a.line('bezel',.006,(x,.837,-.229),(x,.744,-.208),(x,.728,-.18))
            else:
                block(a,'frNight',(x-side*.022,.934,-.33),(.012,.216,.246),.016,0)
                a.box('frMarine',(x-side*.031,.945,-.33),(.006,.173,.198))
                for j in range(7):
                    a.box('frIce',(x-side*.036,.878+.021*j,-.33),(.004,.003,.145))
        if k!=XL:
            for n in range(3):
                a.box('frAL',(side*(w-.147),.74,-.495+n*.029),(.096,.014,.01))
    a.box('charcoal',(0,.386,-1.003),(1.71*s.post,.772,.062))
    o.save(a,'Avionics frames and side stations')


def chair(a,k,s,x,z,observer=False):
    """Bolstered flight seats on rail trucks. Webbing follows the back's rake."""
    w=.43 if k==ATR else (.424 if observer else .472)
    cushion=s.seat
    frame=s.panel
    for d in SIDES:
        u=x+d*w*.314
        block(a,'alloy',(u,.029,z),(.056,.054,.813),.02,1)
        a.box('ink',(u,.058,z),(.022,.006,.778))
        for i in range(5):
            a.pin('chrome',u,.061,z+.319+.018*i,.005,.003,1)
        block(a,frame,(u,.113,z),(.067,.119,.393),.028,0)
    a.pin('alloy',x,.152,z,.119,.143,1)
    block(a,'charcoal',(x,.299,z),(w,.091,.467),.064,1)
    for j in range(3):
        a.pin('ink',x-.067+.064*j,.296,z+.238,.019,.012)
    a.pad(cushion,(x,.389,z),(w,.132,.478),.058,1,.029)
    if k==XL:
        for j in range(-8,9):
            a.box('frAsh',(x+j*.021,.455,z),(.002,.002,.391))
    elif k==ATR:
        for d in SIDES:
            block(a,frame,(x+d*.16,.447,z-.194),(.071,.022,.089),.021,1)
    elif k==B6:
        a.pad('frWool',(x,.435,z),(.443,.057,.466),.055,1,.017)
    rake=.113 if k in (B7,XL) else .087
    profile=[(.354,.188,.109,.774),(.524,.194,.144,1),(.696,.207,.139,.961),
             (.921,.186+rake*.74,.121,.939),(1.048,.191+rake,.124,.881),(1.095,.194+rake,.09,.724)]
    a.loft(cushion,[[(x+dx,y,z+offset+dz) for dx,dz in arc(w*sc,dep,.044,5)] for y,offset,dep,sc in profile])
    block(a,frame,(x,.795,z+.328),(w*.90,.575,.069),.044)
    block(a,'frSeal',(x,.918,z+.369),(w*.733,.157,.021),.021)
    a.box('frSalt',(x,.944,z+.382),(w*.611,.049,.004))
    a.box(frame,(x,.944,z+.386),(w*.41,.007,.005))
    if k==ATR:
        a.pad(cushion,(x,1.106,z+.274),(.369,.18,.148),.059,0,.03)
    else:
        for d in SIDES:
            a.pin('alloy',x+.103*d,1.052,z+.317,.012,.148,1)
        a.pad('frPecan' if k in JETS else cushion,(x,1.199,z+.295),(.368,.167,.206),.067,0,.029)
    for d in SIDES:
        u=x+d*(w*.5+.018)
        a.pin('alloy',u-.024,.617,z+.146,.043,.048,0)
        block(a,frame,(u,.628,z-.02),(.048,.082,.371),.026,0)
        block(a,'frPecan' if k in JETS else 'frSeal',(u,.674,z-.015),(.057,.041,.353),.02,0)
        sling(a,'frBelt',[(x+d*.127,1.052,z+.191+rake-.068),(x+d*.121,.889,z+.143+rake*.55),
                         (x+d*.101,.666,z+.121),(x+d*.061,.468,z+.045)],.043,True)
        block(a,'alloy',(x+d*.117,.852,z+.136+rake*.55),(.056,.047,.014))
        a.box('ink',(x+d*.117,.852,z+.126+rake*.55),(.042,.031,.008))
        # Roll the webbing over the bolster. Keep the transverse width in
        # Z and rotate the webbing normal from the side to the top.
        reach=w*.5
        path=[(reach+.01,.39,.119,0.),(reach+.01,.427,.119,0.),
              (reach+.003,.449,.114,.57),(reach-.017,.466,.101,1.19),
              (reach-.044,.472,.082,pi/2),(.02,.475,-.067,pi/2)]
        rows=[]
        for u,v,t,theta in path:
            rows.append([(x+d*(u+p*.0025*cos(theta)),
                          v+p*.0025*sin(theta),z+t-q*.023)
                         for p,q in ((-1,-1),(1,-1),(1,1),(-1,1))])
        a.loft('frBelt',rows)
        a.pin('alloy',x+d*(reach-.009),.397,z+.119,.018,d*.027,0)
    a.pin('chrome',x,.463,z-.064,.036,.022,1)
    a.pin('charcoal',x,.483,z-.064,.024,.009,1)


def crew(o,k,s):
    a=Parts()
    for sign in SIDES:
        chair(a,k,s,s.c*sign,.362)
    if k==B6:
        # 767 freighter supernumerary seats and the right maintenance wall.
        chair(a,k,s,.539,1.422,True)
        for i in range(3):
            x=-.434+.434*i
            block(a,'frSalt',(x,.661,2.279),(.411,1.235,.168),.047)
            block(a,'frPecan',(x,1.23,2.173),(.303,.17,.147),.06)
            block(a,'frCoffee',(x,.825,2.183),(.339,.568,.069),.044)
            block(a,'frSand',(x,.642,2.126),(.335,.371,.114),.036)
            block(a,'frCoffee',(x,.257,2.183),(.34,.181,.033),.018)
            a.pin('alloy',x-.185,.482,2.124,.027,.37,0)
            a.line('frBelt',.016,(x-.122,1.151,2.142),(x+.112,.861,2.112))
        block(a,'frSalt',(0,1.583,2.195),(1.408,.427,.387),.089)
        block(a,'frAL',(0,1.629,1.991),(1.185,.205,.028),.025)
        for i in SIDES+(0,):
            block(a,'alloy',(.446*i,1.445,1.993),(.081,.059,.034))
            a.box('red',(.446*i,1.445,1.97),(.027,.032,.021))
        for n in range(6):
            block(a,'frPecan',(1.055,.336+n*.198,1.422),(.084,.177,.754),.011,0)
            for j in range(11):
                a.pin('bezel',1.014,.336+n*.198,1.113+j*.056,.017,-.023,0)
                a.pin('chrome',.991,.336+n*.198,1.113+j*.056,.006,-.004,0)
    elif k in (LCF,B7):
        for sign in SIDES:
            block(a,'frPecan',(sign*.744,.818,s.aft-.107),(.597,1.432,.17),.052)
            for n in range(4):
                block(a,'frClay',(sign*.744,.344+.278*n,s.aft-.206),(.542,.242,.033),.022)
                a.box('chrome',(sign*.744,.398+.278*n,s.aft-.236),(.16,.026,.031))
    else:
        for sign in SIDES:
            block(a,'frNight',(sign*.66,1.089,s.aft-.054),(.441,.664,.054),.018)
            for i in range(7):
                for j in range(8):
                    a.pin('alloy',sign*.66+(i-3)*.052,.851+j*.067,s.aft-.081,.012,-.014)
    o.save(a,'Crew seats and aft equipment')
    return 6 if k==B6 else 2


def dial(o,a,x,y,r,z,kind=None,blue=False):
    a.pin('frSeal',x,y,z,r+.009,.019)
    a.pin('frNight',x,y,z+.019,r,.006)
    ring(a,'alloy',(x,y,z+.026),r*.939,r,2,20,.002)
    if kind:
        o.displays.append(dict(kind=kind,centre=[x,y,z+.03],w=1.78*r,h=1.78*r))
        return
    for j in range(12):
        t=tau*j/12
        a.pin('ivory',x+r*.791*cos(t),y+r*.791*sin(t),z+.026,.0019,.002)
    a.line('cyan' if blue else 'ivory',.0019,(x,y,z+.03),(x-r*.463,y+r*.449,z+.03))
    a.pin('alloy',x,y,z+.03,.004,.002)


def annunciator(a,x,y,z,cols,rows,dx=.021,dy=.022):
    block(a,'frSeal',(x,y,z),(dx*cols+.011,dy*rows+.009,.017),.006)
    for i in range(cols):
        for j in range(rows):
            u=x+(i-(cols-1)*.5)*dx
            v=y+(j-(rows-1)*.5)*dy
            a.box('charcoal',(u,v,z+.011),(dx*.87,dy*.76,.009))
            a.box('amber' if (i+3*j)%11==0 else 'frAsh',(u,v+.002,z+.016),(dx*.61,.003,.002))


def strip_panel(a,k,s):
    """Glareshield mode controller with independent speed, heading and altitude drums."""
    atr=k==ATR
    y=s.crown-.042
    z=FRONT+.115
    count=3 if atr else 4
    length=.468 if atr else (.743 if k==XL else .654)
    block(a,s.panel,(0,y,z-.047),(length,.095,.105),.022)
    for i in range(count):
        u=(i-(count-1)/2)*length/(count+.34)
        block(a,'bezel',(u,y+.021,z+.009),(.081,.025,.009),.004)
        for j in range(3 if i<2 else 5):
            a.box('green' if k==XL else 'frSalt',(u-.027+j*.013,y+.021,z+.014),(.006,.011,.002))
        rotary(a,u,y-.015,z+.006,.013 if i<3 else .016)
        for d in SIDES:
            a.box('bezel',(u+d*.044,y-.017,z+.011),(.021,.019,.012))
            a.box('frIce',(u+d*.044,y-.012,z+.018),(.013,.003,.003))
    for d in SIDES:
        u=(length*.5+.099)*d
        if k in (B7,XL):
            block(a,s.panel,(u,y-.011,z-.043),(.187,.091,.103),.014)
            for sign in SIDES:
                rotary(a,u+.044*sign,y,z+.009,.012)
            array(a,u,y-.034,z+.011,7,1,.021,.014)
        else:
            block(a,'frNight',(u,y-.018,z-.053),(.156,.056,.098),.012)
            for i in range(2):
                a.box('red' if i==0 else 'amber',(u+d*(i-.5)*.046,y-.016,z),(.034,.026,.021))


def screens(o,k,s,a):
    f=FRONT
    p=f+.049
    def lcd(kind,x,y,w,h,z=p):
        o.display(a,kind,x,y,z,w,h)
    if k==ST:
        # A300: vertically stacked EFIS, round engine columns, twin ECAM.
        for side in SIDES:
            x=s.c*side
            for kind,y in (('pfd',.907),('nav',.683)):
                lcd(kind,x,y,.181,.165)
                ring(a,'frNight',(x-side*.127,y,f+.03),.012,.018)
            dial(o,a,x+side*.161,.916,.051,f)
            dial(o,a,x+side*.161,.771,.051,f)
            dial(o,a,x-side*.164,.934,.047,f)
            dial(o,a,x-side*.164,.802,.047,f,blue=True)
            annunciator(a,x+side*.17,.621,f+.008,4,4)
            for j in range(5):
                dial(o,a,side*.056,.958-.092*j,.036,f+.008,
                     ('engine1' if side<0 else 'engine2') if j==0 else None)
        lcd('sys',-.216,.66,.151,.134)
        lcd('eng',.216,.66,.151,.134)
        dial(o,a,-.251,.898,.047,f,'attitude')
        dial(o,a,-.15,.899,.036,f,'hsi')
        annunciator(a,.154,.878,f+.012,3,5)
    elif k==XL:
        for side in SIDES:
            for kind,x in (('pfd',.632),('nav',.397)):
                lcd(kind,x*side,.867,.193,.191)
            a.box('frNight',(.51*side,.716,f+.022),(.414,.029,.024))
            block(a,'charcoal',(.538*side,.632,f+.037),(.472,.094,.081),.013)
            a.box('alloy',(.541*side,.634,f+.083),(.217,.015,.015))
            a.pin('frAsh',.842*side,.85,f,.076,.022)
            for i in range(4):
                rotary(a,side*.837,.658+i*.024,f,.009)
        lcd('eng',0,.877,.183,.177)
        lcd('sys',0,.645,.183,.179)
        lcd('standby',-.179,.91,.07,.068)
        lcd('keys',-.181,.68,.076,.062)
        for j in range(4):
            rotary(a,-.247,.709+.072*j,f,.012)
        annunciator(a,.193,.925,f+.011,4,2,.027)
        dial(o,a,.21,.637,.042,f)
    elif k==LCF:
        for side in SIDES:
            for kind,u in (('pfd',.638),('nav',.394)):
                block(a,'frPecan',(u*side,.837,f+.016),(.232,.244,.046))
                lcd(kind,u*side,.843,.188,.187,f+.067)
                array(a,u*side,.736,f+.068,6,1,.026,.008)
            dial(o,a,side*.844,.784,.053,f)
            annunciator(a,side*.729,.632,f+.011,6,3)
            for n in range(4):
                rotary(a,side*.412+side*n*.052,.666,f,.011)
        lcd('eng',0,.916,.199,.175)
        lcd('sys',0,.69,.199,.173)
        for i,kind in enumerate((None,'attitude','hsi')):
            dial(o,a,-.189,.972-i*.131,.05,f,kind)
        annunciator(a,.176,.902,f+.012,4,5,.022,.025)
    elif k==B6:
        # Each outboard LDS is one physical panel with two software windows.
        for side in SIDES:
            x=.497*side
            block(a,'frSeal',(x,.842,f+.018),(.42,.309,.039),.023)
            for kind,d in (('pfd',1),('nav',-1)):
                xx=x+side*d*.097
                a.box('ink',(xx,.841,f+.039),(.193,.268,.003))
                o.displays.append(dict(kind=kind,centre=[xx,.841,f+.042],w=.192,h=.266))
            a.pin('frIce',x,.7,f+.039,.004,.002)
            dial(o,a,side*.798,.882,.043,f)
            rotary(a,side*.794,.738,f,.016)
            annunciator(a,side*.47,.632,f+.012,7,3,.025)
        block(a,'frSeal',(0,.838,f+.021),(.337,.31,.046),.018)
        for i,kind in enumerate(('eng','sys')):
            x=(i-.5)*.151
            a.box('ink',(x,.837,f+.045),(.147,.265,.003))
            o.displays.append(dict(kind=kind,centre=[x,.837,f+.048],w=.147,h=.261))
        lcd('standby',-.227,.911,.063,.076)
        lcd('keys',-.226,.767,.069,.056)
        annunciator(a,.224,.926,f+.01,3,3)
    elif k==B7:
        for d in SIDES:
            for kind,x in (('pfd',.679),('nav',.421)):
                lcd(kind,x*d,.841,.223,.215)
            annunciator(a,.491*d,.656,f+.012,6,2,.024)
            dial(o,a,.856*d,.804,.039,f)
            rotary(a,.807*d,.662,f,.012)
        lcd('eng',0,.845,.234,.223)
        lcd('standby',-.213,.839,.076,.073)
        annunciator(a,.228,.935,f+.014,3,2,.022)
        array(a,.223,.657,f+.015,3,2,.028,.027)
    else:
        # ATR Thales five tall displays. EWD in the middle, gear lever to its right.
        for i in range(-2,3):
            x=0 if not i else (1 if i>0 else -1)*(.312 if abs(i)==1 else .541)
            lcd(('eng','nav','pfd')[abs(i)],x,.815,.185,.257)
            array(a,x,.673,p-.002,8,1,.018,.012)
        for d in SIDES:
            dial(o,a,d*.695,.858,.031,f)
            rotary(a,d*.696,.762,f,.012)
        lcd('standby',-.162,.889,.058,.061)
        annunciator(a,-.16,.75,f+.011,3,4,.02,.027)
        annunciator(a,.162,.913,f+.011,3,2,.018,.019)


def instrument_board(o,k,s):
    a=Parts()
    f=FRONT
    extent={ST:.861,XL:.984,LCF:.948,B6:.911,B7:1.002,ATR:.789}[k]
    profile=[]
    for i in range(-24,25):
        u=i/24
        drop=.168*abs(u)**4
        if k in (ATR,ST):
            drop+=.04*min(1,max(0,(abs(u)-.33)*8))
        profile.append((u*extent,s.crown-drop))
    a.loft(s.panel,[[(x,.489,f-.288),(x,y,f-.288),(x,y,f),(x,.489,f)] for x,y in profile])
    a.loft('frNight',[[(x,y-.01,f-.235),(x,y+.034,f-.235),
                      (x,y+.018,f+.138),(x,y-.021,f+.138)] for x,y in profile])
    tube(a,'frSeal',[(x,y,f+.132) for x,y in profile],.019)
    strip_panel(a,k,s)
    screens(o,k,s,a)
    # Gear lever has a wheel grip moving along a gate clear of the panel.
    x,y={ST:(.253,.803),XL:(.173,.763),LCF:(.176,.692),B6:(.229,.755),
         B7:(.215,.787),ATR:(.159,.749)}[k]
    block(a,'frSeal',(x,y+.041,f+.016),(.036,.14,.024))
    for d in SIDES:
        a.box('ivory',(x+.029,y+.041+d*.042,f+.015),(.014,.004,.004))
    g=Parts()
    g.rod('alloy',(x,y,f+.038),(x,y,f+.114),.008)
    g.pin('frNight',x-.014,y,f+.121,.021,.028,0)
    g.pin('grey',x-.015,y,f+.121,.012,.03,0)
    o.joint(g,'Undercarriage','gear',(x,y,f+.038),X,0,(0,.079,0))
    # Separate push switches on the captain's outboard rail.
    for i,ch in enumerate(('display','light')):
        u=-min(extent-.058,s.w-.392)+i*.061
        v=.545
        block(a,'frNight',(u,v,f+.016),(.049,.064,.025))
        b=Parts()
        block(b,'charcoal',(u,v,f+.049),(.039,.044,.025),.006)
        b.box('green' if i else 'cyan',(u,v+.008,f+.063),(.023,.006,.004))
        o.joint(b,'Panel '+ch,ch,(u,v,f+.049),X,-.387)
    for d in SIDES:
        for i in range(7):
            a.pin('alloy',d*(.321+.048*i),.505,f,.003,.005)
        if k not in (XL,ATR):
            block(a,s.panel,(d*.533,.479,f-.028),(.327,.045,.175))
            a.box('frNight',(d*.533,.458,f+.035),(.284,.009,.046))
    o.save(a,'Flight instruments '+s.deck)


def overhead(o,k,s):
    """Breaker rails and grouped switch panels. Bevelled push caps,
    electrical synoptic runs, rotary clusters and guarded extinguisher handles."""
    a=Parts()
    bank={ST:(5,6,.13),XL:(5,7,.136),LCF:(6,7,.124),
          B6:(4,8,.167),B7:(5,6,.145),ATR:(5,5,.121)}
    cols,rows,dx=bank[k]
    y=s.h-.083
    z=-.452
    step=.126
    width=cols*dx
    block(a,s.panel,(0,y+.045,z+step*(rows-1)/2),(width+.137,.104,rows*step+.15),.048,1)
    for j in range(cols):
        x=(j-(cols-1)/2)*dx
        for n in range(rows):
            v=z+n*step
            block(a,'frPecan' if k in JETS else 'frDusk',(x,y-.009,v),(dx-.006,.011,.12),.009,1)
            for sign in SIDES:
                a.pin('alloy',x+sign*(dx/2-.012),y-.014,v+.049,.003,-.002,1)
            item=(j*3+n+(1 if k==XL else 0))%5
            if item in (0,3):
                for d in SIDES:
                    u=x+d*dx*.208
                    a.pin('bezel',u,y-.014,v,.019,-.009,1)
                    a.pin('frSalt',u,y-.022,v,.013,-.018,1)
                    a.box('frAL',(u,y-.04,v),(.012,.009,.033))
                    a.box('ivory',(u,y-.016,v-.033),(.026,.003,.003))
            else:
                for row in SIDES:
                    for i in range(3):
                        u=x+(i-1)*dx*.257
                        vv=v+.022*row
                        a.box('frSeal',(u,y-.021,vv),(.023,.014,.028))
                        if item==1 and k!=XL:
                            a.rod('chrome',(u,y-.029,vv),(u,y-.05,vv+.007),.0035,6)
                        else:
                            a.box('amber' if j==n and i==1 else 'frAsh',
                                  (u,y-.031,vv),(.014,.004,.006))
            if k in (XL,ATR) and j in (1,cols-2):
                a.box('green',(x+.048,y-.018,v),(.002,.005,step))
    if k in (B6,B7,LCF):
        for d in SIDES:
            block(a,'frPecan',(d*.171,y+.018,.661),(.32,.079,.346),.016,1)
            for j in range(9):
                for i in range(9):
                    a.pin('bezel',d*(.045+j*.032),y-.019,.53+i*.032,.009,-.012,1)
        a.box('frPecan',(0,y+.02,.408),(width,.098,.083))
    if k in (ST,XL,ATR):
        for d in SIDES:
            x=d*(width/2-.039)
            block(a,'frSeal',(x,y-.023,z-.071),(.126,.038,.058),.009,1)
            block(a,'red',(x,y-.051,z-.071),(.094,.026,.047),.008,1)
    if k in (LCF,ST):
        block(a,'frNight',(0,s.h-.205,-1.077+s.rake+.06),(.127,.113,.092))
        dial(o,a,0,s.h-.204,.048,-1.077+s.rake+.101)
    o.save(a,'Avionics roof '+s.deck)


def side_sticks(o,s):
    a=Parts()
    for d in SIDES:
        x=d*(s.w-.24)
        z=-.091
        # Bellows surround the lower ball. PTT paddle and red thumb button
        # are handed, the stick sits outboard of the retractable writing shelf.
        block(a,'frDusk',(x,.739,z),(.169,.057,.192),.026,1)
        for j in range(3):
            block(a,'frAsh',(x,.769+j*.009,z),(.148-.019*j,.01,.149-.017*j),.016,1)
        b=Parts()
        pv=(x,.817,z)
        b.pin('frNight',x,.806,z,.015,.046,1)
        b.loft('frSeal',[[(x+d*dx+u,y,z+dz+v) for u,v in arc(w,t,.016,4)]
                         for y,dx,dz,w,t in ((.839,0,0,.044,.04),(.89,.005,.012,.043,.056),
                                             (.958,.006,.008,.045,.059),(.989,-.006,-.006,.071,.072),
                                             (1.011,-.013,-.006,.067,.059))])
        block(b,'frTin',(x-d*.014,.98,z+.025),(.073,.029,.025))
        b.pin('red',x-d*.035,.994,z+.035,.012,.014)
        b.rod('charcoal',(x,.96,z-.018),(x,.937,z-.037),.008)
        o.joint(b,'Sidestick '+str(d),'ailerons',pv,Z,-radians(19))
        o.rig[-1]['pitch']=radians(16)
        block(a,'frSeal',(x,.771,.305),(.117,.109,.312),.036,1)
    o.save(a,'Pedestal lateral Airbus controls')


def wheels(o,k,s):
    if k==XL:
        side_sticks(o,s)
        return
    a=Parts()
    # Arm offsets along the silhouetted yokes; the 767 has recessed elbow
    # switches and a large centre checklist. The ATR hub is below the shaft.
    shapes={
        ST:((0,-.017),(.069,-.059),(.128,-.068),(.152,-.051),(.153,.032),(.136,.101)),
        LCF:((0,-.01),(.036,-.049),(.107,-.051),(.14,-.032),(.146,.062),(.137,.12)),
        B6:((0,-.033),(.097,-.067),(.139,-.046),(.158,.024),(.151,.077),(.137,.099)),
        B7:((0,-.033),(.106,-.038),(.153,-.021),(.164,.011),(.16,.074),(.143,.102)),
        ATR:((0,-.028),(.059,-.056),(.124,-.056),(.143,-.043),(.136,.024),(.113,.098))}
    y,z,deg,travel={ST:(.714,-.135,69,.052),LCF:(.735,-.132,78,.062),
                    B6:(.725,-.106,76,.053),B7:(.735,-.126,74,.059),ATR:(.695,-.121,63,.048)}[k]
    for sign in SIDES:
        x=s.c*sign
        hue='frPecan' if k in JETS else 'frSeal'
        # Column and recessed sliding bearing. The yoke shaft has room to
        # telescope even at opposite pitch and roll endpoints.
        block(a,'rubber',(x,.043,z-.205),(.17,.079,.263),.046,1)
        for i in range(3):
            block(a,'charcoal',(x,.083+i*.016,z-.22),(.15-i*.02,.021,.208-i*.02),.028,1)
        a.loft(s.panel,[[(x+u,y0,z+dz+v) for u,v in arc(width,dep,.024,4)]
                        for y0,dz,width,dep in ((.103,-.219,.114,.145),(.267,-.235,.102,.116),
                            (y-.054,-.284,.096,.102),(y+.029,-.281,.098,.099))])
        a.pin(hue,x,y,z-.326,.051,.111)
        ring(a,hue,(x,y,z-.145),.022,.039,2,18,.074)
        ring(a,'alloy',(x,y,z-.074),.022,.044)
        b=Parts()
        b.pin('alloy',x,y,z-.14,.016,.148)
        b.pin(hue,x,y,z-.003,.046,.047)
        for d in SIDES:
            path=shapes[k]
            pts=[(x+d*u,y+v,z+.017+.024*(j/(len(path)-1))**2)
                 for j,(u,v) in enumerate(path)]
            tube(b,hue,pts,.018 if k!=ATR else .016,12)
            u,v,w=pts[-1]
            b.rod(hue,pts[-2],pts[-1],.023,12)
            block(b,'frNight' if k==ATR else hue,(u,v,w),(.047,.047,.057),.018)
            b.pin('red' if d==sign else 'charcoal',u,v,w+.026,.008,.006)
            if d==sign:
                for delta in SIDES:
                    block(b,'frAsh',(u+delta*.009,v+.024,w),(.014,.01,.029),.004)
        if k==ATR:
            block(b,'charcoal',(x,y-.036,z+.052),(.14,.128,.034),.019)
            b.pin('frTin',x,y+.042,z+.052,.029,.024)
            for i in SIDES:
                b.pin('chrome',x+.058*i,y-.088,z+.069,.004,.004)
        elif k==ST:
            block(b,'frNight',(x,y-.021,z+.047),(.098,.079,.031))
            array(b,x,y-.023,z+.063,3,3,.023,.018)
        else:
            width=.097 if k==LCF else .117
            ht=.128 if k==B6 else .102
            block(b,hue,(x,y-.02,z+.053),(width+.018,ht+.024,.047),.019)
            if k!=B7:
                block(b,'frSalt' if k==LCF else 'frSeal',(x,y-.021,z+.079),(width,ht,.011),.006)
                for i in range(8):
                    b.box(('red' if not i else 'frPecan') if k==LCF else 'frSalt',
                          (x,y+ht*.307-i*ht*.094,z+.086),(width*.771,.003,.003))
            else:
                b.box('frBronze',(x,y+.029,z+.078),(.096,.012,.006))
                b.pin('frAsh',x,y-.006,z+.076,.014,.006)
        o.joint(b,'Control wheel '+str(sign),'ailerons',(x,y,z),Z,-radians(deg),(0,0,travel))
    o.save(a,'Pedestal '+s.deck+' column bearings')


def pedals(o,k,s):
    a=Parts()
    for hand in SIDES:
        c=s.c*hand
        if k==XL:
            block(a,'frDusk',(c,.148,-.715),(.079,.294,.329),.034,0)
            a.pin('alloy',c,.256,-.551,.022,.059)
            a.pin('bezel',c-.055,.256,-.49,.013,.11,0)
        for leg in SIDES:
            x=c+leg*(.101 if k==ATR else .123)
            z=-.728
            b=Parts()
            block(a,'frNight',(x,.016,z),(.154,.031,.357),.026,1)
            if k==XL:
                # Tall aluminium Airbus faces and perforated upper cross bar.
                pv=(x,.372,z-.076)
                for d in SIDES:
                    b.line('alloy',.012,(x+.047*d,.371,z-.076),(x+.047*d,.261,z-.012),
                           (x+.047*d,.106,z+.047))
                block(b,'frTin',(x,.186,z+.029),(.123,.194,.028),.013)
                for d in SIDES:
                    b.box('frAsh',(x+d*.043,.187,z+.047),(.008,.17,.007))
                for i in range(6):
                    b.pin('frSeal',x-.049+.019*i,.249,z+.044,.006,.006)
                b.pin('alloy',x-.066,.108,z+.056,.012,.132,0)
                angle=14
            elif k==ATR:
                pv=(x,.058,z)
                b.rod('alloy',pv,(x,.224,z+.018),.014)
                for j in range(5):
                    b.pin('chrome',x-.058,.134+j*.025,z+.025,.007,.116,0)
                for side in SIDES:
                    block(b,'charcoal',(x+side*.055,.187,z+.024),(.013,.141,.045),.005,0)
                angle=-19
            elif k==ST:
                pv=(x,.355,z-.039)
                b.rod('frAsh',pv,(x,.14,z+.016),.021)
                b.pin('alloy',x-.076,.157,z+.035,.018,.152,0)
                block(b,'frDusk',(x,.231,z+.024),(.143,.084,.027),.013)
                for j in range(4):
                    b.box('frIce',(x,.201+.017*j,z+.041),(.125,.006,.008))
                angle=16
            elif k==LCF:
                pv=(x,.063,z)
                b.pin('alloy',x-.046,.063,z,.019,.092,0)
                for d in SIDES:
                    b.rod('frPecan',(x+d*.036,.064,z),(x+d*.052,.231,z-.024),.012)
                b.pin('charcoal',x-.069,.235,z-.024,.023,.138,0)
                block(b,'alloy',(x,.149,z+.026),(.144,.064,.039),.017)
                for j in range(5):
                    b.box('frSeal',(x+.023*(j-2),.15,z+.049),(.013,.047,.007))
                angle=-16
            elif k==B6:
                pv=(x,.057,z)
                b.line('frCoffee',.018,pv,(x,.152,z+.033),(x,.225,z-.018))
                b.pin('chrome',x-.068,.158,z+.028,.015,.136,0)
                block(b,'frCoffee',(x,.232,z-.016),(.144,.082,.045),.016)
                for j in range(6):
                    b.pin('frAL',x-.05+.02*j,.233,z+.008,.006,.004)
                angle=-17
            else:
                pv=(x,.067,z-.072)
                for d in SIDES:
                    u=x+.049*d
                    b.line('frPecan',.013,(u,.065,z-.072),(u,.135,z+.012),(u,.249,z-.014))
                block(b,'frPecan',(x,.214,z+.002),(.139,.117,.038),.031)
                b.pin('frSeal',x-.072,.142,z+.026,.018,.144,0)
                for i in SIDES:
                    for j in range(4):
                        b.box('frBronze',(x+i*.032,.184+j*.022,z+.022),(.053,.008,.007))
                angle=-15
            # Two fixed cheeks support the moving linkage at either end.
            for d in SIDES:
                xx=x+.07*d
                a.box('alloy',(xx,pv[1]+(.035 if angle>0 else -.023),pv[2]),
                      (.012,.089 if angle>0 else .05,.058))
            o.joint(b,'Pedal %d %d'%(hand,leg),'rudder',pv,X,radians(leg*angle))
    o.save(a,'Pedestal footwell '+s.deck)


def horizontal_keys(a,x,y,z,cols,rows,dx,dz,tone='frNight'):
    for i in range(cols):
        for j in range(rows):
            u=x+(i-(cols-1)*.5)*dx
            v=z+(j-(rows-1)*.5)*dz
            a.box(tone,(u,y+.005,v),(.78*dx,.011,.73*dz))
            a.box('frSalt',(u,y+.011,v),(.38*dx,.002,.002))


def terminal(a,x,y,z,width=.153,short=False):
    # Fixed sloped-keyboard unit on the upward facing surface of a radio
    # pedestal. The vertical instruments use o.displays for live content.
    block(a,'frNight',(x,y+.009,z),(width,.018,.188),.01,1)
    a.box('ink',(x,y+.019,z-.042),(width-.038,.004,.078))
    for j in range(5):
        for d in SIDES:
            a.box('frAsh',(x+d*(width/2-.011),y+.023,z-.074+j*.016),(.014,.014,.009))
            a.box('green' if j else 'cyan',(x+d*.023,y+.022,z-.074+j*.015),(.031,.003,.003))
    horizontal_keys(a,x,y+.018,z+.045,6 if short else 8,5,(width-.013)/(6 if short else 8),.016)


def throttle(o,k,a,y,z):
    width={ST:.041,XL:.044,LCF:.039,B6:.054,B7:.059,ATR:.043}[k]
    count=4 if k==LCF else 2
    h={ST:.145,XL:.149,LCF:.177,B6:.162,B7:.167,ATR:.133}[k]
    sweep={ST:52,XL:49,LCF:51,B6:45,B7:54,ATR:58}[k]
    for i in range(count):
        x=(i-(count-1)/2)*(width+.007)-(.046 if k==ATR else 0)
        b=Parts()
        pv=(x,y+.014,z)
        a.box('ink',(x,y+.002,z),(.019,.004,.215))
        for j in range(7):
            a.box('frIce',(x+.014,y+.003,z-.093+.031*j),(.008,.003,.003))
        # Each stem leans aft in idle, forward at the high-power detent.
        top=(x,y+h,z+h*.41)
        b.loft('frNight' if k not in JETS else 'frPecan',[
            [(x+u,yy,zz+v) for u,v in arc(w,d,.006,3)]
            for yy,zz,w,d in ((y+.014,z,.012,.014),(y+h*.55,z+.011,width*.61,.047),
                              (top[1]-.01,top[2],width*.83,.051))])
        u,v,w=top
        if k==ATR:
            b.pin('frSeal',u-width/2,v,w,.025,width,0)
            b.box('ivory',(u,v,w+.024),(.014,.007,.003))
            b.pin('alloy',u-width*.47,v,w,.0255,.003,0)
        elif k==ST:
            block(b,'frNight',(x,v,w),(width,.059,.064),.019,0)
            b.pin('charcoal',x-width/2,v-.054,w+.026,.014,width,0)
            b.rod('chrome',(x,v-.028,w),(x,v-.053,w+.027),.005)
            b.pin('red',x,v,w+.033,.005,.003)
        elif k==XL:
            b.pin('frSeal',x-width/2,v,w,.025,width,0)
            b.rod('alloy',(x,v,w-.019),(x,v+.033,w-.053),.008)
            block(b,'charcoal',(x,v+.033,w-.053),(width,.019,.028),.007,0)
            b.pin('frAsh',x-width/2,v,w,.014,width+.002,0)
        else:
            if k==LCF:
                b.pin('frSalt',x-width/2,v,w,.023,width,0)
                b.box('frPecan',(x,v,w+.023),(.012,.01,.003))
            elif k==B6:
                block(b,'frSalt',top,(width,.043,.052),.017,0)
                b.box('frClay',(x,v+.021,w),(.035,.002,.006))
            else:
                b.pad('frParch',top,(width,.051,.053),.013,0,.006)
                b.pin('frBronze',x-width*.45,v,w,.0258,.002,0)
            b.rod('frPecan',(x,v-.023,w-.021),(x,v+.027,w-.061),.008)
            b.pin('frSalt',x-width*.4,v+.027,w-.061,.014,width*.8,0)
        # Bearing faces and shaft fasteners travel with each of the
        # independently meshed handles. Keep half the inter-handle gap.
        for d2 in SIDES:
            face=x+d2*.5*width
            b.pin('frBronze' if k in JETS else 'frAsh', face,v,w,.0105,.002*d2,0)
            b.pin('frNight',face+.0019*d2,v,w,.004,.0009*d2,0)
        b.box('frIce' if k in (ST,XL,ATR) else 'frNight',
              (x,v+.001,w+(.025 if k in (ATR,XL) else .024 if k==LCF else .026)),
              (width*.47,.0028,.0025))
        o.joint(b,'Power '+str(i+1),'power',pv,X,-radians(sweep))


def gate(o,k,a,ch,x,y,z):
    """Photo-specific gates and handles. The ATR has condition levers and
    no speed-brake lever on this console. The XL has an Airbus detent grip."""
    flap=ch=='flaps'
    h={ST:.104,XL:.071,LCF:.129,B6:.103,B7:.113,ATR:.107}[k] if flap else .128
    span=.177 if flap else .208
    a.box('ink',(x,y+.002,z),(.015,.005,span))
    n={ST:6,XL:5,LCF:7,B6:7,B7:7,ATR:3}[k] if flap else 4
    for i in range(n):
        a.box('ivory',(x+.013,y+.003,z+span*.443*(2*i/(n-1)-1)),(.009,.004,.003))
    pv=(x,y+.011,z)
    b=Parts()
    end=(x,y+h,z-.042)
    b.rod('chrome',pv,end,.0065)
    u,v,w=end
    if not flap:
        if k in (ST,XL):
            block(b,'frSeal',end,(.049,.023,.055),.009,1)
            for j in range(3):
                b.box('alloy',(x,v+.013,w-.015+j*.015),(.039,.004,.004))
        elif k==B7:
            for d in SIDES:
                b.rod('frSalt',end,(x+d*.016,v+.038,w-.018),.009)
            b.pin('frPecan',x-.022,v+.038,w-.018,.008,.044,0)
        elif k==B6:
            b.pin('frSand',x-.021,v,w,.021,.042,0)
            b.box('frSalt',(x,v+.018,w),(.033,.009,.024))
        else:
            block(b,'frSalt',(x,v,w),(.056,.028,.041),.01,0)
            b.pin('frPecan',x-.024,v-.012,w,.012,.048,0)
    elif k==ATR:
        block(b,'frParch',end,(.048,.045,.031),.01,0)
        b.box('frAsh',(x,v+.024,w),(.027,.004,.018))
    elif k==ST:
        b.pin('frSeal',x-.021,v,w,.017,.042,0)
        b.line('chrome',.005,(x,v-.028,w+.017),(x,v,w+.017),(x,v+.017,w))
        block(b,'frNight',(x,v+.023,w),(.043,.014,.042),.004,1)
    elif k==XL:
        block(b,'frAsh',end,(.039,.025,.061),.011,0)
        block(b,'frSeal',(x,v+.015,w),(.057,.013,.024),.006,1)
    elif k==B7:
        b.pin('frParch',x-.021,v,w,.02,.042,0)
        b.box('frBronze',(x,v+.021,w),(.039,.004,.009))
        b.rod('alloy',(x,v-.017,w),(x,v-.038,w+.021),.006)
    elif k==LCF:
        block(b,'frParch',end,(.052,.028,.067),.012,0)
        b.pin('frCoffee',x-.023,v,w,.011,.046,0)
    else:
        b.pad('frSalt',end,(.046,.037,.052),.009,0)
        b.box('frPecan',(x,v,w+.025),(.027,.008,.005))
    o.joint(b,'Flap selector' if flap else 'Speedbrake',ch,pv,X,radians(47 if flap else 43))


def pedestal(o,k,s):
    a=Parts()
    # Upper deck selector panel and sloping forward plinth.
    half,y,back={ST:(.243,.49,.94),XL:(.248,.5,1.02),LCF:(.238,.492,1.096),
                 B6:(.226,.516,.988),B7:(.253,.504,1.112),ATR:(.194,.437,.915)}[k]
    z=-.044 if k!=ATR else -.061
    wheel_x=.133 if k==ST else .123
    def plinth(stations):
        a.loft(s.panel,[[(-r,.013,v),(r,.013,v),(r,t,v),(-r,t,v)] for v,r,t in stations])
    plinth([(-.757,half,.591),(-.547,half,.571),(-.296,half,y)])
    plinth([(.21,half,y),(.307,half-.012,y-.063),(back,half-.012,y-.063)])
    cover='frPecan' if k in JETS else 'frDusk'
    if k in (ST,XL):
        a.box(s.panel,(0,(y-.147)/2,-.043),(half*2,y-.147,.506))
        ranges=[(-half,-wheel_x-.018),(-wheel_x+.018,wheel_x-.018),(wheel_x+.018,half)]
        for d in SIDES:
            for edge in (-.23,.154):
                a.box(s.panel,(d*wheel_x,y-.074,edge),(.036,.147,.099))
    else:
        ranges=[(-half,half)]
    for l,r in ranges:
        a.box(s.panel,((r+l)/2,(y-.005)/2,-.043),(r-l,y-.031,.506))
        block(a,cover,((r+l)/2,y-.009,-.043),(r-l,.018,.501),.009,1)
    # Paired CDU keyboards inboard of the knees. B7's lower centre screen
    # sits between them; the others have radio, printer or test panels.
    for d in SIDES:
        u=d*(half-.074)
        block(a,'frNight',(u,.548,-.409),(.141,.05,.235),.012,1)
        a.box('ink',(u,.576,-.463),(.115,.006,.089))
        for j in range(5):
            for t in SIDES:
                a.box('green',(u+.027*t,.58,-.489+j*.014),(.036,.002,.003))
        horizontal_keys(a,u,.574,-.351,8,6,.015,.016)
    if k==B7:
        block(a,'frPecan',(0,.578,-.481),(.177,.165,.087),.018)
        o.display(a,'sys',0,.594,-.404,.138,.11)
    elif k==ST:
        block(a,'frAsh',(0,.551,-.403),(.158,.054,.209),.018,1)
        a.box('frParch',(0,.583,-.399),(.101,.004,.145))
        a.box('frSeal',(0,.59,-.469),(.12,.021,.023))
    else:
        block(a,s.panel,(0,.558,-.429),(.087,.062,.168),.015,1)
        horizontal_keys(a,0,.589,-.425,3,5,.024,.026)
    throttle(o,k,a,y,z)
    gate(o,k,a,'flaps',half-.038,y,z)
    if k!=ATR:
        gate(o,k,a,'spoilers',-half+.04,y,z)
    else:
        for j in range(2):
            u=.031+.042*j
            a.box('ink',(u,y+.003,z),(.017,.004,.194))
            b=Parts()
            b.line('chrome',.006,(u,y+.011,z),(u,y+.093,z-.045))
            block(b,'frSeal',(u,y+.093,z-.045),(.036,.043,.034),.01)
            b.box('ivory',(u,y+.113,z-.045),(.012,.004,.019))
            o.joint(b,'Condition '+str(j+1),'pitch',(u,y+.011,z),X,.804)
    if k in (ST,XL):
        for d in SIDES:
            u=d*wheel_x
            b=Parts()
            b.pin('frSeal',u-.012,y+.009,z,.122,.024,0)
            for j in range(15):
                t=j*tau/15
                b.pin('ivory',u-.013,y+.009+.12*sin(t),z+.12*cos(t),.005,.026,0)
            o.joint(b,'Trim wheel '+str(d),'trim',(u,y+.009,z),X,1.648)
    elif k in (B6,B7):
        for d in SIDES:
            u=-.131+d*.014
            a.box('ink',(u,y+.003,.124),(.019,.005,.092))
            b=Parts()
            b.line('chrome',.005,(u,y+.011,.123),(u,y+.033,.123))
            block(b,'frSalt',(u,y+.036,.123),(.021,.018,.037))
            o.joint(b,'Stabilizer switch '+str(d),'trim',(u,y+.011,.123),X,.49)
    for i in range(4 if k==LCF else 2):
        u=(i-(1.5 if k==LCF else .5))*.055
        a.pin('frSeal',u,y+.001,.145,.018,.021,1)
        a.pin('frAL',u,y+.022,.145,.006,.014,1)
        block(a,'frNight' if k!=ATR else 'red',(u,y+.04,.145),(.026,.021,.021),.005)
    low=y-.063
    if k==XL:
        # Removable gold-edged field terminal visible on F-GXL* in Toulouse.
        block(a,'frNight',(0,low+.096,.416),(.071,.198,.144))
        block(a,'frStraw',(0,low+.252,.416),(.279,.207,.044),.021)
        o.display(a,'touch',0,low+.254,.458,.227,.154)
        for j in range(7):
            a.pin('frSeal',-.063+.021*j,low+.165,.44,.006,.005)
    if k==ST:
        for d in SIDES:
            terminal(a,d*.13,low,.431)
        a.box('frIce',(0,low+.013,.768),(.194,.023,.243))
    elif k==ATR:
        for d in SIDES:
            horizontal_keys(a,d*.086,low,.361,5,4,.026,.023)
            for j in range(6):
                a.pin('frNight',d*(.041+j*.024),low,.476,.008,.018,1)
            a.pin('frAsh',d*.127,low,.646,.026,.021,1)
        block(a,'charcoal',(0,low+.012,.587),(.056,.023,.164),.012,1)
        a.pin('frSeal',-.028,low+.041,.532,.017,.056,0)
    else:
        count=4 if k==LCF else 2
        if k in JETS:
            for j in range(count):
                u=(j-(count-1)*.5)*(.083 if k==LCF else .119)
                block(a,'frPecan',(u,low+.012,.35),(.073,.025,.069))
                block(a,'red',(u,low+.041,.35),(.061,.038,.044),.008)
        if k in (LCF,B7,XL):
            terminal(a,0,low,.651 if k!=XL else .807)
        for sign in SIDES:
            u=sign*(half-.079)
            block(a,'frSeal',(u,low+.007,.659),(.112,.015,.415),.011,1)
            horizontal_keys(a,u,low+.016,.641,5,6,.019,.024,'frAsh')
            for j in range(3):
                a.pin('frSalt',u+(j-1)*.034,low+.014,.503,.013,.018,1)
            for j in range(2):
                a.box('ink',(u,low+.017,.759+.047*j),(.094,.004,.041))
                a.box('green',(u,low+.02,.759+.047*j),(.066,.002,.004))
        if k==B6:
            block(a,'frSand',(0,low+.005,.683),(.145,.01,.326),.01,1)
            horizontal_keys(a,0,low+.011,.587,4,4,.029,.031)
        if k==B7:
            a.box('frParch',(.017,low+.022,.938),(.204,.006,.226))
            for i in range(11):
                a.box('frAsh',(.017,low+.026,.866+i*.014),(.156,.003,.002))
    o.save(a,'Pedestal '+s.deck+' avionics and gates')


# Place the front of each hold clear of the independent crew module.
FWD=9.


def entrance(o,k,s):
    """Only the operating handle is linked at the smaller crew entries.
    The large cargo portal is a separate joint in the corresponding hold."""
    a=Parts()
    b=Parts()
    if k in (ST,XL):
        # Belly airstair access, on a landing behind the partition.
        z=s.aft+.965
        width=.679 if k==XL else .591
        length=1.407 if k==XL else 1.253
        for d in SIDES:
            x=(width*.5+.297)*d
            a.box(s.panel,(x,-.026,z),(.58,.052,length+.416))
            a.box(s.trim,(d*(width*.5+.562),.911,z),(.083,1.823,length+.416))
            a.line('alloy',.027,(x,.023,z-.41),(x,.858,z-.41),(x,.858,z+.526),(x,.028,z+.526))
            a.line('frYellow',.018,(x,.856,z-.388),(x,.856,z+.487))
            a.box('frAL',(0,-.022,z+d*(length*.5+.109)),(width+.013,.044,.196))
            a.box('frYellow',(d*(width*.5+.044),.006,z),(.05,.012,length))
        block(a,'frIce',(0,.908,z+length*.5+.156),(width+1.112,1.816,.086),.085)
        a.box('frIce',(0,1.81,z),(width+1.116,.05,length+.289))
        # Stair door in the floor drops away from the landing.
        block(b,s.panel,(0,-.04,z),(width-.034,.07,length-.055),.026,1)
        for j in range(5):
            v=z+length*(j-2)/5.4
            block(b,'frAL',(0,-.102,v),(width-.112,.069,.127),.011,1)
            a.box('bezel',(-width*.5-.159,.006,v),(.112,.01,.042))
            b.box('frNight',(0,.001,v),(width-.121,.014,.101))
        o.joint(b,'Crew stair hatch','crew_door',(0,-.087,z-length*.5+.014),X,1.361 if k==XL else 1.484)
    else:
        # The observer/entry alcove is distinct from the two pilot stations.
        # In the ATR, place the lever at the starboard service door aft.
        if k==ATR:
            side=1
            u=s.beam*.5-.081
            z=FWD+s.run-.745
            y=.912
        else:
            side=-1
            u=-s.w+.146
            z=1.793 if k==B6 else 1.249
            y=.872
        block(a,s.trim,(u,y,z),(.052,1.638,.647),.084,0)
        block(a,s.panel,(u-side*.028,y,z),(.034,.294,.477),.053,0)
        block(a,'frNight',(u-side*.046,y,z),(.016,.093,.261),.042,0)
        a.pin('frTin',u-side*.051,y,z+.111,.048,-side*.026,0)
        pivot=(u-side*.091,y,z+.111)
        b.pin('chrome',*pivot,.031,-side*.045,0)
        b.line('alloy',.017,pivot,(u-side*.146,y,z+.065),(u-side*.146,y,z-.126))
        b.pin('red',u-side*.146,y,z-.122,.023,.104)
        o.joint(b,'Entry handle',s.entry,pivot,X,radians(84))
    o.save(a,'Cabin entry fittings' if k==ATR else 'Crew access fittings')


def upper_section(k,s,n=40):
    """Continuous floor-to-crown barrel. The transporters are wider at
    mid-height than at the floor, the LCF has nearly vertical cheek walls."""
    r=s.beam*.5
    if k==LCF:
        return [(-r,0),(-r,2.681)]+[(-r*cos(pi*i/n),3.415+(s.rise-3.415)*sin(pi*i/n))
                                       for i in range(n+1)]+[(r,2.681),(r,0)]
    t=.789 if k==ST else .897
    base=s.rise/(1+sin(t))
    return [(r*sin(-pi*.5-t+(pi+2*t)*i/n),base*(sin(t)+cos(-pi*.5-t+(pi+2*t)*i/n)))
            for i in range(n+1)]


def outline(a,mat,contour,lo,hi):
    # Convex cross-section of an end wall. Use the same vertices as the
    # adjacent hoops to avoid chords cutting across the cargo profile.
    a.loft(mat,[[(x,y,z) for x,y in contour] for z in (lo,hi)])


def arch(a,m,section,z0,z1,thick):
    """Extrude the inner contour in Z, including a return behind the skin."""
    rows=[]
    for x,y in section:
        rows.append([(x,y,z0),(x,y,z1),(x*(1+thick),y*(1+thick),z1),
                     (x*(1+thick),y*(1+thick),z0)])
    # The first and last rows form a U. Use separate frusta to avoid
    # the ambiguous winding of a loft through a complete arch.
    for left,right in zip(rows,rows[1:]):
        a.loft(m,[left,right])


def transporter(o,k,s):
    a=Parts()
    nose=k!=LCF
    xl=k==XL
    front=FWD
    rear=front+s.run
    h=s.rise
    w=s.beam*.5
    contour=upper_section(k,s)
    foot=contour[-1][0]
    skin={ST:'frTinGreen',XL:'frMint',LCF:'frTin'}[k]
    # Short lengths keep thin long triangles out of the roof lighting runs.
    bays=round(s.run/3)
    for i in range(bays):
        arch(a,skin,contour,front+s.run*i/bays,front+s.run*(i+1)/bays,.011)
    a.box('frAL',(0,-.062,(front+rear)/2),(2*foot+.086,.124,s.run))
    end=rear if nose else front
    outline(a,skin,contour,end,end+(.082 if nose else -.082))
    block(a,'frAsh',(0,1.711,end+(-.034 if nose else .034)),(3.054,3.341,.074),.431)
    block(a,'frTin',(0,1.501,end+(-.083 if nose else .083)),(2.461,2.884,.041),.397)
    for d in SIDES:
        a.box('frSeal',(d*(foot-.27),.015,(front+rear)/2),(.433,.03,s.run))
        a.box('frNight',(d*(foot-.076),.114,(front+rear)/2),(.145,.216,s.run))
        a.box('frAL',(d*(foot-.163),.164,(front+rear)/2),(.044,.152,s.run))
        a.box('alloy',(d*(foot-.509),.038,(front+rear)/2),(.042,.077,s.run))
        if k==LCF:
            a.box('ivory',(d*(w-.056),1.23,(front+rear)/2),(.118,2.459,s.run))
            a.box('frAL',(d*(w-.129),.297,(front+rear)/2),(.047,.493,s.run))
            a.pin('frRust',d*(w-.17),2.718,front,.087,s.run)
            a.pin('charcoal',d*(w-.202),2.573,front,.046,s.run)
        elif k==ST:
            a.loft('frRust',[[(d*x,y,z) for x,y in ((foot,.037),(foot+.07,.037),
                    (foot+.537,1.198),(foot+.449,1.198))] for z in (front,rear)])
        else:
            a.pin('frNight',d*(foot+.051),.304,front,.051,s.run)
        # Protected runs along the upper ribs. The XL carries a cable
        # route at the shoulder, the Dreamlifter also has roof stringers.
        picks={ST:(8,15),XL:(9,14),LCF:(8,13,17,20)}[k]
        for i in picks:
            x,y=contour[i]
            for bay in range(bays):
                a.pin('frAsh' if k==XL else skin,abs(x)*.981*d,y*.979,
                      front+bay*s.run/bays,.024,s.run/bays)
    # Inner jamb and threshold cover the clearance around the moving panel.
    lip=[(x*.954,.132+y*.953) for x,y in contour]
    j0,j1=(front-.106,front+.028) if nose else (rear-.057,rear+.007)
    arch(a,'frSeal',lip,j0,j1,.066)
    a.box('frAsh',(0,.068,(j0+j1)*.5),(2*foot,.141,j1-j0))
    o.save(a,'Cabin barrel and sill')
    # Real openings: a separate forward upper hatch or an aft swing-tail.
    a=Parts()
    outline(a,'frAL' if nose else 'frAsh',
            [(x*.994,.063+y*.981) for x,y in contour],front-.33 if nose else rear+.063,
            front-.251 if nose else rear+.156)
    # Keep the transverse hatch fittings to one side of the fixed jambs.
    if nose:
        face=front-.246
        for j in range(3):
            r=.936-.249*j
            tube(a,'frIce' if xl else 'frTinGreen',
                 [(x*r,h*.47+(y-h*.47)*r,face+.025) for x,y in contour],.041,8)
        for i in range(-3,4):
            block(a,'frAL',(i*.573,1.126,face+.053),(.433,.987,.062),.074)
            a.box('frSeal',(i*.573,.863,face+.091),(.197,.047,.019))
        a.box('frNight',(0,.262,face+.036),(foot*1.67,.111,.089))
        for d in SIDES:
            block(a,'frYellow',(d*1.735,1.997,face+.038),(.173,.248,.048),.021)
        o.joint(a,'Cabin upper nose door','nose_hatch',(0,h+.181,front-.184),X,
                radians(60 if xl else 61))
    else:
        face=rear+.059
        for i in range(12):
            a.box('frAL',(-2.53+i*.46,2.05,face-.008),(.044,3.716,.036))
        for i in range(4):
            a.box('frIce',(0,.391+i*.889,face-.017),(5.457,.056,.032))
        tube(a,'frYellow',[(x*.934,.195+y*.924,face-.008) for x,y in contour],.026)
        o.joint(a,'Cabin tail pressure frame','swingtail',(-w-.234,0,rear+.184),Y,-radians(93))
    # An unlined rib bay, then closely spaced locking carriages.
    a=Parts()
    zz=front+.291
    inner=[(x*.968,.043+y*.975) for x,y in contour]
    arch(a,'frSalt' if k==ST else 'frAL' if k==LCF else 'frIce',inner,zz-.03,zz+.03,.035)
    for d in SIDES:
        for i in range(5,20,2):
            x,y=inner[i]
            a.pin('alloy',abs(x)*d,y,zz-.044,.031,.085)
            a.pin('frNight',abs(x)*d,y,zz-.046,.017,.09)
        if k==LCF:
            a.box('frYellow',(d*(w-.141),1.967,zz),(.084,.18,.254))
            a.box('frTin',(d*(w-.129),1.141,zz),(.038,.215,.232))
            a.box('charcoal',(d*(w-.156),1.172,zz),(.011,.048,.116))
    count={ST:66,XL:76,LCF:44}[k]
    repeat(o,a,'exposed hoop stations',[zz+(s.run-.561)*i/(count-1) for i in range(count)])
    a=Parts()
    for d in SIDES:
        x=d*(foot-.325)
        a.box('alloy',(x,.047,zz),(.209,.046,.351))
        a.pin('chrome',x-.087,.094,zz,.052,.174,0)
        for i in SIDES:
            a.box('frRust' if not xl else 'frTin',(x+i*.083,.098,zz),(.023,.098,.147))
        # Through-axle support saddles and retaining pins at every station.
        for t in SIDES:
            a.pin('frNight',x+t*.095,.094,zz,.022,t*.004,0)
            a.pin('chrome',x+t*.098,.094,zz,.009,t*.004,0)
            a.pin('frSeal',x+t*.081,.068,zz+.136,.013,.006,1)
        if xl:
            for j in range(7):
                a.box('frTin',(d*(j+.48)*.266,.006,zz),(.118,.013,.447))
        elif k==ST and d==1:
            for j in range(5):
                a.box('frTin',(0,.003,zz+j*.082),(foot*1.436,.008,.012))
    repeat(o,a,'transfer rails',[zz+i*.514 for i in range(int((s.run-.355)/.514))])
    a=Parts()
    for d in SIDES:
        if k==LCF:
            x=.956*w*d
            a.box('frIce',(x,3.517,zz),(.104,.186,.52))
            a.box('lamp',(x-d*.057,3.519,zz),(.023,.114,.391))
            a.box('lamp',(1.37*d,h-.604,zz),(.074,.068,1.615))
            if d==1:
                a.box('frNight',(0,.015,zz),(foot*1.726,.019,.116))
        elif k==ST:
            x=d*(foot+.167)
            block(a,'frRust',(x,.54,zz),(.103,.329,.341),.036,0)
            block(a,'cream',(x-d*.061,.54,zz),(.043,.201,.242),.021,0)
        else:
            x=d*(foot+.371)
            block(a,'frSalt',(x,.711,zz),(.176,.564,.389),.041,0)
            block(a,'lamp',(x-d*.094,.878,zz),(.058,.198,.32),.024,0)
            for j in range(4):
                a.box('alloy',(x-d*.096,.503+j*.062,zz),(.029,.019,.26))
    repeat(o,a,'hold lighting',[zz+1.282+j*2.057 for j in range(int(s.run/2.057))])
    special_load(o,k,s,foot)


def special_load(o,k,s,foot):
    a=Parts()
    z=FWD+2.394
    if k==ST:
        # The port-side loader station has two oval access covers, a breaker
        # bank, emergency buttons and the adjacent inspection windows.
        u=-foot+.104
        block(a,'frRust',(u,1.048,z),(.204,2.047,2.594),.058,0)
        for d in SIDES:
            block(a,'frWhite',(u+.123,.543,z-.618+d*.259),(.053,.711,.436),.215,0)
            block(a,'frTin',(u+.127,1.423,z-.317+d*.411),(.056,.569,.653),.034,0)
            for i in range(7):
                for j in range(4):
                    a.box('frSeal',(u+.161,1.271+.092*j,z-.317+d*.411+(i-3)*.078),(.023,.059,.062))
            a.pin('red',u+.158,1.637,z-.108+d*.411,.042,.088,0)
        for i in range(3):
            block(a,'frAL',(u+.132,.543+.342*i,z+.692),(.084,.271,.553),.03,0)
            block(a,'frDusk',(u+.179,.541+.342*i,z+.693),(.023,.191,.461),.024,0)
        # Cylindrical wrapped load on the far cradle, like Beluga 1.
        v=FWD+22.35
        a.pin('frRust',0,2.988,v,2.026,8.6)
        for n in range(3):
            ring(a,'frYellow',(0,2.988,v+.248+4*n),2.023,2.052,2,42,.045)
            block(a,'alloy',(0,.287,v+.248+4*n),(3.871,.306,.417),.048,1)
            for sign in SIDES:
                a.line('frTinGreen',.115,(sign*1.751,.348,v+.248+4*n),(sign*1.443,1.553,v+.248+4*n))
        a.box('frApricot',(0,2.603,v-.016),(.45,.466,.026))
    elif k==XL:
        for i in range(12):
            a.box('frYellow' if i%2==0 else 'frNight',((i-5.5)*.337,.063,z),(.336,.109,.123))
        # Small pendant/control box suspended from an exposed port frame.
        u=-foot+.091
        block(a,'frIce',(u,1.252,z+2.52),(.128,.494,.451),.043,0)
        for n in range(3):
            for j in range(3):
                a.pin('frNight',u+.061,1.162+.092*n,z+2.416+.102*j,.027,.036,0)
        a.line('frNight',.019,(u,1.497,z+2.518),(u,1.76,z+2.524),(u-.544,1.846,z+2.524))
    else:
        # At the tail, expose the latch line and a yellow maintenance
        # stand. Leave the two tracks clear at the opening.
        v=FWD+s.run-4.827
        block(a,'frYellow',(-1.461,.316,v),(1.11,.333,2.383),.073,1)
        for d in SIDES:
            a.line('frYellow',.033,(-1.46+d*.49,.483,v-.979),(-1.46+d*.49,2.162,v-.979),
                   (-1.46+d*.49,2.162,v+.987),(-1.46+d*.49,.483,v+.987))
            for i in SIDES:
                a.pin('frNight',-1.46+d*.42,.157,v+i*.889,.116,.087,0)
            for j in range(7):
                a.pin('alloy',d*(foot-.15),.448+j*.312,FWD+s.run-.284,.077,.212)
                a.pin('frYellow',d*(foot-.15),.448+j*.312,FWD+s.run-.078,.054,.05)
        for j in range(4):
            a.box('alloy',(-1.46,.574+.237*j,v-.82+.274*j),(1.024,.074,.32))
    o.save(a,'Cabin '+s.deck+' load fixtures')


def door_profile(k,s):
    w=s.beam*.5
    # Measured at the main deck. The production freighters have much
    # flatter ceilings and a shallower upper curve than the transporters.
    coeff={
        B6:((.03,.973),(.72,1),(1.41,.97),(1.864,.92),(2.228,.837),(2.528,.726)),
        B7:((.034,.958),(.83,1),(1.55,.988),(2.06,.941),(2.631,.852),(3.039,.764)),
        ATR:((.03,.942),(.53,.998),(.87,1),(1.249,.941),(1.604,.806),(1.791,.671))}
    return [(w*r,y) for y,r in coeff[k]]


def contour_panel(a,mat,profile,side,z0,z1,depth=.03):
    a.loft(mat,[[(side*x,y,z0),(side*x,y,z1),(side*(x+depth),y,z1),
                 (side*(x+depth),y,z0)] for x,y in profile])


def sidehold(o,k,s):
    w=s.beam*.5
    start,end=FWD,FWD+s.run
    a=Parts()
    z0={ATR:start+.877,B6:start+2.163,B7:end-8.357}[k]
    width={ATR:2.94,B6:3.4,B7:3.72}[k]
    z1=z0+width
    z=(start+end)/2
    profile=door_profile(k,s)
    x,y=profile[-1]
    top=[(x,y),(.916*x,y+.601*(s.rise-y)),(.775*x,s.rise-.017),(.621*x,s.rise)]
    a.box('frAL' if k!=B7 else 'frWhite',(0,-.043,z),(2*w,.086,s.run))
    a.box('frWhite',(0,s.rise+.025,z),(1.242*x,.05,s.run))
    for d in SIDES:
        contour_panel(a,'ivory',top,d,start,end)
        for za,zb in ([(start,end)] if d>0 else [(start,z0),(z1,end)]):
            contour_panel(a,'frWhite',profile,d,za,zb)
            a.box('frTin',(d*profile[0][0],.088,(za+zb)*.5),(.061,.178,zb-za))
            if k==ATR:
                a.box('frRust',(d*(w-.025),.511,(za+zb)*.5),(.027,.017,zb-za))
    contour=[(-u,v) for u,v in profile+top[1:]]+list(reversed(profile+top[1:]))
    for zz in (start,end):
        outline(a,'frIce',contour,zz-.015,zz+.015)
        sign=1 if zz==start else -1
        block(a,'frTin',(0,.828,zz+.033*sign),(.874,1.609,.034),.074)
        block(a,'ivory',(0,.828,zz+.059*sign),(.796,1.539,.021),.063)
        block(a,'charcoal',(.262,.807,zz+.083*sign),(.138,.034,.022))
        if k!=ATR:
            for d in SIDES:
                for j in range(6):
                    a.box('frTin',(d*.907,1.512+j*.036,zz+.032*sign),(.498,.018,.016))
    a.box('frAsh',(0,s.rise-.028,z),(.281 if k==ATR else .461,.059,s.run))
    for d in SIDES:
        a.box('frAL',(d*(.168 if k==ATR else .25),s.rise-.017,z),(.025,.039,s.run))
    for v in (z0-.013,z1+.013):
        tube(a,'frRust' if k==ATR else 'alloy',[(-u,y0,v) for u,y0 in profile],.021)
    a.box('frNight',(-x,y-.014,(z0+z1)/2),(.097,.045,width))
    a.box('frTin',(-profile[0][0],.041,(z0+z1)/2),(.114,.082,width))
    for v in (z0,z1):
        tube(a,'frSeal',[(-u+.033,y0,v) for u,y0 in profile],.031)
    o.save(a,'Cabin main deck liner')
    a=Parts()
    # Closed position follows the curved section. The top hinge is set
    # outside the skin, so the upper return swings away from the crown.
    leaf=[(u,v+.062 if i==0 else v-.064 if i==len(profile)-1 else v) for i,(u,v) in enumerate(profile)]
    contour_panel(a,'frIce' if k==ATR else 'ivory',leaf,-1,z0+.032,z1-.032,.049)
    for j in range(4):
        v=z0+width*(j+.5)/4
        if k==ATR:
            tube(a,'frTin',[(-u+.014,t,v) for u,t in leaf],.012)
        else:
            for dy in (.523,1.224):
                block(a,'frAsh',(-w+.051,dy,v),(.067,.139,.242),.021,0)
                a.box('frSeal',(-w+.089,dy,v),(.021,.082,.185))
        block(a,'frNight',(-profile[0][0]+.039,.178,v),(.098,.115,.206),.017,0)
        a.pin('frAL',-profile[0][0]+.092,.181,v,.033,.031,0)
    a.box('frYellow',(-profile[0][0]+.018,.102,(z0+z1)/2),(.034,.019,width-.083))
    o.joint(a,'Cabin curved freight hatch','cargo' if k==ATR else 'main_cargo',
            (-x-.114,y+.006,(z0+z1)/2),Z,-radians(102 if k==ATR else 153))
    # Keep the door bay completely free of stationary stringers.
    for d in SIDES:
        stations=[start+.414+i*.947 for i in range(int((s.run-.216)/.947))]
        if d<0:
            stations=[v for v in stations if not z0-.286<v<z1+.286]
        a=Parts()
        v=stations[0]
        tube(a,'frAL',[(d*(u-.012),y0,v) for u,y0 in profile+top[1:]],.011)
        if k in (B6,B7):
            block(a,'frTin',(d*(w-.045),.865,v),(.057,.225,.117),.015,0)
            for j in range(4):
                a.box('frNight',(d*(w-.012),.802+j*.044,v),(.013,.012,.076))
            x0,y0=profile[3]
            a.box('lamp',(d*(x0-.028),y0,v),(.048,.072,.266))
        else:
            block(a,'frAL',(d*(w-.032),.798,v),(.044,.126,.073),.015,0)
            a.pin('rubber',d*(w-.057),.798,v,.024,-.011*d,0)
        repeat(o,a,'wall panel '+str(d),stations)
    a=Parts()
    base=start+.716
    block(a,'frNight',(0,s.rise-.069,base),(.177,.03,.339),.021,1)
    block(a,'lamp',(0,s.rise-.086,base),(.112,.019,.231),.022,1)
    for d in SIDES:
        a.box('frTin',(d*x*.307,s.rise-.015,base),(.237,.031,.061))
    repeat(o,a,'overhead cargo lamps',[base+1.233*i for i in range(int((s.run-.12)/1.233))])
    floor_system(o,k,s,z0,z1)
    return z0,z1


def floor_system(o,k,s,z0,z1):
    a=Parts()
    z=FWD+s.run/2
    lanes={B6:(-1.893,-1.212,-.501,.501,1.212,1.893),
           B7:(-2.254,-1.852,-.809,0,.809,1.852,2.254),ATR:(-.79,-.323,.323,.79)}[k]
    for u in lanes:
        a.box('frSeal',(u,.009,z),(.177,.023,s.run-.103))
        for d in SIDES:
            a.box('frAL',(u+.076*d,.032,z),(.019,.043,s.run-.114))
    if k==ATR:
        for j in range(9):
            a.box('frTin',((j-4)*.24,.007,z),(.109,.009,s.run-.18))
    else:
        for d in SIDES:
            u=.099 if k==B6 else 1.303
            a.box('frNight',(u*d,.006,z),(.149 if k==B6 else .45,.013,s.run-.12))
            if k==B7:
                a.box('frAsh',(d*.334,.009,z),(.269,.018,s.run-.14))
    o.save(a,'Cabin roller channels')
    # Rollers, recessed ball mats at the opening, lock heads and guides.
    a=Parts()
    first=FWD+.226
    for x in lanes:
        if k==B7 and x==0:
            block(a,'frIce',(0,.049,first),(.263,.054,.237),.014,1)
            for i in SIDES:
                a.pin('frTin',i*.088,.077,first,.026,.012,1)
            a.box('frNight',(0,.084,first),(.084,.021,.132))
        else:
            a.pin('alloy',x-.067,.047,first,.027,.134,0)
            a.pin('frAL',x-.055,.047,first,.029,.11,0)
            for d in SIDES:
                a.pin('frNight',x+.046*d,.047,first,.0296,.004*d,0)
                a.pin('chrome',x+.074*d,.053,first+.086,.006,.004,1)
            if k==ATR:
                a.box('frApricot',(x+.077,.054,first-.072),(.017,.003,.026))
    spacing={B7:.384,B6:.447,ATR:.393}[k]
    repeat(o,a,'low profile rollers',[first+i*spacing for i in range(int((s.run-.18)/spacing))
                                        if not z0-.026<first+i*spacing<z1+.026])
    z=z0+.229
    for i,x in enumerate(lanes):
        a=Parts()
        block(a,'frTin',(x,.032,z),(.145,.031,.221),.024,1)
        a.pin('charcoal',x,.052,z,.059,.011,1)
        a.pin('chrome',x,.062,z,.041,.013,1)
        repeat(o,a,'ball transfer '+str(i),[z+.261*j for j in range(int((z1-z)/.261))])
    a=Parts()
    for d in SIDES:
        u=d*(.994 if k==ATR else 2.062 if k==B6 else 2.514)
        block(a,'alloy',(u,.048,first),(.147,.076,.253),.021,1)
        a.pin('frSeal',u-.067,.079,first,.027,.134,0)
        block(a,'frYellow' if k==ATR else 'red',(u,.088,first+.049),(.072,.049,.152),.017,1)
    repeat(o,a,'restraint toggles',[first+i*1.022 for i in range(int((s.run-.188)/1.022))])
    a=Parts()
    if k==B6:
        # Cargo mesh barrier at the far end and a shelf of lashing straps.
        v=FWD+s.run-1.364
        for i in range(15):
            a.box('frBelt',((i-7)*.231,1.255,v),(.028,2.411,.012))
        for i in range(9):
            a.box('frNight',(0,.207+i*.269,v-.012),(3.419,.026,.015))
        for d in SIDES:
            a.line('frYellow',.021,(1.74*d,.093,v),(1.74*d,2.417,v),(0,2.568,v))
        for j in range(4):
            block(a,'frAL',(.984,.193,v-.489-j*.477),(.563,.184,.401),.039,1)
            ring(a,'frStraw',(.984,.326,v-.489-j*.477),.069,.167,1,18,.057)
    elif k==B7:
        # A pair of 96 x 125 inch stations with faceted container shoulders.
        for d in SIDES:
            u=1.235*d
            v=FWD+3.018
            a.box('alloy',(u,.118,v),(2.438,.067,3.175))
            profile=[(-1.185,.157),(1.185,.157),(1.185,1.973),(.781,2.699),
                     (-.781,2.699),(-1.185,1.973)]
            a.loft('frAL', [[(u+x,y,z) for x,y in profile] for z in (v-1.536,v+1.536)])
            for y in (.188,1.873,2.67):
                a.box('chrome',(u,y,v+1.556),(1.569 if y>2 else 2.383,.036,.038))
            block(a,'frMarine',(u,1.088,v+1.564),(2.231,1.659,.041),.036)
            for j in range(8):
                a.box('frBelt',(u-.919+j*.262,1.084,v+1.593),(.032,1.611,.012))
            a.box('frWhite',(u-.643,1.573,v+1.605),(.414,.209,.012))
            for j in range(7):
                a.box('charcoal',(u-.786+j*.038,1.57,v+1.616),(.021,.116,.006))
    else:
        # ATR bulk parcels: narrow pallets, staggered layers and webbing.
        for j in range(3):
            v=FWD+10.073+j*1.678
            a.box('frBox',(0,.158,v),(2.13,.126,1.547))
            for row in range(3):
                cols=3 if row<2 else 2
                for i in range(cols):
                    u=(i-(cols-1)/2)*.654
                    for n in SIDES:
                        box=(u,.432+row*.442,v+n*.363)
                        block(a,'frBox' if (row+i+j)%2 else 'frStraw',box,(.641,.431,.712),.019,1)
                        a.box('frParch',(u,box[1],box[2]-.358),(.163,.089,.008))
                        a.box('frSalt',(u,box[1]+.216,box[2]),(.069,.004,.706))
            for d in SIDES:
                a.box('frBelt',(d*.433,.901,v-.732),(.048,1.341,.029))
                a.box('frBelt',(d*.433,1.557,v),(.049,.027,1.486))
                block(a,'chrome',(d*.433,.729,v-.754),(.077,.093,.029),.009)
    o.save(a,'Cabin '+s.deck+' restraints and loads')


def cameras(o,k,s,door):
    labels=[]
    def shot(name,eye,target,fov):
        labels.append(name.split('|'))
        o.view(eye,target,fov)

    c=s.c
    shot('機長視野|Captain view|機長席',(-c,1.245,.26),(-c*.541,.942,-.683),71)
    shot('駕駛艙全景|Flight deck|操縦室全景',(0,1.406,1.167),(0,.801,-.397),73)
    panels={ST:'引擎圓錶與 ECAM|Engine gauges and ECAM|エンジン計器と ECAM',
            XL:'飛行與系統屏|Flight and system displays|飛行・システム表示',
            LCF:'四發與備用表|Four engines and standby instruments|四発計器と予備計器',
            B6:'改裝大屏|Large display retrofit|大型画面改修',
            B7:'五屏主板|Five-screen panel|主計器盤の5画面',
            ATR:'直式五屏|Five portrait displays|縦型5画面'}
    shot(panels[k],(-.142,1.053,-.052),(-.162,.811,-.642),58)
    name='雙發中央台|Twin-engine console|双発操作台'
    if k==LCF:
        name='四發推力台|Four thrust levers|四発推力レバー'
    elif k==ATR:
        name='動力與狀態桿|Power and condition levers|出力・コンディションレバー'
    elif k==XL:
        name='推力與配平輪|Thrust and trim wheels|推力とトリムホイール'
    shot(name,(.079,1.127,.265),(0,.519,-.093),62)
    shot('頂板與電氣組|Overhead electrical panel|頭上電気パネル',
         (.036,1.043,.518),(0,s.h-.104,-.072),71)
    f=FWD
    r=f+s.run
    if k in (ST,XL):
        shot('上層主貨艙|Upper cargo barrel|上部貨物室',(.16,2.199,f+1.021),(0,2.53,f+11),78)
        shot('機鼻上掀門|Upper nose hatch|前部上開き扉',(-.528,2.451,f+5.835),(0,3.09,f),72)
        if k==ST:
            shot('裝載控制箱|Loader controls|搭載操作盤',(-.304,1.438,f+2.99),(-2.295,1.08,f+2.245),61)
            shot('包覆貨件與托架|Wrapped load and cradle|梱包貨物と受け台',
                 (1.561,1.798,f+17.332),(0,2.63,f+22.55),64)
            shot('護板與滑軌|Kick plates and rails|保護板とレール',
                 (.48,1.13,f+8.861),(2.22,.287,f+7.11),63)
        else:
            shot('裸露框架|Exposed frames|露出フレーム',(.54,2.411,f+4.02),(-2.025,6.318,f+6.678),82)
            shot('地板限位桿|Transfer stop|床のストッパー',
                 (.145,1.619,f+4.969),(0,.066,f+2.393),68)
            shot('裝載開關盒|Load control box|搭載スイッチ箱',
                 (-.973,1.463,f+5.444),(-2.382,1.186,f+4.889),59)
        shot('下層登機梯|Lower entry stairs|下部乗降階段',
             (.408,1.406,s.aft+.332),(0,.04,s.aft+1.091),72)
    elif k==LCF:
        shot('加大貨艙|Enlarged cargo bay|拡張貨物室',(.253,2.234,f+1.242),(0,2.672,f+19),78)
        shot('側擺尾門|Swing tail|スイングテール',
             (.803,2.671,r-7.33),(-.421,3.037,r),66)
        shot('尾框鎖銷|Tail lock pins|尾部ロックピン',
             (1.141,1.869,r-1.741),(2.992,1.414,r-.191),54)
        shot('頂部縱樑|Ceiling stringers|天井縦通材',
             (1.439,2.741,f+12.441),(-.188,6.001,f+9.439),70)
        shot('工作梯與雙軌|Access stand and tracks|作業台とレール',
             (.66,1.631,r-8.071),(-1.457,.854,r-4.887),67)
    else:
        lo,hi=door
        mid=(lo+hi)/2
        eye=.584*s.rise
        if k==B7:
            shot('主貨艙雙列|Twin pallet lanes|主貨物室の2列',(.292,eye,r-1.66),(0,eye*.918,f+7),72)
        else:
            shot('主貨艙縱覽|Main deck|主貨物室全景',(.173,eye,f+1.191),(0,.757*eye,r-3),74)
        shot('左側主貨門|Main cargo door|左舷貨物扉',
             (.711*s.beam/2,eye,mid+.531),(-s.beam/2,.444*s.rise,mid),77)
        shot('轉運滾珠|Ball transfer mat|ボールマット',
             (-.087,.859,mid-.633),(-.566,.054,mid+.192),61)
        if k==B6:
            shot('觀察席與摺椅|Observer and fold-down seats|オブザーバー席と折り畳み席',
                 (-.177,1.311,.895),(.109,.919,2.101),81)
            shot('後擋網與繫帶|Barrier and lashings|後部ネットと固定帯',(-.469,1.242,r-4.996),(0,.97,r-1.69),68)
        elif k==B7:
            shot('貨盤與固定帶|Pallet pair and restraints|パレットと固定帯',
                 (.838,1.497,f+8.597),(0,1.376,f+4.478),63)
            shot('中央鎖具|Centre locks|中央ロック',(-.587,.855,f+17.114),(.027,.079,f+17.803),62)
        else:
            shot('散貨綁帶|Bulk parcel straps|小口貨物の固定帯',(-.362,1.15,f+7.194),(0,.754,f+9.321),68)
            shot('後方勤務門|Rear service door|後部サービスドア',
                 (-.721,1.172,r-1.626),(1.196,.86,r-.753),65)
    if k in JETS:
        shot('機組入口把手|Crew entry handle|乗員用ドアハンドル',
             (-.301,1.218,2.021 if k==B6 else 1.561),(-s.w+.164,.878,1.747 if k==B6 else 1.206),61)
    if k==XL:
        shot('側桿與側台|Sidestick and side shelf|サイドスティックと側台',
             (-.551,1.184,.241),(-.982,.878,-.094),62)
        shot('中央台平板|Portable display|携帯ディスプレイ',
             (.019,1.033,.956),(0,.702,.437),55)
    else:
        shot('操縱盤與直柱|Yoke and column|操縦輪と操縦桿',
             (-c+.168,.959,.323),(-c,.732,-.159),60)
    shot('左席方向舵腳蹬|Captain pedals|機長席ラダーペダル',
         (-c-.153,.363,-.468),(-c,.195,-.748),72)
    shot('座椅與安全帶|Seat and harness|シートとハーネス',
         (-.197,1.127,-.297),(-c,.734,.477),65)
    if k=='belugaxl':
        shot('副駕駛側桿|First officer sidestick|副操縦士のサイドスティック',
             (.551,1.184,.241),(.982,.878,-.094),62)
    return labels


def build(o,k):
    s=SPEC[k]
    glazing(o,k,s)
    seats=crew(o,k,s)
    instrument_board(o,k,s)
    overhead(o,k,s)
    wheels(o,k,s)
    pedals(o,k,s)
    pedestal(o,k,s)
    entrance(o,k,s)
    hold_mesh,hold_joint=len(o.meshes),len(o.rig)
    door=transporter(o,k,s) if k in (ST,XL,LCF) else sidehold(o,k,s)
    labels=cameras(o,k,s,door)
    # The Beluga's cockpit is below the loading sill. Keep it out of
    # sight through the open hatch even in a view down the roller bed.
    if k in (ST,XL):
        lift=2.86 if k==XL else 2.53
        for e in o.meshes[hold_mesh:]:
            e['qo'][1]+=lift
        for j in o.rig[hold_joint:]:
            x,y,z=j['pv']
            j['pv']=[x,y+lift,z]
        for v in o.views[5:10]:
            for attr in ('eye','target'):
                x,y,z=v[attr]
                v[attr]=[x,y+lift,z]
    # Centre the complete exhibit about its longitudinal midpoint. Keep
    # each packed position under the 40.96 m spatial bin limit. The two
    # Beluga hatches are above the flight deck; the modules are not nested.
    shift=(FWD+s.run)/2
    for e in o.meshes:
        e['qo'][2]-=shift
    for j in o.rig:
        x,y,z=j['pv']
        j['pv']=[x,y,z-shift]
    for d in o.displays:
        d['centre'][2]-=shift
    for v in o.views:
        for attr in ('eye','target'):
            x,y,z=v[attr]
            v[attr]=[x,y,z-shift]
    return dict(deck=s.deck,suite=s.suite,engines=4 if k==LCF else 2,
                width=s.beam,height=s.rise,seats=seats,labels=labels)
