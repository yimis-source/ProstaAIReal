# Evaluación heurística de la interfaz de Prosta-AI (RU-01, método alterno) · 29/11/2026

Fase C del Plan de Pruebas v1.2, tarea 1817 (RD-42). Responsables: Sergio Meneses (Diseñador) y Juan Riascos
(Analista, observador de usabilidad). Uso académico y no diagnóstico: solo el caso público `prostate_28` de MSD
Task05, con una cuenta de alias aleatorio.

| Dato | Valor |
|---|---|
| Fecha | 29/11/2026, pasada la una de la tarde |
| Versión evaluada | `v0.7-ciclo7` (código de `c51cfc6`) con la corrección del ícono (D-056); la verificación final, con D-058 a D-060 |
| Método | Las 10 heurísticas de Nielsen, escala de severidad de 0 a 4, sobre 25 capturas reales y el código de `frontend/src/` |
| Capturas | `tests/e2e/capturas_heuristica.mjs` en Chromium 159 a 1366×768 (la 25 a 1280×720), con el modelo real. Antes y después de las correcciones en `capturas/` |
| Por qué | Las sesiones con 5 estudiantes ajenos al proyecto no se hicieron. RU-01 se cierra con este método y la prueba interna de `usabilidad_2026-11-29.md` (RD-42) |

- Material: 25 capturas (Chromium a 1366×768; la 25 a 1280×720), `notas.json` y el código React de `frontend/src/` (páginas y componentes).
- Las capturas 01, 08, 10, 11, 12, 14, 15, 17, 19, 21 y 22 son de página completa. En ellas el aviso fijo y el botón «¿Necesitas ayuda?» aparecen donde quedan en la ventana, no al final de la página.
- La captura 24 es igual a la 23. La confirmación de borrado es un diálogo nativo del navegador (`window.confirm` en `MisEstudios.jsx`) y no sale en la captura. Se evaluó con el código.
- Escala de severidad: 0 no es problema, 1 cosmético, 2 menor, 3 mayor, 4 catastrófico.

Capturas: 01 inicio sin sesión · 02 página no encontrada · 03 «Cargar» sin sesión · 04 acceso · 05 alias no válido · 06 contraseña corta · 07 confirmación distinta · 08 pantalla tras ingresar (Cargar) · 09 Mis estudios vacío · 10 Cargar · 11 formato no admitido · 12 Cargar con archivos · 13 estado listo · 14 en proceso · 15 completado · 16 ROI 2D · 17 ROI 2D completa · 18 ROI oculta · 19 ROI 3D · 20 panel del asistente · 21 página del asistente · 22 pregunta de salud al asistente · 23 Mis estudios · 24 eliminar · 25 inicio a 1280×720.

## 1. Revisión por heurística

### H1. Visibilidad del estado del sistema

| Qué se revisó | Pantallas | Resultado |
|---|---|---|
| Indicador «API disponible · v0.7.0» en la cabecera | Todas | Cumple |
| Alias de la sesión visible en la cabecera | 08 a 25 | Cumple |
| Indicador de pasos Cargar → Procesar → Visualizar | 10 a 19 | Cumple con observaciones: en la 15 el estudio ya terminó y el paso 2 sigue como actual (HE-03) |
| Progreso del procesamiento: etapas, tiempos y aviso de actualización cada 2 s | 14, 15 | Cumple |
| Respuesta inmediata al validar: alias, contraseña, archivo | 05, 06, 07, 11, 12 | Cumple |
| Visibilidad del contenido principal a 1366×768 | 16, 17, 19 y otras | No cumple: el aviso fijo y el botón de ayuda tapan contenido (HE-01, HE-02) |
| Motivo de la redirección al acceso sin sesión | 03 | Cumple con observaciones (HE-04) |

### H2. Coincidencia entre el sistema y el mundo real

| Qué se revisó | Pantallas | Resultado |
|---|---|---|
| Idioma, tuteo y vocabulario de los botones y textos | Todas | Cumple |
| Explicación de ROI, Dice e IoU en lenguaje llano | 16, 17 | Cumple |
| Términos técnicos en la interfaz: «API», nombres de conjuntos de datos, «rejilla», «±» | Cabecera, 14, 17 | Cumple con observaciones (HE-14, HE-15) |
| Formatos de fecha y número (coma decimal, fecha local) | 15, 17, 23 | Cumple |

