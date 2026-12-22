"""Scroll film, one variety: python film.py <name> <quer|hoch> <width> <samples> <k> <K>   (worker k of K)
The whole praline comes out of the distance, bursts (pieces fly past the lens and into the background), rests, then the camera flies through the gap."""
from szenen import *
import sys,os
n,lage,W_,spp,k_,K_=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:7]); N=42; HOCH=lage=='hoch'; H_=W_*16//9 if HOCH else W_*9//16; out=f'f/{lage}/{n}'; os.makedirs(out,exist_ok=True)
s=reset(); s.render.threads_mode='FIXED'; s.render.threads=1; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'; s.render.use_persistent_data=True; s.render.use_motion_blur=True; s.render.motion_blur_shutter=.45
M=materials(); Z=zmats(); world((.55,.55,.55),.45); durchlicht(lin(FARBE[n])); licht(1.35); r=np.random.default_rng(sum(map(ord,n)))
D=10.8; ck=n in('mandel','pistazie'); clip01=lambda x:min(1,max(0,x)); S=lambda a,b,x:(lambda t:t*t*(3-2*t))(clip01((x-a)/(b-a))); aus=lambda t:1-2**(-7.5*clip01(t)) if t<1 else 1.; ein=lambda t:clip01(t)**2.4
root,H,V=piece(n,M,True); A=zutaten(n,Z,M); nah=[-5.6,5.,1.4,-3.8,9.,-2.2,3.6,-4.8,7.,1.,-3.,11.]
def tief(x,z,y): f=(D+y)/D; return Vector((x*f,y,z*f))
teile=[]
for i,(o,x,z,y,k,ro) in enumerate(A):
    fest=n=='kaffee' and i<3; yy=y if fest else nah[(i*5+len(n))%12]*(.72 if HOCH else 1)
    if not fest and x<-1.9: yy=abs(yy)*.8  # beside the words: background only
    yy=max(yy,-4.4)
    if yy<-2: x*=1.10 if x>0 else 1.04; z*=1.12  # big near pieces keep clear of the praline
    if HOCH: x,z=x*.56,z*1.38+.05
    if HOCH and not fest and z<-1.3: z=-1.3+(z+1.3)*.35; yy=max(yy,-1.5)  # the lower third belongs to the words
    else: x*=.93
    if HOCH and fest: k*=.86
    q=.90+.10*(D+yy)/D  # a far piece still reads, a near one does not swamp the frame
    teile.append((o,Vector((x*.12,.7 if not fest else y,z*.12)),tief(x,z,yy),k*q,Vector(ro),Vector(r.uniform(-2.6,2.6,3))*(0 if fest else 1),r.uniform(0,.035),0 if fest else r.uniform(-.5,2.6)))
# splinters of the shell (and loose topping) thrown in every direction, most of them past the lens
sp=[]; ms=[me_of(obj('s',*brocken(i+60,(1,.8,.34),9,.03,.03,.05,step=.06),M['choc'])) for i in range(6)]
extra={'himbeer':lambda i:frieren(Z,M,i+17),'maracuja':lambda i:kristalle(Z,M,i+9),'lebkuchen':lambda i:broesel(Z,M,i+5)}.get(n)
for i in range(34):
    zut=extra is not None and i<9
    if zut: o=extra(i)
    else: o=bpy.data.objects.new('splitter',ms[i%6]); s.collection.objects.link(o)
    a=r.uniform(0,6.283); w=r.uniform(.25,1.35); d=Vector((math.cos(a)*math.sin(w),-math.cos(w) if i%4 else math.cos(w)*.9,math.sin(a)*math.sin(w))); 
    if HOCH: d.x*=.6; d.z*=1.25
    sp.append((o,d,r.uniform(5,17) if i%4 else r.uniform(3,8),(r.uniform(.8,1.5) if zut else .045+.15*r.random()**2),Vector(r.uniform(-9,9,3)),r.uniform(0,.04)))
