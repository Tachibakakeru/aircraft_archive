"""Cubic pressure barrel and cut-outs built at actual axial stations.
The modeller passes door footprints, never rectangular masks over a solid
skin. Carry all windows and handles on their own movable leaves.
"""
from airframe_parts import *
import build_acj220 as bd

def pressure(f,tag,length,cuts,bays,cargo_angle=139,door=None,barrel=None):
    def roof(s,y,z):
        # Curved ceiling follows the upper skin in a tapered radome.
        _,low,high=bd.ring(s)
        return min(z,low+high-bd.depth(s,y)-.038)
    zones=sorted(set([0,length]+[s for _,a,b,_,_ in cuts for s in (a,b)]+
                     [s for a,b,_,_ in bays for s in (a,b)]))
    if barrel is not None:barrel.side(f,zones,cuts,bays)
    for a,b in zip(zones,zones[1:]):
        # Upper-deck doors can share a longitudinal station with a hold.
        openings=sorted((it[3],it[4]) for it in cuts if it[1]<b and it[2]>a)
        bay=next((it for it in bays if it[0]<b and it[1]>a),None)
        assert not (openings and bay) or (bd.depth((a+b)/2,bay[2]) if bay[2] else bay[3]) < openings[0][0]
        rows=bd.steps(a,b,.079 if a<5.7 else .168)
        def arc(s,lo,hi):
            w,k,t=bd.ring(s)
            def at(z):return math.acos(min(1,max(-1,(z*2-k-t)/(t-k))))
            low=at(lo) if lo else pi
            if bay and not lo:
                low=pi-math.asin(bay[2]/w) if bay[2] else at(bay[3])
            return [bd.section(s,ang,f) for ang in span(at(hi) if hi else 0,low,48)]
        starts=[None]+[top for _,top in openings]
        ends=[bottom for bottom,_ in openings]+[None]
        for lo,hi in zip(starts,ends):
            assert lo is None or hi is None or lo<hi, (a,b,openings)
            if barrel is None:strip('Pressure shell',[arc(s,lo,hi) for s in rows],'white','fuselage')
        if bay and bay[2]:
            y=f*bay[2]
            samples=span(y,0,10) if any(roof(s,y,bay[3])<bay[3] for s in rows) else (y,0)
            strip('Gear vestibule',[[bd.P(s,y,bd.depth(s,y)),*[bd.P(s,u,roof(s,u,bay[3])) for u in samples]]
                for s in rows],'bay','gear')
    for i,(a,b,w,z) in enumerate(bays):
        if not w:continue
        for s in (a,b):
            if any((s==x or s==y) and j!=i and ww>w for j,(x,y,ww,_) in enumerate(bays)):continue
            other=next((ww for j,(x,y,ww,_) in enumerate(bays) if (x==s or y==s) and j!=i),0)
            strip('Wheel bulkhead',[[bd.P(s,f*y,bd.depth(s,y)),bd.P(s,f*y,roof(s,y,z))]
                  for y in span(other,w,16)],'trim','gear')
    for s in (() if barrel is not None else (0,length)):
        strip('Cap',[[bd.section(s,t,f),bd.section(s,t,f,-bd.ring(s)[0])]
              for t in span(.001,pi-.001,18)],'steel','fuselage')
    for name,a,b,lo,hi in cuts:(door or bd.door)(name,a,b,lo,hi,f,tag,False,cargo_angle)

def window(x,z,f,w=.127,h=.183,name='Cabin window'):
    pane(name,lambda s,t,o:bd.wall(s,t,f,o),[(x-w,z-h),(x+w,z-h),(x+w,z+h),(x-w,z+h)],
         'fuselage',radius=.37,off=.021)
