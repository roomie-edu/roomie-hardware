# Copy of a board without 3D models, used as a texture: bare_board.py <board> <out> (KiCad's Python)
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
for f in b.GetFootprints():
    f.Models().clear()
pcbnew.SaveBoard(sys.argv[2], b)
