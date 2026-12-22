from stuecke import *
def zmats():
    Z={}
    Z['beere']=mat('beere',vcol=True,spec=.45,sss=.55,sssr=(1,.12,.12),sssc=.09,coat=.04,sheen=.55,bump=[(38,.0030,4)]); Z['haar']=mat('haar',(.52,.26,.09),.5)
    Z['schale']=mat('schale',vcol=True,spec=.45,coat=.12,bump=[(7,.030,5),(45,.003,3)]); Z['pith']=mat('pith',(.80,.64,.50),.7,.3,sss=.4,sssr=(1,.6,.4),sssc=.05,bump=[(16,.010,5)])
    Z['pulp']=mat('pulp',(1,.96,.85),.09,.5,trans=1,ior=1.33,vol=((1,.74,.14),1.8)); Z['saft']=mat('saft',(.86,.42,.022),.12,.5,sss=.5,sssr=(1,.5,.08),sssc=.1); Z['kernchen']=mat('kernchen',(.010,.006,.005),.22,.5,coat=.4)
    Z['bohne']=mat('bohne',vcol=True,spec=.42,coat=.06,bump=[(14,.004,6),(60,.0014,3)]); Z['kaffee']=mat('kaffee',(1,1,1),.015,.5,trans=1,ior=1.33,vol=((.62,.37,.19),27.))
    Z['zimt']=mat('zimt',vcol=True,spec=.2,sss=.1,bump=[(24,.010,8)]); Z['orange']=mat('orange',vcol=True,spec=.45,coat=.1,sss=.25,sssr=(1,.5,.15),sssc=.05)
    Z['vanille']=mat('vanille',vcol=True,spec=.5,coat=.15,bump=[(20,.006,6)]); Z['hasel']=mat('hasel',vcol=True,spec=.35,sss=.15,sssr=(1,.5,.2),sssc=.04,bump=[(22,.004,6)]); Z['nussschale']=mat('nussschale',vcol=True,spec=.4,sss=.08,bump=[(28,.004,6)])
    Z['blond']=mat('blond',(.74,.54,.31),.55,.35,sss=.45,sssr=(1,.65,.35),sssc=.06,bump=[(14,.008,6)]); Z['pschale']=mat('pschale',vcol=True,spec=.35,sss=.25,sssr=(1,.7,.45),sssc=.05,bump=[(20,.005,6)]); Z['pkorn']=mat('pkorn',vcol=True,spec=.4,sss=.3,sssr=(1,.8,.3),sssc=.05,bump=[(14,.010,6)])
    return Z
def gr(*os):
    e=empty()
    for o in os: o.parent=e
    return e
