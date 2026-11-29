import { useEffect, useState } from 'react';
import { consultarSalud } from '../api/cliente.js';

// Indicador pequeño: consulta /api/salud y muestra si la API responde
export default function EstadoApi() {
  const [estado, setEstado] = useState({ tipo: 'consultando', texto: 'Consultando API…' });

  useEffect(() => {
    let activo = true;
    // La consulta no es urgente: sale un momento después de montar. Si la página se recarga o se sale de ella
    // antes, no se envía, y WebKit no registra la petición cancelada como error de consola (D-062).
    const espera = setTimeout(() => {
      consultarSalud()
        .then((d) => activo && setEstado({ tipo: 'ok', texto: `API disponible · v${d.version}` }))
        .catch((e) => activo && setEstado({ tipo: 'error', texto: `API sin respuesta: ${e.message}` }));
    }, 600);
    return () => {
      activo = false;
      clearTimeout(espera);
    };
  }, []);

  return (
    <span className={`estado-api estado-api-${estado.tipo}`} role="status">
      <span className="punto" aria-hidden="true" />
      {estado.texto}
    </span>
  );
}
