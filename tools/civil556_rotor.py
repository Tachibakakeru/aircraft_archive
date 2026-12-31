"""v556, MDHI 520N / AutoGyro Calidus 914. Run with python -B tools/civil556_rotor.py.
Work in metres (+X nose, +Y up, -Z port). See civil556_rotor.json for sources.
For Calidus 12 units measure the fuselage, for 520N they measure swept length.
"""
from pathlib import Path
import json, math, sys
import numpy as np
from build_civil539 import joint, allgroups, P, I, pack, tr, mesh, box, strip, oval, transform, bounds
from scipy.spatial.transform import Rotation
from scipy.interpolate import PchipInterpolator
M=Path('models')
specs=json.loads(Path(__file__).with_suffix('.json').read_bytes())
X,Y,Z=np.eye(3)
V=np.array
rad=math.radians
pi=math.pi
tau=math.tau
ink=(.024,.037,.052)
black=(.008,.015,.024)
steel=(.34,.42,.48)
silver=(.68,.77,.8)
snow=(.88,.92,.94)
red=(.89,.028,.012)
gold=(.99,.48,.034)
lime=(.58,.78,.022)
ocean=(.013,.205,.27)
navy=(.008,.058,.125)
carbon=(.057,.073,.086)

def load(d,inside=False):
    return json.loads(((M/'interiors' if inside else M)/(d['ibase' if inside else 'base']+'.json')).read_bytes())

def unit(v):
    return v/np.linalg.norm(v)

def rod(g,n,a,b,r,c,r2=None,N=12):
    a,b=V(a),V(b)
    d=unit(b-a)
    u=unit(np.cross(d,np.eye(3)[abs(d).argmin()]))
    v=np.cross(d,u)
    t=np.arange(N)[:,None]*tau/N
    loop=u*np.cos(t)+v*np.sin(t)
    strip(g,n,[a+loop*r,b+loop*(r2 or r)],c,True)

def patch(g,n,rows,c):
    w=len(rows[0])
    faces=[]
    for j in range(len(rows)-1):
        for i in range(w-1):
            k=j*w+i
            faces.extend([[k,k+1,k+w],[k+w,k+1,k+w+1]])
    mesh(g,n,np.vstack(rows),faces,c)
    if len(c)==4:g[-1].update(t=1,c=list(c))

def tube(g,n,stations,c,start=0,end=tau,N=48):
    # Open cylindrical sectors for through slots and the variable jet port.
    t=np.linspace(start,end,N+1)
    patch(g,n,[[[x,y+r*math.cos(a),r*math.sin(a)] for a in t] for x,y,r in stations],c)

def foil(g,n,stations,c):
    # Spanwise stations (leading edge, chord, span, offset, half thickness).
    a=np.arange(28)*tau/28
    u=(1-np.cos(a))/2
    rings=[np.stack([x-u*w,y+h*np.sin(a)*(1.33-.67*u),np.full_like(a,z)],1) for x,w,z,y,h in stations]
    strip(g,n,rings,c,True)

def fin(g,n,stations,c):
    foil(g,n,[(x,w,-y,z,h) for x,w,y,z,h in stations[::-1]],c)
    p=P(g[-1])
    pack(g[-1],np.c_[p[:,0],-p[:,2],p[:,1]])

def pivot(m,k,p,ch,o,a,angle,label=None,bidir=False,**kwargs):
    g=joint(m,k,p,ch,o,unit(V(a)),rad(angle),tr(*label) if label else None,**kwargs)
    if bidir:next(c for c in m['controls'] if c['id']==ch)['min']=-1
    return g

