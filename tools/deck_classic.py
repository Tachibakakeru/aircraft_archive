"""Regional airliner flight decks for the interior viewer (metres, +Y up).

The two -600 ATRs intentionally use the same flight deck. Dimensions other
than published display sizes are estimates. See models/blender/deck-classic.md.
"""
from math import cos, sin, tau
from typing import NamedTuple

import numpy as np
from executive_interiors import Parts, arc


class Deck(NamedTuple):
    code: str
    suite: str
    wall: float      # half breadth at crew seats
    pilot: float     # column and seat centreline
    post: float      # outboard edge of each front pane
    rake: float      # aft displacement of the top of the centre post
    crown: float
    panel: float     # panel half-span
    console: float   # pedestal half-span
    lining: str
    fascia: str
    seat: str
    engines: int = 2


ATR = Deck('ATR600', 'Thales ATR -600', 1.075, .534, .711, .395, 1.874,
           .833, .228, 'grey', 'alloy', 'fog')
TYPES = {
    **dict.fromkeys(('atr422','atr423','atr4232','atr424','atr426'),ATR),
    'atr42': ATR, 'atr72': ATR,
    'q400': Deck('DHC8', 'Q400 EFIS', 1.021, .503, .706, .437, 1.825,
                 .773, .217, 'bone', 'edge', 'sand'),
    'bae146': Deck('BAe146', 'BAe 146 analogue / demo', 1.208, .598, .745, .350, 1.933,
                   .943, .251, 'shell', 'alloy', 'suede', 4),
    'b717': Deck('B717', '717-200 EFIS', 1.178, .632, .479, .289, 1.927,
                 .912, .242, 'ivory', 'fog', 'suede'),
}


TYPES.update(dict.fromkeys(('dh8a','dh8b','dh8c'), TYPES['q400']))


TYPES.update(dict.fromkeys(('b461','b463'), TYPES['bae146']))
TYPES.update(dict.fromkeys(('rj70','rj85','rj100'),
    TYPES['bae146']._replace(suite='Avro RJ EFIS',fascia='grey',seat='fog')))


def _tube(a, mat, points, r):
    """Smooth bend with a changing section, for hand grips and grab rails."""
    rows = []
    pts = np.array(points, dtype=float)
    for i, p in enumerate(pts):
        v = pts[min(i+1, len(pts)-1)] - pts[max(0, i-1)]
        v /= np.linalg.norm(v)
        u = np.cross(v, (0, 0, 1))
        u /= np.linalg.norm(u)
        w = np.cross(v, u)
        rows.append([p + r[i]*(cos(t)*u+sin(t)*w) for t in np.arange(12)*tau/12])
    a.loft(mat, rows)


def _annulus(a, mat, x, y, near, far, outer, inner, n):
    # Two sleeves have inward facing bores. Loft's automatic normal
    # correction works for solids but would reverse the bore wall here.
    vs, fs = a.groups[mat]
    start = len(vs)
    for z, r in [(far,outer),(near,outer),(near,inner),(far,inner)]:
        vs.extend((x+r*cos(t),y+r*sin(t),z) for t in np.arange(n)*tau/n)
    for ring in range(4):
        p, q = start+ring*n, start+(ring+1)%4*n
        for i in range(n):
            j = (i+1)%n
            fs.extend([(p+i,p+j,q+j),(p+i,q+j,q+i)])


def _shell(o, s):
    a = Parts()
    w, h = s.wall, s.crown
    rear = 1.47
    a.pad('charcoal', (0, -.022, .083), (2*w+.036, .044, 2.82), .16, 1)
    a.pad(s.lining, (0, h*.5, rear), (2*w, h, .062), .125)
    a.pad('bay', (0, .876, 1.435), (.621, 1.752, .037), .06)
    a.pad('suede', (0, .867, 1.409), (.558, 1.695, .032), .035)
    a.pad('bezel', (.198, .866, 1.389), (.083, .176, .019), .011)
    a.pad('chrome', (.17, .91, 1.371), (.126, .023, .025), .01)
    # Each side starts at the nose centreline. The Dash has a single long
    # side light. The 717 has narrow front panes and an eyebrow above each quarter light.
    for side in (-1, 1):
        lower = [(0, 1.102, -1.336), (s.post, 1.045, -1.015)]
        upper = [(0, h-.246, -1.336+s.rake), (s.post-.081, h-.141, -1.015+s.rake*.87)]
        if s.code == 'B717':
            lower[1] = (.479, 1.094, -1.188)
            upper[1] = (.398, h-.205, -.915)
            lower.append((.897, 1.021, -.838))
            upper.append((.802, h-.161, -.575))
        elif s.code != 'DHC8':
            lower.append((w-.069, .994, -.079))
            upper.append((w-.198, h-.155, -.048))
        lower.append((w, 1.007 if s.code != 'B717' else 1.112, .625))
        upper.append((w-.113, h-.167, .392 if s.code != 'B717' else .602))
        lower = [(side*x, y, z) for x, y, z in lower]
        upper = [(side*x, y, z) for x, y, z in upper]
        # Continuous curved upper and lower liners. Pane openings are empty.
        for i, (b, t) in enumerate(zip(lower, upper)):
            if side == 1 or i:
                a.rod('bezel', b, t, .049 if i else .034, 16)
                inset = np.array((-.018*side if i else 0, 0, .021))
                a.rod(s.lining if i or s.code != 'DHC8' else 'bay',
                      b+inset, t+inset, .043 if i else .028, 16)
            if not i:
                continue
            for line, r in [(lower, .04), (upper, .046)]:
                a.rod('charcoal', line[i-1], line[i], r, 16)
            # A closed belt follows the sill down to deck level.
            def skirt(p):
                x, y, z = p
                normal = np.array([x/w, 0., min(0, z)])
                normal /= np.linalg.norm(normal)
                levels = [(0, -.046), (.32*y, -.012), (.68*y, .009),
                          (.92*y, .004), (y, 0)]
                return [[np.array((x, v, z))+normal*(d+offset) for offset in (0,.043)]
                        for v, d in levels]
            l, r = [skirt(q) for q in lower[i-1:i+1]]
            a.loft('bay', [p+q[::-1] for p,q in zip(l,r)])
        # Fan the roof out from an internal spine to the header of each pane.
        upper.append((side*(w-.113), h-.167, rear))
        for pane, (p, q) in enumerate(zip(upper, upper[1:])):
            def roof(point):
                x, y, z = point
                return [(x*f, h+(y-h)*f**3, z*f+.54*(1-f))
                        for f in (1., .92, .8, .6, .33, .0)]
            # Triangular sectors tiled in strips with a shared crown point.
            left, right = roof(p), roof(q)
            for j in range(len(left)-1):
                ring = [left[j], right[j], right[j+1]]
                if j+2 < len(left):
                    ring.append(left[j+1])
                if s.code=='B717' and pane==1 and j==1:
                    # Recessed eyebrow cutout framed into the curved liner.
                    centre = np.mean(ring,axis=0)
                    edges = [centre+(p-centre)*.74 for p in ring]
                    for i in range(4):
                        rim = [ring[i-1],ring[i],edges[i],edges[i-1]]
                        a.loft(s.lining,[rim,[np.add(v,(0,.051,0)) for v in rim]])
                        a.rod('charcoal',edges[i-1],edges[i],.012)
                else:
                    a.loft(s.lining, [ring, [(x,y+.051,z) for x,y,z in ring]])
        a.loft(s.lining, [[(0, h, .54), upper[-1], (0, h, rear)],
                          [(0, h+.051, .54), np.add(upper[-1], (0,.051,0)), (0, h+.051, rear)]])
        a.loft(s.lining, [[(x,y,z), (x+side*.036,y,z), (side*(w+.036),lower[-1][1],k), (side*w,lower[-1][1],k)]
                          for (x,y,z), k in zip(upper[-2:], (.625, rear))])
        a.loft('bay', [[(x,0,z), (x+side*.047,0,z), (x+side*.047,y,z), (x,y,z)]
                       for x,y,z in [lower[-1], (side*w,lower[-1][1],rear)]])
        # Rear circuit-breaker board with bus dividers.
        x = side*(w*.61)
        a.pad('charcoal', (x,1.13,1.406), (.54,.788,.091), .029)
        for j in range(7):
            a.box('alloy', (x, .855+j*.083, 1.355), (.496,.045,.016))
            for i in range(10):
                a.pin('bezel', x+(i-4.5)*.048, .855+j*.083, 1.349, .011, -.022)
        _side(o, a, s, side)
        _seat(a, s, side*s.pilot)
    o.save(a, 'Flight shell')


