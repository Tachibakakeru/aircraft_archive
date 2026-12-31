"""Install native trim controls in the civil556 cabin rigs, after family generation.
The physical mesh, camera and linkage are shared by the viewer, Blender and GLB.
"""
from catalog556 import aircraft, M, read
from civil556_utility import *
import base64
from build_civil539 import I
def save(p,data):
    b=json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()
    if p.read_bytes()!=b:
        t=p.with_suffix('.building')
        t.write_bytes(b);t.replace(p)

def station(k,d,m,a):
    # Illustrative centre-pedestal positions in cabin metres. Place the 777F
    # controller in its own forward flight deck, not the centre of the hold.
    console={
        'ssj100':(.0,.519,.32),'tu214':(.0,.526,.301),'il963':(.0,.536,.31),
        'b77wsf':(.0,.531,-35.807),'fireboss':(.325,.456,-.055),
        'emb203':(.325,.456,-.055),'e1000ax':(0,.515,.068),
        'a300b2':(0,.527,.23),'a300b4':(0,.527,.23),
        'a306':(0,.508,.311),'a312':(0,.508,.311),'a313':(0,.508,.311)}
    x,y,z=console.get(k,(0,.537,.258))
    g=a['meshes']
    n='Rudder trim control'
    switch=k in ('e1000ax','fireboss','emb203')
    r=.013 if switch else .023
    box(g,'Trim panel',[x,y-.005,z],[r*4,.012,r*3.3],ink)
    box(g,'Trim pedestal',[x,y-.059,z],[r*3.8,.098,r*3.1],[.083,.105,.129])
    if switch:
        box(g,'Trim bezel',[x,y+.002,z],[r*2,.004,r*1.9],alu)
        pivot=[x,y+.017,z]
        a['rig'].append(dict(id=n,channel='yaw_trim',pv=pivot,ax=[0,0,1],angle=-.45,slide=None))
        box(g,'Trim rocker',pivot,[.026,.011,.021],ink)
        g[-1]['joint']=n
        box(g,'Centre pip',[x,y+.023,z],[.003,.002,.017],white)
        g[-1]['joint']=n
    else:
        for j in range(-5,6):
            t=j*.27
            q=np.array([np.sin(t),0,-np.cos(t)])
            p=np.array([x,y+.002,z])
            strut(g,'Trim scale',p+.026*q,p+(.033 if not j else .03)*q,.0013,white,8)
        pivot=[x,y+.014,z]
        a['rig'].append(dict(id=n,channel='yaw_trim',pv=pivot,ax=[0,1,0],angle=-1.29,slide=None))
        start=len(g)
        strut(g,'Trim selector',[x,y+.004,z],[x,y+.025,z],r,alu,32)
        box(g,'Trim paddle',[x,y+.031,z],[.014,.014,.043],ink)
        box(g,'Pointer',[x,y+.039,z-.013],[.003,.002,.014],white)
        for e in g[start:]:e['joint']=n
    for e in g:e.setdefault('joint',None)
    a['views'].append(dict(eye=[x+.083,y+.208,z+.084],target=pivot,fov=44))
    key='labels' if a.get('labels') else 'extraLabels'
    a.setdefault(key,[]).append(['方向舵配平','Rudder trim','方向舵トリム'])
    # Label extra trim gestures as illustrative, not dedicated avionics specs.
    a['yawView554']=False

