"""Widebody Boeing flight decks. Metres, X right, Y up, -Z forward.
Reference photographs and installation choices: models/blender/deck-wbboeing.md.
"""
from math import pi, sin, cos, tau
from typing import NamedTuple

import numpy as np
from executive_interiors import Parts, PALETTE, arc
from deck_boeing import ring, rotary, dial, key, tilt, screen

PALETTE.update(wbTan=(.31,.224,.17), wbMocha=(.17,.107,.078),
               wbLiner=(.565,.457,.35), wbTrim=(.103,.115,.134),
               wbSlate=(.193,.206,.223), wbWool=(.646,.62,.562),
               wbGrip=(.042,.026,.021), wbRug=(.074,.105,.154))
SIDES = (-1, 1)


class Deck(NamedTuple):
    name: str
    suite: str
    engines: int
    station: float
    panel: str
    trim: str
    liner: str
    round_stack: bool
    efb: bool

    @property
    def jumbo(self):
        return self.engines == 4

    @property
    def wide(self):
        return self.name == '777-9'


BROWN = ('wbTan', 'wbMocha', 'wbLiner')
DECKS = {
    'b744': Deck('747-400', 'EFIS / EICAS · CRT', 4, .648, *BROWN, True, False),
    'b748': Deck('747-8I', 'EFIS / EICAS · ISFD', 4, .648, *BROWN, False, True),
    'b772er': Deck('777-200ER','AIMS / EICAS · EFIS',2,.618,*BROWN,True,False),
    'b77l': Deck('777-200LR','AIMS / EICAS · ISFD',2,.618,*BROWN,False,True),
    'b77w': Deck('777-300ER','AIMS / EICAS · ISFD',2,.618,*BROWN,False,True),
    'b772': Deck('777-200', 'AIMS / EICAS · EFIS', 2, .618, *BROWN, True, False),
    'b773': Deck('777-300', 'AIMS / EICAS · ISFD', 2, .618, *BROWN, False, True),
    'b779': Deck('777-9', '777X · Large Area Displays', 2, .618,
                 'wbSlate', 'wbTrim', 'fog', False, False),
}


def mount(dest, src, angle, y, z):
    tilt(src, angle, y, z)
    for mat, (v, f) in src.groups.items():
        pts, faces = dest.groups[mat]
        base = len(pts)
        pts.extend(v)
        faces.extend(tuple(i+base for i in tri) for tri in f)


def chair(a, d, x):
    # Twin runners, raised seat pan with cutout around column, back and belts.
    for h in SIDES:
        u = x+h*.155
        a.pad('alloy', (u,.018,.489), (.039,.038,1.026), .01, 1)
        a.box('ink', (u,.037,.489), (.011,.003,1.002))
        a.pad(d.trim, (u,.076,.374), (.064,.085,.462), .016, 1)
        for i in range(6):
            a.pin('chrome', u,.037,.681+.051*i,.005,.004,1)
    a.pad(d.trim, (x,.215,.389), (.381,.226,.437), .037, 1)
    a.pad('suede', (x,.346,.386), (.468,.085,.473), .05, 1)
    a.pad('wbWool', (x,.412,.396), (.472,.113,.386), .052, 1, .029)
    sections = [(.406,.576,.388),(.54,.581,.478),(.72,.623,.478),
                (.942,.659,.456),(1.047,.692,.469),(1.102,.704,.385)]
    for mat, dz, width, depth in ((d.trim,.036,0,.127), ('wbWool',-.052,.018,.11)):
        a.loft(mat, [[(x+u,y,z+v+dz) for u,v in arc(w-width,depth,.046)]
                     for y,z,w in sections])
    a.pad(d.panel, (x,.79,.757), (.392,.63,.073), .035)
    a.pad(d.trim, (x,.82,.795), (.292,.34,.013), .022)
    a.box('bone', (x,.944,.803), (.218,.054,.004))
    for h in SIDES:
        a.pad('wbWool', (x+h*.161,.412,.203), (.15,.112,.204), .046, 1, .023)
        u = x+h*.24
        a.pin('alloy', x+h*.179,.622,.572,.04,h*.081,0)
        a.pad(d.trim, (u,.648,.405), (.066,.063,.367), .018, 1)
        a.pad('suede', (u,.686,.402), (.071,.041,.379), .027, 1, .013)
        a.pin('chrome', x+h*.108,1.074,.704,.015,.158,1)
        a.line('rubber', .016, (x+h*.15,.989,.78),(x+h*.15,1.111,.7),
               (x+h*.151,1.07,.57),(x+h*.202,.496,.451))
        a.box('chrome', (x+h*.202,.502,.451), (.044,.064,.036))
    if d.jumbo:
        a.pad('charcoal', (x,1.231,.685), (.357,.191,.168), .071, 0, .026)
    else:
        a.pad('charcoal', (x,1.239,.704), (.39,.116,.159), .051, 0, .024)
        for h in SIDES:
            a.pad('charcoal', (x+h*.143,1.194,.671), (.091,.193,.183), .041, 0)


