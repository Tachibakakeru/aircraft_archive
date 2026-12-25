"""Sweep exported Extra panels, gear and high-lift devices in world space."""
import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import extrang_frame as g
from check_transport_motion import Rig,ROOT,pose,geometry,bound,decode
def mating(k,a,b,t):
    return (a,t) in {('Pitch cuff','Pitch socket'),('Hub','Axle'),('Fork race','Kingpin'),
        ('Canopy hinge','Hinge foot'),('Pivot','Hinge cheek'),('Trim ear','Trim pin')}

def check_structure(m):
    global S
    cfg=g.a
    S=cfg.L/12
    entries=sum(m['parts'].values(),[])+sum((x['e'] for x in m['surfaces']),[])
    pts,f=geometry(entries)
    pts*=S
    print('Extra',len(entries),len(f),np.ptp(pts,axis=0),flush=True)
    issues=set()
    a,b,c=pts[f.T]
    flat=np.linalg.norm(np.cross(b-a,c-a),axis=1)<1e-11
    if flat.any():issues.add('collapsed '+str(flat.sum()))
    def subs(names):return bound(*decode([e for e in entries if e['name'].split('.')[0] in names])[:3])
    chairs=subs({'Cushion','Backrest','Seat shell','Headrest','Red insert','Panel','Centre console','Floor','Glare pad','Rear bulkhead','Panel','Side panel','Webbing'})
    shell=subs({'Body skin','Forward deck','Turtle deck'})
    issues.update(str(chairs[3][i])+' / '+str(shell[3][j]) for i,j in chairs[0].overlap(shell[0]))
    assert np.isfinite(pts).all() and f.min()>=0 and f.max()<len(pts)
    if '--pod' in sys.argv or '--power' in sys.argv:return issues
    cs,sn=np.cos(cfg.att),np.sin(cfg.att)
    level=np.array([[cs,-sn,0],[sn,cs,0],[0,0,1]])
    dims=np.ptp(pts@level,axis=0)
    print('Level dimensions',dims,flush=True)
    assert np.allclose(dims,[cfg.L,cfg.H,cfg.B],atol=.0008),dims
    assert abs(pts[:,1].min())<.0001
    nodes={r['id']:r for r in m['surfaces']}
    assert len(nodes)==len(m['surfaces'])==16
    assert set(m['parts'])==set(m['anchors'])
    names=[x['name'].split('.')[0] for x in entries]
    for label,n in [('Spade',2),('Glass spring',2),('Canopy hinge',3),('Prop blade',12),
                    ('Stabilizer',2),('Cushion',2),('Perspex',1),('Powerplant Cylinder',6),
                    ('Trim tab',1),('Fin',1),('Aileron',6),('Elevator',2)]:
        assert names.count(label)==n,(label,names.count(label))
    assert not {'flaps','gear','slats','spoilers','reverse'}&set(r['id'] for r in m['controls'])
    from check_engine_access import tree
    fixed={k:tree(*geometry(arr)) for k,arr in m['parts'].items() if arr}
    for x,y in [('engine','fuselage'),('wing','fuselage'),('wing','wingtip'),('gear','fuselage'),
                ('hstab','fuselage'),('vstab','fuselage'),('cockpit','fuselage'),('windshield','fuselage')]:
        if not fixed[x].overlap(fixed[y]):issues.add(x+' detached from '+y)
    from extrang_surfaces import CHORD,TIP
    assert abs((CHORD+TIP)*cfg.B/2-10.94)<1e-6
    assert nodes['trim_R']['parent']=='elev_R'
    assert nodes['fork']['channel']=='rudder'
    assert nodes['bubble']['pv'][2]>0 and nodes['bubble']['ax'][0]>0
    assert any(e['name']=='Perspex' and 0<e['c'][3]<.8 for e in nodes['bubble']['e'])
    assert abs(np.ptp(geometry([e for k in ['elev_L','elev_R'] for e in nodes[k]['e']])[0][:,2])*S-3.30)<.0001
    assert {s['id'] for s in m['controls']}=={'wheels','pitch','rudder','trim','ailerons','elevators','engine_access','cabin_doors'}
    for name,angle in [('rudder',30),('fork',30),('trim_R',35),('elev_L',25),('elev_R',25),('aileron_L',-30),('aileron_R',30)]:
        assert abs(np.degrees(nodes[name]['angle'])-angle)<.001
        assert nodes[name]['motion']==[[-1,-1],[0,0],[1,1]]
    assert nodes['prop']['rpm']*nodes['prop']['ax'][0]>0
    p=nodes['prop']['pv']
    vv=geometry([e for e in entries if e['name'].startswith('Prop blade')])[0]
    disc=2*S*np.linalg.norm(((vv-p)@level)[:,1:],axis=1).max()
    assert abs(disc-cfg.prop)<.001,(disc,cfg.prop)
    assert sum(r.get('parent')=='prop' for r in nodes.values())==3
    assert abs((nodes['wheel_L']['pv'][0]-nodes['wheel_N']['pv'][0])*S-cfg.axle)<.0001
    assert abs((nodes['wheel_R']['pv'][2]-nodes['wheel_L']['pv'][2])*S-cfg.track*2)<.0001
    for t in 'LRN':
        assert abs(nodes['wheel_'+t]['pv'][1]*S-(.0625 if t=='N' else cfg.radius))<.0001
    return issues