ell=lambda p,a,b,c:(np.sqrt((p[...,0]/a)**2+(p[...,1]/b)**2+(p[...,2]/c)**2)-1)*min(a,b,c)
def himbeere(Z,s=1):  # tapering berry of many unequal drupelets, bloom on the skin, dried styles, hollow base
    r=np.random.default_rng(s); prof=lambda z:np.where(z>-.05,.46*np.sqrt(np.clip(1-((z+.05)/.72)**2,0,1)),.46-.13*((z+.05)/.52)**2); N=84; zz=np.linspace(-.52,.66,400); w=np.cumsum(prof(zz)+.04); w/=w[-1]
    z=np.interp((np.arange(N)+.5)/N,w,zz); a=np.arange(N)*2.39996+r.uniform(-.25,.25,N); pos=lambda:np.c_[np.cos(a)*prof(z),np.sin(a)*prof(z),z]
    for _ in range(140): # push neighbours apart along the surface
        X=pos(); D=X[:,None]-X[None]; L=np.linalg.norm(D,axis=2)+np.eye(N); W=np.clip(.200-L,0,1)*(1-np.eye(N)); G=(D/L[...,None]*W[...,None]).sum(1)*.35; z=np.clip(z+G[:,2],-.54,.66); a=a+(-np.sin(a)*G[:,0]+np.cos(a)*G[:,1])/np.maximum(prof(z),.08)
    C=pos(); q=r.uniform(.112,.132,N)*np.where(z>.45,.82,1); nn=np.c_[np.cos(a)*prof(z),np.sin(a)*prof(z),.35*(z+.05)]; nn/=np.linalg.norm(nn,axis=1)[:,None]; C=C+nn*r.uniform(-.040,-.018,N)[:,None]; krumm=lambda p:np.stack([(p[...,0]-.05*np.sin(p[...,2]*2.6+s))*(1+.05*math.sin(s)),p[...,1]*(1.06),p[...,2]],-1)
    def f(p):
        p=krumm(p)+.012*np.stack([vn(p*4+s),vn(p*4+s+5),vn(p*4+s+9)],-1); d=np.full(p.shape[:-1],9.)
        for c,k,n in zip(C,q,nn): e=p-c; t=e@n; d=smin(d,np.sqrt(np.maximum((e*e).sum(-1)+t*t*.10,0))-k,.013)
        z_=p[...,2]; rho=np.hypot(p[...,0],p[...,1]); core=np.maximum(rho-(prof(z_)-.04),np.maximum(z_-.58,-.52-z_)); hole=ell(p-np.array([0,0,-.60]),.25,.25,.80); return np.maximum(np.minimum(d,core),-hole)
    tint=r.uniform(0,1,N)
    def col(v):
        p=krumm(v); L=np.linalg.norm(p[:,None]-C[None],axis=2)-q; i=L.argmin(1); t=(tint[i]*.6+.2*(1+vn(v*3+s))*.9)[:,None]; so=np.sort(L,axis=1); rille=sm(.030,.0,so[:,1]-so[:,0])[:,None]; c=(np.array([.27,.0045,.018])*(1-t)+np.array([.47,.022,.045])*t)*(1-.45*rille); inn=(np.hypot(p[:,0],p[:,1])<prof(p[:,2])-.10)[:,None]&(p[:,2]<.3)[:,None]; return np.c_[np.where(inn,np.array([.50,.10,.10]),c),np.full(len(v),.46)]
    o=iso(f,(-.66,-.66,-.68),(.66,.66,.80),.0115,Z['beere'],col=col,smooth=2); v=[];F=[]
    for i in range(N):
        if r.random()<.35: continue
        n=nn[i]; t=np.cross(n,r.normal(size=3)); t/=np.linalg.norm(t); b=np.cross(n,t); L=r.uniform(.07,.15); cu=r.uniform(.3,1.1); k0=len(v); base=C[i]+n*q[i]*.86; base=np.array([base[0]+.05*math.sin(base[2]*2.6+s),base[1]/1.06,base[2]]); K=9
        for k in range(K+1):
            u=k/K; c=base+n*L*(u-.45*cu*u*u)+t*L*cu*.8*u*u
            for m in range(5): w_=m*math.tau/5; v.append(c+(t*math.cos(w_)+b*math.sin(w_))*(.0052*(1-.45*u)+.004*math.exp(-((u-1)/.08)**2)))
        F+=[(k0+k*5+m,k0+k*5+(m+1)%5,k0+k*5+5+(m+1)%5,k0+k*5+5+m) for k in range(K) for m in range(5)]
    return gr(o,obj('h',v,F,Z['haar']))