### H3. Control y libertad del usuario

| Qué se revisó | Pantallas | Resultado |
|---|---|---|
| «Cambiar alias» tras escribirlo | 06, 07 | Cumple |
| «Quitar» y «Cambiar archivo» antes de cargar | 11, 12 | Cumple |
| Confirmación antes de eliminar | 23, 24 y código | Cumple con observaciones (HE-13) |
| Volver atrás desde la ROI o desde Cargar (migas de pan) | 10, 16 | Cumple con observaciones (HE-07) |
| Cerrar el panel del asistente; «Nueva conversación» | 20, 21 | Cumple con observaciones: no se cierra con Escape (HE-12) |
| Salir de la página no encontrada | 02 | Cumple |

### H4. Consistencia y estándares

| Qué se revisó | Pantallas | Resultado |
|---|---|---|
| Menú, cabecera y estilo de botones iguales en todas las pantallas | Todas | Cumple |
| Nombres de los estados del estudio | 15, 23, 25 | No cumple: «completado» en minúscula y sin color en Mis estudios (HE-06) |
| Nombre del identificador del estudio | 23, 25 (código de Inicio) | Cumple con observaciones (HE-06) |
| Formatos aceptados según la pantalla | 09, 10 | No cumple: Mis estudios vacío dice «Solo archivos NIfTI» (HE-05) |
| Migas de pan | 01, 02, 13 a 15, 25 frente a 08 a 12, 16 a 23 | Cumple con observaciones (HE-07) |
| Diálogo de confirmación con el estilo de la aplicación | 24 y código | Cumple con observaciones (HE-13) |

### H5. Prevención de errores

| Qué se revisó | Pantallas | Resultado |
|---|---|---|
| Reglas de la contraseña antes de escribirla («al menos 8 caracteres») | 06, 07 | Cumple |
| Reglas del alias antes de escribirlo | 04, 05 | Cumple con observaciones (HE-09) |
| Comprobación del archivo antes de subirlo | 11, 12 | Cumple con observaciones: el botón «Cargar estudio» se activa con un archivo no admitido (HE-08) |
| Botón «Cargar estudio» deshabilitado sin imagen | 10 | Cumple |
| «Procesar» deshabilitado mientras hay un trabajo en curso | 14 | Cumple |
| «Eliminar» deshabilitado durante el procesamiento y con confirmación | Código de `MisEstudios.jsx` | Cumple |

### H6. Reconocer antes que recordar

| Qué se revisó | Pantallas | Resultado |
|---|---|---|
| Tarjetas 01-02-03 de Inicio con enlaces directos y estado | 01, 25 | Cumple |
| Código anónimo del estudio visible en estado, ROI y lista | 13 a 19, 23 | Cumple |
| Preguntas sugeridas en el asistente | 20, 21 | Cumple |
| Siguiente acción tras completar el procesamiento | 15 | No cumple: «Ver resultado» queda como botón secundario y bajo el pliegue (HE-03) |
| Acceso a la ROI desde Mis estudios | 23 | Cumple con observaciones (HE-10) |

### H7. Flexibilidad y eficiencia de uso

| Qué se revisó | Pantallas | Resultado |
|---|---|---|
| Arrastrar y soltar archivos además del botón | 10 (código de `Cargar.jsx`) | Cumple |
| Vuelta a la ruta pedida tras ingresar | 03, 08 (código de `RutaProtegida.jsx`) | Cumple |
| Control del corte y la opacidad con teclado (controles de rango nativos) | 17, 18 | Cumple |
| Vista 3D: rotación y zoom | 19 | Cumple con observaciones: solo ratón y sin restablecer (HE-11) |
| Atajos para pasar de la lista a la ROI | 23 | Cumple con observaciones (HE-10) |

### H8. Diseño estético y minimalista

