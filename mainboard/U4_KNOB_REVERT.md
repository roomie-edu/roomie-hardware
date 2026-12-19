# U4 (volume thumbwheel): position before the 2026-12-15 shift

**Update 2026-12-19: historical.** U4 is now the through-hole RK10J11E0034 at (168.5, 127.4), the knob tab is gone
and the south edge is at y 131.0.
Everything below is about the old SMD pot RK10J11R0A0H; going back to it also means restoring the old symbol, the VBUSF
trunk and C13 (backups `*.before-rk10j11e`, or commit `96ee20e`).

**Update 2026-12-16 (knob tab):** U4 moved again, to (168.5, 125.7), back on the full footprint
`RES-SMD_RK10J11R0A0H`, and the south edge got a 15.4 × 3.1 mm tab (x 160.8–176.2, to y 133.6). The GND
via (168.5, 124.0) from the table below is gone, and the pad 2/3 tracks now end at y 119.1. To undo only the tab, restore
`~/.cache/claude-kicad-review/backup/roomie_v08.kicad_{pcb,sch}.before-nose` or the commit before it. The values below
are for undoing both shifts.

Keep this until JLCPCB has confirmed that the shifted pot can be assembled. If they refuse
(e.g. because the knob and the rear frame peg overhang the board edge), restore the values below.

Fastest exact revert of the whole board: the last commit before the change, `4a26c88`
(`git show 4a26c88:mainboard/roomie_v08.kicad_pcb`). Later board edits would be lost then, so
compare first, or apply the values below by hand.

## What was changed (2026-12-15)

| Item | Before | After |
|---|---|---|
| U4 position (B.Cu, rot 0) | (168.500, 122.081) | (168.500, 124.631), i.e. 2.55 mm south |
| U4 footprint | `project-roomie-main:RES-SMD_RK10J11R0A0H` (2 frame pegs, pad 7 at y 120.281 and 128.681) | `project-roomie-main:RES-SMD_RK10J11R0A0H_NoRearPeg` (front peg only, now at y 122.831) |
| Schematic U4 Footprint field | `project-roomie-main:RES-SMD_RK10J11R0A0H` | `..._NoRearPeg` |
| Knob edge (fab outline) | y 131.52 (1.52 mm past the edge) | y 134.07 |
| Board bottom edge (Edge.Cuts) | y 130.0 (board 42 x 72 mm) | y 130.5 (42 x 72.5 mm); side lines extended |
| GND zones (F.Cu and B.Cu) bottom outline | y 130.5 | y 131.0 |
| Title block comment 1 (sch + pcb) | `42 x 72 mm` | `42 x 72.5 mm` |
| C16 reference label (B.Silk) | collided with U4's knob outline after the move | re-placed by `silk_near.py` |

U4 pads before the shift (all B.Cu; add 2.55 to y for the new positions):
pad 1 GND (164.5, 115.481), 2 Net-(R6-Pad1) (166.5, 115.481), 3 +3V3 (172.5, 115.481),
4/5 dummy (168.5 / 170.5, 115.481), 6 GND (162.4 / 174.6, 126.981), 7 GND THT (168.5, 120.281) and (168.5, 128.681).

Tracks: the B.Cu ends on pad 2 (x 166.5, from y 113.46) and pad 3 (x 172.5, from y 113.52) were
lengthened to y 118.031; before, they ended at y 115.481.

### Vias
| Before | After | Why |
|---|---|---|
| GND (166.575, 117.500) + F.Cu stub from J6 pin 3 | removed | U4 pad 2 now sits there |
| GND (167.625, 117.425) + F.Cu stub from J6 pin 1 | removed | U4 pad 4 now sits there |
| (new) | GND (163.400, 117.450) + F.Cu track y 117.45 from x 167.595 (J6 pin 1, also picks up pin 3) | replaces the two J6 vias, west of U4's pad row |
| GND stitching (169.900, 117.200) | (169.900, 116.800) | U4 pad 5 now sits there |
| GND stitching (168.500, 123.600) | (168.500, 124.000) | U4 front peg now sits there |

## Why (housing measurements, Hammond 1556B STEP model)
Mainboard coordinates; the board sits on the box's PCB bosses (22.0 mm below the rim), B side towards the floor.
- Wall inner face at board height: y 130.73 (B side) to 130.79 (F side); 2° draft. Outer face there: y 133.2.
- The knob (1.0 mm thick, 23.5-24.5 mm below the rim) sits where the box's bottom edge rounds over:
  outer face y 133.14 / 132.95 / 132.56 at 23.5 / 24.0 / 24.5 mm. The wall needs a slot for the knob in any case.
- With the knob edge at 134.07 it protrudes 0.93 / 1.12 / 1.51 mm past the outside at those three depths.
- Limit: U4 pad 6 (side GND tabs) at 0.27 mm from the new edge (min 0.25). Edge at 130.5, 0.23 mm short of the
  wall, to allow for the ±0.2 mm outline tolerance.
- Rear frame peg after the shift: tip about y 131.2-131.4, frame bend to about 132.1. That's inside the wall,
  so the knob slot must also clear the peg (from about 21.3 mm below the rim).