def _side(o, a, s, side):
    # Upper lip follows the narrowing sidewall. Louver, map pocket and
    # outboard power panel attach to the inner face.
    w = s.wall
    x = side*(w-.142)
    a.pad('bay', (x,.344,.023), (.272,.688,1.182), .073, 1)
    a.pad(s.fascia, (x,.69,.022), (.269,.039,1.168), .04, 1)
    a.pad('charcoal', (x,.709,-.267), (.195,.012,.464), .018, 1)
    for j in range(3):
        for i in range(4):
            u = x+(i-1.5)*.04
            a.box('bezel', (u,.722,-.218+j*.044), (.029,.016,.031))
            a.box('ivory', (u,.73,-.222+j*.044), (.017,.002,.004))
    for i in (-1, 1):
        a.pin('bezel', x+i*.044,.713,-.414,.027,.021,1)
        a.pin('red' if i == 1 else 'grey', x+i*.044,.734,-.414,.021,.019,1)
    if s is ATR and side < 0:
        a.pin('charcoal', x,.715,-.32,.044,.026,1)
        grip=Parts()
        grip.rod('bezel', (x,.738,-.32),(x-.094,.786,-.341),.017)
        grip.pin('bezel',x-.094,.762,-.341,.021,.067,1)
        o.joint(grip,'Captain tiller','steer',(x,.741,-.32),(0,1,0),-.86)
    elif s is ATR:
        a.pad('ink',(x,.723,-.318),(.155,.017,.097),.008,1)
        a.box('red',(x,.733,-.318),(.105,.004,.006))
    elif side>0 or s.code=='BAe146':
        for i in range(3):
            a.pin('rubber',x+(i-1)*.05,.714,-.322,.019,.028,1)
    if s is ATR:
        # Empty tablet cradle on a base and a short stay.
        x = side*(w-.241)
        a.pin('bezel',x,.709,-.483,.033,.1,1)
        a.box('alloy',(x,.805,-.483),(.108,.028,.059))
        a.loft('charcoal', [[(x+u,y,z+v) for u,v in arc(.161,.026,.009,3)]
                            for y,z in [(.798,-.483),(.835,-.49),(.955,-.518)]])
        for height,z in [(.807,-.465),(.949,-.502)]:
            a.pad('bezel',(x,height,z),(.188,.017,.029),.006)
            for j in (-1,1):
                a.pin('chrome',x+j*.068,height,z+.014,.003,.003)
    elif s.code=='BAe146':
        u = x-side*.134
        a.pin('bezel',u,.544,-.231,.036,-side*.045,0)
        grip=Parts()
        for i in range(3):
            t = tau*i/3
            grip.rod('rubber',(u-side*.042,.544,-.231),
                  (u-side*.042,.544+.095*sin(t),-.231+.095*cos(t)),.012)
        grip.line('rubber',.012,*[(u-side*.042,.544+.095*sin(t),-.231+.095*cos(t))
                               for t in np.linspace(0,tau,25)])
        o.joint(grip,('Captain tiller' if side<0 else 'First officer tiller'),'steer',(u-side*.042,.544,-.231),(-side,0,0),1.09)
    elif side < 0:
        from steering import handwheel
        handwheel(o,a,x,.71,-.32,'crank' if s.code=='DHC8' else 'bow',.065)
    x = side*(w-.142)
    a.pad('charcoal', (x,.711,.202), (.188,.022,.323), .016, 1)
    for i in range(12):
        a.box('alloy',(x,.724,.082+i*.021),(.15,.006,.007))
    a.pad('bezel',(x,.709,.479),(.163,.027,.154),.042,1)
    a.pin('chrome',x,.72,.479,.061,.007,1)
    a.pin('ink',x,.727,.479,.052,.002,1)


def _seat(a, s, x):
    for side in (-1, 1):
        u = x+side*.152
        a.box('alloy', (u,.016,.382), (.042,.032,1.135))
        a.box('bezel', (u,.032,.382), (.017,.005,1.118))
        a.pad('bay', (u,.091,.306), (.066,.129,.441), .026,0)
    a.pad('charcoal',(x,.221,.303),(.373,.23,.373),.055,1)
    a.pad('bay',(x,.333,.296),(.453,.104,.51),.048,1)
    # Recess between the thighs to clear the control column.
    a.pad(s.seat,(x,.429,.345),(.452,.139,.385),.061,1,.032)
    for side in (-1,1):
        a.pad(s.seat,(x+side*.131,.437,.15),(.187,.14,.203),.046,1,.032)
        a.pad('charcoal',(x+side*.221,.592,.44),(.044,.284,.064),.018,0)
        a.pad(s.lining,(x+side*.227,.718,.302),(.067,.055,.348),.026,1,.014)
    # Swept backrest, lumbar pad and twin shoulder straps.
    levels = [(.37,.427,.495,.12),(.54,.457,.492,.161),(.71,.467,.52,.169),
              (.93,.441,.562,.15),(1.058,.404,.582,.147),(1.121,.318,.593,.102)]
    a.loft('ash', [[(x+u,y,z+v) for u,v in arc(b,d,.042)]
                   for y,b,z,d in levels])
    for j in range(3):
        a.pad(s.seat,(x,.603+j*.187,.423+j*.035),(.39-j*.015,.206,.093),.045,2,.022)
    for side in (-1,1):
        a.loft('charcoal', [[(x+u*side+dx,y,z+dz) for dx,dz in
                             [(-.021,0),(.021,0),(.021,.009),(-.021,.009)]]
                            for u,y,z in [(.088,1.09,.562),(.102,1.008,.453),
                                          (.14,.738,.392),(.178,.487,.375)]])
        a.pad('alloy',(x+side*.167,.557,.378),(.06,.074,.013),.006)
        a.pin('chrome',x+side*.062,1.072,.589,.013,.121,1)
    a.pad(s.seat,(x,1.24,.592),(.308,.235,.162),.069,2,.038)
    # Release hub and lap sections below the two shoulder adjusters.
    for d in (-1,1):
        a.loft('ash',[[(x+d*u+dx,y+dy,z-d*dx) for dx,dy in
                      ((-.017,0),(.017,0),(.017,.006),(-.017,.006))]
                      for u,y,z in ((.173,.509,.373),(.122,.513,.302),(.027,.509,.246))])
        a.box('rubber',(x+.167*d,.557,.37),(.041,.039,.008))
        a.pin('chrome',x+.192*d,.365,.306,.018,.038*d,0)
        a.pin('charcoal',x+.229*d,.365,.306,.026,.012*d,0)
    a.pin('alloy',x,.502,.25,.038,.017,1)
    a.pin('charcoal',x,.519,.25,.028,.011,1)
    a.box('alloy',(x,.532,.25),(.047,.008,.016))
    if s.code=='DHC8':
        for d in (-1,1):
            a.pad('bone',(x+d*.189,.801,.444),(.064,.506,.09),.031,0,.019)
            a.pin('charcoal',x+.189*d,.701,.391,.011,.052)
    elif s is ATR:
        for j in range(4):
            a.box('grey',(x,.61+.09*j,.372+j*.016),(.308,.004,.007))


