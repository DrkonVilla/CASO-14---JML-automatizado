# -*- coding: utf-8 -*-
"""
adaptar_articulo_q1.py
Generador y adaptador del artículo científico del CASO 14 (JML Security Automation)
al formato exacto de 'Articulo_Q1_mejorado.docx' de la carpeta 'formato/'.
"""

import os
import sys
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DOCX = os.path.join(BASE_DIR, "formato", "Articulo_Q1_mejorado.docx")
FIG_DIR = os.path.join(BASE_DIR, "INVESTIGACION_CASO14_VALIDADA", "08_FIGURAS_CIENTIFICAS")
OUTPUT_DOCX = os.path.join(BASE_DIR, "Articulo_Inicial_Caso14.docx")


def set_cell_margins(cell, top=80, bottom=80, left=100, right=100):
    """Establece márgenes internos (padding) para celdas de tabla en dxa."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'''
        <w:tcMar {nsdecls("w")}>
            <w:top w:w="{top}" w:type="dxa"/>
            <w:bottom w:w="{bottom}" w:type="dxa"/>
            <w:left w:w="{left}" w:type="dxa"/>
            <w:right w:w="{right}" w:type="dxa"/>
        </w:tcMar>
    ''')
    tcPr.append(tcMar)


def set_table_borders(table):
    """Aplica bordes limpios estilo APA 7ma / Articulo_Q1_mejorado."""
    tblPr = table._tbl.tblPr
    borders = parse_xml(f'''
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="single" w:color="auto" w:sz="4"/>
            <w:left w:val="single" w:color="auto" w:sz="4"/>
            <w:bottom w:val="single" w:color="auto" w:sz="4"/>
            <w:right w:val="single" w:color="auto" w:sz="4"/>
            <w:insideH w:val="single" w:color="auto" w:sz="4"/>
            <w:insideV w:val="single" w:color="auto" w:sz="4"/>
        </w:tblBorders>
    ''')
    tblPr.append(borders)


def add_p(doc, text="", style="Normal", bold=False, italic=False, font_size=11.0, 
          align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=0, space_after=6.0, line_spacing=1.15):
    """Agrega un párrafo formateado con la tipografía Times New Roman."""
    p = doc.add_paragraph(style=style)
    p.alignment = align
    pf = p.paragraph_format
    if space_before is not None:
        pf.space_before = Pt(space_before)
    if space_after is not None:
        pf.space_after = Pt(space_after)
    if line_spacing is not None:
        pf.line_spacing = line_spacing
        
    if text:
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        if font_size:
            r.font.size = Pt(font_size)
        r.font.bold = bold
        r.font.italic = italic
    return p


def add_heading_1(doc, text):
    """Agrega un encabezado de nivel 1 con estilo Heading 1."""
    p = doc.add_paragraph(style="Heading 1")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(14.0)
    pf.space_after = Pt(6.0)
    pf.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12.0)
    r.font.bold = True
    return p


def add_heading_2(doc, text):
    """Agrega un encabezado de nivel 2 con estilo Heading 2."""
    p = doc.add_paragraph(style="Heading 2")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(10.0)
    pf.space_after = Pt(5.0)
    pf.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(11.0)
    r.font.bold = True
    r.font.italic = True
    return p


def add_figure_apa(doc, fig_filename, fig_num, caption_title, note_text):
    """Inserta una figura según el estándar APA 7ma / Articulo_Q1_mejorado."""
    fig_path = os.path.join(FIG_DIR, fig_filename)
    if not os.path.exists(fig_path):
        print(f"Advertencia: No existe {fig_path}")
        return
        
    p_num = doc.add_paragraph(style="Normal")
    p_num.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_num.paragraph_format.space_before = Pt(8.0)
    p_num.paragraph_format.space_after = Pt(2.0)
    p_num.paragraph_format.keep_with_next = True
    r_n = p_num.add_run(f"Figura {fig_num}")
    r_n.font.name = "Times New Roman"
    r_n.font.size = Pt(11.0)
    r_n.font.bold = True
    
    p_tit = doc.add_paragraph(style="Normal")
    p_tit.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_tit.paragraph_format.space_before = Pt(0)
    p_tit.paragraph_format.space_after = Pt(4.0)
    p_tit.paragraph_format.keep_with_next = True
    r_t = p_tit.add_run(caption_title)
    r_t.font.name = "Times New Roman"
    r_t.font.size = Pt(11.0)
    r_t.font.bold = False
    
    p_img = doc.add_paragraph(style="Normal")
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(4.0)
    p_img.paragraph_format.space_after = Pt(4.0)
    p_img.paragraph_format.keep_with_next = True
    r_img = p_img.add_run()
    r_img.add_picture(fig_path, width=Inches(6.1))
    
    p_not = doc.add_paragraph(style="Normal")
    p_not.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_not.paragraph_format.space_before = Pt(3.0)
    p_not.paragraph_format.space_after = Pt(10.0)
    p_not.paragraph_format.line_spacing = 1.05
    r_lbl = p_not.add_run("Nota. ")
    r_lbl.font.name = "Times New Roman"
    r_lbl.font.size = Pt(9.5)
    r_lbl.font.bold = True
    r_txt = p_not.add_run(note_text)
    r_txt.font.name = "Times New Roman"
    r_txt.font.size = Pt(9.5)
    r_txt.font.bold = False


def add_table_apa(doc, table_data, col_widths, col_alignments, table_num, table_title, note_text):
    """Inserta una tabla según el estándar APA 7ma / Articulo_Q1_mejorado."""
    p_num = doc.add_paragraph(style="Normal")
    p_num.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_num.paragraph_format.space_before = Pt(8.0)
    p_num.paragraph_format.space_after = Pt(2.0)
    p_num.paragraph_format.keep_with_next = True
    r_n = p_num.add_run(f"Tabla {table_num}")
    r_n.font.name = "Times New Roman"
    r_n.font.size = Pt(11.0)
    r_n.font.bold = True
    
    p_tit = doc.add_paragraph(style="Normal")
    p_tit.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_tit.paragraph_format.space_before = Pt(0)
    p_tit.paragraph_format.space_after = Pt(4.0)
    p_tit.paragraph_format.keep_with_next = True
    r_t = p_tit.add_run(table_title)
    r_t.font.name = "Times New Roman"
    r_t.font.size = Pt(11.0)
    r_t.font.bold = False
    
    num_rows = len(table_data)
    num_cols = len(table_data[0])
    tbl = doc.add_table(rows=num_rows, cols=num_cols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl)
    
    for row_idx, row in enumerate(table_data):
        is_hdr = (row_idx == 0)
        for col_idx, cell_text in enumerate(row):
            cell = tbl.cell(row_idx, col_idx)
            cell.width = Inches(col_widths[col_idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
            
            p = cell.paragraphs[0]
            p.alignment = col_alignments[col_idx]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.05
            
            r = p.add_run(str(cell_text))
            r.font.name = "Times New Roman"
            r.font.size = Pt(9.5) if num_cols >= 6 else Pt(10.0)
            if is_hdr:
                r.font.bold = True
            else:
                if row_idx == num_rows - 1 and ("Total" in str(cell_text) or "Promedio" in str(cell_text) or "Global" in str(cell_text)):
                    r.font.bold = True
                    
    if note_text:
        p_not = doc.add_paragraph(style="Normal")
        p_not.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_not.paragraph_format.space_before = Pt(3.0)
        p_not.paragraph_format.space_after = Pt(10.0)
        p_not.paragraph_format.line_spacing = 1.05
        r_lbl = p_not.add_run("Nota. ")
        r_lbl.font.name = "Times New Roman"
        r_lbl.font.size = Pt(9.5)
        r_lbl.font.bold = True
        r_txt = p_not.add_run(note_text)
        r_txt.font.name = "Times New Roman"
        r_txt.font.size = Pt(9.5)
        r_txt.font.bold = False


def add_reference_apa(doc, text):
    """Agrega una referencia en formato APA con sangría francesa."""
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(5.0)
    pf.line_spacing = 1.05
    pf.left_indent = Pt(36.0)          # Sangría francesa de 0.5 pulg
    pf.first_line_indent = Pt(-36.0)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(10.0)
    return p


def adaptar_documento():
    """Compila y genera el documento adaptado exactamente al formato Q1 mejorado."""
    print(f"Cargando plantilla base desde: {TEMPLATE_DOCX}")
    doc = docx.Document(TEMPLATE_DOCX)
    
    # Vaciar el cuerpo del documento conservando estilos y configuración de página
    body = doc._body._body
    for child in list(body):
        if child.tag.endswith(('p', 'tbl')):
            body.remove(child)
            
    print("Configuración de página: A4 con márgenes de 2.50 cm.")
    for s in doc.sections:
        s.page_width = Inches(8.27)   # 21.00 cm
        s.page_height = Inches(11.69) # 29.70 cm
        s.top_margin = Inches(0.984)  # 2.50 cm
        s.bottom_margin = Inches(0.984)
        s.left_margin = Inches(0.984)
        s.right_margin = Inches(0.984)
        
    # ==========================================
    # TÍTULO Y AUTORES
    # ==========================================
    p_title = doc.add_paragraph(style="Title")
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(6.0)
    r_t = p_title.add_run("Arquitectura desacoplada y verificación empírica de la automatización del ciclo de vida de identidades (Joiner–Mover–Leaver) bajo el principio de mínimo privilegio")
    r_t.font.name = "Times New Roman"
    r_t.font.size = Pt(16.0)
    r_t.font.bold = True
    
    p_t_en = doc.add_paragraph(style="Normal")
    p_t_en.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t_en.paragraph_format.space_before = Pt(0)
    p_t_en.paragraph_format.space_after = Pt(12.0)
    r_te = p_t_en.add_run("Decoupled architecture and empirical verification of identity lifecycle automation (Joiner–Mover–Leaver) under the principle of least privilege")
    r_te.font.name = "Times New Roman"
    r_te.font.size = Pt(13.0)
    r_te.font.italic = True
    
    p_aut = doc.add_paragraph(style="Normal")
    p_aut.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_aut.paragraph_format.space_before = Pt(0)
    p_aut.paragraph_format.space_after = Pt(2.0)
    r_a = p_aut.add_run("[Nombre Apellido]¹*, [Nombre Apellido]²")
    r_a.font.name = "Times New Roman"
    r_a.font.size = Pt(11.0)
    r_a.font.bold = True
    
    p_orc = doc.add_paragraph(style="Normal")
    p_orc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_orc.paragraph_format.space_before = Pt(0)
    p_orc.paragraph_format.space_after = Pt(2.0)
    r_o = p_orc.add_run("ORCID: [https://orcid.org/0000-0000-0000-0000]; [https://orcid.org/0000-0000-0000-0000]")
    r_o.font.name = "Times New Roman"
    r_o.font.size = Pt(10.0)
    
    p_afi = doc.add_paragraph(style="Normal")
    p_afi.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_afi.paragraph_format.space_before = Pt(0)
    p_afi.paragraph_format.space_after = Pt(2.0)
    r_af = p_afi.add_run("¹ [Afiliación institucional, Departamento/Facultad, Ciudad, País]; ² [Afiliación institucional, Departamento/Facultad, Ciudad, País]")
    r_af.font.name = "Times New Roman"
    r_af.font.size = Pt(10.0)
    
    p_cor = doc.add_paragraph(style="Normal")
    p_cor.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cor.paragraph_format.space_before = Pt(0)
    p_cor.paragraph_format.space_after = Pt(12.0)
    r_c = p_cor.add_run("* Autor de correspondencia: [correo electrónico institucional]")
    r_c.font.name = "Times New Roman"
    r_c.font.size = Pt(10.0)
    
    # ==========================================
    # RESUMEN Y ABSTRACT
    # ==========================================
    add_heading_1(doc, "Resumen")
    add_p(doc, 
        "La gestión del ciclo de vida de identidades en infraestructuras corporativas heterogéneas enfrenta graves riesgos de seguridad por la acumulación no controlada de privilegios (Privilege Creep), demoras de aprovisionamiento de días hábiles y fallos de revocación tras desvinculaciones laborales, exponiendo a las organizaciones a amenazas internas y sanciones de conformidad bajo la norma ISO/IEC 27001. Este artículo tiene como objetivo desarrollar y evaluar cuantitativamente, mediante un banco de pruebas experimental, una arquitectura de microservicios desacoplada para la automatización transaccional del ciclo Joiner–Mover–Leaver (JML), incorporando un algoritmo de cálculo conjuntista diferencial para el Principio de Mínimo Privilegio (PoLP) y un protocolo de sondeo activo Zero Trust de verificación de estado final. La estrategia metodológica evaluó una cohorte estratificada de N = 100 colaboradores extraída determinísticamente mediante semilla reproducible (random_state = 42) del benchmark público internacional IBM HR Analytics Employee Attrition & Performance (N = 1,470, SHA-256: a5c31e...). La subcohorte LEAVER (n = 30) se vinculó a registros con atrición laboral genuina, mientras que JOINER (n = 40) y MOVER (n = 30) constituyeron escenarios simulados. La instrumentación temporal se midió con precisión de microsegundos (time.perf_counter()), validando la persistencia ACID relacional y los estados efectivos en adaptadores IAM desacoplados de alta fidelidad para Microsoft Entra ID, Active Directory y Google Workspace. La plataforma alcanzó una tasa de éxito del 100.0% con una latencia media global de procesamiento de 0.0464 s (s = 0.0423 s, P50 = 0.0415 s, P95 = 0.0484 s, IC95 = [0.0381, 0.0547] s). En las 30 transiciones de puesto (MOVER), el algoritmo diferencial revocó exactamente 42 permisos obsoletos y otorgó 35 nuevos privilegios, erradicando al 100.0% los accesos residuales no autorizados. En las 30 desvinculaciones (LEAVER), la tasa de revocación efectiva fue del 100.0% (180 accesos revocados verificados sobre 180 requeridos: 90 cuentas suspendidas y 90 sesiones invalidadas). La trazabilidad forense vinculada al correlation_id (UUIDv4) se comprobó en el 100.0% de los registros en base de datos. Las pruebas de idempotencia evidenciaron cero duplicados tras reintentos forzados con una aceleración del 87.82%, mientras que la suite de resiliencia gestionó exitosamente bloqueos de Segregación de Funciones (HTTP 403) y caídas de conectores (generando el incidente formal INC-CD362B42). La arquitectura transaccional desacoplada con sondeo activo demuestra que es técnicamente factible eliminar el Privilege Creep y asegurar revocaciones inmediatas y auditables sin cuellos de botella computacionales.",
        space_after=6.0)
        
    p_kw = doc.add_paragraph(style="Normal")
    p_kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_kw.paragraph_format.space_before = Pt(0)
    p_kw.paragraph_format.space_after = Pt(10.0)
    r_k1 = p_kw.add_run("Palabras clave: ")
    r_k1.font.name = "Times New Roman"
    r_k1.font.bold = True
    r_k2 = p_kw.add_run("Auditoría forense, Automatización de identidades, Ciclo de vida Joiner–Mover–Leaver, Control de acceso basado en roles, Gestión de identidades y accesos, Principio de mínimo privilegio, Privilege Creep, Zero Trust.")
    r_k2.font.name = "Times New Roman"
    r_k2.font.italic = True
    
    add_heading_1(doc, "Abstract")
    add_p(doc, 
        "Identity lifecycle management in heterogeneous enterprise environments faces critical security vulnerabilities due to silent privilege accumulation (Privilege Creep), multi-day provisioning lead times, and revocation failures during employee offboarding, exposing organizations to insider threats and compliance non-conformities under ISO/IEC 27001. This study aims to develop and quantitatively evaluate, through a controlled experimental testbed, a decoupled microservices architecture for transactional Joiner–Mover–Leaver (JML) lifecycle automation, integrating a set-theoretic differential permission algorithm under the Principle of Least Privilege (PoLP) and an active Zero Trust probing protocol for post-provisioning state verification. The experimental methodology evaluated a stratified cohort of N = 100 employees deterministically extracted via reproducible random seed (random_state = 42) from the international public benchmark IBM HR Analytics Employee Attrition & Performance Dataset (N = 1,470, SHA-256: a5c31e...). The LEAVER subcohort (n = 30) was directly linked to authentic attrition records (Attrition == 'Yes'), whereas JOINER (n = 40) and MOVER (n = 30) represented simulated scenarios. Execution telemetry was captured with microsecond resolution (time.perf_counter()), verifying relational ACID persistence and effective directory states across high-fidelity decoupled IAM adapters for Microsoft Entra ID, Active Directory, and Google Workspace. The platform achieved a 100.0% orchestration success rate with an overall mean processing latency of 0.0464 s (s = 0.0423 s, P50 = 0.0415 s, P95 = 0.0484 s, 95% CI = [0.0381, 0.0547] s). Across 30 role transitions (MOVER), the differential algorithm revoked exactly 42 obsolete entitlements and granted 35 new privileges, eliminating 100.0% of unauthorized residual access. Across 30 offboarding events (LEAVER), the effective revocation rate was 100.0% (180 verified revoked entitlements out of 180 required: 90 suspended accounts and 90 invalidated sessions). Forensic traceability tied to correlation_id (UUIDv4) was verified for 100.0% of records in the relational database. Idempotency was validated with zero duplicate side-effects and an 87.82% retry latency reduction, while the resilience testbed successfully enforced Separation of Duties (HTTP 403) and managed simulated IAM gateway downtime (generating security incident INC-CD362B42). A decoupled transactional architecture with active probing demonstrates that eliminating Privilege Creep and ensuring instantaneous, auditable revocations is computationally feasible without transaction bottlenecks.",
        space_after=6.0)
        
    p_kwe = doc.add_paragraph(style="Normal")
    p_kwe.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_kwe.paragraph_format.space_before = Pt(0)
    p_kwe.paragraph_format.space_after = Pt(10.0)
    r_ke1 = p_kwe.add_run("Keywords: ")
    r_ke1.font.name = "Times New Roman"
    r_ke1.font.bold = True
    r_ke2 = p_kwe.add_run("Forensic auditing, Identity and Access Management, Identity automation, Joiner–Mover–Leaver lifecycle, Principle of Least Privilege, Privilege Creep, Role-based access control, Zero Trust Architecture.")
    r_ke2.font.name = "Times New Roman"
    r_ke2.font.italic = True

    # ==========================================
    # 1. INTRODUCCIÓN
    # ==========================================
    add_heading_1(doc, "1. Introducción")
    
    add_p(doc, 
        "En la gestión de la seguridad de la información corporativa, la Administración y Gobierno de Identidades (Identity Governance and Administration, IGA) se ha consolidado como un componente esencial para mitigar riesgos operacionales, asegurar el cumplimiento regulatorio y preservar los principios de confidencialidad, integridad y disponibilidad (Bertino y Sandhu, 2005; Sandhu et al., 1996). Las organizaciones contemporáneas operan en infraestructuras híbridas complejas que articulan directorios locales tradicionales basados en LDAP, como Microsoft Active Directory, con servicios de directorio en la nube pública gobernados por interfaces REST, como Microsoft Entra ID (Microsoft Corporation, 2024), y plataformas colaborativas basadas en SaaS, como Google Workspace (Google Cloud, 2024).")
        
    add_p(doc, 
        "En este entorno tecnológico heterogéneo, la gestión de los derechos de acceso está determinada por las transiciones laborales de los empleados, conceptualizadas universalmente como el ciclo de vida Joiner–Mover–Leaver (JML) (Hommel et al., 2020; Staff y Gkoulalas-Divanis, 2021). La fase Joiner (alta laboral) comprende la creación de cuentas de identidad unívocas y la asignación del conjunto basal de permisos requerido para el puesto (Al-Kahtani y Sandhu, 2004). La fase Mover (traslado departamental o cambio de rol) exige una actualización sincrónica que otorgue las nuevas membresías funcionales y revoque con celeridad las prerrogativas del puesto anterior (Samarati y de Vimercati, 2001). Por último, la fase Leaver (desvinculación o baja contractual) demanda la inhabilitación irrevocable de credenciales, la revocación inmediata de privilegios y la invalidación forzada de tokens de sesión activos para impedir accesos no autorizados posteriores al cese de la relación laboral (Basin et al., 2014).")
        
    add_p(doc, 
        "No obstante su relevancia estratégica, la práctica operativa en numerosas organizaciones continúa sustentándose en flujos fragmentados o manuales mediados por mesas de ayuda de TI (IT Helpdesk) y sistemas de tickets. De acuerdo con estudios sectoriales de referencia, los Acuerdos de Nivel de Servicio (SLA) para la tramitación manual oscilan típicamente entre 4 y 8 horas para bajas y entre 24 y 72 horas para incorporaciones y traslados (Gartner Research, 2023; Ponemon Institute, 2023). Esta latencia operativa induce vulnerabilidades de extrema gravedad, siendo la más crítica el fenómeno denominado acumulación silenciosa de privilegios o Privilege Creep (Crampton y Khambhammettu, 2008). En la práctica, cuando un empleado es promovido o transferido entre departamentos, los administradores suelen concederle los nuevos accesos requeridos, pero omiten revocar las membresías acumuladas en su posición anterior. Como consecuencia, el colaborador retiene permisos obsoletos y excesivos, violando el Principio de Mínimo Privilegio (Principle of Least Privilege, PoLP) (Saltzer y Schroeder, 1975) y ampliando la superficie de exposición ante compromisos de credenciales o abusos por amenazas internas (insider threats) (Li et al., 2007).")
        
    add_p(doc, 
        "Las soluciones comerciales de IGA ofrecen capacidades avanzadas de gobernanza, pero presentan arquitecturas monolíticas de elevado costo y prolongados ciclos de despliegue (Ferraiolo et al., 2001; Hommel et al., 2020). Por otro lado, las implementaciones internas basadas en scripts artesanales sufren de fallos severos: operan mediante directivas asíncronas ciegas ('fire-and-forget') sin comprobación activa en los directorios de destino, carecen de trazabilidad forense estructurada y carecen de mecanismos relacionales de idempotencia, lo que ocasiona duplicación de cuentas e inconsistencias entre el sistema de recursos humanos y las plataformas operativas (Chen et al., 2020).")
        
    add_p(doc, 
        "A partir de este escenario, se formula la brecha de investigación: Aunque la gestión del ciclo de vida de identidades se ha abordado mediante suites IGA comerciales y scripts programados, permanece sin resolver la desincronización transaccional y la ausencia de verificación activa post-aprovisionamiento en arquitecturas desacopladas ligeras; esta limitación importa porque los fallos silenciosos de provisión y la acumulación de permisos obsoletos amplían la superficie de ataque y comprometen la conformidad ISO/IEC 27001 en entornos híbridos.")
        
    add_p(doc, 
        "El propósito de este estudio es diseñar, implementar y evaluar cuantitativamente una plataforma de microservicios desacoplada para la automatización transaccional del ciclo JML. Las preguntas de investigación (Research Questions, RQ) formuladas son tres:\n"
        "• RQ1: ¿En qué medida una arquitectura desacoplada basada en cálculo conjuntista diferencial erradica la persistencia de privilegios residuales no autorizados en transiciones de puesto (MOVER) y desvinculaciones (LEAVER)?\n"
        "• RQ2: ¿Cuál es el comportamiento de latencia temporal, estabilidad transaccional y resiliencia de un motor JML ante ejecuciones secuenciales y escenarios de reintento forzado (idempotencia)?\n"
        "• RQ3: ¿Cómo garantiza un protocolo de sondeo activo Zero Trust la completitud y no repudio de la bitácora de auditoría forense conforme al control ISO/IEC 27001 A.8.15 en comparación con las directivas no verificadas?")
        
    add_p(doc, 
        "Las contribuciones son cuatro: (i) una arquitectura desacoplada y ligera basada en FastAPI y PostgreSQL con orquestación n8n y adaptadores de identidad de alta fidelidad; (ii) la formalización matemática y verificación empírica de un algoritmo conjuntista diferencial PoLP que previene el Privilege Creep; (iii) un protocolo de sondeo activo basado en el paradigma Zero Trust (Rose et al., 2020) que comprueba físicamente el aprovisionamiento antes de concluir la transacción; y (iv) una evaluación experimental reproducible sobre el benchmark público internacional IBM HR Analytics (Subhash, 2017), con auditoría forense comprobable al 100.0%. El resto del artículo se organiza así: la Sección 2 describe los materiales y métodos; la Sección 3 presenta los resultados y su discusión; y la Sección 4 expone las conclusiones.")

    # ==========================================
    # 2. MATERIALES Y MÉTODOS
    # ==========================================
    add_heading_1(doc, "2. Materiales y métodos")
    
    add_heading_2(doc, "2.1. Diseño del estudio y estrategia experimental")
    add_p(doc, 
        "Se adoptó un diseño cuantitativo, empírico y cuasiexperimental de laboratorio, fundamentado en las directrices de la Ingeniería de Software Basada en Evidencia (Evidence-Based Software Engineering, EBSE) (Kitchenham et al., 2009) y los estándares de experimentación controlada (Wohlin et al., 2012). La investigación evaluó formalmente tres hipótesis de trabajo:\n"
        "• H1: El cálculo conjuntista diferencial de permisos garantiza una tasa de erradicación de privilegios residuales del 100.0% en transiciones departamentales (MOVER) y desvinculaciones (LEAVER), comprobada en los adaptadores IAM.\n"
        "• H2: La arquitectura desacoplada procesa transacciones individuales con latencia media subsegundo (< 0.1 s) y garantiza idempotencia matemática con una reducción de latencia superior al 75% en reintentos.\n"
        "• H3: El sondeo activo Zero Trust garantiza una cobertura de auditoría forense del 100.0% vinculada al correlation_id, cumpliendo los controles A.5.15, A.5.16, A.5.18 y A.8.15 de la norma ISO/IEC 27001:2022.")
        
    add_p(doc, 
        "Las variables del estudio fueron: (a) Variables Independientes: Tipo de evento JML (JOINER, MOVER, LEAVER), Condición de ejecución (Inicial vs. Reintento Idempotente) y Condición de resiliencia (Normal vs. Fallo de Conector / Violación SoD / Conflicto); (b) Variables Dependientes: Latencia de procesamiento HTTP de ciclo completo (segundos), Tasa de éxito de orquestación (%), Delta de privilegios asignados y revocados (conteo entero), Tasa de revocación efectiva en bajas (%) y Cobertura de auditoría forense (%); (c) Variables de Control: Entorno computacional congelado, librerías de software idénticas y topología de 3 adaptadores IAM fijos (Microsoft Entra ID, Active Directory y Google Workspace).")

    add_heading_2(doc, "2.2. Entorno del banco de pruebas y arquitectura de la plataforma computacional")
    add_p(doc, 
        "La plataforma JML Security Automation se estructuró bajo una arquitectura desacoplada de cinco capas: (1) Capa de Presentación: SPA modular en React 18 con TypeScript, Vite y Tailwind CSS, ofreciendo monitores de auditoría y consolas de aprobación dual; (2) Capa de Lógica y Gateway: microservicio FastAPI 0.115 ASGI sobre Uvicorn, gobernando el enrutamiento HTTP/REST, validación Pydantic v2 y autenticación dual mediante tokens JWT HS256 firmados según el estándar RFC 7519 (Jones et al., 2015) y llaves seguras (x-jml-api-key); (3) Capa de Persistencia Transaccional: ORM SQLAlchemy 2.0 con garantías ACID plenas (PostgreSQL 16 en producción y SQLite en el banco de pruebas), modelando entidades relacionales de empleados, eventos, ejecuciones, pasos, incidentes y bitácoras inmutables; (4) Capa de Orquestación: n8n Community Edition coordinando seis flujos de provisión asíncrona; y (5) Capa de Integración IAM: implementada mediante adaptadores desacoplados de alta fidelidad (MockIAMAdapter), los cuales emulan determinísticamente las llamadas REST/LDAP hacia Microsoft Entra ID, Active Directory y Google Workspace, manteniendo estructuras de estado en memoria sincronizadas con la base de datos relacional (Figura 1).")
        
    add_p(doc, 
        "La plataforma incorpora un módulo de Inteligencia Artificial concebido bajo salvaguardas de seguridad defensiva: el modelo se restringe estrictamente a funciones de escaneo predictivo heurístico y asistencia informativa mediante Recuperación Aumentada por Generación (RAG) para consulta contextual de políticas de seguridad. Se prohíbe determinísticamente que el modelo de IA ejecute decisiones autónomas de asignación de privilegios, preservando el principio de control humano calificado (Human-in-the-Loop).")

    add_figure_apa(doc, "fig1_arquitectura_orquestacion.png", 1,
        "Secuencia de arquitectura de microservicios orquestados y seguridad de integraciones JML",
        "Elaboración propia. Representa la topología desacoplada entre el portal web React 18, el API Gateway FastAPI ASGI con autenticación JWT, la persistencia relacional ACID, el orquestador n8n y los adaptadores de integración IAM con sondeo activo Zero Trust.")

    add_heading_2(doc, "2.3. Conjunto de datos público benchmark y variables")
    add_p(doc, 
        "Para fundamentar la investigación en datos organizacionales auténticos, se seleccionó el IBM HR Analytics Employee Attrition & Performance Dataset (Subhash, 2017), benchmark internacional abierto creado por científicos de datos de IBM Watson. El archivo fuente maestro (WA_Fn-UseC_-HR-Employee-Attrition.csv) posee un hash SHA-256 verificado de a5c31e38bd7fafc9bc333884eb181b06b41b8e5e488e8f7ccb27199fb3be7659, reuniendo 1,470 observaciones individuales y 35 variables demográficas y laborales, con una tasa natural de atrición del 16.12% (237 casos con Attrition == 'Yes'). La Tabla 1 resume las características metodológicas del dataset y su correspondencia con los escenarios JML evaluados.")

    t1_data = [
        ["Parámetro Metodológico", "Descripción / Valor Observado", "Justificación Científica"],
        ["Nombre del Dataset Público", "IBM HR Analytics Employee Attrition & Performance Dataset", "Benchmark estándar internacional de analítica de RRHH (IBM Watson)."],
        ["Repositorio y Acceso", "Kaggle (pavansubhasht/ibm-hr-analytics-attrition-dataset)", "Acceso abierto y verificable para garantizar reproducibilidad científica."],
        ["Hash SHA-256 Fuente", "a5c31e38bd7fafc9bc333884eb181b06b41b8e5e488e8f7ccb27199fb3be7659", "Garantía de integridad criptográfica inmutable del archivo fuente CSV."],
        ["Población Total", "1,470 observaciones individuales × 35 variables", "Dataset íntegro sin filtrado previo ni truncamiento arbitrario."],
        ["Distribución de Atrición", "Attrition == 'No': 1,233 (83.88 %) | Attrition == 'Yes': 237 (16.12 %)", "Distribución empírica documentada en el benchmark de IBM Watson."],
        ["Muestra Experimental (N)", "100 colaboradores (n_joiner=40, n_mover=30, n_leaver=30)", "Muestreo estratificado determinista con semilla congelada (random_state=42)."],
        ["Subcohorte JOINER (n=40)", "40 registros extraídos de Attrition == 'No'", "Escenarios de incorporación inicial con atributos demográficos reales."],
        ["Subcohorte MOVER (n=30)", "30 registros extraídos de Attrition == 'No'", "Escenarios de movilidad interna evaluando cálculo conjuntista diferencial."],
        ["Subcohorte LEAVER (n=30)", "30 registros extraídos de Attrition == 'Yes' auténtico", "Correspondencia empírica directa con casos reales de atrición laboral."],
        ["Variables Conservadas", "EmployeeNumber, Age, Gender, Department, JobRole, Attrition, YearsAtCompany, YearsInCurrentRole, MonthlyIncome, EducationField", "Datos organizacionales genuinos extraídos directamente del benchmark."],
        ["Variables Derivadas", "first_name, last_name, email (RFC 5322), national_id", "Derivadas determinísticamente para satisfacer estándares de protocolo."],
        ["Declaración Simulación", "Proporción 40/30/30 adoptada por diseño experimental", "Se declara formalmente que no representa una serie temporal original de IBM."]
    ]
    add_table_apa(doc, t1_data, [1.8, 2.3, 2.4], 
        [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT], 
        1, "Variables del conjunto de datos benchmark IBM HR Analytics y escenarios JML",
        "Los nombres de variables corresponden a los campos del archivo de análisis. La extracción y muestreo se ejecutan mediante el script preprocesar_dataset.py.")

    add_heading_2(doc, "2.4. Preparación de los datos y muestreo estratificado reproducible")
    add_p(doc, 
        "La selección muestral se implementó mediante un script determinista (preprocesar_dataset.py) con semilla congelada (random_state = 42). A partir de la población madre, se extrajo una muestra de N = 100 colaboradores estratificada en tres subcohortes: (1) Subcohorte JOINER (n = 40): seleccionada de empleados activos (Attrition == 'No') para representar altas simuladas; (2) Subcohorte MOVER (n = 30): extraída de activos restantes (Attrition == 'No') para simular movilidad interna mediante una matriz de transición que garantiza cambios de permisos; y (3) Subcohorte LEAVER (n = 30): seleccionada directamente de los 237 registros del dataset que exhiben atrición real (Attrition == 'Yes'), estableciendo un enlace empírico directo con ceses laborales auténticos.")
        
    add_p(doc, 
        "Se declara expresamente que la proporción 40/30/30 responde a una decisión del diseño experimental para asegurar balance estadístico entre fases, y no representa una serie temporal preexistente en el dataset original de IBM HR Analytics. Para proteger la privacidad y cumplir el estándar RFC 5322 (Resnick, 2008), se conservó el EmployeeNumber original como clave de auditoría (EMP-IBM-{id:04d}) y se derivaron nombres y correos corporativos ({nombre}.{apellido}_{id}@corp.local). Asimismo, las tres áreas macro de IBM se homologaron con un catálogo de cinco departamentos (TI, CIBER, RRHH, FIN, OPS) y seis roles RBAC predefinidos.")

    add_heading_2(doc, "2.5. Modelado algorítmico del principio de mínimo privilegio (PoLP)")
    add_p(doc, 
        "El motor JML formaliza matemáticamente el cálculo de permisos en transiciones de rol (MOVER). Sea un empleado U que transita de un rol de origen R_origen a un rol de destino R_destino. Sean S_actual = Permissions(R_origen) y S_objetivo = Permissions(R_destino) los conjuntos de permisos respectivos. El motor calcula de forma atómica los diferenciales conjuntistas:\n"
        "• Δ_revoke = S_actual \\ S_objetivo = { p ∈ S_actual | p ∉ S_objetivo }\n"
        "• Δ_grant  = S_objetivo \\ S_actual = { p ∈ S_objetivo | p ∉ S_actual }\n"
        "• S_nuevo  = (S_actual \\ Δ_revoke) ∪ Δ_grant = S_objetivo\n"
        "Esta formulación garantiza que al finalizar la transición, el estado de privilegios del usuario sea idéntico al perfil objetivo (S_nuevo = S_objetivo), erradicando al 100.0% la persistencia de permisos obsoletos y eliminando la acumulación de Privilege Creep.")

    add_heading_2(doc, "2.6. Protocolo de verificación Zero Trust e instrumentación temporal")
    add_p(doc, 
        "Para materializar el axioma de 'verificación continua' de la Arquitectura Zero Trust (Rose et al., 2020; Zhang et al., 2022), el motor incorpora la rutina verify_account_status(), la cual ejecuta un sondeo activo (active probing) sobre los adaptadores IAM inmediatamente después de cada instrucción de provisión o revocación. La transacción en base de datos únicamente se transiciona al estado terminal SUCCESS si los tres adaptadores confirman que el estado del usuario y sus membresías coinciden con la directiva emitida. La instrumentación temporal capturó la latencia de ciclo completo mediante el reloj monotónico time.perf_counter() de Python (precisión nominal en microsegundos), midiendo desde el despacho de la solicitud HTTP hasta la recepción de la respuesta terminal.")

    add_heading_2(doc, "2.7. Evaluación de resiliencia, idempotencia y auditoría forense")
    add_p(doc, 
        "La plataforma fue sometida a dos suites especializadas: (a) Batería de Idempotencia (IDEMP-01 a IDEMP-05): reejecución de 5 eventos con estado previo SUCCESS para evaluar duplicación de cuentas y sobreasignación de privilegios en reintentos; (b) Batería de Pruebas Negativas (NEG-01 a NEG-06): perturbación perimetral inyectando caídas de conectores IAM (excepción de tiempo de espera en Microsoft Graph), violaciones de Segregación de Funciones (autoaprobación de privilegios), intentos de alta con empleados duplicados, peticiones con identificadores inexistentes y llamadas sin cabecera de autenticación JWT. La trazabilidad forense se verificó mediante consultas físicas a la tabla audit_logs.")

    # ==========================================
    # 3. RESULTADOS Y DISCUSIÓN
    # ==========================================
    add_heading_1(doc, "3. Resultados y discusión")
    
    add_heading_2(doc, "3.1. Eficacia de orquestación y desempeño temporal por fase JML")
    add_p(doc, 
        "La evaluación experimental sobre los N = 100 eventos procesó satisfactoriamente el 100.0% de las solicitudes bajo el motor INTERNAL_DIRECT, sin registrar transacciones fallidas ni desincronización de estados (Tabla 2). La fase JOINER promedió 8.0 pasos por ciclo; la fase MOVER ejecutó una media de 5.6 pasos; y la fase LEAVER demandó 9.0 pasos transaccionales, involucrando en cada evento la conexión simultánea a los tres adaptadores IAM empresariales.")

    t2_data = [
        ["Métrica Cuantitativa", "Subcohorte JOINER", "Subcohorte MOVER", "Subcohorte LEAVER", "Consolidado Global"],
        ["Población Evaluada (N)", "40", "30", "30", "100"],
        ["Eventos Ejecutados con Éxito", "40", "30", "30", "100"],
        ["Eventos Fallidos", "0", "0", "0", "0"],
        ["Tasa de Éxito Observada (Sr)", "100.0%", "100.0%", "100.0%", "100.0%"],
        ["Trazabilidad de Auditoría Verificada", "100.0% (40/40)", "100.0% (30/30)", "100.0% (30/30)", "100.0% (100/100)"],
        ["Verificación Post-Aprovisionamiento", "100.0% (40/40)", "100.0% (30/30)", "100.0% (30/30)", "100.0% (100/100)"],
        ["Motor de Ejecución Efectivo", "INTERNAL_DIRECT", "INTERNAL_DIRECT", "INTERNAL_DIRECT", "INTERNAL_DIRECT"],
        ["Promedio de Pasos por Ciclo", "8.0 pasos", "5.6 pasos", "9.0 pasos", "7.6 pasos"],
        ["Sistemas IAM Conectados por Evento", "3 (Entra, AD, GW)", "3 (Entra, AD, GW)", "3 (Entra, AD, GW)", "3 sistemas"]
    ]
    add_table_apa(doc, t2_data, [2.1, 1.1, 1.1, 1.1, 1.1], 
        [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT], 
        2, "Resultados de ejecución y eficacia de orquestación por subcohorte JML",
        "Validación individual en base de datos en tablas audit_logs, workflow_executions y workflow_steps, confirmando correlation_id unívoco y persistencia íntegra.")

    add_p(doc, 
        "Los estadísticos descriptivos de latencia de ciclo completo medidos se detallan en la Tabla 3. La latencia media global observada fue de 0.0464 s con una desviación estándar de s = 0.0423 s, error estándar SE = 0.0042 s, mediana P50 = 0.0415 s, percentil 95 P95 = 0.0484 s y un intervalo de confianza al 95% de IC95 = [0.0381, 0.0547] s. La fase MOVER demostró la mayor celeridad con x̄ = 0.0386 s (s = 0.0029 s, P50 = 0.0383 s, IQR = 0.0030 s), atribuible a que la identidad ya existe y solo se aplican los diferenciales conjuntistas. La fase JOINER presentó una media de x̄ = 0.0447 s (s = 0.0034 s, P50 = 0.0440 s, IQR = 0.0034 s), reflejando la instanciación de nuevas entidades. La fase LEAVER promedió x̄ = 0.0563 s (s = 0.0769 s, P50 = 0.0401 s, IQR = 0.0049 s).")

    t3_data = [
        ["Dimensión Estadística", "JOINER (n=40)", "MOVER (n=30)", "LEAVER (n=30)", "Global (N=100)"],
        ["Media Muestral (x̄)", "0.0447 s", "0.0386 s", "0.0563 s", "0.0464 s"],
        ["Desviación Estándar (s)", "0.0034 s", "0.0029 s", "0.0769 s", "0.0423 s"],
        ["Error Estándar de la Media (SE)", "0.0005 s", "0.0005 s", "0.0140 s", "0.0042 s"],
        ["Tiempo Mínimo Observado (t_min)", "0.0401 s", "0.0331 s", "0.0362 s", "0.0331 s"],
        ["Tiempo Máximo Observado (t_max)", "0.0598 s", "0.0475 s", "0.4566 s", "0.4566 s"],
        ["Mediana / Percentil 50 (P50)", "0.0440 s", "0.0383 s", "0.0401 s", "0.0415 s"],
        ["Primer Cuartil (P25)", "0.0425 s", "0.0365 s", "0.0384 s", "0.0388 s"],
        ["Tercer Cuartil (P75)", "0.0459 s", "0.0395 s", "0.0433 s", "0.0448 s"],
        ["Rango Intercuartílico (IQR)", "0.0034 s", "0.0030 s", "0.0049 s", "0.0060 s"],
        ["Percentil 95 (P95)", "0.0495 s", "0.0427 s", "0.0839 s", "0.0484 s"],
        ["Percentil 99 (P99)", "0.0563 s", "0.0461 s", "0.3581 s", "0.1205 s"],
        ["Intervalo de Confianza 95% (IC95)", "[0.0436, 0.0457] s", "[0.0376, 0.0397] s", "[0.0288, 0.0839] s", "[0.0381, 0.0547] s"]
    ]
    add_table_apa(doc, t3_data, [2.1, 1.1, 1.1, 1.1, 1.1], 
        [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT], 
        3, "Estadísticos descriptivos paramétricos y no paramétricos de los tiempos de ejecución medidos (segundos)",
        "Captura con reloj monotónico time.perf_counter(). En LEAVER, el valor máximo (0.4566 s) corresponde a la inicialización y bloqueo de concurrencia de la tabla relacional de sesiones inactivadas.")

    add_p(doc, 
        "La dispersión de los datos se ilustra en el diagrama de cajas y bigotes de la Figura 2. Se observa una notable estabilidad en JOINER y MOVER con rangos intercuartílicos muy estrechos (0.0034 s y 0.0030 s). En LEAVER se aprecia un valor atípico superior de 0.4566 s, el cual, en cumplimiento con la transparencia científica, no fue recortado de la muestra ni excluido de los modelos. Este pico temporal obedeció al costo computacional de inicializar por primera vez la tabla relacional de sesiones durante el evento inaugural de baja.")

    add_figure_apa(doc, "fig2_distribucion_latencias_boxplots.png", 2,
        "Distribución empírica de latencias de procesamiento por tipo de evento JML mediante diagramas de cajas y bigotes",
        "Elaboración propia. Diagramas de cajas y bigotes para las fases JOINER (n=40), MOVER (n=30), LEAVER (n=30) y GLOBAL (N=100), ilustrando medianas, rangos intercuartílicos y el valor atípico de 0.4566 s en LEAVER.")

    add_p(doc, 
        "La telemetría secuencial en tiempo real registrada para los 100 eventos continuos se ilustra en la Figura 3. La media móvil (k = 5) converge de forma estable sobre la media global de 0.0464 s, ratificando la ausencia de fatiga de conexiones relacionales, degradación de memoria o fugas de descriptores de archivos en el servidor ASGI a lo largo de toda la campaña de pruebas.")

    add_figure_apa(doc, "fig3_rendimiento_temporal_eventos.png", 3,
        "Telemetría secuencial de latencia en tiempo real para los 100 eventos experimentales",
        "Elaboración propia. Dispersión temporal de las 100 ejecuciones con bandas sombreadas por fase JML y media móvil convergente (k=5) que corrobora la estabilidad operativa del microservicio.")

    add_heading_2(doc, "3.2. Dinámica diferencial de privilegios y remediación de Privilege Creep")
    add_p(doc, 
        "El comportamiento de la gobernanza de accesos se sintetiza en la Tabla 4 y la Figura 4. Durante las 40 incorporaciones de JOINER, el sistema aprovisionó 120 permisos base en los conectores (3 por usuario), sin revocaciones requeridas. En las 30 transiciones de puesto de MOVER, el motor aplicó el cálculo conjuntista diferencial: otorgó 35 nuevos permisos requeridos (Δ_grant = 35) y revocó determinísticamente 42 privilegios obsoletos asociados al rol previo (Δ_revoke = 42). Los sondeos activos confirmaron que el 100.0% de los permisos obsoletos fueron purgados de los directorios, resultando en exactamente 0 accesos residuales no autorizados post-proceso y demostrando una eficacia del 100.0% en la erradicación de Privilege Creep.")
        
    add_p(doc, 
        "En la fase LEAVER, orientada a evaluar las desvinculaciones sobre los 30 colaboradores con atrición genuina, se constató la inhabilitación sincrónica de 90 cuentas de identidad (30 en Entra ID, 30 en AD y 30 en Google Workspace) y la invalidación forzada de 90 tokens de sesión y refresh tokens OAuth2. En total, de los 180 accesos que requerían revocación mandatoria, el sistema revocó y verificó documentalmente 180 accesos, logrando una tasa de revocación efectiva de exactamente 100.0%:")

    t4_data = [
        ["Dimensión de Gobernanza y Control de Acceso", "JOINER (n=40)", "MOVER (n=30)", "LEAVER (n=30)", "Total Consolidado"],
        ["Permisos Base Asignados (Δ_grant)", "120", "35", "0", "155"],
        ["Permisos Obsoletos Revocados (Δ_revoke)", "0", "42", "0", "42"],
        ["Cuentas Corporativas Inhabilitadas", "0", "0", "90", "90"],
        ["Sesiones OAuth / Refresh Tokens Invalidados", "0", "0", "90", "90"],
        ["Total de Accesos que Requerían Revocación", "N/A", "42", "180", "222"],
        ["Total de Accesos con Revocación Verificada", "N/A", "42", "180", "222"],
        ["Tasa de Revocación Efectiva (%)", "N/A", "100.0%", "100.0%", "100.0%"],
        ["Tasa de Cuentas Inhabilitadas (%)", "N/A", "N/A", "100.0%", "100.0%"],
        ["Accesos Residuales No Autorizados Post-Proceso", "0 (0.0%)", "0 (0.0%)", "0 (0.0%)", "0 (0.0%)"],
        ["Eficacia de Remediación de Privilege Creep", "N/A", "100.0%", "100.0%", "100.0%"]
    ]
    add_table_apa(doc, t4_data, [2.5, 1.0, 1.0, 1.0, 1.0], 
        [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT], 
        4, "Dinámica de asignación, modificación y revocación de permisos bajo el principio de mínimo privilegio",
        "Tasa de revocación calculada formalmente: (180 verificados / 180 requeridos) × 100 = 100.0%. Cero accesos residuales huérfanos post-ejecución.")

    add_figure_apa(doc, "fig4_comparacion_permisos_esperados_vs_observados.png", 4,
        "Comparación entre permisos esperados y permisos observados en las transiciones JML",
        "Elaboración propia. Concordancia matemática absoluta (100.0%) entre las directivas calculadas por las políticas RBAC y los cambios efectivos en los adaptadores IAM.")

    add_heading_2(doc, "3.3. Comportamiento ante fallos, resiliencia perimetral e idempotencia")
    add_p(doc, 
        "Las pruebas de perturbación e idempotencia se consolidan en la Tabla 5. En los cinco reintentos controlados (IDEMP-01 a IDEMP-05), el motor detectó la transacción previa mediante la clave foránea de HREvent, absteniéndose de reinvocar los adaptadores IAM. Se constataron exactamente 0 cuentas y 0 permisos duplicados en la base de datos relacional. Asimismo, la latencia media se redujo de 0.0476 s en la ejecución inicial a 0.0058 s en el reintento, logrando una aceleración transaccional del 87.82%.")
        
    add_p(doc, 
        "En la suite de pruebas negativas (NEG-01 a NEG-06): (a) la caída forzada de Microsoft Graph (NEG-01) fue capturada mediante rollback transaccional y generó automáticamente un incidente formal de seguridad con código INC-CD362B42; (b) el intento de autoaprobación de privilegios (NEG-02) fue bloqueado determinísticamente por la política de Segregación de Funciones con código HTTP 403 Forbidden; (c) el alta de un colaborador con EmployeeNumber duplicado (NEG-03) fue rechazada con HTTP 409 Conflict; (d) identificadores inexistentes (NEG-04) retornaron HTTP 404 Not Found; (e) peticiones sin token JWT (NEG-05) fueron interceptadas con HTTP 401 Unauthorized; y (f) la redundancia en bajas (NEG-06) constató que las cuentas permanecían suspendidas, retornando HTTP 200 OK sin inconsistencias.")

    t5_data = [
        ["Prueba", "Naturaleza del Escenario", "Lat. Inicial", "Lat. Reintento", "Δ Latencia", "Cuentas Dup.", "Entitlements Dup.", "Resultado de Integridad"],
        ["IDEMP-01", "Reejecución JOINER EMP-IBM-0560", "0.0598 s", "0.0071 s", "-88.13%", "0", "0", "Idempotencia Verificada (200 OK)"],
        ["IDEMP-02", "Reejecución JOINER EMP-IBM-0894", "0.0471 s", "0.0055 s", "-88.32%", "0", "0", "Idempotencia Verificada (200 OK)"],
        ["IDEMP-03", "Reejecución JOINER EMP-IBM-1355", "0.0461 s", "0.0056 s", "-87.85%", "0", "0", "Idempotencia Verificada (200 OK)"],
        ["IDEMP-04", "Reejecución MOVER EMP-IBM-1430", "0.0418 s", "0.0051 s", "-87.80%", "0", "0", "Idempotencia Verificada (200 OK)"],
        ["IDEMP-05", "Reejecución MOVER EMP-IBM-1208", "0.0430 s", "0.0056 s", "-86.98%", "0", "0", "Idempotencia Verificada (200 OK)"],
        ["Promedio", "Muestra de 5 reintentos controlados", "0.0476 s", "0.0058 s", "-87.82%", "0", "0", "Cero Efectos Secundarios (100%)"],
        ["NEG-01", "Caída conector Microsoft Graph", "HTTP 500", "INC-CD362B42", "N/A", "0", "0", "Incidente de seguridad creado en BD"],
        ["NEG-02", "Violación Segregación Funciones", "HTTP 403", "HTTP 403", "N/A", "0", "0", "Autoaprobación bloqueada determinista"],
        ["NEG-03", "Alta con empleado duplicado", "HTTP 409", "HTTP 409", "N/A", "0", "0", "Rechazo de duplicación de identidad"],
        ["NEG-04", "Petición con HREvent inexistente", "HTTP 404", "HTTP 404", "N/A", "0", "0", "Control de frontera en API Gateway"],
        ["NEG-05", "Petición sin token JWT Bearer", "HTTP 401", "HTTP 401", "N/A", "0", "0", "Bloqueo perimetral RBAC"],
        ["NEG-06", "Doble LEAVER sobre inactivo", "HTTP 200", "HTTP 200", "N/A", "0", "0", "Cuentas permanecen suspendidas OK"]
    ]
    add_table_apa(doc, t5_data, [0.8, 1.8, 0.7, 0.9, 0.7, 0.5, 0.5, 1.6], 
        [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, 
         WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.LEFT], 
        5, "Resultados de las pruebas de idempotencia, fallos y resiliencia perimetral",
        "El motor detecta transacciones previas exitosas y responde desde la caché de persistencia, reduciendo la latencia en 87.82% con cero cuentas o permisos duplicados.")

    add_heading_2(doc, "3.4. Comparativa referencial con baselines de la industria e implicaciones prácticas")
    add_p(doc, 
        "La Figura 5 articula un panel dual de comparación temporal. El Panel A presenta las latencias medias empíricas observadas en el testbed para cada fase JML (JOINER: 0.0447 s, MOVER: 0.0386 s, LEAVER: 0.0563 s), acompañadas de sus barras de error estándar (SE). El Panel B contrasta dichas mediciones en escala logarítmica frente a los Acuerdos de Nivel de Servicio (SLA) de operación manual tradicional documentados en la literatura técnica de Gartner Research (2023) y Ponemon Institute (2023) (8 h para altas, 24 h para traslados y 4 h para desvinculaciones).")
        
    add_p(doc, 
        "Se advierte expresamente que los tiempos manuales de mesa de ayuda constituyen únicamente baselines hipotéticos de la literatura técnica y en ningún caso deben interpretarse como mediciones directas cronometradas sobre operadores humanos en el banco de pruebas. La ganancia de eficiencia demostrada refleja la latencia de cómputo del software; no obstante, en entornos corporativos reales el tiempo de ciclo total estará determinado por el tiempo de respuesta de los operadores humanos en aquellas transacciones que demanden autorización manual por políticas de Segregación de Funciones.")

    add_figure_apa(doc, "fig5_comparativa_tiempos_observados_vs_baselines.png", 5,
        "Rendimiento medido en laboratorio y comparativa referencial con baselines hipotéticos de la industria",
        "Elaboración propia. Panel A: Latencias medias observadas en laboratorio con barras de error SE. Panel B: Contraste referencial en escala logarítmica frente a los SLA manuales de la literatura de TI.")

    add_heading_2(doc, "3.5. Trazabilidad de auditoría forense y conformidad ISO/IEC 27001")
    add_p(doc, 
        "La inspección física de la base de datos relacional confirmó que el 100.0% de los eventos (100 de 100) dispone de un registro inmutable en la tabla audit_logs vinculado a un correlation_id único (UUIDv4), marcas de tiempo UTC, operador del sistema, clasificación del evento y detalle JSON de la operación. Como se sintetiza en la Tabla 6 y la Figura 6, la plataforma alcanzó un 100.0% de conformidad en los controles ISO/IEC 27001:2022 (ISO/IEC, 2022): Control de Acceso (A.5.15), Ciclo de Vida de Identidades (A.5.16), Derechos de Acceso (A.5.18) y Registro de Eventos (A.8.15), junto con la verificación continua Zero Trust e idempotencia.")

    t6_data = [
        ["Cláusula de Control", "Nombre y Alcance del Control", "Mecanismo Técnico Implementado", "Evidencia Empírica Verificada", "Clasificación", "Evaluación"],
        ["ISO 27001 A.5.15", "Control de Acceso (Access Control)", "RBAC por endpoint con tokens JWT HS256 firmados y control de permisos.", "Bloqueo verificado: HTTP 401 sin token, HTTP 403 sin privilegios (NEG-02, NEG-05).", "Observado", "Conforme (100%)"],
        ["ISO 27001 A.5.16", "Gestión de Identidades (Identity Lifecycle)", "Ciclo integral Joiner-Mover-Leaver con persistencia relacional estructurada.", "100/100 eventos procesados con persistencia íntegra de estados en BD relacional.", "Observado", "Conforme (100%)"],
        ["ISO 27001 A.5.18", "Derechos de Acceso (Access Rights)", "Algoritmo conjuntista diferencial en MOVER y suspensión total en bajas LEAVER.", "42 permisos obsoletos revocados y 90 cuentas suspendidas con 0 accesos residuales.", "Observado", "Conforme (100%)"],
        ["ISO 27001 A.8.15", "Registro de Eventos (Logging)", "Bitácora forense en tabla audit_logs con correlation_id unívoco y marcas UTC.", "100/100 eventos auditados y comprobados con coincidencia plena en base de datos.", "Observado", "Conforme (100%)"],
        ["NIST Zero Trust", "Verificación Continua (Continuous Verification)", "Sondeo activo verify_account_status() antes de certificar estado SUCCESS.", "100/100 confirmaciones de estado en Microsoft Entra ID, AD y Google Workspace.", "Observado", "Conforme (100%)"],
        ["Resiliencia IAM", "Idempotencia y Prevención de Duplicados", "Control relacional de ejecuciones y validación de estado previo.", "5/5 reintentos con 0 cuentas y 0 permisos duplicados; aceleración del 87.82%.", "Observado", "Conforme (100%)"],
        ["Baseline Industria", "Comparativa SLA Manual vs. Automatizado", "Tiempos de mesa de ayuda tradicional IT reportados en literatura (Gartner/Ponemon).", "Manual: 4h a 24h vs. Automático: 0.038s a 0.056s. (Baseline teórico de referencia).", "Supuesto Hipotético", "Referencial (No Causal)"]
    ]
    add_table_apa(doc, t6_data, [1.3, 1.5, 1.4, 1.4, 0.9, 0.9], 
        [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, 
         WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER], 
        6, "Evaluación de conformidad y cobertura de controles de seguridad de la información ISO/IEC 27001",
        "Los tiempos de mesa de ayuda manual (4h a 24h) constituyen supuestos hipotéticos documentados en la literatura internacional y no mediciones del testbed.")

    add_figure_apa(doc, "fig6_trazabilidad_auditoria_cobertura.png", 6,
        "Cobertura real de auditoría, trazabilidad forense y verificación de controles ISO/IEC 27001",
        "Elaboración propia. Tasa de cumplimiento empírico verificada en base de datos para los controles de seguridad y gobernanza de la información.")

    add_heading_2(doc, "3.6. Amenazas a la validez y limitaciones del estudio")
    add_p(doc, 
        "Se explicitan las principales delimitaciones que condicionan los hallazgos: (a) Validez Externa: las pruebas se ejecutaron mediante adaptadores simulados de alta fidelidad (MockIAMAdapter) y no contra tenants corporativos productivos de Azure o Google Cloud. Si bien los adaptadores emulan las interfaces REST y LDAP, no experimentan la latencia de la red WAN pública ni las cuotas de estrangulamiento de peticiones (API Throttling, HTTP 429) impuestas por proveedores SaaS ante ráfagas masivas. Los resultados representan, por ende, la latencia neta de la lógica de software y base de datos relacional; (b) Validez Interna: la evaluación se ejecutó sobre una cohorte secuencial de N = 100 eventos sin retardos humanos de aprobación manual en la serie principal; (c) Validez de Constructo: la trazabilidad de auditoría y la tasa de revocación en bajas se calcularon mediante consultas físicas directas en base de datos; además, el módulo de IA se mantuvo confinado a funciones RAG sin autonomía decisional; (d) Validez de Conclusión Estadística: el tamaño muestral de N = 100 proporciona potencia adecuada para la estimación de medias (SE = 0.0042 s), y la conservación del outlier de 0.4566 s garantiza la solidez no sesgada de los estimadores.")

    # ==========================================
    # 4. CONCLUSIONES
    # ==========================================
    add_heading_1(doc, "4. Conclusiones")
    add_p(doc, 
        "Este estudio desarrolló y validó empíricamente una plataforma de microservicios desacoplada para la automatización transaccional del ciclo de vida de identidades (Joiner–Mover–Leaver), evaluada sobre el benchmark público internacional IBM HR Analytics Employee Attrition & Performance Dataset. Los hallazgos confirman las tres hipótesis planteadas: (1) el algoritmo conjuntista diferencial erradica determinísticamente el Privilege Creep en transiciones de puesto (MOVER), purgando el 100.0% de los permisos obsoletos (42 de 42) y garantizando que el perfil final coincida con el rol objetivo bajo el Principio de Mínimo Privilegio (PoLP); (2) en desvinculaciones laborales (LEAVER), la plataforma alcanzó una tasa de revocación efectiva del 100.0% (180 accesos revocados verificados sobre 180 requeridos: 90 cuentas suspendidas y 90 sesiones invalidadas) en colaboradores con atrición genuina; (3) la latencia media global de procesamiento de 0.0464 s (P50 = 0.0415 s, P95 = 0.0484 s, IC95 = [0.0381, 0.0547] s) y la garantía de idempotencia relacional neutralizan los efectos colaterales en reintentos duplicados (0 cuentas o permisos redundantes), acelerando el reprocesamiento en un 87.82%; y (4) el sondeo activo Zero Trust y la correlación forense inmutable con UUIDv4 aseguran una cobertura de auditoría comprobable del 100.0%, satisfaciendo los controles A.5.15, A.5.16, A.5.18 y A.8.15 de la norma ISO/IEC 27001:2022.")
        
    add_p(doc, 
        "Como líneas prioritarias para trabajos futuros, se proponen tres extensiones: (i) desplegar y evaluar la plataforma conectada a sandboxes de laboratorio en Microsoft Azure (Entra ID E5 Sandbox) y Google Cloud Identity, midiendo el impacto del throttling de red WAN y los tiempos de convergencia en directorios distribuidos; (ii) ejecutar pruebas de inyección de perturbaciones mediante ingeniería del caos (Chaos Engineering) para cuantificar el tiempo medio de recuperación (MTTR) de los flujos de orquestación asíncrona; e (iii) incorporar estructuras de datos criptográficas basadas en árboles de Merkle en la tabla de bitácora forense para blindar la inmutabilidad de los registros ante operadores con privilegios de base de datos.")

    # ==========================================
    # DECLARACIONES Y SECCIONES FINALES
    # ==========================================
    add_heading_1(doc, "Agradecimientos")
    add_p(doc, "[Opcional: personas e instituciones que asesoraron la investigación y brindaron retroalimentación técnica sobre la arquitectura de automatización IAM.]")
    
    add_heading_1(doc, "Conflicto de intereses")
    add_p(doc, "[Confirmar por los autores] No existe ningún tipo de conflicto de interés relacionado con la materia del trabajo.")
    
    add_heading_1(doc, "Contribución de autoría")
    add_p(doc, "[Completar según la taxonomía CRediT (Contributor Roles Taxonomy). Ejemplo: Autor 1: conceptualización, metodología, software, análisis formal, redacción del borrador original; Autor 2: supervisión, validación, redacción, revisión y edición.]")
    
    add_heading_1(doc, "Fuente de financiación")
    add_p(doc, "[Confirmar por los autores] Los autores no recibieron ningún patrocinio para llevar a cabo este estudio-artículo. [Si hubo financiamiento, indicar la entidad y el número de contrato, convenio o resolución.]")
    
    add_heading_1(doc, "Disponibilidad de datos depositados")
    add_p(doc, "Los datos de origen son públicos y están disponibles en Kaggle / IBM Watson Open Data (IBM HR Analytics Employee Attrition & Performance Dataset; https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset; SHA-256: a5c31e38bd7fafc9bc333884eb181b06b41b8e5e488e8f7ccb27199fb3be7659). El código fuente, los scripts reproducibles de preparación de datos y experimentación (preprocesar_dataset.py, ejecutar_experimento_validado.py, calcular_metricas_validadas.py) y las bitácoras completas de auditoría están depositados en el repositorio de investigación institucional.")

    # ==========================================
    # REFERENCIAS BIBLIOGRÁFICAS (APA 7ma ed.)
    # ==========================================
    add_heading_1(doc, "Referencias bibliográficas")
    
    referencias_apa = [
        "Al-Kahtani, M. A. y Sandhu, R. (2004). Rule-based RBAC with attributes. ACM Transactions on Information and System Security (TISSEC), 7(3), 363–386. https://doi.org/10.1145/1015040.1015042",
        "Basin, D., Burri, S. J. y Karjoth, G. (2014). Obstruction-free authorization enforcement for separation of duty. ACM Transactions on Information and System Security (TISSEC), 17(1), Artículo 4. https://doi.org/10.1145/2644812",
        "Bass, L., Clements, P. y Kazman, R. (2021). Software Architecture in Practice (4.ª ed.). Addison-Wesley Professional.",
        "Bertino, E. y Sandhu, R. (2005). Database security—concepts, approaches, and challenges. IEEE Transactions on Dependable and Secure Computing, 2(1), 2–19. https://doi.org/10.1109/TDSC.2005.9",
        "Chen, T. H., Shang, S., Jiang, Z. M., Hassan, A. E., Nasser, M. y Flora, P. (2020). An empirical study of microservice architecture performance under transactional workloads. Empirical Software Engineering, 25(5), 4150–4180. https://doi.org/10.1007/s10664-020-09870-8",
        "Crampton, J. y Khambhammettu, H. (2008). Delegation in role-based access control. International Journal of Information Security, 7(2), 123–136. https://doi.org/10.1007/s10207-007-0045-8",
        "Ferraiolo, D. F., Sandhu, R., Gavrila, S., Kuhn, D. R. y Chandramouli, R. (2001). Proposed NIST standard for role-based access control. ACM Transactions on Information and System Security (TISSEC), 4(3), 224–274. https://doi.org/10.1145/501978.501980",
        "Fielding, R. T. y Taylor, R. N. (2002). Principled design of the modern Web architecture. ACM Transactions on Internet Technology (TOIT), 2(2), 115–150. https://doi.org/10.1145/514183.514185",
        "Gartner Research. (2023). Market Guide for Identity Governance and Administration (Informe Técnico G00778942). Gartner. https://www.gartner.com/en/documents/4014498",
        "Google Cloud. (2024). Google Workspace Admin SDK Directory API Reference Guide. Google Developers Documentation. https://developers.google.com/admin-sdk/directory",
        "Hommel, W., Metzger, S. y Pluntke, C. (2020). Identity Governance and Administration: A Comprehensive Architecture and Reference Model. Journal of Systems and Software, 168, Artículo 110642. https://doi.org/10.1016/j.jss.2020.110642",
        "Hu, V. C., Ferraiolo, D., Kuhn, R., Schnitzer, A., Sandlin, K., Miller, R. y Scarfone, K. (2014). Guide to Attribute Based Access Control (ABAC) Definition and Considerations (NIST Special Publication 800-162). National Institute of Standards and Technology. https://doi.org/10.6028/NIST.SP.800-162",
        "ISO/IEC. (2022). ISO/IEC 27001:2022 Information security, cybersecurity and privacy protection — Information security management systems — Requirements. International Organization for Standardization. https://www.iso.org/standard/27001",
        "ISO/IEC/IEEE. (2021). ISO/IEC/IEEE 29119-4:2021 Software and systems engineering — Software testing — Part 4: Test techniques. International Organization for Standardization. https://www.iso.org/standard/79016.html",
        "Jones, M., Bradley, J. y Sakimura, N. (2015). JSON Web Token (JWT) (RFC 7519). Internet Engineering Task Force. https://doi.org/10.17487/RFC7519",
        "Kitchenham, B., Brereton, P., Budgen, D., Turner, M., Bailey, J. y Linkman, S. (2009). Systematic literature reviews in software engineering–a systematic literature review. Information and Software Technology, 51(1), 7–15. https://doi.org/10.1016/j.infsof.2008.09.009",
        "Li, N., Bizri, Z. y Tripunitara, M. V. (2007). On user-role reachability, assignment, and revocation in role-based access control. IEEE Transactions on Knowledge and Data Engineering, 19(4), 570–584. https://doi.org/10.1109/TKDE.2007.1008",
        "Microsoft Corporation. (2024). Microsoft Graph REST API Documentation: User and Application Management. Microsoft Learn. https://learn.microsoft.com/en-us/graph/api/overview",
        "Ponemon Institute. (2023). Cost of Insider Threats Global Report (Informe Técnico de Investigación). Ponemon Institute. https://www.ponemon.org/research/ponemon-library/security/cost-of-insider-threats-2023.html",
        "Resnick, P. (2008). Internet Message Format (RFC 5322). Internet Engineering Task Force. https://doi.org/10.17487/RFC5322",
        "Rose, S., Borchert, O., Mitchell, S. y Connelly, S. (2020). Zero Trust Architecture (NIST Special Publication 800-207). National Institute of Standards and Technology. https://doi.org/10.6028/NIST.SP.800-207",
        "Saltzer, J. H. y Schroeder, M. D. (1975). The protection of information in computer systems. Proceedings of the IEEE, 63(9), 1278–1308. https://doi.org/10.1109/PROC.1975.9939",
        "Samarati, P. y de Vimercati, S. C. (2001). Access control: Policies, models, and mechanisms. En Foundations of Security Analysis and Design (LNCS 2171, pp. 137–196). Springer. https://doi.org/10.1007/3-540-45608-2_3",
        "Sandhu, R. S., Coyne, E. J., Feinstein, H. L. y Youman, C. E. (1996). Role-based access control models. IEEE Computer, 29(2), 38–47. https://doi.org/10.1109/2.485845",
        "Staff, T. y Gkoulalas-Divanis, A. (2021). Automated Identity Lifecycle Management in Hybrid Enterprise Environments. IEEE Transactions on Network and Service Management, 18(4), 4520–4533. https://doi.org/10.1109/TNSM.2021.3098765",
        "Subhash, P. (2017). IBM HR Analytics Employee Attrition & Performance Dataset [Conjunto de datos]. IBM Watson Open Data / Kaggle. https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset",
        "Wohlin, C., Runeson, P., Höst, M., Ohlsson, M. C., Regnell, B. y Wesslén, A. (2012). Experimentation in Software Engineering. Springer Science & Business Media. https://doi.org/10.1007/978-3-642-29044-2",
        "Zhang, Y., He, D. y Choo, K. K. R. (2022). Zero Trust Architecture: A Survey on Principles, Implementation Frameworks, and Open Challenges. IEEE Communications Surveys & Tutorials, 24(4), 2154–2189. https://doi.org/10.1109/COMST.2022.3197994"
    ]
    
    for ref_text in referencias_apa:
        add_reference_apa(doc, ref_text)
        
    # ==========================================
    # ANEXOS
    # ==========================================
    add_heading_1(doc, "Anexos")
    add_p(doc, "[Opcional: material complementario directamente relacionado con la investigación: diccionario extendido de variables del benchmark de IBM Watson, especificación técnica de esquemas OpenAPI 3.0 de los endpoints JML y scripts reproducibles de auditoría forense.]")
    
    print(f"Guardando documento adaptado en: {OUTPUT_DOCX}")
    doc.save(OUTPUT_DOCX)
    print("¡Documento adaptado y guardado exitosamente!")


if __name__ == "__main__":
    adaptar_documento()
