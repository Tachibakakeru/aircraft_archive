"""Independent upper passenger deck exhibits, metres, nose -Z. See wide-upper.md."""
from math import sin, cos, pi
from airliner_interiors import Parts, PALETTE, arc

PALETTE.update(udcloth=(.265,.255,.30), udleather=(.117,.108,.115),
               udcopper=(.55,.19,.051), udtin=(.42,.442,.463),
               udlinen=(.84,.79,.66), udteal=(.037,.245,.266),
               udclay=(.386,.16,.109), udoat=(.47,.376,.27),
               udsky=(.69,.878,1), udlcd=(.013,.032,.064))
FRONT = 20.06
SIDES = (-1, 1)


def _save(o, a, name, stations):
    # Same static instance format as Airliner.repeat, using only Interior storage.
    first = len(o.meshes)
    o.save(a, 'Annex '+name)
    for mesh in o.meshes[first:]:
        mesh['repeatZ'] = stations


def _soft(a, m, x, y, z, w, h, d, r=.024, bevel=.005):
    """Four rings for close furniture, two for thin face plates."""
    b = min(bevel, .32*d, .65*r)
    rings = [(-d/2,b), (b-d/2,0), (d/2-b,0), (d/2,b)] if b else [(-d/2,0),(d/2,0)]
    count = 3 if b and r>.029 else 2
    a.loft(m,[[(x+u,y+v,z+t) for u,v in arc(w-2*j,h-2*j,r-j,count)] for t,j in rings])


def _strip(a, m, xy, l, r):
    a.loft(m,[[(x,y,z) for x,y in xy] for z in (l,r)])


def _panels(a, m, contours, side):
    # An annular sheet in Z,Y. Wind towards the room, including the returns.
    v,f = a.groups[m]
    for i,ring in enumerate(contours):
        k = len(v)
        v.extend(ring)
        if not i:
            continue
        n = len(ring)
        for j in range(n):
            p,q = k+j,k+(j+1)%n
            for tri in ((p-n,q-n,q),(p-n,q,p)):
                f.append(tri if side>0 else tri[::-1])


