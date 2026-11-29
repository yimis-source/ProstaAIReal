import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { eliminarEstudio } from '../api/cliente.js';
import { listarEstudios } from '../api/historial.js';
import { AVISO_EXPERIMENTAL } from '../constantes.js';
import EncabezadoPagina from '../components/EncabezadoPagina.jsx';
import ErrorApi from '../components/ErrorApi.jsx';
import EtiquetaEstado from '../components/EtiquetaEstado.jsx';
import Icono from '../components/Iconos.jsx';
import { useAuth } from '../auth/AuthContext.jsx';
import './MisEstudios.css';

const FECHA = new Intl.DateTimeFormat('es-CO', { dateStyle: 'medium', timeStyle: 'short' });
const METRICA = new Intl.NumberFormat('es-CO', { minimumFractionDigits: 3, maximumFractionDigits: 3 });

const fecha = (iso) => (iso ? FECHA.format(new Date(iso)) : '—');
const metrica = (valor) => (valor === null || valor === undefined ? '—' : METRICA.format(valor));
// Con un trabajo activo la API responde 409: el botón se deshabilita
const procesando = (estado) => estado === 'pendiente' || estado === 'en proceso';

// Pestañas de cu05_estudios.svg: filtran por estado sin pedir nada nuevo a la API
const FILTROS = [
  ['todos', 'Todos', () => true],
  ['completado', 'Completados', (e) => e.estado === 'completado'],
  ['listo', 'Listos para procesar', (e) => e.estado === 'listo para procesar'],
  ['no compatible', 'No compatibles', (e) => e.estado === 'no compatible' || e.estado === 'fallido'],
];

const POR_PAGINA = 8;