def md(d):
    m=load(d)
    meta=m['meta']
    meta.pop('tailRatio')
    meta.update(source='SKY ARCHIVE / MD 520N high skids · NOTAR',mainDiameter=d['S'],mainRpm=477,
                blowerRatio=5800/477,notar=True)
    m['controls'][1]['label']=tr('腳蹬 · 風扇變距與尾噴口','Pedals · fan pitch and thruster','ペダル・ファンピッチと噴口')
    m['surfaces']=[s for s in m['surfaces'] if not s['id'].startswith('tailshaft')]
    q=m['parts']
    q['vstab']=[];q['hstab']=[]
    for part,g,s in allgroups(m):
        g[:]=[e for e in g if not e['name'].startswith(('Tail cone','Station ring','Shaft fairing','Identity','Inlet','Filter','Intake latch'))]
        for e in g:
            n=e['name']
            if n.startswith(('Livery','Sill stripe')):e['c']=[*gold,1]
            elif n.startswith(('Belly','Rear deck','Engine cover','Keel','Crown','Closure','Nose cap')):e['c']=[*ocean,1]
            elif 'surround' in n:e['c']=[*snow,1]
            elif 'glass' in n:e['c']=[.035,.15,.205,.44]
    def reshape(part,p,s):
        a=p*9.39/12
        a[:,0]+=.06
        if s and s['id'].startswith('mainshaft_'):
            v=unit(V(s['ax']))
            a+=np.clip(((a-[.73,2.75,0])@v-.6)/3.425,0,1)[:,None]*.145*v
        if part in ('windshield','cockpit'):
            a[:,0]+=.015*np.maximum(0,a[:,0]-2.22)**2
        return a
    transform(m,reshape)
    f=q['fuselage'];e=q['engine'];v=q['vstab'];h=q['hstab']
    # MDHI pp.52,58: top intake behind mast, duct fairing, internally driven fan.
    def level(x):return 2.135+.079*x
    def st(x,r):return [x,level(x),r]
    port=pivot(m,'duct_section','engine','fan_inspection',(-1.16,2.043,0),X,0,('風扇剖視 · 示意拆開','Fan cutaway · exploded view','ファン断面・分解表示'),travel=[0,0,-.69])
    # Both sides split along generator lines so the fan can be seen without a false tail rotor.
    for dest,a,b in [(port,-pi,0),(e,0,pi)]:
        tube(dest,'Fan casing',[st(-1.45,.304),st(-1.16,.338),st(-.86,.38)],ocean,a,b,32)
        for x,r in [(-1.423,.31),(-.883,.382)]:
            tube(dest,'Inspection flange',[st(x-.01,r),st(x+.01,r+.003)],steel,a,b,32)
    tube(e,'Dorsal intake shoulders',[st(x,r) for x,r in [(-.86,.38),(-.46,.43),(-.18,.432),(.24,.324),(.55,.199),(.73,.145)]],ocean)
    oval(e,'Transmission doghouse',(.43,2.345,0),(.53,.20,.246),snow)
    for a in (-1,1):
        oval(e,'M250 side intake',(.17,2.348,.261*a),(.245,.102,.045),carbon)
        for x in np.linspace(-.015,.344,8):
            rod(e,'Inertial separator',(x,2.29,.297*a),(x+.022,2.40,.297*a),.006,steel)
    # Annular inlet grille, with an inspection collar over the fan.
    # Keep the stationary mesh 6 mm ahead of the sliding casing edge.
    tube(e,'Fan inlet screen',[st(-.854,.386),st(-.46,.436),st(-.24,.438)],ink,-1.02,1.02)
    for x in np.linspace(-.84,-.27,18):
        r=np.interp(x,[-.87,-.46,-.24],[.39,.442,.443])
        tube(e,'Intake transverse slat',[st(x-.006,r-.001),st(x+.006,r+.001)],steel,-1.02,1.02,14)
    for a in np.linspace(-1,1,11):
        tube(e,'Inlet rib',[st(-.854,.394),st(-.46,.445),st(-.24,.446)],silver,a-.009,a+.009,2)
    rod(e,'Tailpipe',(-1.05,1.38,0),(-1.28,1.37,-.08),.121,steel,.109,32)
    rod(e,'Exhaust throat',(-1.28,1.37,-.08),(-1.286,1.37,-.082),.091,black,N=32)
    O=V([-1.165,level(-1.165),0])
    g=pivot(m,'fan','engine',None,O,X,0,rpm=610)
    rod(g,'Pitch drum',O-.11*X,O+.092*X,.092,steel,N=28)
    rod(g,'Fan drive',O+.08*X,O+.45*X,.034,silver)
    for i in range(13):
        a=tau*i/13
        r=Y*math.cos(a)+Z*math.sin(a);t=np.cross(X,r)
        rod(g,'Root socket',O+.08*r,O+.116*r,.018,carbon)
        b=pivot(m,'notar_pitch_%02d'%i,'engine','yaw',O,r,-12,parent='fan')
        rings=[]
        for radius,chord,angle in [(.104,.036,35),(.145,.06,29),(.227,.068,22),(.265,.059,19)]:
            l=rad(angle); chordwise=t*math.cos(l)+X*math.sin(l)
            rings.append([O+radius*r+chord*.5*math.cos(u)*chordwise+.0038*math.sin(u)*np.cross(r,chordwise) for u in np.arange(16)*tau/16])
        strip(b,'Variable fan blade',rings,silver,True)
    # The starboard slots are open over the active length, with recessed throats.
    tube(f,'Boom transition',[st(-1.80,.275),st(-1.45,.304)],snow)
    for a,b in [(0,1.54),(1.604,2.52),(2.58,tau)]:
        tube(f,'NOTAR shell',[st(-4.07,.274),st(-1.8,.275)],snow,a,b,max(5,int(13*(b-a))))
    for a in [1.54,2.52]:
        tube(f,'Slot dark throat',[st(-4.07,.258),st(-1.8,.258)],black,a-.14,a+.22,10)
        tube(f,'Coanda lip',[st(-4.07,.281),st(-1.8,.282)],steel,a-.031,a,2)
    for a in [4.36,1.22]:
        tube(f,'Boom racing stripe',[st(-4.07,.277),st(-1.8,.278)],ocean,a-.21,a+.21,9)
        tube(f,'Gold pinline',[st(-4.07,.278),st(-1.8,.279)],gold,a+.226,a+.259,2)
    for x,r in [(-1.47,.309),(-1.8,.279),(-3.99,.28),(-4.07,.282)]:
        tube(f,'Duct clamp',[st(x-.014,r),st(x+.014,r)],steel)
    tube(f,'Thruster neck',[st(-4.16,.278),st(-4.07,.274)],ocean)
    # Opposed side ports and a rotating shroud. Right pedal uncovers starboard port.
    j=pivot(m,'direct_jet','fuselage','yaw',(-4.16,level(-4.16),0),[1,.079,0],-45)
    tube(f,'Jet plenum',[st(-4.63,.23),st(-4.15,.23)],black)
    for sign in [-1,1]:
        for x in np.linspace(-4.59,-4.22,12):
            rod(f,'Flow straightener',(x,level(x)-.18,.163*sign),(x,level(x)+.14,.19*sign),.007,steel)
    for a,b in [(-1.12,1.12),(2.14,tau-2.14)]:
        tube(f,'Static jet port',[st(-4.64,.281),st(-4.15,.281)],ocean,a,b,30)
    for a,b in [(-1.78,1.78),(3.0,tau-3.0)]:
        tube(j,'Jet sleeve',[st(-4.63,.266),st(-4.156,.266)],steel,a,b,30)
    for x in [-4.63,-4.165]:
        tube(j,'Jet end bearing',[st(x-.016,.289),st(x+.016,.289)],silver)
    oval(f,'Thruster cap',(-4.627,level(-4.627),0),(.273,.279,.279),ocean)
    rod(v,'Tail shoe',(-3.7,1.58,0),(-4.29,1.18,0),.024,steel)
    rod(v,'Wear pad',(-4.29,1.18,0),(-4.34,1.18,0),.034,ink)
    foil(h,'Tailplane',[(-3.52,.54,z,2.155,.049) for z in [-.849,-.44,.44,.849]],snow)
    for a in [-1,1]:
        z=.969*a
        rod(v,'Stabilator spindle',(-3.76,2.15,.819*a),(-3.76,2.15,z),.023,steel)
        b=pivot(m,'fin_L' if a<0 else 'fin_R','vstab','yaw' if a<0 else 'ysas',(-3.76,2.15,z),Y,14.5 if a<0 else 9,
                None if a<0 else ('右垂尾 · 偏航增穩','Right stabilator · YSAS','右垂直安定板・YSAS'),True)
        def fs(y):return (-3.45-.21*(y-2.15),.52,y,z,.029)
        for lo,hi,c in [(1.57,1.75,ocean),(1.75,2.46,snow),(2.46,2.52,gold),(2.52,2.83,ocean)]:
            fin(b,'All-moving stabilator',[fs(lo),fs(hi)],c)
        for y in np.linspace(1.7,2.7,6):
            x=fs(y)[0]
            rod(b,'Stiffening rib',(x-.07,y,z+.023*a),(x-.413,y,z+.023*a),.009,steel)
        oval(b,'Position light',(-3.86,2.842,z),(.052,.025,.026),red if a<0 else (.018,.65,.25))
    for a in [-1,1]:
        rod(q['gear'],'Cabin entry step',(.506,.437,a*.96),(1.92,.437,a*.96),.016,steel)
        for x in [.529,1.862]:
            rod(q['gear'],'Step support',(x,.437,.96*a),(x,.39,.836*a),.017,carbon)
        for k in range(8):
            x=1.35+.047*k
            rod(q['gear'],'Grip',(x,.437,.96*a),(x+.025,.437,.96*a),.018,ink)
    oval(q['cockpit'],'Pitot static base',(2.73,1.131,0),(.068,.024,.036),steel)
    rod(q['cockpit'],'Pitot probe',(2.69,1.13,0),(2.91,1.123,0),.008,silver)
    m['anchors'].update(vstab=[-3.87,2.55,-.969],hstab=[-3.74,2.17,-.65])
    return m

