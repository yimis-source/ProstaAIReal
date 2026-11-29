import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { listarEstudios } from '../api/historial.js';
import { useAuth } from '../auth/AuthContext.jsx';
import EncabezadoPagina from '../components/EncabezadoPagina.jsx';
import ErrorApi from '../components/ErrorApi.jsx';
import EtiquetaEstado from '../components/EtiquetaEstado.jsx';
import Icono from '../components/Iconos.jsx';

const FECHA = new Intl.DateTimeFormat('es-CO', { day: 'numeric', month: 'short', year: 'numeric' });
const HORA = new Intl.DateTimeFormat('es-CO', { hour: '2-digit', minute: '2-digit', hour12: false });

// «23 oct 2026 · 09:42», como en cu00_inicio.svg
function fechaCorta(iso) {
  if (!iso) return '—';
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return '—';
  return `${FECHA.format(d).replace(/\./g, '').replace(/ de /g, ' ')} · ${HORA.format(d)}`;
}

function Tarjeta({ num, icono, titulo, texto, enlace, ruta, nota }) {
  return (
    <section className="tarjeta tarjeta-paso" aria-labelledby={`tarjeta-${num}`}>
      <div className="tarjeta-cabeza">
        <span className="icono-caja"><Icono nombre={icono} tamano={22} /></span>
        <span className="tarjeta-num" aria-hidden="true">{num}</span>
      </div>
      <h2 id={`tarjeta-${num}`}>{titulo}</h2>
      <p className="tarjeta-texto">{texto}</p>
      <Link className="tarjeta-enlace" to={ruta}>{enlace} <Icono nombre="flecha" tamano={18} /></Link>
      <p className="tarjeta-nota">{nota}</p>
    </section>
  );
}

// Acción de cada fila: ver la ROI si ya terminó; si no, ir al estado para procesar o seguir el progreso
function Accion({ estudio }) {
  if (estudio.estado === 'completado') {
    return <Link className="enlace-accion" to={`/estudios/${estudio.id}/roi`}>Ver ROI <Icono nombre="diagonal" tamano={14} /></Link>;
  }
  if (estudio.estado === 'no compatible') return <span className="nota">—</span>;
  const texto = estudio.estado === 'listo para procesar' || estudio.estado === 'fallido' ? 'Procesar' : 'Ver estado';
  return <Link className="enlace-accion" to={`/estudios/${estudio.id}/estado`}>{texto} <Icono nombre="diagonal" tamano={14} /></Link>;
}

function Bienvenida() {
  return (
    <div className="tarjeta invitacion">
      <h2>Ingresa para empezar</h2>
      <p className="tarjeta-texto">
        Con tu alias académico puedes cargar estudios de prueba (NIfTI o DICOM en .zip), procesarlos y revisar la
        ROI calculada. No se piden nombre, correo ni otros datos personales.
      </p>
      <div className="acciones">
        <Link className="btn btn-primario" to="/acceso">Ingresar con mi alias</Link>
      </div>
    </div>
  );
}

