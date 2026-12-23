"""python packe.py <png dir> <out dir> <name> [quality]: cleaned WebP frames in a few packs, coarse ones first, plus <name>.json with [pack, start, length] per frame"""
import sys,io,os,json,glob; import feinbild as F; from multiprocessing import Pool
d,out,name=sys.argv[1:4]; Q=int(sys.argv[4]) if len(sys.argv)>4 else 74; N=427
def eins(n):  # finished WebPs are kept in <png dir>_w, so this can be stopped and started again
    f=f'{d}/{n:03d}.png'; z=f'{d}_w/{n:03d}.webp'
    if not os.path.exists(f): return n,b''
    if not os.path.exists(z): F.bild(f,34<=n<=391).save(z+'.x','WEBP',quality=Q,alpha_quality=80,method=4); os.rename(z+'.x',z)
    return n,open(z,'rb').read()
if __name__=='__main__':
    os.makedirs(d+'_w',exist_ok=True)
    with Pool(3) as p: B=dict(p.imap_unordered(eins,range(N),4))
    R=[n for r in([0],[4],[2,6],[1,3,5,7]) for n in range(N) if n%8 in r]; idx=[None]*N; P=[]; buf=b''
    for f in glob.glob(f'{out}/{name}*.bin'): os.remove(f)
    for i,n in enumerate(R):
        if B[n]: idx[n]=[len(P),len(buf),len(B[n])]; buf+=B[n]
        if len(buf)>900_000 or i==N-1: open(f'{out}/{name}{len(P):02d}.bin','wb').write(buf); P.append(len(buf)); buf=b''
    json.dump({'packs':len(P),'f':idx},open(f'{out}/{name}.json','w'),separators=(',',':')); print(name,sum(1 for x in idx if x),'frames',len(P),'packs',sum(P)>>10,'KB')
