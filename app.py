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


def api_key() -> str | None:
    try:
        return st.secrets["ANTHROPIC_API_KEY"]
    except Exception:
        return os.environ.get("ANTHROPIC_API_KEY")


def boton_audio(texto: str):
    """Lee el texto en voz alta con la voz del navegador (gratis, sin servidor)."""
    t = json.dumps(texto).replace("</", "<\\/")  # evita cerrar el <script>
    st.iframe(
        f"""
        <button id="b" style="font-size:18px;padding:10px 18px;border-radius:10px;border:none;background:#1f6feb;color:white;width:100%">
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
        height=60,
    )


# ---------------- Encabezado ----------------
st.title("🏠 Casa Segura")
st.markdown(
    "**¿Tu casa resistiría un sismo?** Sube 2 o 3 fotos de columnas, muros y techo, responde 5 preguntas "
    "y recibe un semáforo de riesgo, un plan de refuerzo con presupuesto en soles y una explicación sencilla."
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
            st.error("Falta configurar la clave de la IA (ANTHROPIC_API_KEY). Prueba el caso de ejemplo.")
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
st.caption("Casa Segura · ConstruThon AECODE 2026 · IA: Claude (Anthropic) · Basado en criterios de la Norma E.070 y E.030 del RNE.")
