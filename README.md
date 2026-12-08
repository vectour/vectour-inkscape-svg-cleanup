# vectour-inkscape-apply-transforms (SVG Cleanup)
An Inkscape extension which recursively applies transformations to shapes, so that Vectour map .svg files can be read
by the Vectour map parser. A fork of [Klowner/inkscape-applytransforms](https://github.com/Klowner/inkscape-applytransforms) (GPL 2.0).

The parser reads only rects and paths, none with a `transform`, and finds some paths by their label. So, unlike the
original:
- `inkscape:label` is kept on paths (e.g. a street's `baseline`).
- A rect stays a rect whenever the transform keeps it axis-aligned (moved, scaled, flipped or turned by 90°). Turned
  by any other angle, it becomes a path instead of keeping a `transform`.
- Circles, ellipses, lines, polygons and polylines always become paths.
- Shapes and layers without a transform above them are left untouched (no `sodipodi:nodetypes` dropped, nothing
  reformatted), so the diff shows only what was baked.
- Path segments keep their kind: lines stay lines and arcs stay arcs (the original turned them all into cubic curves).
- Numbers are written with Inkscape's 8 significant digits.
- Stroke widths of ellipses are scaled too, and keywords like `inherit` are left alone instead of becoming 0.
- Text inside a transformed group gets one combined transform, its tspans are left alone.

Text, images and clones (`use`) still keep a `transform` of their own.

## Installation

Copy `svgcleanup.inx` and `svgcleanup.py` to your Inkscape user extensions folder:
  * On Linux, `~/.config/inkscape/extensions`
  * On Windows, `%appdata%\inkscape\extensions`
  * On macOS, `~/Library/Application Support/org.inkscape.Inkscape/config/inkscape/extensions`
  * Generally, you should be able to go to the Inkscape Preferences, select `System`, and see the path for `User extensions`

Restart Inkscape if it's running.

## Usage

Select the `shopping_center` layer's content (or nothing, for the whole document) and run:

> Extensions | Vectour | SVG Cleanup

or use it from the command line. The id of the extension is automatically available as an action:

> `inkscape -g --actions ee.vectour.svg-cleanup map.svg`

## Tests

See [TESTING.md](TESTING.md).
