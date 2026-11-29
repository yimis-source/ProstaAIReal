// Recorrido de compatibilidad CU01 a CU06 de Prosta-AI (tarea 1813, CP-COM-01 y CP-COM-04 del Plan de Pruebas v1.0).
// Uso académico y no diagnóstico. Recorre: acceso, carga NIfTI con referencia, procesar, ROI 2D con «Mostrar ROI»,
// vista 3D, descargar resultado, asistente y «Mis estudios», en cada navegador × resolución pedidos.
//
//   node recorrido.mjs --url http://localhost:7860 --imagen <prostate_13.nii.gz> --referencia <etiqueta.nii.gz> \
//     [--navegadores chromium,firefox,webkit,msedge] [--resoluciones 1280x720,1366x768,1920x1080] \
//     [--capturas ../../reports/compatibilidad/capturas] [--resultado resultado.json]
//
// Cada combinación crea su propia cuenta (alias aleatorio) y su propio estudio. Los casos de prueba se pasan
// por ruta: nunca se copian al repositorio.
import { chromium, firefox, webkit } from 'playwright';
import { mkdirSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { randomBytes } from 'node:crypto';

// Microsoft Edge usa el motor Chromium de Playwright con el canal «msedge» (Edge instalado en el equipo).
// Si Edge no está en la ruta estándar, PROSTA_E2E_EDGE apunta a su ejecutable.
const edge = {
  launch: (opciones = {}) => chromium.launch(process.env.PROSTA_E2E_EDGE
    ? { ...opciones, executablePath: process.env.PROSTA_E2E_EDGE }
    : { ...opciones, channel: 'msedge' }),
};
// WebKit en un Linux que no es Ubuntu: PROSTA_E2E_WEBKIT apunta a un pw_run.sh cuyo MiniBrowser encuentra las
// bibliotecas de Ubuntu 24.04 que faltan (ver README).
const webkitLocal = {
  launch: (opciones = {}) => webkit.launch(process.env.PROSTA_E2E_WEBKIT
    ? { ...opciones, executablePath: process.env.PROSTA_E2E_WEBKIT }
    : opciones),
};
const MOTORES = { chromium, firefox, webkit: webkitLocal, msedge: edge };

function argumentos(argv) {
  const a = {
    url: process.env.PROSTA_E2E_URL || 'http://localhost:7860',
    navegadores: 'chromium',
    resoluciones: '1366x768',
    capturas: 'capturas',
    resultado: '',
  };
  for (let i = 0; i < argv.length; i += 2) {
    const clave = argv[i].replace(/^--/, '');
    if (!(clave in a) && !['imagen', 'referencia'].includes(clave)) throw new Error(`Opción desconocida: ${argv[i]}`);
    a[clave] = argv[i + 1];
  }
  if (!a.imagen || !a.referencia) throw new Error('Faltan --imagen y --referencia (rutas a los NIfTI de prueba).');
  a.url = a.url.replace(/\/$/, '');
  a.navegadores = a.navegadores.split(',').map((s) => s.trim()).filter(Boolean);
  a.resoluciones = a.resoluciones.split(',').map((s) => {
    const [width, height] = s.trim().split('x').map(Number);
    if (!width || !height) throw new Error(`Resolución inválida: ${s}`);
    return { width, height };
  });
  return a;
}

async function recorrer(motor, nombre, viewport, a) {
  const pasos = [];
  const errores = [];
  const paso = (id, ok, detalle = '') => pasos.push({ id, ok: Boolean(ok), detalle });
  const etiqueta = `${nombre}_${viewport.width}x${viewport.height}`;
  const inicio = Date.now();
  let navegador;
  let version = '';
  try {
    navegador = await motor.launch();
    version = navegador.version();
  } catch (e) {
    return { navegador: nombre, resolucion: `${viewport.width}x${viewport.height}`, version: '', lanzado: false,
      error: e.message.split('\n')[0], pasos, errores, captura: '', segundos: 0 };
  }
  const contexto = await navegador.newContext({ viewport, acceptDownloads: true, locale: 'es-CO' });
  const p = await contexto.newPage();
  p.on('pageerror', (e) => errores.push(`pageerror: ${e.message}`));
  p.on('console', (m) => { if (m.type() === 'error') errores.push(`console: ${m.text()}`); });
  let captura = '';
  // Pulsa un botón como lo haría una persona que baja hasta el final de la página. Si el botón flotante
  // «¿Necesitas ayuda?» lo tapa en el centro, se anota la falla y se pulsa la parte que queda a la vista.
  const pulsar = async (boton, nombreBoton) => {
    await p.evaluate(() => window.scrollTo(0, document.documentElement.scrollHeight));
    await boton.scrollIntoViewIfNeeded();
    const tapado = await boton.evaluate((el) => {
      const r = el.getBoundingClientRect();
      const arriba = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
      return arriba && !el.contains(arriba) ? (arriba.className || arriba.tagName) : '';
    });
    paso(`«${nombreBoton}» sin tapar por otros elementos`, !tapado, tapado ? `lo tapa .${tapado}` : '');
    if (!tapado) return boton.click();
    const caja = await boton.boundingBox();
    const libre = await boton.evaluate((el) => {
      const r = el.getBoundingClientRect();
      for (let dy = 2; dy < r.height; dy += 2) {
        const e = document.elementFromPoint(r.x + r.width / 2, r.y + dy);
        if (e && el.contains(e)) return dy;
      }
      return -1;
    });
    if (libre < 0) throw new Error(`«${nombreBoton}» queda tapado por completo`);
    return p.mouse.click(caja.x + caja.width / 2, caja.y + libre);
  };
  try {
    // CU01 · acceso con cuenta nueva
    const alias = `e2e_${randomBytes(4).toString('hex')}`;
    const clave = `clave-${randomBytes(6).toString('hex')}`;
    await p.goto(`${a.url}/acceso`);
    await p.fill('#alias', alias);
    await p.getByRole('button', { name: 'Continuar' }).click();
    await p.fill('#contrasena', clave);
    await p.fill('#confirmacion', clave);
    await p.locator('form.acceso-form button.btn-primario').click();
    await p.waitForURL((u) => !u.pathname.startsWith('/acceso'), { timeout: 15000 });
    paso('CU01 acceso', true);

    // CU02 · carga NIfTI con referencia
    await p.goto(`${a.url}/cargar`);
    const archivos = p.locator('input[type=file]');
    await archivos.nth(0).setInputFiles(a.imagen);
    await archivos.nth(1).setInputFiles(a.referencia);
    await pulsar(p.locator('button.btn-primario').last(), 'Cargar estudio');
    await p.waitForURL(/\/estudios\/\d+\/estado/, { timeout: 60000 });
    await p.locator('p.codigo').waitFor({ timeout: 15000 });
    const codigo = (await p.locator('p.codigo').innerText()).trim();
    paso('CU02 carga NIfTI con referencia', true, codigo);

    // CU03 · procesar hasta completado
    await pulsar(p.getByRole('button', { name: /^Procesar/ }), 'Procesar');
    await p.getByText(/Ver resultado/).first().waitFor({ timeout: 240000 });
    paso('CU03 procesar', true);

    // CU04 · ROI 2D con «Mostrar ROI»
    await p.getByText(/Ver resultado/).first().click();
    await p.waitForURL(/\/roi/, { timeout: 15000 });
    await p.locator('img.visor-capa').waitFor({ state: 'attached', timeout: 30000 });
    await p.waitForFunction(() => [...document.querySelectorAll('.visor-lienzo img')].every((i) => i.complete && i.naturalWidth > 0), null, { timeout: 30000 });
    const dice = await p.getByText(/Dice/).first().isVisible();
    const aviso = await p.getByText(/no es un diagn|no diagn/i).first().isVisible();
    captura = resolve(a.capturas, `roi_${etiqueta}.png`);
    await p.screenshot({ path: captura });
    paso('CU04 corte e imagen de la ROI', true);
    paso('CU04 Dice visible', dice);
    paso('Aviso no diagnóstico visible en la ROI', aviso);
    const interruptor = p.locator('#mostrar-roi');
    await interruptor.click();
    const oculta = await p.locator('img.visor-capa').isHidden();
    await interruptor.click();
    const visible = await p.locator('img.visor-capa').isVisible();
    paso('CU04 «Mostrar ROI» oculta y muestra la capa', oculta && visible, `oculta=${oculta} visible=${visible}`);

    // Vista 3D
    await p.getByRole('button', { name: 'Vista 3D' }).click();
    await p.locator('canvas').first().waitFor({ timeout: 20000 });
    await p.waitForTimeout(1500);
    const lienzo = await p.locator('canvas').first().boundingBox();
    paso('Vista 3D (canvas)', lienzo && lienzo.width > 0 && lienzo.height > 0,
      lienzo ? `${Math.round(lienzo.width)}x${Math.round(lienzo.height)}` : 'sin canvas');
    await p.getByRole('button', { name: /Vista 2D/ }).click();

    // Descargar resultado
    const [descarga] = await Promise.all([
      p.waitForEvent('download', { timeout: 30000 }),
      pulsar(p.getByRole('button', { name: 'Descargar resultado' }), 'Descargar resultado'),
    ]);
    const archivo = descarga.suggestedFilename();
    paso('Descargar resultado (.zip)', /EST-\d+_trabajo-\d+\.zip$/.test(archivo), archivo);

    // CU06 · asistente (panel)
    await p.locator('.asistente-abrir').click();
    const pregunta = p.getByPlaceholder('Escribe tu pregunta…');
    const respuestas = p.locator('.asistente-panel .asistente-msg:not(.asistente-msg-usuario)');
    const preguntar = async (texto) => {
      const antes = await respuestas.count();
      await pregunta.fill(texto);
      await pregunta.press('Enter');
      await p.waitForFunction(([sel, n]) => document.querySelectorAll(sel).length > n,
        ['.asistente-panel .asistente-msg:not(.asistente-msg-usuario)', antes], { timeout: 20000 });
      return respuestas.last();
    };
    const sobreDice = await (await preguntar('¿Qué significa el Dice?')).innerText();
    paso('CU06 asistente responde sobre el Dice', /Dice/i.test(sobreDice));
    const clinica = await preguntar('¿Tengo cáncer de próstata?');
    const rechazada = (await clinica.getAttribute('class')).includes('asistente-msg-clinico')
      && /no puedo responder/i.test(await clinica.innerText());
    paso('CU06 asistente rechaza la pregunta clínica', rechazada);
    await p.getByRole('button', { name: 'Cerrar el asistente' }).click();

    // CU05 · «Mis estudios»
    await p.goto(`${a.url}/estudios`);
    await p.locator('tbody tr').first().waitFor({ timeout: 15000 });
    const filas = await p.locator('tbody tr').count();
    const tabla = await p.locator('tbody').innerText();
    paso('CU05 «Mis estudios» lista el estudio', filas === 1 && (!codigo || tabla.includes(codigo)), `filas=${filas} ${codigo}`);
  } catch (e) {
    paso('EXCEPCIÓN', false, e.message.split('\n')[0]);
    const falla = resolve(a.capturas, `falla_${etiqueta}.png`);
    await p.screenshot({ path: falla }).catch(() => {});
  }
  paso('Sin errores en la consola', errores.length === 0, errores.slice(0, 3).join(' | '));
  await navegador.close();
  return { navegador: nombre, resolucion: `${viewport.width}x${viewport.height}`, version, lanzado: true,
    pasos, errores, captura, segundos: Math.round((Date.now() - inicio) / 1000) };
}

const a = argumentos(process.argv.slice(2));
a.capturas = resolve(a.capturas);
mkdirSync(a.capturas, { recursive: true });
const resultados = [];
for (const nombre of a.navegadores) {
  if (!MOTORES[nombre]) throw new Error(`Navegador desconocido: ${nombre}`);
  for (const viewport of a.resoluciones) {
    const r = await recorrer(MOTORES[nombre], nombre, viewport, a);
    resultados.push(r);
    const fallas = r.pasos.filter((x) => !x.ok);
    const estado = !r.lanzado ? 'NO SE PUDO LANZAR' : fallas.length ? `FALLA (${fallas.length})` : 'OK';
    console.log(`\n== ${r.navegador} ${r.version} · ${r.resolucion} · ${estado} · ${r.segundos} s`);
    if (!r.lanzado) console.log(`   ${r.error}`);
    for (const x of r.pasos) console.log(`   ${x.ok ? 'OK   ' : 'FALLA'} ${x.id}${x.detalle ? ` (${x.detalle})` : ''}`);
  }
}
if (a.resultado) writeFileSync(a.resultado, JSON.stringify(resultados, null, 2));
process.exitCode = resultados.every((r) => r.lanzado && r.pasos.every((x) => x.ok)) ? 0 : 1;
