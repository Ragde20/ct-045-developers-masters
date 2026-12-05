"""Casa Segura: revisión sísmica de viviendas autoconstruidas con IA (ConstruThon AECODE 2026)."""
import json
import os

import pandas as pd
import streamlit as st

from analisis import analizar_con_ia, combinar, presupuestar
from ejemplo import DIAGNOSTICO_EJEMPLO, RESPUESTAS_EJEMPLO
from reporte_pdf import generar_pdf

st.set_page_config(page_title="Casa Segura", page_icon="🏠", layout="centered")

COLOR = {"verde": "#2ea043", "amarillo": "#e6aa00", "rojo": "#d22828"}
TEXTO = {
    "verde": "No se ven problemas graves",
    "amarillo": "Hay problemas que conviene corregir pronto",
    "rojo": "Riesgo alto en un sismo: busque un ingeniero cuanto antes",
}

# ---------------- Estilos visuales (Identidad Perú, alerta y botones 3D) ----------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"], .stApp {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }

    .stApp {
        background-color: #F4F5F7;
        color: #111827;
    }

    /* Hacer la barra superior transparente para que el fondo rojo suba hasta arriba */
    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    .block-container {
        padding-top: 1.5rem !important;
        max-width: 780px !important;
    }

    /* Fondo hero de ancho completo detrás del encabezado y tarjeta roja */
    .cs-hero-full {
        position: relative;
        width: 100vw;
        left: 50%;
        right: 50%;
        margin-left: -50vw;
        margin-right: -50vw;
        margin-top: -1.5rem;
        padding: 36px 20px 34px 20px;
        margin-bottom: 18px;
        overflow: hidden;
        background:
            radial-gradient(circle at 14% 42%, rgba(255, 255, 255, 0.16) 0%, rgba(255, 255, 255, 0) 18%),
            repeating-radial-gradient(circle at 14% 42%, rgba(255, 255, 255, 0.11) 0px, rgba(255, 255, 255, 0.11) 3px, transparent 3px, transparent 26px),
            linear-gradient(110deg, #6E0716 0%, #B80D27 42%, #8F1D2C 72%, #5C5328 100%);
        box-shadow: 0 12px 30px rgba(110, 7, 22, 0.28);
        border-bottom: 3px solid #991B1B;
    }

    /* Relieve del mapa del Perú y bandera en el fondo derecho */
    .cs-bg-peru-art {
        position: absolute;
        top: 0;
        right: 0;
        height: 100%;
        width: 440px;
        pointer-events: none;
        opacity: 0.92;
    }

    .cs-hero-inner {
        position: relative;
        z-index: 2;
        max-width: 740px;
        margin: 0 auto;
        text-align: center;
    }

    .cs-brand-row {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 16px;
        margin-bottom: 6px;
    }

    .cs-house-badge {
        background: linear-gradient(180deg, #FFFFFF 0%, #F1F5F9 100%);
        width: 66px;
        height: 66px;
        border-radius: 16px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 38px;
        box-shadow: 0 5px 0 #7F091B, 0 10px 20px rgba(0, 0, 0, 0.35);
        border: 2px solid #FDE047;
    }

    .cs-title {
        font-size: clamp(2.4rem, 5vw, 3.35rem);
        font-weight: 800;
        letter-spacing: -0.025em;
        line-height: 1.05;
        margin: 0;
        color: #FFFFFF;
        text-shadow: 0 3px 14px rgba(0, 0, 0, 0.42);
    }

    .cs-subtitle {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        margin-top: 6px;
        margin-bottom: 18px;
        font-size: 1.02rem;
        font-weight: 700;
        color: #FFFFFF;
        text-shadow: 0 1px 6px rgba(0, 0, 0, 0.45);
    }

    /* Tarjeta roja difuminada (glow) dentro del encabezado */
    .cs-alert-glow {
        background: linear-gradient(135deg, rgba(200, 16, 46, 0.92) 0%, rgba(165, 14, 42, 0.90) 55%, rgba(225, 29, 72, 0.85) 100%);
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
        border: 1.5px solid rgba(254, 205, 211, 0.65);
        border-radius: 16px;
        padding: 18px 24px;
        color: #FFFFFF;
        box-shadow:
            0 0 30px rgba(244, 63, 94, 0.55),
            0 10px 24px rgba(0, 0, 0, 0.32),
            inset 0 1px 0 rgba(255, 255, 255, 0.4);
    }

    .cs-alert-q {
        font-size: 1.38rem;
        font-weight: 800;
        margin-bottom: 6px;
        color: #FFFFFF;
    }

    .cs-alert-desc {
        font-size: 0.96rem;
        font-weight: 500;
        line-height: 1.45;
        color: #FFF1F2;
        margin: 0;
    }

    /* Tarjeta blanca del formulario con sombra suave */
    [data-testid="stForm"] {
        background-color: #FFFFFF !important;
        border-radius: 18px !important;
        border: 1px solid #E2E8F0 !important;
        padding: 22px !important;
        box-shadow: 0 10px 28px rgba(15, 23, 42, 0.08) !important;
    }

    /* Botón AMARILLO con sombra 3D para subir fotos (Browse files) */
    [data-testid="stFileUploaderDropzone"] button {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 800 !important;
        background: linear-gradient(180deg, #FACC15 0%, #F59E0B 100%) !important;
        color: #111827 !important;
        border: 1px solid #D97706 !important;
        border-radius: 10px !important;
        padding: 0.45rem 1.2rem !important;
        box-shadow: 0 4px 0 #B45309, 0 6px 12px rgba(180, 83, 9, 0.25) !important;
        transition: transform 0.08s ease, box-shadow 0.08s ease !important;
    }

    [data-testid="stFileUploaderDropzone"] button:hover {
        filter: brightness(1.04);
    }

    [data-testid="stFileUploaderDropzone"] button:active {
        transform: translateY(3px) !important;
        box-shadow: 0 1px 0 #B45309, 0 3px 6px rgba(0, 0, 0, 0.2) !important;
    }

    /* Botón ROJO principal con sombra 3D ("Revisar mi casa") */
    button[data-testid="stBaseButton-primary"],
    div.stFormSubmitButton > button,
    div.stButton > button[kind="primary"] {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 800 !important;
        font-size: 1.08rem !important;
        background: linear-gradient(180deg, #E11D48 0%, #C8102E 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid #9F1239 !important;
        border-radius: 12px !important;
        padding: 0.65rem 1.4rem !important;
        box-shadow: 0 5px 0 #7F1D1D, 0 8px 18px rgba(127, 29, 29, 0.32) !important;
        transition: transform 0.08s ease, box-shadow 0.08s ease !important;
    }

    button[data-testid="stBaseButton-primary"]:hover,
    div.stFormSubmitButton > button:hover {
        filter: brightness(1.05);
        color: #FFFFFF !important;
    }

    button[data-testid="stBaseButton-primary"]:active,
    div.stFormSubmitButton > button:active {
        transform: translateY(3px) !important;
        box-shadow: 0 1px 0 #7F1D1D, 0 3px 6px rgba(0, 0, 0, 0.22) !important;
    }

    /* Botón de descarga PDF con sombra 3D */
    div.stDownloadButton > button {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 800 !important;
        background: linear-gradient(180deg, #FACC15 0%, #F59E0B 100%) !important;
        color: #111827 !important;
        border: 1px solid #D97706 !important;
        border-radius: 11px !important;
        box-shadow: 0 4px 0 #B45309, 0 7px 14px rgba(180, 83, 9, 0.24) !important;
    }

    div.stDownloadButton > button:active {
        transform: translateY(3px) !important;
        box-shadow: 0 1px 0 #B45309, 0 3px 6px rgba(0, 0, 0, 0.18) !important;
    }

    /* Radio buttons en rojo peruano */
    div[role="radiogroup"] input[type="radio"] {
        accent-color: #C8102E !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def api_key() -> str | None:
    try:
        return st.secrets["GEMINI_API_KEY"]
    except Exception:
        return os.environ.get("GEMINI_API_KEY")


def boton_audio(texto: str):
    """Lee el texto en voz alta con la voz del navegador (gratis, sin servidor)."""
    t = json.dumps(texto).replace("</", "<\\/")  # evita cerrar el <script>
    st.iframe(
        f"""
        <button id="b" style="font-family:'Plus Jakarta Sans',sans-serif;font-weight:800;font-size:17px;padding:11px 18px;border-radius:11px;border:1px solid #D97706;background:linear-gradient(180deg,#FBBF24 0%,#F59E0B 100%);color:#111827;width:100%;box-shadow:0 4px 0 #B45309,0 6px 12px rgba(0,0,0,0.18);cursor:pointer">
        🔊 Escuchar explicación del maestro</button>
        <script>
        const b = document.getElementById('b');
        b.onclick = () => {{
          const s = window.speechSynthesis;
          if (s.speaking) {{ s.cancel(); b.innerText='🔊 Escuchar explicación del maestro'; return; }}
          const u = new SpeechSynthesisUtterance({t});
          u.lang = 'es-PE'; u.rate = 0.95;
          const v = s.getVoices().find(v => v.lang.startsWith('es'));
          if (v) u.voice = v;
          u.onend = () => b.innerText='🔊 Escuchar explicación del maestro';
          b.innerText='⏹ Detener'; s.speak(u);
        }};
        </script>""",
        height=64,
    )


# ---------------- Encabezado ----------------
st.markdown(
"""<div class="cs-hero-full">
<svg class="cs-bg-peru-art" viewBox="0 0 440 320" preserveAspectRatio="xMaxYMid slice" aria-hidden="true">
<defs>
<linearGradient id="peruLand" x1="0%" y1="0%" x2="100%" y2="100%">
<stop offset="0%" stop-color="#D4A359" stop-opacity="0.72"/>
<stop offset="45%" stop-color="#849B4E" stop-opacity="0.68"/>
<stop offset="100%" stop-color="#3F6212" stop-opacity="0.78"/>
</linearGradient>
<linearGradient id="andesRidge" x1="0%" y1="0%" x2="100%" y2="0%">
<stop offset="0%" stop-color="#FDE68A" stop-opacity="0.6"/>
<stop offset="100%" stop-color="#78350F" stop-opacity="0.65"/>
</linearGradient>
<filter id="dropShadow" x="-10%" y="-10%" width="130%" height="130%">
<feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#000000" flood-opacity="0.38"/>
</filter>
</defs>
<path d="M165,-10 L215,12 L208,45 L255,75 L315,130 L292,175 L335,235 L285,295 L235,330 L195,285 L150,220 L102,155 L75,80 L118,22 Z" fill="url(#peruLand)" stroke="#FDE68A" stroke-width="2" stroke-opacity="0.55"/>
<path d="M128,45 Q165,120 205,190 T262,295" fill="none" stroke="url(#andesRidge)" stroke-width="18" stroke-linecap="round"/>
<g transform="translate(325, 16)" filter="url(#dropShadow)">
<rect x="0" y="0" width="90" height="60" rx="6" fill="#FFFFFF" stroke="rgba(255,255,255,0.6)" stroke-width="1.5"/>
<path d="M0,6 Q0,0 6,0 L30,0 L30,60 L6,60 Q0,60 0,54 Z" fill="#D91023"/>
<path d="M60,0 L84,0 Q90,0 90,6 L90,54 Q90,60 84,60 L60,60 Z" fill="#D91023"/>
<circle cx="45" cy="30" r="9" fill="#15803D" fill-opacity="0.22" stroke="#15803D" stroke-width="1.5"/>
<circle cx="45" cy="30" r="5" fill="#EAB308"/>
</g>
</svg>
<div class="cs-hero-inner">
<div class="cs-brand-row">
<div class="cs-house-badge">🏠</div>
<h1 class="cs-title">Casa Segura</h1>
</div>
<div>
<div class="cs-subtitle">
<span>📍 Evaluación rápida de vulnerabilidad sísmica • <b>PERÚ</b> 🇵🇪</span>
</div>
</div>
<div class="cs-alert-glow">
<div class="cs-alert-q">¿Tu casa resistiría un sismo?</div>
<p class="cs-alert-desc">Sube 2 o 3 fotos de columnas, muros y techo, responde 5 preguntas y recibe un semáforo de riesgo, un plan de refuerzo con presupuesto en soles y una explicación sencilla.</p>
</div>
</div>
</div>""",
unsafe_allow_html=True,
)
st.caption("⚠️ Es una orientación hecha con IA. No reemplaza a un ingeniero civil colegiado. La decisión es tuya.")

modo_ejemplo = st.toggle("Ver un caso de ejemplo (sin subir fotos)", value=False)

# ---------------- Formulario ----------------
with st.form("datos"):
    if not modo_ejemplo:
        fotos = st.file_uploader(
            "📷 Fotos de tu casa (columnas, muros, techo, fierros a la vista)",
            type=["jpg", "jpeg", "png", "webp"],
            accept_multiple_files=True,
        )
        c1, c2 = st.columns(2)
        pisos = c1.number_input("Número de pisos", 1, 8, 2)
        material = c2.selectbox(
            "Material principal",
            ["Ladrillo (confinado con columnas y vigas)", "Ladrillo pandereta / tubular", "Bloqueta de concreto", "Adobe", "Mixto / no sé"],
        )
        ingeniero = c1.radio("¿Participó un ingeniero?", ["Sí", "No", "No sé"], index=1)
        suelo = c2.selectbox("Tipo de terreno", ["Suelo firme / plano", "Ladera / cerro", "Arenal o relleno", "No sé"])
        agregar = st.radio("¿Piensa agregar más pisos?", ["Sí", "No"], index=1, horizontal=True)
    enviar = st.form_submit_button("🔍 Revisar mi casa", width="stretch", type="primary")

if enviar:
    if modo_ejemplo:
        respuestas, diag = RESPUESTAS_EJEMPLO, DIAGNOSTICO_EJEMPLO
    else:
        if not fotos:
            st.warning("Sube al menos una foto de la estructura (columnas, muros o techo).")
            st.stop()
        key = api_key()
        if not key:
            st.error("Falta configurar la clave de la IA (GEMINI_API_KEY). Prueba el caso de ejemplo.")
            st.stop()
        respuestas = {
            "Número de pisos": int(pisos),
            "Material principal": material,
            "¿Participó un ingeniero?": ingeniero,
            "Tipo de terreno": suelo,
            "¿Piensa agregar más pisos?": agregar,
        }
        with st.status("Revisando tu casa…", expanded=True) as estado:
            st.write("1️⃣ La IA está mirando las fotos (columnas, muros, fierros, fisuras)…")
            try:
                diag = analizar_con_ia([f.getvalue() for f in fotos[:4]], respuestas, key)
            except Exception as e:  # mensaje simple para el usuario
                estado.update(label="No se pudo completar la revisión", state="error")
                st.error(f"Ocurrió un problema al analizar: {e}")
                st.stop()
            st.write("2️⃣ Verificando con reglas de autoconstrucción (Norma E.070)…")
            st.write("3️⃣ Calculando el presupuesto con la tabla de precios…")
            estado.update(label="Revisión lista", state="complete", expanded=False)
    st.session_state["resultado"] = (respuestas, diag)

# ---------------- Resultado ----------------
if "resultado" in st.session_state:
    respuestas, diag = st.session_state["resultado"]
    nivel, motivos = combinar(diag, respuestas)
    filas, total, _ = presupuestar(diag)

    st.markdown(
        f"""<div style="background:{COLOR[nivel]};color:white;padding:18px;border-radius:14px;text-align:center">
        <div style="font-size:42px">{'🟢' if nivel=='verde' else '🟡' if nivel=='amarillo' else '🔴'}</div>
        <div style="font-size:26px;font-weight:700">RIESGO {nivel.upper()}</div>
        <div style="font-size:16px">{TEXTO[nivel]}</div>
        <div style="font-size:15px;margin-top:6px">Puntaje de seguridad: <b>{diag.puntaje_seguridad}/100</b></div>
        </div>""",
        unsafe_allow_html=True,
    )
    if not diag.fotos_utiles:
        st.warning("Las fotos no muestran bien la estructura. Toma fotos de columnas, vigas, muros y techo, de cerca y con luz.")
    st.write("")
    st.markdown(f"**Resumen:** {diag.resumen}")
    if motivos:
        with st.expander("⚙️ Alertas por reglas de autoconstrucción", expanded=nivel != diag.semaforo):
            for m in motivos:
                st.markdown(f"- {m}")
            if nivel != diag.semaforo:
                st.caption(f"La IA marcó {diag.semaforo}; las reglas subieron el nivel a {nivel}.")

    tab1, tab2, tab3 = st.tabs(["👷 Maestro de obra", "🔎 Lo que vio la IA", "🧱 Plan y presupuesto"])
    with tab1:
        boton_audio(diag.explicacion_maestro)
        st.info(diag.explicacion_maestro)
    with tab2:
        icon = {"alta": "🔴", "media": "🟡", "baja": "🟢"}
        for h in diag.hallazgos:
            st.markdown(f"{icon[h.gravedad]} **Foto {h.foto} · {h.elemento}:** {h.problema}  \n_{h.por_que_importa}_")
        st.caption(f"Limitaciones: {diag.limitaciones}")
    with tab3:
        for a in sorted(diag.plan, key=lambda a: a.prioridad):
            tag = " · 👷‍♂️ requiere ingeniero" if a.requiere_ingeniero else ""
            st.markdown(f"**{a.prioridad}. {a.titulo}**{tag}  \n{a.que_hacer}")
        if filas:
            st.dataframe(pd.DataFrame(filas).drop(columns=["Acción"]), hide_index=True, width="stretch")
            st.metric("Costo aproximado del refuerzo", f"S/ {total:,.2f}")
            st.caption("Precios referenciales de Lima (editables en precios.csv). Pueden variar según ferretería y zona.")

    st.download_button(
        "📄 Descargar informe PDF para el ingeniero",
        data=generar_pdf(diag, nivel, motivos, respuestas, filas, total),
        file_name="casa-segura-informe.pdf",
        mime="application/pdf",
        width="stretch",
    )

st.divider()
st.caption("Casa Segura · ConstruThon AECODE 2026 · IA: Gemini (Google) · Basado en criterios de la Norma E.070 y E.030 del RNE.")