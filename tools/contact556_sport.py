r"""Local v556 contact repairs. No family generator, assembly or camera rebuild.
D:\blender.exe -b --factory-startup -t 1 -P tools/contact556_sport.py -- [--apply] ids
python -B tools/contact556_sport.py --verify checks idempotence without Blender.
Uses scan poses, or samples the affected hinges if poses are not yet available.
"""
from pathlib import Path
from base64 import b64decode,b64encode
from collections import Counter,defaultdict
import json,sys,math
import numpy as np
if '--verify' not in sys.argv:
    from mathutils.bvhtree import BVHTree
    from mathutils import Matrix,Vector
root=Path(__file__).resolve().parents[1]
qa=root/'models_src/civil556'
names='slinghw vl3 husky gb1 fdf2 p2002 rv8'.split()
def P(e):
    return np.frombuffer(b64decode(e['q']),'<u2').reshape(-1,3)*e['qs']+e['qo']
def I(e):
    return np.frombuffer(b64decode(e['i']),'<u%d'%e['iw']).reshape(-1,3)
def edit(e,p):
    if np.max(abs(P(e)-p))<1e-7:return
    o=p.min(0);s=np.maximum(np.ptp(p,axis=0),1e-9)/65535
    a=np.rint((p-o)/s).astype('<u2')
    i=I(e);u,v,w=(a*s)[i.T]
    assert np.all(np.linalg.norm(np.cross(v-u,w-u),axis=1)>1e-11),e['name']
    e.update(qo=o.tolist(),qs=s.tolist(),q=b64encode(a.tobytes()).decode())
def groups(m,inside):
    g=defaultdict(list)
    if inside:
        for e in m['meshes']:g[e.get('joint') or '*'].append(e)
    else:
        for a in m['parts'].values():g['*'].extend(a)
        for s in m['surfaces']:g[s['id']].extend(s['e'])
    return g
