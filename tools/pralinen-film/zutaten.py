from stuecke import *
def zmats():
    Z={}
    Z['beere']=mat('beere',vcol=True,spec=.28,sss=.30,sssr=(1,.14,.14),sssc=.05,sheen=.45,bump=[(26,.0045,4),(80,.0016,3)]); Z['haar']=mat('haar',(.52,.26,.09),.5)
    Z['schale']=mat('schale',vcol=True,spec=.45,coat=.12,bump=[(7,.030,5),(45,.003,3)]); Z['pith']=mat('pith',(.80,.62,.52),.7,.3,sss=.4,sssr=(1,.6,.4),sssc=.05,bump=[(16,.010,5)])
    Z['pulp']=mat('pulp',(1,.96,.85),.09,.5,trans=1,ior=1.33,vol=((1,.70,.10),4.2)); Z['saft']=mat('saft',(.86,.42,.022),.12,.5,sss=.5,sssr=(1,.5,.08),sssc=.1); Z['kernchen']=mat('kernchen',(.040,.034,.012),.30,.5,coat=.4)
    Z['bohne']=mat('bohne',vcol=True,spec=.42,coat=.06,bump=[(14,.004,6),(60,.0014,3)]); Z['kaffee']=mat('kaffee',(1,1,1),.015,.5,trans=1,ior=1.33,vol=((.62,.37,.19),27.))
    Z['keks']=mat('keks',vcol=True,spec=.22,sss=.12,sssr=(1,.5,.2),sssc=.04,bump=[(34,.006,6),(110,.002,2)]); Z['holz']=mat('holz',vcol=True,spec=.22,bump=[(30,.005,7)])
    Z['zimt']=mat('zimt',vcol=True,spec=.2,sss=.1,bump=[(24,.010,8)]); Z['orange']=mat('orange',vcol=True,spec=.45,coat=.1,sss=.25,sssr=(1,.5,.15),sssc=.05)
    Z['vanille']=mat('vanille',vcol=True,spec=.5,coat=.15,bump=[(20,.006,6)]); Z['hasel']=mat('hasel',vcol=True,spec=.35,sss=.15,sssr=(1,.5,.2),sssc=.04,bump=[(22,.004,6)]); Z['nussschale']=mat('nussschale',vcol=True,spec=.4,sss=.08,bump=[(28,.004,6)])
    Z['blond']=mat('blond',(.74,.54,.31),.55,.35,sss=.45,sssr=(1,.65,.35),sssc=.06,bump=[(14,.008,6)]); Z['pschale']=mat('pschale',vcol=True,spec=.35,sss=.25,sssr=(1,.7,.45),sssc=.05,bump=[(20,.005,6)]); Z['pkorn']=mat('pkorn',vcol=True,spec=.4,sss=.3,sssr=(1,.8,.3),sssc=.05,bump=[(14,.010,6)])
    return Z
def gr(*os):
    e=empty()
    for o in os: o.parent=e
    return e
