"""Six jet interior studies. Right, up, aft in metres. See ga-jet.md."""
from math import cos, sin, pi, radians, tau
from typing import NamedTuple
import numpy as np

from executive_interiors import Parts, PALETTE, arc
from rotor_interiors import shoulder_webbing

PALETTE.update(jetWool=(.37,.36,.34), jetStone=(.51,.49,.47), jetWeb=(.11,.103,.095),
               jetNight=(.015,.031,.083), jetOcean=(.033,.091,.26), jetTeal=(.014,.186,.219),
               jetLilac=(.77,.329,.738), jetIce=(.67,.749,.793), jetPearl=(.926,.903,.87),
               jetOchre=(.92,.414,.047), jetSaddle=(.37,.154,.06), jetMalt=(.59,.46,.322),
               jetIron=(.091,.097,.119), jetMilk=(.735,.71,.65), jetPiping=(.33,.265,.224))
SIDES = (-1, 1)
X, Y, Z = (1,0,0), (0,1,0), (0,0,1)


class Airframe(NamedTuple):
    deck: str
    suite: str
    beam: float
    height: float
    half: float             # deck, at sill
    seat: float
    cap: float
    post: float
    rake: float
    quarter: float
    door: float             # entry clear span, along Z
    bay: float              # start of window bays
    pitch: float
    count: int
    opening: tuple          # length, height, radius, eye line
    lining: str
    ledge: str
    floor: str


JETS = {
    'citation':Airframe('560XL XLS+', 'Collins Pro Line 21',1.68,1.73,.813,.388,1.049,
        .579,.375,.39,.693,2.08,.659,6,(.302,.403,.114,1.062),'bone','walnut','jetWool'),
    'hondajet':Airframe('HA-420 Elite II','Garmin G3000',1.52,1.47,.757,.354,.993,
        .532,.327,.308,.612,1.615,.727,3,(.344,.379,.121,.945),'silk','ebony','jetIron'),
    'f10x':Airframe('Falcon 10X','NeXus',2.77,2.03,1.158,.549,1.141,
        .759,.449,.127,.878,2.215,.705,9,(.411,.485,.192,1.161),'jetPearl','ebony','suede'),
    'pc24':Airframe('PC-24','Honeywell ACE',1.69,1.55,.836,.404,1.028,
        .593,.39,.254,.701,1.931,.673,7,(.369,.411,.102,1.005),'silk','jetIron','jetWool'),
    'acj220':Airframe('ACJ TwoTwenty','Pro Line Fusion',3.30,2.10,1.236,.591,1.167,
        .83,.41,.05,.886,2.37,.536,12,(.304,.404,.147,1.19),'shell','espresso','ash'),
    'visionjet':Airframe('SF50 G3','Perspective Touch+',1.50,1.20,.737,.315,.841,
        .517,.311,.466,.759,1.449,.677,2,(.518,.389,.146,.765),'jetMilk','jetSaddle','ebony'),
}


def trim(a, mat, p, size, r=.006, axis=2, n=3):
    """Small milled parts with radiused corners."""
    i,j = (axis+1)%3,(axis+2)%3
    rings=[]
    for d in SIDES:
        row=[]
        for u,v in arc(size[i],size[j],r,n):
            point=list(p)
            point[i]+=u
            point[j]+=v
            point[axis]+=size[axis]*d/2
            row.append(point)
        rings.append(row)
    a.loft(mat,rings)


def strip(a, mat, row, other, toward, close=False):
    """Explicit facing for the inside of a curved shell or window return."""
    vs,fs=a.groups[mat]
    off=len(vs)
    vs.extend(row)
    vs.extend(other)
    n=len(row)
    for i in range(n if close else n-1):
        j=(i+1)%n
        for face in ((i,j,i+n),(j,j+n,i+n)):
            x,y,z=[np.array(vs[off+u]) for u in face]
            normal=np.cross(y-x,z-x)
            d=toward((x+y+z)/3) if callable(toward) else toward
            fs.append(tuple(off+v for v in (face if normal@d>0 else face[::-1])))


def ring(a, mat, p, r, inner, axis=1, n=20):
    def loop(rad):
        out=[]
        for t in np.arange(n)*tau/n:
            v=list(p)
            v[(axis+1)%3]+=rad*cos(t)
            v[(axis+2)%3]+=rad*sin(t)
            out.append(v)
        return out
    strip(a,mat,loop(r),loop(inner),(X,Y,Z)[axis],True)


def keys(a, x,y,z, cols,rows,dx=.022,dy=.019,top=False,mat='bezel'):
    for i in range(cols):
        for j in range(rows):
            u=x+(i-(cols-1)/2)*dx
            v=(j-(rows-1)/2)*dy
            p=(u,y,z+v) if top else (u,y+v,z)
            a.box(mat,p,(dx*.8,.008,dy*.74) if top else (dx*.8,dy*.74,.008))
            a.box('fog',(u,p[1]+.004,p[2]+.004),(dx*.41,.0018,.004 if top else .0016))


def dial(a,x,y,z,r=.013):
    a.pin('bezel',x,y,z,r*1.3,.008)
    a.pin('alloy',x,y,z+.008,r,.013)
    a.pin('charcoal',x,y,z+.021,r*.84,.005)
    a.box('ivory',(x,y+.48*r,z+.026),(.002,.79*r,.0015))


def cockpit(o,k,s):
    a=Parts()
    w=s.half
    h=min(s.height,1.862)
    base=s.cap-.048
    top=h-.092
    short=k=='visionjet'
    side_end=.69
    a.box('charcoal',(0,-.021,-.227),(2*w,.042,1.834))
    a.box('jetIron',(0,base*.5,-1.134),(1.654*w,base,.05))
    # Glare shield and forward quarter glazing. SF50 has a continuous windscreen.
    for side in SIDES:
        sill=[(0,base,-1.143),(side*(s.post+.049),base,-.91),
              (side*(w-.014),base-.097,s.quarter),(side*w,base-.117,side_end)]
        crown=[(0,top,-1.143+s.rake),(side*(s.post-.069),top,-.91+.81*s.rake),
               (side*(w-.113),top-.03,s.quarter+.033),(side*(w-.115),top-.034,side_end)]
        for i,(bottom,upper) in enumerate(zip(sill,crown)):
            if i==0 and (side<0 or short):
                continue
            if i!=2 or k in ('acj220','f10x','citation'):
                a.rod('charcoal',bottom,upper,(.022,.046,.024,.054)[i],14)
                a.rod(s.lining,np.add(bottom,(0,0,.021)),np.add(upper,(0,0,.021)),
                      (.019,.042,.022,.046)[i],14)
        a.line('jetIron',.034,*sill)
        a.line(s.lining,.039,*crown)
        for i in range(3):
            b,c=sill[i:i+2]
            heels=[(side*(w+.003) if j else 0,pt[1]-.071,pt[2])
                   for j,pt in enumerate((b,c),i)]
            if i:
                # The pilot sees the outside of this sloping return above the
                # sill. Give it thickness so the footwell also has an inner face.
                # Both skins must have the same diagonal on this twisted quad.
                inner=[b,c]
                down=lambda row:[(x,y-.012,z) for x,y,z in row]
                strip(a,'bay',inner,heels,Y)
                strip(a,'bay',down(inner),down(heels),(0,-1,0))
                strip(a,'bay',inner,down(inner),(-side,0,0))
                strip(a,'bay',heels,down(heels),(side,0,0))
                for j in (0,1):
                    row=[inner[j],heels[j]]
                    strip(a,'bay',row,down(row),(0,0,2*j-1))
            else:
                strip(a,'bay',[b,c],heels,(-side,0,1))
            strip(a,'bay',heels,[(x,0,z) for x,y,z in heels],(-side,0,1))
            u,v=crown[i:i+2]
            strip(a,s.lining,[u,v],[(x,h,z) for x,y,z in (u,v)],(-side,-1,1))
            strip(a,s.lining,[(x,h,z) for x,y,z in (u,v)],
                  [(0,h,u[2]),(0,h,v[2])],(0,-1,0))
        if short or k=='hondajet':
            trim(a,'jetIron',(side*.303,top-.025,-.694),(.385,.079,.011),.031)
        if w>1:
            # Wide forward shoulders around the side-stick recesses.
            a.pad('jetIron',(side*(w-.091),.759,-.503),(.174,.361,.085),.057)
            trim(a,'suede',(side*(w-.091),.746,-.455),(.159,.265,.019),.034)
            if k=='acj220':
                trim(a,'ink',(side*(w-.091),.756,-.44),(.145,.237,.013),.012)
                trim(a,'blue',(side*(w-.091),.756,-.432),(.131,.215,.004),.008)
            else:
                keys(a,side*(w-.091),.716,-.443,5,4,.026,.029)
                dial(a,side*(w-.091),.831,-.444,.021)
        # Raked instrument side consoles, moulded ledges and breaker panels.
        width=.118 if short or k=='hondajet' else (.211 if w>1 else .162)
        x=side*(w-width*.5-.029)
        yt=.422 if short else (.55 if w>1 else .514)
        a.pad('jetIron',(x,yt*.5,-.012),(width,yt,1.17),.046,0)
        trim(a,'suede',(x,yt+.005,.175),(width*.91,.01,.714),.034,1)
        if k=='citation':
            trim(a,'suede',(side*(w-.049),.687,.035),(.027,.232,.926),.026,0)
            for col in range(14):
                for row in range(4):
                    a.pin('bezel',side*(w-.067),.61+.049*row,-.361+.06*col,.013,-side*.016,0)
        if not short:
            for j in range(2 if k=='pc24' else 1):
                a.pin('ink',x,yt+.01,.273+.096*j,.042,.003,1)
                ring(a,'chrome',(x,yt+.0135,.273+.096*j),.044,.038)
            keys(a,x,yt+.015,.136,3,3,.025,.023,True)
        # Seat rails and footwell anti-slip mats.
        a.box('rubber',(s.seat*side,.004,-.564),(.339,.008,.656))
        for r in SIDES:
            a.box('alloy',(s.seat*side+r*.134,.009,.262),(.023,.018,.75))
    trim(a,'bay',(0,h-.018,-.066),(.49 if w>1 else .279,.045,1.034),.045,1)
    if w>1:
        for row in range(6 if k=='acj220' else 4):
            z=-.449+row*.13
            trim(a,'charcoal',(0,h-.05,z),(.448,.021,.123),.013,1)
            for j in range(8):
                x=(j-3.5)*.053
                a.box('red' if row==0 and j in (1,2,5,6) else 'alloy',(x,h-.067,z),(.033,.018,.039))
                a.pin('bezel',x,h-.076,z,.01,-.014,1)
        if k=='f10x':
            for side in SIDES:
                x=side*s.seat
                trim(a,'jetIron',(x,h-.056,-.21),(.215,.102,.62),.057,1)
                a.line('charcoal',.017,(x,h-.093,-.45),(x,h-.153,-.472),(x-side*.126,h-.184,-.47))
                rim=[(x+u,1.492+v,-.47-.105*v) for u,v in arc(.32,.239,.061)]
                a.line('fog',.0035,*rim,rim[0])
                a.box('cyan',(side*.307,.009,-.385),(.013,.01,.948))
    else:
        for z in (-.27,.043,.337):
            for side in SIDES:
                a.pin('charcoal',.085*side,h-.04,z,.033,-.011,1)
                a.pin('lamp',.085*side,h-.051,z,.021,-.003,1)
        if short:
            trim(a,'red',(0,h-.056,.098),(.089,.028,.134),.022,1)
            trim(a,'amber',(0,h-.075,-.183),(.072,.031,.087),.017,1)
    if k=='citation':
        # Suspended compass and its two fasteners above the windscreen post.
        trim(a,'suede',(0,h-.071,-.703),(.141,.133,.109),.026)
        a.pin('bezel',0,h-.076,-.656,.049,.019)
        ring(a,'alloy',(0,h-.076,-.636),.047,.042,2)
        for i in range(-4,5):
            a.box('ivory',(i*.008,h-.075,-.635),(.002,.009 if i%2 else .017,.002))
        a.box('red',(0,h-.091,-.633),(.003,.021,.003))
        for side in SIDES:
            a.pin('alloy',side*.054,h-.029,-.65,.005,.004)
    if k=='f10x':
        for side in SIDES:
            x=side*s.seat
            # The NeXus optical pods have paired gimbals beside the combiner.
            for z in (-.419,-.303,-.061):
                a.pin('alloy',x-.122,h-.065,z,.027,.244,0)
                for d in SIDES:
                    a.pin('bezel',x+d*.122,h-.065,z,.017,d*.006,0)
            trim(a,'bezel',(x,h-.112,-.327),(.151,.026,.118),.017,1)
            a.pin('alloy',x,h-.125,-.327,.049,-.012,1)
            a.pin('jetOcean',x,h-.137,-.327,.039,-.003,1)
    o.save(a,'Windshield and cockpit')