def shell(o, d):
    a = Parts()
    # Independent stations for the two nose profiles. Keep all six panes open.
    if d.jumbo:
        sill = [(0,1.173,-1.494),(1.091,1.102,-.942),(1.398,.963,-.064),(1.461,1.016,.741)]
        top = [(0,1.738,-1.065),(.975,1.69,-.713),(1.207,1.604,.035),(1.283,1.533,.658)]
    else:
        sill = [(0,1.158,-1.437),(1.027,1.09,-.938),(1.346,.929,.018),(1.413,.991,.823)]
        top = [(0,1.762,-.976),(.931,1.737,-.618),(1.163,1.649,.064),(1.246,1.58,.791)]
    for s in SIDES:
        lower, upper = [[np.array((s*x,y,z)) for x,y,z in row] for row in (sill,top)]
        for j,(p,q) in enumerate(zip(lower,upper)):
            if j or s > 0:
                r = (.046,.062,.035,.056)[j]
                a.rod('rubber',p,q,r,16)
                inset = np.array((-s*.02 if j else 0,0,.019))
                a.rod(d.panel,p+inset,q+inset,r*.94,16)
                for f in (.16,.81):
                    x,y,z = p*(1-f)+q*f+inset
                    a.pin('alloy',x,y,z+.77*r,.005,.012)
            if j == 3:
                break
            p1,q1 = lower[j+1],upper[j+1]
            for l,h in ((p,p1),(q,q1)):
                a.rod('rubber',l,h,.037,14)
                offset = (-s*.012,0,.019)
                a.rod(d.panel,l+offset,h+offset,.034,14)
            # Rounded inside corners, gaskets, window latch and header trim.
            for l,h,t in ((p,p1,q),(q,q1,p),(p1,p,q1),(q1,q,p1)):
                a.rod(d.panel,.926*l+.074*h,.89*l+.11*t,.024)
            if j == 1:
                l,h = .78*p+.22*p1,.52*p+.48*p1
                a.line('alloy',.013,l,l+(-s*.041,.063,0),h+(-s*.041,.063,0),h)
            a.loft(d.liner, [[(x,y,z),(x,-.015,z),(x+s*.04,-.015,z-.03),(x+s*.04,y,z-.03)]
                            for x,y,z in (p,p1)])
            a.loft(d.liner, [[(x,y,z),(x+s*.035,y,z-.03),(x+s*.035,2.16,z-.03),(x,2.16,z)]
                            for x,y,z in (q,q1)])
            for l,h,mat,y in ((p,p1,'wbRug',0),(q,q1,d.liner,2.16)):
                a.loft(mat, [[(0,t,.16),(l[0],t,l[2]),(h[0],t,h[2])] for t in (y,y-.036)])
        x,y,z = lower[-1]
        u,v,w = upper[-1]
        for i,t,mat,height in ((x,z,'wbRug',0),(u,w,d.liner,2.16)):
            a.loft(mat, [[(0,f,.16),(i,f,t),(i,f,1.806),(0,f,1.806)]
                         for f in (height,height-.036)])
        # Inclined return behind the last side post. Split at both sill
        # and crown to keep every strip planar across the width of the cabin.
        aft=1.805
        a.loft(d.liner,[[(u0,y0,v0),(u0,y0,aft),
                          (u0+s*.04,y0,aft),(u0+s*.04,y0,v0)]
                         for u0,y0,v0 in ((x,0,z),(x,y,z),(u,v,w),(u,2.16,w))])
        # Sides of the curved roof valance. Cap both ends from the
        # outside corner, never from the lower lip across the concavity.
        sections=[[(x,2.132,z)]+[(x-s*.305*(1-cos(t)),y+(2.132-y)*sin(t),z)
                               for t in np.linspace(0,pi/2,12)]
                  for x,y,z in upper[1:]+[(u,v,1.8)]]
        if s>0:
            sections=[row[:1]+row[:0:-1] for row in sections]
        a.loft(d.liner,sections)
        a.line('bone',.016,(s*.807,1.93,.084),(s*.807,1.858,.094),
               (s*.807,1.858,.345),(s*.807,1.953,.354))
        a.pad(d.liner,(s*.812,1.999,.211),(.142,.161,.4),.049,1)
        # Breaker cabinet, outboard shelf and flight bags.
        a.pad(d.trim,(s*.77,1.15,1.71),(.727,1.31,.126),.047)
        for row in range(9):
            for col in range(12):
                a.pin('rubber',s*.77+(col-5.5)*.052,.69+.113*row,1.657,.011,-.039)
        t = s*(sill[-1][0]-.267)
        a.pad(d.liner,(t,.285,.145),(.398,.57,1.112),.037,1)
        a.pad(d.panel,(t,.571,.14),(.383,.042,1.076),.03,1)
        a.pad('ink',(t,.597,.293),(.221,.017,.382),.027,1)
        for i in range(3):
            a.pad('bone',(t+s*.035*i,.617,.28),(.027,.089,.306-.019*i),.012,1)
        ring(a,'bezel',t,.586,.585,.06,.047,.022,1)
        a.pad(d.trim,(t,.604,-.138),(.201,.042,.236),.024,1)
        a.line('red',.011,(t-.058,.62,-.19),(t-.058,.647,-.18),
               (t+.058,.647,-.18),(t+.058,.62,-.19))
        # Steering tillers and sloped document / EFB cradles.
        hub = (s*1.024,.796,-.233)
        a.rod(d.trim,(t,.608,-.26),hub,.038)
        grip=Parts()
        grip.line('charcoal',.015,hub,*[(hub[0],hub[1]+.102*sin(f),hub[2]+.106*cos(f))
                                    for f in np.linspace(-1.34,1.34,17)],hub)
        o.joint(grip,('Captain tiller' if s<0 else 'First officer tiller'),'steer',hub,(-s,0,0),1.2)
        x = s*1.056
        b = Parts()
        b.pad(d.panel,(x,0,-.11),(.286,.327,.23),.028)
        b.pad('bezel' if d.efb else d.trim,(x,0,.008),(.238,.286,.018),.016)
        if d.efb:
            b.box('bay',(x,0,.018),(.187,.23,.005))
            for h in SIDES:
                for j in range(9):
                    key(b,x+h*.105,.101-.025*j,.017,.014)
            for j in range(5):
                b.box('alloy',(x,.073-j*.034,.021),(.151,.017,.002))
        else:
            b.pad(d.panel,(x,0,.016),(.224,.275,.008),.015)
            b.pad('chrome',(x,.109,.023),(.092,.023,.016),.007)
        mount(a,b,-.67,.699,-.53)
        chair(a,d,s*d.station)
    a.pad(d.liner,(0,1.077,1.821),(2.91,2.16,.062),.098)
    a.pad(d.panel,(0,.971,1.762),(.734,1.97,.087),.028)
    a.pad(d.liner,(0,.976,1.711),(.668,1.89,.022),.025)
    a.pad('chrome',(.239,.915,1.69),(.127,.029,.034),.01)
    a.pad(d.panel,(0,1.645,-.839),(.116,.118,.218),.021)
    a.box('ink',(0,1.65,-.728),(.086,.046,.01))
    for i in range(7):
        a.box('ivory',(i*.011-.033,1.649,-.722),(.002,.022 if i==3 else .011,.002))
    o.save(a,'Flight shell')