ell=lambda p,a,b,c:(np.sqrt((p[...,0]/a)**2+(p[...,1]/b)**2+(p[...,2]/c)**2)-1)*min(a,b,c)
def himbeere(Z,s=1):  # soft thimble of ~150 small drupelets squeezed flat against each other, wide open base
    r=np.random.default_rng(s); H1=r.uniform(.50,.60); prof=lambda z:np.where(z>-.12,.47*np.sqrt(np.clip(1-(np.abs(z+.12)/(H1+.12))**2.3,0,1)),.47-.09*(np.clip(-.12-z,0,1)/.36)**2); N=150; zz=np.linspace(-.47,H1-.005,500); w=np.cumsum(prof(zz)+.03); w/=w[-1]; z=np.interp((np.arange(N)+.5)/N,w,zz); a=np.arange(N)*2.39996+r.uniform(-.2,.2,N); pos=lambda:np.c_[np.cos(a)*prof(z),np.sin(a)*prof(z),z]
    for _ in range(160):
        X=pos(); D=X[:,None]-X[None]; L=np.linalg.norm(D,axis=2)+np.eye(N); W=np.clip(.158-L,0,1)*(1-np.eye(N)); G=(D/L[...,None]*W[...,None]).sum(1)*.35; z=np.clip(z+G[:,2],-.47,H1-.005); a=a+(-np.sin(a)*G[:,0]+np.cos(a)*G[:,1])/np.maximum(prof(z),.08)
    C=pos(); nn=np.c_[np.cos(a)*prof(z)/.47,np.sin(a)*prof(z)/.47,np.where(z>0,z/H1*.9,-.75*np.clip((-.30-z)/.17,0,1))]; nn/=np.linalg.norm(nn,axis=1)[:,None]; q=r.uniform(.084,.106,N); C=C-nn*(q*.30+r.uniform(-.020,.020,N))[:,None]
    T=np.cross(nn,[0,0,1.]); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; ph=r.uniform(-.5,.5,N); T=T*np.cos(ph)[:,None]+np.cross(nn,T)*np.sin(ph)[:,None]; st=r.uniform(.03,.22,N); bx,by=r.uniform(.90,1.06),r.uniform(.94,1.10)
    krumm=lambda p:np.stack([(p[...,0]-.045*np.sin(p[...,2]*2.6+s))*bx,p[...,1]*by,p[...,2]+.05*p[...,0]*math.sin(s*2.)],-1)
    def f(p):
        ax=[p[:,0,0,0],p[0,:,0,1],p[0,0,:,2]]; P=krumm(p)+.020*np.stack([vn(p*7+s),vn(p*7+s+5),vn(p*7+s+9)],-1); d=np.full(p.shape[:-1],.09)
        for c,k,n,t,e in zip(C,q,nn,T,st):
            m=c-np.array([0,0,.0]); w0=(m[0]/bx+.045*math.sin(m[2]*2.6+s),m[1]/by,m[2]); sl=tuple(slice(np.searchsorted(ax[i],w0[i]-.24),np.searchsorted(ax[i],w0[i]+.24)) for i in range(3)); E=P[sl]-c; g=E@t; h=E@n
            d[sl]=smin(d[sl],np.sqrt(np.maximum((E*E).sum(-1)-e*g*g+.10*np.maximum(h,0)**2,0))-k,.014)
        z_=P[...,2]; rho=np.hypot(P[...,0],P[...,1]); core=np.maximum(rho-(prof(z_)-.045),np.maximum(z_-H1+.10,-.44-z_)); hole=ell(P-np.array([0,0,-.62]),.285,.285,.80)-.012*vn(p*9); return smax(np.minimum(d,core),-hole,.03)-.0022*fbm(p*24,2,s)
    from scipy.spatial import cKDTree; tr=cKDTree(C+nn*.05); tint=r.uniform(0,1,N)
    def col(v):
        p=krumm(v); L,i=tr.query(p,k=2); t=np.clip(tint[i[:,0]]*.45+.28*(1+vn(v*2.5+s))+.10*fbm(v*14,3,s),0,1)[:,None]; ri=sm(.034,.0,L[:,1]-L[:,0])[:,None]; reif=np.clip(.30+.55*fbm(v*5+s,3,s),0,1)[:,None]*(1-ri)*.30; c=(np.array([.27,.006,.022])*(1-t)+np.array([.47,.026,.060])*t)*(1-.38*ri); c=c*(1-reif)+np.array([.62,.22,.26])*reif
        inn=sm(prof(np.array([-.3]))[0]-.10,.24,np.hypot(p[:,0],p[:,1]))[:,None]*(p[:,2]<.25)[:,None]; return np.c_[c*(1-inn)+np.array([.52,.11,.13])*inn,np.full(len(v),.62)]
    o=iso(f,(-.62,-.62,-.62),(.62,.62,.72),.0098,Z['beere'],col=col,smooth=1); v=[];F=[]
    for i in range(N):
        if r.random()<.62: continue
        n=nn[i]; t=np.cross(n,r.normal(size=3)); t/=np.linalg.norm(t); b=np.cross(n,t); L=r.uniform(.05,.11); cu=r.uniform(.4,1.2); k0=len(v); B=C[i]+n*q[i]*.90; B=np.array([B[0]/bx+.045*math.sin(B[2]*2.6+s),B[1]/by,B[2]-.05*B[0]*math.sin(s*2.)]); K=8
        for k in range(K+1):
            u=k/K; c=B+n*L*(u-.5*cu*u*u)+t*L*cu*.8*u*u
            for m in range(5): w_=m*math.tau/5; v.append(c+(t*math.cos(w_)+b*math.sin(w_))*.0036*(1-.4*u))
        F+=[(k0+k*5+m,k0+k*5+(m+1)%5,k0+k*5+5+(m+1)%5,k0+k*5+5+m) for k in range(K) for m in range(5)]
    return gr(o,obj('h',v,F,Z['haar']))
