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


SPECS = {
    'g400': Layout('Symmetry', 'GVII', True,2, 2.31,1.88, 5.18,4,(.704,.51),'pair','sand','walnut',.68,.36,.12),
    'g500': Layout('Symmetry', 'GVII', True,2, 2.31,1.88, 5.74,5,(.704,.51),'sofa','camel','honey',.68,.36,.12),
    'g600': Layout('Symmetry', 'GVII', True,2, 2.31,1.88, 6.43,6,(.704,.51),'club','bone','ebony',.68,.36,.12),
    'g700': Layout('Symmetry', 'GVIII', True,2, 2.49,1.91, 7.20,6,(.718,.52),'dining','silk','walnut',.71,.39,.17),
    'g800': Layout('Symmetry', 'GVIII', True,2, 2.49,1.91, 6.84,6,(.718,.52),'sofa','sand','espresso',.71,.39,.17),
    'cl3500': Layout('Pro Line 21 Advanced', 'CL', False,2, 2.19,1.83, 5.18,6,(.35,.42),'club','bone','espresso',.63,.30,.21),
    'cl650': Layout('Vision', 'CL', False,2, 2.41,1.83, 5.85,7,(.37,.435),'sofa','camel','honey',.61,.32,.28),
    'global5500': Layout('Vision', 'BD', False,2, 2.41,1.88, 6.29,7,(.39,.465),'sofa','silk','ebony',.69,.38,.25),
    'global6500': Layout('Vision', 'BD', False,2, 2.41,1.88, 6.94,8,(.39,.465),'dining','bone','walnut',.69,.38,.25),
    'global7500': Layout('Vision', 'BD7', True,2, 2.44,1.88, 7.22,8,(.463,.519),'media','sand','espresso',.72,.42,.10),
    'global8000': Layout('Vision', 'BD7', True,2, 2.44,1.88, 7.49,8,(.463,.519),'dining','silk','ebony',.72,.42,.10),
    'f2000lxs': Layout('EASy', 'DA', False,2, 2.34,1.88, 5.71,7,(.35,.43),'club','sand','honey',.61,.34,.30),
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
    'citationlong': Layout('G5000', 'LON', False,2, 1.96,1.83, 5.65,8,(.34,.43),'club','ash','walnut',.65,.386,.22)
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
        self.rig.append(dict(id=name,channel=ch,pv=pv,ax=ax,angle=angle,slide=slide))
        self.save(kit,name,name)

    def build(self):
        self.flightdeck()
        self.saloon()
        return dict(format=2,id=self.id,units='m',suite=self.s.suite,deck=self.s.deck,
                    stick=self.s.stick,engines=self.s.engines,views=self.views,
                    width=self.s.width,height=self.s.height,seats=len(self.chairs),
                    displays=self.displays,rig=self.rig,meshes=self.meshes)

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
            for j,(a0,b0) in enumerate(zip(coords,roof)):
                if sign==1 or j:
                    a.rod('charcoal',a0,b0,[.021,.044,.031,.065][j],16)
                    if j:a.rod('shell',np.add(a0,(0,0,.019)),np.add(b0,(0,0,.019)),.035,16)
            for j in range(3):
                a.rod('charcoal',coords[j],coords[j+1],.036,14)
                a.rod('charcoal',roof[j],roof[j+1],.041,14)
                lower=coords
                if s.stick:
                    lower=coords[:2]+[(sign*(w-.042),base-.039,-.45),coords[-1]]
                for pts,y,mat in [(lower,.002,'bay'),(roof,h+.036,'shell')]:
                    a.loft(mat, [[(x,t,z),(x+sign*.036,t,z),(x+sign*.036,y,z),(x,y,z)]
                                 for x,t,z in pts[j:j+2]])
                if s.stick and j==1:
                    for rim in ([coords[1],lower[2],coords[2]], [coords[2],lower[2],coords[3]]):
                        a.loft('charcoal',[[(x,y-d,z) for x,y,z in rim] for d in (0,.023)])
            a.box('shell',(sign*w,.48,.594),(.055,.963,1.08))
            if s.stick:
                a.pad('bay',(sign*(w-.197),.619,-.281),(.178,.23,.335),.042,1)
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
            a.pad('charcoal',(sign*.149,top+.021,-.19),(.295,.079,1.18),.037,1)
            banks=2 if small else 4 if s.deck in ('GVII','GVIII','E') else 5
            glass=s.deck in ('GVII','GVIII')
            for row in range(banks):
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
                a.box('alloy',(sign*(w-.010),.868+n*.012,-.12),(.012,.004,.187))
            self.seat(a,sign*c,.12,min(.432,2*(c-.255)),1,'suede',True)
        self.save(a,'Flight shell')
        self.panel(w,h)
        self.controls(c)
        self.view([0,cap+.151,.303],[0,cap-.254,-.635],83 if small else 85)
        self.view([-c,cap+.138,.123],[-c*(1.18 if s.stick else .92),cap-.305,-.698],86 if s.stick else 81)
        self.view([c,cap+.138,.123],[c*(1.18 if s.stick else .92),cap-.305,-.698],86 if s.stick else 81)
        self.view([0,cap+.065,.398],[0,.562,-.148],55)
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
        if s.deck in ('GVII','GVIII'):
            ww=(2*W-.33)/4
            panes=[(-1.5,'pfd'),(-.5,'nav'),(.5,'eng'),(1.5,'pfd')]
            for side in (-1,1):
                self.display(a,'touch',side*(W-.073),row,-.576,.102,.177)
                self.display(a,'standby',side*W*.385,top-.038,-.407,.081,.066)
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
            if s.deck=='CJ4':width=.35
            height=min(.253,width*(1.13 if s.deck in ('XLS','CL') else .724))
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
                self.display(a,'standby',-.26,row-.232,-.538,.082,.075)
            if s.deck in ('DA','DAX'):
                # Individual engine start/protection controls for twins and trijets.
                for n in range(s.engines):
                    x=.259+.042*n
                    a.pad('bezel',(x,row-.229,-.563),(.04,.072,.04),.007)
                    a.pin('red',x,row-.229,-.541,.014,.008)
        else:
            for sign in (-1,1):
                if s.deck in ('LAT','LON'):
                    self.display(a,'touch',sign*(W-.131),row-.265,-.531,.126,.096)
                if s.deck=='P':
                    a.pad('bay',(sign*.089,row-.267,-.523),(.167,.19,.026),.016)
                    self.display(a,'touch',sign*.089,row-.257,-.502,.128,.092)
                    for x in [-.057,.057]:
                        a.pin('alloy',sign*.089+x,row-.338,-.51,.011,.018)
                    continue
                self.display(a,'keys' if s.deck in ('XLS','CL') else 'touch',
                             sign*.082,row-.268,-.522,.124,.139)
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
        self.save(a,'Flight instruments')

    def controls(self,c):
        s=self.s
        a=Parts()
        # Raised thrust quadrant and split rails, with dedicated flap and
        # speedbrake gates clear of both throttle arcs.
        a.pad('bay',(0,.218,-.054),(.366,.434,1.04),.038,1)
        a.pad('charcoal',(0,.443,-.058),(.36,.024,1.04),.031,1)
        if s.deck in ('DA','DAX','BD','BD7','E'):
            # A low-profile, split keyboard with independent cursor rests.
            for side in (-1,1):
                x=.083*side
                a.pad('bay',(x,.467,.339),(.159,.018,.16),.014,1)
                cols=7 if s.deck in ('DA','DAX') else 9 if s.deck=='E' else 10
                for i in range(6):
                    for j in range(cols):
                        xx=x+.143*((j+.5)/cols-.5)
                        z=.282+i*.021
                        a.box('bezel',(xx,.478,z),(.12/cols,.011,.016))
                        a.box('ivory',(xx,.484,z),(.005,.002,.003))
        else:
            rows,cols={'P':(5,6),'CJ4':(3,8),'LON':(5,10),'LAT':(5,10)}.get(s.deck,(4,9))
            for i in range(rows):
                z=.098+(i+.5)*.336/rows
                a.pad('bay',(0,.46,z),(.323,.013,.304/rows),.009,1)
                for j in range(cols):
                    x=(j-(cols-1)*.5)*.3/cols
                    a.box('bezel',(x,.47,z),(.218/cols,.012,.034))
                    a.box(('ivory','grey','cyan')[i%3],(x,.477,z-.008),(.014,.002,.004))
        count=s.engines
        for i in range(count):
            x=(i-(count-1)*.5)*.048
            a.box('ink',(x,.456,-.174),(.023,.003,.217))
            for j in range(8):
                a.box('fog',(x+.017,.456,-.25+j*.023),(.009,.002,.003))
        lever=Parts()
        for i in range(count):
            x=(i-(count-1)*.5)*.048
            lever.pad('alloy',(x,.519,-.17),(.018,.105,.022),.005)
            lever.pad('bezel',(x,.572,-.17),(.044,.044,.087),.016,0)
            lever.box('ivory',(x,.594,-.16),(.035,.002,.006))
            lever.box('grey',(x,.561,-.123),(.03,.013,.023))
        self.joint(lever,'Throttle','power',(0,.46,-.17),(1,0,0),-.57)
        for sign in [-1,1]:
            x=sign*.127
            a.box('ink',(x,.457,-.113),(.018,.003,.208))
            for j in range(6):
                a.box('ivory',(x+sign*.02,.458,-.195+j*.035),(.015,.002,.004))
            knob=Parts()
            knob.pin('alloy',x,.466,-.124,.008,.075,1)
            knob.pad('ivory' if sign>0 else 'bezel',(x,.544,-.124),(.047,.029,.032),.009)
            self.joint(knob,'Flap' if sign>0 else 'Brake','flaps' if sign>0 else 'spoilers',
                       (x,.461,-.124),(1,0,0),.64)
            for j in range(3):
                a.pin('alloy',sign*(.07+j*.034),.457,-.365,.012,.018,1)
            a.pad('bezel',(sign*.071,.459,-.44),(.108,.014,.092),.007,1)
            for i in range(4):
                for j in range(3):
                    a.box('grey',(sign*(.034+i*.024),.469,-.467+j*.023),(.021,.009,.017))
            if s.deck in ('GVII','GVIII','BD','BD7','DA','DAX','E'):
                # Cursor control devices either side of the radio stack.
                a.pad('charcoal',(sign*.119,.488,.163),(.094,.023,.158),.024,1)
                if s.deck in ('DA','DAX','BD','BD7'):
                    a.pin('ink',sign*.119,.499,.138,.032,.008,1)
                    a.pin('alloy',sign*.119,.507,.138,.023,.009,1)
                    a.pin('grey',sign*.119,.516,.138,.016,.005,1)
                    for side in [-1,1]:
                        a.pad('bezel',(sign*.119+side*.036,.504,.135),(.012,.015,.056),.004,1)
                else:
                    a.pad('grey',(sign*.119,.5,.14),(.066,.009,.078),.016,1)
                a.pad('rubber',(sign*.119,.509,.207),(.074,.037,.066),.029,1,.016)
            x=sign*c
            for j in [-1,1]:
                u=x+j*.071
                a.pad('rubber',(u,.155,-.45),(.099,.158,.077))
                for i in range(5):
                    a.box('alloy',(u,.108+i*.024,-.409),(.084,.007,.015))
            grip=Parts()
            if s.stick:
                x=sign*(self.half-.222)
                a.pad('bezel',(x,.743,-.265),(.112,.022,.137),.036,1)
                grip.pin('charcoal',x,.765,-.265,.023,.095,1)
                grip.pad('bezel',(x,.861,-.265),(.047,.094,.067),.016)
                grip.pin('red',x,.884,-.233,.009,.009)
                grip.pin('grey',x,.865,-.233,.006,.01)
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
                a.loft('charcoal',rings[2:],False)
                grip.pin('charcoal',x,.659,-.371,.019,.118)
                pv=(x,.659,-.239)
                grip.pad('charcoal',pv,(.123,.073,.069),.018)
                grip.pad('alloy',(x,.663,-.202),(.069,.038,.008),.008)
                grip.pad('bezel',(x,.663,-.196),(.059,.029,.007),.007)
                for j in (-1,1):
                    u=x+j*.126
                    grip.line('bezel',.017,(x,.648,-.24),(x+j*.087,.624,-.24),
                              (u,.649,-.234),(u,.739,-.228))
                    grip.pad('bezel',(u,.696,-.232),(.039,.108,.047),.015)
                    grip.pad('alloy',(u,.737,-.212),(.025,.021,.009),.004)
                    grip.pin('red',u,.756,-.232,.008,.005,1)
            self.joint(grip,'Captain' if sign<0 else 'First officer','ailerons',pv,(0,0,1),
                       -.24 if s.stick else -.65)
            self.rig[-1]['pitch'] = .181 if s.stick else 0
            if not s.stick:
                self.rig[-1]['slide'] = [0,0,.041]
        self.save(a,'Pedestal')


    def seat(self,a,x,z,width,d,mat,pilot=False):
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
        a.pad(mat,(x,H+.341,back-d*.081),(p*.673,.485,.068),.041,2,.029)
        for j in [-1,1]:
            u=x+j*(p*.39)
            a.pad(mat,(u,H+.316,back-d*.067),(.087,.485,.122),.039,2,.028)
            a.rod('edge',(x+j*p*.312,H+.157,back-d*.119),(x+j*p*.312,H+.536,back-d*.119),.003)
            arm=x+j*(p*.5+.027)
            a.pad(trim,(arm,H+.088,z+.045*d),(.062,.301,.39),.034,0,.015)
            a.pad(mat,(arm,H+.237,z+.019*d),(.076,.069,.445),.022,1,.017)
            a.pin('alloy',arm,H+.098,z-.151*d,.012,d*-.011)
            a.pin('chrome',x+j*p*.214,H+.624,back,.013,.136,1)
            if pilot:
                a.line('rubber',.014,(x+j*p*.32,H+.664,back-.081),(x+j*p*.29,H+.286,back-.142),(x+j*p*.40,H+.018,z-.05))
        a.pad(mat,(x,H+.729,back-d*.047),(p*.81,.207,.159),.058,2,.049)
        a.pad('charcoal' if pilot else mat,(x,H+.72,back-d*.117),(p*.62,.133,.054),.041,2,.019)
        if not pilot:
            a.pad('champagne',(x,H+.518,back+d*.083),(p*.476,.019,.013),.006)
            a.pad('edge',(x,H+.274,back+d*.078),(p*.69,.235,.024),.026)
            for j in [-1,1]:
                a.line('edge',.012,(x+j*p*.47,H-.003,z+d*.062),(x+j*.034,H+.032,z-d*.079))
            a.pad('chrome',(x,H+.042,z-d*.079),(.081,.015,.049),.005,1)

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
        self.table_z=z0+(1.242 if small else 1.409)
        ww,wh=s.pane
        y=H*.561+.065
        radius=min(wh,ww)*(.48 if s.deck.startswith('GV') else .321)
        spacing=s.length/s.windows
        windows=[z0+(j+.5)*spacing for j in range(s.windows)]
        def strip(ys,mat,span):
            a.loft(mat, [[(sign*(side(level)+offset),level,span(level)[end])
                          for offset,end in [(0,0),(.021,0),(.021,1),(0,1)]]
                         for level in ys])
        for sign in [-1,1]:
            # Cut the lining at the reveal, then loft the curved seal back to
            # the aircraft skin. No opaque discs behind the openings.
            y0,y1=y-wh/2,y+wh/2
            strip(np.linspace(0,.684,15),'edge',lambda _: (z0,z1))
            strip(np.linspace(.684,y0,5),'shell',lambda _: (z0,z1))
            strip(np.linspace(y1,H,17),'shell',lambda _: (z0,z1))
            def edge(level):
                dy=max(0,abs(level-y)-(wh*.5-radius))
                return ww*.5-radius+max(0,radius*radius-dy*dy)**.5
            levels=sorted([y0+radius*(1-sin(t)) for t in np.linspace(0,pi/2,11)]+
                          [y1-radius*(1-sin(t)) for t in np.linspace(0,pi/2,11)])
            for i in range(len(windows)+1):
                strip(levels,'shell',lambda h:(windows[i-1]+edge(h) if i else z0,
                                               windows[i]-edge(h) if i<len(windows) else z1))
            a.pad(s.veneer,(sign*(w-.093),.415,mid),(.127,.518,s.length),.041,0,.014)
            a.pad(s.veneer,(sign*(w-.099),.684,mid),(.163,.04,s.length),.024,1)
            a.box('champagne',(sign*(w-.183),.672,mid),(.006,.011,s.length))
            for z,dy,color in [(w*.62,H-.056,'cream'),(w*.48,H-.024,'edge'),(.121,.002,'edge')]:
                a.box(color,(sign*z,dy,mid),(.026,.004,s.length-.018))
            a.pad('bone',(sign*(w*.59),H-.043,mid),(.181,.082,s.length),.038,2,.024)
            for z in windows:
                # Return the trim onto both sides to make it visible looking
                # through a near window along either side of the cabin.
                def rim(dx,r):
                    return [(sign*(side(y+dy)-dx),y+dy,z+dz)
                            for dy,dz in arc(wh+2*r,ww+2*r,radius+r,10)]
                for mat,profile in [
                    ('bone',[(0,.043),(.022,.038),(.031,.026),(.031,.01),(.023,.002)]),
                    ('chrome',[(.023,.002),(.018,-.009),(.009,-.013)]),
                    ('edge',[(.009,-.013),(-.024,-.018),(-.024,.002),(0,.043)])]:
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
        for i,z in enumerate([z0,z1]):
            d=(-1,1)[i]
            a.loft(s.veneer, [[(sign*side(y),y,z+d*t) for sign,t in
                               [(-1,0),(1,0),(1,.046),(-1,.046)]]
                              for y in np.linspace(0,H,33)])
            for j in (-1,1):
                a.pad(s.veneer,(j*.154,H*.467,z-d*.036),(.303,H*.929,.073),.051)
                a.pin('champagne',j*.042,H*.468,z-d*.072,.019,-d*.024)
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
                a.pad('ash' if j else 'camel',(w-.415,.601,z),(.149,.312,.321),.073,0,.058)
            if s.aft=='sofa':
                for j in (-1,1):
                    self.seat(a,-place,aft+j*.759,depth,j,s.leather)
            else:
                a.pad(s.veneer,(-w+.371,.343,aft),(.347,.684,length),.058,1)
                a.pad('bezel',(-w+.247,1.084,aft),(.045,.691,1.183),.025,0)
                a.box('blue',(-w+.272,1.084,aft),(.009,.644,1.138))
        self.save(a,'Club cabin')
        self.view([0,H*.797,z0+.173],[0,H*.507,z0+3.33],72)
        self.view([0,H*.797,z1-.157],[0,H*.515,z1-3.17],72)
        self.view([.102,min(H*.797,1.28),self.table_z+.273],
                  [x+.09,.769,self.table_z],79 if small else 61)
        if s.aft!='wall':
            self.view([0,H*.754,self.table_z+1.28],[.16,H*.431,z1-.45],75)


if __name__=='__main__':
    import sys
    out=ROOT/'models/interiors'
    out.mkdir(exist_ok=True)
    for key in sys.argv[1:] or SPECS:
        data=Interior(key).build()
        (out/(key+'.json')).write_bytes(json.dumps(data,ensure_ascii=False,separators=(',',':')).encode())
        print(key,len(data['meshes']),'meshes')
