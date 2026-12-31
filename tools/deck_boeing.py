"""Original Boeing flight decks for the independent interior viewer.

Metres. X right, Y up, -Z forward. See models/blender/deck-boeing.md.
All instrument artwork is geometry or is provided by the site at runtime.
"""
from math import sin, cos, pi, tau
import numpy as np
from executive_interiors import Parts, arc, PALETTE


FAMILIES = {**dict.fromkeys(('b736', 'b737', 'b738', 'b739'), '737NG'),
            **dict.fromkeys(('b37m', 'b38m', 'b39m', 'b3xm'), '737MAX'),
            'b752': '757', 'b753': '757'}
SUITES = {'737NG': 'Common Display System', '737MAX': 'MAX Display System',
          '757': 'EFIS / EICAS'}
PALETTE.update(b73panel=(.145, .177, .218), b73cap=(.078, .096, .128),
               b75panel=(.255, .174, .122), b75cap=(.151, .094, .068),
               b75liner=(.501, .405, .318), fleece=(.575, .596, .615))
SIDES = (-1, 1)


def tilt(part, angle, y, z):
    """Install a locally front-facing panel, with all its face fittings."""
    c, s = cos(angle), sin(angle)
    for v, _ in part.groups.values():
        v[:] = [(x, y+c*u-s*w, z+s*u+c*w) for x, u, w in v]


def ring(a, mat, x, y, z, r, bore, length, axis=2):
    # A through-bore for the moving shaft. No hidden cap inside the sleeve.
    if length<0:
        origin=[x,y,z]
        origin[axis]+=length
        x,y,z=origin
        length=-length
    def loop(radius, d):
        u, v = (axis+1) % 3, (axis+2) % 3
        for n in range(32):
            pt = [x, y, z]
            pt[axis] += d
            pt[u] += radius*cos(tau*n/32)
            pt[v] += radius*sin(tau*n/32)
            yield pt
    a.loft(mat, [list(loop(t, d)) for t, d in
                 [(r, 0), (r, length), (bore, length), (bore, 0), (r, 0)]], False)


def dial(a, x, y, z, r, angle, attitude=False):
    a.rod('rubber', (x, y, z-.004), (x, y, z+.008), r, 28)
    a.rod('ink', (x, y, z+.007), (x, y, z+.01), r*.93, 28)
    if attitude:
        for sign, mat in zip(SIDES, ('camel', 'blue')):
            a.loft(mat, [[(x+r*.8*cos(t), y+sign*r*.8*sin(t), z+d)
                          for t in np.linspace(0, pi, 17)] for d in (.009, .0105)])
        a.box('lamp', (x, y, z+.011), (1.4*r, .002, .002))
        for j in (-2, -1, 1, 2):
            a.box('ivory', (x, y+.19*j*r, z+.011), (.5*r, .0014, .0016))
    else:
        for j in range(24):
            t = j*tau/24
            inner = .68 if j % 3 == 0 else .79
            a.rod('amber' if j in (17, 18) else 'ivory',
                  (x+inner*r*cos(t), y+inner*r*sin(t), z+.01),
                  (x+.89*r*cos(t), y+.89*r*sin(t), z+.01), .001, 5)
        a.box('alloy', (x, y-.37*r, z+.01), (r*.63, r*.18, .001))
    for t, length, mat in ((angle, .78, 'lamp'), (angle-1.8, .42, 'amber')):
        a.rod(mat, (x, y, z+.012), (x+r*length*cos(t), y+r*length*sin(t), z+.012), .0017, 7)
    a.pin('chrome', x, y, z+.008, .003, .007)


def rotary(a, x, y, z, r=.013, mat='grey'):
    a.pin('rubber', x, y, z-.004, r*1.24, .011)
    a.pin(mat, x, y, z+.006, r, .017)
    a.pin('alloy', x, y, z+.022, r*.78, .003)
    a.box('lamp', (x, y+r*.48, z+.025), (.0023, r, .0016))
    for i in range(-2, 3):
        t = .72*i
        a.box('ivory', (x+1.51*r*sin(t), y+1.51*r*cos(t), z-.001), (.002, .003, .004))


def key(a, x, y, z, w=.02, mat='charcoal', stripe='ivory'):
    a.box(mat, (x, y, z+.002), (w, w*.84, .014))
    a.box(stripe, (x, y+w*.15, z+.009), (w*.61, .002, .0015))


