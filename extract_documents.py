# extract_documents.py — Clasificación y extracción de documentos
# MiniApp Folga — Gestión de Candidatos
# Comentarios en español

import re
import shutil
from pathlib import Path

from ocr_engine import extract_text


# ─── Palabras clave para clasificación ────────────────────────────────────

PASSPORT_KW = [
    "PASSPORT", "PASAPORTE", "PASZPORT", "ПАСПОРТ", "PASSEPORT",
    "PASPORT", "PASPOORT", "REISEPASS",
]
VISA_KW = [
    "VISA", "WIZA", "ВИЗА", "SCHENGEN", "NATIONAL VISA",
    "TYPE C", "TYPE D", "VIISUM",
]
KP_KW = [
    "KARTA POBYTU", "RESIDENCE CARD", "ZEZWOLENIE NA POBYT",
    "PERMIT", "AUFENTHALTSTITEL",
]

# Patrón MRZ: líneas de 30-44 caracteres con mayúsculas y '<'
MRZ_PATTERN = re.compile(r"[A-Z<]{28,44}")


# ─── Clasificación del tipo de documento ───────────────────────────────────

def classify_document_type(text: str) -> str:
    """
    Clasifica el tipo de documento basándose en el texto OCR.
    Orden de prioridad: PASAPORTE > KARTA_POBYTU > VISA > DESCONOCIDO.
    """
    text_upper = text.upper()

    # Detectar MRZ (Machine Readable Zone) — indica pasaporte o documento viaje
    has_mrz = bool(MRZ_PATTERN.search(text_upper.replace(" ", "")))

    if any(kw in text_upper for kw in PASSPORT_KW) or has_mrz:
        return "PASAPORTE"

    if any(kw in text_upper for kw in KP_KW):
        return "KARTA_POBYTU"

    if any(kw in text_upper for kw in VISA_KW):
        return "VISA"

    return "DESCONOCIDO"


# ─── Extracción de datos MRZ ───────────────────────────────────────────────

def extract_mrz_data(text: str) -> dict:
    """
    Extrae datos de la Zona de Lectura Mecánica (MRZ) de un pasaporte.
    Formato estándar ICAO 9303:
      Línea 1: P<PAISAPELLIDOS<<NOMBRES<...
      Línea 2: NROPASAP<NACDNACIMIENTO<SEXOSEXPIRA<...
    """
    # Limpiar y buscar líneas MRZ en el texto
    clean = text.upper().replace(" ", "").replace("\n", "")
    mrz_lines = MRZ_PATTERN.findall(clean)

    # Necesitamos al menos 2 líneas para extraer datos completos
    if len(mrz_lines) < 2:
        return {}

    line1 = mrz_lines[0][:44]
    line2 = mrz_lines[1][:44] if len(mrz_lines) > 1 else ""

    data = {}

    # --- Extraer de Línea 1 ---
    # P<PAI APELLIDOS<<NOMBRE1<NOMBRE2...
    if len(line1) >= 5:
        # País emisor (posición 2-4)
        data["pais_emisor_mrz"] = line1[2:5].replace("<", "")

        # Nombre: separar apellido(s) y nombres por <<
        name_section = line1[5:] if len(line1) > 5 else ""
        if "<<" in name_section:
            parts = name_section.split("<<")
            data["apellido_mrz"] = parts[0].replace("<", " ").strip()
            data["nombre_mrz"] = parts[1].replace("<", " ").strip() if len(parts) > 1 else ""

    # --- Extraer de Línea 2 ---
    if len(line2) >= 28:
        # Número de documento (posición 0-8)
        data["numero_pasaporte"] = line2[:9].replace("<", "")

        # Nacionalidad (posición 10-12)
        data["nacionalidad_mrz"] = line2[10:13].replace("<", "")

        # Fecha de nacimiento (posición 13-18, formato AAMMDD)
        dob_raw = line2[13:19]
        data["fecha_nacimiento"] = _parse_mrz_date(dob_raw, is_birth=True)

        # Sexo (posición 20)
        sex = line2[20] if len(line2) > 20 else ""
        data["sexo"] = sex if sex in ["M", "F"] else ""

        # Fecha de expiración (posición 21-26, formato AAMMDD)
        exp_raw = line2[21:27]
        data["fecha_expiracion_pasaporte"] = _parse_mrz_date(exp_raw, is_birth=False)

    return data


