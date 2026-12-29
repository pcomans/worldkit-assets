"""Island works • metres • Blender 5.3
Choose a DESIGN below. Edit its dimensions in the list of designs to build
a related model. Run from the Text Editor to add a new collection with four
distance levels plus collision. The packed files carry the full finishes.
"""
DESIGN = 'brick-link-south'

import bpy
from math import *
from mathutils import Vector
from collections import defaultdict

def tower():
 if DESIGN == 'boarded-row': return row(30.6,9,4,6.44,True)
 if DESIGN == 'gateview-carports': return carports()
 if DESIGN == 'gateview-court': return stagger()
 if DESIGN == 'sturgeon-court': return court('metal_sheet.6')
 if DESIGN == 'flounder-court': return court('metal_sheet.4')
 if DESIGN == 'keppler-court': return row(42.9,10.7,6,6.68,False)
 if DESIGN == 'brick-link-south': return bridge(7.4,3.37,5.61,13.51)
 if DESIGN == 'brick-link-north': return bridge(7.54,3.16,5.32,12.91)
 if DESIGN == 'varney-red': return shed(12,7.08,5.01,1.02,RED,1)
 if DESIGN == 'varney-tan': return shed(5.16,7.12,3.79,.65,TAN,1)
 if DESIGN == 'varney-green': return shed(9.36,7.27,4.71,0,GREEN,-1)
 if DESIGN == 'waterfront-enclosure': return cabinet(3.7,4.3,3.22,False)
 if DESIGN == 'island-yard-store': return cabinet(2.48,6.1,2.85,True)
 if DESIGN == 'island-box-tank': return casing()
 if DESIGN == 'island-saddle-tank': return vessel()
 if DESIGN == 'linked-clarifiers': return linked()
 if DESIGN == 'raised-pump-cabin': return cabin()
 if DESIGN == 'radial-clarifier': return low()
 if DESIGN == 'east-filter-cells': return filters(31.39,12.98,8,2.64)
 if DESIGN == 'west-filter-cells': return filters(28.21,9.58,5,2.76)
 if DESIGN == 'spiral-digester': return tall()
 if DESIGN == 'aeration-deck': return platform()
 if DESIGN == 'twin-process-hall': return process()
 if DESIGN == 'stepped-process-hall': return stepped()
 raise ValueError('Choose a design listed above')

