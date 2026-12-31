"""Importação de vértices UTM em tabelas de texto."""
import csv
import io
import math
from pathlib import Path
from model import Vertex

def read_vertices(path):
    raw=Path(path).read_bytes()
    if raw.startswith((bytes([255,254]),bytes([254,255]))):
        text=raw.decode("utf-16")
    else:
        try:
            text=raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            text=raw.decode("cp1252")
    lines=[line.strip() for line in text.splitlines() if line.strip() and not line.lstrip().startswith("#")]
    if not lines:
        raise ValueError("Arquivo vazio.")
    first=lines[0]
    delimiter=";" if ";" in first else "\t" if "\t" in first else "," if "," in first and (len(first.split())<3 or first.split()[0].endswith(",")) else None
    rows=list(csv.reader(lines,delimiter=delimiter)) if delimiter else [line.split() for line in lines]
    aliases={"codigo":"name","código":"name","vertice":"name","vértice":"name","id":"name",
             "e":"e","este":"e","leste":"e","n":"n","norte":"n",
             "confrontante":"neighbor","confrontacao":"neighbor","confrontação":"neighbor"}
    header=[aliases.get(v.strip().lower()) for v in rows[0]]
    if "e" in header and "n" in header:
        mapping={key:i for i,key in enumerate(header) if key}
        rows=rows[1:]
    else:
        mapping={"name":0,"e":1,"n":2,"neighbor":3}
    vertices=[]
    for number,row in enumerate(rows,1):
        try:
            def field(key,default=""):
                index=mapping.get(key)
                return row[index].strip() if index is not None and index<len(row) else default
            name=field("name") or f"P{number}"
            e=float(field("e").replace(",","."))
            n=float(field("n").replace(",","."))
            if not math.isfinite(e) or not math.isfinite(n):
                raise ValueError()
            vertices.append(Vertex(name,e,n,field("neighbor")))
        except (ValueError,IndexError):
            raise ValueError(f"Coordenadas inválidas na linha de dados {number}.") from None
    if len(vertices)<3:
        raise ValueError("São necessários pelo menos três vértices.")
    if len({v.name for v in vertices})!=len(vertices):
        raise ValueError("Há códigos de vértices repetidos.")
    return vertices
