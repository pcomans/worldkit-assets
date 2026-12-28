"""San Francisco's Painted Ladies, 710 to 722 Steiner Street, and any house like them.

(c) 2026 Philipp Comans, CC BY 4.0, https://creativecommons.org/licenses/by/4.0/
Credit: 3D assets by Philipp Comans (https://worldkit.build), CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
The credit also goes with the houses you make with this script.
The outlines are based on OpenStreetMap, (c) OpenStreetMap contributors.

One parametric house in six configurations, and the corner house from the same parts.
Written for Blender 5.3. To make a house, either

- run  blender --background --python painted_ladies.py -- 716
  which saves painted-lady-716.blend in the current folder, or
- open this file in Blender's Text Editor, set HOUSE below, and press Run Script.
  That adds the house to the open scene.

To make your own, copy an entry in HOUSES, name it, and change its settings.
Everything that differs between the houses is there; the functions know no house by name.

Coordinates while modeling: metres, x right along the street as seen from the front,
0 in the middle of the front; y into the lot, 0 at the mapped front; z up, 0 at the
level the houses share (716's sidewalk). A mirrored house is modeled like the others
and turned over at the end. Materials are named after the textures in textures/swatches.
"""
import sys
from math import pi, sin, cos, hypot
from pathlib import Path

import bpy
from mathutils.geometry import delaunay_2d_cdt

HOUSE = '716'    # what Run Script makes

# Each house's outline on the map, from its front left corner, in metres.
OUTLINES = {
    '710': [[0, 0], [6.371, 0], [6.377, 6.078], [6.883, 6.078], [6.892, 15.873], [0.015, 15.873]],
    '712': [[0, 0], [6.563, 0], [6.574, 6.221], [6.935, 6.226], [6.949, 16.074], [0.026, 16.078]],
    '714': [[0, 0], [6.529, 0], [6.533, 7.336], [6.927, 7.336], [6.928, 16.142], [6.546, 16.141], [0.016, 16.141], [0.021, 6.308]],
    '716': [[0, 0], [6.328, 0], [6.321, 6.028], [6.972, 6.022], [6.975, 15.855], [0.006, 15.85], [0.01, 6.132]],
    '718': [[0, 0], [6.284, 0], [6.291, 6.142], [7.179, 6.143], [7.186, 15.861], [0.373, 15.856], [0.366, 9.366], [0.018, 9.369]],
    '720': [[0, 0], [6.925, 0], [6.949, 9.368], [6.955, 16.109], [0.031, 16.118]],
    '722': [[0, 0], [2.059, 0], [2.068, 1.489], [3.405, 1.482], [4.424, 0.36], [6.273, 0.386], [7.462, 1.662], [7.492, 6.556], [8.324, 6.553], [8.372, 16.342], [5.134, 16.349], [5.131, 17.902], [3.647, 17.905], [3.657, 18.787], [0.768, 18.799], [0.769, 17.915], [-0.705, 17.917], [-0.789, 1.495], [-0.002, 1.49]],
}
FOOT = -4.0      # walls run down to here: the lots fall up to 3.5 m behind the street
SLOPE = .125     # the street, rising to the right
WIDTH = 6.328    # the front the parts are drawn for (716)

ps, ws, rs = 'painted_smooth.{}'.format, 'wood_siding.{}'.format, 'roof_shingle.{}'.format
# What every house starts from. `sidewalk`: ground at the middle of the front.
# `mirror`: the stairs on the other side. `rise`: steepness of the gable.
# `outline`: another house's outline, for a house that has none in OUTLINES.
# porch: 'spindle', 'slats', 'arched' or 'single'      band: 'panels', 'squares' or 'skirt'
# balcony: None, 'turned', 'squares' or 'lattice'      valance: 'spindle' or 'slats'
# gable: 'frames', 'panels' or 'lattice'               attic: 'sash', 'pair' or 'vent'
# garage: 'panels', 'lights' or 'grid'                 posts: at the left and right eaves
# In `paint`, trim2, relief, accent and the others are names from COLORS. Add your own there.
FAMILY = dict(
    corner=False, mirror=False, rise=1, porch='spindle', balcony='turned', band='panels', valance='spindle', brackets=True,
    gable='frames', attic='sash', apex=False, finial=True, posts=(True, True), frieze=True, transom=False, rail=True,
    garage='panels', newels=True, flue=1.45,
    paint=dict(trim=ps(0), trim2=ps(18), stair=ps(18), steps='exposed_concrete.1', door='smooth_panel.8', sash='frame.0',
               lace='smooth_panel.1', shade='smooth_panel.3', sheer='smooth_panel.1', garage=ps(18), roof=rs(2),
               fan=ps(16), flue='smooth_panel.3', chimney='smooth_panel.4'))
HOUSES = {
    '710': dict(sidewalk=.35, rise=.94, porch='slats', balcony=None, band='skirt', valance='slats', brackets=False,
                gable='lattice', attic='pair', finial=False, posts=(False, False), frieze=False, transom=True,
                flue=3.0, paint=dict(siding=ws(8), relief=ps(5), gable=ps(0), accent=ps(5), sash=ps(0))),
    '712': dict(sidewalk=.24, attic='pair', apex=True, posts=(True, False), transom=True, flue=2.6,
                paint=dict(siding=ws(17), relief=ps(24), gable=ps(24), accent=ps(8), line=ps(8), rake=ps(24), panel=ps(24),
                           stair=ps(24), garage=ps(24), sash=ps(8))),
    '714': dict(sidewalk=-.1, band='squares',
                paint=dict(trim=ps(1), siding=ws(0), relief=ps(2), gable=ps(0), accent=ps(7), line=ps(7), panel=ps(0), trim2=ps(1),
                           dentil=ps(7), fascia=ps(7), finial=ps(7), spindle=ps(7), stair=ps(0), garage=ps(0), roof=rs(8))),
    '716': dict(sidewalk=0, porch='arched', balcony=None, band='squares', attic='vent', gable='panels', frieze=False,
                transom=True, posts=(False, False), garage='lights',
                paint=dict(siding=ws(15), relief=ps(19), accent=ps(20), stair=ps(20), sash=ps(0), roof=rs(8), door=ps(0))),
    '718': dict(sidewalk=.195, balcony='squares', apex=True, garage='grid',
                paint=dict(siding=ws(8), relief=ps(5), gable=ps(5), accent=ps(5), panel=ps(5), stair=ps(5), garage=ps(0), door='frame.0')),
    '720': dict(sidewalk=.245, mirror=True, porch='single', balcony='lattice', band='squares', rail=False,
                paint=dict(siding=ws(18), relief=ws(18), gable=ws(18), accent=ws(18), frame=ps(19), trim=ps(1), trim2=ps(18),
                           lace='smooth_panel.9', shade='smooth_panel.8', sheer='smooth_panel.9')),
    # A made-up house to start from.
    'my-house': dict(outline='716', sidewalk=0, mirror=True, rise=1.05, porch='slats', balcony='squares', valance='slats',
                     attic='pair', apex=True, garage='grid',
                     paint=dict(siding='my green', relief=ps(1), gable=ps(1), accent='my red', line='my red', panel=ps(1),
                                stair='my red', door='my red', garage=ps(1), roof=rs(8))),
    # The corner house: another plan, drawn by corner() from the family's parts.
    '722': dict(sidewalk=.0, corner=True,
                paint=dict(siding=ws(6), relief=ps(8), accent=ps(8), panel=ps(15), frieze=ps(8), line=ps(6), stair=ps(6), door=ps(20),
                           finial=ps(18), chimney='brick.17')),
}
# Color, roughness and metallic of each material.
COLORS = {
    'my green': ('#6f8f7a', 0.85, 0),
    'my red': ('#8c3b2e', 0.85, 0),
    'brick.17': ('#80503f', 0.9, 0),
    'exposed_concrete.1': ('#bfc0bd', 0.9, 0),
    'frame.0': ('#2a2c2e', 0.5, 0),
    'glass.2': ('#1f2428', 0.1, 0),
    'glass.5': ('#62666a', 0.1, 0),
    'metal_sheet.18': ('#a88652', 0.48, 0),
    'painted_smooth.0': ('#f2f0eb', 0.85, 0),
    'painted_smooth.1': ('#e4dcca', 0.85, 0),
    'painted_smooth.2': ('#d3c8b8', 0.85, 0),
    'painted_smooth.5': ('#8c8f91', 0.85, 0),
    'painted_smooth.6': ('#3a3d40', 0.85, 0),
    'painted_smooth.7': ('#8a5048', 0.85, 0),
    'painted_smooth.8': ('#2b3a52', 0.85, 0),
    'painted_smooth.15': ('#5a2e3a', 0.85, 0),
    'painted_smooth.16': ('#b08040', 0.85, 0),
    'painted_smooth.18': ('#d7d6cb', 0.84, 0),
    'painted_smooth.19': ('#b7a274', 0.85, 0),
    'painted_smooth.20': ('#7b1d1f', 0.85, 0),
    'painted_smooth.24': ('#a7b7c9', 0.8, 0),
    'roof_shingle.2': ('#85888a', 0.92, 0),
    'roof_shingle.8': ('#8c7066', 0.92, 0),
    'smooth_panel.1': ('#bfc0bd', 0.6, 0),
    'smooth_panel.3': ('#8c8f91', 0.6, 0),
    'smooth_panel.4': ('#3a3d40', 0.6, 0),
    'smooth_panel.8': ('#6f5747', 0.6, 0),
    'smooth_panel.9': ('#998c82', 0.6, 0),
    'stone_terracotta.6': ('#998c82', 0.8, 0),
    'wood_siding.0': ('#f2f0eb', 0.85, 0),
    'wood_siding.6': ('#2b3a52', 0.85, 0),
    'wood_siding.8': ('#8c8f91', 0.85, 0),
    'wood_siding.15': ('#d6c394', 0.85, 0),
    'wood_siding.17': ('#a7b7c9', 0.85, 0),
    'wood_siding.18': ('#a1987c', 0.85, 0),
}
LEVEL = 0
# Parts whose far side is in view too, so it stays at every level.
SEEN_BEHIND = {'Stairs', 'Stair cheek', 'Rear gable', 'Vent blades', 'Garage bracket', 'Porch return',
               'Chimney', 'Finial'}


def configure(house, level):
    """Reads one house into the names the parts below use."""
    global H, K, L, R, LEVEL
    global butter, ochre, white, cream, accent, gable, glass, lace, shaded_linen, sheer, lead, stair_red, recess, stone, dark
    global gold, line, sash, rake, panel, frame, dentil, fascia, finial, spindle, garage, shingle, H_fan, door_paint, fan, frieze
    H = {**FAMILY, **HOUSES[house]}
    p = {**FAMILY['paint'], **HOUSES[house]['paint']}
    ring = OUTLINES[H.get('outline', house)]
    if H['mirror']:
        ring = [[ring[1][0] - x, y] for x, y in [ring[1], ring[0], *ring[:1:-1]]]
    H['ring'] = [(x - ring[1][0] / 2, y) for x, y in ring]
    R = ring[1][0] / 2
    L, K, LEVEL = -R, ring[1][0] / WIDTH, level
    white, cream, butter, ochre, accent = (mat(p[k]) for k in ('trim', 'trim2', 'siding', 'relief', 'accent'))
    gable, line, rake, panel, frame, dentil, fascia, finial, spindle, frieze = (
        mat(p.get(k, p[other])) for k, other in [
            ('gable', 'siding'), ('line', 'trim2'), ('rake', 'trim'), ('panel', 'accent'), ('frame', 'trim'),
            ('dentil', 'trim'), ('fascia', 'trim'), ('finial', 'trim'), ('spindle', 'trim'), ('frieze', 'siding')])
    lace, shaded_linen, sheer, stair_red, stone, sash, garage, shingle, door_paint, fan = (
        mat(p[k]) for k in ('lace', 'shade', 'sheer', 'stair', 'steps', 'sash', 'garage', 'roof', 'door', 'fan'))
    H['flue_paint'], H['chimney_paint'] = mat(p['flue']), mat(p['chimney'])
    H_fan = ochre
    glass, lead, recess, dark, gold = (mat(n) for n in ('glass.2', 'smooth_panel.1', 'stone_terracotta.6', 'frame.0', 'metal_sheet.18'))


def mat(name):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    color, roughness, metallic = COLORS[name]
    srgb = [int(color[i:i+2], 16)/255 for i in (1, 3, 5)]
    m.diffuse_color = [*(c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4 for c in srgb), 1]
    m.use_nodes = True
    surface = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs
    surface['Base Color'].default_value = m.diffuse_color
    surface['Roughness'].default_value, surface['Metallic'].default_value = roughness, metallic
    return m


def mesh(name, verts, faces, material):
    data = bpy.data.meshes.new(name)
    data.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    data.materials.append(material)
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    return obj


