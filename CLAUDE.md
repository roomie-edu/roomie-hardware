# Roomie PCB (v0.8)

KiCad 10 hardware for the "roomie" home-automation device: an ESP32-S3 mainboard plus a small
expansion board (microphone + addressable LED), joined by a 12-pin 0.5 mm FPC cable.

## Layout

This folder (`roomie-hardware/`) is the git repo and the **only place to edit**.
Remote: GitHub `roomie-edu/roomie-hardware` (organization; moved from `DominikMWeber/` on 2026-12-13), branch `main` (may become public).

Git rules (owner's wishes):
- Commit and push only when asked. Commits go out **under the owner's name only**: author and committer
  are the owner, and there's **no** `Co-Authored-By: Claude` trailer.
- Never commit datasheets (PDFs) or other third-party documents. Datasheet fields should hold plain LCSC
  links (`https://www.lcsc.com/product-detail/<C-number>.html`), never signed JLCPCB/Aliyun download
  URLs (`...aliyuncs.com/...x-oss-security-token...`). EasyEDA imports bring those in, so clean them before
  committing. Note: the first commit (`ca95e49`) still contains 80 such URLs, with expired tokens;
  `00a9ada` replaced them.

| Path | What it is |
|---|---|
| `mainboard/roomie_v08.kicad_{pro,sch,pcb}` | Mainboard project. `NOTES.txt` = original to-do notes (German). `U4_KNOB_REVERT.md` = U4 position before the 2026-12-15 shift. |
| `expansion-board/roomie_v08_exp_board.kicad_{pro,sch,pcb}` | Expansion board project. |
| `expansion-board/jlcpcb/` | JLCPCB order outputs (Gerber zip, BOM, CPL, ordering notes). |
| `housing/` | Fit script `roomie_fit.py`, `build.sh`, drilling template, fit report, simplified speaker/button models. No parts list: that goes on the website (owner). |
| `docs/` | Schematic PDFs (`schematic-*.pdf`, linked in the README), front-page pictures (`images/`) and `make_images.sh`, which recreates both. **Run both scripts after a board or housing change.** |
| `*/libs/` | Project-local symbol/footprint libs, loaded via `${KIPRJMOD}/libs/...` (`project-roomie-main` / `project-roomie`). |

Outside the repo (in `../`, not committed):
- `../_old/`: old project copies (IW, PG, PG-new, PG-fix as it was, v0_8). Reference only.
- `../../housing/fit/`: work folder of the FreeCAD fit check (big files, the finished `roomie_fit.FCStd`). Since 2026-12-20 the
  scripts live in the repo (`housing/`); `roomie_fit.py` and `make_template.py` there are symlinks to them.
  Rebuild: `ROOMIE_FIT_DIR=<that folder> FREECADCMD="$HOME/Desktop/FreeCAD.AppImage freecadcmd" housing/build.sh`, same
  variables for `docs/make_images.sh`.
- Never commit Hammond's `1556BBK.*` or the full `roomie_fit.FCStd` (contains it): third-party geometry.
- `../all_datasheets/`: datasheets. **Never commit datasheets** (the repo may be public; `.gitignore` blocks `*.pdf` except our own schematics and drilling template).
- `../libs/`: raw EasyEDA/vendor part downloads (.elibz etc.) the project libs were imported from. Not referenced by the projects.

3D models for the EasyEDA-imported parts live in each board's `EASYEDA_MODELS/` (committed;
`.gitignore` re-allows `*.step` only there). Fetched 2026-12-13 with
`uvx easyeda2kicad --3d --lcsc_id=<C-number> --output <dir>/m` (v1.0.1), STEP files only.
Mainboard: C88360 (J6 FH12), C269272 (U7/U8 keys), C42372553 (J3), C1121874 (J8 microSD), C470643 (U4 pot),
C7542972 (F1 PTC fuse; KiCad's stock library has no 1812 fuse model).
Expansion: C88360 (J6), C4154873 (U2 WS2812B), C7484 (U1 SOT-23-5). Alignment checked in 3D renders.
These are EasyEDA/LCSC models with no explicit redistribution licence.

Decision (2026-12): PG is the base going forward. Its J6 pinout matches the expansion board; IW's
J6 has the mic I2S pins in a different order and does **not** match the expansion board.
Layout for both boards: Patrick Gerling. The title blocks say "Patrick Gerling (layout) / Dominik Weber".

**Title blocks** (bottom right, all four sheets, schematic and PCB): title, date 2026-12-13, Rev **A**
(nothing fabricated yet; bump the rev after an ordered version changes), company as above. No comment lines: the owner wants no detail information there (removed 2026-12-20).

## Board facts

**Mainboard:** 42 × 74 mm (y 57.0–131.0; both short edges were moved out on 2026-12-19, the knob tab of 2026-12-16 is gone), 2 layers, reference origin (147.5, 58.0), which is 1 mm below the top edge. ESP32-S3-WROOM-1 (U1) on B.Cu,
antenna along the right edge (keepout x ≥ 183.1, y 71–119). Mounting holes 3.7 mm at relative
(6, 11) MH1, (36, 11) MH2, (36, 61) MH3, (6, 61) MH4 mm, numbered clockwise from top left (USB-C at the
top, seen from F). They are board-only footprints, not in the schematic; renamed 2026-12-13, the old names were
MH3/MH2/MH4/MH4 (one duplicate). Their labels sit diagonally next to each hole. J6 = FH12-12S FPC on F.Cu at (164.85, 114.527), rot 180.

**Expansion board:** 42 × 22 mm (same width as the mainboard), board origin (136.65, 103.96).
Mic MK1 (ICS-43434, bottom port, hole through PCB) on B.Cu, J6 FPC on B.Cu at (154.0, 110.484).
Mounting holes MH3 (142.65, 114.957) and MH4 (172.65, 114.957), i.e. relative (6, 11) and (36, 11).

**Stack:** the expansion board sits 18.3 mm (21.3 mm before the 3 mm spacers of 2026-12-19) above the mainboard's *bottom* hole pair (the end
away from USB-C), not rotated, component side (B) facing down. That gap comes from the housing: the mainboard
sits on the shallow part's PCB bosses, the expansion board's F side on the deep part's bosses (see Open points). The two J6 connectors are then
directly above each other (within 0.01 mm) and face the same way. Mainboard pin N lands on
expansion pin 13−N, which matches both schematics (checked for every signal). Use a U-loop
FFC with contacts on the **same side** at both ends ("type A"), **50 mm long: Würth 687612050002** (checked 2026-12-20 for
the 18.3 mm gap; 12 pins, 0.5 mm, Type 1). 30 mm is too short, at 40 mm the stiff ends get in the way of the bend, and
from 60 mm the loop reaches J3. Don't confuse it with 6877..., which has opposite-side contacts.