def repair(k,inner,m,g,r):
    if k in ('slinghw','fdf2') and not inner:
        # Relieve the inner horn progressively toward the aft edge. Maintain the
        # original spar, outer tip, hinge, chord length and right trim cut-out.
        for key in ['elevator_L','elevator_R']:
            for e in g[key]:
                p=P(e);a=np.abs(p[:,2])
                if a.min()>.52:continue
                cut=.318+.20*np.clip((r[key]['pv'][0]-p[:,0])/.60,0,1)
                p[:,2]=np.sign(p[:,2])*np.maximum(a,cut)
                edit(e,p)
    if k=='slinghw' and inner:
        for key in ('Gull wing port','Gull wing starboard'):
            # Re-seat the forward hinge just behind the A pillar and
            # outside the sill. Keep the window perimeter on its door.
            r[key]['pv']=[math.copysign(.614,r[key]['pv'][0]),.616,-.503]
    if k=='vl3' and not inner:
        # Cross-shaft at the crown of the firewall, not at the sill.
        r['canopy']['pv']=[3.298,2.545,0]
        for e in g['canopy']:
            p=P(e)
            if p[:,0].max() > 3.303:
                p[:,0]=np.minimum(p[:,0],3.303)
                edit(e,p)
    if k=='husky' and not inner:
        # Keep the intake lips behind the rotating spinner backplate.
        for e in g['*']:
            if e['name'].startswith('Air box'):
                p=P(e)
                if p[:,1].max()>2.742:
                    p[:,1]=2.665+(p[:,1]-2.665)*np.where(p[:,1]>2.665,.075/(p[:,1].max()-2.665),1)
                    edit(e,p)
        for side in ('L','R'):
            j='yaw_link_spring_'+side
            o=np.array(r[j]['pv'])
            for e in g[j]:
                p=P(e)
                if p[:,0].min()>3.4:continue
                # Reduce the end loop at the pedal eye; retain eye, coil and tether.
                t=np.clip((p[:,0]-o[0]-.004)/.034,0,1)
                if abs(p[t<.04,1]-o[1]).max(initial=0)<.013:continue
                p[:,1:]=o[1:]+(p[:,1:]-o[1:])*(.46+.54*t[:,None])
                edit(e,p)
    if k in ('gb1','rv8') and not inner:
        # Square up the end of the drive at the prop flange, normal to shaft.
        a=r['prop'];o=np.array(a['pv']);axis=np.array(a['ax'])
        rear=min(((P(e)-o)@axis).min() for e in g['prop'] if e['name']=='Prop shaft')
        for e in g['*']:
            if e['name']=='Powerplant Drive':
                p=P(e);u=(p-o)@axis
                if u.max()>rear-.002:
                    p-=np.outer((u-u.min())/np.ptp(u)*(u.max()-rear+.004),axis)
                    edit(e,p)
        if k=='gb1':
            # Realign axes with the outer hinge stations of the swept wing.
            for side,sign in (('L',1),('R',-1)):
                j=r['aileron_'+side]
                ax=np.array([-.0055*sign,.006*sign,-1])
                j['ax']=(ax/np.linalg.norm(ax)).tolist()
    if k in ('gb1','rv8') and inner:
        # Narrow the trim rocker along its depth about the existing pivot.
        for e in g['Stick trim']:
            p=P(e);o=np.array(r['Stick trim']['pv'])
            p[:,1:]=o[1:]+np.clip(p[:,1:]-o[1:],[-.0036,-.007],[.0036,.007])
            edit(e,p)
    if k=='fdf2' and not inner:
        for e in g['*']:
            if e['name'].startswith('Hinge pin'):
                p=P(e)
                if abs(p[:,2].mean())>4:
                    p[:,0]+=.96-p[:,0].mean()
                    edit(e,p)
    if k=='fdf2' and inner:
        for key,sign in [('Upper door -1',-1),('Upper door 1',1)]:
            for e in g[key]:
                p=P(e)
                if e['name']=='Door latch':
                    p[:,0]+=sign*.584-p[:,0].mean()
                    p[:,1]+=.635-p[:,1].mean()
                    p[:,2]+=.11-p[:,2].mean()
                    edit(e,p)
                if e['name']=='F2 piping':
                    p[:,0]+=sign*.594-p[:,0].mean()
                    p[:,1]+=.618-p[:,1].mean()
                    p[:,2]=np.where(p[:,2]<0,-.534,.456)
                    edit(e,p)
    if k=='p2002' and inner:
        for e in g['*']:
            if e['name']=='Roll hoop padding':
                p=P(e);p[:,1]+=1.044-p[:,1].mean()
                edit(e,p)
    if k=='rv8' and not inner:
        # Circular groove concentric with the pulley, set below the cable.
        for side in ('L','R'):
            key='yaw_link_sheave_'+side
            o=np.array(r[key]['pv'])
            for e in g[key]:
                if e['name']!='Groove':continue
                p=P(e);xy=p[:,:2]-o[:2]
                radius=np.max(abs(xy),axis=0)
                if max(radius)>.051:
                    p[:,:2]=o[:2]+xy*.0500/radius
                    edit(e,p)
        # Fit the travelling front gasket behind the fixed windshield bow;
        # the donor seal was shaped for a side-hinged, one-piece bubble.
        for e in g['bubble']:
            p=P(e)
            if e['name']=='Hood seal' and p[:,0].max()>1.5:
                p[:,1]+=.221*np.clip(1-(p[:,2]/.743)**2,0,1)
                p[:,0]=1.298-.24*(p[:,1]-2.4)+.032*(p[:,0]-1.98)
                edit(e,p)
            if e['name']=='Release.001' and p[:,0].min()<.5:
                edit(e,p+[.58,.072,0])
            if e['name'].startswith('Canopy rail') and abs(p[:,2]).min()<.72:
                p[:,2]+=.022*np.sign(p[:,2])
                edit(e,p)
        for e in g['*']:
            if e['name'] not in ('Frame reveal.002','Frame reveal.003','Turtle deck'):continue
            p=P(e)
            if abs(p[:,2]).max()>.68:
                rim=np.clip((p[:,0]+3.65)/1.8,0,1)
                p[:,2]*=1-.095*rim
                p[:,1]-=.046*rim
                edit(e,p)
