"""Exportação CAD em metros, preservando coordenadas UTM."""
import ezdxf
from model import calculate
from layout import resolve

def export_dxf(project,path):
    area,per,sides=calculate(project)
    _,scale=resolve(project)
    height=2.5*scale/1000
    doc=ezdxf.new("R2010",setup=True)
    doc.units=6
    for name,color in [("TERRENO",3),("VERTICES",1),("COTAS",2),("TEXTOS",7)]:
        doc.layers.new(name,dxfattribs={"color":color})
    doc.dimstyles.new("TOPO",dxfattribs={"dimtxt":height,"dimasz":height*.7,
                    "dimexe":height*.5,"dimexo":height*.3,"dimgap":height*.3,
                    "dimdec":2,"dimzin":0,"dimlfac":1})
    msp=doc.modelspace()
    points=[(v.e,v.n) for v in project.vertices]
    msp.add_lwpolyline(points,close=True,dxfattribs={"layer":"TERRENO"})
    for v in project.vertices:
        msp.add_point((v.e,v.n),dxfattribs={"layer":"VERTICES"})
        msp.add_text(v.name,dxfattribs={"layer":"TEXTOS","height":height}).set_placement(
            (v.e+height*.5,v.n+height*.5))
    signed=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(points,points[1:]+points[:1]))
    for side in sides:
        a,b=side["a"],side["b"]
        # DXF aligned dimensions use the left normal of the directed segment.
        offset=(-1 if signed>0 else 1)*height*2
        dim=msp.add_aligned_dim((a.e,a.n),(b.e,b.n),distance=offset,dimstyle="TOPO",
                                dxfattribs={"layer":"COTAS"})
        dim.render()
    x,y=min(v.e for v in project.vertices),min(v.n for v in project.vertices)-height*4
    for text in [project.title,project.crs_label,f"Área: {area:.2f} m² / Perímetro: {per:.2f} m"]:
        msp.add_text(text,dxfattribs={"layer":"TEXTOS","height":height}).set_placement((x,y))
        y-=height*1.5
    doc.set_modelspace_vport(height=max(max(v.n for v in project.vertices)-min(v.n for v in project.vertices),
                                       max(v.e for v in project.vertices)-min(v.e for v in project.vertices))*1.5,
                           center=((min(v.e for v in project.vertices)+max(v.e for v in project.vertices))/2,
                                   (min(v.n for v in project.vertices)+max(v.n for v in project.vertices))/2))
    doc.saveas(str(path))