def cal(d):
    donor=load(d)
    m=dict(meta=dict(format=2,source='SKY ARCHIVE / Calidus 914 UL · IVO Prop',prototype=True,
                     units='normalized: length 12; source metres',rigidBatches=True,gyroplane=True,
                     rotorcraft=False,mainDiameter=8.4,fixedGear=True,wheelCycleTurns=6,
                     wheelRadius=.185*12/d['L'],propellerBlades=3,viewExtent=11.65,engines=1,takeoffFlaps=0),
           texture=None,parts={p:[] for p in donor['parts']},controls=[],surfaces=[],
           anchors=dict(gear=[0,.21,-.77],cockpit=[1.3,.84,-.32],windshield=[1.51,1.28,-.29],
                     fuselage=[.68,.62,-.4],engine=[-.57,1.31,-.19],wing=[.305,2.625,0],
                     vstab=[-2.08,1.23,0],hstab=[-1.79,.5,-.52]))
    f,c,e,w,h,v,g=[m['parts'][p] for p in ['fuselage','cockpit','engine','wing','hstab','vstab','gear']]
    # POH 1.6 side/top loft. Each station gives bottom, belt line, crown, half beam.
    stations=V([[-.764,1.181,1.261,1.345,.078],[-.59,.902,1.242,1.42,.245],
        [-.29,.68,1.015,1.551,.345],[.018,.476,.884,1.715,.42],[.221,.402,.824,1.744,.44],
        [.48,.355,.802,1.727,.441],[1.06,.337,.764,1.636,.432],[1.59,.363,.734,1.425,.408],
        [1.79,.388,.718,1.30,.373],[1.984,.425,.91,1.127,.338],[2.24,.461,.727,.843,.23],
        [2.361,.5,.59,.659,.116],[2.39,.538,.571,.585,.017]])
    fn=PchipInterpolator(stations[:,0],stations[:,1:])
    def shell(x,a,off=0):
        bot,mid,top,half=fn(x)
        return V([x,mid+((top-mid if math.cos(a)>=0 else mid-bot)+off)*math.cos(a),(half+off)*math.sin(a)])
    def skin(group,name,x1,x2,a1,a2,col,off=0,steps=30):
        patch(group,name,[[shell(x,a,off) for a in np.linspace(a1,a2,steps+1)] for x in np.linspace(x1,x2,max(3,int(29*(x2-x1))))],col)
    # Rotate around the common axis of the two port hinge barrels.
    hinge_a,hinge_b=[shell(x,-pi/2,.012) for x in (.48,1.5)]
    axis=unit(hinge_b-hinge_a)
    canopy=pivot(m,'hood','windshield','canopy',hinge_a,axis,-78,
                 ('左鉸單片座艙罩','One-piece canopy · left hinges','左ヒンジ一体キャノピー'))
    for a,b,group,col in [(-.764,.228,e,navy),(.228,1.984,canopy,[.07,.22,.293,.37]),(1.984,2.39,f,navy)]:
        skin(group,'Perspex' if group==canopy else 'Upper shell',a,b if group is not canopy else b-.009,-pi/2,pi/2,col)
        for side in [-1,1]:
            for u,t,color in [(0,.22,lime),(.22,.267,snow),(.267,1.15,navy),(1.15,pi/2,carbon)]:
                skin(e if b<.3 else f,'Belt and belly',a,b,*sorted([side*(pi/2+u),side*(pi/2+t)]),color,0,9)
    for x in [.228,1.950]:
        skin(canopy,'Bonded perimeter',x,x+.025,-pi/2,pi/2,ink,.006)
    for a in (-1,1):
        skin(canopy,'Canopy rail',.228,1.975,*sorted([a*(pi/2-.064),a*pi/2]),ink,.009,4)
        for x in [.48,1.5]:
            p=shell(x,a*pi/2,.012)
            along=axis if a<0 else X
            rod(canopy,'Latch' if a>0 else 'Hinge',p-.052*along,p+.052*along,.012,silver)
        for x in np.linspace(-.36,-.112,5):
            rod(e,'Cooling louvre',shell(x,a*1.26,.008),shell(x+.04,a*.75,.008),.022,black)
        rod(e,'Exhaust elbow',(-.45,1.05,.285*a),(-.59,.914,.322*a),.035,steel)
        # Lower keel stays clear of the full prop disc.
        rod(f,'Keel strut',(.15,.55,.225*a),(-.53,.224,0),.039,steel)
    for start,end in zip([(.37,.474,0),(-.585,.225,0),(-.99,.225,0),(-1.452,.47,0)],
                         [(-.585,.225,0),(-.99,.225,0),(-1.452,.47,0),(-2.06,.52,0)]):
        rod(f,'Stainless keel tube',start,end,.041,steel)
    for x in [.56,1.325]:
        rod(c,'Throttle pedestal',(x,.48,-.29),(x,.77,-.29),.034,carbon)
        rod(c,'Throttle',(x,.77,-.29),(x+.1,.828,-.29),.015,silver)
        oval(c,'Throttle knob',(x+.1,.828,-.29),(.024,.024,.021),gold)
    # Seats, restraints, pedals and instrument pod visible through the bubble.
    box(c,'Cabin tray',(1.1,.472,0),(1.84,.058,.52),ink)
    for x,y in [(1.375,.624),(.612,.68)]:
        oval(c,'Seat pan',(x,y,0),(.236,.071,.27),carbon)
        oval(c,'Backrest',(x-.19,y+.273,0),(.078,.343,.254),ink)
        oval(c,'Neck rest',(x-.228,y+.646,0),(.069,.115,.126),carbon)
        rod(c,'Cyclic stick',(x+.24,.49,0),(x+.26,y+.235,0),.018,steel)
        rod(c,'Grip',(x+.26,y+.235,0),(x+.25,y+.33,0),.023,ink)
        for a in [-1,1]:
            rod(c,'Shoulder harness',(x-.11,y+.552,.113*a),(x-.11,y+.089,.185*a),.016,lime)
    oval(c,'Binnacle',(1.924,.871,0),(.136,.197,.287),black)
    box(c,'Moving map',(1.794,.922,0),(.012,.111,.158),ocean)
    # Main strut bows, donor wheel hubs and tyres, pedal-steered front fork.
    for sign in [-1,1,0]:
        side='L' if sign<0 else 'R' if sign else 'N'
        radius=.185 if sign else .148
        p=V([-.005 if sign else 1.986,radius,.758*sign])
        if sign:
            for a,b in [((.14,.482,.22),(.10,.384,.56)),((.10,.384,.56),(-.005,.19,.681))]:
                rod(g,'Bow spring',V(a)*[1,1,sign],V(b)*[1,1,sign],.044,carbon)
            dst=g
        else:
            dst=pivot(m,'fork','gear','rudder',p+.034*X,Y,-24,('方向舵與前輪','Rudder and nosewheel','方向舵と前輪'),True)
            for a in [-1,1]:
                rod(dst,'Fork',p+.063*Z*a,p+.07*X+.164*Y+.057*Z*a,.014,steel)
            rod(dst,'Nose leg',p+.158*Y+.07*X,p+.36*Y-.03*X,.031,carbon)
        # An open-bottom streamlined spat.
        t=np.linspace(-2,2,27)
        for lo,hi,col in [(-2,-1.19,lime),(-1.19,1.19,navy),(1.19,2,lime)]:
            patch(dst,'Wheel spat',[[p+radius*V([a,.19+r*1.018*math.cos(l),r*.56*math.sin(l)]) for l in np.linspace(lo,hi,16)]
                  for a,r in [(-1.78,.018),(-1.45,.53),(-.95,.84),(-.58,.981),(0,1),(.67,.883),(1.01,.523),(1.14,.04)]],col)
        wh=pivot(m,'wheel_'+side,'gear','wheels',p,-Z,2160*.185/radius,('機輪','Wheels','車輪'),**({} if sign else {'parent':'fork'}))
        src=next(s for s in donor['surfaces'] if s['id']=='wheel_'+('R' if sign>0 else 'L'))
        for original in src['e']:
            a=(P(original)-src['pv'])*radius/src['pv'][1]
            a[:,2]*=.80

            wh.append(pack(dict(original),a+p))
    # Low tailplane and endplates, center fin and full rudder.
    foil(h,'Tailplane',[(-1.62,.395,-.788,.49,.018),(-1.424,.534,-.215,.49,.037),(-1.424,.534,.215,.49,.037),(-1.62,.395,.788,.49,.018)],navy)
    for a in [-1,1]:
        z=a*.792
        fin(h,'Tip plate',[(-1.69,.305,.443,z,.013),(-1.629,.363,.831,z,.014),(-1.71,.258,1.108,z,.011)],lime)
        oval(h,'Nav lamp',(-1.83,1.108,z),(.043,.014,.012),red if a<0 else ocean)
    fin(v,'Dorsal fin',[(-1.512,.493,.478,0,.04),(-1.64,.397,1.155,0,.044),(-1.716,.341,1.322,0,.034)],navy)
    r=pivot(m,'rudder','vstab','rudder',[-2.063,.512,0],[-.061,1,0],28)
    fin(r,'Rudder',[(-2.047,.055,.494,0,.015),(-2.062,.328,.718,0,.026),(-2.093,.115,1.282,0,.017)],lime)
    for y in [.59,1.151]:
        rod(v,'Pintle',(-2.0,y,0),(-2.093,y,0),.013,steel)
    # Tip lenses, static ports, door handle and fresh-air vents track the actual shell.
    for a in [-1,1]:
        oval(f,'Nose lamp surround',shell(2.292,a*1.05,.001),(.06,.044,.019),ink)
        oval(f,'Nose taxi lamp',shell(2.292,a*1.05,.015),(.044,.03,.014),snow)
        p=shell(1.305,a*1.09,.015)
        n=unit(.32*Y+a*Z)
        for j in range(20):
            def rim(k):return p+.062*(math.cos(k)*X+math.sin(k)*np.cross(n,X))
            rod(canopy,'Fresh air vent',rim(tau*j/20),rim(tau*(j+1)/20),.0036,steel,N=6)
        rod(canopy,'Vent control',p,p+.05*X,.006,carbon)
        if a<0:skin(e,'Cowling seam',-.015,-.006,-1.4,1.4,steel,.005,24)
        for x in [-.041,-.29,-.479]:
            oval(e,'Cowl fastener',shell(x,a*1.45,.004),(.009,.009,.008),silver)
        rod(f,'Boarding step',(.895,.401,a*.259),(.895,.274,a*.464),.018,steel)
        rod(f,'Step tread',(.79,.274,a*.464),(.98,.274,a*.464),.022,ink)
    rod(canopy,'Starboard latch',shell(.851,1.51,.024),shell(1.056,1.51,.024),.011,silver)
    rod(f,'Pitot',(2.307,.524,0),(2.39,.521,0),.007,steel)
    for x in [-1.12,-.418]:
        rod(f,'Keel safety band',(x,.225+max(0,-x-.99)*.53,0),(x+.028,.225+max(0,-x-.99)*.53,0),.045,lime)
    gyro(m)
    return m