| Qué se revisó | Pantallas | Resultado |
|---|---|---|
| Jerarquía visual, espacios y color | Todas | Cumple |
| Elementos fijos sobre el contenido a 1366×768 | 10 a 22, 25 | No cumple (HE-01, HE-02) |
| Repetición del aviso en la misma vista | 16, 19, 20, 21 | Cumple con observaciones (HE-16) |
| Extensión del panel «¿Qué estoy viendo?» | 17, 19 | Cumple con observaciones (HE-14) |

### H9. Ayudar a reconocer, diagnosticar y recuperarse de errores

| Qué se revisó | Pantallas | Resultado |
|---|---|---|
| Mensajes de error del acceso: claros, en rojo, junto al botón | 05, 06, 07 | Cumple |
| Archivo no admitido: marca en el archivo y mensaje con los formatos al enviar | 11 y `validacion.js` | Cumple |
| Etapa fallida con el nombre de la etapa y «Procesar de nuevo» | Código de `Estado.jsx` | Cumple |
| Página no encontrada con salida | 02 | Cumple |
| Rechazo de preguntas de salud por el asistente | 22 | Cumple con observaciones: se muestra con estilo de error (HE-17) |

### H10. Ayuda y documentación

| Qué se revisó | Pantallas | Resultado |
|---|---|---|
| Botón «¿Necesitas ayuda?» con panel contextual | 09 a 20 | Cumple (la posición del botón se trata en HE-01 y HE-02) |
| Página «Asistente» con preguntas por tema y qué hace y qué no hace | 21, 22 | Cumple |
| Textos de ayuda en cada campo de carga y en el visor 3D | 10, 19 | Cumple |
| Enlace al asistente desde Inicio | 01 | Cumple |

No se encontraron problemas propios de H10.

## 2. Hallazgos

