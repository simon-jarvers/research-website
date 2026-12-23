# bash live/reihe.sh "<t,…>" <cols> [size]: strip of live pictures
rm -f live/r_*.png; timeout 80 node live/probe.js ${3:-960x540} $1 live/r | cut -c1-300; bl/bin/python - $2 <<'P'
from PIL import Image; import glob,sys
F=sorted(glob.glob('live/r_*.png')); c=int(sys.argv[1]); I=[Image.open(f).convert('RGB') for f in F]; W=I[0].width; H=I[0].height
if W>H: I=[m.crop((0,0,W*6//10,H)) for m in I]
w=1900//c; h=w*I[0].height//I[0].width; S=Image.new('RGB',(c*(w+3),-(-len(I)//c)*(h+3)),'white'); [S.paste(m.resize((w,h),3),(i%c*(w+3),i//c*(h+3))) for i,m in enumerate(I)]; S.save('live/r.png')
P
