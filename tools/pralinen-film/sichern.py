"""python sichern.py <png dir> <name>: raw frames as a few animated WebP files (backup), 64 frames each, plus a list of their numbers"""
import sys,os,glob,json; from PIL import Image; from multiprocessing import Pool
d,n=sys.argv[1:3]; os.makedirs('sicher',exist_ok=True); F=sorted(glob.glob(d+'/*.png')); G={}
for f in F: G.setdefault(int(os.path.basename(f)[:-4])//64,[]).append(f)
def pack(k):
    I=[Image.open(f).convert('RGBA') for f in G[k]]; z=f'sicher/{n}_{k}.webp'; I[0].save(z,save_all=True,append_images=I[1:],duration=40,quality=90,alpha_quality=95,method=1); m=Image.open(z).n_frames; return z,len(I),m,os.path.getsize(z)>>10
if __name__=='__main__':
    with Pool(3) as p:
        for r in p.imap(pack,sorted(G)): print(*r,'OK' if r[1]==r[2] else 'MISSING FRAMES',flush=True)
    json.dump({k:[os.path.basename(f)[:-4] for f in G[k]] for k in G},open(f'sicher/{n}.json','w'))