def shell(o, big, c, cap, liner):
    a = Parts()
    w = 1.315 if big else 1.225
    # Lower sill, top frame and crown. Each section follows its own rake.
    sill = [(0, 1.158, -1.317), (.922, 1.116, -.869),
            (w-.055, 1.012, -.038), (w, .987, .688)]
    header = [(0, 1.672, -.893), (.809, 1.662, -.578),
              (w-.213, 1.633, .043), (w-.164, 1.56, .722)]
    if big:
        sill = [(0, 1.161, -1.41), (.994, 1.103, -.942),
                (w-.077, .964, -.12), (w, 1.03, .775)]
        header = [(0, 1.728, -.942), (.879, 1.688, -.622),
                  (w-.231, 1.657, .019), (w-.199, 1.59, .795)]
    # Curved upholstery meets the outside posts and the aft pressure partition.
    for s in SIDES:
        lower = [(s*x, y, z) for x, y, z in sill]
        upper = [(s*x, y, z) for x, y, z in header]
        for j, (p, q) in enumerate(zip(lower, upper)):
            r = (.037, .051, .034, .057)[j]
            if j or s > 0:
                a.rod('rubber', p, q, r, 16)
                offset = (-s*.014 if j else 0, 0, .012)
                a.rod(liner, np.add(p, offset), np.add(q, offset), r*.94, 16)
            for t in (.16, .46, .84):
                x, y, z = (1-t)*np.asarray(p)+t*np.asarray(q)
                if j:
                    a.pin('alloy', x-s*r, y, z+.012, .004, -s*.016, 0)
            if j == 3:
                continue
            p1, q1 = lower[j+1], upper[j+1]
            for d, e in ((p, p1), (q, q1)):
                a.rod('rubber', d, e, .031, 14)
                a.rod(liner, np.add(d, (0, 0, .014)), np.add(e, (0, 0, .014)), .024, 14)
            a.loft(cap if j == 0 else liner,
                   [[(x, y, z), (x, -.012, z), (x+s*.03, -.012, z-.029),
                     (x+s*.03, y, z-.029)] for x, y, z in (p, p1)])
            # Triangular floor sectors reach the irregular front edge.
            a.loft('charcoal', [[(0, y, .25), (p[0], y, p[2]), (p1[0], y, p1[2])]
                                for y in (0, -.034)])
            a.loft(liner, [[(x, y, z), (x+s*.035, y, z-.025), (x+s*.035, 2.14, z-.025),
                            (x, 2.14, z)] for x, y, z in (q, q1)])
            a.loft(liner, [[(0, y, .3), (q[0], y, q[2]), (q1[0], y, q1[2])]
                           for y in (2.105, 2.14)])
        x, _, z = lower[-1]
        u, _, t = upper[-1]
        a.loft('charcoal', [[(0, y, .25), (x, y, z), (x, y, 1.77), (0, y, 1.77)]
                            for y in (0, -.034)])
        a.loft(liner, [[(0, y, .3), (u, y, t), (u, y, 1.77), (0, y, 1.77)]
                      for y in (2.105, 2.14)])
        a.loft(liner, [[(x+s*d, 0, z), (x+s*d, .99, z), (u+s*d, 1.62, t),
                        (u+s*d, 2.14, t), (u+s*d, 2.14, 1.78), (x+s*d, 0, 1.78)]
                       for d in (0, .04)])
        # Arched liners roll up into the ceiling above the side glass.
        # The cap fan has to originate at the square corner on both sides.
        # Start counterclockwise to avoid flipping its anchor on the right.
        angle = np.linspace(0, pi*.5, 13)
        a.loft(liner, [[(x, 2.11, z)]+[(s*(abs(x)-.30+.30*cos(t)), y+(2.11-y)*sin(t), z)
                        for t in (angle[::-1] if s>0 else angle)]
                       for x, y, z in upper[1:]+[(u, 1.62, 1.78)]])
        # Assist handles bolt into the raked header on both sides.
        start, end = [np.array(upper[0])*(1-u)+np.array(upper[1])*u for u in (.48, .76)]
        a.line('bezel', .012, start, start+(0, -.067, .039),
               end+(0, -.067, .039), end)
        # Side ledge, document bin, oxygen mask recess, tiller and interphone.
        x = s*(w-.199)
        a.pad(liner, (x, .268, .159), (.325, .536, 1.134), .045, 1)
        a.pad(cap, (x, .545, .15), (.296, .025, 1.079), .023, 1)
        a.pad('charcoal', (x, .56, -.16), (.157, .024, .197), .021, 1)
        a.line('red', .011, (x-.045, .572, -.16), (x-.045, .602, -.171),
               (x+.045, .602, -.171), (x+.045, .572, -.16))
        for j in range(4):
            a.pin('grey', x+s*.11, .553, -.22+.054*j, .011, .022, 1)
        a.pad('ink', (x, .565, .328), (.15, .022, .366), .025, 1)
        a.pad('rubber', (x, .593, .328), (.039, .036, .268), .014, 1)
        for j in SIDES:
            a.pin('rubber', x, .575, .328+.101*j, .036, .039, 1)
        if o.id in ('b37m','b3xm'):
            a.pin('ash',x,.557,.059,.063,.012,1)
            a.pin('ink',x,.569,.059,.051,.003,1)
            a.line('rubber',.004,*[(x+s*.086+.008*cos(t),.585+.009*sin(t),.038+t*.0026)
                                   for t in np.linspace(0,9*pi,66)])
        if s < 0 or big:
            hub = (s*(w-.276), .805, -.206)
            a.rod('charcoal', (s*(w-.061), .805, -.206), hub, .039)
            path = [(hub[0], hub[1]+.098*sin(t), hub[2]+.103*cos(t))
                    for t in np.linspace(-1.23, 1.23, 20)]
            grip=Parts()
            grip.line('bezel', .016, hub, *path, hub)
            o.joint(grip,('Captain tiller' if s<0 else 'First officer tiller'),'steer',hub,(-s,0,0),1.36)
        a.pad(cap, (s*.69, 1.066, 1.709), (.551, 1.167, .125), .045)
        for row in range(10):
            for col in range(9):
                a.pin('rubber', s*.69+(col-4)*.05, .72+.084*row, 1.655, .012, -.036)
        seat(a, s*c, big, cap, o.id)
    if o.id=='b3xm':
        # Lowered head-up display frame on the photographed test article.
        # Leave the combiner clear rather than painting a flight indication.
        a.pad('charcoal',(-.564,1.765,-.439),(.233,.128,.264),.025)
        a.rod('alloy',(-.564,1.717,-.461),(-.564,1.531,-.529),.018)
        border=[(-.564+dx,1.432+dy,-.517-.167*dy) for dx,dy in arc(.281,.2,.064,7)]
        a.line('ash',.006,*border,border[0])
    a.pad(liner, (0, 1.055, 1.797), (w*2, 2.16, .075), .156)
    a.pad(cap, (0, .956, 1.738), (.697, 1.935, .066), .04)
    a.pad(liner, (0, .955, 1.701), (.625, 1.855, .018), .025)
    a.pad('alloy', (.202, .975, 1.685), (.132, .028, .024), .011)
    o.save(a, 'Flight shell')