def _liner(o,k,rows,end,door):
    sq, neo = k=='a380', k=='b748'
    w,h = (2.90,2.23) if sq else (1.855,2.04 if neo else 2.01)
    # Straight segment for inclined reveal, lower tumblehome and faceted crown.
    slope = .27 if sq else .345
    wy = 1.127 if sq else 1.074
    def wall(y):
        return w-(y-.68)*slope
    a = Parts()
    mid = (FRONT+end)/2
    span = end-FRONT
    top = wall(1.47)
    crown = [(top,1.47),(top-.098,1.633),(top-.26,1.806),
             (top-.49,h-.102),(top-.75,h-.033),(0,h)]
    profile = [(w-.054,0),(w,.43),(w,.68)]+crown
    loop = profile+[(-x,y) for x,y in reversed(profile[:-1])]
    for z,t in ((FRONT,-.052),(end,.052)):
        _strip(a,'liner',loop,z,z+t)
    for s in SIDES:
        for chain in [profile[:3],crown]:
            for (x,y),(xx,yy) in zip(chain,chain[1:]):
                dx,dy = (.04,0) if yy-y>x-xx else (0,.04)
                _strip(a,'liner',[(s*p,q) for p,q in
                     [(x,y),(xx,yy),(xx+dx,yy+dy),(x+dx,y+dy)]],FRONT,end)
    # Each break is a solid panel instead of a window hidden behind an exit.
    z0 = FRONT+.15
    runs = [(z0,end-1.46,12)] if sq else [
        (z0,door-.53,3 if neo else 6),(door+.53,end-1.25,15 if neo else 9)]
    last = FRONT
    for l,r,n in runs+[(end,end,0)]:
        for s in SIDES:
            _strip(a,'liner',[(s*(wall(y)+dx),y) for y,dx in
                [(.68,0),(1.47,0),(1.47,.05),(.68,.05)]],last,l)
        if not n:
            break
        last = r
        pitch = (r-l)/n
        ww,hh,rad = (.255,.369,.122) if sq else (
            (.246,.348,.096) if neo else (.233,.325,.084))
        b = Parts()
        for s in SIDES:
            def rim(g,d):
                return [(s*(wall(wy+y)+d),wy+y,z)
                        for z,y in arc(ww+g,hh+g,rad+.4*g,5)]
            # Exact square corners on the panel perimeter, oval at the mouth.
            outer=[(s*wall(y),y,z) for z,y in
                   [(pitch/2,1.47),(-pitch/2,1.47),(-pitch/2,.68),(pitch/2,.68)]
                   for _ in range(5)]
            _panels(b,'shell',[outer,rim(.134,0),rim(.083,-.012),rim(.054,-.01)],s)
            _panels(b,'pearl',[rim(.054,-.01),rim(.012,.043)],s)
            _panels(b,'alloy',[rim(.012,.043),rim(0,.051),rim(0,.075)],s)
            # Continue the seal through the inclined outer return. Leave
            # a genuine aperture on the upper level as on the main deck.
            _panels(b,'bezel',[rim(0,.075),rim(.015,.087),rim(.042,.092)],s)
            b.box('pearl',(s*(wall(wy+hh/2)+.024),wy+hh/2,0),(.041,.019,.077))
            b.rod('pearl',(s*w,.68,-pitch/2),(s*top,1.47,-pitch/2),.0025,5)
        _save(o,b,'port bank '+str(n),[l+(i+.5)*pitch for i in range(n)])

    # Low, separately lidded bins following the shoulder under each window.
    x = 2.54 if sq else 1.565
    for s in SIDES:
        for l,r,n in runs:
            a.box('shell',(s*(w+x)/2,.311,(l+r)/2),(w-x,.622,r-l))
            for i in range(n):
                d = (r-l)/n
                z = l+(i+.5)*d
                a.box('liner',(s*((x+w)/2-.008),.636,z),(w-x+.016,.028,d-.008))
                a.box('fog',(s*(x+.025),.651,z),(.042,.003,.102))
                a.box('shell',(s*(x+.017),.653,z),(.023,.004,.087))
                # The visible edge of each lid has a recessed lever and
                # two outboard hinge knuckles, clear of the window reveal.
                a.box('udtin',(s*(x+.035),.656,z),(.022,.003,.061))
                for side in SIDES:
                    a.rod('alloy',(s*(w-.054),.651,z+.281*side*d-.043),
                          (s*(w-.054),.651,z+.281*side*d+.043),.006,8)
                if i%3==1:
                    for j in range(8):
                        a.box('fog',(s*(x-.002),.265+j*.023,z),(.005,.009,.212))
        u = 1.257 if sq else 0
        for edge in SIDES:
            if not sq and edge<0:
                continue
            p = s*(u+edge*(.247 if sq else .284))
            a.box('stitch',(p,.002,mid),(.022,.004,span))
            a.box('champagne',(p,.005,mid),(.005,.002,span))
    if not sq:
        for s in SIDES:
            # Upper escape hatch with separate coaming, observation port and lever.
            for m,width,dx in [('fog',.94,.018),('shell',.888,.037)]:
                _strip(a,m,[(s*(wall(y)-dx+t),y) for y,t in
                    [(.68,0),(1.47,0),(1.47,.024),(.68,.024)]],door-width/2,door+width/2)
            a.box('shell',(s*(w-.056),.34,door),(.078,.68,.89))
            a.pin('alloy',s*(wall(1.22)-.021),1.22,door,.095,-s*.057,0)
            a.pin('udsky',s*(wall(1.22)-.078),1.22,door,.071,-s*.007,0)
            a.line('alloy',.02,(s*(wall(.87)-.049),.87,door-.15),
                   (s*(wall(.87)-.11),.87,door-.12),(s*(wall(.87)-.11),.87,door+.14))
            a.box('red',(s*(wall(.87)-.112),.87,door+.116),(.048,.043,.067))
    o.save(a,'Annex hull')
    _ceiling(o,k,h,end,rows)


