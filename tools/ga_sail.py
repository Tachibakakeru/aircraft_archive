"""Sailplane section models. Metres, +X right, +Y up, -Z forward.
Z station zero is the front stick. See models/blender/ga-sail.md.
"""
from math import sin, cos, pi, radians, tau
from typing import NamedTuple

import numpy as np

from executive_interiors import PALETTE, Parts, arc
from rotor_interiors import shoulder_webbing

PALETTE.update(
    sgCarbon=(.036,.043,.052), sgSlate=(.096,.146,.20), sgSteel=(.235,.29,.333),
    sgFelt=(.143,.181,.225), sgWeave=(.081,.098,.159), sgLip=(.018,.023,.033),
    sgBlue=(.015,.142,.541), sgLime=(.41,.74,.06), sgRed=(.69,.014,.031),
    sgWine=(.312,.009,.022), sgYellow=(1,.658,.011), sgCool=(.444,.543,.593),
    sgGrey=(.29,.34,.378), sgLCD=(.232,.344,.292), sgWeb=(.023,.027,.034),
    sgLeaf=(.018,.443,.199), sgPaper=(.871,.865,.811), sgFace=(.015,.022,.034),
    sgHarness=(.91,.034,.055), sgPiping=(.256,.301,.33))
SIDES=(-1,1)
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)


class Pod(NamedTuple):
    beam: float       # half width at rim
    sill: float
    crown: float
    second: float     # station of rear column, 0 on single seaters
    nose: float
    back: float       # hood aft bow relative to last stick
    lining: str
    cloth: str
    web: str
    deck: str
    suite: str


PODS={
    'ask21':Pod(.34,.446,.947,1.087,-.877,.835,'sgCool','sgWeave','sgWeb',
                'ASK 21','EC-DUU / analogue'),
    'ask21b':Pod(.34,.446,.947,1.087,-.877,.835,'sgSlate','sgGrey','sgWeb',
                 'ASK 21 B','Dual training / variometers'),
    'arcus':Pod(.358,.456,.911,1.174,-.944,.904,'sgCarbon','sgRed','sgHarness',
                'Arcus 20 m','Dual soaring computers'),
    'ventus3':Pod(.304,.411,.819,0,-.897,.866,'sgCarbon','sgRed','sgHarness',
                  'Ventus 3 Sport','Portrait soaring computer'),
    'as33me':Pod(.321,.426,.867,0,-.928,.929,'sgSlate','sgFelt','sgWeb',
                 'AS 33 Me','LX9070 / electric')
}


def trim(a,m,p,size,r=.005,axis=2):
    i,j=(axis+1)%3,(axis+2)%3
    rows=[]
    for s in SIDES:
        row=[]
        for u,v in arc(size[i],size[j],r,4):
            pt=list(p)
            pt[i]+=u
            pt[j]+=v
            pt[axis]+=s*size[axis]/2
            row.append(pt)
        rows.append(row)
    a.loft(m,rows)


