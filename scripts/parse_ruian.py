import sys, json, xml.etree.ElementTree as ET
from pyproj import Transformer
from shapely.geometry import Polygon, MultiPolygon, mapping
from shapely.ops import transform
src, out = sys.argv[1], sys.argv[2]
NS = {'gml':'http://www.opengis.net/gml/3.2'}
tr = Transformer.from_crs(5514, 4326, always_xy=True)
def ring(el):
    v = list(map(float, el.find('.//gml:posList', NS).text.split()))
    return list(zip(v[0::2], v[1::2]))
feats = []; tags=set(); npts=0
for ev, el in ET.iterparse(src, events=('end',)):
    tag = el.tag.split('}')[1]
    if tag == 'Obec' and el.get('{http://www.opengis.net/gml/3.2}id') and el.find('{*}Kod') is not None and el.find('{*}Geometrie') is not None:
        kod = el.find('{*}Kod').text; nazev = el.find('{*}Nazev').text
        ok = el.find('{*}Okres/{*}Kod'); okres = ok.text if ok is not None else ''
        geom = el.find('{*}Geometrie')
        for g in geom: tags.add(g.tag.split('}')[1])
        gh = geom.find('{*}GeneralizovaneHranice3')
        polys = []
        for p in gh.iter('{http://www.opengis.net/gml/3.2}Polygon'):
            ext = ring(p.find('gml:exterior', NS))
            ints = [ring(i) for i in p.findall('gml:interior', NS)]
            polys.append(Polygon(ext, ints))
        mp = MultiPolygon(polys)
        mp = mp.simplify(25, preserve_topology=True)
        mp = transform(lambda x, y: tr.transform(x, y), mp)
        npts += len(mp.wkt)
        feats.append({'kod': kod, 'nazev': nazev, 'okres': okres, 'geom': mapping(mp)})
        el.clear()
    elif tag in ('Obce',):
        el.clear()
print(len(feats), tags, file=sys.stderr)
json.dump(feats, open(out,'w'), ensure_ascii=False)