pal={
 'brick.0': {'colour': '#c46a3a', 'roughness': 0.9, 'metallic': 0},
 'brick.1': {'colour': '#96664f', 'roughness': 0.9, 'metallic': 0},
 'brick.3': {'colour': '#775f50', 'roughness': 0.9, 'metallic': 0},
 'brick.4': {'colour': '#c8ae94', 'roughness': 0.9, 'metallic': 0},
 'brick.5': {'colour': '#f2f0eb', 'roughness': 0.9, 'metallic': 0},
 'brick.6': {'colour': '#3a3d40', 'roughness': 0.9, 'metallic': 0},
 'brick.7': {'colour': '#e4dcca', 'roughness': 0.9, 'metallic': 0},
 'brick.8': {'colour': '#bfc0bd', 'roughness': 0.9, 'metallic': 0},
 'brick.10': {'colour': '#2b3a52', 'roughness': 0.9, 'metallic': 0},
 'brick.11': {'colour': '#998c82', 'roughness': 0.9, 'metallic': 0},
 'brick.12': {'colour': '#8c8f91', 'roughness': 0.9, 'metallic': 0},
 'brick.13': {'colour': '#1c1c1e', 'roughness': 0.9, 'metallic': 0},
 'brick.14': {'colour': '#8f9882', 'roughness': 0.9, 'metallic': 0},
 'painted_smooth.0': {'colour': '#f2f0eb', 'roughness': 0.85, 'metallic': 0},
 'painted_smooth.1': {'colour': '#e4dcca', 'roughness': 0.85, 'metallic': 0},
 'painted_smooth.2': {'colour': '#d3c8b8', 'roughness': 0.85, 'metallic': 0},
 'painted_smooth.3': {'colour': '#c2a888', 'roughness': 0.85, 'metallic': 0},
 'painted_smooth.4': {'colour': '#bfc0bd', 'roughness': 0.85, 'metallic': 0},
 'painted_smooth.5': {'colour': '#8c8f91', 'roughness': 0.85, 'metallic': 0},
 'painted_smooth.6': {'colour': '#3a3d40', 'roughness': 0.85, 'metallic': 0},
 'painted_smooth.7': {'colour': '#8a5048', 'roughness': 0.85, 'metallic': 0},
 'painted_smooth.8': {'colour': '#2b3a52', 'roughness': 0.85, 'metallic': 0},
 'painted_smooth.9': {'colour': '#8f9882', 'roughness': 0.85, 'metallic': 0},
 'painted_smooth.10': {'colour': '#998c82', 'roughness': 0.85, 'metallic': 0},
 'painted_smooth.11': {'colour': '#1c1c1e', 'roughness': 0.85, 'metallic': 0},
 'painted_smooth.12': {'colour': '#6f5747', 'roughness': 0.85, 'metallic': 0},
 'painted_smooth.13': {'colour': '#c46a3a', 'roughness': 0.85, 'metallic': 0},
 'concrete_block.0': {'colour': '#f2f0eb', 'roughness': 0.9, 'metallic': 0},
 'concrete_block.1': {'colour': '#bfc0bd', 'roughness': 0.9, 'metallic': 0},
 'concrete_block.2': {'colour': '#8c8f91', 'roughness': 0.9, 'metallic': 0},
 'concrete_block.3': {'colour': '#e4dcca', 'roughness': 0.9, 'metallic': 0},
 'concrete_block.4': {'colour': '#d3c8b8', 'roughness': 0.9, 'metallic': 0},
 'concrete_block.5': {'colour': '#c2a888', 'roughness': 0.9, 'metallic': 0},
 'concrete_block.6': {'colour': '#998c82', 'roughness': 0.9, 'metallic': 0},
 'concrete_block.7': {'colour': '#3a3d40', 'roughness': 0.9, 'metallic': 0},
 'concrete_block.8': {'colour': '#1c1c1e', 'roughness': 0.9, 'metallic': 0},
 'concrete_block.9': {'colour': '#8a5048', 'roughness': 0.9, 'metallic': 0},
 'concrete_block.10': {'colour': '#6f5747', 'roughness': 0.9, 'metallic': 0},
 'concrete_block.11': {'colour': '#c46a3a', 'roughness': 0.9, 'metallic': 0},
 'concrete_block.12': {'colour': '#2b3a52', 'roughness': 0.9, 'metallic': 0},
 'concrete_block.13': {'colour': '#8f9882', 'roughness': 0.9, 'metallic': 0},
 'wood_siding.0': {'colour': '#f2f0eb', 'roughness': 0.85, 'metallic': 0},
 'wood_siding.1': {'colour': '#e4dcca', 'roughness': 0.85, 'metallic': 0},
 'wood_siding.2': {'colour': '#d3c8b8', 'roughness': 0.85, 'metallic': 0},
 'wood_siding.3': {'colour': '#c2a888', 'roughness': 0.85, 'metallic': 0},
 'wood_siding.4': {'colour': '#bfc0bd', 'roughness': 0.85, 'metallic': 0},
 'wood_siding.5': {'colour': '#8f9882', 'roughness': 0.85, 'metallic': 0},
 'wood_siding.6': {'colour': '#2b3a52', 'roughness': 0.85, 'metallic': 0},
 'wood_siding.7': {'colour': '#8a5048', 'roughness': 0.85, 'metallic': 0},
 'wood_siding.8': {'colour': '#8c8f91', 'roughness': 0.85, 'metallic': 0},
 'wood_siding.9': {'colour': '#3a3d40', 'roughness': 0.85, 'metallic': 0},
 'wood_siding.10': {'colour': '#998c82', 'roughness': 0.85, 'metallic': 0},
 'wood_siding.11': {'colour': '#1c1c1e', 'roughness': 0.85, 'metallic': 0},
 'wood_siding.12': {'colour': '#6f5747', 'roughness': 0.85, 'metallic': 0},
 'wood_siding.13': {'colour': '#c46a3a', 'roughness': 0.85, 'metallic': 0},
 'metal_sheet.0': {'colour': '#f2f0eb', 'roughness': 0.5, 'metallic': 0},
 'metal_sheet.1': {'colour': '#bfc0bd', 'roughness': 0.5, 'metallic': 0},
 'metal_sheet.2': {'colour': '#8c8f91', 'roughness': 0.5, 'metallic': 0},
 'metal_sheet.3': {'colour': '#3a3d40', 'roughness': 0.5, 'metallic': 0},
 'metal_sheet.4': {'colour': '#e4dcca', 'roughness': 0.5, 'metallic': 0},
 'metal_sheet.5': {'colour': '#d3c8b8', 'roughness': 0.5, 'metallic': 0},
 'metal_sheet.6': {'colour': '#c2a888', 'roughness': 0.5, 'metallic': 0},
 'metal_sheet.7': {'colour': '#998c82', 'roughness': 0.5, 'metallic': 0},
 'metal_sheet.8': {'colour': '#1c1c1e', 'roughness': 0.5, 'metallic': 0},
 'metal_sheet.9': {'colour': '#8a5048', 'roughness': 0.5, 'metallic': 0},
 'metal_sheet.10': {'colour': '#6f5747', 'roughness': 0.5, 'metallic': 0},
 'metal_sheet.11': {'colour': '#c46a3a', 'roughness': 0.5, 'metallic': 0},
 'metal_sheet.12': {'colour': '#2b3a52', 'roughness': 0.5, 'metallic': 0},
 'metal_sheet.13': {'colour': '#8f9882', 'roughness': 0.5, 'metallic': 0},
 'glass.0': {'colour': '#3b464c', 'roughness': 0.1, 'metallic': 0},
 'glass.1': {'colour': '#3f6f73', 'roughness': 0.1, 'metallic': 0},
 'glass.2': {'colour': '#1f2428', 'roughness': 0.1, 'metallic': 0},
 'glass.3': {'colour': '#6a5638', 'roughness': 0.1, 'metallic': 0},
 'glass.4': {'colour': '#8fa3ad', 'roughness': 0.05, 'metallic': 0.8},
 'glass.5': {'colour': '#62666a', 'roughness': 0.1, 'metallic': 0},
 'glass.6': {'colour': '#dceef2', 'roughness': 0.05, 'metallic': 0},
 'glass.7': {'colour': '#1f3d8a', 'roughness': 0.1, 'metallic': 0},
 'glass.8': {'colour': '#365f81', 'roughness': 0.1, 'metallic': 0},
 'glass.9': {'colour': '#303f59', 'roughness': 0.1, 'metallic': 0},
 'roof_membrane.0': {'colour': '#f2f0eb', 'roughness': 0.82, 'metallic': 0},
 'roof_membrane.1': {'colour': '#bfc0bd', 'roughness': 0.82, 'metallic': 0},
 'roof_membrane.2': {'colour': '#85888a', 'roughness': 0.82, 'metallic': 0},
 'roof_membrane.3': {'colour': '#3a3d40', 'roughness': 0.82, 'metallic': 0},
 'roof_membrane.4': {'colour': '#c19a6b', 'roughness': 0.82, 'metallic': 0},
 'roof_membrane.5': {'colour': '#c46a3a', 'roughness': 0.82, 'metallic': 0},
 'roof_membrane.6': {'colour': '#5e7a5a', 'roughness': 0.82, 'metallic': 0},
 'roof_shingle.0': {'colour': '#f2f0eb', 'roughness': 0.92, 'metallic': 0},
 'roof_shingle.1': {'colour': '#bfc0bd', 'roughness': 0.92, 'metallic': 0},
 'roof_shingle.2': {'colour': '#85888a', 'roughness': 0.92, 'metallic': 0},
 'roof_shingle.3': {'colour': '#3a3d40', 'roughness': 0.92, 'metallic': 0},
 'roof_shingle.4': {'colour': '#c19a6b', 'roughness': 0.92, 'metallic': 0},
 'roof_shingle.5': {'colour': '#c46a3a', 'roughness': 0.92, 'metallic': 0},
 'roof_shingle.6': {'colour': '#5e7a5a', 'roughness': 0.92, 'metallic': 0},
 'roof_membrane.7': {'colour': '#6b4a35', 'roughness': 0.82, 'metallic': 0},
 'roof_shingle.7': {'colour': '#6b4a35', 'roughness': 0.92, 'metallic': 0},
 'brick.15': {'colour': '#8599ab', 'roughness': 0.9, 'metallic': 0},
 'painted_smooth.14': {'colour': '#8599ab', 'roughness': 0.85, 'metallic': 0},
 'concrete_block.14': {'colour': '#8599ab', 'roughness': 0.9, 'metallic': 0},
 'wood_siding.14': {'colour': '#8599ab', 'roughness': 0.85, 'metallic': 0},
 'wood_siding.15': {'colour': '#d6c394', 'roughness': 0.85, 'metallic': 0},
 'wood_siding.16': {'colour': '#c88e88', 'roughness': 0.85, 'metallic': 0},
 'wood_siding.17': {'colour': '#a7b7c9', 'roughness': 0.85, 'metallic': 0},
 'wood_siding.18': {'colour': '#a1987c', 'roughness': 0.85, 'metallic': 0},
 'metal_sheet.14': {'colour': '#8599ab', 'roughness': 0.5, 'metallic': 0},
 'metal_sheet.16': {'colour': '#a4aaa9', 'roughness': 0.5, 'metallic': 0},
 'metal_sheet.17': {'colour': '#898b8c', 'roughness': 0.52, 'metallic': 0},
 'metal_sheet.15': {'colour': '#e9e8e3', 'roughness': 0.42, 'metallic': 0},
 'painted_smooth.15': {'colour': '#5a2e3a', 'roughness': 0.85, 'metallic': 0},
 'painted_smooth.16': {'colour': '#b08040', 'roughness': 0.85, 'metallic': 0},
 'painted_smooth.17': {'colour': '#2f5650', 'roughness': 0.85, 'metallic': 0},
 'roof_shingle.8': {'colour': '#8c7066', 'roughness': 0.92, 'metallic': 0},
 'painted_smooth.18': {'colour': '#d7d6cb', 'roughness': 0.84, 'metallic': 0},
 'painted_smooth.19': {'colour': '#b7a274', 'roughness': 0.85, 'metallic': 0},
 'painted_smooth.20': {'colour': '#7b1d1f', 'roughness': 0.85, 'metallic': 0},
 'painted_smooth.21': {'colour': '#3678af', 'roughness': 0.5, 'metallic': 0},
 'painted_smooth.22': {'colour': '#ba3047', 'roughness': 0.9, 'metallic': 0},
 'painted_smooth.23': {'colour': '#dfb298', 'roughness': 0.9, 'metallic': 0},
 'painted_smooth.24': {'colour': '#a7b7c9', 'roughness': 0.8, 'metallic': 0},
 'metal_sheet.18': {'colour': '#a88652', 'roughness': 0.48, 'metallic': 0},
 'metal_sheet.19': {'colour': '#65654a', 'roughness': 0.54, 'metallic': 0},
 'metal_sheet.20': {'colour': '#96999a', 'roughness': 0.51, 'metallic': 0},
 'metal_sheet.21': {'colour': '#b6b29c', 'roughness': 0.52, 'metallic': 0},
 'metal_sheet.22': {'colour': '#212933', 'roughness': 0.29, 'metallic': 0},
 'metal_sheet.23': {'colour': '#f1ab19', 'roughness': 0.39, 'metallic': 0},
 'metal_sheet.24': {'colour': '#d62c21', 'roughness': 0.38, 'metallic': 0},
 'metal_sheet.25': {'colour': '#1858b3', 'roughness': 0.38, 'metallic': 0},
 'metal_sheet.26': {'colour': '#a9adaf', 'roughness': 0.43, 'metallic': 0},
 'metal_sheet.27': {'colour': '#e6a52b', 'roughness': 0.51, 'metallic': 0},
 'metal_sheet.28': {'colour': '#23569f', 'roughness': 0.51, 'metallic': 0},
 'metal_sheet.29': {'colour': '#7d9f8e', 'roughness': 0.68, 'metallic': 0},
 'metal_sheet.30': {'colour': '#4d3b2b', 'roughness': 0.42, 'metallic': 0},
 'brick.16': {'colour': '#cba77e', 'roughness': 0.9, 'metallic': 0},
 'brick.18': {'colour': '#b1967a', 'roughness': 0.9, 'metallic': 0},
 'brick.17': {'colour': '#80503f', 'roughness': 0.9, 'metallic': 0},
 'brick.19': {'colour': '#cdc2b0', 'roughness': 0.9, 'metallic': 0},
}
def frame(x,y,z):return x,y,z
def group(value):
 global name
 name=value
