# app.py — Interfaz principal con Streamlit
# MiniApp Folga — Gestión de Candidatos
# Comentarios en español

import streamlit as st
from pathlib import Path
import shutil

# ─── Importar módulos propios ──────────────────────────────────────────────
from utils import create_directory_structure, expiry_status_label
from ocr_engine import check_tesseract_available
from extract_whatsapp import get_chat_summary
from extract_documents import process_document
from hrappka_formatter import (
    build_hrappka_ficha,
    format_ficha_text,
    get_missing_documents,
    get_document_completeness,
    RECRUITMENT_STATES,
)
from excel_writer import (
    ensure_excel_exists,
    upsert_candidate,
    export_candidate_xls,
    get_wa_templates,
    apply_template,
    get_all_candidates_df,
)


# ─── Configuración de página ──────────────────────────────────────────────

st.set_page_config(
    page_title="MiniApp Folga",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": "MiniApp Folga — Gestión de Candidatos v1.0"
    },
)

# CSS personalizado mínimo para mejorar la apariencia
st.markdown("""
<style>
    .main-header {font-size: 2rem; font-weight: 700; color: #1F4E79; margin-bottom: 0;}
    .sub-header {font-size: 0.9rem; color: #888; margin-bottom: 1rem;}
    .status-ok {color: #28a745; font-weight: bold;}
    .status-warn {color: #ffc107; font-weight: bold;}
    .status-err {color: #dc3545; font-weight: bold;}
    .metric-card {
        background: #f8f9fa; border-radius: 8px;
        padding: 12px 16px; border-left: 4px solid #1F4E79;
        margin-bottom: 8px;
    }
</style>
""", unsafe_allow_html=True)


# ─── Inicialización ───────────────────────────────────────────────────────

create_directory_structure()
ensure_excel_exists()

# Inicializar session_state con valores por defecto
_defaults = {
    "candidate_data": {},
    "passport_data": {},
    "visa_data": {},
    "kp_data": {},
    "ficha": {},
    "docs_processed": [],
    "chat_processed": False,
}
for key, default in _defaults.items():
    if key not in st.session_state:
        st.session_state[key] = default


# ─── Sidebar ─────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("## 🏢 MiniApp Folga")
    st.markdown("**Gestión de Candidatos**")
    st.divider()

    # Estado del sistema
    st.markdown("### ⚙️ Estado del sistema")
    tesseract_ok, tesseract_msg = check_tesseract_available()
    if tesseract_ok:
        st.success(f"✅ {tesseract_msg}")
    else:
        st.error(f"❌ Tesseract no encontrado")
        st.caption("Coloca tesseract.exe en la carpeta /tesseract/")

    excel_ok = Path("Base_Candidatos_Folga.xlsx").exists()
    if excel_ok:
        st.success("✅ Excel maestro listo")
    else:
        st.warning("⚠️ Excel maestro no encontrado")

    st.divider()

    # Candidato actual
    if st.session_state.candidate_data:
        cd = st.session_state.candidate_data
        st.markdown("### 👤 Candidato actual")
        st.write(f"**{cd.get('nombre', 'N/A')}**")
        st.write(f"📞 {cd.get('telefono', 'N/A')}")
        st.write(f"🌍 {cd.get('nacionalidad', 'N/A')}")

        docs = cd.get("documentos_recibidos", [])
        if docs:
            st.write("**Docs recibidos:**")
            for d in docs:
                st.write(f"  ✅ {d}")

        st.divider()

    # Botón de reset
    if st.button("🆕 Nuevo candidato", use_container_width=True, type="secondary"):
        for key, default in _defaults.items():
            st.session_state[key] = default.copy() if isinstance(default, dict) else []
        st.rerun()

    st.caption("MiniApp Folga v1.0 — 100% Local")


# ─── Header principal ─────────────────────────────────────────────────────

st.markdown('<p class="main-header">🏢 MiniApp Folga</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Sistema de gestión de candidatos — 100% local y offline</p>', unsafe_allow_html=True)
st.divider()


# ─── Tabs principales ─────────────────────────────────────────────────────

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "💬 WhatsApp Chat",
    "📄 Documentos",
    "📋 Ficha HRappka",
    "📱 Mensajes WA",
    "📊 Base de Datos",
])