# Disconnected mouldings, gathered by section and finish.
parts = {}


def clockwise(path):
    return sum(a*d-b*c for (a,b),(c,d) in zip(path,path[1:]+path[:1]))<0


def cap_triangles(profile):
    # Constrained triangles keep the stair and folded roof caps out of
    # the long, nearly collinear slivers produced by ngon ear clipping.
    outline=list(range(len(profile)))
    if clockwise(profile):
        outline.reverse()
    _,_,tris,ids,_,_=delaunay_2d_cdt(profile,[],[outline],1,1e-6)
    for tri in tris:
        yield tuple(ids[i][0] for i in tri)


def solid(name, front, back, material, profile=None, both=True):
    """A closed prism. Further away the face toward the house is left out."""
    verts, faces = parts.setdefault((name,material), ([],[]))
    k,n = len(verts),len(front)
    verts.extend(front+back)
    if profile is not None and n>6:
        for tri in cap_triangles(profile):
            faces.append(tuple(k+i for i in tri))
            if both: faces.append(tuple(k+n+i for i in reversed(tri)))
    else:
        faces.append(tuple(range(k,k+n)))
        if both: faces.append(tuple(reversed(range(k+n,k+2*n))))
    for i in range(n):
        a,b = k+i,k+(i+1)%n
        faces.append((a,a+n,b+n,b))


class Elevation:
    def __init__(self, name, a=(0,0), b=(1,0)):
        self.name, self.a = name,a
        dx,dy = b[0]-a[0],b[1]-a[1]
        self.w = hypot(dx,dy)
        self.u,self.v = dx/self.w,dy/self.w

    def point(self,x,y,z):
        return (self.a[0]+x*self.u-y*self.v,self.a[1]+x*self.v+y*self.u,z)

    def panel(self,poly,y,Y,m):
        if clockwise(poly):
            poly=poly[::-1]
        front,back=[[self.point(x,t,z) for x,z in poly] for t in (y,Y)]
        if LEVEL>1 and Y-y<=.06:
            verts,faces=parts.setdefault((self.name,m),([],[]))
            faces.append(tuple(range(len(verts),len(verts)+len(front))))
            verts.extend(front)
        else:
            solid(self.name,front,back,m,poly,both=not LEVEL or self.name in SEEN_BEHIND)

    def box(self,x,X,y,Y,z,Z,m):
        self.panel([(x,z),(X,z),(X,Z),(x,Z)],y,Y,m)

    def bar(self,x,z,X,Z,w,y,Y,m):
        k=w/(2*hypot(X-x,Z-z))
        a,b=(Z-z)*k,(x-X)*k
        self.panel([(x+a,z+b),(X+a,Z+b),(X-a,Z-b),(x-a,z-b)],y,Y,m)


def cells(polygons, holes=False):
    # CDT labels every triangle with the set of polygons covering it.
    pts,loops=[],[]
    for path in polygons:
        if clockwise(path):
            path=path[::-1]
        loops.append(list(range(len(pts),len(pts)+len(path))))
        pts.extend(path)
    points,_,triangles,_,_,ids=delaunay_2d_cdt(pts,[],loops,1,.00001)
    filled=[face for face,orig in zip(triangles,ids) if orig and (not holes or len(orig)%2)]
    edges=set()
    for face in filled:
        for i,j in zip(face,face[1:]+face[:1]):
            if (j,i) in edges: edges.remove((j,i))
            else: edges.add((i,j))
    return points,filled,sorted(edges)


def tracery(f,polygons,y,Y,m):
    if LEVEL: return
    # Unite the strokes, then simplify tiny cuts at crossings before
    # extruding the lead. The second triangulation keeps the openings.
    points,_,edges=cells(polygons)
    successor=dict(edges)
    if len(successor)!=len(edges):
        raise ValueError('Lead strokes meet only at a point')
    loops=[]
    while successor:
        i=next(iter(successor))
        path=[]
        while i in successor:
            path.append(points[i])
            i=successor.pop(i)
        while len(path)>=3:
            size,index=min(((p-path[j-1]).length,j) for j,p in enumerate(path))
            if size>=.004: break
            path[index-1]=(path[index-1]+path[index])*.5
            path.pop(index)
        if len(path)>=3:
            loops.append(path)
    points,triangles,edges=cells(loops,holes=True)
    verts,faces=parts.setdefault((f.name,m),([],[]))
    k,n=len(verts),len(points)
    for t in (y,Y):
        verts.extend(f.point(x,t,z) for x,z in points)
    for face in triangles:
        faces.append(tuple(k+i for i in face))
        faces.append(tuple(k+n+i for i in reversed(face)))
    for i,j in edges:
        faces.append((k+i,k+n+i,k+n+j,k+j))


def ring(f,outer,inner,y,Y,m):
    """Extrude a frame with a hole. Each list winds around the opening."""
    verts,faces=parts.setdefault((f.name,m),([],[]))
    if clockwise(outer):
        outer,inner=outer[::-1],inner[::-1]
    k,n=len(verts),len(outer)
    for offset,loop in [(y,outer),(y,inner),(Y,outer),(Y,inner)]:
        verts.extend(f.point(x,offset,z) for x,z in loop)
    for i in range(n):
        a,b=k+i,k+(i+1)%n
        faces.extend([(a,b,b+n,a+n),(a+3*n,b+3*n,b+2*n,a+2*n),
                      (a,a+2*n,b+2*n,b),(a+n,b+n,b+3*n,a+3*n)])


def stroke(line,width):
    # Offset both sides of a polyline at the bisectors.
    def normal(a,b):
        dx,dz=b[0]-a[0],b[1]-a[1]
        return dz/hypot(dx,dz),-dx/hypot(dx,dz)
    normals=[normal(a,b) for a,b in zip(line,line[1:])]
    sides=[[],[]]
    for i,(x,z) in enumerate(line):
        a,b=normals[max(0,i-1)]
        c,d=normals[min(i,len(normals)-1)]
        h=width/(2*(1+a*c+b*d))
        for points,sign in zip(sides,(1,-1)):
            points.append((x+sign*h*(a+c),z+sign*h*(b+d)))
    return sides[0]+sides[1][::-1]


def ribbon(f,line,width,y,Y,m):
    f.panel(stroke(line,width),y,Y,m)


def window(f,c,w,b,t,fabric,transom=False,opening=None,lower_gap=.05,drop=0,rail=True):
    if LEVEL: return plain_window(f,c,w,b,t,fabric,transom,rail)
    B=f.box
    l,r=c-w/2,c+w/2
    h=t-.34 if transom else t
    mid=h-(h-b)*(.40 if transom else .48)
    B(l,r,-.046,.015,b+.005,t-.005,glass)
    # Continuous folded fabric. Each gap is half the opening, relative to the sash.
    def curtain(side,z,Z,gap,flare):
        a=c+side*(w/2-.012)
        def fold(i):
            u=i/12
            x=a+(c+side*w*gap-a)*u
            amplitude=.009
            y=-.074+amplitude*(cos(i*pi)+.2*sin(i*3.4))
            return f.point(x+side*flare*u,y,z),f.point(x,y,Z)
        z+=.012
        Z-=.012
        # Close the pleats with one flat back hidden in the glazing.
        low,high=map(list,zip(*(fold(i) for i in range(13))))
        def cap(ring):
            for i in range(12,-1,-4):
                x,y,tz=ring[i]
                depth=(x-f.a[0])*(-f.v)+(y-f.a[1])*f.u
                ring.append((x-f.v*(-.028-depth),y+f.u*(-.028-depth),tz))
        cap(low)
        cap(high)
        # In a local plan view the two caps have the same triangulation.
        profile=[(x*f.u+y*f.v,-x*f.v+y*f.u) for x,y,_ in low]
        if side>0:
            low.reverse()
            high.reverse()
            profile.reverse()
        solid(f.name,high,low,fabric,profile)
    for side in (-1,1):
        curtain(side,b,mid,lower_gap,.025)
        if opening is not None:
            curtain(side,mid,h-drop,opening,.012)
    for x,s in [(l,-1),(r,1)]:
        B(x-.033,x+.033,-.118,-.035,b,t,sash)
        x+=s*.098
        B(x-.07,x+.07,-.135,.012,b-.08,t+.08,cream)
        B(x-.044,x+.044,-.16,-.13,b-.07,t+.06,white)
    for z in [b]+([mid] if rail else [])+[h]+([t] if transom else []):
        B(l-.03,r+.03,-.13,-.048,z-.028,z+.028,sash)
    B(l-.19,r+.19,-.215,.015,b-.117,b-.055,cream)
    B(l-.17,r+.17,-.169,.023,b-.059,b-.018,white)
    B(l-.18,r+.18,-.17,.019,t+.025,t+.09,white)
    if transom:
        # Smoked glass, mirrored C-scrolls and interlocking lozenges.
        smoked=dark
        B(l+.024,r-.024,-.052,-.042,h+.025,t-.025,smoked)
        strokes=[]
        for side in (-1,1):
            for sign in (-1,1):
                def line(a,b,d=.017):
                    x,z=c+side*a[0],h+.17+sign*a[1]
                    X,Z=c+side*b[0],h+.17+sign*b[1]
                    strokes.append(stroke([(x,z),(X,Z)],d))
                def curl(i):
                    angle=i*pi/14
                    radius=.116-.00245*i
                    return (.287+radius*cos(angle),.048+radius*.72*sin(angle))
                curl_path=[(c+side*x,h+.17+sign*z)
                           for x,z in (curl(j*34/19) for j in range(20))]
                strokes.append(stroke(curl_path,.017))
                line((0,.121),(.148,0),.021)
                line((.116,.123),(.253,0))
                line((.116,.123),(.014,.024))
                line((.397,.048),(.502,.124))
                line((.397,.048),(.475,0))
                line((.48,0),(.597,.112),.012)
        tracery(f,strokes,-.081,-.05,lead)


def tiers(name,plan,z,levels):
    """Parallel courses with nested plans. Keep only the exposed ledges."""
    v,faces,materials=[],[],[]
    def add(points,m):
        faces.append(points)
        materials.append(m)
    def layer(h,d):
        k=len(v)
        v.extend((*p,h) for p in plan(d))
        return list(range(k,len(v)))
    prev=None
    for top,d,m in levels:
        bottom=layer(z,d)
        above=layer(top,d)
        if prev is None:
            add(bottom[::-1],m)
        for i in range(len(bottom)):
            j=(i+1)%len(bottom)
            if prev is not None:
                add((prev[i],prev[j],bottom[j],bottom[i]),m)
            add((bottom[i],bottom[j],above[j],above[i]),m)
        prev,z=above,top
    add(above,m)
    painted_mesh(name,v,faces,materials)


def painted_mesh(name,v,faces,materials):
    for m in dict.fromkeys(materials):
        own=[q for q,p in zip(faces,materials,strict=True) if p==m]
        used={i:j for j,i in enumerate(dict.fromkeys(i for q in own for i in q))}
        verts,out=parts.setdefault((name,m),([],[]))
        k=len(verts)
        verts.extend(v[i] for i in used)
        out.extend(tuple(k+used[i] for i in q) for q in own)


def thin(profile):
    """A turning seen across the street: its ends, its thickest and its thinnest."""
    inner=profile[1:-1]
    keep=sorted({max(inner,key=lambda p:p[1]),min(inner,key=lambda p:p[1])})
    return [profile[0],*keep,profile[-1]]


def plain_window(f,c,w,b,t,fabric,transom,rail):
    """The same window without its folds, leading and inner mouldings."""
    B=f.box
    l,r=c-w/2,c+w/2
    h=t-.34 if transom else t
    B(l,r,-.046,.015,b,t,glass)
    for x,X in ((l+.02,l+.32*w),(r-.32*w,r-.02)):
        B(x,X,-.07,-.05,b+.02,h-.02,fabric)
    if transom: B(l+.024,r-.024,-.06,-.05,h+.025,t-.025,lead)
    for x,s in [(l,-1),(r,1)]:
        B(x-.033,x+.033,-.118,-.035,b,t,sash)
        x+=s*.098
        B(x-.07,x+.07,-.15,.012,b-.08,t+.08,white)
    for z in [b]+([h-(h-b)*(.40 if transom else .48)] if rail else [])+[h]+([t] if transom else []):
        B(l-.03,r+.03,-.13,-.048,z-.028,z+.028,sash)
    B(l-.19,r+.19,-.215,.015,b-.117,b-.018,cream)
    B(l-.18,r+.18,-.17,.019,t+.025,t+.09,white)


