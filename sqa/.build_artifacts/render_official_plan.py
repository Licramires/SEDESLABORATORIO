import hashlib
_real_md5=hashlib.md5
def _md5(data=b'',**kwargs): return _real_md5(data)
hashlib.md5=_md5
from docx import Document
from docx.oxml.ns import qn
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import BaseDocTemplate,PageTemplate,Frame,Paragraph,Spacer,PageBreak,Table,TableStyle
from reportlab.platypus.tableofcontents import TableOfContents
from xml.sax.saxutils import escape
from pathlib import Path
from docx.text.paragraph import Paragraph as DParagraph
from docx.table import Table as DTable
src=Path(r'sqa\entrega final\TEST_PLAN_SI_LAB_OFICIAL_2026-12-11.docx'); out=src.with_suffix('.pdf')
pdfmetrics.registerFont(TTFont('Arial','C:/Windows/Fonts/arial.ttf')); pdfmetrics.registerFont(TTFont('Arial-Bold','C:/Windows/Fonts/arialbd.ttf'))
W,H=letter; L=.78*inch; R=.72*inch; T=.72*inch; B=.7*inch
blue=colors.HexColor('#183F60'); gray=colors.HexColor('#5F6E7D')
s=getSampleStyleSheet()
s.add(ParagraphStyle(name='BodyX',fontName='Arial',fontSize=9.1,leading=11.8,spaceAfter=4.2,textColor=colors.HexColor('#202A33')))
s.add(ParagraphStyle(name='H1X',fontName='Arial-Bold',fontSize=15,leading=18,spaceBefore=9,spaceAfter=5,textColor=blue,keepWithNext=True))
s.add(ParagraphStyle(name='H2X',fontName='Arial-Bold',fontSize=11,leading=13,spaceBefore=6,spaceAfter=3,textColor=blue,keepWithNext=True))
s.add(ParagraphStyle(name='H3X',fontName='Arial-Bold',fontSize=10,leading=12,spaceBefore=5,spaceAfter=3,textColor=blue,keepWithNext=True))
s.add(ParagraphStyle(name='CoverTitleX',fontName='Arial-Bold',fontSize=27,leading=32,alignment=TA_CENTER,textColor=blue,spaceAfter=8))
s.add(ParagraphStyle(name='CoverSubX',fontName='Arial',fontSize=10.5,leading=15,alignment=TA_CENTER,spaceAfter=3))
s.add(ParagraphStyle(name='TOC0X',fontName='Arial-Bold',fontSize=9,leading=12,leftIndent=0,spaceBefore=2,textColor=blue))
s.add(ParagraphStyle(name='TOC1X',fontName='Arial',fontSize=8.5,leading=11,leftIndent=14,spaceBefore=1,textColor=colors.HexColor('#33414F')))
s.add(ParagraphStyle(name='CellX',fontName='Arial',fontSize=7,leading=8.6,textColor=colors.HexColor('#202A33')))
s.add(ParagraphStyle(name='CellHeadX',fontName='Arial-Bold',fontSize=7.1,leading=8.5,textColor=colors.white))
class PlanDoc(BaseDocTemplate):
 def __init__(self,path):
  super().__init__(path,pagesize=letter,leftMargin=L,rightMargin=R,topMargin=T,bottomMargin=B)
  self.addPageTemplates(PageTemplate(id='all',frames=Frame(L,B,W-L-R,H-T-B,id='f',leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0),onPage=self.decorate))
  self.toc=TableOfContents(); self.toc.levelStyles=[s['TOC0X'],s['TOC1X']]; self.toc.dotsMinLevel=0
 def decorate(self,c,d):
  if d.page>1:
   c.saveState(); c.setFont('Arial',7.2); c.setFillColor(gray); c.drawRightString(W-R,H-.4*inch,'SI_Lab  |  PLAN DE PRUEBAS OFICIAL'); c.setStrokeColor(colors.HexColor('#D8E1E8')); c.line(L,H-.47*inch,W-R,H-.47*inch); c.drawCentredString(W/2,.34*inch,f'SQA  •  SI_Lab  |  Página {d.page}'); c.restoreState()
 def afterFlowable(self,f):
  if isinstance(f,Paragraph) and hasattr(f,'toclevel'):
   txt=f.getPlainText(); key='p%d-%s'%(self.page,str(abs(hash(txt)))[:6]); self.canv.bookmarkPage(key); self.canv.addOutlineEntry(txt,key,f.toclevel,False); self.notify('TOCEntry',(f.toclevel,txt,self.page))
