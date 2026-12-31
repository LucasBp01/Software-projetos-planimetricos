"""Tipografia e paginação do memorial em A4."""
import re
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, KeepTogether, HRFlowable

def render_memorial(project,sections,path):
    doc=SimpleDocTemplate(str(path),pagesize=A4,leftMargin=30*mm,rightMargin=20*mm,
                          topMargin=30*mm,bottomMargin=20*mm,title="Memorial descritivo")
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
    centered=ParagraphStyle("signature",fontName="Times-Roman",fontSize=12,leading=15,
                            alignment=TA_CENTER,spaceAfter=4)
    story=[]
    i=0
    while i<len(sections):
        text,is_heading=sections[i]
        if text.strip() and set(text.strip())=={"_"} and i+1<len(sections):
            preceding=[story.pop()] if story else []
            story.append(KeepTogether(preceding+[
                Spacer(1,30*mm),
                HRFlowable(width=75*mm,thickness=.6,color="black",hAlign="CENTER"),
                Spacer(1,2*mm),
                Paragraph(escape(sections[i+1][0]),centered)
            ]))
            i+=2
            continue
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
    def footer(c,document):
        c.setFont("Helvetica",9)
        c.drawRightString(A4[0]-20*mm,13*mm,str(document.page))
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
