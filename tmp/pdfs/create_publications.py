from pathlib import Path
import re
from xml.sax.saxutils import escape
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, KeepTogether, PageBreak
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4
from pypdf import PdfReader

out = Path('output/pdf/ojoung-kwon-publications-2026.pdf')
fonts = Path('/System/Library/Fonts/Supplemental')
for name, fn in [('Body','Arial.ttf'),('BodyBold','Arial Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(fonts/fn)))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='BodyBold',italic='Body',boldItalic='BodyBold')
ink = HexColor('#263340')
styles = {
 'title':ParagraphStyle('title',fontName='BodyBold',fontSize=22,leading=27,textColor=ink,spaceAfter=5),
 'subtitle':ParagraphStyle('subtitle',fontName='Body',fontSize=10,leading=14,textColor=HexColor('#64717e'),spaceAfter=19),
 'section':ParagraphStyle('section',fontName='BodyBold',fontSize=13,leading=18,textColor=ink,spaceAfter=13),
 'paper':ParagraphStyle('paper',fontName='Body',fontSize=10,leading=14.2,textColor=ink,spaceAfter=12),
}
s = Path('papers.md').read_text()
journal = s.split('## Journal papers\n',1)[1].split('## Refereed conference papers without journal version',1)[0]
conference = s.split('## Refereed conference papers without journal version\n',1)[1].split('## Submitted',1)[0]
def entries(section):
 return {int(m.group(1)):m.group(2).strip() for m in re.finditer(r'^(\d+)\\\.\s+(.*?)(?=^\d+\\\.|\Z)',section,re.M|re.S)}
j = entries(journal)
c = entries(conference)
def markup(text):
 text=text.replace('\\\\alpha','α').replace('\\alpha','α')
 # Balanced parentheses in author URLs must remain part of the hyperlink.
 pattern=r'\[([^\]]+)\]\(((?:[^()\s]|\([^()]*\))+)\)'
 parts=[]; pos=0
 for m in re.finditer(pattern,text):
  parts.append(escape(text[pos:m.start()]))
  parts.append('<a href="'+escape(m.group(2),{'"':'&quot;'})+'" color="#28667d">'+escape(m.group(1))+'</a>')
  pos=m.end()
 parts.append(escape(text[pos:]))
 return ''.join(parts)
def paper(number, text):
 lines=text.splitlines()
 # Bold only the title, preserving existing author line breaks and all links.
 first=lines[0]
 if ' (with ' in first:
  title,authors=first.split(' (with ',1)
  first='<b>'+markup(title)+'</b> '+markup('(with '+authors)
 else:
  first='<b>'+markup(first.strip())+'</b>'
 rendered=[first]+[markup(line.strip()) for line in lines[1:]]
 return KeepTogether([Paragraph('<b>'+str(number)+'.</b> '+ '<br/>'.join(rendered),styles['paper'])])
story=[Paragraph('O-joung Kwon',styles['title']),Paragraph('Publications · 2026',styles['subtitle']),Paragraph('Journal papers',styles['section'])]
for n in range(53,47,-1): story.append(paper(n,j[n]))
story.extend([PageBreak(),Paragraph('Journal papers (continued)',styles['section'])])
for n in range(47,44,-1): story.append(paper(n,j[n]))
story.extend([Spacer(1,10),Paragraph('Refereed conference papers',styles['section'])])
for n in [11,10,9]: story.append(paper(n,c[n]))
def footer(canv,doc):
 canv.setStrokeColor(HexColor('#d9e1e6'));canv.setLineWidth(.5)
 canv.line(43,39,A4[0]-43,39)
 canv.setFont('Body',8);canv.setFillColor(HexColor('#6c7884'))
 canv.drawString(43,26,'O-joung Kwon | Publications')
 canv.drawRightString(A4[0]-43,26,str(doc.page))
doc=SimpleDocTemplate(str(out),pagesize=A4,rightMargin=43,leftMargin=43,topMargin=42,bottomMargin=53,title='O-joung Kwon - Publications (2026)',author='O-joung Kwon')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
r=PdfReader(out)
assert len(r.pages)==2,len(r.pages)
text='\n'.join(p.extract_text() for p in r.pages)
for n,entry in [(n,j[n]) for n in range(53,44,-1)]+[(n,c[n]) for n in [11,10,9]]:
 title=entry.splitlines()[0].split(' (with ')[0].replace('\\\\alpha','α').replace('\\alpha','α')
 assert ' '.join(title.split()) in ' '.join(text.split()),(n,title)
links=[a.get_object()['/A']['/URI'] for p in r.pages for a in p.get('/Annots',[]) if '/A' in a.get_object()]
assert len([u for u in links if 'arxiv.org' in u])==12
print(str(out.resolve()))
print('Verified 12 papers across 2 pages;',len(links),'clickable links.')