# Wheel positions on the selected panels. Local Z is the front of the
# mounting plate. In the viewer 0 is gear down, 1 is up.
GEAR_STATIONS={
    'citation':(.205,.581,-.561,.021,.031,.061),
    'hondajet':(-.18,.576,-.535,.018,.027,.054),
    'f10x':(.235,.888,-.56,.024,.041,.064),
    'acj220':(-.019,.815,-.558,.021,.036,.067),
}


def gear_handle(o,k,a):
    x,y,z,r,throw,arm=GEAR_STATIONS[k]
    # XLS+ to starboard of the upper CDU row, HA-420 by the left GTC.
    # The A220 strip is in the middle. NeXus puts its slot on the right
    # of the centre display. No emergency release is animated.
    high=2*throw+.047
    if k=='citation':
        trim(a,'suede',(x+.008,y+.006,-.576),(.081,.145,.035),.012)
        for dx,dy in ((0,.068),(-.019,.052),(.019,.052)):
            a.pin('bezel',x+dx,y+dy,z-.004,.007,.006)
            a.pin('green',x+dx,y+dy,z+.002,.004,.003)
        a.box('red',(x+.029,y+.032,z+.002),(.014,.007,.004))
    elif k=='hondajet':
        trim(a,'jetIron',(x,y,-.562),(.066,.097,.054),.012)
        for i in (-1,0,1):
            a.box('fog',(x+.023,y+.024*i,z+.001),(.01,.005,.003))
    elif k=='f10x':
        trim(a,'grey',(x,y-.01,-.576),(.097,.227,.034),.013)
        for d in SIDES:
            trim(a,'bezel',(x+d*.018,y-.094,z+.004),(.027,.035,.007))
            a.box('ivory',(x+d*.018,y-.094,z+.009),(.019,.004,.003))
    else:
        trim(a,'suede',(x+.016,y,-.575),(.111,.167,.036),.018)
        for dy in (-.054,.054):
            a.pin('bezel',x+.049,y+dy,z,.013,.009)
            a.box('jetMilk',(x+.049,y+dy,z+.01),(.015,.003,.003))
        trim(a,'jetIron',(x+.049,y,z+.004),(.031,.053,.009))
    trim(a,'alloy',(x,y,z+.003),(.027,high,.007),.011)
    trim(a,'ink',(x,y,z+.008),(.019,high-.009,.006),.008)
    for d in SIDES:
        for b in SIDES:
            a.pin('chrome',x+.022*d,y+b*(high/2-.009),z+.001,.0025,.004)
    lever=Parts()
    pivot=(x,y,z+.02)
    hub=(x,y-throw,z+.02+arm)
    lever.rod('jetIron' if k in ('acj220','hondajet') else 'alloy',pivot,hub,.007)
    lever.pin('chrome',x-.016,hub[1],hub[2],r*.59,.032,0)
    width=.022 if k=='hondajet' else .027
    lever.pin('jetMilk',x-width/2,hub[1],hub[2],r,width,0)
    for d in SIDES:
        lever.pin('jetIron',x+d*(width/2-.003),hub[1],hub[2],r+.0006,.002*d,0)
        lever.pin('grey',x+d*.016,hub[1],hub[2],r*.32,.002*d,0)
    o.joint(lever,'Landing gear '+k,'gear',pivot,X,-2*float(np.arctan2(throw,arm)))