c=camera((0,-D,.45),(0,0,0),50,.42,D-.9); c.data.shift_x=0 if HOCH else -.145; c.data.shift_y=-.085 if HOCH else -.01; q0=c.rotation_euler.copy()
hp,vp=((-.60,.95),(.62,-.85)) if HOCH else ((-1.0,.24),(1.16,-.30))
if ck: hp,vp=((-.55,.85),(.55,-.65)) if HOCH else ((-1.0,.52),(1.0,-.55))
def pose(u):
    e=S(0,.27,u); e=1-(1-e)**1.6; auf=aus((u-.295)/.31); dr=S(.42,.86,u); ex=ein((u-.80)/.20); knack=S(.265,.30,u)*(1-S(.30,.36,u))
    root.location=(0,48*(1-e)**1.5-1.5*S(.12,.28,u)*(1-auf),.02); root.rotation_euler=(.34*(1-auf)+.17*auf,.10*math.sin(u*5)*(1-auf),-4.6*(1-e)+.06+.05*dr); root.scale=(1+.05*knack,)*3
    H.location=(hp[0]*auf-1.7*ex-.10*dr,.08*knack+.05*auf,hp[1]*auf+.05*dr+.3*ex); H.rotation_euler=(.05*dr,-.04*auf-.05*dr,.08*auf-.10*dr-.5*ex)
    V.location=(vp[0]*auf+.45*math.sin(auf*math.pi)+1.9*ex+.10*dr,-.10*knack-1.5*math.sin(auf*math.pi)-.35*auf,vp[1]*auf-.05*dr-.3*ex); V.rotation_euler=(-.06*auf-.05*dr,.12*auf+.06*dr,2.92*auf+.10*dr+.5*ex)
    for o,p0,p1,k,ro,spin,vz,bg in teile:
        if spin.length<1e-6: o.location=(p1.x*(1+.3*ex),p1.y,p1.z*(1+.3*ex)); o.scale=(k,)*3; o.rotation_euler=ro; continue
        t=aus((u-.30-vz)/.34); p=p0.lerp(p1,t)*(1+.05*dr*(t>.5)); p.y-=bg*math.sin(math.pi*t); p.x*=1+.35*ex; p.z*=1+.35*ex; o.location=p; g=k*S(0,.35,t); o.scale=(max(g,1e-4),)*3; o.rotation_euler=ro+spin*(1-t)+spin*.13*dr
    for o,d,R,k,spin,vz in sp:
        t=clip01((u-.295-vz)/.36); w=(1-(1-t)**2.2)+.10*dr; o.location=d*(.4+R*w)+Vector((0,-.3,-.5*w*w)); g=k*S(0,.05,t); o.scale=(max(g,1e-4),)*3; o.rotation_euler=spin*w
    c.location=(.25*(dr-.5)*S(.3,.5,u)*(1-ex),-D+.7*dr+21*ex,.45*(1-ex)); c.rotation_euler=(q0.x+(math.pi/2-q0.x)*ex,q0.y,.022*(dr-.5)*S(.3,.5,u)*(1-ex)); c.data.dof.focus_distance=max(2.2,D-.9-.7*dr-21*ex)
FL=[(o,p1,k,ro,i+0) for i,(o,_,p1,k,ro,spin,_,_) in enumerate(teile) if spin.length<1e-6]
def fluessig(u):  # coffee is not a solid: a new surface for every frame
    for (o,p1,k,ro,i),pfad in zip(FL,(3,1,2)):
        for ch in list(o.children): me=ch.data; bpy.data.objects.remove(ch); bpy.data.meshes.remove(me)
        t=(u-.300-.012*i)/.34
        if t<=.02: continue
        from mathutils import Euler
        q=Euler(ro).to_matrix().inverted()@((Vector((.1,.25,0))-p1)/k); neu=spritzer(Z,pfad,(min(1.,t),min(1.,max(0.,(u-.46)/.50)),tuple(q)),.0145)
        for ch in list(neu.children): ch.parent=o
        bpy.data.objects.remove(neu)
alle=[root,H,V,c]+[t[0] for t in teile]+[t[0] for t in sp]
for f in range(-1,N+1):
    pose(f/(N-1))
    for o in alle:
        for p in('location','rotation_euler','scale'): o.keyframe_insert(p,frame=f)
    c.data.dof.keyframe_insert('focus_distance',frame=f)
for f in ([int(x) for x in sys.argv[7].split(',')] if len(sys.argv)>7 else range(k_,N,K_)):
    p=f'{out}/{f:03d}.png'
    if os.path.exists(p) and len(sys.argv)<=7: continue
    s.frame_set(f); s.cycles.seed=f; fluessig(f/(N-1)); render(p,W_,H_,spp)
