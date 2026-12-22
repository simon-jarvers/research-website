from stuecke import *
def zmats():
    Z={}
    Z['beere']=mat('beere',(.25,.0035,.014),.40,.45,sss=.5,sssr=(1,.10,.12),sssc=.10,coat=.08,bump=[(26,.004,4)]); Z['haar']=mat('haar',(.55,.30,.16),.5)
    Z['schale']=mat('schale',(.050,.010,.022),.42,.5,coat=.15,bump=[(6,.035,5),(40,.004,3)]); Z['pith']=mat('pith',(.78,.60,.47),.7,.3,sss=.4,sssr=(1,.6,.4),sssc=.05,bump=[(16,.010,5)])
    Z['pulp']=mat('pulp',(.99,.52,.05),.05,.5,trans=.86,ior=1.34,sss=.5,sssr=(1,.4,.05),sssc=.1); Z['kernchen']=mat('kernchen',(.012,.008,.006),.25,.5,coat=.4)
    Z['bohne']=mat('bohne',(.050,.017,.007),.36,.5,coat=.12,bump=[(9,.010,6),(45,.003,3)],mottle=.08); Z['kaffee']=mat('kaffee',(.060,.014,.003),.03,.6,trans=.35,ior=1.34,sss=.2,sssr=(1,.3,.1),sssc=.05,coat=.6)
    Z['zimt']=mat('zimt',vcol=True,spec=.2,sss=.1,bump=[(30,.006,8)]); Z['orange']=mat('orange',vcol=True,spec=.5,sss=.4,sssr=(1,.5,.15),sssc=.05)
    Z['vanille']=mat('vanille',vcol=True,spec=.55,coat=.3); Z['hasel']=mat('hasel',vcol=True,spec=.35,sss=.15,sssr=(1,.5,.2),sssc=.04,bump=[(22,.004,6)]); Z['nussschale']=mat('nussschale',vcol=True,spec=.4,sss=.08,bump=[(28,.004,6)])
    Z['blond']=mat('blond',(.74,.54,.31),.55,.35,sss=.45,sssr=(1,.65,.35),sssc=.06,bump=[(14,.008,6)]); Z['pschale']=mat('pschale',vcol=True,spec=.35,sss=.25,sssr=(1,.7,.45),sssc=.05,bump=[(20,.005,6)]); Z['pkorn']=mat('pkorn',vcol=True,spec=.4,sss=.3,sssr=(1,.8,.3),sssc=.05,bump=[(14,.010,6)])
    return Z
def gr(*os):
    e=empty()
    for o in os: o.parent=e
    return e
ell=lambda p,a,b,c:(np.sqrt((p[...,0]/a)**2+(p[...,1]/b)**2+(p[...,2]/c)**2)-1)*min(a,b,c)
def himbeere(Z,s=1):  # drupelets packed on a hollow cone, fine styles
    r=np.random.default_rng(s); C=[]; rows=[(.46,1,0),(.40,6,.155),(.25,10,.275),(.07,12,.345),(-.13,13,.375),(-.32,12,.365),(-.48,10,.315)]
    for j,(z,n,R) in enumerate(rows):
        for i in range(n): a=(i+.5*(j%2))/n*6.283+r.uniform(-.09,.09); C.append((math.cos(a)*R,math.sin(a)*R,z+r.uniform(-.025,.025),r.uniform(.098,.122)))
    C=np.array(C)
    def f(p):
        d=np.full(p.shape[:-1],9.)
        for x,y,z,q in C: d=smin(d,np.linalg.norm(p-np.array([x,y,z]),axis=-1)-q,.016)
        core=ell(p-np.array([0,0,-.02]),.33,.33,.47); hole=ell(p-np.array([0,0,-.52]),.17,.17,.42); return np.maximum(np.minimum(d,core),-hole)
    o=iso(f,(-.52,-.52,-.62),(.52,.52,.62),.0125,Z['beere'],smooth=2); v=[];F=[]
    for x,y,z,q in C[r.permutation(len(C))[:46]]:
        n=np.array([x,y,z*.55]);n/=np.linalg.norm(n); t=np.cross(n,r.normal(size=3)); t/=np.linalg.norm(t); b=np.cross(n,t); L=r.uniform(.06,.12); k0=len(v)
        for k in range(6):
            u=k/5; c=np.array([x,y,z])+n*(q+L*u)+t*(.5*L*u*u)
            for m in range(4): w=m*math.pi/2; v.append(c+(t*math.cos(w)+b*math.sin(w))*.0035*(1-.5*u))
        F+=[(k0+k*4+m,k0+k*4+(m+1)%4,k0+k*4+4+(m+1)%4,k0+k*4+4+m) for k in range(5) for m in range(4)]
    return gr(o,obj('h',v,F,Z['haar']))
