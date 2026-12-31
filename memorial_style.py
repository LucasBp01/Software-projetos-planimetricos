"""Tipografia e paginação do memorial em A4."""
import re
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, KeepTogether

def render_memorial(project,sections,path):
    doc=SimpleDocTemplate(str(path),pagesize=A4,leftMargin=25*mm,rightMargin=25*mm,
                          topMargin=25*mm,bottomMargin=22*mm,title="Memorial descritivo")
    body=ParagraphStyle("body",fontName="Times-Roman",fontSize=12,leading=16,
                        alignment=TA_JUSTIFY,spaceAfter=9)
    heading=ParagraphStyle("heading",fontName="Times-Bold",fontSize=12,leading=16,
                           alignment=TA_CENTER,spaceBefore=8,spaceAfter=8,keepWithNext=True)
    title=ParagraphStyle("title",parent=heading,fontName="Times-Roman",fontSize=16,leading=20,
                         spaceAfter=18)
    coords=ParagraphStyle("coordinates",fontName="Times-Roman",fontSize=11,leading=15,
                          alignment=TA_CENTER,spaceAfter=10)
    terms={v.name for v in project.vertices}
    terms.update(v.neighbor for v in project.vertices if v.neighbor)
    if project.owner: terms.add(project.owner)
    pattern=re.compile("("+"|".join(re.escape(t) for t in sorted(terms,key=len,reverse=True) if t)+
                       r"|\d[\d.,]*\s*(?:m²|m\b)|\d{3}°\d{2}'\d{2}″"+")")
    def emphasize(text):
        return "".join("<b>"+escape(part)+"</b>" if i%2 else escape(part)
                       for i,part in enumerate(pattern.split(text)))
    story=[]
    i=0
    while i<len(sections):
        text,is_heading=sections[i]
        if text=="MEMORIAL DESCRITIVO":
            story.append(Paragraph(escape(text),title))
        elif is_heading:
            story.append(Paragraph(escape(text),heading))
        elif re.search(r"\s+E\s*=.*\s+N\s*=",text):
            group=[]
            while i<len(sections) and re.search(r"\s+E\s*=.*\s+N\s*=",sections[i][0]):
                group.append(escape(sections[i][0]))
                i+=1
            story.append(Paragraph("<br/>".join(group),coords))
            continue
        else:
            story.append(Paragraph(emphasize(text).replace("\n","<br/>"),body))
        i+=1
    if len(story)>=3 and any("_" in t for t,_ in sections[-3:]):
        last=story[-3:]
        story=story[:-3]+[KeepTogether(last)]
    def footer(c,document):
        c.setFont("Helvetica",9)
        c.drawRightString(A4[0]-25*mm,13*mm,str(document.page))
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
