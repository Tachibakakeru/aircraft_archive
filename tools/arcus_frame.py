"""Arcus pure sailplane, 2013 flight manual sections 1.4 and 1.5.
Optional fixed nose wheel, one-piece canopy hinged on the right.
"""
from schempp_glider import *

class Arcus(Schempp):
    L,span,area=8.73,20.,15.59
    chord_factor=area/15.94223
    wheels=(2.826,.199,8.122,.102)
    outer_gap=.018
    plate_recess=.013
    nosewheel=(.844,.323,.094,.049)
    tailz,tailw=.682,.046
    leg=(2.596,3.543,.132,2.855,.594,104)
    deck=.874
    z0,tc,start=.897,.158,.241
    plan=[[0,2.77,0.998,0],
          [0.424,2.772,0.992,0.017],
          [3.71,2.568,0.926,0.164],
          [6.75,2.568,0.745,0.409],
          [8.604,2.707,0.606,0.636],
          [9.85,3.125,0.312,0.953],
          [10,3.415,0.138,1.393]]
    body=[(0,.025,.534,.585,.559),(.068,.089,.516,.648,.602),
          (.266,.178,.463,.768,.697),(.524,.255,.409,.898,.787),
          (.622,.272,.392,.941,.802),(.788,.303,.365,.993,.746),
          (1.051,.338,.34,1.091,.791),(1.369,.348,.321,1.174,.846),
          (1.702,.352,.311,1.231,.856),(2.036,.355,.314,1.286,.865),
          (2.298,.355,.322,1.31,.873),(2.505,.346,.343,1.305,.882),
          (2.728,.335,.362,1.288,.932),(2.844,.329,.371,1.277,.958),
          (3.155,.311,.405,1.214,.962),(3.667,.258,.482,1.111,.884),
          (4.154,.213,.548,1.004,.836),(4.823,.174,.599,.947,.779),
          (5.526,.147,.623,.919,.762),(6.212,.123,.647,.897,.758),
          (7.584,.103,.676,.858,.762),(8.217,.084,.661,.855,.762),
          (8.361,.071,.686,.838,.755)]
    def hull_and_glass(self):
        p=self.p
        self.pod(.58,2.749,8.361)
        self.side_hood(.585,2.743,.374,.886,[(.965,1.272),(1.963,2.248)],[1.153,2.366])
        self.cabin(.581,2.748,.443,.178)
        self.seat(1.439,.471,.193,.563)
        self.seat(2.303,.484,.184,.562)
        self.panel(.944,.801,.192,None,True)
        self.panel(1.905,.937,.181,None,True)
        for j in (-1,1):
            def signature(u,v):
                return self.shell(1.757+.586*(u-.5)*j,(-.367+.116*v)*j+(pi if j<0 else 0),.002)
            self.mark('Arcus',signature,'cobalt')
            # The rear controls straddle the front seat back.
            for s,w,z in [(.666,.118,.546),(1.571,.259,.639)]:
                a=p(s,j*w,z)
                strut('Rudder pedal',a-.026*Y,a+.026*Y,.015,'rubber','cockpit')
                strut('Pedal link',a-U*.029,a-U*.096-F*.083,.009,'steel','cockpit')
            strut('Frame spar',p(1.805,j*.228,.536),p(1.839,j*.318,.821),.012,'silvergrey','cockpit')
        self.anchor.update(fuselage=p(4.495,-.194,.791),cockpit=p(2.352,-.291,.984),
                           windshield=p(1.181,0,1.134))
    def wing_pair(self):
        # The first leading edge sweeps *forward*, then the third and
        # final trapezoids sweep rapidly aft toward the tall winglet.
        self.panels([(.452,3.594,27,6,3),(3.71,3.317,23,11,6),
                     (6.75,3.176,14,20,11),(8.604,3.213,10,21,10),(9.85,3.371)],
                    5.5,(2.153,3.692,lambda y:3.089-.049*(y-2.153),.039,61,.073),
                    [(.062,9.889,3.154,.302,.022),(.139,9.927,3.189,.274,.069),
                     (.212,9.95,3.221,.231,.129),(.389,9.985,3.315,.171,.308),
                     (.462,9.994,3.376,.117,.383),(.51,9.997,3.449,.035,.436)])
    def tail(self):
        fin,_=self.empennage(.797,2.164,8.375,8.421,.886,.531,.341,.297,3.099,
                              8.293,26,.417,.212,.138)
        self.paint_tail(fin,'20',.184,.206,.574)

def build(stage):
    g=Arcus(stage)
    g.hull_and_glass()
    g.wing_pair()
    g.tail()
    g.finish('arcus','Arcus / 2013 tandem glider',**g.park())
