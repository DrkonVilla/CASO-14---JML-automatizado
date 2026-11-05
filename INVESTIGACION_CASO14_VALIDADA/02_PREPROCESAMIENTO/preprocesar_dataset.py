"""
Script de Preprocesamiento y Derivación Científica del Dataset Experimental JML
Caso 14: Onboarding/Offboarding Automatizado (Joiner-Mover-Leaver)

Fuente Pública Auténtica:
IBM HR Analytics Employee Attrition & Performance Dataset
Archivo de Entrada: WA_Fn-UseC_-HR-Employee-Attrition.csv
SHA-256: a5c31e38bd7fafc9bc333884eb181b06b41b8e5e488e8f7ccb27199fb3be7659
Población: 1,470 registros x 35 variables
"""

import os
import csv
import json
import hashlib
from datetime import date, timedelta
import pandas as pd
import numpy as np

# Configuración de reproducibilidad experimental
RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_CSV = os.path.join(BASE_DIR, "..", "01_DATASET_PUBLICO", "WA_Fn-UseC_-HR-Employee-Attrition.csv")
OUTPUT_CSV = os.path.join(BASE_DIR, "dataset_jml_procesado.csv")
DICT_JSON = os.path.join(BASE_DIR, "diccionario_variables.json")
DICT_MD = os.path.join(BASE_DIR, "diccionario_variables.md")
MAPPING_MD = os.path.join(BASE_DIR, "tabla_correspondencia_variables.md")
TRANSFORM_JSON = os.path.join(BASE_DIR, "registro_transformaciones.json")

# Nombres y apellidos estandarizados para pseudonimización RFC 5322
FIRST_NAMES = [
    "Carlos", "Mariana", "Mateo", "Ana", "Jorge", "Lucia", "Diego", "Valeria", "Fernando", "Camila",
    "Gabriel", "Daniela", "Alejandro", "Paula", "Ricardo", "Elena", "Hugo", "Rosa", "Esteban", "Lorena",
    "Javier", "Beatriz", "Rodrigo", "Susana", "Pablo", "Adriana", "Ignacio", "Carmen", "Felipe", "Gloria"
]

LAST_NAMES = [
    "Mendoza", "Silva", "Navarro", "Gomez", "Torres", "Morales", "Vargas", "Castillo", "Flores", "Rojas",
    "Paredes", "Salazar", "Cardenas", "Herrera", "Medina", "Rios", "Aguilar", "Vega", "Pena", "Bravo",
    "Cruz", "Guzman", "Delgado", "Santana", "Campos", "Figueroa", "Munoz", "Pacheco", "Ortiz", "Soto"
]

# Catálogo Corporativo JML (Sincronizado con seed_data.py)
# Departamentos: TI, CIBER, RRHH, FIN, OPS
DEPARTMENTS_CATALOG = {
    "TI": "Tecnología e Información",
    "CIBER": "Ciberseguridad y Riesgos",
    "RRHH": "Recursos Humanos",
    "FIN": "Finanzas y Contabilidad",
    "OPS": "Operaciones Comerciales"
}

POSITIONS_CATALOG = {
    "DEV-SR": {"title": "Ingeniero de Software Senior", "dept_code": "TI"},
    "SYS-ADMIN": {"title": "Administrador de Sistemas Cloud", "dept_code": "TI"},
    "SEC-ANALYST": {"title": "Analista de Ciberseguridad", "dept_code": "CIBER"},
    "HR-ANALYST": {"title": "Analista de Nómina y Selección", "dept_code": "RRHH"},
    "FIN-ACCOUNTANT": {"title": "Contador General", "dept_code": "FIN"},
    "OPS-LEAD": {"title": "Líder de Operaciones Comerciales", "dept_code": "OPS"}
}

def compute_sha256(filepath: str) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()

