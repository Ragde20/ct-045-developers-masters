"""Caso de ejemplo precargado: sirve como respaldo en la demo si falla internet o la API."""
from analisis import Accion, Diagnostico, Hallazgo, ItemMaterial

RESPUESTAS_EJEMPLO = {
    "Número de pisos": 3,
    "Material principal": "Ladrillo (confinado con columnas y vigas)",
    "¿Participó un ingeniero?": "No",
    "Tipo de terreno": "Ladera / cerro",
    "¿Piensa agregar más pisos?": "Sí",
}

DIAGNOSTICO_EJEMPLO = Diagnostico(
    fotos_utiles=True,
    semaforo="rojo",
    puntaje_seguridad=32,
    resumen=(
        "Vivienda de 3 pisos en ladera, construida sin ingeniero. Se ven columnas delgadas en el tercer piso, "
        "fierro expuesto y oxidado en la columna de esquina y un muro del segundo piso sin viga de amarre. "
        "Tiene riesgo alto de daño grave en un sismo fuerte."
    ),
    hallazgos=[
        Hallazgo(foto=1, elemento="Columna de esquina, 3.er piso", problema="Fierro expuesto y oxidado en la base, concreto con cangrejeras",
                 gravedad="alta", por_que_importa="El óxido le quita fuerza al fierro y la columna puede fallar justo cuando más se necesita."),
        Hallazgo(foto=1, elemento="Columnas del 3.er piso", problema="Columnas de aprox. 15 cm de lado, más delgadas que las de abajo",
                 gravedad="alta", por_que_importa="Una columna delgada no puede amarrar bien los muros y se quiebra en el sismo."),
        Hallazgo(foto=2, elemento="Muro del 2.º piso", problema="Muro largo sin viga collar arriba y con fisura diagonal",
                 gravedad="media", por_que_importa="Una fisura en diagonal indica que el muro ya trabajó de más; sin viga puede volcarse."),
        Hallazgo(foto=3, elemento="Base de muros", problema="Humedad y salitre en el primer metro del muro",
                 gravedad="media", por_que_importa="El salitre come el ladrillo y el mortero, y debilita la base de la casa."),
    ],
    plan=[
        Accion(prioridad=1, titulo="No construir el 4.º piso y llamar a un ingeniero",
               que_hacer="Antes de echar otro techo, que un ingeniero revise columnas y cimientos. Con lo que hay, la casa ya está al límite.",
               materiales=[ItemMaterial(material_id="ingeniero", cantidad=1)], requiere_ingeniero=True),
        Accion(prioridad=2, titulo="Tratar el fierro oxidado de la columna de esquina",
               que_hacer="Picar el concreto suelto, limpiar el fierro con escobilla, aplicar anticorrosivo, poner puente epóxico y resanar con mortero 1:3.",
               materiales=[ItemMaterial(material_id="anticorrosivo", cantidad=1), ItemMaterial(material_id="epoxico", cantidad=2),
                           ItemMaterial(material_id="cemento", cantidad=3), ItemMaterial(material_id="arena_gruesa", cantidad=0.3),
                           ItemMaterial(material_id="maestro", cantidad=2), ItemMaterial(material_id="operario", cantidad=2)],
               requiere_ingeniero=False),
        Accion(prioridad=3, titulo="Encamisar las columnas delgadas del 3.er piso",
               que_hacer="Agrandar las columnas a 25 x 25 cm con fierro de 1/2\" y estribos de 1/4\", encofrar y vaciar concreto. Requiere diseño del ingeniero.",
               materiales=[ItemMaterial(material_id="fierro_12", cantidad=16), ItemMaterial(material_id="fierro_14", cantidad=12),
                           ItemMaterial(material_id="alambre", cantidad=5), ItemMaterial(material_id="cemento", cantidad=14),
                           ItemMaterial(material_id="arena_gruesa", cantidad=1), ItemMaterial(material_id="piedra", cantidad=1.2),
                           ItemMaterial(material_id="encofrado", cantidad=12), ItemMaterial(material_id="maestro", cantidad=6),
                           ItemMaterial(material_id="operario", cantidad=6)],
               requiere_ingeniero=True),
        Accion(prioridad=4, titulo="Reforzar el muro fisurado con malla",
               que_hacer="Picar el tarrajeo, fijar malla electrosoldada por ambas caras y tarrajear de nuevo con mortero de cemento.",
               materiales=[ItemMaterial(material_id="malla", cantidad=16), ItemMaterial(material_id="cemento", cantidad=8),
                           ItemMaterial(material_id="arena_gruesa", cantidad=0.8), ItemMaterial(material_id="maestro", cantidad=3),
                           ItemMaterial(material_id="operario", cantidad=3)],
               requiere_ingeniero=False),
        Accion(prioridad=5, titulo="Cortar la humedad en la base de los muros",
               que_hacer="Retirar el tarrajeo salitroso, dejar secar, aplicar impermeabilizante y volver a tarrajear.",
               materiales=[ItemMaterial(material_id="impermeabilizante", cantidad=3), ItemMaterial(material_id="cemento", cantidad=4),
                           ItemMaterial(material_id="maestro", cantidad=2)],
               requiere_ingeniero=False),
    ],
    explicacion_maestro=(
        "Mire vecino, le voy a hablar claro. Su casa tiene tres pisos y está en cerro, y eso ya pide que un ingeniero la haya visto. "
        "En la primera foto, la columna de la esquina tiene el fierro al aire y oxidado: ese fierro es como el hueso de la casa, "
        "y si se oxida, se debilita. Lo primero es limpiarlo, protegerlo y volver a cubrirlo con buen concreto. "
        "Las columnas del tercer piso son muy flacas, de unos quince centímetros; en un temblor fuerte esas se quiebran primero. "
        "Hay que engrosarlas, pero eso tiene que diseñarlo un ingeniero. El muro del segundo piso tiene una rajadura en diagonal: "
        "eso es señal de que ya sufrió, se refuerza con malla y tarrajeo. Y por favor, no levante el cuarto piso hasta que lo revisen. "
        "Esto es una orientación, no reemplaza la visita de un ingeniero colegiado. La decisión es suya, pero hágalo con información."
    ),
    limitaciones="No se ven los cimientos ni el interior de las columnas; no se puede confirmar la cantidad de fierro ni la calidad del concreto.",
)
