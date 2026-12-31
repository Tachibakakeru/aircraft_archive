"""Continuous light-aircraft interiors. Metres, X right, Y up, -Z forward.
The proportions below describe one equipment fit, not certification data.
See models/blender/light-interiors.md for the reference and limits of each.
"""
import json
import sys
from math import cos, sin, pi
from typing import NamedTuple
from executive_interiors import Parts, Interior, ROOT, arc
import light_detail as detail


class Fit(NamedTuple):
    width: float
    height: float
    # Aft limit of the visible furnished space relative to the front crew.
    end: float
    deck: str
    suite: str
    screen: str
    engines: int
    power: str
    trim: str
    rows: tuple  # z, seats. Negative count = rear-facing seats.
    windows: int
    opening: float
    posts: float
    rake: float
    style: str


NX = 'Garmin G1000 NXi'
G3 = 'Garmin G3000'
SR = 'Perspective Touch+'
KA = 'Pro Line Fusion'
FITS = {
    'c172': Fit(1,1.22,1.94,'sky',NX,'pair',1,'TR','ash',((.94,2),),2,.40,.37,.285,'cloth'),
    'c182': Fit(1.07,1.23,2.03,'skylane',NX,'pair',1,'TPR','silk',((.98,2),),2,.43,.40,.31,'leather'),
    'c182t': Fit(1.07,1.23,2.03,'skylane',NX,'pair',1,'TPR','bone',((.98,2),),2,.43,.40,.31,'leather'),
    'c206': Fit(1.08,1.26,2.46,'station',NX,'pair',1,'TPR','bone',((.94,2),(1.73,2)),3,.49,.415,.296,'leather'),
    'c208': Fit(1.63,1.37,3.88,'van',NX,'three',1,'TPC','sand',((.92,2),(1.68,2),(2.44,2),(3.20,2)),5,.54,.56,.324,'utility'),
    'c208b': Fit(1.63,1.37,5.10,'van',NX,'three',1,'TPC','camel',((1.02,-2),(2.34,2),(3.19,2),(4.08,2)),7,.52,.56,.324,'lounge'),
    'bonanza': Fit(1.07,1.27,2.72,'beech',NX,'pair',1,'TPR','sand',((.76,-2),(2.02,2)),3,.51,.39,.32,'leather'),
    'baron': Fit(1.07,1.27,2.76,'beech',NX,'pair',2,'TPR','bone',((.78,-2),(2.06,2)),3,.54,.39,.32,'leather'),
    'kingair260': Fit(1.37,1.45,5.08,'king',KA,'fusion',2,'TPC','sand',((1.12,1),(2,-2),(3.35,2),(4.22,2)),6,.365,.465,.262,'club'),
    'kingair360': Fit(1.37,1.45,5.94,'king',KA,'fusion',2,'TPC','silk',((1.01,-2),(2.38,2),(3.24,-2),(4.61,2)),8,.366,.465,.262,'club'),
    'kingair360er': Fit(1.37,1.45,5.94,'king',KA,'fusion',2,'TPC','ash',tuple((.92+i*.736,2 if i<6 else 1) for i in range(7)),8,.366,.465,.262,'utility'),
    'm700': Fit(1.25,1.19,2.96,'malibu',G3,'touch',1,'TC','silk',((.86,-2),(2.15,2)),3,.43,.454,.347,'club'),
    'm500': Fit(1.25,1.19,2.96,'malibu',NX,'three',1,'TC','sand',((.86,-2),(2.15,2)),3,.43,.454,.347,'club'),
    'm350': Fit(1.25,1.19,2.96,'malibu',NX,'three',1,'TPR','camel',((.86,-2),(2.15,2)),3,.43,.454,.347,'club'),
    'archerlx': Fit(1.07,1.24,1.79,'pa28',NX,'pair',1,'TR','bone',((.94,2),),2,.46,.394,.287,'cloth'),
    'archerdx': Fit(1.07,1.24,1.79,'pa28',NX,'pair',1,'T','silk',((.94,2),),2,.46,.394,.287,'cloth'),
    'pilot100i': Fit(1.07,1.24,1.79,'pa28','G3X Touch + G5','solo',1,'TR','ash',((.94,1),),2,.46,.394,.287,'observer'),
    'seminole': Fit(1.07,1.24,1.83,'pa44',NX,'pair',2,'TPR','bone',((.96,2),),2,.47,.401,.292,'cloth'),
    'sr20': Fit(1.24,1.27,1.94,'cirrus',SR,'wide',1,'TR','ash',((.96,3),),2,.52,.477,.426,'sport'),
    'sr22': Fit(1.24,1.27,1.94,'cirrus',SR,'wide',1,'TR','camel',((.96,3),),2,.52,.477,.426,'sport'),
    'sr22t': Fit(1.24,1.27,1.94,'cirrus',SR,'wide',1,'TR','silk',((.96,3),),2,.52,.477,.426,'sport'),
    'da40': Fit(1.12,1.15,1.77,'diamond',NX,'pair',1,'T','sand',((.92,2),),2,.46,.41,.434,'bucket'),
    'da42': Fit(1.12,1.15,1.82,'diamond',NX,'pair',2,'T','ash',((.95,2),),2,.49,.42,.46,'bucket'),
    'da50': Fit(1.27,1.23,2.04,'diamond',NX,'pair',1,'T','camel',((1.01,3),),2,.58,.48,.48,'bucket'),
    'da62': Fit(1.27,1.23,2.67,'diamond',NX,'pair',2,'T','bone',((.97,3),(1.77,2)),3,.51,.485,.46,'bucket'),
    'tbm910': Fit(1.21,1.22,3.18,'tbm',NX,'three',1,'T','ash',((.88,-2),(2.22,2)),4,.455,.444,.352,'lounge'),
    'tbm960': Fit(1.21,1.22,3.18,'tbm',G3,'touch',1,'T','bone',((.88,-2),(2.22,2)),4,.455,.444,.352,'lounge'),
    'kodiak100': Fit(1.37,1.45,3.96,'kodiak',NX,'three',1,'TPC','sand',tuple((1+i*.785,2) for i in range(4)),4,.628,.481,.273,'utility'),
    'kodiak900': Fit(1.37,1.45,4.94,'kodiak9',NX,'three',1,'TPC','ash',tuple((1.13+i*.911,2) for i in range(4)),5,.629,.481,.273,'leather'),
    'pc12pro': Fit(1.52,1.47,5.16,'pilatus','G3000 PRIME','touch',1,'T','silk',((1.24,-2),(2.73,2),(3.78,2)),6,.44,.533,.286,'lounge'),
}


