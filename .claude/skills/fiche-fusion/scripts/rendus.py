#!/usr/bin/env python3
"""Fiche images rendered from the Blender scene of the fiches.

  rendus.py prepare <fiche_dir> ... [--only NAME ...] [--samples N]
      writes <scene dir>/render/job.json and prints the Blender MCP snippet that renders it (blender_render.py)
  rendus.py finish <fiche_dir> ... [--only NAME ...]
      white background and 4:3 framing for the views; plan-dimensions.png drawn from the panels and their boxes

fiche_dir: vehicule/fiches/<fiche> (rendus.json + photos/), from the repository root.
"""
import argparse, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import plans  # noqa: E402
from common import blender_snippet, flatten_white, local, win  # noqa: E402


def plan_panels(v):
    return v.get('panels') or [{'name': 'vue', 'camera': v['camera']}]


def measured_paths(panel):
    paths = ['ALL']
    for c in panel.get('cotes', []):
        for key in ('of', 'from', 'to'):
            ref = c.get(key)
            path = ref[0] if isinstance(ref, list) else ref
            if path and path not in paths:
                paths.append(path)
    return paths


def selected(spec, only):
    for v in spec['views']:
        if not only or Path(v['file']).name in only:
            yield v


def job_views(fiche_dir, spec, only):
    fiche = fiche_dir.name
    default_show = spec.get('show_only')
    for v in selected(spec, only):
        stem = Path(v['file']).stem
        base = {'document': spec['document'], 'show_only': v.get('show_only', default_show)}
        kind = v.get('kind', 'view')
        if kind == 'plan':
            for p in plan_panels(v):
                yield dict(base, name='%s__%s__%s.png' % (fiche, stem, p['name']), camera=p['camera'],
                           show_only=p.get('show_only', base['show_only']), measure=measured_paths(p))
        elif kind == 'exploded':
            yield dict(base, name='%s__%s.png' % (fiche, stem), camera=dict(v['camera'], fit='all'),
                       groups=v['groups'])
        else:
            yield dict(base, name='%s__%s.png' % (fiche, stem), camera=v['camera'], move=v.get('move', []))


def prepare(args, fiches, work):
    work.mkdir(parents=True, exist_ok=True)
    for f in list(work.glob('*.png')) + list(work.glob('*.bbox.json')):
        f.unlink()
    views, image = [], None
    for fiche_dir, spec in fiches:
        image = spec['image']
        views += list(job_views(fiche_dir, spec, args.only))
    over = image.get('oversample', 2)
    job = {'out_dir': win(work), 'width': image['width'] * over, 'height': image['height'] * over,
           'samples': args.samples, 'views': views}
    (work / 'job.json').write_text(json.dumps(job, ensure_ascii=False, indent=1))
    blend = local()['scene']
    print('%d views; about 80 s each on the CPU. Blender MCP (execute_blender_code), then wait for "Blender quit" '
          'in %s:' % (len(views), work / 'render.log'))
    print(blender_snippet(['-b', win(blend), '-P', win(HERE / 'blender_render.py'), '--', win(work / 'job.json')],
                          win(work / 'render.log')))


def finish(args, fiches, work):
    meta = json.loads((work / 'scene.json').read_text())
    for fiche_dir, spec in fiches:
        fiche = fiche_dir.name
        image = spec['image']
        version = meta['versions'].get(spec['document'])
        for v in selected(spec, args.only):
            stem = Path(v['file']).stem
            if v.get('kind') == 'plan':
                panels = plan_panels(v)
                files = {p['name']: work / ('%s__%s__%s.png' % (fiche, stem, p['name'])) for p in panels}
                boxes = {n: json.loads(Path(str(f) + '.bbox.json').read_text()) for n, f in files.items()}
                caption = 'Cotes en mm (encombrements du modèle) - %s v%s' % (spec['document'], version)
                plans.draw_plan(dict(v, panels=panels), files, boxes, fiche_dir / v['file'],
                                image['width'], image['height'], caption)
            else:
                flatten_white(work / ('%s__%s.png' % (fiche, stem)), fiche_dir / v['file'],
                              image['width'], image['height'], image.get('margin', 0.06))
            print('image  ', fiche_dir / v['file'])
    print('source', meta['source'], meta['versions'])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('action', choices=['prepare', 'finish'])
    ap.add_argument('fiche_dirs', nargs='+')
    ap.add_argument('--only', nargs='*', default=None, help='image file names (e.g. rendu-eclate.png)')
    ap.add_argument('--samples', type=int, default=64)
    args = ap.parse_args()
    fiches = [(Path(d).resolve(), json.loads((Path(d) / 'rendus.json').read_text())) for d in args.fiche_dirs]
    work = local()['scene'].parent / 'render'
    (prepare if args.action == 'prepare' else finish)(args, fiches, work)


if __name__ == '__main__':
    main()
