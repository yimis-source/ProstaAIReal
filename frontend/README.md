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

Abre `http://localhost:5173`. Vite envía las peticiones a `/api` hacia `VITE_API_URL` (por defecto `http://localhost:8000`). El indicador del encabezado consulta `GET /api/salud` y muestra si la API responde.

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
| `/cargar` | CU02 Cargar estudio: imagen NIfTI y máscara de referencia opcional (50 MB por archivo, 150 MB por estudio) | Sí |
| `/estudios/:id/estado` | CU03 Estado del procesamiento: botón «Procesar» y las 5 etapas, consultadas cada 2 s | Sí |
| `/estudios/:id/roi` | CU04 ROI: visor de cortes y panel «¿Qué estoy viendo?» | Sí |
| `/estudios` | CU05 Mis estudios: historial con estado y Dice | Sí |

Sin sesión, las rutas protegidas llevan a `/acceso` y, al ingresar, vuelven a la ruta pedida. El token y el alias se guardan en `sessionStorage` y se borran al cerrar la pestaña o ante un 401.

## Visor de la ROI (CU04)

`pages/Roi.jsx` toma el último trabajo `completado` del estudio y pide su resultado (`obtenerResultado`). `components/Visor.jsx` pide cada corte como dos PNG con el token (`obtenerCorte`, capas `imagen` y `mascara`) y los apila: deslizador «Corte N de M», interruptor «Mostrar ROI» y opacidad (0,45 por defecto). `components/PanelExplicativo.jsx` muestra Dice, IoU, modelo, tiempo y los límites del modelo (textos de `docs/diseno/texto_roi.md`). El botón «Vista 2D / Vista 3D» alterna con `components/Visor3D.jsx`, que pide la superficie de la ROI (`obtenerMalla`, `GET /api/trabajos/{id}/malla`, vértices en mm) y la dibuja con three.js: arrastrar rota (OrbitControls) y la rueda acerca o aleja. Al salir o volver a 2D se liberan la geometría y el renderizador. El panel y el aviso siguen visibles en las dos vistas. El botón «Descargar resultado» baja un .zip con la máscara de la ROI (NIfTI), la imagen con el aviso (PNG) y un resumen (JSON).

## Organización

- `src/api/cliente.js`: `pedir()` (exportada; token, errores `{"detalle"}` y PNG) y una función por ruta del contrato (`docs/ejecucion/contrato_api.md`). `historial.js` y `consultaPeriodica.js` la reutilizan.
- `src/pages/`: una pantalla por caso de uso. `src/components/`: marco, aviso, visor, panel, etapas y mensajes.
- `src/validacion.js` y `src/constantes.js`: validación de la carga y textos fijos (el aviso es el mismo `AVISO_EXPERIMENTAL` del backend).

No hay pruebas automatizadas de la interfaz; se revisa a mano con la API en marcha.
