import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
import csv, io
from terrain_view import TerrainView
from model import Project, Vertex, sample, calculate
from importer import read_kml, project_points
from documents import memorial, plan, num

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("GeoToolkit Planimétrico")
        self.geometry("1040x740")
        self.project=sample()
        self.path=None
        bar=ttk.Frame(self,padding=8)
        bar.pack(fill="x")
        for label,fn in [("Novo",self.new),("Abrir",self.open),("Salvar",self.save),
                         ("Importar KML/KMZ",self.import_kml),("Calcular",self.calc),
                         ("Exportar PDFs",self.export)]:
            ttk.Button(bar,text=label,command=lambda f=fn:self.run(f)).pack(side="left",padx=3)
        tabs=ttk.Notebook(self)
        tabs.pack(fill="both",expand=True,padx=10,pady=8)
        info=ttk.Frame(tabs,padding=15)
        tabs.add(info,text="Dados do projeto")
        self.vars={}
        for i,(key,label) in enumerate([("title","Título"),("owner","Proprietário"),("document","Documento"),
            ("location","Localização"),("technician","Responsável técnico"),("registration","Registro profissional"),
            ("date","Data"),("zone","Fuso UTM SIRGAS 2000 Sul (18–25)")]):
            ttk.Label(info,text=label).grid(row=i,column=0,sticky="w",pady=6)
            self.vars[key]=tk.StringVar()
            ttk.Entry(info,textvariable=self.vars[key],width=65).grid(row=i,column=1,sticky="ew",padx=12)
        info.columnconfigure(1,weight=1)
        geo=ttk.Frame(tabs,padding=12)
        tabs.add(geo,text="Vértices e confrontações")
        ttk.Label(geo,text="Uma linha por vértice: código;E;N;confrontante do lado seguinte").pack(anchor="w")
        self.points=tk.Text(geo,height=18,font=("Consolas",11),undo=True)
        self.points.pack(fill="both",expand=True,pady=8)
        self.result=tk.StringVar()
        ttk.Label(geo,textvariable=self.result,wraplength=900).pack(anchor="w")
        self.view=TerrainView(tabs,self.current_project,self.edit_vertex)
        tabs.add(self.view,text="Mapa do terreno")
        tabs.bind("<<NotebookTabChanged>>",lambda e:self.run(self.refresh_view) if tabs.select()==str(self.view) else None)
        self.load_fields()

    def current_project(self):
        return self.project

    def refresh_view(self):
        self.collect()
        self.view.refresh()

    def edit_vertex(self,index):
        if index>=len(self.project.vertices):
            return
        v=self.project.vertices[index]
        name=simpledialog.askstring("Vértice","Código",initialvalue=v.name,parent=self)
        if name is None:
            return
        e=simpledialog.askfloat("Vértice","Coordenada E",initialvalue=v.e,parent=self)
        if e is None:
            return
        n=simpledialog.askfloat("Vértice","Coordenada N",initialvalue=v.n,parent=self)
        if n is None:
            return
        neighbor=simpledialog.askstring("Vértice","Confrontante do lado seguinte",initialvalue=v.neighbor,parent=self)
        if neighbor is None:
            return
        self.project.vertices[index]=Vertex(name,e,n,neighbor)
        self.load_fields()
        self.view.refresh()

    def run(self,fn):
        try:
            fn()
        except Exception as e:
            messagebox.showerror("GeoToolkit",str(e))

    def load_fields(self):
        for k,v in self.vars.items():
            v.set(str(getattr(self.project,k)))
        self.points.delete("1.0","end")
        buf=io.StringIO()
        writer=csv.writer(buf,delimiter=";",lineterminator="\n")
        for v in self.project.vertices:
            writer.writerow([v.name,v.e,v.n,v.neighbor])
        self.points.insert("1.0",buf.getvalue())

    def collect(self):
        data={k:v.get().strip() for k,v in self.vars.items()}
        data["zone"]=int(data["zone"])
        if not 18<=data["zone"]<=25:
            raise ValueError("Informe fuso de 18 a 25 no hemisfério Sul.")
        vertices=[]
        for row in csv.reader(io.StringIO(self.points.get("1.0","end")),delimiter=";"):
            if not row or not any(row):
                continue
            if len(row) not in (3,4):
                raise ValueError("Cada linha deve conter código;E;N;confrontante.")
            vertices.append(Vertex(row[0].strip(),float(row[1].replace(",",".")),
                                   float(row[2].replace(",",".")),row[3] if len(row)==4 else ""))
        self.project=Project(**data,hemisphere="S",vertices=vertices)

    def new(self):
        if not messagebox.askyesno("Novo","Substituir os dados da tela por um projeto vazio?"):
            return
        self.project=Project()
        self.path=None
        self.load_fields()

    def open(self):
        path=filedialog.askopenfilename(filetypes=[("Projeto GeoToolkit","*.json")])
        if path:
            self.project=Project.load(path)
            self.path=path
            self.load_fields()

    def save(self):
        self.collect()
        path=self.path or filedialog.asksaveasfilename(defaultextension=".json",filetypes=[("Projeto","*.json")])
        if path:
            self.project.save(path)
            self.path=path

    def import_kml(self):
        path=filedialog.askopenfilename(filetypes=[("KML/KMZ","*.kml *.kmz")])
        if not path:
            return
        features=read_kml(path)
        index=1
        if len(features)>1:
            index=simpledialog.askinteger("Polígono","Escolha o polígono pela posição:\n"+
                "\n".join(f"{i+1}: {f[0]}" for i,f in enumerate(features)),
                minvalue=1,maxvalue=len(features))
            if index is None:
                return
        zone,points=project_points(features[index-1][1])
        self.collect()
        self.project.zone=zone
        self.project.vertices=[Vertex(f"P{i+1}",e,n) for i,(e,n) in enumerate(points)]
        self.load_fields()

    def calc(self):
        self.collect()
        area,per,sides=calculate(self.project)
        self.result.set(f"Área {num(area)} m² | Perímetro {num(per)} m | "+
                        " • ".join(f"{s['a'].name}–{s['b'].name}: {s['gms']}, {num(s['distance'])} m" for s in sides))

    def export(self):
        self.collect()
        calculate(self.project)
        folder=filedialog.askdirectory(title="Pasta dos PDFs")
        if not folder:
            return
        from pathlib import Path
        # Ask before replacing existing documents.
        a=Path(folder)/"Planta.pdf"
        b=Path(folder)/"Memorial.pdf"
        if (a.exists() or b.exists()) and not messagebox.askyesno("Exportar","Substituir PDFs existentes nesta pasta?"):
            return
        plan(self.project,a)
        memorial(self.project,b)
        messagebox.showinfo("Exportação","Planta.pdf e Memorial.pdf gerados.")

if __name__=="__main__":
    App().main()