def rtext(p):
 out=[]
 for r in p.runs:
  x=escape(r.text).replace('\n','<br/>')
  if r.bold:x='<b>'+x+'</b>'
  if r.italic:x='<i>'+x+'</i>'
  out.append(x)
 return ''.join(out) or escape(p.text).replace('\n','<br/>')
def mkcell(c,head): return Paragraph('<br/>'.join(escape(z) for z in c.text.split('\n')),s['CellHeadX' if head else 'CellX'])
def mktable(t):
 n=len(t.columns); vals=[[mkcell(c,i==0) for c in row.cells] for i,row in enumerate(t.rows)]; avail=W-L-R
 weights={2:[.36,.64],3:[.22,.56,.22],4:[.13,.13,.54,.20],5:[.06,.31,.10,.11,.42]}.get(n,[1/n]*n)
 tb=Table(vals,colWidths=[avail*x for x in weights],repeatRows=1,hAlign='LEFT',splitByRow=1)
 cmds=[('BACKGROUND',(0,0),(-1,0),blue),('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),.35,colors.HexColor('#C7D4DE')),('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4),('TOPPADDING',(0,0),(-1,-1),3.5),('BOTTOMPADDING',(0,0),(-1,-1),3.5)]
 for i in range(2,len(vals),2):cmds.append(('BACKGROUND',(0,i),(-1,i),colors.HexColor('#EEF4F8')))
 tb.setStyle(TableStyle(cmds)); return tb
d=Document(src); story=[]
for el in d.element.body:
 tag=el.tag.split('}')[-1]
 if tag=='p':
  p=DParagraph(el,d); txt=p.text.strip(); style=p.style.name if p.style else ''
  if not txt:
   if el.xpath('.//w:br[@w:type="page"]'):story.append(PageBreak())
   continue
  if txt=='Índice':story.extend([Paragraph(txt,s['H1X']),('toc',)]);continue
  if style=='Title' and txt=='TEST PLAN':story.extend([Spacer(1,2.1*inch),Paragraph(txt,s['CoverTitleX'])]);continue
  if style=='Title' and txt=='SI_Lab':story.append(Paragraph('<font color="#147E91"><b>SI_Lab</b></font>',ParagraphStyle('BrandX',parent=s['CoverTitleX'],fontSize=21,leading=26)));continue
  if style=='Subtitle':story.append(Paragraph(rtext(p),s['CoverSubX'])); story.append(Spacer(1,14));continue
  if style.startswith('Heading 1'):
   q=Paragraph(escape(txt),s['H1X']);q.toclevel=0;story.append(q);continue
  if style.startswith('Heading 2'):
   q=Paragraph(escape(txt),s['H2X']);q.toclevel=1;story.append(q);continue
  if style.startswith('Heading 3'):story.append(Paragraph(escape(txt),s['H3X']));continue
  if style=='List Bullet':story.append(Paragraph('•&nbsp; '+rtext(p),ParagraphStyle('Bul'+str(len(story)),parent=s['BodyX'],leftIndent=12,firstLineIndent=-8)));continue
  story.append(Paragraph(rtext(p),s['BodyX']))
 elif tag=='tbl':story.extend([mktable(DTable(el,d)),Spacer(1,4)])
pdf=PlanDoc(str(out)); flow=[pdf.toc if isinstance(x,tuple) and x[0]=='toc' else x for x in story]; pdf.multiBuild(flow,maxPasses=5)
print(out.resolve(),out.stat().st_size)

