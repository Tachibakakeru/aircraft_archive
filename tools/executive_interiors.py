"""Independent cutaway interiors, metres. X starboard, Y up, -Z towards nose.

The separate scene preserves the original aircraft (including legacy seat
inserts) and allows a view through the frames without cutting that airframe.
All web / Blender / glTF meshes are built here. See executive-interiors.md.
"""
from typing import NamedTuple
from pathlib import Path
from math import pi, sin, cos, tau
import json
import numpy as np
from detail_an225 import Kit, pack, PALETTE

ROOT = Path(__file__).resolve().parents[1]


class Layout(NamedTuple):
    suite: str
    deck: str  # panel geometry and pedestal family
    stick: bool
    engines: int
    width: float
    height: float
    # Illustrative saloon geometry. Windows are for the visible section.
    length: float
    windows: int
    pane: tuple
    aft: str
    leather: str
    veneer: str
    # Windshield post position, rake and side-window division
    post: float
    rake: float
    quarter: float


CLASSIC_CJ = {"cj1","cj2","cj3","cj4"}


def cabin_windows(k, s, sign):
    # Forward RH light takes the place of the entry area in the extended cabin.
    n=s.windows+(sign>0 and k=="cj4")
    return [2+(j+.5)*s.length/n for j in range(n)]


SPECS = {
    'cj1': Layout('Pro Line 21', '525', False,2, 1.47,1.45, 2.648,4,(.275,.354),'wall','camel','honey',.514,.277,.213),
    'cj2': Layout('Pro Line 21', '525A',False,2, 1.47,1.45, 3.482,6,(.266,.354),'pair','bone','walnut',.514,.277,.213),
    'cj3': Layout('Pro Line 21', '525B',False,2, 1.47,1.45, 3.835,7,(.276,.356),'pair','silk','espresso',.514,.277,.213),
    'cj4': Layout('Pro Line 21', '525C',False,2, 1.47,1.45, 4.189,5,(.273,.366),'pair','sand','ebony',.571,.332,.271),
    'g400': Layout('Symmetry', 'GVII', True,2, 2.31,1.88, 5.18,4,(.704,.51),'pair','sand','walnut',.68,.36,.12),
    'g500': Layout('Symmetry', 'GVII', True,2, 2.31,1.88, 5.74,5,(.704,.51),'sofa','camel','honey',.68,.36,.12),
    'g600': Layout('Symmetry', 'GVII', True,2, 2.31,1.88, 6.43,6,(.704,.51),'dining','bone','ebony',.68,.36,.12),
    'g700': Layout('Symmetry', 'GVIII', True,2, 2.49,1.91, 7.20,6,(.718,.52),'dining','silk','walnut',.71,.39,.17),
    'g800': Layout('Symmetry', 'GVIII', True,2, 2.49,1.91, 6.84,6,(.718,.52),'sofa','sand','espresso',.71,.39,.17),
    'cl3500': Layout('Pro Line 21 Advanced', 'CL', False,2, 2.19,1.83, 5.18,6,(.35,.42),'club','bone','espresso',.63,.30,.21),
    'cl650': Layout('Vision', 'CL', False,2, 2.41,1.83, 5.85,7,(.37,.435),'sofa','camel','honey',.61,.32,.28),
    'global5500': Layout('Vision', 'BD', False,2, 2.41,1.88, 6.29,7,(.39,.465),'sofa','silk','ebony',.69,.38,.25),
    'global6500': Layout('Vision', 'BD', False,2, 2.41,1.88, 6.94,8,(.39,.465),'dining','bone','walnut',.69,.38,.25),
    'global7500': Layout('Vision', 'BD7', True,2, 2.44,1.88, 7.22,8,(.463,.519),'media','sand','espresso',.72,.42,.10),
    'global8000': Layout('Vision', 'BD7', True,2, 2.44,1.88, 7.49,8,(.463,.519),'dining','silk','ebony',.72,.42,.10),
    'f2000lxs': Layout('EASy', 'DA', False,2, 2.34,1.88, 5.71,7,(.35,.43),'dining','sand','honey',.61,.34,.30),
    'f900lx': Layout('EASy', 'DA', False,3, 2.34,1.88, 6.38,8,(.35,.43),'sofa','sand','walnut',.61,.34,.30),
    'f6x': Layout('EASy IV', 'DAX', True,2, 2.58,1.98, 6.61,8,(.43,.48),'dining','silk','walnut',.72,.43,.16),
    'f8x': Layout('EASy', 'DAX', True,3, 2.34,1.88, 6.91,9,(.369,.436),'media','bone','ebony',.68,.405,.15),
    'phenom100ex': Layout('Prodigy Touch', 'P', False,2, 1.55,1.50, 2.57,3,(.335,.388),'wall','bone','espresso',.538,.29,.19),
    'phenom300ev': Layout('Prodigy Touch', 'P', False,2, 1.55,1.50, 3.87,5,(.336,.39),'pair','ash','ebony',.552,.31,.21),
    'praetor500e': Layout('Pro Line Fusion', 'E', True,2, 2.08,1.83, 5.06,6,(.38,.436),'club','sand','ebony',.63,.32,.24),
    'praetor600e': Layout('Pro Line Fusion', 'E', True,2, 2.08,1.83, 5.85,7,(.38,.436),'sofa','silk','espresso',.65,.33,.24),
    'citationm2': Layout('G3000', 'CJ', False,2, 1.47,1.45, 2.61,4,(.264,.354),'wall','camel','ebony',.519,.28,.22),
    'citationcj3': Layout('G3000', 'CJ', False,2, 1.47,1.45, 3.72,5,(.271,.358),'pair','silk','walnut',.53,.29,.23),
    'citationcj4': Layout('G3000 PRIME', 'CJ4', False,2, 1.47,1.45, 4.15,6,(.274,.36),'pair','sand','walnut',.544,.32,.26),
    'citationxls': Layout('Pro Line 21', 'XLS', False,2, 1.68,1.73, 4.46,6,(.301,.394),'pair','bone','walnut',.56,.30,.265),
    'citationlat': Layout('G5000', 'LAT', False,2, 1.96,1.83, 5.19,7,(.34,.43),'club','sand','ebony',.635,.37,.24),
    'c750': Layout('Primus 2000', 'CX', False,2, 1.68,1.73, 5.14,6,(.278,.379),'club','bone','espresso',.563,.341,.216),
    'c750p': Layout('G5000', 'LON', False,2, 1.68,1.73, 5.53,6,(.278,.379),'club','sand','walnut',.563,.341,.216),
    'citationlong': Layout('G5000', 'LON', False,2, 1.96,1.83, 5.65,8,(.34,.43),'sofa','ash','walnut',.65,.386,.22)
}

PALETTE.update(sand=(.77,.65,.50), silk=(.84,.825,.777), camel=(.53,.314,.154),
               bone=(.715,.68,.624), ash=(.114,.157,.202), walnut=(.194,.076,.041),
               honey=(.41,.186,.074), espresso=(.081,.039,.034), ebony=(.05,.044,.05),
               shell=(.746,.725,.684), edge=(.445,.423,.393), champagne=(.653,.525,.373),
               charcoal=(.029,.036,.045), bezel=(.008,.012,.018), bay=(.06,.078,.099),
               suede=(.158,.178,.209), ink=(.004,.009,.015), fog=(.391,.454,.5),
               cyan=(.018,.449,.61), green=(.034,.69,.338), amber=(1,.56,.051),
               hull=(.43,.54,.59), cream=(1,.863,.613), blue=(.164,.335,.502))


def arc(w,h,r,n=5):
    r=min(w*.49,h*.49,r)
    for i,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(n):
            t=pi*.5*(i+j/(n-1))
            yield (u*(w/2-r)+r*cos(t),v*(h/2-r)+r*sin(t))


class Parts(Kit):
    def pad(self,mat,centre,size,r=.018,axis=2,lip=.004):
        # Rounded perimeter, two soft shoulders and a flat centre.
        i,j=(axis+1)%3,(axis+2)%3
        w,h,t=size[i],size[j],size[axis]
        l=min(lip,t*.39,r*.71,w*.17,h*.17)
        sections=[]
        for d,b in [(-t/2,l),(-t/2+l*.3,l*.25),(-t/2+l,0),
                    (t/2-l,0),(t/2-l*.3,l*.25),(t/2,l)]:
            row=[]
            for a,c in arc(w-2*b,h-2*b,r-b):
                v=list(centre)
                v[i]+=a
                v[j]+=c
                v[axis]+=d
                row.append(v)
            sections.append(row)
        self.loft(mat,sections)

    def pin(self,mat,x,y,z,r,h,axis=2):
        a=[x,y,z]
        b=a.copy()
        b[axis]+=h
        self.rod(mat,a,b,r,12)


