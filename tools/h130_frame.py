"""EC130 T2 / Airbus H130. Own cabin and empennage stations.
Coordinates are inferred from Airbus GRB rev 1 pp.4/13/16, brochures and
the front/overhead photos. Do not scale the narrower AS350 cabin.
"""
from h125_frame import (QA,F,Y,U,quad,sheet,glazed,edge,sill,facing,hang,
                        badge,hold_box,rail,pad,boom_text,SIDES,init)
from airframe_parts import *
from functools import lru_cache

D,R,H,M=12.64,5.345,3.61,3.385
def P(s,y,z):return Vector((D/2-R+M-s,y,z))
def setup(stage):
    init(stage,D)
    for k,v in dict(onyx=(.046,.055,.076),bronze=(.672,.416,.136),vanilla=(.987,.825,.502),
        cream=(.923,.914,.858),leather=(.623,.218,.063),pewter=(.244,.263,.313)).items():
        d.M[k]=c.material(k,v,.38 if k in ('bronze','onyx') else .08)
    d.M['tint'].diffuse_color[3]=.43
    d.M['tint'].node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.43

BODY=[(0,.016,1.067,1.092,2),(.049,.29,.947,1.268,2.04),(.182,.497,.861,1.455,2.134),
      (.387,.687,.774,1.639,2.215),(.712,.834,.708,1.871,2.383),(1.136,.941,.653,2.101,2.48),
      (1.432,.981,.603,2.209,2.571),(1.924,1.011,.572,2.335,2.71),
      (2.35,1.015,.56,2.409,2.77),(2.874,1.009,.58,2.381,2.836),
      (3.486,.954,.644,2.282,2.783),(4.012,.81,.751,2.126,2.59),
      (4.366,.706,.835,1.992,2.375),(4.92,.455,1.003,1.871,2.11),(5.218,.384,1.047,1.771,2)]
@lru_cache(maxsize=4096)
def section(s):return c.profile(BODY,s)
def point(s,t,j,e=0):
    w,z,h,n=section(s)
    y=max(0,1-abs(sin(t))**n)**(1/n) if abs(t)<pi/2-.000001 else 0
    return P(s,j*(w+e)*y,(z+h)/2+((h-z)/2+e)*sin(t))
def surface(j,a,b,lo,hi):
    def fn(u,v,d=0):
        t=lo+(hi-lo)*v
        start=a(t) if callable(a) else a
        end=b(t) if callable(b) else b
        return point(start+(end-start)*u,t,j,d)
    return fn
def chine(fn,key=None):
    for base,width,col in ((.182,.017,'bronze'),(.211,.021,'vanilla')):
        def stroke(u,v):
            e=fn(u,.5).x
            return fn(u,base+width*v+.016*e,.005)
        sheet('Coachline',stroke,col,'fuselage',key,24,2)

