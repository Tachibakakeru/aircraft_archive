"""Evidence-based details for the v557 reversers. See docs/reverse558.md.
All dimensions below are illustrative model-space metres, not service data.
"""
from refine_reversers557 import X, vec, np, math, pi, STEEL, GREY, BLACK, SATIN

TARGETS = ('a338', 'a339', 'an178')
FIXED_PREFIXES = ('FM ', 'Bypass bifurcation', 'Fire shield', 'Edge seal', 'Bifurcation cap',
                  'Hydraulic cylinder', 'Rod gland', 'Primary lock housing', 'Hydraulic union',
                  'Cylinder head', 'Actuator stay', 'Sync shaft sheath', 'Shaft anchor', 'Guide wear pad')
ZINC = [.63, .53, .185]
EDGE = [.43, .354, .135]
ALLOY = [.433, .481, .512]


def fm(e):
    # Photos of the *same* exhibition engine looking at either side show
    # different banks. +X nose, +Y up: right-facing intake means +Z side.
    # Preserve handedness on both installations; not a mirrored paint strip.
    e.cut(('Cascade louvre', 'Cascade rib'))
    H = e.fixed
    for fan in e.origin.values():
        o = fan + .82*X
        def arc(name, x, y, r, s, a, b, col, n=8):
            e.sector(H, 'FM '+name, o, [(x,r),(y,r),(y,s),(x,s)], col, a,b,n,True)
        for x in (1.876,2.494):
            e.sector(H, 'FM rim', o, [(x,.721),(x+.022,.721),(x+.022,.824),
                     (x+.004,.824),(x,.820)], ALLOY, n=120, closed=True)
            for t in np.arange(20)*pi/10:
                q = o-(x+.012)*X
                e.rod(H, 'FM fastener', q+.823*vec(t), q+.827*vec(t), .006, GREY, 8)
        # Blocked-out sector with two rows of three recessed panels. Opposite
        # bank stays open. The lattice consists of airfoils, not a solid tube.
        half = .243
        lo,hi = pi/2-half, pi/2+half
        arc('blind panel', 1.897,2.495,.790,.808,lo,hi,ALLOY,22)
        for x in (2.093,2.29):
            arc('panel stiffener', x,x+.009,.807,.817,lo,hi,STEEL,20)
        for a in (lo,pi/2,hi):
            arc('panel rail',1.894,2.498,.785,.822,a-.009,a+.009,STEEL,3)

        # The photographs show narrow dark channels interrupting the two
        # cascade banks. Keep these clear through the full sleeve travel.
        rail1,rail2 = hi+.039, 1.5*pi+.24
        for a in (rail1,rail2):
            arc('rail bed',1.890,2.505,.72,.76,a-.033,a+.033,BLACK,5)
            for sign in (-1,1):
                t = a+sign*.032
                arc('rail flange',1.892,2.5,.748,.829,t-.005,t+.005,ALLOY,2)
            p = o+.79*vec(a)
            for x,y,r,c in ((1.878,2.516,.012,STEEL),(1.891,1.943,.021,GREY),
                            (2.449,2.499,.021,GREY),(1.939,2.019,.015,SATIN)):
                e.rod(H,'FM rail',p-x*X,p-y*X,r,c,12)
        for a,b in ((rail2+.036,math.tau+lo-.008),(rail1+.036,rail2-.036)):
            for x in np.linspace(1.928,2.485,17):
                e.sector(H,'FM turning vane',o,
                         [(x,.725),(x-.010,.766),(x-.030,.814),(x-.023,.814),
                          (x-.001,.767),(x+.006,.725)],ZINC,a,b,64,True)
            divs = round((b-a)/.137)
            for i,t in enumerate(np.linspace(a,b,divs+1)):
                heavy = not i%4 or i==divs
                w = .008 if heavy else .004
                arc('grid web',1.895,2.497,.724,.823 if heavy else .817,t-w,t+w,
                    EDGE if heavy else ZINC,2)


def refine(e):
    assert e.k in TARGETS
    if e.k=='an178':
        fm(e)
    else:
        trent(e)
    e.m['meta']['nacelleDetail'] = 558