def panel(o,k,s):
    a=Parts()
    top=s.cap
    w,low,finish={
        'citation':(.681,.483,'suede'),'hondajet':(.604,.537,'jetIron'),
        'f10x':(.954,.648,'charcoal'),'pc24':(.723,.515,'ash'),
        'acj220':(1.041,.631,'bay'),'visionjet':(.56,.383,'charcoal')
    }[k]
    # The front edge of the surround is at -.588. The screen glass is at -.561.
    a.pad(finish,(0,(low+top-.093)/2,-.669),(2*w,top-.093-low,.162),.052)
    a.pad('charcoal',(0,top-.062,-.791),(2*w+.049,.112,.469),.062,1)
    # Panel wings die into the coaming leaving room for the side sticks.
    for side in SIDES:
        a.rod('jetIron',(w*side,top-.043,-.571),(side*(w+.062),top-.158,-.542),.039)
    def screen(kind,x,y,b,h,z=-.561):
        o.display(a,kind,x,y,z,b,h)
    if k=='citation':
        for side in SIDES:
            screen('pfd',side*.455,.805,.202,.251)
            screen('eng' if side<0 else 'nav',side*.161,.805,.202,.251)
            keys(a,side*.31,.807,-.58,1,9,.02,.025)
            keys(a,side*.466,.566,-.581,9,3,.026,.022)
            for x in (.596,.632):
                for y in (.693,.793,.898):
                    dial(a,x*side,y,-.586,.012)
            for x in ((.237,.298,.358) if side<0 else (.274,.321,.368)):
                dial(a,x*side,.589,-.586,.017)
        screen('standby',0,.872,.065,.059)
        for y in (.786,.714):
            a.pin('ink',0,y,-.586,.031,.012)
            ring(a,'grey',(0,y,-.572),.031,.027,2)
            a.box('ivory',(0,y+.01,-.571),(.002,.02,.002))
    elif k=='hondajet':
        for side in SIDES:
            screen('pfd',side*.367,.759,.326,.214)
            for y in (.699,.791):
                dial(a,.568*side,y,-.585,.018)
            keys(a,.36*side,.593,-.582,8,1,.032)
            a.box('red',(.098*side,.954,-.545),(.043,.043,.018))
        screen('nav',0,.759,.326,.214)
        screen('standby',-.191,.924,.06,.058,-.538)
        for side in SIDES:
            # Twin red pushbuttons in deep bezels with adjacent status tiles.
            x=side*.098
            trim(a,'bezel',(x,.954,-.531),(.049,.047,.014))
            trim(a,'red',(x,.954,-.521),(.034,.032,.009))
            for d in (-1,0,1):
                a.box('ivory',(x,.954+d*.005,-.516),(.018,.0015,.002))
            for j in range(3):
                a.box('bezel',(side*(.029+j*.017),.964,-.521),(.014,.011,.009))
    elif k=='pc24':
        screen('standby',-.638,.804,.074,.067)
        screen('nav',0,.832,.301,.203)
        for side in SIDES:
            screen('pfd',side*.405,.783,.299,.224)
            for x in (.202,.576):
                keys(a,x*side,.784,-.581,1,8,.019,.022)
            keys(a,.415*side,.962,-.544,9,2,.023,.016)
            trim(a,'jetMilk',(.414*side,.592,-.578),(.442,.091,.023))
            dial(a,.28*side,.59,-.559,.018)
            a.pin('ink',side*.657,.654,-.583,.029,.016)
            ring(a,'jetIce',(side*.657,.654,-.565),.032,.026,2)
            for j in (-1,0,1):
                a.box('alloy',(side*.657,.654+j*.011,-.564),(.042,.003,.008))
            for i in range(6):
                u=side*(.373+i*.042)
                trim(a,'jetIron',(u,.589,-.563),(.029,.049,.011))
                a.pin('bezel',u,.593,-.556,.01,.009)
                a.box('fog',(u,.575,-.556),(.015,.003,.002))
    elif k=='f10x':
        screen('nav',0,.868,.349,.252)
        screen('standby',-.229,.957,.072,.07)
        for side in SIDES:
            screen('pfd',side*.473,.868,.349,.252)
            screen('keys' if side<0 else 'sys',side*.785,.868,.187,.252)
            keys(a,.907*side,.74,-.582,2,1)
    elif k=='acj220':
        for side in SIDES:
            screen('pfd',side*.747,.86,.386,.305)
            screen('nav' if side<0 else 'eng',side*.297,.86,.386,.305)
            a.pin('ink',side*.995,.974,-.584,.033,.013)
            keys(a,.982*side,.721,-.582,2,3)
            a.box('fog',(.59*side,.297,-.714),(.136,.589,.142))
            a.pin('ink',.59*side,.479,-.642,.052,.017)
            ring(a,'jetIron',(.59*side,.479,-.624),.059,.047,2)
            for i in range(-2,3):
                a.box('alloy',(.59*side,.479+i*.016,-.621),(.079-.006*i*i,.005,.011))
            for j in range(5):
                a.box('suede',(.59*side,.331+j*.017,-.641),(.092,.009,.009))
        screen('standby',0,.954,.079,.089)
    else:
        for side in SIDES:
            screen('pfd' if side<0 else 'nav',side*.208,.641,.374,.225)
            x=side*.479
            a.pin('bezel',x,.618,-.585,.042,.011)
            ring(a,'grey',(x,.618,-.573),.044,.039,2)
            for u in SIDES:
                a.box('suede',(x,.618+u*.013,-.572),(.064,.006,.007))
            # Tapered bright ring and thumb-operated centre vent vane.
            ring(a,'chrome',(x,.618,-.57),.04,.037,2)
            a.pin('jetIron',x,.618,-.574,.013,.018)
            a.box('alloy',(x,.618,-.554),(.036,.008,.006))
            for j in range(4):
                a.box('jetIron',(x,.548-.018*j,-.585),(.054,.008,.008))
        for x,kind in zip((-.189,0,.189),('touch','keys','touch')):
            screen(kind,x,.445,.149,.093,-.546)
        for side in SIDES:
            for j in range(3):
                dial(a,side*.311,.407+.04*j,-.586,.012)
    # Guidance panel. Honda and Pilatus have a raised central brow.
    if k!='visionjet':
        width={'citation':.739,'hondajet':.276,'pc24':.367,'f10x':.448,'acj220':1.32}[k]
        y=top-(.016 if k in ('pc24','f10x') else .061)
        trim(a,'jetIron',(0,y,-.556),(width,.088,.062),.02)
        for side in SIDES:
            for i in range(3 if width>.65 else 2):
                x=side*width*(.097+.131*i if width>.65 else .148+.215*i)
                dial(a,x,y-.006,-.523,.012)
                a.box('green',(x,y+.026,-.522),(.017,.003,.004))
            if k=='acj220':
                screen('keys',side*.45,y,.126,.074,-.501)
                keys(a,side*.589,y,-.517,4,2)
            elif k=='citation':
                keys(a,side*.32,y,-.517,3,3,.019,.018)
    if k in GEAR_STATIONS:
        gear_handle(o,k,a)
    # Wheel-shaped handles on the ACE and SF50 lower panel.
    if k in ('pc24','visionjet'):
        x,y=(-.188,.584) if k=='pc24' else (.401,.451)
        trim(a,'bezel',(x,y,-.571),(.048,.095,.022),.012)
        arm=Parts()
        arm.line('alloy',.007,(x,y,-.553),(x,y-.025,-.502))
        arm.pin('rubber',x-.014,y-.025,-.501,.018,.028,0)
        arm.pin('jetMilk',x-.015,y-.025,-.501,.011,.03,0)
        o.joint(arm,s.deck+' landing gear','gear',(x,y,-.556),X,-.898)
    # Two independent display and illumination demo switches, inset at the pilot end.
    x0,y0={'citation':(-.638,.588),'hondajet':(-.543,.586),'pc24':(-.684,.555),
           'f10x':(-.941,.844),'acj220':(-.996,.835),'visionjet':(-.431,.463)}[k]
    for j,ch in enumerate(('display','light')):
        x=x0+.034*j
        a.pin('bezel',x,y0,-.587,.016,.01)
        b=Parts()
        b.rod('chrome',(x,y0,-.573),(x,y0+.009,-.548),.004)
        trim(b,'jetIce' if j else 'amber',(x,y0+.009,-.545),(.016,.012,.012))
        o.joint(b,'Instrument '+ch,ch,(x,y0,-.575),X,.68)
    o.save(a,'Flight instruments '+s.deck)


def pedals(o,k,s,a,side):
    span,base,reach,wide,bars={
        'citation':(.103,.074,-.749,.10,4),'hondajet':(.09,.069,-.793,.083,5),
        'pc24':(.109,.09,-.812,.103,3),'f10x':(.129,.068,-.837,.128,5),
        'acj220':(.144,.102,-.873,.107,6),'visionjet':(.087,.053,-.738,.079,2)
    }[k]
    # A small offset inboard of each A220 kick panel clears the centre vent.
    center=side*s.seat
    for foot in SIDES:
        x=center+foot*span
        b=Parts()
        y=base+.113
        z=reach+.089
        a.box('alloy',(x,base-.041,reach),(.056,.04,.103))
        b.pin('chrome',x-.03,base,reach,.016,.06,0)
        b.line('alloy',.013,(x,base,reach),(x,base+.073,reach+.013),(x,y,z-.012))
        if k=='pc24':
            # Six through apertures in the two columns visible in ACE photos.
            for d in SIDES:
                trim(b,'jetIron',(x+d*.046,y,z),(.012,.131,.023),.005)
                b.rod('alloy',(x,y-.056,z-.015),(x+d*.042,y+.046,z-.015),.006)
            trim(b,'jetIron',(x,y,z),(.011,.131,.024),.004)
            for j in range(4):
                trim(b,'jetIron',(x,y+.057-j*.037,z),(.088,.018,.023),.006)
                b.box('grey',(x,y+.061-j*.037,z+.012),(.08,.003,.003))
        elif k=='acj220':
            # A220: four narrow vertical webs over the lower cross tube.
            for j in range(4):
                trim(b,'alloy',(x+(j-1.5)*.031,y+.007,z),(.014,.104,.021),.005)
            for v in (-.044,.056):
                trim(b,'grey',(x,y+v,z),(.112,.024,.026),.006)
            for d in SIDES:
                b.pin('charcoal',x+d*.05,y-.035,z,.019,d*.014,0)
        elif k=='citation':
            trim(b,'jetIron',(x,y,z),(wide,.127,.017),.011)
            for j in range(7):
                trim(b,'suede',(x+(j-3)*.013,y+.006,z+.011),(.007,.093,.008),.003)
            for u in SIDES:
                b.pin('chrome',x+u*.037,y-.046,z+.008,.005,.005)
            b.pin('rubber',x-.051,y+.059,z+.008,.011,.102,0)
        else:
            trim(b,'alloy',(x,y,z),(wide,.131,.019),.02)
            if k=='f10x':
                for j in SIDES:
                    b.box('jetIron',(x+j*.037,y,z+.012),(.012,.128,.012))
            for j in range(bars):
                b.box('rubber',(x,y+.047-j*.089/(bars-1),z+.013),(wide*.84,.011,.01))
        b.pin('rubber',x-wide/2,y-.057,z+.023,.012,wide,0)
        o.joint(b,('Left' if side<0 else 'Right')+' pedal '+str(foot),'rudder',
                (x,base,reach),X,-foot*radians(11+bars))


