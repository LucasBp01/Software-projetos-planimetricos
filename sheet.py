"""Composição vetorial da folha A3."""

import math

from reportlab.lib.pagesizes import A3, landscape

from reportlab.lib.units import mm

from reportlab.lib.utils import simpleSplit

from reportlab.pdfgen import canvas



def dimension_geometry(points, offset):

    signed=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(points,points[1:]+points[:1]))

    sign=1 if signed>0 else -1

    result=[]

    for a,b in zip(points,points[1:]+points[:1]):

        dx,dy=b[0]-a[0],b[1]-a[1]

        length=math.hypot(dx,dy)

        if not length:

            continue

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

    for i,(a,b,(nx,ny),angle) in enumerate(dimension_geometry(points,5*mm)):

        p,q=points[i],points[(i+1)%len(points)]

        for original,end in [(p,a),(q,b)]:

            c.line(original[0]+nx*1.5*mm,original[1]+ny*1.5*mm,

                   end[0]+nx*1.5*mm,end[1]+ny*1.5*mm)

        c.line(*a,*b)

        for x,y in (a,b):

            c.line(x-1.1*mm,y-1.1*mm,x+1.1*mm,y+1.1*mm)

        c.saveState()

        c.translate((a[0]+b[0])/2+nx*2*mm,(a[1]+b[1])/2+ny*2*mm)

        c.rotate(angle)

        c.setFont("Helvetica",8)

        c.drawCentredString(0,0,number(sides[i]["distance"])+" m")

        c.restoreState()



def hatch(c,path):

    c.saveState()

    c.clipPath(path,stroke=0,fill=0)

    c.setStrokeColorRGB(.72,.78,.73)

    c.setLineWidth(.35)

    for x in range(-900,1800,12):

        c.line(x,0,x+900,900)

    c.restoreState()



