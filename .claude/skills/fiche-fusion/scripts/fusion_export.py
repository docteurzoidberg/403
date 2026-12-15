# Fusion side of `scene.py export`, which prepends CONFIG = {...} and runs it read-only through the Fusion MCP.
# CONFIG: {"document": str, "name": work folder name, "show_only": [occurrence paths] or None}
# Exports every visible solid body as a binary STL (component coordinates, mm) + manifest.json: occurrence path,
# body name, occurrence matrix (mm), appearance name and colour, versions of the document and of its references.
# Output: %TEMP%/fiche-fusion/<name>/meshes. Never modifies the document.
import os, json, time
import adsk.core, adsk.fusion


def occurrence_path(occ):
    """Occurrence names from the root, joined by '/' (fullPathName uses '+', which also appears in names)."""
    names = []
    while occ is not None:
        names.append(occ.name)
        occ = occ.assemblyContext
    return '/'.join(reversed(names))

def appearance_rgb(app_):
    if app_ is None:
        return None
    props = app_.appearanceProperties
    for key in ('opaque_albedo', 'generic_diffuse', 'metal_f0', 'layered_diffuse', 'transparent_color'):
        p = props.itemById(key)
        if p is not None and adsk.core.ColorProperty.cast(p) and p.value:
            c = p.value
            return [c.red, c.green, c.blue]
    for i in range(props.count):
        p = adsk.core.ColorProperty.cast(props.item(i))
        if p and p.value:
            c = p.value
            return [c.red, c.green, c.blue]
    return None


def run(_context: str):
    app = adsk.core.Application.get()
    doc = None
    for i in range(app.documents.count):
        if app.documents.item(i).name == CONFIG['document']:
            doc = app.documents.item(i)
    if doc is None:
        raise RuntimeError('document not open: ' + CONFIG['document'])
    if app.activeDocument.name != doc.name:
        doc.activate()
        for _ in range(8):
            adsk.doEvents()
            time.sleep(0.03)
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    out_dir = os.path.join(os.environ['TEMP'], 'fiche-fusion', CONFIG['name'], 'meshes')
    os.makedirs(out_dir, exist_ok=True)
    for f in os.listdir(out_dir):
        os.remove(os.path.join(out_dir, f))
    keep = CONFIG.get('show_only')
    em = design.exportManager
    manifest = []
    occs = [root.allOccurrences.item(i) for i in range(root.allOccurrences.count)]
    items = [(None, b) for b in root.bRepBodies] + [(o, b) for o in occs for b in o.bRepBodies]
    for occ, body in items:
        if not body.isVisible or not body.isSolid:
            continue
        path = occurrence_path(occ) if occ else ''
        if occ is not None and not occ.isVisible:
            continue
        if keep and not any(path == k or path.startswith(k + '/') for k in keep):
            continue
        name = '%04d.stl' % len(manifest)
        # export the native body (component coordinates) and give its occurrence matrix: bodies of external
        # components come out in their own coordinates otherwise, the others in assembly coordinates
        native = body.nativeObject if body.nativeObject else body
        opts = em.createSTLExportOptions(native, os.path.join(out_dir, name))
        opts.isBinaryFormat = True
        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementMedium
        em.execute(opts)
        ap = body.appearance
        # an appearance set on the body's own occurrence overrides the body's appearance (red push button);
        # one set on a parent occurrence does not (switches of the front panel keep their colours)
        # (Fusion reports a parent's override on every nested occurrence: keep it only where it starts)
        if occ is not None and occ.appearance is not None:
            parent = occ.assemblyContext
            inherited = parent is not None and parent.appearance is not None and \
                parent.appearance.name == occ.appearance.name
            if not inherited:
                ap = occ.appearance
        m = occ.transform2.asArray() if occ else [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]
        matrix = [v * 10 if i in (3, 7, 11) else v for i, v in enumerate(m)]  # translation cm -> mm
        manifest.append({'file': name, 'occurrence': path, 'body': body.name, 'matrix': matrix,
                         'appearance': ap.name if ap else '', 'rgb': appearance_rgb(ap)})
    with open(os.path.join(out_dir, 'manifest.json'), 'w', encoding='utf-8') as f:
        versions = {doc.name: doc.dataFile.versionNumber}
        for r in doc.documentReferences:
            versions.setdefault(r.dataFile.name, r.version)
        json.dump({'document': doc.name, 'version': doc.dataFile.versionNumber, 'versions': versions,
                   'bodies': manifest}, f,
                  ensure_ascii=False, indent=1)
    print('MESHES', out_dir)
    print('EXPORTED', len(manifest))
