#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["fonttools>=4.53", "pyyaml"]
# ///
"""diagkit: a generator for beautiful architecture diagrams (DSL to SVG).

Philosophy: never give the AI the freedom to break the visual discipline. Placement
(grid, port sides, nesting) is declared. Only three things are automated: orthogonal
routing, casing, and box sizing from measured text. One stroke width, colors within the
style tokens, orthogonal wires only, and a constant corner radius are enforced by
structure, not by configuration.

Layout (the spec) and style are orthogonal. --style renders the same spec in another style.

usage:
  uv run diagkit.py gen  spec.yaml -o out.svg [--style claude] [--theme dark]   # generate
  uv run diagkit.py png  out.svg                                    # PNG via marp-cli
  uv run diagkit.py lint out.svg                                    # check the visual discipline
"""
import argparse
import math
import os
import re
import sys
import urllib.request

import yaml
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, 'cache')

# ============================================================ style presets
# Tokens are closed within each preset, so mixing styles is structurally impossible.
STYLES = {
    # openai style: tech-blog grammar (black hairlines, uppercase monospace, open V arrowheads)
    'openai': {
        'stroke': 1.6,                 # the only stroke width (borders, wires, and icons)
        'ink': '#111111',
        'paper': '#ffffff',
        'accent_fill': '#E7EDFB',      # the only accent fill
        'radius': 8,
        'arrow': 'open',
        'label_font': ('IBM Plex Mono', 'Medium', 14.0, 0.08),   # family, weight, size, tracking(em)
        'sub_font': ('IBM Plex Sans', 'Regular', 13.0, 0.0),
        'title_font': ('IBM Plex Sans', 'SemiBold', 22.0, 0.0),
        'edge_font': ('IBM Plex Mono', 'Medium', 13.0, 0.08),
        'meta_font': ('IBM Plex Mono', 'Medium', 12.5, 0.04),
        'meta_color': '#111111',
        'uppercase': True,
        'icon_size': 26,
        'pad': (22, 20, 18),           # x, top, bottom
        'min_node': (176, 118),
        'label_lh': 20, 'sub_lh': 18, 'meta_lh': 18,
        'item_h': 34, 'item_gap': 10, 'item_boxed': True,
        'chip': 52,
        'themes': {'dark': {'ink': '#F2F2F2', 'paper': '#111111', 'accent_fill': '#1E2A47',
                            'meta_color': '#F2F2F2'}},
    },
    # slide style: slide-tool grammar (two pale fills, solid triangles, sans-serif)
    'slide': {
        'stroke': 1.4,
        'ink': '#222222',
        'paper': '#ffffff',
        'radius': 5,
        'arrow': 'tri',
        'tones': {                     # two (pale fill, border) tones; there is no room for a third
            'a': ('#E9F1FC', '#5B8DEE'),   # external = blue
            'b': ('#FCEEDD', '#EC9B3B'),   # own = orange
        },
        'label_font': ('Arial', 'Bold', 15.0, 0.0),
        'sub_font': ('Arial', 'Regular', 12.5, 0.0),
        'title_font': ('Arial', 'Bold', 20.0, 0.0),
        'edge_font': ('Arial', 'Regular', 12.5, 0.0),
        'meta_font': ('IBM Plex Mono', 'Medium', 12.0, 0.0),
        'meta_color': '#1B7F4D',
        'uppercase': False,
        'icon_size': 30,
        'pad': (16, 14, 14),
        'min_node': (150, 64),
        'label_lh': 20, 'sub_lh': 17, 'meta_lh': 17,
        'item_h': 28, 'item_gap': 8, 'item_boxed': False,
        'container_pad': (24, 62, 20),
        'chip': 48,
        'themes': {'dark': {'ink': '#E8E8E8', 'paper': '#16181C', 'meta_color': '#4CC38A',
                            'tones': {'a': ('#1B2A42', '#5B8DEE'), 'b': ('#3A2A17', '#EC9B3B')}}},
    },
    # tailscale style: product-docs grammar (warm canvas, borderless gray pills, black hero,
    # blue rounded wires, green monospace metadata, containers with a header band)
    'tailscale': {
        'stroke': 1.8,
        'ink': '#33312B',
        'paper': '#F4F2ED',            # canvas color (also used for casing)
        'card': '#DEDAD2',             # node fill (flat, no border)
        'hairline': '#E4E0D8',         # border of white containers
        'white': '#FCFBF9',
        'radius': 9,
        'arrow': 'tri',
        'chrome': 'flat',
        'wire': '#7E97EA',             # wires are blue
        'wire_radius': 10,             # bends are rounded
        'hero': ('#1F1E1A', '#FFFFFF'),
        'dot': '#12A66E',
        'ok': '#0E7B54', 'ng': '#C9564F',
        'label_font': ('Arial', 'Regular', 14.5, 0.0),
        'sub_font': ('Arial', 'Regular', 12.5, 0.0),
        'title_font': ('Arial', 'Bold', 20.0, 0.0),
        'edge_font': ('Arial', 'Regular', 12.5, 0.0),
        'meta_font': ('IBM Plex Mono', 'Medium', 12.5, 0.02),
        'meta_color': '#0E7B54',
        'uppercase': False,
        'icon_size': 20,
        'icon_chip': True,             # in the stack layout, put the icon on a rounded chip
        'inline_default': True,        # an icon plus a one-line label becomes a horizontal pill
        'pad': (14, 11, 11),
        'min_node': (110, 42),
        'label_lh': 19, 'sub_lh': 16, 'meta_lh': 17,
        'item_h': 26, 'item_gap': 8, 'item_boxed': False,
        'container_pad': (22, 76, 20),
        'container_chrome': 'header',
        'chip': 46,
        'themes': {'dark': {'ink': '#ECEAE4', 'paper': '#1C1B18', 'card': '#34322D',
                            'hairline': '#3A3833', 'white': '#24231F', 'hero': ('#F4F2ED', '#1F1E1A'),
                            'dot': '#3FCF8E', 'ok': '#3FCF8E', 'ng': '#E0766F', 'meta_color': '#3FCF8E'}},
    },
    'claude': {
        'stroke': 1.5,
        'ink': '#141413',
        'paper': '#FAF9F5',
        'node_fill': '#FFFFFF',
        'border': '#B0AEA5',
        'wire': '#5E5D59',
        'accent_fill': '#E3DACC',
        'accent_border': '#D97757',
        'hero': ('#D97757', '#141413'),
        'container': ('#F0EEE6', '#D1CFC5'),
        'radius': 12,
        'arrow': 'tri',
        'label_font': ('Inter', 'Medium', 14.5, 0.0),
        'sub_font': ('Inter', 'Regular', 13.0, 0.0),
        'title_font': ('Source Serif 4', 'SemiBold', 24.0, 0.0),
        'edge_font': ('Inter', 'Regular', 12.5, 0.0),
        'meta_font': ('Inter', 'Regular', 12.5, 0.0),
        'meta_color': '#5E5D59',
        'uppercase': False,
        'icon_size': 26,
        'pad': (20, 18, 16),
        'min_node': (160, 96),
        'label_lh': 20, 'sub_lh': 18, 'meta_lh': 18,
        'item_h': 32, 'item_gap': 8, 'item_boxed': True,
        'chip': 52,
        'themes': {'dark': {'ink': '#FAF9F5', 'paper': '#1F1E1D', 'node_fill': '#30302E',
                            'border': '#5E5D59', 'wire': '#B0AEA5', 'accent_fill': '#3D3D3A',
                            'container': ('#262624', '#3D3D3A'), 'meta_color': '#B0AEA5'}},
    },
    'modal': {
        'stroke': 1.5,
        'ink': '#E3E5E1',
        'paper': '#040804',
        'node_fill': '#131412',
        'border': '#4B4D4A',
        'wire': '#A8ABA6',
        'accent_fill': '#124F11',
        'accent_border': '#7FEE64',
        'hero': ('#7FEE64', '#040804'),
        'container': ('#0E0F0D', '#4B4D4A'),
        'radius': 8,
        'arrow': 'open',
        'label_font': ('DM Mono', 'Medium', 13.5, 0.06),
        'sub_font': ('Inter', 'Regular', 13.0, 0.0),
        'title_font': ('Inter', 'SemiBold', 22.0, 0.0),
        'edge_font': ('DM Mono', 'Medium', 12.5, 0.06),
        'meta_font': ('DM Mono', 'Medium', 12.5, 0.02),
        'meta_color': '#7FEE64',
        'uppercase': True,
        'icon_size': 26,
        'pad': (22, 20, 18),
        'min_node': (176, 110),
        'label_lh': 20, 'sub_lh': 18, 'meta_lh': 18,
        'item_h': 32, 'item_gap': 8, 'item_boxed': True,
        'chip': 52,
        'themes': {'light': {'ink': '#10120F', 'paper': '#FCFDFC', 'node_fill': '#F4F6F4',
                             'border': '#C4C7C1', 'wire': '#6C6E6A', 'accent_fill': '#D8F9D9',
                             'accent_border': '#088644', 'hero': ('#10120F', '#7FEE64'),
                             'container': ('#F9FBF9', '#D3D6D0'), 'meta_color': '#088644'}},
    },
}