def _ceiling(o,k,h,end,rows):
    sq,neo = k=='a380',k=='b748'
    a = Parts()
    n = round((end-FRONT)/(1.37 if neo else 1.55))
    d = (end-FRONT)/n
    for s in SIDES:
        if sq:
            shape = [(2.53,1.57),(2.33,1.501),(1.84,1.54),(1.765,1.58),
                     (1.705,1.72),(1.693,1.95),(1.803,2.04),(2.09,2.04)]
            center = [(0,1.682),(.695,1.682),(.815,1.727),(.91,1.92),
                      (.901,2.104),(0,2.104)]
            _strip(a,'shell',[(s*x,y) for x,y in center],-d/2+.005,d/2-.005)
            a.box('fog',(s*.835,1.771,0),(.026,.044,.171))
            a.box('chrome',(s*.848,1.77,0),(.018,.018,.14))
            a.box('warm',(s*1.28,2.161,0),(.38,.081,d-.011))
        elif neo:
            shape = [(1.575,1.479),(1.289,1.452),(.954,1.493),(.873,1.54),
                     (.759,1.681),(.721,1.797),(.761,1.913),(1.131,1.913)]
        else:
            shape = [(1.534,1.51),(.985,1.489),(.86,1.519),(.802,1.59),
                     (.787,1.856),(.845,1.919),(1.131,1.919)]
        _strip(a,'shell' if neo else 'liner',[(s*x,y) for x,y in shape],
               -d/2+.005,d/2-.005)
        x = 1.744 if sq else .813 if neo else .799
        a.box('fog',(s*x,1.633,0),(.03,.046,.199))
        a.box('chrome',(s*(x-.019),1.63,0),(.018,.021,.161))
        a.box('cream' if not neo else 'glow',(s*(1.616 if sq else .641),h-.082,0),
              (.107,.114,d-.005))
        if not sq:
            a.box('pearl',(s*.557,h-.085,0),(.033,.094,d))
    if not sq:
        a.box('liner',(0,h-.025,0),(1.108,.062,d-.009))
        if neo:
            a.box('glow',(0,h-.06,0),(.24,.011,d-.024))
    _save(o,a,'bins',[FRONT+d*(i+.5) for i in range(n)])
    a = Parts()
    for s in SIDES:
        for x,y in ([(2.085,1.50),(.589,1.662)] if sq else
                     [(1.146,1.446 if neo else 1.466)]):
            a.box('pearl',(s*x,y+.011,-.135),(.233,.068,.42))
            for j in SIDES:
                for m,r,z in [('alloy',.039,-.19),('lamp',.026,-.19),('bay',.027,-.075)]:
                    a.rod(m,(s*x+j*.049,y-.015,z),
                          (s*x+j*.049,y-(.029 if m=='lamp' else .025),z),r,7)
            for i in range(5):
                a.box('fog',(s*x,y-.024,-.318+i*.014),(.141,.004,.007))
    _save(o,a,'reading',[*rows])


def _screen(a,x,y,z,w,h):
    _soft(a,'bezel',x,y,z,w,h,.016,.013,0)
    a.box('udlcd',(x,y,z+.009),(w-.018,h-.018,.004))
    # Standby flight arc, horizon and playback position in relief.
    for i in range(4):
        a.box('udteal' if i!=2 else 'cream',
              (x+(.15*i-.226)*w,y+h*(.108,.194,.218,.146)[i],z+.012),
              (.115*w,.035*h,.002))
    a.box('blue',(x,y-.19*h,z+.012),(w-.021,h*.012,.002))
    a.box('cyan',(x-w*.193,y-h*.325,z+.012),(w*.398,.004,.002))
    a.box('pearl',(x+w*.155,y-h*.325,z+.012),(w*.29,.002,.002))