def gyro(m):
    e=m['parts']['engine'];w=m['parts']['wing']
    # 914 UL with 1.72 m IVO medium CCW. Fine pitch is mechanical zero here.
    O=V([-.791,1.276,0])
    g=pivot(m,'prop','engine',None,O,-X,0,rpm=710)
    rod(g,'Electric pitch hub',O-.076*X,O+.066*X,.094,silver,N=32)
    oval(g,'Tail spinner',O-.072*X,[.105,.094,.094],snow)
    for i in range(3):
        a=tau*i/3
        r=Y*math.cos(a)+Z*math.sin(a); t=np.cross(-X,r)
        b=pivot(m,'pitch_'+str(i),'engine','pitch',O,-r,16,
                ('後推槳電動變距','Electric pusher pitch','推進プロペラ電動ピッチ'),parent='prop')
        rod(g,'Blade socket',O+.073*r,O+.147*r,.042,ink)
        def blade(l):
            deg=np.interp(l,[.12,.27,.64,.86],[34,24,13,9])
            w=np.interp(l,[.12,.27,.64,.86],[.048,.112,.09,.061])
            axis=t*math.cos(rad(deg))+X*math.sin(rad(deg))
            return [O+r*l-.033*l*l*t+w*.5*math.cos(u)*axis+.007*math.sin(u)*np.cross(r,axis) for u in np.arange(20)*tau/20]
        for lo,hi,col in [(.13,.744,carbon),(.744,.764,snow),(.764,.797,carbon),(.797,.86,lime)]:
            strip(b,'IVO flexible blade',[blade(l) for l in np.linspace(lo,hi,max(2,int((hi-lo)*16)))],col,True)
    # Tower and cardan pre-rotator. Control sticks move the head about two gimbal axes.
    A=V([.306,2.446,0]);O=A+Y*.216
    rod(w,'Mast',(.019,1.557,0),A,.081,silver,.057,8)
    rod(w,'Mast boot',(.027,1.589,0),(.135,1.948,0),.141,navy,.077)
    rod(w,'Pre-rotator drive',(-.155,1.53,0),A-.119*X,.024,steel)
    for s in [-1,1]:
        # Keep the two control runs aft of the moving transparency.
        rod(w,'Control tube',(.124,1.584,.081*s),A+.098*Z*s,.013,steel)
        rod(w,'Rod end',A+.098*Z*s,A+.048*Z*s,.022,ink)
    g=pivot(m,'head_roll','wing','ailerons',A,X,6,('旋翼頭左右傾','Head roll','ローターヘッド左右傾斜'),True)
    rod(g,'Roll trunnion',A-X*.091,A+X*.078,.049,carbon)
    g=pivot(m,'head_tilt','wing','elevators',A,Z,8,('旋翼頭前後傾','Head fore/aft','ローターヘッド前後傾斜'),True,parent='head_roll')
    rod(g,'Pitch trunnion',A-Z*.116,A+Z*.116,.038,ink)
    rod(g,'Bearing housing',A,A+Y*.148,.066,steel)
    rod(g,'Pre-rotator pinion',A-X*.119,A-X*.119+.13*Y,.029,ink)
    g=pivot(m,'autorotor','wing',None,O,Y,0,parent='head_tilt',rpm=354)
    rod(g,'Ring gear',O-.113*Y,O-.093*Y,.112,carbon,N=36)
    for t in np.arange(32)*tau/32:
        u=math.cos(t)*X+math.sin(t)*Z
        rod(g,'Starter rim tooth',O+.107*u-.104*Y,O+.118*u-.104*Y,.006,steel,N=6)
    rod(g,'Hub fork',O-.095*Y,O,.049,steel)
    rod(g,'Teeter bolt',O-.077*Z,O+.077*Z,.017,gold)
    b=pivot(m,'teeter','wing','teeter',O,Z,2.5,('蹺蹺板鉸 · 示意','Teeter hinge · demo','シーソー軸・模式'),True,parent='autorotor')
    for s in [-1,1]:
        box(b,'Teeter cheek',O+.009*Y+s*.048*Z,[.072,.066,.017],steel)
    box(b,'Hub bar',O+.026*Y,[.79,.053,.114],silver)
    for s in [-1,1]:
        for x in [.204,.282,.356]:
            rod(b,'Blade attach bolt',O+x*s*X,O+x*s*X+.063*Y,.012,carbon)
        def section(l):
            t=np.arange(32)*tau/32
            u=(1-np.cos(t))/2
            return [O+l*s*X+Y*(.031+.011*l+.013*math.sin(a)*(1.24-.5*j)+.012*(.5-j))+s*Z*(j-.43)*.217 for a,j in zip(t,u)]
        for lo,hi,col in [(.365,3.908,silver),(3.908,3.986,ink),(3.986,4.144,snow),(4.144,4.20,red)]:
            strip(b,'Fixed incidence RSII',[section(x) for x in [lo,hi]],col,True)

