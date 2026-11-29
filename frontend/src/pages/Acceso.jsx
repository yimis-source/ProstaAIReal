import { useEffect, useRef, useState } from 'react';
import { Navigate, useLocation, useNavigate } from 'react-router-dom';
import { acceder, verificarAlias } from '../api/cliente.js';
import { useAuth } from '../auth/AuthContext.jsx';
import ErrorApi from '../components/ErrorApi.jsx';
import Icono from '../components/Iconos.jsx';
import Logo from '../components/Logo.jsx';
import Mensaje from '../components/Mensaje.jsx';
import './Acceso.css';

// Mismo patrón que la API (contrato 4.2)
const PATRON_ALIAS = /^[A-Za-z0-9_.-]{3,30}$/;
const NOMBRES = { alias: 'Usuario', contrasena: 'Contraseña', confirmacion: 'Verificar contraseña' };
// Duración de la bienvenida tras crear la cuenta (máximo 900 ms)
const DURACION_BIENVENIDA = 850;

// Fuerza orientativa de la contraseña: 0 vacía, 1 corta (< 8, la API la rechaza), 2 aceptable, 3 buena
function medirFuerza(clave) {
  if (!clave) return 0;
  if (clave.length < 8) return 1;
  const tipos = [/[a-z]/, /[A-Z]/, /\d/, /[^A-Za-z0-9]/].filter((r) => r.test(clave)).length;
  return clave.length >= 12 || tipos >= 3 ? 3 : 2;
}
const TEXTOS_FUERZA = [
  'Mínimo 8 caracteres.',
  'corta (usa al menos 8 caracteres).',
  'aceptable.',
  'buena.',
];

function sinMovimiento() {
  return typeof window !== 'undefined' && window.matchMedia
    && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
}

// Caja de un campo con su ícono; tiembla cuando `temblor` está activo
function Caja({ icono, error, temblor, onFinTemblor, children }) {
  const clases = ['acceso-caja', error && 'acceso-caja-error', temblor && 'acceso-temblor'].filter(Boolean).join(' ');
  return (
    <div className={clases} onAnimationEnd={(e) => e.animationName === 'acceso-temblor' && onFinTemblor()}>
      <span className="acceso-caja-icono"><Icono nombre={icono} tamano={18} /></span>
      {children}
    </div>
  );
}

function CampoClave({ id, etiqueta, valor, onCambio, placeholder, autoComplete, autoFocus, error, temblor,
  onFinTemblor, coincide, children }) {
  const [visible, setVisible] = useState(false);
  return (
    <div className="acceso-campo">
      <label htmlFor={id}>{etiqueta}</label>
      <Caja icono="candado-llave" error={error} temblor={temblor} onFinTemblor={onFinTemblor}>
        <input id={id} type={visible ? 'text' : 'password'} value={valor} placeholder={placeholder}
          onChange={(e) => onCambio(e.target.value)} autoComplete={autoComplete} autoFocus={autoFocus}
          aria-invalid={error || undefined} />
        {coincide && (
          <svg className="acceso-coincide" width="20" height="20" viewBox="0 0 24 24" aria-hidden="true" focusable="false">
            <circle cx="12" cy="12" r="10" />
            <path d="M7.5 12.5l3 3 6-6.5" />
          </svg>
        )}
        <button type="button" className="acceso-ojo" onClick={() => setVisible(!visible)}
          aria-label={visible ? 'Ocultar contraseña' : 'Mostrar contraseña'} aria-pressed={visible}>
          <Icono nombre={visible ? 'ojo-oculto' : 'ojo'} tamano={18} />
        </button>
      </Caja>
      {children}
    </div>
  );
}

// Ilustración del panel azul: anillos, ejes y una ROI de demostración (cu01_acceso.svg)
function Ilustracion() {
  return (
    <div className="acceso-ilustracion" aria-hidden="true">
      <svg viewBox="0 0 536 292" width="100%" height="100%" preserveAspectRatio="xMidYMid meet" focusable="false">
        <rect x="32" y="146" width="472" height="1" fill="#fff" fillOpacity=".13" />
        <rect x="268" y="24" width="1" height="244" fill="#fff" fillOpacity=".13" />
        <circle className="acceso-anillo-exterior" cx="268" cy="146" r="132" fill="none" stroke="#fff"
          strokeOpacity=".5" strokeDasharray="200 5 60 5" />
        <circle cx="268" cy="146" r="93.5" fill="none" stroke="#9DAFDF" />
        <path className="acceso-roi"
          d="M229.391 122.128C240.622 97.719 279.933 93.281 302.397 109.923C325.984 127.675 321.491 169.836 297.904 184.259C270.948 202.011 235.006 186.478 224.898 165.398C215.912 149.865 220.405 135.442 229.391 122.128Z"
          fill="#66E0CD" fillOpacity=".3" stroke="#66E0CD" strokeWidth="2" />
        <g className="acceso-roi-etiqueta">
          <rect x="332.5" y="85.5" width="73" height="23" rx="3.5" fill="#193D75" stroke="#66E0CD" />
          <text x="369" y="101" textAnchor="middle" fill="#CFF7EF" fontSize="11" fontWeight="500">ROI / DEMO</text>
        </g>
      </svg>
    </div>
  );
}

