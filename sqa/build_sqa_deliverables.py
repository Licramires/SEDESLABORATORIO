from pathlib import Path
from collections import Counter, defaultdict
from datetime import date
from openpyxl import load_workbook, Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, DoughnutChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.utils import get_column_letter
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image as RLImage, KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import json, textwrap, re, sys

ROOT=Path(r'C:\Users\Usuario\OneDrive\Desktop\SEDESLABORATORIO')
SQA=ROOT/'sqa'
EVID=SQA/'evidencias_calidad'
EVID.mkdir(parents=True,exist_ok=True)
BLUE='#12304A'; TEAL='#12A6A0'; LIGHT='#EAF1F5'; MID='#62798B'; WHITE='#FFFFFF'; RED='#C2413B'; AMBER='#D08A28'; GREEN='#20845E'
PYP=Path(r'C:\Users\Usuario\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe')

# Load the authoritative current case register and bug closure evidence.
case_path=SQA/'TEST_CASES_PROYECTO_EJECUTADOS 1 1.xlsx'
wb=load_workbook(case_path,data_only=True)
sh=wb['Casos de prueba']
cases=[]
for row in sh.iter_rows(min_row=3,values_only=True):
    if row[1]: cases.append({'id':str(row[1]),'title':str(row[2] or ''),'module':str(row[7] or ''),'status':str(row[6] or ''),'date':str(row[12] or ''),'initial':str(row[14] or row[6] or ''),'rerun':str(row[15] or ''),'source':str(row[16] or ''),'expected':str(row[5] or ''),'actual':str(row[10] or ''),'evidence':str(row[11] or '')})
status=Counter(c['status'] for c in cases)
modules=Counter(c['module'] for c in cases)
assert len(cases)==183, len(cases)
assert status['Exitoso']==182 and status['Fallido']==1, status
assert status['Pendiente']==0, status
pass_all=status['Exitoso']/len(cases)
pass_executed=status['Exitoso']/(status['Exitoso']+status['Fallido'])

# Captures of real source excerpts and the current Release build.
font_regular='C:/Windows/Fonts/arial.ttf'; font_bold='C:/Windows/Fonts/arialbd.ttf'; font_mono='C:/Windows/Fonts/consola.ttf'
def pil_font(path,size):
    try:return ImageFont.truetype(path,size)
    except:return ImageFont.load_default()
def code_capture(rel,start,end,out,title):
    path=ROOT/rel; lines=path.read_text(encoding='utf-8-sig').splitlines()
    selected=lines[start-1:end]
    width=1700; line_h=26; header_h=104; pad=42; height=header_h+pad*2+line_h*len(selected)
    im=Image.new('RGB',(width,height),'#F5F8FA'); d=ImageDraw.Draw(im)
    d.rectangle((0,0,width,header_h),fill=BLUE)
    d.text((pad,18),title,font=pil_font(font_bold,30),fill=WHITE)
    d.text((pad,61),f'{rel}  |  líneas {start}-{end}',font=pil_font(font_regular,20),fill='#B9D5E2')
    mono=pil_font(font_mono,18)
    for i,line in enumerate(selected):
        y=header_h+pad+i*line_h
        d.text((pad,y),f'{start+i:04d}',font=mono,fill='#72879A')
        d.text((pad+72,y),line[:145],font=mono,fill='#18344A')
    im.save(out)
    return str(out)

img_service=code_capture('Application/Tramites/DecisionesTramite.cs',20,58,EVID/'captura_coordinacion_acciones.png','Acciones desacopladas y transacción')
img_action=code_capture('Application/Tramites/Acciones/RevisarDocumentacion.cs',10,39,EVID/'captura_regla_revision_documental.png','Reglas de revisión documental')
img_di=code_capture('Infrastructure/RegistroServicios.cs',10,55,EVID/'captura_inyeccion_dependencias.png','Composición de servicios por contratos')
img_validation=code_capture('Infrastructure/ValidacionCampos.cs',1,49,EVID/'captura_validaciones_compartidas.png','Validaciones compartidas de entrada')

build_txt=(SQA/'build-release-2026-12-04.txt').read_text(encoding='utf-8-sig',errors='replace')
# Construct a legible capture from exact captured build output.
lines=build_txt.strip().splitlines()
img=Image.new('RGB',(1700,520),'#101C27');d=ImageDraw.Draw(img)
d.rectangle((0,0,1700,70),fill=BLUE);d.text((42,20),'Compilación Release - 04/12/2026',font=pil_font(font_bold,28),fill=WHITE)
for i,line in enumerate(lines[:12]):d.text((42,96+i*34),line[:130],font=pil_font(font_mono,20),fill='#D8E5EC')
img_build=EVID/'captura_compilacion_release.png';img.save(img_build)

