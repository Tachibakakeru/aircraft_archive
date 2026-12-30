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
    rings=[]
    for j,y in enumerate(np.linspace(lo,hi,21)):
        x,z=edge(y)
        left=x-width+(.011 if j in (0,20) else 0)
        # narrow rolled lip, with a short seating land inside the trailing edge
        rings.append([(left,y,z-.002),(left,y,z+.002),(x+.011,y,z+.002),(x+.011,y,z-.002)])
    strip(rud['e'],PREFIX+'fixed blade',rings,[.35,.47,.56],True)
    for i,y in enumerate(np.linspace(lo+.016,hi-.016,3)):
        x,z=edge(y)
        oval(rud['e'],PREFIX+'fastener '+str(i+1),[x-width*.2,y,z],[.006,.006,.0035],[.76,.81,.86],2)
    mid=(lo+hi)/2
    x,z=edge(mid)
    v=dict(control='rudder',fixedYaw=True,point=[x,mid,z],camera=[2.16,1.36,max(.65,(hi-lo)*2.8)],
           label={'zh':'地面調整片（隨方向舵）','en':'Ground-set tab · follows rudder','ja':'地上調整タブ（方向舵と連動）'})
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
    scene.frame_set(1)
    dest=folder/'blender'/(k+'.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    export()
    scene=open_scene(dest)
    assert bpy.data.objects[PREFIX+'fixed blade'].parent.name=='rudder'
    print('DONE',k,flush=True)

if __name__=='__main__':
    for k in ROWS:
        src=M/(k+'.json')
        data=json.loads(src.read_bytes())
        if '--' in sys.argv:
            export_fixed(k,data,Path(sys.argv[-1]).resolve())
        else:
            build(k,data)
            src.write_bytes((json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n').encode())

