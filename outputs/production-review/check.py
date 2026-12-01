import pcbnew, csv, json, xml.etree.ElementTree as ET
from pathlib import Path
p=Path('hardware/core/schematics'); b=pcbnew.LoadBoard(str(p/'CamperPilot Core.kicad_pcb'))
fps={f.GetReference():f for f in b.GetFootprints()}
x=ET.parse('outputs/production-review/independent-netlist.xml').getroot()
components={c.attrib['ref']:c for c in x.findall('./components/comp')}
issues=[]
for ref,c in components.items():
 if ref not in fps: issues.append(['missing pcb',ref]); continue
 f=fps[ref]
 if c.findtext('value')!=f.GetValue(): issues.append(['value',ref,c.findtext('value'),f.GetValue()])
 if c.findtext('footprint')!=str(f.GetFPID().GetUniStringLibId()): issues.append(['footprint',ref,c.findtext('footprint'),str(f.GetFPID().GetUniStringLibId())])
sn={}
for n in x.findall('./nets/net'):
 nodes={(v.attrib['ref'],v.attrib['pin']) for v in n.findall('node') if v.attrib['ref'] in fps}
 for node in nodes: sn[node]=nodes
pn={}
for ref,f in fps.items():
 for pad in f.Pads():
  if pad.GetNetname(): pn.setdefault(pad.GetNetname(),set()).add((ref,pad.GetNumber()))
for net,nodes in pn.items():
 real={v for v in nodes if v[0] in components}
 for node in real:
  if node in sn and sn[node]!=real: issues.append(['net membership',node,sorted(sn[node]-real),sorted(real-sn[node])])
bom=list(csv.DictReader((p/'jlcpcb/production_files/BOM-CamperPilot Core.csv').open(encoding='utf-8-sig')))
cpl=list(csv.DictReader((p/'jlcpcb/production_files/CPL-CamperPilot Core.csv').open(encoding='utf-8-sig')))
br={}
for row in bom:
 refs=row['Designator'].split(',')
 if len(refs)!=int(row['Quantity']):issues.append(['quantity',row])
 for ref in refs:
  if ref in br:issues.append(['duplicate bom',ref])
  br[ref]=row
  f=fps[ref]
  if row['Comment']!=f.GetValue() or row['Footprint']!=str(f.GetFPID().GetLibItemName()):issues.append(['bom pcb',ref])
  if row['LCSC']!=f.GetFieldText('LCSC'):issues.append(['lcsc pcb',ref])
cr={r['Designator']:r for r in cpl}
if set(br)!=set(cr):issues.append(['bom cpl refs',sorted(set(br)^set(cr))])
if len(cr)!=len(cpl):issues.append(['duplicate cpl'])
for ref,row in cr.items():
 f=fps[ref]; pos=f.GetPosition()
 if row['Val']!=f.GetValue() or row['Package']!=str(f.GetFPID().GetLibItemName()):issues.append(['cpl pcb identity',ref])
 dx=float(row['Mid X'])-pcbnew.ToMM(pos.x);dy=float(row['Mid Y'])+pcbnew.ToMM(pos.y)
 if abs(dx)>0.001 or abs(dy)>0.001:issues.append(['cpl origin offset (may be intended)',ref,round(dx,4),round(dy,4)])
 if (float(row['Rotation'])-f.GetOrientationDegrees())%360>0.001:issues.append(['rotation correction',ref,row['Rotation'],f.GetOrientationDegrees()])
 if row['Layer']!=('bottom' if f.IsFlipped() else 'top'):issues.append(['side',ref])
for ref,f in fps.items():
 if (ref in br)==f.IsExcludedFromBOM():issues.append(['bom flag mismatch',ref])
 if (ref in cr)==f.IsExcludedFromPosFiles():issues.append(['pos flag mismatch',ref])
print(json.dumps({'schematic_components':len(components),'pcb_footprints':len(fps),'bom_rows':len(bom),'bom_refs':len(br),'cpl_refs':len(cr),'issues':issues},indent=2))



