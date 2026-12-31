import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
import csv, io
import base64
from dataclasses import replace
from PIL import Image
from layout import SHEETS, suggest, resolve, scale_options
from terrain_view import TerrainView
from model import Project, Vertex, sample, calculate
from importer import read_kml, project_points
from documents import memorial, plan, num, memorial_sections, memorial_fingerprint, memorial_stale

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("GeoToolkit Planimétrico")
        self.geometry("1040x740")
        self.project=sample()
        self.path=None
        self.move_history=[]
        bar=ttk.Frame(self,padding=8)
        bar.pack(fill="x")
        for i,(label,fn) in enumerate([("Novo",self.new),("Abrir",self.open),("Salvar",self.save),
                         ("Importar KML/KMZ",self.import_kml),("Importar CSV/TXT",self.import_table),("Calcular",self.calc),("Validar",self.validate_topography),
                         ("Prévia da planta",self.preview_plan),("Prévia do memorial",self.preview_memorial),("Folha",self.sheet_settings),("Imagem de satélite",self.satellite_image),("Confrontantes",self.confrontantes),("Camadas",self.edit_layers),("Editor da prancha",self.edit_sheet),("Exportar Word",self.export_word),("Exportar DXF",self.export_cad),("Exportar PDFs",self.export)]):
            ttk.Button(bar,text=label,command=lambda f=fn:self.run(f)).grid(row=i//5,column=i%5,sticky="ew",padx=3,pady=2)
        for column in range(5):
            bar.columnconfigure(column,weight=1)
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
        self.view=TerrainView(tabs,self.current_project,self.edit_vertex,self.move_vertex,lambda:self.run(self.undo_move),self.edit_neighbor)
        tabs.add(self.view,text="Mapa do terreno")
        tabs.bind("<<NotebookTabChanged>>",lambda e:self.run(self.refresh_view) if tabs.select()==str(self.view) else None)
        self.load_fields()

    def current_project(self):
        return self.project

    def refresh_view(self):
        self.collect()
        self.view.refresh()

    def edit_neighbor(self,index):
        if not 0<=index<len(self.project.vertices):
            return
        vertices=self.project.vertices
        a,b=vertices[index],vertices[(index+1)%len(vertices)]
        win=tk.Toplevel(self)
        win.title(f"Confrontante {a.name} - {b.name}")
        win.transient(self)
        win.grab_set()
        frame=ttk.Frame(win,padding=14)
        frame.pack(fill="both",expand=True)
        ttk.Label(frame,text="Digite ou selecione um confrontante existente").pack(anchor="w")
        value=tk.StringVar(value=a.neighbor)
        choices=sorted({v.neighbor for v in vertices if v.neighbor})
        ttk.Combobox(frame,textvariable=value,values=choices,width=60).pack(fill="x",pady=8)
        def apply():
            updated=vertices.copy()
            updated[index]=replace(a,neighbor=value.get().strip())
            self.project=replace(self.project,vertices=updated)
            self.load_fields()
            self.view.sync()
            win.destroy()
        ttk.Button(frame,text="Aplicar",command=apply).pack(side="right")
        ttk.Button(frame,text="Cancelar",command=win.destroy).pack(side="right",padx=5)

    def move_vertex(self,index,point):
        vertices=self.project.vertices.copy()
        if not 0<=index<len(vertices):
            return
        previous=vertices[index]
        vertices[index]=point
        candidate=replace(self.project,vertices=vertices)
        try:
            calculate(candidate)
        except ValueError as e:
            messagebox.showwarning("Contorno inválido",str(e),parent=self)
            return
        self.move_history.append((index,previous,point))
        self.project=candidate
        self.load_fields()
        self.calc()

    def undo_move(self):
        self.collect()
        if not self.move_history:
            return
        index,previous,current=self.move_history[-1]
        if index>=len(self.project.vertices) or self.project.vertices[index]!=current:
            self.move_history.clear()
            messagebox.showinfo("Desfazer","O projeto foi alterado. Histórico de arraste encerrado.",parent=self)
            return
        vertices=self.project.vertices.copy()
        vertices[index]=previous
        self.project=replace(self.project,vertices=vertices)
        self.move_history.pop()
        self.load_fields()
        self.view.sync()
        self.calc()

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
        self.project=replace(self.project,**data,hemisphere="S",vertices=vertices)

    def new(self):
        if not messagebox.askyesno("Novo","Substituir os dados da tela por um projeto vazio?"):
            return
        self.project=Project()
        self.move_history.clear()
        self.path=None
        self.load_fields()

    def open(self):
        path=filedialog.askopenfilename(filetypes=[("Projeto GeoToolkit","*.json")])
        if path:
            self.project=Project.load(path)
            self.move_history.clear()
            self.path=path
            self.load_fields()

    def save(self):
        self.collect()
        path=self.path or filedialog.asksaveasfilename(defaultextension=".json",filetypes=[("Projeto","*.json")])
        if path:
            self.project.save(path)
            self.path=path

    def import_table(self):
        from table_import import read_vertices
        path=filedialog.askopenfilename(filetypes=[("Coordenadas CSV/TXT","*.csv *.txt"),("Todos","*.*")])
        if not path:
            return
        vertices=read_vertices(path)
        preview="\n".join(f"{v.name}: E {v.e:.3f}  N {v.n:.3f}" for v in vertices[:8])
        if not messagebox.askyesno("Importar coordenadas",
                f"{len(vertices)} vértices encontrados.\n{preview}\n\nSubstituir os vértices atuais? Confira o fuso depois da importação.",
                parent=self):
            return
        self.collect()
        candidate=replace(self.project,vertices=vertices)
        calculate(candidate)
        self.project=candidate
        self.move_history.clear()
        self.load_fields()
        self.calc()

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
        self.move_history.clear()
        self.project.zone=zone
        self.project.vertices=[Vertex(f"P{i+1}",e,n) for i,(e,n) in enumerate(points)]
        self.load_fields()

    def calc(self):
        self.collect()
        area,per,sides=calculate(self.project)
        self.result.set(f"Área {num(area)} m² | Perímetro {num(per)} m | "+
                        " • ".join(f"{s['a'].name}–{s['b'].name}: {s['gms']}, {num(s['distance'])} m" for s in sides))

    def validate_topography(self):
        from topography import inspect_project, format_report
        self.collect()
        report=format_report(inspect_project(self.project))
        win=tk.Toplevel(self)
        win.title("Validação topográfica")
        win.geometry("850x620")
        text=tk.Text(win,wrap="word",padx=14,pady=12,font=("Consolas",10))
        text.pack(fill="both",expand=True)
        text.insert("1.0",report)
        text.configure(state="disabled")
        def save_report():
            path=filedialog.asksaveasfilename(parent=win,defaultextension=".txt",
                                               filetypes=[("Texto","*.txt")])
            if path:
                from pathlib import Path
                Path(path).write_text(report,encoding="utf-8")
        ttk.Button(win,text="Salvar relatório TXT",command=lambda:self.run(save_report)).pack(pady=8)

    def preview_plan(self):
        import tempfile
        from pathlib import Path
        from print_preview import PrintPreview
        self.collect()
        calculate(self.project)
        folder=tempfile.TemporaryDirectory(prefix="geotoolkit_preview_")
        try:
            path=Path(folder.name)/"Planta.pdf"
            plan(self.project,path)
            win=PrintPreview(self,path,lambda:self.run(self.export))
            def cleanup(event):
                if event.widget is win:
                    folder.cleanup()
            win.bind("<Destroy>",cleanup,add="+")
        except Exception:
            folder.cleanup()
            raise

    def preview_memorial(self):
        self.collect()
        sections=memorial_sections(self.project)
        win=tk.Toplevel(self)
        win.title("Editor do memorial")
        win.geometry("760x600")
        win.transient(self)
        win.grab_set()
        notice="Separe parágrafos com uma linha vazia. Revise os valores antes de salvar."
        if memorial_stale(self.project):
            notice="Os dados mudaram. A prévia foi regenerada a partir do projeto."
        ttk.Label(win,text=notice,padding=8,wraplength=700).pack(fill="x")
        text=tk.Text(win,wrap="word",padx=20,pady=16,font=("Georgia",12),undo=True)
        text.pack(fill="both",expand=True)
        def populate(items):
            text.delete("1.0","end")
            text.insert("1.0","\n\n".join(t for t,_ in items))
        populate(sections)
        def restore():
            if messagebox.askyesno("Restaurar","Substituir a edição pelo texto gerado?",parent=win):
                populate(memorial_sections(self.project,generated=True))
        def save_edit():
            paragraphs=[v.strip() for v in text.get("1.0","end").split("\n\n") if v.strip()]
            if not paragraphs:
                messagebox.showwarning("Memorial","O texto está vazio.",parent=win)
                return
            headings={"MEMORIAL DESCRITIVO","LIMITES E CONFRONTAÇÕES"}
            self.project.memorial_edit=[{"text":v,"heading":v in headings or v.startswith("DESCRIÇÃO DO PERÍMETRO")}
                                        for v in paragraphs]
            self.project.memorial_fingerprint=memorial_fingerprint(self.project)
            win.destroy()
        bar=ttk.Frame(win,padding=8)
        bar.pack(fill="x")
        ttk.Button(bar,text="Restaurar texto gerado",command=restore).pack(side="left")
        ttk.Button(bar,text="Cancelar",command=win.destroy).pack(side="right")
        ttk.Button(bar,text="Salvar edição",command=save_edit).pack(side="right",padx=5)

    def satellite_image(self):
        from PIL import ImageTk
        self.collect()
        win=tk.Toplevel(self)
        win.title("Imagem de satélite")
        win.geometry("650x470")
        win.transient(self)
        win.grab_set()
        frame=ttk.Frame(win,padding=14)
        frame.pack(fill="both",expand=True)
        image=[self.project.aerial_image]
        status=tk.StringVar(value="Imagem do projeto" if image[0] else "Nenhuma imagem importada")
        ttk.Label(frame,text="Imagem de localização para a planta").pack(anchor="w")
        ttk.Label(frame,textvariable=status).pack(anchor="w",pady=4)
        preview=ttk.Label(frame,anchor="center")
        preview.pack(fill="both",expand=True,pady=8)
        def refresh():
            if not image[0]:
                preview.configure(image="",text="Sem imagem")
                preview.photo=None
                return
            with Image.open(io.BytesIO(base64.b64decode(image[0]))) as im:
                im.thumbnail((580,285))
                preview.photo=ImageTk.PhotoImage(im.copy(),master=win)
            preview.configure(image=preview.photo,text="")
        def choose():
            path=filedialog.askopenfilename(parent=win,filetypes=[
                ("Imagens","*.jpg *.jpeg *.png *.tif *.tiff *.webp"),("Todos","*.*")])
            if not path:
                return
            try:
                with Image.open(path) as im:
                    im.thumbnail((2400,2400))
                    buf=io.BytesIO()
                    im.convert("RGB").save(buf,format="JPEG",quality=90)
                image[0]=base64.b64encode(buf.getvalue()).decode("ascii")
                from pathlib import Path
                status.set(Path(path).name)
                refresh()
            except Exception as e:
                messagebox.showerror("Imagem",str(e),parent=win)
        def remove():
            image[0]=""
            status.set("Nenhuma imagem importada")
            refresh()
        def apply():
            layers=dict(self.project.layer_visibility)
            if image[0]:
                layers["image"]=True
            self.project=replace(self.project,aerial_image=image[0],layer_visibility=layers)
            win.destroy()
        bar=ttk.Frame(frame)
        bar.pack(fill="x")
        ttk.Button(bar,text="Importar / substituir",command=choose).pack(side="left")
        ttk.Button(bar,text="Remover",command=remove).pack(side="left",padx=5)
        ttk.Button(bar,text="Aplicar",command=apply).pack(side="right")
        ttk.Button(bar,text="Cancelar",command=win.destroy).pack(side="right",padx=5)
        refresh()

    def sheet_settings(self):
        self.collect()
        win=tk.Toplevel(self)
        win.title("Personalizar folha")
        win.transient(self)
        win.grab_set()
        frame=ttk.Frame(win,padding=16)
        frame.pack(fill="both",expand=True)
        hatch=tk.BooleanVar(value=self.project.show_hatch)
        dims=tk.BooleanVar(value=self.project.show_dimensions)
        scale=tk.StringVar(value=str(self.project.plan_scale or ""))
        sheet=tk.StringVar(value=self.project.sheet_size)
        recommendation=tk.StringVar()
        def recommend(*args):
            try:
                n=int(scale.get()) if scale.get().strip() else 0
                if n<0: raise ValueError("Escala inválida.")
                name,den=suggest(self.project.vertices,n)
                recommendation.set(f"Sugestão: {name} em 1:{den}")
            except ValueError as e:
                recommendation.set(str(e))
        scale.trace_add("write",recommend)
        image=[self.project.aerial_image]
        status=tk.StringVar(value="Imagem carregada" if image[0] else "Sem imagem")
        ttk.Checkbutton(frame,text="Mostrar hachura",variable=hatch).pack(anchor="w")
        ttk.Checkbutton(frame,text="Mostrar cotas",variable=dims).pack(anchor="w")
        ttk.Label(frame,text="Denominador da escala (vazio = automático)").pack(anchor="w",pady=(10,0))
        ttk.Entry(frame,textvariable=scale).pack(fill="x")
        ttk.Label(frame,text="Formato da folha").pack(anchor="w",pady=(10,0))
        ttk.Combobox(frame,textvariable=sheet,values=("auto",*SHEETS),state="readonly").pack(fill="x")
        recommend()
        ttk.Label(frame,textvariable=recommendation).pack(anchor="w",pady=5)
        def use_suggestion():
            try:
                n=int(scale.get()) if scale.get().strip() else 0
                name,den=suggest(self.project.vertices,n)
                sheet.set(name)
                scale.set(str(den))
            except ValueError as e:
                messagebox.showerror("Folha",str(e),parent=win)
        ttk.Button(frame,text="Usar sugestão",command=use_suggestion).pack(fill="x")
        options=scale_options(self.project.vertices)
        ttk.Label(frame,text="Escalas de encaixe por formato").pack(anchor="w",pady=(8,0))
        for name,den in options:
            ttk.Button(frame,text=f"{name}  ·  1:{den}",
                       command=lambda n=name,d=den:(sheet.set(n),scale.set(str(d)))).pack(fill="x")

        def choose():
            path=filedialog.askopenfilename(parent=win,filetypes=[("Imagens","*.jpg *.jpeg *.png")])
            if not path:
                return
            try:
                with Image.open(path) as im:
                    im.thumbnail((2000,2000))
                    buf=io.BytesIO()
                    im.convert("RGB").save(buf,format="JPEG",quality=88)
                image[0]=base64.b64encode(buf.getvalue()).decode("ascii")
                status.set("Imagem carregada")
            except Exception as e:
                messagebox.showerror("Imagem",str(e),parent=win)
        def remove():
            image[0]=""
            status.set("Sem imagem")
        ttk.Label(frame,text="Imagem aérea de localização").pack(anchor="w",pady=(10,0))
        ttk.Label(frame,textvariable=status).pack(anchor="w")
        ttk.Button(frame,text="Escolher imagem",command=choose).pack(fill="x")
        ttk.Button(frame,text="Remover imagem",command=remove).pack(fill="x")
        def apply():
            try:
                n=int(scale.get()) if scale.get().strip() else 0
                if n<0:
                    raise ValueError("A escala deve ser positiva ou automática.")
                candidate=replace(self.project,show_hatch=hatch.get(),show_dimensions=dims.get(),
                                  plan_scale=n,sheet_size=sheet.get(),aerial_image=image[0])
                resolve(candidate)
                self.project=candidate
                win.destroy()
            except ValueError as e:
                messagebox.showerror("Escala",str(e),parent=win)
        ttk.Button(frame,text="Aplicar",command=apply).pack(fill="x",pady=(12,0))

    def confrontantes(self):
        self.collect()
        if len(self.project.vertices)<3:
            raise ValueError("Cadastre pelo menos três vértices.")
        win=tk.Toplevel(self)
        win.title("Confrontantes por segmento")
        win.geometry("760x480")
        win.transient(self)
        win.grab_set()
        frame=ttk.Frame(win,padding=12)
        frame.pack(fill="both",expand=True)
        ttk.Label(frame,text="Selecione um ou mais segmentos e informe o confrontante.").pack(anchor="w")
        tree=ttk.Treeview(frame,columns=("side","neighbor"),show="headings",selectmode="extended")
        tree.heading("side",text="Segmento")
        tree.heading("neighbor",text="Confrontante")
        tree.column("side",width=150)
        tree.column("neighbor",width=500)
        tree.pack(fill="both",expand=True,pady=8)
        vertices=self.project.vertices.copy()
        for i,a in enumerate(vertices):
            b=vertices[(i+1)%len(vertices)]
            tree.insert("","end",iid=str(i),values=(a.name+" - "+b.name,a.neighbor or "A informar"))
        value=tk.StringVar()
        choices=sorted({v.neighbor for v in vertices if v.neighbor})
        entry=ttk.Combobox(frame,textvariable=value,values=choices)
        entry.pack(fill="x")
        dirty=[False]
        value.trace_add("write",lambda *args:dirty.__setitem__(0,True))
        def select(event=None):
            selected=tree.selection()
            value.set(vertices[int(selected[0])].neighbor if len(selected)==1 else "")
            dirty[0]=False
        tree.bind("<<TreeviewSelect>>",select)
        def assign():
            for item in tree.selection():
                i=int(item)
                vertices[i]=replace(vertices[i],neighbor=value.get().strip())
                tree.set(item,"neighbor",vertices[i].neighbor or "A informar")
            dirty[0]=False
        def apply():
            if dirty[0]:
                assign()
            self.project=replace(self.project,vertices=vertices)
            self.move_history.clear()
            self.load_fields()
            self.view.sync()
            win.destroy()
        bar=ttk.Frame(frame)
        bar.pack(fill="x",pady=8)
        ttk.Button(bar,text="Aplicar aos selecionados",command=assign).pack(side="left")
        ttk.Button(bar,text="Salvar confrontantes",command=apply).pack(side="right")
        ttk.Button(bar,text="Cancelar",command=win.destroy).pack(side="right",padx=5)

    def edit_layers(self):
        from sheet_blocks import LAYERS
        self.collect()
        win=tk.Toplevel(self)
        win.title("Camadas da planta")
        win.transient(self)
        win.grab_set()
        frame=ttk.Frame(win,padding=16)
        frame.pack(fill="both",expand=True)
        variables={}
        for key,label in LAYERS.items():
            variables[key]=tk.BooleanVar(value=self.project.layer_visibility.get(key,True))
            ttk.Checkbutton(frame,text=label,variable=variables[key]).pack(anchor="w")
        def apply():
            self.project=replace(self.project,layer_visibility={k:v.get() for k,v in variables.items()})
            win.destroy()
        def show_all():
            for var in variables.values():
                var.set(True)
        ttk.Button(frame,text="Mostrar todas",command=show_all).pack(fill="x",pady=(10,0))
        ttk.Button(frame,text="Aplicar",command=apply).pack(fill="x",pady=4)

    def edit_sheet(self):
        from sheet_editor import SheetEditor
        self.collect()
        resolve(self.project)
        def apply(offsets):
            self.project=replace(self.project,sheet_offsets=offsets)
        SheetEditor(self,self.project,apply)

    def export_word(self):
        from word_export import export_memorial_docx
        self.collect()
        calculate(self.project)
        if memorial_stale(self.project):
            if not messagebox.askyesno("Memorial desatualizado",
                    "Os dados mudaram. Exportar o memorial regenerado?",parent=self):
                return
        path=filedialog.asksaveasfilename(defaultextension=".docx",filetypes=[("Word","*.docx")])
        if path:
            export_memorial_docx(self.project,path)
            messagebox.showinfo("Word","Memorial Word exportado.",parent=self)

    def export_cad(self):
        from cad_export import export_dxf
        self.collect()
        calculate(self.project)
        path=filedialog.asksaveasfilename(defaultextension=".dxf",filetypes=[("CAD DXF","*.dxf")])
        if path:
            export_dxf(self.project,path)
            messagebox.showinfo("DXF","Arquivo exportado em coordenadas UTM, em metros.")

    def export(self):
        self.collect()
        calculate(self.project)
        if memorial_stale(self.project):
            if not messagebox.askyesno("Memorial desatualizado",
                    "Os dados mudaram. Exportar o memorial regenerado?",parent=self):
                return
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
    App().mainloop()
