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
def project(q):
    d.qpos[:]=q
    mj.mj_forward(m,d)
    outlines=[]
    for i,v in verts.items():
        xz=(v@d.geom_xmat[i].reshape(3,3).T+d.geom_xpos[i])[:,[0,2]]*1000
        outlines.append(xz[ConvexHull(xz).vertices].round(2).ravel().tolist())
    return [round(q[8]*1000-8,2),round(float(np.degrees(q[5])),2),outlines]
data=list(map(project,frames))
print([(min(p[::2]),max(p[::2]),min(p[1::2]),max(p[1::2])) for p in data[0][2]])
Path('replay.html').write_text(Path('replay.tpl').read_text().replace('FRAMES',json.dumps(data,separators=(',',':'))))