def pod(j,tag):
    low,high=-.768,.75
    # The panorama extends to the pilot's feet, with a teardrop at
    # the lower end of the centre post. No separate roof skylights.
    start=lambda t:facing(.676,1.279,low,high,t)
    sep=lambda t:facing(1.609,1.944,low,high,t)
    end=lambda t:facing(2.583,2.861,low,high,t)
    lead=lambda t:facing(.143,.041,-.188,1.526,t)
    for l,h in [(-pi/2,low),(low,-.166),(-.166,pi/2)]:
        sheet('Nose sill',surface(j,0,lead,l,h),'onyx',nu=15,nv=27)
    sheet('Nose keel',surface(j,lead,start,-pi/2,low),'onyx',nu=19,nv=23)
    glazed('Footlight',surface(j,lead,start,low,-.166),[(.037,.264),(.901,.049),(.982,.889),(.052,.974)],'onyx',r=.231)
    def main(u,v,d=0):
        t=-.166+v*(pi/2+.166)
        if t>high:
            x=(t-high)/(pi/2-high)
            t=high+(pi/2-high)*(1-(1-x)**1.49*(1+.49*x))
        a=lead(t)
        b=start(t)+.675*max(0,t-high)
        return point(a+(b-a)*u,t,j,d)
    glazed('Windscreen',main,[(.044,.015),(.973,.032),(.982,.989),(.011,.99)],'onyx',r=.151)
    rail('Sill brace',edge(main,.03,.009,.978,.024,d=.004),.012,'sole','windshield')
    rail('Wiper arm',edge(main,.157,.854,.692,.647,d=.031),.006,'silvergrey','windshield')
    rail('Wiper blade',edge(main,.449,.724,.869,.576,d=.014),.008,'sole','windshield')
    def crown(u,v):
        t=high+v*(pi/2-high)
        a=start(t)+.675*(t-high)
        return point(a+(end(t)-a)*u,t,j)
    sheet('Roof cap',crown,'onyx',nu=29,nv=28)
    # EC130 T2 has a separate front door and a rear slider on either side.
    for a,b,crew in [(start,sep,True),(sep,end,False)]:
        part='cockpit' if crew else 'fuselage'
        key=('pilot_' if crew else 'passenger_')+tag
        sheet('Deck',surface(j,a,b,-pi/2,low),'onyx',nu=14,nv=19)
        margin=surface(j,a,b,low,high)
        sill(margin,'Aperture '+key,part,None)
        def window(u,v,d=0):
            if crew:v+=.056*max(0,1-u/.153)**2*max(0,1-v/.145)**2
            return margin(.019+.962*u,.016+.968*v,d)
        if crew:hang(window,key,j,'crew_door',angle=64)
        else:
            track='runner_'+tag
            slide(track,'cabin_doors','fuselage',(0,j*.187,0),motion=[(0,0),(.19,1),(1,1)])
            rod('Carriage '+tag,window(.888,.063,-.069),window(.942,.063,-.069),.011,'steel','fuselage',track)
            slide(key,'cabin_doors','fuselage',(-1.015,0,0),track,motion=[(0,0),(.21,0),(1,1)])
            for t in (low-.029,high+.03):
                rail('Rail '+tag,[point(s,t,j,.016) for s in span(end(t),end(t)+1.074,26)],.013,'pewter','fuselage')
        sill(window,'Door trim '+key,part,key)
        pts=[(.051,.324),(.941,.441),(.961,.942),(.044,.916)] if crew else [(.038,.435),(.96,.579),(.867,.942),(.067,.942)]
        glazed('Panorama '+tag,window,pts,'onyx',part,key,.154)
        badge(window,.698 if crew else .108,.313,part,key)
        rail('Grip '+tag,edge(window,.21,.32,.626,.36,d=-.04),.017,'fabric',part,key)
        if crew and j>0:
            for v in (.573,.786):rail('Vent',edge(window,.21,v,.813,v,d=-.013),.007,'pewter',part,key)
            for u in (.437,.811):rail('Vent',edge(window,u,.573,u,.786,d=-.013),.006,'silvergrey',part,key)
        chine(window,key)
    # The stowage line slopes down towards the tail boom.
    for t,v in ((-pi/2,low),(low,.142),(.142,pi/2)):
        for a,b,col in [(end,4.086,'onyx'),(4.086,4.857,'onyx'),(4.857,5.218,'onyx')]:
            fn=surface(j,a,b,t,v)
            if t==low and (a==end or (j>0 and b==4.857)):
                key='luggage_'+tag if a==end else 'hold_L'
                door=hold_box(j,tag,key,fn,col)
                if a==end:
                    for v0 in (.201,.24):
                        sheet('Coachline',lambda x,y:door(x,v0+.033*y+.098*x,.006),'bronze' if v0==.201 else 'vanilla','fuselage',key,21,3)
            else:sheet('Tank surround',fn,col,nu=19,nv=23)
    rod('Fuel rim',point(4.188,.35,j),point(4.188,.35,j,.023),.058,'pewter','fuselage',None,28)
    rod('Filler',point(4.188,.35,j,.016),point(4.188,.35,j,.026),.044,'sole','fuselage',None,28)

