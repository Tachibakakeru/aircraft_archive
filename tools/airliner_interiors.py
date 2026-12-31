"""Stand-alone, metre-scale flight decks and passenger sections. Nose -Z.

Run from the project root with Python. Airframe geometry and the original
in-place cutaway are intentionally independent. See models/blender/airliner-interiors.md.
"""
from importlib import import_module
from math import pi, sin, cos, radians
from typing import NamedTuple
import json
import sys

from executive_interiors import ROOT, Parts, Interior, PALETTE, arc

# Cabin dimensions and installed trim vary by operator. Seat pitch (in),
# cross section and equipment below describe the chosen exhibit only.
class Section(NamedTuple):
    layout: str
    width: float
    height: float
    rows: int
    pitch: float
    window: tuple  # reveal width, height, panel spacing
    bin: str
    seat: str
    fabric: str
    accent: str
    ife: bool = False

C = Section
FIT = {
    # Larger transparencies on the C Series, then A320 classic vs Airspace.
    'cs100': C('23',3.28,2.11,7,31,(.276,.371,.584),'cseries','quilt','atlantic','cherry',True),
    'cs300': C('23',3.28,2.11,9,30,(.276,.371,.584),'cseries','slim','fog','pearl'),
    'a318': C('33',3.70,2.13,6,31,(.237,.332,.533),'classic','cloth','atlantic','bone'),
    'a319': C('33',3.70,2.13,7,30,(.237,.332,.533),'classic','wing','navyseat','sand'),
    'a320': C('33',3.70,2.13,8,30,(.237,.332,.533),'enhanced','slim','slate','fog'),
    'a321': C('33',3.70,2.13,9,30,(.237,.332,.533),'enhanced','slim','slate','fog'),
    'a319n': C('33',3.70,2.13,7,31,(.237,.332,.533),'enhanced','wing','sea','skytrim'),
    'a320n': C('33',3.70,2.13,8,30,(.237,.332,.533),'enhanced','net','coal','ash'),
    'a321n': C('33',3.70,2.13,10,31,(.237,.332,.533),'space','quilt','atlantic','cherry',True),
    'a321xlr': C('33',3.70,2.13,11,31,(.237,.332,.533),'space','wing','coal','cherry',True),
    # 737 high shelves vs Sky pivot bins. A separate 757 cross section.
    'b736': C('33',3.54,2.20,6,32,(.237,.34,.508),'ng','cloth','navyseat','sea',True),
    'b737': C('33',3.54,2.20,7,31,(.237,.34,.508),'ng','rib','atlantic','ash'),
    'b738': C('33',3.54,2.20,8,31,(.237,.34,.508),'ng','wing','sea','skytrim'),
    'b739': C('33',3.54,2.20,9,31,(.237,.34,.508),'sky','wing','navyseat','azure',True),
    'b37m': C('33',3.54,2.20,7,31,(.237,.34,.508),'sky','slim','coal','slate'),
    'b38m': C('33',3.54,2.20,8,30,(.237,.34,.508),'sky','rib','atlantic','skytrim'),
    'b39m': C('33',3.54,2.20,10,31,(.237,.34,.508),'sky','wing','atlantic','ash'),
    'b3xm': C('33',3.54,2.20,11,30,(.237,.34,.508),'sky','cloth','coal','slate'),
    'b752': C('33',3.54,2.13,8,31,(.228,.325,.508),'b75','wing','navyseat','azure',True),
    'b753': C('33',3.54,2.13,11,31,(.228,.325,.508),'b75','quilt','atlantic','cherry',True),
    # Four abreast. Keep the smaller apertures, bins and lowered ceilings of CRJs.
    'e170': C('22',2.74,2.00,6,31,(.254,.347,.558),'ej','cloth','navyseat','bone'),
    'e175': C('22',2.74,2.00,7,32,(.254,.347,.558),'ej','rib','atlantic','ash'),
    'e190': C('22',2.74,2.00,8,31,(.254,.347,.558),'ej','slim','coal','slate'),
    'e195': C('22',2.74,2.00,9,30,(.254,.347,.558),'ej','slim','navyseat','sea'),
    'crj1000': C('22',2.55,1.89,9,30,(.194,.267,.508),'crj','rib','charcoal','cherry'),
    'e190e2': C('22',2.74,2.03,8,31,(.254,.347,.558),'e2','wing','slate','lime'),
    'e195e2': C('22',2.74,2.03,10,30,(.254,.347,.558),'e2','rib','coal','slate'),
    'crj700': C('22',2.55,1.89,6,31,(.194,.267,.508),'crj','rib','navyseat','ash'),
    'crj900': C('22',2.55,1.89,8,31,(.210,.287,.508),'atmos','quilt','atlantic','cherry'),
    'q400': C('22',2.51,1.95,7,30,(.248,.32,.508),'dash','cloth','navyseat','bone'),
    'atr422': C('22',2.57,1.91,5,31,(.228,.302,.559),'atrClassic','rib','navyseat','bone'),
    'atr423': C('22',2.57,1.91,5,30,(.228,.302,.559),'atrClassic','cloth','navyseat','bone'),
    'atr4232': C('22',2.57,1.91,5,30,(.228,.302,.559),'atrClassic','rib','ash','cherry'),
    'atr424': C('22',2.57,1.91,6,30,(.228,.302,.559),'atrClassic','slim','slate','sea'),
    'atr426': C('22',2.57,1.91,5,30,(.228,.302,.559),'arno','slim','atlantic','sea'),
    'crj100': C('22',2.53,1.85,5,31,(.194,.267,.508),'crj','cloth','navyseat','bone'),
    'crj200': C('22',2.53,1.85,5,31,(.194,.267,.508),'crj','rib','coal','ash'),
    'dh8a': C('22',2.51,1.95,4,31,(.254,.338,.62),'dash','cloth','ash','cherry'),
    'dh8b': C('22',2.51,1.95,4,31,(.254,.338,.62),'dash','rib','navyseat','ash'),
    'dh8c': C('22',2.51,1.95,6,31,(.254,.338,.63),'dash','cloth','slate','bone'),
    'atr42': C('22',2.57,1.91,5,30,(.228,.302,.559),'arno','slim','slate','rose'),
    'atr72': C('22',2.57,1.91,7,29,(.228,.302,.559),'arno','net','ash','sea'),
    'c909': C('23',3.14,2.03,7,30,(.236,.305,.508),'arj','cloth','atlantic','ochre'),
    'c919': C('33',3.73,2.25,9,31,(.25,.35,.533),'comac','wing','slate','ochre'),
    'b461': C('23',3.42,2.03,5,32,(.237,.306,.565),'whisper','cloth','atlantic','bone'),
    'b463': C('23',3.42,2.03,8,31,(.237,.306,.565),'whisper','cloth','slate','cream'),
    'rj70': C('23',3.42,2.03,5,33,(.237,.306,.565),'whisper','leather','sea','liner'),
    'rj85': C('23',3.42,2.03,6,31,(.237,.306,.565),'whisper','leather','navyseat','cherry'),
    'rj100': C('23',3.42,2.03,8,32,(.237,.306,.565),'whisper','leather','coal','rose'),
    'bae146': C('23',3.42,2.03,6,32,(.237,.306,.508),'whisper','leather','slate','cherry'),
    'b717': C('23',3.14,2.06,8,31,(.229,.325,.508),'douglas','rib','atlantic','navyseat'),
}
DECK = {
    "airbus": "cs100 cs300 a318 a319 a320 a321 a319n a320n a321n a321xlr",
    "boeing": "b736 b737 b738 b739 b37m b38m b39m b3xm b752 b753",
    "regional": "e170 e175 e190 e195 e190e2 e195e2 crj100 crj200 crj700 crj900 crj1000 c909 c919",
    "classic": "dh8a dh8b dh8c q400 atr422 atr423 atr4232 atr424 atr42 atr426 atr72 bae146 b461 b463 rj70 rj85 rj100 b717"
}
PALETTE.update(atlantic=(.042,.094,.182),navyseat=(.026,.051,.105),slate=(.105,.13,.168),
    cherry=(.467,.029,.045),skytrim=(.145,.463,.767),lime=(.51,.71,.048),rose=(.7,.098,.322),
    sea=(.022,.145,.378),azure=(.052,.251,.593),coal=(.039,.048,.07),ochre=(.79,.506,.09),
    liner=(.732,.756,.795),pearl=(.544,.599,.657),stitch=(.276,.361,.459),
    glow=(.37,.71,1), warm=(1,.779,.497),lavender=(.567,.456,.972), runner=(.064,.086,.123))