def state_matrix(j,u):
    if j.get('motion'):u=np.interp(u,*np.asarray(j['motion']).T)
    o=Vector(j['pv']);rot=Matrix.Rotation(j.get('angle',0)*u,3,Vector(j['ax']))
    off=o-rot@o+float(u)*Vector(j.get('travel') or j.get('slide') or [0,0,0])
    return np.array(rot.transposed()),np.array(off)
def audit(k,key,m,g,r,targets,rows):
    # Only the selected joint groups are materialized for each unique pose.
    wanted=set(targets)
    wanted.update(b if a in targets else a for a,_,b,*_ in rows if a in targets or b in targets)
    if 'Stick trim' in targets:wanted.add(r['Stick trim']['parent'])
    if targets.intersection(['elevator_L','elevator_R']):wanted.add('rudder')
    if k=='vl3' and 'canopy' in targets:wanted.update(['cowl_L','cowl_R'])
    wanted.discard('*')
    if not wanted:return Counter()
    path=qa/'poses'/(k+'.json')
    poses=json.loads(path.read_bytes())[key] if path.exists() else []
    geom={};reports=Counter();base=set()
    allkeys=wanted|{'*'}
    for a in allkeys:
        if not g[a]:continue
        pts=[];tri=[];ids=[];n=0
        for e in g[a]:
            p=P(e);f=I(e)
            pts.append(p);tri.append(f.astype(np.int32)+n);n+=len(p);ids.extend([e['name']]*len(f))
        geom[a]=np.vstack(pts),np.vstack(tri).tolist(),ids
    def body(a,mat):
        p,f,_=geom[a]
        if mat is not None:p=p@mat[0]+mat[1]
        return BVHTree.FromPolygons(p.tolist(),f,all_triangles=True),p.min(0),p.max(0)
    rest={a:body(a,None) for a in geom}
    pairs=[(a,b) for a in sorted(geom) for b in sorted(geom) if a<b and (a in targets or b in targets)]
    seen=set()
    def test(mats,neutral=False):
        stamp=tuple((k,tuple(np.round(np.r_[a.flatten(),b],6))) for k,(a,b) in sorted(mats.items()))
        if stamp in seen:return
        seen.add(stamp)
        bodies=rest.copy()
        for a,mat in mats.items():
            if a in geom:bodies[a]=body(a,mat)
        for a,b in pairs:
            if not neutral and not (a in mats or b in mats):continue
            ta,lo,hi=bodies[a];tb,x,y=bodies[b]
            if (lo>y).any() or (x>hi).any():continue
            collisions={(a,geom[a][2][i],b,geom[b][2][j]) for i,j in ta.overlap(tb)}
            if neutral:base.update(collisions)
            else:reports.update(collisions-base)
    test({},True)
    for state,mat in poses:
        if not targets.intersection(mat):continue
        calc={}
        for a in wanted.intersection(mat):
            row=mat[a]
            if not row:continue
            rot=np.array(row[:12]).reshape(3,4)[:,:3];off=np.array(row[12:15])
            if a in targets and not r[a].get('parent'):
                # The saved matrix contains the old pivot. Recompute the offset
                # from the live hinge and retain its actual sampled rotation.
                j=r[a];v=np.array(j['pv'])
                if k=='gb1' and a.startswith('aileron_'):
                    rot,off=state_matrix(j,state.get('ailerons',0))
                elif not any(j.get(x) for x in ('tether','travel','slide','rpm')):off=v-v@rot
            calc[a]=rot,off
        test(calc)
    if not poses or ('canopy' in targets or 'bubble' in targets):
        chan={r[a].get('channel') for a in targets}-{None}
        for c in chan:
            for u in np.linspace(-1 if c in ['elevators','rudder','ailerons','trim'] else 0,1,51):
                test({a:state_matrix(r[a],u) for a in wanted if r[a].get('channel')==c and not r[a].get('parent')})
    print(k,key,'target poses',len(seen),'new contacts',len(reports),*reports.most_common(12),flush=True)
    return reports