# Local fonts for measuring metrics. Glyphs Arial lacks (such as CJK) are approximated as 1em wide.
FONT_LOCAL = {
    ('Arial', 'Regular'): '/System/Library/Fonts/Supplemental/Arial.ttf',
    ('Arial', 'Bold'): '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
}

FONT_URLS = {
    # google/fonts ships Sans as one variable TTF; metrics come from its default instance
    ('IBM Plex Mono', 'Medium'): 'https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexmono/IBMPlexMono-Medium.ttf',
    ('IBM Plex Sans', 'Regular'): 'https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexsans/IBMPlexSans%5Bwdth%2Cwght%5D.ttf',
    ('IBM Plex Sans', 'SemiBold'): 'https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexsans/IBMPlexSans%5Bwdth%2Cwght%5D.ttf',
    ('Inter', 'Regular'): 'https://raw.githubusercontent.com/google/fonts/main/ofl/inter/Inter%5Bopsz%2Cwght%5D.ttf',
    ('Inter', 'Medium'): 'https://raw.githubusercontent.com/google/fonts/main/ofl/inter/Inter%5Bopsz%2Cwght%5D.ttf',
    ('Inter', 'SemiBold'): 'https://raw.githubusercontent.com/google/fonts/main/ofl/inter/Inter%5Bopsz%2Cwght%5D.ttf',
    ('Source Serif 4', 'SemiBold'): 'https://raw.githubusercontent.com/google/fonts/main/ofl/sourceserif4/SourceSerif4%5Bopsz%2Cwght%5D.ttf',
    ('DM Mono', 'Medium'): 'https://raw.githubusercontent.com/google/fonts/main/ofl/dmmono/DMMono-Medium.ttf',
}

ICON_SOURCES = {
    'lucide': 'https://unpkg.com/lucide-static@0.462.0/icons/{name}.svg',
    'feather': 'https://unpkg.com/feather-icons@4.29.2/dist/icons/{name}.svg',
    'heroicons': 'https://unpkg.com/heroicons@2.2.0/24/outline/{name}.svg',
}


def fetch(url, dest):
    if os.path.exists(dest):
        return dest
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    req = urllib.request.Request(url, headers={'User-Agent': 'diagkit/0.1'})
    with urllib.request.urlopen(req, timeout=30) as r, open(dest, 'wb') as f:
        f.write(r.read())
    return dest


# ============================================================ font metrics
class Face:
    def __init__(self, family, weight):
        if (family, weight) in FONT_LOCAL:
            path = FONT_LOCAL[(family, weight)]
        else:
            path = fetch(FONT_URLS[(family, weight)],
                         os.path.join(CACHE, 'fonts', f'{family}-{weight}.ttf'.replace(' ', '')))
        self.path = path
        f = TTFont(path)
        self.upm = f['head'].unitsPerEm
        self.cmap = f.getBestCmap()
        hmtx = f['hmtx']
        self.adv = {c: hmtx[g][0] for c, g in self.cmap.items()}

    def width(self, text, size, tracking_em=0.0):
        w = sum(self.adv.get(ord(c), self.upm) for c in text) * size / self.upm
        if len(text) > 1:
            w += tracking_em * size * (len(text) - 1)
        return w


_faces = {}


def face(family, weight):
    if (family, weight) not in _faces:
        _faces[(family, weight)] = Face(family, weight)
    return _faces[(family, weight)]


def text_w(font_spec, text):
    fam, wt, size, tr = font_spec
    return face(fam, wt).width(text, size, tr)


# ============================================================ icons
ICON_LICENSES = {'lucide': 'ISC (Lucide)', 'feather': 'MIT (Feather)', 'heroicons': 'MIT (Heroicons)'}


def load_icon(ref):
    """'lucide:user' -> (viewbox_size, inner_svg). Strips stroke/fill/stroke-width so they inherit."""
    set_, _, name = ref.partition(':')
    if set_ not in ICON_SOURCES:
        sys.exit(f'unknown icon set: {set_} (supported: {", ".join(ICON_SOURCES)})')
    p = fetch(ICON_SOURCES[set_].format(name=name), os.path.join(CACHE, 'icons', set_, f'{name}.svg'))
    src = open(p, encoding='utf-8').read()
    vb = re.search(r'viewBox="0 0 (\d+) (\d+)"', src)
    m = re.search(r'<svg[^>]*>(.*)</svg>', src, re.S)
    inner = m.group(1)
    inner = re.sub(r'\s(?:stroke-width|stroke|fill)="[^"]*"', '', inner)
    inner = re.sub(r'<!--.*?-->', '', inner, flags=re.S)
    return float(vb.group(1)), inner.strip()


