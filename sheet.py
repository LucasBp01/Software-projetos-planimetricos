"""Composição vetorial de plantas em formatos ISO A3 a A0."""
import math
import base64
import io
from reportlab.lib.units import mm
from reportlab.lib.utils import simpleSplit, ImageReader
from reportlab.pdfgen import canvas
from reportlab.pdfbase.pdfmetrics import stringWidth
from layout import SHEETS, drawing_box, resolve, sheet_factor, table_top_mm
from label_layout import place_dimensions
from sheet_blocks import validate_offsets, visible
from visual_style import schedule, stamp, interior_label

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
    c.setStrokeColorRGB(.76,.34,.12)
    c.setFillColorRGB(.32,.16,.06)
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
    c.setStrokeColorRGB(.72,.72,.72)
    c.setLineWidth(.35)
    for x in range(-math.ceil(h),math.ceil(w),32):
        c.line(x,0,x+h,h)
    c.restoreState()

def draw_sheet(p,path,area,per,sides,number):
    validate_offsets(p)
    sheet,scale=resolve(p)
    w,h=(v*mm for v in SHEETS[sheet])
    c=canvas.Canvas(str(path),pagesize=(w,h))
    f=sheet_factor(sheet)
    c.scale(f,f)
    w,h=w/f,h/f
    c.setTitle(p.title)
    c.setStrokeColorRGB(.18,.25,.28)
    # NBR 16752:2020, Tabela 4, formatos A0 a A3.
    c.setLineWidth(1.0 if sheet in ("A0","A1") else .7)
    c.rect(20*mm/f,10*mm/f,w-30*mm/f,h-20*mm/f)
    divider=w-190*mm
    c.setLineWidth(.5)
    c.line(divider,10*mm/f,divider,h-10*mm/f)
    x0,y0,bw,bh=(v*mm/f for v in drawing_box(sheet))
    es=[v.e for v in p.vertices]
    ns=[v.n for v in p.vertices]
    cx=(min(es)+max(es))/2
    cy=(min(ns)+max(ns))/2
    k=1000*mm/(scale*f)
    pts=[(x0+bw/2+(v.e-cx)*k,y0+bh/2+(v.n-cy)*k) for v in p.vertices]
    shape=c.beginPath()
    shape.moveTo(*pts[0])
    for pt in pts[1:]: shape.lineTo(*pt)
    shape.close()
    c.setFillColorRGB(1,1,1)
    if visible(p,"terrain"):
        c.drawPath(shape,fill=1,stroke=0)
    if p.show_hatch and visible(p,"hatch"):
        hatch(c,shape,w,h)
    c.setStrokeColorRGB(.12,.15,.16)
    c.setLineWidth(1.2)
    if visible(p,"terrain"):
        c.drawPath(shape,stroke=1,fill=0)
    if p.show_dimensions and visible(p,"dimensions"):
        draw_dimensions(c,pts,sides,number)
    if visible(p,"terrain"):
        interior_label(c,pts,p,area,per,number)
    if visible(p,"vertices"):
        c.setFont("Helvetica-Bold",9)
        centroid=(sum(x for x,y in pts)/len(pts),sum(y for x,y in pts)/len(pts))
        for (x,y),v in zip(pts,p.vertices):
            dx,dy=x-centroid[0],y-centroid[1]
            length=math.hypot(dx,dy) or 1
            lx,ly=x+dx/length*7*mm,y+dy/length*7*mm
            c.setStrokeColorRGB(.16,.22,.26)
            c.setFillColorRGB(1,1,1)
            radius=max(4*mm,stringWidth(v.name,"Helvetica-Bold",9)/2+1.5*mm)
            c.line(x,y,lx,ly)
            c.circle(lx,ly,radius,stroke=1,fill=1)
            c.setFillColorRGB(.12,.18,.22)
            c.drawCentredString(lx,ly-3,v.name)
            c.circle(x,y,1.5,stroke=0,fill=1)
    c.setFillColorRGB(.12,.18,.22)
    c.setFont("Helvetica-Bold",13)
    c.drawString(25*mm,36*mm,"PROJETO PLANIMÉTRICO")
    if visible(p,"north"):
        x=min(divider-10*mm,max(pt[0] for pt in pts)+15*mm)
        y=min(h-30*mm,max(pt[1] for pt in pts)+12*mm)
        c.setStrokeColorRGB(.12,.18,.22)
        c.setFillColorRGB(.12,.18,.22)
        c.setLineWidth(.8)
        c.setFont("Helvetica-Bold",12)
        c.drawCentredString(x,y+15*mm,"N")
        arrow=c.beginPath()
        arrow.moveTo(x,y+12*mm)
        arrow.lineTo(x-3.5*mm,y)
        arrow.lineTo(x,y+3*mm)
        arrow.close()
        c.drawPath(arrow,fill=1,stroke=1)
        arrow=c.beginPath()
        arrow.moveTo(x,y+12*mm)
        arrow.lineTo(x+3.5*mm,y)
        arrow.lineTo(x,y+3*mm)
        arrow.close()
        c.setFillColorRGB(1,1,1)
        c.drawPath(arrow,fill=1,stroke=1)
        c.setFillColorRGB(.15,.20,.23)
        c.setFont("Helvetica",9)
        c.drawString(25*mm,22*mm,f"Escala 1:{scale}")
        length=20*mm
        for i in range(4):
            c.setFillColorRGB(*((.15,.20,.23) if i%2==0 else (1,1,1)))
            c.rect(25*mm+i*length/4,17*mm,length/4,2*mm,stroke=1,fill=1)
        c.setFillColorRGB(.15,.20,.23)
        c.setFont("Helvetica",6)
        c.drawString(46*mm,17*mm,f"{scale*0.02:g} m")
    left,right=divider,w-10*mm/f
    def begin_block(key):
        c.saveState()
        dx,dy=p.sheet_offsets.get(key,(0,0))
        c.translate(dx*mm/f,dy*mm/f)
    def end_block():
        c.restoreState()
    table_top=table_top_mm(sheet,bool(p.aerial_image and visible(p,"image")),len(p.vertices))*mm/f
    if p.aerial_image and visible(p,"image"):
        begin_block("image")
        image=ImageReader(io.BytesIO(base64.b64decode(p.aerial_image)))
        c.drawImage(image,left+4*mm,h-112*mm,right-left-8*mm,96*mm,
                    preserveAspectRatio=True,anchor="c",mask="auto")
        c.setFont("Helvetica",8)
        end_block()
        table_top=table_top_mm(sheet,True,len(p.vertices))*mm/f
    if visible(p,"table"):
        begin_block("table")
        schedule(c,left+2*mm,table_top,right-left-2*mm,p.vertices,sides,number,p.crs_label)
        end_block()
    if visible(p,"stamp"):
        begin_block("stamp")
        stamp(c,left,10*mm/f,right-left,(96-10/f)*mm,p,area,per,scale,sheet,number)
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
