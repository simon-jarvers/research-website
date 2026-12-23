# bash live/fuell.sh: all seven open pralines on a phone, and the numbers' textures
node live/lupe.js klein 2.5:0:60:390:400,3.5:0:60:390:400,4.5:0:60:390:400,5.5:0:60:390:400 live/fa & node live/lupe.js klein 6.5:0:60:390:400,7.5:0:60:390:400,8.5:0:60:390:400 live/fb & wait
bl/bin/python -c "
from PIL import Image
S=Image.new('RGB',(1960,1010),'white')
for i,f in enumerate(['fa_0','fa_1','fa_2','fa_3','fb_0','fb_1','fb_2']): S.paste(Image.open(f'live/{f}.png').convert('RGB').resize((486,498)),(i%4*490,i//4*504))
S.save('live/$1.png')"