# ============================================================ logo images
def img_dim(path):
    """Size of a png/jpeg/svg, for its aspect ratio. Falls back to a square on failure."""
    try:
        b = open(path, 'rb').read()
        if b[:8] == b'\x89PNG\r\n\x1a\n':
            import struct
            return struct.unpack('>II', b[16:24])
        if b[:2] == b'\xff\xd8':
            i = 2
            while i < len(b) - 9:
                if b[i] != 0xFF:
                    i += 1
                    continue
                mk = b[i + 1]
                if 0xC0 <= mk <= 0xCF and mk not in (0xC4, 0xC8, 0xCC):
                    import struct
                    h, w = struct.unpack('>HH', b[i + 5:i + 9])
                    return (w, h)
                i += 2 + int.from_bytes(b[i + 2:i + 4], 'big')
        s = b.decode('utf-8', 'ignore')
        m = re.search(r'viewBox="[\d.\s-]*?([\d.]+)\s+([\d.]+)"\s*', s)
        if m:
            return (float(m.group(1)), float(m.group(2)))
    except Exception:
        pass
    return (1, 1)


def data_uri(path):
    import base64
    mime = {'png': 'image/png', 'jpg': 'image/jpeg', 'jpeg': 'image/jpeg',
            'svg': 'image/svg+xml', 'webp': 'image/webp'}.get(path.rsplit('.', 1)[-1].lower(), 'image/png')
    return f'data:{mime};base64,' + base64.b64encode(open(path, 'rb').read()).decode()


def logo_img(path, x, y, h, w):
    return (f'<image href="{data_uri(path)}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" '
            f'height="{h:.1f}" preserveAspectRatio="xMidYMid meet"/>')


# ============================================================ model
class Node:
    def __init__(self, nid, d, st):
        self.id = nid
        self.cell = d['cell']
        self.span = d.get('span', [1, 1])
        self.fit = bool(d.get('fit'))
        self.label = str(d.get('label', nid))
        self.sub = str(d['sub']) if 'sub' in d else None
        self.meta = str(d['meta']) if 'meta' in d else None   # monospace metadata line (an IP, for example)
        self.items = [(x.get('icon'), x.get('logo'), str(x.get('label', ''))) if isinstance(x, dict)
                      else (None, None, str(x)) for x in d.get('items', [])]
        self.icon = d.get('icon')
        self.icon_size = float(d.get('icon_size', st['icon_size']))   # can be overridden per node
        self.logo = d.get('logo')                                     # logo image (in place of an icon)
        self.logo_w = 0
        if self.logo:
            iw, ih = img_dim(self.logo)
            self.logo_w = self.icon_size * min(max(iw / max(ih, 1e-6), 0.4), 3.2)
        self.accent = bool(d.get('accent'))
        self.hero = bool(d.get('hero'))      # hero node (black box in tailscale, accent fill in other styles)
        self.plain = bool(d.get('plain'))    # no box (icon and label only)
        self.tone = d.get('tone')
        self.fill_mode = d.get('fill', 'pale')
        self.st = st
        up = st['uppercase']
        self.label_lines = [(l.upper() if up else l) for l in self.label.split('\n')]
        self.sub_lines = self.sub.split('\n') if self.sub else []
        # layout mode: stack (vertical, default) / inline (icon and one line side by side) / chip (icon chip with an outside label)
        lay = d.get('layout')
        if not lay:
            if st.get('inline_default') and (self.icon or self.logo) and len(self.label_lines) == 1 \
                    and not self.items and not self.sub and not self.meta and not self.hero:
                lay = 'inline'
            else:
                lay = 'stack'
        self.layout = lay
        padx, padt, padb = st['pad']
        lw = max([text_w(st['label_font'], l) for l in self.label_lines] + [0])
        subw = max([text_w(st['sub_font'], l) for l in self.sub_lines] + [0])
        metaw = text_w(st['meta_font'], self.meta) if self.meta else 0
        itemw = max([text_w(st['sub_font'], t) + (26 if ic or lg else 0) + 24
                     for ic, lg, t in self.items] + [0])
        if lay == 'inline':
            isz = self.icon_size
            lead = self.logo_w + 9 if self.logo else (isz + 9 if self.icon else 0)
            self.req_w = padx * 2 + lead + lw
            self.req_h = max(padt + padb + max(isz, st['label_lh']), st['min_node'][1])
        elif lay == 'chip':
            chip = st['chip']
            self.req_w = max(chip, lw, metaw)
            self.req_h = chip  # ports attach to the chip; the label sits outside, below it
        else:
            w = max(lw, subw, metaw, itemw, self.logo_w)
            h = padt + padb
            if self.logo:
                h += self.icon_size + 8
            elif self.icon:
                h += (st['chip'] if st.get('icon_chip') and not self.hero else self.icon_size) + 8
            h += len(self.label_lines) * st['label_lh']
            if self.sub_lines:
                h += 4 + len(self.sub_lines) * st['sub_lh']
            if self.meta:
                h += 2 + st['meta_lh']
            if self.items:
                h += 8 + len(self.items) * (st['item_h'] + st['item_gap']) - st['item_gap']
            self.req_w = max(w + padx * 2, st['min_node'][0], float(d.get('w', 0)))
            self.req_h = max(h, st['min_node'][1], float(d.get('h', 0)))
        self.x = self.y = self.w = self.h = 0

    def port(self, side, at=0.5):
        if side == 'left':
            return (self.x, self.y + self.h * at, (-1, 0))
        if side == 'right':
            return (self.x + self.w, self.y + self.h * at, (1, 0))
        if side == 'top':
            return (self.x + self.w * at, self.y, (0, -1))
        if side == 'bottom':
            return (self.x + self.w * at, self.y + self.h, (0, 1))
        sys.exit(f'unknown side: {side}')


def node_paint(n, st):
    """Map a role to (fill, border|None, text color), so one spec renders cleanly in every style."""
    ink, paper = st['ink'], st['paper']
    hero = st.get('hero')
    if n.hero:
        return (hero[0], None, hero[1]) if hero else (ink, None, paper)
    if st.get('chrome') == 'flat':
        if n.fill_mode == 'white' or n.tone == 'b':
            return st['white'], st['hairline'], ink
        return st['card'], None, ink
    if 'tones' in st and n.tone in st.get('tones', {}):
        pale, border = st['tones'][n.tone]
        return (pale if n.fill_mode == 'pale' else paper), border, ink
    border = st.get('border', ink)
    if n.accent or n.tone == 'b':
        return st.get('accent_fill', paper), st.get('accent_border', border), ink
    return st.get('node_fill', paper), border, ink


# ============================================================ routing
SNAP = 14   # a Z route whose ends differ by less than this snaps to a straight line (prevents slight stair-step jogs)
JOG = 14    # an inner segment shorter than this is a stair-step jog, which lint reports


