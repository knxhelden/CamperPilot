import pcbnew, csv, json, xml.etree.ElementTree as ET, collections, zipfile
from pathlib import Path
p=Path('hardware/core/schematics'); out=Path('production-review')
b=pcbnew.LoadBoard(str(p/'CamperPilot Core.kicad_pcb'))
x=ET.parse(out/'schematic.xml').getroot()
comps={c.attrib['ref']:c for c in x.findall('components/comp')}
fps={f.GetReference():f for f in b.GetFootprints()}
nets={n.attrib['name']:{(q.attrib['ref'],q.attrib['pin']) for q in n.findall('node')} for n in x.findall('nets/net')}
pn=collections.defaultdict(set)
for r,f in fps.items():
 for a in f.Pads():
  if a.GetNetname(): pn[a.GetNetname()].add((r,a.GetNumber()))
print('NET DIFFERENCES',[(n,sorted(nets.get(n,set())-pn[n]),sorted(pn[n]-nets.get(n,set()))) for n in set(nets)|set(pn) if nets.get(n,set())!=pn[n]])
print('REF DIFFERENCES',sorted(set(comps)-set(fps)),sorted(set(fps)-set(comps)))
rows=list(csv.DictReader((p/'jlcpcb/production_files/CPL-CamperPilot Core.csv').open(encoding='utf-8-sig')))
print('CPL CHANGES (raw footprint origin; THT centroid offsets may be intentional)')
for row in rows:
 r=row['Designator']; f=fps[r]; xx=pcbnew.ToMM(f.GetPosition().x); yy=-pcbnew.ToMM(f.GetPosition().y)
 delta=(round(xx-float(row['Mid X']),4),round(yy-float(row['Mid Y']),4))
 pack=f.GetFPID().GetLibItemName()
 if delta!=(0,0) or pack!=row['Package'] or (f.GetOrientationDegrees()-float(row['Rotation']))%360>0.01: print(r,delta,'angle',row['Rotation'],f.GetOrientationDegrees(),'package',row['Package'],pack)
print('COMPONENTS AND NETS')
for r,c in comps.items():
 print(r,c.findtext('value'),c.findtext('footprint'),'PCB VALUE',fps[r].GetValue() if r in fps else '',[(n,sorted(pin for rr,pin in ns if rr==r)) for n,ns in nets.items() if any(rr==r for rr,pin in ns)])
print('TRACK WIDTHS')
widths=collections.defaultdict(collections.Counter)
for t in b.GetTracks():
 if t.Type()!=pcbnew.PCB_VIA_T: widths[t.GetNetname()][round(pcbnew.ToMM(t.GetWidth()),3)]+=1
for n,w in widths.items(): print(n,dict(w))
bom=list(csv.DictReader((p/'jlcpcb/production_files/BOM-CamperPilot Core.csv').open(encoding='utf-8-sig')))
print('BOM LCSC missing',sum(not r['LCSC'] for r in bom),'of',len(bom))
print('BOM populated refs',sum(int(r['Quantity']) for r in bom if r['LCSC']))
print('ZIP',[(i.filename,i.date_time) for i in zipfile.ZipFile(p/'jlcpcb/production_files/GERBER-CamperPilot Core.zip').infolist()])
