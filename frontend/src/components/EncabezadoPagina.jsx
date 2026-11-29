import { Fragment } from 'react';
import { Link } from 'react-router-dom';

// Encabezado de cada pantalla: migas (Prosta-AI / pantalla), título, subtítulo y acciones a la derecha.
// `migas` es una lista de [texto, ruta]; la última no lleva ruta porque es la pantalla actual.
export default function EncabezadoPagina({ titulo, subtitulo, migas, children }) {
  return (
    <header className="encabezado">
      {migas && migas.length > 0 && (
        <nav className="migas" aria-label="Ubicación">
          <Link to="/">Prosta-AI</Link>
          {migas.map(([texto, ruta], i) => (
            <Fragment key={texto}>
              <span className="migas-separador" aria-hidden="true">/</span>
              {ruta && i < migas.length - 1
                ? <Link to={ruta}>{texto}</Link>
                : <span aria-current="page">{texto}</span>}
            </Fragment>
          ))}
        </nav>
      )}
      <div className="encabezado-fila">
        <div>
          <h1>{titulo}</h1>
          {subtitulo && <p className="subtitulo">{subtitulo}</p>}
        </div>
        {children && <div className="encabezado-accion">{children}</div>}
      </div>
    </header>
  );
}
