from stuecke import *
W,D,SH,NK,TP=2.45,1.85,3.3,5.6,10.0
NAMES=['nougat','lebkuchen','kaffee','maracuja','himbeer','pistazie']  # one marzipan per bag
def pack(seed=5):
    r=np.random.default_rng(seed); order=[5,0,3,4,1,2]; rad=np.array([1.03]*5+[1.08]); X=np.zeros((6,3)); st=[(1.2,-.75,.7),(-1.3,-.7,1),(.2,.8,1.1),(-1.3,.6,2.6),(-.1,-.75,2.7),(1.4,.3,2.7)]
    for k,i in enumerate(order): X[i]=st[k]
    for it in range(2600):
        X[:,2]-=.010
        for _ in range(3):
            for i in range(6):
                for j in range(i):
                    d=X[i]-X[j]; l=np.linalg.norm(d)+1e-6; m=rad[i]+rad[j]-l
                    if m>0: d*=m/l/2; X[i]+=d; X[j]-=d
            q=np.array([1.06]*5+[1.12]); X[:,0]=np.clip(X[:,0],-W+q,W-q); X[:,1]=np.clip(X[:,1],-D+q,D-q); X[:,2]=np.maximum(X[:,2],np.array([1.]*5+[.62]))
    return X
HZ=1.  # >1 makes the bag taller above the first layer, for seven instead of six
hoch=lambda z:np.where(np.asarray(z)<1.9,z,1.9+(np.asarray(z)-1.9)*HZ)
def bag(trees,seed=3,auf=0.):  # auf: 0 gathered at the neck, 1 standing open (same vertices, so the two can be blended)
    r=np.random.default_rng(seed); K=30; a=np.linspace(0,2*np.pi,K,endpoint=False)+.1; c,s=np.cos(a),np.sin(a); se=lambda e:(np.sign(c)*abs(c)**(2/e),np.sign(s)*abs(s)**(2/e)); rows=[]
    def ring(z,w,d,e,jr=0,jz=0,pl=0,dz=0,o=None):
        if o: w,d,e,pl=w+(o[0]-w)*auf,d+(o[1]-d)*auf,e+(o[2]-e)*auf,pl*(1-.75*auf)
        x,y=se(e); k=1+jr*r.uniform(-1,1,K)+pl*np.where(np.arange(K)%2,1,-1)*r.uniform(.4,1,K); rows.append(np.c_[x*w*k,y*d*k,np.full(K,float(hoch(z)))+jz*r.uniform(-1,1,K)+dz])
    ring(.0,.02,.02,2); ring(.015,W*.6,D*.6,5,.02); ring(.03,W*1.0,D*1.0,9,.012); ring(.95,W*1.02,D*1.03,7,.045,.3); ring(1.9,W*1.0,D*1.03,6,.06,.42); ring(3.0,W*1.02,D*1.02,6,.06,.45); ring(SH,W*.97,D*.97,5,.06,.4); ring(4.3,W*.58,D*.64,3,.12,.28,.07,o=(W*.98,D*1.0,5)); ring(5.1,.66,.60,2.2,.10,.08,.12,o=(W*1.0,D*1.02,4.5))
    ring(NK-.12,.24,.20,2,.05,0,.22,o=(W*1.02,D*1.0,4.5)); ring(NK+.16,.24,.20,2,.05,0,.22,o=(W*1.03,D*1.02,4.5)); ring(6.35,.80,.50,2.2,.08,.1,.16,o=(W*1.04,D*1.0,4)); ring(7.6,1.72,.72,2.4,.06,.2,.17,o=(W*1.07,D*1.04,4)); ring(TP,2.75,.98,2.6,.03,0,.10,.22*np.cos(a*1.)+.35*c*.6,o=(W*1.12,D*1.12,4))
    V=np.concatenate(rows); F=[]
    for j in range(len(rows)-1):
        for i in range(K):
            p,q=j*K+i,j*K+(i+1)%K; t,u=p+K,q+K; F+= [(p,q,u),(p,u,t)] if r.random()<.5 else [(p,q,t),(q,u,t)]
    bm=bmesh.new(); vs=[bm.verts.new(v) for v in V]; [bm.faces.new([vs[i] for i in f]) for f in F]
    for _ in range(4): bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=1,use_grid_fill=True)
    for _ in range(2): bmesh.ops.smooth_vert(bm,verts=bm.verts[:],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    P=np.array([v.co[:] for v in bm.verts]); z=P[:,2]; n1=fbm(P*np.array([1.1,1.1,.6]),3,2); hz=sm(.05,.4,z)*sm(float(hoch(TP)),float(hoch(TP))-1,z); rad=np.c_[P[:,0]/W,P[:,1]/D,np.zeros(len(P))]; rad/=np.linalg.norm(rad,axis=1)[:,None]+1e-6
    P+=rad*(.055*n1*hz*np.clip(np.hypot(P[:,0],P[:,1]),0,1))[:,None]
    # small crumple around neck and where film touches chocolate
    P+=rad*(.03*(1-auf)*(1-worley(P*2.4,4)[0])*np.exp(-((z-hoch(NK))/1.3)**2))[:,None]
    for v,p in zip(bm.verts,P): v.co=p
    for it in range(3): # keep film outside the chocolate
        for v in bm.verts:
            if v.co.z<hoch(SH)+1.4 and v.co.z>.04:
                for T,C in trees:
                    d=v.co-C
                    if d.length>1.75: continue
                    h=T.ray_cast(C+d.normalized()*4,-d.normalized())
                    if h[0] and (h[0]-C).length+.03>d.length: v.co=C+d.normalized()*((h[0]-C).length+.03)
        bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if .06<v.co.z<hoch(SH)+1.5],factor=.35 if it<2 else 0,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    m=bpy.data.meshes.new('bag'); bm.to_mesh(m); bm.free(); m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool)); m.materials.append(film_mat()); o=bpy.data.objects.new('bag',m); bpy.context.scene.collection.objects.link(o); return o
