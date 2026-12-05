<p align="center"><img src="https://raw.githubusercontent.com/AECODE-ConstruThon/correo-assets/main/encabezado-construthon.jpg" alt="ConstruThon: un edificio dibujado con letras y símbolos de código" width="100%"></p>

# 🏠 Casa Segura

> **ConstruThon 2026** · Equipo **CT-045** · _Developers Masters_ ⟵ **PENDIENTE: confirmar nombre del equipo**
> Revisa con IA el riesgo sísmico de una vivienda autoconstruida a partir de fotos tomadas con el celular, y le da a la familia un plan de refuerzo con presupuesto en soles, explicado como lo haría un maestro de obra.

## Antes de entregar

- [x] La solución abre y completa su caso de uso principal **sin errores** (bases, art. 6.5).
- [ ] Hay un enlace o canal para probarla y **seguirá disponible hasta el final del Demo Day** (6.2 y 6.4). ⟵ **PENDIENTE: enlace de Streamlit Cloud**
- [ ] Agregué como miembro de este repositorio la cuenta de AECODE que indica el correo de habilitación (6.3).
- [x] No hay claves, contraseñas ni datos personales en el repositorio **ni en su historial** (7.5). La clave de la IA (`GEMINI_API_KEY`) vive en los *Secrets* de Streamlit Cloud; en el repo solo está `.env.example`.
- [x] Usé solo datos de prueba o públicos (2.7). El caso de ejemplo es ficticio; las fotos que sube el usuario no se guardan.
- [x] Declaré la IA que usé y los componentes reutilizados (secciones 3 y 5).
- [ ] Envié el formulario de entrega con el enlace de este repositorio.

## 1. Problema e impacto — criterio A (25 puntos)

- **El problema real:** En el Perú se estima que alrededor del 70 % de las viviendas urbanas se construyen de manera informal, sin asistencia técnica (autoconstrucción), en un país de alta sismicidad. Son frecuentes columnas demasiado delgadas, fierro expuesto u oxidado, muros sin confinar, pisos agregados sin estudio y casas en laderas o rellenos. Las familias no saben si su casa resistiría un sismo fuerte, qué reforzar primero ni cuánto costaría, y la visita de un ingeniero suele postergarse por costo o desconocimiento.
- **Para quién es:** Familias que viven en viviendas autoconstruidas de zonas urbanas y periurbanas (por ejemplo, los conos de Lima), y los maestros de obra que trabajan con ellas. Como uso secundario, ONG y municipios que hacen campañas de vivienda segura.
- **Qué cambia con ella:** Antes, la familia no tenía cómo saber su nivel de riesgo y ampliaba o reparaba «a ojo». Ahora, en un par de minutos y con el celular, recibe un semáforo de riesgo explicado, una lista priorizada de qué reforzar, un costo aproximado en soles para planificar y un informe PDF para llevar a un ingeniero. Pasa de no saber a tomar una decisión informada y a buscar ayuda profesional cuando hace falta.

## 2. Cómo probar la solución — criterio B (25 puntos)

- **Enlace o canal de prueba:** **PENDIENTE: `https://_____.streamlit.app`** (se abre desde el celular o la computadora).
- **Acceso:** Libre, no pide usuario ni clave.
- **Caso de uso principal, paso a paso:**
  1. Abrir el enlace. Subir 2 o 3 fotos de la estructura de una vivienda (columnas, muros, techo, fierros a la vista). Si no tienes fotos a mano, activa **«Ver un caso de ejemplo»**.
  2. Responder 5 preguntas: número de pisos, material principal, si participó un ingeniero, tipo de terreno y si se piensa agregar pisos. Pulsar **«Revisar mi casa»**.
  3. Resultado que debe ver quien prueba: un **semáforo de riesgo** (verde, amarillo o rojo) con puntaje de seguridad, y tres pestañas: **Maestro de obra** (explicación sencilla con botón para escucharla en audio), **Lo que vio la IA** (hallazgos por foto con su gravedad) y **Plan y presupuesto** (acciones priorizadas, tabla de materiales y costo total en soles). Al final, el botón **«Descargar informe PDF para el ingeniero»**.