def instruments(o,d):
    a = Parts()
    w = 1.026 if d.jumbo else .983
    a.pad(d.panel,(0,.832,-.838),(2*w,.474,.236),.044)
    a.pad('charcoal',(0,1.11,-.817),(1.234,.141,.576),.041,1)
    for s in SIDES:
        a.loft('charcoal',[[(s*x,y+.066,-.551),(s*x,y+.061,-.892),
                            (s*x,y-.038,-.892),(s*x,y-.035,-.551)]
                           for x,y in ((.476,1.115),(.645,1.103),(w-.131,1.038),(w,.947))])
        key(a,s*.599,1.119,-.547,.041,'bezel','red')
        x = d.station*s
        a.pad(d.trim,(x-s*.081,.658,-.719),(.406,.071,.012),.01)
        for i in range(2):
            rotary(a,x+s*(.073*i-.238),.656,-.712,.013,'bone')
        for i in range(4):
            key(a,x+s*(.032*i-.071),.655,-.713,.024)
        dial(a,s*(w-.154),.885,-.716,.045,1.15)
        a.pad(d.trim,(x,.56,-.761),(.173,.122,.126),.021)
        a.pin('bezel',x,.56,-.701,.047,.014)
        for i in range(-2,3):
            a.box('alloy',(x,.56+.014*i,-.687),(.079-.01*abs(i),.005,.007))
        for i in range(4):
            key(a,s*(w-.083),.719+.054*i,-.719,.032)
        if d.wide:
            for pos,kind in ((.573,'pfd'),(.226,'nav')):
                screen(o,a,kind,s*pos,.854,-.693,.312,.256)
            # Inner left display has simultaneous map & engine panes.
            if s < 0:
                nav = o.displays[-1]
                nav['w'] = .155
                nav['centre'][0] -= .0785
                o.displays.append(dict(kind='eng',centre=[-.1475,.854,nav['centre'][2]],
                                       w=.155,h=.256))
        else:
            pitch = .241 if d.jumbo else .232
            size = .187 if d.round_stack and d.jumbo else .201
            for u,kind in ((d.station,'pfd'),(d.station-pitch,'nav')):
                if d.round_stack and d.jumbo:
                    a.pad('rubber',(s*u,.854,-.706),(.231,.234,.05),.026)
                screen(o,a,kind,s*u,.854,-.662 if d.round_stack and d.jumbo else -.693,size,size)
            for i in SIDES:
                rotary(a,x+i*.046,1.001,-.718,.012,'bone')
        # Paired EFIS modules flanking the mode control panel.
        x = s*(.464 if d.jumbo else .475)
        a.pad(d.panel,(x,1.11,-.535),(.181,.122,.063),.009)
        for h in SIDES:
            rotary(a,x+h*.056,1.138,-.502,.012,'bone')
            rotary(a,x+h*.026,1.108,-.502,.01,'bone')
        for j in range(7):
            key(a,x+.022*(j-3),1.071,-.501,.016)
        # Small outboard switch/lighting bank on the descending glare wing.
        a.pad(d.panel,(s*.803,1.041,-.553),(.137,.049,.021),.009)
        rotary(a,s*.844,1.041,-.542,.01,'bone')
        for i in range(2):
            key(a,s*(.757+.036*i),1.041,-.542,.022)
    if not d.wide:
        screen(o,a,'eng',0,.85,-.693,.201,.201)
        x = -.176
        a.pad(d.panel,(x,.854,-.718),(.117,.353,.017),.011)
        if d.round_stack:
            for j in range(3):
                if not j and not d.jumbo:
                    # N779UA has a rectangular attitude unit over two round dials.
                    screen(o,a,'standby',x,.965,-.682,.073,.073)
                else:
                    dial(a,x,.965-.111*j,-.707,.049,1.95-j*.66,j==0)
        else:
            screen(o,a,'standby',x,.861,-.683,.073,.072)
            rotary(a,x+.038,.82,-.676,.008,'bone')
        for i in range(3):
            rotary(a,(i-1)*.062,1.012,-.717,.011,'bone')
        x = .16
        rotary(a,.185,.699,-.718,.018,'bone')
        for i in range(4):
            key(a,.22,.77+.051*i,-.718,.026)
    else:
        x = 0
        screen(o,a,'standby',0,.951,-.688,.069,.071)
    # Wheel-shaped gear handle and detented slot.
    a.pad('bezel',(x,.822,-.713),(.034,.15,.017),.012)
    a.rod('alloy',(x,.786,-.707),(x,.769,-.642),.009)
    a.pin('rubber',x-.024,.769,-.642,.021,.048,0)
    for h in SIDES:
        a.pin('chrome',x+h*.023,.769,-.642,.009,h*.004,0)
    a.pad(d.panel,(0,1.112,-.531),(.761,.121,.067),.009)
    screen(o,a,'mcp',-.04,1.14,-.473,.461,.026)
    for i in range(12):
        x = -.345+i*.047
        if i in (2,5,8,11):
            rotary(a,x,1.085,-.496,.014,'bone')
        else:
            key(a,x,1.085,-.496,.029,'charcoal','green' if i==4 else 'ivory')
    for j in range(3):
        for i in range(4):
            key(a,.239+i*.034,1.146-.035*j,-.496,.025)
    if o.id == 'b748':
        # Instrument pod visible on N6067E above the glare shield.
        a.pad('bezel',(0,1.216,-.722),(.426,.079,.159),.008)
        for s in SIDES:
            a.box('ink',(s*.096,1.218,-.64),(.128,.036,.007))
            rotary(a,s*.18,1.215,-.642,.011)
    o.save(a,'Flight instruments')


