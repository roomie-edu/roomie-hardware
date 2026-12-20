# Housing

The boards go into a **Hammond 1556B** housing with cutouts. `roomie_fit.py` builds a 3D model of everything in FreeCAD,
cuts the openings and checks whether anything collides. The current result is in [`fit_report.txt`](fit_report.txt).

## Parts for one device

| Part | Number | Quantity |
|---|---|---|
| Housing, Hammond 1556B (including cover screws) | 1556BBK | 1 |
| Legs, 10 mm high | – | 4 |
| Speaker, Ekulit LSM-34M/F | 115050 | 1 |
| Arcade button, Joy-IT Button-xxx-Micro, green and red | – | 1 each |
| Light pipe, Bivar PLP5-2-250 | Ettinger 063.67.211 | 1 |
| Ribbon cable, Würth, 12 pins, 0.5 mm, 50 mm, contacts on the same side | 687612050002 | 1 |
| Spacer, Harwin, nylon, 3 mm high | R40-6710394 | 4 |
| Mainboard screws, self-tapping #6 × 1/2" (3.5 × 13 mm) | e.g. Hammond SC527-50 | 4 |
| Expansion board screws, self-tapping #6 × 1/4" | Hammond SC526-50 | 2 |
| Soft closed-cell foam, 6 mm, for the ring around the microphone | – | 1 piece |

**Don't use the long screws for the expansion board:** its screw holes are only 5.5 mm deep.

## Drilling template

[`drill_and_foam_template.pdf`](drill_and_foam_template.pdf) shows the holes for the light pipe and the microphone, and the foam
ring, at 1:1. Print it at 100 % and check the printed ruler first. The positions come from the 3D model and haven't been tested on a
real housing yet.

## Build the 3D model

Hammond's housing model isn't included here, because it's Hammond's own file. The complete FreeCAD model contains it, so it
isn't included either. To build it yourself (Linux, with KiCad 10, FreeCAD and Python with pycairo):

1. Download the 3D model of the **1556BBK** from [hammfg.com](https://www.hammfg.com) and save it as `housing/build/1556BBK.stp`.
2. Run `housing/build.sh`. If your programs are installed elsewhere, set the variables listed at the top of the script.
3. Open `housing/build/roomie_fit.FCStd` in FreeCAD.

`parts/` contains simplified models of the speaker and the buttons, drawn from their datasheets. They aren't the
manufacturers' models.

To update the pictures in the main README afterwards, run `docs/make_images.sh`.