- **Qué hace la solución con la información:** **Avisa** el nivel de riesgo, **recomienda** qué reforzar y en qué orden, calcula **cuánto costaría** y **guía** la siguiente decisión: marca qué acciones requieren ingeniero y genera el informe para llevárselo.
- **Ejecución local (opcional):** Python 3.11 o superior.
  ```bash
  pip install -r requirements.txt
  cp .env.example .env            # completar GEMINI_API_KEY
  export $(grep -v '^#' .env | xargs)
  streamlit run app.py
  ```
  Variable obligatoria: `GEMINI_API_KEY` (clave gratuita de [Google AI Studio](https://aistudio.google.com/apikey)). Opcionales: `CASA_SEGURA_MODEL` (por defecto `gemini-3.8-flash`) y `CASA_SEGURA_MODEL_RESPALDO` (por defecto `gemini-3.5-flash-lite`). En Streamlit Cloud la clave se pone en **Settings → Secrets** como `GEMINI_API_KEY = "..."`.

## 3. Uso de IA — criterio C (15 puntos)

| Herramienta o modelo | Para qué se usa | Dónde corre |
|---|---|---|
| Gemini 3.8 Flash (Google), con visión; respaldo automático con Gemini 3.5 Flash-Lite si el primero está saturado o sin cupo | Analiza las fotos y las respuestas, detecta problemas estructurales, asigna el semáforo, arma el plan de refuerzo (eligiendo materiales de un catálogo) y redacta la explicación de maestro de obra | Parte de la solución: API de Gemini (Google AI Studio), llamada desde el servidor de Streamlit Cloud |
| Web Speech API del navegador | Lee en voz alta la explicación (voz en español) | Parte de la solución: en el celular o navegador del usuario |
| Claude (Claude Code) | Apoyo para escribir el código y el README durante el hackathon | Apoyo para construirla |

- **Flujos de automatización o agentes:** Cada revisión es un flujo automático de 3 pasos encadenados (`analisis.py`):
  1. **Análisis visual con IA:** Gemini recibe las fotos y las respuestas con una lista de chequeo basada en la Norma E.070 (Albañilería), la E.030 (Diseño Sismorresistente) y los errores típicos de autoconstrucción. Devuelve un diagnóstico **estructurado** (JSON validado con un esquema Pydantic): hallazgos por foto, semáforo, puntaje, plan y explicación.
  2. **Verificación por reglas:** reglas fijas en Python (adobe de 2 o más pisos, 3 o más pisos sin ingeniero, ladrillo pandereta portante, ladera o relleno, ampliaciones sin estudio) pueden **subir** el nivel de riesgo. La IA nunca puede bajar lo que marcan las reglas, y la app muestra cuándo una regla cambió el resultado.
  3. **Cálculo del presupuesto:** la IA solo elige materiales de un catálogo cerrado y sus cantidades; el precio lo calcula Python con `precios.csv`. Así la IA no inventa precios.
- **Cómo se verifica el resultado:** Cada hallazgo indica **en qué foto** se vio y por qué importa, para que la persona lo compruebe mirando su propia foto. Las alertas por reglas se muestran aparte con su motivo. El presupuesto muestra cada material, cantidad, precio unitario y subtotal, y los precios son editables en `precios.csv`. La IA declara en «Limitaciones» lo que no pudo ver (por ejemplo, cimientos o el interior de las columnas). Si las fotos no muestran la estructura, la app lo dice y pide otras.
- **Quién decide al final:** La familia. La app no ordena ni certifica nada: informa el riesgo, explica por qué y sugiere pasos. Las acciones que necesitan cálculo estructural se marcan «requiere ingeniero», y el PDF está pensado para llevarlo a un ingeniero civil colegiado, que es quien valida. El aviso «no reemplaza a un ingeniero» aparece en la app, en el audio y en el PDF.

## 4. Viabilidad — criterio D (10 puntos)

- **Costo de operación:** Para la demo y un piloto pequeño, **S/ 0**: se usa la capa gratuita de la API de Gemini (con límites de uso por minuto y por día), el hosting en Streamlit Community Cloud es gratuito y el audio corre en el navegador. Para escalar a miles de revisiones al mes se pasaría al plan de pago de Gemini Flash, que cuesta centavos de dólar por revisión (unos 7 000 tokens de entrada con 3 fotos y 2 500 de salida).
- **Límites:** No ve el interior de las columnas, la cantidad de fierro ni los cimientos, y depende de la calidad de las fotos. No calcula estructuras ni reemplaza un peritaje. En la capa gratuita, si hay muchas consultas seguidas, la IA puede pedir esperar un minuto. Los precios son referenciales de Lima y varían por zona. La IA puede equivocarse; por eso hay reglas fijas que actúan como piso de seguridad y la decisión queda en la persona.
- **Datos necesarios:** Para un uso real: precios de materiales actualizados por región (ferreterías o índices públicos), un set de fotos de viviendas evaluadas por ingenieros para medir la precisión del semáforo y, para un mapa de barrio, la ubicación aproximada que el usuario acepte compartir.
- **Qué falta para un piloto:**
  1. Validar 50 casos con ingenieros voluntarios (por ejemplo, de una universidad o del colegio profesional) y ajustar la lista de chequeo.
  2. Piloto con una municipalidad u ONG de vivienda en un distrito de ladera, enviando el informe por WhatsApp.
  3. Agregar el mapa de riesgo del barrio y la foto de «antes y después» para confirmar el refuerzo.

## 5. Componentes reutilizados y licencias

Todo el código de la app (`app.py`, `analisis.py`, `reporte_pdf.py`, `ejemplo.py`, `precios.csv`) se escribió durante el ConstruThon, el 5 de diciembre de 2026. Se usaron estas librerías abiertas:

| Componente | Origen y licencia | ¿Existía antes del 5 de diciembre? |
|---|---|---|
| Streamlit | https://github.com/streamlit/streamlit · Apache-2.0 | Sí |
| Google Gen AI SDK (google-genai) | https://github.com/googleapis/python-genai · Apache-2.0 | Sí |
| fpdf2 | https://github.com/py-pdf/fpdf2 · LGPL-3.0 | Sí |
| Pillow | https://github.com/python-pillow/Pillow · MIT-CMU (HPND) | Sí |
| Pydantic | https://github.com/pydantic/pydantic · MIT | Sí |
| pandas | https://github.com/pandas-dev/pandas · BSD-3-Clause | Sí |
| Plantilla de README y AGENTS.md | Proporcionados por AECODE para el ConstruThon | Sí |

## 6. Equipo

| Nombre | Rol |
|---|---|
| **PENDIENTE: _Nombre y apellido_** | _Qué hizo_ |
| **PENDIENTE: _Nombre y apellido_** | _Qué hizo_ |

## 7. Demo (opcional)

No aplica por ahora: se agregará el enlace al video si el equipo lo graba.
