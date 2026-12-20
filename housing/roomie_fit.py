# roomie_fit.py: place the roomie boards in the Hammond 1556B housing and check for collisions.
#
# Easiest: ./build.sh (exports the boards from KiCad, then runs this script). Or run it in FreeCAD as a macro.
# Work folder: $ROOMIE_FIT_DIR, else the folder of this file. It needs (see README.md):
#   1556BBK.stp (from Hammond, not in this repo; also found in ../cad/), roomie_v08.step, roomie_v08_exp_board.step,
#   refs_*.json (footprint list, from export_refs.py).
# Outputs: roomie_fit.FCStd (housing + boards + red overlap solids), fit_report.txt, template_data.json,
# simplified speaker and button STEP files.
#
# Cutouts (wheel notch, USB, SD) and test bodies (USB plug, SD card): see CUTOUTS / TEST_BODIES below.
#
# Frames
#   KiCad STEP: x = board x, y = -board y, z = 0 at the B side, 1.6 at the F side.
#   Housing assembly (1556BBK.stp): '1556B Bottom' = shallow part (called Base here): outer floor at
#   y 0, rim at y 15; '1556B TOP' = deep part (called Lid here): y 15..45, closed end at y 45.
#   The mainboard sits in the Base: B side down on the Base's PCB bosses (30 x 50 at x +-15, z +-25,
#   tops at y 12.5; the optional 1556BPL plate rests there too), F side up towards the Lid.
#   Housing centre = board (168.5, 94); board length (board y) runs along z: z = board y - 94.
#   Expansion board: J6 over J6 (exp -> main +10.85, +4.043), B side down,
#   EXP_GAP mm between mainboard F and expansion B (it ends up inside the Lid).
#   Heights in the report are mm above the Base's outer floor (= housing y).

import os, json, time, math
import FreeCAD, Part, Import
from FreeCAD import Vector, Matrix, Placement

HERE = os.environ.get('ROOMIE_FIT_DIR') or (os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd())
HOUSING = next((p for p in (os.path.join(HERE, '1556BBK.stp'), os.path.join(HERE, '..', 'cad', '1556BBK.stp')) if os.path.exists(p)),
               os.path.join(HERE, '1556BBK.stp'))
