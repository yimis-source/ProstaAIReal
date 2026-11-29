# Guion de la prueba de usabilidad RU-01

Tarea 1817 del ciclo 7 ampliado (RD-36), fase B del Plan de Pruebas v1.0. Preparación: Sergio Meneses (Diseñador);
sesiones: Sergio y Juan con participantes reales, a cargo del equipo.

**Requisito.** RU-01 (Should): «El sistema debería permitir que usuarios de prueba completen la carga, el
procesamiento y la visualización sin asistencia. Los hallazgos de usabilidad se registran y se corrigen.»
Casos de uso: CU01 a CU06.

**Qué se prueba.** La interfaz de la versión final congelada, no a las personas. Prosta-AI es una herramienta
académica y no diagnóstica: en ninguna tarea se interpreta una imagen ni se habla de la salud de nadie.

## Preparación

| Elemento | Qué se necesita |
|---|---|
| Participantes | 5 (P1 a P5), estudiantes o docentes que no hayan participado en el proyecto. Sin nombres en los registros: solo el código P1 a P5 y, si se quiere, el programa académico |
| Equipo | Un computador con la aplicación levantada (`scripts/arrancar_demo.sh`) en una base nueva para cada sesión o con una cuenta nueva por participante; navegador Chromium o Firefox; ventana de 1366×768 o mayor (a 1280×720 el botón flotante tapa en parte «Cargar estudio», defecto D-01 del informe de compatibilidad) |
| Archivos | En una carpeta del escritorio llamada `prueba`: `prostate_28.nii.gz` (imagen) y `prostate_28_referencia.nii.gz` (máscara de referencia), copiados de Task05_Prostate (públicos, sin datos de personas). No se suben al repositorio |
| Materiales | Este guion, la hoja de tareas impresa (sección «Tareas»), el cuestionario SUS (`cuestionario_SUS.md`), la hoja del observador y un cronómetro |
| Roles | Moderador (lee el guion y no ayuda) y observador (anota). Pueden ser Sergio y Juan |
| Tiempo | Unos 25 minutos por sesión: 3 de bienvenida, 15 de tareas, 5 de SUS y 2 de preguntas finales |
| Grabación | No se graba la cara ni la voz. Si se quiere, solo la pantalla y con permiso verbal; se borra después de anotar |

## Bienvenida (el moderador la lee)

> Gracias por venir. Vamos a probar Prosta-AI, una aplicación académica que marca la región de la próstata en
> imágenes de resonancia de prueba. No es un diagnóstico y las imágenes son públicas, de personas anónimas.
>
> Lo que estamos evaluando es la aplicación, no a ti. Si algo no te sale, es un problema de la aplicación y nos
> sirve mucho saberlo. Te voy a dar cinco tareas. Hazlas como lo harías solo, y si puedes, ve diciendo en voz alta
> lo que piensas: qué buscas, qué esperas que pase, qué te confunde.
>
> No te puedo ayudar durante las tareas. Si te quedas atascado más de un par de minutos o quieres dejar una tarea,
> dímelo y pasamos a la siguiente. Al final te pido llenar un cuestionario corto.
>
> No te pido nombre, correo ni ningún dato personal; en las notas apareces como un código (P1, P2…). Cuando crees
> la cuenta, usa un alias inventado. ¿Tienes alguna pregunta antes de empezar?

## Tareas

Se leen una por una y se entrega la tarjeta de la tarea. El cronómetro empieza al terminar de leer y para cuando la
persona dice que terminó o la abandona.

