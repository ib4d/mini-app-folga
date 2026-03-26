# excel_writer.py — Gestión del Excel maestro y plantillas WhatsApp
# MiniApp Folga — Gestión de Candidatos
# Comentarios en español

import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from datetime import datetime
from pathlib import Path


# ─── Configuración ────────────────────────────────────────────────────────

EXCEL_PATH = Path("Base_Candidatos_Folga.xlsx")
SHEET_CANDIDATOS = "Candidatos"
SHEET_HISTORIA = "Historia"
SHEET_PLANTILLAS = "WA_Szablony"

# Columnas de la hoja Candidatos (en orden)
CANDIDATOS_COLUMNS = [
    "ID",
    "Imię", "Drugie_imię", "Nazwisko",
    "Telefon", "Email",
    "Płeć", "Data_urodzenia", "Obywatelstwo",
    "PESEL", "NIP",
    "Numer_paszportu", "Seria_paszportu",
    "Data_wydania_paszportu", "Data_ważności_paszportu",
    "Typ_wizy", "Numer_wizy",
    "Wiza_od", "Data_ważności_wizy", "Wiza_wjazdy",
    "Numer_KP", "Typ_KP", "Data_ważności_KP",
    "Znajomość_polskiego", "Znajomość_angielskiego", "Inne_języki",
    "Stanowisko", "Stawka_godzinowa",
    "Data_rozpoczęcia", "Kwatera", "Kwatera_adres",
    "Stan_rekrutacji",
    "Dokumenty_otrzymane", "Dokumenty_brakujące",
    "Uwagi",
    "Data_dodania", "Data_aktualizacji",
]

# Plantillas WhatsApp predeterminadas
DEFAULT_TEMPLATES = [
    (
        "Bienvenida",
        "Hola {{Imię}}! Te escribimos desde Folga Agencja Pracy. "
        "Hemos recibido tu contacto y nos gustaría hablar contigo sobre oportunidades de trabajo en Polonia. "
        "¿Estás disponible?"
    ),
    (
        "Documentos_faltantes",
        "Hola {{Imię}}! Para continuar con tu proceso de reclutación, "
        "necesitamos los siguientes documentos: {{Dokumenty_brakujące}}. "
        "¿Puedes enviárnoslos lo antes posible?"
    ),
    (
        "Oferta_trabajo",
        "Hola {{Imię}}! Tenemos una oferta que puede interesarte: {{Oferta}}. "
        "El inicio sería el {{Fecha_inicio}} en {{Ciudad}}. "
        "¿Te gustaría saber más detalles?"
    ),
    (
        "Educacion",
        "Hola {{Imię}}! Para poder encontrarte la mejor oferta, "
        "necesitamos saber cuál es tu nivel de estudios y tu formación. "
        "¿Puedes contarnos brevemente?"
    ),
    (
        "Encuesta_candidato",
        "Hola {{Imię}}! Para completar tu ficha, necesitamos que respondas "
        "estas preguntas:\n"
        "1. ¿Tienes experiencia laboral previa en Polonia?\n"
        "2. ¿Qué tipo de trabajo has realizado anteriormente?\n"
        "3. ¿Cuándo puedes empezar a trabajar?\n"
        "4. ¿Necesitas alojamiento?\n"
        "Gracias por tu tiempo."
    ),
    (
        "Proyecto_especifico",
        "Hola {{Imię}}! Tenemos un proyecto específico en {{Ciudad}} "
        "que podría encajar perfectamente contigo. "
        "El inicio sería el {{Fecha_inicio}} y las condiciones son muy buenas. "
        "¿Estás disponible e interesado/a?"
    ),
    (
        "Soldadores",
        "Hola {{Imię}}! Estamos buscando soldadores con experiencia. "
        "¿Tienes certificado de soldadura? Si es así, ¿qué métodos dominas? "
        "(MIG, MAG, TIG, electrodo, etc.). "
        "Tenemos proyectos muy bien remunerados disponibles ahora mismo."
    ),
    (
        "Explicacion_400PLN",
        "Hola {{Imię}}! Quería explicarte el tema de los 400 PLN. "
        "Este importe es un depósito de garantía que se retiene al inicio del contrato "
        "y que se te devuelve íntegramente al finalizar correctamente el periodo acordado. "
        "No es ningún cobro definitivo — es una garantía estándar de la agencia. "
        "¿Tienes alguna duda al respecto?"
    ),
]