# ══════════════════════════════════════════════════════════════════════════════
#  TAB 1 — WhatsApp Chat
# ══════════════════════════════════════════════════════════════════════════════

with tab1:
    st.header("💬 Procesar Chat de WhatsApp")
    st.write("Sube el archivo .txt exportado desde WhatsApp (Ajustes → Chats → Exportar chat).")

    uploaded_chat = st.file_uploader(
        "Archivo de chat WhatsApp (.txt)",
        type=["txt"],
        key="chat_uploader",
        help="Exporta el chat desde WhatsApp como texto plano (.txt)",
    )

    if uploaded_chat:
        # Guardar archivo localmente
        chat_path = Path("uploads/whatsapp") / uploaded_chat.name
        with open(chat_path, "wb") as f:
            f.write(uploaded_chat.getbuffer())

        st.success(f"✅ Archivo cargado: **{uploaded_chat.name}** ({uploaded_chat.size // 1024} KB)")

        col_btn1, col_btn2 = st.columns([1, 3])
        with col_btn1:
            if st.button("🔍 Procesar Chat", type="primary", use_container_width=True):
                with st.spinner("Analizando el chat... Por favor espera."):
                    try:
                        summary = get_chat_summary(str(chat_path))
                        st.session_state.candidate_data = summary
                        st.session_state.chat_processed = True
                        st.success("✅ Chat procesado correctamente.")
                    except Exception as e:
                        st.error(f"❌ Error al procesar el chat: {e}")

    # ── Mostrar resultados del análisis ───────────────────────────────────
    if st.session_state.chat_processed and st.session_state.candidate_data:
        cd = st.session_state.candidate_data

        st.divider()
        st.subheader("📊 Datos detectados automáticamente")

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total mensajes", cd.get("total_mensajes", 0))
        with col2:
            st.metric("Primer contacto", cd.get("primer_contacto", "N/A"))
        with col3:
            st.metric("Último contacto", cd.get("ultimo_contacto", "N/A"))
        with col4:
            st.metric("Documentos mencionados", len(cd.get("documentos_mencionados", [])))

        col_a, col_b = st.columns(2)
        with col_a:
            st.info(f"🌍 **Nacionalidad detectada:** {cd.get('nacionalidad', 'No detectada')}")
            idiomas = cd.get("idiomas", [])
            if idiomas:
                st.info(f"🗣️ **Idiomas mencionados:** {', '.join(idiomas)}")
            docs_m = cd.get("documentos_mencionados", [])
            if docs_m:
                st.info(f"📄 **Documentos mencionados:** {', '.join(docs_m)}")

        with col_b:
            dispon = cd.get("disponibilidad", {})
            fechas = dispon.get("fechas_mencionadas", [])
            if fechas:
                st.info(f"📅 **Fechas detectadas:** {', '.join(fechas[:5])}")
            kws = dispon.get("palabras_clave_disponibilidad", [])
            if kws:
                st.info(f"🔑 **Palabras de disponibilidad:** {', '.join(kws[:5])}")

        # ── Edición manual de datos básicos ───────────────────────────────
        st.divider()
        st.subheader("✏️ Confirmar / Editar datos básicos")

        with st.form("form_basic_data"):
            col1, col2, col3 = st.columns(3)
            with col1:
                new_nombre = st.text_input("Nombre completo", value=cd.get("nombre", ""))
            with col2:
                new_telefono = st.text_input("Teléfono", value=cd.get("telefono", ""))
            with col3:
                new_nationality = st.text_input("Nacionalidad", value=cd.get("nacionalidad", ""))

            col4, col5 = st.columns(2)
            with col4:
                new_email = st.text_input("Email (opcional)", value=cd.get("email", ""))
            with col5:
                new_idiomas = st.text_input(
                    "Idiomas (separados por coma)",
                    value=", ".join(cd.get("idiomas", [])),
                )

            submitted = st.form_submit_button("💾 Guardar datos básicos", type="primary")
            if submitted:
                st.session_state.candidate_data.update({
                    "nombre": new_nombre,
                    "telefono": new_telefono,
                    "nacionalidad": new_nationality,
                    "email": new_email,
                    "idiomas": [i.strip() for i in new_idiomas.split(",") if i.strip()],
                })
                st.success("✅ Datos actualizados.")


