"""Blender: render fiche views from the fiches scene (consoles-fiches.blend).

Run: blender -b consoles-fiches.blend -P blender_render.py -- <job.json>
job.json: {"out_dir": dir, "width": px, "height": px, "samples": n, "views": [view, ...]}
view: {"name": png file name, "document": source document of the paths, "show_only": [paths] | null,
       "move": [{"occurrence", "translate"}], "groups": [{"paths", "offset"}] (exploded),
       "camera": {"projection", "direction", "up", "fit": "all" | [paths], "margin"} or {"eye", "target", "up", "fov"}
       (mm, document coordinates), "measure": ["ALL", path, ...] (plan panels)}
Paths are occurrence paths inside the view's document; a document other than console-assemblage restricts the view to
the objects of that document. Directions are those of the document: both consoles sit in the assembly with a pure
translation, so they hold in the scene. Writes raw transparent PNGs and <out_dir>/<name>.bbox.json (mm, scene frame).
"""
import bpy, json, math, os, sys
import numpy as np
from mathutils import Matrix, Vector

job = json.load(open(sys.argv[sys.argv.index('--') + 1], encoding='utf-8'))
scene = bpy.context.scene
MM = 0.001
ASSEMBLY = 'console-assemblage'
FOV = 0.3948  # rad, Fusion's default perspective angle (named views of console-assemblage)

objects = [o for o in scene.objects if o.type == 'MESH' and o.get('occurrence')]
base_matrix = {o.name: o.matrix_world.copy() for o in objects}


def setup_device():
    """Use the GPU when Cycles finds one (factory settings otherwise render on the CPU)."""
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.get_devices()
        gpus = [d for d in prefs.devices if d.type == kind]
        if gpus:
            for d in prefs.devices:
                d.use = d.type == kind
            scene.cycles.device = 'GPU'
            return kind
    scene.cycles.device = 'CPU'
    return 'CPU'


def obj_path(o, document):
    return o['occurrence'] if document == ASSEMBLY else o.get('doc_path', '')


def matches(path, prefix):
    return path == prefix or path.startswith(prefix + '/')


def in_document(o, document):
    return document == ASSEMBLY or o.get('document') == document


def world_points(o):
    me = o.data
    co = np.empty(len(me.vertices) * 3, dtype=np.float64)
    me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    m = np.array(o.matrix_world)
    return co @ m[:3, :3].T + m[:3, 3]


def bbox(objs):
    pts = [world_points(o) for o in objs if not o['body'].startswith('decal ')]
    if not pts:
        return None
    pts = np.vstack(pts) / MM
    return [*pts.min(0).tolist(), *pts.max(0).tolist()]


def place_camera(cam, cfg, box, aspect):
    up = Vector(cfg.get('up', [0, 0, 1]))
    if 'eye' in cfg:
        eye, target = Vector(cfg['eye']) * MM, Vector(cfg['target']) * MM
        d = (eye - target).normalized()
        cam.data.type = 'PERSP'
        fov = cfg.get('fov', FOV)
    else:
        lo, hi = Vector(box[:3]) * MM, Vector(box[3:]) * MM
        target = (lo + hi) / 2
        radius = (hi - lo).length / 2 * cfg.get('margin', 1.1)
        d = Vector(cfg['direction']).normalized()
        if cfg.get('projection') == 'orthographic':
            cam.data.type = 'ORTHO'
            cam.data.ortho_scale = 2 * radius * max(aspect, 1.0)
            eye = target + d * radius * 4
        else:
            cam.data.type = 'PERSP'
            fov = FOV
            eye = target + d * radius / math.sin(fov / 2)
    if cam.data.type == 'PERSP':
        cam.data.sensor_fit = 'VERTICAL' if aspect >= 1 else 'HORIZONTAL'
        cam.data.angle = fov
    cam.data.clip_start = 0.005
    cam.data.clip_end = 50
    cam.location = eye
    forward = (target - eye).normalized()
    right = forward.cross(up)
    if right.length < 1e-6:
        right = forward.cross(Vector((0, 1, 0)))
    right.normalize()
    true_up = right.cross(forward)
    rot = Matrix((right, true_up, -forward)).transposed()
    cam.matrix_world = Matrix.Translation(eye) @ rot.to_4x4()


def render_view(v, cam):
    doc = v['document']
    visible = [o for o in objects if in_document(o, doc)]
    if v.get('show_only'):
        visible = [o for o in visible if any(matches(obj_path(o, doc), p) for p in v['show_only'])]
    shown = {o.name for o in visible}
    for o in objects:
        o.matrix_world = base_matrix[o.name]
        o.hide_render = o.name not in shown
    for mv in v.get('move', []):
        t = Matrix.Translation(Vector(mv['translate']) * MM)
        for o in visible:
            if matches(obj_path(o, doc), mv['occurrence']):
                o.matrix_world = t @ o.matrix_world
    for o in visible:  # exploded view: offset of the group with the longest matching path
        best, offset = -1, None
        for g in v.get('groups', []):
            for p in g['paths']:
                if matches(obj_path(o, doc), p) and len(p) > best:
                    best, offset = len(p), g['offset']
        if offset:
            o.matrix_world = Matrix.Translation(Vector(offset) * MM) @ o.matrix_world
    bpy.context.view_layer.update()
    boxes = {}
    for p in v.get('measure', []):
        sel = visible if p == 'ALL' else [o for o in visible if matches(obj_path(o, doc), p)]
        boxes[p] = bbox(sel)
        if boxes[p] is None:
            raise RuntimeError('%s: nothing to measure for %s' % (v['name'], p))
    fit = v['camera'].get('fit', 'all')
    fit_objs = visible if fit == 'all' else [o for o in visible if any(matches(obj_path(o, doc), p) for p in fit)]
    place_camera(cam, v['camera'], bbox(fit_objs) if 'eye' not in v['camera'] else None,
                 job['width'] / job['height'])
    scene.render.filepath = os.path.join(job['out_dir'], v['name'])
    bpy.ops.render.render(write_still=True)
    if boxes:
        json.dump(boxes, open(os.path.join(job['out_dir'], v['name'] + '.bbox.json'), 'w'), indent=1)
    print('VIEW', v['name'], len(visible), 'objects')


device = setup_device()
scene.render.resolution_x, scene.render.resolution_y = job['width'], job['height']
scene.render.resolution_percentage = 100
scene.cycles.samples = job.get('samples', 64)
cam = bpy.data.objects.new('render camera', bpy.data.cameras.new('render camera'))
scene.collection.objects.link(cam)
scene.camera = cam
print('DEVICE', device)
for view in job['views']:
    render_view(view, cam)
json.dump({'source': scene.get('source'), 'versions': json.loads(scene.get('versions', '{}'))},
          open(os.path.join(job['out_dir'], 'scene.json'), 'w'))
print('DONE', len(job['views']))
