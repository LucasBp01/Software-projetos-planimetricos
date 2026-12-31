"""Caixas de composição em milímetros, com origem no canto inferior esquerdo."""
from layout import SHEETS, resolve, sheet_factor, table_top_mm

LAYERS={"terrain":"Contorno","vertices":"Vértices","hatch":"Hachura",
        "dimensions":"Cotas","north":"Norte e escala","table":"Quadros",
        "stamp":"Carimbo","image":"Imagem"}

def visible(project,key):
    return project.layer_visibility.get(key,True)

def blocks(project):
    sheet,_=resolve(project)
    w,h=SHEETS[sheet]
    f=sheet_factor(sheet)
    left=w-190*f
    top=table_top_mm(sheet,bool(project.aerial_image and visible(project,"image")),len(project.vertices))
    n=min(8,len(project.vertices))
    table_height=(14+4.2*n+(4 if len(project.vertices)>8 else 0))*f
    result={"table":(left+2*f,top-table_height,188*f-10,table_height),
            "stamp":(left,10,190*f-10,96*f-10)}
    if project.aerial_image:
        result["image"]=(left+4*f,h-112*f,186*f-10,96*f)
    return {k:v for k,v in result.items() if visible(project,k)}

def moved_box(project,key,box):
    dx,dy=project.sheet_offsets.get(key,[0,0])
    x,y,w,h=box
    return x+dx,y+dy,w,h

def validate_offsets(project):
    sheet,scale=resolve(project)
    width,height=SHEETS[sheet]
    from layout import drawing_box
    x,y,w,h=drawing_box(sheet)
    es=[v.e for v in project.vertices]
    ns=[v.n for v in project.vertices]
    cx,cy=(min(es)+max(es))/2,(min(ns)+max(ns))/2
    drawing=(x+w/2+(min(es)-cx)*1000/scale-9,
             y+h/2+(min(ns)-cy)*1000/scale-9,
             (max(es)-min(es))*1000/scale+18,
             (max(ns)-min(ns))*1000/scale+18)
    boxes=[(k,moved_box(project,k,v)) for k,v in blocks(project).items()]
    for key,(x,y,w,h) in boxes:
        if x<20 or y<10 or x+w>width-10 or y+h>height-10:
            raise ValueError("Um bloco ultrapassa a margem da folha: "+key)
    for key,a in boxes:
        b=drawing
        if a[0]<b[0]+b[2] and b[0]<a[0]+a[2] and a[1]<b[1]+b[3] and b[1]<a[1]+a[3]:
            raise ValueError("Um bloco sobrepõe o desenho do terreno.")
    for i,(key,a) in enumerate(boxes):
        for other,b in boxes[i+1:]:
            if a[0]<b[0]+b[2] and b[0]<a[0]+a[2] and a[1]<b[1]+b[3] and b[1]<a[1]+a[3]:
                raise ValueError("Há sobreposição entre blocos da prancha.")
    return boxes