def seat(a, x, big, cap, k):
    for s in SIDES:
        u = x+s*.145
        a.pad('alloy', (u, .017, .504), (.043, .038, 1.073), .012, 1)
        a.pad('rubber', (u, .048, .37), (.061, .041, .448), .012, 1)
        for j in range(7):
            a.pin('ink', u, .034, .666+.051*j, .005, .004, 1)
    a.pad(cap, (x, .185, .374), (.351, .271, .42), .038, 1)
    a.pad('charcoal', (x, .32, .366), (.458, .084, .504), .068, 1)
    # Notched fleece cushions on the 737 leave room for the control column.
    if big:
        a.pad('fleece', (x, .391, .338), (.449, .117, .505), .055, 1, .032)
    else:
        a.pad('fleece',(x,.393,.39),(.448,.118,.396),.053,1,.031)
        for s in SIDES:
            a.pad('fleece',(x+s*.139,.4,.176),(.17,.109,.207),.047,1,.023)
    a.pin('alloy',x,.456,.297,.034,.013,1)
    a.box('rubber',(x,.47,.298),(.059,.012,.026))
    # Sculpted, slightly reclined back and the shoulder restraint guides.
    sections = [(.379, .56, .394, .113), (.51, .57, .464, .16), (.664, .616, .445, .143),
                (.89, .673, .448, .131), (1.035, .704, .447, .14), (1.095, .716, .396, .12)]
    a.loft('suede', [[(x+u, y, z+v) for u, v in arc(w, d, .042)] for y, z, w, d in sections])
    a.loft('fleece', [[(x+u, y, z-.053+v) for u, v in arc(w-.068, d*.78, .033)]
                      for y, z, w, d in sections])
    a.pad(cap, (x, .771, .727), (.398, .633, .052), .049)
    for s in SIDES:
        u = x+s*.119
        # Flat webbing over the shoulder with a separate adjuster and lock.
        a.loft('rubber',[[(x+s*d+dx,y,z+dz) for dx,dz in
                         ((-.021,0),(.021,0),(.021,.006),(-.021,.006))]
                         for d,y,z in ((.119,1.087,.621),(.119,1.039,.578),
                                       (.13,.859,.542),(.18,.513,.457))])
        a.box('rubber',(u,1.094,.683),(.043,.011,.144))
        a.pad('alloy',(u+s*.012,.83,.532),(.055,.068,.018),.008)
        a.box('charcoal',(u+s*.012,.83,.521),(.042,.036,.009))
        a.loft('charcoal',[[(x+s*d+dx,y+dy,z-s*dx) for dx,dy in
                           ((-.016,0),(.016,0),(.016,.005),(-.016,.005))]
                           for d,y,z in ((.18,.495,.459),(.163,.455,.406),(.021,.456,.301))])
        a.pad('alloy', (u+s*.061, .512, .46), (.05, .071, .023), .008)
        u = x+s*.242
        a.pin('alloy', x+s*.194, .618, .553, .042, s*.061, 0)
        a.pad(cap, (u, .652, .391), (.069, .071, .373), .025, 1)
        a.pad('suede' if big else 'fleece', (u, .687, .386), (.072, .045, .385), .026, 1, .014)
    if k in ('b37m','b3xm','b739','b39m'):
        a.pad(cap,(x,1.168,.739),(.394,.211,.136),.044,2,.023)
        a.pad('rubber',(x,1.171,.675),(.331,.172,.041),.037,2,.014)
    if k in ('b37m','b3xm'):
        a.pad('charcoal',(x,.771,.765),(.346,.389,.027),.031)
        a.box('red',(x,1.19,.811),(.155,.032,.007))
        a.box('ivory',(x,1.19,.816),(.101,.007,.004))
        a.pad('suede',(x,.642,.81),(.329,.161,.086),.042)
    if big:
        for d in SIDES:
            a.pad('b75cap',(x+.19*d,.799,.565),(.055,.417,.085),.026,0,.015)


def screen(o, a, kind, x, y, z, w, h):
    # Recessed seat bridges the flush LCD/bezel seam after quantisation.
    a.box('rubber', (x, y, z-.0018), (w+.003, h+.003, .003))
    o.display(a, kind, x, y, z, w, h)


