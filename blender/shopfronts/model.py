"""Build a Blender collection for each distance from mapped lots and a WorldKit checkout."""

import json, math, subprocess, sys, tempfile
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
import parts, apartments

root = Path(__file__).resolve().parent
harness, source, out = map(Path, sys.argv[1:4])
sys.path.insert(0, str(harness / "tools/lib"))
out.mkdir(exist_ok=True, parents=True)
L = json.loads(source.read_text())
pal = {
    s["id"]: s
    for s in json.loads((harness / "pipeline/kit/palette.json").read_text())["swatches"]
}
run = "import {layout} from './layout.mjs'; console.log(JSON.stringify(JSON.parse(await new Response(process.stdin).text()).map(layout)))"
P = json.loads(
    subprocess.run(
        ["node", "--input-type=module", "-e", run],
        cwd=root,
        input=json.dumps(L),
        stdout=subprocess.PIPE,
        text=True,
        check=True,
    ).stdout
)


def fail(message):
    raise ValueError(message)


def material(key):
    textured = key == "tile" or key.startswith(
        ("brick.", "stone_terracotta.", "roof_membrane.")
    )
    label = f"{key} L{level}" if textured else key
    if label in bpy.data.materials:
        return bpy.data.materials[label]
    mat = bpy.data.materials.new(label)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    if key == "window_glass":
        mat.diffuse_color = (0.27, 0.4, 0.5, 0.13)
        mat.surface_render_method = "BLENDED"
        shader.inputs["Alpha"].default_value = 0.13
        shader.inputs["Roughness"].default_value = 0.11
        shader.inputs["Base Color"].default_value = mat.diffuse_color
    elif textured:
        directory = root.parent.parent / "textures/swatches" / key
        mat["tile_m"] = (
            1.8
            if key == "tile"
            else json.loads((directory / "texture.json").read_text())["tile_m"]
        )
        for idx, (suffix, target) in enumerate(
            [
                ("basecolor", "Base Color"),
                ("normal", "Normal"),
                ("roughness", "Roughness"),
            ]
        ):
            if idx and level > 0:
                continue
            node = tree.nodes.new("ShaderNodeTexImage")
            node.location = (-800, 300 - 320 * idx)
            path = (
                root / f"tile.{suffix}.png"
                if key == "tile"
                else directory / f"{suffix}.png"
            )
            size = (512, 256, 64, 16)[level]
            with tempfile.TemporaryDirectory(dir=out) as tmp:
                filename = f"{key}-{level}-{suffix}.jpg"
                target_file = Path(tmp) / filename
                subprocess.run(
                    [
                        "magick",
                        str(path),
                        "-resize",
                        f"{size}x{size}",
                        "-strip",
                        "-quality",
                        "92",
                        str(target_file),
                    ],
                    check=True,
                )
                image = bpy.data.images.load(str(target_file))
                if idx:
                    image.colorspace_settings.name = "Non-Color"
                image.pack()
                image.filepath = f"//{filename}"
                for packed in image.packed_files:
                    packed.filepath = image.filepath
            node.image = image
            output = node.outputs[0]
            if idx == 1:
                normal = tree.nodes.new("ShaderNodeNormalMap")
                normal.location = (-450, 0)
                tree.links.new(output, normal.inputs["Color"])
                output = normal.outputs[0]
            tree.links.new(output, shader.inputs[target])
    else:
        sw = pal[key]
        rgb = bytes.fromhex(sw["colour"].strip("#"))
        mat.diffuse_color = tuple(
            ((c / 255 + 0.055) / 1.055) ** 2.4 if c > 10 else c / 3294.6 for c in rgb
        ) + (1,)
        shader.inputs["Base Color"].default_value = mat.diffuse_color
        for prop in ("roughness", "metallic"):
            shader.inputs[prop.title()].default_value = sw.get(
                prop, 0.7 if prop == "roughness" else 0
            )
    return mat


