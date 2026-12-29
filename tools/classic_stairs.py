"""Belly air stair in a cut-out extending aft from the pressure bulkhead."""
from classic_transport import *

def stairs(bay,n,*,edging=False):
    a,b,w,roof=bay
    name='rear_stairs'
    z=bd.depth(a,0)
    shift=.043
    dz=bd.depth(b,0)-z
    # Deploy until the heel of the aft tread is just above the apron.
    angle=math.atan2(dz,b-a)+math.asin((z-.045)/math.hypot(b-a,dz))
    joint(name,P(a,0,z),(0,-1,0),angle,'stairs','fuselage')
    pos=lambda x,y,h:P(x,y,bd.depth(x,y)+h)
    xs=span(a+shift,b-shift,38)
    strip('Ventral door',[[pos(x,y,h) for h,g in [(0,1),(.031,-1)]
           for y in span(-w+.013,w-.013,24)[::g]] for x in xs],'white','fuselage',name,True,True)
    for f in (1,-1):
        y=(w-.067)*f
        edge=lambda x,h:P(x,y,bd.depth(x,0)+h)
        strip('Stringer',[[pos(x,y+u,v) for u,v in [(-.021,.021),(.021,.021),(.021,.30),(-.021,.30)]]
            for x in span(a+.071,b-.129,36)],'trim','fuselage',name,True,True)
        for x in span(a+.382,b-.543,3):
            rod('Stanchion',edge(x,.261),edge(x,.97),.018,'steel','fuselage',name)
        if edging:
            strip('Airstair edging',[[pos(x,y+f*.022,t) for t in (.094,.133)]
                for x in span(a+.105,b-.158,42)],'gold','fuselage',name)
        tube('Handrail',[edge(x,.97) for x in span(a+.273,b-.502,28)],.022,'steel','fuselage',name)
    for x in span(a+.249,b-.261,n-1):
        if edging:
            for lo,hi,mat in ((-.081,.048,'graphite'),(.056,.088,'gold')):
                strip('Step nosing',[[P(x+u*math.cos(angle),y,bd.depth(x,0)+.254+u*math.sin(angle))
                    for u in (lo,hi)] for y in (-w+.103,w-.103)],mat,'fuselage',name)
        strip('Tread',[[P(x+u*math.cos(angle),y,bd.depth(x,0)+.229+u*math.sin(angle)+v)
            for u,v in [(-.113,0),(.113,0),(.113,.022),(-.113,.022)]] for y in (-w+.066,w-.066)],
            'steel','fuselage',name,True,True)
