from tower import *
from concurrent.futures import ProcessPoolExecutor
def test(a):
 dt,imp,iter,solimp,typ=a
 m=build(dt)
 m.opt.impratio=imp
 m.opt.iterations=iter
 m.geom_solimp[:,:2]=solimp,solimp
 m.geom_solref[:,0]=.006
 m.opt.solver=typ
 d=mj.MjData(m); d.ctrl[:]=d.qpos[:6]=motion(27,17,.17,25,6,dt,0)[0][1][0];d.qpos[6+K*7]-=.027
 st=time.time()
 for j in range(200):
  mj.mj_step(m,d)
  if np.max(abs(d.qacc))>2e4:break
 print(a,j,np.round(d.qpos[-7:-4]*1000,1),round(np.max(abs(d.qacc)),2),round(time.time()-st,2),flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(6) as p:list(p.map(test,[(.002,imp,iter,solimp,typ) for imp in [1,10] for iter in [8,32] for solimp in [.9,.98] for typ in [1,2]]))
