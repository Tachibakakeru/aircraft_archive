"""Static, original maintenance-view geometry, in metres. Not a cutaway.

Local coordinates are station fraction, transverse offset and height above
the propeller shaft. Keep the propeller and the lid on their own rig nodes.
"""
from math import cos, sin, tau
from mathutils import Vector
import build_dreamlifter_blender as d

PT6 = {"kodiak100","tbm910","tbm960","pc12pro","denali","m700","m500", "c208", "c208b", "kodiak900"}
DIESEL = {"archerdx", "da40", "p2010"}
SIX = {"dakota", "m350", "bonanza", "c182", "c182t", "c206", "sr22", "sr22t", "rv10"}
FOUR = {"warrior2", "arrow3", "explorer","sling2","pilot100i", "c172", "archerlx", "pa28", "da20", "sr20", "rv14", "pmentor", "slingtsi"}


def powerplant(model, x, start, end, width, axis):
    # Combine repeated hardware by material to limit browser draw calls.
    palette = dict(
        casing=(.23, .29, .34), flange=(.64, .69, .71), gasket=(.027, .038, .049),
        bronze=(.46, .24, .105), hot=(.30, .235, .195), oil=(.98, .55, .036),
        lead=(.59, .069, .025), gearbox=(.105, .25, .34), loom=(.93, .23, .033),
    )
    groups = {}
    length = end - start
    r = min(width * .706, .47)
    if model in ("da40", "p2010"):
        r *= .76  # lower cylinder head envelope beneath the sloping upper cowl

    def point(t, y, z):
        # The aft accessory section sits above the M500's stowed nose tyre.
        lift = .048 * max(0, (t-.5)/.45) if model in PT6 and model not in {"kodiak100","kodiak900","c208","c208b"} else 0
        return Vector((x(start + length*t), y*r, axis + z*r + lift))

    def solid(mat, rows):
        verts, faces = groups.setdefault(mat, ([], []))
        base = len(verts)
        verts.extend(v for row in rows for v in row)
        faces.extend(tuple(base+i for i in f) for f in d.grid_faces(len(rows), len(rows[0])))

    def tube(mat, a, b, radius, n=10):
        a, b = point(*a), point(*b)
        line = (b-a).normalized()
        u = line.orthogonal().normalized()
        v = line.cross(u)
        solid(mat, [[p + radius*r*(cos(tau*i/n)*u + sin(tau*i/n)*v)
                     for i in range(n)] for p in (a,b)])

    def pipe(mat, radius, *pts):
        for a, b in zip(pts, pts[1:]):
            tube(mat, a, b, radius)

    def casing(mat, profile, y=0, z=0):
        solid(mat, [[point(t, y+w*cos(tau*i/28), z+w*sin(tau*i/28))
                     for i in range(28)] for t, w in profile])

    def box(mat, t, y, z, dx, dy, dz):
        # Chamfered raised covers, e.g. rocker boxes and inverter lid.
        solid(mat, [[point(s, y+dy*u/2, z+dz*v/2)
                     for u,v in [(-1,-.72),(-.72,-1),(.72,-1),(1,-.72),
                                 (1,.72),(.72,1),(-.72,1),(-1,.72)]]
                    for s in (t-dx/2,t+dx/2)])

    def collar(t, w, bolts=0):
        casing("flange", [(t-.007,w-.018),(t-.004,w),(t+.004,w),(t+.007,w-.018)])
        for i in range(bolts):
            a = tau*i/bolts
            y,z = (w-.024)*cos(a), (w-.024)*sin(a)
            tube("gasket", (t-.013,y,z),(t+.013,y,z), .013, 6)

    shaft = 0 if model in {"m700","tbm910","tbm960","pc12pro","denali","da50","m500","m350","bonanza","pilot100i"} else -.022/length
    tube("flange", (shaft,0,0),(.16,0,0),.146,20)
    if model in PT6:
        # PT6A reverse flow: reduction gear and exhaust forward, intake
        # screen and accessory drive aft. The discs are outside case joints.
        casing("gearbox",[(.02,.20),(.068,.34),(.15,.385),(.21,.335)])
        casing("hot",[(.193,.32),(.254,.47),(.313,.47),(.36,.392),(.49,.456)])
        casing("casing",[(.455,.449),(.565,.455),(.655,.398),(.741,.332),(.93,.315)])
        for t,w in [(.072,.375),(.16,.394),(.24,.47),(.325,.47),(.47,.49),(.575,.47),(.706,.38)]:
            collar(t,w,16 if t in (.24,.47,.575) else 0)
        for t in (.39,.411,.432):
            casing("bronze",[(t,.452),(t+.008,.452)])
        casing("gasket",[(.752,.34),(.883,.34)])
        for i in range(28):
            a=tau*i/28
            y,z=.343*cos(a),.343*sin(a)
            tube("flange",(.753,y,z),(.882,y,z),.008)
        casing("gearbox",[(.879,.355),(.923,.355),(.956,.26)])
        for sign in (-1,1):
            pipe("hot",.14,(.272,.31*sign,0),(.27,.60*sign,-.032),(.32,.74*sign,-.11))
            casing("flange",[(.73,.093),(.76,.116),(.923,.116)],.32*sign,.265)
            pipe("lead",.023,(.13,.32*sign,.14),(.195,.505*sign,.219),
                 (.38,.55*sign,.213),(.72,.497*sign,.245),(.86,.325*sign,.29))
            for j in range(3):
                y=(.43-j*.081)*sign
                z=.306+.076*j
                pipe("bronze" if j==0 else "flange",.012,
                     (.33+.038*j,.29*sign,.24),(.37+.038*j,y,z),
                     (.64+.03*j,y,z),(.76,.25*sign,.2))
            for t in (.44,.616):
                tube("gasket",(t,.27*sign,.48),(t,.534*sign,.19),.023)
    elif model == 'da50':
        # Two banks of three cylinders below the cam covers.
        casing("gearbox",[(.035,.203),(.15,.31),(.24,.216),(.88,.197)])
        for sign in (-1,1):
            for t in (.319,.519,.719):
                tube("casing",(t,sign*.128,-.016),(t,sign*.434,.277),.145,16)
                pipe("bronze",.021,(t,0,.395),(t,sign*.168,.432),(t,sign*.342,.321))
                pipe("hot",.058,(t,sign*.468,.169),(t,sign*.591,.148),(t,sign*.56,-.061))
            tube("hot",(.315,sign*.56,-.061),(.86,sign*.56,-.061),.082)
            box("gasket",.529,sign*.419,.31,.64,.284,.095)
            box("flange",.529,sign*.419,.387,.635,.259,.081)
    elif model in DIESEL:
        # Liquid cooled inline four. Fuel rail, four feeds and charge duct.
        casing("gearbox",[(.012,.22),(.14,.365),(.20,.28)])
        box("casing",.52,0,.05,.675,.67,.77)
        box("gasket",.52,0,.446,.70,.68,.095)
        box("gearbox",.52,0,.502,.655,.55,.106)
        tube("flange",(.19,.36,.352),(.84,.36,.352),.044)
        for t in (.283,.435,.587,.739):
            pipe("bronze",.017,(t,.36,.33),(t,.36,.522),(t,.155,.578),(t,0,.535))
            pipe("flange",.065,(t,.276,.23),(t,.49,.23),(t,.53,.09))
        tube("casing",(.238,.53,.09),(.842,.53,.09),.089,16)
        pipe("gasket",.075,(.83,.53,.11),(.89,.39,.202),(.89,0,.245))
    elif model == "velise":
        # E-811 electric motor, coolant lines and high-voltage connections.
        casing("gearbox",[(.055,.218),(.135,.446),(.448,.446),(.526,.27)])
        for t in (.14,.19,.24,.29,.34,.39,.44):
            collar(t,.46)
        box("casing",.719,0,.14,.35,.84,.595)
        for i in range(6):
            box("flange",.60+.049*i,0,.44,.024,.68,.044)
        for i in range(3):
            y=.19+.085*i
            pipe("loom",.032,(.398,y,.16),(.51,y,.361),(.592,y,.32))
        # Loop the coolant return and phase leads above the motor casing.
        for idx in range(3):
            t=.255+.073*idx
            y=.32+.082*idx
            pipe("loom",.036,(t,.27,.29),(t,y,.50),(.55,y,.48),(.61,y,.255))
            tube("gasket",(.54,y,.48),(.575,y,.39),.052,12)
        # Liquid-cooled motor side: connector bank and cable strain reliefs.
        box("gearbox",.535,.68,.128,.408,.192,.356)
        for it in range(3):
            t=.403+it*.132
            tube("flange",(t,.765,.146),(t,.816,.146),.068,16)
            pipe("loom",.038,(t,.806,.146),(t,.849,.122),(t+.017,.864,.016),(t+.064,.794,-.068),(t+.11,.526,-.105))
        pipe("flange",.052,(.18,.31,.22),(.183,.48,.36),(.25,.57,.34),(.54,.57,.31))
        pipe("gasket",.052,(.54,.57,.31),(.76,.58,.28),(.76,.37,.22))
        pipe("gasket",.037,(.2,.4,0),(.48,.538,.046),(.85,.407,.12))
    else:
        assert model in SIX | FOUR, model
        count = 3 if model in SIX else 2
        rotax = model in ("pmentor","slingtsi","sling2","explorer")
        casing("gearbox",[(.02,.14),(.112,.27),(.785,.296),(.895,.227)])
        box("casing",.467,0,.087,.676,.457,.56)
        box("flange",.46,0,.37,.637,.09,.034)
        for sign in (-1,1):
            for i in range(count):
                t = (.27 if count == 3 else .327) + i*(.196 if count==3 else .276) + .023*sign
                def cylinder(mat, a, b, radius):
                    tube(mat,(t,a*sign,.045),(t,b*sign,.045),radius,16)
                cylinder("gasket",.18,.735,.175)
                for j in range(8 if rotax else 12):
                    y=.285+.036*j
                    cylinder("casing" if j%2 else "flange",y,y+.016,.207 if j<6 else .222)
                box("gearbox" if rotax else "casing",t,.749*sign,.045,.137,.20,.38)
                box("flange",t,.847*sign,.045,.119,.027,.32)
                if model in {'warrior2','dakota','arrow3'}:
                    # Exposed rocker box flange, paired pushrod shrouds
                    # and return pipes. Relative positions are illustrative.
                    for dx in (-.048,.048):
                        for dz in (-.084,.174):
                            tube("gasket",(t+dx,.859*sign,dz),(t+dx,.874*sign,dz),.012,6)
                        tube("flange",(t+dx,.19*sign,.268),(t+dx,.725*sign,.183),.021,12)
                        tube("gasket",(t+dx,.656*sign,.193),(t+dx,.701*sign,.187),.026,12)
                    pipe("bronze",.014,(t,.76*sign,-.116),(t,.71*sign,-.18),(t,.27*sign,-.195))
                    if model=='arrow3':
                        pipe("bronze",.009,(.475,0,.445),(t,.21*sign,.414),
                             (t-.01,.641*sign,.317),(t-.01,.68*sign,.194))
                for h in (-.04,.133):
                    cylinder_y=.875*sign
                    tube("gasket",(t,.84*sign,h),(t,cylinder_y,h),.026,6)
                pipe("lead",.019,(.872,.15*sign,.192),(.768,.39*sign,.35),
                     (t,.476*sign,.342),(t,.56*sign,.208))
                tube("flange",(t,.49*sign,.23),(t,.17*sign,.303),.028)
                pipe("hot",.063,(t,.645*sign,-.06),(t,.62*sign,-.225),(t+.072,.45*sign,-.29))
            tube("hot",(.31,.45*sign,-.29),(.898,.45*sign,-.29),.069)
            if model in {"m350","c182t","c206","sr22t","slingtsi"}:
                casing("hot",[(.801,.119),(.836,.162),(.908,.155),(.929,.086)],sign*.481,.019)
                pipe("flange",.061,(.85,sign*.49,.11),(.857,sign*.455,.31),(.78,sign*.16,.275))
    if model in ("m500","m350","pilot100i","bonanza"):
        for side in (-1, 1):
            for height in (-.35, .38):
                tube("flange", (.81, .205*side, .09), (.974, .64*side, height), .032)
                tube("gasket", (.951, .59*side, height*.91), (.974, .64*side, height), .057)
    if model=='arrow3':
        tube("flange",(.475,0,.34),(.475,0,.451),.081,18)
        tube("bronze",(.475,0,.451),(.475,0,.471),.052,16)
    if model in DIESEL:
        if model == "da40":
            # Upper charge hose, clamps and inspection-side oil filler.
            pipe("gasket",.105,(.25,.47,.23),(.29,.81,.335),(.36,.926,.335),(.69,.926,.335),(.76,.54,.28))
            for t in (.363,.404,.622,.667):
                tube("flange",(t,.926,.335),(t+.012,.926,.335),.116,16)
            box("gearbox",.512,1.065,.024,.407,.125,.388)
            for it in range(13):
                box("flange",.323+.031*it,1.132,.022,.009,.042,.346)
            pipe("flange",.053,(.687,.78,.27),(.666,.875,.338),(.63,.872,.433))
            tube("oil",(.63,.872,.433),(.63,.872,.502),.092,16)
            box("oil",.63,.872,.51,.064,.042,.052)
        pipe("gasket",.045,(.687,.28,.12),(.687,.726,.12),(.687,.78,.27))
        if model != "da40":tube("oil",(.687,.78,.257),(.687,.793,.318),.074,16)
        pipe("gearbox",.066,(.247,.49,.13),(.29,.74,.133),(.509,.73,.135),(.553,.52,.13))
    elif model != "velise":
        tube("gasket",(.74,.22,.155),(.735,.303,.44),.048)
        tube("oil",(.735,.303,.43),(.735,.303,.49),.066,16)
    for mat, (verts, faces) in groups.items():
        key = "Powerplant " + mat
        d.M[key] = d.c.material(key, palette[mat], .54 if mat in ("flange","casing","bronze") else .12)
        d.mesh(key, verts, faces, key, "engine")
