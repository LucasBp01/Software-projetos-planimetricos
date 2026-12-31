from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A3,A4,landscape
from reportlab.lib.units import mm
from reportlab.lib.utils import simpleSplit
from model import calculate
import math
from words import distance_words, area_words

def num(x, digits=2):
    return f"{x:,.{digits}f}".translate(str.maketrans({",":".",".":","}))

def memorial_fingerprint(p):
    import hashlib, json
    from dataclasses import asdict
    data={key:getattr(p,key) for key in ("title","owner","document","location","technician",
                                        "registration","date","zone","hemisphere")}
    data["vertices"]=[asdict(v) for v in p.vertices]
    return hashlib.sha256(json.dumps(data,ensure_ascii=False,sort_keys=True).encode("utf-8")).hexdigest()

def memorial_stale(p):
    return bool(p.memorial_edit and p.memorial_fingerprint!=memorial_fingerprint(p))

def memorial_sections(p,generated=False):
    if not generated and p.memorial_edit and not memorial_stale(p):
        return [(item["text"],item["heading"]) for item in p.memorial_edit]
    return generated_sections(p)

def generated_sections(p):
    area,per,sides=calculate(p)
    sections=[]
    def add(text,heading=False):
        sections.append((text,heading))
    add("MEMORIAL DESCRITIVO",True)
    add(f"Imóvel situado em {p.location or '[localização]'}, de propriedade de {p.owner or '[proprietário]'}"
        + (f", documento {p.document}" if p.document else "")
        + f", com área de {num(area)} m² ({area_words(area)}) e perímetro de {num(per)} m ({distance_words(per)}).")
    add(f"DESCRIÇÃO DO PERÍMETRO - {p.crs_label}",True)
    for v in p.vertices:
        add(f"{v.name}   E = {v.e:.3f} m   N = {v.n:.3f} m")
    add("LIMITES E CONFRONTAÇÕES",True)
    for s in sides:
        add(f"Do ponto {s['a'].name} segue ao ponto {s['b'].name}, com azimute de quadrícula {s['gms']}, "
            f"por uma distância de {num(s['distance'])} m ({distance_words(s['distance'])}), "
            f"limitando-se com {s['a'].neighbor or '[confrontante a informar]'}.")
    add(f"Área total de {num(area)} m² ({area_words(area)}) e perímetro de {num(per)} m ({distance_words(per)}).")
    add(f"{p.location or '[local]'}, {p.date or '[data]'}.")
    add("________________________________________")
    add(f"{p.technician or 'Responsável técnico'}  {p.registration}")
    return sections

def memorial(p,path):
    c=canvas.Canvas(str(path),pagesize=A4)
    w,h=A4
    y=h-55
    page=1
    def footer():
        c.setFont("Helvetica",9)
        c.drawRightString(w-48,30,str(page))
    for text,heading in memorial_sections(p):
        font="Times-Bold" if heading else "Times-Roman"
        size=14 if text=="MEMORIAL DESCRITIVO" else 12
        for line in simpleSplit(text,font,size,w-110):
            if y<60:
                footer()
                c.showPage()
                page+=1
                y=h-55
            c.setFont(font,size)
            if text=="MEMORIAL DESCRITIVO":
                c.drawCentredString(w/2,y,line)
            else:
                c.drawString(55,y,line)
            y-=size*1.4
        y-=8
    footer()
    c.save()

def plan(p,path):
    from sheet import draw_sheet
    area,per,sides=calculate(p)
    draw_sheet(p,path,area,per,sides,num)