# Charts based on the latest register states.
def chart_status(path):
    W,H=1500,520; im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im)
    d.text((46,24),'Estado actual de los casos de prueba',font=pil_font(font_bold,32),fill=BLUE)
    vals=[('Exitoso',status['Exitoso'],GREEN),('Fallido histórico por recertificar',status['Fallido'],RED),('Pendiente',status['Pendiente'],AMBER)]
    total=len(cases);x=55;y=110;barw=1390;barh=70;pos=x
    for label,n,col in vals:
        w=barw*n/total if total else 0
        if w>0:d.rounded_rectangle((pos,y,pos+w,y+barh),radius=16,fill=col)
        pos+=w
    y2=230
    for label,n,col in vals:
        d.ellipse((58,y2+4,80,y2+26),fill=col)
        pct=n/total*100
        d.text((98,y2),f'{label}: {n} ({pct:.1f}%)',font=pil_font(font_regular,26),fill='#263D50')
        y2+=72
    d.text((55,460),'Total registrado: 183. Ocho casos antes pendientes fueron reejecutados manualmente y reportados exitosos el 04/12/2026.',font=pil_font(font_regular,20),fill=MID)
    im.save(path)
def chart_modules(path):
    sortedmods=sorted(modules.items(),key=lambda kv:kv[1],reverse=True)
    W,H=1500, max(600,100+len(sortedmods)*48); im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im)
    d.text((40,20),'Casos registrados por módulo',font=pil_font(font_bold,32),fill=BLUE)
    label_font=pil_font(font_regular,20);nfont=pil_font(font_bold,18)
    maxv=max(v for _,v in sortedmods);left=360;right=1380;top=90;rowh=46
    for i,(m,n) in enumerate(sortedmods):
        y=top+i*rowh;d.text((40,y+7),m,font=label_font,fill='#263D50')
        w=(right-left)*n/maxv
        d.rounded_rectangle((left,y,left+w,y+30),radius=8,fill=TEAL)
        d.text((left+w+14,y+5),str(n),font=nfont,fill=BLUE)
    im.save(path)
def chart_quality(path):
    W,H=1500,520;im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im)
    d.text((48,24),'Indicadores disponibles y su fecha',font=pil_font(font_bold,32),fill=BLUE)
    items=[('Compilación Release actual','0 errores / 0 advertencias',GREEN),('Regresión servidor (26/10)','389 / 389 aprobadas',TEAL),('Pruebas JavaScript (26/10)','28 aprobadas',TEAL),('Bugs reportados en campaña','3 / 3 corregidos y verificados',GREEN)]
    for i,(a,b,c) in enumerate(items):
        y=100+i*92;d.rounded_rectangle((45,y,1450,y+68),radius=14,fill='#F0F5F7',outline='#D7E2E7',width=2)
        d.ellipse((68,y+23,91,y+46),fill=c);d.text((112,y+14),a,font=pil_font(font_bold,22),fill=BLUE);d.text((805,y+14),b,font=pil_font(font_regular,22),fill='#263D50')
    d.text((48,475),'La compilación es del 04/12/2026; las pruebas automatizadas y cierre de bugs corresponden al 26/10/2026.',font=pil_font(font_regular,19),fill=MID)
    im.save(path)
img_status=EVID/'grafico_estado_casos.png';chart_status(img_status)
img_modules=EVID/'grafico_casos_modulo.png';chart_modules(img_modules)
img_quality=EVID/'grafico_indicadores_calidad.png';chart_quality(img_quality)

