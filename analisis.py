"""Casa Segura: motor de análisis.

Flujo (3 pasos encadenados):
  1. Gemini (visión) revisa las fotos + respuestas y devuelve un diagnóstico estructurado.
  2. Reglas fijas (criterios de autoconstrucción / Norma E.070) verifican y, si hace falta,
     suben el nivel de riesgo. La IA nunca puede bajar lo que dicen las reglas.
  3. El presupuesto se calcula en Python con la tabla de precios (precios.csv):
     la IA solo elige materiales del catálogo y cantidades; no inventa precios.
"""
from __future__ import annotations

import csv
import io
import os
from pathlib import Path
from typing import List, Literal

from PIL import Image
from pydantic import BaseModel

# Modelo principal y de respaldo (ambos con capa gratuita en Google AI Studio).
MODELOS = [
    os.environ.get("CASA_SEGURA_MODEL", "gemini-3.8-flash"),
    os.environ.get("CASA_SEGURA_MODEL_RESPALDO", "gemini-3.5-flash-lite"),
]
NIVELES = ["verde", "amarillo", "rojo"]


# ---------- Tabla de precios ----------
def cargar_precios(ruta: str | Path = Path(__file__).with_name("precios.csv")) -> dict:
    with open(ruta, encoding="utf-8") as f:
        return {r["id"]: {**r, "precio_soles": float(r["precio_soles"])} for r in csv.DictReader(f)}


PRECIOS = cargar_precios()


# ---------- Esquema de salida de la IA ----------
class Hallazgo(BaseModel):
    foto: int  # número de foto (1, 2, 3...)
    elemento: str  # columna, muro, viga, techo, cimiento...
    problema: str
    gravedad: Literal["baja", "media", "alta"]
    por_que_importa: str  # explicación sencilla del riesgo en un sismo


class ItemMaterial(BaseModel):
    material_id: str  # debe existir en la tabla de precios
    cantidad: float


class Accion(BaseModel):
    prioridad: int  # 1 = lo más urgente
    titulo: str
    que_hacer: str  # pasos en lenguaje de maestro de obra
    materiales: List[ItemMaterial]
    requiere_ingeniero: bool


class Diagnostico(BaseModel):
    fotos_utiles: bool  # False si las fotos no muestran la estructura
    semaforo: Literal["verde", "amarillo", "rojo"]
    puntaje_seguridad: int  # 0 (muy inseguro) a 100 (muy seguro)
    resumen: str
    hallazgos: List[Hallazgo]
    plan: List[Accion]
    explicacion_maestro: str  # texto para leer en voz alta, tono de maestro de obra
    limitaciones: str  # qué no se pudo ver o confirmar


def _prompt_sistema() -> str:
    catalogo = "\n".join(
        f"- {k}: {v['material']} (por {v['unidad']})" for k, v in PRECIOS.items()
    )
    return f"""Eres "Casa Segura", un asistente que ayuda a familias peruanas que construyeron su casa sin ingeniero (autoconstrucción) a entender su riesgo sísmico.

Revisas fotos de la vivienda y las respuestas del dueño, usando como guía la Norma Técnica E.070 Albañilería y la E.030 Diseño Sismorresistente del Reglamento Nacional de Edificaciones del Perú, y los errores típicos de autoconstrucción:
- columnas muy delgadas (menos de 25 cm de lado) o sin estribos visibles;
- muros sin confinar (sin columnas y vigas que los encierren) o muros portantes de ladrillo pandereta / tubular;
- fierro expuesto u oxidado, "cangrejeras" (concreto con huecos), fisuras en diagonal o en X;
- pisos agregados encima de una casa pensada para menos pisos, voladizos grandes;
- falta de viga collar / solera, techos pesados sobre muros débiles;
- casa en ladera, relleno o arenal sin cimentación adecuada; humedad y salitre en la base de los muros;
- muros de adobe de más de un piso o sin refuerzo.

Reglas de trabajo:
- Solo afirmas lo que se ve en las fotos o lo que dijo el dueño. Si algo no se ve, dilo en "limitaciones". No inventes números de artículos de la norma.
- Semáforo: verde = no se ven problemas graves; amarillo = hay problemas que conviene corregir pronto; rojo = riesgo alto de daño grave en un sismo, buscar ingeniero cuanto antes.
- El plan de refuerzo va ordenado por prioridad, máximo 5 acciones, y usa SOLO materiales de este catálogo (usa el id exacto), con cantidades realistas para una vivienda típica. Incluye días de mano de obra con los ids "maestro" y "operario". Si una acción necesita cálculo estructural, márcala como requiere_ingeniero y agrega "ingeniero".
- "explicacion_maestro": 120 a 200 palabras, en español peruano sencillo, como un maestro de obra con experiencia que le habla a un vecino. Sin tecnicismos sin explicar. Termina recordando que esto no reemplaza la visita de un ingeniero.
- Si las fotos no muestran la estructura (por ejemplo, son de otra cosa), pon fotos_utiles = false, semáforo amarillo y explica qué fotos tomar.

Catálogo de materiales (id: descripción):
{catalogo}
"""