def map_ibm_to_catalog(dept_ibm: str, role_ibm: str):
    """
    Mapeo transparente de departamentos y cargos del dataset IBM HR
    hacia el catálogo estructurado de la plataforma JML.
    """
    if dept_ibm == "Research & Development":
        if role_ibm in ["Research Scientist", "Laboratory Technician"]:
            return "TI", "DEV-SR"
        elif role_ibm in ["Research Director", "Manufacturing Director"]:
            return "TI", "SYS-ADMIN"
        elif role_ibm == "Healthcare Representative":
            return "CIBER", "SEC-ANALYST"
        else:
            return "TI", "DEV-SR"
    elif dept_ibm == "Sales":
        return "OPS", "OPS-LEAD"
    elif dept_ibm == "Human Resources":
        return "RRHH", "HR-ANALYST"
    else:
        return "TI", "DEV-SR"

def get_mover_target(current_pos_code: str):
    """
    Regla explícita de transición de puesto para MOVER
    diseñada para evaluar cálculo diferencial de privilegios (PoLP).
    """
    transition_rules = {
        "DEV-SR": "SEC-ANALYST",        # TI -> CIBER (Revoca SG-Devs, GW-All; Concede GW-Security)
        "SYS-ADMIN": "SEC-ANALYST",     # TI -> CIBER
        "SEC-ANALYST": "DEV-SR",        # CIBER -> TI (Revoca GW-Security; Concede SG-Devs, GW-All)
        "OPS-LEAD": "FIN-ACCOUNTANT",   # OPS -> FIN (Concede AD-Finance-Sensitive-Share)
        "HR-ANALYST": "OPS-LEAD",       # RRHH -> OPS
        "FIN-ACCOUNTANT": "OPS-LEAD"    # FIN -> OPS (Revoca AD-Finance-Sensitive-Share)
    }
    target_pos = transition_rules.get(current_pos_code, "DEV-SR")
    target_dept = POSITIONS_CATALOG[target_pos]["dept_code"]
    return target_dept, target_pos

