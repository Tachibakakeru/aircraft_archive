"""H130 transmission installation and asymmetric Fenestron, dimensions in m.
The distributor, shaft fairing, internal duct section and blade clocking are
display approximations; no proprietary blade profile or tolerance is implied.
"""
from h130_frame import *
from h125_drive import powerhouse,rotors
FAN=P(9.638,0,1.879)
TOP=P(M,0,3.13)

def duct():
    # Shape the outer skin independently from the circular opening. On the
    # right the lip rolls into the throat. The opposite side flares aft of it.
    shape=[(0,.979),(19,.836),(41,.786),(68,.844),(98,.823),(119,.809),
           (137,.762),(151,.818),(161,.901),(174,1.023),(180,1.042),(187,1.004),
           (207,.849),(229,.752),(252,.724),(276,.718),(308,.758),(325,.821),(344,.939),(360,.979)]
    from fenestron import fenestron
    fenestron(FAN,shape,'onyx','cream',(0,31,69,111,149,180,211,249,291,329),11)

def fin():
    # Sharply swept fin with a short flat top, and a separate lower bumper.
    for name,spec,col in [
        ('Upper fin',[(2.329,8.99,10.146),(2.633,9.172,10.14),(3.372,9.57,10.491),(3.485,9.665,10.532)],'onyx'),
        ('Gold tip',[(3.485,9.665,10.532),(3.596,9.769,10.589),(3.61,10.459,10.59)],'bronze'),
        ('Keel',[(.907,9.363,9.899),(.934,9.322,9.978),(1.202,9.078,10.092),(1.329,8.928,10.165)],'onyx')]:
        foil(name,[(P(s+(e-s)*.25,0,z),e-s) for z,s,e in spec],-F,Y,col,'vstab',tc=.142)
    rail('Tail bumper',[P(8.961,0,1.238),P(9.548,0,.721),P(9.686,0,.636),P(9.785,0,.614)],.012,'silvergrey','vstab')
    for j,tag in SIDES:
        for lo,hi,col in ((.017,1.249,'onyx'),(1.249,1.365,'bronze')):
            foil('Stabiliser '+tag,[(P(8.169+.042*u,j*u,1.581),.551-.064*u) for u in span(lo,hi,9)],-F,U,col,'hstab',tc=.111)
        oval('Position light',P(8.202,j*1.339,1.582),(.028,.024,.016),'red' if j==1 else 'green','hstab')
    rod('Beacon housing',P(9.972,0,3.497),P(9.972,0,3.56),.043,'silvergrey','vstab')
    oval('Beacon',P(9.972,0,3.567),(.043,.042,.036),'flame','vstab')
    def beam(s,a,d=0):
        w,z,h=c.profile([(4.936,.371,1.413,.372),(5.448,.329,1.451,.334),(6.818,.273,1.531,.272),
                         (7.753,.223,1.581,.216),(8.586,.188,1.618,.177),(8.944,.177,1.649,.184)],s)
        return P(s,(w+d)*cos(a),z+(h+d)*sin(a))
    strip('Tail beam',[[beam(s,a) for a in span(0,tau,44)[:-1]] for s in span(4.936,8.944,41)],'onyx','fuselage',closed=True,caps=True)
    for j,tag in SIDES:
        def side(s,q,d):return beam(s,q if j>0 else pi-q,d)
        for base,col in ((-.47,'bronze'),(-.319,'vanilla')):
            strip('Tail stripe',[[side(s,q+.222*(s-5),.004) for q in span(base,base+.118,4)] for s in span(4.998,8.847,35)],col,'fuselage')
        boom_text('H130',lambda u,v:side(5.694+.934*(u if j>0 else 1-u),.184+.561*v,.006),'cream')
    for s,t in [(5.095,5.808),(5.818,6.489),(6.499,7.48),(7.491,8.849)]:
        pad('Shaft tunnel',P((s+t)/2,0,1.789),F,Y,U,(t-s)/2,.109,.081,'onyx','engine')
    for s in (5.494,6.749,8.145):
        strip('Lacing',[[beam(s+w,t,.003) for t in span(0,tau,44)[:-1]] for w in (-.006,.006)],'pewter','fuselage',closed=True)

def fit(anchors):
    rotors(False,TOP)
    # Same Arriel 2D family, raised transmission deck and deep EC130 fairings.
    def transform(s,y,z):return P(s+.05,y,z+.2)
    powerhouse(transform,'onyx','silvergrey',.079)
    for j,tag in SIDES:
        pad('Shoulder inlet',P(2.915,.321*j,2.424),F,Y,U,.185,.062,.081,'sole','engine')
        for a in span(2.81,3.03,8):
            rod('Inlet grille',P(a,j*.38,2.384),P(a,j*.38,2.461),.005,'steel','engine')
    duct()
    fin()
    anchors.update(wing=TOP,engine=P(4.241,.391,2.394),hstab=P(8.26,.894,1.59),vstab=P(9.64,.16,2.384))