def route(p1, d1, p2, d2, via=None):
    """Orthogonal polyline with 0, 1, or 2 bends, plus an optional via (channel coordinate).
    Diagonals cannot occur. If the ends differ by less than SNAP, both snap to the midpoint and
    the wire becomes straight (ports can slide along their side)."""
    (x1, y1), (x2, y2) = p1, p2
    if d1[0] and d2[0]:
        if abs(y1 - y2) < SNAP:
            ym = (y1 + y2) / 2
            return [(x1, ym), (x2, ym)]
        mx = via if via is not None else (x1 + x2) / 2
        return [(x1, y1), (mx, y1), (mx, y2), (x2, y2)]
    if d1[1] and d2[1]:
        if abs(x1 - x2) < SNAP:
            xm = (x1 + x2) / 2
            return [(xm, y1), (xm, y2)]
        my = via if via is not None else (y1 + y2) / 2
        return [(x1, y1), (x1, my), (x2, my), (x2, y2)]
    if d1[0]:
        return [(x1, y1), (x2, y1), (x2, y2)]
    return [(x1, y1), (x1, y2), (x2, y2)]


def segments(poly):
    return list(zip(poly[:-1], poly[1:]))


def seg_cross(a, b):
    (ax1, ay1), (ax2, ay2) = a
    (bx1, by1), (bx2, by2) = b
    a_h, b_h = ay1 == ay2, by1 == by2
    if a_h == b_h:
        return None
    h, v = (a, b) if a_h else (b, a)
    hy, vx = h[0][1], v[0][0]
    hx1, hx2 = sorted((h[0][0], h[1][0]))
    vy1, vy2 = sorted((v[0][1], v[1][1]))
    eps = 0.5
    if hx1 + eps < vx < hx2 - eps and vy1 + eps < hy < vy2 - eps:
        return (vx, hy)
    return None


def path_d(poly, r):
    """Orthogonal polyline -> SVG path. With r > 0, bends are rounded (tailscale style)."""
    if r <= 0 or len(poly) < 3:
        return 'M ' + ' L '.join(f'{x:.1f},{y:.1f}' for x, y in poly)
    d = f'M {poly[0][0]:.1f},{poly[0][1]:.1f}'
    for i in range(1, len(poly) - 1):
        (px, py), (vx, vy), (nx, ny) = poly[i - 1], poly[i], poly[i + 1]
        l1, l2 = math.hypot(vx - px, vy - py), math.hypot(nx - vx, ny - vy)
        if l1 < 0.5 or l2 < 0.5:
            d += f' L {vx:.1f},{vy:.1f}'
            continue
        rr = min(r, l1 / 2, l2 / 2)
        ax = vx - (vx - px) / l1 * rr
        ay = vy - (vy - py) / l1 * rr
        bx = vx + (nx - vx) / l2 * rr
        by = vy + (ny - vy) / l2 * rr
        d += f' L {ax:.1f},{ay:.1f} Q {vx:.1f},{vy:.1f} {bx:.1f},{by:.1f}'
    d += f' L {poly[-1][0]:.1f},{poly[-1][1]:.1f}'
    return d


# ============================================================ svg helpers
def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def font_attr(spec):
    fam, wt, size, tr = spec
    weights = {'Regular': 400, 'Medium': 500, 'SemiBold': 600, 'Bold': 700}
    generic = 'ui-monospace, monospace' if 'Mono' in fam else 'serif' if 'Serif' in fam else 'sans-serif'
    name = f"'{fam}'" if re.search(r'\b\d', fam) else fam   # a bare CSS family name cannot hold a token that starts with a digit
    a = f'font-family="{name}, {generic}"'
    a += f' font-size="{size}" font-weight="{weights[wt]}"'
    if tr:
        a += f' letter-spacing="{tr}em"'
    return a


def icon_g(ref, x, y, size, color, S):
    vb, inner = load_icon(ref)
    k = size / vb
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({k:.4f})" fill="none" '
            f'stroke="{color}" stroke-width="{S / k:.3f}" stroke-linecap="round" '
            f'stroke-linejoin="round">{inner}</g>')