BOARDS = [  # name, STEP, refs json, extra offset in KiCad-STEP coords of that board
    ('main', 'roomie_v08.step', 'refs_roomie_v08.json'),
    ('exp', 'roomie_v08_exp_board.step', 'refs_roomie_v08_exp_board.json'),
]
LIFT = 3.0           # spacers between the Base's PCB bosses and the mainboard (room for the speaker)
BOSS_TOP = 12.5      # housing y of the Base's PCB boss tops
BOSS_Y = BOSS_TOP + LIFT      # mainboard B side
CENTRE = (168.5, 94.0)
EXP_OFFSET = (10.85, 4.043)   # expansion -> mainboard, board coordinates
EXP_GAP = 21.3 - LIFT         # mainboard F to expansion B: puts the expansion F side on the Lid bosses (y 37)
NEAR = 0.5           # report clearances below this (mm)
SKIP_HOUSING = ('1556BPL',)   # optional mounting plates; the boards take their place
# Display only: the STEP's up direction is +Y. Turn everything +90 deg about X so the model stands
# upright in FreeCAD (Z up: Base at the bottom, Lid on top). Checks run in the STEP frame.
# Shown coordinates: X = board x - 168.5, Y = 94 - board y, Z = height above the Base's outer floor.
VIEW = Placement(Vector(0, 0, 0), FreeCAD.Rotation(Vector(1, 0, 0), 90))
# Housing cutouts, all in board x/y and h (mm above the Base's outer floor). Set CUTOUTS = [] for the uncut housing.
#   name, housing parts, (x0, x1), (y0, y1) through the wall, (h0, h1), corner radius
CUTOUTS = [
    # U4 wheel: open from the rim (h goes past the Base's tongue, top at 16); both parts with spacers
    ('Wheel_notch', ('1556B Bottom', '1556B TOP'), (160.5, 176.5), (130.0, 136.0), (10.0 + LIFT, 15.2 + LIFT), 0),
    # USB-C: sized for the plug's plastic body (max. 12.35 x 6.5 mm), across the joint of both parts
    ('USB_opening', ('1556B Bottom', '1556B TOP'), (162.0, 175.0), (52.0, 57.5), (11.9 + LIFT, 19.4 + LIFT), 1.0),
    # microSD: card is 11 mm wide at x 159.9..170.9, h 10.5..11.5; reaches up into the USB opening (one cutout)
    ('SD_slot', ('1556B Bottom', '1556B TOP'), (159.4, 171.4), (52.0, 57.5), (10.1 + LIFT, 13.3 + LIFT), 0),
]
# Joy-IT Button-xxx-Micro arcade buttons, one in each long side wall (board x). Drawn from the datasheet
# (../../buttons/); there is no manufacturer 3D model. Depths behind the rim's underside were measured by the owner:
# 18 mm to the end of the solid part, 28 mm to the terminal tips. Switch cross-section 20 x 7 mm is assumed.
#   name, side (-1 = west, low board x; +1 = east), board y, h of the centre, turn in deg (+ lifts the south end of the switch)
BUTTONS = [
    ('Button_west_green', -1, 94.0, 24.0, 0.0),
    ('Button_east_red', 1, 94.0, 24.0, 0.0),
]
BUTTON_HOLE = 23.8     # datasheet: 23.5 mm, plus a little play
BUTTON_TILT = 2.0      # the Lid's wall leans inwards by 2 deg; the button follows it
SWITCH_L, SWITCH_W, SWITCH_DEPTH, BUTTON_DEPTH = 20.0, 7.0, 18.0, 28.0   # solid part ends at 18, terminal tips at 28
TERMINALS = (2.8, 0.5, 5.0)     # width, thickness, distance of the two terminals: ASSUMED, they can be bent
XH_MATED = 10.0        # plugged-in JST XH connector, height above the mainboard
# Light pipe for the expansion board's LED (U2): Bivar PLP5-2-250 (Ettinger 063.67.211), pressed into the Lid's
# closed end from outside, centred above the LED's body. Dimensions from the datasheet.
PIPE_XY = (149.62, 114.19)    # board x/y
PIPE_HOLE = 3.96              # datasheet: 0.156 in (+0.025/-0.05 mm)
PIPE_D, PIPE_L = 3.9, 6.4     # light pipe, length from the flange's underside inwards
PIPE_FLANGE_D, PIPE_FLANGE_H = 5.0, 1.3
LID_TOP = 45.0                # h of the Lid's outer face there (flat)
LED_HEIGHT = 0.95             # WS2812B-MINI-X2 datasheet (its 3D model is a bit higher)
# Sound holes for the microphone (expansion MK1, bottom port, through the board to its F side): an ellipse of small
# holes in the Lid's closed end, drilled along h, centred on the port. No hole is straight above the port.
MIC_XY = (168.5, 122.09)      # board x/y of MK1's port
MIC_HOLE = 1.5
MIC_HOLES = [(x, y) for y, xs in ((-2.3, (-2.6, 0, 2.6)), (0, (-3.9, -1.3, 1.3, 3.9)), (2.3, (-2.6, 0, 2.6))) for x in xs]
# Soft closed-cell foam ring between the expansion board and the Lid, shown compressed. Ellipses: (x, y) size in mm
FOAM_IN, FOAM_OUT, FOAM_FREE = (11.5, 8.0), (16.5, 12.0), 6.0
# Speaker Ekulit LSM-34M/F (datasheet in ../../speaker/), in a hole in the Base's floor, facing down. Its flange sits on
# the OUTSIDE of the floor (h 0); the cone side stands 4.4 mm out, so the housing needs legs (owner: 10 mm).
SPK_XY = (168.5, 94.0)
SPK_FLANGE_D, SPK_FLANGE_H, SPK_MAGNET_D, SPK_DEPTH, SPK_FRONT = 34.0, 2.2, 26.0, 13.4, 2.2   # depth: +-0.5
SPK_BASKET_D, SPK_BASKET_H, SPK_TERM_R, SPK_TERM_H = 30.0, 6.8, 16.0, 10.0   # measured off the drawing
SPK_HOLE = 31.0               # plus two small notches for the terminals
SPACER_OD, SPACER_ID = 6.3, 4.2     # Harwin R40-6710394, nylon, 3 mm; the posts take #6 (3.5 mm) self-tapping screws
SPACER_XY = [(153.5, 69.0), (183.5, 69.0), (183.5, 119.0), (153.5, 119.0)]
# Test bodies, checked against the housing only: name, x, y, h
TEST_BODIES = [
    ('USB_plug_body', (162.325, 174.675), (34.95, 54.95), (12.55 + LIFT, 19.05 + LIFT)),   # spec maximum, fully inserted
    ('USB_plug_shell', (164.33, 172.67), (54.95, 61.6), (14.52 + LIFT, 17.08 + LIFT)),
    ('SD_card_locked', (159.9, 170.9), (54.35, 69.35), (10.52 + LIFT, 11.52 + LIFT)),
    ('SD_card_ejected', (159.9, 170.9), (51.25, 66.25), (10.52 + LIFT, 11.52 + LIFT)),
]
NAMES = {'1556B Bottom': 'Base', '1556B TOP': 'Lid'}   # Hammond's names, renamed to how we use them