def combined(rig,steps):
    grid=np.linspace(-1,1,steps+1)
    ramp=np.linspace(0,1,steps+1)
    # Sweep independent pitch and yaw, then exercise the nested trim hinge.
    for t in 'LR':
        v,h='rudder','elev_'+t
        fins=[bound(*rig.at(v,dict(rudder=q))) for q in grid]
        for el in grid:
            row=bound(*rig.at(h,dict(elevators=el)))
            for r,f in zip(grid,fins):rig.pair(h,row,v,f,r,'empennage')
    print('Elevator/rudder grid',2*len(grid)**2,flush=True)
    for u in ramp:
        sig=2*u-1
        for sign in (-1,1):
            rig.sample(dict(elevators=sig,trim=sign,rudder=sig*sign),'trim',u,['trim_R','elev_R','rudder'])
            rig.sample(dict(ailerons=sig,cabin_doors=u),'bubble and roll',u,['bubble','aileron_L','aileron_R'])
        rig.sample(dict(rudder=sig,wheels=u),'steering',u,['fork','wheel_N'])
        assert abs(rig.at('wheel_N',dict(rudder=sig,wheels=u))[0][:,1].min())*S<.0004
        rig.sample(dict(pitch=u,spin=u*1.654,engine_access=1-u),'prop and top panel',u,
            [k for k in rig.s if k.startswith(('prop','pitch_','top_cover'))])
    assert np.abs(rig.at('bubble',dict(cabin_doors=1))[0][:,2]).max()*S>.81

def imported_timing(scene,m,source=False):
    from check_an28 import imported_timing as compare
    compare(scene,m,source,g.TYPES[m['meta']['model']].L/12,belly_slide=True)

def check(steps,folder,id):
    m=json.loads((folder/(id+'.json')).read_bytes())
    rig=Rig(m)
    if '--test' in sys.argv:
        channels=sys.argv[sys.argv.index('--test')+1].split(',')
        rig.channels={k:v for k,v in rig.channels.items() if k in channels}
        assert rig.channels
    issues=check_structure(m)
    if '--engine' in sys.argv:
        import check_engine_access as ca
        assert ca.inspect(folder/(id+'.json'),m)==1 and not ca.errors
    if steps:
        rig.sweep(steps)
        if not set(['--test','--pod','--power']).intersection(sys.argv):combined(rig,steps)
    issues.update(rig.report(mating))
    if issues:print(*sorted(issues),sep='\n',flush=True)
    if '--source' in sys.argv:
        g.bpy.ops.wm.open_mainfile(filepath=str(folder/'blender'/(id+'.blend')))
        imported_timing(g.bpy.context.scene,m,True)
    return issues
if __name__=='__main__':
    ids=[id for id in sys.argv if id in ('extrang',)]
    issues=set()
    for key in ids or ['extrang']:
        print(key,flush=True)
        issues.update(check(int(sys.argv[sys.argv.index('--')+1]),ROOT if '--site' in sys.argv else g.QA/'models',key))
    assert not issues,len(issues)
