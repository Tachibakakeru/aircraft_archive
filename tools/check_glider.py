"""Independent sweeps of packed sailplanes, including closed brake boxes."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_transport_motion import *
from glider_structure import QA,bpy,Vector,Matrix,timeline

def mating(k,a,b,t):
    if k=='mast':
        return ((a,t)==('Shaft','Flange') and b=='prop' or
                (a,t)==('Pedestal','Pedestal plinth') and b=='hull')
    if k=='strut' and b=='wheel':
        return a in ('Axle cap','Fork','Sliding tube') and t in ('Brake disc','Fastener','Wheel axle')
    if k.startswith(('wheel_bay','power_bay')) and b=='hull':
        return a in ('Hinge sleeve','Door lug') and t in ('Bay seal','Bay surround')
    if k.endswith('wheel') and b=='hull':
        return a in ('Fastener','Wheel axle') and t in ('Fork','Tail fork')
    if k.startswith('hood_') and b=='hull':return a=='Hood tang' and t in ('Hood shaft','Hood bearing')
    if k=='rudder' and b=='hull':return a=='Rudder link' and t=='Rudder hinge'
    if k.startswith('brake_'):
        return a=='Blade' and b.startswith(k+'_arm') and t=='Pin'
    return False

def imported_timing(scene,m,source=False,tracks=timeline):
    scale=m['meta']['overall']/12
    rate=scene.render.fps/scene.render.fps_base
    pivots={r['id']:dict(r) for r in m['surfaces']}
    controls={k:tracks(k) for k in (a['id'] for a in m['controls'])}
    for k,r in pivots.items():
        if r.get('rpm'):
            r.update(channel='spin',angle=np.pi*2)
    peak=(0,None)
    n=0
    for frame in range(241):
        t=frame/60
        f=(frame+1)*(1 if source else rate/60)
        scene.frame_set(int(f),subframe=f-int(f))
        cmd={k:np.interp(t,*zip(*track)) for k,track in controls.items()}
        cmd['spin']=min(1,t)
        if 'pitchTrim' in m['meta']:
            from pitch_trim import demo
            cmd['trim']=demo(frame/240)
        for k,r in pivots.items():
            ref=pose(pivots,k,cmd)
            matrix=scene.objects[k].matrix_world
            for point in (np.zeros(3),np.array([.289,.22,-.147])):
                expected=ref@np.r_[r['pv']+point/scale,1.]
                x,y,z=matrix@Vector((point[0],-point[2],point[1]))
                error=np.linalg.norm(expected[:3]*scale-[x,z,-y])
                if error>peak[0]:peak=error,(k,frame)
                n+=1
    print('BLEND' if source else 'GLB',n,'probes, max mm',peak[0]*1000,peak[1],flush=True)
    assert peak[0]<.0005

def trainer(rig):
    from ask21b_frame import Trainer
    g=Trainer.__new__(Trainer)
    scale=g.L/12
    area=sum(g.section_at((i+.5)*.001)[1] for i in range(8500))*.002
    print('Projected area',area,flush=True)
    assert abs(area-17.95)<.01
    for k,diameter in [('wheel',.38),('nosewheel',.302),('tailwheel',.21)]:
        v=rig.at(k,{})[0]*scale
        assert abs(np.ptp(v[:,1])-diameter)<.0001
        if k!='tailwheel':assert abs(v[:,1].min())<.0002
    for tag in ['L','R']:
        k='brake_'+tag
        def blade(q):
            v,_,_,offsets=rig.data[k]
            i=next(i for i,e in enumerate(rig.s[k]['e']) if e['name'].split('.')[0]=='Blade')
            return rig.at(k,dict(spoilers=q))[0][offsets[i]:offsets[i+1]]*scale
        v=blade(1)
        assert abs(np.ptp(v[:,2])-1.36)<.003
        gaps=[]
        for x,h,y in v:
            surf=g.section(abs(y),g.L*.5-x,1,1)
            gaps.append(h-surf.z)
        print(tag,'airbrake bottom gap',min(gaps),flush=True)
        assert .025<=min(gaps)<=.035
    for ch,k,limits in [('ailerons','aileron_L',[-12.4,33.9]),('ailerons','aileron_R',[33.9,-12.4]),
                        ('rudder','rudder',[-27.8,27.8]),('elevators','elevator',[-16.2,22.6])]:
        for cmd,value in zip([-1,1],limits):
            r=rig.s[k]
            rot=pose(rig.s,k,{ch:cmd})[:3,:3]
            assert np.max(abs(rot-np.array(Matrix.Rotation(np.deg2rad(value),3,Vector(r['ax'])))))<1e-5

def racer(id,rig,steps):
    from importlib import import_module
    cls=getattr(import_module(id+'_frame'),{'as33me':'AS33','ventus3':'Ventus','arcus':'Arcus'}[id])
    g=cls.__new__(cls)
    scale=g.L/12
    area=sum(g.section_at((i+.5)*.001)[1] for i in range(int(g.span*500)))*.002
    print('Projected area',area,flush=True)
    assert abs(area-g.area)<.01
    for k,radius in [('wheel',g.wheels[1]),('tailwheel',g.wheels[3])]:
        v=rig.at(k,{})[0]*scale
        print(k,'ground mm',v[:,1].min()*1000,flush=True)
        assert abs(np.ptp(v[:,1])-radius*2)<.0008
        assert abs(v[:,1].min())<.0004
    group=[k for k in rig.s if rig.follows(k,'flaps') or rig.follows(k,'ailerons')]
    for t in np.linspace(0,1,steps+1):
        for r in (-1,1):
            rig.sample(dict(ailerons=r,flaps=t),'combined'+str(r),t,group)
    for k,ch,leaf,direction in [('wheel','gear','wheel_bay',-1),('prop','mast','power_bay',1)]:
        if k not in rig.s:continue
        cmd={ch:1}
        skin=rig.enclosure([i for i in rig.s if i.startswith(leaf)],cmd)
        points=rig.at(k,cmd)[0]
        # The thin centre seam is open between the two lids. Check
        # for exposed sections, allowing a 3 mm gap along this seam.
        count=0
        for pt in points:
            if abs(pt[2]*scale)<.003:continue
            if skin.ray_cast(Vector(pt),Vector((0,direction,0)))[2] is None:count+=1
        print(k,'visible through bay',count,len(points),flush=True)
        assert not count

def shell_check(m):
    from check_transport_motion import decode
    def overlap(aa,bb):
        a,af,na,_=decode(aa)
        b,bf,nb,_=decode(bb)
        hits=tree(a,af).overlap(tree(b,bf))
        return sorted({(str(na[i]),str(nb[j])) for i,j in hits})
    skin=[e for e in m['parts']['fuselage'] if e['name'].split('.')[0] in (
        'Keel','Crown','Wheel shoulder','Bay surround','Tail cone')]
    cockpit=[e for e in m['parts']['cockpit'] if e['name'].split('.')[0] not in (
        'Hood bearing','Bearing base','Sill seal','Hood shaft')]
    return overlap(cockpit,skin)

def check(id,steps):
    folder=QA/'models' if '--stage' in sys.argv else ROOT
    m=json.loads((folder/(id+'.json')).read_bytes())
    print('cabin skin',shell_check(m),flush=True)
    assert not shell_check(m)
    if '--skin' in sys.argv:return
    rig=Rig(m)
    rig.sweep(steps)
    if id=='ask21b':trainer(rig)
    else:racer(id,rig,steps)
    if '--source' in sys.argv:
        bpy.ops.wm.open_mainfile(filepath=str(folder/'blender'/(id+'.blend')))
        imported_timing(bpy.context.scene,m,True)
    issues=rig.report(mating)
    print(*sorted(issues),sep='\n',flush=True)
    assert not issues,len(issues)

if __name__=='__main__':
    if '--skin' in sys.argv:
        for id in ('ventus3','arcus','as33me','ask21b'):
            print(id,flush=True)
            check(id,0)
    else:check(sys.argv[-1],int(sys.argv[-2]))