class Interior:
    def __init__(self,k):
        self.id=k
        self.s=SPECS[k]
        self.meshes=[]
        self.rig=[]
        self.displays=[]
        self.chairs=[]
        self.views=[]

    def save(self,kit,name,motion=None):
        for mat,(v,f) in kit.groups.items():
            mesh=pack(name+' '+mat,mat,np.asarray(v)*7,f)
            if motion:mesh['joint']=motion
            self.meshes.append(mesh)

    def joint(self,kit,name,ch,pv,ax,angle,slide=None):
        if ch=='steer':
            from steering import mount
            pv=mount(self,kit,name,pv,ax)
        self.rig.append(dict(id=name,channel=ch,pv=pv,ax=ax,angle=angle,slide=slide))
        if ch=='steer':
            from steering import closeup
            self.rig[-1]['view']=closeup(self.id,self.rig[-1])
        self.save(kit,name,name)

    def build(self):
        variant=getattr(self,'derivative',self.id)
        if variant=='p180':
            self.s=self.s._replace(post=.506,rake=.349,quarter=.226)
        self.flightdeck()
        # Passenger cross sections are separate from the flight-deck shell.
        if variant=='p180':
            self.s=self.s._replace(width=1.85,height=1.75,length=4.55,windows=5,
                                   pane=(.344,.373),leather='camel',veneer='honey')
        elif variant=='ascend':
            self.s=self.s._replace(height=1.52,pane=(.329,.421),leather='silk',veneer='espresso')
        self.saloon()
        self.pedal_views()
        return dict(format=2,id=self.id,units='m',suite=self.s.suite,deck=self.s.deck,
                    stick=self.s.stick,engines=self.s.engines,views=self.views,
                    width=self.s.width,height=self.s.height,seats=len(self.chairs),
                    displays=self.displays,rig=self.rig,meshes=self.meshes)

    def pedal(self,kit,seat,foot,pivot,angle):
        # Forward is -Z. Positive rudder pushes the right foot away.
        name=('Captain' if seat<0 else 'First officer')+(' left pedal' if foot<0 else ' right pedal')
        self.joint(kit,name,'rudder',pivot,(1,0,0),-foot*angle)

    def pedal_views(self):
        for side in (-1,1):
            pair=[j['pv'] for j in self.rig if j['channel']=='rudder' and j['pv'][0]*side>0]
            if pair:
                x=sum(pt[0] for pt in pair)/len(pair)
                if self.s.deck=='diamond':
                    self.view([x,.244,-.293],[x,.138,-.466],94)
                else:
                    self.view([x,.258,-.228],[x,.143,-.448],82)

    def view(self,eye,target,fov):
        self.views.append(dict(eye=eye,target=target,fov=fov))

    def display(self,kit,kind,x,y,z,w,h):
        kit.pad('bezel',(x,y,z-.014),(w+.026,h+.026,.026),.013)
        kit.box('ink',(x,y,z),(w,h,.002))
        self.displays.append(dict(kind=kind,centre=[x,y,z+.0017],w=w,h=h))
        for side in (-1,1):
            for n in (-1,1):
                kit.pin('alloy',x+side*(w/2+.006),y+n*(h/2+.006),z-.002,.0019,.002)

    def flightdeck(self):
        s=self.s
        small=s.width<1.7
        w=min(1.04,max(.735,s.width*.465))
        h=min(1.74,s.height-.034)
        cap=1.10 if not small else 1.013
        self.cap=cap
        self.deck_height=h
        self.half=w
        c=self.crew=min(.473,w*.525)
        # Front quarter posts rake inward into the crown. Windshield panes
        # are open to the airport scene. The broad lower cowl wraps both seats.
        a=Parts()
        base=cap-.045
        top=h-.119
        # The two rooms are separate modules, with a closed crew partition.
        a.pad('shell',(0,h*.5,1.128),(w*1.996,h,.052),.14)
        a.pad('charcoal',(0,h*.47,1.085),(.61,.94*h,.038),.049)
        a.pad('suede',(0,h*.466,1.061),(.554,.909*h,.027),.032)
        a.pad('alloy',(.188,h*.48,1.04),(.112,.023,.023),.009)
        for side in (-1,1):
            a.pad('bay',(side*w*.731,h*.63,1.069),(.31,.42,.077),.036)
            for row in range(7):
                for i in range(6):
                    a.pin('bezel',side*w*.731+.04*(i-2.5),h*.63+.05*(row-3),1.024,.011,-.013)
        a.box('charcoal',(0,-.019,.02),(2*w,.038,2.24))
        a.pad('bay',(0,base/2,-1.033),(1.68*w,base,.07),.048)
        a.pad('charcoal',(0,cap-.098,-.852),(1.8*w,.157,.514),.067,1)
        a.pad('shell',(0,h+.007,.314),(2*w,.066,1.995),.12,1)
        for sign in [-1,1]:
            coords=[(0,base,-1.106),(sign*s.post,base+.024,-.845),
                    (sign*(w-.043),base-.039,s.quarter),(sign*w,base-.064,1.12)]
            roof=[(0,top,-1.106+s.rake),(sign*(s.post-.094),top,-.845+s.rake*.8),
                  (sign*(w-.133),top,s.quarter+.043),(sign*(w-.095),top,1.12)]
            _exec_glazing(self,a,coords,roof,sign)
            for j,(a0,b0) in enumerate(zip(coords,roof)):
                if sign==1 or j:
                    a.rod('charcoal',a0,b0,[.021,.044,.031,.065][j],16)
                    if j:a.rod('shell',np.add(a0,(0,0,.019)),np.add(b0,(0,0,.019)),.035,16)
            for j in range(3):
                a.rod('charcoal',coords[j],coords[j+1],.036,14)
                a.rod('charcoal',roof[j],roof[j+1],.041,14)
                # The lower liner flares out earlier than the side pane. A
                # straight continuation clips the outboard EASy displays.
                sill_z=-.54 if s.deck=='DAX' else -.45
                lower=coords[:2]+[(sign*(w-.042),base-.039,sill_z),coords[-1]]
                for pts,y,mat in [(lower,.002,'bay'),(roof,h+.036,'shell')]:
                    a.loft(mat, [[(x,t,z),(x+sign*.036,t,z),(x+sign*.036,y,z),(x,y,z)]
                                 for x,t,z in pts[j:j+2]])
                if j==1:
                    for rim in ([coords[1],lower[2],coords[2]], [coords[2],lower[2],coords[3]]):
                        a.loft('charcoal',[[(x,y-d,z) for x,y,z in rim] for d in (0,.023)])
            a.box('shell',(sign*w,.48,.594),(.055,.963,1.08))
            if s.stick:
                a.pad('bay',(sign*(w-.197),.619,-.281),(.178,.23,.335),.042,1)
            else:
                if self.id=='citationlat' and sign<0:
                    # The outboard console ends below the pilot's steering ledge.
                    a.pad('bay',(sign*(w-.05),.573,-.265),(.095,.138,.332),.028,1)
                else:
                    a.pad('bay',(sign*(w-.05),.619,-.265),(.095,.23,.332),.028,1)
            # Lower selector bank under the outboard displays.
            for n in range(3):
                x=sign*(w*.79-n*.053)
                a.pin('rubber',x,cap-.49,-.593,.021,.023)
                a.pin('grey',x,cap-.49,-.571,.014,.009)
                a.box('fog',(x,cap-.482,-.561),(.004,.011,.003))
            a.pad('bay',(sign*(w*.79-.053),cap-.55,-.584),(.222,.062,.022),.012)
            for n in range(6):
                x=sign*(w*.79+.022-n*.031)
                a.box('bezel',(x,cap-.55,-.568),(.024,.035,.018))
                a.box('ivory',(x,cap-.544,-.558),(.013,.004,.002))
            # Inboard overhead switch panels and annunciators.
            classic=self.id in CLASSIC_CJ
            if classic:
                # Narrow liner and reading lamps. Keep the demo light and
                # avionics toggles reachable without a transport switch bank.
                x=sign*(.112 if self.id=='cj4' else .088)
                a.pad('edge',(x,top+.031,-.167),(2*abs(x)-.004,.075,.76),.03,1)
                a.pin('chrome',x,top-.006,-.271,.034,-.008,1)
                a.pin('lamp',x,top-.014,-.271,.027,-.005,1)
                # The rotating stem needs an opening through the bezel.
                for edge in (-1,1):
                    a.box('bezel',(x+edge*.023,top-.012,-.434),(.028,.016,.102))
                    a.box('bezel',(x,top-.012,-.434+edge*.033),(.018,.016,.036))
                b=Parts()
                b.pin('chrome',x,top-.021,-.434,.006,-.021,1)
                b.pad('grey' if sign<0 else 'cream',(x,top-.045,-.434),(.022,.016,.018),.006)
                self.joint(b,'Display power' if sign<0 else 'Cabin light',
                           'display' if sign<0 else 'light',(x,top-.021,-.434),(1,0,0),-.61)
            else:
                a.pad('charcoal',(sign*.149,top+.021,-.19),(.295,.079,1.18),.037,1)
            banks=2 if small else 4 if s.deck in ('GVII','GVIII','E') else 5
            glass=s.deck in ('GVII','GVIII')
            for row in range(0 if classic else banks):
                z=-.637+row*.194
                a.pad('bay',(sign*.143,top-.022,z),(.249,.013,.183),.011,1)
                if glass and row in (0,2):
                    a.pad('bezel',(sign*.143,top-.037,z),(.223,.017,.159),.014,1)
                    for j in range(3):
                        for i in range(4):
                            x=sign*(.069+i*.05)
                            a.pad('ink',(x,top-.048,z+(j-1)*.046),(.044,.009,.037),.006,1)
                            a.box('cyan' if i%2 else 'green',(x,top-.053,z+(j-1)*.046),(.023,.002,.003))
                    continue
                if row==0 and s.deck in ('DA','DAX','BD','BD7','CL'):
                    for i in (0,1):
                        x=sign*(.088+i*.107)
                        a.pin('bezel',x,top-.028,z,.046,-.011,1)
                        a.pin('grey',x,top-.039,z,.041,-.002,1)
                        for n in range(10):
                            t=2*pi*n/10
                            a.box('fog',(x+.035*cos(t),top-.042,z+.035*sin(t)),(.004,.002,.004))
                        a.box('lamp',(x,top-.043,z+.013),(.003,.002,.029))
                    continue
                for i in range(6):
                    x=sign*(.041+i*.039)
                    a.box('bezel',(x,top-.032,z),(.029,.016,.043))
                    a.box(('green','amber','fog','fog')[(i+row)%4],(x,top-.041,z-.008),(.015,.003,.006))
                    if row==1 and i==2:
                        b=Parts()
                        b.pin('chrome',x,top-.044,z+.043,.006,-.024,1)
                        b.pad('red' if sign<0 else 'cream',(x,top-.075,z+.043),
                              (.024,.019,.019),.006)
                        self.joint(b,'Display power' if sign<0 else 'Cabin light',
                                   'display' if sign<0 else 'light',(x,top-.044,z+.043),
                                   (1,0,0),-.61)
                    else:
                        a.pin('chrome',x,top-.032,z+.043,.006,-.024,1)
                    a.box('ivory',(x,top-.031,z-.044),(.023,.002,.004))
            # Wraparound side vents and pilot's side document pocket.
            a.pad('charcoal',(sign*(w-.032),.905,-.12),(.041,.148,.28),.033,0)
            for n in range(7):
                a.box('alloy',(sign*(w-.055),.868+n*.012,-.12),(.012,.004,.187))
            cover='charcoal' if s.deck.startswith('GV') else 'bone' if self.id in ('citationlat','citationlong','praetor600e') else 'suede'
            self.seat(a,sign*c,.12,min(.432,2*(c-.199)),1,cover,True,folded_arm=self.half<.84)
        _exec_hud(self,a)
        self.save(a,'Flight shell')
        self.panel(w,h)
        self.controls(c)
        self.view([0,cap+.103,.418],[0,cap-.271,-.609],65 if small else 69)
        self.view([-c,cap+.138,.123],[-c*(1.18 if s.stick else .92),cap-.305,-.698],86 if s.stick else 81)
        self.view([c,cap+.138,.123],[c*(1.18 if s.stick else .92),cap-.305,-.698],86 if s.stick else 81)
        self.view([.035,cap+.012,.356],[0,.538,-.061],53)
        self.view([0,cap-.146,.172],[0,top,-.418 if small else -.275],77)

    def panel(self,w,h):
        s=self.s
        a=Parts()
        W=w*.87
        top=self.cap
        a.pad('bay',(0,top-.321,-.71),(2*W,.525,.255),.058)
        a.pad('charcoal',(0,top-.049,-.642),(2*W+.068,.083,.307),.032,1)
        a.pad('bezel',(0,top-.01,-.501),(2*W+.025,.035,.042),.016)
        row=top-.243
        classic=self.id in CLASSIC_CJ
        if classic:
            # Selected early CJ1 with optional copilot PFD, N552CJ with round RH instruments.
            ww=.215
            panes=[(-1,'pfd'),(0,'nav')]
            if self.id=='cj4':panes=[(-1.5,'pfd'),(-.5,'eng'),(.5,'nav'),(1.5,'pfd')]
            elif self.id!='cj2':panes.append((1,'pfd'))
        elif s.deck=='CX':
            ww=.241
            panes=[(-2,'pfd'),(-1,'nav'),(0,'eng'),(1,'nav'),(2,'pfd')]
            for u in (-.327,-.245,-.163):
                a.pin('alloy',u,row+.164,-.576,.038,.009)
                a.pin('ink',u,row+.164,-.566,.033,.008)
                a.line('ivory',.002,(u-.012,row+.175,-.557),(u,row+.164,-.557),(u+.015,row+.161,-.557))
        elif s.deck in ('GVII','GVIII'):
            ww=(2*W-.33)/4
            panes=[(-1.5,'pfd'),(-.5,'nav'),(.5,'eng'),(1.5,'pfd')]
            for side in (-1,1):
                self.display(a,'touch',side*(W-.073),row,-.576,.102,.177)
                self.display(a,'standby',side*W*.385,top-.020,-.407,.081,.066)
        elif getattr(self,'derivative','') in ('ascend','p180'):
            ww=.42
            panes=[(-1,'pfd'),(0,'nav'),(1,'pfd')]
        elif s.deck in ('CL','XLS'):
            ww=2*W*.212
            panes=[(-1.5,'pfd'),(-.5,'eng'),(.5,'nav'),(1.5,'pfd')]
        else:
            ww=min(.43,2*W*.306)
            panes=[(-1,'pfd'),(0,'nav'),(1,'pfd')]
        # The Prodigy panels sit in a continuous hood. The four-display
        # Vision and EASy decks use different outboard spacing and centre stacks.
        for i,(ix,kind) in enumerate(panes):
            x=ix*(ww+(.061 if len(panes)==4 and s.deck in ('CL','XLS') else .004))
            if s.deck in ('DA','DAX','BD','BD7','E'):x=ix*max(ww+.055,W*.606)
            if s.deck in ('BD','BD7'): x=ix*.51
            if s.deck=='E': x=ix*.464
            if s.deck=='P': x=ix*(ww+.018)
            width=ww-.028
            if s.deck in ('BD','BD7'): width=.413
            if s.deck=='E': width=.366
            if s.deck=='P': width=.325
            if s.deck=='CL':
                x=np.sign(ix)*(.202 if abs(ix)<1 else .518)
                width=.22 if self.id=='cl3500' else .256
            variant=getattr(self,'derivative',self.id)
            if variant=='p180':
                x=ix*.421
                width=.254
            elif variant=='ascend':
                x=ix*.436
                width=.337
            elif s.deck=='XLS':
                x={-1.5:-.464,-.5:-.166,.5:.253,1.5:.488}[ix]
                width=.211 if ix>0 else .224
            if s.deck=='CX':width=.201
            if s.deck=='CJ4':width=.35
            height=min(.253,width*(1.13 if s.deck in ('XLS','CL','CX') else .724))
            if variant=='ascend':height=.203
            if classic:
                width,height=.195,.237
                x=ix*.376
                if self.id=='cj4':
                    # Centre standby bezel is 85 mm wide. Leave a gap for
                    # its buttons and both inboard display soft-key strips.
                    x=np.sign(ix)*(.173 if abs(ix)<1 else .431)
                for sign in (-1,1):
                    for j in range(6):
                        u,v=x+.118*sign,row+.103-j*.041
                        a.box('bezel',(u,v,-.567),(.014,.025,.013))
                        a.box('ivory',(u,v,-.559),(.008,.003,.002))
            self.display(a,kind,x,row,-.578,width,height)
            if s.deck=='CJ4':
                # PRIME uses direct touch rather than legacy soft-key rows.
                continue
            for key in range(10):
                a.box('bezel',(x+(key-4.5)*(width-.01)*.095,row-height*.5-.022,-.574),(.014,.014,.017))
                a.box('fog',(x+(key-4.5)*(width-.01)*.095,row-height*.5-.022,-.565),(.009,.003,.002))
        # The fourth MFD in a T arrangement is on the centre stack, not
        # beside the outboard screens. Garmin controllers occupy this space.
        a.pad('charcoal',(0,row-.277,-.594),(.407,.278,.137),.036)
        if s.deck in ('DA','DAX','E','BD','BD7'):
            lower={'DA':.341,'DAX':.353,'BD':.364,'BD7':.364,'E':.318}[s.deck]
            self.display(a,'eng',0,row-.284,-.518,lower,.212)
            if s.deck in ('BD','BD7'):
                self.display(a,'standby',-.282,row-.232,-.538,.082,.075)
            if s.deck in ('DA','DAX'):
                # Individual engine start/protection controls for twins and trijets.
                for n in range(s.engines):
                    x=.259+.042*n
                    a.pad('bezel',(x,row-.229,-.563),(.04,.072,.04),.007)
                    a.pin('red',x,row-.229,-.541,.014,.008)
        else:
            for sign in (-1,1):
                if classic:
                    if self.id=='cj4' or sign<0:
                        self.display(a,'keys',sign*.085,row-.251,-.522,.132,.127)
                    else:
                        for j in range(3):
                            y=row-.194-.052*j
                            a.pad('bezel',(.086,y,-.52),(.144,.046,.013),.006)
                            a.box('ink',(.085,y,-.511),(.082,.031,.007))
                            for x in (.028,.142):a.pin('alloy',x,y,-.508,.012,.017)
                    continue
                if s.deck in ('LAT','LON'):
                    self.display(a,'touch',sign*(W-.108),row-.253,-.531,.126,.096)
                if s.deck=='P':
                    a.pad('bay',(sign*.089,row-.238,-.523),(.167,.166,.026),.016)
                    self.display(a,'touch',sign*.089,row-.219,-.502,.128,.092)
                    for x in [-.057,.057]:
                        a.pin('alloy',sign*.089+x,row-.297,-.51,.011,.018)
                    continue
                if variant=='ascend':
                    # Pair of touchscreen units on the stack and outboard remotes.
                    self.display(a,'touch',sign*.086,.547,-.521,.133,.095)
                    x=sign*.545
                    a.pad('grey',(x,.54,-.579),(.164,.147,.066),.016)
                    self.display(a,'touch',x,.54,-.542,.128,.089)
                    continue
                self.display(a,'keys' if s.deck in ('XLS','CL','CX') else 'touch',
                             sign*.082,row-(.224 if top<1.05 else .268),-.522,
                             .124,.111 if top<1.05 else .139)
        # Recessed trim around the central avionics console.
        for sign in (-1,1):
            a.pad('grey',(sign*.213,row-.273,-.593),(.016,.269,.138),.007,0)
            for i in range(4):
                a.pin('alloy',sign*.209,row-.173-i*.058,-.525,.003,.003)
        # Frame the two emergency annunciators and throttle-side detents.
        for sign in (-1,1):
            x=sign*W*.869
            a.pad('charcoal',(x,top-.057,-.504),(.201,.064,.014),.018)
        # Raised flight guidance panel with actual knobs, separate mode windows,
        # push switches, legends, circumferential witness marks and grip rings.
        a.pad('bay',(0,top-.03,-.491),(W*1.37,.105,.092),.031)
        self.display(a,'mcp',0,top-.015,-.442,W*(.642 if s.deck in ('GVII','GVIII') else 1.021),.039)
        for i in range(13):
            if s.deck in ('GVII','GVIII') and i in (2,10):
                continue
            x=(i-6)*W*.095
            if i in (0,2,4,8,10,12):
                a.pin('bezel',x,top-.064,-.458,.021,.024)
                a.pin('alloy',x,top-.064,-.434,.016,.019)
                a.box('lamp',(x,top-.056,-.414),(.002,.011,.003))
                for n in range(10):
                    t=n*tau/10
                    a.pin('grey',x+.016*sin(t),top-.064+.016*cos(t),-.432,.0015,.015)
            else:
                for dx in (-.012,.012):
                    a.box('bezel',(x+dx,top-.065,-.444),(.021,.023,.014))
                    a.box('green' if i==5 else 'ivory',(x+dx,top-.061,-.436),(.013,.003,.001))
        for sign in [-1,1]:
            for j in range(2):
                x=sign*(W-.052-j*.06)
                a.pad(('red','amber')[j],(x,top-.058,-.486),(.044,.03,.021),.007)
            for j in range(9):
                x=sign*(.233+j*(W-.26)/9)
                a.pin('alloy',x,row-.171,-.589,.011,.03)
                a.box('ivory',(x,row-.149,-.58),(.015,.002,.005))
        _exec_panel(self,a,W,row)
        if not classic:_exec_equipment(self,a,W,row)
        self.save(a,'Flight instruments')

    def controls(self,c):
        s=self.s
        a=Parts()
        # Raised thrust quadrant and split rails, with dedicated flap and
        # speedbrake gates clear of both throttle arcs.
        a.pad('bay',(0,.218,-.054),(.366,.434,1.04),.038,1)
        a.pad('charcoal',(0,.443,-.058),(.36,.024,1.04),.031,1)
        if s.deck in ('DA','DAX'):
            _exec_easy_pedestal(self,a)
        elif s.deck in ('BD','BD7','E'):
            # A low-profile, split keyboard with independent cursor rests.
            for side in (-1,1):
                x=.083*side
                a.pad('bay',(x,.467,.339),(.159,.018,.16),.014,1)
                cols=9 if s.deck=='E' else 10
                for i in range(6):
                    for j in range(cols):
                        xx=x+.143*((j+.5)/cols-.5)
                        z=.282+i*.021
                        a.box('bezel',(xx,.478,z),(.12/cols,.011,.016))
                        a.box('ivory',(xx,.484,z),(.005,.002,.003))
        elif self.id in ('cj1','cj2','cj3'):
            from deck553 import classic_console
            classic_console(self.id,a)
        elif s.deck not in ('GVII','GVIII'):
            rows,cols={'P':(5,6),'CJ4':(3,8),'LON':(5,10),'LAT':(5,10)}.get(s.deck,(4,9))
            for i in range(rows):
                z=.098+(i+.5)*.336/rows
                a.pad('bay',(0,.46,z),(.323,.013,.304/rows),.009,1)
                for j in range(cols):
                    x=(j-(cols-1)*.5)*.3/cols
                    a.box('bezel',(x,.47,z),(.218/cols,.012,.034))
                    a.box(('ivory','grey','cyan')[i%3],(x,.477,z-.008),(.014,.002,.004))
        _exec_quadrant(self,a)
        for sign in [-1,1]:
            if not s.deck.startswith('GV'):
                for j in range(3):
                    a.pin('alloy',sign*(.07+j*.034),.457,-.365,.012,.018,1)
                a.pad('bezel',(sign*.071,.459,-.44),(.108,.014,.092),.007,1)
                for i in range(4):
                    for j in range(3):
                        a.box('grey',(sign*(.034+i*.024),.469,-.467+j*.023),(.021,.009,.017))
            if s.deck in ('GVII','GVIII','BD','BD7','E'):
                # Cursor control devices either side of the radio stack.
                a.pad('charcoal',(sign*.119,.488,.163),(.094,.023,.158),.024,1)
                if s.deck in ('BD','BD7'):
                    a.pin('ink',sign*.119,.499,.138,.032,.008,1)
                    a.pin('alloy',sign*.119,.507,.138,.023,.009,1)
                    a.pin('grey',sign*.119,.516,.138,.016,.005,1)
                    for side in [-1,1]:
                        a.pad('bezel',(sign*.119+side*.036,.504,.135),(.012,.015,.056),.004,1)
                else:
                    a.pad('grey',(sign*.119,.5,.14),(.066,.009,.078),.016,1)
                a.pad('rubber',(sign*.119,.509,.207),(.074,.037,.066),.029,1,.016)
            x=sign*c
            _exec_feet(self,a,x)
            grip=Parts()
            if s.stick:
                x=sign*(self.half-.222)
                a.pad('bezel',(x,.743,-.265),(.112,.022,.137),.036,1)
                _exec_grip(self,grip,x,sign)
                pv=(x,.757,-.265)
            else:
                # Compact open-topped yokes on the Phenom and Citation.
                a.pad('charcoal',(x,.564,-.471),(.077,.23,.091))
                # Hollow sleeve and travelling column, leaving radial clearance.
                rings=[]
                for r,z in ((.026,-.446),(.026,-.322),(.021,-.322),(.021,-.446)):
                    rings.append([(x+r*cos(t),.659+r*sin(t),z) for t in np.arange(24)*tau/24])
                a.loft('bezel',rings[:2],False)
                a.loft('bezel',rings[1:3],False)
                # The sleeve bore must face the sliding shaft. Kit.loft
                # normally orients decreasing-z tubes to the outside.
                faces=a.groups['charcoal'][1]
                start=len(faces)
                a.loft('charcoal',rings[2:],False)
                faces[start:]=[f[::-1] for f in faces[start:]]
                grip.pin('charcoal',x,.659,-.371,.019,.118)
                pv=(x,.659,-.239)
                _exec_wheel(self,grip,x)
            self.joint(grip,'Captain' if sign<0 else 'First officer','ailerons',pv,(0,0,1),
                       -.24 if s.stick else -.65)
            self.rig[-1]['pitch'] = .181 if s.stick else 0
            if not s.stick:
                self.rig[-1]['slide'] = [0,0,.041]
        _exec_console(self,a)
        _exec_radio_bay(self,a)
        if getattr(self,'derivative','') in ('ascend','p180'):
            from deck549 import console
            console(self.derivative,a)
        self.save(a,'Pedestal')


    def seat(self,a,x,z,width,d,mat,pilot=False,*,folded_arm=False):
        p=width
        H=.413 if pilot else .461
        if not pilot:self.chairs.append((x,z))
        back=z+d*.206
        a.pad('charcoal' if pilot else 'edge',(x,.181,z),(p*.88,.362,.403),.066,1,.014)
        for j in [-1,1]:
            a.pad('alloy',(x+j*p*.36,.021,z),(.046,.039,.54),.009)
        # Separate head restraint and soft seat bolsters. The seam is an
        # inset cord on the shell, not an intersecting copy of the cushion.
        trim='charcoal' if pilot else self.s.veneer
        a.pad(trim,(x,H-.094,z),(p,.066,.483),.052,1,.022)
        a.pad(mat,(x,H-.026,z),(p,.109,.487),.071,1,.041)
        a.pad(trim,(x,H+.326,back+d*.021),(p,.80,.112),.091,2,.035)
        a.pad(mat,(x,H+.339,back-d*.021),(p-.014,.746,.151),.081,2,.045)
        if pilot:
            a.pad(mat,(x,H+.341,back-.081),(p*.673,.485,.068),.041,2,.029)
            a.pad(mat,(x,H+.729,back-.047),(p*.81,.207,.159),.058,2,.049)
            a.pad('charcoal',(x,H+.72,back-.117),(p*.62,.133,.054),.041,2,.019)
        else:
            _exec_backrest(self,a,x,H,back,p,d,mat)
            _exec_arm(self,a,x,z,d,p,mat)
        for j in (-1,1):
            arm=x+j*(p*.5+.027)
            if pilot and folded_arm:
                # Armrest turned up beside the backrest; the extra seat
                # width occupies the space below, clear of the pedestal.
                arm=x+j*(p*.5-.026)
                a.pad('dark',(arm,H+.209,z+.127),(.052,.358,.053),.018)
                a.pad(mat,(arm,H+.226,z+.09),(.058,.314,.069),.021)
                a.pin('alloy',arm-.029,H+.079,z+.104,.019,.058,0)
                _exec_web(a,'rubber',.038,[(x+j*p*.266,H+.657,back-.106),
                          (x+j*p*.21,H+.294,back-.146),(x+j*.032,H+.046,z-.069)])
                _exec_web(a,'rubber',.041,[(x+j*p*.461,H+.027,z+.076),
                          (x+j*p*.376,H+.037,z+.025),(x+j*.031,H+.037,z-.079)])
                continue
            a.pad(trim,(arm,H+.088,z+.045*d),(.062,.301,.39),.034,0,.015)
            a.pad(mat,(arm,H+.237,z+.019*d),(.076,.069,.445),.022,1,.017)
            a.pin('alloy',arm,H+.098,z-.151*d,.012,d*-.011)
            if pilot:
                a.pin('chrome',x+j*p*.214,H+.624,back,.013,.136,1)
                a.pad(mat,(x+j*p*.39,H+.316,back-.067),(.087,.485,.122),.039,2,.028)
                _exec_web(a,'rubber',.042,[(x+j*p*.28,H+.671,back-.112),
                         (x+j*p*.249,H+.359,back-.143),(x+j*.041,H+.045,z-.068)])
                a.pad('alloy',(x+j*p*.259,H+.489,back-.135),(.049,.027,.016),.005)
            _exec_web(a,'rubber' if pilot else 'edge',.046,
                      [(x+j*p*.443,H+.016,z+.076*d),(x+j*p*.354,H+.035,z+.025*d),
                       (x+j*.031,H+.037,z-d*.079)])
        a.pad('chrome',(x,H+.042,z-d*.079),(.081,.015,.056),.005,1)
        a.pad('charcoal' if pilot else 'alloy',(x,H+.051,z-d*.079),(.052,.008,.037),.004,1)
        if pilot:
            a.pin('bezel',x,H+.054,z-.079,.019,.009,1)
        else:
            a.pad('champagne',(x,H+.518,back+d*.083),(p*.476,.019,.013),.006)
            a.pad('edge',(x,H+.274,back+d*.078),(p*.69,.235,.024),.026)
            a.pad(mat,(x,H+.271,back+d*.093),(p*.65,.203,.014),.026)
            a.box(trim,(x,H+.362,back+d*.101),(p*.558,.011,.006))

    def saloon(self):
        s=self.s
        a=Parts()
        z0=2
        z1=z0+s.length
        mid=(z0+z1)/2
        H=s.height
        w=s.width/2
        small=w<.91
        half=w-.169
        # Cross-section measured at shoulder level. Lower ledges follow the
        # curves, rather than extending rectangular corners through the shell.
        def side(y):
            return w*(1-.235*abs((y/H-.474)/.526)**2.4)
        a.box('suede',(0,-.017,mid),(w*1.7,.034,s.length))
        a.box('shell',(0,H+.011,mid),(w*1.59,.022,s.length))
        depth=min(.504,w*.91-.325)
        place=half-depth*.5-.074
        self.table_z=z0+dict(cj1=1.292,cj2=1.219,cj3=1.375,cj4=1.619).get(self.id,1.242 if small else 1.409)
        ww,wh=s.pane
        y=H*.561+.065
        oval=s.deck.startswith('GV') or getattr(self,'derivative','')=='p180'
        radius=wh*.5 if oval else min(wh,ww)*(.45 if s.deck in ('DAX','DA','LAT','LON') else .321)
        windows=cabin_windows(self.id,s,-1)
        def strip(ys,mat,span):
            a.loft(mat, [[(sign*(side(level)+offset),level,span(level)[end])
                          for offset,end in [(0,0),(.021,0),(.021,1),(0,1)]]
                         for level in ys])
        for sign in [-1,1]:
            windows=cabin_windows(self.id,s,sign)
            # Cut the lining at the reveal, then loft the curved seal back to
            # the aircraft skin. No opaque discs behind the openings.
            y0,y1=y-wh/2,y+wh/2
            strip(np.linspace(0,.684,15),'edge',lambda _: (z0,z1))
            strip(np.linspace(.684,y0,5),'shell',lambda _: (z0,z1))
            strip(np.linspace(y1,H,17),'shell',lambda _: (z0,z1))
            def edge(level):
                if oval:
                    return ww*.5*max(0,1-((level-y)*2/wh)**2)**.5
                dy=max(0,abs(level-y)-(wh*.5-radius))
                return ww*.5-radius+max(0,radius*radius-dy*dy)**.5
            levels=sorted([y0+radius*(1-sin(t)) for t in np.linspace(0,pi/2,11)]+
                          [y1-radius*(1-sin(t)) for t in np.linspace(0,pi/2,11)])
            if oval:
                levels=[y+.5*wh*sin(t) for t in np.linspace(-pi/2,pi/2,25)]
            for i in range(len(windows)+1):
                strip(levels,'shell',lambda h:(windows[i-1]+edge(h) if i else z0,
                                               windows[i]-edge(h) if i<len(windows) else z1))
            a.pad(s.veneer,(sign*(w-.093),.415,mid),(.127,.518,s.length),.041,0,.014)
            a.pad(s.veneer,(sign*(w-.099),.684,mid),(.163,.04,s.length),.024,1)
            if self.id=='cl3500':
                # Rounded return beneath the broad shelf of S/N 20959.
                # The old square rail met the lower trim on a knife edge.
                a.pad('dark',(sign*(w-.166),.664,mid),(.043,.025,s.length),.011,2)
                a.pin('chrome',sign*(w-.185),.675,z0,.004,s.length)
            else:
                a.box('champagne',(sign*(w-.183),.672,mid),(.006,.011,s.length))
            for z,dy,color in [(w*.62,H-.056,'cream'),(w*.48,H-.024,'edge'),(.121,.002,'edge')]:
                a.box(color,(sign*z,dy,mid),(.026,.004,s.length-.018))
            a.pad('bone',(sign*(w*.59),H-.043,mid),(.181,.082,s.length),.038,2,.024)
            for z in windows:
                # Return the trim onto both sides to make it visible looking
                # through a near window along either side of the cabin.
                def rim(dx,r):
                    if oval:
                        return [(sign*(side(y+dy)-dx),y+dy,z+(ww*.5+r)*sin(t))
                                for t in np.arange(48)*tau/48 for dy in [(wh*.5+r)*cos(t)]]
                    return [(sign*(side(y+dy)-dx),y+dy,z+dz)
                            for dy,dz in arc(wh+2*r,ww+2*r,radius+r,10)]
                for mat,profile in [
                    ('bone',[(0,.043),(.022,.038),(.031,.026),(.031,.01),(.023,.002)]),
                    ('chrome',[(.024,.006),(.023,.002),(.018,-.009),(.009,-.013),(.006,-.013)]),
                    ('edge',[(.01,-.012),(-.024,-.018),(-.024,.002),(-.003,.043)])]:
                    vs,fs=a.groups[mat]
                    first=len(vs)
                    for depth_in,delta in profile:
                        ring=rim(depth_in,delta)
                        vs.extend(ring[::-1] if sign>0 else ring)
                    n=len(ring)
                    for layer in range(len(profile)-1):
                        for j in range(n):
                            v=first+layer*n+j
                            u=first+layer*n+(j+1)%n
                            fs.extend([(v,u,u+n),(u+n,v+n,v)])
                # Separate seat lighting and air outlets.
                u=sign*w*.585
                a.pad('edge',(u,H-.089,z),(.119,.019,.203),.024,1)
                for offset,mat in ((-.054,'cream'),(.027,'alloy')):
                    a.pin('chrome',u,H-.097,z+offset,.036,-.008,1)
                    a.pin(mat,u,H-.101,z+offset,.025,-.007,1)
                a.pin('bay',u,H-.104,z+.027,.014,-.006,1)
            for z in [self.table_z+.389,self.table_z-.389]:
                a.pin('champagne',sign*(w-.11),.703,z,.051,.004,1)
                a.pin('charcoal',sign*(w-.11),.707,z,.041,.002,1)
        windows=cabin_windows(self.id,s,-1)
        _exec_lounge(self,a,w,H,windows,mid,side,z1)
        if getattr(self,'derivative','') in ('ascend','p180'):
            from deck549 import lounge
            lounge(self.derivative,a,s,windows)
        if self.id in ('c750','c750p'):
            plus=self.id=='c750p'
            for d in [-1,1]:
                x=d*(w-.103)
                a.box('lamp' if plus else 'alloy',(x,.698,mid),(.028,.012,s.length-.12))
                for j,z in enumerate(windows):
                    if plus and j in (1,4):
                        a.pad('ebony',(x,.746,z),(.104,.098,.214),.018,0)
                        a.pad('ink',(x-d*.054,.751,z),(.006,.077,.187),.015,0)
                        for i in range(4):
                            a.box('lamp',(x-d*.058,.743,z+i*.036-.054),(.004,.007,.024))
                    else:
                        a.pad('chrome',(x,.715,z-.123),(.062,.015,.111),.013,1)
                        for n in (-1,1):
                            a.pin('ink',x,.722,z-.123+n*.025,.016,.009,1)
                for z in [z0+.321,z1-.29]:
                    a.pad('ivory',(d*.383,H-.058,z),(.155,.048,.064),.013,1)
                    a.box('red',(d*.383,H-.084,z),(.105,.008,.023))

        if self.id in CLASSIC_CJ:
            # Sill-mounted reading controls, valance, seat service rail and aft stowage.
            for d in (-1,1):
                for z in cabin_windows(self.id,s,d):
                    x=d*(w-.118)
                    a.pad('champagne',(x,.708,z),(.071,.009,.134),.009,1)
                    for j in (-1,1):
                        a.pin('bezel',x,.714,z+.032*j,.019,.006,1)
                        a.pin('lamp' if j==1 else 'alloy',x,.720,z+.032*j,.009,.002,1)
                u=.273 if self.id=='cj1' else .354
                a.box('champagne',(d*u,H-.035,mid),(.013,.011,s.length-.08))
                a.box('lamp',(d*(u-.026),H-.031,mid),(.019,.011,s.length-.08))
                for j in range(2 if self.id=='cj1' else 3):
                    y=.532+.228*j
                    a.pad(s.veneer,(d*.435,y,z1-.038),(.259,.216,.025),.025)
                    a.pad('chrome',(d*.435,y+.043,z1-.055),(.087,.011,.015),.005)
            if self.id=='cj4':
                for d in (-1,):
                    a.pad('ebony',(d*.46,.629,2.124),(.295,1.133,.18),.05)
                    for y in (.38,.62,.86):
                        a.pad('walnut',(d*.46,y,2.226),(.247,.216,.019),.019)
                        a.box('alloy',(d*.46,y+.049,2.239),(.109,.012,.009))
                # The seventh seat faces the door, opposite the forward cabinet.
                self.chairs.append((.335,2.347))
                a.pad('ebony',(.351,.208,2.347),(.416,.407,.498),.052,1)
                a.pad('sand',(.342,.451,2.347),(.46,.123,.537),.064,1,.033)
                a.pad('sand',(.538,.734,2.347),(.094,.543,.536),.051,0,.03)
                for z in (2.091,2.603):
                    a.pad('ebony',(.369,.532,z),(.334,.263,.046),.022,2)
                    a.pad('sand',(.369,.679,z),(.356,.047,.067),.022,1)
                a.line('charcoal',.014,(.483,.504,2.131),(.273,.517,2.351),(.476,.508,2.548))
                a.pad('alloy',(.278,.531,2.342),(.077,.023,.066),.009)
        _exec_tabletop(self,a,w,mid,z1)
        for i,z in enumerate([z0,z1]):
            d=(-1,1)[i]
            a.loft(s.veneer, [[(sign*side(y),y,z+d*t) for sign,t in
                               [(-1,0),(1,0),(1,.046),(-1,.046)]]
                              for y in np.linspace(0,H,33)])
            for j in (-1,1):
                a.box('champagne',(j*w*.56,H*.5,z-d*.006),(.006,H*.84,.012))
        b=Parts()
        x=-w+.224
        span=min(.414,w*.45)
        self.span=span
        y=.737
        table=(x,y,self.table_z)
        b.pad(s.veneer,(x,y-span*.5,self.table_z),(.032,span,.612),.036,0,.012)
        b.pad('chrome',(x+.024,y-span+.042,self.table_z),(.009,.016,.129),.007,0)
        b.pad('champagne',(x+.004,y-span*.5,self.table_z),(.018,span+.003,.615),.034,0)
        b.pad(s.veneer,(x+.017,y-span*.5,self.table_z),(.007,span-.021,.591),.027,0)
        for i in [-1,1]:
            a.pin('alloy',x,y,self.table_z+i*.348,.017,-i*.039)
        self.joint(b,'Club table','table',table,(0,0,1),pi*.5)
        # Club pair, then forward seats, conference zone or a side divan.
        for sign in (-1,1):
            for j in [-1,1]:
                self.seat(a,sign*place,self.table_z+j*(.686 if small else .801),depth,j,s.leather)
        aft=(z1+self.table_z+1.343)*.5
        if s.aft=='pair':
            for sign in (-1,1):
                self.seat(a,sign*place,z1-.431,depth,1,s.leather)
        elif s.aft=='club':
            for sign in (-1,1):
                for j in [-1,1]:
                    self.seat(a,sign*place,aft+j*min(.749,(z1-aft)-.396),depth,j,s.leather)
        elif s.aft=='dining':
            # One conference group and a low credenza opposite, leaving
            # an aisle to the aft partition rather than blocking it with seats.
            pitch=(w-.216)/2
            for j in [-1,1]:
                for i in range(2):
                    self.seat(a,-(.5+i)*pitch,aft+j*.814,pitch-.141,j,s.leather)
            a.pad(s.veneer,(-pitch,.728,aft),(pitch*1.863,.063,.792),.061,1,.016)
            a.pad('edge',(-pitch,.346,aft),(.091,.695,.496),.024,0)
            a.box('champagne',(-pitch,.761,aft),(.006,.003,.709))
            for j in (-1,1):
                for h in (-1,1):
                    a.pin('alloy',-pitch+j*pitch*.72,.759,aft+.291*h,.039,.006,1)
                    a.pin('dark',-pitch+j*pitch*.72,.765,aft+.291*h,.032,.003,1)
            if self.id in ('g600','g700'):
                # Rising monitor on the inboard edge of the credenza,
                # leaving the actual aperture outboard of the cabinet.
                u=w-.457
                a.pad('ebony',(u,.732,aft),(.074,.03,.786),.014,1)
                a.pad('bezel',(u,.933,aft),(.046,.389,.727),.02,0)
                a.box('ink',(u-.025,.936,aft),(.006,.344,.695))
                a.box('blue',(u-.03,.985,aft),(.004,.118,.616))
                for j in range(4):
                    a.box('fog',(u-.03,.896-.017*j,aft-.101),(.006,.006,.373))
            a.pad(s.veneer,(w-.409,.348,aft),(.438,.684,2.403),.055,1)
            a.pad('bone',(w-.409,.704,aft),(.461,.026,2.419),.052,1)
            for j in (-1,0,1):
                a.pad('edge',(w-.638,.356,aft+j*.784),(.025,.592,.765),.025,0)
                a.pad(s.veneer,(w-.654,.356,aft+j*.784),(.014,.585,.758),.023,0)
                a.pad('chrome',(w-.666,.559,aft+j*.784),(.009,.024,.136),.008,0)
        elif s.aft in ('sofa','media'):
            length=min(2.45,(z1-aft)*1.87)
            for j in (-1,0,1):
                z=aft+j*length/3
                self.chairs.append((w-.477,z))
                a.pad('edge',(w-.493,.187,z),(.56,.368,length/3),.04,1)
                a.pad(s.leather,(w-.503,.406,z),(.61,.152,length/3),.047,1,.039)
                a.pad(s.leather,(w-.269,.73,z),(.172,.706,length/3),.071,0,.045)
                for h in (-1,1):
                    a.rod('edge',(w-.318,.487,z+.22*h),(w-.626,.489,z+.049*h),.014,8)
                a.pad('alloy',(w-.641,.493,z),(.055,.019,.09),.009,1)
                if j:
                    a.pad('ash' if j==1 else 'camel',(w-.434,.681,z),(.15,.343,.367),.081,0,.052)
                    a.pad('edge',(w-.361,.681,z),(.01,.269,.295),.045,0)
                if self.id in ('cl650','citationlong','global5500'):
                    a.box('edge',(w-.358,.833,z),(.008,.007,length/3-.03))
                if self.id=='praetor600e':
                    a.pad('bone',(w-.356,.976,z),(.089,.159,length/3-.06),.039,0,.019)
            if self.id=='f900lx':
                pitch=(w-.216)/2
                for d in (-1,1):
                    for i in range(2):
                        self.seat(a,-(.5+i)*pitch,aft+d*.804,pitch-.141,d,s.leather)
                a.pad(s.veneer,(-pitch,.725,aft),(1.89*pitch,.058,.715),.044,1)
                a.pad('alloy',(-pitch,.354,aft),(.109,.692,.433),.043,0)
                a.box('champagne',(-pitch,.756,aft),(.008,.003,.665))
            elif s.aft=='sofa':
                for j in (-1,1):
                    self.seat(a,-place,aft+j*.759,depth,j,s.leather)
            else:
                a.pad(s.veneer,(-w+.371,.343,aft),(.347,.684,length),.058,1)
                a.pad('champagne',(-w+.371,.694,aft),(.336,.02,length-.022),.026,1)
                for j in (-1,0,1):
                    z=aft+j*length/3
                    a.pad('alloy',(-w+.551,.371,z),(.021,.534,length/3-.026),.025,0)
                    a.pad(s.veneer,(-w+.565,.371,z),(.018,.517,length/3-.042),.019,0)
                    a.box('chrome',(-w+.58,.558,z),(.013,.031,.112))
        self.save(a,'Club cabin')
        if self.id in CLASSIC_CJ:
            # Put the lens between the forward armrests rather than behind
            # the headrests. The CJ4 club starts aft of the seventh seat.
            self.view([0,H*.792,self.table_z-.611],[0,.761,self.table_z+.927],74)
            self.view([0,H*.786,z1-.497],[0,.779,self.table_z-.68],72)
        else:
            self.view([0,H*.764,z0+.202],[0,H*.478,z0+min(3.22,s.length-.57)],68 if small else 65)
            self.view([0,H*.754,z1-.207],[0,H*.48,z1-min(3.22,s.length-.57)],66)
        self.view([.102,min(H*.797,1.28),self.table_z+.273],
                  [x+.09,.769,self.table_z],79 if small else 61)
        if s.aft!='wall':
            if s.aft=='dining' or self.id=='f900lx':
                self.view([w-.573,H*.774,aft-.322],[-.511,.891,aft+.146],65)
            elif s.aft in ('sofa','media'):
                self.view([-.158,H*.734,aft-.698],[w-.412,.797,aft+.251],72)
            elif s.aft=='pair':
                self.view([-.066,H*.739,self.table_z+.891],[.106,.777,z1-.396],68)
            else:
                self.view([-.055,H*.758,self.table_z+1.147],[.152,.815,aft+.456],67)