def wheel(o,a,d,s):
    x,y,z = s*d.station, .752 if d.jumbo else .774, -.191
    grip = 'charcoal' if d.wide else 'wbGrip'
    a.loft(grip,[[(x+r*cos(t),h,b+r*sin(t)) for t in np.arange(20)*tau/20]
                 for h,b,r in ((0,-.281,.117),(.027,-.281,.112),(.082,-.285,.075),
                               (.182,-.297,.06),(y-.049,-.388,.05))])
    ring(a,'rubber',x,y,-.491,.064,.029,.157)
    ring(a,'chrome',x,y,-.346,.047,.027,.02)
    b = Parts()
    b.pin('alloy',x,y,-.477,.022,.276)
    b.pin(grip,x,y,z-.064,.058,.086)
    b.pad(grip,(x,y,z+.012),(.116,.134,.065),.029)
    for h in SIDES:
        # A continuous swept horn across the bottom and up through each grip.
        profile = [(.026,-.046,.012),(.108,-.052,.011),(.142,-.047,.011),
                   (.159,-.034,.01),(.165,-.013,.009),(.169,.051,.003),
                   (.164,.078,-.006),(.155,.11,-.016)]
        if d.jumbo:
            profile = [(.025,-.043,.01),(.118,-.053,.01),(.146,-.048,.01),
                       (.16,-.031,.01),(.172,.032,.004),(.17,.082,-.01),(.161,.109,-.023)]
        rows = []
        for i,(u,v,w) in enumerate(profile):
            dx,dy,_ = np.subtract(profile[min(i+1,len(profile)-1)],profile[max(i-1,0)])
            r = .023 if i==len(profile)-1 else .018
            f = r/np.hypot(dx,dy)
            rows.append([(x+h*(u-f*dy*cos(t)),y+v+f*dx*cos(t),z+w+r*1.24*sin(t))
                         for t in np.arange(16)*tau/16])
        b.loft(grip,rows)
        u = x+h*profile[-1][0]
        b.pad('rubber',(u,y+.105,z-.016),(.054,.051,.062),.016)
        if h == s:
            for j in SIDES:
                key(b,u+j*.011,y+.112,z+.014,.017,'grey')
            b.pin('red',u,y+.075,z,.01,-h*.034,0)
        else:
            b.pin('alloy',u,y+.105,z+.014,.016,.005)
        # Suspended pedals, open-grid pads, top hinge and heel plate.
        v = x+h*.109
        a.rod(d.trim,(v,.55,-.786),(v,.191,-.65),.022)
        a.pin('alloy',v-.071,.19,-.645,.021,.142,0)
        a.box('alloy',(v,.009,-.569),(.149,.017,.265))
        for j in (-1,0,1):
            a.rod('charcoal',(v+j*.055,.083,-.583),(v+j*.055,.303,-.68),.009)
        for j in range(5):
            a.pin('rubber',v-.063,.084+.054*j,-.58-.024*j,.012,.126,0)
            a.box('alloy',(v,.084+.054*j,-.569-.024*j),(.106,.004,.005))
    b.pad('suede',(x,y+.006,z+.051),(.097,.192,.016),.009)
    b.pad('chrome',(x,y+.097,z+.06),(.094,.023,.018),.006)
    if o.id == 'b744':
        b.box('bone',(x,y-.007,z+.061),(.117,.181,.003))
        b.box('red',(x,y+.059,z+.063),(.104,.031,.002))
        for j in range(7):
            b.box('grey',(x,y+.025-j*.014,z+.063),(.085,.003,.001))
    o.joint(b,'Captain wheel' if s<0 else 'First officer wheel','ailerons',
            (x,y,z),(0,0,1),-1.15,(0,0,.052))


def keyboard(a,x,y,z,rows=8):
    for i in range(rows):
        for j in range(8):
            u,v = x+.018*(j-3.5),y-i*.019
            if i>=rows-4 and j<3:
                a.pin('rubber',u,v,z,.007,.011)
                a.box('bone',(u,v,z+.011),(.003,.003,.001))
            else:
                key(a,u,v,z,.015,'charcoal' if i<2 else 'rubber')


