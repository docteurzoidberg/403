"""Blender script: build the rendering scene of the fiches from the meshes exported by scene.py export.

Run (background Blender): blender -b --factory-startup -P blender_build_scene.py -- <meshes_dir> <scene_json> <out_blend>
scene_json (the "scene" key of vehicule/fiches/consoles/rendus.json):
  "collections": {top occurrence: collection name}, "exclude": [{match, pattern}] (bodies left out),
  "materials": {key: {color, roughness, metallic, bump: {image, tile_mm, height_mm}}},
  "color_rules": [{match: manifest key, pattern (fnmatch), material}] (first match wins; else the Fusion colour),
  "decals": [...] (stickers, see blender_decals.py).
Images (decals, bump maps) are read from <dir of out_blend>/textures and packed into the .blend.
Each object keeps its Fusion occurrence path, source document and path inside that document as custom properties,
so that blender_render.py can select, move and explode parts with the paths of each fiche's rendus.json.
"""
import bpy, json, math, os, sys
from fnmatch import fnmatch
from mathutils import Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
MESHES, SCENE_JSON, OUT = argv[0], argv[1], argv[2]
cfg = json.load(open(SCENE_JSON, encoding='utf-8'))
manifest = json.load(open(os.path.join(MESHES, 'manifest.json'), encoding='utf-8'))
MM = 0.001
TEXTURES = os.path.join(os.path.dirname(OUT), 'textures')  # images next to the .blend, packed on save


def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_rgb(h):
    h = h.lstrip('#')
    return [srgb_to_linear(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)]


def add_bump(mat, image_path, tile_mm, height_mm):
    """Relief from a tileable height map, box-projected in object coordinates (mm for the imported parts)."""
    nt = mat.node_tree
    coord = nt.nodes.new('ShaderNodeTexCoord')
    mapping = nt.nodes.new('ShaderNodeMapping')
    mapping.inputs['Scale'].default_value = (1 / tile_mm,) * 3
    tex = nt.nodes.new('ShaderNodeTexImage')
    img = bpy.data.images.load(image_path, check_existing=True)
    img.colorspace_settings.name = 'Non-Color'
    img.pack()
    tex.image = img
    tex.projection = 'BOX'
    tex.projection_blend = 0.15
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Distance'].default_value = height_mm * MM
    nt.links.new(coord.outputs['Object'], mapping.inputs['Vector'])
    nt.links.new(mapping.outputs['Vector'], tex.inputs['Vector'])
    nt.links.new(tex.outputs['Color'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], nt.nodes['Principled BSDF'].inputs['Normal'])


def make_material(name, rgb, roughness=0.5, metallic=0.0, bump=None):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*rgb, 1)
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = metallic
    mat.diffuse_color = (*rgb, 1)  # viewport colour
    if bump:
        add_bump(mat, os.path.join(TEXTURES, bump['image']), bump['tile_mm'], bump['height_mm'])
    return mat


materials = {}


def material_for(entry):
    for rule in cfg['color_rules']:
        if fnmatch(entry.get(rule['match'], ''), rule['pattern']):
            key = rule['material']
            if key not in materials:
                m = cfg['materials'][key]
                materials[key] = make_material(key, hex_rgb(m['color']), m.get('roughness', 0.5),
                                               m.get('metallic', 0.0), m.get('bump'))
            return materials[key]
    rgb = entry.get('rgb') or [180, 180, 180]
    key = 'fusion %s' % entry.get('appearance', '?')
    if key not in materials:
        materials[key] = make_material(key, [srgb_to_linear(c / 255) for c in rgb], 0.45)
    return materials[key]


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = 'fiches'
collections = {}
for prefix, name in cfg['collections'].items():
    col = bpy.data.collections.new(name)
    scene.collection.children.link(col)
    collections[prefix] = col
other = bpy.data.collections.new('autres')
scene.collection.children.link(other)

for i, entry in enumerate(manifest['bodies']):
    if any(fnmatch(entry.get(r['match'], ''), r['pattern']) for r in cfg.get('exclude', [])):
        continue
    bpy.ops.wm.stl_import(filepath=os.path.join(MESHES, entry['file']))
    obj = bpy.context.selected_objects[0]
    path = entry['occurrence']
    first = path.split('/')[0]
    obj.name = 'P%04d %s' % (i, entry['body'])
    obj['occurrence'] = path
    obj['document'] = first.rsplit(':', 1)[0]
    obj['doc_path'] = path.split('/', 1)[1] if '/' in path else ''
    obj['body'] = entry['body']
    obj['appearance'] = entry.get('appearance', '')
    m = entry['matrix']
    obj.matrix_world = Matrix.Scale(MM, 4) @ Matrix([m[0:4], m[4:8], m[8:12], m[12:16]])
    obj.data.materials.append(material_for(entry))
    mesh = obj.data
    mesh.set_sharp_from_angle(angle=math.radians(30))
    for poly in mesh.polygons:
        poly.use_smooth = True
    for col in list(obj.users_collection):
        col.objects.unlink(obj)
    target = next((c for p, c in collections.items() if path == p or path.startswith(p + '/')), other)
    target.objects.link(obj)

# stickers (Fusion decals are not exported): blender_decals.py, images in <blend dir>/textures
if cfg.get('decals'):
    ns = {}
    decals_py = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blender_decals.py')
    exec(compile(open(decals_py, encoding='utf-8').read(), decals_py, 'exec'), ns)
    print('DECALS', ns['add_decals'](cfg['decals'], TEXTURES))

# lights, world and render settings shared by every view
world = bpy.data.worlds.new('world')
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (1, 1, 1, 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.9
scene.world = world
lights = bpy.data.collections.new('lumieres')
scene.collection.children.link(lights)
for name, rot, energy in (('key', (math.radians(50), 0, math.radians(-35)), 3.5),
                          ('fill', (math.radians(70), 0, math.radians(140)), 1.2)):
    ld = bpy.data.lights.new(name, 'SUN')
    ld.energy = energy
    ld.angle = math.radians(8)
    lo = bpy.data.objects.new(name, ld)
    lo.rotation_euler = rot
    lights.objects.link(lo)
scene.render.engine = 'CYCLES'
scene.cycles.samples = 64
scene.cycles.use_denoising = True
scene.render.film_transparent = True
scene.view_settings.view_transform = 'Standard'
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene['source'] = '%s v%s' % (manifest['document'], manifest['version'])
scene['versions'] = json.dumps(manifest.get('versions', {}))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SCENE', OUT, len(manifest['bodies']), 'objects')
