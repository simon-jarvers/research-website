"""python live/clipnah.py: the clip against the film, from closed to landed, with the formulas of alle.js. Counts film points inside the metal and gives the nearest distance."""
import numpy as np
from huelle import formen,S
q=formen(); A,B=q['a'],q['b']; MI,SC,SP,R=.58,.37,.35,.045; L=np.linspace(-(MI/2+SC+SP),MI/2+SC+SP,161); kn=lambda x:np.clip((x+R)/(2*R),0,1)
def band(a):
    sp,sc=S(0,.62,a),S(.22,1,a); w=lambda zu,auf,t:np.radians(zu+(auf-zu)*t); th=w(91,55,sc)*kn(L-MI/2)+w(97,50,sp)*kn(L-MI/2-SC)-w(89,55,sc)*kn(-L-MI/2)-w(88,50,sp)*kn(-L-MI/2-SC); d=np.diff(L); x=np.r_[0,np.cumsum((np.cos(th[1:])+np.cos(th[:-1]))/2*d)]; y=np.r_[0,-np.cumsum((np.sin(th[1:])+np.sin(th[:-1]))/2*d)]; m=80; return np.c_[x-x[m],y-y[m]+.21]
def rot(ax,w): c,s=np.cos(w),np.sin(w); return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
def lauf(u,quer,Z,K,EX):
    m=np.clip((u-.27)/.39,0,1); LA=.70; x=min(1,m*m/(m+.07)/(LA*LA/(LA+.07))); y=np.clip((m-LA)/(1-LA),0,1); aus=1-(1-y)**2; e=x**EX; v=np.clip((x-.16)/.84,0,1); vor=K*(1-(1-x)**3)*(1-x)
    p=np.array([Z[0]*(e+.09*aus),Z[1]*e-vor,.24+5.38*(1-x*x)+4.4*x*(1-x)*S(.05,.4,x)]); M=rot('z',-np.pi+1.5*S(.1,1,x)+.25*aus)@rot('y',.75*np.sin(np.pi*v))@rot('x',.04*(1-x)-np.pi*2.5*(.35*v+.65*v*v)); return p,M,x
if __name__=='__main__':
    for n,quer,Z,K,EX in(('quer',1,(5.3,.6),2.25,1.4),('hoch',0,(3.45,-2.2),1.55,1.25)):
        o=[]
        for u in np.r_[np.arange(.10,.42,.012),np.arange(.42,.67,.03)]:
            p,M,x=lauf(u,quer,Z,K,EX); F=A+(B-A)*S(.41,.63,u); l=(F-p)@M; l=l[(abs(l)<1.3).all(1)]; b=band(S(.12,.29,u)); innen=l[abs(l[:,2])<.26]; d=np.linalg.norm(innen[:,None,:2]-b[None],axis=2).min(1) if len(innen) else np.array([9.])
            P3=np.array([[*c,h] for c in b[::8] for h in(-.25,0,.25)]); d3=np.sqrt(((l[:,None]-P3[None])**2).sum(2)).min() if len(l) else 9
            o.append((round(float(u),3),int((d<.024).sum()),round(float(d.min()),3),round(float(d3),2),p.round(1).tolist()))
        print(n,'points in metal',sum(x[1] for x in o)); print('  ',[(x[0],x[1],x[2],x[3]) for x in o if x[1] or x[3]<.12][:24]); print('  path',[x[4] for x in o[14::3]])
