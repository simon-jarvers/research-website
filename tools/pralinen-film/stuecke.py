from lib import *
def materials():
    M={}
    M['choc']=mat('choc',(.030,.0105,.0048),.40,.42,sss=.12,sssr=(1,.32,.1),sssc=.12,bump=[(3,.010,2),(60,.0009,4)],mottle=.05)
    M['cut']=mat('cut',vcol=True,rough=.46,spec=.35,sss=.35,sssr=(1,.45,.2),sssc=.05,bump=[(45,.003,5)])
    M['crumb']=mat('crumb',(.62,.29,.085),.8,.2,sss=.45,sssr=(1,.5,.2),sssc=.12,bump=[(7,.10,8)])
    M['crumbd']=mat('crumbd',(.40,.16,.045),.8,.2,sss=.35,sssr=(1,.5,.2),sssc=.12,bump=[(7,.10,8)])
    M['sugar']=mat('sugar',(.93,.50,.10),.12,.5,trans=.85,ior=1.54,bump=[(3,.05,3)])
    M['rasp']=mat('rasp',(.52,.018,.022),.6,.35,sss=.5,sssr=(1,.12,.1),sssc=.08,bump=[(9,.05,6)])
    M['nut']=mat('nut',(.72,.47,.22),.65,.3,sss=.4,sssr=(1,.6,.3),sssc=.05,bump=[(9,.03,6)])
    M['cocoa']=mat('cocoa',(.075,.020,.008),.95,.1)
    M['almond']=mat('almond',(.34,.125,.04),.75,.25,sss=.1,bump=[(20,.012,8)])
    M['pist']=mat('pist',vcol=True,rough=.5,spec=.35,sss=.5,sssr=(1,.8,.2),sssc=.06,bump=[(12,.012,6)])
    M['kern']=mat('kern',(.80,.64,.40),.6,.3,sss=.5,sssr=(1,.7,.4),sssc=.06,bump=[(14,.012,6)])
    M['pkern']=mat('pkern',(.60,.56,.07),.5,.35,sss=.5,sssr=(1,.8,.2),sssc=.06,bump=[(14,.010,6)])
    return M
def ganache(c,d,po=.55,rau=1.):
    c=np.array(c);d=np.array(d)
    def fn(p,s):
        h=.016*fbm(p*3.2,3,s)*rau+.008*fbm(p*14,4,s+1)*rau; w,i=worley(p*17+fbm(p*4,2,s)[...,None]*.4,s); pit=np.clip(1-w/(.10+.24*i),0,1)*(i>po); h=h-.030*pit; w2,i2=worley(p*42,s+3); h-=.008*np.clip(1-w2/.35,0,1)*(i2>.6)
        t=np.clip(.5+.45*fbm(p*4,4,s+2),0,1)[...,None]; col=c*(1-t*.45)+d*t*.45; w3,i3=worley(p*24,s+5); f=((w3<.24)&(i3>.72))[...,None]*.6; return h,(col*(1-f)+d*f)*(1-.45*pit[...,None])
    return fn
def marzipan(c,d):
    c=np.array(c);d=np.array(d)
    def fn(p,s):
        w,i=worley(p*20+fbm(p*9,3,s)[...,None]*.5,s); w2,i2=worley(p*46,s+1); h=.030*(1-w)*(.4+i)+.012*(1-w2)+.02*fbm(p*4,4,s+2)-.045*np.clip(fbm(p*9,3,s+3)-.6,0,1); t=np.clip(.45*i+.3*fbm(p*8,3,s+4)+.1,0,1)[...,None]; return h,(c*(1-t)+d*t)*(.72+.42*np.clip(1-w,0,1))[...,None]
    return fn
FILL={'himbeer':(ganache((.46,.012,.035),(.20,.004,.012)),True),'maracuja':(ganache((.80,.34,.035),(.55,.17,.01)),True),'kaffee':(ganache((.24,.105,.04),(.07,.024,.009)),True),'lebkuchen':(ganache((.22,.085,.028),(.08,.026,.009),.35,1.5),True),'nougat':(ganache((.26,.115,.048),(.42,.235,.10)),True),'mandel':(marzipan((.80,.60,.33),(.55,.33,.13)),False),'pistazie':(marzipan((.44,.47,.09),(.20,.27,.03)),False)}
KIND={'mandel':'raute','pistazie':'quader'}; SEED=dict(himbeer=1,maracuja=2,kaffee=3,lebkuchen=4,nougat=5,mandel=6,pistazie=7)
def crystal(s):
    r=np.random.default_rng(s); n=6; a=np.linspace(0,2*np.pi,n,endpoint=False)+r.uniform(-.2,.2,n); v=[]; L=r.uniform(.75,1.2)
    for z,k in((-L,.62),(-L*.72,1),(L*.72,1),(L,.6)): v+=np.c_[np.cos(a)*k*.75,np.sin(a)*k*.6,np.full(n,z)+r.uniform(-.06,.06,n)].tolist()
    f=[tuple(range(n))[::-1],tuple(range(3*n,4*n))]+[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(3) for i in range(n)]; o=obj('kr',v,f,None,False); b=o.modifiers.new('b','BEVEL'); b.width=.05; b.segments=2; me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return me
