from stuecke import *
W,D,SH,NK,TP=2.4,1.95,3.95,6.3,10.9
NAMES=['nougat','lebkuchen','kaffee','maracuja','himbeer','mandel','pistazie']
def pack(seed=5):
    r=np.random.default_rng(seed); order=[5,6,3,4,0,2,1]; rad=np.array([1.02]*5+[1.0,1.08]); X=np.zeros((7,3))
    for k,i in enumerate(order): X[i]=[(1 if k%2 else -1)*r.uniform(.7,1.3),(k%3-1)*.7,1+k*1.0]
    fl=lambda i,j:.6 if 5 in(i,j) else 1
    for it in range(2600):
        X[:,2]-=.010
        for _ in range(3):
            for i in range(7):
                for j in range(i):
                    d=X[i]-X[j]; s=fl(i,j); d[2]/=s; l=np.linalg.norm(d)+1e-6; m=rad[i]+rad[j]-l
                    if m>0: d*=m/l/2; d[2]*=s; X[i]+=d; X[j]-=d
            rx=np.array([1.05]*5+[1.42,1.15]); ry=np.array([1.05]*5+[.95,1.15]); fz=np.array([.98]*5+[.38,.62]); X[:,0]=np.clip(X[:,0],-W+rx,W-rx); X[:,1]=np.clip(X[:,1],-D+ry,D-ry); X[:,2]=np.maximum(X[:,2],fz)
    return X
def bag(trees,seed=3):
    r=np.random.default_rng(seed); K=30; a=np.linspace(0,2*np.pi,K,endpoint=False)+.1; c,s=np.cos(a),np.sin(a); se=lambda e:(np.sign(c)*abs(c)**(2/e),np.sign(s)*abs(s)**(2/e)); rows=[]
    def ring(z,w,d,e,jr=0,jz=0,pl=0,dz=0): x,y=se(e); k=1+jr*r.uniform(-1,1,K)+pl*np.where(np.arange(K)%2,1,-1)*r.uniform(.4,1,K); rows.append(np.c_[x*w*k,y*d*k,np.full(K,z)+jz*r.uniform(-1,1,K)+dz])
    ring(.0,.02,.02,2); ring(.015,W*.6,D*.6,5,.02); ring(.03,W*1.0,D*1.0,9,.012); ring(.95,W*1.02,D*1.03,7,.045,.3); ring(1.9,W*1.0,D*1.03,6,.06,.42); ring(3.0,W*1.02,D*1.02,6,.06,.45); ring(SH,W*.97,D*.97,5,.06,.4); ring(5.0,W*.60,D*.64,3,.12,.28,.07); ring(5.85,.66,.60,2.2,.10,.08,.12)
    ring(NK-.12,.24,.20,2,.05,0,.22); ring(NK+.16,.24,.20,2,.05,0,.22); ring(7.05,.80,.50,2.2,.08,.1,.16); ring(8.4,1.72,.72,2.4,.06,.2,.17); ring(TP,2.75,.98,2.6,.03,0,.10,.22*np.cos(a*1.)+.35*c*.6)
    V=np.concatenate(rows); F=[]
    for j in range(len(rows)-1):
        for i in range(K):
            p,q=j*K+i,j*K+(i+1)%K; t,u=p+K,q+K; F+= [(p,q,u),(p,u,t)] if r.random()<.5 else [(p,q,t),(q,u,t)]
    bm=bmesh.new(); vs=[bm.verts.new(v) for v in V]; [bm.faces.new([vs[i] for i in f]) for f in F]
    for _ in range(4): bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=1,use_grid_fill=True)
    for _ in range(2): bmesh.ops.smooth_vert(bm,verts=bm.verts[:],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    P=np.array([v.co[:] for v in bm.verts]); z=P[:,2]; n1=fbm(P*np.array([1.1,1.1,.6]),3,2); hz=sm(.05,.4,z)*sm(TP,TP-1,z); rad=np.c_[P[:,0]/W,P[:,1]/D,np.zeros(len(P))]; rad/=np.linalg.norm(rad,axis=1)[:,None]+1e-6
    P+=rad*(.055*n1*hz*np.clip(np.hypot(P[:,0],P[:,1]),0,1))[:,None]
    # small crumple around neck and where film touches chocolate
    P+=rad*(.03*(1-worley(P*2.4,4)[0])*np.exp(-((z-NK)/1.3)**2))[:,None]
    for v,p in zip(bm.verts,P): v.co=p
    for it in range(3): # keep film outside the chocolate
        for v in bm.verts:
            if v.co.z<SH+1.4 and v.co.z>.04:
                for T,C in trees:
                    d=v.co-C
                    if d.length>1.75: continue
                    h=T.ray_cast(C+d.normalized()*4,-d.normalized())
                    if h[0] and (h[0]-C).length+.03>d.length: v.co=C+d.normalized()*((h[0]-C).length+.03)
        bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if .06<v.co.z<SH+1.5],factor=.35 if it<2 else 0,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    m=bpy.data.meshes.new('bag'); bm.to_mesh(m); bm.free(); m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool)); m.materials.append(film_mat()); o=bpy.data.objects.new('bag',m); bpy.context.scene.collection.objects.link(o); return o