## Changes made since the PG-new original (formerly the "PG-fix" copy)

### Mainboard (DRC: 0 unconnected, 0 schematic mismatches)
Known DRC baseline with `--severity-all`: **8 items**, all intentional or pre-existing. They are
4 hole_clearance (J1's peg holes 0.194 mm from its own GND pads, stock GCT footprint, 6 µm short; harmless), 3 items_not_allowed (MH2/MH3 in the
antenna keepout) and 1 silk_over_copper (J8, silk the fab clips anyway). Anything above 8 is new (13 until 2026-12-19; the knob tab and
J8's silk over the board edge are gone).
All 8 are excluded in `.kicad_pro` (2026-12-17), so DRC shows only excluded items; anything not excluded is new.
Exclusion keys are `type|x_nm|y_nm|uuidA|uuidB`, with the marker's exact collision point, which kicad-cli doesn't report
(the item positions it prints are different). For the J1 hole_clearance items the point is the pad's rounded-corner centre
(165.45 / 171.55, 63.755), pad UUID first. To add one from outside KiCad: put candidate keys in, rerun DRC, keep the one that
matches. KiCad overwrites `.kicad_pro`/`.kicad_pcb` when it saves, so don't edit them while it's open (check for `~*.lck`).
(It was 26 until 2026-12-15, when the J1 shield's starved_thermal went away with the USB4110 swap, and 25 until
2026-12-17, when the board's minimum through-hole went from 0.3 to 0.2 mm and the 12 drill_out_of_range items went away.)
- **GND fixes.**
  - U5 (MAX98357-type amp, TQFN-16): pins 3/11/15 tied to the exposed pad. The exposed pad was
    floating; it now reaches GND through pin 11 and a new via at (176.75, 115.1).
  - New GND vias or tracks for U2 pad 2, C19, C10 (to J6 pad 13), the C4/C2 island
    (via at 161.1, 73.7), J1 A12/B1 to the shield, and U1 pad 1 to the nearby via.
- **Removed:** the unreferenced duplicate footprint on top of MH1 (then called MH3), 6 floating vias, the dead-end
  +3V3SD track.
- **Thermals:** 20 small GND pads set to a solid zone connection (they were single-spoke).
- **Track widths.**
  - ESP32 +3V3 feed: 0.5 mm (0.3 mm on the segment next to the ESP_RESET via).
  - Amp VBUSF from C14: 0.5 mm, with 0.25 mm necks at U5's pins.
  - Speaker outputs: 0.5 mm where room allows, 0.2 mm where the pair runs tight.
- **Silkscreen:** 33 reference labels repositioned; 0 silk warnings left.
- **Left as-is on purpose:**
  - MH2/MH3 inside the antenna keepout (owner says this is fine).
  - The 12 thermal vias in U1's ground pad (stock footprint): 0.2 mm drill, 0.6 mm pad. JLCPCB's capabilities page
    (checked 2026-12-17) allows 0.15 mm holes / 0.25 mm vias on 2-layer boards. A 0.2 mm hole costs extra only with a via
    diameter below 0.45 mm, so the standard via option applies. The annular ring of 0.2 mm is above JLCPCB's 0.18 mm
    minimum but below its 0.25 mm recommendation. An older help-centre answer still says 0.3 mm for 2-layer boards; it's
    outdated. The board's minimum through-hole is now 0.2 mm, and the stale drill_out_of_range exclusions were removed.

### Expansion board (DRC: 0 violations, 0 unconnected)
- **Test points.** TP5 (SD), TP6 (WS) and TP7 (CLK) were placed off the board; all three are now
  on F.Cu.
  - TP5 sits right above J6. SD runs up between J6's GND pins under the housing, then through a
    via at (154.255, 108.8). J6 pin 6's GND via moved to (153.6, 109.7) to make room.
  - TP6 and TP7 are near the bottom edge, fed through vias at (155.7, 113.375) and
    (152.38, 114.45).
- **Second mounting hole:** MH3 added (board-only footprint, a copy of MH4), mirrored to MH4.
- **LED:** U2 (WS2812B) moved to **F.Cu (faces up)**. Its centre is 4.90 mm north and 3.85 mm
  west of MH3's centre. The spec was 5.7 mm west, but 3.85 is the limit before the courtyard
  leaves the board / pads break the 0.5 mm copper-edge clearance. DIN comes up through a via at
  (147.35, 119.8) and runs on F.Cu past MH3 (VBUSF routing: see "JLCPCB prep"). GND goes to the
  F.Cu pour.
- Dead-end CLK stub removed; silkscreen cleaned.
- **JLCPCB prep (2026-12-13).**
  - C2 moved to F.Cu at (138.3, 107.1; 107.7 until 2026-12-19), right above U2's VDD pin, with its own GND via at
    (138.78, 107.66). VBUSF now runs TP3 → via (151.5, 120.1) → F.Cu → C2 → U2 pin 2.
  - J6, U1, U2 now have the SMD attribute (they were missing from the position file).
  - TP1–TP7 are excluded from BOM and position files; JP1 from position files too. The TPs are
    also `in_bom no` in the schematic.
  - C1–C3 changed from C960916 (CL05B104KB5, extended) to **C1525** (CL05B104KO5NNNC, basic), in
    both the schematic and the PCB.
  - Bottom-side reference labels re-placed at the nearest free spot (they had drifted up to 4.5 mm away).
  - Outputs are in `expansion-board/jlcpcb/`: `gerber_roomie_v08_exp_board.zip` (Gerbers +
    PTH/NPTH drill), `BOM_JLCPCB.csv`, `CPL_JLCPCB.csv`. **Regenerate them after any board change** (last: 2026-12-19).
    Gerber options: `--no-x2 --no-netlist --subtract-soldermask`; drill: `--format excellon --excellon-separate-th`.
  - DRC: 0 items (the 3 lib_footprint_mismatch warnings went away once the library got the SMD type).
    ERC: 3 pin-type conflicts, all harmless (the symbol-library mismatch is gone since 2026-12-14, see below).

### Test-pad labels (both boards, 2026-12-13)
- Test pads show their **signal name** on the silkscreen instead of "TPx": the Value field is on
  silk, and the Reference field is hidden (still in the design).
- Mainboard: VBUSF, 3V3, 3V3SD, GND (values unchanged). Expansion: GND, 3V3, VBUSF, DIN, SD, WS,
  CLK. The last four values were renamed from LED / I2S_SD / I2S_WS / I2S_CLK in both schematic
  and PCB.
- Text is 1.0 mm high with a 0.15 mm stroke. Mainboard VBUSF is 0.8 mm (JLCPCB minimum). Its
  label and GND are hand-placed to the right of their own pads; C4's label moved to make room.
- Buttons are labelled the same way: U7 = **BOOT** (below the button), U8 = **RST** (to its right, in the
  copper-free antenna strip). U8's value was renamed RESET → RST in the schematic and PCB.
- The expansion Gerber zip was regenerated after this change.
- Hand-plugged connectors have silk user texts (not fields, so the schematic is untouched) with the
  reference hidden: J4 **BTN RED**, J5 **BTN GREEN**, J7 **SPEAKER**, J2 **JTAG** (TC2050 Tag-Connect),
  J3 **UART** (ESP-PROG UART header). BTN RED and SPEAKER run vertically
  on the outer side of their connectors (towards the board edge), because the MH4/MH3 screw heads would cover them above.
- **J7 (speaker) moved to F.Cu** (it was on B.Cu). Rotated so the housing faces the board edge like J4;
  facing MH3 it would sit ~3.3 mm from the hole centre, in the way of a top-side standoff. Since the pads
  swap places in that orientation, J7's pins were swapped in both schematic (symbol at rot 180, no mirror)
  and PCB: pin 1 = SPK_OUTN, pin 2 = SPK_OUTP. Speaker polarity doesn't matter (owner).
- Tooling: `tplabel.py` (switches the label to the value) and `silk_near.py` (`FIELD=value`,
  `SILKGAP=<mm>`; keeps the stroke at 0.15 mm or more and 0.5 mm clear of holes).

### Customised symbols moved to the project libraries (both boards, 2026-12-14)
- The 10 `lib_symbol_mismatch` ERC warnings were stock KiCad symbols that differ from today's library. They
  were moved unchanged into the project libs, and the schematics now point there. Wiring is unchanged (netlists identical).
  **Don't relink them to the stock library or run "Update Symbols from Library" against it**:
  - `SolderJumper_2_Open` (mainboard JP3–JP6, JP8; expansion JP1): older version, pins at ±3.81 mm (stock: ±5.08).
  - `SolderJumper_2_Bridged` (mainboard JP1/JP2, USB D−/D+, **normally closed**; 2026-12-17): a copy of the project's
    `SolderJumper_2_Open` with the stock bridge bar added, same ±3.81 mm pins. Footprint: stock
    `Jumper:SolderJumper-2_P1.3mm_Bridged_Pad1.0x1.5mm` (copper bar between the pads, net tie, so DRC accepts it).
    Cut the bar to open the jumper.
  - `USB_C_Receptacle_USB2.0_16P` (J1): D+/D−/CC1/CC2 pins rearranged by hand; carries the USB4105 fields as library defaults (the J1 instance has the USB4110 ones since 2026-12-15).
  - `TC2050` (J2): JTAG pin names/types, wider body, right pins at 20.32 mm (stock: bare passive pins at 7.62).
  - `Micro_SD_Card_Det1` (J8): shield pin numbered `10` (stock: `SH`), which matches footprint pad 10.
- J2 pins 7 and 9 were renamed RTCLK/nTRST → **GND** (power_in). That matches the ESP-Prog 10-pin JTAG layout the board uses
  (1 VDD, 2 TMS, 3/5/7/9 GND, 4 TCK, 6 TDO, 8 TDI, 10 NC) and removed the 2 J2-vs-PWR_FLAG warnings.
- Gotcha: `kicad-cli sch erc` lists **every stored exclusion from `.kicad_pro`** as "warning (excluded)", even when the
  violation is gone. The stale entries were removed from `erc_exclusions` in both `.kicad_pro` files. To test whether
  a warning is real, rerun ERC on a copy with the exclusion deleted.
- `MAX98357A` (U5) moved too, with pin 17 (PAD) changed from unspecified to **passive**. Per the datasheet the exposed
  pad is not internally connected and only needs a ground plane for heat; it's wired to GND.
- ERC now (`--severity-all`): **mainboard 0**, expansion 3 (U2 pin types). No ERC exclusions left in the mainboard project.
  DRC unchanged.

### Footprint types and library sync (both boards, 2026-12-13)
- All project-library footprints (`*/libs/footprints/*.pretty`) were EasyEDA imports with no footprint type.
  They now have `(attr smd)`, except RES-SMD_RK10J11R0A0H (THT pegs).
- Mainboard J6, J3, J8, U7, U8 were also untyped on the board and missing from `--smd-only` position
  files; they are now SMD.
- U5: its silkscreen was replaced with the current KiCad library version (pin-1 arrow at the corner),
  and its reference label was moved. Copper is unchanged.
- U5 3D model: the stock footprint points to `TQFN-16-1EP_3x3mm_P0.5mm_EP1.23x1.23mm.step`, which KiCad's
  3D library doesn't ship, so U5 rendered empty. It now uses the stock `..._EP1.6x1.6mm.step` (same body and
  pins, only the hidden exposed pad differs). Pin-1 orientation checked in a bottom render (2026-12-14).
- F1: now uses the LCSC model `EASYEDA_MODELS/F1812_L4.5-W3.2-H1.0.step`, and its Datasheet field is an LCSC link.

## Open points

- [ ] Before ordering the expansion board:
      - (Done: owner confirmed U2's pinout: 1 = DIN, 2 = VDD, 3 = DOUT, 4 = GND.)
      - If JLCPCB's placement editor won't load, order with "Confirm Parts Placement: Yes" and
        "Confirm Production file: Yes" and check the confirmation photos instead.
      - Check every rotation in JLCPCB's placement preview, especially MK1 (stock KiCad
        footprint), U2, J6 and U1.
      - It's a two-sided assembly (C2 + U2 on top). Alternative: hand-solder those two
        (recommended: bottom-only Economic assembly, then hand-solder C2/U2).
      - The board is 42 × 22 mm, below JLCPCB's 70 × 70 mm minimum for standard assembly, so let
        JLCPCB add edge rails, or use Economic. No stencil needed when JLCPCB assembles.
- [ ] Expansion ERC: 3 warnings (U2 pin types, harmless). Mainboard ERC is clean.
- [ ] **U5 exposed pad has no thermal via (mainboard).** It reaches GND only through 0.2 mm B.Cu tracks to pins 3/11/15.
      A 0.3/0.6 mm via in the pad isn't possible: the gain jumpers JP3–JP6 sit right above it on F.Cu
      (JP5 pad 1, Net-(JP3-A), would short). The nearest free GND via spot is 2.4 mm away, about where the existing via
      (176.75, 115.1) already is. Probably fine (class-D losses are a few hundred mW). If U5 runs hot, move JP3–JP6 off
      the pad and add vias in it.
- [ ] **J8 microSD part number doesn't agree with itself (not fixed).**
      - Schematic and PCB fields: Value / `MFR.Part #` = **XKTF-015-G**, `JLCPCB Part #` = **C1121874**.
      - Footprint `TF-SMD_XKTF-015-N` and 3D model `TF-SMD_XKTF-015-N.step` (fetched for C1121874) carry the **-N** name.
      - The symbol's library default Datasheet points to a PDF for **XKTF-015-N, C381082**
        (`datasheet.lcsc.com/...C381082.pdf`, not an LCSC product link).
      - The instance's own Datasheet field is empty.
      - To do: check on LCSC which part C1121874 is and whether -G and -N share a footprint. Then make Value, MFR and LCSC
        agree, and set the Datasheet to `https://www.lcsc.com/product-detail/<C-number>.html`.
- [ ] **Mainboard assembly files: U4 (pot) is a through-hole part on B.Cu (since 2026-12-19).**
      - C470643 at JLCPCB (page checked 2026-12-19): Extended, Economic + Standard PCBA, assembly type wave soldering. Stock not
        confirmed.
      - **Owner's decision (2026-12-19): hand-solder U4** (5 pins + 2 frame tabs, from the F side). Leave it out of the JLCPCB BOM
        and CPL (a `--smd-only` CPL export already does). Order the pot separately.
- [x] **USB-C J1 vs microSD J8: fixed 2026-12-15 by swapping J1 to the SMD-shell GCT USB4110-GF-A.**
      - Before, the USB4105's 4 THT shield legs and 2 pegs came out on the bottom inside J8's body outline.
      - New part: LCSC/JLCPCB **C5143397**, Extended, Economic + Standard PCBA, "assembly difficulty: High".
        Footprint `Connector_USB:USB_C_Receptacle_GCT_USB4110` (stock). Same 16 signal pads and 2 NPTH peg holes as the
        USB4105, so the USB routing is unchanged. The shell tabs are 4 SMD pads (2.18 × 2.0 mm at ±5.11 mm), set to a solid
        zone connection. Per the GCT drawing the plastic pegs (Ø0.50) stick out 0.63 mm, so they stay inside the 1.6 mm board.
      - F1 moved 1.2 mm west to (159.8, 67.5), together with its GND via (now 159.8, 67.8); before, it shorted the left shell
        tab. GND vias (162.5, 63.5) and (162.1, 60.3) moved to (161.6, 63.5) and (161.6, 60.3): one was inside a shell tab,
        the other caused a pour neck. The J1 label was re-placed.
      - 3D: KiCad has no USB4110 model and LCSC/easyeda2kicad has none either. J1 uses the stock USB4105 model (same housing);
        renders show its THT legs, which the real part doesn't have.
      - Backups from before the swap: `~/.cache/claude-kicad-review/backup/*.before-usb4110`.
- [x] **USB J1 and microSD J8 moved to the housing wall (2026-12-19, owner's OK).**
      - Board edge y 58.0 → **57.0** (0.39 mm to the wall). J1 0.5 mm north, now at (168.5, 60.5), front y 56.8. J8 1.69 mm north
        and **2.15 mm west**, now at (166.35, 66.183), front y 56.85. Both are about 0.2 mm from the wall.
      - J8 had to move sideways because its left peg hole sat between J1's left shell pads (0.4 mm of room). The hole is now west of
        them, with 0.3 mm to J1's front pad. **J1 and J8 can't be moved independently; check the peg holes against J1's pads.**
      - The SD tracks between J8 and R13–R17/C19 were rerouted, SD_SPI_CS loops around J8's rear left pad, and 8 GND vias moved.
      - J8's silkscreen: front line removed and side lines shortened, in the library and on the board. Backups: `*.before-north57`.
- [ ] **U4 knob pot: switched to ALPS RK10J11E0034 (C470643), knob tab removed (2026-12-19).**
      - 10 kΩ linear, through-hole, 14 mm wheel, 1.8 mm high (old RK10J11R0A0H: SMD, 2.5 mm). On B.Cu, **knob centre (168.5, 127.4)**,
        pins at y 119.9, frame tabs at (163.5 / 173.5, 129.9). South edge is straight, at y **131.0**.
      - Terminals are **1, dummy, 2, dummy, 3** (old part: 1, 2, dummy, dummy, 3), so the wiper is the middle pin.
        Footprint `RES-TH_RK10J11E0034` is drawn from the ALPS datasheet. **Don't use EasyEDA's footprint for C470643**
        (`RES-TH_RK10J12E0A0A`, the dual version): its pad 3 sits on a dummy terminal. Only its 3D model is used (z offset +0.9 mm,
        so the frame sits on the board).
      - Rerouted for the pins: the 1 mm VBUSF trunk now runs south of them (F.Cu, y 121.5), C13 moved to (170.3, 122.85),
        GND vias (165.2 / 172.2, 120.3) moved to (165.2 / 172.6, 122.6).
      - **Wheel reach:** the wheel edge is at y 134.4, about 0.53 mm past the housing's outer face (y 133.87 at wheel height).
        For this the south edge went from y 130.5 to 131.0 (owner's OK, 2026-12-19) and the tab slots were cut to 0.9 × 1.2 mm
        with 1.5 × 1.6 mm pads (0.2 mm ring towards the edge). Don't move the edge further: the housing wall is at y 131.39
        at the board's B side, so 0.39 mm is left for outline tolerance (±0.2), screw play and moulding.
        A shallow finger recess around the notch is still recommended. Backups from before: `*.before-edge131`.
      - The old footprints and symbol are still in the library, unused. Backups: `~/.cache/claude-kicad-review/backup/*.before-rk10j11e`.
        History of the old pot's positions: `mainboard/U4_KNOB_REVERT.md`.
- [ ] **Housing: Hammond 1556B, fit check in FreeCAD (2026-12-15; cutouts modelled 2026-12-19, not built yet).**
      - **3 mm spacers since 2026-12-19 (`LIFT` in `roomie_fit.py`):** the mainboard sits 3 mm above the shallow part's bosses. All mainboard
        heights (h) in the older notes below are without spacers: **add 3 mm** (B at h 15.5, F at 17.1). Gap to the expansion
        board: 21.3 → **18.3 mm**. Current openings: wheel notch h 13.0–18.2, USB h 14.9–22.4, SD h 13.1–16.3, each now in both parts.
        The buttons, light pipe and mic holes did not move. `fit_report.txt` has the current values.
      - **Mounting (owner's decision):** the mainboard sits in the **shallow part** (Hammond calls it "1556B Bottom",
        15 mm; called *Base* in the fit model), B side down on its 4 PCB bosses (30 × 50 mm pattern, same as the
        mainboard holes). The expansion board sits in the **deep part** ("1556B TOP", 30 mm; *Lid* in the model), F side
        screwed against its bosses, B side (mic) facing down to the mainboard. Gap mainboard F → expansion B = **21.3 mm**.
      - **Fit model:** `../../housing/fit/` (outside the repo). `roomie_fit.py` places both board STEPs in
        `../../housing/cad/1556BBK.stp`, computes every part's overlap with or distance to the housing, and writes
        `fit_report.txt` and `roomie_fit.FCStd` (about 80 s).
        Run it with `housing/build.sh` (see "Outside the repo"), which also re-exports the boards and the `refs_*.json`. Report heights are "h", mm above the shallow
        part's outer floor.
      - **Heights (h):** shallow part inner floor 2.5, bosses 12.5, rim 15. Mainboard B 12.5, F 14.1. Expansion F on
        the deep part's bosses at 37.0; deep part inner ceiling 42.5. Housing centre = mainboard (168.5, 94).
      - **Shallow part's wall** (2.5 mm, 2° draft) at board height: inner face 37.39 mm from the centre at the B side (board y 131.39
        south, 56.61 north; 0.06 mm wider at the F side), outer face 39.88 (y 133.88 / 54.12). The mainboard has 0.39 mm of play to the south wall and
        0.39 mm to the north wall.
      - **Results (`fit_report.txt`, rerun 2026-12-19 with the new pot, 74 mm board, and J1/J8 at the wall):**
        - With the cutouts below, nothing on the mainboard hits the housing any more.
        - Expansion U2 (LED, F side) clears the deep part's post (R 3.3 mm) under expansion MH3 by 0.34 mm since it was moved
          0.6 mm north on 2026-12-19; before, its corner overlapped the post.
        - R7 is 0.375 mm from the shallow part's MH4 boss. Nothing else is within 0.5 mm.
      - **Cutouts in the fit model** (2026-12-19; `CUTOUTS` at the top of `roomie_fit.py`, board x / h):
        wheel notch x 160.5–176.5, h 10 up to the rim (shallow part); USB opening x 162–175, h 12.2–19.4, R 1 (both parts);
        SD slot x 159.4–171.4, h 10.1–12.6 (shallow part), merging into the USB opening because only ~0.6 mm would be left between them.
        `TEST_BODIES` (USB plug body at the spec maximum, card locked and ejected) all clear; the plug body has only 0.06 mm at its
        corners, as it's modelled with sharp ones. Not modelled: legs, finger recess.
      - **Buttons (Joy-IT Button-xxx-Micro, 24 mm arcade type, datasheet in `../../buttons/`; modelled 2026-12-19):** one in each long
        side wall at board y 94 (middle), **green = west, red = east** (owner). Centre at **h 24.0**, hole Ø 23.8 mm (datasheet 23.5),
        tilted 2° with the wall. The Ø 27 rim ends at h 37.5; the wall starts to round off at h 38.2. The hole crosses the joint
        (lowest point h 12.1), but the clips sit in the deep part, so the buttons stay in it when the housing is opened.
        - No manufacturer 3D model. Measured by the owner from the rim's underside: **18 mm to the end of the solid part** (datasheet: 17),
          28 mm to the terminal tips (thin, bendable). The terminals' shape and place are assumed in the model. Clips left out (owner:
          not as they really are).
        - Solved 2026-12-20: the solid part ends before the board edge, so neither button needs turning and J5 stays. (Earlier notes treated all
          28 mm as solid.) Insulate the terminals with heat-shrink: they hang over the mainboard, close to J5's plug.
        - **Wi-Fi risk:** the east button's terminals and wires sit only a few mm above the ESP32 antenna (x 183–189, y 86–104).
          Lead the wires away from it and test the range.
      - **LED light pipe (Bivar PLP5-2-250, Ettinger 063.67.211; modelled 2026-12-19):** pressed from outside into the deep part's closed
        end, centred above expansion U2: main board coordinates **x 149.62, y 114.19**, i.e. 18.88 mm west and 20.19 mm south of the
        housing centre. Hole **Ø 3.96 mm** (datasheet 0.156 in, +0.025/-0.05). Pipe Ø 3.9, 6.4 mm long below the Ø 5 flange, which stands
        1.3 mm proud. Gap to the LED 0.65 mm (LED 0.95 mm high per datasheet), 0.85 mm to the post under expansion MH3.
        - The housing wall is 2.5 mm there; the datasheet allows 1.2-2.36 mm panels. Try the press fit on a test piece.
        - If U2 moves, change `PIPE_XY` in `roomie_fit.py`.
      - **Wheel (U4):** cut a **notch open from the rim**, at least 12.5 mm wide (the wheel is 11.3 mm wide where it passes the
        wall, x 162.8–174.2), down to h about 10 (5 mm deep); the deep part closes it on top, and the board can simply be
        dropped in. The wheel is at h 10.7–11.6 and its frame reaches into the notch up to h 12.5. Make the notch wider or
        add a recess for finger access.
      - **USB J1:** J1 is on F at h 14.1–17.4, so it sits across the joint between the two parts (rim at 15). Its front is
        at y 56.8, 0.24 mm from the wall. The GCT mating drawing needs at least 1.85 mm from the receptacle
        face to the plug overmold, so the plug face ends up at y ≈ 54.9, inside the wall (outer face y 54.1). Cut an **overmold-sized
        opening of about 13 × 7.2 mm**, centred on the receptacle (h ≈ 15.7), split between the two parts. The USB-C spec,
        from memory, limits the overmold to 12.35 × 6.5 mm.
      - **microSD J8:** J8 is on B at h about 10.5–12.5, its front at y 56.85, 0.2 mm behind the north wall.
        It needs a card slot opening in the shallow part's wall. The card (11 mm wide) is centred at x ≈ 165.4, i.e. about 3.1 mm
        west of the USB port's centre (card centre is 0.95 mm off J8's centre per the XKB drawing).
        J8 is 1.8–2.0 mm high per drawing. Its 3D model is 2.05 mm and sat 0.6 mm too deep in the board until
        2026-12-19 (z offset is now 0).
      - **SD card and USB cable at the same time: OK.** Locked, the card sticks out about 2.5 mm past J8's front
        (y ≈ 54.35, about 0.2 mm inside the outer face), about 5.6 mm when ejected (XKB drawing, labels unclear). The plug's lower edge
        stays above the card. With a plug in, the card can't be ejected, which the owner accepts. Without a cable,
        ejecting the recessed card needs a fingernail or a pen tip.
      - **Microphone (modelled 2026-12-19):** MK1's sound port goes through the expansion board to its F side, at main board coordinates
        x 168.5, y 122.09 (on the housing's centre line, 28.1 mm south of its centre). Above it, 10 holes Ø 1.5 mm in the deep part's closed
        end form an ellipse, rows of 3/4/3 (x pitch 2.6, row pitch 2.3 mm), with none straight above the port.
        - A soft closed-cell foam ring between board and housing seals the port off from the inside (speaker, button clicks): opening
          11.5 × 8 mm, outside 16.5 × 12 mm, 6 mm thick uncompressed. The ceiling curves down to the south, so the ring is squeezed to
          5.5 mm in the north and 2.6 mm in the south. An opening of 10.5 × 7 is too small: the corner holes would end under the foam.
        - Fine acoustic mesh under the holes against dust; nothing on the port itself. Parameters: `MIC_*`, `FOAM_*` in `roomie_fit.py`.
      - **Speaker: Ekulit LSM-34M/F (owner's decision, 2026-12-19; datasheet in `../../speaker/`), under the mainboard, facing down.**
        8 Ω, 2 W, Ø 34 mm, no screw holes. Centre at board (168.5, 94) = housing centre. The flange sits on the **outside** of the shallow
        part's floor (glue ring 1.5 mm wide); hole Ø 31 mm plus two small notches for the solder lugs. The cone side stands 4.4 mm out;
        the legs are 10 mm high (owner), so 5.6 mm stay free.
        - Magnet top at h 11.2 ± 0.5; 1.1 mm to the ESP32 with the **3 mm spacers**.
        - **Spacers: Harwin R40-6710394** (owner's pick, 2026-12-20): nylon, 3 mm high, 6.3 mm outside, 4.2 mm hole. The posts (Ø 6, bore 2.8 mm)
          take **#6 (3.5 mm) self-tapping screws**, so the spacer has 0.35 mm of play. Mainboard screws: #6 × 1/2" (3.5 × 13 mm),
          e.g. Hammond SC527-50; 8.4 mm go into the 10 mm deep posts. Expansion board: Hammond's PCB screw SC526-50 (#6 × 1/4", 6.35 mm),
          4.75 mm into posts that are only 5.5 mm deep. **Never use the long ones there**: they'd push into the housing's visible top.
          For the spacer at MH4, R7 and C11 were moved 0.7 mm east on 2026-12-20 (with one GND via, now at 159.15, 121.133); their pads
          are now at least 0.3 mm clear of it even with the play used up. Don't move them back. Backup: `*.before-mh4`.
        - The magnet's edge (x 181.5) is about 2 mm from the ESP32 antenna sideways: test the Wi-Fi range.
        - Flipping the mainboard (ESP32 up) was checked and rejected: J3/J5 would hang lower than the ESP32 does, and J6 would face away.
      - To do: try a printed wall section with the real parts.
- [ ] **Expansion GND pour vs. ESP32 antenna keepout (left as-is on purpose, 2026-12-14).** Measured with the
      expansion board stacked (J6 over J6, offset exp → main = +10.85, +4.043 mm):
      - Antenna (module end) in mainboard coordinates: x 183.1–189.1, y 86–104. U1's footprint keepout: x ≥ 183.1, y 71–119.
      - The expansion GND pour (F.Cu and B.Cu) overlaps the keepout in a strip of about 5.9 × 10.5 mm (58 mm²),
        main x 183.1–189, y 108.5–119. That is the corner around expansion MH4 (over mainboard MH3).
      - So it's only over the keepout margin, not over the antenna: about 4.5 mm past its end sideways and
        about 2 cm above it, roughly 20 mm away in a straight line. DRC can't see it (separate boards).
      - Decision: leave it and test Wi-Fi range on the first boards. If range is weak, add a no-copper area on both
        layers of the expansion board over that corner (check MH4's GND stays connected, then DRC and regenerate
        `jlcpcb/`). The housing fixes the gap at 21.3 mm (see "Housing").
- [ ] Idea, optional (was a TODO text in the mainboard schematic until 2026-12-20): switch off parts to save power (speaker, mic, SD card).
- [ ] Nobody has reviewed the changes interactively in the KiCad GUI yet. Do that before ordering.

## Tooling notes (for Claude)

- KiCad runs as a Flatpak: `flatpak run --command=kicad-cli org.kicad.KiCad ...` and
  `flatpak run --command=python3 org.kicad.KiCad script.py` (pcbnew API, KiCad 10.0.8).
- The Flatpak has its **own /tmp**: write outputs under `$HOME` (e.g. `~/.cache/claude-kicad-review/`).
- DRC: `kicad-cli pcb drc --severity-all --schematic-parity --refill-zones [--save-board] -o out.rpt board.kicad_pcb`.
- Datasheet-link cleanup: regex `"https?://jlc-prod-smt\.oss-[^"]*?-(C\d+)\.pdf\?[^"]*"` →
  `"https://www.lcsc.com/product-detail/\1.html"` over `.kicad_sch`, `.kicad_pcb` and `libs/symbols/*.kicad_sym`.
  A second kind, `https://jlcpcb.com/api/file/downloadByFileSystemAccessId/<id>`, carries no C-number, so
  the regex misses it. Map each one by hand to the part's `JLCPCB Part #` / LCSC field. All of them were
  fixed on 2026-12-14 (22 links, 7 IDs): ...3008272306176 = C269272, ...6712352878592 = C470766,
  ...8147360378880 = C1592, ...8161255567360 = C1713, ...5895094087680 = C21189, ...5913233424384 = C25117,
  ...6866429190144 = C45783 (mainboard C1, CL21A226MAQNNNE; its `JLCPCB Part #` field was missing and was added as C45783
  in the schematic and PCB).
  Check with `grep -rE 'jlcpcb\.com/api/file|aliyuncs|jlc-prod-smt' --include=*.kicad_*` (should be empty).
- 3D render check: `kicad-cli pcb render --side top|bottom --quality high --zoom N -o out.png board.kicad_pcb`.
- Helper scripts from this session live in `~/.cache/claude-kicad-review/s/` (that cache may be cleared):
  - `findvia.py` — search clearance-checked via spots.
  - `route.py` — grid A* router for one layer, with edge and hole clearance.
  - `silk.py` — move colliding reference labels (first free spot; can drift far).
  - `silk_near.py` — place labels at the nearest free spot, avoiding courtyards (preferred).
    Args: `board F|B maxdist [refs]`. Env: `FIELD=value` moves the Value field; `SILKGAP=<mm>` sets
    text-to-text spacing (use about 0.5 mm so labels don't read as one word). Check the result visually:
    it can put a label next to the wrong one of two adjacent pads.
  - `tplabel.py` — show TP values on silk and hide the TP references.
  - `islands.py` — list disconnected copper of a net.
  - `near.py`, `nets.py`, `fpinspect.py` — dump copper items, nets and pads.
  - `crop.sh` — SVG export plus Inkscape crop to PNG.
- Gotchas:
  - Never name a script `inspect.py`: it shadows the stdlib and crashes pcbnew scripts.
  - After `board.Remove()`, iterating `GetFootprints()` in the same session can yield broken SWIG
    objects. Do footprint edits first, removals last.
  - Inkscape needs `LC_ALL=C` (the German locale breaks `--export-area`).
- Before a risky edit, back up the `.kicad_pcb` file. Re-run DRC after every change.