def maracuja(Z,s=1):  # half fruit, opening towards +z
    r=np.random.default_rng(s); q=lambda p:np.linalg.norm(p*np.array([1,1,.95]),axis=-1)-.62-.012*vn(p*3+s)-.006*fbm(p*9,2,s)
    cut=lambda p:p[...,2]-.01*vn(p*4)
    skin=iso(lambda p:np.maximum(np.maximum(q(p),-(q(p)+.035)),cut(p)),(-.7,-.7,-.7),(.7,.7,.06),.0125,Z['schale'],smooth=2)
    pith=iso(lambda p:np.maximum(np.maximum(q(p)+.033,-(q(p)+.105+.02*vn(p*5+s))),cut(p)-.004),(-.66,-.66,-.66),(.66,.66,.06),.0125,Z['pith'],smooth=2)
    P=[]; 
    while len(P)<30:
        a=r.uniform(0,6.283); R=.46*math.sqrt(r.uniform()); c=np.array([math.cos(a)*R,math.sin(a)*R,-.05+.05*(1-R/.46)+r.uniform(-.02,.03)])
        if all(np.linalg.norm(c-x[0])>.105 for x in P) or r.random()<.004: P.append((c,a+r.uniform(-.7,.7)))
    def loc(p,c,a): d=p-c; return np.stack([d[...,0]*math.cos(a)+d[...,1]*math.sin(a),-d[...,0]*math.sin(a)+d[...,1]*math.cos(a),d[...,2]],-1)
    def pf(p):
        d=np.maximum(q(p)+.10,p[...,2]+.10)
        for c,a in P: d=smin(d,ell(loc(p,c,a),.105,.072,.075),.022)
        return d
    pulp=iso(pf,(-.6,-.6,-.6),(.6,.6,.1),.0125,Z['pulp'],smooth=2); os=[skin,pith,pulp]; v,f=ico(3)
    for c,a in P:
        w=v*np.array([.064,.042,.030]); w[:,1]*=1-.35*v[:,0]; o=obj('k',w,f,Z['kernchen']); o.location=c+np.array([0,0,.040]); o.rotation_euler=(r.uniform(-.3,.3),r.uniform(-.3,.3),a); os.append(o)
    return gr(*os)
def bohne(Z,s=1):
    def f(p):
        x,y,z=p[...,0],p[...,1],p[...,2]; d=np.where(z>0,ell(p,.42,.30,.13),ell(p,.42,.30,.24)); g=np.abs(y-.035*np.sin(x*8+s)); return np.maximum(d,-(np.sqrt((g/.030)**2+((z-.13)/.13)**2)-1)*.03)+.004*fbm(p*7+s,2)
    return gr(iso(f,(-.46,-.34,-.28),(.46,.34,.18),.0105,Z['bohne'],smooth=3))
