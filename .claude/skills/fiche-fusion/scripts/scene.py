#!/usr/bin/env python3
"""Update the Blender scene of the fiches from Fusion (only when the Fusion assembly changed).

  scene.py export [--document console-assemblage]
      Fusion (document open) -> STL of every visible body + manifest.json, through the Fusion MCP (read-only script)
  scene.py build <fiche_dir holding the "scene" key, e.g. vehicule/fiches/consoles>
      prints the Blender MCP snippet that rebuilds the .blend from the last export (blender_build_scene.py)
"""
import argparse, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import blender_snippet, local, win, wsl  # noqa: E402


def export(document):
    sys.path.insert(0, str(Path.home() / '.claude/skills/fusion360'))
    import fcall  # the fusion360 skill's MCP client
    config = {'document': document, 'name': 'scene', 'show_only': None}
    script = ('import json as _json\nCONFIG = _json.loads(' + repr(json.dumps(config)) + ')\n\n'
              + (HERE / 'fusion_export.py').read_text())
    reply = fcall.call('fusion_mcp_execute', {"featureType": "script", "object": {"script": script, "readOnly": True}})
    if 'error' in reply:
        raise SystemExit('Fusion error: %s' % reply['error'])
    text = ''
    for c in reply.get('result', {}).get('content', []):
        data = json.loads(c.get('text', '{}'))
        if not data.get('success', True):
            raise SystemExit('Fusion export failed:\n' + data.get('error', ''))
        text += data.get('message', '')
    meshes = re.search(r'^MESHES (.+)$', text, re.M).group(1).strip()
    manifest = json.loads((wsl(meshes) / 'manifest.json').read_text())
    scene_dir = local()['scene'].parent
    (scene_dir / 'export.json').write_text(json.dumps({'meshes': meshes}, indent=1))
    print('%d bodies, versions %s\nmeshes %s' % (len(manifest['bodies']), manifest['versions'], meshes))


def build(fiche_dir):
    blend = local()['scene']
    scene_dir = blend.parent
    meshes = json.loads((scene_dir / 'export.json').read_text())['meshes']
    cfg = json.loads((Path(fiche_dir) / 'rendus.json').read_text())['scene']
    (scene_dir / 'scene.json').write_text(json.dumps(cfg, ensure_ascii=False, indent=1))
    args = ['-b', '--factory-startup', '-P', win(HERE / 'blender_build_scene.py'), '--',
            meshes, win(scene_dir / 'scene.json'), win(blend)]
    print('# Blender MCP (execute_blender_code); then wait for "Blender quit" in %s' % (scene_dir / 'build.log'))
    print(blender_snippet(args, win(scene_dir / 'build.log')))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='action', required=True)
    e = sub.add_parser('export')
    e.add_argument('--document', default='console-assemblage')
    b = sub.add_parser('build')
    b.add_argument('fiche_dir')
    args = ap.parse_args()
    export(args.document) if args.action == 'export' else build(args.fiche_dir)


if __name__ == '__main__':
    main()
