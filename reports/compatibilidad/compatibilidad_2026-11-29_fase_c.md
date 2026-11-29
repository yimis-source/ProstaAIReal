# Pruebas de compatibilidad de la fase C (CP-COM-01 a CP-COM-06) · 29/11/2026

Fase C del Plan de Pruebas v1.2 (tarea C4, RD-40). Responsables: Sergio Meneses (Diseñador, navegadores) y Yeison
Bolaños (Desarrollador, PostgreSQL 16). Uso académico y no diagnóstico: solo el caso público `prostate_13` de MSD
Task05, con cuentas de alias aleatorio.

| Dato | Valor |
|---|---|
| Fecha | 29/11/2026, en la mañana y de 12:42 a 13:19 |
| Versión probada | `v0.7-ciclo7` (`2e7c6b9`, el mismo código de `c51cfc6`), API `0.7.0`; la corrida final, con la interfaz compilada de la rama de Sergio (correcciones D-056 y D-058 a D-060) |
| Equipo y SO | AMD Ryzen 5 5600G (12 hilos), 30,7 GB de RAM, sin GPU; Arch Linux, núcleo 7.3.6. Las versiones exactas están en `reports/pruebas/versiones_2026-11-29_fase_c.txt` |
| Aplicación | Modo demostración (`scripts/arrancar_demo.sh`, SQLite, modelo real) en `http://localhost:7860` |
| Herramienta | `tests/e2e/recorrido.mjs` con Playwright 1.65.1: los 16 pasos de CU01 a CU06 en cada navegador y resolución |
| Resultado | **CP-COM-01 pasa** (Chromium, Firefox y WebKit). **CP-COM-02 pasa** (Edge, tras corregir D-056). **CP-COM-04 pasa** (PostgreSQL 16 y 18, Python 3.11 y 3.12). **CP-COM-03 no se ejecuta** (RD-41). CP-COM-05 y 06 sin cambios |

## Navegadores

| Navegador | Versión | Cómo se obtuvo |
|---|---|---|
| Chromium | 159.0.8154.6 | Playwright 1.65.1 |
| Firefox | 159.0 | Playwright 1.65.1 |
| WebKit | 27.2 | Playwright (`webkit-2388`), con dos bibliotecas de Ubuntu 24.04 aparte (abajo) |
| Microsoft Edge | 158.0.4370.45 (estable) | Paquete oficial de Microsoft (`microsoft-edge-stable_158.0.4370.45-1_amd64.deb`), extraído en una carpeta aparte, sin instalarlo en el sistema |

**Edge** usa el motor Chromium de Playwright con el ejecutable de Edge (`--navegadores msedge` y
`PROSTA_E2E_EDGE`). **WebKit** no arrancaba en la fase B (DV-01): al `MiniBrowser` de Playwright le faltaban
`libicudata.so.74` y `libxml2.so.2`, y ese programa fija su propio `LD_LIBRARY_PATH`. Ahora se hizo una copia de la
carpeta de WebKit con enlaces simbólicos (`cp -rs`), se cambió solo el script `minibrowser-wpe/MiniBrowser` de la
copia para que agregue una carpeta con `libicu74` 74.2-1ubuntu3 y `libxml2` 2.9.14+dfsg-1.3ubuntu3, extraídos de sus
`.deb` de Ubuntu 24.04 sin instalarlos, y el recorrido se corrió con `PROSTA_E2E_WEBKIT=<copia>/pw_run.sh`. El
procedimiento está en `tests/e2e/README.md`.

## Corridas