def run(k,apply):
    scan=qa/'scan'/(k+'.json')
    data=json.loads(scan.read_bytes()) if scan.exists() else {}
    for inner,key in enumerate(('outer','inner')):
        path=root/'models'/('interiors' if inner else '')/(k+'.json')
        raw=path.read_bytes();m=json.loads(raw)
        g=groups(m,inner);r={j['id']:j for j in m['rig' if inner else 'surfaces']}
        rows=[row for row in data.get(key,{}).get('contacts',[]) if not row[4]]
        old={a:(json.dumps(r.get(a)),[(e['q'],e['qo'],e['qs']) for e in group]) for a,group in g.items()}
        repair(k,inner,m,g,r)
        changed={a for a,group in g.items() if a in old and old[a]!=(json.dumps(r.get(a)),[(e['q'],e['qo'],e['qs']) for e in group])}
        if '--verify' in args:
            print('verify',k,key,len(rows),'source contacts','pending changes',sorted(changed),flush=True)
            assert not changed
            continue
        targets=changed-{'*'}
        if '*' in changed:
            targets.update(dict(husky=['prop'],gb1=['prop'],rv8=['prop','bubble'],fdf2=['flap_L','flap_R'],p2002=['Mentor sliding hood']).get(k,[]))
        if '--probe' in args:
            targets.update(a for row in rows for a in (row[0],row[2]) if a!='*')
            keys={'slinghw':[['elevator_L','elevator_R'],['Gull wing port','Gull wing starboard']],
              'vl3':[['canopy'],[]],'husky':[['prop','yaw_link_pedal_L','yaw_link_pedal_R','yaw_link_spring_L','yaw_link_spring_R'],[]],
              'gb1':[['aileron_L','aileron_R','prop'],['Stick trim']],
              'p2002':[['canopy','oil_access'],['Mentor sliding hood']],
              'rv8':[['bubble','prop','yaw_link_sheave_L','yaw_link_sheave_R'],['Stick trim']],
              'fdf2':[['elevator_L','elevator_R','flap_L','flap_R'],['Upper door -1','Upper door 1']]}
            targets.update(keys[k][inner])
        if not targets and not rows:continue
        print(k,key,'changes',sorted(changed),'scan',len(rows),flush=True)
        reports=audit(k,key,m,g,r,targets,rows)
        if not apply or not changed or reports:continue
        # Verify that only geometry encoding and explicitly edited joint
        # fields differ from the fresh input; reject concurrent modifications.
        before=json.loads(raw);payload=json.dumps(m,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
        bg=groups(before,inner)
        for a in changed:
            for olde,e in zip(bg[a],g[a],strict=True):
                for x in ('qo','qs','q'):olde[x]=e[x]
        for j in before['rig' if inner else 'surfaces']:
            if j['id'] in changed:
                for x in ('pv','travel','slide','ax','angle'):
                    if x in r[j['id']]:j[x]=r[j['id']][x]
        assert before==m and json.loads(payload)==m
        tmp=path.with_suffix('.sport.tmp')
        try:
            tmp.write_bytes(payload)
            if raw!=path.read_bytes():raise RuntimeError('Concurrent change: retry '+str(path))
            tmp.replace(path)
        finally:
            if tmp.exists():tmp.unlink()
        print('patched',k,key,flush=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    for name in [k for k in names if k in args] or names:run(name,'--apply' in args)
