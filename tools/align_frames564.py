"""Compare exterior baked animation channels with their GLB clocks, in Blender.
Use -- --install only after reviewing the dry-run timing reports. No GLB rewrite.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import sys

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from refine_reversers557 import read_motion

WORK = ROOT / 'models_src/review563/timing'
WORK.mkdir(parents=True, exist_ok=True)
ALIASES = {'a321':'a321_gear','a319n':'a319neo','a320n':'a320neo','a321n':'a321neo'}
TOL = 6e-5


def coordinates(c):
    a = np.empty((len(c.keyframe_points), 2), dtype='f')
    c.keyframe_points.foreach_get('co', a.ravel())
    return a


def curves(ob, path):
    ad = ob.animation_data
    if not ad or not ad.action or len(ad.action.layers) != 1:
        return []
    strips = ad.action.layers[0].strips
    if len(strips) != 1:
        return []
    bag = strips[0].channelbag(ad.action_slot)
    return sorted([c for c in bag.fcurves if c.data_path == path], key=lambda c:c.array_index) if bag else []


def error(path, a, vals):
    if path == 'location':
        b = a[:,[0,2,1]] * [1,1,-1]
    elif path == 'scale':
        b = a[:,[0,2,1]]
    elif path == 'rotation_quaternion':
        b = a[:,[1,3,2,0]] * [1,1,-1,1]
    else:
        b = np.column_stack((a[:,[1,3,2]] * [1,1,-1] * np.sin(a[:,:1]/2), np.cos(a[:,0]/2)))
    delta = np.max(abs(b - vals), axis=1)
    if path.startswith('rotation'):
        delta = np.minimum(delta, np.max(abs(b + vals), axis=1))
    return float(delta.max())


def evaluate(cs, frames):
    return np.array([[c.evaluate(float(f)) for f in frames] for c in cs],dtype='d').T


def load(p):
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    return bpy.context.scene


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def animation_digest():
    """Hash every channel's key times, values and interpolation, including sparse keys."""
    h = hashlib.sha256()
    for action in sorted(bpy.data.actions,key=lambda a:a.name):
        h.update(action.name.encode())
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for c in bag.fcurves:
                        h.update(f'{c.data_path}/{c.array_index}'.encode())
                        h.update(coordinates(c).tobytes())
                        inter = np.empty(len(c.keyframe_points),dtype=np.int32)
                        c.keyframe_points.foreach_get('interpolation',inter)
                        h.update(inter.tobytes())
    return h.digest()