def _parse_mrz_date(date_str: str, is_birth: bool = False) -> str:
    """
    Convierte fecha MRZ (AAMMDD) a DD.MM.AAAA.
    Para fechas de nacimiento, asume siglo correcto.
    """
    if len(date_str) != 6 or not date_str.isdigit():
        return date_str

    yy, mm, dd = int(date_str[:2]), date_str[2:4], date_str[4:6]

    if is_birth:
        # Si el año es mayor que el año actual (2 dígitos), es del siglo pasado
        current_year_2d = 25  # 2025
        full_year = 1900 + yy if yy > current_year_2d else 2000 + yy
    else:
        # Fecha de expiración siempre en el futuro
        full_year = 2000 + yy

    return f"{dd}.{mm}.{full_year}"


# ─── Extracción específica por tipo ───────────────────────────────────────

def extract_passport_data(text: str) -> dict:
    """
    Extrae datos de un pasaporte: número, validez, nombre, fechas.
    Combina datos MRZ (más fiable) con expresiones regulares.
    """
    data = extract_mrz_data(text)

    # Número de pasaporte si no viene de MRZ
    if not data.get("numero_pasaporte"):
        pp_match = re.search(r"\b([A-Z]{1,2}\d{6,9})\b", text)
        if pp_match:
            data["numero_pasaporte"] = pp_match.group(1)

    # Nombre desde campos etiquetados
    surname_match = re.search(r"(?:Surname|APELLIDOS?|NAZWISKO)[:\s]+([A-ZÁÉÍÓÚŻŹĆŃŚŁÓ]+)", text, re.IGNORECASE)
    if surname_match and not data.get("apellido_mrz"):
        data["apellido_mrz"] = surname_match.group(1).strip()

    given_match = re.search(r"(?:Given\s*[Nn]ames?|NOMBRES?|IMIĘ)[:\s]+([A-ZÁÉÍÓÚŻŹĆŃŚŁÓ\s]+)", text, re.IGNORECASE)
    if given_match and not data.get("nombre_mrz"):
        data["nombre_mrz"] = given_match.group(1).strip()

    # País desde texto plano
    country_match = re.search(r"(?:Nationality|Nacionalidad|Obywatelstwo)[:\s]+([A-Z\s]+)", text, re.IGNORECASE)
    if country_match and not data.get("pais_emisor_mrz"):
        data["pais_emisor_mrz"] = country_match.group(1).strip()

    return data


