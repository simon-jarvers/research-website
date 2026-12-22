from lib import *
def materials():
    M={}
    M['choc']=mat('choc',(.030,.0105,.0048),.40,.42,sss=.12,sssr=(1,.32,.1),sssc=.12,bump=[(3,.010,2),(60,.0009,4)],mottle=.05)
    M['cut']=mat('cut',vcol=True,spec=.4,sss=.35,sssr=(1,.45,.2),sssc=.05,bump=[(45,.002,5)])
    M['nass']=mat('nass',vcol=True,spec=.55,sss=.55,sssr=(1,.35,.12),sssc=.10,coat=.15)
    M['zucker']=mat('zucker',vcol=True,spec=.5,sss=.5,sssr=(1,.55,.22),sssc=.06,coat=.25,bump=[(22,.010,6)])
    M['crumb']=mat('crumb',(.34,.135,.038),.8,.2,sss=.18,sssr=(1,.5,.2),sssc=.12,bump=[(10,.030,8)])
    M['crumbd']=mat('crumbd',(.25,.090,.026),.8,.2,sss=.15,sssr=(1,.5,.2),sssc=.12,bump=[(10,.030,8)])
    M['sugar']=mat('sugar',(.93,.50,.10),.12,.5,trans=.85,ior=1.54,bump=[(3,.05,3)])
    M['rasp']=mat('rasp',(.17,.005,.012),.62,.3,sss=.25,sssr=(1,.12,.1),sssc=.08,bump=[(9,.05,6)])
    M['nut']=mat('nut',(.72,.47,.22),.65,.3,sss=.4,sssr=(1,.6,.3),sssc=.05,bump=[(9,.03,6)])
    M['cocoa']=mat('cocoa',(.075,.020,.008),.95,.1)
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
def marzipan(c,d):
    c=np.array(c);d=np.array(d)
    def fn(p,s):
        w,i=worley(p*20+fbm(p*9,3,s)[...,None]*.5,s); w2,i2=worley(p*46,s+1); h=.030*(1-w)*(.4+i)+.012*(1-w2)+.02*fbm(p*4,4,s+2)-.045*np.clip(fbm(p*9,3,s+3)-.6,0,1); t=np.clip(.45*i+.3*fbm(p*8,3,s+4)+.1,0,1)[...,None]; return h,(c*(1-t)+d*t)*(.72+.42*np.clip(1-w,0,1))[...,None]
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
FILL={'himbeer':dict(fn=frucht((.200,.004,.014),(.095,.0015,.006),1.3),rough=.17,mat='nass',smear=.2),
 'maracuja':dict(fn=frucht((.42,.105,.004),(.24,.042,.002)),rough=.13,mat='nass',smear=.2),
 'kaffee':dict(fn=ganache((.105,.038,.015),(.038,.013,.006),.62,.8),rough=.40,mat='cut'),
 'lebkuchen':dict(fn=mit(ganache((.125,.043,.015),(.050,.016,.006),.5,1.2),[(9,.16,.20,(.80,.25,.015),.012),(34,.17,.24,(.006,.004,.003),.002)]),rough=.46,mat='cut'),
 'nougat':dict(fn=mit(ganache((.150,.058,.022),(.095,.034,.013),.8,.55),[(13,.13,.24,(.52,.30,.13),.008)]),rough=.36,mat='cut'),
 'mandel':dict(fn=marzipan((.80,.60,.33),(.55,.33,.13)),rough=.62,mat='cut'),
 'pistazie':dict(fn=mit(marzipan((.47,.41,.16),(.29,.25,.075)),[(12,.16,.24,(.23,.24,.045),.010)]),rough=.62,mat='cut')}
for k in FILL: FILL[k]['rund']=k not in('mandel','pistazie')
KIND={'mandel':'raute','pistazie':'quader'}; SEED=dict(himbeer=1,maracuja=2,kaffee=3,lebkuchen=4,nougat=5,mandel=6,pistazie=7)
def crystal(s):
    r=np.random.default_rng(s); n=6; a=np.linspace(0,2*np.pi,n,endpoint=False)+r.uniform(-.2,.2,n); v=[]; L=r.uniform(.75,1.2)
    for z,k in((-L,.62),(-L*.72,1),(L*.72,1),(L,.6)): v+=np.c_[np.cos(a)*k*.75,np.sin(a)*k*.6,np.full(n,z)+r.uniform(-.06,.06,n)].tolist()
    f=[tuple(range(n))[::-1],tuple(range(3*n,4*n))]+[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(3) for i in range(n)]; o=obj('kr',v,f,None,False); b=o.modifiers.new('b','BEVEL'); b.width=.05; b.segments=2; me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return me
def korn(seed,amp,grit,cell):  # sugar-crusted lump: grains with their own tint
    v,f=lump(seed,6,amp); w,i=worley(v*cell,seed); w2,i2=worley(v*cell*2.4,seed+2); v=v*(1+grit*(1-w)*2+grit*.8*(1-w2))[:,None]; t=np.clip(.55*i+.45*i2,0,1)[:,None]
    col=np.array([.30,.105,.022])*(1-t)+np.array([.62,.36,.13])*t; return v,f,np.c_[col,.22+.4*i2]