def spritzer(Z,s=1):  # coffee thrown through the air
    r=np.random.default_rng(s); B=[]; n=46
    for i in range(n):
        t=i/(n-1); x=-1.25+2.5*t; z=.55*math.sin(t*3.0+.25)-.22; y=.12*math.sin(t*5+s); B.append((x,y,z,.045+.13*math.sin(math.pi*min(1,t*1.15))**1.5*(.8+.35*math.sin(t*17+s))+.05*math.exp(-((t-.08)/.05)**2)))
    for k in range(5):
        t=r.uniform(.25,.95); i=int(t*(n-1)); x,y,z,q=B[i]; L=r.uniform(.25,.5); a=r.uniform(.9,2.0)
        for m in range(9): u=m/8; B.append((x+math.cos(a)*L*u,y+.1*u*r.uniform(-1,1),z+math.sin(a)*L*u,q*.65*(1-u)**1.2+.018+.045*math.exp(-((u-1)/.1)**2)))
    for k in range(16): B.append((r.uniform(-1.4,1.5),r.uniform(-.3,.3),r.uniform(-.2,.95),r.uniform(.018,.07)))
    B=np.array(B)
    def f(p):
        d=np.full(p.shape[:-1],9.)
        for x,y,z,q in B: d=smin(d,np.linalg.norm(p-np.array([x,y,z]),axis=-1)-q,.07)
        return d
    return gr(iso(f,(-1.5,-.45,-.6),(1.65,.45,1.1),.018,Z['kaffee'],smooth=5))
def zimt(Z,s=1):
    v=[];f=[];col=[]; NU,NV=120,90; L=2.3
    for lay in(0,1):
        for i in range(NU+1):
            a=(i/NU*2-1); ang=abs(a)*4.6; R=.20-.020*ang; sg=1 if a>0 else -1
            for j in range(NV+1): v.append((sg*(.185-R*math.cos(ang)),R*math.sin(ang)*1.0+.02*0,(j/NV-.5)*L))
    v=np.array(v); c=np.tile(np.repeat(np.linspace(-1,1,NU+1),NV+1),2); out=np.repeat([0,1],(NU+1)*(NV+1)); n=np.zeros_like(v); ang=np.abs(c)*4.6; sg=np.sign(c+1e-9); n[:,0]=-sg*np.cos(ang); n[:,1]=np.sin(ang)
    st=fbm(np.c_[c*14,v[:,2]*1.6,out*3.],4,s); v=v+n*((out-.5)*.034+.008*st)[:,None]; v[:,0]+=.025*np.sin(v[:,2]*1.3+s); v[:,2]+=.03*vn(np.c_[c*9,out*0.,np.sign(v[:,2])*3+s])*(np.abs(v[:,2])>L*.49)
    M_=NV+1; T=(NU+1)*M_
    for i in range(NU):
        for j in range(NV): q=i*M_+j; f+=[(q,q+1,q+M_+1,q+M_),(T+q,T+q+M_,T+q+M_+1,T+q+1)]
        for j in(0,NV): q=i*M_+j; f.append((q,q+M_,T+q+M_,T+q))
    for i in(0,NU):
        for j in range(NV): q=i*M_+j; f.append((q,q+1,T+q+1,T+q))
    t=np.clip(.5+.6*st,0,1)[:,None]; return gr(obj('z',v,f,Z['zimt'],True,np.c_[np.array([.19,.070,.024])*(1-t)+np.array([.40,.175,.065])*t,np.full(len(v),.78)]))
