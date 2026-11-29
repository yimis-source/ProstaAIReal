import { Suspense, lazy, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { descargarResultado, obtenerEstudio, obtenerResultado } from '../api/cliente.js';
import EncabezadoPagina from '../components/EncabezadoPagina.jsx';
import { formatearSegundos } from '../constantes.js';
import ErrorApi from '../components/ErrorApi.jsx';
import Icono from '../components/Iconos.jsx';
import Mensaje from '../components/Mensaje.jsx';
import PanelExplicativo from '../components/PanelExplicativo.jsx';
import Pasos from '../components/Pasos.jsx';
import Visor from '../components/Visor.jsx';

// three.js solo se descarga al abrir la vista 3D
const Visor3D = lazy(() => import('../components/Visor3D.jsx'));

// El último trabajo `completado` del estudio (contrato 4.5); null si no hay ninguno
function ultimoCompletado(estudio) {
  const completados = (estudio.trabajos || []).filter((t) => t.estado === 'completado');
  if (completados.length === 0) return null;
  return completados.reduce((a, b) => (b.id > a.id ? b : a));
}

// CU04 (RF-13 a RF-17): región de interés superpuesta sobre los cortes del estudio
export default function Roi() {
  const { id } = useParams();
  const [resultado, setResultado] = useState(null);
  const [sinResultado, setSinResultado] = useState(false);
  const [error, setError] = useState(null);
  const [vista3D, setVista3D] = useState(false);
  const [descargando, setDescargando] = useState(false);

  useEffect(() => {
    let activo = true;
    setResultado(null);
    setSinResultado(false);
    setError(null);
    obtenerEstudio(id)
      .then((estudio) => {
        const trabajo = ultimoCompletado(estudio);
        if (!trabajo) {
          if (activo) setSinResultado(true);
          return null;
        }
        return obtenerResultado(trabajo.id).then((r) => activo && setResultado(r));
      })
      .catch((e) => activo && setError(e));
    return () => {
      activo = false;
    };
  }, [id]);

  // .zip con la máscara, la imagen de la ROI y el resumen; el nombre lleva el código anónimo
  async function descargar() {
    setDescargando(true);
    setError(null);
    try {
      await descargarResultado(resultado.id_trabajo, `${resultado.codigo}_trabajo-${resultado.id_trabajo}.zip`);
    } catch (e) {
      setError(e);
    } finally {
      setDescargando(false);
    }
  }

  return (
    <section>
      <EncabezadoPagina
        titulo="Visualizar y comparar ROI"
        subtitulo={resultado ? `${resultado.codigo} · Muestra de prueba · Serie T2 axial · Procesado en ${formatearSegundos(resultado.tiempo_total_s)}` : 'Resultado del procesamiento'}
        migas={[['Mis estudios', '/estudios'], ['Visualizar ROI']]}
      >
        <Link className="btn btn-secundario" to="/estudios"><Icono nombre="carpeta" tamano={18} />Mis estudios</Link>
      </EncabezadoPagina>
      <Pasos actual={3} />
      <ErrorApi error={error} />
      {!resultado && !sinResultado && !error && <p className="nota" role="status">Consultando el resultado…</p>}
      {sinResultado && (
        <Mensaje tipo="info">
          Este estudio todavía no tiene un procesamiento completado.{' '}
          <Link to={`/estudios/${id}/estado`}>Ver el estado del estudio</Link>
        </Mensaje>
      )}
      {resultado && (
        <>
          {/* RF-15: el aviso de la respuesta, en la pantalla de resultados además del aviso fijo del pie */}
          <div className="aviso aviso-resultado" role="note">
            <span className="aviso-icono" aria-hidden="true">i</span>
            <p>{resultado.aviso}</p>
          </div>
          <div className="roi-herramientas">
          <div className="roi-vistas segmentado" role="group" aria-label="Tipo de vista">
            <button type="button" className={`btn${vista3D ? '' : ' btn-primario'}`} aria-pressed={!vista3D} onClick={() => setVista3D(false)}>
              Vista 2D
            </button>
            <button type="button" className={`btn${vista3D ? ' btn-primario' : ''}`} aria-pressed={vista3D} onClick={() => setVista3D(true)}>
              Vista 3D
            </button>
          </div>
          <div className="roi-descarga">
            <span className="nota">Máscara de la ROI (NIfTI), imagen con el aviso y resumen, en un .zip.</span>
            <button type="button" className="btn btn-secundario" onClick={descargar} disabled={descargando}>
              {descargando ? 'Preparando la descarga…' : 'Descargar resultado'}
            </button>
          </div>
          </div>
          <div className="roi">
            {/* Al volver a 2D se desmonta el visor 3D y libera la geometría y el renderizador */}
            {vista3D ? (
              <Suspense fallback={<p className="nota" role="status">Cargando la vista 3D…</p>}>
                <Visor3D key={resultado.id_trabajo} idTrabajo={resultado.id_trabajo} />
              </Suspense>
            ) : (
              <Visor key={resultado.id_trabajo} idTrabajo={resultado.id_trabajo} cortes={resultado.cortes} />
            )}
            <PanelExplicativo resultado={resultado} />
          </div>
        </>
      )}
    </section>
  );
}
