"""Base de conocimiento del asistente (CU06, RF-20 y RF-21).

Cada tema es una respuesta fija, escrita y revisada por el equipo: el motor por
reglas no genera texto, solo elige el tema. Describe las pantallas de CU01 a
CU05 tal como están construidas. Ningún tema tiene contenido clínico (RF-22);
la prueba `test_ningun_tema_pasa_el_filtro_clinico` lo comprueba.
"""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Tema:
    id: str
    sugerencia: str          # pregunta modelo: se ofrece como sugerencia y debe llevar a este tema
    frases: tuple[str, ...]  # formas de preguntar por el tema
    respuesta: str
    relacionados: tuple[str, ...] = field(default_factory=tuple)


TEMAS: tuple[Tema, ...] = (
    Tema(
        id="saludo",
        sugerencia="¿Qué puedes hacer?",
        frases=("hola", "buenas", "buenos dias", "buenas tardes", "que puedes hacer", "quien eres",
                "para que sirve el asistente", "en que me ayudas", "ayuda"),
        respuesta=(
            "Hola. Soy el asistente de orientación de Prosta-AI. Te explico cómo usar cada pantalla: "
            "acceder, cargar un estudio, procesarlo, ver la ROI y consultar «Mis estudios». "
            "Solo oriento: no cambio tus datos ni tomo decisiones por ti, y todo lo que te digo "
            "lo puedes comprobar en la propia pantalla."
        ),
        relacionados=("flujo", "cargar", "metricas"),
    ),
    Tema(
        id="que_es",
        sugerencia="¿Qué es Prosta-AI?",
        frases=("que es prosta ai", "para que sirve prosta ai", "para que sirve la aplicacion",
                "que hace la aplicacion", "que es esta aplicacion", "objetivo de la aplicacion"),
        respuesta=(
            "Prosta-AI es una aplicación web académica para explorar la segmentación automática de la "
            "próstata en resonancias magnéticas públicas y de prueba. Un modelo propone una región de "
            "interés (ROI) sobre los cortes del estudio y, si cargas una máscara de referencia, la "
            "compara con ella mediante Dice e IoU. Es un ejercicio de laboratorio."
        ),
        relacionados=("flujo", "roi_que_es", "limitaciones"),
    ),
    Tema(
        id="flujo",
        sugerencia="¿Cómo funciona la aplicación?",
        frases=("como funciona", "como funciona la aplicacion", "como se usa la aplicacion",
                "que hago primero", "por donde empiezo", "primeros pasos", "paso a paso", "flujo completo",
                "como empiezo", "estoy perdido"),
        respuesta=(
            "El flujo tiene tres pasos, los mismos que ves arriba en cada pantalla:\n"
            "1. Cargar: en «Cargar estudio» eliges la imagen T2 (y, si quieres, su máscara de "
            "referencia) y pulsas «Cargar estudio». Recibe un código anónimo como EST-0001.\n"
            "2. Procesar: en la pantalla de estado pulsas «Procesar» y sigues las cinco etapas.\n"
            "3. Visualizar: con «Ver resultado» comparas los cortes con la ROI superpuesta y ves Dice "
            "e IoU si hay referencia.\n"
            "Todos tus estudios quedan en «Mis estudios»."
        ),
        relacionados=("cargar", "procesar", "ver_roi"),
    ),
    Tema(
        id="acceso",
        sugerencia="¿Cómo accedo por primera vez?",
        frases=("como accedo", "como entro", "como ingreso", "primer acceso", "acceder por primera vez",
                "crear cuenta", "registrarme", "alias", "contrasena", "olvide la contrasena",
                "como inicio sesion", "pantalla de acceso"),
        respuesta=(
            "En «Acceso» escribes tu alias académico y pulsas «Continuar». Si el alias es nuevo, eliges "
            "una contraseña de al menos 8 caracteres y la confirmas («Acceder por primera vez»). Si ya "
            "existe, escribes tu contraseña y pulsas «Acceder». Con «Cambiar alias» vuelves al primer paso. "
            "Usa un alias que no sea tu nombre real. La sesión dura unas horas y se borra al cerrar la pestaña."
        ),
        relacionados=("cerrar_sesion", "mensajes_api", "flujo"),
    ),
    Tema(
        id="cerrar_sesion",
        sugerencia="¿Cómo cierro sesión?",
        frases=("cerrar sesion", "como salgo", "salir de la aplicacion", "desconectarme",
                "mi sesion termino", "sesion vencida"),
        respuesta=(
            "Pulsa «Cerrar sesión» junto a tu alias, arriba a la derecha. Si la sesión vence, la "
            "aplicación te lleva a «Acceso» con el mensaje «Tu sesión terminó. Vuelve a ingresar.»; "
            "tus estudios siguen guardados y los verás al volver a entrar con el mismo alias."
        ),
        relacionados=("acceso", "mis_estudios"),
    ),
    Tema(
        id="cargar",
        sugerencia="¿Cómo cargo un estudio?",
        frases=("como cargo un estudio", "cargar estudio", "subir estudio", "subir archivo", "subir imagen",
                "cargar archivo", "como subo", "seleccionar archivo", "imagen t2", "cargar nifti",
                "cargar dicom", "zip"),
        respuesta=(
            "En «Cargar estudio»:\n"
            "1. En «Imagen T2» pulsa «Seleccionar archivo» y elige un NIfTI (.nii o .nii.gz) o una "
            "serie DICOM comprimida en un .zip.\n"
            "2. Opcional: en «Máscara de referencia» añade la segmentación manual del mismo estudio "
            "para obtener Dice e IoU.\n"
            "3. Pulsa «Cargar estudio». Si todo está bien verás «El estudio se cargó y está listo para "
            "procesar» y el enlace «Ver estado».\n"
            "Usa solo archivos de prueba sin datos personales: la aplicación elimina los metadatos de "
            "texto o rechaza el archivo."
        ),
        relacionados=("formatos", "mascara_referencia", "procesar"),
    ),
    Tema(
        id="formatos",
        sugerencia="¿Qué formatos y tamaños se aceptan?",
        frases=("que formatos", "formatos aceptados", "formato admitido", "que archivos acepta",
                "tamano maximo", "cuanto puede pesar", "limite de tamano", "nii gz", "extension"),
        respuesta=(
            "Se aceptan volúmenes NIfTI (.nii o .nii.gz) y series DICOM en un único .zip. "
            "Cada archivo puede pesar hasta 50 MB y el estudio completo (imagen y máscara) hasta 150 MB. "
            "Si el archivo supera el límite verás «Supera 50 MB» y no se envía."
        ),
        relacionados=("cargar", "rechazo_carga"),
    ),
    Tema(
        id="rechazo_carga",
        sugerencia="¿Por qué me rechazó el archivo?",
        frases=("archivo rechazado", "no me deja cargar", "rechazo el archivo", "formato no admitido",
                "archivo danado", "no es un nifti valido", "archivo vacio", "no se pudo guardar",
                "no compatible", "estudio no compatible", "error al cargar"),
        respuesta=(
            "Los rechazos al cargar muestran el motivo tal cual:\n"
            "- «Formato no admitido»: la extensión no es .nii, .nii.gz o .zip de DICOM.\n"
            "- «El archivo está dañado o no es un NIfTI válido» o «El archivo está vacío»: vuelve a "
            "exportarlo o prueba con otro.\n"
            "- «Supera 50 MB»: el archivo pasa el límite.\n"
            "- «El estudio no es compatible y no se puede procesar»: el control de calidad no lo admitió "
            "(por ejemplo, no es un volumen 3D); carga otro estudio.\n"
            "Nada queda guardado de un archivo rechazado."
        ),
        relacionados=("formatos", "mensajes_api", "cargar"),
    ),
    Tema(
        id="mascara_referencia",
        sugerencia="¿Para qué sirve la máscara de referencia?",
        frases=("mascara de referencia", "que es la mascara de referencia", "para que la referencia",
                "segmentacion manual", "sin mascara de referencia", "es obligatoria la mascara"),
        respuesta=(
            "La máscara de referencia es una segmentación hecha a mano del mismo estudio, como las que "
            "traen los conjuntos de datos públicos. Es opcional. Si la cargas, la etapa de evaluación "
            "calcula Dice e IoU comparándola con la ROI del modelo; si no, esos valores quedan vacíos "
            "y el resto funciona igual."
        ),
        relacionados=("metricas", "cargar"),
    ),
    Tema(
        id="procesar",
        sugerencia="¿Cómo proceso un estudio?",
        frases=("como proceso", "procesar estudio", "boton procesar", "iniciar procesamiento",
                "cuanto tarda", "en cola", "pantalla de estado", "estado del procesamiento",
                "ver estado", "se actualiza sola"),
        respuesta=(
            "En la pantalla «Estado del procesamiento» del estudio pulsa «Procesar». El trabajo entra "
            "«En cola» y luego avanza por las cinco etapas; la pantalla se actualiza sola, no hace "
            "falta recargarla. Suele tardar entre unos segundos y pocos minutos. Cuando termina, aparece "
            "«Ver resultado»."
        ),
        relacionados=("etapas", "procesar_de_nuevo", "ver_roi"),
    ),
    Tema(
        id="etapas",
        sugerencia="¿Qué son las cinco etapas?",
        frases=("cinco etapas", "que son las etapas", "control de calidad", "preparacion", "etapa segmentacion",
                "etapa evaluacion", "etapa roi", "que hace cada etapa"),
        respuesta=(
            "Las etapas van en este orden:\n"
            "1. Control de calidad: revisa que el volumen esté íntegro y sin metadatos de texto.\n"
            "2. Preparación: aplica las mismas transformaciones con las que se entrenó el modelo.\n"
            "3. Segmentación: el modelo propone la máscara 3D.\n"
            "4. ROI: lleva esa máscara a la rejilla de la imagen original.\n"
            "5. Evaluación: calcula Dice e IoU si hay máscara de referencia.\n"
            "Cada una pasa por pendiente, en proceso y completado o fallido."
        ),
        relacionados=("procesar", "error_proceso"),
    ),
    Tema(
        id="procesar_de_nuevo",
        sugerencia="¿Cómo vuelvo a procesar un estudio?",
        frases=("volver a procesar", "procesar de nuevo", "reprocesar", "repetir el procesamiento",
                "otra vez", "ya tiene un procesamiento pendiente"),
        respuesta=(
            "Si el último procesamiento quedó fallido, en la pantalla de estado el botón cambia a "
            "«Procesar de nuevo»: púlsalo y se crea un trabajo nuevo con las cinco etapas en pendiente. "
            "Mientras haya uno pendiente o en curso no se puede lanzar otro: la API responde «El estudio "
            "ya tiene un procesamiento pendiente o en curso.». Los trabajos anteriores no se borran."
        ),
        relacionados=("error_proceso", "procesar"),
    ),
    Tema(
        id="error_proceso",
        sugerencia="¿Qué hago si el procesamiento falla?",
        frases=("fallo el procesamiento", "procesamiento fallido", "etapa fallida", "no se pudo completar",
                "error en el procesamiento", "se interrumpio", "se quedo en proceso", "por que fallo"),
        respuesta=(
            "Si una etapa falla, la pantalla muestra «El procesamiento no se pudo completar.», marca la "
            "etapa fallida y su mensaje; las siguientes quedan en pendiente. Lee el mensaje: si habla del "
            "archivo, carga otro estudio; si dice «El procesamiento se interrumpió» o es un error "
            "inesperado, pulsa «Procesar de nuevo». Si vuelve a fallar, avisa al equipo con el código "
            "del estudio."
        ),
        relacionados=("procesar_de_nuevo", "mensajes_api"),
    ),
    Tema(
        id="ver_roi",
        sugerencia="¿Cómo veo la ROI?",
        frases=("como veo la roi", "ver resultado", "ver la roi", "donde veo el resultado", "visor",
                "cambiar de corte", "mover el corte", "deslizador", "vista 2d", "ver cortes", "zoom"),
        respuesta=(
            "Con «Ver resultado» se abre «Región de interés (ROI)». En la vista 2D ves un corte axial "
            "con la ROI superpuesta; muévete entre cortes con el deslizador (el contador indica el corte "
            "actual y el total). Arriba están el código del estudio, Dice, IoU, el tiempo y el modelo "
            "usado. Si tu pantalla ofrece la vista 3D, ahí ves la ROI completa como volumen."
        ),
        relacionados=("vista_3d", "mostrar_mascara", "metricas"),
    ),
    Tema(
        id="vista_3d",
        sugerencia="¿Cómo veo la ROI en 3D?",
        frases=("vista 3d", "ver en 3d", "tres dimensiones", "girar", "rotar", "volumen 3d", "modelo 3d"),
        respuesta=(
            "En la pantalla de la ROI, cambia a la vista 3D: la ROI se muestra como un volumen que puedes "
            "girar arrastrando y acercar con la rueda del ratón. La vista 2D muestra el mismo resultado "
            "corte a corte. Ninguna de las dos cambia el resultado: solo cambia cómo lo ves."
        ),
        relacionados=("ver_roi", "mostrar_mascara"),
    ),
    Tema(
        id="mostrar_mascara",
        sugerencia="¿Cómo oculto o muestro la máscara?",
        frases=("ocultar la mascara", "mostrar la mascara", "mostrar roi", "ocultar roi", "quitar la roi",
                "ver sin la roi", "comparar con la original", "imagen original", "casilla mostrar"),
        respuesta=(
            "En el visor, la casilla «Mostrar ROI» pone o quita la capa de la máscara sobre el corte. "
            "Desmárcala para ver la imagen original y márcala para ver la ROI encima; así comparas las "
            "dos en el mismo corte."
        ),
        relacionados=("ver_roi", "roi_que_es"),
    ),
    Tema(
        id="roi_que_es",
        sugerencia="¿Qué es la ROI?",
        frases=("que es la roi", "region de interes", "que es la segmentacion", "que significa roi",
                "que es la mascara", "que muestra la roi", "color de la roi"),
        respuesta=(
            "La ROI (región de interés) es la zona que el modelo marca como próstata en cada corte: una "
            "máscara que se dibuja encima de la imagen. Es una salida experimental de un modelo académico: "
            "puede equivocarse en los bordes o en cortes completos, por eso puedes ocultarla y compararla "
            "con la imagen original."
        ),
        relacionados=("metricas", "mostrar_mascara", "limitaciones"),
    ),
    Tema(
        id="metricas",
        sugerencia="¿Qué significan Dice e IoU?",
        frases=("que es dice", "que es iou", "que significa dice", "que significan dice e iou", "metricas",
                "dice bajo", "dice alto", "dice vacio", "dice nulo", "valor de dice", "jaccard",
                "por que no tengo dice", "diferencia entre dice e iou"),
        respuesta=(
            "Dice e IoU miden cuánto se superpone la ROI del modelo con tu máscara de referencia, de 0 "
            "(nada en común) a 1 (idénticas). Dice = 2·|A∩B| / (|A|+|B|); IoU = |A∩B| / |A∪B|, y siempre "
            "es menor o igual que Dice. Límites: solo existen si cargaste máscara de referencia (si no, "
            "salen vacíos); dependen de la calidad de esa referencia; un valor alto puede esconder errores "
            "en algunos cortes. Miden coincidencia entre dos máscaras y nada más."
        ),
        relacionados=("mascara_referencia", "roi_que_es", "limitaciones"),
    ),
    Tema(
        id="mis_estudios",
        sugerencia="¿Dónde veo mis estudios anteriores?",
        frases=("mis estudios", "historial", "estudios anteriores", "donde estan mis estudios",
                "lista de estudios", "aun no hay estudios", "codigo anonimo", "ver mis cargas"),
        respuesta=(
            "En «Mis estudios» ves tus estudios del más reciente al más antiguo, con código anónimo, "
            "formato, fecha de carga, estado y Dice e IoU del último procesamiento. «Ver estado» te lleva "
            "a la pantalla de estado y «Ver resultado» a la ROI. Solo ves tus propios estudios. Si no "
            "tienes ninguno verás «Aún no hay estudios»."
        ),
        relacionados=("cargar", "procesar"),
    ),
    Tema(
        id="mensajes_api",
        sugerencia="¿Qué significan los mensajes de error?",
        frases=("mensaje de error", "que significa este error", "no hay conexion con la api",
                "sesion no valida", "recurso no encontrado", "estudio no encontrado", "trabajo no encontrado",
                "datos no validos", "error inesperado", "api desconectada", "codigo 404", "codigo 422"),
        respuesta=(
            "Mensajes frecuentes de la API:\n"
            "- «No hay conexión con la API»: el servidor no está en ejecución; el indicador de arriba lo "
            "muestra en rojo.\n"
            "- «Sesión no válida o vencida» (401): vuelve a ingresar.\n"
            "- «Estudio no encontrado» o «Trabajo no encontrado» (404): no existe o no es tuyo.\n"
            "- «El trabajo no tiene resultado disponible» (404): aún no terminó de procesarse.\n"
            "- «El estudio ya tiene un procesamiento pendiente o en curso» (409): espera a que termine.\n"
            "- «Datos no válidos» (422): revisa los campos marcados.\n"
            "- «Ocurrió un error inesperado» (500): inténtalo más tarde."
        ),
        relacionados=("rechazo_carga", "error_proceso"),
    ),
    Tema(
        id="privacidad",
        sugerencia="¿Quién puede ver mis estudios?",
        frases=("privacidad", "quien ve mis estudios", "datos personales", "son privados", "anonimo",
                "se guardan mis archivos", "otros usuarios"),
        respuesta=(
            "Cada usuario solo ve sus propios estudios y trabajos; uno ajeno se trata como inexistente. "
            "Los estudios reciben un código anónimo, los metadatos de texto se eliminan al cargar y los "
            "archivos se guardan en un almacenamiento privado del servidor. Carga solo datos públicos o "
            "de prueba."
        ),
        relacionados=("mis_estudios", "cargar"),
    ),
    Tema(
        id="limitaciones",
        sugerencia="¿Qué límites tiene la aplicación?",
        frases=("limitaciones", "limites de la aplicacion", "es confiable", "es precisa", "puedo confiar",
                "que no hace la aplicacion", "se puede equivocar"),
        respuesta=(
            "Prosta-AI es un prototipo académico: el modelo se entrenó con pocos datos públicos, puede "
            "fallar con estudios distintos a los de entrenamiento y su ROI no está validada fuera del "
            "laboratorio. Las métricas solo comparan dos máscaras. Úsala para aprender sobre segmentación, "
            "no para tomar decisiones sobre personas."
        ),
        relacionados=("metricas", "roi_que_es"),
    ),
    Tema(
        id="asistente",
        sugerencia="¿Qué puede hacer este asistente?",
        frases=("que puede hacer este asistente", "que puede hacer el asistente", "que hace el asistente",
                "que no hace el asistente", "que no puede hacer el asistente", "alcance del asistente",
                "limites del asistente", "el asistente toma decisiones", "el asistente cambia mis datos",
                "de donde salen las respuestas del asistente", "puedo confiar en el asistente"),
        respuesta=(
            "Este asistente orienta sobre el uso de Prosta-AI: qué hace cada pantalla, cómo cargar y "
            "procesar un estudio, cómo leer las etapas y qué significan Dice e IoU como medidas de "
            "solapamiento. Si abres la conversación desde un trabajo, usa su estado y sus métricas.\n"
            "Lo que no hace: no responde preguntas clínicas (las rechaza), no opina sobre las imágenes "
            "ni sobre la ROI, no toma decisiones por ti y no cambia ni borra tus datos.\n"
            "Sus respuestas salen de una guía escrita por el equipo (o de un modelo local que parte de "
            "ella) y pueden tener errores: compruébalas en la pantalla."
        ),
        relacionados=("flujo", "limitaciones", "privacidad"),
    ),
)

POR_ID: dict[str, Tema] = {t.id: t for t in TEMAS}

# Pantallas que envía la interfaz (según la ruta) y el tema que las describe
PANTALLAS: dict[str, tuple[str, str]] = {
    "inicio": ("Inicio", "flujo"),
    "acceso": ("Acceso", "acceso"),
    "cargar": ("Cargar estudio", "cargar"),
    "estudios": ("Mis estudios", "mis_estudios"),
    "estado": ("Estado del procesamiento", "procesar"),
    "roi": ("Región de interés (ROI)", "ver_roi"),
    "asistente": ("Asistente", "asistente"),
}

SUGERENCIAS_BASE = ("flujo", "cargar", "metricas")
