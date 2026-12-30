"""Rudder cable cutaways. See docs/yaw545.md for the reference configurations."""
import sys,json,math
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
M=ROOT/'models'
sys.path.insert(0,str(ROOT/'tools'))
IDS=('slingtsi','ask21','ask21b')
steel=[.35,.44,.55]
brass=[.72,.42,.12]
silver=[.7,.74,.76]
dark=[.046,.07,.10]
blue=[.08,.26,.44]
red=[.8,.13,.04]

def tube(dst,name,path,r,color,n=12):
    from build_civil539 import strip
    path=np.array(path,float)
    t=np.gradient(path,axis=0)
    t/=np.linalg.norm(t,axis=1)[:,None]
    ref=[0,0,1] if np.max(np.abs(t[:,2]))<.96 else [1,0,0]
    a=np.cross(t,ref)
    a/=np.linalg.norm(a,axis=1)[:,None]
    b=np.cross(t,a)
    u=np.arange(n)[None,:,None]*math.tau/n
    rings=path[:,None,:]+r*(np.cos(u)*a[:,None,:]+np.sin(u)*b[:,None,:])
    strip(dst,name,rings,color,True)

def mechanism(k,m):
    from build_civil539 import box,tr
    hull=m['parts']['fuselage']
    hull[:]=[e for e in hull if not e.get('yawMount')]
    surfaces=m['surfaces']
    surfaces[:]=[s for s in surfaces if not s.get('linkage')]
    fixed=[]
    def member(suffix,p,**kw):
        s=dict(id='yaw_link_'+suffix,channel='rudder',part='fuselage',pv=p,
               ax=[0,1,0],angle=0,linkage=True,e=[],**kw)
        surfaces.append(s)
        return s['e']
    if k=='slingtsi':
        # DC-MAM-001-X-F-1.3 figs 35 and 40. A short section under the baggage
        # floor. Both ends of each spring remain attached throughout the stroke.
        next(s for s in surfaces if s['id']=='rudder')['angle']=math.radians(23)
        y=1.19
        point=[-.1,y,0]
        cam=[1.94,.69,1.56]
        label=tr('方向舵回中彈簧 · 剖視','Rudder centering springs · cutaway','方向舵の中立ばね・透視図')
        # Only the spring eyes anchor here. Pass the control wires through
        # two slots so neither cable runs through a solid crossmember.
        box(fixed,'Crossmember',[.23,y-.035,0],[.027,.12,.30],steel)
        box(fixed,'Base',[-.19,y-.057,0],[.255,.008,.428],steel)
        for d,side in ((1,'R'),(-1,'L')):
            z=.112*d
            dx=.042*d
            box(fixed,'Channel',[-.19,y-.023,d*.21],[.255,.071,.009],steel)
            for x in (-.28,-.19,-.10):
                tube(fixed,'Stud',[(x,y-.057,.195*d),(x,y-.048,.195*d)],.008,silver)
            box(fixed,'Crossmember end',[.23,y-.035,d*.214],[.027,.12,.052],steel)
            for u in (-.055,.015):
                box(fixed,'Slot lip',[.23,y+u,d*.169],[.027,.08 if u<0 else .02,.038],steel)
            tube(fixed,'Eye',[(.205,y,z),(.253,y,z)],.013,brass,8)
            mov=member('cable_'+side,[-.175,y,z],travel=[dx,0,0])
            tube(mov,'Tension wire',[(-.175,y,z),(-.128,y,z)],.0048,silver)
            tube(mov,'Control cable',[(-.492,y,d*.169),(.385,y,d*.169)],.0037,silver)
            tube(mov,'Swage',[(-.202,y,d*.169),(-.145,y,d*.169)],.008,steel)
            box(mov,'Stop',[-.175,y,d*.14],[.021,.038,.081],blue)
            for zz in (z,d*.169):
                tube(mov,'Nut',[(-.175,y+.018,zz),(-.175,y+.029,zz)],.011,brass,6)
            # The coil changes length, the two rigid end fittings do not.
            sp=member('spring_'+side,[.20,y,z],springX=-dx/.33)
            a=np.linspace(0,28*math.tau,393)
            tube(sp,'Coil',np.stack([.20-.33*a/(28*math.tau),y+.016*np.sin(a),z+.016*np.cos(a)],1),.0044,dark,9)
            for x in (.20,-.13):
                tube(sp,'Collar',[(x-.006,y,z),(x+.006,y,z)],.020,brass)
    else:
        # ASK 21 TM38 p19b / ASK 21 B TM03 pC.5. Connected pedal setting.
        b=k=='ask21b'
        x,y,z=3.48,.74,.284
        point=[x,y,-z]
        cam=[1.37,1.22,.85]
        label=(tr('踏板鋼索滑座 · 選配剖視','Pedal cable slide · option','ペダル索スライド・オプション') if b else
               tr('踏板鋼索連接板 · 選配剖視','Pedal cable plate · option','ペダル索の連結板・オプション'))
        for d,side in ((1,'R'),(-1,'L')):
            start=len(fixed)
            def p(u,v,w=0):return [x+u,y+v,d*(z+w)]
            mov=member('plate_'+side,p(0,0),travel=[.034*d,0,0])
            surfaces[-1]['linkage']=side
            box(fixed,'Backing',p(0,0,.046),[.388,.198,.009],dark)
            for a in (-1,1):
                box(fixed,'Anchor',p(.066,a*.073,.034),[.127,.017,.016],steel)
                for u in (.024,.108):
                    tube(fixed,'Stud',[p(u,a*.073,.026),p(u,a*.073,.04)],.008,silver)
                tube(mov,'Seat cable',[p(.049,a*.027),p(.263,a*.027)],.0025,silver)
                tube(mov,'Sleeve',[p(.069,a*.027),p(.104,a*.027)],.0055,steel)
                box(mov,'Clevis',p(.053,a*.027),[.052,.014,.010],brass)
                for u in (-.055,-.026,.002):
                    tube(mov,'Index',[p(u,a*.027,.008),p(u,a*.027,.013)],.006,dark)
                tube(mov,'Bolt',[p(.032,a*.027,-.012),p(.032,a*.027,.022)],.009,silver,6)
            tube(mov,'Aft cable',[p(-.25,0),p(-.044,0)],.0026,silver)
            tube(mov,'Aft ferrule',[p(-.098,0),p(-.043,0)],.0054,steel)
            box(mov,'Aft clevis',p(-.053,0),[.032,.013,.012],brass)
            tube(mov,'Aft pin',[p(-.053,0,-.01),p(-.053,0,.018)],.0058,silver,12)
            box(mov,'Plate',p(0,0,.016),[.152,.092,.013],silver)
            if b:
                box(fixed,'Guide',p(0,0,.035),[.36,.024,.014],blue)
                box(mov,'Linear bearing',p(0,0,.024),[.11,.028,.0078],steel)
                box(mov,'Cover',p(0,0,-.018),[.114,.085,.009],steel)
                tube(mov,'DZUS',[p(0,0,-.029),p(0,0,-.021)],.014,silver,24)
                tube(mov,'DZUS shaft',[p(0,0,-.017),p(0,0,.014)],.006,steel)
                box(mov,'Slot',p(0,0,-.029),[.021,.003,.002],dark)
                for a in (-1,1):
                    tube(mov,'Clip',[p(-.059,a*.034,-.02),p(-.05,a*.024,-.023),p(-.062,a*.018,-.023)],.0023,brass)
            else:
                tube(mov,'Lock washer',[p(-.008,0,-.017),p(-.008,0,-.012)],.043,steel,40)
                tube(mov,'Lock bolt',[p(-.008,0,-.023),p(-.008,0,.014)],.011,brass,6)
                for a in (-1,1):
                    tube(mov,'Lock pin',[p(.032,a*.027,-.015),p(.032,a*.027,-.012)],.004,red)
            for e in fixed[start:]:e['yawMount']=side
    for e in fixed:e.setdefault('yawMount',True)
    hull.extend(fixed)
    m['meta']['rudderLinkage']=True
    views=m['meta'].setdefault('equipmentViews',[])
    views[:]=[v for v in views if not v.get('linkage')]
    views.append(dict(linkage=True if k=='slingtsi' else 'L',control='rudder',point=point,camera=cam,label=label))

def main():
    for k in IDS:
        f=M/(k+'.json')
        m=json.loads(f.read_bytes())
        mechanism(k,m)
        f.write_bytes((json.dumps(m,ensure_ascii=False,separators=(',',':'))+'\n').encode())
if __name__=='__main__':main()