# ══════════════════════════════════════════════════════════════════════════════
#  TAB 2 — Documentos
# ══════════════════════════════════════════════════════════════════════════════

with tab2:
    st.header("📄 Procesar Documentos")
    st.write("Sube los documentos del candidato (pasaporte, visa, karta pobytu). El sistema los clasificará y extraerá datos automáticamente.")

    # Nombre del candidato para clasificación
    default_name = st.session_state.candidate_data.get("nombre", "candidato")
    candidate_name_input = st.text_input(
        "Nombre del candidato (para organizar archivos)",
        value=default_name,
        key="doc_candidate_name",
    )

    uploaded_docs = st.file_uploader(
        "Documentos (PDF, JPG, PNG)",
        type=["pdf", "jpg", "jpeg", "png", "bmp", "tiff"],
        accept_multiple_files=True,
        key="docs_uploader",
        help="Puedes subir varios documentos a la vez",
    )

    if uploaded_docs:
        st.info(f"📁 **{len(uploaded_docs)}** archivo(s) cargado(s) y listos para procesar.")

        if st.button("🔍 Procesar Documentos", type="primary"):
            if not tesseract_ok:
                st.error("❌ Tesseract no está disponible. Coloca tesseract.exe en la carpeta /tesseract/")
            else:
                progress_bar = st.progress(0, text="Iniciando procesamiento...")
                new_results = []

                for i, doc_file in enumerate(uploaded_docs):
                    progress_bar.progress(
                        (i) / len(uploaded_docs),
                        text=f"Procesando: {doc_file.name}..."
                    )

                    # Guardar en disco
                    doc_path = Path("uploads/documents") / doc_file.name
                    with open(doc_path, "wb") as f:
                        f.write(doc_file.getbuffer())

                    try:
                        result = process_document(str(doc_path), candidate_name_input)
                        new_results.append(result)

                        # Actualizar datos de sesión según tipo de documento
                        doc_type = result["tipo"]
                        datos = result["datos_extraidos"]

                        if doc_type == "PASAPORTE" and datos:
                            st.session_state.passport_data = datos
                        elif doc_type == "VISA" and datos:
                            st.session_state.visa_data = datos
                        elif doc_type == "KARTA_POBYTU" and datos:
                            st.session_state.kp_data = datos

                        # Registrar documento como recibido
                        received = st.session_state.candidate_data.setdefault("documentos_recibidos", [])
                        if doc_type != "DESCONOCIDO" and doc_type not in received:
                            received.append(doc_type)

                    except Exception as e:
                        st.error(f"❌ Error con {doc_file.name}: {e}")

                # Añadir resultados nuevos a la sesión
                st.session_state.docs_processed.extend(new_results)
                progress_bar.progress(1.0, text="✅ Procesamiento completado.")

                if new_results:
                    st.success(f"✅ {len(new_results)} documento(s) procesado(s) correctamente.")

    # ── Resumen de estado de documentos ───────────────────────────────────
    if st.session_state.candidate_data:
        st.divider()
        st.subheader("📊 Estado de documentos del candidato")

        docs_recibidos = st.session_state.candidate_data.get("documentos_recibidos", [])
        col1, col2, col3 = st.columns(3)

        with col1:
            estado = "✅ Recibido" if "PASAPORTE" in docs_recibidos else "❌ Faltante"
            st.metric("PASAPORTE", estado)
            if st.session_state.passport_data:
                fecha_exp = st.session_state.passport_data.get("fecha_expiracion_pasaporte", "")
                if fecha_exp:
                    st.caption(expiry_status_label(fecha_exp))
        with col2:
            estado = "✅ Recibido" if "VISA" in docs_recibidos else "❌ Faltante"
            st.metric("VISA", estado)
            if st.session_state.visa_data:
                fecha_exp = st.session_state.visa_data.get("valida_hasta", "")
                if fecha_exp:
                    st.caption(expiry_status_label(fecha_exp))
        with col3:
            estado = "✅ Recibido" if "KARTA_POBYTU" in docs_recibidos else "❌ Faltante"
            st.metric("KARTA POBYTU", estado)
            if st.session_state.kp_data:
                fecha_exp = st.session_state.kp_data.get("valida_hasta", "")
                if fecha_exp:
                    st.caption(expiry_status_label(fecha_exp))

    # ── Lista de documentos procesados ────────────────────────────────────
    if st.session_state.docs_processed:
        st.divider()
        st.subheader(f"📋 Documentos procesados ({len(st.session_state.docs_processed)})")

        for i, result in enumerate(st.session_state.docs_processed):
            tipo_emoji = {
                "PASAPORTE": "🛂", "VISA": "📋",
                "KARTA_POBYTU": "🪪", "DESCONOCIDO": "❓"
            }.get(result["tipo"], "📄")

            with st.expander(f"{tipo_emoji} {result['archivo']} → {result['tipo']}"):
                col_a, col_b = st.columns(2)
                with col_a:
                    st.write(f"**Tipo:** {result['tipo']}")
                    st.write(f"**Guardado en:** `{result['destino']}`")

                    if result["datos_extraidos"]:
                        st.write("**Datos extraídos:**")
                        for k, v in result["datos_extraidos"].items():
                            if v:
                                st.write(f"  - `{k}`: **{v}**")
                with col_b:
                    with st.expander("📝 Texto OCR completo"):
                        st.text_area(
                            f"OCR_{i}",
                            value=result["texto_ocr"][:3000],
                            height=200,
                            label_visibility="collapsed",
                        )


