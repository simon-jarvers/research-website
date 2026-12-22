from lib import *
def materials():
    M={}
    M['choc']=mat('choc',(.028,.0100,.0052),.38,.46,coat=.20,sss=.10,sssr=(1,.32,.1),sssc=.12,bump=[(3,.010,2),(60,.0009,4)],mottle=.05)
    M['cut']=mat('cut',vcol=True,spec=.4,sss=.35,sssr=(1,.45,.2),sssc=.05,bump=[(45,.0022,5)])
    next(x for x in M['choc'].node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Coat Roughness'].default_value=.27
    M['marz']=mat('marz',vcol=True,spec=.12,sss=.40,sssr=(1,.75,.45),sssc=.05,bump=[(16,.022,8),(48,.009,5),(130,.003,3)])
    M['bruch']=mat('bruch',vcol=True,spec=.3,sss=.05,bump=[(18,.010,6),(70,.002,3)])
    M['nass']=mat('nass',vcol=True,spec=.55,sss=.55,sssr=(1,.35,.12),sssc=.10,coat=.15,bump=[(4.5,.060,3),(13,.012,4)])
    M['zucker']=mat('zucker',vcol=True,spec=.5,sss=.5,sssr=(1,.55,.22),sssc=.06,coat=.25,bump=[(26,.006,6)])
    M['crumb']=mat('crumb',(.43,.215,.070),.85,.2,sss=.15,sssr=(1,.5,.2),sssc=.08,bump=[(14,.016,8)])
    M['crumbd']=mat('crumbd',(.33,.15,.045),.85,.2,sss=.12,sssr=(1,.5,.2),sssc=.08,bump=[(14,.016,8)])
    M['sugar']=mat('sugar',(.74,.30,.022),.20,.8,sss=.10,sssr=(1,.4,.05),sssc=.05,metal=.78,coat=.8,bump=[(7,.050,2),(34,.010,3)])  # amber with a gold film: dark flanks, single facets that flash
    M['rasp']=mat('rasp',(.32,.009,.024),.62,.3,sss=.25,sssr=(1,.12,.1),sssc=.05,sheen=.15,bump=[(16,.010,6)])
    M['krok']=mat('krok',vcol=True,spec=.5,sss=.35,sssr=(1,.6,.3),sssc=.05,coat=.18,bump=[(30,.006,5)])
    M['cocoa']=mat('cocoa',(.125,.038,.0145),.95,.08)
    M['almond']=mat('almond',(.34,.125,.04),.75,.25,sss=.1,bump=[(20,.012,8)])
    M['pist']=mat('pist',vcol=True,rough=.5,spec=.35,sss=.5,sssr=(1,.8,.2),sssc=.06,bump=[(12,.012,6)])
    M['krumk']=mat('krumk',(.27,.105,.031),.85,.2,sss=.12,sssr=(1,.5,.2),sssc=.06,bump=[(9,.05,8)])
    M['krokk']=mat('krokk',(.42,.19,.05),.35,.5,sss=.4,sssr=(1,.5,.2),sssc=.06,bump=[(9,.03,6)])
    M['kern']=mat('kern',(.62,.43,.22),.6,.3,sss=.2,sssr=(1,.7,.4),sssc=.06,bump=[(12,.022,8)])
    M['pkern']=mat('pkern',(.50,.42,.09),.5,.35,sss=.5,sssr=(1,.8,.2),sssc=.06,bump=[(14,.010,6)])
    return M
def ganache(c,d,po=.55,rau=1.):
    c=np.array(c);d=np.array(d)
    def fn(p,s):
        h=.016*fbm(p*3.2,3,s)*rau+.008*fbm(p*14,4,s+1)*rau; w,i=worley(p*17+fbm(p*4,2,s)[...,None]*.4,s); pit=np.clip(1-w/(.10+.24*i),0,1)*(i>po); h=h-.030*pit; w2,i2=worley(p*42,s+3); h-=.008*np.clip(1-w2/.35,0,1)*(i2>.6)
        t=np.clip(.5+.45*fbm(p*4,4,s+2),0,1)[...,None]; col=c*(1-t*.45)+d*t*.45; w3,i3=worley(p*24,s+5); f=((w3<.24)&(i3>.72))[...,None]*.6; return h,(col*(1-f)+d*f)*(1-.45*pit[...,None])
    return fn
def marzipan(c,d):  # fine almond paste, torn: soft lumps, a fine grain, small tears
    c=np.array(c);d=np.array(d)
    def fn(p,s):
        w,i=worley(p*11+fbm(p*7,2,s)[...,None]*.6,s); h=.050*fbm(p*3.0,5,s,.62)+.024*(1-w)*(.3+i)+.014*fbm(p*20,2,s+1)-.07*np.clip(fbm(p*6,3,s+3)-.55,0,1); t=np.clip(.35+.35*fbm(p*5,4,s+4)+.25*(i-.5),0,1)[...,None]; w2,i2=worley(p*34,s+6); k=((w2<.30)&(i2>.70))[...,None]*.55; w3,i3=worley(p*26,s+9); hl=(sm(.42,.25,w3)*(i3>.60))[...,None]*.45; c_=c*1.18+.05; return h,((c*(1-t*.6)+d*t*.6)*(1-hl)+c_*hl)*(1-k)+d*.8*k
    return fn
def frucht(c,d,wel=1.):  # puree / jam: smooth, wet, light sinking in
    c=np.array(c);d=np.array(d)
    def fn(p,s):
        h=.020*fbm(p*2.0,2,s)*wel+.0045*fbm(p*7,2,s+1)*wel; w,i=worley(p*5.5,s); h=h-.016*np.clip(1-w/(.13+.10*i),0,1)*(i>.72)
        t=np.clip(.5+.55*fbm(p*2.4,4,s+2),0,1)[...,None]; return h,c*(1-t)+d*t
    return fn
def mit(fn,extra):  # inclusions: (scale, chance, size, colour, height)
    def g(p,s):
        h,c=fn(p,s)
        for k,(sc,ch,sz,cl,up) in enumerate(extra):
            q=p*sc+fbm(p*6,2,s+k)[...,None]*.5; q=q*np.array([1,1.9 if k==0 else 1,1]); w,i=worley(q,s+31+k); m=sm(sz,sz*.6,w)*(i<ch); h=h+up*m; c=c*(1-m[...,None])+np.array(cl)*(.8+.5*fbm(p*30,2,s)[...,None])*m[...,None]
        return h,c
    return g
FILL={'himbeer':dict(fn=frucht((.245,.004,.017),(.150,.002,.010),1.0),rough=.27,mat='nass'),
 'maracuja':dict(fn=frucht((.46,.125,.005),(.28,.055,.002)),rough=.32,mat='nass'),
 'kaffee':dict(fn=ganache((.092,.036,.016),(.042,.015,.007),.62,1.1),rough=.42,mat='cut'),
 'lebkuchen':dict(fn=mit(ganache((.128,.049,.017),(.064,.022,.008),.5,1.3),[(9,.16,.20,(.80,.25,.015),.012),(34,.17,.24,(.010,.006,.004),.002)]),rough=.5,mat='cut'),
 'nougat':dict(fn=mit(ganache((.265,.118,.046),(.175,.073,.027),.93,.7),[(15,.10,.22,(.46,.26,.11),.008)]),rough=.36,mat='cut'),
 'mandel':dict(fn=marzipan((.72,.52,.27),(.55,.35,.15)),rough=.92,mat='marz'),
 'pistazie':dict(fn=mit(marzipan((.45,.42,.115),(.33,.31,.075)),[(16,.10,.22,(.20,.22,.04),.006)]),rough=.92,mat='marz')}
KIND={'mandel':'raute','pistazie':'quader'}; SEED=dict(himbeer=1,maracuja=2,kaffee=3,lebkuchen=4,nougat=5,mandel=6,pistazie=7)
def crystal(s):  # irregular rock-sugar shard: hull of a few corners on a squashed, slanted prism
    r=np.random.default_rng(s*13+1); L,W,H=r.uniform(.62,1.15),r.uniform(.58,.92),r.uniform(.42,.70); a=np.sort(r.uniform(0,2*np.pi,6)+0)*.35+np.arange(6)*math.pi/3*.95; P=np.c_[np.cos(a)*W,np.sin(a)*H]; bm=bmesh.new()
    for x,y in P: bm.verts.new((x,y,L*(.62+.30*r.random())+r.uniform(-.25,.25)*x)); bm.verts.new((x,y,-L*(.62+.30*r.random())+r.uniform(-.25,.25)*x))
    for e in(1,-1):
        for _ in range(2): bm.verts.new((r.uniform(-.4,.4)*W,r.uniform(-.4,.4)*H,e*L*r.uniform(.9,1.05)))
    bmesh.ops.convex_hull(bm,input=bm.verts[:]); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bmesh.ops.dissolve_limit(bm,angle_limit=.16,verts=bm.verts[:],edges=bm.edges[:]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); m=bpy.data.meshes.new('kr'); bm.to_mesh(m); bm.free()
    o=bpy.data.objects.new('kr',m); bpy.context.scene.collection.objects.link(o); b=o.modifiers.new('b','BEVEL'); b.width=.03; b.segments=2; me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return me
def kroka(s):  # nut bits boiled in sugar: a dense, knobbly lump, crystallised skin
    r=np.random.default_rng(s); n=r.integers(6,9); C=np.c_[np.linspace(-.52,.52,n)+r.uniform(-.14,.14,n),r.uniform(-.30,.30,n),r.uniform(-.18,.18,n)]; Q=r.uniform(.28,.46,n)
    def f(p):
        q=p+.07*np.stack([vn(p*3+s),vn(p*3+s+4),vn(p*3+s+9)],-1); d=np.full(p.shape[:-1],9.)
        for c,k in zip(C,Q): d=smin(d,np.maximum(np.linalg.norm(q-c,axis=-1)-k,np.abs(q[...,0]-c[0])+np.abs(q[...,1]-c[1])*.8+np.abs(q[...,2]-c[2])*.6-k*1.25),.15)
        w,i=worley(p*9,s); return d-.034*(1-w)*(.3+i)-.040*fbm(p*4.5,4,s)
    def col(v): w,i=worley(v*9,s); t=np.clip(.40*i+.35*(1-w)+.45*fbm(v*2.6,3,s+3)+.10,0,1)[:,None]; return np.c_[np.array([.27,.105,.028])*(1-t)+np.array([.62,.375,.165])*t,.30+.28*i]
    o=iso(f,(-1.15,-.8,-.75),(1.15,.8,.75),.021,smooth=1); v=np.array([x.co[:] for x in o.data.vertices]); t=[p.vertices[:] for p in o.data.polygons]; bpy.data.objects.remove(o); return v,t,col(v)
def gebrannt(seed):  # almond in a smooth, mottled amber sugar shell
    v,f=ico(6); t=1-.20*v[:,0]; w,i=worley(v*4.5,seed); d=1+.055*fbm(v*1.8+seed,3)+.030*(1-w)*(.3+i)+.010*fbm(v*11,3,seed); m=np.clip(.45+.55*fbm(v*5,5,seed,.65)+.25*fbm(v*1.5,2,seed+3),0,1)[:,None]
    return v*np.c_[np.full(len(v),.62),.41*t,.33*t]*d[:,None],f,np.c_[np.array([.30,.085,.012])*(1-m)+np.array([.68,.33,.085])*m,.24+.30*m]
himb=lambda s:brocken(s,(1,.82,.66),15,.05,.05,.055,off=(.5,.9),kerb=3,step=.022 if s<20 else .042)
speku=lambda s:brocken(s,(1,.85,.7),12,.09,.09,.10,kerb=3,pw=7,step=.022 if 9<s<30 else .042)
SCHNITT={'mandel':-.16,'pistazie':-.18}  # the nut sits at 40 %, the cut runs at 60 % of the width, so the nut stays whole and still looks centred
def piece(name,M,cut=False):
    sd=SEED[name]; kind=KIND.get(name,'kugel'); me=body(kind,sd); bv=BVHTree.FromPolygons([v.co[:] for v in me.vertices],[p.vertices[:] for p in me.polygons]); root=empty(name); H=empty(); V=empty(); H.parent=V.parent=root; random.seed(sd); r=np.random.default_rng(sd)
    if cut:
        spec=FILL[name]
        for s,P in((-1,H),(1,V)):
            for o in bruch(kind,sd,spec,s,M['choc'],M['bruch'],M[spec['mat']],SCHNITT.get(name,0.)): o.parent=P
        root['ganz']=link(me,M['choc'],root,'ganz').name; root['halb']=[o.name for P in (H,V) for o in P.children]  # uncut body, shown until the praline opens
    else: link(me,M['choc'],H)
    def split(pts,meshes,size=None,sink=.3,flach=False):
        for s,P in((-1,H),(1,V)):
            sel=[q for q in pts if (not cut and s<0) or (cut and (q[0][1]>=0)==(s<0))]
            if cut: sel=[q for q in sel if abs(q[0][1])>q[1]*.5+.05]
            scatter(P,sel,meshes,1,sink,bv,flach)
    def dome(n,spread,f): 
        o=[]
        for _ in range(n): a=r.uniform(0,2*np.pi); t=spread*r.uniform()**f; o.append((math.cos(a)*math.sin(t),math.sin(a)*math.sin(t),math.cos(t)))
        return o
    def single(v,f,mt,loc,rot=(0,0,0),col=None,kern=None):
        # the topping stays whole on the half it was stuck to
        y=0
        if name in SCHNITT: y=-SCHNITT[name]
        elif cut: y=max(-(Matrix.Rotation(rot[2],3,'Z')@Vector(q)).y for q in v[::7])*.62+.03
        z0=(bv.ray_cast(Vector((loc[0],.05,4)),Vector((0,0,-1)))[0] or Vector((0,0,top))).z; z1=(bv.ray_cast(Vector((loc[0],y+.05,4)),Vector((0,0,-1)))[0] or Vector((0,0,top))).z
        o=obj('top',v,f,mt,True,col); o.location=(loc[0],loc[1]+y,loc[2]+z1-z0); o.rotation_euler=(rot[0]-y*.8*(kind=='kugel'),rot[1],rot[2]); o.parent=H
    top=(bv.ray_cast(Vector((0,.05,4)),Vector((0,0,-1)))[0] or Vector((0,0,1))).z
    if name=='lebkuchen':
        cr=[me_of(obj('c',*speku(i+1),M['crumb'] if i%3 else M['crumbd'])) for i in range(8)]
        v,f=speku(22); single(v*.27,f,M['crumb'],(.02,0,top+.11),(.2,.2,.5)); split([(d,r.uniform(.07,.11)) for d in dome(6,.62,.45)],cr,sink=.4); split([(d,.014+.03*r.uniform()**2) for d in dome(30,.95,.6)],cr,sink=.4)
    if name=='maracuja':
        ks=[crystal(i) for i in range(11)]
        for k in ks: k.materials.append(M['sugar'])
        pts=[]
        for _ in range(4000):
            d=dome(1,.46,.5)[0]; d=(d[0]*1.25,d[1]*.85-.04,d[2])
            if len(pts)<11 and all(math.dist(d,q[0])>.170 for q in pts): pts.append((d,r.uniform(.068,.112)))
        split(pts,ks,sink=.42,flach=True)
    if name=='kaffee': # dusted from above: falls straight down, thick on the crown, thinning to nothing, clumpy
        gr=[me_of(obj('c',*lump(i+40,2,.3),M['cocoa'])) for i in range(4)]; N=150000; X=r.uniform(-1.15,1.15,(N,2)); q=np.hypot(X[:,0]-.06,X[:,1]+.05); P3=np.c_[X,X[:,0]*0]; fl=fbm(P3*3.2,3,5); kl=fbm(P3*11,2,8); w=(np.exp(-(q/.56)**2.4)*(.62+.55*fl+.75*np.clip(kl,-.4,1))+.012)*.62; ok=r.random(N)<w
        for (x,y),k in zip(X[ok],kl[ok]):
            if cut and abs(y)<.05: continue
            h=bv.ray_cast(Vector((x,y,4)),Vector((0,0,-1)))
            if not h[0] or h[1].z<.12: continue
            sz=r.uniform(.0030,.0076)*(1+.9*max(k,0)); o=bpy.data.objects.new('g',gr[r.integers(4)]); o.location=h[0]+h[1]*sz*(.35+1.3*max(k,0)*r.random()); o.scale=(sz,)*3; o.rotation_euler=r.uniform(0,6,3); o.parent=H if (not cut or y>0) else V; bpy.context.scene.collection.objects.link(o)
    if name=='himbeer': v,f=himb(3); single(v*.27,f,M['rasp'],(.02,0,top+.10),(.3,.1,.4)); split([(d,r.uniform(.03,.06)) for d in dome(5,.40,.4) if math.hypot(d[0],d[1])>.24],[me_of(obj('c',*himb(i+30),M['rasp'])) for i in range(4)],sink=.4)
    if name=='nougat': v,f,c=kroka(12); single(v*.21,f,M['krok'],(0,0,top+.075),(0,.10,.35),c)
    if name=='mandel':
        v,f,col=gebrannt(5); single(v,f,M['zucker'],(0,0,top+.15),(0,0,.12),col)
    if name=='pistazie':
        def pf(p):
            q=p*np.array([1,1,1]); e=(np.sqrt((p[...,0]/.47)**2+(p[...,1]/.28)**2+(p[...,2]/.27)**2)-1)*.27-.012*vn(p*4)-.006*fbm(p*9,2); rr=np.clip((p[...,0]/.47)**2+(p[...,1]/.28)**2,0,1.2); top_=(p[...,2]-(-.03+.075*rr**1.5+.012*vn(p*7+3)))*.9; return -smin(-e,-top_,.02)
        def pc(v): rr=(v[:,0]/.47)**2+(v[:,1]/.28)**2; inn=sm(-.02,.01,v[:,2]-(-.055+.075*np.clip(rr,0,1.2)**1.5))*sm(.98,.86,rr); m=np.clip(.5+.8*fbm(v*7,4),0,1)[:,None]; inn=inn[:,None]; return np.c_[np.array([.52,.46,.075])*(1-.3*m)*inn+(np.array([.30,.27,.075])*m+np.array([.26,.11,.10])*(1-m))*(1-inn),np.full(len(v),.5)]
        o=iso(pf,(-.52,-.33,-.32),(.52,.33,.14),.0085,col=pc,smooth=2); v=np.array([x.co[:] for x in o.data.vertices]); f=[p.vertices[:] for p in o.data.polygons]; bpy.data.objects.remove(o); single(v,f,M['pist'],(0,0,top+.17),(.34,-.12,.9),pc(v),kern=M['pkern'])
    return root,H,V