def _dial(a, x, y, r, z=-.742, t=.47):
    a.pin('bezel',x,y,z,r,.015,2)
    a.pin('alloy',x,y,z+.014,r*.895,.003)
    a.pin('ink',x,y,z+.017,r*.838,.002)
    for k in range(13):
        u = -.72*tau/2+k*.06*tau
        a.box('ivory' if k < 11 else 'amber', (x+.71*r*sin(u),y+.71*r*cos(u),z+.0195),
              (.071*r,.071*r,.002))
    a.rod('lamp',(x,y,z+.02),(x+sin(t)*r*.68,y+cos(t)*r*.68,z+.02),.00135,6)
    a.pin('chrome',x,y,z+.019,r*.093,.004)


def _rotary(a, x, y, z, mat='grey', r=.016):
    a.pin('bezel',x,y,z-.001,r*1.21,.009)
    a.pin(mat,x,y,z+.007,r,.022)
    for i in range(8):
        u = tau*i/8
        a.pin(mat,x+.95*r*sin(u),y+.95*r*cos(u),z+.009,r*.1,.018)
    a.box('lamp',(x,y+r*.41,z+.029),(.002,r*.81,.002))


def _bank(a, x, y, z, cols, rows, pitch=.03, lit=False):
    for i in range(cols):
        for j in range(rows):
            u, v = x+pitch*(i-(cols-1)/2), y+pitch*(j-(rows-1)/2)
            a.box('bezel',(u,v,z+.004),(pitch*.89,pitch*.79,.011))
            a.box('green' if lit and j == 0 else 'fog',(u,v+.003,z+.01),(pitch*.55,.003,.002))


def _guidance(o, a, s):
    w = s.panel
    # Curved eyebrow: high over the autopilot, tapering into side consoles.
    mid = {'DHC8':.348, 'ATR600':.173, 'B717':.509, 'BAe146':.472}[s.code]
    z = -.596
    for side in (-1, 1):
        a.loft('charcoal', [[(side*x,y,d) for y,d in
                              [(.965,-.881),(.965,-.654),(.977,-.631),(top,-.631),
                               (top+.011,-.662),(top+.012,-.916)]]
                             for x,top in [(0,1.11),(mid,1.11),(.77*w,1.069),(w,1.028)]])
        x = side*(w+mid)/2
        a.pad('ash',(x,1.012,-.636),(w-mid-.02,.074,.047),.014)
        for i, mat in enumerate(('red','amber')):
            a.pad(mat,(x+side*i*.041,1.015,-.607),(.034,.03,.015),.005)
        if s is ATR:
            a.pad('alloy',(side*.286,1.031,-.625),(.202,.087,.036),.016)
            for u in (-.082,.082):
                a.pin('bezel',side*.286+u,1.033,-.608,.005,.006)
        if s.code == 'DHC8':
            o.display(a,'standby',side*.431,1.026,-.592,.054,.041)
    if s.code == 'DHC8':
        # FLIGHT/TAXI is a two-position switch, not a speedbrake lever.
        # Use the common continuous spoiler channel as an illustration.
        x = -.507
        a.pin('bezel',x,1.015,-.613,.019,.014)
        a.pin('alloy',x,1.015,-.599,.013,.007)
        switch = Parts()
        switch.rod('chrome',(x,1.015,-.589),(x,1.001,-.552),.005)
        switch.pad('ivory',(x,1.001,-.552),(.022,.016,.016),.005)
        o.joint(switch,'Brake','spoilers',(x,1.015,-.591),(1,0,0),-.713)
    a.pad('ash',(0,1.042,-.632),(2*mid,.133,.072),.018)
    if s is ATR or s.code == 'DHC8':
        for side in (-1,1):
            for j in (-1,1):
                _rotary(a,side*(mid-.049),1.039+j*.029,z,'alloy',.016)
            _bank(a,side*.044,1.04,z,1,4,.025,True)
            if s.code == 'DHC8':
                _bank(a,side*.147,1.04,z,4,3,.031)
                _rotary(a,side*.237,1.029,z)
        a.pad('bezel',(0,1.04,z),(.033,.072,.032),.01)
        for j in range(7):
            a.box('grey',(0,1.016+j*.008,z+.016),(.021,.003,.004))
    else:
        o.display(a,'mcp',0,1.073,-.581,.446,.032)
        for i in range(-3,4):
            if i%2:
                _rotary(a,i*.071,1.008,z,'ivory' if s.code=='B717' else 'alloy',.018)
            else:
                _bank(a,i*.071,1.01,z,2,1,.028,True)
        for side in (-1,1):
            _bank(a,side*.324,1.043,z,4 if s.code=='B717' else 3,3,.031)
            _rotary(a,side*(mid-.049),1.036,z,'alloy',.023)


