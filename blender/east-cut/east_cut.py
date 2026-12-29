"""Modular transit shelter. Open in Blender 5.3 and run from the Text Editor.
Metres. A fresh collection is added without removing any existing objects.
The matching packed files include the game materials. This script uses base colours.
"""
BAYS = 2
PITCH = 6.14
DEPTH = 5.22
CROWN = 5.43
SCALLOP = .51
import bpy
from math import cos, sin, pi, tau, hypot, dist, sqrt
from mathutils import Vector
from collections import defaultdict

P='metal_sheet.15'
AL='metal_sheet.20'
S='painted_smooth.18'
IRON='metal_sheet.3'
BLACK='metal_sheet.22'
CLOTH='painted_smooth.1'

pal={'painted_smooth.0': {'colour': '#f2f0eb', 'metallic': 0, 'roughness': 0.85}, 'painted_smooth.1': {'colour': '#e4dcca', 'metallic': 0, 'roughness': 0.85}, 'metal_sheet.3': {'colour': '#3a3d40', 'metallic': 0, 'roughness': 0.5}, 'metal_sheet.15': {'colour': '#e9e8e3', 'metallic': 0, 'roughness': 0.42}, 'painted_smooth.18': {'colour': '#d7d6cb', 'metallic': 0, 'roughness': 0.84}, 'metal_sheet.20': {'colour': '#96999a', 'metallic': 0, 'roughness': 0.51}, 'metal_sheet.22': {'colour': '#212933', 'metallic': 0, 'roughness': 0.29}}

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

def membrane(bay):
    # A single watertight double skin. Edge cables pull the back hem in
    # between the arched ribs, and the field sags between welded strips.
    group('Membrane %02d' % (bay+1))
    nx,ny=[(24,20),(12,12),(6,6),(3,4),(4,6)][L]
    points=[]
    faces=[]
    for offset in [0,-.034]:
        for i in range(nx+1):
            for j in range(ny+1):
                points.append(sheet(bay,i/nx,j/ny,offset))
    def at(i,j):return i*(ny+1)+j
    shift=(nx+1)*(ny+1)
    for i in range(nx):
        for j in range(ny):
            a,b,c,d=at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)
            for face in [(a,b,c),(c,d,a)]:
                faces.extend([face,tuple(k+shift for k in face[::-1])])
    rim=([at(i,0) for i in range(nx)]+[at(nx,j) for j in range(ny)]+
         [at(i,ny) for i in range(nx,0,-1)]+[at(0,j) for j in range(ny,0,-1)])
    for a,b in zip(rim,rim[1:]+rim[:1]):
        faces.append((b,a,a+shift,b+shift))
    put(CLOTH,points,faces)

def sheet(bay,u,v,offset=0):
    tension=4*u*(1-u)
    x=(bay+u)*PITCH+.012*(1-2*u)
    y=v*(DEPTH-SCALLOP*tension)
    z=CROWN-.56*(2*v-1)**2-.17*tension*(.42+2*v*(1-v))+.074*v
    return x,y,z+offset

def curve(mat,fn,n,radius,sides):
    # Sweep continuous rings, closed at both ends.
    pts=[Vector(fn(i/n)) for i in range(n+1)]
    verts=[];faces=[]
    for i,p in enumerate(pts):
        v=(pts[min(i+1,n)]-pts[max(0,i-1)]).normalized()
        a=v.cross(Vector((0,0,1))).normalized()
        b=v.cross(a)
        for j in range(sides):
            angle=tau*j/sides
            verts.append(tuple(p+radius*(cos(angle)*a+sin(angle)*b)))
            if i:
                k=(i-1)*sides+j
                h=(i-1)*sides+(j+1)%sides
                faces.append((k,h,h+sides,k+sides))
    faces.extend([tuple(reversed(range(sides))),tuple(n*sides+j for j in range(sides))])
    put(mat,verts,faces)

