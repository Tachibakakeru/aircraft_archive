"""Reference configurations and assumptions in docs/yaw546.md and docs/yaw547.md. Rebuild after base rigs."""
from yaw_linkage import M, tube, dark, silver, brass, steel, blue, red

import json, math
import numpy as np

IDS=('extrang','xcub','arcus','as33me','visionjet','ventus3')
Z=[0,0,1]
Y=[0,1,0]
def rod(dst,name,p,q,r,col,n=16):
    tube(dst,name,[p,q],r,col,n)

def rig(k,m):
    from build_civil539 import box, tr, P, I, pack
    parts=m['parts']
    sur=m['surfaces']
    saved={}
    for s in sur:
        if s.get('linkage'):
            for e in s['e']:
                if 'originalPart' in e:
                    saved[e['name']]=e
    sur[:]=[s for s in sur if not s.get('linkage')]
    for key in ('fuselage','cockpit','gear'):
        parts[key][:]=[e for e in parts[key] if not e.get('yawMount')]
    fixed=[]
    def move(name,p,angle=0,axis=Z,part='cockpit',**kw):
        row=dict(id='yaw_link_'+name,part=part,pv=p,channel='rudder',linkage=True,
                 angle=math.radians(angle),ax=axis,e=[],**kw)
        sur.append(row)
        return row['e']
    def take(dst,name,part='cockpit'):
        if name in saved:
            e=saved[name]
        else:
            e=next(e for e in parts[part] if e['name']==name)
            parts[part].remove(e)
            e['originalPart']=part
        dst.append(e)
    def spring(name,p,x2,a,b,r,wire,n,part='cockpit'):
        # A coil is authored along +X. Its two endpoints follow separate
        # hinges. Do not scale the bolts or use the neutral travel at full yaw.
        l=x2-p[0]
        coil=move(name,p,part=part,tether=[a,b,l])
        t=np.linspace(0,n*math.tau,16*n+1)
        tube(coil,'Return coil',np.stack([p[0]+l*t/t[-1],p[1]+r*np.cos(t),p[2]+r*np.sin(t)],1),wire,steel,10)
        for x in (p[0],x2):
            rod(coil,'End turn',[x-.003,*p[1:]],[x+.003,*p[1:]],r+wire,brass)
    if k=='visionjet':
        # SF50 PIM 2-6. Use the family pedal stroke as a reference, not a
        # certified G3 limit. The brake faces stay neutral relative to the arm.
        label=tr('雙座腳蹬與 V 尾偏航','Dual pedals and V-tail yaw','両席のペダルとV尾翼')
        point=[3.53,1.415,0]
        cam=[2.84,1.24,2.24]
        ratio=12/9.36
        h=.225
        sweep=math.degrees(math.asin(.064*ratio/h))
        for c,seat in ((-.44,'pilot'),(.44,'copilot')):
            box(fixed,'Footwell liner',[3.476,1.252,c],[.258,.007,.487],dark)
            for edge in (-1,1):
                box(fixed,'Edge trim',[3.476,1.257,c+edge*.236],[.258,.005,.009],steel)
            for d,side in ((-1,'L'),(1,'R')):
                z=c+.118*d
                x,y=3.518,1.287
                arm=move(seat+'_'+side,[x,y,z],-d*sweep)
                rod(fixed,'Pivot pin',[x,y,z-.081],[x,y,z+.081],.010,brass)
                for j in (-1,1):
                    box(fixed,'Floor lug',[x,1.272,z+j*.066],[.067,.047,.014],steel)
                    rod(fixed,'Pin head',[x,y,z+j*.074],[x,y,z+j*.083],.015,silver,6)
                rod(arm,'Pedal bearing',[x,y,z-.051],[x,y,z+.051],.019,steel)
                rod(arm,'Torque arm',[x,y+.013,z],[x,y+h-.068,z],.014,silver)
                rod(arm,'Toe hinge',[x,y+h-.068,z-.062],[x,y+h-.068,z+.062],.012,steel)
                for j in (-1,1):
                    box(arm,'Toe rail',[x,y+h,z+j*.056],[.014,.158,.012],silver)
                # Recessed anti-slip inserts on a bright alloy brake face.
                box(arm,'Brake face',[x,y+h,z],[.009,.15,.107],silver)
                for row in range(5):
                    for col in range(4):
                        yy=y+h+(row-2)*.028
                        zz=z+(col-1.5)*.025
                        rod(arm,'Grip insert',[x-.006,yy,zz],[x-.004,yy,zz],.009,dark)
                box(arm,'Foot rest',[x-.012,y+h-.074,z],[.032,.012,.122],dark)
    elif k=='ventus3':
        # Sport cockpit item 4. Reach lock is stationary during yaw.
        from build_civil539 import oval
        label=tr('方向舵腳蹬與距離調整拉鈕','Rudder pedals and reach release','ペダルと前後位置調整ノブ')
        point=[4.78,1.165,0]
        cam=[-2.19,1.09,1.43]
        box(fixed,'Footwell liner',[4.796,1.044,0],[.715,.004,.409],dark)
        box(fixed,'Console pedestal',[4.547,1.145,0],[.068,.2,.080],dark)
        box(fixed,'Console base',[4.533,1.262,0],[.065,.062,.211],steel)
        for dz in (-.088,.088):
            rod(fixed,'Panel screw',[4.496,1.242,dz],[4.505,1.242,dz],.005,silver,8)
        rod(fixed,'Lock bezel',[4.49,1.263,.07],[4.503,1.263,.07],.024,silver)
        rod(fixed,'Lock stem',[4.45,1.263,.07],[4.496,1.263,.07],.009,steel)
        oval(fixed,'Reach lock',[4.45,1.263,.07],[.025,.034,.034],dark)
        for d,side in ((-1,'L'),(1,'R')):
            z=.143*d
            x,y=4.997,1.074
            group=move('sport_'+side,[x,y,z],-d*19)
            take(group,'Pedal' if d>0 else 'Pedal.001')
            e=group[0]
            if not e.get('sportPad'):
                v=P(e)
                v+=np.array([x,1.201,z])-(v.max(0)+v.min(0))/2
                pack(e,v)
                e['sportPad']=True
            box(fixed,'Pedal rail',[x-.043,1.054,z],[.276,.016,.067],steel)
            rod(fixed,'Pivot pin',[x,y,z-.044],[x,y,z+.044],.007,brass)
            for j in (-1,1):
                box(fixed,'Bearing lug',[x,y-.003,z+j*.029],[.047,.031,.009],silver)
                rod(fixed,'End cap',[x,y,z+j*.034],[x,y,z+j*.042],.012,steel,6)
            rod(group,'Pedal bearing',[x,y,z-.02],[x,y,z+.02],.011,steel)
            rod(group,'Upright',[x,y+.009,z],[x,1.197,z],.01,silver)
            rod(group,'Foot bar',[x,1.201,z-.074],[x,1.201,z+.074],.019,steel)
            for j in range(-4,5):
                zz=z+j*.012
                rod(group,'Grip band',[x,1.201,zz-.002],[x,1.201,zz+.002],.035,dark,24)
    elif k=='extrang':
        # EX-01703, figs 27-22 and 27-23. The forward cable changes
        # direction around the sheave. Swages travel on the straight legs.
        label=tr('前導輪與方向舵鋼索','Forward rudder pulleys','方向舵の前部滑車')
        point=[1.93,1.525,0]
        cam=[-.80,1.11,1.52]
        for d,side in ((-1,'L'),(1,'R')):
            x,y,z=2.096,1.521,.298*d
            p=[x,y,z]
            radius=.058
            for sign in (-1,1):
                box(fixed,'Pulley flange',[x-.039,y,z+.03*sign],[.131,.061,.008],steel)
                rod(fixed,'Keeper stud',[x-.085,y,z-.038],[x-.085,y,z+.038],.009,brass,6)
            box(fixed,'Guide attachment',[x-.122,y,z],[.04,.068,.069],blue)
            rod(fixed,'Spindle',[x,y,z-.043],[x,y,z+.043],.011,silver,20)
            rod(fixed,'Retaining nut',[x,y,z-.05],[x,y,z-.04],.016,brass,6)
            disk=move('sheave_'+side,p,-d*math.degrees(.05/radius),part='fuselage')
            rod(disk,'Groove',[x,y,z-.013],[x,y,z+.013],.054,brass,40)
            for u in (-1,1):
                v=z+.016*u
                rod(disk,'Sheave rim',[x,y,v-.003],[x,y,v+.003],.063,brass,48)
                for a in np.arange(6)*math.tau/6:
                    i,j=x+.043*math.cos(a),y+.043*math.sin(a)
                    rod(disk,'Inset',[i,j,v],[i,j,v+u*.004],.008,dark)
                rod(disk,'Witness',[x+.035,y+.021,v],[x+.035,y+.021,v+u*.005],.006,silver)
            a=np.linspace(-math.pi/2,math.pi/2,44)
            tube(fixed,'Running line',[[1.692,y-radius,z]]+
                 [[x+radius*math.cos(t),y+radius*math.sin(t),z] for t in a]+
                 [[1.692,y+radius,z]],.0036,silver)
            for sign in (-1,1):
                u=1.82+sign*.024
                j=y+sign*radius
                sw=move(('upper_' if sign==1 else 'lower_')+side,[u,j,z],
                        part='fuselage',travel=[sign*d*.05,0,0])
                rod(sw,'Copper sleeve',[u-.025,j,z],[u+.025,j,z],.008,brass)
                rod(sw,'Shrink wrap',[u-.034,j,z],[u-.013,j,z],.009,dark)
    elif k=='xcub':
        label=tr('踏板回位彈簧 · 選配','Pedal return springs · option','ペダル復帰ばね・オプション')
        point=[2.765,1.705,0]
        cam=[-1.12,.83,3.12]
        for d,side in ((-1,'L'),(1,'R')):
            z=.218*d
            for j in (0,1):
                x=3.16-1.097*j
                y=1.651-.228*j
                name='pedal_'+('rear_' if j else '')+side
                group=move(name,[x,y,z],-d*13)
                idx=2*j+(d==1)
                take(group,'Pedal'+('.%03d'%idx if idx else ''))
                # The pedal pivots sit on the sloped floor. Leave the
                # bearing ends visible in cutaway, also for the aft pair.
                rod(group,'Pedal bearing',[x,y,z-.115],[x,y,z+.115],.013,silver)
                box(fixed,'Pedal base',[x,y-.037,z],[.112,.01,.241],steel)
                for sign in (-1,1):
                    at=z+sign*.109
                    box(fixed,'Bearing lug',[x,y-.01,at],[.050,.06,.010],blue)
                    rod(fixed,'Retaining cap',[x,y,z+sign*.114],[x,y,z+sign*.124],.017,brass,6)
                    for u in (-.04,.04):
                        rod(fixed,'Foot bolt',[x+u,y-.035,at],[x+u,y-.025,at],.007,silver,6)
                for h in range(4):
                    a=1.702-.228*j+h*.041
                    b=x-.019-.0085*h
                    rod(group,'Grip rib',[b-.038,a,z-.073],[b-.038,a,z+.073],.004,dark)
            # Optional CubCrafters SP91004-001 / HDW-RUDDERPEDAL-K.
            p=[3.184,1.792,z]
            rod(sur[-2]['e'],'Pedal eye',[3.112,p[1],z],p,.008,brass)
            box(fixed,'Spring anchor shoe',[3.55,1.744,z],[.027,.136,.078],steel)
            rod(fixed,'Eye bolt',[3.49,p[1],z],[3.576,p[1],z],.008,silver)
            rod(fixed,'Eye nut',[3.562,p[1],z],[3.574,p[1],z],.016,brass,6)
            spring('spring_'+side,p,3.49,'yaw_link_pedal_'+side,None,.019,.0038,24)
    elif k=='arcus':
        label=tr('前後座踏板與 S 形導索管','Tandem pedals and S-guides','前後席ペダルとS字ガイド')
        point=[4.38,1,0]
        cam=[-1.22,.97,3.18]
        for j in (0,1):
            x=4.92-1.25*j
            y=.97+.04*j
            for d,side in ((1,'R'),(-1,'L')):
                z=(.291 if j else .162)*d
                n=j+(2 if d<0 else 0)
                group=move(('aft_' if j else 'front_')+side,[x,y,z],-d*10)
                for prefix in ('Rudder pedal','Pedal link'):
                    take(group,prefix+('.%03d'%n if n else ''))
                for e in group:
                    # Keep the aft pair inside the tapered cockpit sidewalls.
                    xy=P(e)
                    delta=np.array([0,.039+.049*j,-.065*j*d])
                    pack(e,xy-np.asarray(e.get('fit',[0,0,0]))+delta)
                    e['fit']=delta.tolist()
                rod(group,'Toe link',[x+.088,y+.10,z],[x+.093,y+.14,z],.011,steel)
                rod(group,'Lower bush',[x,y,z-.024],[x,y,z+.024],.014,brass)
                for u in [-.027,.027]:
                    box(fixed,'Cheek',[x,y-.009,z+u],[.047,.052,.005],steel)
                box(fixed,'Mount rail',[x-.024,y-.037,z],[.206,.008,.047],dark)
                # A local S-shaped conduit with short cable tails. The
                # locking handles set pilot reach and do not turn with yaw.
                t=np.linspace(-1,1,29)
                g=[[x+.045+u*.092,y+.066+.027*math.tanh(3*u),z-.020*d] for u in t]
                tube(group,'S guide',g,.007,silver)
                for i,sign in [(0,-1),(-1,1)]:
                    start=np.array(g[i])
                    rod(group,'Cable exit',start,start+[sign*.013,0,0],.008,brass)
                    rod(group,'Cable',start,start+[sign*(.015 if sign==1 else .12),0,0],.003,dark)
            if not j:
                rod(fixed,'Adjuster stalk',[4.414,.872,.082],[4.414,1.008,.082],.006,steel)
                rod(fixed,'Reach handle',[4.414,1.01,.044],[4.414,1.01,.120],.013,dark)
            else:
                for d in (-1,1):
                    z=d*.291
                    rod(fixed,'Lock pin',[3.61,.966,z],[3.61,.997,z],.005,brass)
                    a=np.linspace(0,math.tau,32)
                    tube(fixed,'Pull ring',[[3.61+.021*math.sin(u),1.017+.021*math.cos(u),z] for u in a],.003,silver)
    else:
        assert k=='as33me'
        # TN 7, supplement C. The steerable replacement still has a fixed
        # housing. The wheel spins locally under the steering carrier.
        label=tr('轉向尾輪與彈簧 · 選配','Steerable tailwheel · option','操向尾輪・オプション')
        cam=[-1.27,2.12,1.45]
        point=[-5.26,.17,0]
        wheel=next(s for s in sur if s['id']=='tailwheel')
        x,y,_=wheel['pv']
        rudder=next(s for s in sur if s['id']=='rudder')
        fork=move('fork',wheel['pv'],5.5,Y,'gear')
        for e in wheel['e']:
            if e['name'].startswith('Fastener') and np.max(abs(P(e)[:,2]))>.052:
                # Recess the hub cap into the fork's bushing.
                v=P(e)
                v[:,2]*=.048/np.max(abs(v[:,2]))
                pack(e,v)
                e['recessed']=True
        wheel['parent']='yaw_link_fork'
        for e in parts['gear'][:]:
            if e['name'].startswith('Tail fork'):
                parts['gear'].remove(e)
        # Place the parent first for single-pass JSON loaders.
        sur.remove(wheel)
        sur.append(wheel)
        plate=move('plate',rudder['pv'],27,rudder['ax'],'vstab')
        rod(plate,'Mount stem',[-5.504,.226,0],[-5.504,.11,0],.012,steel)
        box(plate,'Connecting plate',[-5.504,.111,0],[.038,.014,.213],silver)
        for d,side in ((-1,'L'),(1,'R')):
            z=d*.095
            # Fork cheeks inside original well. Clevises sit below opening.
            box(fork,'Steering cheek',[x,.215,d*.055],[.033,.160,.008],steel)
            rod(fork,'Axle boss',[x,y,.049*d],[x,y,.06*d],.019,brass)
            rod(fork,'Drop link',[x,y,.056*d],[x,.108,.056*d],.005,steel)
            rod(fork,'Fork arm',[x,.108,.056*d],[x,.108,z],.006,steel)
            rod(fork,'Clevis pin',[x,.094,z],[x,.125,z],.009,silver)
            rod(fork,'Cable clevis',[x,.109,z],[x-.057,.109,z],.006,brass)
            rod(plate,'Attachment bolt',[-5.504,.099,z],[-5.504,.126,z],.01,brass,6)
            rod(plate,'Plate lug',[-5.504,.109,z],[-5.468,.109,z],.006,steel)
            spring('link_'+side,[-5.468,.109,z],x-.057,'yaw_link_plate','yaw_link_fork',.011,.0024,22,'gear')
        # Terminate the old fixed support at the thrust bearing.
        box(fixed,'Carrier seat',[x,.325,0],[.054,.016,.119],steel)
        for d in (-1,1):
            rod(fixed,'Steering bearing',[x,.294,d*.054],[x,.318,d*.054],.008,brass)
    for e in fixed:e['yawMount']=True
    parts['fuselage'].extend(fixed)
    meta=m['meta']
    meta['rudderLinkage']=True
    views=meta.setdefault('equipmentViews',[])
    views[:]=[v for v in views if not v.get('linkage')]
    views.append(dict(linkage=True,control='rudder',point=point,camera=cam,label=label))
    for e in fixed+[e for s in sur if s.get('linkage') for e in s['e']]:
        xyz=P(e)[I(e)]
        assert np.min(np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1))>1e-12,e['name']

if __name__=='__main__':
    import sys
    for k in sys.argv[1:] or IDS:
        assert k in IDS
        path=M/(k+'.json')
        m=json.loads(path.read_bytes())
        rig(k,m)
        path.write_bytes((json.dumps(m,separators=(',',':'),ensure_ascii=False)+'\n').encode())