def _panel(o, s):
    a = Parts()
    w = s.panel
    a.pad('bay',(0,.71,-.884),(2*w,.571,.259),.071)
    a.pad(s.fascia,(0,.747,-.764),(2*w,.458,.044),.055)
    a.pad('charcoal',(0,1.001,-1.019),(1.58*w,.123,.508),.061,1)
    _guidance(o,a,s)
    from deck548 import variant, PROPS, panel
    if variant(o) in PROPS:
        panel(o,a,variant(o))
    elif o.id.startswith('dh8') or (o.id.startswith('atr42') and o.id!='atr426'):
        # 42 Classic / DHC-8 classic: paired pilot EFIS, round engine instruments.
        dash = o.id.startswith('dh8')
        a.pad('alloy' if dash else 'ash',(0,.747,-.742),(.424,.443,.027),.018)
        for side in (-1,1):
            if dash:
                # DHC-8 has vertically stacked EADI/EHSI, flanked by round dials.
                for j,kind in enumerate(('pfd','nav')):
                    o.display(a,kind,side*.496,.868-.187*j,-.714,.142,.144)
                for col in (.339,.653):
                    for row in range(3):
                        _dial(a,side*col,.899-row*.121,.05,t=.36+row)
                _bank(a,side*.332,.559,-.742,3,1)
            else:
                for u,kind in ((.569,'pfd'),(.363,'nav')):
                    o.display(a,kind,u*side,.814,-.716,.165,.169)
                    _bank(a,side*u,.679,-.742,5,1)
                    _rotary(a,side*u,.621,-.742)
                for row in range(3):
                    _dial(a,side*.736,.87-.116*row,.045,t=row+.2)
                _bank(a,side*.735,.563,-.742,3,1)
            for row in range(4 if dash else 5):
                _dial(a,side*.049,.912-row*(.094 if dash else .08),.037,-.731,.45+row*.245)
            _dial(a,side*.144,.887,.041,-.731)
            _bank(a,side*.144,.793,-.728,3,2,.022,True)
            if side<0:
                _dial(a,-.144,.712,.035,-.731)
                _rotary(a,-.144,.629,-.728)
            else:
                a.pad('charcoal',(.144,.668,-.723),(.05,.125,.021),.008)
                a.rod('alloy',(.144,.712,-.716),(.144,.644,-.656),.008)
                a.pin('bezel',.121,.644,-.656,.018,.046,0)
        if dash:
            _bank(a,0,.569,-.73,6,1)
    elif s is ATR or s.code == 'DHC8':
        # Discrete centre screen flanked by standby and landing gear panels.
        atr = s is ATR
        width, height = (.166,.221) if atr else (.1524,.2032)
        a.pad(s.fascia, (0,.737,-.76), (.43,.463,.043),.029)
        o.display(a,'eng',0,.773,-.716,width,height)
        o.display(a,'standby',-.149,.848,-.715,.068,.061)
        _rotary(a,-.149,.769,-.742,'ivory')
        _bank(a,-.149,.696,-.742,2,2,.032)
        _bank(a,.15,.855,-.742,3,1,.026,True)
        a.pad('charcoal',(.15,.782,-.74),(.057,.089,.02),.012)
        a.rod('alloy',(.15,.817,-.73),(.15,.753,-.697),.009)
        a.pin('bezel',.128,.753,-.697,.02,.044,0)
        a.pin('red',.15,.753,-.679,.008,.005)
        _dial(a,.162,.671,.026)
        for side in (-1,1):
            for u,kind in [(.31 if atr else .296,'nav'),(s.pilot,'pfd')]:
                o.display(a,kind,u*side,.773 if atr or kind=='nav' else .748,-.717,width,height)
            x = side*(s.pilot+.147)
            _dial(a,x,.852,.038)
            _rotary(a,x,.761,-.742)
            _bank(a,x,.68,-.742,2,2,.029)
            if atr:
                _bank(a,side*.752,.735,-.742,2,3,.034)
                # Separate display brightness bezels and a slim row of
                # legends along the lower instrument-panel lip.
                for j in range(4):
                    u=side*(.279+j*.092)
                    a.pin('bezel',u,.586,-.74,.016,.014)
                    a.pin('grey',u,.586,-.726,.011,.012)
                    a.box('ivory',(u,.611,-.739),(.046,.004,.005))
            else:
                a.pad('ash',(side*.425,.572,-.737),(.319,.075,.017),.012)
                _bank(a,side*.425,.572,-.729,7,1,.032)
    elif s.code == 'B717':
        # Six 8 inch DUs. The two outboard PFDs step down under the coaming.
        for side in (-1,1):
            for j, kind in enumerate(('eng','nav','pfd')):
                x = side*(.125+j*.246)
                y = .788 if j < 2 else .751
                a.pad('alloy',(x,y,-.749),(.244,.261,.027),.019)
                o.display(a,kind,x,y,-.713,.2032,.2032)
            _bank(a,side*.809,.728,-.742,3,6,.026)
            a.pad('bezel',(side*.383,.595,-.737),(.142,.056,.021),.007)
            _bank(a,side*.383,.596,-.726,4,1,.028)
            _rotary(a,side*.842,.862,-.742)
        a.pad('alloy',(0,.598,-.621),(.132,.131,.082),.013)
        o.display(a,'standby',0,.616,-.567,.078,.068)
    else:
        if o.id.startswith('rj'):
            _avro(o,a)
        else:
            _bae(o,a)
    # Outboard panels and pedal rails tie the suspended instrument shelf
    # back to the nose bulkhead.
    for side in (-1,1):
        a.pad('bay',(side*(w-.074),.279,-.872),(.143,.558,.181),.026)
        a.pad('ash',(side*(w-.075),.507,-.743),(.141,.145,.048),.011)
        _rotary(a,side*(w-.075),.51,-.719,'grey',.027)
    o.save(a, 'Flight instruments')


def _avro(o,a):
    # EuroManx EI-CPJ and Mahan Air. Two stacked flight displays at
    # each station, analogue backups and paired central engine modules.
    for side in (-1,1):
        x=side*.584
        for j,kind in enumerate(('pfd','nav')):
            y=.86-j*.164
            a.pad('bezel',(x,y,-.734),(.175,.161,.029),.013)
            o.display(a,kind,x,y,-.714,.148,.126)
            for dx in (-.077,.077):
                a.pin('alloy',x+dx,y-.067,-.715,.004,.006)
        for dx in (-.141,.141):
            for y in (.854,.711):
                _dial(a,x+side*dx,y,.052,t=dx*4)
        _bank(a,side*.829,.82,-.742,3,5,.028)
        _rotary(a,side*.833,.662,-.742,'grey',.021)
        _bank(a,side*.518,.574,-.742,6,1,.029)
    for i in range(4):
        _dial(a,-.227+i*.096,.921,.037,t=-.37+i*.11)
    for col in (-.178,-.019):
        a.pad('charcoal',(col,.752,-.735),(.147,.269,.023),.012)
        for dx in (-.034,.034):
            for j in range(4):
                x,y=col+dx,.655+.063*j
                _dial(a,x,y,.027,z=-.722,t=.62-.13*j)
                a.box('green',(x,y-.022,-.702),(.021,.004,.003))
    _bank(a,.146,.746,-.742,4,9,.026)
    a.pad('red',(.249,.839,-.716),(.021,.059,.018),.007)
    for side in (-1,1):
        _dial(a,side*.34,.847,.047)
        _dial(a,side*.34,.714,.047,t=-.65)


def _bae(o, a):
    # OY-RCW. Keep the 4 x 5 individual engine instruments and the
    # warning matrix. The two round attitude windows use the shared PFD
    # renderer behind a drilled mask as an interactive approximation.
    for side in (-1,1):
        x = side*.584
        o.display(a, 'pfd', x, .849, -.716, .116, .116)
        _annulus(a,'bezel',x,.849,-.709,-.716,.082,.058,40)
        _dial(a,x,.665,.077,t=-.48)
        for dx in (-.132,.132):
            _dial(a,x+side*dx,.825,.048,t=side*.84)
            _dial(a,x+side*dx,.683,.046,t=dx*7)
        _dial(a,side*.347,.836,.04)
        _dial(a,side*.347,.689,.043,t=-.33)
        _bank(a,side*.421,.581,-.742,5,1,.029)
        _bank(a,side*.837,.775,-.742,3,2,.032)
        _rotary(a,side*.837,.647,-.742,'grey',.022)
    for i in range(4):
        for j in range(5):
            _dial(a,-.213+.078*i,.665+j*.064,.030,t=(.62,-.28,.18,-.57,.06)[j])
            x,y=-.213+.078*i,.665+j*.064
            # Separate reference sectors and miniature lower data drums.
            a.box('ash',(x,y-.013,-.722),(.026,.009,.003))
            for v in (-.008,0,.008):
                a.box('ivory',(x+v,y-.013,-.72),(.003,.005,.002))
            for v in (1.18,1.32,1.46):
                a.box('amber' if j<3 else 'green',(x+.025*sin(v),y+.025*cos(v),-.722),
                      (.0025,.003,.003))
    _bank(a,.167,.705,-.742,5,9,.028)
    _bank(a,.172,.881,-.742,4,2,.029)
    a.pin('bezel',.274,.843,-.744,.022,.021)
    a.pad('red',(.274,.821,-.716),(.022,.058,.021),.008)