def maracuja(Z,s=1):  # half fruit, opening towards +z
    r=np.random.default_rng(s); dent=lambda p:.020*vn(p*2.6+s)+.016*np.abs(fbm(p*5,3,s))-.010*fbm(p*9,2,s); q=lambda p:np.linalg.norm(p*np.array([1,1.03,.95]),axis=-1)-.62+dent(p); cut=lambda p:p[...,2]-.012*vn(p*3)
    def sc(v): t=np.clip(.5+.6*fbm(v*4,4,s),0,1)[:,None]; w,i=worley(v*22,s); k=((w<.16)&(i>.7))[:,None]*.6; c=np.array([.030,.006,.016])*(1-t)+np.array([.105,.020,.040])*t; return np.c_[c*(1-k)+np.array([.26,.12,.09])*k,np.full(len(v),.42)]
    skin=iso(lambda p:np.maximum(np.maximum(q(p),-(q(p)+.030)),cut(p)),(-.7,-.7,-.7),(.7,.7,.06),.0125,Z['schale'],col=sc,smooth=1)
    pith=iso(lambda p:np.maximum(np.maximum(q(p)+.028,-(q(p)+.090+.022*vn(p*5+s))),cut(p)-.004),(-.66,-.66,-.66),(.66,.66,.06),.0125,Z['pith'],smooth=2)
    P=[]
    for _ in range(6000):
        a=r.uniform(0,6.283); R=.475*math.sqrt(r.uniform()); c=np.array([math.cos(a)*R,math.sin(a)*R,-.045+.05*(1-(R/.47)**2)+r.uniform(-.025,.03)])
        if len(P)<46 and all(np.linalg.norm(c-x[0])>.112 for x in P): P.append((c,a+r.uniform(-.8,.8)))
    def loc(p,c,a): d=p-c; return np.stack([d[...,0]*math.cos(a)+d[...,1]*math.sin(a),-d[...,0]*math.sin(a)+d[...,1]*math.cos(a),d[...,2]],-1)
    def pf(p):
        d=np.maximum(q(p)+.085,p[...,2]+.055+.02*vn(p*6))
        for c,a in P: d=smin(d,ell(loc(p,c,a),.098,.070,.072),.042)
        return np.maximum(d,q(p)+.060)
    pulp=iso(pf,(-.6,-.6,-.32),(.6,.6,.14),.0125,Z['pulp'],smooth=2); bett=iso(lambda p:np.maximum(q(p)+.088,p[...,2]+.125+.03*vn(p*5)),(-.6,-.6,-.62),(.6,.6,.0),.02,Z['saft'],smooth=2); os=[skin,pith,pulp,bett]; v,f=ico(3)
    for c,a in P: w=v*np.array([.060,.038,.024]); w[:,1]*=1-.35*v[:,0]; o=obj('k',w,f,Z['kernchen']); o.location=c+np.array([0,0,.004]); o.rotation_euler=(r.uniform(-.4,.4),r.uniform(-.4,.4),a); os.append(o)
    return gr(*os)
def bohne(Z,s=1):  # flat side with the S-shaped centre cut, chaff left in it, wrinkled round back
    linie=lambda x:.026*np.sin(x*7.5+s)+.008*np.sin(x*15+2*s)
    def f(p):
        x,y,z=p[...,0],p[...,1],p[...,2]; y2=y*(1+.12*x); c=np.where(z>0,.120,.235); d=(np.sqrt((x/.42)**2+(y2/.305)**2+(z/c)**2)-1)*.17; g=np.abs(y-linie(x)); e=np.clip(1-(np.abs(x)/.40)**4,0,1)
        d=d-.020*np.exp(-((g-.070)/.045)**2)*e*sm(-.02,.03,z)+(.085*np.exp(-(g/.020)**2)+.022*np.exp(-(g/.045)**2))*e*sm(-.03,.03,z)
        return d+.0022*fbm(np.stack([x*5,y*12,z*12],-1)+s,3,s)+.006*vn(p*3.5+s)
    def col(v): g=np.abs(v[:,1]-linie(v[:,0])); ch=(sm(.030,.010,g)*(v[:,2]>-.02)*np.clip(.45+.9*fbm(v*np.array([9,25,9]),3,s),0,1))[:,None]; t=np.clip(.5+.7*fbm(v*np.array([5,12,12])+s,4,s),0,1)[:,None]; return np.c_[(np.array([.040,.0155,.0075])*(1-t)+np.array([.082,.034,.015])*t)*(1-ch)+np.array([.34,.19,.09])*ch,.40+.12*t]
    return gr(iso(f,(-.47,-.36,-.29),(.47,.36,.20),.0088,Z['bohne'],col=col,smooth=2))