def wheel(o,k,s,a,side):
    x=side*s.seat
    y,z,span,travel,roll={
        'citation':(.666,-.22,.139,.048,62),'hondajet':(.623,-.203,.126,.044,55),
        'pc24':(.655,-.222,.147,.052,59)
    }[k]
    b=Parts()
    # Sleeve has a genuinely open bore, and enough engagement at both stops.
    if k!='pc24':
        a.line('jetIron',.034,(x,.065,-.523),(x,.43,-.499),(x,y,-.483))
        a.pad('charcoal',(x,y,-.485),(.079,.083,.083),.031)
    else:
        a.pin('charcoal',x,y,-.557,.036,.11)
    for rad in (.022,.031):
        loops=[[(x+rad*cos(t),y+rad*sin(t),u) for t in np.arange(20)*tau/20]
               for u in (-.44,-.311)]
        strip(a,'jetIron',*loops,lambda p:(1 if rad>.025 else -1)*np.array([p[0]-x,p[1]-y,0]),True)
    a.pin('alloy',x,y,-.45,.03,.01)
    ring(a,'chrome',(x,y,-.311),.0312,.0218,2)
    b.pin('chrome',x,y,-.372,.016,z+.372)
    for d in SIDES:
        def p(dx,dy,dz=0):
            return (x+d*dx,y+dy,z+dz)
        if k=='citation':
            b.line('charcoal',.021,p(0,0),p(.083,.002),p(span,.019),p(span-.006,.102,.009))
            trim(b,'bezel',p(span,.078,.012),(.042,.097,.052),.017)
            trim(b,'jetIron',p(.122,.126,.011),(.07,.042,.049),.015)
            b.pin('red',*p(.125,.13,.035),.008,.006)
        elif k=='hondajet':
            b.line('charcoal',.019,p(.03,0),p(.111,-.016),p(span,.016),p(.097,.106,.023))
            b.line('alloy',.005,p(.016,.002,.019),p(.11,-.013,.019),p(.124,.023,.021))
            b.rod('rubber',p(.122,.027),p(.099,.094,.022),.023)
            trim(b,'jetIron',p(.101,.103,.023),(.054,.044,.047),.016)
            b.pin('red' if d==side else 'grey',*p(.107,.106,.046),.007,.006)
        else:
            b.line('jetMilk',.021,p(.011,-.016),p(.061,.043),p(.116,.044))
            b.line('bezel',.02,p(.087,.05),p(.113,.069),p(span,-.045,.018))
            b.rod('jetIron',p(.113,.067),p(span,-.036,.017),.025)
            trim(b,'charcoal',p(.11,.068,.009),(.046,.056,.044),.016)
            b.pin('alloy',*p(.108,.078,.031),.011,.008)
            b.pin('red',*p(.075,.041,.022),.008,.009)
    if k=='pc24':
        b.loft('jetPearl',[[(x+d*width,u,z+t*.027) for d,t in ((1,1),(1,-1),(-1,-1),(-1,1))]
                           for u,width in ((y-.052,.021),(y+.029,.049),(y+.061,.041))])
        trim(b,'jetIron',(x,y+.013,z+.029),(.034,.073,.007),.008)
    elif k=='hondajet':
        b.pad('jetIron',(x,y+.035,z),(.088,.126,.051),.032)
        b.pin('chrome',x,y+.043,z+.026,.021,.004)
        b.pin('jetIron',x,y+.043,z+.03,.016,.003)
    else:
        b.pad('charcoal',(x,y,z),(.148,.074,.073),.016)
        trim(b,'suede',(x,y,z+.039),(.123,.061,.007))
        for d in SIDES:
            b.pin('chrome',x+d*.048,y,z+.043,.004,.004)
    o.joint(b,s.deck+' wheel '+str(side),'ailerons',(x,y,z),Z,-radians(roll),(0,0,travel))


def sidestick(o,k,s,a,side):
    out,y,z,rise,roll,pitch={
        'visionjet':(.637,.452,-.237,.136,13,12),
        'acj220':(1.089,.588,-.214,.189,17,15),
        'f10x':(.995,.593,-.139,.161,14,13)
    }[k]
    x=side*out
    b=Parts()
    for j in range(3):
        trim(a,'jetIron' if k!='visionjet' else 'jetMalt',(x,y-.023+j*.008,z),
             (.14-.018*j,.01,.175-.022*j),.038,1,5)
    if k=='visionjet':
        b.line('jetMilk',.018,(x,y+.022,z),(x,y+.061,z-.012),(x-side*.021,y+rise,z-.049))
        b.rod('jetMalt',(x,y+.043,z-.007),(x-side*.018,y+rise,z-.045),.021)
        tip=(x-side*.022,y+rise,z-.048)
    elif k=='acj220':
        b.rod('charcoal',(x,y+.022,z),(x,y+rise,z-.019),.018)
        b.pad('bezel',(x,y+.113,z-.011),(.048,.123,.057),.022,1)
        tip=(x-side*.009,y+rise,z-.024)
        b.box('grey',(x,y+.145,z-.047),(.014,.03,.019))
    else:
        b.line('jetIron',.023,(x,y+.024,z),(x,y+.102,z+.009),(x-side*.014,y+rise,z-.003))
        trim(b,'charcoal',(x,y+.047,z),(.072,.032,.083),.025,1)
        tip=(x-side*.016,y+rise,z)
        for i in range(3):
            b.pin('rubber',x,y+.076+i*.018,z+.006,.025,.006,1)
    b.pad('charcoal',tip,(.063,.06,.067),.022)
    for d in SIDES:
        b.pin('red' if d==side else 'grey',tip[0]+d*.014,tip[1]+.005,tip[2]+.034,.008,.006)
    o.joint(b,s.deck+' stick '+str(side),'ailerons',(x,y,z),Z,-radians(roll))
    o.rig[-1]['pitch']=radians(pitch)


def quadrant(o,k,s):
    a=Parts()
    half,y,z,h,travel,fx={
        'citation':(.149,.463,-.118,.118,43,.113),
        'hondajet':(.119,.385,-.094,.102,34,.093),
        'pc24':(.153,.453,-.061,.112,42,.107),
        'f10x':(.217,.496,-.079,.132,36,.116),
        'acj220':(.245,.525,-.194,.144,48,.085),
        'visionjet':(.086,.316,-.055,.083,39,.05)
    }[k]
    trim(a,'jetSaddle' if k=='visionjet' else 'jetIron',(0,y/2,-.107),(half*2,y,1.014),.058,0)
    trim(a,'charcoal' if k in ('f10x','visionjet','hondajet') else 'suede',
         (0,y-.003,-.054),(half*1.94,.011,.872),.026,1)
    if k=='citation':
        for side in SIDES:
            o.display(a,'keys',side*.078,.597,-.447,.121,.074)
            keys(a,side*.077,.502,-.448,6,5,.019,.014)
            for x in (.058,.102):
                a.pin('bezel',side*x,y,-.309,.013,.023,1)
        trim(a,'suede',(0,.551,-.519),(.323,.203,.087),.026)
        # Exposed upper half of the pitch trim wheel on the pilot's side.
        a.loft('charcoal',[[(x,y+.071*cos(t),-.108+.071*sin(t))
                             for t in np.linspace(-pi/2,pi/2,24)] for x in (-.098,-.082)])
        for t in np.linspace(-1,1,9):
            a.box('grey',(-.09,y+.073*cos(t),-.108+.073*sin(t)),(.019,.004,.004))
    elif k=='hondajet':
        trim(a,'jetIron',(0,.49,-.53),(.26,.21,.094),.042)
        for side in SIDES:
            o.display(a,'touch',side*.06,.507,-.451,.085,.132)
            a.box('red',(side*.075,.408,-.45),(.049,.019,.013))
        keys(a,0,y+.01,.156,6,5,.026,.025,True)
        for x in (-.073,-.028,.028,.073):
            a.pin('alloy',x,y+.003,.263,.016,.02,1)
    elif k in ('pc24','acj220','f10x'):
        u,b,v={'pc24':(.299,.21,.593),'acj220':(.391,.27,.492),'f10x':(.359,.232,.605)}[k]
        trim(a,'charcoal',(0,v,-.539),(u+.043,b+.046,.133),.028)
        o.display(a,'eng' if k!='acj220' else 'sys',0,v,-.445,u,b)
        if k=='pc24':
            trim(a,'suede',(0,.4,-.392),(.289,.176,.103),.027)
            o.display(a,'touch',0,.4,-.314,.144,.125)
            for d in SIDES:
                dial(a,d*.11,.441,-.338)
            for i in range(7):
                a.pin('bezel',(i-3)*.036,y+.005,-.253,.012,.017,1)
        else:
            for side in SIDES:
                u=side*(.17 if k=='acj220' else .15)
                if k=='f10x':
                    trim(a,'ink',(u,y+.006,-.289),(.118,.012,.204),.013,1)
                    keys(a,u,y+.014,-.29,5,7,.018,.024,True,'ash')
                else:
                    keys(a,u,y+.008,-.245,6,7,.021,.019,True)
                a.pad('charcoal',(u,y+.034,.013),(.095,.064,.139),.033,1)
                a.pin('alloy',u,y+.068,-.012,.024,.008,1)
                for t in SIDES:
                    a.box('bezel',(u+t*.033,y+.065,.021),(.017,.009,.052))
    else:
        trim(a,'jetIron',(0,.344,-.494),(.184,.123,.169),.025)
        keys(a,0,.333,-.401,5,2,.025,.024)
        trim(a,'jetMalt',(0,y+.027,.244),(.166,.058,.278),.047,1)
    # Lever travel is measured from aft idle. A common shaft moves each pair.
    b=Parts()
    if k=='f10x':
        trim(a,'ink',(0,y+.005,z-.026),(.081,.01,.312),.021,1)
        b.pad('jetIron',(0,y+.084,z),(.062,.078,.062),.022,1)
        b.pad('jetIce',(0,y+h,z),(.144,.057,.09),.024,1)
        for side in SIDES:
            b.box('bezel',(.054*side,y+h-.011,z+.042),(.025,.026,.016))
    elif k=='visionjet':
        trim(a,'ink',(0,y+.005,z),(.03,.009,.184),.009,1)
        b.rod('jetIron',(0,y+.021,z),(0,y+h,z+.012),.011)
        b.pad('jetMilk',(0,y+h,z+.011),(.081,.047,.062),.019,1)
        b.pin('charcoal',-.042,y+h,z+.012,.012,-.007,0)
    else:
        for side in SIDES:
            x=side*{'pc24':.019,'citation':.026,'hondajet':.021,'acj220':.029}[k]
            trim(a,'ink',(x,y+.005,z-.024),(.022,.011,.224),.009,1)
            b.box('alloy',(x,y+.023+(h-.023)/2,z),(.012,h-.023,.032))
            if k=='pc24':
                b.pin('alloy',side*.003,y+h,z,.031,side*.052,0)
                b.pin('jetMilk',side*.005,y+h,z,.029,side*.043,0)
            elif k=='hondajet':
                trim(b,'charcoal',(side*.032,y+h,z),(.059,.038,.068),.014,0)
                b.box('fog',(side*.032,y+h+.019,z),(.042,.003,.005))
            else:
                b.pad('bone' if k=='acj220' else 'charcoal',(x,y+h,z),(.049,.052,.068),.019,0)
                b.rod('jetIron',(x,y+h-.022,z),(x,y+h+.016,z-.04),.009)
                b.pin('charcoal',side*.003,y+h+.016,z-.04,.011,.048*side,0)
                if k=='citation':
                    b.pin('alloy',side*.052,y+h,z+.007,.009,.006*side,0)
    o.joint(b,s.deck+' thrust','power',(0,y,z-.012),X,-radians(travel))
    # The 10X rocker is on the moving throttle. Indicate DFCS flap state on
    # the central panel rather than fitting a conventional gate to this console.
    if k=='f10x':
        trim(a,'jetIron',(-.231,.801,-.578),(.046,.104,.014))
        b=Parts()
        b.box('cyan',(-.231,.839,-.551),(.031,.008,.005))
        o.joint(b,'DFCS flap indication','flaps',(-.231,.839,-.551),X,0,(0,-.074,0))
    elif k=='visionjet':
        trim(a,'ink',(fx,y+.004,-.205),(.041,.009,.08),.008,1)
        b=Parts()
        trim(b,'jetMilk',(fx,y+.023,-.218),(.032,.017,.021),.006,0)
        o.joint(b,'SF50 flap selector','flaps',(fx,y,-.212),X,.63,(0,0,.015))
    else:
        for side in SIDES:
            if k=='citation' and side<0:
                # Retract/extend switch sits on the XLS+ throttle grip.
                continue
            x=fx*side
            u={'acj220':.189,'citation':-.108,'pc24':-.095,'hondajet':-.153}[k]
            b=Parts()
            if side<0 and k=='hondajet':
                a.pin('ink',x,y+.003,u,.014,.01,1)
                b.pin('chrome',x,y+.018,u,.004,.025,1)
                b.pin('jetMilk',x,y+.043,u,.007,.013,1)
                o.joint(b,'Tailcone switch','spoilers',(x,y+.014,u),X,-.49)
                continue
            length={'acj220':.099,'citation':.085,'pc24':.092,'hondajet':.059}[k]
            trim(a,'ink',(x,y+.005,u),(.018,.01,.147),.007,1)
            for i in range(4 if k!='hondajet' else 3):
                a.box('shell',(x+.016*side,y+.008,u-.061+i*.039),(.01,.004,.004))
            b.box('alloy',(x,y+length*.69,u),(.01,length*.60,.016))
            if side<0:
                b.pin('bezel',x-.016,y+length,u,.017,.032,0)
            else:
                trim(b,'jetMilk' if k!='pc24' else 'jetIron',(x,y+length,u),(.032,.025,.05),.009,0)
            ch='flaps' if side>0 else 'spoilers'
            o.joint(b,s.deck+' '+ch,ch,(x,y,u),X,radians(32 if side>0 else 39))
    if k not in ('visionjet','hondajet'):
        for side in SIDES:
            keys(a,side*half*.64,y+.011,.295,3,4,.024,.025,True)
    o.save(a,'Pedestal '+s.deck)
    a=Parts()
    for side in SIDES:
        pedals(o,k,s,a,side)
        if k in ('citation','pc24','hondajet'):
            wheel(o,k,s,a,side)
        else:
            sidestick(o,k,s,a,side)
    o.save(a,'Control sockets and footwell')


