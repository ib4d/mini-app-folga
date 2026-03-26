# hrappka_formatter.py — Generador de fichas HRappka
# MiniApp Folga — Gestión de Candidatos
# Comentarios en español

from datetime import datetime


# ─── Todos los campos del esquema HRappka ─────────────────────────────────

HRAPPKA_FIELDS = [
    # Datos personales
    "Imię",
    "Drugie_imię",
    "Nazwisko",
    "Płeć",
    "Data_urodzenia",
    "Miejsce_urodzenia",
    "Obywatelstwo",
    "PESEL",
    "NIP",
    # Pasaporte
    "Seria_paszportu",
    "Numer_paszportu",
    "Data_wydania_paszportu",
    "Data_ważności_paszportu",
    # Visa
    "Typ_wizy",
    "Numer_wizy",
    "Data_ważności_wizy",
    "Wiza_wjazdy",
    "Wiza_od",
    # Karta Pobytu
    "Numer_KP",
    "Typ_KP",
    "Data_ważności_KP",
    # Contacto
    "Telefon",
    "Email",
    # Idiomas
    "Znajomość_polskiego",
    "Znajomość_angielskiego",
    "Inne_języki",
    # Trabajo
    "Stanowisko",
    "Stawka_godzinowa",
    "Data_rozpoczęcia",
    "Kwatera",
    "Kwatera_adres",
    # Estado
    "Stan_rekrutacji",
    "Dokumenty_otrzymane",
    "Dokumenty_brakujące",
    # Metadatos
    "Uwagi",
    "Data_dodania",
    "Data_aktualizacji",
]

# Todos los tipos de documentos que podemos recibir
ALL_DOC_TYPES = ["PASAPORTE", "VISA", "KARTA_POBYTU"]

# Etiquetas de estado de reclutación disponibles
RECRUITMENT_STATES = [
    "W trakcie rekrutacji",
    "Zatrudniony",
    "Odrzucony",
    "Rezerwa",
    "Kontakt wstępny",
    "Dokumenty w trakcie",
    "Gotowy do pracy",
]


# ─── Constructor de ficha ──────────────────────────────────────────────────

def build_hrappka_ficha(
    candidate_data: dict,
    passport_data: dict | None = None,
    visa_data: dict | None = None,
    kp_data: dict | None = None,
) -> dict:
    """
    Construye la ficha completa HRappka a partir de los datos disponibles.
    
    Argumentos:
        candidate_data : datos básicos del candidato (del chat WhatsApp)
        passport_data  : datos extraídos del pasaporte (OCR)
        visa_data      : datos extraídos de la visa (OCR)
        kp_data        : datos extraídos de la Karta Pobytu (OCR)
    
    Devuelve un diccionario con todos los campos HRappka.
    """
    # Inicializar todos los campos vacíos
    ficha: dict = {field: "" for field in HRAPPKA_FIELDS}

    # ── 1. Datos básicos del chat ──────────────────────────────────────────
    nombre_completo = candidate_data.get("nombre", "")
    name_parts = nombre_completo.split() if nombre_completo else []

    ficha["Imię"] = name_parts[0] if name_parts else ""
    ficha["Drugie_imię"] = name_parts[1] if len(name_parts) > 2 else ""
    ficha["Nazwisko"] = name_parts[-1] if len(name_parts) > 1 else ""

    ficha["Telefon"] = candidate_data.get("telefono", "")
    ficha["Obywatelstwo"] = candidate_data.get("nacionalidad", "")

    # Idiomas
    idiomas = candidate_data.get("idiomas", [])
    ficha["Znajomość_polskiego"] = "Tak" if "Polaco" in idiomas else ""
    ficha["Znajomość_angielskiego"] = "Tak" if "Inglés" in idiomas else ""
    otros_idiomas = [l for l in idiomas if l not in ["Polaco", "Inglés"]]
    ficha["Inne_języki"] = ", ".join(otros_idiomas)

    # ── 2. Datos del pasaporte ─────────────────────────────────────────────
    if passport_data:
        ficha["Numer_paszportu"] = passport_data.get("numero_pasaporte", "")
        ficha["Data_ważności_paszportu"] = passport_data.get("fecha_expiracion_pasaporte", "")
        ficha["Data_urodzenia"] = passport_data.get("fecha_nacimiento", "")

        # Nombre desde MRZ (más fiable)
        if passport_data.get("nombre_mrz") and not ficha["Imię"]:
            mrz_name = passport_data["nombre_mrz"].split()
            ficha["Imię"] = mrz_name[0] if mrz_name else ""
            ficha["Drugie_imię"] = mrz_name[1] if len(mrz_name) > 1 else ""

        if passport_data.get("apellido_mrz") and not ficha["Nazwisko"]:
            ficha["Nazwisko"] = passport_data["apellido_mrz"]

        if passport_data.get("pais_emisor_mrz") and not ficha["Obywatelstwo"]:
            ficha["Obywatelstwo"] = passport_data["pais_emisor_mrz"]

        if passport_data.get("sexo"):
            ficha["Płeć"] = passport_data["sexo"]

    # ── 3. Datos de la visa ────────────────────────────────────────────────
    if visa_data:
        ficha["Typ_wizy"] = visa_data.get("tipo_visa", "")
        ficha["Numer_wizy"] = visa_data.get("numero_visa", "")
        ficha["Data_ważności_wizy"] = visa_data.get("valida_hasta", "")
        ficha["Wiza_wjazdy"] = visa_data.get("entradas", "")
        ficha["Wiza_od"] = visa_data.get("valida_desde", "")

    # ── 4. Datos de Karta Pobytu ──────────────────────────────────────────
    if kp_data:
        ficha["Numer_KP"] = kp_data.get("numero_kp", "")
        ficha["Typ_KP"] = kp_data.get("tipo_kp", "")
        ficha["Data_ważności_KP"] = kp_data.get("valida_hasta", "")
        if kp_data.get("pesel"):
            ficha["PESEL"] = kp_data["pesel"]

    # ── 5. Estado de documentos ───────────────────────────────────────────
    docs_recibidos = candidate_data.get("documentos_recibidos", [])
    docs_faltantes = [d for d in ALL_DOC_TYPES if d not in docs_recibidos]

    ficha["Dokumenty_otrzymane"] = ", ".join(docs_recibidos)
    ficha["Dokumenty_brakujące"] = ", ".join(docs_faltantes)
    ficha["Stan_rekrutacji"] = "W trakcie rekrutacji"

    # ── 6. Metadatos ──────────────────────────────────────────────────────
    now = datetime.now().strftime("%d.%m.%Y")
    ficha["Data_dodania"] = now
    ficha["Data_aktualizacji"] = now

    return ficha


