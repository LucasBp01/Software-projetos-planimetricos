"""Composição vetorial de plantas em formatos ISO A3 a A0."""
import math
import base64
import io
from reportlab.lib.units import mm
from reportlab.lib.utils import simpleSplit, ImageReader
from reportlab.pdfgen import canvas
from reportlab.pdfbase.pdfmetrics import stringWidth
from layout import SHEETS, drawing_box, resolve
from label_layout import place_dimensions
from sheet_blocks import validate_offsets, visible

def dimension_geometry(points, offset):
    signed=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(points,points[1:]+points[:1]))
    sign=1 if signed>0 else -1
    result=[]
    for a,b in zip(points,points[1:]+points[:1]):
        dx,dy=b[0]-a[0],b[1]-a[1]
        length=math.hypot(dx,dy)
        nx,ny=sign*dy/length,-sign*dx/length
        aa=(a[0]+nx*offset,a[1]+ny*offset)
        bb=(b[0]+nx*offset,b[1]+ny*offset)
        angle=math.degrees(math.atan2(dy,dx))
        if angle>90: angle-=180
        if angle < -90: angle+=180
        result.append((aa,bb,(nx,ny),angle))
    return result

def draw_dimensions(c,points,sides,number):
    c.setStrokeColorRGB(.28,.34,.40)
    c.setFillColorRGB(.12,.19,.25)
    c.setLineWidth(.45)
    geometry=dimension_geometry(points,5*mm)
    labels=[number(side["distance"])+" m" for side in sides]
    placements=place_dimensions(points,geometry,labels,[side["a"].name for side in sides])
    for i in range(len(points)):
        a,b,(nx,ny),angle,x,y,score=placements[i]
        p,q=points[i],points[(i+1)%len(points)]
        for original,end in [(p,a),(q,b)]:
            c.line(original[0]+nx*1.5*mm,original[1]+ny*1.5*mm,
                   end[0]+nx*1.5*mm,end[1]+ny*1.5*mm)
        c.line(*a,*b)
        for xx,yy in (a,b):
            c.line(xx-1.1*mm,yy-1.1*mm,xx+1.1*mm,yy+1.1*mm)
        c.saveState()
        c.translate(x,y)
        c.rotate(angle)
        c.setFont("Helvetica",8)
        c.drawCentredString(0,0,labels[i])
        c.restoreState()


def hatch(c,path,w,h):
    c.saveState()
    c.clipPath(path,stroke=0,fill=0)
    c.setStrokeColorRGB(.72,.78,.73)
    c.setLineWidth(.35)
    for x in range(-math.ceil(h),math.ceil(w),12):
        c.line(x,0,x+h,h)
    c.restoreState()