def support(i):
    group('Fork %02d' % (i+1))
    x=.17+i*(PITCH*BAYS-.34)/BAYS
    y=DEPTH*.51
    n=[32,16,10,6,10][L]
    post(P,x,y,.005,CROWN-.123,.167,n)
    post(AL,x,y,0,.63,.194,n)
    if L==4:return
    if L<3:
        for direction in [-1,1]:
            pipe(P,(x,y,CROWN-.985),(x,y+direction*DEPTH*.437,CROWN-.542+direction*.035),.071,n//2)
        curve(P,lambda t:(x,t*DEPTH,CROWN-.56*(2*t-1)**2+.074*t-.104),[20,12,6][L],.084,min(12,n))
    if L>=2:return
    post(AL,x,y,CROWN-.61,CROWN-.486,.189,n)
    post(S,x,y,.604,.73,.205,n)
    post(AL,x,y,CROWN-1.175,CROWN-.924,.197,n)
    post(P,x,y,CROWN-.345,CROWN-.228,.229,n)
    for d in (-1,1):
        if 0<=i+d<=BAYS:
            pipe(P,(x,y,CROWN-1.035),(x+d*1.48,y,CROWN-.321),.066,10)
    if L:return
    group('Anchor and inspection plate %02d' % (i+1))
    post(IRON,x,y,.617,.65,.212,24)
    for j in range(8):
        a=tau*(j+.5)/8
        post(AL,x+.18*cos(a),y+.18*sin(a),.716,.756,.022,6)
    box(IRON,x,y-.163,1.05,.134,.022,.307)
    box(AL,x,y-.178,1.063,.109,.015,.28)
    for d in (-1,1):
        for h in [1.085,1.323]:
            pipe(IRON,(x+d*.039,y-.186,h),(x+d*.039,y-.198,h),.007,6)
    for j in range(6):
        a=tau*j/6
        for z in [CROWN-.97,CROWN-1.117]:
            pipe(AL,(x+.19*cos(a),y+.19*sin(a),z),(x+.221*cos(a),y+.221*sin(a),z),.019,6)

def fixtures(i):
    x=(i+.5)*PITCH
    y=.51*DEPTH
    group('Tie beams %02d' % (i+1))
    box(P,x,.048,CROWN-.645,PITCH-.008,.116,.162)
    if L>=3:return
    box(S,x,y,CROWN-.344,PITCH-.018,.157,.162)
    curve(P,lambda u:sheet(i,u,1,-.086),[18,10,5][L],.058,8)
    if L>=2:return
    # Tie rods terminate in clevises under each hem and a collar on the post.
    def rod(j,d):
        k=i+(j+1)//2
        a=(.17+k*(PITCH*BAYS-.34)/BAYS,y,CROWN-.558)
        edge=sheet(i,.5,(d+1)/2)
        return a,(x+j*.095,edge[1]-d*.094,edge[2]-.136)
    for j in [-1,1]:
        for d in [-1,1]:
            a,b=rod(j,d)
            pipe(AL,a,b,.021,6)
            box(P,b[0],b[1],b[2]-.041,.086,.134,.195)
            if not L:
                pipe(IRON,(b[0]-.067,b[1],b[2]),(b[0]+.067,b[1],b[2]),.027,8)
    for d in [-1,1]:
        e=sheet(i,.5,(d+1)/2)
        box(AL,x,e[1]-d*.071,e[2]-.074,.36,.198,.056)
    group('Pendant lamps %02d' % (i+1))
    for j in [-1,1]:
        u=x+j*PITCH*.236
        post(IRON,u,y,CROWN-.59,CROWN-.32,.045,10)
        pipe(AL,(u,y,CROWN-.68),(u,y,CROWN-.555),.244,20,.092)
        post(BLACK,u,y,CROWN-.721,CROWN-.668,.248,20)
        post('painted_smooth.0',u,y,CROWN-.741,CROWN-.711,.221,20)
    if L:return
    group('Fabric welds %02d' % (i+1))
    for j in [1,2,3]:
        curve(S,lambda v:sheet(i,j/4,v,.005),20,.012,6)
    for j in range(1,20):
        u=j/20
        p=sheet(i,u,1,-.036)
        pipe(AL,p,(p[0],p[1]+.071,p[2]-.057),.015,6)
    for j in [-1,1]:
        for h in [-1,1]:
            a,b=rod(j,h)
            def pt(t):return tuple(p+(q-p)*t for p,q in zip(a,b))
            pipe(AL,pt(.13),pt(.21),.041,6)
            for t in [.128,.208]:pipe(IRON,pt(t),pt(t+.009),.046,6)

def shelter():
    if not (1<=BAYS<=16 and 4<=PITCH<=9 and 4<=DEPTH<=7 and 3.8<=CROWN<=7 and 0<=SCALLOP<=.9):
        raise ValueError('Check bay count and dimensions in metres')
    for i in range(BAYS):
        membrane(i)
        if L!=4:fixtures(i)
    for i in range(BAYS+1):support(i)
def build(level):
 global L,labels,mesh
 L=level;labels=[];mesh=defaultdict(lambda:([],[]))
 shelter()
 objs=[]
 for (part,m),(v,f) in mesh.items():
  geo=bpy.data.meshes.new(part);geo.from_pydata(v,[],f);geo.update()
  ob=bpy.data.objects.new(part,geo);bpy.context.collection.objects.link(ob)
  geo.materials.append(material(m))
  objs.append(ob)
 return objs+labels
def collision():return build(4)

def assemble():
    design=bpy.data.collections.new('East Cut | %d bays' % BAYS)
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