# ══════════════════════════════════════════════════════════════════════════════
#  TAB 3 — Ficha HRappka
# ══════════════════════════════════════════════════════════════════════════════

with tab3:
    st.header("📋 Ficha HRappka")
    st.write("Genera y edita la ficha del candidato para importar en HRappka.")

    col_gen, col_save, col_exp = st.columns(3)

    with col_gen:
        if st.button("🏗️ Generar Ficha", type="primary", use_container_width=True):
            with st.spinner("Construyendo ficha..."):
                ficha = build_hrappka_ficha(
                    candidate_data=st.session_state.candidate_data,
                    passport_data=st.session_state.passport_data or None,
                    visa_data=st.session_state.visa_data or None,
                    kp_data=st.session_state.kp_data or None,
                )
                st.session_state.ficha = ficha
                st.success("✅ Ficha generada.")

    with col_save:
        if st.session_state.ficha:
            if st.button("💾 Guardar en Excel Maestro", use_container_width=True):
                with st.spinner("Guardando en base de datos..."):
                    try:
                        cid = upsert_candidate(st.session_state.ficha)
                        st.success(f"✅ Guardado. ID del candidato: **{cid}**")
                    except Exception as e:
                        st.error(f"❌ Error al guardar: {e}")

    with col_exp:
        if st.session_state.ficha:
            if st.button("📥 Exportar XLS", use_container_width=True):
                try:
                    out_path = export_candidate_xls(st.session_state.ficha)
                    st.success(f"✅ Exportado: `{out_path}`")
                    with open(out_path, "rb") as f:
                        st.download_button(
                            "⬇️ Descargar XLS",
                            data=f,
                            file_name=Path(out_path).name,
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        )
                except Exception as e:
                    st.error(f"❌ Error al exportar: {e}")

    # ── Si hay ficha generada, mostrar y editar ────────────────────────────
    if st.session_state.ficha:
        ficha = st.session_state.ficha

        # Completitud
        completeness = get_document_completeness(ficha)
        pct = completeness["porcentaje"]
        pct_color = "🟢" if pct >= 80 else ("🟡" if pct >= 50 else "🔴")
        st.info(f"{pct_color} **Completitud de la ficha:** {pct}%")

        # Alertas de documentos faltantes
        missing = get_missing_documents(ficha)
        if missing:
            st.warning(f"⚠️ **Documentos faltantes:** {', '.join(missing)}")

        campos_crit_faltantes = completeness.get("campos_criticos_faltantes", [])
        if campos_crit_faltantes:
            st.warning(f"⚠️ **Campos críticos vacíos:** {', '.join(campos_crit_faltantes)}")

        st.divider()

        # ── Editor de la ficha en sub-tabs ────────────────────────────────
        edit_tab1, edit_tab2, edit_tab3, edit_tab4 = st.tabs([
            "👤 Personal", "📄 Documentos", "💼 Trabajo", "📋 Texto final"
        ])

        with edit_tab1:
            st.subheader("Datos personales")
            c1, c2, c3 = st.columns(3)
            with c1:
                ficha["Imię"] = st.text_input("Imię (Nombre)", value=ficha.get("Imię", ""), key="f_imie")
                ficha["Drugie_imię"] = st.text_input("Drugie imię (2º nombre)", value=ficha.get("Drugie_imię", ""), key="f_dimie")
                ficha["Nazwisko"] = st.text_input("Nazwisko (Apellido)", value=ficha.get("Nazwisko", ""), key="f_nazwisko")
            with c2:
                ficha["Telefon"] = st.text_input("Telefon", value=ficha.get("Telefon", ""), key="f_tel")
                ficha["Email"] = st.text_input("Email", value=ficha.get("Email", ""), key="f_email")
                ficha["Data_urodzenia"] = st.text_input("Data urodzenia (DD.MM.AAAA)", value=ficha.get("Data_urodzenia", ""), key="f_dob")
            with c3:
                ficha["Obywatelstwo"] = st.text_input("Obywatelstwo (Nac.)", value=ficha.get("Obywatelstwo", ""), key="f_nac")
                ficha["Płeć"] = st.selectbox("Płeć (Sexo)", ["", "M", "K"], key="f_sex",
                    index=["", "M", "K"].index(ficha.get("Płeć", "")) if ficha.get("Płeć", "") in ["", "M", "K"] else 0)
                ficha["PESEL"] = st.text_input("PESEL", value=ficha.get("PESEL", ""), key="f_pesel")

            c4, c5, c6 = st.columns(3)
            with c4:
                ficha["Znajomość_polskiego"] = st.selectbox("Polaco", ["", "Tak", "Nie", "Podstawowy", "Średni", "Zaawansowany"], key="f_pol",
                    index=["", "Tak", "Nie", "Podstawowy", "Średni", "Zaawansowany"].index(ficha.get("Znajomość_polskiego", ""))
                    if ficha.get("Znajomość_polskiego", "") in ["", "Tak", "Nie", "Podstawowy", "Średni", "Zaawansowany"] else 0)
            with c5:
                ficha["Znajomość_angielskiego"] = st.selectbox("Inglés", ["", "Tak", "Nie", "Podstawowy", "Średni", "Zaawansowany"], key="f_eng",
                    index=["", "Tak", "Nie", "Podstawowy", "Średni", "Zaawansowany"].index(ficha.get("Znajomość_angielskiego", ""))
                    if ficha.get("Znajomość_angielskiego", "") in ["", "Tak", "Nie", "Podstawowy", "Średni", "Zaawansowany"] else 0)
            with c6:
                ficha["Inne_języki"] = st.text_input("Otros idiomas", value=ficha.get("Inne_języki", ""), key="f_langs")

        with edit_tab2:
            st.subheader("Documentos del candidato")
            c1, c2 = st.columns(2)

            with c1:
                st.markdown("**🛂 Pasaporte**")
                ficha["Numer_paszportu"] = st.text_input("Número pasaporte", value=ficha.get("Numer_paszportu", ""), key="f_pp_num")
                ficha["Data_ważności_paszportu"] = st.text_input("Válido hasta (pasaporte)", value=ficha.get("Data_ważności_paszportu", ""), key="f_pp_exp")

                st.markdown("**🪪 Karta Pobytu**")
                ficha["Numer_KP"] = st.text_input("Número KP", value=ficha.get("Numer_KP", ""), key="f_kp_num")
                ficha["Typ_KP"] = st.text_input("Tipo KP", value=ficha.get("Typ_KP", ""), key="f_kp_typ")
                ficha["Data_ważności_KP"] = st.text_input("Válido hasta (KP)", value=ficha.get("Data_ważności_KP", ""), key="f_kp_exp")

            with c2:
                st.markdown("**📋 Visa**")
                ficha["Typ_wizy"] = st.text_input("Tipo visa", value=ficha.get("Typ_wizy", ""), key="f_visa_typ")
                ficha["Numer_wizy"] = st.text_input("Número visa", value=ficha.get("Numer_wizy", ""), key="f_visa_num")
                ficha["Wiza_od"] = st.text_input("Válida desde", value=ficha.get("Wiza_od", ""), key="f_visa_from")
                ficha["Data_ważności_wizy"] = st.text_input("Válida hasta (visa)", value=ficha.get("Data_ważności_wizy", ""), key="f_visa_exp")
                ficha["Wiza_wjazdy"] = st.text_input("Entradas", value=ficha.get("Wiza_wjazdy", ""), key="f_visa_entries")

            # Estado de caducidad
            st.divider()
            st.markdown("**🗓️ Estado de validez de documentos:**")
            c1, c2, c3 = st.columns(3)
            with c1:
                if ficha.get("Data_ważności_paszportu"):
                    st.write(f"Pasaporte: {expiry_status_label(ficha['Data_ważności_paszportu'])}")
            with c2:
                if ficha.get("Data_ważności_wizy"):
                    st.write(f"Visa: {expiry_status_label(ficha['Data_ważności_wizy'])}")
            with c3:
                if ficha.get("Data_ważności_KP"):
                    st.write(f"KP: {expiry_status_label(ficha['Data_ważności_KP'])}")

        with edit_tab3:
            st.subheader("Datos laborales y estado")
            c1, c2 = st.columns(2)
            with c1:
                ficha["Stanowisko"] = st.text_input("Stanowisko (Puesto)", value=ficha.get("Stanowisko", ""), key="f_puesto")
                ficha["Stawka_godzinowa"] = st.text_input("Stawka godzinowa (Tarifa €/h)", value=ficha.get("Stawka_godzinowa", ""), key="f_tarifa")
                ficha["Data_rozpoczęcia"] = st.text_input("Fecha de inicio", value=ficha.get("Data_rozpoczęcia", ""), key="f_inicio")
            with c2:
                ficha["Kwatera"] = st.text_input("Kwatera (Alojamiento)", value=ficha.get("Kwatera", ""), key="f_aloj")
                ficha["Stan_rekrutacji"] = st.selectbox(
                    "Stan rekrutacji (Estado)",
                    options=RECRUITMENT_STATES,
                    key="f_estado",
                    index=RECRUITMENT_STATES.index(ficha.get("Stan_rekrutacji", RECRUITMENT_STATES[0]))
                    if ficha.get("Stan_rekrutacji", "") in RECRUITMENT_STATES else 0,
                )
                ficha["Uwagi"] = st.text_area("Uwagi (Notas)", value=ficha.get("Uwagi", ""), key="f_notas", height=80)

        with edit_tab4:
            st.subheader("Texto completo de la ficha (para copiar en HRappka)")
            ficha_text = format_ficha_text(ficha)
            st.text_area(
                "Ficha HRappka — copiar/pegar",
                value=ficha_text,
                height=450,
                key="ficha_text_area",
            )
            st.caption("Selecciona todo el texto (Ctrl+A en el área) y cópialo.")

        # Guardar cambios de edición en session_state
        st.session_state.ficha = ficha


