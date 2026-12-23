"""The bag's two states as the page shows them: closed with a properly cinched neck, open at nearly full height"""
import numpy as np
S=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
def formen(D='live/roh/'):
    q=dict(np.load(D+'tuete.npz')); z=q['b'][:,2]; x=np.clip((z-1.2)/(z.max()-1.2),0,1); q['b'][:,2]=z+1.75*x**1.5  # open film keeps nearly its closed height (9.7 of 10.1)
    q['nb']=q['nb']/np.c_[np.ones((len(z),2)),1+1.75*1.5*x**.5/(z.max()-1.2)]; q['nb']/=np.linalg.norm(q['nb'],axis=1)[:,None]+1e-9
    a=q['a']=q['a'].copy(); dz=a[:,2]-5.62; r=np.hypot(a[:,0]/.245,a[:,1]/.135); k=np.arange(-1,1.001,.04); m=np.array([r[abs(dz-c)<.05].max() for c in k]); m=np.convolve(np.pad(m,2,'edge'),np.ones(5)/5,'valid')*1.06; s=np.minimum(1,1/np.interp(dz,k,m)); w=S(.30,.85,abs(dz)); a[:,:2]*=(s*(1-w)+w)[:,None]  # the clip holds it: nothing wider than its inside
    return q