def draw_sheet(p,path,area,per,sides,number):

    w,h=landscape(A3)

    c=canvas.Canvas(str(path),pagesize=(w,h))

    c.setTitle(p.title)

    c.setStrokeColorRGB(.18,.25,.28)

    c.setLineWidth(.8)

    c.rect(12*mm,12*mm,w-24*mm,h-24*mm)

    c.line(230*mm,12*mm,230*mm,h-12*mm)

    c.setFont("Helvetica-Bold",13)

    c.drawString(20*mm,h-24*mm,"PLANTA PLANIMÉTRICA")

    c.setFont("Helvetica",9)

    c.drawString(20*mm,h-30*mm,p.crs_label)

    x0,y0,bw,bh=20*mm,30*mm,202*mm,222*mm

    es=[v.e for v in p.vertices]

    ns=[v.n for v in p.vertices]

    required=max((max(es)-min(es))/(bw/mm-24),(max(ns)-min(ns))/(bh/mm-24))*1000

    scales=(100,200,250,500,750,1000,1500,2000,2500,5000,10000,25000,50000)

    scale=next((s for s in scales if s>=required),math.ceil(required/10000)*10000)

    if p.plan_scale:
        if p.plan_scale < required:
            raise ValueError("A escala escolhida não cabe na folha. Use denominador maior ou automático.")
        scale=p.plan_scale
    k=1000*mm/scale

    cx=(min(es)+max(es))/2

    cy=(min(ns)+max(ns))/2

    pts=[(x0+bw/2+(v.e-cx)*k,y0+bh/2+(v.n-cy)*k) for v in p.vertices]

    shape=c.beginPath()

    shape.moveTo(*pts[0])

    for pt in pts[1:]: shape.lineTo(*pt)

    shape.close()

    c.setFillColorRGB(.96,.98,.95)

    c.drawPath(shape,fill=1,stroke=0)

    if p.show_hatch:
        hatch(c,shape)

    c.setStrokeColorRGB(.13,.27,.18)

    c.setLineWidth(1.2)

    c.drawPath(shape,stroke=1,fill=0)

    if p.show_dimensions:
        draw_dimensions(c,pts,sides,number)

    c.setFillColorRGB(.12,.19,.25)

    c.setFont("Helvetica-Bold",9)

    for (x,y),v in zip(pts,p.vertices):

        c.circle(x,y,1.5,stroke=0,fill=1)

        c.drawString(x+3*mm,y+2*mm,v.name)

    x,y=214*mm,258*mm

    c.drawCentredString(x,y+12*mm,"N")

    c.line(x,y,x,y+10*mm)

    c.line(x,y+10*mm,x-2*mm,y+6*mm)

    c.line(x,y+10*mm,x+2*mm,y+6*mm)

    c.setFont("Helvetica",9)

    c.drawString(20*mm,18*mm,f"Escala 1:{scale}  |  Norte de quadrícula")

    # Right column with a fixed title block and a compact schedule.

    left,right=230*mm,w-12*mm

    c.setFont("Helvetica-Bold",11)

    table_top=h-22*mm
    if p.aerial_image:
        import base64, io
        from reportlab.lib.utils import ImageReader
        image=ImageReader(io.BytesIO(base64.b64decode(p.aerial_image)))
        c.drawImage(image,left+4*mm,h-82*mm,right-left-8*mm,60*mm,
                    preserveAspectRatio=True,anchor="c",mask="auto")
        c.setFont("Helvetica",8)
        c.drawString(left+4*mm,h-87*mm,"Imagem de localização")
        table_top=h-97*mm
    c.setFont("Helvetica-Bold",11)
    c.drawString(left+4*mm,table_top,"QUADRO DE COORDENADAS")

    y=table_top-8*mm

    c.setFont("Helvetica",8)

    c.drawString(left+4*mm,y,"Vértice")

    c.drawString(left+26*mm,y,"E (m)")

    c.drawString(left+76*mm,y,"N (m)")

    y-=6*mm

    for v in p.vertices[:8]:

        c.drawString(left+4*mm,y,v.name)

        c.drawString(left+26*mm,y,f"{v.e:.3f}")

        c.drawString(left+76*mm,y,f"{v.n:.3f}")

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

    top=84*mm

    c.line(left,top,right,top)

    c.setFont("Helvetica-Bold",11)

    c.drawString(left+4*mm,top-6*mm,"CARIMBO TÉCNICO")

    y=top-13*mm

    fields=[("Projeto",p.title),("Proprietário",p.owner),("Local",p.location),

            ("Área / perímetro",f"{number(area)} m² / {number(per)} m"),

            ("Responsável",f"{p.technician} {p.registration}"),("Escala / folha",f"1:{scale} / A3"),

            ("Data",p.date)]

    for label,value in fields:

        c.setFont("Helvetica-Bold",8)

        c.drawString(left+4*mm,y,label)

        c.setFont("Helvetica",8)

        value=value.strip() or "-"

        from reportlab.pdfbase.pdfmetrics import stringWidth

        size=8

        while size>6 and stringWidth(value,"Helvetica",size)>right-left-8*mm:

            size-=0.25

        if stringWidth(value,"Helvetica",size)>right-left-8*mm:

            while value and stringWidth(value+"...","Helvetica",size)>right-left-8*mm:

                value=value[:-1]

            value+="..."

        c.setFont("Helvetica",size)

        c.drawString(left+4*mm,y-3.5*mm,value)

        y-=9*mm

    c.showPage()

    # Flow the full schedule across pages with wrapped confrontations.

    y=0

    def header():

        nonlocal y

        c.setFont("Helvetica-Bold",14)

        c.drawString(20*mm,h-20*mm,"Quadro completo de segmentos")

        c.setFont("Helvetica",9)

        c.drawString(20*mm,h-26*mm,p.crs_label)

        y=h-36*mm

    header()

    for s in sides:

        lines=simpleSplit("Confrontante: "+(s["a"].neighbor or "A informar"),"Helvetica",9,w-45*mm)

        needed=(9+4*len(lines))*mm

        if y-needed<15*mm:

            c.showPage()

            header()

        c.setFont("Helvetica-Bold",10)

        c.drawString(20*mm,y,f"{s['a'].name} - {s['b'].name}  |  E {s['a'].e:.3f}  N {s['a'].n:.3f}  |  {s['gms']}  |  {number(s['distance'])} m")

        y-=5*mm

        c.setFont("Helvetica",9)

        for line in lines:

            c.drawString(23*mm,y,line)

            y-=4*mm

        y-=4*mm

    c.save()

