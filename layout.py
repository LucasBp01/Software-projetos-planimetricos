"""Seleção de papel e escala em milímetros de impressão."""
import math

SHEETS={"A3":(420,297),"A2":(594,420),"A1":(841,594),"A0":(1189,841)}
SCALES=(50,100,150,200,250,300,400,500,750,1000,1500,2000,2500,3000,
        4000,5000,7500,10000,15000,20000,25000,50000,100000,200000,500000,1000000)

def drawing_box(sheet):
    w,h=SHEETS[sheet]
    return 20,30,w-216,h-75

def required_scale(vertices,sheet):
    if len(vertices)<3:
        raise ValueError("Informe pelo menos três vértices.")
    _,_,width,height=drawing_box(sheet)
    dx=max(v.e for v in vertices)-min(v.e for v in vertices)
    dy=max(v.n for v in vertices)-min(v.n for v in vertices)
    return max(dx/(width-24),dy/(height-24))*1000

def fitting_scale(required):
    return next((s for s in SCALES if s>=required),max(1,math.ceil(required/1000))*1000)

def shortest_edge_mm(vertices,scale):
    return min(math.hypot(b.e-a.e,b.n-a.n) for a,b in
               zip(vertices,vertices[1:]+vertices[:1]))*1000/scale

def suggest(vertices,manual_scale=0):
    candidates=[]
    for sheet in SHEETS:
        required=required_scale(vertices,sheet)
        scale=manual_scale or fitting_scale(required)
        if scale<required:
            continue
        min_edge=shortest_edge_mm(vertices,scale)
        candidates.append((sheet,scale,min_edge))
        if min_edge>=12 and (manual_scale or scale<=5000):
            return sheet,scale
    if not candidates:
        raise ValueError("A escala escolhida não cabe nem na folha A0.")
    return max(candidates,key=lambda item:item[2])[:2]

def resolve(project):
    sheet=project.sheet_size
    if sheet=="auto":
        return suggest(project.vertices,project.plan_scale)
    if sheet not in SHEETS:
        raise ValueError("Formato de folha inválido.")
    required=required_scale(project.vertices,sheet)
    scale=project.plan_scale or fitting_scale(required)
    if scale<required:
        raise ValueError("A escala não cabe na folha. Escolha uma folha maior ou denominador maior.")
    return sheet,scale