def aperture(a,s,side,z,pitch,bottom,top,shape,position):
    """Stitch rounded window returns to rectangular bays without a backing pane."""
    width,height,radius,middle=shape
    outer=[]
    # A complete edge of each adjoining panel lies on the same four straight
    # boundaries. Along each corner, fan to subdivisions of the adjacent rim.
    n=7
    for p,q in [(1,1),(-1,1),(-1,-1),(1,-1)]:
        for j in range(n):
            u=2*j/(n-1)-1
            h=top if q==1 else bottom
            dz=p*pitch*.5
            if u*p*q<0:
                h+=(middle-h)*abs(u)*.905
            else:
                dz*=1-.905*abs(u)
            outer.append((position(h),h,z+dz))
    last=outer
    for mat,gain,depth in [(s.lining,.037,0),('jetMilk',.018,-.008),
                           ('jetPearl',.004,-.004),('edge',0,.028),('jetIron',.002,.039)]:
        row=[(position(middle+y)+depth*side,middle+y,z+u)
             for u,y in arc(width+2*gain,height+2*gain,radius+gain,n)]
        strip(a,mat,last,row,lambda p:(-side,2*(middle-p[1]),2*(z-p[2])),True)
        last=row


def boarding(o,k,s,a):
    w=s.beam/2
    h=s.height
    # Independent short vestibule, attached to the pilot and saloon sections.
    z0=.769
    span=min(s.door,s.bay-z0-.024)
    z1=z0+span
    z=(z0+z1)/2
    high=h-.108
    trim(a,s.lining,(0,h-.016,(s.bay+.69)/2),(2*w,.032,s.bay-.69),.012,1)
    trim(a,s.lining,(w,h*.5,(s.bay+.69)/2),(.034,h,s.bay-.69),.015,0)
    if w>s.half+.015:
        for side in SIDES:
            a.box(s.ledge,(side*(w+s.half-.015)/2,h*.5,.683),
                  (w-s.half+.016,h,.023))
    if h>1.843:
        a.box(s.ledge,(0,(h+1.84)*.5,.683),(2*w,h-1.84,.028))
    a.box(s.lining,(-w,h*.5,.71),(.035,h,.04))
    a.box(s.lining,(-w,h*.5,(s.bay+z1)/2),(.035,h,s.bay-z1))
    a.box(s.lining,(-w,high+.054,z),(.044,.108,span))
    for u in (z0-.009,z1+.009):
        a.box('alloy',(-w+.028,high/2,u),(.033,high,.016))
    if k=='acj220':
        b=Parts()
        aperture(b,s,-1,z,span-.085,.048,high-.035,(.237,.308,.116,1.413),lambda y:-w+.033)
        trim(b,'alloy',(-w+.047,1.038,z),(.019,.194,.403),.037,0)
        b.rod('ink',(-w+.086,1.05,z-.153),(-w+.086,1.05,z+.15),.021)
        for t in SIDES:
            b.pin('alloy',-w+.04,1.05,z+t*.14,.028,.058,0)
        trim(b,'shell',(-w+.093,.35,z),(.143,.56,span*.7),.043,0)
        trim(b,'red',(-w+.168,.529,z),(.011,.036,.21),.013,0)
        o.joint(b,'Cabin forward plug','cabin_doors',(-w,1,z),Y,0,(-.762,0,-.419))
        return
    if k=='visionjet':
        b=Parts()
        aperture(b,s,-1,z,span-.025,.535,high-.036,(.438,.324,.109,.794),lambda y:-w+.021)
        trim(b,'jetMalt',(-w+.045,.597,z),(.042,.06,.405),.021,0)
        o.joint(b,'Cabin gull wing','cabin_doors',(-w+.022,high-.017,z),Z,-radians(93))
        high=.521
    b=Parts()
    n={'f10x':6,'citation':4,'hondajet':4,'pc24':5,'visionjet':2}[k]
    trim(b,s.lining,(-w+.014,(high+.044)/2,z),(.046,high-.104,span-.023),.044,0,6)
    for d in SIDES:
        u=z+d*(span*.5-.063)
        trim(b,'jetIron',(-w+.051,high*.49,u),(.064,high-.168,.042),.015,0)
        if k in ('pc24','f10x'):
            b.line('chrome',.011,(-w+.059,.198,u),(-w+.133,.242,u),
                   (-w+.133,high-.233,u),(-w+.059,high-.193,u))
    for j in range(n):
        u=.096+(high-.177)*(j+.38)/n
        trim(b,'alloy',(-w+.061,u,z),(.055,min(.147,(high-.18)/n*.79),span-.139),.012,0)
        trim(b,'rubber',(-w+.091,u,z),(.009,min(.121,(high-.18)/n*.71),span-.172),.015,0)
        b.box('chrome',(-w+.099,u-.031,z),(.008,.009,span-.185))
    angle={'citation':119,'hondajet':131,'f10x':137,'pc24':139,'visionjet':148}[k]
    o.joint(b,'Cabin stair '+s.deck,'cabin_doors',(-w+.019,.017,z),Z,radians(angle))


