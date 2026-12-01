import zipfile,xml.etree.ElementTree as E,json,pcbnew
p=r'D:\Benutzer\Timm\Downloads\BOM-CamperPilot Core-JLCPCB Assembly Order.xls'
ordered=set()
ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
with zipfile.ZipFile(p) as z:
 ss=[]
 if 'xl/sharedStrings.xml' in z.namelist():
  ss=[''.join(t.itertext()) for t in E.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si',ns)]
 for name in z.namelist():
  if name.startswith('xl/worksheets/sheet') and name.endswith('.xml'):
   print(name)
   for row in E.fromstring(z.read(name)).findall('.//m:sheetData/m:row',ns):
    out={}
    for cell in row:
     v=cell.find('m:v',ns); val=v.text if v is not None else ''.join(cell.itertext())
     if cell.get('t')=='s':val=ss[int(val)]
     out[cell.get('r')]=val
    rn=row.get('r')
    if int(rn)>=6:
     refs=out.get('A'+rn,'').split(',');qty=float(out.get('O'+rn,'0') or 0)
     if qty>0:ordered.update(refs)
     else:print('ZERO',out)
    if int(rn)<=5 or int(rn)>=40:print(json.dumps(out,ensure_ascii=False))
b=pcbnew.LoadBoard('hardware/core/schematics/CamperPilot Core.kicad_pcb')
for f in b.GetFootprints():
 if f.GetReference() in ordered:continue
 print(json.dumps({'ref':f.GetReference(),'value':f.GetValue(),'fp':str(f.GetFPID().GetUniStringLibId()),'fields':dict(f.GetFieldsText()),'dnp':f.IsDNP()},ensure_ascii=False))

