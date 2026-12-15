"""Shared helpers of the fiche-fusion scripts (WSL side).

Machine paths are not versioned: local.json next to SKILL.md (ignored by git) gives the Blender scene, e.g.
{"scene": "/home/<user>/.../consoles-fiches.blend"}; the textures sit in <scene dir>/textures and renders go to
<scene dir>/render. WSL cannot start Windows programs here, so Blender is started through its MCP: the commands print
a snippet to pass to the Blender MCP tool execute_blender_code.
"""
import json, re, subprocess
from pathlib import Path
from PIL import Image

SKILL = Path(__file__).resolve().parent.parent


def local():
    path = SKILL / 'local.json'
    if not path.exists():
        raise SystemExit('missing %s: {"scene": "<path of the .blend>"} (see SKILL.md)' % path)
    cfg = json.loads(path.read_text())
    cfg['scene'] = Path(cfg['scene']).expanduser()
    return cfg


def win(path):
    """WSL path -> Windows path (\\\\wsl.localhost\\... or C:\\...)."""
    return subprocess.run(['wslpath', '-w', str(path)], capture_output=True, text=True, check=True).stdout.strip()


def wsl(path):
    """Windows path -> WSL path."""
    m = re.match(r'^([A-Za-z]):[\\/](.*)$', path)
    if m:
        return Path('/mnt') / m.group(1).lower() / m.group(2).replace('\\', '/')
    return Path(subprocess.run(['wslpath', '-u', path], capture_output=True, text=True, check=True).stdout.strip())


def blender_snippet(args, log):
    """Code for the Blender MCP: starts a background Blender with these arguments, output to log."""
    return ('import bpy, subprocess\n'
            'log = open(%r, "w")\n'
            'p = subprocess.Popen([bpy.app.binary_path] + %r, stdout=log, stderr=subprocess.STDOUT)\n'
            'result = {"pid": p.pid}' % (log, args))


def flatten_white(src, dst, width, height, margin):
    """Centre-crop to the final aspect, trim the transparent background (unless the part touches the frame: detail
    view), re-centre with a uniform margin on a white background."""
    img = Image.open(src).convert('RGBA')
    ratio = width / height
    if img.width / img.height > ratio:
        cw = round(img.height * ratio)
        img = img.crop(((img.width - cw) // 2, 0, (img.width - cw) // 2 + cw, img.height))
    else:
        ch = round(img.width / ratio)
        img = img.crop((0, (img.height - ch) // 2, img.width, (img.height - ch) // 2 + ch))
    box = img.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox()
    if box and (box[0] <= 1 or box[1] <= 1 or box[2] >= img.width - 1 or box[3] >= img.height - 1):
        margin = 0
    elif box:
        img = img.crop(box)
    w, h = img.size
    scale = min(width * (1 - 2 * margin) / w, height * (1 - 2 * margin) / h)
    img = img.resize((max(1, round(w * scale)), max(1, round(h * scale))), Image.LANCZOS)
    bg = Image.new('RGBA', (width, height), (255, 255, 255, 255))
    bg.alpha_composite(img, ((width - img.width) // 2, (height - img.height) // 2))
    dst.parent.mkdir(parents=True, exist_ok=True)
    bg.convert('RGB').save(dst, optimize=True)