def gauge(g,p,r,angle):
    rod(g,'Instrument bezel',p-.006*Z,p+.007*Z,r,steel,N=28)
    rod(g,'Dial',p+.007*Z,p+.008*Z,r*.91,black,N=28)
    for i,t in enumerate(np.linspace(-2.32,2.32,15)):
        axis=math.sin(t)*X+math.cos(t)*Y
        rod(g,'Scale',p+.009*Z+r*.69*axis,p+.009*Z+r*.84*axis,.00087,red if i==14 else snow,N=5)
    rod(g,'Needle',p+.011*Z,p+.011*Z+r*.69*(math.sin(angle)*X+math.cos(angle)*Y),.0013,gold)
    rod(g,'Cap',p+.009*Z,p+.013*Z,.003,silver)

def inside_md(d,m):
    g=m['meshes']
    for e in g:
        n=e['name'].split()[-1]
        if n in ('mdOak','mdSand','mdBone','mdCord','mdCanvas'):
            e['c']=[*dict(mdOak=carbon,mdSand=ink,mdBone=steel,mdCord=gold,mdCanvas=ocean)[n],1]
    # Pedal input and YSAS indications on an auxiliary pod. Keep deck555 focus indices.
    box(g,'Yaw augmentation panel',(.191,.812,.028),(.185,.095,.034),carbon)
    gauge(g,V([.148,.812,.046]),.036,-.43)
    for i,col in enumerate([gold,red,lime]):
        box(g,'Annunciator',(.2+i*.029,.832,.048),(.024,.012,.008),col)
    for i in range(2):
        rod(g,'YSAS switch',(.207+i*.04,.79,.04),(.207+i*.04,.804,.075),.006,silver)
    for x in [-.34,0,.34]:
        oval(g,'Rear crash pad',(x,.869,1.748),(.114,.082,.045),ink)
        rod(g,'Pad mount',(x,.745,1.764),(x,.856,1.764),.011,steel)
    for x in [-.473,.473]:
        box(g,'Bulkhead utility locker',(x,1.012,1.787),(.154,.138,.054),carbon)
        rod(g,'Grab strap',(x-.053,1.026,1.752),(x+.053,1.026,1.752),.007,gold)
    m['views'].append(dict(eye=[.18,.89,.431],target=[.182,.801,0],fov=39))
    m['labels'].append(['偏航增穩面板示意','YSAS panel · illustrative','YSASパネル・模式'])

