import bpy, bmesh, math, random, numpy as np
from mathutils import Vector, Matrix, noise as mn
from mathutils.bvhtree import BVHTree
R=np.random.default_rng(4)
# ---------- vectorised noise ----------
def _h(i,j,k,s): 
    n=(i.astype(np.int64)*374761393+j.astype(np.int64)*668265263+k.astype(np.int64)*2147483647+s*144269)&0xffffffff
    n=((n^(n>>13))*1274126177)&0xffffffff; return ((n^(n>>16))&0xffff)/65535.
def vn(p,s=0):
    p=np.asarray(p,float); i=np.floor(p); f=p-i; f=f*f*f*(f*(f*6-15)+10); i=i.astype(int); o=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): o=o+_h(i[...,0]+a,i[...,1]+b,i[...,2]+c,s)*(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2])
    return o*2-1
ROT=np.array([[.36,.48,-.8],[-.8,.6,0],[.48,.64,.6]])
def fbm(p,o=4,s=0,g=.5):
    a=1;t=0;p=np.asarray(p,float)@ROT.T+s*3.7
    for k in range(o): t=t+a*vn(p,s+k); p=p@ROT.T*2.03; a*=g
    return t
def worley(p,s=0):  # distance to nearest jittered cell point
    p=np.asarray(p,float); i=np.floor(p).astype(int); best=np.full(p.shape[:-1],9.); ident=np.zeros(p.shape[:-1])
    for a in(-1,0,1):
        for b in(-1,0,1):
            for c in(-1,0,1):
                q=i+np.array([a,b,c]); pt=q+np.stack([_h(q[...,0],q[...,1],q[...,2],s+k) for k in range(3)],-1); d=np.linalg.norm(p-pt,axis=-1); m=d<best; best=np.where(m,d,best); ident=np.where(m,_h(q[...,0],q[...,1],q[...,2],s+9),ident)
    return best,ident
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# ---------- scene ----------
def lin(h): 
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)]; return tuple(x/12.92 if x<.04045 else((x+.055)/1.055)**2.4 for x in c)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=10; c.transparent_max_bounces=40; c.glossy_bounces=6; c.sample_clamp_indirect=6; c.use_adaptive_sampling=True; c.adaptive_threshold=.03
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; return s
def obj(name,v,f,mat=None,smooth=True,col=None):
    m=bpy.data.meshes.new(name); m.from_pydata(np.asarray(v).tolist() if len(v) and not isinstance(v,list) else v,[],f if isinstance(f,list) else f.tolist()); 
    if col is not None:
        a=m.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[col,np.ones(len(col))].astype(np.float32).ravel())
    if smooth: m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool))
    m.update(); o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o)
    if mat: m.materials.append(mat)
    return o
def mat(name,color=(.8,.8,.8),rough=.5,spec=.5,sss=0,sssr=(1,.4,.2),sssc=.1,coat=0,trans=0,ior=1.5,metal=0,vcol=False,bump=None,mottle=0,hsv=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n.get('Principled BSDF') or n.new('ShaderNodeBsdfPrincipled')
    I=b.inputs; I['Base Color'].default_value=(*color,1); I['Roughness'].default_value=rough; I['Specular IOR Level'].default_value=spec; I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=sssr; I['Subsurface Scale'].default_value=sssc; I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.15; I['Transmission Weight'].default_value=trans; I['IOR'].default_value=ior; I['Metallic'].default_value=metal
    if vcol: a=n.new('ShaderNodeVertexColor'); a.layer_name='Col'; l.new(a.outputs['Color'],I['Base Color'])
    tc=n.new('ShaderNodeTexCoord')
    if mottle:
        t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=2.2; t.inputs['Detail'].default_value=6; l.new(tc.outputs['Object'],t.inputs['Vector']); mr=n.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=rough-mottle; mr.inputs['To Max'].default_value=rough+mottle; l.new(t.outputs[0],mr.inputs['Value']); l.new(mr.outputs[0],I['Roughness'])
    if bump:
        prev=None
        for sc,st,det in bump:
            t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=sc; t.inputs['Detail'].default_value=det; l.new(tc.outputs['Object'],t.inputs['Vector']); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1; bp.inputs['Distance'].default_value=st; l.new(t.outputs[0],bp.inputs['Height'])
            if prev: l.new(prev.outputs[0],bp.inputs['Normal'])
            prev=bp
        l.new(prev.outputs[0],I['Normal'])
    return m
def film_mat():
    m=bpy.data.materials.new('film'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); o=n.new('ShaderNodeOutputMaterial'); t=n.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(.985,.99,.99,1); g=n.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.035
    f=n.new('ShaderNodeLayerWeight'); f.inputs['Blend'].default_value=.5; pw=n.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=4.2; l.new(f.outputs['Facing'],pw.inputs[0])
    k=n.new('ShaderNodeMath'); k.operation='MULTIPLY_ADD'; k.inputs[1].default_value=.75; k.inputs[2].default_value=.05; k.use_clamp=True; l.new(pw.outputs[0],k.inputs[0]); x=n.new('ShaderNodeMixShader'); l.new(k.outputs[0],x.inputs[0]); l.new(t.outputs[0],x.inputs[1]); l.new(g.outputs[0],x.inputs[2]); l.new(x.outputs[0],o.inputs[0]); return m
def area(loc,to,size,power,col=(1,1,1),sy=None):
    L=bpy.data.lights.new('a','AREA'); L.shape='RECTANGLE'; L.size=size; L.size_y=sy or size; L.energy=power; L.color=col; o=bpy.data.objects.new('a',L); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
def world(c,s):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background'] if 'Background' in w.node_tree.nodes else w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value=(*c,1); b.inputs[1].default_value=s
def camera(loc,to,lens=85,fs=None,focus=None):
    c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('c',c); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); s=bpy.context.scene; s.collection.objects.link(o); s.camera=o
    if fs: c.dof.use_dof=True; c.dof.aperture_fstop=fs; c.dof.focus_distance=focus or (Vector(to)-Vector(loc)).length
    return o
