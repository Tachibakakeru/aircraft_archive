"""Sectional economy cabins. SI units in the web aircraft frame (+X fwd, +Y up).
The station and surface clearances describe our existing shells, not airline LOPAs.
See models/blender/passenger-cabins.md for sources and alternatives.
"""
from math import pi, cos, sin
import numpy as np
from airlift_equipment import Equipment, Kit, PALETTE, tr, unpack
from check_legacy_exports import LENGTH
from check_jet454 import JET_LENGTH
import cabin_decks as decks

L = LENGTH | JET_LENGTH | dict(e195=38.65,crj1000=39.13,cs100=34.9758,cs300=38.6893,a318=31.45,a319=33.84,
    a320=37.57,a319n=33.84,a320n=37.57,a321xlr=44.51,a332=58.82,a333=63.66,
    a342=59.42,a345=67.93,b772er=63.73,b77l=63.73,b77w=73.86)
# groups, usable shoulder width, crown height, bin sill, glazing width & height
CROSS={
 '220':('23',3.26,2.09,1.54,.29,.41),
 '320':('33',3.66,2.13,1.57,.24,.34),
 '330':('242',5.22,2.36,1.68,.28,.39),
 '340':('242',5.22,2.34,1.66,.28,.39),
 '350':('333',5.54,2.41,1.7,.31,.48),
 '737':('33',3.48,2.11,1.55,.25,.38),
 '767':('232',4.63,2.28,1.63,.27,.39),
 '777':('343',5.83,2.39,1.7,.28,.42),
 '787':('333',5.43,2.4,1.71,.31,.48),
 'E1':('22',2.72,1.97,1.48,.25,.36),
 'E2':('22',2.72,1.97,1.49,.27,.40),
 'CRJ':('22',2.43,1.84,1.43,.23,.33),
}
# type, forward section limit, floor, number of rows, illustrative pitch (in),
# seat finish, accent, seatback video, sculpted stowage
LAYOUT={
 'cs100':('220',10.91,3.14,4,31,'ink','denim',1,1),
 'cs300':('220',12.82,3.14,6,30,'graphite','lime',0,1),
 'a318':('320',9.47,3.33,3,31,'ink','wine',0,0),
 'a319':('320',10.73,3.33,4,30,'graphite','ochre',0,0),
 'a320':('320',12.12,3.33,6,30,'graphite','ochre',0,0),
 'a319n':('320',10.73,3.33,4,31,'ocean','mist',0,1),
 'a320n':('320',12.12,3.33,6,30,'ink','ochre',0,1),
 'a321xlr':('320',15.24,3.33,8,31,'graphite','wine',1,1),
 'a332':('330',-5.22,4.97,8,31,'ink','denim',1,0),
 'a333':('330',-6.07,4.97,9,31,'graphite','ochre',1,0),
 'a338':('330',-5.67,4.97,8,32,'ocean','sky',1,1),
 'a339':('330',-6.47,4.97,9,31,'graphite','lime',1,1),
 'a342':('340',-6.24,4.95,7,32,'ink','ochre',1,0),
 'a345':('340',-7.36,4.95,8,33,'lagoon','mist',1,0),
 'b772er':('777',22.53,5.20,8,32,'ink','mist',1,0),
 'b77l':('777',22.53,5.20,7,33,'graphite','ochre',1,0),
 'b77w':('777',-10.25,5.20,10,31,'lagoon','teal',1,0),
 'a343':('340',-6.24,4.95,9,31,'graphite','ochre',1,0),
 'a346':('340',-9.96,4.95,10,31,'graphite','mist',1,0),
 'a359':('350',-6.7,5.20,9,32,'slate','copper',1,1),
 'a35k':('350',-7.77,5.20,10,32,'lagoon','teal',1,1),
 'b736':('737',9.52,3.04,4,32,'ink','teal',0,0),
 'b737':('737',10.20,3.00,4,31,'denim','ochre',0,0),
 'b738':('737',13.12,3.00,5,31,'ocean','sky',0,0),
 'b739':('737',14.40,3.00,5,31,'ink','denim',0,1),
 'b37m':('737',11.13,3.00,4,31,'slate','teal',0,1),
 'b38m':('737',13.14,3.00,6,30,'ink','sky',0,1),
 'b39m':('737',14.44,3.00,7,31,'ink','denim',1,1),
 'b3xm':('737',15.28,3.00,8,30,'slate','copper',0,1),
 'b762':('767',16.65,4.48,6,32,'ocean','mist',0,0),
 'b763':('767',-4.97,4.48,8,31,'ink','denim',1,0),
 'b764':('767',-10.24,4.48,5,31,'ink','sky',1,1),
 'b772':('777',22.53,5.20,8,31,'ink','mist',1,0),
 'b773':('777',-10.67,5.20,9,32,'lagoon','teal',1,0),
 'b779':('777',-13.54,5.20,7,31,'ocean','sky',1,1),
 'b788':('787',-7.38,4.96,5,32,'lagoon','lime',1,1),
 'b789':('787',-10.31,4.96,5,31,'ink','teal',1,1),
 'b78x':('787',-13.06,4.96,5,32,'slate','copper',1,1),
 'e170':('E1',8.98,2.72,3,31,'ocean','mist',0,0),
 'e175':('E1',9.74,2.72,3,32,'ink','denim',0,0),
 'e195':('E1',12.23,2.69,6,30,'ink','mist',0,0),
 'crj1000':('CRJ',13.18,2.04,6,30,'ink','wine',0,1),
 'e190':('E1',11.52,2.69,5,31,'ink','mist',0,0),
 'e190e2':('E2',11.41,2.88,5,31,'lagoon','lime',0,1),
 'e195e2':('E2',13.92,2.88,8,30,'slate','sky',0,1),
 'crj700':('CRJ',9.97,2.04,4,31,'slate','denim',0,0),
 'crj900':('CRJ',11.92,2.04,5,31,'ink','wine',0,1),
}
L.update(decks.LENGTH)
CROSS.update(decks.CROSS)
LAYOUT.update(decks.LOWER)
PALETTE.update(rust=(.59,.143,.038),cream=(.87,.8,.62),pine=(.032,.187,.147),
    dcgold=(.79,.506,.09),dcnavy=(.026,.051,.105),dcwine=(.313,.022,.076),
    tweed=(.153,.18,.26),plum=(.19,.057,.123),leather=(.27,.098,.036),
    ink=(.027,.049,.105),denim=(.047,.158,.323),slate=(.104,.14,.205),
    ocean=(.045,.107,.18),lagoon=(.032,.149,.16),copper=(.72,.32,.12),wine=(.5,.034,.09),
    lime=(.59,.79,.045),graphite=(.074,.088,.106),sky=(.18,.52,.89),mist=(.52,.61,.69),
    ochre=(.96,.58,.04),carpet=(.051,.07,.097),liner=(.58,.64,.68),glass=(.34,.69,.93),
    daylight=(.8,.935,1.),cove=(.377,.75,1.),video=(.014,.062,.132),inlay=(.012,.025,.047))