| Corrida | Hora | Interfaz | Resultado |
|---|---|---|---|
| Chromium y Firefox a 1280×720, 1366×768 y 1920×1080 | En la mañana | `v0.7-ciclo7` | 6 de 6, de 24 a 26 s cada una |
| Edge y WebKit a las 3 resoluciones | 12:42:50 a 12:44:46 | `v0.7-ciclo7` | Edge: los 15 pasos funcionales bien, pero falla «Sin errores en la consola» (D-056). WebKit: no arranca (faltaba `libicudata.so.74`). `compatibilidad_2026-11-29_fase_c_primera.json` |
| Los 4 navegadores a las 3 resoluciones | 12:46:35 a 12:52:10 | Con D-056 corregido | **12 de 12** |
| Los 4 navegadores a las 3 resoluciones | 13:13:33 a 13:19:16 | Con D-056 y D-058 a D-060 corregidos | **12 de 12**. `compatibilidad_2026-11-29_fase_c_final.json` |

### Corrida final (13:13 a 13:19)

| Navegador | 1280×720 | 1366×768 | 1920×1080 |
|---|---|---|---|
| Microsoft Edge 158.0.4370.45 | 16 de 16 · 29 s | 16 de 16 · 29 s | 16 de 16 · 29 s |
| WebKit 27.2 | 16 de 16 · 27 s | 16 de 16 · 29 s | 16 de 16 · 29 s |
| Chromium 159.0.8154.6 | 16 de 16 · 27 s | 16 de 16 · 28 s | 16 de 16 · 28 s |
| Firefox 159.0 | 16 de 16 · 30 s | 16 de 16 · 28 s | 16 de 16 · 30 s |

En las 12 combinaciones: acceso, carga, procesar, ROI con «Mostrar ROI», Dice y aviso visibles, vista 3D (lienzo de
782×420), descarga del `.zip`, asistente (responde sobre el Dice y rechaza la pregunta clínica), «Mis estudios», sin
errores de consola y sin botones tapados. Capturas de la ROI a 1366×768 en `capturas/fase_c/`.

## Defecto encontrado

| Id | Severidad | Descripción | Corrección |
|---|---|---|---|
| D-056 | Baja | La aplicación no tenía ícono. Edge pide `/favicon.ico`, la API responde 404 y la consola registra «Failed to load resource: 404» (3 veces en el registro del servidor, una por resolución). Chromium sin interfaz no pide el ícono, por eso no apareció en la fase B | `frontend/public/favicon.svg` (el logo) y `<link rel="icon">` en `index.html` (Sergio, `fix(frontend)`); `/favicon.svg` responde 200 y la consola queda limpia en los 4 navegadores |

Las correcciones de usabilidad D-058 a D-060 están en `reports/usabilidad/evaluacion_heuristica_2026-11-29.md`.

## Otros casos

- **CP-COM-04 (Yeison):** PostgreSQL 16.16 compilado desde el código fuente: 405 de 405 con Python 3.12.14 y con
  Python 3.11.18. Con PostgreSQL 18.7, 405 de 405. Ver `postgresql16_2026-11-29.md`. **Pasa.**
- **CP-COM-03 (Windows 11 con WSL2):** no se ejecutó, porque el equipo no tiene un computador con Windows 11. Es una
  no ejecución justificada y aprobada por el Director (criterio 1 del plan, RD-41). El riesgo es bajo: WSL2 corre un
  Linux, el backend se instaló desde cero con la guía en RA-01 y otra vez en esta fase, y la interfaz se probó en los
  cuatro motores de navegador, entre ellos Edge.
- **CP-COM-05 (variantes de NIfTI):** sin cambios desde la fase A; la suite lo sigue cubriendo (405 de 405). **Pasa.**
- **CP-COM-06 (modo demostración):** `scripts/arrancar_demo.sh`, el mismo arranque que usa el `Dockerfile`, pasó todas
  las corridas de esta fase. **Pasa.** El Space no se midió.

## Conclusión

Con la corrección del ícono, la aplicación funciona igual en Chromium, Firefox, WebKit y Edge, en las tres
resoluciones del plan. El criterio 11 del plan (sin defectos bloqueantes en Chrome, Firefox y Edge a 1366×768 y
1920×1080) se cumple, y además se cubre el motor de Safari, que en la fase B había quedado pendiente.