def instruments(o, big, modern, panel, cap):
    a = Parts()
    w = .981 if big else .918
    # Rear face of instrument carrier z=-.710. A folded lip shades both ends.
    a.pad(panel, (0, .815, -.811), (2*w, .489, .202), .064)
    a.pad(cap, (0, .998, -.917), (1.658, .112, .413), .06, 1)
    a.pad('charcoal', (0, 1.091, -.839), (1.255, .104, .528), .035, 1)
    for s in SIDES:
        a.loft('charcoal', [[(s*x, y+.044, -.585), (s*x, y+.064, -.834),
                             (s*x, y-.043, -.834), (s*x, y-.048, -.585)]
                            for x, y in ((.396, 1.072), (.621, 1.067), (w-.085, 1.025), (w, .968))])
        a.pad(cap, (s*.726, 1.04, -.58), (.156, .047, .018), .007)
        for j, mat in enumerate(('amber', 'red')):
            key(a, s*(.755+j*.034), 1.039, -.567, .028, mat)
        a.pad(panel, (s*.533, .621, -.706), (.45, .088, .021), .009)
        for i in range(5):
            rotary(a, s*(.36+i*.073), .621, -.695, .013)
    if big:
        # The 757 has three columns of stacked CRTs with conventional
        # instruments on both sides of the pilot stacks, asymmetrical inboard.
        for s in SIDES:
            x = s*.555
            for y, kind in ((.925, 'pfd'), (.748, 'nav')):
                a.pad('rubber', (x, y, -.697), (.174, .176, .044), .021)
                screen(o, a, kind, x, y, -.655, .138, .134)
            for u, y, r, angle in ((.383, .92, .063, 2.8), (.383, .762, .058, 1.9),
                                    (.71, .94, .05, 2.5), (.71, .82, .047, 3.08),
                                    (.71, .706, .046, 1.35)):
                # On the captain's panel, airspeed and clock are outboard.
                xx = (-1.098+u) if s < 0 else u
                dial(a, xx, y, -.708, r, angle)
            for j in range(6):
                key(a, s*.813, .683+.038*j, -.708, .03)
            for j in range(4):
                key(a, s*(.124+.036*j), .667, -.708, .028)
        for y in (.921, .743):
            screen(o, a, 'eng', 0, y, -.66, .153, .143)
            a.pad('rubber', (0, y, -.702), (.181, .177, .054), .022)
        for i in range(3):
            dial(a, -.264, .943-.11*i, -.708, .049, .5+i, i == 0)
        for i in range(6):
            for j in range(3):
                key(a, -.195+.034*j, .788+.032*i, -.71, .028)
        rotary(a, .143, .932, -.709)
        dial(a, .134, .778, -.708, .034, 1.7)
        gear(a, .233, .845, -.71)
    elif modern:
        # Four large 15-inch displays. Central ISFD sits above the gear lever.
        # XA-MAG shows the engine page on the right. This is a crew display
        # selection, not a different MAX 8 instrument installation.
        split_side = 1 if o.id == 'b38m' else -1
        for s in SIDES:
            for x, kind in ((.555, 'pfd'), (.224, 'eng' if s == split_side else 'nav')):
                screen(o, a, kind, s*x, .829, -.685, .299, .23)
                if kind == 'eng':
                    # Two live regions behind one pane, with engines inboard.
                    engine = o.displays[-1]
                    engine['w'] = .148
                    engine['centre'][0] -= s*.075
                    o.displays.append(dict(kind='nav', w=.148, h=.23,
                                           centre=[s*(x+.075), .829, engine['centre'][2]]))
                a.pad(cap, (s*x, .829, -.714), (.33, .267, .024), .02)
            for j in range(3):
                key(a, s*(.206+.033*j), .993, -.708, .026)
        screen(o, a, 'standby', 0, .943, -.685, .064, .064)
        # MAX has a short two-position selector, fitted with its annunciator below.
        # The extra unit on the two airshow aircraft is test equipment.
        if o.id in ('b37m', 'b3xm'):
            a.pad('bezel', (0, 1.181, -.697), (.389, .082, .199), .008)
            a.box('ink', (0, 1.183, -.595), (.163, .051, .008))
            for i in range(6):
                u=(i-2.5)*.022
                for v in (-.01,.01):
                    a.box('red',(u+v*.691,1.185,-.59),(.002,.021,.004))
                    a.box('red',(u,1.185+v,-.59),(.014,.002,.004))
            for s in SIDES:
                rotary(a, s*.113, 1.181, -.597, .012, 'rubber')
                for i in range(3):
                    key(a, s*.16, 1.159+.022*i, -.597, .017)
    else:
        # NG: five across the main instrument panel and a lower centre DU.
        for s in SIDES:
            for x, kind in ((.563, 'pfd'), (.322, 'nav')):
                screen(o, a, kind, s*x, .815, -.685, .204, .202)
            dial(a, s*.76, .859, -.708, .046, 2.25)
            for j in range(2):
                rotary(a, s*(.402+j*.069), .974, -.71)
                dial(a, s*(.103+j*.162), .976, -.708, .025, .85)
            for j in range(3):
                key(a, s*(.303+.029*j), .98, -.71, .023)
        screen(o, a, 'eng', 0, .815, -.685, .198, .199)
        for i in range(3):
            dial(a, -.157, .959-.117*i, -.708, .048, 1.25+i, i == 0)
        # NG selector and OFF marking are added as a separate assembly.
        for j in range(3):
            rotary(a, -.06+.06*j, .982, -.709, .011)
    for s in SIDES:
        # Side-of-stack display source / clock controls and outer lower bank.
        for j in range(3):
            key(a, s*(.796+.03*j), .618, -.709, .023)
        a.box('bezel', (s*.846, .721, -.708), (.042, .073, .011))
        for j in range(4):
            a.box('alloy', (s*.846, .698+.016*j, -.701), (.032, .006, .006))
    # AFDS mode control panel with banked EFIS selectors on the 737.
    half = .347 if big else .307
    a.pad(panel, (0, 1.1, -.56), (2*half, .116, .078), .011)
    screen(o, a, 'mcp', 0, 1.125, -.496, half*1.89, .029)
    for j in range(14):
        x = (j-6.5)*(half/7)
        if j in ((1, 4, 7, 10) if big else (0, 3, 6, 9, 13)):
            rotary(a, x, 1.075, -.52, .013, 'bone')
        else:
            key(a, x, 1.075, -.52, .027, 'bezel', 'green' if j == 5 else 'ivory')
    for s in SIDES:
        x = s*(half+.093)
        a.pad(panel, (x, 1.1, -.564), (.179, .111, .075), .012)
        if big:
            for j in SIDES:
                a.box('ink', (x+j*.043, 1.123, -.524), (.067, .025, .006))
                rotary(a, x+j*.052, 1.076, -.526, .016, 'bone')
            key(a, x, 1.079, -.526, .026)
        else:
            for j in SIDES:
                rotary(a, x+j*.053, 1.118, -.526, .012, 'rubber')
                rotary(a, x+j*.022, 1.096, -.526, .01)
            for j in range(7):
                key(a, x+(j-3)*.022, 1.064, -.526, .016)
    o.save(a, 'Flight instruments')


