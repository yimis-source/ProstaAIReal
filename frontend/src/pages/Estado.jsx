import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { obtenerEstudio, obtenerTrabajo, procesarEstudio } from '../api/cliente.js';
import { consultarTrabajo } from '../api/consultaPeriodica.js';
import { AVISO_EXPERIMENTAL, ESTADOS_FINALES, ETAPAS, capitalizar, formatearSegundos } from '../constantes.js';
import ErrorApi from '../components/ErrorApi.jsx';
import EncabezadoPagina from '../components/EncabezadoPagina.jsx';
import Etapas from '../components/Etapas.jsx';
import Icono from '../components/Iconos.jsx';
import EtiquetaEstado from '../components/EtiquetaEstado.jsx';
import Mensaje from '../components/Mensaje.jsx';
import Pasos from '../components/Pasos.jsx';

// El último trabajo del estudio (contrato 4.5: `trabajos` e `id_ultimo_trabajo`)
function ultimoTrabajo(estudio) {
  const trabajos = estudio.trabajos || [];
  return trabajos.find((t) => t.id === estudio.id_ultimo_trabajo) || trabajos[trabajos.length - 1] || null;
}

// Avance para la barra: etapas completadas sobre las 5 del pipeline
function avance(trabajo) {
  if (!trabajo) return 0;
  if (trabajo.estado === 'completado') return 100;
  const hechas = (trabajo.etapas || []).filter((e) => e.estado === 'completado').length;
  return Math.round((hechas / ETAPAS.length) * 100);
}

