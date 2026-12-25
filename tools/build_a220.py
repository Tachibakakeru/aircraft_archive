"""A220 commercial variants. Stations in metres aft of the nose.
Airbus ACP Issue 013, pp. 101, 142, 152–155. Use rigid offsets for the
wing box, nacelles and empennage, not an affine scale of the short jet.
"""
from contextlib import contextmanager
import sys
import build_acj220 as bd
from airframe_parts import *

# length, height in apron pose, half tail span, nose datum, wheelbase,
# inlet lip, overwing exit forward edge, rear cargo and entry forward edges.
SERIES = {
    'cs100': (34.9758,11.749,6.1322,135.2*.0254,13.0988,10.033,13.11,21.1,25.70),
    'cs300': (38.6893,11.716,6.13155,3.4016,15.2324,12.1666,15.26,24.86,29.46),
}

@contextmanager
def settings(*pairs):
    old=[(m,{k:getattr(m,k) for k in values}) for m,values in pairs]
    try:
        for m,values in pairs:vars(m).update(values)
        bd.ring.cache_clear()
        yield
    finally:
        for m,values in reversed(old):vars(m).update(values)
        bd.ring.cache_clear()

def passenger(f,tag,key,delta):
    long=key=='cs300'
    length,_,_,_,_,_,exit_x,hold,rear=SERIES[key]
    cuts=[('fore',4.805,5.60,3.047,4.949 if f==1 else 4.55),
          ('aft',rear,rear+.782,3.277,5.074 if f==1 else 4.773)]
    if f<0:
        cuts.extend([('cargo_fwd',6.512,7.615,1.775,2.608),
                     ('cargo_aft',hold,hold+1.101,1.924,2.755)])
    bd.skin(f,tag,cuts,(bd.M0+delta,bd.M1+delta),True)
    # The outer mask is an operator option. Fit it behind the panes;
    # keep the central mullion, wiper arms and side window seals visible.
    if long:
        def brow(t):
            a=.007+.032*t
            b=.049+1.26*t**.803
            return [bd.section(1.355+1.993*t,u,f,.011) for u in span(a,b,29)]
        strip('Flight deck surround',[brow(t) for t in span(0,1,45)],'ink','windshield')
    # 21 in frame rhythm with wider spacing adjacent to a Type III hatch.
    # Layouts vary with operator interior, galley and blanked windows.
    x=exit_x+.295
    def side(s,z,h):return bd.wall(s,z,f,h)
    def datum(s):return 3.956+.133*(s-5)/(rear-5)
    def rect(s,z,w,h):return [(s-w,z-h),(s+w,z-h),(s+w,z+h),(s-w,z+h)]
    z=datum(x)
    pane('Overwing hatch',side,rect(x,z-.092,.301,.54),'fuselage',color='white',radius=.16,off=.009)
    patch('Exit release',side,x-.099,x+.099,z+.291,z+.329,'steel','fuselage',off=.025,ns=5,nt=2)
    patch('Exit label',side,x-.056,x+.056,z+.355,z+.37,'coral','fuselage',off=.029,ns=4,nt=2)
    stations=span(6.477,x-.908,15 if long else 11)+[x,x+.928]+span(x+1.855,rear-.696,21 if long else 18)
    for s in stations:
        pane('Passenger window',side,rect(s,datum(s),.156,.218),'fuselage',radius=.42,
             off=.027 if s==x else .017)
    for name,a,b,z0,z1 in cuts:
        if name.startswith('cargo'):continue
        leaf=name+'_'+tag
        patch('Door placard',side,a+.293,b-.291,z1-.179,z1-.141,'coral','fuselage',leaf,off=.018,nt=2)
        patch('Scuff plate',side,a+.04,b-.04,z0+.055,z0+.095,'steel','fuselage',leaf,off=.017,nt=2)
    # Tail bands follow the true shrinking cross sections aft of the
    # pressure bulkhead rather than intersecting the tapered skin.
    start=rear+1.34
    for i,(w,mat) in enumerate([(.157,'gold'),(.032,'white'),(.332,'anthracite')]):
        def wave(s,q,h):return bd.section(s,2.86-.416*(s-start)+q,f,.012)
        patch('Aft livery',wave,start,start+6.18,0,w,mat,'fuselage',ns=64,nt=7)
        start+=w/.416+.012
    if f==1:
        for s in (9.246,17.9+delta,rear-3.12):
            top=bd.ring(s)[2]
            foil('VHF blade',[(bd.P(s,0,top-.034),.246),(bd.P(s+.128,0,top+.211),.073)],
                 (-1,0,0),(0,1,0),'white','fuselage')
        if long:
            oval('SATCOM cover',bd.P(25.14,0,bd.ring(25.14)[2]-.031), (1.01,.51,.177),'white','fuselage')
        for name,rows,mat in [('APU exhaust',[(.036,.233),(.18,.238),(.187,.208),(.12,.202)],'steel'),
                              ('APU outlet',[(.186,.211),(.187,.004)],'dark')]:
            d.revolve(name,bd.P(length-.188,0,4.674),rows,mat,'fuselage')

def build(key):
    length,top,half,nose,wb,inlet,*_=SERIES[key]
    wing=nose+wb-bd.M
    tail=length-bd.L
    bd.materials(length)
    d.M['gold']=c.material('accent',(.049,.471,.759) if key=='cs100' else (.831,.077,.068),.14)
    d.M['anthracite']=c.material('tail',(.036,.112,.353) if key=='cs100' else (.024,.051,.102),.12)
    stations=[(x+(tail if x>=22.61 else 0),*r) for x,*r in bd.ST]
    def datum(delta):
        station=lambda x:length/2-x-delta
        return settings((bd,dict(X=station)),(d,dict(X=station)),(bd.panels,dict(station_x=station)))
    with settings((bd,dict(L=length,ST=stations,N=nose)),(bd.air,dict(WIDE=False,NEO=False)),
                  (bd.panels,dict(UPDATED=True))),datum(0):
        for f,tag in bd.SIDES:passenger(f,tag,key,wing)
        bd.nose_gear()
        with datum(wing):
            for f,tag in bd.SIDES:
                bd.wing_belly(f,tag)
                bd.main_gear(f,tag)
                bd.air.wing(f,tag,bd.Wing())
                bd.pw1500(f,tag,inlet-wing)
        with datum(tail):bd.tail(top,half)
        P=bd.P
        anchors=dict(windshield=P(2.137,1.065,4.091),cockpit=P(3.41,1.488,3.995),
            fuselage=P(8.12,1.697,3.751),gear=P(nose+wb,3.84,.512),engine=P(inlet+.186,5.452,2.204),
            wing=P(16.588+wing,9.566,3.723),wingtip=P(20.36+wing,17.39,5.521),
            vstab=P(31.88+tail,0,9.79),hstab=P(32.115+tail,4.349,5.19))
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    controls=[(k,tr(*t),-1 if k in ('steer','ailerons','rudder','elevators','trim') else 0)
              for k,t in dict(bd.LABELS,trim=bd.TRIM_LABEL).items()]
    d.export_model(key,key,'SKY ARCHIVE / A220-'+key[2:]+' / Airbus ACP 013',controls,anchors,bd.demo,
        takeoff=dict(batch=429,revision=1,engines=2,wheelRadius=bd.MR*c.SCALE,takeoffFlaps=.45,
                     wheelCycleTurns=5,viewExtent=6.23,fixedGear=False,tailwheel=False,concept=False))
if __name__=='__main__':build(sys.argv[-1])