# These fittings belong to SPECS only. Other interior generators inherit
# Interior's packing API and Parts but never select this equipment.
def _exec_quadrant(o,a):
    s=o.s
    deck=s.deck
    gulf=deck.startswith('GV')
    vision=deck in ('BD','BD7')
    falcon=deck in ('DA','DAX')
    # Silver shoulders on Symmetry, barrel grips on EASy, cast uprights
    # on the smaller Garmins. Instrumented rails, TO/GA switches and
    # reversible finger lifts are separate meshes in thrust_executive.fit.
    b=Parts()
    for i in range(s.engines):
        x=(i-(s.engines-1)*.5)*.048
        if falcon:
            b.loft('alloy',[[(x+dx,y,z+dz) for dx,dz in arc(w,t,.004,3)]
                for y,z,w,t in ((.469,-.17,.012,.018),(.513,-.181,.013,.021),
                                (.551,-.18,.024,.027),(.568,-.17,.029,.035))])
            if o.id=='f6x':
                # Split cap with dark bands and exposed outer cheek discs.
                b.pad('bone',(x,.577,-.174),(.045,.052,.074),.018,0)
                for z in (-.187,-.16):
                    b.box('bezel',(x,.603,z),(.038,.003,.011))
                d=-1 if i==0 else 1
                b.pin('alloy',x+d*.021,.566,-.168,.022,.01*d,0)
                # The end button travels on its own pivot.
            else:
                b.pin('charcoal',x-.023,.572,-.17,.03,.046,0)
                b.pin('bone' if deck=='DA' else 'grey',x-.021,.572,-.17,.032,.042,0)
                b.box('ivory',(x,.604,-.17),(.027,.002,.006))
            if s.engines==3:
                b.pad('red',(x,.515,-.147),(.031,.026,.031),.005,1)
                b.pin('bezel',x,.521,-.136,.006,.007)
            else:
                b.pad('alloy',(x,.525,-.148),(.034,.011,.036),.005,1)
        elif gulf or vision or deck=='E':
            b.pad('dark',(x,.514,-.17),(.019,.092,.024),.008)
            b.pad('bezel',(x,.564,-.164),(.044,.044,.082),.019,0,.008)
            if gulf:
                b.pad('chrome',(x,.584,-.172),(.044,.024,.039),.011,0)
                b.box('charcoal',(x,.576,-.129),(.038,.023,.025))
                b.box('grey',(x,.531,-.153),(.029,.021,.014))
            elif vision:
                b.pin('grey',x-.021,.578,-.155,.023,.042,0)
                b.pin('bezel',x-.019,.578,-.155,.025,.038,0)
                b.box('ivory',(x,.603,-.155),(.023,.002,.005))
            else:
                # Praetor A/T DISC is in the end of the grip. The TO/GA
                # actuator is lower down on the step of the lever arm.
                side=1 if i else -1
                b.pin('bezel',x-.022,.579,-.163,.026,.044,0)
                b.pin('charcoal',x+side*.022,.579,-.163,.021,.003*side,0)
                b.pin('alloy',x+side*.025,.579,-.163,.007,.004*side,0)
                b.pad('charcoal',(x+side*.014,.542,-.15),(.036,.024,.038),.009,0)
        else:
            # Level sloping grip on Prodigy, broad top on Pro Line, and
            # the narrower paired Garmin Citation handles.
            b.pad('alloy',(x,.517,-.17),(.018,.097,.022),.006)
            if o.id=='phenom100ex':
                b.pin('alloy',x-.022,.569,-.169,.023,.044,0)
                b.pin('silk',x-.021,.569,-.169,.025,.042,0)
                b.box('grey',(x,.594,-.169),(.023,.002,.003))
            elif deck=='P':
                b.loft('bezel',[[(x+u,v+y,z) for u,v in arc(.043,t,.009,4)]
                    for y,z,t in ((.535,-.213,.024),(.557,-.19,.041),
                                  (.566,-.148,.042),(.565,-.132,.026))])
                b.box('chrome',(x,.587,-.153),(.032,.003,.015))
            elif o.id in ('cl650','citationlong'):
                # Cylindrical handle and switches on the forward face.
                # The outboard TO/GA plunger is a separate child.
                b.pin('rubber',x-.022,.580,-.165,.029,.044,0)
                b.pin('bezel',x-.019,.580,-.165,.0295,.038,0)
                b.pin('grey',x,.577,-.192,.009,-.005)
                b.pin('ink',x,.577,-.197,.006,-.002)
                b.box('ivory',(x,.609,-.162),(.022,.002,.004))
            elif deck in ('CL','XLS'):
                b.pad('rubber',(x,.571,-.175),(.043,.059,.088),.018,0)
                b.pin('grey',x-.02,.588,-.162,.017,.04,0)
                b.pad('bezel',(x,.551,-.125),(.03,.025,.029),.006)
                if deck=='CL':
                    b.box('alloy',(x,.601,-.195),(.032,.004,.023))
            else:
                b.pad('bezel',(x,.572,-.17),(.044,.044,.087),.016,0)
                b.box('ivory',(x,.594,-.16),(.035,.002,.006))
                b.box('grey',(x,.561,-.123),(.03,.013,.023))
    o.joint(b,'Throttle','power',(0,.46,-.17),(1,0,0),-.57)
    for sign in (-1,1):
        x=sign*.127
        a.box('ink',(x,.457,-.113),(.018,.003,.208))
        for j in range(6):
            a.box('ivory',(x+sign*.02,.458,-.195+j*.035),(.015,.002,.004))
        b=Parts()
        if gulf or falcon:
            b.pad('alloy',(x,.504,-.124),(.012,.073,.017),.004)
            if sign>0:
                b.loft('bone',[[(x+u,.542+v,z) for u,v in arc(.047,h,.005,3)]
                               for z,h in ((-.147,.011),(-.134,.026),(-.096,.012))])
            else:
                b.pin('rubber',x-.023,.542,-.124,.016,.046,0)
                b.box('grey',(x,.558,-.124),(.034,.002,.004))
        elif vision or deck in ('CL','E'):
            b.pad('dark',(x,.504,-.124),(.013,.073,.022),.006)
            b.pad('ivory' if sign>0 else 'charcoal',(x,.543,-.124),(.041,.034,.046),.013,0)
            b.pin('alloy',x-.024,.543,-.124,.009,.048,0)
        else:
            b.pin('alloy',x,.467,-.124,.008,.075,1)
            b.pad('ivory' if sign>0 else 'bezel',(x,.544,-.124),(.047,.029,.032),.009)
        o.joint(b,'Flap' if sign>0 else 'Brake','flaps' if sign>0 else 'spoilers',
                (x,.461,-.124),(1,0,0),.64)