// CU00: inicio con accesos rápidos, últimos estudios y acceso al asistente
export default function Inicio() {
  const { alias } = useAuth();
  const [estudios, setEstudios] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!alias) return undefined;
    let activo = true;
    setError(null);
    listarEstudios()
      .then((lista) => activo && setEstudios(lista))
      .catch((e) => activo && setError(e));
    return () => {
      activo = false;
    };
  }, [alias]);

  // La API los entrega del más reciente al más antiguo (contrato 4.10)
  const lista = estudios || [];
  const recientes = lista.slice(0, 5);
  const listos = lista.filter((e) => e.estado === 'listo para procesar').length;
  const enCurso = lista.find((e) => e.estado === 'listo para procesar' || e.estado === 'pendiente' || e.estado === 'en proceso');
  const ultimoRoi = lista.find((e) => e.estado === 'completado');

  return (
    <>
      <EncabezadoPagina titulo="Tu espacio de exploración"
        subtitulo="Del archivo de prueba a la comparación de ROI, en un mismo entorno.">
        <Link className="btn btn-primario" to={alias ? '/cargar' : '/acceso'}>
          <Icono nombre="mas" tamano={18} /> Cargar un estudio
        </Link>
      </EncabezadoPagina>

      <div className="banda-teal">
        <Icono nombre="matraz" tamano={22} />
        <div>
          <strong>Explora con muestras, no con datos personales</strong>
          <p>Las ROI generadas son experimentales. Úsalas para observar el flujo y sus limitaciones.</p>
        </div>
        <span className="banda-chip"><span className="punto" aria-hidden="true" />Uso académico</span>
      </div>

      {!alias && <Bienvenida />}

      <div className="tarjetas">
        <Tarjeta num="01" icono="subir" titulo="Cargar estudios"
          texto="Añade archivos de prueba y comprueba su validación antes de procesar."
          enlace="Cargar archivos" ruta={alias ? '/cargar' : '/acceso'} nota="NIfTI · DICOM en .zip" />
        <Tarjeta num="02" icono="flujo" titulo="Procesar un estudio"
          texto="Revisa las etapas de preparación, análisis de IA y generación de ROI."
          enlace="Ir a procesamiento" ruta={enCurso ? `/estudios/${enCurso.id}/estado` : '/estudios'}
          nota={alias && estudios ? `${listos} ${listos === 1 ? 'estudio preparado' : 'estudios preparados'}` : 'Requiere sesión'} />
        <Tarjeta num="03" icono="marco" titulo="Visualizar ROI"
          texto="Compara la imagen original y su ROI en visores sincronizados, corte a corte o en 3D."
          enlace="Abrir comparador" ruta={ultimoRoi ? `/estudios/${ultimoRoi.id}/roi` : '/estudios'}
          nota={ultimoRoi ? `${ultimoRoi.codigo} disponible` : 'Aún sin resultados'} />
      </div>

      {alias && (
        <>
          <div className="encabezado-seccion">
            <div>
              <h2 className="titulo-seccion">Últimos estudios</h2>
              <p className="subtitulo">Continúa desde tu actividad más reciente.</p>
            </div>
            <Link className="btn btn-secundario" to="/estudios"><Icono nombre="diagonal" tamano={18} /> Ver todos los estudios</Link>
          </div>

          <ErrorApi error={error} />
          {estudios === null && !error && <p className="nota" role="status">Cargando estudios…</p>}
          {estudios && recientes.length === 0 && (
            <p className="tarjeta nota">Todavía no has cargado estudios. Empieza por «Cargar un estudio».</p>
          )}
          {recientes.length > 0 && (
            <div className="tabla-scroll">
              <table className="tabla">
                <caption className="oculto">Los 5 estudios más recientes</caption>
                <thead>
                  <tr><th scope="col">ID anónimo</th><th scope="col">Fecha de carga</th><th scope="col">Estado</th><th scope="col">Dice</th><th scope="col">Acción</th></tr>
                </thead>
                <tbody>
                  {recientes.map((e) => (
                    <tr key={e.id}>
                      <td>
                        <div className="celda-id">
                          <Icono nombre="archivos" tamano={20} />
                          <div><span className="id">{e.codigo}</span><span className="sub">Muestra de prueba · {e.formato}</span></div>
                        </div>
                      </td>
                      <td>{fechaCorta(e.fecha_carga)}</td>
                      <td><EtiquetaEstado estado={e.estado} /></td>
                      <td>{e.dice === null || e.dice === undefined ? '—' : e.dice.toFixed(3).replace('.', ',')}</td>
                      <td><Accion estudio={e} /></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}

      <p className="ayuda-asistente">
        <Icono nombre="conversa" tamano={18} />
        ¿Primera vez aquí? El Asistente IA puede orientarte sobre el uso de la app.
        <Link to="/asistente" className="enlace-accion">Abrir asistente <Icono nombre="flecha" tamano={14} /></Link>
      </p>
    </>
  );
}
