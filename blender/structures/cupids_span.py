"""Run with Worldkit's Blender Python from the harness root."""
from pathlib import Path
import json
import sys
from math import sin, cos, pi

import bpy
import bmesh
import numpy as np
from mathutils import Vector as V
from scipy.interpolate import CubicSpline

sys.path.insert(0, str(Path.cwd() / "tools/lib"))
from structure_export import export

root = Path(__file__).resolve().parents[2]
name = "cupids-span"
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
bpy.context.preferences.filepaths.save_version = 0


def paint(label, rgb, rough, metal):
    m = bpy.data.materials.new(label)
    m.diffuse_color = tuple((c/255)**2.2 for c in bytes.fromhex(rgb))+(1,)
    m.roughness, m.metallic = rough, metal
    m.use_nodes = True
    shader = m.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = m.diffuse_color
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Metallic"].default_value = metal
    return m


gold = paint("Ochre enamel", "E7A250", .38, .12)
shaft = paint("Pearl", "F3F5F5", .29, .18)
red = paint("Vermilion", "D62B25", .32, .13)
blue = paint("Marine cable", "25506A", .35, .34)
boxes = []


def loft(label, rings, mat, smooth=True):
    n = len(rings[0])
    points = [p for ring in rings for p in ring]
    faces = [list(range(n)), list(range(len(points)-n, len(points)))]
    for i in range(0,len(points)-n,n):
        for j in range(n):
            a,b = i+j,i+(j+1)%n
            faces.append((a,b,b+n,a+n))
    mesh = bpy.data.meshes.new(label)
    mesh.from_pydata(points,[],faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    for edge in bm.edges:
        edge.smooth = smooth and edge.calc_face_angle() < 1.0
    for face in bm.faces:
        face.smooth = smooth
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(label,mesh)
    group.objects.link(obj)
    return obj


def contact(rings):
    for a,b in zip(rings,rings[1:]):
        xyz = np.array(a+b,dtype=float)
        lo,hi = xyz.min(axis=0),xyz.max(axis=0)
        if lo[2]>3.2 or hi[2]<-.3:
            continue
        x,y,z = (lo+hi)/2
        w,d,h = hi-lo
        boxes.append(dict(shape="box",centre_m=[round(float(k),4) for k in (x,z,-y)],size_m=[round(float(k),4) for k in (w,h,d)]))


def rod(label,a,b,r,m,count,foot=False):
    axis = (b-a).normalized()
    side = axis.orthogonal().normalized()
    edge = axis.cross(side)
    circle = [r*(cos(i*2*pi/count)*side+sin(i*2*pi/count)*edge) for i in range(count)]
    rings = [[p+v for v in circle] for p in (a,b)]
    loft(label,rings,m)
    if foot:
        contact([[a.lerp(b,i/40)+v for v in circle] for i in range(41)])


# Survey stations from each tip inward, in the map frame. Last column is half breadth.
north = [(-21,1.8,18.9,.69),(-19,1.85,18.76,.77),(-17,1.91,18.12,.81),
         (-15,1.86,16.73,.87),(-13.5,1.65,14.91,.97),(-12,1.30,11.97,1.10),
         (-10,.92,8.84,1.18),(-8,.67,6.68,1.23),(-6,.50,5.16,1.24),(-3,.36,3.32,1.23)]
south = [(20.3,4.45,7.39,.68),(18,4.33,8.51,.76),(15.5,4.03,8.95,.83),
         (13,3.77,8.51,.91),(10,3.28,7.04,1.02),(7,2.63,5.48,1.17),(3,1.65,4.08,1.2)]


def limb(label,stations,lod):
    data = np.array(stations)
    data[:,2] -= 5.11
    s = np.r_[0,np.cumsum(np.linalg.norm(np.diff(data[:,:3],axis=0),axis=1))]
    curve = CubicSpline(s,data)
    rings = []
    for t in np.linspace(0,s[-1],[100,55,29,15][lod]):
        x,y,z,w = curve(t)
        axis = V(curve(t,1)[:3]).normalized()
        side = V((0,1,-.18))
        up = axis.cross(side).normalized()
        if up.z<0:
            up.negate()
        side = (side-axis*side.dot(axis)).normalized()
        h = .16+.18*t/s[-1]
        profile = [(-1,h), (1,h), (1,-h),(.79,-h),(.75,-h*.39),(-.75,-h*.39),(-.79,-h),(-1,-h)]
        if lod>=2:
            profile = [profile[i] for i in (0,1,2,7)]
        rings.append([V((x,y,z))+side*float(w*u)+up*float(v) for u,v in profile])
    if lod < 2:
        # A soft return across the exposed end of each limb.
        origin = V(data[0,:3])
        tangent = V(curve(0,1)[:3]).normalized()
        tip = rings[0]
        for a in (.4, .8, 1.18, 1.51):
            rings.insert(0,[origin+(p-origin)*cos(a)-tangent*(.19*sin(a)) for p in tip])
    ob = loft(label,rings,gold)
    if lod==0:
        contact(rings)
        bevel = ob.modifiers.new("Soft painted edges","BEVEL")
        bevel.width,bevel.segments = .032,3


base = V((-3.84,-.55,0))
axis = V((.304,.333,1)).normalized()
nock = base+axis*19.43
groups = []
for level in range(4):
    group = bpy.data.collections.new(f"Level {level}")
    scene.collection.children.link(group)
    groups.append(group)
    limb("North limb", north, level)
    limb("South limb", south, level)
    rod("Shaft",base-axis*1.65,nock+axis*.37,.366,shaft,[48,24,14,9][level],level==0)
    for tip in (V((-17.55,2.05,13.42)),V((16.45,4.35,3.81))):
        rod("String",tip,nock,[.064,.068,.082,.11][level],blue,12-level*2)
        if level<2:
            rod("Ferrule",tip,tip.lerp(nock,.029),.11,blue,16)
    for k in range(4):
        theta = (40+90*k)*pi/180
        out = V((cos(theta),sin(theta),0))
        out = (out-axis*out.dot(axis)).normalized()
        normal = axis.cross(out)
        # Embossed diagonal folds run continuously across each vane.
        rings = []
        steps = [88,44,22,5][level]
        for j in range(steps+1):
            t = j/steps
            reach = min(1,(t*6+.06)**.5)
            width = .28+reach*1.56
            relief = .095*cos(t*22*pi) if level<3 else 0
            station = nock+axis*(8.35*t-8.21)
            rings.append([station+out*r+axis*(r*.79)+normal*(relief*r*.52+sign*.082)
                          for r,sign in ((.24,-1),(width,-1),(width,1),(.24,1))])
        feather = loft("Flight",rings,red,level<2)
        if level==0:
            bevel = feather.modifiers.new("Rolled rim","BEVEL")
            bevel.width,bevel.segments = .027,2

folder = root/"models/structures"
library = folder/"library.json"
catalogue = json.loads(library.read_text())
entry = export(folder,name,[list(g.objects) for g in groups],[55,145,310,650],
               boxes,{},dict(family="sculpture",width=18.23,depth=4.58))
entries = catalogue["variants"]
for i,old in enumerate(entries):
    if old["name"]==name:
        assert old["config"]["family"]=="sculpture"
        entries[i]=entry
        break
else:
    entries.append(entry)
library.write_text(json.dumps(catalogue,indent=2)+"\n")
for g in groups[1:]:
    g.hide_render = g.hide_viewport = True
for area in bpy.context.screen.areas:
    if area.type=="VIEW_3D":
        view = area.spaces.active
        view.shading.color_type="MATERIAL"
        view.overlay.show_overlays=False
        view.region_3d.view_location=(0,2,8)
        view.region_3d.view_distance=45
        view.region_3d.view_rotation=V((.15,1,.02)).to_track_quat('-Z','Y')
bpy.data.texts.new("Notes").write(Path(__file__).with_suffix(".md").read_text())
bpy.data.texts.new("LICENSE").write((root/"LICENSE").read_text())
bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).with_name(name+".blend")),compress=True)
