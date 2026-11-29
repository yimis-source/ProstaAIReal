import { useEffect } from 'react';
import { Link, NavLink, Outlet, matchPath, useLocation } from 'react-router-dom';
import Asistente from './Asistente.jsx';
import Aviso from './Aviso.jsx';
import EstadoApi from './EstadoApi.jsx';
import Icono from './Iconos.jsx';
import Logo from './Logo.jsx';
import { useAuth } from '../auth/AuthContext.jsx';

const CLAVE_ULTIMO = 'prosta-ultimo-estudio';

// El estudio abierto (o el último que se abrió en esta pestaña) para «Procesamiento» y «Visualizar ROI»
function useEstudioActual() {
  const { pathname } = useLocation();
  const coincide = matchPath('/estudios/:id/*', pathname);
  const id = coincide?.params.id;
  useEffect(() => {
    if (!id) return;
    try {
      sessionStorage.setItem(CLAVE_ULTIMO, id);
    } catch {
      /* sin almacenamiento: se usa solo la ruta actual */
    }
  }, [id]);
  if (id) return id;
  try {
    return sessionStorage.getItem(CLAVE_ULTIMO);
  } catch {
    return null;
  }
}

// Marco común con la barra lateral de los diseños (cu00 a cu06): espacio de trabajo, barra superior y aviso fijo
export default function Layout() {
  const { alias, cerrar } = useAuth();
  const { pathname } = useLocation();
  const estudio = useEstudioActual();

  // «Acceso» solo sin sesión (D-042); «Procesamiento» y «Visualizar ROI» van al estudio abierto o a la lista
  const enlaces = [
    { ruta: '/', texto: 'Inicio', icono: 'inicio', fin: true },
    !alias && { ruta: '/acceso', texto: 'Acceso', icono: 'entrar' },
    { ruta: '/cargar', texto: 'Cargar estudios', icono: 'subir' },
    { ruta: estudio ? `/estudios/${estudio}/estado` : '/estudios', texto: 'Procesamiento', icono: 'flujo',
      activo: /\/estudios\/[^/]+\/estado$/.test(pathname) },
    { ruta: estudio ? `/estudios/${estudio}/roi` : '/estudios', texto: 'Visualizar ROI', icono: 'marco',
      activo: /\/estudios\/[^/]+\/roi$/.test(pathname) },
    { ruta: '/estudios', texto: 'Mis estudios', icono: 'carpeta', fin: true },
    { ruta: '/asistente', texto: 'Asistente IA', icono: 'conversa' },
  ].filter(Boolean);

  return (
    <div className="marco">
      <aside className="lateral" aria-label="Espacio de trabajo">
        <Link to="/" className="logo-enlace" aria-label="Prosta-AI, ir al inicio"><Logo /></Link>
        <p className="lateral-sub">Laboratorio académico</p>
        <nav aria-label="Principal">
          <p className="lateral-titulo">Espacio de trabajo</p>
          <ul className="menu">
            {enlaces.map(({ ruta, texto, icono, fin, activo }) => (
              <li key={texto}>
                <NavLink
                  to={ruta}
                  end={fin}
                  className={({ isActive }) => ((activo ?? isActive) ? 'active' : '')}
                >
                  <Icono nombre={icono} tamano={20} />
                  <span>{texto}</span>
                </NavLink>
              </li>
            ))}
          </ul>
        </nav>
        <div className="lateral-pie">
          <div className="lateral-entorno">
            <strong><span className="punto" aria-hidden="true" />Entorno experimental</strong>
            <span>Solo uso académico</span>
          </div>
          {alias && (
            <button type="button" className="lateral-salir" onClick={() => cerrar()}>
              <Icono nombre="salir" tamano={18} /> Cerrar sesión
            </button>
          )}
        </div>
      </aside>
      <div className="contenido">
        <header className="barra-superior">
          <EstadoApi />
          <span className="chip-teal"><span className="punto" aria-hidden="true" />Muestras de prueba</span>
          <span className="sesion">
            <Icono nombre="candado" tamano={16} />
            {alias ? <>Sesión: <strong>{alias}</strong></> : 'Sesión académica'}
          </span>
        </header>
        {/* La clave reinicia la animación de entrada en cada cambio de pantalla */}
        <main id="principal" key={pathname} className="pagina-entrada">
          <Outlet />
        </main>
      </div>
      {/* CU06: asistente de orientación, solo con sesión */}
      {alias && <Asistente />}
      <footer className="pie">
        <Aviso />
      </footer>
    </div>
  );
}