def material(key):
 m=bpy.data.materials.get(key)
 if m:return m
 s=pal[key]; m=bpy.data.materials.new(key);m.use_nodes=True
 m.diffuse_color=tuple((v/255.)**2.2 for v in bytes.fromhex(s['colour'][1:]))+(1.,)
 m.roughness=s['roughness'];m.metallic=s['metallic']
 node=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 node.inputs['Base Color'].default_value=m.diffuse_color;node.inputs['Metallic'].default_value=m.metallic;node.inputs['Roughness'].default_value=m.roughness
 return m
def put(m,v,f):
 a,b=mesh[name,m];i=len(a)
 # Assembly clearance at joints, avoiding welded panel end caps.
 lo=list(map(min,zip(*v)));hi=list(map(max,zip(*v)))
 # Shop tolerances leave a small reveal between individual panels and corner caps.
 scale=[1-min(.044,(.001+.003*((i//8*13+j*7+len(mesh)*17+sum(map(ord,m))*11+len(name)*5)%31)/30)/max(.001,b-a)) for j,(a,b) in enumerate(zip(lo,hi))]
 a.extend(frame(*(u+(x-u)*k for x,u,k in zip(p,[(a+b)*.5 for a,b in zip(lo,hi)],scale))) for p in v);b.extend(tuple(i+j for j in face) for face in f)
def loft(m,a,b):
 n=len(a)
 def inset(p,q):
  t=min(.012,.0015/max(.001,dist(p,q)))
  return tuple(x+(y-x)*t for x,y in zip(p,q))
 a,b=[inset(p,q) for p,q in zip(a,b)],[inset(q,p) for p,q in zip(a,b)]
 forward=(Vector(a[1])-Vector(a[0])).cross(Vector(a[-1])-Vector(a[0])).dot(Vector(b[0])-Vector(a[0]))>0
 faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 put(m,a+b,faces if forward else [t[::-1] for t in faces])
def plan(m,p,z,h):
 assert h>z,(name,m,z,h)
 loft(m,[(a,b,z) for a,b in p],[(a,b,h) for a,b in p])
def box(m,x,y,z,w,d,h):
 assert min(w,d,h)>0,(name,m,x,y,z,w,d,h)
 plan(m,[(x+i*w/2,y+j*d/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],z,z+h)
def span(m,x,X,y,Y,z,Z):box(m,(x+X)/2,(y+Y)/2,z,X-x,Y-y,Z-z)
def pipe(m,p,q,r,n=8,top=None):
 v=(Vector(q)-Vector(p)).normalized()
 u=v.cross(Vector((0,0,1)) if abs(v.z)<.93 else Vector((0,1,0))).normalized()
 w=v.cross(u);dirs=[u*cos(tau*i/n)+w*sin(tau*i/n) for i in range(n)]
 loft(m,[tuple(Vector(p)+r*b) for b in dirs],[tuple(Vector(q)+(top or r)*b) for b in dirs])
def post(m,x,y,z,Z,r,n=10):pipe(m,(x,y,z),(x,y,Z),r,n)

WHITE,AL,ZINC,IRON,CREAM,TAN,BLACK,RED,GREEN,NAVY,GOLD,OLIVE=['metal_sheet.'+str(i) for i in (0,1,20,3,4,6,8,9,13,12,27,19)]
CAST='concrete_block.1'
BASE='concrete_block.2'
IVORY='painted_smooth.0'
RUBBER='roof_membrane.3'
BRICK='brick.1'
DARK='glass.2'
WATER='glass.9'
def extrude(m,a,b,p):
 loft(m,[(a,y,z) for y,z in p],[(b,y,z) for y,z in p])
def along(m,a,b,z,w,h):
 x,y=a;X,Y=b
 dx,dy=X-x,Y-y;t=w*.5/hypot(dx,dy)
 plan(m,[(x+dy*t,y-dx*t),(X+dy*t,Y-dx*t),(X-dy*t,Y+dx*t),(x-dy*t,y+dx*t)],z,z+h)
def guard(a,b,z,m=ZINC):
 if L>1:return
 n=ceil(dist(a,b)/1.8)
 for h in (1.05,.52):
  pipe(m,(*a,z+h),(*b,z+h),.034,7)
 for i in range(n+1):
  x,y=(s+(e-s)*(i+.035)/(n+.07) for s,e in zip(a,b))
  post(m,x,y,z-.027,z+1.074,.033,7)
  if L==0:post(IRON,x,y,z-.015,z+.092,.062,8)
def ladder(x,y,z,h):
 if L>1:return
 for s in [-1,1]:
  post(ZINC,x+s*.29,y,z,h+.93,.041)
  for i in range(ceil((h-z)/1.48)):
   t=z+i*1.48+.18
   pipe(IRON,(x+s*.29,y,t),(x+s*.29,y+.33,t),.039)
 for j in range(int((h-z)/.295)):
  t=z+.22+j*.295
  pipe(AL,(x-.282,y,t),(x+.282,y,t),.022)
def sash(x,y,z,w,h,d,i,lofted=False,boarded=False):
 frame=IRON if lofted else IVORY
 box(frame,x,y+d*.035,z-.057,w+.129,.118,h+.127)
 if boarded:
  box('wood_siding.2',x,y+d*.112,z,w,.079,h)
  if L<2:
   for j in [-1,1]:
    box(CREAM,x+j*w*.21,y+d*.16,z+.024,.051,.044,h-.047)
    if not L:
     for u in [.084,h-.084]:pipe(IRON,(x+j*w*.21,y+d*.176,z+u),(x+j*w*.21,y+d*.196,z+u),.014,6)
  return
 box([DARK,'glass.1','glass.9','glass.6'][i%4],x,y+d*.099,z,w,.043,h)
 if L>=3:return
 box(CAST if lofted else WHITE,x,y+d*.116,z-.105,w+.21,.193,.112)
 n=2 if lofted or w<1.99 else 3
 for j in range(1,n):box(frame,x-w*.5+w*j/n,y+d*.135,z-.018,.043,.044,h+.045)
 if L>1:return
 for s in [-1,1]:box(frame,x+s*w*.5,y+d*.111,z-.032,.052,.084,h+.079)
 if lofted:
  for j in [1,2,3]:box(BLACK,x,y+d*.164,z+h*j/4,w+.054,.033,.051 if j==2 else .028)
 else:
  t=(.15,.65,.3,.89,.49)[i%5]*h
  box('painted_smooth.2',x,y+d*.151,z+h-t,w-.11,.024,t-.025)
  if L==0:
   for j in range(int(t/.075)):box(WHITE,x,y+d*.168,z+h-.048-.075*j,w-.138,.019,.012)
def door(x,y,z,d,m=NAVY):
 box(WHITE,x,y+d*.029,z,1.086,.136,2.167)
 box(m,x,y+d*.106,z+.017,.945,.066,2.063)
 if L>1:return
 box(AL,x,y+d*.15,z+.037,.902,.043,.132)
 box(IRON,x+.339,y+d*.148,z+.803,.109,.036,.239)
 pipe(ZINC,(x+.34,y+d*.167,z+.94),(x+.34,y+d*.239,z+.94),.039)
 box(IRON,x-.671,y+d*.117,z+1.76,.176,.212,.317)
 box(CREAM,x-.671,y+d*.229,z+1.808,.143,.046,.207)
 if not L:
  box(ZINC,x,y+d*.149,z+1.363,.284,.048,.08)
  box(BLACK,x,y+d*.181,z+1.38,.239,.022,.033)
def vent(x,y,z,w,h,d):
 box(IRON,x,y+d*.058,z,w,.163,h)
 if L<2:
  for j in range(int(h/.102)):box(AL,x,y+d*.157,z+.047+j*.102,w-.052,.083,.047)
def roofunit(x,y,z,w=1.62):
 if L>=3:return
 box(IRON,x,y,z-.034,w+.11,1.287,.185)
 box(AL,x,y,z+.12,w,1.19,.731)
 if L<2:
  vent(x,y-.59,z+.196,w*.71,.515,-1)
  post(BLACK,x,y,z+.837,z+.901,.449,20)
  for i in range(7):
   q=(i-3)*.102;r=sqrt(.198-q*q)
   pipe(ZINC,(x+q,y-r,z+.908),(x+q,y+r,z+.908),.013,6)
def shutter(x,y,z,w,h,d,m):
 box(IRON,x,y+d*.048,z,w+.18,.149,h+.153)
 box(m,x,y+d*.129,z+.019,w,.067,h)
 if L>=2:return
 for s in [-1,1]:box(ZINC,x+s*(w*.5+.022),y+d*.148,z+.011,.085,.117,h+.022)
 for j in range(1,round(h/.34)):box(m,x,y+d*.178,z+h*j/round(h/.34),w-.056,.039,.037)
 box(IRON,x,y+d*.182,z+.031,w-.017,.07,.084)
 if not L:
  for q in [-1,1]:
   for f in [-1,1]:
    u=x+q*w*.357+f*.082
    pipe(ZINC,(u,y+d*.161,z+.41),(u,y+d*.247,z+.41),.015)
   box(ZINC,x+q*w*.357,y+d*.248,z+.39,.195,.034,.035)
def drain(x,y,h,d):
 if L>=2:return
 y+=d*.079
 post(ZINC,x,y,.329,h-.024,.062,9)
 pipe(ZINC,(x,y,.35),(x,y+d*.197,.242),.067)
 for t in [.61,h*.48,h-.28]:post(IRON,x,y,t,t+.063,.079)

CLAP='wood_siding.4'
ROOF='roof_shingle.5'
def gable(x,X,y,Y,e,h,m=CLAP,r=ROOF,peak=None):
 group('Pitched roof and bargeboards')
 q=(y+Y)/2 if peak is None else peak
 extrude(m,x,X,[(y,e-.038),(Y,e-.038),(q,h-.067)])
 for a,d in [(y,-1),(Y,1)]:
  p=[(a+.335*d,e-.144),(q,h-.108),(q,h+.067),(a+.335*d,e+.045)]
  extrude(r,x-.237,X+.237,p)
  if L<3:
   box(IVORY,(x+X)/2,a+d*.34,e-.231,X-x+.54,.102,.252)
   for b in (x-.243,X+.243):extrude(IVORY,b-.044,b+.044,[(v+(d*.019 if DESIGN=='gateview-court' else 0),z-.063) for v,z in p])
   box(ZINC,(x+X)/2,a+d*.442,e-.142,X-x+.522,.134,.093)
 if L<2:
  box(r,(x+X)/2,q,h+.024,X-x+.548,.261,.112)
  for i in range(int((X-x)/5)):
   u=x+3+5*i
   post(IRON,u,q+.86,h-.46,h+.21,.102)
   post(AL,u,q+.86,h+.185,h+.276,.157)
   post(ZINC,u,q+.86,h-.281,h-.061,.165)
def crossroof(x,X,y,Y,e,h,m,r):
 group('Front gable')
 q=(x+X)/2
 def run(mat,a,b,p):loft(mat,[(u,a,z) for u,z in p],[(u,b,z) for u,z in p])
 run(m,y,Y,[(x,e-.049),(X,e-.049),(q,h-.094)])
 for b,d in [(x,-1),(X,1)]:
  p=[(b+d*.286,e-.104),(q,h-.116),(q,h+.051),(b+d*.286,e+.046)]
  run(r,y-.328,Y+.281,p)
  if L<3:
   run(IVORY,y-.371,y-.282,[(u,t-.062) for u,t in p])
   box(IVORY,b+d*.295,(y+Y)/2,e-.165,.086,Y-y+.753,.212)
 if h-e>.91 and L<2:vent(q,y,e+.142,.645,.439,-1)
def entry(x,y,d,board=False):
 box(CAST,x,y+d*.429,.026,1.584,.921,.472)
 box(BASE,x,y+d*.896,.033,1.492,.265,.291)
 if L==4:return
 if board:sash(x,y,.579,.96,2.026,d,2,False,True)
 else:door(x,y,.512,d,'painted_smooth.8')
 if L<2:
  u=x+1.062
  post(ZINC,u,y+d*.069,.26,1.333,.031)
  box(AL,u,y+d*.083,1.276,.264,.19,.382)
  pipe(IRON,(u,y+d*.161,1.462),(u,y+d*.253,1.462),.103,12)
  pipe('glass.6',(u,y+d*.241,1.462),(u,y+d*.296,1.462),.079,12)
def facade(a,b,y,d,count,board=False):
 group('Sliders, door sets and service boxes')
 step=(b-a)/count
 for i in range(count):
  x=a+(i+.5)*step;s=(-1)**i
  entry(x+s*step*.133,y,d,board)
  if L==4:continue
  sash(x-s*step*.201,y,1.303,step*.317,1.062,d,i,False,board)
  sash(x-s*step*.157,y,4.041,step*.276,1.027,d,i+1,False,board)
  sash(x+s*step*.213,y,4.023,step*.16,1.043,d,i+3,False,board)
  if L<=2:box(IVORY,a+(i+.066)*step,y+d*.033,.458,.082,.119,5.146)
 for u in (a+.124,b-.126):drain(u,y,5.637,d)
def row(w,b,n,h,board):
 group('Stepped clapboard row')
 for a,X,Y,count in ([(0,w,b,n)] if board else [(0,26.9,b,4),(26.9,w,12,2)]):
  box(BASE,(a+X)/2,Y/2,0,X-a,Y,.49)
  box(CLAP,(a+X)/2,Y/2,.473,X-a-.016,Y-.015,(h-.86 if board else 5.68)-.47)
  if L!=4:gable(a+.216 if a else a,X-.229 if X<w else X,0,Y,h-.86 if board else 5.68,h,CLAP,'roof_shingle.2')
  facade(a,X,0,-1,count,board)
  facade(a,X,Y,1,count,board)
def stagger():
 for i,(x,X,y,Y) in enumerate([(0,14.1,0,10.76),(14.1,28.2,1.41,12.42),(28.2,41.77,.21,10.91),(41.77,56.31,1.87,12.73)]):
  group('Offset duplex')
  box(BASE,(x+X)/2,(y+Y)/2,0,X-x,Y-y,.486)
  box('wood_siding.2',(x+X)/2,(y+Y)/2,.467,X-x-.02,Y-y-.014,5.446)
  if L!=4:gable(x+.329,X-.322,y,Y,5.9,7.204,'wood_siding.2','roof_shingle.7')
  facade(x,X,y,-1,2)
  facade(x,X,Y,1,2)
  for a in (x+.341,X-.341):
   box(CREAM,a,Y+.572,.268,.125,1.233,1.739)
   if L<2:
    for j in range(7):box(WHITE,a,Y+.114+.152*j,.329,.146,.038,1.622)
 if L!=4:
  for j in range(2):box(DARK,56.348,5.281+j*1.314,1.22,.116,1.202,1.095)
def carports():
 group('Main housing')
 box(BASE,19,13.57,0,47.36,11.94,.505)
 box('wood_siding.14',19,13.57,.478,47.31,11.903,5.274)
 if L!=4:gable(-4.66,42.66,7.62,19.53,5.742,7.003,'wood_siding.14',ROOF,15.28)
 facade(-4.67,42.67,7.62,-1,7)
 facade(-4.67,42.67,19.53,1,7)
 for i,(x,w) in enumerate([(0,7.15),(15.62,7.04),(31.33,7.33)]):
  group('Double carports')
  # Jointed concrete under the cars. The front lip tapers to grade.
  extrude(BASE,x+.021,x+w-.021,[(.035,.014),(6.513,.014),(6.513,.383),(1.29,.382),(.035,.147)])
  if L<2:
   for j in range(1,4):
    box('concrete_block.6',x+w/2,1.29+1.272*j,.377,w-.119,.032,.011)
   box('concrete_block.6',x+w/2,3.871,.373,.034,5.143,.012)
   for a in [x+w*.263,x+w*.731]:
    box(CAST,a,5.412,.38,1.58,.201,.129)
    for d in [-1,1]:post(IRON,a+d*.64,5.412,.494,.531,.023,6)
  for a in (x+.214,x+w-.214):
   for y in [.271,5.82]:
    box(BASE,a,y,.007,.311,.312,.679)
    box(IRON,a,y,.626,.162,.165,2.102)
    if L<2:
     box(AL,a,y,2.382,.222,.221,.266)
     for d in [-1,1]:pipe(IRON,(a,y,2.04),(a,y+d*.568,2.657),.046)
   box(IRON,a,3.82,2.537,.192,7.625,.224)
  if L==4:box(TAN,x+w/2,3.8,2.69,w,7.59,.44)
  else:
   crossroof(x,x+w,.04,7.601,2.742,3.491,'wood_siding.8','roof_shingle.3')
   if L<2:
    for j in range(6):box(ZINC,x+w/2,.27+j*1.312,2.619,w-.331,.11,.161)
def stair(x,y):
 group('Exterior stair and landing')
 h=3.29
 box(CAST,x,y+4.058,h-.211,1.63,1.186,.215)
 for s in [-1,1]:
  a=x+s*.715
  post(IRON,a,y+3.832,.04,h,.059)
  pipe(IRON,(a,y,.163),(a,y+3.64,h-.132),.081)
  if L<2:
   pipe(IRON,(a,y,1.394),(a,y+3.64,h+1.012),.038)
   for j in range(16):
    u=j/15
    post(IRON,a,y+3.64*u,.351+2.937*u,1.413+2.918*u,.021,7)
   guard((a,y+3.65),(a,y+4.63),h,IRON)
 if L<=1 or L==4:
  for i in range(16):
   z=.454+i*(h-.454)/15
   box(CAST,x,y+i*.226,z-.17,1.435,.25,.179)
   if not L:box(IRON,x,y+i*.226-.116,z-.026,1.441,.037,.036)
 else:pipe(CAST,(x,y,.332),(x,y+3.504,h-.09),.336)
def court(color):
 group('Recessed connector')
 box('wood_siding.2',16.5,11.43,0,10.316,11.394,6.033)
 box('wood_siding.2',16.22,15.361,.031,25.311,3.297,5.98)
 if L!=4:
  gable(3.77,28.61,5.769,16.914,5.99,6.961,'wood_siding.2',ROOF)
  for j in range(6):sash(5.85+j*4.08,17,4.061,2.003,1.084,1,j)
  for q in [13.14,19.87]:door(q,5.736,3.291,-1,color)
  for q in [15.21,17.71]:sash(q,5.704,1.39,1.597,.96,-1,4)
 for i,x in enumerate([0,21.62]):
  group('Three garages and overhanging upper floor')
  extrude(CAST,x+.024,x+11.214,[(.187,.001),(1.216,.001),(1.216,.54),(.187,.327)])
  box('concrete_block.4',x+5.632,7.481,0,11.207,12.597,3.234)
  box('wood_siding.0',x+5.631,6.946,3.223,11.266,13.526,2.803)
  for u in [x+.162,x+11.079]:box(CAST,u,.336,0,.228,.235,3.269)
  stair(13.14 if not i else 19.87,1.104)
  if L==4:continue
  crossroof(x,x+11.247,.174,13.742,6.015,7.478,'wood_siding.2',ROOF)
  box(IVORY,x+5.634,.167,3.134,11.306,.167,.219)
  for j in range(3):
   a=x+1.963+j*3.642
   shutter(a,1.18,.492,2.991,2.341,-1,color)
   sash(a,.172,4.631,1.399,1.032,-1,i+j)
   if L<2:vent(a,1.172,2.924,.521,.204,-1)
  drain(x+.342,.278,5.99,-1)

def bridge(w,b,z,h):
 group('Open passage and concrete deck')
 box(BASE,w/2,b/2,z,w,b,.34)
 box(BRICK,w/2,b/2,z+.316,w-.016,b-.011,h-z-.329)
 if L==4:return
 group('Brick piers and steel casements')
 for y,d in [(0,-1),(b,1)]:
  for i in range(3):
   x=(i+.5)*w/3
   for j in range(2):
    t=z+.89+j*(h-z-.47)/2
    sash(x,y,t,.91,2.166,d,i+j,True)
    if L<2:
     for k in range(7):
      box('brick.3',x+(k-3)*.166,y+d*.041,t+2.22,.159,.125,.238)
     for s in [-1,1]:box(BRICK,x+s*.577,y+d*.06,t-.052,.132,.149,2.285)
  for t,r in [(z+.26,.227),(z+(h-z)*.482,.187),(h-.39,.158),(h-.146,.178)]:
   box('concrete_block.4',w/2,y+d*.068,t,w,.212,r)
  if L<2:
   for i in range(4):
    x=.203+(w-.406)*i/3
    box(BRICK,x,y+d*.056,z+.494,.336,.187,h-z-.91)
    for t in [z+.49,h-.569]:box(CAST,x,y+d*.123,t,.424,.127,.155)
 group('Flashing and soffit girders')
 box(RUBBER,w/2,b/2,h-.032,w-.053,b+.039,.105)
 for d in [-1,1]:
  y=b/2+d*(b/2-.122)
  box(IRON,w/2,y,h+.03,w,.257,.121)
  if L<2:
   box(IRON,w/2,y,z-.082,w,.146,.255)
   box(ZINC,w/2,y,z-.108,w,.219,.054)
   if not L:
    for i in range(22):post(BLACK,(i+.5)*w/22,y,z-.129,z-.092,.026,7)
 if L<2:
  for i in range(6):box(IRON,(i+.5)*w/6,b/2,z-.071,.11,b-.39,.113)
  for x in (w*.25,w*.75):
   box(IRON,x,b*.5,z-.104,.212,1.348,.136)
   box(WHITE,x,b*.5,z-.128,.157,1.294,.052)
def shed(w,b,h,r,m,s):
 group('Workshop masonry and plinth')
 x=w if s==1 else 0
 e=h-r
 if r:
  box(BASE,w/2,b/2,0,w,b,.438)
  box('metal_sheet.4' if m==RED else CAST,w/2,b/2,.414,w-.018,b-.012,e-.43)
 else:
  p=[(0,0),(w,0),(w,3.68),(7.57,3.68),(7.57,b),(0,b)]
  plan('concrete_block.4',p,0,h-.087)
 if L==4:return
 if r:
  extrude(m,.017,w-.015,[(0,e-.95),(b,e-.95),(b,e-.012),(b/2,h-.025),(0,e-.012)])
  for a,d in [(0,-1),(b,1)]:
   extrude(ZINC,-.126,w+.128,[(a+d*.132,e-.098),(b*.5,h-.087),(b*.5,h+.045),(a+d*.132,e+.061)])
   box(IRON,w/2,a+d*.143,e-.177,w+.359,.131,.155)
   drain(w-.192,a,e,d)
   if L<2:
    pipe(AL,(x+s*.121,a,e),(x+s*.121,b/2,h),.055,7)
  box(IRON,w/2,b/2,h-.061,w+.415,.229,.141)
 else:
  plan(RUBBER,p,h-.103,h+.016)
  for a,v in zip(p,p[1:]+p[:1]):along(ZINC,a,v,h-.086,.147,.184)
  roofunit(2.7,4.43,h)
  roofunit(5,2,h)
 group('Lane frontage')
 for j in range(3):
  y=1.13+2.284*j
  if m==RED:
   box('wood_siding.2',x+s*.064,y,.344,.142,2.268,2.597)
   if L<2:
    for i in range(10):
     a=y-1.009+.223*i
     box(TAN,x+s*.146,a,.392,.039,.037,2.496)
     if not L:
      for t in [.521,2.803]:pipe(IRON,(x+s*.151,a,t),(x+s*.186,a,t),.011,6)
   box(RED,x+s*.141,y,.271,.092,2.273,.137)
   box(RED,x+s*.133,y,2.873,.126,2.265,.192)
  elif j==0:
   box(IRON,x+s*.078,y,.146,.181,1.421,2.759)
   box(m,x+s*.186,y,.195,.081,1.263,2.637)
   if L<2:
    pipe(AL,(x+s*.22,y-.437,1.311),(x+s*.323,y-.437,1.311),.043)
    box(WHITE,x+s*.206,y,2.941,.217,.652,.152)
  else:
   box(IRON,x+s*.04,y,.242,.116,2.234,2.59)
   box(m,x+s*.123,y,.274,.124,2.143,2.48)
   if L<2:
    for i in range(13):
     a=y-.981+i*.163
     box(m,x+s*.196,a,.304,.071,.054,2.41)
    for t in [.261,2.711]:box(ZINC,x+s*.219,y,t,.072,2.214,.084)
 if L<2:
  box(IRON,x+s*.086,b*.5,e-.442,.177,b+.053,.071)
  for j in range(3):
   a=.286+.103*j
   post(ZINC,x+s*.207,a,.486,e-.36,.031)
  box(IRON,x+s*.141,.371,1.3,.222,.433,.577)
  pipe(AL,(x+s*.22,.371,1.559),(x+s*.312,.371,1.559),.142,14)
  if not r:
   for j in range(4):box('concrete_block.3',x+s*.057,b/2,3.4+.185*j,.149,b,.061)
def cabinet(w,b,h,portable):
 group('Folded enclosure')
 box(BASE,w/2,b/2,0,w+.013,b+.017,.327)
 box(CREAM,w/2,b/2,.303,w,b,h-.332)
 if L==4:return
 box(AL,w/2,b/2,h-.073,w+.145,b+.139,.107)
 for x,d in [(0,-1),(w,1)]:
  for y in [.054,b-.054]:
   box(ZINC,x,y,.19,.129,.162,h-.124)
   if L<2:
    for z in [.221,h-.138]:box(IRON,x+d*.081,y,z,.083,.108,.106)
  if L<2:
   for j in range(int(b/.196)):
    box(CREAM,x+d*.025,.151+j*.19,.358,.072,.061,h-.491)
  box(ZINC,x,b/2,.251,.165,b,.146)
 for i in range(2):
  x=w*(.26+i*.48)
  box(IRON,x,-.053,.316,w*.472,.13,h-.479)
  box(AL,x,-.134,.361,w*.452,.061,h-.588)
  if L<2:
   for s in [-1,1]:
    u=x+s*w*.127
    post(ZINC,u,-.223,.363,h-.236,.032)
    for z in [.492,h-.433]:box(IRON,u,-.191,z,.114,.115,.103)
   box(BLACK,x,-.217,1.091,.119,.084,.29)
   box(ZINC,x,-.266,1.191,.223,.063,.049)
 vent(w*.5,b,h-.845,w*.711,.535,1)
 if not portable:roofunit(w*.54,b*.6,h)
def casing():
 group('Jacketed reservoir')
 box(BASE,2.4,1.65,0,4.81,3.33,.338)
 box(WHITE,2.4,1.65,.324,4.749,3.22,2.848)
 if L==4:return
 for z in [.391,1.739,3.121]:box(AL,2.4,1.65,z,4.811,3.279,.128)
 for i in range(5):
  for y in [.039,3.261]:box(ZINC,.138+1.129*i,y,.361,.071,.094,2.838)
 post(IRON,1.43,1.72,3.124,3.415,.478,24)
 post(AL,1.43,1.72,3.4,3.482,.543,24)
 ladder(3.912,-.235,.336,3.229)
 if L<2:
  for j in range(14):post(ZINC,1.43+.49*cos(tau*j/14),1.72+.49*sin(tau*j/14),3.456,3.52,.033,6)
  post(OLIVE,.462,-.129,.08,2.709,.109)
  pipe(OLIVE,(.462,-.129,2.697),(.462,.211,2.697),.11)
def vessel():
 group('Horizontal shell and cast saddles')
 n=[48,32,18,10,16][L]
 pipe(WHITE,(.143,1.397,1.756),(5.53,1.397,1.756),1.318,n)
 for x in [.823,4.854]:box(BASE,x,1.39,0,.562,2.477,.978)
 if L==4:return
 for x,s in [(.179,-1),(5.502,1)]:
  pipe(CREAM,(x,1.397,1.756),(x+s*.191,1.397,1.756),1.32,n,1.111)
  pipe(IRON,(x+s*.172,1.397,1.756),(x+s*.31,1.397,1.756),.41,n)
  if L<2:
   for j in range(12):
    t=j*tau/12;y=1.397+.357*cos(t);z=1.756+.357*sin(t)
    pipe(AL,(x+s*.27,y,z),(x+s*.348,y,z),.036,6)
 for x in [.826,2.833,4.857]:pipe(ZINC,(x-.074,1.397,1.756),(x+.074,1.397,1.756),1.351,n)
 post(IRON,3.641,1.4,2.98,3.32,.251,14)
 post(RED,3.641,1.4,3.29,3.373,.344,16)

def drum(x,y,r,h,floor,walk):
 group('Circular concrete wall and cap')
 n=[88,56,36,22,32][L]
 def pt(a,b,z):return x+b*cos(a),y+b*sin(a),z
 for i in range(n):
  a,b=tau*i/n,tau*(i+1)/n
  for rad,z,u,m,w in [(r,0,h,CAST,.327),(r+.084,h-.124,h+.056,BASE,.502)]:
   if z and L>=3:continue
   def end(t):return [pt(t,rad,z),pt(t,rad,u),pt(t,rad-w,u),pt(t,rad-w,z)]
   loft(m,end(a),end(b))
  if walk and L<2 and i%2==0:
   for t in [.571,1.063]:pipe(ZINC,pt(a,r-.15,h+t),pt(a+2*tau/n,r-.15,h+t),.034,6)
   post(AL,*pt(a,r-.15,h+.025),h+1.089,.034,6)
 if floor is not None:post(WATER,x,y,.034,floor,r-.282,n)
 if L>=2:return
 group('Expansion joints and outlets')
 for j in range(18):
  a=tau*j/18
  post(BASE,*pt(a,r-.01,.126),h-.151,.033,6)
 for a in [-1.571,.45]:
  u,v,t=pt(a,r+.211,.214)
  post(OLIVE,u,v,t,h-.517,.135,12)
  pipe(OLIVE,(u,v,h-.539),pt(a,r-.212,h-.539),.131,12)
  for z in [.559,h-.746]:
   post(ZINC,u,v,z,z+.108,.174,12)
def crossing(a,b,z,w=1.1):
 group('Service catwalk')
 along(ZINC,a,b,z-.193,w,.209)
 dx,dy=(t-s for s,t in zip(a,b))
 d=dist(a,b)
 for s in [-1,1]:
  def side(k):return k[0]+s*.462*w*dy/d,k[1]-s*.462*w*dx/d
  p,q=side(a),side(b)
  if L<3 and d<30:along(IRON,p,q,z-.335,.104,.216)
  elif L<3:along(IRON,(p[0]+dx*.002,p[1]+dy*.002),(q[0]-dx*.002,q[1]-dy*.002),z-.335,.104,.216)
  guard(p,q,z)
 if not L:
  for j in range(ceil(d/.324)):
   c=(j+.5)/ceil(d/.324)
   p=a[0]+dx*c,a[1]+dy*c
   along(IRON,(p[0]-.421*w*dy/d,p[1]+.421*w*dx/d),(p[0]+.421*w*dy/d,p[1]-.421*w*dx/d),z+.007,.028,.021)
def motor(x,y,z):
 if L>=3:return
 group('Drive gearbox')
 post(IRON,x,y,z-.056,z+.125,.69,18)
 post(ZINC,x,y,z+.097,z+.547,.543,16)
 post(OLIVE,x,y,z+.49,z+.958,.351,16)
 if L<2:
  for i in range(10):
   a=tau*i/10
   post(AL,x+.604*cos(a),y+.604*sin(a),z+.117,z+.171,.037,6)
  for j in range(4):post(GREEN,x,y,z+.589+j*.09,z+.633+j*.09,.383,16)
  post(AL,x,y,z+.934,z+1.027,.398,16)
def linked():
 for x,y,r,h in [(1.05,5.27,5.52,3.71),(17.81,10.558,5.45,3.61)]:
  drum(x,y,r,6.365,h,False)
  post(CAST,x,y,h-.064,6.638,.482,16)
  motor(x,y,6.76)
 crossing((.74,5.172),(18.163,10.669),6.733,1.58)
 ladder(1,-.447,.331,6.486)
def low():
 drum(4.95,14.742,7.938,2.825,1.541,True)
 group('Apron and pump column')
 box(BASE,4.666,4.186,0,9.121,8.354,2.82)
 post(CAST,4.96,14.73,.012,3.221,.533,16)
 crossing((4.96,5.84),(4.96,15.11),3.212,1.46)
 motor(4.96,14.73,3.224)
 ladder(6.47,-.221,.317,2.88)
 guard((.241,.18),(.241,7.966),2.815)
 guard((9.081,.18),(9.081,7.999),2.815)
 if L<3:
  for i in range(3):box(AL,2.012,1.57+i*2.018,2.802,1.976,1.385,.123)
def tall():
 x,y=1.505,8.589
 drum(x,y,8.692,13.074,11.506,False)
 group('Side bays and crown')
 for s in [-1,1]:
  a=x+s*7.551;b=y-s*4.338
  along(BASE,(a-1.61,b-2.84),(a+1.61,b+2.84),0,2.169,3.955)
  if L<2:roofunit(a,b,3.962,1.422)
 crossing((-6.84,6.524),(9.855,10.656),13.385,1.24)
 crossing((3.55,.208),(-.53,16.961),13.19,.709)
 motor(x,y,13.401)
 if L>=3:return
 group('Winding steel access stair')
 n=71
 def point(i,r,z):
  a=3.9+i*.049
  return x+r*cos(a),y+r*sin(a),.38+i*.18+z
 for j in range(n):
  if L<2 or j%2==0:
   a,b=point(j,8.621,0),point(j,9.608,0)
   along(ZINC,a[:2],b[:2],a[2],.465 if L<2 else .903,.104)
  if L<2:
   if j%3==0:
    post(IRON,*point(j,9.559,-.041),point(j,9.559,1.155)[2],.038,6)
   for h in [1.134,-.064]:pipe(AL,point(j,9.56,h),point(j+1,9.56,h),.043,6)
def filters(w,b,count,h):
 group('Open filter cells')
 start=4.26;pitch=(w-start-.29)/count
 box(BASE,w/2,b/2,0,w,b,.741)
 box(CAST,start/2,b/2,.71,start,b,h-.633)
 for y in [.141,b*.5,b-.141]:box(CAST,w/2,y,.726,w-.019,.287,h-.696)
 for i in range(count+1):box(CAST,start+i*pitch,b/2,.713,.28,b-.018,h-.686)
 if L==4:return
 for i in range(count):
  x=start+(i+.5)*pitch
  for s in [-1,1]:
   y=b*(.5+s*.244)
   box(WATER,x,y,.732,pitch-.235,b*.49-.185,.544)
   if L<2:
    for d in [-1,1]:
     a=x+d*.333*pitch
     post(OLIVE,a,y,1.186,h+.135,.093,9)
     pipe(OLIVE,(a,y,h+.126),(a,b*.5,h+.126),.084,9)
     post(ZINC,a,y,h-.156,h+.016,.143,9)
  if L<2:box(IRON,x,b/2,h+.157,.787,.839,.212)
 crossing((.274,b*.5),(w-.274,b*.5),h+.487,1.042)
 for y in [.159,b-.159]:guard((.192,y),(w-.193,y),h+.044)
 if count==8:
  group('Service roof')
  for a in [.511,3.649]:
   for y in [.511,b-.511]:box(ZINC,a,y,h,.139,.142,2.294)
  box(WHITE,2.091,b*.5,4.881,3.871,b-.223,.161)
 else:
  for j in range(3):roofunit(2.11,1.331+j*3.379,h+.069)
def cabin():
 group('Raised slab and columns')
 for x,y in [(-1.56,3.52),(-1.56,6.82),(3.36,6.82),(3.4,3.96),(5.93,3.95),(5.93,.62),(.36,.391)]:
  box(BASE,x,y,0,.512,.523,.521)
  box(CAST,x,y,.496,.327,.329,2.492)
 box(CAST,.947,5.133,2.884,5.634,4.098,.343)
 box(CAST,3.14,2.224,2.895,6.27,4.112,.346)
 box(WHITE,3.151,2.251,3.228,6.109,3.922,2.312)
 box(BASE,2.174,1.424,0,2.167,2.031,2.915)
 if L==4:return
 box(ZINC,3.154,2.241,5.479,6.471,4.291,.137)
 for x in [1.601,4.519]:roofunit(x,2.114,5.521)
 door(1.133,4.193,3.234,1,OLIVE)
 for x in [2.79,4.654]:sash(x,.277,4.081,1.316,.932,-1,3)
 ladder(-1.311,2.831,.236,3.234)
 for a,b in [((-1.731,3.27),(-1.731,7.023)),((-1.676,7.034),(3.612,7.034)),((3.619,6.978),(3.619,4.399))]:guard(a,b,3.216)
def hall(x,X,y,Y,h):
 group('Concrete process hall')
 span('concrete_block.3',x,X,y,Y,0,h)
 if L==4:return
 span(RUBBER,x-.013,X+.013,y-.016,Y+.016,h-.018,h+.087)
 w=X-x;b=Y-y
 for d,v in [(-1,y),(1,Y)]:
  box(CAST,(x+X)/2,v,h-.263,w+.194,.164,.583)
  box(ZINC,(x+X)/2,v,h+.283,w+.236,.224,.102)
  if L<2:
   for j in range(int(w/2.62)):
    vent(x+(j+.5)*w/int(w/2.62),v,h-1.902,1.613,.928,d)
   drain(x+.141,v,h,d)
 for a in (x,X):
  box(CAST,a,(y+Y)/2,h-.224,.169,b,.566)
  if L<2:
   for j in range(ceil(b/3)):
    box(BASE,a,y+(j+.5)*b/ceil(b/3),.218,.139,.149,h-.46)
 if w>4 and b>4:roofunit(x+w*.372,y+b*.411,h+.068)
def platform():
 group('Sunken deck and abutments')
 span(BASE,-3.021,17.1,2.129,36.032,.044,2.804)
 span(RUBBER,-2.892,16.946,2.246,35.932,2.79,2.861)
 for a in [-.012,9.29]:
  for b in [.229,34.116]:
   box(CAST,a+2.293,b+1.941,0,4.556,3.792,5.568)
   roofunit(a+2.293,b+1.942,5.576)
 for x in [-3.853,17.882]:
  for y in [9.073,29.371]:
   box(CAST,x,y,0,1.781,4.135,5.496)
   if L<2:guard((x,y-1.94),(x,y+1.935),5.501)
 for x in [-2.912,16.941]:
  for j in range(6):
   y=4.95+j*5.634
   box(CAST,x,y,2.79,.347,4.879,2.711)
   if L<2:box(ZINC,x,y,5.474,.413,4.855,.131)
 for y in [2.441,35.694]:box(CAST,7.022,y,2.757,5.01,.308,2.994)
 box(BASE,18.273,18.268,0,3.942,6.582,5.641)
 post(CAST,7.029,19.241,2.819,5.391,1.141,18)
 motor(7.029,19.241,5.398)
 if L>=3:return
 for x in [17.37,19.169]:
  post(RED,x,18.277,5.592,7.772,.393,16)
  for h in [5.82,7.417]:post(IRON,x,18.277,h,h+.119,.449,16)
  pipe(RED,(x,18.277,7.536),(x,20.561,7.536),.216,12)
  post(RED,x,20.561,5.596,7.548,.213,12)
 for x in [-1.629,15.679]:
  crossing((x,3.994),(x,34.211),3.196,1.241)
  for y in [6,15,24,32]:post(CAST,x,y,2.857,3.192,.158,8)
 ladder(18.945,14.728,.311,5.686)
def spout(x,y,X,Y,z):
 group('Round head and service arm')
 post(CAST,X,Y,0,z,.824,20)
 post(IRON,X,Y,z-.062,z+.133,.891,18)
 box(AL,x,y,0,1.198,2.448,z+1.289)
 along(CAST,(x,y),(X,y),z-.779,1.374,.782)
 along(CAST,(X,y),(X,Y),z-.747,1.114,.748)
 if L<2:
  guard((x,y-.58),(X,y-.58),z)
  guard((X+.455,y),(X+.455,Y),z)
  pipe(OLIVE,(x,y,z+.276),(X,y,z+.276),.148,12)
  pipe(OLIVE,(X,y,z+.271),(X,Y,z+.271),.146,12)
  post(ZINC,X,Y,z+.103,z+.458,.274,14)
def process():
 hall(.027,9.327,.072,7.126,6.178)
 hall(9.323,17.618,-1.296,7.853,11.592)
 hall(17.605,20.26,.323,7.179,10.974)
 for y,Y in [(-.206,-4.962),(7.092,12.21)]:spout(19.681,y,25.66,Y,9.718)
 if L>=3:return
 shutter(3.512,.067,.356,3.741,3.813,-1,GREEN)
 door(7.486,.061,.33,-1,OLIVE)
 ladder(12.044,-1.548,.311,11.981)
 for a,v in [(7.121,-2.467),(16.455,-5.293)]:
  t=6.229 if a<8 else 11.612
  box(ZINC,a,v/2,t-.649,.869,-v,.614)
  post(AL,a,v+.166,.183,t,.37,16)
  for j in range(1,int(t/2)):post(IRON,a,v+.166,j*2,j*2+.103,.409,14)
def stepped():
 hall(-15.59,-9.221,3.12,10.557,5.037)
 hall(-9.213,.067,-.104,12.707,11.031)
 hall(-6.161,-.029,-1.281,-.107,6.832)
 hall(.071,4.723,.073,4.945,6.824)
 hall(.08,1.824,7.666,12.702,4.997)
 hall(-12.792,-9.217,10.599,12.708,6.788)
 hall(-9.604,-2.599,12.728,15.802,10.68)
 for a,b in [(-8.2,-11.482),(-4.14,-.668)]:
  spout(a,19.944,b,19.157,9.215)
  box(CAST,a,16.899,0,1.376,4.416,10.447)
 if L>=3:return
 box(CAST,-6.718,3.884,11.038,3.831,3.27,1.467)
 vent(-6.71,2.247,11.206,2.78,1.028,-1)
 ladder(1.39,-.161,.313,7.057)
 door(3.486,.068,.43,-1,RED)
 shutter(-12.352,3.123,.36,3.229,3.173,-1,AL)

def build(level):
 global L,labels,mesh
 L=level;labels=[];mesh=defaultdict(lambda:([],[]))
 tower()
 objs=[]
 for (part,m),(v,f) in mesh.items():
  geo=bpy.data.meshes.new(part);geo.from_pydata(v,[],f);geo.update()
  ob=bpy.data.objects.new(part,geo);bpy.context.collection.objects.link(ob)
  geo.materials.append(material(m))
  if part=="Exterior stair and landing":ob["front_steps"]=True
  objs.append(ob)
 return objs+labels
def collision():return build(4)


def assemble():
    design=bpy.data.collections.new(DESIGN)
    bpy.context.scene.collection.children.link(design)
    for i in range(5):
        layer=bpy.data.collections.new('level %d' % i if i<4 else 'collision')
        design.children.link(layer)
        for ob in build(i):
            for parent in list(ob.users_collection):parent.objects.unlink(ob)
            layer.objects.link(ob)
        layer.hide_render=layer.hide_viewport=i!=0
    return design

if __name__=='__main__':
    assemble()