// CU05 (RF-19): historial de los estudios del usuario, del más reciente al más antiguo
export default function MisEstudios() {
  const { cerrar } = useAuth();
  const [estudios, setEstudios] = useState(null);
  const [error, setError] = useState(null);
  const [eliminando, setEliminando] = useState(null);
  const [filtro, setFiltro] = useState('todos');
  const [busqueda, setBusqueda] = useState('');
  const [periodo, setPeriodo] = useState('todas');
  const [pagina, setPagina] = useState(1);
  const visibles = useMemo(() => {
    if (!estudios) return [];
    const [, , cumple] = FILTROS.find(([clave]) => clave === filtro);
    const texto = busqueda.trim().toUpperCase();
    const desde = periodo === 'hoy' ? new Date(new Date().setHours(0, 0, 0, 0))
      : periodo === 'semana' ? new Date(Date.now() - 7 * 864e5) : null;
    return estudios.filter((e) => cumple(e) && (!texto || e.codigo.toUpperCase().includes(texto))
      && (!desde || new Date(e.fecha_carga) >= desde));
  }, [estudios, filtro, busqueda, periodo]);
  const paginas = Math.max(1, Math.ceil(visibles.length / POR_PAGINA));
  const actual = Math.min(pagina, paginas);
  const enPagina = visibles.slice((actual - 1) * POR_PAGINA, actual * POR_PAGINA);
  const cuenta = (clave) => (estudios || []).filter(FILTROS.find(([c]) => c === clave)[2]).length;

  useEffect(() => {
    let activo = true;
    listarEstudios()
      .then((lista) => activo && setEstudios(lista))
      .catch((e) => {
        if (!activo) return;
        // Token vencido o no válido: igual que el resto de pantallas, se vuelve a /acceso
        if (e.estado === 401) cerrar('Tu sesión terminó. Vuelve a ingresar.');
        else setError(e);
      });
    return () => {
      activo = false;
    };
  }, [cerrar]);

  async function eliminar(estudio) {
    if (!window.confirm(`¿Eliminar el estudio ${estudio.codigo}? Se borran sus archivos y resultados y no se puede deshacer.`)) return;
    setEliminando(estudio.id);
    setError(null);
    try {
      await eliminarEstudio(estudio.id);
      setEstudios((lista) => lista.filter((e) => e.id !== estudio.id));
    } catch (e) {
      if (e.estado === 401) cerrar('Tu sesión terminó. Vuelve a ingresar.');
      else setError(e);
    } finally {
      setEliminando(null);
    }
  }

  const vacio = estudios !== null && estudios.length === 0;

  return (
    <section>
      <EncabezadoPagina titulo="Mis estudios" migas={[['Mis estudios']]}
        subtitulo="Consulta tus estudios de prueba y retoma la exploración de sus ROI.">
        {!vacio && <Link className="btn btn-primario" to="/cargar"><Icono nombre="mas" tamano={18} />Cargar un estudio</Link>}
      </EncabezadoPagina>
      <div className="aviso aviso-resultado" role="note">
        <span className="aviso-icono" aria-hidden="true">i</span>
        <p>{AVISO_EXPERIMENTAL}</p>
      </div>
      <ErrorApi error={error} />
      {estudios === null && !error && (
        <div className="resumen-cifras" role="status" aria-label="Consultando tus estudios">
          {[0, 1, 2].map((i) => <div key={i} className="esqueleto cifra-esqueleto" />)}
        </div>
      )}

      {vacio && (
        <div className="tarjeta historial-vacio">
          <span className="icono-caja"><Icono nombre="carpeta" tamano={22} /></span>
          <h2>Aún no hay estudios</h2>
          <p>Carga tu primer estudio de prueba para recorrer el flujo de procesamiento y ver la ROI calculada.</p>
          <p className="acciones">
            <Link className="btn btn-primario" to="/cargar">Cargar estudio</Link>
          </p>
          <p className="nota">Solo archivos de prueba (NIfTI o DICOM en .zip), sin datos personales.</p>
        </div>
      )}

      {estudios && estudios.length > 0 && (
        <>
          <div className="resumen-cifras">
            <div className="tarjeta cifra">
              <div><p className="cifra-titulo">Estudios de prueba</p><p className="cifra-valor">{String(estudios.length).padStart(2, '0')}</p><p className="nota">Identificadores anónimos</p></div>
              <span className="icono-caja"><Icono nombre="archivos" tamano={20} /></span>
            </div>
            <div className="tarjeta cifra">
              <div><p className="cifra-titulo">ROI disponibles</p><p className="cifra-valor">{String(cuenta('completado')).padStart(2, '0')}</p><p className="nota">Salidas experimentales</p></div>
              <span className="icono-caja"><Icono nombre="marco" tamano={20} /></span>
            </div>
            <div className="tarjeta cifra">
              <div><p className="cifra-titulo">Listos para procesar</p><p className="cifra-valor">{String(cuenta('listo')).padStart(2, '0')}</p><p className="nota">Esperan «Procesar»</p></div>
              <span className="icono-caja"><Icono nombre="flujo" tamano={20} /></span>
            </div>
          </div>
          <div className="pestanas" role="tablist" aria-label="Filtrar por estado">
            {FILTROS.map(([clave, texto]) => (
              <button key={clave} type="button" role="tab" aria-selected={filtro === clave}
                className={`pestana${filtro === clave ? ' pestana-activa' : ''}`} onClick={() => { setFiltro(clave); setPagina(1); }}>
                {texto} ({cuenta(clave)})
              </button>
            ))}
          </div>
          <div className="historial-filtros">
            <label className="buscador">
              <Icono nombre="buscar" tamano={18} />
              <span className="oculto">Buscar por código anónimo</span>
              <input type="search" placeholder="Buscar por código anónimo" value={busqueda} onChange={(e) => { setBusqueda(e.target.value); setPagina(1); }} />
            </label>
            <label className="selector-filtro">
              <span className="oculto">Fecha de carga</span>
              <select value={periodo} onChange={(e) => { setPeriodo(e.target.value); setPagina(1); }}>
                <option value="todas">Todas las fechas</option>
                <option value="hoy">Hoy</option>
                <option value="semana">Últimos 7 días</option>
              </select>
            </label>
            <span className="nota orden"><Icono nombre="orden" tamano={16} /> Más recientes primero</span>
          </div>
          <div className="tabla-scroll">
            <table className="tabla">
              <thead>
                <tr>
                  <th scope="col">Código anónimo</th>
                  <th scope="col">Fecha de carga</th>
                  <th scope="col">Estado</th>
                  <th scope="col">Dice</th>
                  <th scope="col">Acción</th>
                </tr>
              </thead>
              <tbody>
                {enPagina.map((e) => (
                  <tr key={e.id}>
                    <td>
                      <span className="celda-id">
                        <Icono nombre="archivos" tamano={20} />
                        <span><span className="id">{e.codigo}</span><span className="sub">Muestra de prueba · {e.formato}</span></span>
                      </span>
                    </td>
                    <td>{fecha(e.fecha_carga)}</td>
                    <td><EtiquetaEstado estado={e.estado} /></td>
                    <td>{metrica(e.dice)}</td>
                    <td>
                      {/* Con el estudio completado se va directo a la ROI (HE-10) */}
                      {e.estado === 'completado' ? (
                        <Link className="enlace-accion" to={`/estudios/${e.id}/roi`} aria-label={`Ver la ROI de ${e.codigo}`}>
                          Ver ROI <Icono nombre="diagonal" tamano={14} />
                        </Link>
                      ) : null}
                      <Link className="enlace-accion historial-estado-enlace" to={`/estudios/${e.id}/estado`} aria-label={`Ver estado de ${e.codigo}`}>
                        Ver estado <Icono nombre="diagonal" tamano={14} />
                      </Link>
                      <button
                        type="button"
                        className="historial-eliminar"
                        onClick={() => eliminar(e)}
                        disabled={procesando(e.estado) || eliminando !== null}
                        title={procesando(e.estado) ? 'Espera a que termine el procesamiento' : undefined}
                        aria-label={`Eliminar ${e.codigo}`}
                      >
                        {eliminando === e.id ? 'Eliminando…' : 'Eliminar'}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            {visibles.length === 0 && <p className="nota historial-sin-resultados">Ningún estudio coincide con el filtro.</p>}
          </div>
          <div className="paginacion">
            <span className="nota">
              Mostrando {visibles.length ? (actual - 1) * POR_PAGINA + 1 : 0}–{(actual - 1) * POR_PAGINA + enPagina.length} de {visibles.length} estudios
            </span>
            <div className="paginacion-botones">
              <button type="button" className="btn btn-apagado" disabled={actual === 1} onClick={() => setPagina(actual - 1)}>
                <Icono nombre="anterior" tamano={16} />Anterior
              </button>
              <span className="paginacion-actual">{actual}</span>
              <button type="button" className="btn btn-apagado" disabled={actual === paginas} onClick={() => setPagina(actual + 1)}>
                <Icono nombre="siguiente" tamano={16} />Siguiente
              </button>
            </div>
          </div>
          <p className="nota historial-pie"><span className="aviso-icono" aria-hidden="true">i</span> «—» en Dice indica que el estudio aún no tiene resultado o que se cargó sin máscara de referencia.</p>
        </>
      )}
    </section>
  );
}