def forward_console(o,a,d):
    # Upright screen surfaces follow the runtime display convention.
    a.pad(d.trim,(0,.24,-.58),(.639,.48,.36),.034,1)
    for s in SIDES:
        x = s*(.233 if d.wide else .212)
        if d.wide:
            b = Parts()
            b.pad(d.panel,(x,0,-.029),(.13,.281,.065),.014)
            # 777X multifunction keypads flank the fifth display.
            b.pad('charcoal',(x,.032,.007),(.117,.197,.015),.012)
            for j in range(10):
                for i in range(6):
                    key(b,x+.018*(i-2.5),.115-.018*j,.016,.015,
                        'suede' if j<2 else 'rubber')
            rotary(b,x+s*.034,-.099,.005,.013,'bone')
            for i in range(2):
                key(b,x-s*(.013+i*.025),-.099,.005,.021)
            mount(a,b,-.804,.561,-.492)
            continue
        a.pad(d.panel,(x,.577,-.644),(.17,.156,.163),.012)
        screen(o,a,'keys',x,.593,-.54,.098,.078)
        for h in SIDES:
            for i in range(6):
                key(a,x+h*.071,.63-.014*i,-.563,.011)
        b = Parts()
        b.pad(d.panel,(x,0,-.022),(.17,.178,.046),.012)
        keyboard(b,x,.067,.001)
        mount(a,b,-1.06,.479,-.487)
    w = .295 if d.wide else .199
    a.pad(d.panel,(0,.522,-.599),(w+.04,.276,.228),.015)
    screen(o,a,'touch' if d.wide else 'eng',0,.542,-.462,w,.182 if d.jumbo else .196)


def spool(b,x,y,z,width,r):
    # Flared ivory ends and a waisted centre on both handles.
    b.loft('bone',[[(x+f*width,y+r*g*cos(t),z+r*g*sin(t))
                    for t in np.arange(20)*tau/20]
                   for f,g in ((-.5,.94),(-.47,1),(-.39,1),(-.27,.86),(0,.812),
                               (.27,.86),(.39,1),(.47,1),(.5,.94))])


def thrust(o,a,d):
    y,z = .449,-.143
    pitch = .05 if d.jumbo else .074
    levers = [(i-(d.engines-1)/2)*pitch for i in range(d.engines)]
    side = .166 if d.jumbo else .121
    slots = [-side,*levers,side]
    end = side+.042
    a.pin('alloy',-end,y,z,.006,2*end,0)
    for lo,hi in zip([-end]+[x+.012 for x in slots],[x-.012 for x in slots]+[end]):
        a.loft(d.panel,[[(u,.361,z-.221),(u,.361,z+.221)]+
                        [(u,y+.095*cos(t),z+.221*sin(t)) for t in np.linspace(pi/2,-pi/2,29)]
                        for u in (lo,hi)])
    for s in SIDES:
        x = s*side
        steps = (7 if d.jumbo else 6) if s>0 else 4
        for t in np.linspace(-.805,.774,steps):
            a.box('ivory',(x+s*.026,y+.095*cos(t),z+.221*sin(t)),(.024,.004,.005))
            if s>0:
                a.pin('alloy',x+.014,y+.095*cos(t),z+.221*sin(t),.005,.009,1)
        if not d.jumbo:
            # Twin trim handles just left of the speedbrake.
            u = s*.161
            a.pad(d.panel,(u,.487,-.161),(.047,.076,.386),.011,1)
            if s<0:
                for h in SIDES:
                    a.pin('alloy',u+h*.011,.509,-.158,.006,.092,1)
                    a.pad('bone',(u+h*.011,.608,-.16),(.02,.029,.079),.009,1)
        a.box('ink',(s*(side+.02),.445,.081),(.036,.094,.018))
        for i in range(6):
            a.box('green',(s*(side+.02),.416+.011*i,.091),(.019,.003,.003))
    b = Parts()
    for i,x in enumerate(levers):
        ring(b,'alloy',x-.009,y,z,.024,.008,.018,0)
        b.loft('charcoal',[[(x+u,y+h,z+v+f) for u,v in arc(w,l,.004,3)]
                           for h,f,l,w in ((.014,.005,.024,.016),(.111,.033,.048,.017),
                                           (.145,.041,.089,pitch*.81),(.199,.066,.078,pitch*.82),
                                           (.215,.076,.051,pitch*.73))])
        spool(b,x,y+.215,z+.084,pitch-.002,.025 if d.jumbo else .027)
        # Physical engine numbers on the aft face of the handles.
        for j in ('bc','abdeg','abcdg','bcfg')[i]:
            u,v = dict(a=(0,1),b=(1,.5),c=(1,-.5),d=(0,-1),e=(-1,-.5),
                       f=(-1,.5),g=(0,0))[j]
            b.box('ink',(x+.004*u,y+.215+.007*v,z+(.1045 if d.jumbo else .106)),
                  (.009 if not u else .0016,.0017 if not u else .007,.002))
        if i in (0,d.engines-1):
            h = np.sign(x)
            b.pin('bezel',x+h*(pitch/2-.003),y+.213,z+.084,.012,.009*h,0)
        # On the downward sloping aft face, above the radio console.
        a.pin('bezel',x,.512,.083,.018,.021,1)
        a.rod('chrome',(x,.531,.083),(x,.558,.098),.007)
        a.pin('rubber',x,.551,.098,.013,.021,1)
        a.pin('chrome',x,.572,.098,.006,.002,1)
    o.joint(b,'Throttle','power',(0,y,z),(1,0,0),-.679)
    for s in SIDES:
        b = Parts()
        x = side*s
        ring(b,'chrome',x-.008,y,z,.023,.008,.016,0)
        b.rod('alloy',(x,y+.014,z-.006),(x,y+.178,z-.091),.008)
        if s<0:
            b.loft('bone',[[(x+u,y+h,z-h*.511+v) for u,v in arc(.024,w,.005)]
                           for h,w in ((.149,.028),(.211,.036),(.254,.048),(.263,.04))])
            for j in range(6):
                h = .175+.012*j
                b.box('charcoal',(x,y+h,z-h*.511+.017+j*.0009),(.009,.003,.004))
        else:
            b.loft('bone',[[(x+u,y+h,z-.091+v) for u,v in arc(w,l,.005)]
                           for h,w,l in ((.162,.027,.024),(.185,.045,.043),(.193,.048,.041))])
            b.box('charcoal',(x,y+.194,z-.092),(.028,.002,.005))
        o.joint(b,'Flap' if s>0 else 'Brake','flaps' if s>0 else 'spoilers',
                (x,y,z),(1,0,0),.929 if s>0 else .843)


