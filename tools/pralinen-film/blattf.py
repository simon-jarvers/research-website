"""python blattf.py <dir> <out.png> <cols> <width> NNN#colour ...: cleaned contact sheet of final frames"""
import sys,os; from PIL import Image; import feinbild as F; from multiprocessing import Pool
d,o,c,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); L=[x.split('#') for x in sys.argv[5:]]
def e(x):
    n=int(x[0]); b=F.bild(f'{d}/{n:03d}.png',34<=n<=391); g=Image.new('RGBA',b.size,'#'+x[1]); g.alpha_composite(b); return g.convert('RGB').resize((w,w*b.height//b.width),3)
if __name__=='__main__':
    with Pool(2) as p: I=p.map(e,L)
    h=I[0].height; S=Image.new('RGB',(c*(w+4),-(-len(I)//c)*(h+4)),'white')
    for i,g in enumerate(I): S.paste(g,(i%c*(w+4),i//c*(h+4)))
    S.save(o)
