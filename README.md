# 🏢 MiniApp Folga — Guía de instalación y uso

## ¿Qué hace esta app?

Sistema local y offline para gestión de candidatos de reclutación:
- Analiza chats exportados de WhatsApp
- Procesa documentos con OCR (pasaporte, visa, karta pobytu)
- Genera fichas HRappka completas
- Mantiene una base de datos Excel
- Genera mensajes WhatsApp personalizados

---

## 📁 Estructura del proyecto

```
MiniApp-Folga/
│
├── app.py                        ← Interfaz Streamlit (punto de entrada)
├── extract_whatsapp.py           ← Análisis de chats WhatsApp
├── extract_documents.py          ← Clasificación y OCR de documentos
├── ocr_engine.py                 ← Motor Tesseract portable
├── hrappka_formatter.py          ← Generador de fichas HRappka
├── excel_writer.py               ← Base de datos Excel
├── utils.py                      ← Funciones auxiliares
│
├── requirements.txt
├── install.bat                   ← Instalador (ejecutar 1 sola vez)
├── run.bat                       ← Iniciar la app
│
├── Base_Candidatos_Folga.xlsx    ← Se crea automáticamente
│
├── /python/                      ← Python 3.10 portable (tú lo colocas aquí)
├── /tesseract/                   ← tesseract.exe (tú lo colocas aquí)
│     ├── tesseract.exe
│     └── tessdata/
│           ├── pol.traineddata
│           ├── eng.traineddata
│           ├── rus.traineddata
│           └── ukr.traineddata
│
├── /uploads/                     ← Se crea automáticamente
│     ├── whatsapp/
│     └── documents/
│
└── /output/                      ← Se crea automáticamente
      ├── fichas/
      └── documentos_clasificados/
```

---

## 🚀 Instalación paso a paso

### Paso 1 — Python 3.10 Portable

1. Ve a: https://www.python.org/downloads/windows/
2. Busca **Python 3.10.x** → descarga **"Windows embeddable package (64-bit)"**
   - Ejemplo: `python-3.10.11-embed-amd64.zip`
3. Descomprime el ZIP dentro de la carpeta `python\` del proyecto

### Paso 2 — Tesseract OCR Portable

1. Descarga desde: https://github.com/UB-Mannheim/tesseract/wiki
   - O directamente el instalador: `tesseract-ocr-w64-setup-5.x.x.exe`
2. Durante la instalación, **selecciona los idiomas**:
   - ✅ Polish (pol)
   - ✅ English (eng)
   - ✅ Russian (rus)
   - ✅ Ukrainian (ukr)
3. Copia `tesseract.exe` y la carpeta `tessdata\` a la carpeta `tesseract\` del proyecto

   > **Alternativa sin instalación:** Hay builds portables en:
   > https://github.com/tesseract-ocr/tesseract/releases

### Paso 3 — Instalar dependencias Python

1. Doble-click en **`install.bat`**
2. Espera a que se instalen todos los paquetes (~5-10 minutos)
3. Verifica que todos los [OK] aparezcan al final

### Paso 4 — Ejecutar la app

1. Doble-click en **`run.bat`**
2. Se abrirá automáticamente en tu navegador: `http://localhost:8501`
3. Para cerrar: pulsa `Ctrl+C` en la ventana de comandos

---

## 📖 Uso de la aplicación

### Tab 1: WhatsApp Chat
1. Exporta el chat desde WhatsApp: **Ajustes → Chats → Exportar chat → Sin medios**
2. Sube el archivo `.txt`
3. Pulsa **"Procesar Chat"**
4. Revisa y corrige los datos detectados

### Tab 2: Documentos
1. Sube los documentos del candidato (JPG/PNG/PDF)
2. Pulsa **"Procesar Documentos"**
3. El sistema clasificará y extraerá datos automáticamente
4. Revisa los datos extraídos y corrígelos si es necesario

### Tab 3: Ficha HRappka
1. Pulsa **"Generar Ficha"** para combinar todos los datos
2. Edita los campos manualmente si es necesario
3. Pulsa **"Guardar en Excel Maestro"** para guardar
4. Usa el texto en la pestaña "Texto final" para copiar/pegar en HRappka

### Tab 4: Mensajes WhatsApp
1. Selecciona una plantilla predefinida
2. Añade variables adicionales (oferta, ciudad, fecha)
3. Pulsa **"Generar mensaje"**
4. Copia el mensaje y ábrelo en WhatsApp Web

### Tab 5: Base de Datos
1. Pulsa **"Cargar candidatos"** para ver todos los registros
2. Usa el buscador para filtrar
3. Descarga el Excel maestro cuando necesites

---

## 🔧 Plantillas WhatsApp disponibles

| Plantilla | Descripción |
|-----------|-------------|
| Bienvenida | Primer contacto con el candidato |
| Documentos_faltantes | Solicitar documentos que faltan |
| Oferta_trabajo | Presentar una oferta concreta |
| Educacion | Preguntar sobre formación |
| Encuesta_candidato | Recopilar información básica |
| Proyecto_especifico | Oferta para un proyecto concreto |
| Soldadores | Solicitar certificados de soldadura |
| Explicacion_400PLN | Explicar el depósito de garantía |

---

## ⚠️ Resolución de problemas

**❌ "Tesseract no encontrado"**
→ Asegúrate de que `tesseract\tesseract.exe` existe y que `tessdata\` contiene los archivos `.traineddata`

**❌ "ModuleNotFoundError"**
→ Vuelve a ejecutar `install.bat`

**❌ "No se puede abrir el Excel"**
→ Cierra el archivo Excel si está abierto en otro programa

**❌ El OCR extrae texto incorrecto**
→ Asegúrate de que los archivos de idioma (`pol.traineddata`, `ukr.traineddata`) están en `tesseract\tessdata\`

**❌ La app no se abre en el navegador**
→ Abre manualmente: http://localhost:8501

---

## 📦 Dependencias (sin internet, sin admin)

Todas las librerías se instalan en el Python portable local:
- `streamlit` — Interfaz web
- `pytesseract` — Wrapper Python de Tesseract
- `Pillow` + `opencv-python-headless` — Preprocesamiento de imágenes
- `pandas` + `openpyxl` — Gestión de Excel
- `PyMuPDF` — Lectura de PDFs

---

*MiniApp Folga v1.0 — 100% local y offline — Sin permisos de administrador*