def _controls(o, s):
    from deck548 import variant, PROPS
    k=variant(o)
    a = Parts()
    for side in (-1,1):
        x = s.pilot*side
        for sign in (-1,1):
            u = x+sign*.109
            a.pad('bezel',(u,.015,-.674),(.152,.029,.478),.016,1)
            for j in range(7):
                a.box('alloy',(u,.03,-.519-.025*j),(.127,.006,.006))
            if k in PROPS:
                continue
            # Sloped rudder pedals carried on floor-mounted forks.
            for d in (-.04,.04):
                a.rod('alloy',(u+d,.024,-.867),(u+d,.16,-.683),.014)
            a.pin('chrome',u-.064,.153,-.693,.019,.128,0)
            a.loft('rubber', [[(u+v,y,z+w) for v,w in arc(.122,.044,.011,3)]
                              for y,z in [(.069,-.652),(.217,-.731),(.245,-.731)]])
            for j in range(6):
                a.box('grey',(u,.087+j*.026,-.64-j*.0139),(.113,.008,.009))
            a.pin('dark',u-.064,.241,-.729,.02,.128,0)
            for d in (-1,1):
                a.pin('alloy',u+d*.064,.241,-.729,.014,d*.007,0)
                a.pin('bezel',u+d*.071,.241,-.729,.007,d*.004,0)
            if s is ATR:
                a.box('grey',(u,.082,-.623),(.117,.018,.039))
            elif s.code=='DHC8':
                a.box('bezel',(u,.027,-.785),(.134,.025,.134))
                for j in range(4):
                    a.box('edge',(u,.042,-.838+j*.031),(.109,.006,.007))
        y = .69 if s.code == 'DHC8' else .668
        z = -.221
        mat = 'bone' if k=='sf34' else 'charcoal' if s.code in ('B717','DHC8') else 'alloy'
        a.pad('rubber',(x,.055,-.458),(.178,.104,.188),.043,1)
        a.loft(mat,[[(x+u,t,p+v) for u,v in arc(b,d,.022,4)]
                    for b,d,t,p in [(.145,.15,.067,-.458),(.126,.145,.196,-.457),
                                    (.076,.113,y-.103,-.454),(.079,.108,y+.02,-.454)]])
        # The travelling shaft is concentric with a hollow bearing. Leave
        # axial room behind the grip and in front of the solid column.
        _annulus(a,'rubber',x,y,-.308,-.41,.034,.021,24)
        g = Parts()
        g.pin('alloy',x,y,-.355,.018,.139)
        pv = (x,y,z)
        # The Q has a slim continuous crossbar and a circular centre boss.
        # Modern ATRs have a much broader shroud and chart plate, while the
        # 717 rim curves down into the paired horns outboard of the column.
        if s.code=='DHC8':
            path=[(0,0),(.108,.002),(.148,.009),(.159,.028),(.155,.056),(.136,.131),(.133,.146)]
            radii=[.021,.017,.016,.015,.014,.015,.016]
            if k=='sf34':
                path=[(0,-.011),(.073,-.019),(.106,-.013),(.127,.006),(.142,.041),(.133,.104),(.125,.123)]
            elif k=='sb20':
                path=[(0,-.012),(.079,-.023),(.122,-.021),(.139,-.009),(.144,.027),(.144,.102),(.138,.133)]
                g.pad('alloy',(x,y-.012,z+.035),(.085,.103,.016),.011)
            elif k=='f50':
                path=[(0,-.028),(.069,-.028),(.126,-.018),(.151,.005),(.166,.063),(.157,.125),(.146,.15)]
                g.pad('ivory',(x,y-.022,z+.031),(.091,.119,.022),.022)
            g.pad('charcoal',pv,(.114,.059,.062),.024)
            g.pin('alloy',x,y,z+.025,.026,.01)
            g.pin('ink',x,y,z+.035,.021,.003)
            for j in range(9):
                t = j*tau/9
                g.pin('ivory',x+.017*sin(t),y+.017*cos(t),z+.037,.0017,.002)
        else:
            if s.code=='B717':
                path=[(0,0),(.061,-.019),(.098,-.034),(.135,-.03),(.154,-.009),
                      (.164,.029),(.155,.074),(.14,.111)]
                radii=[.024,.021,.018,.017,.016,.016,.022,.023]
            elif s is ATR:
                path=[(0,-.004),(.106,-.003),(.14,.003),(.148,.02),(.146,.056),
                      (.137,.101),(.135,.128)]
                radii=[.022,.018,.016,.016,.017,.019,.019]
            else:
                path=[(0,-.016),(.105,-.016),(.161,-.007),(.179,.012),
                      (.177,.055),(.16,.101),(.149,.127)]
                radii=[.021,.019,.018,.017,.018,.021,.022]
            g.pad('charcoal',pv,(.125,.136,.064),.039)
            g.pad('bezel',(x,y-.008,z+.038),(.109,.125,.018),.011)
            g.pad('alloy',(x,y+.047,z+.05),(.091,.013,.014),.005)
            if s.code=='B717' or (s.code=='BAe146' and side<0):
                # The reference 717 carries lists on both wheels.
                g.box('ivory',(x,y-.029,z+.056),(.126,.138,.005))
                g.pad('chrome',(x,y+.044,z+.062),(.096,.017,.013),.005)
                for j in range(11):
                    g.box('grey',(x-.006,y+.024-j*.01,z+.06),(.089,.002,.002))
            for j in (-1,1):
                g.pin('chrome',x+j*.043,y-.057,z+.047,.003,.003)
        for j in (-1,1):
            pts = [(x+j*u,y+v,z+.019*i/(len(path)-1)) for i,(u,v) in enumerate(path)]
            _tube(g,'ivory' if k=='f50' else 'bezel',pts,radii)
            u,v,p = pts[-1]
            g.pad('charcoal',(u,v,p),(.044,.05,.056),.014)
            g.pin('red' if j==side else 'grey',u,v,p+.027,.008,.006)
            if j==side:
                g.box('alloy',(u,v+.025,p),(.026,.007,.022))
                for d in (-1,1):
                    g.box('rubber',(u+d*.007,v+.03,p),(.011,.009,.022))
                g.rod('charcoal',(u,v-.017,p-.013),(u-.01*j,v-.046,p-.03),.007)
        o.joint(g,'Captain' if side<0 else 'First officer','ailerons',
                pv,(0,0,1),-.72,[0,0,.042])
    o.save(a,'Control columns')


def _slope(a, sub, pos, theta):
    """Mount a module drawn face up on a raked shelf."""
    x, y, z = pos
    c, t = cos(theta), sin(theta)
    for mat,(points,tris) in sub.groups.items():
        vs, fs = a.groups[mat]
        n = len(vs)
        vs.extend((x+u,y+c*v-t*w,z+t*v+c*w) for u,v,w in points)
        fs.extend((n+i,n+j,n+k) for i,j,k in tris)


def _keyboard(a, x, y, z, rows, cols, dx, dz, mat='bezel'):
    for i in range(cols):
        u = x+(i-(cols-1)/2)*dx
        for j in range(rows):
            w = z+(j-(rows-1)/2)*dz
            a.box(mat,(u,y+.004,w),(.81*dx,.009,.8*dz))
            a.box('ivory',(u,y+.009,w),(.35*dx,.002,.15*dz))