def liner(o,k,s):
    a=Parts()
    h,w=s.height,s.beam/2
    end=s.bay+s.pitch*s.count
    a.box(s.floor,(0,-.022,(end+.69)/2),(w*1.926,.044,end-.69))
    boarding(o,k,s,a)
    width,height,r,y=s.opening
    low=y-height*.5-.073
    high=y+height*.5+.068
    tuck=.055 if k!='acj220' else .028
    # A flat reveal belt, circular shoulders and a shallow floor fillet.
    for side in SIDES:
        def x(v):
            return side*(w-tuck*(v-low)/(high-low))
        path=[(side*w*.805,0),(side*w*.862,.041),(side*w*.957,low*.424),
              (side*(w-.009),low*.707),(x(low),low)]
        roof=[(x(high),high)]
        for t in np.linspace(.08,pi/2,15):
            roof.append((x(high)*(.427+.573*cos(t)),high+(h-high)*sin(t)))
        roof.append((0,h))
        for section in (path,roof):
            strip(a,s.lining,[(u,v,s.bay) for u,v in section],[(u,v,end) for u,v in section],
                  lambda p:(-side,h/2-p[1],0))
        for j in range(s.count):
            z=s.bay+(j+.5)*s.pitch
            aperture(a,s,side,z,s.pitch,low,high,s.opening,x)
            if k=='hondajet' and j:
                trim(a,'lamp',(side*(w-.049),y,z-.5*s.pitch),(.018,.23,.033),.015,0)
            if k in ('pc24','hondajet','citation','visionjet'):
                xpos=side*w*(.324 if k=='pc24' else .285)
                for offset,mat in [(-.063,'jetIron'),(.037,'chrome')]:
                    a.pin(mat,xpos,h-.026,z+offset,.035,-.014,1)
                    a.pin('bezel' if offset<0 else 'lamp',xpos,h-.041,z+offset,.023,-.005,1)
        mid=(s.bay+end)/2
        length=end-s.bay
        shade='jetLilac' if k=='acj220' else 'cream'
        if k in ('pc24','hondajet','visionjet'):
            trim(a,'jetIron' if k=='visionjet' else 'jetMilk',
                 (side*w*.29,h-.014,mid),(w*.224,.035,length),.035,1)
        lines=(.21,.414,.603) if k=='acj220' else ((.405,.178) if k=='pc24' else (.398,))
        for factor in lines:
            v=h-.014 if factor<.43 else h-.045
            a.box(shade,(side*w*factor,v,mid),(.018,.015,length-.033))
        if k=='visionjet':
            trim(a,'jetSaddle',(side*(w-.088),.416,mid),(.123,.114,length),.043,0)
        else:
            v=low-.025
            thick=.096 if k in ('pc24','acj220') else .056
            trim(a,s.ledge,(side*(w-.097),v,mid),(.198,thick,length),.029,1)
            a.box('champagne',(side*(w-.195),v-.015,mid),(.007,.009,length-.043))
            trim(a,'jetMilk' if k!='citation' else 'jetMalt',(side*(w-.118),v*.59,mid),
                 (.092,v*.647,length-.021),.052,0)
            for j in range(s.count):
                z=s.bay+s.pitch*(j+.239)
                if k=='f10x' and j in (0,3):
                    a.pin('jetIron',side*(w-.109),v+.015,z,.016,.159,1)
                    a.pin('champagne',side*(w-.109),v+.172,z,.054,.043,1)
                else:
                    a.pin('ink',side*(w-.108),v+thick*.5,z,.039,.002,1)
                    ring(a,'chrome',(side*(w-.108),v+thick*.5+.003,z),.043,.036)
                if j%2==0:
                    trim(a,'jetIron',(side*(w-.11),v+thick*.5+.003,z+.157),(.061,.007,.116),.011,1)
                    for u in (-.03,0,.03):
                        a.box('fog',(side*(w-.11),v+thick*.5+.007,z+.157+u),(.035,.002,.005))
        if k=='citation':
            trim(a,'jetWool',(side*.422,.052,mid),(.571,.105,length),.02,1)
            for dx in (-.179,.179):
                a.box('alloy',(side*.422+dx,.106,mid),(.012,.009,length))
        if k=='pc24':
            for dx in (.204,.54):
                a.box('alloy',(side*dx,.004,mid),(.013,.008,length))
    a.pad(s.ledge,(0,h*.489,end+.017),(2*w-.061,h*.976,.047),min(.382,w*.363))
    if k=='visionjet':
        trim(a,'jetIron',(0,h-.021,(end+s.bay)/2),(.222,.053,end-s.bay),.042,1)
        trim(a,'suede',(0,.744,end-.013),(1.02,.517,.063),.152)
    else:
        trim(a,'jetMilk' if k=='hondajet' else s.ledge,(0,h*.461,end-.016),(.601,h*.905,.035),.046)
        a.box('champagne',(0,h*.46,end-.036),(.007,.91*h,.004))
        trim(a,'chrome',(.165,h*.497,end-.052),(.135,.019,.021))
    # Curved partitions with an open centre aisle. The little SF50 has none.
    if k!='visionjet':
        for side in SIDES:
            v=max(.205,(s.half-.226)/2)
            a.pad(s.ledge,(side*(v+.226),min(h,1.843)*.491,.667),
                  (2*v,min(h,1.843)*.983,.043),.087)
            a.box('champagne',(side*.235,min(h,1.84)*.473,.694),(.012,1.54 if h>1.6 else 1.29,.008))
    o.save(a,'Cabin liner and ports')
    return end


def seat(a,k,x,z,back,width,base,total,hide,insert,crew=False):
    """Build locally looking towards -Z. Rotate the whole assembly for club seating."""
    p=Parts()
    w=width
    d=.402 if crew else (.428 if k=='visionjet' else .492)
    h=total-base
    rear=d*.5-.016
    dark='jetIron' if crew else 'ebony'
    pedestal=.104 if k=='citation' and not crew else .015
    trim(p,dark,(0,pedestal+(base-pedestal-.119)/2,.014),
         (w*.75,base-pedestal-.119,d*.753),.055,1)
    if k in ('f10x','acj220') and not crew:
        p.pin('alloy',0,.036,0,w*.357,.043,1)
        trim(p,'jetIron',(0,.088,0),(w*.85,.078,d*.952),.111,1)
    if k=='pc24' and not crew:
        p.pad(hide,(0,base-.191,-.184),(w*.84,.197,.108),.036)
        p.box('alloy',(0,base-.107,-.24),(.348,.011,.005))
    p.pad(hide,(0,base-.073,0),(w,.143,d),.065,1,.027)
    p.pad(insert,(0,base-.016,-.026),(w*.782,.062,d*.872),.048,1,.016)
    # Scalloped bolsters. Different widths through the hip, lumbar and shoulders.
    profile={
        'citation':(.855,1,.923,.783,.683),'hondajet':(.895,.96,.99,.763,.674),
        'pc24':(.916,.982,1,.803,.641),'visionjet':(1,.888,.996,.717,.514),
        'acj220':(.969,.996,1,.96,.949),'f10x':(.861,.94,1,.915,.82)
    }[k]
    rows=[]
    for t,g in zip((-.077,.151,.49,.684,.732),profile):
        rows.append([(u,base+t*h,rear+t*.082+v) for u,v in arc(w*g,.121,.052,5)])
    p.loft(hide,rows)
    if crew:
        p.pad(insert,(0,base+.35*h,rear-.039),(w*.765,h*.713,.094),.067,2,.024)
        for sign in SIDES:
            shoulder_webbing(p,'jetWeb',[(sign*w*.284,base+.54*h,rear+.132),
                (sign*w*.285,base+.741*h,rear+.124),(sign*w*.285,base+.757*h,rear-.043),
                (sign*w*.258,base+.512*h,rear-.101),(sign*.063,base+.082,.044),
                (sign*.031,base+.043,-.029)],.037,.006)
    elif k=='citation':
        p.pad(insert,(0,base+.203*h,rear-.048),(w*.759,h*.367,.136),.082,2,.028)
        p.pad(hide,(0,base+.548*h,rear-.026),(w*.633,h*.322,.119),.064,2,.024)
        for sign in SIDES:
            p.pad(hide,(sign*w*.382,base+.36*h,rear-.024),(.098,h*.558,.151),.046,2,.024)
    elif k in ('pc24','hondajet'):
        p.pad(insert,(0,base+.358*h,rear-.023),(w*.69,h*.661,.113),.051,2,.019)
        if k=='pc24':
            for sign in SIDES:
                for j in range(-2,3):
                    u=j*.059
                    p.rod('jetIce',(u-.077*sign,base+.134*h,rear-.081),
                          (u+.077*sign,base+.56*h,rear-.081),.00175,6)
                p.line('jetStone',.0026,(sign*.06,base+.717*h,rear-.089),
                       (sign*.111,base+.618*h,rear-.085),(sign*.157,base+.592*h,rear-.074))
        else:
            for i in range(-2,3):
                p.rod('edge',(i*.052,base+.081*h,rear-.08),(i*.052,base+.624*h,rear-.08),.0026,6)
                p.rod('edge',(i*.052,base+.016,-.16),(i*.052,base+.016,.11),.0024,6)
    elif k=='visionjet':
        p.pad(insert,(0,base+.357*h,rear-.021),(w*.69,h*.638,.097),.064,2,.022)
        for sign in SIDES:
            p.line('jetPiping',.003,(sign*w*.27,base+.064*h,rear-.071),
                   (sign*w*.23,base+.462*h,rear-.071),(sign*w*.126,base+.607*h,rear-.071))
            p.pad(hide,(sign*w*.396,base+.247*h,rear-.041),(.061,.25,.116),.03)
        shoulder_webbing(p,'jetWeb',[(w*.293,base+.70*h,rear+.103),
            (w*.294,base+.748*h,rear+.071),(w*.26,base+.748*h,rear-.056),
            (w*.24,base+.612*h,rear-.091),(-.066,base+.055,.037)],.036,.005)
        trim(p,'jetMalt',(0,base+.322*h,rear+.114),(w*.782,h*.398,.035),.037)
        trim(p,'chrome',(0,base+.46*h,rear+.137),(.087,.021,.012))
    else:
        p.pad(insert,(0,base+.349*h,rear-.028),(w*.831,h*.692,.108),.069,2,.028)
        if k=='f10x':
            p.pad('jetOchre',(0,base+.137,.055),(w*.601,.228,.104),.071,2,.031)
        else:
            for i in range(3):
                trim(p,'jetPiping',(0,base+.129+h*i*.17,rear-.081),(w*.733,.004,.006))
    if not crew and k=='visionjet':
        for d0 in SIDES:
            arm=d0*w*.286
            p.rod('alloy',(arm,base+.124*h,rear+.079),(arm,base+.176*h,rear+.124),.008)
            p.pin('chrome',arm-.019,base+.154*h,rear+.135,.012,.038,0)
        trim(p,'jetIron',(0,base+.446*h,rear+.142),(.051,.014,.016))
        for j in (-1,1):
            p.box('jetSaddle',(0,base+(.318+j*.148)*h,rear+.133),(w*.63,.004,.004))
    if not crew and k=='pc24':
        # Two-piece calf support with exposed side pins and a lower return.
        for d0 in SIDES:
            p.pin('chrome',d0*w*.417,base-.137,-.182,.023,d0*.016,0)
            p.rod('alloy',(d0*.163,base-.143,-.218),(d0*.163,base-.32,-.206),.009)
        p.pad(insert,(0,base-.32,-.219),(.377,.079,.105),.029)
        trim(p,'jetStone',(0,base-.296,-.243),(.349,.006,.055),.002,1)
    headw=w*(.865 if k=='acj220' else .701 if k=='f10x' else .597)
    if not crew and k=='pc24':
        trim(p,'jetIron',(0,base+.828*h,rear+.048),(headw*.766,h*.244,.089),.039)
        for r in SIDES:
            p.pad(hide,(r*headw*.391,base+.825*h,rear+.017),(.067,.166,.14),.029)
    p.pad(hide,(0,base+.856*h,rear+.036),(headw,.288*h,.169),min(.056,h*.112),2,.026)
    if k in ('hondajet','visionjet','pc24'):
        p.pad(insert,(0,base+.852*h,rear-.037),(headw*.851,.215*h,.046),.036)
    for sign in SIDES:
        if not crew and k!='visionjet':
            thick=.073 if k in ('acj220','f10x') else .049
            xarm=sign*(w*.5-.005)
            yarm=.225 if k=='acj220' else .188
            armh={'pc24':.097,'hondajet':.064,'citation':.078,'f10x':.3,'acj220':.338}[k]
            p.pad(hide,(xarm,base+yarm-armh/2,-.006),(thick,armh,d*.897),.034,0,.015)
            if armh<.1:
                trim(p,'alloy',(xarm,base+.058,.112),(.034,.175,.068),.012,0)
        shoulder_webbing(p,'jetWeb',[(sign*w*.45,base-.068,.084),
                (sign*w*.435,base+.032,.08),(sign*w*.239,base+.042,.027),
                (sign*.024,base+.039,-.029)],.041,.005)
    trim(p,'chrome',(0,base+.044,-.029),(.071,.019,.053),.008,1)
    p.box('jetIron',(0,base+.055,-.029),(.044,.006,.031))
    for mat,(points,faces) in p.groups.items():
        vs,fs=a.groups[mat]
        start=len(vs)
        vs.extend((x+u*back,y,z+v*back) for u,y,v in points)
        fs.extend(tuple(start+t for t in f) for f in faces)


