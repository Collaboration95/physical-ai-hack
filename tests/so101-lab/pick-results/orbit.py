import bench_pick as b
from scipy.spatial import ConvexHull
from itertools import product
from pathlib import Path
import json
import numpy as np
mj=b.mj
frames=[]
step=mj.mj_step
def record(m,d):
    if round(d.time/b.DT)%10==0:
        frames.append(d.qpos.copy())
    step(m,d)
    if d.time>5.219:
        frames.append(d.qpos.copy())
mj.mj_step=record
row=b.trial(('block',195,5,.45,-2,4,.15,3,0))
mj.mj_step=step
print(row)
assert row[-1] and len(frames)==262
m=b.model('block',0)
d=mj.MjData(m)
verts={}
for i in range(1,m.ngeom):
    g=m.geom(i)
    j=g.dataid[0]
    if j>=0:
        start=m.mesh_vertadr[j]
        pts=m.mesh_vert[start:start+m.mesh_vertnum[j]]
        verts[i]=pts[ConvexHull(pts).vertices]
    else:
        verts[i]=np.array(list(product([-1,1],repeat=3)))*g.size
# Store simplified hulls once, then animate the recorded rigid body transforms.
parts=[]
directions=np.random.default_rng(1).normal(size=(96,3))
for i,v in verts.items():
    pts=v[np.unique((v@directions.T).argmax(axis=0))] if len(v)>96 else v
    faces=ConvexHull(pts).simplices
    parts.append([(pts*1000).round(2).tolist(),faces.tolist()])
samples=[]
for q in frames[::4]+frames[-1:]:
    d.qpos[:]=q
    mj.mj_forward(m,d)
    samples.append([round(q[8]*1000-8,2),np.column_stack([d.geom_xpos[1:]*1000,d.geom_xmat[1:]]).round(4).tolist()])
def encode(x):
    return json.dumps(x,separators=(',',':'))
Path('orbit.html').write_text(Path('orbit.tpl').read_text().replace('PARTS',encode(parts)).replace('SAMPLES',encode(samples)))

# Separate, offline preview of the proposed wrist check from measured angles.
# The jaw angle is illustrative. No motor commands or hardware access.
q0=np.array([-.2055534,-1.7932235,1.593806,-1.892932,-1.69198,.044])
from kinematics import m as arm
state=mj.MjData(arm)
assert arm.ngeom==len(parts)-1
wrist=[]
for j in range(67):
    f=min(j,66-j)/33
    state.qpos[:]=q0
    state.qpos[3]+=np.radians(18*f)
    mj.mj_forward(arm,state)
    assert not state.ncon
    if not j:
        start=state.site_xpos[0].copy()
    delta=np.linalg.norm(state.site_xpos[0]-start)*1000
    wrist.append([round(delta,2),np.column_stack([state.geom_xpos*1000,state.geom_xmat]).round(4).tolist()])
page=Path('orbit.tpl').read_text().replace('PARTS',encode(parts[:-1])).replace('SAMPLES',encode(wrist))
page=page.replace('3D pickup','Wrist preview').replace('Simulated block pickup','Proposed wrist bend').replace('Show lift','Show bend').replace('t=4130','t=1450')
page=page.replace('yaw=-.46,tilt=.32','yaw=-.35,tilt=.18').replace('x-=90;z-=117','x-=25;z-=178').replace('500+2*','500+1.42*').replace('300-2*','300-1.42*')
page=page.replace("t<700?'Descend':t<1200?'Close':t<4200?'Settle':t<4900?'Lift':'Hold'","i<33?'Bend':i===33?'Peak':'Return'").replace('mm above start','mm from start')
page=page.replace('20 g model block · 54.31 mm minimum held lift · Simplified 3D shapes','18° wrist preview · Illustrative timing and jaw angle · No motor commands')
Path('wrist.html').write_text(page)
