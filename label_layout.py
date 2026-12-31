"""Posicionamento de rótulos em coordenadas de impressão."""
import math
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth

def text_box(x,y,text,font,size,angle=0):
    width=stringWidth(text,font,size)
    height=size*1.15
    a=math.radians(angle)
    cs,sn=math.cos(a),math.sin(a)
    points=[(x+dx*cs-dy*sn,y+dx*sn+dy*cs)
            for dx,dy in [(-width/2,-height/4),(width/2,-height/4),
                          (width/2,height*.75),(-width/2,height*.75)]]
    return (min(p[0] for p in points),min(p[1] for p in points),
            max(p[0] for p in points),max(p[1] for p in points))

def overlap(a,b):
    return max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))

def place_dimensions(points,geometry,labels,names):
    occupied=[]
    for (x,y),name in zip(points,names):
        occupied.append(text_box(x+stringWidth(name,"Helvetica-Bold",9)/2+3*mm,
                                 y+2*mm,name,"Helvetica-Bold",9))
    placements={}
    # Short sides have fewer options, so place their labels first.
    order=sorted(range(len(points)),key=lambda i:math.dist(points[i],points[(i+1)%len(points)]))
    for i in order:
        a,b,normal,angle=geometry[i]
        nx,ny=normal
        p,q=points[i],points[(i+1)%len(points)]
        choices=[]
        for offset in (5,9,13,17):
            aa=(p[0]+nx*offset*mm,p[1]+ny*offset*mm)
            bb=(q[0]+nx*offset*mm,q[1]+ny*offset*mm)
            x=(aa[0]+bb[0])/2+nx*2*mm
            y=(aa[1]+bb[1])/2+ny*2*mm
            box=text_box(x,y,labels[i],"Helvetica",8,angle)
            score=sum(overlap(box,other) for other in occupied)
            choices.append((score,offset,aa,bb,x,y,box))
        score,offset,aa,bb,x,y,box=min(choices,key=lambda v:(v[0],v[1]))
        occupied.append(box)
        placements[i]=(aa,bb,normal,angle,x,y,score)
    return placements
