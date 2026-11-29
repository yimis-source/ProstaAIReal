import { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { obtenerCorte, obtenerMalla } from '../api/cliente.js';
import Icono from './Iconos.jsx';
import './Visor3D.css';

const COLOR_ROI = 0x2dd4bf; // el mismo verde azulado de la capa de la ROI en 2D
const COLOR_FONDO = 0x0b0f17; // el fondo del lienzo del visor 2D
const COLOR_PLANO_VACIO = 0x1f2937; // el plano mientras llega la textura del corte
const OPACIDAD_ROI = 0.6;
const OPACIDAD_ALAMBRE = 0.35;
const OPACIDAD_PLANO = 0.84;
const DURACION_ENTRADA = 1100; // ms
const DURACION_VISTA = 700; // ms

// Direcciones de la cámara (RAS: x hacia la derecha, y hacia anterior, z hacia superior)
const VISTAS = {
  inicial: [0.75, 1.15, 0.95],
  axial: [0, -0.02, 1], // desde arriba, con anterior hacia arriba en la pantalla (como el corte 2D)
  sagital: [1, 0, 0.02], // desde la derecha
  coronal: [0, 1, 0.02], // desde delante
};

const reducirMovimiento = () =>
  typeof window !== 'undefined' && Boolean(window.matchMedia?.('(prefers-reduced-motion: reduce)').matches);
const curva = (t) => 1 - (1 - t) ** 3;

// Suavizado de Taubin (alterna encoger y expandir para no perder volumen): quita la forma de
// escalera de las caras de vóxel solo para mostrarla; la API sigue devolviendo la malla exacta.
function suavizar(posiciones, caras, pasadas = 30) {
  const n = posiciones.length / 3;
  const inicio = new Uint32Array(n + 1);
  for (let i = 0; i < caras.length; i += 1) inicio[caras[i] + 1] += 2;
  for (let v = 0; v < n; v += 1) inicio[v + 1] += inicio[v];
  const vecinos = new Uint32Array(inicio[n]);
  const lleno = inicio.slice(0, n);
  const unir = (a, b) => {
    vecinos[lleno[a]] = b;
    lleno[a] += 1;
  };
  for (let i = 0; i < caras.length; i += 3) {
    const a = caras[i];
    const b = caras[i + 1];
    const c = caras[i + 2];
    unir(a, b); unir(a, c); unir(b, a); unir(b, c); unir(c, a); unir(c, b);
  }
  const promedio = new Float32Array(posiciones.length);
  for (let p = 0; p < pasadas; p += 1) {
    const factor = p % 2 === 0 ? 0.5 : -0.53;
    for (let v = 0; v < n; v += 1) {
      const desde = inicio[v];
      const hasta = inicio[v + 1];
      if (hasta === desde) continue;
      let x = 0;
      let y = 0;
      let z = 0;
      for (let k = desde; k < hasta; k += 1) {
        const w = vecinos[k] * 3;
        x += posiciones[w];
        y += posiciones[w + 1];
        z += posiciones[w + 2];
      }
      const m = hasta - desde;
      promedio[v * 3] = x / m;
      promedio[v * 3 + 1] = y / m;
      promedio[v * 3 + 2] = z / m;
    }
    for (let v = 0; v < n; v += 1) {
      if (inicio[v + 1] === inicio[v]) continue;
      for (let e = 0; e < 3; e += 1) {
        const i = v * 3 + e;
        posiciones[i] += factor * (promedio[i] - posiciones[i]);
      }
    }
  }
  return posiciones;
}

// Geometría de three.js a partir de la malla de la API (vértices en mm, caras triangulares)
function geometriaDe(malla) {
  const caras = new Uint32Array(malla.caras.flat());
  const posiciones = suavizar(new Float32Array(malla.vertices.flat()), caras);
  const geometria = new THREE.BufferGeometry();
  geometria.setAttribute('position', new THREE.BufferAttribute(posiciones, 3));
  geometria.setIndex(new THREE.BufferAttribute(caras, 1));
  geometria.computeVertexNormals();
  geometria.computeBoundingBox();
  return geometria;
}

// Lleva una caja o un plano unitario (centrado en el origen) a la región de índices de vóxel
// dada y de ahí a mm con la afín. Cada vóxel ocupa de i - 0,5 a i + 0,5 (el índice es su centro).
function matrizRegion(afin, centro, tamano) {
  const local = new THREE.Matrix4().compose(
    new THREE.Vector3(...centro), new THREE.Quaternion(), new THREE.Vector3(...tamano)
  );
  return afin.clone().multiply(local);
}

// <img> del PNG del corte; la URL local se libera en cuanto la imagen se decodifica
function cargarImagen(blob) {
  return new Promise((resolver, rechazar) => {
    const url = URL.createObjectURL(blob);
    const img = new Image();
    img.onload = () => {
      URL.revokeObjectURL(url);
      resolver(img);
    };
    img.onerror = () => {
      URL.revokeObjectURL(url);
      rechazar(new Error('PNG no válido'));
    };
    img.src = url;
  });
}

function texturaImagen(img) {
  const textura = new THREE.Texture(img);
  textura.colorSpace = THREE.SRGBColorSpace;
  textura.minFilter = THREE.LinearFilter;
  textura.generateMipmaps = false;
  textura.needsUpdate = true;
  return textura;
}

// Capa de la máscara del corte con el contorno resaltado: borde claro y opaco, relleno suave
function texturaMascara(img) {
  const lienzo = document.createElement('canvas');
  const w = img.naturalWidth;
  const h = img.naturalHeight;
  lienzo.width = w;
  lienzo.height = h;
  const ctx = lienzo.getContext('2d', { willReadFrequently: true });
  ctx.drawImage(img, 0, 0);
  const alfa = ctx.getImageData(0, 0, w, h).data;
  const dentro = (x, y) => x >= 0 && y >= 0 && x < w && y < h && alfa[(y * w + x) * 4 + 3] > 0;
  const salida = ctx.createImageData(w, h);
  const s = salida.data;
  for (let y = 0; y < h; y += 1) {
    for (let x = 0; x < w; x += 1) {
      if (!dentro(x, y)) continue;
      const borde = !dentro(x - 1, y) || !dentro(x + 1, y) || !dentro(x, y - 1) || !dentro(x, y + 1);
      const i = (y * w + x) * 4;
      s.set(borde ? [153, 246, 228, 255] : [45, 212, 191, 105], i);
    }
  }
  ctx.putImageData(salida, 0, 0);
  const textura = new THREE.CanvasTexture(lienzo);
  textura.colorSpace = THREE.SRGBColorSpace;
  textura.magFilter = THREE.NearestFilter;
  textura.minFilter = THREE.LinearFilter;
  textura.generateMipmaps = false;
  return textura;
}

// Dibuja la escena en el contenedor. Devuelve los mandos que usa React y `liberar` para salir.
function montarEscena(contenedor, malla, idTrabajo, avisos) {
  const ancho = contenedor.clientWidth || 640;
  const alto = contenedor.clientHeight || 460;
  const renderizador = new THREE.WebGLRenderer({ antialias: true });
  renderizador.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderizador.setSize(ancho, alto, false); // el tamaño en pantalla lo da Visor3D.css
  renderizador.setClearColor(COLOR_FONDO);
  contenedor.appendChild(renderizador.domElement);
  const sinAnimar = reducirMovimiento();

  const escena = new THREE.Scene();
  const liberables = [];
  const guardar = (x) => {
    liberables.push(x);
    return x;
  };
  const fijar = (objeto, matriz) => {
    objeto.matrix.copy(matriz);
    objeto.matrixWorldNeedsUpdate = true;
  };

  // --- Malla de la ROI, en un grupo centrado en la ROI para crecer desde su centro ---
  const geometria = guardar(geometriaDe(malla));
  const centroRoi = geometria.boundingBox.getCenter(new THREE.Vector3());
  const tamanoRoi = geometria.boundingBox.getSize(new THREE.Vector3());
  geometria.translate(-centroRoi.x, -centroRoi.y, -centroRoi.z);
  const material = guardar(new THREE.MeshPhongMaterial({
    color: COLOR_ROI, emissive: 0x06302b, specular: 0x9ffff0, shininess: 70,
    transparent: true, opacity: 0, depthWrite: true,
  }));
  const objeto = new THREE.Mesh(geometria, material);
  objeto.renderOrder = 1; // antes que el plano: lo que queda debajo del corte se ve atenuado
  const grupoRoi = new THREE.Group();
  grupoRoi.position.copy(centroRoi);
  grupoRoi.add(objeto);
  escena.add(grupoRoi);

  // --- Volumen de la imagen: caja de contorno, plano del corte axial y capa de la máscara ---
  const volumen = Array.isArray(malla.volumen?.forma) && Array.isArray(malla.volumen?.afin) ? malla.volumen : null;
  const [nx, ny, nz] = volumen ? volumen.forma : [0, 0, 0];
  let radio = Math.max(tamanoRoi.x, tamanoRoi.y, tamanoRoi.z, 1) * 0.9;
  let afin = null;
  let plano = null;
  let capaPlano = null;
  let bordePlano = null;
  if (volumen) {
    afin = new THREE.Matrix4().set(...volumen.afin.flat());
    const cubo = new THREE.BoxGeometry(1, 1, 1);
    const geoCaja = guardar(new THREE.EdgesGeometry(cubo));
    cubo.dispose();
    const cajaVolumen = new THREE.LineSegments(
      geoCaja, guardar(new THREE.LineBasicMaterial({ color: 0x94a3b8, transparent: true, opacity: 0.45 }))
    );
    cajaVolumen.matrixAutoUpdate = false;
    fijar(cajaVolumen, matrizRegion(afin, [(nx - 1) / 2, (ny - 1) / 2, (nz - 1) / 2], [nx, ny, nz]));
    escena.add(cajaVolumen);
    const diagonal = new THREE.Box3().setFromObject(cajaVolumen).getSize(new THREE.Vector3()).length();
    radio = Math.max(radio * 1.6, diagonal * 0.24);

    // Plano unitario. En la textura, u crece con el índice x y v con el índice y: el PNG del
    // corte trae la fila 0 en y = ny - 1 (contrato 4.14) y three.js pone esa fila en v = 1.
    const geoPlano = guardar(new THREE.PlaneGeometry(1, 1));
    plano = new THREE.Mesh(geoPlano, guardar(new THREE.MeshBasicMaterial({
      color: COLOR_PLANO_VACIO, side: THREE.DoubleSide, transparent: true, opacity: OPACIDAD_PLANO, depthWrite: true,
    })));
    plano.renderOrder = 2;
    capaPlano = new THREE.Mesh(geoPlano, guardar(new THREE.MeshBasicMaterial({
      side: THREE.DoubleSide, transparent: true, depthWrite: false, visible: false,
      polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1,
    })));
    capaPlano.renderOrder = 3;
    bordePlano = new THREE.LineSegments(
      guardar(new THREE.EdgesGeometry(geoPlano)),
      guardar(new THREE.LineBasicMaterial({ color: 0xe2e8f0, transparent: true, opacity: 0.75 }))
    );
    bordePlano.renderOrder = 4;
    for (const o of [plano, capaPlano, bordePlano]) {
      o.matrixAutoUpdate = false;
      escena.add(o);
    }
  }

  // --- Luces: ambiental, una principal que sigue a la cámara y un relleno desde abajo ---
  escena.add(new THREE.AmbientLight(0xffffff, 0.55));
  const luz = new THREE.DirectionalLight(0xffffff, 1.6);
  const relleno = new THREE.DirectionalLight(0x9fd8ff, 0.45);
  relleno.position.set(-1, -1, -1.5);
  escena.add(relleno);

  const camara = new THREE.PerspectiveCamera(40, ancho / alto, radio / 200, radio * 60);
  camara.up.set(0, 0, 1); // RAS: z hacia arriba
  camara.add(luz);
  luz.position.set(0.4, 0.6, 1);
  escena.add(camara);
  const distanciaInicial = radio / Math.sin(THREE.MathUtils.degToRad(20));
  const objetivo = centroRoi.clone();
  const direccion = (nombre) => new THREE.Vector3(...VISTAS[nombre]).normalize();
  camara.position.copy(objetivo).addScaledVector(direccion('inicial'), distanciaInicial);

  const controles = new OrbitControls(camara, renderizador.domElement);
  controles.target.copy(objetivo);
  controles.enableDamping = true;
  controles.enablePan = false;
  controles.zoomSpeed = 0.9;
  controles.minDistance = Math.max(tamanoRoi.length() * 0.6, 10);
  controles.maxDistance = distanciaInicial * 3;
  controles.autoRotateSpeed = 0.8;
  controles.autoRotate = !sinAnimar;
  let transicion = null;
  const pararGiro = () => {
    if (controles.autoRotate) {
      controles.autoRotate = false;
      avisos.giro(false);
    }
  };
  // Al tocar el lienzo se detienen la rotación automática y la transición de vista en curso
  const alTocar = () => {
    transicion = null;
    pararGiro();
  };
  controles.addEventListener('start', alTocar);

  // --- Cortes: las texturas se piden una vez por índice y se reutilizan ---
  const texturas = new Map(); // índice -> Promise<{ imagen, mascara }>
  let vivo = true;
  let corteObjetivo = Math.floor(nz / 2);
  let corteActual = sinAnimar ? corteObjetivo : 0; // al entrar, el plano sube desde el primer corte
  const pedirTexturas = (indice) => {
    if (!texturas.has(indice)) {
      const capa = (nombre, crear) => obtenerCorte(idTrabajo, indice, nombre)
        .then(cargarImagen)
        .then(crear)
        .catch(() => null);
      texturas.set(indice, Promise.all([capa('imagen', texturaImagen), capa('mascara', texturaMascara)])
        .then(([imagen, mascara]) => {
          // Si el visor ya se cerró, lo que llegue tarde se libera aquí mismo
          if (!vivo) {
            imagen?.dispose();
            mascara?.dispose();
          }
          return { imagen, mascara };
        }));
    }
    return texturas.get(indice);
  };
  const mostrarCorte = (indice) => {
    if (!plano || indice < 0 || indice >= nz) return;
    corteObjetivo = indice;
    pedirTexturas(indice).then(({ imagen, mascara }) => {
      if (!vivo || corteObjetivo !== indice) return;
      if (!imagen) avisos.falloCorte();
      plano.material.map = imagen;
      plano.material.color.set(imagen ? 0xffffff : COLOR_PLANO_VACIO);
      plano.material.needsUpdate = true;
      capaPlano.material.map = mascara;
      capaPlano.material.visible = Boolean(mascara);
      capaPlano.material.needsUpdate = true;
    });
  };
  const ubicarPlano = (k) => {
    const m = matrizRegion(afin, [(nx - 1) / 2, (ny - 1) / 2, k], [nx, ny, 1]);
    fijar(plano, m);
    fijar(capaPlano, m);
    fijar(bordePlano, m);
  };
  if (plano) {
    ubicarPlano(corteActual);
    mostrarCorte(corteObjetivo);
  }

  // --- Bucle de dibujo ---
  let antes = performance.now();
  let tiempoEntrada = sinAnimar ? DURACION_ENTRADA : 0;
  let opacidadRoi = OPACIDAD_ROI;
  let cuadro = 0;
  const animar = () => {
    cuadro = requestAnimationFrame(animar);
    const ahora = performance.now();
    const dt = Math.min((ahora - antes) / 1000, 0.1);
    antes = ahora;
    const entrando = tiempoEntrada < DURACION_ENTRADA;
    // Entrada: la malla crece desde su centro con un fundido
    if (entrando) {
      tiempoEntrada += dt * 1000;
      const e = curva(Math.min(1, tiempoEntrada / DURACION_ENTRADA));
      grupoRoi.scale.setScalar(0.15 + 0.85 * e);
      material.opacity = opacidadRoi * e;
    } else if (material.opacity !== opacidadRoi || grupoRoi.scale.x !== 1) {
      grupoRoi.scale.setScalar(1);
      material.opacity = opacidadRoi;
    }
    // El plano se desliza hasta el corte elegido
    if (plano && corteActual !== corteObjetivo) {
      corteActual += (corteObjetivo - corteActual) * (1 - Math.exp(-dt * (entrando ? 3.5 : 12)));
      if (Math.abs(corteObjetivo - corteActual) < 2e-3) corteActual = corteObjetivo;
      ubicarPlano(corteActual);
    }
    // Transición de la cámara hacia una vista rápida
    if (transicion) {
      transicion.t = Math.min(1, transicion.t + (dt * 1000) / DURACION_VISTA);
      const e = curva(transicion.t);
      const dir = transicion.desde.clone().lerp(transicion.hacia, e);
      if (dir.lengthSq() < 1e-6) dir.set(0, -0.02, 1);
      dir.normalize();
      camara.position.copy(objetivo).addScaledVector(dir, THREE.MathUtils.lerp(transicion.distDesde, transicion.distHacia, e));
      if (transicion.t >= 1) transicion = null;
    }
    controles.update(dt);
    renderizador.render(escena, camara);
  };
  animar();

  const ajustar = () => {
    const w = contenedor.clientWidth;
    const h = contenedor.clientHeight;
    if (!w || !h) return;
    camara.aspect = w / h;
    camara.updateProjectionMatrix();
    renderizador.setSize(w, h, false);
  };
  const observador = typeof ResizeObserver !== 'undefined' ? new ResizeObserver(ajustar) : null;
  if (observador) observador.observe(contenedor);
  else window.addEventListener('resize', ajustar);

  const irA = (nombre, distancia) => {
    const actual = camara.position.clone().sub(objetivo);
    transicion = {
      t: sinAnimar ? 1 : 0,
      desde: actual.clone().normalize(),
      hacia: direccion(nombre),
      distDesde: actual.length(),
      distHacia: distancia ?? actual.length(),
    };
  };

  return {
    mostrarCorte,
    solido(es) {
      material.wireframe = !es;
      opacidadRoi = es ? OPACIDAD_ROI : OPACIDAD_ALAMBRE;
    },
    girar(si) {
      controles.autoRotate = si;
    },
    vista(nombre) {
      pararGiro(); // si siguiera girando, la vista elegida se perdería enseguida
      irA(nombre);
    },
    restablecer() {
      irA('inicial', distanciaInicial);
    },
    liberar() {
      vivo = false;
      cancelAnimationFrame(cuadro);
      if (observador) observador.disconnect();
      else window.removeEventListener('resize', ajustar);
      controles.removeEventListener('start', alTocar);
      controles.dispose();
      for (const x of liberables) x.dispose();
      for (const promesa of texturas.values()) {
        promesa.then(({ imagen, mascara }) => {
          imagen?.dispose();
          mascara?.dispose();
        });
      }
      renderizador.dispose();
      renderizador.domElement.remove();
    },
  };
}

// Visor 3D del CU04: la malla de la ROI dentro del volumen de la imagen, con un corte axial
// que recorre el volumen. Arrastrar rota y la rueda acerca o aleja.
export default function Visor3D({ idTrabajo }) {
  const contenedor = useRef(null);
  const mandos = useRef(null);
  const [malla, setMalla] = useState(null);
  const [fallo, setFallo] = useState(false);
  const [falloCorte, setFalloCorte] = useState(false);
  const [indice, setIndice] = useState(0);
  const [solido, setSolido] = useState(true);
  const [girando, setGirando] = useState(() => !reducirMovimiento());

  useEffect(() => {
    let activo = true;
    setMalla(null);
    setFallo(false);
    setFalloCorte(false);
    obtenerMalla(idTrabajo)
      .then((m) => {
        if (!activo) return;
        if (Array.isArray(m?.volumen?.forma)) setIndice(Math.floor(m.volumen.forma[2] / 2)); // el corte del medio
        setMalla(m);
      })
      .catch(() => activo && setFallo(true));
    return () => {
      activo = false;
    };
  }, [idTrabajo]);

  useEffect(() => {
    if (!malla || malla.caras.length === 0 || !contenedor.current) return undefined;
    let escena;
    try {
      escena = montarEscena(contenedor.current, malla, idTrabajo, {
        giro: setGirando,
        falloCorte: () => setFalloCorte(true),
      });
    } catch {
      setFallo(true); // sin WebGL no hay vista 3D; la vista 2D sigue disponible
      return undefined;
    }
    mandos.current = escena;
    return () => {
      mandos.current = null;
      escena.liberar();
    };
  }, [malla, idTrabajo]);

  // La escena arranca en el corte del medio; estos efectos solo le pasan los cambios
  useEffect(() => {
    mandos.current?.mostrarCorte(indice);
  }, [indice]);
  useEffect(() => {
    mandos.current?.solido(solido);
  }, [solido]);
  useEffect(() => {
    mandos.current?.girar(girando);
  }, [girando]);

  const listo = Boolean(malla && malla.caras.length > 0 && !fallo);
  const vacia = malla && malla.caras.length === 0;
  const forma = Array.isArray(malla?.volumen?.forma) ? malla.volumen.forma : null;
  const cortes = forma ? forma[2] : 0;
  const conCorte = listo && cortes > 0;
  const mover = (paso) => setIndice((i) => Math.min(cortes - 1, Math.max(0, i + paso)));
  const vista = (nombre) => {
    mandos.current?.vista(nombre);
    setGirando(false);
  };

  return (
    <figure className="visor visor3d">
      <div className="visor-barra tarjeta" role="toolbar" aria-label="Controles de la vista 3D">
        {conCorte && (
          <div className="control-grupo">
            <label htmlFor="corte-3d" className="control-etiqueta">Corte</label>
            <button type="button" className="control-boton" onClick={() => mover(-1)} disabled={indice === 0} aria-label="Corte anterior">
              <Icono nombre="anterior" tamano={16} />
            </button>
            <span className="control-valor" aria-live="polite">{indice + 1} / {cortes}</span>
            <button type="button" className="control-boton" onClick={() => mover(1)} disabled={indice === cortes - 1} aria-label="Corte siguiente">
              <Icono nombre="siguiente" tamano={16} />
            </button>
            <input id="corte-3d" type="range" min="0" max={cortes - 1} value={indice}
              onChange={(e) => setIndice(Number(e.target.value))} />
          </div>
        )}
        <div className="control-grupo">
          <label htmlFor="malla-solida" className="control-etiqueta">Malla</label>
          <input id="malla-solida" className="interruptor" type="checkbox" role="switch" checked={solido}
            disabled={!listo} onChange={(e) => setSolido(e.target.checked)} />
          <span className="visor3d-estado">{solido ? 'Sólida' : 'Alambre'}</span>
        </div>
        <div className="control-grupo" role="group" aria-label="Vistas rápidas">
          <span className="control-etiqueta">Vista</span>
          <button type="button" className="btn visor3d-chip" disabled={!listo} onClick={() => vista('axial')}>Axial</button>
          <button type="button" className="btn visor3d-chip" disabled={!listo} onClick={() => vista('sagital')}>Sagital</button>
          <button type="button" className="btn visor3d-chip" disabled={!listo} onClick={() => vista('coronal')}>Coronal</button>
          <button type="button" className="control-boton" disabled={!listo} aria-label="Restablecer vista"
            title="Restablecer vista" onClick={() => mandos.current?.restablecer()}>
            <Icono nombre="reiniciar" tamano={16} />
          </button>
        </div>
        <div className="control-grupo">
          <button type="button" className="btn visor3d-chip" disabled={!listo}
            onClick={() => setGirando((g) => !g)}>
            {girando ? 'Pausar giro' : 'Reanudar giro'}
          </button>
        </div>
      </div>
      <div className="visor-lienzo visor-3d">
        <div className="visor3d-lienzo" ref={contenedor} />
        {!malla && !fallo && <p className="visor-nota" role="status">Cargando la vista 3D…</p>}
        {fallo && <p className="visor-nota" role="alert">No se pudo cargar la vista 3D.</p>}
        {vacia && <p className="visor-nota">La máscara no tiene región marcada.</p>}
        {listo && (
          <p className="visor3d-leyenda">
            <span className="visor3d-muestra" aria-hidden="true" />
            Malla de la ROI (mm)
            {conCorte && <> · Corte axial {indice + 1} / {cortes} · Volumen {forma[0]} × {forma[1]} × {forma[2]}</>}
          </p>
        )}
        {falloCorte && <p className="visor3d-aviso-corte" role="status">No se pudo cargar algún corte.</p>}
      </div>
      <figcaption className="nota">
        {conCorte
          ? 'La malla de la ROI está ubicada en milímetros dentro del volumen de la imagen (caja gris). El plano muestra un corte axial con el contorno de la ROI. Arrastra para rotar y usa la rueda para acercar o alejar.'
          : 'Superficie de la ROI en milímetros. Arrastra para rotar y usa la rueda para acercar o alejar.'}
      </figcaption>
    </figure>
  );
}
