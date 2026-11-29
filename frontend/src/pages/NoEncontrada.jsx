import { Link } from 'react-router-dom';
import EncabezadoPagina from '../components/EncabezadoPagina.jsx';

// Página para rutas que no existen
export default function NoEncontrada() {
  return (
    <section>
      <EncabezadoPagina titulo="Página no encontrada" migas={[['Página no encontrada']]}
        subtitulo="La dirección que abriste no existe en Prosta-AI.">
        <Link className="btn btn-primario" to="/">Volver al inicio</Link>
      </EncabezadoPagina>
      <p className="nota">Revisa la dirección o usa el menú para ir a otra pantalla.</p>
    </section>
  );
}
