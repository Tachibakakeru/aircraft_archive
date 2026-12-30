"""Add ground-set trim details to real rudder meshes (not a pilot command).
python tools/ground_yaw.py, then blender -b -P tools/ground_yaw.py -- <stage folder>.
"""
import sys,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
M=ROOT/'models'
# Relative span and projection for the display, not maintenance dimensions.
ROWS={'c172':(.055,.216,.062),'bonanza':(.105,.305,.068),'sr20':(.24,.39,.058),
      'da20':(.25,.445,.045),'da40':(.29,.52,.044),'carboncub':(.22,.39,.078)}
PREFIX='Ground trim / '
# Span fractions from specific examples in docs/yaw544.md. Fasteners are
# visible on the metal installations only. No pilot-adjustable hinge.
PHOTO={'sling2':(.651,.738,.073,2),'pmentor':(.046,.261,.049,8),
       'explorer':(.151,.278,.027,0),'velise':(.144,.265,.024,0)}
ROWS.update({k:v[:3] for k,v in PHOTO.items()})

def detail(k,entries,edge,lo,hi,width,strip):
    # A folded outboard lip on D-ESBY. The composite examples have a short
    # square extension with a slightly radiused corner and no rivet row.
    count=PHOTO[k][3]
    color=[.67,.75,.8] if count else [.79,.84,.87]
    radius=width*(.16 if k=='sling2' else .07)
    rings=[]
    for y in np.linspace(lo,hi,49):
        x,z=edge(y)
        h=max(0,radius-min(y-lo,hi-y))
        w=width-radius+np.sqrt(max(0,radius**2-h*h))
        tip=z+w*(.135 if k=='sling2' else 0)
        rings.append([(x-w,y,tip-.002),(x-w,y,tip+.002),(x+.009,y,z+.002),(x+.009,y,z-.002)])
    strip(entries,PREFIX+'fixed blade',rings,color,True)
    r=.006 if k=='sling2' else .004
    for i,y in enumerate(np.linspace(lo+.02,hi-.02,count)):
        x,z=edge(y)
        off=.18*width
        z+=off*(.135 if k=='sling2' else 0)
        rings=[]
        for dz,factor in [(-.004,.68),(-.002,1),(.002,1),(.004,.68)]:
            rings.append([(x-off+r*factor*np.cos(t),y+r*factor*np.sin(t),z+dz)
                          for t in np.arange(16)*np.pi/8])
        strip(entries,PREFIX+'fastener '+str(i+1),rings,[.23,.31,.37],True)

def build(k,m):
    from build_civil539 import P,section_at,strip,oval
    rud=next(s for s in m['surfaces'] if s['id']=='rudder')
    rud['e']=[e for e in rud['e'] if not e['name'].startswith(PREFIX)]
    blade=rud['e'][0]
    a,b,width=ROWS[k]
    yy=P(blade)[:,1]
    lo,hi=yy.min()+np.array([a,b])*np.ptp(yy)
    # Trace the actual trailing edge, including the curved tubular rudder.
    def edge(y):
        cut=section_at(blade,y)
        l=cut[:,0].min()
        v=cut[cut[:,0]<l+.0005,2]
        return l,(v.min()+v.max())/2
    if k in PHOTO:
        detail(k,rud['e'],edge,lo,hi,width,strip)
    else:
        rings=[]
        for j,y in enumerate(np.linspace(lo,hi,21)):
            x,z=edge(y)
            left=x-width+(.011 if j in (0,20) else 0)
            rings.append([(left,y,z-.002),(left,y,z+.002),(x+.011,y,z+.002),(x+.011,y,z-.002)])
        strip(rud['e'],PREFIX+'fixed blade',rings,[.35,.47,.56],True)
        for i,y in enumerate(np.linspace(lo+.016,hi-.016,3)):
            x,z=edge(y)
            oval(rud['e'],PREFIX+'fastener '+str(i+1),[x-width*.2,y,z],[.006,.006,.0035],[.76,.81,.86],2)
    mid=(lo+hi)/2
    x,z=edge(mid)
    v=dict(control='rudder',fixedYaw=True,point=[x,mid,z],camera=[2.16,1.36,max(.65,(hi-lo)*2.8)],
           label={'zh':'地面調整片（隨方向舵）','en':'Ground-set tab · follows rudder','ja':'地上調整タブ（方向舵と連動）'})
    if k in PHOTO:
        v['camera']=[1.95,1.54,max(.48,(hi-lo)*2.45)]
        if k=='sling2':
            v['label']=dict(zh='地面調整片（D-ESBY 加裝）',en='Ground tab · D-ESBY retrofit',ja='地上調整タブ（D-ESBY 後付け）')
        if k=='velise':
            v['label']=dict(zh='方向舵後緣固定片（依實拍）',en='Fixed rudder strip · photo example',ja='方向舵後縁の固定片（実機写真例）')
    m['meta']['equipmentViews']=[e for e in m['meta'].get('equipmentViews',[]) if not e.get('fixedYaw')]+[v]

def export_fixed(k,m,folder):
    import bpy
    from sync_yaw import open_scene,vec,obj,mesh,material,unpack,export
    scene=open_scene(M/'blender'/(k+'.blend'))
    rud=next(s for s in m['surfaces'] if s['id']=='rudder')
    hinge=bpy.data.objects['rudder']
    scale=hinge.matrix_world.translation.x/rud['pv'][0]
    for child in list(hinge.children):
        if child.name.startswith(PREFIX):bpy.data.objects.remove(child,do_unlink=True)
    for e in rud['e']:
        if not e['name'].startswith(PREFIX):continue
        p,f=unpack(e)
        g=mesh(e['name'],[vec(v)*scale for v in p],f.tolist())
        o=obj(e['name'],g,hinge)
        o.location=-vec(rud['pv'])*scale
        o['partId']='vstab'
        g.materials.append(material(e['name'],e['c']))
    # Preserve aircraft-specific timing, including Velis' two-frame spacing.
    frames=range(scene.frame_start,scene.frame_end+1)
    from sync_yaw import curves
    c=next(c for c in curves(hinge) if c.data_path=='rotation_axis_angle' and c.array_index==0)
    before=[c.evaluate(f) for f in frames]
    scene.frame_set(1)
    dest=folder/'blender'/(k+'.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    export()
    scene=open_scene(dest)
    assert bpy.data.objects[PREFIX+'fixed blade'].parent.name=='rudder'
    for f,a in zip(frames,before):
        scene.frame_set(f)
        assert abs(bpy.data.objects['rudder'].rotation_axis_angle[0]-a)<1e-5
    print('DONE',k,flush=True)

if __name__=='__main__':
    for k in (PHOTO if '--photo' in sys.argv else ROWS):
        src=M/(k+'.json')
        data=json.loads(src.read_bytes())
        if '--' in sys.argv:
            export_fixed(k,data,Path(sys.argv[-1]).resolve())
        else:
            build(k,data)
            src.write_bytes((json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n').encode())

