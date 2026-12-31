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

def schedule(c,left,top,width,vertices,sides,number,crs):
    widths=[12,24,28,12,25,18,59]
    xs=[left]
    for w in widths: xs.append(xs[-1]+width*w/sum(widths))
    title_h,group_h,head_h,row_h=4.5*mm,4*mm,4*mm,4.2*mm
    rows=min(8,len(vertices))
    bottom=top-title_h-group_h-head_h-rows*row_h
    c.setStrokeColorRGB(0,0,0)
    c.setFillColorRGB(0,0,0)
    c.setLineWidth(.5)
    c.rect(left,bottom,width,top-bottom)
    y=top-title_h
    c.line(left,y,left+width,y)
    c.setFont("Helvetica-Bold",6.5)
    c.drawCentredString(left+width/2,top-3.2*mm,
                        "PONTOS E SUAS RESPECTIVAS COORDENADAS UTM - "+crs)
    c.setFont("Helvetica-Bold",5.5)
    c.drawCentredString((xs[0]+xs[3])/2,y-2.8*mm,"VÉRTICE")
    c.drawCentredString((xs[3]+xs[7])/2,y-2.8*mm,"SEGMENTO VANTE")
    c.line(xs[3],y,xs[3],bottom)
    y-=group_h
    c.line(left,y,left+width,y)
    for i in (1,2,4,5,6): c.line(xs[i],y,xs[i],bottom)
    for i,label in enumerate(["Código","Leste E","Norte N","Código","Azimute","Distância","Confrontante"]):
        c.drawCentredString((xs[i]+xs[i+1])/2,y-2.8*mm,label)
    y-=head_h
    c.line(left,y,left+width,y)
    for side in sides[:8]:
        values=[side["a"].name,f"{side['a'].e:.3f}",f"{side['a'].n:.3f}",side["b"].name,
                side["gms"],number(side["distance"])+" m",side["a"].neighbor or "A informar"]
        c.setFont("Helvetica",5.8)
        for i,value in enumerate(values):
            if i==6:
                for j,line in enumerate(fit_lines(value,xs[i+1]-xs[i]-2*mm,size=5.8,max_lines=1)):
                    c.drawString(xs[i]+mm,y-(3+j*2)*mm,line)
            else:
                c.drawCentredString((xs[i]+xs[i+1])/2,y-3*mm,value)
        y-=row_h
        c.line(left,y,left+width,y)
    if len(sides)>8:
        c.setFont("Helvetica-Oblique",7)
        c.drawString(left,y-4*mm,"Continuação no quadro anexo.")

def stamp(c,left,bottom,width,height,p,area,per,scale,sheet,number):
    top=bottom+height
    c.setStrokeColorRGB(0,0,0)
    c.setFillColorRGB(0,0,0)
    c.setLineWidth(.6)
    c.rect(left,bottom,width,height)
    def cell(x,y,w,h,label,value):
        c.rect(x,y,w,h,fill=0,stroke=1)
        c.setFont("Helvetica",6.5)
        c.drawString(x+2*mm,y+h-3.2*mm,label)
        c.setFont("Helvetica",8)
        lines=fit_lines(value,w-5*mm,size=9,max_lines=2) if value.strip() else []
        for j,line in enumerate(lines):
            c.drawCentredString(x+w/2,y+h-7.2*mm-j*3.2*mm,line)
    row=11.5*mm
    cell(left,top-row,width,row,"PROPRIETÁRIO",p.owner)
    cell(left,top-2*row,width,row,"PROJETO",p.title)
    cell(left,top-3*row,width,row,"LOCAL",p.location)
    mid=top-3*row
    split=width*.65
    bottom_row=14*mm
    area_row=15*mm
    content_h=mid-(bottom+bottom_row+area_row)
    cell(left,mid-content_h,split,content_h,"CONTEÚDO","PROJETO PLANIMÉTRICO")
    cell(left+split,bottom+bottom_row,width-split,content_h+area_row,
         "RESPONSÁVEL TÉCNICO",("" if p.technician.strip().lower()=="responsável a preencher" else p.technician+" "+p.registration).strip())
    y=bottom+bottom_row
    cell(left,y,split*.55,area_row,"ÁREA",number(area)+" m²")
    cell(left+split*.55,y,split*.45,area_row,"PERÍMETRO",number(per)+" m")
    for i,(label,value) in enumerate([("ESCALA",f"1:{scale}"),("DATA",p.date),("FOLHA",f"ÚNICA - {sheet}")]):
        cell(left+i*width/3,bottom,width/3,bottom_row,label,value)


def interior_label(c,points,p,area,per,number):
    # Choose a horizontal span inside the polygon near its middle.
    ys=[y for _,y in points]
    middle=(min(ys)+max(ys))/2
    lines=[(p.owner or p.title).upper(),f"ÁREA = {number(area)} m²",f"PERÍMETRO = {number(per)} m"]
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