def _cdu(a, x, z, width, length):
    # The shared screen planes must face +Z. These sloped CDUs are physical
    # static instruments, including inset glass, line-select keys and keypad.
    a.pad('charcoal',(x,.007,z),(width,.018,length),.009,1)
    a.pad('ink',(x,.016,z-length*.25),(width*.727,.003,length*.394),.008,1)
    for i in range(6):
        for sign in (-1,1):
            u = x+sign*width*.434
            w = z-length*(.41-.062*i)
            a.box('alloy',(u,.02,w),(width*.09,.009,length*.034))
            line = (.11+.035*((i+sign)%4))*width
            a.box('green' if i%3 else 'cyan',(x+sign*(width*.32-line/2),.018,w),
                  (line,.0016,.002))
    _keyboard(a,x,.016,z+length*.182,5,8,width*.113,length*.073)
    _keyboard(a,x,.016,z+length*.412,1,6,width*.145,length*.072,'alloy')


def _radial(a, mat, x, width, y, z, r, depth, t0, t1, n):
    # Facets follow a common quadrant axis. Caps are the thin ends of
    # the sector, rather than a fan through a concave profile.
    a.loft(mat,[[(x+u,y+d*cos(t),z+d*sin(t)) for u,d in
                 [(-width/2,r),(width/2,r),(width/2,r+depth),(-width/2,r+depth)]]
                for t in np.linspace(t0,t1,n+1)])


def _numeral(a, digit, y, mat):
    # Raised strokes on the aft faces of the power grips.
    for i in ('cf','acdeg','acdfg','bcdf')[digit-1]:
        if i in 'adg':
            a.box(mat,(0,y+'gda'.index(i)*.01-.01,.031),(.013,.0024,.002))
        else:
            a.box(mat,(-.006 if i in 'be' else .006,y+(.005 if i in 'bc' else -.005),.031),
                  (.0025,.01,.002))


