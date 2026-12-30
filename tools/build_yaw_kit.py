"""Build the cockpit mount and exterior rudder overlay, without modifying donor files.
Run from the project root: python tools/build_yaw_kit.py
"""
import json
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.ndimage import maximum_filter, minimum_filter
from build_civil539 import P, I, pack, section_at, TAB_CUTS, cut_yaw_tab

def read(path):
    return json.loads(Path(path).read_bytes())

def mount(c, key):
    # Optional builder-installed spring adjuster, facing aft below the panel.
    if key=='rv10':return [-.253,.501,-.596,.59,0]
    if key=='rv14':return [.179,.491,-.602,.57,0]
    # Look for level support on the actual triangulated top of the pedestal.
    # Dynamic hardware and screens are keep-out zones. Invert Y for ceiling mounts.
    up = -1 if key in ('bn2','dhc6-400','dhc6300g') else 1
    x,y,z = c['views'][3]['target']
    if key in ('dhc6-400','dhc6300g','bn2'):
        x,y,z = 0,-1.45,-.24
    if up==1 and (y>.94 or y<.15):
        x,y,z=0,.48,-.14
    if key in ('an12','an10','an8'):
        x,y,z=(-1.08,.59,-.35) if key=='an10' else (-1.19,.55,.68)
    if abs(x)<.35: x=0
    # 1 cm raster. A 13x11 cm console needs a 15x13 cm keep-out.
    X,Z=np.mgrid[-36:37,-25:70]
    h=np.full(X.shape,-5.)
    blocked=np.zeros(X.shape,bool)
    for mesh in c['meshes']:
        pts=P(mesh)
        if mesh.get('repeatZ'):
            pts[:,2]+=min(mesh['repeatZ'],key=lambda t:abs(t-z))
        pts[:,1]*=up
        pts[:,0]=(pts[:,0]-x)*100
        pts[:,2]=(pts[:,2]-z)*100
        tri=pts[I(mesh)]
        lo,hi=tri.min(1),tri.max(1)
        valid=(lo[:,0]<36)&(hi[:,0]>-36)&(lo[:,2]<69)&(hi[:,2]>-25)&(hi[:,1]>y-.39)&(lo[:,1]<y+.35)
        if not valid.any():continue
        if mesh.get('joint'):
            l,r=pts.min(0),pts.max(0)
            blocked|=(X>l[0]-2)&(X<r[0]+2)&(Z>l[2]-4)&(Z<r[2]+5)
        # Rasterise in batches, including hidden supports but not the windshield.
        a=tri[valid]
        p=a[:,0]
        b=a[:,1]-p
        d=a[:,2]-p
        det=b[:,0]*d[:,2]-b[:,2]*d[:,0]
        ok=np.abs(det)>1e-7
        for j in np.where(ok)[0]:
            t=a[j]
            l=np.ceil(t.min(0)).astype(int)
            r=np.floor(t.max(0)).astype(int)
            if l[0]>r[0] or l[2]>r[2]:continue
            ix=np.s_[max(0,l[0]+36):r[0]+37,max(0,l[2]+25):r[2]+26]
            dx,dz=X[ix]-p[j,0],Z[ix]-p[j,2]
            u=(dx*d[j,2]-dz*d[j,0])/det[j]
            v=(dz*b[j,0]-dx*b[j,2])/det[j]
            height=p[j,1]+u*b[j,1]+v*d[j,1]
            np.maximum(h[ix],np.where((u>=-1e-6)&(v>=-1e-6)&(u+v<=1.000001),height,-5),out=h[ix])
    for scale in (1,.77,.60):
        size=(int(7*scale)*2+1,int(6*scale)*2+1)
        peak=maximum_filter(h,size)
        low=minimum_filter(h,size,mode='constant',cval=-5)
        score=(abs(peak-y)*1.3+np.abs(X)*.004+np.abs(Z-31)*.005+
               (peak-low)*5+maximum_filter(blocked,size)*10)
        a,b=np.unravel_index(score.argmin(),score.shape)
        if score[a,b]<.98 and peak[a,b]-low[a,b]<.064 and peak[a,b]>-4:
            return [round(x+X[a,b]/100,4),round(up*peak[a,b],4),round(z+Z[a,b]/100,4),
                    up*scale,round(peak[a,b]-low[a,b],4)]
    return None