def m_main():
    # KiCad-STEP (sx, sy, sz) -> housing: X = sx - 168.5, Y = 12.5 + sz, Z = -sy - 94 (proper rotation)
    cx, cy = CENTRE
    return Matrix(1, 0, 0, -cx,
                  0, 0, 1, BOSS_Y,
                  0, -1, 0, -cy,
                  0, 0, 0, 1)


def m_exp():
    t = Matrix(); t.move(Vector(EXP_OFFSET[0], -EXP_OFFSET[1], 1.6 + EXP_GAP))
    return m_main().multiply(t)


def leaves(doc):
    """Part::Features with solids, with their global placement (STEP hierarchy flattened)."""
    out = []
    for o in doc.Objects:
        if o.TypeId == 'Part::Feature' and o.Shape.Solids:
            s = o.Shape.copy(); s.Placement = o.getGlobalPlacement()
            out.append((o.Label, s))
    return out


def load(path):
    d = FreeCAD.newDocument('tmp')
    Import.insert(path, d.Name)
    r = leaves(d)
    FreeCAD.closeDocument(d.Name)
    return r


def assign_refs(parts, refs):
    """Group STEP leaves by footprint: smallest footprint bbox containing the leaf's XY centre."""
    groups, body = {}, None
    for label, s in parts:
        b = s.BoundBox
        if b.ZMin > -0.01 and b.ZMax < 1.61 and b.XLength > 20 and b.YLength > 20:
            body = s; continue
        cx, cy = (b.XMin + b.XMax) / 2, -(b.YMin + b.YMax) / 2   # board coordinates
        side = 'B' if (b.ZMin + b.ZMax) / 2 < 0.8 else 'F'      # B-side models hang below z = 0
        best = None
        for r in [r for r in refs if r['side'] == side] or refs:
            x0, y0, x1, y1 = r['bbox']
            if x0 - 0.3 <= cx <= x1 + 0.3 and y0 - 0.3 <= cy <= y1 + 0.3:
                a = (x1 - x0) * (y1 - y0)
                if best is None or a < best[0]: best = (a, r['ref'])
        if best is None:
            best = (0, min(refs, key=lambda r: (r['x'] - cx) ** 2 + (r['y'] - cy) ** 2)['ref'])
        groups.setdefault(best[1], []).append(s)
    return body, {k: Part.makeCompound(v) for k, v in groups.items()}


def to_board(v, which):
    """Housing point -> (board x, board y, height above the Base's outer floor)."""
    p = (m_main() if which == 'main' else m_exp()).inverse().multVec(v)
    bx, by = p.x, -p.y
    if which == 'exp': bx, by = bx + EXP_OFFSET[0], by + EXP_OFFSET[1]
    return bx, by, v.y


def shown(s):
    s = s.copy(); s.Placement = VIEW.multiply(s.Placement); return s


def box(x, y, h, rad=0):
    """Box given in board x/y and h, in the housing frame; rad rounds the edges along the board's y."""
    cx, cy = CENTRE
    s = Part.makeBox(x[1] - x[0], h[1] - h[0], y[1] - y[0], Vector(x[0] - cx, h[0], y[0] - cy))
    if rad:
        s = s.makeFillet(rad, [e for e in s.Edges if e.BoundBox.ZLength > y[1] - y[0] - 1e-6])
    return s