def gebrannt(seed):
    v,f=ico(6); t=1-.16*v[:,0]; w,i=worley(v*7,seed); w2,i2=worley(v*17,seed+1); d=1+.07*fbm(v*2.2+seed,3)+.075*(1-w)*(.3+i)+.030*(1-w2); c=np.clip(.35+.5*i2*(1-w2)+.45*fbm(v*2.5,4,seed),0,1)[:,None]
    return v*np.c_[np.full(len(v),.56),.38*t,.27*t]*d[:,None],f,np.c_[np.array([.20,.062,.016])*(1-c)+np.array([.58,.285,.085])*c,.28+.35*i2]
def piece(name,M,cut=False):
    sd=SEED[name]; kind=KIND.get(name,'kugel'); me=body(kind,sd); bv=BVHTree.FromPolygons([v.co[:] for v in me.vertices],[p.vertices[:] for p in me.polygons]); root=empty(name); H=empty(); V=empty(); H.parent=V.parent=root; random.seed(sd); r=np.random.default_rng(sd)
    if cut:
        spec=FILL[name]
        for s,P in((-1,H),(1,V)):
            link(half(me,s),M['choc'],P); f=face(me,s,spec,M[spec['mat']],sd+(s>0)*20,.15 if spec['rund'] else .115); f.parent=P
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
            bm=bmesh.new(); bm.from_mesh(m); g=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,-.016*s,0),plane_no=(0,-1 if s<0 else 1,0),clear_outer=True); e=[x for x in g['geom_cut'] if isinstance(x,bmesh.types.BMEdge)]; old=set(bm.faces); bmesh.ops.triangle_fill(bm,use_beauty=True,use_dissolve=False,edges=e)
            for x in bm.faces: x.smooth=x in old; x.material_index=0 if x in old else 1
            bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,top-.12),plane_no=(0,0,-1),clear_outer=True); n=bpy.data.meshes.new('t'); bm.to_mesh(n); bm.free(); n.materials.append(mt); n.materials.append(kern or mt); link(n,None,P)
    top=(bv.ray_cast(Vector((0,.05,4)),Vector((0,0,-1)))[0] or Vector((0,0,1))).z
    if name=='lebkuchen':
        cr=[]
        for i in range(10): v,f=lump(i*3+1,5,.42,2.2); cr.append(me_of(obj('c',v,f,M['crumb'] if i%3 else M['crumbd'])))
        v,f=lump(33,6,.20); w,i=worley(v*4.2,3); w2,i2=worley(v*10,4); v=v*(1+.20*(i-.5)*sm(.6,.3,w)+.07*(1-w2)-.06*np.clip(fbm(v*7,3,5),0,1))[:,None]; single(v*np.array([.33,.27,.25]),f,M['crumb'],(.02,0,top+.13),(.1,.2,.5),kern=M['krumk'])
        split([(d,r.uniform(.07,.11)) for d in dome(5,.62,.45)],cr,sink=.5); split([(d,.016+.03*r.uniform()**2) for d in dome(26,.95,.6)],cr,sink=.45)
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
        split([(d,r.uniform(.005,.012)*(1.25-.5*(1-d[2]))) for d in dome(15000,1.7,.72)],gr,sink=.3)
    if name=='himbeer': v,f=lump(7,6,.27); v*=(1-.22*np.abs(fbm(v*2.6,3,4))-.05*(worley(v*9)[0]))[:,None]; single(v*np.array([.31,.22,.19]),f,M['rasp'],(.02,0,top+.05),(.2,0,.4),kern=M['rasp'])
    if name=='nougat': v,f,col=korn(12,.30,.05,8); single(v*np.array([.27,.18,.15]),f,M['zucker'],(0,0,top+.06),(0,.15,.3),col,kern=M['krokk'])
    if name=='mandel':
        v,f,col=gebrannt(5); single(v,f,M['zucker'],(0,0,top+.13),(0,0,.12),col,kern=M['kern'])
    if name=='pistazie':
        def pf(p):
            q=p*np.array([1,1,1]); e=(np.sqrt((p[...,0]/.47)**2+(p[...,1]/.28)**2+(p[...,2]/.27)**2)-1)*.27-.012*vn(p*4)-.006*fbm(p*9,2); rr=np.clip((p[...,0]/.47)**2+(p[...,1]/.28)**2,0,1.2); top_=(p[...,2]-(-.03+.075*rr**1.5+.012*vn(p*7+3)))*.9; return -smin(-e,-top_,.02)
        def pc(v): rr=(v[:,0]/.47)**2+(v[:,1]/.28)**2; inn=sm(-.02,.01,v[:,2]-(-.055+.075*np.clip(rr,0,1.2)**1.5))*sm(.98,.86,rr); m=np.clip(.5+.8*fbm(v*7,4),0,1)[:,None]; inn=inn[:,None]; return np.c_[np.array([.60,.44,.085])*(1-.3*m)*inn+(np.array([.21,.20,.075])*m+np.array([.21,.095,.07])*(1-m))*(1-inn),np.full(len(v),.5)]
        o=iso(pf,(-.52,-.33,-.32),(.52,.33,.14),.0085,col=pc,smooth=2); v=np.array([x.co[:] for x in o.data.vertices]); f=[p.vertices[:] for p in o.data.polygons]; bpy.data.objects.remove(o); single(v,f,M['pist'],(0,0,top+.17),(.34,-.12,.9),pc(v),kern=M['pkern'])
    return root,H,V
