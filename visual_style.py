"""Composição dos quadros e identificação na planta."""
import math
from reportlab.lib.units import mm
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase.pdfmetrics import stringWidth

def fit_lines(value,width,font="Helvetica",size=8,max_lines=2):
    lines=simpleSplit(value or "-",font,size,width) or ["-"]
    if len(lines)>max_lines:
        lines=lines[:max_lines]
        while lines[-1] and stringWidth(lines[-1]+"...",font,size)>width:
            lines[-1]=lines[-1][:-1]
        lines[-1]+="..."
    return lines

def schedule(c,left,top,width,vertices,sides,number):
    widths=[12,24,28,12,25,18,59]
    factor=width/sum(widths)
    xs=[left]
    for w in widths: xs.append(xs[-1]+w*factor)
    title_h,head_h,row_h=7*mm,7*mm,9*mm
    rows=min(8,len(vertices))
    bottom=top-title_h-head_h-rows*row_h
    c.setStrokeColorRGB(.20,.25,.28)
    c.setLineWidth(.55)
    c.setFillColorRGB(.92,.94,.95)
    c.rect(left,top-title_h,width,title_h,fill=1,stroke=0)
    for row in range(rows):
        if row%2==0:
            c.setFillColorRGB(.97,.975,.98)
            c.rect(left,top-title_h-head_h-(row+1)*row_h,width,row_h,fill=1,stroke=0)
    c.rect(left,bottom,width,top-bottom,fill=0,stroke=1)
    c.setFillColorRGB(0,0,0)
    c.setFont("Helvetica-Bold",9)
    c.drawCentredString(left+width/2,top-4.8*mm,"COORDENADAS E SEGMENTOS")
    y=top-title_h
    c.line(left,y,left+width,y)
    for x in xs[1:-1]: c.line(x,y,x,bottom)
    c.setFont("Helvetica-Bold",6.5)
    for i,label in enumerate(["Ponto","E (m)","N (m)","Vante","Azimute","Dist. (m)","Confrontante"]):
        c.drawCentredString((xs[i]+xs[i+1])/2,y-4.5*mm,label)
    y-=head_h
    c.line(left,y,left+width,y)
    for s in sides[:8]:
        values=[s["a"].name,f"{s['a'].e:.3f}",f"{s['a'].n:.3f}",s["b"].name,
                s["gms"],number(s["distance"]),s["a"].neighbor or "A informar"]
        c.setFont("Helvetica",7)
        for i,value in enumerate(values):
            if i==6:
                lines=fit_lines(value,xs[i+1]-xs[i]-2*mm,size=7)
                for j,line in enumerate(lines):
                    c.drawString(xs[i]+mm,y-(3.8+j*3)*mm,line)
            else:
                c.drawCentredString((xs[i]+xs[i+1])/2,y-5.5*mm,value)
        y-=row_h
        c.line(left,y,left+width,y)
    if len(sides)>8:
        c.setFont("Helvetica-Oblique",7)
        c.drawString(left,y-4*mm,"Continuação no quadro anexo.")

def stamp(c,left,bottom,width,height,p,area,per,scale,sheet,number):
    top=bottom+height
    c.setStrokeColorRGB(.20,.25,.28)
    c.setLineWidth(.7)
    c.rect(left,bottom,width,height)
    c.setFillColorRGB(.92,.94,.95)
    c.rect(left,top-8*mm,width,8*mm,fill=1,stroke=0)
    c.setFillColorRGB(0,0,0)
    c.setFont("Helvetica-Bold",11)
    c.drawCentredString(left+width/2,top-5.5*mm,"PROJETO PLANIMÉTRICO")
    rows=[[( "PROJETO",p.title)], [("PROPRIETÁRIO",p.owner)], [("LOCAL",p.location)],
          [("ÁREA",number(area)+" m²"),("PERÍMETRO",number(per)+" m")],
          [("RESPONSÁVEL TÉCNICO",(p.technician+" "+p.registration).strip())],
          [("ESCALA",f"1:{scale}"),("FOLHA",sheet),("DATA",p.date)]]
    y=top-8*mm
    row_h=(height-8*mm)/len(rows)
    for row in rows:
        y-=row_h
        c.line(left,y,left+width,y)
        cell=width/len(row)
        for i,(label,value) in enumerate(row):
            x=left+i*cell
            if i: c.line(x,y,x,y+row_h)
            c.setFont("Helvetica-Bold",6.5)
            c.drawString(x+2*mm,y+row_h-3.5*mm,label)
            c.setFont("Helvetica",8)
            lines=fit_lines(value,cell-4*mm,size=8,max_lines=2)
            for j,line in enumerate(lines):
                c.drawString(x+2*mm,y+row_h-7*mm-j*3*mm,line)

def interior_label(c,points,p,area,per,number):
    # Choose a horizontal span inside the polygon near its middle.
    ys=[y for _,y in points]
    middle=(min(ys)+max(ys))/2
    lines=[p.owner or p.title,f"Área = {number(area)} m²",f"Perímetro = {number(per)} m"]
    width=max(stringWidth(t,"Helvetica",8) for t in lines)+4*mm
    choices=[]
    for step in range(1,40):
        y=min(ys)+(max(ys)-min(ys))*step/40
        hits=[]
        for a,b in zip(points,points[1:]+points[:1]):
            if (a[1]>y)!=(b[1]>y):
                hits.append(a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1]))
        hits.sort()
        for left,right in zip(hits[::2],hits[1::2]):
            if right-left>=width and y-min(ys)>8*mm and max(ys)-y>8*mm:
                choices.append((abs(y-middle), (left+right)/2,y))
    if not choices: return
    _,x,y=min(choices)
    c.saveState()
    c.setFillColorRGB(1,1,1)
    c.rect(x-width/2,y-5*mm,width,11*mm,stroke=0,fill=1)
    c.setFillColorRGB(.12,.18,.16)
    c.setFont("Helvetica",8)
    for i,line in enumerate(lines):
        c.drawCentredString(x,y+(3-i*3.5)*mm,line)
    c.restoreState()