const HORA = new Intl.DateTimeFormat('es-CO', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
const DIA = new Intl.DateTimeFormat('es-CO', { day: 'numeric', month: 'short', year: 'numeric' });
const hora = (iso) => (iso ? HORA.format(new Date(iso)) : '—');

const sumaDuraciones = (trabajo) => (trabajo?.etapas || []).reduce((t, e) => t + (e.duracion_s || 0), 0);

// CU03: estado del estudio, botón «Procesar» (D-006) y progreso de las 5 etapas
export default function Estado() {
  const { id } = useParams();
  const [estudio, setEstudio] = useState(null);
  const [trabajo, setTrabajo] = useState(null);
  const [error, setError] = useState(null);
  const [enviando, setEnviando] = useState(false);

  useEffect(() => {
    let activo = true;
    setEstudio(null);
    setTrabajo(null);
    setError(null);
    obtenerEstudio(id)
      .then((d) => {
        if (!activo) return;
        setEstudio(d);
        setTrabajo(ultimoTrabajo(d));
      })
      .catch((e) => activo && setError(e));
    return () => {
      activo = false;
    };
  }, [id]);

  // Mientras el trabajo esté `pendiente` o `en proceso`, se consulta GET /api/trabajos/{id} cada 2 s
  const idActivo = trabajo && !ESTADOS_FINALES.includes(trabajo.estado) ? trabajo.id : null;
  useEffect(() => {
    if (idActivo === null) return undefined;
    return consultarTrabajo(idActivo, {
      obtener: obtenerTrabajo,
      alCambiar: (t) => {
        setError(null);
        setTrabajo(t);
      },
      alError: setError,
    });
  }, [idActivo]);

  async function procesar() {
    setEnviando(true);
    setError(null);
    try {
      setTrabajo(await procesarEstudio(id));
    } catch (e) {
      // 409: se muestra el mensaje de la API tal cual y se vuelve a leer el estudio por si ya
      // tiene un trabajo en curso (por ejemplo, abierto en otra pestaña) para seguir su progreso
      setError(e);
      if (e.estado === 409) {
        obtenerEstudio(id)
          .then((d) => {
            setEstudio(d);
            setTrabajo(ultimoTrabajo(d));
          })
          .catch(() => {});
      }
    } finally {
      setEnviando(false);
    }
  }

  const estado = trabajo ? trabajo.estado : estudio?.estado;
  const puedeProcesar =
    estudio && (trabajo ? trabajo.estado === 'fallido' : estudio.estado === 'listo para procesar');

  return (
    <section>
      <EncabezadoPagina titulo="Procesamiento del estudio" migas={[['Mis estudios', '/estudios'], ['Procesamiento']]}
        subtitulo="Consulta la ejecución y el estado de cada etapa del flujo experimental." />
      <Pasos actual={trabajo?.estado === 'completado' ? 3 : 2} />
      <ErrorApi error={error} />
      {!estudio && !error && <p className="nota" role="status">Consultando el estudio…</p>}
      {estudio && (
        <>
        <div className="aviso aviso-resultado" role="note">
          <span className="aviso-icono" aria-hidden="true">i</span>
          <p>{AVISO_EXPERIMENTAL}</p>
        </div>
        <div className="estado-grid">
        <div className="tarjeta detalle">
          <div className="detalle-cabeza">
            <div>
              <p className="codigo codigo-titulo">{estudio.codigo}</p>
              <p className="nota">Muestra de prueba · {estudio.formato} · código anónimo</p>
            </div>
            <EtiquetaEstado estado={estado} />
          </div>
          {/* La barra, el mensaje y las etapas están siempre en su sitio: al procesar solo cambian sus valores */}
          {estudio.estado !== 'no compatible' && (
            <div className={`progreso${trabajo && !ESTADOS_FINALES.includes(trabajo.estado) && avance(trabajo) === 0 ? ' progreso-indeterminado' : ''}`}>
              <div className="progreso-texto">
                <span>{!trabajo ? 'Listo para procesar'
                  : trabajo.estado === 'completado' ? 'Ejecución finalizada'
                    : trabajo.estado === 'fallido' ? 'Ejecución detenida'
                      : trabajo.estado === 'pendiente' ? 'En cola' : 'Procesando…'}</span>
                <span className="progreso-valor">{avance(trabajo)} %</span>
              </div>
              <div className={`progreso-barra${trabajo?.estado === 'fallido' ? ' progreso-error' : ''}`} role="progressbar"
                aria-valuemin={0} aria-valuemax={100} aria-valuenow={avance(trabajo)} aria-label="Avance del procesamiento">
                <span style={{ width: `${avance(trabajo)}%` }} />
              </div>
            </div>
          )}
          <div className="estado-mensaje">
            {estudio.estado === 'no compatible' && (
              <Mensaje tipo="info">El estudio no es compatible y no se puede procesar.</Mensaje>
            )}
            {!trabajo && estudio.estado === 'listo para procesar' && (
              <Mensaje tipo="ok">El estudio se cargó y está listo para procesar.</Mensaje>
            )}
            {trabajo && !ESTADOS_FINALES.includes(trabajo.estado) && (
              <Mensaje tipo="info">
                <span role="status">
                  {trabajo.estado === 'pendiente' ? 'En cola: el procesamiento empieza en breve.' : 'Procesando…'} La
                  pantalla se actualiza cada 2 segundos.
                </span>
              </Mensaje>
            )}
            {trabajo?.estado === 'fallido' && (
              <Mensaje>
                {trabajo.etapa_fallida && <strong>Falló la etapa «{capitalizar(trabajo.etapa_fallida)}». </strong>}
                {trabajo.mensaje_error || 'El procesamiento no se pudo completar.'} Puedes revisar el archivo y
                procesar de nuevo.
              </Mensaje>
            )}
            {trabajo?.estado === 'completado' && (
              <Mensaje tipo="ok">El procesamiento terminó. La región de interés está lista para revisar.</Mensaje>
            )}
          </div>
          {estudio.estado !== 'no compatible' && <Etapas etapas={trabajo?.etapas || []} />}
          {trabajo?.fecha_inicio && (
            <p className="detalle-pie">
              <Icono nombre="reloj" tamano={16} />
              {DIA.format(new Date(trabajo.fecha_inicio))} · Inicio {hora(trabajo.fecha_inicio)} · Fin {hora(trabajo.fecha_fin)}
            </p>
          )}
        </div>
        <aside className="estado-lado">
          <div className="tarjeta">
            <p className="tarjeta-titulo"><Icono nombre="reloj" tamano={18} /> Tiempo transcurrido</p>
            <p className="cifra-grande">{trabajo ? formatearSegundos(sumaDuraciones(trabajo)) : '—'}</p>
            <p className="tarjeta-titulo estado-objetivo">Objetivo de tiempo: ≤ 2 min</p>
            <p className="nota">Es una meta experimental, no una garantía. El tiempo puede variar según el archivo y
              los recursos disponibles.</p>
          </div>
          {trabajo?.estado === 'completado' && (
            <div className="tarjeta tarjeta-teal listo-comparar">
              <Icono nombre="marco" tamano={22} />
              <p className="tarjeta-titulo">Listo para comparar</p>
              <p>Abre el mismo corte con y sin la superposición de la ROI. La salida no implica certeza clínica.</p>
            </div>
          )}
        </aside>
        </div>
        <div className="estado-acciones">
          <p className="nota">
            {trabajo?.estado === 'completado' ? 'Las cinco etapas han finalizado. Revisa ahora la ROI experimental.'
              : trabajo?.estado === 'fallido' ? 'El procesamiento se detuvo. Puedes procesar de nuevo.'
                : trabajo ? 'El procesamiento corre en segundo plano; esta pantalla se actualiza sola.'
                  : 'Pulsa «Procesar» para empezar.'}
          </p>
          <div className="acciones">
            {/* Con el estudio completado, el paso siguiente es «Ver resultados» (HE-03) */}
            <button type="button" className={trabajo?.estado === 'completado' ? 'btn btn-apagado' : 'btn btn-primario'}
              onClick={procesar} disabled={!puedeProcesar || enviando}>
              <Icono nombre="reproducir" tamano={16} />{trabajo?.estado === 'fallido' ? 'Procesar de nuevo' : 'Procesar'}
            </button>
            {trabajo?.estado === 'completado' && (
              <Link className="btn btn-primario" to={`/estudios/${id}/roi`}><Icono nombre="flecha" tamano={18} />Ver resultados</Link>
            )}
          </div>
        </div>
        </>
      )}
    </section>
  );
}
