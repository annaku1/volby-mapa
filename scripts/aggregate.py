import csv, json, collections, sys
DL='dl/'
D=DL+'PS2025data20251005_csv/csv_od/'; C=DL+'PS2025ciselniky20251005_csv/csv_od/'
coco={r['OBEC']:r for r in csv.DictReader(open(C+'pscoco.csv'))}
geo={f['kod']:f for f in json.load(open('work/obce_raw.json'))}
def key(o): return coco[o]['OBEC_PREZ'] if o in coco else o
agg=collections.defaultdict(lambda: {'vol':0,'obal':0,'odevz':0,'plat':0,'p':collections.Counter()})
for r in csv.DictReader(open(D+'pst4.csv')):
    a=agg[key(r['OBEC'])]
    a['vol']+=int(r['VOL_SEZNAM']); a['obal']+=int(r['VYD_OBALKY']); a['odevz']+=int(r['ODEVZ_OBAL']); a['plat']+=int(r['PL_HL_CELK'])
for r in csv.DictReader(open(D+'pst4p.csv')):
    agg[key(r['OBEC'])]['p'][int(r['KSTRANA'])]+=int(r['POC_HLASU'])
nat=collections.Counter(); tv=to=tp=0
for k,a in agg.items():
    nat.update(a['p']); tv+=a['vol']; to+=a['obal']; tp+=a['plat']
    assert sum(a['p'].values())==a['plat'], k
print('voters',tv,'turnout %.2f'%(100*to/tv),'valid',tp)
parties={int(r['KSTRANA']):r for r in csv.DictReader(open(DL+'PS2025reg20251005_csv/csv_od/psrkl.csv'))}
for k,v in nat.most_common(10): print(k,parties[k]['ZKRATKAK8'],'%.2f'%(100*v/tp))
missing=[(k,coco.get(k,{}).get('NAZEVOBCE'),agg[k]['vol']) for k in agg if k not in geo]
print('results without geometry:',missing)
print('geometry without results:',[(k,geo[k]['nazev']) for k in geo if k not in agg])
json.dump({k:{'vol':a['vol'],'obal':a['obal'],'plat':a['plat'],'p':dict(a['p'])} for k,a in agg.items()},open('work/agg.json','w'))
