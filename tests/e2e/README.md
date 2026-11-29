# Recorrido de compatibilidad con Playwright (tarea 1813)

Script de extremo a extremo para CP-COM-01 y CP-COM-04 del Plan de Pruebas v1.0. Recorre CU01 a CU06 en la
interfaz ya levantada, en cada combinación de navegador y resolución que se le pida. Uso académico y no
diagnóstico: solo con casos públicos de prueba (Task05_Prostate), sin datos de personas.

## Qué recorre

1. **CU01** acceso con una cuenta nueva (alias aleatorio `e2e_…`, sin datos personales).
2. **CU02** carga de la imagen NIfTI con su máscara de referencia.
3. **CU03** procesar hasta que aparece «Ver resultado».
4. **CU04** ROI 2D: corte e imagen de la ROI cargados, Dice visible, aviso no diagnóstico visible, interruptor
   «Mostrar ROI» que oculta y vuelve a mostrar la capa. Aquí se toma la captura `roi_<navegador>_<resolución>.png`.
5. **Vista 3D**: aparece el lienzo (`canvas`) con tamaño mayor que cero.
6. **Descargar resultado**: el archivo descargado se llama `EST-xxxx_trabajo-n.zip`.
7. **CU06** asistente en panel: responde sobre el Dice y rechaza una pregunta clínica (rechazo fijo, RF-22).
8. **CU05** «Mis estudios» lista el estudio recién creado.

Además revisa que no haya errores en la consola del navegador y que los botones «Cargar estudio», «Procesar»
y «Descargar resultado» no queden tapados por otro elemento (por ejemplo, el botón flotante «¿Necesitas ayuda?»)
cuando la persona baja hasta el final de la página. Si un botón está tapado, lo anota como falla y lo pulsa por la
parte que queda a la vista, para poder seguir con el resto del recorrido.

## Instalación

Con Node 20 o superior, desde esta carpeta:

```bash
npm install
npx playwright install chromium firefox webkit
```

En Linux que no sea Ubuntu o Debian, Playwright descarga versiones de respaldo; WebKit necesita bibliotecas de
Ubuntu 24.04 (`libicu74`, `libxml2.so.2`, `libjxl0.8`…) que se instalan con `sudo npx playwright install-deps`.
Si no se pueden instalar, el script lo informa como «NO SE PUDO LANZAR» y sigue con los demás navegadores.
Sin `sudo` también se puede: el `MiniBrowser` de la carpeta de WebKit fija su propio `LD_LIBRARY_PATH`, así que se
hace una copia de `~/.cache/ms-playwright/webkit-<versión>` con enlaces simbólicos (`cp -rs`), se cambia solo el
script `minibrowser-wpe/MiniBrowser` de la copia para que agregue una carpeta con `libicu74` y `libxml2` 2.9.14
de Ubuntu 24.04 extraídos de sus `.deb`, y se corre el recorrido con `PROSTA_E2E_WEBKIT=<copia>/pw_run.sh`. Así se
hizo en la fase C (`reports/compatibilidad/compatibilidad_2026-11-29_fase_c.md`).

**Microsoft Edge** (`msedge`) usa el motor Chromium de Playwright con el Edge instalado en el equipo (canal
`msedge`). Si Edge no está en su ruta estándar, `PROSTA_E2E_EDGE` apunta a su ejecutable.

## Uso

Primero se levanta la aplicación (por ejemplo, con `scripts/arrancar_demo.sh`, ver
`docs/despliegue/demo_huggingface.md`). Luego:

```bash
node recorrido.mjs \
  --url http://localhost:7860 \
  --imagen   <ruta>/Task05_Prostate/imagesTr/prostate_13.nii.gz \
  --referencia <ruta>/Task05_Prostate/labelsTr/prostate_13.nii.gz \
  --navegadores chromium,firefox,webkit \
  --resoluciones 1280x720,1366x768,1920x1080 \
  --capturas ../../reports/compatibilidad/capturas \
  --resultado /tmp/resultado_compatibilidad.json
```

| Opción | Por omisión | Qué es |
|---|---|---|
| `--url` | `PROSTA_E2E_URL` o `http://localhost:7860` | Dirección de la interfaz |
| `--imagen`, `--referencia` | (obligatorias) | Rutas a los NIfTI de prueba; nunca se copian al repositorio |
| `--navegadores` | `chromium` | Lista separada por comas: `chromium`, `firefox`, `webkit`, `msedge` |
| `--resoluciones` | `1366x768` | Lista separada por comas, `ancho x alto` |
| `--capturas` | `capturas` | Carpeta de las capturas de la pantalla de la ROI (y de la pantalla de una falla) |
| `--resultado` | (ninguno) | Archivo JSON con cada paso de cada combinación |

Cada combinación crea su propia cuenta y su propio estudio. El código de salida es 0 solo si todas las
combinaciones se lanzaron y todos sus pasos pasaron.

Las capturas salen al tamaño de la ventana. Para el informe se reducen a 800 px de ancho y 64 colores, para que
pesen poco en el repositorio.