def aft_console(a,d):
    # A third CDU between the radio stacks. 777X replaces this with a
    # central display and fewer physical keys.
    a.pad(d.trim,(0,.243,.464),(.622,.487,.747),.031,1)
    a.pad(d.panel,(0,.488,.459),(.604,.025,.706),.023,1)
    for s in SIDES:
        x = s*(.252 if d.jumbo else .23)
        w = .082 if d.jumbo else .125
        a.pad(d.panel,(x,.434,-.144),(w,.129,.44),.023,1)
        if d.jumbo:
            a.box('rubber',(x,.502,-.213),(.057,.013,.224))
            a.pin('bone' if d.efb else 'charcoal',x,.506,-.274,.023,.02,1)
            if d.efb:
                ring(a,'chrome',x,.52,-.274,.024,.016,.008,1)
            else:
                a.pad('bezel',(x,.515,-.169),(.049,.044,.072),.013,1)
        else:
            a.pad(d.panel,(x,.516,-.233),(w-.004,.09,.181),.039,1,.031)
            a.box('ink',(x,.498,-.028),(.052,.007,.116))
            for i in range(7):
                a.box('amber',(x,.503,-.068+.013*i),(.031,.002,.004))
        u = (.121 if d.jumbo else -.105)+.014*s
        a.pad('red',(u,.548,.082),(.022,.033,.054),.004)
        if not d.jumbo:
            a.pin('alloy',s*.048,.497,.164,.009,.049,1)
            a.pad('charcoal',(s*.048,.547,.164),(.036,.026,.056),.007,1)
            a.box('red',(s*.048,.549,.192),(.031,.012,.004))
        for j in range(5):
            x,z = s*.199,.189+.116*j
            a.pad(d.trim,(x,.507,z),(.187,.016,.111),.008,1)
            if j==3 and s>0 and (d.efb or d.wide):
                # Blanking plate on the Transaero and 777-9 right radio rail.
                a.pad(d.panel,(x,.516,z),(.176,.009,.101),.006,1)
                for h in SIDES:
                    for g in SIDES:
                        a.pin('alloy',x+h*.076,.519,z+g*.04,.003,.004,1)
            elif j in (1,3):
                for i in range(7):
                    u = x+.024*(i-3)
                    a.box('bezel',(u,.52,z-.031),(.018,.012,.023))
                    for v in (0,.031):
                        a.pin('bone',u,.514,z+v,.008,.019,1)
            elif j==0 or (j==2 and not d.wide):
                for h in SIDES:
                    u = x+h*.044
                    a.box('ink',(u,.515,z-.024),(.079,.008,.027))
                    for i in range(6):
                        a.box('cream',(u+.011*(i-2.5),.52,z-.024),(.005,.002,.012))
                    a.pin('bone',u,.512,z+.023,.014,.028,1)
                for i in range(3):
                    a.box('rubber',(x+.019*(i-1),.517,z+.021),(.015,.015,.021))
            else:
                for h in SIDES:
                    a.pin('bone',x+h*.056,.511,z,.017,.036,1)
                for i in range(3):
                    a.box('bezel',(x,.519,z+.03*(i-1)),(.041,.013,.023))
        a.box('alloy',(s*.298,.506,.438),(.01,.019,.693))
    b = Parts()
    b.pad(d.trim,(0,0,-.008),(.186,.306,.028),.009)
    b.box('ink',(0,.084,.009),(.123,.108,.009))
    for j in range(6):
        for s in SIDES:
            key(b,s*.074,.125-.017*j,.009,.012)
            b.box('cyan' if j==0 else 'bone',(s*.033,.125-.017*j,.014),(.04,.003,.001))
    if d.wide:
        for j in range(3):
            rotary(b,.056*(j-1),-.044,.007,.013,'bone')
    else:
        keyboard(b,0,.013,.008)
    mount(a,b,-pi/2,.51,.392)
    a.pin('bone',0,.497,.61,.04,.041,1)
    a.box('rubber',(0,.539,.61),(.011,.005,.066))
    a.pad('charcoal',(0,.511,.764),(.331,.043,.096),.023,1)
    for h in SIDES:
        a.pin('rubber',.124*h,.524,.764,.043,.051,1)
    a.pad('rubber',(0,.567,.764),(.299,.044,.054),.021,1)


def pedestal(o,d):
    a = Parts()
    a.pad(d.trim,(0,.188,.021),(.586,.376,1.48),.043,1)
    a.loft(d.panel,[[(x,.374,.038),(x,.545,.038),(x,.510,.129),(x,.374,.129)]
                    for x in (-.149,.149)])
    for s in SIDES:
        wheel(o,a,d,s)
    forward_console(o,a,d)
    thrust(o,a,d)
    aft_console(a,d)
    o.save(a,'Pedestal')