class Cabin(Equipment):
    def __init__(self,k,m,upper=False):
        self.k=k
        self.m=m
        self.scale=12/L[k]
        self.parent=None
        self.fixed=m['parts']['fuselage']
        self.items,self.nodes,self.modes,self.views,self.replace,self.remove=[],[],[],[],[],[]
        self.piece=0
        self.upper=upper
        typ,self.front,self.floor,self.count,pitch,self.fabric,self.accent,self.video,self.modern=(decks.UPPER if upper else LAYOUT)[k]
        self.business=typ=='747U'
        self.retro=typ in ('707','727','DC10') or k.startswith('dc9')
        self.hat_rack=typ=='707' or k in ('dc91','dc92','dc9','dc94')
        self.bin_demo=k in decks.LOWER and not upper and not self.hat_rack
        self.bin_view=None
        self.typ=typ
        self.pitch=pitch*.0254
        short=k.startswith(('dh8','atr42','b721','b701','b702')) or k in ('e170','e175','crj100','crj200','bae146','b461','b463','rj70','rj85','rj100')
        # Match the separate on-board walkthrough. Its pair section has
        # a wider seat track and a longer transition row at the divider.
        self.pairs,_,transition=decks.MD_MIXED.get(k,((),0,0))
        origin=self.pairs[0] if self.pairs else 0
        self.stations=[t-origin for t in self.pairs]
        self.stations.extend(transition-origin+i*self.pitch
                             for i in range(self.count-len(self.pairs)))
        self.aft=self.front-self.stations[-1]-self.pitch-(.36 if short else 1.00)
        code,width,self.height,self.sill,self.ww,self.wh=CROSS[typ]
        self.layout='242' if k=='dc1010' else '333' if k in ('b773','b77l') else code
        if upper:self.layout={'b743':'23','b74s':'32'}.get(k,self.layout)
        self.half=width/2
        self.wide=len(code)==3
        self.compact=typ in ('E1','E2','CRJ','Q','ATR','747U')
        self.aisle=.50 if self.wide else .46 if typ!='CRJ' else .405
        margin=.154 if self.typ=='220' else .085 if k in ('e170','e175') else .06
        if k in ('crj100','crj200'):margin=.125
        if upper:margin=.14
        if typ in ('Q','ATR'):margin=.115
        if typ in ('DC9','ARJ','146','727','707'):margin=.117
        if upper and k in ('b743','b74s'):
            margin=.142
            self.aisle=.576
        self.cell=(width-2*margin-(len(code)-1)*self.aisle)/sum(map(int,self.layout))
        self.blocks=[]
        z=-self.half+margin
        for n in map(int,self.layout):
            b=z+n*self.cell
            self.blocks.append((z,b,n))
            z=b+self.aisle
        self.lanes=[b+self.aisle*.5 for a,b,n in self.blocks[:-1]]
        self.focus=self.blocks[0][1]-self.cell*.5
        self.first=self.front-(.81 if short else 1.44 if self.business else 1.20)
        self.shell()

    def shell(self):
        # Obtain the upper and lower limits from shell cross sections, not the
        # wing box or window surrounds. Leave daylight between liner and skin.
        if self.typ in decks.CURVES:
            y,self.r,self.w=decks.CURVES[self.typ]
            self.ym=y-self.floor
            return
        profiles=[]
        for item in self.fixed:
            if 'pressure shell' not in item['name'].lower():continue
            v=unpack(item)[0]/self.scale
            region=v[(v[:,0]>self.aft-.4)&(v[:,0]<self.front+.4)]
            if len(region):profiles.append(region)
        v=np.concatenate(profiles)
        y,z=v[:,1]-self.floor,np.abs(v[:,2])
        self.ym=(y.max()+y.min())*.5
        self.r=(y.max()-y.min())*.5
        self.w=z.max()-(.055 if self.typ=='220' else 0)
        self.height=min(self.height,self.ym+self.r-.095)
        if self.typ=='220': self.r-=.095;self.height-=.08
    def side(self,h):
        return min(self.half,self.w*np.sqrt(max(.0001,1-((h-self.ym)/self.r)**2))-.085)

    def liner(self):
        a=Kit()
        lo,hi=self.aft,self.front
        mid=(hi+lo)*.5
        span=hi-lo
        floor=self.floor
        def track(mat,y,z,w,h):
            a.box(mat,(mid,floor+y,z),(span,h,w))
        track('carpet',-.014,0,2*self.side(0),.028)
        for lane in self.lanes:
            for d in [-1,1]:
                track('mist',.002,lane+d*(self.aisle*.5-.026),.015,.004)
                track('inlay',.002,lane+d*(self.aisle*.5-.047),.014,.004)
        # Moulded side lining and crown. Keep the centre of the aisle clear.
        heights=np.linspace(0,self.height,28)
        radius=[self.side(y) for y in heights]
        for sign in [-1,1]:
            for j,(h0,h1) in enumerate(zip(heights,heights[1:])):
                a.loft('liner' if j<4 else 'ivory',
                       [[(x,floor+h,sign*(r+w)) for h,r,w in (
                           (h0,radius[j],.012),(h0,radius[j],0),
                           (h1,radius[j+1],0),(h1,radius[j+1],.012))]
                        for x in (lo,hi)])
        track('ivory',self.height+.007,0,radius[-1]*2,.014)
        for end,d in [(lo,1),(hi,-1)]:
            section=[(y,self.side(y)) for y in heights]
            a.loft('liner',[[(x,floor+y,z) for y,z in section+[(y,-r) for y,r in reversed(section)]] for x in (end,end-d*.016)])
            for z in self.lanes:
                height=self.height-.24
                # A curtained end to the illustrative section, with tie-backs.
                for i in range(16):
                    edge=1 if i>=8 else -1
                    u=z+(i-7.5)*.044
                    a.loft('navy' if i%2 else 'slate',[
                        [(end+d*(.04+dx),floor+h,u+edge*flare+dz) for dx,dz in ((-.012,-.025),(.012,-.024),(.012,.024),(-.012,.025))]
                        for h,flare in [(.025,.067),(.79,.124),(height-.06,0)]])
                a.box('steel',(end+d*.048,floor+height-.044,z),(.068,.049,.81))
                a.box('teal',(end+d*.044,floor+height+.033,z),(.025,.077,.27))
                a.box('lamp',(end+d*.061,floor+height+.033,z),(.01,.014,.18))
        # Windows follow each shell's own fuselage stations. Do not project
        # a repeated pitch across plug doors or missing window stations.
        self.windows=[]
        for e in self.fixed:
            if e['name'].split('.')[0] not in ('Cabin window pane','Passenger window','Passenger window pane'):continue
            v=unpack(e)[0]/self.scale
            x,y,z=(v.min(0)+v.max(0))*.5
            if not lo+.22<x<hi-.22:continue
            if self.k in decks.UPPER and not .5<y-floor<1.7:continue
            sign=1 if z>0 else -1
            y=np.clip(y-floor,.87,1.04)
            self.windows.append([x,y,sign])
        if self.typ=='ATR' and not self.windows:
            # FlightGear's texture contains the windows. Approximate stations
            # along the constant section, clear of the forward hold.
            self.windows=[(x,.99,d) for d in (-1,1) for x in np.arange(hi-.43,lo+.24,-.56)]
        assert {w[2] for w in self.windows}=={-1,1},self.k
        for x,y,sign in self.windows:
            def pane(mat,w,h,depth):
                rows=[]
                for inset,f in [(depth,1),(depth+.008,.966)]:
                    row=[]
                    for j in range(28):
                        t=2*pi*j/28
                        curve=lambda t:np.sign(t)*abs(t)**.71
                        dx,dy=w*.5*f*curve(cos(t)),h*.5*f*curve(sin(t))
                        row.append((x+dx,floor+y+dy,sign*(self.side(y+dy)-inset)))
                    rows.append(row)
                # Centre fan follows the curved wall even at a clipped shoulder.
                vs,fs=a.groups[mat]
                i=len(vs)
                vs.append((x,floor+y,sign*(self.side(y)-depth-.009)))
                vs.extend(rows[1])
                for j in range(28):
                    tri=(i,i+1+j,i+1+(j+1)%28)
                    fs.append(tri if sign<0 else tri[::-1])
            pane('mist',self.ww+.077,self.wh+.077,.008)
            pane('daylight',self.ww+.049,self.wh+.049,.016)
            pane('navy',self.ww+.012,self.wh+.012,.024)
            pane('glass',self.ww,self.wh,.032)
            if self.typ=='787':
                h=y-self.wh*.5-.076
                a.rod('navy',(x,floor+h,sign*(self.side(h)-.009)),(x,floor+h,sign*(self.side(h)-.02)),.026,16)
                a.box('sky',(x,floor+h,sign*(self.side(h)-.022)),(.03,.005,.005))
        self.add(a,'cabin lining')

    def stowage(self):
        a=Kit()
        lo,hi,y=self.aft,self.front,self.floor
        z0=self.side(self.sill)-.03
        bottom=self.sill
        rise=min(.42,self.height-bottom-.045)
        depth=min(z0-.31,.67 if self.compact else .86 if self.wide else .81)
        stations=np.linspace(lo+.04,hi-.04,max(4,round((hi-lo)/1.35)+1))
        for sign in (-1,1):
            # Lower passenger service strip, reading lenses and air vents.
            for i in range(self.count):
                x=self.first-self.stations[i]+.16
                z=sign*(z0-.39*depth)
                a.box('liner',(x,y+bottom-.014,z),(.404,.029,.178))
                for j in (-1,0,1):
                    for dz,mat in [(-.044,'steel'),(.044,'lamp')]:
                        a.rod(mat,(x+j*.104,y+bottom-.028,z+dz),(x+j*.104,y+bottom-.036,z+dz),.024,10)
            for index,(start,stop) in enumerate(zip(stations,stations[1:])):
                if self.hat_rack or (sign==-1 and self.bin_demo and index==len(stations)-3):
                    self.shelf(a,start,stop,z0,depth,bottom,rise,sign)
                    continue
                # Different outlines for shelf doors and deeper pivot bins.
                profile=[(.96,.0),(.29,.0),(.18,.07),(.087,.21),(.025,.4),(0,.63),(.02,.86),(.05,1),(.42,1)] if self.modern else [
                         (.96,0),(.30,0),(.235,.053),(.16,.18),(.0,.91),(.01,1),(.42,1)]
                curve=[(bottom+h*rise,min(z0-depth+u*depth,self.side(bottom+h*rise)-.035)) for u,h in profile]
                a.loft('ivory',[[(x,y+h,sign*z) for h,z in curve] for x in (start+.006,stop-.006)])
                m=(start+stop)/2
                h=bottom+.245*rise
                z=z0-depth+depth*(.069 if self.modern else .146)
                a.box('alloy',(m,y+h,sign*z),(.204,.052,.033))
                a.box('chrome',(m,y+h,sign*(z-.021)),(.167,.023,.016))
            edge=z0-depth+.07
            a.box('cove' if self.modern else 'lamp',((hi+lo)/2,y+bottom+rise+.006,sign*edge),
                  (hi-lo-.08,.014,.081))
            if self.wide:
                # Paired centre stowage along the crown, two open aisle channels.
                z=min(self.lanes[-1]-.33,.91)
                for start,stop in zip(stations,stations[1:]):
                    a.loft('ivory',[[(x,y+self.height+h,sign*b*z) for b,h in
                                    ((.01,-.072),(.02,-.375),(.66,-.375),(.83,-.34),(.96,-.265),(1,-.19),(1,-.05))]
                                   for x in (start+.006,stop-.006)])
                    a.box('steel',((start+stop)*.5,y+self.height-.288,sign*z*.94),(.202,.041,.028))
            else:
                a.box('liner',((lo+hi)*.5,y+self.height-.014,sign*.26),(hi-lo-.04,.026,.025))
        self.add(a,'overhead')

    def shelf(self,a,start,stop,z0,depth,bottom,rise,d):
        # The early 707 has open racks. The other sample shelves have one
        # top-hinged door, with its lower lip and handle on the same pivot.
        x=(stop+start)*.5
        span=stop-start-.052
        z=z0-depth
        h=self.floor+bottom
        opened=self.hat_rack
        edge=min(self.side(bottom+rise-.025)-.052,z+.72*depth)
        reach=edge-z
        low=min(self.side(bottom+.28)-.05-z,depth*.73)
        def plate(mat,dx,u,v,length,height,width):
            a.box(mat,(x+dx,h+u,d*(z+v)),(length,height,width))
        plate('liner',0,.021,low*.5+.065,span,.038,low-.070)
        if opened:
            plate('chrome',0,.062,.093,span,.049,.023)
        else:
            plate('ivory',0,rise-.016,reach*.5+.046,span,.022,reach-.068)
            a.loft('liner',[[(x+u,h+v,d*(z+b+dv)) for u,dv in
                ((-span*.5,0),(span*.5,0),(span*.5,.016),(-span*.5,.016))]
                for v,b in ((.037,low),(.269,low),(rise-.024,reach))])
        for end in (-1,1):
            plate('ivory',end*(span/2-.009),rise/2,reach*.5+.06,.018,rise-.02,reach-.08)
        # One rounded carry-on with two bands and a recessed handle.
        length=min(.49,span-.094)
        if not opened or d<0:
            width=min(.146,(low-.108)*.48)
            for mat,stations in [('leather' if opened else 'denim',(-.5,-.45,.45,.5)),
                                 ('brass' if opened else 'mist',(-.326,-.288)),
                                 ('brass' if opened else 'mist',(.288,.326))]:
                rows=[]
                for dx in stations:
                    r=(.88 if abs(dx)==.5 else 1) if len(stations)==4 else 1.02
                    ring=[]
                    for t in np.arange(20)*pi/10:
                        f=lambda v:np.sign(v)*abs(v)**.41
                        ring.append((x+length*dx,h+.153+.11*r*f(sin(t)),d*(z+.094+width*(1+r*f(cos(t))))))
                    rows.append(ring)
                a.loft(mat,rows)
            plate('rubber',0,.153,.085,.131,.027,.026)
        if not opened:
            lid=Kit()
            pivot=(x,h+rise-.041,d*z)
            self.hinge('bin','overhead_bin',pivot,axis=(1,0,0),angle=-1.51)
            # Extrude through the bend rather than triangulating a concave
            # end profile across the opening. The cheek pieces stay fixed.
            profile=[(.032,.079),(.051,.057),(.099,.034),(.159,.018),
                     (.26,.006),(.43,0),(.68,0),(.92,.009)]
            half=span*.5-.021
            lid.loft('ivory',[[(x+dx,h+u*rise,d*(z+v+dv)) for dx,dv in
                      ((-half,0),(half,0),(half,.016),(-half,.016))] for u,v in profile])
            for end in (-1,1):
                a.loft('ivory',[[(x+end*(span*.5+w),h+u*rise,d*(z+v+dv))
                      for w,dv in ((-.017,0),(0,0),(0,.052),(-.017,.052))] for u,v in profile])
                plate('steel',end*(half-.03),rise-.04,.060,.048,.045,.028)
            lid.box('steel',(x,h+.36*rise,d*(z-.006)),(.202,.055,.019))
            lid.box('chrome',(x,h+.36*rise,d*(z-.018)),(.168,.026,.014))
            self.add(lid,'bin door',self.nodes[-1])
        if d<0 and (not opened or stop>self.front-.1):
            self.bin_view=((x-.09,max(h-.45,self.floor+1.285),d*z+.96),(x,h+.145,d*(z+.094)))

    def classic_insert(self):
        # The independent scene and the portable cutaway share their seat
        # geometry. A deep 747-400 ottoman does not fit a 38-inch pitch.
        from arc_jumbo import upper_block, lounge_settee, transfer, Parts
        kit=Kit()
        def install(item,x):
            transfer(kit,item,lambda u,v,w:(x-w,self.floor+v,u))
        if self.k=='b741':
            for side in (-1,1):
                a=Parts()
                lounge_settee(a,side,0)
                install(a,self.front-.014)
            self.add(kit,'lounge')
            return
        for side,n in zip((-1,1),self.layout):
            chair=upper_block(self.k,side,int(n))
            for dx in self.stations:install(chair,self.first-dx)
        self.add(kit,'upper seating')

    def seating(self):
        if self.upper and self.k in ('b741','b742','b743','b74s'):
            self.classic_insert()
            return
        a=Kit()
        floor=self.floor
        # A rounded, tapered upholstery section, progressing up the backrest.
        def pad(mat,x,z,sections):
            a.loft(mat,[[(x+dx+d*cs,floor+y,z+w*sn) for cs,sn in ring]
                        for y,dx,d,w in sections])
        ring=[(np.sign(cos(t))*abs(cos(t))**.46,np.sign(sin(t))*abs(sin(t))**.46)
              for t in np.arange(16)*pi/8]
        for row in range(self.count):
            x=self.first-self.stations[row]
            premier=row<len(self.pairs)
            cell=self.cell*1.25 if premier else self.cell
            blocks=[(self.blocks[0][0],-self.aisle/2,2),
                    (self.aisle/2,self.blocks[-1][1],2)] if premier else self.blocks
            for left,right,n in blocks:
                for u in (left+.133,right-.133):
                    a.line('alloy',.022,(x-.043,floor+.029,u),(x+.098,floor+.373,u),(x+.32,floor+.367,u),(x+.35,floor+.029,u))
                    a.box('steel',(x+.152,floor+.014,u),(.481,.028,.059))
                a.box('alloy',(x+.177,floor+.352,(left+right)*.5),(.344,.053,right-left-.052))
                for j in range(n+1):
                    z=left+j*cell
                    pad('alloy',x,z,[(.385,.034,.06,.017),(.6,.057,.071,.017)])
                    pad('mist',x,z,[(.587,.164,.19,.022),(.607,.169,.216,.024),(.639,.164,.214,.024),(.646,.164,.20,.018)])
                for j in range(n):
                    z=left+(j+.5)*cell
                    w=cell*.5-.027
                    pad(self.fabric,x,z,[(.377,.209,.207,w-.014),(.405,.214,.227,w),
                                        (.468,.22,.226,w),(.485,.22,.202,w-.012)])
                    for sign in (-1,1):
                        a.loft('rubber',[[(x+dx,floor+.489+h,z+sign*dz) for dx,h in ((u-.02,0),(u+.02,0),(u+.02,.006),(u-.02,.006))]
                                         for u,dz in [(.056,w-.022),(.203,.042)]])
                        a.box('chrome',(x+.202,floor+.498,z+sign*.037),(.05,.012,.032))
                    cap=min(w*.77,self.side(1.186)-abs(z)-.06)
                    shoulder=min(w-.017,self.side(1.055)-abs(z)-.066)
                    pad('steel',x,z,[(.419,-.008,.044,w-.023),(.57,-.017,.048,w-.01),
                                     (.86,-.047,.046,w-.015),(1.023,-.066,.042,shoulder),
                                     (1.12,-.078,.035,cap),(1.147,-.078,.021,cap*.9)])
                    pad(self.fabric,x,z,[(.467,.045,.046,w-.02),(.563,.04,.069,w),
                                         (.70,.022,.063,w),(.89,-.003,.056,w-.005),
                                         (1.01,-.023,.05,shoulder),(1.081,-.032,.038,min(cap,shoulder))])
                    pad(self.accent,x,z,[(1.004,-.031,.041,shoulder*.94),
                                        (1.04,-.032,.057,shoulder*.93),(1.121,-.054,.057,cap),
                                        (1.159,-.062,.033,cap*.92),(1.164,-.062,.022,cap*.81)])
                    if self.k in ('dc1010','dc1040'):
                        # Keep the colours and inset width of the independent cabin.
                        pw=self.k=='dc1040'
                        pad('ivory' if pw else 'cream',x,z,[
                            (1.032,.023,.006,.51*w),(1.044,.027,.007,.52*w),
                            (1.114,.006,.007,.52*w),(1.139,-.004,.007,.52*w),
                            (1.159,-.027,.007,.51*w)])
                        for side in (-1,1):
                            pad(self.accent,x,z+side*.654*w,[
                                (1.016,.002,.016,.018),(1.042,.01,.031,.029),
                                (1.11,-.005,.024,.029),(1.134,-.022,.014,.015)])
                    elif self.wide or self.modern or premier:
                        pad(self.fabric,x,z,[(1.031,.016,.014,cap*.83),(1.052,.022,.021,cap*.84),
                                            (1.134,.002,.019,cap*.81),(1.14,-.003,.015,cap*.76)])
                    # Literature pocket, tray latch, seatback or device holder.
                    a.box('slate',(x-.083,floor+.496,z),(.031,.136,.337))
                    a.box('mist',(x-.098,floor+.561,z),(.012,.014,.341))
                    a.box('ivory',(x-.082,floor+.568,z),(.007,.056,.136))
                    a.box('steel',(x-.118,floor+.884,z),(.02,.023,.065))
                    if self.business:
                        # Wide upper-deck pairs with a central console,
                        # separate ottoman and high privacy wings.
                        pad('slate',x,z,[(.045,1.02,.161,.19),(.33,1.02,.161,.19),(.402,1.02,.149,.18)])
                        pad(self.fabric,x,z,[(.4,1.02,.162,.18),(.458,1.02,.153,.17)])
                        a.box('liner',(x-.119,floor+.793,z),(.038,.58,.55))
                        a.box('steel',(x+.19,floor+.52,z-w+.025),(.54,.275,.101))
                        a.box('ivory',(x+.19,floor+.664,z-w+.025),(.54,.018,.104))
                    if self.retro or self.k in ('md81','md83'):
                        # Period antimacassar and piping instead of a tablet cradle.
                        pad('cream',x,z,[(1.037,-.04,.065,cap*.81),(1.108,-.047,.068,cap*.83),(1.169,-.062,.032,cap*.74)])
                    elif self.video:
                        a.box('inlay',(x-.118,floor+.997,z),(.03,.18,.298))
                        a.box('video',(x-.135,floor+1.00,z),(.007,.147,.264))
                        a.box('sky',(x-.14,floor+.945,z),(.004,.006,.233))
                        a.box('mist',(x-.14,floor+1.046,z+.061),(.004,.009,.113))
                        for j in range(3):
                            a.box(['denim','teal','copper'][j],(x-.14,floor+.989,z+(j-1)*.08),(.004,.048,.068))
                    else:
                        a.box('slate',(x-.117,floor+.98,z),(.021,.114,.247))
                        a.box('mist',(x-.132,floor+.935,z),(.023,.019,.246))
                    # The port block's aisle seat is the physical demo tray.
                    moving=not self.upper and row==(0 if self.count==2 else len(self.pairs)+1) and abs(z-self.focus)<.001
                    tray=Kit() if moving else a
                    u=x-.145
                    if moving:
                        self.hinge('tray','tray',(u,floor+.619,z),angle=pi/2)
                        self.pivot=(u,floor+.619,z)
                    tray.box('liner',(u,floor+.744,z),(.021,.245,.353))
                    tray.box('ivory',(u+.011,floor+.744,z),(.002,.224,.332))
                    tray.rod('mist',(u+.012,floor+.788,z+.106),(u+.014,floor+.788,z+.106),.037,18)
                    for side in [-1,1]:
                        a.box('steel',(x-.104,floor+.616,z+side*.184),(.107,.03,.014))
                    if moving:self.add(tray,'folding table',self.nodes[-1])
        self.add(a,'economy')

    def fit(self):
        if self.m['meta'].get('cabinSection') or self.m['meta'].get('equipmentViews'):
            raise ValueError('Rebuild from the airframe before the cabin pass')
        self.control('tray','示範座位餐桌','Seat tray','座席テーブル')
        if self.bin_demo:self.control('overhead_bin','頭頂行李櫃','Overhead bin','頭上の荷物棚')
        self.liner()
        self.stowage()
        self.seating()
        # Derive the orbit target from the desired eye point in metres.
        def camera(label,eye,target):
            dx,dy,dz=np.subtract(eye,target)
            r=np.linalg.norm([dx,dy,dz])
            self.view(*label,target,[float(np.arctan2(dz,dx)),float(np.arccos(dy/r)),float(r*self.scale)])
        y=self.floor
        z=self.lanes[0]
        camera(('走道向後','Aisle facing aft','通路から後方'),(self.front-.12,y+1.37,z),(self.aft+1,y+1.096,z*.62))
        camera(('走道向前','Aisle facing forward','通路から前方'),(self.aft+.18,y+1.39,z),(self.front-1,y+1.10,z))
        camera(('靠窗座椅','Window seats','窓側の座席'),(self.first-.58,y+1.29,self.lanes[-1]+.05),
               (self.first-self.pitch*1.6,y+.785,-self.half+.43))
        # The tray lies within arm's reach. Allow close focus in this view.
        x,h,z=self.pivot
        camera(('椅背餐桌','Seat tray','座席テーブル'),(x-.545,y+1.076,z+.10),(x-.093,y+.774,z))
        self.m['meta'].update(cabinSection=dict(layout=self.layout,rows=self.count,
                  pitch=LAYOUT[self.k][4],video=bool(self.video),lamps=self.coord((x-.19,y+1.47,z))),
                  equipmentViews=self.views)
        config=self.m['meta']['cabinSection']
        if self.pairs:
            config.update(rowLayouts=['22']*len(self.pairs)+[self.layout]*(self.count-len(self.pairs)),
                          rowStations=self.stations)
        if self.bin_view:
            if self.bin_demo:
                camera(('行李櫃','Overhead bin','手荷物棚'),*self.bin_view)
                config['bin']=True
            else:
                camera(('開放行李架','Hat rack','開放式の棚'),*self.bin_view)
        if self.k in decks.UPPER:
            upper=Cabin(self.k,self.m,True)
            upper.piece=10
            upper.liner()
            upper.stowage()
            upper.seating()
            self.items.extend(upper.items)
            y=upper.floor
            z=upper.lanes[0]
            camera(('上層走道','Upper aisle','上階通路'),(upper.front-.22,y+1.39,z),(upper.aft+.5,y+.96,z*.76))
            camera(('上層座椅','Upper seats','上階座席'),(upper.first-.74,y+1.24,upper.lanes[-1]+.075),
                   (upper.first-1.36*upper.pitch,y+.72,-upper.half+.47))
            config['upper']=dict(layout=upper.layout,rows=upper.count,pitch=decks.UPPER[self.k][4])
            if self.k=='b741':config['upper']=dict(layout='lounge',rows=4,pitch=28.78)
        if self.k in decks.LOWER:
            for item,joint in self.items:
                if joint is None:item['interior']=True
        return self
