#!/usr/bin/env python3
#
# License: GPL2
# Copyright Mark "Klowner" Riedesel
# https://github.com/Klowner/inkscape-applytransforms
#
# Modified for Vectour maps, whose parser reads only rects and paths, none with a transform.
#
import math

import inkex
from inkex.paths.interfaces import PathCommand
from inkex.transforms import Transform
from inkex.units import parse_unit

# Inkscape's own default precision: inkex's 6 digits would move a path's points by up to 0.0005 px, and anything finer
# writes float noise (108.42100000000001).
NUMBER = "{:.8g}"
PathCommand.number_template = NUMBER

# The vectour parser can't read these shapes, so they always become paths.
TO_PATH_TAGS = {inkex.addNS(tag, 'svg') for tag in ('circle', 'ellipse', 'line', 'polygon', 'polyline')}
UNSUPPORTED_TAGS = {inkex.addNS(tag, 'svg') for tag in ('text', 'image', 'use')}
GEOMETRY_ATTRS = {'x', 'y', 'width', 'height', 'rx', 'ry', 'cx', 'cy', 'r', 'points', 'x1', 'y1', 'x2', 'y2'}
# The vectour parser finds a path by its label (e.g. a street's `baseline`), so it must survive.
LABEL = inkex.addNS('label', 'inkscape')


def is_axis_aligned(transf):
    return (math.isclose(transf.b, 0, abs_tol=1e-9) and math.isclose(transf.c, 0, abs_tol=1e-9)) or \
        (math.isclose(transf.a, 0, abs_tol=1e-9) and math.isclose(transf.d, 0, abs_tol=1e-9))


class SvgCleanup(inkex.EffectExtension):
    def effect(self):
        nodes = self.svg.selected.values() if self.svg.selected else [self.document.getroot()]
        for node in nodes:
            self.fuse(node, Transform())

    def fuse(self, node, parent):
        if not isinstance(node, inkex.BaseElement):
            return
        # Not node.get, which rewrites the attribute in inkex's own format.
        transf = parent @ Transform(node.attrib.get('transform'))

        if node.tag in UNSUPPORTED_TAGS:
            # Its own transform is left as written, so that it isn't rewritten for nothing.
            if parent:
                node.set('transform', str(transf))
                inkex.errormsg(f"Shape {node.TAG} ({node.get('id')}) not yet supported. Not all transforms will be applied. Try Object to path first")
            return

        node.attrib.pop('transform', None)
        # A rect stays a rect only if it stays axis-aligned: otherwise it would need a transform of its own.
        if node.tag in TO_PATH_TAGS or (isinstance(node, inkex.Rectangle) and not is_axis_aligned(transf)):
            node = self.to_path(node)

        if transf:
            if isinstance(node, inkex.PathElement):
                # Inkscape would rebuild the path from these (shape types, path effects), undoing the transform.
                for name in [n for n in node.attrib if ('sodipodi' in n or 'inkscape' in n) and n != LABEL]:
                    del node.attrib[name]
                node.path = node.path.to_absolute().transform(transf)
            elif isinstance(node, inkex.Rectangle):
                self.bake_rect(node, transf)
            self.scale_stroke_width(node, transf)

        # A copy, as a child replaced by a path would end the iteration.
        for child in list(node):
            self.fuse(child, transf)

    @staticmethod
    def to_path(node):
        path = inkex.PathElement()
        for name, value in node.attrib.items():
            if name not in GEOMETRY_ATTRS:
                path.set(name, value)
        path.path = node.path
        path.tail = node.tail
        node.replace_with(path)
        return path

    @staticmethod
    def bake_rect(node, transf):
        x1, y1 = transf.apply_to_point((node.left, node.top))
        x2, y2 = transf.apply_to_point((node.left + node.width, node.top + node.height))
        node.set('x', NUMBER.format(min(x1, x2)))
        node.set('y', NUMBER.format(min(y1, y2)))
        node.set('width', NUMBER.format(abs(x2 - x1)))
        node.set('height', NUMBER.format(abs(y2 - y1)))
        # Turned by 90 degrees, a rect's radii swap, which the linear part of the transform does by itself.
        radii = transf.apply_to_point((node.rx, node.ry)) - transf.apply_to_point((0, 0))
        for name, radius in zip(('rx', 'ry'), radii):
            if node.get(name):
                node.set(name, NUMBER.format(abs(radius)))

    def scale_stroke_width(self, node, transf):
        # Parsed apart from node.style, which would rewrite the attribute even if no stroke width is found.
        style = inkex.Style(node.attrib.get('style', ''))
        width = style.get('stroke-width')
        # Skips keywords like `inherit`, which unittouu would turn into 0.
        if width is None or parse_unit(width) is None:
            return
        width = self.svg.unittouu(width) / self.svg.unittouu('1px')
        style['stroke-width'] = NUMBER.format(width * math.sqrt(abs(transf.a * transf.d - transf.b * transf.c)))
        node.set('style', str(style))


if __name__ == '__main__':
    SvgCleanup().run()