def inside_cal(d,m):
    # Use the tandem seat shells, 2-axis sticks, throttle levers and pedal bearings.
    # Rebuild both pilot stations around the POH's forward pilot / aft trainer layout.
    rig=m['rig'];g=m['meshes']
    maps={'Right hinge bubble':'Port hinge canopy','NG propeller':'IVO pitch control'}
    def mapped(s):
        return maps.get(s,s.replace('Student','Pilot').replace('Command','Instructor'))
    for j in rig:
        j['id']=mapped(j['id'])
        if j['channel']=='canopy' or 'canopy' in j['id']:
            j.update(channel='canopy',pv=[-.399,.773,.51],angle=rad(78))
        if j['channel'] in ('display','light'):
            j['pv'][2]-=1.104
        if j['channel']=='pitch':
            j.update(pv=[-.061,.338,-.544],slide=None,angle=rad(27),ax=[1,0,0])
    out=[]
    for e in g:
        n=e['name']
        if n.startswith(('Flight instruments','Pedestal NG','NG propeller')):continue
        if n.startswith('Panel '):pack(e,P(e)-1.104*Z)
        if n.startswith('Right hinge'):
            p=P(e);p[:,0]*=-1
            pack(e,p,I(e)[:,::-1])
        if 'joint' in e:
            k=e['joint'];e['name']=n.replace(k,mapped(k));e['joint']=mapped(k)
        e['name']=mapped(e['name'].replace('NG monocoque','Calidus tub'))
        if n.endswith('spCrimson'):e['c']=[*navy,1]
        if n.endswith('spRed'):e['c']=[*lime,1]
        out.append(e)
    m['meshes']=g=out
    box(g,'Lower console',(0,.319,-.618),(.216,.345,.109),ink)
    box(g,'Map panel',(0,.612,-.612),(.575,.265,.094),carbon)
    oval(g,'Hood',(0,.734,-.63),(.297,.063,.098),ink)
    box(g,'Navigator bezel',(0,.633,-.557),(.203,.15,.024),black)
    for x in [-.124,.124]:
        for y in [.56,.62,.68]:rod(g,'Key',(x,y,-.568),(x,y,-.547),.012,silver)
    for x,y,r,angle in [(-.213,.671,.053,-.66),(-.213,.554,.052,.63),(.212,.671,.054,.34),(.21,.55,.043,-1.3),
                          (-.044,.499,.029,-1),(.044,.499,.029,.78),(0,.817,.032,-.26)]:
        gauge(g,V([x,y,-.562]),r,angle)
    rod(g,'Compass bracket',(0,.754,-.596),(0,.838,-.596),.033,black)
    box(g,'Radio stack',(0,.25,-.555),(.192,.13,.026),carbon)
    for y in [.217,.283]:
        box(g,'Frequency LCD',(0,y,-.538),(.092,.032,.009),ocean)
        for x in [-.072,.072]:rod(g,'Tuner',(x,y,-.551),(x,y,-.514),.016,ink)
    for i in range(5):
        box(g,'Warning lamp',(.126+.031*i,.744,-.552),(.021,.012,.008),red if i==2 else gold)
    for x in [-.085,-.061]:
        box(g,'Switch base',(x,.432,-.562),(.022,.03,.022),steel)
    box(g,'VPP switch guard',(-.061,.338,-.558),(.045,.066,.028),black)
    box(g,'IVO rocker',(-.061,.338,-.532),(.027,.047,.022),ocean)
    g[-1]['joint']='IVO pitch control'
    rod(g,'Pneumatic selector',(.047,.377,-.565),(.047,.377,-.526),.031,steel)
    box(g,'Brake-flight selector',(.047,.377,-.521),(.018,.059,.018),black)
    for z in [-.181,.958]:
        box(g,'Power quadrant',(-.305,.412,z),(.084,.135,.336),carbon)
        rod(g,'Brake handle',(-.273,.476,z+.057),(-.273,.546,z+.164),.012,steel)
    for z in [-.288,.876]:
        rod(g,'Pre-rotation button',(0,.438 if z<0 else .472,z),(.022,.438 if z<0 else .472,z),.008,gold)
        g[-1]['joint']=('Pilot' if z<0 else 'Instructor')+' stick'
    for x in [-.228,.228]:
        rod(g,'Grab loop',(x,.629,.312),(x,.74,.361),.013,steel)
        rod(g,'Grab loop',(x,.74,.361),(x*.78,.75,.361),.013,steel)
    rod(g,'Emergency hammer',(-.353,.368,-.407),(-.353,.575,-.407),.014,red)
    rod(g,'Hammer head',(-.353,.574,-.461),(-.353,.574,-.357),.018,steel)
    box(g,'Instructor stowage',(0,.462,.371),(.321,.169,.045),carbon)
    for i in range(8):
        rod(g,'Pocket stitching',(-.146+i*.038,.516,.396),(-.126+i*.038,.516,.396),.002,lime,N=5)
    m['displays']=[dict(kind='nav',centre=[0,.633,-.543],w=.174,h=.121)]
    m['labels']=[];m['views']=[]
    def view(label,eye,target,fov):
        m['labels'].append(label.split('/'));m['views'].append(dict(eye=eye,target=target,fov=fov))
    view('前座主駕駛/Front pilot/前席操縦席',[0,.93,.092],[0,.557,-.558],69)
    view('橫式移圖與儀表/Moving map and gauges/横型地図と計器',[0,.69,-.065],[0,.625,-.561],51)
    view('電動槳距與氣壓選擇器/Prop pitch and pneumatics/電動ピッチと空圧切替',[.081,.528,-.257],[0,.348,-.564],47)
    view('左側油門與煞車/Throttle and brake/スロットルとブレーキ',[.049,.731,.07],[-.303,.477,-.145],52)
    view('控制桿與踏板/Stick and pedals/操縦桿とペダル',[.121,.599,.087],[0,.204,-.48],69)
    view('後座教練操縱/Instructor controls/後席教官用操縦装置',[.18,.93,1.26],[0,.39,.711],80)
    view('後座束帶/Aft harness/後席ハーネス',[-.249,.818,.472],[0,.526,1.326],64)
    view('左鉸座艙罩/Port hinge canopy/左開きキャノピー',[.725,1.495,1.639],[0,.72,.36],71)
    view('後座油門/Rear throttle/後席スロットル',[.06,.72,1.213],[-.30,.482,.978],58)