# Metrics workbook with source-linked counts, module breakdown and charts.
metrics=SQA/'Metricas_Calidad_SI_Lab.xlsx'
mw=Workbook();out=mw.active;out.title='Resumen'
out.sheet_view.showGridLines=False
out.merge_cells('A1:F1');out['A1']='SI_Lab - Métricas de calidad SQA';out['A1'].font=Font(name='Aptos Display',size=18,bold=True,color='FFFFFF');out['A1'].fill=PatternFill('solid',fgColor='12304A');out['A1'].alignment=Alignment(vertical='center');out.row_dimensions[1].height=34
out['A3']='Fecha de corte';out['B3']='04/12/2026';out['A4']='Ámbito';out['B4']='Local; sin pruebas de producción'
for r in [3,4]:out.cell(r,1).font=Font(bold=True,color='12304A');out.cell(r,2).font=Font(color='163044')
for j,h in enumerate(['Indicador','Valor','Base / interpretación'],1):out.cell(6,j,h)
metric_rows=[('Casos registrados',len(cases),'Conteo de IDs en la hoja Casos de prueba'),('Exitosos actuales',status['Exitoso'],'Incluye 8 ejecuciones manuales reportadas por el usuario y PUB-EXT-09 reejecutado'),('Fallido histórico por recertificar',status['Fallido'],'E2E-EXT-04: BUG-01/02 cerrados; falta recertificar matriz completa'),('Pendientes',status['Pendiente'],'Conteo actual en registro'),('Tasa de éxito sobre total',pass_all,'Exitosos / casos registrados'),('Tasa de éxito entre casos con resultado final',pass_executed,'Exitosos / (exitosos + fallo histórico)'),('Bugs corregidos y verificados',3,'Cierre dirigido documentado el 26/10/2026'),('Compilación Release actual','0 errores / 0 advertencias','Compilación local del 04/12/2026'),('Regresión de servidor','389/389 aprobadas','Evidencia histórica del 26/10/2026'),('Pruebas JavaScript','28 aprobadas','Evidencia histórica del 26/10/2026')]
for i,row in enumerate(metric_rows,7):
    for j,val in enumerate(row,1):out.cell(i,j,val)
    if row[0].startswith('Tasa'):out.cell(i,2).number_format='0.0%'
for c in out[6]:c.fill=PatternFill('solid',fgColor='12304A');c.font=Font(bold=True,color='FFFFFF');c.alignment=Alignment(wrap_text=True,vertical='center')
for row in out.iter_rows(min_row=7,max_row=6+len(metric_rows),max_col=3):
    for c in row:c.alignment=Alignment(wrap_text=True,vertical='center');c.border=Border(bottom=Side(style='thin',color='D4DEE5'))
    if row[0].row%2: 
        for c in row:c.fill=PatternFill('solid',fgColor='F2F6F8')
for col,width in {'A':40,'B':32,'C':92,'D':3,'E':3,'F':3}.items():out.column_dimensions[col].width=width
out.freeze_panes='A7'
# visual doughnut chart uses the current status counts
out['E6']='Estado';out['F6']='Casos'
for r,(lab,n) in enumerate([('Exitoso',status['Exitoso']),('Fallo histórico',status['Fallido']),('Pendiente',status['Pendiente'])],7):out.cell(r,5,lab);out.cell(r,6,n)
dough=DoughnutChart();dough.title='Estado actual';dough.add_data(Reference(out,min_col=6,min_row=6,max_row=9),titles_from_data=True);dough.set_categories(Reference(out,min_col=5,min_row=7,max_row=9));dough.height=8;dough.width=12;dough.holeSize=55;dough.dataLabels=DataLabelList();dough.dataLabels.showPercent=True;out.add_chart(dough,'E11')
ms=mw.create_sheet('Casos por módulo');ms.sheet_view.showGridLines=False
ms.append(['Módulo','Casos','% del total'])
for module,n in sorted(modules.items(),key=lambda x:x[0].lower()):ms.append([module,n,n/len(cases)])
for c in ms[1]:c.fill=PatternFill('solid',fgColor='12304A');c.font=Font(bold=True,color='FFFFFF')
for r in range(2,ms.max_row+1):ms.cell(r,3).number_format='0.0%';
for col,width in {'A':32,'B':14,'C':18}.items():ms.column_dimensions[col].width=width
bc=BarChart();bc.type='bar';bc.style=10;bc.title='Casos por módulo';bc.y_axis.title='Módulo';bc.x_axis.title='Cantidad';bc.add_data(Reference(ms,min_col=2,min_row=1,max_row=ms.max_row),titles_from_data=True);bc.set_categories(Reference(ms,min_col=1,min_row=2,max_row=ms.max_row));bc.height=10;bc.width=18;bc.legend=None;ms.add_chart(bc,'E2');ms.freeze_panes='A2';ms.auto_filter.ref=ms.dimensions
src=mw.create_sheet('Fuentes y notas');src.append(['Fuente','Fecha','Uso / límite'])
for row in [
 ['sqa/TEST_CASES_PROYECTO_EJECUTADOS 1 1.xlsx','Actualizado 04/12/2026','Base de 183 casos; las ejecuciones nuevas reportadas por el usuario se identifican separadamente.'],
 ['outputs/bugs-20261026/verificacion.json','26/10/2026','389 pruebas servidor, 28 JavaScript, cierre de BUG-01 a BUG-03 y límites del retest.'],
 ['docs/CIERRE_BUGS_2026-10-26.md','26/10/2026','Descripción de correcciones y validación dirigida.'],
 ['dotnet build Release - sqa/build-release-2026-12-04.txt','04/12/2026','Compilación actual del código. No equivale a reejecutar pruebas automatizadas.'],
 ['Registro de bugs','23/10/2026 y cierres al 26/10/2026','Tres defectos corregidos y verificados según evidencia archivada.']]:src.append(row)
