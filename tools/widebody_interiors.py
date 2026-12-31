"""Wide-body flight decks and representative twin-aisle cabin sections, in metres.

python tools/widebody_interiors.py [a332 ...]
See models/blender/widebody-interiors.md for the illustrated configurations.
"""
from importlib import import_module
from math import cos, sin, pi, radians
from typing import NamedTuple
import json
import sys

from airliner_interiors import Airliner, Section as C, Parts, PALETTE, ROOT, arc


# Profile at a seating bay. The crown and centre rack are separate sections:
# a flat soffit with two doors, a suspended bucket or a curved valance.
class Bay(NamedTuple):
    wall: tuple   # depth, lip height, inset, wash light, bay pitch
    aisle: float
    soffit: float
    span: float   # half-width of centre rack
    drop: float
    style: str
    pivot: bool = False


BAYS = {
    '330': Bay((.79,.311,.061,'cream',1.39),.488,1.705,.828,.384,'shelf'),
    'neo': Bay((.894,.341,.107,'lavender',1.51),.49,1.745,.887,.423,'arc'),
    '340': Bay((.772,.319,.069,'warm',1.356),.484,1.701,.844,.401,'shelf'),
    '346': Bay((.803,.332,.082,'cream',1.414),.484,1.713,.856,.419,'shelf'),
    'xwb': Bay((1.044,.355,.129,'glow',1.57),.486,1.763,.745,.462,'arc',True),
    'super': Bay((1.055,.367,.139,'warm',1.559),.508,1.777,.999,.453,'arc',True),
    'jumbo': Bay((.941,.333,.058,'cream',1.386),.472,1.712,.885,.39,'shelf'),
    'inter': Bay((1.009,.36,.103,'glow',1.52),.472,1.739,.909,.436,'scoop',True),
    '76': Bay((.736,.315,.065,'warm',1.297),.48,1.683,.612,.371,'shelf'),
    '763': Bay((.776,.328,.079,'cream',1.345),.487,1.702,.63,.393,'scoop'),
    '764': Bay((.829,.336,.092,'glow',1.369),.488,1.708,.69,.41,'scoop',True),
    '772': Bay((.928,.331,.089,'warm',1.44),.47,1.728,.843,.416,'scoop',True),
    '773': Bay((.997,.34,.108,'cream',1.45),.492,1.737,.758,.431,'scoop',True),
    'xwing': Bay((1.052,.375,.127,'lavender',1.584),.48,1.763,.928,.47,'scoop',True),
    'dream': Bay((.991,.355,.138,'glow',1.537),.46,1.728,.711,.438,'scoop',True),
    'domestic': Bay((.744,.281,.071,'cream',1.24),.498,1.717,.861,.315,'shelf'),
    'orient': Bay((.766,.316,.081,'warm',1.28),.482,1.705,.981,.346,'video'),
    'ten': Bay((.771,.305,.056,'warm',1.253),.478,1.694,.935,.36,'video'),
    'eleven': Bay((.927,.322,.073,'cream',1.371),.481,1.71,.683,.401,'shelf'),
}
PALETTE.update(turquoise=(.012,.288,.277), petrol=(.013,.122,.143),
               electro=(.009,.043,.181), oxblood=(.313,.022,.076), straw=(.67,.52,.345),
               mapsea=(.018,.064,.144), coast=(.035,.204,.217), flax=(.402,.336,.279),
               guava=(.96,.316,.048), lilac=(.786,.684,1.), ocean=(.031,.119,.249))
FIT = {
    'a332': C('242',5.26,2.27,8,31,(.24,.347,.533),'330','wing','petrol','turquoise',True),
    'a333': C('242',5.26,2.27,9,31,(.24,.347,.533),'330','rib','slate','ash',True),
    'a338': C('242',5.26,2.29,8,32,(.246,.351,.533),'neo','quilt','navyseat','atlantic',True),
    'a339': C('242',5.26,2.29,9,31,(.246,.351,.533),'neo','wing','coal','lime',True),
    'a342': C('242',5.26,2.26,7,32,(.24,.343,.533),'340','rib','navyseat','ochre',True),
    'a345': C('242',5.26,2.27,8,33,(.24,.347,.533),'346','quilt','petrol','fog',True),
    'a343': C('242',5.26,2.26,9,31,(.24,.343,.533),'340','cloth','sea','atlantic',True),
    'a346': C('242',5.26,2.27,10,31,(.24,.347,.533),'346','cloth','slate','fog',True),
    'a359': C('333',5.61,2.36,9,32,(.285,.38,.635),'xwb','wing','slate','flax',True),
    'a35k': C('333',5.61,2.36,10,32,(.285,.38,.635),'xwb','rib','petrol','turquoise',True),
    'a380': C('343',6.50,2.41,11,32,(.264,.38,.635),'super','leather','flax','straw',True),
    'b744': C('343',6.10,2.31,9,31,(.252,.354,.508),'jumbo','cloth','atlantic','sea',True),
    'b748': C('343',6.10,2.34,10,31,(.259,.362,.508),'inter','wing','slate','ash',True),
    'b762': C('232',4.72,2.19,7,32,(.245,.353,.508),'76','cloth','slate','oxblood'),
    'b763': C('232',4.72,2.20,8,31,(.245,.353,.508),'763','rib','ocean','navyseat',True),
    'b764': C('232',4.72,2.21,9,31,(.267,.367,.508),'764','wing','atlantic','ocean',True),
    'b772er': C('343',5.87,2.32,8,32,(.267,.367,.508),'772','cloth','navyseat','ash',True),
    'b77l': C('333',5.87,2.32,7,33,(.267,.367,.508),'772','quilt','slate','ochre',True),
    'b77w': C('343',5.87,2.32,10,31,(.267,.367,.508),'773','rib','sea','fog',True),
    'b772': C('343',5.87,2.32,8,31,(.267,.367,.508),'772','quilt','navyseat','slate',True),
    'b773': C('333',5.87,2.32,10,32,(.267,.367,.508),'773','cloth','petrol','skytrim',True),
    'b779': C('343',5.96,2.38,11,31,(.294,.401,.559),'xwing','wing','ocean','pearl',True),
    'b788': C('333',5.49,2.31,8,32,(.272,.467,.61),'dream','cloth','flax','straw',True),
    'b789': C('333',5.49,2.31,9,31,(.272,.467,.61),'dream','leather','atlantic','turquoise',True),
    'b78x': C('333',5.49,2.31,10,32,(.272,.467,.61),'dream','wing','slate','ocean',True),
    'dc1010': C('242',5.69,2.23,8,34,(.233,.316,.512),'domestic','cloth','ochre','oxblood'),
    'dc1040': C('252',5.69,2.23,9,32,(.256,.347,.51),'orient','cloth','navyseat','slate'),
    'dc10': C('252',5.69,2.23,8,32,(.253,.347,.508),'ten','leather','slate','oxblood'),
    'md11': C('333',5.69,2.26,9,31,(.263,.353,.508),'eleven','cloth','azure','skytrim',True),
}
# Monitor opening, edge trim, surround and seat-back equipment of the sample row.
TRIM = {
    'a332':(.217,'turquoise','fog','remote'), 'a333':(.223,'ochre','ash','socket'),
    'a338':(.293,'skytrim','liner','touch'), 'a339':(.273,'lime','pearl','touch'),
    'a342':(.198,'sea','ash','remote'), 'a345':(.194,'ochre','pearl','keypad'),
    'a343':(.198,'ochre','ash','remote'), 'a346':(.194,'sea','pearl','keypad'),
    'a359':(.289,'guava','coal','remote'), 'a35k':(.275,'turquoise','bezel','slot'),
    'a380':(.241,'straw','espresso','keypad'), 'b744':(.185,'ochre','pearl','remote'),
    'b748':(.244,'ochre','charcoal','socket'), 'b762':(0,'oxblood','pearl','cloth'),
    'b763':(.216,'cherry','edge','keypad'), 'b764':(.279,'skytrim','coal','slot'),
    'b772er':(.21,'navyseat','pearl','remote'), 'b77l':(.239,'slate','ash','touch'), 'b77w':(.217,'sea','fog','touch'),
    'b772':(.26,'cherry','navyseat','touch'), 'b773':(.206,'petrol','pearl','remote'),
    'b779':(.302,'glow','liner','slot'), 'b788':(.235,'straw','liner','keypad'),
    'b789':(.251,'turquoise','pearl','touch'), 'b78x':(.292,'skytrim','coal','remote'),
    'dc1010':(0,'cherry','bone','cloth'), 'dc1040':(0,'slate','ash','cloth'),
    'dc10':(0,'cherry','bone','cloth'), 'md11':(.184,'azure','ash','keypad'),
}
DECKS = {'wbairbus':'a332 a333 a338 a339 a342 a343 a345 a346', 'wbmodern':'a359 a35k a380 b788 b789 b78x',
         'wbboeing':'b744 b748 b772 b773 b772er b77l b77w b779', 'wblegacy':'b762 b763 b764 dc10 dc1010 dc1040 md11'}