def _exec_easy_pedestal(o,a):
    # EASy keyboards sit forward of the two domed cursor controllers.
    # The recessed aft switch well is behind the hands, not under the keys.
    for side in (-1,1):
        x=.119*side
        a.pad('charcoal',(x,.463,.025),(.107,.014,.084),.008,1)
        for i in range(7):
            u=x+(i-3)*.014
            for j in range(5):
                z=-.005+j*.015
                a.box('bezel',(u,.472,z),(.011,.009,.012))
                a.box('ivory',(u,.477,z),(.004,.0015,.003))
        a.loft('bay',[[(x+p,y,.161+q) for p,q in arc(w,l,.018,3)]
                       for y,w,l in ((.454,.103,.179),(.5,.101,.164),(.523,.091,.107))])
        a.loft('grey' if o.s.deck=='DAX' else 'charcoal',
               [[(x+w*cos(t),y,.143+l*sin(t)) for t in np.arange(16)*tau/16]
                for y,w,l in ((.513,.043,.048),(.545,.043,.044),
                              (.561,.034,.037),(.573,.02,.022),(.577,.008,.01))])
        for d in (-1,1):
            a.pad('bezel',(x+d*.041,.539,.137),(.012,.034,.044),.005,0)
        a.pad('charcoal',(x,.465,.313),(.096,.02,.087),.012,1)
        for j in range(2):
            a.pin('alloy',x+.023*(2*j-1),.474,.32,.016,.006,1)
            a.pin('bezel',x+.023*(2*j-1),.479,.32,.012,.021,1)
    a.pad('dark',(0,.462,.341),(.124,.015,.148),.009,1)
    if o.id!='f6x':
        a.box('ink',(-.021,.471,.322),(.022,.005,.085))
        a.rod('alloy',(-.021,.47,.312),(-.028,.526,.289),.006,8)
        a.rod('blue',(-.028,.523,.29),(-.035,.563,.273),.012,10)
        a.pad('red',(.032,.482,.334),(.027,.027,.046),.009,1)
    else:
        for j in range(2):
            for i in range(3):
                a.pin('bezel',(i-1)*.038,.469,.297+j*.052,.014,.018,1)
                a.box('grey',((i-1)*.038,.488,.292+j*.052),(.004,.003,.011))