| Id | Heurística | Pantallas | Descripción | Severidad | Recomendación |
|---|---|---|---|---|---|
| HE-01 | H1, H8 | 16, 17, 19, 20 | Se confirma el problema ya conocido. A 1366×768, en la pantalla de la ROI, el botón «¿Necesitas ayuda?» tapa el final de las líneas de «Qué muestra la ROI» y el aviso fijo tapa dos líneas de ese texto. La imagen empieza en y≈470: en la primera vista solo se ve la parte superior del corte y la ROI verde queda bajo el aviso o bajo el pliegue. «Mostrar ROI» y la opacidad quedan a y≈1225, siempre fuera de la primera vista. Al desplazarse todo se puede leer y usar. | 2 | Subir el visor: juntar «Vista 2D/3D» y «Descargar resultado» en una fila y limitar la altura del corte a la ventana. Reservar abajo el alto del aviso y del botón, o mover el botón de ayuda a la cabecera. |
| HE-02 | H8 | 01, 10, 11, 12, 14, 15, 21, 22, 25 | El aviso fijo y el botón de ayuda tapan contenido en otras pantallas a la altura inicial de la ventana. En la 10 el botón tapa «Cargar estudio». En la 12 el aviso tapa el nombre de la máscara y su «Quitar». En la 14 y la 15 tapa una etapa. En la 01 y la 25 tapa los enlaces de las tarjetas o el título «Últimos estudios». En la 22 tapa el campo de la pregunta mientras tiene el foco. El relleno inferior de la página (72 px) no cuenta el botón, que está a 84 px del borde. | 2 | Reservar el alto real de los dos elementos fijos al final de la página. Con un campo enfocado, desplazar para que quede visible encima del aviso. |
| HE-03 | H1, H6 | 15 | Con el estudio completado, el indicador sigue en «2 Procesar» sin marca. El botón principal es «Procesar», deshabilitado. La acción siguiente, «Ver resultado», es un botón secundario que queda a y≈968, bajo el pliegue a 1366×768. El mensaje «La región de interés está lista para revisar» no lleva enlace. Es el paso que cierra T3. | 2 | Con el estado completado, marcar el paso 2 como hecho, mostrar «Ver resultado» como botón principal junto al mensaje y ocultar o dejar en segundo plano «Procesar». |
| HE-04 | H1 | 03 | Sin sesión, «Cargar estudio» del menú lleva a la pantalla de acceso sin decir por qué. Tras ingresar sí vuelve a la ruta pedida. | 1 | Mostrar una nota en el acceso: «Ingresa para cargar un estudio». |
| HE-05 | H4 | 09, 10 | En Mis estudios vacío se lee «Solo archivos NIfTI de prueba, sin datos personales». La carga también acepta DICOM en .zip (10, 01). | 2 | Usar el mismo texto que en Cargar: «NIfTI o DICOM en .zip, sin datos personales». |
| HE-06 | H4 | 15, 23, 25 | En Mis estudios el estado sale en minúscula y en gris («completado»). En Estado e Inicio sale con mayúscula y punto de color («Completado»). La tabla de Inicio titula la columna «ID anónimo» y Mis estudios «Código anónimo». | 1 | Usar el componente de etiqueta de estado y el mismo nombre de columna en las dos tablas. |
| HE-07 | H3, H4 | 08 a 12, 16 a 19, 21 a 23 | Hay migas de pan en Inicio, Estado y la página no encontrada, pero no en Cargar, Mis estudios, ROI ni Asistente. Desde la ROI no hay enlace para volver al estado ni a la lista; solo el menú. | 1 | Añadir migas en todas las pantallas, sobre todo en la ROI: «Mis estudios / EST-0014 / ROI». |
| HE-08 | H5 | 11 | Con un archivo marcado «Formato no admitido», el botón «Cargar estudio» queda activo. El error se avisa al pulsarlo, antes de subir. | 1 | Deshabilitar el botón mientras haya un archivo con problema y decir junto a él qué falta. |
| HE-09 | H5 | 04, 05 | Las reglas del alias (3 a 30 caracteres, sin tildes, solo punto, guion o guion bajo) solo aparecen tras el error. El campo solo dice «Tu alias académico». | 1 | Mostrar las reglas como nota bajo el campo desde el principio. |
| HE-10 | H6, H7 | 23 | Mis estudios solo ofrece «Ver estado». Para ver la ROI de un estudio completado hay que pasar por Estado y bajar hasta «Ver resultado» (ver HE-03). | 1 | Añadir «Ver ROI» en las filas con estado completado. |
| HE-11 | H7 | 19 | La vista 3D solo se mueve con el ratón (arrastrar y rueda). No hay botones de zoom ni para volver a la vista inicial, y no responde al teclado (`Visor3D.jsx` no activa las teclas de los controles). | 1 | Añadir «Restablecer vista» y botones de zoom, o activar el control con teclado. |
| HE-12 | H3 | 20 | El panel «¿Necesitas ayuda?» se cierra solo con la «×». No responde a Escape y al abrirlo el foco no pasa al panel (código de `components/Asistente.jsx`). | 1 | Cerrar con Escape y llevar el foco al campo de la pregunta al abrir. |
| HE-13 | H4 | 24 (código) | La confirmación para eliminar es el diálogo nativo del navegador. El texto es claro («Se borran sus archivos y resultados y no se puede deshacer»), pero el aspecto no sigue el de la aplicación y los botones del navegador no dicen «Eliminar». | 1 | Usar un diálogo propio con los botones «Eliminar» y «Cancelar». |
| HE-14 | H2, H8 | 17, 19 | El panel «¿Qué estoy viendo?» es largo (unas 60 líneas) y usa términos técnicos: «Prostate158», «MSD Task05», «prostate_07», «0,8925 ± 0,0340», «rejilla». Para T4 basta con el Dice, que sí está arriba. | 1 | Dejar visibles los datos y «Qué muestra la ROI», y plegar «Límites que debes conocer» con una frase de resumen. |
| HE-15 | H2 | Todas | El indicador de la cabecera dice «API disponible · v0.7.0»; «API» es un término técnico para quien usa la aplicación. | 1 | Usar «Servicio disponible», con la versión en un texto secundario. |
| HE-16 | H8 | 16, 19, 20, 21 | El aviso sale dos veces en la ROI (bajo los pasos y en el pie) y tres con el panel de ayuda abierto (20). En la página del asistente sale dos veces. Ocupa espacio a 1366×768 y suma a HE-01. | 1 | Mantener el aviso de la ROI y el del pie. En el panel de ayuda dejar solo la frase propia («no respondo preguntas de salud»), porque el aviso del pie sigue visible. |
| HE-17 | H9 | 22 | La respuesta del asistente que rechaza una pregunta de salud sale en rojo, con el mismo estilo que un error. El texto es correcto, pero el color sugiere que la persona hizo algo mal. | 1 | Usar el estilo informativo (azul) para esa respuesta. |

