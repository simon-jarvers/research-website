# bash live/vgl2.sh "<t,…>" <WxH[m]> <name> [film]: live pictures, below them the film's pictures at the same moments
rm -f live/v_$3_*.png; timeout 100 node live/probe2.js $2 $1 live/v_$3 | cut -c1-700; bl/bin/python - "$1" $2 $3 $4 <<'P'
import sys; from PIL import Image
T=[float(x) for x in sys.argv[1].split(',')]; I=[Image.open(f'live/v_{sys.argv[3]}_{t:.3f}.png').convert('RGB') for t in T]; w=min(640,1900//len(I)); h=w*I[0].height//I[0].width; f=len(sys.argv)>4; S=Image.new('RGB',(len(I)*(w+3),(h+3)*(1+f)),'white')
for i,(t,m) in enumerate(zip(T,I)):
    S.paste(m.resize((w,h),3),(i*(w+3),0))
    if f:
        q=Image.open(f"film/{'hoch' if h>w else 'quer'}/{min(426,round(t*40)):03d}.png").convert('RGBA').resize((w,h) if h<w else (w,2*w),3); g=Image.new('RGB',(w,h),m.getpixel((6,m.height//2))); g.paste(q,(0,0),q); S.paste(g,(i*(w+3),h+3))
S.save(f'live/v_{sys.argv[3]}.png')
P