def _exec_feet(o,a,x):
    """Pedal mounts, pivot pins, footplates and floor wear strips."""
    deck=o.s.deck
    large=deck in ('GVII','GVIII','CL','BD','BD7','DA','DAX')
    fixed=a
    from deck553 import TYPES
    moving=o.id in TYPES or o.id in {
        'cj1','cj2','cj3','cj4','citationxls','citationm2','citationcj3','citationcj4',
        'phenom100ex','phenom300ev','praetor500e','praetor600e','f6x'
    }
    for j in (-1,1):
        a=fixed
        u=x+j*(.084 if large else .075)
        a.pad('alloy',(u,.005,-.366),(.115,.009,.364),.019,1)
        a.pad('dark',(u,.012,-.337),(.088,.009,.219),.014,1)
        a.box('charcoal',(u,.047,-.511),(.084,.085,.071))
        for d in (-1,1):
            post=u+(.019 if moving else .031)*d
            if moving:
                a.rod('alloy',(post,.108,-.48),(post,.108,-.4683),.011,8)
            tip=(.108,-.48) if moving else (.115,-.456)
            a.rod('alloy',(post,.067,-.508),(post,*tip),.011,8)
        if moving:a=Parts()
        a.pin('chrome',u-.059,.108,-.452,.016,.118,0)
        if o.id=='f8x':
            # SN 469 shows daylight through the braking plates and a bright
            # tube at each heel. Model each rib so the openings stay clear.
            for m in (-1.5,-.5,.5,1.5):
                a.rod('charcoal',(u+.033*m,.102,-.435),(u+.033*m,.25,-.479),.007,8)
            for n in range(4):
                a.pin('bezel',u-.056,.104+.048*n,-.435-.014*n,.008,.112,0)
            a.pin('alloy',u-.059,.097,-.425,.012,.118,0)
            a.pad('rubber',(u,.071,-.413),(.109,.014,.058),.006,1)
        elif deck in ('GVII','GVIII','E'):
            for d in (-1,1):
                a.rod('bay',(u+d*.039,.111,-.452),(u+d*.049,.228,-.487),.013,8)
            a.pad('rubber',(u,.218,-.469),(.125,.079,.039),.016)
            a.pin('rubber',u-.056,.109,-.431,.019,.112,0)
            for n in range(4):
                a.box('alloy',(u,.194+n*.016,-.447),(.094,.006,.005))
        else:
            w=.122 if large else .108
            a.loft('rubber',[[(u+p,y,z+q) for p,q in arc(width,.032,.011,3)]
                             for y,z,width in ((.077,-.433,w*.75),(.105,-.435,w),
                                               (.211,-.467,w),(.241,-.476,w*.83))])
            if deck in ('BD','BD7','CL'):
                for n in range(5):
                    a.rod('alloy',(u+.018*(n-2),.105,-.417),(u+.018*(n-2),.222,-.452),.0037,6)
            else:
                for n in range(6):
                    a.box('alloy',(u,.099+n*.024,-.416-n*.0072),(w*.79,.006,.007))
        if moving:
            o.pedal(a,x,j,(u,.108,-.452),.20)


def _exec_grip(o,g,x,sign):
    """Sidestick body swept from the gimbal to the thumb shelf."""
    family=o.s.deck
    if family in ('GVII','GVIII'):
        curve=((.765,0,0,.036,.036),(.789,0,-.002,.033,.032),
               (.829,.006,.005,.038,.051),(.868,.006,.016,.048,.062),
               (.887,.002,.013,.063,.063),(.906,0,.014,.048,.046))
        g.pad('alloy',(x,.889,-.233),(.062,.039,.03),.015)
        g.pin('red',x+sign*.012,.892,-.22,.008,.006)
        g.pin('bezel',x-sign*.011,.892,-.22,.009,.007)
    elif family=='BD7':
        curve=((.765,0,0,.034,.043),(.787,0,0,.039,.039),
               (.849,0,-.016,.042,.05),(.874,-.007,-.006,.053,.061),
               (.901,-.011,.001,.071,.059),(.91,-.011,0,.054,.047))
        g.pad('bay',(x-sign*.017,.894,-.235),(.058,.056,.02),.01)
        g.pin('red',x-sign*.03,.908,-.226,.009,.007)
        g.box('grey',(x-sign*.002,.898,-.222),(.017,.026,.009))
    elif family=='DAX':
        curve=((.765,0,0,.041,.041),(.801,0,-.006,.039,.046),
               (.843,.007,.003,.036,.049),(.863,.009,.009,.05,.062),
               (.889,0,.003,.063,.065),(.902,-.004,0,.054,.049))
        if o.id=='f6x':
            g.pin('alloy',x,.884,-.239,.014,.01)
            g.pin('ivory',x,.884,-.229,.009,.004)
            g.pad('bezel',(x-sign*.02,.86,-.252),(.032,.031,.042),.012)
            for j in range(3):
                g.pad('rubber',(x,.772+j*.008,-.265),(.073-.01*j,.007,.079-.01*j),.019,1)
        else:
            g.pad('rubber',(x-sign*.022,.893,-.248),(.037,.026,.048),.011)
            g.pin('red',x+sign*.015,.888,-.234,.01,.007)
            g.pin('grey',x-sign*.017,.89,-.226,.008,.009)
    else:
        curve=((.765,0,0,.037,.042),(.79,0,0,.043,.047),
               (.845,.006,.008,.04,.058),(.882,.004,.001,.055,.068),
               (.896,0,0,.047,.055))
        g.pad('bezel',(x,.881,-.228),(.046,.035,.021),.011)
        g.pin('red',x+sign*.013,.882,-.219,.007,.005)
        g.box('chrome',(x-sign*.006,.884,-.216),(.017,.01,.004))
    g.loft('charcoal',[[(x+sign*dx+p,y,-.265+dz+q) for p,q in arc(w,t,.019,4)]
                        for y,dx,dz,w,t in curve])
    g.pin('rubber',x,.766,-.265,.029,.01,1)
    g.pad('bezel',(x,.864,-.292),(.025,.029,.026),.01)


def _exec_wheel(o,b,x):
    # Sections in the grip's own plane, so the horns remain round at the bend.
    family=o.s.deck
    vision=family in ('BD','CL')
    if family=='P':
        # Phenom ram's horns slope downwards at the free ends.
        shape=((0,.013,0),(.058,.054,.31),(.089,.056,-.15),
               (.112,.046,-.65),(.132,.022,-.96),(.146,.001,-.99))
        b.loft('grey',[[(x+p,y,-.233+q) for p,q in arc(w,.049,.013,3)]
                       for y,w in ((.606,.042),(.63,.062),(.693,.112),(.705,.094))])
        b.pad('bezel',(x,.679,-.205),(.066,.019,.009),.006)
    elif vision:
        shape=((0,-.018,0),(.089,-.024,.08),(.126,-.011,.75),
               (.139,.009,1.38),(.139,.068,1.62),(.134,.108,1.81))
        b.pin('charcoal',x,.659,-.268,.072,.069)
        b.pin('chrome',x,.659,-.199,.059,.006)
        b.pin('rubber',x,.659,-.193,.052,.007)
        if o.id=='cl650':
            b.pin('alloy',x,.659,-.186,.036,.003)
            b.pin('bezel',x,.659,-.183,.03,.004)
        if family=='BD':
            b.box('alloy',(x,.66,-.185),(.041,.007,.004))
    elif family=='DA':
        shape=((0,-.036,0),(.093,-.034,.07),(.126,-.018,.72),
               (.13,.006,1.47),(.127,.082,1.59),(.121,.107,1.85))
        # Round wheel boss and the sloping pad on its upper rim (2000/900).
        b.pin('charcoal',x,.659,-.27,.062,.073)
        b.pin('rubber',x,.659,-.197,.055,.009)
        b.pin('bezel',x,.659,-.188,.05,.005)
        b.pad('charcoal',(x,.718,-.23),(.058,.026,.045),.009)
        b.box('alloy',(x,.732,-.228),(.037,.003,.021))
    else:
        shape=((0,-.035,0),(.104,-.031,.048),(.127,-.012,.81),
               (.133,.007,1.42),(.132,.076,1.63),(.13,.093,1.7))
        # The Garmin-equipped Citations have a faceted silver web below
        # their square centre boss. The XLS uses a broader black pad.
        b.loft('charcoal' if family=='XLS' else 'alloy',
               [[(x+p,y,-.232+q) for p,q in arc(w,.069,.013,4)]
                for y,w in ((.613,.089),(.631,.133),(.688,.17),(.699,.132))])
        if family=='XLS':
            b.pad('rubber',(x,.658,-.194),(.123,.062,.011),.018)
        else:
            b.pad('bezel',(x,.665,-.193),(.109,.056,.021),.013)
            b.box('bay',(x,.669,-.181),(.077,.041,.006))
    for d in (-1,1):
        rings=[]
        for i,(dx,dy,t) in enumerate(shape):
            w=.032 if i<3 else .043 if i<len(shape)-1 else .036
            rings.append([(x+d*(dx-p*sin(t)),.659+dy+p*cos(t),-.238+q)
                          for p,q in arc(w,.048,.014,4)])
        b.loft('bezel',rings)
        u=x+d*shape[-1][0]
        h=.659+shape[-1][1]
        if family=='P':
            u=x+d*.089
            h=.713
            b.pad('alloy',(x+d*.127,.678,-.242),(.043,.056,.054),.018)
        b.pad('rubber',(u,h,-.236),(.048,.046,.053),.013)
        b.pin('red' if d<0 else 'grey',u+d*.012,h+.008,-.211,.008,.007)
        b.box('alloy',(u-d*.01,h,-.208),(.012,.021,.009))
        if vision or family in ('DA','LAT','LON'):
            b.pin('bezel',u,h+.02,-.232,.011,.009,1)
            b.box('grey',(u,h+.029,-.232),(.018,.005,.006))


def _exec_glazing(o,a,coords,roof,sign):
    # Rubber reveals and fasteners follow the actual sloping frame, with an
    # open centre. A solid transparent placeholder would block inspection.
    for j in (1,2):
        lower=np.array(coords[j])
        upper=np.array(roof[j])
        for d in (-1,1):
            p=lower+[-sign*.021,0,.016+d*.027]
            q=upper+[-sign*.021,0,.016+d*.027]
            a.rod('rubber',p,q,.007,8)
        for u in np.linspace(.1,.9,5):
            x,y,z=lower*(1-u)+upper*u
            a.pin('alloy',x-sign*.042,y,z+.019,.004,-sign*.005,0)
    for j in (0,1):
        mid=(np.asarray(roof[j])+roof[j+1])/2
        low=(np.asarray(coords[j])+coords[j+1])/2
        a.rod('rubber',np.add(coords[j],(0,.018,.012)),np.add(coords[j+1],(0,.018,.012)),.019,10)
        if j==1:
            # A frame-mounted assist handle and sliding shade rail.
            p=np.array(roof[1])*.55+np.array(roof[2])*.45
            q=p+.305*(np.array(roof[2])-np.array(roof[1]))
            a.line('alloy',.009,p,p+[-sign*.034,-.04,0],q+[-sign*.034,-.04,0],q)
            a.rod('alloy',np.add(roof[1],(0,-.028,0)),np.add(roof[2],(0,-.028,0)),.008)
        elif o.s.deck in ('GVII','GVIII','BD','BD7','DAX','DA','CL'):
            # Parked wiper just above the lower windscreen seal.
            end=low*.808+mid*.192
            p=np.array(coords[1])*.824+np.array(roof[1])*.176
            a.line('charcoal',.008,p,end+[-sign*.081,0,-.027])
            a.rod('bezel',end+[-sign*.165,-.006,-.068],end+[sign*.084,.009,.027],.009,8)


def _exec_hud(o,a):
    # Flight-deck options as photographed. Only the housing and the perimeter
    # of the combiner are solid. The clear field has no sight-blocking quad.
    installs={'g500':(-1,), 'g600':(-1,), 'g700':(-1,1), 'g800':(-1,1),
              'global5500':(-1,), 'global6500':(-1,), 'global7500':(-1,),
              'global8000':(-1,), 'f8x':(-1,), 'f6x':(-1,1)}
    for d in installs.get(o.id,()):
        x=d*o.crew
        h=o.deck_height
        a.pad('bay',(x,h-.063,-.399),(.234,.082,.366),.034,1)
        a.pad('charcoal',(x,h-.109,-.413),(.186,.034,.207),.031,1)
        a.pin('ink',x,h-.121,-.419,.052,-.012,1)
        a.pin('blue',x,h-.132,-.419,.043,-.003,1)
        a.pin('alloy',x-.089,h-.147,-.493,.016,.178,0)
        if o.id=='g500':
            a.pad('rubber',(x,h-.152,-.398),(.204,.024,.174),.023,1)
            continue
        a.line('bezel',.011,(x+.084*d,h-.145,-.492),(x+.112*d,h-.193,-.505),
               (x+.112*d,h-.258,-.505))
        line=[(x+i,h-.252+j,-.505+.18*j) for i,j in arc(.213,.139,.038,4)]
        for i,p in enumerate(line):
            a.rod('alloy' if p[1]<h-.27 else 'bezel',p,line[i-1],.0033,6)
        a.pad('charcoal',(x,h-.185,-.511),(.116,.023,.024),.009)