## 3. Resumen

| Severidad | Hallazgos | Ids |
|---|---|---|
| 4 catastrófico | 0 | — |
| 3 mayor | 0 | — |
| 2 menor | 4 | HE-01, HE-02, HE-03, HE-05 |
| 1 cosmético | 13 | HE-04, HE-06 a HE-17 |
| Total | 17 | |

- Bloqueantes: ningún hallazgo tiene severidad 3 o 4. Ninguno impide T1 a T5: todo lo tapado se alcanza al desplazarse.
- Riesgos para las tareas:
  - T3: HE-03, porque «Ver resultado» queda bajo el pliegue y como botón secundario.
  - T4: HE-01, porque «Mostrar ROI» y la ROI no se ven sin desplazarse.
  - T2: HE-02, porque a 1366×768 el botón de ayuda tapa «Cargar estudio» antes de elegir archivos.
  - Si en la prueba con usuarios aparecen dudas o ayudas en esos pasos, conviene subir HE-01 y HE-03 a severidad 3.
- Aviso de uso académico: el texto «Resultado experimental con fines académicos. No es un diagnóstico ni sustituye la valoración de un profesional de la salud.» se ve en todas las pantallas de resultados.
  - En Estado (13 a 15) sale en el pie fijo.
  - En la ROI, 2D, 2D sin ROI y 3D (16 a 19), sale además en un recuadro bajo los pasos, en la primera vista.
  - En el panel de ayuda (20) y en la página del asistente (21, 22) sale dentro del recuadro propio del asistente.
  - Según la pantalla de la ROI, el .zip de descarga incluye una «imagen con el aviso»; no se abrió el .zip en esta revisión.
  - El aviso es visible en todas ellas. Lo que falla es lo contrario: el aviso fijo tapa contenido (HE-01, HE-02).

## 4. Correcciones y estado final

Los cuatro hallazgos de severidad 2 se registraron en el LOGD y se corrigieron el mismo día (Sergio,
`fix(frontend)`). Después se repitieron las capturas y el recorrido de los 4 navegadores a 3 resoluciones: 12 de 12
(`reports/compatibilidad/compatibilidad_2026-11-29_fase_c.md`).

| Hallazgo | Defecto | Corrección | Estado |
|---|---|---|---|
| HE-02 | D-058 | El botón «¿Necesitas ayuda?» va en la franja del aviso fijo, a su derecha, y el aviso le deja espacio; ya no tapa «Cargar estudio» ni el contenido de las tarjetas (`capturas/10_cargar_antes.png` y `_despues.png`) | Corregido |
| HE-01 | D-058 | El botón ya no tapa el texto del panel de la ROI. Queda que la imagen empieza hacia y≈470 y «Mostrar ROI» bajo el pliegue a 1366×768 (`capturas/16_roi_2d_*`) | Corregido en parte; lo que queda pasa a severidad 1, como recomendación |
| HE-03 | D-059 | Con el estudio completado, el indicador marca «Visualizar» y «Ver resultado» es el botón principal (`capturas/15_estado_completado_*`) | Corregido |
| HE-05 | D-060 | «Mis estudios» vacío dice «Solo archivos de prueba (NIfTI o DICOM en .zip), sin datos personales.» | Corregido |
| HE-04, HE-06 a HE-17 | — | Severidad 1 (cosméticos). Quedan como recomendaciones de mejora para una versión posterior | Recomendación |

**Resultado:** 0 hallazgos de severidad 3 o 4; los de severidad 2, corregidos (HE-01 en parte). Ninguno impide las
tareas T1 a T5, y el aviso de uso académico y no diagnóstico es visible en todas las pantallas de resultados.
