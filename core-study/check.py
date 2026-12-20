import pcbnew as k, collections
b=k.LoadBoard('hardware/core/CamperPilot Core.kicad_pcb')
def box(f):
 q=f.GetBoundingBox()
 return tuple(round(v/1e6,2) for v in (q.GetLeft(),q.GetTop(),q.GetRight(),q.GetBottom()))
fs=list(b.GetFootprints())
ts=list(b.GetTracks())
ds=list(b.GetDrawings())
for t in ts:
 x,y,X,Y=box(t)
 if (X>115 and y<95 and Y>84 and t.GetNetname() in ['+3.3V','/SCL','/SDA','/GPIO12','/GPIO13','/GPIO15']) or (x>95 and Y>147):print(t.GetNetname(),t.GetLayerName(),box(t))
print([i for i in dir(b.Zones()[0].Outline()) if 'Append' in i])
print([i for i in dir(b.Zones()[0].Outline().Outline(0)) if 'Point' in i])