def _exec_panel(o,a,W,row):
    s=o.s
    deck=s.deck
    # Recessed concentric selectors and a machined index.
    def knob(x,y,r=.013,z=-.583):
        a.pin('bezel',x,y,z,r,.022)
        a.pin('alloy',x,y,z+.02,r*.712,.009)
        a.box('ivory',(x,y+r*.33,z+.029),(.002,r*.66,.002))
    def backup(x,y,r=.031):
        a.pin('bezel',x,y,-.578,r+.006,.021)
        a.pin('grey',x,y,-.557,r,.004)
        a.pin('ink',x,y,-.553,r*.89,.005)
        for j in range(12):
            t=tau*j/12
            a.box('grey',(x+.71*r*sin(t),y+.71*r*cos(t),-.547),(.002,.004,.002))
        a.rod('ivory',(x,y,-.547),(x-.48*r,y+.43*r,-.547),.0019,6)
    def bank(x,y,n,across,z=-.542):
        a.pad('charcoal',(x,y,z-.019),(across,.066,.035),.011)
        for j in range(n):
            u=x+(j-(n-1)*.5)*across/n
            a.box('bezel',(u,y,z),(.7*across/n,.034,.018))
            a.box('fog',(u,y+.009,z+.01),(.43*across/n,.005,.002))
    if o.id in CLASSIC_CJ:
        if o.id=='cj2':
            for x in (.302,.468):
                for i in (-1,1):backup(x,row+.065*i,.047)
            o.display(a,'standby',.385,row+.065,-.553,.064,.07)
            backup(.385,row-.065,.038)
        if o.id=='cj4':
            o.display(a,'standby',0,row+.055,-.558,.059,.07)
            backup(0,row-.047)
        elif o.id=='cj3':
            o.display(a,'standby',-.182,row+.051,-.557,.073,.081)
            backup(-.182,row-.067)
            for y in (-.065,.065):
                o.display(a,'keys',.185,row+y,-.562,.086,.09)
        else:
            for i in (-1,0,1):backup(-.184,row+.087*i,.033)
            for j in range(6):
                x=.183 if o.id=='cj1' else .185
                y=row+.105-j*.042
                a.box('bezel',(x,y,-.563),(.101,.039,.022))
                a.box('ink',(x,y,-.548),(.062,.023,.009))
                knob(x+.042,y,.009,-.55)
        for d in (-1,1):
            for y in (-.222,-.296):bank(.376*d,row+y,7,.264)
            for j in range(4):knob(.571*d,row+.092-j*.069,.014,-.565)
        return
    for d in (-1,1):
        if deck=='CL':
            # Portrait panels in the 3500 leave room for lateral round
            # outlets. The 650 has a wider blue-grey instrument surround.
            x=d*W*.888
            a.pad('alloy',(x,row,-.577),(.147,.286,.044),.039)
            if o.id=='cl3500':
                for j in range(2):
                    a.pin('bezel',x,row+.068-.127*j,-.553,.049,.014)
                    a.pin('grey',x,row+.068-.127*j,-.54,.042,.006)
                    a.pin('ink',x,row+.068-.127*j,-.534,.033,.004)
                    for i in range(-2,3):
                        a.box('bay',(x,row+.068-.127*j+.011*i,-.527),(.042,.004,.005))
            else:
                backup(x,row+.074)
                for n in range(3):
                    knob(x-.04+.04*n,row-.017,.014,-.554)
                bank(x,row-.091,3,.117)
        elif deck in ('BD','BD7'):
            x=d*(W-.081)
            a.pad('bay',(x,row,-.57),(.143,.291,.051),.017)
            if deck=='BD':
                for i in range(2):
                    for j in range(3):
                        knob(x+.051*(i-.5),row+.09-.057*j,.016,-.544)
                bank(x,row-.096,4,.135)
            else:
                a.pad('bezel',(x,row-.051,-.538),(.123,.135,.018),.013)
                a.pad('ink',(x,row-.053,-.526),(.102,.104,.008),.006)
                for j in range(3):
                    knob(x+(j-1)*.039,row+.068,.011,-.545)
        elif deck in ('DAX','DA','E'):
            # The narrow inter-display columns carry a vertical sequence
            # of keys. Their centres come from the actual display gap.
            x=d*((.464/2) if deck=='E' else (W*.606/2))
            if deck in ('DA','DAX'):
                a.pad('bay',(x,row,-.572),(.105,.254,.045),.013)
                if d==-1:
                    o.display(a,'standby',x,row+.072,-.54,.074,.066)
                    knob(x+.026,row-.087,.013,-.55)
                    a.box('amber',(x-.014,row-.035,-.546),(.019,.071,.012))
                else:
                    a.pad('charcoal',(x-.016,row-.031,-.55),(.032,.111,.018),.008)
                    a.box('amber',(x+.014,row-.035,-.546),(.019,.071,.012))
                    knob(x-.016,row-.061,.015,-.543)
                a.box('red',(x+d*.014,row-.035,-.537),(.012,.05,.012))
                if deck=='DA':
                    knob(d*(W-.107),row-.054,.018)
                continue
            for j in range(7):
                a.box('bezel',(x,row+.102-j*.033,-.561),(.03,.026,.045))
                a.box('fog',(x,row+.109-j*.033,-.537),(.017,.003,.003))
            a.pad('sand',(d*(W-.052),row-.104,-.563),(.068,.387,.055),.027)
            bank(d*.459,row-.244,7,.314)
        elif deck in ('GVII','GVIII'):
            # Mounting feet for the raised Symmetry guidance pod.
            x=d*W*.385
            a.pad('bezel',(x,o.cap-.021,-.45),(.124,.112,.065),.019)
            bank(.43*d,row-.237,6,.272)
            if o.id in ('g600','g800'):
                for j in range(3):
                    knob(d*(.594+.049*j),row-.233,.014,-.578)
        elif deck=='XLS':
            knob(d*(W-.045),row-.048)
            knob(d*(W-.045),row+.061)
            if getattr(o,'derivative','')=='ascend':
                if d<0:o.display(a,'standby',-.219,row,-.565,.052,.061)
            elif d==1:
                for j in range(3):
                    backup(-.207 if getattr(o,'derivative','')=='p180' else -.315,row+.084-.083*j,.028)
        elif deck=='P':
            # Black centre post widens into the raised backup attitude unit.
            a.pad('charcoal',(0,o.cap+.036,-.556),(.129,.122,.164),.017)
            for j in range(3):
                knob(d*(W-.027),row+.075-j*.067,.014,-.562)
        else:
            if deck in ('CJ','CJ4'):
                bank(d*(W-.184),row-.227,6,.242)
                for n in range(3):
                    knob(d*(W-.227+.041*n),row-.309,.014)
            else:
                bank(d*.387,row-.227,6,.202)
                knob(d*(W-.061),row-.128,.018)
    if deck in ('DA','DAX'):
        knob(-.266,row-.23,.019)
        if o.id=='f900lx':
            backup(-.374,row-.239)
        elif o.id=='f2000lxs':
            bank(-.373,row-.226,2,.076)
            knob(-.267,row-.294,.016)
    elif deck in ('CJ','CJ4','LAT','LON','P'):
        # Keep the standby on the glare shield rather than covering an MFD.
        x=0 if deck=='P' else -W*.399
        y=o.cap+.064 if deck=='P' else o.cap+.058
        a.pad('charcoal',(x,y-.015,-.506),(.113,.113,.126),.018)
        o.display(a,'standby',x,y,-.42,.073,.052)
    elif deck=='CL':
        if o.id=='cl3500':
            o.display(a,'standby',0,row+.059,-.541,.071,.078)
            backup(0,row-.061)
        else:
            o.display(a,'standby',0,row+.028,-.541,.069,.072)
            knob(0,row-.083,.023)
    elif deck=='E':
        o.display(a,'standby',-.274,row-.219,-.541,.064,.053)


def _exec_console(o,a):
    """Outboard equipment and the different top surfaces aft of the levers."""
    k=o.id
    s=o.s
    typ=s.deck
    for d in (-1,1):
        # Sunken chart bin and interphone panel outboard of the seat.
        # Use the armrest mounting height for the side-stick versions.
        x=d*(o.half-(.113 if d<0 and k=='citationlat' else .081))
        if s.stick:
            a.pad('bay',(x,.558,.039),(.126,.354,.648),.033,1)
            a.pad('charcoal',(x,.732,.042),(.129,.031,.606),.021,1)
        else:
            a.pad('bay',(x,.446,.067),(.117,.418,.661),.029,1)
            a.pad('charcoal',(x,.662,.067),(.127,.033,.671),.017,1)
        y=.748 if s.stick else .679
        # Tiller-equipped flight decks only. Keep the swept grip outboard
        # of the stick and forward of the controller on the side ledge.
        if d<0 and k=='citationlat':
            from steering import latitude_tiller
            latitude_tiller(o,a,x,y,-.178)
        if d<0 and k in ('g400','g500','g600','g700','g800','cl3500','cl650',
                         'global5500','global6500','global7500','global8000',
                         'f2000lxs','f900lx','citationlong','c750','c750p'):
            from steering import handwheel
            falcon=k.startswith('f')
            handwheel(o,a,x,y,-.186 if s.stick else -.224,
                      'rim' if falcon else 'crank' if k.startswith('global') else 'bow',
                      .045,-1.02 if falcon else 1.15)
        a.pad('ink',(x,y,.204),(.079,.009,.223),.014,1)
        a.pad('dark',(x,y+.006,.205),(.059,.006,.208),.011,1)
        if k in ('g500','global5500','cl3500','citationcj3','phenom100ex','f2000lxs'):
            # Paper side pocket. The exposed tabs show the pocket depth.
            for j in range(3):
                a.box('bone' if j%2 else 'fog',(x+.014*(j-1),y+.019,.21),(.01,.026+.014*j,.157))
        else:
            a.pin('alloy',x,y+.005,.254,.037,.005,1)
            a.pin('bezel',x,y+.01,.254,.031,.003,1)
        if typ in ('BD','BD7','GVII','GVIII','DAX','E'):
            # Aft edge of the armrest-mounted controller and its palm rest.
            a.pad('rubber',(x,y+.013,-.032),(.089,.02,.174),.019,1)
            if k in ('global6500','global7500','global8000','g600','g700','g800'):
                a.pin('bezel',x,y+.024,-.059,.035,.016,1)
                a.pin('alloy',x,y+.04,-.059,.027,.005,1)
                a.pin('charcoal',x,y+.045,-.059,.022,.006,1)
                a.box('grey',(x,y+.052,-.071),(.003,.002,.012))
            else:
                for i in range(3):
                    for j in range(3):
                        a.box('alloy',(x+.024*(i-1),y+.028,-.092+j*.027),(.017,.012,.019))
            a.pad('dark',(x,y+.036,.022),(.073,.037,.061),.021,1,.011)
        else:
            start_z=-.070 if d<0 and k=='citationlat' else -.144
            for j in range(3):
                a.pin('rubber',x,y,start_z+j*.051,.019,.018,1)
                a.pin('grey',x,y+.016,start_z+j*.051,.012,.008,1)
        # Hood trim and dedicated vents outboard of the Pro Line faces.
        if typ in ('BD','BD7','CL','XLS','P','CJ','CJ4','LAT','LON'):
            wing=typ in ('P','CJ','CJ4','LAT','LON')
            u=d*(o.half-(.09 if wing else .13))
            vent_y=o.cap-(.413 if wing else .365)
            z=-.511
            a.pad('bay',(u,vent_y-.021,z-.043),(.098,.185,.088),.019)
            a.pin('charcoal',u,vent_y,z,.039,.014)
            a.pin('alloy',u,vent_y,z+.014,.034,.005)
            a.pin('ink',u,vent_y,z+.018,.028,.005)
            for j in range(3):
                a.box('grey',(u,vent_y+.012*(j-1),z+.025),(.039,.003,.007))
        if typ in ('GVII','GVIII'):
            # Paired cursor-controller drains with inset guide bars.
            u=d*.119
            a.pad('ink',(u,.46,.166),(.103,.01,.193),.021,1)
            a.pad('bezel',(u,.474,.168),(.083,.021,.18),.021,1)
            for h in (-1,1):
                a.pin('alloy',u+h*.041,.482,.081,.004,.162)
        if typ in ('LAT','LON'):
            a.pad('charcoal',(d*.134,.475,.365),(.072,.033,.14),.016,1)
            for j in range(2):
                a.pin('rubber',d*.134,.491,.336+j*.056,.024,.012,1)
                a.pin('chrome',d*.134,.502,.336+j*.056,.016,.006,1)
        if typ=='CL':
            a.pad('alloy',(d*.147,.49,.139),(.048,.047,.083),.008,1)
            a.box('red',(d*.147,.523,.141),(.023,.024,.041))
        if typ in ('BD','BD7','DA','DAX','E'):
            a.pad('dark',(d*.038,.465,.164),(.069,.019,.183),.011,1)
            for i in range(2):
                a.pin('bezel',d*.038,.475,.103+i*.053,.021,.013,1)
                a.pin('alloy',d*.038,.487,.103+i*.053,.014,.008,1)
            for j in range(2):
                a.box('bezel',(d*.038,.482,.203+j*.029),(.046,.014,.021))
                a.box('fog',(d*.038,.49,.206+j*.029),(.026,.003,.004))
    if typ in ('GVII','GVIII'):
        a.pad('charcoal',(0,.47,.161),(.119,.03,.174),.018,1)
        for j in range(3):
            a.box('grey',(0,.488,.102+.031*j),(.077,.011,.024))
            for i in range(3):
                a.box('bezel',(.024*(i-1),.494,.102+.031*j),(.017,.006,.017))
        a.pin('alloy',0,.484,.211,.029,.017,1)
        a.pin('bezel',0,.498,.211,.021,.011,1)
        for d in (-1,1):
            x=d*.101
            a.pad('bezel',(x,.464,.344),(.135,.018,.162),.022,1)
            if d<0:
                a.pad('dark',(x,.486,.352),(.102,.029,.122),.018,1)
                a.box('grey',(x,.502,.352),(.047,.004,.061))
                a.box('cream',(x,.507,.343),(.037,.01,.022))
            elif k in ('g700','g800'):
                for sign in (-1,1):
                    a.pin('alloy',x+.031*sign,.475,.343,.03,.009,1)
                    a.pin('ink',x+.031*sign,.484,.343,.026,.004,1)
            else:
                a.pad('ink',(x,.475,.344),(.116,.004,.142),.013,1)
    if typ in ('DA','DAX'):
        a.pad('charcoal',(0,.463,.441),(.302,.024,.035),.011,1)
        for j in range(s.engines):
            x=(j-(s.engines-1)/2)*.062
            a.box('rubber',(x,.481,.439),(.051,.016,.026))
            a.box('green',(x,.49,.439),(.032,.004,.01))
    if typ in ('CJ','CJ4','P','XLS'):
        # Friction wheel and the round stages of the pedestal dial.
        a.pad('bezel',(0,.47,.043),(.139,.021,.051),.014,1)
        a.pin('alloy',0,.481,.043,.02,.015,1)
        a.pin('bezel',0,.495,.043,.016,.011,1)
        for d in (-1,1):
            a.box('grey',(.048*d,.485,.043),(.016,.011,.028))


