"""python live/clipweg.py: distance of the clip to the film, and where it stands in the phone picture (|x| < 1 is inside), for several paths"""
import numpy as np
from scipy.spatial import cKDTree
S=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1)); q=dict(np.load('live/roh/tuete.npz')); a,b=q['a'],q['b'].copy(); z=b[:,2]; b[:,2]=z+1.75*np.clip((z-1.2)/(z.max()-1.2),0,1)**1.5
def lauf(art,rz1,D,Q,E,D2=.5):
    k=np.fromfile(f'live/alle/m/{art}.bin',np.float32).reshape(427,-1)[:,:3]; aus=[]
    for u in np.arange(.31,.67,.03):
        m=np.clip((u-.27)/.39,0,1); x=min(1,m*m/(m+.07)/(.49/.77)); y=np.clip((m-.7)/.3,0,1); rz=-.75+(rz1+.75)*S(.10,.31,u); w=(1-(1-x)**1.9)*D+D2*(1-(1-y)**2); c=Q*x**1.6-E*y
        p=np.array([-np.sin(rz)*w+np.cos(rz)*c,np.cos(rz)*w+np.sin(rz)*c,.24+5.38*(1-x*x)+4.4*x*(1-x)]); o=S(.41,.63,u); M=a+(b-a)*o; d=cKDTree(M).query(p)[0]; K=k[int(round(u*40))]; tief=K[2]+p[1]; tan=np.tan(np.radians(FOV[art])/2)
        aus.append((round(d,2),round((p[0]-K[0])/(tief*tan*(390/844 if art=='hoch' else 16/9)),2),round((M[abs(M[:,2]-p[2])<.5][:,0].max()-K[0])/(K[2]*tan*(390/844 if art=='hoch' else 16/9)),2) if (abs(M[:,2]-p[2])<.5).any() else 0))
    return aus
import re; t=open('live/alle.js').read(); print(re.findall(r'PerspectiveCamera\([^)]*\)|\.fov = [^;]*',t)[:4])
import json; FOV={'quer':28,'hoch':28}
f=re.findall(r'PerspectiveCamera\((\d+\.?\d*)',t); FOV={k:float(f[0]) for k in FOV} if f else FOV
for art,P in(("quer",[(-1.75,4.7,-1.5,.15)]),("hoch",[(-2.15,3.7,-.3,0)])):
    for c in P: r=lauf(art,*c,D2=.5 if art=='quer' else .25); print(art,c,'min film',min(x[0] for x in r[1:])); print('  clip x',[x[1] for x in r]); print('  film x',[x[2] for x in r])