def _economy(o,rows):
    a = Parts()
    for s in SIDES:
        for group,base in enumerate((0,1.51)):
            fabric = 'udoat' if group else 'udteal'
            for j in range(2):
                x = s*(base+.245+.49*j)
                a.box('alloy',(x,.338,-.196),(.406,.065,.396))
                a.box('alloy',(x,.19,-.117),(.042,.318,.129))
                a.box('charcoal',(x,.033,-.161),(.058,.064,.418))
                _soft(a,fabric,x,.415,-.207,.443,.108,.473,.041,.025)
                # Sloped squab, padded cheeks, separate antimacassar.
                a.loft(fabric,[[(x+u,y,z+v) for u,v in arc(w,d,.041,3)]
                       for y,w,d,z in [(.43,.44,.127,-.04),(.61,.448,.143,-.039),
                       (1.044,.44,.106,.031),(1.143,.391,.088,.043)]])
                _soft(a,'udclay' if group else 'udteal',x,1.069,-.033,.376,.207,.101,.061,.023)
                for e in SIDES:
                    _soft(a,fabric,x+e*.171,1.061,-.072,.065,.176,.089,.029,0)
                _soft(a,'udlinen',x,1.126,-.087,.262,.119,.018,.021,0)
                a.box('udlinen',(x,1.167,.004),(.262,.043,.164))
                _soft(a,'shell',x,.875,.075,.409,.525,.071,.051)
                _soft(a,'udlinen',x,1.115,.113,.263,.069,.011,.015,0)
                _screen(a,x,.982,.117,.271,.169)
                a.box('fog',(x-.056,.863,.116),(.163,.029,.012))
                for i in range(4):
                    a.box('bezel',(x-.104+.03*i,.864,.123),(.016,.008,.004))
                a.rod('fog',(x+.114,.858,.111),(x+.114,.858,.119),.037,8)
                a.rod('shell',(x+.114,.858,.119),(x+.114,.858,.124),.029,8)
                _soft(a,'pearl',x,.714,.119,.366,.207,.026,.018,0)
                _soft(a,'shell',x,.714,.133,.352,.193,.008,.015,0)
                a.box('alloy',(x,.815,.142),(.057,.027,.016))
                a.box('udlinen',(x,.553,.098),(.228,.123,.018))
                a.box('red',(x,.592,.109),(.147,.012,.005))
                _soft(a,fabric,x,.482,.115,.371,.175,.038,.025,0)
                a.box('udleather',(x,.568,.135),(.357,.012,.012))
            for j in range(3):
                if base==0 and s<0 and j==0:
                    continue
                x = s*(base+j*.49)
                a.box('alloy',(x,.481,-.082),(.043,.248,.096))
                _soft(a,'suede',x,.62,-.175,.052,.058,.417,.018,0)
                a.box('fog',(x,.651,-.302),(.034,.004,.113))
    _save(o,a,'Kris seating',rows)


