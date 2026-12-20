#!/bin/sh
# Recreate all pictures in docs/images and the schematic PDFs in docs. Run housing/build.sh first (the housing pictures use its roomie_fit.FCStd).
# Needs KiCad (default: Flatpak), FreeCAD, and Python with numpy and Pillow. Variables as in housing/build.sh.
set -e
REPO=$(cd "$(dirname "$0")/.." && pwd)
OUT="$REPO/docs/images"; TMP="$REPO/docs/build"
export ROOMIE_FIT_DIR="${ROOMIE_FIT_DIR:-$REPO/housing/build}" ROOMIE_TMP="$TMP"
: "${KICAD_CLI:=flatpak run --command=kicad-cli org.kicad.KiCad}"
: "${KICAD_PYTHON:=flatpak run --command=python3 org.kicad.KiCad}"
: "${FREECADCMD:=freecadcmd}"
mkdir -p "$OUT" "$TMP"
for spec in mainboard:mainboard/roomie_v08:1600:2600 expansion:expansion-board/roomie_v08_exp_board:2600:1500; do
    name=${spec%%:*}; rest=${spec#*:}; b=${rest%%:*}; rest=${rest#*:}; w=${rest%%:*}; h=${rest#*:}
    pcb="$REPO/$b.kicad_pcb"
    $KICAD_CLI sch export svg -o "$TMP/sch_$name" "$REPO/$b.kicad_sch" >/dev/null
    cp "$TMP/sch_$name/$(basename $b).svg" "$OUT/schematic-$name.svg"
    $KICAD_CLI sch export pdf -o "$REPO/docs/schematic-$name.pdf" "$REPO/$b.kicad_sch" >/dev/null
    for s in F B; do
        [ $s = F ] && side=top mir= || { side=bottom; mir=--mirror; }
        $KICAD_CLI pcb export svg --mode-single --fit-page-to-board --exclude-drawing-sheet $mir \
            -l $s.Cu,$s.Mask,$s.Silkscreen,Edge.Cuts -o "$OUT/layout-$name-$side.svg" "$pcb" >/dev/null
        $KICAD_CLI pcb render --side $side --quality high --background transparent -w $w -h $h -o "$TMP/$name-$side.png" "$pcb" >/dev/null
    done
    # bare boards: textures for the housing pictures
    $KICAD_PYTHON "$REPO/docs/tools/bare_board.py" "$pcb" "$TMP/bare_$name.kicad_pcb" 2>/dev/null
    for side in top bottom; do
        $KICAD_CLI pcb render --side $side --quality basic --background transparent -w $w -h $h -o "$TMP/tex_$name-$side.png" "$TMP/bare_$name.kicad_pcb" >/dev/null
    done
done
$FREECADCMD -c "exec(open('$REPO/docs/tools/export_mesh.py').read())" >/dev/null
python3 "$REPO/docs/tools/render.py" "$TMP" "$OUT"