def spritzer(Z,s=1):  # a thin sheet of black coffee tearing into threads and drops
    r=np.random.default_rng(s); B=[]; n=60; ph=s*1.3
    for i in range(n):
        t=i/(n-1); x=-1.3+2.6*t; z=.60*math.sin(t*3.0+.2)-.30; B.append((x,.10*math.sin(t*5+s),z,.022+.055*math.sin(math.pi*t)**.8,.03+.17*math.sin(math.pi*min(1,t*1.1))**1.3*(.8+.3*math.sin(t*13+ph)),math.atan2(.60*3*math.cos(t*3+.2),2.6)))
    for k in range(8):
        t=.10+.105*k+r.uniform(-.03,.03); i=int(t*(n-1)); x,y,z,q,h,an=B[i]; L=r.uniform(.14,.46); a=an+math.pi/2+r.uniform(-.45,.35)
        for m in range(11): u=m/10; e=.013+.030*(1-u)**2+.030*math.exp(-((u-1)/.09)**2)*r.uniform(.7,1.2); B.append((x+math.cos(a)*(h*.7+L*u),y+.12*u*math.sin(k*2.),z+math.sin(a)*(h*.7+L*u)-.10*u*u*L,e,e,0))
    for k in range(26): e=r.uniform(.012,.055)*r.uniform(.5,1); B.append((r.uniform(-1.4,1.5),r.uniform(-.3,.3),r.uniform(-.1,1.0),e,e*r.uniform(1,1.3),r.uniform(-1,1)))
    def f(p):
        d=np.full(p.shape[:-1],9.)
        for x,y,z,q,h,an in B:
            c,s_=math.cos(an),math.sin(an); X=p[...,0]-x; Zz=p[...,2]-z; u=X*c+Zz*s_; w=-X*s_+Zz*c; d=smin(d,(np.sqrt((u/max(q,.05 if h>q else q))**2+((p[...,1]-y)/q)**2+(w/h)**2)-1)*q,.030)
        return d
    return gr(iso(f,(-1.5,-.42,-.75),(1.65,.42,1.15),.0145,Z['kaffee'],smooth=4))
def zimt(Z,s=1):
    v=[];f=[];col=[]; NU,NV=220,90; L=2.1
    for lay in(0,1):
        for i in range(NU+1):
            a=(i/NU*2-1); ang=abs(a)*8.6; R=.215-.0165*ang; sg=1 if a>0 else -1
            for j in range(NV+1): v.append((sg*(.205-R*math.cos(ang)),R*math.sin(ang)*1.0+.02*0,(j/NV-.5)*L))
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
def haselkern(Z,s=1):
    f=lambda p:_hasel(p)-.012*fbm(p*3+s,3,s)-.007*np.abs(fbm(np.stack([p[...,0]*9,p[...,1]*9,p[...,2]*3],-1)+s,3,s)); 
    def col(v):
        a=np.arctan2(v[:,1],v[:,0]); n=fbm(np.c_[np.cos(a)*6,np.sin(a)*6,v[:,2]*2.2]+s+.35*fbm(v*3,3,s)[:,None],5,s,.62); t=(sm(.42,.80,.55*n+.75*fbm(v*2.6,3,s+4))*.85)[:,None]; g=np.clip(.5+.6*n,0,1)[:,None]; return np.c_[(np.array([.12,.042,.015])*(1-g)+np.array([.30,.125,.045])*g)*(1-t)+np.array([.70,.48,.26])*t,np.full(len(v),.55)]
    return gr(iso(f,(-.5,-.5,-.5),(.5,.5,.55),.011,Z['hasel'],col=col,smooth=2))
def haselschale(Z,s=1,offen=True):  # cracked shell; the nut still sits inside
    def cs(v):
        a=np.arctan2(v[:,1],v[:,0]); st=.8*fbm(np.c_[np.cos(a)*8,np.sin(a)*8,v[:,2]*.7]+s+.2*fbm(v*2,2,s)[:,None],5,s,.65)+.3*fbm(v*2.2,3,s+1); base=sm(-.24,-.33,v[:,2])[:,None]; t=np.clip(.5+.7*st,0,1)[:,None]; inn=(np.linalg.norm(v,axis=1)<.485)[:,None]; c=(np.array([.20,.075,.024])*(1-t)+np.array([.43,.215,.085])*t)*(1-base)+np.array([.56,.38,.21])*base; return np.c_[np.where(inn&offen,np.array([.36,.19,.095]),c),np.full(len(v),.36)+.35*base[:,0]]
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
def krokant(Z,M,s=1): v,f=kroka(s+15); return gr(obj('k',v*.26,f,M['krok']))
def kristalle(Z,M,s=1): me=crystal(s+20); o=link(me,M['sugar'],None); o.scale=(.17,)*3; return gr(o)
def broesel(Z,M,s=1): v,f=speku(s+40); return gr(obj('b',v*.24,f,M['crumb']))