def maracuja(Z,s=1):  # half fruit, opening towards +z
    r=np.random.default_rng(s); dent=lambda p:.020*vn(p*2.6+s)+.016*np.abs(fbm(p*5,3,s))-.010*fbm(p*9,2,s); q=lambda p:np.linalg.norm(p*np.array([1,1.03,.95]),axis=-1)-.62+dent(p); cut=lambda p:p[...,2]-.012*vn(p*3)
    def sc(v): t=np.clip(.5+.6*fbm(v*4,4,s),0,1)[:,None]; w,i=worley(v*22,s); k=((w<.20)&(i>.55))[:,None]*.55; c=np.array([.060,.010,.026])*(1-t)+np.array([.200,.034,.062])*t; return np.c_[c*(1-k)+np.array([.42,.20,.17])*k,np.full(len(v),.42)]
    skin=iso(lambda p:np.maximum(np.maximum(q(p),-(q(p)+.030)),cut(p)),(-.7,-.7,-.7),(.7,.7,.06),.0125,Z['schale'],col=sc,smooth=1)
    pith=iso(lambda p:np.maximum(np.maximum(q(p)+.028,-(q(p)+.140+.030*vn(p*5+s)+.02*fbm(p*11,2,s))),cut(p)-.004),(-.66,-.66,-.66),(.66,.66,.06),.0125,Z['pith'],smooth=2)
    P=[]
    for _ in range(9000):
        a=r.uniform(0,6.283); R=.40*math.sqrt(r.uniform()); c=np.array([math.cos(a)*R,math.sin(a)*R,-.075+.055*(1-(R/.42)**2)+r.uniform(-.03,.04)])
        if len(P)<27 and all(np.linalg.norm(c-x[0])>.128 for x in P): P.append((c,a+r.normal(0,.7),r.uniform(-.35,.35),r.uniform(.85,1.15)))
    def loc(p,c,a,k): d=p-c; u=d[...,0]*math.cos(a)+d[...,1]*math.sin(a); z=d[...,2]; return np.stack([u*math.cos(k)+z*math.sin(k),-d[...,0]*math.sin(a)+d[...,1]*math.cos(a),z*math.cos(k)-u*math.sin(k)],-1)
    def sack(p,c,a,k,g): e=loc(p,c,a,k); return ell(e*np.stack([e[...,0]*0+1,1+1.8*e[...,0],1+1.8*e[...,0]],-1),.150*g,.074*g,.070*g)
    def pf(p):
        d=np.maximum(q(p)+.135,p[...,2]+.095+.03*vn(p*6))
        for c in P: d=smin(d,sack(p,*c),.020)
        return np.maximum(d,q(p)+.105)+.004*vn(p*13)
    pulp=iso(pf,(-.56,-.56,-.32),(.56,.56,.14),.0115,Z['pulp'],smooth=2); bett=iso(lambda p:np.maximum(q(p)+.138,p[...,2]+.150+.03*vn(p*5)),(-.6,-.6,-.62),(.6,.6,.0),.02,Z['saft'],smooth=2); os=[skin,pith,pulp,bett]; v,f=ico(3)
    for n,(c,a,k,g) in enumerate(P):
        if n%5>2: continue # not every sac shows a pip
        w=v*np.array([.066,.040,.026]); w[:,1]*=1-.35*v[:,0]; o=obj('k',w,f,Z['kernchen']); o.location=c+np.array([math.cos(a)*-.02,math.sin(a)*-.02,-.014]); o.rotation_euler=(r.uniform(-.3,.3),k,a); os.append(o)
    return gr(*os)