def shell():
    # Continuous envelope. Trace each setback on both the wall and its
    # exposed ledge so there are no internal floor caps.
    l,r,k=L,R,K
    # The mapped outline behind the front, less its last corner on the left wall.
    rear=[(r,0),*[p for p in H['ring'][2:] if p[1]>.1 and not (abs(p[0]-l)<.1 and p[1]<6.9)],(l,6.03)]
    skirt=[(l,-1.12),(-1.01*k,-1.12),(-1.01*k,.63),(-.14*k,.63)]
    pocket=[(-.14*k,1.1),(2.47*k,1.1),(2.47*k,0)]
    porch=[(l,.64),(-1.08*k,.64),(-1.08*k,0)]
    vertices,faces=[],[]
    def face(*pts):
        for p in pts:
            if p not in vertices: vertices.append(p)
        faces.append(tuple(vertices.index(p) for p in pts))
    def level(path,z):
        return [(*p,z) for p in path]
    def wall(path,b,t):
        for a,c in zip(path,path[1:]):
            face((*a,b),(*c,b),(*c,t),(*a,t))
    F=FOOT
    face(*level(skirt+pocket+rear,F)[::-1])
    wall(rear,F,9.25)
    face((*rear[-1],F),(l,-1.12,F),(l,-1.12,2.23),(l,.64,2.23),
         (l,.64,5.6),(l,0,5.6),(l,0,9.25),(*rear[-1],9.25))
    wall(skirt[:2],F,2.23)
    a,b,c,d=-1.01*k,-.14*k,-.19*k,2.47*k
    face((a,-1.12,F),(a,.63,F),(a,.63,2.23),(a,0,2.23),(a,-1.12,2.23))
    face((a,.63,F),(b,.63,F),(b,.63,1.93),(c,.63,1.93),(c,.63,2.23),(a,.63,2.23))
    wall([skirt[-1],pocket[0]],F,1.93)
    face((c,0,2.23),(c,.63,2.23),(c,.63,1.93),(c,0,1.93))
    wall(pocket,F,1.93)
    face(*level([(c,0),(c,.63),(b,.63)]+pocket,1.93))
    face((d,0,F),(r,0,F),(r,0,9.25),(l,0,9.25),(l,0,5.6),
         (-1.08*k,0,5.6),(-1.08*k,0,2.23),(a,0,2.23),(c,0,2.23),(c,0,1.93),(d,0,1.93))
    face(*level(skirt[:2]+[(a,0)]+porch[::-1],2.23))
    face(*level([(a,.63),(c,.63),(c,0),(a,0)],2.23))
    wall(porch,2.23,5.6)
    face(*level(porch+[(l,0)],5.6))
    face(*level([(l,0)]+rear,9.25))
    parts['House',butter]=(vertices,faces)


def skin():
    """Clapboards, corner boards and their caps over the envelope."""
    f=Elevation('Front wall')
    B=f.box
    if not LEVEL:
        siding(f,-3.14,3.14,0,6.04,8.76)
        siding(f,-3.15,-1.095,.64,2.26,5.58)
        siding(f,-1.07,3.15,0,2.26,5.58)
        for l,r,y in [(-3.15,-1.02,-1.12),(-.98,-.16,.63),(2.48,3.15,0)]:
            siding(f,l,r,y,-.49,2.21)
        side=Elevation('Skirt return',(-1.01,-1.12),(-1.01,.63))
        siding(side,.01,side.w-.035,0,-.49,2.21)
        siding(Elevation('Porch recess',(-1.08,.64),(-1.08,0)),.035,.63,0,2.26,5.58)
        # Continue the front courses around the visible corners.
        for x,d in [(-3.164,-1),(3.164,1)]:
            side=Elevation('Side wall',(x,0),(x,d))
            for y,b,t in [(0,5.61,9.215),(.64 if d<0 else 0,2.25,5.59),
                          (-1.12 if d<0 else 0,-.48,2.21)]:
                siding(side,*sorted([(y+.01)*d,d*6.01]),0,b,t)
        for z in (5.34,5.42,6.17,8.12,8.63):
            B(3.01,3.204,-.117,.085,z,z+.055,cream)
    B(-1.085,-.97,-1.164,-1.07,-.5,2.2,cream)
    B(-3.16,-3.04,-.06,.04,5.8,8.9,white)
    B(3.02,3.16,-.06,.04,2.22,8.9,white)
    B(3.07,3.18,-.084,.07,2.202,8.91,white)
    if H['valance']=='slats':
        dots(f,3.09,-.115,-.08)


def siding(f,l,r,y,b,t):
    # One folded skin, including a continuous backing inside the wall.
    end=Elevation(f.name+' boards',f.point(l,y,0)[:2],f.point(l,y+.1,0)[:2])
    edge=[(.008,b)]
    z=b
    while z<t-.001:
        Z=min(z+.218,t)
        edge.extend([(-.023,z),(-.004,Z)])
        z=Z
    end.panel(edge+[(.008,t)],l-r,0,butter)


def dots(f,x,y,Y):
    for i in range(7):
        z=6.3+i*.33
        f.panel([(x+.038*cos(a*pi/3),z+.038*sin(a*pi/3)) for a in range(6)],y,Y,accent)


GARAGE={'panels':[(-.23,.15,None),(.2,.57,None),(.64,.95,None),(1.02,1.39,None),(1.44,1.83,None)],
        'lights':[(-.23,.15,None),(.2,.57,None),(.64,.95,1),(1.02,1.39,None),(1.44,1.83,None)],
        'grid':[(-.23,.15,None),(.2,.57,None),(.64,.95,1),(1.02,1.39,1),(1.44,1.83,1)]}
BAY=[(-.66,0),(.265,-1.12),(2.105,-1.12),(3.02,0)]
def bay():
    def course(d):
        a,b,c,e=BAY
        return [(a[0]-d,.015+d*.35),(b[0]-.48*d,b[1]-d),
                (c[0]+.48*d,c[1]-d),(e[0]+d,.015+d*.35)]
    tiers('Bay courses',course,1.91,
          [(2.02,.045,cream),(2.10,.105,white),(2.19,.06,cream),
           (2.51,0,cream),(2.58,.085,white),(2.67,.05,white),
           (5.22,0,cream),(5.29,.035,cream),(5.35,.09,white),
           (5.43,.15,cream),(5.63,.12,white),(5.76,.055,cream),
           *BAND[H['band']],(8.79,0,cream)])
    for i,(a,b) in enumerate(zip(BAY,BAY[1:])):
        f=Elevation('Bay lights '+str(i),a,b)
        w=f.w
        for bot,top in [(2.86,4.93),(6.47,8.54)]:
            if i==1:
                window(f,w/2+.035,1.29,bot,top,lace,H['transom'],
                       .085 if bot>5 else .205,.034,.155 if bot>5 else .03,rail=H['rail'])
            elif i==0:
                window(f,w/2+.022,.96,bot,top,shaded_linen,lower_gap=.012)
            else:
                window(f,w/2+.022,.96,bot,top,sheer,opening=.065 if bot>5 else .018,
                       lower_gap=.005,drop=.095 if bot>5 else 0)
            if i==1:
                for x in (.035,w-.035):
                    f.box(x-.082,x+.082,-.207,-.04,bot-.105,bot-.03,white)
                    for z,Z,d,width in [(top-.046,top+.006,.184,.145),
                                        (top+.006,top+.062,.212,.185),
                                        (top+.062,top+.104,.245,.226)]:
                        f.box(x-width/2,x+width/2,-d,-.14+.45*d,z-.005,Z,white)
            for x in [.052,w-.052]:
                f.box(x-.06,x+.06,-.105,.035,bot-.14-.006*(i==1),top+.1+.006*(i==1),white)
        bay_band(f,i,w)
        f.box(.058,w-.058,-.055,.01,5.004,5.215,white)
        f.box(.137,w-.137,-.07,-.05,5.048,5.177,accent)
        for l,r in [(.065,.35),(.385,w-.385),(w-.35,w-.065)]:
            f.box(l,r,-.055,.01,2.21,2.49,white)
            f.box(l+.044,r-.044,-.07,-.05,2.256,2.444,accent)
    window(Elevation('Left bedroom'),-1.89,.805,6.53,8.49,sheer,lower_gap=.006)


def turned(f,x,y,profile,m,n=16):
    # Keep more facets on the full-size columns than on small pendants.
    radius=max(r for z,r in profile)
    n=min(n,16 if radius>.15 else 12 if radius>.07 else 6)
    if LEVEL:
        n=min(n,6 if radius>.07 else 4)
        if len(profile)>4: profile=thin(profile)
    verts,faces=parts.setdefault((f.name,m),([],[]))
    k=len(verts)
    for j,(z,r) in enumerate(profile):
        for i in range(n):
            a=2*pi*i/n
            verts.append(f.point(x+r*cos(a),y+r*sin(a),z))
            if j:
                u=k+(j-1)*n+i
                v=k+(j-1)*n+(i+1)%n
                faces.append((u,v,v+n,u+n))
    for base,(z,r),direction in [(k,profile[0],-1),(len(verts)-n,profile[-1],1)]:
        loop=list(range(base,base+n))[::direction]
        if r<.026:
            centre=len(verts)
            verts.append(f.point(x,y,z))
            faces.extend((i,j,centre) for i,j in zip(loop,loop[1:]+loop[:1]))
        else:
            faces.append(tuple(loop))


def column(f,x):
    # A single post carries the two adjacent springings.
    for z,Z,w in [(2.22,2.63,.268),(2.63,2.667,.294),(2.667,2.699,.314),
                  (2.699,2.74,.279),(4.094,4.123,.274),(4.123,4.16,.308),
                  (4.16,4.18,.323),(4.18,4.2,.345)]:
        f.box(x-w/2,x+w/2,.105-w/2,.105+w/2,z-.005,Z+.008,white)
    turned(f,x,.105,[(2.735,.128),(2.765,.129),(2.79,.111),(2.8,.096),
                     (2.818,.107),(2.838,.107),(2.854,.093),(2.88,.089),
                     (3.88,.076),(3.897,.089),(3.925,.089),(3.939,.076),
                     (3.971,.08),(4.017,.097),(4.055,.122),(4.074,.116),
                     (4.098,.139)],white,24)
    if LEVEL: return
    # Rolled corners rising from the bell beneath the square abacus.
    if f.name=='Porch return':
        return  # Plain capital facing the neighbouring wall.
    for i in range(4):
        if x>0 and i==0: continue  # Enclosed by the bay.
        a=pi/4+i*pi/2
        turned(f,x+.116*cos(a),.105+.116*sin(a),
               [(3.99,.011),(4.025,.032),(4.057,.048),(4.074,.048),
                (4.087,.037)],white,12)
    for side in (-1,1):
        def volute(k):
            a=k*pi/8
            r=.042-.00155*k
            return x+side*(.084+r*cos(a)),4.055+r*sin(a)
        ribbon(f,[volute(j*21/15) for j in range(16)],.011,-.036,.017,cream)


def arcade(f,left,right,lattice=False):
    c=(left+right)/2
    N=8 if LEVEL else 24
    radius=(right-left)/2-.098
    def arc(i,d):
        a=pi*i/N
        return c+(radius+d)*cos(a),4.2+(.84+d)*sin(a)
    bands=[(0,.034,-.044,.22,white),(.033,.05,-.062,.012,cream)]
    if lattice:
        bands=[(0,.047,-.095,.08,white),(.046,.059,-.104,.012,cream)]
    def curve(d):
        return [arc(i,d) for i in range(N+1)]
    if not lattice:
        top=5.50 if f.name=='Porch return' else 5.49
        f.panel([(right,4.19),(right,top),(left,top),(left,4.19)]
                +curve(.016)[::-1],0,.21,butter)
    for d,D,y,Y,m in bands:
        inner,outer=curve(d),curve(D)
        if d or f.name=='Porch return':
            for path in (inner,outer):
                for i in (0,-1): path[i]=(path[i][0],4.194-(.01 if f.name=="Porch return" else 0)-(.005 if d else 0))
        f.panel(inner+outer[::-1],y,Y,m)
    for x,s in [(left,1),(right,-1)]:
        if not lattice and f.name!='Porch return' and not LEVEL and H['porch']=='arched':
            # Pierced scrolls in the upper corners of the spandrel.
            u=x+s*.19
            f.panel([(u+s*a,z) for a,z in [(0,5.11),(.02,5.31),(.46,5.31),
                     (.36,5.265),(.27,5.27),(.21,5.22),(.12,5.24),(.08,5.14)]],
                    -.03,.004,accent)
            for a,z,r in [(.09,5.235,.076),(.227,5.255,.044)]:
                def pt(k,R):
                    return u+s*(a+R*cos(k*pi/6)),z+R*sin(k*pi/6)
                ring(f,[pt(j,r) for j in range(12)],[pt(j,r*.48) for j in range(12)],-.057,-.024,accent)
                f.panel([pt(j,r*.46) for j in range(12)],-.04,-.029,butter)
    if lattice:
        # Clip each picket and rail to the same ellipse as the moulding.
        for i in range(1,9):  # The end stiles are already solid.
            x=left+(right-left)*i/9
            h=.84*max(0,1-((x-c)/radius)**2)**.5
            f.box(x-.021,x+.021,-.073,-.042,4.21+h,5.49,white)
        for i in range(9):
            z=5.445-i*.146
            dx=radius*max(0,1-((z-4.2)/.84)**2)**.5
            if dx==0:
                f.box(left-.02,right+.02,-.078,-.047,z,z+.039,white)
            else:
                f.box(left,c-dx,-.078,-.047,z,z+.039,white)
                f.box(c+dx,right,-.078,-.047,z,z+.039,white)
        for x in (left,right):
            f.box(x-.034,x+.034,-.109,.082,4.185,5.5,white)
            f.box(x-.063,x+.063,-.126,.11,5.4,5.475,cream)


