# Housing

The boards go into a **Hammond 1556B** housing with cutouts. `roomie_fit.py` builds a 3D model of everything in FreeCAD,
cuts the openings and checks whether anything collides. The current result is in [`fit_report.txt`](fit_report.txt).

## Screws

The mainboard (on 3 mm spacers) needs self-tapping #6 × 1/2" (3.5 × 13 mm) screws, the expansion board #6 × 1/4".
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
