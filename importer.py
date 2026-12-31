import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from pyproj import Transformer

def read_kml(path):
    if Path(path).suffix.lower() == ".kmz":
        with zipfile.ZipFile(path) as z:
            names = [n for n in z.namelist() if n.lower().endswith(".kml")]
            if not names:
                raise ValueError("KMZ sem KML.")
            name = next((n for n in names if n.lower()=="doc.kml"),names[0])
            content = z.read(name)
    elif Path(path).suffix.lower()==".kml":
        content = Path(path).read_bytes()
    else:
        raise ValueError("Selecione KML ou KMZ.")
    root = ET.fromstring(content)
    ns = {"k":"http://www.opengis.net/kml/2.2"}
    features = []
    for pm in root.findall(".//k:Placemark",ns):
        if pm.findall(".//k:Polygon/k:innerBoundaryIs",ns):
            raise ValueError("Polígonos com furos ainda não são suportados.")
        if pm.findall(".//k:MultiGeometry",ns):
            raise ValueError("Geometrias compostas ainda não são suportadas.")
        for ring in pm.findall(".//k:Polygon/k:outerBoundaryIs/k:LinearRing/k:coordinates",ns):
            points = [tuple(map(float,t.split(",")[:2])) for t in (ring.text or "").split()]
            if len(points)>1 and points[0]==points[-1]:
                points.pop()
            if len(points)>=3:
                features.append((pm.findtext("k:name","Polígono",ns),points))
    if not features:
        raise ValueError("Nenhum polígono externo encontrado.")
    return features

def project_points(points):
    lon,lat = points[0]
    zone = min(60,int((lon+180)//6)+1)
    if not (18<=zone<=25 and all(-80<=y<0 and -180<=x<=180 for x,y in points)):
        raise ValueError("Esta versão aceita fusos 18 a 25 no hemisfério Sul.")
    if any(min(60,int((x+180)//6)+1)!=zone for x,y in points):
        raise ValueError("O polígono atravessa fusos. Revise a projeção antes de importar.")
    transform = Transformer.from_crs(4326,31960+zone,always_xy=True)
    return zone,[transform.transform(x,y) for x,y in points]