def piece(name,M,cut=False):
    sd=SEED[name]; kind=KIND.get(name,'kugel'); me=body(kind,sd); bv=BVHTree.FromPolygons([v.co[:] for v in me.vertices],[p.vertices[:] for p in me.polygons]); root=empty(name); H=empty(); V=empty(); H.parent=V.parent=root; random.seed(sd); r=np.random.default_rng(sd)
    if cut:
        fn,rund=FILL[name]; spec={'fn':fn,'rund':rund}
        for s,P in((-1,H),(1,V)):
            link(half(me,s),M['choc'],P); f=face(me,s,spec,M['cut'],sd+(s>0)*20,.085 if rund else .07); f.parent=P
    else: link(me,M['choc'],H)
    def split(pts,meshes,size=None,sink=.3):
        for s,P in((-1,H),(1,V)):
            sel=[q for q in pts if (not cut and s<0) or (cut and (q[0][1]>=0)==(s<0))]
            if cut: sel=[((q[0][0],(max(abs(q[0][1]),q[1]*1.0))*(1 if s<0 else -1),q[0][2]),q[1]) for q in sel]
            scatter(P,sel,meshes,1,sink,bv)
    def dome(n,spread,f): 
        o=[]
        for _ in range(n): a=r.uniform(0,2*np.pi); t=spread*r.uniform()**f; o.append((math.cos(a)*math.sin(t),math.sin(a)*math.sin(t),math.cos(t)))
        return o
    def single(v,f,mt,loc,rot=(0,0,0),col=None,kern=None):
        o=obj('top',v,f,mt,True,col); o.location=loc; o.rotation_euler=rot
        if not cut: o.parent=H; return
        bpy.context.view_layer.update(); m=o.data.copy(); m.materials.clear(); m.transform(o.matrix_world); bpy.data.objects.remove(o)
        for s,P in((-1,H),(1,V)):
            bm=bmesh.new(); bm.from_mesh(m); g=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(0,-1 if s<0 else 1,0),clear_outer=True); e=[x for x in g['geom_cut'] if isinstance(x,bmesh.types.BMEdge)]; old=set(bm.faces); bmesh.ops.triangle_fill(bm,use_beauty=True,use_dissolve=False,edges=e)
            for x in bm.faces: x.smooth=x in old; x.material_index=0 if x in old else 1
            bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,top-.015),plane_no=(0,0,-1),clear_outer=True); n=bpy.data.meshes.new('t'); bm.to_mesh(n); bm.free(); n.materials.append(mt); n.materials.append(kern or mt); link(n,None,P)
    top=(bv.ray_cast(Vector((0,.05,4)),Vector((0,0,-1)))[0] or Vector((0,0,1))).z
    if name=='lebkuchen':
        cr=[]
        for i in range(10): v,f=lump(i*3+1,5,.42,2.2); cr.append(me_of(obj('c',v,f,M['crumb'] if i%3 else M['crumbd'])))
        split([(d,.012+.045*r.uniform()**2.5) for d in dome(230,1.35,.8)],cr,sink=.45); split([(d,r.uniform(.05,.10)) for d in dome(26,.62,.7)],cr,sink=.5); split([(d,r.uniform(.09,.15)) for d in dome(8,.26,.8)],cr,sink=.8)
        split([(d,r.uniform(.08,.12)) for d in dome(4,.12,.8)],cr,sink=2.2)
    if name=='maracuja':
        ks=[crystal(i) for i in range(8)]
        for k in ks: k.materials.append(M['sugar'])
        pts=[]
        while len(pts)<11:
            d=dome(1,.42,.6)[0]
            if all(math.dist(d,q[0])>.14 for q in pts): pts.append((d,r.uniform(.055,.08)))
        split(pts,ks,sink=.6)
    if name=='kaffee':
        gr=[]
        for i in range(4): v,f=lump(i+40,2,.3); gr.append(me_of(obj('c',v,f,M['cocoa'])))
        split([(d,r.uniform(.006,.017)) for d in dome(5200,1.75,.62)],gr,sink=.3)
    if name=='himbeer': v,f=lump(7,6,.33,2.6); single(v*np.array([.21,.17,.15]),f,M['rasp'],(.02,0,top+.05),(.2,0,.4),kern=M['rasp'])
    if name=='nougat': v,f=lump(12,6,.30); single(v*np.array([.21,.15,.13]),f,M['nut'],(0,0,top+.05),(0,.15,.3),kern=M['kern'])
    if name=='mandel':
        v,f=ico(6); t=1-.22*v[:,0]; a=np.arctan2(v[:,1],v[:,2]); rid=1+.018*np.sin(a*15+2*vn(v*2))+.02*fbm(v*4,4); single(v*np.c_[np.full(len(v),.58),.37*t,.25*t]*rid[:,None],f,M['almond'],(0,0,top+.10),(0,0,.12),kern=M['kern'])
    if name=='pistazie':
        v,f=ico(6); w=v*np.array([.44,.27,.24])*(1+.03*fbm(v*2.5,3))[:,None]; flat=w[:,2]>.03; w[flat,2]=.03+(w[flat,2]-.03)*.12+.02*vn(v[flat]*3); skin=sm(.05,-.03,w[:,2])[:,None]*np.clip(.55+.7*fbm(v*5,4),0,1)[:,None]; col=np.array([.62,.50,.035])*(1-skin)+np.array([.17,.13,.05])*skin; single(w,f,M['pist'],(0,0,top+.10),(.12,-.1,.9),col,kern=M['pkern'])
    return root,H,V
