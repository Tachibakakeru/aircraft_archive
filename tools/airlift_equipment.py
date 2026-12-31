"""Apply after the clean base aircraft build. Dimensions in metres, +Y up, +X forward.
Blender and v2 receive the same meshes. No edits to the underlying flight animation.
"""
import sys,base64,math
from pathlib import Path
from math import sin,cos,pi,tau
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from detail_an225 import Kit,pack,PALETTE
ROOT=Path(__file__).resolve().parents[1]
PALETTE.update(navy=(.025,.074,.126),sage=(.219,.298,.258),signal=(1.,.59,.034),
               teal=(.029,.54,.41),web=(.14,.17,.148),steel=(.15,.18,.207))
# length, ceiling rail underside, deck, paired beam lateral station, carriage
# stations and signed travel, exposed hook payout, service station, wall radius.
INSTALL={
 'an225':(84,7.031,3.19,2.001,[(22.76,-10),(18.27,-10)],2.26,26.72,2.94),
 'an124':(69.1,7.052,2.65,1.725,[(20.84,-11.7),(-9.72,12)],2.83,20.15,3.144),
 'an22':(57.84,6.402,2.12,1.237,[(13.776,-9),(-3.786,5.6)],2.79,16.3,2.23),
 'an70':(40.65,5.83,1.68,1.226,[(7.145,-5.1),(-4.785,4.8)],2.6,9.49,1.96),
 'an72':(28.07,3.313,1.2,.284,[(6.85,-7.5)],1.12,7.76,1.19),
 'an74':(28.01,3.313,1.2,.284,[(6.57,-7.26)],1.14,7.64,1.19),
 'an26':(23.8,3.109,1.45,0,[(4.79,-7.15)],.856,5.39,1.18),
 'an32':(23.68,3.109,1.45,0,[(4.62,-5.28),(2.82,-5.28)],.856,5.28,1.18),
 'an132':(24.53,3.109,1.45,0,[(4.56,-3.173),(-2.17,2.53)],.856,5.34,1.18),
 'an12':(33.11,4.395,2.377,0,[(7.23,-8.9)],1.09,8.18,1.62),
 'an8':(30.74,4.011,1.61,0,[(6.44,-8.2)],1.591,7.306,1.45),
 'an178':(32.23,3.902,1.623,0,[(6.911,-3.84),(-1.22,2.81)],1.45,7.9,1.67)
}
GALAXY=('c5m','c5a','c5b','c5c')
LENGTH={k:v[0] for k,v in INSTALL.items()}|dict.fromkeys(GALAXY,75.3)|{'h225':19.5}
DROP={
 'an124':('Hoist carriage','Drum','Hook','Trolley roller','Trolley axle','Winch cheek','Hoist motor','Rope winding','Throat catch','Load switch'),
 'an22':('Chain hoist',),'an70':('Winch','Lifting cable','Hook'),
 'h225':('Cable','Hook stop','Hook'),
 **dict.fromkeys(GALAXY,('Seat frame','Troop cushion','Rear facing seat back','Troop side lining'))
}
def tr(zh,en,ja):return dict(zh=zh,en=en,ja=ja)
def unpack(e):
    v=np.frombuffer(base64.b64decode(e['q']),'<u2').reshape(-1,3)*e['qs']+e['qo']
    f=np.frombuffer(base64.b64decode(e['i']),'<u2' if e['iw']==2 else '<u4').reshape(-1,3)
    return v,f

def clean_mriya(e):
    # The old two single pickups were batched by material. Only cut isolated
    # primitives at the two bridge stations, retaining lamps, ribbing and deck.
    v,f=unpack(e)
    x,h,z=(v[f].mean(axis=1)*7).T
    cut=(h>5.97)&(h<7.16)&((abs(x-22.76)<.415)|(abs(x-18.27)<.415))&(abs(z)<2.22)
    if e['name'] in ('Mriya handling red','Mriya handling lamp','Mriya handling olive'):
        cut|=(h>4.8)&(h<5.14)&(abs(z)<2.93)&(abs(z)>2.89)
    if not cut.any():return e
    if cut.all():return None
    idx,faces=np.unique(f[~cut].flatten(),return_inverse=True)
    assert not set(idx)&set(f[cut].flatten()),e['name']
    return pack(e['name'],e['name'].split()[-1],v[idx]*7,faces.reshape(-1,3))

