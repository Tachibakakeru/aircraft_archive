"""Long-span An-72 reference wing, in metres, before tip and root fillets.

From Antonov plan and O.V. Florinskiy, An-74 Practical Aerodynamics (2007)
pp. 5–9. These are historical modelling references, not operating data.
Use spanwise distance y >= 0, station s aft from nose, height above ramp.
"""
import math

HALF=31.890/2
AREA=98.78
ROOT_CHORD=4.45
TIP_CHORD=1.47
RIB20=9.63  # plan-view estimate at the aileron break
ROOT_LE=9.10
ROOT_TE=ROOT_LE+ROOT_CHORD
INNER_SWEEP=math.tan(math.radians(18))
OUTER_SWEEP=math.tan(math.radians(16))
DROP=math.tan(math.radians(5))
# With a straight flap trailing edge and a rectangular centre section,
# the inboard trapezoid and tip must close the quoted total plan area.
# Solve 2*root*R8 + (root+c20)*(R20-R8) + (c20+tip)*(half-R20).
def plan_area(r8):
    c=ROOT_CHORD-(RIB20-r8)*INNER_SWEEP
    return 2*ROOT_CHORD*r8+(ROOT_CHORD+c)*(RIB20-r8)+(c+TIP_CHORD)*(HALF-RIB20)
def panel_break():
    lo,hi=3.,4.
    assert plan_area(lo)<AREA<plan_area(hi)
    for _ in range(42):
        mid=(lo+hi)*.5
        if plan_area(mid)<AREA:lo=mid
        else:hi=mid
    return (lo+hi)*.5
RIB8=panel_break()
BLOWN_END=RIB8+.7
MID_LE=ROOT_LE+INNER_SWEEP*(RIB20-RIB8)
TIP_LE=MID_LE+OUTER_SWEEP*(HALF-RIB20)
TIP_TE=TIP_LE+TIP_CHORD
def leading(y):
    if y<=RIB8:return ROOT_LE
    if y<=RIB20:return ROOT_LE+(y-RIB8)*INNER_SWEEP
    return MID_LE+(y-RIB20)*OUTER_SWEEP
def trailing(y):
    if y<=RIB20:return ROOT_TE
    return ROOT_TE+(TIP_TE-ROOT_TE)*(y-RIB20)/(HALF-RIB20)
def chord(y):return trailing(y)-leading(y)
def thickness(y):
    if y<=RIB8:return .147
    if y<=RIB20:return .147-.017*(y-RIB8)/(RIB20-RIB8)
    return .13-.01*(y-RIB20)/(HALF-RIB20)
def incidence(y):return math.radians(3)*(1-max(0,y-RIB8)/(HALF-RIB8))
def datum(y,s):
    # Quarter-chord height and station are photo estimates. The incidence
    # relative to the fuselage washes out over the two outer panels.
    return 3.774-max(0,y-RIB8)*DROP-(s-leading(y)-.25*chord(y))*math.tan(incidence(y))

# Absolute link deflections about the neutral chord. For a nested child
# hinge use its angle relative to the upstream panel, not the absolute one.
# Slider fractions are for display. Link values use the sister An-74 as
# a reference. The two blown panels remain aligned through both early stops.
# Positions: clean, slats extended, departure, intermediate, landing.
STOPS=(0,.22,.42,.65,1.)
SLATS=(20.,16.,12.)
CENTRE=((0,0),(0,0),(10,10),(10,10),(30,60))
OUTBOARD=((0,0,0),(9,10,12),(18,19,23),(19,25,33),(22,40,60))
def table(rows,i,parent=None):
    return [(t,math.radians(angles[i]-(angles[parent] if parent is not None else 0)))
            for t,angles in zip(STOPS,rows,strict=True)]

def check():
    y=(0.,RIB8,RIB20,HALF)
    area=sum((b-a)*(chord(a)+chord(b)) for a,b in zip(y,y[1:]))
    assert abs(area-AREA)<1e-7 and abs(chord(HALF)-TIP_CHORD)<1e-7
    assert abs(incidence(HALF))<1e-8 and RIB8<BLOWN_END<RIB20
    assert all(len(row)==3 for row in OUTBOARD) and all(len(row)==2 for row in CENTRE)
    for pos in range(len(STOPS)):
        for rows,parent in ((CENTRE,0),(OUTBOARD,1)):
            p=table(rows,parent)[pos][1]
            for i in range(len(rows[0])):
                assert abs(math.degrees(table(rows,i,parent)[pos][1]+p)-rows[pos][i])<1e-6
    print('Plan area',round(area,3),'span',2*HALF,'estimated outboard TE sweep',
          round(math.degrees(math.atan2(TIP_TE-ROOT_TE,HALF-RIB20)),3))
    for b in y:print('y,LE,TE,chord,tc,incidence,datum at 1/4',*(round(v,4) for v in
           (b,leading(b),trailing(b),chord(b),thickness(b),math.degrees(incidence(b)),datum(b,leading(b)+chord(b)*.25))))
if __name__=='__main__':check()
