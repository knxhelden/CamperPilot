import sqlite3,zipfile,re,json
from pathlib import Path
c=sqlite3.connect('file:hardware/core/schematics/jlcpcb/project.db?mode=ro',uri=True)
for name,sql in c.execute('select name,sql from sqlite_master'):
 if sql and 'TABLE' in sql.upper():
  print(name,sql)
  if any(k in name.lower() for k in ['correction','rotation','offset']):print(c.execute('select * from "'+name+'"').fetchall()[:30])
p=Path('hardware/core/schematics/jlcpcb')
with zipfile.ZipFile(p/'production_files/GERBER-CamperPilot Core.zip') as z:
 for n in z.namelist():
  data=z.read(n)
  if n.endswith(('.gbr','.drl')):
   s=data.decode();print(n, re.findall(r'(?:FileFunction|CreationDate)[^\r\n]*',s), 'matches loose export:',(p/'gerber'/n).exists() and (p/'gerber'/n).read_bytes()==data)
  if 'CuTop' in n:
   lines=s.splitlines()
   for i,l in enumerate(lines):
    if re.search(r'TO.P,(U101|R111|R112|D102|D103),',l):print('\n'.join(lines[i:i+5]))