def bench(a,side,x,z,count,pitch,hide,accent):
    """Against a sidewall, facing the aisle. Returns visible seating positions."""
    length=count*pitch
    trim(a,'jetIron',(side*x,.197,z),(.526,.364,length),.05,1)
    trim(a,hide,(side*(x+.227),.689,z),(.156,.719,length),.068,0)
    for i in range(count):
        u=z+(i-(count-1)*.5)*pitch
        a.pad(hide,(side*(x-.052),.411,u),(.526,.135,pitch-.006),.063,1,.026)
        a.pad(hide,(side*(x+.131),.735,u),(.127,.536,pitch-.009),.082,0,.031)
        for sign in SIDES:
            a.rod('jetWeb',(side*(x+.048),.497,u+sign*pitch*.39),
                  (side*(x-.127),.491,u+sign*.017),.014)
        trim(a,'chrome',(side*(x-.126),.496,u),(.042,.014,.061),.008,1)
        if accent:
            a.pad(accent if i%2==0 else 'jetIce',(side*(x+.004),.715,u),(.134,.359,.365),.063,0,.032)
    for d in SIDES:
        a.pad(hide,(side*(x-.028),.53,z+d*length/2),(.598,.262,.093),.039)
    return count


def cabinet(a,x,z,w,d,h,wood):
    trim(a,wood,(x,h*.5,z),(w,h,d),.046,1)
    a.pad('jetMilk',(x,h+.008,z),(w+.016,.032,d+.014),.036,1)
    side=-1 if x>0 else 1
    for i in range(3):
        u=h*(.193+.28*i)
        trim(a,wood,(x+side*w*.5,u,z),(.014,h*.268,d*.893),.015,0)
        trim(a,'champagne',(x+side*(w*.5+.014),u+.076,z),(.017,.012,d*.212),.006,0)
    for v in (-.114,.114):
        a.pin('chrome',x,h+.025,z+v,.054,.005,1)
        a.pin('jetPearl',x,h+.031,z+v,.043,.066,1)
        a.pin('espresso',x,h+.097,z+v,.036,.002,1)


def salon(o,k,s,end):
    a=Parts()
    small=k=='visionjet'
    crewsize={'citation':(.419,.407,1.157),'hondajet':(.396,.384,1.113),
        'pc24':(.411,.398,1.146),'f10x':(.503,.452,1.285),
        'acj220':(.518,.464,1.319),'visionjet':(.411,.296,.976)}[k]
    for side in SIDES:
        seat(a,k,side*s.seat,.299,1,*crewsize,'jetMalt' if small else 'jetIron',
             'jetMilk' if small or k=='citation' else 'jetWool',True)
    o.save(a,'Crew seats and restraints')
    a=Parts()
    chairs=[]
    def pair(x,z,back,width,height,top,mat,inner):
        for side in SIDES:
            seat(a,k,x*side,z,back,width,height,top,mat,inner)
            chairs.append((x*side,z))
    def table(side,z,w,d,y,mat):
        x=side*(s.beam*.5-.179-w/2)
        trim(a,'ebony',(x,y-.022,z),(w,.037,d),.045,1,5)
        a.pad(mat,(x,y,z),(w,.024,d),.034,1)
        a.box('jetPiping',(x,y+.012,z),(.003,.002,d-.025))
        a.rod('chrome',(x,y-.037,z),(x+side*(w*.5+.038),y-.227,z),.013)
        if k=='f10x':
            trim(a,'ink',(x,y+.105,z+.191),(.263,.19,.012),.015)
            trim(a,'jetOcean',(x,y+.105,z+.183),(.243,.166,.006),.011)
            a.pin('chrome',x,y+.013,z-.097,.051,.081,1)
            a.pin('espresso',x,y+.094,z-.097,.042,.002,1)
    extra=0
    if k=='citation':
        extra=bench(a,1,.393,1.421,2,.507,'jetMalt',None)
        cabinet(a,-.528,1.821,.382,.49,.997,'walnut')
        pair(.374,2.481,-1,.487,.53,1.305,'jetMalt','sand')
        for z in (3.994,5.141):
            pair(.374,z,1,.487,.53,1.305,'jetMalt','sand')
        table(-1,3.24,.469,.611,.795,'walnut')
    elif k=='hondajet':
        extra=bench(a,1,.367,1.135,1,.534,'silk',None)
        for z,sign in ((2.017,-1),(3.377,1)):
            pair(.315,z,sign,.431,.413,1.129,'jetPearl','jetStone')
        for sign in SIDES:
            table(sign,2.69,.443,.535,.666,'jetIron')
        trim(a,'jetIce',(0,.658,end-.062),(.523,.748,.045),.074)
    elif k=='pc24':
        cabinet(a,.489,1.297,.421,.994,1.033,'espresso')
        pair(.359,2.303,-1,.49,.455,1.211,'jetPearl','silk')
        pair(.359,3.917,1,.49,.455,1.211,'jetPearl','silk')
        extra=bench(a,1,.414,5.467,3,.562,'jetStone','jetWool')
        seat(a,k,-.359,5.356,1,.49,.455,1.211,'jetPearl','silk')
        chairs.append((-.359,5.356))
        cabinet(a,-.449,6.144,.43,.532,.69,'jetIron')
        table(1,3.123,.443,.662,.724,'jetStone')
        trim(a,'ink',(.388,1.088,end-.037),(.529,.354,.033),.026)
        trim(a,'jetOcean',(.388,1.088,end-.055),(.488,.309,.005))
    elif k=='visionjet':
        pair(.302,1.352,1,.416,.321,1.042,'jetMalt','jetMilk')
        # G3 third row: two adult positions sharing a bench with a smaller
        # centre place. Shoulder webbing runs from the outboard upper anchors.
        trim(a,'jetIron',(0,.12,2.273),(1.009,.231,.421),.062,1)
        a.pad('jetMalt',(0,.257,2.227),(1.128,.132,.507),.072,1,.026)
        a.pad('jetMilk',(0,.619,2.442),(1.114,.722,.129),.132,2,.032)
        for x in (-.357,0,.357):
            wide=.276 if x==0 else .392
            a.pad('sand',(x,.312,2.176),(wide,.064,.391),.044,1,.014)
            a.pad('silk',(x,.619,2.385),(wide,.521,.094),.077,2,.021)
            for sign in SIDES:
                a.rod('jetSaddle',(x+sign*wide*.381,.367,2.314),
                      (x+sign*.015,.36,2.206),.016)
            trim(a,'bezel',(x,.367,2.206),(.058,.025,.044),.008,1)
            if x:
                a.pad('silk',(x*.84,.935,2.364),(.207,.152,.106),.052)
            high=x*1.283 if x else .127
            shoulder_webbing(a,'jetSaddle',[(high,.837,2.501),(high,.994,2.431),
                (high,.991,2.323),(high,.863,2.31),(x,.379,2.203)],.047,.006)
        extra=3
        trim(a,'jetIron',(0,.264,2.67),(.954,.529,.248),.067,1)
        for sign in SIDES:
            trim(a,'jetWeb',(sign*.239,.295,2.537),(.427,.359,.019),.044)
            for j in range(5):
                a.box('jetStone',(sign*.239+(j-2)*.074,.296,2.523),(.008,.326,.009))
            trim(a,'jetMilk',(sign*.239,.424,2.521),(.103,.031,.014))
        trim(a,'jetIron',(0,.249,1.343),(.168,.488,.528),.062,1)
        for z in (1.223,1.374):
            a.pin('ink',0,.496,z,.044,.005,1)
            ring(a,'chrome',(0,.503,z),.049,.041)
    elif k=='f10x':
        cabinet(a,.819,1.443,.677,1.228,.93,'walnut')
        pair(.749,2.768,-1,.661,.471,1.273,'jetWool','jetStone')
        pair(.749,4.539,1,.661,.471,1.273,'jetIron','suede')
        table(1,3.66,.704,.827,.759,'jetPearl')
        # Aft suite in the show cabin. The berth is not an additional flight seat.
        for side in SIDES:
            a.pad('espresso',(side*.794,1.003,5.291),(1.111,1.984,.092),.191)
        trim(a,'jetIron',(-.49,.246,6.956),(1.229,.484,2.086),.103,1)
        a.pad('jetPearl',(-.49,.551,6.956),(1.248,.191,2.067),.097,1,.039)
        a.pad('jetNight',(-.49,.659,6.296),(1.252,.048,.661),.029,1)
        for x in (-.819,-.234):
            a.pad('silk',(x,.819,7.819),(.571,.392,.194),.091,2,.041)
        a.pad('jetTeal',(-.49,.768,7.61),(.431,.253,.144),.079,2,.027)
        cabinet(a,.919,6.918,.519,1.882,.732,'espresso')
    else:
        cabinet(a,1.031,1.521,.752,1.252,.988,'ebony')
        # Tables flank a narrow centre passage into the salon.
        for side in SIDES:
            for z,back in ((2.899,-1),(4.96,1)):
                for x in (.467,1.098):
                    seat(a,k,x*side,z,back,.535,.473,1.276,'jetMilk','silk')
                    chairs.append((x*side,z))
            a.pin('alloy',side*.772,.018,3.929,.091,.698,1)
            a.pad('walnut',(side*.772,.73,3.929),(1.238,.066,.941),.086,1)
            for x in (.467,1.098):
                for z in (3.692,4.167):
                    a.pin('jetPearl',side*x,.766,z,.153,.011,1)
                    ring(a,'champagne',(side*x,.778,z),.143,.137)
        extra=bench(a,-1,1.106,7.191,3,.72,'jetMilk','jetTeal')
        seat(a,k,1.021,6.357,-1,.667,.457,1.224,'jetStone','silk')
        seat(a,k,1.021,7.976,1,.667,.457,1.224,'jetStone','silk')
        chairs.extend([(1.021,6.357),(1.021,7.976)])
        trim(a,'espresso',(-.341,.209,7.202),(.52,.398,1.719),.145,1)
        a.pad('jetPearl',(-.341,.433,7.202),(.574,.056,1.851),.151,1)
        trim(a,'ink',(0,1.258,end-.065),(1.679,.962,.067),.047)
        trim(a,'jetNight',(0,1.258,end-.103),(1.622,.902,.012),.039)
        for sign in SIDES:
            a.rod('jetLilac',(sign*.334,1.001,end-.112),(0,1.471,end-.112),.012)
        trim(a,'jetLilac',(0,2.081,7.163),(1.183,.018,2.4),.118,1)
        trim(a,'shell',(0,2.069,7.163),(1.152,.014,2.369),.107,1)
    if k=='citation':
        # Open folio on the port folding table in the XLS+ sales photographs.
        for edge in SIDES:
            a.loft('ivory',[[(-.426+edge*u,h+v,3.24+d) for d,v in
                    ((-.122,0),(.122,0),(.122,.005),(-.122,.005))]
                    for u,h in ((.001,.811),(.05,.828),(.109,.831),(.174,.818))])
            for j in range(8):
                a.rod('jetStone',(-.426+edge*.057,.834,3.178+.013*j),
                      (-.426+edge*.109,.837,3.178+.013*j),.0013,5)
    elif k=='hondajet':
        # Inboard-facing controller in the rail between the paired cup recesses.
        for side in SIDES:
            v=s.opening[3]-s.opening[1]/2
            for z in (2.346,3.075):
                trim(a,'jetIron',(side*.651,v-.064,z),(.083,.017,.187),.017,1)
                for j in range(4):
                    a.pin('alloy',side*.651,v-.056,z+.038*j-.057,.011,.006,1)
                    a.box('ink',(side*.651,v-.049,z+.038*j-.057),(.014,.002,.002))
    elif k=='f10x':
        for x in (-.829,-.213):
            a.pad('jetNight',(x,.935,8.008),(.59,.489,.169),.078,2,.035)
            a.rod('chrome',(x,1.241,8.202),(x,1.241,end),.018)
            a.pin('jetIron',x,1.241,8.151,.039,.076)
            a.pin('lamp',x,1.241,8.147,.03,.008)
        for i in range(4):
            a.rod('jetStone',(-1.08,.685,6.03+.017*i),(.101,.685,6.03+.017*i),.003)
    elif k=='acj220':
        for sign in SIDES:
            for x in (.467,1.098):
                for z in (3.692,4.167):
                    u=sign*x
                    for d0 in SIDES:
                        a.rod('chrome',(u+d0*.185,.772,z-.083),(u+d0*.185,.772,z+.081),.006)
                    trim(a,'alloy',(u-.185,.774,z+.084),(.024,.006,.061),.003,1)
                    for j in (-1,0,1):
                        a.box('chrome',(u+.185+j*.007,.773,z+.102),(.003,.005,.046))
                    trim(a,'silk',(u,.788,z),(.082,.014,.186),.006,1)
                    a.box('jetLilac',(u,.796,z),(.084,.003,.037))
    o.save(a,'Cabin '+s.deck+' furnishings')
    return 2+len(chairs)+extra