def _business(o,rows,neo):
    # The two shoulders fan out relative to the common split ottoman.
    for s in SIDES:
        a = Parts()
        c = s*.909
        for hand in SIDES:
            x = c+hand*.342
            b = Parts()
            b.box('navyseat',(x,.211,-.151),(.47,.408,.548))
            _soft(b,'udcloth',x,.45,-.239,.474,.141,.531,.058,.032)
            _soft(b,'udcloth',x,.389,-.521,.444,.218,.089,.033,.021)
            b.loft('udcloth',[[(x+u,y,z+v) for u,v in arc(w,d,.064,4)]
                for y,w,d,z in [(.428,.435,.169,-.027),(.609,.472,.202,-.049),
                               (.851,.473,.139,-.017),(1.136,.454,.126,.03)]])
            _soft(b,'udcloth',x,1.153,-.034,.462,.259,.181,.078,.045)
            for e in SIDES:
                _soft(b,'udtin',x+e*.198,1.18,-.076,.045,.158,.077,.018,.012)
            _soft(b,'ivory',x,1.205,-.126,.249,.155,.015,.041,0)
            _soft(b,'ivory',x,1.272,-.057,.249,.033,.165,.012,0)
            b.box('udleather',(x,.925,-.087),(.279,.007,.007))
            # Sculpted silver cocoon with a separate pressed top rail.
            b.loft('udtin',[[(x+u,y,z+v) for u,v in arc(w,d,.059,4)]
                   for y,w,d,z in [(.312,.501,.22,.116),(.977,.506,.198,.119),
                                   (1.136,.478,.135,.111)]])
            _soft(b,'udleather',x,1.142,.106,.485,.034,.147,.015,.008)
            _soft(b,'chrome',x,.929,.207,.465,.379,.139,.046,.019)
            _screen(b,x,.942,.28,.374,.231)
            b.box('alloy',(x,.777,.278),(.166,.01,.009))
            _soft(b,'navyseat',x,.574,.211,.461,.319,.079,.031,.011)
            b.box('ivory',(x,.665,.255),(.288,.084,.009))
            b.box('udcopper',(x,.692,.261),(.144,.009,.005))
            _soft(b,'udtin',x,.535,.256,.455,.243,.063,.024)
            b.box('udleather',(x,.399,.231),(.421,.036,.145))
            angle = hand*(.148 if neo else .137)
            for m,(vs,fs) in b.groups.items():
                v,f = a.groups[m]
                k = len(v)
                v.extend((x+(u-x)*cos(angle)+z*sin(angle),y,
                          z*cos(angle)-(u-x)*sin(angle)) for u,y,z in vs)
                f.extend((i+k,j+k,l+k) for i,j,l in fs)
            # Outboard arm ends short of the passage into the seat pair.
            p = c+hand*.596
            a.box('udtin',(p,.367,-.142),(.054,.547,.48))
            _soft(a,'udleather',p,.66,-.173,.067,.064,.532,.028,.012)
        _soft(a,'udcopper',c,.789,.014,.304,.55,.107,.044,.016)
        _soft(a,'udleather',c,.861,.082,.302,.449,.066,.04)
        a.box('udleather',(c,1.068,.022),(.319,.032,.145))
        a.box('ivory',(c,.918,-.042),(.158,.021,.006))
        a.box('udleather',(c,.379,-.299),(.175,.59,.659))
        for e in SIDES:
            x = c+e*.044
            a.box('alloy',(x,.686,-.288),(.085,.028,.61))
            a.box('bezel',(x,.702,-.436),(.059,.006,.201))
            for i in range(5):
                a.box('udcopper' if i%2 else 'chrome',(x,.707,-.5+.032*i),(.034,.006,.016))
        _soft(a,'navyseat',c,.223,.283,.444,.26,.352,.035)
        _soft(a,'udleather',c,.361,.329,.453,.086,.414,.036,.018)
        _soft(a,'udleather',c,.539,.319,.029,.316,.391,.012)
        _save(o,a,'K pair' if s>0 else 'A pair',rows if neo or s>0 else rows[:-1])