def inspect(k, install):
    stem = ALIASES.get(k,k)
    blend = ROOT / 'models/blender' / (stem+'.blend')
    glb = ROOT / 'models/glb' / (stem+'.glb')
    blob = glb.read_bytes()
    doc = json.loads(blob[20:20+int.from_bytes(blob[12:16],'little')])
    if not doc.get('animations'):
        return dict(id=k, count=0, late=[], skipped=[], sync=0, note='static GLB')
    doc, tracks = read_motion(blob)
    sc = load(blend)
    fps = sc.render.fps/sc.render.fps_base
    # A channel may end before the clip (e.g. the independent trim demo).
    report = dict(id=k, count=len(tracks), late=[], skipped=[], sync=0, sparse=0, other=0)
    fixes = []
    for (name,prop),(t,vals) in tracks.items():
        ob = sc.objects.get(name)
        if not ob:
            report['other'] += 1
            continue
        path = {'rotation':'rotation_'+ob.rotation_mode.lower(), 'translation':'location','scale':'scale'}[prop]
        cs = curves(ob,path)
        n = len(t)
        if n < 3 or not cs or not all(len(c.keyframe_points)==n for c in cs):
            report['sparse'] += 1
            continue
        points = [coordinates(c) for c in cs]
        frames = np.rint((t-t[0])*fps)+sc.frame_start
        if all(np.array_equal(a[:,0],frames) for a in points):
            report['sync'] += 1
            continue
        if not all(np.array_equal(a[:,0],frames+1) for a in points):
            report['other'] += 1
            continue
        label = name+' / '+path
        if (len(cs)!=vals.shape[1] or [c.array_index for c in cs]!=list(range(len(cs)))
            or len(doc['animations'])!=1 or not np.all(np.diff(frames)==1)
            or frames[-1]>sc.frame_end or abs(t[0]*fps-sc.frame_start)>.0001
            or sc.frame_start!=1 or ob.animation_data.action.users!=1
            or any(c.modifiers or c.mute for c in cs)):
            report['skipped'].append([label,'not full'])
            continue
        inter = np.empty(n,dtype=np.int32)
        for c in cs:
            c.keyframe_points.foreach_get('interpolation',inter)
            if not np.all(inter==1):
                break
        else:
            e = error(path,evaluate(cs,frames+1),vals)
            before = error(path,evaluate(cs,frames),vals)
            if e<TOL and before>max(1.e-7,5*e):
                report['late'].append([label,before,e,n])
                fixes.append((name,path,cs,points,frames,vals))
                continue
            report['skipped'].append([label,e,before])
            continue
        report['skipped'].append([label,'nonlinear'])
    if not fixes or not install:
        return report
    old = json.loads((WORK/(k+'.json')).read_text(encoding='utf8'))
    assert old['late']==report['late'] and not report['skipped'], (k, report['skipped'])
    source = digest(blend)
    objects = set(sc.objects.keys())
    target = WORK / blend.name
    for name,path,cs,points,frames,vals in fixes:
        for c,a in zip(cs,points):
            a[:,0] = frames
            c.keyframe_points.foreach_set('co',a.ravel())
            c.update()
        assert error(path,evaluate(cs,frames),vals)<TOL
    sc.frame_set(sc.frame_current)
    expected = animation_digest()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
    sc = load(target)
    assert objects==set(sc.objects.keys())
    assert animation_digest()==expected, k
    for name,path,_,points,frames,vals in fixes:
        cs = curves(sc.objects[name],path)
        assert len(cs)==len(points)
        assert all(np.array_equal(coordinates(c),a) for c,a in zip(cs,points))
        assert error(path,evaluate(cs,frames),vals)<TOL
    assert source==digest(blend)
    target.replace(blend)
    report['verified']=True
    return report


def summary(fleet):
    """Require matching preflight, saved-file and installed-file results."""
    rows = []
    for aircraft in fleet['aircraft']:
        k = aircraft['id']
        def report(suffix):
            return json.loads((WORK/(k+suffix+'.json')).read_bytes())
        before, after = report(''), report('-final')
        fixed = before['late']
        assert not before['skipped'] and not after['late'] and not after['skipped'], k
        assert before['sync'] + len(fixed) == after['sync'], k
        assert before['count'] == after['count'] == after['sync'] + after['sparse'], k
        if fixed:
            saved = report('-verified')
            assert saved['verified'] and saved['late'] == fixed, k
        pitch = sum(name.endswith('rotation_axis_angle') for name,*_ in fixed)
        assert pitch in (0,len(fixed)), k
        rows.append([k,aircraft['name'],ALIASES.get(k,k)+'.blend',before['count'],
                     after['sync'],after['sparse'],len(fixed)-pitch,pitch,
                     sum(x[3] for x in fixed),max((x[2] for x in fixed),default=0)])
    with (ROOT/'docs/frames564.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['機型代碼','機型','Blender 檔','GLB 軌道','逐格時間已對齊','稀疏或非等長未搬動',
                    '反推修正軌道','反槳及螺距修正軌道','修正取樣數','修正軌道最大分量誤差'])
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument('--install',action='store_true')
    mode.add_argument('--confirm',action='store_true')
    mode.add_argument('--summary',action='store_true')
    ap.add_argument('--slice',default='0/1')
    ap.add_argument('ids',nargs='*')
    args = ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    idx,total = map(int,args.slice.split('/'))
    fleet = json.loads((ROOT/'data/fleet.json').read_bytes())
    if args.summary:
        return summary(fleet)
    ids = args.ids or [a['id'] for a in fleet['aircraft']]
    for k in ids[idx::total]:
        report = inspect(k,args.install)
        suffix = '-verified.json' if args.install else '-final.json' if args.confirm else '.json'
        if args.confirm:
            assert not report['late'] and not report['skipped'], k
        (WORK/(k+suffix)).write_text(json.dumps(report,ensure_ascii=False),encoding='utf8')
        print(k,report['count'],report['sync'],len(report['late']),len(report['skipped']),flush=True)


if __name__=='__main__':
    main()