def _pedestal(o, s):
    a = Parts()
    w = s.console
    turbo = s is ATR or s.code == 'DHC8'
    bae = s.code == 'BAe146'
    # The forward shelf and keypad rows slope down from the panel. Shorter
    # radio stack on the 146, paired CDUs and hot bus breakers on the ATR.
    a.pad('ash',(0,.213,-.062),(2*w,.426,1.403),.043,1)
    a.pad('alloy',(0,.422,-.055),(2*w-.007,.03,1.379),.024,1)
    a.loft('bay',[[(x,.42,-.763),(x,.649,-.763),(x,.643,-.726),
                    (x,.449,-.327),(x,.42,-.327)] for x in (-w,w)])
    top = Parts()
    from deck548 import variant, radio_stack
    deck=variant(o)
    top.box(s.fascia,(0,-.003,0),(2*w-.007,.012,.449))
    for sign in (-1,1):
        x = sign*(w-.083)
        if deck in ('sf34','f50','dh8a','dh8c') and (sign==1 or deck in ('sf34','dh8c')):
            radio_stack(top,x,deck)
        elif bae and not o.id.startswith('rj'):
            top.pad('bay',(x,.008,-.013),(.148,.015,.368),.009,1)
            for j in range(2):
                top.pad('ink',(x,.017,-.158+.124*j),(.121,.01,.059),.005,1)
                _keyboard(top,x,.015,-.11+.124*j,1,5,.024,.023)
            _keyboard(top,x,.015,.094,4,5,.026,.031)
        else:
            _cdu(top,x,-.028,.147,.315)
            _keyboard(top,x,.004,.164,2,6,.022,.025,'bay')
    if s is ATR:
        for i in range(3):
            top.box('charcoal',((i-1)*.045,.019,-.143),(.037,.034,.073))
            top.box('red',((i-1)*.045,.038,-.132),(.017,.01,.026))
        top.pad('alloy',(0,.013,.03),(.127,.016,.187),.009,1)
        top.pin('bezel',0,.02,-.046,.024,.023,1)
    elif deck in ('sf34','f50','sb20'):
        top.pad('bezel',(0,.011,-.022),(.109,.024,.335),.009,1)
        if deck=='sb20':
            top.pad('ink',(0,.026,-.113),(.092,.014,.066),.007,1)
            _keyboard(top,0,.026,.024,4,5,.023,.033)
        elif deck=='sf34':
            for d in (-1,1):
                top.pad('ink',(0,.031,d*.097),(.077,.019,.062),.008,1)
                for j in range(3):
                    top.box('green',((j-1)*.019,.042,d*.097),(.012,.003,.022))
            _keyboard(top,0,.025,.007,3,4,.024,.024)
        else:
            for d in (-1,1):
                top.pin('alloy',d*.026,.024,-.103,.019,.022,1)
                top.pin('bezel',d*.026,.046,-.103,.014,.007,1)
            _keyboard(top,0,.025,.026,3,5,.029,.028)
    elif s.code == 'DHC8':
        top.pad('bay',(0,.016,-.077),(.105,.025,.151),.011,1)
        top.pin('ink',0,.028,-.077,.042,.013,1)
        _keyboard(top,0,.004,.075,4,4,.024,.022)
    elif bae:
        top.pad('bezel',(0,.017,-.038),(.146,.027,.257),.011,1)
        top.box('ink',(0,.032,-.092),(.134,.006,.096))
        _keyboard(top,0,.03,.032,4,5,.024,.021,'alloy')
        for j in (-1,1):
            top.pin('bezel',j*.086,.003,.154,.023,.033,1)
            top.pin('ivory',j*.086,.036,.154,.018,.01,1)
    else:
        top.pad('bay',(0,.01,-.025),(.14,.016,.335),.008,1)
        _keyboard(top,0,.018,.005,2,4,.026,.026)
        for j in (-1,1):
            top.pin('alloy',j*.031,.016,.079,.019,.029,1)
    _slope(a,top,(0,.545,-.527),.452)
    # Separate radial tracks on a solid cam. Every handle starts just
    # outside the moving clearance of its guide, even at the end stops.
    y, z = .271, -.116
    r = .244 if not turbo else .258 if s is ATR else .276
    _radial(a,s.fascia,0,2*w-.021,y,z,r-.13,.13,-.87,.87,32)
    for side in (-1,1):
        _radial(a,'charcoal',side*(w-.021),.015,y,z,r-.091,.099,-.86,.86,32)
        if bae or s.code=='B717':
            a.pin('bezel',side*(w-.011),.393,-.061,.139,side*.028,0)
            a.pin('alloy',side*(w+.014),.393,-.061,.079,side*.007,0)
            for i in range(7):
                t = (i-3)*.37
                a.pin('ivory',side*(w+.015),.393+.119*cos(t),-.061+.119*sin(t),.007,side*.005,0)
    def slot(x, scale, t0=-.58, t1=.58):
        _radial(a,'ink',x,.021,y,z,r-.002,.003,t0,t1,22)
        for i in range(scale):
            t = t0+(t1-t0)*i/(scale-1)
            _radial(a,'ivory',x+.017,.01,y,z,r-.001,.002,t-.005,t+.005,1)

    power = Parts()
    spacing = .043 if bae else .052
    centre = -.057 if turbo else 0
    for i in range(s.engines):
        x = centre+(i-(s.engines-1)*.5)*spacing
        slot(x,8 if turbo else 6)
        length = .091 if bae else .113
        lever = Parts()
        lever.pad('alloy',(0,r+.005+length/2,0),(.014,length,.028),.004,0)
        if turbo:
            lever.pin('bezel',-.025,r+length,0,.031,.05,0)
            lever.pin('grey' if i==0 else 'charcoal',-.025,r+length,0,.022,.004,0)
        elif bae:
            lever.pad('ivory',(0,r+length,0),(.04,.053,.063),.011,0)
            lever.pad('ivory',(0,r+length-.043,.022),(.026,.019,.043),.006)
        else:
            lever.pad('bezel',(0,r+length,0),(.05,.069,.088),.022,0)
            lever.pad('charcoal',(0,r+length+.025,-.046),(.046,.038,.045),.013)
            lever.box('chrome',(0,r+length+.044,-.046),(.039,.003,.008))
        if turbo or bae:
            _numeral(lever,i+1,r+length,'bezel' if bae else 'ivory')
        else:
            lever.box('ivory',(0,r+length,.044),(.005,.017,.003))
        _slope(power,lever,(x,y,z),.231)
    o.joint(power,'Throttle','power',(0,y,z),(1,0,0),-.658)
    if turbo:
        for x in (.038,.085):
            slot(x,4)
            from deck548 import variant, PROPS
            k=variant(o)
            if k in PROPS:
                handle=Parts()
                _radial(handle,'alloy',x,.013,y,z,r+.006,.071,.251,.307,3)
                u,v=y+(r+.077)*cos(.28),z+(r+.077)*sin(.28)
                if k in ('f50','sf34'):
                    handle.pin('bezel' if k=='sf34' else 'grey',x-.019,u,v,.022,.038,0)
                    handle.pin('alloy',x-.014,u,v,.024,.002,0)
                else:
                    colour='red' if k.startswith('atr') else 'grey' if k=='sb20' else 'bezel'
                    handle.pad(colour,(x,u,v),(.038,.039,.059),.011,0)
                    handle.box('ivory',(x,u+.019,v),(.021,.002,.005))
                o.joint(handle,'Condition '+('1' if x<.06 else '2'),'pitch',(x,y,z),(1,0,0),-.402)
                continue
            # Fixed propeller condition levers with split gates.
            _radial(a,'alloy',x,.013,y,z,r,.074,.24,.318,3)
            a.pad('bezel',(x,y+(r+.074)*cos(.28),z+(r+.074)*sin(.28)),
                  (.042,.039,.061),.009,0)
        if s is ATR:
            a.pin('ink',-.147,y+r-.04,z-.041,.011,.098,1)
            a.rod('bezel',(-.147,y+r+.056,z-.041),(-.167,y+r+.094,z-.098),.014)
    for side in (-1,1):
        if side<0 and turbo:
            continue
        x = side*(w-.062)
        slot(x,5 if side>0 else 3)
        cap = Parts()
        cap.pad('alloy',(0,r+.054,0),(.011,.098,.02),.004)
        mat = ('sand' if s is ATR else 'ivory') if side>0 or bae else 'charcoal'
        if side>0:
            cap.loft(mat,[[(u,r+.094+v,t) for u,v in arc(b,d,.006,3)]
                          for t,b,d in [(-.031,.029,.019),(-.019,.052,.033),(.023,.052,.033),(.032,.037,.025)]])
        else:
            cap.pad(mat,(0,r+.097,0),(.034,.045,.061),.012)
        lever = Parts()
        _slope(lever,cap,(x,y,z),-.289)
        o.joint(lever,'Flap' if side>0 else 'Brake','flaps' if side>0 else 'spoilers',
                (x,y,z),(1,0,0),.716)
    # Trim and cut-off fittings aft of the handle sweeps.
    if s is ATR:
        for x in (-.093,.061):
            a.pin('charcoal',x,.436,.118,.02,.015,1)
            if o.id in ('atr422','atr423','atr424') and x<0:
                cap=Parts()
                cap.pin('alloy',x,.454,.118,.009,.029,1)
                cap.pad('bezel',(x,.484,.118),(.056,.019,.025),.008,1)
                cap.box('ivory',(x,.494,.118),(.037,.002,.004))
                o.joint(cap,'Aileron trim','rolltrim',(x,.454,.118),(0,1,0),.815)
                continue
            a.pin('alloy',x,.45,.118,.009,.029,1)
            a.pad('red' if x>0 else 'bezel',(x,.482,.118),(.056,.016,.024),.006)
        for i in range(7):
            a.box('ivory',(-.156+i*.05,.438,.149),(.027,.002,.005))
    elif s.code=='DHC8':
        for i in (-1,1):
            x = i*.123
            a.pad('ink',(x,.443,.165),(.029,.024,.072),.008,1)
            a.pin('alloy',x,.45,.157,.009,.023,1)
            a.pin('bezel' if i<0 else 'blue',x-.017,.474,.157,.021,.034,0)
        a.pad('bezel',(-.139,.577,-.251),(.074,.029,.037),.008)
        a.rod('alloy',(-.139,.505,-.226),(-.139,.566,-.251),.011)
        for n in range(4):
            a.rod('amber',(-.17+n*.016,.588,-.269),(-.159+n*.016,.588,-.233),.003)
    elif bae:
        for side in (-1,1):
            a.pin('bezel',side*.101,.436,.147,.016,.015,1)
            a.pin('chrome',side*.101,.45,.147,.006,.019,1)
            a.pad('rubber',(side*.101,.472,.147),(.021,.016,.036),.006)
        for j in range(5):
            a.box('green' if j==2 else 'ivory',(.006,.438,.084+.018*j),(.017,.002,.004))
    else:
        for side in (-1,1):
            x = side*.058
            a.pin('bezel',x,.435,.103,.021,.014,1)
            a.pin('chrome',x,.449,.103,.012,.021,1)
            a.pin('charcoal',x,.47,.103,.016,.014,1)
        a.pad('bezel',(0,.442,.119),(.05,.014,.055),.006,1)
        _keyboard(a,0,.449,.119,2,2,.019,.02,'amber')
    _radios(a,s)
    o.save(a,'Pedestal')


def _radios(a, s):
    for side in (-1,1):
        w = s.console
        x = side*w*.601
        if s.code == 'DHC8':
            sub = Parts()
            _cdu(sub,0,0,.15,.318)
            _slope(a,sub,(x,.437,.377),0)
        elif s.code == 'BAe146':
            a.pad('alloy',(x,.442,.298),(.176,.017,.225),.012,1)
            a.pin('bezel',x,.45,.268,.058,.021,1)
            a.pin('charcoal',x,.471,.268,.042,.023,1)
            if side<0:
                a.pad('red',(x,.453,.367),(.087,.026,.036),.013)
            _keyboard(a,x,.437,.49,3,5,.03,.034)
        elif s is ATR:
            a.pad('alloy',(x,.447,.283),(.169,.025,.23),.012,1)
            _keyboard(a,x,.459,.225,3,6,.026,.028)
            for j in range(5):
                for k in range(2):
                    a.pin('bezel',x+(j-2)*.031,.459,.31+k*.043,.011,.028,1)
            a.pin('grey',x,.437,.463,.028,.038,1)
        else:
            for j in range(3):
                p = .213+.128*j
                a.pad('alloy',(x,.444,p),(.174,.018,.119),.009,1)
                a.box('ink',(x,.454,p-.025),(.145,.008,.041))
                for i in (-1,1):
                    a.box('amber',(x+.037*i,.459,p-.025),(.041,.003,.003))
                    a.pin('ivory',x+.058*i,.453,p+.025,.019,.025,1)
    a.pad('bay',(0,.448,.375),(.091,.023,.376),.011,1)
    for j in range(4):
        a.pin('rubber',0,.459,.236+.076*j,.022,.022,1)
        a.box('ivory',(0,.482,.228+.076*j),(.003,.003,.014))