def assemble(lot, lay):
    """-> {swatch: (vertices, faces)}, placements, distinct parts"""
    O = [Vector((*p, 0)) for p in lot["outline"]]
    n = len(O)
    M = {}
    roles = lay["colours"]

    def put(sw, v, f):
        V, F = M.setdefault(sw, ([], []))
        k = len(V)
        V += v
        F += [tuple(k + i for i in t) for t in f]

    side = []
    for i in range(n):
        a, b = O[i], O[(i + 1) % n]
        d = b - a
        w = d.length
        d /= w
        side.append((a, d, Vector((d.y, -d.x, 0)), w))
    at = lambda s, u, y, z: tuple(
        side[s][0] + side[s][1] * u - side[s][2] * y + Vector((0, 0, z))
    )  # y: into the wall, as in a part
    holes = [[] for _ in O]
    count = 0
    names = set()
    for p in lay["parts"]:
        g = kit.make(p["part"], {**C[p["part"]], **p}, level)
        count += 1
        names.add(p["part"])
        k = p.get("scale", 1)
        c = {**roles, **p.get("colours", {})}
        o = C[p["part"]].get("opening")
        if not 0.85 <= k <= 1.15:
            fail(f"{lot['id']}: {p['part']} scaled by {k}")
        if o and level < 3:
            holes[p["side"]].append(
                (
                    p["u"] - o[0] * k / 2,
                    p["u"] + o[0] * k / 2,
                    p["z"],
                    p["z"] + o[1] * k,
                    p["part"],
                )
            )
        for r, v, f in g:
            if r not in c:
                fail(f"{p['part']}: no color for role {r}")
            put(
                c[r],
                [at(p["side"], p["u"] + x * k, y * k, p["z"] + z * k) for x, y, z in v],
                f,
            )
    for p in lay.get("runs", []):
        g = kit.make(p["part"], {**C[p["part"]], **p}, level)
        count += 1
        names.add(p["part"])
        s = p["side"]
        c = {**roles, **p.get("colours", {})}
        w = side[s][3]

        def mitre(t):
            d, e = side[s][1], side[t][1]
            return math.tan(math.atan2(d.x * e.y - d.y * e.x, d.dot(e)) / 2) * (
                1 if t == (s + 1) % n else -1
            )

        m0 = mitre((s - 1) % n) if p.get("mitre", [0, 0])[0] else 0
        m1 = mitre((s + 1) % n) if p.get("mitre", [0, 0])[1] else 0
        for r, v, f in g:
            put(
                c[r],
                [
                    at(
                        s,
                        (p["u0"] + abs(m0) * (1 if m0 > 0 else -1) * y) * (1 - x)
                        + (p["u1"] - m1 * y) * x,
                        y,
                        p["z"] + z,
                    )
                    for x, y, z in v
                ],
                f,
            )
    for w in lay["walls"]:
        s = w["side"]
        H = [
            h
            for h in holes[s]
            if h[0] < w["u1"] and h[1] > w["u0"] and h[2] < w["z1"] and h[3] > w["z0"]
        ]
        U = sorted(
            {
                w["u0"],
                w["u1"],
                *[min(max(x, w["u0"]), w["u1"]) for h in H for x in h[:2]],
            }
        )
        Z = sorted(
            {
                w["z0"],
                w["z1"],
                *[min(max(x, w["z0"]), w["z1"]) for h in H for x in h[2:4]],
            }
        )
        for z0, z1 in zip(Z, Z[1:]):
            for u0, u1 in zip(U, U[1:]):
                if (
                    u1 - u0 < 1e-6
                    or z1 - z0 < 1e-6
                    or any(
                        h[0] <= (u0 + u1) / 2 <= h[1] and h[2] <= (z0 + z1) / 2 <= h[3]
                        for h in H
                    )
                ):
                    continue
                put(
                    roles.get(w["swatch"], w["swatch"]),
                    [
                        at(s, u0, 0, z0),
                        at(s, u1, 0, z0),
                        at(s, u1, 0, z1),
                        at(s, u0, 0, z1),
                    ],
                    [(0, 1, 2, 3)],
                )
    for s, H in enumerate(holes):
        for i, h in enumerate(H):
            if h[0] < -1e-6 or h[1] > side[s][3] + 1e-6:
                fail(f"{lot['id']}: {h[4]} leaves side {s}")
            for q in H[:i]:
                if (
                    min(h[1], q[1]) - max(h[0], q[0]) > 1e-4
                    and min(h[3], q[3]) - max(h[2], q[2]) > 1e-4
                ):
                    fail(f"{lot['id']}: {h[4]} and {q[4]} overlap on side {s}")
    for r in lay.get("roofs", []):  # flat, over the lot or its own ring
        ring = [Vector((*p, r["z"])) for p in r.get("ring", lot["outline"])]
        put(
            roles.get(r["swatch"], r["swatch"]),
            [tuple(p) for p in ring],
            [tuple(t) for t in tessellate_polygon([ring])],
        )
    for m in lay.get("surfaces", []):
        put(
            roles.get(m["swatch"], m["swatch"]),
            [tuple(p) for p in m["vertices"]],
            [tuple(f) for f in m["faces"]],
        )
    return M, count, names


