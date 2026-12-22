from stuecke import *
import sys, os; os.makedirs('seq',exist_ok=True)
n,k,K,F=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),79
s=reset(); s.render.threads_mode='FIXED'; s.render.threads=1; s.render.film_transparent=True; s.render.use_persistent_data=True; s.render.image_settings.color_mode='RGBA'; M=materials(); world((.55,.55,.55),.45)
area((-9,-6,8),(0,0,0),8,2700,(1,.975,.94),8); area((9,-5,5),(0,0,0),5,650,(.9,.95,1)); area((0,-14,3),(0,0,0),8,600); area((3,8,5),(0,0,0),5,900)
r,H,V=piece(n,M,True); camera((0,-17,2.6),(0,0,.12),112)
S=lambda a,b,x:float(sm(a,b,x))
for f in range(k,F,K):
    u=f/(F-1); sp=S(.28,.45,u); d=S(.36,1,u); r.rotation_euler=(.42-.2*S(.1,.5,u),0,-1.5*(1-S(0,.42,u))+.10)
    H.location=(-.72*d,.1*sp,.16*d); H.rotation_euler=(0,0,.10*d)
    V.location=(.35*math.sin(d*math.pi)+1.36*d,-.32*sp-.8*math.sin(d*math.pi),-.50*d); V.rotation_euler=(-.10*d,.28*d,2.85*d)
    render(f'seq/{f:03d}.png',900,700,28)