def bracket(f,x,s,w):
    # A sawn ogee with a thin proud face and radiating flutes.
    edge=[(0,8.115),(.09,8.115),(.115,8.18),(.14,8.24),(.18,8.28),
          (.23,8.299),(.30,8.302),(.37,8.314),(.43,8.345),(.5,8.405),
          (.56,8.465),(.61,8.499),(.66,8.51),(.70,8.504),(.74,8.477),
          (.81,8.39),(.878,8.39),(.896,8.412),(.94,8.42),
          (1,8.42),(1,8.69),(0,8.69)]
    f.panel([(x+s*w*u,z) for u,z in edge],-.072,.203,white)
    if f.name=='Porch return' or LEVEL: return
    # Rounded scallop moulding and a compact fan with tapered ribs.
    ribbon(f,[(x+s*w*(u+.005),z+.012) for u,z in edge[:17]],.026,-.087,-.067,white)
    u=x+s*w*.158
    def ray(t,r):
        return (u+s*w*.455*r*cos(t),8.607-.218*r*sin(t))
    f.panel([ray(.045+j*.218,1) for j in range(8)]+[ray(1.57,.06),ray(.045,.06)],
            -.078,-.068,H_fan)
    for j in range(7):
        a=.045+j*.218
        f.panel([ray(a+.045,.07),ray(a+.034,.995),ray(a+.174,.995),ray(a+.156,.07)],
                -.086,-.069,cream)
    for u,z in [(.055,8.115),(.96,8.42)]:
        X=x+s*w*u
        f.box(X-.055,X+.055,-.085,.125,z-.03,z+.032,white)
        turned(f,X,.008,[(z-.155,.009),(z-.131,.033),(z-.11,.045),
                          (z-.091,.044),(z-.074,.023),(z-.055,.026),
                          (z-.047,.05),(z-.022,.052)],white,14)


def door():
    if LEVEL: return plain_door()
    f=Elevation('Entry door',(0,.61),(1,.61))
    B=f.box
    B(-2.74,-1.13,-.07,.05,2.25,4.93,white)
    B(-2.67,-1.2,-.1,-.065,4.45,4.87,glass)
    B(-2.24,-1.22,-.112,-.08,2.27,4.37,door_paint)
    B(-2.096,-1.364,-.135,-.11,3.414,4.248,door_paint)
    frost=mat('glass.5')
    B(-2.026,-1.434,-.146,-.134,3.49,4.17,frost)
    for x in (-2.045,-1.415):
        B(x-.018,x+.018,-.16,-.132,3.456,4.204,cream)
    for z in (3.475,4.185):
        B(-2.03,-1.43,-.165,-.127,z-.017,z+.017,cream)
    for z in [2.42,2.9]:
        B(-2.13,-1.33,-.135,-.11,z,z+.38,door_paint)
    for x in [-2.7,-2.27,-1.18]:
        B(x-.044,x+.044,-.155,-.06,2.24,4.94,white)
    f.panel([(-2.48+.126*cos(i*pi/16),3.86+.34*sin(i*pi/16)) for i in range(32)],-.14,-.094,glass)
    B(-1.752,-1.711,-.16,-.114,3.095,3.19,gold)
    for r,h,y,m in [(.16,.38,-.129,cream),(.145,.367,-.138,white)]:
        f.panel([(-2.48+r*cos(i*pi/20),3.86+h*sin(i*pi/20)) for i in range(40)],y,y+.042,m)
    B(-2.626,-2.335,-.118,-.08,2.51,3.35,cream)
    B(-2.597,-2.364,-.133,-.096,2.56,3.30,white)
    B(-1.41,-1.34,-.19,-.105,3,3.1,gold)


def basement():
    f=Elevation('Garage')
    B=f.box
    # Portal beneath the bay. The jambs turn back to the door behind
    # the main wall line. Three lights sit below a solid head panel.
    left,right=-.14,2.47
    face,back=-.68,.47
    B(left-.01,right+.01,back,1.11,-.35,1.94,garage)
    for i in range(3):
        x=left+i*.87
        for z,Z,m in GARAGE[H['garage']]:
            B(x+.035,x+.835,back-.024,back+.01,z,Z,glass if m else garage)
        if i: B(x-.029,x+.029,back-.052,back+.006,.585,1.015,white)
    for z in (.581,.966):
        B(left+.006,right-.006,back-.05,back+.011,z,z+.045,white)
    # The uphill jamb returns to the side wall under the splayed bay.
    for x,y in ((left,face),(right,-.18)):
        B(x-.08,x+.08,y-.055,y+.09,-.3,1.97,white)
        B(x-.074,x+.074,y+.08,back+.02,-.29,1.96,recess)
    support=Elevation('Garage bracket',(right,0),(right,1))
    support.panel([(face,1.83),(-.18,1.83),(-.18,1.47),
                   (-.27,1.49),(-.38,1.66),(-.52,1.75),(face,1.77)],-.075,.075,cream)
    B(left-.061,right+.061,face+.005,back+.015,1.82,1.95,recess)
    B(left-.087,right+.087,face-.035,face+.1,1.81,1.932,cream)
    stairs()


