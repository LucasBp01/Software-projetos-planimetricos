from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A3,A4,landscape
from reportlab.lib.units import mm
from reportlab.lib.utils import simpleSplit
from model import calculate
import math

def num(x, digits=2):
    return f"{x:,.{digits}f}".translate(str.maketrans({",":".",".":","}))

def memorial(p,path):
    area,per,sides=calculate(p)
    c=canvas.Canvas(str(path),pagesize=A4)
    w,h=A4
    y=h-55
    page=1
    def footer():
        c.setFont("Helvetica",9)
        c.drawRightString(w-48,30,str(page))
    def newpage():
        nonlocal y,page
        footer()
        c.showPage()
        page+=1
        y=h-55
    def para(text,font="Times-Roman",size=12):
        nonlocal y
        for line in simpleSplit(text,font,size,w-110):
            if y<60:
                newpage()
            c.setFont(font,size)
            c.drawString(55,y,line)
            y-=size*1.4
        y-=8
    c.setFont("Times-Bold",16)
    c.drawCentredString(w/2,y,"MEMORIAL DESCRITIVO")
    y-=35
    para(f"Imóvel situado em {p.location or '[localização]'}, de propriedade de {p.owner or '[proprietário]'}"
         + (f", documento {p.document}" if p.document else "")
         + f", com área de {num(area)} m² e perímetro de {num(per)} m.")
    para(f"DESCRIÇÃO DO PERÍMETRO — {p.crs_label}","Times-Bold")
    for v in p.vertices:
        para(f"{v.name}   E = {v.e:.3f} m   N = {v.n:.3f} m")
    para("LIMITES E CONFRONTAÇÕES","Times-Bold")
    for s in sides:
        para(f"Do ponto {s['a'].name} segue ao ponto {s['b'].name}, com azimute de quadrícula {s['gms']}, "
             f"por uma distância de {num(s['distance'])} m, limitando-se com {s['a'].neighbor or '[confrontante a informar]'}.")
    para(f"Área total de {num(area)} m² e perímetro de {num(per)} m.")
    para(f"{p.location or '[local]'}, {p.date or '[data]'}.")
    para("________________________________________")
    para(f"{p.technician or 'Responsável técnico'}  {p.registration}")
    footer()
    c.save()

def plan(p,path):
    from sheet import draw_sheet
    area,per,sides=calculate(p)
    draw_sheet(p,path,area,per,sides,num)
