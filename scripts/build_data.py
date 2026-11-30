import csv, json
DL='dl/'; C=DL+'PS2025ciselniky20251005_csv/csv_od/'
Q=1e4
coco=list(csv.DictReader(open(C+'pscoco.csv')))
nuts={r['NUMNUTS']:r['NAZEVNUTS'] for r in csv.DictReader(open(C+'cnumnuts.csv'))}
loc={}
for r in coco: loc.setdefault(r['OBEC_PREZ'],(nuts.get(r['OKRES'],''),nuts.get(r['KRAJ'],'')))
agg=json.load(open('work/agg.json'))
parties=[{'id':int(r['KSTRANA']),'short':r['ZKRATKAK8'],'name':r['ZKRATKAK30'].strip('"')} for r in csv.DictReader(open(DL+'PS2025reg20251005_csv/csv_od/psrkl.csv'))]
ids=[p['id'] for p in parties]
def enc_ring(r):
    out=[];px=py=0
    for x,y in r:
        qx,qy=round(x*Q),round(y*Q)
        if out and qx==px and qy==py: continue
        out+= [qx-px,qy-py]; px,py=qx,qy
    return out
obce=[]
for f in json.load(open('work/obce_raw.json')):
    g=f['geom']; polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    geo=[[enc_ring(r) for r in poly] for poly in polys]
    a=agg.get(f['kod']); ok,kr=loc.get(f['kod'],('',''))
    res=[a['vol'],a['obal'],a['plat'],[a['p'].get(str(i),0) for i in ids]] if a else None
    obce.append([int(f['kod']),f['nazev'],ok,kr,res,geo])
nat=agg['999997']
data={'parties':parties,'abroad':[nat['vol'],nat['obal'],nat['plat'],[nat['p'].get(str(i),0) for i in ids]],'q':Q,'obce':obce}
s=json.dumps(data,ensure_ascii=False,separators=(',',':'))
open('work/data.js','w').write('window.VOLBY='+s+';')
print(len(s)/1e6,'MB')
# kraj outlines (dissolved from municipalities)
from shapely.geometry import shape
from shapely.ops import unary_union
import collections
groups=collections.defaultdict(list)
for f in json.load(open('work/obce_raw.json')):
    kr=loc.get(f['kod'],('',''))[1]
    if kr: groups[kr].append(shape(f['geom']).buffer(0.0004))
lines=[]
for kr,gs in groups.items():
    u=unary_union(gs).buffer(-0.0004).simplify(0.0008)
    polys=list(u.geoms) if u.geom_type=='MultiPolygon' else [u]
    for p in polys:
        if p.area<1e-4: continue
        lines.append(enc_ring(list(p.exterior.coords)))
data['kraje']=lines
s=json.dumps(data,ensure_ascii=False,separators=(',',':'))
open('work/data.js','w').write('window.VOLBY='+s+';')
open('work/data.json','w').write(s)
print('with kraje',len(s)/1e6,'MB', len(lines),'rings')
