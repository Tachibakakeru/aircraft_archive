"""Wide-body flight decks and representative twin-aisle cabin sections, in metres.

python tools/widebody_interiors.py [a332 ...]
See models/blender/widebody-interiors.md for the illustrated configurations.
"""
from importlib import import_module
from math import cos, sin, pi, radians
from typing import NamedTuple
import json
import sys

from airliner_interiors import Airliner, Section as C, Parts, PALETTE, ROOT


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
    'b772': C('343',5.87,2.32,8,31,(.267,.367,.508),'772','quilt','navyseat','slate',True),
    'b773': C('333',5.87,2.32,10,32,(.267,.367,.508),'773','cloth','petrol','skytrim',True),
    'b779': C('343',5.96,2.38,11,31,(.294,.401,.559),'xwing','wing','ocean','pearl',True),
    'b788': C('333',5.49,2.31,8,32,(.272,.467,.61),'dream','cloth','flax','straw',True),
    'b789': C('333',5.49,2.31,9,31,(.272,.467,.61),'dream','leather','atlantic','turquoise',True),
    'b78x': C('333',5.49,2.31,10,32,(.272,.467,.61),'dream','wing','slate','ocean',True),
    'dc10': C('252',5.69,2.23,8,32,(.253,.347,.508),'ten','leather','slate','oxblood'),
    'md11': C('333',5.69,2.26,9,31,(.263,.353,.508),'eleven','cloth','azure','skytrim',True),
}
# Monitor opening, edge trim, surround and seat-back equipment of the sample row.
TRIM = {
    'a332':(.217,'turquoise','fog','remote'), 'a333':(.223,'ochre','ash','socket'),
    'a338':(.293,'skytrim','liner','touch'), 'a339':(.273,'lime','coal','touch'),
    'a343':(.198,'ochre','ash','remote'), 'a346':(.194,'sea','pearl','keypad'),
    'a359':(.289,'guava','coal','remote'), 'a35k':(.275,'turquoise','bezel','slot'),
    'a380':(.241,'straw','espresso','keypad'), 'b744':(.185,'ochre','pearl','remote'),
    'b748':(.244,'ochre','charcoal','socket'), 'b762':(0,'oxblood','pearl','cloth'),
    'b763':(.216,'cherry','edge','keypad'), 'b764':(.279,'skytrim','coal','slot'),
    'b772':(.26,'cherry','navyseat','touch'), 'b773':(.206,'petrol','pearl','remote'),
    'b779':(.302,'glow','liner','slot'), 'b788':(.235,'straw','liner','keypad'),
    'b789':(.251,'turquoise','pearl','touch'), 'b78x':(.292,'skytrim','coal','remote'),
    'dc10':(0,'cherry','bone','cloth'), 'md11':(.184,'azure','ash','keypad'),
}
DECKS = {'wbairbus':'a332 a333 a338 a339 a343 a346', 'wbmodern':'a359 a35k a380 b788 b789 b78x',
         'wbboeing':'b744 b748 b772 b773 b779', 'wblegacy':'b762 b763 b764 dc10 md11'}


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

    def seat_blocks(self):
        a,b,c=map(int,self.s.layout)
        l,r=self.aisles
        return [(-1,a,l-self.aisle/2),(1,b,l+self.aisle/2),(1,c,r+self.aisle/2)]

    def shade(self,ww,hh):
        if not self.dimmable:return super().shade(ww,hh)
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
        if self.id=='a333':
            # Stowed, hinged cup rest in the LH sample. It follows the tray.
            cx=x+tw*.243
            b.pad('liner',(cx,.794,.161),(.125,.14,.016),.013)
            for i in range(22):
                u,v=i*pi/11,(i+1)*pi/11
                b.rod('ash',(cx+.047*cos(u),.805+.047*sin(u),.171),
                      (cx+.047*cos(v),.805+.047*sin(v),.171),.005,6)
            b.rod('alloy',(cx-.051,.735,.17),(cx+.051,.735,.17),.007)

    def seatback(self,a,x,span,top):
        # Add an upper support on low backs so that deep consoles are not floating.
        s=self.s
        width,piping,shell,mode=TRIM[self.id]
        gap=.389 if mode=='remote' else .344
        if s.ife and top<1.115:
            a.pad(shell,(x,1.012,.071),(span*.894,.199,.056),.027)
        if mode=='cloth':
            a.pad(s.accent,(x,top-.026,.054),(span*.676,.105,.128),.019)
            a.pin('bezel',x,.94,.116,.021,.014)
            a.pad('chrome',(x,.932,.124),(.016,.061,.013),.006)
        else:
            h=min(.154,width*(.69 if mode=='keypad' else .562))
            cx=x-(.021 if mode=='remote' else 0)
            y=1.006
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
            else:
                a.box('alloy',(x+.092,.918,.124),(.028,.01,.005))
                a.box('ink',(x+.092,.918,.127),(.018,.006,.003))
        for side in (-1,1):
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
        if self.id in ('b748','a333','a346','a343'):
            a.line(piping,.0035,(x-span*.364,top-.108,-.056),
                   (x-span*.308,top-.005,-.035),(x+span*.308,top-.005,-.035),
                   (x+span*.364,top-.108,-.056))
        if self.id in ('b772','a338','a339','b779','b78x'):
            for side in (-1,1):
                a.pad(s.accent,(x+side*span*.345,top-.078,-.079),(.063,.127,.087),.031,2,.021)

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
                    a.pad('slate' if j%2 else 'runner',(x+(j-9.5)*.036,.935,start+side*(.038+j%2*.032)),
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
        assert len(self.views)==5 and len(self.rig)==(19 if key=="dc10" else 7)
        self.cabin()
        if self.dimmable:
            # Frame the rocker below the sill, clear of the bottom toolbar.
            self.views[9].update(eye=[self.w-.588,self.wy+.031,self.windowEye],
                                 target=[self.w,self.wy-.084,self.shadeZ],fov=78)
        self.views[6]['eye'][0]=self.views[6]['target'][0]=self.aisles[1]
        self.views[5]['target'][0]=self.axis*.565
        self.views[6]['target'][0]=self.aisles[1]*.655
        self.views[10].update(eye=[self.axis*.491,1.354,self.start+.267],
                              target=[0,1.06,self.front+.48],fov=88)
        extra=[]
        if key in ('b744','b748','a380'):
            extra=import_module('wide_upper').build(self,key)
        if key in ('a346','b779','dc10','md11'):
            extra=import_module('wide_special').build(self,key)
        self.view([.089,1.452,self.end-.329],[self.axis*.185,1.169,self.start],78)
        extra.append(('中央座區','Centre block','中央座席'))
        if key=='dc10':
            self.view([.501,1.221,1.285],[1.224,1.164,1.282],80)
            extra.append(('飛航工程師','Flight engineer','航空機関士'))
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
        (out/(k+'.json')).write_bytes(json.dumps(data,separators=(',',':')).encode())
        print(k,data['deck'],len(data['meshes']),len(data['rig']),data['seats'],flush=True)