def _preparar_imagen(datos: bytes, lado_max: int = 1400) -> bytes:
    img = Image.open(io.BytesIO(datos))
    img = img.convert("RGB")
    img.thumbnail((lado_max, lado_max))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    return buf.getvalue()


def analizar_con_ia(fotos: list[bytes], respuestas: dict, api_key: str) -> Diagnostico:
    """Paso 1: Gemini (visión) devuelve un diagnóstico estructurado con el esquema Diagnostico."""
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    contenido: list = []
    for i, foto in enumerate(fotos, 1):
        contenido.append(f"Foto {i}:")
        contenido.append(types.Part.from_bytes(data=_preparar_imagen(foto), mime_type="image/jpeg"))
    datos = "\n".join(f"- {k}: {v}" for k, v in respuestas.items())
    contenido.append(f"Respuestas del dueño:\n{datos}\n\nAnaliza la vivienda y devuelve el diagnóstico.")

    config = types.GenerateContentConfig(
        system_instruction=_prompt_sistema(),
        response_mime_type="application/json",
        response_schema=Diagnostico,
    )
    ultimo_error = None
    # Si el modelo principal está saturado o sin cupo gratuito, se intenta con el de respaldo.
    for modelo in MODELOS:
        try:
            resp = client.models.generate_content(model=modelo, contents=contenido, config=config)
            if isinstance(resp.parsed, Diagnostico):
                return resp.parsed
            if resp.text:
                return Diagnostico.model_validate_json(resp.text)
            ultimo_error = RuntimeError("La IA no devolvió un diagnóstico para estas fotos.")
        except Exception as e:  # cupo agotado, modelo no disponible, etc.
            ultimo_error = e
    raise RuntimeError(f"La IA no pudo analizar las fotos. Intenta de nuevo en un minuto. Detalle: {ultimo_error}")


# ---------- Paso 2: reglas fijas ----------
def reglas_riesgo(respuestas: dict) -> tuple[str, list[str]]:
    """Riesgo mínimo según las respuestas, independiente de la IA."""
    nivel, motivos = "verde", []

    def subir(a: str, motivo: str):
        nonlocal nivel
        if NIVELES.index(a) > NIVELES.index(nivel):
            nivel = a
        motivos.append(motivo)

    pisos = int(respuestas.get("Número de pisos", 1))
    material = respuestas.get("Material principal", "")
    ingeniero = respuestas.get("¿Participó un ingeniero?", "")
    suelo = respuestas.get("Tipo de terreno", "")

    if "Adobe" in material and pisos >= 2:
        subir("rojo", "Adobe con 2 o más pisos: los muros de adobe no resisten bien pisos superiores en un sismo.")
    elif "Adobe" in material:
        subir("amarillo", "Las casas de adobe necesitan refuerzo (mallas, vigas collar) para resistir sismos.")
    if "pandereta" in material.lower() and pisos >= 2:
        subir("rojo", "Ladrillo pandereta (tubular) usado en muros portantes de varios pisos: se rompe con facilidad.")
    if ingeniero != "Sí" and pisos >= 3:
        subir("rojo", f"{pisos} pisos sin ingeniero: a esa altura el diseño estructural es indispensable.")
    elif ingeniero != "Sí" and pisos == 2:
        subir("amarillo", "2 pisos sin ingeniero: conviene que un profesional revise la estructura.")
    if suelo in ("Ladera / cerro", "Arenal o relleno"):
        subir("amarillo", f"Terreno de {suelo.lower()}: el suelo amplifica el sismo o puede ceder.")
    if respuestas.get("¿Piensa agregar más pisos?") == "Sí" and ingeniero != "Sí":
        subir("amarillo", "Agregar pisos sin estudio puede sobrecargar columnas y cimientos.")
    return nivel, motivos


def combinar(diag: Diagnostico, respuestas: dict) -> tuple[str, list[str]]:
    nivel_reglas, motivos = reglas_riesgo(respuestas)
    final = max(diag.semaforo, nivel_reglas, key=NIVELES.index)
    return final, motivos


# ---------- Paso 3: presupuesto ----------
def presupuestar(diag: Diagnostico) -> tuple[list[dict], float, list[str]]:
    filas, ignorados = [], []
    for acc in sorted(diag.plan, key=lambda a: a.prioridad):
        for it in acc.materiales:
            p = PRECIOS.get(it.material_id)
            if not p or it.cantidad <= 0:
                ignorados.append(it.material_id)
                continue
            filas.append(
                {
                    "Prioridad": acc.prioridad,
                    "Acción": acc.titulo,
                    "Material": p["material"],
                    "Cantidad": round(it.cantidad, 1),
                    "Unidad": p["unidad"],
                    "P. unit. (S/)": p["precio_soles"],
                    "Subtotal (S/)": round(it.cantidad * p["precio_soles"], 2),
                }
            )
    total = round(sum(f["Subtotal (S/)"] for f in filas), 2)
    return filas, total, ignorados