def _ends(o,k,end,door):
    sq = k=='a380'
    a = Parts()
    z = FRONT
    for x in ([-1.257,1.257] if sq else [0]):
        _soft(a,'fog',x,.968,z+.034,.814,1.929,.065,.07)
        if sq:
            for i in range(16):
                a.rod('navyseat' if i%2 else 'atlantic',
                      (x+(i-7.5)*.047,.051,z+.078),(x+(i-7.5)*.047,1.89,z+.078),.031,7)
        else:
            _soft(a,'shell',x,.951,z+.079,.742,1.863,.041,.044)
            a.box('alloy',(.245,1.034,z+.122),(.122,.035,.054))
            a.box('bay',(0,1.507,z+.105),(.173,.098,.014))
            a.box('chrome',(0,1.503,z+.113),(.098,.009,.006))
        a.box('lamp',(x,1.949,z+.068),(.26,.055,.038))
        a.box('green',(x,1.947,z+.088),(.149,.022,.005))
    if sq:
        _soft(a,'udteal',0,.856,z+.071,1.592,1.694,.134,.16)
        for x in [-2.04,-.443,.443,2.04]:
            _soft(a,'shell',x,1.054,z+.156,.525,.376,.103,.047)
            _screen(a,x,1.062,z+.21,.408,.254)
        for x in (-1.257,1.257):
            for i in range(-3,4):
                a.box('slate',(x+i*.063,.001,z+3.73),(.012,.002,7.46))
    else:
        for s in SIDES:
            for station in (z+.19,door+.62):
                x = s*.909
                _soft(a,'udtin',x,.581,station,1.19,1.156,.129,.083)
                _soft(a,'navyseat',x,.253,station+.118,.694,.453,.262,.068)
                _soft(a,'udleather',x,.409,station+.21,.633,.084,.267,.035)
                for e in SIDES:
                    _screen(a,x+e*.304,.931,station+.078,.407,.242)
            a.box('lamp',(s*.652,1.81,door),(.039,.084,.294))
            a.box('red',(s*.629,1.81,door),(.008,.021,.144))
    o.save(a,'Annex bulkheads')

    # Boxed stair return. Narrowing and turning treads on the Airbus, straight
    # run to port alongside the galley on the two Boeings.
    a = Parts()
    w = 2.90 if sq else 1.855
    cx = 0 if sq else -.886
    r = .516 if sq else .435
    top = end-(1.337 if sq else .921 if k=='b748' else 2.45)
    a.box('runner',(0,-.024,(FRONT+top)/2),(2*w,.048,top-FRONT))
    for s in SIDES:
        x = cx+s*r
        size = w-s*x
        a.box('runner',(x+s*size/2,-.024,(top+end)/2),(size,.048,end-top))
        a.box('liner',(x+s*.036,.096,(top+end)/2),(.072,1.962,end-top))
        a.line('alloy',.031,(x,1.071,end-.052),(x,1.097,top+.055),
               (x,.935,top+.03),(x-s*.035,.255,end-.059))
    a.box('bay',(cx,-.404,end-.017),(2*r,.91,.034))
    a.box('bay',(cx,-.421,top+.007),(2*r,.85,.014))
    def edge(i,t):
        fan = .131*t*sin(pi*i/5) if sq else 0
        return top+i*min(end-top,1.37)/5+fan
    for i in range(5):
        y = -.158*(i+1)
        a.loft('slate',[[(cx+t*r,b,edge(i+j,t))
                         for t,j in [(-1,0),(1,0),(1,1),(-1,1)]] for b in (-.872,y)])
        a.line('champagne',.009,*[(cx+t*r,y,edge(i,t))
                                  for t in SIDES])
    if k=='b744':
        a.box('bay',(cx,-.81,end-.54),(2*r,.086,1.08))
        _soft(a,'liner',cx,.759,end-.464,.84,1.521,.916,.072)
    for x in ([-1.612,1.612] if sq else [.927]):
        _soft(a,'fog',x,.729,end-.179,1.096,1.45,.354,.076)
        for e in SIDES:
            for i in range(3):
                _soft(a,'liner',x+.255*e,.272+i*.45,end-.369,.488,.42,.044,.027,0)
                a.box('alloy',(x+.255*e,.388+i*.45,end-.399),(.138,.043,.023))
    o.save(a,'Annex stair')


def build(o,k):
    """Append two forward-looking views after the main section's eleven."""
    if k=='a380':
        rows = [21.054+.813*i for i in range(8)]
        end,door = 28.91,None
        _economy(o,rows)
        aisle,eye = -1.257,-2.245
        seat = rows[5]-.164
    elif k in ('b744','b748'):
        neo = k=='b748'
        split = 1 if neo else 2
        start,pitch,gap = (21.245,1.626,.949) if neo else (21.377,1.576,1.079)
        rows = [start+pitch*i+(gap if i>=split else 0) for i in range(6 if neo else 5)]
        end,door = rows[-1]+1.60,rows[split-1]+.872
        _business(o,rows,neo)
        aisle,eye = 0,1.229 if neo else -1.229
        seat = rows[-1 if neo else -2]-.194
    else:
        raise ValueError(k)
    _liner(o,k,rows,end,door)
    _ends(o,k,end,door)
    o.view([aisle,1.427,end-.493],[aisle,1.081,FRONT+1.108],76)
    if k=='a380':
        o.view([eye,1.142,seat],[eye-.101,1.029,seat-.49],78)
        return [('上層走道','Upper aisle','上階通路'),('上層經濟艙','Upper economy','上階エコノミー')]
    o.view([eye,1.184,seat],[1.22 if neo else -1.211,.928,seat-.939],77)
    return [('上層走道','Upper aisle','上階通路'),('上層商務艙','Upper business','上階ビジネス')]