def bohne(Z,s=1):  # flat side with the S-shaped centre cut, chaff left in it, wrinkled round back
    linie=lambda x:.026*np.sin(x*7.5+s)+.008*np.sin(x*15+2*s)
    def f(p):
        x,y,z=p[...,0],p[...,1],p[...,2]; y2=y*(1+.12*x); c=np.where(z>0,.120,.235); d=(np.sqrt((x/.42)**2+(y2/.305)**2+(z/c)**2)-1)*.17; g=np.abs(y-linie(x)); e=np.clip(1-(np.abs(x)/.40)**4,0,1)
        d=d-.020*np.exp(-((g-.070)/.045)**2)*e*sm(-.02,.03,z)+(.085*np.exp(-(g/.020)**2)+.022*np.exp(-(g/.045)**2))*e*sm(-.03,.03,z)
        for k in range(4): x0=(-.33,.31,-.05,.17)[k]+.03*math.sin(s*3+k); sd=1 if (k+s)%2 else -1; ln=.10+.06*((k*7+s*3)%5)/4; d=d+.016*np.exp(-((x-x0-.35*(y*sd-.03)*(1 if k%2 else -1)-.012*np.sin(y*40+k))/.0065)**2)*sm(ln,.02,np.abs(y*sd-.03))*(y*sd>0)*sm(-.02,.03,z)
        return d+.0030*fbm(np.stack([x*5,y*12,z*12],-1)+s,3,s)+.006*vn(p*3.5+s)
    def col(v): g=np.abs(v[:,1]-linie(v[:,0])-.012); ch=(sm(.030,.010,g)*(v[:,2]>-.02)*np.clip(.45+.9*fbm(v*np.array([9,25,9]),3,s),0,1))[:,None]; t=np.clip(.5+.7*fbm(v*np.array([5,12,12])+s,4,s),0,1)[:,None]; return np.c_[(np.array([.062,.0235,.0125])*(1-t)+np.array([.125,.052,.028])*t)*(1-ch)+np.array([.56,.31,.10])*ch,.52+.12*t]
    return gr(iso(f,(-.47,-.36,-.29),(.47,.36,.20),.0088,Z['bohne'],col=col,smooth=2))
def spritzer(Z,s=1):  # black coffee in the air. 1: a long whipping wave, 2: a curl that throws drops off its outside
    r=np.random.default_rng(s*7+3); B=[]; n=84
    if s==1: weg=lambda t:(-1.45+2.9*t,.42*math.sin(t*5.6+.5)*(1-.35*t)+.18*t-.05); dick=lambda t:.040+.150*math.exp(-((t-.24)/.13)**2)+.095*math.exp(-((t-.66)/.10)**2)*(1+.2*math.sin(t*40))
    else: weg=lambda t:((.36+.52*t)*math.cos(3.9-5.0*t),(.36+.52*t)*.86*math.sin(3.9-5.0*t)); dick=lambda t:.036+.155*math.exp(-((t-.46)/.17)**2)+.050*math.exp(-((t-.82)/.07)**2)
    for i in range(n):
        t=i/(n-1); x,z=weg(t); x2,z2=weg(t+.004); e=min(1,t/.06,(1-t)/.10)**.6; h=max(.012,dick(t)*e*(1+.16*math.sin(t*23+s))); B.append((x,.13*math.sin(t*6+s),z,min(h,.020+.045*e),h,math.atan2(z2-z,x2-x)))
    TT=[(.16,1,.34),(.21,1,.17),(.30,-1,.26),(.52,1,.12),(.61,-1,.40),(.69,-1,.15),(.75,1,.30),(.93,1,.10)] if s==1 else [(.20,1,.13),(.33,1,.30),(.40,1,.12),(.49,1,.42),(.58,1,.20),(.70,1,.34),(.88,1,.14)]
    for k,(t,sd,L) in enumerate(TT):
        x,y,z,q,h,an=B[int(t*(n-1))]; a=an+sd*math.pi/2-sd*r.uniform(.15,.75); bg=r.uniform(-.5,.5)
        for m in range(15):
            u=m/14; e=.011+.034*(1-u)**2.2+r.uniform(.8,1.2)*(.024*math.exp(-((u-1)/.07)**2)+.012*math.exp(-((u-.62)/.05)**2)*(k%2)); w=a+bg*u; B.append((x+math.cos(w)*(h*.6+L*u),y+.10*u*math.sin(k*2.),z+math.sin(w)*(h*.6+L*u)-.10*u*u*L,e,e,0))
        if L>.18: # a drop that has just let go
            for g in(1.28,1.55)[:1+k%2]: e=r.uniform(.016,.040); w=a+bg*1.1; B.append((x+math.cos(w)*(h*.6+L*g),y,z+math.sin(w)*(h*.6+L*g)-.10*L,e,e*1.15,w))
    for k in range(9): e=.010+.030*r.random()**2; B.append((r.uniform(-1.4,1.4),r.uniform(-.3,.3),r.uniform(-.75,.95),e,e,0))
    def f(p):
        d=np.full(p.shape[:-1],9.)
        for x,y,z,q,h,an in B:
            c,s_=math.cos(an),math.sin(an); X=p[...,0]-x; Zz=p[...,2]-z; u=X*c+Zz*s_; w=-X*s_+Zz*c; d=smin(d,(np.sqrt((u/max(q,.05 if h>q else q))**2+((p[...,1]-y)/q)**2+(w/h)**2)-1)*q,.030)
        return d
    return gr(iso(f,(-1.65,-.42,-1.15),(1.75,.42,1.35),.0155,Z['kaffee'],smooth=4))
