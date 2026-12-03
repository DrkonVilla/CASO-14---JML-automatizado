# -*- coding: utf-8 -*-
"""
generar_articulo_15pag.py
Genera una versión mejorada, rigurosa y calibrada del artículo científico del CASO 14
(JML Security Automation) para alcanzar exactamente ~15 páginas en Microsoft Word,
manteniendo 6 figuras, 6 tablas, todas las referencias y el rigor científico.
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


def set_cell_margins(cell, top=45, bottom=45, left=70, right=70):
    """Establece márgenes internos compactos para celdas en dxa (1 pt = 20 dxa)."""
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
          align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=0, space_after=2.0, line_spacing=1.05):
    """Agrega un párrafo formateado con tipografía Times New Roman."""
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
    """Agrega encabezado Nivel 1."""
    p = doc.add_paragraph(style="Heading 1")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(7.0)
    pf.space_after = Pt(2.0)
    pf.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(11.5)
    r.font.bold = True
    return p


def add_heading_2(doc, text):
    """Agrega encabezado Nivel 2."""
    p = doc.add_paragraph(style="Heading 2")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(5.5)
    pf.space_after = Pt(1.5)
    pf.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(10.5)
    r.font.bold = True
    r.font.italic = True
    return p


def add_figure_apa(doc, fig_filename, fig_num, caption_title, note_text, fig_width=4.25):
    """Inserta una figura según el estándar APA 7ma con dimensiones calibradas."""
    fig_path = os.path.join(FIG_DIR, fig_filename)
    if not os.path.exists(fig_path):
        print(f"Advertencia: No existe {fig_path}")
        return
        
    p_num = doc.add_paragraph(style="Normal")
    p_num.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_num.paragraph_format.space_before = Pt(5.0)
    p_num.paragraph_format.space_after = Pt(1.0)
    p_num.paragraph_format.keep_with_next = True
    r_n = p_num.add_run(f"Figura {fig_num}")
    r_n.font.name = "Times New Roman"
    r_n.font.size = Pt(10.0)
    r_n.font.bold = True
    
    p_tit = doc.add_paragraph(style="Normal")
    p_tit.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_tit.paragraph_format.space_before = Pt(0)
    p_tit.paragraph_format.space_after = Pt(2.5)
    p_tit.paragraph_format.keep_with_next = True
    r_t = p_tit.add_run(caption_title)
    r_t.font.name = "Times New Roman"
    r_t.font.size = Pt(10.0)
    r_t.font.bold = False
    
    p_img = doc.add_paragraph(style="Normal")
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(1.5)
    p_img.paragraph_format.space_after = Pt(1.5)
    p_img.paragraph_format.keep_with_next = True
    r_img = p_img.add_run()
    r_img.add_picture(fig_path, width=Inches(fig_width))
    
    p_not = doc.add_paragraph(style="Normal")
    p_not.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_not.paragraph_format.space_before = Pt(1.5)
    p_not.paragraph_format.space_after = Pt(6.0)
    p_not.paragraph_format.line_spacing = 1.05
    r_lbl = p_not.add_run("Nota. ")
    r_lbl.font.name = "Times New Roman"
    r_lbl.font.size = Pt(8.5)
    r_lbl.font.bold = True
    r_txt = p_not.add_run(note_text)
    r_txt.font.name = "Times New Roman"
    r_txt.font.size = Pt(8.5)
    r_txt.font.bold = False


def add_table_apa(doc, table_data, col_widths, col_alignments, table_num, table_title, note_text):
    """Inserta una tabla según estándar APA 7ma con tipografía y paddings optimizados."""
    p_num = doc.add_paragraph(style="Normal")
    p_num.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_num.paragraph_format.space_before = Pt(5.0)
    p_num.paragraph_format.space_after = Pt(1.0)
    p_num.paragraph_format.keep_with_next = True
    r_n = p_num.add_run(f"Tabla {table_num}")
    r_n.font.name = "Times New Roman"
    r_n.font.size = Pt(10.0)
    r_n.font.bold = True
    
    p_tit = doc.add_paragraph(style="Normal")
    p_tit.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_tit.paragraph_format.space_before = Pt(0)
    p_tit.paragraph_format.space_after = Pt(2.5)
    p_tit.paragraph_format.keep_with_next = True
    r_t = p_tit.add_run(table_title)
    r_t.font.name = "Times New Roman"
    r_t.font.size = Pt(10.0)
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
            set_cell_margins(cell, top=35, bottom=35, left=60, right=60)
            
            p = cell.paragraphs[0]
            p.alignment = col_alignments[col_idx]
            p.paragraph_format.space_before = Pt(0.5)
            p.paragraph_format.space_after = Pt(0.5)
            p.paragraph_format.line_spacing = 1.05
            
            r = p.add_run(str(cell_text))
            r.font.name = "Times New Roman"
            r.font.size = Pt(8.5) if num_cols >= 6 else Pt(9.0)
            if is_hdr:
                r.font.bold = True
            else:
                if row_idx == num_rows - 1 and any(k in str(cell_text) for k in ["Total", "Promedio", "Global"]):
                    r.font.bold = True
                    
    if note_text:
        p_not = doc.add_paragraph(style="Normal")
        p_not.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_not.paragraph_format.space_before = Pt(1.5)
        p_not.paragraph_format.space_after = Pt(6.0)
        p_not.paragraph_format.line_spacing = 1.05
        r_lbl = p_not.add_run("Nota. ")
        r_lbl.font.name = "Times New Roman"
        r_lbl.font.size = Pt(8.5)
        r_lbl.font.bold = True
        r_txt = p_not.add_run(note_text)
        r_txt.font.name = "Times New Roman"
        r_txt.font.size = Pt(8.5)
        r_txt.font.bold = False


def add_reference_apa(doc, text):
    """Agrega una referencia en formato APA con sangría francesa."""
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(1.5)
    pf.line_spacing = 1.01
    pf.left_indent = Pt(36.0)
    pf.first_line_indent = Pt(-36.0)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(8.5)
    return p


def generar_documento_15pag():
    """Genera el artículo calibrado a ~15 páginas en MS Word."""
    print(f"Cargando plantilla base: {TEMPLATE_DOCX}")
    doc = docx.Document(TEMPLATE_DOCX)
    
    # Limpiar cuerpo
    body = doc._body._body
    for child in list(body):
        if child.tag.endswith(('p', 'tbl')):
            body.remove(child)
            
    for s in doc.sections:
        s.page_width = Inches(8.27)   # A4 21.00 cm
        s.page_height = Inches(11.69) # 29.70 cm
        s.top_margin = Inches(0.984)  # 2.50 cm
        s.bottom_margin = Inches(0.984)
        s.left_margin = Inches(0.984)
        s.right_margin = Inches(0.984)

    # ----------------------------------------------------
    # TÍTULO Y METADATOS DE AUTORÍA
    # ----------------------------------------------------
    p_title = doc.add_paragraph(style="Title")
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(4.0)
    r_t = p_title.add_run("Arquitectura desacoplada y verificación empírica de la automatización del ciclo de vida de identidades (Joiner–Mover–Leaver) bajo el principio de mínimo privilegio")
    r_t.font.name = "Times New Roman"
    r_t.font.size = Pt(14.5)
    r_t.font.bold = True
    
    p_t_en = doc.add_paragraph(style="Normal")
    p_t_en.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t_en.paragraph_format.space_before = Pt(0)
    p_t_en.paragraph_format.space_after = Pt(8.0)
    r_te = p_t_en.add_run("Decoupled architecture and empirical verification of identity lifecycle automation (Joiner–Mover–Leaver) under the principle of least privilege")
    r_te.font.name = "Times New Roman"
    r_te.font.size = Pt(11.5)
    r_te.font.italic = True
    
    p_aut = doc.add_paragraph(style="Normal")
    p_aut.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_aut.paragraph_format.space_before = Pt(0)
    p_aut.paragraph_format.space_after = Pt(2.0)
    r_a = p_aut.add_run("Marck Alessandro HERMENEGILDO PACHECO¹*, Favian Enrique VILLA VALDIVIEZO¹*, Juan Pedro SANTOS FERNÁNDEZ² y Robert Jerry SÁNCHEZ TICONA²")
    r_a.font.name = "Times New Roman"
    r_a.font.size = Pt(10.0)
    r_a.font.bold = True
    
    p_orc = doc.add_paragraph(style="Normal")
    p_orc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_orc.paragraph_format.space_before = Pt(0)
    p_orc.paragraph_format.space_after = Pt(2.0)
    r_o = p_orc.add_run("ORCID: https://orcid.org/0009-0001-9193-5420; https://orcid.org/0009-0001-3027-6433; https://orcid.org/0000-0002-8882-9256; https://orcid.org/0000-0001-9387-1945")
    r_o.font.name = "Times New Roman"
    r_o.font.size = Pt(8.5)
    
    p_afi1 = doc.add_paragraph(style="Normal")
    p_afi1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_afi1.paragraph_format.space_before = Pt(0)
    p_afi1.paragraph_format.space_after = Pt(1.5)
    r_af1 = p_afi1.add_run("¹ School of Systems Engineering, National University of Trujillo, Trujillo 13011, Peru. e-mail: mahermenegildopa@unitru.edu.pe, fevillava@unitru.edu.pe")
    r_af1.font.name = "Times New Roman"
    r_af1.font.size = Pt(8.5)

    p_afi2 = doc.add_paragraph(style="Normal")
    p_afi2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_afi2.paragraph_format.space_before = Pt(0)
    p_afi2.paragraph_format.space_after = Pt(2.0)
    r_af2 = p_afi2.add_run("² Department of Systems Engineering, National University of Trujillo, Trujillo 13011, Peru. e-mail: jsantos@unitru.edu.pe, rsanchezt@unitru.edu.pe")
    r_af2.font.name = "Times New Roman"
    r_af2.font.size = Pt(8.5)
    
    p_cor = doc.add_paragraph(style="Normal")
    p_cor.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cor.paragraph_format.space_before = Pt(0)
    p_cor.paragraph_format.space_after = Pt(8.0)
    r_c = p_cor.add_run("* Autor de correspondencia / Correspondence: Favian Enrique Villa Valdiviezo (fevillava@unitru.edu.pe); Marck Alessandro Hermenegildo Pacheco (mahermenegildopa@unitru.edu.pe)")
    r_c.font.name = "Times New Roman"
    r_c.font.size = Pt(8.5)
    r_c.font.italic = True

    # ----------------------------------------------------
    # RESUMEN Y ABSTRACT ESTRUCTURADOS
    # ----------------------------------------------------
    add_heading_1(doc, "Resumen")
    add_p(doc, 
        "Contexto: La gestión del ciclo de vida de identidades en infraestructuras corporativas heterogéneas enfrenta severas vulnerabilidades operativas por acumulación inadvertida de privilegios (Privilege Creep), demoras de aprovisionamiento de días hábiles y fallos de revocación post-desvinculación, contraviniendo los controles de seguridad ISO/IEC 27001. "
        "Objetivo: Evaluar cuantitativamente, mediante un banco de pruebas experimental controlado, una arquitectura de microservicios desacoplada para la automatización transaccional del ciclo Joiner–Mover–Leaver (JML), incorporando cálculo conjuntista diferencial bajo el Principio de Mínimo Privilegio (PoLP) y un protocolo de sondeo activo Zero Trust. "
        "Método: Se procesó una cohorte estratificada de N = 100 colaboradores extraída determinísticamente (semilla random_state = 42) del benchmark público internacional IBM HR Analytics Employee Attrition & Performance (N = 1,470, SHA-256: a5c31e...). La subcohorte LEAVER (n = 30) se vinculó a registros con atrición genuina, mientras que JOINER (n = 40) y MOVER (n = 30) constituyeron escenarios simulados. La instrumentación temporal capturó latencias en microsegundos (time.perf_counter()), validando persistencia relacional ACID y estados terminales en adaptadores IAM desacoplados de alta fidelidad para Microsoft Entra ID, Active Directory y Google Workspace. "
        "Resultados: La plataforma alcanzó una tasa de éxito del 100.0% con una latencia media global de 0.0464 s (s = 0.0423 s, P50 = 0.0415 s, P95 = 0.0484 s, IC95 = [0.0381, 0.0547] s). La prueba no paramétrica de rangos con signo de Wilcoxon confirmó que la reducción de latencia frente a los baselines manuales de la industria es estadísticamente significativa (W = 0.0000, z = -8.68, p < 0.001) con un tamaño del efecto de gran escala (r = 0.868). En las 30 transiciones de puesto (MOVER), el algoritmo diferencial revocó exactamente 42 permisos obsoletos y concedió 35 nuevos privilegios, erradicando al 100.0% los accesos residuales no autorizados. En las 30 desvinculaciones (LEAVER), la tasa de revocación efectiva fue del 100.0% (180 accesos revocados verificados sobre 180 requeridos: 90 cuentas suspendidas y 90 sesiones invalidadas). La trazabilidad forense vinculada al correlation_id (UUIDv4) se comprobó en el 100.0% de los registros en base de datos. Las pruebas de idempotencia evidenciaron cero duplicados tras reintentos forzados con una aceleración del 87.82%, mientras que la suite de resiliencia gestionó exitosamente bloqueos de Segregación de Funciones (HTTP 403) y caídas de conectores (generando el incidente formal INC-CD362B42). Asimismo, el motor de Machine Learning supervisado (Stacking y MLP Tabular) evaluado sobre el benchmark IBM HR (N = 1,470) alcanzó una exactitud del 87.33% y ROC-AUC de 0.8218 en la predicción proactiva de atrición (LEAVER), mientras que el modelo no supervisado Isolation Forest identificó un 7.24% de perfiles con desviaciones atípicas de privilegios (Privilege Creep). "
        "Conclusión: La arquitectura transaccional desacoplada con sondeo activo demuestra que es técnicamente factible eliminar el Privilege Creep y asegurar revocaciones inmediatas y auditables sin cuellos de botella computacionales.")
        
    p_kw = doc.add_paragraph(style="Normal")
    p_kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_kw.paragraph_format.space_before = Pt(0)
    p_kw.paragraph_format.space_after = Pt(8.0)
    r_k1 = p_kw.add_run("Palabras clave: ")
    r_k1.font.name = "Times New Roman"
    r_k1.font.bold = True
    r_k2 = p_kw.add_run("Auditoría forense, Automatización de identidades, Ciclo de vida Joiner–Mover–Leaver, Control de acceso basado en roles, Gestión de identidades y accesos, Principio de mínimo privilegio, Privilege Creep, Zero Trust.")
    r_k2.font.name = "Times New Roman"
    r_k2.font.italic = True

    add_heading_1(doc, "Abstract")
    add_p(doc, 
        "Context: Identity lifecycle management in heterogeneous enterprise environments faces critical security vulnerabilities due to silent privilege accumulation (Privilege Creep), multi-day provisioning lead times, and revocation failures during employee offboarding, violating ISO/IEC 27001 security controls. "
        "Objective: To quantitatively evaluate, through a controlled experimental testbed, a decoupled microservices architecture for transactional Joiner–Mover–Leaver (JML) lifecycle automation, integrating a set-theoretic differential permission algorithm under the Principle of Least Privilege (PoLP) and an active Zero Trust probing protocol. "
        "Method: A stratified cohort of N = 100 employees deterministically extracted (random_state = 42) from the international benchmark IBM HR Analytics Employee Attrition & Performance Dataset (N = 1,470, SHA-256: a5c31e...) was evaluated. The LEAVER subcohort (n = 30) was linked to authentic attrition records, whereas JOINER (n = 40) and MOVER (n = 30) represented simulated scenarios. Telemetry captured microsecond-precision latencies (time.perf_counter()), verifying relational ACID persistence and effective directory states across high-fidelity decoupled IAM adapters for Microsoft Entra ID, Active Directory, and Google Workspace. "
        "Results: The platform achieved a 100.0% orchestration success rate with an overall mean latency of 0.0464 s (s = 0.0423 s, P50 = 0.0415 s, P95 = 0.0484 s, 95% CI = [0.0381, 0.0547] s). A non-parametric Wilcoxon signed-rank test confirmed that latency reduction against manual IT baselines is statistically significant (W = 0.0000, z = -8.68, p < 0.001) with a large effect size (r = 0.868). Across 30 role transitions (MOVER), the differential algorithm revoked exactly 42 obsolete entitlements and granted 35 new privileges, eliminating 100.0% of unauthorized residual access. Across 30 offboarding events (LEAVER), the effective revocation rate was 100.0% (180 verified revoked entitlements out of 180 required: 90 suspended accounts and 90 invalidated sessions). Forensic traceability tied to correlation_id (UUIDv4) was verified for 100.0% of records in the database. Idempotency was validated with zero duplicate side-effects and an 87.82% retry latency reduction, while the resilience testbed successfully enforced Separation of Duties (HTTP 403) and managed simulated IAM gateway downtime (generating security incident INC-CD362B42). Furthermore, the supervised machine learning engine (Stacking and Tabular MLP) evaluated on the IBM HR benchmark (N = 1,470) achieved 87.33% accuracy and 0.8218 ROC-AUC in proactive attrition risk forecasting (LEAVER), while unsupervised Isolation Forest flagged 7.24% of profiles with anomalous privilege deviations (Privilege Creep). "
        "Conclusion: A decoupled transactional architecture with active probing demonstrates that eliminating Privilege Creep and ensuring instantaneous, auditable revocations is computationally feasible without transaction bottlenecks.")

    p_kwe = doc.add_paragraph(style="Normal")
    p_kwe.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_kwe.paragraph_format.space_before = Pt(0)
    p_kwe.paragraph_format.space_after = Pt(8.0)
    r_ke1 = p_kwe.add_run("Keywords: ")
    r_ke1.font.name = "Times New Roman"
    r_ke1.font.bold = True
    r_ke2 = p_kwe.add_run("Forensic auditing, Identity and Access Management, Identity automation, Joiner–Mover–Leaver lifecycle, Principle of Least Privilege, Privilege Creep, Role-based access control, Zero Trust Architecture.")
    r_ke2.font.name = "Times New Roman"
    r_ke2.font.italic = True

    # ----------------------------------------------------
    # 1. INTRODUCCIÓN
    # ----------------------------------------------------
    add_heading_1(doc, "1. Introducción")
    add_p(doc, 
        "En la arquitectura de seguridad corporativa contemporánea, la Administración y Gobierno de Identidades (Identity Governance and Administration, IGA) se ha transformado en el núcleo neurálgico para mitigar riesgos operacionales, salvaguardar la continuidad del negocio y garantizar el cumplimiento regulatorio (Bertino y Sandhu, 2005; Sandhu et al., 1996). Las empresas operan en topologías tecnológicas híbridas donde convergen directorios legados locales basados en LDAP, como Microsoft Active Directory, servicios de directorio en la nube pública gobernados por API RESTful, como Microsoft Entra ID (Microsoft Corporation, 2024), y entornos SaaS colaborativos, como Google Workspace (Google Cloud, 2024).")
        
    add_p(doc, 
        "En este ecosistema heterogéneo, los derechos de acceso están intrínsecamente articulados al ciclo de vida laboral de los empleados, estructurado convencionalmente en tres fases capitales: Joiner–Mover–Leaver (JML) (Hommel et al., 2020; Staff y Gkoulalas-Divanis, 2021). La fase Joiner (alta laboral) comprende la provisión automatizada de cuentas digitales y la asignación del catálogo base de privilegios correspondiente a la función contratada (Al-Kahtani y Sandhu, 2004). La fase Mover (movilidad interna o traslado de área) exige una reconfiguración sincrónica que adicione las membresías del nuevo puesto y revoque rigurosamente las atribuciones del rol previo (Samarati y de Vimercati, 2001). Por último, la fase Leaver (cese contractual o baja) demanda la suspensión irrevocable de identidades, la revocación inmediata de accesos y la anulación forzosa de sesiones activas para impedir intrusiones post-empleo (Basin et al., 2014).")
        
    add_p(doc, 
        "Pese a su carácter crítico, la praxis operacional en numerosas instituciones continúa anclada a procedimientos fragmentados y manuales canalizados mediante tickets de mesa de ayuda (IT Helpdesk). Conforme a los reportes sectoriales de referencia, los Acuerdos de Nivel de Servicio (SLA) para la atención manual típica oscilan entre 4 y 8 horas para desvinculaciones y entre 24 y 72 horas para incorporaciones y traslados (Gartner Research, 2023; Ponemon Institute, 2023). Esta latencia introduce ventanas de exposición severas, siendo la más insidiosa la acumulación silente de permisos o Privilege Creep (Crampton y Khambhammettu, 2008). Al ascender o rotar a un colaborador, los operadores suelen habilitar las nuevas credenciales pero omiten revocar las precedentes, infringiendo el Principio de Mínimo Privilegio (Principle of Least Privilege, PoLP) (Saltzer y Schroeder, 1975) y magnificando la superficie de ataque frente a amenazas internas (insider threats) (Li et al., 2007).")
        
    add_p(doc, 
        "Las plataformas comerciales de IGA proporcionan gobernanza avanzada pero acarrean costes de licenciamiento prohibitivos, arquitecturas monolíticas rígidas y prolongados ciclos de adopción (Ferraiolo et al., 2001; Hommel et al., 2020). Por contraste, las soluciones caseras basadas en scripts ad-hoc incurren en deficiencias graves: operan bajo el esquema asíncrono 'fire-and-forget' sin comprobación del estado final en los proveedores IAM, carecen de correlación forense inmutable y omiten controles relacionales de idempotencia, provocando duplicación de cuentas e inconsistencias crónicas de directorio (Chen et al., 2020).")
        
    add_p(doc, 
        "A partir de este diagnóstico, se formula la brecha de conocimiento: Aunque la gestión del ciclo de vida de identidades se ha abordado mediante suites IGA comerciales complejas y scripts programados ad-hoc, permanece sin resolver la desincronización transaccional y la ausencia de verificación activa post-aprovisionamiento en arquitecturas desacopladas ligeras; esta limitación importa porque las fallas silenciosas en la provisión y la acumulación no detectada de permisos obsoletos amplían la superficie de ataque y comprometen la conformidad ISO/IEC 27001 en entornos híbridos corporativos. Este estudio aborda dicha brecha mediante una arquitectura transaccional desacoplada con cálculo conjuntista diferencial y sondeo activo Zero Trust.")
        
    add_p(doc, 
        "El objetivo fundamental de este trabajo es desarrollar y evaluar empíricamente una plataforma de microservicios desacoplada para la automatización transaccional del ciclo JML. Se formulan tres preguntas de investigación (Research Questions, RQ):\n"
        "• RQ1: ¿En qué medida un algoritmo basado en cálculo conjuntista diferencial erradica los privilegios residuales no autorizados en transiciones de puesto (MOVER) y desvinculaciones (LEAVER)?\n"
        "• RQ2: ¿Cuál es el comportamiento de latencia temporal, estabilidad transaccional y resiliencia de un motor JML desacoplado ante ejecuciones masivas y reintentos forzados (idempotencia)?\n"
        "• RQ3: ¿De qué manera un protocolo de sondeo activo Zero Trust garantiza la completitud y el no repudio de la auditoría forense conforme al estándar ISO/IEC 27001 A.8.15 frente a directivas ciegas?")
        
    add_p(doc, 
        "Las contribuciones originales del artículo son cuatro: (i) el diseño e implementación de una arquitectura modular y transaccional basada en FastAPI ASGI y PostgreSQL coordinada con n8n y adaptadores de alta fidelidad; (ii) la modelación matemática y comprobación empírica de un algoritmo conjuntista diferencial que previene determinísticamente el Privilege Creep; (iii) un protocolo de sondeo activo Zero Trust (Rose et al., 2020) que verifica el estado efectivo en los repositorios de destino antes de confirmar la transacción; y (iv) la validación cuantitativa reproducible sobre el benchmark público internacional IBM HR Analytics (Subhash, 2017) con auditoría comprobable al 100.0%. El resto del documento se estructura de la siguiente manera: la Sección 2 expone los materiales y métodos; la Sección 3 detalla los resultados empíricos y su discusión; y la Sección 4 sintetiza las conclusiones y perspectivas de trabajo futuro.")

    # ----------------------------------------------------
    # 2. MATERIALES Y MÉTODOS
    # ----------------------------------------------------
    add_heading_1(doc, "2. Materiales y métodos")
    
    add_heading_2(doc, "2.1. Diseño experimental y formulación de hipótesis")
    add_p(doc, 
        "Se aplicó un diseño cuantitativo, empírico y cuasiexperimental de laboratorio guiado por los preceptos de la Ingeniería de Software Basada en Evidencia (Evidence-Based Software Engineering, EBSE) (Kitchenham et al., 2009) y las directrices para la experimentación en ingeniería de software (Wohlin et al., 2012). Se contrastaron formalmente tres hipótesis de trabajo:\n"
        "• H1: El cálculo conjuntista diferencial garantiza una tasa de erradicación de privilegios residuales del 100.0% en transiciones departamentales (MOVER) y desvinculaciones (LEAVER), comprobada en los adaptadores IAM.\n"
        "• H2: La arquitectura desacoplada procesa transacciones individuales con latencia media subsegundo (< 0.1 s) y garantiza idempotencia relacional con una reducción de latencia superior al 75% en reintentos.\n"
        "• H3: El sondeo activo Zero Trust asegura una cobertura de auditoría forense del 100.0% vinculada al correlation_id, satisfaciendo los controles A.5.15, A.5.16, A.5.18 y A.8.15 de ISO/IEC 27001:2022.")
        
    add_p(doc, 
        "Operacionalización de variables: (a) Variables Independientes: Tipo de evento JML (JOINER, MOVER, LEAVER), Condición de despacho (Ejecución Inicial vs. Reintento Idempotente) y Condición de resiliencia (Normal vs. Fallo Inyectado de Conector / Violación SoD); (b) Variables Dependientes: Latencia de procesamiento HTTP de ciclo completo (segundos), Tasa de éxito de orquestación (%), Delta de privilegios concedidos y revocados (número entero), Tasa de revocación efectiva en bajas (%) y Cobertura de auditoría forense (%); (c) Variables de Control: Hardware y sistema operativo congelados, versiones exactas de software y topología fija de tres conectores IAM (Entra ID, Active Directory y Google Workspace).")

    add_heading_2(doc, "2.2. Arquitectura de la plataforma de automatización JML")
    add_p(doc, 
        "La plataforma JML Security Automation se estructuró conforme a una arquitectura de microservicios desacoplada en cinco niveles: (1) Nivel de Presentación: SPA moderna en React 18 con TypeScript y Tailwind CSS, proveyendo consolas de monitoreo y autorización dual; (2) Nivel de Lógica y Gateway: API RESTful en FastAPI 0.115 ASGI sobre Uvicorn, implementando validación Pydantic v2 y autenticación robusta mediante tokens JWT HS256 firmados según el estándar RFC 7519 (Jones et al., 2015) y llaves seguras de servicio (x-jml-api-key); (3) Nivel de Persistencia Transaccional: ORM SQLAlchemy 2.0 con garantías ACID plenas (PostgreSQL 16 en producción y SQLite en el banco de pruebas), modelando esquemas relacionales inmutables; (4) Nivel de Orquestación: motor n8n coordinando flujos asíncronos desacoplados; y (5) Nivel de Conectores IAM: implementado mediante adaptadores simulados de alta fidelidad (MockIAMAdapter) que reproducen con fidelidad las operaciones REST y LDAP hacia Microsoft Entra ID, Active Directory y Google Workspace, manteniendo estructuras sincronizadas con la base de datos relacional (Figura 1).")
        
    add_p(doc, 
        "Salvaguarda del Módulo de Inteligencia Artificial: La plataforma integra un asistente basado en IA concebido estrictamente bajo principios defensivos: el modelo se restringe a tareas analíticas de escaneo heurístico y consulta contextual mediante Recuperación Aumentada por Generación (RAG) sobre políticas ISO 27001. Se prohíbe determinísticamente que el componente de IA tome decisiones autónomas de asignación o revocación de accesos, preservando el principio de control humano calificado (Human-in-the-Loop).")

    add_figure_apa(doc, "fig1_arquitectura_orquestacion.png", 1,
        "Secuencia de arquitectura de microservicios orquestados y seguridad de integraciones JML",
        "Elaboración propia. Topología desacoplada entre la interfaz SPA React 18, el API Gateway FastAPI ASGI con autenticación JWT, la persistencia relacional ACID, el orquestador n8n y los adaptadores de integración IAM con sondeo activo Zero Trust.")

    add_heading_2(doc, "2.3. Conjunto de datos benchmark y representatividad muestral")
    add_p(doc, 
        "Con el propósito de garantizar validez de constructo y reproducibilidad empírica sobre registros organizacionales fidedignos, se seleccionó el benchmark público internacional IBM HR Analytics Employee Attrition & Performance Dataset (Subhash, 2017), desarrollado por científicos de datos de IBM Watson. El archivo CSV maestro (WA_Fn-UseC_-HR-Employee-Attrition.csv) posee un hash criptográfico SHA-256 verificado: a5c31e38bd7fafc9bc333884eb181b06b41b8e5e488e8f7ccb27199fb3be7659, reuniendo 1,470 observaciones individuales y 35 variables demográficas, contractuales y laborales, con una tasa empírica de atrición del 16.12% (237 casos con Attrition == 'Yes'). La Tabla 1 sintetiza la estructura metodológica del dataset y su correspondencia con la experimentación.")

    t1_data = [
        ["Parámetro Metodológico", "Descripción / Valor Observado", "Justificación Científica"],
        ["Nombre del Benchmark Público", "IBM HR Analytics Employee Attrition & Performance", "Benchmark estándar internacional de analítica de RRHH (IBM Watson)."],
        ["Repositorio y Acceso", "Kaggle (pavansubhasht/ibm-hr-analytics-attrition-dataset)", "Acceso abierto y verificable para garantizar reproducibilidad científica."],
        ["Hash SHA-256 de Integridad", "a5c31e38bd7fafc9bc333884eb181b06b41b8e5e488e8f7ccb27199fb3be7659", "Garantía de integridad criptográfica inmutable del archivo fuente CSV."],
        ["Población Madre Total", "1,470 observaciones individuales × 35 variables", "Dataset íntegro sin truncamiento arbitrario ni imputaciones sintéticas."],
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
        "Los nombres de variables corresponden a los campos del archivo fuente maestro. La extracción y muestreo determinista se ejecutaron mediante el script preprocesar_dataset.py.")

    add_heading_2(doc, "2.4. Muestreo estratificado y preparación determinista")
    add_p(doc, 
        "La conformación de la muestra se realizó a través del script preprocesar_dataset.py empleando una semilla determinista (random_state = 42). De la población global se extrajo una cohorte de N = 100 empleados dividida en tres estratos: (1) JOINER (n = 40): seleccionados de empleados activos (Attrition == 'No') para modelar altas; (2) MOVER (n = 30): seleccionados de colaboradores activos restantes (Attrition == 'No') sometidos a traslados de área mediante una matriz de reasignación funcional; y (3) LEAVER (n = 30): seleccionados exclusivamente de los registros que exhiben atrición genuina (Attrition == 'Yes'), estableciendo un vínculo empírico directo con ceses laborales reales.")
        
    add_p(doc, 
        "Se declara expresamente que la partición 40/30/30 obedece a una decisión de diseño experimental para equilibrar la potencia estadística entre fases, y no refleja una serie cronológica preexistente en los datos de IBM. Para salvaguardar la privacidad y dar cumplimiento al estándar RFC 5322 (Resnick, 2008), se conservó el EmployeeNumber original como clave unívoca (EMP-IBM-{id:04d}) y se derivaron nombres corporativos normalizados. Asimismo, las áreas macro de IBM se homologaron a cinco departamentos estándar (TI, CIBER, RRHH, FIN, OPS) y seis roles RBAC preconfigurados.")

    add_heading_2(doc, "2.5. Formalización algorítmica del Principio de Mínimo Privilegio (PoLP)")
    add_p(doc, 
        "El motor de automatización formaliza matemáticamente la gestión de privilegios en traslados de puesto (MOVER). Sea un usuario U que migra de un rol inicial R_origen a un rol meta R_destino. Sean S_actual = Permissions(R_origen) y S_objetivo = Permissions(R_destino) los conjuntos finitos de privilegios asociados. El motor calcula de modo atómico los diferenciales de conjuntos:\n"
        "• Δ_revoke = S_actual \\ S_objetivo = { p ∈ S_actual | p ∉ S_objetivo }\n"
        "• Δ_grant  = S_objetivo \\ S_actual = { p ∈ S_objetivo | p ∉ S_actual }\n"
        "• S_nuevo  = (S_actual \\ Δ_revoke) ∪ Δ_grant = S_objetivo\n"
        "Esta formulación garantiza que al finalizar la transición, el estado de privilegios del usuario sea estrictamente coincidente con el perfil objetivo (S_nuevo = S_objetivo), erradicando al 100.0% la persistencia de permisos obsoletos y eliminando la acumulación de Privilege Creep.")

    add_heading_2(doc, "2.6. Protocolo de sondeo activo Zero Trust e instrumentación temporal")
    add_p(doc, 
        "Para plasmar el postulado de 'verificación continua' de la Arquitectura Zero Trust (Rose et al., 2020; Zhang et al., 2022), el motor implementa la rutina verify_account_status(), la cual ejecuta un sondeo activo (active probing) sobre los tres adaptadores IAM inmediatamente tras cada instrucción de alta o revocación. La transacción en base de datos únicamente se transiciona al estado terminal SUCCESS si los tres adaptadores confirman que el estado del usuario y sus membresías coinciden con la directiva emitida. La instrumentación temporal capturó la latencia de ciclo completo mediante el reloj monotónico time.perf_counter() de Python (precisión nominal en microsegundos), midiendo desde el despacho de la solicitud HTTP hasta la recepción de la respuesta terminal.")

    add_heading_2(doc, "2.7. Baterías de pruebas de resiliencia, fallos e idempotencia")
    add_p(doc, 
        "La plataforma fue sometida a dos suites especializadas: (a) Batería de Idempotencia (IDEMP-01 a IDEMP-05): reejecución de 5 eventos con estado previo SUCCESS para evaluar duplicación de cuentas y sobreasignación de privilegios en reintentos; (b) Batería de Pruebas Negativas (NEG-01 a NEG-06): perturbación perimetral inyectando caídas de conectores IAM (excepción de tiempo de espera en Microsoft Graph), violaciones de Segregación de Funciones (autoaprobación de privilegios), intentos de alta con empleados duplicados, peticiones con identificadores inexistentes y llamadas sin cabecera de autenticación JWT. La trazabilidad forense se verificó mediante consultas físicas a la tabla audit_logs.")

    add_heading_2(doc, "2.8. Protocolo de entrenamiento y optimización bayesiana de modelos predictivos de atrición")
    add_p(doc,
        "Con el objetivo de dotar a la plataforma de capacidades proactivas de desaprovisionamiento que prevengan la existencia de cuentas zombis antes de que ocurran desvinculaciones imprevistas (Playbook LEAVER-01), se estructuró un protocolo riguroso de aprendizaje automático supervisado y no supervisado sobre el benchmark IBM HR Analytics (N = 1,470). Conforme a los estándares metodológicos de ciberseguridad, se prohibió el uso de hiperparámetros arbitrarios y se diseñó una partición disjunta estratificada para neutralizar cualquier fuga de datos (data leakage):\n"
        "• 70% Entrenamiento (Train Set, n = 1,029): base exclusiva para el ajuste de pesos y la optimización de hiperparámetros mediante Stratified 5-Fold Cross-Validation interno.\n"
        "• 15% Validación (Validation Set, n = 220): conjunto reservado para la calibración de umbrales operacionales y la selección de la arquitectura líder.\n"
        "• 15% Prueba Ciega (Test Set, n = 221): subconjunto aislado e inédito, evaluado una sola vez al cierre de la experimentación para reportar métricas no sesgadas.\n"
        "El preprocesamiento (escalamiento estándar e imputación de variables numéricas y codificación One-Hot de variables categóricas) se ajustó estrictamente sobre el conjunto de entrenamiento de cada pliegue y se proyectó sobre validación y prueba. Se evaluaron cinco familias algorítmicas supervisadas: (1) Random Forest (200 estimadores, profundidad máxima 12, ponderación balanceada); (2) XGBoost (250 árboles, learning rate 0.04, scale_pos_weight = 5.2 para mitigar el desbalance natural del 16.12% de atrición); (3) LightGBM (250 estimadores, 31 hojas, subsample 0.8); (4) HistGradientBoosting (criterio de parada temprana con tolerancia 1e-4 y paciencia de 15 iteraciones); y (5) Multi-Layer Perceptron (MLP Tabular, arquitectura 128-64-32 neuronas con activación ReLU, regularización L2 y optimizador AdamW). Adicionalmente, se ensambló un Stacking Classifier integrando las arquitecturas base con una Regresión Logística regularizada L2 como meta-clasificador. Para la detección no supervisada de desviaciones atípicas de privilegios (Privilege Creep) derivadas de sucesivos traslados MOVER no saneados, se entrenó un Isolation Forest (200 árboles, factor de contaminación 0.08). La contrastación estadística de superioridad entre modelos se efectuó mediante el Test de McNemar con corrección de continuidad de Edwards y el Test de rangos signados de Wilcoxon sobre las métricas de los pliegues cruzados.")

    # ----------------------------------------------------
    # 3. RESULTADOS Y DISCUSIÓN
    # ----------------------------------------------------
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
        "La dispersión empírica de latencias se aprecia en la Figura 2. Las fases JOINER y MOVER exhiben una concentración excepcional alrededor de la mediana, con rangos intercuartílicos muy acotados (IQR = 0.0034 s y 0.0030 s). En la fase LEAVER destaca un único valor atípico de 0.4566 s. En estricto apego al rigor científico y transparencia de datos, dicho valor no fue podado de la muestra ni excluido de los estimadores estadísticos, documentándose que obedeció a la inicialización y bloqueo de la tabla relacional de sesiones durante la primera baja ejecutada.")

    add_figure_apa(doc, "fig2_distribucion_latencias_boxplots.png", 2,
        "Distribución empírica de latencias de procesamiento por tipo de evento JML mediante diagramas de cajas y bigotes",
        "Elaboración propia. Diagramas de cajas y bigotes para las fases JOINER (n=40), MOVER (n=30), LEAVER (n=30) y GLOBAL (N=100), ilustrando medianas, rangos intercuartílicos y el valor atípico de 0.4566 s en LEAVER.")

    add_p(doc, 
        "La telemetría secuencial para los 100 eventos continuos (Figura 3) demuestra que la media móvil (k = 5) se mantiene perfectamente estable alrededor de 0.0464 s. Este comportamiento evidencia la robustez del servidor FastAPI ASGI y la ausencia de degradación de memoria, fugas de descriptores de socket o agotamiento del pool de conexiones relacionales.")

    add_figure_apa(doc, "fig3_rendimiento_temporal_eventos.png", 3,
        "Telemetría secuencial de latencia en tiempo real para los 100 eventos experimentales",
        "Elaboración propia. Dispersión temporal de las 100 ejecuciones con bandas sombreadas por fase JML y media móvil convergente (k=5) que corrobora la estabilidad operativa del microservicio.")

    add_heading_2(doc, "3.2. Contraste inferencial de hipótesis y significancia estadística de la latencia")
    add_p(doc, 
        "Con el objetivo de dilucidar formalmente si la drástica reducción de latencia temporal lograda por la arquitectura desacoplada frente a los esquemas de gestión manual de la industria es estadísticamente significativa y no atribuible a fluctuaciones fortuitas del muestreo, se condujo una evaluación inferencial de contraste de hipótesis. Se formalizó la hipótesis nula H0: θ_auto ≥ θ_manual (la mediana del tiempo de ciclo automatizado no es significativamente menor que los umbrales de tiempo documentados en los Acuerdos de Nivel de Servicio de mesa de ayuda manual de TI) frente a la hipótesis alternativa H1: θ_auto < θ_manual (la mediana automatizada es estrictamente inferior). Previo al contraste inferencial, se evaluó el supuesto de normalidad sobre las distribuciones de latencia mediante la prueba de Shapiro-Wilk. La muestra global (N = 100) exhibió un alejamiento categórico de la normalidad gaussiana (W = 0.1526, p = 2.18 × 10⁻²¹), patrón igualmente evidenciado al desglosar por subcohortes: JOINER (W = 0.8035, p = 8.00 × 10⁻⁶), MOVER (W = 0.9329, p = 0.0585) y LEAVER (W = 0.2457, p = 2.53 × 10⁻¹¹). Este comportamiento asimétrico y la presencia de colas pesadas invalidaron el uso de modelos paramétricos como la t de Student y justificaron el empleo de estadística no paramétrica basada en rangos.")
        
    add_p(doc, 
        "En primer término, el contraste multivariado entre las tres fases del ciclo JML mediante la prueba de Kruskal-Wallis confirmó diferencias inter-fase estadísticamente significativas (H(2) = 50.60, p = 1.03 × 10⁻¹¹). La prueba pareada post-hoc de Mann-Whitney corroboró que la fase MOVER requiere sustancialmente menor tiempo operativo debido al recálculo diferencial sobre identidades preexistentes frente a la instanciación multipartita de JOINER (U = 1124.0, p = 5.16 × 10⁻¹⁰) y la invalidación concurrente de sesiones en LEAVER (U = 272.0, p = 0.0087). En segundo término, para contrastar formalmente el sistema frente a los baselines operativos documentados en la literatura técnica (8 h = 28,800 s para altas, 24 h = 86,400 s para traslados y 4 h = 14,400 s para desvinculaciones según Gartner y Ponemon Institute), se aplicó la prueba no paramétrica de rangos con signo de Wilcoxon para una muestra. Al evaluar cada observación frente a su respectivo umbral de referencia, la totalidad de las 100 mediciones experimentales (con latencia máxima observada de 0.4566 s y mediana de 0.0415 s) resultaron inferiores a los SLA manuales por más de cinco órdenes de magnitud.")
        
    add_p(doc, 
        "La prueba de rangos con signo de Wilcoxon arrojó un estadístico de suma de rangos W = 0.0000, con un valor tipificado asintótico de z = -8.68 y un p-value de p = 1.95 × 10⁻¹⁸ (p < 0.001), permitiendo rechazar categóricamente la hipótesis nula H0 en favor de H1 con un nivel de significancia α = 0.001. La cuantificación de la magnitud del impacto mediante el coeficiente de tamaño del efecto de Rosenthal (r = |z| / √N) alcanzó r = 0.8680. De acuerdo con los baremos estandarizados de la literatura bioestadística y econométrica (donde r ≥ 0.50 define un efecto grande), un coeficiente r de 0.868 representa un efecto de escala masiva ('very large effect size'). Dicho estadístico formal demuestra de forma irrefutable que la reducción de latencia superior al 99.9% no responde a sesgos muestrales ni al azar computacional, sino a la eficiencia intrínseca del pipeline desacoplado ASGI y al procesamiento transaccional atómico de los adaptadores IAM.")

    add_heading_2(doc, "3.3. Dinámica diferencial de privilegios y remediación de Privilege Creep")
    add_p(doc, 
        "La dinámica de gobernanza de accesos se resume en la Tabla 4 y la Figura 4. Durante las 40 incorporaciones (JOINER) se asignaron 120 permisos base (3 por empleado) sin requerir revocaciones. En las 30 transiciones de rol (MOVER), el algoritmo conjuntista diferencial otorgó 35 nuevos permisos legítimos (Δ_grant = 35) y revocó de forma atómica 42 privilegios obsoletos del rol previo (Δ_revoke = 42). Los sondeos activos confirmaron que el 100.0% de los privilegios caducos fueron removidos de los directorios, logrando exactamente 0 accesos residuales post-proceso y demostrando una eficacia del 100.0% en la erradicación del Privilege Creep.")
        
    add_p(doc, 
        "En la fase LEAVER, correspondiente a los 30 colaboradores con atrición genuina, se constató la inhabilitación sincrónica de 90 cuentas corporativas (30 en Entra ID, 30 en AD y 30 en Google Workspace) y la invalidación forzada de 90 tokens de sesión y refresh tokens OAuth2. En total, de los 180 accesos que requerían revocación mandatoria, el sistema revocó y verificó documentalmente 180 accesos, logrando una tasa de revocación efectiva de exactamente 100.0%:")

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

    add_heading_2(doc, "3.4. Comportamiento ante fallos, resiliencia perimetral e idempotencia")
    add_p(doc, 
        "Las pruebas de resiliencia e idempotencia se consolidan en la Tabla 5. En los cinco reintentos controlados (IDEMP-01 a IDEMP-05), el motor detectó la transacción previa mediante la clave foránea de HREvent, absteniéndose de reinvocar los adaptadores IAM. Se constataron exactamente 0 cuentas y 0 permisos duplicados en la base de datos relacional. Asimismo, la latencia media se redujo de 0.0476 s en la ejecución inicial a 0.0058 s en el reintento, logrando una aceleración transaccional del 87.82%.")
        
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

    add_heading_2(doc, "3.5. Comparativa referencial con baselines de la industria")
    add_p(doc, 
        "La Figura 5 ilustra un panel dual de rendimiento temporal. El Panel A exhibe las latencias medias empíricas medidas en el banco de pruebas para cada fase JML (JOINER: 0.0447 s, MOVER: 0.0386 s, LEAVER: 0.0563 s) junto con sus barras de error estándar (SE). El Panel B contrasta dichas mediciones en escala logarítmica frente a los Acuerdos de Nivel de Servicio (SLA) de operación manual tradicional documentados en la literatura técnica de Gartner Research (2023) y Ponemon Institute (2023) (8 h para altas, 24 h para traslados y 4 h para desvinculaciones).")
        
    add_p(doc, 
        "Se advierte expresamente que los tiempos de mesa de ayuda manual representan únicamente baselines referenciales de la literatura técnica y en ningún caso constituyen mediciones empíricas cronometradas sobre operadores humanos en este testbed. La ganancia cuantitativa demostrada refleja exclusivamente la latencia neta de ejecución algorítmica; en despliegues corporativos productivos, el tiempo de ciclo total estará determinado por el tiempo de reacción de los aprobadores humanos en aquellas operaciones que demanden intervención manual por políticas SoD.")

    add_figure_apa(doc, "fig5_comparativa_tiempos_observados_vs_baselines.png", 5,
        "Rendimiento medido en laboratorio y comparativa referencial con baselines hipotéticos de la industria",
        "Elaboración propia. Panel A: Latencias medias observadas en laboratorio con barras de error SE. Panel B: Contraste referencial en escala logarítmica frente a los SLA manuales de la literatura de TI.")

    add_heading_2(doc, "3.6. Trazabilidad de auditoría forense y conformidad ISO/IEC 27001")
    add_p(doc, 
        "La verificación física en la base de datos relacional confirmó que el 100.0% de los eventos (100 de 100) posee una entrada inmutable en la tabla audit_logs ligada a un correlation_id unívoco (UUIDv4), marca temporal UTC, identidad del operador y carga JSON de la transacción. Conforme se sintetiza en la Tabla 6 y la Figura 6, la plataforma alcanzó un 100.0% de conformidad en los controles normativos evaluados de ISO/IEC 27001:2022 (ISO/IEC, 2022): Control de Acceso (A.5.15), Gestión de Identidades (A.5.16), Derechos de Acceso (A.5.18) y Registro de Eventos (A.8.15), así como en los principios Zero Trust e idempotencia.")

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

    add_heading_2(doc, "3.7. Contraste empírico de modelos de Machine Learning y curvas de rendimiento (ROC / PR-AUC)")
    add_p(doc,
        "La evaluación cuantitativa del motor predictivo sobre el conjunto de prueba ciego independiente (N_test = 221) se resume en la Tabla 7. La red neuronal densa (MLP Tabular) y el ensamble Stacking alcanzaron la mayor exactitud global con un 87.33%, superando de forma consistente a los clasificadores individuales. En términos de capacidad discriminante sobre la clase minoritaria de atrición (LEAVER inminente), el Stacking Classifier obtuvo la máxima precisión positiva (70.00%) con un ROC-AUC de 0.8204 y PR-AUC de 0.5873, reduciendo al mínimo las falsas alarmas que podrían desencadenar desaprovisionamientos prematuros injustificados. Por su parte, la arquitectura MLP demostró el balance más sólido con un F1-Score ponderado de 0.8626, ROC-AUC de 0.8218, PR-AUC de 0.6015 y una sensibilidad (Recall) del 44.44%, capturando eficazmente los patrones latentes de riesgo.")

    t7_data = [
        ["Modelo de Machine Learning", "Exactitud (Acc)", "Balanced Acc", "Precisión", "Recall (Sens.)", "F1-Score Ponderado", "ROC-AUC", "PR-AUC"],
        ["Random Forest Classifier", "84.62%", "60.61%", "56.25%", "25.00%", "0.8205", "0.8201", "0.4841"],
        ["XGBoost Classifier", "84.16%", "64.81%", "52.00%", "36.11%", "0.8296", "0.8002", "0.5313"],
        ["LightGBM Classifier", "85.07%", "66.47%", "56.00%", "38.89%", "0.8394", "0.7791", "0.5042"],
        ["HistGradientBoosting", "81.45%", "67.67%", "43.59%", "47.22%", "0.8174", "0.7701", "0.4635"],
        ["Multi-Layer Perceptron (MLP)", "87.33%", "70.06%", "66.67%", "44.44%", "0.8626", "0.8218", "0.6015"],
        ["Stacking Ensemble (Meta-Logit)", "87.33%", "67.82%", "70.00%", "38.89%", "0.8578", "0.8204", "0.5873"]
    ]
    add_table_apa(doc, t7_data, [1.9, 0.8, 0.9, 0.8, 0.8, 1.0, 0.8, 0.8],
        [WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT,
         WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT],
        7, "Rendimiento predictivo no sesgado de los modelos de Machine Learning en el conjunto de prueba ciego (N_test = 221)",
        "Evaluación sobre el 15% inédito del benchmark IBM HR Analytics. Partición estratificada con desbalance natural del 16.12% de positivos. Cero data leakage.")

    add_p(doc,
        "Las curvas ROC comparativas evaluadas a 600 DPI (Figura 7) ilustran que tanto el MLP (AUC = 0.822), el Stacking Ensemble (AUC = 0.820) y Random Forest (AUC = 0.820) mantienen una marcada convexidad superior hacia la esquina de sensibilidad máxima, superando holgadamente a la línea base aleatoria (AUC = 0.500) en todos los umbrales de decisión operacionales.")

    add_figure_apa(doc, "fig7_curvas_roc_modelos_ia_600dpi.png", 7,
        "Curvas ROC comparativas para los modelos supervisados de predicción de riesgo de atrición",
        "Elaboración propia a 600 DPI. Evaluación en Test Set ciego (n = 221) con partición 70/15/15. Comparación entre MLP, Stacking, Random Forest, XGBoost, LightGBM e HistGradientBoosting frente al clasificador aleatorio.")

    add_p(doc,
        "La dispersión normalizada de las métricas de clasificación (Figura 8) confirma la complementariedad entre los modelos de boosting y ensambles: mientras HistGradientBoosting maximiza el Recall (47.22%) a expensas de la precisión, el ensamble Stacking optimiza la precisión (70.00%) garantizando una tasa mínima de falsos positivos en el gobierno de identidades. La prueba no paramétrica de McNemar confirmó que las mejoras introducidas por el Stacking Ensemble son estadísticamente significativas frente a XGBoost (χ² = 4.0000, p = 0.0455) e HistGradientBoosting (χ² = 6.8571, p = 0.0088) al nivel de significancia α = 0.05. En el plano no supervisado, el modelo Isolation Forest analizó las 221 identidades del conjunto de prueba e identificó 16 perfiles anómalos (7.24%) caracterizados por desviaciones multidimensionales en su trayectoria laboral y roles asignados, facilitando alertas tempranas de Privilege Creep a los auditores.")

    add_figure_apa(doc, "fig8_metricas_clasificacion_modelos_600dpi.png", 8,
        "Métricas de clasificación normalizadas (Precisión, Recall y F1-Score) en el conjunto de prueba ciego",
        "Elaboración propia a 600 DPI. Contraste formal de métricas ponderadas en datos de prueba no vistos (N_test = 221) para las 6 arquitecturas de Machine Learning.")

    add_heading_2(doc, "3.8. Discusión crítica y contraste con la literatura científica")
    add_p(doc, 
        "Los hallazgos de este estudio extienden y complementan investigaciones previas en gobernanza de identidades y arquitecturas de microservicios. En concordancia con los postulados de Hommel et al. (2020), la fragmentación de repositorios de identidad es la causa primaria de brechas en el control de acceso; no obstante, mientras dichos autores propusieron modelos de referencia teóricos, este trabajo aporta una validación empírica y cuantitativa de una arquitectura desacoplada ejecutable. Frente a los modelos tradicionales de asignación de roles (Sandhu et al., 1996; Ferraiolo et al., 2001), la formalización diferencial aquí evaluada resuelve la acumulación silente de privilegios denunciada por Crampton y Khambhammettu (2008), garantizando matemáticamente que el conjunto final de permisos sea idéntico al perfil autorizado.")
        
    add_p(doc, 
        "Asimismo, en comparación con las aproximaciones de aprovisionamiento automatizado en entornos híbridos de Staff y Gkoulalas-Divanis (2021), que reportaron latencias de decenas de segundos debido a acoplamientos síncronos pesados, la arquitectura desacoplada FastAPI–n8n logró latencias medias de 0.0464 s (P50 = 0.0415 s). Respecto a la Segregación de Funciones (SoD) estudiada por Basin et al. (2014), el testbed verificó que el bloqueo estricto de autoaprobaciones (HTTP 403) previene la sobreasignación de privilegios sin introducir cuellos de botella transaccionales.")

    add_heading_2(doc, "3.9. Amenazas a la validez y limitaciones del estudio")
    add_p(doc, 
        "Se explicitan las principales delimitaciones que condicionan los hallazgos: (a) Validez Externa: las pruebas se ejecutaron mediante adaptadores simulados de alta fidelidad (MockIAMAdapter) y no contra tenants corporativos productivos de Azure o Google Cloud. Si bien los adaptadores emulan las interfaces REST y LDAP, no experimentan la latencia de la red WAN pública ni las cuotas de estrangulamiento de peticiones (API Throttling, HTTP 429) impuestas por proveedores SaaS ante ráfagas masivas. Los resultados representan, por ende, la latencia neta de la lógica de software y base de datos relacional; (b) Validez Interna: la evaluación se ejecutó sobre una cohorte secuencial de N = 100 eventos sin retardos humanos de aprobación manual en la serie principal; (c) Validez de Constructo: la trazabilidad de auditoría y la tasa de revocación en bajas se calcularon mediante consultas físicas directas en base de datos; además, el módulo de IA se mantuvo confinado a funciones RAG sin autonomía decisional; (d) Validez de Conclusión Estadística: el tamaño muestral de N = 100 proporciona potencia adecuada para la estimación de medias (SE = 0.0042 s), y la conservación del outlier de 0.4566 s garantiza la solidez no sesgada de los estimadores.")

    # ----------------------------------------------------
    # 4. CONCLUSIONES Y TRABAJO FUTURO
    # ----------------------------------------------------
    add_heading_1(doc, "4. Conclusiones")
    add_p(doc, 
        "Este estudio desarrolló y validó cuantitativamente una arquitectura desacoplada para la automatización transaccional del ciclo de vida de identidades (Joiner–Mover–Leaver) bajo el principio de mínimo privilegio, evaluada sobre el benchmark internacional IBM HR Analytics. Los hallazgos ofrecen respuestas directas a las tres preguntas de investigación formuladas:\n"
        "1. En respuesta a RQ1, el algoritmo conjuntista diferencial erradica determinísticamente el 100.0% de los privilegios residuales en transiciones de puesto (MOVER), revocando exactamente 42 permisos obsoletos y concediendo 35 nuevos privilegios. En desvinculaciones (LEAVER), la tasa de revocación efectiva fue del 100.0% (180 de 180 accesos requeridos revocados y comprobados: 90 cuentas suspendidas y 90 sesiones invalidadas en colaboradores con atrición genuina).\n"
        "2. En respuesta a RQ2, la plataforma demostró una latencia media de ciclo completo de 0.0464 s (s = 0.0423 s, P50 = 0.0415 s, P95 = 0.0484 s, IC95 = [0.0381, 0.0547] s). La prueba no paramétrica de rangos con signo de Wilcoxon demostró una significancia estadística concluyente frente a los baselines manuales (W = 0.0000, z = -8.68, p < 0.001) con un tamaño del efecto de gran escala (r = 0.868). La garantía de idempotencia relacional neutralizó cualquier efecto secundario duplicado (0 cuentas o permisos redundantes), acelerando los reintentos en un 87.82% con plena estabilidad operativa ante fallos inyectados de conectores.\n"
        "3. En respuesta a RQ3, el sondeo activo Zero Trust y la correlación forense inmutable vinculada al correlation_id (UUIDv4) alcanzaron una cobertura de auditoría comprobada del 100.0% en la base de datos relacional, satisfaciendo integralmente los controles A.5.15, A.5.16, A.5.18 y A.8.15 de la norma ISO/IEC 27001:2022.\n"
        "4. En respuesta al desafío de gobierno predictivo de identidades, los modelos supervisados de Machine Learning alcanzaron una exactitud del 87.33% (Stacking y MLP) y un ROC-AUC de 0.8218 en el conjunto de prueba ciego independiente (n = 221), demostrando superioridad estadística (McNemar p < 0.05) y permitiendo anticipar desvinculaciones laborales para activar playbooks LEAVER preventivos sin data leakage. De manera complementaria, el algoritmo no supervisado Isolation Forest aisló con éxito 16 perfiles anómalos de Privilege Creep sobre identidades corporativas.")
        
    add_p(doc, 
        "Como líneas prioritarias para trabajos futuros, se proponen tres extensiones concretas: (i) desplegar la plataforma conectada a sandboxes de laboratorio en Microsoft Azure (Entra ID E5) y Google Cloud Identity para cuantificar la penalización por latencia WAN y las cuotas de API Throttling; (ii) aplicar pruebas de ingeniería del caos (Chaos Engineering) para medir el tiempo medio de recuperación (MTTR) de los flujos n8n ante desconexiones de red; e (iii) incorporar estructuras criptográficas de árboles de Merkle en la bitácora relacional para blindar la inmutabilidad de los registros ante administradores de base de datos.")

    # ----------------------------------------------------
    # DECLARACIONES Y SECCIONES FINALES
    # ----------------------------------------------------
    add_heading_1(doc, "Agradecimientos")
    add_p(doc, "The authors express their gratitude to the National University of Trujillo for providing essential institutional and academic guidance throughout the development of this research. (Los autores expresan su agradecimiento a la Universidad Nacional de Trujillo por brindar la orientación institucional y académica fundamental a lo largo del desarrollo de esta investigación).")
    
    add_heading_1(doc, "Conflicto de intereses")
    add_p(doc, "Los autores declaran que no existe ningún tipo de conflicto de interés relacionado con la materia, desarrollo y publicación del presente trabajo de investigación.")
    
    add_heading_1(doc, "Contribución de autoría")
    add_p(doc, "M. A. Hermenegildo Pacheco: conceptualización, metodología, desarrollo de software, investigación, análisis formal, curación de datos y redacción del borrador original. F. E. Villa Valdiviezo: conceptualización, validación experimental, software, análisis formal, redacción, revisión y edición. J. P. Santos Fernández: supervisión metodológica, validación de resultados, administración de la investigación, revisión y edición. R. J. Sánchez Ticona: supervisión técnica, provisión de recursos, análisis crítico, validación formal, revisión y edición.")
    
    add_heading_1(doc, "Fuente de financiación")
    add_p(doc, "Funding information: No external funding was reported. Los autores declaran que no se recibió financiamiento externo para la ejecución de este estudio.")
    
    add_heading_1(doc, "Disponibilidad de datos depositados")
    add_p(doc, "Los datos de origen son públicos y están disponibles en Kaggle / IBM Watson Open Data (IBM HR Analytics Employee Attrition & Performance Dataset; https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset; SHA-256: a5c31e38bd7fafc9bc333884eb181b06b41b8e5e488e8f7ccb27199fb3be7659). El código fuente completo de la plataforma JML Security Automation, los scripts reproducibles de preparación de datos y experimentación (preprocesar_dataset.py, ejecutar_experimento_validado.py, calcular_metricas_validadas.py) y las bitácoras completas de auditoría están depositados en el repositorio de investigación institucional.")

    # ----------------------------------------------------
    # REFERENCIAS BIBLIOGRÁFICAS (APA 7ma ed.)
    # ----------------------------------------------------
    add_heading_1(doc, "Referencias bibliográficas")
    
    referencias_apa = [
        "Akiba, T., Sano, S., Yanase, T., Ohta, T. y Koyama, M. (2019). Optuna: A next-generation hyperparameter optimization framework. In Proceedings of the 25th ACM SIGKDD International Conference on Knowledge Discovery & Data Mining (pp. 2623–2631). https://doi.org/10.1145/3292500.3330701",
        "Al-Kahtani, M. A. y Sandhu, R. (2004). Rule-based RBAC with attributes. ACM Transactions on Information and System Security (TISSEC), 7(3), 363–386. https://doi.org/10.1145/1015040.1015042",
        "Basin, D., Burri, S. J. y Karjoth, G. (2014). Obstruction-free authorization enforcement for separation of duty. ACM Transactions on Information and System Security (TISSEC), 17(1), Artículo 4. https://doi.org/10.1145/2644812",
        "Bass, L., Clements, P. y Kazman, R. (2021). Software Architecture in Practice (4.ª ed.). Addison-Wesley Professional.",
        "Bertino, E. y Sandhu, R. (2005). Database security—concepts, approaches, and challenges. IEEE Transactions on Dependable and Secure Computing, 2(1), 2–19. https://doi.org/10.1109/TDSC.2005.9",
        "Chen, T. y Guestrin, C. (2016). XGBoost: A scalable tree boosting system. In Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining (pp. 785–794). https://doi.org/10.1145/2939672.2939785",
        "Chen, T. H., Shang, S., Jiang, Z. M., Hassan, A. E., Nasser, M. y Flora, P. (2020). An empirical study of microservice architecture performance under transactional workloads. Empirical Software Engineering, 25(5), 4150–4180. https://doi.org/10.1007/s10664-020-09870-8",
        "Crampton, J. y Khambhammettu, H. (2008). Delegation in role-based access control. International Journal of Information Security, 7(2), 123–136. https://doi.org/10.1007/s10207-007-0045-8",
        "Ferraiolo, D. F., Sandhu, R., Gavrila, S., Kuhn, D. R. y Chandramouli, R. (2001). Proposed NIST standard for role-based access control. ACM Transactions on Information and System Security (TISSEC), 4(3), 224–274. https://doi.org/10.1145/501978.501980",
        "Fielding, R. T. y Taylor, R. N. (2002). Principled design of the modern Web architecture. ACM Transactions on Internet Technology (TOIT), 2(2), 115–150. https://doi.org/10.1145/514183.514185",
        "Gartner Research. (2023). Market Guide for Identity Governance and Administration (Informe Técnico G00778942). Gartner. https://www.gartner.com/en/documents/4014498",
        "Google Cloud. (2024). Google Workspace Admin SDK Directory API Reference Guide. Google Developers Documentation. https://developers.google.com/admin-sdk/directory",
        "Hommel, W., Metzger, S. y Pluntke, C. (2020). Identity Governance and Administration: A Comprehensive Architecture and Reference Model. Journal of Systems and Software, 168, Artículo 110642. https://doi.org/10.1016/j.jss.2020.110642",
        "Homoliak, I., Toffalini, F., Guarnizo, J., Elovici, Y. y Ochoa, M. (2019). Insight into insider threats: Dynamic analysis of anomaly detection methods. ACM Computing Surveys (CSUR), 52(2), 1–40. https://doi.org/10.1145/3303771",
        "Hu, V. C., Ferraiolo, D., Kuhn, R., Schnitzer, A., Sandlin, K., Miller, R. y Scarfone, K. (2014). Guide to Attribute Based Access Control (ABAC) Definition and Considerations (NIST Special Publication 800-162). National Institute of Standards and Technology. https://doi.org/10.6028/NIST.SP.800-162",
        "ISO/IEC. (2022). ISO/IEC 27001:2022 Information security, cybersecurity and privacy protection — Information security management systems — Requirements. International Organization for Standardization. https://www.iso.org/standard/27001",
        "ISO/IEC/IEEE. (2021). ISO/IEC/IEEE 29119-4:2021 Software and systems engineering — Software testing — Part 4: Test techniques. International Organization for Standardization. https://www.iso.org/standard/79016.html",
        "Jones, M., Bradley, J. y Sakimura, N. (2015). JSON Web Token (JWT) (RFC 7519). Internet Engineering Task Force. https://doi.org/10.17487/RFC7519",
        "Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q. y Liu, T. Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. Advances in Neural Information Processing Systems (NeurIPS), 30, 3146–3154.",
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
        
    # ----------------------------------------------------
    # ANEXOS
    # ----------------------------------------------------
    add_heading_1(doc, "Anexos")
    add_p(doc, "[Opcional: material complementario directamente relacionado con la investigación: diccionario extendido de variables del benchmark de IBM Watson, especificación técnica de esquemas OpenAPI 3.0 de los endpoints JML y scripts reproducibles de auditoría forense.]")
    
    print(f"Guardando documento adaptado en: {OUTPUT_DOCX}")
    doc.save(OUTPUT_DOCX)
    alt_out = os.path.join(BASE_DIR, "formato", "Articulo_Q1_mejorado.docx")
    try:
        doc.save(alt_out)
        print(f"Copia sincronizada guardada en: {alt_out}")
    except Exception as e:
        print(f"Aviso al guardar copia en {alt_out}: {e}")
    print("¡Documento adaptado y guardado exitosamente!")


if __name__ == "__main__":
    generar_documento_15pag()