# ─── Formateado de texto para copiar/pegar ────────────────────────────────

def format_ficha_text(ficha: dict) -> str:
    """
    Formatea la ficha como texto estructurado listo para copiar/pegar en HRappka.
    Solo incluye los campos que tienen valor.
    """
    sections = {
        "DANE OSOBOWE": [
            "Imię", "Drugie_imię", "Nazwisko", "Płeć",
            "Data_urodzenia", "Miejsce_urodzenia", "Obywatelstwo", "PESEL", "NIP",
        ],
        "PASZPORT": [
            "Numer_paszportu", "Seria_paszportu",
            "Data_wydania_paszportu", "Data_ważności_paszportu",
        ],
        "WIZA": [
            "Typ_wizy", "Numer_wizy", "Wiza_od", "Data_ważności_wizy", "Wiza_wjazdy",
        ],
        "KARTA POBYTU": [
            "Numer_KP", "Typ_KP", "Data_ważności_KP",
        ],
        "KONTAKT": ["Telefon", "Email"],
        "JĘZYKI": ["Znajomość_polskiego", "Znajomość_angielskiego", "Inne_języki"],
        "PRACA": [
            "Stanowisko", "Stawka_godzinowa", "Data_rozpoczęcia",
            "Kwatera", "Kwatera_adres",
        ],
        "STATUS": [
            "Stan_rekrutacji", "Dokumenty_otrzymane", "Dokumenty_brakujące",
        ],
        "UWAGI": ["Uwagi", "Data_dodania", "Data_aktualizacji"],
    }

    lines = ["=" * 55, "  FICHA HRappka — KANDYDAT / CANDIDATO", "=" * 55]

    for section_title, fields in sections.items():
        section_lines = []
        for field in fields:
            value = ficha.get(field, "")
            if value:
                label = field.replace("_", " ")
                section_lines.append(f"  {label:<28}: {value}")

        if section_lines:
            lines.append(f"\n▶ {section_title}")
            lines.extend(section_lines)

    lines.append("\n" + "=" * 55)
    return "\n".join(lines)


def get_missing_documents(ficha: dict) -> list[str]:
    """Devuelve lista de documentos faltantes del candidato."""
    missing_str = ficha.get("Dokumenty_brakujące", "")
    if missing_str:
        return [d.strip() for d in missing_str.split(",") if d.strip()]
    return []


def get_document_completeness(ficha: dict) -> dict:
    """
    Devuelve un resumen del estado de completitud de la ficha.
    Útil para mostrar en la UI.
    """
    critical_fields = [
        "Imię", "Nazwisko", "Telefon", "Obywatelstwo",
        "Numer_paszportu", "Data_ważności_paszportu",
    ]
    optional_fields = [
        "Numer_wizy", "Data_ważności_wizy",
        "Numer_KP", "Data_ważności_KP",
        "PESEL", "Data_urodzenia",
    ]

    critical_filled = [f for f in critical_fields if ficha.get(f)]
    optional_filled = [f for f in optional_fields if ficha.get(f)]
    critical_missing = [f for f in critical_fields if not ficha.get(f)]

    completeness_pct = int(
        (len(critical_filled) / len(critical_fields)) * 100
    ) if critical_fields else 0

    return {
        "porcentaje": completeness_pct,
        "campos_criticos_completos": critical_filled,
        "campos_criticos_faltantes": critical_missing,
        "campos_opcionales_completos": optional_filled,
    }
