"""Draw a dimensioned plan (plan-dimensions.png) from orthographic panels rendered in Blender.

Each panel is a raw transparent PNG of an axis-aligned orthographic view plus the bounding boxes (mm) of the
occurrences named in its "cotes". The visible content of a panel is exactly the projection of the "ALL" box, which
gives the mm -> pixel mapping without any camera maths. All panels share one scale.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONT_BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
AXES = 'xyz'
LINE = (200, 70, 0)
TEXT = (40, 40, 40)
STEP = 50          # spacing between stacked dimension lines (px)
GAP = 44           # first dimension line distance from the part (px)
TITLE = 50         # room for the panel title (px)
PAD = 30           # padding around each panel (px)


def _vec_axis(v):
    """Return (axis letter, sign) of an axis-aligned unit vector."""
    i = max(range(3), key=lambda k: abs(v[k]))
    return AXES[i], (1 if v[i] > 0 else -1)


def _cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def screen_axes(camera):
    d = camera['direction']
    fwd = [-x for x in d]
    up = camera.get('up', [0, 0, 1])
    return _vec_axis(_cross(fwd, up)), _vec_axis(up)


def fmt(v):
    """0.1 mm, halves rounded up after a 0.001 mm rounding (599.2499 from Fusion and 599.2501 from a mesh both
    give 599,3: the displayed value does not depend on measurement noise)."""
    from decimal import Decimal, ROUND_HALF_UP
    d = Decimal(repr(round(v, 3))).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)
    s = format(d, 'f').rstrip('0').rstrip('.')
    return s.replace('.', ',').replace('-', '−')


def _side(box, axis, which):
    i = AXES.index(axis)
    return box[i] if which == 'min' else box[i + 3]


def _interval(cote, boxes):
    axis = cote['axis']
    if 'of' in cote:
        b = boxes[cote['of']]
        return _side(b, axis, 'min'), _side(b, axis, 'max')
    a = _side(boxes[cote['from'][0]], axis, cote['from'][1])
    b = _side(boxes[cote['to'][0]], axis, cote['to'][1])
    return min(a, b), max(a, b)


def draw_plan(view, panel_images, boxes, out_path, width, height, caption):
    """view: the rendus.json plan entry; panel_images: {panel name: Path}; boxes: {panel name: {path: box}}."""
    panels = view['panels']
    n = len(panels)
    cols = 1 if n == 1 else 2
    footer = 60
    font = ImageFont.truetype(FONT, 22)
    font_title = ImageFont.truetype(FONT_BOLD, 26)

    prepared = []
    for p in panels:
        img = Image.open(panel_images[p['name']]).convert('RGBA')
        img = img.crop(img.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox())
        (ra, rs), (ua, us) = screen_axes(p['camera'])
        allb = boxes[p['name']]['ALL']
        ext_r = _side(allb, ra, 'max') - _side(allb, ra, 'min')
        ext_u = _side(allb, ua, 'max') - _side(allb, ua, 'min')
        cotes = p.get('cotes', [])
        n_h = sum(1 for c in cotes if c['axis'] == ra)
        n_v = sum(1 for c in cotes if c['axis'] == ua)
        fixed_w = 2 * PAD + GAP + STEP * n_v + 40
        fixed_h = TITLE + PAD + GAP + STEP * n_h
        prepared.append([p, img, ra, rs, ua, us, allb, ext_r, ext_u, n_h, n_v, fixed_w, fixed_h])
    rows = [prepared[i:i + cols] for i in range(0, n, cols)]
    # one scale for every panel: the widest row and the total height must fit
    scale = min(
        min((width - sum(q[11] for q in row)) / sum(q[7] for q in row) for row in rows),
        (height - footer - sum(max(q[12] for q in row) for row in rows)) / sum(max(q[8] for q in row) for row in rows))
    row_h = [max(q[8] for q in row) * scale + max(q[12] for q in row) for row in rows]
    spare = (height - footer - sum(row_h)) / len(rows)
    layout = []
    y = spare / 2
    for row, rh in zip(rows, row_h):
        cell_w = width / len(row)
        for k, q in enumerate(row):
            layout.append((q, k * cell_w, y, cell_w, rh))
        y += rh + spare

    canvas = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(canvas)
    for (p, img, ra, rs, ua, us, allb, ext_r, ext_u, n_h, n_v, fixed_w, fixed_h), cx0, cy0, cell_w, cell_h in layout:
        w, h = round(ext_r * scale), round(ext_u * scale)
        part = img.resize((w, h), Image.LANCZOS)
        block_w = w + GAP + STEP * n_v + 40
        block_h = h + GAP + STEP * n_h
        x0 = round(cx0 + (cell_w - block_w) / 2)
        y0 = round(cy0 + TITLE + (cell_h - TITLE - block_h) / 2)
        canvas.paste(part, (x0, y0), part)
        draw.text((x0 + w / 2, y0 - TITLE / 2 - 4), p.get('title', p['name']), font=font_title, fill=TEXT, anchor='mm')

        def px(coord):  # mm along the right axis -> x pixel
            lo, hi = _side(allb, ra, 'min'), _side(allb, ra, 'max')
            return x0 + ((coord - lo) if rs > 0 else (hi - coord)) * scale

        def py(coord):  # mm along the up axis -> y pixel
            lo, hi = _side(allb, ua, 'min'), _side(allb, ua, 'max')
            return y0 + ((hi - coord) if us > 0 else (coord - lo)) * scale

        k_h = k_v = 0
        for c in p.get('cotes', []):
            lo, hi = _interval(c, boxes[p['name']])
            text = fmt(hi - lo) + ('  ' + c['label'] if c.get('label') else '')
            if c['axis'] == ra:
                a, b = sorted((px(lo), px(hi)))
                yl = y0 + h + GAP + STEP * k_h
                k_h += 1
                for x in (a, b):
                    draw.line([(x, y0 + h + 4), (x, yl + 8)], fill=LINE, width=1)
                draw.line([(a, yl), (b, yl)], fill=LINE, width=2)
                for x, dx in ((a, 1), (b, -1)):
                    draw.polygon([(x, yl), (x + 12 * dx, yl - 5), (x + 12 * dx, yl + 5)], fill=LINE)
                tb = draw.textbbox(((a + b) / 2, yl - 6), text, font=font, anchor='md')
                draw.rectangle((tb[0] - 4, tb[1] - 2, tb[2] + 4, tb[3] + 2), fill='white')
                draw.text(((a + b) / 2, yl - 6), text, font=font, fill=TEXT, anchor='md')
            elif c['axis'] == ua:
                a, b = sorted((py(lo), py(hi)))
                xl = x0 + w + GAP + STEP * k_v
                k_v += 1
                for y in (a, b):
                    draw.line([(x0 + w + 4, y), (xl + 8, y)], fill=LINE, width=1)
                draw.line([(xl, a), (xl, b)], fill=LINE, width=2)
                for y, dy in ((a, 1), (b, -1)):
                    draw.polygon([(xl, y), (xl - 5, y + 12 * dy), (xl + 5, y + 12 * dy)], fill=LINE)
                label = Image.new('RGBA', (int(font.getlength(text)) + 8, 30), (255, 255, 255, 255))
                ImageDraw.Draw(label).text((4, 2), text, font=font, fill=TEXT)
                label = label.rotate(90, expand=True)
                canvas.paste(label, (round(xl + 6), round((a + b) / 2 - label.height / 2)), label)
            else:
                raise ValueError('cote %s: axis %s is along the view direction' % (c, c['axis']))
    draw.text((width / 2, height - footer / 2), caption, font=font, fill=TEXT, anchor='mm')
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, optimize=True)
