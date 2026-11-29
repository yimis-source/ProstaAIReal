import { NavLink, Outlet } from 'react-router-dom';
import Asistente from './Asistente.jsx';
import Aviso from './Aviso.jsx';
import EstadoApi from './EstadoApi.jsx';
import Logo from './Logo.jsx';
import { useAuth } from '../auth/AuthContext.jsx';

// «Acceso» solo sin sesión: con la sesión iniciada no hay nada que hacer ahí
const ENLACES = [
  ['/', 'Inicio'],
  ['/acceso', 'Acceso', { soloSinSesion: true }],
  ['/cargar', 'Cargar estudio'],
  ['/estudios', 'Mis estudios'],
  ['/asistente', 'Asistente'],
];

// Marco común: encabezado con navegación, contenido y aviso fijo
export default function Layout() {
  const { alias, cerrar } = useAuth();
  return (
    <div className="marco">
      <header className="cabecera">
        <NavLink to="/" className="logo-enlace" aria-label="Prosta-AI, ir al inicio"><Logo /></NavLink>
        <nav aria-label="Principal">
          <ul className="menu">
            {ENLACES.filter(([, , opciones]) => !(alias && opciones?.soloSinSesion)).map(([ruta, texto]) => (
              <li key={ruta}>
                <NavLink to={ruta} end={ruta === '/' || ruta === '/estudios'}>{texto}</NavLink>
              </li>
            ))}
          </ul>
        </nav>
        <EstadoApi />
        {alias && (
          <span className="sesion">
            Sesión: <strong>{alias}</strong>
            <button type="button" className="enlace" onClick={() => cerrar()}>Cerrar sesión</button>
          </span>
        )}
      </header>
      <main id="principal">
        <Outlet />
      </main>
      {/* CU06: asistente de orientación, solo con sesión */}
      {alias && <Asistente />}
      <footer className="pie">
        <Aviso />
      </footer>
    </div>
  );
}