def render(path,w,h,spp):
    s=bpy.context.scene; s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100; s.cycles.samples=spp; s.render.filepath=path; s.render.image_settings.file_format='PNG'; import time; t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER',path,round(time.time()-t,1),'s',flush=True)
def backdrop(col):
    m=mat('bg',col,.9,.1); v=[];f=[]; prof=[(-30,0)]+[(14+6*math.sin(a),6-6*math.cos(a)) for a in np.linspace(0,math.pi/2,16)]+[(20,60)]
    for y,z in prof: v+= [(-60,y,z),(60,y,z)]
    for i in range(len(prof)-1): f.append((2*i,2*i+1,2*i+3,2*i+2))
    return obj('bg',v,f,m)
# ---------- pralines (z up) ----------
def ico(sub): 
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1); v=np.array([x.co[:] for x in bm.verts]); f=[[q.index for q in p.verts] for p in bm.faces]; bm.free(); return v,f
def body(kind,seed):
    v,f=ico(6)
    if kind=='kugel':
        v=v*(1+.007*vn(v*1.6+seed))[:,None]; v[:,2]=np.where(v[:,2]<-.88,-.88+(v[:,2]+.88)*.25,v[:,2])
        n=140; a=np.linspace(0,2*np.pi,n,endpoint=False); c=np.c_[np.cos(a),np.sin(a),np.zeros(n)]
        r=.72+.17*vn(c*1.5+seed*2.3)+.06*vn(c*4+seed)+.025*vn(c*13+seed)
        vv=[(0,0,-.97),(0,0,-.89)]; ff=[]; ks=[.5,.85,1]
        for lay in(0,1):
            for k in ks:
                z=-.985+lay*(.075-.035*(k>.9))+(.05*np.clip(vn(c*2.2+seed+5),0,1) if k>.9 else 0); vv+=np.c_[c[:,0]*r*k,c[:,1]*r*k,np.broadcast_to(z,n)].tolist()
        for lay in(0,1):
            b=2+lay*3*n
            for i in range(n):
                j=(i+1)%n; q=[(lay,b+i,b+j)]+[(b+k*n+i,b+(k+1)*n+i,b+(k+1)*n+j,b+k*n+j) for k in(0,1)]; ff+=q if lay else [t[::-1] for t in q]
        for i in range(n): j=(i+1)%n; ff.append((2+2*n+i,2+2*n+j,2+5*n+j,2+5*n+i))
        o=obj('b',v,f); g=obj('f',vv,ff); bpy.context.view_layer.objects.active=o; o.select_set(True); g.select_set(True); bpy.ops.object.join()
        vox=.022
    else:
        def box(p,h,r): q=np.abs(p)-np.array(h)+r; return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r
        def sdf(p):
            if kind=='raute': return box(np.c_[p[:,0]+.42*p[:,1],p[:,1],p[:,2]],(1.2,.8,.34),.13)
            k=1+.12*(p[:,2]+.5); return box(np.c_[p[:,0]*k,p[:,1]*k,p[:,2]-.05*np.cos(p[:,0]*1.5)*np.cos(p[:,1]*1.5)],(.95,.92,.55),.22)
        lo=np.zeros(len(v));hi=np.full(len(v),3.)
        for _ in range(26): m=(lo+hi)/2; ins=sdf(v*m[:,None])<0; lo=np.where(ins,m,lo);hi=np.where(ins,hi,m)
        v=v*lo[:,None]; v*=(1+.014*vn(v*2+seed)+.006*vn(v*5+seed))[:,None]
        zb=v[:,2].min(); low=sm(zb+.16,zb+.02,v[:,2])*.06*(1+vn(v*3+seed)); v[:,:2]*=(1+low)[:,None]; o=obj('b',v,f); vox=.02
    m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox; m.use_smooth_shade=True; s=o.modifiers.new('s','SMOOTH'); s.factor=.5; s.iterations=5
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); return me
def link(me,mt,par,name='o'):
    if mt and not me.materials: me.materials.append(mt)
    o=bpy.data.objects.new(name,me); o.parent=par; bpy.context.scene.collection.objects.link(o); return o