for lot, lay in zip(L, P):
    key = lot["id"]
    if not key or key in (".", "..") or Path(key).name != key:
        fail("Invalid lot id")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    kit = apartments if "courtGlass" in lay["colours"] else parts
    C = json.loads((root / (kit.__name__ + ".json")).read_text())
    for level, limit in enumerate([40, 120, 400, None]):
        group = bpy.data.collections.new(f"level {level}")
        scene.collection.children.link(group)
        if limit:
            group["distance_m"] = limit
        meshes, count, names = assemble(lot, lay)
        triangles = 0
        for name, (vertices, faces) in meshes.items():
            mesh = bpy.data.meshes.new(name)
            mesh.from_pydata(vertices, [], faces)
            mesh.update()
            if mesh.validate():
                fail(f"{key} invalid mesh {name}")
            triangles += sum(len(f) - 2 for f in faces)
            mesh.materials.append(material(name))
            if "tile_m" in mesh.materials[0]:
                size = mesh.materials[0]["tile_m"]
                uv = mesh.uv_layers.new()
                for face in mesh.polygons:
                    axis = max(range(3), key=lambda k: abs(face.normal[k]))
                    a, b = [(1, 2), (0, 2), (0, 1)][axis]
                    sign = (-1 if face.normal[axis] < 0 else 1) * (
                        -1 if axis == 1 else 1
                    )
                    for j in face.loop_indices:
                        v = mesh.vertices[mesh.loops[j].vertex_index].co
                        uv.data[j].uv = (sign * v[a] / size, v[b] / size)
            group.objects.link(bpy.data.objects.new(name, mesh))
        print(key, level, triangles, flush=True)
        group.hide_render = group.hide_viewport = level != 0
    if "--check" in sys.argv:
        continue
    scene["evidence"] = (
        "Guessed exterior and interior. Occupant from supplied tags if present."
    )
    bpy.data.texts.new("LICENSE").write(
        "3D assets by Philipp Comans (https://worldkit.build), CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)\n"
    )
    for font in list(bpy.data.fonts):
        if not font.users:
            bpy.data.fonts.remove(font)
    scene.render.filepath = "//"
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == "FILE_BROWSER" and space.params:
                    space.params.directory = b"//"
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(
        filepath=str((out / (key + ".blend")).resolve()), compress=True
    )
    for level in range(4):
        for i, collection in enumerate(scene.collection.children):
            collection.hide_viewport = collection.hide_render = i != level
        bpy.context.view_layer.update()
        bpy.ops.export_scene.gltf(
            filepath=str((out / f"{key}-{level}.glb").resolve()),
            use_visible=True,
            export_yup=True,
        )