def shingles(f,start,end,peak,span,rows):
    # Both pitches and all weather laps on one deck.
    pitch=(peak-9.32)/span
    if LEVEL: return plain_roof(f,start,end,peak,span)
    edge=[(0,peak+.106)]
    for i in range(1,rows+1):
        x=i*span/rows
        z=peak+.116-x*pitch
        edge.extend([(x,z),(x,z-.01)])
    edge[-1]=(span,9.22)
    profile=[(-x,z) for x,z in edge[:0:-1]]+edge+[(0,peak-.10)]
    # The exposed skin carries the changes of tone. Split the long laps
    # only at changes, and join mismatched courses across the vertical lip.
    shades=[shingle]*3
    key=(f.name,shades[1])
    verts,faces=parts[key]=([],[])
    def add(face,m=shades[1]):
        faces.append(face)
    def course(row):
        cuts=[start]
        tones=[]
        for j in range(int((end-start)/.405)+2):
            y=start+(j-.5*(row%2))*.405
            if y>=end-.03: break
            # Occasional light and dark shingles, staggered by half a unit.
            seed=(17*row+31*j+11*row*j+7*j*j+13*row*row)%37
            m=shades[0] if seed==0 else shades[2] if seed in (3,4) else shades[1]
            if tones and m==tones[-1]: continue
            if tones: cuts.append(y)
            tones.append(m)
        return cuts+[end],tones
    courses=[course(i) for i in range(rows)]
    n=len(profile)
    # Clockwise in elevation, from the left eave up to the ridge.
    ridge=2*rows
    lines=[]
    for i,(x,z) in enumerate(profile):
        dist=abs(i-ridge)
        cuts=courses[dist//2][0] if dist<2*rows else [start,end]
        lines.append([(t,len(verts)+j) for j,t in enumerate(cuts)])
        verts.extend(f.point(x,t,z) for t in cuts)
    # Front and rear end caps
    for tri in cap_triangles(profile):
        add(tuple(lines[i][0][1] for i in tri))
        add(tuple(lines[i][-1][1] for i in reversed(tri)))
    for i,line in enumerate(lines):
        other=lines[(i+1)%n]
        dist=min(abs(i-ridge),abs(i+1-ridge))
        tones=courses[dist//2][1] if dist<2*rows and dist%2==0 else None
        j=k=0
        while j+1<len(line) or k+1<len(other):
            a=line[j][1]
            b=other[k][1]
            left=line[j+1][0] if j+1<len(line) else float('inf')
            right=other[k+1][0] if k+1<len(other) else float('inf')
            if left==right:
                add((a,b,other[k+1][1],line[j+1][1]),tones[j] if tones else shades[1])
            elif left<right:
                add((a,b,line[j+1][1]))
            else:
                add((a,b,other[k+1][1]))
            j+=int(left<=right)
            k+=int(right<=left)
    z=peak+.132
    f.panel([(-.13,z-.13*pitch),(0,z),(.13,z-.13*pitch),
             (.13,z-.13*pitch-.044),(0,z-.044),(-.13,z-.13*pitch-.044)],
            start-.015,end+.01,shingle)



def plain_roof(f,start,end,peak,span):
    pitch=(peak-9.32)/span
    f.panel([(-span,9.33),(-span,9.22),(0,peak-.02),(span,9.22),(span,9.33),(0,peak+.12)],start,end,shingle)


def post(f,x):
    for z,Z,w in [(2.22,2.30,.30),(2.30,3.0,.25),(3.0,3.07,.30),(3.07,4.6,.18),(4.6,4.66,.24),(4.66,4.84,.20),(4.84,4.93,.29)]:
        f.box(x-w/2,x+w/2,.105-w/2,.105+w/2,z-.004,Z+.004,white)
    if not LEVEL:
        f.box(x-.075,x+.075,-.032,-.018,2.42,2.9,accent)
        for i in (-1,0,1): f.box(x+i*.05-.012,x+i*.05+.012,.006,.02,3.12,4.55,cream)


def rods(f,l,r,z,Z,step,y,m,width):
    """Turned spindles between two rails, or plain sticks from further off."""
    n=max(2,round((r-l)/step))
    h=Z-z
    for i in range(n):
        x=l+(i+.5)*(r-l)/n
        if LEVEL: f.box(x-width*.8,x+width*.8,y-width*.8,y+width*.8,z,Z,m)
        else: turned(f,x,y,[(z-.01,width),(z+.12*h,width),(z+.2*h,width*.45),(z+.45*h,width*1.15),(z+.55*h,width*1.15),
                            (z+.8*h,width*.45),(z+.88*h,width),(Z+.01,width)],m,8)


def header(f,l,r,kind):
    """What spans two porch posts that carry no arch."""
    f.box(l,r,-.01,.20,5.33,5.5,white)
    f.box(l+.2,r-.2,-.028,-.005,5.375,5.46,accent)
    f.box(l,r,.03,.18,4.9,4.955,white)
    if kind=='slats':
        n=round((r-l-.24)/.1)
        for i in range(n):
            x=l+.12+(i+.5)*(r-l-.24)/n
            f.box(x-.026,x+.026,.07,.13,4.95,5.335,white)
    else:
        rods(f,l+.12,r-.12,4.95,5.335,.115,.105,spindle,.036)


def balustrade(f,l,r,style,ends,z=5.84):
    Z=z+.52
    f.box(l,r,.0,.13,z+.03,z+.09,white)
    f.box(l,r,-.02,.15,Z-.07,Z,white)
    if style=='turned': rods(f,l+.06,r-.06,z+.085,Z-.065,.135,.065,spindle,.036)
    elif style=='squares':
        n=round((r-l)/.15)
        w=(r-l)/n
        for i in range(n+1):
            x=l+i*w
            f.box(x-.022,x+.022,.035,.095,z+.085,Z-.065,white)
            if i<n:
                h=z+(.21 if i%2 else .31)
                f.box(x+.01,x+w-.01,.045,.085,h-.022,h+.022,white)
    else:
        n=round((r-l)/.26)
        w=(r-l)/n
        for i in range(n):
            x=l+(i+.5)*w
            a,b,c=z+.085,(z+Z)/2+.01,Z-.065
            for s,y in ((1,.03),(-1,.055)):
                f.bar(x-s*w/2,a,x+s*w/2,c,.036,y,y+.05,white)
            if not LEVEL:
                circle=lambda q:[(x+q*cos(j*pi/6),b+q*sin(j*pi/6)) for j in range(12)]
                ring(f,circle(.105),circle(.066),.015,.12,white)
    for x in ends:
        f.box(x-.075,x+.075,-.035,.165,z-.01,Z+.04,white)
        turned(f,x,.065,[(Z+.024,.07),(Z+.07,.035),(Z+.13,.072),(Z+.19,.072),(Z+.25,.02)],white,10)


def bay_band(f,i,w):
    # On the left splay these would be inside the porch cornice.
    if i==0 or H['band']=='skirt': return
    if H['band']=='squares':
        count=(0,6,5)[i]
        for j in range(count):
            x=w*(j+.5)/count
            # An inset behind a mitred, raised white surround.
            f.box(x-.07,x+.07,-.027,.01,5.902,6.05,accent)
            if LEVEL: continue
            def rect(w,h):
                return [(x+i*w,5.9765+j*h) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            ring(f,rect(.117,.1205),rect(.062,.0665),-.053,.005,white)
        return
    for l,r in [(.05,.27),(.35,w-.35),(w-.27,w-.05)] if i==1 else [(.12,w-.12)]:
        f.box(l,r,-.03,.01,5.86,6.09,accent if accent!=butter else white)
        f.box(l+.045,r-.045,-.05,-.025,5.905,6.045,panel)


BAND={'squares':None,'panels':None,'skirt':None}


def porch():
    f=Elevation('Entrance', (0,-1.12),(1,-1.12))
    B=f.box
    left,mid,right=-2.96,-1.105,.205
    kind=H['porch']
    ret=Elevation('Porch return',(-3.065,.64),(-3.065,-1.12))
    if kind=='arched':
        for x in (left,mid,right): column(f,x)
        arcade(f,left,mid)
        arcade(f,mid,right,True)
        column(ret,.105)
        arcade(ret,.105,1.655)
    elif kind=='single':
        for x in (left,mid): column(f,x)
        post(f,right)
        arcade(f,left,mid)
        B(left+.2,mid-.2,-.03,.004,5.17,5.4,ochre)
        header(f,mid+.05,right,'spindle')
        column(ret,.105)
        arcade(ret,.105,1.655)
    else:
        for x in (left,mid,right): post(f,x)
        header(f,left,mid-.01,kind)
        header(f,mid+.01,right,kind)
        post(ret,.105)
        header(ret,.105,1.55,kind)
    # Short return balustrade between the porch posts.
    for z in (2.33,2.94):
        ret.box(.21,1.55,.036,.174,z,z+.075,white)
    rods(ret,.25,1.5,2.4,2.945,.18,.105,white,.045)

    def ledge(d):
        return [(-3.065-d,-1.12-d),(.25+d*.35,-1.12-d),
                (.25+d*.35,.61+d*.35),(-3.065-d,.61+d*.35)]
    steps=[(5.531,.075,cream),(5.573,.11,white),(5.625,.143,cream),(5.654,.126,white),(5.722,.185,line)]
    if LEVEL: steps=[(5.573,.1,white),(5.722,.185,line)]
    top=(ledge_skirt if H['band']=='skirt' else [(5.80,.12,white),(5.84,.08,cream)] if H['balcony']
         else [(5.93,.12,white),(6.07,.049,butter),(6.125,.02,cream)])
    tiers('Porch cornice',ledge,5.48,steps+top)
    if H['balcony']:
        balustrade(f,-2.99,.12,H['balcony'],(-2.99,-1.105,.12))
        balustrade(ret,.12,1.58,H['balcony'],())
    if H['band']=='skirt':
        # A small pediment over the steps.
        f.panel([(-2.35,5.9),(-.85,5.9),(-1.6,6.5)],-.335,.02,accent)
        ribbon(f,[(-2.42,5.93),(-1.6,6.56),(-.78,5.93)],.085,-.36,.0,white)
        f.box(-2.4,-.8,-.355,.01,5.875,5.945,white)
        for i in range(-3,4): 
            h=(.6-abs(i)*.16*.8)-.09
            f.box(-1.6+i*.16-.02,-1.6+i*.16+.02,-.346,-.33,5.94,5.9+h,white)
        for z,w in ((6.06,.5),(6.2,.32)): f.box(-1.6-w,-1.6+w,-.35,-.331,z-.018,z+.018,white)
    # What hangs from the eaves before the upper windows.
    B(-3.075,3.065,-.018,.16,8.63,8.71,white)
    if H['brackets']:
        bracket(f,-3.065,1,.87)
        bracket(f,.22,-1,.72)
        bracket(f,3.055,-1,.87)
        bracket(ret,1.52,-1,.74)
        for z in [8.372,8.645]:
            B(-2.21,-.48,-.069,.136,z,z+.044,white)
        rods(f,-2.21,-.48,8.41,8.651,.123,.03,spindle,.042)
    else:
        B(-2.93,.14,-.04,.13,8.17,8.225,white)
        for i in range(30):
            x=-2.9+i*.1035
            B(x-.026,x+.026,.01,.08,8.22,8.632,white)
        for x in (-2.985,.215,2.98):
            low=6.1 if x<1 else 8.05
            B(x-.08,x+.08,-.03,.14,low,8.635,white)
            B(x-.11,x+.11,-.06,.15,8.3,8.42,fan)
        dots(f,-2.985,-.055,-.025)
        dots(f,.215,-.055,-.025)
    door()


ledge_skirt=[]
def rows(top):
    return [(5.80,.355,'white'),(5.90,.30,'cream'),(6.0,.235,'white'),(6.10,.165,'cream'),(top,.09,'white')]


def plain_door():
    f=Elevation('Entry door',(0,.61),(1,.61))
    f.box(-2.74,-1.13,-.07,.05,2.25,4.93,white)
    f.box(-2.67,-1.2,-.1,-.065,4.45,4.87,glass)
    f.box(-2.24,-1.22,-.112,-.08,2.27,4.37,door_paint)
    f.box(-2.026,-1.434,-.146,-.11,3.49,4.17,mat('glass.5'))


def stairs():
    f=Elevation('Stairs')
    ground=H['sidewalk']+SLOPE*(2.04 if H['mirror'] else -2.04)
    toe_z=ground+.1
    foot=ground-.9
    landing=[(-3.13,-1.32),(-.96,-1.32),(-.96,-1.125),(-.18,-1.125),(-.18,.65),(-3.13,.65)]
    solid('Landing',[(*p,2.13) for p in landing],[(*p,2.27) for p in landing],stone)
    if not LEVEL: f.box(-1.01,-.17,-1.158,-1.1,2.09,2.15,cream)
    n,run,head=round((2.27-toe_z)/.185),.218,-1.32
    toe=head-n*run
    rise=(2.27-toe_z)/n
    flight=Elevation('Stairs',(-2.865,0),(-2.865,1))
    steps=[(head,foot)]
    for i in range(n):
        y=head-run*(i+1)
        z=2.27-(i+1)*rise
        steps.extend([(y+run,z),(y-.022,z),(y-.022,z-.027),(y,z-.027)] if not LEVEL else [(y+run,z),(y,z)])
    steps.extend([(toe,foot+.3),(toe-.21,foot+.3),(toe-.21,foot)])
    flight.panel(steps,-1.65,0,stone)
    for x in (-2.96,-1.12):
        side=Elevation('Stair cheek',(x,0),(x,1))
        side.panel([(toe-.01,foot+.02),(head+.01,foot+.02),(head+.01,2.19),(toe-.01,toe_z-.08)],-.099,.099,stair_red)
        side.bar(toe,toe_z-.08,head,2.19,.052,-.114,.114,stair_red)
        f.box(x-.106,x+.106,head-.07,head+.09,1.94,2.195,stair_red)
        turned(f,x,head,[(2.17,.119),(2.207,.119),(2.25,.093),
                         (2.273,.057),(2.282,.012)],stair_red)
        if H['newels']:
            f.box(x-.15,x+.15,toe-.16,toe+.14,foot+.04,toe_z+.62,stair_red)
            f.box(x-.18,x+.18,toe-.19,toe+.17,toe_z+.61,toe_z+.69,stair_red)


def rear_roof():
    # The taller ridge sits over the wider rear footprint. Its depth is
    # estimated from the second peak visible behind the front rake.
    back=[p for p in H['ring'] if p[1]>14]
    l,r,Y=min(p[0] for p in back),max(p[0] for p in back),max(p[1] for p in back)
    w,c=(r-l)/2,(l+r)/2
    f=Elevation('Rear gable',(c,0),(c+1,0))
    shingles(f,10.92,Y+.08,13.04,w-.023,31)
    # After the roof, which starts its material afresh.
    f.panel([(-w+.003,9.24),(w+.007,9.24),(0,13.04)],10.91,Y+.01,shingle)
    # Mitre the rake across the peak so no shingle ends show through.
    f.panel([(-w+.013,9.45),(0,13.17),(w-.013,9.45),(w-.013,9.29),
             (0,13.01),(-w+.013,9.29)],10.88,10.95,shingle)
    slate=H['chimney_paint']
    f.box(.365,.815,11.46,11.87,12.19,13.11,slate)
    f.box(.32,.86,11.41,11.92,13.08,13.155,dark)
    turned(f,.59,11.665,[(13.14,.23),(13.19,.31),(13.25,.325),
                         (13.3,.29),(13.36,.32),(13.44,.265),
                         (13.49,.15),(13.78,.137),(13.84,.145)],slate,24)
    # The lean strip over the wider rear, on whichever side it is.
    wide=[p for p in H['ring'] if p[0]>R+.1]
    if wide:
        y=min(p[1] for p in wide)
        q=[(R-.029,y-.025),(r+.025,y-.025),(r+.025,Y+.02),(R-.029,Y+.02)]
        solid('Rear strip',[(*p,9.23) for p in q],[(*p,9.36) for p in q],shingle)


def attic(f):
    B=f.box
    kind=H['attic']
    B(-.75,.75,-1.18,-1.02,9.47,11.09,cream)
    if kind=='pair':
        for x in (-.285,.285):
            B(x-.23,x+.23,-1.206,-1.17,9.86,10.98,glass)
            for a,b,z,Z in [(-.25,-.2,9.84,11.0),(.2,.25,9.84,11.0),(-.21,.21,9.845,9.89),(-.21,.21,10.4,10.45),(-.21,.21,10.95,10.995)]:
                B(x+a,x+b,-1.235 if b-a<.1 else -1.229,-1.168-.001*(b-a),z,Z,sash)
        B(-.03,.03,-1.25,-1.165,9.8,11.03,white)
        for s in (-1,1): B(s*.62-.09,s*.62+.09,-1.27,-1.165,9.55,11.05,white)
        B(-.36,.36,-1.207,-1.172,9.56,9.63,accent)
    else:
        B(-.54,.54,-1.206,-1.17,10.05,11.04,glass)
        # Pitched louvres, or a sash, in the recess between two engaged colonnettes.
        if kind=='vent':
            vent=Elevation('Vent blades',(-.518,0),(-.518,1))
            for z,h in [(10.08,.115),(10.28,.105),(10.475,.11),(10.635,.295)]:
                vent.panel([(-1.338,z),(-1.338,z+.036),(-1.223,z+h),
                            (-1.195,z+h),(-1.195,z+h-.046)],-1.036,0,cream)
                B(-.522,.522,-1.348,-1.315,z,z+.034,white)
        else:
            for a,b,z,Z in [(-.545,-.49,10.06,11.03),(.49,.545,10.06,11.03),(-.5,.5,10.5,10.56),(-.5,.5,10.98,11.025)]:
                B(a,b,-1.24 if b-a<.1 else -1.232,-1.168-.001*(b-a),z,Z,sash)
        for s in [-1,1]:
            x=.655*s
            B(x-.11,x+.11,-1.325,-1.15,9.462,10.046,white)
            B(x-.106,x+.106,-1.224,-1.14,10.036,11.11,cream)
            turned(f,x,-1.259,[(10.031,.127),(10.09,.127),(10.115,.108),
                   (10.15,.119),(10.18,.107),(10.905,.101),(10.92,.116),
                   (10.95,.106),(10.988,.135),(11.02,.14)],white,24)
            if not LEVEL:
                for z,w,d in [(10.005,.148,1.41),(10.055,.132,1.394),
                              (11.01,.145,1.405),(11.058,.161,1.425)]:
                    B(x-w,x+w,-d,-1.075-.25*(d-1.3),z-.006,z+.048,white)
            x=.274*s
            B(x-.204,x+.204,-1.207,-1.17,9.73,9.87,accent)
        B(-.056,.056,-1.262,-1.16,9.69,9.95,white)
        B(-.54,.54,-1.28,-1.15,9.91,10.025,cream)
        B(-.55,.55,-1.33,-1.155,10.018,10.065,white)
    B(-.526,.526,-1.256,-1.17,9.645,9.712,white)
    B(-.81,.81,-1.35,-1.1,11.036,11.138,cream)
    B(-.87,.87,-1.465,-1.06,11.13,11.21,white)


def crown():
    f=Elevation('Cornice')
    B=f.box
    def cornice(d):
        w=3.1+.3*(d-1.3)
        return [(-w,-d),(w,-d),(w,.14+.3*(d-1.3)),(-w,.14+.3*(d-1.3))]
    tiers('Cornice',cornice,8.68,
          [(8.75,1.21,white),(8.82,1.17,cream),(9.18,1.13,frieze),
           (9.24,1.24,cream),(9.32,1.41,fascia),(9.39,1.4,cream),(9.48,1.49,white)] if not LEVEL else
          [(8.80,1.19,white),(9.18,1.13,frieze),(9.24,1.24,cream),(9.32,1.41,fascia),(9.48,1.49,white)])
    for i in range(15):
        x=-2.8+i*.4
        B(x-.052,x+.052,-1.35,-1.11,9.115,9.215,dentil)
        if not LEVEL: B(x-.064,x+.064,-1.37,-1.10,9.184,9.218,dentil)
    if H['frieze'] and not LEVEL:
        # A running scroll under the dentils.
        ribbon(f,[(-2.95+i*5.9/96,8.965+.075*sin(i*pi/4)) for i in range(97)],.045,-1.158,-1.12,white)
        for i in range(24):
            x=-2.95+(i+.5)*5.9/24
            z=8.965+(-.045 if i%2 else .045)*-1
            f.panel([(x+.042*cos(a*pi/3),z+.042*sin(a*pi/3)) for a in range(6)],-1.15,-1.12,white)
    elif H['frieze']:
        B(-2.95,2.95,-1.145,-1.12,8.92,9.02,white)
    for x,tall in zip([-3.075,3.075],H['posts']):
        if not H['finial']: break  # no post stands at the eaves of a house without one on its ridge
        if tall is False and H['posts']!=(False,False): continue
        B(x-.071,x+.071,-1.46,-1.05,9.08,10.04,white)
        B(x-.04,x+.04,-1.485,-1.455,9.472,10.035,cream)
        for z,w in [(9.13,.087),(9.23,.094),(9.405,.112),(10.02,.083)] if not LEVEL else [(10.02,.083)]:
            B(x-w,x+w,-1.495,-1.04,z,z+.038,white)
        B(x-.105,x+.105,-1.48,-1.01,9.29,9.38,cream)
        if tall:
            turned(f,x,-1.25,[(10.05,.075),(10.12,.05),(10.18,.045),(10.27,.085),(10.36,.06),(10.5,.02)],finial,12)
    f=Elevation('Gable')
    B=f.box
    f.panel([(-3.164,9.22),(3.164,9.22),(0,12.72)],-1.03,11.04,gable)
    shingles(f,-1.22,11.03,12.72,3.23,28)
    boards=[(12.71,3.18,9.36,.15,-1.36,-1.20,white),
            (12.54,3.02,9.36,.085,-1.31,-1.025,line),
            (12.37,2.85,9.37,.135,-1.255,-1.042,rake),
            (12.05,2.53,9.39,.145,-1.22,-1.035,white),
            (12.144,2.61,9.4,.035,-1.244,-1.14,line),
            (12.455,2.93,9.37,.074,-1.262,-1.019,line)]
    if H['gable']=='lattice':
        boards=[boards[0],(12.45,2.92,9.37,.24,-1.27,-1.022,white),(12.2,2.67,9.39,.06,-1.31,-1.035,cream)]
    for a,b,c,d,y,Y,m in boards[:4] if LEVEL else boards:
        ribbon(f,[(-b,c),(0,a),(b,c)],d,y,Y,m)
    if H['gable']=='lattice':
        for s in (-1,1):
            for i in range(20):
                x=.12+i*.142
                z=12.45-x*1.055
                f.bar(s*x,z,s*(x+.07),z-.074,.09,-1.292,-1.26,accent)
    elif not LEVEL:
        for s in [-1,1]:
            for i in range(36):
                x=.09+i*.078
                z=12.455-x*1.053
                f.bar(s*x,z,s*(x+.033),z-.035,.048,-1.284,-1.25,line)
    for s in [-1,1]:
        if H['gable']=='lattice':
            f.panel([(s*.80,9.62),(s*2.3,9.62),(s*.80,11.2)],-1.05,-1.02,accent)
            for i in range(9):
                x=.86+i*.165
                B(s*x-.03,s*x+.03,-1.085,-1.045,9.60,9.62+(2.3-x)*1.05,white)
                z=9.68+i*.165
                w=2.3-(z-9.62)/1.05
                if w>.86: B(*sorted((s*.806,s*w)),-1.10,-1.047,z-.03,z+.03,white)
        else:
            f.panel([(s*.936,9.83),(s*2.015,9.83),(s*.936,10.96)],-1.065,-1.02,frame if H['line_frame'] is False else line)
            f.panel([(s*1.00,9.89),(s*1.89,9.89),(s*1.00,10.82)],-1.085,-1.06,panel)
    if H['apex']:
        # Pierced work in the peak.
        f.panel([(-.5,11.24),(.5,11.24),(0,11.8)],-1.05,-1.02,ochre)
        for x in (-.3,-.15,.15,.3): B(x-.022,x+.022,-1.10,-1.045,11.23,11.76-abs(x)*1.1,white)
        for z,w in ((11.36,.36),(11.5,.22)): B(-w,w,-1.09,-1.043,z-.02,z+.02,white)
    rear_roof()
    # Flue beside the roof
    pipe=H['flue_paint']
    turned(f,2.98,3.76,[(9.3,.13),(10.6,.13),(10.65,.10),(9.35+H['flue'],.095),(9.4+H['flue'],.13),(9.52+H['flue'],.12)],pipe)
    attic(f)
    if H['gable']=='lattice':
        # A sunburst over the pair of lights.
        arc=lambda q,n=12:[(q*cos(i*pi/n),11.2+q*sin(i*pi/n)) for i in range(n+1)]
        f.panel(arc(.428),-1.10,-1.02,fan)
        f.panel(arc(.55)+arc(.43)[::-1],-1.2,-1.022,white)
    if H['finial']:
        B(-.098,.098,-1.27,-1.025,11.2,12.18,white)
        B(-.091,.091,-1.45,-1.25,11.35,12.25,white)
        B(-.061,.061,-1.473,-1.44,11.56,12.205,finial)
        turned(f,0,-1.355,[(12.215,.093),(12.43,.079),(12.63,.062),
                           (12.91,.051),(12.99,.074),(13.06,.033),
                           (13.34,.044),(13.46,.067),(13.52,.05),(13.55,.009)],finial)
        if not LEVEL:
            for z in [11.39,11.52,12.22,12.4,12.72,12.9]:
                B(-.12,.12,-1.48,-1.21,z,z+.048,cream)


def far(level):
    """The house as its masses, with openings as flat faces (2), and its outline and colors (3)."""
    near=level==2
    f=Elevation('Far')
    B=f.box
    F=Elevation('Far porch',(0,-1.12),(1,-1.12))
    # Roofs, gable, rake and eaves.
    G=Elevation('Gable')
    G.panel([(-3.164,9.22),(3.164,9.22),(0,12.72)],-1.03,11.04,gable)
    plain_roof(G,-1.22,11.03,12.72,3.23)
    ribbon(G,[(-3.06,9.36),(0,12.60),(3.06,9.36)],.36,-1.36,-1.2,white)
    if H['finial']: G.box(-.07,.07,-1.44,-1.3,11.4,13.45,finial)
    rear_roof_far(near)
    def cornice(d):
        w=3.1+.3*(d-1.3)
        return [(-w,-d),(w,-d),(w,.14+.3*(d-1.3)),(-w,.14+.3*(d-1.3))]
    tiers('Cornice',cornice,8.68,[(9.2,1.15,frieze if not H['frieze'] else white),(9.32,1.41,fascia),(9.48,1.47,white)] if near else [(9.2,1.15,frieze if not H['frieze'] else white),(9.48,1.4,fascia)])
    G.box(-.8,.8,-1.3,-1.03,9.5,11.2,white)
    G.box(-.5,.5,-1.33,-1.3,10.0,11.0,glass)
    for s in (-1,1):
        if H['gable']=='lattice': G.panel([(s*.80,9.62),(s*2.3,9.62),(s*.80,11.2)],-1.05,-1.02,ochre)
        else: G.panel([(s*.95,9.84),(s*1.98,9.84),(s*.95,10.92)],-1.065,-1.02,panel)
    for x,tall in zip((-3.075,3.075),H['posts']):
        if near and H['finial'] and (tall or H['posts']==(False,False)): B(x-.075,x+.075,-1.46,-1.05,9.3,10.1+.3*tall,white)
    # The bay and its windows.
    def course(d):
        a,b,c,e=BAY
        return [(a[0]-d,.015+d*.35),(b[0]-.48*d,b[1]-d),(c[0]+.48*d,c[1]-d),(e[0]+d,.015+d*.35)]
    tiers('Bay courses',course,1.91,[(2.67,.03,white),(5.25,0,white),(5.76,.12,white),(6.25,.05,white),(8.79,0,white)] if near else [(8.79,0,white)])
    for i,(a,b) in enumerate(zip(BAY,BAY[1:])):
        e=Elevation('Bay lights '+str(i),a,b)
        c,w=e.w/2,1.29 if i==1 else .96
        for z,Z in ((2.86,4.93),(6.47,8.54)):
            e.box(c-w/2,c+w/2,-.03,0,z,Z,glass)
            for s in (-1,1): e.box(*sorted((c+s*.17*w,c+s*.46*w)),-.045,-.03,z+.05,Z-(.38 if i==1 and H['transom'] else .05),lace)
            if near:
                e.box(c-w/2-.02,c+w/2+.02,-.06,-.03,z+.52*(Z-z)-.03,z+.52*(Z-z)+.03,sash)
                if i==1 and H['transom']: e.box(c-w/2,c+w/2,-.045,-.03,Z-.33,Z-.02,lead)
        if i and H['band']!='skirt' and (near or accent!=butter):
            e.box(.15,e.w-.15,-.07,-.02,5.9,6.06,accent if H['band']=='squares' else panel)
            e.box(.15,e.w-.15,-.05,-.02,2.25,2.45,accent)
            e.box(.15,e.w-.15,-.02,.01,5.05,5.18,accent)
    B(-1.89-.52,-1.89+.52,-.05,0,6.4,8.6,white)
    B(-1.89-.4,-1.89+.4,-.06,-.05,6.53,8.49,glass)
    # Porch: its roof, posts and what hangs between them.
    ledge=lambda d:[(-3.065-d,-1.12-d),(.25+d*.35,-1.12-d),(.25+d*.35,.61+d*.35),(-3.065-d,.61+d*.35)]
    tiers('Porch cornice',ledge,4.95 if near else 5.1,[(5.5,-.02,butter if H['porch']=='arched' else white),(5.72,.16,line),(5.9,.1,white)] if near else [(5.9,.08,white)])
    for x in (-2.96,-1.105,.205): F.box(x-.11,x+.11,0,.22,2.23,5.0,white)
    if H['balcony']:
        if near:
            F.box(-3.0,.12,0,.12,5.89,6.36,white)
            F.box(-2.9,.02,-.015,0,5.98,6.27,ochre)
        else: F.box(-3.0,.12,0,.12,5.89,6.36,cream)
    F.box(-3.07,3.06,0,.16,8.35 if near else 8.45,8.7,white)
    Elevation('Entry door',(0,.61),(1,.61)).box(-2.3,-1.15,-.02,0,2.25,4.6,door_paint)
    # Garage, landing, stairs.
    B(-.14,2.47,.42,.47,-.35,1.94,garage)
    ground=H['sidewalk']+SLOPE*(2.04 if H['mirror'] else -2.04)
    toe=-1.32-.218*round((2.17-ground)/.185)
    B(-3.13,-.96,-1.32,-1.12,1.7,2.27,stone)
    e=Elevation('Stairs',(-2.865,0),(-2.865,1))
    e.panel([(toe,ground-.9),(-1.31,ground-.9),(-1.31,2.25),(toe,ground+.1)],-1.65,0,stone)
    for x in (-2.96,-1.12):
        e=Elevation('Stair cheek',(x,0),(x,1))
        e.panel([(toe-.01,ground-.9),(-1.3,ground-.9),(-1.3,2.21),(toe-.01,ground+.06)],-.1,.1,stair_red)
        if near and H['newels']: f.box(x-.15,x+.15,toe-.16,toe+.14,ground-.9,ground+.75,stair_red)


def rear_roof_far(near):
    back=[p for p in H['ring'] if p[1]>14]
    l,r,Y=min(p[0] for p in back),max(p[0] for p in back),max(p[1] for p in back)
    w,c=(r-l)/2,(l+r)/2
    f=Elevation('Rear gable',(c,0),(c+1,0))
    plain_roof(f,10.9,Y+.05,13.04,w)
    f.panel([(-w,9.24),(w,9.24),(0,12.98)],10.95,Y+.06,shingle)
    f.box(.365,.815,11.46,11.87,12.19,13.8,H['chimney_paint'])
    if near: Elevation('Gable').box(2.88,3.08,3.66,3.86,9.3,9.5+H['flue'],H['flue_paint'])


TOWER=[(3.4,1.5),(4.4,.37),(6.1,.37),(7.2,1.4),(7.462,2.7)]
WALLS=[(-.79,1.49),*TOWER,(7.462,6.553),(8.324,6.553),(8.372,16.342),(-.705,16.342)]
STAND=[(-.7,1.6),(-.7,0),(1.8,0),(1.8,1.6)]


def hip(name,l,r,front,back,z,peak,m):
    w=(r-l)/2
    v=[(l,front,z),(r,front,z),(r,back,z),(l,back,z),(l+w,front+w*.85,peak),(l+w,back-w*.85,peak)]
    verts,faces=parts.setdefault((name,m),([],[]))
    k=len(verts)
    verts.extend(v)
    faces.extend(tuple(k+i for i in q) for q in ((0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5),(3,2,1,0)))


def cone(name,m,radius=2.42,z=10.56,peak=14.5,cx=5.5,cy=2.55):
    verts,faces=parts.setdefault((name,m),([],[]))
    k=len(verts)
    verts.extend([(cx+radius*cos((i+.5)*pi/4),cy+radius*sin((i+.5)*pi/4),z) for i in range(8)]+[(cx,cy,peak)])
    faces.extend([(k+i,k+(i+1)%8,k+8) for i in range(8)]+[tuple(k+i for i in range(7,-1,-1))])


def corner_stairs():
    """Rise of the flight to the door in the side of the standing bay: its foot, the ground there, its steps."""
    ground=H['sidewalk']
    n=round((1.75-ground)/.185)
    return -.1-n*.27,ground,n


def corner():
    """722: the same windows, turnings, railings and mouldings on a corner plan with a tower and hipped roofs."""
    near=LEVEL<2
    prism=lambda name,ring,z,Z,m: solid(name,[(*p,z) for p in ring],[(*p,Z) for p in ring],m)
    prism('House',WALLS,FOOT,10.4,butter)
    prism('Standing bay',STAND,FOOT+.01,6.3,butter)
    prism('Rear porch',[(-.705,16.2),(5.13,16.2),(5.13,17.9),(-.705,17.9)],FOOT+.02,2.6,butter)
    faces=lambda name,path: [Elevation(f'{name} {i}',a,b) for i,(a,b) in enumerate(zip(path,path[1:]))]
    stand,tower=faces('Stand',STAND),faces('Tower',TOWER)
    wall=Elevation('Wall',(1.8,1.5),(3.4,1.5))
    upper=Elevation('Upper wall',(-.79,1.49),(3.4,1.5))
    left,right=Elevation('Left side',(-.705,16.342),(-.79,1.49)),Elevation('Right side',(7.462,2.7),(7.462,6.553))
    def band(fs,z,Z,d,m,turn=0):
        for i,f in enumerate(fs):
            e=d*.42+turn
            f.box(-e,f.w+e,-d-i*.0007,.02+i*.0007+d*.05,z+i*.0013,Z+i*.0013,m)
    low,high=[left,*stand,wall,*tower,right],[left,upper,*tower,right]
    band(low,1.55,2.12,.085,white)
    band(high,10.38,10.55,.36,line)
    band(low,6.16,6.31,.24,white)
    if near:
        band(low,2.02,2.14,.12,white)
        band(low,6.06,6.17,.13,white)
        band(high,10.29,10.385,.13,white)
        band(high,9.772,9.86,.07,white)
    band(high,9.843,10.297,.03,white if LEVEL==3 else frieze)
    # Garlands on the frieze of the ground floor, scrolls under the eaves.
    for f in [*stand,*tower]:
        f.box(.03,f.w-.03,-.045,.013,5.71,6.075,panel)
        if not near: continue
        n=max(1,round(f.w/.75))
        for i in range(n):
            l=f.w*(i+.12)/n; w=f.w*.76/n; N=5 if LEVEL else 9
            ribbon(f,[(l+w*j/N,6.0-.2*sin(pi*j/N)) for j in range(N+1)],.07,-.075,-.04,white)
    if near:
        for f in high:
            n=max(1,round(f.w/(.42 if f is not left else .52)))
            for i in range(n):
                x=f.w*(i+.5)/n; N=6 if LEVEL or f is left else 14
                curl=[(x+(.17-.009*j*14/N)*cos(j*2.3*pi/N),10.075+(.17-.009*j*14/N)*.9*sin(j*2.3*pi/N)) for j in range(N+1)]
                ribbon(f,curl,.05,-.06,-.025,white)
    # The standing bay: one large pane to the street, one to the corner, the door in its right side.
    side,front,entry=stand
    for f,w in ((front,1.75),(side,1.05)):
        big_window(f,f.w/2 if f is front else .85,w,2.72,5.42)
    if near:
        entry.box(.12,1.2,-.06,.02,1.75,5.4,white)
        entry.box(.2,1.12,-.09,-.05,1.78,4.35,door_paint)
        entry.box(.2,1.12,-.085,-.055,4.5,5.3,glass)
    else: entry.box(.2,1.12,-.05,.0,1.75,5.3,door_paint)
    # The tower: a sash in every face on both floors, posts at its corners.
    for i,f in enumerate(tower):
        w=min(.98,f.w-.46)
        for b,t in ((2.74,5.42),(7.14,9.62)):
            if near: window(f,f.w/2,w,b,t,lace,lower_gap=.09)
            else:
                f.box(f.w/2-w/2-.12,f.w/2+w/2+.12,-.03,.0,b-.1,t+.12,white)
                f.box(f.w/2-w/2,f.w/2+w/2,-.045,-.03,b,t,glass)
                for s in (-1,1): f.box(*sorted((f.w/2+s*.15*w,f.w/2+s*.46*w)),-.06,-.045,b+.05,t-.05,lace)
        for z,Z in ((2.105+.0012*i,5.72+.0012*i),(6.29+.0012*i,9.85+.0012*i)):
            f.box(-.01,.2,-.035-.001*i,.01,z,Z,white)
            f.box(f.w-.2,f.w+.01,-.036-.001*i,.01,z,Z,white)
            if near:
                for h,H_,d in ((Z-.42,Z-.34,.075),(Z-.12,Z-.02,.085)):
                    f.box(-.03,.211,-d-.001*i,.006,h,H_,white)
                    f.box(f.w-.211,f.w+.03,-d-.0005-.001*i,.006,h,H_,white)
        for z,Z in ((2.16,2.56),(6.42,6.9)):
            f.box(-.013,f.w+.013,-.055-.0007*i,.011,z-.05+i*.0011,Z+.07+i*.0011,white)
            f.box(.14,f.w-.14,-.075,-.05,z+.05,Z-.05,accent)
            if near and not LEVEL: f.box(.2,f.w-.2,-.09,-.07,z+.12,Z-.12,white)
    front.box(-.02,front.w+.02,-.05,.009,2.13,2.587,white)
    front.box(.2,front.w-.2,-.07,-.045,2.2,2.5,accent)
    if near:
        c=front.w/2
        front.panel([(c-.26,2.35),(c,2.2),(c+.26,2.35),(c,2.5)],-.09,-.065,white)
        front.panel([(c-.12,2.35),(c,2.28),(c+.12,2.35),(c,2.42)],-.1,-.085,accent)
    for f in (front,side):
        q=.004 if f is side else 0
        for x in (.0,f.w): f.box(x-.11-q,x+.11+q,-.06-q,.017+q,2.1+q,5.72+q,white)
    # Walls: clapboards below, fish scales above, the little stained window.
    if not LEVEL:
        siding(wall,.02,1.45,0,2.15,6.05)
        siding(right,.1,right.w-.05,0,2.15,6.05)
        siding(left,.05,left.w-.05,0,2.15,6.05)
        siding(left,.05,left.w-.05,0,-.35,1.5)
        siding(right,.1,right.w-.05,0,6.32,9.78)
        scales(upper,((.12,1.02),(2.3,4.02)),.2)
        scales(left,((.12,left.w-.12),),.34)
    if near:
        wall.box(.67,1.43,-.05,.0,3.92,5.32,white)
        wall.box(.8,1.3,-.065,-.045,4.08,5.16,glass)
        wall.box(.93,1.17,-.075,-.06,4.32,4.92,gold)
        window(upper,1.72,.78,7.2,9.55,lace,lower_gap=.09)
        for x in (1.14,2.24): upper.box(x-.07,x+.07,-.07,.0,6.31,9.78,white)
        upper.box(-.02,.12,-.05,.02,6.3,9.777,white)
        for z in (.45,): 
            for f in tower[1:3]: f.box(f.w/2-.36,f.w/2+.36,-.05,.0,z,z+.75,white); f.box(f.w/2-.3,f.w/2+.3,-.06,-.045,z+.06,z+.69,glass)
        # The balcony over the standing bay, a small pediment on both cornices.
        balustrade(front,.0,front.w,'turned',(.0,front.w),6.31)
        balustrade(side,.3,side.w-.17,'turned',(),6.307)
        balustrade(entry,.17,entry.w-.3,'turned',(),6.304)
        for f,c in ((front,front.w/2-.1),(tower[1],tower[1].w/2)):
            f.panel([(c-.62,6.3),(c+.62,6.3),(c,6.66)],-.26,-.02,panel)
            ribbon(f,[(c-.72,6.32),(c,6.74),(c+.72,6.32)],.085,-.31,-.015,white)
    else:
        upper.box(1.2,2.24,-.03,.0,7.1,9.7,white)
        upper.box(1.33,2.11,-.045,-.03,7.2,9.55,glass)
        front.box(.0,front.w,-.02,.1,6.31,6.83,white)
        if LEVEL==2: wall.box(.75,1.35,-.03,.0,4.0,5.24,white); wall.box(.83,1.27,-.045,-.03,4.08,5.16,glass)
    grove(left)
    # Roofs.
    hip('Roof',-1.13,7.8,1.13,16.65,10.555,13.7,shingle)
    hip('Rear roof',1.2,8.72,6.2,16.7,10.56,14.05,shingle)
    cone('Tower roof',shingle)
    if near:
        turned(Elevation('Finial'),5.5,2.55,[(z+.4,q) for z,q in [(14.02,.10),(14.1,.12),(14.16,.05),(14.24,.13),(14.36,.13),(14.44,.04),(14.7,.03),(14.82,.06),(14.98,.01)]],finial,12)
    else: Elevation('Finial').box(5.45,5.55,2.5,2.6,14.4,15.35,finial)
    chimney=Elevation('Chimney')
    chimney.box(6.75,7.4,4.6,5.2,10.6,12.75,H['chimney_paint'])
    chimney.box(6.66,7.49,4.52,5.28,12.7,13.0,dark)
    # Steps to the landing before the door.
    toe,ground,n=corner_stairs()
    f=Elevation('Stairs',(1.95,0),(1.95,1))
    path=[(1.48,ground-1),(1.48,1.75),(-.1,1.75)]
    if near:
        rise=(1.75-ground)/n
        for i in range(n): path.extend([(-.1-i*.27,1.75-(i+1)*rise),(-.1-(i+1)*.27,1.75-(i+1)*rise)])
    else: path.append((toe,ground))
    path.append((toe,ground-1))
    f.panel(path,-1.25,0,stone)
    for x in (1.9,3.28):
        g=Elevation('Stair cheek',(x,0),(x,1))
        g.panel([(toe-.05,ground-1.02),(1.3 if x<3 else .55,ground-1.02),(1.3 if x<3 else .55,1.68),(-.1,1.68),(toe-.05,ground+.02)],-.07,.07,stair_red)
        if near:
            g.bar(toe,ground+.9,-.1,2.65,.04,-.02,.02,dark)
            for i in range(8):
                y=toe+(i+.5)*(-.1-toe)/8; z=ground+(i+.5)*(1.75-ground)/8
                g.box(y-.012,y+.012,-.012,.012,z-.1,z+.88,dark)


def scales(f,spans,size):
    """Fish-scale shingles in rows between the cornice and the frieze."""
    rows=int(3.42/size)
    for l,r in spans:
        n=round((r-l)/size)
        for i in range(rows):
            z=6.36+i*3.42/rows
            for j in range(n):
                x=l+(j+(.5 if i%2 else 0)+.5)*(r-l)/n
                if x+size*.5>r: continue
                q=[(-.47,.98),(-.47,.3),(-.25,0),(.25,0),(.47,.3),(.47,.98)]
                f.panel([(x+u*size,z+v*3.42/rows) for u,v in q],-.022,.004,butter)


def grove(left):
    """The side to Grove Street: a bay near the back, two gables in the roof, the garage."""
    near=LEVEL<2
    at=lambda y: 16.342-y
    def plain(f,x,w,b,t,fill=glass):
        f.box(x-w/2-.13,x+w/2+.13,-.05,.003,b-.12,t+.12,white)
        f.box(x-w/2,x+w/2,-.065,-.045,b,t,fill)
        if near and fill is glass:
            f.box(x-w/2,x+w/2,-.085,-.06,(b+t)/2-.03,(b+t)/2+.03,sash)
            f.box(x-w/2-.18,x+w/2+.18,-.13,.006,b-.17,b-.08,white)
    left.box(at(5.3)-.2,at(2.5)+.2,-.05,.003,-1.2,1.35,line)
    left.box(at(5.3),at(2.5),-.065,-.045,-1.19,1.15,dark)
    if LEVEL<3:
        for y,w,b,t in ((7.2,.8,4.2,4.8),(10.7,.6,3.1,4.9),(10.7,.62,-.2,1.15),(14.9,.8,-.2,1.15),(7.6,.6,7.95,9.4),(10.75,.6,7.95,9.4),(11.85,.6,7.95,9.4)):
            plain(left,at(y),w,b,t)
    if near:
        for y in (1.6,5.75,9.2,12.6): left.box(at(y)-.06,at(y)+.06,-.06,.009,6.32,9.77,white)
    # The bay: its two windows a floor under the family's garlands and scrolls.
    ring=[(-.6,16.1),(-1.4,15.8),(-1.4,13.5),(-.6,13.2)]
    solid('Side bay',[(*p,1.5) for p in ring],[(*p,10.41) for p in ring],white)
    bay=[Elevation(f'Side bay {i}',p,q) for i,(p,q) in enumerate(zip(ring,ring[1:]))]
    def band(z,Z,d,m):
        for i,f in enumerate(bay):
            e=d*.42
            f.box(-e,f.w+e,-d-i*.0007,.024+i*.0007+d*.05,z+i*.0013,Z+i*.0013,m)
    band(1.44,1.62,.12,white)
    band(6.18,6.33,.26,white)
    band(10.392,10.562,.38,line)
    band(9.85,10.31,.035,white if LEVEL==3 else frieze)
    face=bay[1]
    for f in bay:
        f.box(.03,f.w-.03,-.045,.013,5.71,6.08,panel)
        for z,Z in ((1.75,2.3),(6.5,6.95)):
            if f.w>.6: f.box(.12,f.w-.12,-.03,.01,z,Z,accent)
    for b,t in ((2.6,5.5),(7.15,9.6)):
        for i in (0,1):
            c=face.w*(.25+.5*i)
            if near: window(face,c,.7,b,t,lace,lower_gap=.09)
            else: face.box(c-.35,c+.35,-.03,.0,b,t,glass)
        for f in (bay[0],bay[2]):
            f.box(f.w/2-.2,f.w/2+.2,-.03,.01,b,t,glass)
    if near:
        for i in range(3):
            l=face.w*(i+.12)/3; w=face.w*.76/3; N=5 if LEVEL else 9
            ribbon(face,[(l+w*j/N,6.0-.2*sin(pi*j/N)) for j in range(N+1)],.07,-.075,-.04,white)
        c=face.w/2
        face.panel([(c-.8,6.325),(c+.8,6.325),(c,6.72)],-.27,-.02,panel)
        ribbon(face,[(c-.9,6.34),(c,6.8),(c+.9,6.34)],.085,-.33,-.015,white)
    # Gables: the bay's, and a larger one before the ridge.
    for name,y,half,front,peak,back in (('Bay gable',14.65,1.35,-1.42,12.35,1.3),('Side gable',7.5,1.95,-.86,13.25,3.0)):
        e=half+.25
        tri=lambda x,w,z,Z: [(x,y+w,z),(x,y-w,z),(x,y,Z)]
        solid(name,tri(front,half,10.5,peak-.12),tri(back,half,10.5,peak-.12),butter)
        f=Elevation(name+' front',(front,y+half),(front,y-half))
        k=(peak-.12-10.5)/half
        # Two slopes of roof over it, one closed chevron.
        over=Elevation(name+' roof',(front-.3,y+e),(front-.3,y-e))
        low_=10.5+k*(half-e)+.03
        over.panel([(0,low_),(e,low_+k*e),(2*e,low_),(2*e,low_+.14),(e,low_+k*e+.14),(0,low_+.14)],0,back-front+.3,shingle)
        if LEVEL<3:
            over.panel([(.006,low_-.16),(e,low_+k*e-.16),(2*e-.006,low_-.16),(2*e-.006,low_+.02),(e,low_+k*e+.02),(.006,low_+.02)],-.05,.06,white)
            f.box(half-.36,half+.36,-.05,.003,10.72,11.55 if half<1.5 else 11.95,white)
            f.box(half-.24,half+.24,-.065,-.045,10.82,11.45 if half<1.5 else 11.85,glass)
        if near:
            top=peak+.05
            turned(Elevation(name+' finial'),front-.2,y,[(top-.05,.07),(top+.06,.09),(top+.12,.035),(top+.2,.09),(top+.3,.08),(top+.38,.025),(top+.62,.01)],finial,8)


def big_window(f,c,w,b,t):
    """One pane with a light above it."""
    f.box(c-w/2-.12,c+w/2+.12,-.035,.004,b-.1,t+.12,white)
    f.box(c-w/2,c+w/2,-.05,-.03,b,t,glass)
    if LEVEL>1: return
    for s in (-1,1): f.box(*sorted((c+s*.27*w,c+s*.487*w)),-.07,-.045,b+.02,t-.6,lace)
    for x in (c-w/2,c+w/2): f.box(x-.035,x+.035,-.11,-.02,b+.006,t-.006,sash)
    for z in (b,t-.55,t): f.box(c-w/2-.03,c+w/2+.03,-.118,-.021,z-.03,z+.03,sash)
    f.box(c-w/2-.16,c+w/2+.16,-.16,.006,b-.14,b-.05,white)


def corner_body():
    parts.clear()
    made=[]
    def add(make):
        parts.clear()
        make()
        made.extend(settle())
    prism=lambda name,ring,z,Z: add(lambda: solid(name,[(*p,z) for p in ring],[(*p,Z) for p in ring],butter))
    prism('House',WALLS,FOOT,10.4)
    prism('Standing bay',STAND,FOOT+.01,6.3)
    prism('Rear porch',[(-.7,16.2),(5.13,16.2),(5.13,17.9),(-.7,17.9)],FOOT+.02,2.6)
    add(lambda: hip('Roof',-1.13,7.8,1.13,16.65,10.42,13.7,shingle))
    add(lambda: hip('Rear roof',1.2,8.72,6.2,16.7,10.44,14.05,shingle))
    add(lambda: cone('Tower roof',shingle,z=10.46))
    ring=[(-.6,16.1),(-1.4,15.8),(-1.4,13.5),(-.6,13.2)]
    add(lambda: solid('Side bay',[(*p,1.5) for p in ring],[(*p,10.39) for p in ring],white))
    for name,y,half,front,peak,back in (('Bay gable',14.65,1.6,-1.7,12.4,1.3),('Side gable',7.5,2.2,-1.1,13.3,3.0)):
        add(lambda: solid(name,[(front,y+half,10.48),(front,y-half,10.48),(front,y,peak)],[(back,y+half,10.48),(back,y-half,10.48),(back,y,peak)],shingle))
    add(lambda: Elevation('Railing',(-.7,0),(1.8,0)).box(.012,2.49,.012,.12,6.27,6.83,white))
    toe,ground,n=corner_stairs()
    add(lambda: Elevation('Stairs',(1.95,0),(1.95,1)).panel([(1.45,ground-1),(1.45,1.75),(-.1,1.75),(toe,ground),(toe,ground-1)],-1.25,0,stone))
    for x in (1.89,3.29):
        add(lambda: Elevation('Stair cheek',(x,0),(x,1)).panel([(toe-.05,ground-.98),(1.3 if x<3 else .55,ground-.98),(1.3 if x<3 else .55,2.6),(-.1,2.6),(toe-.05,ground+.85)],-.055,.055,stair_red))
    for o in made:
        if o.name.startswith('Stair'): o['front_steps']=True
    return made


def settle():
    """Parts to meshes: to this house's width and roof pitch, and turned over where it is a mirror image."""
    made=[]
    for (name,m),(verts,faces) in parts.items():
        k=1 if H['corner'] or name in ('House','Rear gable','Rear strip') else K
        up=H['rise'] if name in ('Gable','Vent blades','Rear gable') else 1
        s=-k if H['mirror'] else k
        if H['corner']: verts=[(x-R,y,z) for x,y,z in verts]  # drawn in the frame of the mapped outline
        verts=[(x*s,y,9.32+(z-9.32)*up if z>9.32 else z) for x,y,z in verts]
        if H['mirror']: faces=[tuple(reversed(q)) for q in faces]
        made.append(mesh(name,verts,faces,m))
    return made


def build(house, level=0):
    parts.clear()
    configure(house, level)
    H['line_frame']=H['gable']=='frames' and line!=cream
    named=dict(white=white,cream=cream)
    if H['corner']:
        corner()
        return settle()
    ledge_skirt[:]=[(z-.007,d-.004,named[m]) for z,d,m in rows(6.16)]
    if level: BAND.update(squares=[(6.13,0,cream),(6.30,.08,white)])
    else: BAND.update(squares=[(5.82,.11,white),(6.13,0,cream),(6.21,.09,white),(6.30,.055,cream)])
    BAND.update(panels=BAND['squares'],skirt=[(z,d,named[m]) for z,d,m in rows(6.24)])
    shell()
    if level<2:
        skin()
        bay()
        porch()
        basement()
        crown()
    else:
        far(level)
    return settle()


def collision(house):
    """What a player meets: walls, roofs, porch with its posts, steps as a ramp. Each a closed solid."""
    parts.clear()
    configure(house, 0)
    if H['corner']: return corner_body()
    shell()
    made=settle()
    def add(name,make):
        parts.clear()
        make(Elevation(name))
        made.extend(settle())
    def prism(name,ring,z,Z):
        add(name,lambda f: solid(name,[(*p,z) for p in ring],[(*p,Z) for p in ring],butter))
    add('Gable',lambda f:f.panel([(-3.2,9.262),(3.2,9.262),(0,12.8)],-1.3,10.85,shingle))
    back=[p for p in H['ring'] if p[1]>14]
    l,r,Y=min(p[0] for p in back),max(p[0] for p in back),max(p[1] for p in back)
    parts.clear()
    Elevation('Rear gable',((l+r)/2,0),((l+r)/2+1,0)).panel([(-(r-l)/2+.01,9.271),((r-l)/2-.01,9.271),(0,13.1)],10.86,Y-.01,shingle)
    made.extend(settle())
    a,b,c,e=BAY
    prism('Bay courses',[(a[0],.05),b,c,(e[0],.05)],1.915,8.7)
    prism('Cornice',[(-3.12,-1.4),(3.12,-1.4),(3.12,.1),(-3.12,.1)],8.71,9.24)
    prism('Porch cornice',[(-3.14,-1.2),(.2,-1.2),(.2,.55),(-3.14,.55)],4.99,5.86)
    prism('Landing',[(-3.12,-1.318),(-.965,-1.318),(-.965,-.02),(-3.12,-.02)],1.95,2.27)
    F=(0,-1.12),(1,-1.12)
    for i,x in enumerate((-2.96,-1.105,.09)):
        add('Entrance',lambda f:Elevation('Entrance',*F).box(x-.11,x+.11,.005,.225,2.275 if i<2 else 2.235,4.985,white))
    ground=H['sidewalk']+SLOPE*(2.04 if H['mirror'] else -2.04)
    toe=-1.32-.218*round((2.17-ground)/.185)
    add('Stairs',lambda f:Elevation('Stairs',(-2.86,0),(-2.86,1)).panel([(toe,ground-.95),(-1.33,ground-.95),(-1.33,2.265),(toe,ground+.06)],-1.64,0,stone))
    for x in (-2.96,-1.12):
        add('Stair cheek',lambda f:Elevation('Stair cheek',(x,0),(x,1)).panel([(toe-.01,ground-.93),(-1.34,ground-.93),(-1.34,2.9),(toe-.01,ground+.7)],-.095,.095,stair_red))
    for o in made:
        if o.name.startswith('Stair'): o['front_steps']=True
    return made


def add_to_scene(house):
    """The house's four levels of detail and its collision model, a collection each. Only level 0 shows."""
    top = bpy.data.collections.new(f'painted-lady-{house}')
    bpy.context.scene.collection.children.link(top)
    for name in ('level 0', 'level 1', 'level 2', 'level 3', 'collision'):
        made = collision(house) if name == 'collision' else build(house, int(name[-1]))
        part = bpy.data.collections.new(name)
        top.children.link(part)
        for o in made:
            bpy.context.scene.collection.objects.unlink(o)
            part.objects.link(o)
        part.hide_viewport = part.hide_render = name != 'level 0'


if __name__ == '__main__':
    asked = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for name in asked or [HOUSE]:
        if name not in HOUSES: raise SystemExit(f'{name}: no such house. HOUSES has {", ".join(HOUSES)}.')
        if asked: bpy.ops.wm.read_factory_settings(use_empty=True)
        add_to_scene(name)
        if asked: bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd() / f'painted-lady-{name}.blend'), compress=True)