def seat(name,p,w,part):
    pad(name+' base',p-.115*U,F,Y,U,.193,w*.44,.113,'fabric',part)
    pad(name+' cushion',p,F,Y,U,.221,w*.5,.057,'leather',part)
    r=Matrix.Rotation(rad(-9),3,Y)
    pad(name+' back',p-F*.21+U*.305,r@F,Y,r@U,.068,w*.49,.301,'leather',part)
    pad(name+' head',p-F*.267+U*.654,r@F,Y,r@U,.069,w*.348,.092,'fabric',part)
    for j in (-1,1):
        rail('Harness',[p-F*.212+j*Y*.109+U*.593,p+U*.111-F*.098+j*Y*.099,p+U*.057],.012,'sole',part)
        rail('Piping',[p-F*.22+j*Y*w*.448+U*.526,p+U*.113-F*.14+j*Y*w*.452,p+F*.16+j*Y*w*.431+U*.032],.009,'vanilla',part)
def interior():
    # 1+6 baseline with left-seat command. Four across in the rear row.
    pad('Cabin pan',P(1.758,0,.842),F,Y,U,1.026,.76,.041,'pewter','fuselage')
    pad('Rear partition',P(2.711,0,1.403),F,Y,U,.046,.821,.606,'fabric','fuselage')
    for y in (.538,-.036,-.584):seat('Forward',P(1.352,y,1.111),.443,'cockpit')
    for y in (-.585,-.195,.195,.585):seat('Aft',P(2.292,y,1.124),.358,'fuselage')
    pad('Glare shield',P(.763,.277,1.353),F,Y,U,.221,.422,.181,'fabric','cockpit')
    for y in (.49,.111):
        pad('Panel',P(.992,y,1.371),F,Y,U,.018,.166,.134,'sole','cockpit')
        pad('Display',P(1.011,y,1.387),F,Y,U,.007,.137,.096,'screen','cockpit')
        rod('Horizon',P(1.021,y-.11,1.394),P(1.021,y+.11,1.394),.005,'ice','cockpit')
    pad('Console',P(1.137,.254,1.116),F,Y,U,.306,.082,.221,'fabric','cockpit')
    rail('Cyclic',[P(1.061,.538,.888),P(1.092,.539,1.265),P(1.135,.541,1.33)],.017,'sole','cockpit')
    rail('Collective',[P(1.439,.813,1.047),P(1.239,.811,1.239)],.016,'sole','cockpit')
    for j in (-1,1):
        rod('Foot pedal',P(.802,.531+j*.098,.918),P(.729,.531+j*.098,1.004),.024,'steel','cockpit')
    pad('Overhead',P(1.874,0,2.208),F,Y,U,.441,.213,.049,'fabric','cockpit')
    oval('Bow trim',P(.048,0,1.198),(.048,.086,.117),'bronze','windshield')
    rod('Lamp base',P(.853,0,.727),P(.853,0,.562),.047,'steel','cockpit')
    oval('Searchlight',P(.861,0,.519),(.118,.124,.104),'sole','cockpit')
    oval('Lens',P(.772,0,.488),(.042,.092,.064),'whiteblue','cockpit')

def skid(j,tag):
    y=.99*j
    pts=[P(.984+u*.877,y,.042+.595*(1-u)**2.135) for u in span(0,1,24)]
    pts+=[P(4.081,y,.042),P(4.213,y,.072)]
    rail('Low runner '+tag,pts,.042,'sole','gear')
    for s in (1.912,2.472,3.293,3.974):
        rod('Shoe',P(s-.067,y,.022),P(s+.067,y,.022),.022,'silvergrey','gear',None,20)
    rail('Bow support',[P(1.299,.471*j,.76),P(1.138,.85*j,.604),P(1.036,y,.576)],.046,'sole','gear')
    # EC130's faired aft cross tube forms the rear end of the low sill.
    foil('Rear leg '+tag,[(P(s,j*u,z),b) for s,u,z,b in
        [(4.006,.99,.058,.334),(4.007,.982,.258,.353),(4.041,.923,.526,.372),(4.048,.635,.997,.364)]],
        -F,Y,'onyx','gear',tc=.24)
    rail('Boarding rail '+tag,[P(1.333,j*.816,.506),P(1.381,j*1.018,.482),P(4.059,j*1.018,.482)],.041,'onyx','gear')
    for u in (1.608,2.264,2.998,3.698):
        rail('Support',[P(u,j*.406,section(u)[1]+.115),P(u,j*.904,.479),P(u,j*1.029,.477)],.023,'pewter','gear')
    pad('Step '+tag,P(2.715,j*.966,.509),F,Y,U,1.266,.077,.016,'sole','gear')