def finish(d):
    k=d['id'];f=M/(k+'.json');p=M/'interiors'/f.name
    m=read(f);a=read(p)
    for e in a['meshes']:
        if len(e['c'])==3:e['c'].append(1)
        if e['name']=='Control column' and k in ('emb203','fireboss'):
            # The grip's pole is shared after quantization. Drop collapsed faces.
            indices=I(e)
            v=P(e)[indices]
            normal=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
            keep=np.einsum('ij,ij->i',normal,normal)>=1e-24
            e['i']=base64.b64encode(indices[keep].tobytes()).decode('ascii')
    if k=='fdf2':
        a['views'][9]['eye']=[-.14,1.025,.128]
        a['views'][10]['eye']=[-.1,.834,.133]
    if k=='pac750' and not m['meta'].get('xlFillet'):
        # Lower the centre section below the crew thresholds. Recurve the
        # main spring in front of the roller tracks but keep the hub fixed.
        def reshape(part,p,s):
            if part in ('wing','wingtip'):return p-[0,.153,0]
            return p
        transform(m,reshape)
        for e in m['parts']['gear']:
            if not e['name'].startswith('Undercarriage spring'):continue
            q=P(e)
            q[:,0]+=.405*np.sin(np.pi*np.clip((abs(q[:,2])-.51)/1.31,0,1))**2
            pack(e,q)
        m['meta']['xlFillet']=True
    if k in ('a300b2','a300b4','a306','a312','a313') and not m['meta'].get('splitLatch'):
        # Leave a reveal between opposing latch pads during clam-shell opening.
        for j in m['surfaces']:
            if not j['id'].startswith('cowl_'):continue
            for e in j['e']:
                if not e['name'].startswith('Cowl latch shoe'):continue
                q=P(e)
                q[:,2]=q[:,2].mean()+.48*(q[:,2]-q[:,2].mean())
                pack(e,q)
        m['meta']['splitLatch']=True
        save(f,m)
    # Keep wheels circular after changing station spacing. A slightly
    # elliptical tyre lifts the other axle on every turn of the wheel.
    if k in ('b731','b732','b733','b734','b735','pac750','emb203','e1000ax'):
        for j in m['surfaces']:
            if j.get('channel')=='wheels' and j['e']:
                pts=np.vstack([P(e) for e in j['e']])
                ratio=np.ptp(pts[:,1])/np.ptp(pts[:,0])
                if abs(1-ratio)<.0005:continue
                for e in j['e']:
                    q=P(e)
                    q[:,0]=j['pv'][0]+(q[:,0]-j['pv'][0])*ratio
                    pack(e,q)
        if k=='emb203':
            modified_stay=m['meta'].get('stayClearance556')
            if not modified_stay:
                # Move the upper lugs forward below the fixed spar, leaving
                # the spray boom and the end fittings at the same station.
                for group in m['parts'].values():
                    for e in group:
                        if e['name']=='Boom stay':
                            q=P(e)
                            q[:,0]+=.48*np.clip((q[:,0]-.09)/1.03,0,1)
                            pack(e,q)
                m['meta']['stayClearance556']=True
            # Relieve the fixed lip, leaving the exposed upper skin and
            # the moving aileron trailing edge at the original stations.
            target=.052
            delta=target-m['meta'].get('boxRelief556',.018 if modified_stay else 0)
            if delta:
                for group in m['parts'].values():
                    for e in group:
                        if e['name'].startswith('Outboard box'):
                            q=P(e)
                            q[:,0]+=delta*np.clip((1.55-q[:,0])/.45,0,1)
                            pack(e,q)
                m['meta']['boxRelief556']=target
            shaft=next(j for j in m['surfaces'] if j['id']=='propeller')
            v=np.array(shaft['ax'])
            for j in m['surfaces']:
                if j.get('parent')!='propeller':continue
                z=j['ax']-v*np.dot(v,j['ax'])
                j['ax']=(z/np.linalg.norm(z)).tolist()
                j['pv']=shaft['pv']
        save(f,m)
    if k in ('a300b2','a300b4','a306','a312','a313') and not any(c['id']=='yaw_trim' for c in m['controls']):
        m['controls'].append(dict(id='yaw_trim',min=-1,max=1,step=.01,label=tr('方向舵配平','Rudder trim','方向舵トリム')))
        m['meta']['yawBias']=.30
        save(f,m)
    if k=='pac750':a['yawView554']=False
    if k=='calidus':
        # A pivot through the rocker, clear of the surround at both stops.
        rocker=next(e for e in a['meshes'] if e['name']=='IVO rocker')
        joint=next(j for j in a['rig'] if j['id']=='IVO pitch control')
        if joint['pv'][2]<-.532:
            joint['pv'][2]=-.521
            pack(rocker,P(rocker)+[0,0,.011])
            strut(a['meshes'],'Rocker stem',[-.061,.338,-.545],[-.061,.338,-.526],.004,ink,16)
            a['meshes'][-1].update(joint=None)
    if k=='ymf5':
        # The rear pilot's pedals need their own footwell aft of the front bench.
        for r in a['rig']:
            if r['id'] in ('Command left pedal','Command right pedal') and r['pv'][2]<.45:
                r['pv'][2]+=.18
                for e in a['meshes']:
                    if e.get('joint')==r['id']:pack(e,P(e)+[0,0,.18])
    for r in a['rig']:
        if r['id']=='Rudder trim control' and r['angle']==-.45:
            rocker=next(e for e in a['meshes'] if e['name']=='Trim rocker')
            base=next(e for e in a['meshes'] if e['name']=='Trim bezel')
            gap=P(rocker)[:,1].min()-P(base)[:,1].max()
            if gap<.007:
                r['pv'][1]+=.004
                for e in a['meshes']:
                    if e.get('joint')==r['id']:pack(e,P(e)+[0,.004,0])
    if any(c['id']=='yaw_trim' for c in m['controls']) and not any(r['channel']=='yaw_trim' for r in a['rig']):
        station(k,d,m,a)
        a['civil556']=True
    save(p,a)
if __name__=='__main__':
    for d in aircraft():
        if len(sys.argv)==1 or d['id'] in sys.argv:finish(d)
