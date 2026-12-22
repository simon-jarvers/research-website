from zutaten import *
import sys
n,W_,spp,th=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); s=reset(); s.render.threads_mode='FIXED'; s.render.threads=th; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'
M=materials(); Z=zmats(); world((.55,.55,.55),.42)
FARBE=dict(himbeer='#f4708a',maracuja='#ffcb45',kaffee='#d8ae8a',lebkuchen='#f08048',nougat='#f6cb9c',mandel='#f8c6cb',pistazie='#c3d68c'); durchlicht(lin(FARBE[n])); licht(1.3)
if len(sys.argv)>5: # whole piece on the table with its shadow
    g=backdrop((.8,.8,.8)); g.is_shadow_catcher=True; z={'mandel':.34,'pistazie':.55}.get(n,1.0); a,_,_=piece(n,M); a.location=(0,0,z); a.rotation_euler=(0,0,.35 if z<.9 else .2); camera((0,-17,7.5),(0,0,.98 if z>.9 else .5),165,9,18); render(f'g_{n}.png',W_,W_,spp); sys.exit()
r,H,V=piece(n,M,True); r.rotation_euler=(.2,0,.06); H.location=(-1.0,.05,.22); H.rotation_euler=(0,-.04,.08); V.location=(1.18,-.35,-.30); V.rotation_euler=(-.06,.12,2.92)
if n in('mandel','pistazie'): H.location=(-1.02,.05,.42); V.location=(.98,-.35,-.52)
# x, z, y, scale, rotation; near ones (y<0) and far ones fall out of focus
A={'himbeer':lambda:[(himbeere(Z,1),-2.75,1.25,-.6,1.,(.6,.4,0)),(himbeere(Z,2),2.75,1.35,.6,1.05,(2.1,.5,.4)),(himbeere(Z,3),-2.3,-1.55,.2,.85,(-1.2,.7,0)),(himbeere(Z,4),2.95,-1.6,-1.6,.95,(1.2,-.6,1)),(himbeere(Z,5),.75,1.95,3.5,.9,(.2,1,0)),(frieren(Z,M,1),.05,-1.75,-.5,1.1,(1,0,0)),(frieren(Z,M,2),-1.35,1.95,.3,.9,(0,1,2)),(frieren(Z,M,3),1.5,-1.85,.4,.7,(2,1,0))],
'maracuja':lambda:[(maracuja(Z,1),-2.7,1.2,-.3,1.05,(1.15,.25,0)),(maracuja(Z,2),2.75,1.3,.5,1.1,(1.0,-.45,.6)),(maracuja(Z,3),-2.35,-1.6,.3,.9,(2.5,.5,0)),(maracuja(Z,4),2.9,-1.65,-1.2,.95,(.9,.55,1)),(passionsfrucht(Z,2),.55,1.62,3.6,1.12,(.75,.35,.3))]+[(kristalle(Z,M,k),x,z,y,1.,(k,k*2,k*.7)) for k,(x,z,y) in enumerate([(.1,-1.7,0),(.6,-1.95,.4),(-.6,-1.9,-.6),(-.30,1.62,0),(-1.35,1.95,.6),(1.75,1.55,-.4)])],
'kaffee':lambda:[(spritzer(Z,3),.10,.05,1.5,1.12,(0,0,0)),(spritzer(Z,1),-1.25,1.66,.8,.72,(0,-.05,.1)),(spritzer(Z,2),1.55,-1.72,.8,.72,(0,-.10,0)),(bohne(Z,1),-2.75,1.05,-.4,1.15,(.9,.3,.5)),(bohne(Z,2),2.85,.95,-.2,1.1,(1.2,-.5,-.4)),(bohne(Z,3),-2.75,-1.05,.3,1.0,(2.7,.4,.8)),(bohne(Z,1),2.95,-1.5,-1.5,1.1,(1.4,.9,.2)),(bohne(Z,2),2.05,1.85,1.5,.85,(1.8,.2,1.4)),(bohne(Z,3),-1.55,-1.85,.2,.9,(1.0,1.2,0))],
'lebkuchen':lambda:[(zimt(Z,1),-2.55,1.35,.2,.74,(.25,.95,.2)),(zimt(Z,2),-2.45,-1.50,.6,.66,(.1,-1.05,.3)),(zeste(Z,1),2.75,1.25,.2,1.15,(.5,.5,0)),(zeste(Z,4),2.75,-1.6,-.9,.95,(1.2,-.7,.5)),(vanille(Z,1),.75,1.85,1.0,.85,(0,-.12,.2)),(vanille(Z,2),.1,-1.85,-.2,.8,(.4,.10,-.1))],
'nougat':lambda:[(haselschale(Z,1),-2.7,1.2,-.2,1.05,(.65,.1,.35)),(haselkern(Z,1),2.7,1.35,.2,1.1,(.7,.6,0)),(haselschale(Z,4,False),2.95,-1.5,-.9,.95,(.9,-.5,0)),(halbnuss(Z,2),-2.5,-1.5,0,1.1,(.3,.3,2.9)),(haselkern(Z,5,True),.5,1.95,2.5,1.,(.5,.7,0)),(haselschale(Z,7),.95,-1.95,1.2,.8,(.4,.5,-.4))],
'mandel':lambda:[(mandeln(Z,M,1),-2.7,1.5,-.2,1.05,(.8,.5,.4)),(mandeln(Z,M,2),2.7,1.35,.2,1.1,(1.2,-.6,.2)),(mandeln(Z,M,3),-2.6,-1.5,.4,.95,(.3,-.7,1)),(mandeln(Z,M,4),2.95,-1.6,-1.4,1.,(2.,.6,0)),(mandeln(Z,M,5),.6,1.9,2.6,1.,(1.,.3,.5)),(mandeln(Z,M,6),-.7,-1.85,.4,.85,(1.6,1.,0))],
'pistazie':lambda:[(pistschale(Z,1),-2.7,1.45,-.2,1.05,(.7,.3,.4)),(pistschale(Z,3),2.75,1.4,.2,1.1,(1.7,.5,-.3)),(pistkern(Z,2),-2.5,-1.4,.2,1.1,(.8,.6,.2)),(pistschale(Z,5),2.95,-1.65,-1.2,.95,(1.1,-.6,.5)),(pistkern(Z,4),.55,1.85,1.8,1.05,(.3,-.5,0)),(pistkern(Z,6),-.75,-1.75,-.2,.9,(1.4,.4,1)),(pistkern(Z,7),1.25,-1.95,1.,.9,(.2,1.,.4))]}[n]()
for o,x,z,y,k,ro in A: o.location=(x,y,z); o.scale=(k,)*3; o.rotation_euler=ro
camera((0,-17,.9),(.03,0,0),79,2.6,16.9); render(f's_{n}.png',W_,W_*2//3,spp)