# ─── Inicialización del Excel ─────────────────────────────────────────────

def ensure_excel_exists() -> None:
    """
    Crea el archivo Excel maestro con todas las hojas si no existe.
    Si ya existe, no lo modifica.
    """
    if EXCEL_PATH.exists():
        return

    wb = openpyxl.Workbook()

    # ── Hoja Candidatos ──────────────────────────────────────────────────
    ws = wb.active
    ws.title = SHEET_CANDIDATOS

    # Cabecera con estilo
    header_fill = PatternFill("solid", fgColor="1F4E79")
    header_font = Font(color="FFFFFF", bold=True)
    for col_idx, col_name in enumerate(CANDIDATOS_COLUMNS, start=1):
        cell = ws.cell(row=1, column=col_idx, value=col_name)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")
        ws.column_dimensions[cell.column_letter].width = max(len(col_name) + 4, 15)

    ws.freeze_panes = "B2"  # Congelar primera fila y columna ID

    # ── Hoja Historia ────────────────────────────────────────────────────
    ws_hist = wb.create_sheet(SHEET_HISTORIA)
    hist_cols = ["ID_Candidato", "Telefon", "Nombre", "Acción", "Fecha", "Notas"]
    for col_idx, col_name in enumerate(hist_cols, start=1):
        cell = ws_hist.cell(row=1, column=col_idx, value=col_name)
        cell.font = Font(bold=True)
        ws_hist.column_dimensions[cell.column_letter].width = 20

    # ── Hoja Plantillas WhatsApp ─────────────────────────────────────────
    ws_wa = wb.create_sheet(SHEET_PLANTILLAS)
    wa_cols = ["Nombre_plantilla", "Mensaje"]
    for col_idx, col_name in enumerate(wa_cols, start=1):
        cell = ws_wa.cell(row=1, column=col_idx, value=col_name)
        cell.font = Font(bold=True)

    ws_wa.column_dimensions["A"].width = 30
    ws_wa.column_dimensions["B"].width = 80

    for template_name, template_msg in DEFAULT_TEMPLATES:
        row = [template_name, template_msg]
        ws_wa.append(row)
        # Ajustar altura de fila para mensajes largos
        ws_wa.row_dimensions[ws_wa.max_row].height = 60

    wb.save(EXCEL_PATH)


# ─── Operaciones CRUD en candidatos ───────────────────────────────────────

def get_next_id() -> int:
    """Obtiene el siguiente ID disponible para un nuevo candidato."""
    ensure_excel_exists()
    df = pd.read_excel(EXCEL_PATH, sheet_name=SHEET_CANDIDATOS, dtype=str)
    if df.empty or "ID" not in df.columns:
        return 1
    ids = pd.to_numeric(df["ID"], errors="coerce").dropna()
    return int(ids.max()) + 1 if not ids.empty else 1


def find_candidate_by_phone(phone: str) -> int | None:
    """
    Busca un candidato por número de teléfono.
    Devuelve su ID si existe, None si no.
    """
    ensure_excel_exists()
    df = pd.read_excel(EXCEL_PATH, sheet_name=SHEET_CANDIDATOS, dtype=str)
    if df.empty or "Telefon" not in df.columns:
        return None

    clean_phone = str(phone).replace(" ", "").replace("-", "")
    matches = df[df["Telefon"].str.replace(r"[\s\-]", "", regex=True) == clean_phone]

    if not matches.empty:
        return int(matches.iloc[0]["ID"])
    return None


