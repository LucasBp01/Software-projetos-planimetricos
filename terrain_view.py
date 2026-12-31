import tkinter as tk
from tkinter import ttk
import math

class TerrainView(ttk.Frame):
    def __init__(self, parent, get_project, on_edit):
        super().__init__(parent)
        self.get_project=get_project
        self.on_edit=on_edit
        self.scale=1
        self.center=(0,0)
        self.selected=None
        self.drag=None
        tools=ttk.Frame(self)
        tools.pack(fill="x")
        ttk.Button(tools,text="Atualizar",command=self.refresh).pack(side="left")
        ttk.Button(tools,text="Ajustar à tela",command=self.fit).pack(side="left",padx=5)
        ttk.Button(tools,text="Editar vértice",command=self.edit).pack(side="left")
        ttk.Label(tools,text="Roda: zoom  |  Botão direito: mover  |  Clique: selecionar").pack(side="left",padx=12)
        self.canvas=tk.Canvas(self,background="#f4f6f2",highlightthickness=0)
        self.canvas.pack(fill="both",expand=True,pady=5)
        self.status=tk.StringVar(value="Atualize para visualizar o terreno.")
        ttk.Label(self,textvariable=self.status).pack(anchor="w")
        self.canvas.bind("<Configure>",lambda e:self.draw())
        self.canvas.bind("<MouseWheel>",self.wheel)
        self.canvas.bind("<Button-4>",lambda e:self.zoom(1.2,e.x,e.y))
        self.canvas.bind("<Button-5>",lambda e:self.zoom(1/1.2,e.x,e.y))
        self.canvas.bind("<ButtonPress-3>",self.start_drag)
        self.canvas.bind("<B3-Motion>",self.pan)
        self.canvas.bind("<Button-1>",self.select)
        self.canvas.bind("<Double-Button-1>",lambda e:self.edit())
        self.vertices=[]
    def refresh(self):
        self.vertices=list(self.get_project().vertices)
        self.selected=None
        self.fit()
    def fit(self):
        if not self.vertices:
            self.draw()
            return
        es=[v.e for v in self.vertices]
        ns=[v.n for v in self.vertices]
        self.center=((min(es)+max(es))/2,(min(ns)+max(ns))/2)
        w=max(100,self.canvas.winfo_width()-100)
        h=max(100,self.canvas.winfo_height()-100)
        self.scale=min(w/max(max(es)-min(es),1),h/max(max(ns)-min(ns),1))
        self.draw()
    def screen(self,e,n):
        return (self.canvas.winfo_width()/2+(e-self.center[0])*self.scale,
                self.canvas.winfo_height()/2-(n-self.center[1])*self.scale)
    def draw(self):
        c=self.canvas
        c.delete("all")
        if not self.vertices:
            c.create_text(20,20,anchor="nw",text="Clique em Atualizar para carregar os vértices.")
            return
        pts=[self.screen(v.e,v.n) for v in self.vertices]
        if len(pts)>=3:
            c.create_polygon(*[n for pt in pts for n in pt],fill="#d9e8d1",outline="#355e3b",width=2)
        for i,(v,(x,y)) in enumerate(zip(self.vertices,pts)):
            color="#c55a16" if i==self.selected else "#245b38"
            c.create_oval(x-4,y-4,x+4,y+4,fill=color,outline=color)
            c.create_text(x+8,y-8,anchor="sw",text=v.name,fill=color)
        c.create_text(15,15,anchor="nw",text="N ↑",fill="#355e3b")
        if self.selected is not None and self.selected<len(self.vertices):
            v=self.vertices[self.selected]
            self.status.set(f"{v.name}  |  E {v.e:.3f}  N {v.n:.3f}")
        else:
            self.status.set(f"{len(self.vertices)} vértices")
    def zoom(self,f,x,y):
        if not self.vertices:
            return
        old=self.scale
        self.scale=max(0.000001,min(100000,old*f))
        dx=x-self.canvas.winfo_width()/2
        dy=y-self.canvas.winfo_height()/2
        self.center=(self.center[0]+dx/old-dx/self.scale,
                     self.center[1]-dy/old+dy/self.scale)
        self.draw()
    def wheel(self,e):
        self.zoom(1.2 if e.delta>0 else 1/1.2,e.x,e.y)
    def start_drag(self,e):
        self.drag=(e.x,e.y,self.center)
    def pan(self,e):
        if self.drag:
            x,y,center=self.drag
            self.center=(center[0]-(e.x-x)/self.scale,center[1]+(e.y-y)/self.scale)
            self.draw()
    def select(self,e):
        distances=[math.hypot(x-e.x,y-e.y) for x,y in (self.screen(v.e,v.n) for v in self.vertices)]
        self.selected=distances.index(min(distances)) if distances and min(distances)<18 else None
        self.draw()
    def edit(self):
        if self.selected is not None:
            self.on_edit(self.selected)