def zimt(Z,s=1):
    v=[];f=[];col=[]; NU,NV=220,90; L=3.0
    for lay in(0,1):
        for i in range(NU+1):
            a=(i/NU*2-1); ang=abs(a)*8.6; R=.215-.0165*ang; sg=1 if a>0 else -1
            for j in range(NV+1): v.append((sg*(.196-R*math.cos(ang)),R*math.sin(ang)*1.0+.02*0,(j/NV-.5)*L))
    v=np.array(v); c=np.tile(np.repeat(np.linspace(-1,1,NU+1),NV+1),2); out=np.repeat([0,1],(NU+1)*(NV+1)); n=np.zeros_like(v); ang=np.abs(c)*8.6; sg=np.sign(c+1e-9); n[:,0]=-sg*np.cos(ang); n[:,1]=np.sin(ang)
    st=fbm(np.c_[c*14,v[:,2]*1.6,out*3.],4,s); v=v+n*((out-.5)*.020+.007*st+.010*vn(np.c_[c*3,v[:,2]*1.2,out*0.]+s))[:,None]; v[:,0]+=.025*np.sin(v[:,2]*1.3+s); v[:,2]+=.03*vn(np.c_[c*9,out*0.,np.sign(v[:,2])*3+s])*(np.abs(v[:,2])>L*.49)
    M_=NV+1; T=(NU+1)*M_
    for i in range(NU):
        for j in range(NV): q=i*M_+j; f+=[(q,q+1,q+M_+1,q+M_),(T+q,T+q+M_,T+q+M_+1,T+q+1)]
        for j in(0,NV): q=i*M_+j; f.append((q,q+M_,T+q+M_,T+q))
    for i in(0,NU):
        for j in range(NV): q=i*M_+j; f.append((q,q+1,T+q+1,T+q))
    t=np.clip(.5+.6*st,0,1)[:,None]; return gr(obj('z',v,f,Z['zimt'],True,np.c_[np.array([.21,.066,.020])*(1-t)+np.array([.46,.185,.066])*t,np.full(len(v),.78)]))