def clip(stufen=None):
    """Gold clip as bought: one stiff strip with wired edges, creased into middle plate, two shoulders, two tips.
    Only the creases bend, plates stay flat and keep their length. a=0 squeezed round the neck, a=1 the angular C it is out of the bag.
    stufen: list of a values that become blend shapes (tips unfold first, then the shoulders)."""
    g=mat('gold',(.70,.40,.105),.20,.5,metal=1,bump=[(4,.012,3),(70,.0012,2)]); hh=.25; MI,SC,SP,R=.58,.37,.35,.045
    L=np.unique(np.concatenate([np.linspace(-1,1,45)*(MI/2+SC+SP)]+[x+np.linspace(-R,R,9) for x in(-MI/2-SC,-MI/2,MI/2,MI/2+SC)])); L=L[np.r_[True,np.diff(L)>1e-5]]; n=len(L); st=lambda x:np.clip((x+R)/(2*R),0,1)
    def form(a):
        sp,sc=sm(0,.62,a),sm(.22,1.,a)+.35*max(0,a-1); w=lambda zu,auf,t:math.radians(zu+(auf-zu)*t)
        th=w(91,55,sc)*st(L-MI/2)+w(120,50,sp)*st(L-MI/2-SC)-w(89,55,sc)*st(-L-MI/2)-w(93,50,sp)*st(-L-MI/2-SC)
        dx,dy=np.cos(th),-np.sin(th); dl=np.diff(L); x=np.r_[0,np.cumsum((dx[1:]+dx[:-1])/2*dl)]; y=np.r_[0,np.cumsum((dy[1:]+dy[:-1])/2*dl)]; m=np.argmin(abs(L)); x-=x[m]; y-=y[m]-.21
        nx,ny=-dy,dx; k=np.arange(9)/4-1; V=[]
        V.append(np.stack([x[:,None]+nx[:,None]*.022*k**2,y[:,None]+ny[:,None]*.022*k**2,np.broadcast_to(k*hh,(n,9))],-1).reshape(-1,3))
        W=np.arange(8)*math.pi/4
        for h in(-1,1): V.append(np.stack([x[:,None]+nx[:,None]*(.022+.021*np.cos(W)),y[:,None]+ny[:,None]*(.022+.021*np.cos(W)),np.broadcast_to(h*hh+.021*np.sin(W),(n,8))],-1).reshape(-1,3))
        return V
    e=empty('clip'); V0=form(0); F0=[(i*9+k,i*9+9+k,i*9+10+k,i*9+k+1) for i in range(n-1) for k in range(8)]; F1=[(i*8+k,i*8+(k+1)%8,(i+1)*8+(k+1)%8,(i+1)*8+k) for i in range(n-1) for k in range(8)]+[tuple(range(8)),tuple(range(n*8-8,n*8))]; e['formen']=[]; teile=[]
    for q,(v,f) in enumerate(zip(V0,(F0,F1,F1))):
        o=obj('band' if q==0 else 'draht',[tuple(p) for p in v],f,g); o.parent=e; teile.append(o)
        if q==0: m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.012
        if stufen:
            o.shape_key_add(name='zu')
            for a in stufen: o.shape_key_add(name=f'{a:.3f}').data.foreach_set('co',form(a)[q].ravel())
    e.location=(0,0,float(hoch(NK))+.02); e.rotation_euler=(.04,-.05,-.75)
    return (e,teile) if stufen else e
def fenster(c=(1,.985,.95),p=1.0): # cold window with a cross bar, left and slightly behind, as on the sill
    for dx in(-1.25,1.25):
        for z in(4.6,8.3): area((-8.2+dx*.75,2.2+dx*1.3+-1,z),(0,0,2.6),2.6,420*p,c,3.2)
if __name__=='__main__':
    import sys
    s=reset(); M=materials(); g=backdrop(lin('#a9cdf2')); g.is_shadow_catcher=True; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'; world((.55,.6,.7),.35); X=pack(); r=np.random.default_rng(8); trees=[]
    rot=[(.85,.3,.3),(.8,-.2,.1),(.5,.3,0),(.8,.35,-.1),(.95,-.1,.1),(0,0,.35)]
    for i,n in enumerate(NAMES):
        p,H,_=piece(n,M); p.location=X[i]; p.rotation_euler=rot[i]; bpy.context.view_layer.update(); me=H.children[0]; T=BVHTree.FromPolygons([me.matrix_world@v.co for v in me.data.vertices],[q.vertices[:] for q in me.data.polygons]); trees.append((T,Vector(X[i])))
    bag(trees); clip(); fenster(p=1.7); area((9,-6,13),(0,0,3),11,1700,(.95,.98,1))
    print(np.round(X,2).tolist()); s.view_settings.exposure=.35
    camera((1.2,-26,10.5),(.1,0,4.6),71,5.6,27)
    if len(sys.argv)>4: camera((.6,-9,8.2),(0,-.1,NK+.05),110,11,9.3)
    render(sys.argv[1],int(sys.argv[3]),int(sys.argv[3])*4//3,int(sys.argv[2]))
