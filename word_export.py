"""Memorial editável em formato Word DOCX."""
import re
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Mm, Pt
from documents import memorial_sections

def export_memorial_docx(project,path):
    doc=Document()
    section=doc.sections[0]
    section.page_width=Mm(210)
    section.page_height=Mm(297)
    section.left_margin=Mm(30)
    section.top_margin=Mm(30)
    section.right_margin=Mm(20)
    section.bottom_margin=Mm(20)
    style=doc.styles["Normal"]
    style.font.name="Times New Roman"
    style.font.size=Pt(12)
    style.paragraph_format.space_after=Pt(8)
    style.paragraph_format.line_spacing=1.3
    terms={v.name for v in project.vertices}
    terms.update(v.neighbor for v in project.vertices if v.neighbor)
    if project.owner:
        terms.add(project.owner)
    pattern=re.compile("("+"|".join(re.escape(t) for t in sorted(terms,key=len,reverse=True) if t)+")")
    sections=memorial_sections(project)
    for text,heading in sections:
        p=doc.add_paragraph()
        coordinate=bool(re.search(r"\s+E\s*=.*\s+N\s*=",text))
        if heading or coordinate:
            p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next=heading
            if coordinate:
                p.paragraph_format.space_after=Pt(2)
        else:
            p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
        for i,part in enumerate(pattern.split(text)):
            run=p.add_run(part)
            run.bold=heading or bool(i%2)
            if text=="MEMORIAL DESCRITIVO":
                run.font.size=Pt(16)
    doc.save(str(path))