def save(path,obj):
    tmp=path.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf8')
    tmp.replace(path)

def build(d):
    name=d['id']; is_md=name=='md520n'
    ext=(md if is_md else cal)(d)
    ext['meta'].update(model=name,revision=556,overall=d['L'])
    transform(ext,lambda part,p,s:p*(12/d['L']))
    cabin=load(d,True)
    cabin.update(id=name,deck=d['type'],suite=d['suite'])
    (inside_md if is_md else inside_cal)(d,cabin)
    for rows,key in [(ext['surfaces'],'e'),(cabin['rig'],None)]:
        seen=set()
        for j in rows:
            assert j['id'] not in seen and ('parent' not in j or j['parent'] in seen),j['id']
            if key:assert j[key]
            seen.add(j['id'])
    assert {e['joint'] for e in cabin['meshes'] if 'joint' in e}==seen
    assert len(cabin['labels'])==len(cabin['views'])
    meshes=[e for _,g,s in allgroups(ext) for e in g]
    if not is_md:
        for s in ext['surfaces']:
            if s['channel']=='wheels':
                y=min(P(e)[:,1].min() for e in s['e'])
                for e in s['e']:pack(e,P(e)-y*Y)
                s['pv'][1]-=y
    for e in meshes+cabin['meshes']:
        p=P(e);t=I(e)
        assert np.isfinite(p).all() and t.max()<len(p)
        a,b,c=p[t.T]
        valid=np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-11
        if not valid.all():
            assert valid.any(),e['name']
            pack(e,p,t[valid])
    print(name,len(meshes),len(ext['surfaces']),len(cabin['meshes']),len(cabin['rig']),np.round(bounds(ext),4))
    save(M/'interiors'/(name+'.json'),cabin)
    save(M/(name+'.json'),ext)
    return ext,cabin

if __name__=='__main__':
    for d in specs:
        if len(sys.argv)==1 or d['id'] in sys.argv:build(d)