def button_parts():
    """Button in its own frame: z = 0 at the rim's underside, +z outwards, x = down... up, y = along the wall."""
    O, Z = Vector(0, 0, 0), Vector(0, 0, 1)
    rim = Part.makeCylinder(13.5, 3.5)
    rim = rim.makeFillet(3.0, [e for e in rim.Edges if abs(e.BoundBox.ZMin - 3.5) < 1e-6 and e.BoundBox.ZLength < 1e-6])
    cap = Part.makeCylinder(9.7, 4.5, Vector(0, 0, 3.5))
    body = Part.makeCylinder(11.75, 15, Vector(0, 0, -15))
    feet = Part.makeCylinder(11.75, 2, Vector(0, 0, -17)).common(
        Part.makeBox(24, 4, 2, Vector(-12, 7.75, -17)).fuse(Part.makeBox(24, 4, 2, Vector(-12, -11.75, -17))))
    # the snap-in clips are left out on purpose (owner): the drawing doesn't show them as they really are
    plastic = rim.fuse([cap, body, feet])
    switch = Part.makeBox(SWITCH_W, SWITCH_L, SWITCH_DEPTH - 15, Vector(-SWITCH_W / 2, -SWITCH_L / 2, -SWITCH_DEPTH))
    tw, tt, td = TERMINALS
    switch = switch.fuse([Part.makeBox(tt, tw, BUTTON_DEPTH - SWITCH_DEPTH, Vector(-tt / 2, s * td / 2 - tw / 2, -BUTTON_DEPTH)) for s in (1, -1)])
    return plastic, switch


def lid_outer(h):
    return 39.93 - (h - 17.0) * math.tan(math.radians(BUTTON_TILT))    # outer face of the Lid's side walls, from the centre


def place_button(s, side, y, h, turn):
    s = s.copy()
    s.rotate(Vector(0, 0, 0), Vector(0, 0, 1), turn)
    # own frame -> housing: z -> outwards, x -> up (h) or down, y -> along the wall
    m = Matrix(0, 0, side, 0,  1, 0, 0, 0,  0, side, 0, 0,  0, 0, 0, 1)
    s.transformShape(m, True)
    s.rotate(Vector(0, 0, 0), Vector(0, 0, 1), side * BUTTON_TILT)
    s.translate(Vector(side * lid_outer(h), h, y - CENTRE[1]))
    return s


def v_cyl(d, h0, h1):
    return Part.makeCylinder(d / 2, h1 - h0, Vector(PIPE_XY[0] - CENTRE[0], h0, PIPE_XY[1] - CENTRE[1]), Vector(0, 1, 0))


def light_pipe():
    fl = v_cyl(PIPE_FLANGE_D, LID_TOP, LID_TOP + PIPE_FLANGE_H)
    top = [e for e in fl.Edges if e.BoundBox.YMin > LID_TOP + PIPE_FLANGE_H - 1e-6]
    return v_cyl(PIPE_D, LID_TOP - PIPE_L, LID_TOP).fuse(fl.makeFillet(0.6, top)).removeSplitter()


def ellipse(size, h0, h1):
    e = Part.Ellipse(Vector(0, 0, 0), size[0] / 2, size[1] / 2).toShape()
    s = Part.Face(Part.Wire([e])).extrude(Vector(0, 0, h1 - h0))
    s.transformShape(Matrix(1, 0, 0, 0,  0, 0, 1, 0,  0, -1, 0, 0,  0, 0, 0, 1), True)    # z -> h
    s.translate(Vector(MIC_XY[0] - CENTRE[0], h0, MIC_XY[1] - CENTRE[1]))
    return s


def mic_drills():
    return [Part.makeCylinder(MIC_HOLE / 2, 10, Vector(MIC_XY[0] + x - CENTRE[0], 37.5, MIC_XY[1] + y - CENTRE[1]), Vector(0, 1, 0))
            for x, y in MIC_HOLES]


def gap(a, b):
    # distToShape sometimes returns 0 for shapes that are far apart; the bounding boxes give a lower limit
    p, q = a.BoundBox, b.BoundBox
    low = math.sqrt(sum(max(0.0, u, v) ** 2 for u, v in ((p.XMin - q.XMax, q.XMin - p.XMax), (p.YMin - q.YMax, q.YMin - p.YMax), (p.ZMin - q.ZMax, q.ZMin - p.ZMax))))
    d = a.distToShape(b)[0]
    if d < low - 1e-3:
        d = min([x.distToShape(y)[0] for x in a.Solids for y in b.Solids] or [low])
    return max(d, low)


def v_at(xy, d, h0, h1, d2=None):
    p = Vector(xy[0] - CENTRE[0], h0, xy[1] - CENTRE[1])
    if d2 is None: return Part.makeCylinder(d / 2, h1 - h0, p, Vector(0, 1, 0))
    return Part.makeCone(d / 2, d2 / 2, h1 - h0, p, Vector(0, 1, 0))


