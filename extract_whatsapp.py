# extract_whatsapp.py — Análisis de chats exportados de WhatsApp
# MiniApp Folga — Gestión de Candidatos
# Comentarios en español

import re
from pathlib import Path


# ─── Mapas de detección ────────────────────────────────────────────────────

NATIONALITY_MAP = {
    "ukraiński": "Ukraina", "ukraina": "Ukraina", "ukrainian": "Ukraina",
    "ukraińska": "Ukraina", "ukrainiec": "Ukraina", "украина": "Ukraina",
    "białoruski": "Białoruś", "belarusian": "Białoruś", "białoruś": "Białoruś",
    "mołdawski": "Mołdawia", "moldovan": "Mołdawia", "mołdawia": "Mołdawia",
    "rosyjski": "Rosja", "russian": "Rosja", "rosja": "Rosja",
    "gruzyjski": "Gruzja", "georgian": "Gruzja", "gruzja": "Gruzja",
    "uzbekski": "Uzbekistan", "uzbek": "Uzbekistan", "uzbekistan": "Uzbekistan",
    "kazachski": "Kazachstan", "kazakh": "Kazachstan", "kazachstan": "Kazachstan",
    "azerbejdżański": "Azerbejdżan", "azerbaijani": "Azerbejdżan",
    "armeński": "Armenia", "armenian": "Armenia",
    "kirgiski": "Kirgizstan", "kyrgyz": "Kirgizstan",
    "tadżycki": "Tadżykistan", "tajik": "Tadżykistan",
}

DOCUMENT_MAP = {
    "paszport": "PASAPORTE", "passport": "PASAPORTE", "pasaporte": "PASAPORTE",
    "wiza": "VISA", "visa": "VISA", "schengen": "VISA",
    "karta pobytu": "KARTA_POBYTU", "kp": "KARTA_POBYTU", "zezwolenie na pobyt": "KARTA_POBYTU",
    "pesel": "PESEL",
    "dowód osobisty": "DNI", "dowód": "DNI",
    "prawa jazdy": "CARNET_CONDUCIR", "prawo jazdy": "CARNET_CONDUCIR",
}

LANGUAGE_MAP = {
    "polski": "Polaco", "polish": "Polaco", "po polsku": "Polaco",
    "ukraiński": "Ucraniano", "ukrainian": "Ucraniano", "ukraiński": "Ucraniano",
    "angielski": "Inglés", "english": "Inglés", "po angielsku": "Inglés",
    "rosyjski": "Ruso", "russian": "Ruso", "po rosyjsku": "Ruso",
    "niemiecki": "Alemán", "german": "Alemán", "deutsch": "Alemán",
}

# Palabras que indican que el emisor es el reclutador, no el candidato
RECRUITER_ALIASES = [
    "folga", "rekruter", "recruiter", "ty", "you", "ja", "me", "admin",
    "agencja", "biuro", "firma",
]


# ─── Parser de mensajes ────────────────────────────────────────────────────

def parse_whatsapp_export(file_path: str) -> list[dict]:
    """
    Parsea un archivo .txt exportado desde WhatsApp.
    Soporta formatos de fecha DD/MM/YYYY y DD.MM.YYYY.
    Devuelve lista de dicts: {date, time, sender, message}.
    """
    path = Path(file_path)

    with open(path, encoding="utf-8", errors="replace") as f:
        content = f.read()

    # Patrón para línea de inicio de mensaje WhatsApp
    # Soporta: 21/03/2024, 13:45 - Nombre: Mensaje
    #          21.03.2024, 13:45 - Nombre: Mensaje
    #          [21/03/2024, 13:45] Nombre: Mensaje
    pattern = re.compile(
        r"[\[\(]?"
        r"(\d{1,2}[/.\-]\d{1,2}[/.\-]\d{2,4})"  # fecha
        r"[,\s]+"
        r"(\d{1,2}:\d{2}(?::\d{2})?(?:\s*[ap]m)?)"  # hora
        r"[\]\):\s\-–]+"
        r"([^:]+?):\s"  # nombre del remitente
        r"(.*)",  # mensaje
        re.IGNORECASE
    )

    messages = []
    lines = content.split("\n")
    current_msg = None

    for line in lines:
        match = pattern.match(line.strip())
        if match:
            if current_msg:
                messages.append(current_msg)
            date, time_, sender, message = match.groups()
            current_msg = {
                "date": date.strip(),
                "time": time_.strip(),
                "sender": sender.strip(),
                "message": message.strip(),
            }
        else:
            # Línea de continuación del mensaje anterior
            if current_msg and line.strip():
                current_msg["message"] += " " + line.strip()

    if current_msg:
        messages.append(current_msg)

    return messages