def process_dataset():
    print("=" * 70)
    print(" PREPROCESAMIENTO Y DERIVACIÓN DEL DATASET EXPERIMENTAL JML")
    print("=" * 70)

    if not os.path.exists(INPUT_CSV):
        raise FileNotFoundError(f"No se encuentra el archivo de entrada: {INPUT_CSV}")

    input_hash = compute_sha256(INPUT_CSV)
    print(f"Archivo de Entrada: {INPUT_CSV}")
    print(f"Hash SHA-256: {input_hash}")

    df_raw = pd.read_csv(INPUT_CSV)
    total_raw = len(df_raw)
    print(f"Total registros leídos: {total_raw} | Columnas: {len(df_raw.columns)}")

    # Validar columnas esenciales del dataset IBM HR
    required_cols = [
        "EmployeeNumber", "Age", "Gender", "Department", "JobRole", "Attrition",
        "YearsAtCompany", "YearsInCurrentRole", "MonthlyIncome", "TotalWorkingYears",
        "EducationField", "JobSatisfaction"
    ]
    for c in required_cols:
        assert c in df_raw.columns, f"Columna obligatoria '{c}' ausente en el dataset original"

    # Separar poblaciones para muestreo estratificado reproducible
    df_no_attrition = df_raw[df_raw["Attrition"] == "No"].copy()
    df_yes_attrition = df_raw[df_raw["Attrition"] == "Yes"].copy()
    print(f"Población Attrition == 'No': {len(df_no_attrition)}")
    print(f"Población Attrition == 'Yes': {len(df_yes_attrition)}")

    # Selección reproducible de cohortes
    # 40 JOINER de no-attrition
    sample_joiner = df_no_attrition.sample(n=40, random_state=RANDOM_SEED)
    remaining_no_attrition = df_no_attrition.drop(sample_joiner.index)

    # 30 MOVER de remaining no-attrition
    sample_mover = remaining_no_attrition.sample(n=30, random_state=RANDOM_SEED)

    # 30 LEAVER extraídos directamente de Attrition == 'Yes' auténtico
    sample_leaver = df_yes_attrition.sample(n=30, random_state=RANDOM_SEED)

    print(f"Muestras seleccionadas: JOINER={len(sample_joiner)}, MOVER={len(sample_mover)}, LEAVER={len(sample_leaver)}")

    processed_records = []
    base_date = date(2026, 1, 15)
    rec_counter = 1

    def build_record(row, event_type, hire_offset_days):
        nonlocal rec_counter
        emp_num_orig = int(row["EmployeeNumber"])
        emp_code = f"EMP-IBM-{emp_num_orig:04d}"
        
        first_name = FIRST_NAMES[(rec_counter - 1) % len(FIRST_NAMES)]
        last_name = LAST_NAMES[(rec_counter - 1) % len(LAST_NAMES)]
        email = f"{first_name.lower()}.{last_name.lower()}_{emp_num_orig}@corp.local"
        dni = f"7{emp_num_orig:07d}"[-8:]

        current_dept_code, current_pos_code = map_ibm_to_catalog(row["Department"], row["JobRole"])
        current_dept_name = DEPARTMENTS_CATALOG[current_dept_code]
        current_pos_title = POSITIONS_CATALOG[current_pos_code]["title"]

        effective_date = base_date + timedelta(days=hire_offset_days)

        if event_type == "JOINER":
            target_dept_name = ""
            target_pos_title = ""
            target_dept_code = ""
            target_pos_code = ""
        elif event_type == "MOVER":
            t_dept_code, t_pos_code = get_mover_target(current_pos_code)
            target_dept_code = t_dept_code
            target_pos_code = t_pos_code
            target_dept_name = DEPARTMENTS_CATALOG[t_dept_code]
            target_pos_title = POSITIONS_CATALOG[t_pos_code]["title"]
        else: # LEAVER
            target_dept_name = ""
            target_pos_title = ""
            target_dept_code = ""
            target_pos_code = ""

        rec = {
            # Identificadores de Registro Experimental
            "record_id": rec_counter,
            "experimental_scenario_id": f"SCEN-{event_type}-{rec_counter:03d}",
            "event_type": event_type,
            "is_simulated_scenario": True,
            "effective_date": effective_date.isoformat(),
            
            # Variables de Identidad Pseudonimizada (RFC 5322)
            "employee_number": emp_code,
            "first_name": first_name,
            "last_name": last_name,
            "email": email,
            "national_id": dni,
            
            # Variables del Catálogo Corporativo JML
            "current_department_code": current_dept_code,
            "current_department": current_dept_name,
            "current_position_code": current_pos_code,
            "current_position": current_pos_title,
            "target_department_code": target_dept_code,
            "target_department": target_dept_name,
            "target_position_code": target_pos_code,
            "target_position": target_pos_title,
            
            # Variables Originales Auténticas del Dataset IBM HR
            "original_employee_number": emp_num_orig,
            "original_age": int(row["Age"]),
            "original_gender": str(row["Gender"]),
            "original_department": str(row["Department"]),
            "original_job_role": str(row["JobRole"]),
            "original_attrition": str(row["Attrition"]),
            "original_years_at_company": int(row["YearsAtCompany"]),
            "original_years_in_current_role": int(row["YearsInCurrentRole"]),
            "original_monthly_income": int(row["MonthlyIncome"]),
            "original_total_working_years": int(row["TotalWorkingYears"]),
            "original_education_field": str(row["EducationField"]),
            "original_job_satisfaction": int(row["JobSatisfaction"]),
            "original_environment_satisfaction": int(row["EnvironmentSatisfaction"]),
            "source_benchmark": "IBM HR Analytics Employee Attrition & Performance",
            "source_dataset_sha256": input_hash
        }
        rec_counter += 1
        return rec

    # Construcción de la cohorte estructurada
    for idx, (_, row) in enumerate(sample_joiner.iterrows()):
        processed_records.append(build_record(row, "JOINER", (idx * 5) % 90))

    for idx, (_, row) in enumerate(sample_mover.iterrows()):
        processed_records.append(build_record(row, "MOVER", 90 + (idx * 4) % 120))

    for idx, (_, row) in enumerate(sample_leaver.iterrows()):
        processed_records.append(build_record(row, "LEAVER", 210 + (idx * 3) % 150))

    # Guardar CSV procesado
    df_out = pd.DataFrame(processed_records)
    df_out.to_csv(OUTPUT_CSV, index=False, encoding="utf-8")
    print(f"\n[OK] Dataset experimental exportado: {OUTPUT_CSV}")
    print(f"     Total registros: {len(df_out)} (40 JOINER, 30 MOVER, 30 LEAVER)")

    # 2. Generar Registro de Transformaciones (Audit Log de Datos)
    transform_log = {
        "dataset_name": "IBM HR Analytics Employee Attrition & Performance Dataset",
        "source_file": "WA_Fn-UseC_-HR-Employee-Attrition.csv",
        "sha256_hash": input_hash,
        "source_rows": total_raw,
        "selected_sample_size": len(df_out),
        "random_seed": RANDOM_SEED,
        "sampling_distribution": {
            "JOINER": {"count": 40, "source_attrition_filter": "No", "scenario_type": "Simulated initial hire"},
            "MOVER": {"count": 30, "source_attrition_filter": "No", "scenario_type": "Simulated role transition with differential RBAC delta"},
            "LEAVER": {"count": 30, "source_attrition_filter": "Yes", "scenario_type": "Empirical attrition termination scenario"}
        },
        "pseudonymization": {
            "technique": "Deterministic mapping from EmployeeNumber to RFC 5322 corporate email",
            "first_names_count": len(FIRST_NAMES),
            "last_names_count": len(LAST_NAMES)
        },
        "catalog_mapping": {
            "departments_mapped": list(DEPARTMENTS_CATALOG.values()),
            "positions_mapped": [p["title"] for p in POSITIONS_CATALOG.values()]
        }
    }
    with open(TRANSFORM_JSON, "w", encoding="utf-8") as f:
        json.dump(transform_log, f, indent=2, ensure_ascii=False)
    print(f"[OK] Registro de transformaciones exportado: {TRANSFORM_JSON}")

    # 3. Generar Diccionario de Variables JSON
    var_dict = {
        "metadata": {
            "dataset_title": "Dataset Experimental JML (Joiner-Mover-Leaver) Validado",
            "base_benchmark": "IBM HR Analytics Employee Attrition & Performance",
            "sha256": input_hash,
            "total_records": len(df_out)
        },
        "variables": [
            {"name": "record_id", "type": "Integer", "category": "Identificador", "description": "Índice correlativo secuencial del experimento (1 a 100)."},
            {"name": "experimental_scenario_id", "type": "String", "category": "Identificador", "description": "Código unívoco del escenario de prueba (SCEN-JOINER-xxx)."},
            {"name": "event_type", "type": "Categorical", "category": "Diseño Experimental", "values": ["JOINER", "MOVER", "LEAVER"], "description": "Fase del ciclo de vida IAM evaluada."},
            {"name": "is_simulated_scenario", "type": "Boolean", "category": "Metodología", "description": "Declara expresamente si el evento es un escenario experimental simulado."},
            {"name": "effective_date", "type": "Date (ISO 8601)", "category": "Diseño Experimental", "description": "Fecha efectiva de aplicación de la directiva de provisión."},
            {"name": "employee_number", "type": "String", "category": "Identidad Pseudonimizada", "description": "Identificador corporativo normalizado (EMP-IBM-xxxx)."},
            {"name": "first_name", "type": "String", "category": "Identidad Pseudonimizada", "description": "Nombre de pila asignado determinísticamente."},
            {"name": "last_name", "type": "String", "category": "Identidad Pseudonimizada", "description": "Apellido asignado determinísticamente."},
            {"name": "email", "type": "String (RFC 5322)", "category": "Identidad Pseudonimizada", "description": "Cuenta de correo corporativo para aprovisionamiento IAM."},
            {"name": "national_id", "type": "String", "category": "Identidad Pseudonimizada", "description": "Documento nacional de identidad generado para la prueba."},
            {"name": "current_department", "type": "String", "category": "Catálogo JML", "description": "Departamento funcional actual del colaborador."},
            {"name": "current_position", "type": "String", "category": "Catálogo JML", "description": "Cargo actual con matriz de entitlements asociada."},
            {"name": "target_department", "type": "String", "category": "Catálogo JML (Mover)", "description": "Departamento destino para eventos MOVER."},
            {"name": "target_position", "type": "String", "category": "Catálogo JML (Mover)", "description": "Puesto objetivo para el cálculo diferencial de permisos."},
            {"name": "original_employee_number", "type": "Integer", "category": "Dato Original Auténtico", "description": "EmployeeNumber original del dataset IBM HR."},
            {"name": "original_age", "type": "Integer", "category": "Dato Original Auténtico", "description": "Edad empírica registrada en IBM HR."},
            {"name": "original_gender", "type": "String", "category": "Dato Original Auténtico", "description": "Género registrado en el benchmark IBM."},
            {"name": "original_department", "type": "String", "category": "Dato Original Auténtico", "description": "Departamento original registrado por IBM Watson."},
            {"name": "original_job_role", "type": "String", "category": "Dato Original Auténtico", "description": "Cargo original en el dataset público IBM HR."},
            {"name": "original_attrition", "type": "String", "category": "Dato Original Auténtico", "values": ["Yes", "No"], "description": "Variable objetivo de atrición original en IBM HR."},
            {"name": "original_years_at_company", "type": "Integer", "category": "Dato Original Auténtico", "description": "Años de servicio en la organización según IBM HR."},
            {"name": "original_years_in_current_role", "type": "Integer", "category": "Dato Original Auténtico", "description": "Años en el puesto actual según IBM HR."},
            {"name": "original_monthly_income", "type": "Integer (USD)", "category": "Dato Original Auténtico", "description": "Ingreso mensual registrado en el dataset IBM."},
            {"name": "original_total_working_years", "type": "Integer", "category": "Dato Original Auténtico", "description": "Años acumulados de experiencia laboral total."},
            {"name": "original_education_field", "type": "String", "category": "Dato Original Auténtico", "description": "Área de formación académica en el benchmark IBM."},
            {"name": "original_job_satisfaction", "type": "Integer (1-4)", "category": "Dato Original Auténtico", "description": "Nivel de satisfacción laboral (escala Likert)."},
            {"name": "original_environment_satisfaction", "type": "Integer (1-4)", "category": "Dato Original Auténtico", "description": "Satisfacción con el entorno de trabajo (Likert)."}
        ]
    }
    with open(DICT_JSON, "w", encoding="utf-8") as f:
        json.dump(var_dict, f, indent=2, ensure_ascii=False)
    print(f"[OK] Diccionario de variables exportado: {DICT_JSON}")

    # 4. Generar Diccionario en Markdown
    with open(DICT_MD, "w", encoding="utf-8") as f:
        f.write("# Diccionario de Variables del Dataset Experimental JML\n\n")
        f.write("**Benchmark Base**: IBM HR Analytics Employee Attrition & Performance Dataset  \n")
        f.write(f"**Hash SHA-256 de Entrada**: `{input_hash}`  \n")
        f.write(f"**Total de Casos Evaluados**: {len(df_out)} (40 JOINER, 30 MOVER, 30 LEAVER)  \n\n")
        f.write("| Variable | Tipo de Dato | Clasificación | Valores / Rango | Descripción Metodológica |\n")
        f.write("| :--- | :--- | :--- | :--- | :--- |\n")
        for v in var_dict["variables"]:
            vals = ", ".join(v.get("values", [])) if "values" in v else "Continuo / Específico"
            f.write(f"| `{v['name']}` | {v['type']} | {v['category']} | {vals} | {v['description']} |\n")
    print(f"[OK] Diccionario Markdown exportado: {DICT_MD}")

    # 5. Generar Tabla de Correspondencia entre Variables Originales y JML
    with open(MAPPING_MD, "w", encoding="utf-8") as f:
        f.write("# Tabla de Correspondencia: Variables Originales IBM HR vs. Entorno JML\n\n")
        f.write("Esta tabla documenta la trazabilidad estricta entre las variables originales del benchmark público de IBM Watson y los atributos utilizados en la plataforma de automatización JML.\n\n")
        f.write("| Variable Original IBM HR | Tipo Original | Variable Homologada JML | Tipo JML | Transformación Aplicada | Propósito en la Investigación |\n")
        f.write("| :--- | :--- | :--- | :--- | :--- | :--- |\n")
        f.write("| `EmployeeNumber` | Entero (1..2068) | `original_employee_number` / `employee_number` | Entero / `EMP-IBM-xxxx` | Preservado como clave foránea; prefijado con código corporativo. | Identificación unívoca del colaborador y trazabilidad. |\n")
        f.write("| `Department` | Categórica (3 áreas) | `original_department` / `current_department` | String / Catálogo JML | Mapeo determinista al catálogo de 5 áreas corporativas. | Selección de políticas de aprovisionamiento de grupo. |\n")
        f.write("| `JobRole` | Categórica (9 roles) | `original_job_role` / `current_position` | String / Catálogo JML | Homologación con puestos RBAC (`DEV-SR`, `SEC-ANALYST`, etc.). | Activación de políticas de privilegios en sistemas conectados. |\n")
        f.write("| `Attrition` | Booleana (`Yes`/`No`) | `original_attrition` / `event_type` | String / Enum JML | Los 30 LEAVER corresponden directamente a registros con `Attrition == 'Yes'`. | Vinculación empírica de desvinculaciones con atrición observada. |\n")
        f.write("| `Age` | Entero (18..60) | `original_age` | Entero | Preservado sin alteración. | Caracterización demográfica de la cohorte. |\n")
        f.write("| `YearsAtCompany` | Entero (0..40) | `original_years_at_company` | Entero | Preservado sin alteración. | Modelado de antigüedad laboral. |\n")
        f.write("| `YearsInCurrentRole` | Entero (0..18) | `original_years_in_current_role` | Entero | Preservado sin alteración. | Contexto de permanencia en el puesto previo a transición. |\n")
        f.write("| `MonthlyIncome` | Entero (USD) | `original_monthly_income` | Entero | Preservado sin alteración. | Control de correlación salarial. |\n")
        f.write("| `TotalWorkingYears` | Entero | `original_total_working_years` | Entero | Preservado sin alteración. | Nivel de experiencia acumulada. |\n")
        f.write("| `JobSatisfaction` | Likert (1..4) | `original_job_satisfaction` | Entero | Preservado sin alteración. | Indicador de clima laboral reportado en benchmark. |\n")
        f.write("| *(No existe en IBM)* | — | `first_name`, `last_name` | String | Asignación determinista a partir de lista fija y `EmployeeNumber`. | Construcción de identidades legibles sin violar privacidad. |\n")
        f.write("| *(No existe en IBM)* | — | `email` | String RFC 5322 | Síntesis RFC 5322: `{nombre}.{apellido}_{id}@corp.local`. | Identificador de cuenta en Entra ID, AD y Google Workspace. |\n")
        f.write("| *(No existe en IBM)* | — | `target_department`, `target_position` | Catálogo JML | Regla de transición de puesto para MOVER (p. ej. TI -> CIBER). | Evaluación del cálculo diferencial de privilegios PoLP. |\n")
    print(f"[OK] Tabla de correspondencia exportada: {MAPPING_MD}")

if __name__ == "__main__":
    process_dataset()

