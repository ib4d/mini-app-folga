# utils.py — Funciones auxiliares compartidas
# MiniApp Folga — Gestión de Candidatos
# Comentarios en español

import re
import unicodedata
from datetime import datetime
from pathlib import Path


# ─── Normalización de texto ────────────────────────────────────────────────

def normalize_name(name: str) -> str:
    """Elimina tildes y normaliza un nombre a mayúsculas."""
    if not name:
        return ""
    nfkd = unicodedata.normalize("NFKD", name)
    ascii_name = "".join(c for c in nfkd if not unicodedata.combining(c))
    return ascii_name.strip().upper()


def clean_text(text: str) -> str:
    """Limpia texto OCR: elimina espacios múltiples y saltos excesivos."""
    text = re.sub(r" +", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def remove_special_chars(text: str) -> str:
    """Elimina caracteres especiales que no sean alfanuméricos ni básicos."""
    return re.sub(r"[^\w\s\.\-\/\+@]", "", text)


# ─── Fechas ────────────────────────────────────────────────────────────────

def parse_date(date_str: str) -> datetime | None:
    """Intenta parsear una fecha en varios formatos comunes."""
    if not date_str:
        return None
    formats = [
        "%d.%m.%Y", "%d/%m/%Y", "%d-%m-%Y",
        "%Y-%m-%d", "%d.%m.%y", "%d/%m/%y",
    ]
    for fmt in formats:
        try:
            return datetime.strptime(date_str.strip(), fmt)
        except ValueError:
            continue
    return None


def format_date(date_obj: datetime | None, fmt: str = "%d.%m.%Y") -> str:
    """Formatea un objeto datetime a string."""
    if date_obj:
        return date_obj.strftime(fmt)
    return ""


def is_expired(date_str: str) -> bool | None:
    """Devuelve True si el documento está caducado, None si no se puede parsear."""
    date_obj = parse_date(date_str)
    if date_obj:
        return date_obj < datetime.now()
    return None


def days_until_expiry(date_str: str) -> int | None:
    """Devuelve días restantes hasta caducidad. Negativo si ya caducó."""
    date_obj = parse_date(date_str)
    if date_obj:
        return (date_obj - datetime.now()).days
    return None


def expiry_status_label(date_str: str) -> str:
    """Devuelve etiqueta de estado de caducidad con emoji."""
    days = days_until_expiry(date_str)
    if days is None:
        return "⚪ Sin fecha"
    if days < 0:
        return f"🔴 Caducado hace {abs(days)} días"
    if days < 30:
        return f"🟠 Caduca en {days} días"
    if days < 90:
        return f"🟡 Caduca en {days} días"
    return f"🟢 Válido ({days} días)"


# ─── Teléfonos ─────────────────────────────────────────────────────────────

def extract_phone_number(text: str) -> str | None:
    """Extrae un número de teléfono del texto."""
    patterns = [
        r"\+\d{1,3}[\s\-]?\d{3}[\s\-]?\d{3}[\s\-]?\d{3,4}",
        r"\d{3}[\s\-]?\d{3}[\s\-]?\d{3}",
        r"\d{9,12}",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return re.sub(r"[\s\-]", "", match.group(0))
    return None


def clean_phone(phone: str) -> str:
    """Limpia un número de teléfono dejando solo dígitos y +."""
    return re.sub(r"[^\d\+]", "", phone)


# ─── Estructura de carpetas ────────────────────────────────────────────────

def create_directory_structure() -> None:
    """Crea toda la estructura de carpetas necesaria para la app."""
    dirs = [
        "uploads/whatsapp",
        "uploads/documents",
        "output/fichas",
        "output/documentos_clasificados",
        "tesseract",
        "static",
    ]
    for d in dirs:
        Path(d).mkdir(parents=True, exist_ok=True)


# ─── Helpers de documentos ─────────────────────────────────────────────────

def get_document_status_emoji(doc_type: str, docs_received: list) -> str:
    """Devuelve emoji de estado para un tipo de documento."""
    return "✅" if doc_type in docs_received else "❌"


def sanitize_filename(name: str) -> str:
    """Convierte un nombre en un nombre de fichero seguro."""
    name = re.sub(r"[^\w\s\-]", "", name)
    name = re.sub(r"\s+", "_", name)
    return name.strip("_")