def cameras(o,k,s,end):
    labels=[]
    def view(words,eye,target,fov):
        labels.append(words.split('|'))
        o.view(eye,target,fov)
    y=s.cap
    w=s.beam*.5
    c=s.seat
    v=k=='visionjet'
    view('左座視野|Pilot seat|左席',(-c,y+.137,.244),(-.576*c,y-.231,-.555),76)
    view('駕駛艙全景|Flight deck|操縦室全景',(0,y+.193,.624),(0,y-.292,-.433),83 if w>1 else 77)
    view('主飛行儀表|Primary instruments|主計器',(-c*.647,y+.051,-.042),(-c*.781,y-.233,-.567),57)
    view('推力與襟翼|Power and flaps|推力とフラップ',(.064,y+.053,.144),(0,.448 if not v else .34,-.117),57)
    if k in ('f10x','acj220','visionjet'):
        view('左側操縱桿|Pilot side stick|左席サイドスティック',
             (-c+.064,y-.092,.014),(-s.half+.162,.5 if v else .698,-.226),59)
    else:
        view('操縱盤|Control wheel|操縦輪',(-c+.166,y-.115,.095),(-c,.675,-.23),56)
    if k=='f10x':
        view('會客區|Club lounge|ラウンジ',(0,1.434,2.042),(0,.868,4.463),82)
        view('窗邊工作桌|Window desk|窓際のデスク',(-.215,1.291,3.111),(.863,.901,3.818),70)
        view('後方套房|Aft suite|後部個室',(0,1.541,5.439),(-.267,.693,7.443),77)
        view('臥鋪與邊櫃|Berth and dresser|寝台と収納棚',(.199,1.644,8.201),(-.108,.68,6.687),77)
    elif k=='acj220':
        view('用餐區|Dining room|ダイニング',(0,1.602,2.224),(0,.771,5.009),85)
        view('會議桌|Conference table|会議テーブル',(-.08,1.521,3.06),(1.004,.744,4.269),71)
        view('後方休息區|Aft lounge|後部ラウンジ',(0,1.508,5.606),(-.109,.861,7.952),84)
        view('長沙發與矮桌|Divan and coffee table|ソファとローテーブル',(.493,1.303,7.971),(-.789,.692,6.943),78)
    elif v:
        view('後艙五座|Five rear seats|後部の5席',(0,1.019,.597),(0,.647,1.84),87)
        view('第三排長椅|Third-row bench|3列目ベンチ',(0,.898,1.469),(0,.647,2.389),74)
        view('椅背桌板|Seatback trays|背面テーブル',(0,.789,1.997),(0,.578,1.481),87)
        view('前後艙視野|Through the cabin|客室から前方へ',(0,1.061,2.516),(0,.718,.399),84)
    else:
        z={'citation':3.219,'hondajet':2.695,'pc24':3.119}[k]
        view('俱樂部座椅|Club seating|対面席',(0,s.height-.221,s.bay-.113),(0,.791,z+.684),79)
        view('靠窗桌板|Sidewall table|窓側テーブル',
             ((-.087 if k=='pc24' else .087),s.height-.218,z-.398),
             ((.449 if k=='pc24' else -.396),.796,z+.229),77)
        if k=='pc24':
            view('長沙發與收納櫃|Divan and storage|ソファと収納',(0,1.318,4.36),(0,.663,5.901),77)
        elif k=='citation':
            view('前排側座與餐櫃|Entry sofa and galley|前方ソファとギャレー',
                 (0,1.389,2.625),(.086,.664,1.21),78)
        else:
            view('登機口側座|Side-facing seat|横向き座席',(-.419,1.149,1.556),(.337,.689,1.118),70)
        view('沿走道向前|Looking forward|前方向の客室',(0,s.height-.218,end-.129),(0,.841,z-.374),77)
    view('登機門|Entry door|乗降口',(.123 if v else .178,s.height*.752,s.bay-.078),
         (-w,s.height*.462,.769+s.door*.5),83)
    view('方向舵腳蹬|Rudder pedals|ラダーペダル',(-c+.04,.329,-.192),(-c,.176,-.71),58)
    if k in ('f10x','acj220'):
        view('頂板|Overhead panel|天井パネル',(0,1.084,.282),(0,1.81,-.14),68)
    if k in GEAR_STATIONS:
        x,h,z,*_=GEAR_STATIONS[k]
        view('起落架選擇器|Landing gear selector|脚操作レバー',
             (x*.76,h+.094,-.238),(x,h,z+.041),44)
    return labels


def build(o,k):
    s=JETS[k]
    cockpit(o,k,s)
    panel(o,k,s)
    quadrant(o,k,s)
    end=liner(o,k,s)
    seats=salon(o,k,s,end)
    labels=cameras(o,k,s,end)
    return dict(suite=s.suite,deck=s.deck,engines=1 if k=='visionjet' else 2,
                width=s.beam,height=s.height,seats=seats,labels=labels)