def extract_visa_data(text: str) -> dict:
    """
    Extrae datos de una visa: número, tipo, validez, número de entradas.
    """
    data = {}

    # Número de visa
    num_match = re.search(r"(?:No|Nr|Número|NUMER)[.:\s]+([A-Z0-9\-\/]{4,20})", text, re.IGNORECASE)
    if num_match:
        data["numero_visa"] = num_match.group(1).strip()

    # Tipo de visa (C = Schengen, D = Nacional)
    type_match = re.search(r"(?:Type|Typ|Tipo)[:\s]+([A-Z\s]{1,15})", text, re.IGNORECASE)
    if type_match:
        data["tipo_visa"] = type_match.group(1).strip()
    else:
        # Detectar por palabras clave
        text_upper = text.upper()
        if "NATIONAL" in text_upper or "TYPE D" in text_upper:
            data["tipo_visa"] = "D (Nacional)"
        elif "SCHENGEN" in text_upper or "TYPE C" in text_upper:
            data["tipo_visa"] = "C (Schengen)"

    # Válida hasta
    valid_match = re.search(
        r"(?:Valid\s*until|Ważna\s*do|До|Valida\s*hasta)[:\s]+(\d{1,2}[.\-/]\d{1,2}[.\-/]\d{2,4})",
        text, re.IGNORECASE
    )
    if valid_match:
        data["valida_hasta"] = valid_match.group(1)

    # Válida desde
    from_match = re.search(
        r"(?:From|Od|Desde|Valid\s*from)[:\s]+(\d{1,2}[.\-/]\d{1,2}[.\-/]\d{2,4})",
        text, re.IGNORECASE
    )
    if from_match:
        data["valida_desde"] = from_match.group(1)

    # Número de entradas
    entries_match = re.search(r"(?:Entries|Wjazdy|Entradas)[:\s]+(\w+)", text, re.IGNORECASE)
    if entries_match:
        data["entradas"] = entries_match.group(1)

    # País
    country_match = re.search(r"(?:Issued\s*by|Kraj|País)[:\s]+([A-Z]{2,30})", text, re.IGNORECASE)
    if country_match:
        data["pais_emision"] = country_match.group(1)

    return data


def extract_kp_data(text: str) -> dict:
    """
    Extrae datos de una Karta Pobytu (permiso de residencia polaco).
    """
    data = {}

    # Número de KP (formato típico: AAA123456 o similares)
    kp_num_match = re.search(r"\b([A-Z]{2,3}\d{5,9})\b", text)
    if kp_num_match:
        data["numero_kp"] = kp_num_match.group(1)

    # Tipo de KP
    type_match = re.search(
        r"(?:Typ\s*karty|Type|Rodzaj|Categoria)[:\s]+([A-ZÁÉÍÓÚ\s\-]{1,40})",
        text, re.IGNORECASE
    )
    if type_match:
        data["tipo_kp"] = type_match.group(1).strip()

    # Válida hasta
    valid_match = re.search(
        r"(?:Ważna\s*do|Valid\s*until|Fecha\s*caducidad|Do)[:\s]+(\d{1,2}[.\-/]\d{1,2}[.\-/]\d{2,4})",
        text, re.IGNORECASE
    )
    if valid_match:
        data["valida_hasta"] = valid_match.group(1)

    # PESEL si aparece
    pesel_match = re.search(r"\b(\d{11})\b", text)
    if pesel_match:
        data["pesel"] = pesel_match.group(1)

    return data


# ─── Pipeline completo de procesamiento ───────────────────────────────────

def process_document(file_path: str, candidate_name: str = "candidato") -> dict:
    """
    Pipeline completo para un documento:
    1. OCR → texto
    2. Clasificación del tipo
    3. Extracción de datos específicos
    4. Copia al directorio de salida clasificado

    Devuelve dict con todos los resultados.
    """
    path = Path(file_path)

    # 1. Extraer texto vía OCR
    text = extract_text(str(path))

    # 2. Clasificar
    doc_type = classify_document_type(text)

    # 3. Extraer datos específicos
    specific_data: dict = {}
    if doc_type == "PASAPORTE":
        specific_data = extract_passport_data(text)
    elif doc_type == "VISA":
        specific_data = extract_visa_data(text)
    elif doc_type == "KARTA_POBYTU":
        specific_data = extract_kp_data(text)

    # 4. Copiar archivo al directorio clasificado
    safe_name = re.sub(r"[^\w]", "_", candidate_name)
    output_dir = Path("output") / "documentos_clasificados" / f"{doc_type}_{safe_name}"
    output_dir.mkdir(parents=True, exist_ok=True)
    dest = output_dir / path.name
    shutil.copy2(str(path), str(dest))

    return {
        "tipo": doc_type,
        "archivo": path.name,
        "ruta_origen": str(path),
        "destino": str(dest),
        "texto_ocr": text,
        "datos_extraidos": specific_data,
    }
