"""python webpv.py <png dir> <out dir>: cleaned transparent WebP frames (grainy half-transparent film gets smoothed)"""
import sys,os,glob,importlib.util
sp=importlib.util.spec_from_file_location('packen',os.path.join(os.path.dirname(os.path.abspath(__file__)),'seite/packen.py')); A=sys.argv[:]; sys.argv=['',A[1],A[2]]; m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
from multiprocessing import Pool
def eins(f): z=f"{A[2]}/{os.path.basename(f)[:-4]}.webp"; m.bild(f).save(z,quality=80,alpha_quality=85,method=4); return os.path.getsize(z)
if __name__=='__main__':
    os.makedirs(A[2],exist_ok=True)
    with Pool(4) as p: g=p.map(eins,sorted(glob.glob(A[1]+'/*.png')))
    print(len(g),'frames',sum(g)//1024,'KB')