def close_recesses(kit):
    """Retriangulate the curved bin ends and crown without bridging the void.

    Kit lofts use a triangle fan. Reconstruct the boundary of each planar
    Z cap from its free edges and clip ears only on concave boundaries.
    Work on the result, so the shared single-aisle builder is unaffected.
    """
    if 'liner' not in kit.groups:
        return
    vertices,faces=kit.groups['liner']
    groups={}
    for i,(a,b,c) in enumerate(faces):
        z=vertices[a][2]
        if z==vertices[b][2]==vertices[c][2]:
            # Each loft end is a fan around its first vertex.
            groups.setdefault(a,[]).append(i)

    def turn(i,j,k):
        x,y,_=vertices[i]
        u,v,_=vertices[j]
        r,t,_=vertices[k]
        return (u-x)*(t-y)-(v-y)*(r-x)

    for start,idx in groups.items():
        if len(idx)<3:
            continue
        edges={faces[i][1]:faces[i][2] for i in idx}
        first=set(edges)-set(edges.values())
        if len(first)!=1:
            continue
        loop=[start,first.pop()]
        for _ in idx:
            loop.append(edges[loop[-1]])
        sense=1 if sum(turn(*faces[i]) for i in idx)>0 else -1
        if all(sense*turn(*faces[i])>1.e-10 for i in idx):
            continue
        for out in idx[:-1]:
            for j,c in enumerate(loop):
                b,a=loop[j-1],loop[j-2]
                if sense*turn(a,b,c)<=1.e-10:
                    continue
                if any(p not in (a,b,c) and
                       min(sense*turn(i,l,p) for i,l in ((a,b),(b,c),(c,a)))>=-1.e-10
                       for p in loop):
                    continue
                faces[out]=(a,b,c)
                loop.pop(j-1)
                break
            else:
                raise ValueError('Could not triangulate widebody liner cap')
        faces[idx[-1]]=tuple(loop)


