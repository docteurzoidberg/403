"""Blender: stickers wrapped on a cylinder (Fusion decals do not survive the mesh export).

add_decals(decals, textures_dir) — each decal: {"occurrence", "body", "image", "axis_center": [x, z] (mm, component
coordinates), "radius", "along": axis letter of the cylinder, "center", "width" (arc length), "height", "side": "+z"}
The image is packed into the .blend. The sticker is a thin curved patch 0.15 mm above the surface, placed with the
same matrix as the body it sits on; image right = +x side, image top = towards +along (as in the Fusion decals).
"""
import math, os
import bpy


def _material(name, image_path):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    img = bpy.data.images.load(image_path, check_existing=True)
    img.pack()
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes['Principled BSDF']
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = img
    tex.extension = 'CLIP'
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
    bsdf.inputs['Roughness'].default_value = 0.35
    return mat


def add_decals(decals, textures_dir, segments=48):
    added = []
    for d in decals:
        body = next((o for o in bpy.data.objects
                     if o.get('occurrence') == d['occurrence'] and o.get('body') == d['body']), None)
        if body is None:
            raise RuntimeError('decal body not found: %s / %s' % (d['occurrence'], d['body']))
        r = d['radius'] + 0.15
        span = d['width'] / d['radius']           # angle covered by the sticker
        y0, y1 = d['center'] - d['height'] / 2, d['center'] + d['height'] / 2
        cx, cz = d.get('axis_center', [0, 0])
        verts, uvs = [], []
        for i in range(segments + 1):
            t = -span / 2 + span * i / segments    # angle from +z towards +x
            u = i / segments
            for y, v in ((y0, 0.0), (y1, 1.0)):
                verts.append((cx + r * math.sin(t), y, cz + r * math.cos(t)))
                uvs.append((u, v))
        faces = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(segments)]
        mesh = bpy.data.meshes.new('decal ' + d['image'])
        mesh.from_pydata(verts, [], faces)
        uv = mesh.uv_layers.new(name='UVMap')
        for poly in mesh.polygons:
            poly.use_smooth = True
            for li in poly.loop_indices:
                uv.data[li].uv = uvs[mesh.loops[li].vertex_index]
        mesh.materials.append(_material('decal ' + d['image'], os.path.join(textures_dir, d['image'])))
        obj = bpy.data.objects.new('decal ' + os.path.splitext(d['image'])[0], mesh)
        for col in body.users_collection:
            col.objects.link(obj)
        obj.matrix_world = body.matrix_world.copy()
        obj['occurrence'] = d['occurrence']
        obj['document'] = body.get('document', '')
        obj['doc_path'] = body.get('doc_path', '')
        obj['body'] = 'decal ' + d['image']
        added.append(obj.name)
    return added