def zeste(Z,s=1):  # orange peel curl, pored outside, pith inside
    NU,NV=260,34; v=[];col=[];f=[]; r=np.random.default_rng(s)
    for lay in(0,1):
        u=np.linspace(0,1,NU+1); w=np.linspace(-1,1,NV+1); U,W=np.meshgrid(u,w,indexing='ij'); a=U*2*np.pi*1.45; R=.36+.07*np.sin(U*4+s); hw=.21*np.sin(np.pi*np.clip(U*.94+.03,0,1))**.35*(1+.12*vn(np.stack([U*9,W*0+np.sign(W),W*0+s],-1)))
        n=np.stack([np.cos(a),np.sin(a),0*a],-1); P=np.stack([np.cos(a)*R,np.sin(a)*R,(U-.5)*1.15+W*hw],-1); pore,_=worley(np.stack([U*58,W*6.5,U*0],-1),s); th=.055*(1-np.abs(W)**4)
        P=P+n*((lay-.5)*th+(.020*np.clip(pore,0,.55)+.008*fbm(P*5,3,s) if lay else .008*fbm(P*14,3,s)))[...,None]; v.append(P.reshape(-1,3)); c=np.array([.82,.185,.004])*(1-.40*(1-np.clip(pore*1.6,0,1)))[...,None] if lay else np.array([.84,.55,.17])*(1+.12*fbm(P*9,3,s))[...,None]; col.append(np.c_[c.reshape(-1,3),np.full(c.size//3,.33 if lay else .75)])
    M_=NV+1;T=(NU+1)*M_
    for i in range(NU):
        for j in range(NV): q=i*M_+j; f+=[(q,q+1,q+M_+1,q+M_),(T+q,T+q+M_,T+q+M_+1,T+q+1)]
        for j in(0,NV): q=i*M_+j; f.append((q,q+M_,T+q+M_,T+q))
    return gr(obj('o',np.concatenate(v),f,Z['orange'],True,np.concatenate(col)))
def vanille(Z,s=1):  # shrivelled pod: long wrinkles, a flattened body, a hooked stem end
    NU,NV=300,64; u=np.linspace(0,1,NU+1); a=np.linspace(0,2*np.pi,NV,endpoint=False); U,A=np.meshgrid(u,a,indexing='ij'); hk=np.clip((U-.90)/.10,0,1); x=(U-.5)*2.9-.10*hk**2; cy=.20*np.sin(U*3.0+s)+.05*np.sin(U*8+s)+.17*hk**1.6; cz=.05*np.sin(U*5+s)
    R=.074*np.clip(np.minimum(U/.05,1)**.6*(1-.55*sm(.72,.96,U)),.05,1)*(1+.10*np.sin(U*9+s)); d=A+.5*np.sin(U*3+s); W=.17*np.sin(d*9+2.2*vn(np.stack([U*7,np.cos(A),np.sin(A)],-1)+s))+.16*fbm(np.stack([U*9,np.cos(A)*3.2,np.sin(A)*3.2],-1)+s,4,s); R=R*(1+W); R[0]*=.02; R[-1]*=.35
    P=np.stack([x,cz+R*1.30*np.cos(A),cy+R*.82*np.sin(A)],-1); f=[(i*NV+j,(i+1)*NV+j,(i+1)*NV+(j+1)%NV,i*NV+(j+1)%NV) for i in range(NU) for j in range(NV)]+[tuple(range(NV)),tuple(range(NU*NV,NU*NV+NV))[::-1]]; t=np.clip(.45+1.6*W,0,1).reshape(-1,1); return gr(obj('v',P.reshape(-1,3),f,Z['vanille'],True,np.c_[np.array([.010,.0050,.0038])*(1-t)+np.array([.060,.024,.012])*t,.46-.14*t]))
def _hasel(p,k=1.): 
    z=p[...,2]; rr=np.linalg.norm(p,axis=-1); up=np.clip(z/np.maximum(rr,1e-6),0,1); return rr-.40*k*(1+.13*up**7)
def haselkern(Z,s=1,hell=False):
    f=lambda p:_hasel(p)-.012*fbm(p*3+s,3,s)-.007*np.abs(fbm(np.stack([p[...,0]*9,p[...,1]*9,p[...,2]*3],-1)+s,3,s)); 
    def col(v):
        a=np.arctan2(v[:,1],v[:,0]); n=fbm(np.c_[np.cos(a)*6,np.sin(a)*6,v[:,2]*2.2]+s+.35*fbm(v*3,3,s)[:,None],5,s,.62); t=(sm(.62,.95,.55*n+.75*fbm(v*2.6,3,s+4))*.8)[:,None]; t=t*0+(.93+.07*np.sign(n))[:,None] if hell else t; g=np.clip(.5+.6*n,0,1)[:,None]; return np.c_[(np.array([.085,.026,.011])*(1-g)+np.array([.215,.075,.029])*g)*(1-t)+np.array([.70,.48,.26])*t,np.full(len(v),.55)]
    return gr(iso(f,(-.5,-.5,-.5),(.5,.5,.55),.011,Z['hasel'],col=col,smooth=2))
def haselschale(Z,s=1,offen=True):  # cracked shell; the nut still sits inside
    def cs(v):
        a=np.arctan2(v[:,1],v[:,0]); st=.8*fbm(np.c_[np.cos(a)*8,np.sin(a)*8,v[:,2]*.7]+s+.2*fbm(v*2,2,s)[:,None],5,s,.65)+.3*fbm(v*2.2,3,s+1); base=sm(-.24,-.33,v[:,2])[:,None]; t=np.clip(.5+.7*st,0,1)[:,None]; inn=(np.linalg.norm(v,axis=1)<.485)[:,None]; c=(np.array([.105,.033,.011])*(1-t)+np.array([.270,.098,.033])*t)*(1-base)+np.array([.50,.33,.19])*base; return np.c_[np.where(inn&offen,np.array([.36,.19,.095]),c),np.full(len(v),.36)+.35*base[:,0]]
    q=lambda p:_hasel(p,1.32)-.006*fbm(p*3+s,2,s); cut=lambda p:.82*p[...,1]+.35*p[...,2]-.05-.05*fbm(p*3.4+s,3,s)-.012*fbm(p*14,2,s)
    f=(lambda p:np.maximum(np.maximum(q(p),-(q(p)+.048)),-cut(p))) if offen else q
    o=iso(f,(-.62,-.62,-.62),(.62,.62,.72),.013,Z['nussschale'],col=cs,smooth=1); 
    if not offen: return gr(o)
    k=haselkern(Z,s+3); k.location=(0,-.03,-.06); k.rotation_euler=(.4,.2,s); return gr(o,k)
def halbnuss(Z,s=1):
    f=lambda p:np.maximum(_hasel(p)-.008*fbm(p*4+s,3,s),np.maximum(p[...,1]-.006*fbm(p*9,3,s),-ell(p-np.array([0,.0,.02]),.10,.05,.20)))
    def col(v): i=(v[:,1]>-.02)[:,None]; t=np.clip(.5+.7*fbm(v*np.array([6,6,2])+s,4,s),0,1)[:,None]; return np.c_[np.where(i,np.array([.78,.58,.34]),np.array([.13,.042,.014])*(1-t)+np.array([.24,.085,.028])*t),np.full(len(v),.55)]
    return gr(iso(f,(-.5,-.5,-.5),(.5,.06,.55),.011,Z['hasel'],col=col,smooth=1))
def pistkern(Z,s=1):  # shrivelled kernel, papery purple-tan skin rubbed off the green
    def f(p): th=np.arctan2(p[...,2],p[...,1]); e=ell(p*np.stack([p[...,0]*0+1,1+.22*p[...,0],1+.15*p[...,0]],-1),.42,.225,.205); return e-.022*fbm(p*2.4+s,3,s)-.016*np.abs(vn(np.stack([p[...,0]*2.4,np.cos(th)*3.2,np.sin(th)*3.2],-1)+s))-.007*fbm(np.stack([p[...,0]*5,p[...,1]*22,p[...,2]*22],-1),2,s)
    def col(v): n=fbm(v*np.array([2.2,4.5,4.5])+s,4,s); t=sm(.02,.12,n)[:,None]; g=np.clip(.5+.7*fbm(v*np.array([3,12,12]),4,s+3),0,1)[:,None]; k=np.clip(.5+.9*fbm(v*np.array([2,5,5])+s,3,s+7),0,1)[:,None]; return np.c_[(np.array([.24,.27,.030])*(1-g)+np.array([.50,.48,.085])*g)*(1-t)+((np.array([.20,.075,.095])*k+np.array([.44,.30,.16])*(1-k))*(.75+.4*g))*t,.42+.18*t]
    return gr(iso(f,(-.52,-.33,-.31),(.52,.33,.31),.0092,Z['pkorn'],col=col,smooth=1))
def pistschale(Z,s=1):
    os=[]
    for sg in(-1,1):
        q=lambda p:ell(p,.56,.34,.33)-.005*fbm(p*4+s,2,s); f=lambda p:np.maximum(np.maximum(q(p),-(q(p)+.036)),-p[...,2]*sg+.004)
        def col(v): t=np.clip(.5+.5*fbm(v*np.array([2,8,8])+s,3,s),0,1)[:,None]; tip=sm(-.36,-.55,v[:,0])[:,None]; return np.c_[(np.array([.60,.44,.27])*(1-t)+np.array([.76,.62,.43])*t)*(1-tip)+np.array([.40,.24,.12])*tip,np.full(len(v),.42)]
        o=iso(f,(-.62,-.4,-.38),(.62,.4,.38),.0115,Z['pschale'],col=col,smooth=1); e=gr(o); o.location=(.56,0,0); e.location=(-.56,0,0); e.rotation_euler=(0,-.25*sg,0); os.append(e)
    k=pistkern(Z,s+2); k.location=(-.01,0,0); return gr(*os,k)
def mandeln(Z,M,s=1): v,f,c=gebrannt(s*7+2); return gr(obj('m',v,f,M['zucker'],True,c))
def frieren(Z,M,s=1): v,f=himb(s+4); return gr(obj('f',v*.24,f,M['rasp']))
def krokant(Z,M,s=1): v,f,c=kroka(s+15); return gr(obj('k',v*.25,f,M['krok'],True,c))
def kristalle(Z,M,s=1): me=crystal(s+20); o=link(me,M['sugar'],None); o.scale=(.15,)*3; return gr(o)
def broesel(Z,M,s=1): v,f=speku(s+40); return gr(obj('b',v*.24,f,M['crumb']))

def _bx(x,y,cx,cy,hx,hy,r=.02): a=np.abs(x-cx)-hx+r; b=np.abs(y-cy)-hy+r; return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r
def spekulatius(Z,s=1):  # moulded windmill biscuit, tower along x, face towards +z
    C=.40; rd=lambda d,w:sm(w,w*.35,np.abs(d)); arm=[(math.cos(a),math.sin(a)) for a in(.62,-.62,math.pi-.62,math.pi+.62)]
    def flach(x,y):
        q=np.stack([x,y,x*0],-1); x=x+.012*vn(q*4+s); y=y+.012*vn(q*4+s+7); w=.27+.16*sm(-.1,-1.0,x); d=np.maximum(np.abs(y)-w,np.abs(x+.38)-.66); d=smin(d,_bx(x,y,-.86,0,.24,.47,.07),.05); d=smin(d,np.hypot(x-C,y)-.535,.06)
        for c,n in arm:
            u=(x-C)*c+y*n; v=-(x-C)*n+y*c; d=smin(d,_bx(u,v,.38,0,.36,.15,.06),.045)
        return smax(d,-_bx(x,y,-.36,0,.17,.055,.05),.03)-.010*vn(q*9+s)
    def relief(x,y):
        r=np.zeros_like(x)
        for c,n in arm:
            u=(x-C)*c+y*n; v=-(x-C)*n+y*c; on=(u>.08)&(u<.70); r=np.maximum(r,on*rd(v,.030)); fl=on&(np.abs(v)<.125)&(u>.16); r=np.maximum(r,fl*np.maximum(rd(np.abs(v)-.105,.020),.8*rd((u*7.5)%1-.5,.17)*(np.abs(v)>.02)))
        r=np.maximum(r,sm(.085,.055,np.hypot(x-C,y))); b=(x>-1.06)&(x<-.60)&(np.abs(np.abs(y)-.215)<.17); r=np.maximum(r,b*rd((x*10.5)%1-.5,.27))
        for cx,cy in((-.45,.20),(-.45,-.20),(-.20,.19),(-.20,-.19)): r=np.maximum(r,rd(_bx(x,y,cx,cy,.075,.055,.01),.020))
        return np.maximum(r,rd(_bx(x,y,-.36,0,.17,.055,.05)-.030,.020))
    def f(p):
        x,y=p[...,0],p[...,1]; z=p[...,2]+.05*x*x-.03*y; d2=flach(x[:,:,:1],y[:,:,:1]); h=.125+.036*relief(x[:,:,:1],y[:,:,:1])*sm(-.02,-.06,d2)+.012*vn(np.stack([x,y,x*0],-1)[:,:,:1]*3+s); w,i=worley(p*17,s); return smax(d2+.35*np.maximum(-z-.02,0)*.3,np.maximum(z-h,-z-.13),.045)-.0045*fbm(p*20,3,s)+.013*sm(.30,.08,w)*(i>.62)
    def col(v):
        x,y=v[:,0],v[:,1]; e=sm(-.10,.0,flach(x,y)); r=relief(x,y); n=fbm(v*3,4,s+2); g=vn(v*60); t=np.clip(.62+.30*n+.20*r-.62*e+.10*g,0,1)[:,None]; c=np.array([.235,.078,.020])*(1-t)+np.array([.560,.245,.078])*t; w,i=worley(v*22,s+4); sp=((w<.14)&(i>.72))[:,None]*.55; return np.c_[c*(1-sp)+np.array([.13,.05,.02])*sp,np.full(len(v),.82)]
    return gr(iso(f,(-1.2,-.62,-.22),(1.15,.62,.22),.0115,Z['keks'],col=col,smooth=1))
def vollmandel(Z,s=1):  # almond in its shell: pointed, keeled along one side, fibrous and pitted
    def grund(p):
        x=p[...,0]; t=np.clip((x+.62)/1.30,0,1); pr=np.sin(np.pi*t**.80)**.62*(1-.18*t); y=p[...,1]+.05*x*x; return t,np.hypot(y/.40,p[...,2]/.275),pr
    def pits(p): q=p*np.array([5.2,10.5,10.5])+.35*vn(p*4+s)[...,None]; w,i=worley(q,s); return sm(.40,.14,w)*(i>.22)
    def f(p):
        t,ro,pr=grund(p); d=(ro-pr)*.275; k=np.exp(-(p[...,2]/.030)**2)*(p[...,1]>0)*.022; fa=vn(p*np.array([3.,17,17])+s*3); return np.maximum(d-k+.010*fa+.040*pits(p)-.005*fbm(p*18,3,s),np.abs(p[...,0]-.03)-.655)
    def col(v): t=np.clip(.62+.40*fbm(v*np.array([3.,14,14]),4,s)+.12*vn(v*3),0,1)[:,None]; k=pits(v)[:,None]*.80; c=np.array([.270,.105,.034])*(1-t)+np.array([.560,.295,.115])*t; return np.c_[c*(1-k)+np.array([.150,.060,.022])*k,np.full(len(v),.74)]
    return gr(iso(f,(-.70,-.52,-.36),(.76,.50,.36),.0095,Z['holz'],col=col,smooth=1))