# ============================================================ gen
def gen(spec_path, out_path, style_override=None, mode_override=None):
    spec = yaml.safe_load(open(spec_path, encoding='utf-8'))
    style_name = style_override or spec.get('style')
    if style_name not in STYLES:
        sys.exit(f'style must be one of {list(STYLES)} (got: {style_name})')
    import copy
    st = copy.deepcopy(STYLES[style_name])
    th = spec.get('theme') or {}
    if isinstance(th, str):
        th = {'mode': th}
    mode = mode_override or th.get('mode')
    if mode not in (None, 'light', 'dark'):
        sys.exit(f'theme mode must be light or dark (got: {mode})')
    for k, v in st.pop('themes', {}).get(mode, {}).items():
        st[k] = v
    # theme: only the values of existing tokens can be overridden; no tokens can be added, so limits such as the color count hold
    for k, v in th.items():
        if k in ('font_scale', 'mode'):
            continue
        if k == 'tones' and isinstance(v, dict) and 'tones' in st:
            for tk, tv in v.items():
                st['tones'][tk] = tuple(tv)
        elif k in st:
            st[k] = tuple(v) if isinstance(st[k], tuple) and isinstance(v, (list, tuple)) else v
        else:
            sys.exit(f'theme: unknown token {k} (only the values of existing {style_name} tokens can be overridden)')
    fs = float(th.get('font_scale', 1))
    if fs != 1:  # enlarge text for slides (geometry stays, only text size scales)
        for fk in ('label_font', 'sub_font', 'title_font', 'edge_font', 'meta_font'):
            fam, wt, size, tr = st[fk]
            st[fk] = (fam, wt, round(size * fs, 1), tr)
    # logo: paths resolve relative to the spec file
    for d in spec.get('nodes', {}).values():
        if d.get('logo'):
            d['logo'] = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(spec_path)), d['logo']))
        for it in d.get('items', []):
            if isinstance(it, dict) and it.get('logo'):
                it['logo'] = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(spec_path)), it['logo']))
    S = st['stroke']
    ink, paper = st['ink'], st['paper']
    accent = st.get('accent_fill', paper)
    wire_default = st.get('wire', ink)

    nodes = {nid: Node(nid, d, st) for nid, d in spec['nodes'].items()}
    cols, rows = spec['grid']
    gx, gy = spec.get('gutter', [120, 120])
    margin = spec.get('margin', 48)
    title = spec.get('title')
    top = margin + (46 if title else 0)

    # grid sizes (one width per column, one height per row; span nodes do not set sizes)
    col_w = [max([n.req_w for n in nodes.values() if n.cell[0] == c and n.span[0] == 1] + [110])
             for c in range(cols)]
    row_h = [max([n.req_h for n in nodes.values() if n.cell[1] == r and n.span[1] == 1] + [42])
             for r in range(rows)]
    col_x = [margin + sum(col_w[:c]) + gx * c for c in range(cols)]
    row_y = [top + sum(row_h[:r]) + gy * r for r in range(rows)]
    for n in nodes.values():
        c, r = n.cell
        sc, sr = n.span
        n.w = sum(col_w[c:c + sc]) + gx * (sc - 1)
        n.h = sum(row_h[r:r + sr]) + gy * (sr - 1)
        n.x, n.y = col_x[c], row_y[r]
        if n.layout == 'chip':      # ports attach to the chip rect (label outside, below)
            chip = st['chip']
            n.x += (n.w - chip) / 2
            n.y += (n.h - chip) / 2
            n.w = n.h = chip
        elif n.fit or n.layout == 'inline' or n.plain:
            fh = min(n.req_h, n.h)
            n.y += (n.h - fh) / 2
            n.h = fh
            if n.plain or n.layout == 'inline':
                fw = min(n.req_w, n.w)
                n.x += (n.w - fw) / 2
                n.w = fw

    W = margin * 2 + sum(col_w) + gx * (cols - 1)
    H = top + margin + sum(row_h) + gy * (rows - 1)

    # ---------------- wires (plain edges, bus merges, and fan-outs) ----------------
    def port_of(ref, at):
        m = re.match(r'(\w+)\.(\w+)', ref)
        return nodes[m.group(1)].port(m.group(2), float(at))

    wires = []

    def add(poly, color, arrow=True, both=False, label=None, label_at=None):
        wires.append({'poly': poly, 'color': color, 'arrow': arrow, 'both': both,
                      'label': label, 'label_at': label_at})

    for e in spec.get('edges', []):
        color = {'ok': st.get('ok', ink), 'ng': st.get('ng', ink)}.get(e.get('tone'), wire_default)
        if 'bus' in e:
            pts = [port_of(ref, e.get('bus_at', 0.5)) for ref in e['bus']]
            if 'to' in e:      # merge: branches -> trunk -> one arrow
                tx, ty, td = port_of(e['to'], e.get('to_at', 0.5))
                if td[0]:
                    trunk = e.get('via', (max(x for x, _, _ in pts) + tx) / 2)
                    for (bx, by, _) in pts:
                        add([(bx, by), (trunk, by), (trunk, ty)], color, arrow=False)
                    add([(trunk, ty), (tx, ty)], color, label=e.get('label'))
                else:
                    trunk = e.get('via', (max(y for _, y, _ in pts) + ty) / 2)
                    for (bx, by, _) in pts:
                        add([(bx, by), (bx, trunk), (tx, trunk)], color, arrow=False)
                    add([(tx, trunk), (tx, ty)], color, label=e.get('label'))
            else:              # fan-out: one wire -> trunk -> an arrow on each branch
                sx, sy, sd = port_of(e['from'], e.get('from_at', 0.5))
                if sd[0]:
                    trunk = e.get('via', (sx + min(x for x, _, _ in pts)) / 2)
                    add([(sx, sy), (trunk, sy)], color, arrow=False, label=e.get('label'))
                    for (bx, by, _) in pts:
                        add([(trunk, sy), (trunk, by), (bx, by)], color)
                else:
                    trunk = e.get('via', (sy + min(y for _, y, _ in pts)) / 2)
                    add([(sx, sy), (sx, trunk)], color, arrow=False, label=e.get('label'))
                    for (bx, by, _) in pts:
                        add([(sx, trunk), (bx, trunk), (bx, by)], color)
            continue
        x1, y1, d1 = port_of(e['from'], e.get('from_at', 0.5))
        x2, y2, d2 = port_of(e['to'], e.get('to_at', 0.5))
        add(route((x1, y1), d1, (x2, y2), d2, e.get('via')), color,
            both=bool(e.get('both')), label=e.get('label'), label_at=e.get('label_at'))

    # list crossings (later wires pass over earlier ones; full casing keeps every crossing readable)
    ncross = 0
    for i, w in enumerate(wires):
        for j in range(i):
            for sa in segments(w['poly']):
                for sb in segments(wires[j]['poly']):
                    if seg_cross(sa, sb):
                        ncross += 1

    # detect stair-step jogs: an inner segment (not at an end) shorter than JOG means the ends' at or
    # the via are misaligned. Whatever snapping did not straighten surfaces here, and lint fails it
    njogs = 0
    for w in wires:
        segs = segments(w['poly'])
        for k, ((ax, ay), (bx, by)) in enumerate(segs):
            if 0 < k < len(segs) - 1 and math.hypot(bx - ax, by - ay) < JOG:
                njogs += 1

    # ---------------- drawing ----------------
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" '
         f'width="{W:.0f}" height="{H:.0f}" role="img">',
         f'<rect width="{W:.0f}" height="{H:.0f}" fill="{paper}"/>']

    # arrowheads (style token: open / tri) with built-in casing in the canvas color, one per wire color
    wire_colors = sorted({w['color'] for w in wires})
    defs = []
    for ci, col in enumerate(wire_colors):
        if st['arrow'] == 'open':
            head = (f'<path d="M1,1 L8.5,5 L1,9" fill="none" stroke="{paper}" stroke-width="{S + 3.5}" '
                    f'stroke-linecap="round" stroke-linejoin="round"/>'
                    f'<path d="M1,1 L8.5,5 L1,9" fill="none" stroke="{col}" stroke-width="{S}" '
                    f'stroke-linecap="round" stroke-linejoin="round"/>')
            mk = 'refX="8.5" refY="5"'
        else:
            head = (f'<path d="M0.5,1 L10,5 L0.5,9 Z" fill="{paper}" stroke="{paper}" stroke-width="3.5" '
                    f'stroke-linejoin="round"/><path d="M0.5,1 L10,5 L0.5,9 Z" fill="{col}"/>')
            mk = 'refX="9.5" refY="5"'
        defs.append(f'<marker id="me{ci}" markerUnits="userSpaceOnUse" markerWidth="22" '
                    f'markerHeight="22" {mk} orient="auto">{head}</marker>')
        defs.append(f'<marker id="ms{ci}" markerUnits="userSpaceOnUse" markerWidth="22" '
                    f'markerHeight="22" {mk} orient="auto-start-reverse">{head}</marker>')
    o.append('<defs>' + ''.join(defs) + '</defs>')

    if title:
        o.append(f'<text x="{margin}" y="{margin + 14}" {font_attr(st["title_font"])} fill="{ink}">{esc(title)}</text>')

    # containers
    cpad = st.get('container_pad', (24, 62, 20))
    for cont in spec.get('containers', []):
        (c1, r1), (c2, r2) = cont['cells']
        x1, y1 = col_x[c1] - cpad[0], row_y[r1] - cpad[1]
        x2, y2 = col_x[c2] + col_w[c2] + cpad[0], row_y[r2] + row_h[r2] + cpad[2]
        clabel = cont.get('label', '')
        if st.get('container_chrome') == 'header':
            band = 52 if cont.get('meta') else 40
            o.append(f'<rect class="dk" x="{x1:.1f}" y="{y1:.1f}" width="{x2 - x1:.1f}" '
                     f'height="{y2 - y1:.1f}" rx="{st["radius"]}" fill="{st["white"]}" '
                     f'stroke="{st["hairline"]}" stroke-width="{S}"/>')
            o.append(f'<path class="dkband" d="M {x1:.1f},{y1 + band:.1f} L {x1:.1f},{y1 + st["radius"]:.1f} '
                     f'Q {x1:.1f},{y1:.1f} {x1 + st["radius"]:.1f},{y1:.1f} L {x2 - st["radius"]:.1f},{y1:.1f} '
                     f'Q {x2:.1f},{y1:.1f} {x2:.1f},{y1 + st["radius"]:.1f} L {x2:.1f},{y1 + band:.1f} Z" '
                     f'fill="{st["card"]}"/>')
            lx = x1 + 16
            if 'dot' in st:
                o.append(f'<circle cx="{lx + 3:.1f}" cy="{y1 + band / 2 - (7 if cont.get("meta") else 0):.1f}" '
                         f'r="3" fill="{st["dot"]}"/>')
                lx += 14
            if cont.get('icon'):
                o.append(icon_g(cont['icon'], lx, y1 + band / 2 - 9 - (7 if cont.get('meta') else 0), 18, ink, S))
                lx += 26
            base = y1 + band / 2 + 5
            fam, _, sz, tr = st['label_font']
            bold = font_attr((fam, 'Bold', sz, tr))   # headings are bold (a duplicate attribute would make the XML invalid)
            if cont.get('meta'):
                o.append(f'<text x="{lx:.1f}" y="{base - 9:.1f}" {bold} '
                         f'fill="{ink}">{esc(clabel)}</text>')
                o.append(f'<text x="{lx:.1f}" y="{base + 9:.1f}" {font_attr(st["meta_font"])} '
                         f'fill="#8B857A">{esc(cont["meta"])}</text>')
            else:
                o.append(f'<text x="{lx:.1f}" y="{base:.1f}" {bold} '
                         f'fill="{ink}">{esc(clabel)}</text>')
            continue
        pale, border = st['tones'][cont.get('tone', 'b')] if 'tones' in st else st.get('container', (accent, ink))
        cfill = pale if cont.get('fill', 'pale') == 'pale' else paper
        o.append(f'<rect class="dk" x="{x1:.1f}" y="{y1:.1f}" width="{x2 - x1:.1f}" height="{y2 - y1:.1f}" '
                 f'rx="{st["radius"]}" fill="{cfill}" stroke="{border}" stroke-width="{S}"/>')
        if clabel:
            tw = text_w(st['label_font'], clabel)
            cx0 = (x1 + x2) / 2
            ly = y1 + 24
            if cont.get('icon'):
                gx0 = cx0 - (tw + 30) / 2
                o.append(icon_g(cont['icon'], gx0, ly - 16, 22, ink, S))
                o.append(f'<text x="{gx0 + 30:.1f}" y="{ly:.1f}" {font_attr(st["label_font"])} '
                         f'fill="{ink}">{esc(clabel)}</text>')
            else:
                o.append(f'<text x="{cx0:.1f}" y="{ly:.1f}" text-anchor="middle" '
                         f'{font_attr(st["label_font"])} fill="{ink}">{esc(clabel)}</text>')

    # nodes
    for n in nodes.values():
        fill, border, tcol = node_paint(n, st)
        icon_col = tcol
        if n.layout == 'chip':
            o.append(f'<rect class="dk" x="{n.x:.1f}" y="{n.y:.1f}" width="{n.w}" height="{n.h}" '
                     f'rx="{min(st["radius"] + 2, 12)}" fill="{fill}"'
                     + (f' stroke="{border}" stroke-width="{S}"' if border else '') + '/>')
            if n.icon:
                isz = st['chip'] - 20
                o.append(icon_g(n.icon, n.x + 10, n.y + 10, isz, icon_col, S))
            ly = n.y + n.h + 8
            for l in n.label_lines:
                ly += st['label_lh']
                o.append(f'<text x="{n.x + n.w / 2:.1f}" y="{ly - 5:.1f}" text-anchor="middle" '
                         f'{font_attr(st["label_font"])} fill="{ink}">{esc(l)}</text>')
            if n.meta:
                ly += st['meta_lh']
                o.append(f'<text x="{n.x + n.w / 2:.1f}" y="{ly - 5:.1f}" text-anchor="middle" '
                         f'{font_attr(st["meta_font"])} fill="{st["meta_color"]}">{esc(n.meta)}</text>')
            continue
        if not n.plain:
            o.append(f'<rect class="dk" x="{n.x:.1f}" y="{n.y:.1f}" width="{n.w:.1f}" height="{n.h:.1f}" '
                     f'rx="{st["radius"]}" fill="{fill}"'
                     + (f' stroke="{border}" stroke-width="{S}"' if border else '') + '/>')
        cx = n.x + n.w / 2
        if n.layout == 'inline':
            padx = st['pad'][0]
            tx0 = n.x + padx
            isz = n.icon_size
            if n.logo:
                o.append(logo_img(n.logo, tx0, n.y + (n.h - isz) / 2, isz, n.logo_w))
                tx0 += n.logo_w + 9
            elif n.icon:
                o.append(icon_g(n.icon, tx0, n.y + (n.h - isz) / 2, isz, icon_col, S))
                tx0 += isz + 9
            o.append(f'<text x="{tx0:.1f}" y="{n.y + n.h / 2 + 5:.1f}" {font_attr(st["label_font"])} '
                     f'fill="{tcol}">{esc(n.label_lines[0])}</text>')
            continue
        # stack
        chip_mode = st.get('icon_chip') and n.icon and not n.hero and not n.logo
        icon_block = ((st['chip'] if chip_mode else n.icon_size) + 8) if (n.icon or n.logo) else 0
        content_h = (icon_block + len(n.label_lines) * st['label_lh']
                     + (4 + len(n.sub_lines) * st['sub_lh'] if n.sub_lines else 0)
                     + (2 + st['meta_lh'] if n.meta else 0)
                     + (8 + len(n.items) * (st['item_h'] + st['item_gap']) - st['item_gap'] if n.items else 0))
        y = n.y + (n.h - content_h) / 2
        if n.logo:
            o.append(logo_img(n.logo, cx - n.logo_w / 2, y, n.icon_size, n.logo_w))
            y += n.icon_size + 8
        elif n.icon:
            if chip_mode:
                chip = st['chip']
                cfill = st['card'] if n.plain or n.fill_mode == 'white' else st.get('white', paper)
                o.append(f'<rect x="{cx - chip / 2:.1f}" y="{y:.1f}" width="{chip}" height="{chip}" '
                         f'rx="{min(st["radius"] + 2, 12)}" fill="{cfill}"/>')
                isz = chip - 22
                o.append(icon_g(n.icon, cx - isz / 2, y + 11, isz, icon_col, S))
                y += chip + 8
            else:
                isz = n.icon_size
                o.append(icon_g(n.icon, cx - isz / 2, y, isz, icon_col, S))
                y += isz + 8
        for l in n.label_lines:
            y += st['label_lh']
            o.append(f'<text x="{cx:.1f}" y="{y - 5:.1f}" text-anchor="middle" '
                     f'{font_attr(st["label_font"])} fill="{tcol}">{esc(l)}</text>')
        if n.sub_lines:
            y += 4
            for l in n.sub_lines:
                y += st['sub_lh']
                dot = ''
                if n.hero and 'dot' in st:
                    lw2 = text_w(st['sub_font'], l)
                    dot = f'<circle cx="{cx - lw2 / 2 - 8:.1f}" cy="{y - 9:.1f}" r="3" fill="{st["dot"]}"/>'
                o.append(dot + f'<text x="{cx:.1f}" y="{y - 5:.1f}" text-anchor="middle" '
                               f'{font_attr(st["sub_font"])} fill="{tcol}">{esc(l)}</text>')
        if n.meta:
            y += 2 + st['meta_lh']
            o.append(f'<text x="{cx:.1f}" y="{y - 5:.1f}" text-anchor="middle" '
                     f'{font_attr(st["meta_font"])} fill="{st["meta_color"]}">{esc(n.meta)}</text>')
        if n.items:
            y += 8
            iw = n.w - st['pad'][0] * 2
            for ic, lg, it in n.items:
                if st['item_boxed']:
                    o.append(f'<rect class="dk" x="{cx - iw / 2:.1f}" y="{y:.1f}" width="{iw}" '
                             f'height="{st["item_h"]}" rx="{max(st["radius"] - 3, 3)}" fill="{paper}" '
                             f'stroke="{st.get("border", ink)}" stroke-width="{S}"/>')
                    o.append(f'<text x="{cx:.1f}" y="{y + st["item_h"] / 2 + 4.5:.1f}" text-anchor="middle" '
                             f'{font_attr(st["sub_font"])} fill="{ink}">{esc(it)}</text>')
                else:
                    isz2 = 18
                    lw2 = isz2 * min(max((lambda d_: d_[0] / max(d_[1], 1e-6))(img_dim(lg)), 0.4), 3.2) if lg else 0
                    tw = text_w(st['sub_font'], it)
                    gx0 = cx - (tw + (lw2 + 8 if lg else (isz2 + 8 if ic else 0))) / 2
                    if lg:
                        o.append(logo_img(lg, gx0, y + (st['item_h'] - isz2) / 2, isz2, lw2))
                        gx0 += lw2 + 8
                    elif ic:
                        o.append(icon_g(ic, gx0, y + (st['item_h'] - isz2) / 2, isz2, tcol, S))
                        gx0 += isz2 + 8
                    o.append(f'<text x="{gx0:.1f}" y="{y + st["item_h"] / 2 + 4.5:.1f}" '
                             f'{font_attr(st["sub_font"])} fill="{tcol}">{esc(it)}</text>')
                y += st['item_h'] + st['item_gap']

    # wires in declaration order, each drawn first as a thicker canvas-color copy behind it, so it stays readable wherever it crosses
    def shrink(poly, d=2.5):
        p = [list(pt) for pt in poly]
        for idx, other in ((0, 1), (-1, -2)):
            dx, dy = p[other][0] - p[idx][0], p[other][1] - p[idx][1]
            L = math.hypot(dx, dy) or 1
            k = min(d, L / 2) / L
            p[idx][0] += dx * k
            p[idx][1] += dy * k
        return p

    wr = st.get('wire_radius', 0)
    for w in wires:
        ci = wire_colors.index(w['color'])
        o.append(f'<path d="{path_d(shrink(w["poly"]), wr)}" fill="none" stroke="{paper}" '
                 f'stroke-width="{S + 3.5}" stroke-linejoin="round" stroke-linecap="butt"/>')
        mks = (f' marker-end="url(#me{ci})"' if w['arrow'] else '') \
            + (f' marker-start="url(#ms{ci})"' if w['both'] else '')
        o.append(f'<path class="dkwire" d="{path_d(w["poly"], wr)}" fill="none" stroke="{w["color"]}" '
                 f'stroke-width="{S}" stroke-linejoin="round"{mks}/>')
        if w['label']:
            segs = segments(w['poly'])
            hsegs = [s for s in segs if abs(s[0][1] - s[1][1]) < 0.5]
            seg = max(hsegs or segs, key=lambda s: abs(s[1][0] - s[0][0]) + abs(s[1][1] - s[0][1]))
            at = float(w['label_at']) if w['label_at'] is not None else 0.5
            lx = seg[0][0] + (seg[1][0] - seg[0][0]) * at
            ly = seg[0][1] + (seg[1][1] - seg[0][1]) * at
            lbl = w['label'].upper() if st['uppercase'] else w['label']
            o.append(f'<text x="{lx:.1f}" y="{ly - 9:.1f}" text-anchor="middle" {font_attr(st["edge_font"])} '
                     f'fill="{ink}" paint-order="stroke" stroke="{paper}" stroke-width="6" '
                     f'stroke-linejoin="round">{esc(lbl)}</text>')

    import json as _json
    allowed = {v for v in st.values() if isinstance(v, str) and v.startswith('#')}
    allowed |= {c for v in st.values() if isinstance(v, (tuple, list))
                for c in v if isinstance(c, str) and c.startswith('#')}
    allowed |= {c for pair in st.get('tones', {}).values() for c in pair}
    allowed |= {'#8B857A'}  # metadata text in container headers
    meta = {'style': style_name, 'stroke': S, 'ink': ink, 'paper': paper,
            'colors': sorted(allowed), 'crossings': ncross, 'casings': ncross, 'jogs': njogs}
    o.append(f'<!-- diagkit:{_json.dumps(meta)} -->')
    o.append('</svg>')
    open(out_path, 'w', encoding='utf-8').write('\n'.join(o))
    print(f'{out_path}: {W:.0f}x{H:.0f} style={style_name}, nodes={len(nodes)}, wires={len(wires)}, '
          f'crossings={ncross} (all cased)')