class Widebody(Airliner):
    def __init__(self,k):
        s=FIT[k]
        bay=self.profile=BAYS[s.bin]
        super().__init__(k,s,bay.wall)
        left,centre,right=map(int,s.layout)
        self.aisle=bay.aisle
        self.bottom=bay.soffit
        self.pivot=bay.pivot
        self.step=(s.width-.165-2*self.aisle)/(left+centre+right)
        self.axis=-self.w+.0825+left*self.step+self.aisle/2
        self.aisles=(self.axis,self.w-.0825-right*self.step-self.aisle/2)
        self.dimmable=s.bin=='dream'
        if self.dimmable:self.wy=1.084
        if s.bin=='xwing':self.lamp='lilac'

    def save(self,kit,name,motion=None):
        if name in ('Hand baggage','Overhead lining 1','Overhead lining -1',
                    'Left bins','Right bins','Crown','Centre bins'):
            close_recesses(kit)
        super().save(kit,name,motion)

    def seat_blocks(self):
        a,b,c=map(int,self.s.layout)
        l,r=self.aisles
        return [(-1,a,l-self.aisle/2),(1,b,l+self.aisle/2),(1,c,r+self.aisle/2)]

    def douglas_armrest(self,a,x):
        # Recessed pneumatic audio fittings. Period finishes, not an
        # airline-specific equipment manifest. All offsets are row-local.
        pw=self.id=='dc1040'
        trim='navyseat' if pw else 'oxblood'
        a.pad(trim,(x,.662,-.076),(.047,.019,.218),.019,1,.007)
        a.pad('alloy',(x,.656,-.245),(.042,.006,.104),.013,1)
        for side in (-1,1):
            a.pin('ink',x+side*.008,.658,-.278,.005,.003,1)
        if pw:
            for z in (-.253,-.218):
                a.pad('bezel',(x,.662,z),(.028,.007,.021),.004,1)
                a.box('ivory',(x,.666,z),(.004,.002,.013))
        else:
            a.pin('bezel',x,.659,-.231,.014,.006,1)
            a.box('bone',(x,.666,-.237),(.003,.002,.011))

    def repeat(self,kit,name,offsets):
        if name=='Sidewall' and not self.dimmable:
            # The shared sidewall kit has static dummy handles at both
            # windows. Keep them only where no working blind is installed.
            kit.groups.pop('bone')
            for side in (-1,1):
                tab=Parts()
                tab.pad('bone',(side*(self.w+.017),self.wy+self.s.window[1]*.5-.004,0),
                        (.027,.023,.072),.007,0)
                stations=[z for z in offsets if side<0 or abs(z-self.shadeZ)>.001]
                super().repeat(tab,'Sidewall fixed pull '+str(side),stations)
        super().repeat(kit,name,offsets)

    def shade(self,ww,hh):
        if not self.dimmable:
            # Stow the blade with its pull still below the top of the
            # opening. Min X of the moving lip is 4 mm clear of the return.
            z=self.shadeZ
            bottom=self.wy+hh*.5-.076
            x=self.w+.067
            y=bottom+.5*(hh+.058)
            b=Parts()
            b.pad('liner',(x,y,z),(.015,hh+.058,ww+.077),.018,0)
            b.pad('ash',(x-.009,bottom+.044,z),(.009,.047,.133),.013,0)
            b.pad('pearl',(x-.015,bottom+.044,z),(.007,.034,.123),.011,0)
            b.pad('charcoal',(x-.019,bottom+.044,z),(.002,.009,.086),.004,0)
            self.joint(b,'Sun blind','blind',(x,y,z),(1,0,0),0,[0,.061-hh,0])
            return
        # Keep the opening clear. The rocker and glass have distinct pivots.
        a=Parts()
        x,y,z=self.w,self.wy-hh*.5-.054,self.shadeZ
        a.pad('electro',(x+.055,self.wy,z),(.004,hh+.055,ww+.06),.04,0)
        a.pin('bezel',x,y,z,.031,-.009,0)
        for i in range(5):
            a.pin('skytrim',x,y-.015+i*.0075,z-.04,.002,-.005,0)
        self.save(a,'Tint glass')
        b=Parts()
        b.pad('pearl',(x-.016,y,z),(.005,.047,.032),.014,0)
        b.box('navyseat',(x-.019,y-.01,z),(.002,.003,.016))
        b.box('cream',(x-.019,y+.01,z),(.002,.003,.016))
        self.joint(b,'Tint rocker','blind',(x-.016,y,z),(0,0,1),.13)

    def tray_fittings(self,b,x,tw):
        k=self.id
        if k=='a333':
            # Stowed, hinged cup rest in the LH sample. It follows the tray.
            cx=x+tw*.243
            b.pad('liner',(cx,.794,.161),(.125,.14,.016),.013)
            for i in range(22):
                u,v=i*pi/11,(i+1)*pi/11
                b.rod('ash',(cx+.047*cos(u),.805+.047*sin(u),.171),
                      (cx+.047*cos(v),.805+.047*sin(v),.171),.005,6)
            b.rod('alloy',(cx-.051,.735,.17),(cx+.051,.735,.17),.007)

            for d in (-1,1):
                b.box('alloy',(x+d*tw*.352,.776,.159),(.023,.017,.009))
                b.pin('ink',x+d*tw*.352,.776,.164,.003,.002)
            b.box('ash',(x,.776,.155),(tw-.025,.003,.003))
        elif k in ('a342','a343'):
            # Long, arched bezel surrounding the folding LH cup ring.
            b.pad('edge',(x,.796,.159),(.137,.164,.009),.056)
            b.pad('liner',(x,.796,.165),(.127,.155,.008),.053)
            b.pin('ash',x,.812,.169,.048,.003)
            b.pin('pearl',x,.813,.172,.042,.003)
            for j in range(20):
                u,v=j*pi/10,(j+1)*pi/10
                b.rod('bone',(x+.051*cos(u),.802+.051*sin(u),.179),
                      (x+.051*cos(v),.802+.051*sin(v),.179),.006,6)
            b.pin('alloy',x-.058,.731,.173,.008,.116,0)
        elif k in ('a338','a339','b789','b773','b77w','b78x'):
            # A fixed release on the stowed face travels with its leaf.
            if k=='b789':
                b.loft('ink',[[(x+u,v,z) for u,v in
                        ((-.075,.883),(.075,.883),(.048,.816),(-.048,.816))]
                        for z in (.155,.163)])
                b.pad('edge',(x,.861,.164),(.059,.017,.009),.006)
                b.box('chrome',(x,.846,.168),(.022,.017,.011))
            elif k=='a338':
                b.pad('edge',(x,.866,.154),(.129,.044,.009),.018)
                for d in (-1,1):
                    u=x+d*tw*.32
                    b.pad('ash',(u,.801,.158),(.052,.061,.006),.006)
                    b.box('bone',(u,.801,.162),(.046,.055,.003))
                    b.pin('bezel',u-.008,.818,.164,.006,.002)
                    b.box('charcoal',(u,.799,.165),(.011,.017,.002))
                    b.box('honey',(u,.789,.166),(.018,.006,.002))
            elif k=='a339':
                b.pad('charcoal',(x,.864,.161),(tw-.009,.056,.035),.012)
                b.pad('ash',(x,.811,.159),(.098,.04,.011),.008)
                b.box('bezel',(x,.82,.164),(.078,.017,.006))
                b.box('alloy',(x,.812,.167),(.061,.015,.007))
            elif k in ('b773','b77w'):
                b.box('ash',(x,.871,.157),(.117,.026,.006))
                b.box('chrome',(x,.864,.164),(.052,.021,.011))
            else:
                b.pad('edge',(x,.859,.159),(.146,.045,.012),.018)
                b.pad('charcoal',(x,.858,.165),(.112,.022,.005),.009)
                b.box('chrome',(x,.862,.169),(.077,.015,.011))
                b.box('ash',(x,.778,.155),(tw-.033,.003,.003))
                for d in (-1,1):
                    b.box('alloy',(x+tw*.32*d,.778,.158),(.024,.02,.008))
        elif k in ('b762','dc10','dc1010','dc1040'):
            # Traditional plain tray with exposed corners and metal edging.
            for d in (-1,1):
                b.box('alloy',(x+d*(tw*.5-.022),.772,.156),(.012,.164,.005))
            b.pad('ash',(x,.85,.156),(.104,.037,.006),.009)
            b.pin('chrome',x,.857,.159,.012,.009)
            b.box('alloy',(x,.844,.168),(.015,.041,.007))

    def seatback(self,a,x,span,top):
        # Add an upper support on low backs so that deep consoles are not floating.
        s=self.s
        width,piping,shell,mode=TRIM[self.id]
        gap=.389 if mode=='remote' else .344
        if s.ife and top<1.115:
            a.pad(shell,(x,1.012,.071),(span*.894,.199,.056),.027)
        if mode=='cloth':
            if self.id in ('dc1010','dc1040'):
                # Rear pad ends just below the roll of the headrest cover.
                a.pad(s.fabric,(x,top-.049,.062),(span*.668,.095,.109),.031,2,.017)
            else:
                a.pad(s.accent,(x,top-.026,.054),(span*.676,.105,.128),.019)
            a.pin('bezel',x,.94,.116,.021,.014)
            a.pad('chrome',(x,.932,.124),(.016,.061,.013),.006)
        else:
            h=min(.154,width*(.69 if mode=='keypad' else .562))
            cx=x-(.021 if mode=='remote' else 0)
            y=1.038 if self.id in ('a338','a339') else 1.006
            a.pad(shell,(x,y,.107),(min(span-.016,gap),.196,.029),.018)
            a.pad('ink',(cx,y,.124),(width+.018,h+.016,.012),.009)
            a.box('mapsea',(cx,y,.131),(width,h,.002))
            # A relief inlay: coastlines, the arc of a route and an aircraft symbol.
            for sign in (-1,1):
                pts=[(cx+sign*width*u,y+sign*h*v) for u,v in
                     ((.5,-.495),(.5,.36),(.39,.19),(.34,.213),(.201,-.173),(.29,-.426),(.23,-.495))]
                a.loft('coast',[[(u,v,d) for u,v in pts] for d in (.132,.133)])
            line=[(cx+width*.395*t,y+h*(.238-.372*t*t+.078*t),.135) for t in [j/6 for j in range(-6,7)]]
            a.line('warm',.0013,*line)
            for pt in (line[0],line[-1]):a.pin('cream',*pt,.0038,.002)
            fx,fy,fz=line[7]
            a.box('liner',(fx,fy,fz+.001),(.017,.003,.002))
            a.box('liner',(fx,fy,fz+.001),(.005,.016,.002))
            a.box('liner',(fx-.006,fy,fz+.001),(.002,.009,.002))
            if mode=='remote':
                rx=x+min(span*.389,.15)
                a.pad('bezel',(rx,y,.126),(.032,.159,.012),.012)
                a.pin('chrome',rx,y+.034,.133,.011,.005)
                for i in range(3):a.box('fog',(rx,y-.012-i*.013,.134),(.018,.006,.004))
            if mode=='keypad':
                for i in range(5):a.box('chrome',(x+.023*(i-2),.92,.125),(.017,.008,.007))
            elif mode=='slot':
                a.pad('bezel',(x,.92,.124),(.262,.012,.009),.004)
            elif mode=='socket':
                a.pin('ink',x+.145,.955,.123,.012,.005)
                a.pin('chrome',x+.145,.955,.126,.006,.005)
            elif self.id=='a338':
                # Kuwait's recessed lower-left audio and data socket cluster.
                a.pad('bezel',(x-.072,.943,.127),(.143,.027,.017),.011)
                for u in (-.122,-.103):
                    a.pin('alloy',x+u,.943,.136,.006,.003)
                    a.pin('ink',x+u,.943,.139,.004,.002)
                for u,wd in ((-.076,.018),(-.043,.013)):
                    a.pad('alloy',(x+u,.943,.137),(wd,.009,.004),.003)
                    a.box('ink',(x+u,.943,.14),(wd-.004,.005,.003))
            elif self.id!='a339':
                a.box('alloy',(x+.092,.918,.124),(.028,.01,.005))
                a.box('ink',(x+.092,.918,.127),(.018,.006,.003))
        for side in (-1,1):
            if self.id in ('dc1010','dc1040'):
                # The standard straight bolster cuts across the inclined rolls.
                # Turn each end into the backing and follow the cushion in Z.
                pw=self.id=='dc1040'
                u=x+side*span*(.414 if pw else .384)
                a.loft(s.fabric,[[(u+scale*dx,y,z+scale*dz) for dx,dz in arc(
                    span*(.146 if pw else .172),.048,.022,6)] for y,z,scale in
                    [(.527,-.079,.54),(.541,-.089,.89),(.56,-.09,1),(.637,-.076,1),
                     (.707,-.062,1),(.799,-.05,1),(.849,-.043,.95),(.879,-.032,.57)]])
                continue
            u=x+side*span*.335
            a.line(piping,.0025,(u,.515,-.087),(u,.632,-.077),(u,.832,-.046))
            if s.seat in ('cloth','rib'):
                a.pad(s.fabric,(u,.729,-.061),(.072,.338,.048),.024,2,.014)
        if self.id=='a346':
            # Earlier unit with its controls in a recessed lower strip and
            # round selector at the right of a deep, pale, inset frame.
            a.pad('pearl',(x,.985,.093),(span*.919,.228,.049),.052,2,.017)
            a.pad('ink',(x,.927,.127),(.168,.021,.01),.009)
            for j in range(6):
                a.pin('pearl',x+(j-2.5)*.023,.927,.132,.0045,.004)
            a.pin('ash',x+.14,.969,.125,.015,.007)
            a.pin('liner',x+.14,.969,.131,.01,.006)
            a.pad('fog',(x,1.023,-.011),(span*.714,.185,.137),.039,2,.017)
            a.pad('ash',(x,1.05,-.085),(.059,.027,.007),.013)
        if self.id=='a333':
            a.pad('edge',(x,.977,.12),(span*.905,.189,.011),.027)
            for j in range(4):
                a.pin('pearl',x-.062+.028*j,.924,.128,.007,.003)
            a.pad('navyseat',(x,.976,-.025),(span*.786,.183,.091),.051,2,.026)
            for sign in (-1,1):
                a.pad('ochre',(x+sign*span*.391,1.003,-.036),(.026,.121,.086),.012)
        if self.id in ('b764','a35k','b788','a359','b744','a332'):
            for j in range(5):
                yy=top-.14+j*.026
                a.pad(s.accent if j!=1 else piping,(x,yy,-.051),(span*.68,.022,.015),.008)
        if self.id in ('b748','a333','a346','a343','a345','a342'):
            a.line(piping,.0035,(x-span*.364,top-.108,-.056),
                   (x-span*.308,top-.005,-.035),(x+span*.308,top-.005,-.035),
                   (x+span*.364,top-.108,-.056))
        if self.id in ('b772','b772er','b77l','a338','a339','b779','b78x'):
            for side in (-1,1):
                a.pad(s.accent,(x+side*span*.345,top-.078,-.079),(.063,.127,.087),.031,2,.021)

        self.passenger_fittings(a,x,span,top)

    @staticmethod
    def headrest_cover(a,x,width,top,finish,front,lip,crown):
        # Trace the pad's shoulder in section. Keep the inside face of the
        # cloth clear of the upholstery all the way around the bend.
        y=top+crown
        profile=[(y-.131,front,0,-1),(y-lip,front,0,-1),
                 (y-lip*.25,front+lip*.3,.707,-.707),(y,front+lip,1,0),
                 (y,.012,1,0),(y,.064,1,0),(y-.002,.084,1,0)]
        a.loft(finish,[[(x+side*width*.5,cy+ny*d,cz+nz*d)
                        for side,d in [(1,.0006),(1,.0034),(-1,.0034),(-1,.0006)]]
                       for cy,cz,ny,nz in profile])

    def passenger_fittings(self,a,x,span,top):
        """Fit hardware to the actual seat kit before instancing the row."""
        k=self.id
        s=self.s
        # Anchor both ends of every tray shaft. The interactive aisle tray
        # already has a pair of fixed stays supplied by Airliner.seat_trays.
        tw=min(.352,self.step-.091)
        for side in (-1,1):
            u=x+side*(tw*.51+.008)
            if abs(x-self.demoX)>.0001:
                a.line('alloy',.006,(u,.607,.047),(u,.652,.141))
            a.rod('ash',(u-side*.004,.653,.141),(u+side*.006,.653,.141),.011,8)
            # Flat webbing over the existing inner cord and a lay-flat end tab.
            start=(x+side*span*.448,.486,-.044)
            end=(x+side*span*.109,.51,-.212)
            a.loft('suede', [[(u+side*.015*p,y+.003*q,z-.014*p)
                for p,q in ((-1,-1),(1,-1),(1,1),(-1,1))] for u,y,z in (start,end)])
        a.box('alloy',(x+span*.099,.522,-.22),(.044,.006,.031))
        a.box('ink',(x-span*.099,.521,-.22),(.018,.004,.014))

        if k=='a338':
            # Moulded, rounded cream shoulders sweep around a deep well.
            a.pad('liner',(x,1.016,.082),(span*.951,.237,.06),.049,2,.015)
            a.pad('liner',(x,.922,.114),(.327,.043,.033),.012,2)
            for d in (-1,1):
                u=x+d*.174
                a.loft('liner',[[(u+du,h,z+dz) for du,dz in arc(w,dep,.009,4)]
                    for h,z,w,dep in ((.903,.108,.031,.048),(.952,.119,.041,.051),
                                      (1.075,.113,.041,.053),(1.13,.098,.028,.033))])
                a.pad('pearl',(x+d*.181,.557,.102),(.036,.167,.05),.016,0)
                a.pin('chrome',x+d*.181,.574,.127,.007,.004)
            # Lock tab at the fixed frame, parked laterally clear of the leaf.
            a.pin('chrome',x,.917,.127,.014,.027)
            a.pad('ash',(x+.023,.919,.154),(.066,.017,.013),.007)
            a.pin('pearl',x,.917,.154,.01,.009)
            a.pad('navyseat',(x,.52,.112),(.319,.129,.023),.011)
            for j in range(6):
                a.box('atlantic',(x,.482+j*.017,.124),(.298,.004,.003))
        if k=='a339':
            # TAP: an open, square-shouldered ledge across the seat. The
            # deep black rail attached to the tray comes away as it opens.
            for d in (-1,1):
                u=x+d*span*.423
                a.pad('lime',(u,1.029,.061),(.037,.215,.072),.018,0)
                a.pad('pearl',(u-d*.014,1.005,.103),(.03,.211,.061),.012,0)
                a.pin('alloy',u-d*.012,1.081,.081,.009,d*.039,0)
                a.pad('alloy',(x+d*.179,.542,.087),(.028,.163,.061),.012,0)
            a.box('ash',(x,.921,.109),(.312,.043,.014))
            a.pad('charcoal',(x,.903,.125),(.318,.014,.041),.006,1)
        if k in ('a332','a359','b78x','a339'):
            # Soft full-width Aer Lingus pocket vs pleated split storage,
            # with three shallow lower pouches on the Singapore A350.
            n={'a332':1,'a359':3,'b78x':2,'a339':2}[k]
            w=span*.84/n
            cloth={'a332':'turquoise','a359':'flax','b78x':'navyseat','a339':'coal'}[k]
            for i in range(n):
                u=x+(i-(n-1)/2)*w
                rows=[]
                for j in range(9):
                    t=(j-4)*.25
                    v=u+t*(w*.49)
                    drop=(1-t*t)
                    zz=.105+drop*(.028 if n>1 else .018)
                    rows.append([(v,.454+.004*t*t,.094),(v,.574-drop*.013,zz),
                                 (v,.568-drop*.013,zz+.006),(v,.459+.004*t*t,.102)])
                a.loft(cloth,rows)
                a.line('edge' if k!='a339' else 'lime',.004,*[r[2] for r in rows])
            if k=='a339':
                a.pad('lime',(x,.597,.113),(span*.839,.036,.025),.011)
            else:
                a.box('pearl',(x-.049,.615,.103),(.132,.058,.006))
                a.box('cherry' if k=='a359' else 'ocean',(x-.049,.631,.107),(.121,.013,.004))
            if k=='a359':
                a.rod('ash',(x-.13,.183,-.066),(x+.13,.183,-.066),.015,8)
                for d in (-1,1):
                    a.rod('alloy',(x+d*.107,.183,-.066),(x+d*.107,.345,-.193),.009,8)
                    a.pad('suede',(x+d*.073,.178,-.028),(.122,.031,.129),.022,1)
        if k in ('a35k','b763','a346','b78x'):
            # Lip under the screen, with a charging point, plain sill, or
            # separate literature slot depending on the seat installation.
            width={'a35k':.267,'b763':.299,'a346':.219,'b78x':.234}[k]
            mat='pearl' if k in ('a346','b763') else 'charcoal'
            a.pad(mat,(x,.915,.139),(width,.021,.038),.009,1)
            if k=='a35k':
                a.box('bezel',(x-.095,.923,.156),(.044,.02,.014))
                a.box('alloy',(x-.095,.923,.164),(.024,.01,.003))
                a.box('ink',(x-.095,.923,.166),(.019,.006,.003))
            elif k=='a346':
                a.box('ink',(x,.943,.14),(.188,.034,.016))
                a.box('bone',(x,.951,.15),(.161,.021,.004))
                a.box('ocean',(x,.946,.153),(.149,.008,.004))
        if k=='b773':
            # The socket is exposed by folding the table. Keep the
            # faceplate below the leaf's inner surface when it is stowed.
            a.pad('pearl',(x,.78,.086),(tw-.009,.197,.036),.017)
            a.pad('bezel',(x-.095,.802,.107),(.066,.063,.007),.008)
            for du in (-.017,.017):
                a.box('ink',(x-.095+du,.805,.112),(.006,.013,.003))
                a.pin('ink',x-.095+du,.787,.112,.004,.003)
            a.pin('green',x-.095,.828,.112,.003,.002)
        if k=='a380':
            # Early KrisWorld installation: controls below, cup rest to port.
            a.pad('espresso',(x-.126,.931,.138),(.089,.062,.018),.022)
            a.pin('straw',x-.126,.936,.147,.027,.009)
            a.pad('espresso',(x+.035,.928,.136),(.192,.042,.02),.017)
            for j in range(6):
                a.box('fog',(x-.026+.017*j,.928,.148),(.01,.009,.005))
            a.pin('chrome',x+.089,.928,.146,.013,.004)
        if k=='dc1010':
            # Early wide paired seats. Sculpted cushion with transverse
            # seam rolls and a short fabric antimacassar.
            a.pad('ochre',(x,top-.101,-.046),(span*.876,.207,.108),.047,2,.026)
            # Cloth channels follow the actual inclined cushion and
            # roll into side bolsters rather than floating over it.
            for j in range(5):
                y=.578+j*.062
                z=-.094+(y-.552)*.029/.155 if y<.707 else -.065+(y-.707)*.023/.187
                a.loft('oxblood',[[(x+span*t,y+v,z+u+.14*v+.005*(t/.312)**4)
                    for v,u in arc(.056,.025,.012,4)] for t in (-.312,-.298,-.244,0,.244,.298,.312)])
            for side in (-1,1):
                a.pad('cherry',(x+side*.361*span,top-.108,-.103),(.063,.151,.073),.029,2,.017)
            self.headrest_cover(a,x,span*.508,top,'cream',-.100,.026,.0025)
        if k=='dc1040':
            for side in (-1,1):
                a.pad('slate',(x+side*.336*span,top-.083,-.088),(.081,.16,.079),.037,2,.016)
            for j in range(-2,3):
                # Curved upholstered gores follow the seat profile up to the
                # lower lip of the headrest. Piping ends at the same join.
                u=x+span*.143*j
                sections=[(.552,-.094),(.62,-.0813),(.707,-.065),(.796,-.054),(.864,-.046)]
                a.loft('navyseat',[[(u+dx,y,z+dz-.003) for dx,dz in arc(span*.136,.022,.010,4)]
                                    for y,z in sections])
                if j!=2:
                    a.line('slate',.0018,*[(u+span*.0715,y,z-.001) for y,z in sections])
            self.headrest_cover(a,x,span*.474,top,'pearl',-.0495,.019,.002)
        if k in ('b744','b748','a346','b772','b773','md11','dc10'):
            # Removable centre cloth draped over the top of the bolster.
            cover={'b744':'ash','b748':'ash','a346':'fog','b772':'bone',
                   'b773':'skytrim','md11':'pearl','dc10':'bone'}[k]
            width=span*(.42 if k in ('b772','b773') else .60 if k=='dc10' else .517)
            lip=-.107 if k=='a346' else -.068
            profile=[(top-.157,lip-.012),(top-.049,lip-.006),
                     (top+.007,-.041),(top+.015,.012),(top+.011,.038)]
            u=width/2
            # Turn the cloth over the crown. Keep the thickness normal
            # to the bend as the strip transitions from vertical to flat.
            a.loft(cover,[[(x+u,y,z),(x+u,y+dy,z+dz),(x-u,y+dy,z+dz),(x-u,y,z)]
                          for (y,z),(dy,dz) in zip(profile,[(0,.005),(0,.005),
                                                        (-.003,.003),(-.005,0),(-.005,0)])])
            if k in ('b744','b748'):
                for d in (-1,1):
                    u=x+d*span*.356
                    a.pad('ochre',(u,top-.081,-.076),(.018,.122,.034),.008)
        if k in ('b788','b764','a35k'):
            # Three separately upholstered lobes. Horizontal ribs on the
            # United seat extend below the headrest to the lumbar cushion.
            for j in (-1,0,1):
                a.pad(s.accent,(x+j*span*.238,top-.077,-.077-.009*abs(j)),
                      (span*.232,.119,.044),.021,2,.011)
            if k=='b764':
                for j in range(7):
                    a.line('skytrim',.0019,(x-span*.333,.585+.044*j,-.089+.005*j),
                           (x+span*.333,.585+.044*j,-.089+.005*j))
        if k=='b762':
            a.pad('oxblood',(x,top-.095,-.049),(span*.89,.193,.094),.045,2,.02)
            for j in range(3):
                a.box('flax',(x,.947-.032*j,-.092),(span*.792,.003,.006))
        if k=='b779':
            # Padded blue cap wrapped around the white demonstrator shell.
            a.pad('ocean',(x,top-.082,-.057),(span*.804,.149,.071),.033,2,.016)
            for d in (-1,1):
                a.box('ocean',(x+span*.468*d,.906,.083),(.024,.078,.029))

    def overhead(self):
        super().overhead()
        # Extrude along each station, keeping the lower arc and vertical return
        # tangent. Service strips follow the flatter area beneath each bank.
        bp=self.profile
        w=bp.span
        h=self.h
        height=h-bp.drop-.087
        bays=round((self.end-self.start)/self.bay)
        dz=(self.end-self.start)/bays
        zlist=[self.start+(i+.5)*dz for i in range(bays)]
        b=Parts()
        def sweep(mat,poly,half):
            b.loft(mat,[[(x,y,z) for x,y in poly] for z in (-half,half)])
        shelf=bp.style in ('shelf','video')
        hw=w*(.79 if shelf else .59 if bp.style=='scoop' else .532)
        sweep('pearl',[(-hw,height),(hw,height),(hw-.02,h),(.02-hw,h)],dz*.5)
        b.box('ash',(0,height,0),(.116,.022,dz))
        for sign in (-1,1):
            # Two mirror banks face the aisles. Top light cove and vertical
            # face of each door differ between lifting and drop-down types.
            ytop=h-.073
            x0=hw-.034
            sweep('edge',[(sign*x,y) for x,y in [(x0,height+.04),(w-.021,height+.114),
                  (w-.026,ytop-.042),(x0,ytop)]],dz*.5-.004)
            if shelf:
                face=[(x0,height+.004),(w-.095,height+.004),(w-.047,height+.018),
                      (w-.022,height+.047),(w-.007,height+.083)]
                face += [(w-.052*(i/12-.42)**2,height+.083+(bp.drop-.083)*i/12) for i in range(1,13)]
            else:
                rise=bp.drop*(.664 if bp.style=='scoop' else .523)
                face=[(x0+(w-x0)*sin(i*pi/32),height+.004+rise*(1-cos(i*pi/32))) for i in range(17)]
                face += [(w-.026*(i/7)**2,height+.004+rise+(bp.drop-rise-.006)*i/7) for i in range(1,8)]
            contour=face+[(x-.018,y+.009) for x,y in reversed(face)]
            sweep('liner',[(sign*x,y) for x,y in contour],dz*.5-.009)
            y=height+bp.drop*(.319 if shelf else .771)
            if self.id in ('dc1010','dc1040'):
                # Keep the period trim rail on the fixed centre rack, well
                # away from the travelling side locker.
                yy=height+bp.drop*.78
                xx=w-.052*((yy-height-.083)/(bp.drop-.083)-.42)**2
                b.box('oxblood' if self.id=='dc1010' else 'navyseat',
                      (sign*xx,yy,0),(.007,.025 if self.id=='dc1010' else .043,dz-.023))
                for t in (-1,1):
                    b.box('chrome',(sign*(xx+.002),yy+.029*t,0),(.006,.004,dz-.023))
            b.pad('ash',((w-.002)*sign,y,0),(.017,.045,.186),.012,0)
            b.pad('pearl',((w+.008)*sign,y,0),(.013,.031,.155),.009,0)
            b.box('chrome',((w+.017)*sign,y+.005,0),(.007,.009,.116))
            b.pad(self.lamp,((w-.049)*sign,ytop+.016,0),(.104,.016,dz-.004),.006,1)
            b.pad('liner',((w*.837)*sign,ytop+.038,0),(.285,.038,dz),.015,2)
            x=sign*hw*.561
            b.pad('liner',(x,height-.008,0),(.181,.026,dz-.057),.012,1)
            for i in range(int(self.s.layout[1])):
                z=.108*(i-(int(self.s.layout[1])-1)/2)
                b.pin('ash',x,height-.021,z,.032,-.007,1)
                b.pin('bezel',x,height-.028,z,.023,-.006,1)
                b.pin('ink',x,height-.034,z,.014,-.004,1)
                b.pin('cream',x-sign*.054,height-.021,z,.016,-.004,1)
            for i in range(8):b.box('slate',(x,height-.022,.333+.012*i),(.088,.003,.004))
            b.box('amber',(x,height-.022,-.378),(.028,.004,.087))
        self.repeat(b,'Centre bins',zlist)
        if bp.style=='video' or self.id=='b762':
            a=Parts()
            a.pad('ash',(0,height-.128,0),(.5,.293,.307),.035)
            a.pad('bezel',(0,height-.13,.152),(.443,.258,.029),.028)
            a.pad('mapsea',(0,height-.13,.165),(.404,.219,.022),.021)
            for j in range(6):
                a.box('fog',(-.126+.018*j,height-.173+j*.015,.178),(.138,.006,.003))
            self.repeat(a,'Centre monitor',zlist[::4])

    def monuments(self):
        z=self.front
        a=Parts()
        h,w=self.h,self.w
        s=self.s
        trim=TRIM[self.id][1]
        a.pad('liner',(0,h/2,z-.04),(2*w,h,.071),.111)
        a.pad('liner',(0,h/2,self.end+.025),(2*w,h,.048),.113)
        # Pleated curtains and exit signs in front of both cross aisles.
        for x in self.aisles:
            for side,start in [(1,z),(-1,self.end)]:
                for j in range(20):
                    cloth=('oxblood' if j%2 else 'cherry') if self.id=='dc1010' else ('slate' if j%2 else 'runner')
                    a.pad(cloth,(x+(j-9.5)*.036,.935,start+side*(.038+j%2*.032)),
                          (.054,1.811,.061),.023,1)
                a.pad('edge',(x,1.932,start+side*.041),(.293,.094,.078),.026)
                a.box('green',(x,1.932,start+side*.084),(.247,.044,.008))
                for i in range(4):
                    a.box('cream',(x+(i-1.5)*.033,1.932,start+side*.089),(.017,.027,.004))
        # Vestibule with overhead cubbies, cart latches, ATLAS-size handles
        # and different module counts, based on the width of the middle block.
        bank=abs(self.axis)-.398
        carts=int((bank*2)/.336)
        size=2*bank/carts
        a.pad('pearl',(0,.966,z+.236),(2*bank,1.931,.463),.046)
        a.pad('alloy',(0,1.012,z+.27),(2*bank+.015,.061,.56),.02,1)
        a.pad('edge',(0,1.786,z+.226),(2*bank+.033,.242,.517),.032)
        a.box(trim,(0,1.827,z+.49),(bank*2,.031,.015))
        for j in range(carts):
            x=(j-(carts-1)/2)*size
            a.pad('bezel',(x,.498,z+.443),(size-.009,.921,.149),.021)
            a.pad('alloy',(x,.516,z+.512),(size-.029,.869,.035),.015)
            a.pad('ash',(x,.475,z+.537),(size-.072,.633,.019),.013)
            for y in (.116,.317,.63):
                a.pin('chrome',x-size*.304,y,z+.551,.011,.012)
            a.pad('ink',(x,.858,z+.538),(.191,.059,.015),.014)
            a.box('chrome',(x,.846,z+.558),(.164,.012,.021))
            a.box('red',(x+size*.355,.926,z+.543),(.041,.024,.028))
            for sign in (-1,1):
                a.pin('bezel',x+sign*.106,.04,z+.446,.036,.063)
                a.pin('chrome',x+sign*.106,.04,z+.479,.012,.008)
            oven=j%3==(0 if self.profile.style=='shelf' else 1)
            for r in (0,1):
                y=1.209+.291*r
                a.pad('ash',(x,y,z+.498),(size-.007,.278,.083),.021)
                a.pad('ink' if oven else 'pearl',(x-.02,y,z+.542),(size-.098,.197,.013),.015)
                a.pad('chrome',(x+size*.366,y,z+.559),(.018,.172,.046),.008)
                if oven:
                    a.pin('amber',x+.058,y+.065,z+.551,.011,.006)
                    for i in range(6):a.box('edge',(x-.027,y-.072+i*.021,z+.551),(.188,.009,.005))
                else:a.box('red',(x-.091,y+.051,z+.552),(.053,.02,.009))
        # Folding jumpseats on the bulkheads. Cabin-side door pack, rim,
        # viewport, girt indicator and two grab handles at both entries.
        for sign in (-1,1):
            x=sign*(self.w+abs(self.axis)+.126)*.5
            a.pad('pearl',(x,.944,z+.124),(.582,1.883,.203),.048)
            a.pad('slate',(x,1.004,z+.248),(.434,.669,.113),.051)
            a.pad('ash',(x,1.409,z+.257),(.348,.174,.157),.059)
            for u in (-1,1):
                a.line('ink',.016,(x+.149*u,1.305,z+.29),(x+.121*u,1.251,z+.326),
                       (x+.045*u,.834,z+.326),(x+.164*u,.744,z+.309))
            a.pad('ash',(x,.477,z+.275),(.453,.436,.145),.041)
            a.pin('chrome',x,.875,z+.326,.031,.018)
            x=sign*(self.w-.129)
            zd=z+.588
            for i,mat in enumerate(('pearl','edge','liner')):
                a.pad(mat,(x-sign*.025*i,.957,zd),(.034,1.901-i*.051,.96-i*.052),.152,0)
            a.pad('bezel',(x-sign*.077,1.384,zd),(.041,.256,.197),.084,0)
            a.pad('skytrim',(x-sign*.102,1.384,zd),(.015,.214,.164),.072,0)
            a.pad('bone',(x-sign*.169,.341,zd),(.233,.592,.786),.081,0)
            a.pin('ash',x-sign*.07,.965,zd,.108,-.052*sign,0)
            a.pin('chrome',x-sign*.124,.965,zd,.054,-.03*sign,0)
            a.pad('edge',(x-sign*.161,.965,zd+.129),(.044,.071,.355),.03,0)
            a.pad('red',(x-sign*.186,.965,zd+.225),(.01,.045,.097),.014,0)
            for u in (-1,1):
                zz=zd+u*.339
                a.line('chrome',.017,(x-sign*.062,1.084,zz),(x-sign*.141,1.122,zz),
                       (x-sign*.141,1.563,zz),(x-sign*.062,1.61,zz))
        self.save(a,'Service gallery')

    def build(self):
        key=self.id
        name=next(n for n,group in DECKS.items() if key in group.split())
        head=import_module('deck_'+name).build(self,key)
        from deck551 import CLASSIC, ELECTRIC
        moving=key in CLASSIC|ELECTRIC or key.startswith('b76') and getattr(self,'derivative','')!='b763bcf'
        expected=19 if key.startswith("dc10") else 13 if key in CLASSIC else 11 if moving else 7
        from deck552 import WIDE
        if key in WIDE:expected+=4
        assert len(self.views)==5 and sum(j["channel"]!="steer" for j in self.rig)==expected,(key,expected,len(self.rig))
        assert any(j["channel"]=="steer" for j in self.rig)
        self.cabin()
        if self.dimmable:
            # Frame the rocker below the sill, clear of the bottom toolbar.
            self.views[9].update(eye=[self.w-.588,self.wy+.031,self.windowEye],
                                 target=[self.w,self.wy-.084,self.shadeZ],fov=78)
        else:
            # Keep the movable ledge and the lower sill inside the lens.
            self.views[9].update(eye=[self.w-.455,self.wy,self.windowEye],
                                 target=[self.w,self.wy,self.shadeZ],fov=66)
        self.views[6]['eye'][0]=self.views[6]['target'][0]=self.aisles[1]
        self.views[5]['target'][0]=self.axis*.565
        self.views[6]['target'][0]=self.aisles[1]*.655
        self.views[10].update(eye=[self.axis*.491,1.354,self.start+.267],
                              target=[0,1.06,self.front+.48],fov=88)
        extra=[]
        if key in ('b744','b748','a380'):
            extra=import_module('wide_upper').build(self,key)
        if key in ('a346','b779','dc10','dc1010','dc1040','md11'):
            extra=import_module('wide_special').build(self,key)
        self.view([.089,1.452,self.end-.329],[self.axis*.185,1.169,self.start],78)
        extra.append(('中央座區','Centre block','中央座席'))
        if key.startswith('dc10'):
            self.view([.48,1.374,1.292] if key!='dc10' else [.501,1.221,1.285],[1.224,1.164,1.282],80)
            extra.append(('飛航工程師','Flight engineer','航空機関士'))
        # Preserve the first eleven indices and all prior annex cameras.
        if hasattr(self,'detail'):
            zh,en,ja,eye,target,fov=self.detail
            self.view(eye,target,fov)
            extra.append((zh,en,ja))
        self.view([self.axis,1.169,self.tablez-.554],
                  [self.demoX-.24,.819,self.tablez-.017],65)
        extra.append(('頭枕與扶手','Headrests and armrests','ヘッドレストと肘掛け'))
        s=self.s
        return dict(format=2,id=key,airliner=True,widebody=True,units='m',width=s.width,height=self.h,
                    layout=s.layout,rows=s.rows,pitch=s.pitch,aisles=self.aisles,dimmable=self.dimmable,
                    seats=sum(map(int,s.layout))*s.rows,ports=self.ports,extraLabels=extra,
                    rig=self.rig,meshes=self.meshes,views=self.views,displays=self.displays,**head)


if __name__=='__main__':
    out=ROOT/'models/interiors'
    out.mkdir(exist_ok=True)
    for k in sys.argv[1:] or FIT:
        data=Widebody(k).build()
        from thrust_wide import fit as fit_thrust
        fit_thrust(k, data)
        from deck551 import finish as update_controls
        update_controls(k,data)
        from deck552 import finish as finish552
        finish552(k,data)
        (out/(k+'.json')).write_bytes(json.dumps(data,separators=(',',':')).encode())
        print(k,data['deck'],len(data['meshes']),len(data['rig']),data['seats'],flush=True)
