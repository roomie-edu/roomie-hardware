# Footprint list (reference, position, side, box) for roomie_fit.py. Run with KiCad's Python: export_refs.py <board> <out.json>
import pcbnew,sys,json
b=pcbnew.LoadBoard(sys.argv[1]); mm=pcbnew.ToMM; out=[]
for f in b.GetFootprints():
    q=f.GetBoundingBox(False)
    out.append(dict(ref=f.GetReference(),value=f.GetValue(),fp=str(f.GetFPID().GetLibItemName()),x=mm(f.GetPosition().x),y=mm(f.GetPosition().y),
        side='B' if f.IsFlipped() else 'F',bbox=[mm(q.GetLeft()),mm(q.GetTop()),mm(q.GetRight()),mm(q.GetBottom())],models=len(f.Models())))
json.dump(out,open(sys.argv[2],'w'),indent=0); print(len(out),'footprints')