def zeste(Z,s=1):  # orange peel curl, pored outside, pith inside
    NU,NV=260,34; v=[];col=[];f=[]; r=np.random.default_rng(s)
    for lay in(0,1):
        u=np.linspace(0,1,NU+1); w=np.linspace(-1,1,NV+1); U,W=np.meshgrid(u,w,indexing='ij'); a=U*2*np.pi*1.45; R=.34+.10*np.sin(U*4+s); hw=.17*np.sin(np.pi*np.clip(U*.94+.03,0,1))**.35*(1+.12*vn(np.stack([U*9,W*0+np.sign(W),W*0+s],-1)))
        n=np.stack([np.cos(a),np.sin(a),0*a],-1); P=np.stack([np.cos(a)*R,np.sin(a)*R,(U-.5)*1.15+W*hw],-1); pore,_=worley(np.stack([U*46,W*4.4,U*0],-1),s); th=.055*(1-np.abs(W)**4)
        P=P+n*((lay-.5)*th+(.010*np.clip(pore,0,.6) if lay else .008*fbm(P*14,3,s)))[...,None]; v.append(P.reshape(-1,3)); c=np.array([.80,.215,.006])*(1-.25*(1-np.clip(pore*1.6,0,1)))[...,None] if lay else np.array([.86,.66,.36])*np.ones_like(P); col.append(np.c_[c.reshape(-1,3),np.full(c.size//3,.33 if lay else .75)])
    M_=NV+1;T=(NU+1)*M_
    for i in range(NU):
        for j in range(NV): q=i*M_+j; f+=[(q,q+1,q+M_+1,q+M_),(T+q,T+q+M_,T+q+M_+1,T+q+1)]
        for j in(0,NV): q=i*M_+j; f.append((q,q+M_,T+q+M_,T+q))
    return gr(obj('o',np.concatenate(v),f,Z['orange'],True,np.concatenate(col)))
def vanille(Z,s=1):
    NU,NV=220,40; u=np.linspace(0,1,NU+1); a=np.linspace(0,2*np.pi,NV,endpoint=False); U,A=np.meshgrid(u,a,indexing='ij'); x=(U-.5)*3.0; cy=.16*np.sin(U*3.4+s); R=.068*np.clip(np.sin(np.pi*np.clip(U,.004,.996))**.28,0,1)*(1-.25*U); g=np.stack([x*.7,np.cos(A)*2.2,np.sin(A)*2.2],-1); rg=fbm(g+s,4,s); R=R*(1+.20*rg+.10*np.sin(A*7+3*vn(g)))
    P=np.stack([x,R*1.25*np.cos(A),cy+R*np.sin(A)],-1); f=[(i*NV+j,(i+1)*NV+j,(i+1)*NV+(j+1)%NV,i*NV+(j+1)%NV) for i in range(NU) for j in range(NV)]; t=np.clip(.5+.7*rg,0,1).reshape(-1,1); return gr(obj('v',P.reshape(-1,3),f,Z['vanille'],True,np.c_[np.array([.012,.006,.004])*(1-t)+np.array([.055,.022,.010])*t,.30+.2*t]))
def _hasel(p,k=1.): 
    z=p[...,2]; rr=np.linalg.norm(p,axis=-1); up=np.clip(z/np.maximum(rr,1e-6),0,1); return rr-.40*k*(1+.13*up**7)
def haselkern(Z,s=1):
    f=lambda p:_hasel(p)-.010*fbm(p*4+s,3,s); 
    def col(v):
        a=np.arctan2(v[:,1],v[:,0]); n=fbm(np.c_[np.cos(a)*5,np.sin(a)*5,v[:,2]*1.3]+s,4,s); t=sm(.15,.55,n+.35*fbm(v*3.5,3,s+4))[:,None]; g=np.clip(.5+.6*n,0,1)[:,None]; return np.c_[(np.array([.115,.036,.012])*(1-g)+np.array([.24,.085,.028])*g)*(1-t)+np.array([.70,.48,.26])*t,np.full(len(v),.55)]
    return gr(iso(f,(-.5,-.5,-.5),(.5,.5,.55),.011,Z['hasel'],col=col,smooth=2))
def haselschale(Z,s=1,offen=True):  # cracked shell; the nut still sits inside
    def cs(v):
        a=np.arctan2(v[:,1],v[:,0]); st=fbm(np.c_[np.cos(a)*7,np.sin(a)*7,v[:,2]*.8]+s,4,s); base=sm(-.24,-.33,v[:,2])[:,None]; t=np.clip(.5+.7*st,0,1)[:,None]; inn=(np.linalg.norm(v,axis=1)<.485)[:,None]; c=(np.array([.25,.095,.030])*(1-t)+np.array([.42,.19,.070])*t)*(1-base)+np.array([.56,.38,.21])*base; return np.c_[np.where(inn&offen,np.array([.36,.19,.095]),c),np.full(len(v),.36)+.35*base[:,0]]
    q=lambda p:_hasel(p,1.32)-.006*fbm(p*3+s,2,s); cut=lambda p:.82*p[...,1]+.35*p[...,2]-.05-.05*fbm(p*3.4+s,3,s)-.012*fbm(p*14,2,s)
    f=(lambda p:np.maximum(np.maximum(q(p),-(q(p)+.048)),-cut(p))) if offen else q
    o=iso(f,(-.62,-.62,-.62),(.62,.62,.72),.013,Z['nussschale'],col=cs,smooth=1); 
    if not offen: return gr(o)
    k=haselkern(Z,s+3); k.location=(0,-.03,-.06); k.rotation_euler=(.4,.2,s); return gr(o,k)
def halbnuss(Z,s=1):
    f=lambda p:np.maximum(_hasel(p)-.008*fbm(p*4+s,3,s),np.maximum(p[...,1]-.006*fbm(p*9,3,s),-ell(p-np.array([0,.0,.02]),.10,.05,.20)))
    def col(v): i=(v[:,1]>-.02)[:,None]; t=np.clip(.5+.7*fbm(v*np.array([6,6,2])+s,4,s),0,1)[:,None]; return np.c_[np.where(i,np.array([.78,.58,.34]),np.array([.13,.042,.014])*(1-t)+np.array([.24,.085,.028])*t),np.full(len(v),.55)]
    return gr(iso(f,(-.5,-.5,-.5),(.5,.06,.55),.011,Z['hasel'],col=col,smooth=1))
def pistkern(Z,s=1):
    f=lambda p:ell(p*np.array([1,1+.18*0,1]),.42,.235,.215)-.016*fbm(p*3+s,3,s)-.006*np.sin(np.arctan2(p[...,2],p[...,1])*9+3*vn(p*3))
    def col(v): n=fbm(v*np.array([3,7,7])+s,4,s); t=sm(-.15,.5,n)[:,None]; return np.c_[np.array([.33,.33,.085])*(1-t)+np.array([.20,.085,.075])*t,np.full(len(v),.55)]
    return gr(iso(f,(-.5,-.3,-.28),(.5,.3,.28),.010,Z['pkorn'],col=col,smooth=1))
def pistschale(Z,s=1):
    os=[]
    for sg in(-1,1):
        q=lambda p:ell(p,.56,.34,.33)-.005*fbm(p*4+s,2,s); f=lambda p:np.maximum(np.maximum(q(p),-(q(p)+.036)),-p[...,2]*sg+.004)
        def col(v): t=np.clip(.5+.5*fbm(v*np.array([2,8,8])+s,3,s),0,1)[:,None]; tip=sm(-.36,-.55,v[:,0])[:,None]; return np.c_[(np.array([.60,.44,.27])*(1-t)+np.array([.76,.62,.43])*t)*(1-tip)+np.array([.40,.24,.12])*tip,np.full(len(v),.42)]
        o=iso(f,(-.62,-.4,-.38),(.62,.4,.38),.0115,Z['pschale'],col=col,smooth=1); e=gr(o); o.location=(.56,0,0); e.location=(-.56,0,0); e.rotation_euler=(0,-.25*sg,0); os.append(e)
    k=pistkern(Z,s+2); k.location=(-.01,0,0); return gr(*os,k)
def mandeln(Z,M,s=1): v,f,c=gebrannt(s*7+2); return gr(obj('m',v,f,M['zucker'],True,c))
def frieren(Z,M,s=1):
    v,f=lump(7+s*3,5,.27); v*=(1-.22*np.abs(fbm(v*2.6,3,4+s))-.05*(worley(v*9)[0]))[:,None]; return gr(obj('f',v*np.array([.26,.19,.16]),f,M['rasp']))
def krokant(Z,M,s=1): v,f,c=korn(12+s*5,.30,.05,8); return gr(obj('k',v*np.array([.26,.18,.15]),f,M['zucker'],True,c))
def kristalle(Z,M,s=1): me=crystal(s+20); o=link(me,M['sugar'],None); o.scale=(.13,)*3; return gr(o)
def broesel(Z,M,s=1): v,f=lump(33+s,5,.20); w,i=worley(v*4.2,3); w2,_=worley(v*10,4); v=v*(1+.20*(i-.5)*sm(.6,.3,w)+.07*(1-w2))[:,None]; return gr(obj('b',v*.2,f,M['crumb']))