# ============================================================ lint (the visual-discipline checklist, automated)
def lint(svg_path):
    import json as _json
    src = open(svg_path, encoding='utf-8').read()
    m = re.search(r'<!-- diagkit:(\{.*?\}) -->', src)
    if not m:
        sys.exit('not an SVG generated by diagkit (no metadata)')
    meta = _json.loads(m.group(1))
    S, ink, paper = meta['stroke'], meta['ink'], meta['paper']
    allowed = {c.lower() for c in meta['colors']} | {'none', 'currentcolor'}
    ok = True

    def check(name, cond, detail=''):
        nonlocal ok
        print(f'  {"✓" if cond else "✗"} {name}' + (f'  {detail}' if detail else ''))
        ok = ok and cond

    widths = set()
    for g in re.finditer(r'<(\w+)[^>]*>', src):
        tag = g.group(0)
        if 'stroke-width' not in tag or f'stroke="{paper}"' in tag or g.group(1) == 'text':
            continue
        sw = float(re.search(r'stroke-width="([\d.]+)"', tag).group(1))
        sc = re.search(r'scale\(([\d.]+)\)', tag)
        widths.add(round(sw * float(sc.group(1)) if sc else sw, 1))
    check('one stroke width', len(widths) <= 1, f'effective widths: {sorted(widths)}')

    used = {c.lower() for c in re.findall(r'(?:fill|stroke)="(#[0-9A-Fa-f]{3,8})"', src)}
    extra = used - allowed
    check('colors within style tokens', not extra, f'outside tokens: {sorted(extra)}' if extra else f'{len(used)} colors')

    diag = 0
    for pl in re.finditer(r'<path class="dkwire" d="([^"]*)"', src):
        # check orthogonality on L segments only (Q is a rounded elbow; its end point becomes the previous point)
        prev = None
        for cmd in re.finditer(r'([MLQ]) ([\d.-]+),([\d.-]+)(?: ([\d.-]+),([\d.-]+))?', pl.group(1)):
            c = cmd.group(1)
            end = (float(cmd.group(4)), float(cmd.group(5))) if c == 'Q' \
                else (float(cmd.group(2)), float(cmd.group(3)))
            if c == 'L' and prev is not None:
                if abs(prev[0] - end[0]) > 0.01 and abs(prev[1] - end[1]) > 0.01:
                    diag += 1
            prev = end
    check('all wires orthogonal', diag == 0, f'diagonal segments: {diag}' if diag else '')

    check('every crossing cased', meta['crossings'] == meta['casings'],
          f"crossings {meta['crossings']} / casings {meta['casings']}")

    check('no stair-step jogs', meta.get('jogs', 0) == 0,
          f"short inner segments: {meta.get('jogs', 0)} (the ends' at or the via are misaligned; fix them in the YAML)"
          if meta.get('jogs') else '')

    radii = {re.search(r'rx="([\d.]+)"', t).group(1)
             for t in re.findall(r'<rect class="dk"[^>]*>', src)}
    check('at most two corner radii (nodes/items)', len(radii) <= 2, f'rx: {sorted(radii)}')

    fams = {f.split(',')[0] for f in re.findall(r'font-family="([^"]*)"', src)}
    check('at most two typefaces', len(fams) <= 2, f'{sorted(fams)}')

    check('text is in text elements', '<text' in src and 'aria-hidden' not in src)

    try:  # loading through <img> or marp needs well-formed XML (stricter than inline HTML)
        import xml.dom.minidom as _minidom
        _minidom.parseString(src.encode('utf-8'))
        check('well-formed XML (img/marp compatible)', True)
    except Exception as ex:
        check('well-formed XML (img/marp compatible)', False, str(ex)[:80])

    print('lint: ' + ('pass' if ok else 'violations found'))
    sys.exit(0 if ok else 1)