def _exec_web(a,mat,width,points):
    # The width is across the lap or shoulder. Give each run thickness.
    for p,q in zip(points,points[1:]):
        normal=np.cross(np.subtract(q,p),[1.,0,0])
        normal*=.002/np.linalg.norm(normal)
        a.loft(mat,[[np.add(pos,[u*width/2,0,0])+v*normal
                    for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for pos in (p,q)])


def _exec_backrest(o,a,x,H,back,p,d,mat):
    # Inner panel and side bolsters are modelled in seat space. The wide
    # shoulders narrow into the lower lumbar section on the Nuage seats.
    k=o.id
    nuage=k in ('cl3500','global5500','global6500','global7500','global8000')
    gulf=o.s.deck in ('GVII','GVIII')
    falcon=o.s.deck in ('DA','DAX')
    tall=k in ('cj3','cj4','citationm2','citationcj3','phenom100ex','phenom300ev')
    panel='suede' if k=='cj4' else 'espresso' if k=='g500' else 'suede' if k=='citationcj3' else mat
    if nuage:
        a.loft(mat,[[(x+u,H+y,back-d*(f+v)) for u,v in arc(p*w,t,.044,4)]
                    for y,w,t,f in ((.042,.73,.143,.061),(.165,.84,.163,.067),
                                    (.305,.76,.146,.058),(.532,.95,.138,.051),
                                    (.601,.973,.122,.048),(.664,.832,.079,.041))])
        for h in (-1,1):
            a.line('edge',.003,(x+h*.326*p,H+.095,back-d*.126),
                   (x+h*.254*p,H+.284,back-d*.133),
                   (x+h*.408*p,H+.562,back-d*.111))
        a.pad(mat,(x,H+.388,back-d*.107),(p*.505,.221,.062),.056,2,.019)
    else:
        a.pad(panel,(x,H+.341,back-d*.081),(p*.673,.485,.068),.041,2,.029)
        for j in (-1,1):
            # Rounded tapered side pads with seam welting.
            a.loft(mat,[[(x+j*(p*b+u),H+y,back-d*(.071+v)) for u,v in arc(p*w,t,.031,3)]
                        for y,b,w,t in ((.076,.36,.132,.071),(.125,.379,.192,.112),
                                        (.292,.382,.188,.122),(.487,.376,.183,.11),
                                        (.554,.367,.18,.097),(.589,.333,.139,.072))])
            a.rod('edge',(x+j*p*.308,H+.141,back-d*.121),
                  (x+j*p*.308,H+.542,back-d*.121),.0026,6)
    if k in ('c750','c750p'):
        # Backrest inserts, based on the selected 0119 and 0516 interiors.
        face=back-d*.147
        if k=='c750':
            for j in (-1,1):
                a.line('suede',.003,(x+j*.31*p,H+.558,face),(x+j*.169*p,H+.374,face),
                       (x+j*.166*p,H+.122,face))
            a.line('suede',.003,(x-.167*p,H+.374,face),(x+.167*p,H+.374,face))
            a.pad(mat,(x,H+.249,face+d*.004),(.319*p,.23,.035),.021,2,.009)
        else:
            for j in (-1,1):
                a.pad(mat,(x+j*p*.218,H+.326,face+d*.004),(.175*p,.405,.048),.032,2,.009)
                a.line('camel',.003,(x+j*p*.125,H+.128,face),(x+j*p*.125,H+.519,face))
            a.pad(mat,(x,H+.57,back-d*.104),(.55*p,.178,.157),.053,2,.026)
    if k in CLASSIC_CJ:
        # Separate leather inserts within the bolsters. The fabric finish
        # is illustrative. Do not resize another type's entire seat mesh.
        if k=='cj2':
            for j in (-1,0,1):
                a.pad(mat,(x+j*p*.195,H+.34,back-d*.119),(.19*p,.401,.024),.029,2,.009)
        else:
            levels={'cj1':(.15,.35,.534),'cj3':(.143,.29,.422,.539),
                    'cj4':(.148,.287,.418,.495,.552)}[k]
            for y0,y1 in zip(levels,levels[1:]):
                a.loft(panel,[[(x+u,H+.5*(y0+y1)+v,back-d*t)
                   for u,v in arc(p*w,(y1-y0-.004)*f,.018,4)]
                   for w,t,f in ((.592,.11,1),(.57,.124,.94),(.499,.129,.67))])
        for sign in (-1,1):
            u=x+sign*p*.313
            a.line('edge',.0017,(u,H+.113,back-d*.118),
                   (u,H+.315,back-d*.124),(u,H+.544,back-d*.114))
    elif k in ('g600','phenom300ev','citationcj4','citationlong','praetor600e'):
        # Raised quilt cells, clipped to the centre panel. Each cell swells
        # towards its centre; nothing extends beyond the side seam.
        w=.139*p
        dy=.047
        for r in range(7):
            for j in range(4-r%2):
                u=x+(j-(3-r%2)*.5)*w
                y=H+.194+r*dy
                a.loft(mat,[[(u+h*w*.5*scale,y+t*dy*scale,back-d*f)
                             for h,t in ((0,1),(1,0),(0,-1),(-1,0))]
                            for f,scale in ((.113,.984),(.12,.852),(.124,.32))])
    elif k in ('g700','cl650','f6x','f8x','citationlat'):
        n=6 if k=='g700' else 3 if k=='f8x' else 4
        for i in range(n):
            y=H+.134+(i+.5)*.414/n
            a.loft(mat,[[(x+u,y+v,back-d*t) for u,v in arc(w*p,.406/n*scale,.021,3)]
                        for t,w,scale in ((.111,.612,1),(.125,.56,.877),(.127,.495,.682))])
    elif k in ('g400','g500','g800','f2000lxs','citationxls','praetor500e'):
        for h in (-1,1):
            a.line('edge',.0024,(x+h*.203*p,H+.149,back-d*.116),
                   (x+h*.206*p,H+.363,back-d*.116),(x+h*.287*p,H+.527,back-d*.116))
    if nuage:
        a.pad(mat,(x,H+.68,back-d*.045),(.978*p,.186,.191),.078,2,.044)
        a.pad(mat,(x,H+.673,back-d*.126),(.746*p,.148,.058),.054,2,.018)
    elif tall:
        m='ash' if k=='citationcj3' else mat
        a.pad(m,(x,H+.74,back-d*.016),(p*.846,.187,.15),.072,2,.038)
        a.pad(m,(x,H+.727,back-d*.092),(p*.738,.131,.047),.036,2,.016)
        if k=='phenom300ev':
            a.pad('camel',(x,H+.658,back-d*.101),(p*.669,.036,.022),.013)
    elif gulf or k in ('praetor500e','praetor600e'):
        a.pad(mat,(x,H+.627,back-d*.042),(p*.931,.254,.154),.086,2,.04)
        a.pad('edge',(x,H+.652,back-d*.119),(p*.462,.196,.03),.043)
        a.pad(mat,(x,H+.654,back-d*.136),(p*.446,.191,.048),.043,2,.014)
    elif falcon or k=='cl650':
        a.pad(mat,(x,H+.667,back-d*.042),(p*.986,.199,.164),.058,2,.041)
        a.pad(mat,(x,H+.658,back-d*.122),(p*.864,.16,.044),.054,2,.014)
    else:
        a.pad(mat,(x,H+.70,back-d*.044),(p*.836,.192,.166),.051,2,.035)
        a.pad(mat,(x,H+.703,back-d*.128),(p*.671,.138,.041),.033,2,.012)
    if k in ('citationlong','citationxls','citationcj4','phenom300ev','praetor600e'):
        h=1 if x>0 else -1
        a.pad('alloy',(x+h*.341*p,H+.586,back-d*.12),(.042,.046,.025),.009)
        _exec_web(a,'suede',.032,[(x+h*.341*p,H+.586,back-d*.136),
                  (x+h*.346*p,H+.354,back-d*.139),(x+h*.378*p,H+.125,back-d*.138)])


def _exec_arm(o,a,x,z,d,w,mat):
    """Seat control, latch and shaped plinth. Leave the table sweep clear."""
    deck=o.s.deck
    if deck in ('BD','BD7','CL'):
        a.pad('alloy',(x,.341,z-d*.196),(w*.678,.039,.042),.008)
        a.box('red',(x,.305,z-d*.218),(.019,.062,.011))
    elif deck in ('GVII','GVIII'):
        a.pad(mat,(x,.209,z-d*.211),(w*.835,.263,.068),.04,2,.024)
        a.pad('alloy',(x,.321,z-d*.249),(.031,.068,.016),.01)
    else:
        a.pad('charcoal',(x,.153,z-d*.21),(w*.639,.131,.037),.019)
        a.box('alloy',(x,.217,z-d*.235),(w*.611,.009,.016))
    h=-1 if x>0 else 1
    arm=x+h*(w*.5+.027)
    if deck=='E' or o.id in ('cl3500','global7500','global8000','citationxls'):
        a.pad('alloy',(arm,.731,z-.094*d),(.044,.009,.126),.011,1)
        a.pad('ink',(arm,.736,z-.094*d),(.037,.005,.118),.009,1)
        for i in range(4):
            a.box('fog',(arm,.739,z-d*(.053+.026*i)),(.016,.002,.005))
    elif deck.startswith('GV'):
        a.pad('bezel',(arm,.654,z-.202*d),(.043,.074,.017),.013)
        for j in range(2):
            a.box('chrome',(arm,.641+.022*j,z-.213*d),(.025,.008,.011))
    else:
        a.pad('chrome',(arm,.649,z-.202*d),(.033,.067,.021),.013)
        a.box('rubber',(arm,.642,z-.215*d),(.016,.031,.007))


def _exec_lounge(o,a,w,H,windows,mid,side,z1):
    """Light coves, window valances, service ledges and end-wall equipment."""
    s=o.s
    k=o.id
    gulf=s.deck.startswith('GV')
    global_jet=s.deck in ('BD','BD7')
    narrow=s.width<1.7
    # Long valances and discontinuous panel joints give the roof its
    # curvature without putting a second flat plane under the roof.
    for d in (-1,1):
        if gulf or global_jet:
            mat=s.veneer if k in ('global6500','g800') else 'bone'
            a.loft(mat,[[(d*x,y,z) for x,y in
                ((w*.365,H-.012),(w*.382,H-.033),(w*.529,H-.078),
                 (w*.612,H-.077),(w*.67,H-.013),(w*.64,H+.009),(w*.39,H+.009))]
                for z in (2.05,z1-.05)])
            a.box('lamp',(d*.356*w,H-.018,mid),(.033,.012,s.length-.101))
            a.box('champagne',(d*.39*w,H-.04,mid),(.021,.011,s.length-.101))
        if s.deck=='E' or k in ('f8x','phenom100ex','phenom300ev'):
            # Continuous recessed rail with individual PSU groups.
            a.pad('ebony' if s.deck=='E' else 'charcoal',(d*w*.585,H-.079,mid),
                  (.168,.026,s.length-.113),.012,2)
            for z in windows:
                for i in (-1,1):
                    a.pin('chrome',d*w*.585,H-.09,z+i*.133,.022,-.016,1)
                    a.pin('lamp',d*w*.585,H-.104,z+i*.133,.014,-.006,1)
        if s.deck in ('CJ','CJ4'):
            u=d*w*.191
            for z in windows:
                a.pin('alloy' if k!='citationcj3' else 'brass',u,H-.002,z,.044,-.014,1)
                a.pin('bezel',u,H-.015,z,.037,-.008,1)
                a.pin('cream',u,H-.021,z,.024,-.006,1)
        for i,z in enumerate(windows):
            # Window interspaces carry the control rail. No insert in the aperture.
            if i+1<len(windows):
                zz=(z+windows[i+1])/2
                if gulf or s.deck in ('DAX','DA','E'):
                    y=H*.542
                    u=d*(side(y)-.011)
                    a.pad('champagne',(u,y,zz),(.019,.044,.119),.012,0)
                    for j in range(3):
                        a.box('dark',(u-d*.011,y,zz+.029*(j-1)),(.008,.015,.019))
                if k in ('g400','g600','g800'):
                    # Two pivoting reading light heads at the upper reveal.
                    y=H*.754
                    x=d*(side(y)-.022)
                    a.pad('alloy',(x,y,zz),(.027,.163,.042),.014,0)
                    for j in (-1,1):
                        a.pin('cream',x-d*.012,y+j*.054,zz,.013,-d*.01,0)
                if k in ('global7500','global8000','f8x','citationlong'):
                    for y in (H*.506,H*.577):
                        a.box('edge',(d*(side(y)-.004),y,zz),(.006,.003,.201))
                if k in ('cl650','citationxls','praetor500e','praetor600e'):
                    a.pad('bezel',(d*(w-.104),.706,zz),(.091,.009,.126),.016,1)
                    a.pad('alloy',(d*(w-.104),.711,zz),(.076,.005,.11),.009,1)
                    a.box('ink',(d*(w-.104),.714,zz),(.059,.004,.079))
            if global_jet or k in ('f6x','f8x','citationlat','citationlong'):
                a.box('lamp',(d*(w-.158),.161,z),(.011,.013,s.length/s.windows-.029))
        # Undershelf strips. Keep the table hinge recess free.
        a.box('edge',(d*(w-.155),.594,mid),(.011,.039,s.length-.027))
        for zz in (o.table_z-.39,o.table_z+.39):
            u=d*(w-.11)
            a.pin('chrome',u,.708,zz,.046,.005,1)
            a.pin('ink',u,.713,zz,.04,.003,1)
            a.pin('dark',u,.716,zz,.031,.001,1)
        if k in ('g400','g500','global5500','citationlong','citationlat'):
            zz=o.table_z+.494
            a.pin('alloy',d*(w-.11),.704,zz,.046,.011,1)
            a.pin('ink',d*(w-.11),.714,zz,.04,.004,1)
    # Recessed ceiling light modules and a central trim spine on the Citations.
    if s.deck in ('CJ','CJ4','XLS'):
        for i in range(len(windows)):
            z=windows[i]
            a.pad('shell',(0,H-.009,z),(.137,.019,s.length/s.windows-.016),.032,1)
            if k=='citationcj4' or k=='citationxls':
                a.pad('edge',(0,H-.021,z),(.103,.012,.237),.027,1)
                a.pad('lamp',(0,H-.027,z),(.087,.005,.221),.024,1)
    elif s.deck=='P':
        a.pad('shell' if k=='phenom100ex' else 'suede',(0,H-.012,mid),(.25,.03,s.length-.075),.048,1)
        for d in (-1,1):
            a.box('cream',(d*.119,H-.028,mid),(.01,.006,s.length-.154))
    # Bulkhead trim follows the arch of the lining. Distinct recessed doors
    # and an upper monitor can be seen from both directions of the tour.
    for z,d in ((2,-1),(z1,1)):
        a.pad('charcoal',(0,H*.488,z-d*.049),(.642,H*.957,.018),.068)
        for j in (-1,1):
            a.pad(s.veneer,(j*.153,H*.47,z-d*.074),(.3,H*.925,.023),.034)
            a.box('champagne',(j*.021,H*.493,z-d*.091),(.004,H*.796,.008))
            a.pin('alloy',j*.058,H*.47,z-d*.087,.018,-d*.016)
            a.pin('champagne',j*.058,H*.47,z-d*.102,.012,-d*.007)
        a.pad('bezel',(0,H*.949,z-d*.078),(.24,.037,.037),.014)
        a.box('cream',(0,H*.947,z-d*.099),(.178,.013,.009))
        if not narrow:
            for h in (-1,1):
                x=h*.359
                a.box('edge',(x,H*.502,z-d*.019),(.022,H*.817,.038))
                a.box('champagne',(x,H*.502,z-d*.042),(.007,H*.811,.01))
                if k in ('g500','g600','g700','cl3500','global6500','f6x','f8x','praetor600e'):
                    a.pad('cream',(x,H*.702,z-d*.043),(.013,.233,.016),.006)
        if d>0 and k in ('g500','g600','g700','cl3500','cl650','global6500','global7500','f6x','f8x',
                          'praetor500e','praetor600e','citationxls','citationlat','citationlong'):
            # Raised upper-wall display above the seat crown, not over a window.
            x=(-1 if k in ('cl650','global7500','f8x','citationlat') else 1)*w*.56
            y=H-.351 if not narrow else H-.261
            wide=min(w*.527,.543)
            a.pad('charcoal',(x,y,z-.052),(wide,.539*wide,.063),.021)
            a.pad('bezel',(x,y,z-.085),(wide-.018,.539*wide-.014,.016),.011)
            a.box('ink',(x,y,z-.095),(wide-.04,.539*wide-.032,.005))
            a.box('blue',(x,y+.041,z-.099),(wide-.064,.051,.006))
            for j in range(4):
                a.box('fog',(x-wide*.097,y-.011-.014*j,z-.099),(wide*(.51-.057*j),.004,.003))
            a.pin('green',x+.44*wide,y-.248*wide,z-.095,.003,-.004)
    if k in ('g400','g600','global6500','cl3500','praetor600e'):
        for i in range(int(s.length/.237)-1):
            z=2.22+i*.237
            if k=='global6500':
                for d in (-1,1):
                    a.rod('fog',(0,.002,z),(d*.387,.002,z+.157),.004,6)
            elif k=='g600':
                a.rod('grey',(-.256,.003,z),(.371,.003,z+.191),.009,6)
            else:
                a.box('bay',(0,.002,z),(.437,.003,.006))
    if k=='g600':
        for i in range(4):
            z=2.14+i*1.52
            a.rod('red',(-.43,.003,z),(.531,.003,z+1.47),.015,8)


def _exec_tabletop(o,a,w,mid,z1):
    k=o.id
    s=o.s
    # The right-hand table is shown deployed on aircraft photographed
    # with two tables. Its mate on the left remains fully articulated.
    if k in ('g500','g600','cl650','global5500','global7500','f2000lxs','f8x',
             'praetor500e','phenom300ev','citationm2','citationcj4','citationxls',
             'citationlat','citationlong'):
        length=.588 if w<.91 else .655
        span=min(.549,w*.414)
        x=w-.152-span*.5
        z=o.table_z
        a.pad(s.veneer,(x,.748,z),(span,.036,length),.042,1,.01)
        a.pad('alloy',(x,.768,z),(span-.018,.006,length-.018),.034,1)
        a.pad(s.veneer,(x,.772,z),(span-.029,.006,length-.032),.029,1)
        a.box('edge',(x,.776,z),(.003,.002,length-.039))
        for i in (-1,1):
            a.rod('alloy',(w-.184,.594,z+i*.192),(x,.728,z+i*.192),.01)
        # Portable work items seen in the photos, built from plain solids.
        if k in ('g600','global7500','citationcj4','citationxls'):
            a.pad('alloy',(x,.784,z),(.221,.014,.283),.012,1)
            a.pad('dark',(x,.794,z-.029),(.177,.006,.191),.008,1)
            for j in range(5):
                for i in range(9):
                    a.box('suede',(x-.068+.017*j,.798,z-.109+i*.02),(.013,.004,.014))
            a.pad('alloy',(x+.106,.882,z),(.014,.19,.28),.01,0)
            a.box('ink',(x+.097,.883,z),(.006,.162,.258))
            a.box('blue',(x+.092,.905,z),(.004,.034,.212))
        elif k in ('g500','cl650','global5500','citationlong'):
            for j in (0,1):
                a.pad('shell' if j else 'ebony',(x,.781+j*.012,z),(.254-j*.013,.012,.339-j*.013),.01,1)
            for i in range(6):
                a.box('grey',(x-.077+i*.013,.8,z),(.004,.002,.237))
    if k=='g700':
        # Stalk and folding tablet ledge on the starboard sidewall.
        x=w-.114
        z=o.table_z
        a.pin('alloy',x,.703,z,.026,.026,1)
        a.pad('charcoal',(x,.787,z),(.038,.142,.038),.009)
        a.pin('chrome',x-.021,.845,z,.015,.042,0)
        a.pad('ebony',(x,.871,z-.127),(.072,.037,.303),.015,1)
        a.box('bezel',(x-.021,.891,z-.127),(.01,.009,.26))
    if k in ('praetor500e','praetor600e'):
        # Shallow side console with integrated passenger controls.
        x=w-.131
        a.pad('ebony',(x,.717,o.table_z),(.178,.038,.606),.029,1)
        a.pad('alloy',(x,.738,o.table_z),(.153,.01,.552),.031,1)
        a.pad('ink',(x,.745,o.table_z),(.131,.008,.519),.029,1)
        for j in range(4):
            a.pin('blue',x,.749,o.table_z+.079*j-.114,.028,.004,1)


def _exec_equipment(o,a,W,row):
    """Installed and removable kit on the panel wings, selected by example."""
    k=o.id
    s=o.s
    if s.deck in ('BD','BD7'):
        # Both variants have EFB mounts. Show them empty or with a removable
        # device installed, never as an additional fixed avionics display.
        for d in (-1,1):
            u=d*(W-.086)
            a.pin('dark',u,row-.019,-.531,.034,.046)
            a.pin('alloy',u,row-.019,-.481,.029,.016)
            a.pad('charcoal',(u,row-.019,-.456),(.13,.173,.019),.009)
            for h in (-1,1):
                a.box('bezel',(u+h*.046,row-.019,-.442),(.022,.183,.022))
                a.box('alloy',(u,row-.019+h*.088,-.433),(.137,.014,.017))
            if k=='global8000' or (k=='global6500' and d<0):
                a.pad('bezel',(u,row-.019,-.418),(.151,.199,.021),.014)
                a.pad('hull',(u,row-.019,-.406),(.131,.173,.006),.008)
                for j in range(7):
                    a.box('grey' if j else 'blue',(u,row+.048-j*.021,-.401),
                          (.108,.011 if not j else .004,.003))
                a.line('blue',.0023,(u-.052,row-.082,-.399),(u-.021,row-.033,-.399),
                       (u-.001,row-.038,-.399),(u+.053,row+.029,-.399))
            elif k=='global5500':
                for h in (-1,1):
                    a.pin('alloy',u+h*.045,row-.063,-.426,.003,.006)
    if s.deck in ('GVII','GVIII'):
        # Four portrait controller surrounds and the central communications
        # unit hang below the glare shield on the GVII / GVIII panels.
        for d in (-1,1):
            x=d*(W-.073)
            for j in range(2):
                a.pin('bezel',x+.036*(2*j-1),row-.118,-.584,.014,.024)
                a.pin('grey',x+.036*(2*j-1),row-.118,-.561,.009,.009)
            x=d*.174
            a.pad('bezel',(x,row-.207,-.509),(.049,.083,.044),.011)
            a.pin('grey',x,row-.214,-.489,.016,.009)
            a.pin('red',x,row-.214,-.479,.011,.008)
            if k in ('g600','g700','g800'):
                a.pad('charcoal',(d*.291,row-.183,-.566),(.103,.031,.044),.008)
                for j in range(3):
                    a.box('grey',(d*.291+(j-1)*.027,row-.182,-.538),(.019,.016,.013))
            if k=='g700':
                # Soft protective covers at the visor rail in the Qatar cabin.
                a.pad('red',(d*.523,o.deck_height-.154,-.622),(.248,.057,.095),.024,1,.011)
                for h in (-1,1):
                    a.box('charcoal',(d*.523+h*.089,o.deck_height-.155,-.621),(.014,.059,.099))
        if k=='g500':
            a.pad('bay',(0,row-.161,-.542),(.218,.031,.04),.012)
            for j in range(5):
                a.box('bezel',((j-2)*.039,row-.161,-.518),(.029,.019,.01))
                a.box('fog',((j-2)*.039,row-.157,-.512),(.014,.005,.003))
        if k=='g800':
            for d in (-1,1):
                for j in range(3):
                    a.box('alloy',(d*.173,row-.275-j*.023,-.508),(.026,.012,.044))
    if s.deck=='E':
        # Cream return of the eyebrow runs around both sidestick shelves.
        for d in (-1,1):
            a.pad('sand',(d*.499,row-.31,-.528),(.506,.034,.081),.015,1)
            a.pad('sand',(d*.824,.731,-.244),(.228,.024,.448),.047,1)
            a.pad('ink',(d*.712,.744,-.375),(.067,.009,.128),.024,1)
            a.pin('alloy',d*.712,.746,-.389,.025,.011,1)
            a.pin('ink',d*.712,.756,-.389,.019,.005,1)
        if k=='praetor500e':
            # Translucent sunshade depicted by the frame alone.
            x=-.486
            t=o.deck_height-.226
            a.pin('alloy',x-.06,t+.072,-.558,.013,.12,0)
            a.box('charcoal',(x,t+.117,-.558),(.026,.071,.026))
            loop=[(x+u,t+v,-.558) for u,v in arc(.193,.137,.017,3)]
            for i,p in enumerate(loop):
                a.rod('olive',p,loop[i-1],.005,6)
    if s.deck in ('P','CJ','CJ4','LAT','LON','XLS'):
        # The very light Citations have switch rows across the lower panel;
        # the larger Garmins have a separate display on each outboard wing.
        for d in (-1,1):
            if s.deck in ('LAT','LON'):
                x=d*(W-.108)
                a.pad('charcoal',(x,row-.252,-.564),(.183,.151,.042),.019)
                for h in (-1,1):
                    a.pin('alloy',x+.056*h,row-.322,-.553,.011,.027)
                if k=='citationlong':
                    for j in range(2):
                        a.pin('bezel',x,row+.182,-.465,.027,.022)
                        a.pin('grey',x,row+.182,-.446,.017,.012)
                        x+=d*.058
            else:
                x=d*(W-.18)
                if s.deck=='P':
                    x=d*.347
                    yy=row-.206
                elif s.deck=='XLS':
                    x=d*.342
                    yy=row-.234
                else:
                    x=d*.357
                    yy=row-.294
                # M2 sidewalls carry a taller breaker strip left of the yoke.
                if k=='citationm2' and d<0:
                    a.pad('bay',(-.59,.638,-.467),(.09,.244,.04),.016)
                    for j in range(6):
                        for h in (-1,1):
                            a.pin('bezel',-.59+.018*h,.556+.033*j,-.442,.011,.014)
                if k=='citationcj3':
                    for i in range(2):
                        a.pin('grey',x+.047*i,row+.185,-.465,.016,.029)
                if s.deck=='P' or k in ('citationcj4','citationxls'):
                    n=5 if k=='phenom100ex' else 7 if k=='phenom300ev' else 6
                    a.pad('charcoal',(x,yy,-.553),(.189,.046,.043),.009)
                    for i in range(n):
                        u=x+(i-(n-1)*.5)*.17/n
                        a.box('bezel',(u,yy,-.527),(.019,.026,.013))
                        a.box('ivory',(u,yy+.007,-.519),(.013,.005,.003))
    if s.deck in ('DA','DAX'):
        # Individual protected controls sit beside the lower MFD. Put a
        # bezel and a pair of slotted contacts underneath each engine guard.
        for j in range(s.engines):
            x=.259+.042*j
            a.box('charcoal',(x,row-.288,-.565),(.038,.039,.04))
            for v in (-1,1):
                a.box('alloy',(x+.008*v,row-.291,-.541),(.007,.019,.009))
        if k in ('f8x','f6x'):
            # Dual outboard displays on the 6X. 469 has a dark right tablet.
            for d in (-1,1):
                u=d*(W-.022)
                a.pad('bay',(u,row,-.572),(.131,.143,.068),.017)
                if k=='f6x':
                    o.display(a,'touch',u,row,-.519,.155,.235)
                else:
                    a.pad('bezel',(u,row,-.53),(.153,.226,.042),.013)
                    a.pad('ink',(u,row,-.508),(.133,.205,.007),.008)
                    if d<0:
                        a.box('blue',(u,row,-.502),(.125,.184,.006))
                        for j in range(4):
                            a.box('hull',(u,row+.078-.022*j,-.497),(.093,.006,.005))


def _exec_radio_bay(o,a):
    """Family-specific plinths, grips and avionics mounting hardware."""
    k=o.id
    s=o.s
    for d in (-1,1):
        if s.deck in ('BD','BD7'):
            # Raised hand rests on the Vision pedestal.
            u=d*.12
            a.pad('charcoal',(u,.531,.219),(.087,.042,.073),.026,1,.013)
            for i in range(4):
                a.box('bay',(u,.553,.2+i*.012),(.065,.004,.006))
        if s.deck in ('GVII','GVIII'):
            x=d*.071
            a.pad('charcoal',(x,.484,-.403),(.121,.013,.161),.015,1)
            a.pad('ink',(x,.493,-.403),(.104,.009,.143),.009,1)
            for i in range(3):
                for j in range(4):
                    u=x+(i-1)*.031
                    z=-.451+j*.032
                    a.box('bay',(u,.499,z),(.025,.006,.026))
                    a.box('blue' if k=='g700' else 'grey',(u,.503,z-.005),(.016,.003,.006))
            if k in ('g500','g600','g700'):
                a.pin('charcoal',d*.157,.458,-.391,.014,.049,1)
                a.pin('grey',d*.157,.502,-.391,.011,.01,1)
        if s.deck in ('CL','XLS'):
            x=d*.12
            a.pad('grey',(x,.469,-.297),(.088,.031,.06),.013,1)
            for j in (-1,1):
                a.pin('rubber',x+.021*j,.483,-.297,.014,.019,1)
                a.box('ivory',(x+.021*j,.503,-.29),(.004,.003,.009))
        if k in ('global8000','citationlong','praetor600e'):
            # Covered recess in the aft pedestal, with hinged latch.
            a.pad('rubber',(d*.14,.392,.471),(.056,.078,.018),.009)
            a.box('alloy',(d*.14,.408,.485),(.038,.024,.013))
    if k in ('global5500','g500','citationm2'):
        # Stowed headset on the rear shelf beside the left seat.
        x=-o.half+.179
        a.pad('bay',(x,.647,.795),(.269,.063,.294),.023,1)
        a.box('charcoal',(x,.349,.795),(.234,.587,.211))
        for d in (-1,1):
            a.pin('dark',x+.081*d-.031,.746,.782,.066,.062,0)
            a.pin('rubber',x+.081*d-.04,.746,.782,.049,.08,0)
        for j in range(16):
            t=j*pi/16
            f=(j+1)*pi/16
            a.rod('charcoal',(x+.101*cos(t),.746+.154*sin(t),.782),
                  (x+.101*cos(f),.746+.154*sin(f),.782),.011,8)
        a.line('rubber',.005,(x+.096,.757,.791),(x+.152,.704,.744),
               (x+.112,.69,.684),(x+.128,.642,.614),(x+.129,.441,.653))


if __name__=='__main__':
    import sys
    out=ROOT/'models/interiors'
    out.mkdir(exist_ok=True)
    for key in sys.argv[1:] or SPECS:
        data=Interior(key).build()
        from thrust_executive import fit as fit_thrust
        fit_thrust(key, data)
        from deck553 import finish as finish553
        finish553(key, data)
        if key=='citationxls':
            from deck549 import finish
            finish(key,data)
        (out/(key+'.json')).write_bytes(json.dumps(data,ensure_ascii=False,separators=(',',':')).encode())
        print(key,len(data['meshes']),'meshes')
