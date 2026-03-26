# ocr_engine.py — Motor OCR basado en Tesseract portable
# MiniApp Folga — Gestión de Candidatos
# Comentarios en español

import re
import numpy as np
from pathlib import Path

import cv2
import pytesseract
from PIL import Image


# ─── Configuración de Tesseract portable ───────────────────────────────────

def set_tesseract_path() -> bool:
    """
    Apunta pytesseract al tesseract.exe de la carpeta local /tesseract/.
    Devuelve True si se encontró, False si no.
    """
    local_path = Path(__file__).parent / "tesseract" / "tesseract.exe"
    if local_path.exists():
        pytesseract.pytesseract.tesseract_cmd = str(local_path)
        return True
    # Fallback: intentar en PATH del sistema
    return False


# ─── Preprocesamiento de imagen ────────────────────────────────────────────

def preprocess_image(image_path: str) -> np.ndarray:
    """
    Preprocesa una imagen para mejorar la calidad del OCR:
    - Convierte a escala de grises
    - Aplica binarización Otsu
    - Escala si es demasiado pequeña
    Devuelve array numpy listo para pytesseract.
    """
    img = cv2.imread(str(image_path))
    if img is None:
        # Intentar con PIL si cv2 falla
        pil_img = Image.open(str(image_path)).convert("RGB")
        img = np.array(pil_img)
        img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)

    # Escala de grises
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Binarización adaptativa para documentos con iluminación irregular
    binary = cv2.adaptiveThreshold(
        gray, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31, 11
    )

    # Escalar si la imagen es muy pequeña (mínimo 1200px de ancho)
    h, w = binary.shape
    if w < 1200:
        scale = 1200 / w
        binary = cv2.resize(
            binary, None,
            fx=scale, fy=scale,
            interpolation=cv2.INTER_CUBIC
        )

    return binary


def preprocess_from_array(img_array: np.ndarray) -> np.ndarray:
    """
    Preprocesa un array numpy de imagen (usado al extraer páginas de PDF).
    """
    if len(img_array.shape) == 3:
        gray = cv2.cvtColor(img_array, cv2.COLOR_BGR2GRAY)
    else:
        gray = img_array

    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    h, w = binary.shape
    if w < 1200:
        scale = 1200 / w
        binary = cv2.resize(binary, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)

    return binary


# ─── OCR sobre imágenes ────────────────────────────────────────────────────

def extract_text_from_image(image_path: str, lang: str = "pol+eng+rus+ukr") -> str:
    """
    Extrae texto de una imagen usando Tesseract.
    Soporta polaco, inglés, ruso y ucraniano por defecto.
    """
    set_tesseract_path()
    processed = preprocess_image(image_path)

    # Configuración para documentos: PSM 3 = auto layout
    config = "--psm 3 --oem 3"
    text = pytesseract.image_to_string(processed, lang=lang, config=config)
    return _clean_ocr_text(text)


# ─── OCR sobre PDFs ────────────────────────────────────────────────────────

def extract_text_from_pdf(pdf_path: str, lang: str = "pol+eng+rus+ukr") -> str:
    """
    Extrae texto de un PDF.
    - Si el PDF tiene texto incrustado, lo usa directamente (más rápido).
    - Si la página está escaneada (sin texto), aplica OCR página a página.
    """
    set_tesseract_path()

    try:
        import fitz  # PyMuPDF
    except ImportError:
        return "[ERROR] PyMuPDF no instalado. Instala con: pip install PyMuPDF"

    doc = fitz.open(str(pdf_path))
    full_text = ""

    for page_num, page in enumerate(doc):
        # Intentar extraer texto nativo del PDF
        native_text = page.get_text().strip()

        if len(native_text) > 50:
            # El PDF tiene texto incrustado — usarlo directamente
            full_text += native_text + "\n"
        else:
            # Página escaneada — renderizar y aplicar OCR
            pix = page.get_pixmap(dpi=300)
            img_array = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w, pix.n)

            # Convertir a BGR si tiene canal alfa
            if pix.n == 4:
                img_array = cv2.cvtColor(img_array, cv2.COLOR_BGRA2BGR)
            elif pix.n == 1:
                img_array = cv2.cvtColor(img_array, cv2.COLOR_GRAY2BGR)

            processed = preprocess_from_array(img_array)
            config = "--psm 3 --oem 3"
            text = pytesseract.image_to_string(processed, lang=lang, config=config)
            full_text += text + "\n"

    doc.close()
    return _clean_ocr_text(full_text)


# ─── Punto de entrada unificado ────────────────────────────────────────────

def extract_text(file_path: str, lang: str = "pol+eng+rus+ukr") -> str:
    """
    Función principal: detecta tipo de archivo y aplica el OCR correcto.
    Acepta: PDF, JPG, JPEG, PNG, BMP, TIFF.
    """
    path = Path(file_path)
    ext = path.suffix.lower()

    if ext == ".pdf":
        return extract_text_from_pdf(str(path), lang)
    elif ext in [".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".tif", ".webp"]:
        return extract_text_from_image(str(path), lang)
    else:
        return f"[ERROR] Formato no soportado: {ext}"


def check_tesseract_available() -> tuple[bool, str]:
    """
    Verifica si Tesseract está disponible y devuelve (ok, mensaje).
    """
    found = set_tesseract_path()
    if not found:
        local_path = Path(__file__).parent / "tesseract" / "tesseract.exe"
        return False, f"Tesseract no encontrado en {local_path}"
    try:
        version = pytesseract.get_tesseract_version()
        return True, f"Tesseract {version} disponible"
    except Exception as e:
        return False, str(e)


# ─── Limpieza interna ──────────────────────────────────────────────────────

def _clean_ocr_text(text: str) -> str:
    """Limpia el texto OCR: elimina líneas vacías excesivas y espacios dobles."""
    text = re.sub(r" +", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