# ══════════════════════════════════════════════════════════════════════════════
#  TAB 4 — Mensajes WhatsApp
# ══════════════════════════════════════════════════════════════════════════════

with tab4:
    st.header("📱 Mensajes WhatsApp Automáticos")
    st.write("Genera mensajes personalizados usando las plantillas predefinidas.")

    templates = get_wa_templates()

    if not templates:
        st.warning("⚠️ No se encontraron plantillas en el Excel maestro.")
    else:
        col_sel, col_info = st.columns([2, 1])

        with col_sel:
            selected_tpl = st.selectbox(
                "Selecciona una plantilla:",
                options=list(templates.keys()),
                key="tpl_selector",
            )

        with col_info:
            st.info(f"📋 **{len(templates)}** plantillas disponibles")

        tpl_text = templates.get(selected_tpl, "")

        with st.expander("Ver plantilla original"):
            st.text(tpl_text)

        # Variables adicionales
        st.subheader("Variables adicionales")
        c1, c2, c3 = st.columns(3)
        with c1:
            extra_oferta = st.text_input("{{Oferta}}", placeholder="Ej: Operario de producción")
        with c2:
            extra_ciudad = st.text_input("{{Ciudad}}", placeholder="Ej: Gdańsk")
        with c3:
            extra_fecha = st.text_input("{{Fecha_inicio}}", placeholder="Ej: 01.04.2025")

        extra_vars = {
            "Oferta": extra_oferta,
            "Ciudad": extra_ciudad,
            "Fecha_inicio": extra_fecha,
        }

        if st.button("⚡ Generar mensaje", type="primary"):
            ficha = st.session_state.ficha if st.session_state.ficha else {}
            message = apply_template(tpl_text, ficha, extra_vars)

            st.subheader("✉️ Mensaje generado — listo para copiar:")
            st.text_area(
                "Mensaje",
                value=message,
                height=200,
                key="msg_generated",
            )

            # Enlace a WhatsApp Web (si hay teléfono)
            phone_raw = st.session_state.candidate_data.get("telefono", "")
            if phone_raw and phone_raw != "No detectado":
                phone_clean = "".join(c for c in phone_raw if c.isdigit())
                if not phone_raw.startswith("+"):
                    phone_clean = "48" + phone_clean  # asumir Polonia si no hay prefijo
                wa_url = f"https://wa.me/{phone_clean}"
                st.markdown(f"[📲 Abrir WhatsApp Web para este candidato]({wa_url})")

        # Gestión de plantillas
        st.divider()
        with st.expander("➕ Añadir nueva plantilla"):
            new_tpl_name = st.text_input("Nombre de la plantilla", key="new_tpl_name")
            new_tpl_msg = st.text_area(
                "Mensaje (usa {{Imię}}, {{Dokumenty_brakujące}}, etc.)",
                key="new_tpl_msg", height=120,
            )
            if st.button("💾 Guardar plantilla"):
                if new_tpl_name and new_tpl_msg:
                    import openpyxl
                    wb = openpyxl.load_workbook("Base_Candidatos_Folga.xlsx")
                    ws_wa = wb["WA_Szablony"]
                    ws_wa.append([new_tpl_name, new_tpl_msg])
                    wb.save("Base_Candidatos_Folga.xlsx")
                    st.success(f"✅ Plantilla '{new_tpl_name}' guardada. Recarga la app para verla.")
                else:
                    st.warning("Completa nombre y mensaje.")