def ribbon(a,m,sections):
    """Two skins with corresponding points. Close concave ends strip by strip."""
    rows=[front+back[::-1] for front,back in sections]
    n=len(rows[0])
    vertices,faces=a.groups[m]
    first=len(vertices)
    a.loft(m,rows,False)
    for start,reverse in ((first,True),(len(vertices)-n,False)):
        for i in range(n//2-1):
            quad=[start+i,start+i+1,start+n-2-i,start+n-1-i]
            if reverse:
                quad.reverse()
            a0,b,c,d=quad
            faces.extend([(a0,b,c),(a0,c,d)])


def tube(a,m,path,r,n=8):
    """Parallel-transport rings; open rails have closed end faces."""
    p=np.array(path,float)
    d=np.gradient(p,axis=0)
    d/=np.linalg.norm(d,axis=1)[:,None]
    u=np.eye(3)[np.argmin(abs(d[0]))]
    rows=[]
    for q,t in zip(p,d):
        u=u-t*(t@u)
        u/=np.linalg.norm(u)
        v=np.cross(t,u)
        rows.append([q+r*(cos(b)*u+sin(b)*v) for b in np.arange(n)*tau/n])
    verts,faces=a.groups[m]
    start=len(verts)
    for i,row in enumerate(rows):
        o=len(verts)
        verts.extend(row)
        if i:
            for j in range(n):
                b=o+j
                c=o+(j+1)%n
                faces.extend([(b-n,c-n,c),(b-n,c,b)])
    for j in range(1,n-1):
        faces.extend([(start,start+j+1,start+j),(o,o+j,o+j+1)])


def shell(o,k,s):
    a=Parts()
    w,h,t=s.beam,s.sill,s.crown-s.sill
    end=s.second+s.back
    trainer=k.startswith('ask')
    side=k in ('arcus','ventus3')

    def beam(z):
        return w-.066*max(0,(-z-.3)/(-s.nose-.3))**2-.022*max(0,(z-end+.33)/.33)**2

    def section(z):
        # Rounded bottom corners, flatter moulded footwell and inward-facing skin.
        return [(beam(z)*np.sign(u)*abs(u)**.57,h*(1-abs(cos(b))**.78),z)
                for b in np.linspace(-pi/2,pi/2,41) for u in [sin(b)]]

    stations=np.linspace(s.nose,end,39)
    rows=[]
    for z in stations:
        inner=section(z)
        outer=[(x*1.047,y*1.038-.018,z) for x,y,z in inner]
        rows.append(inner+outer[::-1])
    # Leave the concave U ends uncapped. The two solid bulkheads close them.
    a.loft(s.lining,rows,False)
    for z in (s.nose,end):
        a.loft(s.lining,[section(z+i*.006) for i in SIDES])
    for i in SIDES:
        tube(a,'ivory',[(i*beam(z),h,z) for z in stations],.012)
        tube(a,'sgLip',[(i*beam(z),h+.014,z) for z in stations],.004)
    trim(a,'sgFelt',(0,.009,(s.nose+end)*.5),(.235,.015,end-s.nose),.042,1)
    # Close the top of the nose ahead of the instrument pod. The deepest
    # part of the recess stays clear of the adjustable pedal guides.
    ribbon(a,s.lining,[[[(beam(z)*u,h-.021+v+.041*(1-u*u),z)
                         for u in np.linspace(-1,1,21)] for v in (0,-.017)]
                       for z in np.linspace(s.nose,-.474,12)])
    for i in SIDES:
        for x in (.066,.089,.112,.135,.158):
            a.rod('sgSteel',(i*x,.023,s.nose+.143),(i*x,.023,-.195),.004)
    if trainer:
        # Fixed hoop between the opposing hoods, not a full bulkhead.
        for z,m,r in ((.6,'ivory',.021),(.576,'sgLip',.005),(.624,'sgLip',.005)):
            tube(a,m,[(w*cos(b),h+t*sin(b),z) for b in np.linspace(0,pi,39)],r,12)
    o.save(a,'Cabin moulded tub and arch')

    def hood(start,stop,rear=False):
        a=Parts()
        level=h+.033
        for i in SIDES:
            rail=[(i*beam(z),level,z) for z in np.linspace(start,stop,36)]
            tube(a,'ivory',rail,.011)
            tube(a,'sgCarbon',[(x,y+.011,z) for x,y,z in rail],.004)
        for z in (start,stop):
            rise=(.097 if z==s.nose else t-.034)
            offset=(.049 if z==s.nose else -.09 if z==end else 0)
            for dy,m,r in ((0,'ivory',.013),(-.012,'sgLip',.004)):
                tube(a,m,[(beam(z)*cos(b),level+dy+rise*sin(b),z+offset*sin(b))
                          for b in np.linspace(0,pi,41)],r,10)
        # Sliding ventilation hatch rails trace an actual aperture on the port side.
        for z in ([0,s.second] if side and s.second else [s.second if rear else 0]):
            q=z+(.075 if not rear else .115)
            def vent(b,d):
                return (-w*cos(b),level+(t-.05)*sin(b),q+d)
            for b in (.13,.43):
                tube(a,'chrome',[vent(b,-.186),vent(b,.182)],.003)
                for d in (-.17,.17):
                    a.pin('alloy',*vent(b,d),.006,.01,0)
            for d in (-.144,.065):
                tube(a,'grey',[vent(b,d) for b in np.linspace(.13,.43,7)],.003)
            a.line('chrome',.004,vent(.215,.026),vent(.215,-.044),
                   vent(.333,-.044),vent(.333,.026),vent(.215,.026))
            if side:
                trim(a,'sgRed',(-w+.015,level+.017,z-.177),(.018,.048,.056),.008,0)
            else:
                for i in SIDES:
                    if trainer:
                        a.line('sgRed' if rear else 'ivory',.009,(i*w,level,z-.153),
                               (i*(w-.032),level+.025,z-.164),(i*(w-.036),level+.025,z-.27))
                    else:
                        for d,m in ((-.18,'sgRed'),(-.132,'ivory')):
                            trim(a,'sgLip',(i*(w-.011),level+.019,z+d),(.032,.048,.043),.006,0)
                            trim(a,m,(i*(w-.029),level+.026,z+d),(.009,.039,.038),.009,0)
        if side:
            o.joint(a,'Starboard hinged hood','canopy',(w+.012,level,start),Z,radians(-92))
        elif rear:
            o.joint(a,'Aft instructor hood','canopy',(0,level,stop+.02),X,radians(66))
        else:
            o.joint(a,'Forward hinged hood','canopy',(0,level,start-.02),X,radians(-61 if trainer else -79))
    if trainer:
        hood(s.nose,.554)
        hood(.646,end,True)
    else:
        hood(s.nose,end)


def seating(o,k,s,z):
    a=Parts()
    classic=k=='ask21'
    trainer=k.startswith('ask')
    twinwin=k in ('ventus3','arcus')
    rear=z>0
    # Hip and shoulder stations, shaped to fit each parachute well.
    hip,lean,top,breadth={
        'ask21':(.288,.194,.5,.181),'ask21b':(.271,.209,.531,.174),
        'arcus':(.302,.251,.503,.183),'ventus3':(.322,.273,.446,.158),
        'as33me':(.337,.262,.477,.166)}[k]
    if rear:
        hip+=.048
        lean+=.032
    shoulder=hip+lean
    # Cross sections through the pan, thighs and rolled side bolsters.
    def cushion(mat,stations):
        rows=[]
        for d,cx,y,w,h in stations:
            rows.append([(cx+x,y+v,z+d) for x,v in arc(w,h,.014,5)])
        a.loft(mat,rows)

    lip=.081 if trainer else .064
    cushion(s.lining,[(d,0,y,breadth*2+.012,t) for d,y,t in
                     [(-.115,.075,.024),(.044,.066,.057),(.21,.044,.044),
                      (hip,.04,.035),(hip+.078,.078,.073)]])
    cushion(s.cloth,[(d,0,y,breadth*2,t) for d,y,t in
                     [(.102,.116,.028),(.123,.116,.059),(.197,.094,.052),
                      (hip,.072,.042),(hip+.052,.112,.036)]])
    for i in SIDES:
        mid=(lip+breadth)*.5
        cushion(s.cloth,[(d,i*mid,y,breadth-lip,t) for d,y,t in
                         [(-.115,.107,.018),(-.088,.125,.049),(-.03,.138,.065),
                          (.043,.129,.061),(.117,.121,.052)]])
        if twinwin or k=='as33me':
            # Narrow red return around the column on the Sport seat, broad
            # red insert on Arcus. Me has grey stitched side rolls.
            edge=.072 if k=='ventus3' else .093 if twinwin else .109
            path=[(-.1,.143),(-.035,.167),(.053,.151),(.121,.14),(.212,.111),(hip,.092)]
            cushion('sgLip' if twinwin else 'sgSteel',
                    [(d,i*(breadth+edge)/2,y,breadth-edge,.032) for d,y in path])
            tube(a,'sgRed' if twinwin else 'sgLime',[(i*edge,y+.012,z+d) for d,y in path],.0017)
        else:
            for j in range(6 if classic else 9):
                u=j/10
                a.box('sgFelt' if classic else 'sgSteel',(i*.124,.166-.018*u,z-.032+.09*u),
                      (.075,.0015,.002))
    # Back moulding widens at the shoulders and wraps at the ribs.
    levels=[(.075,.84),(.15,.98),(.31,1),(.42,.96),(top,.78 if trainer else .92)]
    def line(y):
        return z+hip+.04+(y-.075)*(lean-.04)/(top-.075)
    def back(mat,factor,thick,offset):
        ribbon(a,mat,[[[(x,y,line(y)+offset+v-.035*(x/breadth)**2)
                        for x in np.linspace(-breadth*f*factor,breadth*f*factor,29)]
                       for v in (thick,0)] for y,f in levels])
    back(s.lining,1,.035,.0015)
    back('sgFelt' if k=='ask21b' else s.cloth,.93,.027,-.0275)
    for i in SIDES:
        if k=='ask21b':
            tube(a,'sgSlate',[(i*.125,y,line(y)-.05) for y,_ in levels],.021,12)
            a.line('sgWeb',.006,(i*.119,top-.021,z+shoulder),(i*.119,top+.032,z+shoulder),
                   (i*.174,top+.032,z+shoulder),(i*.174,top-.016,z+shoulder))
        elif not classic:
            tube(a,'sgLip',[(i*breadth*f*.805,y,line(y)-.045) for y,f in levels],.023,12)
            tube(a,'sgRed' if twinwin else 'sgLime',
                 [(i*(breadth*f*.805-.022),y,line(y)-.055) for y,f in levels],.0016)
    if classic:
        # Padded cutaway around the column in both fabric cockpit inserts.
        for i in SIDES:
            tube(a,'sgPiping',[(i*.083,.124,z-.106),(i*.082,.169,z-.026),
                  (i*.082,.149,z+.092),(i*.06,.142,z+.117),(0,.144,z+.121)],.003)
            tube(a,'sgSteel',[(i*breadth*.95,.139,z-.089),(i*breadth*.97,.159,z+.024),
                  (i*breadth*.968,.135,z+.134),(i*breadth*.932,.109,z+.218)],.003)
    elif k=='ask21b':
        # B's separate moulded strap slots and return around the shoulder edge.
        for i in SIDES:
            trim(a,'sgSlate',(i*.082,top-.005,line(top)+.023),(.075,.063,.028),.012)
            trim(a,'sgLip',(i*.082,top-.003,line(top)+.039),(.057,.019,.006),.006)
            a.pin('alloy',i*.082,top-.024,line(top)+.037,.004,.004)
            tube(a,'sgGrey',[(i*.137,top-.124,line(top-.124)-.045),
                   (i*.131,top-.039,line(top-.039)-.044),
                   (i*.108,top-.003,line(top)-.041)],.006)
    elif k=='arcus':
        for i in SIDES:
            # Two broad leather sections and a narrower crimson centre strip.
            tube(a,'sgWine',[(i*.101,.142,z-.092),(i*.101,.184,z-.035),
                    (i*.101,.168,z+.038),(i*.101,.155,z+.117),
                    (i*.101,.122,z+.199),(i*.101,.11,z+hip)],.003)
            tube(a,'sgWine',[(i*.083,y,line(y)-.039) for y,_ in levels],.003)
            trim(a,'sgCarbon',(i*.138,.155,z+hip-.068),(.021,.011,.056),.005,1)
    elif k=='ventus3':
        # Red U-shaped seat return with a dark binding around the stick boot.
        for i in SIDES:
            path=[(i*.068,.151,z-.084),(i*.068,.177,z-.032),
                  (i*.069,.161,z+.052),(i*.058,.151,z+.105),
                  (i*.036,.146,z+.128),(0,.145,z+.132)]
            tube(a,'sgLip',path,.005)
            tube(a,'sgPiping',[(u,v+.005,d) for u,v,d in path],.0014)
    else:
        for i in SIDES:
            # Me upholstery has diamond stitching within the lime welting.
            for j in range(4):
                y=.2+.057*j
                x=i*.038
                tube(a,'sgPiping',[(u,v,line(v)-.033) for u,v in
                      ((x-.025,y),(x,y+.027),(x+.025,y),(x,y-.027),(x-.025,y))],.0012,5)
    # Webbing over the crown to each upper anchor, lap belts and rotary buckle.
    buckle=z+hip-.068
    for i in SIDES:
        strap=[(i*.082,top-.082,line(top-.082)+.049),(i*.082,top+.022,line(top)+.047),
               (i*.082,top+.022,line(top)-.048)]
        strap.extend((i*x,y,line(y)-.047) for y,x in ((top-.051,.083),(.29,.075),(.18,.069)))
        strap.extend([(i*.053,.136,buckle+.036),(i*.022,.132,buckle)])
        shoulder_webbing(a,s.web,strap,.043,.003)
        for j in SIDES:
            tube(a,'sgWine' if twinwin else 'sgSteel',
                 [(x+.018*j,y,d-.002) for x,y,d in strap[3:]],.00083,5)
        trim(a,'sgLip',(i*.079,top-.096,line(top-.096)-.049),(.029,.035,.004),.002)
        a.box('sgPaper',(i*.079,top-.096,line(top-.096)-.052),(.02,.013,.001))
        for y in (top-.11,top-.086):
            a.pin('chrome',i*.081-.025,y,line(y)-.05,.004,.05,0)
        for step in SIDES:
            a.rod('alloy',(i*.081+step*.023,top-.11,line(top-.11)-.05),
                  (i*.081+step*.023,top-.086,line(top-.086)-.05),.003)
        a.loft(s.web,[[(i*x,y+dy,dz+buckle) for dy,dz in
                       [(-.002,-.023),(.002,-.023),(.002,.023),(-.002,.023)]]
                      for x,y in ((.013,.142),(.103,.145),(.163,.153),(.191,.109))])
        trim(a,'alloy',(i*.101,.147,buckle),(.035,.008,.053),.005,1)
        trim(a,s.web,(i*.101,.152,buckle),(.021,.005,.044),.003,1)
        a.pin('chrome',i*.19,.111,buckle-.014,.009,.028)
    a.pin('sgWeb',0,.124,buckle,.034,.024,1)
    a.pin('chrome',0,.148,buckle,.026,.006,1)
    a.pin('sgCarbon',0,.154,buckle,.02,.005,1)
    trim(a,'sgRed' if not twinwin else 'chrome',(0,.16,buckle),(.029,.006,.009),.004,1)
    head=z+shoulder+.035
    for i in SIDES:
        a.rod('alloy',(i*.043,top-.02,head),(i*.043,top+(.07 if classic and not rear else .136),head),.009)
    if classic and not rear:
        trim(a,'sgSteel',(0,top+.045,head),(.167,.079,.035),.024)
    else:
        a.pad('sgGrey' if trainer else 'sgLip',(0,top+.111,head),
              (.192 if trainer else .168,.15 if k=='ask21b' else .128,.067),.049,2,.016)
        a.pad('sgCool' if k=='ask21b' else s.cloth,(0,top+.11,head-.032),(.147,.092,.026),.033)
        for i in SIDES:
            tube(a,'sgWine' if twinwin else 'sgPiping',
                 [(i*.064,top+.084,head-.045),(i*.067,top+.114,head-.045),
                  (i*.058,top+.139,head-.045)],.0015)
    o.save(a,'Cabin instructor cradle' if rear else 'Cabin front cradle')


def stowage(o,k,s):
    a=Parts()
    end=s.second+s.back
    # Shallow shelf behind the last seat, supporting the headrest and kit.
    width=s.beam*1.43
    trim(a,s.lining,(0,.333,end-.12),(width,.029,.224),.027,1)
    for i in SIDES:
        a.rod('alloy',(i*.179,.092,end-.047),(i*.179,.327,end-.167),.012)
        a.pin('chrome',i*.18,.343,end-.196,.01,.009,1)
    if k=='ventus3':
        for i in SIDES:
            a.pad('sgCarbon',(i*.104,.403,end-.092),(.184,.104,.152),.027,1,.012)
            trim(a,'sgRed',(i*.104,.409,end-.092),(.032,.101,.158),.014,0)
            trim(a,'chrome',(i*.104,.462,end-.092),(.04,.01,.026),.005,1)
    elif k=='as33me':
        a.pad('sgSteel',(0,.386,end-.108),(.358,.09,.168),.029,1,.013)
        tube(a,'sgLip',[(-.17,.395,end-.191),(0,.395,end-.192),(.17,.395,end-.191)],.004)
        for i in SIDES:
            a.box('sgWeb',(i*.109,.434,end-.108),(.029,.007,.17))
        trim(a,'sgBlue',(0,.448,end-.1),(.173,.018,.136),.009,1)
        trim(a,'sgPaper',(0,.459,end-.1),(.112,.002,.031),.001,1)
    else:
        a.pad(s.cloth,(0,.397,end-.096),(.308,.09,.146),.021,1,.011)
        for i in SIDES:
            trim(a,s.web,(i*.078,.396,end-.096),(.036,.098,.152),.015,0)
    o.save(a,'Cabin aft shelf and soft kit')


def numerals(a,m,x,y,z,txt,size):
    # Raised markings on the LCDs and on the large mechanical faces.
    for j,char in enumerate(txt):
        cx=x+(j-(len(txt)-1)*.5)*size*.725
        if char=='.':
            a.box(m,(cx,y-size*.45,z),(.17*size,.14*size,.00052))
            continue
        mask=(119,36,93,109,46,107,123,37,127,111)[int(char)]
        for n,(u,v) in enumerate(((0,1),(-1,.5),(1,.5),(0,0),(-1,-.5),(1,-.5),(0,-1))):
            if mask&(1<<n):
                a.box(m,(cx+u*size*.22,y+v*size*.45,z),
                      (size*(.1 if u else .44),size*(.43 if u else .093),.00052))


def dial(a,x,y,z,r,kind):
    """Recessed glass, scale, hardware and one or two hands on a fixed dial."""
    a.rod('sgLip',(x,y,z-.004),(x,y,z+.008),r,36)
    a.rod('alloy',(x,y,z+.008),(x,y,z+.01),.903*r,36)
    a.rod('sgFace',(x,y,z+.01),(x,y,z+.011),.856*r,36)
    for i in SIDES:
        for j in SIDES:
            a.pin('alloy',x+i*r*.82,y+j*r*.82,z,.0021,.004)
    if kind=='radio':
        trim(a,'sgLCD',(x,y+.15*r,z+.012),(r*1.36,r*.69,.002),.002)
        numerals(a,'sgCarbon',x,y+.247*r,z+.0135,'123.50',r*.232)
        numerals(a,'sgCarbon',x,y-.036*r,z+.0135,'118.30',r*.184)
        for i in SIDES:
            a.pin('rubber',x+i*.45*r,y-r*.47,z+.011,.006,.013)
            a.pin('grey',x+i*.45*r,y-r*.47,z+.024,.004,.001)
        return
    if kind=='compass':
        trim(a,'sgCarbon',(x,y,z+.012),(r*1.45,r*.73,.002),.004)
        for i in range(-4,5):
            a.box('ivory',(x+i*r*.146,y-r*.16,z+.0135),(.001,r*(.31 if i%2==0 else .15),.0004))
        a.box('sgRed',(x,y+.008,z+.014),(.0015,.012,.0004))
        return
    # Marking positions and needles are illustrative, not a calibrated scale.
    for j in range(50):
        b=tau*j/50
        color='ivory'
        if kind=='speed' and 7<=j<=36:
            color='sgLeaf' if j<28 else 'sgYellow' if j<35 else 'sgRed'
        a.rod(color,(x+.817*r*sin(b),y+.817*r*cos(b),z+.0117),
              (x+.796*r*sin(b),y+.796*r*cos(b),z+.0117),
              r*(.061 if j%5==0 else .023),5)
        if j%5==0:
            a.rod(color,(x+.79*r*sin(b),y+.79*r*cos(b),z+.0117),
                  (x+.685*r*sin(b),y+.685*r*cos(b),z+.0117),.00076,5)
            numerals(a,'ivory',x+.535*r*sin(b),y+.535*r*cos(b),z+.01165,str(j//5),.155*r)
    for b,scale,dy in ((1.19 if kind=='speed' else 4.97 if kind=='alt' else 5.91,.731,0),
                       (2.64,.39,.0017)):
        a.rod('sgPaper',(x-.11*r*sin(b),y-.11*r*cos(b),z+.014+dy),
              (x+scale*r*sin(b),y+scale*r*cos(b),z+.014+dy),.00128,7)
        if kind!='alt':
            break
    a.pin('alloy',x,y,z+.012,.003,.005)


def screen(o,a,kind,x,y,z,w,h):
    trim(a,'sgLip',(x,y,z+.005),(w+.014,h+.021,.014),.009)
    a.box('ink',(x,y,z+.0125),(w,h,.002))
    o.displays.append(dict(kind=kind,centre=[x,y,z+.0144],w=w,h=h))
    for i in SIDES:
        for j in SIDES:
            a.pin('alloy',x+i*(w/2+.002),y+j*(h/2+.005),z+.012,.00165,.0013)
    if kind=='sail':
        for i in SIDES:
            a.pin('sgSteel',x+i*(w/2-.004),y+h/2+.005,z+.013,.005,.008)
            a.pin('sgCarbon',x+i*(w/2-.004),y-h/2-.011,z+.012,.009,.017)
            a.pin('chrome',x+i*(w/2-.004),y-h/2-.011,z+.029,.005,.001)
            for j in range(-2,3):
                trim(a,'sgSteel',(x+.014*j,y+i*(h/2+.005),z+.013),(.009,.004,.003),.001)


def toggles(o,a,y,z,offset):
    for i,ch,m in ((-1,'display','sgRed'),(1,'light','ivory')):
        x=i*offset
        a.pin('chrome',x,y,z,.009,.006)
        a.pin('sgLip',x,y,z+.006,.0067,.003)
        b=Parts()
        b.rod('alloy',(x,y,z+.011),(x,y-.007,z+.025),.0024)
        b.rod(m,(x,y-.006,z+.024),(x,y-.011,z+.035),.0052)
        o.joint(b,'Panel '+ch,ch,(x,y,z+.011),X,radians(-49))


def electric(o,a,y,z):
    # D-KLME: guarded starter above a separate controller, short vertical
    # demand lever left of the controller face. A single slot has two ranges.
    trim(a,'sgCarbon',(0,y,z+.006),(.11,.124,.018),.009)
    screen(o,a,'electric',.007,y-.019,z+.015,.042,.055)
    a.pin('sgSteel',.042,y-.015,z+.016,.008,.016)
    # Independent knurled knob, starter cage, legends and four cover screws.
    for angle in np.arange(12)*tau/12:
        a.pin('sgLip',.042+.007*cos(angle),y-.015+.007*sin(angle),z+.022,.0014,.011)
    for i in SIDES:
        for d in SIDES:
            a.pin('chrome',i*.049,y+.055*d,z+.015,.003,.003)
        a.rod('sgLip',(.009+i*.016,y+.046,z+.023),
              (.009+i*.009,y+.05,z+.028),.0028)
    for j in range(4):
        a.box('sgPaper',(.006,y-.054+j*.002,z+.017),(.024-j*.002,.001,.001))
    a.pin('sgWeb',.009,y+.033,z+.015,.013,.006)
    a.pin('sgRed',.009,y+.033,z+.021,.008,.007)
    for i in SIDES:
        trim(a,'sgLip',(.009+i*.016,y+.033,z+.023),(.005,.025,.016),.002)
    trim(a,'sgLip',(-.04,y-.003,z+.017),(.02,.103,.006),.005)
    for j in range(-3,4):
        a.box('sgPaper',(-.027,y+j*.014,z+.021),(.006,.001,.001))
    a.pin('sgSteel',.034,y+.046,z+.016,.006,.006)
    a.box('sgRed',(.045,y+.046,z+.019),(.006,.008,.007))
    b=Parts()
    # One throttle, no separate mast lever on D-KLME. The viewer drives
    # each rigid part with one channel, so the arrow-marked lower detent
    # and the hand grip have separate draggable surfaces on this same rail.
    # Throttle at zero represents the deployed, idle notch.
    base=(-.04,y-.011,z+.026)
    b.line('chrome',.004,base,(-.04,y-.011,z+.041),(-.049,y-.009,z+.052))
    b.pin('sgLip',-.062,y-.009,z+.052,.011,.029,0)
    b.pin('sgSteel',-.063,y-.009,z+.052,.007,.003,0)
    trim(b,'sgCarbon',(-.04,y-.01,z+.029),(.019,.014,.012),.003)
    o.joint(b,'Electric demand lever','power',base,X,0,(0,.045,0))
    detent=Parts()
    trim(detent,'sgCarbon',(-.04,y-.031,z+.029),(.025,.024,.014),.005)
    for d in SIDES:
        detent.rod('sgPaper',(-.04,y-.037,z+.037),
                   (-.04+d*.007,y-.029,z+.037),.0015)
    detent.box('sgPaper',(-.04,y-.028,z+.037),(.002,.013,.002))
    o.joint(detent,'Motor stow detent','mast',(-.04,y-.031,z+.029),X,0,(0,-.017,0))


# Half profiles. At every break specify the lower edge of the knee arch
# and the rounded upper brow, relative to the longeron. The extrusion
# runs laterally so no triangulated fan bridges either leg opening.
PROFILES={
    'ask21':[(0,-.212,.213),(.052,-.212,.213),(.067,-.109,.213),(.084,-.05,.213),
             (.119,-.01,.21),(.144,.002,.198),(.176,.003,.166),(.208,-.012,.109),(.239,-.034,.051),(.245,-.032,.012)],
    'ask21r':[(0,-.032,.187),(.126,-.032,.187),(.17,-.009,.172),(.246,-.004,.122),(.279,.001,.062)],
    'ask21b':[(0,-.194,.219),(.065,-.194,.218),(.08,-.079,.216),(.097,-.03,.211),
              (.13,.003,.202),(.16,.01,.191),(.193,.004,.149),(.231,-.022,.082),(.245,-.025,.025)],
    'ask21br':[(0,-.048,.239),(.07,-.043,.233),(.12,-.026,.212),(.145,-.009,.179),(.153,.008,.14),(.1535,.024,.064)],
    'arcus':[(0,-.182,.231),(.054,-.182,.23),(.071,-.081,.227),(.106,-.018,.218),
             (.144,.011,.199),(.174,.018,.178),(.211,.008,.144),(.243,-.018,.099),(.257,-.035,.046)],
    'arcusr':[(0,-.086,.184),(.089,-.086,.184),(.114,-.048,.181),(.143,-.025,.174),
              (.177,-.018,.158),(.192,-.012,.122),(.193,.004,.048)],
    'ventus3':[(0,-.155,.233),(.044,-.155,.233),(.059,-.079,.231),(.09,-.019,.221),
               (.121,.005,.195),(.145,.012,.168),(.175,.008,.134),(.212,-.01,.082),(.227,-.013,.026)],
    'as33me':[(0,-.197,.241),(.056,-.197,.232),(.069,-.085,.225),(.087,-.037,.213),(.113,-.009,.192),
              (.163,.004,.141),(.194,-.002,.102),(.22,-.022,.071),(.238,-.029,.03)]
}


def panel(o,k,s,station):
    rear=station>0
    a=Parts()
    trainer=k.startswith('ask')
    key=k+('r' if rear else '')
    curve=PROFILES[key]
    z=station-({'ask21':.338,'ask21b':.328,'arcus':.367,'ventus3':.345,'as33me':.366}[k]-
               (.012 if rear else 0))
    h=s.sill+(.032 if rear else 0)
    rows=[(-x,l,u) for x,l,u in curve[:0:-1]]+curve
    depth=.093 if rear else .19
    mat=('sgGrey' if k=='ask21b' else 'sgCarbon')
    a.loft(mat,[[(x,h+l,z),(x,h+u,z),(x,h+u-.012,z-depth),(x,h+l+.012,z-depth)]
                for x,l,u in rows])
    tube(a,'sgSteel' if k=='ask21b' else 'sgLip',[(x,h+u,z+.001) for x,l,u in rows],.011,12)
    # Moulded cheeks carry the forward pod into the coaming. The
    # instructor pod sits on the back of the front seat instead.
    if rear:
        length=.142 if k=='arcus' else .099
        trim(a,s.lining,(0,h+.017,z-depth-.5*length),(.196,.177,length+.012),.046)
        for i in SIDES:
            a.rod('alloy',(i*.061,h-.035,z-depth-.044),(i*.127,h-.112,z-depth-.117),.012)
    else:
        for i in SIDES:
            a.loft(s.lining,[[(i*x,s.sill+dy+v,z+d) for v,d in
                              ((0,-.012),(-.029,-.012),(-.029,-.149),(0,-.149))]
                             for x,dy in ((curve[-1][0]-.029,.047),(curve[-1][0]+.009,.012),
                                          (s.beam-.016,-.02),(s.beam-.006,-.031))])
        # Recessed hood with a taper to the forward ventilation intake.
        ribbon(a,mat,[[[(x*scale,h+u*rise+offset,d) for x,l,u in rows]
                       for offset in (0,-.012)]
                      for scale,rise,d in ((1,.93,z-depth+.003),(.88,.82,-.59),
                                           (.721,.559,-.706),(.579,.234,s.nose+.103))])
        if k=='ventus3':
            tube(a,'sgWeb',[(.101*cos(t),s.sill+.027,.044*sin(t)+s.nose+.073)
                            for t in np.linspace(pi,2*pi,25)],.007)
    for i in SIDES:
        a.pin('alloy',i*(curve[-1][0]-.012),h+.029,z,.004,.004)
    if key=='ask21':
        gauges=[(.062,.15,.047,'speed'),(-.15,.052,.042,'alt'),
                (-.071,.052,.034,'radio'),(0,.052,.031,'compass'),(.081,.053,.043,'alt')]
        screen(o,a,'vario',-.062,h+.15,z,.071,.071)
    elif key=='ask21r':
        gauges=[(.11,.134,.043,'speed'),(-.104,.04,.04,'alt'),(0,.041,.031,'compass'),(.103,.041,.04,'var')]
        screen(o,a,'vario',-.102,h+.135,z,.063,.063)
        trim(a,'sgPaper',(.191,h+.082,z+.002),(.06,.047,.003),.002)
        for j in range(5):
            a.box('sgSteel',(.19,h+.068+j*.007,z+.004),(.05,.002,.001))
    elif key=='ask21b':
        gauges=[(-.084,.158,.041,'speed'),(0,.166,.03,'radio'),(-.09,.064,.038,'alt'),
                (.089,.064,.038,'var'),(0,.06,.037,'compass')]
        screen(o,a,'vario',.084,h+.156,z,.061,.061)
    elif key=='ask21br':
        gauges=[(0,.163,.046,'speed'),(-.092,.139,.033,'radio'),(-.09,.05,.037,'alt'),
                (.008,.054,.04,'compass')]
        screen(o,a,'vario',.093,h+.133,z,.055,.055)
    elif k=='arcus':
        gauges=[(-.125,.106,.041,'speed'),(.119,.036,.032,'radio'),(-.118,.022,.034,'alt')]
        screen(o,a,'sail',0,h+(.049 if rear else .086),z,.117 if rear else .127,.185 if rear else .199)
        screen(o,a,'vario',.12,h+.115,z,.057,.055)
    elif k=='ventus3':
        gauges=[(-.104,.147,.036,'speed'),(-.106,.061,.034,'radio'),(.097,.059,.031,'alt'),
                (.162,.059,.028,'var'),(0,-.107,.028,'compass')]
        screen(o,a,'sail',0,h+.092,z,.102,.177)
        screen(o,a,'vario',.1,h+.144,z,.054,.06)
        a.pin('sgLip',-.181,h+.075,z,.021,.035)
        a.pin('sgYellow',-.181,h+.075,z+.035,.012,.007)
    else:
        gauges=[(-.115,.125,.035,'speed'),(-.167,.042,.032,'var'),
                (.115,.125,.035,'radio'),(.115,.044,.032,'compass')]
        screen(o,a,'sail',0,h+.105,z,.115,.181)
        screen(o,a,'vario',-.093,h+.043,z,.05,.05)
        a.pin('sgYellow',.174,h+.043,z,.019,.016)
        a.pin('sgRed',.174,h+.043,z+.016,.017,.022)
        a.rod('sgCarbon',(-.089,h+.19,z),(-.105,h+.22,z+.05),.004)
        a.pin('sgLip',-.105,h+.22,z+.05,.009,.01)
        electric(o,a,h-.13,z)
    for x,y,r,m in gauges:
        dial(a,x,h+y,z,r,m)
    if key in ('ask21','ask21r'):
        # Four visible mounting heads around each large mechanical dial.
        for x,y,r,mode in gauges:
            if r<.04:continue
            for i in SIDES:
                for j in SIDES:
                    a.pin('alloy',x+i*r*.788,h+y+j*r*.788,z,.0027,.005)
        if rear:
            trim(a,'sgSteel',(-.196,h+.075,z+.003),(.074,.039,.009),.006)
            for j in range(3):
                a.box('sgFace',(-.196,h+.065+j*.009,z+.009),(.06,.003,.004))
    elif k=='ask21b':
        for i in SIDES:
            u=i*(.091 if rear else .163)
            v=h+(.195 if rear else .082)
            trim(a,'sgLip',(u,v,z+.002),(.044,.024,.006),.004)
            for j in range(3):
                a.box('sgCool',(u,v-.007+j*.007,z+.006),(.035-j*.005,.002,.002))
    elif k=='arcus':
        for i in SIDES:
            # Control keys flanking the portrait display, inboard of the dials.
            for j in range(5):
                a.box('sgSteel',(i*(.072 if rear else .075),h+.042+j*.021,z+.008),
                      (.007,.015,.016))
                a.box('sgPaper',(i*(.072 if rear else .075),h+.042+j*.021,z+.017),
                      (.003,.005,.002))
    elif k=='ventus3':
        # Port release and paired sockets beneath the airspeed instrument.
        for i in SIDES:
            a.pin('sgSteel',-.167+i*.01,h+.124,z,.007,.01)
            a.pin('sgLip',-.167+i*.01,h+.124,z+.01,.004,.003)
        a.pin('sgYellow',-.181,h+.075,z+.042,.007,.003)
        for i in range(4):
            a.box('sgGrey',(-.106,h+.009+i*.004,z+.002),(.044,.0015,.002))
    # Jack sockets with plated collars and grouped instrument placards.
    for i in SIDES:
        if key not in ('arcusr','ask21br'):
            for j in range(2):
                x=i*(.136+.014*j)
                y=h+(.1 if k!='as33me' else .085)
                if k in ('arcus','as33me') or (k=='ventus3' and i>0):
                    continue
                a.pin('chrome',x,y,z,.005,.004)
                a.pin('ink',x,y,z+.004,.003,.002)
                a.box('sgPaper',(x,y+.01,z+.001),(.01,.002,.001))
    if not trainer:
        trim(a,'sgLip',(0,h+(.165 if rear else .214),z+.003),(.049,.012,.006),.002)
        for j in range(6):
            a.box('ivory',((j-2.5)*.006,h+(.165 if rear else .214),z+.0065),
                  (.003,.005 if j!=2 else .001,.001))
    if not rear:
        toggles(o,a,h+(-.058 if trainer else -.032),z,.026 if not trainer else .034)
        if trainer:
            trim(a,'sgLip',(0,h-.119,z+.004),(.085,.041,.009),.005)
            numerals(a,'sgLCD',0,h-.119,z+.01,'1200',.014)
            a.pin('sgSteel',0,h+.212,z-.09,.018,.023,1)
            a.rod('sgLip',(0,h+.234,z-.09),(.085,h+.242,z-.072),.005)
            trim(a,'sgRed',(.085,h+.242,z-.072),(.04,.016,.027),.007,1)
        if k=='arcus':
            dial(a,0,h-.117,z,.033,'compass')
    o.save(a,'Flight instruments aft' if rear else 'Flight instruments forward')
    return z


def column(o,k,z,name):
    a,b=Parts(),Parts()
    trainer=k.startswith('ask')
    trim_release=k in ('as33me','arcus')
    height,bend,radius,roll,pitch={
        'ask21':(.371,-.014,.017,14.5,16),'ask21b':(.354,.003,.016,15,15),
        'arcus':(.385,-.024,.022,16,14),'ventus3':(.338,-.007,.018,13,16),
        'as33me':(.35,-.013,.021,15,13.5)}[k]
    pv=(0,.131,z)
    trim(a,'sgCarbon',(0,.111,z),(.145 if trainer else .115,.023,.183),.033,1)
    trim(a,'sgSteel',(0,.121,z),(.104,.005,.169),.032,1)
    # Bellows narrow towards the shaft. Their bottom rolls with the column.
    rows=[]
    for j,r in enumerate((.034,.029,.031,.023,.026,.018,.02,.014)):
        rows.append([(r*cos(t),.14+.007*j,z+r*1.17*sin(t))
                     for t in np.arange(16)*tau/16])
    b.loft('sgWeb' if k!='ask21b' else 'sgGrey',rows)
    b.rod('chrome',pv,(0,height-.086,z+bend),.011,14)
    contour={
        'ask21':[(0,1),(.14,1.1),(.22,1),(.81,1),(.92,1.17),(1,1.05)],
        'ask21b':[(0,.79),(.14,.98),(.26,1.12),(.46,.96),(.78,1.02),(.93,1.23),(1,1)],
        'arcus':[(0,.76),(.2,.98),(.6,.84),(.82,.93),(.97,1.25),(1,1.19)],
        'ventus3':[(0,1.32),(.13,.99),(.5,.88),(.81,.92),(.94,1.3),(1,1.2)],
        'as33me':[(0,.82),(.29,.93),(.63,1.03),(.83,.96),(1,1.2)]}[k]
    def centre(t):
        return (-.014*t*t if trim_release else 0,height+(t-1)*.11,
                z+bend+(.013 if k=='as33me' else -.006)*sin(t*pi))
    def ring(t,r):
        x,y,d=centre(t)
        return [(x+r*radius*cos(v),y,d+r*radius*1.1*sin(v)) for v in np.arange(18)*tau/18]
    b.loft('sgCarbon' if k!='ventus3' else 'sgFelt',[ring(t,r) for t,r in contour])
    if trim_release:
        x,y,d=centre(1)
        b.pin('sgLip',x,y-.005,d-.003,.032,.029)
        b.pin('sgSteel',x,y-.005,d+.026,.03,.002)
        count=8 if k=='as33me' else 6
        for j in range(count):
            t=j*tau/count
            b.pin('sgRed' if j==0 and k=='arcus' else 'sgWeb',
                  x+.021*sin(t),y-.005+.021*cos(t),d+.028,.005,.003)
        b.pin('sgCarbon',x,y-.005,d+.028,.009,.007)
        b.pin('sgSteel',x,y-.005,d+.035,.006,.002)
        if k=='as33me':
            b.line('sgLeaf',.004,(.012,height-.027,d),(.021,height-.025,d-.025),
                   (.021,height-.076,d-.023))
    else:
        for j in range(5 if k=='ventus3' else 3):
            t=.2+j*.106
            b.loft('sgLip',[ring(t,1.055),ring(t+.023,1.055)])
        b.pin('chrome',0,height,z+bend,.008,.006,1)
        b.pin('ivory' if trainer else 'sgCarbon',0,height+.006,z+bend,.006,.004,1)
    o.joint(b,name+' control stick','ailerons',pv,Z,radians(roll))
    o.rig[-1]['pitch']=radians(pitch)
    if trainer:
        b=Parts()
        px=-.064
        b.box('alloy',(px,.165,z),(.006,.067,.013))
        trim(b,'sgLeaf',(px,.201,z),(.016,.032,.029),.007,0)
        o.joint(b,name+' spring trim','trim',(px,.132,z),X,radians(20))
    o.save(a,'Pedestal '+name+' gaiter')


def pedals(o,k,s,z,name):
    a=Parts()
    rear=bool(z)
    c=.237 if rear else (.111 if k=='as33me' else .122)
    y=.143 if rear else .065
    d=z-(.628 if rear else .67)
    w=.061 if rear else .102 if k=='as33me' else .093
    h=.125 if rear else .164
    for i in SIDES:
        x=i*c
        # Aft footwells pass on either side of the forward backrest.
        a.pin('sgSteel',x,y-.031,d-.131,.009,.285)
        trim(a,'sgCarbon',(x,y-.023,d),(w+.006,.027,.12),.01,1)
        b=Parts()
        pv=(x,y,d)
        b.pin('chrome',x-w*.47,y,d,.008,w*.94,0)
        if k=='as33me':
            profile=[(0,.8,0),(.2,.65,.04),(.54,.75,0),(.81,1,-.03),(1,.6,-.176)]
            b.loft('sgCarbon',[[(x+i*off*w+u,y+h*t,d+v-.017*t)
                                for v,u in arc(.014,w*f,.006,3)] for t,f,off in profile])
            for j in range(9):
                v=j*.086+.105
                b.rod('sgWine',(x-w*.215,y+h*v,d-.017*v+.008),
                      (x+w*.215,y+h*(v+.075),d-.017*(v+.075)+.008),.002,6)
            b.rod('alloy',(x-i*.034,y,d),(x-i*.04,y+.123,d-.031),.005)
        elif k.startswith('ask'):
            for side in SIDES:
                b.rod('alloy',(x+side*w*.4,y,d),(x+side*w*.4,y+h,d-.025),.005)
            b.pin('sgSteel',x-w*.46,y+h,d-.025,.012,w*.92,0)
            for j in range(7):
                b.pin('rubber',x+w*(j-3)*.11-.003,y+h,d-.025,.013,.006,0)
            if k=='ask21b':
                trim(b,'sgWeb',(x,y+h*.65,d-.012),(w*.92,h*.38,.017),.009)
                for j in range(4):
                    b.box('sgSteel',(x,y+h*(.514+.087*j),d-.002),(w*.71,.004,.003))
        else:
            b.rod('alloy',pv,(x,y+h*.88,d-.019),.012)
            trim(b,'sgLip',(x,y+h*.687,d-.009),(w,h*.663,.02),.021)
            for j in range(5):
                b.pin('sgFelt',x-.41*w,y+h*(.47+.108*j),d+.001,.004,w*.82,0)
        o.joint(b,name+(' port' if i<0 else ' starboard')+' pedal','rudder',pv,X,
                -i*radians(16 if rear else 19))
    if not rear:
        trim(a,'sgSteel',(0,.049,d+.137),(.051,.055,.399),.018,1)
        a.pin('chrome',0,.066,d+.282,.004,.104)
        a.pin('sgGrey',0,.066,d+.386,.013,.024)
    o.save(a,'Pedestal '+name+' pedal tracks')


def side_controls(o,k,s,z,name):
    w=s.beam
    a=Parts()
    trainer=k.startswith('ask')
    v3=k=='ventus3'
    me=k=='as33me'
    rear=bool(z)
    for i in SIDES:
        # Shallow cheek panels and recessed side console on each side.
        dz=(-.308,-.272,-.09,.104,.345,.449,.494)
        def inboard(y):
            return w-.014-.034*((s.sill-y)/.27)**2
        path=[(.176,.012),(.195,.008),(.254,.003),(.33,.003),(s.sill-.038,.002),
              (s.sill-.011,.01)]
        mat='sgSteel' if k=='ask21' else 'sgSlate' if k=='ask21b' else 'sgCarbon'
        # The rear pilot can see the end of the front sill. Cap each
        # height interval separately to follow the concave side profile.
        edge=[(i*(inboard(y)+r),y) for y,r in path]
        outer=[(x+i*.012,y) for x,y in edge]
        section=edge+outer[::-1]
        if i>0:
            section.reverse()
        base=len(a.groups[mat][0])
        a.loft(mat,[[(x,y,z+u) for x,y in section] for u in dz],False)
        count=len(section)
        for start,front in [(base,True),(base+(len(dz)-1)*count,False)]:
            for j in range(len(path)-1):
                l,r=start+j,start+count-1-j
                for tri in ((l,l+1,r),(r,l+1,r-1)):
                    a.groups[mat][1].append(tri[::-1] if front else tri)
        tube(a,'sgCool' if trainer else 'sgPiping',
             [(i*(w-.016),s.sill-.029,z+u) for u in dz],.003)
        if not trainer:
            tube(a,'sgLime' if me else 'sgWine',
                 [(i*(inboard(.163)-.006),.163,z+u) for u in dz[:4]],.0018)
        for u in (-.264,-.113,.208,.439):
            a.pin('alloy',i*(w-.017)-.002,s.sill-.033,z+u,.004,.005,0)
    # Left high and low runners. Leave the matching dark travel slots open
    # in front of the captive pins, with the slides clear of the trim.
    x=w-.047
    def runner(side,y,start,length,channel,tag,m,grip):
        d=z+start
        # Lower runners on the Arcus sit further inboard on the return
        # of the curved side console, below the brake and flap tracks.
        px=side*(x-(.017 if k=='arcus' and y<.25 else 0))
        trim(a,'sgLip',(px+side*.028,y,d+.5*length),(.012,.038,length+.076),.009,0)
        trim(a,'sgSteel',(px+side*.02,y,d+.5*length),(.004,.012,length+.043),.004,0)
        for j in (0,1):
            a.rod('chrome',(px+side*.031,y,d-.03+j*(length+.06)),
                  (side*(w-.008),y,d-.03+j*(length+.06)),.007)
        if channel in ('flaps','trim'):
            for j in range(8 if channel=='flaps' else 5):
                dz=d+length*j/(7 if channel=='flaps' else 4)
                a.box('ivory',(px+side*.019,y+.019,dz),(.003,.01,.002))
        b=Parts()
        if channel=='trim':
            d+=length*.5
            length*=.5
        b.pin('alloy',min(px+side*.016,px-side*.021),y,d,.006,.037,0)
        u=px-side*.019
        if grip=='down' and k=='arcus':
            b.pin('chrome',u,y-.025,d,.008,.029,1)
            b.pin('sgBlue',u,y-.031,d,.015,.009,1)
            b.loft(m,[[(u+r*cos(t),y-q,d+.005*q/.081+r*sin(t))
                       for t in np.arange(18)*tau/18] for q,r in
                      ((.031,.014),(.047,.016),(.078,.017),(.085,.013),(.088,.008))])
        elif grip=='cross':
            b.pin(m,u-.01,y,d,.015,.053,0)
            b.pin('sgGrey',u-.008,y,d,.0156,.005,0)
            b.pin('ivory',u+.031,y,d,.0156,.003,0)
        elif grip=='blade':
            trim(b,m,(u,y+.009,d),(.031,.043,.026),.011)
            b.pin('chrome',u,y+.006,d+.013,.004,.002)
        else:
            direction=-1 if grip=='down' else 1
            height=.035 if channel=='trim' else .067 if channel=='gear' else .079
            r=.01 if channel=='trim' else (.016 if grip=='down' else .013)
            shift=-.016 if k=='arcus' and grip=='up' else 0
            b.loft(m,[[(u+r*f*cos(t),y+direction*q*height,d+shift*q+r*f*sin(t))
                       for t in np.arange(14)*tau/14] for q,f in
                      ((0,.7),(.14,1),(.37,.87),(.73,.96),(.91,1.13),(1,.92))])
            for j in range(6 if v3 else 1):
                q=.24+.102*j
                b.pin('sgSteel',u,y+direction*height*q,d+shift*q,r*1.016,.002,1)
        o.joint(b,name+' '+tag,channel,(px,y,d),X,0,(0,0,length))

    if trainer:
        runner(-1,.322,-.222,.194,'spoilers','airbrake','sgBlue',
               'blade' if k=='ask21' else 'cross')
        # Narrow green trim position index visible on both newer side panels.
        if k=='ask21b':
            trim(a,'sgLip',(-x,.275,z+.053),(.027,.014,.17),.006,1)
            b=Parts()
            b.box('sgLeaf',(-x,.288,z+.053),(.007,.011,.011))
            for j in range(-4,5):
                a.box('sgPaper',(-x+.01,.283,z+.053+j*.016),(.006,.002,.002))
            for j in SIDES:
                a.pin('alloy',-x,.282,z+.053+j*.077,.003,.003,1)
            o.joint(b,name+' trim pointer','trim',(-x,.288,z+.053),X,0,(0,0,.058))
    else:
        if v3:
            runner(-1,.301,-.212,.204,'spoilers','airbrake','sgBlue','up')
            runner(-1,.19,-.078,.164,'flaps','flap selector','sgWeb','up')
        else:
            runner(-1,.31,-.194,.173 if me else .203,'spoilers','airbrake',
                   'sgBlue' if me else 'sgWeb','down')
            runner(-1,.388,-.189,.185,'flaps','flap selector','sgLip','cross' if me else 'blade')
        runner(-1,.195 if me else .205,.115,.133,'trim','trim index','sgLeaf','up')
        runner(1,.234,-.097,.216 if me else .185,'gear','gear handle','sgWeb','blade' if me else 'up')
    # Tow release, eyeball vent, pockets, radio boom and side references.
    if not v3:
        yy=.383 if trainer else .318
        xx=-w+.082 if k!='arcus' else -.067
        a.pin('chrome',xx,yy,z-.322,.004,.073)
        if trainer:
            a.pin('sgYellow',xx,yy,z-.249,.019,.023)
        else:
            a.pin('sgYellow',xx-.026,yy,z-.25,.009,.052,0)
            for i in SIDES:
                a.pin('sgYellow',xx+i*.024-.004,yy,z-.25,.013,.008,0)
    yy=s.sill-.071
    a.pin('sgCarbon',w-.06,yy,z-.174,.031,.049,0)
    a.pin('sgGrey',w-.064,yy,z-.174,.026,.005,0)
    a.pin('sgLip',w-.07,yy,z-.174,.021,.008,0)
    for i in range(3):
        a.box('alloy',(w-.071,yy+.009*(i-1),z-.174),(.002,.002,.035))
    if k=='ask21b':
        # Swivel nozzle in a moulded boss, right-side placard and the
        # shorter upright microphone seen in the B front cockpit.
        a.loft('sgSlate',[[(w-.029+r*cos(t),yy+r*sin(t),z+d)
                          for t in np.arange(20)*tau/20] for d,r in
                         ((-.238,.027),(-.187,.041),(-.139,.037),(-.074,.018))])
        a.pin('sgWeb',w-.083,yy,z-.174,.018,.02,0)
        a.pin('sgSteel',w-.088,yy,z-.174,.011,.006,0)
        a.pin('sgLip',w-.09,yy,z-.174,.007,.003,0)
        tube(a,'sgWeb',[(w-.036,.313,z+.186),(w-.064,.34,z+.174),
                        (w-.086,.422,z+.171),(w-.087,.46,z+.172)],.005)
        a.pin('sgWeb',w-.087,.454,z+.172,.012,.047,1)
        trim(a,'sgLip',(w-.037,.265,z-.094),(.053,.052,.125),.019,0)
        for j in range(5):
            a.box('sgSteel',(w-.065,.253+j*.006,z-.094),(.004,.002,.09))
    elif not me:
        tube(a,'sgWeb' if k!='ask21' else 'chrome',
             [(w-.041,.307,z+.265),(w-.064,.348,z+.213),
              (w-.112,.376,z+.192),(w-.148,.388,z+.228)],.005)
        a.rod('sgWeb',(w-.148,.388,z+.228),(w-.176,.393,z+.253),.011)
    for i in SIDES:
        if trainer and i<0:
            continue
        p=i*(w-.042)
        if v3:
            # Gathered pocket hems with a contrasting red piping seam.
            for j in range(12):
                u=z+.209+j*.019
                a.rod('sgCarbon',(p-i*.019,.332,u),(p-i*.023,.349,u-.005),.004)
            a.rod('sgWine',(p-i*.022,.327,z+.182),(p-i*.022,.327,z+.442),.002)
        lo=.191 if not rear and s.second else .135
        a.pad('sgGrey' if trainer else 'sgLip',(p,.306,z+.315),
              (.034,lo*.637,.291),.026,0,.009)
        tube(a,'sgLime' if me else 'sgRed' if not trainer else 'sgWeb',
             [(p-i*.018,.306+lo*.27,z+.18+.013*j) for j in range(21)],.002)
    if k=='arcus':
        trim(a,'sgPaper',(-w+.027,.388,z+.155),(.013,.096,.099),.007,0)
        trim(a,'sgCarbon',(-w+.035,.388,z+.155),(.005,.092,.095),.005,0)
        a.box('sgPaper',(-w+.038,.41,z+.155),(.002,.006,.05))
        for i in SIDES:
            a.pin('chrome',-w+.038,.354,z+.155+i*.032,.005,.004,0)
        for j in range(4):
            a.box('sgCool',(-w+.038,.374+j*.006,z+.149),(.002,.002,.053-.006*j))
        for u in (-.225,-.16):
            trim(a,'sgWeb',(-w+.018,.372,z+u),(.006,.034,.058),.003,0)
            for j in range(4):
                a.box('ivory',(-w+.022,.362+j*.006,z+u),(.002,.001,.043-.004*j))
    else:
        trim(a,'sgLip',(w-.024,.366,z+.015),(.007,.07,.118),.003,0)
        for i in range(7):
            a.box('ivory',(w-.028,.341+i*.008,z+.016),(.002,.002,.083 if i%3 else .049))
    o.save(a,'Cabin rear side fittings' if rear else 'Pedestal port and starboard rails')


def cameras(o,k,s,front,rear):
    labels=[]
    def add(eye,target,fov,zh,en,ja):
        o.view(eye,target,fov)
        labels.append([zh,en,ja])
    h=s.sill
    z=s.second
    end=z+s.back
    add((0,h+.251,.311),(0,h+.043,front),49,
        '駕駛視野','Pilot view','操縦席からの視界')
    add((.013,h+.112,.199),(0,h+.049,front),45,
        '飛行儀表','Flight instruments','飛行計器')
    add((.19,.523,.184),(-.039,.247,-.018),59,
        '操縱桿與配平','Column and trim','操縦桿とトリム')
    add((0,.167,-.213),(0,.147,-.668),39,
        '方向舵踏板','Rudder pedals','方向舵ペダル')
    if k=='as33me':
        add((.121,.37,-.078),(0,.309,front),38,
            '電動推進控制器','Electric drive controller','電動推進コントローラー')
    else:
        add((.046,.526,.161),(-s.beam+.052,.304,-.083),48,
            '左側減速板手柄','Port airbrake handle','左側のエアブレーキレバー')
    if z:
        add((.114,.903,z-.225),(0,.332,z+.347),65,
            '後座與肩帶','Rear seat and harness','後席と肩ベルト')
        add((0,h+.284,z+.382),(0,h+.062,rear),53,
            '後座儀表','Rear instrument panel','後席の計器盤')
        add((-.153,.59,z+.225),(.115,.256,z-.108),62,
            '後座雙重操縱裝置','Rear dual controls','後席の操縦装置')
        add((-.109,.863,-.2),(0,.34,.352),65,
            '前座椅殼','Front seat shell','前席のシートシェル')
    else:
        add((-.118,.83,-.226),(0,.268,.368),61,
            '座椅與肩帶','Seat and harness','シートと肩ベルト')
        add((.112,.573,.018),(0,.144,.268),49,
            '腰帶與中央帶扣','Lap belt and buckle','腰ベルトとバックル')
        add((-.107,.514,.208),(.257,.264,-.016),46,
            '起落架與通風口','Gear and side vent','脚レバーと通風口')
        add((.078,.566,.243),(-.247,.31,-.031),49,
            '襟翼與減速板','Flaps and airbrakes','フラップとエアブレーキ')
    add((.174,.794,end-.273),(0,.399,end-.109),59,
        '椅背後的收納架','Behind the seat','座席後方の収納棚')
    add((-.402,2.996 if z else 2.047,.685 if z else .194),(0,.251,.48 if z else .021),64,
        '座艙配置俯視','Cockpit layout','座席配置の俯瞰')
    add((-2.424 if z else -1.66,1.55,.922),(0,.421,.512 if z else .012),52,
        '座艙罩與艙緣','Canopy and coaming','キャノピーとコーミング')
    if k=='as33me':
        add((-.071,.333,front+.218),(-.029,.281,front+.026),35,
            '馬達伸收卡位與功率桿','Motor detent and power lever','モーター格納位置と出力レバー')
    return labels


def build(o,k):
    s=PODS[k]
    shell(o,k,s)
    stowage(o,k,s)
    panels=[]
    for z in ([0,s.second] if s.second else [0]):
        name='Rear' if z else 'Front'
        seating(o,k,s,z)
        panels.append(panel(o,k,s,z))
        column(o,k,z,name)
        pedals(o,k,s,z,name)
        side_controls(o,k,s,z,name)
    return dict(suite=s.suite,deck=s.deck,engines=int(k=='as33me'),width=2*s.beam,
                height=s.crown,seats=len(panels),labels=cameras(o,k,s,panels[0],panels[-1]))
