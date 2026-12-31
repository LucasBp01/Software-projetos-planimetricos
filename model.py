import math
from dataclasses import dataclass, field, asdict
import json
from pathlib import Path

@dataclass
class Vertex:
    name: str
    e: float
    n: float
    neighbor: str = ""

@dataclass
class Project:
    title: str = "Levantamento planimétrico"
    owner: str = ""
    document: str = ""
    location: str = ""
    technician: str = ""
    registration: str = ""
    date: str = ""
    zone: int = 24
    hemisphere: str = "S"
    vertices: list = field(default_factory=list)
    aerial_image: str = ""
    show_hatch: bool = True
    show_dimensions: bool = True
    plan_scale: int = 0
    sheet_size: str = "auto"
    memorial_edit: list = field(default_factory=list)
    memorial_fingerprint: str = ""
    sheet_offsets: dict = field(default_factory=dict)
    layer_visibility: dict = field(default_factory=dict)

    @property
    def epsg(self):
        return (31960 if self.hemisphere == "S" else 0) + self.zone if self.hemisphere == "S" and 18 <= self.zone <= 25 else None

    @property
    def crs_label(self):
        return f"SIRGAS 2000 / UTM {self.zone}{self.hemisphere}"

    def save(self, path):
        Path(path).write_text(json.dumps(asdict(self), ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path):
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        data["vertices"] = [Vertex(**v) for v in data["vertices"]]
        return cls(**data)

def sample():
    coords = [(208088.618,9635678.795),(208090,9635656),(208024,9635651),
              (208021,9635693),(208056,9635695),(208059,9635677)]
    return Project(owner="Proprietário de exemplo", location="Localidade de exemplo",
                   vertices=[Vertex(f"P{i+1}",e,n,"Confrontante a informar") for i,(e,n) in enumerate(coords)])

def gms(angle):
    seconds = round((angle % 360) * 3600)
    seconds %= 360 * 3600
    d, rem = divmod(seconds,3600)
    m, s = divmod(rem,60)
    return f"{d:03d}°{m:02d}'{s:02d}″"

def calculate(project):
    v = project.vertices
    if len(v) < 3:
        raise ValueError("Informe pelo menos três vértices.")
    if not 1 <= project.zone <= 60 or project.hemisphere not in ("N","S"):
        raise ValueError("Fuso ou hemisfério inválido.")
    if len({p.name for p in v}) != len(v) or any(not p.name.strip() for p in v):
        raise ValueError("Os códigos dos vértices devem ser únicos e preenchidos.")
    if any(not math.isfinite(x) for p in v for x in (p.e,p.n)):
        raise ValueError("Coordenadas devem ser finitas.")
    if len({(p.e,p.n) for p in v}) != len(v):
        raise ValueError("Há coordenadas repetidas.")
    # Test non-adjacent edges for intersection, including collinear contact.
    def cross(a,b,c):
        return (b.e-a.e)*(c.n-a.n)-(b.n-a.n)*(c.e-a.e)
    def on(a,b,c):
        return min(a.e,b.e)<=c.e<=max(a.e,b.e) and min(a.n,b.n)<=c.n<=max(a.n,b.n)
    def intersects(a,b,c,d):
        x,y,z,w = cross(a,b,c),cross(a,b,d),cross(c,d,a),cross(c,d,b)
        return (x*y<0 and z*w<0) or (x==0 and on(a,b,c)) or (y==0 and on(a,b,d)) or (z==0 and on(c,d,a)) or (w==0 and on(c,d,b))
    for i,a in enumerate(v):
        for j in range(i+1,len(v)):
            if j == i+1 or (i==0 and j==len(v)-1):
                continue
            if intersects(a,v[(i+1)%len(v)],v[j],v[(j+1)%len(v)]):
                raise ValueError("O contorno apresenta cruzamento ou contato entre lados não adjacentes.")
    origin = v[0]
    area = abs(sum((a.e-origin.e)*(b.n-origin.n)-(b.e-origin.e)*(a.n-origin.n)
                   for a,b in zip(v,v[1:]+v[:1])))/2
    if area <= 0:
        raise ValueError("Área nula.")
    sides = []
    for a,b in zip(v,v[1:]+v[:1]):
        de,dn = b.e-a.e,b.n-a.n
        angle = math.degrees(math.atan2(de,dn)) % 360
        sides.append(dict(a=a,b=b,distance=math.hypot(de,dn),angle=angle, gms=gms(angle)))
    return area, sum(s["distance"] for s in sides), sides