for c in src[1]:c.fill=PatternFill('solid',fgColor='12304A');c.font=Font(bold=True,color='FFFFFF')
for col,width in {'A':70,'B':28,'C':100}.items():src.column_dimensions[col].width=width
for row in src.iter_rows(min_row=2):
 for c in row:c.alignment=Alignment(wrap_text=True,vertical='top')

# Excel tables and metadata
for ws in mw.worksheets:
    ws.sheet_properties.pageSetUpPr.fitToPage=True
    ws.sheet_view.zoomScale=90
mw.calculation.fullCalcOnLoad=True;mw.calculation.forceFullCalc=True
mw.save(metrics)

# PDF typography and shared styles.
font_path='C:/Windows/Fonts/arial.ttf';bold_path='C:/Windows/Fonts/arialbd.ttf'
pdfmetrics.registerFont(TTFont('Arial',font_path));pdfmetrics.registerFont(TTFont('Arial-Bold',bold_path))
styles=getSampleStyleSheet()
styles.add(ParagraphStyle('Cover',parent=styles['Title'],fontName='Arial-Bold',fontSize=25,leading=31,textColor=colors.HexColor(BLUE),alignment=TA_LEFT,spaceAfter=13))
styles.add(ParagraphStyle('Sub',parent=styles['Normal'],fontName='Arial',fontSize=11,leading=17,textColor=colors.HexColor(MID),spaceAfter=12))
styles.add(ParagraphStyle('H',parent=styles['Heading1'],fontName='Arial-Bold',fontSize=16,leading=21,textColor=colors.HexColor(BLUE),spaceBefore=12,spaceAfter=7,keepWithNext=True))
styles.add(ParagraphStyle('H2x',parent=styles['Heading2'],fontName='Arial-Bold',fontSize=12,leading=16,textColor=colors.HexColor(TEAL),spaceBefore=8,spaceAfter=5,keepWithNext=True))
styles.add(ParagraphStyle('Bodyx',parent=styles['BodyText'],fontName='Arial',fontSize=9.3,leading=14,textColor=colors.HexColor('#263D50'),spaceAfter=7))
styles.add(ParagraphStyle('Smallx',parent=styles['BodyText'],fontName='Arial',fontSize=7.1,leading=9,textColor=colors.HexColor('#263D50')))
styles.add(ParagraphStyle('Cellx',parent=styles['BodyText'],fontName='Arial',fontSize=7.6,leading=10,textColor=colors.HexColor('#263D50')))
styles.add(ParagraphStyle('HeaderCellx',parent=styles['BodyText'],fontName='Arial-Bold',fontSize=7.8,leading=10,textColor=colors.white))
styles.add(ParagraphStyle('KPI',parent=styles['BodyText'],fontName='Arial-Bold',fontSize=18,leading=22,textColor=colors.HexColor(BLUE),alignment=TA_CENTER))

def para(txt,style='Bodyx'):
    return Paragraph(str(txt).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('\n','<br/>'),styles[style])
def footer(canvas,doc):
    canvas.saveState();w,h=doc.pagesize
    canvas.setStrokeColor(colors.HexColor('#D7E2E7'));canvas.line(doc.leftMargin,0.55*inch,w-doc.rightMargin,0.55*inch)
    canvas.setFont('Arial',7.5);canvas.setFillColor(colors.HexColor(MID));canvas.drawString(doc.leftMargin,0.34*inch,'SI_Lab | SQA | Corte 04/12/2026')
    canvas.drawRightString(w-doc.rightMargin,0.34*inch,f'Página {doc.page}')
    canvas.restoreState()