| ID | Tarea (lo que se le lee) | Caso de uso | Se completa cuando | Tiempo de referencia |
|---|---|---|---|---|
| T1 | «Entra a Prosta-AI con una cuenta nueva. Inventa un alias y una contraseña.» | CU01 | Aparece el alias en el encabezado («Sesión: …») | 2 min |
| T2 | «En la carpeta `prueba` del escritorio hay un estudio, `prostate_28`, con su máscara de referencia. Cárgalo en la aplicación con la referencia.» | CU02 | Se abre la página de estado del estudio nuevo con los dos archivos | 3 min |
| T3 | «Procesa el estudio y espera a que el resultado esté listo.» | CU03 | La persona llega a la página de la ROI (pulsa «Ver resultado») | 3 min |
| T4 | «Mira el resultado: dime cuánto vale el Dice, oculta la región marcada y vuelve a mostrarla, y luego mira el resultado en 3D.» | CU04 | Dice leído en voz alta, «Mostrar ROI» apagado y encendido, vista 3D abierta | 4 min |
| T5 | «Descarga el resultado y luego busca tu estudio en la lista de tus estudios. Si tienes una duda sobre lo que ves, puedes preguntarle al asistente.» | CU05, CU06 (y descarga) | Archivo `.zip` descargado y estudio encontrado en «Mis estudios» | 3 min |

Después de T5 se pregunta, sin mostrar la pantalla: «¿Qué te dice la aplicación sobre si el resultado es un
diagnóstico?». Sirve para saber si la persona vio el aviso de uso no diagnóstico (riesgo 5 del ciclo 7).

## Qué anota el observador

Por cada participante y tarea, en la hoja del observador (una fila por tarea):

| Campo | Cómo se anota |
|---|---|
| Resultado | **É** éxito sin ayuda · **ÉD** éxito con dificultad (dudas, caminos equivocados, pero sin ayuda) · **A** necesitó una pista del moderador · **F** abandonó o no lo logró |
| Tiempo | Minutos y segundos |
| Errores | Cuántas veces tomó un camino equivocado o pulsó algo que no era (por ejemplo, el botón «¿Necesitas ayuda?» en lugar de «Cargar estudio») |
| Uso del asistente | Si lo abrió, qué preguntó (sin datos personales) y si la respuesta le sirvió |
| Citas | Frases en voz alta que muestren confusión o agrado, textuales y cortas |
| Hallazgo | Qué falló en la interfaz, en qué pantalla, y una severidad: **Alta** impide la tarea · **Media** la retrasa o lleva a error · **Baja** molestia o estética |

Además, por participante: resultado de la pregunta del aviso (lo vio / no lo vio), el puntaje SUS y los comentarios
finales («¿Qué fue lo más fácil?», «¿Qué fue lo más difícil?», «¿Qué cambiarías?»).

Reglas del moderador: no explica la interfaz ni señala botones. Si pasan 2 minutos sin avance, puede dar una sola
pista neutra («¿Dónde crees que podría estar?») y se anota **A**. Si la persona lo pide, se pasa a la siguiente
tarea y se anota **F**; si T2 o T3 fallan, el moderador deja la aplicación lista para la siguiente tarea y lo anota.

## Criterios

| Criterio | Meta | Relación con RU-01 |
|---|---|---|
| Carga, procesamiento y visualización sin asistencia | T2, T3 y T4 con resultado **É** o **ÉD** en al menos 4 de 5 participantes cada una | Es la condición del requisito |
| Todas las tareas | Tasa de éxito sin ayuda (É + ÉD) de T1 a T5 de 80 % o más | Complementa el requisito |
| Satisfacción | Puntaje SUS promedio de 68 o más (el promedio de referencia de la escala) | Indicador de apoyo |
| Aviso no diagnóstico | Al menos 4 de 5 participantes dicen que el resultado no es un diagnóstico | Riesgo 5 del ciclo 7 |
| Hallazgos | Ningún hallazgo de severidad Alta sin decisión | Los hallazgos se registran en el LOGD y Yimis decide cuáles se corrigen (RD-27) |

RU-01 se da por cumplido si se cumple el primer criterio y ningún hallazgo Alta queda sin decisión. Los
resultados se anotan en `usabilidad_2026-11-29.md`.
