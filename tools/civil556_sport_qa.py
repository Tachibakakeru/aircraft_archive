"""Read back the v2 data; swept parts are measured with the viewer's parent order."""
from civil556_sport import *
def moved(m,s,p,t):
    while True:
        o=np.array(s['pv'])
        u=t.get(s.get('channel'),0)
        if 'motion' in s:
            u=np.interp(u,*np.array(s['motion']).T)
        p=Rotation.from_rotvec(np.array(s['ax'])*s['angle']*u).apply(p-o)+o+np.array(s.get('travel',[0,0,0]))*u
        if 'parent' not in s:return p
        s=surf(m,s['parent'])
def contact(A,B):
    if np.any(A.max((0,1))<B.min((0,1))) or np.any(B.max((0,1))<A.min((0,1))):return False
    def narrow(a,b):
        return a[((a.max(1)>=b.min((0,1)))&(a.min(1)<=b.max((0,1)))).all(1)]
    A=narrow(A,B)
    if not len(A):return False
    B=narrow(B,A)
    if not len(B):return False
    a,b=np.where(((A.max(1)[:,None]>=B.min(1))&(A.min(1)[:,None]<=B.max(1))).all(2))
    if not len(a):return False
    def edge(e,f):
        u=f[:,1]-f[:,0];v=f[:,2]-f[:,0]
        def dot(x,y):return np.sum(x*y,axis=-1)
        for i in range(3):
            d=e[:,i-1]-e[:,i];w=e[:,i]-f[:,0]
            h=np.cross(d,v);r=np.cross(w,u);det=dot(h,u)
            a,b,t=[val/np.where(abs(det)>1e-13,det,1) for val in [dot(w,h),dot(r,d),dot(r,v)]]
            if np.any((abs(det)>1e-13)&(a>1e-7)&(b>1e-7)&(a+b<.9999999)&(t>1e-7)&(t<.9999999)):return True
        return False
    return edge(A[a],B[b]) or edge(B[b],A[a])
def tris(m,s,g,t):
    return np.concatenate([(moved(m,s,P(e),t) if s else P(e))[I(e)] for e in g])
def qa(d):
    k=d['id'];m=load(k);n=load(k,1);check(d,m,n)
    hub=next(s for s in m['surfaces'] if s.get('rpm'))
    ax=np.array(hub['ax']);o=np.array(hub['pv'])
    blade=surf(m,'blade_0')
    b=np.vstack([P(e) for e in blade['e']])
    levels=[]
    for p in np.linspace(-1,1,11):
        v=moved(m,blade,b,{'pitch':p})-o
        l=v@ax;rad=np.linalg.norm(v-l[:,None]*ax,axis=1)
        levels.append([min(o[1]+l*ax[1]-rad*np.hypot(ax[0],ax[2])),min(l)])
    gap,limit=np.min(levels,0)
    cowl=max(np.max((P(e)-o)@ax) for e in m['parts']['engine'])
    print(k,'prop ground/cowl gap',round(gap,4),round(limit-cowl,4))
    assert gap>0 and limit>cowl
    assert len([s for s in m['surfaces'] if s.get('parent')==hub['id']])==d['B']
    if k=='rv8':print('engine cylinder count',sum(e['name'].startswith('Powerplant Cylinder') for e in m['parts']['engine']))
    for s in m['surfaces']:
        ch=s.get('channel')
        if ch not in ('flaps','ailerons','elevators','rudder') or s['part']=='gear' or s['id'].startswith('yaw'):continue
        p=P(s['e'][0]);a=p[p[:,0].argmin()][None];v=moved(m,s,a,{ch:1})-a
        if ch=='ailerons':assert v[0,1]*(1 if s['id'].endswith('_R') else -1)>0
        if ch=='flaps':assert v[0,1]<0
        if ch=='elevators':assert v[0,1]>0
        if ch=='rudder':assert v[0,2]>0
        print(s['id'],np.round(v[0,2 if ch=='rudder' else 1],3),end=' ')
    print()
    for sign,side in ([] if k=='gb1' else [(-1,'L'),(1,'R')]):
        f=surf(m,'flap_'+side)
        main=[e for e in f['e'] if re.search('flap',e['name'],re.I) and 'bracket' not in e['name'].lower()]
        plates=[e for e in m['parts']['wing'] if re.search('bracket|track|fairing',e['name'],re.I) and (sign*P(e)[:,2]).min()>0]
        if plates and main:
            fix=tris(m,None,plates,{})
            print('flap/fixed brackets',len(plates),[i for i in range(21) if contact(tris(m,f,main,{'flaps':i/20}),fix)])
    if k=='vl3':
        for side in 'LRN':
            s=surf(m,'wheel_'+side)
            q=np.vstack([P(e) for e in s['e']]);end=moved(m,s,q,{'gear':1})
            print('stowed',side,np.round([end.min(0),end.max(0)],3))
        s=surf(m,'wheel_N')
        for side in 'LR':
            u=surf(m,'nose_door_'+side)
            print('tire/door',side,[i for i in range(51) if contact(tris(m,s,s['e'],{'gear':i/50}),tris(m,u,u['e'],{'gear':i/50}))])
    print(flush=True)
if __name__=='__main__':
    for d in profiles:
        if not sys.argv[1:] or d['id'] in sys.argv[1:]:qa(d)
