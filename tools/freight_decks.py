"""Cargo interior retrofits. All dimensions follow each model's source metres.
The deck lining is visual reconstruction, not an approved loading plan.
"""
from math import sin, cos, tau, pi
import numpy as np
from airlift_equipment import Equipment, Kit, unpack, pack

FREIGHT=dict(b722f=46.68,beluga=56.15,belugaxl=63.1,b763f=54.94,b77f=63.73,atr72f=27.166,c408=16.80)

class Freight(Equipment):
    def __init__(self,k,m):
        self.k,self.m=k,m
        self.scale=12/FREIGHT[k]
        self.parent=None
        self.fixed=m['parts']['fuselage']
        self.nodes,self.remove,self.replace,self.views,self.items=[],[],[],[],[]
        self.piece=0

    def fit(self):
        assert not self.m['meta'].get('equipmentViews')
        if self.k.startswith('beluga'):self.transporter()
        elif self.k=='b722f':self.trijet()
        elif self.k.startswith('b'):self.boeing()
        elif self.k=='atr72f':self.atr()
        else:self.cessna()
        self.m['meta'].update(equipmentViews=self.views,freightChannel=self.ch)
        return self

    def transporter(self):
        # Use the actual inner barrel profile from each model. Follow its
        # narrowing arc, leaving the swept volume of the raised hood free.
        self.ch='nose_hatch'
        xl=self.k=='belugaxl'
        name='Cargo sidewall' if xl else 'Freight lining'
        v=unpack(next(e for e in self.fixed if e['name'].startswith(name)))[0]/self.scale
        v=v[(v[:,0]>2)&(v[:,0]<10)]
        profile=np.unique(v[:,1:].round(3),axis=0)
        # Lift only the buried root of the dorsal fillet above the aft
        # lining, retaining the original projected leading edge.
        for e in self.m['parts']['vstab']:
            if not e['name'].startswith('Dorsal'):continue
            pts,faces=unpack(e)
            pts/=self.scale
            x,h,z=pts.T
            tip=-14.89 if xl else -9.99
            floor=11.62 if xl else 11.337
            h[:]=np.maximum(h,floor+.195*(x-tip))
            c=e['c']
            e.update(pack(e['name'],'grey',pts*self.scale*7,faces))
            e['c']=c
            self.remove.append(e['name'])
            self.replace.append(e)
        heights,sel=np.unique(profile[:,0],return_index=True)
        radii=np.abs(profile[sel,1])
        def span(y):return float(np.interp(y,heights,radii))
        end,start=(-13.5,18.75) if xl else (-12.2,15.8)
        step=1.50 if xl else 1.37
        station=np.arange(start,end,-step)
        k=Kit()
        for side in (-1,1):
            # Full-height ribs, light strips and yellow station plates.
            top=heights.max()-.16
            for j,x in enumerate(station):
                rim=[(x,y,side*(span(y)-.05)) for y in np.linspace(5.28,top,19)]
                k.line('grey',.031,*rim)
                k.line('grey',.031,rim[-1],(x,heights.max()-.082,0.))
                k.box('signal',(x,5.68,side*(span(5.68)-.097)),(.31,.15,.04))
                for t in range(1+j%4):
                    k.box('navy',(x-.091+.055*t,5.68,side*(span(5.68)-.122)),(.025,.096,.022))
                h=8.69 if xl else 8.12
                z=side*(span(h)-.08)
                if j:
                    k.box('steel',(x+step/2,h,z),(step-.12,.165,.13))
                    k.box('lamp',(x+step/2,h,z-.084*side),(step-.24,.095,.056))
            for h in (5.95,6.13,6.22):
                z=side*(span(h)-.12)
                k.rod('alloy',(end,h,z),(start,h,z),.022,12)
            # Supplement the existing roller lanes with castellated stops.
            z=side*(2.432 if xl else 2.29)
            for x in station:
                k.box('steel',(x,5.116,z),(.38,.076,.16))
                k.box('signal',(x,5.197,z),(.22,.124,.074))
                k.rod('chrome',(x,5.19,z-.07),(x,5.19,z+.07),.043,16)
            # Protected cable channels and intermittent retaining clips.
            z=side*(.84 if xl else 1.27)
            k.box('alloy',((start+end)/2,5.09,z),(start-end,.028,.17))
            for x in station:
                k.box('dark',(x,5.12,z),(.166,.04,.132))
                k.box('chrome',(x,5.144,z),(.055,.016,.132))
        self.add(k,'XL framework' if xl else 'ST framework')
        self.view('上層貨艙','Main hold','上部貨物室',(7.,6.62,0),[.035,1.433,2.04 if xl else 1.82])
        self.view('貨架導軌','Transport rails','架台レール',(start-1,5.221,-1.44),[.58,1.17,.91])

    def clear_aisle(self,xc,y,h,w,half):
        # Older meshes had a short vestibule capped at z=-.324, plus solid
        # wing roots that continued through the floor. Clip *only* the inside
        # of the box. Keep the external wing and pressure skin intact.
        for group in ('wing','fuselage'):
            for e in self.m['parts'][group]:
                shell=e['name']=='Pressure shell'
                if not shell and not e['name'].startswith(('Wing torsion box','Root nose','Root trailing edge','Wheel bay shoulder')):
                    continue
                v,f=unpack(e)
                v=v/self.scale
                tri=v[f]
                if shell:
                    # Trim the old deep jamb to meet the curved liner.
                    x,b,z=v.T
                    jamb=(abs(x-xc)<w/2+.004)&(b>=y-.003)&(b<=y+h+.003)&(abs(z+.320)<.002)
                    assert jamb.sum()>=4
                    z[jamb]=-np.interp((b[jamb]-y)/h,[0,.44,.78,1],[half,.923*half,.74*half,1.345 if half>2.5 else 1.266])
                lo,hi=tri.min(1),tri.max(1)
                mask=(hi[:,1]>y-.024)&(lo[:,1]<y+1.2)&(lo[:,2]<half+.006)&(hi[:,2]>-half-.006)
                if shell:mask &= (lo[:,0]>-3)&(hi[:,0]<3)
                polys=[]
                def split(region,col,sign,level):
                    inside=[];outside=[]
                    for a,b in zip(region,region[1:]+region[:1]):
                        u=sign*a[col]-level
                        t=sign*b[col]-level
                        (outside if u>0 else inside).append(a)
                        if (u>0)!=(t>0):
                            edge=a+(b-a)*(u/(u-t))
                            inside.append(edge)
                            outside.append(edge)
                    for j in range(2,len(outside)):
                        polys.append([outside[0],outside[j-1],outside[j]])
                    return inside
                for face in v[f[mask]]:
                    area=list(face)
                    for i,sign,d in [(1,-1,-y+.024),(2,1,half+.006),(2,-1,half+.006)]:
                        if not area:break
                        area=split(area,i,sign,d)
                # Keep separate vertices at existing creases.
                faces=v[f[~mask]]
                if polys:faces=np.concatenate([faces,polys])
                pts,idx=np.unique(faces.reshape(-1,3).round(6),axis=0,return_inverse=True)
                saved=pack(e['name'],'grey',pts*self.scale*7,idx.reshape(-1,3))
                saved['c']=e['c']
                e.update(saved)
                self.remove.append(e['name'])
                self.replace.append(e)

    def trijet(self):
        self.ch='cargo_main'
        kit=Kit()
        for side in (-1,1):
            for x in np.arange(-3.85,17.33,.97):
                # Keep the crown lights inside the lining and wrap the
                # frames inboard above shoulder height, including the tail taper.
                kit.box('lamp',(x,4.932,.601*side),(.81,.036,.104))
                if (side<0 and 10.9<x<14.53) or (side>0 and 15.75<x<17.54):continue
                kit.line('steel',.023,*[(x,h,side*w) for h,w in (
                    (3.12,1.655),(3.53,1.656),(3.935,1.567),(4.244,1.421),
                    (4.54,1.218),(4.767,.97),(4.901,.721))])
                kit.box('grey',(x,3.075,side*1.664),(.85,.198,.046))
        # Low example load aft of the door, clear of the cargo throat.
        for x in (-2.78,-.356,2.07):
            kit.box('steel',(x,2.846,0),(2.238,.061,2.792))
            kit.box('ivory',(x,3.513,0),(2.126,1.248,2.73))
            for u in (-.751,0,.751):
                kit.line('grey',.018,*[(x+u,h,w) for h,w in ((2.877,-1.378),(4.15,-1.378),(4.15,1.378),(2.877,1.378))])
        self.add(kit,'Main deck pallets')
        self.view('主貨艙','Freight deck','貨物室',(6.3,3.79,0),[.029,1.491,1.91])
        self.view('貨盤鎖軌','Pallet rails','パレットレール',(8,2.794,.52),[.383,.82,.493])

    def boeing(self):
        # Remove the shallow placeholder at the main door only. The two lower
        # holds and galley on the other side of the partition remain intact.
        self.ch='main_cargo'
        large=self.k=='b77f'
        xc,y,h,w,front,rear,half=(-10.675,5.09,3.05,3.72,19.7,-14.85,2.78) if large else (15.65,4.39,2.49,3.4,18.17,-12.7,2.212)
        self.clear_aisle(xc,y,h,w,half)
        for e in self.fixed[:]:
            n=e['name']
            if not n.startswith(('Inner liner main_cargo','Restraint rail','Pallet stop','Cargo lock strip')):continue
            a=unpack(e)[0].mean(0)/self.scale
            if abs(a[0]-xc)<w/2 and a[1]>y-.02:
                self.fixed.remove(e)
                self.remove.append(n)
        k=Kit()
        length=front-rear
        center=(front+rear)*.5
        k.box('steel',(center,y-.031,0),(length,.06,half*2))
        # Tapered roof shoulders and flush liners leave room for the shell.
        ztop=1.345 if large else 1.266
        for s in (-1,1):
            rim=[(y,half*s),(y+h*.44,half*.923*s),(y+h*.78,half*.74*s),(y+h,ztop*s)]
            for a,b in zip(rim,rim[1:]):
                for x1,x2 in ([(rear,xc-w/2),(xc+w/2,front)] if s==-1 else [(rear,front)]):
                    k.loft('ivory',[[(x,h0,z0+s*d) for h0,z0,d in [(a[0],a[1],0),(b[0],b[1],0),
                           (b[0],b[1],.024),(a[0],a[1],.024)]] for x in (x1,x2)])
            for x in np.arange(rear+.38,front-.125,.93 if large else .884):
                if s<0 and abs(x-xc)<w/2+.08:continue
                k.line('grey',.019,*[(x,b,c-.024*s) for b,c in rim])
                k.box('lamp',(x,y+h-.03,s*.943),(.76,.043,.122))
            # Outer side restraints, moving unit guide profile and bump strip.
            for x in np.arange(rear+.23,front,.74):
                if s<0 and abs(x-xc)<w/2+.06:continue
                z=s*(half-.16)
                k.box('steel',(x,y+.055,z),(.168,.085,.126))
                k.box('orange',(x,y+.114,z),(.069,.049,.093))
        k.box('ivory',(center,y+h+.019,0),(length,.038,ztop*2))
        for x in (front,rear):
            k.loft('grey',[[(x+d,b,c) for b,c in rim]+[(x+d,b,-c) for b,c in reversed(rim)] for d in (-.026,.026)])
            for z in np.linspace(-1.26,1.26,10):
                k.box('steel',(x+(.031 if x<0 else -.031),y+h/2,z),(.023,h-.03,.033))
        self.add(k,'Main hold')
        # Ball transfer mat at the cross-loading doorway, inset roller drives,
        # then longitudinal roller tracks. No extra static rollers on the door.
        k=Kit()
        for x in np.linspace(xc-w/2+.17,xc+w/2-.17,11 if large else 10):
            for z in np.arange(-half+.19,half-.1,.35):
                k.rod('steel',(x,y+.002,z),(x,y+.024,z),.063,12)
                k.loft('chrome',[[(x+r*cos(t),y+dy,z+r*sin(t)) for t in np.arange(12)*tau/12]
                           for r,dy in ((.042,.022),(.039,.04),(.024,.054),(.01,.061))])
        for z in (-1.48,0.,1.48) if large else (-1.02,1.02):
            k.box('alloy',(xc,y+.018,z),(.435,.036,.26))
            for dx in (-.1,.1):
                k.rod('rubber',(xc+dx-.06,y+.029,z),(xc+dx+.06,y+.029,z),.045,18)
        self.add(k,'Ball mat')
        for side in (-1,1):
            k=Kit()
            for r in ((.34,1.12,1.98,2.34) if large else (.38,1.48,1.87)):
                z=r*side
                for a,b in [(rear+.08,xc-w/2),(xc+w/2,front-.08)]:
                    for dz in (-.094,.094):
                        k.box('steel',((a+b)*.5,y+.016,z+dz),(b-a,.034,.017))
                    for j,x in enumerate(np.arange(a+.2,b-.08,.449)):
                        powered=(j%8==2 and r<1.9)
                        k.rod('rubber' if powered else 'chrome',(x,y+.029,z-.087),(x,y+.029,z+.087),.038,12)
                        if powered:k.box('alloy',(x,y+.018,z),(.21,.034,.164))
            self.add(k,'Roller trays')
        self.view('主貨艙滾輪','Roller deck','ローラー床',(xc+(4 if large else -4),y+1.04,.15),
                  [pi-.09 if large else -.09,1.43,1.06 if large else 1.15])
        self.view('貨門萬向滾珠','Ball transfer mat','ボールマット',(xc,y+.06,-.26),[-pi/2,.582,.485 if large else .56])

    def atr(self):
        self.ch='cargo'
        k=Kit()
        # Preserve the pallet and its existing transverse skids. The red net
        # follows each separate load, with turnbuckles below the first band.
        for x in (7.46,8.84):
            for j in range(7):
                a=x-.565+j*.188
                k.line('red',.009,(a,1.637,-.73),(a,1.745,-.725),(a,2.979,-.725),(a,2.986,-.059))
                k.rod('alloy',(a,1.682,-.733),(a,1.773,-.733),.017,12)
            for y in np.linspace(1.81,2.89,6):
                k.rod('red',(x-.598,y,-.73),(x+.598,y,-.73),.009,8)
            k.box('ivory',(x,2.337,-.748),(.213,.141,.009))
            for j in range(4):
                k.box('steel',(x,2.382-j*.026,-.754),(.165-.016*j,.009,.003))
        for x in np.arange(6.88,9.59,.33):
            for z in (-.824,-.952,-1.08):
                k.rod('chrome',(x-.046,1.611,z),(x+.046,1.611,z),.024,16)
        for x in (7.,7.62,8.24,8.86,9.36):
            k.box('red',(x,3.36,-.144),(.046,.058,.59))
            k.box('lamp',(x,3.317,-.144),(.054,.03,.41))
        self.add(k,'Pallet net')
        self.view('貨盤固定網','Pallet net','貨物ネット',(8.17,2.17,-.735),[-pi/2,1.45,1.51])
        self.view('門檻與滾輪','Sill rollers','入口ローラー',(7.46,1.67,-.93),[-1.84,.982,.58])

    def cessna(self):
        self.ch='cargo_aft'
        k=Kit()
        for i,x in enumerate(np.linspace(-1.905,4.68,12)):
            for s in (-1,1):
                if s<0 and x<.5:continue
                k.box('grey',(x,1.89,s*.955),(.042,1.64,.042))
                k.box('steel',(x,1.2,s*.923),(.113,.121,.052))
                k.rod('chrome',(x,1.2,s*.89),(x,1.2,s*.911),.036,16)
            k.box('lamp',(x,2.712,.0),(.061,.035,.569))
        k.box('ivory',(1.348,2.75,0),(6.86,.032,1.69))
        for s in (-1,1):
            k.loft('grey',[[(x,h,z*s) for h,z in [(2.737,.831),(2.754,.849),(2.623,.986),(2.605,.97)]] for x in (-2.04,4.776)])
            k.box('alloy',(1.348,2.713,s*.324),(6.86,.044,.043))
            k.line('grey',.026,(4.78,2.73,s*.84),(-2.,2.73,s*.84))
            for x in (-1.855,.17,2.205,4.514):
                z=s*.831
                k.box('steel',(x,1.044,z),(.196,.046,.096))
                k.rod('chrome',(x-.057,1.083,z),(x+.057,1.083,z),.024,14)
                k.box('signal',(x,1.12,z),(.079,.054,.048))
        for x in (-2.028,4.776):
            k.box('grey',(x,1.871,0),(.026,1.719,1.974))
            for z in np.linspace(-.82,.82,7):
                k.box('steel',(x+(.02 if x<0 else -.02),1.854,z),(.028,1.626,.027))
        self.add(k,'Container guides')
        self.view('貨櫃滾輪地板','Container floor','コンテナ床',(2.21,1.53,.08),[pi-.043,1.372,2.46])
        self.view('貨櫃止擋','Container stops','コンテナストッパー',(.21,1.11,.747),[-1.22,.985,.996])