# Depth from sidewall, fascia height, top hinge inset, crown light, bay pitch.
# "pivot" denotes a bucket backing rotating down with its lip, the remaining
# types use a solid shelf and a curved, lifting door.
BAYS = {
    'cseries':(.743,.308,.066,'glow',1.29), 'classic':(.80,.322,.076,'warm',1.33),
    'enhanced':(.816,.311,.052,'cream',1.42), 'space':(.878,.337,.071,'glow',1.49),
    'ng':(.815,.31,.065,'warm',1.43), 'sky':(.862,.325,.128,'lavender',1.47),
    'b75':(.795,.305,.086,'cream',1.34), 'ej':(.576,.266,.062,'warm',1.157),
    'e2':(.635,.279,.078,'glow',1.22), 'crj':(.495,.229,.036,'cream',1.08),
    'atmos':(.564,.253,.055,'glow',1.18), 'dash':(.51,.245,.04,'warm',1.02),
    'atrClassic':(.486,.229,.044,'warm',1.118), 'arno':(.515,.25,.042,'cream',1.13), 'arj':(.68,.272,.062,'cream',1.12),
    'comac':(.798,.312,.089,'glow',1.31), 'whisper':(.626,.262,.041,'warm',1.01),
    'douglas':(.682,.299,.071,'cream',1.17),
}