def overhead(o,d):
    a = Parts()
    width,angle,y0,z0 = (1.026,1.366,1.897,-.066) if d.jumbo else (.918,1.327,1.872,-.067)
    a.pad(d.trim,(0,.039,-.061),(width,1.21,.1),.032)
    a.loft(d.trim,[[(x,-.568,-.05),(x,.619,-.05),(x,.61,-.166),(x,-.64,-.432)]
                   for x in (-width*.46,width*.46)])
    # Electrical, fuel, hydraulic and pneumatic groups. Four-engine bus
    # and fuel banks span paired columns, twins have four wider bays.
    if d.jumbo:
        banks = ('rksskr','sbffbs','krffrk','sbbbbk','ksrrsk')
    elif d.wide:
        banks = ('rbkr','skfr','bsfs','kbrk','sbbk')
    else:
        banks = ('rskr','bkfr','ksfb','sbrk','rbbk')
    step = (width-.034)/len(banks[0])
    for j,row in enumerate(banks):
        y = -.316+j*.146
        for i,code in enumerate(row):
            x = (i-(len(row)-1)/2)*step
            a.pad(d.panel,(x,y,-.005),(step-.005,.142,.02),.006)
            a.box('bone',(x,y+.057,.006),(.048,.002,.001))
            for h in SIDES:
                a.pin('alloy',x+h*(step/2-.012),y+.056,.003,.004,.006)
            if code=='f':
                a.box('bone',(x,y,.006),(.088,.003,.002))
                for h in SIDES:
                    a.box('bone',(x+h*.044,y,.006),(.003,.082,.002))
                    for v in SIDES:
                        key(a,x+h*.044,y+v*.036,.006,.032,'bezel','amber' if v==1 else 'grey')
                continue
            count = 2 if code=='r' else 3
            for n in range(count):
                u = x+(n-(count-1)/2)*step*.27
                key(a,u,y+.027,.006,.029,'bezel','amber' if i==1 and j==2 else 'grey')
                a.box('bone',(u,y-.056,.006),(.025,.002,.001))
                if code=='s':
                    a.pin('rubber',u,y-.021,.005,.011,.009)
                    a.rod('alloy',(u,y-.021,.013),(u,y-.029,.043),.004)
                    a.pin('bone',u,y-.027,.034,.007,.014)
                elif code=='b':
                    key(a,u,y-.022,.006,.029,'rubber','ivory')
                else:
                    rotary(a,u,y-.019,.006,.012,'bone')
    a.pad(d.panel,(0,-.467,-.004),(width-.033,.146,.023),.009)
    for s in SIDES:
        for j in range(5):
            x = s*(.031+.045*j)
            if j==3:
                rotary(a,x,-.454,.008,.015,'bone')
            else:
                a.pin('chrome',x,-.458,.007,.006,.039)
                a.pad('bone',(x,-.458,.046),(.022,.031,.016),.006)
            a.box('ivory',(x,-.508,.008),(.025,.003,.002))
        x,y = s*.314,-.453
        a.pad('charcoal',(x,y,.012),(.098,.114,.016),.009)
        for h in SIDES:
            a.pad('alloy',(x+h*.036,y,.032),(.009,.054,.033),.004)
        a.pin('chrome',x-.036,y,.041,.004,.072,0)
        b = Parts()
        ring(b,'bezel',x-.027,y,.041,.011,.0054,.054,0)
        b.pad('red' if s<0 else 'lamp',(x,y,.061),(.05,.051,.022),.007)
        b.box('bone' if s<0 else 'ink',(x,y-.01,.072),(.029,.004,.002))
        tilt(b,angle,y0,z0)
        pivot = (x,y0+cos(angle)*y-sin(angle)*.041,z0+sin(angle)*y+cos(angle)*.041)
        o.joint(b,'Display power' if s<0 else 'Cabin light',
                'display' if s<0 else 'light',pivot,(1,0,0),-.52)
    if d.wide:
        # Fold selector, visual only.
        rotary(a,.391,-.461,.009,.017,'bone')
        a.box('bone',(.391,-.461,.036),(.012,.048,.008))
    a.pad(d.panel,(0,.515,-.002),(width-.038,.216,.023),.014)
    # Four engine fire handles on 747. 777 engine switches are on the
    # aisle stand, only the APU handle is on this upper bank.
    for x in ((-.171,-.057,.057,.171) if d.jumbo else (-.061,)):
        a.pad('charcoal',(x,.516,.012),(.107,.159,.029),.009)
        a.pin('alloy',x,.514,.02,.017,.034)
        a.pad('wbGrip',(x,.514,.057),(.038,.086,.031),.007)
        a.box('red',(x,.514,.073),(.028,.053,.002))
        for h in SIDES:
            key(a,x,.516+h*.058,.026,.024)
    if not d.jumbo:
        for j in range(3):
            for h in SIDES:
                key(a,.056+h*.025,.464+.052*j,.012,.034)
    for h in SIDES:
        for i in range(6 if d.jumbo else 8):
            for j in range(4):
                a.pin('rubber',h*(width*.5-.054-i*.031),.448+j*.043,.008,.009,.016)
    tilt(a,angle,y0,z0)
    o.save(a,'Overhead')


