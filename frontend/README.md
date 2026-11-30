# Frontend de Prosta-AI

Interfaz web (React 18 + Vite 5 + react-router-dom 6) del proyecto académico Prosta-AI. Uso académico, no diagnóstico: todas las pantallas muestran el aviso de uso no diagnóstico.

## Requisitos

- Node.js 20 o superior y npm.
- La API corriendo (rutas bajo `/api`), por defecto en `http://localhost:8000`; otra dirección se indica con `VITE_API_URL`. Desde `backend/`: `.venv/bin/uvicorn prosta_ai.api.app:create_app --factory --port 8000` (ver `documentacion-tecnica/instalacion.md`).

## Instalar

```bash
cd frontend
npm ci        # instala exactamente las versiones de package-lock.json
```

## Desarrollo

```bash
npm run dev
```

Abre `http://localhost:5173`. Vite envía las peticiones a `/api` hacia `VITE_API_URL` (por defecto `http://localhost:8000`). El indicador de la barra superior consulta `GET /api/salud` (600 ms después de abrir la pantalla; se cancela si se sale antes, D-062) y muestra si la API responde.

### Variable `VITE_API_URL`

`vite.config.js` toma el destino del proxy de `/api` de `VITE_API_URL`: primero la variable de entorno y, si no está, un archivo `frontend/.env` o `frontend/.env.local`. Sin ninguna de las dos usa `http://localhost:8000`. Vale para `npm run dev` y `npm run preview`.

```bash
VITE_API_URL=http://localhost:8010 npm run dev   # API en otro puerto
echo "VITE_API_URL=http://localhost:8010" > .env.local   # o dejarlo fijo en la copia local
```

Se pone solo la dirección base, sin `/api` al final (el proxy conserva la ruta). El cliente (`src/api/cliente.js`) siempre llama a `/api` en el mismo origen, así que no hay que cambiar código. Si la interfaz se sirve desde otra dirección, debe estar en `PROSTA_CORS_ORIGINS`.

## Compilar

```bash
npm run build     # genera dist/
npm run preview   # sirve dist/ en http://localhost:4173, con el mismo proxy de /api
```

## Rutas

| Ruta | Pantalla | Sesión |
|---|---|---|
| `/` | CU00 Inicio | No |
| `/acceso` | CU01 Acceso básico: alias; crea la cuenta en el primer acceso o pide la contraseña | No |
| `/cargar` | CU02 Cargar estudio: imagen NIfTI o serie DICOM en `.zip` y máscara de referencia NIfTI opcional (50 MB por archivo, 150 MB por estudio) | Sí |
| `/estudios/:id/estado` | CU03 Procesamiento: botón «Procesar», barra de avance y las 5 etapas, consultadas cada 2 s | Sí |
| `/estudios/:id/roi` | CU04 Visualizar ROI: comparador de cortes, vista 3D, descarga y panel «¿Qué estoy viendo?» | Sí |
| `/estudios` | CU05 Mis estudios: historial con cifras, filtros, estado, Dice y «Eliminar» | Sí |
| `/asistente` | CU06 Asistente de orientación | Sí |

Sin sesión, las rutas protegidas llevan a `/acceso` y, al ingresar, vuelven a la ruta pedida. El token y el alias se guardan en `sessionStorage` y se borran al cerrar la pestaña o ante un 401.

## Visor de la ROI (CU04)

`pages/Roi.jsx` toma el último trabajo `completado` del estudio y pide su resultado (`obtenerResultado`). `components/Visor.jsx` pide cada corte como dos PNG con el token (`obtenerCorte`, capas `imagen` y `mascara`) y los muestra en un comparador con dos paneles sincronizados, «Original» y «Original + ROI» (la máscara apilada sobre la imagen): mismo corte y mismo zoom (100 % a 300 %), deslizador y botones de corte, interruptor «ROI» y opacidad (0,45 por defecto). `components/PanelExplicativo.jsx` muestra Dice, IoU, modelo, tiempo y los límites del modelo (textos de `docs/diseno/texto_roi.md`). El botón «Vista 2D / Vista 3D» alterna con `components/Visor3D.jsx`, que pide la superficie de la ROI (`obtenerMalla`, `GET /api/trabajos/{id}/malla`, vértices en mm y `volumen` con la forma y la afín) y la dibuja con three.js dentro de la caja del volumen, con un plano que muestra el corte axial elegido (los mismos PNG de `obtenerCorte`). Tiene corte, malla sólida o de alambre, vistas axial, sagital y coronal, restablecer y giro automático (pausado si el sistema pide reducir el movimiento); arrastrar rota (OrbitControls) y la rueda acerca o aleja. Al salir o volver a 2D se liberan la geometría, las texturas y el renderizador. El panel y el aviso siguen visibles en las dos vistas. El botón «Descargar resultado» baja un .zip con la máscara de la ROI (NIfTI), la imagen con el aviso (PNG) y un resumen (JSON).

## Organización

- `src/api/cliente.js`: `pedir()` (exportada; token, errores `{"detalle"}` y PNG) y una función por ruta del contrato (`docs/ejecucion/contrato_api.md`). `historial.js` y `consultaPeriodica.js` la reutilizan.
- `src/pages/`: una pantalla por caso de uso. `src/components/`: marco (`Layout`, con la barra lateral de las pantallas originales y el logo de `Logo.jsx`), aviso, visores, panel, etapas y mensajes.
- `src/styles.css` y `src/animaciones.css`: estilos con la fuente Inter (`@fontsource-variable/inter`) y animaciones breves (al entrar a una pantalla solo se mueven las barras de avance y de pasos; se apagan con «reducir movimiento»).
- `public/`: `favicon.ico` (solo el emblema), `favicon-32.png`, `apple-touch-icon.png` e `icono-192.png`.
- `src/validacion.js` y `src/constantes.js`: validación de la carga y textos fijos (el aviso es el mismo `AVISO_EXPERIMENTAL` del backend).

No hay pruebas automatizadas de la interfaz; se revisa a mano con la API en marcha.
