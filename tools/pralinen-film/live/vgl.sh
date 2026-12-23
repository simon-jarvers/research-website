# bash live/vgl.sh "<t,…>" [size] [1]: live above, film below
T=$1; G=${2:-1280x720}; rm -f live/p_[af]_*.png; timeout 60 node live/probe.js $G $T live/p_a $3 & timeout 60 node live/probe.js $G $T live/p_f film & wait
bl/bin/python - <<'P'
from PIL import Image
import glob
A=sorted(glob.glob('live/p_a_*.png')); I=[[Image.open(f.replace('p_a',k)).convert('RGB') for f in A] for k in('p_a','p_f')]; w=max(300,1900//len(A)); h=w*I[0][0].height//I[0][0].width; S=Image.new('RGB',(len(A)*(w+4),2*h+4),'white')
[S.paste(m.resize((w,h),3),(i*(w+4),j*(h+4))) for j,L in enumerate(I) for i,m in enumerate(L)]; S.save('live/p.png')
P