# ══════════════════════════════════════════════════════════════════════════════
#  TAB 5 — Base de Datos
# ══════════════════════════════════════════════════════════════════════════════

with tab5:
    st.header("📊 Base de Datos — Candidatos")

    col_ref, col_dl = st.columns([1, 1])

    with col_ref:
        if st.button("🔄 Cargar candidatos", use_container_width=True):
            try:
                df = get_all_candidates_df()
                st.session_state["all_candidates_df"] = df
            except Exception as e:
                st.error(f"❌ Error: {e}")

    with col_dl:
        excel_path = Path("Base_Candidatos_Folga.xlsx")
        if excel_path.exists():
            with open(excel_path, "rb") as f:
                st.download_button(
                    "⬇️ Descargar Excel Maestro",
                    data=f,
                    file_name="Base_Candidatos_Folga.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                )

    if "all_candidates_df" in st.session_state:
        df = st.session_state["all_candidates_df"]
        st.write(f"**{len(df)} candidatos** en la base de datos.")

        # Filtro de búsqueda rápida
        search = st.text_input("🔍 Buscar candidato (nombre, teléfono...)", key="db_search")
        if search:
            mask = df.apply(
                lambda row: row.astype(str).str.contains(search, case=False, na=False).any(),
                axis=1,
            )
            df_filtered = df[mask]
        else:
            df_filtered = df

        st.dataframe(df_filtered, use_container_width=True, height=400)

    # Info de carpetas de output
    st.divider()
    st.subheader("📁 Archivos generados")
    col1, col2 = st.columns(2)

    with col1:
        fichas_dir = Path("output/fichas")
        fichas = list(fichas_dir.glob("*.xlsx")) if fichas_dir.exists() else []
        st.write(f"**Fichas exportadas:** {len(fichas)}")
        for f in fichas[-5:]:  # Mostrar las últimas 5
            st.write(f"  📄 {f.name}")

    with col2:
        docs_dir = Path("output/documentos_clasificados")
        if docs_dir.exists():
            subdirs = [d for d in docs_dir.iterdir() if d.is_dir()]
            st.write(f"**Carpetas de documentos:** {len(subdirs)}")
            for d in subdirs[-5:]:
                files_count = len(list(d.iterdir()))
                st.write(f"  📁 {d.name} ({files_count} archivo(s))")
