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
    area,per,sides=calculate(p)
    w,h=landscape(A3)
    c=canvas.Canvas(str(path),pagesize=(w,h))
    c.setTitle(p.title)
    c.setLineWidth(0.6)
    c.rect(12*mm,12*mm,w-24*mm,h-24*mm)
    # Left panel is reserved for the scaled drawing.
    x0,y0,bw,bh=20*mm,25*mm,205*mm,238*mm
    es=[v.e for v in p.vertices]; ns=[v.n for v in p.vertices]
    dx=max(es)-min(es); dy=max(ns)-min(ns)
    required=max(dx/(bw/mm-20),dy/(bh/mm-20))*1000
    scale=next((s for s in (100,200,250,500,750,1000,1500,2000,2500,5000,10000,25000,50000) if s>=required),None)
    if scale is None:
        scale=math.ceil(required/10000)*10000
    k=1000*mm/scale
    ox=x0+bw/2-(min(es)+max(es))/2*k
    oy=y0+bh/2-(min(ns)+max(ns))/2*k
    pts=[(ox+v.e*k,oy+v.n*k) for v in p.vertices]
    pathobj=c.beginPath()
    pathobj.moveTo(*pts[0])
    for xy in pts[1:]:
        pathobj.lineTo(*xy)
    pathobj.close()
    c.setFillColorRGB(.90,.94,.88)
    c.setStrokeColorRGB(.13,.27,.18)
    c.setLineWidth(1.2)
    c.drawPath(pathobj,stroke=1,fill=1)
    c.setFillColorRGB(0,0,0)
    c.setFont("Helvetica",9)
    for (x,y),v in zip(pts,p.vertices):
        c.circle(x,y,2,fill=1)
        c.drawString(x+4,y+5,v.name)
    for i,s in enumerate(sides):
        a,b=pts[i],pts[(i+1)%len(pts)]
        c.drawCentredString((a[0]+b[0])/2,(a[1]+b[1])/2-11,num(s["distance"])+" m")
    c.drawString(22*mm,272*mm,"N")
    c.line(23*mm,260*mm,23*mm,269*mm)
    c.line(23*mm,269*mm,21*mm,266*mm)
    c.line(23*mm,269*mm,25*mm,266*mm)
    c.setFont("Helvetica",10)
    c.drawString(22*mm,18*mm,f"Escala 1:{scale}  |  {p.crs_label}")
    x=235*mm
    top=270*mm
    c.setFont("Helvetica-Bold",12)
    c.drawString(x,top,"QUADRO DE COORDENADAS")
    c.setFont("Helvetica",9)
    y=top-20
    c.drawString(x,y,"Vértice       E (m)                  N (m)")
    y-=15
    for v in p.vertices[:8]:
        c.drawString(x,y,f"{v.name}       {v.e:.3f}       {v.n:.3f}")
        y-=13
    if len(p.vertices)>8:
        c.drawString(x,y,"Lista completa na folha seguinte.")
    y-=12
    c.setFont("Helvetica-Bold",10)
    c.drawString(x,y,"SEGMENTOS")
    y-=15
    for s in sides[:8]:
        c.setFont("Helvetica",8)
        c.drawString(x,y,f"{s['a'].name} - {s['b'].name}    {s['gms']}    {num(s['distance'])} m")
        y-=12
    c.setFont("Helvetica-Bold",11)
    c.drawString(x,65*mm,"PROJETO PLANIMÉTRICO")
    c.setFont("Helvetica",10)
    for i,line in enumerate([p.owner,p.location,f"Área: {num(area)} m²   Perímetro: {num(per)} m",
                             f"Responsável: {p.technician} {p.registration}",p.date]):
        for j,part in enumerate(simpleSplit(line or " ","Helvetica",10,165*mm)[:2]):
            c.drawString(x,55*mm-i*22-j*10,part)
    c.showPage()
    # Full schedule remains available regardless of sheet capacity.
    for start in range(0,len(sides),22):
        c.setFont("Helvetica-Bold",14)
        c.drawString(25*mm,h-25*mm,"Quadro completo de segmentos")
        y=h-38*mm
        for s in sides[start:start+22]:
            c.setFont("Helvetica",10)
            c.drawString(25*mm,y,f"{s['a'].name} - {s['b'].name}   |   E {s['a'].e:.3f}   N {s['a'].n:.3f}   |   {s['gms']}   |   {num(s['distance'])} m")
            y-=10*mm
            for line in simpleSplit("Confrontante: "+(s["a"].neighbor or "A informar"),"Helvetica",9,w-50*mm):
                c.drawString(30*mm,y,line)
                y-=4*mm
            y-=4*mm
            if y<20*mm:
                c.showPage()
                y=h-25*mm
        c.showPage()
    c.save()