def spk_terminals(width, r, h0, h1):
    # two solder lugs opposite each other, 30 deg off the long axis as in the drawing
    out = []
    for a in (30, 210):
        q = Part.makeBox(r - 12.5, h1 - h0, width, Vector(12.5, h0, -width / 2))
        q.rotate(Vector(0, 0, 0), Vector(0, 1, 0), a + 90)
        q.translate(Vector(SPK_XY[0] - CENTRE[0], 0, SPK_XY[1] - CENTRE[1]))
        out.append(q)
    return out


def speaker():
    s = v_at(SPK_XY, SPK_FLANGE_D, -SPK_FLANGE_H, 0)
    return s.fuse([v_at(SPK_XY, SPK_MAGNET_D, 0, SPK_DEPTH - SPK_FLANGE_H), v_at(SPK_XY, SPK_BASKET_D, 0, SPK_BASKET_H),
                   v_at(SPK_XY, 28, -SPK_FLANGE_H - SPK_FRONT, -SPK_FLANGE_H, 30)] + spk_terminals(4.0, SPK_TERM_R, 0, SPK_TERM_H))


def cut_housing(label, s):
    if label == '1556B Bottom':
        n = s.cut(v_at(SPK_XY, SPK_HOLE, -1, 5).fuse(spk_terminals(6.0, SPK_TERM_R + 0.4, -1, 5)))
        print('speaker hole in Base: %.1f mm3 removed, %d solid(s)' % (s.Volume - n.Volume, len(n.Solids)))
        assert n.isValid() and len(n.Solids) == 1
        s = n
    if label == '1556B TOP':
        for c in mic_drills():
            n = s.cut(c)
            assert n.isValid() and len(n.Solids) == 1 and n.Volume < s.Volume - 1, 'bad mic hole'
            s = n
    if label == '1556B TOP':
        n = s.cut(v_cyl(PIPE_HOLE, LID_TOP - 5, LID_TOP + 1))
        print('hole for light pipe in Lid: %.1f mm3 removed' % (s.Volume - n.Volume))
        assert n.isValid() and len(n.Solids) == 1
        s = n
    if label in NAMES:
        for name, side, y, h, turn in BUTTONS:
            hole = place_button(Part.makeCylinder(BUTTON_HOLE / 2, 14, Vector(0, 0, -8)), side, y, h, 0)
            n = s.cut(hole)
            print('hole for %s in %s: %.1f mm3 removed' % (name, NAMES[label], s.Volume - n.Volume))
            assert n.isValid() and len(n.Solids) == 1, 'hole for %s leaves loose pieces or a bad solid' % name
            s = n
    for name, parts, x, y, h, rad in CUTOUTS:
        if label not in parts: continue
        n = s.cut(box(x, y, h, rad))
        print('cutout %s in %s: %.1f mm3 removed' % (name, NAMES[label], s.Volume - n.Volume))
        assert n.isValid() and len(n.Solids) == 1, 'cutout %s leaves loose pieces or a bad solid' % name
        s = n
    return s