def table(data,widths,header=True,fs=8,repeat=1):
    # convert text data to wrapped paragraphs except already paragraphs
    converted=[]
    for ri,row in enumerate(data):
        converted.append([v if isinstance(v,Paragraph) else para(v,'HeaderCellx' if header and ri==0 else 'Cellx') for v in row])
    t=Table(converted,colWidths=widths,repeatRows=repeat if header else 0,hAlign='LEFT',splitByRow=1)
    cmds=[('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('GRID',(0,0),(-1,-1),0.4,colors.HexColor('#D4DEE5'))]
    if header:cmds += [('BACKGROUND',(0,0),(-1,0),colors.HexColor(BLUE)),('TEXTCOLOR',(0,0),(-1,0),colors.white)]
    for ri in range(1 if header else 0,len(data)):
        if ri%2==0:cmds.append(('BACKGROUND',(0,ri),(-1,ri),colors.HexColor('#F2F6F8')))
    t.setStyle(TableStyle(cmds));return t
def doc(path,title,story,pagesize=letter):
    d=SimpleDocTemplate(str(path),pagesize=pagesize,rightMargin=.62*inch,leftMargin=.62*inch,topMargin=.65*inch,bottomMargin=.75*inch,title=title,author='Equipo SQA SI_Lab')
    d.build(story,onFirstPage=footer,onLaterPages=footer)

# TEST PLAN PDF - updated against current project scope and latest case register.
plan=SQA/'TEST_PLAN_SI_LAB_ACTUALIZADO_2026-12-04.pdf'
story=[para('Plan de pruebas SI_Lab','Cover'),para('Versión 2.0 | Actualizado el 04/12/2026 | Estrategia STLC y estado real de ejecución','Sub'),para('Propósito y conclusión','H'),para('Este plan actualiza el alcance del plan de Sprint 1 para abarcar el flujo actual del sistema SI_Lab y sus 183 casos registrados. Al corte se registran 182 exitosos, cero pendientes y un caso completo que conserva un fallo histórico por recertificar; sus dos defectos asociados ya fueron corregidos y verificados en pruebas dirigidas. La compilación Release actual se completó sin errores ni advertencias. Las pruebas de producción están excluidas.','Bodyx'),para('Sistema y alcance','H'),para('SI_Lab es una aplicación web ASP.NET Core MVC sobre .NET 8, EF Core y SQLite, con componentes React puntuales. Gestiona el directorio público de laboratorios y las etapas de solicitud, documentos, inspección, acta, revisión legal, habilitación, administración, notificaciones y métricas. El alcance se deriva de los casos CU01-CU32 y CU-P1-CU-P4 incluidos en el registro y del contrato de datos y arquitectura del proyecto.','Bodyx'),table([['Módulo registrado','Casos','Qué cubre'],*[[m,n,'Casos del módulo; detalle y trazabilidad por ID en el registro Excel.'] for m,n in sorted(modules.items(),key=lambda x:x[0].lower())]], [1.8*inch,.55*inch,4.35*inch]),para('Incluido: funcionalidad por rol, validaciones, transiciones, autorizaciones, persistencia, documentos, agenda, métricas, notificaciones, seguridad básica, regresión, responsive y continuidad local según el test register.','Bodyx'),para('Excluido: entorno productivo, HTTPS/dominio definitivo, permisos del servidor, dispositivos físicos no disponibles, geolocalización física y formularios institucionales definitivos que no fueron suministrados.','Bodyx'),para('Proceso STLC y estrategia','H'),table([['Fase STLC','Ejecución / evidencia'],['Análisis','Trazabilidad a CONTEXTO_PROYECTO.md, CONTRATO_DATOS.md, docs/CASOS_DE_USO.md, requisitos y casos de uso.'],['Planificación','Este plan v2.0; prioridades por riesgo para auth, aislamiento, persistencia, decisiones y datos.'],['Diseño','183 casos LL/HL y extendidos; positivos, negativos, límites, estados, roles y escenarios E2E.'],['Preparación','Copia local, SQLite temporal o fixtures aislados; pruebas de navegador integradas y suites .NET/JS cuando corresponda.'],['Ejecución','Resultados y alcance por caso; las reejecuciones conservan estado inicial, fecha, ejecutor y fuente.'],['Defectos','Tres bugs registrados, corregidos y verificados; detalle en el reporte PDF separado.'],['Cierre','Build Release 04/12/2026 aprobado; prueba automatizada más reciente documentada: 26/10/2026.']], [1.2*inch,5.5*inch]),para('Entorno, datos y criterios','H'),para('Entorno local Windows, .NET 8, ASP.NET Core, SQLite, navegador de escritorio integrado, fixtures y perfiles de demostración. Se usan datos sintéticos en copias locales y no se manipula la base original en pruebas destructivas. Los datos institucionales de requisitos/propietarios deben permanecer pendientes hasta tener fuente oficial.','Bodyx'),table([['Criterio','Regla de aceptación'],['Entrada','Build reproducible, datos de prueba aislados, roles y permisos definidos, evidencia accesible.'],['Salida','Sin defectos críticos abiertos; rutas críticas aprobadas; resultados por caso y limitaciones reportadas; retest trazable.'],['Estado de este corte','182 Exitoso; 1 Fallido histórico por recertificar (E2E-EXT-04); 0 Pendiente. Ocho casos se reportaron como reejecutados y exitosos el 04/12/2026.'],['Compilación','Release 04/12/2026: 0 errores, 0 advertencias. No es evidencia de reejecución de la suite automatizada.'],['Automatización','389/389 pruebas servidor y 28 pruebas JavaScript aprobadas según evidencia del 26/10/2026; no se repitieron el 04/12/2026.']], [1.25*inch,5.45*inch]),para('Riesgos y acciones','H'),table([['Riesgo','Impacto','Tratamiento / estado'],['Datos institucionales definitivos no suministrados','Alto','No inventar obligaciones; registrar como limitación de validación institucional.'],['Dependencia de mapas/ubicación externa','Medio','Se informa el fallback cuando falla proveedor; manualmente reportado como aprobado en el caso de mapa externo.'],['Un caso E2E amplio sin recertificación completa','Medio','BUG-01 y BUG-02 están corregidos y verificados; falta repetir toda su matriz por rol/estado/control.'],['Reejecuciones manuales informadas sin captura adjunta','Medio','Guardar capturas o anexos si se requiere evidencia académica independiente.'],['Producción y hardware real fuera de alcance','Alto','No afirmar conformidad productiva, HTTPS, permisos o precisión geográfica real.']], [1.9*inch, .7*inch,4.1*inch]),para('Trazabilidad y entregables','H'),para('El registro Excel de casos conserva estados iniciales y nuevos resultados en la hoja “Reejecución 04-12-2026”. El registro Excel de bugs conserva la plantilla y agrega la hoja “Estado actual”. Este plan y el reporte de casos tienen copias PDF separadas. El informe de calidad de código y el reporte de bugs también se proporcionan en PDF independiente. La defensa final está en PPTX.','Bodyx'),para('Fuentes: CONTEXTO_PROYECTO.md, CONTRATO_DATOS.md, docs/CASOS_DE_USO.md, docs/ARQUITECTURA_SOLID.md, docs/CIERRE_BUGS_2026-10-26.md, sqa/TEST_CASES_PROYECTO_EJECUTADOS 1 1.xlsx y outputs/bugs-20261026/verificacion.json.','Smallx')]
doc(plan,'Plan de pruebas SI_Lab actualizado',story)

# COMPLETE CASE REGISTER PDF, compact but one row per case.
casepdf=SQA/'REGISTRO_CASOS_SQA_SI_LAB.pdf'
data=[['ID','Caso de prueba','Módulo','Estado actual']]
for c in cases:data.append([c['id'],c['title'],c['module'],c['status']])
story=[para('Registro de casos de prueba SI_Lab','Cover'),para(f'{len(cases)} casos | actualización 04/12/2026 | Fuente detallada: libro Excel del proyecto','Sub'),para(f"Estado actual: {status['Exitoso']} exitosos, {status['Fallido']} fallo histórico por recertificar, {status['Pendiente']} pendientes. Las fechas y evidencias detalladas se encuentran en el Excel adjunto.",'Bodyx'),table(data,[.9*inch,3.6*inch,1.2*inch,1.0*inch])]
doc(casepdf,'Registro de casos de prueba SI_Lab',story,pagesize=landscape(letter))

# QUALITY METRICS REPORT PDF.
metricpdf=SQA/'METRICAS_CALIDAD_SI_LAB.pdf'
story=[para('Métricas de calidad SI_Lab','Cover'),para('Corte al 04/12/2026 | Fuentes locales del registro SQA y cierre de regresión','Sub'),para('Lectura de resultados','H'),para(f"El registro tiene {len(cases)} casos. {status['Exitoso']} figuran como exitosos (tasa sobre total {pass_all:.1%}); el único caso no aprobado conserva un fallo histórico de la matriz E2E-EXT-04, aunque los bugs asociados BUG-01 y BUG-02 se corrigieron y verificaron en regresiones dirigidas. No quedan casos pendientes en el registro tras la ejecución manual reportada por el usuario.",'Bodyx'),RLImage(str(img_status),width=7.05*inch,height=2.44*inch),Spacer(1,8),table([['Indicador','Resultado','Fecha / base'],['Tasa de éxito sobre todos los casos',f'{pass_all:.1%}','182 / 183; estado actual del registro'],['Éxito entre casos con resultado final',f'{pass_executed:.1%}','182 / 183; fallo histórico no recertificado'],['Pendientes',str(status['Pendiente']),'Hoja principal actualizada 04/12/2026'],['Bugs cerrados','3 de 3','Corrección y verificación dirigidas al 26/10/2026'],['Build Release','0 errores / 0 advertencias','Compilación local 04/12/2026'],['Regresión de servidor','389 de 389 aprobadas','Ejecución documentada 26/10/2026'],['JavaScript','28 aprobadas','Ejecución documentada 26/10/2026']], [2.4*inch,1.65*inch,2.65*inch]),PageBreak(),para('Cobertura de casos','H'),para('La distribución siguiente cuenta casos registrados por módulo; no es un porcentaje de aprobación.','Bodyx'),RLImage(str(img_modules),width=7.05*inch,height=3.05*inch),para('Calidad de código y compilación','H'),RLImage(str(img_quality),width=7.05*inch,height=2.45*inch),para('Límites de interpretación','H'),para('Los datos 389/389 y 28 corresponden a la ejecución documentada del 26/10/2026; no se volvieron a correr durante este cierre documental. El build actual solo prueba que el proyecto compila. La matriz E2E-EXT-04 requiere repetir el conjunto completo de botones, roles y estados para retirar su fallo histórico. Las ocho ejecuciones manuales del 04/12/2026 constan por declaración del usuario; no se adjuntaron capturas de esos recorridos. Producción, hardware real y contenido institucional definitivo están excluidos.','Bodyx'),para('Fuentes: registro de casos actualizado; outputs/bugs-20261026/verificacion.json; docs/CIERRE_BUGS_2026-10-26.md; sqa/build-release-2026-12-04.txt.','Smallx')]
doc(metricpdf,'Métricas de calidad SI_Lab',story)

# BUG REPORT PDF, with closure facts and visual evidence.
bugpdf=SQA/'REPORTE_BUGS_SI_LAB.pdf'
story=[para('Reporte de bugs SI_Lab','Cover'),para('Registro de defectos y verificación de cierre | Corte 04/12/2026','Sub'),para('Resultado','H'),para('Se documentaron tres bugs funcionales durante la campaña del 23/10/2026. Los tres fueron corregidos y verificados en una copia local el 26/10/2026. No se registran bugs abiertos en el registro entregado. BUG-01/02 se relacionan con E2E-EXT-04; su cierre dirigido no equivale a recertificar toda la matriz de controles y estados de ese caso.','Bodyx'),table([['ID / prioridad','Defecto e impacto','Estado y cierre'],['BUG-01 / Media','Respuestas 400/409 abandonaban el formulario y dificultaban volver al expediente; riesgo de confusión y repetición de operación.','Corregido y verificado. Muestra motivo y enlace GET de recuperación sin reenviar el POST obsoleto.'],['BUG-02 / Media','Aprobar otra vez la misma versión del PDF duplicaba movimientos de historial y alteraba fecha/revisión/versionado.','Corregido y verificado. Repetición idempotente; conserva auditoría y rechaza versión obsoleta.'],['BUG-03 / Media','Ficha/ruta pública utilizaban coordenadas persistidas fuera de rango; podía enviarse al mapa a una ubicación inválida.','Corregido y verificado. Se valida latitud/longitud, conserva ficha/dirección y excluye marcador/ruta inválidos.']], [1.15*inch,3.0*inch,2.55*inch]),para('Verificación documentada','H'),para('La evidencia de cierre reporta 389 pruebas de servidor aprobadas, 28 pruebas JavaScript aprobadas, compilación Release sin errores ni advertencias y pruebas de navegador en copia local de escritorio. Para BUG-03 se ensayaron límites de coordenadas válidos e inválidos y acceso directo a ficha/ruta. Para BUG-02 se comprobó la ausencia de cambios tras aprobación repetida y rechazo de versión antigua. Para BUG-01 se recorrieron error de validación, conflicto y regreso GET.','Bodyx'),para('Capturas de evidencia del cierre','H'),para('Estas capturas pertenecen a la verificación dirigida del 26/10/2026, no a la ejecución manual informada el 04/12/2026.','Bodyx')]
for label,path in [('BUG-01 - conflicto y recuperación',ROOT/'outputs'/'bugs-20261026'/'BUG-01-conflicto.png'),('BUG-02 - documento aprobado',ROOT/'outputs'/'bugs-20261026'/'BUG-02-documento-aprobado.png'),('BUG-03 - ruta sin destino inválido',ROOT/'outputs'/'bugs-20261026'/'BUG-03-ruta.png')]:
 story += [para(label,'H2x'),RLImage(str(path),width=7.0*inch,height=2.35*inch,kind='proportional'),Spacer(1,8)]
story += [para('Trazabilidad y limitaciones','H'),table([['Bug','Evidencia de cierre archivada','Notas'],['BUG-01','outputs/bugs-20261026/BUG-01-validacion.txt; BUG-01-conflicto.txt; BUG-01-recuperado.txt; capturas.','Reparación del flujo 400/409.'],['BUG-02','outputs/bugs-20261026/BUG-02-documento-aprobado.png; pruebas/bugs-corregidos.trx.','El ciclo de aprobación completa requiere retest E2E para cerrar el caso amplio E2E-EXT-04.'],['BUG-03','outputs/bugs-20261026/BUG-03-ficha.txt; BUG-03-ruta.png; pruebas/limites-mapa.trx.','PUB-EXT-09 reejecutado y aprobado en regresión dirigida.']], [1.0*inch,3.8*inch,1.9*inch]),para('Fuentes: sqa/REPORTE_DE_BUGS_PROYECTO 1.xlsx, su hoja “Estado actual”, docs/CIERRE_BUGS_2026-10-26.md y outputs/bugs-20261026/verificacion.json.','Smallx')]
doc(bugpdf,'Reporte de bugs SI_Lab',story)

# CODE QUALITY REPORT PDF - source screenshots, current build, scope and conclusion.
qualitypdf=SQA/'RESULTADO_CALIDAD_CODIGO_SI_LAB.pdf'
story=[para('Resultado de calidad de código SI_Lab','Cover'),para('Revisión técnica basada en compilación, estructura y evidencia SQA | 04/12/2026','Sub'),para('Conclusión','H'),para('La evidencia disponible respalda una base de código con separación explícita de responsabilidades, contratos por interfaz, inyección de dependencias y validación de reglas de negocio. La compilación Release actual finalizó con 0 errores y 0 advertencias. Esto es una conclusión técnica favorable sobre estructura y compilabilidad; no es una certificación de ausencia de defectos ni un puntaje de analizador estático. La suite automatizada más reciente se ejecutó el 26/10/2026 y no se repitió en este corte.','Bodyx'),table([['Dimensión','Evidencia observada','Evaluación acotada'],['Compilación','Release 04/12/2026: 0 errores, 0 advertencias.','Favorable para compilabilidad actual.'],['Responsabilidad única / OCP','Coordinador transaccional y registro extensible de acciones; reglas concretas en manejadores separados.','Diseño claro en flujo de decisiones.'],['Inversión / segregación','Interfaces por necesidad y composición centralizada en RegistroServicios.','Acoplamiento de infraestructura reducido en servicios revisados.'],['Validación','Validadores reutilizables de textos, correos y fechas; controles de flujo viven en acciones de aplicación.','Cobertura demostrada en capturas, no inventario exhaustivo de todos los campos.'],['Pruebas','389 servidor + 28 JavaScript aprobadas 26/10; 182/183 casos actuales exitosos.','Resultado histórico y parcialmente reportado por usuario; E2E-EXT-04 por recertificar.'],['Análisis estático / cobertura','No se ejecutó Sonar, cobertura de líneas ni medición de complejidad en este corte.','No se publica puntuación inventada.']], [1.25*inch,3.05*inch,2.4*inch]),para('Compilación actual','H'),RLImage(str(img_build),width=7.05*inch,height=2.15*inch),PageBreak(),para('Capturas de código revisado','H'),para('Las imágenes muestran fragmentos reales del repositorio en revisión. Identifican los archivos y líneas para poder contrastarlos directamente.','Bodyx'),para('Coordinación transaccional, detección de conflicto y reversión','H2x'),RLImage(img_service,width=7.05*inch,height=3.0*inch),para('Registro de acciones por contrato, sin selector central de ramas','H2x'),RLImage(img_di,width=7.05*inch,height=3.4*inch),PageBreak(),para('Reglas y validaciones de aplicación','H'),para('Revisión documental: concentra las reglas de etapa, rol, fundamento y transición en un manejador dedicado.','Bodyx'),RLImage(img_action,width=7.05*inch,height=3.2*inch),para('Validaciones reutilizables de campos','H2x'),RLImage(img_validation,width=7.05*inch,height=3.2*inch),para('Conclusión final','H'),para('La calidad de código es favorable en arquitectura y compilación observadas. El sistema cuenta con componentes sustituibles por contratos y reglas de negocio separadas, lo que facilita mantenimiento y pruebas. Para elevar la conclusión a una medición cuantitativa faltan un analizador estático y cobertura, además de completar la recertificación integral de E2E-EXT-04. No se verificó producción.','Bodyx'),para('Fuentes: docs/ARQUITECTURA_SOLID.md; Application/Tramites/DecisionesTramite.cs; Application/Tramites/Acciones/RevisarDocumentacion.cs; Infrastructure/RegistroServicios.cs; Infrastructure/ValidacionCampos.cs; compilación Release local y outputs/bugs-20261026/verificacion.json.','Smallx')]
doc(qualitypdf,'Resultado de calidad de código SI_Lab',story)
print('Generated PDFs and workbook:')
for p in [plan,casepdf,metricpdf,bugpdf,qualitypdf,metrics]:print(p.name,p.stat().st_size)
print('current statuses',status,'modules',len(modules),'metrics',pass_all,pass_executed)
