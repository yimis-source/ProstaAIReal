import { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { obtenerMalla } from '../api/cliente.js';

const COLOR_ROI = 0x2dd4bf; // el mismo verde azulado de la capa de la ROI en 2D

// Geometría de three.js a partir de la malla de la API (vértices en mm, caras triangulares)
function geometriaDe(malla) {
  const geometria = new THREE.BufferGeometry();
  geometria.setAttribute('position', new THREE.Float32BufferAttribute(malla.vertices.flat(), 3));
  geometria.setIndex(malla.caras.flat()); // three elige índices de 16 o 32 bits según el tamaño
  geometria.computeVertexNormals();
  geometria.computeBoundingBox();
  return geometria;
}

// Dibuja la escena en el contenedor y devuelve la función que libera todo al salir
function montarEscena(contenedor, malla) {
  const ancho = contenedor.clientWidth || 640;
  const alto = contenedor.clientHeight || 420;
  const renderizador = new THREE.WebGLRenderer({ antialias: true });
  renderizador.setPixelRatio(window.devicePixelRatio || 1);
  renderizador.setSize(ancho, alto);
  renderizador.setClearColor(0x141414);
  contenedor.appendChild(renderizador.domElement);

  const escena = new THREE.Scene();
  const geometria = geometriaDe(malla);
  const material = new THREE.MeshPhongMaterial({ color: COLOR_ROI, shininess: 30, side: THREE.DoubleSide });
  const objeto = new THREE.Mesh(geometria, material);
  // Centro de la malla en el origen para rotar alrededor de la ROI
  const caja = geometria.boundingBox;
  const centro = caja.getCenter(new THREE.Vector3());
  const tamano = caja.getSize(new THREE.Vector3());
  objeto.position.copy(centro).negate();
  escena.add(objeto);

  escena.add(new THREE.AmbientLight(0xffffff, 0.45));
  const luz = new THREE.DirectionalLight(0xffffff, 1.1);
  escena.add(luz);

  const radio = Math.max(tamano.x, tamano.y, tamano.z, 1);
  const camara = new THREE.PerspectiveCamera(40, ancho / alto, radio / 100, radio * 20);
  // RAS: z hacia arriba; la cámara mira desde delante (anterior) y un poco de lado
  camara.up.set(0, 0, 1);
  camara.position.set(radio * 0.9, radio * 1.6, radio * 0.6);
  camara.add(luz); // la luz sigue a la cámara al rotar
  luz.position.set(0, 0, 1);
  escena.add(camara);

  const controles = new OrbitControls(camara, renderizador.domElement);
  controles.enableDamping = true;
  controles.minDistance = radio * 0.5;
  controles.maxDistance = radio * 8;

  let cuadro = 0;
  const animar = () => {
    cuadro = requestAnimationFrame(animar);
    controles.update();
    renderizador.render(escena, camara);
  };
  animar();

  const ajustar = () => {
    const w = contenedor.clientWidth || ancho;
    const h = contenedor.clientHeight || alto;
    camara.aspect = w / h;
    camara.updateProjectionMatrix();
    renderizador.setSize(w, h);
  };
  window.addEventListener('resize', ajustar);

  return () => {
    cancelAnimationFrame(cuadro);
    window.removeEventListener('resize', ajustar);
    controles.dispose();
    geometria.dispose();
    material.dispose();
    renderizador.dispose();
    renderizador.domElement.remove();
  };
}

// Visor 3D del CU04: superficie de la ROI; arrastrar rota, la rueda acerca o aleja
export default function Visor3D({ idTrabajo }) {
  const contenedor = useRef(null);
  const [malla, setMalla] = useState(null);
  const [fallo, setFallo] = useState(false);

  useEffect(() => {
    let activo = true;
    setMalla(null);
    setFallo(false);
    obtenerMalla(idTrabajo)
      .then((m) => activo && setMalla(m))
      .catch(() => activo && setFallo(true));
    return () => {
      activo = false;
    };
  }, [idTrabajo]);

  useEffect(() => {
    if (!malla || malla.caras.length === 0 || !contenedor.current) return undefined;
    return montarEscena(contenedor.current, malla);
  }, [malla]);

  const vacia = malla && malla.caras.length === 0;
  return (
    <figure className="visor tarjeta">
      <div className="visor-lienzo visor-3d" ref={contenedor}>
        {!malla && !fallo && <p className="visor-nota" role="status">Cargando la vista 3D…</p>}
        {fallo && <p className="visor-nota" role="alert">No se pudo cargar la vista 3D.</p>}
        {vacia && <p className="visor-nota">La máscara no tiene región marcada.</p>}
      </div>
      <figcaption className="nota">
        Superficie de la ROI en milímetros. Arrastra para rotar y usa la rueda para acercar o alejar.
      </figcaption>
    </figure>
  );
}