// CU01: alias -> si existe pide contraseña; si no, crea la cuenta con contraseña y confirmación
export default function Acceso() {
  const { alias: aliasSesion, aviso, iniciar } = useAuth();
  const navegar = useNavigate();
  const ubicacion = useLocation();
  const destino = (ubicacion.state && ubicacion.state.desde) || '/cargar';
  const [paso, setPaso] = useState('alias'); // alias | contrasena | primera
  const [alias, setAlias] = useState('');
  const [contrasena, setContrasena] = useState('');
  const [confirmacion, setConfirmacion] = useState('');
  const [error, setError] = useState(null);
  const [enviando, setEnviando] = useState(false);
  const [campoError, setCampoError] = useState(null); // campo marcado en rojo
  const [temblor, setTemblor] = useState(null); // campo que tiembla ahora
  const [bienvenida, setBienvenida] = useState(null); // alias recién creado
  const temporizador = useRef(null);

  useEffect(() => () => clearTimeout(temporizador.current), []);

  // Durante la bienvenida la sesión ya está abierta: se espera a que termine antes de salir
  if (aliasSesion && !bienvenida) return <Navigate to={destino} replace />;

  function fallar(mensaje, campo) {
    setError(mensaje);
    setCampoError(campo);
    setTemblor(campo);
    return undefined;
  }

  function limpiarError() {
    setError(null);
    setCampoError(null);
  }

  async function continuar(e) {
    e.preventDefault();
    limpiarError();
    const limpio = alias.trim();
    if (!PATRON_ALIAS.test(limpio)) {
      return fallar('El alias debe tener de 3 a 30 caracteres: letras sin tilde, números, punto, guion o guion bajo.', 'alias');
    }
    setEnviando(true);
    try {
      const { existe } = await verificarAlias(limpio);
      setAlias(limpio);
      setPaso(existe ? 'contrasena' : 'primera');
    } catch (err) {
      fallar(err, 'alias');
    } finally {
      setEnviando(false);
    }
  }

  async function entrar(e) {
    e.preventDefault();
    limpiarError();
    if (paso === 'primera') {
      if (contrasena.length < 8) return fallar('La contraseña debe tener al menos 8 caracteres.', 'contrasena');
      if (contrasena !== confirmacion) return fallar('La contraseña y su confirmación no coinciden.', 'confirmacion');
    } else if (!contrasena) {
      return fallar('Escribe tu contraseña.', 'contrasena');
    }
    setEnviando(true);
    try {
      const r = await acceder(alias, contrasena, paso === 'primera' ? confirmacion : undefined);
      if (paso === 'primera') {
        // Cuenta nueva: bienvenida breve y luego la misma navegación
        setBienvenida(r.alias || alias);
        iniciar(r.token, r.alias);
        temporizador.current = setTimeout(() => navegar(destino, { replace: true }),
          sinMovimiento() ? 300 : DURACION_BIENVENIDA);
      } else {
        iniciar(r.token, r.alias);
        navegar(destino, { replace: true });
      }
    } catch (err) {
      const campo = (err && err.campos && err.campos.find((c) => NOMBRES[c])) || 'contrasena';
      fallar(err, campo);
    } finally {
      setEnviando(false);
    }
  }

  function cambiarAlias() {
    setPaso('alias');
    limpiarError();
    setContrasena('');
    setConfirmacion('');
  }

  const fuerza = medirFuerza(contrasena);
  const coinciden = paso === 'primera' && confirmacion && contrasena === confirmacion;
  const textoBoton = enviando
    ? 'Un momento…'
    : paso === 'alias' ? 'Continuar' : paso === 'primera' ? 'Acceder por primera vez' : 'Acceder';
  const finTemblor = () => setTemblor(null);

  return (
    <div className="acceso-pantalla">
      <aside className="acceso-panel" aria-label="Presentación">
        <div className="acceso-panel-logo"><Logo claro /></div>
        <p className="acceso-antetitulo">Exploración · Imagen · Aprendizaje</p>
        <h2 className="acceso-titular">Un espacio para explorar la imagen.</h2>
        <p className="acceso-texto">
          Carga estudios de prueba, observa el proceso de IA y compara regiones de interés en un entorno académico
          experimental.
        </p>
        <Ilustracion />
        <ol className="acceso-etapas">
          <li><span>01</span> Cargar</li>
          <li><span>02</span> Procesar</li>
          <li><span>03</span> Visualizar</li>
        </ol>
        <p className="acceso-pie">Prosta-AI · Proyecto experimental de uso académico</p>
      </aside>

      <main className="acceso-derecha">
        {bienvenida ? (
          <div className="acceso-bienvenida" role="status">
            <svg className="acceso-bienvenida-check" width="72" height="72" viewBox="0 0 72 72" aria-hidden="true"
              focusable="false">
              <circle cx="36" cy="36" r="33" />
              <path d="M22 37l10 10 19-21" />
            </svg>
            <p className="acceso-bienvenida-titulo">Cuenta creada</p>
            <p className="acceso-bienvenida-texto">¡Bienvenido, {bienvenida}!</p>
          </div>
        ) : (
          <form className="acceso-form" onSubmit={paso === 'alias' ? continuar : entrar} noValidate>
            <div className="acceso-logo-movil"><Logo /></div>
            <h1 className="acceso-titulo">Accede a Prosta-AI</h1>
            <p className="acceso-subtitulo">
              Introduce tus credenciales académicas para continuar al espacio de trabajo.
            </p>
            <Mensaje tipo="info">{aviso}</Mensaje>

            <div className="acceso-campo">
              <div className="acceso-etiqueta-fila">
                <label htmlFor="alias">Usuario</label>
                {paso !== 'alias' && (
                  <button type="button" className="acceso-cambiar" onClick={cambiarAlias}>Cambiar alias</button>
                )}
              </div>
              <Caja icono="usuario" error={campoError === 'alias'} temblor={temblor === 'alias'} onFinTemblor={finTemblor}>
                <input id="alias" value={alias} onChange={(e) => setAlias(e.target.value)}
                  placeholder="Tu usuario académico" autoComplete="username" autoFocus readOnly={paso !== 'alias'}
                  aria-invalid={campoError === 'alias' || undefined} />
              </Caja>
            </div>

            {paso !== 'alias' && (
              <div className="acceso-paso-nuevo" key={paso}>
                {paso === 'primera' && (
                  <div className="acceso-alias-nuevo" role="status">
                    <span className="acceso-alias-nuevo-icono"><Icono nombre="destello" tamano={16} /></span>
                    <span><strong>Alias nuevo:</strong> crea tu contraseña (al menos 8 caracteres).</span>
                  </div>
                )}
                <CampoClave id="contrasena" etiqueta="Contraseña" valor={contrasena}
                  onCambio={(v) => { setContrasena(v); if (campoError === 'contrasena') setCampoError(null); }}
                  placeholder="Tu contraseña" autoComplete={paso === 'primera' ? 'new-password' : 'current-password'}
                  autoFocus error={campoError === 'contrasena'} temblor={temblor === 'contrasena'}
                  onFinTemblor={finTemblor}>
                  {paso === 'primera' && (
                    <div className={`acceso-fuerza acceso-fuerza-${fuerza}`}>
                      <div className="acceso-fuerza-barra" aria-hidden="true">
                        <span /><span /><span />
                      </div>
                      <span className="acceso-fuerza-texto" aria-live="polite">
                        {fuerza > 0 && 'Seguridad: '}{TEXTOS_FUERZA[fuerza]}
                      </span>
                    </div>
                  )}
                </CampoClave>
                {paso === 'primera' && (
                  <div className="acceso-confirmacion">
                    <CampoClave id="confirmacion" etiqueta="Verificar contraseña" valor={confirmacion}
                      onCambio={(v) => { setConfirmacion(v); if (campoError === 'confirmacion') setCampoError(null); }}
                      placeholder="Ingresa nuevamente tu contraseña" autoComplete="new-password"
                      error={campoError === 'confirmacion'} temblor={temblor === 'confirmacion'}
                      onFinTemblor={finTemblor} coincide={coinciden}>
                      {coinciden && <p className="acceso-coinciden" role="status">Las contraseñas coinciden.</p>}
                    </CampoClave>
                  </div>
                )}
              </div>
            )}

            <ErrorApi error={error} nombres={NOMBRES} />
            <button className="btn btn-primario acceso-boton" disabled={enviando}>
              {enviando && <span className="acceso-girando" aria-hidden="true" />}
              <span>{textoBoton}</span>
              {!enviando && <Icono nombre="flecha" tamano={18} />}
            </button>
            <p className="acceso-nota">
              <Icono nombre="escudo" tamano={18} />
              <span>Utiliza únicamente archivos de prueba sin datos personales. El acceso no habilita un uso clínico.</span>
            </p>
          </form>
        )}
      </main>
    </div>
  );
}