# Representative trim blade extents, NOT certified deflection limits.
CUTS = {
    'l410ng':(.21,.64,.26,15), 'phenom300ev':(.12,.63,.24,14),
    'citation':(.10,.68,.25,11.5), 'citationxls':(.10,.68,.25,11.5),
    'citationlat':(.14,.57,.27,13), 'm500':(.18,.68,.28,14),
    'm350':(.18,.68,.28,14), 'sr22':(.13,.47,.26,13),
    'sr22t':(.13,.47,.26,13), 'an14':(.25,.61,.24,14),
    'p2010':(.25,.58,.24,12),
    **dict.fromkeys('citationm2 cj1 cj2 cj3 cj4 citationcj3 citationcj4'.split(),(.16,.67,.26,13)),
}
# An existing yaw tab is kept intact. For a cut, retain the original rudder's
# parent transform. Offset fins (An-14) must be cut in blade-local coordinates.
def largest(s):
    return max(s['e'], key=lambda e:np.ptp(P(e)[:,1])*np.ptp(P(e)[:,0]))
def assembly(k,m,style):
    rudders=[s for s in m['surfaces'] if s['channel']=='rudder' and s['e'] and s['id'] not in ('fork','tiller')]
    r=max(rudders,key=lambda s:np.ptp(P(largest(s))[:,1]))
    out={'style':style}
    if k in ('rv10','rv14'):out['retrofit']=True
    if k in CUTS:
        if k=='an14':r=next(s for s in rudders if s['id']=='rudder_L')
        blade=largest(r)
        offset=(P(blade)[:,2].max()+P(blade)[:,2].min())/2
        move=np.array([0.,0.,offset])
        part=dict(blade)
        pack(part,P(part)-move)
        holder={'id':r['id'],'e':[part]}
        TAB_CUTS[k]=CUTS[k]
        cut_yaw_tab(m,k,holder)
        surf=m['surfaces'][-1]
        surf['pv'][2]+=float(offset)
        for e in holder['e']+surf['e']:
            pack(e,P(e)+move)
        out.update(replace=[r['id'],r['e'].index(blade),blade['name']],fixed=holder['e'],tab=surf)
    tab=next((s for s in m['surfaces'] if s['channel'] in ('yaw_trim','yawtrim')),None)
    # Use the dominant surface for multi-panel rudder closeups.
    s=tab or r
    e=tab['e'][0] if k in CUTS else largest(s)
    pts=P(e)
    ref=[]
    for y in np.linspace(*np.percentile([pts[:,1].min(),pts[:,1].max()],[5,95]),27):
        section=section_at(e,y)
        if len(section):
            edge=section[section[:,0]<=section[:,0].min()+.0001]
            ref.append(edge.mean(0).round(5).tolist())
    assert len(ref)>12,k
    out['key']=tab['channel'] if tab else 'yaw_trim'
    out['mode']='tab' if tab else 'spring' if k in SPRING else 'bias'
    out['view']=dict(hinge=s['id'],point=((pts.min(0)+pts.max(0))/2).round(5).tolist(),
        camera=[2.80 if tab else 2.64,1.29,round(max(.57,float(np.ptp(pts[:,1]))*(1.45 if tab else 1.82)),4)],
        reference=ref)
    return out

SPRING=set('rv10 rv14 pa28 warrior2 dakota arrow3 archerlx archerdx pilot100i c182 c182t c206 c208 c208b kodiak100 kodiak900'.split())
def build():
    config=read('tools/yaw_catalog.json')
    rows={k:style for style,keys in config.items() for k in keys}
    assert len(rows)==sum(map(len,config.values()))
    assert rows.keys()=={r['id'] for r in read('data/fleet.json')['aircraft']}
    kit={}
    for k,style in rows.items():
        if style=='none':continue
        entry=assembly(k,read('models/'+k+'.json'),style)
        cabin=read('models/interiors/'+k+'.json')
        entry['mount']=mount(cabin,k)
        kit[k]=entry
    assert all(r['mount'] for r in kit.values())
    print(Counter(r['mode'] for r in kit.values()))
    Path('models/yaw-kit.json').write_text(json.dumps(kit,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf8')
if __name__=='__main__':build()