def draw_sheet(p,path,area,per,sides,number):
    validate_offsets(p)
    sheet,scale=resolve(p)
    w,h=(v*mm for v in SHEETS[sheet])
    c=canvas.Canvas(str(path),pagesize=(w,h))
    c.setTitle(p.title)
    c.setStrokeColorRGB(.18,.25,.28)
    c.setLineWidth(.8)
    c.rect(12*mm,12*mm,w-24*mm,h-24*mm)
    divider=w-190*mm
    c.line(divider,12*mm,divider,h-12*mm)
    c.setFont("Helvetica-Bold",13)
    c.drawString(20*mm,h-24*mm,"PLANTA PLANIMÉTRICA")
    c.setFont("Helvetica",9)
    c.drawString(20*mm,h-30*mm,p.crs_label)
    x0,y0,bw,bh=(v*mm for v in drawing_box(sheet))
    es=[v.e for v in p.vertices]
    ns=[v.n for v in p.vertices]
    cx=(min(es)+max(es))/2
    cy=(min(ns)+max(ns))/2
    k=1000*mm/scale
    pts=[(x0+bw/2+(v.e-cx)*k,y0+bh/2+(v.n-cy)*k) for v in p.vertices]
    shape=c.beginPath()
    shape.moveTo(*pts[0])
    for pt in pts[1:]: shape.lineTo(*pt)
    shape.close()
    c.setFillColorRGB(.96,.98,.95)
    if visible(p,"terrain"):
        c.drawPath(shape,fill=1,stroke=0)
    if p.show_hatch and visible(p,"hatch"):
        hatch(c,shape,w,h)
    c.setStrokeColorRGB(.13,.27,.18)
    c.setLineWidth(1.2)
    if visible(p,"terrain"):
        c.drawPath(shape,stroke=1,fill=0)
    if p.show_dimensions and visible(p,"dimensions"):
        draw_dimensions(c,pts,sides,number)
    if visible(p,"vertices"):
        c.setFillColorRGB(.12,.19,.25)
        c.setFont("Helvetica-Bold",9)
        for (x,y),v in zip(pts,p.vertices):
            c.circle(x,y,1.5,stroke=0,fill=1)
            c.drawString(x+3*mm,y+2*mm,v.name)
    if visible(p,"north"):
        x,y=divider-8*mm,h-39*mm
        c.drawCentredString(x,y+12*mm,"N")
        c.line(x,y,x,y+10*mm)
        c.line(x,y+10*mm,x-2*mm,y+6*mm)
        c.line(x,y+10*mm,x+2*mm,y+6*mm)
        c.setFont("Helvetica",9)
        c.drawString(20*mm,18*mm,f"Escala 1:{scale}  |  Norte de quadrícula")
    left,right=divider,w-12*mm
    def begin_block(key):
        c.saveState()
        dx,dy=p.sheet_offsets.get(key,(0,0))
        c.translate(dx*mm,dy*mm)
    def end_block():
        c.restoreState()
    table_top=h-22*mm
    if p.aerial_image and visible(p,"image"):
        begin_block("image")
        image=ImageReader(io.BytesIO(base64.b64decode(p.aerial_image)))
        c.drawImage(image,left+4*mm,h-82*mm,right-left-8*mm,60*mm,
                    preserveAspectRatio=True,anchor="c",mask="auto")
        c.setFont("Helvetica",8)
        c.drawString(left+4*mm,h-87*mm,"Imagem de localização")
        end_block()
        table_top=h-97*mm
    if visible(p,"table"):
        begin_block("table")
        c.setFont("Helvetica-Bold",11)
        c.drawString(left+4*mm,table_top,"QUADRO DE COORDENADAS")
        y=table_top-8*mm
        c.setFont("Helvetica",8)
        for offset,label in [(4,"Vértice"),(26,"E (m)"),(76,"N (m)")]:
            c.drawString(left+offset*mm,y,label)
        y-=6*mm
        for v in p.vertices[:8]:
            for offset,value in [(4,v.name),(26,f"{v.e:.3f}"),(76,f"{v.n:.3f}")]:
                c.drawString(left+offset*mm,y,value)
            y-=5*mm
        y-=4*mm
        c.line(left,y,right,y)
        y-=6*mm
        c.setFont("Helvetica-Bold",10)
        c.drawString(left+4*mm,y,"SEGMENTOS")
        y-=6*mm
        c.setFont("Helvetica",8)
        for s in sides[:8]:
            c.drawString(left+4*mm,y,f"{s['a'].name} - {s['b'].name}  |  {s['gms']}  |  {number(s['distance'])} m")
            y-=5*mm
        if len(sides)>8:
            c.drawString(left+4*mm,y,"Continuação no quadro anexo.")
        end_block()
    if visible(p,"stamp"):
        begin_block("stamp")
        top=84*mm
        c.line(left,top,right,top)
        c.setFont("Helvetica-Bold",11)
        c.drawString(left+4*mm,top-6*mm,"CARIMBO TÉCNICO")
        y=top-13*mm
        fields=[("Projeto",p.title),("Proprietário",p.owner),("Local",p.location),
                ("Área / perímetro",f"{number(area)} m² / {number(per)} m"),
                ("Responsável",f"{p.technician} {p.registration}"),("Escala / folha",f"1:{scale} / {sheet}"),
                ("Data",p.date)]
        for label,value in fields:
            c.setFont("Helvetica-Bold",8)
            c.drawString(left+4*mm,y,label)
            value=value.strip() or "-"
            size=8
            while size>6 and stringWidth(value,"Helvetica",size)>right-left-8*mm:
                size-=.25
            if stringWidth(value,"Helvetica",size)>right-left-8*mm:
                while value and stringWidth(value+"...","Helvetica",size)>right-left-8*mm:
                    value=value[:-1]
                value+="..."
            c.setFont("Helvetica",size)
            c.drawString(left+4*mm,y-3.5*mm,value)
            y-=9*mm
        end_block()
    if not visible(p,"table"):
        c.save()
        return
    c.showPage()
    def header():
        c.setFont("Helvetica-Bold",14)
        c.drawString(20*mm,h-20*mm,"Quadro completo de segmentos")
        c.setFont("Helvetica",9)
        c.drawString(20*mm,h-26*mm,p.crs_label)
        return h-36*mm
    y=header()
    for s in sides:
        lines=simpleSplit("Confrontante: "+(s["a"].neighbor or "A informar"),"Helvetica",9,w-45*mm)
        if y-(9+4*len(lines))*mm<15*mm:
            c.showPage()
            y=header()
        c.setFont("Helvetica-Bold",10)
        c.drawString(20*mm,y,f"{s['a'].name} - {s['b'].name}  |  E {s['a'].e:.3f}  N {s['a'].n:.3f}  |  {s['gms']}  |  {number(s['distance'])} m")
        y-=5*mm
        c.setFont("Helvetica",9)
        for line in lines:
            c.drawString(23*mm,y,line)
            y-=4*mm
        y-=4*mm
    c.save()
