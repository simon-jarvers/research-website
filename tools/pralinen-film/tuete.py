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
def bag(trees,seed=3):
    r=np.random.default_rng(seed); K=30; a=np.linspace(0,2*np.pi,K,endpoint=False)+.1; c,s=np.cos(a),np.sin(a); se=lambda e:(np.sign(c)*abs(c)**(2/e),np.sign(s)*abs(s)**(2/e)); rows=[]
    def ring(z,w,d,e,jr=0,jz=0,pl=0,dz=0): x,y=se(e); k=1+jr*r.uniform(-1,1,K)+pl*np.where(np.arange(K)%2,1,-1)*r.uniform(.4,1,K); rows.append(np.c_[x*w*k,y*d*k,np.full(K,z)+jz*r.uniform(-1,1,K)+dz])
    ring(.0,.02,.02,2); ring(.015,W*.6,D*.6,5,.02); ring(.03,W*1.0,D*1.0,9,.012); ring(.95,W*1.02,D*1.03,7,.045,.3); ring(1.9,W*1.0,D*1.03,6,.06,.42); ring(3.0,W*1.02,D*1.02,6,.06,.45); ring(SH,W*.97,D*.97,5,.06,.4); ring(4.3,W*.58,D*.64,3,.12,.28,.07); ring(5.1,.66,.60,2.2,.10,.08,.12)
    ring(NK-.12,.24,.20,2,.05,0,.22); ring(NK+.16,.24,.20,2,.05,0,.22); ring(6.35,.80,.50,2.2,.08,.1,.16); ring(7.6,1.72,.72,2.4,.06,.2,.17); ring(TP,2.75,.98,2.6,.03,0,.10,.22*np.cos(a*1.)+.35*c*.6)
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
def clip(): # gold band squeezed round the neck, beaded wire edges, both ends meeting in front
    g=mat('gold',(.70,.40,.105),.20,.5,metal=1,bump=[(4,.012,3),(70,.0012,2)]); e=empty('clip'); hh=.25
    cr=lambda P,n:np.array([(lambda t,i:.5*((2*P[i])+(-P[i-1]+P[i+1])*t+(2*P[i-1]-5*P[i]+4*P[i+1]-P[min(i+2,len(P)-1)])*t*t+(-P[i-1]+3*P[i]-3*P[i+1]+P[min(i+2,len(P)-1)])*t**3))((k/n)*(len(P)-3)%1 if k<n else 1.,1+min(int((k/n)*(len(P)-3)),len(P)-4)) for k in range(n+1)])
    #            x, y (minus = towards viewer), lift, shear
    # squeezed shut: both halves hug the neck, the ends lie flat against each other in front
    links=np.array([(.08,.27,0),(.0,.27,0),(-.20,.24,.0),(-.33,.08,.01),(-.355,-.08,.02),(-.29,-.20,.02),(-.15,-.29,.0),(.02,-.365,-.02),(.11,-.385,-.035),(.20,-.39,-.04)],float)
    rechts=np.array([(-.08,.27,0),(.0,.272,0),(.20,.24,0),(.33,.09,0),(.375,-.08,-.01),(.36,-.20,-.015),(.27,-.245,-.01),(.13,-.262,.0),(.0,-.262,.01),(-.08,-.25,.01),(-.16,-.24,.01)],float)
    for P in(links,rechts):
        n=70; c=cr(P,n); K=12; v=[];f=[]; d=np.gradient(c[:,:2],axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; nn=np.c_[-d[:,1],d[:,0]]
        for i in range(n+1):
            for k in range(K+1): h=2*k/K-1; bow=.030*h*h; v.append((c[i,0]+nn[i,0]*bow,c[i,1]+nn[i,1]*bow,c[i,2]+h*hh))
        for i in range(n):
            for k in range(K): q=i*(K+1)+k; f.append((q,q+K+1,q+K+2,q+1))
        o=obj('band',v,f,g); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.014; o.parent=e
        for h in(-1,1): # the wire showing through as a rolled bead
            tv=[];tf=[]
            for i in range(n+1):
                for k in range(8): w=k*math.pi/4; tv.append((c[i,0]+nn[i,0]*(.030+.024*math.cos(w)),c[i,1]+nn[i,1]*(.030+.024*math.cos(w)),c[i,2]+h*hh+.024*math.sin(w)))
            tf=[(i*8+k,i*8+(k+1)%8,(i+1)*8+(k+1)%8,(i+1)*8+k) for i in range(n) for k in range(8)]+[tuple(range(8)),tuple(range(n*8,n*8+8))]; obj('draht',tv,tf,g).parent=e
    e.location=(0,0,NK+.02); e.rotation_euler=(.04,-.05,.12); return e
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
