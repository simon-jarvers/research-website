# how deep any two pieces in the bag cut into each other, on the real shapes: python t_beruehr.py pose.json frame
from stuecke import *
import sys,json
from mathutils import Quaternion,Matrix,Vector
from mathutils.bvhtree import BVHTree
d=json.load(open(sys.argv[1]))['f'][int(sys.argv[2])]; N=['lebkuchen','maracuja','kaffee','himbeer','nougat','mandel','pistazie']; reset(); T=[]
for n,p in zip(N,d['p']):
    if not p['da']: continue
    a=p['root']; m=Matrix.LocRotScale(Vector((a[0],-a[2],a[1])),Quaternion((a[6],a[3],-a[5],a[4])),None); T.append((n,m,body(KIND.get(n,'kugel'),SEED[n])))
for n,m,me in T:
    V=[m@v.co for v in me.vertices][::7]; print(n,'lowest',round(min(v.z for v in V),2))
    for k,m2,me2 in T:
        if k<=n: continue
        b=BVHTree.FromPolygons([m2@v.co for v in me2.vertices],[q.vertices[:] for q in me2.polygons]); t=9
        for v in V:
            h=b.find_nearest(v); s=(v-h[0]).dot(h[1]); t=min(t,s)
        if t<.12: print('  ',k,'gap' if t>0 else 'overlap',round(abs(t),3))