def gear(a, x, y, z, scale=1):
    a.pad('bezel', (x, y, z), (.039, .162*scale, .012), .016)
    a.rod('alloy', (x, y-.039, z), (x, y-.055, z+.059), .008)
    a.pin('rubber', x-.022, y-.055, z+.059, .017, .044, 0)
    for s in SIDES:
        a.pin('alloy',x+s*.022,y-.055,z+.059,.011,s*.004,0)
        a.pin('charcoal',x+s*.026,y-.055,z+.059,.005,s*.002,0)
    for dx, dy in ((0, .132), (-.017, .106), (.017, .106)):
        key(a, x+dx, y+dy*scale, z, .021, 'rubber', 'green')


def wheel(o, a, s, c, big, cap):
    x = s*c
    # Floor-mounted columns. The wheel spindle slides inside an open-ended
    # bearing. The column terminates at the outside of that bearing.
    a.pin('bezel', x, -.003, -.295, .102, .057, 1)
    a.pin(cap, x, .052, -.295, .079, .182, 1)
    y, z = (.719 if big else .758), -.22
    a.rod(cap, (x, .174, -.295), (x, y-.052, -.391), .044)
    a.pin('charcoal', x, .089, -.295, .081, .029, 1)
    if o.id in ('b37m','b3xm'):
        a.pin('orange',x,.117,-.295,.082,.117,1)
        for level in (.122,.198,.226):
            a.pin('alloy',x,level,-.295,.083,.005,1)
    ring(a, 'charcoal', x, y, -.476, .061, .028, .137)
    ring(a, 'alloy', x, y, -.35, .044, .027, .02)
    b = Parts()
    b.pin('alloy', x, y, -.463, .023, .246)
    b.pin('rubber', x, y, z-.057, .056, .09)
    b.pad('rubber', (x, y-.011, z+.011), (.104, .129, .059), .027)
    for hand in SIDES:
        # Variable-section curved horn with separate trim rocker and trigger.
        rows = []
        for dx, dy, dz, r in ((.018, -.047, .017, .024), (.079, -.056, .016, .018),
                              (.127, -.056, .011, .016), (.144, -.053, .012, .016),
                              (.156, -.042, .014, .016), (.163, -.021, .015, .016),
                              (.169, .033, .01, .018), (.166, .07, -.004, .021),
                              (.158, .095, -.017, .024), (.155, .115, -.021, .022)):
            t = min(pi*.5, max(0, (dx-.128)/.034*pi*.5)) if dy < -.02 else pi*.5
            rows.append([(x+hand*(dx-r*sin(t)*cos(v)), y+dy+r*cos(t)*cos(v),
                          z+dz+r*1.22*sin(v)) for v in np.arange(14)*tau/14])
        b.loft('bezel', rows)
        u = x+hand*.156
        b.pad('charcoal', (u, y+.106, z-.012), (.049, .054, .053), .014)
        if hand == s:
            b.pin('red', u-hand*.004, y+.062, z+.007, .009, -hand*.032, 0)
            for i in SIDES:
                key(b, u+i*.01, y+.106, z+.014, .017, 'grey')
        else:
            b.pin('rubber', u, y+.106, z+.012, .02, .007)
    # Centre checklist and clip. Linework only, no airline branding.
    b.pad('charcoal', (x, y+.012, z+.045), (.096, .208, .017), .012)
    b.pad('alloy', (x, y+.106, z+.056), (.084, .024, .015), .007)
    paper = o.id in ('b738', 'b752') and s < 0
    if o.id == 'b752' and s > 0:
        b.pad('orange', (x, y+.03, z+.058), (.188, .109, .005), .004)
        b.box('charcoal', (x, y+.043, z+.061), (.11, .003, .002))
    b.box('ivory' if paper else 'rubber', (x, y+.003, z+.055), (.085, .177, .004))
    for i in range(16):
        b.box('alloy' if paper else 'grey', (x-.005, y+.077-i*.009, z+.057),
              (.048 if i%4 == 3 else .066, .0026, .001))
    b.pin('amber', x+.033, y-.078, z+.055, .006, .006)
    o.joint(b, 'Captain wheel' if s < 0 else 'First officer wheel', 'ailerons',
            (x, y, z), (0, 0, 1), -1.12, (0, 0, .048))
    # Rudder pedal arms and ribbed, inclined brake faces under the panel.
    for hand in SIDES:
        u = x+hand*.103
        a.pad('charcoal',(u,.011,-.459),(.15,.022,.343),.03,1)
        for j in range(8):
            a.box('alloy',(u,.023,-.359-.021*j),(.126,.006,.009))
        a.pin('charcoal', u, -.003, -.638, .035, .072 if not big else .12, 1)
        fixed=a
        if not big:a=Parts()
        a.rod('alloy', (u, .098, -.638), (u, .184, -.556), .023)
        a.pin('charcoal', u-.07, .184, -.556, .019, .14, 0)
        a.loft('rubber', [[(u+dx, h, d+v) for dx, v in arc(.118, .035, .009)]
                          for h, d in ((.101, -.509), (.187, -.544), (.277, -.594))])
        for j in range(7):
            a.box('alloy', (u, .123+j*.022, -.5-j*.011), (.105, .007, .012))
        a.pin('rubber',u-.064,.277,-.589,.016,.128,0)
        for d in SIDES:
            a.pin('alloy',u+.064*d,.277,-.589,.009,.005*d,0)
        if not big:
            o.pedal(a,x,hand,(u,.098,-.638),.214)
            a=fixed


