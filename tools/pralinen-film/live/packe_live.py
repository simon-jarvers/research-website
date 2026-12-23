"""python live/packe_live.py: roh/ -> seite/m (meshes in one file, textures) and seite/szene.json with the movement of the approved film"""
import json,os,base64,numpy as np,shutil,glob
from PIL import Image
D='live/roh/'; Z='live/seite/'; os.makedirs(Z+'m',exist_ok=True)
NAMEN=['ganz','h','v','zimt1','zimt2','zeste1','zeste2','vanille1','vanille2','splitter']; buf=b''; idx={}
def an(a):
    global buf
    buf+=b'\0'*(-len(buf)%4); p=len(buf); buf+=a.tobytes(); return p
for n in NAMEN:
    if not os.path.exists(D+n+'.npz'): print('fehlt',n); continue
    q=np.load(D+n+'.npz'); v=q['v']; lo=v.min(0); w=float((v.max(0)-lo).max()); F=q['f']; kr=0
    if n in('h','v'):  # crumbs first, so the closed praline can show them alone
        e=np.cumsum(q['stk']); a=e-q['stk']; gross=[t.startswith(('schale','fuellung')) for t in q['teile']]; F=np.concatenate([F[x:y] for g in(False,True) for x,y,k in zip(a,e,gross) if k==g]); kr=int(sum(c for c,k in zip(q['stk'],gross) if not k))*3
    f=F.ravel(); nn=q['n']/np.maximum(np.linalg.norm(q['n'],axis=1)[:,None],1e-9)
    e=dict(n=len(v),i=len(f),lo=[round(float(x),5) for x in lo],w=round(w,5),kr=kr); e['v']=an(np.c_[np.round((v-lo)/w*65535),np.zeros(len(v))].astype(np.uint16)); e['nn']=an(np.c_[np.round(nn*127),np.zeros(len(v))].astype(np.int8)); e['uv']=an(np.round(np.clip(q['uv'],0,1)*65535).astype(np.uint16)); e['f']=an(f.astype(np.uint16 if len(v)<65536 else np.uint32)); e['k']=2 if len(v)<65536 else 4
    if n=='splitter': e['teil']=q['teil'].tolist()
    idx[n]=e
    if n=='splitter' or not os.path.exists(D+n+'_ao.png'): continue
    Image.open(D+n+'_farbe.png').convert('RGB').save(f'{Z}m/{n}_f.webp',quality=86,method=6); Image.open(D+n+'_normal.png').convert('RGB').save(f'{Z}m/{n}_n.avif',quality=78,subsampling='4:4:4',speed=5)
    r=Image.open(D+n+'_rau.png').convert('L'); a=Image.open(D+n+'_ao.png').convert('L').resize(r.size,Image.BICUBIC); Image.merge('RGB',(a,r,r)).save(f'{Z}m/{n}_r.webp',quality=82,method=6)
# the line along which the shell breaks (same formula as F in lib.bruch): height field over x and z, so the crack can grow on the whole praline
import sys; sys.path.insert(0,'film'); from lib import vn,fbm
RN=192; RW=1.4; gx,gz=np.meshgrid(np.linspace(-RW,RW,RN),np.linspace(-RW,RW,RN)); Q=np.stack([gx,gz,gx*0],-1); sd=4; B=.045*vn(Q*1.4+sd)+.040*fbm(Q*2.6,4,sd+1,.55)+.010*fbm(Q*13,2,sd+2); bruch=dict(n=RN,w=RW,p=an(np.round(B*1e5).astype(np.int16)))
open(Z+'m/netze.bin','wb').write(buf); shutil.copy(D+'lut.bin',Z+'m/lut.bin')
A,E=66,124; info=json.load(open('film/bau.json'))['P'][0]; tiefe=[-3.5,2.6,-1.6,1.4,-5.5,3.4]; S={'bruch':bruch,'netze':idx,'ab':A,'je':40}
for art,pf in(('quer','film/pose40.json'),('hoch','film/pose40h.json')):
    J=json.load(open(pf)); r=J['ruhe'][0]; H=art=='hoch'; T=[]
    for j,(o,x,z,y,k,ro) in enumerate(info['zu']):  # same placing rule as film_blocking.py
        if H: X=x*r['s']*.62; Y=z*1.25; zz=-abs(tiefe[j]); k*=.8
        else:
            X=x*r['s']; Y=z; zz=tiefe[j]
            if x<.4: zz=-abs(zz); X*=.88
            else: X*=.74; zz=min(zz,1.2)
            if zz>0: Y*=1.12; X*=1.03
        q=1-zz/r['d']; T.append([[round(c*r['spread'],4) for c in(X*q,-zz,Y*q)],round(k*(.90+.10*q),4),ro])
    f=J['f'][A:E+1]; sp=json.load(open(f'final/{art}_spur.json')); w=sp['worte'][1]
    S[art]=dict(ort=r['ort'],zu=T,kam=[x['kam'] for x in f],root=[x['p'][0]['root'] for x in f],wort=w,breite=sp['breite'][1],persp=sp['persp'],mitte={k:x for k,x in sp['mitte'].items() if A<=int(k)<=A+16})
    json.dump([base64.b64encode(open(f'film/{art}_w/{i:03d}.webp','rb').read()).decode() for i in range(A,E+1)],open(f'{Z}film_{art}.json','w'))
json.dump(S,open(Z+'szene.json','w'),separators=(',',':')); print({n:(e['n'],e['i']//3) for n,e in idx.items()}); [print(os.path.getsize(p)>>10,'KB',p) for p in sorted(glob.glob(Z+'m/*')+[Z+'szene.json'])]