def clip():
    g=mat('gold',(.80,.50,.14),.24,.5,metal=1,bump=[(5,.02,3)]); e=empty('clip')
    for s,rz in((-1,.5),(1,-.42)): # two flattened wings of the twisted tie
        n=14;v=[];f=[]
        for i in range(n+1):
            t=i/n; x=s*(.02+t*.52); y=-.30-.10*math.sin(t*2.6)
            for k in range(7): h=(k/6-.5); v.append((x+h*.10*s,y-.035*(abs(h)*2)**6,h*(.52-.05*t)))
        for i in range(n):
            for k in range(6): q=i*7+k; f.append((q,q+7,q+8,q+1))
        o=obj('w',v,f,g); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.025; o.parent=e; o.rotation_euler=(0,.12*s,0)
    a=np.linspace(0,2*np.pi,40,endpoint=False); v=np.concatenate([np.c_[np.cos(a)*.30,np.sin(a)*.27,np.full(40,z)] for z in(-.24,.24)]); f=[(i,(i+1)%40,(i+1)%40+40,i+40) for i in range(40)]; o=obj('r',v,f,g); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.025; o.parent=e; e.location=(0,0,NK+.02); e.rotation_euler=(0,0,.25); return e
def fenster(c=(1,.985,.95),p=1.0): # cold window with a cross bar, left and slightly behind, as on the sill
    for dx in(-1.25,1.25):
        for z in(4.6,8.3): area((-8.2+dx*.75,2.2+dx*1.3+-1,z),(0,0,2.6),2.6,420*p,c,3.2)
if __name__=='__main__':
    import sys
    s=reset(); M=materials(); g=backdrop(lin('#a9cdf2')); g.is_shadow_catcher=True; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'; world((.55,.6,.7),.35); X=pack(); r=np.random.default_rng(8); trees=[]
    rot=[(.85,.3,.3),(.8,-.2,.1),(.5,.3,0),(.8,.35,-.1),(.95,-.1,.1),(0,.03,.12),(.1,0,.35)]
    for i,n in enumerate(NAMES):
        p,H,_=piece(n,M); p.location=X[i]; p.rotation_euler=rot[i]; bpy.context.view_layer.update(); me=H.children[0]; T=BVHTree.FromPolygons([me.matrix_world@v.co for v in me.data.vertices],[q.vertices[:] for q in me.data.polygons]); trees.append((T,Vector(X[i])))
    bag(trees); clip(); fenster(p=1.9); area((8,-4,7),(0,0,3),5,650,(.92,.96,1)); area((-2,-13,9),(0,0,3),7,700)
    print(np.round(X,2).tolist()); s.view_settings.exposure=.35
    camera((1.2,-26,10.5),(.1,0,5.0),66,5.6,27)
    render(sys.argv[1],1080,1440,int(sys.argv[2]))