# ============================================================ png / pdf (delegated to marp-cli; no renderer of our own)
import glob as _glob
import subprocess

MARP_BIN = _glob.glob(os.path.expanduser(
    '~/.npm/_npx/*/node_modules/@marp-team/marp-cli/marp-cli.js'))


def render(svg_path, fmt='png', scale=2):
    """Render an SVG to PNG or PDF with marp-cli (the same rendering path and quality as a deck)."""
    svg_path = os.path.abspath(svg_path)
    d = os.path.dirname(svg_path)
    base = os.path.basename(svg_path)
    svg = open(svg_path, encoding='utf-8').read()
    m = re.search(r'width="(\d+)" height="(\d+)"', svg)
    w, h = int(m.group(1)), int(m.group(2))
    faces = ''
    weights = {'Regular': 400, 'Medium': 500, 'SemiBold': 600}
    for (fam, wt), url in FONT_URLS.items():
        if re.search(rf'font-family="\'?{re.escape(fam)}\'?,', svg):
            p = fetch(url, os.path.join(CACHE, 'fonts', f'{fam}-{wt}.ttf'.replace(' ', '')))
            faces += (f"@font-face{{font-family:'{fam}';font-weight:{weights[wt]};"
                      f"src:url('file://{p}')}}\n")
    theme_p = os.path.join(d, '_diag_theme.css')
    md_p = os.path.join(d, f'_diag_{base}.md')
    open(theme_p, 'w', encoding='utf-8').write(
        f'/* @theme diag */\n{faces}section{{width:{w}px;height:{h}px;padding:0;}}\n'
        'section svg{display:block;}\n')
    # inline, not <img>: an SVG loaded as an image cannot use the page's @font-face fonts
    open(md_p, 'w', encoding='utf-8').write(f'---\nmarp: true\ntheme: diag\n---\n\n{svg}\n')
    out = svg_path.rsplit('.', 1)[0] + ('.png' if fmt == 'png' else '.pdf')
    cmd = (['node', MARP_BIN[0]] if MARP_BIN else ['npx', '--yes', '@marp-team/marp-cli@4'])
    # --no-stdin: with stdin attached, marp blocks waiting for Markdown input
    cmd += ['--no-stdin', '--html', '--allow-local-files', '--theme', theme_p]
    cmd += (['--images', 'png', '--image-scale', str(scale)] if fmt == 'png' else ['--pdf'])
    cmd += [os.path.basename(md_p), '-o', out if fmt == 'pdf' else out]
    try:
        p = subprocess.run(cmd, cwd=d, capture_output=True, text=True, timeout=300)
        if p.returncode != 0:
            sys.exit(f'marp failed:\n{p.stdout}\n{p.stderr}')
        if fmt == 'png':
            one = out.rsplit('.', 1)[0] + '.001.png'   # --images appends a sequence number
            if os.path.exists(one):
                os.replace(one, out)
    finally:
        for f in (theme_p, md_p):
            if os.path.exists(f):
                os.remove(f)
    print(out)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    g = sub.add_parser('gen')
    g.add_argument('spec')
    g.add_argument('-o', '--out')
    g.add_argument('--style', help='override the spec style (render the same layout in another style)')
    g.add_argument('--theme', choices=['light', 'dark'], help='light or dark variant of the style')
    p = sub.add_parser('png')
    p.add_argument('svg')
    p.add_argument('--scale', type=int, default=2)
    q = sub.add_parser('pdf')
    q.add_argument('svg')
    l = sub.add_parser('lint')
    l.add_argument('svg')
    a = ap.parse_args()
    if a.cmd == 'gen':
        out = a.out or (a.spec.rsplit('.', 1)[0] + (f'.{a.style}' if a.style else '')
                        + (f'.{a.theme}' if a.theme else '') + '.svg')
        gen(a.spec, out, a.style, a.theme)
    elif a.cmd == 'png':
        render(a.svg, 'png', a.scale)
    elif a.cmd == 'pdf':
        render(a.svg, 'pdf')
    elif a.cmd == 'lint':
        lint(a.svg)


if __name__ == '__main__':
    main()