def fittings(o,d,k):
    """Details visible at the outboard console and on the seat frames."""
    a=Parts()
    for s in SIDES:
        x=s*d.station
        # Side adjustment drums, red latch release and a rectangular
        # harness guide on each sheepskin cushion.
        a.pin(d.panel,x+s*.255,.622,.572,.048,s*.025,0)
        a.pin('bezel',x+s*.28,.622,.572,.029,s*.008,0)
        a.pin('chrome',x+s*.288,.622,.572,.011,s*.006,0)
        for j in range(8):
            t=tau*j/8
            a.pin('alloy',x+s*.277,.622+.037*sin(t),.572+.037*cos(t),.005,s*.005,0)
        a.pad('red',(x+s*.276,.657,.228),(.015,.024,.051),.006,0)
        for j in SIDES:
            u=x+j*.153
            a.box(d.trim,(u,1.049,.566),(.064,.062,.014))
            a.box('wbWool',(u,1.049,.557),(.041,.027,.006))
        if d.jumbo:
            # Rubber bellows and the bolted flange around the column.
            for j in range(4):
                ring(a,'wbGrip',x,.045+.017*j,-.284,.113-j*.009,.083-j*.009,.009,1)
            for j in range(8):
                t=tau*j/8
                a.pin('alloy',x+.108*cos(t),.022,-.281+.108*sin(t),.005,.007,1)
            if k=='b744':
                # Paper chart tray below the side window.
                b=Parts()
                b.pad('bone',(s*1.056,-.016,.023),(.183,.219,.005),.007)
                b.box('red',(s*1.056,.074,.027),(.131,.013,.003))
                for n in range(8):
                    b.box('wbSlate',(s*1.056,.046-.018*n,.027),(.138-.019*(n%3),.003,.003))
                mount(a,b,-.67,.699,-.53)
            else:
                a.line('red',.007,(x-s*.058,1.14,.708),(x-s*.124,1.101,.746),
                       (x-s*.124,1.023,.76))
                # Layered white seat liners and the outboard EFB bezel.
                for h in SIDES:
                    a.pad('wbWool',(x+h*.164,.461,.283),(.121,.059,.309),.039,1,.015)
                b=Parts()
                b.pad('wbTrim',(s*1.056,-.128,.026),(.198,.021,.023),.008)
                for i in range(5):
                    key(b,s*1.056+(i-2)*.033,-.127,.04,.013,'grey')
                mount(a,b,-.67,.699,-.53)
        elif k=='b772':
            # Rear view of the 777-200ER: square service cover under the
            # headrest, pocket below, raised perimeter around the handle.
            a.pad(d.panel,(x,.807,.805),(.339,.382,.012),.018)
            a.pad(d.trim,(x,.805,.815),(.301,.346,.016),.013)
            a.box('wbWool',(x,.917,.826),(.221,.061,.005))
            for j in range(3):
                a.box('wbMocha',(x,.901+.014*j,.83),(.156-.023*j,.004,.003))
            a.pad('charcoal',(x,.568,.788),(.378,.132,.101),.027)
            a.box('wbLiner',(x,.634,.841),(.324,.012,.013))
            for j in range(9):
                a.box('wbMocha',(x+(j-4)*.037,.56,.838),(.004,.095,.007))
        elif k=='b773':
            # Transaero photograph shows the starboard sun screen down.
            # Display the screen partway retracted, with a rigid bottom bar.
            if s>0:
                p=(1.151,1.61,.081)
                q=(1.212,1.558,.713)
                a.rod('alloy',p,q,.021)
                a.loft('honey',[[(u-.017,h,v),(u+.024,h-.173,v-.009),
                                 (u+.03,h-.173,v-.009),(u-.011,h,v)]
                                for u,h,v in (p,q)])
                a.rod('charcoal',(1.172,1.436,.071),(1.238,1.385,.7),.011)
                a.rod('bezel',(1.201,1.412,.345),(1.204,1.409,.428),.018)
        else:
            # 777-9 reference flight: broad upper seat fitting with
            # raised bracket and transverse channel on the aft shell.
            a.pad('wbSlate',(x,.982,.82),(.415,.237,.061),.039)
            for h in SIDES:
                a.line('charcoal',.016,(x+h*.164,1.013,.837),
                       (x+h*.164,1.126,.872),(x+h*.164,1.196,.821))
                a.pin('chrome',x+h*.164,1.126,.872,.022,.018)
            a.pad('charcoal',(x,1.143,.88),(.368,.117,.054),.017)
            a.box('grey',(x,1.11,.909),(.282,.009,.005))
            a.box('bone',(x,.969,.853),(.173,.059,.004))
            for i in range(3):
                a.box(d.trim,(x,.955+i*.014,.856),(.153-i*.037,.004,.003))
    o.save(a,'Flight crew equipment')
    if k in ('b772','b779'):
        o.detail=('座椅後框','Crew seat frame','操縦席背面',
                  [.251,1.271,1.505],[.626,.914,.749],67)
    elif k=='b773':
        o.detail=('右側遮陽簾','Right sun screen','右側サンシェード',
                  [.616,1.223,-.122],[1.208,1.299,.405],61)
    else:
        o.detail=('側窗與轉向手輪','Side station and tiller','側窓とステアリング',
                  [-.615,1.127,.305],[-1.043,.782,-.331],65)


def build(o,k):
    d = DECKS[k]
    shell(o,d)
    fittings(o,d,{'b772er':'b772','b77l':'b773','b77w':'b773'}.get(k,k))
    instruments(o,d)
    pedestal(o,d)
    overhead(o,d)
    o.view([0,1.322,.88],[0,.899,-.604],77)
    for s in SIDES:
        o.view([s*d.station,1.28,.313],[s*d.station*.8,.887,-.672],73)
    o.view([0,1.361,.536],[0,.497,-.071],72)
    o.view([0,1.004,.215],[0,1.828,-.116],81)
    return dict(suite=d.suite,deck=d.name,stick=False,engines=d.engines)