def upsert_candidate(ficha: dict) -> int:
    """
    Inserta un candidato nuevo o actualiza uno existente (por teléfono).
    Añade también entrada en la hoja Historia.
    Devuelve el ID del candidato.
    """
    ensure_excel_exists()

    phone = ficha.get("Telefon", "")
    existing_id = find_candidate_by_phone(phone) if phone else None
    action = "Actualizado" if existing_id else "Insertado"
    candidate_id = existing_id or get_next_id()

    wb = openpyxl.load_workbook(EXCEL_PATH)
    ws = wb[SHEET_CANDIDATOS]

    # Obtener cabeceras de la fila 1
    headers = [ws.cell(row=1, column=c).value for c in range(1, ws.max_column + 1)]

    if existing_id:
        # Actualizar fila existente
        for row in ws.iter_rows(min_row=2):
            if str(row[0].value) == str(existing_id):
                for col_idx, header in enumerate(headers):
                    if header and header in ficha and ficha[header]:
                        row[col_idx].value = ficha[header]
                # Actualizar fecha de actualización
                _set_cell(row, headers, "Data_aktualizacji", datetime.now().strftime("%d.%m.%Y"))
                break
    else:
        # Insertar nueva fila
        new_row = []
        for header in headers:
            if header == "ID":
                new_row.append(candidate_id)
            else:
                new_row.append(ficha.get(header, "") if header else "")
        ws.append(new_row)

    # Añadir a Historia
    ws_hist = wb[SHEET_HISTORIA]
    nombre = f"{ficha.get('Imię', '')} {ficha.get('Nazwisko', '')}".strip()
    ws_hist.append([
        candidate_id,
        phone,
        nombre,
        action,
        datetime.now().strftime("%d.%m.%Y %H:%M"),
        "",
    ])

    wb.save(EXCEL_PATH)
    return candidate_id


def _set_cell(row, headers: list, field: str, value) -> None:
    """Auxiliar: pone un valor en la celda correcta de una fila por nombre de campo."""
    if field in headers:
        idx = headers.index(field)
        if idx < len(row):
            row[idx].value = value


# ─── Exportar ficha individual ────────────────────────────────────────────

def export_candidate_xls(ficha: dict, output_path: str | None = None) -> str:
    """
    Exporta una ficha de candidato individual a un archivo XLS.
    Devuelve la ruta del archivo generado.
    """
    if output_path is None:
        safe_name = re.sub(r"[^\w]", "_", f"{ficha.get('Imię', 'candidato')}_{ficha.get('Nazwisko', '')}")
        ts = datetime.now().strftime("%Y%m%d_%H%M")
        output_path = Path("output") / "fichas" / f"Ficha_{safe_name}_{ts}.xlsx"

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Crear Excel con formato
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Ficha Candidato"

    title_font = Font(bold=True, size=14, color="1F4E79")
    label_font = Font(bold=True)
    ws.column_dimensions["A"].width = 30
    ws.column_dimensions["B"].width = 45

    ws["A1"] = "FICHA HRappka — CANDIDATO"
    ws["A1"].font = title_font
    ws.merge_cells("A1:B1")

    row_idx = 3
    for field, value in ficha.items():
        if value:
            label_cell = ws.cell(row=row_idx, column=1, value=field.replace("_", " "))
            label_cell.font = label_font
            ws.cell(row=row_idx, column=2, value=str(value))
            row_idx += 1

    wb.save(str(output_path))
    return str(output_path)


# ─── Plantillas WhatsApp ──────────────────────────────────────────────────

def get_wa_templates() -> dict[str, str]:
    """
    Lee las plantillas de WhatsApp desde el Excel maestro.
    Devuelve dict {nombre: mensaje}.
    """
    ensure_excel_exists()
    try:
        df = pd.read_excel(EXCEL_PATH, sheet_name=SHEET_PLANTILLAS, dtype=str)
        return dict(zip(df["Nombre_plantilla"].fillna(""), df["Mensaje"].fillna("")))
    except Exception:
        return {}


def apply_template(template_text: str, ficha: dict, extra_vars: dict | None = None) -> str:
    """
    Reemplaza las variables {{Campo}} en una plantilla con los datos de la ficha.
    También acepta variables adicionales (extra_vars).
    """
    result = template_text
    variables = {**ficha, **(extra_vars or {})}

    for key, value in variables.items():
        placeholder = "{{" + key + "}}"
        result = result.replace(placeholder, str(value) if value else "")

    return result


def get_all_candidates_df() -> pd.DataFrame:
    """Devuelve todos los candidatos como DataFrame (para mostrar en tabla)."""
    ensure_excel_exists()
    return pd.read_excel(EXCEL_PATH, sheet_name=SHEET_CANDIDATOS, dtype=str)


import re  # necesario para export_candidate_xls — importado al final para evitar conflicto circular
