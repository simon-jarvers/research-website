# bash live/nah.sh <t> <x,y,w,h as fractions> : close-up live (left) and film (right)
timeout 60 node live/probe2.js 1600x900 $1 live/n | cut -c1-300 | grep -v GPU; bl/bin/python - $1 $2 <<'P'
import sys; from PIL import Image
t=float(sys.argv[1]); a,b,c,d=map(float,sys.argv[2].split(',')); m=Image.open(f'live/n_{t:.3f}.png').convert('RGB'); q=Image.open(f'film/quer/{round(t*40):03d}.png').convert('RGBA').resize(m.size,3); g=Image.new('RGB',m.size,(169,205,242)); g.paste(q,(0,0),q); W,H=m.size; B=(int(a*W),int(b*H),int((a+c)*W),int((b+d)*H)); S=Image.new('RGB',(2*(B[2]-B[0])+4,B[3]-B[1])); S.paste(m.crop(B),(0,0)); S.paste(g.crop(B),(B[2]-B[0]+4,0)); S.save('live/n.png')
P
