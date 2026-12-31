import tkinter as tk
from tkinter import ttk, messagebox
from dataclasses import replace
from layout import SHEETS, drawing_box, resolve
from sheet_blocks import blocks, moved_box, validate_offsets

class SheetEditor(tk.Toplevel):
    def __init__(self,parent,project,on_apply):
        super().__init__(parent)
        self.title("Editor visual da prancha")
        self.geometry("950x700")
        self.transient(parent)
        self.grab_set()
        self.project=project
        self.offsets=dict(project.sheet_offsets)
        self.on_apply=on_apply
        self.active=None
        self.start=None
        bar=ttk.Frame(self,padding=8)
        bar.pack(fill="x")
        ttk.Label(bar,text="Arraste os blocos para reposicioná-los.").pack(side="left")
        ttk.Button(bar,text="Restaurar",command=self.reset).pack(side="right")
        ttk.Button(bar,text="Aplicar",command=self.apply).pack(side="right",padx=6)
        self.canvas=tk.Canvas(self,background="#55595d",highlightthickness=0)
        self.canvas.pack(fill="both",expand=True)
        self.canvas.bind("<Configure>",lambda e:self.draw())
        self.canvas.bind("<Button-1>",self.press)
        self.canvas.bind("<B1-Motion>",self.motion)
        self.canvas.bind("<ButtonRelease-1>",self.release)
        self.names={"table":"Quadros","stamp":"Carimbo","image":"Imagem"}
    def candidate(self):
        return replace(self.project,sheet_offsets=self.offsets)
    def rect(self,box):
        x,y,w,h=box
        return (self.ox+x*self.k,self.oy+(self.h-y-h)*self.k,
                self.ox+(x+w)*self.k,self.oy+(self.h-y)*self.k)
    def draw(self):
        c=self.canvas
        sheet,scale=resolve(self.project)
        self.w,self.h=SHEETS[sheet]
        self.k=min(max(100,c.winfo_width()-24)/self.w,max(100,c.winfo_height()-24)/self.h)
        self.ox=(c.winfo_width()-self.w*self.k)/2
        self.oy=(c.winfo_height()-self.h*self.k)/2
        c.delete("all")
        c.create_rectangle(*self.rect((0,0,self.w,self.h)),fill="white",outline="")
        c.create_rectangle(*self.rect((12,12,self.w-24,self.h-24)),outline="#53656a")
        x,y,w,h=drawing_box(sheet)
        v=self.project.vertices
        cx=(min(p.e for p in v)+max(p.e for p in v))/2
        cy=(min(p.n for p in v)+max(p.n for p in v))/2
        coords=[(x+w/2+(p.e-cx)*1000/scale,y+h/2+(p.n-cy)*1000/scale) for p in v]
        screen=[(self.ox+xx*self.k,self.oy+(self.h-yy)*self.k) for xx,yy in coords]
        c.create_polygon(*[n for pt in screen for n in pt],fill="#dcead7",outline="#416847",width=2)
        for key,box in blocks(self.project).items():
            r=self.rect(moved_box(self.candidate(),key,box))
            c.create_rectangle(*r,fill="#f0d9a8" if self.active==key else "#dce5ed",
                               outline="#557185",width=2,tags=("block",key))
            c.create_text((r[0]+r[2])/2,(r[1]+r[3])/2,text=self.names[key],
                          fill="#24394a",tags=("block",key))
    def press(self,e):
        hits=self.canvas.find_overlapping(e.x-2,e.y-2,e.x+2,e.y+2)
        self.active=None
        for item in reversed(hits):
            for tag in self.canvas.gettags(item):
                if tag in self.names:
                    self.active=tag
                    break
            if self.active: break
        if self.active:
            self.start=(e.x,e.y,list(self.offsets.get(self.active,[0,0])))
            self.draw()
    def motion(self,e):
        if not self.active or not self.start: return
        x,y,old=self.start
        self.offsets[self.active]=[old[0]+round((e.x-x)/self.k),old[1]-round((e.y-y)/self.k)]
        self.draw()
    def release(self,e):
        self.start=None
    def reset(self):
        self.offsets={}
        self.active=None
        self.draw()
    def apply(self):
        try:
            validate_offsets(self.candidate())
        except ValueError as e:
            messagebox.showwarning("Prancha",str(e),parent=self)
            return
        self.on_apply(dict(self.offsets))
        self.destroy()