class Light(Interior):
    def __init__(self, k):
        self.id=k
        self.s=s=FITS[k]
        self.meshes, self.displays, self.views, self.rig, self.ports=[],[],[],[],[]
        self.w=s.width*.5
        self.h=s.height
        self.cap=s.height*.677
        self.crew=min(self.w*.514,.395)
        self.eye=s.height*.808
        self.push=s.deck in ('sky','skylane','station')
        self.ctrl={'cirrus':'side yoke','diamond':'stick'}.get(s.deck,'yoke')
        self.wood=s.style in ('club','lounge')
        self.gear=any(c['id']=='gear' for c in json.loads((ROOT/'models'/(k+'.json')).read_bytes())['controls'])

    def build(self):
        s=self.s
        self.shell()
        self.instruments()
        self.controls()
        self.cabin()
        self.angles()
        self.pedal_views()
        equipment=json.loads((ROOT/'data'/(self.id+'.json')).read_bytes())
        engine=equipment['specifications']['發動機'][0][1].split(' (')[0].split(' /')[0].split()[-1]
        return dict(engine=engine,format=2,id=self.id,light=True,units='m',width=s.width,height=s.height,
                    seats=sum(abs(n) for _,n in s.rows),suite=s.suite,deck=s.deck,gear=self.gear,
                    engineType=s.power,engines=s.engines,controller=self.ctrl,stick=self.ctrl!='yoke',
                    rig=self.rig,ports=self.ports,displays=self.displays,meshes=self.meshes,views=self.views)

    def shell(self):
        s,w,h,c=self.s,self.w,self.h,self.cap
        a=Parts()
        z0=-.88
        z1=s.end
        length=z1-z0
        mid=(z1+z0)/2
        a.box('suede',(0,-.018,mid),(2*w,.036,length))
        detail.bulkhead(self,a)
        a.pad('charcoal',(0,c*.46,-.821),(1.76*w,c,.147),.129)
        a.pad('charcoal',(0,c-.08,-.68),(1.78*w,.141,.26),.067,1,.027)
        bubble=s.deck in ('cirrus','diamond')
        start=-.85+s.rake
        a.pad('shell',(0,h+.021,(z1+start)/2),(w*1.66,.063,z1-start+.058),.124,1,.022)
        a.pad('bone',(0,h-.01,mid+.25),(w*.901,.027,length-.52),.142,1)
        if s.deck in ('pa28','pa44','malibu','pilatus','king','tbm') or self.id in ('baron','da50','da62'):
            a.line('charcoal',.016,(0,c,-.86),(0,h-.049,start))
        # Windscreen perimeter, inclined A posts, brow and glare shield.
        for sign in (-1,1):
            lower=(sign*s.posts,c-.018,-.74)
            upper=(sign*(s.posts-.039),h-.061,start+.056)
            for mat,r,dx in [('charcoal',.031,0),('shell',.023,.018)]:
                a.line(mat,r,(lower[0]-sign*dx,lower[1],lower[2]),
                       (upper[0]-sign*dx,upper[1],upper[2]),(0,h-.047,start))
            a.line('charcoal',.032,(0,c,-.861),lower,(sign*w,c-.098,-.38))
            a.line('bone',.035,upper,(sign*(w-.081),h-.099,-.224),(sign*(w-.081),h-.099,z1))
            def cove(t,z,r):
                return (sign*(w-.18+r*cos(t)),h-.183+r*sin(t),z)
            roof=[i*pi/40 for i in range(21)]
            # A single concave cap fans across the open quarter-round and
            # presents its back face to the pilot. Join the two rings in strips.
            a.loft('shell',[[cove(t,z,r) for z,r in
                             ((start+.08,.18),(start+.08,.202),(z1,.202),(z1,.18))]
                            for t in roof])
            # Pilot door edge, sill, latch and arm ledge.
            base=c-(.153 if bubble else .103)
            a.pad('shell',(sign*(w+.016),base/2,mid),(.055,base,length),.065,0)
            sill_r=.016 if self.id in ('da50','da62') else .023
            a.pad('charcoal',(sign*(w-.021),base-.022,-.02),(.061,.049,1.12),sill_r,0)
            a.pad('ash',(sign*(w-.029),base*.46,.024),(.049,base*.67,.712),.114,0)
            a.rod('alloy',(sign*(w-.068),base-.09,.105),(sign*(w-.068),base-.09,.222),.009)
            a.line('shell',.041,(sign*w,base,-.43),lower)
            a.line('ash',.038,(sign*w,base,.51),(sign*(w-.025),h-.132,.46))
            if s.deck in ('van','king','kodiak','kodiak9','pilatus'):
                a.line('charcoal',.014,(sign*w,base,-.256),(sign*(w-.08),h-.112,-.27))
            if bubble:
                a.line('charcoal',.015,(sign*(w-.034),h-.139,.46),(sign*(w-.165),h-.037,.47),(0,h-.036,.47))
            detail.footwell(self,a,sign)
        self.save(a,'Forward shell')
        self.glazing(base)
        self.overhead()


    def glazing(self,base):
        a=Parts()
        s,w,h=self.s,self.w,self.h
        # A single swept opening under the aft canopy. The Skyhawk and
        # Skylane instead have a side pane plus an across-fuselage rear light.
        narrow=self.id in ('c172','c182','c182t','da40','da42','da50','sr20','sr22','sr22t')
        windows=1 if narrow else 2 if self.id=='da62' else s.windows
        step=(s.end-.50)/windows
        oval=s.deck=='king'
        # Corresponding rays on a rectangular side plate and rounded aperture
        # produce a hollow panel with a real reveal, including the four corners.
        bottom=base-.038
        top=h-.121
        y=(bottom+top)*.5
        bw=min(step-.085,s.opening)
        if narrow:bw=min(step-.33,.78 if s.deck in ('cirrus','diamond') else .68)
        bh=min(top-bottom-.072,bw if oval else s.opening*.82)
        r=min(bw,bh)*(.498 if oval else .36 if s.deck in ('cirrus','malibu','diamond','tbm','pilatus') else .185)
        for sign in (-1,1):
            for i in range(windows):
                z=.50+(i+.5)*step
                centre=.58+bw*.5 if narrow else z
                self.ports.append((sign*(w-.109),y,centre))
                def contour(W,H,R,depth):
                    outer=W>step
                    swept=s.deck in ('cirrus','diamond') and i==windows-1
                    ring=[]
                    for u,v in arc(W,H,R,10):
                        t=(u/bw+.5)
                        if not outer:
                            if swept:
                                v*=1-(.41 if s.deck=='diamond' else .34)*t
                                v+=.032*t
                            if s.deck in ('sky','skylane','pa28','pa44','station') and i==windows-1:
                                u-=t*.341*v
                            if s.deck=='malibu':
                                u+=.13*v
                        ring.append((sign*(w+depth),y+v,(z if outer else centre)+u))
                    return ring
                frame=[contour(step+.001,top-bottom,.001,.02),contour(bw+.038,bh+.038,r+.019,-.009),
                       contour(bw,bh,r,-.027),contour(bw-.012,bh-.012,r-.006,.027)]
                # Share normals around each lip, with no internal end caps at
                # segment boundaries. Flat outer panels must not shade like pleats.
                for d,mat in enumerate(['bone','ash','charcoal']):
                    out,inner=frame[d:d+2]
                    vs,fs=a.groups[mat]
                    offset=len(vs)
                    vs.extend(out)
                    vs.extend(inner)
                    n=len(out)
                    for j in range(n):
                        u=offset+j
                        v=offset+(j+1)%n
                        for face in ((u,v,v+n),(u,v+n,u+n)):
                            fs.append(face if sign>0 else face[::-1])
                detail.reveal(self,a,sign,centre,bw,bh,r,y,i,base)
                a.pad('shell',(sign*(w-.033),base*.49,z),(.054,base*.89,step-.003),.056,0)
                a.pad('walnut' if self.wood else 'ash',(sign*(w-.04),base-.025,z),(.089,.047,step-.002),.019,0)
                if self.wood:
                    a.pin('chrome',sign*(w-.061),base,z,.034,.003,1)
                    a.pin('ink',sign*(w-.061),base+.003,z,.029,.002,1)
                if s.style=='utility':
                    a.box('zinc',(sign*(w-.064),.232,z),(.009,.035,step))
                    for j in range(6):
                        a.pin('ink',sign*(w-.069),.232,z+step*(j-2.5)/6,.009,-sign*.003,0)
        self.save(a,'Sidewall')

    def overhead(self):
        h,w,s=self.h,self.w,self.s
        a=Parts()
        if s.deck=='cirrus':
            a.pad('charcoal',(0,h-.036,.329),(.239,.05,.159),.053,1)
            a.pad('red',(0,h-.065,.343),(.139,.023,.082),.021,1)
            a.pad('charcoal',(0,h-.038,-.103),(.111,.042,.151),.026,1)
            a.pin('chrome',0,h-.059,-.101,.034,-.005,1)
            a.pin('red',0,h-.064,-.101,.026,-.008,1)
        if s.deck in ('tbm','king','malibu','pilatus','pa28','pa44'):
            a.pad('bezel',(0,h-.041,-.093),(.259,.037,.34),.043,1)
            for i in range(4):
                for j in range(6):
                    x=(j-2.5)*.039
                    z=-.213+i*.069
                    a.pin('alloy',x,h-.06,z,.007,-.023,1)
                    a.box('fog',(x,h-.061,z-.016),(.021,.003,.004))
        if s.style in ('club','utility','lounge','leather'):
            for side in (-1,1):
                x=side*self.w*.62
                mid=(s.end+.53)*.5
                a.pad('edge',(x,h-.017,mid),(.073,.027,s.end-.56),.009,1)
                a.box('cream',(x,h-.032,mid),(.022,.006,s.end-.648))
        # Paired reading lamps plus swivel diffuser over the first rear row.
        self.vent_z=(s.rows[0][0]+.48 if s.rows[0][1]<0 else .63)
        self.vent_x=-w*.48
        for side in [-1,1]:
            for z in [self.vent_z]+[row[0] for row in s.rows[1:]]:
                x=-side*self.vent_x
                a.pad('ash',(x,h-.026,z),(.161,.043,.26),.062,1)
                a.pin('chrome',x,h-.046,z+.069,.037,-.01,1)
                a.pin('lamp',x,h-.056,z+.069,.031,-.002,1)
                a.pin('charcoal',x,h-.047,z-.036,.052,-.008,1)
                b=Parts() if z==self.vent_z else a
                b.pin('chrome',x,h-.074,z-.036,.036,-.019,1)
                b.pin('bezel',x,h-.093,z-.036,.029,-.003,1)
                for i in range(-2,3):
                    b.box('zinc',(x+.009*i,h-.097,z-.036),(.004,.004,.045-.004*abs(i)))
                if b!=a:
                    self.joint(b,'Air vent '+str(side),'vent',(x,h-.085,z-.036),(1,0,0),.50)
        detail.roof_fit(self,a)
        self.save(a,'Headliner')

    def switchgear(self,a,W,c):
        """Lower bus and panel returns. Keep the yoke shafts and verniers clear."""
        s=self.s
        # Narrow Cessna vent slots, wide turboprop switch bank and PA-28 stack.
        for side in [-1,1]:
            x=side*(W-.047)
            a.pad('charcoal',(x,c-.102,-.472),(.057,.067,.069),.012)
            a.box('fog',(x,c-.064,-.435),(.039,.003,.008))
            a.pad('bay',(side*(W-.023),c-.247,-.467),(.039,.049,.057),.013)
            a.pin('zinc',side*(W-.022),c-.246,-.441,.014,.01)
            # Curved shoulder covering the narrowing between the firewall
            # and the pilot sill, rather than a gap below the side window.
            a.loft('charcoal',[
                [(side*width,.018,z),(side*width,c-.146,z),(side*width*.63,c-.08,z),
                 (side*width*.30,c-.145,z),(side*width*.30,.018,z)]
                for width,z in [(self.w,-.71),(self.w,-.53)]])
            if s.deck in ('king','van','kodiak','kodiak9','pilatus','tbm','malibu'):
                count=8 if s.deck=='king' else 6
                for j in range(count):
                    xx=side*(W-.111-j*.032)
                    a.pad('charcoal',(xx,c-.267,-.478),(.028,.061,.019),.005)
                    a.box('grey',(xx,c-.266,-.461),(.019,.026,.018))
                    a.box('ivory',(xx,c-.252,-.451),(.014,.003,.002))
                    a.box('amber' if j==1 else 'fog',(xx,c-.285,-.465),(.014,.003,.004))
            elif self.id not in ('da50','da62'):
                xx=side*(W-.137)
                for i in range(6):
                    x1=xx+(i-2.5)*.023
                    a.box('charcoal',(x1,c-.262,-.477),(.022,.041,.025))
                    a.pin('chrome',x1,c-.262,-.466,.006,.018)
                    a.box('ivory',(x1,c-.242,-.465),(.012,.002,.003))
            if s.deck=='king':
                for j in range(5):
                    x1=side*(self.w-.072)
                    a.pad('bezel',(x1,c-.17,-.367+j*.055),(.03,.328,.055),.007,0)
                    for i in range(8):
                        a.pin('grey',x1,c-.295+i*.036,-.367+j*.055,.009,-side*.028,0)
        if s.deck in ('sky','station','skylane','pa28','pa44','beech') or self.id in ('da40','da42'):
            # Separate engine and fuel switches either side of the standby instrument.
            for j in range(5 if s.engines==1 else 7):
                x=-.192+j*.021
                a.pad('red' if j<2 else 'bezel',(x,c-.32,-.472),(.02,.036,.032),.004)
                a.box('cream',(x,c-.307,-.455),(.01,.002,.002))
        if s.deck in ('king','pilatus','kodiak9','tbm','malibu','van','kodiak') and s.screen!='touch':
            for i in range(2):
                for j in range(5):
                    x=(j-2)*.023
                    a.box('bezel',(x,c-.335-i*.036,-.472),(.02,.024,.046))
                    a.box('cyan' if i else 'ivory',(x,c-.333-i*.036,-.448),(.011,.003,.002))
        if s.deck=='diamond':
            # A padded inboard sill and small canopy release catches.
            for side in (-1,1):
                a.pad('red',(side*(self.w-.048),c-.130,.28),(.027,.028,.096),.012,0)
        if s.deck in ('king','malibu','tbm','pilatus','van','kodiak','kodiak9'):
            for j in range(13):
                a.box('charcoal',((j-6)*.021,c-.048,-.461),(.019,.014,.022))
                a.box('fog',((j-6)*.021,c-.047,-.449),(.011,.002,.002))
        if s.deck=='kodiak':
            for i in [-1,1]:
                a.pin('grey',i*.133,c-.306,-.49,.016,.037)
        if s.deck in ('cirrus','diamond','pa28','pa44'):
            # Curved coaming over the pilot and copilot.
            # The upper instrument pod sits above the DA40/42 brow.
            # A tall arched lip here masks the lower part of the standby.
            rise=.019 if self.id in ('da40','da42') else .055
            a.loft('charcoal',[[(x,c-.017+rise*(1-(x/W)**4),z) for x in [W*(i/16-1) for i in range(33)]]
                                 +[(W,c-.025,z),(-W,c-.025,z)] for z in [-.674,-.439]])

    def instruments(self):
        s,w,c=self.s,self.w,self.cap
        a=Parts()
        # Individual panels have a keyed bezel and soft keys, touch panels a narrow rim.
        wide=s.screen in ('wide','touch','fusion')
        W=.905*w
        center=c-.157
        panelZ=-.489
        radius=.079 if s.deck in ('sky','skylane','station','pa28','pa44') else .043
        a.pad('bay',(0,c-.237,-.569),(2*W,.432,.158),radius,2,.014)
        a.pad('charcoal',(0,c-.018,-.59),(W*2+.038,.047,.295),.042,1,.013)
        a.pad('bezel',(0,c-.022,-.447),(W*2+.021,.044,.045),.018)
        def screen(kind,x,y,dx,dy,keys=True):
            self.display(a,kind,x,y,panelZ+.028,dx,dy)
            if keys:
                for i in range(10):
                    xx=x+dx*(i-4.5)*.093
                    a.box('charcoal',(xx,y-dy/2-.009,-.461),(.014,.008,.006))
                    a.box('cream',(xx,y-dy/2-.009,-.457),(.008,.0014,.001))
                for side in (-1,1):
                    xx=x+side*(dx/2+.017)
                    for i in (-1,1):
                        a.pin('bezel',xx,y+i*dy*.388,-.478,.013,.026)
                        a.pin('alloy',xx,y+i*dy*.388,-.452,.009,.004)
                    for j in range(5):
                        a.box('grey',(xx,y+(j-2)*dy*.103,-.466),(.013,.009,.018))
        if s.screen=='solo':
            screen('pfd',-self.crew,center,.232,.142,False)
            screen('standby',-.049,center+.054,.072,.066,False)
            screen('nav',-.049,center-.035,.108,.055,False)
            a.pad('charcoal',(.225,center,-.481),(.278,.171,.022),.018)
            a.pad('ash',(.225,center+.044,-.468),(.096,.023,.005),.004)
        elif s.screen in ('pair','wide'):
            dx=(.263 if self.id=='sr20' else .305) if wide else .212
            dy=.562*dx if wide else .15
            # Left offset on NXi trainers: right-hand instrument bay stays accessible.
            x0={'sky':-.244,'skylane':-.26,'station':-.262,'pa28':-.25,'pa44':-.252,
                'diamond':-self.crew+.029,'beech':-.239,'cirrus':-.193}[s.deck]
            new_diamond=self.id in ('da50','da62')
            step=.386 if wide else .368 if new_diamond else .297 if s.deck=='diamond' else .308
            screen('pfd',x0,center,dx,dy,not wide)
            screen('nav',x0+step,center,dx,dy,not wide)
            if wide:
                for side in (-1,1):screen('touch',side*.077,center-.159,.12,.082,False)
                # Safe Return is on the overhead console of G7+ aircraft.
            else:
                mid=x0+step/2
                if new_diamond:
                    # Between the two Garmin screens on the 50/62, not above the glare shield.
                    screen('standby',mid,center,.066,.053,False)
                    for side in (-1,1):
                        for j in range(3):
                            y=center+side*(.051+j*.013)
                            a.box('bezel',(mid,y,-.476),(.072,.012,.024))
                            for i in range(3):
                                a.box('fog',(mid+(i-1)*.022,y,-.462),(.014,.004,.004))
                else:
                    for i in range(10):
                        a.box('charcoal',(mid,center+(i-4.5)*.015,-.472),(.033,.012,.034))
                        a.box('green' if i%4==1 else 'fog',(mid,center+(i-4.5)*.015,-.454),(.016,.002,.002))
                if s.deck=='diamond':
                    # Right-hand breaker panel. Retain space for the side vent.
                    cols=8 if s.engines==2 else 6
                    start=x0+step+.147
                    pitch=(W-.094-start)/(cols-1)
                    for i in range(cols):
                        for j in range(6 if s.engines==2 else 5):
                            xx=start+pitch*i
                            yy=center-.063+.026*j
                            a.pin('bezel',xx,yy,-.491,.009,.019)
                            a.pin('grey',xx,yy,-.472,.005,.004)
                            a.box('ivory',(xx,yy+.011,-.489),(.011,.002,.003))
                    if new_diamond:
                        a.pad('charcoal',(mid,c+.04,-.53),(.158,.063,.168),.023)
                        for i in range(4):
                            a.box('ivory',(mid+(i-1.5)*.025,c+.043,-.444),(.01,.023,.007))
                    else:
                        a.pad('charcoal',(0,c+.04,-.547),(.53,.116,.117),.046)
                        if self.id=='da40':
                            for x in (-.095,0,.095):
                                self.round_gauge(a,x,c+.051,.04)
                        else:
                            screen('standby',0,c+.056,.069,.051,False)
                            self.round_gauge(a,.193,c+.051,.028)
                            for i in range(4):
                                a.box('cream',(-.129+.021*i,c+.054,-.483),(.012,.027,.018))
                elif s.deck in ('pa28','pa44'):
                    screen('standby',-W+.054,c-.186,.058,.057,False)
                elif self.id=='baron':
                    # N258SA / TH-2224 retrofit, one electronic round backup.
                    self.round_gauge(a,W-.129,center+.054,.048)
                    register_x=W-.126
                    a.pad('charcoal',(register_x,center-.075,-.482),(.055,.054,.012),.012)
                    for j in (-1,1):
                        a.box('blue' if j<0 else 'alloy',(register_x,center-.075+.009*j,-.473),
                              (.031,.011,.004))
                elif s.deck=='beech':
                    for i in range(3):
                        self.round_gauge(a,W-.129,center+.075-i*.076,.035)
                else:self.round_gauge(a,0,center-.15,.041)
        else:
            f=s.screen=='fusion'
            mid=.308 if f else .264 if w>.65 else .25
            out=.262 if f else .222 if not wide else .246
            spacing=min(W-out*.5-.046,(out+mid)*.5+(.039 if wide else .075))
            for side in [-1,1]:
                screen('pfd',side*spacing,center,out,.174 if f else .149,not wide)
            screen('nav',0,center,mid,.175,not wide)
            if wide and not f:
                for side in [-1,1]:screen('touch',side*.072,center-.171,.098,.10,False)
            if s.deck in ('king','pilatus','kodiak9','tbm'):
                a.pad('charcoal',(0,c+.007,-.456),(.336,.078,.077),.025)
                for i in range(12):
                    x=(i-5.5)*.026
                    if i in (0,3,8,11):a.pin('zinc',x,c+.008,-.42,.012,.02)
                    else:a.box('fog',(x,c+.01,-.415),(.015,.005,.008))
                if f:
                    # Raised centre bay tied into the coaming; 360 has paired annunciators.
                    a.pad('charcoal',(0,c+.064,-.548),(.206,.148,.119),.049)
                    screen('standby',0,c+.098,.102,.069,False)
                    if self.id!='kingair260':
                        for side in (-1,1):
                            x=side*.144
                            a.pad('charcoal',(x,c+.054,-.548),(.125,.092,.119),.024)
                            for j in (-1,1):
                                a.pad('alloy',(x+j*.023,c+.071,-.485),(.041,.024,.009),.004)
                                a.box('ink',(x+j*.023,c+.071,-.479),(.036,.019,.004))
            if s.deck in ('kodiak','van','malibu') and not wide:
                for i in (-1,1):self.round_gauge(a,i*.064,center-.15,.038)
        # Lower panel circuit breakers, recessed pushbuttons and gear indication.
        for sign in (-1,1):
            if self.id in ('da50','da62'):continue
            for i in range(7+s.engines):
                x=sign*(W-.037-i*.024)
                for j in range(2):
                    y=c-.357-.032*j
                    a.pin('charcoal',x,y,-.49,.009,.013)
                    a.pin('grey',x,y,-.477,.006,.004)
                    a.box('fog',(x,y+.014,-.487),(.014,.002,.008))
            if (sign<0 and s.deck in ('pa28','pa44')) or s.deck in ('diamond','beech','pilatus','tbm'):
                continue
            x=sign*(W-.04)
            a.pin('bezel',x,c-.19,-.49,.021,.024)
            a.pin('zinc',x,c-.19,-.465,.016,.005)
            for i in range(4):a.box('charcoal',(x,c-.199+i*.006,-.462),(.027,.003,.01))
        if s.power=='T' and (s.deck=='pa28' or self.id in ('da40','da42')):
            for ix in range(s.engines):
                a.pin('alloy',.084+.051*ix,c-.313,-.48,.018,.024)
                a.box('bezel',(.084+.051*ix,c-.311,-.453),(.011,.027,.008))
        if self.gear:
            x=-.055 if self.id in ('da50','da62') else -W+.069
            for dx,dy in [(0,.021),(-.013,0),(.013,0)]:
                a.pin('green',x+dx,c-.315+dy,-.489,.006,.014)
        self.switchgear(a,W,c)
        detail.instrument_fit(self,a)
        self.save(a,'Avionics')
        for sign in (-1,1):
            b=Parts()
            x=sign*(W-.047)
            y=c-.102
            b.pad('red' if sign<0 else 'cream',(x,y,-.414),(.036,.046,.021),.008)
            b.box('ink',(x,y+.008,-.402),(.021,.005,.004))
            self.joint(b,'Master' if sign<0 else 'Cabin light','display' if sign<0 else 'light',
                       (x,y,-.414),(1,0,0),sign*.41)

    @staticmethod
    def round_gauge(a,x,y,r):
        a.pin('bezel',x,y,-.488,r,.028)
        a.pin('ink',x,y,-.46,r*.85,.003)
        for i in range(20):
            t=i*pi/10
            a.pin('cream',x+r*.74*cos(t),y+r*.74*sin(t),-.457,.0015,.0015)
        a.line('ivory',.0018,(x,y,-.455),(x+r*.46,y+r*.38,-.455))
        a.pin('chrome',x,y,-.455,.004,.004)


    def controls(self):
        s,c,w=self.s,self.cap,self.w
        a=Parts()
        for side in [-1,1]:
            b=Parts()
            x=side*self.crew
            if self.ctrl=='stick':
                pv=(x,.151,-.207)
                a.pad('suede',(x,.086,-.207),(.132,.114,.149),.035,1)
                if self.id in ('da50','da62'):
                    # Dog-leg below the grip, visible in the N84LT interior.
                    b.line('charcoal',.015,pv,(x,.259,-.207),(x,.281,-.22),
                           (x,.302,-.256),(x,.366,-.256),(x,.394,-.218))
                else:
                    b.pin('zinc',*pv,.015,.248,1)
                for j in range(5):
                    b.pin('rubber',x,.163+.017*j,-.207,.051-j*.006,.014,1)
                b.pad('bezel',(x,.449,-.210),(.044,.134,.056),.019,1)
                b.pad('charcoal',(x,.505,-.208),(.069,.06,.073),.024)
                b.pin('red',x+.016,.524,-.172,.009,.006)
                b.pad('rubber',(x-.013,.517,-.168),(.021,.031,.012),.004)
                for j in (-1,1):
                    b.box('alloy',(x-.013,.517+j*.008,-.161),(.014,.003,.002))
                b.pin('grey',x+.013,.497,-.172,.005,.006)
                pitch=.172
                roll=-.215
            elif self.ctrl=='side yoke':
                x=side*(w-.126)
                pv=(x,c-.283,-.225)
                b.pin('alloy',x,pv[1],-.403,.014,.182)
                b.line('charcoal',.022,pv,(x-side*.035,pv[1]+.02,-.203),
                       (x-side*.043,pv[1]+.124,-.217))
                b.pad('bezel',(x-side*.04,pv[1]+.13,-.21),(.063,.04,.068),.018)
                b.pin('red',x-side*.035,pv[1]+.134,-.174,.009,.004)
                b.pad('rubber',(x-side*.039,pv[1]+.128,-.221),(.044,.027,.069),.013)
                b.pin('grey',x-side*.052,pv[1]+.148,-.212,.011,.009,1)
                b.pad('bezel',(x-side*.024,pv[1]+.011,-.22),(.065,.043,.079),.016)
                roll=-.428
            else:
                y=c-.313
                pv=(x,y,-.225)
                r=min(.142,self.crew*.47)
                detail.wheel(self,b,pv,r)
                roll=-.76
            if self.ctrl!='stick':
                # Hollow telescoping sleeve. The moving column passes through it
                # without intersecting its face at either pitch stop.
                rings=[]
                for rad,z in ((.025,-.494),(.025,-.36),(.017,-.36),(.017,-.494)):
                    rings.append([(x+rad*cos(i*pi/12),pv[1]+rad*sin(i*pi/12),z) for i in range(24)])
                a.loft('charcoal',rings+[rings[0]],False)
            self.joint(b,'Left hand' if side<0 else 'Right hand','ailerons',pv,(0,0,1),roll,
                       None if self.ctrl=='stick' else [0,0,.032])
            if self.ctrl=='stick':self.rig[-1]['pitch']=pitch
        # Throttle travel: longitudinal verniers vs a lever arc on a quadrant.
        b=Parts()
        if self.push:
            y=c-.403
            for i,symbol in enumerate(s.power):
                x=(i-(len(s.power)-1)/2)*.058
                a.pin('bezel',x,y,-.489,.016,.005)
                moving=b if symbol=='T' else a
                moving.pin('zinc',x,y,-.437,.008,.093)
                detail.vernier(moving,x,y,symbol)
            self.joint(b,'Throttle','power',(0,y,-.348),(1,0,0),0,[0,0,-.045])
        else:
            top=min(.417,c-.399)
            length=.71 if s.deck in ('tbm','king','pilatus','cirrus','malibu') else .425
            a.pad('charcoal',(0,top*.5,-.447+length/2),(.179,top,length),.039,1,.014)
            a.pad('bay',(0,top+.004,-.278),(.177,.011,.233),.016,1)
            count=s.engines*len(s.power)
            base=-.217
            for i,symbol in enumerate(ch for ch in s.power for _ in range(s.engines)):
                x=-.041 if s.deck=='pilatus' else (i-(count-1)*.5)*.024
                if self.id=='bonanza':x=(i-1)*.047
                if symbol!='T':
                    a.box('ink',(x,top+.012,base-.038),(.014,.004,.116))
                elif s.deck=='king':
                    # Room between right AT disconnect and blue propeller levers.
                    x-=.008
                if self.id in ('c208','c208b') and symbol=='P':continue
                moving=b if symbol=='T' else a
                ht=.103 if symbol=='T' else .077
                z=base if symbol=='T' else base-.058
                if self.id=='bonanza':
                    # E-4099 has a high blue prop control and lower red mixture.
                    ht={'T':.103,'P':.138,'R':.066}[symbol]
                    if symbol=='R':z=base+.008
                moving.pin('alloy',x,top+.024,z,.0065,ht,1)
                detail.grip(self,moving,x,top+ht+.018,z,symbol,count)
            self.joint(b,'Throttle','power',(0,top+.012,base),(1,0,0),-.61)
            # Aft console packages: Pilatus cursor pad, DA trim wheel, utility
            # selector and twin propeller/mixture friction controls.
            if s.deck=='pilatus':
                a.pad('bezel',(0,top+.012,-.058),(.132,.019,.146),.029,1)
                a.pad('grey',(0,top+.023,-.079),(.082,.006,.072),.008,1)
                a.pad('suede',(0,top+.032,-.022),(.106,.045,.049),.022,1)
            if s.deck in ('pa28','pa44','beech') or self.id in ('da40','da42'):
                x=.049 if s.deck!='beech' else -.049
                a.pin('rubber',x,top-.01,-.094,.051,.026,0)
                for i in range(10):
                    a.rod('zinc',(x,top-.01+.051*sin(i*.31),-.094+.051*cos(i*.31)),
                          (x+.026,top-.01+.051*sin(i*.31),-.094+.051*cos(i*.31)),.002)
            if s.deck in ('van','kodiak','kodiak9','king','malibu','tbm'):
                n={'van':5,'kodiak':3,'kodiak9':3,'king':6,'malibu':4,'tbm':2}[s.deck]
                for i in range(n):
                    x=(i-(n-1)*.5)*.026
                    a.pad('bezel',(x,top+.012,-.081),(.023,.018,.046),.005,1)
                    a.box('fog',(x,top+.024,-.083),(.014,.004,.004))
            if length>.5:
                a.pad('suede',(0,top+.016,.107),(.167,.045,.227),.035,1,.013)
            if s.deck in ('king','malibu','pilatus','van','kodiak','kodiak9','tbm'):
                for n in range(7):
                    a.pin('chrome',-.072+.024*n,top+.011,-.376,.006,.011,1)
        # Manual handbrake-style flap lever on PA-28/44, panel selector elsewhere.
        b=Parts()
        if s.deck in ('pa28','pa44'):
            pv=(0,.231,.306)
            b.line('alloy',.011,pv,(0,.279,.143),(0,.28,.038))
            b.pad('charcoal',(0,.28,.095),(.035,.035,.114),.014)
            b.pin('chrome',0,.28,.023,.008,.016)
            for side in (-1,1):a.pin('bezel',.017*side,.231,.306,.034,.015*side,0)
            self.joint(b,'Flap handle','flaps',pv,(1,0,0),.524)
        elif s.deck=='cirrus':
            pv=(.059,top+.041,-.332)
            a.pin('alloy',pv[0],top+.011,pv[2],.026,.013,1)
            for i in range(3):
                a.box('ivory',(.063-i*.013,top+.012,-.371),(.008,.002,.006))
            b.pin('grey',pv[0],top+.026,pv[2],.017,.021,1)
            b.pad('ivory',(.059,top+.049,-.332),(.015,.011,.049),.004,1)
            self.joint(b,'Flap handle','flaps',pv,(0,1,0),1.41)
        else:
            detail.flap_gate(self,a,b)
        detail.console(self,a)
        self.save(a,'Quadrant')

    def chair(self,a,x,z,width,d=1,crew=False):
        s=self.s
        style=s.style
        base=.301 if self.h<1.25 else .345
        high=style in ('sport','bucket')
        utility=style in ('utility','observer')
        mat=s.trim
        back=z+.196*d
        top=self.h-.232
        y=(top+base)*.5
        bench=(not crew and any(n==3 and rz==z for rz,n in s.rows))
        if not bench:
            for sign in (-1,1):
                rail=x+sign*.338*width
                a.box('zinc',(rail,.012,z),(.026,.023,.502))
                for side in (-1,1):
                    a.rod('charcoal',(rail,.025,z+side*.178),(rail,base-.106,z+side*.119),.014)
            a.pad('suede',(x,base-.113,z),(width,.046,.419),.058,1,.014)
            a.pad(mat,(x,base-.052,z),(width,.11,.461),.076,1,.042)
        else:
            a.pad(mat,(x,base-.012,z),(width,.043,.429),.033,1,.017)
        a.pad('suede',(x,y,back+d*.042),(width,top-base+.111,.091),.092,2,.033)
        a.pad(mat,(x,y,back),(width-.008,top-base+.078,.138),.091,2,.057)
        a.pad(mat,(x,y,back-d*.059),(width*.69,.74*(top-base),.061),.063,2,.022)
        for sign in (-1,1):
            edge=x+sign*width*.387
            a.pad(mat,(edge,y,back-d*.057),(.179*width,(top-base)*.851,.114 if high else .082),.041,2,.029)
            a.line('edge',.0025,(x+sign*width*.314,base+.076,back-d*.093),
                   (x+sign*width*.314,top-.079,back-d*.093))
            webbing=[(edge,base+.019,z+d*.106),(x+sign*width*.22,base+.013,z),
                     (x+sign*.027,base+.032,z-d*.083)]
            detail.web(a,'charcoal',webbing,.031,lap=True)
            if crew and high:
                detail.web(a,'charcoal',[(x+sign*width*.31,top+.032,back-d*.074),
                           (x+sign*width*.32,y,back-d*.124),(edge,base+.031,z+d*.064)],.032)
            if self.wood and not crew:
                a.pad('walnut',(x+sign*width*.434,base+.129,z),(.047,.059,.362),.021,1,.015)
                a.pad(mat,(x+sign*width*.434,base+.158,z),(.057,.037,.374),.016,1,.014)
        # Stitched leather options follow actual trim families, not the paint colour.
        if style in ('club','lounge') or self.id in ('sr22t','c182t','archerlx'):
            for j in range(-2,3):
                x1=x+j*.093*width
                for q in [-1,1]:
                    a.line('edge',.0017,*[(x1+q*.045*width*(-1)**n,y-.16+.04*n,back-d*.091) for n in range(9)])
        if self.id in ('sr22','m700'):
            for sign in (-1,1):
                a.pad('suede',(x+sign*.385*width,y,back-d*.099),
                      (.043,(top-base)*.649,.029),.019,2,.011)
        if s.deck=='beech':
            for i in range(4 if utility else 6):
                dy=(i-2)*.062
                a.rod('edge',(x-width*.291,y+dy,back-d*.09),(x+width*.291,y+dy,back-d*.09),.0025)
        a.pad('chrome',(x,base+.036,z-d*.083),(.07,.014,.046),.005,1)
        a.box('red',(x+.021,base+.044,z-d*.083),(.018,.006,.024))
        detail.upholstery(self,a,x,z,width,base,top,d,crew)
        a.pad('edge',(x,y-.051,back+d*.091),(width*.763,.254,.026),.036)
        if self.wood and not crew:
            a.pad('walnut',(x,y-.054,back+d*.107),(width*.715,.214,.022),.031)
            a.pad('chrome',(x,y+.034,back+d*.12),(.07,.008,.008),.003)

    def cabin(self):
        s,w=self.s,self.w
        a=Parts()
        for sign in (-1,1):
            # Keep a centre slot for the console and manual flap lever.
            wide_slot=s.deck in ('tbm','king','pilatus','cirrus','malibu')
            width=min(.475,self.crew*1.52,2*(self.crew-(.096 if wide_slot else .061)))
            self.chair(a,sign*self.crew,.139,width,crew=True)
        self.save(a,'Crew seats')
        for i,(z,n) in enumerate(s.rows):
            a=Parts()
            seats=abs(n)
            p=min(.485,(2*w-.205)/max(seats,2)-.012)
            if seats==3:
                # Two folding backs on a shared pan. Narrower centre place
                # belongs to the larger left panel, as on the SR 2+1 bench.
                span=2*w-.218
                base=.301 if self.h<1.25 else .345
                for side in (-1,1):
                    a.pad('charcoal',(side*span*.325,base*.39,z),(.111,.756*base,.354),.034,1)
                a.pad(s.trim,(0,base-.069,z),(span,.119,.456),.059,1,.024)
                for fraction,axis in ((.6,-.2),(.4,.3)):
                    a.pad('suede',(span*axis,.619,z+.279),(span*fraction-.009,.556,.052),.038)
                a.box('alloy',(span*.1,.832,z+.307),(.033,.071,.008))
            for j in range(seats):
                x=(j-(seats-1)/2)*(2*w-.22-p)
                if seats==3:
                    x=(j-1)*span*.3
                    p=span*(.2 if j==1 else .4)-.01
                if seats==1:x=0 if s.style=='observer' else .326
                self.chair(a,x,z,p,1 if n>0 else -1)
            self.save(a,'Passenger row '+str(i+1))
        a=Parts()
        # Seat-side equipment and front seat back storage.
        if self.id in ('m500','m700','tbm960'):
            for sign in (-1,1):
                for z,n in s.rows:
                    x=sign*(w-.073)
                    a.pad('charcoal',(x,.547,z),(.03,.071,.14),.016,0)
                    for j in range(2):
                        a.pad('alloy',(x-sign*.019,.553,z+j*.036-.043),(.009,.018,.029),.005,0)
                        a.box('ink',(x-sign*.024,.553,z+j*.036-.043),(.004,.009,.018))
                    if self.id=='tbm960':
                        a.line('alloy',.006,(x,.483,z+.148),(x-sign*.049,.483,z+.148),
                               (x-sign*.049,.509,z+.148))
                    if self.id=='m700':
                        for j in range(3):
                            a.pin('cream',x-sign*.018,.561,z+.029+j*.013,.004,-sign*.006,0)
        if self.wood:
            for i,(z,n) in enumerate(s.rows[:-1]):
                if n>0:continue
                mid=(z+s.rows[i+1][0])*.5
                for sign in [-1,1]:
                    x=sign*(w-.083)
                    a.pad('walnut',(x,.378,mid),(.043,.558,.532),.052,0)
                    a.pad('chrome',(x-sign*.025,.586,mid),(.014,.031,.118),.009,0)
        else:
            # Rear storage with a retaining net and tie-down eyes.
            for i in range(10):
                x=(i-4.5)*.146*w
                a.line('charcoal',.004,(x,.05,s.end-.128),(x,.484,s.end-.128))
            for i in range(6):
                a.line('rubber',.004,(-w*.734,.074+i*.08,s.end-.131),(w*.734,.074+i*.08,s.end-.131))
        detail.cabin_fit(self,a)
        self.save(a,'Furnishing')

    def angles(self):
        x=self.crew
        c=self.cap
        h=self.eye
        self.view([0,h+.018,.22],[0,c-.181,-.465],73 if self.w>.675 else 68)
        for d in (-1,1):
            self.view([x*d,h,.115],[x*d*.804,c-.134,-.51],70)
        self.view([0,h-.076,.078],[0,c-.333,-.287],66)
        self.view([-.079,h-.031,.002],[0,c-.175,-.48],55)
        detail.seat_views(self)
        if self.id in ('c206','kingair260','kingair360','kingair360er','kodiak100','kodiak900'):
            # Centre between the two individually linked vents, below the housings.
            self.view([0,h-.23,self.vent_z+.20],[0,self.h-.08,self.vent_z-.036],70)
        else:
            self.view([-.032,h-.178,self.vent_z+.053],[self.vent_x,self.h-.08,self.vent_z-.036],56)
        self.view([.046,h-.052,self.vent_z],[-self.w,.709,self.vent_z+.249],86)


if __name__=='__main__':
    for key in sys.argv[1:] or FITS:
        data=Light(key).build()
        from thrust_light import fit as fit_thrust
        fit_thrust(key, data)
        from deck550 import refit
        refit(key,data)
        (ROOT/'models/interiors'/(key+'.json')).write_bytes(json.dumps(data,separators=(',',':')).encode())
        print(key,len(data['meshes']),flush=True)
