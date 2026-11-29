import { useEffect, useState } from 'react';
import { obtenerCorte } from '../api/cliente.js';
import Icono from './Iconos.jsx';

// Pide un PNG del corte con el token (contrato 4.9) y lo deja como URL local para el <img>
function useCapa(idTrabajo, indice, capa) {
  const [url, setUrl] = useState(null);
  const [fallo, setFallo] = useState(false);
  useEffect(() => {
    let activo = true;
    let actual = null;
    setFallo(false);
    obtenerCorte(idTrabajo, indice, capa)
      .then((blob) => {
        if (!activo) return;
        actual = URL.createObjectURL(blob);
        setUrl(actual);
      })
      .catch(() => activo && setFallo(true));
    // Al cambiar de corte o salir de la pantalla se libera la URL del PNG anterior
    return () => {
      activo = false;
      if (actual) URL.revokeObjectURL(actual);
    };
  }, [idTrabajo, indice, capa]);
  return { url, fallo };
}

const ZOOM_MIN = 1;
const ZOOM_MAX = 3;

// Un panel del comparador: el mismo corte y el mismo zoom en los dos; la ROI solo en el segundo
function Panel({ titulo, icono, imagen, mascara, indice, cortes, zoom, mostrarRoi, opacidad }) {
  const conRoi = Boolean(mascara);
  return (
    <div className="visor-panel">
      <div className="visor-panel-cabeza">
        <span className="visor-panel-titulo"><Icono nombre={icono} tamano={18} /> {titulo}</span>
        <span className="visor-panel-nota">Muestra de prueba</span>
      </div>
      <div className="visor-lienzo">
        <div className="visor-zoom" style={{ transform: `scale(${zoom})` }}>
          {imagen.url && <img src={imagen.url} alt={`Corte axial ${indice + 1} de ${cortes}${conRoi ? ', con la ROI' : ''}`} />}
          {conRoi && mascara.url && (
            <img className="visor-capa" src={mascara.url} alt="" hidden={!mostrarRoi} style={{ opacity: opacidad }} />
          )}
        </div>
        <span className="visor-marca visor-marca-a" aria-hidden="true">A</span>
        <span className="visor-marca visor-marca-r" aria-hidden="true">R</span>
        <span className="visor-sincro" aria-hidden="true"><Icono nombre="enlace" tamano={12} /> Sincronizado</span>
        {!imagen.url && !imagen.fallo && <p className="visor-nota" role="status">Cargando corte…</p>}
        {(imagen.fallo || mascara?.fallo) && <p className="visor-nota" role="alert">No se pudo cargar el corte.</p>}
      </div>
      <div className="visor-panel-pie">
        <span>T2 axial · Corte {indice + 1} / {cortes}</span>
        {conRoi
          ? <span className={mostrarRoi ? 'visor-pie-roi' : undefined}>{mostrarRoi ? <><span className="punto" aria-hidden="true" />ROI experimental · {Math.round(opacidad * 100)} %</> : 'ROI oculta'}</span>
          : <span>Sin superposición</span>}
      </div>
    </div>
  );
}

// Visor del CU04 (RF-13, RF-14), comparador de cu04_roi.svg: «Original» y «Original + ROI» con el mismo corte
// y el mismo zoom. El interruptor «ROI» solo oculta o muestra la capa ya descargada.
export default function Visor({ idTrabajo, cortes }) {
  const [indice, setIndice] = useState(Math.floor(cortes / 2));
  const [mostrarRoi, setMostrarRoi] = useState(true);
  const [opacidad, setOpacidad] = useState(0.45);
  const [zoom, setZoom] = useState(1);
  const imagen = useCapa(idTrabajo, indice, 'imagen');
  const mascara = useCapa(idTrabajo, indice, 'mascara');
  const mover = (paso) => setIndice((i) => Math.min(cortes - 1, Math.max(0, i + paso)));
  const cambiarZoom = (paso) => setZoom((z) => Math.min(ZOOM_MAX, Math.max(ZOOM_MIN, z + paso)));

  return (
    <figure className="visor">
      <figcaption className="visor-barra tarjeta">
        <div className="control-grupo">
          <label htmlFor="corte" className="control-etiqueta">Corte</label>
          <button type="button" className="control-boton" onClick={() => mover(-1)} disabled={indice === 0} aria-label="Corte anterior">
            <Icono nombre="anterior" tamano={16} />
          </button>
          <span className="control-valor" aria-live="polite">{indice + 1} / {cortes}</span>
          <button type="button" className="control-boton" onClick={() => mover(1)} disabled={indice === cortes - 1} aria-label="Corte siguiente">
            <Icono nombre="siguiente" tamano={16} />
          </button>
          <input id="corte" type="range" min="0" max={cortes - 1} value={indice} onChange={(e) => setIndice(Number(e.target.value))} />
        </div>
        <div className="control-grupo">
          <label htmlFor="mostrar-roi" className="control-etiqueta">ROI</label>
          <input id="mostrar-roi" className="interruptor" type="checkbox" role="switch" checked={mostrarRoi}
            onChange={(e) => setMostrarRoi(e.target.checked)} />
        </div>
        <div className="control-grupo">
          <label htmlFor="opacidad" className="control-etiqueta">Opacidad</label>
          <input id="opacidad" type="range" min="0" max="1" step="0.05" value={opacidad} disabled={!mostrarRoi}
            onChange={(e) => setOpacidad(Number(e.target.value))} />
          <span className="control-valor control-valor-teal">{Math.round(opacidad * 100)} %</span>
        </div>
        <div className="control-grupo">
          <span className="control-etiqueta">Zoom</span>
          <button type="button" className="control-boton" onClick={() => cambiarZoom(-0.25)} disabled={zoom <= ZOOM_MIN} aria-label="Alejar">
            <Icono nombre="menos" tamano={16} />
          </button>
          <span className="control-valor">{Math.round(zoom * 100)} %</span>
          <button type="button" className="control-boton" onClick={() => cambiarZoom(0.25)} disabled={zoom >= ZOOM_MAX} aria-label="Acercar">
            <Icono nombre="mas" tamano={16} />
          </button>
          <button type="button" className="control-boton" onClick={() => setZoom(1)} disabled={zoom === 1} aria-label="Restablecer el zoom">
            <Icono nombre="reiniciar" tamano={16} />
          </button>
        </div>
      </figcaption>
      <div className="visor-comparador">
        <Panel titulo="Original" icono="imagen" imagen={imagen} indice={indice} cortes={cortes} zoom={zoom} />
        <Panel titulo="Original + ROI" icono="marco" imagen={imagen} mascara={mascara} indice={indice} cortes={cortes}
          zoom={zoom} mostrarRoi={mostrarRoi} opacidad={opacidad} />
      </div>
      <p className="visor-explicacion">
        <Icono nombre="enlace" tamano={14} />
        <span>Misma imagen, mismo corte y mismo zoom en ambos paneles. La ROI solo se superpone en el segundo visor.</span>
        <span className="visor-explicacion-chip"><span className="punto" aria-hidden="true" />Salida no validada</span>
      </p>
    </figure>
  );
}
