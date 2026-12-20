# Turn the parts of roomie_fit.FCStd into triangles for render.py. Runs in FreeCAD; paths from make_images.sh.
import os, json, FreeCAD
doc = FreeCAD.openDocument(os.path.join(os.environ['ROOMIE_FIT_DIR'], 'roomie_fit.FCStd'))
out = {}
for o in doc.Objects:
    n = o.Name
    if o.TypeId != 'Part::Feature' or not o.Shape.Solids or n.startswith(('USB_', 'SD_', 'HIT', 'Plug_')):
        continue
    v, f = o.Shape.tessellate(0.03 if n in ('Lid', 'Base') else 0.05)
    out[n] = ([[round(c, 4) for c in p] for p in v], f)
json.dump(out, open(os.path.join(os.environ['ROOMIE_TMP'], 'mesh.json'), 'w'))