def cdu(o, a, s, x, panel, cap):
    # Keep screen vertical for the runtime texture. Keyboard sweeps down
    # and aft into the throttle stand rather than floating above the levers.
    x *= s
    a.pad(cap, (x, .582, -.661), (.163, .148, .158), .012)
    screen(o, a, 'keys', x, .59, -.56, .101, .079)
    for side in SIDES:
        for j in range(6):
            key(a, x+side*.071, .625-j*.014, -.581, .011)
    keys = Parts()
    keys.pad(panel, (x, 0, -.023), (.163, .196, .046), .013)
    for j in range(8):
        for i in range(8):
            u = x+(i-3.5)*.018
            v = .078-.022*j
            if i < 3 and j > 3:
                keys.pin('rubber', u, v, -.002, .007, .01)
                keys.box('ivory', (u, v, .008), (.003, .003, .001))
            else:
                key(keys, u, v, 0, .015, 'bezel' if j > 1 else 'charcoal')
    tilt(keys, -1.105, .486, -.484)
    for mat, (v, f) in keys.groups.items():
        points, faces = a.groups[mat]
        faces.extend(tuple(len(points)+n for n in tri) for tri in f)
        points.extend(v)


def levers(o, a, big, cap, modern):
    # Separate sector plates run on both sides of each machined slot.
    # The common fixed spindle passes through the bores in moving hubs.
    y, z = .448, -.145
    a.pin('alloy', -.159, y, z, .007, .318, 0)
    for lo, hi in ((-.158, -.128), (-.105, -.052), (-.027, .027),
                   (.052, .105), (.128, .158)):
        a.loft(cap, [[(x, .37, z-.222), (x, .37, z+.222)]+
                     [(x, y+.092*cos(t), z+.222*sin(t)) for t in np.linspace(1.54, -1.54, 26)]
                     for x in (lo, hi)])
    for s in SIDES:
        # Tick marks and detents sit on the arched quadrant surface.
        for j in range((6 if big else 9) if s > 0 else 5):
            t = -.75+1.5*j/((5 if big else 8) if s > 0 else 4)
            a.box('ivory', (s*.141, y+.092*cos(t), z+.222*sin(t)), (.018, .004, .005))
        if big:
            a.pad(cap, (s*.223, .406, -.166), (.126, .122, .433), .018, 1)
            for j in range(2):
                a.pad('charcoal', (s*.22, .469, -.303+.107*j), (.108, .014, .096), .009, 1)
                for i in SIDES:
                    a.pin('bone', s*.22+i*.026, .475, -.312+.107*j, .013, .027, 1)
            a.box('ink', (s*.214, .47, -.04), (.051, .012, .121))
            for j in range(8):
                a.box('green', (s*.22, .477, -.084+.012*j), (.016, .002, .003))
        else:
            # NG and MAX manual trim wheels with paired witness segments.
            fixed,a=a,Parts()
            x = s*.18
            a.rod('rubber', (s*.16, y, z), (s*.196, y, z), .141, 48)
            ring(a, 'bezel', s*.166, y, z, .154, .131, s*.032, 0)
            for shift in (0, pi):
                a.loft('ivory', [[(x+s*d, y+r*cos(t), z+r*sin(t))
                                  for d, r in ((-.015, .151), (.019, .151), (.019, .155), (-.015, .155))]
                                 for t in np.linspace(.72+shift, .99+shift, 7)])
            o.joint(a,'Port trim wheel' if s<0 else 'Starboard trim wheel','trim',(x,y,z),(1,0,0),-2.85)
            a=fixed
        # Lower face of the quadrant: fuel controls differ on MAX.
        x = s*.043
        a.pin('rubber', x, .449, .042, .018, .045)
        if modern or big:
            a.pin('alloy', x, .449, .083, .007, .029)
            a.pin('bezel', x, .449, .11, .015, .019)
        else:
            a.pad('charcoal', (x, .438, .096), (.018, .061, .025), .006)
            a.pad('ivory', (x, .408, .096), (.043, .019, .023), .006)
    # Paired thrust levers, reverse levers and disconnect buttons move as a unit.
    b = Parts()
    for s in SIDES:
        x = .0395*s
        ring(b, 'alloy', x-.009, y, z, .025, .0086, .018, 0)
        b.loft('alloy', [[(x+u, y+dy, z+dz+v) for u, v in arc(.016, depth, .003, 3)]
                         for dy, dz, depth in ((.017, .004, .025), (.114, .031, .048),
                                               (.173, .05, .047), (.209, .059, .035))])
        b.pin('bone', x-.036, y+.2, z+.055, .026, .072, 0)
        b.pin('alloy', x+s*.035, y+.2, z+.055, .017, s*.008, 0)
        b.pin('rubber', x+s*.042, y+.2, z+.055, .01, s*.006, 0)
        b.rod('charcoal', (x, y+.157, z+.026), (x-s*.015, y+.223, z-.029), .01)
        b.pin('bone', x-s*.015-.021, y+.223, z-.029, .016, .042, 0)
        for n in range(1 if s < 0 else 2):
            b.box('charcoal', (x+.008*n, y+.201, z+.081), (.003, .013, .002))
    o.joint(b, 'Throttle', 'power', (0, y, z), (1, 0, 0), -.68)
    for s in SIDES:
        x = .1165*s
        b = Parts()
        ring(b, 'alloy', x-.008, y, z, .022, .0086, .016, 0)
        b.rod('alloy', (x, y+.014, z-.006), (x, y+.185, z-.091), .0075)
        if s < 0:
            b.rod('ivory', (x, y+.17, z-.084), (x, y+.244, z-.118), .013)
            b.box('rubber', (x, y+.215, z-.092), (.006, .012, .006))
        else:
            b.pad('bone', (x, y+.182, z-.088), (.049, .027, .037), .009)
            b.box('charcoal', (x, y+.184, z-.07), (.031, .004, .002))
        o.joint(b, 'Flap' if s > 0 else 'Brake', 'flaps' if s > 0 else 'spoilers',
                (x, y, z), (1, 0, 0), .94 if s > 0 else .83)