def empty(n='e'): o=bpy.data.objects.new(n,None); bpy.context.scene.collection.objects.link(o); return o
def half(me,side): # side -1 keeps y>0 (behind the cut), +1 keeps y<0
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(0,-1 if side<0 else 1,0),clear_outer=True); m=bpy.data.meshes.new('h'); bm.to_mesh(m); bm.free(); m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool)); return m
def face(me,side,fill,mt,seed,wall=.085,NA=900,NR=420):
    """one height-field for the whole cut: shell ring, filling, pores, crumbs, chips"""
    bv=BVHTree.FromPolygons([v.co[:] for v in me.vertices],[p.vertices[:] for p in me.polygons]); a=np.linspace(0,2*np.pi,NA,endpoint=False); rr=[]
    for t in a:
        d=Vector((math.cos(t),0,math.sin(t))); h=bv.ray_cast(d*4,-d); rr.append(h[0].length if h[0] else 1)
    rr=np.array(rr); q=np.arange(-14,15); w=np.exp(-(q/6.)**2); w/=w.sum(); sm_=sum(np.roll(rr,i)*x for i,x in zip(q,w)); low=(np.sin(a)<-.45); rr=np.where(low,np.minimum(sm_,rr+.012),rr); k=np.linspace(0,1,NR)**.8; A,K=np.meshgrid(a,k); Rr=rr[None,:]*K; x=np.cos(A)*Rr; z=np.sin(A)*Rr; p=np.stack([x,z,np.zeros_like(x)],-1)
    c=np.stack([np.cos(a),np.sin(a),np.zeros(NA)],-1); rin=np.minimum(rr,1.02 if fill['rund'] else 9)-wall*(1+.45*vn(c*2.4+seed)+.18*vn(c*9+seed)); 
    if fill['rund']: rin=np.minimum(rin,np.where(np.sin(a)<-.3,.80/np.maximum(-np.sin(a),.01),9))
    edge=(rin[None,:]-Rr)+.010*fbm(p*16,3,seed); inn=sm(-.006,.006,edge)
    hf,cf=fill['fn'](p,seed); chh=.010*fbm(p*4,2,seed+3)+.0025*fbm(p*26,3,seed+4); chip=np.clip(fbm(p*5,3,seed+8)-.55,0,1)*.09; out=sm(.05,0,rr[None,:]-Rr); chh=chh-chip*out
    cc=np.array([.040,.014,.006])*(1+.35*fbm(p*12,3,seed+5))[...,None]; h=np.where(inn>.5,hf,chh)-.02*np.exp(-(edge/.012)**2); h=h*sm(0,.012,rr[None,:]-Rr)
    # knife smears of shell on the filling
    smear=sm(.45,.8,fbm(np.stack([x*9,z*2.2,x*0],-1),4,seed+6))*sm(.22,.0,edge)*.55; cf=cf*(1-smear[...,None])+cc*smear[...,None]
    col=cc*(1-inn[...,None])+cf*inn[...,None]; y=side*h*1.0 if side>0 else -h; y=-h if side<0 else h
    v=np.stack([x,y,z],-1).reshape(-1,3); i=np.arange(NR-1)[:,None]*NA+np.arange(NA)[None,:]; j=np.arange(NR-1)[:,None]*NA+(np.arange(NA)[None,:]+1)%NA
    f=np.stack([i,j,j+NA,i+NA],-1).reshape(-1,4); f=f if side<0 else f[:,::-1]
    o=obj('face',v,f,mt,True,np.clip(col,0,1).reshape(-1,3)); return o
def lump(seed,sub=5,amp=.35,cell=0):
    v,f=ico(sub); d=1+amp*fbm(v*1.5+seed,2,seed)+amp*.55*fbm(v*5+seed,4,seed+1,.6)
    if cell: w,_=worley(v*cell+seed,seed); d+=.16*(1-w)-.08
    return v*d[:,None],f
def scatter(par,pts,meshes,size,sink=.3,surf=None):
    for (n,s) in pts:
        o=bpy.data.objects.new('g',random.choice(meshes)); d=Vector(n).normalized(); h=surf.ray_cast(d*4,-d); base=h[0] if h[0] else d; o.location=base+d*s*sink; o.rotation_euler=[random.random()*6.3 for _ in range(3)]; o.scale=[s*random.uniform(.75,1.2) for _ in range(3)]; o.parent=par; bpy.context.scene.collection.objects.link(o)
def me_of(o): m=o.data; bpy.data.objects.remove(o); return m