class Equipment:
    def __init__(self,k,m):
        self.k=k
        self.m=m
        self.scale=12/LENGTH[k]
        self.parent='kneel-fuselage' if k=='an225' else None
        self.fixed=next(s['e'] for s in m['surfaces'] if s['id']==self.parent) if self.parent else m['parts']['fuselage']
        self.nodes=[]
        self.remove=[]
        self.replace=[]
        self.views=[]
        self.piece=0
        self.modes=[]
        self.items=[]
        for e in self.fixed[:]:
            name=e['name']
            if name.split('.')[0] in DROP.get(k,()):
                self.fixed.remove(e)
                self.remove.append(name)
            elif self.parent and (name.startswith('Mriya handling ') or name in ('Hold orange','Hold brass','Hold dark')):
                new=clean_mriya(e)
                if new is not e:
                    self.fixed.remove(e)
                    self.remove.append(name)
                    if new:
                        self.replace.append(new)
                        self.fixed.append(new)

    def coord(self,v):
        return (np.array(v)*self.scale).tolist()

    def view(self,zh,en,ja,point,cam):
        self.views.append(dict(label=tr(zh,en,ja),point=self.coord(point),camera=cam))

    def control(self,key,*label):
        self.modes.append(key)
        self.m['controls'].append(dict(id=key,label=tr(*label),min=0,max=1,step=.01))

    def add(self,kit,name,joint=None):
        self.piece+=1
        for mat,(v,f) in kit.groups.items():
            e=pack(f'Lift{self.piece} {name} {mat}',mat,np.asarray(v)*7*self.scale,f)
            if joint is None:self.fixed.append(e)
            else:joint['e'].append(e)
            self.items.append((e,joint))

    def hinge(self,name,ch,pt,delta=None,parent=None,axis=(0,0,1),angle=0,stretch=None):
        s=dict(id='lift_'+name,channel=ch,part='fuselage',pv=self.coord(pt),ax=list(axis),angle=angle,e=[])
        if parent or self.parent:s['parent']=parent['id'] if parent else self.parent
        if delta:s['travel']=self.coord(delta)
        if stretch:s['payout']=stretch
        self.nodes.append(s)
        self.m['surfaces'].append(s)
        return s

    def panel_part(self,kit,kind,key,pt,delta=None,**kwargs):
        s=self.hinge('desk_'+str(len(self.nodes)), 'load_panel',pt,delta,**kwargs)
        s['panel']={kind:key}
        # A short press during the standalone selector animation. The viewer
        # drives each key independently, including stop at intermediate travel.
        if kind=='button':
            s['motion']=[[0,0],[.28,0],[.52,1],[.83,0],[1,0]]
        self.add(kit,'desk',s)
        return s

    def repeater(self):
        # These are the original An-124 and An-225 distributed control stations.
        mriya=self.k=='an225'
        xs=(-7.5,4.3,16.1,26.72) if mriya else (20.15,8.95,-2.25,-8.75)
        z=2.922 if mriya else 3.142
        y=4.85 if mriya else 3.638
        rows=['red','lamp','olive'] if mriya else ['red','ivory','teal']
        columns=['crane','hoist','loading']+(['lights'] if mriya else [])
        for side in (-1,1):
            for x in xs:
                if side==-1 and x==self.panel[0]:continue
                for i,ch in enumerate(columns):
                    for j,op in enumerate(['stop','back','go']):
                        a=x+(i-(len(columns)-1)/2)*(.102 if mriya else .1)
                        b=y+j*(.118 if mriya else .11)
                        cap=Kit()
                        cap.rod(rows[j],(a,b,z*side),(a,b,(z-.026)*side),.025,16)
                        self.panel_part(cap,'button',ch+'/'+op,(a,b,z*side),(0,0,side*.009))
        self.view('分站按鍵','Remote keys','副操作盤',(xs[1],y+.114,-z),[pi/2,pi/2,.15])
        self.views[-1]['panel']='remote'

    def switch_bank(self,kit,side):
        # Two linked panels, seven lighting stations per side. Indicators
        # are separate from switches. All readings show position, not pressure.
        for j,row in enumerate((3.672,3.83)):
            kit.box('steel',(20.915,row,2.418*side),(.84,.121,.066))
            for i,x in enumerate(np.linspace(20.578,21.252,7)):
                pos=(x,row,2.368*side)
                kit.rod('ivory',(x,row,2.392*side),pos,.028,16)
                lever=Kit()
                lever.rod('dark',pos,(x,row-.026,2.329*side),.009,12)
                lever.rod('chrome',(x,row-.021,2.338*side),(x,row-.034,2.317*side),.014,16)
                self.panel_part(lever,'zone',j*7+i,pos,axis=(1,0,0),angle=side*1.18)
        for j,x in enumerate((20.564,21.262)):
            for i in range(7):
                y=4.125+.104*i
                kit.box('alloy',(x,y,2.239*side),(.072,.061,.016))
                lamp=Kit()
                lamp.box('teal' if y<4.62 else 'signal',(x,y,2.219*side),(.053,.021,.024))
                self.panel_part(lamp,'led',j*7+i,(x,y,2.219*side))
        for i,x in enumerate(np.linspace(20.68,21.15,4)):
            origin=(x,4.822,2.205*side)
            kit.rod('steel',(x,4.822,2.249*side),(x,4.822,2.22*side),.062,28)
            kit.rod('ivory',(x,4.822,2.22*side),(x,4.822,2.211*side),.05,32)
            for j,t in enumerate(np.linspace(-pi*.69,pi*.69,11)):
                r=.035 if j%5==0 else .041
                kit.rod('dark',(x+side*r*sin(t),4.822+r*cos(t),2.2105*side),
                        (x+side*.047*sin(t),4.822+.047*cos(t),2.2105*side),.0016,6)
            needle=Kit()
            needle.rod('red',origin,(x+side*.034,4.799,2.205*side),.0028,10)
            needle.rod('steel',(x,4.822,2.208*side),(x,4.822,2.201*side),.006,12)
            name=('visor','forward_ramp','aft_petal_L','aft_ramp')[i]
            dial=self.hinge('gauge_'+name+str(side),'loading',origin,angle=side*4.33)
            dial['motion']=next(s['motion'] for s in self.m['surfaces'] if s['id']==name)
            dial['gauge']=name
            self.add(needle,'needle',dial)
        for i,x in enumerate(np.linspace(17.,-10.,7)):
            lamp=Kit()
            y=6.881
            kit.box('steel',(x,y,side*2.378),(.562,.128,.116))
            lamp.box('lamp',(x,y-.029,side*2.303),(.492,.079,.041))
            self.panel_part(lamp,'led',i+(7 if side>0 else 0),(x,y,side*2.303))

    def station(self,x,y,z,d=1):
        # A safety guard, recessed rotary selector and conduit runs.
        base,arm=Kit(),Kit()
        sign=1 if z>0 else -1
        def at(u,v,w):return (x+d*u,y+d*v,z-d*sign*w)
        self.panel=(x,y,z,sign,d)
        base.box('steel',at(0,0,.032),(.495*d,.518*d,.09*d))
        base.box('navy',at(0,0,.082),(.46*d,.482*d,.016*d))
        for v in (-.205,.205):
            for u in (-.192,.192):
                base.rod('chrome',at(u,v,.086),at(u,v,.101),.012*d,8)
        for i in range(-1,2):
            base.box('grey',at(.12*i,.153,.094),(.078*d,.048*d,.009*d))
            lamp=Kit()
            lamp.box(('teal','signal','red')[i+1],at(.12*i,.153,.102),(.061*d,.031*d,.009*d))
            base.rod('grey',at(.12*i,-.141,.088),at(.12*i,-.141,.114),.038*d,16)
            self.panel_part(lamp,'led',('ready','busy','held')[i+1],at(.12*i,.153,.102))
            cap=Kit()
            cap.rod(('rubber','teal','red')[i+1],at(.12*i,-.141,.114),at(.12*i,-.141,.14),.025*d,16)
            self.panel_part(cap,'button',('back','go','stop')[i+1],at(.12*i,-.141,.114),(0,0,.012*d*sign))
        for i in range(9):
            t=pi*(.22+.07*i)
            base.rod('ivory',at(.107*cos(t),.107*sin(t),.092),at(.107*cos(t),.107*sin(t),.099),.006*d)
        base.rod('grey',at(0,0,.09),at(0,0,.112),.072*d,24)
        arm.rod('dark',at(0,0,.114),at(0,0,.151),.06*d,24)
        arm.line('signal',.012*d,at(.026,-.024,.16),at(-.044,.042,.16))
        arm.rod('ivory',at(-.044,.042,.146),at(-.044,.042,.169),.011*d)
        for j in (-1,1):
            base.line('alloy',.012*d,at(.226*j,-.128,.068),at(.226*j,-.128,.18),
                      at(.226*j,.14,.18),at(.226*j,.14,.068))
            base.line('rubber',.016*d,at(.088*j,.242,.047),at(.088*j,.363,.047),
                      at(.22*j,.479,.047),at(.349*j,.479,.047))
            base.rod('brass',at(.088*j,.25,.047),at(.088*j,.295,.047),.027*d,12)
        self.add(base,'station')
        switch=self.hinge('selector','load_panel',at(0,0,0),angle=-pi*.5)
        switch['panel']=dict(button='select')
        self.add(arm,'selector',switch)
        self.view('控制箱','Load panel','操作盤',at(0,0,.11),[-sign*1.57,1.57,max(.4,1.29*d*self.scale)])
        self.views[-1]['panel']='main'
        self.views[-1]['camera'][2]=max(.159,1.53*d*self.scale if self.k in GALAXY else 1.12*d*self.scale)
        self.m['meta']['loadPanel']=['loading','crew_door'] if self.k in GALAXY else ['hoist','crane']
        if self.k in ('an124','an225'):self.repeater()
        self.control('load_panel','裝載控制箱選擇旋鈕','Load panel selector','荷役操作盤セレクター')

    def block(self,n,x,h,z,g,drop,parent,rescue=False):
        # Cable top and lower block use different transforms. Keep the top at
        # the fairlead while paying out exactly the displacement of the hook.
        pt=(x,h,z)
        wire=Kit()
        short=(.248 if rescue else .21)*g
        for off in ([0] if rescue else [-.056,.056]):
            wire.rod('chrome',(x+off*g,h,z),(x+off*g,h-short,z),.011*g,10)
        line=self.hinge(n+'line','hoist',pt,parent=parent,stretch=drop/short)
        self.add(wire,'wire',line)
        low=self.hinge(n+'hook','hoist',(x,h-short,z),(0,-drop,0),parent)
        h-=short
        kit=Kit()
        def p(a,b,c=0):return (x+a*g,h+b*g,z+c*g)
        kit.rod('signal',p(0,.014,-.055),p(0,.014,.055),.097*g,24)
        for j in (-1,1):
            kit.rod('steel',p(0,.014,.052*j),p(0,.014,.071*j),.045*g,12)
        kit.rod('chrome',p(0,-.08),p(0,-.125),.029*g,14)
        arc=[p(.081*cos(t),-.198+.087*sin(t)) for t in np.linspace(pi/2,2*pi+.36,23)]
        # Tangent rings keep the bow continuous, without capped tube seams.
        rings=[]
        for a in np.linspace(pi/2,2*pi+.36,37):
            rings.append([p((.081+.02*cos(b))*cos(a),-.198+(.087+.02*cos(b))*sin(a),.02*sin(b))
                          for b in np.arange(12)*tau/12])
        kit.loft('signal' if rescue else 'chrome',rings)
        kit.rod('steel',arc[-1],arc[0],.009*g)
        self.add(kit,'lower block',low)

    def machine(self,n,x,y,z,g,drop,parent):
        def p(a,b,c):return (x+a*g,y+b*g,z+c*g)
        frame,drum=Kit(),Kit()
        frame.box('orange',p(0,-.096,0),(.634*g,.111*g,.311*g))
        for j in [-1,1]:
            frame.box('steel',p(0,-.284,j*.14),(.331*g,.236*g,.041*g))
            frame.rod('grey',p(0,-.281,.16*j),p(0,-.281,.23*j),.093*g,18)
            for a in (-.229,.229):
                frame.rod('dark',p(a,-.02,.085*j),p(a,-.02,.157*j),.067*g,20)
                frame.rod('chrome',p(a,-.02,.156*j),p(a,-.02,.174*j),.023*g,10)
        frame.rod('teal',p(0,-.281,.227),p(0,-.281,.391),.082*g,18)
        frame.line('rubber',.014*g,p(.163,-.09,.12),p(.158,-.13,.305),p(.062,-.242,.333))
        drum.rod('brass',p(0,-.281,-.118),p(0,-.281,.118),.114*g,26)
        for i in range(10):
            a=-.112+i*.022
            drum.rod('alloy',p(0,-.281,a),p(0,-.281,a+.015),.119*g,24)
        drum.rod('signal',p(0,-.281,-.236),p(0,-.281,-.2315),.021*g,24)
        drum.rod('signal',p(0,-.281,-.235),p(.046,-.254,-.235),.004*g)
        drum.rod('signal',p(.046,-.254,-.246),p(.046,-.254,-.233),.019*g,10)
        self.add(frame,'carriage',parent)
        rot=self.hinge(n+'drum','hoist',p(0,-.281,0),parent=parent,angle=drop/(.119*g))
        self.add(drum,'drum',rot)
        self.block(n,x,y-.37*g,z,g,drop,parent)

    def cargo(self):
        k=self.k
        _,h,deck,r,stations,drop,xp,rwall=INSTALL[k]
        paired=k in ('an225','an124','an22','an70')
        g=1 if paired else .587
        if not r:
            # Single trolley rail between the existing cabin lights and bulkheads.
            kit=Kit()
            left=min(min(x,x+dx) for x,dx in stations)-.34
            right=max(max(x,x+dx) for x,dx in stations)+.34
            for dh,w in ((.01,.117),(.051,.025),(.087,.102)):
                kit.box('alloy',((left+right)/2,h+dh,0),(right-left,.02 if w>.03 else .064,w))
            for x in np.linspace(left+.065,right-.065,int(right-left)+2):
                kit.box('grey',(x,h+.103,0),(.077,.027,.36))
            for x in (left,right):
                kit.box('signal',(x,h-.024,0),(.038,.1,.129))
            self.add(kit,'monorail')
        for i,(x,dx) in enumerate(stations):
            bridge=self.hinge(str(i)+'bridge','crane',(x,h,0),(dx,0,0))
            y=h-.16 if paired else h-.028
            if r:
                beam=Kit()
                for z in [-r,r]:
                    beam.box('steel',(x,h-.067,z),(.51*g,.126,.153*g))
                    for a in [-.155,.155]:
                        beam.rod('chrome',(x+a*g,h-.051,z-.095*g),(x+a*g,h-.051,z+.095*g),.049,16)
                for dh,w,thick in ((-.134,.222,.026),(-.083,.058,.092),(-.034,.173,.014)):
                    beam.box('orange',(x,h+dh,0),(w*g,thick,2*r+.07))
                self.add(beam,'beam',bridge)
                y=h-.163
            for j,z in enumerate((-.51*r,.51*r) if paired else (0,)):
                self.machine(str(i)+'_'+str(j),x,y,z,g,drop,bridge)
        x,dx=stations[0]
        self.view('機內吊車' if k!='an178' else '選配吊車','Cargo hoist' if k!='an178' else 'Optional hoist',
                  '機内ホイスト' if k!='an178' else 'オプションのホイスト',
                  (x,y-.6*g,0),[.25,1.86,max(.48,(4.43 if paired else 1.67)*self.scale)])
        self.views[-1]['follow']=self.coord((dx,-drop*.61,0))
        self.control('crane','吊車沿軌移動','Trolley travel','走行位置')
        self.control('hoist','吊鉤收放','Hook payout','フック昇降')
        # Keep clear of portals, existing emergency switches and exit reveals.
        yp=deck+min(1.36,(h-deck)*.52)
        if k=='an124':yp=3.76
        if k=='an225':yp=4.965
        self.station(xp,yp,-rwall,1 if paired else .75)
        loom=Kit()
        for j,mat in enumerate(['brass','alloy']):
            d=1 if paired else .75
            a=xp+(.349 if j else -.349)*d
            b=yp+.479*d
            w=-rwall+.047*d
            margin=.17 if j else .31
            loom.line(mat,.014,(a,b,w),(a,b+.059,w),(a-.104,b+margin,w),(a-1.53,b+margin,w))
            for s in (.22,.84,1.49):
                loom.rod('steel',(a-s,b+margin,w),(a-s+.043,b+margin,w),.026)
        self.add(loom,'loom')

    def galaxy(self):
        scm=self.k=='c5c'
        # The two space-cargo conversions lost the aft upper passenger deck.
        kit=Kit()
        for side in [-1,1]:
            for j,mat in enumerate(('steel','alloy','brass')):
                h=5.74+.078*j
                z=side*2.39
                kit.line(mat,.023,(23.,h,z),(18.,h,z),(17.74,h+.176,z),(11.,h+.176,z))
                for a in np.arange(11.2,23,.87):
                    if abs(a-18)<.37:continue
                    y=h+(.176 if a<18 else 0)
                    kit.rod('dark',(a,y,z),(a+.069,y,z),.037)
                    kit.box('zinc',(a,y,z+.07*side),(.042,.042,.11))
            for x in (20.36,21.47):
                kit.box('grey',(x,4.58,side*2.408),(.098,2.28,.108))
            for h in (3.54,5.49):
                kit.box('zinc',(20.915,h,side*2.408),(1.07,.095,.114))
            kit.box('sage',(20.915,4.55,side*2.465),(1.04,1.84,.038))
            for j in range(6):
                kit.box('alloy',(20.86,5.024+.048*j,side*2.42),(.53,.017,.062))
        kit.line('steel',.024,(20.566,4.959,-2.247),(20.566,5.19,-2.27),(20.346,5.419,-2.27),
                 (20.346,5.77,-2.308),(20.346,5.818,-2.39))
        if scm:
            # Terminate the short forward floor, leaving the oversized envelope empty.
            kit.box('sage',(16.68,8.383,0),(.054,1.506,3.56))
            for z in np.arange(-1.68,1.69,.419):
                kit.box('grey',(16.63,8.386,z),(.054,1.476,.046))
            self.view('加高貨艙','Tall cargo bay','拡張貨物室',(13.4,7.4,0),[3.08,1.93,1.18])
        else:
            for side in [-1,1]:
                kit.box('ivory',(-6.95,8.039,side*2.011),(12.36,.796,.048))
                for a,b in zip([(2.011,8.43),(1.78,8.97),(1.348,9.217)],[(1.78,8.97),(1.348,9.217),(0,9.272)]):
                    kit.loft('ivory',[[ (x,h+dh,side*z) for z,h,dh in [(a[0],a[1],0),(b[0],b[1],0),
                        (b[0],b[1],.023),(a[0],a[1],.023)]] for x in (-13.12,-.803)])
                for x in np.arange(-12.53,-1.06,.935):
                    kit.box('lamp',(x,9.206,side*.871),(.822,.039,.082))
                kit.rod('alloy',(-13.,8.987,1.559*side),(-.81,8.987,1.559*side),.021)
            for x in (-13.04,-.824):
                kit.box('sage',(x,8.39,0),(.052,1.546,3.733))
                kit.box('ivory',(x,9.192,0),(.052,.088,2.704))
                kit.box('grey',(x,8.399,0),(.062,1.52,.687))
                kit.box('dark',(x,8.6,0),(.073,.357,.336))
                for z in (-1.41,-.81,.81,1.41):
                    kit.box('alloy',(x,8.322,z),(.083,1.341,.035))
            self.seats()
            self.view('上層運兵艙','Aft troop deck','上部兵員室',(-6.44,8.523,0),[3.10,1.491,.58])
        self.add(kit,'lining')
        self.station(20.915,4.384,-2.30,1.12)
        self.view('分區燈光開關','Light switches','照明スイッチ',(20.915,3.75,-2.348),[pi/2,pi/2,.174])
        self.views[-1]['panel']='zones'
        self.view('裝卸位置錶','Position gauges','位置計',(20.915,4.822,-2.205),[pi/2,pi/2,.148])
        self.views[-1]['panel']='gauges'
        self.view('貨艙燈區總覽','Cargo lights','貨物室照明',(12.32,5.35,0),[0,1.626,1.193])
        self.views[-1]['panel']='zones'

    def seats(self):
        # Visual cabin layout, not a seat map. Round the upholstered shoulders.
        for bank in [-1,1]:
            kit=Kit()
            def chair(x,z):
                def pad(u,v,w,l,h,b):
                    rows=[]
                    for t in (-.5,-.418,.38,.5):
                        s=.88 if abs(t)==.5 else 1
                        rows.append([(x+u+s*l*.5*math.copysign(abs(cos(a))**.39,cos(a)),v+t*h,
                                      z+w+s*b*.5*math.copysign(abs(sin(a))**.39,sin(a))) for a in np.arange(12)*tau/12])
                    kit.loft('navy' if self.k=='c5m' else 'web',rows)
                pad(0,8.034,0,.448,.142,.443)
                pad(.189,8.389,0,.11,.67,.443)
                pad(.18,8.769,0,.122,.145,.33)
                for j in (-1,1):
                    kit.rod('steel',(x+.14,8.002,z+.219*j),(x+.14,8.201,z+.219*j),.013,6)
                    kit.box('alloy',(x,8.195,z+.219*j),(.335,.038,.032))
                    kit.line('dark',.019,(x+.12,8.096,z+.195*j),(x+.043,8.127,z+.051*j),(x+.012,8.127,z))
                kit.box('chrome',(x+.011,8.135,z),(.059,.028,.066))
            for x in np.linspace(-11.91,-2.443,12):
                for j in range(3):chair(x,bank*(.521+j*.479))
                kit.box('grey',(x,7.93,bank),( .316,.077,1.428))
                for z in (.523,1.43):
                    kit.box('steel',(x,7.77,bank*z),(.103,.274,.075))
            if bank==1:
                chair(-1.406,1.)
                kit.box('grey',(-1.406,7.821,1.),(.176,.362,.209))
            self.add(kit,'seats')


    def supports(self):
        k=self.k
        if k=='h225':return
        kit=Kit()
        if k in GALAXY:
            # Loadmaster bay, instrument surrounds and cable ducts behind the selector.
            for side in (-1,1):
                for y in (3.688,4.149,5.419):
                    for x in (20.405,21.433):
                        kit.box('alloy',(x,y,2.529*side),(.072,.082,.225))
                for x in (20.69,21.086):
                    kit.rod('steel',(x,4.36,2.27*side),(x,4.36,2.462*side),.032,12)
                kit.box('grey',(20.915,4.473,2.323*side),(.929,1.028,.125))
                kit.box('navy',(20.915,4.451,2.253*side),(.864,.946,.019))
                self.switch_bank(kit,side)
            self.add(kit,'service rack')
            return
        _,h,deck,r,stations,drop,x,w=INSTALL[k]
        y=deck+min(1.36,(h-deck)*.52)
        if k=='an124':y=3.76
        if k=='an225':y=4.965
        g=1 if k in ('an22','an70','an124','an225') else .75
        # Protective service backplate. Stay inside the forward entry reveal.
        if k not in ('an124','an225'):
            kit.box('zinc',(x,y+.107*g,-w-.029),(.662*g,.789*g,.05))
            for j in (-1,1):
                a=x+j*.285*g
                kit.box('steel',(a,y+.077*g,-w-.069),(.038,.885*g,.063))
                for b in (-.275,.262,.412):
                    kit.rod('chrome',(a,y+b*g,-w-.018),(a,y+b*g,-w+.013),.015,10)
                if k not in ('an72','an74','an178'):
                    # In open frames the posts carry the box down to deck level.
                    bottom=deck-.016
                    kit.box('alloy',(a,(bottom+y)/2,-w+.009),(.048,y-bottom,.042))
                    kit.box('steel',(a,bottom+.018,-w+.035),(.129,.042,.158))
                    kit.line('steel',.019,(a,y-.225,-w),(a,bottom+.239,-w+.071),(a,bottom+.04,-w+.071))
            for a in np.linspace(x-.185*g,x+.185*g,6):
                kit.box('steel',(a,y+.372*g,-w+.004),(.03,.091*g,.012))
        # Clamps and a cable return trunk behind both exposed service pipes.
        for j in (-1,1):
            a=x+.349*g*j-1.53
            b=y+.479*g+(.17 if j>0 else .31)
            kit.line('zinc',.019,(a,b,-w+.047*g),(a-.046,b-.053,-w+.047*g),
                     (a-.046,b-.053,-w-.038),(a-.046,b-.141,-w-.038))
            kit.box('sage',(a-.046,b-.144,-w-.049),(.133,.15,.062))
            for t in (.22,.84,1.49):
                kit.box('grey',(a+1.55-t,b,-w-.006),(.036,.034,.087))
        if not r:
            left=min(min(a,a+dx) for a,dx in stations)-.34
            right=max(max(a,a+dx) for a,dx in stations)+.34
            for a in np.linspace(left+.065,right-.065,int(right-left)+2):
                for side in [-1,1]:
                    kit.rod('zinc',(a,h+.102,.15*side),(a,h+.229,.223*side),.022,10)
                    kit.box('alloy',(a,h+.233,.225*side),(.115,.031,.114))
            kit.box('grey',((left+right)/2,h+.259,0),(right-left,.052,.66))
        self.add(kit,'mounting')

    def fit(self):
        assert not self.m['meta'].get('equipmentViews'),'Rebuild from the unmodified base pair'
        if self.k=='h225':
            guide=Kit()
            guide.rod('steel',(1.656,2.696,1.361),(1.656,2.648,1.361),.067,24)
            self.add(guide,'fairlead')
            self.block('sar',1.656,2.6479,1.361,.85,1.35,None,True)
            self.view('救援絞車','Rescue hoist','救助ホイスト',(1.656,2.304,1.361),[1.36,1.648,1.06])
            self.views[-1]['follow']=self.coord((0,-1.35,0))
            self.control('hoist','救援吊鉤收放','Rescue cable','救助ケーブル')
        elif self.k in GALAXY:self.galaxy()
        else:self.cargo()
        self.supports()
        self.m['meta']['equipmentViews']=self.views
        return self