class Airliner(Interior):
    def __init__(self,k,spec=None,bay=None):
        self.id=k
        self.meshes,self.rig,self.displays,self.views,self.ports=[],[],[],[],[]
        self.s=s=spec or FIT[k]
        self.w=s.width/2
        self.h=s.height
        self.dz=s.pitch*.0254
        self.front=2.52
        self.start=self.front+1.18
        self.z0=self.start+.53
        self.end=self.start+self.dz*s.rows+.42
        self.depth,self.lip,self.inset,self.lamp,self.bay=bay or BAYS[s.bin]
        self.pivot=s.bin in ('sky','cseries')
        self.aisle=.457 if s.bin=='b75' else .488 if s.width>=3 else .449
        self.step=(s.width-.165-self.aisle)/sum(map(int,s.layout))
        self.axis=(int(s.layout[0])-int(s.layout[1]))*self.step*.5
        self.aisles=(self.axis,)
        self.narrow=s.width<3
        self.wy=1.067 if self.narrow else 1.115
        self.bottom=self.h-(.438 if self.narrow else .506)
        self.light_x=-self.w+self.depth*.62

    def repeat(self,kit,name,offsets):
        # Retain the true stations while sharing only identical *within-airframe*
        # parts. Instanced meshes on the web, linked mesh data in Blender/GLB.
        if not offsets:return
        i=len(self.meshes)
        self.save(kit,name)
        for m in self.meshes[i:]:m['repeatZ']=offsets

    def build(self):
        module=next(g for g,keys in DECK.items() if self.id in keys.split())
        head=import_module('deck_'+module).build(self,self.id)
        assert len(self.views)==5 and isinstance(head,dict)
        # Widebody supplies its own build and monuments. Only these 34
        # installations opt into the revised single-aisle fittings.
        self.refit=import_module('deck_narrow')
        self.cabin()
        extra=self.refit.exhibits(self)
        return dict(format=2,id=self.id,airliner=True,units='m',width=self.s.width,height=self.h,
                    layout=self.s.layout,rows=self.s.rows,pitch=self.s.pitch,
                    seats=sum(map(int,self.s.layout))*self.s.rows,ports=self.ports,
                    rig=self.rig,meshes=self.meshes,views=self.views,displays=self.displays,
                    extraLabels=extra,**head)


    def liner(self):
        s,w,h=self.s,self.w,self.h
        a=Parts()
        z0,z1=self.front,self.end
        length=z1-z0
        mid=(z0+z1)/2
        a.box('runner',(0,-.022,mid),(2*w,.044,length))
        # Taper from the widest portion to floor level; the aisle is intentionally
        # off centre on 2-3 cabins.
        for side in (-1,1):
            for aisle in self.aisles:
                x=aisle+side*self.aisle/2
                a.box('slate',(x,.002,mid),(.032,.004,length))
                a.box('champagne',(x,.005,mid),(.007,.003,length))
            base=[(.113,0),(.06,.16),(.017,.365),(0,.59),(0,.766),(-.046,.766),(-.046,0)]
            if getattr(self,'refit',None) and side<0:
                base=base[-1:]+base[:-1]
            a.loft('liner',[[(side*(w-r),y,z) for r,y in base] for z in (z0,z1)])
            a.box('suede',(side*(w-.092),.059,mid),(.044,.118,length))
            if not (side<0 and getattr(self,'refit',None) and self.s.bin!='arno'):
                a.box('liner',(side*(w+.022),1.146,(z0+self.start)*.5),(.044,.76,self.start-z0))
            a.box('liner',(side*(w+.022),(1.42+h)*.5,mid),(.044,h-1.42,length))
        # Crown spans the aisle; light troughs and small, recessed cross seams.
        r=w-self.depth+.171
        curve=.048 if s.bin in ('ng','crj','classic','dash') else .091
        xys=[(r*(i/14-1),h-curve*(i/14-1)**2) for i in range(29)]
        if getattr(self,'refit',None):
            self.refit.curved_panel(a,xys,[(x,h+.033) for x,y in xys],z0,z1)
        else:
            a.loft('liner',[[(x,y,z) for x,y in xys]+[(r,h+.033,z),(-r,h+.033,z)] for z in (z0,z1)])
        for sign in (-1,1):
            a.box(self.lamp,(sign*(r-.11),h-curve-.006,mid),(.081,.016,length))
            a.box('pearl',(sign*(r-.17),h-curve-.006,mid),(.037,.021,length))
        n=max(3,round(length/self.bay))
        for i in range(1,n):
            z=z0+length*i/n
            a.line('pearl',.0028,*[(x,y-.001,z) for x,y in xys[2:-2:2]])
        self.save(a,'Crown')
        # Recessed reveals have an open core. Shade runs in its own plane,
        # outside the aft edge of the reveal. The centre remains see-through.
        ww,hh,spacing=s.window
        count=round((z1-self.start)/spacing)
        spacing=(z1-self.start)/count
        radius=min(ww,hh)*(.48 if s.bin in ('cseries','arno','dash','ej','e2','dream','xwb','xwing') else .381)
        # Choose the opening closest to a sightline between adjacent seatbacks.
        # The seat pitch rarely coincides with the fuselage frame spacing.
        mids=[self.z0+.064+self.dz*(j+.5) for j in range(s.rows-1)]
        openings=[self.start+(j+.5)*spacing for j in range(1,count-1)]
        self.windowEye,self.shadeZ=min(((e,z) for e in mids for z in openings),
                                      key=lambda pair:abs(pair[0]-pair[1]))
        for i in range(count):
            z=self.start+(i+.5)*spacing
            for sign in (-1,1):self.ports.append((sign*(w-.101),self.wy,z))
        b=Parts()
        for side in (-1,1):
            def ring(gap,depth):
                return [(side*(w+depth),self.wy+y,x) for x,y in arc(ww+gap,hh+gap,radius+gap*.44,9)]
            # Loft orients closed shapes outwards. A recessed opening must face
            # into the cabin. Keep the sill and upper joints flush on both widths.
            outer=[(side*w,1.093+y,x) for x,y in arc(spacing,.654,.001,9)]
            offsets={m:len(b.groups[m][1]) for m in ('liner','pearl','edge')}
            # Keep reveal normals local to the moulding. Projecting its
            # bevel directly to the four corners makes a star on a flat panel.
            guard = [ring(.113,0),ring(.096,0)] if self.id in ('dc1010','dc1040') else []
            b.loft('liner',[outer,*guard,ring(.082,0),ring(.059,-.005),ring(.031,.003)],False)
            b.loft('pearl',[ring(.031,.003),ring(.005,.029)],False)
            b.loft('edge',[ring(.005,.029),ring(0,.037),ring(.004,.043)],False)
            for m,offset in offsets.items():
                faces=b.groups[m][1]
                faces[offset:]=[(i,k,j) for i,j,k in faces[offset:]]
            b.box('pearl',(side*(w-.001),1.093,-spacing*.5),(.002,.654,.003))
            if not getattr(self,'dimmable',False) and not getattr(self,'refit',None):
                b.pad('bone',(side*(w+.017),self.wy+hh*.5-.004,0),(.027,.023,.072),.007,0)
        self.repeat(b,'Sidewall',[self.start+(i+.5)*spacing for i in range(count)])
        if getattr(self,'refit',None):
            # Do not leave a dummy tab over the working blind.
            for side in (-1,1):
                tab=Parts()
                tab.pad('bone',(side*(w+.017),self.wy+hh*.5-.004,0),(.027,.023,.072),.007,0)
                self.repeat(tab,'Sidewall fixed tab '+str(side),
                            [z for x,y,z in self.ports if x*side>0 and (side<0 or abs(z-self.shadeZ)>.001)])
            self.refit.blind(self,ww,hh)
            return
        self.shade(ww,hh)

    def shade(self,ww,hh):
        w=self.w
        b=Parts()
        b.pad('liner',(w+.062,self.wy+hh+.024,self.shadeZ),(.015,hh+.068,ww+.077),.018,0)
        b.pad('fog',(w+.051,self.wy+hh*.5+.012,self.shadeZ),(.005,.016,.083),.004,0)
        self.joint(b,'Sun blind','blind',(w+.062,self.wy+hh,self.shadeZ),(1,0,0),0,[0,-hh-.024,0])

    def monuments(self):
        # Slightly inset sliding partition, cross aisle and service carts.
        a=Parts()
        w,h,z=self.w,self.h,self.front
        a.pad('shell',(0,h*.5,z-.04),(w*2,h,.075),.154)
        a.pad('ash',(0,h*.467,z),(.628,h*.935,.035),.037)
        a.pad('pearl',(0,h*.46,z+.021),(.528,h*.886,.025),.02)
        a.pad('bezel',(.171,1.03,z+.038),(.072,.133,.011),.013)
        a.pin('chrome',.17,1.03,z+.044,.022,.019)
        a.box('alloy',(.117,1.03,z+.065),(.122,.021,.018))
        a.pad('ink',(0,h*.69,z+.04),(.282,.077,.011),.017)
        for i in range(7):a.box('cream',((i-3)*.032,h*.683,z+.048),(.022,.005,.005))
        cnt=2 if self.narrow else 3
        # Galley on the side opposite the front doorway, smaller on regional types.
        tall=self.s.bin not in ('arno','dash','whisper')
        for i in range(cnt):
            x=.534+i*.35
            a.pad('edge',(x,.494,z+.212),(.348,.972,.426),.026)
            a.pad('alloy',(x,.5,z+.439),(.313,.901,.03),.016)
            a.pad('suede',(x,.54,z+.458),(.267,.73,.018),.012)
            a.pad('bezel',(x,.839,z+.472),(.16,.047,.016),.012)
            a.pin('red',x+.115,.842,z+.469,.014,.017)
            a.box('chrome',(x,.802,z+.485),(.18,.012,.01))
            a.box('navyseat',(x,.49,z+.47),(.168,.069,.012))
            for d in [-1,1]:a.pin('charcoal',x+d*.101,.042,z+.40,.033,.025)
            if not tall:continue
            for row in (0,1):
                y=1.37+row*.281
                a.pad('pearl',(x,y,z+.189),(.345,.28,.366),.012)
                a.pad('ash',(x,y,z+.376),(.317,.244,.025),.021)
                a.pin('chrome',x+.102,y,z+.393,.024,.012)
                a.box('alloy',(x-.029,y+.046,z+.393),(.143,.026,.019))
                a.box('red',(x-.093,y-.072,z+.394),(.063,.012,.015))
        a.pad('alloy',(.36+cnt*.175,1.012,z+.237),(.35*cnt,.042,.483),.02,1)
        self.refit.entry(self,a)
        # Cabin divider and aft privacy curtain with true corrugations.
        end=self.end+.009
        a.pad('liner',(0,h*.5,end),(2*w,h,.042),.111)
        for sign in (-1,1):
            xx=(self.axis+sign*(w+.36))*.5
            a.pad('pearl',(xx,.761,end-.047),(w-.36-sign*self.axis,1.506,.08),.046)
        for i in range(19):
            x=self.axis+(i-9)*.039
            a.pad('ash' if i%2 else 'slate',(x,h*.434,end-.066-.016*(i%2)),(.051,h*.852,.051),.024,1)
        a.pad('bezel',(self.axis,h-.196,end-.049),(.385,.112,.075),.026)
        a.box('green',(self.axis,h-.196,end-.09),(.306,.036,.009))
        self.save(a,'Galley')


    def overhead(self):
        w,h,lower,depth,lip=self.w,self.h,self.bottom,self.depth,self.lip
        n=max(3,round((self.end-self.start)/self.bay))
        dz=(self.end-self.start)/n
        zlist=[self.start+(i+.5)*dz for i in range(n)]
        self.binz=zlist[1]
        # Left demonstration bay is separate, never doubled by a stationary copy.
        top=lower+lip
        doorx=-w+depth
        self.binx=doorx
        # Inboard and overhead flanges remain outside the door sweep.
        for sign in (-1,1):
            seat_side=sign<0
            origin=sign*w
            X=lambda distance:origin-sign*distance
            a=Parts()
            shell=[(.042,lower-.016),(.042,h-.026),(depth-.159,h-.026),
                   (depth-.042,top+.05),(depth-.058,top+.037),(.091,top+.037),(.091,lower-.016)]
            if getattr(self,'refit',None):
                shell=shell[5:]+shell[:5]  # fan from the inside elbow
                if sign<0:
                    shell=[shell[0]]+shell[:0:-1]
            a.loft('liner',[[(X(t),y,z) for t,y in shell] for z in [-dz*.5,dz*.5]])
            fixed=Parts()
            # Bearing, shelf and cargo. Two bin kinematics, fixed shelf or linked bucket.
            d=Parts()
            shelf=d if self.pivot else a
            rear=.146 if self.pivot else .104
            shape=[(rear,lower-.005),(rear,lower-.039),(depth-.171,lower-.041),
                   (depth-.115,lower-.036),(depth-.095,lower-.021),(depth-.095,lower-.005)]
            shelf.loft('pearl',[[(X(t),y,z) for t,y in shape] for z in [-dz*.5+.024,dz*.5-.024]])
            if self.pivot:
                # The entire loaded bucket rotates down from its outboard axle.
                d.pad('pearl',(X(depth-.119),lower+.009,0),(.112,.064,dz-.034),.025,2)
            for side in [-1,1]:
                a.box('liner',(X(depth*.48),lower+lip*.5,side*(dz/2-.006)),(depth-.14,lip+.042,.011))
            # Passenger service units under fixed shelves, outboard of pivot bins.
            psux=X(.065 if self.pivot else depth*.552)
            psy=lower-.067 if not self.pivot else lower-.14
            a.pad('liner',(psux,psy,0),(.102 if self.pivot else .218,.045,dz-.04),.021,1)
            if getattr(self,'refit',None):
                self.refit.service_strip(self,sign,psux,psy)
            else:
                for j in (-1,0,1):
                    z=.101*j
                    a.pin('ash',psux,psy-.022,z,.028,-.013,1)
                    a.pin('edge',psux,psy-.034,z,.019,-.009,1)
                    a.pin('ink',psux,psy-.042,z,.011,-.003,1)
                    a.pin('cream',psux,psy-.023,z+.046,.013,-.004,1)
                a.box('amber',(psux,psy-.024,.263),(.045,.011,.075))
            # Curved fascia built along its full bay length, rounded opening lip.
            inset=self.inset
            profile=[(depth-inset*(1-t)**2,lower+.012+t*(lip-.028)) for t in (i/14 for i in range(15))]
            contour=profile+[(u-.017,y) for u,y in reversed(profile)]
            if getattr(self,'refit',None):
                self.refit.curved_panel(d,[(X(t),y) for t,y in profile],
                                        [(X(t-.017),y) for t,y in profile],-dz*.5+.016,dz*.5-.016)
            else:
                d.loft('liner',[[(X(t),y,z) for t,y in contour] for z in [-dz*.5+.016,dz*.5-.016]])
            shift=lip*(.72 if self.pivot else .231)
            x=X(depth-inset*(1-shift/lip)**2)
            d.pad('edge',(x,lower+shift,0),(.028,.054,.182),.018,0)
            d.pad('ash',(x-sign*.014,lower+shift,0),(.013,.029,.143),.008,0)
            d.box('alloy',(x-sign*.021,lower+shift+.006,0),(.006,.013,.106))
            for i in (-1,1):
                d.box('pearl',(x,lower+shift,i*(dz/2-.14)),(.013,.038,.127))
            # Visible case in the opening bay only.
            bag=d if self.pivot else fixed
            if seat_side:
                xx=X(depth*.506)
                bag.pad('atlantic',(xx,lower+.101,.106),(depth*.477,.196,dz*.397),.056,0,.02)
                for dzb in (-.099,.099):
                    bag.pad('ash',(xx,lower+.101,.106+dzb),(depth*.483,.201,.028),.011,2)
                bag.box('alloy',(xx+.25*depth,lower+.109,.106),(.018,.031,.121))
                bag.pad('camel',(xx,lower+.092,-dz*.294),(depth*.457,.184,dz*.248),.063,2,.018)
                if fixed.groups:
                    self.repeat(fixed,'Carry on',[self.binz])
            self.repeat(a,'Overhead lining '+str(sign),zlist)
            if seat_side:
                # Only the display bay is loaded, all other doors share an empty fascia.
                pivot=(X(.148),lower+.033,self.binz) if self.pivot else (doorx,top-.013,self.binz)
                for v,f in d.groups.values():
                    v[:]=[(xx,yy,zz+self.binz) for xx,yy,zz in v]
                self.joint(d,'Hand baggage','bin',pivot,(0,0,1),radians(-23 if self.pivot else 81))
            else:
                self.repeat(d,'Right bins',zlist)
                mirror=Parts()
                for mat,(v,f) in d.groups.items():
                    mirror.groups[mat]=([(-x,y,z) for x,y,z in v],[(i,k,j) for i,j,k in f])
                self.repeat(mirror,'Left bins',[z for i,z in enumerate(zlist) if i!=1])

    def seat_blocks(self):
        return [(-1,int(self.s.layout[0]),self.axis-self.aisle*.5),
                (1,int(self.s.layout[1]),self.axis+self.aisle*.5)]

    def tray_fittings(self,kit,x,width):
        # Optional hardware attached directly to the rotating table.
        if getattr(self,'refit',None):
            self.refit.table(self,kit,x,width)

    def seats(self):
        s=self.s
        pitch=self.dz
        a=Parts()
        self.demoX=self.axis-self.aisle*.5-self.step*.5
        for sign,num,inner in self.seat_blocks():
            def tx(i):return inner+sign*self.step*i
            # Floor tracks, supports, and shared armrests. Rear seatback faces +Z.
            for j in (0.34,num-.34):
                x=tx(j)
                a.pad('ash',(x,.038,-.118),(.041,.063,.436),.013,0)
                a.line('suede',.022,(x,.07,-.266),(x,.34,-.194),(x,.337,.025),(x,.052,.029))
            a.rod('alloy',(tx(.131),.345,-.20),(tx(num-.131),.345,-.20),.018)
            for i in range(num+1):
                x=tx(i)
                a.pad('suede',(x,.451,-.003),(.026,.283,.072),.015,0)
                a.pad('edge',(x,.614,-.133),(.049,.063,.364),.021,0)
                a.pad('ash',(x,.645,-.133),(.051,.023,.354),.011,0)
                a.pin('alloy',x-sign*.026,.595,-.247,.012,-sign*.009,0)
                if self.id in ('dc1010','dc1040'):
                    self.douglas_armrest(a,x)
            for i in range(num):
                x=tx(i+.5)
                span=self.step-.054
                tall=s.seat in ('wing','quilt')
                backtop=1.141 if tall or self.id=='b736' else 1.080 if s.seat=='rib' else 1.047
                deep=s.seat in ('cloth','leather')
                a.pad('ash',(x,.365,-.163),(span+.017,.054,.444),.025,1)
                a.pad(s.fabric,(x,.442,-.17),(span,.113,.434),.045,1,.025)
                # Swept seatback with curved shoulders and a separate lumbar insert.
                def back(mat,shift,t,width,low):
                    profile=[(low,-.023,.92),(.552,-.01,.994),(.707,.019,1),
                             (.894,.042,.988),(backtop-.047,.065,.94),
                             (backtop-.014,.069,.869),(backtop,.07,.732)]
                    a.loft(mat,[[(x+u,y,z+shift+v) for u,v in arc(width*scale,t,.024,5)]
                                for y,z,scale in profile])
                back('suede' if deep else 'pearl',.01,.058,span+.014,.422)
                back(s.fabric,-.042,.084 if deep else .066,span,.444)
                # The early DC-10 has its own deep headrest with upholstered ends.
                if self.id != 'dc1010':
                    a.pad(s.accent,(x,backtop-.089,-.012),(span*(.79 if tall else .867),.182,.075),.039,2,.019)
                if tall:
                    for side in [-1,1]:
                        a.pad(s.accent,(x+side*span*.404,backtop-.09,-.045),(.052,.164,.093),.025,0,.011)
                if s.seat=='leather':
                    # High padded cheeks with a short antimacassar over the crown.
                    for x1 in (-1,1):
                        a.pad(s.fabric,(x+span*.397*x1,.801,-.044),(.092,.41,.086),.042,2,.022)
                    a.pad(s.accent,(x,backtop-.031,.018),(span*.68,.085,.15),.022,2,.019)
                if s.seat=='quilt':
                    for j in range(-2,3):
                        for sign1 in (-1,1):
                            a.line('stitch',.0015,(x+j*.041-.056*sign1,.617,-.069),
                                   (x+j*.041,.724,-.056),(x+j*.041+.056*sign1,.831,-.041))
                elif s.seat in ('rib','net'):
                    for j in range(5):
                        y=.625+j*.061
                        a.pad('ash' if s.seat=='net' else s.fabric,(x,y,-.071+j*.008),(span*.788,.051,.022),.009)
                elif s.bin=='b75':
                    # Segmented bolsters and the two horizontal lumbar seams.
                    for sign1 in (-1,1):
                        a.pad(s.fabric,(x+sign1*span*.391,.705,-.05),(.069,.299,.053),.031,2,.012)
                    for y,z in ((.635,-.071),(.798,-.052)):
                        a.line('stitch',.002,(x-span*.31,y,z),(x+span*.31,y,z))
                elif deep and self.id not in ('dc1010','dc1040'):
                    for i1 in (-1,1):
                        a.line('stitch',.0016,(x+i1*span*.317,.55,-.093),
                               (x+i1*span*.336,.718,-.065),(x+i1*span*.343,.911,-.042))
                # Belt and latch, armrest-side release and lower pocket.
                if getattr(self,'refit',None):
                    self.refit.lap_belt(a,x,span)
                else:
                    for side in (-1,1):
                        a.line('ash',.011,(x+side*span*.448,.486,-.044),(x+side*span*.109,.51,-.212))
                        a.box('chrome',(x+side*span*.099,.513,-.22),(.052,.014,.038))
                a.pad('bezel',(x,.53,.056),(span*.865,.182,.059),.024)
                a.box('cream',(x,.591,.088),(span*.656,.112,.007))
                a.box(s.accent,(x,.62,.093),(span*.594,.018,.004))
                if s.seat in ('net','quilt'):
                    for j in range(7):
                        a.line('edge',.002,(x+span*(j-3)*.106,.464,.096),(x+span*(j-3)*.122,.572,.096))
                else:a.pad('ash',(x,.516,.09),(span*.878,.124,.025),.01)
                a.box('edge',(x,.576,.098),(span*.89,.012,.014))
                self.seatback(a,x,span,backtop)
        allz=[self.z0+j*pitch for j in range(s.rows)]
        self.seat_trays(a,allz)

    def seatback(self,a,x,span,backtop):
        self.refit.upholstery(self,a,x,span,backtop)
        if self.id=='b736':
            # Small, almost square IFE inset, not the later wide assembly.
            a.pad('ash',(x,1.008,.111),(.241,.192,.03),.019)
            a.pad('bezel',(x,1.014,.131),(.196,.157,.014),.011)
            a.box('sea',(x,1.014,.139),(.171,.127,.005))
            for i in range(4):
                a.box('alloy',(x-.041+i*.025,.924,.129),(.019,.008,.006))
            return
        if self.s.ife:
            a.pad('bezel',(x,1.003,.111),(span*.791,.178,.031),.014)
            a.pad('ink',(x,1.002,.129),(span*.739,.144,.004),.002)
            a.box('sea',(x,1.00,.132),(span*.726,.141,.001))
            a.box('skytrim',(x,1.003,.133),(span*.526,.005,.001))
            a.pin('cream',x+.07,1.003,.134,.009,.002)

    def seat_trays(self,a,allz):
        self.repeat(a,'Seat row',allz)
        self.tablez=allz[1]
        tw=min(.352,self.step-.091)
        def tray(b,x):
            b.pad('liner',(x,.777,.141),(tw,.234,.022),.022,2,.006)
            b.pad('pearl',(x,.777,.152),(tw-.035,.201,.005),.016,2)
            self.tray_fittings(b,x,tw)
            # Recessed cup circle on the passenger-facing surface once lowered.
            b.pin('edge',x+tw*.271,.812,.129,.039,-.004)
            b.pin('liner',x+tw*.271,.812,.124,.035,-.003)
            b.rod('alloy',(x-tw*.51,.653,.141),(x+tw*.51,.653,.141),.008)
        b=Parts()
        for sign,num,inner in self.seat_blocks():
            for i in range(num):
                if sign<0 and i==0:continue
                tray(b,inner+sign*self.step*(i+.5))
        self.repeat(b,'Stowed trays',allz)
        b=Parts()
        tray(b,self.demoX)
        self.repeat(b,'Aisle trays',allz[:1]+allz[2:])
        for v,f in b.groups.values():v[:]=[(x,y,z+self.tablez) for x,y,z in v]
        self.joint(b,'Tray table','table',(self.demoX,.653,self.tablez+.141),(1,0,0),pi/2)
        if getattr(self,'refit',None):
            return  # All seats already carry the support arms.
        # Fixed tray brackets stay outside the rotating hinge ends.
        b=Parts()
        for side in (-1,1):
            xx=self.demoX+side*(tw*.51+.008)
            b.line('alloy',.006,(xx,.607,.047),(xx,.652,.141))
        self.repeat(b,'Tray mounts',allz)

    def cabin(self):
        self.liner()
        self.monuments()
        self.overhead()
        self.seats()
        a=self.axis
        mid=self.start+self.dz*self.s.rows*.5
        self.view([a,1.398,self.start-.19],[a,1.196,mid+.63],77)
        self.view([a,1.441,self.end-.231],[a,1.208,mid-.57],74)
        self.view([self.demoX,1.01,self.tablez+self.dz-.135],
                  [self.demoX,.751,self.tablez+.205],76)
        self.view([a-.045,self.bottom+.087,self.binz+.202],
                  [self.binx-.15,self.bottom+.184,self.binz],77)
        self.view([self.w-.437,self.wy+.045,self.windowEye],
                  [self.w,self.wy,self.shadeZ],74)
        self.view([a,1.31,self.start+.151],[0,1.021,self.front],87)


if __name__=='__main__':
    out=ROOT/'models/interiors'
    out.mkdir(exist_ok=True)
    for k in sys.argv[1:] or FIT:
        data=Airliner(k).build()
        from thrust_narrow import fit as fit_thrust
        fit_thrust(k, data)
        import deck548
        deck548.fit(k,data)
        from deck549 import finish
        finish(k,data)
        from deck551 import finish as update_controls
        update_controls(k,data)
        from deck552 import finish as finish552
        finish552(k,data)
        (out/(k+'.json')).write_bytes(json.dumps(data,separators=(',',':')).encode())
        print(k,data['deck'],len(data['meshes']),len(data['rig']),data['seats'],flush=True)
