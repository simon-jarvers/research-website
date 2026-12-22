"""Stack seven pralines so that every one stays inside the outline of the filled bag. Coordinates: x right, y away, z up."""
import numpy as np,json,sys
from multiprocessing import Pool
W,D=2.75,2.10  # half width, half depth
prof=lambda z:np.interp(z,[0,3.7,4.4,5.2,6.2],[1,1,.86,.58,.12])  # outline of the gathered film
rad=np.array([1.04]*5+[1.12,1.10]); bod=np.array([1.0]*5+[.42,.62]); fl=np.array([1]*5+[.60,.80])
def einer(seed):
    r=np.random.default_rng(seed); o=r.permutation(5); order=[5,6]+list(o); X=np.zeros((7,3))
    for k,i in enumerate(order): X[i]=(r.uniform(-1.5,1.5),r.uniform(-.9,.9),.6+k*.62)
    for it in range(1500):
        X[:,2]-=.012; 
        if it<900: X+=r.normal(0,.012*(1-it/900),(7,3))
        for _ in range(4):
            for i in range(7):
                for j in range(i):
                    f=min(fl[i],fl[j]); d=X[i]-X[j]; d[2]/=f; l=np.linalg.norm(d)+1e-6; m=rad[i]+rad[j]-l
                    if m>0: d*=m/l/2; d[2]*=f; X[i]+=d; X[j]-=d
            q=rad+.06; q[5]=1.45; qy=rad+.06; h=prof(X[:,2]+.45); X[:,0]=np.clip(X[:,0],-np.maximum(W*h-q,0),np.maximum(W*h-q,0)); X[:,1]=np.clip(X[:,1],-np.maximum(D*h-qy,0),np.maximum(D*h-qy,0)); X[:,2]=np.maximum(X[:,2],bod)
    ov=0
    for i in range(7):
        for j in range(i): f=min(fl[i],fl[j]); d=X[i]-X[j]; d[2]/=f; ov=max(ov,rad[i]+rad[j]-np.linalg.norm(d))
    # seen from the front: how much of each one is hidden by a nearer one
    ver=sum(max(0,1.35-np.hypot(X[i,0]-X[j,0],X[i,2]-X[j,2])) for i in range(7) for j in range(7) if X[j,1]<X[i,1]-.3)
    return X[:,2].max()+12*max(0,ov-.03)+.55*ver,ov,X.tolist()
if __name__=='__main__':
    with Pool(4) as p: E=sorted(p.map(einer,range(400)),key=lambda e:e[0])
    for e in E[:3]: print(round(e[0],2),'overlap',round(e[1],3),np.round(e[2],2).tolist())
    json.dump(E[0][2],open('pack7.json','w'))