def _overhead(o,s):
    a = Parts()
    # The patterns read from the windshield towards the crew. Pushbutton
    # rows, toggles, guarded handles, round meters and rotary selectors.
    patterns = {
        'ATR600': ('tttt','bppb','pgbp','bpbb','rppg','hbbh'),
        'DHC8': ('aaaa','tggr','rttr','ppbt','gttr'),
        'BAe146': ('ttrtt','pgbgp','ttptt','rgggr','pbbbp','ttbtt','bthtb'),
        'B717': ('trtrt','ttptt','rtbtr','ppbpp','tgggt','bbtbb'),
    }
    from deck548 import variant
    banks = {'sf34':('ggtt','tppp','rtgr','pggb','ttrt'),
             'sb20':('bppt','ppgb','rppb','rbbt','gtrg'),
             'f50':('tggt','pttr','rtgb','pgrt','bpbb')}.get(variant(o),patterns[s.code])
    cols = len(banks[0])
    pitch = .152 if s.code=='DHC8' else .172 if s is ATR else .151
    span = cols*pitch
    z0 = -.714 if s.code=='B717' else -.641
    step = .179 if len(banks)<7 else .156
    length = len(banks)*step
    mid = z0+length/2
    y = s.crown-.235
    a.pad('charcoal',(0,y+.12,mid),(span+.055,.25,length+.042),.055,1)
    for side in (-1,1):
        u = side*(span/2+.089)
        a.pad(s.lining,(u,y+.144,mid),(.134,.211,length+.016),.042,1)
        a.pin('bezel',u,y+.044,z0+.13,.052,-.017,1)
        a.pin('cream',u,y+.027,z0+.13,.037,-.004,1)
        a.line('charcoal',.013,(u,y+.043,z0+.244),(u,y-.009,z0+.267),
               (u,y-.009,z0+.491),(u,y+.043,z0+.512))
    for j,row in enumerate(banks):
        z = z0+(j+.5)*step
        for i,style in enumerate(row):
            x = (i-(cols-1)/2)*pitch
            a.pad('bay' if s.code=='DHC8' else 'alloy',(x,y-.01,z),
                  (pitch-.004,.017,step-.005),.008,1)
            for sign in (-1,1):
                a.pin('bezel',x+sign*(pitch/2-.014),y-.018,z-.061,.003,-.002,1)
            a.box('ivory',(x,y-.019,z-.061),(.051,.002,.004))
            if o.id in ('atr422','atr423','atr424') and j==3 and i==2:
                a.pad('charcoal',(x,y-.027,z),(.111,.017,.132),.013,1)
                for d in (-1,1):
                    a.box('amber',(x+.041*d,y-.042,z),(.007,.017,.098))
                lever=Parts()
                lever.rod('alloy',(x,y-.049,z),(x,y-.089,z-.021),.007)
                lever.pin('bezel',x-.023,y-.093,z-.023,.012,.046,0)
                lever.box('ivory',(x,y-.105,z-.023),(.026,.002,.004))
                o.joint(lever,'Propeller brake','propbrake',(x,y-.049,z),(1,0,0),-.96)
            elif j==2 and i in (0,cols-1):
                # Leave clearance at the lips of each interactive rocker.
                a.pad('charcoal',(x,y-.024,z),(.118,.018,.104),.014,1)
                for side in (-1,1):
                    a.box('bezel',(x+side*.046,y-.054,z),(.014,.048,.052))
                    a.pin('chrome',x+side*.038,y-.061,z,.01,side*.012,0)
                b = Parts()
                pv = (x,y-.061,z)
                b.pin('alloy',x-.037,pv[1],z,.008,.074,0)
                b.pad('red' if x<0 else 'ivory',pv,(.062,.024,.074),.01,1)
                b.box('bezel' if x>0 else 'ivory',(x,y-.073,z-.017),(.033,.002,.005))
                o.joint(b,'Display power' if x<0 else 'Cabin light',
                        'display' if x<0 else 'light',pv,(1,0,0),.32)
            elif style == 'g':
                a.pin('bezel',x,y-.018,z,.054,-.014,1)
                a.pin('ink',x,y-.032,z,.047,-.003,1)
                for n in range(12):
                    t = tau*n/12
                    a.box('ivory',(x+.04*cos(t),y-.035,z+.04*sin(t)),(.004,.002,.004))
                a.rod('lamp',(x,y-.036,z),(x+.021,y-.036,z-.026),.002,6)
            elif style in 'tp':
                for k in (-1,0,1):
                    u = x+k*.043
                    a.pin('charcoal',u,y-.018,z-.026,.014,-.009,1)
                    a.rod('chrome',(u,y-.026,z-.026),(u,y-.058,z-.013),.005,8)
                    a.pin('ivory',u,y-.052,z-.014,.007,-.012,1)
                    a.box('bezel',(u,y-.025,z+.032),(.031,.014,.033))
                    a.box('amber' if k==0 else 'fog',(u,y-.033,z+.032),(.021,.002,.006))
            elif style == 'r':
                for sign in (-1,1):
                    u = x+sign*.034
                    a.pin('bezel',u,y-.017,z,.027,-.013,1)
                    a.pin('grey',u,y-.029,z,.021,-.027,1)
                    a.box('ivory',(u,y-.057,z-.009),(.005,.003,.021))
            elif style == 'h':
                a.pad('bezel',(x,y-.028,z),(.135,.022,.097),.01,1)
                a.pad('red',(x,y-.051,z),(.115,.029,.055),.011,1)
            else:
                for n in range(3):
                    for k in range(3):
                        u = x+(k-1)*.042
                        p = z+(n-1)*.04
                        a.box('bezel',(u,y-.025,p),(.034,.017,.033))
                        mat = 'amber' if style=='a' else 'green' if n==0 and k==1 else 'fog'
                        a.box(mat,(u,y-.034,p),(.022,.003,.008))
                if s is ATR:
                    a.box('green',(x,y-.02,z+.019),(.125,.003,.002))
    o.save(a,'Overhead')


def build(o, k):
    """Append the flight deck only. The caller attaches the passenger section."""
    s = TYPES[k]
    _shell(o,s)
    _panel(o,s)
    _controls(o,s)
    _pedestal(o,s)
    _overhead(o,s)
    o.view([0,1.288,.577],[0,.858,-.723],79)
    for side in (-1,1):
        o.view([side*s.pilot,1.223,.237],[side*s.pilot*.86,.793,-.724],76)
    o.view([0,1.158,.354],[0,.528,-.132],61)
    o.view([0,.928,.265],[0,s.crown-.24,-.028],84)
    if k.startswith('dh8'):
        return dict(suite='DHC-8 classic EFIS',deck='DHC8',stick=False,engines=s.engines)
    if k.startswith('atr42') and k!='atr426':
        return dict(suite='ATR classic EFIS',deck='ATR42',stick=False,engines=s.engines)
    return dict(suite=s.suite,deck=s.code,stick=False,engines=s.engines)
