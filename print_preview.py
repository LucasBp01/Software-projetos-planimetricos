"""Prévia rasterizada do mesmo PDF produzido na exportação."""
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import pymupdf
from pathlib import Path

class PrintPreview(tk.Toplevel):
    def __init__(self,parent,path,on_export):
        super().__init__(parent)
        self.title("Prévia de impressão")
        self.geometry("1000x740")
        self.transient(parent)
        self.doc=pymupdf.open(stream=Path(path).read_bytes(),filetype='pdf')
        self.page=0
        self.factor=1
        self.photo=None
        self.on_export=on_export
        bar=ttk.Frame(self,padding=8)
        bar.pack(fill="x")
        ttk.Button(bar,text="Anterior",command=lambda:self.navigate(-1)).pack(side="left")
        ttk.Button(bar,text="Próxima",command=lambda:self.navigate(1)).pack(side="left",padx=4)
        ttk.Button(bar,text="−",command=lambda:self.zoom(1/1.3)).pack(side="left")
        ttk.Button(bar,text="+",command=lambda:self.zoom(1.3)).pack(side="left",padx=4)
        ttk.Button(bar,text="Ajustar",command=self.fit).pack(side="left")
        self.label=tk.StringVar()
        ttk.Label(bar,textvariable=self.label).pack(side="left",padx=10)
        ttk.Button(bar,text="Exportar PDFs",command=self.export).pack(side="right")
        body=ttk.Frame(self)
        body.pack(fill="both",expand=True)
        self.canvas=tk.Canvas(body,background="#55595d")
        xs=ttk.Scrollbar(body,orient="horizontal",command=self.canvas.xview)
        ys=ttk.Scrollbar(body,orient="vertical",command=self.canvas.yview)
        self.canvas.configure(xscrollcommand=xs.set,yscrollcommand=ys.set)
        xs.pack(side="bottom",fill="x")
        ys.pack(side="right",fill="y")
        self.canvas.pack(fill="both",expand=True)
        self.protocol("WM_DELETE_WINDOW",self.close)
        self.grab_set()
        self.after(100,self.fit)
    def fit(self):
        rect=self.doc[self.page].rect
        self.factor=min(max(100,self.canvas.winfo_width()-20)/rect.width,
                        max(100,self.canvas.winfo_height()-20)/rect.height)
        self.render()
    def zoom(self,f):
        self.factor=max(.05,min(4,self.factor*f))
        self.render()
    def navigate(self,delta):
        self.page=max(0,min(len(self.doc)-1,self.page+delta))
        self.fit()
    def render(self):
        page=self.doc[self.page]
        # Bound memory for large A0 pages.
        scale=min(self.factor,math_sqrt_limit(page.rect.width*page.rect.height))
        pix=page.get_pixmap(matrix=pymupdf.Matrix(scale,scale),alpha=False)
        image=Image.frombytes("RGB",(pix.width,pix.height),pix.samples)
        self.photo=ImageTk.PhotoImage(image)
        self.canvas.delete("all")
        self.canvas.create_image(8,8,anchor="nw",image=self.photo)
        self.canvas.configure(scrollregion=(0,0,pix.width+16,pix.height+16))
        self.canvas.xview_moveto(0)
        self.canvas.yview_moveto(0)
        self.label.set(f"Página {self.page+1}/{len(self.doc)}  |  {scale*100:.0f}%")
    def close(self):
        self.doc.close()
        self.destroy()
    def export(self):
        self.close()
        self.on_export()

def math_sqrt_limit(area):
    return (12_000_000/max(area,1))**.5