def pedestal(o, big, modern, panel, cap, c):
    a = Parts()
    if big:
        a.pad(cap, (0, .19, .027), (.548, .38, 1.515), .048, 1)
    else:
        a.pad(cap, (0,.14,.027),(.396,.28,1.515),.04,1)
        a.pad(cap, (0,.329,.027),(.315,.102,1.513),.023,1)
    a.pad(panel, (0, .238, -.56), (.569, .476, .357), .037, 1)
    for s in SIDES:
        wheel(o, a, s, c, big, cap)
        cdu(o, a, s, .19 if not modern else .182, panel, cap)
    if big:
        a.pad(panel, (0, .508, -.621), (.211, .263, .196), .012)
        for s in SIDES:
            rotary(a, s*.065, .601, -.523, .012, 'bone')
        a.pad('ink', (0, .514, -.519), (.158, .098, .018), .008)
    elif modern:
        a.pad(panel, (0, .517, -.622), (.199, .272, .195), .014)
        for s in SIDES:
            for i in range(2):
                rotary(a, s*.064, .61-.045*i, -.524, .011)
            for j in range(3):
                key(a, s*(.023+.027*j), .53, -.524)
        dial(a, 0, .583, -.524, .031, 2.44)
    else:
        a.pad(panel, (0, .526, -.635), (.224, .298, .188), .016)
        screen(o, a, 'eng', 0, .56, -.521, .183, .18)
    levers(o, a, big, cap, modern)
    # Three-channel aft radio rack and audio panels. The 757 centre lane
    # carries a separate keypad and trim.
    a.pad(cap, (0, .242, .453), (.565 if big else .517, .483, .708), .041, 1)
    a.pad(panel, (0, .483, .451), (.555 if big else .507, .022, .671), .018, 1)
    if not big:
        a.pad('charcoal', (0, .497, .157), (.351, .027, .084), .011, 1)
        for i in range(3):
            x = (i-1)*.114
            a.pin('bezel', x, .509, .157, .014, .035, 1)
            a.pad('red', (x, .549, .157), (.031, .026, .068), .007, 1)
            a.box('lamp', (x, .562, .157), (.009, .002, .027))
    for i in range(3):
        x = (i-1)*(.177 if big else .163)
        rows = 6 if big else 5
        for j in range(rows):
            z = (.181 if big else .26)+j*.098
            a.pad(cap, (x, .499, z), (.17 if big else .157, .015, .094), .008, 1)
            if i == 1 and big and j in (1, 2):
                for h in range(4):
                    for k in range(7):
                        a.box('rubber', (x+.019*(k-3), .511, z+.02*(h-1.5)), (.016, .012, .017))
                continue
            if i != 1 and j == (3 if big else 2):
                for h in range(7):
                    u = x+.021*(h-3)
                    a.box('rubber', (u, .513, z-.024), (.016, .016, .026))
                    for v in (0, .025):
                        a.pin('grey', u, .506, z+v, .006, .019, 1)
                continue
            for s in SIDES:
                u = x+s*.037
                if j < 2 and i != 1:
                    a.box('ink', (u, .508, z-.021), (.061, .006, .024))
                    for k in range(5):
                        a.box('amber', (u+(k-2)*.01, .511, z-.021), (.005, .002, .01))
                else:
                    a.box('bezel', (u, .511, z-.022), (.034, .012, .024))
                    a.box('ivory', (u, .5175, z-.024), (.019, .003, .003))
                a.pin('alloy', u, .505, z+.021, .014, .013, 1)
                a.pin('bone' if big else 'grey', u, .517, z+.021, .011, .019, 1)
    o.save(a, 'Pedestal')