def trent(e):
    """Complete the stationary bifurcations, sliding guide and actuator examples.
    The rod is on the existing translating parent so there is only one stroke.
    """
    H = e.fixed
    for side,o in e.origin.items():
        slider = next(s for s in e.extra if s['id']=='reverse_'+side)
        G = slider['e']
        front = 2.858
        end = front-slider['travel'][0]*e.scale
        assert 3.47<end<3.5

        # Taper the walls onto the inner fixed fairing. The lower joint is
        # narrower than the pylon. Neither extends across the blocker path.
        for a,w in ((0,.124),(pi,.015)):
            panel = [(2.35,1.128),(2.66,1.013),(4.26,1.013),(4.71,.922),
                     (4.74,1.46),(4.52,1.61),(3.61,1.826),(2.84,1.857),(2.35,1.671)]
            e.sector(H, 'Bypass bifurcation', o, panel, STEEL, a-w,a+w,8,True)
            for sign in (-1,1):
                t = a+sign*w
                low,high = sorted([t,t+sign*.002])
                e.sector(H,'Fire shield',o,[(2.64,1.036),(4.26,1.036),
                         (4.598,.976),(4.603,1.161),(2.64,1.24)],ALLOY,low,high,2,True)
                e.sector(H,'Edge seal',o,[(2.64,1.019),(4.26,1.019),
                         (4.26,1.043),(2.64,1.043)],BLACK,low-.0006,high+.0006,2,True)
                e.sector(H,'Bifurcation cap',o,[(2.841,1.246),(4.618,1.166),
                         (4.619,1.19),(2.841,1.271)],GREY,low,high,2,True)
        for s in (-1,1):
            angle = .192*s
            R = vec(angle)
            p = o + 1.601*R
            # Real bore and annular end glands: no sealed disc across the rod.
            def tube(name, x, y, inner, outer, col):
                e.sector(H,name,p,[(x,inner),(y,inner),(y,outer),(x,outer)],
                         col,n=28,closed=True)
            tube('Hydraulic cylinder',2.061,2.845,.021,.041,STEEL)
            tube('Rod gland',2.819,2.86,.019,.047,ALLOY)
            tube('Primary lock housing',2.690,2.775,.041,.052,GREY)
            tube('Hydraulic union',2.110,2.146,.041,.045,SATIN)
            e.rod(H,'Cylinder head',p-2.047*X,p-2.071*X,.044,GREY,20)
            e.rod(G,'Chrome ram',p-2.095*X,p-2.909*X,.016,SATIN,20)
            e.rod(G,'Rod eye',p-2.885*X,p-2.933*X,.024,STEEL)
            # A radial clevis and transverse shoe tie the piston to the
            # translating cowl. They sit beside the track, under the beam.
            e.rod(G,'Crosshead',p-2.912*X,p-2.912*X+.195*R,.018,ALLOY)
            e.sector(G,'Cowl drive shoe',o,[(2.9,1.785),(2.945,1.785),
                     (2.949,1.81),(2.9,1.81)],STEEL,*sorted([s*.188,s*.259]),8,True)
            # Demonstrate the shaft run and guides, not the proprietary routing.
            for d in (2.102,2.805):
                e.sector(H,'Actuator stay',o,[(d,1.588),(d+.025,1.588),
                         (d+.025,1.616),(d,1.616)],GREY,*sorted([s*.123,s*.174]),6,True)
            for a,b in ((.219,.31),(.31,1.54),(1.54,2.88),(2.88,3.103)):
                e.sector(H,'Sync shaft sheath',o,[(2.721,1.592),(2.744,1.592),
                         (2.744,1.609),(2.721,1.609)],ALLOY,*sorted([s*a,s*b]),32,True)
                r = vec(s*b)
                e.rod(H,'Shaft anchor',o-2.732*X+1.582*r,o-2.732*X+1.724*r,.017,GREY)
            for t in (s*.248,s*(pi-.036)):
                e.sector(H,'Guide wear pad',o,[(2.86,1.758),(end-.032,1.758),
                         (end-.032,1.763),(2.86,1.763)],ALLOY,t-.008,t+.008,3,True)
                e.sector(G,'Sliding key',o,[(2.886,1.768),(3.055,1.768),
                         (3.055,1.78),(2.886,1.78)],STEEL,t-.008,t+.008,3,True)
        # Close the gap from the paired stiffeners to the aft liner.
        for joint in e.extra:
            if not joint['id'].startswith('blocker_'+side):
                continue
            pivot = np.array(joint['pv'])*e.scale
            T = np.array(joint['ax'])
            R = np.cross(T,X)
            for sign in (-1,1):
                foot = pivot+T*(sign*.086)+.036*R-.577*X
                e.rod(G,'Frame foot',foot,foot+.015*R,.009,STEEL,12)
