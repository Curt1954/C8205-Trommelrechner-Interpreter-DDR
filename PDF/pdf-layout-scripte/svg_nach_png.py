# -*- coding: utf-8 -*-
"""Notbehelf ohne rsvg-convert: zeichnet die einfachen SVG der Zahlenformat-Abbildungen mit PIL (nur rect, line, path, text)."""
import re
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont

FD = '/usr/share/fonts/truetype/dejavu/'
NS = '{http://www.w3.org/2000/svg}'


def _farbe(c):
    return None if c in (None, 'none') else c


def render(svg_pfad, png_pfad, dpi=288):
    root = ET.parse(svg_pfad).getroot()
    vb = [float(v) for v in root.get('viewBox').split()]
    k = dpi / 72.0
    im = Image.new('RGB', (round(vb[2] * k), round(vb[3] * k)), 'white')
    d = ImageDraw.Draw(im)
    fonts = {}

    def font(mono, bold, size):
        key = (mono, bold, round(size * k))
        if key not in fonts:
            n = 'DejaVuSansMono' if mono else 'DejaVuSans'
            fonts[key] = ImageFont.truetype(FD + n + ('-Bold' if bold else '') + '.ttf', round(size * k))
        return fonts[key]

    def schraffur(x0, y0, x1, y1):
        d.rectangle([x0, y0, x1, y1], fill='#F3F4F6')
        w, h = int(x1 - x0), int(y1 - y0)
        tile = Image.new('RGBA', (w + 1, h + 1), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        step = 4 * k
        i = -h
        while i < w + h:
            td.line([(i, h), (i + h, 0)], fill='#D1D5DB', width=max(1, round(k * 0.5)))
            i += step
        im.paste(tile, (round(x0), round(y0)), tile)

    def dash_linie(p1, p2, farbe, br, dash):
        ln = ((p2[0] - p1[0]) ** 2 + (p2[1] - p1[1]) ** 2) ** 0.5
        a, b = [float(v) * k for v in dash.replace(',', ' ').split()[:2]]
        t = 0.0
        while t < ln:
            t2 = min(t + a, ln)
            q = lambda u: (p1[0] + (p2[0] - p1[0]) * u / ln, p1[1] + (p2[1] - p1[1]) * u / ln)
            d.line([q(t), q(t2)], fill=farbe, width=br)
            t += a + b

    for e in root.iter():
        tag = e.tag.replace(NS, '')
        if tag == 'rect' and e.get('x') is not None:
            x, y, w, h = [float(e.get(a)) * k for a in ('x', 'y', 'width', 'height')]
            fill = e.get('fill')
            if fill and fill.startswith('url('):
                schraffur(x, y, x + w, y + h)
            elif _farbe(fill):
                d.rectangle([x, y, x + w, y + h], fill=fill)
            st = _farbe(e.get('stroke'))
            if st:
                sw = max(1, round(float(e.get('stroke-width', 1)) * k))
                d.rectangle([x, y, x + w, y + h], outline=st, width=sw)
        elif tag == 'line' and e.get('x1') is not None and e.get('stroke'):
            p1 = (float(e.get('x1')) * k, float(e.get('y1')) * k)
            p2 = (float(e.get('x2')) * k, float(e.get('y2')) * k)
            br = max(1, round(float(e.get('stroke-width', 1)) * k))
            if e.get('stroke-dasharray'):
                dash_linie(p1, p2, e.get('stroke'), br, e.get('stroke-dasharray'))
            else:
                d.line([p1, p2], fill=e.get('stroke'), width=br)
        elif tag == 'path':
            pts = [(float(a) * k, float(b) * k) for a, b in re.findall(r'(-?[\d.]+) (-?[\d.]+)', e.get('d'))]
            if e.get('d').strip().endswith('Z') and _farbe(e.get('fill')):
                d.polygon(pts, fill=e.get('fill'))
            elif _farbe(e.get('stroke')):
                d.line(pts, fill=e.get('stroke'), width=max(1, round(float(e.get('stroke-width', 1)) * k)))
        elif tag == 'text':
            size = float(e.get('font-size'))
            f = font('Mono' in e.get('font-family', ''), e.get('font-weight') == 'bold', size)
            x, y = float(e.get('x')) * k, float(e.get('y')) * k
            anchor = {'middle': 'ms', 'end': 'rs'}.get(e.get('text-anchor'), 'ls')
            d.text((x, y), e.text or '', font=f, fill=e.get('fill'), anchor=anchor)
    im.save(png_pfad, dpi=(dpi, dpi), optimize=True)
    return im.size
