"""SKY ARCHIVE v556. Rebuild from repository v2 donors, no remote dependencies.
Run from project root: python -B tools/civil556_special.py [id ...]
Local coordinates: X forward, Y up, Z starboard, fuselage length 12.
"""
import sys,json,math
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from build_civil539 import (tr,P,I,mesh,pack,box,oval,strip,joint,transform,
    allgroups,bounds,prune_quantized_faces,splitpane)
M=Path('models')
profiles=json.loads(Path(__file__).with_suffix('.json').read_bytes())
v=np.array
X,Y,Z=np.eye(3).tolist()
ink=[.018,.025,.036]; rubber=[.03,.033,.037]; steel=[.34,.405,.45]
al=[.68,.72,.77]; cream=[.95,.825,.565]; white=[.94,.966,.985]
red=[.71,.019,.016]; gold=[.99,.557,.015]; blue=[.012,.247,.57]; navy=[.013,.055,.14]
leather=[.29,.098,.036]; amber=[.98,.32,.008]; green=[.015,.67,.24]
sides=[(-1,'L'),(1,'R')]
def read(p):return json.loads(p.read_bytes())
def save(p,m,ext=False):
 t=p.with_suffix('.json.tmp')
 t.write_text(json.dumps(m,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf8')
 if ext:prune_quantized_faces(t)
 t.replace(p)
def unit(x):return x/np.linalg.norm(x)
def tube(g,n,a,b,r,c,rad=None,N=12):
 a,b=v(a),v(b);d=unit(b-a);u=unit(np.cross(d,np.eye(3)[np.argmin(abs(d))]))
 t=np.arange(N)[:,None]*math.tau/N
 ring=np.cos(t)*u+np.sin(t)*np.cross(d,u)
 strip(g,n,[a+ring*r,b+ring*(rad or r)],c,True)
def cable(g,n,ps,r,c):
 for a,b in zip(ps,ps[1:]):tube(g,n,a,b,r,c,N=8)
def loft(g,name,rows,c,z=0,N=40,power=1):
 rings=[]
 t=np.arange(N)*math.tau/N
 def shape(a):return np.sign(a)*abs(a)**power
 for x,y,h,w in rows:rings.append(np.stack([t*0+x,y+h*shape(np.cos(t)),z+w*shape(np.sin(t))],1))
 strip(g,name,rings,c,True)
def blade(g,o,a,r,c,root=.14,tip=cream):
 d=v([0,np.cos(a),np.sin(a)]);b=np.cross(X,d)
 for lo,hi,color in [(root,.901,c),(.901,1,tip)]:
  rings=[]
  for t in np.linspace(lo,hi,9):
   width=r*np.interp(t,[0,.27,.5,.85,.97,1],[.029,.072,.082,.058,.049,.021])
   mid=v(o)+r*(t*d-.032*t*t*b)
   q=.56-.35*t;f=np.cos(q)*b+np.sin(q)*v(X);l=np.cross(d,f)
   rings.append([mid+width*(np.cos(w)*f+.195*np.sin(w)*l) for w in np.arange(14)*math.tau/14])
  strip(g,'Prop blade' if lo==root else 'Prop blade.tip',rings,color,True)
def rotor(m,o,count,r,sgn,c):
 g=joint(m,'pusher' if sgn<0 else 'prop','engine',None,o,[sgn,0,0],0,rpm=520)
 tube(g,'Flange',v(o)-v(X)*.12,v(o)+v(X)*.12,.155,steel)
 for j in range(count):
  a=math.tau*j/count+.32
  tube(g,'Blade root',o,v(o)+v([0,np.cos(a),np.sin(a)])*r*.18,.069,al)
  blade(g,o,a,r,c)
 return g
def wheel(m,k,o,r,parent=None):
 g=joint(m,'wheel_'+k,'gear','wheels',o,[0,0,-1],math.tau*5,tr('機輪轉動','Wheel rotation','車輪回転'),**({'parent':parent} if parent else {}))
 rings=[]
 for h,b in [(-.39,.47),(-.4,.73),(-.32,.89),(-.18,.985),(0,1),(.18,.985),(.32,.89),(.4,.73),(.39,.47)]:
  rings.append([v(o)+r*v([b*np.cos(t),b*np.sin(t),h]) for t in np.arange(36)*math.tau/36])
 strip(g,'Tread',rings,rubber,True)
 for h in [-1,1]:
  for a,b,c in [(.42,.49,al),(.433,.36,steel),(.45,.19,al)]:
   tube(g,'Brake drum',o,v(o)+v(Z)*a*h*r,r*b,c,N=24)
  for t in np.arange(6)*math.tau/6:
   s=v(o)+r*v([.29*np.cos(t),.29*np.sin(t),.42*h]);tube(g,'Rim bolt',s,s+v(Z)*.045*h*r,.04*r,ink,N=6)
def retain(m,parts,keys):
 m['parts']={k:g if k in parts else [] for k,g in m['parts'].items()}
 m['surfaces']=[s for s in m['surfaces'] if s['id'] in keys]
 m['controls']=[c for c in m['controls'] if any(s['channel']==c['id'] for s in m['surfaces'])]
def gear(m,k,o,ax,angle,**kw):
 return joint(m,'gear_'+k,'gear','gear',o,ax,angle,tr('收起起落架','Retract gear','脚の収納'),**kw)
def bay(g,x0,x1,z,w,y):
 # Cut the lower shell and put a recessed liner round the swept tyre volume.
 idx=next((i for i,e in enumerate(g) if 'CFRP pod' in e['name']),-1);old=g.pop(idx);tmp=[]
 if not splitpane(g,tmp,old,[(0,x0,1),(0,x1,-1),(2,z-w,1),(2,z+w,-1),(1,y,-1)]):
  g.append(old);return
 box(g,'Recess roof',[(x0+x1)/2,y,z],[x1-x0,.015,2*w],ink)
def floatbody(g,n,z,rows,c):
 # Rows from stern to bow: keel, deck, half-beam. Hard chines and a convex crown.
 rings=[]
 for x,y,u,w in rows:
  rings.append([[x,y+(u-y)*h,z+w*b] for h,b in [(1,0),(.98,.78),(.90,.98),(.45,1),(.23,.94),(.16,.72),(0,0),(.16,-.72),(.23,-.94),(.45,-1),(.9,-.98),(.98,-.78)]])
 strip(g,n,rings,c,True)
def water(m,k,o,r):
 g=joint(m,'tiller'+k,'gear','rudder',o,Y,.43)
 tube(g,'Steering post',o,v(o)+v(Y)*.15,.035,steel)
 b=joint(m,'water'+k,'gear','water',o,Z,1.27,tr('放下水舵','Lower water rudders','水中舵を下げる'),parent='tiller'+k)
 x,y,z=o
 loft(b,'Retractable water rudder',[(x-r,y,.026,.012),(x-r*.9,y,r*.14,.021),(x-r*.35,y,r*.15,.021),(x,y,.038,.02)],navy,z)
def fireboss(m):
 retain(m,[p for p in m['parts'] if p!='gear'],[s['id'] for s in m['surfaces'] if s['part']!='gear'])
 # Landplane sits tail-low. Level the thrust line before installing float struts.
 R=Rotation.from_rotvec([0,0,-.13734])
 transform(m,lambda k,p,s:R.apply(p)+[0,.97,0])
 for p,g,s in allgroups(m):
  for e in g:
   if .56<e['c'][0]<.59 and e['c'][1]<.05:e['c']=gold+[1]
   elif 'stripe' in e['name'].lower():e['c']=navy+[1]
   if s and s['id'].startswith('blade_'):
    a=v([5.638,2.084,0]);a=R.apply(a)+[0,.97,0]
    q=P(e);r=np.linalg.norm(q[:,1:]-a[1:],axis=1);q[:,1:]=a[1:]+(q[:,1:]-a[1:])*(1+.513*np.maximum(0,1-.218/r[:,None]));pack(e,q)
 g=m['parts']['gear']
 for h,k in sides:
  z=h*1.62
  floatbody(g,'Wipline 10000 stepped float '+k,z,[(-3.65,.94,1.22,.183),(-3.27,.84,1.29,.24),(-2.2,.66,1.34,.32),(-.18,.48,1.36,.419),(-.17,.323,1.36,.42),(1.7,.34,1.36,.43),(3.62,.52,1.345,.39),(4.43,.69,1.32,.321),(5,.95,1.30,.18),(5.22,1.21,1.282,.023)],gold)
  bay(g,.116,1.431,z,.318,1.244)
  for side in [-1,1]:
   cable(g,'Chine guard',[(x,y,z+side*w) for x,y,w in [(-3.65,1.02,.184),(-2.2,.89,.32),(-.18,.78,.42),(1.7,.78,.43),(3.62,.9,.39),(4.43,.97,.32),(5,1.13,.18)]],.021,navy)
  for x in [-2.25,-1.45,-.52,.52,1.55,2.68,3.53]:
   tube(g,'Compartment lid',[x,1.308,z],[x,1.37,z],.136,steel,N=24)
   box(g,'Latch',[x,1.38,z],[.133,.022,.027],ink)
  for x,x2 in [(-1.18,-.63),(2.81,2.1)]:
   tube(g,'Main float strut',[x,1.31,z],[x2,1.83,.45*h],.092,navy)
   tube(g,'Diagonal lug',[x,1.31,z],[x2+.51,1.76,.47*h],.052,steel)
   tube(g,'Spreader',[x,1.21,0],[x,1.21,z],.06,al)
   # Anchor the cross bracing on the inboard spreader clevis. Keep the
   # diagonal taut and inboard of the descending flap, including mid stroke.
   top=1.95 if x<0 else -.79
   tube(g,'Spreader clevis',[x,1.21,h*1.174],[x,1.288,h*1.174],.031,steel)
   tube(g,'Tension wire',[x,1.28,h*1.174],[top,1.70,h*.316],.011,steel)
   tube(g,'Tie lug',[top,1.70,h*.316],[top+.15,1.818,h*.451],.032,navy)
  for j in range(3):box(g,'Boarding step',[-.97,1.47+j*.22,z-h*j*.31],[.46,.042,.18],steel)
  tube(g,'Fill riser',[.3,1.25,z],[.42,1.77,h*.46],.088,al)
  for j in [-1,1]:box(g,'Float well wall',[.771,.846,z+.32*j],[1.316,.797,.013],navy)
  for x,y,r,n,ax in [(.48,.335,.335,k,1.46),(5.18,.232,.232,'N'+k,2.24)]:
   # The forward fork swings around the float bow, outside the chine.
   pivot=[x if n==k else 4.99,.91 if n==k else 1.02,z]
   if n!=k:tube(g,'Bow trunnion',[4.99,1.02,z-.145],[4.99,1.02,z+.145],.058,steel)
   b=gear(m,n,pivot,Z,ax)
   stem=v(pivot)+.57*(v([x,y,z])-pivot)
   tube(b,'Oleo',pivot,[x,y,z] if n==k else stem,.06,steel)
   tube(b,'Chrome ram',pivot,(v(pivot)+[x,y,z])*.5,.082,al)
   tube(b,'Axle',[x,y,z-.17],[x,y,z+.17],.052,al)
   if n==k:
    for j in [-1,1]:wheel(m,k+('i' if j<0 else 'o'),[x,y,z+j*.155],r,'gear_'+n)
   else:
    # Leave the bolt circle clear for an entire wheel revolution.
    for j in [-1,1]:
     elbow=stem+[0,0,j*.15]
     tube(b,'Fork bridge',stem,elbow,.032,navy)
     tube(b,'Fork',elbow,[x,y,z+j*.15],.028,navy)
    wheel(m,n,[x,y,z],r,'gear_'+n)
  o=[-.25,.52,z]
  b=joint(m,'probe_'+k,'gear','scoop',o,Z,1.36,tr('伸出汲水管','Extend scoops','取水管を下げる'))
  tube(b,'Intake tube',o,[-.701,.52,z],.06,steel)
  tube(b,'Scoop mouth',[-.7,.52,z],[-.7,.38,z],.062,al)
  tube(b,'Bore',[-.7,.39,z],[-.7,.37,z],.049,ink)
  water(m,k,[-3.69,1.015,z],.72)
  for zz in [1.33,2.144]:
   loft(m['parts']['vstab'],'Auxiliary fin', [(-4.754,2.677,.336,.007),(-4.673,2.677,.614,.025),(-4.367,2.677,.523,.036),(-4.106,2.677,.084,.007)],gold,h*zz)
  tube(g,'Rudder hinge',[-3.557,1.099,z],[-3.701,1.107,z],.044,steel)
 loft(m['parts']['vstab'],'Ventral fin',[(-5.094,2.164,.306,.007),(-4.751,2.213,.338,.047),(-3.416,2.224,.071,.044)],navy)
 m['anchors']['gear']=[.48,.33,-1.78]
 m['meta'].update(wheelRadius=.335,betaProp=True,rollSpoilers=True,takeoffFlaps=.33)

def foil(g,n,h,rows,c):
 # Stations: span, chord plane, leading/trailing X, half thickness.
 rings=[]
 for z,y,x,f,t in rows:
  rings.append([[x-(x-f)*a,y+t*b,h*z] for a,b in [(0,0),(.018,.42),(.088,.78),(.23,.985),(.38,1),(.55,.81),(.72,.57),(.93,.2),(1,.07),(1,-.07),(.78,-.31),(.5,-.57),(.25,-.73),(.1,-.64),(.025,-.37)]])
 strip(g,n,rings if h==1 else rings[::-1],c,True)
def fin(m,rows,c,accent):
 a=m['parts']['vstab'];x=rows[0][-1]
 b=joint(m,'rudder','vstab','rudder',[x,rows[0][0],0],Y,.46,tr('方向舵','Rudder','方向舵'))
 for g,name,k in [(a,'Fin',0),(b,'Rudder',1)]:
  rs=[]
  for y,le,te,hx in rows:
   u,w=(le,hx+.012) if k==0 else (hx-.012,te)
   rs.append([[(u+w)/2+(u-w)*np.cos(t)/2,y,-np.sin(t)*(.078 if k==0 else .048)] for t in np.arange(32)*math.tau/32])
  strip(g,name,rs,c if k==0 else accent,True)
def wings(m,span,y,x,f,j,split,c,accent,suffix='',biplane=False):
 a=m['parts']['wing']
 for h,k in sides:
  start=.09 if biplane else 1.24
  foil(a,'Centre section '+suffix,h,[(0,y,x,f,.154),(start,y,x,f,.154)],c)
  foil(a,'Wing '+suffix,h,[(start,y,x,j+.018,.154),(span-.77,y,x,j+.018,.136)],c)
  foil(m['parts']['wingtip'],'Round tip '+suffix,h,[(span-.765,y,x,f,.134),(span-.48,y,x-.046,f+.09,.124),(span-.2,y,x-.194,f+.33,.102),(span-.044,y,x-.494,f+.701,.061),(span,y,x-.83,x-.96,.018)],accent)
  oval(m['parts']['wingtip'],'Position lamp',[x-.68,y,h*(span-.074)],[.085,.045,.057],red if h<0 else green)
  for z0,z1,roll in [(start,split,False),(split,span-.77,True)]:
   if biplane and not roll:dst=a
   else:
    ch='ailerons' if roll else 'flaps'
    label=tr('副翼','Ailerons','補助翼') if roll else tr('襟翼','Flaps','フラップ')
    dst=joint(m,('aileron_' if roll else 'flap_')+suffix+k,'wing',ch,[j,y,h*z0],Z,-h*.355 if roll else .52,label)
   foil(dst,'Trailing panel '+suffix,h,[(z0+.012,y,j-.012,f,.053),(z1-.014,y,j-.012,f,.051)],c)
   for z in [z0+.16,z1-.16]:tube(a,'Hinge knuckle',[j,y,h*z],[j,y,h*(z+.067)],.019,steel)
def seamax(m):
 retain(m,['cockpit','windshield'],['canopy'])
 transform(m,lambda k,p,s:p*[1,.97,1.12]+[-.04,-.06,0])
 d=m['parts'];g=d['fuselage']
 floatbody(g,'M22 planing hull',0,[(-4.96,1.17,1.26,.05),(-4.2,.98,1.28,.164),(-2,.715,1.053,.285),(-1,.593,1.013,.42),(.65,.54,1.47,.901),(.66,.338,1.47,.901),(1.67,.353,1.64,1.144),(3.47,.45,1.57,1.21),(4.62,.627,1.482,.967),(5.39,.832,1.38,.638),(5.88,1.1,1.302,.29),(6,1.247,1.27,.023)],white)
 bay(g,4.711,5.684,0,.166,1.439)
 loft(g,'Bow crown',[(4.697,1.41,.132,.84),(4.953,1.394,.181,.788),(5.375,1.36,.145,.6),(5.829,1.266,.067,.271),(5.951,1.256,.026,.133)],white)
 # The underside of the fairing stops at the existing bow wheel well.
 crown=g.pop()
 if not splitpane(g,[],crown,[(0,4.711,1),(0,5.684,-1),(2,-.166,1),(2,.166,-1),(1,1.354,-1)]):g.append(crown)
 loft(g,'Aft deck',[(-.43,.934,.065,.315),(.32,1.21,.48,.74),(1.6,1.6,1.028,1.04),(2.34,1.68,.881,1.111),(2.69,1.5,.31,1.056)],white)
 wings(m,10.005,2.719,2.21,-.365,.192,5.21,white,blue)
 for h,k in sides:
  cable(g,'Spray rail',[(x,y,z*h) for x,y,z in [(.68,.843,.904),(1.67,.931,1.15),(3.47,.95,1.215),(4.62,1.012,.977),(5.39,1.08,.65),(5.87,1.19,.28)]],.034,blue)
  cable(g,'Blue ribbon',[(x,y,z*h) for x,y,z in [(-4.9,1.227,.063),(-2,.923,.284),(-1,.818,.424),(.65,1.21,.91),(1.67,1.2,1.145),(3.47,1.19,1.212),(4.62,1.187,.969),(5.39,1.185,.646),(5.9,1.232,.267)]],.056,navy)
  z=7.586*h
  floatbody(g,'Wing float '+k,z,[(.085,.868,.984,.068),(.465,.645,1.05,.173),(.87,.568,1.08,.212),(.887,.472,1.08,.213),(1.56,.52,1.08,.228),(2.044,.7,1.048,.18),(2.39,.997,1.018,.019)],white)
  for x in [.51,1.66]:
   tube(d['wing'],'Float pylon',[x,1.0,z],[x-.14,2.67,z],.043,al)
   tube(d['wing'],'Lift strut',[1.06,1.06,h*1.069],[x,2.69,h*5.6],.047,steel)
  tube(d['wing'],'Drag wire',[.51,1.02,z],[1.52,2.68,z],.012,steel)
  o=[.53,1.06,h*1.079];w=[.53,.299,h*1.79]
  a=gear(m,k,o,X,-h*1.555)
  # The brace and leg meet the inboard bearing, not the rotating bolt circle.
  bearing=v(w)-v(Z)*h*.194
  tube(a,'Main leg',o,bearing,.081,al)
  tube(a,'Drag link',[1.003,1.06,h*1.079],bearing,.04,steel)
  tube(a,'Stub axle',bearing,w,.047,steel)
  wheel(m,k,w,.299,'gear_'+k)
 o=[4.69,.882,0];w=[5.016,.237,0]
 a=gear(m,'N',o,Z,1.39)
 # Flare the fork above the tyre. The axle remains on the wheel centre.
 for h,k in sides:
  elbow=[4.81,.647,h*.139]
  tube(a,'Bow fork shoulder',o,elbow,.027,steel)
  tube(a,'Bow fork',elbow,[w[0],w[1],h*.139],.021,steel)
 tube(a,'Front axle',[w[0],w[1],-.143],[w[0],w[1],.143],.032,al)
 wheel(m,'N',w,.237,'gear_N')
 # Support the steerable blade below the keel, clear of the side flashes.
 tube(g,'Water rudder socket',[-2.57,.69,0],[-2.57,.855,0],.06,al)
 water(m,'A',[-2.57,.571,0],.85)
 a=d['engine']
 loft(a,'Pusher nacelle',[(-.746,2.997,.159,.195),(-.411,3,.41,.441),(.034,3,.47,.548),(.951,3,.423,.56),(1.54,2.96,.34,.445),(1.873,2.956,.211,.31)],white)
 for h,k in sides:
  oval(a,'Cooling aperture',[1.801,3.001,h*.232],[.117,.147,.161],ink)
  for j in range(6):tube(a,'Radiator grille',[1.87,2.91+j*.036,.162*h],[1.862,2.91+j*.036,.308*h],.008,steel)
  tube(a,'Exhaust',[.134,2.894,h*.409],[-.382,2.79,h*.69],.048,steel)
 rotor(m,[-.92,3,0],3,1.714,-1,ink)
 fin(m,[(1.08,-3.857,-5.72,-5.205),(1.43,-3.608,-6,-5.205),(2.7,-4.657,-5.945,-5.205),(3.47,-4.913,-5.729,-5.205),(3.78,-5.156,-5.329,-5.205)],white,blue)
 for h,k in sides:
  a=joint(m,'stabilator'+k,'hstab','elevators',[-4.731,2.477,.11*h],Z,-.267,tr('全動平尾','Stabilator','全遊動式水平尾翼'))
  foil(a,'Stabilator',h,[(.101,2.477,-4.021,-5.274,.094),(2.67,2.477,-4.256,-5.274,.081),(3.027,2.477,-4.595,-5.07,.041)],white)
  b=joint(m,'antiServo'+k,'hstab','elevators',[-5.291,2.477,h*.216],Z,-.141,parent='stabilator'+k)
  tube(b,'Anti-servo link',[-5.291,2.477,h*.216],[-5.291,2.477,h*.286],.018,al)
  t=joint(m,'tab'+k,'hstab','trim',[-5.291,2.477,h*.216],Z,.16,tr('配平','Trim','トリム'),parent='antiServo'+k)
  foil(t,'Anti-servo tab',h,[(.225,2.477,-5.303,-5.515,.027),(2.57,2.477,-5.303,-5.515,.027)],blue)
 m['meta'].update(wheelRadius=.299)
 m['anchors'].update(engine=[.5,3,-.45],hstab=[-4.6,2.47,-2],wingtip=[1,2.72,-9.7],gear=[.53,.299,-1.79],fuselage=[3,1,-1.22])

def seats(g,x,y,offsets,skin):
 for z in offsets:
  oval(g,'Seat cushion',[x,y,z],[.316,.079,.302],skin)
  oval(g,'Leather back',[x-.244,y+.259,z],[.071,.36,.314],skin,1)
  for j in [-1,1]:
   tube(g,'Harness',[x-.2,y+.559,z+j*.089],[x-.156,y+.065,z+j*.183],.025,ink)
   tube(g,'Lap belt',[x-.109,y+.09,z+j*.21],[x+.119,y+.083,z],.025,ink)
  tube(g,'Stick',[x+.297,y-.1,z],[x+.32,y+.386,z],.022,ink)
  tube(g,'Grip',[x+.32,y+.335,z],[x+.32,y+.459,z],.041,steel)
def stemmes12(m):
 retain(m,['wing','wingtip','vstab','hstab'],[s['id'] for s in m['surfaces'] if s['part'] in ('wing','wingtip','vstab','hstab')])
 # Keep the complete parallel-link brake assemblies. Reduce sweep and dihedral.
 def remap(k,p,s):
  q=p.copy()
  if k in ['wing','wingtip']:
   q[:,0]=p[:,0]-.038*abs(p[:,2])+.015
   q[:,2]*=1.3;q[:,1]=1.51+(p[:,1]-1.1)*.5
  elif k in ['vstab','hstab']:
   q[:,0]+=.215;q[:,1]=p[:,1]*1.085+.086;q[:,2]*=1.157
  return q
 transform(m,remap)
 # Relieve the fixed leading edge at the aft sill as the hood starts lifting.
 for e in m['parts']['wing']:
  if e['name'].startswith('Wing shoulder'):
   p=P(e);p[:,0]-=.11*np.clip((p[:,0]-1.64)/.41,0,1);pack(e,p)
 # Right-positive even for exporters without automatic roll sign correction.
 for hinge in m['surfaces']:
  if hinge['id'].startswith('roll_'):
   hinge['motion']=[[-u,w] for u,w in reversed(hinge['motion'])]
 d=m['parts'];g=d['fuselage']
 loft(g,'CFRP pod and tail boom',[(-5.33,.511,.046,.045),(-4.869,.55,.158,.139),(-3.54,.633,.154,.151),(-1.36,.827,.193,.206),(-.36,.983,.277,.299),(.52,1.13,.434,.541),(1.32,1.173,.58,.771),(2.05,1.163,.653,.931),(2.33,1.116,.526,.957),(2.58,.941,.311,.981),(3.38,.939,.324,.963),(4.027,1.026,.341,.891),(4.82,1.144,.381,.761),(5.231,1.228,.436,.62),(5.437,1.27,.487,.523)],white)
 for h,k in sides:bay(g,1.102,2.503,h*.445,.135,1.216)
 m['controls'].append(dict(id='trim',min=-1,max=1,step=.01,label=tr('電動配平','Electric trim','電動トリム')))
 next(s for s in m['surfaces'] if s['id']=='elevator')['pitchBias']=.23
 seats(d['cockpit'],3.11,1.229,[-.446,.446],navy)
 loft(d['cockpit'],'Flight panel',[(3.88,1.393,.201,.704),(4.38,1.38,.191,.73)],ink)
 a=joint(m,'canopy','windshield','canopy',[4.86,1.526,0],Z,-.787,tr('開啟艙罩','Open canopy','キャノピー'))
 rows=[(2.02,1.54,.104,.68),(2.247,1.39,.536,.88),(2.84,1.255,.827,.989),(3.42,1.237,.879,.97),(4.005,1.311,.688,.907),(4.421,1.403,.411,.815),(4.91,1.509,.053,.639)]
 arch=[]
 for x,y,ht,w in rows:arch.append([[x,y+ht*np.cos(t),w*np.sin(t)] for t in np.linspace(-1.561,1.561,25)])
 strip(a,'Panoramic canopy',arch,[.088,.221,.31]);a[-1]['c'][3]=.58
 # Open arch: do not wrap the last section point back across the seats.
 face=I(a[-1]);pack(a[-1],P(a[-1]),face[np.arange(len(face))%50<48])
 for j in [0,1,-1]:cable(a,'Canopy bow',arch[j],.022,white)
 for j in [0,-1]:cable(a,'Sill',[r[j] for r in arch],.027,white)
 for h,k in sides:
  cable(g,'Burgundy sweep',[(x,y,h*z) for x,y,z in [(-4.25,.59,.146),(-1.36,.827,.207),(-.36,.99,.299),(.52,1.15,.542),(1.32,1.166,.779),(2.05,1.112,.934),(2.58,.99,.985),(3.38,.96,.965),(4.027,1.03,.894),(4.82,1.162,.763),(5.36,1.234,.56)]],.023,red)
  oval(d['engine'],'Cooling duct',[1.76,1.274,h*.868],[.32,.111,.075],ink)
  tube(d['engine'],'Tailpipe',[1.744,.864,.611*h],[1.106,.85,h*.718],.067,steel)
  # Main wheels retract aft to the lower pod.
  o=[2.219,1.064,h*.445];w=[2.219,.253,h*.445]
  a=gear(m,k,o,Z,-1.419)
  tube(a,'Swing arm',o,w,.055,al);tube(a,'Shock absorber',[2.22,.67,h*.445],o,.07,steel)
  wheel(m,k,w,.253,'gear_'+k)
  box(d['gear'],'Wheel bay liner',[1.798,.911,h*.584],[1.4,.547,.014],ink)
  # Offset hinge links sweep the cover outboard before the wheel moves.
  a=joint(m,'door_'+k,'gear','gear',[1.801,.953,h*.593],X,-h*.803,motion=[[0,0],[.13,1],[.83,1],[1,0]])
  box(a,'Outer door',[1.801,.629,h*.451],[1.403,.032,.285],white)
  for x in [1.865,2.426]:
   tube(a,'Door hinge arm',[x,.953,h*.593],[x,.629,h*.591],.012,steel)
  m['surfaces'][-3]['motion']=[[0,0],[.13,0],[.83,1]]
 tube(d['gear'],'Tail spring',[-4.75,.528,0],[-5.046,.141,0],.048,steel)
 wheel(m,'tail',[-5.046,.141,0],.141)
 e=d['engine'];o=[5.539,1.274,0];r=1.1615
 tube(e,'Drive shaft',[4.21,1.274,0],[5.708,1.274,0],.059,steel)
 a=joint(m,'dome','engine','prop_fold',[5.659,1.274,0],X,0,tr('折槳與收鼻罩','Fold propeller and close dome','プロペラと機首を収納'),motion=[[0,0],[.714,0],[1,1]],travel=[-.216,0,0])
 loft(a,'Translating nose dome',[(5.661,1.274,.493,.524),(5.751,1.274,.472,.493),(5.875,1.274,.385,.39),(5.96,1.274,.246,.252),(6,1.274,.022,.023)],white)
 a[0].update(name='Hollow translating nose dome')
 ix=I(a[0]);pack(a[0],P(a[0]),ix[~np.all(ix<40,axis=1)])
 b=joint(m,'prop','engine',None,o,X,0,rpm=445,brakeChannel='prop_fold')
 tube(b,'Reduction hub',[5.457,1.274,0],[5.619,1.274,0],.119,al)
 for h,k in sides:
  p=v(o)+v([0,.416*h,0])
  tube(b,'Propeller yoke',o,p,.056,steel)
  a=joint(m,'fold_'+k,'engine','prop_fold',p,X,2.665,parent='prop',motion=[[0,0],[.055,0],[.7,1],[1,1]])
  tube(a,'Folding pin',p-v(X)*.062,p+v(X)*.012,.028,al)
  u=joint(m,'pitch_'+k,'engine','pitch',p,[0,h,0],.1117,tr('巡航槳距','Cruise pitch','巡航ピッチ'),parent='fold_'+k)
  blade(u,o,0 if h>0 else math.pi,r,ink,.358,red)
 m['meta'].update(wheelRadius=.253,viewExtent=18.2,pitchTrim='force',tailwheel=True)
 m['anchors'].update(gear=[2.22,.25,-.445],fuselage=[.08,1.1,-.33],engine=o,windshield=[3.6,1.997,-.357],cockpit=[3.41,1.44,-.77])
def ymf5(m):
 retain(m,['gear'],['wheel_L','wheel_R','wheel_N','fork'])
 d=m['parts'];g=d['fuselage']
 for e in d['gear']:
  if 'spat' in e['name'].lower():e['c']=red+[1]
 # Open-topped steel tube body. The coaming widens over the two-place front bench.
 rows=[(-4.969,.842,.213,.088,0),(-4.55,.978,.401,.251,0),(-3.419,1.239,.601,.408,0),(-2.041,1.567,.761,.603,0),(-1.64,1.68,.832,.669,.37),(-1.38,1.717,.859,.695,.847),(-.641,1.811,.88,.749,.809),(-.421,1.862,.886,.776,.032),(-.19,1.891,.897,.807,.035),(.072,1.919,.904,.871,1.024),(.967,1.989,.916,.914,.958),(1.249,2.005,.932,.927,.036),(1.636,2.054,.945,.93,0),(2.94,2.205,.993,.945,0),(3.735,2.307,.986,.965,0),(4.487,2.407,.875,.916,0)]
 rings=[]
 for x,y,b,w,u in rows:
  rings.append([[x,y+b*np.cos(t),w*np.sin(t)] for t in np.linspace(u,math.tau-u,49)])
 strip(g,'Fabric shell',rings,red)
 # Remove closing strip over the cockpit apertures.
 e=g[-1];idx=I(e);pack(e,np.vstack(rings),[tri for j,tri in enumerate(idx) if j%98<96])
 for h,k in sides:
  cable(g,'Coaming',[r[0 if h>0 else -1] for r in rings[3:13]],.044,leather)
  cable(g,'Cream flash',[[x,y-.01,w*h] for x,y,b,w,u in rows],.046,cream)
  cable(g,'Gold pinstripe',[[x,y-.094,w*h*.994] for x,y,b,w,u in rows[1:]],.012,gold)
  for x in [2.825,3.669]:tube(d['gear'],'Braced gear leg',[x,1.541,h*.55],[2.931,.324,h*1.31],.058,red)
 for x,y,w,zs in [(-1.044,1.991,.505,[0]),(.56,2.038,.734,[-.344,.344])]:
  seats(d['cockpit'],x,y,zs,leather)
  box(d['cockpit'],'Walnut dashboard',[x+.514,y+.235,0],[.085,.55,w*1.96],leather)
  for j in range(-2,3):tube(d['cockpit'],'Instrument',[x+.451,y+.39,j*.152],[x+.52,y+.39,j*.152],.071,ink)
  a=[[x+.476+.142*np.cos(t),y+.614+.348*np.cos(t),w*np.sin(t)] for t in np.linspace(-1.55,1.55,23)]
  strip(d['windshield'],'Wind deflector',[[[u,y+.46,s] for u,b,s in a],a],[.154,.34,.411])
  d['windshield'][-1]['c'][3]=.54
  cable(d['windshield'],'Chrome frame',a,.021,al)
 wings(m,7.554,4.067,3.546,.724,1.337,4.526,red,cream,'U',True)
 wings(m,6.76,1.362,2.463,-.359,.254,4.067,red,cream,'D',True)
 for h,k in sides:
  for x in [.566,2.097]:
   tube(d['wing'],'Interplane N strut',[x,1.381,4.921*h],[x+1.083,4.012,5.311*h],.043,ink)
   tube(d['wing'],'Cabane',[x+.95,2.326,.771*h],[x+1.083,4.016,1.206*h],.047,ink)
   for j in [-1,1]:tube(d['wing'],'Flying wire',[x+j*.035,1.399,.661*h],[x+1.083+j*.035,4.023,h*5.313],.009,steel)
   tube(d['wing'],'Landing wire',[x,1.42,h*4.92],[x+1.083,4.012,h*1.207],.011,steel)
  tube(d['wing'],'Diagonal brace',[.566,1.381,4.921*h],[3.18,4.012,h*5.311],.04,ink)
  # The two horns move on equal arcs. Use two nested opposite rotations
  # to translate the slave rod while keeping it parallel to its rest angle.
  o=[.254,1.362,h*5.62];end=[.015,1.362,h*5.62]
  a=joint(m,'horn_'+k,'wing','ailerons',o,Z,-h*.355)
  tube(a,'Horn',o,end,.021,steel)
  b=joint(m,'rod_'+k,'wing','ailerons',end,Z,h*.355,parent='horn_'+k)
  tube(b,'Aileron connector',end,[1.098,4.067,h*5.62],.021,steel)
  foil(d['hstab'],'Tailplane',h,[(.034,1.317,-3.094,-4.607,.079),(1.48,1.317,-3.438,-4.607,.073),(2.38,1.317,-4.025,-4.607,.051),(2.563,1.317,-4.505,-4.607,.032)],red)
  b=joint(m,'elevator_'+k,'hstab','elevators',[-4.627,1.317,.31*h],Z,-.412,tr('升降舵','Elevators','昇降舵'))
  foil(b,'Elevator',h,[(.335,1.317,-4.644,-5.37,.057),(1.844,1.317,-4.644,-5.303,.052),(2.396,1.317,-4.644,-4.971,.042),(2.549,1.317,-4.644,-4.718,.022)],cream)
  tube(d['hstab'],'Tail brace',[-4.402,.599,0],[-4.26,1.315,h*1.986],.02,steel)
 fin(m,[(.538,-4.757,-5.508,-5.004),(.967,-4.227,-5.904,-5.004),(1.828,-3.568,-6,-5.004),(2.489,-4.01,-5.867,-5.004),(2.828,-4.413,-5.648,-5.004),(2.954,-4.892,-5.154,-5.004)],red,cream)
 e=d['engine'];o=v([4.673,2.425,0])
 tube(e,'Crankcase',o-v(X)*.48,o+v(X)*.556,.391,steel,N=32)
 tube(e,'Reduction nose',o+v(X)*.39,o+v(X)*.807,.374,al,.191,N=36)
 for j in range(7):
  t=math.tau*j/7;u=v([0,np.cos(t),np.sin(t)]);w=np.cross(X,u)
  tube(e,'Jacobs cylinder',o+u*.266,o+u*.94,.157,ink)
  for i,r in enumerate(np.arange(.458,1.021,.044)):
   tube(e,'Cooling fin',o+u*r,o+u*(r+.016),.194 if i<6 else .233,steel)
  for h,k in sides:
   a=o+w*h*.127
   oval(e,'Rocker cover',a+u*1.037,[.196,.109,.106],al)
   tube(e,'Pushrod',o+v(X)*.321+u*.29+w*h*.044,a+u*.99+v(X)*.161,.022,al)
  tube(e,'Header',o+u*.91,o+u*.841-v(X)*.409,.061,leather)
 b=rotor(m,[5.606,2.425,0],2,1.85,1,ink)
 oval(b,'Polished hub',[5.731,2.425,0],[.269,.204,.204],al)
 m['meta'].update(wheelRadius=.3,fixedGear=True,tailwheel=True,tailRise=.127,tailRotation=.238)
 m['anchors'].update(cockpit=[-1,2.39,-.51],windshield=[1.128,2.79,-.321],engine=[4.69,2.63,-.951],wing=[1.91,4.116,-3.831],wingtip=[2.12,4.116,-7.344],vstab=[-4.79,2.21,0],hstab=[-4.128,1.317,-1.511])

def gauge(g,x,y,z,r):
 o=v([x,y,z]);tube(g,'Instrument rim',o,o+v(Z)*.018,r,al,N=24)
 tube(g,'Instrument dial',o+v(Z)*.018,o+v(Z)*.021,.88*r,ink,N=24)
 for t in np.linspace(-2.35,2.35,11):
  a=v([np.sin(t),np.cos(t),0])*r
  tube(g,'Graduation',o+a*.687+v(Z)*.022,o+a*.824+v(Z)*.022,.00125,cream,N=5)
 tube(g,'Indicator',o+v(Z)*.024,o+v([-.36*r,.53*r,.024]),.00157,amber)
def inside(p,m):
 k=p['id'];a=read(M/'interiors'/(p['ibase']+'.json'))
 a.update(id=k,suite=p['suite'],deck=p['maker']+' '+p['type'],seats=int(p['seats']),gear=k!='ymf5',engine=p['engine'])
 g=a['meshes'];r=a['rig'];labels=a['labels'];views=a['views']
 def view(label,eye,target,fov=55,i=None):
  q=dict(eye=eye,target=target,fov=fov)
  if i is None:labels.append(label);views.append(q)
  else:labels[i]=label;views[i]=q
 def lever(n,ch,o,c,l=.084):
  box(g,n+' housing',o,[.056,.027,.088],ink)
  r.append(dict(id=n,channel=ch,pv=o,ax=X,angle=-1.01,slide=None))
  b=v(o)+[0,l,.024]
  tube(g,n+' stalk',o,b,.006,al);g[-1]['joint']=n
  oval(g,n+' grip',b,[.021,.019,.021],c);g[-1]['joint']=n
 if k=='fireboss':
  box(g,'Amphibious controls',[.333,.426,-.349],[.209,.093,.211],steel)
  for j,(n,ch,c) in enumerate([('Float selector','gear',ink),('Scoop control','scoop',blue),('Water tiller','water',gold)]):
   lever(n,ch,[.268+.066*j,.477,-.337],c)
  for j in range(4):tube(g,'Gear lamps',[.27+.034*j,.486,-.425],[.27+.034*j,.494,-.425],.009,green)
  tube(g,'Manual pump',[-.405,.082,.172],[-.405,.362,.074],.014,steel)
  view(['水陸操作台','Float controls','水陸操作盤'],[.159,.837,.113],[.338,.509,-.345])
 elif k=='seamax':
  for e in g:
   e['name']=e['name'].replace('A5','M22')
   if 'seat spIvory' in e['name']:e['c']=navy+[1]
  g[:]=[e for e in g if e['name']!='Forward tilting canopy spRed']
  box(g,'Marine panel',[.319,.554,-.582],[.292,.189,.073],navy)
  for x in [.237,.348]:gauge(g,x,.568,-.541,.049)
  for j in range(5):box(g,'Bilge status',[.207+j*.042,.498,-.539],[.027,.013,.014],amber if j==0 else al)
  lever('Water rudder','water',[.112,.283,-.245],blue)
  view(['船體儀表','Marine instruments','船体計器'],[.213,.774,-.021],[.298,.55,-.542],43,8)
  labels[2]=['飛行儀表','Flight instruments','飛行計器']
 elif k=='stemmes12':
  r[0].update(pv=[0,.706,-.963],ax=X,angle=-.787,slide=None)
  for e in g:
   e['name']=e['name'].replace('Sling 2','S12').replace('Sliding canopy','S12 hood')
   if 'hmLake' in e['name']:e['c']=navy+[1]
   if 'hmFelt' in e['name']:e['c']=[.421,.39,.31,1]
  labels[9]=['前掀艙罩','Front-hinged hood','前開きキャノピー']
  box(g,'Drive tunnel',[0,.091,-.044],[.168,.184,1.091],ink)
  for x in [-.087,.087]:tube(g,'Tunnel trim',[x,.185,-.51],[x,.185,.431],.008,steel)
  box(g,'Glider left console',[-.526,.32,-.154],[.093,.095,.731],steel)
  for j,(n,ch,c) in enumerate([('Air brake','spoilers',blue),('Main wheels','gear',ink),('Dome','prop_fold',amber),('Cruise pitch','pitch',al)]):
   lever(n,ch,[-.518,.375,-.39+j*.153],c)
  gauge(g,.016,.695,-.581,.053)
  view(['減速板與動力槳','Airbrake and propeller','エアブレーキとプロペラ'],[-.216,.826,.176],[-.519,.412,-.165],58)
  def rename(n):return n.replace('Sling 2','S12').replace('Sliding canopy','S12 hood')
  for item in r+g:
   for key in ('id','parent','joint'):
    if key in item:item[key]=rename(item[key])
  a['group']='touring'
  a.pop('refit548',None)
 else:
  a['width']=.988
  r[:]=[j for j in r if j['channel'] not in ('cabin_doors','pitch')]
  new=[]
  from copy import deepcopy
  for j,e in enumerate(g):
   if j in (5,6,7,8,86,87):continue
   e['name']=e['name'].replace('NG ','WACO ')
   if j<5:
    q=P(e);q[:,0]*=1.26;pack(e,q)
    if j==2:e['c']=red+[1]
   if 'seat' in e['name'] and ('Crimson' in e['name'] or 'Rubber' in e['name']):e['c']=leather+[1]
   if 9<=j<=17:
    for h,_ in sides:
     f=deepcopy(e);pack(f,P(f)*[.85,1,1]+[h*.199,0,0]);new.append(f)
   else:new.append(e)
  g[:]=new
  for z in [-.566,.55]:
   for h,_ in sides:
    gauge(g,h*.198,.661,z+.016,.047)
    gauge(g,h*.198,.542,z+.016,.041)
    tube(g,'Leather cockpit edge',[.476*h,.752,z],[.476*h,.752,z+.939],.019,leather)
    tube(g,'Windshield upright',[h*.341,.758,z],[h*.218,1.013,z-.037],.012,al)
   tube(g,'Windshield top',[-.218,1.013,z-.037],[.218,1.013,z-.037],.012,al)
  labels[2]=['後座儀表','Rear instruments','後席計器']
  labels[5]=['前座雙人椅','Front bench','前席の二人掛けシート']
  labels[6]=['前座儀表','Front gauges','前席計器']
  view(['開放式座艙','Open cockpits','開放式コックピット'],[-.887,1.83,1.97],[0,.47,.468],77,8)
  view(['乘客視野','Passenger view','同乗者の視界'],[.196,.947,.068],[.109,.633,-.576],71)
 for e in g:e['t']=0
 ids={j['id'] for j in r}
 assert {j['channel'] for j in r} <= {c['id'] for c in m['controls']}|{'display','light','power','vent','toga'}
 assert all(e.get('joint') in ids|{None} for e in g)
 assert ids=={e['joint'] for e in g if e.get('joint')},ids-{e['joint'] for e in g if e.get('joint')}
 print('interior',k,len(g),len(r),len(views))
 save(M/'interiors'/(k+'.json'),a)
def build(prof,*,exterior_only=False):
 k=prof['id']
 m=read(M/(prof['base']+'.json'))
 m['meta']=dict(format=2,model=k,units='normalized: length 12; source metres',prototype=True,revision=556,civilRevision=556,source='SKY ARCHIVE / '+prof['maker']+' '+prof['type'],engines=1,length=prof['L'],rigidBatches=True,propellerBlades=prof['B'],wheelCycleTurns=5)
 globals()[k](m)
 for c in m['controls']:
  if c['id'] in ['ailerons','rudder','elevators','trim']:c['min']=-1
 lo,hi=bounds(m)
 print(k,lo,hi)
 scale=v([12,hi[1]-lo[1],12*prof['S']/prof['L']])/(hi-lo)
 transform(m,lambda name,p,s:(p-lo)*scale-[6,0,6*prof['S']/prof['L']])
 keys=set()
 for s in m['surfaces']:
  assert s['id'] not in keys and s['e'] and ('parent' not in s or s['parent'] in keys),s['id']
  keys.add(s['id'])
 save(M/(k+'.json'),m,True)
 if not exterior_only:inside(prof,m)
if __name__=='__main__':
 for p in profiles:
  if len(sys.argv)<2 or p['id'] in sys.argv[1:]:build(p,exterior_only='--exterior-only' in sys.argv[1:])