def run():
    t0 = time.time()
    doc = FreeCAD.newDocument('roomie_fit')
    housing = [(l, cut_housing(l, s)) for l, s in load(HOUSING) if not l.startswith(SKIP_HOUSING)]
    hgrp = doc.addObject('App::DocumentObjectGroup', 'Housing')
    hobjs = []
    for l, s in housing:
        name = NAMES.get(l, l.replace(' ', '_')[:30])
        o = doc.addObject('Part::Feature', name); o.Shape = shown(s); hgrp.addObject(o)
        hobjs.append((l, s, o))
    report, collisions, near, unmatched = [], [], [], []
    tests, tgrp = [], doc.addObject('App::DocumentObjectGroup', 'Test_bodies')
    for name, x, y, h in TEST_BODIES:
        s = box(x, y, h)
        o = doc.addObject('Part::Feature', name); o.Shape = shown(s); tgrp.addObject(o)
        for hl, hs, ho in hobjs:
            v = s.common(hs).Volume
            tests.append((name, hl, v, 0.0 if v > 1e-4 else s.distToShape(hs)[0]))
    boardparts = []
    for which, step, refsf in BOARDS:
        refs = json.load(open(os.path.join(HERE, refsf)))
        body, groups = assign_refs(load(os.path.join(HERE, step)), refs)
        unmatched += ['%s %s' % (which, r['ref']) for r in refs if r['models'] and r['ref'] not in groups]
        M = Placement(m_main() if which == 'main' else m_exp())
        g = doc.addObject('App::DocumentObjectGroup', 'Board_' + which)
        items = [('PCB', body)] + sorted(groups.items())
        for ref, s in items:
            if s is None: continue
            s = s.copy(); s.Placement = M.multiply(s.Placement)
            boardparts.append(('%s %s' % (which, ref), s))
            o = doc.addObject('Part::Feature', '%s_%s' % (which, ref)); o.Shape = shown(s); g.addObject(o)
            b = s.BoundBox
            for hl, hs, ho in hobjs:
                if not b.intersect(hs.BoundBox): continue
                c = s.common(hs)
                if c.Volume > 1e-4:
                    cb = c.BoundBox
                    p0 = to_board(Vector(cb.XMin, cb.YMin, cb.ZMin), which)
                    p1 = to_board(Vector(cb.XMax, cb.YMax, cb.ZMax), which)
                    collisions.append((which, ref, hl, c.Volume, p0, p1))
                    co = doc.addObject('Part::Feature', 'HIT_%s_%s' % (which, ref)); co.Shape = shown(c)
                    if FreeCAD.GuiUp: co.ViewObject.ShapeColor = (1.0, 0.0, 0.0)
                else:
                    d, pts, _ = s.distToShape(hs); d = gap(s, hs)
                    if d < NEAR: near.append((which, ref, hl, d, to_board(pts[0][1], which)))
    # JST XH cable plugs: the header's outline, XH_MATED high
    for ref in ('J4', 'J5', 'J7'):
        hb = dict(boardparts)['main ' + ref].BoundBox
        s = Part.makeBox(hb.XLength, XH_MATED, hb.ZLength, Vector(hb.XMin, BOSS_Y + 1.6, hb.ZMin))
        o = doc.addObject('Part::Feature', 'Plug_' + ref); o.Shape = shown(s); tgrp.addObject(o)
        boardparts.append(('plug on ' + ref, s))
    # foam: fill the space between the expansion board and the uncut Lid
    floor = BOSS_Y + 1.6 + EXP_GAP + 1.6
    rawlid = [s for l, s in load(HOUSING) if l == '1556B TOP'][0]
    foam = ellipse(FOAM_OUT, floor, 48).cut(ellipse(FOAM_IN, floor - 1, 49)).cut(rawlid)
    foam = min(foam.Solids, key=lambda q: q.BoundBox.YMin)
    o = doc.addObject('Part::Feature', 'Mic_foam'); o.Shape = shown(foam)
    if FreeCAD.GuiUp: o.ViewObject.ShapeColor = (0.25, 0.25, 0.28)
    th = []
    for size in (FOAM_IN, FOAM_OUT):
        for k in range(24):
            a = k * math.pi / 12
            x, z = MIC_XY[0] - CENTRE[0] + size[0] / 2 * math.cos(a), MIC_XY[1] - CENTRE[1] + size[1] / 2 * math.sin(a)
            th.append(Part.makeLine(Vector(x, floor, z), Vector(x, 48, z)).common(rawlid).BoundBox.YMin - floor)
    a, b = FOAM_IN[0] / 2, FOAM_IN[1] / 2
    inside = min(1 - math.hypot((x + MIC_HOLE / 2 * math.cos(q / 10)) / a, (y + MIC_HOLE / 2 * math.sin(q / 10)) / b)
                 for x, y in MIC_HOLES for q in range(63))
    others = [(other, foam.common(g).Volume) for other, g in boardparts]
    micline = '%d x %.1f mm; foam %.1f..%.1f mm high when built (%.1f mm free); holes %s the foam opening; foam touches parts: %s' % (
        len(MIC_HOLES), MIC_HOLE, min(th), max(th), FOAM_FREE, 'inside' if inside > 0 else 'NOT INSIDE',
        ', '.join('%s (%.2f mm3)' % q for q in others if q[1] > 1e-3) or 'none')
    spk, spkrep = speaker(), []
    o = doc.addObject('Part::Feature', 'Speaker_LSM_34MF'); o.Shape = shown(spk)
    if FreeCAD.GuiUp: o.ViewObject.ShapeColor = (0.2, 0.2, 0.22)
    spacers = [v_at(q, SPACER_OD, BOSS_TOP, BOSS_Y).cut(v_at(q, SPACER_ID, BOSS_TOP - 1, BOSS_Y + 1)) for q in SPACER_XY]
    sgrp = doc.addObject('App::DocumentObjectGroup', 'Spacers')
    for k, q in enumerate(spacers):
        o = doc.addObject('Part::Feature', 'Spacer_MH%d' % (k + 1)); o.Shape = shown(q); sgrp.addObject(o)
        if FreeCAD.GuiUp: o.ViewObject.ShapeColor = (0.95, 0.95, 0.85)
    for name, s in [('speaker', spk)] + [('spacer MH%d' % (k + 1), q) for k, q in enumerate(spacers)]:
        w = []
        for other, g in boardparts + [(NAMES[hl], hs) for hl, hs, ho in hobjs if hl in NAMES]:
            d = gap(s, g)
            w.append((d, other, s.common(g).Volume if d < 1e-6 else 0.0))
        w.sort(key=lambda q: (q[0], -q[2]))
        hit = ['%s (%.2f mm3)' % (o2, v) for d, o2, v in w if v > 1e-3]
        spkrep.append('  %-11s %s; closest: %s' % (name, 'HITS ' + ', '.join(hit) if hit else 'clear', ', '.join('%s %.2f mm' % (o2, d) for d, o2, v in w[:5])))
    pipe = light_pipe()
    o = doc.addObject('Part::Feature', 'Light_pipe'); o.Shape = shown(pipe)
    if FreeCAD.GuiUp: o.ViewObject.ShapeColor = (0.6, 0.85, 1.0); o.ViewObject.Transparency = 40
    pd = []
    for other, g in boardparts + [(NAMES[hl], hs) for hl, hs, ho in hobjs if hl in NAMES]:
        d = gap(pipe, g)
        pd.append((d, other, pipe.common(g).Volume if d < 1e-6 else 0.0))
    pd.sort()
    ledgap = (LID_TOP - PIPE_L) - (BOSS_Y + 1.6 + EXP_GAP + 1.6 + LED_HEIGHT)
    btn = []
    bgrp = doc.addObject('App::DocumentObjectGroup', 'Buttons')
    for name, side, y, h, turn in BUTTONS:
        for part, s in zip(('plastic', 'switch'), button_parts()):
            s = place_button(s, side, y, h, turn)
            o = doc.addObject('Part::Feature', '%s_%s' % (name, part)); o.Shape = shown(s); bgrp.addObject(o)
            if FreeCAD.GuiUp: o.ViewObject.ShapeColor = (0.3, 0.3, 0.3) if part == 'switch' else (0.1, 0.6, 0.2) if 'green' in name else (0.8, 0.1, 0.1)
            near_b = []
            for other, g in boardparts + [(NAMES[hl], hs) for hl, hs, ho in hobjs if hl in NAMES]:
                if other in NAMES.values() and part == 'plastic': continue    # sits in its hole; volume checked below
                d = gap(s, g)
                near_b.append((d, other, s.common(g).Volume if d < 1e-6 else 0.0))
            near_b.sort(key=lambda q: (q[0], -q[2]))
            hits = ['%s (%.1f mm3)' % (o2, v) for d, o2, v in near_b if v > 1e-3]
            if part == 'plastic':
                hits += ['%s (%.2f mm3)' % (NAMES[hl], v) for hl, hs, ho in hobjs if hl in NAMES for v in [s.common(hs).Volume] if v > 1e-3]
            btn.append('  %-17s %-8s %s; closest: %s' % (name, part, 'HITS ' + ', '.join(hits) if hits else 'clear',
                       ', '.join('%s %.2f mm' % (o2, d) for d, o2, v in near_b if v <= 1e-3)[:90]))
    report.append('roomie fit check, EXP_GAP = %.1f mm, %s' % (EXP_GAP, time.strftime('%Y-%m-%d %H:%M')))
    report.append('\nCOLLISIONS (overlap volume; overlap box in board coords x/y, h = mm above the Base outer floor):')
    for which, ref, hl, v, p0, p1 in sorted(collisions, key=lambda c: -c[3]):
        xs = sorted((p0[0], p1[0])); ys = sorted((p0[1], p1[1])); ds = sorted((p0[2], p1[2]))
        report.append('  %-4s %-6s vs %-16s %8.3f mm3   x %.2f..%.2f  y %.2f..%.2f  h %.2f..%.2f'
                      % (which, ref, NAMES.get(hl, hl)[:16], v, xs[0], xs[1], ys[0], ys[1], ds[0], ds[1]))
    if not collisions: report.append('  none')
    report.append('\nNEAR MISSES (clearance < %.1f mm; closest housing point in board coords x/y, h above the Base floor):' % NEAR)
    for which, ref, hl, d, p in sorted(near, key=lambda n: n[3]):
        report.append('  %-4s %-6s vs %-16s %.3f mm   at x %.2f  y %.2f  h %.2f' % (which, ref, NAMES.get(hl, hl)[:16], d, p[0], p[1], p[2]))
    if not near: report.append('  none')
    report.append('\nCUTOUTS (board x/y, h): ' + ('' if CUTOUTS else 'none'))
    for name, parts, x, y, h, rad in CUTOUTS:
        report.append('  %-12s in %-8s x %.1f..%.1f (%.1f wide)  h %.1f..%.1f' % (name, '+'.join(NAMES[q] for q in parts), x[0], x[1], x[1] - x[0], h[0], h[1]))
    for name, side, y, h, turn in BUTTONS:
        report.append('  %-17s in Base+Lid round, %.1f mm, centre at board y %.1f  h %.1f, turned %.0f deg' % (name, BUTTON_HOLE, y, h, turn))
    report.append('  Light pipe   in Lid      round, %.2f mm, centre at board x %.2f  y %.2f' % ((PIPE_HOLE,) + PIPE_XY))
    report.append('\nLIGHT PIPE (Bivar PLP5-2-250): %s; gap to the LED %.2f mm by datasheet; closest: %s' % (
        'HITS ' + ', '.join('%s (%.2f mm3)' % (o2, v) for d, o2, v in pd if v > 1e-3) if any(v > 1e-3 for d, o2, v in pd) else 'clear',
        ledgap, ', '.join('%s %.2f mm' % (o2, d) for d, o2, v in pd[:4])))
    report.append('\nSPEAKER LSM-34M/F (centre board x %.1f  y %.1f, hole %.1f mm) and SPACERS (%.1f mm high, %.1f mm outside):' % (SPK_XY + (SPK_HOLE, LIFT, SPACER_OD)))
    report += spkrep
    report.append('\nMIC HOLES (centre board x %.2f  y %.2f): %s' % (MIC_XY + (micline,)))
    report.append('\nBUTTONS (solid part %.0f mm deep, terminal tips %.0f mm; switch cross-section and terminals assumed):' % (SWITCH_DEPTH, BUTTON_DEPTH))
    report += btn
    report.append('\nTEST BODIES vs housing:')
    for name, hl, v, d in tests:
        if hl in NAMES: report.append('  %-16s vs %-5s %s' % (name, NAMES[hl], 'HITS, %.2f mm3' % v if v > 1e-4 else 'clear, %.2f mm' % d))
    report.append('\nFootprints with a 3D model but no matched STEP geometry (check the model path): '
                  + (', '.join(unmatched) or 'none'))
    report.append('\n(%.0f s)' % (time.time() - t0))
    txt = '\n'.join(report); print(txt)
    open(os.path.join(HERE, 'fit_report.txt'), 'w').write(txt + '\n')
    if FreeCAD.GuiUp:
        for l, s, o in hobjs:
            o.ViewObject.Transparency = 70
            if l == '1556B TOP': o.ViewObject.Visibility = False   # deep part (Lid) hidden
    doc.recompute()
    plastic, switch = button_parts()
    Part.makeCompound([plastic, switch]).exportStep(os.path.join(HERE, 'joyit_button_micro_envelope.step'))
    speaker().exportStep(os.path.join(HERE, 'ekulit_lsm_34mf_simplified.step'))
    # data for make_template.py: outline of the deep part and the hole positions
    lid = [s for l, s in load(HOUSING) if l == '1556B TOP'][0]
    w = max(lid.slice(Vector(0, 1, 0), 17.0), key=lambda q: q.BoundBox.DiagonalLength)
    pts = Part.Wire(Part.__sortEdges__(w.Edges)).discretize(400)
    json.dump(dict(outline=[[p.x, p.z] for p in pts], pipe=PIPE_XY, pipe_d=PIPE_HOLE, mic=MIC_XY, holes=MIC_HOLES, d=MIC_HOLE,
                   fin=FOAM_IN, fout=FOAM_OUT, c=CENTRE), open(os.path.join(HERE, 'template_data.json'), 'w'))
    doc.saveAs(os.path.join(HERE, 'roomie_fit.FCStd'))
    return doc


run()
