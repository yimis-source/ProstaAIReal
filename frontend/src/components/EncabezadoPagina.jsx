
// Encabezado de cada pantalla: migas (Prosta-AI / pantalla), título, subtítulo y acciones a la derecha.
// `migas` es una lista de [texto, ruta]; la última no lleva ruta porque es la pantalla actual.
// eslint-disable-next-line no-unused-vars
export default function EncabezadoPagina({ titulo, subtitulo, migas, children }) {
  return (
    <header className="encabezado">
      {/* Las migas van en la barra superior del marco (Layout.jsx), como en los diseños */}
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