def _get_candidate_sender(messages: list[dict]) -> str | None:
    """
    Identifica al remitente candidato (el que no es el reclutador).
    """
    senders = list(set(m["sender"] for m in messages))
    for sender in senders:
        if not any(alias in sender.lower() for alias in RECRUITER_ALIASES):
            return sender
    # Si no se puede determinar, tomar el segundo remitente
    if len(senders) >= 2:
        return senders[1]
    return senders[0] if senders else None


def _get_all_text(messages: list[dict], candidate_only: bool = False) -> str:
    """Concatena todos los mensajes en un string para búsqueda."""
    if candidate_only:
        candidate = _get_candidate_sender(messages)
        msgs = [m["message"] for m in messages if m["sender"] == candidate]
    else:
        msgs = [m["message"] for m in messages]
    return " ".join(msgs).lower()


# ─── Funciones de extracción ───────────────────────────────────────────────

def extract_basic_data(file_path: str) -> dict:
    """
    Extrae datos básicos del candidato desde el chat:
    nombre, teléfono, total de mensajes, fechas de contacto.
    """
    messages = parse_whatsapp_export(file_path)
    if not messages:
        return {
            "nombre": "Desconocido",
            "telefono": "No detectado",
            "total_mensajes": 0,
            "primer_contacto": "N/A",
            "ultimo_contacto": "N/A",
        }

    candidate_sender = _get_candidate_sender(messages)
    all_text = _get_all_text(messages)

    # Buscar número de teléfono en el texto
    phone_match = re.search(
        r"(\+?\d{1,3}[\s\-]?\d{3}[\s\-]?\d{3}[\s\-]?\d{3,4}|\d{9})", all_text
    )
    phone = phone_match.group(1).replace(" ", "").replace("-", "") if phone_match else "No detectado"

    return {
        "nombre": candidate_sender or "Desconocido",
        "telefono": phone,
        "total_mensajes": len(messages),
        "primer_contacto": messages[0]["date"] if messages else "N/A",
        "ultimo_contacto": messages[-1]["date"] if messages else "N/A",
    }


def detect_documents_in_chat(file_path: str) -> list[str]:
    """
    Detecta tipos de documentos mencionados en el chat.
    Devuelve lista de tipos únicos (PASAPORTE, VISA, etc.).
    """
    messages = parse_whatsapp_export(file_path)
    all_text = _get_all_text(messages)

    found = set()
    for keyword, doc_type in DOCUMENT_MAP.items():
        if keyword in all_text:
            found.add(doc_type)

    return sorted(found)


def detect_languages(file_path: str) -> list[str]:
    """
    Detecta idiomas mencionados en el chat.
    """
    messages = parse_whatsapp_export(file_path)
    all_text = _get_all_text(messages)

    detected = set()
    for keyword, lang in LANGUAGE_MAP.items():
        if keyword in all_text:
            detected.add(lang)

    return sorted(detected)


def detect_disponibilidad(file_path: str) -> dict:
    """
    Detecta menciones de disponibilidad: fechas y palabras clave.
    """
    messages = parse_whatsapp_export(file_path)
    all_text = _get_all_text(messages)

    # Buscar fechas explícitas
    date_patterns = re.findall(r"\d{1,2}[./]\d{1,2}(?:[./]\d{2,4})?", all_text)

    # Palabras clave de disponibilidad
    availability_kw = [
        "dostępny", "dostępna", "mogę", "od kiedy", "wolny", "wolna",
        "start", "zacząć", "rozpocząć", "od ", "available", "libre",
        "disponible", "empezar", "können",
    ]
    found_kw = [kw for kw in availability_kw if kw in all_text]

    return {
        "fechas_mencionadas": list(set(date_patterns))[:8],
        "palabras_clave_disponibilidad": found_kw,
    }


def detect_nationality(file_path: str) -> str:
    """
    Detecta la nacionalidad del candidato mencionada en el chat.
    """
    messages = parse_whatsapp_export(file_path)
    all_text = _get_all_text(messages)

    for keyword, nationality in NATIONALITY_MAP.items():
        if keyword in all_text:
            return nationality

    return "No detectada"


def get_chat_summary(file_path: str) -> dict:
    """
    Resumen completo del análisis del chat.
    Combina todas las funciones de detección en un solo dict.
    """
    basic = extract_basic_data(file_path)
    docs = detect_documents_in_chat(file_path)
    langs = detect_languages(file_path)
    dispon = detect_disponibilidad(file_path)
    nationality = detect_nationality(file_path)

    return {
        **basic,
        "nacionalidad": nationality,
        "idiomas": langs,
        "documentos_mencionados": docs,
        "disponibilidad": dispon,
        "documentos_recibidos": [],  # se llenará al procesar documentos físicos
    }