def overhead(o, big, modern, panel, cap):
    a = Parts()
    angle = 1.36 if big else 1.298
    oy, oz = (1.866, -.069) if big else (1.836, -.082)
    width = .979 if big else .865
    a.pad('charcoal', (0, .03, -.063), (width, 1.17, .103), .039)
    a.loft(cap, [[(x, -.538, -.049), (x, .593, -.049), (x, .55, -.209),
                  (x, -.646, -.496)] for x in (-width*.475, width*.475)])
    # The aft breaker rack is wider on the brown deck. Forward overhead
    # includes electrical, bleed, pressurisation and lighting groups.
    n = 6 if big else 5
    step = (width-.04)/n
    banks = (('ksggsk', 'ssktgs', 'ktsttk', 'sstgks', 'kksssk') if big else
             ('kskgk', 'stskg', 'sttts', 'skkss', 'tkkgs'))
    for j, row in enumerate(banks):
        y = -.299+j*.145
        for i, code in enumerate(row):
            x = (i-(n-1)/2)*step
            a.pad(panel, (x, y, -.006), (step-.006, .143, .016), .006)
            for s in SIDES:
                a.pin('alloy', x+s*(step*.5-.011), y+.06, 0., .0036, .004)
            if code == 'g':
                dial(a, x, y+.016, .004, .042, .46+i)
                for u in SIDES:
                    key(a, x+u*.03, y-.047, .002, .023)
                continue
            if code == 't':
                a.box('ink', (x, y+.033, .004), (.115, .044, .006))
                for k in range(7):
                    a.box('green' if k != 3 else 'amber', (x+.014*(k-3), y+.033, .007),
                          (.006, .016, .002))
            count = 2 if code == 'k' else 3
            for k in range(count):
                u = x+(k-(count-1)/2)*.043
                if code != 't':
                    key(a, u, y+.037, .003, .03, 'rubber', 'amber' if i == 2 and j == 1 else 'grey')
                if code == 'k':
                    rotary(a, u, y-.021, .003, .014, 'bone')
                else:
                    a.pin('charcoal', u, y-.023, .002, .011, .008)
                    a.rod('chrome', (u, y-.023, .009), (u, y-.032, .041), .004)
                    a.pin('red' if j == 2 and i == 1 else 'bone', u, y-.031, .032, .007, .015)
                a.box('ivory', (u, y-.054, .002), (.021, .002, .002))
    a.pad(panel, (0, -.45, -.004), (width-.036, .148, .023), .009)
    for s in SIDES:
        for j in range(5 if modern else 6):
            x = s*(.029+.042*j)
            if j == 2:
                rotary(a, x, -.441, .008, .014, 'bone')
                continue
            a.pin('chrome', x, -.441, .006, .006, .036)
            a.pad('bone', (x, -.441, .043), (.019, .027, .017), .005)
            a.box('ivory', (x, -.49, .008), (.022, .003, .002))
        # Viewer power / light controls on two bearing cheeks.
        x = .326*s
        y = -.443
        a.pad('bezel', (x, y, .011), (.095, .109, .015), .009)
        for sign in SIDES:
            a.pad('alloy', (x+sign*.035, y, .031), (.01, .05, .033), .005)
        a.pin('chrome', x-.036, y, .04, .004, .072, 0)
        b = Parts()
        ring(b, 'rubber', x-.027, y, .04, .011, .0053, .054, 0)
        b.pad('red' if s < 0 else 'lamp', (x, y, .059), (.051, .05, .021), .007)
        b.box('ivory' if s < 0 else 'charcoal', (x, y-.009, .07), (.029, .004, .002))
        tilt(b, angle, oy, oz)
        pivot = (x, oy+cos(angle)*y-sin(angle)*.04, oz+sin(angle)*y+cos(angle)*.04)
        o.joint(b, 'Display power' if s < 0 else 'Cabin light',
                'display' if s < 0 else 'light', pivot, (1, 0, 0), -.52)
    for i in range(3 if big else 4):
        x = (i-(1 if big else 1.5))*(.305 if big else .202)
        a.pad(cap, (x, .477, -.003), (.298 if big else .195, .207, .022), .012)
        for j in range(4):
            for k in range(10 if big else 6):
                u = x+.028*(k-(4.5 if big else 2.5))
                a.pin('rubber', u, .407+j*.046, .007, .009, .014)
                a.box('grey', (u, .425+j*.046, .008), (.017, .004, .001))
    tilt(a, angle, oy, oz)
    o.save(a, 'Overhead')


def build(o, k):
    """Populate the deck only. The caller owns the cabin and serialisation."""
    family = FAMILIES[k]
    big, modern = family == '757', family == '737MAX'
    panel, cap, liner = ('b75panel', 'b75cap', 'b75liner') if big else ('b73panel', 'b73cap', 'fog')
    c = .589 if big else .558
    shell(o, big, c, cap, liner)
    instruments(o, big, modern, panel, cap)
    pedestal(o, big, modern, panel, cap, c)
    overhead(o, big, modern, panel, cap)
    o.view([0, 1.283, .764], [0, .897, -.583], 77)
    for s in SIDES:
        o.view([s*c, 1.269, .342], [s*c*.83, .874, -.656], 72)
    o.view([0, 1.328, .523], [0, .489, -.092], 69)
    o.view([0, .992, .232], [0, 1.816, -.13], 78)
    return dict(suite=SUITES[family], deck=family, stick=False, engines=2)
